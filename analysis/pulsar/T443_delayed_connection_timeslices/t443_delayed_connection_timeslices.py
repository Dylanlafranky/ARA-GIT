from __future__ import annotations

import hashlib
import json
import math
import os
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
T442 = HERE.parent / "T442_ng15_optimal_geometry"
RESULTS = HERE / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
MPL_CACHE = HERE / ".mplcache"
MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CACHE))
sys.path[:0] = [str(HERE / ".pydeps"), str(T442 / ".pydeps")]

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr


SOURCE_DIR = T442 / "source_repo" / "data_release" / "figure_9"
SOURCE_FILES = {
    "SCOS": SOURCE_DIR / "scos_results" / "scos_results_500.feather",
    "MCOS": SOURCE_DIR / "mcos_results" / "mcos_results_500.feather",
}
EXPECTED_HASHES = {
    "SCOS": "ee157327183b538191f0c62977719b37633f0ab984d6fd0b06044f71f2f4b7af",
    "MCOS": "7fc3d9358565168a1f2358d0eed59f8ecb732235bdc00e255a6db0cf75849d92",
}
START_MJD = 53216
ACCIDENTAL_END_MJD = 59072
OFFICIAL_MIN_END_EXCLUSIVE = 55237
RNG = np.random.default_rng(443)

