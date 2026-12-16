"""T467: test light-cone / local-scour occupation-space equivalence.

The primary evidence is the raw 3D bed geometry.  The script registers each
independent NUMPIERS experiment by the same pre-declared rule, then compares a
linear cone with named alternatives on complete late-duration holdouts.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
DEM_ROOT = SOURCE / "extracted" / "dem_xyz" / "DEM_xyz"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

GRID_M = 0.005
PRIMARY_THRESHOLD_M = 0.002
N_ANGLE = 36
N_RADIAL = 60
RNG = np.random.default_rng(467)

STAGES = [
    ("five_minutes.dat", "5 min", 1 / 12),
    ("ten_minutes.dat", "10 min", 1 / 6),
    ("thirty_minutes.dat", "30 min", 0.5),
    ("sixty_minutes.dat", "60 min", 1.0),
    ("one_hundred_and_twenty_minutes.dat", "120 min", 2.0),
    ("four_hours.dat", "4 h", 4.0),
    ("eight_hours.dat", "8 h", 8.0),
    ("twelve_hours.dat", "12 h", 12.0),
    ("twenty_four_hours.dat", "24 h", 24.0),
    ("thirty_six_hours.dat", "36 h", 36.0),
    ("forty_eight_hours.dat", "48 h", 48.0),
    ("seventy_two_hours.dat", "72 h", 72.0),
    ("five_days.dat", "5 d", 120.0),
    ("eight_days.dat", "8 d", 192.0),
    ("eleven_days.dat", "11 d", 264.0),
]
DEV_HOURS_MAX = 36.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def rasterize(path: Path) -> dict:
    frame = pd.read_csv(
        path,
        sep=r"\s+",
        dtype={"x": "float32", "y": "float32", "z": "float32"},
    )
    frame = frame.replace([np.inf, -np.inf], np.nan).dropna(subset=["x", "y", "z"])
    x = frame["x"].to_numpy(np.float64)
    y = frame["y"].to_numpy(np.float64)
    z = frame["z"].to_numpy(np.float64)
    xmin = math.floor(float(x.min()) / GRID_M) * GRID_M
    ymin = math.floor(float(y.min()) / GRID_M) * GRID_M
    xmax = math.ceil(float(x.max()) / GRID_M) * GRID_M
    ymax = math.ceil(float(y.max()) / GRID_M) * GRID_M
    nx = int(round((xmax - xmin) / GRID_M)) + 1
    ny = int(round((ymax - ymin) / GRID_M)) + 1
    ix = np.clip(np.floor((x - xmin) / GRID_M).astype(int), 0, nx - 1)
    iy = np.clip(np.floor((y - ymin) / GRID_M).astype(int), 0, ny - 1)
    flat = iy * nx + ix
    count = np.bincount(flat, minlength=nx * ny)
    zsum = np.bincount(flat, weights=z, minlength=nx * ny)
    zgrid = np.full(nx * ny, np.nan, dtype=float)
    valid = count > 0
    zgrid[valid] = zsum[valid] / count[valid]
    zgrid = zgrid.reshape(ny, nx)
    valid = valid.reshape(ny, nx)
    xc = xmin + (np.arange(nx) + 0.5) * GRID_M
    yc = ymin + (np.arange(ny) + 0.5) * GRID_M
    xx, yy = np.meshgrid(xc, yc)
    return {
        "rows": int(len(frame)),
        "raw_min": [float(x.min()), float(y.min()), float(z.min())],
        "raw_max": [float(x.max()), float(y.max()), float(z.max())],
        "z": zgrid,
        "valid": valid,
        "x": xx,
        "y": yy,
        "count": count.reshape(ny, nx),
    }


def main_eroded_component(depth: np.ndarray, valid: np.ndarray, threshold: float) -> tuple[np.ndarray, list[dict]]:
    occupied = valid & (depth >= threshold)
    if not occupied.any():
        return np.zeros_like(occupied, dtype=bool), []
    seen = np.zeros_like(occupied, dtype=bool)
    ny, nx = depth.shape
    components = []
    for start_row, start_col in zip(*np.where(occupied)):
        if seen[start_row, start_col]:
            continue
        queue = deque([(start_row, start_col)])
        seen[start_row, start_col] = True
        points = []
        while queue:
            row, col = queue.popleft()
            points.append((row, col))
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    rr, cc = row + dr, col + dc
                    if 0 <= rr < ny and 0 <= cc < nx and occupied[rr, cc] and not seen[rr, cc]:
                        seen[rr, cc] = True
                        queue.append((rr, cc))
        rows, cols = zip(*points)
        rows = np.asarray(rows, dtype=int)
        cols = np.asarray(cols, dtype=int)
        components.append({
            "rows": rows,
            "cols": cols,
            "cells": int(len(points)),
            "volume_cells_m": float(depth[rows, cols].sum()),
            "max_depth_m": float(depth[rows, cols].max()),
        })
    eligible = [item for item in components if item["cells"] >= 50]
    if not eligible:
        return np.zeros_like(occupied, dtype=bool), components
    selected = max(eligible, key=lambda item: item["volume_cells_m"])
    component = np.zeros_like(occupied, dtype=bool)
    component[selected["rows"], selected["cols"]] = True
    audit = [{key: value for key, value in item.items() if key not in {"rows", "cols"}} for item in components]
    return component, audit


def register_geometry(raster: dict, threshold: float, center: tuple[float, float] | None = None) -> dict:
    z = raster["z"]
    valid = raster["valid"]
    depth = np.where(valid, np.maximum(-z, 0.0), 0.0)
    component, fragments = main_eroded_component(depth, valid, threshold)
    if component.sum() < 50:
        raise ValueError("Deepest eroded component is too small for stable registration")
    dmax = float(depth[component].max())
    if center is None:
        cutoff = float(np.quantile(depth[component], 0.995))
        peak = component & (depth >= cutoff)
        weights = np.maximum(depth[peak] - cutoff, dmax * 1e-6)
        x0 = float(np.average(raster["x"][peak], weights=weights))
        y0 = float(np.average(raster["y"][peak], weights=weights))
    else:
        x0, y0 = center
    dx = raster["x"] - x0
    dy = raster["y"] - y0
    rho = np.hypot(dx, dy)
    theta = (np.arctan2(dy, dx) + 2 * np.pi) % (2 * np.pi)
    sector = np.minimum((theta / (2 * np.pi) * N_ANGLE).astype(int), N_ANGLE - 1)
    rtheta = np.full(N_ANGLE, np.nan)
    for k in range(N_ANGLE):
        values = rho[component & (sector == k)]
        if len(values) >= 8:
            rtheta[k] = float(np.quantile(values, 0.95))
    robust_r = float(np.nanmedian(rtheta))
    if not np.isfinite(robust_r) or robust_r <= GRID_M:
        raise ValueError("No stable rim radius recovered")
    sector_r = rtheta[sector]
    directional_r = np.divide(rho, sector_r, out=np.full_like(rho, np.nan), where=np.isfinite(sector_r) & (sector_r > 0))
    captured_volume = float(depth[component].sum() / max(depth[valid & (depth >= threshold)].sum(), 1e-12))
    return {
        "depth": depth,
        "component": component,
        "dmax": dmax,
        "x0": x0,
        "y0": y0,
        "rho": rho,
        "theta": theta,
        "sector": sector,
        "rtheta": rtheta,
        "R": robust_r,
        "r": rho / robust_r,
        "r_directional": directional_r,
        "captured_volume_fraction": captured_volume,
        "fragment_audit": fragments,
    }


def named_shape(name: str, r: np.ndarray, p: float, b: float, smoother_r=None, smoother_y=None) -> np.ndarray:
    r = np.asarray(r, dtype=float)
    if name == "linear cone":
        return np.clip(1 - r, 0, 1)
    if name == "paraboloid":
        return np.clip(1 - r**2, 0, 1)
    if name == "power bowl":
        return np.clip(1 - r**p, 0, 1)
    if name == "Gaussian bowl":
        numerator = np.exp(-b * r**2) - np.exp(-b)
        denominator = 1 - np.exp(-b)
        return np.where(r <= 1, np.clip(numerator / denominator, 0, 1), 0)
    if name == "development smoother":
        return np.clip(np.interp(r, smoother_r, smoother_y, left=smoother_y[0], right=0), 0, 1)
    raise KeyError(name)


def fit_power(r: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    candidates = np.linspace(0.05, 4.0, 791)
    losses = []
    for p in candidates:
        pred = np.clip(1 - r**p, 0, 1)
        losses.append(float(np.mean((y - pred) ** 2)))
    index = int(np.argmin(losses))
    return float(candidates[index]), float(np.sqrt(losses[index]))


def fit_gaussian(r: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    candidates = np.linspace(0.15, 30.0, 900)
    losses = []
    for b in candidates:
        pred = named_shape("Gaussian bowl", r, 1.0, b)
        losses.append(float(np.mean((y - pred) ** 2)))
    index = int(np.argmin(losses))
    return float(candidates[index]), float(np.sqrt(losses[index]))


def model_metrics(actual: np.ndarray, predicted: np.ndarray) -> dict:
    residual = actual - predicted
    rmse = float(np.sqrt(np.mean(residual**2)))
    mae = float(np.mean(np.abs(residual)))
    overlap = float(np.sum(np.minimum(actual, predicted)))
    union = float(np.sum(np.maximum(actual, predicted)))
    iou = overlap / union if union > 0 else np.nan
    actual_volume = float(np.sum(actual))
    predicted_volume = float(np.sum(predicted))
    volume_bias = (predicted_volume - actual_volume) / actual_volume if actual_volume > 0 else np.nan
    basis = np.clip(4 * np.minimum(np.maximum(np.linspace(0, 1, len(residual)), 0), 1) * (1 - np.minimum(np.maximum(np.linspace(0, 1, len(residual)), 0), 1)), 0, 1)
    return {"rmse": rmse, "mae": mae, "volume_iou": iou, "volume_bias": volume_bias, "residual_mean": float(np.mean(residual))}


def radial_profile(r: np.ndarray, y: np.ndarray) -> pd.DataFrame:
    edges = np.linspace(0, 1.5, N_RADIAL + 1)
    bins = np.digitize(r, edges) - 1
    rows = []
    for k in range(N_RADIAL):
        mask = bins == k
        if mask.sum() >= 3:
            values = y[mask]
            rows.append({
                "radial_bin": k,
                "r": float((edges[k] + edges[k + 1]) / 2),
                "depth_mean": float(np.mean(values)),
                "depth_median": float(np.median(values)),
                "depth_q25": float(np.quantile(values, 0.25)),
                "depth_q75": float(np.quantile(values, 0.75)),
                "cells": int(mask.sum()),
            })
    return pd.DataFrame(rows)


def main() -> None:
    source_rows = []
    stage_objects = []
    radial_rows = []
    heatmap_rows = []
    raw_profile_rows = []
    occupation_rows = []
    angle_rows = []
    component_rows = []

    representative = {"5 min", "24 h", "11 d"}
    for stage_index, (filename, label, hours) in enumerate(STAGES):
        print(f"[{stage_index + 1:02d}/15] {label}: reading {filename}", flush=True)
        raster = rasterize(DEM_ROOT / filename)
        geometry = register_geometry(raster, PRIMARY_THRESHOLD_M)
        split = "development" if hours <= DEV_HOURS_MAX else "holdout"
        mask = raster["valid"] & (geometry["r"] <= 1.5)
        actual = np.where(geometry["depth"] >= PRIMARY_THRESHOLD_M, geometry["depth"] / geometry["dmax"], 0.0)[mask]
        r = geometry["r"][mask]
        theta = geometry["theta"][mask]
        r_directional = geometry["r_directional"][mask]
        profile = radial_profile(r, actual)
        profile["stage"] = label
        profile["hours"] = hours
        profile["split"] = split
        radial_rows.extend(profile.to_dict("records"))

        p_stage, p_rmse = fit_power(profile["r"].to_numpy(), profile["depth_mean"].to_numpy())
        b_stage, b_rmse = fit_gaussian(profile["r"].to_numpy(), profile["depth_mean"].to_numpy())

        source_rows.append({
            "stage": label,
            "hours": hours,
            "split": split,
            "file": filename,
            "raw_rows": raster["rows"],
            "x_min_m": raster["raw_min"][0],
            "x_max_m": raster["raw_max"][0],
            "y_min_m": raster["raw_min"][1],
            "y_max_m": raster["raw_max"][1],
            "z_min_m": raster["raw_min"][2],
            "z_max_m": raster["raw_max"][2],
            "valid_raster_cells": int(raster["valid"].sum()),
            "component_cells": int(geometry["component"].sum()),
            "component_volume_fraction": geometry["captured_volume_fraction"],
            "connected_fragments": len(geometry["fragment_audit"]),
            "rejected_small_fragments": int(sum(item["cells"] < 50 for item in geometry["fragment_audit"])),
            "large_components": int(sum(item["cells"] >= 50 for item in geometry["fragment_audit"])),
            "deepest_rejected_fragment_m": float(max((item["max_depth_m"] for item in geometry["fragment_audit"] if item["cells"] < 50), default=np.nan)),
            "apex_x_m": geometry["x0"],
            "apex_y_m": geometry["y0"],
            "dmax_m": geometry["dmax"],
            "rim_radius_m": geometry["R"],
            "valid_directions": int(np.isfinite(geometry["rtheta"]).sum()),
            "anisotropy_ratio": float(np.nanquantile(geometry["rtheta"], 0.9) / np.nanquantile(geometry["rtheta"], 0.1)),
            "stage_power_p": p_stage,
            "stage_power_rmse": p_rmse,
            "stage_gaussian_b": b_stage,
            "stage_gaussian_rmse": b_rmse,
        })
        ranked_components = sorted(geometry["fragment_audit"], key=lambda item: item["volume_cells_m"], reverse=True)
        selected_volume = max((item["volume_cells_m"] for item in ranked_components if item["cells"] >= 50), default=np.nan)
        total_volume = sum(item["volume_cells_m"] for item in ranked_components)
        for rank, item in enumerate(ranked_components, start=1):
            component_rows.append({
                "stage": label,
                "hours": hours,
                "split": split,
                "volume_rank": rank,
                "cells": item["cells"],
                "integrated_depth_cell_m": item["volume_cells_m"],
                "volume_fraction_all_erosion": item["volume_cells_m"] / total_volume if total_volume else np.nan,
                "max_depth_m": item["max_depth_m"],
                "eligible": item["cells"] >= 50,
                "selected_primary": bool(item["cells"] >= 50 and np.isclose(item["volume_cells_m"], selected_volume)),
            })

        for sector in range(N_ANGLE):
            sector_mask = mask & (geometry["sector"] == sector)
            rs = geometry["r"][sector_mask]
            ys = np.where(geometry["depth"][sector_mask] >= PRIMARY_THRESHOLD_M, geometry["depth"][sector_mask] / geometry["dmax"], 0.0)
            if len(rs) < 30:
                continue
            prof = radial_profile(rs, ys)
            if len(prof) < 8:
                continue
            ps, _ = fit_power(prof["r"].to_numpy(), prof["depth_mean"].to_numpy())
            cone = named_shape("linear cone", rs, 1.0, 1.0)
            angle_rows.append({
                "stage": label,
                "hours": hours,
                "split": split,
                "sector": sector,
                "angle_deg": sector * 360 / N_ANGLE + 180 / N_ANGLE,
                "rim_radius_m": geometry["rtheta"][sector],
                "power_p": ps,
                "cone_rmse": float(np.sqrt(np.mean((ys - cone) ** 2))),
                "cells": int(len(rs)),
            })

        if label in representative:
            # Preserve physical units while reducing the report payload.
            stride = 3
            ys_idx, xs_idx = np.where(raster["valid"])
            ys_idx = ys_idx[::stride]
            xs_idx = xs_idx[::stride]
            for rr, cc in zip(ys_idx, xs_idx):
                heatmap_rows.append({
                    "stage": label,
                    "hours": hours,
                    "x_m": round(float(raster["x"][rr, cc]), 3),
                    "y_m": round(float(raster["y"][rr, cc]), 3),
                    "depth_cm": float(100 * geometry["depth"][rr, cc]),
                })
            for axis in ("X cut", "Y cut"):
                if axis == "X cut":
                    cut = raster["valid"] & (np.abs(raster["y"] - geometry["y0"]) <= GRID_M)
                    coordinate = raster["x"][cut] - geometry["x0"]
                else:
                    cut = raster["valid"] & (np.abs(raster["x"] - geometry["x0"]) <= GRID_M)
                    coordinate = raster["y"][cut] - geometry["y0"]
                order = np.argsort(coordinate)
                for coordinate_value, z_value in zip(coordinate[order], raster["z"][cut][order]):
                    raw_profile_rows.append({
                        "stage": label,
                        "axis": axis,
                        "distance_from_apex_m": float(coordinate_value),
                        "bed_elevation_cm": float(100 * z_value),
                    })

        sample_indices = np.flatnonzero(mask)
        if len(sample_indices) > 3500:
            sample_indices = RNG.choice(sample_indices, size=3500, replace=False)
        flat_r = geometry["r"].ravel()
        flat_depth = geometry["depth"].ravel()
        for index in sample_indices:
            depth_norm = flat_depth[index] / geometry["dmax"] if flat_depth[index] >= PRIMARY_THRESHOLD_M else 0.0
            occupation_rows.append({
                "stage": label,
                "hours": hours,
                "split": split,
                "r": float(flat_r[index]),
                "tau": float(1 - depth_norm),
                "depth_norm": float(depth_norm),
                "ideal_tau": float(min(flat_r[index], 1.5)),
                "position": "inside observed erosion" if depth_norm > 0 else "bed / no resolved erosion",
            })

        stage_objects.append({
            "stage": label,
            "hours": hours,
            "split": split,
            "raster": raster,
            "geometry": geometry,
            "mask": mask,
            "r": r,
            "r_directional": r_directional,
            "theta": theta,
            "actual": actual,
            "profile": profile,
            "p_stage": p_stage,
        })

    source_profile = pd.DataFrame(source_rows)
    radial = pd.DataFrame(radial_rows)
    angles = pd.DataFrame(angle_rows)

    dev_profile = radial[radial["split"].eq("development")]
    fit_r = dev_profile["r"].to_numpy()
    fit_y = dev_profile["depth_mean"].to_numpy()
    p_dev, _ = fit_power(fit_r, fit_y)
    b_dev, _ = fit_gaussian(fit_r, fit_y)
    smoother = dev_profile.groupby("radial_bin", as_index=False).agg(r=("r", "mean"), depth=("depth_mean", "median"))
    smoother_r = smoother["r"].to_numpy()
    smoother_y = smoother["depth"].to_numpy()

    model_rows = []
    stage_metric_rows = []
    residual_rows = []
    for obj in stage_objects:
        for model in ["linear cone", "paraboloid", "power bowl", "Gaussian bowl", "development smoother"]:
            predicted = named_shape(model, obj["r"], p_dev, b_dev, smoother_r, smoother_y)
            metrics = model_metrics(obj["actual"], predicted)
            row = {"stage": obj["stage"], "hours": obj["hours"], "split": obj["split"], "model": model, **metrics}
            model_rows.append(row)
            prof = obj["profile"].copy()
            prof["predicted"] = named_shape(model, prof["r"].to_numpy(), p_dev, b_dev, smoother_r, smoother_y)
            prof["residual"] = prof["depth_mean"] - prof["predicted"]
            for _, rec in prof.iterrows():
                residual_rows.append({
                    "stage": obj["stage"],
                    "hours": obj["hours"],
                    "split": obj["split"],
                    "model": model,
                    "r": float(rec["r"]),
                    "residual": float(rec["residual"]),
                })
        cone_directional = named_shape("linear cone", obj["r_directional"], p_dev, b_dev)
        directional_mask = np.isfinite(obj["r_directional"])
        directional_metrics = model_metrics(obj["actual"][directional_mask], cone_directional[directional_mask])
        stage_metric_rows.append({
            "stage": obj["stage"],
            "hours": obj["hours"],
            "split": obj["split"],
            "dmax_m": obj["geometry"]["dmax"],
            "rim_radius_m": obj["geometry"]["R"],
            "power_p": obj["p_stage"],
            "anisotropy_ratio": float(np.nanquantile(obj["geometry"]["rtheta"], 0.9) / np.nanquantile(obj["geometry"]["rtheta"], 0.1)),
            "directional_cone_rmse": directional_metrics["rmse"],
            "directional_cone_iou": directional_metrics["volume_iou"],
        })

    model_frame = pd.DataFrame(model_rows)
    residual_frame = pd.DataFrame(residual_rows)
    stage_metrics = pd.DataFrame(stage_metric_rows)

    aggregate_rows = []
    for split in ["development", "holdout"]:
        for model, group in model_frame[model_frame["split"].eq(split)].groupby("model"):
            aggregate_rows.append({
                "stage": "MEDIAN",
                "hours": np.nan,
                "split": split,
                "model": model,
                "rmse": float(group["rmse"].median()),
                "mae": float(group["mae"].median()),
                "volume_iou": float(group["volume_iou"].median()),
                "volume_bias": float(group["volume_bias"].median()),
                "residual_mean": float(group["residual_mean"].median()),
            })
    model_frame = pd.concat([model_frame, pd.DataFrame(aggregate_rows)], ignore_index=True)

    holdout = model_frame[(model_frame["split"].eq("holdout")) & (model_frame["stage"].ne("MEDIAN"))]
    winners = holdout.loc[holdout.groupby("stage")["rmse"].idxmin(), ["stage", "model", "rmse"]]
    holdout_median = model_frame[(model_frame["split"].eq("holdout")) & (model_frame["stage"].eq("MEDIAN"))].set_index("model")

    # Whole-stage bootstrap of the free exponent: stages, not raster cells, are the unit.
    dev_ps = source_profile[source_profile["split"].eq("development")]["stage_power_p"].to_numpy()
    boot = np.array([np.median(RNG.choice(dev_ps, size=len(dev_ps), replace=True)) for _ in range(5000)])
    p_ci = [float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))]

    # Controls on complete holdout experiments.
    actual_cone_errors = []
    wrong_center_errors = []
    reverse_errors = []
    directional_actual_errors = []
    shuffled_depth_errors = []
    shuffled_angle_errors = []
    for obj in [item for item in stage_objects if item["split"] == "holdout"]:
        cone = named_shape("linear cone", obj["r"], p_dev, b_dev)
        actual_cone_errors.append(float(np.sqrt(np.mean((obj["actual"] - cone) ** 2))))
        reverse = np.where(obj["r"] <= 1, np.clip(obj["r"], 0, 1), 0)
        reverse_errors.append(float(np.sqrt(np.mean((obj["actual"] - reverse) ** 2))))
        wrong = register_geometry(obj["raster"], PRIMARY_THRESHOLD_M, center=(0.0, 0.0))
        wrong_mask = obj["raster"]["valid"] & (wrong["r"] <= 1.5)
        wrong_actual = np.where(wrong["depth"] >= PRIMARY_THRESHOLD_M, wrong["depth"] / wrong["dmax"], 0.0)[wrong_mask]
        wrong_pred = named_shape("linear cone", wrong["r"][wrong_mask], p_dev, b_dev)
        wrong_center_errors.append(float(np.sqrt(np.mean((wrong_actual - wrong_pred) ** 2))))
        dir_mask = np.isfinite(obj["r_directional"])
        dir_pred = named_shape("linear cone", obj["r_directional"][dir_mask], p_dev, b_dev)
        directional_actual_errors.append(float(np.sqrt(np.mean((obj["actual"][dir_mask] - dir_pred) ** 2))))
        stage_depth_nulls = []
        stage_angle_nulls = []
        for _ in range(250):
            shuffled = RNG.permutation(obj["actual"])
            stage_depth_nulls.append(float(np.sqrt(np.mean((shuffled - cone) ** 2))))
            perm = RNG.permutation(N_ANGLE)
            sector = obj["geometry"]["sector"][obj["mask"]]
            shuffled_rtheta = obj["geometry"]["rtheta"][perm][sector]
            shuffled_r = np.divide(obj["geometry"]["rho"][obj["mask"]], shuffled_rtheta, out=np.full_like(obj["r"], np.nan), where=np.isfinite(shuffled_rtheta) & (shuffled_rtheta > 0))
            ok = np.isfinite(shuffled_r)
            stage_angle_nulls.append(float(np.sqrt(np.mean((obj["actual"][ok] - named_shape("linear cone", shuffled_r[ok], p_dev, b_dev)) ** 2))))
        shuffled_depth_errors.append(stage_depth_nulls)
        shuffled_angle_errors.append(stage_angle_nulls)

    actual_mean = float(np.mean(actual_cone_errors))
    depth_null_mean = np.mean(np.asarray(shuffled_depth_errors), axis=0)
    directional_mean = float(np.mean(directional_actual_errors))
    angle_null_mean = np.mean(np.asarray(shuffled_angle_errors), axis=0)
    controls = pd.DataFrame([
        {"control": "actual isotropic apex", "rmse": actual_mean, "kind": "observed registration"},
        {"control": "obstruction centre (0,0)", "rmse": float(np.mean(wrong_center_errors)), "kind": "wrong-centre control"},
        {"control": "reverse orientation", "rmse": float(np.mean(reverse_errors)), "kind": "orientation control"},
        {"control": "depth shuffled median", "rmse": float(np.median(depth_null_mean)), "kind": "chronology-destroying control"},
        {"control": "direction-normalized actual", "rmse": directional_mean, "kind": "secondary distortion view"},
        {"control": "direction labels shuffled median", "rmse": float(np.median(angle_null_mean)), "kind": "direction control"},
    ])
    control_summary = {
        "depth_shuffle_empirical_p": float((1 + np.sum(depth_null_mean <= actual_mean)) / (1 + len(depth_null_mean))),
        "angle_shuffle_empirical_p": float((1 + np.sum(angle_null_mean <= directional_mean)) / (1 + len(angle_null_mean))),
    }

    sensitivity_rows = []
    for threshold in [0.001, 0.002, 0.005]:
        for obj in stage_objects:
            geometry = register_geometry(obj["raster"], threshold)
            mask = obj["raster"]["valid"] & (geometry["r"] <= 1.5)
            actual = np.where(geometry["depth"] >= threshold, geometry["depth"] / geometry["dmax"], 0.0)[mask]
            rr = geometry["r"][mask]
            cone = named_shape("linear cone", rr, p_dev, b_dev)
            prof = radial_profile(rr, actual)
            pp, _ = fit_power(prof["r"].to_numpy(), prof["depth_mean"].to_numpy())
            met = model_metrics(actual, cone)
            sensitivity_rows.append({
                "threshold_mm": threshold * 1000,
                "stage": obj["stage"],
                "hours": obj["hours"],
                "split": obj["split"],
                "power_p": pp,
                "cone_rmse": met["rmse"],
                "cone_iou": met["volume_iou"],
                "rim_radius_m": geometry["R"],
            })

    volume_history = pd.read_csv(
        SOURCE / "extracted" / "v_ve_t_te_ds_dse" / "V_Ve_t_te_ds_dse.dat",
        sep=r"\s+",
    )
    volume_history.columns = ["hours", "time_fraction", "raw_header_ds_dse", "raw_header_v_ve"]
    # Physical cross-check shows the final raw column follows DEM depth, while
    # the preceding raw column follows eroded volume.  Preserve both labels and
    # the evidence-based interpretation rather than silently trusting the header.
    volume_history["interpreted_volume_fraction"] = volume_history["raw_header_ds_dse"]
    volume_history["interpreted_depth_fraction"] = volume_history["raw_header_v_ve"]
    # The public file contains decorative empty tab columns.  Numeric values
    # after time are ordered pile-cap, pile 1, ..., pile 4.
    depth_rows = []
    locations = ["pile cap", "pile 1", "pile 2", "pile 3", "pile 4"]
    depth_path = SOURCE / "extracted" / "scour_depths_t" / "scour_depths_t.dat"
    for line in depth_path.read_text(encoding="utf-8").splitlines()[1:]:
        values = []
        for token in line.split():
            try:
                values.append(float(token))
            except ValueError:
                continue
        if not values:
            continue
        for location, value in zip(locations, values[1:]):
            depth_rows.append({"hours": values[0], "location": location, "depth_cm": value})
    depth_long = pd.DataFrame(depth_rows)

    dem_depth_fraction = source_profile["dmax_m"] / float(source_profile.loc[source_profile["hours"].idxmax(), "dmax_m"])
    joined = source_profile[["stage", "hours", "dmax_m"]].merge(volume_history, on="hours", how="left")
    joined["dem_depth_fraction"] = joined["dmax_m"] / joined["dmax_m"].iloc[-1]
    source_depth_corr = float(joined[["dem_depth_fraction", "interpreted_depth_fraction"]].dropna().corr().iloc[0, 1])
    raw_header_depth_corr = float(joined[["dem_depth_fraction", "raw_header_ds_dse"]].dropna().corr().iloc[0, 1])

    for archive in ["dem_xyz.7z", "bed_profiles.7z", "scour_depths_t.7z", "v_ve_t_te_ds_dse.7z"]:
        path = SOURCE / archive
        print(f"hashing {archive}", flush=True)

    archive_manifest = [{
        "file": archive,
        "bytes": (SOURCE / archive).stat().st_size,
        "sha256": sha256(SOURCE / archive),
    } for archive in ["dem_xyz.7z", "bed_profiles.7z", "scour_depths_t.7z", "v_ve_t_te_ds_dse.7z"]]

    best_model = str(holdout_median["rmse"].idxmin())
    cone_rmse = float(holdout_median.loc["linear cone", "rmse"])
    best_rmse = float(holdout_median.loc[best_model, "rmse"])
    cone_iou = float(holdout_median.loc["linear cone", "volume_iou"])
    holdout_ps = source_profile[source_profile["split"].eq("holdout")]["stage_power_p"]
    result = {
        "test": "T467",
        "question": "Do a light cone and a local scour cavity occupy the same scale-free geometry?",
        "source_design": "15 matched independent experiments stopped at successive durations; not one repeatedly scanned bed",
        "development_experiments": int((source_profile["split"] == "development").sum()),
        "holdout_experiments": int((source_profile["split"] == "holdout").sum()),
        "development_power_p": p_dev,
        "development_stage_median_p_ci95": p_ci,
        "holdout_median_stage_p": float(holdout_ps.median()),
        "holdout_stage_p_range": [float(holdout_ps.min()), float(holdout_ps.max())],
        "development_gaussian_b": b_dev,
        "best_holdout_model": best_model,
        "holdout_winner_counts": winners["model"].value_counts().to_dict(),
        "holdout_cone_rmse": cone_rmse,
        "holdout_best_rmse": best_rmse,
        "cone_relative_rmse_gap": float(cone_rmse / best_rmse - 1),
        "holdout_cone_volume_iou": cone_iou,
        "source_depth_fraction_correlation": source_depth_corr,
        "raw_header_depth_fraction_correlation": raw_header_depth_corr,
        "controls": control_summary,
        "interpretation": {
            "descriptive_resemblance": bool(cone_iou >= 0.4),
            "cone_beats_named_alternatives": best_model == "linear cone",
            "power_exponent_includes_one": bool(p_ci[0] <= 1 <= p_ci[1]),
            "occupation_equivalence_supported": bool(best_model == "linear cone" and cone_iou >= 0.7 and p_ci[0] <= 1 <= p_ci[1]),
        },
    }

    source_profile.to_csv(RESULTS / "T467_SOURCE_PROFILE.csv", index=False)
    radial.to_csv(RESULTS / "T467_RADIAL_PROFILES.csv", index=False)
    pd.DataFrame(heatmap_rows).to_csv(RESULTS / "T467_RAW_HEATMAP.csv", index=False)
    pd.DataFrame(raw_profile_rows).to_csv(RESULTS / "T467_RAW_PROFILES.csv", index=False)
    pd.DataFrame(occupation_rows).to_csv(RESULTS / "T467_OCCUPATION_POINTS.csv", index=False)
    angles.to_csv(RESULTS / "T467_ANGLE_METRICS.csv", index=False)
    pd.DataFrame(component_rows).to_csv(RESULTS / "T467_COMPONENT_AUDIT.csv", index=False)
    model_frame.to_csv(RESULTS / "T467_MODEL_METRICS.csv", index=False)
    residual_frame.to_csv(RESULTS / "T467_RESIDUALS.csv", index=False)
    stage_metrics.to_csv(RESULTS / "T467_STAGE_METRICS.csv", index=False)
    controls.to_csv(RESULTS / "T467_CONTROLS.csv", index=False)
    pd.DataFrame(sensitivity_rows).to_csv(RESULTS / "T467_THRESHOLD_SENSITIVITY.csv", index=False)
    volume_history.to_csv(RESULTS / "T467_VOLUME_HISTORY.csv", index=False)
    depth_long.to_csv(RESULTS / "T467_DEPTH_HISTORY.csv", index=False)
    joined.to_csv(RESULTS / "T467_DEM_SOURCE_CROSSCHECK.csv", index=False)
    winners.to_csv(RESULTS / "T467_HOLDOUT_WINNERS.csv", index=False)
    (RESULTS / "T467_SOURCE_MANIFEST.json").write_text(json.dumps(archive_manifest, indent=2), encoding="utf-8")
    (RESULTS / "T467_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
