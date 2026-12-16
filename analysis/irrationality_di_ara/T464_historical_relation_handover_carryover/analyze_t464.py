"""T464: historical relation carryover through exact natural handovers."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
T463 = ROOT.parent / "T463_time_te_ara_cycle_path" / "results"
RAW_SOURCE = ROOT.parent / "T451_birth_to_death_source_inventory" / "source" / "dryad_ecoli" / "leng3.1.csv"
SEED = 4642026
N_NULL = 2000
LAMBDA = 1.0

BASE_FEATURES = ["current_duration_min", "current_log_start", "current_log_end", "current_net_log_growth", "current_parent_phase"]
MODEL_FEATURES = {
    "State baseline": BASE_FEATURES,
    "Baseline + excess": BASE_FEATURES + ["current_excess_scaled"],
    "Baseline + orientation": BASE_FEATURES + ["current_area_scaled"],
    "Baseline + historical pair": BASE_FEATURES + ["current_excess_scaled", "current_area_scaled"],
}
OUTCOMES = [
    "next_excess_scaled",
    "next_area_scaled",
    "next_duration_min",
    "next_net_log_growth",
    "next_early_growth_8min",
    "handover_reset_log",
]


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    x = pd.Series(np.asarray(x, float)).rank(method="average").to_numpy(float)
    y = pd.Series(np.asarray(y, float)).rank(method="average").to_numpy(float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def fit_ridge(frame: pd.DataFrame, features: list[str], outcome: str) -> dict:
    x = frame[features].to_numpy(float)
    y = frame[outcome].to_numpy(float)
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1.0
    z = (x - mean) / scale
    y_mean = float(y.mean())
    beta = np.linalg.solve(z.T @ z + LAMBDA * np.eye(z.shape[1]), z.T @ (y - y_mean))
    return {"features": features, "mean": mean.tolist(), "scale": scale.tolist(), "y_mean": y_mean, "beta": beta.tolist(), "lambda": LAMBDA}


def predict(model: dict, frame: pd.DataFrame) -> np.ndarray:
    x = frame[model["features"]].to_numpy(float)
    z = (x - np.asarray(model["mean"])) / np.asarray(model["scale"])
    return float(model["y_mean"]) + z @ np.asarray(model["beta"])


def score(y: np.ndarray, p: np.ndarray) -> tuple[float, float]:
    y = np.asarray(y, float)
    p = np.asarray(p, float)
    mae = float(np.mean(np.abs(y - p)))
    denom = float(np.sum((y - y.mean()) ** 2))
    r2 = float(1.0 - np.sum((y - p) ** 2) / denom) if denom > 0 else float("nan")
    return mae, r2


def load_cycle_features() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    cycles = pd.read_csv(T463 / "T463_CYCLE_METRICS.csv")
    steps = pd.read_csv(T463 / "T463_STEP_COORDINATES.csv")
    result = json.loads((T463 / "T463_RESULT.json").read_text(encoding="utf-8"))
    scales = result["scales"]

    # T463's exported `length` field is the length-only ARA coordinate because
    # that name overwrote the temporary raw-size field during export. Reload the
    # physical lengths by exact source identity and zero-based frame instead of
    # treating the coordinate as micrometres.
    raw = pd.read_csv(RAW_SOURCE)
    size_cols = [c for c in raw.columns if c.startswith("Size")]
    raw_map = {
        (int(r.Folder), int(r.SliceNum), int(r.CellNum)): r[size_cols].to_numpy(float)
        for _, r in raw.iterrows()
    }
    cycles["path_id"] = cycles.cell_id + "_K" + cycles.cycle_order.astype(int).map(lambda x: f"{x:03d}")
    path_keys = cycles.set_index("path_id")[["folder", "slice_num", "cell_num"]].to_dict("index")
    steps = steps.sort_values(["cohort", "cell_id", "cycle_order", "frame"]).copy()
    steps["length_coordinate"] = steps["length"]
    physical = []
    for row in steps.itertuples(index=False):
        key_row = path_keys[row.path_id]
        values = raw_map[(int(key_row["folder"]), int(key_row["slice_num"]), int(key_row["cell_num"]))]
        physical.append(float(values[int(row.frame)]))
    steps["raw_length"] = physical
    if not np.all(np.isfinite(steps.raw_length)) or np.any(steps.raw_length <= 0):
        raise ValueError("Exact T463-eligible step frames did not recover positive physical lengths")
    endpoints = steps.groupby(["cohort", "cell_id", "cycle_order"], as_index=False).agg(
        start_length=("raw_length", "first"),
        end_length=("raw_length", "last"),
        first_elapsed=("elapsed_min", "first"),
        last_elapsed=("elapsed_min", "last"),
    )
    cycles = cycles.merge(endpoints, on=["cohort", "cell_id", "cycle_order"], how="left", validate="one_to_one")
    cycles["arc_raw"] = cycles.relation_end * float(scales["arc_star"]) / 2.0
    cycles["net_raw"] = cycles.net_end * float(scales["net_star"]) / 2.0
    cycles["excess_raw"] = np.maximum(cycles.arc_raw - cycles.net_raw, 0.0)
    dev = cycles[cycles.cohort.eq("Development Cell 1")]
    positive = dev.loc[dev.excess_raw > 0, "excess_raw"]
    excess_star = float(positive.median())
    area_star = float(dev.signed_area.abs().replace(0, np.nan).median())
    cycles["excess_scaled"] = cycles.excess_raw / excess_star
    cycles["area_scaled"] = cycles.signed_area / area_star
    cycles["log_start"] = np.log(cycles.start_length)
    cycles["log_end"] = np.log(cycles.end_length)

    # Reconstruct partial excess and chronological signed area at each sampled state.
    aug_rows = []
    for path_id, part in steps.groupby("path_id", sort=False):
        part = part.sort_values("frame").copy()
        arc = part.relation.to_numpy(float) * float(scales["arc_star"]) / 2.0
        direct = part.net.to_numpy(float) * float(scales["net_star"]) / 2.0
        part["excess_scaled_step"] = np.maximum(arc - direct, 0.0) / excess_star
        m = np.r_[0.0, part.movement_scaled.to_numpy(float)]
        c = np.r_[0.0, part.connection_scaled.to_numpy(float)]
        terms = 0.5 * (m[:-1] * c[1:] - m[1:] * c[:-1])
        part["area_scaled_step"] = np.cumsum(terms) / area_star
        aug_rows.append(part)
    steps_aug = pd.concat(aug_rows, ignore_index=True)
    return cycles, steps_aug, {**scales, "excess_star": excess_star, "area_star": area_star}


def construct_pairs(cycles: pd.DataFrame, steps: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    step_groups = {k: g.sort_values("frame") for k, g in steps.groupby("path_id", sort=False)}
    rows = []
    audit = {"eligible_cycles": int(len(cycles)), "potential_row_adjacent_pairs": 0, "excluded_noncontinuous_boundary": 0, "excluded_missing_early_window": 0}
    for cell_id, part in cycles.groupby("cell_id", sort=False):
        part = part.sort_values("cycle_order").reset_index(drop=True)
        for i in range(len(part) - 1):
            cur = part.iloc[i]
            nxt = part.iloc[i + 1]
            audit["potential_row_adjacent_pairs"] += 1
            if int(cur.end_marker) != int(nxt.start_marker) or int(nxt.cycle_order) != int(cur.cycle_order) + 1:
                audit["excluded_noncontinuous_boundary"] += 1
                continue
            ns = step_groups[nxt.path_id]
            early_start = ns[np.isclose(ns.elapsed_min, 4.0)]
            early_end = ns[np.isclose(ns.elapsed_min, 12.0)]
            if early_start.empty or early_end.empty:
                audit["excluded_missing_early_window"] += 1
                continue
            rows.append({
                "pair_id": f"{cur.path_id}__TO__{nxt.path_id}",
                "cohort": cur.cohort,
                "folder": int(cur.folder),
                "cell_id": cur.cell_id,
                "cell_num": int(cur.cell_num),
                "current_cycle_order": int(cur.cycle_order),
                "next_cycle_order": int(nxt.cycle_order),
                "handover_frame": int(cur.end_marker),
                "current_path_id": cur.path_id,
                "next_path_id": nxt.path_id,
                "current_duration_min": float(cur.duration_min),
                "current_log_start": float(cur.log_start),
                "current_log_end": float(cur.log_end),
                "current_start_length": float(cur.start_length),
                "current_end_length": float(cur.end_length),
                "current_net_log_growth": float(cur.net_log_growth),
                "current_parent_phase": float(cur.parent_phase),
                "current_excess_scaled": float(cur.excess_scaled),
                "current_area_scaled": float(cur.area_scaled),
                "current_tortuosity": float(cur.tortuosity),
                "current_ridge_phase": float(cur.relation_ridge_phase),
                "next_duration_min": float(nxt.duration_min),
                "next_log_start": float(nxt.log_start),
                "next_log_end": float(nxt.log_end),
                "next_start_length": float(nxt.start_length),
                "next_end_length": float(nxt.end_length),
                "next_net_log_growth": float(nxt.net_log_growth),
                "next_excess_scaled": float(nxt.excess_scaled),
                "next_area_scaled": float(nxt.area_scaled),
                "next_tortuosity": float(nxt.tortuosity),
                "next_ridge_phase": float(nxt.relation_ridge_phase),
                "next_early_growth_8min": float(math.log(float(early_end.raw_length.iloc[0]) / float(early_start.raw_length.iloc[0]))),
                "handover_reset_log": float(math.log(float(nxt.start_length) / float(cur.end_length))),
            })
    pairs = pd.DataFrame(rows)
    audit["eligible_exact_handover_pairs"] = int(len(pairs))
    audit["eligible_pair_parents"] = int(pairs.cell_id.nunique())
    return pairs, audit


def add_excess_groups(pairs: pd.DataFrame) -> tuple[pd.DataFrame, list[float]]:
    dev = pairs[pairs.cohort.eq("Development Cell 1")]
    q1, q2 = dev.current_excess_scaled.quantile([1 / 3, 2 / 3]).to_list()
    out = pairs.copy()
    out["donor_excess_group"] = pd.cut(out.current_excess_scaled, [-np.inf, q1, q2, np.inf], labels=["Low donor history", "Middle donor history", "High donor history"])
    return out, [float(q1), float(q2)]


def build_windows(pairs: pd.DataFrame, steps: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    groups = {k: g.sort_values("frame") for k, g in steps.groupby("path_id", sort=False)}
    rows = []
    for pair in pairs.itertuples(index=False):
        for side, path_id in [("Donor before handover", pair.current_path_id), ("Receiver after handover", pair.next_path_id)]:
            part = groups[path_id]
            rel = (part.frame.to_numpy(int) - int(pair.handover_frame)) * 4
            keep = (rel >= -20) & (rel <= 20)
            for r, (_, point) in zip(rel[keep], part.loc[keep].iterrows()):
                rows.append({
                    "pair_id": pair.pair_id,
                    "cohort": pair.cohort,
                    "folder": pair.folder,
                    "cell_id": pair.cell_id,
                    "donor_excess_group": str(pair.donor_excess_group),
                    "side": side,
                    "relative_minutes": int(r),
                    "log_length_vs_handover": float(math.log(float(point.raw_length) / float(pair.current_end_length))),
                    "excess_scaled_step": float(point.excess_scaled_step),
                    "area_scaled_step": float(point.area_scaled_step),
                })
    full = pd.DataFrame(rows)
    summary = full.groupby(["cohort", "donor_excess_group", "side", "relative_minutes"], as_index=False).agg(
        log_length_median=("log_length_vs_handover", "median"),
        log_length_q25=("log_length_vs_handover", lambda x: x.quantile(0.25)),
        log_length_q75=("log_length_vs_handover", lambda x: x.quantile(0.75)),
        excess_median=("excess_scaled_step", "median"),
        excess_q25=("excess_scaled_step", lambda x: x.quantile(0.25)),
        excess_q75=("excess_scaled_step", lambda x: x.quantile(0.75)),
        area_median=("area_scaled_step", "median"),
        area_q25=("area_scaled_step", lambda x: x.quantile(0.25)),
        area_q75=("area_scaled_step", lambda x: x.quantile(0.75)),
        observations=("pair_id", "size"),
        parents=("cell_id", "nunique"),
    )
    return full, summary


def fit_models(pairs: pd.DataFrame) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    dev = pairs[pairs.cohort.eq("Development Cell 1")]
    models: dict[str, dict[str, dict]] = {}
    rows = []
    pred_rows = []
    for outcome in OUTCOMES:
        models[outcome] = {}
        for name, features in MODEL_FEATURES.items():
            model = fit_ridge(dev, features, outcome)
            models[outcome][name] = model
            for cohort, part in pairs.groupby("cohort", sort=False):
                p = predict(model, part)
                mae, r2 = score(part[outcome].to_numpy(float), p)
                rows.append({"outcome": outcome, "cohort": cohort, "model": name, "pairs": int(len(part)), "mae": mae, "r2": r2})
                if outcome == "next_excess_scaled":
                    for pair_id, actual, predicted in zip(part.pair_id, part[outcome], p):
                        pred_rows.append({"pair_id": pair_id, "cohort": cohort, "model": name, "actual": float(actual), "predicted": float(predicted), "residual": float(actual - predicted)})
    metrics = pd.DataFrame(rows)
    baseline = metrics[metrics.model.eq("State baseline")][["outcome", "cohort", "mae", "r2"]].rename(columns={"mae": "baseline_mae", "r2": "baseline_r2"})
    metrics = metrics.merge(baseline, on=["outcome", "cohort"], how="left", validate="many_to_one")
    metrics["mae_gain_vs_baseline"] = (metrics.baseline_mae - metrics.mae) / metrics.baseline_mae
    metrics["r2_delta_vs_baseline"] = metrics.r2 - metrics.baseline_r2
    return metrics, models, pd.DataFrame(pred_rows)


def cycle_residuals(cycles: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    frame = cycles.copy()
    frame = frame.rename(columns={
        "duration_min": "current_duration_min", "log_start": "current_log_start", "log_end": "current_log_end",
        "net_log_growth": "current_net_log_growth", "parent_phase": "current_parent_phase", "excess_scaled": "current_excess_scaled",
    })
    dev = frame[frame.cohort.eq("Development Cell 1")]
    model = fit_ridge(dev, BASE_FEATURES, "current_excess_scaled")
    frame["excess_state_prediction"] = predict(model, frame)
    frame["excess_state_residual"] = frame.current_excess_scaled - frame.excess_state_prediction
    frame["excess_within_cell"] = frame.excess_state_residual - frame.groupby("cell_id").excess_state_residual.transform("mean")
    return frame, model


def sequence_pairs(cycle_resid: pd.DataFrame, lag: int) -> pd.DataFrame:
    rows = []
    for cell_id, part in cycle_resid.groupby("cell_id", sort=False):
        part = part.sort_values("cycle_order").reset_index(drop=True)
        for i in range(len(part) - lag):
            segment = part.iloc[i : i + lag + 1]
            continuous = all(int(segment.iloc[j].end_marker) == int(segment.iloc[j + 1].start_marker) for j in range(lag))
            if not continuous:
                continue
            rows.append({
                "cohort": part.iloc[i].cohort,
                "cell_id": cell_id,
                "lag": lag,
                "current_residual": float(part.iloc[i].excess_within_cell),
                "future_residual": float(part.iloc[i + lag].excess_within_cell),
            })
    return pd.DataFrame(rows)


def sequential_analysis(cycle_resid: pd.DataFrame, rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    lag_frames = [sequence_pairs(cycle_resid, lag) for lag in [1, 2, 3]]
    lag_all = pd.concat(lag_frames, ignore_index=True)
    lag_rows = []
    for (cohort, lag), part in lag_all.groupby(["cohort", "lag"], sort=False):
        lag_rows.append({"cohort": cohort, "lag": int(lag), "pairs": int(len(part)), "parents": int(part.cell_id.nunique()), "spearman_rho": spearman(part.current_residual, part.future_residual)})
    lag_metrics = pd.DataFrame(lag_rows)

    null_rows = []
    observed_rows = []
    lag1 = lag_all[lag_all.lag.eq(1)].copy()
    for cohort, part in lag1.groupby("cohort", sort=False):
        part = part.reset_index(drop=True)
        obs = spearman(part.current_residual, part.future_residual)
        groups = [np.asarray(idx, dtype=int) for idx in part.groupby("cell_id").indices.values()]
        y = part.future_residual.to_numpy(float)
        x = part.current_residual.to_numpy(float)
        xr = pd.Series(x).rank(method="average").to_numpy(float).copy()
        yr = pd.Series(y).rank(method="average").to_numpy(float).copy()
        xr -= xr.mean()
        yr -= yr.mean()
        denom = float(np.sqrt(np.sum(xr * xr) * np.sum(yr * yr)))
        null_values = np.empty(N_NULL)
        for rep in range(N_NULL):
            shuffled = yr.copy()
            for idx in groups:
                shuffled[idx] = rng.permutation(shuffled[idx])
            null_values[rep] = float(np.sum(xr * shuffled) / denom)
            null_rows.append({"cohort": cohort, "replicate": rep, "spearman_rho": float(null_values[rep])})
        med = float(np.nanmedian(null_values))
        p = float((1 + np.sum(np.abs(null_values - med) >= abs(obs - med))) / (N_NULL + 1))
        observed_rows.append({
            "cohort": cohort, "pairs": int(len(part)), "parents": int(part.cell_id.nunique()), "observed_rho": obs,
            "null_q025": float(np.nanquantile(null_values, 0.025)), "null_median": med,
            "null_q975": float(np.nanquantile(null_values, 0.975)), "empirical_two_sided_p": p,
        })
    return lag_metrics, pd.DataFrame(null_rows), pd.DataFrame(observed_rows)


def bootstrap_holdout(pairs: pd.DataFrame, models: dict, rng: np.random.Generator) -> pd.DataFrame:
    hold = pairs[pairs.cohort.eq("Holdout Cell 1")].copy()
    base_p = predict(models["next_excess_scaled"]["State baseline"], hold)
    hist_p = predict(models["next_excess_scaled"]["Baseline + historical pair"], hold)
    hold = hold.assign(base_pred=base_p, hist_pred=hist_p)
    folders = hold.folder.unique()
    rows = []
    for rep in range(N_NULL):
        sampled = rng.choice(folders, size=len(folders), replace=True)
        chunks = [hold[hold.folder.eq(f)] for f in sampled]
        boot = pd.concat(chunks, ignore_index=True)
        base_mae = float(np.mean(np.abs(boot.next_excess_scaled - boot.base_pred)))
        hist_mae = float(np.mean(np.abs(boot.next_excess_scaled - boot.hist_pred)))
        rows.append({"replicate": rep, "baseline_mae": base_mae, "historical_mae": hist_mae, "gain": (base_mae - hist_mae) / base_mae})
    return pd.DataFrame(rows)


def sensitivity_models(pairs: pd.DataFrame) -> pd.DataFrame:
    dev = pairs[pairs.cohort.eq("Development Cell 1")].copy()
    limits = {c: tuple(dev[c].quantile([0.01, 0.99])) for c in ["current_excess_scaled", "current_area_scaled"]}
    win = pairs.copy()
    for c, (lo, hi) in limits.items():
        win[c] = win[c].clip(lo, hi)
    variants = {
        "Primary E + A": BASE_FEATURES + ["current_excess_scaled", "current_area_scaled"],
        "Winsorised E + A": BASE_FEATURES + ["current_excess_scaled", "current_area_scaled"],
        "Tortuosity + A": BASE_FEATURES + ["current_tortuosity", "current_area_scaled"],
    }
    rows = []
    for label, features in variants.items():
        source = win if label.startswith("Winsorised") else pairs
        train = source[source.cohort.eq("Development Cell 1")]
        model = fit_ridge(train, features, "next_excess_scaled")
        for cohort, part in source.groupby("cohort", sort=False):
            p = predict(model, part)
            mae, r2 = score(part.next_excess_scaled, p)
            base_model = fit_ridge(train, BASE_FEATURES, "next_excess_scaled")
            bp = predict(base_model, part)
            bmae, br2 = score(part.next_excess_scaled, bp)
            rows.append({"sensitivity": label, "cohort": cohort, "mae": mae, "r2": r2, "gain_vs_baseline": (bmae - mae) / bmae, "r2_delta": r2 - br2})
    return pd.DataFrame(rows)


def choose_examples(pairs: pd.DataFrame, windows: pd.DataFrame) -> pd.DataFrame:
    hold = pairs[pairs.cohort.eq("Holdout Cell 1")]
    chosen = []
    for group, part in hold.groupby("donor_excess_group", observed=True):
        target = float(part.current_excess_scaled.median())
        chosen.append(part.iloc[(part.current_excess_scaled - target).abs().argsort()].iloc[0].pair_id)
    return windows[windows.pair_id.isin(chosen)].copy()


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    print("loading T463 cycle geometry", flush=True)
    cycles, steps, scales = load_cycle_features()
    pairs, audit = construct_pairs(cycles, steps)
    pairs, tertiles = add_excess_groups(pairs)
    print(f"exact pairs={len(pairs)} parents={pairs.cell_id.nunique()}", flush=True)

    windows, window_summary = build_windows(pairs, steps)
    models_metrics, models, predictions = fit_models(pairs)
    cycle_resid, own_state_model = cycle_residuals(cycles)
    lag_metrics, sequence_null, sequence_observed = sequential_analysis(cycle_resid, rng)
    bootstrap = bootstrap_holdout(pairs, models, rng)
    sensitivity = sensitivity_models(pairs)
    examples = choose_examples(pairs, windows)

    # Merge frozen baseline residuals into pair-level output for scatter and audit.
    resid_map = cycle_resid.set_index("path_id").excess_within_cell.to_dict()
    pairs["current_excess_residual_within_cell"] = pairs.current_path_id.map(resid_map)
    pairs["next_excess_residual_within_cell"] = pairs.next_path_id.map(resid_map)

    def metric(outcome: str, cohort: str, model: str) -> pd.Series:
        return models_metrics[(models_metrics.outcome == outcome) & (models_metrics.cohort == cohort) & (models_metrics.model == model)].iloc[0]

    hold_primary_base = metric("next_excess_scaled", "Holdout Cell 1", "State baseline")
    hold_primary_hist = metric("next_excess_scaled", "Holdout Cell 1", "Baseline + historical pair")
    hold_seq = sequence_observed[sequence_observed.cohort.eq("Holdout Cell 1")].iloc[0]
    hold_lags = lag_metrics[lag_metrics.cohort.eq("Holdout Cell 1")].set_index("lag")
    hold_area_base = metric("next_area_scaled", "Holdout Cell 1", "State baseline")
    hold_area_orient = metric("next_area_scaled", "Holdout Cell 1", "Baseline + orientation")
    secondary = models_metrics[
        models_metrics.cohort.eq("Holdout Cell 1")
        & models_metrics.model.eq("Baseline + historical pair")
        & models_metrics.outcome.isin(["next_duration_min", "next_net_log_growth", "next_early_growth_8min"])
    ]
    transfer = models_metrics[
        models_metrics.cohort.isin(["Lineage transfer Cell 2", "Lineage transfer Cell 3"])
        & models_metrics.model.eq("Baseline + historical pair")
        & models_metrics.outcome.eq("next_excess_scaled")
    ]

    gates = {
        "G1": bool(hold_primary_hist.mae_gain_vs_baseline >= 0.02 and hold_primary_hist.r2 >= hold_primary_base.r2),
        "G2": bool(hold_seq.empirical_two_sided_p < 0.05),
        "G3": bool(abs(hold_lags.loc[1, "spearman_rho"]) > abs(hold_lags.loc[2, "spearman_rho"]) and abs(hold_lags.loc[1, "spearman_rho"]) > abs(hold_lags.loc[3, "spearman_rho"])),
        "G4": bool(hold_area_orient.mae_gain_vs_baseline >= 0.02 and hold_area_orient.r2 >= hold_area_base.r2),
        "G5": bool((secondary.mae_gain_vs_baseline >= 0.02).any()),
        "G6": bool((transfer.mae_gain_vs_baseline > 0).all()),
    }
    passed = int(sum(gates.values()))
    interpretation = "no recovered cross-handover historical carryover" if passed <= 1 else "local or cohort-specific carryover candidate" if passed <= 3 else "transferable within-source historical relation candidate" if passed <= 5 else "strong within-source candidate"

    cohort_summary = []
    for cohort, part in pairs.groupby("cohort", sort=False):
        seq = sequence_observed[sequence_observed.cohort.eq(cohort)].iloc[0]
        pri = metric("next_excess_scaled", cohort, "Baseline + historical pair")
        ori = metric("next_area_scaled", cohort, "Baseline + orientation")
        cohort_summary.append({
            "cohort": cohort, "parents": int(part.cell_id.nunique()), "pairs": int(len(part)),
            "median_current_excess": float(part.current_excess_scaled.median()), "median_next_excess": float(part.next_excess_scaled.median()),
            "primary_mae_gain": float(pri.mae_gain_vs_baseline), "primary_r2_delta": float(pri.r2_delta_vs_baseline),
            "orientation_mae_gain": float(ori.mae_gain_vs_baseline), "orientation_r2_delta": float(ori.r2_delta_vs_baseline),
            "adjacent_residual_rho": float(seq.observed_rho), "adjacent_null_p": float(seq.empirical_two_sided_p),
            "median_handover_reset_log": float(part.handover_reset_log.median()),
        })
    cohort_summary = pd.DataFrame(cohort_summary)

    result = {
        "test": "T464 historical relation handover carryover",
        "seed": SEED,
        "null_replicates": N_NULL,
        "ridge_lambda": LAMBDA,
        "scales": scales,
        "excess_tertiles": tertiles,
        "audit": audit,
        "gates": gates,
        "gates_passed": passed,
        "interpretation": interpretation,
        "holdout_primary": {
            "baseline_mae": float(hold_primary_base.mae), "historical_mae": float(hold_primary_hist.mae),
            "mae_gain": float(hold_primary_hist.mae_gain_vs_baseline), "baseline_r2": float(hold_primary_base.r2),
            "historical_r2": float(hold_primary_hist.r2), "r2_delta": float(hold_primary_hist.r2_delta_vs_baseline),
        },
        "holdout_sequence": hold_seq.to_dict(),
        "holdout_bootstrap": {
            "gain_median": float(bootstrap.gain.median()), "gain_q025": float(bootstrap.gain.quantile(0.025)), "gain_q975": float(bootstrap.gain.quantile(0.975)),
        },
        "models": models,
        "own_state_excess_model": own_state_model,
    }

    pairs.to_csv(RESULTS / "T464_HANDOVER_PAIRS.csv", index=False)
    window_summary.to_csv(RESULTS / "T464_HANDOVER_WINDOW_SUMMARY.csv", index=False)
    examples.to_csv(RESULTS / "T464_HANDOVER_EXAMPLES.csv", index=False)
    models_metrics.to_csv(RESULTS / "T464_MODEL_METRICS.csv", index=False)
    predictions.to_csv(RESULTS / "T464_PRIMARY_PREDICTIONS.csv", index=False)
    lag_metrics.to_csv(RESULTS / "T464_LAG_METRICS.csv", index=False)
    sequence_null.to_csv(RESULTS / "T464_SEQUENCE_NULL.csv", index=False)
    sequence_observed.to_csv(RESULTS / "T464_SEQUENCE_OBSERVED.csv", index=False)
    bootstrap.to_csv(RESULTS / "T464_HOLDOUT_BOOTSTRAP.csv", index=False)
    sensitivity.to_csv(RESULTS / "T464_SENSITIVITY.csv", index=False)
    cohort_summary.to_csv(RESULTS / "T464_COHORT_SUMMARY.csv", index=False)
    pd.DataFrame([{"metric": k, "value": v} for k, v in audit.items()]).to_csv(RESULTS / "T464_PAIR_AUDIT.csv", index=False)
    (RESULTS / "T464_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(json.dumps({"audit": audit, "gates": gates, "gates_passed": passed, "interpretation": interpretation, "holdout_primary": result["holdout_primary"], "holdout_sequence": result["holdout_sequence"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
