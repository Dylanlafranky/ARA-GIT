from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
T471_ROOT = ROOT.parent / "T471_engine_interruption_time_pyramid"

spec = importlib.util.spec_from_file_location("t471_analysis", T471_ROOT / "analyze_t471.py")
t471 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(t471)

DT = 0.1
SMOOTH = 3
HISTORY = 20
HORIZONS = [5, 10, 20, 50]
MODEL_NAMES = ["persistence", "parent_controls", "instantaneous_ab", "gross_exchange", "directed_rab"]
RNG_SEED = 472


def write_csv(frame: pd.DataFrame, name: str) -> None:
    frame.to_csv(RESULTS / name, index=False)


def positive(x: np.ndarray) -> np.ndarray:
    return np.maximum(x, 0.0)


def add_directional_coordinates(frames: dict[int, pd.DataFrame]) -> None:
    for df in frames.values():
        df["a_connection"] = df["c_slow"].astype(float)
        df["b_movement"] = (2.0 - df["c_fast"]).astype(float)
        df["parent_coherence"] = df["c_a"].astype(float)
        df["parent_displacement"] = 2.0 - df["parent_coherence"]

        a = df["a_connection"].rolling(SMOOTH, min_periods=1).mean()
        b = df["b_movement"].rolling(SMOOTH, min_periods=1).mean()
        da = (a - a.shift(SMOOTH)).fillna(0.0).to_numpy(float)
        db = (b - b.shift(SMOOTH)).fillna(0.0).to_numpy(float)
        r_ab = np.minimum(positive(-da), positive(db))
        r_ba = np.minimum(positive(da), positive(-db))
        unmatched = np.maximum(np.abs(da) + np.abs(db) - 2.0 * (r_ab + r_ba), 0.0)

        df["r_a_to_b_step"] = r_ab
        df["r_b_to_a_step"] = r_ba
        df["unmatched_step"] = unmatched
        df["r_a_to_b"] = pd.Series(r_ab, index=df.index).rolling(HISTORY, min_periods=1).sum()
        df["r_b_to_a"] = pd.Series(r_ba, index=df.index).rolling(HISTORY, min_periods=1).sum()
        df["g_ab"] = df["r_a_to_b"] + df["r_b_to_a"]
        df["beta_ab"] = (df["r_a_to_b"] - df["r_b_to_a"]) / (df["g_ab"] + 1e-9)
        df["unmatched_hist"] = pd.Series(unmatched, index=df.index).rolling(HISTORY, min_periods=1).sum()
        df["phase_gap"] = df["a_connection"] - df["b_movement"]
        df["phase_sum"] = df["a_connection"] + df["b_movement"]

        for lag in [5, 10, 20]:
            df[f"parent_diff_{lag}"] = (
                df["parent_displacement"] - df["parent_displacement"].shift(lag)
            ).fillna(0.0)


def event_paths(frames: dict[int, pd.DataFrame], events: pd.DataFrame) -> dict[str, pd.DataFrame]:
    out: dict[str, pd.DataFrame] = {}
    for ev in events.itertuples(index=False):
        w = frames[ev.trajectory].iloc[ev.onset_index - t471.PRE : ev.release_index + t471.POST].copy()
        w["event_id"] = ev.event_id
        w["trajectory"] = ev.trajectory
        w["split"] = ev.split
        w["relative_onset_s"] = (w.index.to_numpy() - ev.onset_index) * DT
        w["relative_release_s"] = (w.index.to_numpy() - ev.release_index) * DT
        out[ev.event_id] = w
    return out


def set_display_scales(
    frames: dict[int, pd.DataFrame], paths: dict[str, pd.DataFrame], events: pd.DataFrame
) -> dict[str, float]:
    dev_ids = set(events.loc[events.split.eq("development"), "event_id"])
    gross = np.concatenate([paths[e]["g_ab"].to_numpy(float) for e in dev_ids])
    directed = np.concatenate(
        [paths[e][["r_a_to_b", "r_b_to_a"]].to_numpy(float).ravel() for e in dev_ids]
    )
    scale_g = max(float(np.nanquantile(gross, 0.95)), 1e-9)
    scale_r = max(float(np.nanquantile(directed, 0.95)), 1e-9)
    for df in frames.values():
        df["g_ab_display"] = 2.0 * np.clip(df["g_ab"] / scale_g, 0.0, 1.0)
        df["r_a_to_b_display"] = 2.0 * np.clip(df["r_a_to_b"] / scale_r, 0.0, 1.0)
        df["r_b_to_a_display"] = 2.0 * np.clip(df["r_b_to_a"] / scale_r, 0.0, 1.0)
    return {"gross_95": scale_g, "directed_95": scale_r}


