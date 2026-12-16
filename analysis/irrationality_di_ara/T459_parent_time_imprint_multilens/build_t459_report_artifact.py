"""Build the graph-heavy canonical portable report artifact for T459."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records"))


def source_query(source_id: str, dataset: str, generated: str) -> dict:
    return {
        "id": source_id,
        "label": "T459 bounded analytical snapshot",
        "query": {
            "language": "sql",
            "sql": f"SELECT * FROM {dataset};",
            "description": f"Return the complete bounded {dataset} dataset used by this widget.",
            "executed_at": generated,
            "tables_used": [dataset],
        },
    }


def chart(
    chart_id: str, title: str, chart_type: str, subtitle: str, dataset: str,
    source_id: str, x: tuple[str, str, str], y: tuple[str, str, str],
    color: tuple[str, str, str] | None = None, tooltip: list[dict] | None = None,
    intent: str = "relationship",
) -> dict:
    encodings: dict = {
        "x": {"field": x[0], "type": x[1], "label": x[2]},
        "y": {"field": y[0], "type": y[1], "label": y[2]},
    }
    if color:
        encodings["color"] = {"field": color[0], "type": color[1], "label": color[2]}
    if tooltip:
        encodings["tooltip"] = tooltip
    return {
        "id": chart_id, "title": title, "type": chart_type, "intent": intent,
        "subtitle": subtitle, "dataset": dataset, "sourceId": source_id,
        "encodings": encodings, "layout": "full",
    }


def table(table_id: str, title: str, subtitle: str, dataset: str, source_id: str,
          sort_field: str, columns: list[dict]) -> dict:
    return {
        "id": table_id, "title": title, "subtitle": subtitle, "dataset": dataset,
        "sourceId": source_id, "defaultSort": {"field": sort_field, "direction": "asc"},
        "columns": columns, "layout": "full",
    }


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T459_RESULT.json").read_text(encoding="utf-8"))
    inventory = pd.read_csv(RESULTS / "T459_SOURCE_INVENTORY.csv")
    raw = pd.read_csv(RESULTS / "T459_RAW_LIGHT_CURVES_LONG.csv")
    scans = pd.read_csv(RESULTS / "T459_LAG_SCANS.csv")
    loso = pd.read_csv(RESULTS / "T459_LAG_LOSO.csv")
    delays = pd.read_csv(RESULTS / "T459_DELAY_SUMMARY.csv")
    controls = pd.read_csv(RESULTS / "T459_HOLDOUT_CONTROLS.csv")
    aligned = pd.read_csv(RESULTS / "T459_ALIGNED_LONG.csv")
    geometry = pd.read_csv(RESULTS / "T459_ROLLING_GEOMETRY.csv")
    phase = pd.read_csv(RESULTS / "T459_PHASE_HISTORIES.csv")
    path_metrics = pd.read_csv(RESULTS / "T459_PATH_METRICS.csv")
    path_controls = pd.read_csv(RESULTS / "T459_PATH_SHUFFLE_CONTROLS.csv")
    bridge = pd.read_csv(RESULTS / "T459_STATIC_PARENT_BRIDGE.csv")
    system_bridge = pd.read_csv(RESULTS / "T459_STATIC_SYSTEM_BRIDGE.csv")
    system_summary = pd.read_csv(RESULTS / "T459_SYSTEM_SUMMARY.csv")
    crosswalk = pd.read_csv(RESULTS / "T459_ARA_SCIENCE_CROSSWALK.csv")

    systems = ["HE0435−1223", "RXJ1131−1231", "WFI2033−4723"]
    slugs = {"HE0435−1223": "he", "RXJ1131−1231": "rx", "WFI2033−4723": "wfi"}

    # Bounded chart datasets. Complete data remain in the adjacent CSV files.
    raw_sample_parts = []
    for (system, image, instrument), part in raw.groupby(["system", "image", "instrument"]):
        # Bound each instrument/image trace to about 100 points. RXJ1131 has
        # four retained telescopes, so a looser per-trace cap can exceed the
        # portable reader's 2,000-row dataset ceiling even though the CSV is fine.
        stride = max(1, int(np.ceil(len(part) / 100)))
        sample = part.sort_values("mjd").iloc[::stride].copy()
        sample["branch_label"] = f"{image} · {instrument}"
        raw_sample_parts.append(sample)
    raw_sample = pd.concat(raw_sample_parts, ignore_index=True)

    scan_sample = scans.sort_values(["system", "image", "delay_days"]).groupby(
        ["system", "image"], group_keys=False
    ).apply(lambda part: part.iloc[::4], include_groups=False).reset_index(drop=True)
    # groupby/apply omits grouping columns in recent pandas, restore deterministically.
    scan_parts = []
    for (system, image), part in scans.groupby(["system", "image"]):
        sample = part.sort_values("delay_days").iloc[::4].copy()
        sample["branch_label"] = f"{system} · {image}−B"
        scan_parts.append(sample)
    scan_sample = pd.concat(scan_parts, ignore_index=True)

    delay_compare = delays.melt(
        id_vars=["system", "branch"], value_vars=["learned_delay_days", "published_delay_days"],
        var_name="estimate", value_name="delay_days"
    )
    delay_compare["estimate"] = delay_compare.estimate.map({
        "learned_delay_days": "Frozen development estimate",
        "published_delay_days": "Published landmark",
    })
    delay_compare["branch_label"] = delay_compare.system + " · " + delay_compare.branch
    delays["branch_label"] = delays.system + " · " + delays.branch
    delays["direction"] = np.where(delays.holdout_improvement_pct > 0, "Improves unseen chronology", "Does not beat zero lag")
    loso["branch_label"] = loso.system + " · " + loso.image + "−B"

    holdout_aligned = aligned[aligned.split.eq("holdout")].dropna(subset=["centred_brightness_mag"]).copy()
    holdout_aligned["branch_label"] = holdout_aligned.image + " · " + holdout_aligned.instrument

    phase_holdout = phase[phase.split.eq("holdout")].copy()
    phase_holdout["trajectory"] = (
        phase_holdout.instrument.astype(str) + " · season " + phase_holdout.season.astype(str)
    )
    phase_median = phase_holdout.groupby(["system", "phase_bin"], as_index=False).agg(
        local_phase=("local_phase", "median"),
        light_coherence_ara=("light_coherence_ara", "median"),
        connection_residual_ara=("connection_residual_ara", "median"),
        trajectories=("trajectory", "nunique"),
    )
    phase_median_long = phase_median.melt(
        id_vars=["system", "phase_bin", "local_phase", "trajectories"],
        value_vars=["light_coherence_ara", "connection_residual_ara"],
        var_name="coordinate", value_name="ara_coordinate"
    )
    phase_median_long["coordinate"] = phase_median_long.coordinate.map({
        "light_coherence_ara": "Light-child coherence C_L",
        "connection_residual_ara": "Residual connection Γ_C",
    })

    holdout_path_controls = path_controls[path_controls.split.eq("holdout")].copy()
    control_compare = holdout_path_controls.melt(
        id_vars=["system", "instrument", "season", "metric", "empirical_p"],
        value_vars=["observed", "shuffle_median"], var_name="ordering", value_name="value"
    )
    control_compare["ordering"] = control_compare.ordering.map({
        "observed": "Chronological path", "shuffle_median": "Shuffled-order median"
    })
    control_compare["path"] = control_compare.system + " · " + control_compare.instrument + " S" + control_compare.season.astype(str)

    orientation = path_metrics[
        path_metrics.split.eq("holdout") & path_metrics.ordering.isin(["chronological", "time reversed"])
    ].copy()
    orientation["path"] = orientation.system + " · " + orientation.instrument + " S" + orientation.season.astype(str)

    bridge_plot = system_bridge.copy()
    bridge_plot["system_label"] = bridge_plot.system
    bridge_plot["ordering_note"] = "Static system comparison—not chronology"

    loop_sig = holdout_path_controls[
        holdout_path_controls.metric.eq("loop_area_norm") & holdout_path_controls.empirical_p.le(0.05)
    ]
    return_sig = holdout_path_controls[
        holdout_path_controls.metric.eq("return_ratio") & holdout_path_controls.empirical_p.le(0.05)
    ]
    turn_sig = holdout_path_controls[
        holdout_path_controls.metric.eq("turn_consistency") & holdout_path_controls.empirical_p.le(0.05)
    ]

    headline = pd.DataFrame([{
        "systems": result["systems"], "epochs": result["real_epochs"],
        "measurements": result["real_light_measurements"], "branches": result["branches"],
        "branches_improving": result["branches_beating_zero_holdout"],
        "median_delay_error_days": result["median_absolute_published_delay_error_days"],
        "median_holdout_improvement_pct": result["median_holdout_improvement_pct"],
        "holdout_paths": result["chronological_holdout_paths"],
        "significant_bends": int(len(loop_sig)), "significant_returns": int(len(return_sig)),
        "significant_turn_consistency": int(len(turn_sig)),
    }])

    sources = [
        {
            "id": "vizier_multilens", "label": "COSMOGRAIL real multi-lens light curves in VizieR",
            "url": "https://vizier.cds.unistra.fr/",
            "query": {"language": "tsv", "description": "Verbatim public R-band monitoring tables for HE0435−1223, RXJ1131−1231, WFI2033−4723 and PG1115+080.",
                      "executed_at": generated,
                      "tables_used": ["J/MNRAS/465/4914/fig2", "J/A+A/556/A22/fig4", "J/A+A/629/A97/c2", "J/A+A/629/A97/ecam", "J/A+A/616/A183/fig2"],
                      "metric_definitions": ["Magnitude is inverse: smaller values are brighter.", "One >60-day gap defines a new observing season.", "The final three seasons of each primary system are holdout."]},
        },
        {
            "id": "h0licow_distances", "label": "H0LiCOW XIII lens-distance compilation",
            "url": "https://arxiv.org/abs/1907.04869",
            "query": {"language": "paper", "description": "Published time-delay distances and their uncertainty context.",
                      "executed_at": generated, "tables_used": ["H0LiCOW XIII distance table"],
                      "metric_definitions": ["D_delta_t is model-dependent and inferred using time-delay information.", "Delta t = (D_delta_t/c) Delta phi."]},
        },
        {
            "id": "t459_protocol", "label": "Frozen T459 protocol and chart contract",
            "query": {"language": "markdown", "description": "Pre-execution hierarchy, data split, estimator, controls, ARA coordinates and claim boundary.",
                      "executed_at": generated, "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md", "DESIGN.md"]},
        },
        {
            "id": "t459_analysis", "label": "Reproducible T459 multi-lens analysis",
            "query": {"language": "python", "description": "Fixed lag scan, leave-one-season-out stability, future transfer, independent child plane, chronological bend/return controls and static distance bridge.",
                      "executed_at": generated,
                      "tables_used": ["analyze_t459.py", "T459_DELAY_SUMMARY.csv", "T459_PATH_METRICS.csv", "T459_PATH_SHUFFLE_CONTROLS.csv"]},
        },
    ]

    cards = [
        {"id": "systems", "description": "Independent real lensed-quasar chronologies.", "dataset": "headline", "sourceId": "vizier_multilens", "metrics": [{"label": "Primary systems", "field": "systems", "format": "number"}]},
        {"id": "epochs", "description": "Real observing dates retained across primary systems.", "dataset": "headline", "sourceId": "vizier_multilens", "metrics": [{"label": "Real epochs", "field": "epochs", "format": "number"}]},
        {"id": "branches", "description": "Unseen child branches improved over zero lag.", "dataset": "headline", "sourceId": "t459_analysis", "metrics": [{"label": "Branches improving", "field": "branches_improving", "format": "number", "suffix": "/8"}]},
        {"id": "delay_error", "description": "Development fit versus published B-relative landmarks.", "dataset": "headline", "sourceId": "t459_analysis", "metrics": [{"label": "Median |delay difference|", "field": "median_delay_error_days", "format": "number", "suffix": " d"}]},
        {"id": "improvement", "description": "Median unseen dispersion reduction versus zero lag.", "dataset": "headline", "sourceId": "t459_analysis", "metrics": [{"label": "Median holdout gain", "field": "median_holdout_improvement_pct", "format": "number", "suffix": "%"}]},
        {"id": "bends", "description": "Holdout paths with loop area beyond 95% of shuffled orderings.", "dataset": "headline", "sourceId": "t459_analysis", "metrics": [{"label": "Unusual bends/areas", "field": "significant_bends", "format": "number", "suffix": "/10"}]},
        {"id": "returns", "description": "Holdout paths returning unusually close to their start.", "dataset": "headline", "sourceId": "t459_analysis", "metrics": [{"label": "Unusual returns", "field": "significant_returns", "format": "number", "suffix": "/10"}]},
    ]

    charts: list[dict] = []
    for system in systems:
        slug = slugs[system]
        charts.append(chart(
            f"raw_{slug}", f"{system}: the observed Light children through real monitoring time", "line",
            "Raw R-band magnitude. Lower magnitude means brighter; separate instrument names are retained rather than silently fused.",
            f"raw_{slug}", "vizier_multilens",
            ("year_approx", "quantitative", "Approximate calendar year"),
            ("magnitude", "quantitative", "Observed R-band magnitude"),
            ("branch_label", "nominal", "Image and instrument"), intent="trend"
        ))
        charts.append(chart(
            f"lag_{slug}", f"{system}: complete frozen delay landscape", "line",
            "The valley—not only the minimum—shows localisation, aliases and weak short-delay branches. The same ±120-day range is used for every lens.",
            f"lag_{slug}", "t459_analysis",
            ("delay_days", "quantitative", "Candidate branch delay relative to B (days)"),
            ("relative_dispersion", "quantitative", "Dispersion divided by branch minimum"),
            ("branch_label", "nominal", "Child branch"), intent="trend"
        ))
        charts.append(chart(
            f"aligned_{slug}", f"{system}: unseen seasons after development-only timing alignment", "line",
            "Up means brighter after a seasonal vertical offset. Horizontal shifts are frozen from development seasons; holdout never chooses its own delay.",
            f"aligned_{slug}", "t459_analysis",
            ("mjd", "quantitative", "Reconstructed shared-source MJD (days)"),
            ("centred_brightness_mag", "quantitative", "Season-centred brightness proxy (mag)"),
            ("branch_label", "nominal", "Image and instrument"), intent="trend"
        ))
        charts.append(chart(
            f"plane_{slug}", f"{system}: chronological child-plane paths in unseen seasons", "line",
            "Each coloured line is one season/instrument followed in time. C_L and Γ_C are independently defined; they are not forced to add to two.",
            f"phase_{slug}", "t459_analysis",
            ("light_coherence_ara", "quantitative", "Light-child coherence C_L (0–2)"),
            ("connection_residual_ara", "quantitative", "Residual connection Γ_C (0–2)"),
            ("trajectory", "nominal", "Chronological path"), intent="relationship"
        ))
        charts.append(chart(
            f"phase_{slug}", f"{system}: median coordinate histories across the local season cycle", "line",
            "Local phase is only each observed season's chronological 0→1 progress. It reveals shared shape without claiming a universal clock.",
            f"phase_median_{slug}", "t459_analysis",
            ("local_phase", "quantitative", "Local observing-season phase (0–1)"),
            ("ara_coordinate", "quantitative", "Independent ARA display coordinate (0–2)"),
            ("coordinate", "nominal", "Measured coordinate"), intent="trend"
        ))

    charts.extend([
        chart("delay_comparison", "Frozen timing estimates reproduce the published branch ordering and scale", "bar",
              "The largest discrepancy is RXJ1131 D−B at 4.6 days; the median absolute difference across all eight branches is 1.5 days.",
              "delay_compare", "t459_analysis", ("branch_label", "nominal", "Light child relative to B"),
              ("delay_days", "quantitative", "Signed delay (days)"), ("estimate", "nominal", "Timing source"), intent="comparison"),
        chart("holdout_improvement", "Seven of eight branches improve genuinely unseen chronology", "bar",
              "Positive means the frozen development delay aligns future fluctuations better than zero lag. RXJ1131 A−B is the only negative branch and its published lag is only 0.7 days.",
              "delays", "t459_analysis", ("branch_label", "nominal", "Light child relative to B"),
              ("holdout_improvement_pct", "quantitative", "Holdout dispersion improvement versus zero lag (%)"),
              ("direction", "nominal", "Outcome"), intent="comparison"),
        chart("loso_stability", "Leave-one-season-out timing shows which branch minima are stable", "scatter",
              "Every point refits after omitting one development season. Vertical scatter is real estimator sensitivity, not an error bar invented after the fit.",
              "loso", "t459_analysis", ("omitted_season", "quantitative", "Omitted development season"),
              ("delay_days", "quantitative", "Refitted delay relative to B (days)"),
              ("branch_label", "nominal", "System and child branch"), intent="distribution"),
        chart("loop_area_control", "Bending/area appears repeatedly, but not in every holdout path", "bar",
              "Observed loop area is compared with 200 within-path shuffled orderings. Five of ten paths exceed the 95th shuffled percentile.",
              "control_loop", "t459_analysis", ("path", "nominal", "Holdout chronological path"),
              ("value", "quantitative", "Normalised enclosed/bending area"),
              ("ordering", "nominal", "Path ordering"), intent="comparison"),
        chart("return_control", "Full return/reclosure is not the replicated geometry", "bar",
              "Lower return ratio means the endpoint returns nearer the start relative to maximum excursion. Only HE0435 season 12 is unusually low against shuffled order.",
              "control_return", "t459_analysis", ("path", "nominal", "Holdout chronological path"),
              ("value", "quantitative", "Return ratio: endpoint distance / maximum excursion"),
              ("ordering", "nominal", "Path ordering"), intent="comparison"),
        chart("orientation_reverse", "Time reversal preserves shape but flips path orientation", "bar",
              "A genuine order-sensitive quantity should change sign when the same points are traversed backward. This control does exactly that without changing the points.",
              "orientation", "t459_analysis", ("path", "nominal", "Holdout path"),
              ("signed_turn_rad", "quantitative", "Signed cumulative turn (radians)"),
              ("ordering", "nominal", "Traversal order"), intent="comparison"),
        chart("static_distance_delay", "Static parent-scale comparison: distance context versus delay scale", "line",
              "The four systems do not trace time here. Their static ordering is visibly non-monotonic, so this is not the requested returning wave.",
              "bridge_plot", "h0licow_distances", ("Ddt_Mpc", "quantitative", "Published time-delay distance DΔt (Mpc)"),
              ("median_abs_delay_days", "quantitative", "Median absolute published branch delay (days)"),
              ("system_label", "nominal", "Lens system"), intent="relationship"),
        chart("static_distance_phi", "Dividing delay by DΔt leaves the model-dependent Fermat coordinate", "scatter",
              "This removes the published distance factor algebraically, but is post-hoc: DΔt was inferred using the delay and lens model, so it is not an independent information lock.",
              "bridge_plot", "h0licow_distances", ("Ddt_Mpc", "quantitative", "Published time-delay distance DΔt (Mpc)"),
              ("median_abs_delta_phi_1e12", "quantitative", "Median |implied Δφ| (×10⁻¹²)"),
              ("system_label", "nominal", "Lens system"), intent="relationship"),
    ])

    tables = [
        table("delay_table", "Exact branch timing and unseen transfer", "B is zero within each system; positive and negative signs are preserved.",
              "delays", "t459_analysis", "branch_label", [
                  {"field": "branch_label", "label": "System · branch"},
                  {"field": "learned_delay_days", "label": "Learned delay (d)", "format": "number"},
                  {"field": "published_delay_days", "label": "Published delay (d)", "format": "number"},
                  {"field": "absolute_error_days", "label": "Absolute difference (d)", "format": "number"},
                  {"field": "loso_q25_days", "label": "LOSO Q25 (d)", "format": "number"},
                  {"field": "loso_q75_days", "label": "LOSO Q75 (d)", "format": "number"},
                  {"field": "holdout_improvement_pct", "label": "Holdout gain (%)", "format": "number"},
              ]),
        table("system_table", "System-level result summary", "Path metrics use only the final three seasons and remain descriptive at system level.",
              "system_summary", "t459_analysis", "system", [
                  {"field": "system", "label": "System"}, {"field": "epochs", "label": "Epochs", "format": "number"},
                  {"field": "seasons", "label": "Seasons", "format": "number"},
                  {"field": "median_abs_error_days", "label": "Median delay difference (d)", "format": "number"},
                  {"field": "median_holdout_improvement_pct", "label": "Median holdout gain (%)", "format": "number"},
                  {"field": "median_return_ratio", "label": "Median return ratio", "format": "number"},
                  {"field": "median_turn_consistency", "label": "Median turn consistency", "format": "number"},
              ]),
        table("path_control_table", "Every holdout path against shuffled chronology", "The p-value is empirical from 200 within-path shuffles; the shape remains visible regardless of threshold.",
              "path_controls", "t459_analysis", "system", [
                  {"field": "system", "label": "System"}, {"field": "instrument", "label": "Instrument"},
                  {"field": "season", "label": "Season", "format": "number"}, {"field": "metric", "label": "Metric"},
                  {"field": "observed", "label": "Observed", "format": "number"},
                  {"field": "shuffle_median", "label": "Shuffle median", "format": "number"},
                  {"field": "empirical_p", "label": "Empirical p", "format": "number"},
              ]),
        table("source_table", "Source and quarantine audit", "Invalid anti-bot pages are listed explicitly and have zero analysed rows.",
              "inventory", "vizier_multilens", "system", [
                  {"field": "system", "label": "System"}, {"field": "file", "label": "Local source file"},
                  {"field": "table_id", "label": "VizieR table"}, {"field": "usable_rows_system", "label": "Usable rows", "format": "number"},
                  {"field": "seasons", "label": "Seasons", "format": "number"}, {"field": "status", "label": "Status"},
                  {"field": "sha256", "label": "SHA-256"},
              ]),
        table("crosswalk_table", "ARA-to-science identity audit", "The table prevents a measured child relation from being renamed as a directly observed parent.",
              "crosswalk", "t459_protocol", "ara_identity", [
                  {"field": "ara_identity", "label": "ARA identity"}, {"field": "science_measurement", "label": "Scientific measurement"},
                  {"field": "status", "label": "Evidence status"}, {"field": "unit", "label": "Unit"},
              ]),
    ]

    title = "T459 — Parent-Time Imprint Across Real Lensed-Light Children"
    blocks: list[dict] = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "result_first", "type": "markdown", "sourceId": "t459_analysis", "body":
         "## Result first\n\n**Yes: the relative-Time imprint replicates across real Light children.** A single frozen estimator trained only on early seasons beats zero lag on **7 of 8** future branches, with **1.5 days median absolute difference** from published delays and **13.1% median unseen dispersion improvement**. The one miss is RXJ1131 A−B, whose established delay is only 0.7 days—smaller than the monitoring cadence can reliably resolve.\n\n**The next geometric claim splits in two.** Chronological bending/area is unusually large in **5 of 10** holdout paths, including both WFI2033 paths. But close return/reclosure is unusual in only **1 of 10**. The data therefore support a recurring bend/excursion, not yet a population-wide circular return."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["systems", "epochs", "branches", "delay_error", "improvement", "bends", "returns"]},
        {"id": "identity", "type": "markdown", "body":
         "## Identity and scale before interpretation\n\n**Parent:** proposed Time relation `P_T`. **Children:** directly recorded lensed Light histories `C_L,i`. **Measured parent imprint:** relative arrival delay between children. **Second child-facing coordinate:** residual branch disagreement `Γ_C`, which mixes microlensing, calibration, noise and unresolved lens structure. **External context:** published `DΔt`, which is not an independent parent observation because the standard inference already uses the delay.\n\nThis test never relabels Light as Time. It asks whether one parent relation is recoverable from several Light children and whether the independently constructed child plane bends or returns through chronology."},
        {"id": "crosswalk_block", "type": "table", "tableId": "crosswalk_table", "layout": "full"},
        {"id": "sources_intro", "type": "markdown", "body":
         "## 1. What the real data contain\n\nHE0435 supplies 884 epochs over 13 seasons; RXJ1131 supplies 707 epochs over 9 seasons and retains telescope identity; WFI2033 supplies 644 epochs over 16 seasons from two Euler cameras. PG1115 has only one public high-cadence season here, so it appears only in the static distance comparison. It is not presented as a chronological replication."},
    ]
    for system in systems:
        slug = slugs[system]
        blocks.append({"id": f"raw_{slug}_block", "type": "chart", "chartId": f"raw_{slug}", "layout": "full"})
    blocks.extend([
        {"id": "source_table_block", "type": "table", "tableId": "source_table", "layout": "full"},
        {"id": "timing_intro", "type": "markdown", "body":
         "## 2. Recovering the parent-Time imprint from child timing\n\nFor each branch, the method scans −120 to +120 days in 0.2-day steps. It interpolates only inside one instrument and within 20 days, removes only a vertical nuisance offset per season, and chooses the lowest residual dispersion on development seasons. The final three seasons cannot move the chosen delay. Leave-one-season-out repeats the entire search to expose sensitivity."},
    ])
    for system in systems:
        slug = slugs[system]
        blocks.append({"id": f"lag_{slug}_block", "type": "chart", "chartId": f"lag_{slug}", "layout": "full"})
    blocks.extend([
        {"id": "delay_compare_block", "type": "chart", "chartId": "delay_comparison", "layout": "full"},
        {"id": "loso_block", "type": "chart", "chartId": "loso_stability", "layout": "full"},
        {"id": "delay_table_block", "type": "table", "tableId": "delay_table", "layout": "full"},
        {"id": "holdout_intro", "type": "markdown", "body":
         "## 3. Does the relation survive future data?\n\nThe unseen test is dispersion rather than raw correlation. Broad quasar trends already make correlation high at zero lag; dispersion asks whether the detailed bends actually meet. Seven branches improve. RXJ1131 A−B does not, while its long D−B branch improves by 70.2%, demonstrating that the same system contains both a resolvable and an unresolved timing scale."},
        {"id": "improvement_block", "type": "chart", "chartId": "holdout_improvement", "layout": "full"},
    ])
    for system in systems:
        slug = slugs[system]
        blocks.append({"id": f"aligned_{slug}_block", "type": "chart", "chartId": f"aligned_{slug}", "layout": "full"})
    blocks.extend([
        {"id": "system_table_block", "type": "table", "tableId": "system_table", "layout": "full"},
        {"id": "geometry_intro", "type": "markdown", "body":
         "## 4. The child plane: how the two coordinates are made\n\n`C_L = 1 + mean rolling cross-image correlation`. A value near 2 means the aligned Light children fluctuate together; near 1 means little linear agreement. `Γ_C = 2 × rolling residual RMS / development 95th percentile`, clipped only for the 0–2 display. A larger value means the children disagree more after timing alignment. These coordinates are independent: no equation forces `C_L + Γ_C = 2`.\n\nEach line below follows one real season in time from its first local window to its last. No line crosses a seasonal gap."},
    ])
    for system in systems:
        slug = slugs[system]
        blocks.append({"id": f"plane_{slug}_block", "type": "chart", "chartId": f"plane_{slug}", "layout": "full"})
        blocks.append({"id": f"phase_{slug}_block", "type": "chart", "chartId": f"phase_{slug}", "layout": "full"})
    blocks.extend([
        {"id": "shape_controls_intro", "type": "markdown", "body":
         "## 5. Bend is not the same claim as reclosure\n\nA path can curve strongly without coming back. T459 therefore measures them separately. **Normalised area** asks whether chronological order traces a coherent bend/loop compared with shuffled order. **Return ratio** asks how close the endpoint comes back to the start relative to its maximum excursion. **Turn consistency** asks whether successive turns keep one orientation. Time reversal must preserve the path's unsigned shape and flip signed turn; that control is shown explicitly."},
        {"id": "loop_block", "type": "chart", "chartId": "loop_area_control", "layout": "full"},
        {"id": "return_block", "type": "chart", "chartId": "return_control", "layout": "full"},
        {"id": "orientation_block", "type": "chart", "chartId": "orientation_reverse", "layout": "full"},
        {"id": "path_table_block", "type": "table", "tableId": "path_control_table", "layout": "full"},
        {"id": "shape_result", "type": "markdown", "sourceId": "t459_analysis", "body":
         "## Shape interpretation\n\nThe repeated result is **opening/bending rather than completed circular return**. Five holdout paths show more enclosed/bending area than 95% of their shuffled controls: HE0435 season 11; RXJ1131 SMARTS seasons 7 and 8; and both WFI2033 holdout paths. Only HE0435 season 12 returns unusually close to its start. WFI2033 season 14 also has unusually consistent turning direction. This is promising evidence for an ordered excursion, but the proposed larger wave has not yet been observed completing a population-wide cycle."},
        {"id": "bridge_intro", "type": "markdown", "body":
         "## 6. Separating Time from distance: what this test can and cannot do\n\nStandard lensing writes `Δt = (DΔt/c) Δφ`. The observed delay combines a distance scale and a path/potential difference. With published `DΔt`, we can calculate an implied `Δφ`; however, that is not independent because the published distance inference already uses the observed delays and a lens model. The graphs below are therefore a **bridge to established science**, not a second observation of Time."},
        {"id": "distance_delay_block", "type": "chart", "chartId": "static_distance_delay", "layout": "full"},
        {"id": "distance_phi_block", "type": "chart", "chartId": "static_distance_phi", "layout": "full"},
        {"id": "limits", "type": "markdown", "body":
         "## Limitations\n\nThe estimator is intentionally simpler than COSMOGRAIL's publication methods and does not model microlensing with a free-knot spline. Short sub-cadence delays are poorly resolvable; RXJ1131 A−B demonstrates that limit. Instrument-separated interpolation avoids false camera bridges but reduces usable overlap. The 0–2 coordinates are local display maps, not universal constants. Bend metrics use ten local phase bins per season and only ten eligible holdout paths. Cross-lens distance ordering is static and cannot demonstrate a temporal crest or return."},
        {"id": "next", "type": "markdown", "body":
         "## Best next test\n\nThe timing parent-imprint no longer needs another broad proof first. The sharper next cut is to expand the chronological geometry sample: add real multi-season lenses with public raw light curves, freeze these exact coordinate definitions, and ask whether the **bending direction and phase location** replicate before asking for full reclosure. In parallel, obtain lens-model Fermat-potential samples produced without using the monitoring flux histories. That would give a more genuinely independent distance/path input and a stricter Information³ lock."},
    ])

    datasets: dict[str, list[dict]] = {
        "headline": records(headline), "inventory": records(inventory), "delays": records(delays),
        "delay_compare": records(delay_compare), "loso": records(loso), "system_summary": records(system_summary),
        "path_controls": records(holdout_path_controls), "orientation": records(orientation),
        "bridge_plot": records(bridge_plot), "crosswalk": records(crosswalk),
        "control_loop": records(control_compare[control_compare.metric.eq("loop_area_norm")]),
        "control_return": records(control_compare[control_compare.metric.eq("return_ratio")]),
    }
    for system in systems:
        slug = slugs[system]
        datasets[f"raw_{slug}"] = records(raw_sample[raw_sample.system.eq(system)])
        datasets[f"lag_{slug}"] = records(scan_sample[scan_sample.system.eq(system)])
        datasets[f"aligned_{slug}"] = records(holdout_aligned[holdout_aligned.system.eq(system)])
        datasets[f"phase_{slug}"] = records(phase_holdout[phase_holdout.system.eq(system)])
        datasets[f"phase_median_{slug}"] = records(phase_median_long[phase_median_long.system.eq(system)])

    for widget in [*cards, *charts, *tables]:
        widget["source"] = source_query(widget.get("sourceId", "t459_analysis"), widget["dataset"], generated)

    manifest = {
        "version": 1, "surface": "report", "title": title,
        "description": "Real multi-lens chronology, parent-Time imprint recovery, future transfer, chronological bend/reclosure controls and distance bridge.",
        "generatedAt": generated, "sources": sources, "cards": cards, "charts": charts, "tables": tables, "blocks": blocks,
    }
    snapshot = {"version": 1, "generatedAt": generated, "status": "ready", "datasets": datasets}
    artifact = {"surface": "report", "manifest": manifest, "snapshot": snapshot, "sources": sources}
    out = RESULTS / "artifact.json"
    out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(out)
    print(f"charts={len(charts)} tables={len(tables)} datasets={len(datasets)} max_rows={max(map(len, datasets.values()))} bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
