"""Standalone source/output validation for T464; does not import analysis code."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
T463 = ROOT.parent / "T463_time_te_ara_cycle_path" / "results"
RAW = ROOT.parent / "T451_birth_to_death_source_inventory" / "source" / "dryad_ecoli"
TOL = 1e-9


def close(a, b, tol=TOL):
    return bool(np.isclose(float(a), float(b), rtol=tol, atol=tol, equal_nan=True))


def spearman(x, y):
    xr = pd.Series(np.asarray(x, float)).rank(method="average").to_numpy(float)
    yr = pd.Series(np.asarray(y, float)).rank(method="average").to_numpy(float)
    return float(np.corrcoef(xr, yr)[0, 1])


def predict(model, frame):
    x = frame[model["features"]].to_numpy(float)
    z = (x - np.asarray(model["mean"])) / np.asarray(model["scale"])
    return float(model["y_mean"]) + z @ np.asarray(model["beta"])


def score(y, p):
    y = np.asarray(y, float)
    p = np.asarray(p, float)
    mae = float(np.mean(np.abs(y - p)))
    denom = float(np.sum((y - y.mean()) ** 2))
    r2 = float(1 - np.sum((y - p) ** 2) / denom)
    return mae, r2


def main():
    pairs = pd.read_csv(RESULTS / "T464_HANDOVER_PAIRS.csv")
    metrics = pd.read_csv(RESULTS / "T464_MODEL_METRICS.csv")
    lag = pd.read_csv(RESULTS / "T464_LAG_METRICS.csv")
    null = pd.read_csv(RESULTS / "T464_SEQUENCE_NULL.csv")
    observed = pd.read_csv(RESULTS / "T464_SEQUENCE_OBSERVED.csv")
    bootstrap = pd.read_csv(RESULTS / "T464_HOLDOUT_BOOTSTRAP.csv")
    windows = pd.read_csv(RESULTS / "T464_HANDOVER_WINDOW_SUMMARY.csv")
    t463_cycles = pd.read_csv(T463 / "T463_CYCLE_METRICS.csv")
    t463_result = json.loads((T463 / "T463_RESULT.json").read_text(encoding="utf-8"))
    result = json.loads((RESULTS / "T464_RESULT.json").read_text(encoding="utf-8"))
    raw_len = pd.read_csv(RAW / "leng3.1.csv")
    raw_div = pd.read_csv(RAW / "div2.1.csv")

    checks = []

    def check(name, passed, observed_value=None, expected=None):
        checks.append({"check": name, "passed": bool(passed), "observed": observed_value, "expected": expected})

    # Raw identity alignment and exported physical-length ambiguity.
    keys = ["Folder", "SliceNum", "CellNum"]
    check("raw source identity rows align", raw_len[keys].equals(raw_div[keys]), bool(raw_len[keys].equals(raw_div[keys])), True)
    check("raw source keys unique", not raw_len.duplicated(keys).any(), int(raw_len.duplicated(keys).sum()), 0)
    check("pair ids unique", not pairs.pair_id.duplicated().any(), int(pairs.pair_id.duplicated().sum()), 0)
    check("exact pair count", len(pairs) == 20234, len(pairs), 20234)
    check("exact parent count", pairs.cell_id.nunique() == 1070, int(pairs.cell_id.nunique()), 1070)

    # Exact shared-boundary construction from the upstream cycle ledger.
    cyc = t463_cycles.copy()
    cyc["path_id"] = cyc.cell_id + "_K" + cyc.cycle_order.astype(int).map(lambda x: f"{x:03d}")
    cmap = cyc.set_index("path_id")
    current_end = pairs.current_path_id.map(cmap.end_marker)
    next_start = pairs.next_path_id.map(cmap.start_marker)
    order_delta = pairs.next_path_id.map(cmap.cycle_order) - pairs.current_path_id.map(cmap.cycle_order)
    check("all pairs share exact boundary", bool((current_end.to_numpy() == next_start.to_numpy()).all()), int((current_end != next_start).sum()), 0)
    check("all pairs are consecutive eligible cycles", bool((order_delta.to_numpy() == 1).all()), int((order_delta != 1).sum()), 0)
    check("reported handover frame agrees", bool((pairs.handover_frame.to_numpy() == current_end.to_numpy()).all()), int((pairs.handover_frame != current_end).sum()), 0)
    expected_potential = int(sum(max(len(g) - 1, 0) for _, g in cyc.groupby("cell_id")))
    check("potential pair denominator", result["audit"]["potential_row_adjacent_pairs"] == expected_potential, result["audit"]["potential_row_adjacent_pairs"], expected_potential)
    check("pair exclusions reconcile", result["audit"]["potential_row_adjacent_pairs"] - result["audit"]["excluded_noncontinuous_boundary"] - result["audit"]["excluded_missing_early_window"] == len(pairs), result["audit"], len(pairs))

    # Trace deterministic pairs to physical source lengths and boundary-derived outcomes.
    size_cols = [c for c in raw_len.columns if c.startswith("Size")]
    raw_map = {(int(r.Folder), int(r.SliceNum), int(r.CellNum)): r[size_cols].to_numpy(float) for _, r in raw_len.iterrows()}
    for row in pairs.iloc[np.linspace(0, len(pairs) - 1, 40, dtype=int)].itertuples(index=False):
        cur = cmap.loc[row.current_path_id]
        nxt = cmap.loc[row.next_path_id]
        values = raw_map[(int(cur.folder), int(cur.slice_num), int(cur.cell_num))]
        cur_start = float(values[int(cur.start_marker) + 1])
        cur_end = float(values[int(cur.end_marker)])
        nxt_start = float(values[int(nxt.start_marker) + 1])
        early_end = float(values[int(nxt.start_marker) + 3])
        check(f"{row.pair_id}: donor physical start", close(cur_start, row.current_start_length), cur_start, row.current_start_length)
        check(f"{row.pair_id}: donor physical end", close(cur_end, row.current_end_length), cur_end, row.current_end_length)
        check(f"{row.pair_id}: receiver physical start", close(nxt_start, row.next_start_length), nxt_start, row.next_start_length)
        check(f"{row.pair_id}: handover reset", close(np.log(nxt_start / cur_end), row.handover_reset_log), float(np.log(nxt_start / cur_end)), row.handover_reset_log)
        check(f"{row.pair_id}: receiver early 8-minute growth", close(np.log(early_end / nxt_start), row.next_early_growth_8min), float(np.log(early_end / nxt_start)), row.next_early_growth_8min)

    # Historical excess formula from independent T463 endpoints/scales.
    scales = t463_result["scales"]
    for row in pairs.iloc[np.linspace(0, len(pairs) - 1, 60, dtype=int)].itertuples(index=False):
        cur = cmap.loc[row.current_path_id]
        nxt = cmap.loc[row.next_path_id]
        cur_e = max(float(cur.relation_end) * scales["arc_star"] / 2 - float(cur.net_end) * scales["net_star"] / 2, 0) / result["scales"]["excess_star"]
        nxt_e = max(float(nxt.relation_end) * scales["arc_star"] / 2 - float(nxt.net_end) * scales["net_star"] / 2, 0) / result["scales"]["excess_star"]
        check(f"{row.pair_id}: donor excess formula", close(cur_e, row.current_excess_scaled), cur_e, row.current_excess_scaled)
        check(f"{row.pair_id}: receiver excess formula", close(nxt_e, row.next_excess_scaled), nxt_e, row.next_excess_scaled)

    # Recompute every saved model metric from frozen model coefficients.
    for row in metrics.itertuples(index=False):
        part = pairs[pairs.cohort.eq(row.cohort)]
        model = result["models"][row.outcome][row.model]
        pred = predict(model, part)
        mae, r2 = score(part[row.outcome], pred)
        check(f"{row.outcome}/{row.cohort}/{row.model}: MAE", close(mae, row.mae), mae, row.mae)
        check(f"{row.outcome}/{row.cohort}/{row.model}: R2", close(r2, row.r2), r2, row.r2)

    # Direct lag-1 correlation from the exported exact handover pairs.
    for cohort, part in pairs.groupby("cohort", sort=False):
        rho = spearman(part.current_excess_residual_within_cell, part.next_excess_residual_within_cell)
        saved = observed[observed.cohort.eq(cohort)].iloc[0]
        check(f"{cohort}: adjacent residual rho", close(rho, saved.observed_rho), rho, saved.observed_rho)

    # Reconstruct lags 2 and 3 by chaining exact pair edges.
    edge = pairs[["cohort", "cell_id", "current_path_id", "next_path_id", "current_excess_residual_within_cell", "next_excess_residual_within_cell"]].copy()
    reconstructed = []
    for lag_value in [1, 2, 3]:
        chain = edge.rename(columns={"current_path_id": "start_path", "next_path_id": "end_path", "current_excess_residual_within_cell": "start_resid", "next_excess_residual_within_cell": "end_resid"})
        chain = chain[["cohort", "cell_id", "start_path", "end_path", "start_resid", "end_resid"]]
        for _ in range(1, lag_value):
            nxt = edge[["cohort", "cell_id", "current_path_id", "next_path_id", "next_excess_residual_within_cell"]]
            chain = chain.merge(nxt, left_on=["cohort", "cell_id", "end_path"], right_on=["cohort", "cell_id", "current_path_id"], how="inner", validate="many_to_one")
            chain["end_path"] = chain.next_path_id
            chain["end_resid"] = chain.next_excess_residual_within_cell
            chain = chain[["cohort", "cell_id", "start_path", "end_path", "start_resid", "end_resid"]]
        for cohort, part in chain.groupby("cohort", sort=False):
            reconstructed.append({"cohort": cohort, "lag": lag_value, "pairs": len(part), "rho": spearman(part.start_resid, part.end_resid)})
    reconstructed = pd.DataFrame(reconstructed)
    for row in lag.itertuples(index=False):
        found = reconstructed[(reconstructed.cohort == row.cohort) & (reconstructed.lag == row.lag)].iloc[0]
        check(f"{row.cohort}: lag {row.lag} count", int(found.pairs) == int(row.pairs), int(found.pairs), int(row.pairs))
        check(f"{row.cohort}: lag {row.lag} rho", close(found.rho, row.spearman_rho), found.rho, row.spearman_rho)

    # Null probabilities and bootstrap summary.
    for row in observed.itertuples(index=False):
        nv = null[null.cohort.eq(row.cohort)].spearman_rho.to_numpy(float)
        med = float(np.median(nv))
        p = float((1 + np.sum(np.abs(nv - med) >= abs(float(row.observed_rho) - med))) / (len(nv) + 1))
        check(f"{row.cohort}: sequence null median", close(med, row.null_median), med, row.null_median)
        check(f"{row.cohort}: sequence empirical p", close(p, row.empirical_two_sided_p), p, row.empirical_two_sided_p)
    check("bootstrap median", close(bootstrap.gain.median(), result["holdout_bootstrap"]["gain_median"]), float(bootstrap.gain.median()), result["holdout_bootstrap"]["gain_median"])
    check("bootstrap lower", close(bootstrap.gain.quantile(.025), result["holdout_bootstrap"]["gain_q025"]), float(bootstrap.gain.quantile(.025)), result["holdout_bootstrap"]["gain_q025"])
    check("bootstrap upper", close(bootstrap.gain.quantile(.975), result["holdout_bootstrap"]["gain_q975"]), float(bootstrap.gain.quantile(.975)), result["holdout_bootstrap"]["gain_q975"])

    # Window landmarks: exact handover, reset, and new receiver history origin.
    for (cohort, group), part in pairs.groupby(["cohort", "donor_excess_group"], observed=True):
        donor0 = windows[(windows.cohort == cohort) & (windows.donor_excess_group == group) & (windows.side == "Donor before handover") & (windows.relative_minutes == 0)].iloc[0]
        recv4 = windows[(windows.cohort == cohort) & (windows.donor_excess_group == group) & (windows.side == "Receiver after handover") & (windows.relative_minutes == 4)].iloc[0]
        check(f"{cohort}/{group}: donor t0 log length", close(donor0.log_length_median, 0), donor0.log_length_median, 0)
        check(f"{cohort}/{group}: donor t0 excess median", close(donor0.excess_median, part.current_excess_scaled.median()), donor0.excess_median, float(part.current_excess_scaled.median()))
        check(f"{cohort}/{group}: receiver +4 reset median", close(recv4.log_length_median, part.handover_reset_log.median()), recv4.log_length_median, float(part.handover_reset_log.median()))
        check(f"{cohort}/{group}: receiver +4 excess origin", close(recv4.excess_median, 0), recv4.excess_median, 0)
        check(f"{cohort}/{group}: receiver +4 area origin", close(recv4.area_median, 0), recv4.area_median, 0)

    # Frozen gates reconstructed independently from exported metrics.
    def m(outcome, cohort, model):
        return metrics[(metrics.outcome == outcome) & (metrics.cohort == cohort) & (metrics.model == model)].iloc[0]
    hb = m("next_excess_scaled", "Holdout Cell 1", "State baseline")
    hh = m("next_excess_scaled", "Holdout Cell 1", "Baseline + historical pair")
    ho = observed[observed.cohort.eq("Holdout Cell 1")].iloc[0]
    hl = lag[lag.cohort.eq("Holdout Cell 1")].set_index("lag")
    ab = m("next_area_scaled", "Holdout Cell 1", "State baseline")
    ao = m("next_area_scaled", "Holdout Cell 1", "Baseline + orientation")
    sec = metrics[(metrics.cohort == "Holdout Cell 1") & (metrics.model == "Baseline + historical pair") & metrics.outcome.isin(["next_duration_min", "next_net_log_growth", "next_early_growth_8min"])]
    trans = metrics[metrics.cohort.isin(["Lineage transfer Cell 2", "Lineage transfer Cell 3"]) & (metrics.model == "Baseline + historical pair") & (metrics.outcome == "next_excess_scaled")]
    gates = {
        "G1": bool(hh.mae_gain_vs_baseline >= .02 and hh.r2 >= hb.r2),
        "G2": bool(ho.empirical_two_sided_p < .05),
        "G3": bool(abs(hl.loc[1, "spearman_rho"]) > abs(hl.loc[2, "spearman_rho"]) and abs(hl.loc[1, "spearman_rho"]) > abs(hl.loc[3, "spearman_rho"])),
        "G4": bool(ao.mae_gain_vs_baseline >= .02 and ao.r2 >= ab.r2),
        "G5": bool((sec.mae_gain_vs_baseline >= .02).any()),
        "G6": bool((trans.mae_gain_vs_baseline > 0).all()),
    }
    check("frozen gates reconstructed", gates == result["gates"], gates, result["gates"])
    check("interpretation ladder", sum(gates.values()) == 2 and result["interpretation"] == "local or cohort-specific carryover candidate", [sum(gates.values()), result["interpretation"]], [2, "local or cohort-specific carryover candidate"])

    payload = {
        "validator": "standalone raw-source/output recomputation; analyze_t464.py not imported",
        "checks": len(checks),
        "passed": int(sum(c["passed"] for c in checks)),
        "failed": int(sum(not c["passed"] for c in checks)),
        "all_passed": bool(all(c["passed"] for c in checks)),
        "key_recomputations": {
            "exact_pairs": int(len(pairs)),
            "parents": int(pairs.cell_id.nunique()),
            "holdout_adjacent_rho": float(ho.observed_rho),
            "holdout_adjacent_p": float(ho.empirical_two_sided_p),
            "holdout_primary_gain": float(hh.mae_gain_vs_baseline),
            "gates": gates,
        },
        "details": checks,
    }
    (RESULTS / "T464_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ["checks", "passed", "failed", "all_passed", "key_recomputations"]}, indent=2))
    if not payload["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
