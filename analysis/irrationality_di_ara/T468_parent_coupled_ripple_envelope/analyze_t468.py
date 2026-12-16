"""T468: parent-coupled ripple shells and their accumulated cone envelope.

The source contains 15 independently restarted scour experiments stopped at
different durations.  This script therefore tests an ensemble maturation
signature, never a literal observation of one ripple moving through one bed.
"""

from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
T467_ROOT = ROOT.parent / "T467_light_cone_scour_occupation_equivalence"
T467_RESULTS = T467_ROOT / "results"

spec = importlib.util.spec_from_file_location("t467_analysis", T467_ROOT / "analyze_t467.py")
t467 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(t467)

PRIMARY_THRESHOLD_M = 0.002
THRESHOLDS_M = (0.001, 0.002, 0.005)
N_SECTORS = 72
MIN_SECTOR_CELLS = 8
OUTWARD_TOLERANCE_M = t467.GRID_M
N_CHRONOLOGY_NULL = 5000
N_ROTATION_NULL = 3000
RNG = np.random.default_rng(468)


def rank_corr(x: np.ndarray, y: np.ndarray) -> float:
    mask = np.isfinite(x) & np.isfinite(y)
    if mask.sum() < 3:
        return float("nan")
    xr = pd.Series(x[mask]).rank(method="average").to_numpy()
    yr = pd.Series(y[mask]).rank(method="average").to_numpy()
    if np.std(xr) == 0 or np.std(yr) == 0:
        return float("nan")
    return float(np.corrcoef(xr, yr)[0, 1])


def shell_from_anchor(raster: dict, component: np.ndarray, anchor: tuple[float, float]) -> dict:
    dx = raster["x"] - anchor[0]
    dy = raster["y"] - anchor[1]
    radius = np.hypot(dx, dy)
    angle = (np.arctan2(dy, dx) + 2 * np.pi) % (2 * np.pi)
    sector = np.minimum((angle / (2 * np.pi) * N_SECTORS).astype(int), N_SECTORS - 1)
    theta = (np.arange(N_SECTORS) + 0.5) * 2 * np.pi / N_SECTORS
    reach = np.full(N_SECTORS, np.nan, dtype=float)
    counts = np.zeros(N_SECTORS, dtype=int)
    for index in range(N_SECTORS):
        values = radius[component & (sector == index)]
        counts[index] = len(values)
        if len(values) >= MIN_SECTOR_CELLS:
            reach[index] = float(np.quantile(values, 0.95))
    return {"theta": theta, "reach": reach, "counts": counts}


def harmonic_fit(theta: np.ndarray, reach: np.ndarray, order: int) -> dict:
    mask = np.isfinite(reach)
    tt = theta[mask]
    rr = reach[mask]
    parameter_count = 1 + 2 * order
    minimum_observations = max(2, 2 * parameter_count)
    if len(rr) < minimum_observations:
        return {
            "coefficients": np.full(parameter_count, np.nan),
            "predicted": np.full(len(rr), np.nan),
            "mask": mask,
            "rmse_m": float("nan"),
            "nrmse": float("nan"),
            "r2": float("nan"),
            "observations": int(len(rr)),
            "minimum_observations": int(minimum_observations),
            "resolved": False,
        }
    columns = [np.ones_like(tt)]
    for harmonic in range(1, order + 1):
        columns.extend([np.cos(harmonic * tt), np.sin(harmonic * tt)])
    matrix = np.column_stack(columns)
    coefficients, *_ = np.linalg.lstsq(matrix, rr, rcond=None)
    predicted = matrix @ coefficients
    scale = float(np.median(rr))
    rmse = float(np.sqrt(np.mean((rr - predicted) ** 2)))
    ss_total = float(np.sum((rr - rr.mean()) ** 2))
    ss_residual = float(np.sum((rr - predicted) ** 2))
    return {
        "coefficients": coefficients,
        "predicted": predicted,
        "mask": mask,
        "rmse_m": rmse,
        "nrmse": rmse / scale if scale > 0 else float("nan"),
        "r2": 1 - ss_residual / ss_total if ss_total > 0 else float("nan"),
        "observations": int(len(rr)),
        "minimum_observations": int(minimum_observations),
        "resolved": True,
    }


