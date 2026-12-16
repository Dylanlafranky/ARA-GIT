"""T463: test a Time-facing Te-ARA as an ordered within-cycle relation path.

The primary source is a public E. coli mother-machine dataset sampled every four
minutes.  All tested-cycle endpoints remain evaluation labels, never coordinate
normalisers.  Only numpy/pandas and the Python standard library are required.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
SOURCE = ROOT.parent / "T451_birth_to_death_source_inventory" / "source" / "dryad_ecoli"
DIVISION_FILE = SOURCE / "div2.1.csv"
LENGTH_FILE = SOURCE / "leng3.1.csv"
SEED = 4632026
N_NULL = 2000
FRAME_MINUTES = 4.0


@dataclass
class RawCycle:
    cohort: str
    folder: int
    slice_num: int
    cell_num: int
    cell_id: str
    cycle_order: int
    start_marker: int
    end_marker: int
    frames: np.ndarray
    sizes: np.ndarray
    duration_min: float
    parent_death_frame: float


def cohort_for(folder: int, cell_num: int) -> str:
    if cell_num == 1:
        return "Holdout Cell 1" if folder % 5 == 0 else "Development Cell 1"
    if cell_num == 2:
        return "Lineage transfer Cell 2"
    return "Lineage transfer Cell 3"


def extract_cycles(div: pd.DataFrame, length: pd.DataFrame) -> tuple[list[RawCycle], dict]:
    div_cols = [c for c in div.columns if c.startswith("Div")]
    len_cols = [c for c in length.columns if c.startswith("Size")]
    key_cols = ["Folder", "SliceNum", "CellNum"]
    if len(div_cols) != len(len_cols):
        raise ValueError("Division and length histories have different widths")

    left = div.set_index(key_cols).sort_index()
    right = length.set_index(key_cols).sort_index()
    if not left.index.equals(right.index):
        raise ValueError("Division and length keys do not align")

    audit = {
        "source_rows": int(len(left)),
        "unique_keys": int(left.index.nunique()),
        "history_intervals": int(len(div_cols)),
        "candidate_event_pairs": 0,
        "eligible_before_parent_rule": 0,
        "excluded_multi_boundary": 0,
        "excluded_missing_or_nonpositive_length": 0,
        "excluded_short_cycle": 0,
        "parents_under_five_cycles": 0,
        "cycles_removed_by_parent_rule": 0,
    }
    per_parent: list[tuple[tuple[int, int, int], list[RawCycle]]] = []

    for key in left.index:
        folder, slice_num, cell_num = map(int, key)
        drow = left.loc[key]
        lrow = right.loc[key]
        dvals = drow[div_cols].to_numpy(dtype=float)
        svals = lrow[len_cols].to_numpy(dtype=float)
        events = np.flatnonzero(np.isfinite(dvals) & (dvals > 0))
        parent_cycles: list[RawCycle] = []
        for p, q in zip(events[:-1], events[1:]):
            audit["candidate_event_pairs"] += 1
            if dvals[p] != 1 or dvals[q] != 1:
                audit["excluded_multi_boundary"] += 1
                continue
            start = int(p + 1)
            end = int(q)
            sizes = svals[start : end + 1]
            if sizes.size < 4:
                audit["excluded_short_cycle"] += 1
                continue
            if not np.all(np.isfinite(sizes)) or np.any(sizes <= 0):
                audit["excluded_missing_or_nonpositive_length"] += 1
                continue
            cycle = RawCycle(
                cohort=cohort_for(folder, cell_num),
                folder=folder,
                slice_num=slice_num,
                cell_num=cell_num,
                cell_id=f"F{folder:02d}_S{slice_num:02d}_C{cell_num}",
                cycle_order=len(parent_cycles),
                start_marker=int(p),
                end_marker=int(q),
                frames=np.arange(start, end + 1, dtype=int),
                sizes=sizes.astype(float),
                duration_min=float((q - p) * FRAME_MINUTES),
                parent_death_frame=float(drow.get("Death", np.nan)),
            )
            parent_cycles.append(cycle)
            audit["eligible_before_parent_rule"] += 1
        per_parent.append((key, parent_cycles))

    cycles: list[RawCycle] = []
    for _, parent_cycles in per_parent:
        if len(parent_cycles) < 5:
            audit["parents_under_five_cycles"] += 1
            audit["cycles_removed_by_parent_rule"] += len(parent_cycles)
            continue
        n = len(parent_cycles)
        for j, cycle in enumerate(parent_cycles):
            cycle.cycle_order = j
            cycles.append(cycle)
    audit["eligible_cycles"] = len(cycles)
    audit["eligible_parents"] = len({c.cell_id for c in cycles})
    return cycles, audit


def median3(values: np.ndarray) -> np.ndarray:
    return (
        pd.Series(values)
        .rolling(3, center=True, min_periods=1)
        .median()
        .to_numpy(dtype=float)
    )


def base_scales(cycles: list[RawCycle], smooth: bool = False) -> dict[str, float]:
    dev = [c for c in cycles if c.cohort == "Development Cell 1"]
    durations = np.array([c.duration_min for c in dev], dtype=float)
    growth = []
    for c in dev:
        sizes = median3(c.sizes) if smooth else c.sizes
        growth.append(math.log(sizes[-1] / sizes[0]))
    growth = np.asarray(growth, dtype=float)
    positive = growth[growth > 0]
    if not len(positive):
        raise ValueError("No positive development growth scale")
    return {
        "tau_star_minutes": float(np.median(durations)),
        "g_star_log_growth": float(np.median(positive)),
    }


def raw_path(cycle: RawCycle, scales: dict[str, float], smooth: bool = False) -> dict:
    sizes = median3(cycle.sizes) if smooth else cycle.sizes.copy()
    tau = scales["tau_star_minutes"]
    growth_scale = scales["g_star_log_growth"]
    elapsed = (cycle.frames - cycle.start_marker) * FRAME_MINUTES
    movement = elapsed / tau
    connection = np.log(sizes / sizes[0]) / growth_scale
    points = np.column_stack([np.r_[0.0, movement], np.r_[0.0, connection]])
    deltas = np.diff(points, axis=0)
    arc_inc = np.sqrt(np.sum(deltas * deltas, axis=1))
    l1_inc = np.abs(deltas).sum(axis=1)
    arc = np.cumsum(arc_inc)
    l1 = np.cumsum(l1_inc)
    net = np.sqrt(movement * movement + connection * connection)
    area = 0.5 * float(np.sum(points[:-1, 0] * points[1:, 1] - points[1:, 0] * points[:-1, 1]))
    phase = 2.0 * (cycle.frames - cycle.start_marker) / (cycle.end_marker - cycle.start_marker)
    return {
        "sizes": sizes,
        "elapsed": elapsed,
        "phase": phase,
        "movement": movement,
        "connection": connection,
        "arc": arc,
        "l1": l1,
        "net": net,
        "area": area,
        "dc": np.diff(connection),
    }


def full_scales(cycles: list[RawCycle], smooth: bool = False) -> dict[str, float]:
    scales = base_scales(cycles, smooth=smooth)
    dev_paths = [raw_path(c, scales, smooth=smooth) for c in cycles if c.cohort == "Development Cell 1"]
    scales.update(
        {
            "arc_star": float(np.median([p["arc"][-1] for p in dev_paths])),
            "l1_star": float(np.median([p["l1"][-1] for p in dev_paths])),
            "net_star": float(np.median([p["net"][-1] for p in dev_paths])),
        }
    )
    return scales


def first_crossing(phase: np.ndarray, coordinate: np.ndarray, threshold: float = 1.0) -> float:
    p = np.r_[0.0, phase]
    x = np.r_[0.0, coordinate]
    hits = np.flatnonzero(x >= threshold)
    if not len(hits):
        return float("nan")
    j = int(hits[0])
    if j == 0:
        return 0.0
    x0, x1 = x[j - 1], x[j]
    if x1 == x0:
        return float(p[j])
    w = (threshold - x0) / (x1 - x0)
    return float(p[j - 1] + w * (p[j] - p[j - 1]))


def build_coordinates(
    cycles: list[RawCycle], scales: dict[str, float], smooth: bool = False
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, dict]]:
    endpoint_rows: list[dict] = []
    step_rows: list[dict] = []
    path_cache: dict[str, dict] = {}
    parent_counts = pd.Series([c.cell_id for c in cycles]).value_counts().to_dict()

    for c in cycles:
        p = raw_path(c, scales, smooth=smooth)
        coords = {
            "clock": 2.0 * p["movement"],
            "length": 2.0 * p["connection"],
            "additive": 2.0 * p["l1"] / scales["l1_star"],
            "net": 2.0 * p["net"] / scales["net_star"],
            "relation": 2.0 * p["arc"] / scales["arc_star"],
        }
        n_parent = int(parent_counts[c.cell_id])
        parent_phase = 0.0 if n_parent == 1 else 2.0 * c.cycle_order / (n_parent - 1)
        net_end = float(p["net"][-1])
        row = {
            "cohort": c.cohort,
            "folder": c.folder,
            "slice_num": c.slice_num,
            "cell_num": c.cell_num,
            "cell_id": c.cell_id,
            "cycle_order": c.cycle_order,
            "parent_cycle_count": n_parent,
            "parent_phase": parent_phase,
            "start_marker": c.start_marker,
            "end_marker": c.end_marker,
            "duration_min": c.duration_min,
            "states": len(c.frames),
            "net_log_growth": float(math.log(p["sizes"][-1] / p["sizes"][0])),
            "signed_area": p["area"],
            "tortuosity": float(p["arc"][-1] / net_end) if net_end > 0 else float("nan"),
        }
        for name, values in coords.items():
            row[f"{name}_end"] = float(values[-1])
            row[f"{name}_closure_error"] = float(abs(values[-1] - 2.0))
            row[f"{name}_ridge_phase"] = first_crossing(p["phase"], values, 1.0)
        endpoint_rows.append(row)

        path_key = f"{c.cell_id}_K{c.cycle_order:03d}"
        path_cache[path_key] = {"cycle": c, "path": p, "coords": coords}
        for j in range(len(c.frames)):
            step = {
                "path_id": path_key,
                "cohort": c.cohort,
                "folder": c.folder,
                "cell_id": c.cell_id,
                "cell_num": c.cell_num,
                "cycle_order": c.cycle_order,
                "frame": int(c.frames[j]),
                "physical_phase": float(p["phase"][j]),
                "elapsed_min": float(p["elapsed"][j]),
                "length": float(p["sizes"][j]),
                "movement_scaled": float(p["movement"][j]),
                "connection_scaled": float(p["connection"][j]),
                "frames_to_division": int(c.end_marker - c.frames[j]),
                "division_within_8min": int(c.end_marker - c.frames[j] <= 2),
            }
            for name, values in coords.items():
                step[name] = float(values[j])
            step_rows.append(step)
    return pd.DataFrame(endpoint_rows), pd.DataFrame(step_rows), path_cache


def fit_logistic(x: np.ndarray, y: np.ndarray) -> dict:
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    mean = float(np.mean(x))
    scale = float(np.std(x)) or 1.0
    z = (x - mean) / scale
    X = np.column_stack([np.ones(len(z)), z])
    beta = np.zeros(2, dtype=float)
    penalty = np.diag([1e-8, 1e-4])
    for _ in range(100):
        eta = np.clip(X @ beta, -35, 35)
        p = 1.0 / (1.0 + np.exp(-eta))
        w = np.maximum(p * (1.0 - p), 1e-8)
        h = X.T @ (X * w[:, None]) + penalty
        g = X.T @ (y - p) - penalty @ beta
        step = np.linalg.solve(h, g)
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return {"mean": mean, "scale": scale, "beta": beta.tolist()}


def predict_logistic(model: dict, x: np.ndarray) -> np.ndarray:
    z = (np.asarray(x, float) - model["mean"]) / model["scale"]
    eta = np.clip(model["beta"][0] + model["beta"][1] * z, -35, 35)
    return 1.0 / (1.0 + np.exp(-eta))


def auc_score(y: np.ndarray, score: np.ndarray) -> float:
    y = np.asarray(y, int)
    score = np.asarray(score, float)
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    if n1 == 0 or n0 == 0:
        return float("nan")
    ranks = pd.Series(score).rank(method="average").to_numpy(float)
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def event_metrics(steps: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    methods = ["clock", "length", "additive", "net", "relation"]
    train = steps[(steps.cohort == "Development Cell 1") & (steps.frames_to_division > 0)].copy()
    models = {m: fit_logistic(train[m].to_numpy(), train.division_within_8min.to_numpy()) for m in methods}
    rows = []
    for cohort, frame in steps[steps.frames_to_division > 0].groupby("cohort"):
        y = frame.division_within_8min.to_numpy(int)
        for method in methods:
            pred = predict_logistic(models[method], frame[method].to_numpy(float))
            rows.append(
                {
                    "cohort": cohort,
                    "method": method,
                    "states": int(len(frame)),
                    "positive_states": int(y.sum()),
                    "prevalence": float(y.mean()),
                    "brier": float(np.mean((pred - y) ** 2)),
                    "auroc": auc_score(y, pred),
                }
            )
    return pd.DataFrame(rows), models


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    x = pd.Series(x).rank(method="average").to_numpy(float)
    y = pd.Series(y).rank(method="average").to_numpy(float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def parent_correlations(endpoints: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    rows = []
    for (cohort, cell_id), frame in endpoints.groupby(["cohort", "cell_id"]):
        rows.append(
            {
                "cohort": cohort,
                "cell_id": cell_id,
                "cycles": int(len(frame)),
                "rho_relation_end": spearman(frame.parent_phase.to_numpy(), frame.relation_end.to_numpy()),
                "rho_ridge_phase": spearman(frame.parent_phase.to_numpy(), frame.relation_ridge_phase.to_numpy()),
                "rho_signed_area": spearman(frame.parent_phase.to_numpy(), frame.signed_area.to_numpy()),
                "rho_tortuosity": spearman(frame.parent_phase.to_numpy(), frame.tortuosity.to_numpy()),
            }
        )
    cell = pd.DataFrame(rows)
    summary = {
        cohort: float(np.nanmedian(frame.rho_relation_end))
        for cohort, frame in cell.groupby("cohort")
    }
    return cell, summary


def parent_curves(endpoints: pd.DataFrame) -> pd.DataFrame:
    bins = np.linspace(0, 2, 11)
    tmp = endpoints.copy()
    tmp["parent_bin"] = pd.cut(tmp.parent_phase, bins=bins, include_lowest=True, labels=False)
    rows = []
    for (cohort, b), frame in tmp.groupby(["cohort", "parent_bin"], observed=True):
        b = int(b)
        for feature in ["relation_end", "relation_ridge_phase", "signed_area", "tortuosity"]:
            vals = frame[feature].dropna().to_numpy(float)
            if len(vals):
                rows.append(
                    {
                        "cohort": cohort,
                        "parent_bin": b,
                        "parent_phase_mid": float((bins[b] + bins[b + 1]) / 2),
                        "feature": feature,
                        "median": float(np.median(vals)),
                        "q25": float(np.quantile(vals, 0.25)),
                        "q75": float(np.quantile(vals, 0.75)),
                        "cycles": int(len(vals)),
                    }
                )
    return pd.DataFrame(rows)


def closure_metrics(endpoints: pd.DataFrame) -> pd.DataFrame:
    methods = ["clock", "length", "additive", "net", "relation"]
    rows = []
    for cohort, frame in endpoints.groupby("cohort"):
        for method in methods:
            err = frame[f"{method}_closure_error"].to_numpy(float)
            ridge = frame[f"{method}_ridge_phase"].to_numpy(float)
            rows.append(
                {
                    "cohort": cohort,
                    "method": method,
                    "parents": int(frame.cell_id.nunique()),
                    "cycles": int(len(frame)),
                    "closure_mae": float(np.mean(err)),
                    "closure_median_abs_error": float(np.median(err)),
                    "median_endpoint": float(np.median(frame[f"{method}_end"])),
                    "ridge_coverage": float(np.isfinite(ridge).mean()),
                    "median_ridge_phase": float(np.nanmedian(ridge)),
                }
            )
    return pd.DataFrame(rows)


def folder_bootstrap(endpoints: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for cohort, frame in endpoints.groupby("cohort"):
        grouped = (
            frame.groupby("folder")
            .agg(
                cycles=("cell_id", "size"),
                relation_sum=("relation_closure_error", "sum"),
                clock_sum=("clock_closure_error", "sum"),
                length_sum=("length_closure_error", "sum"),
            )
            .reset_index(drop=True)
        )
        n = len(grouped)
        draw = rng.integers(0, n, size=(N_NULL, n))
        counts = grouped.cycles.to_numpy(float)[draw].sum(axis=1)
        mae_r_all = grouped.relation_sum.to_numpy(float)[draw].sum(axis=1) / counts
        mae_c_all = grouped.clock_sum.to_numpy(float)[draw].sum(axis=1) / counts
        mae_l_all = grouped.length_sum.to_numpy(float)[draw].sum(axis=1) / counts
        for rep, (mae_r, mae_c, mae_l) in enumerate(zip(mae_r_all, mae_c_all, mae_l_all)):
            rows.append(
                {
                    "cohort": cohort,
                    "replicate": rep,
                    "gain_vs_clock": (mae_c - mae_r) / mae_c if mae_c else float("nan"),
                    "gain_vs_length": (mae_l - mae_r) / mae_l if mae_l else float("nan"),
                }
            )
    return pd.DataFrame(rows)


def shuffled_area_and_ridge(
    cycle_paths: list[dict], arc_star: float, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    groups: dict[int, list[dict]] = {}
    for item in cycle_paths:
        n = len(item["path"]["dc"])
        groups.setdefault(n, []).append(item)
    area_null = np.empty(N_NULL, dtype=float)
    ridge_null = np.empty(N_NULL, dtype=float)
    for rep in range(N_NULL):
        areas = []
        ridges = []
        for n_inc, items in groups.items():
            if n_inc == 0:
                continue
            dc = np.stack([it["path"]["dc"] for it in items])
            order = np.argsort(rng.random(dc.shape), axis=1)
            perm = np.take_along_axis(dc, order, axis=1)
            ccur = np.cumsum(perm, axis=1)
            cprev = np.column_stack([np.zeros(len(items)), ccur[:, :-1]])
            dm = FRAME_MINUTES / items[0]["scales"]["tau_star_minutes"]
            k = np.arange(1, n_inc + 1, dtype=float)[None, :]
            mprev = k * dm
            mcur = (k + 1.0) * dm
            area = 0.5 * np.sum(mprev * ccur - mcur * cprev, axis=1)
            areas.append(area)

            initial = np.full((len(items), 1), dm)
            arc_increments = np.column_stack([initial, np.sqrt(dm * dm + perm * perm)])
            cumulative = np.cumsum(arc_increments, axis=1)
            threshold = arc_star / 2.0
            crossed = cumulative >= threshold
            has = crossed.any(axis=1)
            idx = np.argmax(crossed, axis=1)
            row = np.arange(len(items))
            prev = np.where(idx == 0, 0.0, cumulative[row, np.maximum(idx - 1, 0)])
            cur = cumulative[row, idx]
            n_states = n_inc + 1.0
            phase_prev = 2.0 * idx / n_states
            phase_cur = 2.0 * (idx + 1.0) / n_states
            with np.errstate(divide="ignore", invalid="ignore"):
                frac = np.where(cur > prev, (threshold - prev) / (cur - prev), 0.0)
            ridge = phase_prev + frac * (phase_cur - phase_prev)
            ridge[~has] = np.nan
            ridges.append(ridge)
        area_null[rep] = float(np.median(np.concatenate(areas)))
        ridge_null[rep] = float(np.nanmedian(np.concatenate(ridges)))
    return area_null, ridge_null


def parent_order_null(endpoints: pd.DataFrame, rng: np.random.Generator) -> np.ndarray:
    cells = [frame.copy() for _, frame in endpoints.groupby("cell_id")]
    rho_by_cell = np.empty((len(cells), N_NULL), dtype=float)
    for row, frame in enumerate(cells):
        x = pd.Series(frame.parent_phase.to_numpy(float)).rank(method="average").to_numpy(float).copy()
        y = pd.Series(frame.relation_end.to_numpy(float)).rank(method="average").to_numpy(float).copy()
        x -= x.mean()
        y -= y.mean()
        denom = math.sqrt(float(np.sum(x * x) * np.sum(y * y)))
        if denom == 0:
            rho_by_cell[row] = np.nan
            continue
        order = np.argsort(rng.random((N_NULL, len(y))), axis=1)
        rho_by_cell[row] = (y[order] @ x) / denom
    return np.nanmedian(rho_by_cell, axis=0)


def empirical_two_sided(observed: float, null: np.ndarray) -> float:
    centre = float(np.median(null))
    extreme = int(np.sum(np.abs(null - centre) >= abs(observed - centre)))
    return float((extreme + 1) / (len(null) + 1))


def cohort_summary(
    endpoints: pd.DataFrame,
    closure: pd.DataFrame,
    event: pd.DataFrame,
    parent_rho: dict[str, float],
) -> pd.DataFrame:
    rows = []
    for cohort, frame in endpoints.groupby("cohort"):
        cm = closure[(closure.cohort == cohort) & (closure.method == "relation")].iloc[0]
        cc = closure[(closure.cohort == cohort) & (closure.method == "clock")].iloc[0]
        cl = closure[(closure.cohort == cohort) & (closure.method == "length")].iloc[0]
        er = event[(event.cohort == cohort) & (event.method == "relation")].iloc[0]
        ec = event[(event.cohort == cohort) & (event.method == "clock")].iloc[0]
        el = event[(event.cohort == cohort) & (event.method == "length")].iloc[0]
        rows.append(
            {
                "cohort": cohort,
                "parents": int(frame.cell_id.nunique()),
                "cycles": int(len(frame)),
                "relation_closure_mae": float(cm.closure_mae),
                "clock_closure_mae": float(cc.closure_mae),
                "length_closure_mae": float(cl.closure_mae),
                "relation_gain_vs_clock": float((cc.closure_mae - cm.closure_mae) / cc.closure_mae),
                "relation_gain_vs_length": float((cl.closure_mae - cm.closure_mae) / cl.closure_mae),
                "relation_ridge_phase": float(cm.median_ridge_phase),
                "relation_brier": float(er.brier),
                "clock_brier": float(ec.brier),
                "length_brier": float(el.brier),
                "relation_brier_gain_vs_clock": float((ec.brier - er.brier) / ec.brier),
                "relation_brier_gain_vs_length": float((el.brier - er.brier) / el.brier),
                "relation_auroc": float(er.auroc),
                "clock_auroc": float(ec.auroc),
                "length_auroc": float(el.auroc),
                "median_signed_area": float(np.median(frame.signed_area)),
                "median_tortuosity": float(np.median(frame.tortuosity)),
                "median_parent_rho_relation_end": float(parent_rho[cohort]),
            }
        )
    return pd.DataFrame(rows)


def select_examples(paths: dict[str, dict], endpoints: pd.DataFrame) -> pd.DataFrame:
    selected = []
    for cohort, frame in endpoints.groupby("cohort"):
        target = float(frame.duration_min.median())
        candidates = frame.assign(distance=(frame.duration_min - target).abs()).sort_values(
            ["distance", "cell_id", "cycle_order"]
        )
        for _, row in candidates.head(2).iterrows():
            key = f"{row.cell_id}_K{int(row.cycle_order):03d}"
            item = paths[key]
            c = item["cycle"]
            p = item["path"]
            coords = item["coords"]
            for j in range(len(c.frames)):
                selected.append(
                    {
                        "path_id": key,
                        "cohort": cohort,
                        "physical_phase": float(p["phase"][j]),
                        "elapsed_min": float(p["elapsed"][j]),
                        "movement_scaled": float(p["movement"][j]),
                        "connection_scaled": float(p["connection"][j]),
                        "clock": float(coords["clock"][j]),
                        "length": float(coords["length"][j]),
                        "additive": float(coords["additive"][j]),
                        "net": float(coords["net"][j]),
                        "relation": float(coords["relation"][j]),
                    }
                )
    return pd.DataFrame(selected)


def ridge_histogram(endpoints: pd.DataFrame) -> pd.DataFrame:
    bins = np.linspace(0, 2, 21)
    rows = []
    for cohort, frame in endpoints.groupby("cohort"):
        vals = frame.relation_ridge_phase.dropna().to_numpy(float)
        counts, edges = np.histogram(vals, bins=bins)
        for i, count in enumerate(counts):
            rows.append(
                {
                    "cohort": cohort,
                    "phase_bin_mid": float((edges[i] + edges[i + 1]) / 2),
                    "cycles": int(count),
                    "share": float(count / len(vals)) if len(vals) else 0.0,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    div = pd.read_csv(DIVISION_FILE)
    length = pd.read_csv(LENGTH_FILE)
    cycles, audit = extract_cycles(div, length)
    print(f"extracted parents={audit['eligible_parents']} cycles={audit['eligible_cycles']}", flush=True)

    scales = full_scales(cycles, smooth=False)
    endpoints, steps, paths = build_coordinates(cycles, scales, smooth=False)
    closure = closure_metrics(endpoints)
    event, event_models = event_metrics(steps)
    parent_cells, parent_rho = parent_correlations(endpoints)
    parent_curve = parent_curves(endpoints)
    bootstrap = folder_bootstrap(endpoints, rng)
    summary = cohort_summary(endpoints, closure, event, parent_rho)
    print("primary coordinates, event models, parent curves and bootstrap complete", flush=True)

    smooth_scales = full_scales(cycles, smooth=True)
    smooth_endpoints, smooth_steps, _ = build_coordinates(cycles, smooth_scales, smooth=True)
    smooth_closure = closure_metrics(smooth_endpoints)
    smooth_event, _ = event_metrics(smooth_steps)
    smooth_parent_cells, smooth_parent_rho = parent_correlations(smooth_endpoints)
    sensitivity_rows = []
    for cohort in sorted(endpoints.cohort.unique()):
        for analysis, e, c, ev, pr in [
            ("raw length", endpoints, closure, event, parent_rho),
            ("3-point median length", smooth_endpoints, smooth_closure, smooth_event, smooth_parent_rho),
        ]:
            cm = c[(c.cohort == cohort) & (c.method == "relation")].iloc[0]
            em = ev[(ev.cohort == cohort) & (ev.method == "relation")].iloc[0]
            sensitivity_rows.append(
                {
                    "cohort": cohort,
                    "analysis": analysis,
                    "relation_closure_mae": float(cm.closure_mae),
                    "relation_ridge_phase": float(cm.median_ridge_phase),
                    "relation_brier": float(em.brier),
                    "relation_auroc": float(em.auroc),
                    "parent_rho_relation_end": float(pr[cohort]),
                }
            )
    sensitivity = pd.DataFrame(sensitivity_rows)
    print("fixed 3-point sensitivity complete", flush=True)

    holdout_items = []
    for key, item in paths.items():
        if item["cycle"].cohort == "Holdout Cell 1":
            holdout_items.append({**item, "scales": scales})
    area_null, ridge_null = shuffled_area_and_ridge(holdout_items, scales["arc_star"], rng)
    print("within-cycle order null complete", flush=True)
    holdout = endpoints[endpoints.cohort == "Holdout Cell 1"]
    observed_area = float(np.median(holdout.signed_area))
    observed_ridge = float(np.nanmedian(holdout.relation_ridge_phase))
    area_p = empirical_two_sided(observed_area, area_null)
    ridge_p = empirical_two_sided(observed_ridge, ridge_null)
    area_null_frame = pd.DataFrame(
        {
            "replicate": np.arange(N_NULL),
            "median_signed_area": area_null,
            "median_ridge_phase": ridge_null,
        }
    )

    parent_null = parent_order_null(holdout, rng)
    print("parent cycle-order null complete", flush=True)
    parent_observed = parent_rho["Holdout Cell 1"]
    parent_p = empirical_two_sided(parent_observed, parent_null)
    parent_null_frame = pd.DataFrame(
        {"replicate": np.arange(N_NULL), "median_cell_rho_relation_end": parent_null}
    )

    # Explicit reversal check on every path.  Amount is identical by construction;
    # polygonal signed area changes sign when point order is reversed.
    reversal_rows = []
    max_amount_error = 0.0
    max_area_flip_error = 0.0
    for key, item in paths.items():
        p = item["path"]
        points = np.column_stack([np.r_[0.0, p["movement"]], np.r_[0.0, p["connection"]]])
        rev = points[::-1].copy()
        rev -= rev[0]
        rev_d = np.diff(rev, axis=0)
        amount_rev = float(np.sqrt(np.sum(rev_d * rev_d, axis=1)).sum())
        area_rev = 0.5 * float(np.sum(rev[:-1, 0] * rev[1:, 1] - rev[1:, 0] * rev[:-1, 1]))
        amount_error = abs(amount_rev - float(p["arc"][-1]))
        area_error = abs(area_rev + float(p["area"]))
        max_amount_error = max(max_amount_error, amount_error)
        max_area_flip_error = max(max_area_flip_error, area_error)
        if len(reversal_rows) < 200:
            reversal_rows.append(
                {
                    "path_id": key,
                    "cohort": item["cycle"].cohort,
                    "forward_amount": float(p["arc"][-1]),
                    "reverse_amount": amount_rev,
                    "forward_area": float(p["area"]),
                    "reverse_area": area_rev,
                }
            )
    reversal = pd.DataFrame(reversal_rows)

    dev_ridge = float(summary.loc[summary.cohort == "Development Cell 1", "relation_ridge_phase"].iloc[0])
    hold = summary.loc[summary.cohort == "Holdout Cell 1"].iloc[0]
    line2 = summary.loc[summary.cohort == "Lineage transfer Cell 2"].iloc[0]
    line3 = summary.loc[summary.cohort == "Lineage transfer Cell 3"].iloc[0]
    gate1 = hold.relation_gain_vs_clock >= 0.05 and hold.relation_gain_vs_length >= 0.05
    gate2 = (
        hold.relation_brier_gain_vs_clock >= 0.02
        and hold.relation_brier_gain_vs_length >= 0.02
        and hold.relation_auroc >= min(hold.clock_auroc, hold.length_auroc)
    )
    gate3 = all(
        row.relation_gain_vs_clock > 0 and row.relation_gain_vs_length > 0
        for row in [line2, line3]
    )
    gate4 = (
        abs(hold.relation_ridge_phase - dev_ridge) <= 0.15
        and abs(line2.relation_ridge_phase - dev_ridge) <= 0.25
        and abs(line3.relation_ridge_phase - dev_ridge) <= 0.25
    )
    lo_area, hi_area = np.quantile(area_null, [0.025, 0.975])
    gate5 = (
        (observed_area < lo_area or observed_area > hi_area)
        and max_amount_error < 1e-10
        and max_area_flip_error < 1e-10
    )
    signs = [np.sign(parent_rho[c]) for c in ["Development Cell 1", "Holdout Cell 1", "Lineage transfer Cell 2", "Lineage transfer Cell 3"]]
    lo_parent, hi_parent = np.quantile(parent_null, [0.025, 0.975])
    gate6 = len(set(signs)) == 1 and signs[0] != 0 and (parent_observed < lo_parent or parent_observed > hi_parent)
    gates = [gate1, gate2, gate3, gate4, gate5, gate6]

    examples = select_examples(paths, endpoints)
    ridge_hist = ridge_histogram(endpoints)
    audit_rows = [
        {"metric": key, "value": value}
        for key, value in audit.items()
    ]
    audit_rows.extend(
        [
            {"metric": "tau_star_minutes", "value": scales["tau_star_minutes"]},
            {"metric": "g_star_log_growth", "value": scales["g_star_log_growth"]},
            {"metric": "arc_star", "value": scales["arc_star"]},
            {"metric": "l1_star", "value": scales["l1_star"]},
            {"metric": "net_star", "value": scales["net_star"]},
        ]
    )
    source_audit = pd.DataFrame(audit_rows)

    result = {
        "test": "T463_time_te_ara_cycle_path",
        "seed": SEED,
        "null_replicates": N_NULL,
        "source": {
            "doi": "10.5061/dryad.m5576kb",
            "division_file": "analysis/irrationality_di_ara/T451_birth_to_death_source_inventory/source/dryad_ecoli/div2.1.csv",
            "length_file": "analysis/irrationality_di_ara/T451_birth_to_death_source_inventory/source/dryad_ecoli/leng3.1.csv",
            "frame_minutes": FRAME_MINUTES,
        },
        "scales": scales,
        "smooth_scales": smooth_scales,
        "audit": audit,
        "cohorts": summary.to_dict(orient="records"),
        "holdout_order_null": {
            "observed_median_signed_area": observed_area,
            "null_q025": float(lo_area),
            "null_median": float(np.median(area_null)),
            "null_q975": float(hi_area),
            "empirical_two_sided_p": area_p,
            "observed_median_ridge_phase": observed_ridge,
            "ridge_null_median": float(np.median(ridge_null)),
            "ridge_empirical_two_sided_p": ridge_p,
        },
        "parent_order_null": {
            "observed_median_cell_rho": parent_observed,
            "null_q025": float(lo_parent),
            "null_median": float(np.median(parent_null)),
            "null_q975": float(hi_parent),
            "empirical_two_sided_p": parent_p,
        },
        "reversal": {
            "max_path_amount_error": max_amount_error,
            "max_area_sign_flip_error": max_area_flip_error,
        },
        "gates": {f"G{i+1}": bool(value) for i, value in enumerate(gates)},
        "gates_passed": int(sum(gates)),
        "interpretation": (
            "strong within-source candidate"
            if sum(gates) == 6
            else "transferable candidate"
            if sum(gates) >= 4
            else "local within-cycle geometry"
            if sum(gates) >= 2
            else "no recovered Time-facing relation"
        ),
        "event_models": event_models,
    }

    endpoints.to_csv(RESULTS / "T463_CYCLE_METRICS.csv", index=False)
    steps.to_csv(RESULTS / "T463_STEP_COORDINATES.csv", index=False)
    closure.to_csv(RESULTS / "T463_CLOSURE_METRICS.csv", index=False)
    event.to_csv(RESULTS / "T463_EVENT_METRICS.csv", index=False)
    parent_cells.to_csv(RESULTS / "T463_PARENT_CELL_CORRELATIONS.csv", index=False)
    parent_curve.to_csv(RESULTS / "T463_PARENT_CURVES.csv", index=False)
    bootstrap.to_csv(RESULTS / "T463_FOLDER_BOOTSTRAP.csv", index=False)
    summary.to_csv(RESULTS / "T463_COHORT_SUMMARY.csv", index=False)
    sensitivity.to_csv(RESULTS / "T463_SENSITIVITY.csv", index=False)
    area_null_frame.to_csv(RESULTS / "T463_WITHIN_CYCLE_NULL.csv", index=False)
    parent_null_frame.to_csv(RESULTS / "T463_PARENT_ORDER_NULL.csv", index=False)
    reversal.to_csv(RESULTS / "T463_REVERSAL_EXAMPLES.csv", index=False)
    examples.to_csv(RESULTS / "T463_EXAMPLE_PATHS.csv", index=False)
    ridge_hist.to_csv(RESULTS / "T463_RIDGE_HISTOGRAM.csv", index=False)
    source_audit.to_csv(RESULTS / "T463_SOURCE_AUDIT.csv", index=False)
    (RESULTS / "T463_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(json.dumps({
        "eligible_parents": audit["eligible_parents"],
        "eligible_cycles": audit["eligible_cycles"],
        "scales": scales,
        "gates": result["gates"],
        "gates_passed": result["gates_passed"],
        "interpretation": result["interpretation"],
    }, indent=2))


if __name__ == "__main__":
    main()
