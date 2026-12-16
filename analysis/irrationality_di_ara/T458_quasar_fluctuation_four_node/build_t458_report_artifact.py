"""Build the portable, graph-heavy T458 technical report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records", date_format="iso"))


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T458_RESULT.json").read_text(encoding="utf-8"))
    raw = pd.read_csv(RESULTS / "T458_RAW_LIGHT_CURVES_LONG.csv")
    seasons = pd.read_csv(RESULTS / "T458_SEASON_SUMMARY.csv")
    scans = pd.read_csv(RESULTS / "T458_LAG_SCANS.csv")
    loso = pd.read_csv(RESULTS / "T458_LAG_LOSO.csv")
    delays = pd.read_csv(RESULTS / "T458_DELAY_SUMMARY.csv")
    controls = pd.read_csv(RESULTS / "T458_HOLDOUT_CONTROLS.csv")
    grid = pd.read_csv(RESULTS / "T458_ALIGNED_GRID.csv")
    aligned = pd.read_csv(RESULTS / "T458_ALIGNED_LONG.csv")
    geometry = pd.read_csv(RESULTS / "T458_ROLLING_GEOMETRY.csv")
    arrivals = pd.read_csv(RESULTS / "T458_FEATURE_ARRIVALS.csv")
    bridge = pd.read_csv(RESULTS / "T458_PHYSICAL_BRIDGE.csv")
    crosswalk = pd.read_csv(RESULTS / "T458_FOUR_NODE_CROSSWALK.csv")

    # Keep the portable artifact bounded while retaining the complete CSVs beside it.
    raw_sample = raw.sort_values(["image", "MHJD"]).groupby("image", group_keys=False).apply(
        lambda part: part.iloc[::2], include_groups=False
    ).reset_index(drop=True)
    raw_sample["image"] = np.repeat(["A", "B", "C", "D"], [len(raw_sample) // 4] * 4)
    # Rebuild robustly in case a future source has unequal image counts.
    raw_sample_parts = []
    for image in ("A", "B", "C", "D"):
        part = raw[raw.image.eq(image)].sort_values("MHJD").iloc[::2].copy()
        raw_sample_parts.append(part)
    raw_sample = pd.concat(raw_sample_parts, ignore_index=True)

    cadence = raw[raw.image.eq("B")][["year_approx", "season", "split"]].copy()
    cadence["observation_row"] = 1.0
    cadence["split_label"] = cadence.split.map(
        {"development": "Development seasons 1–9", "holdout": "Untouched holdout seasons 10–13"}
    )
    seasons["season_label"] = "Season " + seasons.season.astype(str)
    seasons["split_label"] = seasons.split.str.title()

    feature = result["feature_source_mhjd"]
    zoom = raw[(raw.MHJD >= feature - 80) & (raw.MHJD <= feature + 80)].copy()
    zoom["image_label"] = "Image " + zoom.image

    delay_comparison = delays.melt(
        id_vars=["image"],
        value_vars=["learned_delay_days", "published_delay_days"],
        var_name="estimate",
        value_name="delay_days_relative_B",
    )
    delay_comparison["estimate"] = delay_comparison.estimate.map(
        {"learned_delay_days": "T458 development fit", "published_delay_days": "Bonvin 2017 landmark"}
    )

    holdout_raw = raw[raw.split.eq("holdout")].copy()
    holdout_raw["image_label"] = "Image " + holdout_raw.image
    holdout_aligned = aligned[aligned.split.eq("holdout")].dropna(subset=["centred_brightness_mag"]).copy()
    holdout_aligned["image_label"] = "Image " + holdout_aligned.image

    control_dispersion = controls[["image", "control", "dispersion_mag", "matched"]].copy()
    control_dispersion["branch"] = "Image " + control_dispersion.image + " vs B"
    control_correlation = controls[["image", "control", "correlation"]].copy()
    control_correlation["branch"] = "Image " + control_correlation.image + " vs B"

    branch_improvement = delays[["image", "holdout_dispersion_improvement_pct"]].copy()
    branch_improvement["branch"] = "Image " + branch_improvement.image + " vs B"

    common_residual = grid[["source_mhjd", "split", "common_brightness_mag", "residual_rms_mag"]].melt(
        id_vars=["source_mhjd", "split"],
        value_vars=["common_brightness_mag", "residual_rms_mag"],
        var_name="component",
        value_name="magnitude_departure",
    )
    common_residual["component"] = common_residual.component.map(
        {"common_brightness_mag": "Shared Light fluctuation", "residual_rms_mag": "Connection/extrinsic residual RMS"}
    )

    geometry_long = geometry.melt(
        id_vars=["source_mhjd", "season", "split"],
        value_vars=["light_coherence_ara", "connection_residual_ara"],
        var_name="coordinate",
        value_name="ara_coordinate",
    )
    geometry_long["coordinate"] = geometry_long.coordinate.map(
        {
            "light_coherence_ara": "L_aB shared Light coherence",
            "connection_residual_ara": "Γ_bA residual connection activity",
        }
    )
    geometry["chronology_band"] = geometry.split.str.title() + " season " + geometry.season.astype(str)
    geometry_sample = geometry.iloc[::2].copy()

    arrivals["branch_order"] = arrivals.image.map({"A": 4, "C": 3, "B": 2, "D": 1})
    arrivals["arrival_label"] = arrivals.apply(
        lambda row: f"{row['image']}: {row['arrival_mhjd']:.1f} ({row['delay_days']:+.1f} d)", axis=1
    )

    time_child = delays[["image", "time_child_ara", "learned_delay_days"]].copy()
    time_child["branch"] = "Image " + time_child.image + " vs B"
    time_child["delay_label"] = time_child.learned_delay_days.map(lambda value: f"{value:+.1f} d")

    bridge_delay = bridge[["image_pair", "learned_delay_days", "published_delay_days"]].melt(
        id_vars=["image_pair"],
        value_vars=["learned_delay_days", "published_delay_days"],
        var_name="estimate",
        value_name="delay_days",
    )
    bridge_delay["estimate"] = bridge_delay.estimate.map(
        {"learned_delay_days": "T458 observed timing", "published_delay_days": "Published timing"}
    )

    source_audit = pd.DataFrame(
        [
            {"item": "Source rows", "value": result["source_epochs"], "unit": "epochs", "status": "real public observations"},
            {"item": "Image measurements", "value": result["source_image_measurements"], "unit": "magnitudes", "status": "A–D retained"},
            {"item": "Development", "value": result["development_epochs"], "unit": "epochs", "status": "seasons 1–9"},
            {"item": "Holdout", "value": result["holdout_epochs"], "unit": "epochs", "status": "seasons 10–13 untouched during fit"},
            {"item": "Source hash", "value": result["source_sha256"], "unit": "SHA-256", "status": "verbatim VizieR file"},
        ]
    )

    headline = pd.DataFrame(
        [
            {
                "epochs": result["source_epochs"],
                "measurements": result["source_image_measurements"],
                "span_years": (result["mhjd_end"] - result["mhjd_start"]) / 365.25,
                "holdout_epochs": result["holdout_epochs"],
                "median_delay_error_days": result["median_absolute_delay_error_days"],
                "branches_beating_zero": result["branches_beating_zero_lag_dispersion"],
                "median_improvement_pct": result["median_holdout_dispersion_improvement_pct"],
                "external_Ddt_Mpc": result["external_Ddt_Mpc"],
            }
        ]
    )

    source_data = {
        "id": "cosmograil_vizier",
        "label": "COSMOGRAIL/VizieR HE 0435−1223 R-band light curves",
        "url": "https://cdsarc.cds.unistra.fr/viz-bin/cat/J/MNRAS/465/4914",
        "query": {
            "language": "tsv",
            "description": "Verbatim VizieR table J/MNRAS/465/4914/fig2: 884 real epochs and four lensed-image magnitudes.",
            "executed_at": generated,
            "tables_used": ["J/MNRAS/465/4914/fig2"],
            "metric_definitions": [
                "MHJD is modified heliocentric Julian date in days.",
                "Astronomical magnitude decreases when light is brighter.",
                "The four image columns record the same quasar through four lensed paths.",
            ],
        },
    }
    source_paper = {
        "id": "bonvin_2017",
        "label": "Bonvin et al. 2017 H0LiCOW V",
        "url": "https://arxiv.org/abs/1607.01790",
        "query": {
            "language": "paper",
            "description": "Primary time-delay analysis and physical delay-distance bridge.",
            "executed_at": generated,
            "tables_used": ["Figure 3 time-delay landmarks", "Equation 1", "published D_delta_t context"],
            "metric_definitions": [
                "A-anchored values: dt_AB=-8.8 d, dt_AC=-1.1 d, dt_AD=-13.8 d.",
                "B-relative translation used in T458: A=-8.8 d, C=-7.7 d, D=+5.0 d.",
                "Delta t = (D_delta_t/c) Delta phi.",
            ],
        },
    }
    source_protocol = {
        "id": "t458_protocol",
        "label": "Frozen T458 protocol and chart contract",
        "query": {
            "language": "markdown",
            "description": "Pre-execution identity, split, lag estimator, controls, ARA mappings and claim boundary.",
            "executed_at": generated,
            "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md"],
        },
    }
    source_analysis = {
        "id": "t458_analysis",
        "label": "T458 reproducible chronology and geometry analysis",
        "query": {
            "language": "python",
            "description": "Frozen delay scan, leave-one-season-out robustness, untouched holdout transfer, controls and independent Light–Connection histories.",
            "executed_at": generated,
            "tables_used": [
                "T458_LAG_SCANS.csv",
                "T458_DELAY_SUMMARY.csv",
                "T458_HOLDOUT_CONTROLS.csv",
                "T458_ROLLING_GEOMETRY.csv",
            ],
        },
    }
    sources = [source_data, source_paper, source_protocol, source_analysis]

    charts = [
        {
            "id": "raw_light_curves", "title": "Thirteen years of the same quasar seen through four light branches", "type": "line", "intent": "trend",
            "subtitle": "Every point is a real R-band magnitude measurement. Lower magnitude means brighter light; vertical offsets between branches are mostly lens magnification and display scale.",
            "dataset": "raw_sample", "sourceId": "cosmograil_vizier",
            "encodings": {
                "x": {"field": "year_approx", "type": "quantitative", "label": "Approximate calendar year"},
                "y": {"field": "magnitude", "type": "quantitative", "label": "Relative R-band magnitude"},
                "color": {"field": "image", "type": "nominal", "label": "Lensed image"},
            }, "layout": "full",
        },
        {
            "id": "sampling_cadence", "title": "The monitoring clock: dense seasons separated by yearly gaps", "type": "scatter", "intent": "distribution",
            "subtitle": "Seasons 1–9 train the timing relation; seasons 10–13 are withheld chronologically.",
            "dataset": "cadence", "sourceId": "cosmograil_vizier",
            "encodings": {
                "x": {"field": "year_approx", "type": "quantitative", "label": "Approximate calendar year"},
                "y": {"field": "season", "type": "quantitative", "label": "Detected observing season"},
                "color": {"field": "split_label", "type": "nominal", "label": "Chronology split"},
            }, "layout": "full",
        },
        {
            "id": "season_counts", "title": "Evidence is unevenly distributed across the thirteen seasons", "type": "bar", "intent": "comparison",
            "subtitle": "The later holdout is smaller and therefore a harder, lower-resolution timing test.",
            "dataset": "seasons", "sourceId": "cosmograil_vizier",
            "encodings": {
                "x": {"field": "season_label", "type": "nominal", "label": "Observing season"},
                "y": {"field": "epochs", "type": "quantitative", "label": "Recorded epochs"},
                "color": {"field": "split_label", "type": "nominal", "label": "Split"},
            }, "layout": "full",
        },
        {
            "id": "raw_zoom", "title": "A high-variation holdout window before any timing alignment", "type": "line", "intent": "trend",
            "subtitle": "Brightness proxy reverses the magnitude sign and subtracts only each season's median; the branches visibly echo related bends at shifted dates.",
            "dataset": "zoom", "sourceId": "cosmograil_vizier",
            "encodings": {
                "x": {"field": "MHJD", "type": "quantitative", "label": "Observed MHJD (days)"},
                "y": {"field": "brightness_proxy", "type": "quantitative", "label": "Centred brightness proxy (magnitude sign reversed)"},
                "color": {"field": "image_label", "type": "nominal", "label": "Lensed image"},
            }, "layout": "full",
        },
    ]

    for image in ("A", "C", "D"):
        best = float(delays.loc[delays.image.eq(image), "learned_delay_days"].iloc[0])
        charts.append(
            {
                "id": f"lag_scan_{image}", "title": f"Development lag valley: image {image} relative to B", "type": "line", "intent": "relationship",
                "subtitle": f"The frozen cross-image dispersion reaches its minimum at {best:+.1f} days; the full valley shows resolution and nearby aliases.",
                "dataset": f"scan_{image}", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "delay_days", "type": "quantitative", "label": "Trial arrival delay relative to B (days)"},
                    "y": {"field": "dispersion_mag", "type": "quantitative", "label": "Weighted cross-image dispersion (magnitude)"},
                }, "layout": "full",
            }
        )

    charts.extend(
        [
            {
                "id": "lag_robustness", "title": "Leave-one-season-out timing reveals stable and weaker branches", "type": "scatter", "intent": "distribution",
                "subtitle": "A is almost fixed; C occupies two close valleys; D is broader. These are robustness landmarks, not formal confidence intervals.",
                "dataset": "loso", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "omitted_season", "type": "quantitative", "label": "Development season omitted"},
                    "y": {"field": "delay_days", "type": "quantitative", "label": "Recovered delay relative to B (days)"},
                    "color": {"field": "image", "type": "nominal", "label": "Branch"},
                }, "layout": "full",
            },
            {
                "id": "delay_comparison", "title": "Blind child timing lands on the established branch geometry", "type": "bar", "intent": "comparison",
                "subtitle": "Published A-anchored pair values are translated into the same B-relative coordinate before comparison.",
                "dataset": "delay_comparison", "sourceId": "bonvin_2017",
                "encodings": {
                    "x": {"field": "image", "type": "nominal", "label": "Image branch relative to B"},
                    "y": {"field": "delay_days_relative_B", "type": "quantitative", "label": "Arrival delay relative to B (days)"},
                    "color": {"field": "estimate", "type": "nominal", "label": "Estimate"},
                }, "layout": "full",
            },
            {
                "id": "holdout_unaligned", "title": "Untouched holdout before timing correction", "type": "line", "intent": "trend",
                "subtitle": "Only each season's vertical median is removed; the four branches still use their detector dates.",
                "dataset": "holdout_raw", "sourceId": "cosmograil_vizier",
                "encodings": {
                    "x": {"field": "MHJD", "type": "quantitative", "label": "Observed MHJD (days)"},
                    "y": {"field": "brightness_proxy", "type": "quantitative", "label": "Centred brightness proxy (magnitude sign reversed)"},
                    "color": {"field": "image_label", "type": "nominal", "label": "Lensed image"},
                }, "layout": "full",
            },
            {
                "id": "holdout_aligned", "title": "The same holdout after applying only the earlier learned delays", "type": "line", "intent": "trend",
                "subtitle": "Shared-source time moves each branch horizontally; no holdout point was allowed to adjust the delay.",
                "dataset": "holdout_aligned", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "source_mhjd", "type": "quantitative", "label": "Reconstructed shared-source MHJD (days)"},
                    "y": {"field": "centred_brightness_mag", "type": "quantitative", "label": "Centred brightness departure (magnitude)"},
                    "color": {"field": "image_label", "type": "nominal", "label": "Lensed image"},
                }, "layout": "full",
            },
            {
                "id": "branch_improvement", "title": "Every retained child improves over zero lag on unseen seasons", "type": "bar", "intent": "comparison",
                "subtitle": "Improvement is the percentage reduction in weighted point-to-point dispersion; it is not a probability of truth.",
                "dataset": "branch_improvement", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "branch", "type": "nominal", "label": "Branch relation"},
                    "y": {"field": "holdout_dispersion_improvement_pct", "type": "quantitative", "label": "Dispersion reduction vs zero lag (%)"},
                    "color": {"field": "branch", "type": "nominal", "label": "Branch"},
                }, "layout": "full",
            },
            {
                "id": "control_dispersion", "title": "Timing, orientation and chronology all affect holdout dispersion", "type": "bar", "intent": "comparison",
                "subtitle": "Lower is better. Shuffling chronology destroys the shared fluctuation; wrong sign moves the correct relation in the opposite direction.",
                "dataset": "control_dispersion", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "control", "type": "nominal", "label": "Frozen holdout control"},
                    "y": {"field": "dispersion_mag", "type": "quantitative", "label": "Weighted dispersion (magnitude)"},
                    "color": {"field": "branch", "type": "nominal", "label": "Branch"},
                }, "layout": "full",
            },
            {
                "id": "control_correlation", "title": "Correlation is already near its ceiling before alignment", "type": "bar", "intent": "comparison",
                "subtitle": "Slow common trends make every live branch highly correlated; the small extra gain is why dispersion is the more sensitive timing diagnostic here.",
                "dataset": "control_correlation", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "control", "type": "nominal", "label": "Frozen holdout control"},
                    "y": {"field": "correlation", "type": "quantitative", "label": "Holdout correlation"},
                    "color": {"field": "branch", "type": "nominal", "label": "Branch"},
                }, "layout": "full",
            },
            {
                "id": "common_and_residual", "title": "Shared Light and leftover connection activity remain separate histories", "type": "line", "intent": "trend",
                "subtitle": "The common curve is the aligned four-image median. Residual RMS retains microlensing, imperfect alignment and measurement noise rather than hiding them.",
                "dataset": "common_residual", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "source_mhjd", "type": "quantitative", "label": "Shared-source MHJD (days)"},
                    "y": {"field": "magnitude_departure", "type": "quantitative", "label": "Magnitude departure / RMS"},
                    "color": {"field": "component", "type": "nominal", "label": "Retained history"},
                }, "layout": "full",
            },
            {
                "id": "coherence_history", "title": "Independent lower Light and Connection coordinates through time", "type": "line", "intent": "trend",
                "subtitle": "Light uses 1 + rolling cross-image correlation. Connection residual uses a development-fixed RMS scale. Neither is defined as two minus the other.",
                "dataset": "geometry_long", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "source_mhjd", "type": "quantitative", "label": "Shared-source MHJD (days)"},
                    "y": {"field": "ara_coordinate", "type": "quantitative", "label": "Independent ARA display coordinate (0–2)"},
                    "color": {"field": "coordinate", "type": "nominal", "label": "Candidate child coordinate"},
                }, "layout": "full",
            },
            {
                "id": "candidate_di_ara", "title": "Candidate lower Light–Connection Di-ARA trajectory", "type": "scatter", "intent": "relationship",
                "subtitle": "The path occupies a real band rather than a forced diagonal. Chronology is retained by season and split; the axes are independently normalised.",
                "dataset": "geometry_sample", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "light_coherence_ara", "type": "quantitative", "label": "L_aB shared Light coherence (0–2)"},
                    "y": {"field": "connection_residual_ara", "type": "quantitative", "label": "Γ_bA residual connection activity (0–2)"},
                    "color": {"field": "chronology_band", "type": "nominal", "label": "Chronology band"},
                    "tooltip": [
                        {"field": "source_mhjd", "type": "quantitative", "label": "Shared-source MHJD"},
                        {"field": "shared_correlation", "type": "quantitative", "label": "Raw shared correlation"},
                        {"field": "residual_rms_mag", "type": "quantitative", "label": "Raw residual RMS (mag)"},
                    ],
                }, "layout": "full",
            },
            {
                "id": "branch_arrivals", "title": "One shared holdout feature arrives on four child dates", "type": "scatter", "intent": "relationship",
                "subtitle": "This is the clearest event-lineage view: one reconstructed source landmark, four observed arrival coordinates.",
                "dataset": "arrivals", "sourceId": "t458_analysis",
                "encodings": {
                    "x": {"field": "arrival_mhjd", "type": "quantitative", "label": "Expected observed arrival MHJD (days)"},
                    "y": {"field": "branch_order", "type": "quantitative", "label": "Branch order (D=1, B=2, C=3, A=4)"},
                    "color": {"field": "image", "type": "nominal", "label": "Image"},
                    "tooltip": [{"field": "arrival_label", "type": "nominal", "label": "Arrival"}],
                }, "layout": "full",
            },
            {
                "id": "time_child_ara", "title": "The within-lens Time child on a relative 0–2 diameter", "type": "bar", "intent": "comparison",
                "subtitle": "The longest learned |delay| is 2 and B is the unplotted zero. This is a local child scale, not a universal Time ruler.",
                "dataset": "time_child", "sourceId": "t458_protocol",
                "encodings": {
                    "x": {"field": "branch", "type": "nominal", "label": "Image branch relative to B"},
                    "y": {"field": "time_child_ara", "type": "quantitative", "label": "Relative Time-child ARA coordinate (0–2)"},
                    "color": {"field": "delay_label", "type": "nominal", "label": "Signed raw delay"},
                }, "layout": "full",
            },
            {
                "id": "bridge_delays", "title": "Raw timing input to the physical lens-distance bridge", "type": "bar", "intent": "comparison",
                "subtitle": "The measured delays are the Time/Light side. Lens modelling and an expansion-dependent distance are still required to infer the Fermat relation.",
                "dataset": "bridge_delay", "sourceId": "bonvin_2017",
                "encodings": {
                    "x": {"field": "image_pair", "type": "nominal", "label": "Image pair"},
                    "y": {"field": "delay_days", "type": "quantitative", "label": "Delay (days)"},
                    "color": {"field": "estimate", "type": "nominal", "label": "Timing source"},
                }, "layout": "full",
            },
            {
                "id": "fermat_bridge", "title": "Post-hoc Fermat-difference coordinate using external DΔt", "type": "bar", "intent": "comparison",
                "subtitle": "Delta phi = c Delta t / D_delta_t. Because D_delta_t is imported from the lens model, this is a crosswalk—not an independent four-node recovery.",
                "dataset": "bridge", "sourceId": "bonvin_2017",
                "encodings": {
                    "x": {"field": "image_pair", "type": "nominal", "label": "Image pair"},
                    "y": {"field": "derived_delta_phi_1e12", "type": "quantitative", "label": "Derived Fermat-potential difference (×10⁻¹²)"},
                    "color": {"field": "image_pair", "type": "nominal", "label": "Pair"},
                }, "layout": "full",
            },
        ]
    )

    tables = [
        {
            "id": "delay_table", "title": "Branch timing, robustness and holdout transfer", "dataset": "delays", "sourceId": "t458_analysis",
            "subtitle": "All delays use B=0. Published uncertainties for C and D are display-only quadrature combinations because pairwise covariance is not carried here.",
            "defaultSort": {"field": "image", "direction": "asc"},
            "columns": [
                {"field": "image", "label": "Image"},
                {"field": "learned_delay_days", "label": "Learned delay (d)", "format": "number"},
                {"field": "published_delay_days", "label": "Published landmark (d)", "format": "number"},
                {"field": "absolute_error_days", "label": "Absolute difference (d)", "format": "number"},
                {"field": "loso_q25_days", "label": "LOSO Q25 (d)", "format": "number"},
                {"field": "loso_q75_days", "label": "LOSO Q75 (d)", "format": "number"},
                {"field": "holdout_dispersion_improvement_pct", "label": "Holdout improvement (%)", "format": "number"},
            ], "layout": "full",
        },
        {
            "id": "node_table", "title": "Four-node identity and evidence audit", "dataset": "crosswalk", "sourceId": "t458_protocol",
            "subtitle": "This prevents a child timing success from being silently promoted into a parent Space–Time claim.",
            "defaultSort": {"field": "ara_node", "direction": "asc"},
            "columns": [
                {"field": "ara_node", "label": "Proposed ARA node"},
                {"field": "measurement", "label": "What this test measures"},
                {"field": "unit", "label": "Native unit"},
                {"field": "evidence_level", "label": "Evidence level"},
                {"field": "temporal_degrees", "label": "Temporal content"},
            ], "layout": "full",
        },
        {
            "id": "control_table", "title": "All frozen holdout control scores", "dataset": "controls", "sourceId": "t458_analysis",
            "subtitle": "The table preserves shape-relevant effect sizes even when a binary gate would compress them.",
            "defaultSort": {"field": "image", "direction": "asc"},
            "columns": [
                {"field": "image", "label": "Branch"}, {"field": "control", "label": "Control"},
                {"field": "delay_days", "label": "Applied delay (d)", "format": "number"},
                {"field": "dispersion_mag", "label": "Dispersion (mag)", "format": "number"},
                {"field": "correlation", "label": "Correlation", "format": "number"},
                {"field": "matched", "label": "Matched epochs", "format": "number"},
            ], "layout": "full",
        },
        {
            "id": "source_table", "title": "Data and split audit", "dataset": "source_audit", "sourceId": "cosmograil_vizier",
            "subtitle": "The source file is preserved verbatim and all four children remain present.",
            "defaultSort": {"field": "item", "direction": "asc"},
            "columns": [
                {"field": "item", "label": "Audit item"}, {"field": "value", "label": "Value"},
                {"field": "unit", "label": "Unit"}, {"field": "status", "label": "Status"},
            ], "layout": "full",
        },
    ]

    cards = [
        {"id": "epochs", "description": "Real COSMOGRAIL observing dates retained.", "dataset": "headline", "sourceId": "cosmograil_vizier", "metrics": [{"label": "Real epochs", "field": "epochs", "format": "number"}]},
        {"id": "measurements", "description": "Four image children at every epoch.", "dataset": "headline", "sourceId": "cosmograil_vizier", "metrics": [{"label": "Image measurements", "field": "measurements", "format": "number"}]},
        {"id": "span", "description": "Chronological monitoring span.", "dataset": "headline", "sourceId": "cosmograil_vizier", "metrics": [{"label": "Observed span", "field": "span_years", "format": "number", "suffix": " years"}]},
        {"id": "delay_error", "description": "Blind development fit versus B-relative published landmarks.", "dataset": "headline", "sourceId": "t458_analysis", "metrics": [{"label": "Median |delay difference|", "field": "median_delay_error_days", "format": "number", "suffix": " d"}]},
        {"id": "branches", "description": "Retained branches whose unseen dispersion beats zero lag.", "dataset": "headline", "sourceId": "t458_analysis", "metrics": [{"label": "Branches improving", "field": "branches_beating_zero", "format": "number", "suffix": "/3"}]},
        {"id": "improvement", "description": "Median unseen point-to-point dispersion reduction.", "dataset": "headline", "sourceId": "t458_analysis", "metrics": [{"label": "Median holdout improvement", "field": "median_improvement_pct", "format": "number", "suffix": "%"}]},
        {"id": "distance", "description": "External model context, not fitted from these flux histories.", "dataset": "headline", "sourceId": "bonvin_2017", "metrics": [{"label": "Published DΔt", "field": "external_Ddt_Mpc", "format": "number", "suffix": " Mpc"}]},
    ]

    title = "T458 — Real Quasar Fluctuations: Light, Relative Time and the Missing Parent Wave"
    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t458_analysis", "body": "## Result first\n\n**The child-scale timing relation is real and transfers.** Using only seasons 1–9, the simple frozen estimator learned B-relative delays of **A −10.3 d, C −6.3 d and D +5.6 d**. The established B-relative landmarks are **−8.8, −7.7 and +5.0 d**, giving a median absolute difference of **1.4 days** despite the deliberately modest method. Applied unchanged to seasons 10–13, the delays reduce point-to-point dispersion versus zero lag by **37.5%, 27.7% and 12.7%** respectively. This supports separable real Light and relative-Time children. It does **not** expose a fluctuating Space-expansion parent: that node enters only through an external lens-distance model."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["epochs", "measurements", "span", "delay_error", "branches", "improvement", "distance"]},
        {"id": "identity", "type": "markdown", "body": "## What is being measured—without collapsing the identities\n\n**Who:** one variable quasar and four images made by one foreground lens. **What:** the same brightness information arriving through four paths. **When:** 13 real observing seasons; the last four are unseen timing holdout. **Where in ARA:** the fluctuation is the shared event; A–D are retained light branches; the branch offsets are the time-facing child relation; lensing supplies connection; cosmic expansion is represented only by an external time-delay distance. **Why:** replace the synthetic T457 clock with real multi-path information. **How:** fit delays on early chronology, freeze them, transfer to later chronology, then inspect what remains."},
        {"id": "boundary", "type": "markdown", "body": "## The evidential boundary\n\nThis is a **child proxy of the proposed larger Space–Time branch**, not the cosmic parent itself. The light curves directly observe `L_aB`; their relative arrivals estimate `T_Ab`. The residual contains part of `Γ_bA` but mixes microlensing, imperfect alignment and photometric noise. `Sexp_Ba` is constant within one lens and is imported as the published effective time-delay distance. The four-node crosswalk is therefore partly measured, partly derived and partly external."},
        {"id": "raw_intro", "type": "markdown", "body": "## 1. What the telescope recorded\n\nAstronomers measured relative R-band magnitude. A smaller magnitude means a brighter source, so the raw plot looks visually inverted compared with an ordinary brightness graph. The broad similarities are the quasar's shared variability. Long-lived differences between images include macro-magnification and microlensing by stars in the lens galaxy."},
        {"id": "raw_chart", "type": "chart", "chartId": "raw_light_curves", "layout": "full"},
        {"id": "cadence_chart", "type": "chart", "chartId": "sampling_cadence", "layout": "full"},
        {"id": "count_chart", "type": "chart", "chartId": "season_counts", "layout": "full"},
        {"id": "zoom_text", "type": "markdown", "body": "## 2. One holdout feature before alignment\n\nThe zoom reverses the magnitude sign and removes only each season's median, so upward means brighter. Similar bends occur on neighbouring—but not identical—dates. That horizontal displacement is the time-facing relation the fit attempts to recover. Vertical differences are not allowed to move points through time."},
        {"id": "zoom_chart", "type": "chart", "chartId": "raw_zoom", "layout": "full"},
        {"id": "fit_intro", "type": "markdown", "body": "## 3. Blind timing from development seasons\n\nFor every trial delay from −25 to +25 days, T458 shifts one candidate branch onto B's source-time coordinate, compares only observations bracketed within seven days, removes a vertical nuisance offset per season and scores the remaining dispersion. The complete valleys matter: a sharp minimum means timing is well localised; multiple shallow minima expose aliases or insufficient temporal detail."},
        {"id": "scan_a", "type": "chart", "chartId": "lag_scan_A", "layout": "full"},
        {"id": "scan_c", "type": "chart", "chartId": "lag_scan_C", "layout": "full"},
        {"id": "scan_d", "type": "chart", "chartId": "lag_scan_D", "layout": "full"},
        {"id": "robust_chart", "type": "chart", "chartId": "lag_robustness", "layout": "full"},
        {"id": "coordinate_note", "type": "markdown", "body": "## Coordinate correction recorded explicitly\n\nThe paper quotes A-anchored pair differences `AB`, `AC` and `AD`; T458 uses B as zero. The correct comparison is therefore A −8.8 d, C −7.7 d and D +5.0 d. The initial post-fit lookup incorrectly copied the A-anchored AC and AD numbers directly into the B-relative slots. No source row, fitted delay or test rule changed—the comparison coordinate was corrected before interpretation and the amendment is recorded in the frozen protocol."},
        {"id": "delay_chart", "type": "chart", "chartId": "delay_comparison", "layout": "full"},
        {"id": "delay_table_block", "type": "table", "tableId": "delay_table", "layout": "full"},
        {"id": "holdout_intro", "type": "markdown", "body": "## 4. Population-to-future transfer\n\nThe final four seasons never choose a delay. The unaligned graph keeps detector dates; the aligned graph uses the three earlier learned shifts and re-estimates only a vertical seasonal offset. All three children reduce unseen dispersion. Image A gives the strongest timing lock; C is close but has two development valleys; D is correctly on the positive side of B but remains the weakest transfer."},
        {"id": "unaligned_chart", "type": "chart", "chartId": "holdout_unaligned", "layout": "full"},
        {"id": "aligned_chart", "type": "chart", "chartId": "holdout_aligned", "layout": "full"},
        {"id": "improvement_chart", "type": "chart", "chartId": "branch_improvement", "layout": "full"},
        {"id": "control_text", "type": "markdown", "body": "## 5. What information performs the recovery\n\nShuffled chronology is dramatically worse, confirming that the time ordering carries the shared fluctuation. Wrong sign is also worse for all branches. Correlation changes only slightly because the 13-year curves already share slow broad structure at zero lag; its ceiling hides the local improvement. Dispersion is sensitive to whether bends and inflection points actually meet."},
        {"id": "control_disp_chart", "type": "chart", "chartId": "control_dispersion", "layout": "full"},
        {"id": "control_corr_chart", "type": "chart", "chartId": "control_correlation", "layout": "full"},
        {"id": "control_table_block", "type": "table", "tableId": "control_table", "layout": "full"},
        {"id": "residual_intro", "type": "markdown", "body": "## 6. The shared Light child and the leftover connection-facing history\n\nAfter timing alignment, the four-image median estimates the shared quasar fluctuation. Distance from that median remains as a second history rather than being discarded. It includes genuine extrinsic microlensing plus method error and detector noise, so T458 names it a **connection/extrinsic proxy**, not pure gravity."},
        {"id": "common_chart", "type": "chart", "chartId": "common_and_residual", "layout": "full"},
        {"id": "geometry_text", "type": "markdown", "body": "## 7. Candidate lower Light–Connection Di-ARA\n\n`L_aB` is mapped independently as `1 + rolling cross-image correlation`. `Γ_bA` is mapped independently from rolling residual RMS using one development-fixed scale. They are not defined as complements and are not forced to close at two. The resulting plane occupies a band with changing thickness: high shared coherence can coexist with either quiet or elevated residual activity. That is useful child geometry, but not yet the proposed parent Time–Expansion Di-ARA."},
        {"id": "history_chart", "type": "chart", "chartId": "coherence_history", "layout": "full"},
        {"id": "plane_chart", "type": "chart", "chartId": "candidate_di_ara", "layout": "full"},
        {"id": "arrival_text", "type": "markdown", "body": "## 8. One event lineage across the four children\n\nThe strongest aligned holdout departure is treated as one shared-source landmark. Adding each learned delay returns its expected detector date. This does not make four events; it displays one event through four path relations."},
        {"id": "arrival_chart", "type": "chart", "chartId": "branch_arrivals", "layout": "full"},
        {"id": "time_ara_chart", "type": "chart", "chartId": "time_child_ara", "layout": "full"},
        {"id": "node_text", "type": "markdown", "body": "## 9. Where the proposed four nodes stand\n\nTwo nodes are directly present: Light fluctuations and relative arrival Time. The lens/connection node is physically required and partly visible through extrinsic residuals, but this cut does not uniquely decompose its macro-potential, stellar microlensing and noise. The Space-expansion node has no within-system waveform; it enters through an external model quantity. This is exactly where the current child proxy stops."},
        {"id": "node_table_block", "type": "table", "tableId": "node_table", "layout": "full"},
        {"id": "bridge_text", "type": "markdown", "body": "## 10. Bridge to established gravitational-lens science\n\nThe standard relation is `Delta t = (D_delta_t/c) Delta phi`. The measured delay is one factor. `Delta phi` combines geometric path and gravitational potential differences from the lens model. `D_delta_t` combines observer–lens–source distances and is sensitive to cosmic expansion. Using the published 2612 Mpc value lets us translate the T458 delays into a Fermat-difference coordinate, but that translation is post-hoc because the distance is external."},
        {"id": "bridge_delay_chart", "type": "chart", "chartId": "bridge_delays", "layout": "full"},
        {"id": "fermat_chart", "type": "chart", "chartId": "fermat_bridge", "layout": "full"},
        {"id": "source_table_block", "type": "table", "tableId": "source_table", "layout": "full"},
        {"id": "limits", "type": "markdown", "body": "## Limitations\n\nThe frozen estimator is intentionally simpler than the publication's free-knot spline and regression-difference methods. It uses seasonal offsets but no explicit multi-year microlensing spline, so a 1.4-day median landmark discrepancy is encouraging rather than publication precision. Interpolation resolution is limited by 4–16-day observing cadence and seasonal gaps. The high-variation zoom is selected for explanation after the fit, not used to tune it. The 0–2 displays are local measurement maps whose definitions are printed above; no ridge is promoted into a universal constant. One lens cannot supply temporal variation in cosmic expansion."},
        {"id": "next", "type": "markdown", "body": "## What the result suggests next\n\nThe real-data ladder now has a clean next rung: repeat this frozen chronology test across several lensed quasars whose lens redshifts, source redshifts and independent lens-model posteriors differ. Hold the timing estimator fixed, recover each child delay from early monitoring, transfer to later monitoring, and only then test whether the independently modelled `Delta phi` and `D_delta_t` axes form a stable higher-scale relation. That population supplies variation in the Space-expansion node that HE 0435−1223 alone cannot."},
    ]

    for widget in [*cards, *charts, *tables]:
        dataset = widget["dataset"]
        widget["source"] = {
            "id": widget.get("sourceId", "t458_analysis"),
            "label": "T458 bounded analytical snapshot",
            "query": {
                "language": "sql",
                "sql": f"SELECT * FROM {dataset};",
                "description": f"Return the complete bounded {dataset} dataset used by this widget.",
                "executed_at": generated,
                "tables_used": [dataset],
            },
        }

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Real 13-year lensed-quasar chronology, blind child-delay recovery, untouched holdout transfer and ARA four-node evidence audit.",
        "generatedAt": generated,
        "sources": sources,
        "cards": cards,
        "charts": charts,
        "tables": tables,
        "blocks": blocks,
    }
    snapshot = {
        "version": 1,
        "generatedAt": generated,
        "status": "ready",
        "datasets": {
            "headline": records(headline),
            "raw_sample": records(raw_sample),
            "cadence": records(cadence),
            "seasons": records(seasons),
            "zoom": records(zoom),
            "scan_A": records(scans[scans.image.eq("A")]),
            "scan_C": records(scans[scans.image.eq("C")]),
            "scan_D": records(scans[scans.image.eq("D")]),
            "loso": records(loso),
            "delay_comparison": records(delay_comparison),
            "delays": records(delays),
            "holdout_raw": records(holdout_raw),
            "holdout_aligned": records(holdout_aligned),
            "branch_improvement": records(branch_improvement),
            "control_dispersion": records(control_dispersion),
            "control_correlation": records(control_correlation),
            "controls": records(controls),
            "common_residual": records(common_residual),
            "geometry_long": records(geometry_long),
            "geometry_sample": records(geometry_sample),
            "arrivals": records(arrivals),
            "time_child": records(time_child),
            "crosswalk": records(crosswalk),
            "bridge_delay": records(bridge_delay),
            "bridge": records(bridge),
            "source_audit": records(source_audit),
        },
    }
    artifact = {"surface": "report", "manifest": manifest, "snapshot": snapshot, "sources": sources}
    path = RESULTS / "artifact.json"
    path.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(path)
    print(
        f"charts={len(charts)}; tables={len(tables)}; datasets={len(snapshot['datasets'])}; "
        f"max_rows={max(len(v) for v in snapshot['datasets'].values())}; bytes={path.stat().st_size}"
    )


if __name__ == "__main__":
    main()

