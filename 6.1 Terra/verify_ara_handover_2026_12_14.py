"""Arithmetic on T469, T475, T477 and Q25 saved tables. Run with Python 3.9+.
Reads files only. No fits, reordered data, additional trials or predictions.
"""
from collections import defaultdict
from pathlib import Path
from math import acos, degrees, dist, fsum, isclose, pi, sin, sqrt
from statistics import mean, median
import csv
import json

ANALYSIS = Path(__file__).resolve().parents[1] / "analysis"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(x, y):
    if not isclose(x, float(y), rel_tol=1e-11, abs_tol=1e-10):
        raise ValueError((x, y))


def sand():
    base = ANALYSIS / "irrationality_di_ara/T469_hidden_sphere_time_inversion/results"
    stages = rows(base / "T469_STAGE_GEOMETRY.csv")
    late = [r for r in stages if r["split"] == "holdout"]
    metrics = {r["model"]: r for r in rows(base / "T469_MODEL_METRICS.csv")}
    sphere = metrics["fixed hidden sphere"]
    parabola = metrics["paraboloid"]
    radius = json.loads(sphere["parameters"])["S_m"]
    k = json.loads(parabola["parameters"])["k"]
    check(len(late), 5)
    h = [float(r["h_m"]) for r in late]
    r = [float(r["r_m"]) for r in late]
    rims = [sqrt(z * (2 * radius - z)) for z in h]
    for row, estimates in ((sphere, rims), (parabola, [sqrt(k * z) for z in h])):
        rmse = dist(estimates, r) / sqrt(len(h))
        mae = fsum(abs(x - y) for x, y in zip(estimates, r)) / len(h)
        check(rmse, row["holdout_rmse_m"])
        check(mae, row["holdout_mae_m"])
        print(f"{row['model']} RMSE {1000*rmse:.4f} mm, MAE {1000*mae:.4f} mm")
    for record, z, actual, estimate in zip(late, h, r, rims):
        print(f"{record['stage']}: depth {1000*z:.3f}, rim {1000*actual:.3f}, "
              f"sphere {1000*estimate:.3f} mm, h/S {z/radius:.4f}")
    scores = rows(base / "T469_HOLDOUT_PAIRING_NULL.csv")
    check(len(scores), 120)
    actual = next(float(y["rmse_m"]) for y in scores if y["is_observed_pairing"] == "True")
    check(actual, sphere["holdout_rmse_m"])
    best = min(scores, key=lambda y: float(y["rmse_m"]))
    print("Saved pairings as good or better:", sum(float(y["rmse_m"]) <= actual for y in scores),
          "of", len(scores), "best index", best["permutation"])


def join(x, y, z):
    """Return the contribution at the junction of two displacements."""
    u, v = dist(x, y), dist(y, z)
    if u == 0 or v == 0:
        return 0.0, None, None
    dot = fsum((b-a) * (c-b) for a, b, c in zip(x, y, z))
    cosine = max(-1.0, min(1.0, dot / (u*v)))
    a = 2*v / (u+v)
    retained = sqrt(max(0.0, 1 - a*(2-a)*(1-cosine)/2))
    check((u+v)*retained, dist(x, z))
    return (u+v)*(1-retained), a, degrees(acos(cosine))


