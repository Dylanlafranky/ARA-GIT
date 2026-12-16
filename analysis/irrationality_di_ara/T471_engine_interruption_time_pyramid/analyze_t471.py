from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

BOSCH = ROOT / "source" / "Bosch-Engine-Datasets" / "gengine1"
LIU = ROOT / "source" / "LiU_ICE_trainingdata"
EPA = (
    ROOT
    / "source"
    / "EPA_Honda_L15B7"
    / "SAE 2018-01-0319 Honda L15B7 Engine"
    / "Engine Data"
    / "Tier 2 Fuel - Test Data Package - 04-05-18"
    / "4- 2016 Honda 1.5L L15B7 Engine Tier 2 Fuel - Test Data.xlsx"
)

DT = 0.1
PRE = 50
POST = 100
MIN_ACTIVE = 10

DEV_IDS = {10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39}
HOLDOUT_IDS = {53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65}

COLS = [
    "speed",
    "load",
    "lambda",
    "ignition",
    "fuel_cutoff",
    "particle_number",
    "co",
    "co2",
    "hc",
    "nox",
    "o2",
    "temp_exhaust",
    "temp_catalyst",
]
CONTROL_COLS = COLS[:4]
OUTPUT_COLS = COLS[5:]
PRIMARY_OUTPUTS = ["co2", "o2", "temp_exhaust", "temp_catalyst"]


def write_csv(df: pd.DataFrame, name: str) -> None:
    df.to_csv(RESULTS / name, index=False)