def fit_free_circle(theta: np.ndarray, reach: np.ndarray, anchor: tuple[float, float]) -> dict:
    mask = np.isfinite(reach)
    x = anchor[0] + reach[mask] * np.cos(theta[mask])
    y = anchor[1] + reach[mask] * np.sin(theta[mask])
    matrix = np.column_stack([2 * x, 2 * y, np.ones_like(x)])
    target = x**2 + y**2
    solution, *_ = np.linalg.lstsq(matrix, target, rcond=None)
    cx, cy, constant = solution
    radius_sq = constant + cx**2 + cy**2
    fitted_radius = math.sqrt(max(radius_sq, 0.0))
    residual = np.hypot(x - cx, y - cy) - fitted_radius
    return {
        "center_x_m": float(cx),
        "center_y_m": float(cy),
        "radius_m": float(fitted_radius),
        "rmse_m": float(np.sqrt(np.mean(residual**2))),
    }


def shell_area(reach: np.ndarray) -> float:
    valid = reach[np.isfinite(reach)]
    return float(np.pi * np.mean(valid**2)) if len(valid) else float("nan")


def profile_coherence(matrix: np.ndarray) -> float:
    correlations = []
    for left in range(len(matrix)):
        for right in range(left + 1, len(matrix)):
            mask = np.isfinite(matrix[left]) & np.isfinite(matrix[right])
            if mask.sum() < 12:
                continue
            a = matrix[left, mask] / np.nanmedian(matrix[left, mask])
            b = matrix[right, mask] / np.nanmedian(matrix[right, mask])
            if np.std(a) > 0 and np.std(b) > 0:
                correlations.append(float(np.corrcoef(a, b)[0, 1]))
    return float(np.median(correlations)) if correlations else float("nan")


def pairwise_dominance(matrix: np.ndarray, order: np.ndarray | None = None) -> float:
    ordered = matrix if order is None else matrix[order]
    scores = []
    for earlier in range(len(ordered)):
        for later in range(earlier + 1, len(ordered)):
            mask = np.isfinite(ordered[earlier]) & np.isfinite(ordered[later])
            if mask.sum() >= 12:
                scores.append(float(np.mean(ordered[later, mask] + OUTWARD_TOLERANCE_M >= ordered[earlier, mask])))
    return float(np.mean(scores)) if scores else float("nan")


def adjacent_rows(matrix: np.ndarray, stages: list[str], hours: np.ndarray) -> tuple[list[dict], list[dict]]:
    summary = []
    detail = []
    for index in range(len(matrix) - 1):
        earlier = matrix[index]
        later = matrix[index + 1]
        mask = np.isfinite(earlier) & np.isfinite(later)
        delta = later - earlier
        transition = f"{stages[index]} → {stages[index + 1]}"
        summary.append({
            "transition": transition,
            "from_stage": stages[index],
            "to_stage": stages[index + 1],
            "from_hours": float(hours[index]),
            "to_hours": float(hours[index + 1]),
            "common_sectors": int(mask.sum()),
            "outward_fraction": float(np.mean(delta[mask] + OUTWARD_TOLERANCE_M >= 0)) if mask.any() else np.nan,
            "median_delta_m": float(np.median(delta[mask])) if mask.any() else np.nan,
            "primary_eligible": bool(mask.sum() >= 12),
        })
        for sector in np.flatnonzero(mask):
            detail.append({
                "transition": transition,
                "transition_index": index + 1,
                "angle_deg": float((sector + 0.5) * 360 / N_SECTORS),
                "delta_cm": float(100 * delta[sector]),
                "direction": "outward / unchanged" if delta[sector] + OUTWARD_TOLERANCE_M >= 0 else "inward",
            })
    return summary, detail


