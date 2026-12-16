"""Build the canonical graph-heavy MCP report artifact for T462."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPO_SOURCE_ROOT = "analysis/irrationality_di_ara"
T462_SOURCE_ROOT = f"{REPO_SOURCE_ROOT}/T462_parent_ridge_child_handover_phase_lock"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T462 bounded reviewed snapshot",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete bounded {dataset} dataset used by this report asset.",
            "executed_at": generated,
            "tables_used": [dataset],
        },
    }


def chart(chart_id: str, title: str, chart_type: str, subtitle: str, dataset: str,
          source_id: str, x: tuple[str, str, str], y: tuple[str, str, str],
          color: tuple[str, str, str] | None = None, intent: str = "comparison") -> dict:
    encodings = {
        "x": {"field": x[0], "type": x[1], "label": x[2]},
        "y": {"field": y[0], "type": y[1], "label": y[2]},
    }
    if color:
        encodings["color"] = {"field": color[0], "type": color[1], "label": color[2]}
    out = {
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
        out["options"] = {"orientation": "vertical", "grouping": "grouped" if color else "stacked"}
    return out


def table(table_id: str, title: str, subtitle: str, dataset: str, source_id: str,
          sort_field: str, columns: list[dict]) -> dict:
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


def main():
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T462_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T462_VALIDATION.json").read_text(encoding="utf-8"))

    audit = pd.read_csv(RESULTS / "T462_SOURCE_AUDIT.csv")
    metrics = pd.read_csv(RESULTS / "T462_SIZE_COHORT_METRICS.csv")
    rpl_metrics = pd.read_csv(RESULTS / "T462_RPL_COHORT_METRICS.csv")
    phases = pd.read_csv(RESULTS / "T462_SIZE_CELL_PHASES.csv")
    hist = pd.read_csv(RESULTS / "T462_PHASE_HISTOGRAM.csv")
    trajectories = pd.read_csv(RESULTS / "T462_PARENT_TRAJECTORY_SUMMARY.csv")
    threshold_scan = pd.read_csv(RESULTS / "T462_RIDGE_THRESHOLD_SCAN.csv")
    experiments = pd.read_csv(RESULTS / "T462_EXPERIMENT_METRICS.csv")
    distortion_corr = pd.read_csv(RESULTS / "T462_DISTORTION_CORRELATIONS.csv")
    preview = pd.read_csv(RESULTS / "T462_REVIEWED_SOURCE_PREVIEW.csv")

    cohort_label = {"development": "Development (Exp 7–8)", "holdout": "Holdout (Exp 9)", "external": "External (Exp 1–6)"}
    metrics["cohort_label"] = metrics["cohort"].map(cohort_label)
    rpl_metrics["cohort_label"] = rpl_metrics["cohort"].map(cohort_label)
    phases["cohort_label"] = phases["cohort"].map(cohort_label)
    experiments["cohort_label"] = experiments["cohort"].map(cohort_label)
    experiments["experiment_number"] = experiments["experiment"].str.extract(r"(\d+)").astype(int)

    eligible = phases[phases["crossing_status"].eq("crossing")].copy()
    eligible["circle_x"] = np.cos(np.pi * eligible["child_phase"])
    eligible["circle_y"] = np.sin(np.pi * eligible["child_phase"])
    phase_circle = eligible[["cohort_label", "experiment", "cell_id", "child_phase", "handover_distance", "circle_x", "circle_y"]].copy()
    phase_circle = pd.concat(
        [
            phase_circle,
            pd.DataFrame(
                [
                    {"cohort_label": "ARA landmark", "experiment": "reference", "cell_id": "handover 0/2", "child_phase": 0.0, "handover_distance": 0.0, "circle_x": 1.0, "circle_y": 0.0},
                    {"cohort_label": "ARA landmark", "experiment": "reference", "cell_id": "child midpoint 1", "child_phase": 1.0, "handover_distance": 1.0, "circle_x": -1.0, "circle_y": 0.0},
                ]
            ),
        ],
        ignore_index=True,
    )

    coverage_rows = []
    for _, row in metrics.iterrows():
        coverage_rows.extend(
            [
                {"cohort_label": row["cohort_label"], "status": "Crosses frozen parent ridge", "cell_count": int(row["eligible_crossing_cells"]), "total_cells": int(row["total_cells"]), "coverage": float(row["coverage"])},
                {"cohort_label": row["cohort_label"], "status": "No upward crossing", "cell_count": int(row["total_cells"] - row["eligible_crossing_cells"]), "total_cells": int(row["total_cells"]), "coverage": float(row["coverage"])},
            ]
        )
    coverage = pd.DataFrame(coverage_rows)

    traj = trajectories.copy()
    traj["series"] = traj["cohort"].map(cohort_label)
    ridge_line = pd.DataFrame(
        {
            "cohort": "reference",
            "maturity_A": np.linspace(0, 2, 41),
            "median_parent_coordinate": 1.0,
            "q25_parent_coordinate": 1.0,
            "q75_parent_coordinate": 1.0,
            "cells": 225,
            "series": "Parent ridge P=1",
        }
    )
    traj = pd.concat([traj, ridge_line], ignore_index=True)

    size_hist = hist[hist["coordinate_name"].eq("size")].copy()
    size_hist["cohort_label"] = size_hist["cohort"].map(cohort_label)
    rpl_hist = hist[(hist["coordinate_name"].eq("rpl_concentration_loss")) & (hist["cohort"].isin(["development", "holdout"]))].copy()
    rpl_hist["cohort_label"] = rpl_hist["cohort"].map(cohort_label)

    null_compare = []
    for _, row in metrics.iterrows():
        for label, value in [
            ("Observed parent ridge", row["median_handover_distance"]),
            ("Broken-time null median", row["null_time_offset_median_handover_distance_median"]),
        ]:
            null_compare.append(
                {
                    "cohort_label": row["cohort_label"],
                    "comparison": label,
                    "median_handover_distance": float(value),
                    "null_q025": float(row["null_time_offset_median_handover_distance_q025"]),
                    "null_q975": float(row["null_time_offset_median_handover_distance_q975"]),
                    "empirical_p": float(row["p_time_offset_median_handover_distance"]),
                    "eligible_cells": int(row["eligible_crossing_cells"]),
                }
            )
    null_compare = pd.DataFrame(null_compare)

    threshold_scan["cohort_label"] = threshold_scan["cohort"].map(cohort_label)
    threshold_scan["is_frozen_ridge"] = np.where(np.isclose(threshold_scan["ridge_threshold"], 1.0), "Frozen P=1", "Post-result sweep")

    distortion = eligible[
        ["cohort_label", "experiment", "cell_id", "child_interval_hours", "signed_nearest_handover_offset", "handover_distance", "parent_slope_ara_per_hour", "ridge_fraction_of_observed_span"]
    ].copy()

    experiment_plot = experiments[["experiment", "experiment_number", "cohort_label", "total_cells", "eligible_crossing_cells", "coverage", "median_handover_distance", "handover_score_H", "phase_concentration_R", "mean_phase"]].copy()

    # One typical crossing cell per cohort, plus the horizontal parent ridge.
    cycle_rows = []
    for cohort in ["development", "holdout", "external"]:
        sub = eligible[eligible["cohort"] == cohort].copy()
        target = sub["handover_distance"].median()
        row = sub.iloc[(sub["handover_distance"] - target).abs().argsort()].iloc[0]
        label = f"{cohort_label[cohort]} · {row['cell_id']}"
        cycle_rows.extend(
            [
                {"child_phase": 0.0, "parent_coordinate": float(row["parent_coordinate_before"]), "series": label, "cell_id": row["cell_id"], "interval_hours": float(row["child_interval_hours"])},
                {"child_phase": float(row["child_phase"]), "parent_coordinate": 1.0, "series": label, "cell_id": row["cell_id"], "interval_hours": float(row["child_interval_hours"])},
                {"child_phase": 2.0, "parent_coordinate": float(row["parent_coordinate_after"]), "series": label, "cell_id": row["cell_id"], "interval_hours": float(row["child_interval_hours"])},
            ]
        )
    cycle_rows.extend(
        [
            {"child_phase": 0.0, "parent_coordinate": 1.0, "series": "Parent ridge P=1", "cell_id": "reference", "interval_hours": None},
            {"child_phase": 2.0, "parent_coordinate": 1.0, "series": "Parent ridge P=1", "cell_id": "reference", "interval_hours": None},
        ]
    )
    cycle_examples = pd.DataFrame(cycle_rows)

    headline = pd.DataFrame(
        [
            {
                "source_cells": 225,
                "eligible_crossings": int(len(eligible)),
                "crossing_coverage": float(len(eligible) / 225),
                "holdout_median_d": float(metrics.loc[metrics["cohort"].eq("holdout"), "median_handover_distance"].iloc[0]),
                "holdout_p": float(metrics.loc[metrics["cohort"].eq("holdout"), "p_time_offset_median_handover_distance"].iloc[0]),
                "external_median_d": float(metrics.loc[metrics["cohort"].eq("external"), "median_handover_distance"].iloc[0]),
                "external_p": float(metrics.loc[metrics["cohort"].eq("external"), "p_time_offset_median_handover_distance"].iloc[0]),
                "validation_checks": int(validation["checks_passed"]),
            }
        ]
    )

    relational_address = pd.DataFrame(
        [
            {"role": "Parent identity", "T462 meaning": "One continuing mother-cell lifespan", "scale": "Cell lifespan", "measurement": "Observed history"},
            {"role": "Parent connection-facing coordinate", "T462 meaning": "Log area growth from the cell's own start", "scale": "Parent witness", "measurement": "P_size, development-frozen"},
            {"role": "Parent ridge", "T462 meaning": "P_size = 1", "scale": "Parent landmark", "measurement": "1.442× starting area"},
            {"role": "Child identity", "T462 meaning": "One division interval", "scale": "Repeated child cycle", "measurement": "Consecutive G1 timestamps"},
            {"role": "Child Phase A", "T462 meaning": "Traversal from one G1 boundary to the next", "scale": "Child 0–2 ARA", "measurement": "Local interpolated phase"},
            {"role": "Child handover", "T462 meaning": "Observed G1 boundary", "scale": "Child singularity/boundary", "measurement": "Phase 0/2"},
        ]
    )

    sources = [
        {
            "id": "t462_protocol",
            "label": "T462 frozen protocol and chart contract",
            "path": f"{T462_SOURCE_ROOT}/FROZEN_PROTOCOL.md",
            "query": {
                "language": "markdown",
                "description": "Pre-result relational address, formulas, eligibility, controls, interpretation ladder and fixed limitations.",
                "executed_at": generated,
                "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md", "DESIGN.md"],
            },
        },
        {
            "id": "t452_source",
            "label": "T452 published yeast generation-state extract",
            "path": f"{REPO_SOURCE_ROOT}/T452_yeast_lifespan_time_phase/results/T452_GENERATION_STATES.csv",
            "query": {
                "language": "csv",
                "description": "3,252 G1 observations from 225 published single-cell histories; size is complete and external Rpl13A is structurally unavailable.",
                "executed_at": generated,
                "tables_used": ["T452_GENERATION_STATES.csv"],
                "filters": ["No source cells removed from the audit denominator", "Primary phase calculation requires an upward P_size=1 crossing"],
                "metric_definitions": ["Child phase is 2 × fractional physical time through the bracketing division interval.", "Handover distance is min(phi, 2-phi)."],
            },
        },
        {
            "id": "t462_size",
            "label": "T462 size-ridge phase-lock results",
            "path": f"{T462_SOURCE_ROOT}/results/T462_SIZE_CELL_PHASES.csv",
            "query": {
                "language": "python",
                "description": "Development-frozen size coordinate, individual ridge crossings, cohort phase metrics, null controls and post-result threshold sweep.",
                "executed_at": generated,
                "tables_used": ["T462_SIZE_CELL_PHASES.csv", "T462_SIZE_COHORT_METRICS.csv", "T462_SIZE_NULL_DISTRIBUTIONS.csv", "T462_RIDGE_THRESHOLD_SCAN.csv"],
                "metric_definitions": ["P_size=2 log(S/S0)/L*, where L* is development median terminal log-area growth.", "H=mean(cos(pi phi)); R=|mean(exp(i pi phi))|.", "Empirical p=(extreme+1)/(5000+1)."],
            },
        },
        {
            "id": "t462_rpl",
            "label": "T462 Rpl13A same-platform sensitivity",
            "path": f"{T462_SOURCE_ROOT}/results/T462_RPL_CELL_PHASES.csv",
            "query": {
                "language": "python",
                "description": "Concentration-loss ridge sensitivity for experiments 7–9 only; external experiments have no Rpl13A channel.",
                "executed_at": generated,
                "tables_used": ["T462_RPL_CELL_PHASES.csv", "T462_RPL_COHORT_METRICS.csv"],
            },
        },
        {
            "id": "t462_validation",
            "label": "T462 independent validation",
            "path": f"{T462_SOURCE_ROOT}/results/T462_VALIDATION.json",
            "query": {
                "language": "python",
                "description": "Independent source, anchor, crossing, circular-statistic and empirical-p recomputation.",
                "executed_at": generated,
                "tables_used": ["T462_VALIDATION.json"],
            },
        },
    ]

    cards = [
        {"id": "cells", "description": "All source identities retained in the audit denominator.", "dataset": "headline", "sourceId": "t452_source", "metrics": [{"label": "Source cells", "field": "source_cells", "format": "number"}]},
        {"id": "coverage", "description": "Cells with an observed upward crossing of the frozen size-facing parent ridge.", "dataset": "headline", "sourceId": "t462_size", "metrics": [{"label": "Eligible crossings", "field": "eligible_crossings", "format": "number"}, {"label": "Coverage", "field": "crossing_coverage", "format": "percent"}]},
        {"id": "holdout_d", "description": "Distance from the parent ridge to the nearest child G1 handover in experiment 9.", "dataset": "headline", "sourceId": "t462_size", "metrics": [{"label": "Holdout median d", "field": "holdout_median_d", "format": "number"}, {"label": "Null p", "field": "holdout_p", "format": "number"}]},
        {"id": "external_d", "description": "Distance from the parent ridge to the nearest child G1 handover in experiments 1–6.", "dataset": "headline", "sourceId": "t462_size", "metrics": [{"label": "External median d", "field": "external_median_d", "format": "number"}, {"label": "Null p", "field": "external_p", "format": "number"}]},
        {"id": "validation", "description": "Independent source, formula, circular-statistic and empirical-p checks.", "dataset": "headline", "sourceId": "t462_validation", "metrics": [{"label": "Validation checks", "field": "validation_checks", "format": "number", "suffix": "/32"}]},
    ]

    charts = [
        chart("parent_path", "Size-facing parent coordinate across observed maturity", "line", "Median parent coordinate by cohort on the same 0–2 maturity axis; the dark reference is the frozen P=1 parent ridge.", "parent_path", "t462_size", ("maturity_A", "quantitative", "Observed reproductive maturity A (0–2)"), ("median_parent_coordinate", "quantitative", "Size-facing parent coordinate P_size (ARA)"), ("series", "nominal", "Cohort/reference"), intent="trend"),
        chart("coverage_chart", "Parent-ridge crossing coverage", "bar", "Every source cell remains in the denominator; non-crossers are shown rather than excluded.", "coverage", "t462_size", ("cohort_label", "nominal", "Evaluation cohort"), ("cell_count", "quantitative", "Cells"), ("status", "nominal", "Eligibility status")),
        chart("phase_hist", "Parent-ridge phase within the child division cycle", "line", "Phase 0/2 is a child handover and phase 1 is the child midpoint; shares use eligible crossing cells in each cohort.", "phase_hist", "t462_size", ("phase_bin_mid", "quantitative", "Child Phase A at parent-ridge crossing (0–2)"), ("cell_share", "quantitative", "Share of eligible cells"), ("cohort_label", "nominal", "Cohort"), intent="distribution"),
        chart("phase_circle", "Circular child-phase geometry of individual parent ridges", "scatter", "Each point is one cell. The ARA landmark points identify handover (right pole) and child midpoint (left pole).", "phase_circle", "t462_size", ("circle_x", "quantitative", "cos(π × child phase)"), ("circle_y", "quantitative", "sin(π × child phase)"), ("cohort_label", "nominal", "Cohort/landmark"), intent="relationship"),
        chart("null_distance", "Observed handover distance and broken-time null median", "bar", "Lower means closer to a child handover. Null quantiles and exact empirical probabilities are retained in the source table.", "null_distance", "t462_size", ("cohort_label", "nominal", "Evaluation cohort"), ("median_handover_distance", "quantitative", "Median distance to nearest child handover (ARA)"), ("comparison", "nominal", "Observed/null")),
        chart("threshold_scan", "Parent-ridge threshold sweep after the frozen test", "line", "This is a post-result robustness view, not a new pass gate. It asks whether P=1 was hiding a nearby transferable alignment.", "threshold_scan", "t462_size", ("ridge_threshold", "quantitative", "Parent coordinate threshold scanned (ARA)"), ("median_handover_distance", "quantitative", "Median child-handover distance (ARA)"), ("cohort_label", "nominal", "Cohort"), intent="trend"),
        chart("experiment_distance", "Median handover distance in each experiment", "bar", "Experiment 9 is the only frozen holdout batch and contains 11 eligible crossings; the other experiments show the batch context.", "experiment_distance", "t462_size", ("experiment", "nominal", "Source experiment"), ("median_handover_distance", "quantitative", "Median distance to child handover (ARA)"), ("cohort_label", "nominal", "Cohort")),
        chart("distortion_scatter", "Local cycle duration and signed ridge offset", "scatter", "Positive is after the prior handover; negative is before the next. The broad cloud tests whether cycle length explains the cohort mismatch.", "distortion", "t462_size", ("child_interval_hours", "quantitative", "Bracketing child interval duration (hours)"), ("signed_nearest_handover_offset", "quantitative", "Signed nearest-handover offset (child ARA)"), ("cohort_label", "nominal", "Cohort"), intent="relationship"),
        chart("cycle_examples", "Typical individual ridge crossings inside one child cycle", "line", "One median-distance example per cohort. The crossing is interpolated between the two observed G1 boundary states.", "cycle_examples", "t462_size", ("child_phase", "quantitative", "Local child Phase A (0–2)"), ("parent_coordinate", "quantitative", "Size-facing parent coordinate P_size (ARA)"), ("series", "nominal", "Cell/reference"), intent="trend"),
        chart("rpl_hist", "Rpl13A concentration-loss ridge phase", "line", "Same-platform sensitivity only: development and holdout have Rpl13A; external experiments do not.", "rpl_hist", "t462_rpl", ("phase_bin_mid", "quantitative", "Child Phase A at Rpl ridge crossing (0–2)"), ("cell_share", "quantitative", "Share of eligible cells"), ("cohort_label", "nominal", "Cohort"), intent="distribution"),
    ]

    tables = [
        table("address", "T462 relational address", "The table names the exact identity, scale, phase and landmark used in this test.", "relational_address", "t462_protocol", "role", [
            {"field": "role", "label": "ARA role"}, {"field": "T462 meaning", "label": "T462 identity"}, {"field": "scale", "label": "Scale"}, {"field": "measurement", "label": "Measurement"},
        ]),
        table("cohort_metrics", "Frozen size-ridge cohort metrics", "d=0 is an exact child handover; R measures any-phase concentration; H is specifically handover-oriented.", "cohort_metrics", "t462_size", "cohort", [
            {"field": "cohort", "label": "Cohort"}, {"field": "total_cells", "label": "All cells", "format": "number"}, {"field": "eligible_crossing_cells", "label": "Crossings", "format": "number"}, {"field": "coverage", "label": "Coverage", "format": "percent"},
            {"field": "median_handover_distance", "label": "Median d", "format": "number"}, {"field": "handover_score_H", "label": "H", "format": "number"}, {"field": "phase_concentration_R", "label": "R", "format": "number"}, {"field": "mean_phase", "label": "Circular mean phase", "format": "number"},
            {"field": "p_time_offset_median_handover_distance", "label": "p(d)", "format": "number"}, {"field": "p_time_offset_phase_concentration_R", "label": "p(R)", "format": "number"},
        ]),
        table("experiment_metrics", "Experiment-level descriptive geometry", "Post-result batch context; these rows do not replace the frozen cohort-level controls.", "experiment_metrics", "t462_size", "experiment", [
            {"field": "experiment", "label": "Experiment"}, {"field": "cohort_label", "label": "Role"}, {"field": "total_cells", "label": "All cells", "format": "number"}, {"field": "eligible_crossing_cells", "label": "Crossings", "format": "number"}, {"field": "median_handover_distance", "label": "Median d", "format": "number"}, {"field": "handover_score_H", "label": "H", "format": "number"}, {"field": "phase_concentration_R", "label": "R", "format": "number"},
        ]),
        table("quality", "Source data-quality audit", "The primary size channel is complete; Rpl13A is absent from the external cohort by source design.", "source_audit", "t452_source", "cohort", [
            {"field": "cohort", "label": "Cohort"}, {"field": "rows", "label": "Rows", "format": "number"}, {"field": "cells", "label": "Cells", "format": "number"}, {"field": "duplicate_grain_rows", "label": "Duplicate grain rows", "format": "number"}, {"field": "missing_size_rows", "label": "Missing size", "format": "number"}, {"field": "missing_rpl_rows", "label": "Missing Rpl", "format": "number"}, {"field": "non_increasing_time_steps", "label": "Non-increasing time steps", "format": "number"},
        ]),
        table("rpl_metrics", "Rpl13A sensitivity metrics", "External values are unavailable, not failed or zero-valued evidence.", "rpl_metrics", "t462_rpl", "cohort", [
            {"field": "cohort", "label": "Cohort"}, {"field": "total_cells", "label": "All cells", "format": "number"}, {"field": "eligible_crossing_cells", "label": "Crossings", "format": "number"}, {"field": "coverage", "label": "Coverage", "format": "percent"}, {"field": "median_handover_distance", "label": "Median d", "format": "number"}, {"field": "phase_concentration_R", "label": "R", "format": "number"}, {"field": "mean_phase", "label": "Mean phase", "format": "number"}, {"field": "p_time_offset_phase_concentration_R", "label": "p(R) time-offset", "format": "number"}, {"field": "p_cross_cell_phase_concentration_R", "label": "p(R) cross-cell", "format": "number"},
        ]),
        table("distortion_corr", "Offset distortion correlations", "Spearman coefficients are descriptive; none are used as a pass gate.", "distortion_correlations", "t462_size", "cohort", [
            {"field": "cohort", "label": "Cohort"}, {"field": "x_variable", "label": "Potential distortion variable"}, {"field": "spearman_with_signed_offset", "label": "ρ with signed offset", "format": "number"}, {"field": "spearman_with_handover_distance", "label": "ρ with distance", "format": "number"}, {"field": "cells", "label": "Cells", "format": "number"},
        ]),
        table("preview", "Reviewed source preview", "First ten G1 observations used to verify grain and field meaning before analysis.", "source_preview", "t452_source", "generation_observation", [
            {"field": "cohort", "label": "Cohort"}, {"field": "experiment", "label": "Experiment"}, {"field": "cell_id", "label": "Cell"}, {"field": "generation_observation", "label": "G1 observation", "format": "number"}, {"field": "hours_elapsed", "label": "Elapsed hours", "format": "number"}, {"field": "size_um2", "label": "Area (µm²)", "format": "number"}, {"field": "rpl13a_concentration", "label": "Rpl13A concentration", "format": "number"},
        ]),
    ]

    title = "T462 — Parent Ridge and Child Handover Phase Lock"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t462_size", "body":
         "## Technical summary\n\n**This cut does not recover a transferable parent-ridge/child-handover lock.** The size-facing parent ridge occurs unusually close to a child handover in the 11 eligible experiment-9 holdout cells: median distance `d=0.229` on the child 0–2 ARA, versus a broken-time null median of `0.499` (`p=0.023`). But the 113 eligible external cells have `d=0.514`, essentially the null median `0.501` (`p=0.601`). Development also shows no lock.\n\nThe frozen outcome is therefore **cohort-specific geometry**. This matters: the method can expose a sharp local alignment, but the same parent landmark does not retain that child phase across cohorts. It may be a small-batch fluctuation, a source-specific distortion, or evidence that cell area is not the correct parent witness. It is not yet a scale-invariant Time relation."},
        {"id": "headline_metrics", "type": "metric-strip", "cardIds": ["cells", "coverage", "holdout_d", "external_d", "validation"]},
        {"id": "address_text", "type": "markdown", "sourceId": "t462_protocol", "body":
         "## The exact ARA cut\n\n**Parent identity:** one continuing mother-cell lifespan. **Parent landmark:** the size-facing coordinate reaching its ridge `P_size=1`, equal here to area reaching `1.442×` the cell's starting area. **Child identity:** one division interval. **Child handover:** either G1 boundary at local child phase `0/2`.\n\nThis changes scale from the whole cell lifespan to the repeated division child. It does not change medium, and it does not call cell size Time. The table is deliberately explicit so a later reader cannot confuse parent, child, ridge, or handover."},
        {"id": "address_table_block", "type": "table", "tableId": "address", "layout": "full"},
        {"id": "parent_path_text", "type": "markdown", "sourceId": "t462_size", "body":
         "## The parent coordinate transfers, but its child phase does not\n\nThe parent coordinate itself behaves smoothly across cohorts and crosses `P=1` in 212 of 225 cells. This establishes that the transferred size threshold is not failing simply because most validation cells never reach it. It does **not** establish phase lock; that requires the crossing to land consistently relative to the child boundaries."},
        {"id": "parent_path_block", "type": "chart", "chartId": "parent_path", "layout": "full"},
        {"id": "coverage_text", "type": "markdown", "body":
         "### Crossing eligibility remains high\n\nCoverage is 93.6% in development, 91.7% in holdout, and 95.0% externally. Non-crossers remain visible in the denominator, preventing the phase distribution from being mistaken for all cells."},
        {"id": "coverage_block", "type": "chart", "chartId": "coverage_chart", "layout": "full"},
        {"id": "phase_text", "type": "markdown", "sourceId": "t462_size", "body":
         "## Only the small holdout piles up near the child handover\n\nRead the horizontal axis as one child cycle: `0` is the previous handover, `1` the child midpoint, and `2` the next handover. The experiment-9 holdout places many parent ridges near the joined `0/2` pole. Development is broad. The external distribution is also broad and its circular mean lies near phase `1.50`, not at the handover pole."},
        {"id": "phase_hist_block", "type": "chart", "chartId": "phase_hist", "layout": "full"},
        {"id": "circle_text", "type": "markdown", "body":
         "### The circle separates ‘consistent phase’ from ‘handover phase’\n\nA point near the right pole is near a child handover; a point near the left pole is near the child midpoint. A tight cloud anywhere would be a stable distorted phase. The observed clouds are mostly broad, which is why the generic concentration statistic `R` does not rescue the frozen transfer claim."},
        {"id": "circle_block", "type": "chart", "chartId": "phase_circle", "layout": "full"},
        {"id": "null_text", "type": "markdown", "sourceId": "t462_size", "body":
         "## The null controls keep the holdout result narrow\n\nThe broken-time control preserves each cell's uneven division schedule while moving the parent ridge around its observed lifespan. Against that control, experiment 9 is unusually close to a handover (`p=0.023`), but development (`p=0.767`) and the external bank (`p=0.601`) are not. Cross-cell lifecycle pairing is only borderline for the holdout (`p=0.057`), which further weakens a general claim."},
        {"id": "null_block", "type": "chart", "chartId": "null_distance", "layout": "full"},
        {"id": "cohort_table_block", "type": "table", "tableId": "cohort_metrics", "layout": "full"},
        {"id": "robust_text", "type": "markdown", "sourceId": "t462_size", "body":
         "## A post-result ridge sweep does not reveal one hidden shared threshold\n\nThe frozen test uses `P=1`. The full sweep below is diagnostic only. Experiment 9 has its sharpest handover alignment exactly at `P=1`, while the external bank's lowest distances occur at different thresholds and with reduced crossing coverage. This looks more like cohort-specific structure than one universal ridge displaced by a small constant amount."},
        {"id": "threshold_block", "type": "chart", "chartId": "threshold_scan", "layout": "full"},
        {"id": "experiment_text", "type": "markdown", "body":
         "### Experiment 9 is unusual in the batch context\n\nThe experiment-level chart shows why the result cannot be called a platform replication: development experiments 7 and 8 used the same Rpl13A platform but do not reproduce experiment 9's low median distance. That leaves batch biology, noise, or a local distortion as open explanations."},
        {"id": "experiment_block", "type": "chart", "chartId": "experiment_distance", "layout": "full"},
        {"id": "experiment_table_block", "type": "table", "tableId": "experiment_metrics", "layout": "full"},
        {"id": "distortion_text", "type": "markdown", "sourceId": "t462_size", "body":
         "## Local cycle duration does not explain the mismatch cleanly\n\nThe signed offset varies across the full child cycle. Its rank correlation with cycle duration is weak in every cohort (`ρ≈0.13–0.18` for signed offset). The holdout's distance correlation is larger but rests on only 11 cells. The available variables therefore do not yet turn the cohort difference into a predictable distortion rule."},
        {"id": "distortion_block", "type": "chart", "chartId": "distortion_scatter", "layout": "full"},
        {"id": "distortion_table_block", "type": "table", "tableId": "distortion_corr", "layout": "full"},
        {"id": "individual_text", "type": "markdown", "sourceId": "t462_size", "body":
         "## What the interpolation means in an individual cell\n\nEach coloured line is one typical crossing interval. Only the two boundary states were measured; the point where the line reaches `P=1` is interpolated. This picture is useful geometry, but it also exposes the main measurement limit: we do not have a continuous within-cycle parent-state trace."},
        {"id": "individual_block", "type": "chart", "chartId": "cycle_examples", "layout": "full"},
        {"id": "scope_text", "type": "markdown", "body":
         "## Scope, source, and metric definitions\n\nThe source contains 3,252 G1 observations from 225 cells. Area and timestamp fields are complete, grain keys are unique, and time increases strictly within every cell. `d` is measured in child ARA units: `0` is exact handover and `1` is the midpoint. `H` is handover-oriented; `R` detects any stable circular phase.\n\nThe parent ridge is learned from experiments 7–8 only. Experiment 9 is untouched same-platform validation. Experiments 1–6 are an external device/strain mixture. These roles are not pooled."},
        {"id": "quality_block", "type": "table", "tableId": "quality", "layout": "full"},
        {"id": "preview_block", "type": "table", "tableId": "preview", "layout": "full"},
        {"id": "method_text", "type": "markdown", "sourceId": "t462_protocol", "body":
         "## Methodology\n\nThe development median terminal log-area growth fixes the parent 0–2 scale. The frozen anchor is `log fold=0.732`, equivalent to a median terminal fold of `2.079`; therefore the parent ridge is a `1.442×` area fold. The first upward crossing is linearly interpolated in physical hours, then expressed as child phase inside its bracketing division interval.\n\nTwo 5,000-replicate controls break the proposed relation while preserving lifecycle and cycle-schedule structure. Bootstrap intervals resample cells. All formulas and empirical probabilities were independently recomputed in 32 validation checks."},
        {"id": "rpl_text", "type": "markdown", "sourceId": "t462_rpl", "body":
         "## Rpl13A does not provide transferred confirmation\n\nThe Rpl13A concentration-loss coordinate shows a non-random phase concentration inside the development cohort against the time-offset null (`p=0.0002`), but that concentration is ordinary under cross-cell pairing (`p=0.585`) and does not reproduce in the 11 eligible holdout cells. The external 119 cells have no Rpl13A measurements. This is a sensitivity pattern, not an external lock."},
        {"id": "rpl_hist_block", "type": "chart", "chartId": "rpl_hist", "layout": "full"},
        {"id": "rpl_table_block", "type": "table", "tableId": "rpl_metrics", "layout": "full"},
        {"id": "limits_text", "type": "markdown", "body":
         "## Limitations, uncertainty, and robustness\n\nThe decisive limitation is sampling orientation: parent state is observed at child handover boundaries. The estimated within-cycle ridge is therefore an interpolation between handovers, not a direct recording of the crossing. The null controls preserve this architecture, but they cannot create missing within-cycle measurements.\n\nThe holdout has only 11 eligible cells and wide bootstrap intervals. The external bank is large enough to reject a simple universal transfer for this size-defined ridge, but its different device and strain mixture means the source of the mismatch remains unresolved. Finally, cell area is a connection-facing witness, not the full continuing identity and not Time itself."},
        {"id": "next_text", "type": "markdown", "body":
         "## Recommended next steps\n\n1. **Do not tune another ridge threshold on these same cells.** The post-result sweep already shows that would select cohort-specific minima.\n2. Use continuous within-cycle imaging or another channel sampled between G1 boundaries, so the parent ridge is directly observed rather than interpolated from child handovers.\n3. Keep the same hierarchical question: parent state ridge versus child boundary phase, with development, same-platform holdout, and external validation frozen in advance.\n4. Record at least two independent parent witnesses in every cohort. A true transferred relation should survive changing the witness, not just changing its threshold.\n5. Only after direct within-cycle observation should we test whether offset is predicted by cycle duration, parent slope, metabolic state, or another child-scale distortion."},
        {"id": "questions_text", "type": "markdown", "body":
         "## Further questions\n\n- Is experiment 9's sharp P=1 alignment a reproducible biological batch state or a small-sample fluctuation?\n- Which continuously sampled parent observable is genuinely connection-facing without being defined at the child handover itself?\n- Does a parent ridge align with the **start/end** of a child cycle, or with a stable distorted phase that depends on a separately measured local field?\n- Can the same phase relation transfer to a second lifecycle medium once the within-cycle sampling problem is removed?"},
    ]

    datasets = {
        "headline": records(headline),
        "relational_address": records(relational_address),
        "parent_path": records(traj),
        "coverage": records(coverage),
        "phase_hist": records(size_hist),
        "phase_circle": records(phase_circle),
        "null_distance": records(null_compare),
        "threshold_scan": records(threshold_scan),
        "experiment_distance": records(experiment_plot),
        "experiment_metrics": records(experiment_plot),
        "distortion": records(distortion),
        "distortion_correlations": records(distortion_corr),
        "cycle_examples": records(cycle_examples),
        "rpl_hist": records(rpl_hist),
        "rpl_metrics": records(rpl_metrics),
        "cohort_metrics": records(metrics),
        "source_audit": records(audit),
        "source_preview": records(preview),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "t462_protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Frozen parent-ridge/child-handover test with full phase geometry, individual cells, null controls, robustness scan, sensitivity and claim boundary.",
        "generatedAt": generated,
        "sources": sources,
        "cards": cards,
        "charts": charts,
        "tables": tables,
        "blocks": blocks,
    }
    snapshot = {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets}
    artifact = {"surface": "report", "manifest": manifest, "snapshot": snapshot, "sources": sources}
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
