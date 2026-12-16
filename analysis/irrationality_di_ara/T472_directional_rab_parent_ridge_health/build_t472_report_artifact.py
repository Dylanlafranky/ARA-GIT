"""Build the canonical portable T472 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
HERE = "analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health"


def records(frame: pd.DataFrame) -> list[dict]:
    clean = frame.replace([np.inf, -np.inf], np.nan).replace({np.nan: None})
    return json.loads(clean.to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T472 bounded report dataset",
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
    counts, edges = np.histogram(values[np.isfinite(values)], bins=bins)
    return pd.DataFrame({x_name: (edges[:-1] + edges[1:]) / 2, "count": counts, "series": series})


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T472_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T472_VALIDATION.json").read_text(encoding="utf-8"))
    metrics = pd.read_csv(RESULTS / "T472_MODEL_METRICS.csv")
    boot = pd.read_csv(RESULTS / "T472_BOOTSTRAP.csv")
    boot_summary = pd.read_csv(RESULTS / "T472_BOOTSTRAP_SUMMARY.csv")
    shift = pd.read_csv(RESULTS / "T472_SHIFT_NULL.csv")
    reversal = pd.read_csv(RESULTS / "T472_REVERSAL.csv")
    crossings = pd.read_csv(RESULTS / "T472_CROSSINGS.csv")
    leads = pd.read_csv(RESULTS / "T472_CHILD_PARENT_LEADS.csv")
    pseudo = pd.read_csv(RESULTS / "T472_MATCHED_PSEUDO_ENVELOPE.csv")
    phase = pd.read_csv(RESULTS / "T472_PHASE_ENVELOPE.csv")
    example = pd.read_csv(RESULTS / "T472_EXAMPLE_LONG.csv")
    equality = pd.read_csv(RESULTS / "T472_EQUALITY_BAND_SAMPLE.csv")
    checks = pd.read_csv(RESULTS / "T472_VALIDATION_CHECKS.csv")

    primary = result["primary_1s"]
    eq = result["equality_band"]
    lead = result["lead"]
    cross = result["crossings"]
    holdout_metrics = metrics[metrics.population.eq("holdout")].copy()
    primary_models = holdout_metrics[holdout_metrics.horizon_s.eq(1.0)].set_index("model")
    headline = pd.DataFrame([{
        "events": result["source"]["eligible_events"],
        "holdout_events": result["source"]["holdout_events"],
        "gross_rmse": primary_models.loc["gross_exchange", "rmse"],
        "directed_rmse": primary_models.loc["directed_rab", "rmse"],
        "directional_gain": primary["rmse_improvement_directed_over_gross"],
        "shift_p": primary["circular_shift_p"],
        "ridge_rho": eq["spearman_beta_future_change"],
        "median_lead": lead["median_child_lead_s"],
        "validation_passed": validation["passed"],
    }])

    address = pd.DataFrame([
        {"order": 1, "Layer": "Apparatus", "Physical reading": "Controlled gasoline-engine bench", "Coordinate": "33 source trajectories at 10 Hz", "Boundary": "Not the tested parent"},
        {"order": 2, "Layer": "Parent", "Physical reading": "Active combustion–exhaust coherence", "Coordinate": "sqrt(C_fast × C_slow)", "Boundary": "No torque or whole-engine function"},
        {"order": 3, "Layer": "Child A", "Physical reading": "Slow thermal/after-treatment retention", "Coordinate": "A_C = C_slow", "Boundary": "Connection-facing proxy"},
        {"order": 4, "Layer": "Child B", "Physical reading": "Fast CO2/O2 state departure", "Coordinate": "B_M = 2 − C_fast", "Boundary": "Movement proxy, not Time itself"},
        {"order": 5, "Layer": "Gross relation", "Physical reading": "Matched exchange in either direction", "Coordinate": "G_AB = R_A→B + R_B→A", "Boundary": "Amount, not orientation"},
        {"order": 6, "Layer": "Directed relation", "Physical reading": "Which conversion dominates", "Coordinate": "beta_AB", "Boundary": "Causal two-second history"},
        {"order": 7, "Layer": "External input", "Physical reading": "Fuel available / cutoff / restored", "Coordinate": "F_A", "Boundary": "Known command, not predicted"},
        {"order": 8, "Layer": "Missing rung", "Physical reading": "Realised parent function", "Coordinate": "Torque/power/capacity", "Boundary": "Absent from Bosch dynamics"},
    ])

    channel_label = {
        "fuel_cutoff": "fuel-cut command", "co2": "CO2", "o2": "O2",
        "temp_exhaust": "exhaust temperature", "temp_catalyst": "catalyst temperature",
        "a_connection": "A · slow Connection", "b_movement": "B · fast Movement",
        "parent_displacement": "parent displacement",
        "r_a_to_b_display": "A→B history", "r_b_to_a_display": "B→A history",
        "g_ab_display": "gross exchange", "beta_ab": "signed beta",
        "parent_coherence": "parent coherence",
    }
    example["series"] = example.channel.map(channel_label).fillna(example.channel)
    raw_example = example[example.channel.isin(["fuel_cutoff", "co2", "o2", "temp_exhaust", "temp_catalyst"])].copy()
    derived_example = example[example.channel.isin(["a_connection", "b_movement", "parent_displacement"])].copy()
    directed_example = example[example.channel.isin(["r_a_to_b_display", "r_b_to_a_display", "g_ab_display"])].copy()
    beta_example = example[example.channel.eq("beta_ab")].copy()

    holdout_phase = phase[phase.split.eq("holdout")].copy()
    holdout_phase["series"] = holdout_phase.channel.map(channel_label).fillna(holdout_phase.channel)
    phase_state = holdout_phase[holdout_phase.channel.isin(["a_connection", "b_movement", "parent_displacement"])].copy()
    phase_directed = holdout_phase[holdout_phase.channel.isin(["r_a_to_b_display", "r_b_to_a_display", "g_ab_display"])].copy()
    phase_wide = holdout_phase.pivot(index="phase", columns="channel", values="median").reset_index()
    phase_wide["stage"] = np.select([phase_wide.phase < 0, phase_wide.phase <= 1], ["pre-cut", "cutoff"], default="restoration")
    phase_plane = phase_wide[["phase", "a_connection", "b_movement", "parent_displacement", "beta_ab", "stage"]].copy()

    crossing_holdout = crossings[crossings.split.eq("holdout")].copy()
    crossing_stage = crossing_holdout.groupby("stage", as_index=False).size().rename(columns={"size": "crossings"})
    crossing_hist = histogram(crossing_holdout.relative_onset_s.to_numpy(float), 32, "relative_onset_s", "A=B crossings")
    crossing_points = crossing_holdout.dropna(subset=["future_parent_change_1s"]).iloc[:: max(1, len(crossing_holdout) // 1000)].copy()

    equality["event_stage"] = np.select(
        [equality.relative_onset_s < 0, equality.relative_release_s < 0],
        ["pre-cut", "cutoff"], default="restoration"
    )
    try:
        equality["beta_bin"] = pd.qcut(equality.beta_ab, q=8, duplicates="drop")
        equality_bins = equality.groupby("beta_bin", observed=True).agg(
            beta=("beta_ab", "median"),
            future_change=("future_parent_change", "median"),
            q25=("future_parent_change", lambda s: s.quantile(0.25)),
            q75=("future_parent_change", lambda s: s.quantile(0.75)),
            samples=("future_parent_change", "size"),
            trajectories=("trajectory", "nunique"),
        ).reset_index(drop=True)
        equality["beta_bin"] = equality["beta_bin"].astype(str)
    except ValueError:
        equality_bins = pd.DataFrame(columns=["beta", "future_change", "q25", "q75", "samples", "trajectories"])

    leads_h = leads[leads.split.eq("holdout")].dropna(subset=["child_lead_s"]).copy()
    leads_h["ordering"] = np.select(
        [leads_h.child_lead_s > 0, leads_h.child_lead_s < 0],
        ["child first", "parent first"], default="same 0.1 s sample"
    )
    lead_hist = histogram(leads_h.child_lead_s.to_numpy(float), 20, "child_lead_s", "holdout events")

    model_label = {
        "persistence": "persistence",
        "parent_controls": "parent + controls",
        "instantaneous_ab": "instantaneous A/B",
        "gross_exchange": "gross exchange",
        "directed_rab": "directed RAB",
    }
    holdout_metrics["series"] = holdout_metrics.model.map(model_label)

    boot_primary = boot[boot.horizon_s.eq(1.0) & boot.replicate.ne(0)]
    boot_hist = histogram(boot_primary.rmse_improvement.to_numpy(float), 30, "rmse_improvement", "trajectory bootstrap")
    boot_hist = pd.concat([boot_hist, pd.DataFrame({"rmse_improvement": [primary["rmse_improvement_directed_over_gross"]], "count": [boot_hist["count"].max()], "series": ["observed gain"]})], ignore_index=True)
    shift_null = shift[shift.replicate.ne(0)]
    shift_hist = histogram(shift_null.rmse_improvement.to_numpy(float), 25, "rmse_improvement", "circular-shift null")
    shift_hist = pd.concat([shift_hist, pd.DataFrame({"rmse_improvement": [primary["rmse_improvement_directed_over_gross"]], "count": [shift_hist["count"].max()], "series": ["correct alignment"]})], ignore_index=True)

    reversal_h = reversal[reversal.split.eq("holdout")].copy()
    reversal_h["series"] = "holdout event"
    pseudo_g = pseudo[
        pseudo.split.eq("holdout") & pseudo.channel.eq("g_ab_display")
    ][["kind", "relative_s", "median", "q25", "q75", "count"]].copy()
    pseudo_g["series"] = pseudo_g.kind

    evidence = pd.DataFrame([
        {"order": 1, "Claim": "Gross recent exchange adds prospective parent-state information", "Reading": "Supported", "Evidence": "At 1 s, RMSE falls from 0.4671 for instantaneous A/B to 0.4542 with G_AB."},
        {"order": 2, "Claim": "Direction improves the whole-cycle warning model", "Reading": "Not supported", "Evidence": "Gain 0.000571; trajectory-bootstrap interval crosses zero."},
        {"order": 3, "Claim": "Direction is chronologically aligned", "Reading": "Supported descriptively", "Evidence": "Correct alignment exceeds all 200 circular shifts; reversal swaps directions exactly."},
        {"order": 4, "Claim": "A→B dominance matters near child equality", "Reading": "Promising secondary result", "Evidence": "rho=0.218; trajectory-bootstrap interval 0.049–0.265."},
        {"order": 5, "Claim": "The child provides useful advance warning", "Reading": "Not established", "Evidence": "Median lead is one 0.1 s sample; child is first in 51.4% of events."},
        {"order": 6, "Claim": "A crossing uniquely marks handover", "Reading": "Rejected in this form", "Evidence": "575 crossings across 70 holdout events."},
        {"order": 7, "Claim": "Realised engine health is measured", "Reading": "Not tested", "Evidence": "Dynamic torque/power and oil state are absent."},
    ])

    sources = [
        {"id": "protocol", "label": "T472 frozen protocol", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Directional construction, model ladder, holdout rule, falsification tests and claim boundaries frozen before results.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md"]}},
        {"id": "bosch", "label": "Bosch Engine Datasets — gengine1", "url": "https://github.com/boschresearch/Bosch-Engine-Datasets", "query": {"language": "files", "description": "Real gasoline-engine bench trajectories at 10 Hz with the authors' development/test split.", "executed_at": generated, "tables_used": ["gengine1/*.csv", "README.md"]}},
        {"id": "results", "label": "T472 directional results", "path": f"{HERE}/results/T472_RESULT.json", "query": {"language": "python", "description": "Directed histories, equality crossings, lead times, holdout forecasts, bootstrap and chronology controls.", "executed_at": generated, "tables_used": ["T472_RESULT.json", "T472_MODEL_METRICS.csv", "T472_CROSSINGS.csv"]}},
        {"id": "validation", "label": "T472 independent validation", "path": f"{HERE}/results/T472_VALIDATION.json", "query": {"language": "python", "description": "Standalone raw eligibility and saved-result audit without importing the T472 analysis.", "executed_at": generated, "tables_used": ["T472_VALIDATION.json", "T472_VALIDATION_CHECKS.csv"]}},
        {"id": "theory", "label": "ARA Time-facing working theory", "path": "ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md", "query": {"language": "markdown", "description": "Working theory and the new directional RAB parent-ridge test procedure in section 14.4.", "executed_at": generated, "tables_used": ["ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md"]}},
    ]

    cards = [
        {"id": "events", "description": "Frozen eligible fuel-cut episodes; 70 are holdout events.", "dataset": "headline", "sourceId": "bosch", "metrics": [{"label": "Eligible events", "field": "events", "format": "number"}]},
        {"id": "gross", "description": "One-second holdout RMSE before adding direction.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Gross-exchange RMSE", "field": "gross_rmse", "format": "number"}]},
        {"id": "directed", "description": "One-second holdout RMSE after adding A→B and B→A.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Directed-RAB RMSE", "field": "directed_rmse", "format": "number"}]},
        {"id": "gain", "description": "Gross RMSE minus directed RMSE; bootstrap interval crosses zero.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Directional gain", "field": "directional_gain", "format": "number"}]},
        {"id": "ridge", "description": "Spearman association inside |A−B|≤0.10.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Ridge-local rho", "field": "ridge_rho", "format": "number"}]},
        {"id": "lead", "description": "Positive means the fast child crosses its threshold first.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Median child lead", "field": "median_lead", "format": "number", "suffix": " s"}]},
        {"id": "shift", "description": "Empirical p against 200 circular history shifts.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Alignment p", "field": "shift_p", "format": "number"}]},
        {"id": "valid", "description": "Independent raw/source/result checks.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Validation", "field": "validation_passed", "format": "number", "suffix": "/16"}]},
    ]

    charts = [
        chart("raw_example", "Published source channels around one holdout interruption", "line", "E075; values are source-standardised and retain their physical channel identities.", "raw_example", "bosch", ("relative_onset_s", "quantitative", "Seconds from cutoff onset"), ("value", "quantitative", "Published standardised value"), ("series", "nominal", "Source channel"), "trend"),
        chart("derived_example", "Connection child, Movement child and parent displacement", "line", "Same E075 samples on independently constructed 0–2 coordinates; B is not 2−A.", "derived_example", "results", ("relative_onset_s", "quantitative", "Seconds from cutoff onset"), ("value", "quantitative", "ARA coordinate (0–2)"), ("series", "nominal", "Relational coordinate"), "trend"),
        chart("direction_example", "Directed and gross two-second histories", "line", "A→B and B→A remain separate; gross exchange is their sum, display-scaled only for visual comparison.", "directed_example", "results", ("relative_onset_s", "quantitative", "Seconds from cutoff onset"), ("value", "quantitative", "History display coordinate (0–2)"), ("series", "nominal", "History component"), "trend"),
        chart("beta_example", "Signed exchange orientation through the same event", "line", "Positive beta means A→B dominates; negative beta means B→A dominates.", "beta_example", "results", ("relative_onset_s", "quantitative", "Seconds from cutoff onset"), ("value", "quantitative", "beta_AB (−1 to 1)"), ("series", "nominal", "Orientation"), "trend"),
        chart("phase_state", "Holdout median A/B and parent state over the full cycle", "line", "Phase −1→0 is pre-cut, 0→1 is cutoff, and 1→2 is recovery; 70 events contribute.", "phase_state", "results", ("phase", "quantitative", "Normalised event phase"), ("median", "quantitative", "Median coordinate"), ("series", "nominal", "Coordinate"), "trend"),
        chart("phase_directed", "Holdout median directed exchange over the full cycle", "line", "Gross exchange rises during interruption; orientation components do not transfer equally at every phase.", "phase_directed", "results", ("phase", "quantitative", "Normalised event phase"), ("median", "quantitative", "Median display coordinate"), ("series", "nominal", "History component"), "trend"),
        chart("phase_plane", "Connection–Movement path through event phase", "line", "The equality diagonal is crossed repeatedly; stage colour preserves chronology rather than implying one universal circle.", "phase_plane", "results", ("a_connection", "quantitative", "A · slow Connection (0–2)"), ("b_movement", "quantitative", "B · fast Movement (0–2)"), ("stage", "nominal", "Event stage"), "relationship"),
        chart("crossing_stage", "A=B crossings by event stage", "bar", "All 70 holdout events cross, but 575 total crossings show that equality alone is not a unique handover.", "crossing_stage", "results", ("stage", "nominal", "Event stage"), ("crossings", "quantitative", "Crossing count")),
        chart("crossing_hist", "Chronological distribution of equality crossings", "bar", "Crossings concentrate during interruption and recovery; negative time is before exact cutoff onset.", "crossing_hist", "results", ("relative_onset_s", "quantitative", "Seconds from cutoff onset"), ("count", "quantitative", "Crossings")),
        chart("crossing_points", "Parent change after individual equality crossings", "scatter", "One-second future displacement varies by event stage, so a crossing needs directional and receiver context.", "crossing_points", "results", ("relative_onset_s", "quantitative", "Crossing time from onset (s)"), ("future_parent_change_1s", "quantitative", "Parent displacement change over next 1 s"), ("stage", "nominal", "Crossing stage"), "relationship"),
        chart("equality_scatter", "Direction versus future parent change near A=B", "scatter", "586 holdout samples from 10 trajectories inside |A−B|≤0.10; positive beta means A→B dominance.", "equality", "results", ("beta_ab", "quantitative", "beta_AB"), ("future_parent_change", "quantitative", "Parent displacement change over next 1 s"), None, "relationship"),
        chart("equality_bins", "Binned ridge-local directional relation", "line", "Median future parent displacement rises with A→B dominance; rho=0.218 with trajectory-bootstrap interval 0.049–0.265.", "equality_bins", "results", ("beta", "quantitative", "Median beta_AB in bin"), ("future_change", "quantitative", "Median one-second parent change"), None, "relationship"),
        chart("lead_scatter", "Fast-child threshold time versus parent threshold time", "scatter", "The median lead is 0.1 s, but child-first and parent-first cases are nearly balanced.", "leads", "results", ("child_movement_time_s", "quantitative", "Fast-child threshold time (s)"), ("parent_displacement_time_s", "quantitative", "Parent threshold time (s)"), ("ordering", "nominal", "Observed order"), "relationship"),
        chart("lead_hist", "Distribution of child-to-parent lead", "bar", "Positive values mean the child was first; the source resolution is 0.1 s.", "lead_hist", "results", ("child_lead_s", "quantitative", "Child lead (s)"), ("count", "quantitative", "Holdout events")),
        chart("model_rmse", "Holdout forecast RMSE across horizons", "line", "Gross exchange helps at every horizon; directed RAB adds little and is worse at 2 s.", "holdout_metrics", "results", ("horizon_s", "quantitative", "Forecast horizon (s)"), ("rmse", "quantitative", "Holdout RMSE"), ("series", "nominal", "Feature ladder"), "trend"),
        chart("bootstrap", "Trajectory-bootstrap uncertainty for one-second directional gain", "bar", "Positive values favour directed RAB; the 95% interval spans zero.", "boot_hist", "results", ("rmse_improvement", "quantitative", "Gross RMSE − directed RMSE"), ("count", "quantitative", "Bootstrap replicates / observed marker"), ("series", "nominal", "Estimate"), "distribution"),
        chart("shift", "Correct alignment versus circularly shifted direction histories", "bar", "The observed tiny gain exceeds all 200 shifts (p=0.00498), showing chronology without identity-level robustness.", "shift_hist", "results", ("rmse_improvement", "quantitative", "Gross RMSE − directed RMSE"), ("count", "quantitative", "Shift replicates / observed marker"), ("series", "nominal", "Alignment"), "distribution"),
        chart("reversal", "Forward and reversed directional orientation", "scatter", "Every reversed event lies on beta_reverse=−beta_forward to numerical precision.", "reversal", "results", ("forward_beta", "quantitative", "Forward beta"), ("reverse_beta", "quantitative", "Reversed beta"), ("series", "nominal", "Event set"), "relationship"),
        chart("pseudo", "Gross exchange at true and matched non-cutoff anchors", "line", "Control-matched non-events do not reproduce the interruption exchange burst; medians use 70 holdout events.", "pseudo", "results", ("relative_s", "quantitative", "Seconds from anchor"), ("median", "quantitative", "Median gross-exchange display"), ("series", "nominal", "Window type"), "trend"),
    ]

    tables = [
        table("address", "Exact relational address", "The parent, two children, relation and missing function are kept at distinct scales.", "address", "protocol", "order", [{"field": "order", "label": "Order", "format": "number"}, {"field": "Layer", "label": "ARA layer"}, {"field": "Physical reading", "label": "Physical reading"}, {"field": "Coordinate", "label": "Measured coordinate"}, {"field": "Boundary", "label": "Claim boundary"}]),
        table("models", "Complete holdout forecast ladder", "Future parent displacement; RMSE is primary and all models use development-only fitting.", "holdout_metrics", "results", "horizon_s", [{"field": "horizon_s", "label": "Horizon (s)", "format": "number"}, {"field": "series", "label": "Model"}, {"field": "rmse", "label": "RMSE", "format": "number"}, {"field": "mae", "label": "MAE", "format": "number"}, {"field": "r2", "label": "R²", "format": "number"}, {"field": "sign_accuracy", "label": "Sign accuracy", "format": "percent"}]),
        table("bootstrap_summary", "Directional gain by forecast horizon", "Positive values favour directed history over gross exchange; intervals resample trajectories.", "boot_summary", "results", "horizon_s", [{"field": "horizon_s", "label": "Horizon (s)", "format": "number"}, {"field": "observed", "label": "RMSE gain", "format": "number"}, {"field": "ci_low", "label": "95% low", "format": "number"}, {"field": "ci_high", "label": "95% high", "format": "number"}]),
        table("evidence", "Evidence ladder", "The local ridge result, whole-cycle forecast and missing functional outcome are separated.", "evidence", "protocol", "order", [{"field": "order", "label": "Order", "format": "number"}, {"field": "Claim", "label": "Claim"}, {"field": "Reading", "label": "Reading"}, {"field": "Evidence", "label": "Evidence"}]),
        table("validation", "Independent validation ledger", "Sixteen checks reconcile raw eligibility, source split, metrics, uncertainty, chronology and claim status.", "checks", "validation", "group", [{"field": "group", "label": "Group"}, {"field": "check", "label": "Check"}, {"field": "passed", "label": "Passed"}, {"field": "observed", "label": "Observed"}, {"field": "expected", "label": "Expected"}, {"field": "note", "label": "Note"}]),
    ]

    title = "T472 — Directional RAB and Parent-Ridge Health"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": "## Technical summary\n\n**This partial coherence test does not support a general directional-warning claim, but it does isolate a ridge-local signal worth carrying forward.** Gross two-second exchange improves prediction of future parent displacement. Splitting it into `A→B` and `B→A` changes one-second RMSE by only 0.000571, with an identity-bootstrap interval crossing zero. Near `A=B`, however, `A→B` dominance is positively related to displacement one second later. Direction appears to matter conditionally at the mixing landmark, not as a free-standing whole-cycle predictor."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["events", "gross", "directed", "gain", "ridge", "lead", "shift", "valid"]},
        {"id": "address_text", "type": "markdown", "sourceId": "protocol", "body": "## What was actually measured\n\n`A_C` is slow thermal retention. `B_M` is fast CO2/O2 departure. They are independently sourced child coordinates, not two labels applied to one complement. Their integrated parent is combustion–exhaust coherence. Because dynamic torque and delivered power are missing, this report can evaluate parent-state continuation but cannot call it whole-engine health."},
        {"id": "address_table", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "raw_text", "type": "markdown", "sourceId": "bosch", "body": "## From published channels to the directed cut\n\nThe first chart retains the published standardised source values. The next three show the exact same samples after the frozen ARA construction: state allocation, accumulated directed exchange, and signed orientation. This makes it possible to inspect where the geometry comes from instead of treating a model score as the result."},
        {"id": "raw_chart", "type": "chart", "chartId": "raw_example", "layout": "full"},
        {"id": "derived_chart", "type": "chart", "chartId": "derived_example", "layout": "full"},
        {"id": "direction_chart", "type": "chart", "chartId": "direction_example", "layout": "full"},
        {"id": "beta_chart", "type": "chart", "chartId": "beta_example", "layout": "full"},
        {"id": "phase_text", "type": "markdown", "sourceId": "results", "body": "## The recurring cycle shape\n\nAcross 70 holdout events, the fast Movement child rises while slow Connection remains comparatively high, gross exchange builds, and the path later returns through a different route. The phase plane is the useful visual anchor: it shows an opening and recovery trajectory, but not a single clean crossing that can be named the handover without more context."},
        {"id": "phase_state_chart", "type": "chart", "chartId": "phase_state", "layout": "full"},
        {"id": "phase_directed_chart", "type": "chart", "chartId": "phase_directed", "layout": "full"},
        {"id": "phase_plane_chart", "type": "chart", "chartId": "phase_plane", "layout": "full"},
        {"id": "cross_text", "type": "markdown", "sourceId": "results", "body": "## Equality is a recurrent ridge, not a unique event\n\nEvery holdout event reaches `A=B`, so the equality landmark is structurally relevant. But 70 events produce 575 crossings, most during interruption or recovery. The parent response after those crossings varies substantially. A usable handover condition therefore needs stage, direction, gross participation and receiver closure—not equality alone."},
        {"id": "cross_stage_chart", "type": "chart", "chartId": "crossing_stage", "layout": "full"},
        {"id": "cross_hist_chart", "type": "chart", "chartId": "crossing_hist", "layout": "full"},
        {"id": "cross_points_chart", "type": "chart", "chartId": "crossing_points", "layout": "full"},
        {"id": "ridge_text", "type": "markdown", "sourceId": "results", "body": "## Direction becomes informative near the child ridge\n\nInside the frozen descriptive band `|A−B|≤0.10`, greater `A→B` dominance is followed by larger parent displacement one second later: Spearman `rho=0.218`, with a trajectory-bootstrap 95% interval of `0.049–0.265`. This is the closest match to the proposed `R_A>R_B` inefficiency reading. It is secondary evidence from 10 holdout trajectories, not a replacement for the failed whole-cycle predictor."},
        {"id": "ridge_scatter_chart", "type": "chart", "chartId": "equality_scatter", "layout": "full"},
        {"id": "ridge_bins_chart", "type": "chart", "chartId": "equality_bins", "layout": "full"},
        {"id": "lead_text", "type": "markdown", "sourceId": "results", "body": "## The present child does not provide a useful warning interval\n\nThe movement child crosses its development-frozen threshold 0.1 seconds before the parent at median—one sample at 10 Hz—and is first in only 51.4% of holdout events. That is consistent with tight coupling, not a dependable advance-warning branch."},
        {"id": "lead_scatter_chart", "type": "chart", "chartId": "lead_scatter", "layout": "full"},
        {"id": "lead_hist_chart", "type": "chart", "chartId": "lead_hist", "layout": "full"},
        {"id": "forecast_text", "type": "markdown", "sourceId": "results", "body": "## Gross mixing transfers; signed direction does not yet\n\nAt one second, instantaneous A/B gives RMSE 0.4671 and gross exchange improves it to 0.4542. Direction reaches 0.4537, a 0.13% incremental gain whose identity-bootstrap interval spans zero. At two seconds direction is significantly worse than gross exchange. The defensible transferable variable in this source is recent mixing amount, not its globally accumulated orientation."},
        {"id": "model_chart", "type": "chart", "chartId": "model_rmse", "layout": "full"},
        {"id": "model_table", "type": "table", "tableId": "models", "layout": "full"},
        {"id": "boot_chart", "type": "chart", "chartId": "bootstrap", "layout": "full"},
        {"id": "boot_table", "type": "table", "tableId": "bootstrap_summary", "layout": "full"},
        {"id": "control_text", "type": "markdown", "sourceId": "results", "body": "## Chronology is real even though the warning gain is weak\n\nThe correct directional alignment exceeds all 200 circular shifts (`p=0.00498`), and time reversal swaps `A→B` with `B→A` to numerical precision. Matched non-cutoff windows also lack the true event's exchange burst. These controls show that the directed coordinate is not random decoration; they do not make its tiny forecast increment stable across identities."},
        {"id": "shift_chart", "type": "chart", "chartId": "shift", "layout": "full"},
        {"id": "reversal_chart", "type": "chart", "chartId": "reversal", "layout": "full"},
        {"id": "pseudo_chart", "type": "chart", "chartId": "pseudo", "layout": "full"},
        {"id": "evidence_text", "type": "markdown", "sourceId": "protocol", "body": "## What T472 changes in the framework\n\nThe test supports a four-part distinction: current A/B balance describes state; gross exchange describes active mixing; direction becomes useful near a particular ridge; and the parent integrates the result. It does not yet show a robust child lead or realised functional decline. That narrows the next measurement instead of discarding the geometry."},
        {"id": "evidence_table", "type": "table", "tableId": "evidence", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "validation", "body": "## Independent audit and limits\n\nA standalone validator reconstructs raw event eligibility and checks the source split, complete model grid, primary arithmetic, trajectory bootstrap, shift p-value, reversal, equality band, crossing stages, lead coverage, pseudo-events and frozen status: 16/16 checks pass. Eleven source trajectories contain no eligible cutoff event; models still use the source-authored development/holdout roles, while event claims are based on the 22 trajectories that contribute eligible windows."},
        {"id": "validation_table", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Recommended next test\n\nKeep the directed construction, but activate it only inside a development-learned ridge neighbourhood and require an independent parent-function output. The strongest next source would record fast and slow children plus torque, delivered power or capacity across repeated perturbation/recovery cycles and separate physical identities. The test should ask whether ridge-conditioned direction leads later functional loss beyond current parent state and gross exchange. Without that missing output, another engine pass would refine coherence geometry but still would not measure health."},
        {"id": "questions", "type": "markdown", "body": "## Further questions\n\n- Does the ridge-local association survive when the equality neighbourhood is learned rather than fixed at ±0.10?\n- Is the useful receiver condition a third child, an RRDD balance, or parent functional load?\n- Do multiple crossings collapse to one handover when gross exchange and closure direction are required simultaneously?\n- Does an independently measured parent function create a longer child-to-parent warning interval?"},
    ]

    datasets = {
        "headline": records(headline), "address": records(address),
        "raw_example": records(raw_example), "derived_example": records(derived_example),
        "directed_example": records(directed_example), "beta_example": records(beta_example),
        "phase_state": records(phase_state), "phase_directed": records(phase_directed),
        "phase_plane": records(phase_plane), "crossing_stage": records(crossing_stage),
        "crossing_hist": records(crossing_hist), "crossing_points": records(crossing_points),
        "equality": records(equality), "equality_bins": records(equality_bins),
        "leads": records(leads_h), "lead_hist": records(lead_hist),
        "holdout_metrics": records(holdout_metrics), "boot_hist": records(boot_hist),
        "boot_summary": records(boot_summary), "shift_hist": records(shift_hist),
        "reversal": records(reversal_h), "pseudo": records(pseudo_g),
        "evidence": records(evidence), "checks": records(checks),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1, "surface": "report", "title": title,
        "description": "Geometry-first partial coherence test of directional A→B/B→A exchange, equality crossings, parent displacement forecasts and chronology controls in real engine-bench data.",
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