AMOUNTS = ["HD", "MONO", "DIPOLE"]
ERRORS = ["HD_ERR", "MONO_ERR", "DIPOLE_ERR"]
SNRS = ["HD_SNR", "MONO_SNR", "DIPOLE_SNR"]
MEASURES = AMOUNTS + ERRORS + SNRS
QUANTILES = (0.05, 0.25, 0.50, 0.75, 0.95)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_number(value: float | int | np.number | None) -> float | int | None:
    if value is None:
        return None
    value = value.item() if isinstance(value, np.generic) else value
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def json_ready(value):
    if isinstance(value, dict):
        return {str(key): json_ready(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_ready(item) for item in value]
    return clean_number(value)


def load_sources() -> tuple[dict[str, pd.DataFrame], dict]:
    frames: dict[str, pd.DataFrame] = {}
    quality: dict[str, dict] = {}
    for method, path in SOURCE_FILES.items():
        digest = sha256(path)
        if digest != EXPECTED_HASHES[method]:
            raise RuntimeError(f"{method} source hash changed: {digest}")
        frame = pd.read_feather(path)
        frames[method] = frame
        formula_errors = {
            component: float(
                np.max(
                    np.abs(
                        frame[f"{component}_SNR"].to_numpy()
                        - frame[component].to_numpy()
                        / frame[f"{component}_ERR"].to_numpy()
                    )
                )
            )
            for component in AMOUNTS
        }
        group_sizes = frame.groupby(
            ["jobnumber", "start_time", "end_time", "number_of_psrs"]
        ).size()
        quality[method] = {
            "path": path.as_posix(),
            "sha256": digest,
            "rows": int(len(frame)),
            "columns": int(frame.shape[1]),
            "null_cells": int(frame.isna().sum().sum()),
            "exact_duplicate_rows": int(frame.duplicated().sum()),
            "exact_duplicate_rate": float(frame.duplicated().mean()),
            "windows": int(group_sizes.size),
            "posterior_rows_per_window_min": int(group_sizes.min()),
            "posterior_rows_per_window_max": int(group_sizes.max()),
            "nonpositive_error_rows": int((frame[ERRORS] <= 0).any(axis=1).sum()),
            "snr_formula_max_abs_error": formula_errors,
        }
    return frames, quality


def summarize_method(frame: pd.DataFrame, method: str) -> pd.DataFrame:
    group_columns = ["jobnumber", "start_time", "end_time", "number_of_psrs"]
    rows: list[dict] = []
    for keys, group in frame.groupby(group_columns, sort=False):
        jobnumber, start_time, end_time, number_of_psrs = keys
        record = {
            "method": method,
            "jobnumber": int(jobnumber),
            "start_time": int(start_time),
            "end_time": int(end_time),
            "number_of_psrs": int(number_of_psrs),
            "pair_capacity": int(number_of_psrs * (number_of_psrs - 1) // 2),
            "years": float((end_time - start_time) / 365.25),
            "posterior_rows": int(len(group)),
            "HD_p_positive": float((group["HD"] > 0).mean()),
            "HD_SNR_p_gt_1": float((group["HD_SNR"] > 1).mean()),
            "HD_SNR_p_gt_3": float((group["HD_SNR"] > 3).mean()),
        }
        for measure in MEASURES:
            values = group[measure].to_numpy(dtype=float)
            for quantile in QUANTILES:
                record[f"{measure}_q{int(quantile * 100):02d}"] = float(
                    np.quantile(values, quantile)
                )
            record[f"{measure}_mean"] = float(np.mean(values))
            record[f"{measure}_std"] = float(np.std(values, ddof=1))
        rows.append(record)
    result = pd.DataFrame(rows)
    result["branch"] = np.select(
        [
            (result["start_time"] == START_MJD)
            & (result["end_time"] != ACCIDENTAL_END_MJD),
            (result["end_time"] == ACCIDENTAL_END_MJD)
            & (result["start_time"] != START_MJD),
        ],
        ["forward", "reverse"],
        default="excluded_overlap",
    )
    result["official_forward"] = (
        (result["branch"] == "forward")
        & (result["end_time"] > OFFICIAL_MIN_END_EXCLUSIVE)
    )
    return result.sort_values(["method", "branch", "years"]).reset_index(drop=True)


def summary_duplicate_sensitivity(frame: pd.DataFrame) -> dict:
    full = summarize_method(frame, "full")
    unique = summarize_method(frame.drop_duplicates(), "unique")
    joined = full.merge(
        unique,
        on=["jobnumber", "start_time", "end_time", "number_of_psrs"],
        suffixes=("_full", "_unique"),
    )
    output = {}
    for measure in ["HD", "HD_ERR", "HD_SNR"]:
        full_column = f"{measure}_q50_full"
        unique_column = f"{measure}_q50_unique"
        absolute = np.abs(joined[full_column] - joined[unique_column])
        worst_index = int(absolute.idxmax())
        worst_row = joined.loc[worst_index]
        group_mask = np.ones(len(frame), dtype=bool)
        for column in ["jobnumber", "start_time", "end_time", "number_of_psrs"]:
            group_mask &= frame[column].to_numpy() == worst_row[column]
        group_scale = max(
            abs(float(worst_row[full_column])),
            float(frame.loc[group_mask, measure].std()),
            1e-300,
        )
        output[measure] = {
            "max_absolute_median_change": float(absolute.max()),
            "max_change_relative_to_worst_window_scale": float(
                absolute.max() / group_scale
            ),
            "worst_window": {
                column: int(worst_row[column])
                for column in ["jobnumber", "start_time", "end_time", "number_of_psrs"]
            },
            "duplicate_rows_in_worst_window": int(frame.loc[group_mask].duplicated().sum()),
        }
    return output


def ols_predict(x_train: np.ndarray, y_train: np.ndarray, x_test: np.ndarray) -> float:
    beta, *_ = np.linalg.lstsq(x_train, y_train, rcond=None)
    return float(x_test @ beta)


def ridge_predict(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_test: np.ndarray,
    alpha: float = 1.0,
) -> float:
    mean = x_train.mean(axis=0)
    scale = x_train.std(axis=0, ddof=0)
    scale[scale < 1e-12] = 1.0
    z_train = (x_train - mean) / scale
    z_test = (x_test - mean) / scale
    design = np.column_stack([np.ones(len(z_train)), z_train])
    test_design = np.r_[1.0, z_test]
    penalty = np.eye(design.shape[1]) * alpha
    penalty[0, 0] = 0.0
    beta = np.linalg.solve(design.T @ design + penalty, design.T @ y_train)
    return float(test_design @ beta)


def rolling_forecast(
    forward_scos: pd.DataFrame,
    forward_mcos: pd.DataFrame,
    state_permutation: np.ndarray | None = None,
    min_train_transitions: int = 8,
) -> pd.DataFrame:
    scos = forward_scos.sort_values("years").reset_index(drop=True)
    mcos = forward_mcos.sort_values("years").reset_index(drop=True)
    if not np.allclose(scos["years"], mcos["years"], atol=1e-8):
        raise RuntimeError("SCOS and MCOS forward slices do not align")
    y = scos["HD_SNR_q50"].to_numpy()
    target_exposure = (
        scos["number_of_psrs"].to_numpy() * np.sqrt(scos["years"].to_numpy())
    )
    mcos_margin = (
        mcos["HD_SNR_q50"].to_numpy()
        - np.maximum(
            mcos["MONO_SNR_q50"].to_numpy(),
            mcos["DIPOLE_SNR_q50"].to_numpy(),
        )
    )
    state = np.column_stack(
        [
            y[:-1],
            mcos["HD_SNR_q50"].to_numpy()[:-1],
            mcos_margin[:-1],
            scos["HD_q50"].to_numpy()[:-1] * 1e30,
            scos["HD_ERR_q50"].to_numpy()[:-1] * 1e30,
        ]
    )
    if state_permutation is not None:
        state = state[state_permutation]
    rows: list[dict] = []
    transitions = len(y) - 1
    for target_transition in range(min_train_transitions, transitions):
        train_indices = np.arange(target_transition)
        target_index = target_transition + 1
        transition_targets = y[1:]
        exposure_features = np.column_stack(
            [np.ones(transitions), target_exposure[1:]]
        )
        combined_features = np.column_stack([target_exposure[1:], state])
        prediction = {
            "persistence": float(y[target_transition]),
            "exposure": ols_predict(
                exposure_features[train_indices],
                transition_targets[train_indices],
                exposure_features[target_transition],
            ),
            "exposure_plus_state": ridge_predict(
                combined_features[train_indices],
                transition_targets[train_indices],
                combined_features[target_transition],
                alpha=1.0,
            ),
        }
        for model, value in prediction.items():
            rows.append(
                {
                    "target_transition": int(target_transition),
                    "target_slice_index": int(target_index),
                    "target_years": float(scos.loc[target_index, "years"]),
                    "train_transition_count": int(len(train_indices)),
                    "model": model,
                    "actual_HD_SNR": float(y[target_index]),
                    "predicted_HD_SNR": float(value),
                    "error": float(value - y[target_index]),
                    "absolute_error": float(abs(value - y[target_index])),
                }
            )
    return pd.DataFrame(rows)


def earliest_remains_in_final_band(
    frame: pd.DataFrame, median_column: str, low_column: str, high_column: str
) -> dict:
    ordered = frame.sort_values("years").reset_index(drop=True)
    low = float(ordered.iloc[-1][low_column])
    high = float(ordered.iloc[-1][high_column])
    medians = ordered[median_column].to_numpy()
    within = (medians >= low) & (medians <= high)
    for index in range(len(ordered)):
        if bool(np.all(within[index:])):
            return {
                "years": float(ordered.loc[index, "years"]),
                "slice_index": int(index),
                "final_band_low": low,
                "final_band_high": high,
            }
    return {
        "years": None,
        "slice_index": None,
        "final_band_low": low,
        "final_band_high": high,
    }


def fit_exposure_models(frame: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    ordered = frame.sort_values("years").reset_index(drop=True).copy()
    y = ordered["HD_SNR_q50"].to_numpy()
    sqrt_time = np.sqrt(ordered["years"].to_numpy())
    npsr = ordered["number_of_psrs"].to_numpy(dtype=float)
    exposure = npsr * sqrt_time
    models = {
        "sqrt_time": np.column_stack([np.ones(len(y)), sqrt_time]),
        "pulsar_count": np.column_stack([np.ones(len(y)), npsr]),
        "published_exposure_affine": np.column_stack([np.ones(len(y)), exposure]),
        "sqrt_time_plus_pulsars": np.column_stack(
            [np.ones(len(y)), sqrt_time, npsr]
        ),
    }
    output = {}
    for name, design in models.items():
        beta, *_ = np.linalg.lstsq(design, y, rcond=None)
        fitted = design @ beta
        sse = float(np.sum((y - fitted) ** 2))
        sst = float(np.sum((y - y.mean()) ** 2))
        output[name] = {
            "coefficients": [float(value) for value in beta],
            "r2": float(1 - sse / sst) if sst else None,
            "rmse": float(np.sqrt(np.mean((y - fitted) ** 2))),
        }
    beta_origin = float(np.dot(exposure, y) / np.dot(exposure, exposure))
    ordered["published_exposure_index"] = exposure
    ordered["published_exposure_fit"] = beta_origin * exposure
    ordered["exposure_residual"] = y - ordered["published_exposure_fit"]
    sse = float(np.sum(ordered["exposure_residual"] ** 2))
    sst = float(np.sum((y - y.mean()) ** 2))
    output["published_exposure_through_origin"] = {
        "coefficient": beta_origin,
        "r2": float(1 - sse / sst) if sst else None,
        "rmse": float(np.sqrt(np.mean(ordered["exposure_residual"] ** 2))),
    }
    return output, ordered


def matched_forward_reverse(summary: pd.DataFrame) -> pd.DataFrame:
    outputs = []
    for method in ["SCOS", "MCOS"]:
        method_frame = summary[summary["method"] == method]
        forward = method_frame[method_frame["official_forward"]].copy()
        reverse = method_frame[
            (method_frame["branch"] == "reverse") & (method_frame["years"] >= 6)
        ].copy()
        forward["duration_key"] = forward["years"].round(2)
        reverse["duration_key"] = reverse["years"].round(2)
        matched = forward.merge(
            reverse,
            on="duration_key",
            suffixes=("_forward", "_reverse"),
        )
        for _, row in matched.iterrows():
            outputs.append(
                {
                    "method": method,
                    "duration_years": float(row["duration_key"]),
                    "forward_years": float(row["years_forward"]),
                    "reverse_years": float(row["years_reverse"]),
                    "forward_number_of_psrs": int(row["number_of_psrs_forward"]),
                    "reverse_number_of_psrs": int(row["number_of_psrs_reverse"]),
                    "forward_HD_SNR": float(row["HD_SNR_q50_forward"]),
                    "reverse_HD_SNR": float(row["HD_SNR_q50_reverse"]),
                    "snr_difference_reverse_minus_forward": float(
                        row["HD_SNR_q50_reverse"] - row["HD_SNR_q50_forward"]
                    ),
                    "pulsar_difference_reverse_minus_forward": int(
                        row["number_of_psrs_reverse"]
                        - row["number_of_psrs_forward"]
                    ),
                }
            )
    return pd.DataFrame(outputs).sort_values(["method", "duration_years"])


def safe_corr(x: np.ndarray, y: np.ndarray) -> dict:
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return {"pearson": None, "spearman": None}
    return {
        "pearson": float(pearsonr(x, y).statistic),
        "spearman": float(spearmanr(x, y).statistic),
    }


def make_geometry_figure(
    forward_scos: pd.DataFrame,
    forward_mcos: pd.DataFrame,
    matched: pd.DataFrame,
    forecasts: pd.DataFrame,
    summary: dict,
) -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "legend.fontsize": 8,
            "figure.facecolor": "#f7f8fa",
            "axes.facecolor": "#ffffff",
            "axes.edgecolor": "#414b57",
            "axes.labelcolor": "#20262e",
            "xtick.color": "#38414b",
            "ytick.color": "#38414b",
            "text.color": "#20262e",
            "grid.color": "#d8dde3",
            "grid.alpha": 0.65,
        }
    )
    blue = "#2676d2"
    orange = "#d88913"
    olive = "#6d8b32"
    pink = "#c34e79"
    charcoal = "#454f5b"
    light_blue = "#9cc6f0"

    scos = forward_scos.sort_values("years").reset_index(drop=True)
    mcos = forward_mcos.sort_values("years").reset_index(drop=True)
    years = scos["years"].to_numpy()
    figure, axes = plt.subplots(4, 2, figsize=(20, 22), constrained_layout=True)
    figure.suptitle(
        "T443 — NANOGrav time slices: delayed connection analysis",
        fontsize=20,
        fontweight="bold",
    )

    ax = axes[0, 0]
    for frame, label, color in [(scos, "SCOS", blue), (mcos, "MCOS", orange)]:
        ax.fill_between(
            frame["years"],
            frame["HD_q05"] * 1e30,
            frame["HD_q95"] * 1e30,
            color=color,
            alpha=0.14,
        )
        ax.plot(
            frame["years"],
            frame["HD_q50"] * 1e30,
            marker="o",
            linewidth=2.2,
            color=color,
            label=f"{label} median (5–95% band)",
        )
    ax.axhline(0, color=charcoal, linewidth=1)
    ax.set_title("A. Native Hellings–Downs squared-amplitude coefficient")
    ax.set_xlabel("Cumulative observing span (years)")
    ax.set_ylabel(r"$\hat{A}_{HD}^{2}$ ($\times 10^{-30}$)")
    ax.grid(True)
    ax.legend(loc="best")

    ax = axes[0, 1]
    for frame, label, color in [(scos, "SCOS", blue), (mcos, "MCOS", orange)]:
        ax.fill_between(
            frame["years"],
            frame["HD_SNR_q05"],
            frame["HD_SNR_q95"],
            color=color,
            alpha=0.14,
        )
        ax.plot(
            frame["years"],
            frame["HD_SNR_q50"],
            marker="o",
            linewidth=2.2,
            color=color,
            label=f"{label} HD S/N",
        )
    ax.axhline(0, color=charcoal, linewidth=1)
    ax.set_title("B. Native HD connection recognition and array growth")
    ax.set_xlabel("Cumulative observing span (years)")
    ax.set_ylabel("HD optimal-statistic S/N")
    ax.grid(True)
    ax2 = ax.twinx()
    ax2.step(
        scos["years"],
        scos["number_of_psrs"],
        where="mid",
        color=charcoal,
        linestyle="--",
        linewidth=1.6,
        label="Pulsars",
    )
    ax2.set_ylabel("Number of pulsars", color=charcoal)
    handles, labels = ax.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(handles + handles2, labels + labels2, loc="upper left")

    ax = axes[1, 0]
    ax.plot(
        years,
        scos["HD_ERR_q50"] * 1e30,
        color=blue,
        marker="o",
        label="SCOS HD fit error",
    )
    ax.plot(
        years,
        mcos["HD_ERR_q50"] * 1e30,
        color=orange,
        marker="s",
        label="MCOS HD fit error",
    )
    ax.set_title("C. Native uncertainty contraction")
    ax.set_xlabel("Cumulative observing span (years)")
    ax.set_ylabel(r"HD coefficient fit error ($\times 10^{-30}$)")
    ax.grid(True)
    ax.legend(loc="best")

    ax = axes[1, 1]
    ax.plot(years, mcos["HD_SNR_q50"], color=blue, marker="o", label="HD")
    ax.plot(years, mcos["MONO_SNR_q50"], color=orange, marker="s", label="Monopole")
    ax.plot(years, mcos["DIPOLE_SNR_q50"], color=olive, marker="^", label="Dipole")
    ax.axhline(0, color=charcoal, linewidth=1)
    ax.set_title("D. MCOS joint component separation")
    ax.set_xlabel("Cumulative observing span (years)")
    ax.set_ylabel("Joint-fit component S/N")
    ax.grid(True)
    ax.legend(loc="best")

    ax = axes[2, 0]
    scatter = ax.scatter(
        scos["HD_q50"] * 1e30,
        scos["HD_SNR_q50"],
        c=years,
        cmap="viridis",
        s=65,
        edgecolor="white",
        linewidth=0.8,
        zorder=3,
    )
    ax.plot(scos["HD_q50"] * 1e30, scos["HD_SNR_q50"], color=light_blue, linewidth=1.5)
    for index in [0, 8, 14, len(scos) - 1]:
        ax.annotate(
            f"{years[index]:.1f} y",
            (scos.loc[index, "HD_q50"] * 1e30, scos.loc[index, "HD_SNR_q50"]),
            xytext=(5, 6),
            textcoords="offset points",
            fontsize=8,
        )
    ax.set_title("E. Time-facing path: recovered amount versus visible connection")
    ax.set_xlabel(r"Median $\hat{A}_{HD}^{2}$ ($\times 10^{-30}$)")
    ax.set_ylabel("Median HD S/N")
    ax.grid(True)
    colorbar = figure.colorbar(scatter, ax=ax, pad=0.02)
    colorbar.set_label("Cumulative years")

    ax = axes[2, 1]
    for method, color in [("SCOS", blue), ("MCOS", orange)]:
        data = matched[matched["method"] == method]
        ax.plot(
            data["duration_years"],
            data["forward_HD_SNR"],
            color=color,
            marker="o",
            label=f"{method} forward",
        )
        ax.plot(
            data["duration_years"],
            data["reverse_HD_SNR"],
            color=color,
            marker="x",
            linestyle="--",
            label=f"{method} reverse-window control",
        )
    ax.set_title("F. Matched-duration forward and reverse-window histories")
    ax.set_xlabel("Window duration (years)")
    ax.set_ylabel("Median HD S/N")
    ax.grid(True)
    ax.legend(loc="best", ncol=2)

    ax = axes[3, 0]
    actual = forecasts[forecasts["model"] == "persistence"].sort_values("target_years")
    ax.plot(
        actual["target_years"],
        actual["actual_HD_SNR"],
        color=charcoal,
        marker="o",
        linewidth=2.4,
        label="Actual next slice",
    )
    model_colors = {
        "persistence": blue,
        "exposure": orange,
        "exposure_plus_state": olive,
    }
    for model, color in model_colors.items():
        data = forecasts[forecasts["model"] == model].sort_values("target_years")
        ax.plot(
            data["target_years"],
            data["predicted_HD_SNR"],
            color=color,
            linestyle="--",
            marker=".",
            label=model.replace("_", " "),
        )
    mae_lines = [
        f"{name.replace('_', ' ')} MAE = {metrics['mae']:.3f}"
        for name, metrics in summary["rolling_forecast"]["models"].items()
    ]
    ax.text(
        0.02,
        0.98,
        "\n".join(mae_lines),
        transform=ax.transAxes,
        va="top",
        fontsize=8,
        bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.88},
    )
    ax.set_title("G. Strictly chronological one-step forecasts")
    ax.set_xlabel("Target cumulative span (years)")
    ax.set_ylabel("Next-slice median SCOS HD S/N")
    ax.grid(True)
    ax.legend(loc="lower right", ncol=2)

    ax = axes[3, 1]
    amount = scos["HD_q50"].to_numpy()
    connection = scos["HD_SNR_q50"].to_numpy()
    amount_02 = 2 * (amount - amount.min()) / (amount.max() - amount.min())
    connection_02 = 2 * (connection - connection.min()) / (
        connection.max() - connection.min()
    )
    ara_scatter = ax.scatter(
        amount_02,
        connection_02,
        c=years,
        cmap="viridis",
        s=70,
        edgecolor="white",
        linewidth=0.8,
        zorder=3,
    )
    ax.plot(amount_02, connection_02, color=light_blue, linewidth=1.8)
    ax.plot([0, 2], [0, 2], color=charcoal, linestyle="--", linewidth=1.2, label="equal observed progress")
    ax.axvline(1, color="#8b949e", linestyle=":", linewidth=1)
    ax.axhline(1, color="#8b949e", linestyle=":", linewidth=1)
    ax.set_xlim(-0.08, 2.08)
    ax.set_ylim(-0.08, 2.08)
    ax.set_title("H. Secondary empirical 0–2 progress map")
    ax.set_xlabel("Recovered-amount progress (observed min→max mapped 0→2)")
    ax.set_ylabel("Connection-S/N progress (observed min→max mapped 0→2)")
    ax.text(
        0.02,
        0.02,
        "1 = observed series midpoint, not a TE-ARA ridge",
        transform=ax.transAxes,
        fontsize=8,
        va="bottom",
        bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.88},
    )
    ax.grid(True)
    ax.legend(loc="upper left")
    figure.colorbar(ara_scatter, ax=ax, pad=0.02, label="Cumulative years")

    for panel in axes.flat:
        panel.spines[["top", "right"]].set_alpha(0.35)
    figure.savefig(RESULTS / "T443_GEOMETRY_FIRST.png", dpi=190, bbox_inches="tight")
    plt.close(figure)


