"""Run T465: historical mechanical relation × active connection response.

The script uses only processed channels supplied in the public 4TU archive.
It keeps physical handover geometry visible and evaluates frozen forecasts and
chronology controls after the descriptive outputs have been constructed.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source" / "4tu_processed"
RESULTS = ROOT / "results"

CONFIG = {
    "RF610": {"pressure_mpa": 0.0, "split": "Development"},
    "RF613": {"pressure_mpa": 2.5, "split": "Development"},
    "RF28": {"pressure_mpa": 5.0, "split": "Development"},
    "RF23": {"pressure_mpa": 10.0, "split": "Development"},
    "RF68": {"pressure_mpa": 20.0, "split": "Development"},
    "RF69": {"pressure_mpa": 40.0, "split": "Development"},
    "RF614": {"pressure_mpa": 20.0, "split": "Holdout"},
    "RF615": {"pressure_mpa": 40.0, "split": "Holdout"},
}

ACOUSTIC_LEVELS = ["t_rel", "et_rel", "ec_rel", "dvv_rel", "k_conn_rel"]
ACOUSTIC_SLOPES = [f"{c}_slope5" for c in ACOUSTIC_LEVELS]

MODEL_FEATURES = {
    "Elapsed-only": ["pressure_mpa", "pulse_index"],
    "Mechanical state": [
        "pressure_mpa", "pulse_index", "stress_rel", "strain_rel",
        "stress_rel_slope5", "strain_rel_slope5",
    ],
    "State + R_AB": [
        "pressure_mpa", "pulse_index", "stress_rel", "strain_rel",
        "stress_rel_slope5", "strain_rel_slope5", "rab_mech", "rab_mech_slope5",
    ],
    "State + connection array": [
        "pressure_mpa", "pulse_index", "stress_rel", "strain_rel",
        "stress_rel_slope5", "strain_rel_slope5", *ACOUSTIC_LEVELS, *ACOUSTIC_SLOPES,
    ],
    "Additive": [
        "pressure_mpa", "pulse_index", "stress_rel", "strain_rel",
        "stress_rel_slope5", "strain_rel_slope5", "rab_mech", "rab_mech_slope5",
        *ACOUSTIC_LEVELS, *ACOUSTIC_SLOPES,
    ],
    "Gated interaction": [
        "pressure_mpa", "pulse_index", "stress_rel", "strain_rel",
        "stress_rel_slope5", "strain_rel_slope5", "rab_mech", "rab_mech_slope5",
        *ACOUSTIC_LEVELS, *ACOUSTIC_SLOPES, "rab_x_connection_loss",
    ],
}


def first_file(folder: Path, pattern: str) -> Path:
    matches = sorted(folder.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"No {pattern} in {folder}")
    return matches[0]


def load_vector(path: Path) -> np.ndarray:
    values = np.asarray(np.loadtxt(path), dtype=float).reshape(-1)
    return values


def align_without_extrapolation(target_x: np.ndarray, source_x: np.ndarray, values: np.ndarray) -> np.ndarray:
    order = np.argsort(source_x)
    sx = np.asarray(source_x)[order]
    sy = np.asarray(values)[order]
    unique, idx = np.unique(sx, return_index=True)
    sy = sy[idx]
    out = np.interp(target_x, unique, sy)
    out[(target_x < unique[0]) | (target_x > unique[-1])] = np.nan
    return out


def baseline_relative(values: np.ndarray, kind: str) -> np.ndarray:
    out = np.asarray(values, dtype=float).copy()
    finite = np.flatnonzero(np.isfinite(out))
    if len(finite) == 0:
        return np.full_like(out, np.nan)
    base_idx = finite[: min(10, len(finite))]
    base = float(np.nanmedian(out[base_idx]))
    if kind == "ratio":
        eps = max(abs(base) * 1e-12, 1e-30)
        return np.log(np.maximum(out, eps) / max(base, eps))
    if kind == "positive":
        return out - base
    if kind == "inverse":
        return -(out - base)
    raise ValueError(kind)


def trailing_slope(values: np.ndarray, lag: int = 5) -> np.ndarray:
    return pd.Series(values, dtype=float).diff(lag).div(lag).to_numpy()


def scale_02(values: np.ndarray, event_index: int, increasing_connection: bool = True) -> np.ndarray:
    values = np.asarray(values, dtype=float)
    ref = values[: event_index + 1]
    lo, hi = np.nanpercentile(ref[np.isfinite(ref)], [5, 95])
    if hi <= lo:
        out = np.ones_like(values)
    else:
        out = 2 * (values - lo) / (hi - lo)
    out = np.clip(out, 0, 2)
    if not increasing_connection:
        out = 2 - out
    return out


def weighted_stats(values: np.ndarray, weights: np.ndarray) -> tuple[float, float]:
    mean = float(np.sum(weights * values) / np.sum(weights))
    var = float(np.sum(weights * (values - mean) ** 2) / np.sum(weights))
    return mean, max(var ** 0.5, 1e-12)


def sample_weights(frame: pd.DataFrame) -> np.ndarray:
    counts = frame.groupby("sample").size().to_dict()
    n_samples = len(counts)
    return np.asarray([1.0 / (n_samples * counts[s]) for s in frame["sample"]], dtype=float)


def fit_ridge(frame: pd.DataFrame, features: list[str], lam: float = 1.0) -> dict:
    x = frame[features].to_numpy(float)
    y = frame["remaining_fraction"].to_numpy(float)
    w = sample_weights(frame)
    means = np.zeros(x.shape[1])
    scales = np.ones(x.shape[1])
    for j in range(x.shape[1]):
        means[j], scales[j] = weighted_stats(x[:, j], w)
    z = (x - means) / scales
    y_mean = float(np.sum(w * y) / np.sum(w))
    zw = z * np.sqrt(w)[:, None]
    yw = (y - y_mean) * np.sqrt(w)
    beta = np.linalg.solve(zw.T @ zw + lam * np.eye(z.shape[1]), zw.T @ yw)
    return {"features": features, "means": means, "scales": scales, "beta": beta, "intercept": y_mean}


def predict_ridge(model: dict, frame: pd.DataFrame) -> np.ndarray:
    x = frame[model["features"]].to_numpy(float)
    z = (x - model["means"]) / model["scales"]
    return model["intercept"] + z @ model["beta"]


def metrics(frame: pd.DataFrame, pred: np.ndarray) -> tuple[float, float]:
    y = frame["remaining_fraction"].to_numpy(float)
    w = sample_weights(frame)
    mae = float(np.sum(w * np.abs(y - pred)) / np.sum(w))
    ybar = float(np.sum(w * y) / np.sum(w))
    sse = float(np.sum(w * (y - pred) ** 2))
    sst = float(np.sum(w * (y - ybar) ** 2))
    r2 = 1 - sse / sst if sst > 0 else np.nan
    return mae, r2


def add_connection_index(frame: pd.DataFrame, train_mask: pd.Series | np.ndarray) -> pd.DataFrame:
    out = frame.copy()
    train = out.loc[np.asarray(train_mask), ACOUSTIC_LEVELS]
    zparts = []
    for col in ACOUSTIC_LEVELS:
        mean = float(train[col].mean())
        sd = float(train[col].std(ddof=0))
        if not np.isfinite(sd) or sd < 1e-12:
            sd = 1.0
        zparts.append((out[col].to_numpy(float) - mean) / sd)
    out["connection_index_causal"] = np.nanmedian(np.column_stack(zparts), axis=1)
    out["connection_loss_causal"] = -out["connection_index_causal"]
    out["rab_x_connection_loss"] = out["rab_mech"] * out["connection_loss_causal"]
    return out


def load_base_sample(sample: str) -> dict:
    folder = SOURCE / sample
    strain = load_vector(first_file(folder, "*strainnew.txt"))
    stress = load_vector(first_file(folder, "*Stressnew.txt"))
    energy = load_vector(folder / "RF_energy.txt")
    energy_coda = load_vector(folder / "RF_energycoda.txt")
    transmissivity = load_vector(first_file(folder, "*max_Samp.txt"))
    if not (len(strain) == len(stress) == len(energy) == len(energy_coda) == len(transmissivity)):
        raise ValueError(f"Pulse-aligned primary lengths disagree for {sample}")

    strain_c = load_vector(first_file(folder, "*strainC.txt"))
    k = load_vector(folder / "RF_RCWdecor_C_Spick.txt")
    dvv_rate = load_vector(folder / "RF_RCWvch_C_Spick.txt")
    if not (len(strain_c) == len(k) == len(dvv_rate)):
        raise ValueError(f"Coda lengths disagree for {sample}")
    dvv_cumulative = np.cumsum(np.nan_to_num(dvv_rate, nan=0.0))
    k_aligned = align_without_extrapolation(strain, strain_c, k)
    dvv_aligned = align_without_extrapolation(strain, strain_c, dvv_cumulative)

    q_path = folder / "Qinv.txt"
    if q_path.exists():
        q = load_vector(q_path)
        strain_q = load_vector(folder / "strainQ.txt")
        q_aligned = align_without_extrapolation(strain, strain_q, q)
    else:
        q = np.array([])
        q_aligned = np.full(len(strain), np.nan)

    event_index = int(np.nanargmax(stress))
    return {
        "strain": strain,
        "stress": stress,
        "energy": energy,
        "energy_coda": energy_coda,
        "transmissivity": transmissivity,
        "k": k_aligned,
        "dvv": dvv_aligned,
        "qinv": q_aligned,
        "event_index": event_index,
        "coda_rows": len(k),
        "q_rows": len(q),
    }


def construct_frame(sample: str, raw: dict, stress_scale: float, strain_scale: float) -> pd.DataFrame:
    n = len(raw["strain"])
    event = raw["event_index"]
    strain_rel = (raw["strain"] - raw["strain"][0]) / strain_scale
    stress_rel = (raw["stress"] - raw["stress"][0]) / stress_scale
    ds = np.diff(strain_rel, prepend=strain_rel[0])
    dt = np.diff(stress_rel, prepend=stress_rel[0])
    arc = np.cumsum(np.hypot(ds, dt))
    direct = np.hypot(strain_rel - strain_rel[0], stress_rel - stress_rel[0])
    rab = arc - direct

    t_rel = baseline_relative(raw["transmissivity"], "ratio")
    et_rel = baseline_relative(raw["energy"], "ratio")
    ec_rel = baseline_relative(raw["energy_coda"], "ratio")
    dvv_rel = baseline_relative(raw["dvv"], "positive")
    k_conn_rel = baseline_relative(raw["k"], "inverse")

    child_t = scale_02(raw["transmissivity"], event, True)
    child_et = scale_02(raw["energy"], event, True)
    child_ec = scale_02(raw["energy_coda"], event, True)
    child_dvv = scale_02(raw["dvv"], event, True)
    child_k = scale_02(raw["k"], event, False)
    child_matrix = np.column_stack([child_t, child_et, child_ec, child_dvv, child_k])
    cq = np.nanmedian(child_matrix, axis=1)

    rab_ref = rab[: event + 1]
    rab_hi = float(np.nanpercentile(rab_ref, 95))
    rab_display = np.clip(2 * rab / max(rab_hi, 1e-12), 0, 2.5)

    frame = pd.DataFrame({
        "sample": sample,
        "split": CONFIG[sample]["split"],
        "pressure_mpa": CONFIG[sample]["pressure_mpa"],
        "pulse_index": np.arange(n),
        "seconds_approx": np.arange(n) * 10.0,
        "relative_pulse": np.arange(n) - event,
        "relative_seconds_approx": (np.arange(n) - event) * 10.0,
        "parent_ara": 2 * np.arange(n) / max(event, 1),
        "strain": raw["strain"],
        "stress_mpa": raw["stress"],
        "stress_norm_peak": raw["stress"] / max(float(raw["stress"][event]), 1e-12),
        "strain_rel": strain_rel,
        "stress_rel": stress_rel,
        "mechanical_arc": arc,
        "mechanical_direct": direct,
        "rab_mech": rab,
        "rab_display_02": rab_display,
        "transmissivity": raw["transmissivity"],
        "energy_total": raw["energy"],
        "energy_coda": raw["energy_coda"],
        "dvv_cumulative": raw["dvv"],
        "decorrelation_k": raw["k"],
        "qinv": raw["qinv"],
        "t_rel": t_rel,
        "et_rel": et_rel,
        "ec_rel": ec_rel,
        "dvv_rel": dvv_rel,
        "k_conn_rel": k_conn_rel,
        "child_T_02": child_t,
        "child_ET_02": child_et,
        "child_EC_02": child_ec,
        "child_DVV_02": child_dvv,
        "child_K_02": child_k,
        "connection_quality_02": cq,
        "is_failure": np.arange(n) == event,
        "remaining_fraction": np.where(np.arange(n) <= event, 1 - np.arange(n) / max(event, 1), np.nan),
    })
    for col in ["strain_rel", "stress_rel", "rab_mech", *ACOUSTIC_LEVELS]:
        frame[f"{col}_slope5"] = trailing_slope(frame[col].to_numpy())
    return frame


def child_landmarks(sample: str, raw: dict) -> list[dict]:
    event = raw["event_index"]
    specs = [
        ("Transmissivity T", raw["transmissivity"], "max"),
        ("Full-wave energy E_T", raw["energy"], "max"),
        ("Coda energy E_C", raw["energy_coda"], "max"),
        ("Cumulative velocity dv/v", raw["dvv"], "max"),
        ("Decorrelation K", raw["k"], "min"),
    ]
    rows = []
    for name, values, direction in specs:
        valid = np.flatnonzero(np.isfinite(values[: event + 1]))
        if direction == "max":
            idx = int(valid[np.argmax(values[valid])])
        else:
            idx = int(valid[np.argmin(values[valid])])
        rows.append({
            "sample": sample,
            "split": CONFIG[sample]["split"],
            "pressure_mpa": CONFIG[sample]["pressure_mpa"],
            "child_metric": name,
            "landmark_kind": direction,
            "landmark_index": idx,
            "landmark_parent_ara": 2 * idx / max(event, 1),
            "lead_pulses": event - idx,
            "lead_seconds_approx": (event - idx) * 10,
            "before_failure": bool(idx < event),
        })
    return rows


def forecast_eligible(all_points: pd.DataFrame) -> pd.DataFrame:
    needed = [
        "remaining_fraction", "strain_rel_slope5", "stress_rel_slope5",
        "rab_mech_slope5", *ACOUSTIC_LEVELS, *ACOUSTIC_SLOPES,
    ]
    frame = all_points[all_points["remaining_fraction"].notna()].copy()
    frame = frame[np.isfinite(frame[needed]).all(axis=1)].copy()
    return frame.reset_index(drop=True)


def fit_all_models(frame: pd.DataFrame, train_mask: pd.Series, test_mask: pd.Series, scope: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    work = add_connection_index(frame, train_mask)
    train = work.loc[train_mask].copy()
    test = work.loc[test_mask].copy()
    metric_rows = []
    predictions = test[["sample", "pressure_mpa", "pulse_index", "parent_ara", "remaining_fraction", "rab_mech", "connection_index_causal"]].copy()
    fitted = {}
    for model_name, features in MODEL_FEATURES.items():
        model = fit_ridge(train, features)
        fitted[model_name] = model
        pred = predict_ridge(model, test)
        predictions[model_name] = pred
        mae, r2 = metrics(test, pred)
        metric_rows.append({"scope": scope, "sample": "Combined", "model": model_name, "mae": mae, "r2": r2, "rows": len(test)})
        for sample, part in test.groupby("sample"):
            p = predict_ridge(model, part)
            sm_mae, sm_r2 = metrics(part, p)
            metric_rows.append({"scope": scope, "sample": sample, "model": model_name, "mae": sm_mae, "r2": sm_r2, "rows": len(part)})
    return pd.DataFrame(metric_rows), predictions, fitted


def shifted_frame(frame: pd.DataFrame, rng: np.random.Generator, reverse: bool = False) -> pd.DataFrame:
    out = frame.copy()
    for sample, idx in out.groupby("sample", sort=False).groups.items():
        loc = np.asarray(list(idx), dtype=int)
        n = len(loc)
        if reverse:
            order = np.arange(n - 1, -1, -1)
        else:
            low = min(10, max(1, n // 4))
            offset = int(rng.integers(low, max(low + 1, n - low))) if n > 2 * low else max(1, n // 2)
            order = np.roll(np.arange(n), offset)
        for col in ACOUSTIC_LEVELS:
            out.loc[loc, col] = out.loc[loc[order], col].to_numpy()
        for col in ACOUSTIC_LEVELS:
            out.loc[loc, f"{col}_slope5"] = trailing_slope(out.loc[loc, col].to_numpy())
    out = out[np.isfinite(out[[*ACOUSTIC_LEVELS, *ACOUSTIC_SLOPES]]).all(axis=1)].copy().reset_index(drop=True)
    return out


def null_distribution(frame: pd.DataFrame, replicates: int = 1000) -> tuple[pd.DataFrame, float, float]:
    # Recomputed five-pulse slopes make the first five rows of every shifted
    # specimen unavailable. Use that exact common support for the true and
    # reversed comparisons as well, so chronology is not confounded by row
    # coverage.
    common = frame[frame.groupby("sample").cumcount() >= 5].copy().reset_index(drop=True)
    common_train = common["split"].eq("Development")
    common_test = common["split"].eq("Holdout")
    common = add_connection_index(common, common_train)
    true_model = fit_ridge(common.loc[common_train], MODEL_FEATURES["Gated interaction"])
    true_pred = predict_ridge(true_model, common.loc[common_test])
    true_common_mae, _ = metrics(common.loc[common_test], true_pred)

    rng = np.random.default_rng(465)
    rows = []
    for rep in range(replicates):
        shifted = shifted_frame(frame, rng)
        train_mask = shifted["split"].eq("Development")
        test_mask = shifted["split"].eq("Holdout")
        shifted = add_connection_index(shifted, train_mask)
        model = fit_ridge(shifted.loc[train_mask], MODEL_FEATURES["Gated interaction"])
        pred = predict_ridge(model, shifted.loc[test_mask])
        mae, _ = metrics(shifted.loc[test_mask], pred)
        rows.append({"replicate": rep + 1, "gated_mae": mae})

    reversed_data = shifted_frame(frame, np.random.default_rng(1), reverse=True)
    train_mask = reversed_data["split"].eq("Development")
    test_mask = reversed_data["split"].eq("Holdout")
    reversed_data = add_connection_index(reversed_data, train_mask)
    model = fit_ridge(reversed_data.loc[train_mask], MODEL_FEATURES["Gated interaction"])
    pred = predict_ridge(model, reversed_data.loc[test_mask])
    reverse_mae, _ = metrics(reversed_data.loc[test_mask], pred)
    return pd.DataFrame(rows), reverse_mae, true_common_mae


def loso_tests(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for sample in CONFIG:
        train_mask = frame["sample"].ne(sample)
        test_mask = frame["sample"].eq(sample)
        work = add_connection_index(frame, train_mask)
        train = work.loc[train_mask]
        test = work.loc[test_mask]
        scores = {}
        for model_name in ["Mechanical state", "Additive", "Gated interaction"]:
            model = fit_ridge(train, MODEL_FEATURES[model_name])
            pred = predict_ridge(model, test)
            mae, r2 = metrics(test, pred)
            scores[model_name] = (mae, r2)
        base = scores["Mechanical state"][0]
        for model_name, (mae, r2) in scores.items():
            rows.append({
                "sample": sample,
                "pressure_mpa": CONFIG[sample]["pressure_mpa"],
                "original_split": CONFIG[sample]["split"],
                "model": model_name,
                "mae": mae,
                "r2": r2,
                "mae_gain_vs_mechanical": (base - mae) / base if model_name != "Mechanical state" else 0.0,
            })
    return pd.DataFrame(rows)


def ablation_tests(frame: pd.DataFrame) -> pd.DataFrame:
    train_mask = frame["split"].eq("Development")
    test_mask = frame["split"].eq("Holdout")
    base_features = MODEL_FEATURES["Mechanical state"]
    base_model = fit_ridge(frame.loc[train_mask], base_features)
    base_pred = predict_ridge(base_model, frame.loc[test_mask])
    base_mae, _ = metrics(frame.loc[test_mask], base_pred)
    rows = []
    labels = {
        "t_rel": "Transmissivity T",
        "et_rel": "Full-wave energy E_T",
        "ec_rel": "Coda energy E_C",
        "dvv_rel": "Cumulative velocity dv/v",
        "k_conn_rel": "Inverse decorrelation 1-K",
    }
    for col, label in labels.items():
        features = [*base_features, col, f"{col}_slope5"]
        model = fit_ridge(frame.loc[train_mask], features)
        pred = predict_ridge(model, frame.loc[test_mask])
        mae, r2 = metrics(frame.loc[test_mask], pred)
        rows.append({"child_metric": label, "mae": mae, "r2": r2, "mae_gain_vs_mechanical": (base_mae - mae) / base_mae})
    return pd.DataFrame(rows)


def population_curves(all_points: pd.DataFrame) -> pd.DataFrame:
    metric_map = {
        "stress_norm_peak": "Parent stress / peak",
        "rab_display_02": "Mechanical R_AB (display 0–2)",
        "connection_quality_02": "Connection quality C_Q",
        "child_T_02": "Transmissivity T child",
        "child_ET_02": "Full-wave energy E_T child",
        "child_EC_02": "Coda energy E_C child",
        "child_DVV_02": "Velocity dv/v child",
        "child_K_02": "Inverse decorrelation child",
    }
    grid = np.round(np.linspace(0, 2.25, 91), 4)
    rows = []
    for split in ["Development", "Holdout", "All"]:
        subset = all_points if split == "All" else all_points[all_points["split"].eq(split)]
        for metric, label in metric_map.items():
            curves = []
            for _, part in subset.groupby("sample"):
                x = part["parent_ara"].to_numpy(float)
                y = part[metric].to_numpy(float)
                ok = np.isfinite(x) & np.isfinite(y)
                vals = np.interp(grid, x[ok], y[ok])
                vals[(grid < x[ok].min()) | (grid > x[ok].max())] = np.nan
                curves.append(vals)
            arr = np.vstack(curves)
            for j, x in enumerate(grid):
                finite = arr[:, j][np.isfinite(arr[:, j])]
                if len(finite):
                    rows.append({
                        "split": split, "metric": label, "parent_ara": x,
                        "q25": float(np.percentile(finite, 25)),
                        "median": float(np.median(finite)),
                        "q75": float(np.percentile(finite, 75)),
                        "specimens": len(finite),
                    })
    return pd.DataFrame(rows)


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    raw = {sample: load_base_sample(sample) for sample in CONFIG}
    dev = [s for s in CONFIG if CONFIG[s]["split"] == "Development"]
    stress_scale = float(np.median([raw[s]["stress"][raw[s]["event_index"]] for s in dev]))
    strain_scale = float(np.median([raw[s]["strain"][raw[s]["event_index"]] - raw[s]["strain"][0] for s in dev]))

    frames = []
    quality_rows = []
    landmark_rows = []
    for sample in CONFIG:
        r = raw[sample]
        frame = construct_frame(sample, r, stress_scale, strain_scale)
        frames.append(frame)
        landmark_rows.extend(child_landmarks(sample, r))
        quality_rows.append({
            "sample": sample,
            "split": CONFIG[sample]["split"],
            "pressure_mpa": CONFIG[sample]["pressure_mpa"],
            "pulse_rows": len(r["strain"]),
            "event_index": r["event_index"],
            "pre_failure_pulses": r["event_index"] + 1,
            "post_failure_pulses": len(r["strain"]) - r["event_index"] - 1,
            "coda_rows": r["coda_rows"],
            "coda_aligned_pre_failure": int(np.isfinite(r["k"][: r["event_index"] + 1]).sum()),
            "q_rows": r["q_rows"],
            "finite_primary_rows": int(np.isfinite(np.column_stack([r["strain"], r["stress"], r["energy"], r["energy_coda"], r["transmissivity"]])).all(axis=1).sum()),
            "strain_nonincreasing_steps": int((np.diff(r["strain"]) <= 0).sum()),
            "peak_stress_mpa": float(r["stress"][r["event_index"]]),
            "failure_strain": float(r["strain"][r["event_index"]]),
        })

    all_points = pd.concat(frames, ignore_index=True)
    forecast = forecast_eligible(all_points)
    train_mask = forecast["split"].eq("Development")
    test_mask = forecast["split"].eq("Holdout")
    forecast = add_connection_index(forecast, train_mask)

    model_metrics, predictions, _ = fit_all_models(forecast, train_mask, test_mask, "Frozen holdout")
    null, reverse_mae, chronology_true_mae = null_distribution(forecast, 1000)
    loso = loso_tests(forecast)
    ablations = ablation_tests(forecast)
    landmarks = pd.DataFrame(landmark_rows)
    quality = pd.DataFrame(quality_rows)
    curves = population_curves(all_points)
    windows = all_points[(all_points["split"].eq("Holdout")) & all_points["relative_pulse"].between(-20, 10)].copy()

    # Metrics and gates.
    combined = model_metrics[model_metrics["sample"].eq("Combined")].set_index("model")
    state_mae = float(combined.loc["Mechanical state", "mae"])
    gated_mae = float(combined.loc["Gated interaction", "mae"])
    gated_gain = (state_mae - gated_mae) / state_mae
    state_r2 = float(combined.loc["Mechanical state", "r2"])
    gated_r2 = float(combined.loc["Gated interaction", "r2"])
    per_sample = model_metrics[model_metrics["sample"].isin(["RF614", "RF615"])].pivot(index="sample", columns="model", values="mae")
    turns = landmarks.groupby("sample")["before_failure"].sum()
    null_q025 = float(null["gated_mae"].quantile(0.025))
    null_q975 = float(null["gated_mae"].quantile(0.975))
    null_p_better = float((1 + (null["gated_mae"] <= chronology_true_mae).sum()) / (len(null) + 1))
    loso_wide = loso.pivot(index="sample", columns="model", values="mae_gain_vs_mechanical")
    additive_loso_wins = int((loso_wide["Additive"] > 0).sum())
    gated_loso_wins = int((loso_wide["Gated interaction"] > 0).sum())
    gates = {
        "G1": bool(all(turns.get(s, 0) >= 4 for s in ["RF614", "RF615"])),
        "G2": bool(gated_gain >= 0.05 and gated_r2 >= state_r2),
        "G3": bool(all(per_sample.loc[s, "Gated interaction"] < per_sample.loc[s, "Mechanical state"] for s in ["RF614", "RF615"])),
        "G4": bool(chronology_true_mae < null_q025),
        "G5": bool(chronology_true_mae < reverse_mae),
        "G6": bool(max(additive_loso_wins, gated_loso_wins) >= 6),
    }

    result = {
        "title": "T465 historical mechanical relation × active connection response",
        "stress_scale_development_median": stress_scale,
        "strain_scale_development_median": strain_scale,
        "specimens": len(CONFIG),
        "development_specimens": len(dev),
        "holdout_specimens": 2,
        "total_pulse_rows": int(len(all_points)),
        "forecast_rows": int(len(forecast)),
        "holdout_forecast_rows": int(test_mask.sum()),
        "state_mae": state_mae,
        "gated_mae": gated_mae,
        "gated_gain_vs_state": gated_gain,
        "state_r2": state_r2,
        "gated_r2": gated_r2,
        "chronology_common_support_gated_mae": chronology_true_mae,
        "reverse_gated_mae": reverse_mae,
        "null_q025": null_q025,
        "null_q975": null_q975,
        "null_empirical_better_p": null_p_better,
        "additive_loso_wins": additive_loso_wins,
        "gated_loso_wins": gated_loso_wins,
        "gates": gates,
        "gates_passed": int(sum(gates.values())),
    }

    all_points.to_csv(RESULTS / "T465_ALL_POINTS.csv", index=False)
    forecast.to_csv(RESULTS / "T465_FORECAST_ROWS.csv", index=False)
    quality.to_csv(RESULTS / "T465_DATA_QUALITY.csv", index=False)
    landmarks.to_csv(RESULTS / "T465_CHILD_LANDMARKS.csv", index=False)
    curves.to_csv(RESULTS / "T465_POPULATION_CURVES.csv", index=False)
    windows.to_csv(RESULTS / "T465_HOLDOUT_WINDOWS.csv", index=False)
    model_metrics.to_csv(RESULTS / "T465_MODEL_METRICS.csv", index=False)
    predictions.to_csv(RESULTS / "T465_HOLDOUT_PREDICTIONS.csv", index=False)
    null.to_csv(RESULTS / "T465_CHRONOLOGY_NULL.csv", index=False)
    loso.to_csv(RESULTS / "T465_LOSO_TRANSFER.csv", index=False)
    ablations.to_csv(RESULTS / "T465_CHILD_ABLATIONS.csv", index=False)
    (RESULTS / "T465_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
