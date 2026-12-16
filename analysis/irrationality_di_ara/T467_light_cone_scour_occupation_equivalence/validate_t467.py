"""Independent validation ledger for T467 saved outputs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
SOURCE = ROOT / "source"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def add(checks, name, passed, evidence, severity="high"):
    checks.append({"check": name, "passed": bool(passed), "evidence": evidence, "severity": severity})


def fit_power_independent(r, y):
    candidates = np.linspace(0.05, 4.0, 791)
    loss = [np.mean((y - np.clip(1 - r**p, 0, 1)) ** 2) for p in candidates]
    return float(candidates[int(np.argmin(loss))])


def main():
    checks = []
    result = json.loads((RESULTS / "T467_RESULT.json").read_text(encoding="utf-8"))
    manifest = json.loads((RESULTS / "T467_SOURCE_MANIFEST.json").read_text(encoding="utf-8"))
    source = pd.read_csv(RESULTS / "T467_SOURCE_PROFILE.csv")
    radial = pd.read_csv(RESULTS / "T467_RADIAL_PROFILES.csv")
    models = pd.read_csv(RESULTS / "T467_MODEL_METRICS.csv")
    controls = pd.read_csv(RESULTS / "T467_CONTROLS.csv")
    sensitivity = pd.read_csv(RESULTS / "T467_THRESHOLD_SENSITIVITY.csv")
    components = pd.read_csv(RESULTS / "T467_COMPONENT_AUDIT.csv")
    crosscheck = pd.read_csv(RESULTS / "T467_DEM_SOURCE_CROSSCHECK.csv")

    add(checks, "All 15 advertised DEM stages are present", len(source) == 15 and source.stage.nunique() == 15, {"rows": len(source), "stages": source.stage.nunique()})
    add(checks, "Complete experiments form the frozen 10/5 temporal split", (source.split == "development").sum() == 10 and (source.split == "holdout").sum() == 5, source.groupby("split").size().to_dict())
    add(checks, "Every DEM has millions of finite XYZ observations", bool((source.raw_rows > 3_000_000).all()), {"min_rows": int(source.raw_rows.min()), "max_rows": int(source.raw_rows.max())})
    add(checks, "Every primary component exceeds the 50-cell QA floor", bool((source.component_cells >= 50).all()), {"min_component_cells": int(source.component_cells.min())})
    add(checks, "Every experiment has an auditable selected component", components.groupby("stage").selected_primary.sum().eq(1).all(), components.groupby("stage").selected_primary.sum().to_dict())
    add(checks, "All holdouts retain over 90% of resolved eroded volume in the primary component", bool((source[source.split == "holdout"].component_volume_fraction > 0.9).all()), source[source.split == "holdout"][["stage", "component_volume_fraction"]].to_dict("records"))
    add(checks, "All holdouts have all 36 directional rim estimates", bool((source[source.split == "holdout"].valid_directions == 36).all()), source[source.split == "holdout"][["stage", "valid_directions"]].to_dict("records"))

    digest_errors = []
    for item in manifest:
        digest_errors.append(item["sha256"] != sha256(SOURCE / item["file"]))
    add(checks, "Downloaded archive hashes match the saved manifest", not any(digest_errors), {"archives": len(manifest), "mismatches": sum(digest_errors)})

    corr_interpreted = float(crosscheck[["dem_depth_fraction", "interpreted_depth_fraction"]].dropna().corr().iloc[0, 1])
    corr_raw_other = float(crosscheck[["dem_depth_fraction", "raw_header_ds_dse"]].dropna().corr().iloc[0, 1])
    add(checks, "Physically interpreted depth column cross-validates against DEM maturity", corr_interpreted > 0.99 and corr_interpreted > corr_raw_other, {"interpreted_r": corr_interpreted, "other_raw_header_r": corr_raw_other})
    add(checks, "Final registered depth matches the published 19.8 cm scale", abs(float(source.iloc[-1].dmax_m) - 0.198) < 0.01, {"registered_final_m": float(source.iloc[-1].dmax_m), "published_m": 0.198})

    dev = radial[radial.split == "development"]
    p_recomputed = fit_power_independent(dev.r.to_numpy(), dev.depth_mean.to_numpy())
    add(checks, "Independent development-only exponent fit matches", abs(p_recomputed - result["development_power_p"]) < 1e-12, {"saved": result["development_power_p"], "recomputed": p_recomputed})
    add(checks, "Exponent uncertainty excludes the literal cone value p=1", result["development_stage_median_p_ci95"][1] < 1, {"ci95": result["development_stage_median_p_ci95"]}, severity="critical")

    per_stage = models[models.stage != "MEDIAN"]
    add(checks, "Every stage has all five frozen candidate geometries", per_stage.groupby("stage").model.nunique().eq(5).all(), per_stage.groupby("stage").model.nunique().to_dict())
    recomputed = per_stage.groupby(["split", "model"]).agg(rmse=("rmse", "median"), volume_iou=("volume_iou", "median")).reset_index()
    saved = models[models.stage == "MEDIAN"][["split", "model", "rmse", "volume_iou"]]
    merged = saved.merge(recomputed, on=["split", "model"], suffixes=("_saved", "_calc"))
    metric_error = float(np.max(np.abs(merged[["rmse_saved", "volume_iou_saved"]].to_numpy() - merged[["rmse_calc", "volume_iou_calc"]].to_numpy())))
    add(checks, "Independent median metric aggregation matches", metric_error < 1e-12, {"max_absolute_error": metric_error})

    holdout_medians = saved[saved.split == "holdout"].set_index("model")
    best = str(holdout_medians.rmse.idxmin())
    add(checks, "Linear cone is the best median-stage holdout model", best == "linear cone", {"best": best, "rmse": holdout_medians.rmse.to_dict()}, severity="medium")
    cone_iou = float(holdout_medians.loc["linear cone", "volume_iou"])
    add(checks, "Cone does not reach the frozen 0.70 occupation-overlap criterion", cone_iou < 0.70, {"median_holdout_volume_iou": cone_iou}, severity="critical")

    control_map = controls.set_index("control").rmse.to_dict()
    actual = control_map["actual isotropic apex"]
    add(checks, "Registered cone beats wrong-centre, reverse, and depth-shuffled controls", actual < control_map["obstruction centre (0,0)"] and actual < control_map["reverse orientation"] and actual < control_map["depth shuffled median"], control_map)
    add(checks, "Directional registration does not artificially rescue the cone", control_map["direction-normalized actual"] >= actual * 0.98, {"isotropic": actual, "directional": control_map["direction-normalized actual"]})

    holdout_sensitivity = sensitivity[sensitivity.split == "holdout"].groupby("threshold_mm").agg(p=("power_p", "median"), iou=("cone_iou", "median"))
    add(checks, "Sub-linear exponent survives 1/2/5 mm thresholds", bool((holdout_sensitivity.p < 0.7).all()), holdout_sensitivity.reset_index().to_dict("records"))
    add(checks, "Partial cone overlap is stable across thresholds", float(holdout_sensitivity.iou.max() - holdout_sensitivity.iou.min()) < 0.05, holdout_sensitivity.reset_index().to_dict("records"))

    passed = sum(item["passed"] for item in checks)
    validation = {"test": "T467", "checks_passed": passed, "checks_total": len(checks), "checks": checks}
    (RESULTS / "T467_VALIDATION.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps(validation, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
