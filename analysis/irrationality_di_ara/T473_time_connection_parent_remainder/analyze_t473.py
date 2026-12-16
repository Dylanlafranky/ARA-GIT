from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
T472_ROOT = ROOT.parent / "T472_directional_rab_parent_ridge_health"

spec = importlib.util.spec_from_file_location("t472_analysis", T472_ROOT / "analyze_t472.py")
t472 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(t472)
t471 = t472.t471

DT = 0.1
RNG_SEED = 473
MODEL_NAMES = [
    "persistence",
    "clock_parent",
    "connection",
    "time_history",
    "joint_no_remainder",
    "joint_remainder",
]

BASE_COLS = [
    "fuel_cutoff",
    "speed",
    "load",
    "lambda",
    "ignition",
    "cutoff_active_num",
    "time_in_stage_s",
    "parent_displacement",
    "parent_diff_5",
    "parent_diff_10",
    "parent_diff_20",
    "r_p_expected",
]
CONNECTION_COLS = BASE_COLS + [
    "a_connection",
    "a_window",
    "p_ab",
    "q_c",
    "child_ridge_gap",
    "a_rate",
    "p_ab_rate",
]
TIME_COLS = BASE_COLS + [
    "b_movement",
    "b_window",
    "r_a_to_b",
    "r_b_to_a",
    "g_ab",
    "beta_ab_scale",
    "unmatched_hist",
    "b_rate",
]
JOINT_NO_REMAINDER_COLS = list(dict.fromkeys(CONNECTION_COLS + TIME_COLS + [
    "q_beta",
    "gap_beta",
]))
FULL_COLS = JOINT_NO_REMAINDER_COLS + [
    "te_remainder",
    "zero_input_remainder",
    "inertia_remainder",
    "remainder_gross",
    "zero_beta",
    "inertia_beta",
]
FEATURE_MAP = {
    "clock_parent": BASE_COLS,
    "connection": CONNECTION_COLS,
    "time_history": TIME_COLS,
    "joint_no_remainder": JOINT_NO_REMAINDER_COLS,
    "joint_remainder": FULL_COLS,
}


def write_csv(frame: pd.DataFrame, name: str) -> None:
    frame.to_csv(RESULTS / name, index=False)


def smooth_gap(w: pd.DataFrame, samples: int) -> np.ndarray:
    gap = w["a_connection"].astype(float) - w["b_movement"].astype(float)
    return gap.rolling(samples, min_periods=1).mean().to_numpy(float)


def event_full_wavelength(gap: np.ndarray, smooth_samples: int) -> tuple[float, int]:
    signs = np.sign(gap)
    if len(signs) == 0:
        return np.nan, 0
    for i in range(1, len(signs)):
        if signs[i] == 0:
            signs[i] = signs[i - 1]
    crossings: list[tuple[int, int]] = []
    last = -10**9
    for i in range(1, len(signs)):
        if signs[i - 1] * signs[i] < 0 and i - last >= smooth_samples:
            direction = 1 if gap[i] > gap[i - 1] else -1
            crossings.append((i, direction))
            last = i
    periods = []
    for direction in (-1, 1):
        idx = [i for i, d in crossings if d == direction]
        periods.extend(np.diff(idx).astype(float).tolist())
    periods = [p * DT for p in periods if p > 0]
    return (float(np.median(periods)) if periods else np.nan), len(periods)


