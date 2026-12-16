"""Build the graph-heavy portable T467 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
HERE = "analysis/irrationality_di_ara/T467_light_cone_scour_occupation_equivalence"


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
        "label": "T467 bounded reviewed snapshot",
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


def shape(model: str, r: np.ndarray, p: float, b: float, smooth_r=None, smooth_y=None):
    if model == "observed":
        raise ValueError
    if model == "linear cone":
        return np.clip(1 - r, 0, 1)
    if model == "paraboloid":
        return np.clip(1 - r**2, 0, 1)
    if model == "power bowl":
        return np.clip(1 - r**p, 0, 1)
    if model == "Gaussian bowl":
        return np.where(r <= 1, np.clip((np.exp(-b * r**2) - np.exp(-b)) / (1 - np.exp(-b)), 0, 1), 0)
    if model == "development smoother":
        return np.clip(np.interp(r, smooth_r, smooth_y, left=smooth_y[0], right=0), 0, 1)
    raise KeyError(model)


def main():
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T467_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T467_VALIDATION.json").read_text(encoding="utf-8"))
    source = pd.read_csv(RESULTS / "T467_SOURCE_PROFILE.csv")
    raw_heat = pd.read_csv(RESULTS / "T467_RAW_HEATMAP.csv")
    raw_profiles = pd.read_csv(RESULTS / "T467_RAW_PROFILES.csv")
    radial = pd.read_csv(RESULTS / "T467_RADIAL_PROFILES.csv")
    occupation = pd.read_csv(RESULTS / "T467_OCCUPATION_POINTS.csv")
    angles = pd.read_csv(RESULTS / "T467_ANGLE_METRICS.csv")
    components = pd.read_csv(RESULTS / "T467_COMPONENT_AUDIT.csv")
    models = pd.read_csv(RESULTS / "T467_MODEL_METRICS.csv")
    residuals = pd.read_csv(RESULTS / "T467_RESIDUALS.csv")
    controls = pd.read_csv(RESULTS / "T467_CONTROLS.csv")
    sensitivity = pd.read_csv(RESULTS / "T467_THRESHOLD_SENSITIVITY.csv")
    volume_history = pd.read_csv(RESULTS / "T467_VOLUME_HISTORY.csv")
    depth_history = pd.read_csv(RESULTS / "T467_DEPTH_HISTORY.csv")
    crosscheck = pd.read_csv(RESULTS / "T467_DEM_SOURCE_CROSSCHECK.csv")
    winners = pd.read_csv(RESULTS / "T467_HOLDOUT_WINNERS.csv")

    p_dev = result["development_power_p"]
    b_dev = result["development_gaussian_b"]
    dev_profile = radial[radial.split == "development"]
    smoother = dev_profile.groupby("radial_bin", as_index=False).agg(r=("r", "mean"), depth=("depth_mean", "median"))
    smooth_r = smoother.r.to_numpy()
    smooth_y = smoother.depth.to_numpy()

    headline = pd.DataFrame([{
        "physical_experiments": 15,
        "holdout_experiments": 5,
        "cone_iou": result["holdout_cone_volume_iou"],
        "holdout_p": result["holdout_median_stage_p"],
        "depth_shuffle_p": result["controls"]["depth_shuffle_empirical_p"],
        "checks": validation["checks_passed"],
    }])

    address = pd.DataFrame([
        {"ARA / geometry role": "Matched physical parent", "T467 identity": "One independently restarted bed + complex pier experiment", "Measured coordinate": "Complete photogrammetric XYZ surface", "Boundary": "Not the same grains across stages"},
        {"ARA / geometry role": "Maturity coordinate", "T467 identity": "Assigned flow duration from 5 min to 11 d", "Measured coordinate": "Hours under fixed hydraulic conditions", "Boundary": "Ensemble maturation, not one longitudinal parent"},
        {"ARA / geometry role": "Connection / occupation", "T467 identity": "Bed retained below original z=0 plane", "Measured coordinate": "Positive erosion depth d=-z", "Boundary": "Primary connected cavity >2 mm"},
        {"ARA / geometry role": "Traversal / reach", "T467 identity": "Horizontal distance from robust deepest-cavity apex", "Measured coordinate": "rho and 36 physical directions", "Boundary": "One median isotropic rim radius R"},
        {"ARA / geometry role": "Candidate shared space", "T467 identity": "Normalized occupied volume beneath the bed", "Measured coordinate": "r=rho/R and tau=1-d/dmax", "Boundary": "Light-cone reference r=tau"},
        {"ARA / geometry role": "Distortion", "T467 identity": "Anisotropy, multi-pile lobes, shallow apron and rim spill", "Measured coordinate": "sector radii, residuals and component shares", "Boundary": "Cannot be normalized away in the primary test"},
    ])

    claim_ladder = pd.DataFrame([
        {"Level": "1 · raw geometry", "Finding": "Recovered", "Evidence": "15 full XYZ surfaces; final registered depth 19.27 cm versus published 19.8 cm", "Permitted reading": "The source and physical vertical scale are coherent"},
        {"Level": "2 · registered radial order", "Finding": "Recovered", "Evidence": "Correct apex beats wrong-centre, reverse and shuffled controls; p≈0.004", "Permitted reading": "A real apex-to-rim organizing geometry exists"},
        {"Level": "3 · local cone cuts", "Finding": "Partial", "Evidence": "About 22% of holdout directional sectors have p in 0.8–1.2", "Permitted reading": "Some directional children are approximately cone-like"},
        {"Level": "4 · global occupation equivalence", "Finding": "Not supported", "Evidence": "Median cone volume IoU 0.472; development p CI 0.23–0.53 excludes 1", "Permitted reading": "The whole cavity is a distorted/compound bowl, not one rescaled light cone"},
        {"Level": "5 · shared physical cause", "Finding": "Not tested", "Evidence": "Light propagation and sediment transport mechanisms were not equated", "Permitted reading": "No claim that a light cone causes scour or vice versa"},
    ])

    source_table = source[["stage", "hours", "split", "raw_rows", "dmax_m", "rim_radius_m", "component_volume_fraction", "large_components", "valid_directions", "anisotropy_ratio", "stage_power_p"]].copy()
    source_table["dmax_cm"] = source_table.pop("dmax_m") * 100
    source_table["rim_radius_cm"] = source_table.pop("rim_radius_m") * 100

    # Use a bounded display sample; the reviewed source CSV retains every raster display point.
    raw_heat = pd.concat([evenly_bounded(frame, 1800) for _, frame in raw_heat.groupby("stage")], ignore_index=True)
    heat_datasets = {label.replace(" ", "_").replace("min", "min").replace("d", "day"): raw_heat[raw_heat.stage == label].copy() for label in ["5 min", "24 h", "11 d"]}
    raw_profiles["series"] = raw_profiles.stage + " · " + raw_profiles.axis
    raw_profiles = pd.concat([evenly_bounded(frame, 250) for _, frame in raw_profiles.groupby("series")], ignore_index=True)

    maturity = volume_history[["hours", "interpreted_depth_fraction", "interpreted_volume_fraction"]].melt(
        id_vars="hours", var_name="coordinate", value_name="fraction"
    )
    maturity["series"] = maturity.coordinate.map({"interpreted_depth_fraction": "maximum depth maturity", "interpreted_volume_fraction": "eroded-volume maturity"})
    maturity["log10_hours"] = np.log10(maturity.hours)
    depth_history["log10_hours"] = np.log10(np.maximum(depth_history.hours, 0.01))
    depth_history["series"] = depth_history.location

    component_history = source[["stage", "hours", "split", "large_components", "component_volume_fraction", "anisotropy_ratio"]].copy()
    component_history["log10_hours"] = np.log10(component_history.hours)
    depth_radius = source[["stage", "hours", "split", "dmax_m", "rim_radius_m"]].copy()
    depth_radius["log10_hours"] = np.log10(depth_radius.hours)
    depth_radius_long = depth_radius.melt(id_vars=["stage", "hours", "split", "log10_hours"], value_vars=["dmax_m", "rim_radius_m"], var_name="coordinate", value_name="metres")
    depth_radius_long["series"] = depth_radius_long.coordinate.map({"dmax_m": "maximum depth", "rim_radius_m": "median rim radius"})

    radial_holdout = radial[radial.split == "holdout"][["stage", "hours", "r", "depth_mean", "depth_q25", "depth_q75"]].copy()
    radial_holdout["series"] = radial_holdout.stage + " observed occupation"
    ideal = pd.DataFrame({"stage": "ideal", "hours": np.nan, "r": np.linspace(0.0125, 1.4875, 60)})
    ideal["depth_mean"] = np.clip(1 - ideal.r, 0, 1)
    ideal["depth_q25"] = ideal.depth_mean
    ideal["depth_q75"] = ideal.depth_mean
    ideal["series"] = "ideal linear cone"
    radial_holdout = pd.concat([radial_holdout, ideal], ignore_index=True)

    occ = occupation[occupation.stage == "11 d"].copy()
    occ = pd.concat([
        occ[occ.position == "inside observed erosion"].sample(min(1100, (occ.position == "inside observed erosion").sum()), random_state=467),
        occ[occ.position != "inside observed erosion"].sample(min(500, (occ.position != "inside observed erosion").sum()), random_state=467),
    ], ignore_index=True)
    ideal_occ = pd.DataFrame({"r": np.linspace(0, 1.5, 80)})
    ideal_occ["tau"] = ideal_occ.r
    ideal_occ["depth_norm"] = np.clip(1 - ideal_occ.r, 0, 1)
    ideal_occ["position"] = "ideal light-cone boundary"
    ideal_occ["stage"] = "ideal"
    ideal_occ["hours"] = np.nan
    ideal_occ["split"] = "reference"
    ideal_occ["ideal_tau"] = ideal_occ.tau
    occ = pd.concat([occ, ideal_occ], ignore_index=True)

    holdout_curve_datasets = {}
    for stage in ["48 h", "72 h", "5 d", "8 d", "11 d"]:
        actual = radial[(radial.stage == stage)][["r", "depth_mean"]].rename(columns={"depth_mean": "depth"})
        actual["series"] = "observed radial occupation"
        parts = [actual]
        rr = actual.r.to_numpy()
        for model in ["linear cone", "paraboloid", "power bowl", "Gaussian bowl", "development smoother"]:
            part = pd.DataFrame({"r": rr, "depth": shape(model, rr, p_dev, b_dev, smooth_r, smooth_y), "series": model})
            parts.append(part)
        holdout_curve_datasets["holdout_" + stage.replace(" ", "_")] = pd.concat(parts, ignore_index=True)

    holdout_model = models[(models.stage == "MEDIAN") & (models.split == "holdout")].copy()
    holdout_model["model_class"] = np.where(holdout_model.model == "development smoother", "descriptive flexible", "named frozen geometry")
    model_stage = models[(models.stage != "MEDIAN") & (models.split == "holdout")][["stage", "hours", "model", "rmse", "volume_iou", "volume_bias"]].copy()
    model_stage["series"] = model_stage.model
    winner_table = winners.rename(columns={"model": "winning_model", "rmse": "winning_rmse"})

    exponent_history = source[["stage", "hours", "split", "stage_power_p"]].copy()
    exponent_history["log10_hours"] = np.log10(exponent_history.hours)
    exponent_history["series"] = "whole-occupation p"
    angle_stage = angles[angles.split == "holdout"].groupby(["stage", "hours"], as_index=False).agg(
        directional_p_median=("power_p", "median"),
        directional_p_q25=("power_p", lambda x: x.quantile(0.25)),
        directional_p_q75=("power_p", lambda x: x.quantile(0.75)),
        near_cone_fraction=("power_p", lambda x: ((x >= 0.8) & (x <= 1.2)).mean()),
        cone_rmse=("cone_rmse", "median"),
    )
    angle_detail = angles[angles.split == "holdout"][["stage", "angle_deg", "power_p", "cone_rmse", "rim_radius_m"]].copy()
    angle_detail["series"] = angle_detail.stage

    residual_summary = residuals[residuals.split == "holdout"].groupby(["model", "r"], as_index=False).agg(residual=("residual", "median"))
    residual_summary["series"] = residual_summary.model
    threshold_summary = sensitivity[sensitivity.split == "holdout"].groupby("threshold_mm", as_index=False).agg(
        power_p=("power_p", "median"), cone_iou=("cone_iou", "median"), cone_rmse=("cone_rmse", "median")
    )
    controls["series"] = controls.kind

    crosscheck_plot = crosscheck[["hours", "dem_depth_fraction", "interpreted_depth_fraction", "raw_header_ds_dse"]].melt(
        id_vars="hours", var_name="coordinate", value_name="fraction"
    )
    crosscheck_plot["log10_hours"] = np.log10(crosscheck_plot.hours)
    crosscheck_plot["series"] = crosscheck_plot.coordinate.map({
        "dem_depth_fraction": "DEM depth maturity",
        "interpreted_depth_fraction": "summary column physically tracking depth",
        "raw_header_ds_dse": "summary column labelled ds/dse",
    })

    validation_table = pd.DataFrame([{
        "check": item["check"],
        "outcome": "PASS" if item["passed"] else "FAIL",
        "severity": item["severity"],
        "evidence": json.dumps(item["evidence"], separators=(",", ":"))[:500],
    } for item in validation["checks"]])

    sources = [
        {"id": "numpiers", "label": "FEUP NUMPIERS experimental database", "url": "https://www.fe.up.pt/numpiers/NUMPIERSDB/doku.php?id=start", "query": {"language": "files", "description": "Official source page and four downloaded raw archives: 15 XYZ DEMs, 15 profiles, continuous depth history, and normalized depth/volume history.", "executed_at": generated, "tables_used": ["dem_xyz.7z", "bed_profiles.7z", "scour_depths_t.7z", "v_ve_t_te_ds_dse.7z"]}},
        {"id": "paper", "label": "Ramos et al. (2015), Characterization of the scour cavity evolution around a complex bridge pier", "url": "https://doi.org/10.1080/23249676.2015.1090353", "query": {"language": "publication", "description": "Peer-reviewed source describing 15 independently stopped experiments, fixed flume conditions, close-range photogrammetry, and 19.8 cm equilibrium maximum depth.", "executed_at": generated, "tables_used": ["Journal of Applied Water Engineering and Research 4(2):128-137"]}},
        {"id": "protocol", "label": "T467 frozen protocol and source-audit amendments", "path": f"{HERE}/FROZEN_PROTOCOL.md", "query": {"language": "markdown", "description": "Direct equivalence question, fixed orientation, registration, competing geometries, holdout split, falsifiers, controls and source-audit amendments recorded before fitting.", "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "SOURCE_SELECTION.md", "CHART_CONTRACT.md"]}},
        {"id": "results", "label": "T467 reviewed geometry outputs", "path": f"{HERE}/results/T467_RESULT.json", "query": {"language": "python", "description": "Raster registration, connected components, raw heatmaps, radial occupation, model competition, directional geometry, controls and threshold sensitivity.", "executed_at": generated, "tables_used": ["T467_RESULT.json", "T467_SOURCE_PROFILE.csv", "T467_MODEL_METRICS.csv", "T467_RESIDUALS.csv"]}},
        {"id": "validation", "label": "T467 independent validation", "path": f"{HERE}/results/T467_VALIDATION.json", "query": {"language": "python", "description": "Independent archive hashes, source coverage, split, exponent, aggregate metrics, controls, threshold sensitivity and physical-depth cross-check.", "executed_at": generated, "tables_used": ["T467_VALIDATION.json"]}},
    ]

    cards = [
        {"id": "experiments", "description": "Independently restarted matched runs, not repeated scans of one bed.", "dataset": "headline", "sourceId": "paper", "metrics": [{"label": "Physical experiments", "field": "physical_experiments", "format": "number"}]},
        {"id": "holdouts", "description": "Complete late-duration experiments: 48 h, 72 h, 5 d, 8 d, 11 d.", "dataset": "headline", "sourceId": "protocol", "metrics": [{"label": "Untouched holdouts", "field": "holdout_experiments", "format": "number"}]},
        {"id": "iou", "description": "Intersection of actual and cone erosion volume divided by their union.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Cone volume overlap", "field": "cone_iou", "format": "percent"}]},
        {"id": "p", "description": "p=1 is a literal cone; p<1 is a narrow deep core plus broad shallow apron.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Holdout occupation p", "field": "holdout_p", "format": "number"}]},
        {"id": "null", "description": "One-sided rank against 250 depth shuffles per complete holdout.", "dataset": "headline", "sourceId": "results", "metrics": [{"label": "Depth-shuffle p", "field": "depth_shuffle_p", "format": "number"}]},
        {"id": "validation", "description": "Standalone source, split, geometry, metric and sensitivity checks.", "dataset": "headline", "sourceId": "validation", "metrics": [{"label": "Independent checks", "field": "checks", "format": "number", "suffix": "/20"}]},
    ]

    charts = [
        chart("raw_5min", "Raw bed geometry — 5 minutes", "scatter", "Physical x/y metres; colour is observed erosion depth. No normalization or cone is involved.", "5_min", "numpiers", ("x_m", "quantitative", "x (m)"), ("y_m", "quantitative", "y (m)"), ("depth_cm", "quantitative", "erosion depth (cm)"), "relationship", palette={"kind": "sequential", "name": "blue"}),
        chart("raw_24h", "Raw bed geometry — 24 hours", "scatter", "The complex pier produces a multi-lobed, anisotropic cavity in physical coordinates.", "24_h", "numpiers", ("x_m", "quantitative", "x (m)"), ("y_m", "quantitative", "y (m)"), ("depth_cm", "quantitative", "erosion depth (cm)"), "relationship", palette={"kind": "sequential", "name": "blue"}),
        chart("raw_11d", "Raw bed geometry — 11 days", "scatter", "The mature cavity is deeper and spatially broader; the report does not infer its shape from a normalization alone.", "11_day", "numpiers", ("x_m", "quantitative", "x (m)"), ("y_m", "quantitative", "y (m)"), ("depth_cm", "quantitative", "erosion depth (cm)"), "relationship", palette={"kind": "sequential", "name": "blue"}),
        chart("raw_profiles", "Raw X and Y cuts through the registered apex", "line", "Bed elevation remains in centimetres. The two physical axes reveal direction-dependent distortion before any radial collapse.", "raw_profiles", "numpiers", ("distance_from_apex_m", "quantitative", "distance from apex (m)"), ("bed_elevation_cm", "quantitative", "bed elevation relative to z=0 (cm)"), ("series", "nominal", "stage · axis"), "trend", reference_lines=[{"axis": "y", "value": 0, "label": "undisturbed bed", "lineStyle": "dashed", "color": "neutral"}]),
        chart("continuous_depth", "Continuous depth readings in the 11-day experiment", "line", "This is the genuinely longitudinal source channel. The full 3D surfaces come from separate matched experiments.", "depth_history", "numpiers", ("log10_hours", "quantitative", "log10 experiment hours"), ("depth_cm", "quantitative", "measured scour depth (cm)"), ("series", "nominal", "measurement location"), "trend"),
        chart("maturity", "Depth and eroded volume mature at different rates", "line", "The deep point advances quickly; occupation volume fills more slowly. This is already a two-coordinate developmental asymmetry.", "maturity", "numpiers", ("log10_hours", "quantitative", "log10 experiment hours"), ("fraction", "quantitative", "fraction of 11-day value"), ("series", "nominal", "physical maturity"), "trend", reference_lines=[{"axis": "y", "value": 1, "label": "11-day reference", "lineStyle": "dashed", "color": "neutral"}]),
        chart("depth_radius", "The cavity grows downward and outward", "line", "Maximum depth and median isotropic rim radius are independent physical lengths; neither is forced to close to 2.", "depth_radius", "results", ("log10_hours", "quantitative", "log10 experiment hours"), ("metres", "quantitative", "physical length (m)"), ("series", "nominal", "geometry"), "trend"),
        chart("component_count", "Resolved child components across maturity", "line", "Large connected erosion components are counted before the dominant cavity is selected. Separate experiments prevent a literal merge-history claim.", "component_history", "results", ("log10_hours", "quantitative", "log10 experiment hours"), ("large_components", "quantitative", "components ≥50 raster cells"), ("split", "nominal", "development / holdout"), "trend"),
        chart("component_share", "The dominant cavity occupies nearly all late eroded volume", "line", "Every holdout primary component contains more than 92% of resolved eroded volume; early matched experiments can be more fragmented.", "component_history", "results", ("log10_hours", "quantitative", "log10 experiment hours"), ("component_volume_fraction", "quantitative", "dominant-component volume share"), ("split", "nominal", "development / holdout"), "trend"),
        chart("occupation_plane", "Mature occupation plane versus the ideal light-cone boundary", "scatter", "r is isotropic reach; tau=1-d/dmax. The ideal boundary is r=tau. The observed cloud occupies a broad asymmetric region rather than one thin cone wall.", "occupation_11d", "results", ("r", "quantitative", "normalized radial reach r"), ("tau", "quantitative", "oriented depth coordinate tau"), ("position", "nominal", "observed or ideal"), "relationship", reference_lines=[{"axis": "x", "value": 1, "label": "median rim", "lineStyle": "dashed", "color": "neutral"}, {"axis": "y", "value": 1, "label": "bed", "lineStyle": "dashed", "color": "neutral"}]),
        chart("radial_holdout", "All holdout radial occupation profiles", "line", "The ideal cone is the dark reference. Observed profiles rise rapidly from a narrow apex and retain a shallow apron beyond the median rim.", "radial_holdout", "results", ("r", "quantitative", "normalized reach r"), ("depth_mean", "quantitative", "mean occupied depth d/dmax"), ("series", "nominal", "stage or ideal"), "trend", reference_lines=[{"axis": "x", "value": 1, "label": "median rim", "lineStyle": "dashed", "color": "neutral"}]),
        chart("model_rmse", "Frozen model competition on complete holdouts", "bar", "Lower normalized-depth RMSE is better. The cone has the best median stage, but only narrowly over the development smoother.", "holdout_model", "results", ("model", "nominal", "geometry"), ("rmse", "quantitative", "median holdout RMSE"), ("model_class", "nominal", "named or flexible"), "comparison"),
        chart("model_iou", "How much eroded volume each geometry occupies correctly", "bar", "Higher is better. The cone reaches 47.2% median overlap—real structure, but far below direct occupation equivalence.", "holdout_model", "results", ("model", "nominal", "geometry"), ("volume_iou", "quantitative", "median holdout volume IoU"), ("model_class", "nominal", "named or flexible"), "comparison", reference_lines=[{"axis": "y", "value": 0.7, "label": "frozen equivalence criterion", "lineStyle": "dashed", "color": "neutral"}]),
        chart("model_stage", "The winner changes between individual holdouts", "line", "Three holdouts prefer the frozen flexible profile; two prefer the cone. Median aggregation must not hide that variation.", "model_stage", "results", ("hours", "quantitative", "experiment duration (h)"), ("rmse", "quantitative", "normalized-depth RMSE"), ("series", "nominal", "geometry"), "trend"),
        chart("exponent", "The whole-occupation exponent never reaches the cone value", "line", "p=1 is a linear cone. The primary occupation exponent remains sub-linear across all stages, including untouched holdouts.", "exponent_history", "results", ("log10_hours", "quantitative", "log10 experiment hours"), ("stage_power_p", "quantitative", "free occupation exponent p"), ("split", "nominal", "development / holdout"), "trend", reference_lines=[{"axis": "y", "value": 1, "label": "literal cone p=1", "lineStyle": "dashed", "color": "neutral"}]),
        chart("direction_p", "Individual directions reveal local cone-like children", "scatter", "Directional exponents are broad. About 22% of holdout sectors fall between p=0.8 and 1.2; most do not.", "angle_detail", "results", ("angle_deg", "quantitative", "direction around apex (degrees)"), ("power_p", "quantitative", "directional exponent p"), ("series", "nominal", "holdout stage"), "relationship", reference_lines=[{"axis": "y", "value": 1, "label": "linear cone", "lineStyle": "dashed", "color": "neutral"}]),
        chart("near_cone", "Cone-like directional fraction by holdout", "bar", "This local-cut result is compatible with cone-like children inside a non-conical whole, not with global equivalence.", "angle_stage", "results", ("stage", "nominal", "holdout stage"), ("near_cone_fraction", "quantitative", "fraction of sectors with 0.8≤p≤1.2"), None, "comparison"),
        chart("residuals", "Where each frozen geometry puts too much or too little occupation", "line", "Residual is observed minus predicted depth. The cone is too deep near the core and misses a shallow outer apron near and beyond r=1.", "residual_summary", "results", ("r", "quantitative", "normalized reach r"), ("residual", "quantitative", "median holdout residual"), ("series", "nominal", "geometry"), "trend", reference_lines=[{"axis": "y", "value": 0, "label": "no residual", "lineStyle": "solid", "color": "neutral"}, {"axis": "x", "value": 1, "label": "median rim", "lineStyle": "dashed", "color": "neutral"}]),
        chart("controls", "The radial organization is real even though equivalence fails", "bar", "Correct registration beats wrong centre, reversed orientation and shuffled depth. Direction-by-direction normalization does not improve the cone.", "controls", "results", ("control", "nominal", "registration / control"), ("rmse", "quantitative", "mean holdout cone RMSE"), ("series", "nominal", "control class"), "comparison"),
        chart("threshold_p", "Sub-linear shape survives erosion-threshold changes", "line", "Changing the occupied-depth threshold from 1 to 5 mm moves p modestly but never near 1.", "threshold_summary", "results", ("threshold_mm", "quantitative", "erosion threshold (mm)"), ("power_p", "quantitative", "median holdout p"), None, "trend", reference_lines=[{"axis": "y", "value": 1, "label": "literal cone", "lineStyle": "dashed", "color": "neutral"}]),
        chart("threshold_iou", "Partial cone overlap is threshold-stable", "line", "Median volume overlap remains about 46–47% at 1, 2 and 5 mm.", "threshold_summary", "results", ("threshold_mm", "quantitative", "erosion threshold (mm)"), ("cone_iou", "quantitative", "median holdout cone IoU"), None, "trend"),
        chart("source_crosscheck", "The archive summary header is internally inconsistent", "line", "The column labelled V/Ve follows independently extracted DEM depth almost exactly. Raw labels and physical interpretation are both retained.", "crosscheck_plot", "numpiers", ("log10_hours", "quantitative", "log10 experiment hours"), ("fraction", "quantitative", "fraction of final value"), ("series", "nominal", "source / interpretation"), "trend"),
    ]

    for stage in ["48 h", "72 h", "5 d", "8 d", "11 d"]:
        dataset = "holdout_" + stage.replace(" ", "_")
        charts.append(chart(
            "curve_" + stage.replace(" ", "_").replace("d", "day"),
            f"Individual holdout — {stage}",
            "line",
            "Observed radial occupation is shown against every frozen candidate; no population average can hide this experiment.",
            dataset,
            "results",
            ("r", "quantitative", "normalized reach r"),
            ("depth", "quantitative", "normalized occupied depth"),
            ("series", "nominal", "observed or frozen geometry"),
            "trend",
            reference_lines=[{"axis": "x", "value": 1, "label": "median rim", "lineStyle": "dashed", "color": "neutral"}],
        ))

    tables = [
        table("address", "Exact relational address", "This prevents a silent switch between one physical bed, an ensemble maturity coordinate, a radial child cut and the whole occupation volume.", "address", "protocol", "ARA / geometry role", [{"field": "ARA / geometry role", "label": "Role"}, {"field": "T467 identity", "label": "Physical identity"}, {"field": "Measured coordinate", "label": "Measurement"}, {"field": "Boundary", "label": "Claim boundary"}]),
        table("claim_ladder", "What T467 did and did not recover", "Evidence levels are separated so a real organizing boundary is not mistaken for full equivalence.", "claim_ladder", "results", "Level", [{"field": "Level", "label": "Evidence level"}, {"field": "Finding", "label": "Finding"}, {"field": "Evidence", "label": "Evidence"}, {"field": "Permitted reading", "label": "Permitted reading"}]),
        table("source_table", "Every experiment and its registered geometry", "Late holdouts retain >92% of eroded volume in the selected primary cavity and all 36 directions.", "source_table", "results", "hours", [{"field": "stage", "label": "Stage"}, {"field": "hours", "label": "Hours", "format": "number"}, {"field": "split", "label": "Split"}, {"field": "raw_rows", "label": "XYZ rows", "format": "number"}, {"field": "dmax_cm", "label": "Depth cm", "format": "number"}, {"field": "rim_radius_cm", "label": "Rim radius cm", "format": "number"}, {"field": "component_volume_fraction", "label": "Primary volume share", "format": "percent"}, {"field": "large_components", "label": "Large components", "format": "number"}, {"field": "anisotropy_ratio", "label": "90/10 rim ratio", "format": "number"}, {"field": "stage_power_p", "label": "Occupation p", "format": "number"}]),
        table("winner_table", "Individual holdout winner ledger", "Three of five holdouts prefer the development smoother; two prefer the cone.", "winner_table", "results", "stage", [{"field": "stage", "label": "Stage"}, {"field": "winning_model", "label": "Lowest-RMSE model"}, {"field": "winning_rmse", "label": "RMSE", "format": "number"}]),
        table("angle_stage", "Directional cone-cut summary", "The local directional median is closer to p=1 than the whole-occupation exponent, but variability is large.", "angle_stage", "results", "hours", [{"field": "stage", "label": "Stage"}, {"field": "hours", "label": "Hours", "format": "number"}, {"field": "directional_p_median", "label": "Median p", "format": "number"}, {"field": "directional_p_q25", "label": "p Q25", "format": "number"}, {"field": "directional_p_q75", "label": "p Q75", "format": "number"}, {"field": "near_cone_fraction", "label": "Near-cone sectors", "format": "percent"}, {"field": "cone_rmse", "label": "Median sector cone RMSE", "format": "number"}]),
        table("validation", "Independent validation ledger", "All 20 checks pass, including source hashes, physical scale, development-only exponent reconstruction, controls and sensitivity.", "validation_table", "validation", "severity", [{"field": "check", "label": "Check"}, {"field": "outcome", "label": "Outcome"}, {"field": "severity", "label": "Severity"}, {"field": "evidence", "label": "Evidence"}]),
    ]

    title = "T467 — Light Cone and Local Scour: Occupation-Space Test"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "results", "body": "## Answer first\n\n**The light-cone and local-scour geometries share a real apex-to-rim organizing relation, but T467 does not support them as the same complete occupation volume under one rescaling.** On five untouched late-duration experiments, the linear cone is the best *median-stage* named model (`RMSE 0.197`), the correct registration strongly beats wrong-centre, reversed and shuffled controls (`p≈0.004`), and some individual directions are approximately cone-like. Yet the cone occupies only **47.2%** of the same measured erosion volume. The free whole-occupation exponent is `p=0.345` in development with experiment-bootstrap 95% interval `0.23–0.53`, and the holdout median is `0.55`; a literal cone is `p=1`.\n\nThe cleanest ARA reading is therefore: **the cone is recoverable as a local directional child/boundary inside the scour system, while the whole scour identity is a compound, anisotropic bowl with a narrow deep core and a broad shallow apron.** That supports structural kinship at one cut, not global identity equivalence or a shared physical mechanism."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["experiments", "holdouts", "iou", "p", "null", "validation"]},
        {"id": "address_text", "type": "markdown", "sourceId": "protocol", "body": "## Where we are relationally\n\nThe physical parent is one independently restarted sediment-bed experiment. Duration orders 15 matched parents by maturity; it is not 15 scans of the same grains. The direct comparison uses the largest physically connected erosion cavity, its robust apex, one isotropic rim radius, and the full eroded depth field around it. Direction-specific radii are reported only as distortion—they cannot rescue the primary result."},
        {"id": "address_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "claim_block", "type": "table", "tableId": "claim_ladder", "layout": "full"},
        {"id": "raw_text", "type": "markdown", "sourceId": "numpiers", "body": "## Start with the physical bed, not the normalized answer\n\nThe three maps below are downsampled displays of the official XYZ surfaces. Dark/shallow points remain part of the bed; deeper colours show removed sediment. The cavity is already visibly asymmetric because the obstruction is a pile cap plus four foundation piles, not a single smooth cylinder or one human foot."},
        {"id": "raw_5min_block", "type": "chart", "chartId": "raw_5min", "layout": "full"},
        {"id": "raw_24h_block", "type": "chart", "chartId": "raw_24h", "layout": "full"},
        {"id": "raw_11d_block", "type": "chart", "chartId": "raw_11d", "layout": "full"},
        {"id": "raw_profiles_block", "type": "chart", "chartId": "raw_profiles", "layout": "full"},
        {"id": "time_text", "type": "markdown", "sourceId": "paper", "body": "## What actually develops with time\n\nOnly the 11-day point-depth record is longitudinal. The 3D sequence is reconstructed across matched independent experiments stopped at different durations. Both agree on a fast deepening followed by slower maturation. Maximum depth and total occupied volume are not the same wave: depth gets ahead while the wider erosion volume catches up."},
        {"id": "continuous_depth_block", "type": "chart", "chartId": "continuous_depth", "layout": "full"},
        {"id": "maturity_block", "type": "chart", "chartId": "maturity", "layout": "full"},
        {"id": "depth_radius_block", "type": "chart", "chartId": "depth_radius", "layout": "full"},
        {"id": "component_text", "type": "markdown", "sourceId": "results", "body": "## Small scour children appear before the mature cavity dominates\n\nThe complex foundation produces several resolved erosion components in some early matched experiments. By every holdout stage the dominant component contains more than 92% of resolved eroded volume. This is consistent with child cavities becoming incorporated into a larger occupation identity, but because each surface is a separate run it does not prove literal component-by-component merging."},
        {"id": "component_count_block", "type": "chart", "chartId": "component_count", "layout": "full"},
        {"id": "component_share_block", "type": "chart", "chartId": "component_share", "layout": "full"},
        {"id": "source_table_block", "type": "table", "tableId": "source_table", "layout": "full"},
        {"id": "occupation_text", "type": "markdown", "sourceId": "results", "body": "## The direct same-space comparison\n\nAfter registration, the light-cone boundary is `r=tau`: apex `(0,0)`, median rim `(1,1)`. The mature observed cloud does not collapse onto that line. Its annular mean is much shallower than the cone near the central core, then remains positively occupied near and beyond the median rim. In plain language: **the cone is too full in the inner bowl and not broad enough at the outer apron.**"},
        {"id": "occupation_block", "type": "chart", "chartId": "occupation_plane", "layout": "full"},
        {"id": "radial_holdout_block", "type": "chart", "chartId": "radial_holdout", "layout": "full"},
        {"id": "competition_text", "type": "markdown", "sourceId": "results", "body": "## Why ‘best median model’ does not mean ‘same shape’\n\nThe cone has the lowest median holdout RMSE because late cavities move closer to a linear radial falloff than the early-development power fit. That is useful transfer. But three individual holdouts still prefer the flexible development profile, the cone overlap is only 47.2%, and the free exponent excludes 1. The model ranking says the cone is a strong coarse landmark—not an adequate exact occupation identity."},
        {"id": "model_rmse_block", "type": "chart", "chartId": "model_rmse", "layout": "full"},
        {"id": "model_iou_block", "type": "chart", "chartId": "model_iou", "layout": "full"},
        {"id": "model_stage_block", "type": "chart", "chartId": "model_stage", "layout": "full"},
        {"id": "winner_block", "type": "table", "tableId": "winner_table", "layout": "full"},
        {"id": "individual_text", "type": "markdown", "sourceId": "results", "body": "## Every untouched experiment, separately\n\nThese five panels prevent the median from becoming a fictional universal cavity. The observed blue/physical curve can be compared directly with the same frozen candidates in every late experiment."},
    ]
    for stage in ["48 h", "72 h", "5 d", "8 d", "11 d"]:
        blocks.append({"id": "curve_block_" + stage.replace(" ", "_").replace("d", "day"), "type": "chart", "chartId": "curve_" + stage.replace(" ", "_").replace("d", "day"), "layout": "full"})
    blocks.extend([
        {"id": "exponent_text", "type": "markdown", "sourceId": "results", "body": "## Whole identity versus local directional children\n\nThe whole-occupation exponent is always below one. Directional cuts are different: their median is closer to one and roughly 22% of holdout directions lie between 0.8 and 1.2. This is the strongest support for your geometric intuition. The light-cone-like object is present in some cuts, but combining every direction and obstruction child creates a different global occupation shape."},
        {"id": "exponent_block", "type": "chart", "chartId": "exponent", "layout": "full"},
        {"id": "direction_p_block", "type": "chart", "chartId": "direction_p", "layout": "full"},
        {"id": "near_cone_block", "type": "chart", "chartId": "near_cone", "layout": "full"},
        {"id": "angle_table_block", "type": "table", "tableId": "angle_stage", "layout": "full"},
        {"id": "residual_text", "type": "markdown", "sourceId": "results", "body": "## Where the shapes disagree\n\nNegative residual means the candidate predicts too much depth; positive means observed erosion remains where the candidate predicts too little. The cone overfills the near-apex annuli, crosses the data around `r≈0.8`, and then misses a persistent shallow apron through and beyond `r=1`. That sign change is geometric evidence, not a failed arbitrary gate."},
        {"id": "residual_block", "type": "chart", "chartId": "residuals", "layout": "full"},
        {"id": "control_text", "type": "markdown", "sourceId": "results", "body": "## Controls separate a real organizing relation from exact equivalence\n\nWrong centre, reversed orientation and shuffled depth all perform much worse than the registered cone. Shuffling directional rim labels also damages the directional result. Conversely, allowing a separate radius in every direction does not improve the cone over the simpler isotropic version. The organizing relation is therefore real and not manufactured by permissive normalization—while its systematic residuals still reject exact equivalence."},
        {"id": "controls_block", "type": "chart", "chartId": "controls", "layout": "full"},
        {"id": "threshold_p_block", "type": "chart", "chartId": "threshold_p", "layout": "full"},
        {"id": "threshold_iou_block", "type": "chart", "chartId": "threshold_iou", "layout": "full"},
        {"id": "source_qa_text", "type": "markdown", "sourceId": "numpiers", "body": "## Two source-audit discoveries matter\n\nFirst, the early DEM includes four-cell depth artifacts much deeper than the continuous physical cavity; the pre-fit QA rule rejects components under 50 cells and retains their audit trail. Second, the compact depth/volume summary appears to transpose its final two headers. The physically interpreted depth column tracks independent DEM maturity at `r=0.996`, while the column labelled `ds/dse` tracks it at `r=0.906`. The raw labels remain preserved."},
        {"id": "crosscheck_block", "type": "chart", "chartId": "source_crosscheck", "layout": "full"},
        {"id": "validation_text", "type": "markdown", "sourceId": "validation", "body": "## Independent validation\n\nThe standalone validator verifies all archive hashes, all 15 source stages, the 10/5 complete-experiment split, connected-component coverage, the physical 19.8 cm scale, the development-only exponent, all median model aggregates, controls and 1/2/5 mm threshold sensitivity. All 20 checks pass. This validates the analysis implementation; it does not turn the unsupported equivalence claim into a pass."},
        {"id": "validation_block", "type": "table", "tableId": "validation", "layout": "full"},
        {"id": "next_text", "type": "markdown", "body": "## Best next test\n\nReplicate T467 on a **single smooth cylindrical obstruction or one foot-like object** with repeated 3D scans of the same bed. Freeze the same apex, isotropic rim, cone/paraboloid/power competition and residual views. That removes the complex pier's multiple-pile children and turns the current limitation into a clean discriminant:\n\n- if the simple-obstruction whole occupation moves toward `p=1` and high IoU, the cone is likely the parent geometry while T467 measured compound distortion;\n- if it remains around `p≈0.5` with the same core/apron residual flip, the shared object is probably a broader power-bowl family rather than a light cone;\n- if only selected directions remain cone-like, the cone belongs to directional child cuts, not the global cavity.\n\nA genuinely longitudinal scan is important: it would let us watch whether separate triangular slivers actually form, merge and reclose instead of inferring maturation across independently restarted experiments."},
        {"id": "questions_text", "type": "markdown", "body": "## Further questions\n\n- Does the near-cone directional fraction align with upstream/downstream flow direction or with individual pile geometry?\n- Is the residual sign flip near `r≈0.8` stable in a single-cylinder experiment?\n- Does the dominant-component share increase within one continuously scanned bed, rather than only across matched stop-time experiments?\n- Can a true light-cone occupation test be stated in volume measure more appropriately than Euclidean `r,tau` once the physical systems are crosswalked?"},
    ])

    datasets = {
        "headline": records(headline),
        "address": records(address),
        "claim_ladder": records(claim_ladder),
        "source_table": records(source_table),
        "5_min": records(heat_datasets["5_min"]),
        "24_h": records(heat_datasets["24_h"]),
        "11_day": records(heat_datasets["11_day"]),
        "raw_profiles": records(raw_profiles),
        "depth_history": records(depth_history),
        "maturity": records(maturity),
        "depth_radius": records(depth_radius_long),
        "component_history": records(component_history),
        "occupation_11d": records(occ),
        "radial_holdout": records(radial_holdout),
        "holdout_model": records(holdout_model),
        "model_stage": records(model_stage),
        "winner_table": records(winner_table),
        "exponent_history": records(exponent_history),
        "angle_detail": records(angle_detail),
        "angle_stage": records(angle_stage),
        "residual_summary": records(residual_summary),
        "controls": records(controls),
        "threshold_summary": records(threshold_summary),
        "crosscheck_plot": records(crosscheck_plot),
        "validation_table": records(validation_table),
        **{key: records(value) for key, value in holdout_curve_datasets.items()},
    }

    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Direct geometry-first comparison of ideal light-cone occupation with 15 public 3D local-scour experiments, complete late holdouts, named competing bowls, directional children, controls and source QA.",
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
