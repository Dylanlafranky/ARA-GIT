from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent


def clean_records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.where(pd.notna(frame), None).to_json(orient="records"))


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    report_builder_code = Path(__file__).read_text(encoding="utf-8")
    scores = pd.read_csv(ROOT / "T432_HOLDOUT_CANDIDATE_SCORES.csv")
    persistent = scores[scores.target_type == "persistent"].copy()
    persistent["candidate_label"] = persistent.candidate.replace({
        "sqrt2_minus_1": "sqrt(2)-1",
        "exact_phi": "exact Phi",
        "fibonacci_8_21": "Fibonacci 8/21",
        "three_eighths": "3/8",
        "one_over_e": "1/e",
        "nearest_available_space": "nearest space",
        "development_fitted": "E35 fitted 114.15 deg",
        "half_turn": "half turn",
        "quarter_turn": "quarter turn",
    })
    rank14 = persistent[persistent.target_hour == 14][[
        "candidate", "candidate_label", "identity_balanced_score", "identity_balanced_angular_mae_deg",
        "identity_balanced_radial_mae", "point_count", "rank",
    ]].sort_values("identity_balanced_score")
    rank14 = rank14.rename(columns={"identity_balanced_score": "error_parent_radii", "identity_balanced_angular_mae_deg": "angular_mae_deg", "identity_balanced_radial_mae": "radial_mae_parent"})

    time_compare = persistent[["candidate", "candidate_label", "target_hour", "identity_balanced_score", "rank", "point_count"]].copy()
    time_compare = time_compare.rename(columns={"identity_balanced_score": "error_parent_radii"})
    time_compare["target_label"] = time_compare.target_hour.astype(str) + " h"

    per_identity = pd.read_csv(ROOT / "T432_HOLDOUT_PER_IDENTITY_SCORES.csv")
    keep = ["sqrt2_minus_1", "exact_phi", "fibonacci_8_21", "three_eighths", "development_fitted", "quarter_turn"]
    per_identity = per_identity[per_identity.candidate.isin(keep)].copy()
    per_identity["candidate_label"] = per_identity.candidate.replace({
        "sqrt2_minus_1": "sqrt(2)-1", "exact_phi": "exact Phi", "fibonacci_8_21": "Fibonacci 8/21",
        "three_eighths": "3/8", "development_fitted": "E35 fitted 114.15 deg", "quarter_turn": "quarter turn",
    })

    controls = pd.read_csv(ROOT / "T432_HOLDOUT_MECHANISM_CONTROLS.csv")
    pin = pd.read_csv(ROOT / "T432_HOLDOUT_PIN1_TIME_SHUFFLE_CONTROL.csv")
    pin = pin.rename(columns={"empirical_p_time_shuffle_as_good_or_better": "empirical_p_null_as_good_or_better"})
    pin["control"] = "PIN1 time shuffled"
    pin = pin[["candidate", "control", "empirical_p_null_as_good_or_better"]]
    control_plot = pd.concat([
        controls[["candidate", "control", "empirical_p_null_as_good_or_better"]], pin
    ], ignore_index=True)
    control_plot["candidate_label"] = control_plot.candidate.replace({"sqrt2_minus_1": "sqrt(2)-1", "exact_phi": "exact Phi"})
    control_plot["control_label"] = control_plot.control.replace({
        "random_increment": "random increment",
        "shuffled_persistent_ids": "shuffled lineage IDs",
        "destroyed_phase_continuity": "destroyed phase",
        "child_order_shuffled": "shuffled child order",
    })

    new_child = pd.read_csv(ROOT / "T432_HOLDOUT_CLEAR_NEW_CHILD_SCORES.csv")
    new_child = new_child[new_child.target_hour == 14].copy()
    new_child["candidate_label"] = new_child.candidate.replace({
        "nearest_available_space": "nearest space", "one_over_e": "1/e", "three_eighths": "3/8",
        "fibonacci_8_21": "Fibonacci 8/21", "exact_phi": "exact Phi", "sqrt2_minus_1": "sqrt(2)-1",
        "development_fitted": "E35 fitted 114.15 deg", "half_turn": "half turn", "quarter_turn": "quarter turn",
    })

    qa_json = json.loads((ROOT / "T432_HOLDOUT_PERSISTENT_PEAK_QA.json").read_text(encoding="utf-8"))
    qa_rows = []
    for identity, values in qa_json["identities"].items():
        qa_rows.append({
            "identity": identity,
            "persistent_at_14": values["persistent_at_14"],
            "unambiguous_fraction": values["unambiguous_fraction_scored_14"],
            "parent_radius_min_px": values["parent_radius_min_px"],
            "parent_radius_max_px": values["parent_radius_max_px"],
            "boundary_at_search_ceiling": values["parent_radius_max_px"] >= 359,
        })
    qa = pd.DataFrame(qa_rows)

    development = pd.read_csv(ROOT / "T432_DEVELOPMENT_CANDIDATE_SCORES.csv")
    dev14 = development[(development.target_type == "persistent") & (development.target_hour == 14)].copy()
    dev14 = dev14[["candidate", "identity_balanced_score", "rank"]].rename(columns={"identity_balanced_score": "error_parent_radii"})
    dev14["cohort"] = "E35 development"
    hold14 = rank14[["candidate", "error_parent_radii", "rank"]].copy()
    hold14["cohort"] = "E37 untouched"
    dev_holdout = pd.concat([dev14, hold14], ignore_index=True)
    dev_holdout["candidate_label"] = dev_holdout.candidate.replace(dict(zip(rank14.candidate, rank14.candidate_label)))

    sources = [
        {
            "id": "src_zenodo",
            "label": "Zenodo 3737795 — qDII-CLV3-PIN1-PI CZI series",
            "href": "https://zenodo.org/records/3737795",
            "query": {
                "description": "Sixteen checksum-verified CZI volumes from four meristem identities at 0, 5, 10 and 14 hours.",
                "filters": ["qDII-CLV3-PIN1-PI files only", "E35 development; E37 untouched transfer"],
                "tables_used": ["qDII-CLV3-PIN1-PI CZI volumes"],
            },
        },
        {
            "id": "src_study",
            "label": "eLife source study — plant morphogenesis and primordium initiation",
            "href": "https://elifesciences.org/articles/55832",
            "query": {"description": "Primary study associated with the imaging archive."},
        },
        {
            "id": "src_analysis",
            "label": "T432 frozen protocol, extracted lineages, candidate scores and null controls",
            "query": {
                "engine": "Python",
                "language": "python",
                "sql": report_builder_code,
                "description": "Candidate-blind PI registration, PIN1-supported persistent lineage tracking, frozen generator scoring and 2,000-draw mechanism controls.",
                "filters": ["ambiguous lineages excluded from primary scoring", "14 h primary target", "persistent identities balanced equally"],
                "metric_definitions": [
                    "Persistent score = mean Cartesian prediction error in parent-radius units, averaged within identity then across identities.",
                    "New-child score = angular MAE because no causal early radial trajectory exists for a child first seen after 5 h.",
                    "Empirical p = (1 + null draws scoring as well as or better than observed) / 2001.",
                ],
                "tables_used": [
                    "T432_HOLDOUT_CANDIDATE_SCORES.csv", "T432_HOLDOUT_PREDICTED_POINTS.csv",
                    "T432_HOLDOUT_MECHANISM_CONTROLS.csv", "T432_HOLDOUT_PIN1_TIME_SHUFFLE_CONTROL.csv",
                    "T432_HOLDOUT_PERSISTENT_PEAK_QA.json",
                ],
            },
        },
    ]

    blocks = [
        {"id": "title", "type": "markdown", "body": "# T432 — Whole-Identity Meristem Generator"},
        {"id": "summary", "type": "markdown", "sourceId": "src_analysis", "body": "## Technical summary\n\n**Exact Phi is not supported as the unique whole-identity generator in this test.** On the untouched E37 identities, `sqrt(2)-1` ranked first at both 10 h and 14 h; exact Phi ranked second. Exact Phi also failed the random-increment control (`p = 0.129`) and ranked fifth for the one clear new-child sector.\n\n**The stronger surviving result is ordered temporal structure, not a universal Phi constant.** Both leading irrational candidates beat shuffled lineage, destroyed-phase, shuffled-order and PIN1-time controls; reversing time changed the ranking. In ARA language, the complete parent retains an ordered child relation through time, but this dataset does not identify Phi as the sole handover spacing.\n\n**Verdict: structured but not Phi-specific, with an instrument limitation.** All 11 persistent holdout lineages were unambiguous, but the frozen E37 parent-radius detector reached its 359-pixel search ceiling in every frame. Angular results are usable; absolute radial and Cartesian scale should be treated as limited."},
        {"id": "finding_rank", "type": "markdown", "sourceId": "src_analysis", "body": "## The untouched transfer favours `sqrt(2)-1`, with Phi close but not first\n\nAt 14 h, `sqrt(2)-1` produced the lowest identity-balanced error at **0.478 parent radii**. Exact Phi followed at **0.528**, then Fibonacci 8/21 at **0.533**. Lower is better. The 10 h ordering was the same for the top three, so this is not a single-slice reversal."},
        {"id": "rank_chart_block", "type": "chart", "chartId": "rank14"},
        {"id": "time_stability", "type": "markdown", "sourceId": "src_analysis", "body": "## Rank stability is real, but the fitted development rule does not transfer\n\nThe E35-fitted increment was **114.15 degrees** and ranked first on E35, yet only seventh on untouched E37 at both target times. That failure is scientifically useful: it rejects a broad fitted recurrence as a transferable explanation. Exact Phi transfers better than that fitted rule, but still loses to `sqrt(2)-1`."},
        {"id": "time_chart_block", "type": "chart", "chartId": "time_compare"},
        {"id": "identity_split", "type": "markdown", "sourceId": "src_analysis", "body": "## The winner changes by biological identity\n\nE37-SAM5 is nearly tied among Phi, Fibonacci 8/21 and 3/8, while E37-SAM7 clearly favours `sqrt(2)-1`. The aggregate winner is therefore not a universal constant recovered independently in both identities. This directly fails the frozen requirement that exact Phi beat every competitor within each holdout identity."},
        {"id": "identity_chart_block", "type": "chart", "chartId": "identity14"},
        {"id": "controls", "type": "markdown", "sourceId": "src_analysis", "body": "## Ordered lineage and phase matter more than the exact Phi label\n\nValues below **0.05** mean the native score beat that mechanism-breaking null. Exact Phi passes the lineage, phase, order and PIN1-time controls, but not the arbitrary-increment control. `sqrt(2)-1` passes all five. This supports a repeatable non-closing child sequence while weakening a Phi-specific interpretation."},
        {"id": "control_chart_block", "type": "chart", "chartId": "controls"},
        {"id": "new_child", "type": "markdown", "sourceId": "src_analysis", "body": "## The only clear new child favours available space, not Phi\n\nOnly one newly appearing child persisted across 10 h and 14 h, so this target is underpowered. Its sector was closest to nearest-available-space (**3.4 degrees** error at 14 h); exact Phi was fifth (**24.9 degrees**). This is compatible with a distinction between preserving an established parent pattern and choosing the next open handover sector, but one event cannot establish that mechanism."},
        {"id": "new_child_chart_block", "type": "chart", "chartId": "new_child"},
        {"id": "scope", "type": "markdown", "body": "## What was measured\n\n**Who:** four complete Arabidopsis shoot-apical meristems; E35-SAM4/SAM6 developed the instrument and E37-SAM5/SAM7 were untouched identity holdouts.\n\n**What:** one parent boundary plus persistent child/primordium identities, expressed as radial position and ordered angle around the same parent.\n\n**When:** 0 and 5 h set phase, handedness and radial motion; 10 h was validation and 14 h the primary future target.\n\n**Where:** PI supplied registration and lineage continuity, PIN1 supplied connection/orientation structure, and CLV3 crosschecked the parent centre.\n\n**Why:** T431 reconstructed anonymous children per frame; T432 tested whether a frozen asymmetric sequence preserves and predicts the complete identity through time.\n\n**How:** candidate-blind extraction and persistent matching were followed by exact Phi and eight frozen comparators."},
        {"id": "qa_intro", "type": "markdown", "sourceId": "src_analysis", "body": "## Lineage gates pass; the radial boundary is capped\n\nBoth E37 identities retained at least five persistent children through 14 h, and every scored lineage was unambiguous. The boundary radius, however, hit the detector's upper search edge in all holdout frames. Candidate ranking is driven mostly by angular error and remains stable under a 5-pixel centre perturbation, but the reported parent-radius magnitude is not a clean physical scale estimate."},
        {"id": "qa_table_block", "type": "table", "tableId": "qa"},
        {"id": "method", "type": "markdown", "sourceId": "src_analysis", "body": "## Frozen design and validation\n\nThe protocol was hashed before target inspection. E35 alone set centre restrictions, parent/annulus detector thresholds, PI registration, lineage-link tolerances, ambiguity handling and the fitted comparator. E37 raw files were downloaded and checksum-verified but not extracted or opened until the extraction amendment was frozen.\n\nPrimary identity mapping used persistent lineage IDs; anonymous matching was not used for the headline. Null controls used seed `43220260825` and 2,000 draws. The PIN1-time control evaluated every one of the 24 channel-time permutations per identity before sampling the joint null."},
        {"id": "limitations", "type": "markdown", "body": "## Limitations that change the conclusion\n\n- Four frames are one short of the preferred six-frame chain.\n- Only two development and two holdout identities are available.\n- Same-time birth order is inferred radially, not observed continuously at initiation.\n- The E37 parent-radius detector saturates at the frozen search ceiling, limiting radial/Cartesian interpretation.\n- One clear new child is not enough for a stable handover-sector claim.\n- The development and holdout winner differ, so no constant is field-ready from this test."},
        {"id": "next", "type": "markdown", "body": "## Recommended next test\n\nUse a longer meristem time series with at least six slices and directly annotated primordium initiation order, while keeping the candidate list and scoring frozen. Measure two targets separately: (1) persistence of the established whole-parent arrangement and (2) the sector of each genuinely new child. That would distinguish a stable non-closing storage geometry from a nearest-space handover rule without forcing them to be the same ARA cut."},
        {"id": "questions", "type": "markdown", "body": "## Further questions\n\n- Does `sqrt(2)-1` remain first when parent boundaries are segmented without a search ceiling?\n- Is nearest-space consistently better for new-child insertion while irrational candidates better preserve existing lineages?\n- Does direct birth timing remove the E35/E37 disagreement produced by radial tie-breaking?\n- Which result replicates in an independent plant species or imaging laboratory?"},
    ]

    artifact = {
        "surface": "report",
        "manifest": {
            "version": 1,
            "surface": "report",
            "title": "T432 — Whole-Identity Meristem Generator",
            "description": "Frozen ARA test of persistent meristem child lineages and exact Phi against named competitors.",
            "generatedAt": generated,
            "sources": sources,
            "blocks": blocks,
            "charts": [
                {
                    "id": "rank14", "title": "Candidate error on the untouched 14 h holdout", "subtitle": "E37-SAM5 and E37-SAM7; 11 persistent children; lower error is better", "showDescription": True,
                    "question": "Which frozen generator best predicts the 14 h whole-parent layout?", "rationale": "A sorted horizontal bar makes the candidate ranking and near-ties directly comparable.",
                    "intent": "comparison", "type": "horizontalBar", "dataset": "rank14", "sourceId": "src_analysis", "layout": "full",
                    "encodings": {"x": {"field": "candidate_label", "type": "nominal", "label": "Candidate"}, "y": {"field": "error_parent_radii", "type": "quantitative", "label": "Mean Cartesian error", "unit": "parent radii"}, "tooltip": [{"field": "rank", "label": "Rank"}, {"field": "angular_mae_deg", "label": "Angular MAE", "unit": "degrees"}, {"field": "point_count", "label": "Children"}]},
                    "valueFormat": "number", "palette": {"kind": "categorical", "name": "blue"}, "settings": {"orientation": "horizontal", "sort": "ascending", "showValues": True}, "surface": {"surface": "explorer", "viewMode": "both"},
                },
                {
                    "id": "time_compare", "title": "Candidate errors at 10 h and 14 h", "subtitle": "Untouched E37 persistent children; grouped target-time comparison", "showDescription": True,
                    "question": "Does candidate ordering persist across both future slices?", "rationale": "Grouped bars are more honest than a two-point trend line.",
                    "intent": "comparison", "type": "bar", "dataset": "time_compare", "sourceId": "src_analysis", "layout": "full",
                    "encodings": {"x": {"field": "candidate_label", "type": "nominal", "label": "Candidate"}, "y": {"field": "error_parent_radii", "type": "quantitative", "label": "Mean Cartesian error", "unit": "parent radii"}, "color": {"field": "target_label", "type": "nominal", "label": "Target time"}, "tooltip": [{"field": "rank", "label": "Rank"}, {"field": "point_count", "label": "Children"}]},
                    "valueFormat": "number", "palette": {"kind": "categorical", "name": "blue-orange"}, "legend": {"position": "bottom", "title": "Target time"}, "settings": {"groupMode": "grouped"}, "surface": {"surface": "explorer", "viewMode": "both"},
                },
                {
                    "id": "identity14", "title": "Candidate error within each E37 identity", "subtitle": "14 h persistent-child score; selected candidates shown", "showDescription": True,
                    "question": "Does one generator win separately in both biological identities?", "rationale": "Grouped bars expose the identity-level disagreement hidden by the aggregate.",
                    "intent": "comparison", "type": "bar", "dataset": "per_identity", "sourceId": "src_analysis", "layout": "full",
                    "encodings": {"x": {"field": "candidate_label", "type": "nominal", "label": "Candidate"}, "y": {"field": "mean_cartesian_error_parent", "type": "quantitative", "label": "Mean error", "unit": "parent radii"}, "color": {"field": "identity", "type": "nominal", "label": "Identity"}},
                    "valueFormat": "number", "palette": {"kind": "categorical", "name": "blue-orange"}, "legend": {"position": "bottom", "title": "Identity"}, "settings": {"groupMode": "grouped"}, "surface": {"surface": "explorer", "viewMode": "both"},
                },
                {
                    "id": "controls", "title": "Empirical p-values for mechanism-breaking controls", "subtitle": "2,000 draws per stochastic control; values below 0.05 pass", "showDescription": True,
                    "question": "Do the leading candidates beat destroyed lineage, phase, order and channel-time structure?", "rationale": "Grouped bars against a fixed 0.05 reference show which gates pass.",
                    "intent": "comparison", "type": "bar", "dataset": "controls", "sourceId": "src_analysis", "layout": "full",
                    "encodings": {"x": {"field": "control_label", "type": "nominal", "label": "Control"}, "y": {"field": "empirical_p_null_as_good_or_better", "type": "quantitative", "label": "Empirical p"}, "color": {"field": "candidate_label", "type": "nominal", "label": "Candidate"}},
                    "referenceLines": [{"axis": "y", "value": 0.05, "label": "frozen gate 0.05", "color": "neutral", "lineStyle": "dashed"}], "valueFormat": "number", "palette": {"kind": "categorical", "name": "blue-orange"}, "legend": {"position": "bottom", "title": "Candidate"}, "settings": {"groupMode": "grouped"}, "surface": {"surface": "explorer", "viewMode": "both"},
                },
                {
                    "id": "new_child", "title": "Angular error for the one clear new child", "subtitle": "E37-SAM7 at 14 h; lower degrees are better; n = 1", "showDescription": True,
                    "question": "Which frozen rule best predicts the new-child sector?", "rationale": "A sorted bar is appropriate for a single underpowered but exact comparison.",
                    "intent": "comparison", "type": "horizontalBar", "dataset": "new_child", "sourceId": "src_analysis", "layout": "full",
                    "encodings": {"x": {"field": "candidate_label", "type": "nominal", "label": "Candidate"}, "y": {"field": "identity_balanced_angular_mae_deg", "type": "quantitative", "label": "Angular error", "unit": "degrees"}},
                    "valueFormat": "number", "palette": {"kind": "categorical", "name": "yellow"}, "settings": {"orientation": "horizontal", "sort": "ascending", "showValues": True}, "surface": {"surface": "explorer", "viewMode": "both"},
                },
            ],
            "tables": [
                {
                    "id": "qa", "title": "Holdout lineage and boundary quality", "subtitle": "14 h persistence and entire-lineage ambiguity checks by identity", "showDescription": True,
                    "dataset": "qa", "sourceId": "src_analysis", "layout": "full", "density": "spacious",
                    "defaultSort": {"field": "identity", "direction": "asc"},
                    "columns": [
                        {"field": "identity", "label": "Identity", "type": "text"},
                        {"field": "persistent_at_14", "label": "Persistent children", "format": "number"},
                        {"field": "unambiguous_fraction", "label": "Unambiguous share", "format": "percent"},
                        {"field": "parent_radius_min_px", "label": "Min parent radius", "format": "number"},
                        {"field": "parent_radius_max_px", "label": "Max parent radius", "format": "number"},
                        {"field": "boundary_at_search_ceiling", "label": "At search ceiling", "type": "text"},
                    ],
                }
            ],
        },
        "snapshot": {
            "version": 1,
            "generatedAt": generated,
            "status": "ready",
            "datasets": {
                "rank14": clean_records(rank14),
                "time_compare": clean_records(time_compare),
                "per_identity": clean_records(per_identity),
                "controls": clean_records(control_plot),
                "new_child": clean_records(new_child),
                "qa": clean_records(qa),
                "development_vs_holdout": clean_records(dev_holdout),
            },
        },
        "sources": sources,
    }
    # Portable report validation requires the exact chart/table selection SQL
    # directly on every native evidence object. These DuckDB queries reproduce
    # the reviewed snapshot rows from the durable T432 result files.
    evidence_sql = {
        "rank14": (
            "SELECT candidate, identity_balanced_score AS error_parent_radii, "
            "identity_balanced_angular_mae_deg AS angular_mae_deg, "
            "identity_balanced_radial_mae AS radial_mae_parent, point_count, rank "
            "FROM read_csv_auto('T432_HOLDOUT_CANDIDATE_SCORES.csv') "
            "WHERE target_type = 'persistent' AND target_hour = 14 "
            "ORDER BY error_parent_radii ASC"
        ),
        "time_compare": (
            "SELECT candidate, target_hour, identity_balanced_score AS error_parent_radii, rank, point_count "
            "FROM read_csv_auto('T432_HOLDOUT_CANDIDATE_SCORES.csv') "
            "WHERE target_type = 'persistent' AND target_hour IN (10, 14)"
        ),
        "identity14": (
            "SELECT identity, candidate, mean_cartesian_error_parent, angular_mae_deg, radial_mae_parent "
            "FROM read_csv_auto('T432_HOLDOUT_PER_IDENTITY_SCORES.csv') "
            "WHERE candidate IN ('sqrt2_minus_1','exact_phi','fibonacci_8_21','three_eighths','development_fitted','quarter_turn')"
        ),
        "controls": (
            "SELECT candidate, control, empirical_p_null_as_good_or_better "
            "FROM read_csv_auto('T432_HOLDOUT_MECHANISM_CONTROLS.csv') "
            "UNION ALL SELECT candidate, 'PIN1 time shuffled' AS control, "
            "empirical_p_time_shuffle_as_good_or_better AS empirical_p_null_as_good_or_better "
            "FROM read_csv_auto('T432_HOLDOUT_PIN1_TIME_SHUFFLE_CONTROL.csv')"
        ),
        "new_child": (
            "SELECT candidate, identity_balanced_angular_mae_deg, rank, point_count "
            "FROM read_csv_auto('T432_HOLDOUT_CLEAR_NEW_CHILD_SCORES.csv') "
            "WHERE target_hour = 14 ORDER BY identity_balanced_angular_mae_deg ASC"
        ),
        "qa": (
            "SELECT identity, persistent_at_14, unambiguous_fraction_scored_14 AS unambiguous_fraction, "
            "parent_radius_min_px, parent_radius_max_px, parent_radius_max_px >= 359 AS boundary_at_search_ceiling "
            "FROM read_json_auto('T432_HOLDOUT_PERSISTENT_PEAK_QA.json')"
        ),
    }
    evidence_tables = {
        "rank14": ["T432_HOLDOUT_CANDIDATE_SCORES.csv"],
        "time_compare": ["T432_HOLDOUT_CANDIDATE_SCORES.csv"],
        "identity14": ["T432_HOLDOUT_PER_IDENTITY_SCORES.csv"],
        "controls": ["T432_HOLDOUT_MECHANISM_CONTROLS.csv", "T432_HOLDOUT_PIN1_TIME_SHUFFLE_CONTROL.csv"],
        "new_child": ["T432_HOLDOUT_CLEAR_NEW_CHILD_SCORES.csv"],
        "qa": ["T432_HOLDOUT_PERSISTENT_PEAK_QA.json"],
    }
    for evidence in artifact["manifest"]["charts"] + artifact["manifest"]["tables"]:
        evidence["source"] = {
            "query": {
                "sql": evidence_sql[evidence["id"]],
                "description": f"Select the reviewed rows used by the {evidence['id']} evidence block.",
                "engine": "DuckDB",
                "language": "sql",
            },
            "tables": evidence_tables[evidence["id"]],
        }
    output = ROOT / "T432_report_artifact.json"
    output.write_text(json.dumps(artifact, indent=2, allow_nan=False), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
