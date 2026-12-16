"""Independent computational checks for T457."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def add(checks: list[dict], name: str, passed: bool, detail: str) -> None:
    checks.append({"check": name, "passed": bool(passed), "detail": detail})


def main() -> None:
    checks: list[dict] = []
    result = json.loads((RESULTS / "T457_RESULT.json").read_text(encoding="utf-8"))
    frames = pd.read_csv(RESULTS / "T457_CONSTANT_FRAMES.csv")
    branches = pd.read_csv(RESULTS / "T457_BRANCH_VECTORS.csv")
    events = pd.read_csv(RESULTS / "T457_CONSTANT_EVENTS.csv")
    parent_ticks = pd.read_csv(RESULTS / "T457_PARENT_TICKS.csv")
    dynamic = pd.read_csv(RESULTS / "T457_DYNAMIC_HALF_TRAVERSALS.csv")
    dynamic_events = pd.read_csv(RESULTS / "T457_DYNAMIC_EVENTS.csv")
    controls = pd.read_csv(RESULTS / "T457_CONTROL_METRICS.csv")

    add(
        checks,
        "constant ARA diameter closes",
        bool(np.allclose(frames.x_parent + frames.x_child, 2.0, atol=1e-12)),
        f"max error={np.max(np.abs(frames.x_parent + frames.x_child - 2.0)):.3g}",
    )
    add(
        checks,
        "both retained branch speeds equal c",
        bool(np.allclose(branches.speed_fraction_c, 1.0, atol=1e-12)),
        f"max normalized speed error={np.max(np.abs(branches.speed_fraction_c - 1.0)):.3g}",
    )
    expected_angle = np.degrees(np.arccos(np.clip(frames.x_parent - 1.0, -1.0, 1.0)))
    add(
        checks,
        "branch angle and ARA coordinate agree",
        bool(np.allclose(expected_angle, frames.branch_angle_deg, atol=1e-12)),
        f"max angle error={np.max(np.abs(expected_angle - frames.branch_angle_deg)):.3g} degrees",
    )
    alternating = events.groupby("perception").mirror.apply(lambda s: np.array_equal(s.to_numpy(), np.arange(len(s)) % 2))
    add(
        checks,
        "reflection rows retain alternating child handovers",
        bool(alternating.all()),
        f"perceptions checked={len(alternating)}; events per perception={events.event.nunique()}",
    )
    expected_parent_rows = events[events.event.mod(2).eq(0)]
    add(
        checks,
        "parent ticks are compressed only from complete child pairs",
        len(parent_ticks) == len(expected_parent_rows) and bool((parent_ticks.event.mod(2) == 0).all()),
        f"parent rows={len(parent_ticks)} from event rows={len(events)}",
    )
    add(
        checks,
        "dynamic local ARA diameters close",
        bool(
            np.allclose(dynamic.ara_sum_observer1, 2.0, atol=1e-12)
            and np.allclose(dynamic.ara_sum_observer2, 2.0, atol=1e-12)
        ),
        f"max error={result['max_dynamic_ara_closure_error']:.3g}",
    )
    max_lorentz_error = max(
        np.max(np.abs(dynamic_events.ct_reconstruction_error_metres)),
        np.max(np.abs(dynamic_events.x_reconstruction_error_metres)),
    )
    add(
        checks,
        "Observer 2 event history reconstructs from Observer 1 plus relation",
        max_lorentz_error < 1e-10,
        f"max Lorentz reconstruction error={max_lorentz_error:.3g} metres",
    )
    live = controls.loc[controls.control.eq("Live signed relation"), "mae"].iloc[0]
    destroyed = controls.loc[~controls.control.eq("Live signed relation"), "mae"]
    add(
        checks,
        "live signed relation beats all destroyed-information controls",
        live < 1e-12 and bool((destroyed > live + 1e-3).all()),
        f"live MAE={live:.3g}; smallest control MAE={destroyed.min():.6f}",
    )
    add(
        checks,
        "claim boundary records zero empirical observations",
        result["empirical_observations"] == 0 and "synthetic" in result["test_type"],
        f"empirical observations={result['empirical_observations']}; type={result['test_type']}",
    )

    artifact_path = RESULTS / "artifact.json"
    artifact_ok = False
    artifact_detail = "artifact not yet built"
    if artifact_path.exists():
        artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
        datasets = artifact.get("snapshot", {}).get("datasets", {})
        max_rows = max((len(rows) for rows in datasets.values()), default=0)
        artifact_ok = (
            artifact.get("surface") == "report"
            and len(artifact.get("manifest", {}).get("charts", [])) >= 12
            and bool(artifact.get("manifest", {}).get("blocks"))
            and max_rows <= 2000
            and artifact_path.stat().st_size < 4_000_000
        )
        artifact_detail = f"charts={len(artifact.get('manifest', {}).get('charts', []))}; max rows={max_rows}; bytes={artifact_path.stat().st_size}"
    add(checks, "bounded visual report artifact", artifact_ok, artifact_detail)

    payload = {
        "test": "T457",
        "checks_passed": int(sum(c["passed"] for c in checks)),
        "checks_total": len(checks),
        "all_passed": bool(all(c["passed"] for c in checks)),
        "assessment": (
            "Exact calibration verified; synthetic extension is mechanism-only"
            if all(c["passed"] for c in checks)
            else "Do not share until failed computational checks are resolved"
        ),
        "checks": checks,
    }
    (RESULTS / "T457_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()