def fit_envelope_models(hours: np.ndarray, radius: np.ndarray, development: np.ndarray) -> tuple[pd.DataFrame, pd.DataFrame]:
    model_specs: dict[str, tuple[np.ndarray, dict]] = {
        "physical-time linear": (hours, {}),
        "square-root growth": (np.sqrt(hours), {}),
    }
    best_log = None
    for curvature in np.logspace(-4, 1, 300):
        feature = np.log1p(curvature * hours)
        matrix = np.column_stack([np.ones(development.sum()), feature[development]])
        beta, *_ = np.linalg.lstsq(matrix, radius[development], rcond=None)
        error = float(np.sqrt(np.mean((radius[development] - matrix @ beta) ** 2)))
        if best_log is None or error < best_log[0]:
            best_log = (error, curvature, feature)
    assert best_log is not None
    model_specs["logarithmic growth"] = (best_log[2], {"curvature": best_log[1]})

    best_sat = None
    for rate in np.logspace(-5, 1, 400):
        feature = np.exp(-rate * hours)
        matrix = np.column_stack([np.ones(development.sum()), feature[development]])
        beta, *_ = np.linalg.lstsq(matrix, radius[development], rcond=None)
        error = float(np.sqrt(np.mean((radius[development] - matrix @ beta) ** 2)))
        if best_sat is None or error < best_sat[0]:
            best_sat = (error, rate, feature)
    assert best_sat is not None
    model_specs["saturating growth"] = (best_sat[2], {"rate": best_sat[1]})

    predictions = []
    metrics = []
    holdout = ~development
    for name, (feature, parameters) in model_specs.items():
        matrix_dev = np.column_stack([np.ones(development.sum()), feature[development]])
        beta, *_ = np.linalg.lstsq(matrix_dev, radius[development], rcond=None)
        pred = np.column_stack([np.ones(len(hours)), feature]) @ beta
        pred = np.maximum(pred, 0.0)
        for hour, actual, value in zip(hours, radius, pred):
            predictions.append({"hours": float(hour), "actual_radius_m": float(actual), "radius_m": float(value), "series": name})
        metrics.append({
            "model": name,
            "development_rmse_m": float(np.sqrt(np.mean((radius[development] - pred[development]) ** 2))),
            "holdout_rmse_m": float(np.sqrt(np.mean((radius[holdout] - pred[holdout]) ** 2))),
            "holdout_mae_m": float(np.mean(np.abs(radius[holdout] - pred[holdout]))),
            "parameters": json.dumps({"intercept": float(beta[0]), "slope": float(beta[1]), **parameters}, sort_keys=True),
        })
    baseline = float(np.median(radius[development]))
    baseline_pred = np.full(len(hours), baseline)
    for hour, actual, value in zip(hours, radius, baseline_pred):
        predictions.append({"hours": float(hour), "actual_radius_m": float(actual), "radius_m": float(value), "series": "no-growth baseline"})
    baseline_rmse = float(np.sqrt(np.mean((radius[holdout] - baseline_pred[holdout]) ** 2)))
    metrics.append({
        "model": "no-growth baseline",
        "development_rmse_m": float(np.sqrt(np.mean((radius[development] - baseline_pred[development]) ** 2))),
        "holdout_rmse_m": baseline_rmse,
        "holdout_mae_m": float(np.mean(np.abs(radius[holdout] - baseline_pred[holdout]))),
        "parameters": json.dumps({"median_radius_m": baseline}),
    })
    metric_frame = pd.DataFrame(metrics)
    metric_frame["improvement_vs_no_growth"] = 1 - metric_frame["holdout_rmse_m"] / baseline_rmse
    actual_rows = [{"hours": float(hour), "actual_radius_m": float(actual), "radius_m": float(actual), "series": "observed shell radius"} for hour, actual in zip(hours, radius)]
    return pd.DataFrame(actual_rows + predictions), metric_frame


