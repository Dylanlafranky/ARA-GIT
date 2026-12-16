"""Read archived T455–T461 rows using only the Python standard library.

No models trained, new controls generated or source data modified. The calendar
subset is an alignment diagnostic on predictions that were already saved.
"""
import cmath
import csv
import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1] / "analysis" / "irrationality_di_ara"


def rows(number, table):
    path, = ROOT.glob(f"T{number}_*/results/T{number}{table}.csv")
    with path.open(encoding="utf-8-sig", newline="") as fp:
        yield from csv.DictReader(fp)


def check(actual, expected, tol=1e-11):
    if not abs(actual - expected) < tol:
        raise ValueError((actual, expected))


def pole():
    bank = defaultdict(list)
    for r in rows(455, "_SCALE_WINDOWS"):
        bank[int(r["scale_days"])].append(r)
    for grain, path in bank.items():
        xy = [complex(float(r["pole_x"]), float(r["pole_y"])) for r in path]
        point = xy[1]
        arrow = xy[1] - xy[0]
        errors, turns = [], []
        # The stored positions after the first two only score reconstruction.
        for r, observed in zip(path[2:], xy[2:]):
            x = float(r["pole_amount_ara"])
            angle = math.pi * (float(r["pole_traversal_ara"]) - 1)
            arrow *= cmath.rect(x / (2 - x), angle)
            point += arrow
            errors.append(abs(point - observed))
            if r["end_date"] >= "2017-01-01":
                turns.append(angle)
        print("T455", grain, "days, points", len(xy), "max error (arcsec)",
              max(errors), "negative turns since 2017", sum(t < 0 for t in turns),
              "of", len(turns), "median degrees", math.degrees(median(turns)))


def elapsed(r):
    return (date.fromisoformat(r["target_end_date"]) - date.fromisoformat(r["end_date"])).days


def calendar():
    for j in (455, 456):
        counts = Counter()
        later = defaultdict(list)
        off = Counter()
        for r in rows(j, "_FORECAST_LEDGER"):
            grain, h = int(r["scale_days"]), int(r["horizon_windows"])
            counts[r["split"]] += 1
            off[r["split"]] += int(elapsed(r) != grain*h)
            if r["split"] == "holdout" and h == 4:
                later[grain].append(r)
        print("T", j, "different calendar lags", dict(off), "rows", dict(counts))
        if j == 456:
            for grain, group in later.items():
                exact = [r for r in group if elapsed(r) == 4*grain]
                print("T456", grain, "days, actual calendar lags", dict(Counter(map(elapsed, group))))
                for part in (group, exact):
                    base, w = [mean(abs(float(r[field]) - float(r["target_lod"])) for r in part)
                               for field in ("pred_clock_diara", "pred_clock_diara_w")]
                    print("rows", len(part), "W gain %", 100*(1-w/base))


def clock():
    states = list(rows(457, "_DYNAMIC_HALF_TRAVERSALS"))
    eta, lost, declared = [], [], []
    for r in states:
        n = int(r["half_index"])
        a = math.sin(math.tau*n/240)
        b = math.sin(math.tau*n/80 + 0.7)
        declared.append(.65 + .38*a + .14*b)
        u = float(r["eta_clock_observer1"])
        eta.append(u)
        check(u, .25 + .55*a + .18*b)
        check(float(r["gamma_observer2"]), math.cosh(u + .32))
        lost.append(abs(math.cosh(u + .32) - math.cosh(abs(u) + .32)))
    saved = {r["control"]: float(r["mae"]) for r in rows(457, "_CONTROL_METRICS")}
    check(mean(lost), saved["Orientation removed"])
    print("T457 written minimum", min(declared), "code minimum", min(eta),
          "negative", sum(v < 0 for v in eta), "of", len(eta), "unsigned MAE", mean(lost))
    events = list(rows(457, "_DYNAMIC_EVENTS"))
    for i in (1, 2):
        a = [float(r[f"observer{i}_ct_metres"]) for r in events]
        b = [float(r[f"observer{i}_x_metres"]) for r in events]
        local = [math.sqrt((t2-t1)**2 - (x2-x1)**2)
                 for t1, t2, x1, x2 in zip(a, a[1:], b, b[1:])]
        check(sum(local), len(states))
        end = math.sqrt((a[-1]-a[0])**2 - (b[-1]-b[0])**2)
        print("T457 observer", i, "projected clock path, end separation (c times time in m)",
              sum(local), end, "excess %", 100*(end/sum(local)-1))


def lenses():
    records = defaultdict(dict)
    for r in rows(459, "_PATH_METRICS"):
        k = tuple(r[f] for f in ("system", "split", "instrument", "season"))
        records[k][r["ordering"]] = r
    flagged = Counter()
    for key, pair in records.items():
        a, b = pair["chronological"], pair["time reversed"]
        for field in ("loop_area_norm", "path_length", "endpoint_distance"):
            check(float(a[field]), float(b[field]))
        total = float(a["signed_turn_rad"]) + float(b["signed_turn_rad"])
        if abs(total) > 1e-9:
            flagged[key[1]] += 1
            print("T459 unwrapped discrepancy", key, "turns", total/math.tau)
    print("T459 paths", len(records), "flagged", dict(flagged))


def revisit():
    for r in rows(461, "B_YEAST_PREDICTIONS"):
        if (r["cell_key"] in {"Experiment_9|cell_2.104", "Experiment_9|cell_2.105"}
                and int(r["prefix_g1_count"]) == 9
                and r["model"] in ("state_a", "change_b", "additive_ab", "relation_rab")):
            print("T461B", r["cell_key"], r["outcome"], r["model"],
                  round(float(r["prediction"]), 3), "recorded", round(float(r["actual"]), 3))


if __name__ == "__main__":
    pole()
    calendar()
    clock()
    lenses()
    revisit()