def estimate_wavelengths(paths: dict[str, pd.DataFrame], events: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    split = events.set_index("event_id")["split"].to_dict()
    rows = []
    for smooth_samples in [3, 5, 9]:
        for event_id, w in paths.items():
            if split[event_id] != "development":
                continue
            period, complete_cycles = event_full_wavelength(smooth_gap(w, smooth_samples), smooth_samples)
            rows.append({
                "event_id": event_id,
                "trajectory": int(w.trajectory.iloc[0]),
                "smoothing_s": smooth_samples * DT,
                "event_wavelength_s": period,
                "complete_cycle_intervals": complete_cycles,
            })
    detail = pd.DataFrame(rows)
    summary = (
        detail.dropna(subset=["event_wavelength_s"])
        .groupby("smoothing_s", as_index=False)
        .agg(
            child_wavelength_s=("event_wavelength_s", "median"),
            q25_s=("event_wavelength_s", lambda s: s.quantile(0.25)),
            q75_s=("event_wavelength_s", lambda s: s.quantile(0.75)),
            events=("event_id", "nunique"),
            trajectories=("trajectory", "nunique"),
            complete_cycle_intervals=("complete_cycle_intervals", "sum"),
        )
    )
    primary = summary[np.isclose(summary.smoothing_s, 0.5)]
    if primary.empty:
        raise RuntimeError("No development-only child wavelength was recoverable under the frozen rule")
    child_s = float(primary.child_wavelength_s.iloc[0])
    child_samples = max(int(round(child_s / DT)), 1)
    child_s = child_samples * DT
    return pd.concat([detail, summary.assign(event_id="summary", trajectory=-1)], ignore_index=True, sort=False), {
        "child_wavelength_samples": child_samples,
        "child_wavelength_s": child_s,
        "smoothing_samples": 5,
        "smoothing_s": 0.5,
        "candidate_windows": {
            "2x": {"multiplier": 2, "samples": 2 * child_samples, "seconds": 2 * child_s},
            "4x": {"multiplier": 4, "samples": 4 * child_samples, "seconds": 4 * child_s},
        },
    }


def add_expected_parent_ridge(frames: dict[int, pd.DataFrame]) -> dict:
    x_parts = []
    y_parts = []
    for trajectory in sorted(t471.DEV_IDS):
        df = frames[trajectory]
        mask = ~df["cutoff_active"].to_numpy(bool)
        x_parts.append(t471.causal_control_features(df)[mask])
        y_parts.append(df.loc[mask, "c_a"].to_numpy(float))
    x = np.vstack(x_parts)
    y = np.concatenate(y_parts)
    model = t471.fit_ridge(x, y, alpha=1.0)
    for df in frames.values():
        pred = t471.predict_ridge(model, t471.causal_control_features(df))
        df["r_p_expected"] = np.clip(pred, 0.0, 2.0)
    return {"training_rows": int(len(y)), "median_expected_ridge": float(np.median(y))}


def add_parent_scale_features(
    frames: dict[int, pd.DataFrame], label: str, window_samples: int
) -> dict:
    horizon_s = window_samples * DT
    for df in frames.values():
        p_now = (df["a_connection"].astype(float) + df["b_movement"].astype(float)) / 2.0
        df[f"p_ab_{label}"] = p_now.rolling(window_samples, min_periods=1).mean()
        df[f"a_window_{label}"] = df["a_connection"].rolling(window_samples, min_periods=1).mean()
        df[f"b_window_{label}"] = df["b_movement"].rolling(window_samples, min_periods=1).mean()
        df[f"r_a_to_b_{label}"] = df["r_a_to_b_step"].rolling(window_samples, min_periods=1).sum()
        df[f"r_b_to_a_{label}"] = df["r_b_to_a_step"].rolling(window_samples, min_periods=1).sum()
        df[f"g_ab_{label}"] = df[f"r_a_to_b_{label}"] + df[f"r_b_to_a_{label}"]
        df[f"beta_ab_{label}"] = (
            (df[f"r_a_to_b_{label}"] - df[f"r_b_to_a_{label}"])
            / (df[f"g_ab_{label}"] + 1e-9)
        )
        df[f"unmatched_hist_{label}"] = df["unmatched_step"].rolling(window_samples, min_periods=1).sum()
        for source, stem in [
            ("a_connection", "a_rate"),
            ("b_movement", "b_rate"),
            (f"p_ab_{label}", "p_ab_rate"),
        ]:
            df[f"{stem}_{label}"] = (
                (df[source] - df[source].shift(window_samples)) / max(horizon_s, DT)
            ).fillna(0.0)
        df[f"child_ridge_gap_{label}"] = df["r_p_expected"] - df[f"p_ab_{label}"]
        df[f"te_remainder_{label}"] = 2.0 - df[f"p_ab_{label}"]

    mismatch = np.concatenate([
        np.abs(
            frames[i].loc[~frames[i].cutoff_active, f"p_ab_{label}"].to_numpy(float)
            - frames[i].loc[~frames[i].cutoff_active, "parent_coherence"].to_numpy(float)
        )
        for i in sorted(t471.DEV_IDS)
    ])
    quality_scale = max(float(np.nanquantile(mismatch, 0.95)), 1e-9)
    for df in frames.values():
        mismatch_now = np.abs(df[f"p_ab_{label}"] - df["parent_coherence"])
        df[f"q_c_{label}"] = 2.0 * (1.0 - np.clip(mismatch_now / quality_scale, 0.0, 1.0))
        zero_connection = np.clip(
            df["a_connection"] + horizon_s * np.minimum(df[f"a_rate_{label}"], 0.0),
            0.0,
            2.0,
        )
        inertia_a = np.clip(df["a_connection"] + horizon_s * df[f"a_rate_{label}"], 0.0, 2.0)
        inertia_b = np.clip(df["b_movement"] + horizon_s * df[f"b_rate_{label}"], 0.0, 2.0)
        df[f"zero_input_remainder_{label}"] = 2.0 - zero_connection
        df[f"inertia_remainder_{label}"] = 2.0 - (inertia_a + inertia_b) / 2.0
    return {"quality_mismatch_95": quality_scale, "history_samples": window_samples, "history_s": horizon_s}


def event_paths(frames: dict[int, pd.DataFrame], events: pd.DataFrame) -> dict[str, pd.DataFrame]:
    paths = t472.event_paths(frames, events)
    lookup = events.set_index("event_id")
    for event_id, w in paths.items():
        ev = lookup.loc[event_id]
        idx = w.index.to_numpy(int)
        after_release = idx >= int(ev.release_index)
        w["cutoff_active_num"] = w["cutoff_active"].astype(float)
        w["time_in_stage_s"] = np.where(
            after_release,
            (idx - int(ev.release_index)) * DT,
            np.maximum(idx - int(ev.onset_index), 0) * DT,
        )
    return paths


def generic_record(row: pd.Series, label: str) -> dict[str, float]:
    out = {col: float(row[col]) for col in BASE_COLS}
    mapping = {
        "a_connection": "a_connection",
        "b_movement": "b_movement",
        "a_window": f"a_window_{label}",
        "b_window": f"b_window_{label}",
        "p_ab": f"p_ab_{label}",
        "q_c": f"q_c_{label}",
        "child_ridge_gap": f"child_ridge_gap_{label}",
        "a_rate": f"a_rate_{label}",
        "b_rate": f"b_rate_{label}",
        "p_ab_rate": f"p_ab_rate_{label}",
        "r_a_to_b": f"r_a_to_b_{label}",
        "r_b_to_a": f"r_b_to_a_{label}",
        "g_ab": f"g_ab_{label}",
        "beta_ab_scale": f"beta_ab_{label}",
        "unmatched_hist": f"unmatched_hist_{label}",
        "te_remainder": f"te_remainder_{label}",
        "zero_input_remainder": f"zero_input_remainder_{label}",
        "inertia_remainder": f"inertia_remainder_{label}",
    }
    out.update({name: float(row[source]) for name, source in mapping.items()})
    out["q_beta"] = out["q_c"] * out["beta_ab_scale"]
    out["gap_beta"] = out["child_ridge_gap"] * out["beta_ab_scale"]
    out["remainder_gross"] = out["te_remainder"] * out["g_ab"]
    out["zero_beta"] = out["zero_input_remainder"] * out["beta_ab_scale"]
    out["inertia_beta"] = out["inertia_remainder"] * out["beta_ab_scale"]
    return out


def build_forecast_rows(
    paths: dict[str, pd.DataFrame],
    events: pd.DataFrame,
    label: str,
    multiplier: int,
    history_samples: int,
    horizon_samples: int,
    horizon_kind: str,
    collapse_threshold: float,
) -> pd.DataFrame:
    lookup = events.set_index("event_id")
    rows = []
    for event_id, w in paths.items():
        ev = lookup.loc[event_id]
        eligible = w.index.to_numpy(int) >= int(ev.onset_index)
        positions = np.flatnonzero(eligible)
        for pos in positions:
            target_pos = pos + horizon_samples
            if target_pos >= len(w):
                continue
            current = w.iloc[pos]
            future = w.iloc[target_pos]
            rec = {
                "event_id": event_id,
                "trajectory": int(ev.trajectory),
                "split": ev.split,
                "scale": label,
                "multiplier": multiplier,
                "history_samples": history_samples,
                "history_s": history_samples * DT,
                "horizon_samples": horizon_samples,
                "horizon_s": horizon_samples * DT,
                "horizon_kind": horizon_kind,
                "source_index": int(current.name),
                "target_index": int(future.name),
                "relative_onset_s": float(current.relative_onset_s),
                "target_relative_onset_s": float(future.relative_onset_s),
                "relative_release_s": float(current.relative_release_s),
                "future_parent_displacement": float(future.parent_displacement),
                "future_parent_change": float(future.parent_displacement - current.parent_displacement),
                "future_collapse": int(float(future.parent_displacement) >= collapse_threshold),
                "future_p_ab": float(future[f"p_ab_{label}"]),
                "future_te_remainder": float(future[f"te_remainder_{label}"]),
            }
            rec.update(generic_record(current, label))
            rows.append(rec)
    return pd.DataFrame(rows)


def regression_metrics(y: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    err = pred - y
    denom = float(np.sum((y - np.mean(y)) ** 2))
    return {
        "rmse": float(np.sqrt(np.mean(err**2))),
        "mae": float(np.mean(np.abs(err))),
        "r2": float(1.0 - np.sum(err**2) / denom) if denom > 0 else np.nan,
        "mean_error": float(np.mean(err)),
    }


def fit_logistic(x: np.ndarray, y: np.ndarray, alpha: float = 1.0) -> dict:
    mu = np.nanmean(x, axis=0)
    sd = np.nanstd(x, axis=0)
    sd[(~np.isfinite(sd)) | (sd < 1e-8)] = 1.0
    z = (x - mu) / sd
    a = np.column_stack([np.ones(len(z)), z])
    prevalence = float(np.clip(np.mean(y), 1e-6, 1 - 1e-6))
    beta = np.zeros(a.shape[1])
    beta[0] = np.log(prevalence / (1 - prevalence))
    penalty = np.eye(a.shape[1]) * alpha
    penalty[0, 0] = 0.0
    if np.unique(y).size < 2:
        return {"mu": mu, "sd": sd, "beta": beta}
    for _ in range(50):
        eta = np.clip(a @ beta, -30, 30)
        p = 1.0 / (1.0 + np.exp(-eta))
        w = np.clip(p * (1 - p), 1e-6, None)
        h = a.T @ (a * w[:, None]) + penalty
        grad = a.T @ (y - p) - penalty @ beta
        step = np.linalg.solve(h, grad)
        beta += step
        if float(np.max(np.abs(step))) < 1e-7:
            break
    return {"mu": mu, "sd": sd, "beta": beta}


def predict_logistic(model: dict, x: np.ndarray) -> np.ndarray:
    z = (x - model["mu"]) / model["sd"]
    eta = np.clip(np.column_stack([np.ones(len(z)), z]) @ model["beta"], -30, 30)
    return 1.0 / (1.0 + np.exp(-eta))


def probability_metrics(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return {
        "brier": float(np.mean((p - y) ** 2)),
        "auc": float(t471.roc_auc(y, p)),
        "log_loss": float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))),
        "prevalence": float(np.mean(y)),
    }


