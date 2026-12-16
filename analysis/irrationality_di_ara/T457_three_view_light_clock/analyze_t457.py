"""Run the frozen T457 three-view light-clock calibration."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
C = 299_792_458.0
L = 1.0
HALF_TAU_S = L / C


def frame_row(name: str, beta: float) -> dict[str, float | str]:
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    eta = np.arctanh(beta)
    x_parent = 2.0 * beta**2
    x_child = 2.0 / gamma**2
    angle = np.degrees(np.arccos(np.clip(x_parent - 1.0, -1.0, 1.0)))
    return {
        "perception": name,
        "beta": beta,
        "gamma": gamma,
        "rapidity": eta,
        "half_traversal_ns": HALF_TAU_S * gamma * 1e9,
        "parent_tick_ns": 2.0 * HALF_TAU_S * gamma * 1e9,
        "x_parent": x_parent,
        "x_child": x_child,
        "ara_sum": x_parent + x_child,
        "branch_angle_deg": angle,
    }


def metric(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    error = predicted - actual
    return {
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "bias": float(np.mean(error)),
        "max_abs_error": float(np.max(np.abs(error))),
        "correlation": float(np.corrcoef(actual, predicted)[0, 1]),
    }


def constant_calibration() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    frames = pd.DataFrame(
        [
            frame_row("Clock frame", 0.0),
            frame_row("Observer 1", 0.6),
            frame_row("Observer 2", 0.8),
        ]
    )

    branches: list[dict] = []
    for row in frames.itertuples(index=False):
        transverse = 1.0 / row.gamma
        for child, sign in (("Child A: mirror 0 to 1", 1.0), ("Child B: mirror 1 to 0", -1.0)):
            branches.append(
                {
                    "perception": row.perception,
                    "child": child,
                    "branch": f"{row.perception} — {child.split(':')[0]}",
                    "parallel_fraction_c": row.beta,
                    "transverse_fraction_c": sign * transverse,
                    "speed_fraction_c": np.hypot(row.beta, transverse),
                    "parent_parallel_fraction_c": row.beta,
                    "child_opposition_fraction_c": transverse,
                }
            )
    branches_frame = pd.DataFrame(branches)

    events: list[dict] = []
    n_half = 240
    for row in frames.itertuples(index=False):
        for event in range(n_half + 1):
            child_just_completed = "start" if event == 0 else ("Child A" if event % 2 else "Child B")
            events.append(
                {
                    "perception": row.perception,
                    "event": event,
                    "parent_tick": event / 2.0,
                    "mirror": event % 2,
                    "child_just_completed": child_just_completed,
                    "proper_elapsed_ns": event * HALF_TAU_S * 1e9,
                    "elapsed_ns": event * HALF_TAU_S * row.gamma * 1e9,
                    "ct_metres": event * L * row.gamma,
                    "x_metres": event * L * row.beta * row.gamma,
                    "y_metres": float(event % 2) * L,
                }
            )
    events_frame = pd.DataFrame(events)
    parent_ticks = events_frame[events_frame.event.mod(2).eq(0)].copy()
    parent_ticks["parent_tick"] = (parent_ticks.event // 2).astype(int)
    return frames, branches_frame, events_frame, parent_ticks


def dynamic_extension() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    n_half = 720
    half_index = np.arange(n_half)
    eta_1 = (
        0.25
        + 0.55 * np.sin(2.0 * np.pi * half_index / 240.0)
        + 0.18 * np.sin(2.0 * np.pi * half_index / 80.0 + 0.7)
    )
    delta_eta = 0.32
    eta_2 = eta_1 + delta_eta
    beta_1 = np.tanh(eta_1)
    beta_2 = np.tanh(eta_2)
    gamma_1 = np.cosh(eta_1)
    gamma_2 = np.cosh(eta_2)
    x_parent_1 = 2.0 * beta_1**2
    x_parent_2 = 2.0 * beta_2**2
    x_child_1 = 2.0 / gamma_1**2
    x_child_2 = 2.0 / gamma_2**2

    dynamic = pd.DataFrame(
        {
            "half_index": half_index,
            "parent_tick": half_index / 2.0,
            "child": np.where(half_index % 2 == 0, "Child A", "Child B"),
            "macro_cycle": (half_index // 240 + 1).astype(int),
            "eta_clock_observer1": eta_1,
            "eta_clock_observer2": eta_2,
            "eta_observer1_observer2": delta_eta,
            "beta_observer1": beta_1,
            "beta_observer2": beta_2,
            "gamma_observer1": gamma_1,
            "gamma_observer2": gamma_2,
            "x_parent_observer1": x_parent_1,
            "x_child_observer1": x_child_1,
            "x_parent_observer2": x_parent_2,
            "x_child_observer2": x_child_2,
            "ara_sum_observer1": x_parent_1 + x_child_1,
            "ara_sum_observer2": x_parent_2 + x_child_2,
        }
    )

    # Integrate one clock-proper half traversal at a time in both observer cuts.
    dct_1 = L * gamma_1
    dx_1 = L * np.sinh(eta_1)
    dct_2 = L * gamma_2
    dx_2 = L * np.sinh(eta_2)
    event_index = np.arange(n_half + 1)
    ct_1 = np.r_[0.0, np.cumsum(dct_1)]
    x_1 = np.r_[0.0, np.cumsum(dx_1)]
    ct_2 = np.r_[0.0, np.cumsum(dct_2)]
    x_2 = np.r_[0.0, np.cumsum(dx_2)]
    proper_ct = event_index * L

    cosh_delta = np.cosh(delta_eta)
    sinh_delta = np.sinh(delta_eta)
    ct_2_reconstructed = cosh_delta * ct_1 + sinh_delta * x_1
    x_2_reconstructed = sinh_delta * ct_1 + cosh_delta * x_1

    dynamic_events = pd.DataFrame(
        {
            "event": event_index,
            "parent_tick": event_index / 2.0,
            "proper_elapsed_ns": proper_ct / C * 1e9,
            "observer1_elapsed_ns": ct_1 / C * 1e9,
            "observer2_elapsed_ns": ct_2 / C * 1e9,
            "observer1_ct_metres": ct_1,
            "observer1_x_metres": x_1,
            "observer2_ct_metres": ct_2,
            "observer2_x_metres": x_2,
            "observer2_ct_reconstructed_metres": ct_2_reconstructed,
            "observer2_x_reconstructed_metres": x_2_reconstructed,
            "ct_reconstruction_error_metres": ct_2_reconstructed - ct_2,
            "x_reconstruction_error_metres": x_2_reconstructed - x_2,
        }
    )

    rng = np.random.default_rng(457)
    shuffled_eta_1 = eta_1[rng.permutation(n_half)]
    predictions = {
        "Live signed relation": np.cosh(eta_1 + delta_eta),
        "Chronology shuffled": np.cosh(shuffled_eta_1 + delta_eta),
        "Wrong lineage: delta eta = 0": np.cosh(eta_1),
        "Orientation removed": np.cosh(np.abs(eta_1) + delta_eta),
    }
    control_rows: list[dict] = []
    parity_rows: list[dict] = []
    for control, predicted in predictions.items():
        scores = metric(gamma_2, predicted)
        control_rows.append({"control": control, "n": n_half, **scores})
        for idx in range(0, n_half, 2):
            parity_rows.append(
                {
                    "half_index": idx,
                    "control": control,
                    "actual_gamma_observer2": gamma_2[idx],
                    "predicted_gamma_observer2": predicted[idx],
                    "absolute_error": abs(predicted[idx] - gamma_2[idx]),
                }
            )
    return dynamic, dynamic_events, pd.DataFrame(control_rows), pd.DataFrame(parity_rows)


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    frames, branches, events, parent_ticks = constant_calibration()
    dynamic, dynamic_events, controls, parity = dynamic_extension()

    frames.to_csv(RESULTS / "T457_CONSTANT_FRAMES.csv", index=False)
    branches.to_csv(RESULTS / "T457_BRANCH_VECTORS.csv", index=False)
    events.to_csv(RESULTS / "T457_CONSTANT_EVENTS.csv", index=False)
    parent_ticks.to_csv(RESULTS / "T457_PARENT_TICKS.csv", index=False)
    dynamic.to_csv(RESULTS / "T457_DYNAMIC_HALF_TRAVERSALS.csv", index=False)
    dynamic_events.to_csv(RESULTS / "T457_DYNAMIC_EVENTS.csv", index=False)
    controls.to_csv(RESULTS / "T457_CONTROL_METRICS.csv", index=False)
    parity.to_csv(RESULTS / "T457_CONTROL_PARITY.csv", index=False)

    observer_1 = frames.loc[frames.perception.eq("Observer 1")].iloc[0]
    observer_2 = frames.loc[frames.perception.eq("Observer 2")].iloc[0]
    delta_eta = float(observer_2.rapidity - observer_1.rapidity)
    result = {
        "test": "T457",
        "test_type": "exact analytical calibration plus synthetic dynamic extension",
        "empirical_observations": 0,
        "mirror_separation_metres": L,
        "speed_of_light_metres_per_second": C,
        "proper_half_traversal_ns": HALF_TAU_S * 1e9,
        "constant_half_traversals": 240,
        "constant_parent_ticks": 120,
        "dynamic_half_traversals": 720,
        "observer_delta_rapidity": delta_eta,
        "observer_relative_beta": float(np.tanh(delta_eta)),
        "observer_relative_gamma": float(np.cosh(delta_eta)),
        "max_constant_ara_closure_error": float(np.max(np.abs(frames.ara_sum - 2.0))),
        "max_branch_speed_error": float(np.max(np.abs(branches.speed_fraction_c - 1.0))),
        "max_dynamic_ara_closure_error": float(
            max(
                np.max(np.abs(dynamic.ara_sum_observer1 - 2.0)),
                np.max(np.abs(dynamic.ara_sum_observer2 - 2.0)),
            )
        ),
        "max_dynamic_ct_reconstruction_error_metres": float(np.max(np.abs(dynamic_events.ct_reconstruction_error_metres))),
        "max_dynamic_x_reconstruction_error_metres": float(np.max(np.abs(dynamic_events.x_reconstruction_error_metres))),
        "live_gamma_prediction_mae": float(controls.loc[controls.control.eq("Live signed relation"), "mae"].iloc[0]),
        "shuffled_gamma_prediction_mae": float(controls.loc[controls.control.eq("Chronology shuffled"), "mae"].iloc[0]),
        "wrong_lineage_gamma_prediction_mae": float(controls.loc[controls.control.str.startswith("Wrong lineage"), "mae"].iloc[0]),
        "unsigned_gamma_prediction_mae": float(controls.loc[controls.control.eq("Orientation removed"), "mae"].iloc[0]),
        "interpretation": (
            "Exact ARA/light-clock and three-view Lorentz closure confirmed for the declared construction; "
            "the dynamic wave remains synthetic and is not empirical evidence for a universal time coordinate."
        ),
    }
    (RESULTS / "T457_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

