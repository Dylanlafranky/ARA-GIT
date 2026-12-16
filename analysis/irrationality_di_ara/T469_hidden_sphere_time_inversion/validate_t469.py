"""Independent validation of T469 result ledgers and claim boundaries."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def add(checks: list[dict], name: str, passed: bool, severity: str, evidence) -> None:
    checks.append({"check": name, "passed": bool(passed), "severity": severity, "evidence": evidence})


def rmse(a: np.ndarray, b: np.ndarray) -> float:
    mask = np.isfinite(a) & np.isfinite(b)
    return float(np.sqrt(np.mean((a[mask] - b[mask]) ** 2)))


def sphere_radius(h: np.ndarray, s: float) -> np.ndarray:
    radicand = 2 * s * h - h**2
    return np.where(radicand >= 0, np.sqrt(np.maximum(radicand, 0)), np.nan)


def main() -> None:
    result = json.loads((RESULTS / "T469_RESULT.json").read_text(encoding="utf-8"))
    params = json.loads((RESULTS / "T469_PARAMETERS.json").read_text(encoding="utf-8"))
    stage = pd.read_csv(RESULTS / "T469_STAGE_GEOMETRY.csv")
    models = pd.read_csv(RESULTS / "T469_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T469_MODEL_PREDICTIONS.csv")
    inverse = pd.read_csv(RESULTS / "T469_INVERSE_DEPTH.csv")
    inverse_metrics = pd.read_csv(RESULTS / "T469_INVERSE_METRICS.csv")
    phase = pd.read_csv(RESULTS / "T469_PHASE_COORDINATES.csv")
    directional = pd.read_csv(RESULTS / "T469_DIRECTIONAL_EFFECTIVE_SCALE.csv")
    bootstrap = pd.read_csv(RESULTS / "T469_SPHERE_BOOTSTRAP.csv")
    pairing = pd.read_csv(RESULTS / "T469_HOLDOUT_PAIRING_NULL.csv")
    scale_control = pd.read_csv(RESULTS / "T469_SCALE_MIXING_CONTROL.csv")
    threshold_stage = pd.read_csv(RESULTS / "T469_THRESHOLD_STAGE_GEOMETRY.csv")
    threshold_models = pd.read_csv(RESULTS / "T469_THRESHOLD_MODEL_METRICS.csv")
    protocol = (ROOT / "FROZEN_PROTOCOL.md").read_text(encoding="utf-8")

    checks: list[dict] = []
    add(checks, "15 unique experiments in chronological order", len(stage) == 15 and stage.stage.nunique() == 15 and stage.hours.is_monotonic_increasing, "critical", {"rows": len(stage), "unique": int(stage.stage.nunique())})
    add(checks, "development and holdout split is 10/5", int(stage.split.eq("development").sum()) == 10 and int(stage.split.eq("holdout").sum()) == 5, "critical", stage.split.value_counts().to_dict())
    add(checks, "same-scale local geometry is positive and complete", stage[["h_m", "r_m"]].notna().all().all() and (stage[["h_m", "r_m"]] > 0).all().all(), "critical", stage[["h_m", "r_m"]].agg(["min", "max"]).to_dict())
    add(checks, "parent radius retained as a separate field", stage.parent_radius_m.notna().all() and not np.allclose(stage.parent_radius_m, stage.r_m), "critical", {"local_median": float(stage.r_m.median()), "parent_median": float(stage.parent_radius_m.median())})
    add(checks, "parent and local scale labels remain explicit", set(scale_control[["local_scale", "parent_scale"]].nunique()) == {1}, "high", scale_control[["local_scale", "parent_scale"]].iloc[0].to_dict())

    expected_si = (stage.r_m**2 + stage.h_m**2) / (2 * stage.h_m)
    add(checks, "diagnostic effective S recomputes", np.allclose(expected_si, stage.effective_S_m), "critical", {"max_abs_error": float(np.max(np.abs(expected_si - stage.effective_S_m)))})
    dev = stage[stage.split.eq("development")]
    hold = stage[stage.split.eq("holdout")]
    dev_cv = float(dev.effective_S_m.std(ddof=1) / dev.effective_S_m.mean())
    add(checks, "effective-S instability recomputes", np.isclose(dev_cv, result["development_effective_S_cv"]) and dev_cv > 0.25, "critical", {"development_cv": dev_cv})

    fixed_s = float(params["fixed hidden sphere"]["S_m"])
    fixed_pred = sphere_radius(hold.h_m.to_numpy(float), fixed_s)
    fixed_rmse = rmse(hold.r_m.to_numpy(float), fixed_pred)
    fixed_row = models[models.model.eq("fixed hidden sphere")].iloc[0]
    add(checks, "fixed-sphere holdout RMSE recomputes", np.isclose(fixed_rmse, fixed_row.holdout_rmse_m) and np.isclose(fixed_rmse, result["fixed_sphere_holdout_rmse_m"]), "critical", {"recomputed_m": fixed_rmse, "stored_m": float(fixed_row.holdout_rmse_m)})
    baseline = float(models[models.model.eq("no-growth baseline")].holdout_rmse_m.iloc[0])
    improvement = 1 - fixed_rmse / baseline
    add(checks, "fixed-sphere baseline improvement recomputes", np.isclose(improvement, result["fixed_sphere_improvement_vs_no_growth"]) and improvement > 0, "critical", {"improvement": improvement, "baseline_rmse_m": baseline})
    add(checks, "every named model scores five holdouts", models.holdout_valid.eq(5).all() and models.holdout_rmse_m.notna().all(), "high", models[["model", "holdout_valid", "holdout_rmse_m"]].to_dict("records"))
    best = models.sort_values("holdout_rmse_m").iloc[0]
    add(checks, "best model identity recomputes", best.model == result["best_model"] and np.isclose(best.holdout_rmse_m, result["best_holdout_rmse_m"]), "high", best[["model", "holdout_rmse_m"]].to_dict())

    parab = models[models.model.eq("paraboloid")].iloc[0]
    difference = float(fixed_row.holdout_rmse_m - parab.holdout_rmse_m)
    add(checks, "sphere-paraboloid near-tie remains visible", np.isclose(difference, result["fixed_sphere_minus_paraboloid_holdout_rmse_m"]) and abs(difference) < 0.005, "critical", {"rmse_difference_m": difference})

    observed_pair = float(pairing[pairing.is_observed_pairing].rmse_m.iloc[0])
    pair_p = float(np.mean(pairing.rmse_m <= observed_pair + 1e-15))
    add(checks, "exact holdout pairing control has all 120 permutations", len(pairing) == 120 and pairing.is_observed_pairing.sum() == 1, "critical", {"rows": len(pairing), "observed_rows": int(pairing.is_observed_pairing.sum())})
    add(checks, "holdout pairing probability recomputes", np.isclose(pair_p, result["holdout_pairing_empirical_p"]), "critical", {"recomputed": pair_p, "stored": result["holdout_pairing_empirical_p"]})

    expected_closure = phase.C_r_over_S**2 + (phase.T_h_over_S - 1) ** 2 - 1
    add(checks, "frozen-scale closure residual recomputes", np.allclose(expected_closure, phase.closure_residual), "critical", {"max_abs_error": float(np.max(np.abs(expected_closure - phase.closure_residual)))})
    add(checks, "all observed points remain below the ridge", phase.T_h_over_S.lt(1).all() and result["frozen_scale_phase_B_points"] == 0, "critical", {"maximum_T": float(phase.T_h_over_S.max())})
    add(checks, "maximum observed T matches result", np.isclose(float(phase.T_h_over_S.max()), result["maximum_observed_T_h_over_S"]), "high", {"maximum_T": float(phase.T_h_over_S.max())})
    add(checks, "fixed-sphere inverse is real for all stages", phase.real_inverse.all() and result["frozen_scale_invalid_inverse_points"] == 0, "high", {"real": int(phase.real_inverse.sum()), "total": len(phase)})

    a = inverse_metrics[(inverse_metrics.model == "fixed hidden sphere") & (inverse_metrics.branch == "Phase A / opening") & (inverse_metrics.split == "holdout")].iloc[0]
    b = inverse_metrics[(inverse_metrics.model == "fixed hidden sphere") & (inverse_metrics.branch == "Phase B / returning") & (inverse_metrics.split == "holdout")].iloc[0]
    add(checks, "wrong Phase-B inverse is substantially worse", b.rmse_m > 5 * a.rmse_m and np.isclose(a.rmse_m, result["phase_A_holdout_depth_rmse_m"]) and np.isclose(b.rmse_m, result["phase_B_holdout_depth_rmse_m"]), "critical", {"phase_A_rmse_m": float(a.rmse_m), "phase_B_rmse_m": float(b.rmse_m)})
    add(checks, "inverse ledger retains both sphere branches", set(inverse[inverse.model.str.contains("sphere")].branch.unique()) == {"Phase A / opening", "Phase B / returning"}, "high", sorted(inverse[inverse.model.str.contains("sphere")].branch.unique().tolist()))

    add(checks, "directional diagnostic has no missing effective scale", len(directional) >= 100 and directional.effective_S_theta_m.notna().all() and (directional.effective_S_theta_m > 0).all(), "high", {"rows": len(directional), "stages": int(directional.stage.nunique())})
    add(checks, "bootstrap uses 5,000 whole-stage draws", len(bootstrap) == 5000 and bootstrap.S_m.notna().all(), "high", {"draws": len(bootstrap), "q025": float(bootstrap.S_m.quantile(0.025)), "q975": float(bootstrap.S_m.quantile(0.975))})
    ci = [float(bootstrap.S_m.quantile(0.025)), float(bootstrap.S_m.quantile(0.975))]
    add(checks, "bootstrap interval recomputes", np.allclose(ci, result["fixed_sphere_bootstrap_95_ci_m"]), "critical", {"recomputed": ci, "stored": result["fixed_sphere_bootstrap_95_ci_m"]})

    add(checks, "threshold reconstruction is complete", len(threshold_stage) == 45 and threshold_stage.groupby("threshold_mm").size().eq(15).all() and set(threshold_stage.threshold_mm) == {1.0, 2.0, 5.0}, "critical", threshold_stage.groupby("threshold_mm").size().to_dict())
    add(checks, "threshold model ledger is complete", len(threshold_models) == 9 and threshold_models.groupby("threshold_mm").size().eq(3).all(), "high", threshold_models.groupby("threshold_mm").size().to_dict())
    primary = threshold_models[(threshold_models.threshold_mm == 2.0) & (threshold_models.model == "fixed hidden sphere")].iloc[0]
    add(checks, "2 mm raw rerun matches primary fit", np.isclose(primary.S_m, fixed_s) and np.isclose(primary.holdout_rmse_m, fixed_rmse), "critical", primary.to_dict())
    threshold_s = threshold_models[threshold_models.model.eq("fixed hidden sphere")].sort_values("threshold_mm")
    add(checks, "threshold-dependent sphere scale remains visible", threshold_s.S_m.max() / threshold_s.S_m.min() > 3, "critical", threshold_s[["threshold_mm", "S_m"]].to_dict("records"))

    add(checks, "prediction ledger has every model-stage pair", len(predictions) == 15 * len(models) and not predictions.duplicated(["stage", "model"]).any(), "critical", {"rows": len(predictions), "models": int(predictions.model.nunique()), "stages": int(predictions.stage.nunique())})
    add(checks, "exact fixed-sphere gate remains false", not result["interpretation"]["exact_fixed_sphere_gate"], "critical", result["interpretation"])
    add(checks, "stagewise closure is labelled diagnostic", result["interpretation"]["stagewise_effective_S_is_diagnostic_not_independent"] and "closes the cap equation by construction" in protocol, "critical", True)
    add(checks, "longitudinal and physical-Time claims remain prohibited", not result["interpretation"]["physical_time_identity_established"] and "not repeated scans" in protocol and "cannot establish that physical time is literally a hidden sphere" in protocol, "critical", result["claim_boundary"])

    passed = int(sum(check["passed"] for check in checks))
    assessment = "Share with caveats" if passed == len(checks) else "Needs revision"
    validation = {
        "test": "T469",
        "status": "PASS" if passed == len(checks) else "FAIL",
        "checks_passed": passed,
        "checks_total": len(checks),
        "assessment": assessment,
        "checks": checks,
        "required_caveats": [
            "The 15 stop times are independent matched experiments, not repeated scans of one bed.",
            "The fixed sphere and local paraboloid are observationally indistinguishable over the shallow observed range, which reaches only T=0.285.",
            "The implied sphere radius is unstable by stage and changes more than threefold across erosion thresholds.",
            "The data contain no ridge crossing or Phase-B reclosure.",
            "A recovered cap coordinate does not establish physical Time as the latent parent identity.",
        ],
    }
    (RESULTS / "T469_VALIDATION.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps({"status": validation["status"], "checks_passed": passed, "checks_total": len(checks), "assessment": assessment}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
