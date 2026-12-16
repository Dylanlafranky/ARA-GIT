"""Build the canonical portable T474 visual-first technical report."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
HERE = "analysis/irrationality_di_ara/T474_octave_legacy_availability"


def records(frame: pd.DataFrame) -> list[dict]:
    clean = frame.replace([np.inf, -np.inf], np.nan).replace({np.nan: None})
    return json.loads(clean.to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T474 reviewed report dataset",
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


def table(table_id, title, subtitle, dataset, source_id, sort_field, columns, direction="asc"):
    return {
        "id": table_id, "title": title, "subtitle": subtitle,
        "dataset": dataset, "sourceId": source_id,
        "defaultSort": {"field": sort_field, "direction": direction},
        "columns": columns, "layout": "full",
    }


def histogram(values: np.ndarray, bins: int, x_name: str, series: str) -> pd.DataFrame:
    values = values[np.isfinite(values)]
    counts, edges = np.histogram(values, bins=bins)
    return pd.DataFrame({x_name: (edges[:-1] + edges[1:]) / 2.0, "count": counts, "series": series})


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T474_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T474_VALIDATION.json").read_text(encoding="utf-8"))
    selection = pd.read_csv(RESULTS / "T474_DEVELOPMENT_SELECTION.csv")
    structural = pd.read_csv(RESULTS / "T474_STRUCTURAL_HOLDOUT_METRICS.csv")
    structural_boot = pd.read_csv(RESULTS / "T474_STRUCTURAL_BOOTSTRAP_SUMMARY.csv")
    metrics = pd.read_csv(RESULTS / "T474_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T474_HOLDOUT_PREDICTIONS.csv")
    model_boot = pd.read_csv(RESULTS / "T474_MODEL_BOOTSTRAP_SUMMARY.csv")
    shape = pd.read_csv(RESULTS / "T474_SHAPE_SUMMARY.csv")
    shape_detail = pd.read_csv(RESULTS / "T474_SHAPE_EVENT_DETAIL.csv")
    shape_curves = pd.read_csv(RESULTS / "T474_SHAPE_CURVES.csv")
    interaction = pd.read_csv(RESULTS / "T474_LEGACY_INTERACTION_BINS.csv")
    phase = pd.read_csv(RESULTS / "T474_PHASE_BUDGET.csv")
    shift = pd.read_csv(RESULTS / "T474_CHRONOLOGY_SHIFT.csv")
    example_state = pd.read_csv(RESULTS / "T474_EXAMPLE_STATE.csv")
    example_forecast = pd.read_csv(RESULTS / "T474_EXAMPLE_FORECAST.csv")
    checks = pd.read_csv(RESULTS / "T474_VALIDATION_CHECKS.csv")

    selected_gain = float(result["selected_gain"])
    selected_rho = float(result["selected_rho_cycle"])
    selected_gain_label = f"g={selected_gain:g}"
    selected_rho_label = f"rho={selected_rho:g} per child cycle"
    selected_models = metrics[metrics.population.eq("holdout") & metrics.subset.eq("all-origins")].set_index("model")
    structural_primary = structural[structural.scale.eq("4x") & structural.subset.eq("stable-command")].copy()
    structural_primary["gain_label"] = structural_primary.gain.map(lambda x: f"g={x:g}")

    headline = pd.DataFrame([{
        "events": result["source"]["eligible_events"],
        "parent_horizon": result["primary_horizon_s"],
        "selected_gain": selected_gain,
        "selected_rho": selected_rho,
        "gain_one_rmse": float(structural_primary[np.isclose(structural_primary.gain, 1.0)].rmse.iloc[0]),
        "gain_half_rmse": float(structural_primary[np.isclose(structural_primary.gain, 0.5)].rmse.iloc[0]),
        "time_rmse": float(selected_models.loc["time_history", "rmse"]),
        "gated_rmse": float(selected_models.loc["availability_gated", "rmse"]),
        "schedule_rmse": float(selected_models.loc["schedule_parent", "rmse"]),
        "validation_passed": validation["passed"],
    }])

    address = pd.DataFrame([
        {"order": 1, "Layer": "Apparatus", "Physical reading": "Controlled gasoline-engine bench", "Coordinate": "33 trajectories at 10 Hz", "Boundary": "Not the tested identity"},
        {"order": 2, "Layer": "Measured parent", "Physical reading": "Combustion–exhaust coherence", "Coordinate": "Parent Phase A / displacement", "Boundary": "No torque or delivered power"},
        {"order": 3, "Layer": "Child A", "Physical reading": "Slow thermal and after-treatment retention", "Coordinate": "Connection-facing 0–2", "Boundary": "Proxy, not universal Connection"},
        {"order": 4, "Layer": "Child B", "Physical reading": "Fast gas-state departure", "Coordinate": "Movement-facing 0–2", "Boundary": "Proxy, not universal Time"},
        {"order": 5, "Layer": "Child offer", "Physical reading": "Balanced and matched A/B mixture", "Coordinate": "M_C on 0–2", "Boundary": "New offer, not whole Parent A"},
        {"order": 6, "Layer": "Parent legacy", "Physical reading": "Prior parent loading retained causally", "Coordinate": "Estimated L_P", "Boundary": "Derived, not independently sensed Parent B"},
        {"order": 7, "Layer": "Availability", "Physical reading": "Capacity left after Parent A and visible legacy", "Coordinate": "U_P=2-P_A-L_P", "Boundary": "Not automatically Time"},
        {"order": 8, "Layer": "External schedule", "Physical reading": "Fuel interruption/restoration program", "Coordinate": "Specified future command descriptors", "Boundary": "Conditioned on, not predicted"},
    ])

    hold_phase = phase[phase.split.eq("holdout")].copy()
    child_channels = [
        "Child A trailing state", "Child B trailing state",
        "Balanced child core", "Matched child offer", "Assimilated child offer",
    ]
    child_phase = hold_phase[hold_phase.channel.isin(child_channels)].copy()
    parent_channels = ["Parent Phase A", "Estimated legacy Parent B", "Parent availability"]
    parent_budget = hold_phase[hold_phase.channel.isin(parent_channels)].copy()
    overflow_phase = hold_phase[hold_phase.channel.eq("Legacy overflow outside parent cap")].copy()

    selection_primary = selection[selection.scale.eq("4x") & selection.subset.eq("stable-command")].copy()
    selection_primary["gain_label"] = selection_primary.gain.map(lambda x: f"g={x:g}")
    selection_primary["rho_label"] = selection_primary.rho_cycle.map(lambda x: f"rho={x:g}")
    selection_at_rho = selection_primary[np.isclose(selection_primary.rho_cycle, selected_rho)].copy()
    structural_sensitivity = structural.copy()
    structural_sensitivity["gain_label"] = structural_sensitivity.gain.map(lambda x: f"g={x:g}")
    structural_sensitivity["scale_subset"] = structural_sensitivity.scale + " · " + structural_sensitivity.subset

    model_labels = {
        "persistence": "Persistence",
        "clock_parent": "Clock + current parent",
        "time_history": "Time history",
        "direct_remainder": "Rejected direct remainder",
        "child_only": "Child offer",
        "legacy_only": "Parent legacy only",
        "additive": "Child + legacy additive",
        "availability_gated": "Availability-gated",
        "schedule_parent": "Specified schedule + parent",
        "schedule_additive": "Specified schedule + additive",
        "schedule_gated": "Specified schedule + gated",
    }
    holdout_models = metrics[metrics.population.eq("holdout") & metrics.subset.eq("all-origins")].copy()
    holdout_models["series"] = holdout_models.model.map(model_labels)
    blind_models = holdout_models[~holdout_models.model.str.startswith("schedule_")].copy()
    schedule_models = holdout_models[holdout_models.model.isin(["time_history", "schedule_parent", "schedule_additive", "schedule_gated"])].copy()

    def curve_dataset(models: list[str], actual_from: str) -> pd.DataFrame:
        rows = []
        actual = shape_curves[shape_curves.model.eq(actual_from) & shape_curves.series.eq("Observed parent")].copy()
        actual["display_series"] = "Observed parent"
        rows.append(actual)
        for model in models:
            pred = shape_curves[shape_curves.model.eq(model) & shape_curves.series.eq("Predicted parent")].copy()
            pred["display_series"] = model_labels[model]
            rows.append(pred)
        return pd.concat(rows, ignore_index=True)

    blind_curves = curve_dataset(["time_history", "availability_gated"], "time_history")
    schedule_curves = curve_dataset(["schedule_parent", "schedule_gated"], "schedule_parent")
    shape_models = shape[shape.model.isin(["time_history", "availability_gated", "schedule_parent", "schedule_gated"])].copy()
    shape_models["series"] = shape_models.model.map(model_labels)
    shape_long = pd.concat([
        shape_models[["series", "aggregate_shape_correlation"]].rename(columns={"aggregate_shape_correlation": "score"}).assign(metric="Aggregate shape correlation"),
        shape_models[["series", "aggregate_amplitude_ratio"]].rename(columns={"aggregate_amplitude_ratio": "score"}).assign(metric="Aggregate amplitude ratio (ideal 1)"),
        shape_models[["series", "mean_turning_agreement"]].rename(columns={"mean_turning_agreement": "score"}).assign(metric="Turning-direction agreement"),
    ], ignore_index=True)

    interaction_plot = interaction.copy()
    interaction_plot["parent_cell"] = interaction_plot.parent_bin
    interaction_plot["legacy_series"] = interaction_plot.legacy_stratum
    trajectory_rows = []
    for trajectory, group in predictions.groupby("trajectory"):
        actual = group[group.model.eq("time_history")].future_parent_coherence.to_numpy(float)
        values = {}
        for model in ["time_history", "availability_gated", "schedule_parent", "schedule_gated"]:
            pred = group[group.model.eq(model)].prediction.to_numpy(float)
            values[model] = float(np.sqrt(np.mean((pred - actual) ** 2)))
        trajectory_rows.extend([
            {"trajectory": str(int(trajectory)), "comparison": "Blind gating vs Time history", "rmse_gain": values["time_history"] - values["availability_gated"]},
            {"trajectory": str(int(trajectory)), "comparison": "Gating beyond specified schedule", "rmse_gain": values["schedule_parent"] - values["schedule_gated"]},
        ])
    trajectory_gains = pd.DataFrame(trajectory_rows)

    sampled = predictions[predictions.model.isin(["time_history", "availability_gated", "schedule_parent"])].copy()
    sampled["series"] = sampled.model.map(model_labels)
    sampled = sampled.iloc[:: max(1, int(np.ceil(len(sampled) / 1700)))].copy()
    shift_hist = histogram(
        shift.loc[shift.replicate.ne(0), "gain_over_additive"].to_numpy(float),
        28, "rmse_gain", "Circularly shifted legacy/availability",
    )
    observed_shift = float(result["chronology_shift"]["observed_gain_over_additive"])
    shift_hist = pd.concat([
        shift_hist,
        pd.DataFrame({"rmse_gain": [observed_shift], "count": [int(shift_hist["count"].max())], "series": ["Correct chronological alignment"]}),
    ], ignore_index=True)

    bootstrap_table = pd.concat([
        structural_boot.assign(
            Test="Fixed structural gain",
            Focal=lambda d: "g=" + d.focal_gain.astype(str),
            Comparator=lambda d: "g=" + d.comparator_gain.astype(str),
            Subset="stable-command",
        )[["Test", "Focal", "Comparator", "Subset", "observed", "ci_low", "ci_high", "positive_fraction"]],
        model_boot.assign(
            Test="Flexible forecast",
            Focal=lambda d: d.focal.map(model_labels),
            Comparator=lambda d: d.comparator.map(model_labels),
            Subset=lambda d: d.subset,
        )[["Test", "Focal", "Comparator", "Subset", "observed", "ci_low", "ci_high", "positive_fraction"]],
    ], ignore_index=True)

    evidence = pd.DataFrame([
        {"order": 1, "Claim": "The parent budget can be represented as current A + visible legacy B + availability", "Reading": "Construction verified", "Evidence": "The saved rows close to 2 within numerical precision after excess legacy is recorded as overflow."},
        {"order": 2, "Claim": "The exact 2:1 child-to-parent gain transfers", "Reading": "Not supported", "Evidence": f"Development selected g=1, not 1/2; stable-command holdout RMSE is {headline.gain_one_rmse.iloc[0]:.3f} vs {headline.gain_half_rmse.iloc[0]:.3f}, a tiny difference."},
        {"order": 3, "Claim": "Inherited Parent B and availability improve blind prediction", "Reading": "Not supported", "Evidence": f"Availability-gated RMSE {selected_models.loc['availability_gated','rmse']:.3f} is worse than Time-history {selected_models.loc['time_history','rmse']:.3f}."},
        {"order": 4, "Claim": "Availability gating repairs the blind wave shape", "Reading": "Mixed but frozen gate fails", "Evidence": "Amplitude recovery improves, but aggregate shape correlation falls and the full three-part criterion fails."},
        {"order": 5, "Claim": "Known future input schedule explains much of the parent outline", "Reading": "Strong descriptive result", "Evidence": f"Specified-schedule parent RMSE {selected_models.loc['schedule_parent','rmse']:.3f}; adding legacy/gating worsens it to {selected_models.loc['schedule_gated','rmse']:.3f}."},
        {"order": 6, "Claim": "The schedule-conditioned model predicts unknown intervention timing", "Reading": "Not tested", "Evidence": "Future command descriptors are supplied as scenario inputs."},
        {"order": 7, "Claim": "Parent legacy is a physical independent Phase B measurement", "Reading": "Not established", "Evidence": "It is reconstructed from parent coherence and control-adjusted shortfall."},
    ])

    sources = [
        {"id": "protocol", "label": "T474 frozen protocol and chart contract", "path": f"{HERE}/FROZEN_PROTOCOL_T474.md", "query": {"language": "markdown", "description": "Coefficient-free gain test, parent-history estimator, schedule boundary, shape audit and support rules frozen for T474.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL_T474.md", "CHART_CONTRACT.md", "DESIGN.md"]}},
        {"id": "bosch", "label": "Bosch Engine Datasets — gengine1", "url": "https://github.com/boschresearch/Bosch-Engine-Datasets", "query": {"language": "files", "description": "Real controlled gasoline-engine bench trajectories sampled at 10 Hz with source-authored development/test roles.", "executed_at": generated, "tables_used": ["gengine1/*.csv", "README.md"]}},
        {"id": "results", "label": "T474 computed results", "path": f"{HERE}/results/T474_RESULT.json", "query": {"language": "python", "description": "Octave-gain selection, parent legacy/availability construction, blind and schedule-conditioned holdout forecasts, shape diagnostics and controls.", "executed_at": generated, "tables_used": ["T474_RESULT.json", "T474_MODEL_METRICS.csv", "T474_SHAPE_SUMMARY.csv", "T474_PHASE_BUDGET.csv"]}},
        {"id": "validation", "label": "T474 independent validation", "path": f"{HERE}/results/T474_VALIDATION.json", "query": {"language": "python", "description": "Standalone raw-source, causal-horizon, budget, metric, bootstrap, shape, control and status audit.", "executed_at": generated, "tables_used": ["T474_VALIDATION.json", "T474_VALIDATION_CHECKS.csv"]}},
        {"id": "theory", "label": "ARA Time-facing working theory", "path": "ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md", "query": {"language": "markdown", "description": "Working child-to-parent octave, inherited-phase, availability, RRDD and Time-facing hypotheses under test.", "executed_at": generated, "tables_used": ["ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md"]}},
    ]

    cards = [
        {"id": "events", "description": "Frozen eligible fuel-interruption episodes across development and holdout identities.", "dataset": "headline", "sourceId": "bosch", "metrics": [{"label": "Eligible events", "field": "events", "format": "number"}]},
        {"id": "horizon", "description": "Inherited from the audited four-child-cycle T473B scale.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Parent horizon", "field": "parent_horizon", "format": "number", "suffix": " s"}]},
        {"id": "gain", "description": "Coefficient-free development selection; the proposed 1/2 did not win.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Selected octave gain", "field": "selected_gain", "format": "number"}]},
        {"id": "rho", "description": "Development-selected retained legacy fraction per child cycle.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Selected retention", "field": "selected_rho", "format": "percent"}]},
        {"id": "time", "description": "Best blind internal-history model at 11.6 s.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Time-history RMSE", "field": "time_rmse", "format": "number"}]},
        {"id": "gated", "description": "Blind child + parent-legacy availability interaction.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Gated RMSE", "field": "gated_rmse", "format": "number"}]},
        {"id": "schedule", "description": "Conditional forecast when the future external fuel program is supplied.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Specified-schedule RMSE", "field": "schedule_rmse", "format": "number"}]},
        {"id": "validation", "description": "Independent raw-source, calculation, geometry and status checks.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Validation", "field": "validation_passed", "format": "number", "suffix": "/26"}]},
    ]

    charts = [
        chart("child_phase", "Child mixture and assimilated offer through the event cycle", "line", "Holdout medians on the frozen 4w_C history; phase 0–1 is fuel interruption and 1–2 is restoration.", "child_phase", "results", ("phase", "quantitative", "Normalized event phase"), ("median", "quantitative", "ARA coordinate / contribution"), ("channel", "nominal", "Child construction"), "trend"),
        chart("parent_budget", "Parent A, visible legacy B and remaining availability", "line", "The three coordinates close to the 0–2 parent budget at every saved row; medians are shown without event-specific rescaling.", "parent_budget", "results", ("phase", "quantitative", "Normalized event phase"), ("median", "quantitative", "Median parent allocation"), ("channel", "nominal", "Parent budget component"), "trend"),
        chart("overflow", "Legacy occupancy excluded by the parent cap", "line", "Overflow records estimated legacy that could not coexist with current Parent A; it is not relabelled as availability or hidden Time.", "overflow_phase", "results", ("phase", "quantitative", "Normalized event phase"), ("median", "quantitative", "Median overflow"), None, "trend"),
        chart("development_gain", "Development fixed-gain comparison at selected retention", "bar", f"Stable-command origins at 4w_C and {selected_rho_label}; lower median trajectory RMSE is better.", "selection_at_rho", "results", ("gain_label", "nominal", "Fixed child-to-parent gain"), ("median_trajectory_rmse", "quantitative", "Median trajectory RMSE")),
        chart("development_grid", "All frozen gain and retention candidates", "bar", "Twelve coefficient-free candidates were scored on the same development subset; the apparent differences are small.", "selection_primary", "results", ("rho_label", "nominal", "Legacy retention per child cycle"), ("median_trajectory_rmse", "quantitative", "Median trajectory RMSE"), ("gain_label", "nominal", "Fixed gain")),
        chart("structural_holdout", "Fixed-gain transfer on stable-command holdout origins", "bar", "Only three holdout trajectories contribute; g=1 remains lowest error, but its advantage over g=1/2 is about 0.001 RMSE.", "structural_primary", "results", ("gain_label", "nominal", "Fixed child-to-parent gain"), ("rmse", "quantitative", "Holdout RMSE")),
        chart("structural_sensitivity", "Fixed-gain sensitivity across scale and command subsets", "bar", "The prespecified 2w_C sensitivity and all-origin views show how the coefficient-free result changes with forecast depth and external transitions.", "structural_sensitivity", "results", ("scale_subset", "nominal", "Scale and origin subset"), ("rmse", "quantitative", "Holdout RMSE"), ("gain_label", "nominal", "Fixed gain")),
        chart("blind_models", "Blind internal forecast ladder at the parent horizon", "bar", "Time-history remains best; adding the proposed legacy and availability interaction does not improve the untouched continuous forecast.", "blind_models", "results", ("series", "nominal", "Forecast model"), ("rmse", "quantitative", "Holdout RMSE")),
        chart("schedule_models", "Forecasts conditioned on the specified future fuel program", "bar", "The external program supplies the dominant improvement; adding child/legacy or gating terms slightly worsens the schedule + parent baseline.", "schedule_models", "results", ("series", "nominal", "Forecast model"), ("rmse", "quantitative", "Holdout RMSE")),
        chart("blind_shape", "Blind parent-wave outline", "line", "Availability gating restores some amplitude but loses aggregate shape correlation relative to Time-history.", "blind_curves", "results", ("phase", "quantitative", "Normalized target phase"), ("median", "quantitative", "Median future Parent A"), ("display_series", "nominal", "Observed / forecast"), "trend"),
        chart("schedule_shape", "Parent-wave outline under the specified future input schedule", "line", "Both schedule-conditioned paths recover much more of the outline; the simpler schedule + parent model is marginally more shape-correlated than the gated version.", "schedule_curves", "results", ("phase", "quantitative", "Normalized target phase"), ("median", "quantitative", "Median future Parent A"), ("display_series", "nominal", "Observed / forecast"), "trend"),
        chart("shape_audit", "Shape, amplitude and turning diagnostics", "bar", "All scores share a 0–1 reading; amplitude ratio is closest to correct at 1. The blind gated model improves amplitude but not the complete criterion.", "shape_long", "results", ("series", "nominal", "Forecast model"), ("score", "quantitative", "Score / ratio"), ("metric", "nominal", "Geometry diagnostic")),
        chart("legacy_interaction", "Observed future change within matched child-offer and parent-state cells", "scatter", f"Each point retains its parent-state cell. The weighted higher-minus-lower legacy difference is {result['legacy_interaction']['weighted_difference']:.3f} future Parent-A units across {result['legacy_interaction']['cells']} qualifying cells.", "interaction_plot", "results", ("child_offer", "quantitative", "Mean child offer in matched cell"), ("future_change", "quantitative", "Mean future Parent-A change"), ("legacy_series", "nominal", "Estimated legacy stratum"), "relationship"),
        chart("trajectory_gains", "Forecast gain by untouched engine trajectory", "bar", "Positive favours the gated model; negative favours its comparator. Identity variation is large in both blind and schedule-conditioned comparisons.", "trajectory_gains", "results", ("trajectory", "nominal", "Holdout trajectory"), ("rmse_gain", "quantitative", "Comparator RMSE − gated RMSE"), ("comparison", "nominal", "Comparison")),
        chart("predicted_actual", "Predicted versus observed future Parent A", "scatter", "The schedule-conditioned cloud is tighter; the richer availability model does not improve the blind gradient beyond Time-history.", "predicted_actual", "results", ("prediction", "quantitative", "Predicted future Parent A"), ("future_parent_coherence", "quantitative", "Observed future Parent A"), ("series", "nominal", "Forecast model"), "relationship"),
        chart("example_state", f"Untouched event {result['example_event']}: measured and reconstructed state", "line", "The child pair, current parent, estimated legacy, availability, offer and overflow are shown on the same real event samples.", "example_state", "results", ("relative_onset_s", "quantitative", "Seconds from interruption onset"), ("value", "quantitative", "ARA coordinate / contribution"), ("series", "nominal", "State component"), "trend"),
        chart("example_forecast", f"Untouched event {result['example_event']}: 11.6 s forecasts", "line", "Each point is plotted at the future it predicts; schedule-conditioned lines are scenarios with the later input program supplied.", "example_forecast", "results", ("target_relative_onset_s", "quantitative", "Future time from interruption onset (s)"), ("prediction", "quantitative", "Future Parent A"), ("series", "nominal", "Observed / forecast"), "trend"),
        chart("chronology_shift", "Correct legacy chronology versus within-event circular shifts", "bar", f"Correct alignment improves additive RMSE by {observed_shift:.4f}, but the shift control is borderline rather than decisive (p={result['chronology_shift']['p']:.3f}).", "shift_hist", "results", ("rmse_gain", "quantitative", "Additive RMSE − gated RMSE"), ("count", "quantitative", "Shift replicates / aligned marker"), ("series", "nominal", "Alignment"), "distribution"),
    ]

    tables = [
        table("address", "Exact relational address", "What is measured, constructed, conditioned on and still missing.", "address", "protocol", "order", [{"field": "order", "label": "Order", "format": "number"}, {"field": "Layer", "label": "ARA layer"}, {"field": "Physical reading", "label": "Physical reading"}, {"field": "Coordinate", "label": "Coordinate"}, {"field": "Boundary", "label": "Claim boundary"}]),
        table("candidate_grid", "Complete development gain-retention grid", "Primary 4w_C stable-command selector; three development trajectories contribute.", "selection_primary", "results", "median_trajectory_rmse", [{"field": "gain", "label": "Gain", "format": "number"}, {"field": "rho_cycle", "label": "Retention per child cycle", "format": "percent"}, {"field": "rows", "label": "Rows", "format": "number"}, {"field": "trajectories", "label": "Trajectories", "format": "number"}, {"field": "median_trajectory_rmse", "label": "Median identity RMSE", "format": "number"}, {"field": "pooled_rmse", "label": "Pooled RMSE", "format": "number"}]),
        table("model_metrics", "Complete holdout forecast ladder", "Continuous future Parent A at 11.6 s; lower RMSE is better.", "holdout_models", "results", "rmse", [{"field": "series", "label": "Model"}, {"field": "rows", "label": "Rows", "format": "number"}, {"field": "trajectories", "label": "Trajectories", "format": "number"}, {"field": "median_trajectory_rmse", "label": "Median identity RMSE", "format": "number"}, {"field": "rmse", "label": "Pooled RMSE", "format": "number"}, {"field": "mae", "label": "MAE", "format": "number"}, {"field": "r2", "label": "R²", "format": "number"}]),
        table("bootstrap", "Identity-bootstrap comparisons", "Positive intervals favour the focal model; source trajectory is the resampling unit.", "bootstrap_table", "results", "observed", [{"field": "Test", "label": "Test"}, {"field": "Focal", "label": "Focal"}, {"field": "Comparator", "label": "Comparator"}, {"field": "Subset", "label": "Subset"}, {"field": "observed", "label": "RMSE improvement", "format": "number"}, {"field": "ci_low", "label": "95% low", "format": "number"}, {"field": "ci_high", "label": "95% high", "format": "number"}, {"field": "positive_fraction", "label": "Positive bootstrap fraction", "format": "percent"}], direction="desc"),
        table("shape", "Geometry and landmark audit", "No event-specific shifting, stretching or amplitude rescaling.", "shape_models", "results", "aggregate_shape_correlation", [{"field": "series", "label": "Model"}, {"field": "aggregate_shape_correlation", "label": "Aggregate shape corr.", "format": "number"}, {"field": "aggregate_amplitude_ratio", "label": "Amplitude ratio", "format": "number"}, {"field": "mean_turning_agreement", "label": "Turning agreement", "format": "percent"}, {"field": "matched_landmark_events", "label": "Matched landmarks", "format": "number"}, {"field": "landmark_mae_s", "label": "Landmark MAE (s)", "format": "number"}], direction="desc"),
        table("evidence", "Evidence ladder", "Construction, transfer, scenario conditioning and physical claims remain separate.", "evidence", "protocol", "order", [{"field": "order", "label": "Order", "format": "number"}, {"field": "Claim", "label": "Claim"}, {"field": "Reading", "label": "Reading"}, {"field": "Evidence", "label": "Evidence"}]),
        table("validation", "Independent validation ledger", "Twenty-six checks reconcile the raw source, causal construction, cap, metrics, uncertainty, shape and status.", "checks", "validation", "group", [{"field": "group", "label": "Group"}, {"field": "check", "label": "Check"}, {"field": "passed", "label": "Passed"}, {"field": "observed", "label": "Observed"}, {"field": "expected", "label": "Expected"}, {"field": "note", "label": "Note"}]),
    ]

    title = "T474 — Octave Scaling, Parent Legacy and Availability-Gated Transfer"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": f"## Technical answer\n\n**This construction does not validate the proposed `2:1` octave ratio or the inherited-availability predictor.** Development selects `{selected_gain_label}`, not `g=1/2`; on stable-command holdout origins its RMSE is `{headline.gain_one_rmse.iloc[0]:.3f}` versus `{headline.gain_half_rmse.iloc[0]:.3f}` for `g=1/2`, a difference of less than `0.001`. The blind availability-gated model is worse than transferred Time-history (`{selected_models.loc['availability_gated','rmse']:.3f}` vs `{selected_models.loc['time_history','rmse']:.3f}`). The strong forecast result comes from supplying the future external fuel program: schedule + current parent reaches RMSE `{selected_models.loc['schedule_parent','rmse']:.3f}`, and legacy/gating does not improve it. The parent-budget geometry is internally consistent and the legacy estimator has descriptive structure, but the predictive theory is not supported in this form."},
        {"id": "metric_strip", "type": "metric-strip", "cardIds": ["events", "horizon", "gain", "rho", "time", "gated", "schedule", "validation"]},
        {"id": "address_text", "type": "markdown", "sourceId": "protocol", "body": "## What this test actually measured\n\nThe measured parent is combustion–exhaust coherence inside a controlled engine bench. The slow thermal child and fast gas-state child are mapped onto separate 0–2 coordinates. Parent Phase B is **estimated** from the parent's own prior loading and control-adjusted shortfall; it is not an independent sensor. Future fuel-program descriptors appear only in explicitly schedule-conditioned scenarios."},
        {"id": "address_table", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "child_text", "type": "markdown", "sourceId": "results", "body": "## The child pair produces a small matched offer\n\nA and B first form a balanced core. Unmatched motion then reduces the offer, and receiver quality plus parent availability reduce it again before assimilation. The median assimilated term is tiny compared with the parent coordinate; that is why changing the fixed octave gain moves forecast error only slightly."},
        {"id": "child_chart", "type": "chart", "chartId": "child_phase", "layout": "full"},
        {"id": "budget_text", "type": "markdown", "sourceId": "results", "body": "## The parent cap closes, but closure is a bookkeeping success\n\nCurrent Parent A, visible legacy B and availability sum to 2 after excess legacy is moved into an explicit overflow channel. This fixes the logical error in `2−child mixture`, but it does not independently validate the physical identity of Parent B."},
        {"id": "budget_chart", "type": "chart", "chartId": "parent_budget", "layout": "full"},
        {"id": "overflow_text", "type": "markdown", "sourceId": "results", "body": "## Overflow keeps saturation separate from hidden capacity\n\nWhen the retained historical estimate cannot fit beside current Parent A, the excess is recorded rather than silently becoming Time, availability or new Connection. The median remains near zero, so saturation is local rather than the dominant holdout state."},
        {"id": "overflow_chart", "type": "chart", "chartId": "overflow", "layout": "full"},
        {"id": "selection_text", "type": "markdown", "sourceId": "results", "body": f"## The exact `1/2` octave rule does not survive its coefficient-free test\n\nThe fixed forecast is deliberately unable to learn a coefficient that would absorb the candidate gain. On development, `{selected_gain_label}` with `{selected_rho_label}` ranks first. The complete grid shows that all candidates are close, and only three stable-command development trajectories contribute, so the result rejects exact `1/2` here without establishing `g=1` as universal."},
        {"id": "development_gain_chart", "type": "chart", "chartId": "development_gain", "layout": "full"},
        {"id": "development_grid_chart", "type": "chart", "chartId": "development_grid", "layout": "full"},
        {"id": "candidate_table_block", "type": "table", "tableId": "candidate_grid", "layout": "full"},
        {"id": "structural_text", "type": "markdown", "sourceId": "results", "body": "## The development choice transfers, but with negligible practical separation\n\nAt the primary 4w_C horizon on stable-command holdout origins, `g=1` remains slightly lower-error than `g=1/2` and `g=1/4`. Identity bootstraps keep the sign, yet the absolute advantage is below 0.002 RMSE and only three holdout trajectories contribute. This is a clean negative result for exact 2:1, not a strong new scale constant."},
        {"id": "structural_holdout_chart", "type": "chart", "chartId": "structural_holdout", "layout": "full"},
        {"id": "sensitivity_text", "type": "markdown", "sourceId": "results", "body": "## Scale and external transitions change the fixed forecast much more than the gain\n\nThe 2w_C sensitivity, all-origin view and stable-command view separate forecast-depth effects from octave-gain effects. Their spacing is much larger than the small differences among the three gain candidates."},
        {"id": "sensitivity_chart", "type": "chart", "chartId": "structural_sensitivity", "layout": "full"},
        {"id": "blind_text", "type": "markdown", "sourceId": "results", "body": f"## Parent legacy does not improve blind internal prediction\n\nTime-history remains the best blind internal model at RMSE `{selected_models.loc['time_history','rmse']:.3f}`. The availability-gated model reaches `{selected_models.loc['availability_gated','rmse']:.3f}`. It improves the ungated additive model by only `{selected_models.loc['additive','rmse'] - selected_models.loc['availability_gated','rmse']:.4f}` RMSE, and the identity-bootstrap interval crosses zero."},
        {"id": "blind_chart", "type": "chart", "chartId": "blind_models", "layout": "full"},
        {"id": "schedule_text", "type": "markdown", "sourceId": "results", "body": f"## The specified external schedule explains the largest recoverable improvement\n\nSupplying the future fuel program lowers RMSE to `{selected_models.loc['schedule_parent','rmse']:.3f}`. Adding child and legacy features raises it to `{selected_models.loc['schedule_additive','rmse']:.3f}`, and availability gating raises it again to `{selected_models.loc['schedule_gated','rmse']:.3f}`. This is a conditional response forecast, not prediction of the command itself."},
        {"id": "schedule_chart", "type": "chart", "chartId": "schedule_models", "layout": "full"},
        {"id": "blind_shape_text", "type": "markdown", "sourceId": "results", "body": f"## Blind gating restores amplitude but bends the wrong way\n\nTime-history captures `43%` of the aggregate amplitude with shape correlation `{shape.set_index('model').loc['time_history','aggregate_shape_correlation']:.3f}`. Gating lifts amplitude capture to `{shape.set_index('model').loc['availability_gated','aggregate_amplitude_ratio']:.3f}`, but correlation falls to `{shape.set_index('model').loc['availability_gated','aggregate_shape_correlation']:.3f}`. That is why the visual can look stronger while the complete shape rule still fails."},
        {"id": "blind_shape_chart", "type": "chart", "chartId": "blind_shape", "layout": "full"},
        {"id": "schedule_shape_text", "type": "markdown", "sourceId": "results", "body": "## The schedule recovers the parent outline without needing the legacy gate\n\nThe schedule + parent curve reaches aggregate correlation 0.664 and amplitude ratio 0.763. The schedule-gated curve is similar but marginally worse in correlation. Most of the visually recovered outline therefore belongs to the known external intervention geometry."},
        {"id": "schedule_shape_chart", "type": "chart", "chartId": "schedule_shape", "layout": "full"},
        {"id": "shape_audit_text", "type": "markdown", "sourceId": "results", "body": "## Shape, amplitude and local turning are distinct tests\n\nNo holdout event is shifted or rescaled. The audit preserves the exact tension: blind gating improves amplitude and local turning but worsens the aggregate curve; schedule conditioning improves all three more substantially. A single RMSE or a single attractive curve would hide that distinction."},
        {"id": "shape_audit_chart", "type": "chart", "chartId": "shape_audit", "layout": "full"},
        {"id": "shape_table_block", "type": "table", "tableId": "shape", "layout": "full"},
        {"id": "interaction_text", "type": "markdown", "sourceId": "results", "body": f"## Estimated legacy is associated with a different response, but not a better predictor\n\nWithin matched child-offer and current-parent bins, the weighted higher-minus-lower legacy difference is `{result['legacy_interaction']['weighted_difference']:.3f}` future Parent-A units across `{result['legacy_interaction']['cells']}` qualifying cells. The negative sign is compatible with occupancy constraining assimilation, but this is descriptive and does not overcome the failed holdout model comparison."},
        {"id": "interaction_chart", "type": "chart", "chartId": "legacy_interaction", "layout": "full"},
        {"id": "identity_text", "type": "markdown", "sourceId": "results", "body": "## Identity-level variation prevents a pooled-score shortcut\n\nSome untouched engine trajectories favour gating while others favour the comparator. The same heterogeneity appears after schedule conditioning, which is why trajectory—not forecast row—is the bootstrap unit."},
        {"id": "trajectory_chart", "type": "chart", "chartId": "trajectory_gains", "layout": "full"},
        {"id": "cloud_text", "type": "markdown", "sourceId": "results", "body": "## The point cloud confirms what the phase curves show\n\nThe schedule-conditioned predictions follow the observed future-parent gradient more tightly. The blind availability cloud remains broad and does not improve on the Time-history relationship."},
        {"id": "cloud_chart", "type": "chart", "chartId": "predicted_actual", "layout": "full"},
        {"id": "example_state_text", "type": "markdown", "sourceId": "results", "body": f"## One untouched event keeps the construction visible\n\nEvent `{result['example_event']}` shows the measured children and parent alongside the derived legacy, availability, offer and overflow. The derived coordinates follow the event but should not be mistaken for additional sensors."},
        {"id": "example_state_chart_block", "type": "chart", "chartId": "example_state", "layout": "full"},
        {"id": "example_forecast_text", "type": "markdown", "sourceId": "results", "body": "## The same event separates blind prediction from a specified-input scenario\n\nForecast points are plotted where their targets occur. The schedule-conditioned curves use later command descriptors supplied as scenario inputs; the blind curves do not."},
        {"id": "example_forecast_chart_block", "type": "chart", "chartId": "example_forecast", "layout": "full"},
        {"id": "chronology_text", "type": "markdown", "sourceId": "results", "body": f"## Chronology is suggestive but not decisive\n\nCorrect legacy alignment improves the additive model by `{observed_shift:.4f}` RMSE. Within-event circular shifts produce a borderline `p={result['chronology_shift']['p']:.3f}` rather than a decisive separation, consistent with the weak flexible-model improvement."},
        {"id": "chronology_chart", "type": "chart", "chartId": "chronology_shift", "layout": "full"},
        {"id": "bootstrap_text", "type": "markdown", "sourceId": "results", "body": "## The frozen decisions survive independent uncertainty accounting\n\nThe exact fixed-gain comparison and flexible information comparison are kept separate. Positive structural intervals favour selected `g=1` over the smaller gains, but flexible availability intervals cross zero or point against gating versus Time-history."},
        {"id": "bootstrap_table_block", "type": "table", "tableId": "bootstrap", "layout": "full"},
        {"id": "metrics_table_text", "type": "markdown", "sourceId": "results", "body": "## Full forecast ledger\n\nThe table preserves pooled and identity-equalised errors so the best aggregate model cannot hide a small number of poorly transferred identities."},
        {"id": "metrics_table_block", "type": "table", "tableId": "model_metrics", "layout": "full"},
        {"id": "evidence_text", "type": "markdown", "sourceId": "protocol", "body": "## What T474 changes in the theory\n\nThe important correction is negative but precise: scale conversion cannot be assumed to be `1/2`, and a Parent-B estimator derived from the same parent response is too redundant to improve prediction. The strong scheduled result says that the child/parent geometry is responding to the intervention as expected; it does not isolate an internal Time equation."},
        {"id": "evidence_table_block", "type": "table", "tableId": "evidence", "layout": "full"},
        {"id": "limitations", "type": "markdown", "sourceId": "validation", "body": "## Limitations and robustness\n\n- Only three development and three holdout trajectories contribute to the primary stable-command fixed-gain comparison.\n- Parent Phase B is a causal historical estimator from Parent A and its expected ridge, not an independently measured phase.\n- The matched child offer is very small after directional-efficiency and availability gates, so gain candidates are weakly separated.\n- Schedule-conditioned models consume future external-control descriptors and answer a specified-scenario question only.\n- The source lacks dynamic torque, power and terminal failure, so functional health beyond combustion–exhaust coherence remains untested."},
        {"id": "validation_text", "type": "markdown", "sourceId": "validation", "body": "## Independent audit\n\nA standalone validator rebuilds event eligibility from all 33 raw trajectories, verifies the 116-sample causal horizon, exact parent cap, coefficient-free selection, every holdout RMSE, bootstrap interval, shape score, chronology control and frozen status. All 26/26 checks pass."},
        {"id": "validation_table_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next", "type": "markdown", "body": "## Recommended next test\n\nDo not tune another legacy recurrence on this same parent signal. The decisive next source needs an **independent parent-receiver or realised-function channel** measured across the same cycles—such as delivered torque/power, pressure work or another direct capture/retention output—so Parent B/availability is not reconstructed from the outcome it is meant to predict. Freeze `g∈{1,1/2,1/4}` again, condition on the known external input program, and ask whether independently measured receiver state improves future function beyond schedule + current parent."},
        {"id": "questions", "type": "markdown", "body": "## Further questions\n\n- Does the octave gain become identifiable when the child offer is measured in a channel with substantial parent-scale participation?\n- Which independent sensor best measures receiver capture rather than parent displacement?\n- Does legacy occupancy predict function after schedule, current parent and ordinary controls are held fixed?\n- Can the same frozen gain transfer to a second engine or another maintained identity?"},
    ]

    datasets = {
        "headline": records(headline), "address": records(address),
        "child_phase": records(child_phase), "parent_budget": records(parent_budget),
        "overflow_phase": records(overflow_phase), "selection_primary": records(selection_primary),
        "selection_at_rho": records(selection_at_rho), "structural_primary": records(structural_primary),
        "structural_sensitivity": records(structural_sensitivity), "blind_models": records(blind_models),
        "schedule_models": records(schedule_models), "holdout_models": records(holdout_models),
        "blind_curves": records(blind_curves), "schedule_curves": records(schedule_curves),
        "shape_models": records(shape_models), "shape_long": records(shape_long),
        "interaction_plot": records(interaction_plot), "trajectory_gains": records(trajectory_gains),
        "predicted_actual": records(sampled), "example_state": records(example_state),
        "example_forecast": records(example_forecast), "shift_hist": records(shift_hist),
        "bootstrap_table": records(bootstrap_table), "evidence": records(evidence), "checks": records(checks),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1, "surface": "report", "title": title,
        "description": "Visual-first technical test of fixed octave gains, inherited parent phase, availability-gated child assimilation and schedule-conditioned parent prediction in real engine-bench data.",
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
