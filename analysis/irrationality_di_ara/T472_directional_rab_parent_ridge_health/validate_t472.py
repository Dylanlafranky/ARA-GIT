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


def main() -> None:
    result = json.loads((RESULTS / "T472_RESULT.json").read_text(encoding="utf-8"))
    saved_events = pd.read_csv(RESULTS / "T472_EVENTS.csv")
    raw_events = eligible_from_raw()
    metrics = pd.read_csv(RESULTS / "T472_MODEL_METRICS.csv")
    boot = pd.read_csv(RESULTS / "T472_BOOTSTRAP.csv")
    boot_summary = pd.read_csv(RESULTS / "T472_BOOTSTRAP_SUMMARY.csv")
    shift = pd.read_csv(RESULTS / "T472_SHIFT_NULL.csv")
    reversal = pd.read_csv(RESULTS / "T472_REVERSAL.csv")
    crossings = pd.read_csv(RESULTS / "T472_CROSSINGS.csv")
    leads = pd.read_csv(RESULTS / "T472_CHILD_PARENT_LEADS.csv")
    pseudo = pd.read_csv(RESULTS / "T472_MATCHED_PSEUDO_ENVELOPE.csv")
    equality = pd.read_csv(RESULTS / "T472_EQUALITY_BAND_SAMPLE.csv")

    checks = []

    def check(group, name, passed, observed, expected, note=""):
        checks.append({"group": group, "check": name, "passed": bool(passed), "observed": str(observed), "expected": str(expected), "note": note})

    raw_key = raw_events[["event_id", "trajectory", "split", "onset_index", "release_index"]].astype(str)
    saved_key = saved_events[["event_id", "trajectory", "split", "onset_index", "release_index"]].astype(str)
    check("source", "raw event eligibility matches saved", raw_key.equals(saved_key), len(saved_key), len(raw_key))
    observed_event_ids = {
        "development": set(saved_events[saved_events.split.eq("development")].trajectory),
        "holdout": set(saved_events[saved_events.split.eq("holdout")].trajectory),
    }
    split_ok = observed_event_ids["development"] <= DEV and observed_event_ids["holdout"] <= HOLDOUT
    check("source", "eligible-event trajectories respect source split", split_ok, {k: len(v) for k, v in observed_event_ids.items()}, "subsets of 20 development and 13 holdout source trajectories", "Eleven source trajectories contain no eligible cutoff window and remain part of the reference/source audit.")
    check("source", "all 33 raw files are present", len(list(BOSCH.glob("*.csv"))) == 33, len(list(BOSCH.glob("*.csv"))), 33)

    expected_models = {"persistence", "parent_controls", "instantaneous_ab", "gross_exchange", "directed_rab"}
    check("models", "complete model/horizon/population grid", len(metrics) == 40 and set(metrics.model) == expected_models and set(metrics.horizon_s) == {0.5, 1.0, 2.0, 5.0} and set(metrics.population) == {"development", "holdout"}, len(metrics), 40)
    check("models", "finite nonnegative RMSE and MAE", np.isfinite(metrics[["rmse", "mae"]].to_numpy()).all() and (metrics[["rmse", "mae"]] >= 0).all().all(), metrics[["rmse", "mae"]].min().min(), ">=0 and finite")

    primary = metrics[metrics.population.eq("holdout") & metrics.horizon_s.eq(1.0)].set_index("model")
    improvement = float(primary.loc["gross_exchange", "rmse"] - primary.loc["directed_rab", "rmse"])
    stored_improvement = float(result["primary_1s"]["rmse_improvement_directed_over_gross"])
    check("models", "primary improvement recomputes", abs(improvement - stored_improvement) < 1e-12, improvement, stored_improvement)

    bs = boot[boot.horizon_s.eq(1.0)]
    observed_bs = float(bs.loc[bs.replicate.eq(0), "rmse_improvement"].iloc[0])
    ci = np.quantile(bs.loc[bs.replicate.ne(0), "rmse_improvement"], [0.025, 0.975])
    bs_saved = boot_summary[boot_summary.horizon_s.eq(1.0)].iloc[0]
    check("uncertainty", "bootstrap observed and interval recompute", abs(observed_bs - bs_saved.observed) < 1e-12 and np.allclose(ci, [bs_saved.ci_low, bs_saved.ci_high]), [observed_bs, *ci], [bs_saved.observed, bs_saved.ci_low, bs_saved.ci_high])

    obs_shift = float(shift.loc[shift.replicate.eq(0), "rmse_improvement"].iloc[0])
    null = shift.loc[shift.replicate.ne(0), "rmse_improvement"].to_numpy(float)
    p = float((1 + np.sum(null >= obs_shift)) / (len(null) + 1))
    check("controls", "circular-shift p recomputes", abs(p - result["primary_1s"]["circular_shift_p"]) < 1e-12, p, result["primary_1s"]["circular_shift_p"])
    check("controls", "reversal swaps directions", reversal.swap_error.max() < 1e-12 and reversal.beta_sign_error.max() < 1e-12, [reversal.swap_error.max(), reversal.beta_sign_error.max()], "both <1e-12")

    supported = bool(improvement > 0 and ci[0] > 0 and p <= 0.05)
    expected_status = "supported_partial_coherence_calibration" if supported else "directional_warning_not_supported"
    check("claim", "status follows frozen three-part rule", supported == result["primary_1s"]["supported"] and result["status"] == expected_status, [supported, result["status"]], expected_status)
    check("claim", "functional-health boundary retained", "no torque" in result["claim_boundary"].lower(), result["claim_boundary"], "explicit absence of torque/function")

    check("geometry", "crossing stages are valid", set(crossings.stage.dropna().unique()) <= {"pre-cut", "cutoff", "restoration"}, sorted(crossings.stage.dropna().unique()), "three frozen stages")
    check("geometry", "every holdout event has a crossing", crossings[crossings.split.eq("holdout")].event_id.nunique() == 70, crossings[crossings.split.eq("holdout")].event_id.nunique(), 70, "descriptive recurrence only")
    check("geometry", "equality sample obeys frozen band", equality.phase_gap.abs().max() <= 0.1000000001, equality.phase_gap.abs().max(), "<=0.10")
    check("lead", "all holdout events are evaluable", leads[leads.split.eq("holdout")].child_lead_s.notna().sum() == 70, leads[leads.split.eq("holdout")].child_lead_s.notna().sum(), 70)

    holdout_pseudo = pseudo[pseudo.split.eq("holdout")]
    counts_ok = holdout_pseudo.groupby(["kind", "relative_s", "channel"])["count"].first().eq(70).all()
    check("controls", "matched pseudo envelope covers all holdout events", counts_ok, holdout_pseudo["count"].min(), 70)

    out = pd.DataFrame(checks)
    passed = int(out.passed.sum())
    total = int(len(out))
    write = {"status": "passed" if passed == total else "failed", "passed": passed, "total": total, "checks": checks}
    out.to_csv(RESULTS / "T472_VALIDATION_CHECKS.csv", index=False)
    (RESULTS / "T472_VALIDATION.json").write_text(json.dumps(write, indent=2), encoding="utf-8")
    print(json.dumps({"status": write["status"], "passed": passed, "total": total}, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