def histogram_rows(values: np.ndarray, observed: float, label: str, bins: int = 30) -> list[dict]:
    counts, edges = np.histogram(values, bins=bins)
    output = []
    for count, left, right in zip(counts, edges[:-1], edges[1:]):
        output.append({
            "control": label,
            "bin_mid": float((left + right) / 2),
            "count": int(count),
            "observed": float(observed),
        })
    return output


def extract_at_threshold(raster_objects: list[dict], threshold: float, apex_frame: pd.DataFrame) -> dict:
    parent_profiles = []
    apex_profiles = []
    offset_profiles = []
    stage_rows = []
    model_rows = []
    boundary_rows = []
    for obj, (_, apex_row) in zip(raster_objects, apex_frame.iterrows()):
        raster = obj["raster"]
        depth = np.where(raster["valid"], np.maximum(-raster["z"], 0.0), 0.0)
        component, _ = t467.main_eroded_component(depth, raster["valid"], threshold)
        parent_shell = shell_from_anchor(raster, component, (0.0, 0.0))
        apex_shell = shell_from_anchor(raster, component, (float(apex_row.apex_x_m), float(apex_row.apex_y_m)))
        offset_shell = shell_from_anchor(raster, component, (0.2, 0.0))
        parent_profiles.append(parent_shell["reach"])
        apex_profiles.append(apex_shell["reach"])
        offset_profiles.append(offset_shell["reach"])

        valid = np.isfinite(parent_shell["reach"])
        reach = parent_shell["reach"]
        theta = parent_shell["theta"]
        fits = {order: harmonic_fit(theta, reach, order) for order in (0, 1, 2, 5)}
        free_circle = fit_free_circle(theta, reach, (0.0, 0.0))
        median_radius = float(np.nanmedian(reach))
        first_amplitude = float(np.hypot(fits[2]["coefficients"][1], fits[2]["coefficients"][2])) if fits[2]["resolved"] else np.nan
        second_amplitude = float(np.hypot(fits[2]["coefficients"][3], fits[2]["coefficients"][4])) if fits[2]["resolved"] else np.nan
        stage_rows.append({
            "stage": obj["stage"],
            "hours": obj["hours"],
            "split": obj["split"],
            "threshold_mm": threshold * 1000,
            "valid_sectors": int(valid.sum()),
            "coverage_fraction": float(valid.mean()),
            "median_radius_m": median_radius,
            "shell_area_m2": shell_area(reach),
            "radius_q10_m": float(np.nanquantile(reach, 0.1)),
            "radius_q90_m": float(np.nanquantile(reach, 0.9)),
            "anisotropy_q90_q10": float(np.nanquantile(reach, 0.9) / np.nanquantile(reach, 0.1)),
            "circle_nrmse": fits[0]["nrmse"],
            "order2_nrmse": fits[2]["nrmse"],
            "order5_nrmse": fits[5]["nrmse"],
            "first_harmonic_fraction": first_amplitude / median_radius,
            "second_harmonic_fraction": second_amplitude / median_radius,
            "free_center_x_m": free_circle["center_x_m"],
            "free_center_y_m": free_circle["center_y_m"],
            "free_center_drift_m": float(np.hypot(free_circle["center_x_m"], free_circle["center_y_m"])),
            "free_center_drift_fraction": float(np.hypot(free_circle["center_x_m"], free_circle["center_y_m"]) / median_radius),
            "free_circle_nrmse": free_circle["rmse_m"] / median_radius,
        })
        for order, name in [(0, "parent-centred circle"), (1, "first-harmonic displaced circle"), (2, "order-two distorted sphere"), (5, "order-five flexible envelope")]:
            model_rows.append({
                "stage": obj["stage"],
                "hours": obj["hours"],
                "split": obj["split"],
                "threshold_mm": threshold * 1000,
                "model": name,
                "nrmse": fits[order]["nrmse"],
                "r2": fits[order]["r2"],
                "observed_sectors": fits[order]["observations"],
                "minimum_sectors": fits[order]["minimum_observations"],
                "resolved": fits[order]["resolved"],
            })
        if math.isclose(threshold, PRIMARY_THRESHOLD_M):
            for sector in np.flatnonzero(valid):
                boundary_rows.append({
                    "stage": obj["stage"],
                    "hours": obj["hours"],
                    "split": obj["split"],
                    "sector": int(sector),
                    "angle_deg": float(np.degrees(theta[sector])),
                    "radius_m": float(reach[sector]),
                    "x_m": float(reach[sector] * np.cos(theta[sector])),
                    "y_m": float(reach[sector] * np.sin(theta[sector])),
                })
    return {
        "parent": np.asarray(parent_profiles),
        "apex": np.asarray(apex_profiles),
        "offset": np.asarray(offset_profiles),
        "stage": pd.DataFrame(stage_rows),
        "models": pd.DataFrame(model_rows),
        "boundary": pd.DataFrame(boundary_rows),
    }


