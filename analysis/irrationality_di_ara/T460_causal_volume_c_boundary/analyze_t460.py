"""Execute the exact T460 causal-interior/c-boundary crosswalk."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
C = 299_792_458.0


def lorentz_increment(ct: np.ndarray, x: np.ndarray, observer_beta: float) -> tuple[np.ndarray, np.ndarray]:
    gamma = 1.0 / np.sqrt(1.0 - observer_beta**2)
    # Coordinates of the same increment in an observer moving +beta.
    return gamma * (ct - observer_beta * x), gamma * (x - observer_beta * ct)


def velocity_transform(signal_beta: float, observer_beta: float) -> float:
    return (signal_beta - observer_beta) / (1.0 - signal_beta * observer_beta)


def main() -> None:
    beta = np.linspace(0.0, 0.999999, 10_001)
    space = 2.0 * beta**2
    proper_fraction_sq = 1.0 - beta**2
    time_connection = 2.0 * proper_fraction_sq
    sweep = pd.DataFrame({
        "beta": beta,
        "gamma": 1.0 / np.sqrt(1.0 - beta**2),
        "proper_time_fraction": np.sqrt(proper_fraction_sq),
        "space_expansion_ara": space,
        "time_connection_ara": time_connection,
        "closure": space + time_connection,
        "interval_class": "timelike",
    })
    ridge_idx = int(np.argmin(np.abs(space - time_connection)))
    ridge_beta = float(beta[ridge_idx])

    # One second of coordinate time for four representative paths.
    classes = []
    for label, b in (("rest identity", 0.0), ("ridge identity", 1 / np.sqrt(2)),
                     ("near-light identity", 0.99), ("light boundary", 1.0),
                     ("spacelike control", 1.2)):
        interval = 1.0 - b**2
        kind = "timelike" if interval > 0 else ("null" if np.isclose(interval, 0.0) else "spacelike")
        classes.append({
            "path": label, "beta": b, "ct_units": 1.0, "x_units": b,
            "interval_c2dtau2": interval, "proper_time_fraction": np.sqrt(interval) if interval >= 0 else np.nan,
            "space_expansion_ara": 2 * b**2,
            "time_connection_ara": 2 * interval,
            "causal_class": kind,
        })
    classification = pd.DataFrame(classes)

    observers = (-0.6, 0.0, 0.8)
    source_paths = (0.0, 0.4, 1 / np.sqrt(2), 0.95, 1.0)
    invariance_rows = []
    for source_beta in source_paths:
        ct = np.array([1.0])
        x = np.array([source_beta])
        native_interval = float(ct[0] ** 2 - x[0] ** 2)
        for observer in observers:
            ctp, xp = lorentz_increment(ct, x, observer)
            minkowski = float(ctp[0] ** 2 - xp[0] ** 2)
            euclidean = float(ctp[0] ** 2 + xp[0] ** 2)
            transformed_beta = float(xp[0] / ctp[0])
            invariance_rows.append({
                "source_beta": source_beta, "observer_beta": observer,
                "transformed_beta": transformed_beta, "native_interval": native_interval,
                "minkowski_interval": minkowski, "minkowski_error": minkowski - native_interval,
                "euclidean_interval": euclidean,
            })
    invariance = pd.DataFrame(invariance_rows)

    boundary_rows = []
    for signal_label, signal_beta in (("false 0.8c boundary", 0.8), ("light c boundary", 1.0),
                                      ("false 1.2c boundary", 1.2)):
        for observer in observers:
            transformed = velocity_transform(signal_beta, observer)
            boundary_rows.append({
                "candidate_boundary": signal_label, "native_speed_over_c": signal_beta,
                "observer_beta": observer, "observed_speed_over_c": transformed,
                "change_from_native": transformed - signal_beta,
            })
    boundary = pd.DataFrame(boundary_rows)

    linear_control = pd.DataFrame({
        "beta": beta,
        "true_proper_time_sq": proper_fraction_sq,
        "linear_candidate": 1.0 - beta,
    })
    linear_control["absolute_error"] = np.abs(linear_control.linear_candidate - linear_control.true_proper_time_sq)

    # Cone cross-sections in natural ct units for the visual reading.
    t = np.linspace(0.0, 2.0, 81)
    cross_sections = pd.DataFrame({
        "ct_units": t,
        "boundary_radius_ct_units": t,
        "boundary_area_units": 4.0 * np.pi * t**2,
        "causal_ball_volume_units": 4.0 * np.pi * t**3 / 3.0,
        "accumulated_cone_4volume_units": np.pi * t**4 / 3.0,
    })

    tests = {
        "closure_max_error": float(np.max(np.abs(sweep.closure - 2.0))),
        "ridge_beta_numeric": ridge_beta,
        "ridge_beta_exact": float(1 / np.sqrt(2)),
        "ridge_beta_error": abs(ridge_beta - 1 / np.sqrt(2)),
        "minkowski_invariance_max_error": float(np.max(np.abs(invariance.minkowski_error))),
        "light_boundary_max_change": float(boundary[boundary.candidate_boundary.eq("light c boundary")].change_from_native.abs().max()),
        "false_boundary_min_change": float(boundary[~boundary.candidate_boundary.eq("light c boundary")].change_from_native.abs().replace(0, np.nan).min()),
        "euclidean_spread_for_same_source": float(invariance.groupby("source_beta").euclidean_interval.agg(lambda s: s.max() - s.min()).max()),
        "linear_control_max_error": float(linear_control.absolute_error.max()),
    }
    tests["all_exact_tests_pass"] = bool(
        tests["closure_max_error"] < 1e-12
        and tests["ridge_beta_error"] <= 1.1e-4
        and tests["minkowski_invariance_max_error"] < 1e-12
        and tests["light_boundary_max_change"] < 1e-12
        and tests["false_boundary_min_change"] > 1e-3
        and tests["euclidean_spread_for_same_source"] > 0.1
        and tests["linear_control_max_error"] > 0.1
    )
    result = {
        "test": "T460",
        "test_type": "exact relativity crosswalk; no empirical observations",
        "result": tests,
        "exact_crosswalk": "S_E=2(v/c)^2; T_C=2(dτ/dt)^2; S_E+T_C=2",
        "physics_anchor": "c defines the null boundary; timelike identities accumulate positive proper time inside it",
        "conditional_ara_reading": "Time as causal/identity-connected interior; Space as expanding light-front boundary; c as interface",
        "claim_boundary": "Does not establish an ontological Time field, cosmological Space parent, or physical superluminal singularity flip.",
    }
    for filename, frame in {
        "T460_ARA_SWEEP.csv": sweep,
        "T460_CAUSAL_CLASSES.csv": classification,
        "T460_LORENTZ_INVARIANCE.csv": invariance,
        "T460_BOUNDARY_CONTROLS.csv": boundary,
        "T460_LINEAR_CONTROL.csv": linear_control,
        "T460_CONE_CROSS_SECTIONS.csv": cross_sections,
    }.items():
        frame.to_csv(RESULTS / filename, index=False)
    (RESULTS / "T460_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
