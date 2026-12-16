"""Independent structural and numerical audit for T471.

This validator deliberately does not import the analysis module. It checks the
source split, frozen event eligibility, output identities and reported metrics
directly from raw and result files.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
BOSCH = ROOT / "source" / "Bosch-Engine-Datasets" / "gengine1"
LIU = ROOT / "source" / "LiU_ICE_trainingdata"
EPA = (
    ROOT / "source" / "EPA_Honda_L15B7" / "SAE 2018-01-0319 Honda L15B7 Engine"
    / "Engine Data" / "Tier 2 Fuel - Test Data Package - 04-05-18"
    / "4- 2016 Honda 1.5L L15B7 Engine Tier 2 Fuel - Test Data.xlsx"
)

COLS = [
    "speed", "load", "lambda", "ignition", "fuel_cutoff", "particle_number",
    "co", "co2", "hc", "nox", "o2", "temp_exhaust", "temp_catalyst",
]
DEV = {10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39}
HOLD = {53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65}


def close(a: float, b: float, tol: float = 1e-10) -> bool:
    return bool(np.isfinite(a) and np.isfinite(b) and abs(a - b) <= tol)


def main() -> None:
    checks: list[dict] = []

    def check(group: str, name: str, passed: bool, observed, expected, note: str = "") -> None:
        checks.append({
            "group": group,
            "check": name,
            "passed": bool(passed),
            "observed": str(observed),
            "expected": str(expected),
            "note": note,
        })

    result = json.loads((RESULTS / "T471_RESULT.json").read_text(encoding="utf-8"))
    events = pd.read_csv(RESULTS / "T471_EVENTS.csv")
    metrics = pd.read_csv(RESULTS / "T471_EVENT_METRICS.csv")
    models = pd.read_csv(RESULTS / "T471_MODEL_METRICS.csv")
    shift = pd.read_csv(RESULTS / "T471_SHIFT_NULL.csv")
    onset = pd.read_csv(RESULTS / "T471_ONSET_ENVELOPE.csv")
    release = pd.read_csv(RESULTS / "T471_RELEASE_ENVELOPE.csv")
    phase = pd.read_csv(RESULTS / "T471_PHASE_ENVELOPE.csv")
    raw_examples = pd.read_csv(RESULTS / "T471_RAW_EXAMPLES.csv")
    liu = pd.read_csv(RESULTS / "T471_LIU_WINDOW.csv")
    epa = pd.read_csv(RESULTS / "T471_EPA_CROSSWALK.csv")

    raw_files = sorted(BOSCH.glob("*.csv"))
    ids = {int(path.stem.split("_")[1]) for path in raw_files}
    check("source", "Bosch trajectory files", len(raw_files) == 33, len(raw_files), 33)
    check("source", "Development IDs exactly frozen", ids & DEV == DEV, len(ids & DEV), 20)
    check("source", "Holdout IDs exactly frozen", ids & HOLD == HOLD, len(ids & HOLD), 13)
    check("source", "No split overlap", not (DEV & HOLD), len(DEV & HOLD), 0)
    check("source", "LiU leak files present", (LIU / "wltp_f_iml_4mm.csv").exists() and (LIU / "wltp_f_iml_6mm.csv").exists(), "present", "present")
    check("source", "EPA physical-unit workbook present", EPA.exists(), EPA.exists(), True)

    check("events", "Eligible event count", len(events) == 120, len(events), 120)
    check("events", "Development event count", int((events.split == "development").sum()) == 50, int((events.split == "development").sum()), 50)
    check("events", "Holdout event count", int((events.split == "holdout").sum()) == 70, int((events.split == "holdout").sum()), 70)
    check("events", "Minimum duration", float(events.duration_s.min()) >= 1.0, float(events.duration_s.min()), ">=1.0 s")
    check("events", "Unique event IDs", events.event_id.nunique() == len(events), events.event_id.nunique(), len(events))
    check("events", "Event metrics one-to-one", set(events.event_id) == set(metrics.event_id), metrics.event_id.nunique(), 120)

    raw_by_id: dict[int, pd.DataFrame] = {}
    eligibility_pass = 0
    for path in raw_files:
        trajectory = int(path.stem.split("_")[1])
        frame = pd.read_csv(path, header=None, names=COLS)
        frame["active"] = frame.fuel_cutoff.to_numpy(float) > 1.0
        raw_by_id[trajectory] = frame
    for event in events.itertuples(index=False):
        frame = raw_by_id[int(event.trajectory)]
        s, e = int(event.onset_index), int(event.release_index)
        ok = (
            s >= 50 and e + 100 <= len(frame)
            and bool(frame.active.iloc[s:e].all())
            and not bool(frame.active.iloc[s - 50:s].any())
            and not bool(frame.active.iloc[e:e + 100].any())
            and e - s >= 10
        )
        eligibility_pass += int(ok)
    check("events", "Raw-window eligibility reconstructed", eligibility_pass == 120, eligibility_pass, 120)

    for name, frame in [("onset", onset), ("release", release), ("phase", phase)]:
        check("outputs", f"{name} coordinate bounds", frame[frame.channel.isin(["c_fast", "c_slow", "c_a", "t_b", "f_a"])]["median"].between(0, 2).all(), "within", "[0,2]")
    phase_ca = phase[phase.channel == "c_a"].sort_values("phase")
    phase_tb = phase[phase.channel == "t_b"].sort_values("phase")
    complement_error = float(np.max(np.abs(phase_ca["median"].to_numpy() + phase_tb["median"].to_numpy() - 2)))
    check("outputs", "Displayed Time complement identity", complement_error < 1e-10, complement_error, "<1e-10", "Accounting identity only; not independent Time evidence.")
    check("outputs", "Raw examples keep physical and constructed channels", {"fuel_cutoff", "co2", "o2", "temp_exhaust", "temp_catalyst", "c_a", "t_b", "r_ab_hist"}.issubset(set(raw_examples.channel)), len(set(raw_examples.channel)), ">=8 named channels")
    check("outputs", "LiU transfer has both leak sizes", set(liu.fault.unique()) == {"4 mm leak", "6 mm leak"}, sorted(liu.fault.unique()), ["4 mm leak", "6 mm leak"])
    check("outputs", "EPA usable physical crosswalk rows", len(epa) == 190, len(epa), 190, "Rows require numeric speed and torque; unit/header rows and empty operating rows are excluded.")

    reverse_r = float(np.max(np.abs(metrics.final_r_ab - metrics.reverse_final_r_ab)))
    reverse_area = float(np.max(np.abs(metrics.orientation_area + metrics.reverse_orientation_area)))
    check("geometry", "R_AB is reversal invariant", reverse_r < 1e-10, reverse_r, "<1e-10")
    check("geometry", "Signed path area reverses", reverse_area < 1e-10, reverse_area, "<1e-10")
    hold = metrics[metrics.split == "holdout"]
    closure = float(hold.closed_within_10pct.mean())
    check("geometry", "Reported holdout closure", close(closure, result["geometry"]["holdout_closure_rate"]), closure, result["geometry"]["holdout_closure_rate"])
    check("geometry", "Retained non-closure exists", closure < 0.5, closure, "<0.5")

    observed_row = models[(models.task == "current_cutoff_reconstruction") & (models.model == "combined") & (models.population == "holdout")].iloc[0]
    observed_ap = float(observed_row.average_precision)
    check("models", "Reported reconstruction AP", close(observed_ap, result["reconstruction"]["combined"]["average_precision"]), observed_ap, result["reconstruction"]["combined"]["average_precision"])
    check("models", "Child-only reconstruction above prevalence", float(models[(models.task == "current_cutoff_reconstruction") & (models.model == "children_only") & (models.population == "holdout")].average_precision.iloc[0]) > float(observed_row.prevalence), "above", "prevalence")
    shifted = shift[shift.replicate != 0].average_precision.to_numpy(float)
    p = float((1 + np.sum(shifted >= observed_ap)) / (1 + len(shifted)))
    check("models", "Shift-null p reconstructed", close(p, result["shift_null"]["empirical_p_upper"]), p, result["shift_null"]["empirical_p_upper"])
    forecast = models[(models.task == "onset_within_next_1s") & (models.model == "combined") & (models.population == "holdout")].iloc[0]
    check("models", "Forecast is materially weaker than reconstruction", float(forecast.average_precision) < observed_ap / 4, float(forecast.average_precision), f"<{observed_ap / 4:.6f}", "Drive-cycle scheduling can still make external commands partly anticipatable.")

    required = [
        "T471_SOURCE_PROFILE.csv", "T471_EVENTS.csv", "T471_EVENT_METRICS.csv",
        "T471_ONSET_ENVELOPE.csv", "T471_RELEASE_ENVELOPE.csv", "T471_PHASE_ENVELOPE.csv",
        "T471_MODEL_METRICS.csv", "T471_MATCHED_PSEUDO_ENVELOPE.csv",
        "T471_LIU_WINDOW.csv", "T471_EPA_CROSSWALK.csv", "T471_RESULT.json",
    ]
    missing = [name for name in required if not (RESULTS / name).exists()]
    check("outputs", "Required output bundle", not missing, missing or "complete", "complete")

    passed = sum(item["passed"] for item in checks)
    total = len(checks)
    status = "PASS" if passed == total else "FAIL"
    payload = {
        "status": status,
        "passed": passed,
        "total": total,
        "failed": [item for item in checks if not item["passed"]],
        "claim_boundary": (
            "The bundle independently supports a reproducible engine interruption/recovery geometry. "
            "It does not directly observe oil, intake oxygen, repair, death, or a universal Time field."
        ),
    }
    pd.DataFrame(checks).to_csv(RESULTS / "T471_VALIDATION_CHECKS.csv", index=False)
    (RESULTS / "T471_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