BASE_COLS = [
    "speed", "load", "lambda", "ignition", "f_a", "parent_displacement",
    "parent_diff_5", "parent_diff_10", "parent_diff_20",
]
INSTANT_COLS = BASE_COLS + ["a_connection", "b_movement", "phase_gap", "phase_sum"]
GROSS_COLS = INSTANT_COLS + ["g_ab", "unmatched_hist"]
DIRECTED_COLS = GROSS_COLS + ["r_a_to_b", "r_b_to_a", "beta_ab"]


def build_forecast_rows(paths: dict[str, pd.DataFrame], events: pd.DataFrame) -> pd.DataFrame:
    rows = []
    event_lookup = events.set_index("event_id")
    for event_id, w in paths.items():
        ev = event_lookup.loc[event_id]
        for horizon in HORIZONS:
            if len(w) <= horizon:
                continue
            current = w.iloc[:-horizon]
            future = w["parent_displacement"].to_numpy(float)[horizon:]
            target = future - current["parent_displacement"].to_numpy(float)
            for pos, (idx, row) in enumerate(current.iterrows()):
                rec = {
                    "event_id": event_id,
                    "trajectory": int(ev.trajectory),
                    "split": ev.split,
                    "horizon_s": horizon * DT,
                    "source_index": int(idx),
                    "relative_onset_s": float(row.relative_onset_s),
                    "relative_release_s": float(row.relative_release_s),
                    "future_parent_change": float(target[pos]),
                }
                for col in DIRECTED_COLS:
                    rec[col] = float(row[col])
                rows.append(rec)
    return pd.DataFrame(rows)


