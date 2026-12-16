"""T461B: corrected cross-child A_i x B_j relation test in yeast."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from analyze_t461 import Standardizer, cell_weights


BASE = Path(r"F:\SystemFormulaFolder\GIT\ARA-GIT\analysis\irrationality_di_ara")
ROOT = BASE / "T461_cross_medium_retention_change"
RESULTS = ROOT / "results"
T453 = BASE / "T453_prospective_lifespan_4d_geometry" / "results"
RIDGE_ALPHA = 1.0
BOOTSTRAPS = 2000
RNG = np.random.default_rng(4611)


MODEL_LABELS = {
    "state_a": "State child A",
    "change_b": "Change child B",
    "additive_ab": "Additive A+B",
    "capacity_control": "Matched non-crossing control",
    "relation_rab": "Corrected relation R_AB",
}


def materialise(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["a_generation"] = out.x_generation - 1.0
    out["a_clock"] = out.x_clock - 1.0
    out["b_interval"] = out.local_interval_ara - 1.0
    out["b_trend"] = out.interval_trend
    out["b_excess"] = out.clock_excess
    out["within_a_generation_sq"] = out.a_generation ** 2
    out["within_a_clock_sq"] = out.a_clock ** 2
    out["within_a_product"] = out.a_generation * out.a_clock
    out["within_b_interval_sq"] = out.b_interval ** 2
    out["within_b_trend_sq"] = out.b_trend ** 2
    out["within_b_excess_sq"] = out.b_excess ** 2
    for a in ("generation", "clock"):
        for b in ("interval", "trend", "excess"):
            out[f"cross_{a}_{b}"] = out[f"a_{a}"] * out[f"b_{b}"]
    return out


FEATURES = {
    "state_a": ["x_generation", "x_clock"],
    "change_b": ["local_interval_ara", "interval_trend", "clock_excess"],
    "additive_ab": ["x_generation", "x_clock", "local_interval_ara", "interval_trend", "clock_excess"],
    "capacity_control": [
        "x_generation", "x_clock", "local_interval_ara", "interval_trend", "clock_excess",
        "within_a_generation_sq", "within_a_clock_sq", "within_a_product",
        "within_b_interval_sq", "within_b_trend_sq", "within_b_excess_sq",
    ],
    "relation_rab": [
        "x_generation", "x_clock", "local_interval_ara", "interval_trend", "clock_excess",
        "cross_generation_interval", "cross_generation_trend", "cross_generation_excess",
        "cross_clock_interval", "cross_clock_trend", "cross_clock_excess",
    ],
}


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


def predict(model, frame: pd.DataFrame, columns: list[str]) -> np.ndarray:
    scaler, beta = model
    z = np.column_stack([np.ones(len(frame)), scaler.transform(frame[columns].to_numpy(float))])
    return np.maximum(0.0, z @ beta)


def bootstrap_comparison(predictions: pd.DataFrame, split: str, outcome: str, baseline: str) -> dict:
    subset = predictions[(predictions.split.eq(split)) & (predictions.outcome.eq(outcome))]
    wide = subset.pivot_table(index=["cell_key", "row_id"], columns="model", values=["actual", "prediction"])
    actual = wide[("actual", baseline)]
    cell_errors = pd.DataFrame({
        "cell_key": [index[0] for index in wide.index],
        "baseline_error": np.abs(wide[("prediction", baseline)] - actual).to_numpy(float),
        "candidate_error": np.abs(wide[("prediction", "relation_rab")] - actual).to_numpy(float),
    }).groupby("cell_key").mean()
    cell_errors["gain"] = cell_errors.baseline_error - cell_errors.candidate_error
    boot_gain = np.empty(BOOTSTRAPS)
    boot_pct = np.empty(BOOTSTRAPS)
    for i in range(BOOTSTRAPS):
        sampled = cell_errors.iloc[RNG.integers(0, len(cell_errors), size=len(cell_errors))]
        boot_gain[i] = sampled.gain.mean()
        boot_pct[i] = 100.0 * sampled.gain.mean() / sampled.baseline_error.mean()
    return {
        "split": split,
        "outcome": outcome,
        "baseline": baseline,
        "candidate": "relation_rab",
        "cells": len(cell_errors),
        "mean_cell_mae_gain": float(cell_errors.gain.mean()),
        "percent_cell_mae_improvement": float(100.0 * cell_errors.gain.mean() / cell_errors.baseline_error.mean()),
        "ci_low": float(np.quantile(boot_gain, 0.025)),
        "ci_high": float(np.quantile(boot_gain, 0.975)),
        "percent_ci_low": float(np.quantile(boot_pct, 0.025)),
        "percent_ci_high": float(np.quantile(boot_pct, 0.975)),
        "probability_gain_positive": float(np.mean(boot_gain > 0)),
    }


def metric(metrics: pd.DataFrame, split: str, outcome: str, model: str) -> float:
    row = metrics[(metrics.split.eq(split)) & (metrics.outcome.eq(outcome)) & (metrics.model.eq(model))]
    return float(row.iloc[0].cell_mean_mae)


def main():
    prefixes = materialise(pd.read_csv(T453 / "T453_PREFIX_STATES.csv"))
    all_columns = sorted({column for fields in FEATURES.values() for column in fields})
    train = prefixes[prefixes.split.eq("development")].dropna(subset=all_columns).copy()
    prediction_rows = []
    coefficient_rows = []
    for outcome in ("remaining_divisions", "remaining_hours"):
        for model_name, columns in FEATURES.items():
            fitted = fit_ridge(train, columns, outcome)
            _, beta = fitted
            coefficient_rows.append({"outcome": outcome, "model": model_name, "feature": "intercept", "standardized_coefficient": float(beta[0])})
            for feature, value in zip(columns, beta[1:]):
                coefficient_rows.append({"outcome": outcome, "model": model_name, "feature": feature, "standardized_coefficient": float(value)})
            for split in ("holdout", "external"):
                evaluation = prefixes[prefixes.split.eq(split)].dropna(subset=columns)
                values = predict(fitted, evaluation, columns)
                for row_id, (_, row), value in zip(evaluation.index, evaluation.iterrows(), values):
                    prediction_rows.append({
                        "split": split, "outcome": outcome, "model": model_name,
                        "model_label": MODEL_LABELS[model_name], "row_id": int(row_id),
                        "cell_key": row.cell_key, "prefix_g1_count": int(row.prefix_g1_count),
                        "actual": float(row[outcome]), "prediction": float(value),
                        "absolute_error": float(abs(value - row[outcome])),
                    })
    predictions = pd.DataFrame(prediction_rows)
    metric_rows = []
    for (split, outcome, model), group in predictions.groupby(["split", "outcome", "model"], sort=False):
        per_cell = group.groupby("cell_key").absolute_error.mean()
        err = group.prediction.to_numpy(float) - group.actual.to_numpy(float)
        metric_rows.append({
            "split": split, "outcome": outcome, "model": model, "model_label": MODEL_LABELS[model],
            "rows": len(group), "cells": group.cell_key.nunique(),
            "cell_mean_mae": float(per_cell.mean()), "cell_median_mae": float(per_cell.median()),
            "overall_mae": float(group.absolute_error.mean()), "rmse": float(np.sqrt(np.mean(err ** 2))),
            "bias": float(np.mean(err)),
        })
    metrics = pd.DataFrame(metric_rows)
    bootstrap = pd.DataFrame([
        bootstrap_comparison(predictions, split, outcome, baseline)
        for baseline in ("additive_ab", "capacity_control")
        for split in ("holdout", "external")
        for outcome in ("remaining_divisions", "remaining_hours")
    ])

    gates = []
    for gate, split, baseline in (("B1", "holdout", "additive_ab"), ("B2", "holdout", "capacity_control"), ("B3", "external", "capacity_control")):
        gains = [metric(metrics, split, outcome, baseline) - metric(metrics, split, outcome, "relation_rab") for outcome in ("remaining_divisions", "remaining_hours")]
        gates.append({
            "gate": gate,
            "statement": f"Corrected relation improves both {split} outcomes versus {MODEL_LABELS[baseline]}",
            "observed_minimum_mae_gain": min(gains), "threshold": 0.0, "passed": bool(min(gains) > 0),
        })
    cap = bootstrap[bootstrap.baseline.eq("capacity_control")]
    confident = int((cap.probability_gain_positive >= 0.95).sum())
    gates.append({
        "gate": "B4", "statement": "At least 3 of 4 comparisons have P(gain>0) >= 0.95 versus matched capacity",
        "observed_minimum_mae_gain": confident, "threshold": 3, "passed": bool(confident >= 3),
    })
    gates = pd.DataFrame(gates)

    # Row-level geometry for remaining divisions.
    division = predictions[predictions.outcome.eq("remaining_divisions")]
    wide = division.pivot_table(index=["split", "cell_key", "row_id", "prefix_g1_count"], columns="model", values=["actual", "prediction"])
    actual = wide[("actual", "capacity_control")]
    geometry = pd.DataFrame({
        "split": [idx[0] for idx in wide.index], "cell_key": [idx[1] for idx in wide.index],
        "row_id": [idx[2] for idx in wide.index], "prefix_g1_count": [idx[3] for idx in wide.index],
        "actual_remaining_divisions": actual.to_numpy(float),
        "capacity_prediction": wide[("prediction", "capacity_control")].to_numpy(float),
        "relation_prediction": wide[("prediction", "relation_rab")].to_numpy(float),
    })
    geometry["relation_error_gain_vs_capacity"] = np.abs(geometry.capacity_prediction - geometry.actual_remaining_divisions) - np.abs(geometry.relation_prediction - geometry.actual_remaining_divisions)
    geometry = geometry.merge(prefixes[["x_generation", "x_clock", "local_interval_ara", "interval_trend", "clock_excess"]], left_on="row_id", right_index=True, how="left", validate="many_to_one")

    metrics.to_csv(RESULTS / "T461B_YEAST_MODEL_METRICS.csv", index=False)
    predictions.to_csv(RESULTS / "T461B_YEAST_PREDICTIONS.csv", index=False)
    bootstrap.to_csv(RESULTS / "T461B_YEAST_BOOTSTRAP.csv", index=False)
    pd.DataFrame(coefficient_rows).to_csv(RESULTS / "T461B_YEAST_COEFFICIENTS.csv", index=False)
    geometry.to_csv(RESULTS / "T461B_YEAST_GEOMETRY.csv", index=False)
    gates.to_csv(RESULTS / "T461B_GATES.csv", index=False)

    cap_boot = bootstrap[bootstrap.baseline.eq("capacity_control")]
    result = {
        "test": "T461B",
        "title": "Corrected cross-child retention-change relation",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "frozen_before_t461b_results": True,
        "yeast_cells": int(prefixes.cell_key.nunique()),
        "cross_child_terms": 6,
        "matched_capacity_terms": 6,
        "gates_passed": int(gates.passed.sum()),
        "gates_total": int(len(gates)),
        "gates": gates.to_dict(orient="records"),
        "relation_vs_capacity": cap_boot.to_dict(orient="records"),
        "claim_boundary": "Correctly tests whether A_i x B_j interactions add prospective yeast information beyond an equal-capacity within-child nonlinear control. It does not establish cross-medium transfer or Time itself.",
    }
    (RESULTS / "T461B_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
