from __future__ import annotations

import csv
import itertools
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
RESULTS = ROOT / "results"
VENDOR = ROOT / "vendor"
RESULTS.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(VENDOR))
from galvani import MPRfile  # noqa: E402


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def finite(value: float | None) -> bool:
    return value is not None and math.isfinite(float(value))


def mean_available(values: list[float]) -> float:
    usable = [float(v) for v in values if finite(v)]
    return float(np.mean(usable)) if usable else math.nan


def gmean_available(values: list[float]) -> float:
    usable = [max(float(v), 1e-12) for v in values if finite(v)]
    return float(math.exp(np.mean(np.log(usable)))) if usable else math.nan


def parse_fcd(path: Path) -> tuple[list[str], np.ndarray]:
    lines = path.read_text(encoding="latin1").splitlines()
    end = next(i for i, line in enumerate(lines) if line.startswith("End Comments"))
    header = [x.strip() for x in lines[end - 1].split("\t")]
    rows = []
    for line in lines[end + 1 :]:
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) != len(header):
            continue
        rows.append([float(x) for x in parts])
    return header, np.asarray(rows, dtype=float)


def col(header: list[str], data: np.ndarray, name: str) -> np.ndarray:
    return data[:, header.index(name)]


def branch_mean_curve(current: np.ndarray, voltage: np.ndarray, grid: np.ndarray) -> np.ndarray:
    peak = int(np.nanargmax(current))
    up_i, up_v = current[: peak + 1], voltage[: peak + 1]
    down_i, down_v = current[peak:], voltage[peak:]
    up_order = np.argsort(up_i)
    down_order = np.argsort(down_i)
    up = np.interp(grid, up_i[up_order], up_v[up_order])
    down = np.interp(grid, down_i[down_order], down_v[down_order])
    return 0.5 * (up + down)


def parse_polarization(path: Path) -> dict:
    header, data = parse_fcd(path)
    current = col(header, data, "I (A)")
    voltage = col(header, data, "E_Avg (V)")
    grid = np.linspace(0.0, 110.0, 111)
    mean_curve = branch_mean_curve(current, voltage, grid)
    targets = branch_mean_curve(current, voltage, np.asarray([10.0, 30.0, 80.0]))
    peak = int(np.nanargmax(current))
    direction = np.asarray(["ascending" if i <= peak else "descending" for i in range(len(current))])
    return {
        "rows": int(len(data)),
        "current": current,
        "voltage": voltage,
        "direction": direction,
        "grid": grid,
        "mean_curve": mean_curve,
        "v10": float(targets[0]),
        "v30": float(targets[1]),
        "v80": float(targets[2]),
    }


def parse_eis_fcd(path: Path) -> dict:
    header, data = parse_fcd(path)
    freq = col(header, data, "Z_Freq (Hz)")
    real = col(header, data, "Z_Real (Ohm)")
    imag = col(header, data, "Z_Imag (Ohm)")
    lf_idx = int(np.nanargmax(real))
    hf_idx = int(np.nanargmax(freq))
    return {
        "rows": int(len(data)),
        "frequency": freq,
        "real": real,
        "imag": imag,
        "lf_r": float(real[lf_idx]),
        "lf_freq": float(freq[lf_idx]),
        "hf_r": float(real[hf_idx]),
        "arc_span": float(real[lf_idx] - real[hf_idx]),
    }


def last_cycle_data(path: Path) -> np.ndarray:
    mpr = MPRfile(str(path))
    data = mpr.data
    cycles = data["cycle number"]
    return data[cycles == np.nanmax(cycles)]


def parse_cv(path: Path) -> dict:
    data = last_cycle_data(path)
    voltage = np.asarray(data["Ewe/V"], dtype=float)
    current_ma = np.asarray(data["<I>/mA"], dtype=float)
    peak = int(np.nanargmax(voltage))
    up_v, up_i = voltage[: peak + 1], current_ma[: peak + 1]
    down_v, down_i = voltage[peak:], current_ma[peak:]
    grid = np.linspace(0.05, 0.40, 351)
    up_order = np.argsort(up_v)
    down_order = np.argsort(down_v)
    i_up = np.interp(grid, up_v[up_order], up_i[up_order])
    i_down = np.interp(grid, down_v[down_order], down_i[down_order])
    area_proxy = float(np.trapezoid(np.maximum(i_up - i_down, 0.0), grid))
    return {
        "rows": int(len(data)),
        "voltage": voltage,
        "current_density": current_ma / 50.0,
        "direction": np.asarray(["ascending" if i <= peak else "descending" for i in range(len(data))]),
        "area_proxy": area_proxy,
    }


def parse_lsv(path: Path) -> dict:
    data = last_cycle_data(path)
    voltage = np.asarray(data["Ewe/V"], dtype=float)
    current_density = np.asarray(data["<I>/mA"], dtype=float) / 50.0
    mask = (voltage >= 0.35) & (voltage <= 0.45)
    crossover = float(np.nanmedian(current_density[mask]))
    return {
        "rows": int(len(data)),
        "voltage": voltage,
        "current_density": current_density,
        "crossover": crossover,
    }