def regression_metrics(y: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    err = pred - y
    rmse = float(np.sqrt(np.mean(err**2)))
    mae = float(np.mean(np.abs(err)))
    denom = float(np.sum((y - y.mean()) ** 2))
    r2 = float(1.0 - np.sum(err**2) / denom) if denom > 0 else float("nan")
    sign_mask = np.abs(y) >= 0.05
    sign_acc = float(np.mean(np.sign(pred[sign_mask]) == np.sign(y[sign_mask]))) if sign_mask.any() else float("nan")
    return {"rmse": rmse, "mae": mae, "r2": r2, "sign_accuracy": sign_acc}


def fit_forecasts(forecast: pd.DataFrame):
    feature_map = {
        "parent_controls": BASE_COLS,
        "instantaneous_ab": INSTANT_COLS,
        "gross_exchange": GROSS_COLS,
        "directed_rab": DIRECTED_COLS,
    }
    metric_rows = []
    pred_store: dict[tuple[float, str], dict] = {}
    model_store: dict[tuple[float, str], dict] = {}
    for horizon in sorted(forecast.horizon_s.unique()):
        part = forecast[forecast.horizon_s.eq(horizon)].copy()
        train = part[part.split.eq("development")]
        test = part[part.split.eq("holdout")]
        for population, subset in [("development", train), ("holdout", test)]:
            y = subset.future_parent_change.to_numpy(float)
            met = regression_metrics(y, np.zeros_like(y))
            metric_rows.append({"horizon_s": horizon, "model": "persistence", "population": population, "rows": len(y), **met})
            pred_store[(horizon, f"persistence_{population}")] = {"y": y, "pred": np.zeros_like(y), "rows": subset}
        for name, cols in feature_map.items():
            model = t471.fit_ridge(
                train[cols].to_numpy(float), train.future_parent_change.to_numpy(float), alpha=1.0
            )
            model_store[(horizon, name)] = model
            for population, subset in [("development", train), ("holdout", test)]:
                y = subset.future_parent_change.to_numpy(float)
                pred = t471.predict_ridge(model, subset[cols].to_numpy(float))
                metric_rows.append({"horizon_s": horizon, "model": name, "population": population, "rows": len(y), **regression_metrics(y, pred)})
                pred_store[(horizon, f"{name}_{population}")] = {"y": y, "pred": pred, "rows": subset}
    return pd.DataFrame(metric_rows), pred_store, model_store


def bootstrap_improvements(pred_store: dict, reps: int = 2000) -> pd.DataFrame:
    rng = np.random.default_rng(RNG_SEED)
    rows = []
    for horizon in [h * DT for h in HORIZONS]:
        gross = pred_store[(horizon, "gross_exchange_holdout")]
        directed = pred_store[(horizon, "directed_rab_holdout")]
        y = gross["y"]
        p_g = gross["pred"]
        p_d = directed["pred"]
        trajectories = gross["rows"].trajectory.to_numpy(int)
        ids = np.unique(trajectories)
        observed = float(np.sqrt(np.mean((p_g - y) ** 2)) - np.sqrt(np.mean((p_d - y) ** 2)))
        rows.append({"horizon_s": horizon, "replicate": 0, "rmse_improvement": observed})
        index_by_id = {i: np.flatnonzero(trajectories == i) for i in ids}
        for rep in range(1, reps + 1):
            sampled = rng.choice(ids, size=len(ids), replace=True)
            idx = np.concatenate([index_by_id[int(i)] for i in sampled])
            imp = float(
                np.sqrt(np.mean((p_g[idx] - y[idx]) ** 2))
                - np.sqrt(np.mean((p_d[idx] - y[idx]) ** 2))
            )
            rows.append({"horizon_s": horizon, "replicate": rep, "rmse_improvement": imp})
    return pd.DataFrame(rows)


def shift_alignment_null(
    forecast: pd.DataFrame, pred_store: dict, model_store: dict, reps: int = 200
) -> pd.DataFrame:
    horizon = 1.0
    test = forecast[forecast.horizon_s.eq(horizon) & forecast.split.eq("holdout")].copy()
    y = test.future_parent_change.to_numpy(float)
    gross_pred = pred_store[(horizon, "gross_exchange_holdout")]["pred"]
    gross_rmse = float(np.sqrt(np.mean((gross_pred - y) ** 2)))
    model = model_store[(horizon, "directed_rab")]
    observed_pred = t471.predict_ridge(model, test[DIRECTED_COLS].to_numpy(float))
    observed = gross_rmse - float(np.sqrt(np.mean((observed_pred - y) ** 2)))
    rows = [{"replicate": 0, "rmse_improvement": observed, "kind": "observed"}]
    rng = np.random.default_rng(RNG_SEED + 1)
    directed_positions = [DIRECTED_COLS.index(c) for c in ["r_a_to_b", "r_b_to_a", "beta_ab"]]
    base_x = test[DIRECTED_COLS].to_numpy(float)
    event_ids = test.event_id.to_numpy(str)
    for rep in range(1, reps + 1):
        x = base_x.copy()
        for event_id in np.unique(event_ids):
            idx = np.flatnonzero(event_ids == event_id)
            if len(idx) < 4:
                continue
            offset = int(rng.integers(1, len(idx)))
            x[np.ix_(idx, directed_positions)] = np.roll(
                x[np.ix_(idx, directed_positions)], offset, axis=0
            )
        pred = t471.predict_ridge(model, x)
        improvement = gross_rmse - float(np.sqrt(np.mean((pred - y) ** 2)))
        rows.append({"replicate": rep, "rmse_improvement": improvement, "kind": "circular-shift null"})
    return pd.DataFrame(rows)


def primitive_direction(a: np.ndarray, b: np.ndarray) -> tuple[float, float, float]:
    da = np.diff(a)
    db = np.diff(b)
    ab = float(np.minimum(positive(-da), positive(db)).sum())
    ba = float(np.minimum(positive(da), positive(-db)).sum())
    beta = (ab - ba) / (ab + ba + 1e-9)
    return ab, ba, beta


def reversal_checks(paths: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for event_id, w in paths.items():
        a = w.a_connection.to_numpy(float)
        b = w.b_movement.to_numpy(float)
        ab, ba, beta = primitive_direction(a, b)
        rab, rba, rbeta = primitive_direction(a[::-1], b[::-1])
        rows.append({
            "event_id": event_id,
            "trajectory": int(w.trajectory.iloc[0]),
            "split": w.split.iloc[0],
            "forward_a_to_b": ab,
            "forward_b_to_a": ba,
            "forward_beta": beta,
            "reverse_a_to_b": rab,
            "reverse_b_to_a": rba,
            "reverse_beta": rbeta,
            "swap_error": abs(ab - rba) + abs(ba - rab),
            "beta_sign_error": abs(beta + rbeta),
        })
    return pd.DataFrame(rows)


def crossing_rows(paths: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for event_id, w in paths.items():
        gap = w.phase_gap.to_numpy(float)
        for i in range(1, len(w)):
            if gap[i] == 0 or gap[i - 1] * gap[i] < 0:
                frac = abs(gap[i - 1]) / (abs(gap[i - 1]) + abs(gap[i]) + 1e-12)
                onset_t = float(w.relative_onset_s.iloc[i - 1] + frac * DT)
                release_t = float(w.relative_release_s.iloc[i - 1] + frac * DT)
                stage = "pre-cut" if onset_t < 0 else ("cutoff" if release_t < 0 else "restoration")
                future = np.nan
                if i + 10 < len(w):
                    future = float(w.parent_displacement.iloc[i + 10] - w.parent_displacement.iloc[i])
                rows.append({
                    "event_id": event_id,
                    "trajectory": int(w.trajectory.iloc[0]),
                    "split": w.split.iloc[0],
                    "relative_onset_s": onset_t,
                    "relative_release_s": release_t,
                    "stage": stage,
                    "beta_ab": float(w.beta_ab.iloc[i]),
                    "future_parent_change_1s": future,
                })
    return pd.DataFrame(rows)


def threshold_leads(frames: dict[int, pd.DataFrame], events: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    b_norm = np.concatenate([
        frames[i].loc[~frames[i].cutoff_active, "b_movement"].to_numpy(float) for i in sorted(t471.DEV_IDS)
    ])
    d_norm = np.concatenate([
        frames[i].loc[~frames[i].cutoff_active, "parent_displacement"].to_numpy(float) for i in sorted(t471.DEV_IDS)
    ])
    b_thr = float(np.nanquantile(b_norm, 0.95))
    d_thr = float(np.nanquantile(d_norm, 0.95))
    rows = []
    for ev in events.itertuples(index=False):
        df = frames[ev.trajectory]
        stop = min(ev.release_index + t471.POST, len(df))
        b_idx = t471.sustained_first(df.b_movement.iloc[ev.onset_index:stop].to_numpy(float) >= b_thr, 3)
        d_idx = t471.sustained_first(df.parent_displacement.iloc[ev.onset_index:stop].to_numpy(float) >= d_thr, 3)
        child_t = np.nan if b_idx is None else b_idx * DT
        parent_t = np.nan if d_idx is None else d_idx * DT
        rows.append({
            "event_id": ev.event_id, "trajectory": ev.trajectory, "split": ev.split,
            "child_movement_time_s": child_t, "parent_displacement_time_s": parent_t,
            "child_lead_s": parent_t - child_t if np.isfinite(child_t) and np.isfinite(parent_t) else np.nan,
        })
    return pd.DataFrame(rows), {"b_movement_95": b_thr, "parent_displacement_95": d_thr}


def matched_pseudo_envelope(frames: dict[int, pd.DataFrame], events: pd.DataFrame) -> pd.DataFrame:
    dev_controls = np.vstack([
        frames[i].loc[~frames[i].cutoff_active, t471.CONTROL_COLS].to_numpy(float)
        for i in sorted(t471.DEV_IDS)
    ])
    med, scale = t471.robust_scale(dev_controls)
    rows = []
    channels = ["a_connection", "b_movement", "parent_displacement", "g_ab_display", "beta_ab"]
    for ev in events.itertuples(index=False):
        df = frames[ev.trajectory]
        lo, hi = 20, len(df) - 51
        valid = []
        for idx in range(lo, hi, 5):
            if df.cutoff_active.iloc[idx - 20 : idx + 51].any():
                continue
            valid.append(idx)
        if not valid:
            continue
        target = (df.loc[ev.onset_index, t471.CONTROL_COLS].to_numpy(float) - med) / scale
        cand = (df.loc[valid, t471.CONTROL_COLS].to_numpy(float) - med) / scale
        pseudo = valid[int(np.argmin(np.sum((cand - target) ** 2, axis=1)))]
        for kind, anchor in [("true cutoff", ev.onset_index), ("matched non-cutoff", pseudo)]:
            w = df.iloc[anchor - 20 : anchor + 51]
            rel = np.arange(-20, 51) * DT
            for channel in channels:
                for t, value in zip(rel, w[channel].to_numpy(float)):
                    rows.append({
                        "event_id": ev.event_id, "trajectory": ev.trajectory, "split": ev.split,
                        "kind": kind, "relative_s": t, "channel": channel, "value": value,
                    })
    raw = pd.DataFrame(rows)
    return raw.groupby(["split", "kind", "relative_s", "channel"], as_index=False).value.agg(
        median="median", q25=lambda s: s.quantile(0.25), q75=lambda s: s.quantile(0.75), count="count"
    )


def phase_envelope(paths: dict[str, pd.DataFrame], events: pd.DataFrame) -> pd.DataFrame:
    grid = np.round(np.linspace(-1.0, 2.0, 121), 6)
    channels = [
        "a_connection", "b_movement", "parent_coherence", "parent_displacement",
        "r_a_to_b_display", "r_b_to_a_display", "g_ab_display", "beta_ab",
    ]
    event_lookup = events.set_index("event_id")
    curves: dict[tuple[str, str], list[np.ndarray]] = {}
    for event_id, w in paths.items():
        ev = event_lookup.loc[event_id]
        idx = w.index.to_numpy()
        phase = np.empty(len(w), dtype=float)
        pre = idx < ev.onset_index
        cut = (idx >= ev.onset_index) & (idx <= ev.release_index)
        post = idx > ev.release_index
        phase[pre] = (idx[pre] - ev.onset_index) / t471.PRE
        phase[cut] = (idx[cut] - ev.onset_index) / max(ev.release_index - ev.onset_index, 1)
        phase[post] = 1 + (idx[post] - ev.release_index) / t471.POST
        for channel in channels:
            curves.setdefault((ev.split, channel), []).append(np.interp(grid, phase, w[channel].to_numpy(float)))
    rows = []
    for (split, channel), values in curves.items():
        arr = np.vstack(values)
        for i, p in enumerate(grid):
            rows.append({
                "split": split, "phase": p, "channel": channel,
                "median": float(np.nanmedian(arr[:, i])),
                "q25": float(np.nanquantile(arr[:, i], 0.25)),
                "q75": float(np.nanquantile(arr[:, i], 0.75)),
                "events": arr.shape[0],
            })
    return pd.DataFrame(rows)


def example_long(paths: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, str]:
    event_id = "E075" if "E075" in paths else sorted(paths)[0]
    w = paths[event_id].iloc[::2].copy()
    channels = [
        "fuel_cutoff", "co2", "o2", "temp_exhaust", "temp_catalyst",
        "a_connection", "b_movement", "parent_displacement",
        "r_a_to_b_display", "r_b_to_a_display", "g_ab_display", "beta_ab",
    ]
    rows = []
    for channel in channels:
        for t, value in zip(w.relative_onset_s, w[channel]):
            rows.append({"event_id": event_id, "relative_onset_s": t, "channel": channel, "value": value})
    return pd.DataFrame(rows), event_id


def equality_band(forecast: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    band = forecast[
        forecast.horizon_s.eq(1.0)
        & forecast.split.eq("holdout")
        & forecast.phase_gap.abs().le(0.10)
    ].copy()
    if len(band) >= 3:
        corr = float(band.beta_ab.rank().corr(band.future_parent_change.rank()))
    else:
        corr = float("nan")
    rng = np.random.default_rng(RNG_SEED + 2)
    correlations = []
    ids = band.trajectory.drop_duplicates().to_numpy(int)
    if len(ids) >= 2:
        by_id = {i: band[band.trajectory.eq(i)] for i in ids}
        for _ in range(2000):
            sampled = rng.choice(ids, size=len(ids), replace=True)
            draw = pd.concat([by_id[int(i)] for i in sampled], ignore_index=True)
            correlations.append(float(draw.beta_ab.rank().corr(draw.future_parent_change.rank())))
    ci = np.nanquantile(correlations, [0.025, 0.975]).tolist() if correlations else [float("nan"), float("nan")]
    sample = band.iloc[:: max(1, len(band) // 800)].copy()
    return sample, {
        "rows": int(len(band)),
        "trajectories": int(band.trajectory.nunique()),
        "spearman_beta_future_change": corr,
        "trajectory_bootstrap_ci95": ci,
    }


def main() -> None:
    frames_global = t471.load_bosch()
    events = t471.eligible_events(frames_global)
    inherited_reference = t471.add_reference_and_ara(frames_global, events)
    add_directional_coordinates(frames_global)
    paths = event_paths(frames_global, events)
    display_scales = set_display_scales(frames_global, paths, events)
    paths = event_paths(frames_global, events)

    forecast = build_forecast_rows(paths, events)
    model_metrics, pred_store, model_store = fit_forecasts(forecast)
    bootstrap = bootstrap_improvements(pred_store)
    shift_null = shift_alignment_null(forecast, pred_store, model_store)
    reversal = reversal_checks(paths)
    crossings = crossing_rows(paths)
    leads, thresholds = threshold_leads(frames_global, events)
    pseudo = matched_pseudo_envelope(frames_global, events)
    phase = phase_envelope(paths, events)
    example, example_id = example_long(paths)
    equality_sample, equality_summary = equality_band(forecast)

    bootstrap_summary = bootstrap.groupby("horizon_s").rmse_improvement.agg(
        observed=lambda s: s.iloc[0],
        ci_low=lambda s: np.quantile(s.iloc[1:], 0.025),
        ci_high=lambda s: np.quantile(s.iloc[1:], 0.975),
    ).reset_index()

    observed_shift = float(shift_null.loc[shift_null.replicate.eq(0), "rmse_improvement"].iloc[0])
    null_values = shift_null.loc[shift_null.replicate.ne(0), "rmse_improvement"].to_numpy(float)
    shift_p = float((1 + np.sum(null_values >= observed_shift)) / (len(null_values) + 1))
    primary_boot = bootstrap_summary[bootstrap_summary.horizon_s.eq(1.0)].iloc[0]
    supported = bool(primary_boot.observed > 0 and primary_boot.ci_low > 0 and shift_p <= 0.05)

    holdout_leads = leads[leads.split.eq("holdout") & leads.child_lead_s.notna()]
    crossing_holdout = crossings[crossings.split.eq("holdout")]
    model_holdout = model_metrics[model_metrics.population.eq("holdout")]

    result = {
        "test": "T472_directional_rab_parent_ridge_health",
        "status": "supported_partial_coherence_calibration" if supported else "directional_warning_not_supported",
        "claim_boundary": "Future parent coherence only; no torque, whole-engine health, death or failure outcome.",
        "source": {
            "trajectories": len(frames_global),
            "development_trajectories": len(t471.DEV_IDS),
            "holdout_trajectories": len(t471.HOLDOUT_IDS),
            "eligible_events": int(len(events)),
            "development_events": int(events.split.eq("development").sum()),
            "holdout_events": int(events.split.eq("holdout").sum()),
            "sample_interval_s": DT,
        },
        "coordinates": {
            "a_connection": "C_slow from exhaust/catalyst retention",
            "b_movement": "2-C_fast from independently measured CO2/O2 departure",
            "parent": "sqrt(C_fast*C_slow)",
            "display_scales": display_scales,
            "inherited_reference": inherited_reference,
        },
        "primary_1s": {
            "rmse_improvement_directed_over_gross": float(primary_boot.observed),
            "cluster_bootstrap_ci95": [float(primary_boot.ci_low), float(primary_boot.ci_high)],
            "circular_shift_p": shift_p,
            "supported": supported,
        },
        "equality_band": equality_summary,
        "crossings": {
            "holdout_crossings": int(len(crossing_holdout)),
            "holdout_events_with_crossing": int(crossing_holdout.event_id.nunique()) if len(crossing_holdout) else 0,
            "by_stage": crossing_holdout.stage.value_counts().to_dict(),
        },
        "lead": {
            "thresholds": thresholds,
            "evaluable_holdout_events": int(len(holdout_leads)),
            "median_child_lead_s": float(holdout_leads.child_lead_s.median()) if len(holdout_leads) else None,
            "child_first_fraction": float((holdout_leads.child_lead_s > 0).mean()) if len(holdout_leads) else None,
        },
        "reversal": {
            "max_swap_error": float(reversal.swap_error.max()),
            "max_beta_sign_error": float(reversal.beta_sign_error.max()),
        },
        "holdout_model_metrics": json.loads(model_holdout.to_json(orient="records")),
    }

    write_csv(events, "T472_EVENTS.csv")
    write_csv(model_metrics, "T472_MODEL_METRICS.csv")
    write_csv(bootstrap, "T472_BOOTSTRAP.csv")
    write_csv(bootstrap_summary, "T472_BOOTSTRAP_SUMMARY.csv")
    write_csv(shift_null, "T472_SHIFT_NULL.csv")
    write_csv(reversal, "T472_REVERSAL.csv")
    write_csv(crossings, "T472_CROSSINGS.csv")
    write_csv(leads, "T472_CHILD_PARENT_LEADS.csv")
    write_csv(pseudo, "T472_MATCHED_PSEUDO_ENVELOPE.csv")
    write_csv(phase, "T472_PHASE_ENVELOPE.csv")
    write_csv(example, "T472_EXAMPLE_LONG.csv")
    write_csv(equality_sample, "T472_EQUALITY_BAND_SAMPLE.csv")
    (RESULTS / "T472_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"status": result["status"], "primary_1s": result["primary_1s"], "example": example_id}, indent=2))


if __name__ == "__main__":
    main()
