"""T461 cross-medium retention/change relation test.

The protocol in FROZEN_PROTOCOL.md was written before any T461 outcome was
computed.  This script keeps media separate and compares only within-medium
predictive/selection rules.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


BASE = Path(r"F:\SystemFormulaFolder\GIT\ARA-GIT\analysis\irrationality_di_ara")
ROOT = BASE / "T461_cross_medium_retention_change"
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

T453 = BASE / "T453_prospective_lifespan_4d_geometry" / "results"
T457 = BASE / "T457_three_view_light_clock" / "results"
T459_ROOT = BASE / "T459_parent_time_imprint_multilens"
T459 = T459_ROOT / "results"
T450 = BASE / "T450_multiscale_event_web" / "results"

RIDGE_ALPHA = 1.0
BOOTSTRAPS = 2000
RNG = np.random.default_rng(461)

FEATURES = {
    "state_a": ["x_generation", "x_clock"],
    "change_b": ["local_interval_ara", "interval_trend", "clock_excess"],
    "additive_ab": [
        "x_generation", "x_clock", "local_interval_ara", "interval_trend", "clock_excess"
    ],
    "relation_rab": [
        "x_generation", "x_clock", "local_interval_ara", "interval_trend", "clock_excess",
        "ara_phase_product",
    ],
}

MODEL_LABELS = {
    "state_a": "State child A",
    "change_b": "Change child B",
    "additive_ab": "Additive A+B",
    "relation_rab": "Relation R_AB",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def cell_weights(frame: pd.DataFrame) -> np.ndarray:
    counts = frame.groupby("cell_key").size()
    weights = frame.cell_key.map(lambda key: 1.0 / counts.loc[key]).to_numpy(float)
    return weights / np.mean(weights)


class Standardizer:
    def fit(self, x: np.ndarray, weights: np.ndarray) -> "Standardizer":
        self.mean = np.average(x, axis=0, weights=weights)
        self.scale = np.sqrt(np.average((x - self.mean) ** 2, axis=0, weights=weights))
        self.scale[self.scale < 1e-10] = 1.0
        return self

    def transform(self, x: np.ndarray) -> np.ndarray:
        return (x - self.mean) / self.scale


def fit_ridge(train: pd.DataFrame, columns: list[str], target: str):
    x = train[columns].to_numpy(float)
    y = train[target].to_numpy(float)
    weights = cell_weights(train)
    scaler = Standardizer().fit(x, weights)
    z = np.column_stack([np.ones(len(x)), scaler.transform(x)])
    penalty = np.eye(z.shape[1]) * RIDGE_ALPHA
    penalty[0, 0] = 0.0
    beta = np.linalg.solve(z.T @ (weights[:, None] * z) + penalty, z.T @ (weights * y))
    return scaler, beta


def predict_ridge(model, frame: pd.DataFrame, columns: list[str]) -> np.ndarray:
    scaler, beta = model
    x = frame[columns].to_numpy(float)
    z = np.column_stack([np.ones(len(x)), scaler.transform(x)])
    return np.maximum(0.0, z @ beta)


def yeast_analysis(prefixes: pd.DataFrame):
    required = sorted({column for fields in FEATURES.values() for column in fields} | {
        "split", "cell_key", "prefix_g1_count", "remaining_divisions", "remaining_hours"
    })
    missing = [column for column in required if column not in prefixes.columns]
    if missing:
        raise ValueError(f"T453 prefixes lack required columns: {missing}")

    train = prefixes[prefixes.split.eq("development")].dropna(subset=required).copy()
    prediction_rows: list[dict] = []
    coefficient_rows: list[dict] = []

    for target in ("remaining_divisions", "remaining_hours"):
        for model_name, columns in FEATURES.items():
            fitted = fit_ridge(train, columns, target)
            scaler, beta = fitted
            coefficient_rows.append({
                "outcome": target, "model": model_name, "feature": "intercept",
                "standardized_coefficient": float(beta[0]),
            })
            for field, value in zip(columns, beta[1:]):
                coefficient_rows.append({
                    "outcome": target, "model": model_name, "feature": field,
                    "standardized_coefficient": float(value),
                })

            for split in ("holdout", "external"):
                evaluation = prefixes[prefixes.split.eq(split)].dropna(subset=columns).copy()
                predicted = predict_ridge(fitted, evaluation, columns)
                for row_id, (_, row), prediction in zip(evaluation.index, evaluation.iterrows(), predicted):
                    prediction_rows.append({
                        "split": split,
                        "outcome": target,
                        "model": model_name,
                        "model_label": MODEL_LABELS[model_name],
                        "row_id": int(row_id),
                        "cell_key": row.cell_key,
                        "prefix_g1_count": int(row.prefix_g1_count),
                        "actual": float(row[target]),
                        "prediction": float(prediction),
                        "absolute_error": float(abs(prediction - row[target])),
                    })

    predictions = pd.DataFrame(prediction_rows)
    metrics_rows: list[dict] = []
    for (split, outcome, model), group in predictions.groupby(["split", "outcome", "model"], sort=False):
        per_cell = group.groupby("cell_key").absolute_error.mean()
        error = group.prediction.to_numpy(float) - group.actual.to_numpy(float)
        metrics_rows.append({
            "split": split,
            "outcome": outcome,
            "model": model,
            "model_label": MODEL_LABELS[model],
            "rows": len(group),
            "cells": group.cell_key.nunique(),
            "cell_mean_mae": float(per_cell.mean()),
            "cell_median_mae": float(per_cell.median()),
            "overall_mae": float(group.absolute_error.mean()),
            "rmse": float(np.sqrt(np.mean(error ** 2))),
            "bias": float(np.mean(error)),
        })
    metrics = pd.DataFrame(metrics_rows)

    bootstrap_rows: list[dict] = []
    for split in ("holdout", "external"):
        for outcome in ("remaining_divisions", "remaining_hours"):
            subset = predictions[(predictions.split.eq(split)) & (predictions.outcome.eq(outcome))]
            wide = subset.pivot_table(index=["cell_key", "row_id"], columns="model", values=["actual", "prediction"])
            actual = wide[("actual", "additive_ab")]
            row_gain = np.abs(wide[("prediction", "additive_ab")] - actual) - np.abs(
                wide[("prediction", "relation_rab")] - actual
            )
            cell_errors = pd.DataFrame({
                "cell_key": [index[0] for index in wide.index],
                "baseline_error": np.abs(wide[("prediction", "additive_ab")] - actual).to_numpy(float),
                "candidate_error": np.abs(wide[("prediction", "relation_rab")] - actual).to_numpy(float),
                "gain": row_gain.to_numpy(float),
            }).groupby("cell_key").mean()
            values = cell_errors.gain.to_numpy(float)
            boot = np.empty(BOOTSTRAPS)
            boot_pct = np.empty(BOOTSTRAPS)
            for i in range(BOOTSTRAPS):
                sampled_index = RNG.integers(0, len(cell_errors), size=len(cell_errors))
                sampled = cell_errors.iloc[sampled_index]
                boot[i] = float(sampled.gain.mean())
                boot_pct[i] = float(100.0 * sampled.gain.mean() / sampled.baseline_error.mean())
            baseline = float(np.mean(np.abs(wide[("prediction", "additive_ab")] - actual)))
            percent_cell = float(100.0 * cell_errors.gain.mean() / cell_errors.baseline_error.mean())
            bootstrap_rows.append({
                "split": split,
                "outcome": outcome,
                "baseline": "additive_ab",
                "candidate": "relation_rab",
                "cells": len(values),
                "mean_cell_mae_gain": float(values.mean()),
                "mean_row_mae_gain": float(row_gain.mean()),
                "percent_row_mae_improvement": float(100.0 * row_gain.mean() / baseline),
                "percent_cell_mae_improvement": percent_cell,
                "ci_low": float(np.quantile(boot, 0.025)),
                "ci_high": float(np.quantile(boot, 0.975)),
                "percent_ci_low": float(np.quantile(boot_pct, 0.025)),
                "percent_ci_high": float(np.quantile(boot_pct, 0.975)),
                "probability_gain_positive": float(np.mean(boot > 0)),
            })
    bootstrap = pd.DataFrame(bootstrap_rows)

    # Geometry-facing row-level view: positive means the explicit relation
    # improves future-division absolute error over the additive model.
    division = predictions[predictions.outcome.eq("remaining_divisions")]
    wide = division.pivot_table(index=["split", "cell_key", "row_id", "prefix_g1_count"], columns="model", values=["actual", "prediction"])
    actual = wide[("actual", "additive_ab")]
    geometry = pd.DataFrame({
        "split": [idx[0] for idx in wide.index],
        "cell_key": [idx[1] for idx in wide.index],
        "row_id": [idx[2] for idx in wide.index],
        "prefix_g1_count": [idx[3] for idx in wide.index],
        "actual_remaining_divisions": actual.to_numpy(float),
        "additive_prediction": wide[("prediction", "additive_ab")].to_numpy(float),
        "relation_prediction": wide[("prediction", "relation_rab")].to_numpy(float),
    })
    geometry["relation_error_gain"] = np.abs(geometry.additive_prediction - geometry.actual_remaining_divisions) - np.abs(
        geometry.relation_prediction - geometry.actual_remaining_divisions
    )
    geometry = geometry.merge(
        prefixes[["x_generation", "x_clock", "local_interval_ara", "interval_trend", "clock_excess"]],
        left_on="row_id", right_index=True, how="left", validate="many_to_one",
    )
    return predictions, metrics, bootstrap, pd.DataFrame(coefficient_rows), geometry


def load_t459_module():
    path = T459_ROOT / "analyze_t459.py"
    spec = importlib.util.spec_from_file_location("t459_frozen_analysis", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load T459 analysis module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def rank_correlation(a: pd.Series, b: pd.Series) -> float:
    return float(a.rank(method="average").corr(b.rank(method="average")))


def choose_candidate(eligible: pd.DataFrame, selector: str) -> pd.Series:
    work = eligible.copy()
    work["abs_lag"] = work.delay_days.abs()
    if selector == "change_b":
        return work.sort_values(["dispersion_mag", "matched", "abs_lag", "delay_days"], ascending=[True, False, True, True]).iloc[0]
    if selector == "connection_a":
        return work.sort_values(["correlation", "matched", "dispersion_mag", "abs_lag"], ascending=[False, False, True, True]).iloc[0]
    if selector == "relation_rab":
        work["dispersion_rank"] = work.dispersion_mag.rank(method="average", pct=True, ascending=True)
        work["correlation_loss_rank"] = work.correlation.rank(method="average", pct=True, ascending=False)
        work["relation_loss"] = work[["dispersion_rank", "correlation_loss_rank"]].max(axis=1)
        return work.sort_values(["relation_loss", "matched", "dispersion_mag", "abs_lag"], ascending=[True, False, True, True]).iloc[0]
    raise ValueError(selector)


def quasar_analysis():
    t459 = load_t459_module()
    scans = pd.read_csv(T459 / "T459_LAG_SCANS.csv")
    selector_rows: list[dict] = []
    dependence_rows: list[dict] = []
    eligibility_rows: list[dict] = []
    eligible_blocks: list[pd.DataFrame] = []

    specs = {spec.system: spec for spec in t459.SYSTEMS}
    for (system, image), group in scans.groupby(["system", "image"], sort=False):
        finite = group.dropna(subset=["dispersion_mag", "correlation", "matched"]).copy()
        threshold = max(20.0, 0.8 * float(finite.matched.max()))
        eligible = finite[finite.matched.ge(threshold)].copy()
        if eligible.empty:
            raise ValueError(f"No eligible T459 candidates for {system} {image}")
        eligible["matched_threshold"] = threshold
        eligible_blocks.append(eligible)
        pearson = float(eligible.dispersion_mag.corr(eligible.correlation))
        spearman = rank_correlation(eligible.dispersion_mag, eligible.correlation)
        dependence_rows.append({
            "system": system,
            "image": image,
            "branch": f"{image}−B",
            "eligible_lags": len(eligible),
            "matched_threshold": threshold,
            "pearson_dispersion_correlation": pearson,
            "spearman_dispersion_correlation": spearman,
            "absolute_spearman": abs(spearman),
            "independent_below_0_95": bool(abs(spearman) < 0.95),
        })

        spec = specs[system]
        original = finite.loc[finite.dispersion_mag.idxmin()]
        published = float(spec.published_delays[image])
        eligibility_rows.append({
            "system": system,
            "image": image,
            "branch": f"{image}−B",
            "matched_threshold": threshold,
            "maximum_matched": int(finite.matched.max()),
            "eligible_min_delay_days": float(eligible.delay_days.min()),
            "eligible_max_delay_days": float(eligible.delay_days.max()),
            "published_delay_days": published,
            "published_inside_eligible_range": bool(eligible.delay_days.min() <= published <= eligible.delay_days.max()),
            "original_minimum_dispersion_delay_days": float(original.delay_days),
            "original_minimum_dispersion_matched": int(original.matched),
            "original_minimum_dispersion_is_eligible": bool(original.matched >= threshold),
            "audit_status": "support_truncated" if not (eligible.delay_days.min() <= published <= eligible.delay_days.max()) else "published_region_represented",
        })
        data = t459.load_system(spec)
        holdout = data[data.split.eq("holdout")].copy()
        zero = t459.score_delay(holdout, image, 0.0)
        for selector in ("connection_a", "change_b", "relation_rab"):
            selected = choose_candidate(eligible, selector)
            delay = float(selected.delay_days)
            hold = t459.score_delay(holdout, image, delay)
            improvement = np.nan
            if np.isfinite(zero["dispersion_mag"]) and zero["dispersion_mag"] > 0 and np.isfinite(hold["dispersion_mag"]):
                improvement = 100.0 * (zero["dispersion_mag"] - hold["dispersion_mag"]) / zero["dispersion_mag"]
            selector_rows.append({
                "system": system,
                "image": image,
                "branch": f"{image}−B",
                "selector": selector,
                "selector_label": {
                    "connection_a": "Connection/coherence A",
                    "change_b": "Change/disagreement B",
                    "relation_rab": "Joint relation R_AB",
                }[selector],
                "selected_delay_days": delay,
                "published_delay_days": float(spec.published_delays[image]),
                "absolute_published_error_days": abs(delay - float(spec.published_delays[image])),
                "development_dispersion_mag": float(selected.dispersion_mag),
                "development_correlation": float(selected.correlation),
                "development_matched": int(selected.matched),
                "holdout_dispersion_mag": float(hold["dispersion_mag"]),
                "holdout_correlation": float(hold["correlation"]),
                "holdout_matched": int(hold["matched"]),
                "holdout_zero_dispersion_mag": float(zero["dispersion_mag"]),
                "holdout_improvement_pct": float(improvement),
            })

    selectors = pd.DataFrame(selector_rows)
    dependence = pd.DataFrame(dependence_rows)
    eligibility_audit = pd.DataFrame(eligibility_rows)
    eligible_all = pd.concat(eligible_blocks, ignore_index=True)

    # Bounded deterministic sample for charts; all selector calculations use
    # the complete eligible grid above.
    sampled = []
    for _, group in eligible_all.groupby(["system", "image"], sort=False):
        group = group.sort_values("delay_days")
        take = np.unique(np.linspace(0, len(group) - 1, min(161, len(group))).round().astype(int))
        sampled.append(group.iloc[take])
    scan_sample = pd.concat(sampled, ignore_index=True)
    return selectors, dependence, scan_sample, eligibility_audit


def metric_lookup(metrics: pd.DataFrame, split: str, outcome: str, model: str) -> float:
    row = metrics[(metrics.split.eq(split)) & (metrics.outcome.eq(outcome)) & (metrics.model.eq(model))]
    return float(row.iloc[0].cell_mean_mae)


def build_gates(yeast_metrics: pd.DataFrame, bootstrap: pd.DataFrame, selectors: pd.DataFrame, dependence: pd.DataFrame) -> pd.DataFrame:
    y1_values = [
        metric_lookup(yeast_metrics, "holdout", outcome, "additive_ab") - metric_lookup(yeast_metrics, "holdout", outcome, "relation_rab")
        for outcome in ("remaining_divisions", "remaining_hours")
    ]
    y2_values = [
        metric_lookup(yeast_metrics, "external", outcome, "additive_ab") - metric_lookup(yeast_metrics, "external", outcome, "relation_rab")
        for outcome in ("remaining_divisions", "remaining_hours")
    ]
    y3_count = int((bootstrap.probability_gain_positive >= 0.95).sum())
    q_summary = selectors.groupby("selector").agg(
        median_error=("absolute_published_error_days", "median"),
        median_holdout_gain=("holdout_improvement_pct", "median"),
    )
    relation_error = float(q_summary.loc["relation_rab", "median_error"])
    single_error_best = float(q_summary.loc[["connection_a", "change_b"], "median_error"].min())
    relation_holdout = float(q_summary.loc["relation_rab", "median_holdout_gain"])
    single_holdout_best = float(q_summary.loc[["connection_a", "change_b"], "median_holdout_gain"].max())
    independent_count = int(dependence.independent_below_0_95.sum())
    independent_required = int(np.ceil(len(dependence) / 2.0))
    rows = [
        {"gate": "Y1", "statement": "Relation R_AB improves both yeast holdout outcomes versus additive A+B", "observed": min(y1_values), "threshold": 0.0, "passed": bool(min(y1_values) > 0)},
        {"gate": "Y2", "statement": "Relation R_AB improves both yeast external outcomes versus additive A+B", "observed": min(y2_values), "threshold": 0.0, "passed": bool(min(y2_values) > 0)},
        {"gate": "Y3", "statement": "At least 3 of 4 yeast comparisons have P(gain>0) >= 0.95", "observed": y3_count, "threshold": 3, "passed": bool(y3_count >= 3)},
        {"gate": "Q1", "statement": "Quasar joint selector median published-delay error is no worse than both single selectors", "observed": relation_error - single_error_best, "threshold": 0.0, "passed": bool(relation_error <= single_error_best + 1e-12)},
        {"gate": "Q2", "statement": "Quasar joint selector median holdout gain is no worse than both single selectors", "observed": relation_holdout - single_holdout_best, "threshold": 0.0, "passed": bool(relation_holdout >= single_holdout_best - 1e-12)},
        {"gate": "I1", "statement": "At least half of quasar branches have |Spearman| < 0.95", "observed": independent_count, "threshold": independent_required, "passed": bool(independent_count >= independent_required)},
    ]
    return pd.DataFrame(rows)


def source_audit(prefixes: pd.DataFrame, t457_result: dict, t459_result: dict, fly_result: dict) -> pd.DataFrame:
    required_yeast = sorted({column for fields in FEATURES.values() for column in fields})
    return pd.DataFrame([
        {
            "source_id": "t457_light_clock", "medium": "exact light-clock calibration", "role": "calibration only",
            "status": "included_calibration", "rows": int(t457_result["dynamic_half_traversals"]), "identities": 1,
            "empirical_observations": int(t457_result["empirical_observations"]), "required_missing_cells": 0,
            "grain": "synthetic half traversal", "limitation": "constructed from exact Lorentz geometry",
        },
        {
            "source_id": "t453_yeast", "medium": "single-cell yeast lifespan", "role": "prospective empirical test",
            "status": "included_primary", "rows": len(prefixes), "identities": prefixes.cell_key.nunique(),
            "empirical_observations": len(prefixes), "required_missing_cells": int(prefixes[required_yeast].isna().sum().sum()),
            "grain": "observed cell prefix", "limitation": "12-cell internal holdout; 119-cell external experiment bank",
        },
        {
            "source_id": "t459_quasar", "medium": "real lensed-quasar monitoring", "role": "post-audit exploratory bridge",
            "status": "included_exploratory", "rows": int(t459_result["real_epochs"]), "identities": int(t459_result["systems"]),
            "empirical_observations": int(t459_result["real_light_measurements"]), "required_missing_cells": 0,
            "grain": "observing epoch across lensed branches", "limitation": "T461 selector defined after T459 outcomes were known",
        },
        {
            "source_id": "t450_fly_pose", "medium": "intermittent fruit-fly pose bursts", "role": "exclusion audit",
            "status": "excluded", "rows": int(fly_result["bursts"]), "identities": int(fly_result["files"]),
            "empirical_observations": int(fly_result["bursts"]), "required_missing_cells": 0,
            "grain": "short pose burst", "limitation": "no full lifespan; frozen rung transferred to 0/2 holdout flies",
        },
    ])


def evidence_matrix(t457_result: dict, yeast_metrics: pd.DataFrame, bootstrap: pd.DataFrame,
                    selectors: pd.DataFrame, dependence: pd.DataFrame, fly_result: dict) -> pd.DataFrame:
    yeast_holdout_gain = float(bootstrap[bootstrap.split.eq("holdout")].mean_cell_mae_gain.mean())
    yeast_external_gain = float(bootstrap[bootstrap.split.eq("external")].mean_cell_mae_gain.mean())
    q = selectors.groupby("selector").agg(
        median_error=("absolute_published_error_days", "median"),
        median_holdout_gain=("holdout_improvement_pct", "median"),
    )
    return pd.DataFrame([
        {
            "medium": "Light clock", "parent_candidate": "known Lorentz/proper-time relation", "evidence_role": "exact calibration",
            "primary_result": f"max ct reconstruction error {t457_result['max_dynamic_ct_reconstruction_error_metres']:.3g} m",
            "result_value": float(t457_result["max_dynamic_ct_reconstruction_error_metres"]), "result_unit": "metres error",
            "empirical": False, "claim_weight": "calibration only",
        },
        {
            "medium": "Yeast lifespan", "parent_candidate": "retained cell identity across observed prefixes", "evidence_role": "prospective empirical",
            "primary_result": f"mean relation-vs-additive cell MAE gain: holdout {yeast_holdout_gain:.3g}, external {yeast_external_gain:.3g}",
            "result_value": yeast_holdout_gain, "result_unit": "mean native-target MAE gain",
            "empirical": True, "claim_weight": "primary",
        },
        {
            "medium": "Lensed quasars", "parent_candidate": "common source chronology across lensed branches", "evidence_role": "post-audit exploratory",
            "primary_result": f"joint median error {q.loc['relation_rab','median_error']:.3g} d; median holdout gain {q.loc['relation_rab','median_holdout_gain']:.3g}%",
            "result_value": float(q.loc["relation_rab", "median_holdout_gain"]), "result_unit": "median holdout improvement percent",
            "empirical": True, "claim_weight": "exploratory bridge",
        },
        {
            "medium": "Fruit-fly pose", "parent_candidate": "not tested", "evidence_role": "excluded",
            "primary_result": f"frozen rung transferred to {fly_result['rung_transfer'][0]['flies_transferred']}/2 holdout flies",
            "result_value": float(fly_result["rung_transfer"][0]["flies_transferred"]), "result_unit": "holdout flies",
            "empirical": True, "claim_weight": "none",
        },
    ])


def reviewed_preview(prefixes: pd.DataFrame, selectors: pd.DataFrame) -> pd.DataFrame:
    yeast = prefixes.sort_values(["split", "cell_key", "prefix_g1_count"]).head(5).copy()
    yeast_rows = pd.DataFrame({
        "source_id": "t453_yeast", "medium": "yeast lifespan", "grain": "cell prefix",
        "identity": yeast.cell_key.astype(str), "split_or_role": yeast.split.astype(str),
        "state_a": yeast.x_generation.round(6), "change_b": yeast.local_interval_ara.round(6),
        "relation_or_selector": yeast.ara_phase_product.round(6), "target_or_landmark": yeast.remaining_divisions.round(6),
    })
    q = selectors.sort_values(["system", "image", "selector"]).head(5).copy()
    quasar_rows = pd.DataFrame({
        "source_id": "t459_quasar", "medium": "lensed quasar", "grain": "branch selector",
        "identity": (q.system + " " + q.branch).astype(str), "split_or_role": q.selector.astype(str),
        "state_a": q.development_correlation.round(6), "change_b": q.development_dispersion_mag.round(6),
        "relation_or_selector": q.selected_delay_days.round(6), "target_or_landmark": q.published_delay_days.round(6),
    })
    return pd.concat([yeast_rows, quasar_rows], ignore_index=True)


def main():
    generated = datetime.now(timezone.utc).isoformat()
    prefixes = pd.read_csv(T453 / "T453_PREFIX_STATES.csv")
    t457_result = load_json(T457 / "T457_RESULT.json")
    t459_result = load_json(T459 / "T459_RESULT.json")
    fly_result = load_json(T450 / "T450A_HOLDOUT_RESULT.json")

    predictions, metrics, bootstrap, coefficients, geometry = yeast_analysis(prefixes)
    selectors, dependence, scan_sample, eligibility_audit = quasar_analysis()
    gates = build_gates(metrics, bootstrap, selectors, dependence)
    audit = source_audit(prefixes, t457_result, t459_result, fly_result)
    evidence = evidence_matrix(t457_result, metrics, bootstrap, selectors, dependence, fly_result)
    preview = reviewed_preview(prefixes, selectors)

    outputs = {
        "T461_YEAST_PREDICTIONS.csv": predictions,
        "T461_YEAST_MODEL_METRICS.csv": metrics,
        "T461_YEAST_RELATION_BOOTSTRAP.csv": bootstrap,
        "T461_YEAST_COEFFICIENTS.csv": coefficients,
        "T461_YEAST_GEOMETRY.csv": geometry,
        "T461_QUASAR_SELECTOR_RESULTS.csv": selectors,
        "T461_QUASAR_DEPENDENCE.csv": dependence,
        "T461_QUASAR_SCAN_SAMPLE.csv": scan_sample,
        "T461_QUASAR_ELIGIBILITY_AUDIT.csv": eligibility_audit,
        "T461_SOURCE_AUDIT.csv": audit,
        "T461_EVIDENCE_MATRIX.csv": evidence,
        "T461_GATES.csv": gates,
        "T461_REVIEWED_PREVIEW.csv": preview,
    }
    for name, frame in outputs.items():
        frame.to_csv(RESULTS / name, index=False)

    yeast_gain = bootstrap.groupby("split").mean_cell_mae_gain.mean().to_dict()
    quasar_summary = selectors.groupby("selector").agg(
        median_published_error_days=("absolute_published_error_days", "median"),
        median_holdout_improvement_pct=("holdout_improvement_pct", "median"),
        branches_beating_zero=("holdout_improvement_pct", lambda x: int((x > 0).sum())),
    ).reset_index()
    result = {
        "test": "T461",
        "title": "Cross-medium retention–change relation",
        "generated_utc": generated,
        "frozen_before_t461_results": True,
        "parent_candidate": "Time as retained cross-slice relation R_AB",
        "primary_empirical_medium": "prospective single-cell yeast lifespan",
        "yeast_cells": int(prefixes.cell_key.nunique()),
        "yeast_prefix_rows": int(len(prefixes)),
        "yeast_mean_cell_mae_gain_relation_vs_additive": {key: float(value) for key, value in yeast_gain.items()},
        "quasar_selector_summary": quasar_summary.to_dict(orient="records"),
        "quasar_branches_with_abs_spearman_below_0_95": int(dependence.independent_below_0_95.sum()),
        "quasar_branches": int(len(dependence)),
        "quasar_published_regions_outside_frozen_eligibility": int((~eligibility_audit.published_inside_eligible_range).sum()),
        "quasar_bridge_validity": "support-truncated diagnostic only; not hypothesis evidence",
        "gates_passed": int(gates.passed.sum()),
        "gates_total": int(len(gates)),
        "gate_results": gates.to_dict(orient="records"),
        "calibration_empirical_observations": int(t457_result["empirical_observations"]),
        "excluded_fly_transfer": "0/2 holdout flies",
        "claim_boundary": "Tests whether an explicit within-medium state–change relation adds information beyond its children and their additive union. It does not prove that Time is R_AB or pool raw coordinates across media.",
    }
    (RESULTS / "T461_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
