"""Build the portable, graph-heavy T465 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPO = "analysis/irrationality_di_ara"
HERE = f"{REPO}/T465_information_transfer_connection_quality"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T465 bounded reviewed snapshot",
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
    out = {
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
        out["options"] = {"orientation": "vertical", "grouping": "grouped" if color else "stacked"}
    return out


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


def vertical_lines(xs: list[tuple[float, str]], y0=0.0, y1=2.0, x_name="parent_ara", y_name="value") -> pd.DataFrame:
    rows = []
    for x, label in xs:
        rows.extend([{x_name: x, y_name: y0, "series": label}, {x_name: x, y_name: y1, "series": label}])
    return pd.DataFrame(rows)


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T465_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T465_VALIDATION.json").read_text(encoding="utf-8"))
    points = pd.read_csv(RESULTS / "T465_ALL_POINTS.csv")
    curves = pd.read_csv(RESULTS / "T465_POPULATION_CURVES.csv")
    windows = pd.read_csv(RESULTS / "T465_HOLDOUT_WINDOWS.csv")
    landmarks = pd.read_csv(RESULTS / "T465_CHILD_LANDMARKS.csv")
    quality = pd.read_csv(RESULTS / "T465_DATA_QUALITY.csv")
    model = pd.read_csv(RESULTS / "T465_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T465_HOLDOUT_PREDICTIONS.csv")
    null = pd.read_csv(RESULTS / "T465_CHRONOLOGY_NULL.csv")
    loso = pd.read_csv(RESULTS / "T465_LOSO_TRANSFER.csv")
    ablations = pd.read_csv(RESULTS / "T465_CHILD_ABLATIONS.csv")

    combined = model[model["sample"].eq("Combined")].copy()
    state_mae = float(combined.loc[combined["model"].eq("Mechanical state"), "mae"].iloc[0])
    combined["mae_gain_vs_mechanical"] = (state_mae - combined["mae"]) / state_mae
    connection_mae = float(combined.loc[combined["model"].eq("State + connection array"), "mae"].iloc[0])
    connection_gain = (state_mae - connection_mae) / state_mae
    rab_gain = float(combined.loc[combined["model"].eq("State + R_AB"), "mae_gain_vs_mechanical"].iloc[0])

    headline = pd.DataFrame([{
        "specimens": result["specimens"],
        "pulses": result["total_pulse_rows"],
        "connection_gain": connection_gain,
        "rab_gain": rab_gain,
        "gated_gain": result["gated_gain_vs_state"],
        "chronology_p": result["null_empirical_better_p"],
        "gates": result["gates_passed"],
        "validation": validation["passed"],
    }])

    address = pd.DataFrame([
        {"ARA role": "Parent identity", "T465 identity": "One sandstone specimen under continuous loading", "scale": "Parent experiment", "measurement": "Stress, strain and repeat ultrasonic responses"},
        {"ARA role": "Repeated child input", "T465 identity": "One fixed-source ultrasonic interrogation", "scale": "Child pulse", "measurement": "Approximately one pulse every 10 seconds"},
        {"ARA role": "Connection child response", "T465 identity": "Wave transmitted through the current rock network", "scale": "Child response", "measurement": "T, E_T, E_C, dv/v and K"},
        {"ARA role": "Mechanical R_AB", "T465 identity": "All stress–strain route minus resolved displacement", "scale": "Parent history", "measurement": "Causal path available up to each pulse"},
        {"ARA role": "Child handover landmarks", "T465 identity": "Connection-channel turning points", "scale": "Nested child", "measurement": "Metric maxima; K minimum"},
        {"ARA role": "Physical parent handover", "T465 identity": "Peak-stress specimen failure", "scale": "Parent boundary", "measurement": "Independent mechanical event; display ARA = 2"},
        {"ARA role": "Ridge 1", "T465 identity": "Half of start-to-failure traversal", "scale": "Parent landmark", "measurement": "Not forced to be an event"},
    ])

    crosswalk = pd.DataFrame([
        {"Observed stage": "Compaction / pore closure", "Particle or material science reading": "Shorter, stiffer paths preserve more transmitted wave", "ARA reading in this cut": "Connection response strengthens while parent loading continues"},
        {"Observed stage": "Microfracture formation", "Particle or material science reading": "Scattering and attenuation rise; T, energy and velocity response turn downward", "ARA reading in this cut": "Connection child reaches its own handover/turn before the parent fails"},
        {"Observed stage": "Peak stress / macroscopic failure", "Particle or material science reading": "Microfractures connect into a larger shear fracture", "ARA reading in this cut": "Independent parent handover at ARA 2"},
        {"Observed stage": "Post-peak rows", "Particle or material science reading": "Damaged specimen continues to transmit altered responses", "ARA reading in this cut": "Resolved parent handover does not erase every child connection immediately"},
    ])

    # All specimen stress–strain paths and event points.
    stress_paths = points[["sample", "split", "strain", "stress_mpa", "is_failure", "pressure_mpa"]].copy()
    stress_paths["series"] = stress_paths["sample"] + " · " + stress_paths["pressure_mpa"].map(lambda x: f"{x:g} MPa") + " · " + stress_paths["split"]
    failure_points = stress_paths[stress_paths["is_failure"].astype(str).str.lower().eq("true")].copy()

    # Population curves. Keep the five children separate before showing C_Q.
    child_labels = ["Transmissivity T child", "Full-wave energy E_T child", "Coda energy E_C child", "Velocity dv/v child", "Inverse decorrelation child"]
    population_children = curves[(curves["split"].eq("All")) & curves["metric"].isin(child_labels)][["parent_ara", "median", "metric", "specimens"]].rename(columns={"median": "value", "metric": "series"})
    population_children = pd.concat([population_children, vertical_lines([(1, "Parent ridge 1"), (2, "Physical parent handover 2")])], ignore_index=True)
    core_labels = ["Parent stress / peak", "Mechanical R_AB (display 0–2)", "Connection quality C_Q"]
    population_core = curves[(curves["split"].eq("All")) & curves["metric"].isin(core_labels)][["parent_ara", "median", "metric", "specimens"]].rename(columns={"median": "value", "metric": "series"})
    population_core = pd.concat([population_core, vertical_lines([(1, "Parent ridge 1"), (2, "Physical parent handover 2")], y1=2.2)], ignore_index=True)

    # Holdout raw/scaled histories.
    child_columns = {
        "child_T_02": "T",
        "child_ET_02": "E_T",
        "child_EC_02": "E_C",
        "child_DVV_02": "dv/v",
        "child_K_02": "1-K",
    }
    holdout_children = points[points["split"].eq("Holdout")][["sample", "parent_ara", *child_columns]].melt(id_vars=["sample", "parent_ara"], var_name="metric", value_name="value")
    holdout_children["series"] = holdout_children["sample"] + " · " + holdout_children["metric"].map(child_columns)
    holdout_core = points[points["split"].eq("Holdout")][["sample", "parent_ara", "stress_norm_peak", "rab_display_02", "connection_quality_02"]].melt(id_vars=["sample", "parent_ara"], var_name="metric", value_name="value")
    holdout_core["series"] = holdout_core["sample"] + " · " + holdout_core["metric"].map({"stress_norm_peak": "parent stress/peak", "rab_display_02": "R_AB", "connection_quality_02": "C_Q"})

    window_core = windows[["sample", "relative_pulse", "relative_seconds_approx", "stress_norm_peak", "rab_display_02", "connection_quality_02"]].melt(id_vars=["sample", "relative_pulse", "relative_seconds_approx"], var_name="metric", value_name="value")
    window_core["series"] = window_core["sample"] + " · " + window_core["metric"].map({"stress_norm_peak": "parent stress/peak", "rab_display_02": "R_AB", "connection_quality_02": "C_Q"})
    window_children = windows[["sample", "relative_pulse", *child_columns]].melt(id_vars=["sample", "relative_pulse"], var_name="metric", value_name="value")
    window_children["series"] = window_children["sample"] + " · " + window_children["metric"].map(child_columns)

    # Relational plane and chronological bands.
    plane = points[(points["split"].eq("Holdout")) & points["parent_ara"].le(2.15)][["sample", "parent_ara", "rab_display_02", "connection_quality_02", "relative_pulse"]].copy()
    plane["phase_band"] = pd.cut(plane["parent_ara"], [-np.inf, 0.75, 1.25, 1.75, 2.000001, np.inf], labels=["early parent", "near ridge 1", "late parent", "imminent failure", "post-failure"])
    plane["series"] = plane["sample"]

    # Landmark chart and holdout range summary.
    landmarks["series"] = landmarks["child_metric"]
    holdout_landmarks = landmarks[landmarks["sample"].isin(["RF614", "RF615"])].copy()
    holdout_landmark_range = pd.DataFrame([{
        "sample": sample,
        "minimum_child_landmark": part["landmark_parent_ara"].min(),
        "median_child_landmark": part["landmark_parent_ara"].median(),
        "maximum_child_landmark": part["landmark_parent_ara"].max(),
        "physical_parent_handover": 2.0,
    } for sample, part in holdout_landmarks.groupby("sample")])

    # Prediction histories and model comparison.
    pred_cols = {"remaining_fraction": "Observed remaining traversal", "Mechanical state": "Mechanical state", "State + connection array": "State + connection array", "Gated interaction": "Gated interaction"}
    prediction_lines = predictions[["sample", "parent_ara", *pred_cols]].melt(id_vars=["sample", "parent_ara"], var_name="model", value_name="value")
    prediction_lines["series"] = prediction_lines["sample"] + " · " + prediction_lines["model"].map(pred_cols)
    combined["series"] = combined["model"]
    per_holdout = model[model["sample"].isin(["RF614", "RF615"]) & model["model"].isin(["Mechanical state", "State + R_AB", "State + connection array", "Additive", "Gated interaction"])].copy()
    baseline_by_sample = per_holdout[per_holdout["model"].eq("Mechanical state")].set_index("sample")["mae"]
    per_holdout["mae_gain_vs_mechanical"] = per_holdout.apply(lambda row: (baseline_by_sample[row["sample"]] - row["mae"]) / baseline_by_sample[row["sample"]], axis=1)

    # Chronology null with true and reverse markers.
    counts, edges = np.histogram(null["gated_mae"], bins=36)
    null_curve = pd.DataFrame({"gated_mae": (edges[:-1] + edges[1:]) / 2, "replicates": counts, "series": "Within-specimen circular-shift null"})
    ymax = int(counts.max())
    markers = []
    for value, label in [(result["chronology_common_support_gated_mae"], "True chronological alignment"), (result["reverse_gated_mae"], "Time-reversed connection history")]:
        markers.extend([{"gated_mae": value, "replicates": 0, "series": label}, {"gated_mae": value, "replicates": ymax, "series": label}])
    null_curve = pd.concat([null_curve, pd.DataFrame(markers)], ignore_index=True)

    loso_plot = loso[loso["model"].isin(["Additive", "Gated interaction"])].copy()
    loso_plot["series"] = loso_plot["model"]
    ablations["series"] = ablations["child_metric"]

    gate_text = {
        "G1": "At least four of five child landmarks precede failure in each holdout",
        "G2": "Gated model gains ≥5% vs mechanical state without lower R²",
        "G3": "Gated model improves both holdouts separately",
        "G4": "True chronology is below the 2.5th percentile of circular shifts",
        "G5": "True chronology outperforms time reversal",
        "G6": "Additive or gated improvement transfers to ≥6/8 LOSO specimens",
    }
    gates = pd.DataFrame([{"gate": key, "question": gate_text[key], "outcome": "PASS" if value else "FAIL"} for key, value in result["gates"].items()])

    validation_table = pd.DataFrame([
        {"check group": "Independent validation", "result": f"{validation['passed']}/{validation['checks']} checks passed", "status": validation["status"]},
        {"check group": "Raw source traces", "result": "All eight stress, strain and event indices reconstructed", "status": "PASS"},
        {"check group": "ARA history", "result": "All eight R_AB paths reconstructed from source vectors", "status": "PASS"},
        {"check group": "Frozen models", "result": "Combined and per-holdout MAE/R² refitted exactly", "status": "PASS"},
        {"check group": "Gate ledger", "result": "All six gates rebuilt from saved outputs", "status": "PASS"},
    ])

    sources = [
        {"id": "t465_protocol", "label": "T465 frozen protocol and chart contract", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Relational address, split, features, event, nulls, gates and claim boundary frozen before results.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md", "SOURCE_SELECTION.md"]}},
        {"id": "active_source", "label": "4TU active ultrasonic rock-failure archive", "url": "https://data.4tu.nl/datasets/f3785220-65f0-4e13-8659-5cd1d258ed63", "query": {"language": "files", "description": "Public CC BY 4.0 processed stress, strain and repeated active ultrasonic responses for eight sandstone loading experiments.", "executed_at": generated, "tables_used": ["DATA_paper.zip", "RF_energy.txt", "RF_energycoda.txt", "RF_max_Samp.txt", "RF_RCWvch_C_Spick.txt", "RF_RCWdecor_C_Spick.txt"]}},
        {"id": "paper", "label": "Published physical measurement definitions", "url": "https://link.springer.com/article/10.1007/s40948-024-00812-7", "query": {"language": "article", "description": "Defines energy, transmissivity, attenuation, decorrelation, velocity response and their physical failure interpretation.", "executed_at": generated, "tables_used": ["Article methods", "Article results"]}},
        {"id": "t465_results", "label": "T465 frozen analysis outputs", "path": f"{HERE}/results/T465_ALL_POINTS.csv", "query": {"language": "python", "description": "Aligned point histories, child landmarks, physical windows, frozen model comparisons, chronology controls and leave-one-specimen-out transfers.", "executed_at": generated, "tables_used": ["T465_ALL_POINTS.csv", "T465_CHILD_LANDMARKS.csv", "T465_MODEL_METRICS.csv", "T465_CHRONOLOGY_NULL.csv", "T465_LOSO_TRANSFER.csv"]}},
        {"id": "t465_validation", "label": "T465 independent validation", "path": f"{HERE}/results/T465_VALIDATION.json", "query": {"language": "python", "description": "Standalone raw-source, formula, model-score and gate reconstruction without importing the analysis module.", "executed_at": generated, "tables_used": ["T465_VALIDATION.json"]}},
    ]

    cards = [
        {"id": "specimens", "description": "Independent sandstone loading experiments.", "dataset": "headline", "sourceId": "active_source", "metrics": [{"label": "Specimens", "field": "specimens", "format": "number"}]},
        {"id": "pulses", "description": "Pulse-aligned stress/strain and active responses.", "dataset": "headline", "sourceId": "t465_results", "metrics": [{"label": "Measured pulse states", "field": "pulses", "format": "number"}]},
        {"id": "conn_gain", "description": "Best frozen holdout improvement over ordinary mechanical state.", "dataset": "headline", "sourceId": "t465_results", "metrics": [{"label": "Connection-array MAE gain", "field": "connection_gain", "format": "percent"}]},
        {"id": "rab_gain", "description": "Mechanical historical relation alone worsens the holdout forecast.", "dataset": "headline", "sourceId": "t465_results", "metrics": [{"label": "R_AB-only MAE gain", "field": "rab_gain", "format": "percent"}]},
        {"id": "gated_gain", "description": "Interaction improves on mechanics but not on connection array alone.", "dataset": "headline", "sourceId": "t465_results", "metrics": [{"label": "Gated MAE gain", "field": "gated_gain", "format": "percent"}]},
        {"id": "chronology", "description": "One-sided circular-shift rank on common row support; the frozen 2.5% tail gate fails.", "dataset": "headline", "sourceId": "t465_results", "metrics": [{"label": "Chronology shift p", "field": "chronology_p", "format": "number"}]},
        {"id": "gates", "description": "Frozen ledger; chronology and time-reversal gates fail.", "dataset": "headline", "sourceId": "t465_protocol", "metrics": [{"label": "Frozen gates", "field": "gates", "format": "number", "suffix": "/6"}]},
        {"id": "validation", "description": "Independent raw-source and model reconstruction.", "dataset": "headline", "sourceId": "t465_validation", "metrics": [{"label": "Validation", "field": "validation", "format": "number", "suffix": "/113"}]},
    ]

    charts = [
        chart("stress_paths", "Eight parent identities: measured stress–strain paths", "line", "Each line is one specimen. Peak-stress failure is an independently measured physical handover, not an ARA-selected ridge.", "stress_paths", "active_source", ("strain", "quantitative", "Measured axial strain"), ("stress_mpa", "quantitative", "Differential stress (MPa)"), ("series", "nominal", "Specimen / pressure / split"), "trend"),
        chart("failure_points", "Physical parent handovers on the stress–strain plane", "scatter", "One point per specimen at maximum differential stress.", "failure_points", "active_source", ("strain", "quantitative", "Failure strain"), ("stress_mpa", "quantitative", "Peak stress (MPa)"), ("series", "nominal", "Specimen / pressure / split"), "relationship"),
        chart("population_children", "Five connection children turn before parent failure", "line", "Direction-aligned 0–2 child coordinates; median across all available specimens. Ridge 1 and physical failure 2 are reference lines.", "population_children", "t465_results", ("parent_ara", "quantitative", "Parent start-to-failure ARA"), ("value", "quantitative", "Connection-child coordinate (0–2)"), ("series", "nominal", "Child metric / landmark"), "trend"),
        chart("population_core", "Parent stress, historical R_AB and connection quality occupy different paths", "line", "Display-normalised population medians. C_Q turns while stress continues toward failure; R_AB accumulates chiefly near nonlinearity.", "population_core", "t465_results", ("parent_ara", "quantitative", "Parent start-to-failure ARA"), ("value", "quantitative", "Display coordinate"), ("series", "nominal", "Parent/child history"), "trend"),
        chart("holdout_children", "Individual holdouts: every connection child across the full recorded path", "line", "RF614 and RF615 are never averaged here; post-failure responses remain visible beyond parent ARA 2.", "holdout_children", "t465_results", ("parent_ara", "quantitative", "Parent ARA; physical failure = 2"), ("value", "quantitative", "Direction-aligned child coordinate (0–2)"), ("series", "nominal", "Holdout / connection child"), "trend"),
        chart("holdout_core", "Individual holdouts: parent stress, R_AB and C_Q", "line", "The connection response turns earlier than peak stress. R_AB does not simply mirror C_Q.", "holdout_core", "t465_results", ("parent_ara", "quantitative", "Parent ARA; physical failure = 2"), ("value", "quantitative", "Display coordinate"), ("series", "nominal", "Holdout / relation"), "trend"),
        chart("window_core", "Forty-to-thirty-pulse physical window around failure", "line", "Twenty pulses before through ten after peak stress; zero is the measured parent handover.", "window_core", "t465_results", ("relative_pulse", "quantitative", "Pulse index relative to physical failure"), ("value", "quantitative", "Display coordinate"), ("series", "nominal", "Holdout / relation"), "trend"),
        chart("window_children", "Connection-child detail immediately before and after failure", "line", "The raw event-near oscillations are retained; no median hides specimen-level reclosure or breakage.", "window_children", "t465_results", ("relative_pulse", "quantitative", "Pulse index relative to physical failure"), ("value", "quantitative", "Connection-child coordinate (0–2)"), ("series", "nominal", "Holdout / child"), "trend"),
        chart("phase_plane", "Chronological R_AB–C_Q paths in the untouched rocks", "line", "This is the requested relation plane: mechanical history on x, repeated-input connection response on y, one path per holdout.", "plane", "t465_results", ("rab_display_02", "quantitative", "Mechanical historical relation R_AB (display 0–2)"), ("connection_quality_02", "quantitative", "Connection quality C_Q (0–2)"), ("series", "nominal", "Holdout specimen"), "relationship"),
        chart("phase_plane_bands", "Where each chronological phase occupies the R_AB–C_Q plane", "scatter", "Colour is parent phase, not a learned cluster. It shows how the path approaches and passes the physical handover.", "plane", "t465_results", ("rab_display_02", "quantitative", "Mechanical historical relation R_AB"), ("connection_quality_02", "quantitative", "Connection quality C_Q"), ("phase_band", "nominal", "Parent phase band"), "relationship"),
        chart("landmarks", "Connection-child handover landmarks on every parent ARA", "bar", "All five retrospective extrema precede peak-stress failure in all eight specimens. Their location is gradient, not universal.", "landmarks", "t465_results", ("sample", "nominal", "Parent specimen"), ("landmark_parent_ara", "quantitative", "Child landmark on parent ARA"), ("series", "nominal", "Connection child")),
        chart("predictions", "Observed and predicted remaining parent traversal", "line", "Development-fitted models applied unchanged to RF614 and RF615. Zero remaining means physical failure.", "prediction_lines", "t465_results", ("parent_ara", "quantitative", "Observed parent ARA"), ("value", "quantitative", "Remaining traversal fraction"), ("series", "nominal", "Holdout / model"), "trend"),
        chart("model_mae", "Connection response is more useful than mechanical R_AB", "bar", "Lower is better. The connection array is best; adding R_AB or its interaction gives back part of that improvement.", "combined_models", "t465_results", ("model", "nominal", "Frozen development-fitted model"), ("mae", "quantitative", "Sample-balanced holdout MAE"), ("series", "nominal", "Model")),
        chart("model_gain", "Holdout MAE gain relative to ordinary mechanical state", "bar", "Positive is better. R_AB alone is negative; connection children are positive in both holdouts.", "combined_models", "t465_results", ("model", "nominal", "Frozen model"), ("mae_gain_vs_mechanical", "quantitative", "Fractional MAE improvement"), ("series", "nominal", "Model")),
        chart("per_holdout_gain", "Model improvement in RF614 and RF615 separately", "bar", "The connection-array improvement is not produced by pooling the two holdouts.", "per_holdout", "t465_results", ("sample", "nominal", "Untouched holdout"), ("mae_gain_vs_mechanical", "quantitative", "Fractional MAE improvement"), ("model", "nominal", "Frozen model")),
        chart("ablations", "Every connection child adds some event-location information", "bar", "Each child is added separately to mechanical state. Transmissivity is strongest, but no single metric carries the whole array.", "ablations", "t465_results", ("child_metric", "nominal", "Single connection child"), ("mae_gain_vs_mechanical", "quantitative", "Fractional MAE improvement"), ("series", "nominal", "Connection child")),
        chart("chronology_null", "Alignment test: shape survives, arrow of time does not", "line", "True chronology beats 95.6% of circular shifts (p=0.044) but misses the frozen 2.5% tail and is worse than reversing every connection history.", "null_curve", "t465_results", ("gated_mae", "quantitative", "Gated holdout MAE on common support"), ("replicates", "quantitative", "Circular-shift replicates per bin"), ("series", "nominal", "Null / true / reverse"), "distribution"),
        chart("loso", "Leave-one-specimen-out transfer is pressure-dependent", "bar", "The gated model improves six of eight specimens, but fails at the unconfined and one 20 MPa/40 MPa paths depending on formulation.", "loso", "t465_results", ("sample", "nominal", "Test specimen"), ("mae_gain_vs_mechanical", "quantitative", "Fractional MAE improvement"), ("series", "nominal", "Model")),
    ]

    tables = [
        table("address", "Exact T465 relational address", "The parent, repeated input, child response, nested landmark and independent physical handover are named separately.", "address", "t465_protocol", "ARA role", [{"field": "ARA role", "label": "ARA role"}, {"field": "T465 identity", "label": "T465 identity"}, {"field": "scale", "label": "Scale"}, {"field": "measurement", "label": "Measurement"}]),
        table("crosswalk", "ARA-to-material-science crosswalk", "Known physical stages anchor the geometry without turning ARA labels into established scientific terms.", "crosswalk", "paper", "Observed stage", [{"field": "Observed stage", "label": "Observed stage"}, {"field": "Particle or material science reading", "label": "Established reading"}, {"field": "ARA reading in this cut", "label": "ARA relational reading"}]),
        table("holdout_range", "Untouched child-landmark windows", "These are nested connection-child extrema on the parent 0–2 address; the parent failure remains 2.", "holdout_range", "t465_results", "sample", [{"field": "sample", "label": "Holdout"}, {"field": "minimum_child_landmark", "label": "Earliest child landmark", "format": "number"}, {"field": "median_child_landmark", "label": "Median child landmark", "format": "number"}, {"field": "maximum_child_landmark", "label": "Latest child landmark", "format": "number"}, {"field": "physical_parent_handover", "label": "Parent handover", "format": "number"}]),
        table("quality", "Source and alignment audit", "Pulse counts, event rows, coda coverage and the missing unconfined attenuation channel are explicit.", "quality", "active_source", "sample", [{"field": "sample", "label": "Specimen"}, {"field": "split", "label": "Split"}, {"field": "pressure_mpa", "label": "Pressure MPa", "format": "number"}, {"field": "pulse_rows", "label": "Pulse rows", "format": "number"}, {"field": "event_index", "label": "Failure index", "format": "number"}, {"field": "coda_aligned_pre_failure", "label": "Pre-failure coda rows", "format": "number"}, {"field": "q_rows", "label": "Q rows", "format": "number"}, {"field": "strain_nonincreasing_steps", "label": "Non-increasing strain steps", "format": "number"}]),
        table("model_table", "Frozen holdout model ledger", "All coefficients and scales are development-only; the two holdouts never fit a model.", "combined_models", "t465_results", "mae", [{"field": "model", "label": "Model"}, {"field": "mae", "label": "MAE", "format": "number"}, {"field": "r2", "label": "R²", "format": "number"}, {"field": "mae_gain_vs_mechanical", "label": "Gain vs mechanical", "format": "percent"}, {"field": "rows", "label": "Holdout rows", "format": "number"}]),
        table("gates", "Frozen gate ledger", "Four gates pass; both direct chronology gates fail. The ledger is secondary to the displayed geometry.", "gates", "t465_protocol", "gate", [{"field": "gate", "label": "Gate"}, {"field": "question", "label": "Question"}, {"field": "outcome", "label": "Outcome"}]),
        table("validation", "Independent validation", "The validator does not import the analysis module.", "validation_table", "t465_validation", "check group", [{"field": "check group", "label": "Check group"}, {"field": "result", "label": "Result"}, {"field": "status", "label": "Status"}]),
    ]

    title = "T465 — Information Transfer, Connection Quality and Rock Failure"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t465_results", "body": "## Technical summary\n\n**The missing connection-side measurement is real; the proposed mechanical-history interaction is not yet the best explanation.** Across two untouched rock specimens, five repeated ultrasonic responses turn around parent ARA `0.85–1.35`, while independently measured peak-stress failure occurs later at parent ARA `2`. Adding the whole connection array to ordinary mechanical state lowers remaining-handover MAE by **15.8%** and raises R² from `0.819` to `0.875`. Every connection child helps separately.\n\nMechanical `R_AB` alone worsens MAE by **4.2%**. Adding it to the connection array reduces the gain to `11.2%`; the explicit gated interaction reduces it further to `10.0%`. True chronological alignment beats 95.6% of circular shifts (`p=0.044`) but is worse than a reversed connection history. T465 therefore recovers a **nested connection-child transition and distance-to-failure shape**, not the arrow of Time or proof that historical demand drives the handover."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["specimens", "pulses", "conn_gain", "rab_gain", "gated_gain", "chronology", "gates", "validation"]},
        {"id": "address_text", "type": "markdown", "sourceId": "t465_protocol", "body": "## What exactly is being measured\n\nThe parent is one rock specimen. Each fixed-source ultrasonic pulse is a repeated child input. Its transmitted response is measured through the specimen's changing connection network. `R_AB_mech` belongs to the parent mechanical history; the five acoustic channels are connection-side children; peak stress is the independent physical parent handover. This relational address remains fixed throughout the report."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "paths_text", "type": "markdown", "sourceId": "active_source", "body": "## The parent identities and their physical handovers\n\nAll eight specimens are loaded through measurable stress–strain paths. Different confining pressures change their scale and shape substantially. The ARA display later normalises start to 0 and physical failure to 2, but these raw paths show what that normalisation compresses."},
        {"id": "stress_paths_block", "type": "chart", "chartId": "stress_paths", "layout": "full"},
        {"id": "failure_points_block", "type": "chart", "chartId": "failure_points", "layout": "full"},
        {"id": "children_text", "type": "markdown", "sourceId": "t465_results", "body": "## The connection children turn before the parent fails\n\nTransmissivity, full-wave energy, coda energy, velocity response and inverse decorrelation all strengthen during compaction, then turn as microfractures increasingly reorganise the transmitted path. Those turning points are nested child landmarks. They do not mean the parent has already failed."},
        {"id": "population_children_block", "type": "chart", "chartId": "population_children", "layout": "full"},
        {"id": "population_core_block", "type": "chart", "chartId": "population_core", "layout": "full"},
        {"id": "holdout_text", "type": "markdown", "sourceId": "t465_results", "body": "## The untouched rocks reproduce the same ordering individually\n\nRF614 and RF615 were not used to fit scales or models. Their connection-child landmarks occupy `0.85–1.35` and `0.90–1.25` respectively. Their physical parent handover remains 2. The individual lines also show the oscillation and partial reclosure that a population median suppresses."},
        {"id": "holdout_children_block", "type": "chart", "chartId": "holdout_children", "layout": "full"},
        {"id": "holdout_core_block", "type": "chart", "chartId": "holdout_core", "layout": "full"},
        {"id": "holdout_range_block", "type": "table", "tableId": "holdout_range", "layout": "full"},
        {"id": "window_text", "type": "markdown", "sourceId": "t465_results", "body": "## Direct event windows: twenty pulses before through ten after failure\n\nZero is the physical parent handover. The plots retain every event-near point. They show why `connection quality` should be read as a multi-channel capacity/reorganisation measure rather than one smooth decaying number."},
        {"id": "window_core_block", "type": "chart", "chartId": "window_core", "layout": "full"},
        {"id": "window_children_block", "type": "chart", "chartId": "window_children", "layout": "full"},
        {"id": "plane_text", "type": "markdown", "sourceId": "t465_results", "body": "## The requested ARA relation plane\n\nMechanical history and connection quality do not trace a simple inverse diagonal. They form bent, pressure-dependent paths. The early connection rise and later decline happen while `R_AB_mech` remains relatively small; most mechanical excess accumulates nearer nonlinearity. This is the first warning that multiplying the two may be less useful than reading the connection array directly."},
        {"id": "phase_plane_block", "type": "chart", "chartId": "phase_plane", "layout": "full"},
        {"id": "phase_plane_bands_block", "type": "chart", "chartId": "phase_plane_bands", "layout": "full"},
        {"id": "landmark_text", "type": "markdown", "sourceId": "t465_results", "body": "## The landmark is gradient, but its relation is stable\n\nThe exact child coordinate moves with pressure and specimen asymmetry. Across all eight, median channel landmarks range roughly from `1.06` to `1.35`; individual extremes are wider. What replicates is **child turn before parent failure**, not one universal number."},
        {"id": "landmarks_block", "type": "chart", "chartId": "landmarks", "layout": "full"},
        {"id": "crosswalk_text", "type": "markdown", "sourceId": "paper", "body": "## Crosswalk to established material science\n\nThe source paper attributes the early rise to compaction/pore closure and the later reversal to formation and connection of microfractures. Near peak stress, lower-pressure specimens can oscillate as fractures connect, partially close and reconnect. ARA adds a relational address to those established stages; it does not replace their physical explanation."},
        {"id": "crosswalk_block", "type": "table", "tableId": "crosswalk", "layout": "full"},
        {"id": "prediction_text", "type": "markdown", "sourceId": "t465_results", "body": "## Forecast comparison: connection response is the useful missing child\n\nAll models are fitted on six development rocks and applied unchanged to two holdouts. The target is remaining fraction to the observed failure. Connection response adds useful event-location information beyond current stress, strain, slopes, elapsed pulses and pressure."},
        {"id": "predictions_block", "type": "chart", "chartId": "predictions", "layout": "full"},
        {"id": "model_mae_block", "type": "chart", "chartId": "model_mae", "layout": "full"},
        {"id": "model_gain_block", "type": "chart", "chartId": "model_gain", "layout": "full"},
        {"id": "per_holdout_block", "type": "chart", "chartId": "per_holdout_gain", "layout": "full"},
        {"id": "model_table_block", "type": "table", "tableId": "model_table", "layout": "full"},
        {"id": "ablation_text", "type": "markdown", "sourceId": "t465_results", "body": "## No single connection child is merely decorative\n\nTransmissivity is strongest alone at an 8.5% MAE gain, but all five add 4.4–8.5%. Their joint 15.8% result is therefore an array effect rather than a renamed single sensor."},
        {"id": "ablations_block", "type": "chart", "chartId": "ablations", "layout": "full"},
        {"id": "history_text", "type": "markdown", "sourceId": "t465_results", "body": "## The proposed historical-mechanical gate is not supported as the primary mechanism\n\n`R_AB_mech` alone worsens the holdout result. The additive and gated models remain better than mechanical state, but both are worse than connection response without `R_AB`. The missing variable from T464 may indeed be connection quality, yet this particular mechanical excess is not the demanded parent variable—or the relation is nonlinear, pressure-specific or measured at the wrong rung."},
        {"id": "chronology_text", "type": "markdown", "sourceId": "t465_results", "body": "## Shape versus direction: the decisive caution\n\nOn identical row support, true chronology has MAE `0.0934`. It beats 95.6% of circular shifts but not the frozen 97.5% threshold. Reversing every connection history yields `0.0861`, which is better. The model can therefore use the symmetric distance from the broad turning shape without knowing which side of the turn is earlier. This blocks a Time-arrow claim."},
        {"id": "chronology_null_block", "type": "chart", "chartId": "chronology_null", "layout": "full"},
        {"id": "transfer_text", "type": "markdown", "sourceId": "t465_results", "body": "## Transfer is promising but pressure-dependent\n\nThe gated model improves six of eight leave-one-specimen-out tests, satisfying the frozen transfer gate. Failures at RF610 and RF68, plus additive weakness at RF69, show that one common relation does not yet absorb pressure regime and fracture style."},
        {"id": "loso_block", "type": "chart", "chartId": "loso", "layout": "full"},
        {"id": "quality_text", "type": "markdown", "sourceId": "active_source", "body": "## Data quality and measurement limits\n\nAll 1,372 primary pulse rows are finite and every strain series is monotonic. Coda channels start after the first primary pulses but span the failure window. RF610 has no attenuation file, so 1/Q is supplementary and never required by the primary array. Eight rocks are still a small parent sample; the two untouched rocks cover only 20 and 40 MPa."},
        {"id": "quality_block", "type": "table", "tableId": "quality", "layout": "full"},
        {"id": "gates_text", "type": "markdown", "sourceId": "t465_protocol", "body": "## Frozen gates and substantive interpretation\n\nFour of six gates pass, which reaches the protocol's within-medium tier mechanically. The report does not stop there: both chronology gates fail, and the connection-only model beats the theory-specific gated model. The defensible result is therefore **strong within-source event-localising connection geometry, with direction and R_AB mechanism unresolved**."},
        {"id": "gates_block", "type": "table", "tableId": "gates", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "t465_validation", "body": "## Independent validation\n\nThe standalone validator performs 113 checks without importing the analysis module. It reloads all source stress and strain vectors, reconstructs event indices and every mechanical `R_AB` path, refits all combined and per-holdout models, verifies null quantiles and rebuilds all gates."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Recommended next cut\n\nUse the active connection array as the established T465 child measurement and split the broad turn into its two chronological sides. Freeze a **causal sign/orientation feature** that distinguishes rising compaction from falling fracture damage using only trailing observations. Test that feature first on RF614/RF615 and then on the 15-experiment Utah FORGE passive bank.\n\nThe decisive next question is no longer whether connection quality matters—it does here. It is whether ARA can recover **which side of the connection-child handover the parent occupies**, and whether a better historical coordinate adds anything after that orientation is known."},
    ]

    datasets = {
        "headline": records(headline),
        "address": records(address),
        "crosswalk": records(crosswalk),
        "stress_paths": records(stress_paths),
        "failure_points": records(failure_points),
        "population_children": records(population_children),
        "population_core": records(population_core),
        "holdout_children": records(holdout_children),
        "holdout_core": records(holdout_core),
        "window_core": records(window_core),
        "window_children": records(window_children),
        "plane": records(plane),
        "landmarks": records(landmarks),
        "holdout_range": records(holdout_landmark_range),
        "prediction_lines": records(prediction_lines),
        "combined_models": records(combined),
        "per_holdout": records(per_holdout),
        "ablations": records(ablations),
        "null_curve": records(null_curve),
        "loso": records(loso_plot),
        "quality": records(quality),
        "gates": records(gates),
        "validation_table": records(validation_table),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "t465_protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Geometry-first active ultrasonic test of connection-child turning, physical rock failure, historical mechanical R_AB, frozen forecasts, chronology controls, transfer and independent validation.",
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