def state_file_names(cycle: int, suffix: str) -> dict[str, str]:
    if cycle == 0:
        return {
            "polarization": "Polarizacijska BoL.fcd",
            "eis": "EIS BoL 30A.fcd",
            "cv": "CV BoL_01.mpr",
            "lsv": "LSV BoL_01.mpr",
        }
    tag = f"{cycle}{suffix}"
    return {
        "polarization": f"Polarizacijska {tag}.fcd",
        "eis": f"EIS {tag} 30A.fcd",
        "cv": f"CV {tag}_01.mpr",
        "lsv": f"LSV {tag}_01.mpr",
    }


INTERVENTIONS = [
    (2500, "natural convection", "9 h"),
    (5000, "natural convection", "60 h"),
    (7500, "forced convection", "12 h"),
    (10000, "forced convection", "12 h"),
    (12500, "without R", "12 h"),
    (15000, "without R", "60 h"),
    (17500, "without N2", "12 h"),
    (20000, "without N2", "60 h"),
]


def build_state_definitions() -> list[dict]:
    states = [
        {
            "state_id": "bol",
            "state_label": "BoL",
            "cycle": 0,
            "phase": "beginning of life",
            "suffix": "",
            "shutdown": "none",
            "soak": "none",
            "is_primary": True,
        }
    ]
    for cycle, shutdown, soak in INTERVENTIONS:
        states.append(
            {
                "state_id": f"c{cycle}_pre",
                "state_label": f"{cycle} pre",
                "cycle": cycle,
                "phase": "pre-recovery",
                "suffix": "",
                "shutdown": shutdown,
                "soak": soak,
                "is_primary": True,
            }
        )
        states.append(
            {
                "state_id": f"c{cycle}_post",
                "state_label": f"{cycle} post",
                "cycle": cycle,
                "phase": "post-recovery",
                "suffix": "_a",
                "shutdown": shutdown,
                "soak": soak,
                "is_primary": True,
            }
        )
        if cycle in (10000, 15000):
            states.append(
                {
                    "state_id": f"c{cycle}_extra",
                    "state_label": f"{cycle} extra",
                    "cycle": cycle,
                    "phase": "additional recovery",
                    "suffix": "_b",
                    "shutdown": shutdown,
                    "soak": "91 h additional" if cycle == 10000 else "6 weeks additional",
                    "is_primary": False,
                }
            )
    for order, state in enumerate(states):
        state["state_order"] = order
        state["files"] = state_file_names(state["cycle"], state["suffix"])
    return states


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    def ranks(v: np.ndarray) -> np.ndarray:
        order = np.argsort(v, kind="mergesort")
        result = np.empty(len(v), dtype=float)
        i = 0
        while i < len(v):
            j = i + 1
            while j < len(v) and v[order[j]] == v[order[i]]:
                j += 1
            result[order[i:j]] = 0.5 * (i + j - 1) + 1.0
            i = j
        return result

    if len(x) < 3 or np.nanstd(x) == 0 or np.nanstd(y) == 0:
        return math.nan
    return float(np.corrcoef(ranks(np.asarray(x)), ranks(np.asarray(y)))[0, 1])


def signed_area(points: np.ndarray) -> float:
    if len(points) < 2:
        return 0.0
    return float(0.5 * np.sum(points[:-1, 0] * points[1:, 1] - points[1:, 0] * points[:-1, 1]))


def parse_ascii_eis(path: Path) -> dict:
    frequency, magnitude, phase = [], [], []
    for line in path.read_text(encoding="latin1").splitlines():
        parts = line.split()
        if len(parts) < 4 or not parts[0].isdigit():
            continue
        try:
            frequency.append(float(parts[1]))
            magnitude.append(float(parts[2]))
            phase.append(float(parts[3]))
        except ValueError:
            continue
    freq = np.asarray(frequency, dtype=float)
    mag = np.asarray(magnitude, dtype=float)
    ph = np.deg2rad(np.asarray(phase, dtype=float))
    real = mag * np.cos(ph)
    imag = mag * np.sin(ph)
    # Spatial CDDM channels can be recorded with the AC-current polarity
    # reversed (phase displaced by approximately 180 degrees).  Orient every
    # spectrum onto the physically positive real-resistance half-plane before
    # extracting intercepts; ordinary cell spectra are already positive.
    polarity_flipped = bool(np.nanmedian(real) < 0.0)
    if polarity_flipped:
        real = -real
        imag = -imag
    order = np.argsort(freq)[::-1]
    freq, real, imag = freq[order], real[order], imag[order]
    lf_idx = int(np.nanargmax(real))
    hf_idx = int(np.nanargmax(freq))
    return {
        "frequency": freq,
        "real": real,
        "imag": imag,
        "lf_r": float(real[lf_idx]),
        "hf_r": float(real[hf_idx]),
        "arc_span": float(real[lf_idx] - real[hf_idx]),
        "rows": int(len(freq)),
        "polarity_flipped": int(polarity_flipped),
    }