def main() -> None:
    source_profile = pd.read_csv(T467_RESULTS / "T467_SOURCE_PROFILE.csv").sort_values("hours").reset_index(drop=True)
    raster_objects = []
    for index, (filename, label, hours) in enumerate(t467.STAGES):
        print(f"[{index + 1:02d}/15] {label}: rasterizing {filename}", flush=True)
        raster_objects.append({
            "stage": label,
            "hours": float(hours),
            "split": "development" if hours <= t467.DEV_HOURS_MAX else "holdout",
            "raster": t467.rasterize(t467.DEM_ROOT / filename),
        })

    extracted = {}
    for threshold in THRESHOLDS_M:
        print(f"extracting shells at {threshold * 1000:.0f} mm", flush=True)
        extracted[threshold] = extract_at_threshold(raster_objects, threshold, source_profile)

    primary = extracted[PRIMARY_THRESHOLD_M]
    stage = primary["stage"].copy()
    profiles = primary["parent"]
    stages = stage["stage"].tolist()
    hours = stage["hours"].to_numpy(float)
    development = stage["split"].eq("development").to_numpy()
    radii = stage["median_radius_m"].to_numpy(float)

    adjacent, increments = adjacent_rows(profiles, stages, hours)
    adjacent_frame = pd.DataFrame(adjacent)
    increment_frame = pd.DataFrame(increments)
    observed_dominance = pairwise_dominance(profiles)
    chronology_null = np.asarray([pairwise_dominance(profiles, RNG.permutation(len(profiles))) for _ in range(N_CHRONOLOGY_NULL)])
    chronology_p = float((1 + np.sum(chronology_null >= observed_dominance)) / (1 + len(chronology_null)))

    observed_coherence = profile_coherence(profiles)
    rotation_null = []
    for _ in range(N_ROTATION_NULL):
        rotated = np.vstack([np.roll(row, int(RNG.integers(0, N_SECTORS))) for row in profiles])
        rotation_null.append(profile_coherence(rotated))
    rotation_null = np.asarray(rotation_null)
    rotation_p = float((1 + np.sum(rotation_null >= observed_coherence)) / (1 + len(rotation_null)))

    anchor_rows = []
    for label, matrix in [("fixed parent (0,0)", primary["parent"]), ("stage-fitted erosion apex", primary["apex"]), ("fixed 20 cm offset", primary["offset"])]:
        circle_errors = []
        for row in matrix:
            fit = harmonic_fit((np.arange(N_SECTORS) + 0.5) * 2 * np.pi / N_SECTORS, row, 0)
            circle_errors.append(fit["nrmse"])
        anchor_rows.append({
            "anchor": label,
            "median_circle_nrmse": float(np.nanmedian(circle_errors)),
            "cross_stage_coherence": profile_coherence(matrix),
            "all_pairs_dominance": pairwise_dominance(matrix),
            "median_coverage_fraction": float(np.mean(np.isfinite(matrix))),
        })
    anchor_frame = pd.DataFrame(anchor_rows)

    envelope_predictions, envelope_metrics = fit_envelope_models(hours, radii, development)
    envelope_predictions["log10_hours"] = np.log10(envelope_predictions["hours"])
    envelope_metrics = envelope_metrics.sort_values("holdout_rmse_m").reset_index(drop=True)

    sensitivity_rows = []
    for threshold, objects in extracted.items():
        matrix = objects["parent"]
        metrics = objects["stage"]
        sensitivity_rows.append({
            "threshold_mm": threshold * 1000,
            "radius_time_spearman": rank_corr(metrics["hours"].to_numpy(float), metrics["median_radius_m"].to_numpy(float)),
            "area_time_spearman": rank_corr(metrics["hours"].to_numpy(float), metrics["shell_area_m2"].to_numpy(float)),
            "all_pairs_dominance": pairwise_dominance(matrix),
            "median_order2_nrmse": float(metrics["order2_nrmse"].median()),
            "median_coverage_fraction": float(metrics["coverage_fraction"].median()),
        })
    sensitivity = pd.DataFrame(sensitivity_rows)

    shell_silhouette = []
    final_radius = float(radii[-1])
    for _, row in stage.iterrows():
        log_hours = math.log10(float(row.hours))
        for side, sign in [("+ shell reach", 1), ("− shell reach", -1)]:
            shell_silhouette.append({
                "stage": row.stage,
                "hours": float(row.hours),
                "log10_hours": log_hours,
                "side": side,
                "radius_m": sign * float(row.median_radius_m),
                "radius_fraction_final": sign * float(row.median_radius_m) / final_radius,
            })

    maturity = stage[["stage", "hours", "split", "median_radius_m", "shell_area_m2"]].copy()
    maturity["log10_hours"] = np.log10(maturity["hours"])
    maturity["radius_fraction_final"] = maturity["median_radius_m"] / maturity["median_radius_m"].iloc[-1]
    maturity["area_fraction_final"] = maturity["shell_area_m2"] / maturity["shell_area_m2"].iloc[-1]
    maturity_long = maturity.melt(
        id_vars=["stage", "hours", "split", "log10_hours"],
        value_vars=["radius_fraction_final", "area_fraction_final"],
        var_name="coordinate",
        value_name="fraction_final",
    )
    maturity_long["series"] = maturity_long["coordinate"].map({
        "radius_fraction_final": "median shell radius",
        "area_fraction_final": "resolved shell area",
    })

    representative = primary["boundary"][primary["boundary"].stage.isin(["5 min", "24 h", "11 d"])].copy()
    angular_selected = primary["boundary"][primary["boundary"].stage.isin(["5 min", "4 h", "24 h", "72 h", "11 d"])].copy()

    null_hist = pd.DataFrame(
        histogram_rows(chronology_null, observed_dominance, "stage-order shuffle")
        + histogram_rows(rotation_null, observed_coherence, "independent angular rotation")
    )

    best_model = str(envelope_metrics.iloc[0]["model"])
    best_improvement = float(envelope_metrics.iloc[0]["improvement_vs_no_growth"])
    radius_spearman = rank_corr(hours, radii)
    area_spearman = rank_corr(hours, stage["shell_area_m2"].to_numpy(float))
    shell_models = primary["models"].pivot(index="stage", columns="model", values="nrmse")
    paired_order2 = shell_models.dropna(subset=["parent-centred circle", "order-two distorted sphere"])
    paired_order5 = shell_models.dropna(subset=["order-two distorted sphere", "order-five flexible envelope"])
    median_circle = float(paired_order2["parent-centred circle"].median())
    median_order2 = float(paired_order2["order-two distorted sphere"].median())
    median_order5 = float(paired_order5["order-five flexible envelope"].median()) if len(paired_order5) else np.nan
    order2_gain = float(np.median(1 - paired_order2["order-two distorted sphere"] / paired_order2["parent-centred circle"]))
    flexibility_remaining = float(np.median(1 - paired_order5["order-five flexible envelope"] / paired_order5["order-two distorted sphere"])) if len(paired_order5) else np.nan

    result = {
        "test": "T468",
        "question": "Do matched scour maturities form parent-coupled distorted ripple shells whose stack produces a cone-like envelope?",
        "source_design": "15 independently restarted complex-pier experiments; ensemble maturation, not repeated scans of one bed",
        "parent_anchor": "documented obstruction centre (0,0), fixed before extraction",
        "radius_time_spearman": radius_spearman,
        "area_time_spearman": area_spearman,
        "all_pairs_dominance": observed_dominance,
        "chronology_shuffle_p": chronology_p,
        "median_adjacent_outward_fraction": float(adjacent_frame.loc[adjacent_frame["primary_eligible"], "outward_fraction"].median()),
        "primary_adjacent_transitions": int(adjacent_frame["primary_eligible"].sum()),
        "profile_coherence": observed_coherence,
        "rotation_shuffle_p": rotation_p,
        "median_circle_nrmse": median_circle,
        "median_order2_nrmse": median_order2,
        "median_order5_nrmse": median_order5,
        "order2_error_reduction_vs_circle": order2_gain,
        "remaining_error_reduction_order5_vs_order2": flexibility_remaining,
        "resolved_order2_stages": int(len(paired_order2)),
        "resolved_order5_stages": int(len(paired_order5)),
        "best_holdout_envelope_model": best_model,
        "best_holdout_improvement_vs_no_growth": best_improvement,
        "interpretation": {
            "parent_linked_shells_recoverable": bool(stage["coverage_fraction"].median() >= 0.6),
            "order2_distortion_material": bool(order2_gain >= 0.15),
            "nested_ensemble_expansion": bool(chronology_p <= 0.05 and radius_spearman > 0),
            "development_growth_beats_no_growth": bool(best_improvement > 0),
            "cycle_level_mechanism_observed": False,
        },
    }

    primary["boundary"].to_csv(RESULTS / "T468_BOUNDARY_SHELLS.csv", index=False)
    representative.to_csv(RESULTS / "T468_REPRESENTATIVE_SHELLS.csv", index=False)
    angular_selected.to_csv(RESULTS / "T468_ANGULAR_SELECTED.csv", index=False)
    stage.to_csv(RESULTS / "T468_STAGE_METRICS.csv", index=False)
    primary["models"].to_csv(RESULTS / "T468_SHELL_MODEL_METRICS.csv", index=False)
    adjacent_frame.to_csv(RESULTS / "T468_ADJACENT_EXPANSION.csv", index=False)
    increment_frame.to_csv(RESULTS / "T468_ANGULAR_INCREMENTS.csv", index=False)
    anchor_frame.to_csv(RESULTS / "T468_ANCHOR_CONTROLS.csv", index=False)
    envelope_predictions.to_csv(RESULTS / "T468_ENVELOPE_PREDICTIONS.csv", index=False)
    envelope_metrics.to_csv(RESULTS / "T468_ENVELOPE_MODEL_METRICS.csv", index=False)
    sensitivity.to_csv(RESULTS / "T468_THRESHOLD_SENSITIVITY.csv", index=False)
    pd.DataFrame(shell_silhouette).to_csv(RESULTS / "T468_SHELL_SILHOUETTE.csv", index=False)
    maturity_long.to_csv(RESULTS / "T468_MATURITY_COORDINATES.csv", index=False)
    null_hist.to_csv(RESULTS / "T468_NULL_HISTOGRAMS.csv", index=False)
    np.savez_compressed(
        RESULTS / "T468_NULL_DISTRIBUTIONS.npz",
        chronology=chronology_null,
        rotation=rotation_null,
    )
    (RESULTS / "T468_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
