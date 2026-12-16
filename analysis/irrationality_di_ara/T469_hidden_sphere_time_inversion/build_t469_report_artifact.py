"""Build the visual-first portable T469 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
HERE = "analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T469 bounded reviewed snapshot",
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


def histogram(frame: pd.DataFrame, field: str, bins: int, label: str) -> pd.DataFrame:
    values = frame[field].dropna().to_numpy(float)
    counts, edges = np.histogram(values, bins=bins)
    return pd.DataFrame({
        "bin": [f"{left:.3f}–{right:.3f}" for left, right in zip(edges[:-1], edges[1:])],
        "midpoint": (edges[:-1] + edges[1:]) / 2,
        "count": counts,
        "series": label,
    })


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T469_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T469_VALIDATION.json").read_text(encoding="utf-8"))
    stage = pd.read_csv(RESULTS / "T469_STAGE_GEOMETRY.csv")
    models = pd.read_csv(RESULTS / "T469_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T469_MODEL_PREDICTIONS.csv")
    inverse = pd.read_csv(RESULTS / "T469_INVERSE_DEPTH.csv")
    inverse_metrics = pd.read_csv(RESULTS / "T469_INVERSE_METRICS.csv")
    phase = pd.read_csv(RESULTS / "T469_PHASE_COORDINATES.csv")
    ideal = pd.read_csv(RESULTS / "T469_IDEAL_COORDINATE.csv")
    curves = pd.read_csv(RESULTS / "T469_MODEL_CURVES.csv")
    directional = pd.read_csv(RESULTS / "T469_DIRECTIONAL_EFFECTIVE_SCALE.csv")
    bootstrap = pd.read_csv(RESULTS / "T469_SPHERE_BOOTSTRAP.csv")
    pairing = pd.read_csv(RESULTS / "T469_HOLDOUT_PAIRING_NULL.csv")
    scale_control = pd.read_csv(RESULTS / "T469_SCALE_MIXING_CONTROL.csv")
    threshold_models = pd.read_csv(RESULTS / "T469_THRESHOLD_MODEL_METRICS.csv")

    fixed_s = result["fixed_sphere_S_m"]
    headline = pd.DataFrame([{
        "experiments": result["source_experiments"],
        "fixed_S_m": fixed_s,
        "holdout_improvement": result["fixed_sphere_improvement_vs_no_growth"],
        "pairing_p": result["holdout_pairing_empirical_p"],
        "maximum_T": result["maximum_observed_T_h_over_S"],
        "development_S_cv": result["development_effective_S_cv"],
        "checks": validation["checks_passed"],
    }])

    definitions = pd.DataFrame([
        {"Symbol": "h", "ARA role": "Visible indentation depth / candidate Time-facing traversal", "Physical measurement": "Maximum depth of the selected local connected erosion component", "Scale rule": "Local child"},
        {"Symbol": "r", "ARA role": "Visible connection/circumference coordinate", "Physical measurement": "Median apex-centred rim radius of the same erosion component", "Scale rule": "Same local child as h"},
        {"Symbol": "S", "ARA role": "Candidate hidden parent sphere scale", "Physical measurement": "Development-frozen latent parameter; not directly observed", "Scale rule": "Must transfer across stages"},
        {"Symbol": "C=r/S", "ARA role": "Normalized connection coordinate", "Physical measurement": "Local rim divided by frozen S", "Scale rule": "0–1 on a cap"},
        {"Symbol": "T=h/S", "ARA role": "Candidate normalized Time coordinate", "Physical measurement": "Local depth divided by frozen S", "Scale rule": "0 contact, 1 ridge, 2 reclosure"},
        {"Symbol": "L", "ARA role": "Parent-to-child coupling displacement", "Physical measurement": "Distance from fixed pier parent to fitted erosion apex", "Scale rule": "Separate modifier; never substituted for r"},
        {"Symbol": "R_parent", "ARA role": "Larger parent-relative reach", "Physical measurement": "T468 radius measured from the fixed pier centre", "Scale rule": "Wrong-scale control when paired with local h"},
    ])

    ladder = pd.DataFrame([
        {"Level": "1 · same-scale relation", "Finding": "Recovered", "Evidence": "Local rim and local depth form the best frozen late-radius model", "Permitted reading": "The cavity contains a transferable shallow-cap relation"},
        {"Level": "2 · correct pairing", "Finding": "Supported", "Evidence": "Exact five-stage permutation p=0.0167", "Permitted reading": "Late depth and rim are not arbitrarily matched"},
        {"Level": "3 · unique sphere topology", "Finding": "Unresolved", "Evidence": "Sphere and paraboloid differ by only 0.77 mm RMSE", "Permitted reading": "Only local curvature is visible"},
        {"Level": "4 · one fixed sphere scale", "Finding": "Not recovered", "Evidence": "Development S_i CV=0.768; threshold S changes 1.020→0.274 m", "Permitted reading": "Curvature scale is layered or distorted"},
        {"Level": "5 · Phase-A branch", "Finding": "Compatible", "Evidence": "Every T<0.285; Phase B inverse is ten times worse", "Permitted reading": "The observed cap is on the opening side"},
        {"Level": "6 · ridge / reclosure", "Finding": "Not observed", "Evidence": "No T reaches 1", "Permitted reading": "No handover landmark is present in this cut"},
        {"Level": "7 · physical Time parent", "Finding": "Not established", "Evidence": "Independent matched beds and latent fitted S", "Permitted reading": "A candidate coordinate rule, not a physical identity proof"},
    ])

    stage_long = pd.concat([
        stage[["stage", "hours", "log10_hours", "split", "h_m"]].rename(columns={"h_m": "value_m"}).assign(series="maximum depth h"),
        stage[["stage", "hours", "log10_hours", "split", "r_m"]].rename(columns={"r_m": "value_m"}).assign(series="local rim radius r"),
    ], ignore_index=True)

    s_history = pd.concat([
        stage[["stage", "hours", "log10_hours", "split", "effective_S_m"]].rename(columns={"effective_S_m": "S_m"}).assign(series="stage-implied Sᵢ (diagnostic)"),
        stage[["stage", "hours", "log10_hours", "split"]].assign(S_m=fixed_s, series="development-frozen S"),
    ], ignore_index=True)

    selected_models = ["fixed hidden sphere", "paraboloid", "parent-coupled sphere", "no-growth baseline"]
    prediction_chart = predictions[predictions.model.isin(selected_models)][["stage", "hours", "log10_hours", "split", "series", "predicted_r_m"]].rename(columns={"predicted_r_m": "radius_m"})
    observed_prediction = stage[["stage", "hours", "log10_hours", "split", "r_m"]].rename(columns={"r_m": "radius_m"}).assign(series="observed local rim")
    prediction_chart = pd.concat([observed_prediction, prediction_chart], ignore_index=True)

    shape_points = stage[["stage", "h_m", "r_m", "split", "hours"]].copy()
    shape_points["series"] = shape_points["split"].map({"development": "development experiment", "holdout": "untouched holdout"})

    inverse_holdout = inverse[(inverse["split"] == "holdout") & (inverse["model"] == "fixed hidden sphere")].copy()
    inverse_holdout["series"] = inverse_holdout["branch"]
    inverse_holdout["observed_label"] = inverse_holdout["stage"]
    inverse_bar = inverse_metrics[inverse_metrics["split"] == "holdout"].copy()
    inverse_bar["model_branch"] = inverse_bar["model"] + " · " + inverse_bar["branch"].str.replace(" / ", " ", regex=False)

    phase_ideal = ideal.iloc[::3].rename(columns={"C": "C_coordinate", "T": "T_coordinate"}).copy()
    phase_ideal["series"] = "ideal " + phase_ideal["branch"].str.replace(" / ", " ", regex=False)
    phase_observed = phase[["stage", "split", "C_r_over_S", "T_h_over_S"]].rename(columns={"C_r_over_S": "C_coordinate", "T_h_over_S": "T_coordinate"}).copy()
    phase_observed["series"] = phase_observed["split"].map({"development": "observed development", "holdout": "observed holdout"})
    phase_plot = pd.concat([phase_ideal[["C_coordinate", "T_coordinate", "series"]], phase_observed[["C_coordinate", "T_coordinate", "series"]]], ignore_index=True)

    closure = phase[["stage", "hours", "log10_hours", "split", "closure_residual", "T_reconstruction_error"]].copy()
    closure_long = pd.concat([
        closure[["stage", "hours", "log10_hours", "split", "closure_residual"]].rename(columns={"closure_residual": "value"}).assign(series="circle closure residual"),
        closure[["stage", "hours", "log10_hours", "split", "T_reconstruction_error"]].rename(columns={"T_reconstruction_error": "value"}).assign(series="T reconstruction error"),
    ], ignore_index=True)

    directional_subset = directional[directional.stage.isin(["5 min", "12 h", "11 d"])].copy()
    directional_subset["series"] = directional_subset["stage"]

    pairing_hist = histogram(pairing, "rmse_m", 18, "permuted depth labels")
    bootstrap_hist = histogram(bootstrap, "S_m", 24, "whole-stage bootstrap")

    threshold_chart = threshold_models.copy()
    threshold_chart["series"] = threshold_chart["model"]
    threshold_s = threshold_models[threshold_models.model.eq("fixed hidden sphere")].copy()
    threshold_s["series"] = "development-frozen sphere scale"

    scale_long = pd.concat([
        scale_control[["stage", "hours", "log10_hours", "split", "h_m", "r_m"]].rename(columns={"r_m": "radius_m"}).assign(series="local child rim"),
        scale_control[["stage", "hours", "log10_hours", "split", "h_m", "parent_radius_m"]].rename(columns={"parent_radius_m": "radius_m"}).assign(series="fixed-parent reach (wrong-scale control)"),
    ], ignore_index=True)

    validation_table = pd.DataFrame([{
        "check": item["check"],
        "outcome": "PASS" if item["passed"] else "FAIL",
        "severity": item["severity"],
        "evidence": json.dumps(item["evidence"], separators=(",", ":"))[:700],
    } for item in validation["checks"]])

    stage_table = stage[["stage", "hours", "split", "h_m", "r_m", "effective_S_m", "parent_child_L_m", "parent_radius_m", "valid_directions", "anisotropy_ratio"]].merge(
        phase[["stage", "C_r_over_S", "T_h_over_S", "closure_residual"]], on="stage", validate="one_to_one"
    )
    model_table = models[["model", "model_class", "development_rmse_m", "holdout_rmse_m", "holdout_mae_m", "improvement_vs_no_growth", "holdout_valid", "parameters"]].copy()
    threshold_table = threshold_models[["threshold_mm", "model", "holdout_rmse_m", "improvement_vs_no_growth", "holdout_pairing_p", "S_m", "power_p", "development_S_cv"]].copy()

    sources = [
        {"id": "numpiers", "label": "FEUP NUMPIERS experimental database", "url": "https://www.fe.up.pt/numpiers/NUMPIERSDB/doku.php?id=start", "query": {"language": "files", "description": "Official public source page and raw photogrammetric DEM archive for 15 complex-pier scour experiments.", "executed_at": generated, "tables_used": ["dem_xyz.7z", "bed_profiles.7z", "scour_depths_t.7z", "v_ve_t_te_ds_dse.7z"]}},
        {"id": "paper", "label": "Ramos et al. (2015), Characterization of the scour cavity evolution around a complex bridge pier", "url": "https://doi.org/10.1080/23249676.2015.1090353", "query": {"language": "publication", "description": "Peer-reviewed experimental design and matched stop-time interpretation.", "executed_at": generated, "tables_used": ["Journal of Applied Water Engineering and Research 4(2):128-137"]}},
        {"id": "protocol", "label": "T469 frozen protocol", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Pre-result scale lock, models, holdout scores, controls, thresholds, interpretation ladder and claim boundary.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md"]}},
        {"id": "results", "label": "T469 reviewed geometry and model outputs", "path": f"{HERE}/results/T469_RESULT.json", "query": {"language": "python", "description": "Same-scale cap reconstruction, named alternatives, inverse branches, exact pairing control, bootstrap and threshold reruns.", "executed_at": generated, "tables_used": ["T469_RESULT.json", "T469_STAGE_GEOMETRY.csv", "T469_MODEL_METRICS.csv", "T469_PHASE_COORDINATES.csv"]}},
        {"id": "validation", "label": "T469 independent validation", "path": f"{HERE}/results/T469_VALIDATION.json", "query": {"language": "python", "description": "Independent reconstruction of grain, scales, model scores, null probability, phase geometry, thresholds and claim restrictions.", "executed_at": generated, "tables_used": ["T469_VALIDATION.json"]}},
        {"id": "t467", "label": "T467 local cavity geometry", "path": "analysis/irrationality_di_ara/T467_light_cone_scour_occupation_equivalence/results/T467_SOURCE_PROFILE.csv", "query": {"language": "python", "description": "Audited local apex, maximum depth and apex-centred rim radius for each selected connected erosion component.", "executed_at": generated, "tables_used": ["T467_SOURCE_PROFILE.csv", "T467_ANGLE_METRICS.csv"]}},
        {"id": "t468", "label": "T468 fixed-parent boundary geometry", "path": "analysis/irrationality_di_ara/T468_parent_coupled_ripple_envelope/results/T468_STAGE_METRICS.csv", "query": {"language": "python", "description": "Fixed-parent reach retained only as coupling context and a wrong-scale control.", "executed_at": generated, "tables_used": ["T468_STAGE_METRICS.csv"]}},
    ]

    cards = [
        {"id": "experiments", "description": "Matched independently restarted 3D scour experiments; ten development and five holdout.", "dataset": "headline", "sourceId": "paper", "metrics": [{"label": "Physical experiments", "field": "experiments", "format": "number"}]},
        {"id": "fixed_s", "description": "Single hidden-sphere scale frozen on the first ten experiments.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Frozen S", "field": "fixed_S_m", "format": "number", "suffix": " m"}]},
        {"id": "improvement", "description": "Late-radius RMSE reduction relative to holding the development median fixed.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Holdout improvement", "field": "holdout_improvement", "format": "percent"}]},
        {"id": "pairing", "description": "Exact probability among all 120 assignments of five holdout depths to five radii.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Pairing p", "field": "pairing_p", "format": "number"}]},
        {"id": "max_t", "description": "Largest observed normalized depth; the proposed ridge is T=1.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Maximum observed T", "field": "maximum_T", "format": "number"}]},
        {"id": "s_cv", "description": "Coefficient of variation of stage-implied S across development; lower would support one fixed sphere.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Development Sᵢ CV", "field": "development_S_cv", "format": "number"}]},
        {"id": "checks", "description": "Independent grain, reconstruction, model, sensitivity and claim-boundary checks.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Validation checks", "field": "checks", "format": "number", "suffix": "/31"}]},
    ]

    charts = [
        chart("ideal_coordinate", "Proposed spherical-cap ARA coordinate", "line", "Design equation only: C²+(T−1)²=1, with the ridge at T=1.", "ideal", "protocol", ("C", "quantitative", "C = r / S"), ("T", "quantitative", "T = h / S"), ("branch", "nominal", "inverse branch"), "trend", reference_lines=[{"axis": "y", "value": 1, "label": "ridge / maximum slice", "lineStyle": "dashed", "color": "neutral"}]),
        chart("shape_points", "Observed local rim radius against maximum depth", "scatter", "One point per matched experiment; both measurements come from the same local erosion component.", "shape_points", "t467", ("h_m", "quantitative", "maximum depth h (m)"), ("r_m", "quantitative", "apex-centred rim radius r (m)"), ("series", "nominal", "frozen split"), "relationship"),
        chart("model_curves", "Named depth–radius geometry fitted on development", "line", "Sphere, paraboloid, cone and free power curves use no holdout parameters.", "curves", "results", ("h_m", "quantitative", "maximum depth h (m)"), ("r_m", "quantitative", "predicted rim radius r (m)"), ("model", "nominal", "development-frozen geometry"), "trend"),
        chart("stage_histories", "Local depth and rim radius across matched duration", "line", "Ordered independent experiments; log exposure spreads early stages without changing calculations.", "stage_long", "t467", ("log10_hours", "quantitative", "log10 exposure hours"), ("value_m", "quantitative", "physical length (m)"), ("series", "nominal", "local child coordinate"), "trend"),
        chart("s_history", "Stage-implied curvature scale and frozen sphere", "line", "Each Sᵢ closes its own stage by construction; only stability around the frozen line would support one sphere.", "s_history", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("S_m", "quantitative", "sphere scale S (m)"), ("series", "nominal", "scale construction"), "trend"),
        chart("predictions", "Development-frozen late-radius predictions", "line", "Only the first ten experiments determine model parameters; five late experiments are untouched.", "prediction_chart", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("radius_m", "quantitative", "local rim radius (m)"), ("series", "nominal", "observed or model"), "trend"),
        chart("model_rmse", "Holdout radius error by frozen model", "bar", "Five complete late experiments; lower RMSE is better.", "models", "results", ("model", "nominal", "development-frozen model"), ("holdout_rmse_m", "quantitative", "holdout RMSE (m)"), None, "comparison"),
        chart("inverse_sphere", "Fixed-sphere inverse depth on holdout experiments", "scatter", "The minus branch is the proposed opening path; the plus branch is the unobserved return path.", "inverse_holdout", "results", ("observed_h_m", "quantitative", "observed maximum depth (m)"), ("predicted_h_m", "quantitative", "depth inferred from observed radius (m)"), ("series", "nominal", "sphere inverse branch"), "relationship"),
        chart("inverse_rmse", "Holdout inverse-depth error", "bar", "Analytic inverses use observed radius to recover depth; lower is better.", "inverse_bar", "results", ("model_branch", "nominal", "model and branch"), ("rmse_m", "quantitative", "inverse depth RMSE (m)"), None, "comparison"),
        chart("phase_plot", "Observed points occupy only the shallow opening cap", "scatter", "Observed C,T use the development-frozen S; ideal points show the proposed full cycle.", "phase_plot", "results", ("C_coordinate", "quantitative", "C = r / S"), ("T_coordinate", "quantitative", "T = h / S"), ("series", "nominal", "ideal or observed geometry"), "relationship", reference_lines=[{"axis": "y", "value": 1, "label": "ridge", "lineStyle": "dashed", "color": "neutral"}]),
        chart("closure", "Frozen-circle and Time reconstruction residuals", "line", "Zero is exact closure; departures remain signed so direction is visible.", "closure", "results", ("log10_hours", "quantitative", "log10 exposure hours"), ("value", "quantitative", "dimensionless residual"), ("series", "nominal", "residual definition"), "trend", reference_lines=[{"axis": "y", "value": 0, "label": "exact reconstruction", "lineStyle": "solid", "color": "neutral"}]),
        chart("coupling", "Parent–child displacement against stage-implied scale", "scatter", "The weak relation tests whether the fixed parent explains local curvature changes.", "stage", "results", ("parent_child_L_m", "quantitative", "parent-to-apex displacement L (m)"), ("effective_S_m", "quantitative", "stage-implied Sᵢ (m)"), ("split", "nominal", "frozen split"), "relationship"),
        chart("directional", "Directional curvature scale within three cavities", "scatter", "Sector-level Sᵢθ exposes anisotropy hidden by one median rim radius.", "directional", "t467", ("angle_deg", "quantitative", "angle around local apex (degrees)"), ("effective_S_theta_m", "quantitative", "directional implied Sᵢθ (m)"), ("series", "nominal", "matched stage"), "relationship"),
        chart("pairing_null", "Exact holdout depth-label permutation distribution", "bar", "All 120 possible pairings; the observed RMSE is marked by the reference line.", "pairing_hist", "results", ("midpoint", "quantitative", "fixed-sphere RMSE bin midpoint (m)"), ("count", "quantitative", "permutations"), None, "comparison", reference_lines=[{"axis": "x", "value": result["fixed_sphere_holdout_rmse_m"], "label": "observed pairing", "lineStyle": "dashed", "color": "orange"}]),
        chart("bootstrap", "Whole-stage bootstrap of the frozen sphere scale", "bar", "Five thousand resamples of development experiments; raster cells are not independent draws.", "bootstrap_hist", "results", ("bin", "nominal", "bootstrap S bin (m)"), ("count", "quantitative", "bootstrap draws"), None, "comparison"),
        chart("threshold_rmse", "Holdout geometry error across erosion thresholds", "line", "The raw DEMs are re-registered at 1, 2 and 5 mm; lower RMSE is better.", "threshold", "results", ("threshold_mm", "quantitative", "erosion threshold (mm)"), ("holdout_rmse_m", "quantitative", "holdout RMSE (m)"), ("series", "nominal", "frozen model"), "trend"),
        chart("threshold_s", "Frozen sphere scale changes with the measured layer", "line", "A single physical sphere would require substantially more threshold stability than observed.", "threshold_s", "results", ("threshold_mm", "quantitative", "erosion threshold (mm)"), ("S_m", "quantitative", "development-frozen S (m)"), None, "trend"),
        chart("scale_control", "Local child rim versus fixed-parent reach", "scatter", "Both are plotted against local depth, but only the blue local rim is the same-scale cap coordinate.", "scale_long", "results", ("h_m", "quantitative", "local maximum depth h (m)"), ("radius_m", "quantitative", "radius or reach (m)"), ("series", "nominal", "measurement scale"), "relationship"),
    ]

    tables = [
        table("definitions", "Exact relational address and metric definitions", "The sphere test is valid only when h and r belong to the same local child.", "definitions", "protocol", "Symbol", [{"field": "Symbol", "label": "Symbol"}, {"field": "ARA role", "label": "ARA role"}, {"field": "Physical measurement", "label": "Physical measurement"}, {"field": "Scale rule", "label": "Scale rule"}]),
        table("ladder", "What T469 recovered", "Each evidence level states the strongest permitted reading.", "ladder", "results", "Level", [{"field": "Level", "label": "Evidence level"}, {"field": "Finding", "label": "Finding"}, {"field": "Evidence", "label": "Evidence"}, {"field": "Permitted reading", "label": "Permitted reading"}]),
        table("models", "Frozen model ledger", "All parameters come from the ten development experiments; errors use five untouched experiments.", "models", "results", "holdout_rmse_m", [{"field": "model", "label": "Model"}, {"field": "model_class", "label": "Class"}, {"field": "development_rmse_m", "label": "Development RMSE m", "format": "number"}, {"field": "holdout_rmse_m", "label": "Holdout RMSE m", "format": "number"}, {"field": "holdout_mae_m", "label": "Holdout MAE m", "format": "number"}, {"field": "improvement_vs_no_growth", "label": "Improvement vs no growth", "format": "percent", "semantic": "movement"}, {"field": "parameters", "label": "Frozen parameters"}]),
        table("stage", "Every stage and its relational coordinates", "Physical units, parent displacement, normalized ARA coordinates and closure residual remain visible.", "stage_table", "results", "hours", [{"field": "stage", "label": "Stage"}, {"field": "hours", "label": "Hours", "format": "number"}, {"field": "split", "label": "Split"}, {"field": "h_m", "label": "Depth h m", "format": "number"}, {"field": "r_m", "label": "Local rim r m", "format": "number"}, {"field": "effective_S_m", "label": "Diagnostic Sᵢ m", "format": "number"}, {"field": "parent_child_L_m", "label": "Parent displacement L m", "format": "number"}, {"field": "C_r_over_S", "label": "C=r/S", "format": "number"}, {"field": "T_h_over_S", "label": "T=h/S", "format": "number"}, {"field": "closure_residual", "label": "Closure residual", "format": "number", "semantic": "movement"}]),
        table("inverse", "Inverse-depth model ledger", "The sphere's returning branch is retained as an explicit wrong-phase control.", "inverse_bar", "results", "rmse_m", [{"field": "model", "label": "Model"}, {"field": "branch", "label": "Branch"}, {"field": "rmse_m", "label": "Holdout RMSE m", "format": "number"}, {"field": "mae_m", "label": "Holdout MAE m", "format": "number"}, {"field": "valid", "label": "Valid holdouts", "format": "number"}]),
        table("threshold", "Threshold sensitivity ledger", "Sphere scale, transfer, pairing probability and stagewise stability are recomputed from raw DEMs.", "threshold", "results", "threshold_mm", [{"field": "threshold_mm", "label": "Threshold mm", "format": "number"}, {"field": "model", "label": "Model"}, {"field": "holdout_rmse_m", "label": "Holdout RMSE m", "format": "number"}, {"field": "improvement_vs_no_growth", "label": "Improvement", "format": "percent", "semantic": "movement"}, {"field": "holdout_pairing_p", "label": "Pairing p", "format": "number"}, {"field": "S_m", "label": "Frozen S m", "format": "number"}, {"field": "power_p", "label": "Power p", "format": "number"}, {"field": "development_S_cv", "label": "Development Sᵢ CV", "format": "number"}]),
        table("validation", "Independent validation ledger", "All 31 grain, reconstruction, model, control, robustness and claim-boundary checks pass.", "validation", "validation", "severity", [{"field": "check", "label": "Check"}, {"field": "outcome", "label": "Outcome"}, {"field": "severity", "label": "Severity"}, {"field": "evidence", "label": "Evidence"}]),
    ]

    blocks = [
        {"id": "title", "type": "markdown", "body": "# T469 — A shallow hidden-sphere imprint, not one exact sphere"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": "## Technical summary\n\n**The corrected same-scale cut does recover a real geometric relation.** A single sphere scale frozen at `S=0.676 m` is the best late-radius model: holdout RMSE is `0.103 m`, a `42.6%` improvement over no growth, and the correct five-stage depth–radius pairing is unusual among all permutations (`p=0.0167`).\n\n**It does not yet recover a unique full hidden sphere.** The fixed sphere beats the local paraboloid by only `0.00077 m` RMSE—less than one millimetre—because the data reach only `T=0.285`, far below the ridge at `T=1`. In this shallow range, a sphere and its local parabolic approximation are nearly the same shape.\n\n**The latent scale is not stable.** Stage-implied `Sᵢ` has development CV `0.768`, and the fitted scale changes from `1.020 m` at a 1 mm erosion boundary to `0.274 m` at 5 mm. The exact fixed-sphere gate therefore remains false. The strongest reading is a transferable shallow-curvature envelope with large layer, direction and stage distortion.\n\n**All points are on the opening side.** The Phase-A inverse is ten times better than Phase B, but its holdout depth RMSE is still `0.101 m` against mean depth `0.172 m`. No point approaches the ridge, so this cut contains no observed handover or reclosure and does not establish physical Time as the hidden parent."},
        {"id": "cards", "type": "metric-strip", "cardIds": [card["id"] for card in cards]},
        {"id": "address_text", "type": "markdown", "body": "## What was measured—and where it sits in ARA\n\nThe local scour cavity is the visible child indentation. Its maximum depth `h` and apex-centred rim `r` are the two coordinates of the proposed cap. The fixed pier-to-apex displacement `L` is a separate parent/child relation. T468's parent-centred reach is larger still; it is retained only to show how easily a numerical sphere can be manufactured by crossing scales."},
        {"id": "definitions_block", "type": "table", "tableId": "definitions", "layout": "full"},
        {"id": "ideal_text", "type": "markdown", "sourceId": "protocol", "body": "The proposed normalized relation is `C²+(T−1)²=1`. Contact is `(C,T)=(0,0)`, the widest child slice is `(1,1)`, and reclosure is `(0,2)`. This first chart is the hypothesis geometry, not data."},
        {"id": "ideal_block", "type": "chart", "chartId": "ideal_coordinate", "layout": "full"},
        {"id": "shape_text", "type": "markdown", "sourceId": "t467", "body": "## The observed child indentation contains an ordered depth–radius curve\n\nThe raw same-scale points rise together overall but also loop and contract. That internal movement is why one stagewise `Sᵢ` cannot be treated as a measurement of a fixed sphere. The five orange holdouts nevertheless occupy the continuation of the development cloud rather than an arbitrary pairing."},
        {"id": "shape_block", "type": "chart", "chartId": "shape_points", "layout": "full"},
        {"id": "curves_text", "type": "markdown", "sourceId": "results", "body": "The fitted sphere and paraboloid almost overlap through the observed depth range. This is mathematically expected: when `h` is small relative to `S`, the sphere cap becomes `r≈√(2Sh)`, which is a paraboloid/square-root law. T469 therefore resolves curvature, not global spherical closure."},
        {"id": "curves_block", "type": "chart", "chartId": "model_curves", "layout": "full"},
        {"id": "histories_text", "type": "markdown", "sourceId": "t467", "body": "The separate depth and rim histories show where the relation bends. Radius grows faster than depth through 12 hours, contracts at 24–48 hours, and widens again at 8 days. These are matched independent realizations, so the shape is an ensemble maturity path rather than a filmed ripple trajectory."},
        {"id": "histories_block", "type": "chart", "chartId": "stage_histories", "layout": "full"},
        {"id": "scale_text", "type": "markdown", "sourceId": "results", "body": "## The equation transfers, but its implied sphere scale moves\n\nA separate `Sᵢ=(r²+h²)/(2h)` makes every point close exactly, so it is diagnostic rather than evidence. The diagnostic line ranges from `0.107 m` to `1.517 m` in development and does not cluster tightly around the frozen `0.676 m` scale. The broad 95% whole-stage bootstrap interval, `0.444–0.947 m`, reaches the same conclusion."},
        {"id": "s_history_block", "type": "chart", "chartId": "s_history", "layout": "full"},
        {"id": "bootstrap_text", "type": "markdown", "sourceId": "results", "body": "The bootstrap resamples whole physical experiments, not millions of correlated raster cells. Its width is uncertainty in the transferable curvature scale, not pixel noise."},
        {"id": "bootstrap_block", "type": "chart", "chartId": "bootstrap", "layout": "full"},
        {"id": "prediction_text", "type": "markdown", "sourceId": "results", "body": "## The shallow sphere is useful for forward radius prediction\n\nThe fixed sphere follows the late holdout band better than parent-coupled, time-drift and direct chronology models. The local paraboloid is effectively tied. Parent displacement does not rescue the sphere; learning a scale drift from chronological exposure extrapolates badly."},
        {"id": "prediction_block", "type": "chart", "chartId": "predictions", "layout": "full"},
        {"id": "model_rmse_block", "type": "chart", "chartId": "model_rmse", "layout": "full"},
        {"id": "models_table_block", "type": "table", "tableId": "models", "layout": "full"},
        {"id": "pairing_text", "type": "markdown", "sourceId": "results", "body": "The exact holdout control asks whether the good transfer is merely a smooth average. Only `2/120` possible depth assignments produce RMSE as low as the real pairing. That supports a specific late depth–rim correspondence, although five holdouts still provide coarse resolution."},
        {"id": "pairing_block", "type": "chart", "chartId": "pairing_null", "layout": "full"},
        {"id": "inverse_text", "type": "markdown", "sourceId": "results", "body": "## The branch direction is identifiable, but depth is not yet precise\n\nThe opening/minus branch gives `0.101 m` holdout depth RMSE; the returning/plus branch gives `1.013 m`. The tenfold separation is strong directional evidence. However, `0.101 m` is about 59% of the mean holdout depth, so radius alone is not an accurate Time/depth estimator."},
        {"id": "inverse_block", "type": "chart", "chartId": "inverse_sphere", "layout": "full"},
        {"id": "inverse_rmse_block", "type": "chart", "chartId": "inverse_rmse", "layout": "full"},
        {"id": "inverse_table_block", "type": "table", "tableId": "inverse", "layout": "full"},
        {"id": "phase_text", "type": "markdown", "sourceId": "results", "body": "## The dataset observes less than the first third of the opening half\n\nEvery frozen-scale point has `T<0.285`; the proposed ridge is at `T=1`. The graph therefore shows a shallow indentation near contact, not the sphere's crest, singularity, or return. This is why the global sphere and the local paraboloid cannot separate."},
        {"id": "phase_block", "type": "chart", "chartId": "phase_plot", "layout": "full"},
        {"id": "closure_text", "type": "markdown", "sourceId": "results", "body": "The signed residual oscillates around zero rather than vanishing. Its median absolute holdout value is `0.167`. The alternating sign is the measurable distortion around the frozen cap; calculating a new `Sᵢ` at every point would erase exactly this information."},
        {"id": "closure_block", "type": "chart", "chartId": "closure", "layout": "full"},
        {"id": "coupling_text", "type": "markdown", "sourceId": "results", "body": "## The fixed parent does not explain most local scale motion\n\nParent-to-apex displacement and diagnostic `Sᵢ` have Spearman `ρ=0.293`. The development-only parent-coupled sphere is worse than the fixed sphere and cannot invert two of five holdout radii because the observed rim exceeds its predicted sphere scale. The larger parent relation is present, but it is not the missing one-variable correction."},
        {"id": "coupling_block", "type": "chart", "chartId": "coupling", "layout": "full"},
        {"id": "directional_text", "type": "markdown", "sourceId": "t467", "body": "Directional sectors within the same cavity imply different curvature scales. This is the physical asymmetry hidden by the median rim: the visible indentation is not a rotationally uniform cap, even when its aggregate depth–radius relation resembles one."},
        {"id": "directional_block", "type": "chart", "chartId": "directional", "layout": "full"},
        {"id": "threshold_text", "type": "markdown", "sourceId": "results", "body": "## Different erosion layers expose different curvature scales\n\nAt 1 mm the fixed sphere improves only `8.8%` over no growth and the pairing is not unusual (`p=0.133`). At 2 mm it improves `42.6%` with `p=0.0167`; at 5 mm it improves `37.2%` with `p=0.0167`. Yet fitted `S` falls from `1.020` to `0.274 m`. The ordered cap relation lives most clearly in the deeper active child, while the physical scale is not threshold invariant."},
        {"id": "threshold_rmse_block", "type": "chart", "chartId": "threshold_rmse", "layout": "full"},
        {"id": "threshold_s_block", "type": "chart", "chartId": "threshold_s", "layout": "full"},
        {"id": "threshold_table_block", "type": "table", "tableId": "threshold", "layout": "full"},
        {"id": "mixing_text", "type": "markdown", "sourceId": "results", "body": "## The larger parent radius produces a different sphere—not a better local explanation\n\nPairing local depth with T468's fixed-parent reach gives a numerical `S=3.015 m`, more than four times the local frozen scale. That calculation is valid algebra and invalid lineage: the two axes describe different relational cuts. The separation below is the practical safeguard against mistaking a parent shadow for the child cap."},
        {"id": "scale_control_block", "type": "chart", "chartId": "scale_control", "layout": "full"},
        {"id": "ladder_text", "type": "markdown", "sourceId": "results", "body": "## Evidence ladder: what the result means for the framework\n\nT469 supports the user's hidden-curvature picture at the level the data can actually see: a local child indentation carries an ordered shallow-cap imprint. It does not yet support one stable hidden sphere, a ridge handover, or a recovered physical Time wave."},
        {"id": "ladder_block", "type": "table", "tableId": "ladder", "layout": "full"},
        {"id": "stage_text", "type": "markdown", "sourceId": "results", "body": "## Every experiment remains inspectable\n\nThe exact physical measurements, diagnostic scale, parent displacement, normalized coordinates and closure residual are retained below so the shape can be read without relying on the gate label."},
        {"id": "stage_table_block", "type": "table", "tableId": "stage", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "validation", "body": "## Independent validation: share with caveats\n\nAll `31/31` checks pass. They independently reconstruct the experiment grain, same-scale geometry, fixed-sphere score, exact permutation probability, inverse branches, phase coordinates, raw threshold reruns, bootstrap and claim restrictions. Passing validation means the reported result is reproducible; it does not turn matched experiments into a longitudinal observation."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Recommended next test\n\nUse repeated 3D scans of **one** scour cavity as it opens far enough to approach its widest slice. Freeze the same local apex rule and estimate `S` from an early window only. Then predict later `r` and `h`, track the signed closure residual cycle by cycle, and test whether it turns at `T≈1` before radius contracts.\n\nThe crucial discriminator is no longer another shallow cavity. It is observing enough of one identity's path to separate a bounded sphere from its locally equivalent paraboloid—and to see whether the residual itself forms the parent-coupled wave."},
        {"id": "questions_text", "type": "markdown", "body": "## Further questions\n\n- Does one longitudinal cavity retain a stable `S` within a fixed erosion layer?\n- Does the signed closure residual organize around individual ripple arrivals or parent-flow changes?\n- Can a second independent view of the same bed resolve the hidden 3D curvature without fitting `S` from the outcome?\n- Does any observed path reach `T≈1` and then choose the returning branch?\n- Are the 1, 2 and 5 mm layers nested children with separately stable scales rather than threshold noise?"},
    ]

    datasets = {
        "headline": records(headline),
        "definitions": records(definitions),
        "ladder": records(ladder),
        "ideal": records(ideal),
        "shape_points": records(shape_points),
        "curves": records(curves),
        "stage_long": records(stage_long),
        "s_history": records(s_history),
        "prediction_chart": records(prediction_chart),
        "models": records(model_table),
        "inverse_holdout": records(inverse_holdout),
        "inverse_bar": records(inverse_bar),
        "phase_plot": records(phase_plot),
        "closure": records(closure_long),
        "stage": records(stage),
        "directional": records(directional_subset),
        "pairing_hist": records(pairing_hist),
        "bootstrap_hist": records(bootstrap_hist),
        "threshold": records(threshold_chart),
        "threshold_s": records(threshold_s),
        "scale_long": records(scale_long),
        "stage_table": records(stage_table),
        "validation": records(validation_table),
    }

    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    title = "T469 — A shallow hidden-sphere imprint, not one exact sphere"
    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Visual-first test of a same-scale spherical-cap Time coordinate using public 3D scour geometry, frozen holdouts, inverse branches, exact pairing controls and threshold robustness.",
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