def main() -> None:
    state_defs = build_state_definitions()
    states: list[dict] = []
    parsed: dict[str, dict] = {}
    quality_rows: list[dict] = []

    for state in state_defs:
        diagnostics: dict[str, dict | None] = {}
        for diagnostic, filename in state["files"].items():
            path = SOURCE / filename
            result = None
            if path.exists():
                if diagnostic == "polarization":
                    result = parse_polarization(path)
                elif diagnostic == "eis":
                    result = parse_eis_fcd(path)
                elif diagnostic == "cv":
                    result = parse_cv(path)
                elif diagnostic == "lsv":
                    result = parse_lsv(path)
            diagnostics[diagnostic] = result
            quality_rows.append(
                {
                    "source": "development",
                    "state_id": state["state_id"],
                    "state_label": state["state_label"],
                    "diagnostic": diagnostic,
                    "file": filename,
                    "present": int(path.exists()),
                    "rows": result["rows"] if result else 0,
                    "missing_values": 0 if result else "not available",
                }
            )
        parsed[state["state_id"]] = diagnostics
        pol = diagnostics["polarization"]
        eis = diagnostics["eis"]
        cv = diagnostics["cv"]
        lsv = diagnostics["lsv"]
        states.append(
            {
                **{k: v for k, v in state.items() if k != "files"},
                "v10_v": pol["v10"] if pol else math.nan,
                "v30_v": pol["v30"] if pol else math.nan,
                "v80_v": pol["v80"] if pol else math.nan,
                "lf_r_ohm": eis["lf_r"] if eis else math.nan,
                "hf_r_ohm": eis["hf_r"] if eis else math.nan,
                "eis_span_ohm": eis["arc_span"] if eis else math.nan,
                "lf_frequency_hz": eis["lf_freq"] if eis else math.nan,
                "cv_area_proxy": cv["area_proxy"] if cv else math.nan,
                "lsv_crossover_ma_cm2": lsv["crossover"] if lsv else math.nan,
                "available_diagnostics": sum(x is not None for x in diagnostics.values()),
            }
        )

    bol_pol = parsed["bol"]["polarization"]
    assert bol_pol is not None
    bol_grid = bol_pol["grid"]
    bol_curve = bol_pol["mean_curve"]
    bol_range = float(np.ptp(bol_curve))
    by_id = {row["state_id"]: row for row in states}
    bol = by_id["bol"]

    for row in states:
        pol = parsed[row["state_id"]]["polarization"]
        if pol is None:
            coherence = math.nan
        else:
            state_curve = np.interp(bol_grid, pol["grid"], pol["mean_curve"])
            rmse = float(np.sqrt(np.mean((state_curve - bol_curve) ** 2)))
            coherence = float(np.clip(1.0 - rmse / bol_range, 0.0, 1.0))
        row["polarization_rmse_v"] = rmse if pol is not None else math.nan
        row["i_coherence_fraction"] = coherence
        row["p_performance_fraction"] = float(np.clip(row["v80_v"] / bol["v80_v"], 0.0, 1.1))
        row["e_ecsa_fraction"] = (
            float(np.clip(row["cv_area_proxy"] / bol["cv_area_proxy"], 0.0, 1.1))
            if finite(row["cv_area_proxy"])
            else math.nan
        )
        row["z_inverse_resistance_fraction"] = float(
            np.clip(bol["lf_r_ohm"] / row["lf_r_ohm"], 0.0, 1.1)
        )
        row["q_connection_integrity_fraction"] = gmean_available(
            [row["e_ecsa_fraction"], row["z_inverse_resistance_fraction"]]
        )
        components = [
            row["p_performance_fraction"],
            row["e_ecsa_fraction"],
            row["z_inverse_resistance_fraction"],
            row["i_coherence_fraction"],
        ]
        row["connection_component_count"] = sum(finite(v) for v in components)
        row["c_a_unclipped"] = 2.0 * gmean_available(components)
        row["c_a_connection"] = float(np.clip(row["c_a_unclipped"], 0.0, 2.0))
        row["t_b_inferred"] = 2.0 - row["c_a_connection"]

    cumulative = 0.0
    history_vectors: list[np.ndarray] = []
    for row in states:
        vector = np.asarray(
            [
                row["p_performance_fraction"],
                row["q_connection_integrity_fraction"],
                row["i_coherence_fraction"],
            ],
            dtype=float,
        )
        history_vectors.append(vector)
        if len(history_vectors) > 1:
            cumulative += float(np.linalg.norm(history_vectors[-1] - history_vectors[-2]))
        displacement = float(np.linalg.norm(vector - history_vectors[0]))
        row["history_path_s"] = cumulative
        row["history_displacement_d"] = displacement
        row["rab_hist"] = cumulative - displacement
        local = history_vectors[-4:]
        local_path = sum(float(np.linalg.norm(local[i] - local[i - 1])) for i in range(1, len(local)))
        local_disp = float(np.linalg.norm(local[-1] - local[0])) if len(local) > 1 else 0.0
        row["rab_local4"] = local_path - local_disp

    rab_scale = float(np.nanmax([row["rab_hist"] for row in states])) or 1.0
    for row in states:
        row["rab_hist_display_02"] = 2.0 * row["rab_hist"] / rab_scale

    component_fields = {
        "P": "p_performance_fraction",
        "E": "e_ecsa_fraction",
        "Z": "z_inverse_resistance_fraction",
        "I": "i_coherence_fraction",
    }
    flow_rows: list[dict] = []
    previous_post = by_id["bol"]
    for cycle, shutdown, soak in INTERVENTIONS:
        pre = by_id[f"c{cycle}_pre"]
        post = by_id[f"c{cycle}_post"]
        details: dict[str, dict] = {}
        for label, field in component_fields.items():
            a, b, c = previous_post[field], pre[field], post[field]
            if not (finite(a) and finite(b) and finite(c)):
                details[label] = {"loss": math.nan, "support": math.nan, "degradation": math.nan, "damage": math.nan, "excess": math.nan}
                continue
            loss = max(a - b, 0.0)
            support = max(c - b, 0.0)
            details[label] = {
                "loss": loss,
                "support": support,
                "degradation": min(loss, support),
                "damage": max(a - c, 0.0),
                "excess": max(c - a, 0.0),
            }
        repair = 0.5 * mean_available([details["E"]["support"], details["Z"]["support"]])
        replenishment = 0.5 * mean_available([details["P"]["support"], details["I"]["support"]])
        degradation = mean_available([details[k]["degradation"] for k in details])
        damage = mean_available([details[k]["damage"] for k in details])
        row = {
            "cycle": cycle,
            "child_label": f"{cycle // 2500}",
            "shutdown": shutdown,
            "soak": soak,
            "previous_state": previous_post["state_label"],
            "pre_state": pre["state_label"],
            "post_state": post["state_label"],
            "repair": repair,
            "replenishment": replenishment,
            "degradation": degradation,
            "damage": damage,
            "j_in": repair + replenishment,
            "j_out": degradation + damage,
            "b_rrdd": (repair + replenishment) - (degradation + damage),
            "stress_delta_c_a": pre["c_a_connection"] - previous_post["c_a_connection"],
            "recovery_delta_c_a": post["c_a_connection"] - pre["c_a_connection"],
            "persistent_delta_c_a": post["c_a_connection"] - previous_post["c_a_connection"],
            "pre_c_a": pre["c_a_connection"],
            "post_c_a": post["c_a_connection"],
            "pre_q_c": 2.0 * pre["q_connection_integrity_fraction"],
            "post_q_c": 2.0 * post["q_connection_integrity_fraction"],
            "pre_i_c": 2.0 * pre["i_coherence_fraction"],
            "post_i_c": 2.0 * post["i_coherence_fraction"],
            "available_flow_components": sum(
                finite(details[k]["support"]) for k in details
            ),
        }
        for label, detail in details.items():
            for key, value in detail.items():
                row[f"{label.lower()}_{key}"] = value
        flow_rows.append(row)
        previous_post = post

    for i, row in enumerate(flow_rows):
        row["next_recovered_delta_c_a"] = (
            flow_rows[i + 1]["post_c_a"] - row["post_c_a"] if i + 1 < len(flow_rows) else math.nan
        )

    extra_rows: list[dict] = []
    for cycle in (10000, 15000):
        post = by_id[f"c{cycle}_post"]
        extra = by_id[f"c{cycle}_extra"]
        extra_rows.append(
            {
                "cycle": cycle,
                "from_state": post["state_label"],
                "to_state": extra["state_label"],
                "soak": extra["soak"],
                "delta_c_a": extra["c_a_connection"] - post["c_a_connection"],
                "delta_q_c": 2.0 * (extra["q_connection_integrity_fraction"] - post["q_connection_integrity_fraction"]),
                "delta_i_c": 2.0 * (extra["i_coherence_fraction"] - post["i_coherence_fraction"]),
                "delta_v80_v": extra["v80_v"] - post["v80_v"],
            }
        )

    flow_points = np.asarray([[row["j_out"], row["j_in"]] for row in flow_rows], dtype=float)
    observed_area = signed_area(flow_points)
    permutation_areas = np.asarray(
        [signed_area(flow_points[list(order)]) for order in itertools.permutations(range(len(flow_rows)))],
        dtype=float,
    )
    area_p = float((1 + np.sum(np.abs(permutation_areas) >= abs(observed_area))) / (len(permutation_areas) + 1))
    hist, edges = np.histogram(permutation_areas, bins=36)
    null_rows = [
        {
            "area_midpoint": float(0.5 * (edges[i] + edges[i + 1])),
            "count": int(hist[i]),
            "series": "child-order permutations",
        }
        for i in range(len(hist))
    ]
    null_rows.extend(
        [
            {"area_midpoint": observed_area, "count": 0, "series": "observed chronology"},
            {"area_midpoint": observed_area, "count": int(max(hist)), "series": "observed chronology"},
            {"area_midpoint": -observed_area, "count": 0, "series": "reversed chronology"},
            {"area_midpoint": -observed_area, "count": int(max(hist)), "series": "reversed chronology"},
        ]
    )

    # Frozen missing-channel sensitivity: remove the entire incomplete 7,500-cycle
    # child from the directional path, and bracket its post-recovery C_A using
    # transparent neighbouring CV values.  The primary result is never replaced.
    complete_flow_rows = [row for row in flow_rows if row["cycle"] != 7500]
    complete_flow_points = np.asarray(
        [[row["j_out"], row["j_in"]] for row in complete_flow_rows], dtype=float
    )
    complete_area = signed_area(complete_flow_points)
    complete_area_null = np.asarray(
        [
            signed_area(complete_flow_points[list(order)])
            for order in itertools.permutations(range(len(complete_flow_rows)))
        ],
        dtype=float,
    )
    complete_area_p = float(
        (1 + np.sum(np.abs(complete_area_null) >= abs(complete_area)))
        / (len(complete_area_null) + 1)
    )
    complete_states = [row for row in states if row["state_id"] != "c7500_post"]
    complete_vectors = np.asarray(
        [
            [
                row["p_performance_fraction"],
                row["q_connection_integrity_fraction"],
                row["i_coherence_fraction"],
            ]
            for row in complete_states
        ],
        dtype=float,
    )
    complete_path = float(np.sum(np.linalg.norm(np.diff(complete_vectors, axis=0), axis=1)))
    complete_displacement = float(np.linalg.norm(complete_vectors[-1] - complete_vectors[0]))
    sensitivity_rows = [
        {
            "analysis": "primary available-channel geometry",
            "flow_children": len(flow_rows),
            "open_path_area": observed_area,
            "area_two_sided_p": area_p,
            "terminal_rab_hist": states[-1]["rab_hist"],
            "c7500_post_c_a": by_id["c7500_post"]["c_a_connection"],
            "c7500_recovery_delta_c_a": by_id["c7500_post"]["c_a_connection"] - by_id["c7500_pre"]["c_a_connection"],
        },
        {
            "analysis": "exclude incomplete 7500 child/state",
            "flow_children": len(complete_flow_rows),
            "open_path_area": complete_area,
            "area_two_sided_p": complete_area_p,
            "terminal_rab_hist": complete_path - complete_displacement,
            "c7500_post_c_a": math.nan,
            "c7500_recovery_delta_c_a": math.nan,
        },
    ]
    c7500_post = by_id["c7500_post"]
    c7500_pre = by_id["c7500_pre"]
    cv_candidates = {
        "CV carry-forward from 7500 pre": c7500_pre["e_ecsa_fraction"],
        "CV interpolation to 10000 pre": mean_available(
            [c7500_pre["e_ecsa_fraction"], by_id["c10000_pre"]["e_ecsa_fraction"]]
        ),
        "CV local observed median": float(
            np.nanmedian(
                [
                    c7500_pre["e_ecsa_fraction"],
                    by_id["c10000_pre"]["e_ecsa_fraction"],
                    by_id["c10000_post"]["e_ecsa_fraction"],
                ]
            )
        ),
    }
    for label, e_value in cv_candidates.items():
        imputed_c_a = float(
            np.clip(
                2.0
                * gmean_available(
                    [
                        c7500_post["p_performance_fraction"],
                        e_value,
                        c7500_post["z_inverse_resistance_fraction"],
                        c7500_post["i_coherence_fraction"],
                    ]
                ),
                0.0,
                2.0,
            )
        )
        sensitivity_rows.append(
            {
                "analysis": label,
                "flow_children": math.nan,
                "open_path_area": math.nan,
                "area_two_sided_p": math.nan,
                "terminal_rab_hist": math.nan,
                "c7500_post_c_a": imputed_c_a,
                "c7500_recovery_delta_c_a": imputed_c_a - c7500_pre["c_a_connection"],
            }
        )

    x_balance = np.asarray([row["b_rrdd"] for row in flow_rows[:-1]], dtype=float)
    y_next = np.asarray([row["next_recovered_delta_c_a"] for row in flow_rows[:-1]], dtype=float)
    observed_corr = spearman(x_balance, y_next)
    receiver_corrs = np.asarray([spearman(x_balance, y_next[list(order)]) for order in itertools.permutations(range(len(y_next)))])
    corr_p = float((1 + np.sum(np.abs(receiver_corrs) >= abs(observed_corr))) / (len(receiver_corrs) + 1))

    selected = {"bol", "c2500_pre", "c2500_post", "c10000_pre", "c10000_post", "c17500_pre", "c17500_post", "c20000_pre", "c20000_post"}
    pol_curve_rows: list[dict] = []
    eis_curve_rows: list[dict] = []
    cv_curve_rows: list[dict] = []
    lsv_curve_rows: list[dict] = []
    for state in states:
        state_id = state["state_id"]
        if state_id not in selected:
            continue
        label = state["state_label"]
        pol = parsed[state_id]["polarization"]
        eis = parsed[state_id]["eis"]
        cv = parsed[state_id]["cv"]
        lsv = parsed[state_id]["lsv"]
        if pol:
            for i in range(len(pol["current"])):
                pol_curve_rows.append(
                    {
                        "state": label,
                        "current_density_a_cm2": float(pol["current"][i] / 50.0),
                        "voltage_v": float(pol["voltage"][i]),
                        "direction": str(pol["direction"][i]),
                        "series": f"{label} - {pol['direction'][i]}",
                    }
                )
        if eis:
            for i in range(len(eis["frequency"])):
                eis_curve_rows.append(
                    {
                        "state": label,
                        "frequency_hz": float(eis["frequency"][i]),
                        "z_real_mohm": float(1000.0 * eis["real"][i]),
                        "neg_z_imag_mohm": float(-1000.0 * eis["imag"][i]),
                        "series": label,
                    }
                )
        if cv:
            stride = max(1, len(cv["voltage"]) // 240)
            for i in range(0, len(cv["voltage"]), stride):
                cv_curve_rows.append(
                    {
                        "state": label,
                        "voltage_v": float(cv["voltage"][i]),
                        "current_density_ma_cm2": float(cv["current_density"][i]),
                        "direction": str(cv["direction"][i]),
                        "series": f"{label} - {cv['direction'][i]}",
                    }
                )
        if lsv:
            stride = max(1, len(lsv["voltage"]) // 160)
            for i in range(0, len(lsv["voltage"]), stride):
                lsv_curve_rows.append(
                    {
                        "state": label,
                        "voltage_v": float(lsv["voltage"][i]),
                        "current_density_ma_cm2": float(lsv["current_density"][i]),
                        "series": label,
                    }
                )

    connection_long: list[dict] = []
    physical_long: list[dict] = []
    for row in states:
        for series, value in [
            ("Performance P", 2.0 * row["p_performance_fraction"]),
            ("Connection integrity Q_C", 2.0 * row["q_connection_integrity_fraction"]),
            ("Information coherence I_C", 2.0 * row["i_coherence_fraction"]),
            ("Combined Connection C_A", row["c_a_connection"]),
            ("Inferred Time complement T_B", row["t_b_inferred"]),
        ]:
            connection_long.append(
                {
                    "state_order": row["state_order"],
                    "state": row["state_label"],
                    "cycle": row["cycle"],
                    "phase": row["phase"],
                    "value": value,
                    "series": series,
                }
            )
        for series, value, unit in [
            ("High-load voltage at 1.6 A/cm2", row["v80_v"], "V"),
            ("LF resistance", 1000.0 * row["lf_r_ohm"], "mOhm"),
            ("CV active-area proxy", row["cv_area_proxy"], "mA V proxy"),
            ("LSV crossover", row["lsv_crossover_ma_cm2"], "mA/cm2"),
        ]:
            physical_long.append(
                {
                    "state_order": row["state_order"],
                    "state": row["state_label"],
                    "cycle": row["cycle"],
                    "phase": row["phase"],
                    "metric": series,
                    "value": value,
                    "unit": unit,
                    "series": series,
                }
            )

    recovery_plane_rows: list[dict] = []
    flow_long: list[dict] = []
    flow_plane_rows: list[dict] = []
    balance_long: list[dict] = []
    for row in flow_rows:
        for phase, q, i in [
            ("pre", row["pre_q_c"], row["pre_i_c"]),
            ("post", row["post_q_c"], row["post_i_c"]),
        ]:
            recovery_plane_rows.append(
                {
                    "cycle": row["cycle"],
                    "child": row["child_label"],
                    "phase": phase,
                    "q_c": q,
                    "i_c": i,
                    "series": f"child {row['child_label']}",
                }
            )
        for series, field in [("Repair", "repair"), ("Replenishment", "replenishment"), ("Degradation", "degradation"), ("Damage", "damage")]:
            flow_long.append(
                {
                    "cycle": row["cycle"],
                    "child": row["child_label"],
                    "value": row[field],
                    "series": series,
                }
            )
        flow_plane_rows.append(
            {
                "cycle": row["cycle"],
                "child": row["child_label"],
                "j_out": row["j_out"],
                "j_in": row["j_in"],
                "shutdown": row["shutdown"],
                "soak": row["soak"],
                "series": "chronological child path",
            }
        )
        for series, field in [("Support J_in", "j_in"), ("Loss J_out", "j_out"), ("Balance B_RRDD", "b_rrdd")]:
            balance_long.append(
                {
                    "cycle": row["cycle"],
                    "child": row["child_label"],
                    "value": row[field],
                    "series": series,
                }
            )

    history_long: list[dict] = []
    history_plane: list[dict] = []
    for row in states:
        for series, value in [
            ("Cumulative R_AB", row["rab_hist_display_02"]),
            ("Local four-state R_AB", 2.0 * row["rab_local4"] / rab_scale),
            ("Inferred Time complement T_B", row["t_b_inferred"]),
        ]:
            history_long.append(
                {
                    "state_order": row["state_order"],
                    "state": row["state_label"],
                    "value": value,
                    "series": series,
                }
            )
        history_plane.append(
            {
                "state_order": row["state_order"],
                "state": row["state_label"],
                "rab_hist_display_02": row["rab_hist_display_02"],
                "c_a_connection": row["c_a_connection"],
                "phase": row["phase"],
                "series": "chronological state path",
            }
        )

    transfer_root = SOURCE / "transfer_eis" / "EIS"
    transfer_scan_rows: list[dict] = []
    transfer_curves: list[dict] = []
    age_dirs = {0: "BoL", 1150: "1150h", 2300: "2300h"}
    age_scans: dict[int, list[dict]] = {}
    for age, dirname in age_dirs.items():
        candidates = list((transfer_root / dirname).glob("50A_25-2A_ampl_454A_tst/*.txt"))
        scans = [parse_ascii_eis(path) for path in sorted(candidates)]
        age_scans[age] = scans
        for path, scan in zip(sorted(candidates), scans):
            transfer_scan_rows.append(
                {
                    "source": "whole-stack EIS",
                    "age_h": age,
                    "scan": path.stem,
                    "cell": "stack",
                    "rows": scan["rows"],
                    "lf_r_ohm": scan["lf_r"],
                    "hf_r_ohm": scan["hf_r"],
                    "arc_span_ohm": scan["arc_span"],
                    "polarity_flipped": scan["polarity_flipped"],
                }
            )
        if scans:
            n = min(len(scan["frequency"]) for scan in scans)
            freq = np.nanmedian(np.asarray([scan["frequency"][:n] for scan in scans]), axis=0)
            real = np.nanmedian(np.asarray([scan["real"][:n] for scan in scans]), axis=0)
            imag = np.nanmedian(np.asarray([scan["imag"][:n] for scan in scans]), axis=0)
            for i in range(n):
                transfer_curves.append(
                    {
                        "age_h": age,
                        "frequency_hz": float(freq[i]),
                        "z_real_mohm": float(1000.0 * real[i]),
                        "neg_z_imag_mohm": float(-1000.0 * imag[i]),
                        "series": f"{age} h median",
                    }
                )

    bol_lf = float(np.nanmedian([scan["lf_r"] for scan in age_scans[0]]))
    for row in transfer_scan_rows:
        row["connection_retention"] = float(np.clip(bol_lf / row["lf_r_ohm"], 0.0, 1.2))

    spatial_root = SOURCE / "transfer_spatial_eis" / "spatiallyResolvedEIS"
    spatial_dirs = {
        0: "BoL_504A_35-2A_ampl_454A_tst",
        1150: "1150h_504A_35-2A_ampl_454A_tst",
        2300: "2300h_504A_35-2A_ampl_454A_tst",
    }
    spatial_rows: list[dict] = []
    for age, dirname in spatial_dirs.items():
        for path in sorted((spatial_root / dirname).glob("*.txt")):
            match = re.search(r"tst(\d+)", path.stem, flags=re.I)
            if not match:
                continue
            cell = int(match.group(1))
            scan = parse_ascii_eis(path)
            spatial_rows.append(
                {
                    "source": "spatial EIS",
                    "age_h": age,
                    "scan": path.stem,
                    "cell": cell,
                    "rows": scan["rows"],
                    "lf_r_ohm": scan["lf_r"],
                    "hf_r_ohm": scan["hf_r"],
                    "arc_span_ohm": scan["arc_span"],
                    "polarity_flipped": scan["polarity_flipped"],
                }
            )
    spatial_bol = {int(row["cell"]): row["lf_r_ohm"] for row in spatial_rows if row["age_h"] == 0}
    for row in spatial_rows:
        baseline = spatial_bol.get(int(row["cell"]), math.nan)
        row["connection_retention"] = float(np.clip(baseline / row["lf_r_ohm"], 0.0, 1.2)) if finite(baseline) else math.nan

    transfer_summary: list[dict] = []
    for source_name, rows in [("whole-stack EIS", transfer_scan_rows), ("spatial EIS", spatial_rows)]:
        for age in (0, 1150, 2300):
            vals = np.asarray([row["connection_retention"] for row in rows if row["age_h"] == age and finite(row["connection_retention"])])
            transfer_summary.append(
                {
                    "source": source_name,
                    "age_h": age,
                    "median_retention": float(np.nanmedian(vals)),
                    "q25_retention": float(np.nanpercentile(vals, 25)),
                    "q75_retention": float(np.nanpercentile(vals, 75)),
                    "observations": int(len(vals)),
                    "series": source_name,
                }
            )

    for row in transfer_scan_rows + spatial_rows:
        quality_rows.append(
            {
                "source": row["source"],
                "state_id": f"{row['age_h']}h",
                "state_label": f"{row['age_h']} h",
                "diagnostic": "EIS",
                "file": row["scan"],
                "present": 1,
                "rows": row["rows"],
                "missing_values": 0,
            }
        )

    primary_stress_outward = sum(row["stress_delta_c_a"] < 0 for row in flow_rows)
    primary_recovery_inward = sum(row["recovery_delta_c_a"] > 0 for row in flow_rows)
    transfer_bol = next(row for row in transfer_summary if row["source"] == "whole-stack EIS" and row["age_h"] == 0)
    transfer_2300 = next(row for row in transfer_summary if row["source"] == "whole-stack EIS" and row["age_h"] == 2300)

    headline = {
        "development_cells": 1,
        "primary_children": len(flow_rows),
        "diagnostic_states": len(states),
        "raw_files": 95,
        "outward_children": primary_stress_outward,
        "inward_recoveries": primary_recovery_inward,
        "observed_flow_area": observed_area,
        "flow_area_permutation_p": area_p,
        "balance_next_corr": observed_corr,
        "balance_next_permutation_p": corr_p,
        "final_c_a": by_id["c20000_post"]["c_a_connection"],
        "final_t_b": by_id["c20000_post"]["t_b_inferred"],
        "transfer_2300_retention": transfer_2300["median_retention"],
        "transfer_scans": len(transfer_scan_rows),
        "transfer_spatial_zones": len({row["cell"] for row in spatial_rows}),
        "missing_development_channels": sum(row["present"] == 0 for row in quality_rows if row["source"] == "development"),
        "transfer_bol_retention": transfer_bol["median_retention"],
    }

    result = {
        "headline": headline,
        "chronology": {
            "observed_flow_area": observed_area,
            "reversed_flow_area": signed_area(flow_points[::-1]),
            "permutations": int(len(permutation_areas)),
            "two_sided_p": area_p,
            "balance_next_spearman": observed_corr,
            "balance_next_permutations": int(len(receiver_corrs)),
            "balance_next_two_sided_p": corr_p,
        },
        "missing_cv_sensitivity": {
            "exclude_7500_area": complete_area,
            "exclude_7500_area_p": complete_area_p,
            "exclude_7500_terminal_rab": complete_path - complete_displacement,
            "imputed_recovery_delta_range": [
                min(row["c7500_recovery_delta_c_a"] for row in sensitivity_rows[2:]),
                max(row["c7500_recovery_delta_c_a"] for row in sensitivity_rows[2:]),
            ],
        },
        "claim_boundary": {
            "development": "one cell with repeated interventions",
            "transfer": "Connection-integrity EIS layer only",
            "time": "T_B is an inferred complement, not a directly observed field",
        },
    }

    write_csv(RESULTS / "T470_STATE_METRICS.csv", states)
    write_csv(RESULTS / "T470_DDRR_FLOWS.csv", flow_rows)
    write_csv(RESULTS / "T470_EXTRA_RECOVERY.csv", extra_rows)
    write_csv(RESULTS / "T470_POLARIZATION_CURVES.csv", pol_curve_rows)
    write_csv(RESULTS / "T470_EIS_CURVES.csv", eis_curve_rows)
    write_csv(RESULTS / "T470_CV_CURVES.csv", cv_curve_rows)
    write_csv(RESULTS / "T470_LSV_CURVES.csv", lsv_curve_rows)
    write_csv(RESULTS / "T470_CONNECTION_HISTORY.csv", connection_long)
    write_csv(RESULTS / "T470_PHYSICAL_HISTORY.csv", physical_long)
    write_csv(RESULTS / "T470_RECOVERY_PLANE.csv", recovery_plane_rows)
    write_csv(RESULTS / "T470_DDRR_LONG.csv", flow_long)
    write_csv(RESULTS / "T470_FLOW_PLANE.csv", flow_plane_rows)
    write_csv(RESULTS / "T470_BALANCE_HISTORY.csv", balance_long)
    write_csv(RESULTS / "T470_HISTORY_LONG.csv", history_long)
    write_csv(RESULTS / "T470_HISTORY_PLANE.csv", history_plane)
    write_csv(RESULTS / "T470_CHRONOLOGY_NULL.csv", null_rows)
    write_csv(RESULTS / "T470_SENSITIVITY.csv", sensitivity_rows)
    write_csv(RESULTS / "T470_TRANSFER_EIS_CURVES.csv", transfer_curves)
    write_csv(RESULTS / "T470_TRANSFER_SCAN_METRICS.csv", transfer_scan_rows)
    write_csv(RESULTS / "T470_TRANSFER_SPATIAL_METRICS.csv", spatial_rows)
    write_csv(RESULTS / "T470_TRANSFER_SUMMARY.csv", transfer_summary)
    write_csv(RESULTS / "T470_DATA_QUALITY.csv", quality_rows)
    (RESULTS / "T470_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