def records(frame: pd.DataFrame, columns: list[str]) -> list[dict]:
    return [
        {column: clean_number(row[column]) for column in columns}
        for _, row in frame[columns].iterrows()
    ]


def build_artifact(
    forward_scos: pd.DataFrame,
    forward_mcos: pd.DataFrame,
    matched: pd.DataFrame,
    forecasts: pd.DataFrame,
    summary: dict,
    generated_at: str,
) -> dict:
    scos_input = forward_scos.sort_values("years").reset_index(drop=True)
    mcos_input = forward_mcos.sort_values("years").reset_index(drop=True)
    report_sql = (
        "SELECT 'SCOS' AS report_method, * FROM t443_scos_forward_slices\n"
        "UNION ALL\n"
        "SELECT 'MCOS' AS report_method, * FROM t443_mcos_forward_slices\n"
        "ORDER BY report_method, years;"
    )
    with sqlite3.connect(":memory:") as report_connection:
        scos_input.to_sql(
            "t443_scos_forward_slices", report_connection, index=False, if_exists="replace"
        )
        mcos_input.to_sql(
            "t443_mcos_forward_slices", report_connection, index=False, if_exists="replace"
        )
        report_input = pd.read_sql_query(report_sql, report_connection)
    scos = report_input.loc[report_input["report_method"] == "SCOS"].drop(
        columns="report_method"
    )
    mcos = report_input.loc[report_input["report_method"] == "MCOS"].drop(
        columns="report_method"
    )
    scos = scos.reset_index(drop=True)
    mcos = mcos.reset_index(drop=True)
    decomposition_rows = []
    for _, row in scos.iterrows():
        channels = {
            "SCOS HD fit error": row["HD_ERR_q50"] * 1e30,
            "MCOS HD fit error": mcos.loc[
                np.isclose(mcos["years"], row["years"]), "HD_ERR_q50"
            ].iloc[0]
            * 1e30,
        }
        for channel, value in channels.items():
            decomposition_rows.append(
                {
                    "years": float(row["years"]),
                    "channel": channel,
                    "fit_error_x1e30": float(value),
                    "number_of_psrs": int(row["number_of_psrs"]),
                }
            )
    component_rows = []
    for frame, method in [(scos, "SCOS"), (mcos, "MCOS")]:
        for _, row in frame.iterrows():
            for component, label in [
                ("HD", "HD"),
                ("MONO", "Monopole"),
                ("DIPOLE", "Dipole"),
            ]:
                component_rows.append(
                    {
                        "years": float(row["years"]),
                        "series": f"{method} {label}",
                        "snr": float(row[f"{component}_SNR_q50"]),
                        "number_of_psrs": int(row["number_of_psrs"]),
                    }
                )
    matched_rows = []
    for _, row in matched.iterrows():
        for branch in ["forward", "reverse"]:
            matched_rows.append(
                {
                    "duration_years": float(row["duration_years"]),
                    "series": f"{row['method']} {branch}",
                    "hd_snr": float(row[f"{branch}_HD_SNR"]),
                    "number_of_psrs": int(row[f"{branch}_number_of_psrs"]),
                }
            )
    forecast_scores = pd.DataFrame(
        [
            {"model": name.replace("_", " "), "mae": values["mae"], "rmse": values["rmse"]}
            for name, values in summary["rolling_forecast"]["models"].items()
        ]
    ).sort_values("mae")
    slice_table = scos[
        [
            "years",
            "number_of_psrs",
            "pair_capacity",
            "HD_q50",
            "HD_ERR_q50",
            "HD_SNR_q50",
            "HD_p_positive",
        ]
    ].copy()
    slice_table["HD_q50_x1e30"] = slice_table["HD_q50"] * 1e30
    slice_table["HD_ERR_q50_x1e30"] = slice_table["HD_ERR_q50"] * 1e30

    decomposition = summary["growth_decomposition"]["SCOS"]
    forecast_state = summary["rolling_forecast"]["models"]["exposure_plus_state"]
    forecast_exposure = summary["rolling_forecast"]["models"]["exposure"]
    improvement = 1 - forecast_state["mae"] / forecast_exposure["mae"]
    state_word = "improved" if improvement > 0 else "worsened"
    delayed_word = (
        "The signed HD estimator crosses from negative to positive; this release does not independently expose an earlier common-process amount."
    )

    source = {
        "id": "ng15_figure9_release",
        "label": "NANOGrav 15-year Figure 9 time-slice release",
        "path": "source_repo/data_release/figure_9",
        "href": "https://github.com/nanograv/15yr_stochastic_analysis/tree/main/data_release/figure_9",
        "query": {
            "language": "sql",
            "sql": report_sql,
            "description": "Actual report-input query over the SCOS and MCOS forward-slice tables produced from the official Feather rows. The preceding reproducible Python stage filters the official windows and summarizes the 500 noise-posterior evaluations per slice.",
            "executed_at": generated_at,
            "tables_used": [
                "t443_scos_forward_slices",
                "t443_mcos_forward_slices",
            ],
            "filters": [
                "start_time = MJD 53216",
                "end_time > MJD 55237",
                "end_time != accidental MJD 59072 slice",
            ],
            "metric_definitions": [
                "HD amount is the optimal-statistic squared-amplitude coefficient.",
                "HD S/N equals the HD coefficient divided by its fit error.",
                "Pair capacity is N_psr(N_psr-1)/2 and is not a measured pair weight.",
            ],
        },
    }
    metrics = [
        {
            "id": "final_snr",
            "description": "Median SCOS HD connection S/N in the final 16.03-year slice.",
            "dataset": "headline",
            "sourceId": source["id"],
            "metrics": [{"label": "Final HD S/N", "field": "final_hd_snr", "format": "number"}],
        },
        {
            "id": "snr_growth",
            "description": "Final minus initial median SCOS HD S/N across the official slices.",
            "dataset": "headline",
            "sourceId": source["id"],
            "metrics": [{"label": "S/N change", "field": "snr_change", "format": "number", "signed": True}],
        },
        {
            "id": "amount_growth",
            "description": "Final minus initial signed HD coefficient, expressed in 10^-30 units.",
            "dataset": "headline",
            "sourceId": source["id"],
            "metrics": [{"label": "Signed HD shift ×10⁻³⁰", "field": "amount_shift_x1e30", "format": "number", "signed": True}],
        },
        {
            "id": "precision_growth",
            "description": "Initial divided by final HD fit error; larger means more precise.",
            "dataset": "headline",
            "sourceId": source["id"],
            "metrics": [{"label": "Precision growth", "field": "precision_growth", "format": "number"}],
        },
        {
            "id": "forecast_delta",
            "description": "Relative change in rolling MAE when current component state is added to exposure.",
            "dataset": "headline",
            "sourceId": source["id"],
            "metrics": [{"label": "State forecast MAE change", "field": "forecast_mae_change", "format": "percent", "signed": True}],
        },
    ]
    charts = [
        {
            "id": "growth_decomposition",
            "title": "HD fit error through cumulative time",
            "subtitle": "Official forward slices from 6.03 to 16.03 years; lower fit error means greater precision.",
            "type": "line",
            "dataset": "decomposition",
            "sourceId": source["id"],
            "encodings": {
                "x": {"field": "years", "type": "quantitative", "label": "Cumulative years"},
                "y": {"field": "fit_error_x1e30", "type": "quantitative", "label": "HD fit error ×10⁻³⁰"},
                "color": {"field": "channel", "type": "nominal", "label": "Channel"},
                "tooltip": [
                    {"field": "number_of_psrs", "type": "quantitative", "label": "Pulsars"}
                ],
            },
            "layout": "full",
        },
        {
            "id": "component_snr",
            "title": "Spatial-pattern S/N histories under single and joint fits",
            "subtitle": "SCOS fits each pattern separately; MCOS jointly separates HD, monopole, and dipole components.",
            "type": "line",
            "dataset": "component_snr",
            "sourceId": source["id"],
            "encodings": {
                "x": {"field": "years", "type": "quantitative", "label": "Cumulative years"},
                "y": {"field": "snr", "type": "quantitative", "label": "Median S/N"},
                "color": {"field": "series", "type": "nominal", "label": "Fit and pattern"},
            },
            "layout": "full",
        },
        {
            "id": "matched_windows",
            "title": "Forward and reverse-window HD S/N at matched duration",
            "subtitle": "Reverse windows hold the end fixed and are a secondary control, not the published Figure 9 series.",
            "type": "line",
            "dataset": "matched_windows",
            "sourceId": source["id"],
            "encodings": {
                "x": {"field": "duration_years", "type": "quantitative", "label": "Window duration (years)"},
                "y": {"field": "hd_snr", "type": "quantitative", "label": "Median HD S/N"},
                "color": {"field": "series", "type": "nominal", "label": "Method and window direction"},
                "tooltip": [
                    {"field": "number_of_psrs", "type": "quantitative", "label": "Pulsars"}
                ],
            },
            "layout": "full",
        },
        {
            "id": "forecast_mae",
            "title": "Rolling one-step forecast error",
            "subtitle": "Twelve strictly chronological next-slice predictions; lower mean absolute error is better.",
            "type": "bar",
            "dataset": "forecast_scores",
            "sourceId": source["id"],
            "encodings": {
                "x": {"field": "model", "type": "nominal", "label": "Model"},
                "y": {"field": "mae", "type": "quantitative", "label": "Mean absolute error"},
                "tooltip": [{"field": "rmse", "type": "quantitative", "label": "RMSE"}],
            },
            "layout": "full",
        },
    ]
    table = {
        "id": "slice_detail",
        "title": "Official forward-slice detail",
        "subtitle": "Median native SCOS quantities for each cumulative window.",
        "dataset": "slice_detail",
        "sourceId": source["id"],
        "defaultSort": {"field": "years", "direction": "asc"},
        "density": "dense",
        "columns": [
            {"field": "years", "label": "Years", "format": "number"},
            {"field": "number_of_psrs", "label": "Pulsars", "format": "number"},
            {"field": "pair_capacity", "label": "Pair capacity", "format": "number"},
            {"field": "HD_q50_x1e30", "label": "HD amount ×10⁻³⁰", "format": "number"},
            {"field": "HD_ERR_q50_x1e30", "label": "HD error ×10⁻³⁰", "format": "number"},
            {"field": "HD_SNR_q50", "label": "HD S/N", "format": "number"},
            {"field": "HD_p_positive", "label": "P(HD>0)", "format": "percent"},
        ],
        "layout": "full",
    }
    blocks = [
        {"id": "title", "type": "markdown", "body": "# Delayed connection in NANOGrav pulsar time slices"},
        {
            "id": "technical_summary",
            "type": "markdown",
            "sourceId": source["id"],
            "body": (
                "## Technical summary\n\n"
                f"**{delayed_word}** Across the published forward slices, median SCOS HD S/N changed by "
                f"{decomposition['snr_change']:+.2f}, while the signed coefficient shifted by "
                f"{decomposition['amount_change'] * 1e30:+.2f} ×10⁻³⁰ and precision improved {decomposition['precision_ratio']:.2f}×. "
                f"Adding current component state {state_word} rolling forecast MAE by {abs(improvement):.1%} relative to exposure alone. "
                "The result can support delayed *recognition* of the connection, but not literal future causation."
            ),
        },
        {"id": "metrics", "type": "metric-strip", "cardIds": [item["id"] for item in metrics]},
        {
            "id": "decomposition_text",
            "type": "markdown",
            "sourceId": source["id"],
            "body": (
                "## The HD estimator changes sign while uncertainty contracts\n\n"
                "The released coefficient is a signed estimator and is negative in early slices, so it cannot be treated as an already-positive physical amount. "
                "The chart isolates the native fit error: uncertainty contracts strongly as the array grows. Because S/N is coefficient divided by error, the sign transition and precision gain jointly produce the later visible HD relation."
            ),
        },
        {"id": "decomposition_chart", "type": "chart", "chartId": "growth_decomposition", "layout": "full"},
        {
            "id": "components_text",
            "type": "markdown",
            "sourceId": source["id"],
            "body": (
                "## Joint fitting tests whether the connection is specifically HD-shaped\n\n"
                "SCOS can let one physical pattern excite several separately fitted templates. MCOS asks a harder question by fitting HD, monopole, and dipole together. "
                "The comparison prevents a general rise in correlated power from being mislabeled as uniquely HD organization."
            ),
        },
        {"id": "components_chart", "type": "chart", "chartId": "component_snr", "layout": "full"},
        {
            "id": "chronology_text",
            "type": "markdown",
            "sourceId": source["id"],
            "body": (
                "## Equal duration does not imply equal relational state\n\n"
                "The reverse-window rows hold the end date fixed while moving the start. They often contain more pulsars than an equal-duration early forward slice. "
                "Differences therefore reveal chronology and array composition together; they cannot be attributed to elapsed time alone."
            ),
        },
        {"id": "matched_chart", "type": "chart", "chartId": "matched_windows", "layout": "full"},
        {
            "id": "forecast_text",
            "type": "markdown",
            "sourceId": source["id"],
            "body": (
                "## Early geometry receives a strict predictive check\n\n"
                "Each prediction uses only earlier slices. The exposure baseline uses the later window's ordinary observing opportunity; the state model adds the immediately preceding component state. "
                f"Only {summary['rolling_forecast']['prediction_count']} effective predictions are available, so this result is diagnostic rather than a high-power forecast benchmark."
            ),
        },
        {"id": "forecast_chart", "type": "chart", "chartId": "forecast_mae", "layout": "full"},
        {
            "id": "scope",
            "type": "markdown",
            "sourceId": source["id"],
            "body": (
                "## Scope, grain, and metric definitions\n\n"
                "- **Parent:** the array-wide correlated process in one cumulative observation window.\n"
                "- **Children:** pulsars and their pair relations. Pair-level rows are unavailable here.\n"
                "- **Chronology:** 21 overlapping six-month cumulative slices from 6.03 to 16.03 years.\n"
                "- **Within-slice uncertainty:** 500 noise-posterior evaluations, not 500 independent time events.\n"
                "- **Amount:** squared-amplitude coefficient. **Recognition:** coefficient divided by fit error."
            ),
        },
        {"id": "slice_table_block", "type": "table", "tableId": "slice_detail", "layout": "full"},
        {
            "id": "methodology",
            "type": "markdown",
            "body": (
                "## Methodology and robustness\n\n"
                "Native quantities were summarized by median and 5–95% posterior intervals. Exposure baselines used elapsed years, pulsar count, and the published proportional form N_psr√T. "
                "Rolling forecasts used expanding chronological windows; random row splits were forbidden. Exact duplicate released rows were retained, with a deduplicated sensitivity check."
            ),
        },
        {
            "id": "limitations",
            "type": "markdown",
            "body": (
                "## What this does and does not establish\n\n"
                "The cumulative slices overlap, so ordinary independent-sample p-values would exaggerate certainty. Amount and S/N are algebraically coupled. "
                "The reverse windows are an unpublished secondary control found in the release files. Most importantly, this array-parent cut cannot identify which individual pulsar or pair carried the early relation."
            ),
        },
        {
            "id": "next_steps",
            "type": "markdown",
            "body": (
                "## Recommended next step\n\n"
                "Repeat the same frozen decomposition on a release with pair-level or per-pulsar dropout histories. That would test whether the parent connection is genuinely assembled from earlier asymmetric children instead of merely becoming easier to estimate as exposure grows."
            ),
        },
        {
            "id": "questions",
            "type": "markdown",
            "body": (
                "## Further questions\n\n"
                "- Does the same child subset carry the relation before and after HD recognition strengthens?\n"
                "- Does component-state forecasting survive a genuinely independent future data release?\n"
                "- Can pair-level histories distinguish delayed physical coupling from delayed statistical identifiability?"
            ),
        },
    ]
    return {
        "surface": "report",
        "manifest": {
            "version": 1,
            "surface": "report",
            "title": "Delayed connection in NANOGrav pulsar time slices",
            "description": "A geometry-first technical report on array-wide process amount and delayed spatial connection recognition.",
            "generatedAt": generated_at,
            "cards": metrics,
            "charts": charts,
            "tables": [table],
            "sources": [source],
            "blocks": blocks,
        },
        "snapshot": {
            "version": 1,
            "generatedAt": generated_at,
            "status": "ready",
            "datasets": {
                "headline": [
                    {
                        "final_hd_snr": decomposition["final_snr"],
                        "snr_change": decomposition["snr_change"],
                        "amount_shift_x1e30": decomposition["amount_change"] * 1e30,
                        "precision_growth": decomposition["precision_ratio"],
                        "forecast_mae_change": -improvement,
                    }
                ],
                "decomposition": decomposition_rows,
                "component_snr": component_rows,
                "matched_windows": matched_rows,
                "forecast_scores": records(forecast_scores, ["model", "mae", "rmse"]),
                "slice_detail": records(
                    slice_table,
                    [
                        "years",
                        "number_of_psrs",
                        "pair_capacity",
                        "HD_q50_x1e30",
                        "HD_ERR_q50_x1e30",
                        "HD_SNR_q50",
                        "HD_p_positive",
                    ],
                ),
            },
        },
        "sources": [source],
    }


