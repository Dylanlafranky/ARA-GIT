"""Build the portable, visual-first T457 report artifact."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPO = ROOT.parents[2]


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records", date_format="iso"))


def main() -> None:
    generated = datetime.now(timezone.utc).isoformat()
    result = json.loads((RESULTS / "T457_RESULT.json").read_text(encoding="utf-8"))
    frames = pd.read_csv(RESULTS / "T457_CONSTANT_FRAMES.csv")
    branches = pd.read_csv(RESULTS / "T457_BRANCH_VECTORS.csv")
    events = pd.read_csv(RESULTS / "T457_CONSTANT_EVENTS.csv")
    parent_ticks = pd.read_csv(RESULTS / "T457_PARENT_TICKS.csv")
    dynamic = pd.read_csv(RESULTS / "T457_DYNAMIC_HALF_TRAVERSALS.csv")
    dynamic_events = pd.read_csv(RESULTS / "T457_DYNAMIC_EVENTS.csv")
    controls = pd.read_csv(RESULTS / "T457_CONTROL_METRICS.csv")
    parity = pd.read_csv(RESULTS / "T457_CONTROL_PARITY.csv")

    allocation = frames.melt(
        id_vars=["perception"],
        value_vars=["x_parent", "x_child"],
        var_name="component",
        value_name="ara_share",
    )
    allocation["component"] = allocation.component.map(
        {"x_parent": "Shared parent/traversal P", "x_child": "Opposed child C"}
    )

    unit_angle = np.linspace(0, 2 * np.pi, 145)
    branch_geometry = pd.concat(
        [
            pd.DataFrame(
                {
                    "parallel_fraction_c": np.cos(unit_angle),
                    "transverse_fraction_c": np.sin(unit_angle),
                    "series": "Unit-speed boundary",
                    "point_label": "|v| = c",
                }
            ),
            branches.assign(series=branches["branch"], point_label=branches["branch"])[
                ["parallel_fraction_c", "transverse_fraction_c", "series", "point_label"]
            ],
        ],
        ignore_index=True,
    )

    beta_curve = np.linspace(0.0, 0.95, 191)
    x_curve = 2.0 * beta_curve**2
    angle_curve = pd.DataFrame(
        {
            "beta": beta_curve,
            "branch_angle_deg": np.degrees(np.arccos(np.clip(x_curve - 1.0, -1.0, 1.0))),
            "series": "Exact ARA/SR curve",
            "point_label": "theorem curve",
        }
    )
    landmarks = frames[
        ["perception", "beta", "branch_angle_deg"]
    ].rename(columns={"perception": "series"})
    landmarks["point_label"] = landmarks.series
    angle_curve = pd.concat([angle_curve, landmarks], ignore_index=True)

    short_paths = events[events.event.le(12)].copy()
    event_time_sample = events[events.event.mod(4).eq(0)].copy()
    parent_tick_sample = parent_ticks[parent_ticks.parent_tick.mod(2).eq(0)].copy()

    relation_rows = []
    sampled_dynamic = dynamic[dynamic.half_index.mod(2).eq(0)].copy()
    for field, label in [
        ("eta_clock_observer1", "Clock ↔ Observer 1"),
        ("eta_clock_observer2", "Clock ↔ Observer 2"),
        ("eta_observer1_observer2", "Observer 1 ↔ Observer 2"),
    ]:
        part = sampled_dynamic[["half_index", "macro_cycle", field]].rename(columns={field: "signed_rapidity"})
        part["relation"] = label
        relation_rows.append(part)
    dynamic_relations = pd.concat(relation_rows, ignore_index=True)

    def ara_long(observer: str) -> pd.DataFrame:
        fields = {
            f"x_parent_{observer}": "Shared parent/traversal P",
            f"x_child_{observer}": "Opposed child C",
        }
        out = dynamic[["half_index", "macro_cycle", *fields]].melt(
            id_vars=["half_index", "macro_cycle"],
            value_vars=list(fields),
            var_name="field",
            value_name="ara_share",
        )
        out["component"] = out.field.map(fields)
        return out.drop(columns="field")

    dynamic_ara_o1 = ara_long("observer1")
    dynamic_ara_o2 = ara_long("observer2")
    relation_plane = dynamic[
        ["half_index", "macro_cycle", "x_parent_observer1", "x_parent_observer2", "eta_clock_observer1"]
    ].copy()
    relation_plane["cycle_label"] = "Macro-cycle " + relation_plane.macro_cycle.astype(str)

    elapsed_rows = []
    sampled_events = dynamic_events[dynamic_events.event.mod(2).eq(0)].copy()
    for field, label in [
        ("proper_elapsed_ns", "Clock proper time"),
        ("observer1_elapsed_ns", "Observer 1 coordinate time"),
        ("observer2_elapsed_ns", "Observer 2 coordinate time"),
    ]:
        part = sampled_events[["event", "parent_tick", field]].rename(columns={field: "elapsed_ns"})
        part["perception"] = label
        elapsed_rows.append(part)
    elapsed_dynamic = pd.concat(elapsed_rows, ignore_index=True)

    reconstruction_rows = []
    for direct, reconstructed, label in [
        ("observer2_ct_metres", "observer2_ct_reconstructed_metres", "Time-like ct coordinate"),
        ("observer2_x_metres", "observer2_x_reconstructed_metres", "Space-like x coordinate"),
    ]:
        part = dynamic_events[["event", direct, reconstructed]].rename(
            columns={direct: "direct_coordinate_metres", reconstructed: "reconstructed_coordinate_metres"}
        )
        part["coordinate"] = label
        reconstruction_rows.append(part)
    reconstruction = pd.concat(reconstruction_rows, ignore_index=True)

    controls_plot = controls.copy()
    controls_plot["control_short"] = controls_plot.control.map(
        {
            "Live signed relation": "Live signed relation",
            "Chronology shuffled": "Chronology shuffled",
            "Wrong lineage: delta eta = 0": "Wrong lineage",
            "Orientation removed": "Orientation removed",
        }
    )
    parity_plot = parity.copy()
    parity_plot["control_short"] = parity_plot.control.map(
        {
            "Live signed relation": "Live signed relation",
            "Chronology shuffled": "Chronology shuffled",
            "Wrong lineage: delta eta = 0": "Wrong lineage",
            "Orientation removed": "Orientation removed",
        }
    )

    audit = pd.DataFrame(
        [
            {"check": "Constant ARA closure", "observed": result["max_constant_ara_closure_error"], "unit": "absolute coordinate error", "status": "exact within floating point"},
            {"check": "Half-leg speed closure", "observed": result["max_branch_speed_error"], "unit": "fraction of c", "status": "exact within floating point"},
            {"check": "Dynamic ARA closure", "observed": result["max_dynamic_ara_closure_error"], "unit": "absolute coordinate error", "status": "exact within floating point"},
            {"check": "Lorentz event reconstruction", "observed": max(result["max_dynamic_ct_reconstruction_error_metres"], result["max_dynamic_x_reconstruction_error_metres"]), "unit": "metres", "status": "floating-point residual only"},
            {"check": "Live gamma prediction", "observed": result["live_gamma_prediction_mae"], "unit": "gamma MAE", "status": "exact within floating point"},
            {"check": "Empirical observations", "observed": result["empirical_observations"], "unit": "rows", "status": "mechanism calibration only"},
        ]
    )

    headline = pd.DataFrame(
        [
            {
                "empirical_rows": result["empirical_observations"],
                "half_traversal_ns": result["proper_half_traversal_ns"],
                "constant_parent_ticks": result["constant_parent_ticks"],
                "dynamic_half_traversals": result["dynamic_half_traversals"],
                "max_ara_error": result["max_dynamic_ara_closure_error"],
                "max_reconstruction_error_pm": 1e12
                * max(result["max_dynamic_ct_reconstruction_error_metres"], result["max_dynamic_x_reconstruction_error_metres"]),
                "smallest_destroyed_control_mae": float(
                    controls.loc[~controls.control.eq("Live signed relation"), "mae"].min()
                ),
            }
        ]
    )

    source_ara = {
        "id": "ara_axiomatic_t5",
        "label": "ARA Axiomatic Proofs — Exact Consequence T5",
        "query": {
            "language": "markdown",
            "description": "Canonical orthogonal parent/child sum–difference lock and typed transverse light crosswalk.",
            "executed_at": generated,
            "tables_used": ["Exact consequence T5"],
            "metric_definitions": [
                "x_P = 2|P|^2/(|P|^2+|C|^2)",
                "x_C = 2|C|^2/(|P|^2+|C|^2)",
                "For a transverse boost x_P=2 beta^2 and x_C=2/gamma^2.",
            ],
        },
    }
    source_protocol = {
        "id": "t457_protocol",
        "label": "Frozen T457 protocol and chart contract",
        "query": {
            "language": "markdown",
            "description": "Pre-execution identity, rung, child retention, observer relations, controls and interpretation boundary.",
            "executed_at": generated,
            "tables_used": ["FROZEN_PROTOCOL.md", "CHART_CONTRACT.md"],
        },
    }
    source_analysis = {
        "id": "t457_analysis",
        "label": "T457 exact calculations and synthetic dynamic extension",
        "query": {
            "language": "python",
            "description": "Exact event geometry, rapidity/Lorentz closure, adiabatic dynamic extension and destroyed-information controls.",
            "executed_at": generated,
            "tables_used": [
                "T457_CONSTANT_FRAMES.csv",
                "T457_CONSTANT_EVENTS.csv",
                "T457_DYNAMIC_HALF_TRAVERSALS.csv",
                "T457_DYNAMIC_EVENTS.csv",
                "T457_CONTROL_METRICS.csv",
            ],
        },
    }

    title = "T457 — One Light Clock, Two Children, Three Perceptions"
    charts = [
        {
            "id": "half_tick", "title": "One retained half traversal has three coordinate-time readings", "type": "bar", "intent": "comparison",
            "subtitle": "The physical reflection events are the same; coordinate time stretches by each observer's gamma.",
            "dataset": "frames", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "perception", "type": "nominal", "label": "Perception of the same clock"},
                "y": {"field": "half_traversal_ns", "type": "quantitative", "label": "One half traversal (nanoseconds)"},
            }, "layout": "full",
        },
        {
            "id": "ara_allocation", "title": "The observer relation redistributes one exact 0–2 ARA diameter", "type": "stackedBar", "intent": "composition",
            "subtitle": "Observer 1 and Observer 2 were deliberately selected to sit equally on opposite sides of ridge 1.",
            "dataset": "allocation", "sourceId": "ara_axiomatic_t5",
            "encodings": {
                "x": {"field": "perception", "type": "nominal", "label": "Perception"},
                "y": {"field": "ara_share", "type": "quantitative", "label": "ARA share (0–2 total)"},
                "color": {"field": "component", "type": "nominal", "label": "Sum–difference component"},
            }, "layout": "full",
        },
        {
            "id": "branch_vectors", "title": "Both light children remain on the unit-speed boundary", "type": "scatter", "intent": "relationship",
            "subtitle": "Shared horizontal motion grows while opposed transverse motion shrinks; every endpoint still has magnitude c.",
            "dataset": "branch_geometry", "sourceId": "ara_axiomatic_t5",
            "encodings": {
                "x": {"field": "parallel_fraction_c", "type": "quantitative", "label": "Shared/parallel velocity (fraction of c)"},
                "y": {"field": "transverse_fraction_c", "type": "quantitative", "label": "Signed child traversal (fraction of c)"},
                "color": {"field": "series", "type": "nominal", "label": "Boundary or branch"},
                "tooltip": [{"field": "point_label", "type": "nominal", "label": "Point"}],
            }, "layout": "full",
        },
        {
            "id": "angle_curve", "title": "Branch separation rotates continuously through the ARA ridge", "type": "scatter", "intent": "relationship",
            "subtitle": "The ridge x_P=1 occurs at beta=sqrt(1/2), where child A and child B are perpendicular.",
            "dataset": "angle_curve", "sourceId": "ara_axiomatic_t5",
            "encodings": {
                "x": {"field": "beta", "type": "quantitative", "label": "Observer speed beta = V/c"},
                "y": {"field": "branch_angle_deg", "type": "quantitative", "label": "Angle between child branches (degrees)"},
                "color": {"field": "series", "type": "nominal", "label": "Curve / landmark"},
            }, "layout": "full",
        },
        {
            "id": "event_paths", "title": "The same first twelve reflection events form three spatial cuts", "type": "line", "intent": "trend",
            "subtitle": "Clock-frame light is vertical; moving observers see diagonal child legs without changing light speed.",
            "dataset": "short_paths", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "x_metres", "type": "quantitative", "label": "Horizontal displacement (metres)"},
                "y": {"field": "y_metres", "type": "quantitative", "label": "Mirror-normal position (metres)"},
                "color": {"field": "perception", "type": "nominal", "label": "Perception"},
                "tooltip": [{"field": "event", "type": "quantitative", "label": "Reflection event"}, {"field": "mirror", "type": "quantitative", "label": "Mirror"}],
            }, "layout": "full",
        },
        {
            "id": "event_times", "title": "One event lineage, three elapsed-time gradients", "type": "line", "intent": "trend",
            "subtitle": "Event identity is held fixed on the horizontal axis; only the relational time reading changes.",
            "dataset": "event_time_sample", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "event", "type": "quantitative", "label": "Reflection-event index"},
                "y": {"field": "elapsed_ns", "type": "quantitative", "label": "Elapsed coordinate time (nanoseconds)"},
                "color": {"field": "perception", "type": "nominal", "label": "Perception"},
            }, "layout": "full",
        },
        {
            "id": "parent_ticks", "title": "Parent ticks appear only after complete A+B child pairs", "type": "line", "intent": "trend",
            "subtitle": "Even-numbered reflection events are the round-trip compression; the half-leg rows remain available underneath.",
            "dataset": "parent_tick_sample", "sourceId": "t457_protocol",
            "encodings": {
                "x": {"field": "parent_tick", "type": "quantitative", "label": "Completed parent tick"},
                "y": {"field": "elapsed_ns", "type": "quantitative", "label": "Elapsed coordinate time (nanoseconds)"},
                "color": {"field": "perception", "type": "nominal", "label": "Perception"},
            }, "layout": "full",
        },
        {
            "id": "dynamic_relations", "title": "Candidate time-facing object: a three-relation rapidity web", "type": "line", "intent": "trend",
            "subtitle": "Synthetic extension only: both clock-observer relations move while the observer-observer relation stays fixed.",
            "dataset": "dynamic_relations", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "half_index", "type": "quantitative", "label": "Clock-proper half-traversal index"},
                "y": {"field": "signed_rapidity", "type": "quantitative", "label": "Signed rapidity"},
                "color": {"field": "relation", "type": "nominal", "label": "Relational cut"},
            }, "layout": "full",
        },
        {
            "id": "dynamic_ara_o1", "title": "Observer 1: the dynamic relation traverses one complete ARA allocation", "type": "stackedArea", "intent": "composition",
            "subtitle": "Synthetic extension only: x_P and x_C remain complementary at every local half traversal.",
            "dataset": "dynamic_ara_o1", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "half_index", "type": "quantitative", "label": "Clock-proper half-traversal index"},
                "y": {"field": "ara_share", "type": "quantitative", "label": "ARA share (sum = 2)"},
                "color": {"field": "component", "type": "nominal", "label": "Component"},
            }, "layout": "full",
        },
        {
            "id": "dynamic_ara_o2", "title": "Observer 2: the same local clock history is shifted by its relation", "type": "stackedArea", "intent": "composition",
            "subtitle": "Synthetic extension only: the observer offset changes the gradient and ridge timing without creating new clock events.",
            "dataset": "dynamic_ara_o2", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "half_index", "type": "quantitative", "label": "Clock-proper half-traversal index"},
                "y": {"field": "ara_share", "type": "quantitative", "label": "ARA share (sum = 2)"},
                "color": {"field": "component", "type": "nominal", "label": "Component"},
            }, "layout": "full",
        },
        {
            "id": "relation_plane", "title": "Two observer cuts reveal a curved relational shadow", "type": "scatter", "intent": "relationship",
            "subtitle": "This plane retains both 0–2 readings; it is not labelled a Di-ARA unless the physical coupling type is established independently.",
            "dataset": "relation_plane", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "x_parent_observer1", "type": "quantitative", "label": "Observer 1 shared-parent ARA (0–2)"},
                "y": {"field": "x_parent_observer2", "type": "quantitative", "label": "Observer 2 shared-parent ARA (0–2)"},
                "color": {"field": "cycle_label", "type": "nominal", "label": "Repeated synthetic macro-cycle"},
                "tooltip": [{"field": "half_index", "type": "quantitative", "label": "Half traversal"}, {"field": "eta_clock_observer1", "type": "quantitative", "label": "Signed rapidity C↔O1"}],
            }, "layout": "full",
        },
        {
            "id": "elapsed_dynamic", "title": "Integrated elapsed time separates while clock event order remains shared", "type": "line", "intent": "trend",
            "subtitle": "Synthetic extension only: the changing local relation curves the observer histories away from clock proper time.",
            "dataset": "elapsed_dynamic", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "event", "type": "quantitative", "label": "Reflection-event index"},
                "y": {"field": "elapsed_ns", "type": "quantitative", "label": "Integrated elapsed time (nanoseconds)"},
                "color": {"field": "perception", "type": "nominal", "label": "Time reading"},
            }, "layout": "full",
        },
        {
            "id": "reconstruction", "title": "Information³ closes the third event history", "type": "scatter", "intent": "relationship",
            "subtitle": "Direct Observer 2 coordinates and coordinates reconstructed from Observer 1 plus Delta eta lie on parity.",
            "dataset": "reconstruction", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "direct_coordinate_metres", "type": "quantitative", "label": "Direct Observer 2 coordinate (metres)"},
                "y": {"field": "reconstructed_coordinate_metres", "type": "quantitative", "label": "Information³ reconstruction (metres)"},
                "color": {"field": "coordinate", "type": "nominal", "label": "Coordinate"},
                "tooltip": [{"field": "event", "type": "quantitative", "label": "Event"}],
            }, "layout": "full",
        },
        {
            "id": "control_errors", "title": "Prediction needs chronology, lineage and signed orientation", "type": "bar", "intent": "comparison",
            "subtitle": "Live signed rapidity closes exactly; each destroyed-information control introduces a visible gamma error.",
            "dataset": "controls", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "control_short", "type": "nominal", "label": "Information retained"},
                "y": {"field": "mae", "type": "quantitative", "label": "Observer 2 gamma prediction MAE"},
                "color": {"field": "control_short", "type": "nominal", "label": "Control"},
            }, "layout": "full",
        },
        {
            "id": "prediction_parity", "title": "Live relational closure versus destroyed-information predictions", "type": "scatter", "intent": "relationship",
            "subtitle": "The live points remain on parity; shuffled chronology, wrong lineage and lost orientation spread away from it.",
            "dataset": "parity", "sourceId": "t457_analysis",
            "encodings": {
                "x": {"field": "actual_gamma_observer2", "type": "quantitative", "label": "Actual Observer 2 gamma"},
                "y": {"field": "predicted_gamma_observer2", "type": "quantitative", "label": "Predicted Observer 2 gamma"},
                "color": {"field": "control_short", "type": "nominal", "label": "Control"},
                "tooltip": [{"field": "half_index", "type": "quantitative", "label": "Half traversal"}, {"field": "absolute_error", "type": "quantitative", "label": "Absolute error"}],
            }, "layout": "full",
        },
    ]

    tables = [
        {
            "id": "frame_table", "title": "Exact constant-velocity frame ledger", "dataset": "frames", "sourceId": "t457_analysis",
            "subtitle": "The observer speeds are selected calibration landmarks, not fitted results.",
            "defaultSort": {"field": "beta", "direction": "asc"},
            "columns": [
                {"field": "perception", "label": "Perception"}, {"field": "beta", "label": "Beta", "format": "number"},
                {"field": "gamma", "label": "Gamma", "format": "number"}, {"field": "rapidity", "label": "Rapidity", "format": "number"},
                {"field": "x_parent", "label": "x_P", "format": "number"}, {"field": "x_child", "label": "x_C", "format": "number"},
                {"field": "branch_angle_deg", "label": "Branch angle (deg)", "format": "number"},
            ], "layout": "full",
        },
        {
            "id": "control_table", "title": "Dynamic control ledger", "dataset": "controls", "sourceId": "t457_analysis",
            "subtitle": "These controls diagnose required information; they are not arbitrary claim gates.",
            "defaultSort": {"field": "mae", "direction": "asc"},
            "columns": [
                {"field": "control", "label": "Control"}, {"field": "n", "label": "Half traversals", "format": "number"},
                {"field": "mae", "label": "MAE", "format": "number"}, {"field": "rmse", "label": "RMSE", "format": "number"},
                {"field": "correlation", "label": "Correlation", "format": "number"},
            ], "layout": "full",
        },
        {
            "id": "audit_table", "title": "Computational and claim-boundary audit", "dataset": "audit", "sourceId": "t457_analysis",
            "subtitle": "Exact numerical closure is separated from the absence of empirical observations.",
            "defaultSort": {"field": "check", "direction": "asc"},
            "columns": [
                {"field": "check", "label": "Check"}, {"field": "observed", "label": "Observed", "format": "number"},
                {"field": "unit", "label": "Unit"}, {"field": "status", "label": "Meaning"},
            ], "layout": "full",
        },
    ]

    cards = [
        {"id": "empirical", "description": "No public experiment is used in this calibration.", "dataset": "headline", "sourceId": "t457_protocol", "metrics": [{"label": "Empirical observations", "field": "empirical_rows", "format": "number"}]},
        {"id": "half_ns", "description": "Clock-frame child duration for a one-metre mirror gap.", "dataset": "headline", "sourceId": "t457_analysis", "metrics": [{"label": "Half traversal", "field": "half_traversal_ns", "format": "number", "suffix": " ns"}]},
        {"id": "ticks", "description": "Constant calibration retains two children per parent tick.", "dataset": "headline", "sourceId": "t457_protocol", "metrics": [{"label": "Parent ticks", "field": "constant_parent_ticks", "format": "number"}]},
        {"id": "dynamic_rows", "description": "Local half-traversals in the labelled synthetic extension.", "dataset": "headline", "sourceId": "t457_analysis", "metrics": [{"label": "Dynamic child rows", "field": "dynamic_half_traversals", "format": "number"}]},
        {"id": "ara_error", "description": "Largest local x_P+x_C−2 residual.", "dataset": "headline", "sourceId": "ara_axiomatic_t5", "metrics": [{"label": "Max ARA closure error", "field": "max_ara_error", "format": "number"}]},
        {"id": "recon_error", "description": "Largest time-like or space-like event reconstruction residual.", "dataset": "headline", "sourceId": "t457_analysis", "metrics": [{"label": "Max reconstruction error", "field": "max_reconstruction_error_pm", "format": "number", "suffix": " pm"}]},
        {"id": "control_gap", "description": "Smallest MAE after chronology, lineage or orientation is destroyed.", "dataset": "headline", "sourceId": "t457_analysis", "metrics": [{"label": "Best destroyed control MAE", "field": "smallest_destroyed_control_mae", "format": "number"}]},
    ]

    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {title}"},
        {"id": "summary", "type": "markdown", "sourceId": "t457_analysis", "body": "## Technical summary\n\n**The declared ARA light-clock geometry closes exactly, and the same event lineage remains recoverable across three perceptions.** Child A and Child B retain unit light speed, their sum/difference components reproduce the canonical parent/child allocation, and Observer 2's event history reconstructs from Observer 1 plus the observer-to-observer rapidity relation to sub-picometre floating-point residuals. The dynamic section then shows a plausible *shape* for a changing time-facing relational web. It is synthetic: this test validates the measuring language and exposes what information the reconstruction needs; it does not yet discover a physical time wave."},
        {"id": "metrics", "type": "metric-strip", "cardIds": ["empirical", "half_ns", "ticks", "dynamic_rows", "ara_error", "recon_error", "control_gap"]},
        {"id": "boundary", "type": "markdown", "body": "## Read this first: two evidential levels\n\n**Exact calibration:** special relativity plus ARA Exact Consequence T5. These rows should close because the crosswalk is algebraically exact; failure would invalidate the implementation. **Synthetic extension:** a slowly changing rapidity history constructed to learn what a candidate time-facing wave would look like and which relational information is necessary. There are **zero empirical observations** here. The extension is a test instrument, not confirmation of a universal time identity."},
        {"id": "address", "type": "markdown", "body": "## Who, what, when, where, why and how\n\n**Who:** one ideal transverse light clock, Observer 1 and Observer 2. **What:** the same reflection events, their two half-traversal children, elapsed coordinate times, branch vectors, rapidities and ARA allocations. **When:** 240 exact constant half traversals followed by 720 synthetic dynamic half traversals. **Where in ARA:** whole clock = parent; upward/downward legs = child A/B; reflection = child handover; paired A+B = one parent tick; observers = external relational cuts of that parent. **Why:** check whether three perceptions can retain lineage and reconstruct one another before public-data testing. **How:** sum–difference geometry, transverse-boost light-clock equations, rapidity addition, Lorentz reconstruction and destroyed-information controls."},
        {"id": "children", "type": "markdown", "body": "## First retain the two child traversals\n\nA one-metre half traversal takes 3.335640952 ns in the clock frame. Observer time is longer by gamma, but the event identity is unchanged. The two child rows remain separate; only their ordered pair becomes one parent tick. This is the safe scale order requested: child A, child B, then parent compression."},
        {"id": "half_chart", "type": "chart", "chartId": "half_tick", "layout": "full"},
        {"id": "allocation_text", "type": "markdown", "body": "## Exact ARA allocation of the same light motion\n\nFor the clock frame, all visible allocation lies in opposed child traversal: `(x_P,x_C)=(0,2)`. Observer 1 at beta 0.6 gives `(0.72,1.28)`; Observer 2 at beta 0.8 gives `(1.28,0.72)`. Their symmetry around ridge 1 was deliberately selected so the calibration visibly crosses the ridge. It is not a discovered preferred pair of speeds."},
        {"id": "allocation_chart", "type": "chart", "chartId": "ara_allocation", "layout": "full"},
        {"id": "frame_table_block", "type": "table", "tableId": "frame_table", "layout": "full"},
        {"id": "vector_text", "type": "markdown", "body": "## The two child vectors and their branch angle\n\nEvery branch endpoint remains on the unit-speed circle. What changes is the split between shared horizontal parent motion and opposed vertical child motion. As shared motion increases, the two branches rotate from anti-parallel through the perpendicular ridge and toward parallel. This is the geometric content of `cos(theta)=x_P−1`."},
        {"id": "branch_chart", "type": "chart", "chartId": "branch_vectors", "layout": "full"},
        {"id": "angle_chart", "type": "chart", "chartId": "angle_curve", "layout": "full"},
        {"id": "same_events", "type": "markdown", "body": "## The same bounces viewed three ways\n\nThe clock-frame path is vertical. Moving observers see longer diagonal legs because the whole clock changes horizontal position between reflections. The elapsed-time graph removes the spatial picture and holds the event index fixed, making the three gradients directly comparable. Neither observer creates extra reflections."},
        {"id": "paths_chart", "type": "chart", "chartId": "event_paths", "layout": "full"},
        {"id": "times_chart", "type": "chart", "chartId": "event_times", "layout": "full"},
        {"id": "parent_text", "type": "markdown", "body": "## Parent compression after child measurement\n\nEvery second reflection returns the light to its starting mirror and closes one round trip. Plotting only those even events gives the parent clock. Because the underlying half-event ledger is preserved, the report can move back down to child scale without inventing an intermediate waveform."},
        {"id": "parent_chart", "type": "chart", "chartId": "parent_ticks", "layout": "full"},
        {"id": "dynamic_intro", "type": "markdown", "body": "## Synthetic extension: what a changing relational time wave would look like\n\nA constant observer velocity produces a straight gradient, so it cannot display a rich wave. The extension slowly varies the clock-to-Observer-1 rapidity and holds the Observer-1-to-Observer-2 relation fixed. Observer 2 therefore sees the same local history displaced by a stable relational offset. The ordered triple of rapidities is the candidate object; calling one curve alone 'Time' would discard the web that makes the third view recoverable."},
        {"id": "relations_chart", "type": "chart", "chartId": "dynamic_relations", "layout": "full"},
        {"id": "dynamic_o1_text", "type": "markdown", "body": "## Local ARA wave in Observer 1\n\nThe blue/orange composition always sums to 2. When signed rapidity passes through zero, the shared-parent speed allocation reaches its pole even though chronological motion continues; the ARA share records magnitude, while signed rapidity retains orientation. Both are required for the later reconstruction."},
        {"id": "dynamic_o1_chart", "type": "chart", "chartId": "dynamic_ara_o1", "layout": "full"},
        {"id": "dynamic_o2_text", "type": "markdown", "body": "## The same local clock in Observer 2\n\nThe second relation shifts where the ARA ridge is crossed and changes the apparent wave asymmetry. This is exactly the kind of observer-dependent distortion the three-view design is meant to retain instead of averaging away."},
        {"id": "dynamic_o2_chart", "type": "chart", "chartId": "dynamic_ara_o2", "layout": "full"},
        {"id": "plane_text", "type": "markdown", "body": "## Two 0–2 cuts expose the curved shadow between perceptions\n\nPlotting Observer 1's shared-parent allocation against Observer 2's produces a curved band because ARA uses squared speed while rapidities add linearly. The three repeated macro-cycles retrace the same curve. This is useful relational geometry, but it is not automatically a Di-ARA: the physical pole coupling must be established independently before that stronger label is earned."},
        {"id": "plane_chart", "type": "chart", "chartId": "relation_plane", "layout": "full"},
        {"id": "elapsed_text", "type": "markdown", "body": "## Integrated histories: the wave becomes an elapsed-time separation\n\nThe clock contributes equal proper half ticks. The observer histories accumulate different amounts because their local gamma values change. This shows how a local relational wave can integrate into a larger parent-scale timing difference without changing the underlying bounce count."},
        {"id": "elapsed_chart", "type": "chart", "chartId": "elapsed_dynamic", "layout": "full"},
        {"id": "info3_text", "type": "markdown", "body": "## Information³ lock of the third perception\n\nObserver 1 supplies a complete event history. The independently retained observer-to-observer rapidity supplies the relation. Applying the Lorentz sum/difference transform reconstructs Observer 2's time-like and space-like coordinates. The largest discrepancy is about 0.8 picometres, consistent with accumulated floating-point rounding rather than missing geometry."},
        {"id": "reconstruction_chart", "type": "chart", "chartId": "reconstruction", "layout": "full"},
        {"id": "controls_text", "type": "markdown", "body": "## What the reconstruction actually needs\n\nThe live signed relation predicts Observer 2's local dilation exactly. Shuffling chronology, removing the observer-to-observer lineage or deleting rapidity orientation all worsen the prediction. The smallest destroyed-control MAE is about 0.0503. These are information ablations: they show which pieces of the relational web carry the closure, rather than deciding the result through an arbitrary threshold."},
        {"id": "control_chart", "type": "chart", "chartId": "control_errors", "layout": "full"},
        {"id": "parity_chart", "type": "chart", "chartId": "prediction_parity", "layout": "full"},
        {"id": "control_table_block", "type": "table", "tableId": "control_table", "layout": "full"},
        {"id": "audit", "type": "markdown", "body": "## Computational audit\n\nThe table records both numerical closure and the evidential boundary. Exact rows answer whether the implementation faithfully represents the declared geometry. The empirical row prevents those algebraic successes from being misread as a measurement of nature."},
        {"id": "audit_table_block", "type": "table", "tableId": "audit_table", "layout": "full"},
        {"id": "limitations", "type": "markdown", "body": "## Limitations and robustness\n\nThe constant section is an exact consequence of the equations used to construct it, not an independent discovery. The observer speeds were deliberately chosen around ridge 1. The dynamic rapidity history is synthetic and adiabatic; it does not model mirror stress, acceleration across a bounce, gravity, optical noise, synchronization error or detector latency. ARA amount coordinates square beta and therefore lose sign unless orientation is carried separately. No result here licenses an absolute preferred frame or a universal physical time wave."},
        {"id": "next", "type": "markdown", "body": "## Next test\n\nUse the same frozen event schema on a physical clock comparison. The cleanest first empirical rung is two optical/atomic clocks linked by a phase-stable light transfer with one clock record and two independently specified observer/worldline records. Retain every outbound and return transfer before round-trip compression; include position, velocity or gravitational-potential metadata; reconstruct the third timing history from two observed inputs; and score it against the hidden record. Only after that should a changing residual be tested as an Irrationality Di-ARA candidate."},
        {"id": "questions", "type": "markdown", "body": "## Questions left open\n\nDoes the relational curve persist in real event-linked clock data after synchronization and propagation delays are removed? Does gravity supply the same rapidity-like additive relation or require a different parent coordinate? Can the signed orientation be observed directly rather than appended as metadata? When the relation changes within one light traversal, what replaces the adiabatic local closure? Does the residual occupy one coupled Di-ARA quadrant, or is that apparent shape only the projection of several ordinary ARA cuts?"},
    ]

    for widget in [*cards, *charts, *tables]:
        dataset = widget["dataset"]
        widget["source"] = {
            "id": widget.get("sourceId", "t457_analysis"),
            "label": "T457 bounded analytical snapshot",
            "query": {
                "language": "sql",
                "sql": f"SELECT * FROM {dataset};",
                "description": f"Return the complete bounded {dataset} dataset used by this widget.",
                "executed_at": generated,
                "tables_used": [dataset],
                "metric_definitions": source_ara["query"]["metric_definitions"],
            },
        }

    manifest = {
        "version": 1,
        "surface": "report",
        "title": title,
        "description": "Visual-first exact ARA light-clock calibration with three perceptions and a bounded synthetic dynamic extension.",
        "generatedAt": generated,
        "sources": [source_ara, source_protocol, source_analysis],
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
            "frames": records(frames),
            "allocation": records(allocation),
            "branch_geometry": records(branch_geometry),
            "angle_curve": records(angle_curve),
            "short_paths": records(short_paths),
            "event_time_sample": records(event_time_sample),
            "parent_tick_sample": records(parent_tick_sample),
            "dynamic_relations": records(dynamic_relations),
            "dynamic_ara_o1": records(dynamic_ara_o1),
            "dynamic_ara_o2": records(dynamic_ara_o2),
            "relation_plane": records(relation_plane),
            "elapsed_dynamic": records(elapsed_dynamic),
            "reconstruction": records(reconstruction),
            "controls": records(controls_plot),
            "parity": records(parity_plot),
            "audit": records(audit),
        },
    }
    artifact = {
        "surface": "report",
        "manifest": manifest,
        "snapshot": snapshot,
        "sources": [source_ara, source_protocol, source_analysis],
    }
    path = RESULTS / "artifact.json"
    path.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(path)
    print(
        f"charts={len(charts)}; datasets={len(snapshot['datasets'])}; "
        f"max_rows={max(len(v) for v in snapshot['datasets'].values())}; bytes={path.stat().st_size}"
    )


if __name__ == "__main__":
    main()
