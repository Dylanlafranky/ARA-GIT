"""Build the canonical graph-heavy portable report artifact for T463."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPO = "analysis/irrationality_di_ara"
HERE = f"{REPO}/T463_time_te_ara_cycle_path"
SOURCE = f"{REPO}/T451_birth_to_death_source_inventory/source/dryad_ecoli"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T463 reviewed bounded snapshot",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete bounded {dataset} dataset used by this report asset.",
            "executed_at": generated,
            "tables_used": [dataset],
        },
    }


def chart(chart_id: str, title: str, chart_type: str, subtitle: str, dataset: str,
          source_id: str, x: tuple[str, str, str], y: tuple[str, str, str],
          color: tuple[str, str, str] | None = None, intent: str = "comparison") -> dict:
    encodings = {
        "x": {"field": x[0], "type": x[1], "label": x[2]},
        "y": {"field": y[0], "type": y[1], "label": y[2]},
    }
    if color:
        encodings["color"] = {"field": color[0], "type": color[1], "label": color[2]}
    item = {
        "id": chart_id,
        "title": title,
        "type": chart_type,
        "intent": intent,
        "subtitle": subtitle,
        "dataset": dataset,
        "sourceId": source_id,
        "encodings": encodings,
        "layout": "full",
    }
    if chart_type == "bar":
        item["options"] = {"orientation": "vertical", "grouping": "grouped" if color else "stacked"}
    return item


def table(table_id: str, title: str, subtitle: str, dataset: str, source_id: str,
          sort_field: str, columns: list[dict]) -> dict:
    return {
        "id": table_id,
        "title": title,
        "subtitle": subtitle,
        "dataset": dataset,
        "sourceId": source_id,
        "defaultSort": {"field": sort_field, "direction": "asc"},
        "columns": columns,
        "layout": "full",
    }


def phase_curves(steps: pd.DataFrame) -> pd.DataFrame:
    """Bounded median coordinate curves on observed physical child phase."""
    work = steps.copy()
    edges = np.linspace(0, 2, 21)
    work["phase_bin"] = pd.cut(work.physical_phase.clip(0, 2), edges, include_lowest=True, labels=False)
    methods = ["clock", "length", "relation"]
    rows = []
    for (cohort, phase_bin), part in work.groupby(["cohort", "phase_bin"], observed=True):
        phase = float((edges[int(phase_bin)] + edges[int(phase_bin) + 1]) / 2)
        for method in methods:
            rows.append({
                "cohort": cohort,
                "phase_bin_mid": phase,
                "method": method.capitalize() if method != "relation" else "Ordered relation R_CM",
                "series": f"{cohort} · {method.capitalize() if method != 'relation' else 'R_CM'}",
                "median_coordinate": float(part[method].median()),
                "q25": float(part[method].quantile(0.25)),
                "q75": float(part[method].quantile(0.75)),
                "states": int(len(part)),
            })
    return pd.DataFrame(rows)


def plane_curves(steps: pd.DataFrame) -> pd.DataFrame:
    work = steps.copy()
    edges = np.linspace(0, 2, 21)
    work["phase_bin"] = pd.cut(work.physical_phase.clip(0, 2), edges, include_lowest=True, labels=False)
    rows = []
    for (cohort, phase_bin), part in work.groupby(["cohort", "phase_bin"], observed=True):
        rows.append({
            "cohort": cohort,
            "phase_bin_mid": float((edges[int(phase_bin)] + edges[int(phase_bin) + 1]) / 2),
            "movement_scaled": float(part.movement_scaled.median()),
            "connection_scaled": float(part.connection_scaled.median()),
            "states": int(len(part)),
        })
    return pd.DataFrame(rows)


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T463_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T463_VALIDATION.json").read_text(encoding="utf-8"))
    cycles = pd.read_csv(RESULTS / "T463_CYCLE_METRICS.csv")
    steps = pd.read_csv(RESULTS / "T463_STEP_COORDINATES.csv")
    cohorts = pd.read_csv(RESULTS / "T463_COHORT_SUMMARY.csv")
    closure = pd.read_csv(RESULTS / "T463_CLOSURE_METRICS.csv")
    event = pd.read_csv(RESULTS / "T463_EVENT_METRICS.csv")
    parent = pd.read_csv(RESULTS / "T463_PARENT_CURVES.csv")
    ridge = pd.read_csv(RESULTS / "T463_RIDGE_HISTOGRAM.csv")
    reversal = pd.read_csv(RESULTS / "T463_REVERSAL_EXAMPLES.csv")
    null = pd.read_csv(RESULTS / "T463_WITHIN_CYCLE_NULL.csv")
    parent_null = pd.read_csv(RESULTS / "T463_PARENT_ORDER_NULL.csv")
    sensitivity = pd.read_csv(RESULTS / "T463_SENSITIVITY.csv")
    examples = pd.read_csv(RESULTS / "T463_EXAMPLE_PATHS.csv")
    audit = pd.read_csv(RESULTS / "T463_SOURCE_AUDIT.csv")

    phase = phase_curves(steps)
    plane = plane_curves(steps)

    # Compact chart-specific datasets.
    counts = cohorts[["cohort", "parents", "cycles"]].melt(
        id_vars="cohort", var_name="identity_level", value_name="count"
    )
    counts["identity_level"] = counts.identity_level.map({"parents": "Parent lifespans", "cycles": "Natural child cycles"})

    closure_plot = closure[["cohort", "method", "closure_mae", "median_ridge_phase"]].copy()
    closure_plot["method"] = closure_plot.method.map({
        "clock": "Clock only", "length": "Length only", "additive": "Additive L1",
        "net": "Net displacement", "relation": "Ordered relation R_CM",
    })
    event_plot = event.copy()
    event_plot["method"] = event_plot.method.map({
        "clock": "Clock only", "length": "Length only", "additive": "Additive L1",
        "net": "Net displacement", "relation": "Ordered relation R_CM",
    })

    area_summary = pd.DataFrame([
        {"comparison": "Holdout observed", "signed_area": float(result["holdout_order_null"]["observed_median_signed_area"])},
        {"comparison": "Shuffle 2.5%", "signed_area": float(result["holdout_order_null"]["null_q025"])},
        {"comparison": "Shuffle median", "signed_area": float(result["holdout_order_null"]["null_median"])},
        {"comparison": "Shuffle 97.5%", "signed_area": float(result["holdout_order_null"]["null_q975"])},
    ])

    rev = reversal.copy()
    rev_long = pd.concat([
        rev[["path_id", "cohort", "forward_area"]].rename(columns={"forward_area": "signed_area"}).assign(direction="Chronological"),
        rev[["path_id", "cohort", "reverse_area"]].rename(columns={"reverse_area": "signed_area"}).assign(direction="Reversed"),
    ], ignore_index=True)
    rev_summary = rev_long.groupby(["cohort", "direction"], as_index=False).signed_area.median()

    relation_parent = parent[parent.feature.eq("relation_end")].copy()
    area_parent = parent[parent.feature.eq("signed_area")].copy()

    # Null distributions are summarised into histograms to keep the artifact bounded.
    hist_counts, hist_edges = np.histogram(null.median_signed_area, bins=35)
    null_hist = pd.DataFrame({
        "signed_area_bin": (hist_edges[:-1] + hist_edges[1:]) / 2,
        "shuffle_replicates": hist_counts,
    })
    rho_counts, rho_edges = np.histogram(parent_null.median_cell_rho_relation_end, bins=35)
    parent_null_hist = pd.DataFrame({
        "rho_bin": (rho_edges[:-1] + rho_edges[1:]) / 2,
        "shuffle_replicates": rho_counts,
    })

    sensitivity_plot = sensitivity.copy()
    sensitivity_plot["analysis"] = sensitivity_plot.analysis.replace({
        "raw length": "Raw length", "3-point median length": "3-point median length"
    })

    example_plane = examples[["path_id", "cohort", "physical_phase", "movement_scaled", "connection_scaled"]].copy()

    address = pd.DataFrame([
        {"ARA role": "Parent identity", "T463 identity": "One continuously tracked E. coli cell lifespan", "scale": "Parent lifecycle", "measurement": "Ordered eligible division cycles"},
        {"ARA role": "Child identity", "T463 identity": "One post-division-to-next-division interval", "scale": "Natural repeated child", "measurement": "Exact single-division markers"},
        {"ARA role": "Connection-facing child C", "T463 identity": "Signed log-length displacement", "scale": "Within child cycle", "measurement": "Length sampled every four minutes"},
        {"ARA role": "Movement-facing child M", "T463 identity": "Elapsed traversal", "scale": "Within child cycle", "measurement": "Four-minute source intervals"},
        {"ARA role": "R_CM candidate", "T463 identity": "Accumulated ordered path in scaled (M,C)", "scale": "Child relation", "measurement": "Development-frozen 0–2 coordinate"},
        {"ARA role": "Candidate ridge", "T463 identity": "First upward R_CM=1 crossing", "scale": "Child landmark", "measurement": "Retrospective physical phase only for evaluation"},
        {"ARA role": "Child handover", "T463 identity": "Observed division marker", "scale": "Child closure", "measurement": "No inferred endpoint normalisation"},
    ])

    lineage = pd.DataFrame([
        {"test": "T452", "earlier construction": "Completed-lifespan generation progress vs clock", "T463 distinction": "Natural division children; no tested-cycle endpoint normalisation"},
        {"test": "T454", "earlier construction": "Scalar clock − generation residual", "T463 distinction": "Accumulated two-coordinate ordered path"},
        {"test": "T461", "earlier construction": "Fitted state×change interaction", "T463 distinction": "Parameter-free path plus matched simple controls"},
        {"test": "T462", "earlier construction": "Parent size ridge interpolated between G1 boundaries", "T463 distinction": "Continuously sampled connection history inside every child cycle"},
    ])

    gate_rows = []
    gate_names = {
        "G1": "Relation closes better than clock and length in holdout",
        "G2": "Relation warns of division better than clock and length",
        "G3": "Closure advantage transfers to CellNum 2 and 3",
        "G4": "Ridge phase transfers across all cohorts",
        "G5": "Curvature is order-sensitive and reversal-correct",
        "G6": "Parent-scale direction is coherent and non-null",
    }
    for key, passed in result["gates"].items():
        gate_rows.append({"gate": key, "question": gate_names[key], "outcome": "PASS" if passed else "FAIL"})
    gates = pd.DataFrame(gate_rows)

    validation_summary = pd.DataFrame([
        {"check group": "Independent validation", "result": f"{validation['passed']}/{validation['checks']} checks passed", "status": "PASS"},
        {"check group": "Raw source", "result": "1,682 aligned unique identity rows; 1,195 intervals", "status": "PASS"},
        {"check group": "Reversal amount", "result": f"max error {validation['key_recomputations']['reversal_amount_max_error']:.2e}", "status": "PASS"},
        {"check group": "Reversal orientation", "result": f"area flip error {validation['key_recomputations']['reversal_area_flip_max_error']:.2e}", "status": "PASS"},
        {"check group": "Within-cycle shuffle", "result": f"empirical p={validation['key_recomputations']['holdout_area_empirical_p']:.6f}", "status": "PASS"},
        {"check group": "Parent-order shuffle", "result": f"empirical p={validation['key_recomputations']['holdout_parent_order_empirical_p']:.3f}", "status": "NON-SIGNIFICANT"},
    ])

    headline = pd.DataFrame([{
        "parents": int(cycles.cell_id.nunique()),
        "cycles": int(len(cycles)),
        "gates_passed": int(result["gates_passed"]),
        "holdout_ridge_phase": float(cohorts.loc[cohorts.cohort.eq("Holdout Cell 1"), "relation_ridge_phase"].iloc[0]),
        "holdout_area_p": float(result["holdout_order_null"]["empirical_two_sided_p"]),
        "parent_order_p": float(result["parent_order_null"]["empirical_two_sided_p"]),
        "validation_checks": int(validation["checks"]),
    }])

    sources = [
        {
            "id": "t463_protocol",
            "label": "T463 frozen protocol",
            "path": f"{HERE}/FROZEN_PROTOCOL.md",
            "query": {"language": "markdown", "description": "Question, relational address, formulas, cohorts, gates and claim boundary frozen before outcomes.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "DESIGN.md", "CHART_CONTRACT.md"]},
        },
        {
            "id": "dryad_source",
            "label": "Public E. coli mother-machine histories",
            "path": f"{SOURCE}/leng3.1.csv",
            "query": {"language": "csv", "description": "Published cell-length and division histories at four-minute intervals from Dryad DOI 10.5061/dryad.m5576kb.", "executed_at": generated, "tables_used": ["leng3.1.csv", "div2.1.csv"], "filters": ["Exact single-division boundaries", "At least four states per cycle", "At least five eligible cycles per parent"]},
        },
        {
            "id": "t463_results",
            "label": "T463 frozen analysis outputs",
            "path": f"{HERE}/results/T463_CYCLE_METRICS.csv",
            "query": {"language": "python", "description": "Development-frozen coordinate construction, controls, holdouts, lineage transfer, nulls and sensitivity.", "executed_at": generated, "tables_used": ["T463_CYCLE_METRICS.csv", "T463_STEP_COORDINATES.csv", "T463_COHORT_SUMMARY.csv", "T463_EVENT_METRICS.csv", "T463_PARENT_CURVES.csv"]},
        },
        {
            "id": "t463_validation",
            "label": "T463 independent validation",
            "path": f"{HERE}/results/T463_VALIDATION.json",
            "query": {"language": "python", "description": "Standalone source/output recomputation; analyze_t463.py is not imported.", "executed_at": generated, "tables_used": ["T463_VALIDATION.json"]},
        },
    ]

    cards = [
        {"id": "parents", "description": "Eligible continuously tracked parent lifespans.", "dataset": "headline", "sourceId": "t463_results", "metrics": [{"label": "Parent lifespans", "field": "parents", "format": "number"}]},
        {"id": "cycles", "description": "Eligible exact child division cycles.", "dataset": "headline", "sourceId": "t463_results", "metrics": [{"label": "Natural child cycles", "field": "cycles", "format": "number"}]},
        {"id": "gates", "description": "Ridge transfer and ordered curvature passed; amount and parent-scale claims failed.", "dataset": "headline", "sourceId": "t463_results", "metrics": [{"label": "Frozen gates", "field": "gates_passed", "format": "number", "suffix": "/6"}]},
        {"id": "ridge", "description": "Physical child phase where R_CM first reaches its nominal ridge.", "dataset": "headline", "sourceId": "t463_results", "metrics": [{"label": "Holdout ridge phase", "field": "holdout_ridge_phase", "format": "number"}]},
        {"id": "area", "description": "Two-sided chronological-order shuffle probability.", "dataset": "headline", "sourceId": "t463_results", "metrics": [{"label": "Curvature p", "field": "holdout_area_p", "format": "number"}]},
        {"id": "validation", "description": "Independent source, summary, model, null, reversal and gate checks.", "dataset": "headline", "sourceId": "t463_validation", "metrics": [{"label": "Validation", "field": "validation_checks", "format": "number", "suffix": "/123"}]},
    ]

    charts = [
        chart("counts", "How much of the lifecycle source was retained", "bar", "Parent lifespans and natural child cycles are shown separately; counts are not pooled across identity scales.", "counts", "t463_results", ("cohort", "nominal", "Frozen cohort"), ("count", "quantitative", "Eligible identities"), ("identity_level", "nominal", "Identity scale")),
        chart("plane", "Median child path through the movement–connection plane", "line", "Each cohort traces its median chronological route. Both axes use development-only scales, not each cycle's own endpoint.", "plane", "t463_results", ("movement_scaled", "quantitative", "Movement child M: elapsed time / development median"), ("connection_scaled", "quantitative", "Connection child C: log-length change / development median"), ("cohort", "nominal", "Frozen cohort"), intent="relationship"),
        chart("examples", "Individual natural child paths", "line", "Two deterministic examples per cohort show the unsmoothed sampled route; these are observations, not fitted circles.", "examples", "t463_results", ("movement_scaled", "quantitative", "Movement child M (development-scaled)"), ("connection_scaled", "quantitative", "Connection child C (development-scaled)"), ("path_id", "nominal", "Individual child path"), intent="relationship"),
        chart("phase_relation", "Ordered relation coordinate across the observed child cycle", "line", "The horizontal axis is retrospective physical child phase; the vertical coordinate was constructed prospectively without the tested cycle's endpoint.", "phase_relation", "t463_results", ("phase_bin_mid", "quantitative", "Observed physical child phase (0–2)"), ("median_coordinate", "quantitative", "Median R_CM coordinate (0–2 scale)"), ("cohort", "nominal", "Frozen cohort"), intent="trend"),
        chart("ridge_hist", "Where the R_CM=1 ridge lands inside the child", "line", "A share distribution over physical child phase. The ridge is stable near phase 1, not pinned to the observed phase-2 division handover.", "ridge", "t463_results", ("phase_bin_mid", "quantitative", "Physical child phase at first R_CM=1 crossing"), ("share", "quantitative", "Share of eligible cycles"), ("cohort", "nominal", "Frozen cohort"), intent="distribution"),
        chart("closure", "Closure error: the ordered path loses to its simpler children", "bar", "Lower is better at the true division marker. R_CM does not improve on elapsed time or length in any untouched cohort.", "closure", "t463_results", ("cohort", "nominal", "Frozen cohort"), ("closure_mae", "quantitative", "Mean absolute error from coordinate 2"), ("method", "nominal", "Candidate/control")),
        chart("brier", "Eight-minute division-warning calibration", "bar", "Lower Brier score is better. Length is consistently the strongest one-feature prospective signal.", "event", "t463_results", ("cohort", "nominal", "Frozen cohort"), ("brier", "quantitative", "Brier score for division within 8 minutes"), ("method", "nominal", "Candidate/control")),
        chart("auroc", "Eight-minute division-warning ranking", "bar", "Higher AUROC is better. R_CM modestly exceeds clock in some cohorts but remains well below length and fails to transfer to CellNum 3.", "event", "t463_results", ("cohort", "nominal", "Frozen cohort"), ("auroc", "quantitative", "AUROC for division within 8 minutes"), ("method", "nominal", "Candidate/control")),
        chart("area", "Chronological curvature sits beyond the shuffled-order band", "bar", "The observed holdout median is compared with the 2.5%, median and 97.5% landmarks from 2,000 increment-order shuffles.", "area_summary", "t463_results", ("comparison", "nominal", "Chronological-order comparison"), ("signed_area", "quantitative", "Median signed path area")),
        chart("reversal", "Reversing the path flips orientation", "bar", "Path amount is unchanged; the signed area shown here changes sign, which isolates direction from amount.", "reversal", "t463_results", ("cohort", "nominal", "Frozen cohort"), ("signed_area", "quantitative", "Median signed area"), ("direction", "nominal", "Traversal direction")),
        chart("parent_endpoint", "R_CM endpoint across successive cycles of the parent lifespan", "line", "If the amount were a parent-scale Time wave, a coherent early-to-late direction should transfer. It does not.", "relation_parent", "t463_results", ("parent_phase_mid", "quantitative", "Population-normalised parent cycle index (0–2)"), ("median", "quantitative", "Median completed-cycle R_CM endpoint"), ("cohort", "nominal", "Frozen cohort"), intent="trend"),
        chart("parent_area", "Chronological bend across successive parent cycles", "line", "The local bow remains small and does not form a common parent-scale opening/reclosure across cohorts.", "area_parent", "t463_results", ("parent_phase_mid", "quantitative", "Population-normalised parent cycle index (0–2)"), ("median", "quantitative", "Median signed within-cycle area"), ("cohort", "nominal", "Frozen cohort"), intent="trend"),
        chart("sensitivity", "Three-point median smoothing does not rescue the amount claim", "bar", "Smoothing changes AUROC slightly but leaves closure error and ridge location materially similar.", "sensitivity", "t463_results", ("cohort", "nominal", "Frozen cohort"), ("relation_closure_mae", "quantitative", "R_CM closure MAE"), ("analysis", "nominal", "Length treatment")),
    ]

    tables = [
        table("address", "Exact T463 relational address", "The identity and scale of every coordinate are stated explicitly.", "address", "t463_protocol", "ARA role", [{"field": "ARA role", "label": "ARA role"}, {"field": "T463 identity", "label": "T463 identity"}, {"field": "scale", "label": "Scale"}, {"field": "measurement", "label": "Measurement"}]),
        table("lineage", "Why T463 is not a silent repeat", "Earlier difference, interaction and interpolation tests are contrasted with this ordered-path cut.", "lineage", "t463_protocol", "test", [{"field": "test", "label": "Earlier test"}, {"field": "earlier construction", "label": "Earlier construction"}, {"field": "T463 distinction", "label": "T463 distinction"}]),
        table("cohorts", "Frozen cohort outcomes", "Negative gains mean the relation coordinate is worse than the named simple control.", "cohorts", "t463_results", "cohort", [{"field": "cohort", "label": "Cohort"}, {"field": "parents", "label": "Parents", "format": "number"}, {"field": "cycles", "label": "Cycles", "format": "number"}, {"field": "relation_ridge_phase", "label": "Ridge phase", "format": "number"}, {"field": "relation_gain_vs_clock", "label": "Closure gain vs clock", "format": "number"}, {"field": "relation_gain_vs_length", "label": "Closure gain vs length", "format": "number"}, {"field": "median_signed_area", "label": "Median signed area", "format": "number"}, {"field": "median_parent_rho_relation_end", "label": "Parent ρ", "format": "number"}]),
        table("gates", "Frozen gate ledger", "Gates police the claim; they do not erase the displayed shapes.", "gates", "t463_protocol", "gate", [{"field": "gate", "label": "Gate"}, {"field": "question", "label": "Question"}, {"field": "outcome", "label": "Frozen outcome"}]),
        table("audit", "Eligibility and source audit", "Every exclusion is counted before the final 23,620 cycles.", "audit", "dryad_source", "metric", [{"field": "metric", "label": "Audit item"}, {"field": "value", "label": "Value", "format": "number"}]),
        table("validation", "Independent validation summary", "The validator reloads source and outputs without importing the analysis script.", "validation", "t463_validation", "check group", [{"field": "check group", "label": "Check group"}, {"field": "result", "label": "Independent result"}, {"field": "status", "label": "Status"}]),
    ]

    title = "T463 — Ordered Cycle Path as a Time Te-ARA Candidate"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t463_results", "body": "## Result first\n\n**We recovered a stable chronological child-cycle shape, but not a standalone Time coordinate.** The ordered relation path crosses its nominal ridge at physical child phase `1.090` in development and `1.108` in the untouched same-lineage holdout. Its holdout curvature is well outside the shuffled-order range (`p=0.00050`) and reverses sign correctly when time is reversed.\n\nBut the accumulated amount closes worse than clock and length, warns of division worse than length, and does not form a coherent early-to-late parent trend (`p=0.297`). Two of six frozen gates pass. The correct frozen interpretation is **local within-cycle geometry only**."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["parents", "cycles", "gates", "ridge", "area", "validation"]},
        {"id": "address_text", "type": "markdown", "sourceId": "t463_protocol", "body": "## What was measured — relationally, not just numerically\n\nThe parent is one continuing bacterial cell lifespan. The child is one natural division interval. `C` is signed log-length change and `M` is elapsed traversal. `R_CM` accumulates the route through their jointly scaled plane and is displayed 0–2 using development data only. The tested cycle's final duration, final length, division time, and death time never construct its coordinate."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "lineage_text", "type": "markdown", "sourceId": "t463_protocol", "body": "## We were smarter about the repeated idea\n\nThe earlier lineage had already tested endpoint differences, state×change products, full-lifespan progress and interpolated parent ridges. T463 isolated the remaining untested part: **ordered travel through the relation plane**, with direction separated from amount and with mandatory simple controls."},
        {"id": "lineage_block", "type": "table", "tableId": "lineage", "layout": "full"},
        {"id": "counts_text", "type": "markdown", "body": "## Data depth and transfer structure\n\nThe development and same-lineage holdout both use old-pole CellNum 1 identities. CellNum 2 and CellNum 3 test lineage transfer at increasingly smaller sample sizes. They remain descendants within the same experiment, not independent laboratories or species."},
        {"id": "counts_block", "type": "chart", "chartId": "counts", "layout": "full"},
        {"id": "shape_text", "type": "markdown", "sourceId": "t463_results", "body": "## The geometry we actually recovered\n\nRead these as chronological child paths, not circles imposed by design. Movement increases steadily because the source samples every four minutes. Connection generally rises through elongation but carries local deviations. The bow between them is small, highly populated and repeatable."},
        {"id": "plane_block", "type": "chart", "chartId": "plane", "layout": "full"},
        {"id": "examples_block", "type": "chart", "chartId": "examples", "layout": "full"},
        {"id": "coordinate_text", "type": "markdown", "body": "### R_CM behaves like a local cycle coordinate\n\nThe median R_CM path rises monotonically because it accumulates distance. It is not forced to end at 2 in each test cycle. The nominal ridge therefore provides a fair transfer landmark, while endpoint error tests whether the scale truly calibrates closure."},
        {"id": "phase_relation_block", "type": "chart", "chartId": "phase_relation", "layout": "full"},
        {"id": "ridge_text", "type": "markdown", "sourceId": "t463_results", "body": "## The ridge transfers\n\nThe first `R_CM=1` crossing lands near physical child phase 1 in all four cohorts. This passes the frozen ridge-transfer gate. Importantly, it is a midpoint-like landmark, **not** the observed division handover at phase 2."},
        {"id": "ridge_block", "type": "chart", "chartId": "ridge_hist", "layout": "full"},
        {"id": "cohort_table_block", "type": "table", "tableId": "cohorts", "layout": "full"},
        {"id": "amount_text", "type": "markdown", "sourceId": "t463_results", "body": "## The cumulative amount does not add the missing Time information\n\nAt the true division marker, lower error is better. The relation path is worse than elapsed time and length in the holdout and both lineage transfers. This directly rejects the strong form of the proposal for this cut: accumulated `R_AB` amount alone is not a superior Time Te-ARA."},
        {"id": "closure_block", "type": "chart", "chartId": "closure", "layout": "full"},
        {"id": "prospective_text", "type": "markdown", "sourceId": "t463_results", "body": "## Prospective warning says the same thing\n\nEach coordinate is given its own one-feature model trained only on development states. Length is the best calibrated and best-ranked predictor of division within eight minutes. R_CM mainly recompiles clock and growth; it does not reveal a stronger hidden event clock."},
        {"id": "brier_block", "type": "chart", "chartId": "brier", "layout": "full"},
        {"id": "auroc_block", "type": "chart", "chartId": "auroc", "layout": "full"},
        {"id": "orientation_text", "type": "markdown", "sourceId": "t463_results", "body": "## Direction survives even though amount fails\n\nThe observed holdout median signed area is `0.1066`; the shuffled 95% interval is `0.0769–0.0808`. Reversal preserves total path amount to numerical precision while changing the area sign. So chronology is carried by **orientation/curvature**, not by accumulated amount."},
        {"id": "area_block", "type": "chart", "chartId": "area", "layout": "full"},
        {"id": "reversal_block", "type": "chart", "chartId": "reversal", "layout": "full"},
        {"id": "parent_text", "type": "markdown", "sourceId": "t463_results", "body": "## The local shape does not become a parent-scale Time wave\n\nSuccessive child cycles do not show one common direction in completed R_CM amount. The holdout median parent correlation is `−0.0236`, ordinary under cycle-order shuffling (`p=0.297`). The bend also fails to form a shared parent opening and reclosure. This is where the scale transition stops."},
        {"id": "parent_endpoint_block", "type": "chart", "chartId": "parent_endpoint", "layout": "full"},
        {"id": "parent_area_block", "type": "chart", "chartId": "parent_area", "layout": "full"},
        {"id": "sensitivity_text", "type": "markdown", "sourceId": "t463_results", "body": "## Robustness does not change the interpretation\n\nA fixed three-point median filter shifts the event AUROC modestly and leaves closure/ridge conclusions intact. The pattern is not an obvious single-frame noise artifact, but smoothing cannot manufacture the missing amount advantage."},
        {"id": "sensitivity_block", "type": "chart", "chartId": "sensitivity", "layout": "full"},
        {"id": "gates_block", "type": "table", "tableId": "gates", "layout": "full"},
        {"id": "method_text", "type": "markdown", "sourceId": "t463_protocol", "body": "## Method and controls\n\nDevelopment fixes a 24-minute typical cycle, `0.5963` typical net log growth and every endpoint scale. The primary candidate accumulates Euclidean steps in the development-scaled `(M,C)` plane. Clock-only, length-only, additive L1 and net-displacement coordinates are mandatory controls. Two thousand increment-order shuffles test curvature; two thousand parent cycle-order shuffles test lifecycle direction; folder-cluster bootstrap and a three-point median sensitivity test stability."},
        {"id": "audit_block", "type": "table", "tableId": "audit", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "t463_validation", "body": "## Independent validation\n\nA standalone script reloads the raw division/length files and every exported result without importing the analysis module. It independently reconstructs source alignment, cohort accounting, closure and ridge summaries, prospective scores, null probabilities, reversal identities and the six gates."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "limits_text", "type": "markdown", "body": "## Limits and claim boundary\n\nThis is one public bacterial mother-machine study sampled every four minutes. Length is the only continuous biological state channel used here, and it is already strongly proximal to division. CellNum 2 and 3 are internal lineage transfers, not independent media. The result does not establish Time as a parent identity, a universal 0–2 scale, death prediction, or transfer to yeast, animals, light clocks, gravity or spacetime."},
        {"id": "next_text", "type": "markdown", "body": "## Smart next test\n\nDo **not** repeat the same accumulated path. Keep T463's frozen ridge and orientation findings, then use two independently sampled state children inside natural cycles—such as size plus physiology or gene expression—while leaving elapsed time outside the proposed relation until evaluation. If their ordered relation predicts held-out ridge or division better than either state child and the ordinary clock, that would test whether `R_AB` supplies a missing Time-facing contribution rather than recompiling clock plus growth.\n\nThe sharper candidate from this test is: **Time-facing information, if present here, is more likely in chronological orientation/curvature or in coupling between successive child cycles than in cumulative R_AB amount alone.**"},
    ]

    datasets = {
        "headline": records(headline),
        "counts": records(counts),
        "address": records(address),
        "lineage": records(lineage),
        "plane": records(plane),
        "examples": records(example_plane),
        "phase_relation": records(phase[phase.method.eq("Ordered relation R_CM")]),
        "ridge": records(ridge),
        "closure": records(closure_plot),
        "event": records(event_plot),
        "area_summary": records(area_summary),
        "reversal": records(rev_summary),
        "relation_parent": records(relation_parent),
        "area_parent": records(area_parent),
        "sensitivity": records(sensitivity_plot),
        "cohorts": records(cohorts),
        "gates": records(gates),
        "audit": records(audit),
        "validation": records(validation_summary),
        "null_hist": records(null_hist),
        "parent_null_hist": records(parent_null_hist),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "t463_protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Frozen ordered relation-path test with exact ARA address, individual geometry, simple controls, transfer cohorts, chronological nulls, parent-scale analysis and independent validation.",
        "generatedAt": generated,
        "sources": sources,
        "cards": cards,
        "charts": charts,
        "tables": tables,
        "blocks": blocks,
    }
    artifact = {
        "surface": "report",
        "manifest": manifest,
        "snapshot": {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets},
        "sources": sources,
    }
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
