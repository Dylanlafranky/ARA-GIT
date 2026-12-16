"""Independent output-level validation for T463.

This script deliberately does not import analyze_t463.py.  It reloads the raw
source and exported result tables, recomputes the principal summaries from the
exports, and checks the frozen gate logic from first principles.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
SOURCE = ROOT.parent / "T451_birth_to_death_source_inventory" / "source" / "dryad_ecoli"
TOL = 1e-10


def close(a: float, b: float, tol: float = TOL) -> bool:
    return bool(np.isclose(float(a), float(b), rtol=tol, atol=tol, equal_nan=True))


def auc_rank(y: np.ndarray, score: np.ndarray) -> float:
    y = np.asarray(y, int)
    score = np.asarray(score, float)
    n1 = int((y == 1).sum())
    n0 = int((y == 0).sum())
    ranks = pd.Series(score).rank(method="average").to_numpy(float)
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def main() -> None:
    cycles = pd.read_csv(RESULTS / "T463_CYCLE_METRICS.csv")
    steps = pd.read_csv(RESULTS / "T463_STEP_COORDINATES.csv")
    cohorts = pd.read_csv(RESULTS / "T463_COHORT_SUMMARY.csv")
    closure = pd.read_csv(RESULTS / "T463_CLOSURE_METRICS.csv")
    events = pd.read_csv(RESULTS / "T463_EVENT_METRICS.csv")
    null = pd.read_csv(RESULTS / "T463_WITHIN_CYCLE_NULL.csv")
    parent_null = pd.read_csv(RESULTS / "T463_PARENT_ORDER_NULL.csv")
    reversal = pd.read_csv(RESULTS / "T463_REVERSAL_EXAMPLES.csv")
    audit = pd.read_csv(RESULTS / "T463_SOURCE_AUDIT.csv")
    result = json.loads((RESULTS / "T463_RESULT.json").read_text(encoding="utf-8"))

    checks: list[dict] = []

    def check(name: str, passed: bool, observed=None, expected=None) -> None:
        checks.append({
            "check": name,
            "passed": bool(passed),
            "observed": None if observed is None else observed,
            "expected": None if expected is None else expected,
        })

    # Raw-source integrity and aligned identity keys.
    div = pd.read_csv(SOURCE / "div2.1.csv")
    leng = pd.read_csv(SOURCE / "leng3.1.csv")
    keys = ["Folder", "SliceNum", "CellNum"]
    check("raw row count agrees", len(div) == len(leng) == 1682, [len(div), len(leng)], 1682)
    check("raw identity keys align", div[keys].equals(leng[keys]), bool(div[keys].equals(leng[keys])), True)
    check("raw identity keys are unique", not div.duplicated(keys).any(), int(div.duplicated(keys).sum()), 0)
    audit_map = dict(zip(audit.metric, audit.value))
    check("reported source rows agree", close(audit_map["source_rows"], len(div)), audit_map["source_rows"], len(div))
    check("reported history width agrees", close(audit_map["history_intervals"], 1195), audit_map["history_intervals"], 1195)

    # Population accounting.
    cycle_key = ["cohort", "cell_id", "cycle_order"]
    check("cycle rows are unique", not cycles.duplicated(cycle_key).any(), int(cycles.duplicated(cycle_key).sum()), 0)
    check("total eligible cycles", len(cycles) == 23620, len(cycles), 23620)
    check("total eligible parents", cycles.cell_id.nunique() == 1070, int(cycles.cell_id.nunique()), 1070)
    for _, row in cohorts.iterrows():
        part = cycles[cycles.cohort == row.cohort]
        check(f"{row.cohort}: cycle count", len(part) == int(row.cycles), len(part), int(row.cycles))
        check(f"{row.cohort}: parent count", part.cell_id.nunique() == int(row.parents), int(part.cell_id.nunique()), int(row.parents))

    # Recompute closure and ridge summaries from per-cycle rows.
    methods = ["clock", "length", "additive", "net", "relation"]
    for _, row in closure.iterrows():
        part = cycles[cycles.cohort == row.cohort]
        method = row.method
        mae = float(np.mean(np.abs(part[f"{method}_end"].to_numpy(float) - 2.0)))
        med_err = float(np.median(np.abs(part[f"{method}_end"].to_numpy(float) - 2.0)))
        ridge = part[f"{method}_ridge_phase"].dropna().to_numpy(float)
        ridge_med = float(np.median(ridge)) if len(ridge) else np.nan
        check(f"{row.cohort}/{method}: closure MAE", close(mae, row.closure_mae), mae, row.closure_mae)
        check(f"{row.cohort}/{method}: median closure error", close(med_err, row.closure_median_abs_error), med_err, row.closure_median_abs_error)
        check(f"{row.cohort}/{method}: ridge median", close(ridge_med, row.median_ridge_phase), ridge_med, row.median_ridge_phase)

    # Recompute held-out event scores using only the frozen development models.
    for method in methods:
        model = result["event_models"][method]
        for _, row in events[events.method == method].iterrows():
            part = steps[(steps.cohort == row.cohort) & (steps.frames_to_division > 0)]
            y = part.division_within_8min.to_numpy(int)
            z = (part[method].to_numpy(float) - float(model["mean"])) / float(model["scale"])
            eta = np.clip(float(model["beta"][0]) + float(model["beta"][1]) * z, -35, 35)
            pred = 1.0 / (1.0 + np.exp(-eta))
            brier = float(np.mean((pred - y) ** 2))
            auc = auc_rank(y, pred)
            check(f"{row.cohort}/{method}: Brier", close(brier, row.brier), brier, row.brier)
            # CSV round-tripping can split near-tied floating scores and move the
            # rank statistic by a few parts per million; the stored predictions
            # themselves are still reproduced exactly enough for the Brier check.
            check(f"{row.cohort}/{method}: AUROC", close(auc, row.auroc, tol=5e-6), auc, row.auroc)

    # Reversal and order-null checks.
    amount_err = float(np.max(np.abs(reversal.forward_amount - reversal.reverse_amount)))
    area_flip_err = float(np.max(np.abs(reversal.forward_area + reversal.reverse_area)))
    check("reversal preserves path amount", amount_err < 1e-10, amount_err, "<1e-10")
    check("reversal flips signed area", area_flip_err < 1e-10, area_flip_err, "<1e-10")

    hold = cohorts[cohorts.cohort == "Holdout Cell 1"].iloc[0]
    obs_area = float(hold.median_signed_area)
    null_area = null.median_signed_area.to_numpy(float)
    empirical_area_p = float((1 + np.sum(np.abs(null_area - np.median(null_area)) >= abs(obs_area - np.median(null_area)))) / (len(null_area) + 1))
    check("holdout area outside shuffle 95% range", obs_area > np.quantile(null_area, 0.975) or obs_area < np.quantile(null_area, 0.025), obs_area, [float(np.quantile(null_area, 0.025)), float(np.quantile(null_area, 0.975))])
    check("reported area p-value agrees", close(empirical_area_p, result["holdout_order_null"]["empirical_two_sided_p"]), empirical_area_p, result["holdout_order_null"]["empirical_two_sided_p"])
    observed_rho = float(result["parent_order_null"]["observed_median_cell_rho"])
    null_rho = parent_null.median_cell_rho_relation_end.to_numpy(float)
    empirical_rho_p = float((1 + np.sum(np.abs(null_rho - np.median(null_rho)) >= abs(observed_rho - np.median(null_rho)))) / (len(null_rho) + 1))
    check("reported parent-order p-value agrees", close(empirical_rho_p, result["parent_order_null"]["empirical_two_sided_p"]), empirical_rho_p, result["parent_order_null"]["empirical_two_sided_p"])

    # Independently reconstruct the six frozen gates from tables and nulls.
    hold_close = closure[closure.cohort == "Holdout Cell 1"].set_index("method")
    hold_event = events[events.cohort == "Holdout Cell 1"].set_index("method")
    g1 = hold_close.loc["relation", "closure_mae"] <= 0.95 * min(hold_close.loc["clock", "closure_mae"], hold_close.loc["length", "closure_mae"])
    g2 = (
        hold_event.loc["relation", "brier"] <= 0.98 * min(hold_event.loc["clock", "brier"], hold_event.loc["length", "brier"])
        and hold_event.loc["relation", "auroc"] >= min(hold_event.loc["clock", "auroc"], hold_event.loc["length", "auroc"])
    )
    transfer = closure[closure.cohort.str.startswith("Lineage transfer")].pivot(index="cohort", columns="method", values="closure_mae")
    g3 = bool(((transfer.relation < transfer.clock) & (transfer.relation < transfer.length)).all())
    dev_ridge = float(cohorts.loc[cohorts.cohort == "Development Cell 1", "relation_ridge_phase"].iloc[0])
    ridge_diffs = {r.cohort: abs(float(r.relation_ridge_phase) - dev_ridge) for _, r in cohorts.iterrows()}
    g4 = ridge_diffs["Holdout Cell 1"] <= 0.15 and all(v <= 0.25 for k, v in ridge_diffs.items() if k.startswith("Lineage transfer"))
    g5 = bool((obs_area < np.quantile(null_area, 0.025) or obs_area > np.quantile(null_area, 0.975)) and amount_err < 1e-10 and area_flip_err < 1e-10)
    # Gate 6 requires common direction plus a significant holdout parent-order result.
    rhos = cohorts.median_parent_rho_relation_end.to_numpy(float)
    common_nonzero_direction = bool(np.all(rhos > 0) or np.all(rhos < 0))
    g6 = common_nonzero_direction and empirical_rho_p < 0.05
    gates = {f"G{i+1}": bool(v) for i, v in enumerate([g1, g2, g3, g4, g5, g6])}
    check("frozen gates independently reconstructed", gates == result["gates"], gates, result["gates"])
    check("interpretation matches gate ladder", sum(gates.values()) == 2 and result["interpretation"] == "local within-cycle geometry", [sum(gates.values()), result["interpretation"]], [2, "local within-cycle geometry"])

    payload = {
        "validator": "standalone output-and-source recomputation; analyze_t463.py not imported",
        "checks": len(checks),
        "passed": int(sum(c["passed"] for c in checks)),
        "failed": int(sum(not c["passed"] for c in checks)),
        "all_passed": bool(all(c["passed"] for c in checks)),
        "key_recomputations": {
            "eligible_parents": int(cycles.cell_id.nunique()),
            "eligible_cycles": int(len(cycles)),
            "holdout_area_empirical_p": empirical_area_p,
            "holdout_parent_order_empirical_p": empirical_rho_p,
            "reversal_amount_max_error": amount_err,
            "reversal_area_flip_max_error": area_flip_err,
            "gates": gates,
        },
        "details": checks,
    }
    (RESULTS / "T463_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ["checks", "passed", "failed", "all_passed", "key_recomputations"]}, indent=2))
    if not payload["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
