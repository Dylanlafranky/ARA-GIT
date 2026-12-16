#!/usr/bin/env python3
"""Build the portable, source-backed technical report for T431."""

from __future__ import annotations

import csv
import gzip
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
OUTPUT = HERE / "artifact.json"


def read_csv(path: Path) -> list[dict[str, str]]:
    if path.suffix == ".gz":
        handle = gzip.open(path, mode="rt", encoding="utf-8-sig", newline="")
    else:
        handle = path.open(mode="r", encoding="utf-8-sig", newline="")
    with handle:
        return list(csv.DictReader(handle))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def number(value) -> float:
    return float(value)


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = read_json(RESULTS / "T431_RESULTS.json")
    audit = read_json(RESULTS / "T431_INDEPENDENT_VALIDATION.json")
    scores_raw = read_csv(RESULTS / "T431_CANDIDATE_SCORES.csv")
    sensitivity_raw = read_csv(RESULTS / "T431_CHILD_COUNT_SENSITIVITY.csv")
    children_raw = read_csv(RESULTS / "T431_DETECTED_CHILDREN.csv")
    nulls_raw = read_csv(RESULTS / "T431_NULL_DISTRIBUTIONS.csv.gz")
    predictions = np.load(RESULTS / "T431_PREDICTIONS.npz")

    labels = {
        "exact_phi": "Exact Phi",
        "development_fitted": "Development-fitted",
        "three_eighths": "3/8",
        "fibonacci_8_21": "Fibonacci 8/21",
        "one_over_e": "1/e",
        "sqrt2": "sqrt(2)",
        "quarter": "Quarter turn",
        "third": "Third turn",
        "half": "Half turn",
        "nearest_available_space": "Nearest available space",
    }
    scores = []
    for row in scores_raw:
        angle = None if row["angle_deg"] == "" else number(row["angle_deg"])
        scores.append({
            "candidate": labels[row["candidate"]],
            "candidate_key": row["candidate"],
            "rank": int(number(row["rank"])),
            "family": row["family"].title(),
            "angle_deg": angle,
            "mean_error": number(row["mean_error"]),
            "median_error": number(row["median_error"]),
            "angular_error_deg": number(row["mean_angular_error_deg"]),
            "radial_error": number(row["mean_radial_error"]),
            "coverage_fraction": number(row["coverage_fraction"]),
            "collision_count": int(number(row["collision_count"])),
        })

    children = []
    for row in children_raw:
        if row["field"] != "auxin":
            continue
        children.append({
            "hour": f'{int(number(row["hour"]))} h',
            "x": number(row["x_norm"]),
            "y": number(row["y_norm"]),
            "radius": number(row["radius_norm"]),
            "radial_rank": int(number(row["radial_rank"])),
            "prominence": number(row["prominence"]),
        })

    holdout = []
    observed_10 = [row for row in children if row["hour"] == "10 h"]
    for row in observed_10:
        holdout.append({**row, "series": "Observed 10 h"})
    for key in ("exact_phi", "development_fitted"):
        for index, point in enumerate(predictions[key]):
            holdout.append({
                "series": labels[key], "hour": "10 h prediction", "x": float(point[0]),
                "y": float(point[1]), "radius": float(np.hypot(*point)), "radial_rank": index,
                "prominence": 0.0,
            })

    sensitivity = [{
        "child_count": int(number(row["child_count"])),
        "candidate": labels[row["candidate"]],
        "mean_error": number(row["mean_error"]),
        "rank": int(number(row["rank_within_count"])),
    } for row in sensitivity_raw]

    null_groups: dict[str, list[float]] = {}
    for row in nulls_raw:
        null_groups.setdefault(row["null"], []).append(number(row["mean_error"]))
    null_ecdf = []
    qgrid = np.linspace(0.01, 0.99, 99)
    null_labels = {"random_angle": "Random angle", "shuffled_lineage": "Shuffled lineage", "broken_phase": "Broken phase"}
    for key, values in null_groups.items():
        for q, value in zip(qgrid, np.quantile(values, qgrid)):
            null_ecdf.append({"quantile": float(q), "mean_error": float(value), "series": null_labels[key]})
    exact_error = next(row["mean_error"] for row in scores if row["candidate_key"] == "exact_phi")
    for q in (0.01, 0.99):
        null_ecdf.append({"quantile": q, "mean_error": exact_error, "series": "Exact Phi actual"})

    quality = []
    for row in audit["instrument_diagnostics"]["frame_geometry"]:
        quality.append({
            "hour": f'{row["hour"]} h',
            "angular_coverage": row["angular_coverage_fraction"],
            "parent_radius_relative_to_0h": row["parent_radius_px"] / audit["instrument_diagnostics"]["frame_geometry"][0]["parent_radius_px"],
            "parent_radius_px": row["parent_radius_px"],
            "radial_span": row["radial_span"],
        })

    winner = min(scores, key=lambda row: row["mean_error"])
    phi = next(row for row in scores if row["candidate_key"] == "exact_phi")
    cards = [{
        "phi_rank": phi["rank"],
        "phi_error": phi["mean_error"],
        "winner_error": winner["mean_error"],
        "numerical_audit": int(audit["numerical_audit_pass"]),
        "instrument_quality": int(audit["instrument_quality_pass"]),
    }]

    sources = [
        {"id": "protocol", "label": "Frozen T431 protocol and amendment", "path": "T431_FULL_IDENTITY_MERISTEM_PROTOCOL_FROZEN.md", "query": {"engine": "filesystem", "language": "sql", "sql": "SELECT * FROM read_text('T431_FULL_IDENTITY_MERISTEM_PROTOCOL_FROZEN.md')", "description": "Read the parent/child identity, development/holdout split, candidates, nulls and frozen gates.", "tables_used": ["T431_FULL_IDENTITY_MERISTEM_PROTOCOL_FROZEN.md", "T431_PROTOCOL_AMENDMENT_A_FROZEN.md"], "filters": ["Protocol frozen before child extraction and holdout scoring"], "metric_definitions": ["Primary metric: Hungarian-matched mean 2D child-location error in parent-radius units"]}},
        {"id": "results", "label": "T431 candidate and holdout results", "path": "results/T431_RESULTS.json", "query": {"engine": "duckdb", "language": "sql", "sql": "SELECT * FROM read_csv_auto('results/T431_CANDIDATE_SCORES.csv')", "description": "Compare frozen angular generators on the untouched 10-hour child set.", "tables_used": ["results/T431_RESULTS.json", "results/T431_CANDIDATE_SCORES.csv", "results/T431_MATCHED_POINTS.csv"], "filters": ["0 h and 5 h development; 10 h untouched holdout; nine Phi-blind child peaks"], "metric_definitions": ["Lower mean error is better; coordinates are normalized by each observed parent radius"]}},
        {"id": "audit", "label": "Independent numerical and instrument audit", "path": "results/T431_INDEPENDENT_VALIDATION.json", "query": {"engine": "duckdb", "language": "sql", "sql": "SELECT * FROM read_json_auto('results/T431_INDEPENDENT_VALIDATION.json')", "description": "Recompute ranks, null probabilities, sensitivity wins and hashes; audit detector interpretability separately.", "tables_used": ["results/T431_INDEPENDENT_VALIDATION.json", "results/T431_DETECTED_CHILDREN.csv"], "filters": ["Physical alternatives are not interpreted when parent radius ratio exceeds 1.5 or any frame covers less than half the circle"], "metric_definitions": ["Numerical validity and physical instrument validity are separate gates"]}},
        {"id": "raw", "label": "Raw SAM7 qDII/CLV3/DR5 microscopy", "path": "https://zenodo.org/records/3737795", "query": {"engine": "web", "language": "sql", "sql": "SELECT raw_tif FROM zenodo_record_3737795 WHERE meristem='SAM7' AND hour IN (0,5,10)", "description": "Raw four-channel microscopy for one living Arabidopsis meristem at 0, 5 and 10 hours.", "tables_used": ["SAM7 0 h TIF", "SAM7 5 h TIF", "SAM7 10 h TIF"], "filters": ["No published primordium labels used"], "metric_definitions": ["qDII = DIIV/TagBFP; auxin proxy = 1 − normalized qDII"]}},
        {"id": "paper", "label": "Published SAM analysis and label-generation source", "path": "https://elifesciences.org/articles/55832", "query": {"engine": "web", "language": "sql", "sql": "SELECT methods FROM article_55832", "description": "Establishes the biological source and documents that published angular labels use a regular 137.5-degree spiral assumption.", "tables_used": ["eLife article 55832", "sam_spaghetti source"], "filters": ["Published primordium ranks excluded from the independent Phi test"], "metric_definitions": ["Circularity audit: a label constructed with the golden angle cannot independently confirm that angle"]}},
    ]

    charts = [
        {"id": "candidate_error", "title": "Exact Phi does not win the untouched whole-identity holdout", "subtitle": "Lower is better; error is measured in observed parent-radius units", "showDescription": True, "intent": "comparison", "question": "Which frozen child-sequence generator best reconstructs the 10-hour whole identity?", "rationale": "The full ranking keeps Phi, rational neighbours, irrational alternatives, fitted recurrence and packing controls in the same test.", "type": "bar", "dataset": "scores", "sourceId": "results", "encodings": {"x": {"field": "candidate", "type": "nominal", "label": "Frozen generator"}, "y": {"field": "mean_error", "type": "quantitative", "label": "Mean 2D holdout error"}, "color": {"field": "family", "type": "nominal", "label": "Candidate family"}, "tooltip": [{"field": "rank", "type": "quantitative", "label": "Rank"}, {"field": "angle_deg", "type": "quantitative", "label": "Step angle", "unit": "degrees"}, {"field": "coverage_fraction", "type": "quantitative", "label": "Circular coverage"}, {"field": "collision_count", "type": "quantitative", "label": "Collisions"}]}, "xAxisTitle": "Frozen generator", "yAxisTitle": "Mean matched 2D error (parent radii)", "layout": "full"},
        {"id": "detected_children", "title": "Phi-blind detected children across the observed parent", "subtitle": "Coordinates are centered and normalized independently by the observed parent boundary", "showDescription": True, "intent": "relationship", "question": "Did the instrument recover a comparable whole identity at 0, 5 and 10 hours?", "rationale": "A whole-identity generator is interpretable only when the observed child set covers comparable parent geometry at each time.", "type": "scatter", "dataset": "children", "sourceId": "raw", "encodings": {"x": {"field": "x", "type": "quantitative", "label": "Centered x / parent radius"}, "y": {"field": "y", "type": "quantitative", "label": "Centered y / parent radius"}, "color": {"field": "hour", "type": "nominal", "label": "Observed time"}, "tooltip": [{"field": "radial_rank", "type": "quantitative", "label": "Radial child rank"}, {"field": "radius", "type": "quantitative", "label": "Normalized radius"}, {"field": "prominence", "type": "quantitative", "label": "Auxin-peak prominence"}]}, "xAxisTitle": "Centered x / parent radius", "yAxisTitle": "Centered y / parent radius", "layout": "full"},
        {"id": "holdout_shape", "title": "Exact Phi and the fitted generator miss different parts of the 10-hour identity", "subtitle": "The fitted generator has lower aggregate error, but neither visually establishes a physical law", "showDescription": True, "intent": "relationship", "question": "What spatial relation produced the score difference?", "rationale": "The direct parent-plane view exposes where a low scalar error can still arise from imperfect child identity matching.", "type": "scatter", "dataset": "holdout", "sourceId": "results", "encodings": {"x": {"field": "x", "type": "quantitative", "label": "Centered x / parent radius"}, "y": {"field": "y", "type": "quantitative", "label": "Centered y / parent radius"}, "color": {"field": "series", "type": "nominal", "label": "Observed or predicted"}, "tooltip": [{"field": "radial_rank", "type": "quantitative", "label": "Radial child rank"}, {"field": "radius", "type": "quantitative", "label": "Normalized radius"}]}, "xAxisTitle": "Centered x / parent radius", "yAxisTitle": "Centered y / parent radius", "layout": "full"},
        {"id": "nulls", "title": "Exact Phi remains inside every frozen null distribution", "subtitle": "Each curve is an empirical error quantile; a Phi-specific result required the actual line below the 5th percentile", "showDescription": True, "intent": "trend", "question": "Is exact Phi unusually predictive relative to random angle, broken phase and shuffled lineage?", "rationale": "Null placement distinguishes a named geometric generator from a result obtainable after destroying its proposed mechanism.", "type": "line", "dataset": "null_ecdf", "sourceId": "results", "encodings": {"x": {"field": "quantile", "type": "quantitative", "label": "Null quantile"}, "y": {"field": "mean_error", "type": "quantitative", "label": "Mean 2D error"}, "color": {"field": "series", "type": "nominal", "label": "Null or actual"}}, "xAxisTitle": "Empirical quantile", "yAxisTitle": "Mean matched 2D error", "layout": "full"},
        {"id": "sensitivity", "title": "Exact Phi never ranks first as child count changes", "subtitle": "The predeclared sensitivity range is 7–10 detected children", "showDescription": True, "intent": "trend", "question": "Is the conclusion an artefact of selecting nine children?", "rationale": "A real whole-identity generator should not depend on one convenient detector count.", "type": "line", "dataset": "sensitivity", "sourceId": "results", "encodings": {"x": {"field": "child_count", "type": "quantitative", "label": "Detected children"}, "y": {"field": "mean_error", "type": "quantitative", "label": "Mean 2D error"}, "color": {"field": "candidate", "type": "nominal", "label": "Generator"}, "tooltip": [{"field": "rank", "type": "quantitative", "label": "Rank within count"}]}, "xAxisTitle": "Detected child count", "yAxisTitle": "Mean matched 2D error", "layout": "full"},
        {"id": "quality", "title": "The observed parent scale and child coverage are not stable enough", "subtitle": "Radius is relative to 0 h; coverage is the occupied fraction of the circular parent", "showDescription": True, "intent": "comparison", "question": "Why are non-Phi winners not promoted to physical generators?", "rationale": "Large changes in the observation window can make one candidate fit the detector rather than the biological identity.", "type": "bar", "dataset": "quality", "sourceId": "audit", "encodings": {"x": {"field": "hour", "type": "nominal", "label": "Frame"}, "y": {"field": "parent_radius_relative_to_0h", "type": "quantitative", "label": "Parent radius relative to 0 h"}, "color": {"field": "hour", "type": "nominal", "label": "Frame"}, "tooltip": [{"field": "parent_radius_px", "type": "quantitative", "label": "Parent radius", "unit": "pixels"}, {"field": "angular_coverage", "type": "quantitative", "label": "Child angular coverage"}, {"field": "radial_span", "type": "quantitative", "label": "Child radial span"}]}, "xAxisTitle": "Observed frame", "yAxisTitle": "Parent radius relative to 0 h", "layout": "full"},
    ]

    tables = [
        {"id": "ranking", "title": "Frozen candidate ranking", "subtitle": "All candidates retain their own identity; lower primary error is better", "showDescription": True, "dataset": "scores", "sourceId": "results", "defaultSort": {"field": "rank", "direction": "asc"}, "density": "spacious", "layout": "full", "columns": [{"field": "rank", "label": "Rank", "type": "number"}, {"field": "candidate", "label": "Generator", "type": "text"}, {"field": "family", "label": "Family", "type": "text"}, {"field": "angle_deg", "label": "Angle (deg)", "type": "number"}, {"field": "mean_error", "label": "Mean error", "type": "number"}, {"field": "angular_error_deg", "label": "Angular error (deg)", "type": "number"}, {"field": "coverage_fraction", "label": "Coverage", "type": "number"}, {"field": "collision_count", "label": "Collisions", "type": "number"}]},
        {"id": "quality_table", "title": "Detector-quality audit by frame", "subtitle": "These gates affect interpretation, not the frozen scores", "showDescription": True, "dataset": "quality", "sourceId": "audit", "defaultSort": {"field": "hour", "direction": "asc"}, "density": "spacious", "layout": "full", "columns": [{"field": "hour", "label": "Frame", "type": "text"}, {"field": "parent_radius_px", "label": "Parent radius (px)", "type": "number"}, {"field": "parent_radius_relative_to_0h", "label": "Radius / 0 h", "type": "number"}, {"field": "angular_coverage", "label": "Child angular coverage", "type": "number"}, {"field": "radial_span", "label": "Child radial span", "type": "number"}]},
    ]

    manifest = {
        "version": 1, "surface": "report", "title": "T431 — Whole-Identity Meristem Generator Test", "description": "Frozen raw-image test of whether an asymmetric Phi child sequence generates and preserves a complete circular ARA identity.", "generatedAt": generated, "sources": sources,
        "cards": [
            {"id": "card_score", "dataset": "cards", "sourceId": "results", "description": "Untouched 10-hour whole-identity reconstruction.", "metrics": [{"label": "Exact Phi rank", "field": "phi_rank", "format": "number"}, {"label": "Exact Phi error", "field": "phi_error", "format": "number"}, {"label": "Winning error", "field": "winner_error", "format": "number"}]},
            {"id": "card_audit", "dataset": "cards", "sourceId": "audit", "description": "Numerical reproduction is clean; detector interpretability is not.", "metrics": [{"label": "Numerical audit", "field": "numerical_audit", "format": "number"}, {"label": "Instrument-quality gate", "field": "instrument_quality", "format": "number"}]},
        ],
        "charts": charts, "tables": tables,
        "blocks": [
            {"id": "title", "type": "markdown", "body": "# T431 — Whole-Identity Meristem Generator Test"},
            {"id": "summary", "type": "markdown", "sourceId": "audit", "body": "## Technical summary\n\n**T431 does not support exact Phi as the unique whole-identity generator in this frozen cut.** Exact Phi ranked fourth on the untouched 10-hour frame (mean matched error 0.565 parent radii). It lost to the development-fitted sequence (0.513), a quarter turn (0.547), and the sqrt(2)-based irrational rotation (0.560). It nevertheless beat 3/8, Fibonacci 8/21, 1/e, and nearest-available-space, and it remained collision-free with 85.4% angular coverage.\n\n**The stronger alternative claim is instrument-limited.** The parent radius changed by 2.44× and the detected 10-hour children occupied only 35.3% of the circle. The numerical audit passes exactly, but the detector-quality audit fails. The fitted winner can therefore describe this observation cut without yet identifying the meristem's physical generator.\n\n**Methodological gain:** the published primordium ranks were excluded because their angular score assumes a regular 137.5° spiral. T431 instead reconstructed the parent and children directly from raw qDII/CLV3/DR5 images. This prevents the test from confirming Phi with labels that already contain Phi."},
            {"id": "metrics", "type": "metric-strip", "cardIds": ["card_score", "card_audit"]},
            {"id": "rank_intro", "type": "markdown", "body": "## Frozen holdout result\n\nThe result answers the approved ARA question: whether one asymmetric child sequence preserves the full circular parent identity through time. Phase, handedness and radial development were learned only from 0 h and 5 h; the 10 h child set remained untouched until scoring."},
            {"id": "candidate_chart", "type": "chart", "chartId": "candidate_error"},
            {"id": "rank_table", "type": "table", "tableId": "ranking"},
            {"id": "shape_intro", "type": "markdown", "body": "## The observation cut, not merely the formula, limits the conclusion\n\nThe 0–2 ARA parent is the independently centered and bounded meristem. Its children are Phi-blind qDII minima (auxin-proxy peaks), ranked radially. A clean generator test requires the detector to recover comparable coverage of that same parent at each time. The positions below show why the scalar ranking is numerically real but physically underidentified."},
            {"id": "detected", "type": "chart", "chartId": "detected_children"},
            {"id": "holdout", "type": "chart", "chartId": "holdout_shape"},
            {"id": "null_intro", "type": "markdown", "body": "## Phi-specific gates fail rather than merely miss first place\n\nExact Phi was not unusually accurate after breaking the proposed mechanism. Its empirical p-values were 0.322 against random angles, 0.197 against broken phase, and 0.129 against shuffled lineage. It also won zero of four child-count sensitivity cuts. This is why the result is not rescued by its good coverage or by beating several named neighbours."},
            {"id": "null_chart", "type": "chart", "chartId": "nulls"},
            {"id": "sensitivity_chart", "type": "chart", "chartId": "sensitivity"},
            {"id": "quality_intro", "type": "markdown", "body": "## Data quality and physical interpretability\n\nThe frozen scores are preserved exactly. The separate quality gate asks whether the detector followed one comparable whole identity. It did not: the inferred radius increased from 49.2 to 86.7 to 120.1 pixels, and child angular coverage fell to 35.3% at 10 h. These changes can combine imaging scale, segmentation, tissue deformation, and genuine growth. T431 cannot separate them with one meristem and one projection method."},
            {"id": "quality_chart", "type": "chart", "chartId": "quality"},
            {"id": "quality_table_block", "type": "table", "tableId": "quality_table"},
            {"id": "scope", "type": "markdown", "sourceId": "protocol", "body": "## Scope, definitions and frozen method\n\n- **Who:** one living Arabidopsis shoot-apical meristem (SAM7).\n- **What:** complete parent boundary plus nine independently detected child auxin peaks; angle and radial development kept as separate coordinates.\n- **When:** 0 h and 5 h development; untouched 10 h holdout.\n- **Where:** raw 3D qDII–CLV3–DR5 microscopy projected at the 95th z percentile.\n- **Why:** test whether an asymmetric child sequence generates and preserves the whole circular ARA identity, rather than searching for a golden-looking spiral.\n- **How:** Phi-blind peak detection, independent parent normalization, phase/handedness fitting on development only, radial extrapolation, Hungarian 2D matching, named candidates, mechanism-breaking nulls, and child-count sensitivity."},
            {"id": "limits", "type": "markdown", "sourceId": "audit", "body": "## Limitations and robustness\n\nThe numerical audit reproduced every rank, p-value, sensitivity result, source hash and protocol hash. The raw detector avoided golden-angle label leakage, but it did not track named biological primordia across time. Radial rank is therefore a geometric ordering, not a verified lineage. Registration uses tissue texture and each frame has an independently segmented boundary. One meristem cannot establish cross-identity recurrence. The post-result DR5 analysis also did not rescue Phi: exact Phi ranked seventh there."},
            {"id": "next", "type": "markdown", "body": "## Recommended T432\n\nUse a raw time-lapse dataset with persistent cell/primordium identifiers or optical-flow lineage, a stable microscope scale, and at least six time points. Freeze the parent boundary and child identities without any angular prior. Learn development on the first half, then predict multiple future whole identities. Require exact Phi to beat fitted, 3/8, Fibonacci, other irrational, packing and lineage-destroying controls on every held-out identity—not just one endpoint. That directly tests your observation that Phi became clearer when whole identities were followed for longer."},
            {"id": "questions", "type": "markdown", "body": "## Further questions\n\n- Does Phi improve with temporal depth once the same children are actually tracked?\n- Is its surviving advantage primarily collision avoidance/coverage rather than point prediction?\n- Does the generator change with developmental zone, making the fitted 105° step a mixed-rung projection rather than a competing constant?\n- Can a full 3D spherical surface cut remove the strong projection/segmentation changes seen here?"},
        ],
    }

    artifact = {"surface": "report", "manifest": manifest, "snapshot": {"version": 1, "generatedAt": generated, "status": "ready", "datasets": {"cards": cards, "scores": scores, "children": children, "holdout": holdout, "sensitivity": sensitivity, "null_ecdf": null_ecdf, "quality": quality}, "accessIssues": []}, "sources": sources}
    OUTPUT.write_text(json.dumps(artifact, indent=2, allow_nan=False), encoding="utf-8")
    print(f"wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
