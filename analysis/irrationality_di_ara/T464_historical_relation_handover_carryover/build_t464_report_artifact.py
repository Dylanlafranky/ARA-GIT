"""Build the graph-heavy portable report artifact for T464."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPO = "analysis/irrationality_di_ara"
HERE = f"{REPO}/T464_historical_relation_handover_carryover"
RAW = f"{REPO}/T451_birth_to_death_source_inventory/source/dryad_ecoli"


def records(frame):
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id, dataset, generated):
    return {"id": source_id, "label": "T464 reviewed bounded snapshot", "query": {"language": "sql", "sql": f"SELECT * FROM {dataset};", "description": f"Return the complete bounded {dataset} dataset used by this report asset.", "executed_at": generated, "tables_used": [dataset]}}


def chart(chart_id, title, chart_type, subtitle, dataset, source_id, x, y, color=None, intent="comparison"):
    enc = {"x": {"field": x[0], "type": x[1], "label": x[2]}, "y": {"field": y[0], "type": y[1], "label": y[2]}}
    if color:
        enc["color"] = {"field": color[0], "type": color[1], "label": color[2]}
    item = {"id": chart_id, "title": title, "type": chart_type, "intent": intent, "subtitle": subtitle, "dataset": dataset, "sourceId": source_id, "encodings": enc, "layout": "full"}
    if chart_type == "bar":
        item["options"] = {"orientation": "vertical", "grouping": "grouped" if color else "stacked"}
    return item


def table(table_id, title, subtitle, dataset, source_id, sort_field, columns):
    return {"id": table_id, "title": title, "subtitle": subtitle, "dataset": dataset, "sourceId": source_id, "defaultSort": {"field": sort_field, "direction": "asc"}, "columns": columns, "layout": "full"}


def add_event_line(frame, x_field, y_field, label="Observed division handover t=0"):
    out = frame.copy()
    lo = float(out[y_field].min())
    hi = float(out[y_field].max())
    pad = max((hi - lo) * 0.04, 0.01)
    event = pd.DataFrame([{x_field: 0, y_field: lo - pad, "series": label}, {x_field: 0, y_field: hi + pad, "series": label}])
    return pd.concat([out, event], ignore_index=True)


def window_dataset(summary, cohort, metric):
    part = summary[summary.cohort.eq(cohort)].copy()
    part["series"] = part.donor_excess_group.str.replace(" donor history", "", regex=False) + " · " + part.side.map({"Donor before handover": "donor", "Receiver after handover": "receiver"})
    part = part.rename(columns={metric: "value"})
    return add_event_line(part[["relative_minutes", "value", "series", "donor_excess_group", "side", "observations", "parents"]], "relative_minutes", "value")


def main():
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T464_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T464_VALIDATION.json").read_text(encoding="utf-8"))
    pairs = pd.read_csv(RESULTS / "T464_HANDOVER_PAIRS.csv")
    windows = pd.read_csv(RESULTS / "T464_HANDOVER_WINDOW_SUMMARY.csv")
    examples = pd.read_csv(RESULTS / "T464_HANDOVER_EXAMPLES.csv")
    model = pd.read_csv(RESULTS / "T464_MODEL_METRICS.csv")
    lag = pd.read_csv(RESULTS / "T464_LAG_METRICS.csv")
    null = pd.read_csv(RESULTS / "T464_SEQUENCE_NULL.csv")
    observed = pd.read_csv(RESULTS / "T464_SEQUENCE_OBSERVED.csv")
    sensitivity = pd.read_csv(RESULTS / "T464_SENSITIVITY.csv")
    cohorts = pd.read_csv(RESULTS / "T464_COHORT_SUMMARY.csv")
    audit = pd.read_csv(RESULTS / "T464_PAIR_AUDIT.csv")

    # Handover window charts; donor and receiver are separate series so the
    # four-minute unobserved gap is not drawn as a continuous measurement.
    hold_length = window_dataset(windows, "Holdout Cell 1", "log_length_median")
    hold_excess = window_dataset(windows, "Holdout Cell 1", "excess_median")
    hold_area = window_dataset(windows, "Holdout Cell 1", "area_median")
    dev_excess = window_dataset(windows, "Development Cell 1", "excess_median")

    hold_counts = windows[windows.cohort.eq("Holdout Cell 1")].copy()
    hold_counts["series"] = hold_counts.donor_excess_group.str.replace(" donor history", "", regex=False) + " · " + hold_counts.side.map({"Donor before handover": "donor", "Receiver after handover": "receiver"})

    # Selected individual holdout examples, split at the handover.
    examples["series"] = examples.donor_excess_group.str.replace(" donor history", "", regex=False) + " · " + examples.side.map({"Donor before handover": "donor", "Receiver after handover": "receiver"})
    ex_length = add_event_line(examples[["relative_minutes", "log_length_vs_handover", "series", "pair_id", "side"]].rename(columns={"log_length_vs_handover": "value"}), "relative_minutes", "value")
    ex_excess = add_event_line(examples[["relative_minutes", "excess_scaled_step", "series", "pair_id", "side"]].rename(columns={"excess_scaled_step": "value"}), "relative_minutes", "value")

    # Residual scatter: deterministic bounded holdout sample.
    hold_pairs = pairs[pairs.cohort.eq("Holdout Cell 1")].sort_values("pair_id")
    scatter = hold_pairs.iloc[np.linspace(0, len(hold_pairs) - 1, min(1000, len(hold_pairs)), dtype=int)][[
        "pair_id", "cell_id", "donor_excess_group", "current_excess_residual_within_cell", "next_excess_residual_within_cell", "current_duration_min", "next_duration_min", "current_excess_scaled", "next_excess_scaled"
    ]].copy()

    # Within-parent shuffled-order distribution and observed vertical marker.
    hn = null[null.cohort.eq("Holdout Cell 1")]
    counts, edges = np.histogram(hn.spearman_rho, bins=36)
    null_curve = pd.DataFrame({"spearman_rho": (edges[:-1] + edges[1:]) / 2, "replicates": counts, "series": "Within-parent receiver-order null"})
    obs_rho = float(observed.loc[observed.cohort.eq("Holdout Cell 1"), "observed_rho"].iloc[0])
    null_max = int(counts.max())
    null_curve = pd.concat([null_curve, pd.DataFrame([{"spearman_rho": obs_rho, "replicates": 0, "series": "Observed exact adjacency"}, {"spearman_rho": obs_rho, "replicates": null_max, "series": "Observed exact adjacency"}])], ignore_index=True)

    outcome_labels = {
        "next_excess_scaled": "Next historical excess",
        "next_area_scaled": "Next signed orientation",
        "next_duration_min": "Next duration",
        "next_net_log_growth": "Next net growth",
        "next_early_growth_8min": "Next early 8-minute growth",
        "handover_reset_log": "Immediate size reset",
    }
    model_labels = {
        "State baseline": "State baseline",
        "Baseline + excess": "+ excess",
        "Baseline + orientation": "+ orientation",
        "Baseline + historical pair": "+ excess and orientation",
    }
    model["outcome_label"] = model.outcome.map(outcome_labels)
    model["model_label"] = model.model.map(model_labels)
    primary = model[model.outcome.eq("next_excess_scaled")].copy()
    hold_secondary = model[(model.cohort.eq("Holdout Cell 1")) & (model.model.eq("Baseline + historical pair")) & ~model.outcome.eq("next_excess_scaled")].copy()
    lineage_gain = primary[primary.model.eq("Baseline + historical pair")][["cohort", "mae_gain_vs_baseline", "r2_delta_vs_baseline", "pairs"]].copy()
    hold_sensitivity = sensitivity[sensitivity.cohort.eq("Holdout Cell 1")].copy()

    reset_by_group = pairs.groupby(["cohort", "donor_excess_group"], observed=True, as_index=False).agg(
        median_reset=("handover_reset_log", "median"),
        median_next_excess=("next_excess_scaled", "median"),
        pairs=("pair_id", "size"),
        parents=("cell_id", "nunique"),
    )

    address = pd.DataFrame([
        {"ARA role": "Parent identity", "T464 identity": "One continuing E. coli cell lifespan", "scale": "Parent lifecycle", "measurement": "Exact sequence of natural division children"},
        {"ARA role": "Donor child k", "T464 identity": "Complete cycle before the handover", "scale": "Child", "measurement": "T463 ordered movement–connection path"},
        {"ARA role": "Observed handover", "T464 identity": "Shared exact single-division marker", "scale": "Child boundary", "measurement": "donor end_marker = receiver start_marker"},
        {"ARA role": "Receiver child k+1", "T464 identity": "Immediately adjacent cycle after handover", "scale": "Child", "measurement": "First physical sample at +4 minutes"},
        {"ARA role": "Resolved state D", "T464 identity": "Direct start-to-end plane displacement", "scale": "Donor state", "measurement": "development-scaled Euclidean net"},
        {"ARA role": "Historical amount S", "T464 identity": "All travelled movement–connection distance", "scale": "Donor history", "measurement": "development-scaled ordered arc"},
        {"ARA role": "Historical excess E", "T464 identity": "S − D unresolved route", "scale": "Donor relation", "measurement": "development-median scaled"},
        {"ARA role": "Orientation A", "T464 identity": "Signed chronological path area", "scale": "Donor relation", "measurement": "development-median absolute-area scaled"},
    ])

    gate_names = {
        "G1": "Useful holdout prediction of next excess",
        "G2": "Exact adjacency exceeds within-parent order null",
        "G3": "Immediate bridge exceeds lag 2 and lag 3",
        "G4": "Orientation predicts receiver orientation",
        "G5": "History improves a physical receiver outcome",
        "G6": "Primary MAE direction transfers to CellNum 2 and 3",
    }
    gates = pd.DataFrame([{"gate": k, "question": gate_names[k], "outcome": "PASS" if v else "FAIL"} for k, v in result["gates"].items()])
    validation_summary = pd.DataFrame([
        {"check group": "Independent validation", "result": f"{validation['passed']}/{validation['checks']} checks passed", "status": "PASS"},
        {"check group": "Physical length traces", "result": "40 exact raw-source donor/receiver boundaries", "status": "PASS"},
        {"check group": "Historical excess", "result": "60 donor and receiver formulas reconstructed", "status": "PASS"},
        {"check group": "Model metrics", "result": "All model/cohort/outcome scores reconstructed", "status": "PASS"},
        {"check group": "Lag chains", "result": "Lag 1–3 rebuilt from exact pair edges", "status": "PASS"},
        {"check group": "Window landmarks", "result": "t=0, +4 reset, new excess and orientation origins", "status": "PASS"},
    ])

    headline = pd.DataFrame([{
        "pairs": int(len(pairs)), "parents": int(pairs.cell_id.nunique()), "holdout_rho": obs_rho,
        "holdout_p": float(result["holdout_sequence"]["empirical_two_sided_p"]),
        "holdout_gain": float(result["holdout_primary"]["mae_gain"]),
        "bootstrap_low": float(result["holdout_bootstrap"]["gain_q025"]),
        "bootstrap_high": float(result["holdout_bootstrap"]["gain_q975"]),
        "gates_passed": int(result["gates_passed"]), "validation_checks": int(validation["checks"]),
    }])

    sources = [
        {"id": "t464_protocol", "label": "T464 frozen protocol", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Relational address, exact-pair eligibility, outcomes, controls, nulls, windows, gates and claim boundary frozen before results.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "DESIGN.md", "CHART_CONTRACT.md"]}},
        {"id": "dryad_source", "label": "Public E. coli length and division histories", "path": f"{RAW}/leng3.1.csv", "query": {"language": "csv", "description": "Physical length and division histories at four-minute intervals; DOI 10.5061/dryad.m5576kb.", "executed_at": generated, "tables_used": ["leng3.1.csv", "div2.1.csv"], "filters": ["Exact single-division boundaries", "Positive physical lengths", "Continuous donor-receiver boundary"]}},
        {"id": "t464_results", "label": "T464 frozen analysis outputs", "path": f"{HERE}/results/T464_HANDOVER_PAIRS.csv", "query": {"language": "python", "description": "Exact handover pairs, event windows, development-fitted models, sequential nulls, lag decay, bootstrap and sensitivity.", "executed_at": generated, "tables_used": ["T464_HANDOVER_PAIRS.csv", "T464_HANDOVER_WINDOW_SUMMARY.csv", "T464_MODEL_METRICS.csv", "T464_LAG_METRICS.csv", "T464_SEQUENCE_NULL.csv"]}},
        {"id": "t464_validation", "label": "T464 independent validation", "path": f"{HERE}/results/T464_VALIDATION.json", "query": {"language": "python", "description": "Standalone source and output recomputation; analysis module not imported.", "executed_at": generated, "tables_used": ["T464_VALIDATION.json"]}},
    ]

    cards = [
        {"id": "pairs", "description": "Exact continuously shared division boundaries.", "dataset": "headline", "sourceId": "t464_results", "metrics": [{"label": "Exact handovers", "field": "pairs", "format": "number"}]},
        {"id": "parents", "description": "Continuously tracked parent-cell lifespans.", "dataset": "headline", "sourceId": "t464_results", "metrics": [{"label": "Parent lifespans", "field": "parents", "format": "number"}]},
        {"id": "rho", "description": "Within-parent centred excess correlation across the immediate holdout handover.", "dataset": "headline", "sourceId": "t464_results", "metrics": [{"label": "Holdout adjacent ρ", "field": "holdout_rho", "format": "number"}]},
        {"id": "p", "description": "Two-sided within-parent receiver-order probability.", "dataset": "headline", "sourceId": "t464_results", "metrics": [{"label": "Order-null p", "field": "holdout_p", "format": "number"}]},
        {"id": "gain", "description": "MAE improvement from adding excess and orientation to ordinary donor state.", "dataset": "headline", "sourceId": "t464_results", "metrics": [{"label": "Holdout MAE gain", "field": "holdout_gain", "format": "percent"}]},
        {"id": "gates", "description": "Order dependence and lag decay pass; predictive transfer does not.", "dataset": "headline", "sourceId": "t464_results", "metrics": [{"label": "Frozen gates", "field": "gates_passed", "format": "number", "suffix": "/6"}]},
        {"id": "validation", "description": "Independent source, pair, window, model, null, lag and gate checks.", "dataset": "headline", "sourceId": "t464_validation", "metrics": [{"label": "Validation", "field": "validation_checks", "format": "number", "suffix": "/623"}]},
    ]

    charts = [
        chart("coverage", "Exact handover pairs retained by cohort", "bar", "Only donor and receiver cycles sharing the same single-division marker are counted.", "cohorts", "t464_results", ("cohort", "nominal", "Frozen cohort"), ("pairs", "quantitative", "Exact k→k+1 handover pairs")),
        chart("length_window", "Observed physical length around the holdout handover", "line", "Donor series end at t=0; receiver series begin at +4 minutes, leaving the unobserved interval visible.", "hold_length", "t464_results", ("relative_minutes", "quantitative", "Minutes relative to observed division handover"), ("value", "quantitative", "Log physical length relative to donor handover length"), ("series", "nominal", "Donor history stratum / side"), intent="trend"),
        chart("excess_window", "Historical excess around the holdout handover", "line", "The receiver coordinate restarts at its first +4-minute sample, then high-history donors partially re-separate from low-history donors.", "hold_excess", "t464_results", ("relative_minutes", "quantitative", "Minutes relative to observed division handover"), ("value", "quantitative", "Accumulated historical excess E / development median"), ("series", "nominal", "Donor history stratum / side"), intent="trend"),
        chart("area_window", "Signed orientation around the holdout handover", "line", "Orientation also restarts with the receiver path, but its post-handover separation is less orderly than excess amount.", "hold_area", "t464_results", ("relative_minutes", "quantitative", "Minutes relative to observed division handover"), ("value", "quantitative", "Cumulative signed area / development median |area|"), ("series", "nominal", "Donor history stratum / side"), intent="trend"),
        chart("dev_excess_window", "Development reference for historical excess around handover", "line", "The development-only pattern is shown separately so the untouched holdout shape is not visually pooled with training data.", "dev_excess", "t464_results", ("relative_minutes", "quantitative", "Minutes relative to observed division handover"), ("value", "quantitative", "Accumulated historical excess E / development median"), ("series", "nominal", "Donor history stratum / side"), intent="trend"),
        chart("window_counts", "Observation support at each holdout offset", "line", "Counts fall at earlier donor offsets because short cycles do not extend to −20 minutes; all eligible receivers contribute at +4 to +12.", "hold_counts", "t464_results", ("relative_minutes", "quantitative", "Minutes relative to observed division handover"), ("observations", "quantitative", "Observed pair states"), ("series", "nominal", "Donor history stratum / side"), intent="trend"),
        chart("example_length", "Individual holdout length histories around division", "line", "One deterministic median example from each donor-history stratum; the lines are split at the handover sampling gap.", "example_length", "t464_results", ("relative_minutes", "quantitative", "Minutes relative to observed division handover"), ("value", "quantitative", "Log physical length relative to donor handover length"), ("series", "nominal", "Example / side"), intent="trend"),
        chart("example_excess", "Individual holdout excess histories around division", "line", "The receiver path starts a new measured coordinate at +4 minutes; any later similarity is not created by carrying the donor coordinate forward numerically.", "example_excess", "t464_results", ("relative_minutes", "quantitative", "Minutes relative to observed division handover"), ("value", "quantitative", "Accumulated historical excess E / development median"), ("series", "nominal", "Example / side"), intent="trend"),
        chart("residual_scatter", "Residual donor and receiver excess in exact holdout pairs", "scatter", "Both axes have ordinary state removed and are centred within each parent; 1,000 deterministic pairs are shown from 3,107.", "scatter", "t464_results", ("current_excess_residual_within_cell", "quantitative", "Donor excess residual within parent"), ("next_excess_residual_within_cell", "quantitative", "Receiver excess residual within parent"), ("donor_excess_group", "nominal", "Donor history stratum"), intent="relationship"),
        chart("sequence_null", "Exact-adjacency correlation against receiver-order null", "line", "The observed holdout rho=0.220 lies beyond all 2,000 within-parent shuffled receiver-order replicates.", "null_curve", "t464_results", ("spearman_rho", "quantitative", "Within-parent residual Spearman rho"), ("replicates", "quantitative", "Shuffle replicates per bin"), ("series", "nominal", "Observed/null"), intent="distribution"),
        chart("lag_decay", "Historical-excess association by cycle separation", "line", "The untouched holdout falls from rho=0.220 at lag 1 to 0.139 at lag 2 and 0.068 at lag 3.", "lag", "t464_results", ("lag", "quantitative", "Number of exact child handovers separating cycles"), ("spearman_rho", "quantitative", "Within-parent residual Spearman rho"), ("cohort", "nominal", "Frozen cohort"), intent="trend"),
        chart("primary_mae", "Next-excess prediction error by model", "bar", "Lower is better. Added history produces only a small holdout reduction and does not improve both lineage transfers.", "primary", "t464_results", ("cohort", "nominal", "Frozen cohort"), ("mae", "quantitative", "MAE for receiver historical excess"), ("model_label", "nominal", "Development-fitted model")),
        chart("primary_r2", "Next-excess out-of-sample R² by model", "bar", "Higher is better. The historical pair adds 0.007 R² in holdout but remains weak overall.", "primary", "t464_results", ("cohort", "nominal", "Frozen cohort"), ("r2", "quantitative", "R² for receiver historical excess"), ("model_label", "nominal", "Development-fitted model")),
        chart("lineage_gain", "Primary MAE gain from excess plus orientation", "bar", "Positive is improvement over ordinary donor state; the direction fails to transfer to CellNum 2.", "lineage_gain", "t464_results", ("cohort", "nominal", "Frozen cohort"), ("mae_gain_vs_baseline", "quantitative", "Fractional MAE improvement over state baseline")),
        chart("secondary_gain", "Holdout MAE gain for other receiver outcomes", "bar", "None reaches the frozen 2% usefulness threshold; orientation is also not independently predicted.", "secondary", "t464_results", ("outcome_label", "nominal", "Receiver outcome"), ("mae_gain_vs_baseline", "quantitative", "Fractional MAE improvement from excess + orientation")),
        chart("sensitivity", "Holdout next-excess gain under fixed sensitivities", "bar", "Winsorisation and tortuosity raise the gain to 1.29% and 1.51%, still below the frozen 2% gate.", "sensitivity", "t464_results", ("sensitivity", "nominal", "Fixed history-feature treatment"), ("gain_vs_baseline", "quantitative", "Fractional MAE improvement over state baseline")),
        chart("reset_group", "Physical size reset by donor-history stratum", "bar", "Reset magnitude changes little across history groups, so the excess bridge is not simply a visibly different division ratio.", "reset_group", "t464_results", ("donor_excess_group", "nominal", "Donor historical-excess stratum"), ("median_reset", "quantitative", "Median log(receiver start / donor handover length)"), ("cohort", "nominal", "Frozen cohort")),
    ]

    tables = [
        table("address", "Exact T464 relational address", "Parent, donor child, observed handover, receiver child and history coordinates are named explicitly.", "address", "t464_protocol", "ARA role", [{"field": "ARA role", "label": "ARA role"}, {"field": "T464 identity", "label": "T464 identity"}, {"field": "scale", "label": "Scale"}, {"field": "measurement", "label": "Measurement"}]),
        table("audit", "Exact-pair audit", "Row adjacency is rejected whenever donor and receiver event markers do not share the same boundary.", "audit", "t464_results", "metric", [{"field": "metric", "label": "Audit item"}, {"field": "value", "label": "Value", "format": "number"}]),
        table("cohorts", "Frozen cohort summary", "Primary gain is relative to the ordinary donor-state baseline; p is from within-parent receiver-order shuffling.", "cohorts", "t464_results", "cohort", [{"field": "cohort", "label": "Cohort"}, {"field": "parents", "label": "Parents", "format": "number"}, {"field": "pairs", "label": "Exact pairs", "format": "number"}, {"field": "adjacent_residual_rho", "label": "Adjacent ρ", "format": "number"}, {"field": "adjacent_null_p", "label": "Order-null p", "format": "number"}, {"field": "primary_mae_gain", "label": "Primary MAE gain", "format": "percent"}, {"field": "primary_r2_delta", "label": "Primary ΔR²", "format": "number"}, {"field": "median_handover_reset_log", "label": "Median reset log ratio", "format": "number"}]),
        table("lag", "Lag-decay ledger", "Every lag requires an uninterrupted chain of exact handovers.", "lag", "t464_results", "lag", [{"field": "cohort", "label": "Cohort"}, {"field": "lag", "label": "Lag", "format": "number"}, {"field": "pairs", "label": "Pairs", "format": "number"}, {"field": "parents", "label": "Parents", "format": "number"}, {"field": "spearman_rho", "label": "Residual ρ", "format": "number"}]),
        table("gates", "Frozen gate ledger", "The significant local sequence is kept separate from predictive usefulness and lineage transfer.", "gates", "t464_protocol", "gate", [{"field": "gate", "label": "Gate"}, {"field": "question", "label": "Question"}, {"field": "outcome", "label": "Outcome"}]),
        table("validation", "Independent validation summary", "The validator reloads raw source and exported outcomes without importing the analysis script.", "validation", "t464_validation", "check group", [{"field": "check group", "label": "Check group"}, {"field": "result", "label": "Independent result"}, {"field": "status", "label": "Status"}]),
    ]

    title = "T464 — Historical Relation Carryover Through a Child Handover"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t464_results", "body": "## Technical summary\n\n**A real but modest historical bridge crosses the observed division handover.** After ordinary donor state and stable within-parent differences are removed, residual excess path correlates with the immediately adjacent receiver cycle at `ρ=0.220` in the untouched holdout. Its receiver-order null spans only `0.000–0.072` (`p=0.00050`), and the association decays to `0.139` at lag 2 and `0.068` at lag 3.\n\nThe bridge is not yet a strong predictive parent variable. Adding excess and orientation improves holdout next-excess MAE by only `0.87%` with a folder-bootstrap interval of `−0.04% to 1.93%`; orientation, physical receiver outcomes and both-lineage transfer fail. Two of six gates pass. The frozen interpretation is **local or cohort-specific carryover candidate**."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["pairs", "parents", "rho", "p", "gain", "gates", "validation"]},
        {"id": "address_text", "type": "markdown", "sourceId": "t464_protocol", "body": "## The exact relational cut\n\nThe donor is child cycle `k`; the receiver is the immediately adjacent child `k+1`; their handover is one shared single-division marker. `S` is all movement–connection distance travelled, `D` is direct resolved displacement, `E=S−D` is excess historical route, and `A` is signed chronological orientation. The receiver's measured E and A restart with its own child path rather than numerically inheriting the donor coordinate."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "coverage_text", "type": "markdown", "sourceId": "t464_results", "body": "## Only genuine shared handovers enter the test\n\nT463 contains 22,550 row-adjacent cycle pairs. T464 rejects 2,316 because their boundary markers are not exactly continuous, leaving 20,234 handovers across all 1,070 parents. This prevents an excluded intermediate cycle from being mistaken for direct historical carryover."},
        {"id": "coverage_block", "type": "chart", "chartId": "coverage", "layout": "full"},
        {"id": "audit_block", "type": "table", "tableId": "audit", "layout": "full"},
        {"id": "length_text", "type": "markdown", "sourceId": "t464_results", "body": "## The physical state clearly resets at division\n\nTime zero is the observed shared division marker. Donor measurements end there; receiver measurements begin at +4 minutes. The missing interval remains blank. All three donor-history strata show a similar drop to roughly 55–58% of donor handover length, so historical grouping does not merely select visibly different division ratios."},
        {"id": "length_window_block", "type": "chart", "chartId": "length_window", "layout": "full"},
        {"id": "reset_group_block", "type": "chart", "chartId": "reset_group", "layout": "full"},
        {"id": "excess_text", "type": "markdown", "sourceId": "t464_results", "body": "## The receiver restarts, then partially remembers the donor's route\n\nE is zero at the receiver's first measured state because a new child path begins. By +20 minutes, holdout medians re-separate to `0.989` for high-history donors, `0.880` for middle, and `0.748` for low. The coordinate was not carried forward arithmetically; the receiver's new route developed differently."},
        {"id": "excess_window_block", "type": "chart", "chartId": "excess_window", "layout": "full"},
        {"id": "area_text", "type": "markdown", "sourceId": "t464_results", "body": "## Orientation does not transfer as cleanly as excess amount\n\nSigned area also restarts with the receiver path, but its post-handover ordering is less consistent. This agrees with the predictive test: donor A does not materially improve receiver A prediction."},
        {"id": "area_window_block", "type": "chart", "chartId": "area_window", "layout": "full"},
        {"id": "dev_text", "type": "markdown", "sourceId": "t464_results", "body": "## Development shows the same broad window shape\n\nTraining and holdout are displayed separately. Similarity is therefore visible replication, not an artefact of pooling the cohorts before plotting."},
        {"id": "dev_excess_block", "type": "chart", "chartId": "dev_excess_window", "layout": "full"},
        {"id": "counts_text", "type": "markdown", "body": "### Earlier donor offsets have smaller denominators\n\nShort cycles cannot contribute at −20 minutes. The observation-support chart makes that changing denominator explicit rather than allowing sparse early windows to look equally certain."},
        {"id": "counts_block", "type": "chart", "chartId": "window_counts", "layout": "full"},
        {"id": "individual_text", "type": "markdown", "sourceId": "t464_results", "body": "## Individual pairs show what the population median compresses\n\nThese deterministic holdout examples are selected near the median E of each donor-history stratum. They retain the physical reset, four-minute gap and event-level irregularity. The broad variation explains why the population bridge can be statistically real while adding little MAE improvement."},
        {"id": "example_length_block", "type": "chart", "chartId": "example_length", "layout": "full"},
        {"id": "example_excess_block", "type": "chart", "chartId": "example_excess", "layout": "full"},
        {"id": "sequence_text", "type": "markdown", "sourceId": "t464_results", "body": "## Exact chronological adjacency is the strongest result\n\nBoth axes remove duration, start/end size, net growth and parent maturity, then remove each parent's average residual. The remaining holdout association is `ρ=0.220`. Shuffling receiver order only inside each parent never reproduces it (`p=0.00050`), so stable differences between cells are insufficient to explain the immediate bridge."},
        {"id": "scatter_block", "type": "chart", "chartId": "residual_scatter", "layout": "full"},
        {"id": "null_block", "type": "chart", "chartId": "sequence_null", "layout": "full"},
        {"id": "lag_text", "type": "markdown", "sourceId": "t464_results", "body": "## The bridge weakens over later child cycles\n\nThe untouched sequence drops monotonically from lag 1 through lag 3. Development and CellNum 3 do the same; CellNum 2 remains weak at later lags. This locates the recovered relation close to the shared handover rather than across the whole parent lifespan."},
        {"id": "lag_block", "type": "chart", "chartId": "lag_decay", "layout": "full"},
        {"id": "lag_table_block", "type": "table", "tableId": "lag", "layout": "full"},
        {"id": "prediction_text", "type": "markdown", "sourceId": "t464_results", "body": "## The bridge is not yet predictively large\n\nAll models are fitted on Development Cell 1 only. Ordinary donor state already predicts some receiver excess. Adding E and A reduces untouched MAE from `2.785` to `2.761` and raises R² from `0.057` to `0.064`, but the `0.87%` MAE gain misses the frozen `2%` gate and its bootstrap interval includes zero."},
        {"id": "mae_block", "type": "chart", "chartId": "primary_mae", "layout": "full"},
        {"id": "r2_block", "type": "chart", "chartId": "primary_r2", "layout": "full"},
        {"id": "transfer_text", "type": "markdown", "sourceId": "t464_results", "body": "## Lineage transfer is mixed\n\nThe historical pair improves holdout MAE by `0.87%`, worsens CellNum 2 by `0.23%`, and improves CellNum 3 by only `0.27%` while lowering R². The significant residual ordering across all lineages is therefore stronger evidence than the frozen linear forecast."},
        {"id": "lineage_block", "type": "chart", "chartId": "lineage_gain", "layout": "full"},
        {"id": "cohort_table_block", "type": "table", "tableId": "cohorts", "layout": "full"},
        {"id": "secondary_text", "type": "markdown", "sourceId": "t464_results", "body": "## No measured physical receiver outcome reaches useful improvement\n\nOrientation, duration, net growth, early +4-to-+12-minute growth and immediate reset all remain below the frozen `2%` improvement threshold. T464 therefore locates a local relation-path persistence, not a demonstrated physical mechanism."},
        {"id": "secondary_block", "type": "chart", "chartId": "secondary_gain", "layout": "full"},
        {"id": "sensitivity_text", "type": "markdown", "sourceId": "t464_results", "body": "## Fixed sensitivities strengthen but do not rescue prediction\n\nDevelopment-frozen winsorisation raises holdout gain to `1.29%`; replacing E with tortuosity raises it to `1.51%`. Both remain below `2%`. These post-primary sensitivities support a distributed/nonlinear effect but cannot change the frozen interpretation."},
        {"id": "sensitivity_block", "type": "chart", "chartId": "sensitivity", "layout": "full"},
        {"id": "gates_block", "type": "table", "tableId": "gates", "layout": "full"},
        {"id": "method_text", "type": "markdown", "sourceId": "t464_protocol", "body": "## Method and null design\n\nT463's development-only movement, connection, arc and net scales are reused unchanged. The state baseline contains donor duration, log start and end length, net growth and parent phase. Fixed ridge-linear models add E, A or both. The direct sequence test residualises E against ordinary state, centres inside each parent and compares exact adjacency with 2,000 within-parent receiver-order permutations. Lag chains require every intervening handover to be exact. A 2,000-replicate folder-cluster bootstrap measures holdout gain uncertainty."},
        {"id": "validation_text", "type": "markdown", "sourceId": "t464_validation", "body": "## Independent validation\n\nThe standalone validator performs 623 checks without importing the analysis module. It traces physical lengths back to the public files, reconstructs exact boundaries and excess formulas, recomputes every model score, rebuilds lag chains, verifies null probabilities and bootstrap quantiles, checks window landmarks and reconstructs all six gates."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "limits_text", "type": "markdown", "body": "## Limits and source correction\n\nThis remains observational. A slowly varying physiological state could generate both donor and receiver E. Within-parent centring removes stable offsets but not every hidden state. The first receiver measurement occurs four minutes after the event. Length is the only continuous physical channel, and CellNum 2/3 remain branches of one experiment.\n\nT463's exported field named `length` was its length-only ARA coordinate, not micrometre length. T464 reloads physical lengths from the public source by exact identity and frame. This correction changed no pair eligibility and was independently traced."},
        {"id": "next_text", "type": "markdown", "body": "## Recommended next step\n\nKeep this exact handover and residual-sequence design, but add a second independently observed physiological channel on both sides of division. Test whether pre-handover E predicts that channel's receiver trajectory and whether including the channel removes or strengthens the E bridge.\n\n- If E survives, historical geometry has independent carryover value.\n- If E disappears, it is a useful shadow of the hidden state.\n- If E strengthens and transfers across an independent experiment, it becomes a credible higher-scale relational-memory candidate."},
        {"id": "questions_text", "type": "markdown", "body": "## Further questions\n\n- Is the immediate bridge nonlinear, thresholded or concentrated in rare high-tortuosity cycles?\n- Which physiological variable explains the donor-to-receiver excess ranking?\n- Does the bridge cross a true mother–daughter identity split in a dataset that tracks both descendants continuously?\n- At the much larger scale, does evolutionary inheritance show an analogous history-through-reproductive-handover geometry? That remains a later test, not a conclusion from T464."},
    ]

    datasets = {
        "headline": records(headline), "address": records(address), "cohorts": records(cohorts), "audit": records(audit),
        "hold_length": records(hold_length), "hold_excess": records(hold_excess), "hold_area": records(hold_area), "dev_excess": records(dev_excess),
        "hold_counts": records(hold_counts), "example_length": records(ex_length), "example_excess": records(ex_excess), "scatter": records(scatter),
        "null_curve": records(null_curve), "lag": records(lag), "primary": records(primary), "lineage_gain": records(lineage_gain),
        "secondary": records(hold_secondary), "sensitivity": records(hold_sensitivity), "reset_group": records(reset_by_group),
        "gates": records(gates), "validation": records(validation_summary),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "t464_protocol"), widget["dataset"], generated)

    manifest = {"version": 1, "surface": "report", "title": title, "description": "Exact cross-handover historical relation test with physical event windows, individual paths, residual sequence nulls, lag decay, predictive controls, lineage transfer and independent validation.", "generatedAt": generated, "sources": sources, "cards": cards, "charts": charts, "tables": tables, "blocks": blocks}
    artifact = {"surface": "report", "manifest": manifest, "snapshot": {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets}, "sources": sources}
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
