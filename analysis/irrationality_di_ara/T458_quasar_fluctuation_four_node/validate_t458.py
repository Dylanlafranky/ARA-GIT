"""Independent computational, source and claim-boundary checks for T458."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
SOURCE = ROOT / "source" / "J_MNRAS_465_4914_fig2.tsv"
EXPECTED_HASH = "f4c3d963adad413f03d76d3c9fcbc149e01dd9eed3028781dd7544d92014b30a"


def add(checks: list[dict], name: str, passed: bool, detail: str) -> None:
    checks.append({"check": name, "passed": bool(passed), "detail": detail})


def main() -> None:
    checks: list[dict] = []
    result = json.loads((RESULTS / "T458_RESULT.json").read_text(encoding="utf-8"))
    epochs = pd.read_csv(RESULTS / "T458_SOURCE_EPOCHS.csv")
    raw = pd.read_csv(RESULTS / "T458_RAW_LIGHT_CURVES_LONG.csv")
    seasons = pd.read_csv(RESULTS / "T458_SEASON_SUMMARY.csv")
    delays = pd.read_csv(RESULTS / "T458_DELAY_SUMMARY.csv")
    controls = pd.read_csv(RESULTS / "T458_HOLDOUT_CONTROLS.csv")
    geometry = pd.read_csv(RESULTS / "T458_ROLLING_GEOMETRY.csv")

    observed_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    add(checks, "verbatim public source hash", observed_hash == EXPECTED_HASH, observed_hash)
    add(
        checks,
        "source row and four-child retention",
        len(epochs) == 884 and len(raw) == 4 * len(epochs) and set(raw.image) == {"A", "B", "C", "D"},
        f"epochs={len(epochs)}; long rows={len(raw)}; images={sorted(raw.image.unique())}",
    )
    add(
        checks,
        "chronological split follows frozen season rule",
        epochs.season.nunique() == 13
        and epochs.loc[epochs.split.eq("development"), "season"].nunique() == 9
        and epochs.loc[epochs.split.eq("holdout"), "season"].nunique() == 4
        and epochs.loc[epochs.split.eq("development"), "MHJD"].max()
        < epochs.loc[epochs.split.eq("holdout"), "MHJD"].min(),
        f"seasons={epochs.season.nunique()}; development={len(epochs[epochs.split.eq('development')])}; holdout={len(epochs[epochs.split.eq('holdout')])}",
    )
    add(
        checks,
        "source season summaries reconcile",
        int(seasons.epochs.sum()) == len(epochs)
        and np.isclose(seasons.start_mhjd.min(), epochs.MHJD.min())
        and np.isclose(seasons.end_mhjd.max(), epochs.MHJD.max()),
        f"season row sum={int(seasons.epochs.sum())}; source rows={len(epochs)}",
    )

    learned = delays.set_index("image").learned_delay_days
    published = delays.set_index("image").published_delay_days
    add(
        checks,
        "B-relative coordinate conversion retains branch orientation",
        bool(np.all(np.sign(learned) == np.sign(published))),
        "; ".join(f"{image}: learned {learned[image]:+.1f} d vs published {published[image]:+.1f} d" for image in learned.index),
    )
    add(
        checks,
        "reported median delay difference reconciles",
        np.isclose(result["median_absolute_delay_error_days"], np.median(np.abs(learned - published))),
        f"reported={result['median_absolute_delay_error_days']:.3f} d; recomputed={np.median(np.abs(learned-published)):.3f} d",
    )

    live = controls[controls.control.eq("Learned live delay")].set_index("image")
    zero = controls[controls.control.eq("Zero delay")].set_index("image")
    wrong = controls[controls.control.eq("Wrong sign")].set_index("image")
    shuffled = controls[controls.control.eq("Chronology shuffled")].set_index("image")
    add(
        checks,
        "learned timing beats zero lag on every holdout child",
        bool((live.dispersion_mag < zero.dispersion_mag).all()),
        "; ".join(f"{image}: {live.loc[image,'dispersion_mag']:.5f} < {zero.loc[image,'dispersion_mag']:.5f}" for image in live.index),
    )
    add(
        checks,
        "orientation and chronology controls are worse",
        bool((live.dispersion_mag < wrong.dispersion_mag).all() and (live.dispersion_mag < shuffled.dispersion_mag).all()),
        f"max live={live.dispersion_mag.max():.5f}; min wrong={wrong.dispersion_mag.min():.5f}; min shuffled={shuffled.dispersion_mag.min():.5f}",
    )
    add(
        checks,
        "holdout matched rows remain substantive",
        bool((live.matched >= 150).all()),
        "; ".join(f"{image}: {int(live.loc[image,'matched'])}" for image in live.index),
    )

    in_bounds = geometry[["light_coherence_ara", "connection_residual_ara"]].ge(0).all().all() and geometry[
        ["light_coherence_ara", "connection_residual_ara"]
    ].le(2).all().all()
    forced_closure = np.allclose(geometry.light_coherence_ara + geometry.connection_residual_ara, 2.0, atol=1e-6)
    add(
        checks,
        "candidate lower Di-ARA axes are bounded but not forced complements",
        bool(in_bounds and not forced_closure),
        f"rows={len(geometry)}; median sum={(geometry.light_coherence_ara + geometry.connection_residual_ara).median():.3f}; exact forced closure={forced_closure}",
    )
    add(
        checks,
        "Time child display coordinate remains local 0–2",
        bool(delays.time_child_ara.between(0, 2).all() and np.isclose(delays.time_child_ara.max(), 2.0)),
        "; ".join(f"{row.image}: {row.time_child_ara:.3f}" for row in delays.itertuples()),
    )
    add(
        checks,
        "claim boundary keeps expansion node external",
        result["external_node"] == "Sexp_Ba"
        and "does not observe a parent Space-expansion waveform" in result["claim_boundary"],
        result["claim_boundary"],
    )

    artifact_path = RESULTS / "artifact.json"
    report_path = RESULTS / "T458_QUASAR_FLUCTUATION_FOUR_NODE_REPORT.html"
    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    datasets = artifact.get("snapshot", {}).get("datasets", {})
    charts = artifact.get("manifest", {}).get("charts", [])
    tables = artifact.get("manifest", {}).get("tables", [])
    add(
        checks,
        "bounded graph-heavy portable artifact",
        artifact.get("surface") == "report"
        and len(charts) >= 18
        and len(tables) >= 4
        and max(len(rows) for rows in datasets.values()) < 2000
        and artifact_path.stat().st_size < 4_000_000,
        f"charts={len(charts)}; tables={len(tables)}; max rows={max(len(rows) for rows in datasets.values())}; artifact bytes={artifact_path.stat().st_size}",
    )
    html = report_path.read_text(encoding="utf-8")
    add(
        checks,
        "portable HTML contains key identities and coordinate amendment",
        report_path.exists()
        and "T458" in html
        and "Coordinate correction recorded explicitly" in html
        and "Missing Parent Wave" in html
        and "Four-node identity and evidence audit" in html,
        f"html bytes={report_path.stat().st_size}",
    )
    add(
        checks,
        "independent static visual QA outputs exist",
        (RESULTS / "T458_QA_TIMING.png").stat().st_size > 100_000
        and (RESULTS / "T458_QA_GEOMETRY.png").stat().st_size > 100_000,
        f"timing bytes={(RESULTS / 'T458_QA_TIMING.png').stat().st_size}; geometry bytes={(RESULTS / 'T458_QA_GEOMETRY.png').stat().st_size}",
    )

    payload = {
        "test": "T458",
        "checks_passed": int(sum(check["passed"] for check in checks)),
        "checks_total": len(checks),
        "all_passed": bool(all(check["passed"] for check in checks)),
        "assessment": (
            "Real child-scale timing and claim boundary independently verified"
            if all(check["passed"] for check in checks)
            else "Do not share until failed computational checks are resolved"
        ),
        "checks": checks,
    }
    (RESULTS / "T458_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()

