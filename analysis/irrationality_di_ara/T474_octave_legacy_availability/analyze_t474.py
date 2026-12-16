from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
T473_ROOT = ROOT.parent / "T473_time_connection_parent_remainder"

spec = importlib.util.spec_from_file_location("t473_analysis", T473_ROOT / "analyze_t473.py")
t473 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(t473)
t472 = t473.t472
t471 = t473.t471

DT = 0.1
CHILD_SAMPLES = 29
PRIMARY_SCALE = "4x"
SENSITIVITY_SCALE = "2x"
SCALE_SAMPLES = {"2x": 58, "4x": 116}
RHO_CANDIDATES = [0.25, 0.50, 0.75, 1.00]
GAIN_CANDIDATES = [0.25, 0.50, 1.00]
RNG_SEED = 474
BOOT_REPS = 2000
SHIFT_REPS = 200


def write_csv(frame: pd.DataFrame, name: str) -> None:
    frame.to_csv(RESULTS / name, index=False)


def rho_tag(rho: float) -> str:
    return f"r{int(round(rho * 100)):03d}"


def gain_tag(gain: float) -> str:
    return f"g{int(round(gain * 100)):03d}"


def rmse(y: np.ndarray, pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((pred - y) ** 2)))


def mae(y: np.ndarray, pred: np.ndarray) -> float:
    return float(np.mean(np.abs(pred - y)))


def safe_corr(x: np.ndarray, y: np.ndarray) -> float:
    mask = np.isfinite(x) & np.isfinite(y)
    if mask.sum() < 3 or np.std(x[mask]) < 1e-12 or np.std(y[mask]) < 1e-12:
        return float("nan")
    return float(np.corrcoef(x[mask], y[mask])[0, 1])


def parent_primitives(p_a: np.ndarray, shortfall: np.ndarray, lag: int = 3) -> dict[str, np.ndarray]:
    p_s = pd.Series(p_a).rolling(lag, min_periods=1).mean().to_numpy(float)
    d_s = pd.Series(shortfall).rolling(lag, min_periods=1).mean().to_numpy(float)
    dp = p_s - np.r_[np.repeat(p_s[0], lag), p_s[:-lag]]
    dd = d_s - np.r_[np.repeat(d_s[0], lag), d_s[:-lag]]
    load = np.minimum(np.maximum(-dp, 0.0), np.maximum(dd, 0.0))
    ret = np.minimum(np.maximum(dp, 0.0), np.maximum(-dd, 0.0))
    clear = np.maximum(np.maximum(-dd, 0.0) - ret, 0.0)
    external = np.maximum(np.maximum(dd, 0.0) - load, 0.0)
    return {
        "d_parent_a": dp,
        "d_parent_shortfall": dd,
        "parent_a_to_b_step": load,
        "parent_b_to_a_step": ret,
        "parent_clear_step": clear,
        "parent_external_step": external,
    }


def legacy_path(
    load: np.ndarray,
    ret: np.ndarray,
    clear: np.ndarray,
    p_a: np.ndarray,
    rho_cycle: float,
) -> tuple[np.ndarray, np.ndarray]:
    rho_sample = float(rho_cycle ** (1.0 / CHILD_SAMPLES))
    out = np.zeros(len(load), dtype=float)
    overflow = np.zeros(len(load), dtype=float)
    state = 0.0
    for i in range(len(load)):
        capacity = float(np.clip(2.0 - p_a[i], 0.0, 2.0))
        visible = min(state, capacity)
        overflow[i] = max(state - capacity, 0.0)
        out[i] = visible
        state = float(np.clip(rho_sample * visible + load[i] - ret[i] - clear[i], 0.0, 2.0))
    return out, overflow


def add_parent_self_history(frames: dict[int, pd.DataFrame]) -> dict:
    reversal_errors = []
    for df in frames.values():
        p_a = df["parent_coherence"].to_numpy(float)
        shortfall = np.clip(df["r_p_expected"].to_numpy(float) - p_a, 0.0, 2.0)
        df["parent_shortfall"] = shortfall
        primitive = parent_primitives(p_a, shortfall)
        for name, values in primitive.items():
            df[name] = values
        for rho in RHO_CANDIDATES:
            tag = rho_tag(rho)
            legacy, overflow = legacy_path(
                primitive["parent_a_to_b_step"],
                primitive["parent_b_to_a_step"],
                primitive["parent_clear_step"],
                p_a,
                rho,
            )
            df[f"parent_legacy_{tag}"] = legacy
            df[f"parent_overflow_{tag}"] = overflow
            df[f"parent_availability_{tag}"] = np.clip(2.0 - p_a - legacy, 0.0, 2.0)

        # Exact direction-inversion audit on the primitive increments.
        dp = primitive["d_parent_a"]
        dd = primitive["d_parent_shortfall"]
        reversed_load = np.minimum(np.maximum(dp, 0.0), np.maximum(-dd, 0.0))
        reversed_return = np.minimum(np.maximum(-dp, 0.0), np.maximum(dd, 0.0))
        reversal_errors.append(float(np.max(np.abs(reversed_load - primitive["parent_b_to_a_step"]))))
        reversal_errors.append(float(np.max(np.abs(reversed_return - primitive["parent_a_to_b_step"]))))
    return {"max_direction_swap_error": float(max(reversal_errors))}


