"""Build the canonical graph-heavy MCP report artifact for T461/T461B."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
BASE = ROOT.parent


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T461 bounded reviewed snapshot",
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
        "id": chart_id, "title": title, "type": chart_type, "intent": intent,
        "subtitle": subtitle, "dataset": dataset, "sourceId": source_id,
        "encodings": encodings, "layout": "full",
    }
    if chart_type == "bar" and color:
        out["options"] = {"orientation": "vertical", "grouping": "grouped"}
    return out


def table(table_id: str, title: str, subtitle: str, dataset: str, source_id: str,
          sort_field: str, columns: list[dict]) -> dict:
    return {
        "id": table_id, "title": title, "subtitle": subtitle, "dataset": dataset,
        "sourceId": source_id, "defaultSort": {"field": sort_field, "direction": "asc"},
        "columns": columns, "layout": "full",
    }


def main():
    generated = datetime.now(timezone.utc).isoformat()
    t461a = json.loads((RESULTS / "T461_RESULT.json").read_text(encoding="utf-8"))
    t461b = json.loads((RESULTS / "T461B_RESULT.json").read_text(encoding="utf-8"))
    light = json.loads((BASE / "T457_three_view_light_clock" / "results" / "T457_RESULT.json").read_text(encoding="utf-8"))

    audit = pd.read_csv(RESULTS / "T461_SOURCE_AUDIT.csv")
    evidence = pd.read_csv(RESULTS / "T461_EVIDENCE_MATRIX.csv")
    preview = pd.read_csv(RESULTS / "T461_REVIEWED_PREVIEW.csv")
    metrics = pd.read_csv(RESULTS / "T461B_YEAST_MODEL_METRICS.csv")
    bootstrap = pd.read_csv(RESULTS / "T461B_YEAST_BOOTSTRAP.csv")
    predictions = pd.read_csv(RESULTS / "T461B_YEAST_PREDICTIONS.csv")
    geometry = pd.read_csv(RESULTS / "T461B_YEAST_GEOMETRY.csv")
    coefficients = pd.read_csv(RESULTS / "T461B_YEAST_COEFFICIENTS.csv")
    b_gates = pd.read_csv(RESULTS / "T461B_GATES.csv")
    selectors = pd.read_csv(RESULTS / "T461_QUASAR_SELECTOR_RESULTS.csv")
    dependence = pd.read_csv(RESULTS / "T461_QUASAR_DEPENDENCE.csv")
    scan = pd.read_csv(RESULTS / "T461_QUASAR_SCAN_SAMPLE.csv")
    eligibility = pd.read_csv(RESULTS / "T461_QUASAR_ELIGIBILITY_AUDIT.csv")

    outcome_labels = {"remaining_divisions": "Remaining divisions", "remaining_hours": "Remaining hours"}
    metrics["evaluation"] = metrics.split.str.title() + " · " + metrics.outcome.map(outcome_labels)
    metrics["model_label"] = pd.Categorical(metrics.model_label, categories=[
        "State child A", "Change child B", "Additive A+B", "Matched non-crossing control", "Corrected relation R_AB"
    ], ordered=True)
    divisions = metrics[metrics.outcome.eq("remaining_divisions")].copy()
    hours = metrics[metrics.outcome.eq("remaining_hours")].copy()

    boot_capacity = bootstrap[bootstrap.baseline.eq("capacity_control")].copy()
    boot_capacity["comparison"] = boot_capacity.split.str.title() + " · " + boot_capacity.outcome.map(outcome_labels)
    boot_capacity["direction"] = np.where(boot_capacity.percent_cell_mae_improvement > 0, "Relation lower MAE", "Relation higher MAE")

    # Representative holdout cell: closest to median relation-vs-capacity
    # remaining-division gain.  Selection is descriptive, not a best case.
    div_hold = predictions[(predictions.split.eq("holdout")) & (predictions.outcome.eq("remaining_divisions"))]
    wide = div_hold.pivot_table(index=["cell_key", "prefix_g1_count"], columns="model", values=["actual", "prediction"])
    cell_gain = (np.abs(wide[("prediction", "capacity_control")] - wide[("actual", "capacity_control")]) -
                 np.abs(wide[("prediction", "relation_rab")] - wide[("actual", "capacity_control")])).groupby(level=0).mean()
    representative = (cell_gain - cell_gain.median()).abs().idxmin()
    ex = div_hold[div_hold.cell_key.eq(representative)].copy()
    example_rows = []
    actual = ex[ex.model.eq("state_a")][["prefix_g1_count", "actual"]].drop_duplicates()
    for _, row in actual.iterrows():
        example_rows.append({"prefix_g1_count": int(row.prefix_g1_count), "remaining_divisions": float(row.actual), "series": "Observed future answer"})
    for model, group in ex.groupby("model"):
        label = group.model_label.iloc[0]
        for _, row in group.iterrows():
            example_rows.append({"prefix_g1_count": int(row.prefix_g1_count), "remaining_divisions": float(row.prediction), "series": label})
    example = pd.DataFrame(example_rows)

    geom_hold = geometry[geometry.split.eq("holdout")].copy()
    geom_ext = geometry[geometry.split.eq("external")].sort_values(["cell_key", "prefix_g1_count"])
    stride = max(1, int(np.ceil(len(geom_ext) / 250)))
    geometry_sample = pd.concat([geom_hold, geom_ext.iloc[::stride]], ignore_index=True)
    geometry_sample["gain_direction"] = np.where(
        geometry_sample.relation_error_gain_vs_capacity > 0,
        "Relation improves this prefix", "Non-crossing control is as good or better"
    )

    cross_coeff = coefficients[(coefficients.model.eq("relation_rab")) & coefficients.feature.str.startswith("cross_")].copy()
    cross_coeff["outcome_label"] = cross_coeff.outcome.map(outcome_labels)
    cross_coeff["feature_label"] = cross_coeff.feature.str.replace("cross_", "", regex=False).str.replace("_", " × ", regex=False)

    calibration = pd.DataFrame([
        {"construction": "Live signed relation", "prediction_mae": light["live_gamma_prediction_mae"]},
        {"construction": "Orientation removed", "prediction_mae": light["unsigned_gamma_prediction_mae"]},
        {"construction": "Wrong lineage", "prediction_mae": light["wrong_lineage_gamma_prediction_mae"]},
        {"construction": "Chronology shuffled", "prediction_mae": light["shuffled_gamma_prediction_mae"]},
    ])

    selector_delays = selectors[["system", "branch", "selector_label", "selected_delay_days"]].rename(columns={"selector_label": "estimate", "selected_delay_days": "delay_days"})
    published = selectors[["system", "branch", "published_delay_days"]].drop_duplicates().rename(columns={"published_delay_days": "delay_days"})
    published["estimate"] = "Published landmark"
    delay_compare = pd.concat([selector_delays, published], ignore_index=True)
    delay_compare["branch_label"] = delay_compare.system + " · " + delay_compare.branch
    selectors["branch_label"] = selectors.system + " · " + selectors.branch
    dependence["branch_label"] = dependence.system + " · " + dependence.branch
    dependence["dependence_status"] = np.where(dependence.independent_below_0_95, "Below 0.95 audit threshold", "Near-duplicate child measures")
    scan["branch_label"] = scan.system + " · " + scan.image + "−B"
    scan_parts = []
    for _, group in scan.groupby(["system", "image"], sort=False):
        group = group.sort_values("delay_days")
        take = np.unique(np.linspace(0, len(group) - 1, min(41, len(group))).round().astype(int))
        scan_parts.append(group.iloc[take])
    scan = pd.concat(scan_parts, ignore_index=True)

    b_gates["status"] = np.where(b_gates.passed, "Pass", "Fail")
    eligibility["range_status"] = np.where(eligibility.published_inside_eligible_range, "Published region represented", "Published region excluded")

    headline = pd.DataFrame([{
        "yeast_cells": t461b["yeast_cells"],
        "holdout_additive_wins": 0,
        "holdout_additive_total": 2,
        "external_additive_wins": 0,
        "external_additive_total": 2,
        "confident_capacity_wins": int((boot_capacity.probability_gain_positive >= 0.95).sum()),
        "confident_capacity_total": 4,
        "quasar_independent_branches": t461a["quasar_branches_with_abs_spearman_below_0_95"],
        "quasar_branches": t461a["quasar_branches"],
        "quasar_truncated_regions": t461a["quasar_published_regions_outside_frozen_eligibility"],
        "light_empirical_observations": light["empirical_observations"],
    }])

    sources = [
        {
            "id": "t461_protocol", "label": "T461/T461B frozen protocols and method audit",
            "path": str(ROOT / "T461B_FROZEN_CORRECTION.md"),
            "query": {"language": "markdown", "description": "Pre-result identities, feature families, controls, gates and post-T461A correction.", "executed_at": generated,
                      "tables_used": ["FROZEN_PROTOCOL.md", "T461A_METHOD_AUDIT.md", "T461B_FROZEN_CORRECTION.md", "CHART_CONTRACT.md"]},
        },
        {
            "id": "t453_yeast", "label": "T453 real prospective single-cell yeast prefix data",
            "path": str(BASE / "T453_prospective_lifespan_4d_geometry" / "results" / "T453_PREFIX_STATES.csv"),
            "query": {"language": "csv", "description": "Observed prefixes for 217 real yeast cells; development fits only, with holdout and external future targets.", "executed_at": generated,
                      "tables_used": ["T453_PREFIX_STATES.csv"],
                      "metric_definitions": ["Primary error is the mean of each cell's prefix-level MAE.", "Remaining divisions are counts; remaining hours are hours.", "No endpoint field is used as a predictor."]},
        },
        {
            "id": "t457_calibration", "label": "T457 exact three-view light-clock calibration",
            "path": str(BASE / "T457_three_view_light_clock" / "results" / "T457_RESULT.json"),
            "query": {"language": "json", "description": "Exact Lorentz/light-clock construction and synthetic chronology controls; zero empirical observations.", "executed_at": generated,
                      "tables_used": ["T457_RESULT.json", "T457_DYNAMIC_EVENTS.csv"]},
        },
        {
            "id": "t459_quasar", "label": "T459 real lensed-quasar lag scans",
            "path": str(BASE / "T459_parent_time_imprint_multilens" / "results" / "T459_LAG_SCANS.csv"),
            "query": {"language": "csv", "description": "Real development lag landscapes and unchanged holdout seasons; T461 selector is post-audit exploratory and support-truncated.", "executed_at": generated,
                      "tables_used": ["T459_LAG_SCANS.csv", "T461_QUASAR_SELECTOR_RESULTS.csv", "T461_QUASAR_ELIGIBILITY_AUDIT.csv"]},
        },
        {
            "id": "t450_exclusion", "label": "T450 fly-pose transfer exclusion audit",
            "path": str(BASE / "T450_multiscale_event_web" / "results" / "T450A_HOLDOUT_RESULT.json"),
            "query": {"language": "json", "description": "Two-fly holdout transfer result used only to justify exclusion.", "executed_at": generated,
                      "tables_used": ["T450A_HOLDOUT_RESULT.json"]},
        },
    ]

    cards = [
        {"id": "cells", "description": "Real cell identities represented by prospective prefixes.", "dataset": "headline", "sourceId": "t453_yeast", "metrics": [{"label": "Yeast cells", "field": "yeast_cells", "format": "number"}]},
        {"id": "holdout", "description": "Corrected relation wins versus additive across the two holdout outcomes.", "dataset": "headline", "sourceId": "t453_yeast", "metrics": [{"label": "Holdout wins", "field": "holdout_additive_wins", "format": "number", "suffix": "/2"}]},
        {"id": "external", "description": "Corrected relation wins versus additive across the two external outcomes.", "dataset": "headline", "sourceId": "t453_yeast", "metrics": [{"label": "External wins", "field": "external_additive_wins", "format": "number", "suffix": "/2"}]},
        {"id": "confidence", "description": "Comparisons confidently favouring relation over matched nonlinear capacity.", "dataset": "headline", "sourceId": "t453_yeast", "metrics": [{"label": "Confident capacity wins", "field": "confident_capacity_wins", "format": "number", "suffix": "/4"}]},
        {"id": "independence", "description": "Quasar branches whose proposed children are not near-duplicates at |rho| >= 0.95.", "dataset": "headline", "sourceId": "t459_quasar", "metrics": [{"label": "Independent branches", "field": "quasar_independent_branches", "format": "number", "suffix": "/8"}]},
        {"id": "truncated", "description": "Quasar published-delay regions excluded by the frozen support threshold.", "dataset": "headline", "sourceId": "t459_quasar", "metrics": [{"label": "Support-truncated", "field": "quasar_truncated_regions", "format": "number", "suffix": "/8"}]},
        {"id": "calibration_obs", "description": "Empirical observations in the exact light-clock calibration.", "dataset": "headline", "sourceId": "t457_calibration", "metrics": [{"label": "Calibration observations", "field": "light_empirical_observations", "format": "number"}]},
    ]

    charts = [
        chart("yeast_divisions", "Yeast remaining-division MAE by model", "bar",
              "Lower is better. The local-change child is best on the 12-cell holdout; additive A+B is best on the 119-cell external bank.",
              "yeast_divisions", "t453_yeast", ("split", "nominal", "Evaluation split"),
              ("cell_mean_mae", "quantitative", "Cell-mean MAE (remaining divisions)"), ("model_label", "nominal", "Model")),
        chart("yeast_hours", "Yeast remaining-hours MAE by model", "bar",
              "Lower is better. The local-change child is the best model in both evaluation banks.",
              "yeast_hours", "t453_yeast", ("split", "nominal", "Evaluation split"),
              ("cell_mean_mae", "quantitative", "Cell-mean MAE (hours)"), ("model_label", "nominal", "Model")),
        chart("yeast_bootstrap", "Corrected relation versus matched nonlinear capacity", "bar",
              "Positive favours the cross-child relation. Holdout results are negative; external positives reflect the non-crossing control's poor transfer and do not beat the simpler additive model.",
              "yeast_bootstrap", "t453_yeast", ("comparison", "nominal", "Split and target"),
              ("percent_cell_mae_improvement", "quantitative", "Cell-mean MAE improvement (%)"), ("direction", "nominal", "Direction")),
        chart("yeast_example", f"Representative holdout cell {representative}: future divisions from each observed prefix", "line",
              "The representative cell is closest to the median relation-versus-capacity gain; it is not selected as a best case.",
              "yeast_example", "t453_yeast", ("prefix_g1_count", "quantitative", "Observed G1 measurements in prefix"),
              ("remaining_divisions", "quantitative", "Actual or predicted remaining divisions"), ("series", "nominal", "Observed/model series"), intent="trend"),
        chart("yeast_geometry", "Yeast state position and local interval change", "scatter",
              "Colour shows only whether the corrected relation reduced error for that individual prefix; raw coordinates are not pooled with another medium.",
              "yeast_geometry", "t453_yeast", ("x_generation", "quantitative", "Generation state ARA coordinate (0–2)"),
              ("local_interval_ara", "quantitative", "Local interval-change ARA coordinate (0–2)"), ("gain_direction", "nominal", "Prefix-level error comparison"), intent="relationship"),
        chart("cross_coefficients", "Corrected cross-child interaction coefficients", "bar",
              "Standardised ridge coefficients show the learned direction of each A_i × B_j term; coefficient size is not physical energy.",
              "cross_coefficients", "t453_yeast", ("feature_label", "nominal", "Cross-child interaction"),
              ("standardized_coefficient", "quantitative", "Standardised ridge coefficient"), ("outcome_label", "nominal", "Future target")),
        chart("light_controls", "Exact light-clock reconstruction controls", "bar",
              "The exact live relation reconstructs perfectly by construction; destroying orientation, lineage or chronology increases error. This calibrates the method but is not empirical evidence.",
              "light_controls", "t457_calibration", ("construction", "nominal", "Construction/control"),
              ("prediction_mae", "quantitative", "Gamma prediction MAE")),
        chart("quasar_delays", "Lensed-quasar delay selectors and published landmarks", "bar",
              "Long-delay branches expose the support-threshold truncation. These selector results are diagnostic, not hypothesis evidence.",
              "quasar_delays", "t459_quasar", ("branch_label", "nominal", "System and child branch"),
              ("delay_days", "quantitative", "Selected or published delay (days)"), ("estimate", "nominal", "Selector/landmark")),
        chart("quasar_holdout", "Quasar holdout dispersion improvement by selector", "bar",
              "Positive values beat zero lag on the unchanged holdout seasons, but the T461 selection rule was created after T459 outcomes were known.",
              "quasar_holdout", "t459_quasar", ("branch_label", "nominal", "System and child branch"),
              ("holdout_improvement_pct", "quantitative", "Holdout dispersion improvement versus zero lag (%)"), ("selector_label", "nominal", "Selector")),
        chart("quasar_dependence_scatter", "Quasar development dispersion and correlation", "scatter",
              "Most candidate-lag clouds are nearly one-dimensional: lower dispersion and higher correlation encode almost the same alignment relation.",
              "quasar_scan", "t459_quasar", ("dispersion_mag", "quantitative", "Development residual dispersion (mag)"),
              ("correlation", "quantitative", "Development branch correlation"), ("branch_label", "nominal", "System and branch"), intent="relationship"),
        chart("quasar_dependence", "Absolute rank dependence of proposed quasar children", "bar",
              "Six of eight branches exceed |Spearman rho| = 0.95, so the proposed children usually fail the Information³ independence requirement.",
              "quasar_dependence", "t459_quasar", ("branch_label", "nominal", "System and branch"),
              ("absolute_spearman", "quantitative", "Absolute Spearman rank correlation"), ("dependence_status", "nominal", "Independence audit")),
    ]

    tables = [
        table("source_audit", "Source-role and data-quality audit", "Media are kept separate; roles determine evidence weight.", "source_audit", "t461_protocol", "source_id", [
            {"field": "source_id", "label": "Source"}, {"field": "medium", "label": "Medium"}, {"field": "role", "label": "Evidence role"},
            {"field": "status", "label": "Status"}, {"field": "rows", "label": "Rows", "format": "number"}, {"field": "identities", "label": "Identities", "format": "number"},
            {"field": "empirical_observations", "label": "Empirical observations", "format": "number"}, {"field": "grain", "label": "Grain"}, {"field": "limitation", "label": "Material limitation"},
        ]),
        table("gate_table", "T461B frozen gates", "Gates are guardrails; the shape and control comparison remain visible.", "b_gates", "t461_protocol", "gate", [
            {"field": "gate", "label": "Gate"}, {"field": "statement", "label": "Frozen statement"}, {"field": "observed_minimum_mae_gain", "label": "Observed", "format": "number"},
            {"field": "threshold", "label": "Threshold", "format": "number"}, {"field": "status", "label": "Status"},
        ]),
        table("eligibility_table", "Quasar support-threshold audit", "Published regions outside the eligible lag span invalidate the T461 selector comparison for those branches.", "eligibility", "t459_quasar", "system", [
            {"field": "system", "label": "System"}, {"field": "branch", "label": "Branch"}, {"field": "eligible_min_delay_days", "label": "Eligible min (d)", "format": "number"},
            {"field": "eligible_max_delay_days", "label": "Eligible max (d)", "format": "number"}, {"field": "published_delay_days", "label": "Published (d)", "format": "number"},
            {"field": "range_status", "label": "Audit status"}, {"field": "original_minimum_dispersion_delay_days", "label": "Original T459 min (d)", "format": "number"},
        ]),
        table("evidence_table", "Cross-medium evidence ladder", "Raw values are not combined; each row states a different evidential role.", "evidence", "t461_protocol", "medium", [
            {"field": "medium", "label": "Medium"}, {"field": "parent_candidate", "label": "Parent/candidate"}, {"field": "evidence_role", "label": "Evidence role"},
            {"field": "primary_result", "label": "Result"}, {"field": "empirical", "label": "Empirical"}, {"field": "claim_weight", "label": "Claim weight"},
        ]),
        table("preview_table", "Reviewed source-data preview", "First five reviewed yeast-prefix rows and five quasar-selector rows; displayed fields retain native meaning.", "preview", "t461_protocol", "source_id", [
            {"field": "source_id", "label": "Source"}, {"field": "medium", "label": "Medium"}, {"field": "grain", "label": "Grain"}, {"field": "identity", "label": "Identity"},
            {"field": "split_or_role", "label": "Split/role"}, {"field": "state_a", "label": "State A"}, {"field": "change_b", "label": "Change B"},
            {"field": "relation_or_selector", "label": "Relation/selector"}, {"field": "target_or_landmark", "label": "Future target/landmark"},
        ]),
    ]

    title = "T461 — Testing Time as a Retention–Change Relation"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t461_protocol", "body":
         "## Technical summary\n\n**The corrected test does not currently support a transferable Time-as-`R_AB` rule.** The first run, T461A, was quarantined because its alleged relation term joined two coordinates inside state child A rather than joining A to change child B. T461B corrected that error with six genuine `A_i × B_j` interactions and a six-term matched-capacity control.\n\nOn the 12-cell holdout, the corrected relation is worse than additive A+B for both future targets and worse than the matched control. Across 119 external cells, it beats the unstable matched control but remains worse than the simple additive model for both targets. The strongest recurring shape is simpler: **local change B predicts remaining hours best**, while added cross-child complexity does not transfer reliably.\n\nThe exact light clock still closes, but it contains zero empirical observations. The quasar bridge is not counted: six of eight proposed child pairs are near-duplicates and the frozen support rule excludes three published-delay regions."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["cells", "holdout", "external", "confidence", "independence", "truncated", "calibration_obs"]},
        {"id": "findings", "type": "markdown", "body":
         "## Key findings with visual evidence\n\nThe important result is not merely ‘one of four gates passed.’ The data separate **cycle count** from **elapsed duration**. For remaining divisions, state and change both help, but the simple additive model transfers best externally. For remaining hours, local interval change alone is the best model in both evaluation banks. That suggests the time-facing information currently measured here sits largely in interval kinetics; the proposed pairwise cross-child parent adds complexity without a stable gain."},
        {"id": "divisions", "type": "chart", "chartId": "yeast_divisions", "layout": "full"},
        {"id": "hours", "type": "chart", "chartId": "yeast_hours", "layout": "full"},
        {"id": "bootstrap", "type": "chart", "chartId": "yeast_bootstrap", "layout": "full"},
        {"id": "example", "type": "chart", "chartId": "yeast_example", "layout": "full"},
        {"id": "geometry", "type": "chart", "chartId": "yeast_geometry", "layout": "full"},
        {"id": "coeff", "type": "chart", "chartId": "cross_coefficients", "layout": "full"},
        {"id": "scope", "type": "markdown", "body":
         "## Scope, data and metric definitions\n\n**Primary medium:** real single-cell yeast lifespan. **Identity:** one cell followed through observed prefixes. **Child A:** generation/clock state position. **Child B:** local division-interval change. **Future targets:** remaining divisions and remaining hours. The error unit is therefore either divisions or hours; they are never pooled.\n\n**Calibration medium:** one exact synthetic light clock. **Exploratory medium:** real lensed-quasar monitoring. **Excluded medium:** short fruit-fly pose bursts. The table below prevents a constructed calibration or a failed transfer from being renamed as empirical replication."},
        {"id": "source_table_block", "type": "table", "tableId": "source_audit", "layout": "full"},
        {"id": "preview_block", "type": "table", "tableId": "preview_table", "layout": "full"},
        {"id": "method", "type": "markdown", "sourceId": "t461_protocol", "body":
         "## Methodology\n\nT461B fits weighted ridge models on development cells only; every cell contributes equal total training weight. The additive model contains the five observed child fields. The matched control adds six within-child nonlinear terms. The corrected relation instead adds all six cross-child `A_i × B_j` terms. The matched parameter count is what makes ‘relation’ different from merely ‘more flexible.’ Whole-cell bootstrap resampling preserves the dependency among prefixes from one cell."},
        {"id": "gate_block", "type": "table", "tableId": "gate_table", "layout": "full"},
        {"id": "calibration_text", "type": "markdown", "body":
         "## Calibration and failed bridge\n\nThe light-clock calibration answers a narrow question: when the parent relation is exactly known, signed lineage and chronology reconstruct it and destructive controls do not. It cannot establish nature from zero observations.\n\nThe quasar cut answers a different audit question. Its correlation and dispersion coordinates were expected to be two children, but the clouds below show that they are usually the same alignment relation viewed inversely. The 80%-matched rule also narrows the admissible lag range as delay grows, excluding real long-delay regions. That is a measurement-design failure, not a failed universe."},
        {"id": "light", "type": "chart", "chartId": "light_controls", "layout": "full"},
        {"id": "q_delay", "type": "chart", "chartId": "quasar_delays", "layout": "full"},
        {"id": "q_hold", "type": "chart", "chartId": "quasar_holdout", "layout": "full"},
        {"id": "q_scatter", "type": "chart", "chartId": "quasar_dependence_scatter", "layout": "full"},
        {"id": "q_dep", "type": "chart", "chartId": "quasar_dependence", "layout": "full"},
        {"id": "eligibility_block", "type": "table", "tableId": "eligibility_table", "layout": "full"},
        {"id": "limits", "type": "markdown", "body":
         "## Limitations, uncertainty and robustness\n\nThe internal holdout has only 12 cells, so its intervals are wide; however, both directions are negative and the external bank also shows the corrected relation losing to additive A+B. External experiments differ from development, which is valuable for transfer but can expose nonlinear extrapolation. The matched-capacity control extrapolates particularly badly, explaining why T461B gate B3 passes even while the relation remains inferior to the simpler model.\n\nThe retained-identity hypothesis is broader than six pairwise products. This result rejects **this operationalisation**, not every possible relational definition of Time. Conversely, a more elaborate post-hoc feature family should not be accepted without a newly frozen, independently evaluated dataset."},
        {"id": "evidence_block", "type": "table", "tableId": "evidence_table", "layout": "full"},
        {"id": "next", "type": "markdown", "body":
         "## Recommended next steps\n\n1. **Do not add another algebraic interaction to these same outcomes.** That would tune the theory to one source.\n2. Freeze a new source where continued identity, connection state and local change are independently recorded—not reconstructed from one another.\n3. Keep two future targets when possible: number of transitions remaining and physical duration remaining. Their separation was the clearest empirical shape in T461B.\n4. Require the parent relation to beat child B, additive A+B and a matched-capacity control on a genuinely untouched external medium.\n5. For lensing, replace correlation/dispersion with a genuinely independent second observable—such as separately inferred microlensing or lens-potential information—and use a lag-support rule that does not shrink with delay."},
        {"id": "questions", "type": "markdown", "body":
         "## Further questions\n\n- Is retained identity a scalar interaction at all, or a path/history operator that cannot be represented by pointwise products?\n- Does the framework require separate parent relations for **remaining cycles** and **remaining duration**?\n- Which observable can measure connection state independently of the same residual used to measure change?\n- What new medium provides repeated identity slices, an independent state child, an independent change child and a future target without endpoint leakage?"},
    ]

    datasets = {
        "headline": records(headline), "source_audit": records(audit), "evidence": records(evidence), "preview": records(preview),
        "yeast_divisions": records(divisions), "yeast_hours": records(hours), "yeast_bootstrap": records(boot_capacity),
        "yeast_example": records(example), "yeast_geometry": records(geometry_sample), "cross_coefficients": records(cross_coeff),
        "light_controls": records(calibration), "quasar_delays": records(delay_compare), "quasar_holdout": records(selectors),
        "quasar_scan": records(scan), "quasar_dependence": records(dependence), "eligibility": records(eligibility),
        "b_gates": records(b_gates),
    }
    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "t461_protocol"), widget["dataset"], generated)

    manifest = {
        "version": 1, "surface": "report", "title": title,
        "description": "Frozen correction, prospective yeast evidence, exact calibration, failed quasar bridge and ARA claim boundary for Time-as-retention relation.",
        "generatedAt": generated, "sources": sources, "cards": cards, "charts": charts, "tables": tables, "blocks": blocks,
    }
    snapshot = {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets}
    artifact = {"surface": "report", "manifest": manifest, "snapshot": snapshot, "sources": sources}
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
