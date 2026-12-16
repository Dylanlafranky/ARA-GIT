"""Build the self-contained, geometry-first T471 technical report."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
HERE = "analysis/irrationality_di_ara/T471_engine_interruption_time_pyramid"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T471 bounded report dataset",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete bounded {dataset} dataset embedded in this report.",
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
        "id": chart_id, "title": title, "type": chart_type, "intent": intent,
        "subtitle": subtitle, "dataset": dataset, "sourceId": source_id,
        "encodings": enc, "layout": "full",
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


def long_quantile(frame: pd.DataFrame, population: str, channels: list[str], lo=-5, hi=10) -> pd.DataFrame:
    out = frame[
        frame.population.eq(population)
        & frame.channel.isin(channels)
        & frame.relative_s.between(lo, hi)
    ][["relative_s", "channel", "median"]].copy()
    out["series"] = out.channel
    return out


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T471_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T471_VALIDATION.json").read_text(encoding="utf-8"))
    profile = pd.read_csv(RESULTS / "T471_SOURCE_PROFILE.csv")
    events = pd.read_csv(RESULTS / "T471_EVENTS.csv")
    event_metrics = pd.read_csv(RESULTS / "T471_EVENT_METRICS.csv")
    onset = pd.read_csv(RESULTS / "T471_ONSET_ENVELOPE.csv")
    release = pd.read_csv(RESULTS / "T471_RELEASE_ENVELOPE.csv")
    phase = pd.read_csv(RESULTS / "T471_PHASE_ENVELOPE.csv")
    examples = pd.read_csv(RESULTS / "T471_RAW_EXAMPLES.csv")
    latencies = pd.read_csv(RESULTS / "T471_LATENCY_SUMMARY.csv")
    models = pd.read_csv(RESULTS / "T471_MODEL_METRICS.csv")
    shift = pd.read_csv(RESULTS / "T471_SHIFT_NULL.csv")
    matched = pd.read_csv(RESULTS / "T471_MATCHED_PSEUDO_ENVELOPE.csv")
    liu = pd.read_csv(RESULTS / "T471_LIU_WINDOW.csv")
    liu_summary = pd.read_csv(RESULTS / "T471_LIU_SUMMARY.csv")
    epa = pd.read_csv(RESULTS / "T471_EPA_CROSSWALK.csv")
    checks = pd.read_csv(RESULTS / "T471_VALIDATION_CHECKS.csv")

    headline = pd.DataFrame([{
        "trajectories": result["source"]["bosch_trajectories"],
        "events": result["source"]["eligible_events"],
        "holdout_events": result["source"]["holdout_events"],
        "loss": result["geometry"]["median_interruption_loss_holdout"],
        "support": result["geometry"]["median_restoration_support_holdout"],
        "closure": result["geometry"]["holdout_closure_rate"],
        "reconstruction_ap": result["reconstruction"]["combined"]["average_precision"],
        "forecast_ap": result["forecast"]["combined"]["average_precision"],
        "validation": validation["passed"],
    }])

    address = pd.DataFrame([
        {"order": 1, "ARA layer": "Containing apparatus", "Physical identity": "Controlled gasoline-engine bench", "Measured by": "Drive-cycle trajectories", "Boundary": "Not assigned the parent coordinate"},
        {"order": 2, "ARA layer": "Parent", "Physical identity": "Active combustion–exhaust subsystem", "Measured by": "Fast gas + slow thermal coherence", "Boundary": "Not the whole engine"},
        {"order": 3, "ARA layer": "Input child", "Physical identity": "Fuel available → cutoff → restored", "Measured by": "Controller fuel-cutoff command", "Boundary": "No physical mass-flow units"},
        {"order": 4, "ARA layer": "Fast grandchildren", "Physical identity": "CO2 and exhaust O2", "Measured by": "Control-adjusted residuals", "Boundary": "O2 is exhaust, not intake oxygen"},
        {"order": 5, "ARA layer": "Slow grandchildren", "Physical identity": "Exhaust and catalyst thermal retention", "Measured by": "Control-adjusted temperature residuals", "Boundary": "Oil is absent"},
        {"order": 6, "ARA layer": "Current Connection", "Physical identity": "Fast/slow geometric composite", "Measured by": "C_A on a development-frozen 0–2 scale", "Boundary": "Relative coordinate"},
        {"order": 7, "ARA layer": "Historical relation", "Physical identity": "Ordered fuel/fast/slow route", "Measured by": "R_AB = path length − displacement", "Boundary": "Recorder, not Time itself"},
        {"order": 8, "ARA layer": "Inferred Time-facing share", "Physical identity": "Unallocated complement", "Measured by": "T_B = 2 − C_A", "Boundary": "Accounting identity, not independent observation"},
    ])

    source_summary = profile.groupby(["source", "split"], dropna=False).agg(
        items=("item", "count"), rows=("rows", "sum"), events=("eligible_events", "sum")
    ).reset_index()
    source_summary["events"] = source_summary.events.fillna(0)

    typical = examples[examples.event_id.eq("E075")].copy()
    controls = typical[typical.channel.isin(["speed", "load", "lambda", "ignition"])].copy()
    controls["series"] = controls.channel
    raw_outputs = typical[typical.channel.isin(["co2", "o2", "temp_exhaust", "temp_catalyst"])].copy()
    raw_outputs["series"] = raw_outputs.channel
    command = typical[typical.channel.eq("fuel_cutoff")].copy()
    command["series"] = "fuel-cutoff command"

    onset_raw = long_quantile(onset, "holdout", ["co2", "o2", "temp_exhaust", "temp_catalyst"], -2, 5)
    onset_ara = long_quantile(onset, "holdout", ["c_fast", "c_slow", "c_a", "t_b"], -2, 5)
    release_raw = long_quantile(release, "holdout", ["co2", "o2", "temp_exhaust", "temp_catalyst"], -2, 10)
    release_ara = long_quantile(release, "holdout", ["c_fast", "c_slow", "c_a", "t_b"], -2, 10)

    latency_plot = latencies[
        latencies.split.eq("holdout")
        & latencies.channel.isin(["co", "co2", "hc", "o2", "particle_number", "temp_exhaust", "temp_catalyst"])
    ].dropna(subset=["median_s"]).copy()
    latency_plot["series"] = latency_plot.metric.map({"onset_latency_s": "response after cutoff", "release_recovery_latency_s": "recovery after restoration"})

    phase_threads = phase[phase.channel.isin(["f_a", "c_fast", "c_slow", "c_a", "t_b"])][["phase", "channel", "median"]].copy()
    phase_threads["series"] = phase_threads.channel
    phase_wide = phase.pivot(index="phase", columns="channel", values="median").reset_index()
    phase_wide["stage"] = np.select([phase_wide.phase < 0, phase_wide.phase <= 1], ["pre-cut", "cutoff"], default="restoration")
    ara_plane = phase_wide[["phase", "c_fast", "c_slow", "stage"]].copy()
    history_plane = phase_wide[["phase", "r_ab_display", "c_a", "stage"]].copy()

    closure = event_metrics.copy()
    closure["series"] = np.where(closure.closed_within_10pct.astype(bool), "closed within 10%", "retained non-closure")
    closure["residual_fraction"] = closure.persistent_residual / closure.pre_c_a.clip(lower=1e-9)

    model_ap = models[models.population.eq("holdout")][["task", "model", "prevalence", "average_precision"]].copy()
    model_ap["task_label"] = model_ap.task.map({"current_cutoff_reconstruction": "current interruption", "onset_within_next_1s": "onset within next 1 s"})
    model_ap["series"] = model_ap.model

    shifted = shift[shift.replicate.ne(0)].average_precision.to_numpy(float)
    counts, edges = np.histogram(shifted, bins=20)
    shift_hist = pd.DataFrame({"average_precision": (edges[:-1] + edges[1:]) / 2, "count": counts, "series": "circular-shift null"})
    shift_hist = pd.concat([shift_hist, pd.DataFrame({"average_precision": [result["shift_null"]["observed_ap"]], "count": [max(counts)], "series": ["observed holdout AP"]})], ignore_index=True)

    matched_ca = matched[
        matched.split.eq("holdout") & matched.channel.eq("c_a") & matched.relative_s.between(-2, 5)
    ][["kind", "relative_s", "median"]].copy()
    matched_ca["series"] = matched_ca.kind.map({"true_cutoff": "true cutoff", "matched_noncutoff": "matched non-cutoff"})

    liu_air = liu[
        liu.channel.isin(["air_mass_flow", "intake_manifold_pressure"])
        & liu.relative_to_onset_s.between(-20, 40)
    ][["fault", "relative_to_onset_s", "channel", "delta", "unit"]].copy()
    liu_air["series"] = liu_air.fault + " · " + liu_air.channel
    liu_flow = liu_air[liu_air.channel.eq("air_mass_flow")].copy()
    liu_pressure = liu_air[liu_air.channel.eq("intake_manifold_pressure")].copy()

    epa_plot = epa[["Speed", "Torque", "Fuel Meter Flow", "Oil Sump Temp"]].dropna().copy()
    epa_plot["speed_band"] = pd.cut(epa_plot.Speed, bins=[0, 1500, 2500, 4000, np.inf], labels=["≤1500 rpm", "1501–2500 rpm", "2501–4000 rpm", ">4000 rpm"]).astype(str)

    evidence = pd.DataFrame([
        {"rung": 1, "claim": "Exact external interruption", "reading": "Observed", "evidence": "Fuel-cutoff command provides exact onset and release."},
        {"rung": 2, "claim": "Child propagation", "reading": "Supported", "evidence": "CO2/O2 holdout median response is 0.3 s; slow thermal response is heterogeneous."},
        {"rung": 3, "claim": "Restoration plus retained history", "reading": "Supported", "evidence": "Median support 0.914; only 44.3% reclose within 10% by +10 s."},
        {"rung": 4, "claim": "Current interruption reconstruction", "reading": "Supported", "evidence": "Child-only AP 0.672; combined AP 0.924 on 13 untouched trajectories."},
        {"rung": 5, "claim": "Prospective interruption prediction", "reading": "Confounded", "evidence": "Combined AP 0.112, but controls alone 0.0875 because the drive cycle schedules cuts."},
        {"rung": 6, "claim": "Full fuel–air–oil RRDD pyramid", "reading": "Not observed", "evidence": "Air transfers in LiU; oil is only a static EPA crosswalk."},
        {"rung": 7, "claim": "Universal Time field / death", "reading": "Not tested", "evidence": "T_B is inferred and the parent is a controlled subsystem."},
    ])

    sources = [
        {"id": "protocol", "label": "T471 frozen protocol", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Relational address, event eligibility, coordinates, holdouts, controls and claim boundaries frozen before outcomes.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md", "SOURCE_SELECTION.md"]}},
        {"id": "bosch", "label": "Bosch Engine Datasets — gengine1", "url": "https://github.com/boschresearch/Bosch-Engine-Datasets", "query": {"language": "files", "description": "Real gasoline-engine bench trajectories at 10 Hz with the authors' fixed development/holdout split.", "executed_at": generated, "tables_used": ["gengine1/*.csv", "README.md"]}},
        {"id": "liu", "label": "LiU-ICE benchmark", "url": "https://vehsys.gitlab-pages.liu.se/dx_benchmarks/liuice/liuice_index", "query": {"language": "files", "description": "Real engine-bench intake-manifold leak and no-fault records at 20 Hz.", "executed_at": generated, "tables_used": ["wltp_f_iml_4mm.csv", "wltp_f_iml_6mm.csv", "wltp_NF.csv", "wltp_NF_2.csv"]}},
        {"id": "epa", "label": "EPA Honda L15B7 engine benchmark", "url": "https://doi.org/10.23719/1435430", "query": {"language": "workbook", "description": "Physical-unit engine dynamometer crosswalk for fuel, torque, oil and temperatures.", "executed_at": generated, "tables_used": ["Steady State"]}},
        {"id": "results", "label": "T471 frozen outputs", "path": f"{HERE}/results/T471_RESULT.json", "query": {"language": "python", "description": "Event windows, raw children, ARA coordinates, history, models, controls and transfer summaries.", "executed_at": generated, "tables_used": ["T471_RESULT.json", "T471_EVENT_METRICS.csv", "T471_MODEL_METRICS.csv"]}},
        {"id": "validation", "label": "T471 independent validation", "path": f"{HERE}/results/T471_VALIDATION.json", "query": {"language": "python", "description": "Standalone raw-source, split, eligibility, identity and metric audit without importing the analysis module.", "executed_at": generated, "tables_used": ["T471_VALIDATION.json", "T471_VALIDATION_CHECKS.csv"]}},
    ]

    cards = [
        {"id": "events_card", "description": "Fuel-cut episodes after frozen eligibility checks.", "dataset": "headline", "sourceId": "bosch", "metrics": [{"label": "Eligible events", "field": "events", "format": "number"}]},
        {"id": "holdout_card", "description": "Events in 13 untouched trajectories.", "dataset": "headline", "sourceId": "bosch", "metrics": [{"label": "Holdout events", "field": "holdout_events", "format": "number"}]},
        {"id": "loss_card", "description": "Median pre-state minus interruption minimum on the 0–2 Connection scale.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Median interruption loss", "field": "loss", "format": "number"}]},
        {"id": "support_card", "description": "Median rebound after fuel restoration.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Median restoration support", "field": "support", "format": "number"}]},
        {"id": "closure_card", "description": "Return within 10% of the pre-cut coordinate by ten seconds.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Holdout reclosure", "field": "closure", "format": "percent"}]},
        {"id": "recon_card", "description": "Combined current-state average precision on untouched trajectories.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Reconstruction AP", "field": "reconstruction_ap", "format": "number"}]},
        {"id": "forecast_card", "description": "Combined one-second forecast AP; drive-cycle confounded.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Forecast AP", "field": "forecast_ap", "format": "number"}]},
        {"id": "validation_card", "description": "Independent checks against raw and result files.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Validation", "field": "validation", "format": "number", "suffix": "/29"}]},
    ]

    charts = [
        chart("source_profile", "Real-source coverage remains split by trajectory", "bar", "Rows are clustered within trajectories; 50 development and 70 holdout events are not 120 independent engines.", "source_summary", "bosch", ("split", "nominal", "Source role"), ("rows", "quantitative", "Recorded rows"), ("source", "nominal", "Source")),
        chart("raw_controls", "Raw operating controls around one typical holdout cutoff", "line", "E075 is a two-second interruption in trajectory 62. Source values are standardised; no ARA coordinate is present.", "controls", "bosch", ("relative_onset_s", "quantitative", "Seconds from fuel cutoff"), ("value", "quantitative", "Published standardised value"), ("series", "nominal", "Control channel"), "trend"),
        chart("raw_command", "The interruption itself is an exact external command", "line", "The high plateau marks fuel cutoff. It is not a feature inferred from the children.", "command", "bosch", ("relative_onset_s", "quantitative", "Seconds from fuel cutoff"), ("value", "quantitative", "Published standardised command"), ("series", "nominal", "Command"), "trend"),
        chart("raw_outputs", "Fast gas and slow thermal grandchildren do not move together", "line", "Same raw E075 window. Exhaust transport and stored heat create different delays and amplitudes.", "raw_outputs", "bosch", ("relative_onset_s", "quantitative", "Seconds from fuel cutoff"), ("value", "quantitative", "Published standardised output"), ("series", "nominal", "Child channel"), "trend"),
        chart("onset_raw", "Holdout median physical children after fuel cutoff", "line", "CO2/O2 change quickly; exhaust and catalyst temperatures retain their slower parent history. Values are source-standardised.", "onset_raw", "results", ("relative_s", "quantitative", "Seconds from cutoff onset"), ("median", "quantitative", "Holdout median source value"), ("series", "nominal", "Child channel"), "trend"),
        chart("onset_ara", "Constructed Connection opens after interruption", "line", "C_fast, C_slow and C_A are independently 0–2 scaled; T_B is only 2−C_A. Crossings and triangle-like overlaps are visible but unscored.", "onset_ara", "protocol", ("relative_s", "quantitative", "Seconds from cutoff onset"), ("median", "quantitative", "ARA coordinate (0–2)"), ("series", "nominal", "ARA thread"), "trend"),
        chart("release_raw", "Fuel restoration precedes physical gas recovery", "line", "The exact release is at zero. CO2 and O2 require several seconds to return toward their prior residual regime.", "release_raw", "results", ("relative_s", "quantitative", "Seconds from fuel restoration"), ("median", "quantitative", "Holdout median source value"), ("series", "nominal", "Child channel"), "trend"),
        chart("release_ara", "Reclosure is delayed and often incomplete", "line", "The median C_A rebounds, but only 44.3% of individual holdout events reclose within 10% of their own pre-cut state by +10 s.", "release_ara", "results", ("relative_s", "quantitative", "Seconds from fuel restoration"), ("median", "quantitative", "ARA coordinate (0–2)"), ("series", "nominal", "ARA thread"), "trend"),
        chart("latency", "Fast and slow children occupy different response clocks", "bar", "Medians use trajectory-cluster bootstrap intervals in the data table. Missing NOx means it never met the frozen response rule.", "latency_plot", "results", ("channel", "nominal", "Measured child"), ("median_s", "quantitative", "Median latency (s)"), ("series", "nominal", "Transition")),
        chart("phase_threads", "The whole interruption/recovery cycle exposes the branch fan", "line", "Phase −1→0 is pre-cut, 0→1 is cutoff and 1→2 is restoration. The visual triangle hunch is deliberately not scored.", "phase_threads", "results", ("phase", "quantitative", "Normalised event phase"), ("median", "quantitative", "Relative coordinate (0–2)"), ("series", "nominal", "Input / child / parent thread"), "trend"),
        chart("ara_plane", "Fast–slow Connection plane traces an open chronological path", "line", "A loop-like route appears because chemistry moves before thermal retention; it is descriptive and does not imply a universal circle.", "ara_plane", "results", ("c_fast", "quantitative", "Fast Connection C_fast (0–2)"), ("c_slow", "quantitative", "Slow Connection C_slow (0–2)"), ("stage", "nominal", "Event stage"), "relationship"),
        chart("history_plane", "Current Connection can recover while historical path remains", "line", "R_AB is display-scaled on x; C_A is current parent state on y. Reversal preserves R_AB and flips signed orientation.", "history_plane", "results", ("r_ab_display", "quantitative", "Historical R_AB display (0–2)"), ("c_a", "quantitative", "Current Connection C_A (0–2)"), ("stage", "nominal", "Event stage"), "relationship"),
        chart("closure", "Longer interruption generally opens more history, but reclosure varies", "scatter", "Each point is one event. Colour shows whether it returned within 10% by ten seconds; trajectories remain the independent holdout unit.", "closure", "results", ("duration_s", "quantitative", "Cutoff duration (s)"), ("final_r_ab", "quantitative", "Final path excess R_AB"), ("series", "nominal", "Closure status"), "relationship"),
        chart("model_ap", "Detection is strong; prospective onset is much weaker", "bar", "Average precision is shown beside prevalence in the table. Controls dominate because the laboratory drive cycle schedules fuel cuts.", "model_ap", "results", ("task_label", "nominal", "Task"), ("average_precision", "quantitative", "Average precision"), ("series", "nominal", "Feature family")),
        chart("shift_null", "Correct chronology beats circularly shifted cutoff labels", "bar", "The combined reconstruction AP is 0.924; all 200 shifted-label controls are lower (empirical p=0.00498). This tests alignment, not causation.", "shift_hist", "results", ("average_precision", "quantitative", "Average precision"), ("count", "quantitative", "Shift replicates / observed marker"), ("series", "nominal", "Chronology"), "distribution"),
        chart("matched", "Matched non-cutoff windows do not reproduce the sharp Connection collapse", "line", "Operating-control matching is descriptive and reuses available non-cutoff candidates; the untouched holdout median remains visibly different after onset.", "matched_ca", "results", ("relative_s", "quantitative", "Seconds from matched anchor"), ("median", "quantitative", "Median C_A (0–2)"), ("series", "nominal", "Window type"), "trend"),
        chart("liu_flow", "Independent air-child transfer: intake leak reduces air mass flow", "line", "Leak minus matched no-fault median at 20 Hz. The two fault sizes recur on a different real engine bench.", "liu_flow", "liu", ("relative_to_onset_s", "quantitative", "Seconds from leak onset"), ("delta", "quantitative", "Air-mass-flow difference (g/s)"), ("series", "nominal", "Leak branch"), "trend"),
        chart("liu_pressure", "The same leak opens a pressure-side child", "line", "A larger 6 mm leak produces the larger intake-manifold pressure difference. This is an alternative branch, not full loop replication.", "liu_pressure", "liu", ("relative_to_onset_s", "quantitative", "Seconds from leak onset"), ("delta", "quantitative", "Pressure difference (kPa)"), ("series", "nominal", "Leak branch"), "trend"),
        chart("epa_fuel", "EPA physical crosswalk: fuel input supports parent torque", "scatter", "190 usable steady-state points supply physical units. They anchor architecture only and contain no interruption chronology.", "epa_plot", "epa", ("Fuel Meter Flow", "quantitative", "Fuel meter flow (published units)"), ("Torque", "quantitative", "Inline torque (N·m)"), ("speed_band", "nominal", "Engine-speed band"), "relationship"),
        chart("epa_oil", "Oil temperature is a support context, not fuel itself", "scatter", "Oil-sump temperature varies with operating state and belongs to connection-quality support. T471 never inserts it into the Bosch dynamic coordinate.", "epa_plot", "epa", ("Oil Sump Temp", "quantitative", "Oil-sump temperature (°C)"), ("Torque", "quantitative", "Inline torque (N·m)"), ("speed_band", "nominal", "Engine-speed band"), "relationship"),
    ]

    tables = [
        table("address", "Exact ARA–engine address", "This table prevents apparatus, parent, child, grandchild and complement from being silently exchanged.", "address", "protocol", "order", [{"field": "order", "label": "Order", "format": "number"}, {"field": "ARA layer", "label": "ARA layer"}, {"field": "Physical identity", "label": "Physical identity"}, {"field": "Measured by", "label": "Measured by"}, {"field": "Boundary", "label": "Claim boundary"}]),
        table("source_summary", "Source coverage and independence", "Events share trajectories; sources play primary, transfer and crosswalk roles.", "source_summary", "bosch", "source", [{"field": "source", "label": "Source"}, {"field": "split", "label": "Role"}, {"field": "items", "label": "Items", "format": "number"}, {"field": "rows", "label": "Rows", "format": "number"}, {"field": "events", "label": "Eligible events", "format": "number"}]),
        table("model_table", "Holdout detection and forecast metrics", "Average precision is primary under severe class imbalance; ROC AUC and balanced accuracy are retained.", "models", "results", "task", [{"field": "task", "label": "Task"}, {"field": "model", "label": "Features"}, {"field": "prevalence", "label": "Prevalence", "format": "percent"}, {"field": "average_precision", "label": "AP", "format": "number"}, {"field": "roc_auc", "label": "ROC AUC", "format": "number"}, {"field": "balanced_accuracy", "label": "Balanced accuracy", "format": "number"}]),
        table("liu_summary", "Independent intake-leak transfer summary", "Pre/post medians are leak-minus-nominal physical differences, not ARA coordinates.", "liu_summary", "liu", "fault", [{"field": "fault", "label": "Fault"}, {"field": "channel", "label": "Channel"}, {"field": "pre_delta", "label": "Pre difference", "format": "number"}, {"field": "post_delta", "label": "Post difference", "format": "number"}, {"field": "change", "label": "Change", "format": "number"}, {"field": "unit", "label": "Unit"}]),
        table("evidence", "Evidence ladder", "Recovered geometry and unsupported extensions remain separate.", "evidence", "protocol", "rung", [{"field": "rung", "label": "Rung", "format": "number"}, {"field": "claim", "label": "Claim"}, {"field": "reading", "label": "Reading"}, {"field": "evidence", "label": "Evidence"}]),
        table("validation", "Independent validation ledger", "The validator does not import the analysis module; every frozen structural check passes.", "checks", "validation", "group", [{"field": "group", "label": "Group"}, {"field": "check", "label": "Check"}, {"field": "passed", "label": "Passed"}, {"field": "observed", "label": "Observed"}, {"field": "expected", "label": "Expected"}, {"field": "note", "label": "Note"}]),
    ]

    title = "T471 — Engine Interruption, Reclosure and Historical Carry-over"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": "## Technical summary\n\n**The engine works as a clean interruption/reclosure calibration, not yet as a complete Time pyramid.** In 70 untouched holdout events, fuel removal opens fast gas and slow thermal children, restoration reverses the direction, and only 44.3% return within 10% of their pre-cut Connection by ten seconds. The children reconstruct current interruption, but one-second forecasting remains dominated by the laboratory drive-cycle schedule. `R_AB` retains route history; `T_B` remains an inferred complement."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["events_card", "holdout_card", "loss_card", "support_card", "closure_card", "recon_card", "forecast_card", "validation_card"]},
        {"id": "address_text", "type": "markdown", "sourceId": "protocol", "body": "## Where and what we are measuring\n\nThe parent is the active combustion–exhaust subsystem inside a controlled bench—not the whole engine. Fuel availability is the interrupted child. CO2/O2 are fast exhaust grandchildren; temperatures are slower retained-state grandchildren. Exhaust O2 is not intake oxygen, and oil is absent. This is why T471 calibrates propagation without pretending to instantiate the full fuel–oxygen–oil pyramid."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "source_text", "type": "markdown", "sourceId": "bosch", "body": "## Real data and frozen separation\n\nThe primary Bosch source contains 33 real bench trajectories at 10 Hz. Its original split is preserved: 20 trajectories define scaling and models; 13 remain untouched holdouts. The 120 episodes are repeated events clustered inside trajectories, so trajectory—not event—is the independent replication unit."},
        {"id": "source_chart", "type": "chart", "chartId": "source_profile", "layout": "full"},
        {"id": "source_table", "type": "table", "tableId": "source_summary", "layout": "full"},
        {"id": "raw_text", "type": "markdown", "sourceId": "bosch", "body": "## Raw example before any ARA construction\n\nThese are the actual published standardised channels around a typical two-second holdout fuel cut. The command is separate from the operating controls and child outputs. That separation prevents a response from being misread as a prediction."},
        {"id": "raw_controls_block", "type": "chart", "chartId": "raw_controls", "layout": "full"},
        {"id": "raw_command_block", "type": "chart", "chartId": "raw_command", "layout": "full"},
        {"id": "raw_outputs_block", "type": "chart", "chartId": "raw_outputs", "layout": "full"},
        {"id": "onset_text", "type": "markdown", "sourceId": "results", "body": "## Interruption propagates upward through unequal children\n\nCO2 and O2 respond at a holdout median 0.3 seconds. The thermal branches are slower and often do not meet the frozen response rule during short cuts. In ARA coordinates the fast collapse can drive `C_A` near zero while slow Connection remains above one. That is a strong asymmetry, not a failed mirror."},
        {"id": "onset_raw_block", "type": "chart", "chartId": "onset_raw", "layout": "full"},
        {"id": "onset_ara_block", "type": "chart", "chartId": "onset_ara", "layout": "full"},
        {"id": "release_text", "type": "markdown", "sourceId": "results", "body": "## Restoration starts the return but does not erase the route\n\nThe combined detector recognises command release within a median 0.3 seconds, yet median CO2 and O2 physical recovery takes 6.5 and 5.9 seconds. By +10 seconds more than half the events still lie outside 10% of their own pre-cut Connection. Current state and historical route therefore stay distinct."},
        {"id": "release_raw_block", "type": "chart", "chartId": "release_raw", "layout": "full"},
        {"id": "release_ara_block", "type": "chart", "chartId": "release_ara", "layout": "full"},
        {"id": "latency_block", "type": "chart", "chartId": "latency", "layout": "full"},
        {"id": "geometry_text", "type": "markdown", "sourceId": "protocol", "body": "## The cycle shape and the triangle hunch\n\nThe phase-normalised threads show the requested geometry without making it the target. Fast and slow children separate, cross and reconverge, so triangle-like regions can appear between their traces. T471 neither selects events nor assigns significance from those shapes. The phase plane and `R_AB` plot show the larger fact: reclosure of state does not force closure of history."},
        {"id": "phase_threads_block", "type": "chart", "chartId": "phase_threads", "layout": "full"},
        {"id": "ara_plane_block", "type": "chart", "chartId": "ara_plane", "layout": "full"},
        {"id": "history_plane_block", "type": "chart", "chartId": "history_plane", "layout": "full"},
        {"id": "closure_block", "type": "chart", "chartId": "closure", "layout": "full"},
        {"id": "models_text", "type": "markdown", "sourceId": "results", "body": "## What the children can and cannot tell us\n\nChildren-only current-state AP is 0.672 against 0.022 prevalence. Combined AP reaches 0.924 and exceeds all 200 circular shifts. But controls alone already reach 0.915 because fuel cuts occur at recognisable drive-cycle locations. In the harder one-second forecast, combined AP drops to 0.112; it cannot yet distinguish an endogenous Time-facing precursor from scheduled control."},
        {"id": "model_ap_block", "type": "chart", "chartId": "model_ap", "layout": "full"},
        {"id": "shift_null_block", "type": "chart", "chartId": "shift_null", "layout": "full"},
        {"id": "matched_block", "type": "chart", "chartId": "matched", "layout": "full"},
        {"id": "model_table_block", "type": "table", "tableId": "model_table", "layout": "full"},
        {"id": "transfer_text", "type": "markdown", "sourceId": "liu", "body": "## Alternative air branch on another real engine\n\nLiU-ICE physically opens a 4 mm or 6 mm intake-manifold leak near 120 seconds. Air mass flow drops relative to matched no-fault runs while manifold pressure changes, with the larger leak producing the stronger pressure response. This transfers an air/connection branch but not recovery, oil support or the full Time loop."},
        {"id": "liu_flow_block", "type": "chart", "chartId": "liu_flow", "layout": "full"},
        {"id": "liu_pressure_block", "type": "chart", "chartId": "liu_pressure", "layout": "full"},
        {"id": "liu_table_block", "type": "table", "tableId": "liu_summary", "layout": "full"},
        {"id": "epa_text", "type": "markdown", "sourceId": "epa", "body": "## Physical architecture crosswalk: where oil belongs\n\nThe EPA Honda benchmark supplies 190 usable steady-state points in physical units. Fuel flow supports torque; oil-sump temperature varies as operating support. This anchors the proposed pyramid roles, but the table has no interruption chronology and is never merged into the Bosch dynamic coordinate."},
        {"id": "epa_fuel_block", "type": "chart", "chartId": "epa_fuel", "layout": "full"},
        {"id": "epa_oil_block", "type": "chart", "chartId": "epa_oil", "layout": "full"},
        {"id": "evidence_text", "type": "markdown", "sourceId": "protocol", "body": "## Evidence ladder\n\nThe useful result is the separation of levels. T471 recovers a commanded child handover, unequal propagation, delayed reclosure and retained history. It does not directly observe repair, oil-mediated Connection, engine death or universal Time. Gates are retained for auditability; the geometry remains the primary result."},
        {"id": "evidence_block", "type": "table", "tableId": "evidence", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "validation", "body": "## Independent validation and limitations\n\nA standalone validator reconstructs the source split, every eligible raw window, coordinate identities, reversal behaviour, reported metrics and transfer coverage: 29/29 checks pass. The central limitation is structural: fuel cut timing is drive-cycle scheduled, intake oxygen and oil are not dynamically co-observed, and the parent is a controlled subsystem rather than a self-maintaining whole engine."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Next test\n\nUse a real bench with randomised fuel or air interruption, direct fuel flow and intake air, oil pressure/temperature, and torque/power across multiple engines. Freeze development engines and untouched engine-level holdouts. If the theory is right, post-command propagation and `R_AB` carry-over should survive while any pre-command forecast collapses unless a genuine internal degradation precursor exists. Continue displaying triangle overlaps, but only promote them after a prospective definition predicts later parent events."},
    ]

    datasets = {
        "headline": records(headline), "address": records(address), "source_summary": records(source_summary),
        "controls": records(controls), "command": records(command), "raw_outputs": records(raw_outputs),
        "onset_raw": records(onset_raw), "onset_ara": records(onset_ara),
        "release_raw": records(release_raw), "release_ara": records(release_ara),
        "latency_plot": records(latency_plot), "phase_threads": records(phase_threads),
        "ara_plane": records(ara_plane), "history_plane": records(history_plane),
        "closure": records(closure), "model_ap": records(model_ap), "models": records(models[models.population.eq("holdout")]),
        "shift_hist": records(shift_hist), "matched_ca": records(matched_ca),
        "liu_flow": records(liu_flow), "liu_pressure": records(liu_pressure), "liu_summary": records(liu_summary),
        "epa_plot": records(epa_plot), "evidence": records(evidence), "checks": records(checks),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1, "surface": "report", "title": title,
        "description": "Geometry-first real-engine calibration of interruption, child propagation, reclosure, historical R_AB carry-over, detection versus forecast, air-branch transfer and physical oil/fuel crosswalk.",
        "generatedAt": generated, "sources": sources, "cards": cards,
        "charts": charts, "tables": tables, "blocks": blocks,
    }
    artifact = {"surface": "report", "manifest": manifest, "snapshot": {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets}, "sources": sources}
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
