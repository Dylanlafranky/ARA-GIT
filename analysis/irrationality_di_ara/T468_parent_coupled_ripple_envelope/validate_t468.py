"""Independent validation for T468 result ledgers."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def rank_corr(x: np.ndarray, y: np.ndarray) -> float:
    mask = np.isfinite(x) & np.isfinite(y)
    xr = pd.Series(x[mask]).rank(method="average").to_numpy()
    yr = pd.Series(y[mask]).rank(method="average").to_numpy()
    return float(np.corrcoef(xr, yr)[0, 1])


def add(checks: list[dict], name: str, passed: bool, severity: str, evidence) -> None:
    checks.append({"check": name, "passed": bool(passed), "severity": severity, "evidence": evidence})


def main() -> None:
    result = json.loads((RESULTS / "T468_RESULT.json").read_text(encoding="utf-8"))
    stage = pd.read_csv(RESULTS / "T468_STAGE_METRICS.csv")
    boundary = pd.read_csv(RESULTS / "T468_BOUNDARY_SHELLS.csv")
    models = pd.read_csv(RESULTS / "T468_SHELL_MODEL_METRICS.csv")
    adjacent = pd.read_csv(RESULTS / "T468_ADJACENT_EXPANSION.csv")
    anchors = pd.read_csv(RESULTS / "T468_ANCHOR_CONTROLS.csv")
    envelope = pd.read_csv(RESULTS / "T468_ENVELOPE_MODEL_METRICS.csv")
    sensitivity = pd.read_csv(RESULTS / "T468_THRESHOLD_SENSITIVITY.csv")
    nulls = np.load(RESULTS / "T468_NULL_DISTRIBUTIONS.npz")
    protocol = (ROOT / "FROZEN_PROTOCOL.md").read_text(encoding="utf-8")

    checks: list[dict] = []
    add(checks, "15 unique matched stages", len(stage) == 15 and stage.stage.nunique() == 15 and stage.hours.is_monotonic_increasing, "critical", {"rows": len(stage), "unique": int(stage.stage.nunique())})
    add(checks, "development/holdout split is 10/5", int(stage.split.eq("development").sum()) == 10 and int(stage.split.eq("holdout").sum()) == 5, "critical", stage.split.value_counts().to_dict())
    add(checks, "primary threshold is 2 mm", stage.threshold_mm.eq(2.0).all(), "high", sorted(stage.threshold_mm.unique().tolist()))
    add(checks, "boundary grain is unique stage-sector", not boundary.duplicated(["stage", "sector"]).any() and boundary.sector.between(0, 71).all(), "critical", {"rows": len(boundary), "duplicate_keys": int(boundary.duplicated(["stage", "sector"]).sum())})
    add(checks, "boundary values are finite and positive", np.isfinite(boundary.radius_m).all() and (boundary.radius_m > 0).all(), "critical", {"min_m": float(boundary.radius_m.min()), "max_m": float(boundary.radius_m.max())})

    resolved_bad = models[models.resolved & (models.observed_sectors < models.minimum_sectors)]
    unresolved_with_score = models[(~models.resolved) & models.nrmse.notna()]
    add(checks, "harmonic fits cannot be underdetermined", resolved_bad.empty and unresolved_with_score.empty, "critical", {"resolved_below_minimum": len(resolved_bad), "unresolved_with_score": len(unresolved_with_score)})
    add(checks, "resolved fit counts match result", int(models[(models.model == "order-two distorted sphere") & models.resolved].shape[0]) == result["resolved_order2_stages"] and int(models[(models.model == "order-five flexible envelope") & models.resolved].shape[0]) == result["resolved_order5_stages"], "high", {"order2": int(models[(models.model == "order-two distorted sphere") & models.resolved].shape[0]), "order5": int(models[(models.model == "order-five flexible envelope") & models.resolved].shape[0])})

    radius_spearman = rank_corr(stage.hours.to_numpy(float), stage.median_radius_m.to_numpy(float))
    area_spearman = rank_corr(stage.hours.to_numpy(float), stage.shell_area_m2.to_numpy(float))
    add(checks, "rank correlations recompute", np.isclose(radius_spearman, result["radius_time_spearman"]) and np.isclose(area_spearman, result["area_time_spearman"]), "critical", {"radius": radius_spearman, "area": area_spearman})

    chronology = nulls["chronology"]
    rotation = nulls["rotation"]
    chronology_p = float((1 + np.sum(chronology >= result["all_pairs_dominance"])) / (1 + len(chronology)))
    rotation_p = float((1 + np.sum(rotation >= result["profile_coherence"])) / (1 + len(rotation)))
    add(checks, "chronology permutation p recomputes", np.isclose(chronology_p, result["chronology_shuffle_p"]), "critical", {"recomputed": chronology_p, "stored": result["chronology_shuffle_p"], "draws": len(chronology)})
    add(checks, "rotation permutation p recomputes", np.isclose(rotation_p, result["rotation_shuffle_p"]), "critical", {"recomputed": rotation_p, "stored": result["rotation_shuffle_p"], "draws": len(rotation)})

    eligible = adjacent[adjacent.primary_eligible]
    add(checks, "adjacent evidence uses at least 12 common sectors", (eligible.common_sectors >= 12).all() and len(eligible) == result["primary_adjacent_transitions"], "high", {"eligible_transitions": len(eligible), "minimum_common": int(eligible.common_sectors.min())})
    add(checks, "eligible adjacent median recomputes", np.isclose(float(eligible.outward_fraction.median()), result["median_adjacent_outward_fraction"]), "high", {"recomputed": float(eligible.outward_fraction.median())})

    baseline = float(envelope.loc[envelope.model == "no-growth baseline", "holdout_rmse_m"].iloc[0])
    best = envelope.sort_values("holdout_rmse_m").iloc[0]
    improvement = 1 - float(best.holdout_rmse_m) / baseline
    add(checks, "best envelope model and improvement recompute", best.model == result["best_holdout_envelope_model"] and np.isclose(improvement, result["best_holdout_improvement_vs_no_growth"]), "critical", {"best": best.model, "improvement": improvement, "baseline_rmse_m": baseline})
    add(checks, "all envelope models score five complete holdouts", envelope.holdout_rmse_m.notna().all() and (envelope.holdout_rmse_m >= 0).all(), "high", envelope[["model", "holdout_rmse_m"]].to_dict("records"))

    add(checks, "three frozen thresholds reported", set(np.round(sensitivity.threshold_mm, 6)) == {1.0, 2.0, 5.0}, "high", sensitivity.to_dict("records"))
    primary_sensitivity = sensitivity[np.isclose(sensitivity.threshold_mm, 2.0)].iloc[0]
    add(checks, "primary sensitivity row matches headline", np.isclose(primary_sensitivity.radius_time_spearman, result["radius_time_spearman"]) and np.isclose(primary_sensitivity.all_pairs_dominance, result["all_pairs_dominance"]), "high", primary_sensitivity.to_dict())

    parent = anchors[anchors.anchor == "fixed parent (0,0)"].iloc[0]
    add(checks, "parent control headline matches", np.isclose(parent.cross_stage_coherence, result["profile_coherence"]) and np.isclose(parent.all_pairs_dominance, result["all_pairs_dominance"]), "high", parent.to_dict())
    add(checks, "coverage limitation remains visible", stage.coverage_fraction.median() < 0.6 and not result["interpretation"]["parent_linked_shells_recoverable"], "high", {"median_coverage": float(stage.coverage_fraction.median()), "headline_support": result["interpretation"]["parent_linked_shells_recoverable"]})
    add(checks, "cycle-level claim remains prohibited", not result["interpretation"]["cycle_level_mechanism_observed"] and "cannot directly show one physical ripple" in protocol, "critical", {"claim": result["interpretation"]["cycle_level_mechanism_observed"]})
    add(checks, "source-QA harmonic amendment recorded", "twice as many observed sectors" in protocol and "Under-resolved fits remain `NA`" in protocol, "high", "FROZEN_PROTOCOL.md contains the pre-report fit sufficiency amendment")

    passed = sum(item["passed"] for item in checks)
    validation = {
        "test": "T468",
        "status": "PASS" if passed == len(checks) else "FAIL",
        "checks_passed": int(passed),
        "checks_total": int(len(checks)),
        "checks": checks,
        "assessment": "Share with caveats" if passed == len(checks) else "Needs revision",
        "required_caveats": [
            "The 15 DEMs are separate matched experiments, not repeat scans of one bed.",
            "The fixed-parent boundary is a narrow angular wedge in many stages, not a complete observed circle.",
            "The maturity ordering is threshold-sensitive at the shallow 1 mm boundary.",
            "The order-five comparison is resolved for only five stages and remains descriptive.",
        ],
    }
    (RESULTS / "T468_VALIDATION.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps({"status": validation["status"], "checks_passed": passed, "checks_total": len(checks), "assessment": validation["assessment"]}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