def add_child_offer(frames: dict[int, pd.DataFrame], scale: str, samples: int) -> None:
    horizon_s = samples * DT
    for df in frames.values():
        a = df[f"a_window_{scale}"].to_numpy(float)
        b = df[f"b_window_{scale}"].to_numpy(float)
        core = ((a + b) / 2.0) * (1.0 - np.abs(a - b) / 2.0)
        gross = df[f"g_ab_{scale}"].to_numpy(float)
        unmatched = df[f"unmatched_hist_{scale}"].to_numpy(float)
        denom = gross + unmatched
        eta = np.divide(gross, denom, out=np.ones_like(gross), where=denom > 1e-12)
        offer = np.clip(core * eta, 0.0, 2.0)
        df[f"child_balance_core_{scale}"] = np.clip(core, 0.0, 2.0)
        df[f"child_match_eff_{scale}"] = np.clip(eta, 0.0, 1.0)
        df[f"child_offer_{scale}"] = offer
        df[f"parent_a_rate_{scale}"] = (
            (df["parent_coherence"] - df["parent_coherence"].shift(samples)) / horizon_s
        ).fillna(0.0)
        df[f"structural_inertia_{scale}"] = np.clip(
            df["parent_coherence"] + horizon_s * df[f"parent_a_rate_{scale}"], 0.0, 2.0
        )
        receiver = np.clip(df[f"q_c_{scale}"].to_numpy(float) / 2.0, 0.0, 1.0)
        df[f"receiver_quality_{scale}"] = receiver
        for rho in RHO_CANDIDATES:
            rtag = rho_tag(rho)
            legacy = df[f"parent_legacy_{rtag}"].to_numpy(float)
            availability = df[f"parent_availability_{rtag}"].to_numpy(float)
            for gain in GAIN_CANDIDATES:
                gtag = gain_tag(gain)
                offered = gain * offer
                assimilation = offered * (availability / 2.0) * receiver
                df[f"new_parent_offer_{scale}_{rtag}_{gtag}"] = offered
                df[f"assimilation_{scale}_{rtag}_{gtag}"] = assimilation
                df[f"structural_forecast_{scale}_{rtag}_{gtag}"] = np.clip(
                    df[f"structural_inertia_{scale}"].to_numpy(float) + assimilation,
                    0.0,
                    2.0,
                )
            df[f"offer_x_availability_{scale}_{rtag}"] = offer * availability
            df[f"offer_x_legacy_{scale}_{rtag}"] = offer * legacy
        df[f"offer_x_quality_{scale}"] = offer * receiver


def build_forecast_rows(
    paths: dict[str, pd.DataFrame], events: pd.DataFrame, scale: str, horizon_samples: int
) -> pd.DataFrame:
    lookup = events.set_index("event_id")
    rows: list[dict] = []
    horizon_s = horizon_samples * DT
    for event_id, w in paths.items():
        ev = lookup.loc[event_id]
        positions = np.flatnonzero(w.index.to_numpy(int) >= int(ev.onset_index))
        for pos in positions:
            target_pos = pos + horizon_samples
            if target_pos >= len(w):
                continue
            current = w.iloc[pos]
            future = w.iloc[target_pos]
            segment = w.iloc[pos + 1 : target_pos + 1]
            states = np.r_[bool(current.cutoff_active), segment.cutoff_active.to_numpy(bool)]
            rec = {
                "event_id": event_id,
                "trajectory": int(ev.trajectory),
                "split": str(ev.split),
                "scale": scale,
                "history_samples": horizon_samples,
                "horizon_s": horizon_s,
                "source_index": int(current.name),
                "target_index": int(future.name),
                "relative_onset_s": float(current.relative_onset_s),
                "target_relative_onset_s": float(future.relative_onset_s),
                "relative_release_s": float(current.relative_release_s),
                "future_parent_coherence": float(future.parent_coherence),
                "future_parent_displacement": float(future.parent_displacement),
                "future_parent_change": float(future.parent_coherence - current.parent_coherence),
                "future_cutoff_fraction": float(segment.cutoff_active.mean()),
                "future_cutoff_transition": int(np.any(states[1:] != states[:-1])),
                "future_fuel_cutoff_mean": float(segment.fuel_cutoff.mean()),
                "stable_command": int(not np.any(states[1:] != states[:-1])),
                "parent_coherence": float(current.parent_coherence),
                "parent_shortfall": float(current.parent_shortfall),
                "parent_a_to_b": float(current.parent_a_to_b_step),
                "parent_b_to_a": float(current.parent_b_to_a_step),
                "parent_clear": float(current.parent_clear_step),
                "parent_external": float(current.parent_external_step),
                "child_balance_core": float(current[f"child_balance_core_{scale}"]),
                "child_match_eff": float(current[f"child_match_eff_{scale}"]),
                "child_offer": float(current[f"child_offer_{scale}"]),
                "receiver_quality": float(current[f"receiver_quality_{scale}"]),
                "parent_a_rate": float(current[f"parent_a_rate_{scale}"]),
                "structural_inertia": float(current[f"structural_inertia_{scale}"]),
            }
            rec.update(t473.generic_record(current, scale))
            for rho in RHO_CANDIDATES:
                rtag = rho_tag(rho)
                rec[f"parent_legacy_{rtag}"] = float(current[f"parent_legacy_{rtag}"])
                rec[f"parent_overflow_{rtag}"] = float(current[f"parent_overflow_{rtag}"])
                rec[f"parent_availability_{rtag}"] = float(current[f"parent_availability_{rtag}"])
                rec[f"offer_x_availability_{rtag}"] = float(current[f"offer_x_availability_{scale}_{rtag}"])
                rec[f"offer_x_legacy_{rtag}"] = float(current[f"offer_x_legacy_{scale}_{rtag}"])
                for gain in GAIN_CANDIDATES:
                    gtag = gain_tag(gain)
                    rec[f"new_parent_offer_{rtag}_{gtag}"] = float(current[f"new_parent_offer_{scale}_{rtag}_{gtag}"])
                    rec[f"assimilation_{rtag}_{gtag}"] = float(current[f"assimilation_{scale}_{rtag}_{gtag}"])
                    rec[f"structural_forecast_{rtag}_{gtag}"] = float(current[f"structural_forecast_{scale}_{rtag}_{gtag}"])
            rec["offer_x_quality"] = float(current[f"offer_x_quality_{scale}"])
            rows.append(rec)
    return pd.DataFrame(rows)


