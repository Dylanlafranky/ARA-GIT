"""Independent calculation and data-quality checks for T462."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"F:\SystemFormulaFolder\GIT\ARA-GIT\analysis\irrationality_di_ara\T462_parent_ridge_child_handover_phase_lock")
SOURCE = Path(r"F:\SystemFormulaFolder\GIT\ARA-GIT\analysis\irrationality_di_ara\T452_yeast_lifespan_time_phase\results\T452_GENERATION_STATES.csv")
R = ROOT / "results"
TOL = 1e-10


def check(name: str, condition: bool, details: str, checks: list[dict]):
    checks.append({"check": name, "passed": bool(condition), "details": details})


def circ(phi: np.ndarray):
    z = np.exp(1j * np.pi * phi)
    zbar = z.mean()
    return {
        "median_handover_distance": float(np.median(np.minimum(phi, 2 - phi))),
        "handover_score_H": float(np.mean(np.cos(np.pi * phi))),
        "phase_concentration_R": float(abs(zbar)),
        "mean_phase": float((np.angle(zbar) % (2 * np.pi)) / np.pi),
    }


def pvalue(null: np.ndarray, obs: float, lower: bool):
    n = int(np.sum(null <= obs)) if lower else int(np.sum(null >= obs))
    return float((n + 1) / (len(null) + 1))


def main():
    checks = []
    src = pd.read_csv(SOURCE)
    cells = src.groupby(["cohort", "experiment", "cell_id"], sort=False)
    check("source row count", len(src) == 3252, f"observed={len(src)}, expected=3252", checks)
    check("source cell count", cells.ngroups == 225, f"observed={cells.ngroups}, expected=225", checks)
    grain = ["cohort", "experiment", "cell_id", "generation_observation"]
    check("source grain unique", not src.duplicated(grain).any(), f"duplicate_rows={int(src.duplicated(grain).sum())}", checks)
    nonmono = sum(int(np.sum(np.diff(g.sort_values("generation_observation")["hours_elapsed"].to_numpy(float)) <= 0)) for _, g in cells)
    check("time strictly increases within cell", nonmono == 0, f"nonincreasing_steps={nonmono}", checks)
    check("size complete", int(src["size_um2"].isna().sum()) == 0, f"missing={int(src['size_um2'].isna().sum())}", checks)
    external = src[src["cohort"] == "external"]
    check("external Rpl structural missingness recorded", int(external["rpl13a_concentration"].isna().sum()) == len(external), f"missing={int(external['rpl13a_concentration'].isna().sum())}/{len(external)}", checks)

    first = cells.first().reset_index()
    last = cells.last().reset_index()
    a = first[["cohort", "experiment", "cell_id", "size_um2"]].merge(last[["cohort", "experiment", "cell_id", "size_um2"]], on=["cohort", "experiment", "cell_id"], suffixes=("_first", "_last"))
    a["terminal_log_growth"] = np.log(a["size_um2_last"] / a["size_um2_first"])
    anchor = float(a.loc[a["cohort"] == "development", "terminal_log_growth"].median())
    result = json.loads((R / "T462_RESULT.json").read_text(encoding="utf-8"))
    saved_anchor = float(result["anchors"]["size_development_median_terminal_log_growth"])
    check("development size anchor recomputed", abs(anchor - saved_anchor) < TOL, f"recomputed={anchor:.15g}, saved={saved_anchor:.15g}", checks)

    phase = pd.read_csv(R / "T462_SIZE_CELL_PHASES.csv")
    reported = pd.read_csv(R / "T462_SIZE_COHORT_METRICS.csv").set_index("cohort")
    formula_errors = []
    for _, row in phase[phase["crossing_status"] == "crossing"].iterrows():
        g = src[(src["cohort"] == row["cohort"]) & (src["experiment"] == row["experiment"]) & (src["cell_id"] == row["cell_id"])].sort_values("hours_elapsed")
        t = g["hours_elapsed"].to_numpy(float)
        p = 2 * np.log(g["size_um2"].to_numpy(float) / float(g["size_um2"].iloc[0])) / anchor
        candidates = np.where((p[:-1] < 1) & (p[1:] >= 1) & (p[1:] > p[:-1]))[0]
        if len(candidates) == 0:
            formula_errors.append(f"missing crossing {row['experiment']} {row['cell_id']}")
            continue
        j = int(candidates[0])
        frac = (1 - p[j]) / (p[j + 1] - p[j])
        tr = t[j] + frac * (t[j + 1] - t[j])
        phi = 2 * frac
        if abs(tr - row["ridge_time_hours"]) > TOL or abs(phi - row["child_phase"]) > TOL:
            formula_errors.append(f"mismatch {row['experiment']} {row['cell_id']}")
    check("all ridge crossings and child phases recomputed", not formula_errors, f"errors={len(formula_errors)}", checks)

    for cohort in ["development", "holdout", "external"]:
        phi = phase.loc[(phase["cohort"] == cohort) & (phase["crossing_status"] == "crossing"), "child_phase"].to_numpy(float)
        m = circ(phi)
        for metric, value in m.items():
            saved = float(reported.loc[cohort, metric])
            check(f"{cohort} {metric} recomputed", abs(value - saved) < TOL, f"recomputed={value:.15g}, saved={saved:.15g}", checks)

    nulls = pd.read_csv(R / "T462_SIZE_NULL_DISTRIBUTIONS.csv")
    check("size null row count", len(nulls) == 30000, f"observed={len(nulls)}, expected=30000", checks)
    for cohort in ["development", "holdout", "external"]:
        n = nulls[(nulls["cohort"] == cohort) & (nulls["control"] == "within_cell_time_offset")]
        for metric, lower, field in [
            ("median_handover_distance", True, "p_time_offset_median_handover_distance"),
            ("handover_score_H", False, "p_time_offset_handover_score_H"),
            ("phase_concentration_R", False, "p_time_offset_phase_concentration_R"),
        ]:
            recomputed = pvalue(n[metric].to_numpy(float), float(reported.loc[cohort, metric]), lower)
            saved = float(reported.loc[cohort, field])
            check(f"{cohort} {metric} empirical p recomputed", abs(recomputed - saved) < TOL, f"recomputed={recomputed:.15g}, saved={saved:.15g}", checks)

    status_counts = phase.groupby(["cohort", "crossing_status"]).size().unstack(fill_value=0)
    check("all source cells retained in eligibility audit", int(status_counts.sum().sum()) == 225, f"audited_cells={int(status_counts.sum().sum())}", checks)
    check("frozen classification preserved", result["classification"] == "cohort-specific geometry", f"classification={result['classification']}", checks)

    summary = {
        "overall": "passed" if all(c["passed"] for c in checks) else "failed",
        "checks_passed": int(sum(c["passed"] for c in checks)),
        "checks_total": int(len(checks)),
        "checks": checks,
    }
    (R / "T462_VALIDATION.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if summary["overall"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
