"""Build the graph-heavy portable T466 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
HERE = "analysis/irrationality_di_ara/T466_vertical_rrdd_rab_connection_mediation"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T466 bounded reviewed snapshot",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete bounded {dataset} dataset used by this report asset.",
            "executed_at": generated,
            "tables_used": [dataset],
        },
    }


def chart(chart_id, title, chart_type, subtitle, dataset, source_id, x, y, color=None, intent="comparison"):
    encodings = {
        "x": {"field": x[0], "type": x[1], "label": x[2]},
        "y": {"field": y[0], "type": y[1], "label": y[2]},
    }
    if color:
        encodings["color"] = {"field": color[0], "type": color[1], "label": color[2]}
    output = {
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
        output["options"] = {"orientation": "vertical", "grouping": "grouped" if color else "stacked"}
    return output


def table(table_id, title, subtitle, dataset, source_id, sort_field, columns, direction="asc"):
    return {
        "id": table_id,
        "title": title,
        "subtitle": subtitle,
        "dataset": dataset,
        "sourceId": source_id,
        "defaultSort": {"field": sort_field, "direction": direction},
        "columns": columns,
        "layout": "full",
    }


def phase_label(index: int, total: int) -> str:
    fraction = index / max(total - 1, 1)
    if fraction < 1 / 3:
        return "early parent"
    if fraction < 2 / 3:
        return "middle parent"
    return "late parent"


def main():
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T466_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T466_VALIDATION.json").read_text(encoding="utf-8"))
    points = pd.read_csv(RESULTS / "T466_ENGINEERED_POINTS.csv")
    eligible = pd.read_csv(RESULTS / "T466_ELIGIBLE_FORECAST_ROWS.csv")
    model = pd.read_csv(RESULTS / "T466_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T466_HOLDOUT_PREDICTIONS.csv")
    mediation = pd.read_csv(RESULTS / "T466_MEDIATION_CHECKS.csv")
    chronology = pd.read_csv(RESULTS / "T466_CHRONOLOGY_SUMMARY.csv")
    nulls = pd.read_csv(RESULTS / "T466_CHRONOLOGY_NULL.csv")
    sensitivity = pd.read_csv(RESULTS / "T466_RAB_WINDOW_SENSITIVITY.csv")
    event_windows = pd.read_csv(RESULTS / "T466_EVENT_WINDOWS.csv")
    events = pd.read_csv(RESULTS / "T466_EVENTS.csv")
    source_quality = pd.read_csv(RESULTS / "T466_ALIGNMENT_QUALITY.csv")

    pooled = model[model["battery_id"].eq("POOLED")].copy()
    pooled["model_type"] = np.where(pooled["model"].str.contains("reference"), "simple reference", "frozen fitted model")
    state_mae = float(pooled.loc[pooled.model.eq("State/clock baseline"), "mae"].iloc[0])
    mean_mae = float(pooled.loc[pooled.model.eq("Development-mean reference"), "mae"].iloc[0])
    combined_mae = float(pooled.loc[pooled.model.eq("Combined"), "mae"].iloc[0])
    combined_gain_state = 1 - combined_mae / state_mae
    combined_gain_mean = 1 - combined_mae / mean_mae
    history_p = float(chronology.loc[chronology.control.eq("history-only circular shift"), "empirical_p_actual_better"].iloc[0])
    whole_p = float(chronology.loc[chronology.control.str.startswith("grandchild+"), "empirical_p_actual_better"].iloc[0])
    connection_gain = float(mediation.loc[mediation.check.eq("Parent loss: baseline + grandchild + connection"), "mae_gain_from_prior_row"].iloc[0])
    history_gain = float(mediation.loc[mediation.check.eq("Parent loss: full vertical cut"), "mae_gain_from_prior_row"].iloc[0])
    grandchild_connection_gain = float(mediation.loc[mediation.check.eq("Connection change: + grandchild"), "mae_gain_from_prior_row"].iloc[0])

    headline = pd.DataFrame([{
        "physical_cells": 4,
        "holdout_cells": 2,
        "holdout_rows": result["holdout_rows"],
        "combined_gain_state": combined_gain_state,
        "combined_gain_mean": combined_gain_mean,
        "history_p": history_p,
        "validation_passed": validation["checks_passed"],
    }])

    address = pd.DataFrame([
        {"ARA role": "Parent identity P", "T466 identity": "One physical Li-ion cell across run-to-failure", "independent measurement": "Discharge capacity (Ah)", "landmark": "First capacity <= 1.4 Ah"},
        {"ARA role": "Repeated child cycle", "T466 identity": "One matched charge-discharge cycle", "independent measurement": "10 Hz voltage, current and temperature waveforms", "landmark": "One causal cycle step"},
        {"ARA role": "Grandchild G", "T466 identity": "Replenishment versus traversal/spend", "independent measurement": "Charge Wh versus discharge Wh; thermal burden separate", "landmark": "Energy pair closes to 2 by construction"},
        {"ARA role": "Connection child C_Q", "T466 identity": "Internal charge-transfer/electrolyte resistance", "independent measurement": "EIS Re and Rct before the discharge", "landmark": "Development-scaled resistance increase"},
        {"ARA role": "Vertical R_AB^(G:P)", "T466 identity": "Historical excess path in grandchild-parent plane", "independent measurement": "Derived causally from G and P history", "landmark": "Local 8-cycle path is primary"},
        {"ARA role": "Future parent change", "T466 identity": "Capacity lost over the next five discharges", "independent measurement": "Future capacity difference used only as target", "landmark": "Positive means parent decline"},
    ])

    crosswalk = pd.DataFrame([
        {"Observed battery quantity": "Charge energy accepted", "Established reading": "Electrical energy supplied during charging", "ARA reading in T466": "Replenishment-side grandchild"},
        {"Observed battery quantity": "Discharge energy and heating", "Established reading": "Useful output plus thermal burden under load", "ARA reading in T466": "Traversal/spend and separate damage-side proxy"},
        {"Observed battery quantity": "Re and Rct", "Established reading": "Electrolyte and charge-transfer resistance estimated by EIS", "ARA reading in T466": "Connection-quality child; higher resistance is poorer coupling"},
        {"Observed battery quantity": "Capacity fade", "Established reading": "Declining charge storage; EOL at 30% rated-capacity fade", "ARA reading in T466": "Parent persistence and engineering handover landmark"},
        {"Observed battery quantity": "Capacity rebound", "Established reading": "Can reflect relaxation, protocol and measurement variation", "ARA reading in T466": "Not accepted as independent repair in the primary cut"},
    ])

    capacity_history = points[["battery_id", "discharge_index", "capacity_ah"]].copy()
    capacity_history["series"] = capacity_history["battery_id"]
    resistance_history = points.dropna(subset=["r_total_ohm"])[["battery_id", "discharge_index", "r_total_ohm", "re_ohm", "rct_ohm", "impedance_age_operations"]].copy()
    resistance_history["series"] = resistance_history["battery_id"]

    energy_plane = points[["battery_id", "discharge_index", "g_rr_ara", "g_dd_ara", "charge_wh", "discharge_wh", "thermal_norm", "capacity_ah"]].copy()
    totals = points.groupby("battery_id")["discharge_index"].max().to_dict()
    energy_plane["phase"] = [phase_label(int(index), int(totals[battery])) for battery, index in zip(energy_plane.battery_id, energy_plane.discharge_index)]

    vertical_plane = points[["battery_id", "discharge_index", "g_dd_ara", "parent_degradation_ara", "rab_cumulative", "rab_local8", "capacity_ah"]].copy()
    vertical_plane["series"] = vertical_plane["battery_id"]
    connection_plane = points.dropna(subset=["connection_damage_ara"])[["battery_id", "discharge_index", "connection_damage_ara", "parent_degradation_ara", "r_total_ohm", "capacity_ah"]].copy()
    connection_plane["series"] = connection_plane["battery_id"]

    overlay_columns = {
        "parent_degradation_ara": "parent degradation P",
        "g_dd_ara": "grandchild spend G",
        "connection_damage_ara": "connection damage C_Q",
        "rab_local8_display": "local history R_AB",
    }
    event_index_map = events.set_index("battery_id")["event_index"].to_dict()
    history_points = points[
        points["discharge_index"].mod(2).eq(0)
        | points.apply(lambda row: int(row["discharge_index"]) == int(event_index_map[row["battery_id"]]), axis=1)
    ].copy()
    history_overlay = history_points[["battery_id", "discharge_index", *overlay_columns]].melt(
        id_vars=["battery_id", "discharge_index"], var_name="coordinate", value_name="value"
    )
    history_overlay["series"] = history_overlay["battery_id"] + " · " + history_overlay["coordinate"].map(overlay_columns)

    event_overlay = event_windows[["battery_id", "event_offset", "event_type", *overlay_columns]].melt(
        id_vars=["battery_id", "event_offset", "event_type"], var_name="coordinate", value_name="value"
    )
    event_overlay["series"] = event_overlay["battery_id"] + " · " + event_overlay["coordinate"].map(overlay_columns)
    event_coordinates = []
    for _, event in events.iterrows():
        row = points[(points.battery_id == event.battery_id) & (points.discharge_index == event.event_index)].iloc[0]
        event_coordinates.append({
            "battery_id": event.battery_id,
            "event_index": int(event.event_index),
            "event_type": event.event_type,
            "capacity_ah": row.capacity_ah,
            "parent_ara": row.parent_degradation_ara,
            "grandchild_g_dd": row.g_dd_ara,
            "connection_damage_ara": row.connection_damage_ara,
            "local_rab_display": row.rab_local8_display,
            "resistance_relative_change": row.resistance_relative_change,
        })
    event_coordinates = pd.DataFrame(event_coordinates)

    model_plot = pooled[["model", "mae", "rmse", "r2", "sign_accuracy", "mae_improvement_vs_baseline", "mae_improvement_vs_development_mean", "model_type"]].copy()
    model_plot["series"] = model_plot["model_type"]

    selected_predictions = predictions[predictions.model.isin(["Combined", "Development-mean reference"])].copy()
    observed = selected_predictions[selected_predictions.model.eq("Combined")][["battery_id", "discharge_index", "actual_parent_loss_next5"]].rename(columns={"actual_parent_loss_next5": "value"})
    observed["series"] = observed["battery_id"] + " · observed"
    predicted_lines = selected_predictions.rename(columns={"predicted_parent_loss_next5": "value"})
    predicted_lines["series"] = predicted_lines["battery_id"] + " · " + predicted_lines["model"]
    prediction_lines = pd.concat([
        observed[["battery_id", "discharge_index", "value", "series"]],
        predicted_lines[["battery_id", "discharge_index", "value", "series"]],
    ], ignore_index=True)

    mediation_plot = mediation.copy()
    mediation_plot["series"] = mediation_plot["target"].map({
        "five-cycle log total-resistance change": "connection-change target",
        "five-cycle parent capacity loss": "parent-loss target",
    })

    null_parts = []
    for null_type, group in nulls.groupby("null_type"):
        counts, edges = np.histogram(group.mae, bins=32)
        null_parts.append(pd.DataFrame({
            "mae": (edges[:-1] + edges[1:]) / 2,
            "replicates": counts,
            "series": null_type,
        }))
    null_curve = pd.concat(null_parts, ignore_index=True)
    actual_mae = float(chronology.actual_mae.iloc[0])
    ymax = int(null_curve.replicates.max())
    marker_rows = []
    for label, value in [
        ("chronological combined model", actual_mae),
        ("reverse-history R_AB", float(chronology.loc[chronology.control.eq("reverse-history R_AB"), "control_median_mae"].iloc[0])),
    ]:
        marker_rows.extend([
            {"mae": value, "replicates": 0, "series": label},
            {"mae": value, "replicates": ymax, "series": label},
        ])
    null_curve = pd.concat([null_curve, pd.DataFrame(marker_rows)], ignore_index=True)

    sensitivity_plot = sensitivity.copy()
    sensitivity_plot["series"] = "R_AB history-only model"

    primary_quality = source_quality[source_quality.battery_id.isin(["B0005", "B0006", "B0007", "B0018"])].copy()
    primary_quality["split"] = np.where(primary_quality.battery_id.isin(["B0005", "B0006"]), "development", "holdout")
    anomaly_rows = points[points.charge_wh < 1][["battery_id", "discharge_index", "charge_wh", "discharge_wh", "energy_efficiency", "capacity_ah"]].copy()

    check_rows = []
    for item in validation["checks"]:
        check_rows.append({
            "check": item["check"],
            "outcome": "PASS" if item["passed"] else "FAIL",
            "severity": item["severity"],
            "evidence": json.dumps(item["evidence"], separators=(",", ":"))[:400],
        })
    validation_table = pd.DataFrame(check_rows)

    sources = [
        {"id": "nasa_repo", "label": "NASA Prognostics Center of Excellence Battery Data Set", "url": "https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/", "query": {"language": "files", "description": "Official NASA repository entry and downloadable Battery Data Set archive.", "executed_at": generated, "tables_used": ["5. Battery Data Set.zip", "B0005.mat", "B0006.mat", "B0007.mat", "B0018.mat"]}},
        {"id": "nasa_open", "label": "NASA Open Data: Li-ion Battery Aging Datasets", "url": "https://data.nasa.gov/dataset/li-ion-battery-aging-datasets", "query": {"language": "dataset", "description": "Official operation definitions, sensor fields and 1.4 Ah end-of-life criterion.", "executed_at": generated, "tables_used": ["Li-ion Battery Aging Datasets"]}},
        {"id": "t466_protocol", "label": "T466 source selection and frozen protocol", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Relational address, development/holdout split, causal features, five-cycle target, model ladder, nulls and claim boundaries frozen before scoring.", "executed_at": generated, "tables_used": ["SOURCE_SELECTION.md", "FROZEN_PROTOCOL.md", "CHART_CONTRACT.md"]}},
        {"id": "t466_results", "label": "T466 reviewed analysis outputs", "path": f"{HERE}/results/T466_ENGINEERED_POINTS.csv", "query": {"language": "python", "description": "Cycle-aligned coordinates, event windows, frozen forecasts, mediation-compatible checks and chronology controls.", "executed_at": generated, "tables_used": ["T466_ENGINEERED_POINTS.csv", "T466_MODEL_METRICS.csv", "T466_MEDIATION_CHECKS.csv", "T466_CHRONOLOGY_SUMMARY.csv"]}},
        {"id": "t466_validation", "label": "T466 independent validation", "path": f"{HERE}/results/T466_VALIDATION.json", "query": {"language": "python", "description": "Standalone data-quality, coordinate, target-alignment, metric, mediation and chronology reconstruction.", "executed_at": generated, "tables_used": ["T466_VALIDATION.json"]}},
    ]

    cards = [
        {"id": "cells", "description": "Physical cells in the primary like-for-like cohort.", "dataset": "headline", "sourceId": "nasa_repo", "metrics": [{"label": "Physical cells", "field": "physical_cells", "format": "number"}]},
        {"id": "holdout", "description": "B0007 and B0018; 262 eligible five-cycle predictions.", "dataset": "headline", "sourceId": "t466_results", "metrics": [{"label": "Untouched holdouts", "field": "holdout_cells", "format": "number"}, {"label": "Rows", "field": "holdout_rows", "format": "number"}]},
        {"id": "state_gain", "description": "Relative to the fitted state/clock regression only.", "dataset": "headline", "sourceId": "t466_results", "metrics": [{"label": "Combined gain vs state", "field": "combined_gain_state", "format": "percent", "signed": True}]},
        {"id": "mean_gain", "description": "Negative means the learned geometry does not beat a constant development-mean forecast.", "dataset": "headline", "sourceId": "t466_results", "metrics": [{"label": "Combined gain vs simple mean", "field": "combined_gain_mean", "format": "percent", "signed": True}]},
        {"id": "chronology", "description": "One-sided rank for chronological local/cumulative R_AB against 1,000 within-cell shifts.", "dataset": "headline", "sourceId": "t466_results", "metrics": [{"label": "History-only shift p", "field": "history_p", "format": "number"}]},
        {"id": "validation", "description": "Two failed checks are substantive, not arithmetic errors.", "dataset": "headline", "sourceId": "t466_validation", "metrics": [{"label": "Independent checks", "field": "validation_passed", "format": "number", "suffix": "/20"}]},
    ]

    charts = [
        chart("capacity_history", "Parent capacity across every recorded discharge", "line", "Four physical cells; the NASA engineering handover is 1.4 Ah. B0007 ends just above it and is treated as censored.", "capacity_history", "nasa_repo", ("discharge_index", "quantitative", "Discharge cycle"), ("capacity_ah", "quantitative", "Measured capacity (Ah)"), ("series", "nominal", "Battery"), "trend"),
        chart("resistance_history", "Independent connection-quality histories", "line", "Re + Rct from the latest causal EIS measurement. B0018 occupies a much narrower resistance range than B0005-B0007.", "resistance_history", "nasa_repo", ("discharge_index", "quantitative", "Discharge cycle"), ("r_total_ohm", "quantitative", "Re + Rct (ohm)"), ("series", "nominal", "Battery"), "trend"),
        chart("energy_plane", "Grandchild replenishment–spend energy plane", "scatter", "The anti-diagonal is forced because the two coordinates sum to 2. Movement along it is data; the line itself is not a discovered result.", "energy_plane", "t466_results", ("g_rr_ara", "quantitative", "Replenishment share G_RR (0–2)"), ("g_dd_ara", "quantitative", "Traversal/spend share G_DD (0–2)"), ("phase", "nominal", "Parent phase"), "relationship"),
        chart("vertical_plane", "Vertical grandchild-to-parent plane", "scatter", "G_DD can revisit similar values while parent degradation continues. The missed route becomes R_AB history.", "vertical_plane", "t466_results", ("g_dd_ara", "quantitative", "Grandchild spend G_DD"), ("parent_degradation_ara", "quantitative", "Parent degradation P_A (0–2)"), ("series", "nominal", "Battery"), "relationship"),
        chart("connection_plane", "Connection child against parent degradation", "scatter", "B0005-B0007 generally move toward higher resistance with parent degradation; B0018 is a much weaker connection-damage trajectory.", "connection_plane", "t466_results", ("connection_damage_ara", "quantitative", "Connection damage C_Q (0–2)"), ("parent_degradation_ara", "quantitative", "Parent degradation P_A (0–2)"), ("series", "nominal", "Battery"), "relationship"),
        chart("history_overlay", "All four ARA-facing coordinates through each lifespan", "line", "Same 0–2 display only: parent degradation, grandchild spend, connection damage and local eight-cycle path excess.", "history_overlay", "t466_results", ("discharge_index", "quantitative", "Discharge cycle"), ("value", "quantitative", "Display coordinate (0–2)"), ("series", "nominal", "Battery · coordinate"), "trend"),
        chart("event_overlay", "Twenty cycles before to ten after the parent landmark", "line", "Zero is the first 1.4 Ah crossing. B0007 uses its final censored observation and must not be read as a true crossing.", "event_overlay", "t466_results", ("event_offset", "quantitative", "Cycles relative to parent landmark"), ("value", "quantitative", "Display coordinate (0–2)"), ("series", "nominal", "Battery · coordinate"), "trend"),
        chart("model_mae", "Frozen holdout forecast comparison", "bar", "Lower MAE is better. All fitted models lose to the development-mean reference even though connection and history improve on the fitted state/clock model.", "model_plot", "t466_results", ("model", "nominal", "Forecast"), ("mae", "quantitative", "Five-cycle capacity-loss MAE (Ah)"), ("series", "nominal", "Reference or fitted"), "comparison"),
        chart("model_gain_mean", "Forecast gain relative to the simple development mean", "bar", "Zero is the reference. Negative values show the calibration failure directly.", "model_plot", "t466_results", ("model", "nominal", "Forecast"), ("mae_improvement_vs_development_mean", "quantitative", "Fractional MAE gain"), ("series", "nominal", "Reference or fitted"), "comparison"),
        chart("prediction_lines", "Observed and predicted five-cycle parent loss", "line", "The combined model follows some local variation but transfers at the wrong amplitude, especially across the two different holdout cells.", "prediction_lines", "t466_results", ("discharge_index", "quantitative", "Discharge cycle"), ("value", "quantitative", "Five-cycle capacity loss (Ah)"), ("series", "nominal", "Battery · observed/predicted"), "trend"),
        chart("mediation", "Mediation-compatible model ladder", "bar", "The grandchild block does not improve later resistance change. Connection and history do improve the parent model, so the full G → C_Q → P chain is incomplete.", "mediation_plot", "t466_results", ("check", "nominal", "Frozen comparison"), ("mae", "quantitative", "Holdout MAE"), ("series", "nominal", "Target"), "comparison"),
        chart("chronology_null", "Chronological geometry versus circular shifts", "line", "True ordering beats both null distributions, but the chronological model itself remains worse than the simple development-mean forecast.", "null_curve", "t466_results", ("mae", "quantitative", "Combined holdout MAE (Ah)"), ("replicates", "quantitative", "Shift replicates per bin"), ("series", "nominal", "Null or observed marker"), "distribution"),
        chart("rab_sensitivity", "Local R_AB window sensitivity", "bar", "The frozen eight-cycle window is best of 4/8/16, but none produces a calibrated forecast against the simple mean.", "sensitivity_plot", "t466_results", ("window", "nominal", "Local history window (cycles)"), ("mae", "quantitative", "History-model holdout MAE (Ah)"), ("series", "nominal", "Model"), "comparison"),
    ]

    tables = [
        table("address", "Exact T466 relational address", "Every rung and measurement channel is named separately; no silent scale pivot is permitted.", "address", "t466_protocol", "ARA role", [{"field": "ARA role", "label": "ARA role"}, {"field": "T466 identity", "label": "T466 identity"}, {"field": "independent measurement", "label": "Measurement"}, {"field": "landmark", "label": "Landmark"}]),
        table("crosswalk", "ARA-to-battery-science crosswalk", "Established physical meanings remain distinct from the experimental ARA reading.", "crosswalk", "nasa_open", "Observed battery quantity", [{"field": "Observed battery quantity", "label": "Observed quantity"}, {"field": "Established reading", "label": "Established battery reading"}, {"field": "ARA reading in T466", "label": "ARA crosswalk"}]),
        table("event_coordinates", "Coordinates at each parent landmark", "Three observed EOL crossings plus one right-censored endpoint. B0018 reaches EOL without the large connection-damage coordinate seen in B0005-B0007.", "event_coordinates", "t466_results", "battery_id", [{"field": "battery_id", "label": "Cell"}, {"field": "event_index", "label": "Cycle", "format": "number"}, {"field": "event_type", "label": "Event type"}, {"field": "capacity_ah", "label": "Capacity Ah", "format": "number"}, {"field": "parent_ara", "label": "Parent ARA", "format": "number"}, {"field": "grandchild_g_dd", "label": "G_DD", "format": "number"}, {"field": "connection_damage_ara", "label": "C_Q damage", "format": "number"}, {"field": "local_rab_display", "label": "Local R_AB", "format": "number"}]),
        table("model_table", "Frozen pooled holdout model ledger", "Two physical holdout cells; row-level errors are repeated observations, not independent replications.", "model_plot", "t466_results", "mae", [{"field": "model", "label": "Model"}, {"field": "model_type", "label": "Type"}, {"field": "mae", "label": "MAE Ah", "format": "number"}, {"field": "rmse", "label": "RMSE Ah", "format": "number"}, {"field": "r2", "label": "R²", "format": "number"}, {"field": "sign_accuracy", "label": "Sign accuracy", "format": "percent"}, {"field": "mae_improvement_vs_development_mean", "label": "Gain vs simple mean", "format": "percent", "semantic": "movement"}], "asc"),
        table("chronology_table", "Chronology control ledger", "Empirical p-values apply only to circular-shift controls; reverse history is a single descriptive anti-causal comparison.", "chronology", "t466_results", "control", [{"field": "control", "label": "Control"}, {"field": "actual_mae", "label": "Actual MAE", "format": "number"}, {"field": "control_median_mae", "label": "Control median MAE", "format": "number"}, {"field": "empirical_p_actual_better", "label": "Empirical p", "format": "number"}, {"field": "actual_better_than_control_median", "label": "Actual better"}]),
        table("quality", "Primary source and alignment audit", "Charge is complete; B0005-B0007 begin without EIS and B0018 has a sparser EIS cadence.", "primary_quality", "nasa_repo", "battery_id", [{"field": "battery_id", "label": "Cell"}, {"field": "split", "label": "Split"}, {"field": "rows", "label": "Discharges", "format": "number"}, {"field": "charge_coverage", "label": "Charge coverage", "format": "percent"}, {"field": "impedance_coverage", "label": "EIS coverage", "format": "percent"}, {"field": "median_impedance_age_ops", "label": "Median EIS age ops", "format": "number"}, {"field": "max_impedance_age_ops", "label": "Max EIS age ops", "format": "number"}]),
        table("anomalies", "Finite charge-energy anomalies retained", "Five low-charge-energy rows were winsorized from development bounds for modeling rather than outcome-deleted.", "anomaly_rows", "t466_results", "battery_id", [{"field": "battery_id", "label": "Cell"}, {"field": "discharge_index", "label": "Cycle", "format": "number"}, {"field": "charge_wh", "label": "Charge Wh", "format": "number"}, {"field": "discharge_wh", "label": "Discharge Wh", "format": "number"}, {"field": "energy_efficiency", "label": "Raw output/input", "format": "number"}, {"field": "capacity_ah", "label": "Capacity Ah", "format": "number"}]),
        table("validation", "Independent validation ledger", "Eighteen of twenty checks pass; the two failures are the central predictive and mediation limitations.", "validation_table", "t466_validation", "outcome", [{"field": "check", "label": "Check"}, {"field": "outcome", "label": "Outcome"}, {"field": "severity", "label": "Severity"}, {"field": "evidence", "label": "Evidence"}]),
    ]

    title = "T466 — Battery Handover: State, Connection and History"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t466_results", "body": "## Technical summary\n\n**T466 finds chronological vertical structure, but not a transferable five-cycle predictor or a completed RRDD mediation chain.** On 262 untouched rows from B0007 and B0018, adding independent EIS connection quality and grandchild-to-parent `R_AB` lowers MAE by **32.6%** relative to the fitted state/clock regression. Connection quality adds **29.0%** after the grandchild block; vertical history adds another **14.3%**. True chronological history beats 1,000 history-only circular shifts (`p=0.010`) and the whole relational block beats 1,000 shifts (`p=0.001`).\n\nThe result still fails the important absolute comparison: the combined MAE is `0.0303 Ah`, versus `0.0193 Ah` for a constant development-mean forecast—**57.3% worse**—and its holdout R² is negative. The grandchild block also fails to predict later impedance change, worsening that MAE by **1.9%**. The defensible finding is therefore: **ordered connection/history geometry is present, but it is not yet calibrated across cells and does not establish `G → C_Q → P`, universal RRDD, causation, or Time.**"},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["cells", "holdout", "state_gain", "mean_gain", "chronology", "validation"]},
        {"id": "address_text", "type": "markdown", "sourceId": "t466_protocol", "body": "## What is being measured—without changing scale mid-test\n\nThe parent is one battery cell. One matched charge-discharge is the repeated child cycle. Charge versus discharge energy is the grandchild replenishment/spend cut. EIS resistance is a separately measured connection child. Capacity is the parent persistence channel. `R_AB^(G:P)` is derived from the route through the independent grandchild-parent plane. The future target is capacity loss over the next five cycles."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "raw_text", "type": "markdown", "sourceId": "nasa_repo", "body": "## The raw parent and connection histories are not interchangeable\n\nAll four cells lose capacity, but their resistance histories differ. B0005-B0007 show a strong broad resistance increase as capacity falls. B0018 reaches the 1.4 Ah engineering landmark while its EIS increase is much smaller and locally oscillatory. That is a real cross-cell asymmetry and an immediate reason not to treat connection damage as one universal clock."},
        {"id": "capacity_block", "type": "chart", "chartId": "capacity_history", "layout": "full"},
        {"id": "resistance_block", "type": "chart", "chartId": "resistance_history", "layout": "full"},
        {"id": "crosswalk_text", "type": "markdown", "sourceId": "nasa_open", "body": "## Crosswalk to established battery science\n\nNASA supplies the physical channel definitions and the 1.4 Ah end-of-life threshold. ARA adds the relational address used here. The report keeps those layers separate, especially where the source cannot support a direct repair measurement."},
        {"id": "crosswalk_block", "type": "table", "tableId": "crosswalk", "layout": "full"},
        {"id": "grandchild_text", "type": "markdown", "sourceId": "t466_results", "body": "## The grandchild energy cut is valid geometry but not independent evidence of closure\n\n`G_RR + G_DD = 2` because the coordinates are normalized shares of the same charge/discharge energy pair. The anti-diagonal therefore confirms arithmetic. The measured information is how each cell moves along that line, how thermal burden changes, and how those positions relate vertically to parent capacity."},
        {"id": "energy_plane_block", "type": "chart", "chartId": "energy_plane", "layout": "full"},
        {"id": "vertical_text", "type": "markdown", "sourceId": "t466_results", "body": "## The independent vertical cut creates a historical path\n\nCells revisit similar `G_DD` values while parent degradation continues toward 2. Direct displacement forgets those excursions; `R_AB` preserves the excess route. Connection quality adds a second independent child view. The plane is therefore more informative than the forced energy diagonal, but its exact shape is cell-dependent."},
        {"id": "vertical_plane_block", "type": "chart", "chartId": "vertical_plane", "layout": "full"},
        {"id": "connection_plane_block", "type": "chart", "chartId": "connection_plane", "layout": "full"},
        {"id": "history_overlay_text", "type": "markdown", "sourceId": "t466_results", "body": "## Four coordinates across the whole lifespan\n\nThe overlay is a display crosswalk, not a claim that the four physical units are identical. It shows the parent steadily moving, the grandchild energy share occupying a narrow band, connection damage varying by cell, and local `R_AB` pulsing whenever the grandchild-parent route bends rather than resolving directly."},
        {"id": "history_overlay_block", "type": "chart", "chartId": "history_overlay", "layout": "full"},
        {"id": "event_text", "type": "markdown", "sourceId": "t466_results", "body": "## The handover window is not one universal connection coordinate\n\nB0005, B0006 and B0018 cross 1.4 Ah at cycles 124, 108 and 96. B0007 ends at 1.432 Ah and is censored. At the landmark, B0005/B0007 have connection-damage ARA 2, B0006 is 1.70, but B0018 is 0. This breaks a universal `C_Q` threshold even though local history remains active."},
        {"id": "event_overlay_block", "type": "chart", "chartId": "event_overlay", "layout": "full"},
        {"id": "event_table_block", "type": "table", "tableId": "event_coordinates", "layout": "full"},
        {"id": "forecast_text", "type": "markdown", "sourceId": "t466_results", "body": "## The frozen forecast improves internally but fails the simple external reference\n\nThe model ladder controls current capacity, cycle count, elapsed time, discharge endpoint, load and EIS age before adding ARA-facing blocks. Connection and history repair the badly transferring state/clock regression. They do not beat a constant forecast equal to the average development-cell five-cycle loss. Negative holdout R² confirms the amplitude is not calibrated across cells."},
        {"id": "model_mae_block", "type": "chart", "chartId": "model_mae", "layout": "full"},
        {"id": "model_gain_block", "type": "chart", "chartId": "model_gain_mean", "layout": "full"},
        {"id": "prediction_lines_block", "type": "chart", "chartId": "prediction_lines", "layout": "full"},
        {"id": "model_table_block", "type": "table", "tableId": "model_table", "layout": "full"},
        {"id": "mediation_text", "type": "markdown", "sourceId": "t466_results", "body": "## The proposed RRDD → connection → parent chain is only half-supported\n\nAdding connection quality after the grandchild block improves parent-loss MAE by 29.0%, and adding vertical history improves it another 14.3%. But the first required link fails: grandchild state makes later resistance-change prediction 1.9% worse. T466 therefore localizes useful parent information in `C_Q` and `R_AB` without showing that this measured grandchild cut drives `C_Q`."},
        {"id": "mediation_block", "type": "chart", "chartId": "mediation", "layout": "full"},
        {"id": "chronology_text", "type": "markdown", "sourceId": "t466_results", "body": "## Ordering matters, but ordering alone does not make the forecast useful\n\nChronological features beat history-only shifts at `p=0.010` and whole-block shifts at `p=0.001`. Replacing forward `R_AB` with reverse-history `R_AB` worsens MAE from `0.0303` to `0.0317 Ah`. These controls support a real ordering imprint. Because the chronological model still loses to the simple mean, the result is **structure without adequate transfer calibration**, not a successful clock."},
        {"id": "chronology_null_block", "type": "chart", "chartId": "chronology_null", "layout": "full"},
        {"id": "chronology_table_block", "type": "table", "tableId": "chronology_table", "layout": "full"},
        {"id": "sensitivity_text", "type": "markdown", "sourceId": "t466_results", "body": "## The local-history result is not a one-window accident\n\nThe frozen eight-cycle `R_AB` window is best, with four and sixteen cycles slightly worse. All three remain uncalibrated in absolute forecast terms. This supports the local path as a stable descriptive scale choice, not as a validated universal period."},
        {"id": "sensitivity_block", "type": "chart", "chartId": "rab_sensitivity", "layout": "full"},
        {"id": "quality_text", "type": "markdown", "sourceId": "nasa_repo", "body": "## Source quality defines the boundary of the result\n\nThe primary four-cell cohort has 636 discharges, complete charge pairing and no zero-capacity rows. EIS coverage is 88.7% for B0005-B0007 and 100% for B0018, but B0018's latest EIS can be 13 operations old. Five finite charge-energy anomalies are retained and winsorized from development bounds rather than silently deleted. The larger NASA archive contains 34 unique cells, but later regimes change temperature, current, cut-off and stop conditions and include unexplained zero capacities, so they are not pooled as identical parents."},
        {"id": "quality_block", "type": "table", "tableId": "quality", "layout": "full"},
        {"id": "anomalies_block", "type": "table", "tableId": "anomalies", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "t466_validation", "body": "## Independent validation: arithmetic passes; two substantive claims fail\n\nThe standalone validator recomputes source coverage, the 0-2 closure identity, `R_AB`, five-cycle target alignment, every forecast metric, mediation gains and chronology ranks. Eighteen of twenty checks pass. The failures are not implementation bugs: the combined model does not beat the development mean, and the grandchild block does not predict later connection change."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Recommended next step\n\nDo not add another fitted model to this same four-cell split. The next useful cut is to separate **connection level** from **connection change orientation** with the raw EIS spectra, then freeze a cell-relative calibration on a larger like-for-like battery cohort. Retain `R_AB_local8`, but require the new model to beat the simple development-mean reference on cell-held-out data before treating it as a predictor.\n\nA genuinely complete RRDD test still needs an independently observed recovery/repair channel. In batteries, a controlled rest-and-recovery experiment with repeated EIS before and after rest would supply that missing grandchild more honestly than deriving repair from capacity rebound."},
        {"id": "questions_text", "type": "markdown", "body": "## Further questions\n\n- Is B0018's weak connection-damage coordinate physical, a consequence of sparse EIS cadence, or a different internal degradation mode?\n- Does the full complex impedance spectrum reveal an orientation change that scalar `Re + Rct` hides?\n- Can a larger constant-temperature, constant-cutoff cohort reproduce the chronological rank while also beating a simple mean forecast?\n- Does an independently measured rest/recovery intervention complete the proposed RRDD → C_Q → P chain?"},
    ]

    datasets = {
        "headline": records(headline),
        "address": records(address),
        "crosswalk": records(crosswalk),
        "capacity_history": records(capacity_history),
        "resistance_history": records(resistance_history),
        "energy_plane": records(energy_plane),
        "vertical_plane": records(vertical_plane),
        "connection_plane": records(connection_plane),
        "history_overlay": records(history_overlay),
        "event_overlay": records(event_overlay),
        "event_coordinates": records(event_coordinates),
        "model_plot": records(model_plot),
        "prediction_lines": records(prediction_lines),
        "mediation_plot": records(mediation_plot),
        "null_curve": records(null_curve),
        "chronology": records(chronology),
        "sensitivity_plot": records(sensitivity_plot),
        "primary_quality": records(primary_quality),
        "anomaly_rows": records(anomaly_rows),
        "validation_table": records(validation_table),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "t466_protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Geometry-first test of a replenishment/spend grandchild, independent EIS connection child, parent capacity, vertical historical R_AB, frozen cell-held-out forecasts, mediation checks and chronology controls.",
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