def leave_one_trajectory_out(forecast: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    preds = []
    for scale in ["2x", "4x"]:
        part = forecast[(forecast.scale == scale) & forecast.split.eq("development")]
        for trajectory in sorted(part.trajectory.unique()):
            train = part[part.trajectory.ne(trajectory)]
            test = part[part.trajectory.eq(trajectory)]
            model = t471.fit_ridge(train[FULL_COLS].to_numpy(float), train.future_parent_displacement.to_numpy(float), alpha=1.0)
            pred = t471.predict_ridge(model, test[FULL_COLS].to_numpy(float))
            rows.append({"scale": scale, "trajectory": int(trajectory), "rows": len(test), **regression_metrics(test.future_parent_displacement.to_numpy(float), pred)})
            for record, value in zip(test[["event_id", "trajectory", "source_index", "target_index"]].to_dict("records"), pred):
                preds.append({**record, "scale": scale, "prediction": float(value), "actual": float(test.loc[test.source_index.eq(record["source_index"]), "future_parent_displacement"].iloc[0])})
    detail = pd.DataFrame(rows)
    summary = detail.groupby("scale", as_index=False).apply(
        lambda g: pd.Series({
            "identity_cv_rmse": float(np.sqrt(np.average(g.rmse**2, weights=g.rows))),
            "identity_cv_mae": float(np.average(g.mae, weights=g.rows)),
            "trajectories": int(g.trajectory.nunique()),
            "rows": int(g.rows.sum()),
        }), include_groups=False
    ).reset_index(drop=True)
    return pd.concat([detail, summary.assign(trajectory=-1)], ignore_index=True, sort=False), pd.DataFrame(preds)


def fit_forecast_ladder(forecast: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict, dict]:
    metrics = []
    predictions = []
    reg_models = {}
    log_models = {}
    keys = forecast[["horizon_kind", "scale", "horizon_s"]].drop_duplicates().itertuples(index=False)
    for horizon_kind, scale, horizon_s in keys:
        part = forecast[
            forecast.horizon_kind.eq(horizon_kind)
            & forecast.scale.eq(scale)
            & np.isclose(forecast.horizon_s, horizon_s)
        ]
        train = part[part.split.eq("development")]
        test = part[part.split.eq("holdout")]
        for model_name in MODEL_NAMES:
            if model_name == "persistence":
                reg_model = None
                log_model = None
            else:
                cols = FEATURE_MAP[model_name]
                reg_model = t471.fit_ridge(train[cols].to_numpy(float), train.future_parent_displacement.to_numpy(float), alpha=1.0)
                log_model = fit_logistic(train[cols].to_numpy(float), train.future_collapse.to_numpy(float), alpha=1.0)
                reg_models[(horizon_kind, scale, float(horizon_s), model_name)] = reg_model
                log_models[(horizon_kind, scale, float(horizon_s), model_name)] = log_model
            for population, subset in [("development", train), ("holdout", test)]:
                y = subset.future_parent_displacement.to_numpy(float)
                yc = subset.future_collapse.to_numpy(float)
                if model_name == "persistence":
                    pred = subset.parent_displacement.to_numpy(float)
                    prob = (subset.parent_displacement.to_numpy(float) >= subset.attrs.get("collapse_threshold", np.inf)).astype(float)
                    # The threshold is reconstructed from the saved binary current state below.
                    prob = np.clip(subset.parent_displacement.to_numpy(float) / 2.0, 0.0, 1.0)
                else:
                    cols = FEATURE_MAP[model_name]
                    pred = t471.predict_ridge(reg_model, subset[cols].to_numpy(float))
                    prob = predict_logistic(log_model, subset[cols].to_numpy(float))
                metrics.append({
                    "horizon_kind": horizon_kind,
                    "scale": scale,
                    "horizon_s": float(horizon_s),
                    "model": model_name,
                    "population": population,
                    "rows": len(subset),
                    **regression_metrics(y, pred),
                    **probability_metrics(yc, prob),
                })
                if population == "holdout":
                    base = subset[[
                        "event_id", "trajectory", "source_index", "target_index",
                        "relative_onset_s", "target_relative_onset_s", "relative_release_s",
                        "future_parent_displacement", "future_parent_change", "future_collapse",
                        "future_te_remainder", "te_remainder", "zero_input_remainder",
                        "inertia_remainder", "parent_displacement", "p_ab", "q_c",
                    ]].copy()
                    base["horizon_kind"] = horizon_kind
                    base["scale"] = scale
                    base["horizon_s"] = float(horizon_s)
                    base["model"] = model_name
                    base["prediction"] = pred
                    base["collapse_probability"] = prob
                    predictions.append(base)
    return pd.DataFrame(metrics), pd.concat(predictions, ignore_index=True), reg_models, log_models


def bootstrap_improvements(predictions: pd.DataFrame, selected_scale: str, reps: int = 2000) -> pd.DataFrame:
    part = predictions[
        predictions.horizon_kind.eq("scale") & predictions.scale.eq(selected_scale)
    ]
    actual = part[part.model.eq("joint_remainder")].set_index(["event_id", "source_index"])
    ids = actual.trajectory.to_numpy(int)
    unique_ids = np.unique(ids)
    index_by_id = {i: np.flatnonzero(ids == i) for i in unique_ids}
    rng = np.random.default_rng(RNG_SEED)
    rows = []
    full = actual.prediction.to_numpy(float)
    y = actual.future_parent_displacement.to_numpy(float)
    for comparator in ["clock_parent", "connection", "time_history", "joint_no_remainder"]:
        comp = part[part.model.eq(comparator)].set_index(["event_id", "source_index"]).loc[actual.index]
        p_comp = comp.prediction.to_numpy(float)
        observed = float(np.sqrt(np.mean((p_comp - y) ** 2)) - np.sqrt(np.mean((full - y) ** 2)))
        rows.append({"comparator": comparator, "replicate": 0, "rmse_improvement": observed})
        for rep in range(1, reps + 1):
            sampled = rng.choice(unique_ids, size=len(unique_ids), replace=True)
            idx = np.concatenate([index_by_id[int(i)] for i in sampled])
            improvement = float(
                np.sqrt(np.mean((p_comp[idx] - y[idx]) ** 2))
                - np.sqrt(np.mean((full[idx] - y[idx]) ** 2))
            )
            rows.append({"comparator": comparator, "replicate": rep, "rmse_improvement": improvement})
    return pd.DataFrame(rows)


def bootstrap_summary(boot: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for comparator, g in boot.groupby("comparator"):
        observed = float(g.loc[g.replicate.eq(0), "rmse_improvement"].iloc[0])
        vals = g.loc[g.replicate.ne(0), "rmse_improvement"].to_numpy(float)
        rows.append({
            "comparator": comparator,
            "observed": observed,
            "ci_low": float(np.quantile(vals, 0.025)),
            "ci_high": float(np.quantile(vals, 0.975)),
            "positive_fraction": float(np.mean(vals > 0)),
        })
    return pd.DataFrame(rows)


def shift_time_history_null(
    forecast: pd.DataFrame,
    selected_scale: str,
    reg_models: dict,
    predictions: pd.DataFrame,
    reps: int = 200,
) -> pd.DataFrame:
    part = forecast[
        forecast.horizon_kind.eq("scale")
        & forecast.scale.eq(selected_scale)
        & forecast.split.eq("holdout")
    ].copy()
    horizon_s = float(part.horizon_s.iloc[0])
    model = reg_models[("scale", selected_scale, horizon_s, "joint_remainder")]
    conn = predictions[
        predictions.horizon_kind.eq("scale")
        & predictions.scale.eq(selected_scale)
        & predictions.model.eq("connection")
    ].copy()
    y = part.future_parent_displacement.to_numpy(float)
    conn_rmse = float(np.sqrt(np.mean((conn.prediction.to_numpy(float) - y) ** 2)))
    observed_pred = t471.predict_ridge(model, part[FULL_COLS].to_numpy(float))
    observed = conn_rmse - float(np.sqrt(np.mean((observed_pred - y) ** 2)))
    rows = [{"replicate": 0, "kind": "correct alignment", "gain_over_connection": observed}]
    rng = np.random.default_rng(RNG_SEED + 1)
    raw_time = [
        "b_movement", "b_window", "r_a_to_b", "r_b_to_a", "g_ab",
        "beta_ab_scale", "unmatched_hist", "b_rate",
    ]
    for rep in range(1, reps + 1):
        shifted = part.copy()
        for event_id, idx in shifted.groupby("event_id").groups.items():
            positions = np.asarray(list(idx), dtype=int)
            if len(positions) < 4:
                continue
            offset = int(rng.integers(1, len(positions)))
            shifted.loc[positions, raw_time] = np.roll(
                shifted.loc[positions, raw_time].to_numpy(float), offset, axis=0
            )
        shifted["q_beta"] = shifted.q_c * shifted.beta_ab_scale
        shifted["gap_beta"] = shifted.child_ridge_gap * shifted.beta_ab_scale
        shifted["remainder_gross"] = shifted.te_remainder * shifted.g_ab
        shifted["zero_beta"] = shifted.zero_input_remainder * shifted.beta_ab_scale
        shifted["inertia_beta"] = shifted.inertia_remainder * shifted.beta_ab_scale
        pred = t471.predict_ridge(model, shifted[FULL_COLS].to_numpy(float))
        gain = conn_rmse - float(np.sqrt(np.mean((pred - y) ** 2)))
        rows.append({"replicate": rep, "kind": "circular-shift null", "gain_over_connection": gain})
    return pd.DataFrame(rows)


def calibration_bins(predictions: pd.DataFrame, selected_scale: str) -> pd.DataFrame:
    part = predictions[
        predictions.horizon_kind.eq("scale")
        & predictions.scale.eq(selected_scale)
        & predictions.model.isin(["clock_parent", "joint_remainder"])
    ].copy()
    rows = []
    for model, g in part.groupby("model"):
        try:
            g = g.assign(bin=pd.qcut(g.collapse_probability, q=10, duplicates="drop"))
        except ValueError:
            continue
        agg = g.groupby("bin", observed=True).agg(
            mean_predicted=("collapse_probability", "mean"),
            observed_fraction=("future_collapse", "mean"),
            samples=("future_collapse", "size"),
            trajectories=("trajectory", "nunique"),
        ).reset_index(drop=True)
        agg["model"] = model
        rows.append(agg)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def trajectory_gains(predictions: pd.DataFrame, selected_scale: str) -> pd.DataFrame:
    part = predictions[
        predictions.horizon_kind.eq("scale")
        & predictions.scale.eq(selected_scale)
        & predictions.model.isin(["clock_parent", "joint_remainder"])
    ]
    rows = []
    for trajectory, g in part.groupby("trajectory"):
        wide = g.pivot_table(index=["event_id", "source_index"], columns="model", values="prediction", aggfunc="first")
        actual = g[g.model.eq("joint_remainder")].set_index(["event_id", "source_index"]).loc[wide.index, "future_parent_displacement"]
        base_rmse = float(np.sqrt(np.mean((wide.clock_parent.to_numpy(float) - actual.to_numpy(float)) ** 2)))
        full_rmse = float(np.sqrt(np.mean((wide.joint_remainder.to_numpy(float) - actual.to_numpy(float)) ** 2)))
        rows.append({"trajectory": int(trajectory), "baseline_rmse": base_rmse, "joint_rmse": full_rmse, "rmse_gain": base_rmse - full_rmse, "samples": len(wide)})
    return pd.DataFrame(rows)


def event_landmarks(frames: dict[int, pd.DataFrame], events: pd.DataFrame, threshold: float) -> pd.DataFrame:
    rows = []
    for ev in events.itertuples(index=False):
        df = frames[ev.trajectory]
        stop = min(int(ev.release_index) + t471.POST, len(df))
        after_onset = df.parent_displacement.iloc[int(ev.onset_index):stop].to_numpy(float) >= threshold
        collapse_idx = t471.sustained_first(after_onset, 3)
        after_release = df.parent_displacement.iloc[int(ev.release_index):stop].to_numpy(float) < threshold
        reclose_idx = t471.sustained_first(after_release, 5)
        rows.append({
            "event_id": ev.event_id,
            "trajectory": int(ev.trajectory),
            "split": ev.split,
            "collapse_entry_s_from_onset": np.nan if collapse_idx is None else collapse_idx * DT,
            "reclosure_s_from_release": np.nan if reclose_idx is None else reclose_idx * DT,
            "has_collapse": collapse_idx is not None,
            "has_reclosure": reclose_idx is not None,
        })
    return pd.DataFrame(rows)


def phase_value(index: np.ndarray, onset: int, release: int) -> np.ndarray:
    phase = np.empty(len(index), dtype=float)
    pre = index < onset
    cut = (index >= onset) & (index <= release)
    post = index > release
    phase[pre] = (index[pre] - onset) / t471.PRE
    phase[cut] = (index[cut] - onset) / max(release - onset, 1)
    phase[post] = 1 + (index[post] - release) / t471.POST
    return phase


def phase_envelopes(paths: dict[str, pd.DataFrame], events: pd.DataFrame, scales: list[str]) -> pd.DataFrame:
    grid = np.round(np.linspace(-1, 2, 121), 6)
    lookup = events.set_index("event_id")
    curves = {}
    for event_id, w in paths.items():
        ev = lookup.loc[event_id]
        phase = phase_value(w.index.to_numpy(int), int(ev.onset_index), int(ev.release_index))
        base_channels = {
            "A Connection child": w.a_connection.to_numpy(float),
            "B Movement child": w.b_movement.to_numpy(float),
            "Observed parent coherence": w.parent_coherence.to_numpy(float),
            "Expected parent ridge": w.r_p_expected.to_numpy(float),
        }
        for channel, values in base_channels.items():
            curves.setdefault((ev.split, "state", channel), []).append(np.interp(grid, phase, values))
        for scale in scales:
            h = int(round(float(w[f"history_s_{scale}"].iloc[0]) / DT)) if f"history_s_{scale}" in w else None
            channels = {
                "Observed Te-ARA remainder": w[f"te_remainder_{scale}"].to_numpy(float),
                "Zero-input remainder": w[f"zero_input_remainder_{scale}"].to_numpy(float),
                "Inertia remainder": w[f"inertia_remainder_{scale}"].to_numpy(float),
                "Child sum mapped to parent": w[f"p_ab_{scale}"].to_numpy(float),
            }
            for channel, values in channels.items():
                curves.setdefault((ev.split, scale, channel), []).append(np.interp(grid, phase, values))
    rows = []
    for (split, scale, channel), arrays in curves.items():
        mat = np.vstack(arrays)
        for i, p in enumerate(grid):
            rows.append({
                "split": split,
                "scale": scale,
                "phase": p,
                "channel": channel,
                "median": float(np.nanmedian(mat[:, i])),
                "q25": float(np.nanquantile(mat[:, i], 0.25)),
                "q75": float(np.nanquantile(mat[:, i], 0.75)),
                "events": mat.shape[0],
            })
    return pd.DataFrame(rows)


def selected_example(paths: dict[str, pd.DataFrame], events: pd.DataFrame, predictions: pd.DataFrame, selected_scale: str) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    holdout = events[events.split.eq("holdout")].copy()
    coverage = predictions[
        predictions.horizon_kind.eq("scale")
        & predictions.scale.eq(selected_scale)
        & predictions.model.eq("joint_remainder")
    ].groupby("event_id").target_index.nunique().rename("forecast_points")
    holdout = holdout.merge(coverage, left_on="event_id", right_index=True, how="left")
    holdout["forecast_points"] = holdout.forecast_points.fillna(0).astype(int)
    usable = holdout[holdout.forecast_points.ge(30)].copy()
    if usable.empty:
        usable = holdout[holdout.forecast_points.gt(0)].copy()
    target_duration = float(usable.duration_s.median())
    usable["distance"] = np.abs(usable.duration_s - target_duration)
    event_id = str(usable.sort_values(["distance", "forecast_points", "event_id"], ascending=[True, False, True]).iloc[0].event_id)
    w = paths[event_id].iloc[::2].copy()
    state_rows = []
    state_channels = {
        "A Connection child": "a_connection",
        "B Movement child": "b_movement",
        "Observed parent coherence": "parent_coherence",
        "Expected parent ridge": "r_p_expected",
        "Child sum mapped to parent": f"p_ab_{selected_scale}",
    }
    for label, col in state_channels.items():
        for t, value in zip(w.relative_onset_s, w[col]):
            state_rows.append({"event_id": event_id, "relative_onset_s": float(t), "series": label, "value": float(value)})
    pred = predictions[
        predictions.event_id.eq(event_id)
        & predictions.horizon_kind.eq("scale")
        & predictions.scale.eq(selected_scale)
        & predictions.model.isin(["clock_parent", "connection", "time_history", "joint_remainder"])
    ].copy()
    pred["series"] = pred.model.map({
        "clock_parent": "Clock + current parent",
        "connection": "Connection forecast",
        "time_history": "Time-history forecast",
        "joint_remainder": "Joint Time–Connection forecast",
    })
    actual = pred[pred.model.eq("joint_remainder")][["event_id", "target_relative_onset_s", "future_parent_displacement", "future_collapse"]].drop_duplicates()
    actual = actual.rename(columns={"future_parent_displacement": "prediction"})
    actual["series"] = "Observed future parent"
    forecast_long = pd.concat([
        pred[["event_id", "target_relative_onset_s", "series", "prediction", "collapse_probability", "future_collapse"]],
        actual.assign(collapse_probability=np.nan)[["event_id", "target_relative_onset_s", "series", "prediction", "collapse_probability", "future_collapse"]],
    ], ignore_index=True).sort_values(["target_relative_onset_s", "series"])
    return pd.DataFrame(state_rows), forecast_long, event_id


def main() -> None:
    frames = t471.load_bosch()
    events = t471.eligible_events(frames)
    inherited_reference = t471.add_reference_and_ara(frames, events)
    t472.add_directional_coordinates(frames)
    ridge_reference = add_expected_parent_ridge(frames)
    initial_paths = event_paths(frames, events)
    wavelength_rows, wavelength = estimate_wavelengths(initial_paths, events)

    scale_meta = {}
    for label, item in wavelength["candidate_windows"].items():
        scale_meta[label] = add_parent_scale_features(frames, label, int(item["samples"]))
        for df in frames.values():
            df[f"history_s_{label}"] = float(item["seconds"])
    paths = event_paths(frames, events)

    collapse_normal = np.concatenate([
        frames[i].loc[~frames[i].cutoff_active, "parent_displacement"].to_numpy(float)
        for i in sorted(t471.DEV_IDS)
    ])
    collapse_threshold = float(np.nanquantile(collapse_normal, 0.95))

    candidate_frames = []
    for label, item in wavelength["candidate_windows"].items():
        candidate_frames.append(build_forecast_rows(
            paths, events, label, int(item["multiplier"]), int(item["samples"]),
            int(item["samples"]), "scale", collapse_threshold,
        ))
    candidate_forecast = pd.concat(candidate_frames, ignore_index=True)
    cv, cv_predictions = leave_one_trajectory_out(candidate_forecast)
    cv_summary = cv[cv.trajectory.eq(-1)].sort_values(["identity_cv_rmse", "scale"])
    selected_scale = str(cv_summary.iloc[0].scale)
    alternate_scale = "4x" if selected_scale == "2x" else "2x"

    diagnostic_frames = []
    selected_item = wavelength["candidate_windows"][selected_scale]
    for horizon_samples in [5, 10, 20, 30, 50]:
        diagnostic_frames.append(build_forecast_rows(
            paths, events, selected_scale, int(selected_item["multiplier"]), int(selected_item["samples"]),
            horizon_samples, "clock", collapse_threshold,
        ))
    all_forecast = pd.concat([candidate_forecast, *diagnostic_frames], ignore_index=True)
    metrics, predictions, reg_models, log_models = fit_forecast_ladder(all_forecast)

    boot = bootstrap_improvements(predictions, selected_scale)
    boot_summary = bootstrap_summary(boot)
    shift = shift_time_history_null(all_forecast, selected_scale, reg_models, predictions)
    shift_observed = float(shift.loc[shift.replicate.eq(0), "gain_over_connection"].iloc[0])
    shift_null = shift.loc[shift.replicate.ne(0), "gain_over_connection"].to_numpy(float)
    shift_p = float((1 + np.sum(shift_null >= shift_observed)) / (len(shift_null) + 1))
    calibration = calibration_bins(predictions, selected_scale)
    gains = trajectory_gains(predictions, selected_scale)
    landmarks = event_landmarks(frames, events, collapse_threshold)
    reversal = t472.reversal_checks(paths)
    phase = phase_envelopes(paths, events, ["2x", "4x"])
    example_state, example_forecast, example_id = selected_example(paths, events, predictions, selected_scale)

    selected_metrics = metrics[
        metrics.horizon_kind.eq("scale")
        & metrics.scale.eq(selected_scale)
        & metrics.population.eq("holdout")
    ].set_index("model")
    better_single = min(["connection", "time_history"], key=lambda x: float(selected_metrics.loc[x, "rmse"]))
    best_single_boot = boot_summary.set_index("comparator").loc[better_single]
    rem_boot = boot_summary.set_index("comparator").loc["joint_no_remainder"]
    full_rmse = float(selected_metrics.loc["joint_remainder", "rmse"])
    supported = bool(
        full_rmse < float(selected_metrics.loc["clock_parent", "rmse"])
        and full_rmse < float(selected_metrics.loc["connection", "rmse"])
        and full_rmse < float(selected_metrics.loc["time_history", "rmse"])
        and float(best_single_boot.ci_low) > 0
        and float(selected_metrics.loc["joint_remainder", "brier"]) < float(selected_metrics.loc["clock_parent", "brier"])
        and shift_p <= 0.05
    )
    remainder_supported = bool(float(rem_boot.observed) > 0 and float(rem_boot.ci_low) > 0)

    result = {
        "test": "T473_time_connection_parent_remainder",
        "status": "joint_prediction_supported" if supported else "joint_prediction_not_supported",
        "claim_boundary": "Forecasts the measured combustion–exhaust parent response, not external fuel commands, torque, whole-engine failure, death or universal Time.",
        "source": {
            "trajectories": len(frames),
            "development_trajectories": len(t471.DEV_IDS),
            "holdout_trajectories": len(t471.HOLDOUT_IDS),
            "eligible_events": int(len(events)),
            "development_events": int(events.split.eq("development").sum()),
            "holdout_events": int(events.split.eq("holdout").sum()),
            "sample_interval_s": DT,
        },
        "wavelength": wavelength,
        "selected_scale": selected_scale,
        "alternate_scale": alternate_scale,
        "selection": json.loads(cv_summary.to_json(orient="records")),
        "collapse_threshold": collapse_threshold,
        "ridge_reference": ridge_reference,
        "scale_meta": scale_meta,
        "inherited_reference": inherited_reference,
        "selected_holdout_metrics": json.loads(selected_metrics.reset_index().to_json(orient="records")),
        "better_single_side": better_single,
        "best_single_bootstrap": {k: float(v) if isinstance(v, (float, np.floating)) else v for k, v in best_single_boot.to_dict().items()},
        "remainder_bootstrap": {k: float(v) if isinstance(v, (float, np.floating)) else v for k, v in rem_boot.to_dict().items()},
        "shift_alignment": {"observed_gain_over_connection": shift_observed, "p": shift_p, "replicates": int(len(shift_null))},
        "supported": supported,
        "remainder_supported": remainder_supported,
        "example_event": example_id,
        "reversal": {
            "max_swap_error": float(reversal.swap_error.max()),
            "max_beta_sign_error": float(reversal.beta_sign_error.max()),
        },
    }

    write_csv(events, "T473_EVENTS.csv")
    write_csv(wavelength_rows, "T473_WAVELENGTH.csv")
    write_csv(cv, "T473_SCALE_SELECTION_CV.csv")
    write_csv(cv_predictions, "T473_SCALE_SELECTION_PREDICTIONS.csv")
    write_csv(all_forecast.iloc[:: max(1, len(all_forecast) // 100000)].copy(), "T473_FORECAST_ROWS_SAMPLE.csv")
    write_csv(metrics, "T473_MODEL_METRICS.csv")
    write_csv(predictions.iloc[:: max(1, len(predictions) // 150000)].copy(), "T473_HOLDOUT_PREDICTIONS.csv")
    write_csv(boot, "T473_BOOTSTRAP.csv")
    write_csv(boot_summary, "T473_BOOTSTRAP_SUMMARY.csv")
    write_csv(shift, "T473_SHIFT_NULL.csv")
    write_csv(calibration, "T473_CALIBRATION.csv")
    write_csv(gains, "T473_TRAJECTORY_GAINS.csv")
    write_csv(landmarks, "T473_EVENT_LANDMARKS.csv")
    write_csv(reversal, "T473_REVERSAL.csv")
    write_csv(phase, "T473_PHASE_ENVELOPE.csv")
    write_csv(example_state, "T473_EXAMPLE_STATE.csv")
    write_csv(example_forecast, "T473_EXAMPLE_FORECAST.csv")
    (RESULTS / "T473_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "child_wavelength_s": wavelength["child_wavelength_s"],
        "selected_scale": selected_scale,
        "selected_horizon_s": wavelength["candidate_windows"][selected_scale]["seconds"],
        "remainder_supported": remainder_supported,
        "example_event": example_id,
    }, indent=2))


if __name__ == "__main__":
    main()