def main() -> None:
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    frames, quality = load_sources()
    summary_frames = pd.concat(
        [summarize_method(frame, method) for method, frame in frames.items()],
        ignore_index=True,
    )
    summary_frames.to_csv(RESULTS / "T443_SLICE_SUMMARIES.csv", index=False)

    forward = {
        method: summary_frames[
            (summary_frames["method"] == method) & summary_frames["official_forward"]
        ]
        .sort_values("years")
        .reset_index(drop=True)
        for method in ["SCOS", "MCOS"]
    }
    if any(len(frame) != 21 for frame in forward.values()):
        raise RuntimeError("Official Figure 9 slice count changed")

    matched = matched_forward_reverse(summary_frames)
    matched.to_csv(RESULTS / "T443_MATCHED_FORWARD_REVERSE.csv", index=False)
    forecasts = rolling_forecast(forward["SCOS"], forward["MCOS"])
    forecasts.to_csv(RESULTS / "T443_ROLLING_FORECASTS.csv", index=False)

    forecast_models = {}
    for model, group in forecasts.groupby("model"):
        forecast_models[model] = {
            "mae": float(group["absolute_error"].mean()),
            "rmse": float(np.sqrt(np.mean(group["error"] ** 2))),
            "median_absolute_error": float(group["absolute_error"].median()),
            "win_rate_vs_exposure": None,
        }
    exposure_errors = forecasts[forecasts["model"] == "exposure"].set_index(
        "target_slice_index"
    )["absolute_error"]
    for model in forecast_models:
        model_errors = forecasts[forecasts["model"] == model].set_index(
            "target_slice_index"
        )["absolute_error"]
        forecast_models[model]["win_rate_vs_exposure"] = float(
            (model_errors < exposure_errors).mean()
        )

    transitions = len(forward["SCOS"]) - 1
    permutation_maes = []
    for _ in range(1000):
        permutation = RNG.permutation(transitions)
        control = rolling_forecast(
            forward["SCOS"], forward["MCOS"], state_permutation=permutation
        )
        state_control = control[control["model"] == "exposure_plus_state"]
        permutation_maes.append(float(state_control["absolute_error"].mean()))
    observed_state_mae = forecast_models["exposure_plus_state"]["mae"]
    permutation_maes_array = np.asarray(permutation_maes)
    permutation_result = {
        "draws": 1000,
        "observed_state_mae": observed_state_mae,
        "control_median_mae": float(np.median(permutation_maes_array)),
        "control_q05_mae": float(np.quantile(permutation_maes_array, 0.05)),
        "control_q95_mae": float(np.quantile(permutation_maes_array, 0.95)),
        "plus_one_p_control_mae_le_observed": float(
            (1 + np.sum(permutation_maes_array <= observed_state_mae))
            / (len(permutation_maes_array) + 1)
        ),
    }
    pd.DataFrame({"permuted_state_mae": permutation_maes}).to_csv(
        RESULTS / "T443_STATE_PERMUTATION_CONTROLS.csv", index=False
    )

    exposure_models = {}
    exposure_histories = {}
    decomposition = {}
    stability = {}
    trajectory_correlations = {}
    for method in ["SCOS", "MCOS"]:
        frame = forward[method]
        exposure_models[method], exposure_histories[method] = fit_exposure_models(frame)
        first = frame.iloc[0]
        last = frame.iloc[-1]
        precision_ratio = float(first["HD_ERR_q50"] / last["HD_ERR_q50"])
        amount_change = float(last["HD_q50"] - first["HD_q50"])
        snr_change = float(last["HD_SNR_q50"] - first["HD_SNR_q50"])
        sign_crossing = bool(first["HD_q50"] * last["HD_q50"] < 0)
        decomposition[method] = {
            "initial_amount": float(first["HD_q50"]),
            "final_amount": float(last["HD_q50"]),
            "amount_change": amount_change,
            "absolute_final_to_initial_amount_ratio": float(
                abs(last["HD_q50"]) / abs(first["HD_q50"])
            ),
            "initial_error": float(first["HD_ERR_q50"]),
            "final_error": float(last["HD_ERR_q50"]),
            "precision_ratio": precision_ratio,
            "initial_snr": float(first["HD_SNR_q50"]),
            "final_snr": float(last["HD_SNR_q50"]),
            "snr_change": snr_change,
            "signed_amount_crosses_zero": sign_crossing,
            "log_growth_decomposition_defined": False,
            "log_growth_decomposition_reason": (
                "Initial and final signed coefficients have opposite signs."
                if sign_crossing
                else "Not calculated for this signed estimator."
            ),
        }
        first_persistent_positive = None
        ordered_amount = frame.sort_values("years").reset_index(drop=True)
        for index in range(len(ordered_amount)):
            if bool((ordered_amount.loc[index:, "HD_q50"] > 0).all()):
                first_persistent_positive = float(ordered_amount.loc[index, "years"])
                break
        stability[method] = {
            "amount_enters_and_remains_in_final_90pct_band": earliest_remains_in_final_band(
                frame, "HD_q50", "HD_q05", "HD_q95"
            ),
            "snr_enters_and_remains_in_final_90pct_band": earliest_remains_in_final_band(
                frame, "HD_SNR_q50", "HD_SNR_q05", "HD_SNR_q95"
            ),
            "first_median_snr_ge_3_years": clean_number(
                frame.loc[frame["HD_SNR_q50"] >= 3, "years"].min()
                if (frame["HD_SNR_q50"] >= 3).any()
                else None
            ),
            "all_slice_median_amount_positive": bool((frame["HD_q50"] > 0).all()),
            "first_persistent_positive_median_years": first_persistent_positive,
        }
        trajectory_correlations[method] = {
            "years_vs_amount": safe_corr(frame["years"].to_numpy(), frame["HD_q50"].to_numpy()),
            "years_vs_error": safe_corr(frame["years"].to_numpy(), frame["HD_ERR_q50"].to_numpy()),
            "years_vs_snr": safe_corr(frame["years"].to_numpy(), frame["HD_SNR_q50"].to_numpy()),
            "amount_vs_snr": safe_corr(frame["HD_q50"].to_numpy(), frame["HD_SNR_q50"].to_numpy()),
        }

    matched_summary = {}
    for method, group in matched.groupby("method"):
        matched_summary[method] = {
            "matched_windows": int(len(group)),
            "median_reverse_minus_forward_snr": float(
                group["snr_difference_reverse_minus_forward"].median()
            ),
            "mean_reverse_minus_forward_snr": float(
                group["snr_difference_reverse_minus_forward"].mean()
            ),
            "median_reverse_minus_forward_pulsars": float(
                group["pulsar_difference_reverse_minus_forward"].median()
            ),
            "snr_difference_vs_pulsar_difference": safe_corr(
                group["pulsar_difference_reverse_minus_forward"].to_numpy(dtype=float),
                group["snr_difference_reverse_minus_forward"].to_numpy(dtype=float),
            ),
        }

    mcos = forward["MCOS"]
    mcos_margin = mcos["HD_SNR_q50"] - np.maximum(
        mcos["MONO_SNR_q50"], mcos["DIPOLE_SNR_q50"]
    )
    component_separation = {
        "initial_HD_margin_over_strongest_alternative": float(mcos_margin.iloc[0]),
        "final_HD_margin_over_strongest_alternative": float(mcos_margin.iloc[-1]),
        "fraction_of_slices_HD_is_largest_component": float((mcos_margin > 0).mean()),
        "first_persistent_positive_HD_margin_years": None,
    }
    for index in range(len(mcos_margin)):
        if bool((mcos_margin.iloc[index:] > 0).all()):
            component_separation["first_persistent_positive_HD_margin_years"] = float(
                mcos.iloc[index]["years"]
            )
            break

    duplicate_sensitivity = {
        method: summary_duplicate_sensitivity(frame) for method, frame in frames.items()
    }
    summary = {
        "test": "T443_delayed_connection_timeslices",
        "generated_at": generated_at,
        "source_quality": quality,
        "grain": {
            "official_forward_slices": int(len(forward["SCOS"])),
            "posterior_noise_evaluations_per_slice": 500,
            "effective_chronological_observations": int(len(forward["SCOS"])),
            "forward_years_min": float(forward["SCOS"]["years"].min()),
            "forward_years_max": float(forward["SCOS"]["years"].max()),
            "pulsars_min": int(forward["SCOS"]["number_of_psrs"].min()),
            "pulsars_max": int(forward["SCOS"]["number_of_psrs"].max()),
        },
        "growth_decomposition": decomposition,
        "stability": stability,
        "trajectory_correlations": trajectory_correlations,
        "component_separation": component_separation,
        "exposure_models": exposure_models,
        "matched_forward_reverse": matched_summary,
        "rolling_forecast": {
            "prediction_count": int(
                forecasts[forecasts["model"] == "persistence"].shape[0]
            ),
            "models": forecast_models,
            "state_permutation_control": permutation_result,
        },
        "duplicate_sensitivity": duplicate_sensitivity,
        "interpretation_boundary": {
            "amount_and_snr_independent": False,
            "pair_level_data_present": False,
            "cumulative_slices_independent": False,
            "reverse_windows_published_figure9": False,
            "zero_to_two_midpoint_is_te_ara_ridge": False,
        },
    }
    (RESULTS / "T443_SUMMARY.json").write_text(
        json.dumps(json_ready(summary), indent=2), encoding="utf-8"
    )
    for method, history in exposure_histories.items():
        history.to_csv(RESULTS / f"T443_{method}_EXPOSURE_HISTORY.csv", index=False)

    make_geometry_figure(
        forward["SCOS"], forward["MCOS"], matched, forecasts, summary
    )
    artifact = build_artifact(
        forward["SCOS"],
        forward["MCOS"],
        matched,
        forecasts,
        summary,
        generated_at,
    )
    (RESULTS / "artifact.json").write_text(
        json.dumps(json_ready(artifact), indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