def robust_scale(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    med = np.nanmedian(values, axis=0)
    mad = 1.4826 * np.nanmedian(np.abs(values - med), axis=0)
    q25 = np.nanquantile(values, 0.25, axis=0)
    q75 = np.nanquantile(values, 0.75, axis=0)
    fallback = (q75 - q25) / 1.349
    mad = np.where((~np.isfinite(mad)) | (mad < 1e-8), fallback, mad)
    mad = np.where((~np.isfinite(mad)) | (mad < 1e-8), 1.0, mad)
    return med, mad


def causal_control_features(df: pd.DataFrame) -> np.ndarray:
    x = df[CONTROL_COLS].to_numpy(float)
    x05 = x - np.vstack([np.repeat(x[[0]], 5, axis=0), x[:-5]])
    roll = pd.DataFrame(x).rolling(20, min_periods=1).mean().to_numpy()
    return np.hstack([x, x05, roll])


def polynomial2(x: np.ndarray) -> np.ndarray:
    parts = [x]
    for i in range(x.shape[1]):
        for j in range(i, x.shape[1]):
            parts.append((x[:, i] * x[:, j])[:, None])
    return np.hstack(parts)


def fit_ridge(x: np.ndarray, y: np.ndarray, alpha: float = 1.0, weights: np.ndarray | None = None):
    mu = np.nanmean(x, axis=0)
    sd = np.nanstd(x, axis=0)
    sd[(~np.isfinite(sd)) | (sd < 1e-8)] = 1.0
    z = (x - mu) / sd
    a = np.column_stack([np.ones(len(z)), z])
    if weights is None:
        aw, yw = a, y
    else:
        sw = np.sqrt(weights)[:, None]
        aw, yw = a * sw, y * sw[:, 0] if y.ndim == 1 else y * sw
    penalty = np.eye(a.shape[1]) * alpha
    penalty[0, 0] = 0.0
    beta = np.linalg.solve(aw.T @ aw + penalty, aw.T @ yw)
    return {"mu": mu, "sd": sd, "beta": beta}


def predict_ridge(model, x: np.ndarray) -> np.ndarray:
    z = (x - model["mu"]) / model["sd"]
    return np.column_stack([np.ones(len(z)), z]) @ model["beta"]


def binary_weights(y: np.ndarray) -> np.ndarray:
    n1 = max(int(np.sum(y == 1)), 1)
    n0 = max(int(np.sum(y == 0)), 1)
    return np.where(y == 1, len(y) / (2 * n1), len(y) / (2 * n0))


def average_precision(y: np.ndarray, score: np.ndarray) -> float:
    y = y.astype(int)
    if y.sum() == 0:
        return float("nan")
    order = np.argsort(-score, kind="mergesort")
    ys = y[order]
    precision = np.cumsum(ys) / np.arange(1, len(ys) + 1)
    return float(np.sum(precision * ys) / ys.sum())


def roc_auc(y: np.ndarray, score: np.ndarray) -> float:
    y = y.astype(int)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    ranks = pd.Series(score).rank(method="average").to_numpy()
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def balanced_accuracy(y: np.ndarray, score: np.ndarray, threshold: float = 0.5) -> float:
    pred = score >= threshold
    pos = y == 1
    neg = ~pos
    tpr = np.mean(pred[pos]) if pos.any() else np.nan
    tnr = np.mean(~pred[neg]) if neg.any() else np.nan
    return float(np.nanmean([tpr, tnr]))


def sustained_first(mask: np.ndarray, samples: int) -> int | None:
    if len(mask) < samples:
        return None
    run = np.convolve(mask.astype(int), np.ones(samples, dtype=int), mode="valid")
    idx = np.flatnonzero(run >= samples)
    return int(idx[0]) if len(idx) else None


def path_excess(coords: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if len(coords) == 0:
        return np.array([]), np.array([]), np.array([])
    step = np.linalg.norm(np.diff(coords, axis=0), axis=1)
    travelled = np.r_[0.0, np.cumsum(step)]
    displacement = np.linalg.norm(coords - coords[0], axis=1)
    return travelled, displacement, travelled - displacement


def signed_open_area(x: np.ndarray, y: np.ndarray) -> float:
    return float(0.5 * np.sum(x[:-1] * y[1:] - x[1:] * y[:-1]))


def contiguous_events(active: np.ndarray) -> list[tuple[int, int]]:
    edges = np.diff(np.r_[False, active, False].astype(int))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)
    return list(zip(starts.tolist(), ends.tolist()))


def load_bosch() -> dict[int, pd.DataFrame]:
    frames: dict[int, pd.DataFrame] = {}
    for path in sorted(BOSCH.glob("*.csv")):
        trajectory = int(path.stem.split("_")[1])
        df = pd.read_csv(path, header=None, names=COLS)
        df.insert(0, "time_s", np.arange(len(df)) * DT)
        df.insert(0, "split", "development" if trajectory in DEV_IDS else "holdout")
        df.insert(0, "trajectory", trajectory)
        df["cutoff_active"] = df["fuel_cutoff"].to_numpy() > 1.0
        frames[trajectory] = df
    return frames


def eligible_events(frames: dict[int, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    event_no = 0
    for trajectory, df in frames.items():
        active = df["cutoff_active"].to_numpy(bool)
        spans = contiguous_events(active)
        for k, (start, end) in enumerate(spans):
            prev_end = spans[k - 1][1] if k else -10**9
            next_start = spans[k + 1][0] if k + 1 < len(spans) else 10**9
            ok = (
                end - start >= MIN_ACTIVE
                and start >= PRE
                and end + POST <= len(df)
                and start - prev_end >= PRE
                and next_start - end >= POST
            )
            if not ok:
                continue
            event_no += 1
            rows.append(
                {
                    "event_id": f"E{event_no:03d}",
                    "trajectory": trajectory,
                    "split": df["split"].iloc[0],
                    "onset_index": start,
                    "release_index": end,
                    "onset_s": start * DT,
                    "release_s": end * DT,
                    "duration_s": (end - start) * DT,
                }
            )
    return pd.DataFrame(rows)


def add_reference_and_ara(frames: dict[int, pd.DataFrame], events: pd.DataFrame):
    dev_normal = []
    dev_outputs = []
    for trajectory in sorted(DEV_IDS):
        df = frames[trajectory]
        mask = ~df["cutoff_active"].to_numpy(bool)
        dev_normal.append(polynomial2(causal_control_features(df))[mask])
        dev_outputs.append(df[OUTPUT_COLS].to_numpy(float)[mask])
    x_train = np.vstack(dev_normal).astype(np.float64)
    y_train = np.vstack(dev_outputs).astype(np.float64)
    reference = fit_ridge(x_train, y_train, alpha=1.0)

    dev_resid = []
    for trajectory, df in frames.items():
        phi = polynomial2(causal_control_features(df))
        pred = predict_ridge(reference, phi)
        resid = df[OUTPUT_COLS].to_numpy(float) - pred
        for j, col in enumerate(OUTPUT_COLS):
            df[f"resid_{col}"] = resid[:, j]
        if trajectory in DEV_IDS:
            dev_resid.append(resid[~df["cutoff_active"].to_numpy(bool)])
    resid_med, resid_scale = robust_scale(np.vstack(dev_resid))

    for df in frames.values():
        for j, col in enumerate(OUTPUT_COLS):
            df[f"z_{col}"] = (df[f"resid_{col}"] - resid_med[j]) / resid_scale[j]
        df["d_fast"] = np.sqrt((df["z_co2"] ** 2 + df["z_o2"] ** 2) / 2)
        df["d_slow"] = np.sqrt((df["z_temp_exhaust"] ** 2 + df["z_temp_catalyst"] ** 2) / 2)

    dev_cut_fast = []
    dev_cut_slow = []
    for trajectory in DEV_IDS:
        df = frames[trajectory]
        mask = df["cutoff_active"].to_numpy(bool)
        dev_cut_fast.extend(df.loc[mask, "d_fast"].tolist())
        dev_cut_slow.extend(df.loc[mask, "d_slow"].tolist())
    scale_fast = float(np.nanquantile(dev_cut_fast, 0.95))
    scale_slow = float(np.nanquantile(dev_cut_slow, 0.95))
    scale_fast = max(scale_fast, 1e-6)
    scale_slow = max(scale_slow, 1e-6)

    dev_fuel = np.concatenate([frames[t]["fuel_cutoff"].to_numpy() for t in DEV_IDS])
    baseline = float(np.nanmedian(dev_fuel[dev_fuel <= 1.0]))
    full_cut = float(np.nanquantile(dev_fuel[dev_fuel > 1.0], 0.95))

    for df in frames.values():
        df["f_a"] = 2 * (1 - np.clip((df["fuel_cutoff"] - baseline) / (full_cut - baseline), 0, 1))
        df["c_fast"] = 2 * (1 - np.clip(df["d_fast"] / scale_fast, 0, 1))
        df["c_slow"] = 2 * (1 - np.clip(df["d_slow"] / scale_slow, 0, 1))
        df["c_a"] = np.sqrt(np.clip(df["c_fast"] * df["c_slow"], 0, None))
        df["t_b"] = 2 - df["c_a"]

    return {
        "reference_feature_count": int(x_train.shape[1]),
        "reference_rows": int(x_train.shape[0]),
        "residual_medians": dict(zip(OUTPUT_COLS, resid_med.tolist())),
        "residual_scales": dict(zip(OUTPUT_COLS, resid_scale.tolist())),
        "scale_fast": scale_fast,
        "scale_slow": scale_slow,
        "fuel_baseline": baseline,
        "fuel_full_cut": full_cut,
    }


def event_metrics(frames: dict[int, pd.DataFrame], events: pd.DataFrame):
    event_rows = []
    latency_rows = []
    path_cache: dict[str, pd.DataFrame] = {}
    for ev in events.itertuples(index=False):
        df = frames[ev.trajectory]
        s, e = ev.onset_index, ev.release_index
        window = df.iloc[s - PRE : e + POST].copy()
        coords = window[["f_a", "c_fast", "c_slow"]].to_numpy(float)
        travelled, displacement, rab = path_excess(coords)
        window["r_ab_hist"] = rab
        window["event_id"] = ev.event_id
        window["relative_onset_s"] = (window.index.to_numpy() - s) * DT
        window["relative_release_s"] = (window.index.to_numpy() - e) * DT
        path_cache[ev.event_id] = window

        pre_ca = float(df.iloc[s - PRE : s]["c_a"].median())
        cut_min = float(df.iloc[s:e]["c_a"].min())
        release_ca = float(df.iloc[max(s, e - 5) : e + 1]["c_a"].median())
        recovery_max = float(df.iloc[e : e + POST]["c_a"].max())
        final_ca = float(df.iloc[e + POST - 10 : e + POST]["c_a"].median())
        persistent = max(pre_ca - final_ca, 0.0)
        orientation = signed_open_area(window["c_fast"].to_numpy(), window["c_slow"].to_numpy())
        reverse_orientation = signed_open_area(
            window["c_fast"].to_numpy()[::-1], window["c_slow"].to_numpy()[::-1]
        )
        rev_rab = path_excess(coords[::-1])[2][-1]
        event_rows.append(
            {
                **ev._asdict(),
                "pre_c_a": pre_ca,
                "cutoff_min_c_a": cut_min,
                "release_c_a": release_ca,
                "recovery_max_c_a": recovery_max,
                "final_c_a": final_ca,
                "interruption_loss": max(pre_ca - cut_min, 0.0),
                "restoration_support": max(recovery_max - release_ca, 0.0),
                "persistent_residual": persistent,
                "closed_within_10pct": abs(final_ca - pre_ca) <= 0.1 * max(abs(pre_ca), 0.1),
                "final_r_ab": float(rab[-1]),
                "final_path_length": float(travelled[-1]),
                "final_displacement": float(displacement[-1]),
                "orientation_area": orientation,
                "reverse_orientation_area": reverse_orientation,
                "reverse_final_r_ab": float(rev_rab),
            }
        )

        for col in OUTPUT_COLS:
            onset_slice = np.abs(df.iloc[s:e][f"z_{col}"].to_numpy()) >= 3
            onset_idx = sustained_first(onset_slice, 3)
            deviant_before_release = bool(onset_idx is not None)
            recovery_slice = np.abs(df.iloc[e : e + POST][f"z_{col}"].to_numpy()) < 1
            rec_idx = sustained_first(recovery_slice, 5) if deviant_before_release else None
            latency_rows.append(
                {
                    "event_id": ev.event_id,
                    "trajectory": ev.trajectory,
                    "split": ev.split,
                    "channel": col,
                    "onset_latency_s": np.nan if onset_idx is None else onset_idx * DT,
                    "release_recovery_latency_s": np.nan if rec_idx is None else rec_idx * DT,
                    "responded_during_cutoff": deviant_before_release,
                }
            )
    return pd.DataFrame(event_rows), pd.DataFrame(latency_rows), path_cache


def quantile_envelope(path_cache: dict[str, pd.DataFrame], events: pd.DataFrame, anchor: str) -> pd.DataFrame:
    if anchor == "onset":
        grid = np.round(np.arange(-5.0, 5.0001, 0.2), 6)
        rel = "relative_onset_s"
    else:
        grid = np.round(np.arange(-5.0, 10.0001, 0.2), 6)
        rel = "relative_release_s"
    channels = [
        "fuel_cutoff",
        "speed",
        "load",
        "lambda",
        "ignition",
        *OUTPUT_COLS,
        *[f"z_{c}" for c in OUTPUT_COLS],
        "f_a",
        "c_fast",
        "c_slow",
        "c_a",
        "t_b",
    ]
    rows = []
    for population in ["development", "holdout", "all"]:
        selected = events if population == "all" else events[events["split"] == population]
        for channel in channels:
            stack = []
            for event_id in selected["event_id"]:
                w = path_cache[event_id]
                x = w[rel].to_numpy(float)
                y = w[channel].to_numpy(float)
                valid = (grid >= x.min()) & (grid <= x.max())
                arr = np.full(len(grid), np.nan)
                arr[valid] = np.interp(grid[valid], x, y)
                stack.append(arr)
            if not stack:
                continue
            mat = np.vstack(stack)
            for i, t in enumerate(grid):
                vals = mat[:, i]
                vals = vals[np.isfinite(vals)]
                if not len(vals):
                    continue
                rows.append(
                    {
                        "population": population,
                        "anchor": anchor,
                        "relative_s": t,
                        "channel": channel,
                        "median": float(np.median(vals)),
                        "q25": float(np.quantile(vals, 0.25)),
                        "q75": float(np.quantile(vals, 0.75)),
                        "n_events": int(len(vals)),
                    }
                )
    return pd.DataFrame(rows)


def phase_envelope(path_cache: dict[str, pd.DataFrame], events: pd.DataFrame, rab_scale: float) -> pd.DataFrame:
    phase_grid = np.round(np.linspace(-1, 2, 121), 6)
    channels = ["f_a", "c_fast", "c_slow", "c_a", "t_b", "r_ab_display"]
    rows = []
    event_curves = {c: [] for c in channels}
    for ev in events.itertuples(index=False):
        w = path_cache[ev.event_id].copy()
        s, e = ev.onset_index, ev.release_index
        idx = w.index.to_numpy()
        phase = np.empty(len(w), dtype=float)
        pre = idx < s
        cut = (idx >= s) & (idx < e)
        post = idx >= e
        phase[pre] = (idx[pre] - s) / PRE
        phase[cut] = (idx[cut] - s) / max(e - s, 1)
        phase[post] = 1 + (idx[post] - e) / POST
        w["phase"] = phase
        w["r_ab_display"] = np.clip(2 * w["r_ab_hist"] / rab_scale, 0, 2)
        for channel in channels:
            event_curves[channel].append(np.interp(phase_grid, phase, w[channel].to_numpy(float)))
    for channel in channels:
        mat = np.vstack(event_curves[channel])
        for i, p in enumerate(phase_grid):
            rows.append(
                {
                    "phase": p,
                    "channel": channel,
                    "median": float(np.nanmedian(mat[:, i])),
                    "q25": float(np.nanquantile(mat[:, i], 0.25)),
                    "q75": float(np.nanquantile(mat[:, i], 0.75)),
                    "n_events": int(np.sum(np.isfinite(mat[:, i]))),
                }
            )
    return pd.DataFrame(rows)


def selected_raw_examples(path_cache: dict[str, pd.DataFrame], event_metrics_df: pd.DataFrame) -> pd.DataFrame:
    selected = []
    for split in ["development", "holdout"]:
        part = event_metrics_df[event_metrics_df["split"] == split].sort_values("duration_s")
        selected.append(part.iloc[-1])
        med = part["duration_s"].median()
        second = part.iloc[(part["duration_s"] - med).abs().argsort().iloc[0]]
        if second["event_id"] != selected[-1]["event_id"]:
            selected.append(second)
    rows = []
    keep = ["fuel_cutoff", *CONTROL_COLS, *OUTPUT_COLS, "c_fast", "c_slow", "c_a", "t_b", "r_ab_hist"]
    for ev in selected:
        w = path_cache[ev["event_id"]].iloc[::2]
        for row in w["relative_onset_s relative_release_s".split() + keep].itertuples(index=False, name=None):
            relative_onset_s, relative_release_s, *values = row
            for channel in keep:
                rows.append(
                    {
                        "event_id": ev["event_id"],
                        "trajectory": int(ev["trajectory"]),
                        "split": ev["split"],
                        "duration_s": float(ev["duration_s"]),
                        "relative_onset_s": float(relative_onset_s),
                        "relative_release_s": float(relative_release_s),
                        "channel": channel,
                        "value": float(values[keep.index(channel)]),
                    }
                )
    return pd.DataFrame(rows)


def model_features(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    controls = causal_control_features(df)
    y = df[OUTPUT_COLS].to_numpy(float)
    children = [y]
    for lag in [5, 10, 20]:
        prev = np.vstack([np.repeat(y[[0]], lag, axis=0), y[:-lag]])
        children.append(y - prev)
    child = np.hstack(children)
    return controls, child, np.hstack([controls, child])


def evaluate_models(frames: dict[int, pd.DataFrame], events: pd.DataFrame):
    model_names = ["controls_only", "children_only", "combined"]
    feature_sets = {name: {"train": [], "test": [], "test_by_file": {}} for name in model_names}
    y_train_parts = []
    y_test_parts = []
    y_test_by_file = {}
    forecast_y_train = []
    forecast_y_test = []
    forecast_masks = {}

    for trajectory, df in frames.items():
        controls, children, combined = model_features(df)
        features = dict(zip(model_names, [controls, children, combined]))
        y = df["cutoff_active"].to_numpy(int)
        onset = np.zeros(len(df), dtype=int)
        for start, _ in contiguous_events(y.astype(bool)):
            onset[start] = 1
        future = np.zeros(len(df), dtype=int)
        for k in range(1, 11):
            future[:-k] = np.maximum(future[:-k], onset[k:])
        mask_forecast = (y == 0)
        mask_forecast[-10:] = False
        forecast_masks[trajectory] = mask_forecast
        if trajectory in DEV_IDS:
            y_train_parts.append(y)
            forecast_y_train.append(future[mask_forecast])
            for name in model_names:
                feature_sets[name]["train"].append(features[name])
        else:
            y_test_parts.append(y)
            y_test_by_file[trajectory] = y
            forecast_y_test.append(future[mask_forecast])
            for name in model_names:
                feature_sets[name]["test"].append(features[name])
                feature_sets[name]["test_by_file"][trajectory] = features[name]

    ytr = np.concatenate(y_train_parts)
    yte = np.concatenate(y_test_parts)
    model_rows = []
    reconstruction_scores_by_file = {}
    reconstruction_models = {}
    for name in model_names:
        xtr = np.vstack(feature_sets[name]["train"])
        xte = np.vstack(feature_sets[name]["test"])
        model = fit_ridge(xtr, ytr.astype(float), alpha=1.0, weights=binary_weights(ytr))
        reconstruction_models[name] = model
        tr_score = predict_ridge(model, xtr)
        te_score = predict_ridge(model, xte)
        model_rows.append(
            {
                "task": "current_cutoff_reconstruction",
                "model": name,
                "population": "development",
                "prevalence": float(ytr.mean()),
                "average_precision": average_precision(ytr, tr_score),
                "roc_auc": roc_auc(ytr, tr_score),
                "balanced_accuracy": balanced_accuracy(ytr, tr_score),
                "rows": len(ytr),
            }
        )
        model_rows.append(
            {
                "task": "current_cutoff_reconstruction",
                "model": name,
                "population": "holdout",
                "prevalence": float(yte.mean()),
                "average_precision": average_precision(yte, te_score),
                "roc_auc": roc_auc(yte, te_score),
                "balanced_accuracy": balanced_accuracy(yte, te_score),
                "rows": len(yte),
            }
        )
        for trajectory in sorted(HOLDOUT_IDS):
            reconstruction_scores_by_file.setdefault(trajectory, {})[name] = predict_ridge(
                model, feature_sets[name]["test_by_file"][trajectory]
            )

    fytr = np.concatenate(forecast_y_train)
    fyte = np.concatenate(forecast_y_test)
    for name in model_names:
        xtr_full = np.vstack(feature_sets[name]["train"])
        xte_full = np.vstack(feature_sets[name]["test"])
        train_masks = np.concatenate([forecast_masks[t] for t in sorted(DEV_IDS)])
        test_masks = np.concatenate([forecast_masks[t] for t in sorted(HOLDOUT_IDS)])
        xtr = xtr_full[train_masks]
        xte = xte_full[test_masks]
        model = fit_ridge(xtr, fytr.astype(float), alpha=1.0, weights=binary_weights(fytr))
        tr_score = predict_ridge(model, xtr)
        te_score = predict_ridge(model, xte)
        for population, y, score in [("development", fytr, tr_score), ("holdout", fyte, te_score)]:
            model_rows.append(
                {
                    "task": "onset_within_next_1s",
                    "model": name,
                    "population": population,
                    "prevalence": float(y.mean()),
                    "average_precision": average_precision(y, score),
                    "roc_auc": roc_auc(y, score),
                    "balanced_accuracy": balanced_accuracy(y, score),
                    "rows": len(y),
                }
            )

    delay_rows = []
    for ev in events[events["split"] == "holdout"].itertuples(index=False):
        score = reconstruction_scores_by_file[ev.trajectory]["combined"]
        onset = sustained_first(score[ev.onset_index : ev.release_index + POST] >= 0.5, 3)
        release = sustained_first(score[ev.release_index : ev.release_index + POST] < 0.5, 3)
        delay_rows.append(
            {
                "event_id": ev.event_id,
                "trajectory": ev.trajectory,
                "onset_detection_delay_s": np.nan if onset is None else onset * DT,
                "release_detection_delay_s": np.nan if release is None else release * DT,
            }
        )

    rng = np.random.default_rng(471)
    shift_rows = []
    for rep in range(200):
        ys = []
        scores = []
        for trajectory in sorted(HOLDOUT_IDS):
            y = y_test_by_file[trajectory]
            score = reconstruction_scores_by_file[trajectory]["combined"]
            offset = int(rng.integers(300, max(301, len(y) - 300)))
            ys.append(np.roll(y, offset))
            scores.append(score)
        yy = np.concatenate(ys)
        ss = np.concatenate(scores)
        shift_rows.append({"replicate": rep + 1, "average_precision": average_precision(yy, ss)})
    observed_ap = next(
        r["average_precision"]
        for r in model_rows
        if r["task"] == "current_cutoff_reconstruction"
        and r["model"] == "combined"
        and r["population"] == "holdout"
    )
    shift_rows.append({"replicate": 0, "average_precision": observed_ap})
    return pd.DataFrame(model_rows), pd.DataFrame(delay_rows), pd.DataFrame(shift_rows)


def matched_pseudo_envelope(frames: dict[int, pd.DataFrame], events: pd.DataFrame) -> pd.DataFrame:
    rows = []
    channels = ["co2", "o2", "temp_exhaust", "temp_catalyst", "c_a"]
    grid = np.arange(-50, 51, 2)
    for ev in events.itertuples(index=False):
        df = frames[ev.trajectory]
        controls = df[CONTROL_COLS].to_numpy(float)
        target = np.r_[controls[ev.onset_index], controls[min(ev.onset_index + 10, len(df) - 1)] - controls[ev.onset_index], controls[min(ev.onset_index + 20, len(df) - 1)] - controls[ev.onset_index]]
        candidates = []
        for idx in range(PRE, len(df) - 50, 10):
            if abs(idx - ev.onset_index) < 300:
                continue
            if df.iloc[idx - PRE : idx + 51]["cutoff_active"].any():
                continue
            sig = np.r_[controls[idx], controls[idx + 10] - controls[idx], controls[idx + 20] - controls[idx]]
            candidates.append((float(np.sum((sig - target) ** 2)), idx))
        if not candidates:
            continue
        pseudo = min(candidates)[1]
        for label, anchor in [("true_cutoff", ev.onset_index), ("matched_noncutoff", pseudo)]:
            for offset in grid:
                row = df.iloc[anchor + offset]
                for channel in channels:
                    rows.append(
                        {
                            "event_id": ev.event_id,
                            "split": ev.split,
                            "kind": label,
                            "relative_s": offset * DT,
                            "channel": channel,
                            "value": float(row[channel]),
                        }
                    )
    raw = pd.DataFrame(rows)
    if raw.empty:
        return raw
    return (
        raw.groupby(["split", "kind", "relative_s", "channel"])["value"]
        .agg(median="median", q25=lambda x: x.quantile(0.25), q75=lambda x: x.quantile(0.75), n_events="count")
        .reset_index()
    )


def liu_transfer() -> tuple[pd.DataFrame, pd.DataFrame]:
    names = ["wltp_NF.csv", "wltp_NF_2.csv", "wltp_f_iml_4mm.csv", "wltp_f_iml_6mm.csv"]
    data = {name: pd.read_csv(LIU / name) for name in names}
    channels = [
        "Intercooler_pressure",
        "intake_manifold_pressure",
        "air_mass_flow",
        "engine_speed",
        "throttle_position",
        "wastegate_position",
        "injected_fuel_mass",
    ]
    rows = []
    summary = []
    for fault_name, label in [("wltp_f_iml_4mm.csv", "4 mm leak"), ("wltp_f_iml_6mm.csv", "6 mm leak")]:
        fault = data[fault_name]
        t = fault["time"].to_numpy(float)
        nominal = {}
        for channel in channels:
            refs = []
            for nf in [data["wltp_NF.csv"], data["wltp_NF_2.csv"]]:
                refs.append(np.interp(t, nf["time"].to_numpy(float), nf[channel].to_numpy(float)))
            nominal[channel] = np.mean(refs, axis=0)
        view = (t >= 60) & (t <= 180)
        for channel in channels:
            vals = fault[channel].to_numpy(float)
            delta = vals - nominal[channel]
            scale = 0.001 if "pressure" in channel.lower() else (1000 if channel == "air_mass_flow" else 1.0)
            unit = "kPa" if "pressure" in channel.lower() else ("g/s" if channel == "air_mass_flow" else "published units")
            for i in np.flatnonzero(view)[::4]:
                rows.append(
                    {
                        "fault": label,
                        "time_s": float(t[i]),
                        "relative_to_onset_s": float(t[i] - 120.0),
                        "channel": channel,
                        "observed": float(vals[i] * scale),
                        "nominal": float(nominal[channel][i] * scale),
                        "delta": float(delta[i] * scale),
                        "unit": unit,
                    }
                )
            pre = (t >= 100) & (t < 120)
            post = (t >= 125) & (t < 145)
            summary.append(
                {
                    "fault": label,
                    "channel": channel,
                    "pre_delta": float(np.nanmedian(delta[pre]) * scale),
                    "post_delta": float(np.nanmedian(delta[post]) * scale),
                    "change": float((np.nanmedian(delta[post]) - np.nanmedian(delta[pre])) * scale),
                    "unit": unit,
                }
            )
    return pd.DataFrame(rows), pd.DataFrame(summary)


def epa_crosswalk() -> pd.DataFrame:
    df = pd.read_excel(EPA, sheet_name="Steady State", header=3)
    df = df.iloc[1:].copy()
    keep = [
        "Speed",
        "Torque",
        "Fuel Meter Flow",
        "Injector Fuel Flow",
        "Fuel Rail Press",
        "Spark Timing",
        "Coolant Temp",
        "Oil Sump Temp",
        "Intake Manifold Press",
        "Turbine Inlet Temp",
        "Catalyst Inlet Temp",
        "Exhaust Lambda",
    ]
    for col in keep:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df[keep].dropna(subset=["Speed", "Torque"]).reset_index(drop=True)


def latency_summary(latencies: pd.DataFrame) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(1471)
    for (split, channel), g in latencies.groupby(["split", "channel"]):
        for metric in ["onset_latency_s", "release_recovery_latency_s"]:
            vals = g.dropna(subset=[metric])[["trajectory", metric]]
            if vals.empty:
                rows.append({"split": split, "channel": channel, "metric": metric, "median_s": np.nan, "lo_s": np.nan, "hi_s": np.nan, "n_events": 0, "n_trajectories": 0})
                continue
            trajectories = vals["trajectory"].unique()
            boots = []
            for _ in range(1000):
                sample_ids = rng.choice(trajectories, size=len(trajectories), replace=True)
                sample = pd.concat([vals[vals["trajectory"] == t] for t in sample_ids], ignore_index=True)
                boots.append(float(sample[metric].median()))
            rows.append(
                {
                    "split": split,
                    "channel": channel,
                    "metric": metric,
                    "median_s": float(vals[metric].median()),
                    "lo_s": float(np.quantile(boots, 0.025)),
                    "hi_s": float(np.quantile(boots, 0.975)),
                    "n_events": int(len(vals)),
                    "n_trajectories": int(len(trajectories)),
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    frames = load_bosch()
    events = eligible_events(frames)
    reference_meta = add_reference_and_ara(frames, events)
    event_df, latencies, path_cache = event_metrics(frames, events)

    dev_final_rab = event_df.loc[event_df["split"] == "development", "final_r_ab"]
    rab_scale = max(float(dev_final_rab.quantile(0.95)), 1e-6)

    onset_env = quantile_envelope(path_cache, events, "onset")
    release_env = quantile_envelope(path_cache, events, "release")
    phase_env = phase_envelope(path_cache, events, rab_scale)
    examples = selected_raw_examples(path_cache, event_df)
    latency_sum = latency_summary(latencies)
    model_metrics, detection_delays, shift_null = evaluate_models(frames, events)
    matched = matched_pseudo_envelope(frames, events)
    liu_window, liu_summary = liu_transfer()
    epa = epa_crosswalk()

    profile_rows = []
    for trajectory, df in frames.items():
        profile_rows.append(
            {
                "source": "Bosch gengine1",
                "item": f"trajectory {trajectory}",
                "split": df["split"].iloc[0],
                "rows": len(df),
                "duration_s": len(df) * DT,
                "eligible_events": int((events["trajectory"] == trajectory).sum()),
                "columns": len(df.columns),
            }
        )
    for path in sorted(LIU.glob("*.csv")):
        if path.name.startswith("._"):
            continue
        n = sum(1 for _ in open(path, "r", encoding="utf-8", errors="ignore")) - 1
        profile_rows.append({"source": "LiU-ICE", "item": path.name, "split": "transfer", "rows": n, "duration_s": np.nan, "eligible_events": np.nan, "columns": 11})
    profile_rows.append({"source": "EPA Honda L15B7", "item": "Tier 2 steady-state workbook", "split": "crosswalk", "rows": len(epa), "duration_s": np.nan, "eligible_events": np.nan, "columns": len(epa.columns)})
    profile = pd.DataFrame(profile_rows)

    write_csv(profile, "T471_SOURCE_PROFILE.csv")
    write_csv(events, "T471_EVENTS.csv")
    write_csv(event_df, "T471_EVENT_METRICS.csv")
    write_csv(latencies, "T471_LATENCIES.csv")
    write_csv(latency_sum, "T471_LATENCY_SUMMARY.csv")
    write_csv(onset_env, "T471_ONSET_ENVELOPE.csv")
    write_csv(release_env, "T471_RELEASE_ENVELOPE.csv")
    write_csv(phase_env, "T471_PHASE_ENVELOPE.csv")
    write_csv(examples, "T471_RAW_EXAMPLES.csv")
    write_csv(model_metrics, "T471_MODEL_METRICS.csv")
    write_csv(detection_delays, "T471_DETECTION_DELAYS.csv")
    write_csv(shift_null, "T471_SHIFT_NULL.csv")
    write_csv(matched, "T471_MATCHED_PSEUDO_ENVELOPE.csv")
    write_csv(liu_window, "T471_LIU_WINDOW.csv")
    write_csv(liu_summary, "T471_LIU_SUMMARY.csv")
    write_csv(epa, "T471_EPA_CROSSWALK.csv")

    hold_recon = model_metrics[
        (model_metrics["task"] == "current_cutoff_reconstruction")
        & (model_metrics["population"] == "holdout")
    ].set_index("model")
    hold_fore = model_metrics[
        (model_metrics["task"] == "onset_within_next_1s")
        & (model_metrics["population"] == "holdout")
    ].set_index("model")
    shifted = shift_null[shift_null["replicate"] != 0]["average_precision"]
    observed_ap = float(shift_null.loc[shift_null["replicate"] == 0, "average_precision"].iloc[0])

    result = {
        "source": {
            "bosch_trajectories": len(frames),
            "development_trajectories": len(DEV_IDS),
            "holdout_trajectories": len(HOLDOUT_IDS),
            "eligible_events": len(events),
            "development_events": int((events["split"] == "development").sum()),
            "holdout_events": int((events["split"] == "holdout").sum()),
        },
        "reference": reference_meta,
        "geometry": {
            "median_interruption_loss_dev": float(event_df.loc[event_df["split"] == "development", "interruption_loss"].median()),
            "median_interruption_loss_holdout": float(event_df.loc[event_df["split"] == "holdout", "interruption_loss"].median()),
            "median_restoration_support_holdout": float(event_df.loc[event_df["split"] == "holdout", "restoration_support"].median()),
            "holdout_closure_rate": float(event_df.loc[event_df["split"] == "holdout", "closed_within_10pct"].mean()),
            "median_final_r_ab_holdout": float(event_df.loc[event_df["split"] == "holdout", "final_r_ab"].median()),
            "reverse_r_ab_max_abs_error": float(np.max(np.abs(event_df["final_r_ab"] - event_df["reverse_final_r_ab"]))),
            "orientation_reverse_max_abs_error": float(np.max(np.abs(event_df["orientation_area"] + event_df["reverse_orientation_area"]))),
        },
        "reconstruction": {
            model: {k: float(hold_recon.loc[model, k]) for k in ["prevalence", "average_precision", "roc_auc", "balanced_accuracy"]}
            for model in hold_recon.index
        },
        "forecast": {
            model: {k: float(hold_fore.loc[model, k]) for k in ["prevalence", "average_precision", "roc_auc", "balanced_accuracy"]}
            for model in hold_fore.index
        },
        "shift_null": {
            "observed_ap": observed_ap,
            "median_shifted_ap": float(shifted.median()),
            "empirical_p_upper": float((1 + np.sum(shifted >= observed_ap)) / (1 + len(shifted))),
        },
        "rab_display_scale": rab_scale,
    }
    (RESULTS / "T471_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