def candidate_scores(forecast: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    details = []
    summaries = []
    for scale in [SENSITIVITY_SCALE, PRIMARY_SCALE]:
        for subset_name, subset_filter in [
            ("stable-command", forecast.stable_command.eq(1)),
            ("all-origins", pd.Series(True, index=forecast.index)),
        ]:
            dev = forecast[forecast.scale.eq(scale) & forecast.split.eq("development") & subset_filter]
            for rho in RHO_CANDIDATES:
                rtag = rho_tag(rho)
                for gain in GAIN_CANDIDATES:
                    gtag = gain_tag(gain)
                    pred_col = f"structural_forecast_{rtag}_{gtag}"
                    per_id = []
                    for trajectory, group in dev.groupby("trajectory"):
                        value = rmse(
                            group.future_parent_coherence.to_numpy(float),
                            group[pred_col].to_numpy(float),
                        )
                        per_id.append(value)
                        details.append({
                            "scale": scale,
                            "subset": subset_name,
                            "rho_cycle": rho,
                            "gain": gain,
                            "trajectory": int(trajectory),
                            "rows": len(group),
                            "rmse": value,
                        })
                    summaries.append({
                        "scale": scale,
                        "subset": subset_name,
                        "rho_cycle": rho,
                        "gain": gain,
                        "trajectory": -1,
                        "rows": len(dev),
                        "trajectories": dev.trajectory.nunique(),
                        "median_trajectory_rmse": float(np.median(per_id)),
                        "mean_trajectory_rmse": float(np.mean(per_id)),
                        "pooled_rmse": rmse(
                            dev.future_parent_coherence.to_numpy(float),
                            dev[pred_col].to_numpy(float),
                        ),
                    })
    return pd.DataFrame(details), pd.DataFrame(summaries)


def select_candidate(summary: pd.DataFrame) -> tuple[float, float]:
    primary = summary[
        summary.scale.eq(PRIMARY_SCALE) & summary.subset.eq("stable-command")
    ].copy()
    row = primary.sort_values(
        ["median_trajectory_rmse", "pooled_rmse", "rho_cycle", "gain"],
        ascending=True,
    ).iloc[0]
    return float(row.rho_cycle), float(row.gain)


def structural_holdout(
    forecast: pd.DataFrame, selected_rho: float, selected_gain: float
) -> tuple[pd.DataFrame, pd.DataFrame]:
    rtag = rho_tag(selected_rho)
    rows = []
    metrics = []
    for scale in [SENSITIVITY_SCALE, PRIMARY_SCALE]:
        for subset_name, subset_filter in [
            ("stable-command", forecast.stable_command.eq(1)),
            ("all-origins", pd.Series(True, index=forecast.index)),
        ]:
            part = forecast[forecast.scale.eq(scale) & forecast.split.eq("holdout") & subset_filter]
            for gain in GAIN_CANDIDATES:
                gtag = gain_tag(gain)
                col = f"structural_forecast_{rtag}_{gtag}"
                per_id = []
                for trajectory, group in part.groupby("trajectory"):
                    per_id.append(rmse(group.future_parent_coherence.to_numpy(float), group[col].to_numpy(float)))
                metrics.append({
                    "scale": scale,
                    "subset": subset_name,
                    "rho_cycle": selected_rho,
                    "gain": gain,
                    "selected_gain": gain == selected_gain,
                    "rows": len(part),
                    "trajectories": part.trajectory.nunique(),
                    "rmse": rmse(part.future_parent_coherence.to_numpy(float), part[col].to_numpy(float)),
                    "mae": mae(part.future_parent_coherence.to_numpy(float), part[col].to_numpy(float)),
                    "median_trajectory_rmse": float(np.median(per_id)),
                })
                base = part[[
                    "event_id", "trajectory", "source_index", "target_index", "stable_command",
                    "target_relative_onset_s", "future_parent_coherence", "future_parent_change",
                    "parent_coherence", "child_offer", f"parent_legacy_{rtag}",
                    f"parent_availability_{rtag}",
                ]].copy()
                base["scale"] = scale
                base["subset"] = subset_name
                base["rho_cycle"] = selected_rho
                base["gain"] = gain
                base["selected_gain"] = gain == selected_gain
                base["prediction"] = part[col].to_numpy(float)
                rows.append(base)
    return pd.DataFrame(metrics), pd.concat(rows, ignore_index=True)


def add_selected_aliases(forecast: pd.DataFrame, selected_rho: float, selected_gain: float) -> pd.DataFrame:
    out = forecast.copy()
    rtag = rho_tag(selected_rho)
    gtag = gain_tag(selected_gain)
    out["parent_legacy"] = out[f"parent_legacy_{rtag}"]
    out["parent_overflow"] = out[f"parent_overflow_{rtag}"]
    out["parent_availability"] = out[f"parent_availability_{rtag}"]
    out["offer_x_availability"] = out[f"offer_x_availability_{rtag}"]
    out["offer_x_legacy"] = out[f"offer_x_legacy_{rtag}"]
    out["new_parent_offer"] = out[f"new_parent_offer_{rtag}_{gtag}"]
    out["assimilation"] = out[f"assimilation_{rtag}_{gtag}"]
    return out


BASE_COLS = t473.BASE_COLS
TIME_COLS = t473.TIME_COLS
DIRECT_REMAINDER_COLS = t473.FULL_COLS
CHILD_EXTRA = [
    "child_balance_core", "child_match_eff", "child_offer", "new_parent_offer",
    "receiver_quality", "offer_x_quality",
]
LEGACY_EXTRA = [
    "parent_shortfall", "parent_a_to_b", "parent_b_to_a", "parent_clear",
    "parent_external", "parent_legacy", "parent_overflow", "parent_availability", "parent_a_rate",
]
CHILD_COLS = list(dict.fromkeys(BASE_COLS + CHILD_EXTRA + [
    "r_a_to_b", "r_b_to_a", "g_ab", "beta_ab_scale", "unmatched_hist",
]))
LEGACY_COLS = list(dict.fromkeys(BASE_COLS + LEGACY_EXTRA))
ADDITIVE_COLS = list(dict.fromkeys(CHILD_COLS + LEGACY_COLS))
GATED_COLS = ADDITIVE_COLS + [
    "assimilation", "offer_x_availability", "offer_x_legacy", "offer_x_quality",
]
SCHEDULE_COLS = ["future_cutoff_fraction", "future_cutoff_transition", "future_fuel_cutoff_mean"]
MODEL_FEATURES = {
    "clock_parent": BASE_COLS,
    "time_history": TIME_COLS,
    "direct_remainder": DIRECT_REMAINDER_COLS,
    "child_only": CHILD_COLS,
    "legacy_only": LEGACY_COLS,
    "additive": ADDITIVE_COLS,
    "availability_gated": GATED_COLS,
    "schedule_parent": list(dict.fromkeys(BASE_COLS + SCHEDULE_COLS)),
    "schedule_additive": list(dict.fromkeys(ADDITIVE_COLS + SCHEDULE_COLS)),
    "schedule_gated": list(dict.fromkeys(GATED_COLS + SCHEDULE_COLS)),
}
MODEL_ORDER = ["persistence"] + list(MODEL_FEATURES)


def regression_metrics(y: np.ndarray, pred: np.ndarray) -> dict:
    err = pred - y
    denom = float(np.sum((y - np.mean(y)) ** 2))
    return {
        "rmse": rmse(y, pred),
        "mae": mae(y, pred),
        "r2": float(1.0 - np.sum(err**2) / denom) if denom > 0 else float("nan"),
        "mean_error": float(np.mean(err)),
    }


def fit_forecast_ladder(forecast: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    part = forecast[forecast.scale.eq(PRIMARY_SCALE)].copy()
    train = part[part.split.eq("development")]
    test = part[part.split.eq("holdout")]
    models = {}
    metrics = []
    predictions = []
    for model_name in MODEL_ORDER:
        if model_name == "persistence":
            model = None
        else:
            cols = MODEL_FEATURES[model_name]
            model = t471.fit_ridge(
                train[cols].to_numpy(float), train.future_parent_coherence.to_numpy(float), alpha=1.0
            )
            models[model_name] = model
        for population, subset in [("development", train), ("holdout", test)]:
            y = subset.future_parent_coherence.to_numpy(float)
            pred = (
                subset.parent_coherence.to_numpy(float)
                if model_name == "persistence"
                else t471.predict_ridge(model, subset[MODEL_FEATURES[model_name]].to_numpy(float))
            )
            pred = np.clip(pred, 0.0, 2.0)
            # Compute trajectory metrics without relying on index contiguity.
            temp = subset[["trajectory", "future_parent_coherence"]].copy()
            temp["prediction"] = pred
            id_rmse = temp.groupby("trajectory").apply(
                lambda g: rmse(g.future_parent_coherence.to_numpy(float), g.prediction.to_numpy(float)),
                include_groups=False,
            )
            metrics.append({
                "model": model_name,
                "population": population,
                "subset": "all-origins",
                "rows": len(subset),
                "trajectories": subset.trajectory.nunique(),
                "median_trajectory_rmse": float(id_rmse.median()),
                **regression_metrics(y, pred),
            })
            stable = temp.loc[subset.stable_command.to_numpy(bool)]
            stable_rmse = stable.groupby("trajectory").apply(
                lambda g: rmse(g.future_parent_coherence.to_numpy(float), g.prediction.to_numpy(float)),
                include_groups=False,
            )
            metrics.append({
                "model": model_name,
                "population": population,
                "subset": "stable-command",
                "rows": len(stable),
                "trajectories": stable.trajectory.nunique(),
                "median_trajectory_rmse": float(stable_rmse.median()),
                **regression_metrics(
                    stable.future_parent_coherence.to_numpy(float), stable.prediction.to_numpy(float)
                ),
            })
            if population == "holdout":
                base = subset[[
                    "event_id", "trajectory", "source_index", "target_index", "relative_onset_s",
                    "target_relative_onset_s", "future_parent_coherence", "future_parent_displacement",
                    "future_parent_change", "stable_command", "parent_coherence", "child_offer",
                    "parent_legacy", "parent_availability", "assimilation", "future_cutoff_fraction",
                    "future_cutoff_transition",
                ]].copy()
                base["model"] = model_name
                base["prediction"] = pred
                predictions.append(base)
    return pd.DataFrame(metrics), pd.concat(predictions, ignore_index=True), models


def paired_bootstrap(
    predictions: pd.DataFrame,
    focal: str,
    comparators: list[str],
    subset: str = "all-origins",
    reps: int = BOOT_REPS,
) -> pd.DataFrame:
    part = predictions.copy()
    if subset == "stable-command":
        part = part[part.stable_command.eq(1)]
    focal_df = part[part.model.eq(focal)].set_index(["event_id", "source_index"])
    y = focal_df.future_parent_coherence.to_numpy(float)
    ids = focal_df.trajectory.to_numpy(int)
    unique_ids = np.unique(ids)
    positions = {i: np.flatnonzero(ids == i) for i in unique_ids}
    rng = np.random.default_rng(RNG_SEED + (0 if subset == "all-origins" else 100))
    rows = []
    for comparator in comparators:
        comp = part[part.model.eq(comparator)].set_index(["event_id", "source_index"]).loc[focal_df.index]
        p_f = focal_df.prediction.to_numpy(float)
        p_c = comp.prediction.to_numpy(float)
        observed = rmse(y, p_c) - rmse(y, p_f)
        rows.append({"focal": focal, "comparator": comparator, "subset": subset, "replicate": 0, "rmse_improvement": observed})
        for rep in range(1, reps + 1):
            sampled = rng.choice(unique_ids, size=len(unique_ids), replace=True)
            idx = np.concatenate([positions[int(i)] for i in sampled])
            rows.append({
                "focal": focal,
                "comparator": comparator,
                "subset": subset,
                "replicate": rep,
                "rmse_improvement": rmse(y[idx], p_c[idx]) - rmse(y[idx], p_f[idx]),
            })
    return pd.DataFrame(rows)


def structural_bootstrap(
    structural: pd.DataFrame, selected_gain: float, reps: int = BOOT_REPS
) -> pd.DataFrame:
    part = structural[
        structural.scale.eq(PRIMARY_SCALE) & structural.subset.eq("stable-command")
    ]
    focal = part[np.isclose(part.gain, selected_gain)].set_index(["event_id", "source_index"])
    y = focal.future_parent_coherence.to_numpy(float)
    ids = focal.trajectory.to_numpy(int)
    unique_ids = np.unique(ids)
    positions = {i: np.flatnonzero(ids == i) for i in unique_ids}
    rng = np.random.default_rng(RNG_SEED + 200)
    rows = []
    for gain in GAIN_CANDIDATES:
        if np.isclose(gain, selected_gain):
            continue
        comp = part[np.isclose(part.gain, gain)].set_index(["event_id", "source_index"]).loc[focal.index]
        p_f = focal.prediction.to_numpy(float)
        p_c = comp.prediction.to_numpy(float)
        observed = rmse(y, p_c) - rmse(y, p_f)
        rows.append({"focal_gain": selected_gain, "comparator_gain": gain, "replicate": 0, "rmse_improvement": observed})
        for rep in range(1, reps + 1):
            sampled = rng.choice(unique_ids, size=len(unique_ids), replace=True)
            idx = np.concatenate([positions[int(i)] for i in sampled])
            rows.append({
                "focal_gain": selected_gain,
                "comparator_gain": gain,
                "replicate": rep,
                "rmse_improvement": rmse(y[idx], p_c[idx]) - rmse(y[idx], p_f[idx]),
            })
    return pd.DataFrame(rows)


def bootstrap_summary(boot: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    rows = []
    for key, group in boot.groupby(keys, dropna=False):
        key_tuple = key if isinstance(key, tuple) else (key,)
        observed = float(group.loc[group.replicate.eq(0), "rmse_improvement"].iloc[0])
        values = group.loc[group.replicate.ne(0), "rmse_improvement"].to_numpy(float)
        row = dict(zip(keys, key_tuple))
        row.update({
            "observed": observed,
            "ci_low": float(np.quantile(values, 0.025)),
            "ci_high": float(np.quantile(values, 0.975)),
            "positive_fraction": float(np.mean(values > 0)),
        })
        rows.append(row)
    return pd.DataFrame(rows)


def event_phase(index: np.ndarray, onset: int, release: int) -> np.ndarray:
    out = np.empty(len(index), dtype=float)
    pre = index < onset
    cut = (index >= onset) & (index <= release)
    post = index > release
    out[pre] = (index[pre] - onset) / t471.PRE
    out[cut] = (index[cut] - onset) / max(release - onset, 1)
    out[post] = 1.0 + (index[post] - release) / t471.POST
    return out


def shape_audit(predictions: pd.DataFrame, events: pd.DataFrame, collapse_threshold: float) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    models = [
        "clock_parent", "time_history", "availability_gated",
        "schedule_parent", "schedule_additive", "schedule_gated",
    ]
    lookup = events.set_index("event_id")
    detail = []
    grid = np.round(np.linspace(0.0, 2.0, 101), 6)
    curves: dict[tuple[str, str], list[np.ndarray]] = {}
    for model in models:
        for event_id, group in predictions[predictions.model.eq(model)].groupby("event_id"):
            group = group.sort_values("target_index").drop_duplicates("target_index")
            y = group.future_parent_coherence.to_numpy(float)
            p = group.prediction.to_numpy(float)
            obs_range = float(np.ptp(y))
            pred_range = float(np.ptp(p))
            turning = float(np.mean(np.sign(np.diff(y)) == np.sign(np.diff(p)))) if len(y) > 1 else np.nan
            actual_low = t471.sustained_first(y <= 2.0 - collapse_threshold, 3)
            pred_low = t471.sustained_first(p <= 2.0 - collapse_threshold, 3)
            actual_t = np.nan if actual_low is None else float(group.target_relative_onset_s.iloc[actual_low])
            pred_t = np.nan if pred_low is None else float(group.target_relative_onset_s.iloc[pred_low])
            detail.append({
                "model": model,
                "event_id": event_id,
                "trajectory": int(group.trajectory.iloc[0]),
                "rows": len(group),
                "correlation": safe_corr(y, p),
                "observed_range": obs_range,
                "predicted_range": pred_range,
                "amplitude_ratio": pred_range / obs_range if obs_range > 1e-12 else np.nan,
                "turning_agreement": turning,
                "actual_landmark_s": actual_t,
                "predicted_landmark_s": pred_t,
                "landmark_error_s": pred_t - actual_t if np.isfinite(actual_t) and np.isfinite(pred_t) else np.nan,
                "actual_landmark_present": np.isfinite(actual_t),
                "predicted_landmark_present": np.isfinite(pred_t),
            })
            ev = lookup.loc[event_id]
            phase = event_phase(group.target_index.to_numpy(int), int(ev.onset_index), int(ev.release_index))
            inside = (grid >= phase.min()) & (grid <= phase.max())
            obs_interp = np.full(len(grid), np.nan)
            pred_interp = np.full(len(grid), np.nan)
            obs_interp[inside] = np.interp(grid[inside], phase, y)
            pred_interp[inside] = np.interp(grid[inside], phase, p)
            curves.setdefault((model, "Observed parent"), []).append(obs_interp)
            curves.setdefault((model, "Predicted parent"), []).append(pred_interp)
    curve_rows = []
    for (model, series), arrays in curves.items():
        mat = np.vstack(arrays)
        for i, phase in enumerate(grid):
            values = mat[:, i]
            valid = np.isfinite(values)
            if not valid.any():
                continue
            curve_rows.append({
                "model": model,
                "series": series,
                "phase": phase,
                "median": float(np.nanmedian(values)),
                "q25": float(np.nanquantile(values, 0.25)),
                "q75": float(np.nanquantile(values, 0.75)),
                "events": int(valid.sum()),
            })
    curves_df = pd.DataFrame(curve_rows)
    detail_df = pd.DataFrame(detail)
    summaries = []
    for model in models:
        d = detail_df[detail_df.model.eq(model)]
        wide = curves_df[curves_df.model.eq(model)].pivot(index="phase", columns="series", values="median").dropna()
        actual = wide["Observed parent"].to_numpy(float)
        predicted = wide["Predicted parent"].to_numpy(float)
        actual_range = float(np.ptp(actual))
        predicted_range = float(np.ptp(predicted))
        both_landmarks = d.actual_landmark_present & d.predicted_landmark_present
        summaries.append({
            "model": model,
            "events": d.event_id.nunique(),
            "aggregate_shape_correlation": safe_corr(actual, predicted),
            "aggregate_observed_range": actual_range,
            "aggregate_predicted_range": predicted_range,
            "aggregate_amplitude_ratio": predicted_range / actual_range if actual_range > 1e-12 else np.nan,
            "median_event_correlation": float(d.correlation.median()),
            "median_event_amplitude_ratio": float(d.amplitude_ratio.median()),
            "mean_turning_agreement": float(d.turning_agreement.mean()),
            "actual_landmark_events": int(d.actual_landmark_present.sum()),
            "predicted_landmark_events": int(d.predicted_landmark_present.sum()),
            "matched_landmark_events": int(both_landmarks.sum()),
            "landmark_mae_s": float(d.loc[both_landmarks, "landmark_error_s"].abs().mean()) if both_landmarks.any() else np.nan,
        })
    return pd.DataFrame(summaries), detail_df, curves_df


def legacy_interaction_bins(forecast: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    part = forecast[forecast.scale.eq(PRIMARY_SCALE)].copy()
    dev = part[part.split.eq("development")]
    hold = part[part.split.eq("holdout")].copy()
    offer_edges = np.unique(np.quantile(dev.child_offer, np.linspace(0, 1, 6)))
    parent_edges = np.unique(np.quantile(dev.parent_coherence, np.linspace(0, 1, 6)))
    legacy_cut = float(dev.parent_legacy.median())
    if len(offer_edges) < 3 or len(parent_edges) < 3:
        return pd.DataFrame(), {"legacy_cut": legacy_cut, "weighted_difference": np.nan, "cells": 0}
    hold["offer_bin"] = pd.cut(hold.child_offer, offer_edges, include_lowest=True, duplicates="drop")
    hold["parent_bin"] = pd.cut(hold.parent_coherence, parent_edges, include_lowest=True, duplicates="drop")
    hold["legacy_stratum"] = np.where(hold.parent_legacy >= legacy_cut, "higher inherited occupancy", "lower inherited occupancy")
    grouped = hold.dropna(subset=["offer_bin", "parent_bin"]).groupby(
        ["offer_bin", "parent_bin", "legacy_stratum"], observed=True
    ).agg(
        future_change=("future_parent_change", "mean"),
        future_parent=("future_parent_coherence", "mean"),
        child_offer=("child_offer", "mean"),
        parent_now=("parent_coherence", "mean"),
        legacy=("parent_legacy", "mean"),
        rows=("event_id", "size"),
        trajectories=("trajectory", "nunique"),
    ).reset_index()
    grouped["offer_bin"] = grouped.offer_bin.astype(str)
    grouped["parent_bin"] = grouped.parent_bin.astype(str)
    wide = grouped.pivot_table(
        index=["offer_bin", "parent_bin"], columns="legacy_stratum", values=["future_change", "rows"], aggfunc="first"
    )
    cells = []
    for idx, row in wide.iterrows():
        try:
            low_n = float(row[("rows", "lower inherited occupancy")])
            high_n = float(row[("rows", "higher inherited occupancy")])
            difference = float(row[("future_change", "higher inherited occupancy")] - row[("future_change", "lower inherited occupancy")])
            if not np.isfinite(low_n) or not np.isfinite(high_n) or not np.isfinite(difference):
                continue
            if low_n < 10 or high_n < 10:
                continue
            cells.append((difference, low_n + high_n))
        except KeyError:
            continue
    weighted = float(np.average([x[0] for x in cells], weights=[x[1] for x in cells])) if cells else np.nan
    return grouped, {"legacy_cut": legacy_cut, "weighted_difference": weighted, "cells": len(cells)}


def chronology_shift(
    forecast: pd.DataFrame, models: dict, observed_predictions: pd.DataFrame, reps: int = SHIFT_REPS
) -> pd.DataFrame:
    part = forecast[forecast.scale.eq(PRIMARY_SCALE) & forecast.split.eq("holdout")].copy()
    y = part.future_parent_coherence.to_numpy(float)
    additive = observed_predictions[observed_predictions.model.eq("additive")].prediction.to_numpy(float)
    gated = observed_predictions[observed_predictions.model.eq("availability_gated")].prediction.to_numpy(float)
    additive_rmse = rmse(y, additive)
    observed = additive_rmse - rmse(y, gated)
    rows = [{"replicate": 0, "kind": "correct chronological alignment", "gain_over_additive": observed}]
    rng = np.random.default_rng(RNG_SEED + 300)
    shift_cols = [
        "parent_legacy", "parent_availability", "assimilation",
        "offer_x_availability", "offer_x_legacy",
    ]
    for rep in range(1, reps + 1):
        shifted = part.copy()
        for _, idx in shifted.groupby("event_id").groups.items():
            positions = np.asarray(list(idx), dtype=int)
            if len(positions) < 4:
                continue
            offset = int(rng.integers(1, len(positions)))
            shifted.loc[positions, shift_cols] = np.roll(
                shifted.loc[positions, shift_cols].to_numpy(float), offset, axis=0
            )
        pred = np.clip(
            t471.predict_ridge(models["availability_gated"], shifted[GATED_COLS].to_numpy(float)),
            0.0,
            2.0,
        )
        rows.append({"replicate": rep, "kind": "within-event circular shift", "gain_over_additive": additive_rmse - rmse(y, pred)})
    return pd.DataFrame(rows)


def phase_budget(
    paths: dict[str, pd.DataFrame], events: pd.DataFrame, selected_rho: float, selected_gain: float
) -> pd.DataFrame:
    lookup = events.set_index("event_id")
    grid = np.round(np.linspace(-1, 2, 121), 6)
    rtag = rho_tag(selected_rho)
    gtag = gain_tag(selected_gain)
    channels = {
        "Child A trailing state": f"a_window_{PRIMARY_SCALE}",
        "Child B trailing state": f"b_window_{PRIMARY_SCALE}",
        "Balanced child core": f"child_balance_core_{PRIMARY_SCALE}",
        "Matched child offer": f"child_offer_{PRIMARY_SCALE}",
        "Parent Phase A": "parent_coherence",
        "Estimated legacy Parent B": f"parent_legacy_{rtag}",
        "Parent availability": f"parent_availability_{rtag}",
        "Legacy overflow outside parent cap": f"parent_overflow_{rtag}",
        "Assimilated child offer": f"assimilation_{PRIMARY_SCALE}_{rtag}_{gtag}",
    }
    store: dict[tuple[str, str], list[np.ndarray]] = {}
    for event_id, w in paths.items():
        ev = lookup.loc[event_id]
        phase = event_phase(w.index.to_numpy(int), int(ev.onset_index), int(ev.release_index))
        for label, col in channels.items():
            store.setdefault((str(ev.split), label), []).append(np.interp(grid, phase, w[col].to_numpy(float)))
    rows = []
    for (split, channel), arrays in store.items():
        mat = np.vstack(arrays)
        for i, phase in enumerate(grid):
            rows.append({
                "split": split,
                "phase": phase,
                "channel": channel,
                "median": float(np.nanmedian(mat[:, i])),
                "q25": float(np.nanquantile(mat[:, i], 0.25)),
                "q75": float(np.nanquantile(mat[:, i], 0.75)),
                "events": mat.shape[0],
            })
    return pd.DataFrame(rows)


def example_data(
    paths: dict[str, pd.DataFrame], events: pd.DataFrame, predictions: pd.DataFrame,
    selected_rho: float, selected_gain: float,
) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    holdout = events[events.split.eq("holdout")].copy()
    coverage = predictions[predictions.model.eq("availability_gated")].groupby("event_id").size().rename("forecast_points")
    holdout = holdout.merge(coverage, left_on="event_id", right_index=True, how="left").fillna({"forecast_points": 0})
    usable = holdout[holdout.forecast_points.ge(30)].copy()
    target_duration = float(usable.duration_s.median())
    usable["distance"] = np.abs(usable.duration_s - target_duration)
    event_id = str(usable.sort_values(["distance", "forecast_points", "event_id"], ascending=[True, False, True]).iloc[0].event_id)
    w = paths[event_id].iloc[::2]
    rtag = rho_tag(selected_rho)
    gtag = gain_tag(selected_gain)
    channel_map = {
        "Child A": "a_connection",
        "Child B": "b_movement",
        "Parent Phase A": "parent_coherence",
        "Estimated legacy Parent B": f"parent_legacy_{rtag}",
        "Parent availability": f"parent_availability_{rtag}",
        "Legacy overflow": f"parent_overflow_{rtag}",
        "Matched child offer": f"child_offer_{PRIMARY_SCALE}",
        "Assimilated child offer": f"assimilation_{PRIMARY_SCALE}_{rtag}_{gtag}",
    }
    rows = []
    for label, col in channel_map.items():
        for t, value in zip(w.relative_onset_s, w[col]):
            rows.append({"event_id": event_id, "relative_onset_s": float(t), "series": label, "value": float(value)})
    models = [
        "clock_parent", "time_history", "availability_gated", "schedule_parent", "schedule_gated"
    ]
    pred = predictions[predictions.event_id.eq(event_id) & predictions.model.isin(models)].copy()
    labels = {
        "clock_parent": "Clock + current parent",
        "time_history": "Time-history forecast",
        "availability_gated": "Availability-gated forecast",
        "schedule_parent": "Specified-schedule parent forecast",
        "schedule_gated": "Schedule-conditioned gated forecast",
    }
    pred["series"] = pred.model.map(labels)
    actual = pred[pred.model.eq("availability_gated")][[
        "event_id", "target_relative_onset_s", "future_parent_coherence"
    ]].drop_duplicates().rename(columns={"future_parent_coherence": "prediction"})
    actual["series"] = "Observed future parent"
    out = pd.concat([
        pred[["event_id", "target_relative_onset_s", "series", "prediction"]],
        actual[["event_id", "target_relative_onset_s", "series", "prediction"]],
    ], ignore_index=True).sort_values(["target_relative_onset_s", "series"])
    return pd.DataFrame(rows), out, event_id


def main() -> None:
    frames = t471.load_bosch()
    events = t471.eligible_events(frames)
    inherited_reference = t471.add_reference_and_ara(frames, events)
    t472.add_directional_coordinates(frames)
    ridge_reference = t473.add_expected_parent_ridge(frames)
    initial_paths = t473.event_paths(frames, events)
    wavelength_rows, wavelength = t473.estimate_wavelengths(initial_paths, events)
    if int(wavelength["child_wavelength_samples"]) != CHILD_SAMPLES:
        raise RuntimeError(f"Frozen child wavelength changed: {wavelength}")

    for scale, samples in SCALE_SAMPLES.items():
        t473.add_parent_scale_features(frames, scale, samples)
    reversal = add_parent_self_history(frames)
    for scale, samples in SCALE_SAMPLES.items():
        add_child_offer(frames, scale, samples)
    paths = t473.event_paths(frames, events)

    forecast = pd.concat([
        build_forecast_rows(paths, events, scale, samples)
        for scale, samples in SCALE_SAMPLES.items()
    ], ignore_index=True)
    selection_detail, selection_summary = candidate_scores(forecast)
    selected_rho, selected_gain = select_candidate(selection_summary)
    structural_metrics, structural_predictions = structural_holdout(forecast, selected_rho, selected_gain)
    structural_boot = structural_bootstrap(structural_predictions, selected_gain)
    structural_boot_summary = bootstrap_summary(structural_boot, ["focal_gain", "comparator_gain"])

    forecast = add_selected_aliases(forecast, selected_rho, selected_gain)
    model_metrics, predictions, models = fit_forecast_ladder(forecast)
    boot = pd.concat([
        paired_bootstrap(predictions, "availability_gated", ["time_history", "additive"], "all-origins"),
        paired_bootstrap(predictions, "availability_gated", ["time_history", "additive"], "stable-command"),
        paired_bootstrap(predictions, "schedule_gated", ["schedule_parent", "schedule_additive"], "all-origins"),
    ], ignore_index=True)
    boot_summary = bootstrap_summary(boot, ["focal", "comparator", "subset"])

    dev_normal = np.concatenate([
        frames[i].loc[~frames[i].cutoff_active, "parent_displacement"].to_numpy(float)
        for i in sorted(t471.DEV_IDS)
    ])
    collapse_threshold = float(np.quantile(dev_normal, 0.95))
    shape_summary, shape_detail, shape_curves = shape_audit(predictions, events, collapse_threshold)
    interaction, interaction_summary = legacy_interaction_bins(forecast)
    shift = chronology_shift(forecast, models, predictions)
    null = shift.loc[shift.replicate.ne(0), "gain_over_additive"].to_numpy(float)
    observed_shift = float(shift.loc[shift.replicate.eq(0), "gain_over_additive"].iloc[0])
    shift_p = float((1 + np.sum(null >= observed_shift)) / (len(null) + 1))
    budget = phase_budget(paths, events, selected_rho, selected_gain)
    example_state, example_forecast, example_event = example_data(
        paths, events, predictions, selected_rho, selected_gain
    )

    exact_ratio_supported = False
    if np.isclose(selected_gain, 0.5):
        exact_ratio_supported = bool(
            len(structural_boot_summary) == 2
            and (structural_boot_summary.ci_low > 0).all()
        )
    blind_summary = boot_summary[boot_summary.focal.eq("availability_gated") & boot_summary.subset.eq("all-origins")]
    inherited_supported = bool(
        set(blind_summary.comparator) == {"time_history", "additive"}
        and (blind_summary.ci_low > 0).all()
    )
    shape = shape_summary.set_index("model")
    shape_supported = bool(
        float(shape.loc["availability_gated", "aggregate_shape_correlation"])
        > float(shape.loc["time_history", "aggregate_shape_correlation"])
        and abs(float(shape.loc["availability_gated", "aggregate_amplitude_ratio"]) - 1.0)
        < abs(float(shape.loc["time_history", "aggregate_amplitude_ratio"]) - 1.0)
        and float(shape.loc["availability_gated", "mean_turning_agreement"])
        >= float(shape.loc["time_history", "mean_turning_agreement"])
    )
    passes = sum([exact_ratio_supported, inherited_supported, shape_supported])
    status = "supported" if passes == 3 else "partially_supported" if passes > 0 else "not_supported_in_this_construction"

    selected_holdout = model_metrics[
        model_metrics.population.eq("holdout") & model_metrics.subset.eq("all-origins")
    ].sort_values("rmse")
    payload = {
        "test": "T474_octave_legacy_availability",
        "status": status,
        "claim_boundary": "Forecasts measured combustion-exhaust parent coherence under observed or explicitly scheduled bench inputs; not unknown fuel commands, torque, whole-engine failure, death or universal Time.",
        "source": {
            "trajectories": len(frames),
            "development_trajectories": len(t471.DEV_IDS),
            "holdout_trajectories": len(t471.HOLDOUT_IDS),
            "eligible_events": len(events),
            "development_events": int(events.split.eq("development").sum()),
            "holdout_events": int(events.split.eq("holdout").sum()),
            "sample_interval_s": DT,
        },
        "wavelength": wavelength,
        "primary_scale": PRIMARY_SCALE,
        "primary_horizon_s": SCALE_SAMPLES[PRIMARY_SCALE] * DT,
        "selected_rho_cycle": selected_rho,
        "selected_gain": selected_gain,
        "collapse_threshold_displacement": collapse_threshold,
        "ridge_reference": ridge_reference,
        "inherited_reference": inherited_reference,
        "reversal": reversal,
        "chronology_shift": {"observed_gain_over_additive": observed_shift, "p": shift_p, "replicates": SHIFT_REPS},
        "legacy_interaction": interaction_summary,
        "statuses": {
            "exact_2_to_1_ratio_supported": exact_ratio_supported,
            "inherited_phase_availability_supported": inherited_supported,
            "shape_amplitude_supported": shape_supported,
        },
        "selected_holdout_metrics": selected_holdout.to_dict("records"),
        "shape_summary": shape_summary.to_dict("records"),
        "example_event": example_event,
    }

    write_csv(events, "T474_EVENTS.csv")
    write_csv(wavelength_rows, "T474_WAVELENGTH.csv")
    write_csv(forecast, "T474_FORECAST_ROWS.csv")
    write_csv(selection_detail, "T474_DEVELOPMENT_SELECTION_DETAIL.csv")
    write_csv(selection_summary, "T474_DEVELOPMENT_SELECTION.csv")
    write_csv(structural_metrics, "T474_STRUCTURAL_HOLDOUT_METRICS.csv")
    write_csv(structural_predictions, "T474_STRUCTURAL_HOLDOUT_PREDICTIONS.csv")
    write_csv(structural_boot, "T474_STRUCTURAL_BOOTSTRAP.csv")
    write_csv(structural_boot_summary, "T474_STRUCTURAL_BOOTSTRAP_SUMMARY.csv")
    write_csv(model_metrics, "T474_MODEL_METRICS.csv")
    write_csv(predictions, "T474_HOLDOUT_PREDICTIONS.csv")
    write_csv(boot, "T474_MODEL_BOOTSTRAP.csv")
    write_csv(boot_summary, "T474_MODEL_BOOTSTRAP_SUMMARY.csv")
    write_csv(shape_summary, "T474_SHAPE_SUMMARY.csv")
    write_csv(shape_detail, "T474_SHAPE_EVENT_DETAIL.csv")
    write_csv(shape_curves, "T474_SHAPE_CURVES.csv")
    write_csv(interaction, "T474_LEGACY_INTERACTION_BINS.csv")
    write_csv(shift, "T474_CHRONOLOGY_SHIFT.csv")
    write_csv(budget, "T474_PHASE_BUDGET.csv")
    write_csv(example_state, "T474_EXAMPLE_STATE.csv")
    write_csv(example_forecast, "T474_EXAMPLE_FORECAST.csv")
    (RESULTS / "T474_RESULT.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": status,
        "selected_rho_cycle": selected_rho,
        "selected_gain": selected_gain,
        "exact_ratio_supported": exact_ratio_supported,
        "inherited_supported": inherited_supported,
        "shape_supported": shape_supported,
        "best_holdout_model": str(selected_holdout.iloc[0].model),
        "best_holdout_rmse": float(selected_holdout.iloc[0].rmse),
    }, indent=2))


if __name__ == "__main__":
    main()
