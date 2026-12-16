"""T469: hidden-sphere indentation and ARA Time-coordinate inversion.

The same local child cavity supplies both maximum depth h and apex-centred rim
radius r.  A fixed spherical-cap relation is frozen on ten development stages
and scored on five untouched stages against named alternatives.  Parent reach
is retained only as an explicit wrong-scale control.
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
BASE = ROOT.parent
T467 = BASE / "T467_light_cone_scour_occupation_equivalence"
T468 = BASE / "T468_parent_coupled_ripple_envelope"
RNG = np.random.default_rng(469)


def rmse(actual: np.ndarray, predicted: np.ndarray) -> float:
    mask = np.isfinite(actual) & np.isfinite(predicted)
    if not mask.any():
        return float("nan")
    return float(np.sqrt(np.mean((actual[mask] - predicted[mask]) ** 2)))


def mae(actual: np.ndarray, predicted: np.ndarray) -> float:
    mask = np.isfinite(actual) & np.isfinite(predicted)
    if not mask.any():
        return float("nan")
    return float(np.mean(np.abs(actual[mask] - predicted[mask])))


def rank_corr(x: np.ndarray, y: np.ndarray) -> float:
    mask = np.isfinite(x) & np.isfinite(y)
    if mask.sum() < 3:
        return float("nan")
    xr = pd.Series(x[mask]).rank(method="average").to_numpy(float)
    yr = pd.Series(y[mask]).rank(method="average").to_numpy(float)
    return float(np.corrcoef(xr, yr)[0, 1])


def effective_s(h: np.ndarray, r: np.ndarray) -> np.ndarray:
    h = np.asarray(h, dtype=float)
    r = np.asarray(r, dtype=float)
    return np.divide(r**2 + h**2, 2 * h, out=np.full_like(h, np.nan), where=h > 0)


def sphere_radius(h: np.ndarray, s: np.ndarray | float) -> np.ndarray:
    h = np.asarray(h, dtype=float)
    s = np.asarray(s, dtype=float)
    radicand = 2 * s * h - h**2
    return np.where(radicand >= 0, np.sqrt(np.maximum(radicand, 0)), np.nan)


def fit_fixed_sphere(h: np.ndarray, r: np.ndarray) -> float:
    """Minimize radius RMSE with a bounded golden search on log(S)."""
    h = np.asarray(h, dtype=float)
    r = np.asarray(r, dtype=float)
    lower = max(float(np.nanmax(r)) * (1 + 1e-9), float(np.nanmax(h)) / 2 * (1 + 1e-9), 1e-6)
    si = effective_s(h, r)
    upper = max(lower * 100, float(np.nanmedian(si)) * 20, 1.0)
    lo = math.log(lower)
    hi = math.log(upper)
    phi = (1 + math.sqrt(5)) / 2
    c = hi - (hi - lo) / phi
    d = lo + (hi - lo) / phi

    def objective(log_s: float) -> float:
        return rmse(r, sphere_radius(h, math.exp(log_s)))

    fc = objective(c)
    fd = objective(d)
    for _ in range(120):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - (hi - lo) / phi
            fc = objective(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + (hi - lo) / phi
            fd = objective(d)
    return float(math.exp((lo + hi) / 2))


def fit_linear(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    design = np.column_stack([np.ones(len(x)), x])
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    return float(beta[0]), float(beta[1])


def fit_cone(h: np.ndarray, r: np.ndarray) -> float:
    return float(np.dot(h, r) / max(np.dot(h, h), 1e-12))


def fit_paraboloid(h: np.ndarray, r: np.ndarray) -> float:
    # Search k in r=sqrt(kh) under the scored radius loss.
    initial = float(np.dot(h, r**2) / max(np.dot(h, h), 1e-12))
    grid = np.geomspace(max(initial / 100, 1e-8), max(initial * 100, 1e-6), 20000)
    losses = np.sqrt(np.mean((r[:, None] - np.sqrt(h[:, None] * grid[None, :])) ** 2, axis=0))
    return float(grid[int(np.argmin(losses))])


def fit_power(h: np.ndarray, r: np.ndarray) -> tuple[float, float]:
    x = np.log(np.asarray(h, dtype=float))
    y = np.log(np.asarray(r, dtype=float))
    a, p = fit_linear(x, y)
    return float(math.exp(a)), float(p)


def predict_model(name: str, frame: pd.DataFrame, params: dict) -> np.ndarray:
    h = frame["h_m"].to_numpy(float)
    hours = frame["hours"].to_numpy(float)
    if name == "fixed hidden sphere":
        return sphere_radius(h, params["S_m"])
    if name == "parent-coupled sphere":
        s = np.exp(params["intercept"] + params["slope"] * frame["parent_child_L_m"].to_numpy(float))
        return sphere_radius(h, s)
    if name == "chronology-drift sphere":
        s = np.exp(params["intercept"] + params["slope"] * np.log1p(hours))
        return sphere_radius(h, s)
    if name == "cone":
        return params["k"] * h
    if name == "paraboloid":
        return np.sqrt(np.maximum(params["k"] * h, 0))
    if name == "free power":
        return params["k"] * h ** params["p"]
    if name == "physical-time linear":
        return np.maximum(params["intercept"] + params["slope"] * hours, 0)
    if name == "log-time linear":
        return np.maximum(params["intercept"] + params["slope"] * np.log1p(hours), 0)
    if name == "no-growth baseline":
        return np.full(len(frame), params["median_r_m"], dtype=float)
    raise KeyError(name)


def inverse_depth(name: str, r: np.ndarray, params: dict, frame: pd.DataFrame) -> tuple[np.ndarray, np.ndarray | None]:
    r = np.asarray(r, dtype=float)
    if name == "fixed hidden sphere":
        s = np.full(len(r), params["S_m"])
        root = np.where(r <= s, np.sqrt(np.maximum(s**2 - r**2, 0)), np.nan)
        return s - root, s + root
    if name == "parent-coupled sphere":
        s = np.exp(params["intercept"] + params["slope"] * frame["parent_child_L_m"].to_numpy(float))
        root = np.where(r <= s, np.sqrt(np.maximum(s**2 - r**2, 0)), np.nan)
        return s - root, s + root
    if name == "chronology-drift sphere":
        s = np.exp(params["intercept"] + params["slope"] * np.log1p(frame["hours"].to_numpy(float)))
        root = np.where(r <= s, np.sqrt(np.maximum(s**2 - r**2, 0)), np.nan)
        return s - root, s + root
    if name == "cone":
        return r / params["k"], None
    if name == "paraboloid":
        return r**2 / params["k"], None
    if name == "free power":
        return (r / params["k"]) ** (1 / params["p"]), None
    return np.full(len(r), np.nan), None


def load_t467_module():
    path = T467 / "analyze_t467.py"
    spec = importlib.util.spec_from_file_location("t467_analysis", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def threshold_reconstruction() -> pd.DataFrame:
    t467 = load_t467_module()
    rows: list[dict] = []
    for idx, (filename, stage, hours) in enumerate(t467.STAGES, start=1):
        print(f"[threshold {idx:02d}/15] {stage}", flush=True)
        raster = t467.rasterize(t467.DEM_ROOT / filename)
        for threshold in (0.001, 0.002, 0.005):
            geom = t467.register_geometry(raster, threshold)
            rows.append({
                "threshold_mm": threshold * 1000,
                "stage": stage,
                "hours": hours,
                "split": "development" if hours <= t467.DEV_HOURS_MAX else "holdout",
                "h_m": geom["dmax"],
                "r_m": geom["R"],
                "effective_S_m": float(effective_s(np.array([geom["dmax"]]), np.array([geom["R"]]))[0]),
                "valid_directions": int(np.isfinite(geom["rtheta"]).sum()),
            })
    return pd.DataFrame(rows)


def main() -> None:
    source = pd.read_csv(T467 / "results" / "T467_SOURCE_PROFILE.csv")
    parent = pd.read_csv(T468 / "results" / "T468_STAGE_METRICS.csv")
    angles = pd.read_csv(T467 / "results" / "T467_ANGLE_METRICS.csv")

    stage = source[["stage", "hours", "split", "dmax_m", "rim_radius_m", "apex_x_m", "apex_y_m", "valid_directions", "anisotropy_ratio"]].copy()
    stage = stage.rename(columns={"dmax_m": "h_m", "rim_radius_m": "r_m"})
    stage["parent_child_L_m"] = np.hypot(stage["apex_x_m"], stage["apex_y_m"])
    stage["effective_S_m"] = effective_s(stage["h_m"].to_numpy(float), stage["r_m"].to_numpy(float))
    stage["log10_hours"] = np.log10(stage["hours"])
    stage = stage.merge(parent[["stage", "median_radius_m", "coverage_fraction"]].rename(columns={"median_radius_m": "parent_radius_m", "coverage_fraction": "parent_coverage"}), on="stage", how="left", validate="one_to_one")
    stage["mixed_parent_effective_S_m"] = effective_s(stage["h_m"].to_numpy(float), stage["parent_radius_m"].to_numpy(float))
    dev = stage[stage["split"].eq("development")].copy()
    hold = stage[stage["split"].eq("holdout")].copy()

    s_fixed = fit_fixed_sphere(dev["h_m"].to_numpy(float), dev["r_m"].to_numpy(float))
    log_s_intercept_L, log_s_slope_L = fit_linear(dev["parent_child_L_m"].to_numpy(float), np.log(dev["effective_S_m"].to_numpy(float)))
    log_s_intercept_t, log_s_slope_t = fit_linear(np.log1p(dev["hours"].to_numpy(float)), np.log(dev["effective_S_m"].to_numpy(float)))
    cone_k = fit_cone(dev["h_m"].to_numpy(float), dev["r_m"].to_numpy(float))
    parab_k = fit_paraboloid(dev["h_m"].to_numpy(float), dev["r_m"].to_numpy(float))
    power_k, power_p = fit_power(dev["h_m"].to_numpy(float), dev["r_m"].to_numpy(float))
    time_a, time_b = fit_linear(dev["hours"].to_numpy(float), dev["r_m"].to_numpy(float))
    logtime_a, logtime_b = fit_linear(np.log1p(dev["hours"].to_numpy(float)), dev["r_m"].to_numpy(float))
    params = {
        "fixed hidden sphere": {"S_m": s_fixed},
        "parent-coupled sphere": {"intercept": log_s_intercept_L, "slope": log_s_slope_L},
        "chronology-drift sphere": {"intercept": log_s_intercept_t, "slope": log_s_slope_t},
        "cone": {"k": cone_k},
        "paraboloid": {"k": parab_k},
        "free power": {"k": power_k, "p": power_p},
        "physical-time linear": {"intercept": time_a, "slope": time_b},
        "log-time linear": {"intercept": logtime_a, "slope": logtime_b},
        "no-growth baseline": {"median_r_m": float(dev["r_m"].median())},
    }

    model_rows: list[dict] = []
    prediction_rows: list[dict] = []
    baseline_holdout = None
    for model, parameter in params.items():
        pred_all = predict_model(model, stage, parameter)
        for rec, predicted in zip(stage.to_dict("records"), pred_all):
            prediction_rows.append({
                "stage": rec["stage"], "hours": rec["hours"], "log10_hours": rec["log10_hours"], "split": rec["split"],
                "model": model, "series": model, "observed_r_m": rec["r_m"], "predicted_r_m": float(predicted) if np.isfinite(predicted) else np.nan,
                "residual_m": rec["r_m"] - predicted if np.isfinite(predicted) else np.nan,
            })
        dev_pred = pred_all[stage["split"].eq("development").to_numpy()]
        hold_pred = pred_all[stage["split"].eq("holdout").to_numpy()]
        row = {
            "model": model,
            "model_class": "sphere" if "sphere" in model else ("chronology" if "time" in model else ("baseline" if "baseline" in model else "same-scale alternative")),
            "development_rmse_m": rmse(dev["r_m"].to_numpy(float), dev_pred),
            "development_mae_m": mae(dev["r_m"].to_numpy(float), dev_pred),
            "holdout_rmse_m": rmse(hold["r_m"].to_numpy(float), hold_pred),
            "holdout_mae_m": mae(hold["r_m"].to_numpy(float), hold_pred),
            "holdout_valid": int(np.isfinite(hold_pred).sum()),
            "parameters": json.dumps(parameter, sort_keys=True),
        }
        model_rows.append(row)
        if model == "no-growth baseline":
            baseline_holdout = row["holdout_rmse_m"]
    assert baseline_holdout is not None
    for row in model_rows:
        row["improvement_vs_no_growth"] = 1 - row["holdout_rmse_m"] / baseline_holdout
    models = pd.DataFrame(model_rows).sort_values("holdout_rmse_m").reset_index(drop=True)
    predictions = pd.DataFrame(prediction_rows)

    # Analytic inverse: can observed radius recover observed depth?
    inverse_rows: list[dict] = []
    inverse_models = ["fixed hidden sphere", "parent-coupled sphere", "chronology-drift sphere", "cone", "paraboloid", "free power"]
    for model in inverse_models:
        phase_a, phase_b = inverse_depth(model, stage["r_m"].to_numpy(float), params[model], stage)
        for idx, rec in stage.reset_index(drop=True).iterrows():
            inverse_rows.append({
                "stage": rec["stage"], "hours": rec["hours"], "log10_hours": rec["log10_hours"], "split": rec["split"], "model": model,
                "branch": "Phase A / opening", "observed_h_m": rec["h_m"], "predicted_h_m": phase_a[idx],
                "absolute_error_m": abs(rec["h_m"] - phase_a[idx]) if np.isfinite(phase_a[idx]) else np.nan,
            })
            if phase_b is not None:
                inverse_rows.append({
                    "stage": rec["stage"], "hours": rec["hours"], "log10_hours": rec["log10_hours"], "split": rec["split"], "model": model,
                    "branch": "Phase B / returning", "observed_h_m": rec["h_m"], "predicted_h_m": phase_b[idx],
                    "absolute_error_m": abs(rec["h_m"] - phase_b[idx]) if np.isfinite(phase_b[idx]) else np.nan,
                })
    inverse = pd.DataFrame(inverse_rows)
    inverse_metrics = inverse.groupby(["model", "branch", "split"], as_index=False).agg(
        rmse_m=("absolute_error_m", lambda x: float(np.sqrt(np.nanmean(np.asarray(x, dtype=float) ** 2)))),
        mae_m=("absolute_error_m", "mean"),
        valid=("predicted_h_m", "count"),
    )

    # Fixed-scale ARA coordinates. These do not close by construction.
    phase = stage[["stage", "hours", "log10_hours", "split", "h_m", "r_m"]].copy()
    phase["C_r_over_S"] = phase["r_m"] / s_fixed
    phase["T_h_over_S"] = phase["h_m"] / s_fixed
    valid = phase["C_r_over_S"] <= 1
    phase["T_from_r_phase_A"] = np.where(valid, 1 - np.sqrt(np.maximum(1 - phase["C_r_over_S"] ** 2, 0)), np.nan)
    phase["T_from_r_phase_B"] = np.where(valid, 1 + np.sqrt(np.maximum(1 - phase["C_r_over_S"] ** 2, 0)), np.nan)
    phase["closure_residual"] = phase["C_r_over_S"] ** 2 + (phase["T_h_over_S"] - 1) ** 2 - 1
    phase["T_reconstruction_error"] = phase["T_h_over_S"] - phase["T_from_r_phase_A"]
    phase["frozen_phase"] = np.where(phase["T_h_over_S"] < 1, "Phase A / opening", np.where(phase["T_h_over_S"] > 1, "Phase B / returning", "ridge"))
    phase["real_inverse"] = valid

    # The ideal semicircle is design geometry, not evidence.
    c = np.linspace(0, 1, 301)
    ideal = pd.concat([
        pd.DataFrame({"C": c, "T": 1 - np.sqrt(1 - c**2), "branch": "Phase A / opening"}),
        pd.DataFrame({"C": c[::-1], "T": 1 + np.sqrt(1 - c[::-1] ** 2), "branch": "Phase B / returning"}),
    ], ignore_index=True)

    # Dense model curves over the observed depth range.
    curve_h = np.linspace(0.0001, float(stage["h_m"].max()) * 1.08, 260)
    curve_frame = pd.DataFrame({
        "h_m": curve_h,
        "hours": np.interp(curve_h, stage["h_m"], stage["hours"]),
        "parent_child_L_m": np.full(len(curve_h), float(dev["parent_child_L_m"].median())),
    })
    curve_rows = []
    for model in ["fixed hidden sphere", "cone", "paraboloid", "free power"]:
        for h_value, r_value in zip(curve_h, predict_model(model, curve_frame, params[model])):
            curve_rows.append({"h_m": h_value, "r_m": r_value, "model": model})
    curves = pd.DataFrame(curve_rows)

    # Directional effective scale is a within-stage anisotropy diagnostic.
    directional = angles.merge(stage[["stage", "h_m", "split", "hours"]], on=["stage", "split", "hours"], how="left", validate="many_to_one")
    directional = directional[np.isfinite(directional["rim_radius_m"])].copy()
    directional["effective_S_theta_m"] = effective_s(directional["h_m"].to_numpy(float), directional["rim_radius_m"].to_numpy(float))
    directional["angle_label"] = directional["angle_deg"].round(1).astype(str) + "°"

    # Whole-stage bootstrap of the fixed sphere.
    boot_s = np.empty(5000)
    h_dev = dev["h_m"].to_numpy(float)
    r_dev = dev["r_m"].to_numpy(float)
    for draw in range(len(boot_s)):
        sample = RNG.integers(0, len(dev), len(dev))
        boot_s[draw] = fit_fixed_sphere(h_dev[sample], r_dev[sample])
    bootstrap = pd.DataFrame({"draw": np.arange(1, len(boot_s) + 1), "S_m": boot_s})
    s_ci = [float(np.quantile(boot_s, 0.025)), float(np.quantile(boot_s, 0.975))]

    # Exact five-stage holdout pairing control.
    h_hold = hold["h_m"].to_numpy(float)
    r_hold = hold["r_m"].to_numpy(float)
    actual_pair_rmse = rmse(r_hold, sphere_radius(h_hold, s_fixed))
    pairing_rows = []
    for idx, perm in enumerate(itertools.permutations(range(len(hold)))):
        perm = np.asarray(perm, dtype=int)
        value = rmse(r_hold, sphere_radius(h_hold[perm], s_fixed))
        pairing_rows.append({"permutation": idx, "rmse_m": value, "is_observed_pairing": bool(np.array_equal(perm, np.arange(len(hold))))})
    pairing = pd.DataFrame(pairing_rows)
    pairing_p = float(np.mean(pairing["rmse_m"] <= actual_pair_rmse + 1e-15))

    # Wrong-scale control: parent-centred reach combined with local child depth.
    s_mixed = fit_fixed_sphere(dev["h_m"].to_numpy(float), dev["parent_radius_m"].to_numpy(float))
    scale_control = stage[["stage", "hours", "log10_hours", "split", "h_m", "r_m", "parent_radius_m", "parent_coverage"]].copy()
    scale_control["local_sphere_prediction_m"] = sphere_radius(scale_control["h_m"].to_numpy(float), s_fixed)
    scale_control["mixed_parent_sphere_prediction_m"] = sphere_radius(scale_control["h_m"].to_numpy(float), s_mixed)
    scale_control["local_scale"] = "local child: apex rim + local depth"
    scale_control["parent_scale"] = "wrong-scale control: parent reach + local depth"

    # Threshold sensitivity is independently reconstructed from the raw DEMs.
    threshold_cache = RESULTS / "T469_THRESHOLD_STAGE_GEOMETRY.csv"
    if threshold_cache.exists():
        print(f"[threshold] reusing reviewed reconstruction: {threshold_cache.name}", flush=True)
        threshold_stage = pd.read_csv(threshold_cache)
    else:
        threshold_stage = threshold_reconstruction()
    threshold_model_rows = []
    for threshold, group in threshold_stage.groupby("threshold_mm", sort=True):
        group = group.sort_values("hours")
        d = group[group["split"].eq("development")]
        h = group[group["split"].eq("holdout")]
        st = fit_fixed_sphere(d["h_m"].to_numpy(float), d["r_m"].to_numpy(float))
        pk, pp = fit_power(d["h_m"].to_numpy(float), d["r_m"].to_numpy(float))
        baseline = float(d["r_m"].median())
        preds = {
            "fixed hidden sphere": sphere_radius(h["h_m"].to_numpy(float), st),
            "free power": pk * h["h_m"].to_numpy(float) ** pp,
            "no-growth baseline": np.full(len(h), baseline),
        }
        baseline_rmse = rmse(h["r_m"].to_numpy(float), preds["no-growth baseline"])
        threshold_pairing_values = []
        actual_threshold_pairing = rmse(h["r_m"].to_numpy(float), preds["fixed hidden sphere"])
        for perm in itertools.permutations(range(len(h))):
            perm = np.asarray(perm, dtype=int)
            threshold_pairing_values.append(rmse(h["r_m"].to_numpy(float), sphere_radius(h["h_m"].to_numpy(float)[perm], st)))
        threshold_pairing_p = float(np.mean(np.asarray(threshold_pairing_values) <= actual_threshold_pairing + 1e-15))
        for model, pred in preds.items():
            score = rmse(h["r_m"].to_numpy(float), pred)
            threshold_model_rows.append({
                "threshold_mm": threshold,
                "model": model,
                "holdout_rmse_m": score,
                "improvement_vs_no_growth": 1 - score / baseline_rmse,
                "holdout_pairing_p": threshold_pairing_p if model == "fixed hidden sphere" else np.nan,
                "S_m": st if model == "fixed hidden sphere" else np.nan,
                "power_p": pp if model == "free power" else np.nan,
                "development_S_cv": float(d["effective_S_m"].std(ddof=1) / d["effective_S_m"].mean()),
            })
    threshold_models = pd.DataFrame(threshold_model_rows)

    # Result ledger and interpretation ladder.
    fixed_row = models[models["model"].eq("fixed hidden sphere")].iloc[0]
    coupling_row = models[models["model"].eq("parent-coupled sphere")].iloc[0]
    drift_row = models[models["model"].eq("chronology-drift sphere")].iloc[0]
    best_row = models.iloc[0]
    paraboloid_row = models[models["model"].eq("paraboloid")].iloc[0]
    dev_s_cv = float(dev["effective_S_m"].std(ddof=1) / dev["effective_S_m"].mean())
    hold_s_cv = float(hold["effective_S_m"].std(ddof=1) / hold["effective_S_m"].mean())
    exact_gate = bool(fixed_row["improvement_vs_no_growth"] >= 0.20 and pairing_p <= 0.05 and dev_s_cv <= 0.25)
    best_varying_rmse = min(float(coupling_row["holdout_rmse_m"]), float(drift_row["holdout_rmse_m"]))
    evolving = bool(dev_s_cv > 0.25 and best_varying_rmse < float(fixed_row["holdout_rmse_m"]) * 0.90)
    all_phase_a = bool((phase["T_h_over_S"] < 1).all())

    result = {
        "test": "T469",
        "source_experiments": int(len(stage)),
        "development_experiments": int(len(dev)),
        "holdout_experiments": int(len(hold)),
        "fixed_sphere_S_m": s_fixed,
        "fixed_sphere_bootstrap_95_ci_m": s_ci,
        "development_effective_S_cv": dev_s_cv,
        "holdout_effective_S_cv": hold_s_cv,
        "effective_S_time_spearman": rank_corr(stage["hours"].to_numpy(float), stage["effective_S_m"].to_numpy(float)),
        "effective_S_parent_displacement_spearman": rank_corr(stage["parent_child_L_m"].to_numpy(float), stage["effective_S_m"].to_numpy(float)),
        "fixed_sphere_holdout_rmse_m": float(fixed_row["holdout_rmse_m"]),
        "fixed_sphere_improvement_vs_no_growth": float(fixed_row["improvement_vs_no_growth"]),
        "best_model": str(best_row["model"]),
        "best_holdout_rmse_m": float(best_row["holdout_rmse_m"]),
        "best_improvement_vs_no_growth": float(best_row["improvement_vs_no_growth"]),
        "fixed_sphere_minus_paraboloid_holdout_rmse_m": float(fixed_row["holdout_rmse_m"] - paraboloid_row["holdout_rmse_m"]),
        "maximum_observed_T_h_over_S": float(phase["T_h_over_S"].max()),
        "maximum_holdout_T_h_over_S": float(phase[phase["split"].eq("holdout")]["T_h_over_S"].max()),
        "holdout_pairing_empirical_p": pairing_p,
        "phase_A_holdout_depth_rmse_m": float(inverse_metrics[(inverse_metrics.model == "fixed hidden sphere") & (inverse_metrics.branch == "Phase A / opening") & (inverse_metrics.split == "holdout")]["rmse_m"].iloc[0]),
        "phase_B_holdout_depth_rmse_m": float(inverse_metrics[(inverse_metrics.model == "fixed hidden sphere") & (inverse_metrics.branch == "Phase B / returning") & (inverse_metrics.split == "holdout")]["rmse_m"].iloc[0]),
        "frozen_scale_phase_B_points": int((phase["T_h_over_S"] > 1).sum()),
        "frozen_scale_invalid_inverse_points": int((~phase["real_inverse"]).sum()),
        "median_abs_closure_residual_holdout": float(phase[phase["split"].eq("holdout")]["closure_residual"].abs().median()),
        "mixed_parent_sphere_S_m": s_mixed,
        "threshold_fixed_sphere": {
            str(row.threshold_mm): {
                "S_m": float(row.S_m),
                "holdout_rmse_m": float(row.holdout_rmse_m),
                "improvement_vs_no_growth": float(row.improvement_vs_no_growth),
                "holdout_pairing_p": float(row.holdout_pairing_p),
                "development_S_cv": float(row.development_S_cv),
            }
            for _, row in threshold_models[threshold_models["model"].eq("fixed hidden sphere")].iterrows()
        },
        "interpretation": {
            "exact_fixed_sphere_gate": exact_gate,
            "evolving_curvature_scale": evolving,
            "all_observed_points_on_opening_side": all_phase_a,
            "phase_B_or_reclosure_observed": not all_phase_a,
            "fixed_sphere_and_local_paraboloid_distinguishable": abs(float(fixed_row["holdout_rmse_m"] - paraboloid_row["holdout_rmse_m"])) > 0.005,
            "stagewise_effective_S_is_diagnostic_not_independent": True,
            "physical_time_identity_established": False,
        },
        "claim_boundary": "Matched independent scour experiments test a transferable cap coordinate, not a directly observed hidden sphere or longitudinal Time wave.",
    }

    stage.to_csv(RESULTS / "T469_STAGE_GEOMETRY.csv", index=False)
    models.to_csv(RESULTS / "T469_MODEL_METRICS.csv", index=False)
    predictions.to_csv(RESULTS / "T469_MODEL_PREDICTIONS.csv", index=False)
    inverse.to_csv(RESULTS / "T469_INVERSE_DEPTH.csv", index=False)
    inverse_metrics.to_csv(RESULTS / "T469_INVERSE_METRICS.csv", index=False)
    phase.to_csv(RESULTS / "T469_PHASE_COORDINATES.csv", index=False)
    ideal.to_csv(RESULTS / "T469_IDEAL_COORDINATE.csv", index=False)
    curves.to_csv(RESULTS / "T469_MODEL_CURVES.csv", index=False)
    directional.to_csv(RESULTS / "T469_DIRECTIONAL_EFFECTIVE_SCALE.csv", index=False)
    bootstrap.to_csv(RESULTS / "T469_SPHERE_BOOTSTRAP.csv", index=False)
    pairing.to_csv(RESULTS / "T469_HOLDOUT_PAIRING_NULL.csv", index=False)
    scale_control.to_csv(RESULTS / "T469_SCALE_MIXING_CONTROL.csv", index=False)
    threshold_stage.to_csv(RESULTS / "T469_THRESHOLD_STAGE_GEOMETRY.csv", index=False)
    threshold_models.to_csv(RESULTS / "T469_THRESHOLD_MODEL_METRICS.csv", index=False)
    (RESULTS / "T469_PARAMETERS.json").write_text(json.dumps(params, indent=2), encoding="utf-8")
    (RESULTS / "T469_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
