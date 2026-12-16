"""T456: spatial XYZ completion and candidate time-facing W for polar motion.

FROZEN_PROTOCOL.md predates the first execution of this program.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
T455 = ROOT.parent / "T455_two_clock_polar_motion"
EOP_DAILY = T455 / "results" / "T455_DAILY_IERS_1984_NOW.csv"
EAM_ROOT = ROOT / "source" / "esm_gfz"

SCALES = (7, 30, 90)
HORIZONS = (1, 2, 4)
PERIODS = {"annual": 365.2422, "semiannual": 182.6211, "chandler": 433.0}
ARCSEC_TO_RAD = np.pi / (180.0 * 3600.0)
RIDGE_ALPHA = 1.0
RNG = np.random.default_rng(456)
N_BOOT = 1000

CLOCK_FEATURES = ["lod", "lod_lag1", "lod_lag2", "lod_slope", "u_clock"]
DIARA_FEATURES = [
    "pole_amount_ara",
    "pole_traversal_ara",
    "pole_log_ratio",
    "pole_turn_rad",
    "pole_displacement",
]
Z_FEATURES = ["z_deflection_ppt"]
W_FEATURES = ["w_sin", "w_cos"]
MODEL_FEATURES = {
    "clock_only": CLOCK_FEATURES,
    "clock_diara": CLOCK_FEATURES + DIARA_FEATURES,
    "clock_diara_z": CLOCK_FEATURES + DIARA_FEATURES + Z_FEATURES,
    "clock_diara_w": CLOCK_FEATURES + DIARA_FEATURES + W_FEATURES,
    "clock_diara_zw": CLOCK_FEATURES + DIARA_FEATURES + Z_FEATURES + W_FEATURES,
}


@dataclass
class RidgeModel:
    features: list[str]
    mean: np.ndarray
    std: np.ndarray
    intercept: float
    coef: np.ndarray

    def predict(self, frame: pd.DataFrame) -> np.ndarray:
        x = frame[self.features].to_numpy(float)
        return self.intercept + ((x - self.mean) / self.std) @ self.coef


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def wrap_pi(values: np.ndarray | pd.Series) -> np.ndarray:
    values = np.asarray(values, float)
    return (values + np.pi) % (2 * np.pi) - np.pi


def split_dates(date: pd.Series) -> pd.Series:
    date = pd.to_datetime(date)
    out = pd.Series(index=date.index, dtype="object")
    out[date <= pd.Timestamp("2008-12-31")] = "development"
    out[date.between(pd.Timestamp("2009-01-01"), pd.Timestamp("2016-12-31"))] = "validation"
    out[date >= pd.Timestamp("2017-01-01")] = "holdout"
    return out


def harmonic_design(t_days: np.ndarray) -> tuple[np.ndarray, list[str], dict[str, slice]]:
    t_years = t_days / 365.2422
    cols = [np.ones_like(t_years), t_years]
    names = ["intercept", "linear_trend"]
    groups: dict[str, slice] = {"trend": slice(0, 2)}
    start = 2
    for name, period in PERIODS.items():
        phase = 2 * np.pi * t_days / period
        cols.extend([np.sin(phase), np.cos(phase)])
        names.extend([f"{name}_sin", f"{name}_cos"])
        groups[name] = slice(start, start + 2)
        start += 2
    return np.column_stack(cols), names, groups


def fit_harmonic(frame: pd.DataFrame, target: str) -> dict:
    t_days = (frame.date - frame.date.iloc[0]).dt.days.to_numpy(float)
    design, names, groups = harmonic_design(t_days)
    dev = frame.date.le("2008-12-31").to_numpy()
    beta, *_ = np.linalg.lstsq(design[dev], frame.loc[dev, target].to_numpy(float), rcond=None)
    components = {name: design[:, section] @ beta[section] for name, section in groups.items()}
    fitted = sum(components.values())
    return {
        "beta": beta,
        "names": names,
        "groups": groups,
        "components": components,
        "fitted": fitted,
        "residual": frame[target].to_numpy(float) - fitted,
    }


def build_daily_geometry() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    daily = pd.read_csv(EOP_DAILY, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    x_fit = fit_harmonic(daily, "pole_x")
    y_fit = fit_harmonic(daily, "pole_y")
    lod_fit = fit_harmonic(daily, "lod")

    daily["x_rad"] = daily.pole_x * ARCSEC_TO_RAD
    daily["y_rad"] = daily.pole_y * ARCSEC_TO_RAD
    daily["z_space"] = np.sqrt(np.maximum(1 - daily.x_rad**2 - daily.y_rad**2, 0))
    daily["z_deflection_ppt"] = (1 - daily.z_space) * 1e12

    for axis, fitted in [("x", x_fit), ("y", y_fit)]:
        daily[f"{axis}_fitted"] = fitted["fitted"]
        daily[f"{axis}_residual"] = fitted["residual"]
        for name, values in fitted["components"].items():
            daily[f"{axis}_{name}"] = values
    daily["lod_fitted"] = lod_fit["fitted"]
    daily["lod_residual"] = lod_fit["residual"]

    observed_centered = (
        daily.pole_x.to_numpy(float) - x_fit["components"]["trend"]
    ) + 1j * (daily.pole_y.to_numpy(float) - y_fit["components"]["trend"])
    carrier = sum(x_fit["components"][name] for name in PERIODS) + 1j * sum(
        y_fit["components"][name] for name in PERIODS
    )
    daily["carrier_x"] = carrier.real
    daily["carrier_y"] = carrier.imag
    daily["carrier_amplitude"] = np.abs(carrier)
    dev_threshold = float(np.quantile(daily.loc[daily.date.le("2008-12-31"), "carrier_amplitude"], 0.05))
    stable = daily.carrier_amplitude.ge(dev_threshold).to_numpy()
    raw_phase_difference = np.angle(observed_centered) - np.angle(carrier)
    w_phase = wrap_pi(raw_phase_difference)
    # The wrapped coordinate is the frozen 0-2 test input.  The unwrapped
    # companion is descriptive only: it makes long phase drift and full slips
    # visible without changing any forecast or gate.
    w_unwrapped = np.unwrap(raw_phase_difference)
    w_phase[~stable] = np.nan
    w_unwrapped[~stable] = np.nan
    daily["w_phase_rad"] = w_phase
    daily["w_unwrapped_rad"] = w_unwrapped
    daily["w_unwrapped_cycles"] = w_unwrapped / (2 * np.pi)
    daily["w_ara"] = 1 + w_phase / np.pi
    daily["w_sin"] = np.sin(w_phase)
    daily["w_cos"] = np.cos(w_phase)
    daily["w_annual_equiv_days"] = w_phase * PERIODS["annual"] / (2 * np.pi)
    daily["split"] = split_dates(daily.date)

    energy_rows: list[dict] = []
    carrier_quality: dict[str, float] = {}
    for split in ("development", "validation", "holdout"):
        mask = daily.split.eq(split).to_numpy()
        component_energy: dict[str, float] = {}
        for name in ["trend", *PERIODS.keys()]:
            c = x_fit["components"][name][mask] + 1j * y_fit["components"][name][mask]
            component_energy[name] = float(np.sum(np.abs(c) ** 2))
        residual = x_fit["residual"][mask] + 1j * y_fit["residual"][mask]
        component_energy["residual"] = float(np.sum(np.abs(residual) ** 2))
        total = sum(component_energy.values())
        for name, value in component_energy.items():
            energy_rows.append(
                {
                    "split": split,
                    "component": name,
                    "energy": value,
                    "energy_share": value / total if total else np.nan,
                }
            )
        actual_x = daily.loc[mask, "pole_x"].to_numpy(float)
        actual_y = daily.loc[mask, "pole_y"].to_numpy(float)
        sse = np.sum((actual_x - x_fit["fitted"][mask]) ** 2 + (actual_y - y_fit["fitted"][mask]) ** 2)
        sst = np.sum((actual_x - actual_x.mean()) ** 2 + (actual_y - actual_y.mean()) ** 2)
        carrier_quality[split] = float(1 - sse / sst) if sst else np.nan

    coefficient_rows = []
    for target, fitted in [("pole_x", x_fit), ("pole_y", y_fit), ("lod", lod_fit)]:
        for name, value in zip(fitted["names"], fitted["beta"]):
            coefficient_rows.append({"target": target, "term": name, "coefficient": float(value)})
    coefficients = pd.DataFrame(coefficient_rows)
    metadata = {
        "carrier_amplitude_threshold": dev_threshold,
        "carrier_joint_r2": carrier_quality,
    }
    return daily, pd.DataFrame(energy_rows), {"coefficients": coefficients, "metadata": metadata}


def build_scale(daily: pd.DataFrame, scale: int) -> pd.DataFrame:
    origin = pd.Timestamp("1984-01-01")
    work = daily.copy()
    work["window_id"] = ((work.date - origin).dt.days // scale).astype(int)
    work["w_valid"] = work.w_phase_rad.notna().astype(int)
    grouped = work.groupby("window_id", sort=True)
    out = grouped.agg(
        start_date=("date", "min"),
        end_date=("date", "max"),
        n_days=("date", "size"),
        lod=("lod", "mean"),
        pole_x=("pole_x", "mean"),
        pole_y=("pole_y", "mean"),
        z_space=("z_space", "mean"),
        z_deflection_ppt=("z_deflection_ppt", "mean"),
        w_sin_mean=("w_sin", "mean"),
        w_cos_mean=("w_cos", "mean"),
        w_valid_days=("w_valid", "sum"),
        carrier_x=("carrier_x", "mean"),
        carrier_y=("carrier_y", "mean"),
    ).reset_index()
    out = out[out.n_days.eq(scale) & out.w_valid_days.ge(max(1, int(np.ceil(0.8 * scale))))].copy()
    out["scale_days"] = scale
    out["w_phase_rad"] = np.arctan2(out.w_sin_mean, out.w_cos_mean)
    out["w_ara"] = 1 + out.w_phase_rad / np.pi
    out["w_sin"] = np.sin(out.w_phase_rad)
    out["w_cos"] = np.cos(out.w_phase_rad)
    out["w_annual_equiv_days"] = out.w_phase_rad * PERIODS["annual"] / (2 * np.pi)

    out["s_clock"] = (86400 + out.lod) / 86400
    out["u_clock"] = np.log(out.s_clock)
    out["clock_ara"] = 2 * out.s_clock / (1 + out.s_clock)
    out["lod_lag1"] = out.lod.shift(1)
    out["lod_lag2"] = out.lod.shift(2)
    out["lod_slope"] = out.lod - out.lod_lag1
    out["dpx"] = out.pole_x.diff()
    out["dpy"] = out.pole_y.diff()
    out["pole_displacement"] = np.hypot(out.dpx, out.dpy)
    out["pole_heading"] = np.arctan2(out.dpy, out.dpx)
    eps = 1e-15
    out["pole_log_ratio"] = np.log(
        np.maximum(out.pole_displacement, eps) / np.maximum(out.pole_displacement.shift(1), eps)
    )
    out["pole_amount_ara"] = 1 + np.tanh(out.pole_log_ratio / 2)
    out["pole_turn_rad"] = wrap_pi(out.pole_heading - out.pole_heading.shift(1))
    out["pole_traversal_ara"] = 1 + out.pole_turn_rad / np.pi
    return out.reset_index(drop=True)


def fit_ridge(frame: pd.DataFrame, features: list[str], target: str, alpha: float = RIDGE_ALPHA) -> RidgeModel:
    x = frame[features].to_numpy(float)
    y = frame[target].to_numpy(float)
    mean = x.mean(axis=0)
    std = x.std(axis=0, ddof=0)
    std[std < 1e-15] = 1.0
    xs = (x - mean) / std
    intercept = float(y.mean())
    coef = np.linalg.solve(xs.T @ xs + alpha * np.eye(xs.shape[1]), xs.T @ (y - intercept))
    return RidgeModel(features, mean, std, intercept, coef)


def metrics(actual: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    error = pred - actual
    denom = np.sum((actual - actual.mean()) ** 2)
    return {
        "n": int(len(actual)),
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "bias": float(np.mean(error)),
        "r2": float(1 - np.sum(error**2) / denom) if denom else np.nan,
    }


def block_bootstrap_gain(gain: np.ndarray, block: int) -> dict[str, float]:
    blocks = [gain[i : i + block] for i in range(0, len(gain), block)]
    draws = []
    for _ in range(N_BOOT):
        chosen = RNG.integers(0, len(blocks), len(blocks))
        sample = np.concatenate([blocks[i] for i in chosen])[: len(gain)]
        draws.append(float(np.mean(sample)))
    draws = np.asarray(draws)
    return {
        "ci_low": float(np.quantile(draws, 0.025)),
        "ci_high": float(np.quantile(draws, 0.975)),
        "p_gain_positive": float(np.mean(draws > 0)),
    }


def run_forecasts(scales: dict[int, pd.DataFrame]):
    metric_rows: list[dict] = []
    ledgers: list[pd.DataFrame] = []
    bootstrap_rows: list[dict] = []
    model_store: dict[tuple[int, int, str], RidgeModel] = {}
    for scale, base in scales.items():
        for horizon in HORIZONS:
            frame = base.copy()
            frame["target_lod"] = frame.lod.shift(-horizon)
            frame["target_end_date"] = frame.end_date.shift(-horizon)
            frame["split"] = split_dates(frame.target_end_date)
            required = sorted(set(sum(MODEL_FEATURES.values(), []) + ["target_lod"]))
            frame = frame.dropna(subset=required).reset_index(drop=True)
            dev = frame[frame.split.eq("development")]
            ledger = frame[
                ["end_date", "target_end_date", "split", "scale_days", "lod", "target_lod", "w_ara", "w_phase_rad"]
            ].copy()
            ledger["horizon_windows"] = horizon
            ledger["pred_persistence"] = frame.lod.to_numpy(float)
            for name, features in MODEL_FEATURES.items():
                model = fit_ridge(dev, features, "target_lod")
                model_store[(scale, horizon, name)] = model
                ledger[f"pred_{name}"] = model.predict(frame)
            for split in ("development", "validation", "holdout"):
                mask = ledger.split.eq(split)
                actual = ledger.loc[mask, "target_lod"].to_numpy(float)
                for name in ["persistence", *MODEL_FEATURES]:
                    row = metrics(actual, ledger.loc[mask, f"pred_{name}"].to_numpy(float))
                    row.update(
                        {
                            "scale_days": scale,
                            "horizon_windows": horizon,
                            "horizon_days": horizon * scale,
                            "split": split,
                            "model": name,
                        }
                    )
                    metric_rows.append(row)
            if horizon == 4:
                hold = ledger[ledger.split.eq("holdout")]
                actual = hold.target_lod.to_numpy(float)
                baseline_error = np.abs(hold.pred_clock_diara.to_numpy(float) - actual)
                for name in ["clock_diara_z", "clock_diara_w", "clock_diara_zw"]:
                    gain = baseline_error - np.abs(hold[f"pred_{name}"].to_numpy(float) - actual)
                    boot = block_bootstrap_gain(gain, max(1, round(365 / scale)))
                    bootstrap_rows.append(
                        {
                            "scale_days": scale,
                            "model": name,
                            "mean_mae_gain_seconds": float(gain.mean()),
                            **boot,
                            "n": len(gain),
                        }
                    )
            ledgers.append(ledger)
    return pd.DataFrame(metric_rows), pd.concat(ledgers, ignore_index=True), pd.DataFrame(bootstrap_rows), model_store


def transform_w(base: pd.DataFrame, control: str, scale: int) -> pd.DataFrame:
    result = base.copy()
    phase = result.w_phase_rad.to_numpy(float).copy()
    if control == "live_w":
        pass
    elif control == "shift_365d":
        phase = pd.Series(phase).shift(round(PERIODS["annual"] / scale)).to_numpy()
    elif control == "shift_half_cycle":
        phase = pd.Series(phase).shift(round((PERIODS["annual"] / 2) / scale)).to_numpy()
    elif control == "reversed_chronology":
        phase = phase[::-1]
    elif control == "reflected_w":
        phase = -phase
    elif control == "year_blocks_permuted":
        years = result.end_date.dt.year.to_numpy()
        unique = list(dict.fromkeys(years.tolist()))
        shuffled = unique.copy()
        np.random.default_rng(456 + scale).shuffle(shuffled)
        blocks = [phase[years == year] for year in shuffled]
        phase = np.concatenate(blocks)[: len(phase)]
    else:
        raise ValueError(control)
    result["w_phase_rad"] = phase
    result["w_ara"] = 1 + phase / np.pi
    result["w_sin"] = np.sin(phase)
    result["w_cos"] = np.cos(phase)
    return result


def run_w_controls(scales: dict[int, pd.DataFrame]) -> pd.DataFrame:
    rows: list[dict] = []
    controls = [
        "live_w",
        "shift_365d",
        "shift_half_cycle",
        "reversed_chronology",
        "reflected_w",
        "year_blocks_permuted",
    ]
    for scale, base in scales.items():
        for control in controls:
            transformed = transform_w(base, control, scale)
            transformed["target_lod"] = transformed.lod.shift(-4)
            transformed["target_end_date"] = transformed.end_date.shift(-4)
            transformed["split"] = split_dates(transformed.target_end_date)
            features = MODEL_FEATURES["clock_diara_w"]
            transformed = transformed.dropna(subset=features + ["target_lod"]).reset_index(drop=True)
            dev = transformed[transformed.split.eq("development")]
            hold = transformed[transformed.split.eq("holdout")]
            model = fit_ridge(dev, features, "target_lod")
            pred = model.predict(hold)
            row = metrics(hold.target_lod.to_numpy(float), pred)
            row.update({"scale_days": scale, "control": control})
            rows.append(row)
    return pd.DataFrame(rows)


def parse_eam_product(product: str) -> pd.DataFrame:
    columns = [
        "year", "month", "day", "hour", "mjd",
        "mass_x", "mass_y", "mass_z", "motion_x", "motion_y", "motion_z",
    ]
    rows: list[list[float]] = []
    pattern = re.compile(r"^\d{4}\s")
    for path in sorted((EAM_ROOT / product).glob("*.asc")):
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if pattern.match(line):
                    parts = line.split()
                    if len(parts) >= 11:
                        rows.append([float(value) for value in parts[:11]])
    frame = pd.DataFrame(rows, columns=columns)
    frame["date"] = pd.to_datetime(
        {"year": frame.year.astype(int), "month": frame.month.astype(int), "day": frame.day.astype(int)}
    )
    values = columns[5:]
    daily = frame.groupby("date", as_index=False)[values].mean()
    return daily.rename(columns={name: f"{product.lower()}_{name}" for name in values})


def run_physical_attribution(daily: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    products = ["AAM", "OAM", "HAM"]
    merged = daily[
        ["date", "lod_residual", "x_residual", "y_residual"]
    ].copy()
    merged["pole_residual_dx"] = merged.x_residual.diff()
    merged["pole_residual_dy"] = merged.y_residual.diff()
    manifest_rows = []
    for product in products:
        product_frame = parse_eam_product(product)
        merged = merged.merge(product_frame, on="date", how="inner")
        for path in sorted((EAM_ROOT / product).glob("*.asc")):
            manifest_rows.append(
                {"product": product, "file": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)}
            )
    merged = merged.sort_values("date").reset_index(drop=True)
    merged["split"] = split_dates(merged.date)
    targets = ["pole_residual_dx", "pole_residual_dy", "lod_residual"]
    for target in targets:
        for lag in (1, 2, 3):
            merged[f"{target}_lag{lag}"] = merged[target].shift(lag)
    subsystem_features: dict[str, list[str]] = {}
    for product in products:
        base = [f"{product.lower()}_{kind}_{axis}" for kind in ("mass", "motion") for axis in ("x", "y", "z")]
        features = []
        for column in base:
            for lag in (0, 1, 2):
                name = column if lag == 0 else f"{column}_lag{lag}"
                if lag:
                    merged[name] = merged[column].shift(lag)
                features.append(name)
        subsystem_features[product] = features

    rows: list[dict] = []
    for target in targets:
        baseline = [f"{target}_lag{lag}" for lag in (1, 2, 3)]
        candidates = {"baseline": baseline}
        for product in products:
            candidates[product] = baseline + subsystem_features[product]
        candidates["combined"] = baseline + sum(subsystem_features.values(), [])
        required = sorted(set(sum(candidates.values(), []) + [target]))
        frame = merged.dropna(subset=required).copy()
        dev = frame[frame.split.eq("development")]
        for name, features in candidates.items():
            model = fit_ridge(dev, features, target, alpha=10.0)
            for split in ("validation", "holdout"):
                test = frame[frame.split.eq(split)]
                row = metrics(test[target].to_numpy(float), model.predict(test))
                row.update({"target": target, "subsystem": name, "split": split})
                rows.append(row)
    attribution = pd.DataFrame(rows)
    base_mae = attribution[attribution.subsystem.eq("baseline")][["target", "split", "mae"]].rename(
        columns={"mae": "baseline_mae"}
    )
    attribution = attribution.merge(base_mae, on=["target", "split"], how="left")
    attribution["improvement_pct"] = 100 * (attribution.baseline_mae - attribution.mae) / attribution.baseline_mae
    return merged, attribution, pd.DataFrame(manifest_rows)


def create_gates(
    metric_frame: pd.DataFrame,
    controls: pd.DataFrame,
    energy: pd.DataFrame,
    carrier_r2: dict[str, float],
    physical: pd.DataFrame,
) -> pd.DataFrame:
    hold = metric_frame[(metric_frame.split.eq("holdout")) & metric_frame.horizon_windows.eq(4)]
    pivot = hold.pivot(index="scale_days", columns="model", values="mae")
    z_change = 100 * (pivot.clock_diara - pivot.clock_diara_z) / pivot.clock_diara
    w_gain = 100 * (pivot.clock_diara - pivot.clock_diara_w) / pivot.clock_diara
    control_pivot = controls.pivot(index="scale_days", columns="control", values="mae")
    g4_count = int(
        ((control_pivot.live_w < control_pivot.shift_365d) & (control_pivot.live_w < control_pivot.shift_half_cycle)).sum()
    )
    control_improvements = controls.copy()
    baseline_mae = pivot.clock_diara.rename("baseline_mae")
    control_improvements = control_improvements.merge(baseline_mae, left_on="scale_days", right_index=True)
    control_improvements["improvement_pct"] = 100 * (
        control_improvements.baseline_mae - control_improvements.mae
    ) / control_improvements.baseline_mae
    medians = control_improvements.groupby("control").improvement_pct.median()
    g5 = all(medians.live_w > medians[name] for name in ["reversed_chronology", "reflected_w", "year_blocks_permuted"])

    energy_pivot = energy.pivot(index="component", columns="split", values="energy_share")
    named = ["trend", "annual", "semiannual", "chandler"]
    close_components = int((100 * (energy_pivot.loc[named, "validation"] - energy_pivot.loc[named, "holdout"]).abs() <= 10).sum())
    physical_hold = physical[(physical.split.eq("holdout")) & physical.subsystem.ne("baseline")]
    best_physical = float(physical_hold.improvement_pct.max())

    rows = [
        ("G1", "Z alone changes four-window holdout MAE by <0.1% at >=2/3 grains", int((z_change.abs() < 0.1).sum()), ">=2", int((z_change.abs() < 0.1).sum()) >= 2),
        ("G2", "Live W improves four-window holdout MAE at >=2/3 grains", int((w_gain > 0).sum()), ">=2", int((w_gain > 0).sum()) >= 2),
        ("G3", "Median live-W improvement across grains is positive", float(w_gain.median()), ">0%", float(w_gain.median()) > 0),
        ("G4", "Live W beats both 365-day and half-cycle shifts at >=2/3 grains", g4_count, ">=2", g4_count >= 2),
        ("G5", "Live W median beats reversed, reflected and year-permuted controls", float(medians.live_w), "greater than each named control", bool(g5)),
        ("G6", "Development-fitted carrier retains positive joint XY holdout R2", carrier_r2["holdout"], ">0", carrier_r2["holdout"] > 0),
        ("G7", "At least two named energy shares stay within 10 percentage points", close_components, ">=2", close_components >= 2),
        ("G8", "At least one independent EAM subsystem improves holdout residual prediction", best_physical, ">0%", best_physical > 0),
    ]
    return pd.DataFrame(rows, columns=["gate", "statement", "observed", "threshold", "passed"])


def main() -> None:
    daily, energy, harmonic = build_daily_geometry()
    scales = {scale: build_scale(daily, scale) for scale in SCALES}
    scale_frame = pd.concat(scales.values(), ignore_index=True)
    metric_frame, ledger, bootstrap, _ = run_forecasts(scales)
    controls = run_w_controls(scales)
    eam_daily, physical, source_manifest = run_physical_attribution(daily)
    gates = create_gates(metric_frame, controls, energy, harmonic["metadata"]["carrier_joint_r2"], physical)

    hold = metric_frame[(metric_frame.split.eq("holdout")) & metric_frame.horizon_windows.eq(4)]
    pivot = hold.pivot(index="scale_days", columns="model", values="mae")
    w_gain = 100 * (pivot.clock_diara - pivot.clock_diara_w) / pivot.clock_diara
    z_gain = 100 * (pivot.clock_diara - pivot.clock_diara_z) / pivot.clock_diara

    result = {
        "test": "T456",
        "frozen_before_results": True,
        "eop_source": str(EOP_DAILY),
        "eop_source_sha256": sha256(EOP_DAILY),
        "rows": len(daily),
        "start": str(daily.date.min().date()),
        "end": str(daily.date.max().date()),
        "scales_days": list(SCALES),
        "carrier_periods_days": PERIODS,
        "carrier_joint_r2": harmonic["metadata"]["carrier_joint_r2"],
        "carrier_amplitude_threshold": harmonic["metadata"]["carrier_amplitude_threshold"],
        "four_window_live_w_improvement_pct": {str(int(k)): float(v) for k, v in w_gain.items()},
        "four_window_z_improvement_pct": {str(int(k)): float(v) for k, v in z_gain.items()},
        "best_holdout_physical_improvement_pct": float(
            physical[(physical.split.eq("holdout")) & physical.subsystem.ne("baseline")].improvement_pct.max()
        ),
        "gates_passed": int(gates.passed.sum()),
        "gates_total": len(gates),
    }

    daily.to_csv(RESULTS / "T456_DAILY_XYZW.csv", index=False)
    scale_frame.to_csv(RESULTS / "T456_SCALE_WINDOWS.csv", index=False)
    energy.to_csv(RESULTS / "T456_COMPONENT_ENERGY.csv", index=False)
    harmonic["coefficients"].to_csv(RESULTS / "T456_HARMONIC_COEFFICIENTS.csv", index=False)
    metric_frame.to_csv(RESULTS / "T456_FORECAST_METRICS.csv", index=False)
    ledger.to_csv(RESULTS / "T456_FORECAST_LEDGER.csv", index=False)
    bootstrap.to_csv(RESULTS / "T456_BLOCK_BOOTSTRAP.csv", index=False)
    controls.to_csv(RESULTS / "T456_W_FALSE_TIME_CONTROLS.csv", index=False)
    eam_daily.to_csv(RESULTS / "T456_EAM_JOINED_DAILY.csv", index=False)
    physical.to_csv(RESULTS / "T456_PHYSICAL_ATTRIBUTION.csv", index=False)
    source_manifest.to_csv(RESULTS / "T456_EAM_SOURCE_MANIFEST.csv", index=False)
    gates.to_csv(RESULTS / "T456_FROZEN_GATES.csv", index=False)
    (RESULTS / "T456_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(gates.to_string(index=False))


if __name__ == "__main__":
    main()
