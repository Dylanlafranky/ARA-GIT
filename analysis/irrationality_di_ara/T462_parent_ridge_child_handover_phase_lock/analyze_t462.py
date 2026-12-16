"""T462: parent size-ridge versus repeated child division handovers.

The protocol is frozen in FROZEN_PROTOCOL.md.  This script is deterministic,
keeps every source cell in the audit denominator, and writes full intermediate
tables so the reported phase geometry can be recomputed independently.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"F:\SystemFormulaFolder\GIT\ARA-GIT\analysis\irrationality_di_ara\T462_parent_ridge_child_handover_phase_lock")
SOURCE = Path(r"F:\SystemFormulaFolder\GIT\ARA-GIT\analysis\irrationality_di_ara\T452_yeast_lifespan_time_phase\results\T452_GENERATION_STATES.csv")
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

SEED = 462
N_NULL = 5000
N_BOOT = 2000
COHORT_ORDER = ["development", "holdout", "external"]


def circular_metrics(phi: np.ndarray) -> dict[str, float]:
    phi = np.asarray(phi, dtype=float)
    phi = phi[np.isfinite(phi)]
    if len(phi) == 0:
        return {"median_handover_distance": np.nan, "handover_score_H": np.nan, "phase_concentration_R": np.nan, "mean_phase": np.nan}
    z = np.exp(1j * np.pi * phi)
    zbar = np.mean(z)
    angle = float(np.angle(zbar) % (2 * np.pi))
    return {
        "median_handover_distance": float(np.median(np.minimum(phi, 2.0 - phi))),
        "handover_score_H": float(np.mean(np.cos(np.pi * phi))),
        "phase_concentration_R": float(abs(zbar)),
        "mean_phase": float(angle / np.pi),
    }


def phase_at_time(times: np.ndarray, t: float) -> float:
    """Map a physical time to the 0-2 phase of its bracketing child interval."""
    times = np.asarray(times, dtype=float)
    if not np.isfinite(t) or len(times) < 2 or t < times[0] or t > times[-1]:
        return np.nan
    interior = np.where(np.isclose(times[1:-1], t, atol=1e-10, rtol=0))[0]
    if len(interior):
        return 0.0
    if np.isclose(t, times[-1], atol=1e-10, rtol=0):
        return 2.0
    j = int(np.searchsorted(times, t, side="right") - 1)
    j = max(0, min(j, len(times) - 2))
    dt = times[j + 1] - times[j]
    if dt <= 0:
        return np.nan
    return float(2.0 * (t - times[j]) / dt)


def first_upcrossing(times: np.ndarray, coordinate: np.ndarray, ridge: float = 1.0):
    times = np.asarray(times, dtype=float)
    coordinate = np.asarray(coordinate, dtype=float)
    if len(times) < 2 or not np.isfinite(coordinate[0]):
        return None, "invalid"
    if coordinate[0] >= ridge:
        return None, "starts_at_or_above_ridge"
    for j in range(len(times) - 1):
        p0, p1 = coordinate[j], coordinate[j + 1]
        if not np.isfinite(p0) or not np.isfinite(p1):
            continue
        if p0 < ridge <= p1 and p1 > p0:
            frac = (ridge - p0) / (p1 - p0)
            tr = times[j] + frac * (times[j + 1] - times[j])
            return (float(tr), int(j), float(frac)), "crossing"
    return None, "no_upward_crossing"


def empirical_p(null: np.ndarray, observed: float, tail: str) -> float:
    null = np.asarray(null, dtype=float)
    null = null[np.isfinite(null)]
    if not np.isfinite(observed) or len(null) == 0:
        return np.nan
    if tail == "lower":
        extreme = int(np.sum(null <= observed))
    elif tail == "upper":
        extreme = int(np.sum(null >= observed))
    else:
        raise ValueError(tail)
    return float((extreme + 1) / (len(null) + 1))


def circular_distance(a: float, b: float) -> float:
    if not np.isfinite(a) or not np.isfinite(b):
        return np.nan
    d = abs(a - b) % 2.0
    return float(min(d, 2.0 - d))


def profile_source(df: pd.DataFrame) -> pd.DataFrame:
    keys = ["cohort", "experiment", "cell_id", "generation_observation"]
    duplicated = int(df.duplicated(keys).sum())
    records = []
    for cohort in ["all"] + COHORT_ORDER:
        sub = df if cohort == "all" else df[df["cohort"] == cohort]
        cells = sub.groupby(["experiment", "cell_id"], sort=False)
        non_increasing = 0
        for _, g in cells:
            t = g.sort_values("generation_observation")["hours_elapsed"].to_numpy(float)
            non_increasing += int(np.sum(np.diff(t) <= 0))
        records.append(
            {
                "cohort": cohort,
                "rows": int(len(sub)),
                "cells": int(cells.ngroups),
                "duplicate_grain_rows": duplicated if cohort == "all" else int(sub.duplicated(keys).sum()),
                "missing_size_rows": int(sub["size_um2"].isna().sum()),
                "missing_rpl_rows": int(sub["rpl13a_concentration"].isna().sum()),
                "non_increasing_time_steps": non_increasing,
                "min_observations_per_cell": int(cells.size().min()),
                "max_observations_per_cell": int(cells.size().max()),
            }
        )
    return pd.DataFrame(records)


def build_coordinate(df: pd.DataFrame, channel: str):
    first = df.groupby(["cohort", "experiment", "cell_id"], sort=False).first().reset_index()
    last = df.groupby(["cohort", "experiment", "cell_id"], sort=False).last().reset_index()
    anchors = first[["cohort", "experiment", "cell_id", channel]].merge(
        last[["cohort", "experiment", "cell_id", channel]], on=["cohort", "experiment", "cell_id"], suffixes=("_first", "_last")
    )
    if channel == "size_um2":
        anchors["terminal_change"] = np.log(anchors[f"{channel}_last"] / anchors[f"{channel}_first"])
    else:
        anchors["terminal_change"] = -np.log(anchors[f"{channel}_last"] / anchors[f"{channel}_first"])
    anchor = float(anchors.loc[anchors["cohort"] == "development", "terminal_change"].median())
    if not np.isfinite(anchor) or anchor <= 0:
        raise RuntimeError(f"Development anchor for {channel} is not positive: {anchor}")
    out = df.copy()
    base = out.groupby(["cohort", "experiment", "cell_id"], sort=False)[channel].transform("first")
    if channel == "size_um2":
        out["coordinate"] = 2.0 * np.log(out[channel] / base) / anchor
    else:
        out["coordinate"] = 2.0 * (-np.log(out[channel] / base)) / anchor
    return out, anchor, anchors


def cell_crossings(coord: pd.DataFrame, coordinate_name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    cell_rows = []
    trajectory_rows = []
    for (cohort, experiment, cell_id), g in coord.groupby(["cohort", "experiment", "cell_id"], sort=False):
        g = g.sort_values("hours_elapsed").copy()
        times = g["hours_elapsed"].to_numpy(float)
        p = g["coordinate"].to_numpy(float)
        crossing, status = first_upcrossing(times, p)
        row = {
            "coordinate_name": coordinate_name,
            "cohort": cohort,
            "experiment": experiment,
            "cell_id": cell_id,
            "observations": int(len(g)),
            "observed_span_hours": float(times[-1] - times[0]),
            "crossing_status": status,
            "ridge_time_hours": np.nan,
            "ridge_fraction_of_observed_span": np.nan,
            "child_interval_index": np.nan,
            "child_phase": np.nan,
            "handover_distance": np.nan,
            "signed_nearest_handover_offset": np.nan,
            "nearest_handover_offset_hours": np.nan,
            "child_interval_hours": np.nan,
            "parent_slope_ara_per_hour": np.nan,
            "parent_coordinate_before": np.nan,
            "parent_coordinate_after": np.nan,
        }
        if crossing is not None:
            tr, j, frac = crossing
            phi = float(2.0 * frac)
            signed = phi if phi <= 1.0 else phi - 2.0
            prev_dt = tr - times[j]
            next_dt = times[j + 1] - tr
            hour_offset = prev_dt if phi <= 1.0 else -next_dt
            dt = times[j + 1] - times[j]
            row.update(
                {
                    "ridge_time_hours": tr,
                    "ridge_fraction_of_observed_span": tr / times[-1] if times[-1] > 0 else np.nan,
                    "child_interval_index": j + 1,
                    "child_phase": phi,
                    "handover_distance": min(phi, 2.0 - phi),
                    "signed_nearest_handover_offset": signed,
                    "nearest_handover_offset_hours": hour_offset,
                    "child_interval_hours": dt,
                    "parent_slope_ara_per_hour": (p[j + 1] - p[j]) / dt,
                    "parent_coordinate_before": p[j],
                    "parent_coordinate_after": p[j + 1],
                }
            )
        cell_rows.append(row)
        for _, obs in g.iterrows():
            trajectory_rows.append(
                {
                    "coordinate_name": coordinate_name,
                    "cohort": cohort,
                    "experiment": experiment,
                    "cell_id": cell_id,
                    "generation_observation": int(obs["generation_observation"]),
                    "hours_elapsed": float(obs["hours_elapsed"]),
                    "maturity_A": float(obs["maturity_A"]),
                    "parent_coordinate": float(obs["coordinate"]) if np.isfinite(obs["coordinate"]) else np.nan,
                    "size_um2": float(obs["size_um2"]),
                    "rpl13a_concentration": float(obs["rpl13a_concentration"]) if np.isfinite(obs["rpl13a_concentration"]) else np.nan,
                }
            )
    return pd.DataFrame(cell_rows), pd.DataFrame(trajectory_rows)


def run_nulls(cells: pd.DataFrame, schedules: dict[tuple[str, str, str], np.ndarray], seed: int):
    rng = np.random.default_rng(seed)
    frames = []

    def phase_matrix(query_times: np.ndarray, keys: list[tuple[str, str, str]]) -> np.ndarray:
        """Vectorized phase lookup: rows are replicates, columns are cells."""
        out = np.full(query_times.shape, np.nan, dtype=float)
        for i, key in enumerate(keys):
            times = schedules[key]
            q = query_times[:, i]
            idx = np.searchsorted(times, q, side="right") - 1
            idx = np.clip(idx, 0, len(times) - 2)
            dt = times[idx + 1] - times[idx]
            out[:, i] = 2.0 * (q - times[idx]) / dt
        return out

    def matrix_metrics(phi: np.ndarray) -> dict[str, np.ndarray]:
        zbar = np.mean(np.exp(1j * np.pi * phi), axis=1)
        return {
            "median_handover_distance": np.median(np.minimum(phi, 2.0 - phi), axis=1),
            "handover_score_H": np.mean(np.cos(np.pi * phi), axis=1),
            "phase_concentration_R": np.abs(zbar),
            "mean_phase": (np.angle(zbar) % (2 * np.pi)) / np.pi,
        }

    for cohort in COHORT_ORDER:
        sub = cells[(cells["cohort"] == cohort) & (cells["crossing_status"] == "crossing")].copy().reset_index(drop=True)
        if len(sub) < 2:
            continue
        keys = list(zip(sub["cohort"], sub["experiment"], sub["cell_id"]))
        fractions = sub["ridge_fraction_of_observed_span"].to_numpy(float)
        ridge_times = sub["ridge_time_hours"].to_numpy(float)
        spans = sub["observed_span_hours"].to_numpy(float)
        random_times = np.mod(
            ridge_times[None, :] + rng.random((N_NULL, len(sub))) * spans[None, :],
            spans[None, :],
        )
        phi_time = phase_matrix(random_times, keys)
        time_metrics = matrix_metrics(phi_time)
        frames.append(
            pd.DataFrame(
                {
                    "cohort": cohort,
                    "control": "within_cell_time_offset",
                    "replicate": np.arange(1, N_NULL + 1),
                    **time_metrics,
                }
            )
        )

        permutations = np.vstack([rng.permutation(len(sub)) for _ in range(N_NULL)])
        paired_times = fractions[permutations] * spans[None, :]
        phi_pair = phase_matrix(paired_times, keys)
        pair_metrics = matrix_metrics(phi_pair)
        frames.append(
            pd.DataFrame(
                {
                    "cohort": cohort,
                    "control": "cross_cell_lifecycle_pairing",
                    "replicate": np.arange(1, N_NULL + 1),
                    **pair_metrics,
                }
            )
        )
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def bootstrap_metrics(phi: np.ndarray, rng: np.random.Generator) -> dict[str, float]:
    phi = np.asarray(phi, dtype=float)
    if len(phi) == 0:
        return {}
    stats = {k: [] for k in ["median_handover_distance", "handover_score_H", "phase_concentration_R"]}
    for _ in range(N_BOOT):
        sample = rng.choice(phi, size=len(phi), replace=True)
        m = circular_metrics(sample)
        for k in stats:
            stats[k].append(m[k])
    out = {}
    for k, values in stats.items():
        out[f"{k}_ci_low"] = float(np.quantile(values, 0.025))
        out[f"{k}_ci_high"] = float(np.quantile(values, 0.975))
    return out


def summarize(cells: pd.DataFrame, nulls: pd.DataFrame, coordinate_name: str) -> pd.DataFrame:
    rng = np.random.default_rng(SEED + (0 if coordinate_name == "size" else 1000))
    rows = []
    for cohort in COHORT_ORDER:
        all_sub = cells[cells["cohort"] == cohort]
        sub = all_sub[all_sub["crossing_status"] == "crossing"]
        phi = sub["child_phase"].to_numpy(float)
        m = circular_metrics(phi)
        row = {
            "coordinate_name": coordinate_name,
            "cohort": cohort,
            "total_cells": int(len(all_sub)),
            "eligible_crossing_cells": int(len(sub)),
            "coverage": float(len(sub) / len(all_sub)) if len(all_sub) else np.nan,
            **m,
            "mean_handover_distance": float(sub["handover_distance"].mean()) if len(sub) else np.nan,
            "median_signed_offset": float(sub["signed_nearest_handover_offset"].median()) if len(sub) else np.nan,
            "median_absolute_offset_hours": float(sub["nearest_handover_offset_hours"].abs().median()) if len(sub) else np.nan,
            "starts_at_or_above": int((all_sub["crossing_status"] == "starts_at_or_above_ridge").sum()),
            "no_upward_crossing": int((all_sub["crossing_status"] == "no_upward_crossing").sum()),
        }
        row.update(bootstrap_metrics(phi, rng))
        for control in ["within_cell_time_offset", "cross_cell_lifecycle_pairing"]:
            nsub = nulls[(nulls["cohort"] == cohort) & (nulls["control"] == control)]
            prefix = "time_offset" if control.startswith("within") else "cross_cell"
            for metric, tail in [("median_handover_distance", "lower"), ("handover_score_H", "upper"), ("phase_concentration_R", "upper")]:
                row[f"p_{prefix}_{metric}"] = empirical_p(nsub[metric].to_numpy(float), row[metric], tail)
                row[f"null_{prefix}_{metric}_median"] = float(nsub[metric].median()) if len(nsub) else np.nan
                row[f"null_{prefix}_{metric}_q025"] = float(nsub[metric].quantile(0.025)) if len(nsub) else np.nan
                row[f"null_{prefix}_{metric}_q975"] = float(nsub[metric].quantile(0.975)) if len(nsub) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def make_histogram(cells: pd.DataFrame, coordinate_name: str) -> pd.DataFrame:
    bins = np.linspace(0.0, 2.0, 21)
    rows = []
    for cohort in COHORT_ORDER:
        phi = cells.loc[(cells["cohort"] == cohort) & (cells["crossing_status"] == "crossing"), "child_phase"].to_numpy(float)
        counts, edges = np.histogram(phi, bins=bins)
        for i, count in enumerate(counts):
            rows.append(
                {
                    "coordinate_name": coordinate_name,
                    "cohort": cohort,
                    "phase_bin_start": float(edges[i]),
                    "phase_bin_end": float(edges[i + 1]),
                    "phase_bin_mid": float((edges[i] + edges[i + 1]) / 2),
                    "cell_count": int(count),
                    "cell_share": float(count / len(phi)) if len(phi) else np.nan,
                    "eligible_cells": int(len(phi)),
                }
            )
    return pd.DataFrame(rows)


def trajectory_summary(trajectories: pd.DataFrame) -> pd.DataFrame:
    grid = np.linspace(0.0, 2.0, 41)
    rows = []
    for cohort in COHORT_ORDER:
        sub = trajectories[trajectories["cohort"] == cohort]
        curves = []
        for _, g in sub.groupby(["experiment", "cell_id"], sort=False):
            g = g.sort_values("maturity_A")
            curves.append(np.interp(grid, g["maturity_A"], g["parent_coordinate"]))
        arr = np.vstack(curves)
        for j, x in enumerate(grid):
            rows.append(
                {
                    "cohort": cohort,
                    "maturity_A": float(x),
                    "median_parent_coordinate": float(np.nanmedian(arr[:, j])),
                    "q25_parent_coordinate": float(np.nanquantile(arr[:, j], 0.25)),
                    "q75_parent_coordinate": float(np.nanquantile(arr[:, j], 0.75)),
                    "cells": int(arr.shape[0]),
                }
            )
    return pd.DataFrame(rows)


def individual_examples(cells: pd.DataFrame, trajectories: pd.DataFrame) -> pd.DataFrame:
    selected = []
    for cohort in COHORT_ORDER:
        sub = cells[(cells["cohort"] == cohort) & (cells["crossing_status"] == "crossing")].copy()
        if len(sub) == 0:
            continue
        targets = [sub["handover_distance"].min(), sub["handover_distance"].median(), sub["handover_distance"].max()]
        used = set()
        for label, target in zip(["closest", "typical", "furthest"], targets):
            pick = sub.iloc[(sub["handover_distance"] - target).abs().argsort()].copy()
            pick = pick[~pick["cell_id"].isin(used)]
            if len(pick) == 0:
                continue
            row = pick.iloc[0]
            used.add(row["cell_id"])
            selected.append((cohort, row["experiment"], row["cell_id"], label, row["ridge_time_hours"], row["child_phase"]))
    out = []
    for cohort, experiment, cell_id, label, tr, phi in selected:
        g = trajectories[(trajectories["cohort"] == cohort) & (trajectories["experiment"] == experiment) & (trajectories["cell_id"] == cell_id)].copy()
        for _, r in g.iterrows():
            out.append(
                {
                    **r.to_dict(),
                    "example_type": label,
                    "example_label": f"{cohort}: {cell_id} ({label})",
                    "ridge_time_hours": float(tr),
                    "ridge_child_phase": float(phi),
                }
            )
    return pd.DataFrame(out)


def distortion_bins(cells: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    eligible = cells[cells["crossing_status"] == "crossing"].copy()
    corr_rows = []
    bin_rows = []
    for cohort in COHORT_ORDER:
        sub = eligible[eligible["cohort"] == cohort].copy()
        for x in ["child_interval_hours", "parent_slope_ara_per_hour", "ridge_fraction_of_observed_span"]:
            corr_rows.append(
                {
                    "cohort": cohort,
                    "x_variable": x,
                    "spearman_with_signed_offset": float(sub[[x, "signed_nearest_handover_offset"]].corr(method="spearman").iloc[0, 1]) if len(sub) >= 3 else np.nan,
                    "spearman_with_handover_distance": float(sub[[x, "handover_distance"]].corr(method="spearman").iloc[0, 1]) if len(sub) >= 3 else np.nan,
                    "cells": int(len(sub)),
                }
            )
        if len(sub) >= 4:
            sub["cycle_length_quartile"] = pd.qcut(sub["child_interval_hours"], q=4, labels=False, duplicates="drop") + 1
            for q, g in sub.groupby("cycle_length_quartile"):
                bin_rows.append(
                    {
                        "cohort": cohort,
                        "cycle_length_quartile": int(q),
                        "median_interval_hours": float(g["child_interval_hours"].median()),
                        "median_signed_offset": float(g["signed_nearest_handover_offset"].median()),
                        "median_handover_distance": float(g["handover_distance"].median()),
                        "cells": int(len(g)),
                    }
                )
    return pd.DataFrame(corr_rows), pd.DataFrame(bin_rows)


def experiment_metrics(cells: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (cohort, experiment), all_sub in cells.groupby(["cohort", "experiment"], sort=False):
        sub = all_sub[all_sub["crossing_status"] == "crossing"]
        rows.append(
            {
                "cohort": cohort,
                "experiment": experiment,
                "total_cells": int(len(all_sub)),
                "eligible_crossing_cells": int(len(sub)),
                "coverage": float(len(sub) / len(all_sub)),
                **circular_metrics(sub["child_phase"].to_numpy(float)),
            }
        )
    return pd.DataFrame(rows)


def threshold_scan(coord: pd.DataFrame) -> pd.DataFrame:
    """Post-result robustness view; it does not alter the frozen P=1 test."""
    thresholds = np.round(np.linspace(0.20, 1.80, 33), 3)
    rows = []
    grouped = list(coord.groupby(["cohort", "experiment", "cell_id"], sort=False))
    for ridge in thresholds:
        for cohort in COHORT_ORDER:
            phases = []
            total = 0
            for (c, _, _), g in grouped:
                if c != cohort:
                    continue
                total += 1
                g = g.sort_values("hours_elapsed")
                crossing, _ = first_upcrossing(g["hours_elapsed"].to_numpy(float), g["coordinate"].to_numpy(float), ridge=ridge)
                if crossing is not None:
                    phases.append(2.0 * crossing[2])
            m = circular_metrics(np.asarray(phases, dtype=float))
            rows.append(
                {
                    "ridge_threshold": float(ridge),
                    "cohort": cohort,
                    "eligible_crossing_cells": int(len(phases)),
                    "total_cells": int(total),
                    "coverage": float(len(phases) / total) if total else np.nan,
                    **m,
                }
            )
    return pd.DataFrame(rows)


def classify(metrics: pd.DataFrame) -> str:
    val = metrics[metrics["cohort"].isin(["holdout", "external"])].set_index("cohort")
    if len(val) != 2:
        return "insufficient validation cohorts"
    lock = {}
    stable = {}
    for cohort in ["holdout", "external"]:
        row = val.loc[cohort]
        phase_to_handover = min(row["mean_phase"], 2.0 - row["mean_phase"])
        lock[cohort] = bool(
            (row["p_time_offset_median_handover_distance"] <= 0.05 or row["p_time_offset_handover_score_H"] <= 0.05)
            and phase_to_handover <= 0.25
        )
        stable[cohort] = bool(row["p_time_offset_phase_concentration_R"] <= 0.05)
    phase_agreement = circular_distance(val.loc["holdout", "mean_phase"], val.loc["external", "mean_phase"])
    if all(lock.values()):
        return "child-handover lock"
    if all(stable.values()) and phase_agreement <= 0.25:
        return "stable distorted phase"
    if any(lock.values()) or any(stable.values()):
        return "cohort-specific geometry"
    return "no transferred phase lock"


def main():
    df = pd.read_csv(SOURCE)
    for col in ["generation_observation", "hours_elapsed", "maturity_A", "size_um2", "rpl13a_concentration"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    audit = profile_source(df)

    size_coord, size_anchor, size_anchors = build_coordinate(df, "size_um2")
    size_cells, size_traj = cell_crossings(size_coord, "size")
    schedules = {
        (cohort, experiment, cell_id): g.sort_values("hours_elapsed")["hours_elapsed"].to_numpy(float)
        for (cohort, experiment, cell_id), g in df.groupby(["cohort", "experiment", "cell_id"], sort=False)
    }
    size_nulls = run_nulls(size_cells, schedules, SEED)
    size_metrics = summarize(size_cells, size_nulls, "size")

    rpl_source = df[df["rpl13a_concentration"].notna()].copy()
    rpl_coord, rpl_anchor, rpl_anchors = build_coordinate(rpl_source, "rpl13a_concentration")
    rpl_cells, rpl_traj = cell_crossings(rpl_coord, "rpl_concentration_loss")
    rpl_schedules = {
        (cohort, experiment, cell_id): g.sort_values("hours_elapsed")["hours_elapsed"].to_numpy(float)
        for (cohort, experiment, cell_id), g in rpl_source.groupby(["cohort", "experiment", "cell_id"], sort=False)
    }
    rpl_nulls = run_nulls(rpl_cells, rpl_schedules, SEED + 1000)
    rpl_metrics = summarize(rpl_cells, rpl_nulls, "rpl_concentration_loss")
    # External Rpl is structurally unavailable, not a zero or failed crossing.
    rpl_metrics.loc[rpl_metrics["cohort"] == "external", :] = rpl_metrics.loc[rpl_metrics["cohort"] == "external", :].assign(
        total_cells=119, eligible_crossing_cells=0, coverage=0.0
    )

    phase_hist = pd.concat([make_histogram(size_cells, "size"), make_histogram(rpl_cells, "rpl_concentration_loss")], ignore_index=True)
    traj_summary = trajectory_summary(size_traj)
    examples = individual_examples(size_cells, size_traj)
    corr, bins = distortion_bins(size_cells)
    experiment_summary = experiment_metrics(size_cells)
    ridge_scan = threshold_scan(size_coord)

    null_summary_rows = []
    for (cohort, control), g in size_nulls.groupby(["cohort", "control"]):
        for metric in ["median_handover_distance", "handover_score_H", "phase_concentration_R"]:
            null_summary_rows.append(
                {
                    "coordinate_name": "size",
                    "cohort": cohort,
                    "control": control,
                    "metric": metric,
                    "q025": float(g[metric].quantile(0.025)),
                    "median": float(g[metric].median()),
                    "q975": float(g[metric].quantile(0.975)),
                    "replicates": int(len(g)),
                }
            )
    null_summary = pd.DataFrame(null_summary_rows)

    outcome = classify(size_metrics)
    anchors = {
        "size_development_median_terminal_log_growth": size_anchor,
        "size_development_geometric_terminal_fold": float(math.exp(size_anchor)),
        "size_ridge_fold_from_cell_start": float(math.exp(size_anchor / 2.0)),
        "rpl_development_median_terminal_log_loss": rpl_anchor,
        "rpl_ridge_concentration_fraction_of_start": float(math.exp(-rpl_anchor / 2.0)),
    }

    source_preview = df.head(10).copy()
    source_preview.to_csv(RESULTS / "T462_REVIEWED_SOURCE_PREVIEW.csv", index=False)
    audit.to_csv(RESULTS / "T462_SOURCE_AUDIT.csv", index=False)
    size_anchors.to_csv(RESULTS / "T462_SIZE_ANCHOR_CELLS.csv", index=False)
    rpl_anchors.to_csv(RESULTS / "T462_RPL_ANCHOR_CELLS.csv", index=False)
    size_cells.to_csv(RESULTS / "T462_SIZE_CELL_PHASES.csv", index=False)
    rpl_cells.to_csv(RESULTS / "T462_RPL_CELL_PHASES.csv", index=False)
    size_traj.to_csv(RESULTS / "T462_SIZE_TRAJECTORIES.csv", index=False)
    rpl_traj.to_csv(RESULTS / "T462_RPL_TRAJECTORIES.csv", index=False)
    size_nulls.to_csv(RESULTS / "T462_SIZE_NULL_DISTRIBUTIONS.csv", index=False)
    rpl_nulls.to_csv(RESULTS / "T462_RPL_NULL_DISTRIBUTIONS.csv", index=False)
    size_metrics.to_csv(RESULTS / "T462_SIZE_COHORT_METRICS.csv", index=False)
    rpl_metrics.to_csv(RESULTS / "T462_RPL_COHORT_METRICS.csv", index=False)
    phase_hist.to_csv(RESULTS / "T462_PHASE_HISTOGRAM.csv", index=False)
    traj_summary.to_csv(RESULTS / "T462_PARENT_TRAJECTORY_SUMMARY.csv", index=False)
    examples.to_csv(RESULTS / "T462_INDIVIDUAL_EXAMPLES.csv", index=False)
    corr.to_csv(RESULTS / "T462_DISTORTION_CORRELATIONS.csv", index=False)
    bins.to_csv(RESULTS / "T462_DISTORTION_BINS.csv", index=False)
    experiment_summary.to_csv(RESULTS / "T462_EXPERIMENT_METRICS.csv", index=False)
    ridge_scan.to_csv(RESULTS / "T462_RIDGE_THRESHOLD_SCAN.csv", index=False)
    null_summary.to_csv(RESULTS / "T462_NULL_SUMMARY.csv", index=False)

    result = {
        "test": "T462 parent ridge versus child handover phase lock",
        "seed": SEED,
        "null_replicates": N_NULL,
        "bootstrap_replicates": N_BOOT,
        "source": str(SOURCE),
        "anchors": anchors,
        "classification": outcome,
        "size_metrics": size_metrics.replace({np.nan: None}).to_dict(orient="records"),
        "rpl_metrics": rpl_metrics.replace({np.nan: None}).to_dict(orient="records"),
        "limitations": [
            "Parent state channels are sampled at child G1 boundaries, so within-cycle ridge times are linearly interpolated rather than directly observed.",
            "The size coordinate is a connection-facing parent proxy, not Time itself.",
            "Rpl13A is unavailable in the external cohort and cannot supply external confirmation.",
            "The final numeric G1 is not the exact physical instant of death.",
        ],
    }
    (RESULTS / "T462_RESULT.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps({"classification": outcome, "anchors": anchors, "size_metrics": result["size_metrics"]}, indent=2))


if __name__ == "__main__":
    main()
