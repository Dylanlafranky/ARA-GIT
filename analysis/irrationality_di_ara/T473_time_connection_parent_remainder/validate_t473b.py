"""Independent saved-result audit for T473B (does not import the analysis)."""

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
        for start, end in contiguous(active):
            if end - start < MIN_ACTIVE or start < PRE or end + POST > len(arr):
                continue
            if active[start - PRE:start].any() or active[end:end + POST].any():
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
    result = json.loads((RESULTS / "T473B_RESULT.json").read_text(encoding="utf-8"))
    saved_events = pd.read_csv(RESULTS / "T473B_EVENTS.csv")
    raw_events = eligible_from_raw()
    cv_pred = pd.read_csv(RESULTS / "T473B_SCALE_SELECTION_PREDICTIONS.csv")
    metrics = pd.read_csv(RESULTS / "T473B_MODEL_METRICS.csv")
    forecasts = pd.read_csv(RESULTS / "T473B_SELECTED_SCALE_FORECAST_ROWS.csv")
    predictions = pd.read_csv(RESULTS / "T473B_SELECTED_SCALE_PREDICTIONS.csv")
    boot = pd.read_csv(RESULTS / "T473B_BOOTSTRAP.csv")
    boot_summary = pd.read_csv(RESULTS / "T473B_BOOTSTRAP_SUMMARY.csv")
    shift = pd.read_csv(RESULTS / "T473B_SHIFT_NULL.csv")
    reversal = pd.read_csv(RESULTS / "T473B_REVERSAL.csv")

    checks: list[dict] = []

    def check(group, name, passed, observed, expected, note=""):
        checks.append({"group": group, "check": name, "passed": bool(passed), "observed": str(observed), "expected": str(expected), "note": note})

    cols = ["event_id", "trajectory", "split", "onset_index", "release_index"]
    check("source", "raw event eligibility matches saved", raw_events[cols].astype(str).equals(saved_events[cols].astype(str)), len(saved_events), len(raw_events))
    check("source", "all 33 raw files are present", len(list(BOSCH.glob("*.csv"))) == 33, len(list(BOSCH.glob("*.csv"))), 33)
    split_ok = set(saved_events[saved_events.split.eq("development")].trajectory) <= DEV and set(saved_events[saved_events.split.eq("holdout")].trajectory) <= HOLDOUT
    check("source", "event trajectories respect frozen source split", split_ok, saved_events.groupby("split").trajectory.nunique().to_dict(), "subsets of source-authored development/holdout trajectories")

    cv_rows = []
    for scale in ["2x", "4x"]:
        p = cv_pred[cv_pred.scale.eq(scale)]
        y = p.future_parent_displacement.to_numpy(float)
        rb = rmse(y, p.baseline_prediction.to_numpy(float))
        rf = rmse(y, p.full_prediction.to_numpy(float))
        skill = (rb - rf) / rb
        cv_rows.append((scale, len(p), rb, rf, skill))
    cv_rows.sort(key=lambda x: (-x[4], x[3], x[0]))
    check("selection", "candidate scales use identical development origins", cv_rows[0][1] == cv_rows[1][1] == 1366, [x[1] for x in cv_rows], [1366, 1366])
    check("selection", "candidate scales use identical origin keys", set(map(tuple, cv_pred[cv_pred.scale.eq("2x")][["event_id", "trajectory", "source_index"]].to_numpy())) == set(map(tuple, cv_pred[cv_pred.scale.eq("4x")][["event_id", "trajectory", "source_index"]].to_numpy())), "key sets compared", "equal")
    check("selection", "normalized-skill rule selects saved parent scale", cv_rows[0][0] == result["selected_scale"] == "4x", [cv_rows[0][0], cv_rows[0][4]], result["selected_scale"])
    check("selection", "selected horizon is four child wavelengths", abs(float(result["wavelength"]["candidate_windows"]["4x"]["seconds"]) - 4 * float(result["wavelength"]["child_wavelength_s"])) < 1e-12, result["wavelength"]["candidate_windows"]["4x"]["seconds"], 4 * result["wavelength"]["child_wavelength_s"])

    check("causality", "future index is strictly after source index", (forecasts.target_index > forecasts.source_index).all(), int((forecasts.target_index - forecasts.source_index).min()), ">0")
    check("causality", "selected parent horizon is exactly 116 samples", (forecasts.target_index - forecasts.source_index).eq(116).all(), sorted((forecasts.target_index - forecasts.source_index).unique()), [116])
    check("causality", "development and holdout trajectories are disjoint", set(forecasts[forecasts.split.eq("development")].trajectory).isdisjoint(set(forecasts[forecasts.split.eq("holdout")].trajectory)), "disjoint", True)
    feature_cols = ["parent_displacement", "p_ab", "q_c", "r_a_to_b", "r_b_to_a", "te_remainder", "zero_input_remainder", "inertia_remainder"]
    check("features", "selected causal feature rows are finite", np.isfinite(forecasts[feature_cols].to_numpy(float)).all(), len(forecasts), "all finite")

    selected = metrics[metrics.horizon_kind.eq("scale") & metrics.scale.eq("4x") & metrics.population.eq("holdout")].set_index("model")
    metric_ok = True
    recomputed = {}
    for model in selected.index:
        p = predictions[predictions.model.eq(model)]
        value = rmse(p.future_parent_displacement.to_numpy(float), p.prediction.to_numpy(float))
        recomputed[model] = value
        metric_ok &= abs(value - float(selected.loc[model, "rmse"])) < 1e-12
    check("models", "all selected-scale holdout RMSE values recompute", metric_ok, recomputed, selected.rmse.to_dict())
    check("models", "prediction row grid is complete", len(predictions) == 1528 * 6 and predictions.groupby("model").size().eq(1528).all(), len(predictions), 9168)

    bs_saved = boot_summary.set_index("comparator")
    boot_ok = True
    for comparator in bs_saved.index:
        p = boot[(boot.comparator.eq(comparator)) & boot.replicate.ne(0)].rmse_improvement.to_numpy(float)
        obs = float(boot[(boot.comparator.eq(comparator)) & boot.replicate.eq(0)].rmse_improvement.iloc[0])
        ci = np.quantile(p, [0.025, 0.975])
        boot_ok &= abs(obs - float(bs_saved.loc[comparator, "observed"])) < 1e-12 and np.allclose(ci, [bs_saved.loc[comparator, "ci_low"], bs_saved.loc[comparator, "ci_high"]])
    check("uncertainty", "identity-bootstrap summaries recompute", boot_ok, len(boot), "all comparators")

    observed_shift = float(shift.loc[shift.replicate.eq(0), "gain_over_connection"].iloc[0])
    null = shift.loc[shift.replicate.ne(0), "gain_over_connection"].to_numpy(float)
    shift_p = float((1 + np.sum(null >= observed_shift)) / (len(null) + 1))
    check("controls", "history-shift p-value recomputes", abs(shift_p - float(result["shift_alignment"]["p"])) < 1e-12, shift_p, result["shift_alignment"]["p"])
    check("controls", "time reversal swaps directional histories", reversal.swap_error.max() < 1e-12 and reversal.beta_sign_error.max() < 1e-12, [reversal.swap_error.max(), reversal.beta_sign_error.max()], "both <1e-12")

    full = float(selected.loc["joint_remainder", "rmse"])
    better_single = min(["connection", "time_history"], key=lambda m: float(selected.loc[m, "rmse"]))
    full_supported = bool(
        full < float(selected.loc["clock_parent", "rmse"])
        and full < float(selected.loc["connection", "rmse"])
        and full < float(selected.loc["time_history", "rmse"])
        and float(bs_saved.loc[better_single, "ci_low"]) > 0
        and float(selected.loc["joint_remainder", "brier"]) < float(selected.loc["clock_parent", "brier"])
        and shift_p <= 0.05
    )
    rem_supported = bool(float(bs_saved.loc["joint_no_remainder", "observed"]) > 0 and float(bs_saved.loc["joint_no_remainder", "ci_low"]) > 0)
    check("claim", "joint support status follows frozen rule", full_supported == result["supported"] and result["status"] == ("joint_prediction_supported" if full_supported else "joint_prediction_not_supported"), [full_supported, result["status"]], "frozen rule")
    check("claim", "remainder support follows frozen rule", rem_supported == result["remainder_supported"], rem_supported, result["remainder_supported"])
    check("claim", "physical boundary is retained", "not external fuel commands" in result["claim_boundary"].lower() and "not" in result["claim_boundary"].lower(), result["claim_boundary"], "combustion-exhaust response only")

    out = pd.DataFrame(checks)
    passed = int(out.passed.sum())
    total = int(len(out))
    payload = {"status": "passed" if passed == total else "failed", "passed": passed, "total": total, "checks": checks}
    out.to_csv(RESULTS / "T473B_VALIDATION_CHECKS.csv", index=False)
    (RESULTS / "T473B_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"status": payload["status"], "passed": passed, "total": total}, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

