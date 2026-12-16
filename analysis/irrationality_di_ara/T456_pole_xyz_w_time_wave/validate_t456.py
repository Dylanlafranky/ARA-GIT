"""Independent computational validation for T456 outputs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
EOP = ROOT.parent / "T455_two_clock_polar_motion" / "results" / "T455_DAILY_IERS_1984_NOW.csv"
EAM = ROOT / "source" / "esm_gfz"
ARCSEC_TO_RAD = np.pi / (180.0 * 3600.0)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def metric(actual: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    error = pred - actual
    denom = np.sum((actual - actual.mean()) ** 2)
    return {
        "n": int(len(actual)),
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "bias": float(np.mean(error)),
        "r2": float(1 - np.sum(error**2) / denom) if denom else np.nan,
    }


def add(checks: list[dict], name: str, passed: bool, detail: str) -> None:
    checks.append({"check": name, "passed": bool(passed), "detail": detail})


def main() -> None:
    checks: list[dict] = []
    result = json.loads((RESULTS / "T456_RESULT.json").read_text(encoding="utf-8"))
    daily = pd.read_csv(RESULTS / "T456_DAILY_XYZW.csv", parse_dates=["date"])
    windows = pd.read_csv(RESULTS / "T456_SCALE_WINDOWS.csv", parse_dates=["start_date", "end_date"])
    ledger = pd.read_csv(RESULTS / "T456_FORECAST_LEDGER.csv", parse_dates=["end_date", "target_end_date"])
    metrics = pd.read_csv(RESULTS / "T456_FORECAST_METRICS.csv")
    controls = pd.read_csv(RESULTS / "T456_W_FALSE_TIME_CONTROLS.csv")
    energy = pd.read_csv(RESULTS / "T456_COMPONENT_ENERGY.csv")
    gates = pd.read_csv(RESULTS / "T456_FROZEN_GATES.csv")
    manifest = pd.read_csv(RESULTS / "T456_EAM_SOURCE_MANIFEST.csv")

    add(checks, "EOP source checksum", sha256(EOP) == result["eop_source_sha256"], sha256(EOP))
    gaps = daily.date.diff().dropna().dt.days
    add(
        checks,
        "daily EOP sequence is chronological and gap-free",
        bool((gaps == 1).all()),
        f"rows={len(daily)}; {daily.date.min().date()} to {daily.date.max().date()}",
    )

    expected_z = np.sqrt(np.maximum(1 - (daily.pole_x * ARCSEC_TO_RAD) ** 2 - (daily.pole_y * ARCSEC_TO_RAD) ** 2, 0))
    z_diff = float(np.max(np.abs(expected_z - daily.z_space)))
    expected_deflection = (1 - expected_z) * 1e12
    z_deflection_diff = float(np.max(np.abs(expected_deflection - daily.z_deflection_ppt)))
    add(
        checks,
        "spatial Z is exactly the declared dependent sphere completion",
        z_diff < 1e-14 and z_deflection_diff < 1e-10,
        f"max z diff={z_diff:.3g}; max deflection diff={z_deflection_diff:.3g} ppt",
    )

    w_rows = daily.dropna(subset=["w_phase_rad", "w_ara"])
    expected_w = 1 + w_rows.w_phase_rad / np.pi
    w_diff = float(np.max(np.abs(expected_w - w_rows.w_ara)))
    add(
        checks,
        "candidate W uses the declared wrapped phase 0-2 map",
        w_diff < 1e-14 and bool(w_rows.w_ara.between(0, 2).all()),
        f"max diff={w_diff:.3g}; valid fraction={len(w_rows)/len(daily):.4f}",
    )

    chronology = bool((ledger.target_end_date > ledger.end_date).all())
    frozen_splits = (
        (ledger.split.eq("development") & ledger.target_end_date.le("2008-12-31"))
        | (ledger.split.eq("validation") & ledger.target_end_date.between("2009-01-01", "2016-12-31"))
        | (ledger.split.eq("holdout") & ledger.target_end_date.ge("2017-01-01"))
    )
    add(
        checks,
        "forecasts are prospective with target-date splits",
        chronology and bool(frozen_splits.all()),
        f"rows={len(ledger)}; minimum target lead={(ledger.target_end_date-ledger.end_date).dt.days.min()} days",
    )

    max_metric_diff = 0.0
    counts_match = True
    for row in metrics.itertuples(index=False):
        selected = ledger[
            ledger.scale_days.eq(row.scale_days)
            & ledger.horizon_windows.eq(row.horizon_windows)
            & ledger.split.eq(row.split)
        ]
        direct = metric(selected.target_lod.to_numpy(float), selected[f"pred_{row.model}"].to_numpy(float))
        counts_match &= int(row.n) == direct["n"]
        for field in ("mae", "rmse", "bias", "r2"):
            max_metric_diff = max(max_metric_diff, abs(float(getattr(row, field)) - direct[field]))
    add(
        checks,
        "forecast metric table reproduces from the ledger",
        counts_match and max_metric_diff < 1e-12,
        f"max numeric diff={max_metric_diff:.3g}",
    )

    energy_sum = energy.groupby("split").energy_share.sum()
    add(
        checks,
        "normalized component-energy rows sum to one per split",
        bool(np.allclose(energy_sum, 1, atol=1e-12)),
        "; ".join(f"{k}={v:.12f}" for k, v in energy_sum.items()),
    )

    actual_files = []
    for product in ("AAM", "OAM", "HAM"):
        for path in sorted((EAM / product).glob("*.asc")):
            actual_files.append((product, path.name, path.stat().st_size, sha256(path)))
    recorded = set(zip(manifest["product"], manifest["file"], manifest["bytes"], manifest["sha256"]))
    add(
        checks,
        "all downloaded GFZ EAM files are hash-locked",
        set(actual_files) == recorded and len(actual_files) == 129,
        f"files={len(actual_files)}; manifest rows={len(recorded)}",
    )

    live = controls[controls.control.eq("live_w")].sort_values("scale_days").mae.to_numpy(float)
    reflected = controls[controls.control.eq("reflected_w")].sort_values("scale_days").mae.to_numpy(float)
    add(
        checks,
        "reflected-W control symmetry is detected and disclosed",
        bool(np.array_equal(live, reflected)),
        "live and reflected MAE are identical because a fitted sin/cos pair is reflection-invariant",
    )

    gate_passes = int(gates.passed.astype(str).str.lower().eq("true").sum())
    add(
        checks,
        "frozen gate accounting is preserved",
        gate_passes == result["gates_passed"] and len(gates) == result["gates_total"],
        f"{gate_passes}/{len(gates)} gates passed; G5 retained but non-diagnostic",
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
            and bool(artifact.get("manifest", {}).get("blocks"))
            and len(datasets) <= 50
            and max_rows <= 2000
            and artifact_path.stat().st_size < 3_000_000
        )
        artifact_detail = f"datasets={len(datasets)}; max rows={max_rows}; bytes={artifact_path.stat().st_size}"
    add(checks, "bounded report artifact structure", artifact_ok, artifact_detail)

    payload = {
        "test": "T456",
        "checks_passed": int(sum(c["passed"] for c in checks)),
        "checks_total": len(checks),
        "all_passed": bool(all(c["passed"] for c in checks)),
        "assessment": "Share with explicit candidate-W and reflected-control caveats" if all(c["passed"] for c in checks) else "Do not share",
        "checks": checks,
    }
    (RESULTS / "T456_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()

