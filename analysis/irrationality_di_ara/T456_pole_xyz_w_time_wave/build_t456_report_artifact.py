"""Build the bounded geometry-first Data Analytics report artifact for T456."""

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
    result = json.loads((RESULTS / "T456_RESULT.json").read_text(encoding="utf-8"))
    daily = pd.read_csv(RESULTS / "T456_DAILY_XYZW.csv", parse_dates=["date"])
    windows = pd.read_csv(RESULTS / "T456_SCALE_WINDOWS.csv", parse_dates=["start_date", "end_date"])
    energy = pd.read_csv(RESULTS / "T456_COMPONENT_ENERGY.csv")
    metrics = pd.read_csv(RESULTS / "T456_FORECAST_METRICS.csv")
    controls = pd.read_csv(RESULTS / "T456_W_FALSE_TIME_CONTROLS.csv")
    physical = pd.read_csv(RESULTS / "T456_PHYSICAL_ATTRIBUTION.csv")
    eam = pd.read_csv(RESULTS / "T456_EAM_JOINED_DAILY.csv", parse_dates=["date"])
    gates = pd.read_csv(RESULTS / "T456_FROZEN_GATES.csv")

    monthly = daily.set_index("date").resample("MS").mean(numeric_only=True).reset_index()
    monthly["month"] = monthly.date.dt.strftime("%Y-%m")
    monthly["split"] = np.select(
        [monthly.date.le("2008-12-31"), monthly.date.between("2009-01-01", "2016-12-31")],
        ["development", "validation"],
        default="holdout",
    )
    quarterly = daily.set_index("date").resample("QS").mean(numeric_only=True).reset_index()
    quarterly["quarter"] = quarterly.date.dt.strftime("%Y-Q") + (((quarterly.date.dt.month - 1) // 3) + 1).astype(str)

    xy_rows = []
    for field, label in [
        ("pole_x", "Observed X"), ("pole_y", "Observed Y"),
        ("carrier_x", "Frozen carrier X"), ("carrier_y", "Frozen carrier Y"),
    ]:
        part = quarterly[["date", "quarter", field]].rename(columns={field: "arcseconds"})
        part["series"] = label
        xy_rows.append(part)
    xy_carrier = pd.concat(xy_rows, ignore_index=True)

    pole_path = monthly[["date", "month", "pole_x", "pole_y", "split"]].copy()
    pole_path["radius_arcsec"] = np.hypot(pole_path.pole_x, pole_path.pole_y)

    z_long = monthly[["date", "month", "z_deflection_ppt", "split"]].copy()
    w_long = monthly[["date", "month", "w_ara", "w_unwrapped_cycles", "split"]].copy()
    w_long["phase_days_annual_equivalent"] = monthly.w_annual_equiv_days

    energy_plot = energy.copy()
    energy_plot["energy_share_pct"] = 100 * energy_plot.energy_share
    energy_plot["component"] = pd.Categorical(
        energy_plot.component,
        categories=["trend", "annual", "semiannual", "chandler", "residual"],
        ordered=True,
    )
    energy_plot = energy_plot.sort_values(["component", "split"])

    carrier_quality = pd.DataFrame(
        [{"split": key, "joint_xy_r2": value} for key, value in result["carrier_joint_r2"].items()]
    )

    hold_h4 = metrics[(metrics.split.eq("holdout")) & metrics.horizon_windows.eq(4)].copy()
    baseline = hold_h4[hold_h4.model.eq("clock_diara")][["scale_days", "mae"]].rename(columns={"mae": "baseline_mae"})
    forecast = hold_h4[hold_h4.model.isin(["clock_diara_z", "clock_diara_w", "clock_diara_zw"])].merge(baseline, on="scale_days")
    forecast["improvement_pct"] = 100 * (forecast.baseline_mae - forecast.mae) / forecast.baseline_mae
    forecast["grain"] = forecast.scale_days.astype(str) + " days"
    forecast["coordinate"] = forecast.model.map(
        {"clock_diara_z": "+ reconstructed Z", "clock_diara_w": "+ candidate W", "clock_diara_zw": "+ Z and W"}
    )

    control_base = baseline.rename(columns={"baseline_mae": "clock_diara_mae"})
    controls_plot = controls.merge(control_base, on="scale_days")
    controls_plot["improvement_pct"] = 100 * (controls_plot.clock_diara_mae - controls_plot.mae) / controls_plot.clock_diara_mae
    controls_plot["grain"] = controls_plot.scale_days.astype(str) + " days"
    controls_plot["control_label"] = controls_plot.control.map(
        {
            "live_w": "live W",
            "shift_365d": "W shifted 365 d",
            "shift_half_cycle": "W shifted 182.6 d",
            "reversed_chronology": "reversed chronology",
            "reflected_w": "reflected W (non-diagnostic)",
            "year_blocks_permuted": "year blocks permuted",
        }
    )

    physical_plot = physical[(physical.split.eq("holdout")) & physical.subsystem.ne("baseline")].copy()
    physical_plot["target_label"] = physical_plot.target.map(
        {"pole_residual_dx": "Pole residual ΔX", "pole_residual_dy": "Pole residual ΔY", "lod_residual": "LOD residual"}
    )

    annual_eam = eam.copy()
    annual_eam["year"] = annual_eam.date.dt.year
    eam_rows = []
    for product in ("aam", "oam", "ham"):
        cols = [f"{product}_{kind}_{axis}" for kind in ("mass", "motion") for axis in ("x", "y", "z")]
        annual_eam[f"{product}_magnitude"] = np.sqrt((annual_eam[cols] ** 2).sum(axis=1))
        series = annual_eam.groupby("year", as_index=False)[f"{product}_magnitude"].median()
        dev = series[series.year.le(2008)][f"{product}_magnitude"]
        sd = dev.std(ddof=0)
        series["standardized_magnitude"] = (series[f"{product}_magnitude"] - dev.mean()) / (sd if sd > 0 else 1)
        series["subsystem"] = product.upper()
        eam_rows.append(series[["year", "subsystem", "standardized_magnitude"]])
    eam_long = pd.concat(eam_rows, ignore_index=True)

    gates["result"] = np.where(gates.passed.astype(str).str.lower().eq("true"), "PASS", "FAIL")
    gates.loc[gates.gate.eq("G5"), "result"] = "FAIL — control non-diagnostic"

    headline = pd.DataFrame([{
        "observations": result["rows"],
        "z_xy_radius_corr": float(np.corrcoef(daily.z_deflection_ppt, daily.pole_x**2 + daily.pole_y**2)[0, 1]),
        "development_carrier_r2": result["carrier_joint_r2"]["development"],
        "holdout_carrier_r2": result["carrier_joint_r2"]["holdout"],
        "holdout_residual_energy_pct": float(100 * energy.loc[(energy.split.eq("holdout")) & energy.component.eq("residual"), "energy_share"].iloc[0]),
        "best_external_gain_pct": result["best_holdout_physical_improvement_pct"],
        "gates_passed": result["gates_passed"],
    }])

    source_iers = {
        "id": "iers_eop_c04",
        "label": "IERS Earth Orientation Parameters C04 daily series",
        "path": str(ROOT.parent / "T455_two_clock_polar_motion" / "results" / "T455_DAILY_IERS_1984_NOW.csv"),
        "href": "https://datacenter.iers.org/eop.php",
        "query": {
            "language": "python",
            "description": "Official daily geographic-pole x/y and length-of-day observations, retained in chronological order from 1984 onward.",
            "executed_at": generated,
            "tables_used": ["T455_DAILY_IERS_1984_NOW.csv"],
            "filters": ["1984-01-01 <= date <= 2026-07-29", "complete x, y and LOD"],
            "metric_definitions": [
                "Z deflection = 10^12 × (1 − sqrt(1 − x_rad² − y_rad²)); reconstructed from observed X/Y.",
                "W ARA = 1 + wrapped(observed XY phase − fixed carrier phase)/pi.",
                "Carrier = development-fitted trend + annual + semiannual + 433-day Chandler terms.",
            ],
        },
    }
    source_gfz = {
        "id": "gfz_eam",
        "label": "GFZ Earth System Modelling effective angular momentum products",
        "path": str(ROOT / "source" / "esm_gfz"),
        "href": "https://rz-vm480.gfz.de/files/ESMGFZ/EAM/",
        "query": {
            "language": "python",
            "description": "Public AAM, OAM and HAM mass/motion excitation components x/y/z, aggregated to daily means and hash-locked in the source manifest.",
            "executed_at": generated,
            "tables_used": ["operational_AAM", "operational_OAM", "operational_HAM"],
            "metric_definitions": ["Attribution improvement = 100 × (baseline MAE − candidate MAE) / baseline MAE on the untouched holdout."],
        },
    }
    source_analysis = {
        "id": "t456_analysis",
        "label": "Frozen T456 protocol, forecast ledger, controls and validation",
        "path": str(ROOT / "FROZEN_PROTOCOL.md"),
        "query": {
            "language": "python",
            "description": "Frozen spatial-completion and candidate-W test with chronological forecasts, false-time controls, long-wave decomposition and independent physical attribution.",
            "executed_at": generated,
            "tables_used": [
                "T456_DAILY_XYZW.csv", "T456_FORECAST_LEDGER.csv", "T456_W_FALSE_TIME_CONTROLS.csv",
                "T456_COMPONENT_ENERGY.csv", "T456_PHYSICAL_ATTRIBUTION.csv",
            ],
        },
    }

    title = "T456 — Spatial Z and Candidate Time-Facing W in Earth Rotation"
    charts = [
        {
            "id": "xy_carrier", "title": "Observed polar motion and frozen parent carrier", "type": "line",
            "subtitle": "The development-fitted carrier follows the early path closely but separates from later observations.",
            "dataset": "xy_carrier", "sourceId": "iers_eop_c04",
            "encodings": {
                "x": {"field": "date", "type": "temporal", "label": "Quarter"},
                "y": {"field": "arcseconds", "type": "quantitative", "label": "Geographic polar motion (arcseconds)"},
                "color": {"field": "series", "type": "nominal", "label": "Observed/carrier axis"},
            }, "layout": "full",
        },
        {
            "id": "pole_path", "title": "Monthly X/Y geographic-pole path", "type": "scatter",
            "subtitle": "This is the observed spatial disk from which Z is reconstructed; color marks the frozen chronology.",
            "dataset": "pole_path", "sourceId": "iers_eop_c04",
            "encodings": {
                "x": {"field": "pole_x", "type": "quantitative", "label": "IERS X polar motion (arcseconds)"},
                "y": {"field": "pole_y", "type": "quantitative", "label": "IERS Y polar motion (arcseconds)"},
                "color": {"field": "split", "type": "nominal", "label": "Chronological role"},
                "tooltip": [{"field": "month", "type": "nominal", "label": "Month"}, {"field": "radius_arcsec", "type": "quantitative", "label": "Radius (arcseconds)"}],
            }, "layout": "full",
        },
        {
            "id": "z_long", "title": "Reconstructed spatial Z deflection over time", "type": "line",
            "subtitle": "Z is a nonlinear radius view of X/Y, not an independently observed spatial axis.",
            "dataset": "z_long", "sourceId": "t456_analysis",
            "encodings": {
                "x": {"field": "date", "type": "temporal", "label": "Month"},
                "y": {"field": "z_deflection_ppt", "type": "quantitative", "label": "1 − Z (parts per trillion)"},
                "color": {"field": "split", "type": "nominal", "label": "Chronological role"},
            }, "layout": "full",
        },
        {
            "id": "w_wrapped", "title": "Candidate W phase coordinate over time", "type": "line",
            "subtitle": "The wrapped 0–2 coordinate records observed-versus-carrier phase; ridge 1 means phase agreement.",
            "dataset": "w_long", "sourceId": "t456_analysis",
            "encodings": {
                "x": {"field": "date", "type": "temporal", "label": "Month"},
                "y": {"field": "w_ara", "type": "quantitative", "label": "Candidate W ARA (0–2)"},
                "color": {"field": "split", "type": "nominal", "label": "Chronological role"},
            }, "layout": "full",
        },
        {
            "id": "w_unwrapped", "title": "Unwrapped candidate W phase drift", "type": "line",
            "subtitle": "Removing the 0/2 wrap exposes cumulative lead/lag and phase slips without changing the frozen model.",
            "dataset": "w_long", "sourceId": "t456_analysis",
            "encodings": {
                "x": {"field": "date", "type": "temporal", "label": "Month"},
                "y": {"field": "w_unwrapped_cycles", "type": "quantitative", "label": "Observed − carrier phase (cycles)"},
                "color": {"field": "split", "type": "nominal", "label": "Chronological role"},
            }, "layout": "full",
        },
        {
            "id": "carrier_quality", "title": "Frozen carrier joint X/Y fit by chronology", "type": "bar",
            "subtitle": "The carrier is strong in development but does not transfer to the later parent waveform.",
            "dataset": "carrier_quality", "sourceId": "t456_analysis",
            "encodings": {
                "x": {"field": "split", "type": "nominal", "label": "Chronological role"},
                "y": {"field": "joint_xy_r2", "type": "quantitative", "label": "Joint X/Y R²"},
            }, "layout": "full",
        },
        {
            "id": "energy", "title": "Normalized long-wave component energy", "type": "bar",
            "subtitle": "The residual grows while fixed annual and Chandler shares shrink; shares are descriptive, not causal.",
            "dataset": "energy", "sourceId": "t456_analysis",
            "encodings": {
                "x": {"field": "component", "type": "nominal", "label": "Wave component"},
                "y": {"field": "energy_share_pct", "type": "quantitative", "label": "Normalized component energy (%)"},
                "color": {"field": "split", "type": "nominal", "label": "Chronological role"},
            }, "layout": "full",
        },
        {
            "id": "forecast", "title": "Four-window holdout effect of Z and W", "type": "bar",
            "subtitle": "Positive is better than the existing clock plus pole Di-ARA; candidate W is harmful at every tested grain.",
            "dataset": "forecast", "sourceId": "t456_analysis",
            "encodings": {
                "x": {"field": "grain", "type": "nominal", "label": "Observation grain"},
                "y": {"field": "improvement_pct", "type": "quantitative", "label": "MAE improvement over clock + pole Di-ARA (%)"},
                "color": {"field": "coordinate", "type": "nominal", "label": "Added coordinate(s)"},
            }, "layout": "full",
        },
        {
            "id": "controls", "title": "Candidate W false-time controls", "type": "bar",
            "subtitle": "Shifted and permuted histories often beat live W; reflected W is algebraically non-diagnostic here.",
            "dataset": "controls", "sourceId": "t456_analysis",
            "encodings": {
                "x": {"field": "grain", "type": "nominal", "label": "Observation grain"},
                "y": {"field": "improvement_pct", "type": "quantitative", "label": "MAE improvement over clock + pole Di-ARA (%)"},
                "color": {"field": "control_label", "type": "nominal", "label": "W history/control"},
            }, "layout": "full",
        },
        {
            "id": "eam_wave", "title": "Long-period atmosphere, ocean and hydrology excitation magnitude", "type": "line",
            "subtitle": "Each subsystem is standardized to its own development history so their long-wave changes can be compared visually.",
            "dataset": "eam_long", "sourceId": "gfz_eam",
            "encodings": {
                "x": {"field": "year", "type": "quantitative", "label": "Calendar year"},
                "y": {"field": "standardized_magnitude", "type": "quantitative", "label": "Median excitation magnitude (development z-score)"},
                "color": {"field": "subsystem", "type": "nominal", "label": "Earth-system subsystem"},
            }, "layout": "full",
        },
        {
            "id": "physical", "title": "Holdout attribution from independent Earth-system excitations", "type": "bar",
            "subtitle": "AAM adds a small transferable X-residual signal; most fixed subsystem/target combinations do not transfer.",
            "dataset": "physical", "sourceId": "gfz_eam",
            "encodings": {
                "x": {"field": "target_label", "type": "nominal", "label": "Residual target"},
                "y": {"field": "improvement_pct", "type": "quantitative", "label": "MAE improvement over autoregressive baseline (%)"},
                "color": {"field": "subsystem", "type": "nominal", "label": "Added excitation subsystem"},
            }, "layout": "full",
        },
    ]

    tables = [
        {
            "id": "energy_table", "title": "Component-energy diagnostic", "dataset": "energy", "sourceId": "t456_analysis",
            "subtitle": "Normalized squared component magnitudes; overlapping waves prevent causal addition.",
            "defaultSort": {"field": "component", "direction": "asc"},
            "columns": [
                {"field": "component", "label": "Component"}, {"field": "split", "label": "Role"},
                {"field": "energy_share_pct", "label": "Energy share (%)", "format": "number"},
            ], "layout": "full",
        },
        {
            "id": "physical_table", "title": "Independent physical-attribution ledger", "dataset": "physical", "sourceId": "gfz_eam",
            "subtitle": "Negative improvement means the frozen added subsystem worsened holdout MAE.",
            "defaultSort": {"field": "improvement_pct", "direction": "desc"},
            "columns": [
                {"field": "target_label", "label": "Target"}, {"field": "subsystem", "label": "Subsystem"},
                {"field": "n", "label": "Holdout rows", "format": "number"},
                {"field": "baseline_mae", "label": "Baseline MAE", "format": "number"},
                {"field": "mae", "label": "Candidate MAE", "format": "number"},
                {"field": "improvement_pct", "label": "Improvement (%)", "format": "number"},
            ], "layout": "full",
        },
        {
            "id": "gates_table", "title": "Frozen gates", "dataset": "gates", "sourceId": "t456_analysis",
            "subtitle": "Gates constrain the frozen claim; G5 is retained but its reflected control is algebraically non-diagnostic.",
            "defaultSort": {"field": "gate", "direction": "asc"},
            "columns": [
                {"field": "gate", "label": "Gate"}, {"field": "statement", "label": "Frozen statement"},
                {"field": "observed", "label": "Observed", "format": "number"},
                {"field": "threshold", "label": "Threshold"}, {"field": "result", "label": "Result"},
            ], "layout": "full",
        },
    ]

    cards = [
        {"id": "rows", "description": "Official daily Earth-orientation observations.", "dataset": "headline", "sourceId": "iers_eop_c04", "metrics": [{"label": "Daily observations", "field": "observations", "format": "number"}]},
        {"id": "z_corr", "description": "Correlation confirms Z is effectively the X/Y squared-radius completion.", "dataset": "headline", "sourceId": "t456_analysis", "metrics": [{"label": "Z vs X²+Y² correlation", "field": "z_xy_radius_corr", "format": "number"}]},
        {"id": "dev_r2", "description": "Joint X/Y carrier fit inside the development interval.", "dataset": "headline", "sourceId": "t456_analysis", "metrics": [{"label": "Development carrier R²", "field": "development_carrier_r2", "format": "number"}]},
        {"id": "hold_r2", "description": "Joint X/Y carrier transfer to the untouched holdout.", "dataset": "headline", "sourceId": "t456_analysis", "metrics": [{"label": "Holdout carrier R²", "field": "holdout_carrier_r2", "format": "number"}]},
        {"id": "resid", "description": "Normalized residual component energy in holdout.", "dataset": "headline", "sourceId": "t456_analysis", "metrics": [{"label": "Holdout residual energy", "field": "holdout_residual_energy_pct", "format": "number", "suffix": "%"}]},
        {"id": "external", "description": "Best holdout improvement from one named external subsystem.", "dataset": "headline", "sourceId": "gfz_eam", "metrics": [{"label": "Best external gain", "field": "best_external_gain_pct", "format": "number", "suffix": "%"}]},
        {"id": "gates", "description": "Frozen prospective gates passed; interpretation remains geometry-first.", "dataset": "headline", "sourceId": "t456_analysis", "metrics": [{"label": "Frozen gates", "field": "gates_passed", "format": "number", "suffix": "/8"}]},
    ]

    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t456_analysis", "body": "## Technical summary\n\n**T456 separates a valid spatial completion from an unsuccessful time-facing reconstruction.** Reconstructed Z is nearly a perfect nonlinear radius view of observed X/Y and has only small, inconsistent prospective value. Candidate W—observed phase relative to one frozen trend/annual/semiannual/Chandler carrier—does not transfer and harms all four-window holdout forecasts. The useful geometry is the growing separation itself: residual component energy rises from 1.90% to 10.99%, while independent GFZ atmosphere/ocean/hydrology records explain a small part of that distortion. W is therefore not confirmed as Time; this construction mixes a changing parent carrier with external Earth-system inputs."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["rows", "z_corr", "dev_r2", "hold_r2", "resid", "external", "gates"]},
        {"id": "address", "type": "markdown", "body": "## Who, what, when, where, why and how\n\n**Who:** Earth as the rotating parent. **What:** geographic-pole X/Y and length-of-day, with reconstructed spatial Z and candidate phase W. **When:** 1984-01-01–2026-07-29; development through 2008, validation 2009–2016, untouched holdout from 2017. **Where:** Earth-rotation parent → pole amount/traversal child → Z sphere-completion control and W observed-versus-carrier phase relation. **Why:** ask whether either missing coordinate explains the opening distortion and improves future rotation timing. **How:** frozen 7/30/90-day grains, 1/2/4-window forecasts, false-time controls, long-wave decomposition and independent GFZ excitation attribution."},
        {"id": "parent_text", "type": "markdown", "body": "## The observed parent and its frozen carrier\n\nX and Y are directly observed geographic-pole coordinates. The carrier is not another observation: it is fitted only on development using trend plus fixed annual, semiannual and 433-day Chandler terms. The long graph shows where the modeled parent follows the observed path and where their relation opens."},
        {"id": "xy_chart", "type": "chart", "chartId": "xy_carrier", "layout": "full"},
        {"id": "path_chart", "type": "chart", "chartId": "pole_path", "layout": "full"},
        {"id": "z_text", "type": "markdown", "body": "## Spatial Z: a dependent sphere-completion control\n\nZ = sqrt(1−X²−Y²) after converting pole coordinates to radians. It is calculated, not independently measured, and its displayed deflection is almost perfectly correlated with X²+Y². Z asks whether the earlier relational amount/traversal child omitted useful absolute-radius information; it does not supply a new physical axis by itself."},
        {"id": "z_chart", "type": "chart", "chartId": "z_long", "layout": "full"},
        {"id": "w_text", "type": "markdown", "body": "## Candidate W: observed-versus-carrier phase\n\nW maps the signed phase difference between the observed centered X/Y vector and the frozen carrier onto 0–2. W=1 is phase agreement; 0 and 2 are the same wrapped boundary viewed from opposite directions. The unwrapped chart is descriptive only and reveals cumulative lead/lag without imposing a reset at the boundary. Because the carrier itself stops transferring, W contains both possible hidden relation and model mismatch."},
        {"id": "w_chart", "type": "chart", "chartId": "w_wrapped", "layout": "full"},
        {"id": "w_unwrapped_chart", "type": "chart", "chartId": "w_unwrapped", "layout": "full"},
        {"id": "decomposition_text", "type": "markdown", "body": "## Larger wave patterns and opening distortion\n\nThe carrier explains 92.27% of joint X/Y variation in development, 6.31% in validation and less than a mean baseline in holdout. Trend remains the largest normalized energy component, but fixed Chandler and annual shares shrink while residual energy grows by about 9.1 percentage points. This is a real long-scale opening in the chosen relation; the current cut cannot assign all of it to a fourth coordinate."},
        {"id": "quality_chart", "type": "chart", "chartId": "carrier_quality", "layout": "full"},
        {"id": "energy_chart", "type": "chart", "chartId": "energy", "layout": "full"},
        {"id": "energy_table_block", "type": "table", "tableId": "energy_table", "layout": "full"},
        {"id": "forecast_text", "type": "markdown", "body": "## Prospective coordinate test\n\nZ changes four-window holdout error by less than one percent in either direction. W worsens it by 13.94%, 75.66% and 21.70% at 7, 30 and 90 days. A shifted or permuted W often performs better, so this phase construction is not a live transferable timing coordinate. This does not erase its visible waveform; it locates the mismatch between the fixed parent model and the later system."},
        {"id": "forecast_chart", "type": "chart", "chartId": "forecast", "layout": "full"},
        {"id": "controls_chart", "type": "chart", "chartId": "controls", "layout": "full"},
        {"id": "physical_text", "type": "markdown", "body": "## Named physical distortions\n\nGFZ AAM, OAM and HAM supply independent atmospheric, oceanic and hydrological mass/motion excitation components in x, y and z. Their standardized long histories are shown before the attribution score. In the frozen lagged linear comparison, AAM improves holdout X-residual increments by 2.83% and LOD residual by 0.83%; the combined model improves LOD residual by 1.31%. Negative bars mean that representation did not transfer, not that the physical subsystem is absent."},
        {"id": "eam_chart", "type": "chart", "chartId": "eam_wave", "layout": "full"},
        {"id": "physical_chart", "type": "chart", "chartId": "physical", "layout": "full"},
        {"id": "physical_table_block", "type": "table", "tableId": "physical_table", "layout": "full"},
        {"id": "control_audit", "type": "markdown", "body": "## Control audit\n\nThe reflected-W control is structurally non-diagnostic. Reflection changes sin(W) to −sin(W) while cos(W) is unchanged; because both coefficients are refitted, the linear model produces identical predictions. The frozen G5 row is preserved, but should not be interpreted as evidence against orientation. A later test needs an orientation-sensitive restriction or reflection performed only after model fitting."},
        {"id": "gates_block", "type": "table", "tableId": "gates_table", "layout": "full"},
        {"id": "limitations", "type": "markdown", "body": "## Limitations and robustness\n\nZ is deterministic from X/Y. W is derived from one rigid carrier rather than independently measured. Fixed-frequency Chandler motion can change amplitude and phase, and the energy shares are normalized squared component magnitudes rather than causal variance shares. EAM attribution uses a simple common-lag linear model and can be harmed by collinearity, convention differences or nonstationary coupling. The result therefore evaluates these coordinate constructions, not the existence or non-existence of Time as a physical dimension."},
        {"id": "next", "type": "markdown", "body": "## Next step\n\nFreeze a causal adaptive-carrier test. Let the parent frequency and amplitude change using past observations only; then reconstruct signed W from the remaining phase relation. Add AAM/OAM/HAM as named sibling inputs and replace the algebraically symmetric reflection with an orientation-sensitive control. If W still transfers across 7/30/90-day future windows, it becomes a stronger time-facing candidate. If it disappears, the apparent W was the changing spatial parent plus external distortion."},
        {"id": "questions", "type": "markdown", "body": "## Questions left open\n\nDoes an adaptive carrier close most of the growing residual? Does a signed W remain after independently observed Earth-system excitation is removed? Is the long phase drift a genuine extra relation, or beating among nearby spatial parent waves? At what grain does the relation become stable enough that W is not merely the remainder of an incomplete connection-side model?"},
    ]

    for widget in [*cards, *charts, *tables]:
        dataset = widget["dataset"]
        widget["source"] = {
            "id": widget.get("sourceId", "t456_analysis"),
            "label": "T456 bounded analytical snapshot",
            "path": str(RESULTS / "artifact.json"),
            "query": {
                "language": "sql", "sql": f"SELECT * FROM {dataset};",
                "description": f"Return the complete bounded {dataset} dataset used by this widget.",
                "executed_at": generated, "tables_used": [dataset],
                "metric_definitions": source_iers["query"]["metric_definitions"],
            },
        }

    manifest = {
        "version": 1, "surface": "report", "title": title,
        "description": "Frozen geometry-first test of reconstructed spatial Z and candidate time-facing W in Earth rotation.",
        "generatedAt": generated, "sources": [source_iers, source_gfz, source_analysis],
        "cards": cards, "charts": charts, "tables": tables, "blocks": blocks,
    }
    snapshot = {
        "version": 1, "generatedAt": generated, "status": "ready",
        "datasets": {
            "headline": records(headline), "xy_carrier": records(xy_carrier), "pole_path": records(pole_path),
            "z_long": records(z_long), "w_long": records(w_long), "energy": records(energy_plot),
            "carrier_quality": records(carrier_quality), "forecast": records(forecast), "controls": records(controls_plot),
            "eam_long": records(eam_long), "physical": records(physical_plot), "gates": records(gates),
        },
    }
    artifact = {"surface": "report", "manifest": manifest, "snapshot": snapshot, "sources": [source_iers, source_gfz, source_analysis]}
    path = RESULTS / "artifact.json"
    path.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(path)
    print(f"datasets={len(snapshot['datasets'])}; max_rows={max(len(v) for v in snapshot['datasets'].values())}; bytes={path.stat().st_size}")


if __name__ == "__main__":
    main()

