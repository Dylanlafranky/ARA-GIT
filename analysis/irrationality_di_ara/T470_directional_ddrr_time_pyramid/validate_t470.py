"""Standalone raw-source and formula validator for T470.

This module intentionally does not import analyze_t470.py.
"""

from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
RESULTS = ROOT / "results"
sys.path.insert(0, str(ROOT / "vendor"))
from galvani import MPRfile  # noqa: E402


def close(a, b, atol=1e-9, rtol=1e-8) -> bool:
    if pd.isna(a) and pd.isna(b):
        return True
    return bool(np.isclose(float(a), float(b), atol=atol, rtol=rtol))


def fcd(path: Path) -> tuple[list[str], np.ndarray]:
    lines = path.read_text(encoding="latin1").splitlines()
    end = next(i for i, line in enumerate(lines) if line.startswith("End Comments"))
    header = [part.strip() for part in lines[end - 1].split("\t")]
    rows = []
    for line in lines[end + 1 :]:
        parts = line.split("\t")
        if line.strip() and len(parts) == len(header):
            rows.append([float(value) for value in parts])
    return header, np.asarray(rows, dtype=float)


def column(header: list[str], data: np.ndarray, name: str) -> np.ndarray:
    return data[:, header.index(name)]


def mean_pol_curve(path: Path, grid: np.ndarray) -> np.ndarray:
    header, data = fcd(path)
    current = column(header, data, "I (A)")
    voltage = column(header, data, "E_Avg (V)")
    peak = int(np.argmax(current))
    pieces = []
    for branch_i, branch_v in [(current[: peak + 1], voltage[: peak + 1]), (current[peak:], voltage[peak:])]:
        order = np.argsort(branch_i)
        pieces.append(np.interp(grid, branch_i[order], branch_v[order]))
    return 0.5 * (pieces[0] + pieces[1])


def eis_metrics(path: Path) -> tuple[int, float, float, float]:
    header, data = fcd(path)
    freq = column(header, data, "Z_Freq (Hz)")
    real = column(header, data, "Z_Real (Ohm)")
    lf = int(np.argmax(real))
    hf = int(np.argmax(freq))
    return len(data), float(real[lf]), float(real[hf]), float(real[lf] - real[hf])


def last_mpr(path: Path) -> np.ndarray:
    data = MPRfile(str(path)).data
    return data[data["cycle number"] == np.max(data["cycle number"])]


def cv_area(path: Path) -> tuple[int, float]:
    data = last_mpr(path)
    v = np.asarray(data["Ewe/V"], dtype=float)
    i = np.asarray(data["<I>/mA"], dtype=float)
    peak = int(np.argmax(v))
    grid = np.linspace(0.05, 0.40, 351)
    branches = []
    for bv, bi in [(v[: peak + 1], i[: peak + 1]), (v[peak:], i[peak:])]:
        order = np.argsort(bv)
        branches.append(np.interp(grid, bv[order], bi[order]))
    return len(data), float(np.trapezoid(np.maximum(branches[0] - branches[1], 0.0), grid))


def lsv_cross(path: Path) -> tuple[int, float]:
    data = last_mpr(path)
    v = np.asarray(data["Ewe/V"], dtype=float)
    i = np.asarray(data["<I>/mA"], dtype=float) / 50.0
    keep = (v >= 0.35) & (v <= 0.45)
    return len(data), float(np.median(i[keep]))


def gmean(values) -> float:
    usable = np.asarray([float(value) for value in values if not pd.isna(value)], dtype=float)
    return float(np.exp(np.mean(np.log(np.maximum(usable, 1e-12)))))


def signed_open_area(points: np.ndarray) -> float:
    return float(0.5 * np.sum(points[:-1, 0] * points[1:, 1] - points[1:, 0] * points[:-1, 1]))


def ascii_lf(path: Path) -> tuple[int, float]:
    values = []
    for line in path.read_text(encoding="latin1").splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0].isdigit():
            values.append((float(parts[1]), float(parts[2]), float(parts[3])))
    arr = np.asarray(values)
    real = arr[:, 1] * np.cos(np.deg2rad(arr[:, 2]))
    if np.median(real) < 0.0:
        real = -real
    return len(arr), float(np.max(real))