def batteries():
    base = ANALYSIS / "battery_ara_application/results"
    weights = [float(r["normalized_time_weight"]) for r in rows(base / "metric_weights.csv")]
    check(len(weights), 61)
    check(fsum(weights), 1)
    states = defaultdict(list)
    for r in rows(base / "waveform_states.csv"):
        key = (r["cell"], int(r["check_index"]))
        check(len(states[key]), r["seq"])
        states[key].append(float(r["voltage_V"]))
    routes = defaultdict(list)
    remainders = defaultdict(float)
    discrepancies = []
    for row in rows(base / "history_metrics.csv"):
        cell, i = row["cell"], int(row["check_index"])
        volts = states[cell, i]
        check(len(volts), len(weights))
        x = [1000 * (v - volts[0]) * sqrt(w) for v, w in zip(volts, weights)]
        path = routes[cell]
        check(i, len(path)+1)
        if len(path) >= 2:
            extra, _, _ = join(path[0], path[-1], x)
            remainders[cell] += extra
        path.append(x)
        check(dist(path[0], x), row["primary_D_mV"])
        check(remainders[cell], row["primary_R_mV"])
        check(remainders[cell]+dist(path[0], x), row["primary_S_mV"])
        discrepancies.append(abs(remainders[cell]-float(row["primary_R_mV"])))
    check(len(routes), 6)
    check(len(discrepancies), 120)
    print("T475 cumulative excess from successive joins vs archived R (max mV):", max(discrepancies))
    # Earliest two intervals on each side of a shared point, first cell by ID.
    x, y, z, w, t = routes["P050_1"][:5]
    left, right = join(x, y, z)[0], join(z, w, t)[0]
    middle, amount, turn = join(x, z, t)
    print("P050_1 checks 1-3 and 3-5. Chords and parent chord (mV):",
          dist(x, z), dist(z, t), dist(x, t))
    print("Amount, unsigned turn in degrees, balance factor:", amount, turn, amount*(2-amount))
    print("Within left, within right, at the join, total (mV):",
          left, right, middle, left+right+middle)


def prime_readings():
    base = ANALYSIS / "prime_irrationality_history/results"
    source = ANALYSIS / "primes/PN39_INDIVIDUAL_PRIME_CHILD_RASTER.json"
    p = json.loads(source.read_text(encoding="utf-8-sig"))["prime_values"]
    native = rows(base / "native_child_paths.csv")
    for r in native:
        q, i = int(r["q"]), int(r["event"])
        check(p[i], r["parent"])
        check(p[i] % q, r["remainder"])
        check(2 * (p[i] % q) / q, r["native_A"])
    print("T477 addresses checked:", len(native))
    errors = []
    for r in rows(base / "assessment_predictions.csv"):
        q = int(r["q"])
        start, end = int(r["origin_event"]), int(r["target_event"])
        gap = p[end] - p[start]
        loss = 2 * sin(pi * gap / q)**2
        check(loss, r["persistence_loss"])
        errors.append(abs(loss - float(r["persistence_loss"])))
        check(2 * (p[end] % q) / q, r["actual_A"])
        check(2 * sin(pi*(float(r["actual_A"])-float(r["predicted_A"]))/2)**2, r["local_loss"])
        if r["H"] == "512" and start == 256 and q in (3, 821, 63241):
            print("First H512 assessment step", p[start], p[end], "q", q,
                  "addresses", p[start] % q, p[end] % q, "persistence loss", loss)
    print("Saved persistence rows checked:", len(errors), "largest discrepancy:", max(errors))
    sample = [r for r in rows(base / "all_measurements.csv")
              if r["H"] == "512" and r["control"] == "0" and r["q"] != "2"]
    for r in sample:
        check(2 * min(1, float(r["local_loss"])/float(r["null_loss"])), r["x_r"])
    print("Eligible gates:", len(sample), "median residual:", median(float(r["x_r"]) for r in sample),
          "capped:", [r["q"] for r in sample if float(r["local_ratio"]) >= 1])
    print("Gates losing or tying against persistence:",
          [r["q"] for r in sample if float(r["local_loss"]) >= float(r["persistence_loss"])])


def q25():
    data = rows(ANALYSIS / "quantum/Q25_ARA9_BLIND_MISSING_CUT_PREDICTIONS.csv")
    primary = [r for r in data if r["group"] == "primary"]
    matched = [r for r in primary if r["physical_midpoint_prediction_connected"].lower() not in ("", "nan")]
    for group, model in ((primary, "ara"), (matched, "ara"), (matched, "physical_midpoint")):
        mae = mean(abs(float(r["target_connected"]) - float(r[model+"_prediction_connected"])) for r in group)
        print("Q25 primary", model, len(group), "rows in", len({r["entity"] for r in group}), "matrices, MAE", mae)


if __name__ == "__main__":
    sand()
    batteries()
    prime_readings()
    q25()
