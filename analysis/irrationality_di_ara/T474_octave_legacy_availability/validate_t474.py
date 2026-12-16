"""Independent saved-result audit for T474; does not import the analysis module."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
BOSCH = ROOT.parent / "T471_engine_interruption_time_pyramid" / "source" / "Bosch-Engine-Datasets" / "gengine1"
DEV = set(range(10, 20)) | set(range(30, 40))
HOLDOUT = set(range(53, 66))
PRE, POST, MIN_ACTIVE = 50, 100, 10


def contiguous(active: np.ndarray) -> list[tuple[int, int]]:
    padded = np.r_[False, active, False]
    changes = np.flatnonzero(padded[1:] != padded[:-1])
    return [(int(changes[i]), int(changes[i + 1])) for i in range(0, len(changes), 2)]


def eligible_from_raw() -> pd.DataFrame:
    rows = []
    seq = 0
    for trajectory in sorted(DEV | HOLDOUT):
        arr = np.loadtxt(BOSCH / f"raw_{trajectory:06d}_measurement_000000.csv", delimiter=",")
        active = arr[:, 4] > 1.0
        spans = contiguous(active)
        for k, (start, end) in enumerate(spans):
            prev_end = spans[k - 1][1] if k else -10**9
            next_start = spans[k + 1][0] if k + 1 < len(spans) else 10**9
            if not (
                end - start >= MIN_ACTIVE
                and start >= PRE
                and end + POST <= len(arr)
                and start - prev_end >= PRE
                and next_start - end >= POST
            ):
                continue
            seq += 1
            rows.append({
                "event_id": f"E{seq:03d}", "trajectory": trajectory,
                "split": "development" if trajectory in DEV else "holdout",
                "onset_index": start, "release_index": end,
            })
    return pd.DataFrame(rows)


def rmse(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y - p) ** 2)))


def main() -> None:
    result = json.loads((RESULTS / "T474_RESULT.json").read_text(encoding="utf-8"))
    events = pd.read_csv(RESULTS / "T474_EVENTS.csv")
    raw_events = eligible_from_raw()
    forecast = pd.read_csv(RESULTS / "T474_FORECAST_ROWS.csv")
    selection = pd.read_csv(RESULTS / "T474_DEVELOPMENT_SELECTION.csv")
    structural_metrics = pd.read_csv(RESULTS / "T474_STRUCTURAL_HOLDOUT_METRICS.csv")
    structural_pred = pd.read_csv(RESULTS / "T474_STRUCTURAL_HOLDOUT_PREDICTIONS.csv")
    structural_boot = pd.read_csv(RESULTS / "T474_STRUCTURAL_BOOTSTRAP.csv")
    structural_boot_summary = pd.read_csv(RESULTS / "T474_STRUCTURAL_BOOTSTRAP_SUMMARY.csv")
    model_metrics = pd.read_csv(RESULTS / "T474_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T474_HOLDOUT_PREDICTIONS.csv")
    model_boot = pd.read_csv(RESULTS / "T474_MODEL_BOOTSTRAP.csv")
    model_boot_summary = pd.read_csv(RESULTS / "T474_MODEL_BOOTSTRAP_SUMMARY.csv")
    shape = pd.read_csv(RESULTS / "T474_SHAPE_SUMMARY.csv")
    shape_curves = pd.read_csv(RESULTS / "T474_SHAPE_CURVES.csv")
    shift = pd.read_csv(RESULTS / "T474_CHRONOLOGY_SHIFT.csv")

    checks: list[dict] = []

    def check(group, name, passed, observed, expected, note=""):
        checks.append({
            "group": group, "check": name, "passed": bool(passed),
            "observed": str(observed), "expected": str(expected), "note": note,
        })

    cols = ["event_id", "trajectory", "split", "onset_index", "release_index"]
    check("source", "raw event eligibility matches saved", raw_events[cols].astype(str).equals(events[cols].astype(str)), len(events), len(raw_events))
    check("source", "all 33 Bosch trajectories are present", len(list(BOSCH.glob("*.csv"))) == 33, len(list(BOSCH.glob("*.csv"))), 33)
    check("source", "source-authored development and holdout identities remain disjoint", set(events[events.split.eq("development")].trajectory).isdisjoint(set(events[events.split.eq("holdout")].trajectory)), events.groupby("split").trajectory.nunique().to_dict(), "disjoint")

    check("scale", "child wavelength remains the frozen development estimate", int(result["wavelength"]["child_wavelength_samples"]) == 29, result["wavelength"]["child_wavelength_samples"], 29)
    check("scale", "primary horizon remains four child wavelengths", abs(float(result["primary_horizon_s"]) - 4 * float(result["wavelength"]["child_wavelength_s"])) < 1e-12, result["primary_horizon_s"], 4 * result["wavelength"]["child_wavelength_s"])
    primary = forecast[forecast.scale.eq("4x")]
    check("causality", "primary targets are exactly 116 samples after origins", (primary.target_index - primary.source_index).eq(116).all(), sorted((primary.target_index - primary.source_index).unique()), [116])
    check("causality", "every target is later than its source", (forecast.target_index > forecast.source_index).all(), int((forecast.target_index - forecast.source_index).min()), ">0")

    selected_rho = float(result["selected_rho_cycle"])
    selected_gain = float(result["selected_gain"])
    candidate = selection[selection.scale.eq("4x") & selection.subset.eq("stable-command")].sort_values(
        ["median_trajectory_rmse", "pooled_rmse", "rho_cycle", "gain"]
    ).iloc[0]
    check("selection", "saved development rule selects the saved rho and gain", np.isclose(candidate.rho_cycle, selected_rho) and np.isclose(candidate.gain, selected_gain), [candidate.rho_cycle, candidate.gain], [selected_rho, selected_gain])
    check("selection", "all 12 frozen gain-retention pairs were evaluated", len(selection[selection.scale.eq("4x") & selection.subset.eq("stable-command")]) == 12, len(selection[selection.scale.eq("4x") & selection.subset.eq("stable-command")]), 12)
    check("selection", "stable-command selector exposes its small identity count", int(candidate.trajectories) == 3, int(candidate.trajectories), 3, "Material precision caveat, not a validation failure.")

    budget_error = np.max(np.abs(primary.parent_coherence + primary.parent_legacy + primary.parent_availability - 2.0))
    check("geometry", "parent cap closes exactly after visible legacy and availability", budget_error < 1e-10, budget_error, "<1e-10")
    check("geometry", "legacy overflow is retained explicitly and finite", np.isfinite(primary.parent_overflow).all() and (primary.parent_overflow >= 0).all(), [primary.parent_overflow.min(), primary.parent_overflow.max()], "finite and >=0")
    feature_cols = [
        "child_offer", "receiver_quality", "parent_legacy", "parent_availability",
        "parent_overflow", "assimilation", "parent_a_to_b", "parent_b_to_a",
        "parent_clear", "parent_external",
    ]
    check("features", "selected causal T474 coordinates are finite", np.isfinite(forecast[feature_cols].to_numpy(float)).all(), len(forecast), "all finite")

    structural_ok = True
    structural_values = {}
    for row in structural_metrics.itertuples(index=False):
        part = structural_pred[
            structural_pred.scale.eq(row.scale)
            & structural_pred.subset.eq(row.subset)
            & np.isclose(structural_pred.gain, row.gain)
        ]
        value = rmse(part.future_parent_coherence.to_numpy(float), part.prediction.to_numpy(float))
        structural_values[(row.scale, row.subset, row.gain)] = value
        structural_ok &= abs(value - float(row.rmse)) < 1e-12
    check("metrics", "all fixed structural holdout RMSE values recompute", structural_ok, len(structural_values), len(structural_metrics))

    metric_ok = True
    metric_values = {}
    holdout_metrics = model_metrics[model_metrics.population.eq("holdout") & model_metrics.subset.eq("all-origins")]
    for row in holdout_metrics.itertuples(index=False):
        part = predictions[predictions.model.eq(row.model)]
        value = rmse(part.future_parent_coherence.to_numpy(float), part.prediction.to_numpy(float))
        metric_values[row.model] = value
        metric_ok &= abs(value - float(row.rmse)) < 1e-12
    check("metrics", "all flexible holdout RMSE values recompute", metric_ok, metric_values, holdout_metrics.set_index("model").rmse.to_dict())
    check("metrics", "prediction grid is complete for every model", predictions.groupby("model").size().nunique() == 1 and predictions.groupby("model").size().iloc[0] == 1528, predictions.groupby("model").size().to_dict(), "1528 each")

    def summaries_recompute(boot: pd.DataFrame, summary: pd.DataFrame, keys: list[str]) -> bool:
        ok = True
        for key, group in boot.groupby(keys, dropna=False):
            key_tuple = key if isinstance(key, tuple) else (key,)
            mask = pd.Series(True, index=summary.index)
            for name, value in zip(keys, key_tuple):
                mask &= summary[name].eq(value)
            saved = summary[mask].iloc[0]
            observed = float(group.loc[group.replicate.eq(0), "rmse_improvement"].iloc[0])
            vals = group.loc[group.replicate.ne(0), "rmse_improvement"].to_numpy(float)
            ci = np.quantile(vals, [0.025, 0.975])
            ok &= abs(observed - float(saved.observed)) < 1e-12 and np.allclose(ci, [saved.ci_low, saved.ci_high])
        return ok

    check("uncertainty", "structural identity-bootstrap summaries recompute", summaries_recompute(structural_boot, structural_boot_summary, ["focal_gain", "comparator_gain"]), len(structural_boot_summary), 2)
    check("uncertainty", "model identity-bootstrap summaries recompute", summaries_recompute(model_boot, model_boot_summary, ["focal", "comparator", "subset"]), len(model_boot_summary), 6)

    shape_ok = True
    for row in shape.itertuples(index=False):
        wide = shape_curves[shape_curves.model.eq(row.model)].pivot(index="phase", columns="series", values="median").dropna()
        corr = np.corrcoef(wide["Observed parent"], wide["Predicted parent"])[0, 1]
        ratio = np.ptp(wide["Predicted parent"]) / np.ptp(wide["Observed parent"])
        shape_ok &= abs(corr - float(row.aggregate_shape_correlation)) < 1e-12 and abs(ratio - float(row.aggregate_amplitude_ratio)) < 1e-12
    check("shape", "aggregate shape correlations and amplitude ratios recompute", shape_ok, len(shape), 6)

    observed_shift = float(shift.loc[shift.replicate.eq(0), "gain_over_additive"].iloc[0])
    null = shift.loc[shift.replicate.ne(0), "gain_over_additive"].to_numpy(float)
    shift_p = float((1 + np.sum(null >= observed_shift)) / (len(null) + 1))
    check("controls", "chronology-shift p-value recomputes", abs(shift_p - float(result["chronology_shift"]["p"])) < 1e-12, shift_p, result["chronology_shift"]["p"])
    check("controls", "parent direction inversion swaps A-to-B and B-to-A", float(result["reversal"]["max_direction_swap_error"]) < 1e-12, result["reversal"]["max_direction_swap_error"], "<1e-12")

    sb = structural_boot_summary
    exact = bool(np.isclose(selected_gain, 0.5) and len(sb) == 2 and (sb.ci_low > 0).all())
    blind = model_boot_summary[model_boot_summary.focal.eq("availability_gated") & model_boot_summary.subset.eq("all-origins")]
    inherited = bool(set(blind.comparator) == {"time_history", "additive"} and (blind.ci_low > 0).all())
    sh = shape.set_index("model")
    shape_pass = bool(
        float(sh.loc["availability_gated", "aggregate_shape_correlation"]) > float(sh.loc["time_history", "aggregate_shape_correlation"])
        and abs(float(sh.loc["availability_gated", "aggregate_amplitude_ratio"]) - 1) < abs(float(sh.loc["time_history", "aggregate_amplitude_ratio"]) - 1)
        and float(sh.loc["availability_gated", "mean_turning_agreement"]) >= float(sh.loc["time_history", "mean_turning_agreement"])
    )
    statuses = result["statuses"]
    check("claim", "exact-ratio status follows the frozen rule", exact == statuses["exact_2_to_1_ratio_supported"], exact, statuses["exact_2_to_1_ratio_supported"])
    check("claim", "inherited-availability status follows the frozen rule", inherited == statuses["inherited_phase_availability_supported"], inherited, statuses["inherited_phase_availability_supported"])
    check("claim", "shape status follows the frozen rule", shape_pass == statuses["shape_amplitude_supported"], shape_pass, statuses["shape_amplitude_supported"])
    passes = sum([exact, inherited, shape_pass])
    expected_status = "supported" if passes == 3 else "partially_supported" if passes else "not_supported_in_this_construction"
    check("claim", "overall status follows the three independent statuses", expected_status == result["status"], expected_status, result["status"])
    check("claim", "physical and external-command boundary is retained", "not unknown fuel commands" in result["claim_boundary"].lower() and "not" in result["claim_boundary"].lower(), result["claim_boundary"], "combustion-exhaust parent only")

    out = pd.DataFrame(checks)
    passed = int(out.passed.sum())
    total = int(len(out))
    payload = {
        "status": "passed" if passed == total else "failed",
        "passed": passed,
        "total": total,
        "material_caveats": [
            "The primary fixed-gain development selector contains only three stable-command trajectories.",
            "Parent Phase B is a causal historical estimator derived from parent coherence and its control-adjusted shortfall, not an independent sensor channel.",
            "Schedule-conditioned models use future externally specified command descriptors and do not predict the external command.",
        ],
        "checks": checks,
    }
    out.to_csv(RESULTS / "T474_VALIDATION_CHECKS.csv", index=False)
    (RESULTS / "T474_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"status": payload["status"], "passed": passed, "total": total}, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