def main() -> None:
    checks: list[dict] = []

    def check(group: str, item: str, observed, expected, ok: bool | None = None) -> None:
        verdict = close(observed, expected) if ok is None else bool(ok)
        checks.append({"group": group, "item": item, "observed": observed, "expected": expected, "passed": verdict})

    states = pd.read_csv(RESULTS / "T470_STATE_METRICS.csv")
    flows = pd.read_csv(RESULTS / "T470_DDRR_FLOWS.csv")
    transfer = pd.read_csv(RESULTS / "T470_TRANSFER_SCAN_METRICS.csv")
    spatial = pd.read_csv(RESULTS / "T470_TRANSFER_SPATIAL_METRICS.csv")
    result = json.loads((RESULTS / "T470_RESULT.json").read_text(encoding="utf-8"))

    # Published development-record integrity: every deposited file was downloaded intact.
    meta = json.loads((SOURCE / "zenodo_3631173_metadata.json").read_text(encoding="utf-8"))
    for entry in meta["files"]:
        path = SOURCE / entry["key"]
        observed = hashlib.md5(path.read_bytes()).hexdigest() if path.exists() else "missing"
        expected = entry["checksum"].split(":", 1)[1]
        check("source-md5", entry["key"], observed, expected, observed == expected)

    # Raw physical state reconstruction.
    bol_grid = np.linspace(0.0, 110.0, 111)
    bol_curve = mean_pol_curve(SOURCE / "Polarizacijska BoL.fcd", bol_grid)
    bol_range = float(np.ptp(bol_curve))
    raw = {}
    for row in states.itertuples(index=False):
        pol_name = "Polarizacijska BoL.fcd" if row.state_id == "bol" else f"Polarizacijska {int(row.cycle)}{'' if pd.isna(row.suffix) else row.suffix}.fcd"
        eis_name = "EIS BoL 30A.fcd" if row.state_id == "bol" else f"EIS {int(row.cycle)}{'' if pd.isna(row.suffix) else row.suffix} 30A.fcd"
        cv_name = "CV BoL_01.mpr" if row.state_id == "bol" else f"CV {int(row.cycle)}{'' if pd.isna(row.suffix) else row.suffix}_01.mpr"
        lsv_name = "LSV BoL_01.mpr" if row.state_id == "bol" else f"LSV {int(row.cycle)}{'' if pd.isna(row.suffix) else row.suffix}_01.mpr"
        curve = mean_pol_curve(SOURCE / pol_name, bol_grid)
        v80 = float(np.interp(80.0, bol_grid, curve))
        erows, lf, hf, span = eis_metrics(SOURCE / eis_name)
        area = math.nan
        if (SOURCE / cv_name).exists():
            _, area = cv_area(SOURCE / cv_name)
        _, crossover = lsv_cross(SOURCE / lsv_name)
        coherence = float(np.clip(1.0 - np.sqrt(np.mean((curve - bol_curve) ** 2)) / bol_range, 0.0, 1.0))
        raw[row.state_id] = {"v80": v80, "lf": lf, "area": area, "coherence": coherence}
        for item, observed, expected in [
            ("v80", v80, row.v80_v),
            ("lf_r", lf, row.lf_r_ohm),
            ("hf_r", hf, row.hf_r_ohm),
            ("eis_span", span, row.eis_span_ohm),
            ("cv_area", area, row.cv_area_proxy),
            ("lsv_crossover", crossover, row.lsv_crossover_ma_cm2),
            ("information_coherence", coherence, row.i_coherence_fraction),
        ]:
            check("raw-development", f"{row.state_id}:{item}", observed, expected)

    bol = raw["bol"]
    vectors = []
    cumulative = 0.0
    for row in states.itertuples(index=False):
        obs = raw[row.state_id]
        p = float(np.clip(obs["v80"] / bol["v80"], 0.0, 1.1))
        e = float(np.clip(obs["area"] / bol["area"], 0.0, 1.1)) if not pd.isna(obs["area"]) else math.nan
        z = float(np.clip(bol["lf"] / obs["lf"], 0.0, 1.1))
        q = gmean([e, z])
        ca = float(np.clip(2.0 * gmean([p, e, z, obs["coherence"]]), 0.0, 2.0))
        vector = np.asarray([p, q, obs["coherence"]])
        if vectors:
            cumulative += float(np.linalg.norm(vector - vectors[-1]))
        vectors.append(vector)
        rab = cumulative - float(np.linalg.norm(vector - vectors[0]))
        for item, observed, expected in [
            ("P", p, row.p_performance_fraction),
            ("E", e, row.e_ecsa_fraction),
            ("Z", z, row.z_inverse_resistance_fraction),
            ("Q_C", q, row.q_connection_integrity_fraction),
            ("C_A", ca, row.c_a_connection),
            ("T_B", 2.0 - ca, row.t_b_inferred),
            ("R_AB_hist", rab, row.rab_hist),
        ]:
            check("formula-state", f"{row.state_id}:{item}", observed, expected)

    # Directional flow identities and gross/net consistency.
    by_id = states.set_index("state_id")
    previous = by_id.loc["bol"]
    component_fields = {"p": "p_performance_fraction", "e": "e_ecsa_fraction", "z": "z_inverse_resistance_fraction", "i": "i_coherence_fraction"}
    for flow in flows.itertuples(index=False):
        pre = by_id.loc[f"c{int(flow.cycle)}_pre"]
        post = by_id.loc[f"c{int(flow.cycle)}_post"]
        details = {}
        for label, field in component_fields.items():
            a, b, c = previous[field], pre[field], post[field]
            if pd.isna(a) or pd.isna(b) or pd.isna(c):
                details[label] = {key: math.nan for key in ["loss", "support", "degradation", "damage"]}
            else:
                loss, support = max(a - b, 0.0), max(c - b, 0.0)
                details[label] = {"loss": loss, "support": support, "degradation": min(loss, support), "damage": max(a - c, 0.0)}
            for item in details[label]:
                check("flow-component", f"{int(flow.cycle)}:{label}_{item}", details[label][item], getattr(flow, f"{label}_{item}"))
        repair = 0.5 * np.nanmean([details["e"]["support"], details["z"]["support"]])
        replenish = 0.5 * np.nanmean([details["p"]["support"], details["i"]["support"]])
        degradation = np.nanmean([details[k]["degradation"] for k in details])
        damage = np.nanmean([details[k]["damage"] for k in details])
        for item, observed, expected in [
            ("repair", repair, flow.repair),
            ("replenishment", replenish, flow.replenishment),
            ("degradation", degradation, flow.degradation),
            ("damage", damage, flow.damage),
            ("J_in", repair + replenish, flow.j_in),
            ("J_out", degradation + damage, flow.j_out),
            ("balance", repair + replenish - degradation - damage, flow.b_rrdd),
        ]:
            check("flow-aggregate", f"{int(flow.cycle)}:{item}", observed, expected)
        previous = post

    points = flows[["j_out", "j_in"]].to_numpy()
    area = signed_open_area(points)
    all_areas = np.asarray([signed_open_area(points[list(order)]) for order in itertools.permutations(range(8))])
    area_p = float((1 + np.sum(np.abs(all_areas) >= abs(area) - 1e-15)) / (len(all_areas) + 1))
    check("chronology", "observed open-path area", area, result["chronology"]["observed_flow_area"])
    check("chronology", "reversed area", signed_open_area(points[::-1]), result["chronology"]["reversed_flow_area"])
    check("chronology", "exact two-sided rank", area_p, result["chronology"]["two_sided_p"])

    # Independent-stack raw LF extraction and saved retention values.
    transfer_rows = pd.concat([transfer, spatial], ignore_index=True)
    root_map = {
        "whole-stack EIS": SOURCE / "transfer_eis" / "EIS",
        "spatial EIS": SOURCE / "transfer_spatial_eis" / "spatiallyResolvedEIS",
    }
    for row in transfer_rows.itertuples(index=False):
        age_token = "BoL" if int(row.age_h) == 0 else f"{int(row.age_h)}h"
        candidates = [
            path
            for path in root_map[row.source].rglob("*.txt")
            if path.stem.lower() == str(row.scan).lower() and age_token.lower() in str(path.parent).lower()
        ]
        check("raw-transfer", f"{row.source}:{row.age_h}:{row.scan}:unique-file", len(candidates), 1)
        path = candidates[0]
        count, lf = ascii_lf(path)
        check("raw-transfer", f"{row.source}:{row.age_h}:{row.scan}:rows", count, row.rows)
        check("raw-transfer", f"{row.source}:{row.age_h}:{row.scan}:lf", lf, row.lf_r_ohm)

    failed = [row for row in checks if not row["passed"]]
    summary = {
        "status": "PASS" if not failed else "FAIL",
        "passed": len(checks) - len(failed),
        "checks": len(checks),
        "failed": len(failed),
        "groups": {group: sum(item["passed"] for item in checks if item["group"] == group) for group in sorted({item["group"] for item in checks})},
        "failures": failed[:25],
    }
    (RESULTS / "T470_VALIDATION_CHECKS.csv").write_text("", encoding="utf-8")
    with (RESULTS / "T470_VALIDATION_CHECKS.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["group", "item", "observed", "expected", "passed"])
        writer.writeheader()
        writer.writerows(checks)
    (RESULTS / "T470_VALIDATION.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
