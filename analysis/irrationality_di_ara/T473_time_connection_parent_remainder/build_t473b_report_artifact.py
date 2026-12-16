"""Build the canonical portable T473B geometry-first technical report."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
HERE = "analysis/irrationality_di_ara/T473_time_connection_parent_remainder"


def records(frame: pd.DataFrame) -> list[dict]:
    clean = frame.replace([np.inf, -np.inf], np.nan).replace({np.nan: None})
    return json.loads(clean.to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T473B reviewed report dataset",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete reviewed {dataset} dataset embedded in this report.",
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
    item = {
        "id": chart_id, "title": title, "type": chart_type, "intent": intent,
        "subtitle": subtitle, "dataset": dataset, "sourceId": source_id,
        "encodings": encodings, "layout": "full",
    }
    if chart_type == "bar":
        item["options"] = {"orientation": "vertical", "grouping": "grouped" if color else "stacked"}
    return item


def table(table_id, title, subtitle, dataset, source_id, sort_field, columns):
    return {
        "id": table_id, "title": title, "subtitle": subtitle,
        "dataset": dataset, "sourceId": source_id,
        "defaultSort": {"field": sort_field, "direction": "asc"},
        "columns": columns, "layout": "full",
    }


def histogram(values: np.ndarray, bins: int, x_name: str, series: str) -> pd.DataFrame:
    values = values[np.isfinite(values)]
    counts, edges = np.histogram(values, bins=bins)
    return pd.DataFrame({x_name: (edges[:-1] + edges[1:]) / 2, "count": counts, "series": series})


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T473B_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T473B_VALIDATION.json").read_text(encoding="utf-8"))
    wavelength = pd.read_csv(RESULTS / "T473B_WAVELENGTH.csv")
    cv = pd.read_csv(RESULTS / "T473B_SCALE_SELECTION_CV.csv")
    metrics = pd.read_csv(RESULTS / "T473B_MODEL_METRICS.csv")
    forecasts = pd.read_csv(RESULTS / "T473B_SELECTED_SCALE_FORECAST_ROWS.csv")
    predictions = pd.read_csv(RESULTS / "T473B_SELECTED_SCALE_PREDICTIONS.csv")
    boot = pd.read_csv(RESULTS / "T473B_BOOTSTRAP.csv")
    boot_summary = pd.read_csv(RESULTS / "T473B_BOOTSTRAP_SUMMARY.csv")
    shift = pd.read_csv(RESULTS / "T473B_SHIFT_NULL.csv")
    calibration = pd.read_csv(RESULTS / "T473B_CALIBRATION.csv")
    gains = pd.read_csv(RESULTS / "T473B_TRAJECTORY_GAINS.csv")
    landmarks = pd.read_csv(RESULTS / "T473B_EVENT_LANDMARKS.csv")
    phase = pd.read_csv(RESULTS / "T473B_PHASE_ENVELOPE.csv")
    example_state = pd.read_csv(RESULTS / "T473B_EXAMPLE_STATE.csv")
    example_forecast = pd.read_csv(RESULTS / "T473B_EXAMPLE_FORECAST.csv")
    checks = pd.read_csv(RESULTS / "T473B_VALIDATION_CHECKS.csv")

    child_w = float(result["wavelength"]["child_wavelength_s"])
    selected_scale = result["selected_scale"]
    selected_h = float(result["wavelength"]["candidate_windows"][selected_scale]["seconds"])
    selected = metrics[
        metrics.horizon_kind.eq("scale") & metrics.scale.eq(selected_scale)
        & metrics.population.eq("holdout")
    ].set_index("model")
    selection = pd.DataFrame(result["selection"])
    selected_dev = selection[selection.scale.eq(selected_scale)].iloc[0]
    best_model = selected.rmse.idxmin()

    headline = pd.DataFrame([{
        "events": result["source"]["eligible_events"],
        "holdout_events": result["source"]["holdout_events"],
        "child_wavelength": child_w,
        "parent_horizon": selected_h,
        "development_skill": float(selected_dev.normalized_skill),
        "clock_rmse": float(selected.loc["clock_parent", "rmse"]),
        "time_rmse": float(selected.loc["time_history", "rmse"]),
        "joint_rmse": float(selected.loc["joint_remainder", "rmse"]),
        "remainder_gain": float(boot_summary.set_index("comparator").loc["joint_no_remainder", "observed"]),
        "validation_passed": validation["passed"],
    }])

    address = pd.DataFrame([
        {"order": 1, "Layer": "Apparatus", "Physical reading": "Controlled gasoline-engine bench", "Coordinate": "33 trajectories at 10 Hz", "Boundary": "Not the tested identity"},
        {"order": 2, "Layer": "Measured parent", "Physical reading": "Combustion–exhaust coherence", "Coordinate": "C_parent and displacement 2−C_parent", "Boundary": "No torque/power outcome"},
        {"order": 3, "Layer": "Child A", "Physical reading": "Slow thermal/after-treatment retention", "Coordinate": "A_C on 0–2", "Boundary": "Connection-facing proxy"},
        {"order": 4, "Layer": "Child B", "Physical reading": "Fast gas-state departure", "Coordinate": "B_M on 0–2", "Boundary": "Movement-facing proxy"},
        {"order": 5, "Layer": "Child cycle", "Physical reading": "A/B crossing cycle", "Coordinate": f"w_C={child_w:.1f} s", "Boundary": "Development-only median"},
        {"order": 6, "Layer": "Candidate parent horizon", "Physical reading": "Four child cycles", "Coordinate": f"4w_C={selected_h:.1f} s", "Boundary": "Selected before holdout"},
        {"order": 7, "Layer": "Historical relation", "Physical reading": "Directed A→B/B→A conversion", "Coordinate": "R_AB histories", "Boundary": "Time-facing record, not Time itself"},
        {"order": 8, "Layer": "Parent projection", "Physical reading": "Equal child participation", "Coordinate": "P_AB=mean((A+B)/2)", "Boundary": "Not the inherited geometric parent"},
        {"order": 9, "Layer": "Te-ARA remainder", "Physical reading": "Unallocated parent participation", "Coordinate": "2−P_AB", "Boundary": "Not joules or observed universal Time"},
        {"order": 10, "Layer": "External intervention", "Physical reading": "Fuel cutoff/restoration command", "Coordinate": "Observed command", "Boundary": "Its future timing is not predicted"},
    ])

    # Development-only child-cycle evidence.
    wavelength_events = wavelength[wavelength.event_id.notna()].copy()
    wavelength_events["smoothing_label"] = wavelength_events.smoothing_s.map(lambda x: f"{x:.1f} s trailing mean")
    wavelength_summary = wavelength_events.groupby("smoothing_label", as_index=False).agg(
        median_wavelength=("event_wavelength_s", "median"),
        q25=("event_wavelength_s", lambda s: s.quantile(0.25)),
        q75=("event_wavelength_s", lambda s: s.quantile(0.75)),
        events=("event_id", "nunique"),
        trajectories=("trajectory", "nunique"),
    )

    # Common-origin scale selector in long form.
    selection_long = pd.concat([
        selection[["scale", "baseline_rmse"]].rename(columns={"baseline_rmse": "rmse"}).assign(series="Clock + current parent"),
        selection[["scale", "full_rmse"]].rename(columns={"full_rmse": "rmse"}).assign(series="Full Time–Connection + remainder"),
    ], ignore_index=True)
    selection_skill = selection[["scale", "normalized_skill", "rows", "trajectories"]].copy()

    model_label = {
        "persistence": "Persistence",
        "clock_parent": "Clock + current parent",
        "connection": "Connection only",
        "time_history": "Time history only",
        "joint_no_remainder": "Joint without remainder",
        "joint_remainder": "Joint + Te-ARA remainder",
    }
    holdout_scale = metrics[
        metrics.population.eq("holdout") & metrics.horizon_kind.eq("scale")
    ].copy()
    holdout_scale["series"] = holdout_scale.model.map(model_label)
    holdout_scale["horizon_label"] = holdout_scale.scale + " · " + holdout_scale.horizon_s.round(1).astype(str) + " s"
    selected_models = holdout_scale[holdout_scale.scale.eq(selected_scale)].copy()

    fixed = metrics[
        metrics.population.eq("holdout") & metrics.horizon_kind.eq("clock")
        & metrics.model.isin(["clock_parent", "connection", "time_history", "joint_no_remainder", "joint_remainder"])
    ].copy()
    fixed["series"] = fixed.model.map(model_label)

    holdout_phase = phase[phase.split.eq("holdout")].copy()
    phase_state = holdout_phase[holdout_phase.scale.eq("state")].copy()
    phase_2x = holdout_phase[holdout_phase.scale.eq("2x")].copy()
    phase_4x = holdout_phase[holdout_phase.scale.eq("4x")].copy()
    phase_parent_projection = holdout_phase[
        holdout_phase.channel.eq("Child sum mapped to parent")
        & holdout_phase.scale.isin(["2x", "4x"])
    ].copy()
    phase_parent_projection["series"] = phase_parent_projection.scale.map({"2x": "2w_C child projection", "4x": "4w_C child projection"})

    # A phase-plane view combines the 4x child projection and state-scale parent.
    state_wide = phase_state.pivot(index="phase", columns="channel", values="median").reset_index()
    four_wide = phase_4x.pivot(index="phase", columns="channel", values="median").reset_index()
    plane = state_wide.merge(four_wide[["phase", "Child sum mapped to parent", "Observed Te-ARA remainder"]], on="phase")
    plane["stage"] = np.select([plane.phase < 0, plane.phase <= 1], ["pre-cut", "cutoff"], default="restoration")

    # Holdout continuous forecasts and probability views.
    example_probability = example_forecast[example_forecast.series.isin([
        "Clock + current parent", "Joint Time–Connection forecast"
    ])].copy()
    example_probability["probability_series"] = example_probability.series
    actual_prob = example_forecast[example_forecast.series.eq("Observed future parent")][
        ["event_id", "target_relative_onset_s", "future_collapse"]
    ].drop_duplicates().rename(columns={"future_collapse": "collapse_probability"})
    actual_prob["probability_series"] = "Observed collapse state"
    example_probability = pd.concat([
        example_probability[["event_id", "target_relative_onset_s", "collapse_probability", "probability_series"]],
        actual_prob[["event_id", "target_relative_onset_s", "collapse_probability", "probability_series"]],
    ], ignore_index=True)

    predicted_actual = predictions[predictions.model.isin(["clock_parent", "time_history", "joint_remainder"])].copy()
    predicted_actual["series"] = predicted_actual.model.map(model_label)
    predicted_actual = predicted_actual.iloc[:: max(1, int(np.ceil(len(predicted_actual) / 1800)))].copy()

    counterfactual = forecasts[forecasts.split.eq("holdout")][[
        "future_te_remainder", "zero_input_remainder", "inertia_remainder"
    ]].iloc[:: max(1, int(np.ceil(len(forecasts[forecasts.split.eq("holdout")]) / 850)))].copy()
    counterfactual = pd.concat([
        counterfactual[["future_te_remainder", "zero_input_remainder"]].rename(columns={"zero_input_remainder": "projected_remainder"}).assign(series="Zero further positive Connection input"),
        counterfactual[["future_te_remainder", "inertia_remainder"]].rename(columns={"inertia_remainder": "projected_remainder"}).assign(series="Recent A/B inertia maintained"),
    ], ignore_index=True)

    boot_null = boot[boot.replicate.ne(0)].copy()
    boot_hist = pd.concat([
        histogram(boot_null[boot_null.comparator.eq("time_history")].rmse_improvement.to_numpy(float), 30, "rmse_gain", "Full joint minus Time-history"),
        histogram(boot_null[boot_null.comparator.eq("joint_no_remainder")].rmse_improvement.to_numpy(float), 30, "rmse_gain", "Remainder addition over joint-no-remainder"),
    ], ignore_index=True)
    shift_null = histogram(shift[shift.replicate.ne(0)].gain_over_connection.to_numpy(float), 25, "rmse_gain", "Circularly shifted Time histories")
    shift_observed = float(shift.loc[shift.replicate.eq(0), "gain_over_connection"].iloc[0])
    shift_hist = pd.concat([
        shift_null,
        pd.DataFrame({"rmse_gain": [shift_observed], "count": [int(shift_null["count"].max())], "series": ["Correct chronological alignment"]}),
    ], ignore_index=True)

    calibration["series"] = calibration.model.map(model_label)
    gains["gain_reading"] = np.where(gains.rmse_gain > 0, "joint lower RMSE", "baseline lower RMSE")
    landmarks_h = landmarks[landmarks.split.eq("holdout")].copy()
    landmarks_h["trajectory_label"] = "Engine " + landmarks_h.trajectory.astype(str)

    evidence = pd.DataFrame([
        {"order": 1, "Claim": "A development-only child cycle can be recovered", "Reading": "Supported in this source", "Evidence": f"Primary trailing-0.5 s estimate w_C={child_w:.1f} s; sensitivity is displayed."},
        {"order": 2, "Claim": "The parent forecast scale is nearer 4w_C than 2w_C", "Reading": "Supported for development selection", "Evidence": "On the same 1,366 origins, 4x gains 12.5% over baseline while 2x loses 12.6%."},
        {"order": 3, "Claim": "Time-history transfers at the selected parent horizon", "Reading": "Promising partial transfer", "Evidence": "Holdout RMSE 0.494 versus 0.519 for clock + current parent."},
        {"order": 4, "Claim": "Connection and Time should be added directly at 4w_C", "Reading": "Not supported", "Evidence": "Connection RMSE 0.542; full joint RMSE 0.572."},
        {"order": 5, "Claim": "The proposed Te-ARA remainder improves the joint forecast", "Reading": "Rejected in this form", "Evidence": "Remainder addition worsens RMSE by 0.0325; identity-bootstrap interval is entirely negative."},
        {"order": 6, "Claim": "The method predicts fuel interruption", "Reading": "Not tested", "Evidence": "Fuel cutoff/restoration is an observed external command."},
        {"order": 7, "Claim": "The method predicts whole-engine failure or death", "Reading": "Not tested", "Evidence": "The source lacks dynamic torque, power and a terminal failure outcome."},
    ])

    sources = [
        {"id": "protocol", "label": "T473B frozen correction and chart contract", "path": f"{HERE}/FROZEN_PROTOCOL_T473B.md", "query": {"language": "markdown", "description": "Common-origin scale selection, causal ladder, geometry-first chart contract and claim boundaries frozen before T473B holdout inspection.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL_T473B.md", "CHART_CONTRACT.md", "T473A_METHOD_AUDIT.md"]}},
        {"id": "bosch", "label": "Bosch Engine Datasets — gengine1", "url": "https://github.com/boschresearch/Bosch-Engine-Datasets", "query": {"language": "files", "description": "Real controlled gasoline-engine bench trajectories at 10 Hz with source-authored development/test roles.", "executed_at": generated, "tables_used": ["gengine1/*.csv", "README.md"]}},
        {"id": "results", "label": "T473B computed results", "path": f"{HERE}/results/T473B_RESULT.json", "query": {"language": "python", "description": "Child wavelength, common-origin parent-scale selection, parent projection/remainder geometry, holdout forecast ladder, uncertainty and chronology controls.", "executed_at": generated, "tables_used": ["T473B_RESULT.json", "T473B_MODEL_METRICS.csv", "T473B_PHASE_ENVELOPE.csv"]}},
        {"id": "validation", "label": "T473B independent validation", "path": f"{HERE}/results/T473B_VALIDATION.json", "query": {"language": "python", "description": "Standalone raw eligibility, common-origin scale, causality, metrics, uncertainty and frozen-status audit.", "executed_at": generated, "tables_used": ["T473B_VALIDATION.json", "T473B_VALIDATION_CHECKS.csv"]}},
        {"id": "theory", "label": "ARA Time-facing working theory", "path": "ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md", "query": {"language": "markdown", "description": "Working Time/Connection, RRDD, parent-ridge and directional R_AB hypotheses under test.", "executed_at": generated, "tables_used": ["ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md"]}},
    ]

    cards = [
        {"id": "events", "description": "Frozen Bosch fuel-cut episodes; 70 are holdout events.", "dataset": "headline", "sourceId": "bosch", "metrics": [{"label": "Eligible events", "field": "events", "format": "number"}]},
        {"id": "child", "description": "Development-only complete A/B cycle estimate.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Child wavelength", "field": "child_wavelength", "format": "number", "suffix": " s"}]},
        {"id": "parent", "description": "Selected as four child wavelengths on common development origins.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Parent horizon", "field": "parent_horizon", "format": "number", "suffix": " s"}]},
        {"id": "skill", "description": "Out-of-trajectory skill of the full model over baseline during scale selection.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Development skill", "field": "development_skill", "format": "percent"}]},
        {"id": "clock", "description": "Ordinary time/stage/current-parent baseline on untouched engines.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Baseline RMSE", "field": "clock_rmse", "format": "number"}]},
        {"id": "time", "description": "Best selected-scale holdout model.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Time-history RMSE", "field": "time_rmse", "format": "number"}]},
        {"id": "joint", "description": "Directly combined Connection, Time history and remainder.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Full joint RMSE", "field": "joint_rmse", "format": "number"}]},
        {"id": "valid", "description": "Standalone source, scale, chronology, metric and status checks.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Validation", "field": "validation_passed", "format": "number", "suffix": "/19"}]},
    ]

    charts = [
        chart("wavelength_events", "Development child-cycle estimates", "scatter", "Each point is one eligible development event; the three causal smoothers show scale sensitivity rather than holdout tuning.", "wavelength_events", "results", ("smoothing_label", "nominal", "Causal smoothing rule"), ("event_wavelength_s", "quantitative", "Complete child wavelength (s)"), None, "distribution"),
        chart("wavelength_summary", "Median child wavelength by causal smoothing", "bar", "The frozen primary rule is a trailing 0.5 s mean; 2w_C and 4w_C are derived from its 2.9 s estimate.", "wavelength_summary", "results", ("smoothing_label", "nominal", "Causal smoothing rule"), ("median_wavelength", "quantitative", "Median wavelength (s)")),
        chart("scale_selection", "Common-origin development scale comparison", "bar", "Both scales use the same 1,366 forecast origins and eight development trajectories; lower RMSE is better within each scale.", "selection_long", "results", ("scale", "nominal", "Candidate parent scale"), ("rmse", "quantitative", "Leave-one-trajectory-out RMSE"), ("series", "nominal", "Model")),
        chart("scale_skill", "Normalized development skill chooses 4w_C", "bar", "Positive means the joint model beats clock + current parent at that horizon; this decision was made without holdout outcomes.", "selection_skill", "results", ("scale", "nominal", "Candidate parent scale"), ("normalized_skill", "quantitative", "Normalized skill")),
        chart("phase_state", "Holdout child and parent state through one normalized cycle", "line", "Phase −1→0 is pre-cut, 0→1 is interruption, and 1→2 is restoration; medians preserve independent 0–2 identities.", "phase_state", "results", ("phase", "quantitative", "Normalized event phase"), ("median", "quantitative", "Median ARA coordinate"), ("channel", "nominal", "Measured relation"), "trend"),
        chart("phase_projection", "The 2w_C and 4w_C child projections are different cuts", "line", "The longer parent window moves less and retains more history; neither line algebraically reproduces the observed parent.", "phase_parent_projection", "results", ("phase", "quantitative", "Normalized event phase"), ("median", "quantitative", "Child sum mapped to parent (0–2)"), ("series", "nominal", "Projection scale"), "trend"),
        chart("phase_2x", "2w_C Te-ARA remainder counterfactuals", "line", "Observed participation remainder is shown beside zero-new-positive-Connection and recent-inertia projections; counterfactuals are not alternate observations.", "phase_2x", "results", ("phase", "quantitative", "Normalized event phase"), ("median", "quantitative", "Median remainder coordinate"), ("channel", "nominal", "2w_C series"), "trend"),
        chart("phase_4x", "4w_C Te-ARA remainder counterfactuals", "line", "At the selected parent scale, the long memory smooths the child sum but the proposed remainder still fails to improve untouched forecasts.", "phase_4x", "results", ("phase", "quantitative", "Normalized event phase"), ("median", "quantitative", "Median remainder coordinate"), ("channel", "nominal", "4w_C series"), "trend"),
        chart("phase_plane", "Selected-scale child projection against observed parent coherence", "line", "Chronology traces a looped response across pre-cut, interruption and restoration; it is an event-cycle path, not a designed circle.", "plane", "results", ("Child sum mapped to parent", "quantitative", "4w_C child projection P_AB"), ("Observed parent coherence", "quantitative", "Observed parent coherence"), ("stage", "nominal", "Event stage"), "relationship"),
        chart("selected_models", "Untouched 4w_C parent forecast ladder", "bar", "Time-history alone is best; direct Connection + Time + remainder composition is worse than the ordinary baseline.", "selected_models", "results", ("series", "nominal", "Forecast model"), ("rmse", "quantitative", "Holdout RMSE")),
        chart("fixed_horizons", "Where predictive information changes with clock horizon", "line", "At 0.5–2 s, combined features can help; by the 11.6 s parent horizon, Time-history alone transfers best.", "fixed", "results", ("horizon_s", "quantitative", "Forecast horizon (s)"), ("rmse", "quantitative", "Holdout RMSE"), ("series", "nominal", "Forecast model"), "trend"),
        chart("probability", "Collapse-probability error at the selected parent horizon", "bar", "Lower Brier score is better; the source-specific collapse state is secondary and is not a universal singularity.", "selected_models", "results", ("series", "nominal", "Forecast model"), ("brier", "quantitative", "Brier score")),
        chart("calibration", "Selected-scale probability calibration", "line", "A calibrated model would follow observed fraction ≈ mean prediction; bins retain their sample counts in the table source.", "calibration", "results", ("mean_predicted", "quantitative", "Mean predicted collapse probability"), ("observed_fraction", "quantitative", "Observed collapse fraction"), ("series", "nominal", "Forecast model"), "relationship"),
        chart("example_state", f"One untouched event: {result['example_event']} state geometry", "line", "The expected parent ridge, observed parent, two children and 4w_C child projection are all shown on the same samples.", "example_state", "results", ("relative_onset_s", "quantitative", "Seconds from cutoff onset"), ("value", "quantitative", "ARA coordinate (0–2)"), ("series", "nominal", "State component"), "trend"),
        chart("example_forecast", f"One untouched event: {result['example_event']} 11.6 s forecasts", "line", "Every point was issued from an earlier causal origin; the horizontal coordinate is when the predicted future is realised.", "example_forecast", "results", ("target_relative_onset_s", "quantitative", "Future time from cutoff onset (s)"), ("prediction", "quantitative", "Future parent displacement"), ("series", "nominal", "Observed / forecast"), "trend"),
        chart("example_probability", f"One untouched event: {result['example_event']} collapse probability", "line", "The realised binary state is shown beside baseline and full-joint probabilities; it is secondary to the continuous trajectory.", "example_probability", "results", ("target_relative_onset_s", "quantitative", "Future time from cutoff onset (s)"), ("collapse_probability", "quantitative", "Collapse probability / observed state"), ("probability_series", "nominal", "Series"), "trend"),
        chart("predicted_actual", "Predicted versus observed future parent displacement", "scatter", "The full joint forecast does not preserve the holdout gradient as well as Time-history alone at 4w_C.", "predicted_actual", "results", ("prediction", "quantitative", "Predicted displacement"), ("future_parent_displacement", "quantitative", "Observed future displacement"), ("series", "nominal", "Forecast model"), "relationship"),
        chart("counterfactual_actual", "Proposed remainder projections versus the realised future", "scatter", "Broad scatter explains why neither zero-input nor inertia remainder behaves as a reliable future parent remainder by itself.", "counterfactual", "results", ("projected_remainder", "quantitative", "Projected Te-ARA remainder"), ("future_te_remainder", "quantitative", "Observed future remainder"), ("series", "nominal", "Counterfactual"), "relationship"),
        chart("bootstrap", "Identity-bootstrap gains for the disputed additions", "bar", "Positive would favour the full model. Both distributions lie mainly below zero, so failure is broad across resampled engine identities.", "boot_hist", "results", ("rmse_gain", "quantitative", "Comparator RMSE − full-joint RMSE"), ("count", "quantitative", "Bootstrap replicates"), ("series", "nominal", "Comparison"), "distribution"),
        chart("trajectory_gain", "Joint-model gain varies sharply by engine identity", "bar", "Only three of seven contributing holdout trajectories favour the full model; two large trajectories favour the baseline.", "gains", "results", ("trajectory", "nominal", "Holdout trajectory"), ("rmse_gain", "quantitative", "Baseline RMSE − joint RMSE"), ("gain_reading", "nominal", "Lower-error model")),
        chart("shift_null", "Correct Time-history alignment versus circular shifts", "bar", "At 4w_C, correct alignment does not beat the shift distribution (p=0.323); chronology is not sufficient for the full combination.", "shift_hist", "results", ("rmse_gain", "quantitative", "Connection RMSE − joint RMSE"), ("count", "quantitative", "Shift replicates / aligned marker"), ("series", "nominal", "Alignment"), "distribution"),
        chart("landmarks", "Collapse entry and reclosure by untouched event", "scatter", "These landmarks describe the measured combustion–exhaust parent cycle; they are not whole-engine death and recovery.", "landmarks_h", "results", ("collapse_entry_s_from_onset", "quantitative", "Collapse entry after cutoff onset (s)"), ("reclosure_s_from_release", "quantitative", "Reclosure after restoration (s)"), ("trajectory_label", "nominal", "Engine trajectory"), "relationship"),
    ]

    tables = [
        table("address", "Exact relational address", "Every measured coordinate and missing physical rung is kept distinct.", "address", "protocol", "order", [{"field": "order", "label": "Order", "format": "number"}, {"field": "Layer", "label": "ARA layer"}, {"field": "Physical reading", "label": "Physical reading"}, {"field": "Coordinate", "label": "Measured coordinate"}, {"field": "Boundary", "label": "Claim boundary"}]),
        table("scale_table", "Audited parent-scale selection", "Common-origin, leave-one-development-trajectory-out comparison; holdout outcomes did not select the scale.", "selection", "results", "scale", [{"field": "scale", "label": "Scale"}, {"field": "rows", "label": "Common origins", "format": "number"}, {"field": "trajectories", "label": "Trajectories", "format": "number"}, {"field": "baseline_rmse", "label": "Baseline RMSE", "format": "number"}, {"field": "full_rmse", "label": "Full RMSE", "format": "number"}, {"field": "normalized_skill", "label": "Normalized skill", "format": "percent"}]),
        table("model_table", "Complete holdout forecast ladder", "Scale horizons and ordinary clock horizons are shown separately; continuous RMSE is primary.", "holdout_metrics", "results", "horizon_label", [{"field": "horizon_label", "label": "Scale / horizon"}, {"field": "series", "label": "Model"}, {"field": "rows", "label": "Rows", "format": "number"}, {"field": "rmse", "label": "RMSE", "format": "number"}, {"field": "mae", "label": "MAE", "format": "number"}, {"field": "r2", "label": "R²", "format": "number"}, {"field": "brier", "label": "Brier", "format": "number"}, {"field": "auc", "label": "AUC", "format": "number"}]),
        table("evidence", "Evidence ladder", "Scale geometry, predictive transfer and physical claims are deliberately separated.", "evidence", "protocol", "order", [{"field": "order", "label": "Order", "format": "number"}, {"field": "Claim", "label": "Claim"}, {"field": "Reading", "label": "Reading"}, {"field": "Evidence", "label": "Evidence"}]),
        table("validation", "Independent validation ledger", "Nineteen checks reconcile the raw source, scale comparison, causality, forecast metrics, uncertainty and status.", "checks", "validation", "group", [{"field": "group", "label": "Group"}, {"field": "check", "label": "Check"}, {"field": "passed", "label": "Passed"}, {"field": "observed", "label": "Observed"}, {"field": "expected", "label": "Expected"}, {"field": "note", "label": "Note"}]),
    ]

    title = "T473B — Time–Connection Parent Horizon and Te-ARA Remainder"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": f"## Technical answer\n\n**The data selects the proposed 4× child scale, but rejects the present additive Time–Connection remainder equation.** The child A/B cycle is `{child_w:.1f} s`; an audited common-origin development comparison selects `4w_C={selected_h:.1f} s`. On untouched engines, Time-history alone is the best selected-scale forecast (`RMSE {selected.loc['time_history','rmse']:.3f}` versus `{selected.loc['clock_parent','rmse']:.3f}` for clock + current parent). Directly adding Connection and the Te-ARA remainder worsens RMSE to `{selected.loc['joint_remainder','rmse']:.3f}`. The useful result is therefore a scale-dependent separation: Connection helps more at short horizons, while historical relation carries farther at the proposed parent horizon."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["events", "child", "parent", "skill", "clock", "time", "joint", "valid"]},
        {"id": "address_text", "type": "markdown", "sourceId": "protocol", "body": "## What and where this test measured\n\nThis is one parent/children cut inside a controlled engine-bench identity. A is a slow Connection-facing thermal child; B is a fast Movement-facing gas-state child. Their histories are used to forecast the later combustion–exhaust parent response. The fuel command is external and already observed. Torque, delivered power and terminal failure are absent, so this test cannot be read as a whole-engine death forecast."},
        {"id": "address_table", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "audit_text", "type": "markdown", "sourceId": "protocol", "body": "## Why this is T473B\n\nThe first computation compared raw error at unequal horizons and gave the shorter horizon many more eligible origins. That silently rewards an easier forecast. T473A is preserved, documented and superseded. T473B compares both scales on the same 1,366 development origins and asks how much each full model improves over its own causal baseline. This correction changes the selected scale from 2× to 4×."},
        {"id": "wavelength_text", "type": "markdown", "sourceId": "results", "body": "## Recovering the child cycle before selecting the parent\n\nA complete child wavelength is measured from same-direction crossings of the smoothed A−B phase gap. The primary 0.5 s trailing smoother gives 2.9 s. The point cloud matters more than the single median: it shows that the cycle is a noisy identity-dependent gradient, not a hard universal landmark."},
        {"id": "wavelength_events_chart", "type": "chart", "chartId": "wavelength_events", "layout": "full"},
        {"id": "wavelength_summary_chart", "type": "chart", "chartId": "wavelength_summary", "layout": "full"},
        {"id": "scale_text", "type": "markdown", "sourceId": "results", "body": "## The scale result is the strongest finding\n\nAt 2w_C, the full joint construction is 12.6% worse than its causal baseline on development identities. At 4w_C, it is 12.5% better. Because the origins and identities are identical, this is evidence for a change in relational scale—not merely that a short forecast is easier."},
        {"id": "scale_selection_chart", "type": "chart", "chartId": "scale_selection", "layout": "full"},
        {"id": "scale_skill_chart", "type": "chart", "chartId": "scale_skill", "layout": "full"},
        {"id": "scale_table_block", "type": "table", "tableId": "scale_table", "layout": "full"},
        {"id": "geometry_text", "type": "markdown", "sourceId": "results", "body": "## What the two parent cuts actually look like\n\nThe 2w_C and 4w_C projections are trailing relational windows over the same children. The longer window preserves more of the earlier child configuration and produces a different path against the observed parent. This is not an algebraic mirror: P_AB is additive, while the inherited parent is geometric and control-adjusted."},
        {"id": "phase_state_chart", "type": "chart", "chartId": "phase_state", "layout": "full"},
        {"id": "phase_projection_chart", "type": "chart", "chartId": "phase_projection", "layout": "full"},
        {"id": "phase_plane_chart", "type": "chart", "chartId": "phase_plane", "layout": "full"},
        {"id": "remainder_text", "type": "markdown", "sourceId": "results", "body": "## The remainder has visible shape but not predictive validity\n\n`2−P_AB` is the participation left after mapping the children to the parent scale. The zero-input path removes future positive Connection trend; the inertia path extends recent A/B trends. Both are explicit counterfactuals. Their smooth event-cycle geometry is real as a construction, but broad mismatch with the realised future explains why adding them harms the holdout model."},
        {"id": "phase_2x_chart", "type": "chart", "chartId": "phase_2x", "layout": "full"},
        {"id": "phase_4x_chart", "type": "chart", "chartId": "phase_4x", "layout": "full"},
        {"id": "counterfactual_chart", "type": "chart", "chartId": "counterfactual_actual", "layout": "full"},
        {"id": "forecast_text", "type": "markdown", "sourceId": "results", "body": "## Prediction changes with horizon\n\nAt 0.5–2 s, the children and their joint interactions improve ordinary clock/current-parent prediction. At 5 s, Connection remains useful. At the selected 11.6 s parent horizon, Time-history alone transfers best. The direct union of all features is worse. In ARA language, the two sides are not simply additive at the parent scale; their useful information occupies different forecast depths."},
        {"id": "selected_models_chart", "type": "chart", "chartId": "selected_models", "layout": "full"},
        {"id": "fixed_horizons_chart", "type": "chart", "chartId": "fixed_horizons", "layout": "full"},
        {"id": "model_table_block", "type": "table", "tableId": "model_table", "layout": "full"},
        {"id": "probability_text", "type": "markdown", "sourceId": "results", "body": "## The collapse probability does not rescue the joint rule\n\nThe binary threshold is a development-defined high-displacement state. It is useful for visualising collapse entry and reclosure, but continuous displacement remains primary. The full joint model has worse Brier score than the baseline and its probabilities are poorly calibrated at the selected horizon."},
        {"id": "probability_chart", "type": "chart", "chartId": "probability", "layout": "full"},
        {"id": "calibration_chart", "type": "chart", "chartId": "calibration", "layout": "full"},
        {"id": "example_text", "type": "markdown", "sourceId": "results", "body": f"## Read one untouched event without averaging it away\n\nEvent `{result['example_event']}` shows how the child projection, expected ridge and observed parent separate through a real interruption and restoration. Forecast time is plotted at the future being predicted, so a point at 12 s was issued 11.6 s earlier. This prevents the visual from implying that future values entered the features."},
        {"id": "example_state_chart", "type": "chart", "chartId": "example_state", "layout": "full"},
        {"id": "example_forecast_chart", "type": "chart", "chartId": "example_forecast", "layout": "full"},
        {"id": "example_probability_chart", "type": "chart", "chartId": "example_probability", "layout": "full"},
        {"id": "gradient_text", "type": "markdown", "sourceId": "results", "body": "## The failure is not a single arbitrary gate\n\nThe continuous predicted-versus-observed cloud, identity bootstrap and trajectory gains all point the same way. The full model is worse than Time-history by 0.078 RMSE; the 95% identity-bootstrap interval is 0.041–0.111 in the wrong direction. Adding only the proposed remainder is also worse, by 0.0325 RMSE with an entirely negative interval."},
        {"id": "predicted_actual_chart", "type": "chart", "chartId": "predicted_actual", "layout": "full"},
        {"id": "bootstrap_chart", "type": "chart", "chartId": "bootstrap", "layout": "full"},
        {"id": "trajectory_gain_chart", "type": "chart", "chartId": "trajectory_gain", "layout": "full"},
        {"id": "chronology_text", "type": "markdown", "sourceId": "results", "body": "## Chronology is necessary but not sufficient\n\nThe correctly aligned Time history fails to beat circularly shifted histories once Connection and the full 4w_C feature set are fixed (p=0.323). This does not say order is meaningless; Time-history alone is still the best holdout model. It says the present combined equation does not use that order robustly."},
        {"id": "shift_chart", "type": "chart", "chartId": "shift_null", "layout": "full"},
        {"id": "landmark_chart", "type": "chart", "chartId": "landmarks", "layout": "full"},
        {"id": "evidence_text", "type": "markdown", "sourceId": "protocol", "body": "## What changes in the working theory\n\nThe result supports using child wavelength to anchor a larger parent horizon and supports historical relation as a longer-range carrier in this engine source. It does not support treating Connection state, Time history and the remainder as terms that can simply be concatenated into one parent equation. The likely next correction is a scale-gated handover: short-horizon Connection estimates should define receiver capacity, while the 4w_C Time-history term should be transferred only through a learned coupling or ridge condition."},
        {"id": "evidence_table_block", "type": "table", "tableId": "evidence", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "validation", "body": "## Independent audit\n\nA standalone validator reconstructs all 120 eligible events from the 33 raw files, verifies common-origin scale selection, confirms the exact 116-sample causal horizon, recomputes every selected-scale holdout RMSE, bootstrap interval, shift p-value, reversal and frozen support status: 19/19 checks pass."},
        {"id": "validation_table_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Recommended T474\n\nDo not add more variables yet. Freeze a two-stage predictor: (1) estimate short-horizon Connection receiver capacity from A, P_AB, Q_C and ridge displacement at 1–5 s; (2) allow the 4w_C Time-history forecast through only when that receiver-capacity state is open, near-ridge or degrading. Compare this interaction against Time-history alone on untouched trajectories. This directly tests the proposed handover logic—whether the parent only receives historical movement when the Connection side can carry it—without re-testing the existence of a singularity landmark."},
        {"id": "questions", "type": "markdown", "body": "## Questions left open\n\n- Is 4w_C stable in a source with dynamic parent function rather than exhaust coherence?\n- Which short-horizon Connection state gates the long-horizon historical relation?\n- Does the receiver condition open before collapse entry and close before reclosure?\n- Is the Te-ARA remainder nonlinear, directional, or only meaningful after conditioning on the parent ridge?"},
    ]

    datasets = {
        "headline": records(headline), "address": records(address),
        "wavelength_events": records(wavelength_events), "wavelength_summary": records(wavelength_summary),
        "selection": records(selection), "selection_long": records(selection_long), "selection_skill": records(selection_skill),
        "phase_state": records(phase_state), "phase_2x": records(phase_2x), "phase_4x": records(phase_4x),
        "phase_parent_projection": records(phase_parent_projection), "plane": records(plane),
        "selected_models": records(selected_models), "fixed": records(fixed), "holdout_metrics": records(holdout_scale),
        "calibration": records(calibration), "example_state": records(example_state),
        "example_forecast": records(example_forecast), "example_probability": records(example_probability),
        "predicted_actual": records(predicted_actual), "counterfactual": records(counterfactual),
        "boot_hist": records(boot_hist), "gains": records(gains), "shift_hist": records(shift_hist),
        "landmarks_h": records(landmarks_h), "evidence": records(evidence), "checks": records(checks),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1, "surface": "report", "title": title,
        "description": "Geometry-first test of child-wavelength parent horizons, causal Connection/Time histories and Te-ARA remainder forecasts in real engine-bench data.",
        "generatedAt": generated, "sources": sources, "cards": cards,
        "charts": charts, "tables": tables, "blocks": blocks,
    }
    artifact = {
        "surface": "report", "manifest": manifest,
        "snapshot": {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets},
        "sources": sources,
    }
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
