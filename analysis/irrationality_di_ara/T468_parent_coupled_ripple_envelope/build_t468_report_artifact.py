"""Build the visual-first portable T468 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
T467_RESULTS = ROOT.parent / "T467_light_cone_scour_occupation_equivalence" / "results"
HERE = "analysis/irrationality_di_ara/T468_parent_coupled_ripple_envelope"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def evenly_bounded(frame: pd.DataFrame, limit: int) -> pd.DataFrame:
    if len(frame) <= limit:
        return frame.copy()
    indices = np.linspace(0, len(frame) - 1, limit).round().astype(int)
    return frame.iloc[np.unique(indices)].copy()


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T468 bounded reviewed snapshot",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete bounded {dataset} dataset used by this report asset.",
            "executed_at": generated,
            "tables_used": [dataset],
        },
    }


def chart(chart_id, title, chart_type, subtitle, dataset, source_id, x, y, color=None, intent="comparison", reference_lines=None, palette=None):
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
    if reference_lines:
        output["referenceLines"] = reference_lines
    if palette:
        output["palette"] = palette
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


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T468_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T468_VALIDATION.json").read_text(encoding="utf-8"))
    stage = pd.read_csv(RESULTS / "T468_STAGE_METRICS.csv")
    representative = pd.read_csv(RESULTS / "T468_REPRESENTATIVE_SHELLS.csv")
    angular = pd.read_csv(RESULTS / "T468_ANGULAR_SELECTED.csv")
    silhouette = pd.read_csv(RESULTS / "T468_SHELL_SILHOUETTE.csv")
    maturity = pd.read_csv(RESULTS / "T468_MATURITY_COORDINATES.csv")
    adjacent = pd.read_csv(RESULTS / "T468_ADJACENT_EXPANSION.csv")
    increments = pd.read_csv(RESULTS / "T468_ANGULAR_INCREMENTS.csv")
    shell_models = pd.read_csv(RESULTS / "T468_SHELL_MODEL_METRICS.csv")
    anchors = pd.read_csv(RESULTS / "T468_ANCHOR_CONTROLS.csv")
    predictions = pd.read_csv(RESULTS / "T468_ENVELOPE_PREDICTIONS.csv")
    envelope_models = pd.read_csv(RESULTS / "T468_ENVELOPE_MODEL_METRICS.csv")
    sensitivity = pd.read_csv(RESULTS / "T468_THRESHOLD_SENSITIVITY.csv")
    null_hist = pd.read_csv(RESULTS / "T468_NULL_HISTOGRAMS.csv")
    raw_heat = pd.read_csv(T467_RESULTS / "T467_RAW_HEATMAP.csv")

    headline = pd.DataFrame([{
        "experiments": 15,
        "radius_rho": result["radius_time_spearman"],
        "dominance": result["all_pairs_dominance"],
        "chronology_p": result["chronology_shuffle_p"],
        "coherence": result["profile_coherence"],
        "forecast_improvement": result["best_holdout_improvement_vs_no_growth"],
        "checks": validation["checks_passed"],
    }])

    address = pd.DataFrame([
        {"Role": "Fixed parent", "Physical identity": "Complex-pier centre at DEM coordinate (0,0)", "Measurement": "Declared before shell extraction", "Boundary": "Not refitted to each outcome"},
        {"Role": "Observed child shell", "Physical identity": "Outer boundary of the dominant connected erosion component", "Measurement": "95th percentile radial reach in 72 five-degree sectors", "Boundary": "2 mm primary erosion threshold"},
        {"Role": "Maturity", "Physical identity": "Matched experiment duration", "Measurement": "5 minutes to 11 days under fixed flow", "Boundary": "Separate runs, not repeat scans"},
        {"Role": "Local child centre", "Physical identity": "Stage-fitted deepest erosion apex", "Measurement": "Secondary anchor control", "Boundary": "Outcome-fitted; cannot be the independent parent"},
        {"Role": "Cone-like envelope", "Physical identity": "Stack of positive and negative median shell reach", "Measurement": "Radius against physical exposure", "Boundary": "General taper; not forced to be exactly linear"},
        {"Role": "Distortion", "Physical identity": "Persistent directional asymmetry and branching", "Measurement": "Angular harmonics, coverage, centre drift and residual", "Boundary": "Cannot be normalized away"},
    ])

    ladder = pd.DataFrame([
        {"Level": "1 · independent parent", "Finding": "Recovered", "Evidence": "Fixed (0,0) anchor; offset control is less coherent", "Permitted reading": "A parent-relative direction is measurable"},
        {"Level": "2 · chronological shell ordering", "Finding": "Supported", "Evidence": "64.0% all-pairs outward dominance; shuffled-order p=0.0348", "Permitted reading": "Later matched realizations are broadly farther out"},
        {"Level": "3 · directional memory", "Finding": "Supported", "Evidence": "Profile coherence 0.460; independent-rotation p=0.0460", "Permitted reading": "The envelope retains a preferred deformation pattern"},
        {"Level": "4 · clean parent-centred circle", "Finding": "Not recovered", "Evidence": "Median parent-sector coverage 25.4%", "Permitted reading": "The observed parent relation is a directional arc/wedge"},
        {"Level": "5 · order-two distorted sphere", "Finding": "Partial", "Evidence": "67.8% paired error reduction in 9 resolved stages", "Permitted reading": "Low-order sphere distortion is real but incomplete"},
        {"Level": "6 · tapered accumulated envelope", "Finding": "Compatible", "Evidence": "Best frozen growth law improves 26.3% over no growth", "Permitted reading": "The stack widens, but no exact cone law is identified"},
        {"Level": "7 · ripple-by-ripple mechanism", "Finding": "Not observed", "Evidence": "3D stages are separate experiments", "Permitted reading": "Requires longitudinal surface imaging"},
    ])

    raw_sets = {}
    for label, key in [("5 min", "raw_5min"), ("24 h", "raw_24h"), ("11 d", "raw_11d")]:
        raw_sets[key] = evenly_bounded(raw_heat[raw_heat.stage == label], 1800)

    representative["series"] = representative.stage
    angular["series"] = angular.stage
    silhouette["series"] = silhouette.side
    maturity["series"] = maturity.series
    adjacent["eligibility"] = np.where(adjacent.primary_eligible, "primary: ≥12 common sectors", "descriptive: sparse overlap")
    increments["angle_bin"] = increments.angle_deg.round(1).astype(str) + "°"
    increments["transition_order"] = increments.transition_index
    shell_models = shell_models[shell_models.resolved].copy()
    shell_models["log10_hours"] = np.log10(shell_models.hours)
    shell_models["series"] = shell_models.model
    stage["log10_hours"] = np.log10(stage.hours)
    stage["drift_series"] = "free fitted shell centre"
    predictions["series"] = predictions.series
    envelope_models["model_class"] = np.where(envelope_models.model == "no-growth baseline", "baseline", "development-frozen growth law")
    sensitivity_long = sensitivity.melt(
        id_vars="threshold_mm",
        value_vars=["radius_time_spearman", "all_pairs_dominance", "median_coverage_fraction"],
        var_name="coordinate",
        value_name="value",
    )
    sensitivity_long["series"] = sensitivity_long.coordinate.map({
        "radius_time_spearman": "radius–time rank correlation",
        "all_pairs_dominance": "all-pairs outward dominance",
        "median_coverage_fraction": "median angular coverage",
    })
    chronology_hist = null_hist[null_hist.control == "stage-order shuffle"].copy()
    rotation_hist = null_hist[null_hist.control == "independent angular rotation"].copy()

    validation_table = pd.DataFrame([{
        "check": item["check"],
        "outcome": "PASS" if item["passed"] else "FAIL",
        "severity": item["severity"],
        "evidence": json.dumps(item["evidence"], separators=(",", ":"))[:600],
    } for item in validation["checks"]])

    stage_table = stage[[
        "stage", "hours", "split", "valid_sectors", "coverage_fraction", "median_radius_m", "shell_area_m2",
        "anisotropy_q90_q10", "circle_nrmse", "order2_nrmse", "order5_nrmse", "free_center_drift_fraction",
    ]].copy()
    anchor_table = anchors.copy()
    adjacent_table = adjacent[["transition", "common_sectors", "primary_eligible", "outward_fraction", "median_delta_m"]].copy()
    threshold_table = sensitivity.copy()
    envelope_table = envelope_models.copy()

    sources = [
        {"id": "numpiers", "label": "FEUP NUMPIERS experimental database", "url": "https://www.fe.up.pt/numpiers/NUMPIERSDB/doku.php?id=start", "query": {"language": "files", "description": "Official source page and raw photogrammetric DEM archive for 15 complex-pier scour experiments.", "executed_at": generated, "tables_used": ["dem_xyz.7z", "bed_profiles.7z", "scour_depths_t.7z", "v_ve_t_te_ds_dse.7z"]}},
        {"id": "paper", "label": "Ramos et al. (2015), Characterization of the scour cavity evolution around a complex bridge pier", "url": "https://doi.org/10.1080/23249676.2015.1090353", "query": {"language": "publication", "description": "Peer-reviewed experimental design and matched stop-time interpretation.", "executed_at": generated, "tables_used": ["Journal of Applied Water Engineering and Research 4(2):128-137"]}},
        {"id": "protocol", "label": "T468 frozen protocol", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Frozen parent, shell extraction, angular models, chronology controls, holdout models, falsifiers and pre-report fit-sufficiency amendment.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md"]}},
        {"id": "results", "label": "T468 reviewed shell and envelope outputs", "path": f"{HERE}/results/T468_RESULT.json", "query": {"language": "python", "description": "Parent-relative shell extraction, harmonic fits, chronology and rotation controls, envelope prediction and threshold sensitivity.", "executed_at": generated, "tables_used": ["T468_RESULT.json", "T468_STAGE_METRICS.csv", "T468_BOUNDARY_SHELLS.csv", "T468_ENVELOPE_MODEL_METRICS.csv"]}},
        {"id": "validation", "label": "T468 independent validation", "path": f"{HERE}/results/T468_VALIDATION.json", "query": {"language": "python", "description": "Independent validation of grain, fit sufficiency, correlations, null probabilities, holdout models, thresholds and claim boundaries.", "executed_at": generated, "tables_used": ["T468_VALIDATION.json"]}},
        {"id": "t467", "label": "T467 raw geometry display extract", "path": "analysis/irrationality_di_ara/T467_light_cone_scour_occupation_equivalence/results/T467_RAW_HEATMAP.csv", "query": {"language": "python", "description": "Bounded physical-coordinate display sample from the same reviewed DEM source; no T467 cone fit is reused as evidence for T468.", "executed_at": generated, "tables_used": ["T467_RAW_HEATMAP.csv"]}},
    ]

    cards = [
        {"id": "experiments", "description": "Matched independently restarted 3D experiments, not repeated scans of one bed.", "dataset": "headline", "sourceId": "paper", "metrics": [{"label": "Physical experiments", "field": "experiments", "format": "number"}]},
        {"id": "radius_rho", "description": "Rank relation between physical exposure duration and median parent-relative shell reach.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Radius–time Spearman ρ", "field": "radius_rho", "format": "number"}]},
        {"id": "dominance", "description": "Fraction of adequately shared earlier/later sector comparisons in which the later shell is outward or within 5 mm.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "All-pairs outward dominance", "field": "dominance", "format": "percent"}]},
        {"id": "chronology", "description": "One-sided empirical probability from 5,000 complete stage-order shuffles.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Chronology-shuffle p", "field": "chronology_p", "format": "number"}]},
        {"id": "coherence", "description": "Median cross-stage correlation of normalized parent-relative angular shell profiles.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Directional memory", "field": "coherence", "format": "number"}]},
        {"id": "forecast", "description": "Holdout RMSE reduction of the best development-frozen growth law versus no growth.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Late-envelope improvement", "field": "forecast_improvement", "format": "percent"}]},
        {"id": "checks", "description": "Standalone reconstruction and methodology checks.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Independent checks", "field": "checks", "format": "number", "suffix": "/20"}]},
    ]

    charts = [
        chart("raw_5min", "Raw bed geometry — 5 minutes", "scatter", "Physical x/y metres; colour is observed erosion depth. Parent-relative shells are not yet imposed.", "raw_5min", "t467", ("x_m", "quantitative", "x (m)"), ("y_m", "quantitative", "y (m)"), ("depth_cm", "quantitative", "erosion depth (cm)"), "relationship", palette={"kind": "sequential", "name": "blue"}),
        chart("raw_24h", "Raw bed geometry — 24 hours", "scatter", "The cavity broadens and remains strongly directional around the multi-part foundation.", "raw_24h", "t467", ("x_m", "quantitative", "x (m)"), ("y_m", "quantitative", "y (m)"), ("depth_cm", "quantitative", "erosion depth (cm)"), "relationship", palette={"kind": "sequential", "name": "blue"}),
        chart("raw_11d", "Raw bed geometry — 11 days", "scatter", "The mature cavity is broad and anisotropic; no clean circle is assumed from the image.", "raw_11d", "t467", ("x_m", "quantitative", "x (m)"), ("y_m", "quantitative", "y (m)"), ("depth_cm", "quantitative", "erosion depth (cm)"), "relationship", palette={"kind": "sequential", "name": "blue"}),
        chart("shell_xy", "Parent-relative boundary arcs at three maturities", "scatter", "Every point is a five-degree sector boundary deeper than 2 mm. Missing directions remain missing.", "representative", "results", ("x_m", "quantitative", "parent-relative x reach (m)"), ("y_m", "quantitative", "parent-relative y reach (m)"), ("series", "nominal", "matched maturity"), "relationship", reference_lines=[{"axis": "x", "value": 0, "label": "parent axis", "lineStyle": "dashed", "color": "neutral"}, {"axis": "y", "value": 0, "label": "parent axis", "lineStyle": "dashed", "color": "neutral"}]),
        chart("angular_shells", "Angular shell reach at selected maturities", "scatter", "Radius is measured from the same fixed parent. The observed relation is an arc/wedge, not 360° coverage.", "angular", "results", ("angle_deg", "quantitative", "angle around fixed parent (degrees)"), ("radius_m", "quantitative", "shell reach (m)"), ("series", "nominal", "matched maturity"), "relationship"),
        chart("silhouette", "Stacked median shell silhouette", "line", "Positive and negative reach are the same stage shell plotted on both sides of the parent vector; log exposure only spreads the view.", "silhouette", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("radius_m", "quantitative", "signed median shell reach (m)"), ("series", "nominal", "silhouette side"), "trend", reference_lines=[{"axis": "y", "value": 0, "label": "parent vector", "lineStyle": "solid", "color": "neutral"}]),
        chart("maturity", "Shell reach and resolved area across maturity", "line", "Both coordinates are expressed as a fraction of the 11-day value; neither is forced to be monotonic.", "maturity", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("fraction_final", "quantitative", "fraction of 11-day value"), ("series", "nominal", "shell coordinate"), "trend", reference_lines=[{"axis": "y", "value": 1, "label": "11-day reference", "lineStyle": "dashed", "color": "neutral"}]),
        chart("adjacent", "Outward fraction between adjacent matched maturities", "bar", "Primary transitions share at least 12 sectors; sparse transitions remain visible but descriptive.", "adjacent", "results", ("transition", "nominal", "matched transition"), ("outward_fraction", "quantitative", "outward / within-5-mm fraction"), ("eligibility", "nominal", "sector coverage"), "comparison", reference_lines=[{"axis": "y", "value": 0.5, "label": "half the shared sectors", "lineStyle": "dashed", "color": "neutral"}]),
        chart("increments", "Angular boundary change between adjacent stages", "scatter", "Point colour is later minus earlier reach in centimetres; transition index follows chronological order from bottom to top.", "increments", "results", ("angle_deg", "quantitative", "parent-relative angle (degrees)"), ("transition_order", "quantitative", "adjacent transition index"), ("delta_cm", "quantitative", "later minus earlier reach (cm)"), "relationship", palette={"kind": "diverging", "name": "blueOrange"}),
        chart("shell_models", "Resolved shell-model error by maturity", "line", "Only fits with at least twice as many sectors as coefficients are shown. Lower normalized radius RMSE is better.", "shell_models", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("nrmse", "quantitative", "normalized shell-radius RMSE"), ("series", "nominal", "angular shell model"), "trend"),
        chart("centre_drift", "Free shell-centre drift from the fixed parent", "line", "A value near one means the fitted local shell centre is displaced by roughly one median shell radius from the parent.", "stage", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("free_center_drift_fraction", "quantitative", "centre drift / median radius"), ("split", "nominal", "development / holdout"), "trend", reference_lines=[{"axis": "y", "value": 1, "label": "one shell radius", "lineStyle": "dashed", "color": "neutral"}]),
        chart("anchors", "Anchor comparison: cross-stage directional memory", "bar", "The fixed parent preserves slightly more angular-profile coherence than the outcome-fitted apex and clearly more than a fixed offset anchor.", "anchors", "results", ("anchor", "nominal", "anchor rule"), ("cross_stage_coherence", "quantitative", "median profile coherence"), None, "comparison"),
        chart("envelope_predictions", "Development-frozen envelope predictions", "line", "Models are fitted only through 36 hours; late stages remain untouched. Linear and logarithmic predictions are nearly tied.", "predictions", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("radius_m", "quantitative", "median shell reach (m)"), ("series", "nominal", "observed or model"), "trend"),
        chart("envelope_rmse", "Holdout error of competing envelope laws", "bar", "Lower error is better across five complete late experiments. Absolute errors remain large even for the winner.", "envelope_models", "results", ("model", "nominal", "growth law"), ("holdout_rmse_m", "quantitative", "late-stage RMSE (m)"), ("model_class", "nominal", "growth or baseline"), "comparison"),
        chart("chronology_null", "Stage-order shuffle control", "bar", "The vertical reference described in the adjacent text is the observed 0.640 dominance; only 3.48% of shuffled orders meet or exceed it.", "chronology_hist", "results", ("bin_mid", "quantitative", "shuffled all-pairs dominance"), ("count", "quantitative", "shuffle count"), None, "distribution", reference_lines=[{"axis": "x", "value": result["all_pairs_dominance"], "label": "observed chronology", "lineStyle": "solid", "color": "neutral"}]),
        chart("rotation_null", "Independent angular-rotation control", "bar", "Rotating every stage independently destroys a shared directional frame; only 4.60% of controls retain as much coherence.", "rotation_hist", "results", ("bin_mid", "quantitative", "rotated profile coherence"), ("count", "quantitative", "shuffle count"), None, "distribution", reference_lines=[{"axis": "x", "value": result["profile_coherence"], "label": "observed directional memory", "lineStyle": "solid", "color": "neutral"}]),
        chart("threshold", "The maturity signal strengthens at deeper active boundaries", "line", "At 1 mm the radius ordering nearly vanishes; 2 and 5 mm retain stronger expansion and chronology.", "sensitivity", "results", ("threshold_mm", "quantitative", "erosion threshold (mm)"), ("value", "quantitative", "correlation / fraction"), ("series", "nominal", "geometry metric"), "trend"),
    ]

    tables = [
        table("address", "Exact relational address", "Parent, child shell, maturity, local apex and accumulated envelope remain separate identities.", "address", "protocol", "Role", [{"field": "Role", "label": "Role"}, {"field": "Physical identity", "label": "Physical identity"}, {"field": "Measurement", "label": "Measurement"}, {"field": "Boundary", "label": "Claim boundary"}]),
        table("ladder", "What T468 recovered", "The evidence ladder prevents ensemble ordering from being promoted into a directly observed water-cycle mechanism.", "ladder", "results", "Level", [{"field": "Level", "label": "Evidence level"}, {"field": "Finding", "label": "Finding"}, {"field": "Evidence", "label": "Evidence"}, {"field": "Permitted reading", "label": "Permitted reading"}]),
        table("stage", "Every stage and its shell geometry", "Coverage, reach, area, distortion and local-centre drift are shown in physical units.", "stage", "results", "hours", [{"field": "stage", "label": "Stage"}, {"field": "hours", "label": "Hours", "format": "number"}, {"field": "split", "label": "Split"}, {"field": "valid_sectors", "label": "Valid sectors", "format": "number"}, {"field": "coverage_fraction", "label": "Angular coverage", "format": "percent"}, {"field": "median_radius_m", "label": "Median radius m", "format": "number"}, {"field": "shell_area_m2", "label": "Resolved area m²", "format": "number"}, {"field": "anisotropy_q90_q10", "label": "Q90/Q10 reach", "format": "number"}, {"field": "circle_nrmse", "label": "Circle NRMSE", "format": "number"}, {"field": "order2_nrmse", "label": "Order-2 NRMSE", "format": "number"}, {"field": "order5_nrmse", "label": "Order-5 NRMSE", "format": "number"}, {"field": "free_center_drift_fraction", "label": "Centre drift / radius", "format": "number"}]),
        table("anchors", "Anchor control ledger", "The fitted apex increases coverage and nesting but is located from the outcome; the fixed parent remains the independent test.", "anchors", "results", "anchor", [{"field": "anchor", "label": "Anchor"}, {"field": "median_circle_nrmse", "label": "Median circle NRMSE", "format": "number"}, {"field": "cross_stage_coherence", "label": "Cross-stage coherence", "format": "number"}, {"field": "all_pairs_dominance", "label": "All-pairs dominance", "format": "percent"}, {"field": "median_coverage_fraction", "label": "Median coverage", "format": "percent"}]),
        table("adjacent", "Adjacent transition ledger", "Only rows with at least 12 shared sectors contribute to the primary 73.1% median.", "adjacent", "results", "transition", [{"field": "transition", "label": "Transition"}, {"field": "common_sectors", "label": "Shared sectors", "format": "number"}, {"field": "primary_eligible", "label": "Primary eligible"}, {"field": "outward_fraction", "label": "Outward fraction", "format": "percent"}, {"field": "median_delta_m", "label": "Median Δ radius m", "format": "number", "semantic": "movement"}]),
        table("envelope", "Envelope model ledger", "All models are frozen on the first ten stages and scored on five complete late experiments.", "envelope_models", "results", "holdout_rmse_m", [{"field": "model", "label": "Model"}, {"field": "development_rmse_m", "label": "Development RMSE m", "format": "number"}, {"field": "holdout_rmse_m", "label": "Holdout RMSE m", "format": "number"}, {"field": "holdout_mae_m", "label": "Holdout MAE m", "format": "number"}, {"field": "improvement_vs_no_growth", "label": "Improvement vs no growth", "format": "percent", "semantic": "movement"}, {"field": "parameters", "label": "Frozen parameters"}]),
        table("threshold", "Threshold sensitivity ledger", "The shallow 1 mm boundary does not reproduce the primary radius ordering.", "threshold", "results", "threshold_mm", [{"field": "threshold_mm", "label": "Threshold mm", "format": "number"}, {"field": "radius_time_spearman", "label": "Radius–time ρ", "format": "number"}, {"field": "area_time_spearman", "label": "Area–time ρ", "format": "number"}, {"field": "all_pairs_dominance", "label": "All-pairs dominance", "format": "percent"}, {"field": "median_order2_nrmse", "label": "Median order-2 NRMSE", "format": "number"}, {"field": "median_coverage_fraction", "label": "Median coverage", "format": "percent"}]),
        table("validation", "Independent validation ledger", "All 20 reconstruction, fit-sufficiency, null, model, sensitivity and claim-boundary checks pass.", "validation", "validation", "severity", [{"field": "check", "label": "Check"}, {"field": "outcome", "label": "Outcome"}, {"field": "severity", "label": "Severity"}, {"field": "evidence", "label": "Evidence"}]),
    ]

    title = "T468 — Parent-Coupled Ripple Shells and the Cone Envelope"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": "## Technical summary\n\n**A maturity-ordered, directionally persistent erosion envelope is recoverable from the fixed parent, but it is a narrow distorted shell sector rather than a clean complete circle.** Median radius and resolved area rise with duration (`Spearman ρ=0.621` and `0.711`). Later shells dominate earlier ones across `64.0%` of adequately shared directions, beyond 96.5% of shuffled stage orders (`p=0.0348`). The normalized angular profile retains cross-stage memory `0.460`, beyond 95.4% of independently rotated controls (`p=0.0460`).\n\nThe geometric correction matters: on nine sufficiently observed stages, an order-two distortion reduces parent-circle error by a paired median `67.8%`. Yet only five stages resolve the flexible order-five ceiling, which still removes `47.5%` of the remaining paired error. The result is therefore compatible with **parent anchor → repeated distorted boundary displacement → accumulated tapered envelope**, but it does not recover a complete spherical shell or observe an individual ripple cycle. The 3D stages are separate experiments."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["experiments", "radius_rho", "dominance", "chronology", "coherence", "forecast", "checks"]},
        {"id": "address_text", "type": "markdown", "sourceId": "protocol", "body": "## The tested geometry now matches the proposed relational scale\n\nT467 treated the whole cavity as a filled cone. T468 fixes the complex pier as the parent, extracts the active erosion boundary as the child shell, and stacks those shells across maturity to obtain the outer envelope. The parent, stage-fitted local apex and accumulated cone-like silhouette are kept separate so a good local fit cannot silently replace the independent parent test."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "ladder_block", "type": "table", "tableId": "ladder", "layout": "full"},
        {"id": "raw_text_1", "type": "markdown", "sourceId": "t467", "body": "## The raw bed is directional before any shell is fitted\n\nAt five minutes the physically resolved erosion is already localized around the multi-part obstruction. This view is a bounded display of the source XYZ surface, not a normalized ARA projection."},
        {"id": "raw_5min_block", "type": "chart", "chartId": "raw_5min", "layout": "full"},
        {"id": "raw_text_2", "type": "markdown", "sourceId": "t467", "body": "By 24 hours the disturbed region is broader and visibly multi-lobed. A single complete circle would already discard the pier and flow asymmetry that the corrected hypothesis calls distortion."},
        {"id": "raw_24h_block", "type": "chart", "chartId": "raw_24h", "layout": "full"},
        {"id": "raw_text_3", "type": "markdown", "sourceId": "t467", "body": "At 11 days the mature cavity remains anisotropic. The question is therefore whether its boundary has a persistent parent-relative organization, not whether the raw bed looks perfectly circular."},
        {"id": "raw_11d_block", "type": "chart", "chartId": "raw_11d", "layout": "full"},
        {"id": "shell_text", "type": "markdown", "sourceId": "results", "body": "## The fixed parent sees directional arcs; the local child sees the fuller cavity\n\nThe parent-relative points occupy a wedge because the dominant erosion component sits directionally away from the pier centre. Median parent coverage is only `25.4%` of the 72 angular sectors. Recentring on the stage-fitted erosion apex raises median coverage to `89.3%`, but that centre comes from the outcome. This is why the fixed parent remains primary while the apex is interpreted as the local child centre."},
        {"id": "shell_xy_block", "type": "chart", "chartId": "shell_xy", "layout": "full"},
        {"id": "angular_text", "type": "markdown", "sourceId": "results", "body": "The angular view makes the same fact explicit: each maturity exposes only the part of the shell occupied by the selected connected cavity. Missing directions are not interpolated into a fictional circle."},
        {"id": "angular_shells_block", "type": "chart", "chartId": "angular_shells", "layout": "full"},
        {"id": "silhouette_text", "type": "markdown", "sourceId": "results", "body": "## Stacking the stage shells creates the tapered envelope\n\nThe two-sided silhouette mirrors each stage's median reach around the parent vector. It widens overall but contains contractions because the matched experiments are independent realizations and because local branches redistribute occupation. The plotted log-time axis is only a viewing aid; all calculations use physical hours."},
        {"id": "silhouette_block", "type": "chart", "chartId": "silhouette", "layout": "full"},
        {"id": "maturity_text", "type": "markdown", "sourceId": "results", "body": "Radius and resolved area are related but not identical maturity coordinates. Area orders more strongly with duration (`ρ=0.711`) than the median reach (`ρ=0.621`), consistent with an envelope that can fill or redistribute while its median edge fluctuates."},
        {"id": "maturity_block", "type": "chart", "chartId": "maturity", "layout": "full"},
        {"id": "chronology_text", "type": "markdown", "sourceId": "results", "body": "## Chronology is visible statistically, not as uniform frame-to-frame expansion\n\nAcross all eligible earlier/later comparisons, later boundaries are outward or within one 5 mm raster cell `64.0%` of the time. Five adjacent transitions have at least 12 common sectors; their median is `73.1%`. The angular increment map also shows genuine local retractions. The result is an ordered push/pull envelope, not a one-way expanding balloon."},
        {"id": "adjacent_block", "type": "chart", "chartId": "adjacent", "layout": "full"},
        {"id": "increment_text", "type": "markdown", "sourceId": "results", "body": "Each heatmap row compares one matched maturity with the next. Alternating positive and negative sectors are the local branch-level irregularity hidden by the aggregate 64% outward score."},
        {"id": "increments_block", "type": "chart", "chartId": "increments", "layout": "full"},
        {"id": "chronology_null_text", "type": "markdown", "sourceId": "results", "body": "The chronology control shuffles complete stage identities without changing any shell. Only `3.48%` of shuffled orders are at least as outward-dominant as the observed order, so the maturity relation is unlikely to be a sorting illusion."},
        {"id": "chronology_null_block", "type": "chart", "chartId": "chronology_null", "layout": "full"},
        {"id": "distortion_text", "type": "markdown", "sourceId": "results", "body": "## Low-order distortion is real, but it is not the whole shell\n\nA constant parent-centred radius is insufficient. On nine stages with enough observed sectors, the order-two model gives a paired median `67.8%` reduction in normalized error. On the five stages that also resolve order five, the flexible envelope removes another `47.5%` of the remaining paired error. That is partial support for a distorted sphere-derived boundary plus clear evidence for additional child branching."},
        {"id": "shell_models_block", "type": "chart", "chartId": "shell_models", "layout": "full"},
        {"id": "centre_text", "type": "markdown", "sourceId": "results", "body": "The free local shell centre is usually displaced substantially from the fixed parent. That is the measurable difference between the larger anchor and the child cavity around which a more complete local boundary can be drawn."},
        {"id": "centre_drift_block", "type": "chart", "chartId": "centre_drift", "layout": "full"},
        {"id": "anchor_text", "type": "markdown", "sourceId": "results", "body": "The fixed parent has the strongest cross-stage directional memory (`0.460`), narrowly above the outcome-fitted apex (`0.442`) and clearly above a fixed 20 cm offset (`0.355`). The fitted apex has stronger apparent nesting, but its position is learned from each erosion outcome."},
        {"id": "anchors_block", "type": "chart", "chartId": "anchors", "layout": "full"},
        {"id": "anchors_table_block", "type": "table", "tableId": "anchors", "layout": "full"},
        {"id": "rotation_text", "type": "markdown", "sourceId": "results", "body": "Independent angular rotation keeps every stage's radius distribution but destroys their shared direction. Only `4.60%` of those controls retain as much profile coherence as the fixed frame, supporting a persistent parent/flow distortion rather than arbitrary arcs."},
        {"id": "rotation_block", "type": "chart", "chartId": "rotation_null", "layout": "full"},
        {"id": "forecast_text", "type": "markdown", "sourceId": "results", "body": "## The outer taper transfers, but no unique cone law is recovered\n\nThe physical-time linear model has the best late-stage RMSE (`0.414 m`) and improves `26.3%` over no growth (`0.561 m`). The logarithmic model is effectively tied (`0.414 m`), and the absolute errors are large. This supports a widening envelope while rejecting the stronger statement that its edge is known to be an exact straight cone."},
        {"id": "predictions_block", "type": "chart", "chartId": "envelope_predictions", "layout": "full"},
        {"id": "envelope_rmse_block", "type": "chart", "chartId": "envelope_rmse", "layout": "full"},
        {"id": "envelope_table_block", "type": "table", "tableId": "envelope", "layout": "full"},
        {"id": "threshold_text", "type": "markdown", "sourceId": "results", "body": "## The lineage is clearest in the deeper active boundary\n\nAt 1 mm, radius–time correlation is only `0.057` and dominance `0.540`. At 2 mm they rise to `0.621` and `0.640`; at 5 mm to `0.746` and `0.736`. This is not full threshold invariance. It locates the ordered geometry in the deeper active erosion child, while the shallow apron behaves as a different occupation layer—the same core/apron split seen in T467."},
        {"id": "threshold_block", "type": "chart", "chartId": "threshold", "layout": "full"},
        {"id": "threshold_table_block", "type": "table", "tableId": "threshold", "layout": "full"},
        {"id": "stage_text", "type": "markdown", "sourceId": "results", "body": "## Every stage remains auditable\n\nThe exact sector coverage, radius, area, anisotropy, resolved harmonic errors and centre drift are retained below. Sparse stages are not allowed to produce underdetermined harmonic successes."},
        {"id": "stage_table_block", "type": "table", "tableId": "stage", "layout": "full"},
        {"id": "adjacent_table_block", "type": "table", "tableId": "adjacent", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "validation", "body": "## Independent validation: share with caveats\n\nAll `20/20` checks pass: source grain, split, boundary keys, fit sufficiency, rank correlations, both permutation probabilities, eligible-transition rules, holdout model arithmetic, threshold rows, anchor controls and the prohibition on a cycle-level claim. The validation status means the calculations are internally reproducible; it does not remove the separate-experiment limitation."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Recommended next test\n\nUse a simple foot-like or cylindrical obstruction with **repeat surface imaging of the same bed**. Freeze the parent and flow vector independently, recover every boundary increment, and test whether the increments are locally circular or semicircular before stacking them. Predict the next observed boundary from prior cycles, then compare the generated envelope with a direct cone, an advected ellipse, a diffusion front and a flexible branch model.\n\nThat is the first test capable of distinguishing a genuine ripple-built cone from the ensemble maturation pattern recovered here."},
        {"id": "questions_text", "type": "markdown", "body": "## Further questions\n\n- Does the narrow parent-relative arc align with the documented flow axis or with one specific pier/pile child?\n- Does a simple obstruction increase parent-sector coverage while preserving the chronology and rotation results?\n- Is the 1 mm shallow layer deposition/reworking rather than the same active erosion boundary?\n- Do directly observed cycle increments retain the same order-two distortion before higher-order branches appear?"},
    ]

    datasets = {
        "headline": records(headline),
        "address": records(address),
        "ladder": records(ladder),
        "raw_5min": records(raw_sets["raw_5min"]),
        "raw_24h": records(raw_sets["raw_24h"]),
        "raw_11d": records(raw_sets["raw_11d"]),
        "representative": records(representative),
        "angular": records(angular),
        "silhouette": records(silhouette),
        "maturity": records(maturity),
        "adjacent": records(adjacent),
        "increments": records(increments),
        "shell_models": records(shell_models),
        "stage": records(stage_table),
        "anchors": records(anchor_table),
        "predictions": records(predictions),
        "envelope_models": records(envelope_table),
        "chronology_hist": records(chronology_hist),
        "rotation_hist": records(rotation_hist),
        "sensitivity": records(sensitivity_long),
        "threshold": records(threshold_table),
        "validation": records(validation_table),
    }

    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Visual-first test of parent-coupled scour boundary shells, chronology, directional memory, angular distortion, accumulated taper, holdout transfer and source limitations.",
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
    output = RESULTS / "artifact.json"
    output.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(output)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={output.stat().st_size}")


if __name__ == "__main__":
    main()
