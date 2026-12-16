"""Build the portable, geometry-first T470 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPO = "analysis/irrationality_di_ara"
HERE = f"{REPO}/T470_directional_ddrr_time_pyramid"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T470 bounded source snapshot",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete bounded {dataset} dataset used by this report asset.",
            "executed_at": generated,
            "tables_used": [dataset],
        },
    }


def chart(chart_id, title, chart_type, subtitle, dataset, source_id, x, y, color=None, intent="comparison"):
    enc = {
        "x": {"field": x[0], "type": x[1], "label": x[2]},
        "y": {"field": y[0], "type": y[1], "label": y[2]},
    }
    if color:
        enc["color"] = {"field": color[0], "type": color[1], "label": color[2]}
    item = {
        "id": chart_id,
        "title": title,
        "type": chart_type,
        "intent": intent,
        "subtitle": subtitle,
        "dataset": dataset,
        "sourceId": source_id,
        "encodings": enc,
        "layout": "full",
    }
    if chart_type == "bar":
        item["options"] = {"orientation": "vertical", "grouping": "grouped" if color else "stacked"}
    return item


def table(table_id, title, subtitle, dataset, source_id, sort_field, columns):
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


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T470_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T470_VALIDATION.json").read_text(encoding="utf-8"))
    states = pd.read_csv(RESULTS / "T470_STATE_METRICS.csv")
    flows = pd.read_csv(RESULTS / "T470_DDRR_FLOWS.csv")
    pol = pd.read_csv(RESULTS / "T470_POLARIZATION_CURVES.csv")
    eis = pd.read_csv(RESULTS / "T470_EIS_CURVES.csv")
    cv = pd.read_csv(RESULTS / "T470_CV_CURVES.csv")
    lsv = pd.read_csv(RESULTS / "T470_LSV_CURVES.csv")
    connection = pd.read_csv(RESULTS / "T470_CONNECTION_HISTORY.csv")
    physical = pd.read_csv(RESULTS / "T470_PHYSICAL_HISTORY.csv")
    recovery = pd.read_csv(RESULTS / "T470_RECOVERY_PLANE.csv")
    ddrr = pd.read_csv(RESULTS / "T470_DDRR_LONG.csv")
    flow_plane = pd.read_csv(RESULTS / "T470_FLOW_PLANE.csv")
    balance = pd.read_csv(RESULTS / "T470_BALANCE_HISTORY.csv")
    history = pd.read_csv(RESULTS / "T470_HISTORY_LONG.csv")
    history_plane = pd.read_csv(RESULTS / "T470_HISTORY_PLANE.csv")
    null = pd.read_csv(RESULTS / "T470_CHRONOLOGY_NULL.csv")
    sensitivity = pd.read_csv(RESULTS / "T470_SENSITIVITY.csv")
    extra = pd.read_csv(RESULTS / "T470_EXTRA_RECOVERY.csv")
    transfer_curves = pd.read_csv(RESULTS / "T470_TRANSFER_EIS_CURVES.csv")
    transfer_scans = pd.read_csv(RESULTS / "T470_TRANSFER_SCAN_METRICS.csv")
    transfer_spatial = pd.read_csv(RESULTS / "T470_TRANSFER_SPATIAL_METRICS.csv")
    transfer_summary = pd.read_csv(RESULTS / "T470_TRANSFER_SUMMARY.csv")
    quality = pd.read_csv(RESULTS / "T470_DATA_QUALITY.csv")

    total_in = float(flows["j_in"].sum())
    total_out = float(flows["j_out"].sum())
    headline = pd.DataFrame([{
        "children": len(flows),
        "outward": result["headline"]["outward_children"],
        "inward": result["headline"]["inward_recoveries"],
        "gross_in": total_in,
        "gross_out": total_out,
        "final_ca": result["headline"]["final_c_a"],
        "final_tb": result["headline"]["final_t_b"],
        "area_p": result["chronology"]["two_sided_p"],
        "next_p": result["chronology"]["balance_next_two_sided_p"],
        "transfer_retention": result["headline"]["transfer_2300_retention"],
        "validation": validation["passed"],
    }])

    address = pd.DataFrame([
        {"ARA role": "Parent identity", "Physical identity": "One 50 cm² PEM fuel cell", "scale": "Parent record", "measurement": "Nineteen diagnostic states over 20,000 voltage cycles"},
        {"ARA role": "Natural child", "Physical identity": "2,500-cycle stress interval plus intentional recovery", "scale": "Eight repeated children", "measurement": "Previous recovered → pre-recovery → post-recovery"},
        {"ARA role": "Grandchild: P", "Physical identity": "High-load performance", "scale": "Functional child", "measurement": "Voltage at 1.6 A/cm² relative to BoL"},
        {"ARA role": "Grandchild: E", "Physical identity": "Catalyst-active-area response", "scale": "Structural child", "measurement": "CV positive hysteresis area proxy relative to BoL"},
        {"ARA role": "Grandchild: Z", "Physical identity": "Transport/connection resistance", "scale": "Structural child", "measurement": "Inverse LF resistance relative to BoL"},
        {"ARA role": "Grandchild: I", "Physical identity": "Information-transfer coherence", "scale": "Functional child", "measurement": "Whole polarization-curve shape retained from BoL"},
        {"ARA role": "Parent renewal", "Physical identity": "Post-recovery combined Connection", "scale": "Parent state", "measurement": "C_A = 2 × geometric mean(P,E,Z,I)"},
        {"ARA role": "Historical bridge", "Physical identity": "Route taken through P,Q_C,I", "scale": "Ordered parent history", "measurement": "R_AB = path length − displacement"},
        {"ARA role": "Candidate Time-facing share", "Physical identity": "Unallocated complement after Connection", "scale": "Parent accounting", "measurement": "T_B = 2 − C_A; inferred, not directly observed"},
    ])

    interventions = flows[["child_label", "cycle", "shutdown", "soak", "previous_state", "pre_state", "post_state"]].copy()
    interventions["child"] = "Child " + interventions["child_label"].astype(str)

    timeline = states[["state_order", "cycle", "state_label", "phase", "shutdown", "soak"]].copy()
    timeline["series"] = timeline["phase"]

    selected = ["BoL", "2500 pre", "2500 post", "7500 pre", "7500 post", "12500 pre", "12500 post", "20000 pre", "20000 post"]
    pol_plot = pol[pol["state"].isin(selected)].copy()
    eis_plot = eis[eis["state"].isin(selected)].copy()
    cv_plot = cv[cv["state"].isin(selected)].copy()
    lsv_plot = lsv[lsv["state"].isin(selected)].copy()

    raw_voltage = physical[physical["metric"].eq("High-load voltage at 1.6 A/cm2")].copy()
    raw_resistance = physical[physical["metric"].eq("LF resistance")].copy()
    raw_cv = physical[physical["metric"].eq("CV active-area proxy")].copy()
    raw_lsv = physical[physical["metric"].eq("LSV crossover")].copy()

    time_pair = connection[connection["series"].isin(["Combined Connection C_A", "Inferred Time complement T_B"])].copy()
    flow_sums = ddrr.groupby("series", as_index=False)["value"].sum().rename(columns={"series": "flow", "value": "total"})
    flow_sums["series"] = flow_sums["flow"]
    extra_long = extra.melt(id_vars=["cycle", "soak"], value_vars=["delta_c_a", "delta_q_c", "delta_i_c"], var_name="metric", value_name="value")
    extra_long["series"] = extra_long["metric"].map({"delta_c_a": "Δ C_A", "delta_q_c": "Δ Q_C", "delta_i_c": "Δ I_C"})

    transfer_scans["series"] = transfer_scans["scan"].astype(str)
    transfer_spatial["series"] = transfer_spatial["cell"].map(lambda value: "reference" if int(value) == 0 else f"zone {int(value):02d}")
    transfer_summary["series"] = transfer_summary["source"]
    spatial_summary = transfer_summary[transfer_summary["source"].eq("spatial EIS")].copy()
    stack_summary = transfer_summary[transfer_summary["source"].eq("whole-stack EIS")].copy()

    quality_summary = quality.groupby(["source", "diagnostic"], dropna=False).agg(files=("file", "count"), present=("present", "sum"), rows=("rows", "sum")).reset_index()
    quality_summary["missing"] = quality_summary["files"] - quality_summary["present"]
    validation_table = pd.DataFrame([
        {"check group": "Published development-file MD5", "result": "95/95", "status": "PASS"},
        {"check group": "Raw development diagnostics", "result": "133/133", "status": "PASS"},
        {"check group": "State formulas", "result": "133/133", "status": "PASS"},
        {"check group": "DDRR component and aggregate formulas", "result": "184/184", "status": "PASS"},
        {"check group": "Chronology reconstruction", "result": "3/3", "status": "PASS"},
        {"check group": "Independent transfer raw EIS", "result": "246/246", "status": "PASS"},
    ])
    evidence = pd.DataFrame([
        {"rung": 1, "claim": "Measurement recovery", "reading": "Observed", "evidence": "Seven outward stress moves, six inward first recoveries; all raw diagnostics plotted."},
        {"rung": 2, "claim": "Directional DDRR pyramid", "reading": "Observed within one cell", "evidence": "Gross Repair, Replenishment, Degradation and Damage remain separable across eight children."},
        {"rung": 3, "claim": "Historical coupling", "reading": "Descriptive", "evidence": "R_AB accumulates independently of the C_A complement, but mechanism is not identified."},
        {"rung": 4, "claim": "Special chronology", "reading": "Not supported", "evidence": "Open-path area p=0.645; balance-to-next-state p=0.556."},
        {"rung": 5, "claim": "Connection-layer transfer", "reading": "Partial", "evidence": "Independent stack whole-EIS retention declines to 0.947; spatial median to 0.933."},
        {"rung": 6, "claim": "Universal Time equation", "reading": "Not tested", "evidence": "T_B is an inferred complement and the cell never reaches death or closure."},
    ])

    sources = [
        {"id": "protocol", "label": "T470 frozen protocol and chart contract", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Relational address, raw diagnostics, coordinates, DDRR ledger, chronology controls and claim boundary frozen before outcomes.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md", "SOURCE_SELECTION.md"]}},
        {"id": "development_source", "label": "Pivac & Barbir — Rejuvenation of Fuel Cells raw archive", "url": "https://doi.org/10.5281/zenodo.3631173", "query": {"language": "files", "description": "Public 50 cm² single-cell voltage-cycle archive with paired pre/post recovery polarization, EIS, CV and LSV diagnostics.", "executed_at": generated, "tables_used": ["95 deposited files", "Deliverable 1.5.pdf"]}},
        {"id": "transfer_source", "label": "Fensterle et al. — spatially resolved PEM stack durability archive", "url": "https://doi.org/10.5281/zenodo.20715542", "query": {"language": "files", "description": "Independent 10-cell stack whole and spatial EIS at BoL, 1150 h and 2300 h.", "executed_at": generated, "tables_used": ["EIS.zip", "spatiallyResolvedEIS.zip", "ReadMe_EIS_measurements.txt"]}},
        {"id": "transfer_paper", "label": "Fensterle et al. 2026 physical interpretation", "url": "https://doi.org/10.1016/j.ijhydene.2026.156060", "query": {"language": "article", "description": "Open-access methods and physical interpretation for whole-stack and spatially resolved EIS aging effects.", "executed_at": generated, "tables_used": ["Article sections 2.2.3 and 3.3", "Figures 9–10", "Table 4"]}},
        {"id": "results", "label": "T470 frozen analysis outputs", "path": f"{HERE}/results/T470_RESULT.json", "query": {"language": "python", "description": "Raw curves, state metrics, directional DDRR ledger, history coordinates, exact permutations, sensitivities and partial transfer.", "executed_at": generated, "tables_used": ["T470_STATE_METRICS.csv", "T470_DDRR_FLOWS.csv", "T470_CHRONOLOGY_NULL.csv", "T470_SENSITIVITY.csv"]}},
        {"id": "validation", "label": "T470 independent validation", "path": f"{HERE}/results/T470_VALIDATION.json", "query": {"language": "python", "description": "Standalone 794-check raw-source and formula reconstruction without importing the analysis module.", "executed_at": generated, "tables_used": ["T470_VALIDATION.json", "T470_VALIDATION_CHECKS.csv"]}},
    ]

    cards = [
        {"id": "children", "description": "Repeated stress-plus-recovery children in one parent cell.", "dataset": "headline", "sourceId": "development_source", "metrics": [{"label": "Primary children", "field": "children", "format": "number"}]},
        {"id": "arrows", "description": "Stress/recovery directions from measured C_A; inward recoveries are six of eight.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Outward stress moves", "field": "outward", "format": "number", "suffix": "/8"}]},
        {"id": "gross_in", "description": "Total structural repair plus functional replenishment.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Gross J_in", "field": "gross_in", "format": "number"}]},
        {"id": "gross_out", "description": "Total reversible degradation plus persistent damage.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Gross J_out", "field": "gross_out", "format": "number"}]},
        {"id": "final_ca", "description": "Final measured Connection allocation on the frozen 0–2 scale.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Final C_A", "field": "final_ca", "format": "number"}]},
        {"id": "final_tb", "description": "Inferred complement; not a directly observed Time field.", "dataset": "headline", "sourceId": "protocol", "metrics": [{"label": "Final inferred T_B", "field": "final_tb", "format": "number"}]},
        {"id": "chronology", "description": "Two-sided exact rank among all 8! child orders.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Flow-order p", "field": "area_p", "format": "number"}]},
        {"id": "transfer", "description": "Independent whole-stack inverse-resistance retention at 2300 h.", "dataset": "headline", "sourceId": "transfer_source", "metrics": [{"label": "Transfer retention", "field": "transfer_retention", "format": "number"}]},
        {"id": "validation_card", "description": "Standalone raw-source and formula checks.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Validation", "field": "validation", "format": "number", "suffix": "/794"}]},
    ]

    charts = [
        chart("timeline", "One parent, nineteen measured states and eight repeated children", "scatter", "Each point is a source-defined diagnostic state. Pre/post boundaries are physical shutdown/restart handovers, not ARA-selected gates.", "timeline", "development_source", ("state_order", "quantitative", "Diagnostic state order"), ("cycle", "quantitative", "Accumulated voltage cycles"), ("series", "nominal", "Physical phase"), "relationship"),
        chart("polarization", "Raw polarization mappings: degradation and recovery remain visible", "line", "Cell voltage across current density for selected pre/post states. Ascending and descending branches are retained separately.", "pol_plot", "development_source", ("current_density_a_cm2", "quantitative", "Current density (A/cm²)"), ("voltage_v", "quantitative", "Cell voltage (V)"), ("series", "nominal", "State / branch"), "trend"),
        chart("eis", "Raw development-cell Nyquist geometry", "line", "Real and imaginary impedance in mΩ for the same selected states. Larger rightward extent means greater total resistance under this diagnostic.", "eis_plot", "development_source", ("z_real_mohm", "quantitative", "Real impedance (mΩ)"), ("neg_z_imag_mohm", "quantitative", "−Imaginary impedance (mΩ)"), ("series", "nominal", "Diagnostic state"), "relationship"),
        chart("cv", "Raw CV child response", "line", "Final-cycle current-density loops. The derived E coordinate is positive hysteresis area from 0.05–0.40 V and remains explicitly a proxy, not exact ECSA.", "cv_plot", "development_source", ("voltage_v", "quantitative", "Cell potential (V)"), ("current_density_ma_cm2", "quantitative", "Current density (mA/cm²)"), ("series", "nominal", "State / branch"), "trend"),
        chart("lsv", "Raw LSV crossover response", "line", "The crossover proxy is the median current density between 0.35 and 0.45 V; the full selected traces remain visible.", "lsv_plot", "development_source", ("voltage_v", "quantitative", "Cell potential (V)"), ("current_density_ma_cm2", "quantitative", "Current density (mA/cm²)"), ("series", "nominal", "Diagnostic state"), "trend"),
        chart("raw_voltage", "High-load performance through every state", "line", "Raw voltage at 1.6 A/cm². Dips and rebounds show the functional side without ARA normalisation.", "raw_voltage", "results", ("state_order", "quantitative", "Diagnostic state order"), ("value", "quantitative", "Voltage at 1.6 A/cm² (V)"), ("series", "nominal", "Metric"), "trend"),
        chart("raw_resistance", "Low-frequency resistance through every state", "line", "Raw mΩ from the rightmost real EIS extent. Lower inverse retention contributes to outward Connection movement.", "raw_resistance", "results", ("state_order", "quantitative", "Diagnostic state order"), ("value", "quantitative", "LF resistance (mΩ)"), ("series", "nominal", "Metric"), "trend"),
        chart("raw_cv", "Catalyst-active-area proxy does not mirror performance", "line", "The CV proxy often moves differently from voltage and impedance; one post-7500 file is absent.", "raw_cv", "results", ("state_order", "quantitative", "Diagnostic state order"), ("value", "quantitative", "CV area proxy (mA·V)"), ("series", "nominal", "Metric"), "trend"),
        chart("raw_lsv", "Crossover is a damage-context channel, not part of C_A", "line", "LSV crossover is displayed as a physical diagnostic but is not inserted into the frozen four-component Connection composite.", "raw_lsv", "results", ("state_order", "quantitative", "Diagnostic state order"), ("value", "quantitative", "LSV crossover (mA/cm²)"), ("series", "nominal", "Metric"), "trend"),
        chart("connection", "Grandchildren disagree inside the parent Connection envelope", "line", "P, Q_C and I_C remain separate beside their combined C_A. Every value is retention/display-normalised to 0–2.", "connection", "results", ("state_order", "quantitative", "Diagnostic state order"), ("value", "quantitative", "Relative Connection coordinate (0–2)"), ("series", "nominal", "Measured component"), "trend"),
        chart("recovery", "Pre-to-post child handovers on the Q_C–I_C plane", "line", "Each two-point segment is one physical recovery arrow. Up/right is stronger integrity/coherence; the 7500 and 10000 children move adversely in combined C_A.", "recovery", "results", ("q_c", "quantitative", "Connection integrity Q_C (0–2)"), ("i_c", "quantitative", "Information coherence I_C (0–2)"), ("series", "nominal", "Repeated child"), "relationship"),
        chart("ddrr", "The RRDD pyramid keeps four gross directions visible", "bar", "Repair and Replenishment are inward-support proxies; Degradation and Damage are outward-loss proxies. Relative amounts are defined within each child.", "ddrr", "results", ("cycle", "nominal", "Child endpoint (cycles)"), ("value", "quantitative", "Relative gross flow"), ("series", "nominal", "DDRR branch")),
        chart("flow_totals", "Persistent damage is the largest accumulated branch", "bar", "Totals across one parent record; children are repeated measurements, not independent specimens.", "flow_sums", "results", ("flow", "nominal", "DDRR branch"), ("total", "quantitative", "Total relative flow"), ("series", "nominal", "DDRR branch")),
        chart("balance", "Net balance can hide active turnover", "line", "At 10,000 cycles J_in and J_out are both substantial while their difference is near zero.", "balance", "results", ("cycle", "quantitative", "Child endpoint (cycles)"), ("value", "quantitative", "Relative flow / balance"), ("series", "nominal", "Gross or net quantity"), "trend"),
        chart("flow_plane", "Chronological child path through outward/inward flow", "line", "The eight points form a descriptive open path. Its area is not unusual among all child orderings.", "flow_plane", "results", ("j_out", "quantitative", "Loss J_out"), ("j_in", "quantitative", "Support J_in"), ("series", "nominal", "Chronological path"), "relationship"),
        chart("time_pair", "Measured Connection and inferred Time complement", "line", "C_A and T_B sum to 2 by construction. Scientific content comes from C_A's independent diagnostics, not from the complement identity alone.", "time_pair", "protocol", ("state_order", "quantitative", "Diagnostic state order"), ("value", "quantitative", "ARA allocation (0–2)"), ("series", "nominal", "Measured or inferred coordinate"), "trend"),
        chart("history", "Historical R_AB is not the inferred complement", "line", "Cumulative and local path excess are display-scaled beside unscaled T_B. Their differing paths preserve the distinction between history and current allocation.", "history", "results", ("state_order", "quantitative", "Diagnostic state order"), ("value", "quantitative", "Display / inferred coordinate"), ("series", "nominal", "Historical or complement trace"), "trend"),
        chart("history_plane", "The parent route on the R_AB–Connection plane", "line", "Chronological state path from BoL to the final recovery. R_AB is display-normalised on x; C_A is measured on y.", "history_plane", "results", ("rab_hist_display_02", "quantitative", "Historical R_AB (display 0–2)"), ("c_a_connection", "quantitative", "Measured C_A (0–2)"), ("series", "nominal", "Chronological state path"), "relationship"),
        chart("null", "Exact child-order control: the observed path is ordinary", "line", "Distribution across all 40,320 child orderings. The observed signed area has two-sided p=0.645; reversal changes its sign.", "null", "results", ("area_midpoint", "quantitative", "Signed open-path area"), ("count", "quantitative", "Permutations per bin"), ("series", "nominal", "Null / observed / reversed"), "distribution"),
        chart("extra", "Long additional recoveries improve C_A through different children", "bar", "At 10,000 cycles the 91-hour gain is driven mainly by I_C despite lower Q_C; at 15,000 cycles the six-week gain is mainly Q_C.", "extra_long", "results", ("cycle", "nominal", "Cycle landmark"), ("value", "quantitative", "Change after additional recovery"), ("series", "nominal", "Connection quantity")),
        chart("transfer_nyquist", "Independent stack: raw whole-cell EIS moves with age", "line", "Median spectra across stack cells at BoL, 1150 h and 2300 h. This transfers the impedance/Connection layer only.", "transfer_curves", "transfer_source", ("z_real_mohm", "quantitative", "Real impedance (mΩ)"), ("neg_z_imag_mohm", "quantitative", "−Imaginary impedance (mΩ)"), ("series", "nominal", "Stack age"), "relationship"),
        chart("transfer_stack", "Whole-stack inverse-resistance retention declines", "line", "Median and raw-cell values are source-age comparisons; they are not paired recovery children.", "transfer_scans", "transfer_source", ("age_h", "quantitative", "Durability age (h)"), ("connection_retention", "quantitative", "Inverse-resistance retention"), ("series", "nominal", "Cell scan"), "trend"),
        chart("transfer_spatial", "Seventeen local EIS zones reveal asymmetric Connection loss", "line", "Local AC polarity is oriented to the positive-resistance half-plane before comparison. Most zones decline, but not identically.", "transfer_spatial", "transfer_source", ("age_h", "quantitative", "Durability age (h)"), ("connection_retention", "quantitative", "Zone inverse-resistance retention"), ("series", "nominal", "Reference / spatial zone"), "trend"),
        chart("transfer_summary", "Whole-stack and spatial medians agree on partial Connection decline", "line", "At 2300 h the medians are 0.947 and 0.933. This does not reproduce RRDD direction or T_B.", "transfer_summary", "transfer_source", ("age_h", "quantitative", "Durability age (h)"), ("median_retention", "quantitative", "Median inverse-resistance retention"), ("series", "nominal", "Measurement scale"), "trend"),
    ]

    tables = [
        table("address", "Exact relational address", "Every parent, child, grandchild, history and inferred coordinate is named before interpretation.", "address", "protocol", "ARA role", [{"field": "ARA role", "label": "ARA role"}, {"field": "Physical identity", "label": "Physical identity"}, {"field": "scale", "label": "Scale"}, {"field": "measurement", "label": "Measurement"}]),
        table("interventions", "Eight child protocols", "Shutdown method and soak duration change with chronology and remain explicit confounders.", "interventions", "development_source", "cycle", [{"field": "child", "label": "Child"}, {"field": "cycle", "label": "Cycles", "format": "number"}, {"field": "shutdown", "label": "Shutdown"}, {"field": "soak", "label": "Soak"}, {"field": "previous_state", "label": "Previous recovered"}, {"field": "pre_state", "label": "Pre"}, {"field": "post_state", "label": "Post"}]),
        table("flow_ledger", "Complete directional DDRR ledger", "The raw arrows, gross flows, net balance and parent changes are inspectable child by child.", "flows", "results", "cycle", [{"field": "cycle", "label": "Cycles", "format": "number"}, {"field": "shutdown", "label": "Shutdown"}, {"field": "repair", "label": "Repair", "format": "number"}, {"field": "replenishment", "label": "Replenishment", "format": "number"}, {"field": "degradation", "label": "Degradation", "format": "number"}, {"field": "damage", "label": "Damage", "format": "number"}, {"field": "b_rrdd", "label": "B_RRDD", "format": "number"}, {"field": "recovery_delta_c_a", "label": "Δ C_A recovery", "format": "number"}]),
        table("sensitivity", "Missing-CV and incomplete-child sensitivity", "All transparent alternatives preserve the adverse 7500 recovery; excluding that child makes chronology evidence weaker.", "sensitivity", "results", "analysis", [{"field": "analysis", "label": "Analysis"}, {"field": "flow_children", "label": "Children", "format": "number"}, {"field": "open_path_area", "label": "Open area", "format": "number"}, {"field": "area_two_sided_p", "label": "Area p", "format": "number"}, {"field": "terminal_rab_hist", "label": "Terminal R_AB", "format": "number"}, {"field": "c7500_post_c_a", "label": "7500 post C_A", "format": "number"}, {"field": "c7500_recovery_delta_c_a", "label": "7500 Δ C_A", "format": "number"}]),
        table("transfer_table", "Independent-source retention summary", "Whole-cell scans and local zones transfer only the EIS-derived Connection layer.", "transfer_summary", "transfer_source", "age_h", [{"field": "source", "label": "Scale"}, {"field": "age_h", "label": "Age h", "format": "number"}, {"field": "median_retention", "label": "Median retention", "format": "number"}, {"field": "q25_retention", "label": "Q25", "format": "number"}, {"field": "q75_retention", "label": "Q75", "format": "number"}, {"field": "observations", "label": "Observations", "format": "number"}]),
        table("evidence", "Evidence ladder", "The report separates recovered measurement geometry from chronology and universal-Time claims.", "evidence", "protocol", "rung", [{"field": "rung", "label": "Rung", "format": "number"}, {"field": "claim", "label": "Claim"}, {"field": "reading", "label": "Reading"}, {"field": "evidence", "label": "Evidence"}]),
        table("quality", "Source and row audit", "One development CV channel is absent; all other selected development diagnostics and every transfer EIS file parse.", "quality_summary", "validation", "source", [{"field": "source", "label": "Source"}, {"field": "diagnostic", "label": "Diagnostic"}, {"field": "files", "label": "Expected files", "format": "number"}, {"field": "present", "label": "Present", "format": "number"}, {"field": "missing", "label": "Missing", "format": "number"}, {"field": "rows", "label": "Parsed rows", "format": "number"}]),
        table("validation", "Independent validation ledger", "The validator does not import the analysis module.", "validation_table", "validation", "check group", [{"field": "check group", "label": "Check group"}, {"field": "result", "label": "Result"}, {"field": "status", "label": "Status"}]),
    ]

    title = "T470 — Directional DDRR Time Pyramid in a Repeatedly Recovered Fuel Cell"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": "## Technical summary\n\n**The proposed maintenance/loss pyramid is physically recoverable; a unique Time-wave chronology is not.** One public PEM cell supplies eight repeated stress-plus-recovery children and four grandchild diagnostics. Seven stress intervals reduce combined Connection allocation and six first recoveries restore it. Gross loss (`0.1856`) exceeds gross support (`0.1110`), leaving final `C_A = 1.8498` and inferred `T_B = 0.1502`. Yet the child path is ordinary among all `8!` orderings (`p = 0.645`), and current RRDD balance does not forecast the next renewal (`p = 0.556`). An independent 10-cell stack transfers the EIS Connection decline, not the full pyramid."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["children", "arrows", "gross_in", "gross_out", "final_ca", "final_tb", "chronology", "transfer", "validation_card"]},
        {"id": "address_text", "type": "markdown", "sourceId": "protocol", "body": "## Where we are in the fractal address\n\nThis is a **grandchild-to-parent** measurement. The parent is one cell. A natural child is 2,500 stress cycles plus one recovery handover. Four diagnostic grandchildren measure the structural and functional information that reaches the renewed parent. Historical `R_AB` and inferred `T_B` remain separate outputs. Nothing here is silently renamed as direct Time."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "timeline_text", "type": "markdown", "sourceId": "development_source", "body": "## The experiment creates the exact in/out architecture we needed\n\nBefore and after each intentional shutdown, the researchers measured polarization, EIS, CV and LSV. The filenames encode pre, post and two additional long-recovery states. Shutdown method and soak duration change after several children, so those interventions remain visible rather than being absorbed into a Time label."},
        {"id": "timeline_block", "type": "chart", "chartId": "timeline", "layout": "full"},
        {"id": "interventions_block", "type": "table", "tableId": "interventions", "layout": "full"},
        {"id": "raw_text", "type": "markdown", "sourceId": "development_source", "body": "## Raw physical children before ARA construction\n\nThese four plots are the source physics. Polarization shows delivered performance and shape; EIS shows resistance geometry; CV shows catalyst-active response; LSV shows crossover. The curves are not forced to agree. Their disagreements are the internal asymmetry the pyramid is meant to retain."},
        {"id": "pol_block", "type": "chart", "chartId": "polarization", "layout": "full"},
        {"id": "eis_block", "type": "chart", "chartId": "eis", "layout": "full"},
        {"id": "cv_block", "type": "chart", "chartId": "cv", "layout": "full"},
        {"id": "lsv_block", "type": "chart", "chartId": "lsv", "layout": "full"},
        {"id": "raw_history_text", "type": "markdown", "sourceId": "results", "body": "## Every raw summary across the complete parent record\n\nHigh-load voltage broadly falls and rebounds; LF resistance broadly rises; CV active-area response is not monotonic; LSV crossover changes on its own scale. `P` and `I` are distinct summaries of the same polarization instrument and therefore are not independent instruments—a limitation kept explicit."},
        {"id": "raw_voltage_block", "type": "chart", "chartId": "raw_voltage", "layout": "full"},
        {"id": "raw_resistance_block", "type": "chart", "chartId": "raw_resistance", "layout": "full"},
        {"id": "raw_cv_block", "type": "chart", "chartId": "raw_cv", "layout": "full"},
        {"id": "raw_lsv_block", "type": "chart", "chartId": "raw_lsv", "layout": "full"},
        {"id": "connection_text", "type": "markdown", "sourceId": "results", "body": "## The Connection envelope and its internal children\n\n`Q_C` combines the CV and inverse-resistance structural children; `I_C` preserves whole-curve information transfer; `P` keeps high-load function visible; `C_A` combines all available channels. The parent envelope declines gradually, while individual children can recover, stall or worsen at the same handover."},
        {"id": "connection_block", "type": "chart", "chartId": "connection", "layout": "full"},
        {"id": "recovery_block", "type": "chart", "chartId": "recovery", "layout": "full"},
        {"id": "pyramid_text", "type": "markdown", "sourceId": "results", "body": "## RRDD: the directional pyramid is present\n\nRepair and Replenishment describe inward support during recovery. Reversible Degradation and persistent Damage describe outward loss relative to the previous recovered parent. All four remain visible because the balance alone can erase high turnover. Persistent damage is the largest accumulated branch."},
        {"id": "ddrr_block", "type": "chart", "chartId": "ddrr", "layout": "full"},
        {"id": "flow_totals_block", "type": "chart", "chartId": "flow_totals", "layout": "full"},
        {"id": "balance_block", "type": "chart", "chartId": "balance", "layout": "full"},
        {"id": "flow_ledger_block", "type": "table", "tableId": "flow_ledger", "layout": "full"},
        {"id": "flow_plane_text", "type": "markdown", "sourceId": "results", "body": "## Shape is present; special chronology is not\n\nThe child points occupy a real inward/outward plane, but the observed open-path area is not extreme among all 40,320 orderings. Reversal changes orientation exactly. Removing the incomplete 7,500 child raises the empirical p-value to `0.864`. This does not erase the arrows; it blocks the stronger claim that their eight-step ordering reveals a unique Time loop."},
        {"id": "flow_plane_block", "type": "chart", "chartId": "flow_plane", "layout": "full"},
        {"id": "null_block", "type": "chart", "chartId": "null", "layout": "full"},
        {"id": "sensitivity_block", "type": "table", "tableId": "sensitivity", "layout": "full"},
        {"id": "time_text", "type": "markdown", "sourceId": "protocol", "body": "## What the Time-facing result actually is\n\n`T_B = 2 - C_A` is the current complement after Connection has been measured. `R_AB_hist` is accumulated route beyond direct displacement. Their distinction survives the whole record. The final cell is still highly functional, so `T_B = 0.1502` is a partial relative allocation—not terminal Time, death or proof of a universal field."},
        {"id": "time_pair_block", "type": "chart", "chartId": "time_pair", "layout": "full"},
        {"id": "history_block", "type": "chart", "chartId": "history", "layout": "full"},
        {"id": "history_plane_block", "type": "chart", "chartId": "history_plane", "layout": "full"},
        {"id": "extra_text", "type": "markdown", "sourceId": "results", "body": "## Longer recovery exposes different internal routes\n\nBoth additional recovery-only states raise `C_A`, but by different child paths. After 10,000 cycles, polarization coherence rebounds while `Q_C` weakens; after 15,000 cycles, structural `Q_C` carries most of the gain. The same parent renewal amount can therefore conceal different grandchild conversions."},
        {"id": "extra_block", "type": "chart", "chartId": "extra", "layout": "full"},
        {"id": "transfer_text", "type": "markdown", "sourceId": "transfer_paper", "body": "## Independent transfer: the middle Connection layer recurs\n\nA separate 10-cell, 280 cm² stack has whole-cell and 17-zone EIS at BoL, 1150 h and 2300 h. Whole-stack inverse-resistance retention falls to `0.947`; the spatial median falls to `0.933`. The source paper attributes rising resistance and inhomogeneity to membrane, catalyst and local transport ageing. Because this archive has no paired recovery episodes, it cannot transfer RRDD direction or inferred `T_B`."},
        {"id": "transfer_nyquist_block", "type": "chart", "chartId": "transfer_nyquist", "layout": "full"},
        {"id": "transfer_stack_block", "type": "chart", "chartId": "transfer_stack", "layout": "full"},
        {"id": "transfer_spatial_block", "type": "chart", "chartId": "transfer_spatial", "layout": "full"},
        {"id": "transfer_summary_block", "type": "chart", "chartId": "transfer_summary", "layout": "full"},
        {"id": "transfer_table_block", "type": "table", "tableId": "transfer_table", "layout": "full"},
        {"id": "evidence_text", "type": "markdown", "sourceId": "protocol", "body": "## Evidence ladder instead of a headline gate\n\nThe raw geometry carries the result. T470 recovers measurement arrows, a four-branch directional pyramid and a distinct historical coordinate. It does not recover unusual chronology, next-state prediction or a universal Time equation. That is a useful boundary, not a discarded test."},
        {"id": "evidence_block", "type": "table", "tableId": "evidence", "layout": "full"},
        {"id": "quality_text", "type": "markdown", "sourceId": "validation", "body": "## Data quality and independent reconstruction\n\nAll 95 deposited development files match their Zenodo MD5s. A standalone validator reconstructs every selected raw diagnostic, state formula, DDRR component, exact chronology statistic and transfer EIS value: `794/794` checks pass. One expected post-7500 CV file was never deposited; sensitivity bounds leave its adverse recovery direction unchanged."},
        {"id": "quality_block", "type": "table", "tableId": "quality", "layout": "full"},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Recommended next test\n\nKeep this exact four-layer address, but move to **multiple parent identities under one fixed stress and recovery protocol**. Freeze development parents and untouched parent holdouts. Compare whether current `C_A`, the four gross RRDD flows, and historical `R_AB` predict the next recovered parent state. This directly tests the claimed Time-facing coupling while separating identity asymmetry from the changing shutdown procedures that confound T470."},
    ]

    datasets = {
        "headline": records(headline),
        "address": records(address),
        "interventions": records(interventions),
        "timeline": records(timeline),
        "pol_plot": records(pol_plot),
        "eis_plot": records(eis_plot),
        "cv_plot": records(cv_plot),
        "lsv_plot": records(lsv_plot),
        "raw_voltage": records(raw_voltage),
        "raw_resistance": records(raw_resistance),
        "raw_cv": records(raw_cv),
        "raw_lsv": records(raw_lsv),
        "connection": records(connection),
        "recovery": records(recovery),
        "ddrr": records(ddrr),
        "flow_sums": records(flow_sums),
        "balance": records(balance),
        "flow_plane": records(flow_plane),
        "flows": records(flows),
        "null": records(null),
        "sensitivity": records(sensitivity),
        "time_pair": records(time_pair),
        "history": records(history),
        "history_plane": records(history_plane),
        "extra_long": records(extra_long),
        "transfer_curves": records(transfer_curves),
        "transfer_scans": records(transfer_scans),
        "transfer_spatial": records(transfer_spatial),
        "transfer_summary": records(transfer_summary),
        "quality_summary": records(quality_summary),
        "validation_table": records(validation_table),
        "evidence": records(evidence),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Geometry-first public-data test of grandchild Repair/Replenishment versus Degradation/Damage, renewed parent Connection, historical R_AB, inferred Time complement, exact chronology controls and partial EIS transfer.",
        "generatedAt": generated,
        "sources": sources,
        "cards": cards,
        "charts": charts,
        "tables": tables,
        "blocks": blocks,
    }
    artifact = {"surface": "report", "manifest": manifest, "snapshot": {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets}, "sources": sources}
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
