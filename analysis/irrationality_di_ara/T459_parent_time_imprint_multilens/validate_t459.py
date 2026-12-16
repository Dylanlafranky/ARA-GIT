"""Independent, explicit validation checks for T459 outputs."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def main() -> None:
    checks: list[dict] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    result = json.loads((RESULTS / "T459_RESULT.json").read_text(encoding="utf-8"))
    inventory = pd.read_csv(RESULTS / "T459_SOURCE_INVENTORY.csv")
    epochs = pd.read_csv(RESULTS / "T459_SOURCE_EPOCHS.csv")
    delays = pd.read_csv(RESULTS / "T459_DELAY_SUMMARY.csv")
    controls = pd.read_csv(RESULTS / "T459_HOLDOUT_CONTROLS.csv")
    geometry = pd.read_csv(RESULTS / "T459_ROLLING_GEOMETRY.csv")
    phase = pd.read_csv(RESULTS / "T459_PHASE_HISTORIES.csv")
    paths = pd.read_csv(RESULTS / "T459_PATH_METRICS.csv")
    bridge = pd.read_csv(RESULTS / "T459_STATIC_PARENT_BRIDGE.csv")
    artifact = json.loads((RESULTS / "artifact.json").read_text(encoding="utf-8"))
    report = RESULTS / "T459_PARENT_TIME_IMPRINT_MULTILENS_REPORT.html"

    usable = inventory[inventory.status.eq("usable real data")]
    excluded = inventory[inventory.system.eq("excluded")]
    check("Primary source tables are real and non-empty", len(usable) == 4 and usable.bytes.min() > 20_000,
          f"usable files={len(usable)}, smallest={int(usable.bytes.min())} bytes")
    check("Anti-bot responses are quarantined", len(excluded) == 4 and excluded.usable_rows_system.eq(0).all(),
          f"quarantined={len(excluded)}, analysed rows={int(excluded.usable_rows_system.sum())}")
    expected_rows = {"HE0435−1223": 884, "RXJ1131−1231": 707, "WFI2033−4723": 644}
    actual_rows = epochs.groupby("system").size().to_dict()
    check("Expected epoch counts retained", actual_rows == expected_rows, f"actual={actual_rows}")
    split_counts = epochs.groupby(["system", "split"]).season.nunique().unstack(fill_value=0)
    check("Every primary system has three holdout seasons", split_counts.holdout.eq(3).all(),
          split_counts.to_dict().__repr__())
    check("Eight non-reference branches evaluated", len(delays) == 8 and delays.branch.nunique() >= 3,
          f"branches={len(delays)}")
    check("Five frozen controls per branch", len(controls) == 40 and controls.groupby(["system", "image"]).size().eq(5).all(),
          f"control rows={len(controls)}")
    check("Seven branches beat zero lag on holdout", int((delays.holdout_improvement_pct > 0).sum()) == 7,
          f"improving={int((delays.holdout_improvement_pct > 0).sum())}/8")
    med_error = float(delays.absolute_error_days.median())
    check("Published-delay comparison recomputes", np.isclose(med_error, result["median_absolute_published_delay_error_days"]),
          f"median absolute difference={med_error:.3f} d")
    check("All learned delays lie inside frozen scan", delays.learned_delay_days.between(-120, 120).all(),
          f"range={delays.learned_delay_days.min():.1f}..{delays.learned_delay_days.max():.1f} d")
    check("Independent coordinates are bounded", geometry.light_coherence_ara.between(0, 2).all() and geometry.connection_residual_ara.between(0, 2).all(),
          f"C_L={geometry.light_coherence_ara.min():.3f}..{geometry.light_coherence_ara.max():.3f}; Γ_C={geometry.connection_residual_ara.min():.3f}..{geometry.connection_residual_ara.max():.3f}")
    deviation = float(np.max(np.abs(geometry.light_coherence_ara + geometry.connection_residual_ara - 2.0)))
    check("Coordinates are not forced complements", deviation > 0.25, f"max |C_L + Γ_C − 2|={deviation:.3f}")
    trajectory_sizes = phase.groupby(["system", "split", "instrument", "season"]).size()
    check("Every trajectory retains at least seven local phase bins", trajectory_sizes.min() >= 7,
          f"minimum bins={int(trajectory_sizes.min())}")
    chronological = paths[paths.ordering.eq("chronological")].set_index(["system", "split", "instrument", "season"])
    reversed_path = paths[paths.ordering.eq("time reversed")].set_index(["system", "split", "instrument", "season"])
    joined = chronological.join(reversed_path, lsuffix="_f", rsuffix="_r")
    # Return ratio is intentionally directional because maximum excursion is
    # measured from the chosen start. Unsigned geometric invariants are path
    # length, endpoint separation, absolute turn and enclosed area.
    shape_same = all(
        np.allclose(joined[f"{field}_f"], joined[f"{field}_r"], rtol=1e-9, atol=1e-9)
        for field in ("path_length", "endpoint_distance", "total_abs_turn_rad", "loop_area_norm")
    )
    # Signed angles are circular: +pi and -pi (or values one full 2pi apart)
    # represent the same reversal at the branch cut.
    orientation_residual = np.angle(np.exp(1j * (joined.signed_turn_rad_f + joined.signed_turn_rad_r)))
    sign_flips = np.allclose(orientation_residual, 0.0, rtol=1e-9, atol=1e-9)
    check("Time reversal preserves unsigned shape", shape_same, f"compared paths={len(joined)}")
    check("Time reversal flips orientation", sign_flips, f"compared paths={len(joined)}")
    check("PG1115 remains static-only", bridge[bridge.system.eq("PG1115+080")].learned_delay_days.isna().all(),
          f"PG rows={len(bridge[bridge.system.eq('PG1115+080')])}")
    check("Distance bridge is labelled non-independent", bridge.role.str.contains("not independent|static comparison", regex=True).all(),
          f"bridge rows={len(bridge)}")
    max_rows = max(len(rows) for rows in artifact["snapshot"]["datasets"].values())
    check("Portable datasets stay within reader bound", max_rows <= 2000, f"maximum rows={max_rows}")
    check("Artifact contains all promised visuals", len(artifact["manifest"]["charts"]) == 23 and len(artifact["manifest"]["tables"]) == 5,
          f"charts={len(artifact['manifest']['charts'])}, tables={len(artifact['manifest']['tables'])}")
    check("Portable report exists and is substantive", report.exists() and report.stat().st_size > 500_000,
          f"bytes={report.stat().st_size if report.exists() else 0}")

    passed = sum(item["passed"] for item in checks)
    payload = {"test": "T459", "passed": passed, "total": len(checks), "all_passed": passed == len(checks), "checks": checks}
    (RESULTS / "T459_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
