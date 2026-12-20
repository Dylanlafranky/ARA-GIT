"""Run python -B verify_records.py in this folder. Python 3 standard library only.

Recompute paper figures from archived physics summaries, noise trials, monthly
coordinates, labelled exchanges, stable cycles and matched rock intervals.
No downloads, reconstruction of sensor traces, model fitting or file writes.
"""

import csv
import gzip
from collections import defaultdict
from pathlib import Path
from statistics import mean, median


ROOT = Path(__file__).resolve().parents[2]
ENSO = ROOT / "TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)"
ANTS = ROOT / "analysis/ants/T486_fullness/results"
RIG = ROOT / "analysis/connection_scale/T499_connection_without_gravity/results"


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        yield from csv.DictReader(source)


def check(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}: got {actual}, expected {expected}")
    print(f"{label}: {actual}")


def physics():
    ladder = ROOT / "analysis/physics_ladder"
    flows = list(rows(ladder / "ARA_CHILD_PARENT_COMPOSITION_SUMMARY.csv"))
    check("Samples retained in each flow model",
          [(int(r["planned_samples"]), int(r["valid_samples"])) for r in flows],
          [(4097, 4097)] * 3)
    largest = max(float(r["max_abs_error_frozen"]) for r in flows)
    check("Largest flow error below 2.2e-14", 0 <= largest < 2.2e-14, True)

    # The original test adds white noise to both storage and transfer.
    # Its amount score uses the known location, independently of the location score.
    successes = defaultdict(list)
    errors = []
    with gzip.open(ladder / "O2A1_HIDDEN_OTHER_CONTROLLED_NOISE_TRIALS.csv.gz",
                   "rt", encoding="utf-8-sig", newline="") as fp:
        for r in csv.DictReader(fp):
            if (r["suite"], r["corruption"], r["injection_mode"], r["method"]) != (
                    "additive", "white", "q_and_g", "local_poly"):
                continue
            if float(r["level_value"]) != 12 or r["model"] == "Damped coupled oscillators":
                continue
            successes[r["model"]].append(r["native_location"] == r["predicted_location"])
            errors.append(float(r["integrated_error"]))
    check("Loss location, correct and total",
          {k: (sum(v), len(v)) for k, v in successes.items()},
          {"Resistive capacitor coupling": (0, 16), "Open two-level probability": (16, 16)})
    check("Median error in amount at known site", f"{median(errors):.2%}", "0.79%")


def balanced(pairs):
    """Average the two recalls. Each pair holds a signed prediction and outcome."""
    return mean(mean(p * sign > 0 for p, y in pairs if y * sign > 0)
                for sign in (-1, 1))


def enso():
    months = [r for r in rows(ENSO / "T338_ENSO_THREE_TIER_TRANSPORT_COORDINATES.csv")
              if "2005-01-01" <= r["date"] <= "2025-12-01"]
    dates = [f"{y}-{m:02d}-01" for y in range(2005, 2026) for m in range(1, 13)]
    if [r["date"] for r in months] != dates:
        raise ValueError("Expected one ordered row per month from 2005 through 2025")
    sample = [r for r in months if "2025-07-01" <= r["date"] <= "2025-09-01"]
    check("T338 Jul-Sep 2025 (parent, La Nina child)",
          [(float(r["ara_parent"]), round(float(r["ara_la_child"]), 3)) for r in sample],
          [(0, 1.899), (0, 1.564), (0, 0.317)])

    flat = crossed = 0
    scored, interior = [], []
    for a, b, c in zip(months, months[1:], months[2:]):
        start, middle, end = (float(r["ara_parent"]) for r in (a, b, c))
        if start == middle == end:
            flat += 1
            key = {0: "ara_la_child", 2: "ara_el_child"}[start]
            crossed += (float(a[key]) - 1) * (float(c[key]) - 1) < 0
        # Original two-month direction score excludes zero drivers and targets.
        # Restricting the starting coordinate to the interior is retrospective.
        driver = float(a["ara_parent_flow"]) - 1
        if driver != 0 and end != start:
            scored.append((driver, end - start))
            if 0 < start < 2:
                interior.append((driver, end - start))
    check("Overlapping windows, flat throughout, child switches sides",
          (len(months) - 2, flat, crossed), (250, 126, 48))
    for label, pairs, expected in [("Scored changes", scored, (99, "62.41%")),
                                   ("Interior starts", interior, (54, "67.05%"))]:
        check(label + ", balanced accuracy", (len(pairs), f"{balanced(pairs):.2%}"), expected)


def ants():
    # Use the full experiment once, excluding same-bin exchanges for direction.
    events = [r for r in rows(ANTS / "events.csv") if r["mode"] == "all"]
    moves = [r for r in events if r["actual"] != "stay"]
    check("T486 exchanges, bin changes", (len(events), len(moves)), (896, 639))
    for field, expected in [("C", "51.43%"), ("0.45", "61.30%")]:
        scores = []
        for experiment in "ABC":
            calls = []
            for r in moves:
                if r["exp"] == experiment:
                    threshold = float(r["C"]) if field == "C" else 0.45
                    calls.append((float(r["F"]) - threshold,
                                  {"inward": 1, "outward": -1}[r["actual"]]))
            scores.append(balanced(calls))
        check(f"F > {field}, balanced accuracy averaged over A, B, C",
              f"{mean(scores):.2%}", expected)


def connection():
    cycles = list(rows(RIG / "extra_cycles.csv"))
    check("T499 stable rig cycles", len(cycles), 1449)

    def matched(arm, levels, field):
        # Hold the other three settings fixed and take a median per grade.
        cells = defaultdict(lambda: defaultdict(list))
        for r in cycles:
            key = tuple(r[k] for k in ("cooler", "valve", "pump", "acc") if k != arm)
            cells[key][int(r[arm])].append(float(r[field]))
        return [[median(group[level]) for level in levels] for group in cells.values()]

    valve = matched("valve", [73, 80, 90, 100], "V")
    pump = matched("pump", [2, 1, 0], "V")
    flow = matched("pump", [2, 1, 0], "FS1")
    check("Valve V falls every step, sets",
          (sum(a > b > c > d for a, b, c, d in valve), len(valve)), (36, 36))
    check("Pump V lower without leakage, sets",
          (sum(a > c for a, _, c in pump), len(pump)), (8, 48))
    check("Pump FS1 rises every step, sets",
          (sum(a < b < c for a, b, c in flow), len(flow)), (48, 48))

    rocks = defaultdict(list)
    for r in rows(RIG / "rock_pairs.csv"):
        if r["length"] == "5":
            gap = float(r["V1"]) - float(r["V2"])
            pulse = float(r["target1"]) - float(r["target2"])
            rocks[r["rock"]].append(0.5 if gap * pulse == 0 else int(gap * pulse < 0))
    check("Rocks, matched pairs, wins, equal-rock mean",
          (len(rocks), sum(map(len, rocks.values())), sum(map(sum, rocks.values())),
           f"{mean(map(mean, rocks.values())):.2%}"), (8, 1112, 545, "47.99%"))


if __name__ == "__main__":
    physics()
    enso()
    ants()
    connection()
    print("All checks of archived rows passed.")
