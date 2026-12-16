"""Read only the archived ARA result rows. Python 3.10+, standard library.

No fitting, resampling, new data, or writes. T474 compares the two recorded
orders of arithmetic for the primary 4x stable-command analysis alone.
"""

import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median


ROOT = Path(__file__).resolve().parents[1] / "analysis" / "irrationality_di_ara"


def read(number, table):
    path, = ROOT.glob(f"T{number}_*/results/T{number}_{table}.csv")
    with path.open(encoding="utf-8-sig", newline="") as fp:
        yield from csv.DictReader(fp)


def same(x, y):
    if not math.isclose(float(x), float(y), rel_tol=1e-11, abs_tol=1e-11):
        raise ValueError((x, y))


def clip(x):
    return min(2.0, max(0.0, x))


def cell_errors(errors):
    return mean(mean(seq) for seq in errors.values())


def prefix_key(row):
    return row["cell_key"], int(row["prefix_g1_count"])


def lifetimes():
    states = {}
    for r in read(452, "GENERATION_STATES"):
        key = r["experiment"] + "|" + r["cell_id"]
        states[key, int(r["generation_observation"])] = r
    count = 0
    for r in read(452, "INTERVAL_CHILDREN"):
        key = r["experiment"] + "|" + r["cell_id"]
        j = int(r["interval_index"])
        a, b = states[key, j], states[key, j + 1]
        da = float(b["maturity_A"]) - float(a["maturity_A"])
        db = float(b["time_elapsed_B"]) - float(a["time_elapsed_B"])
        ds = float(b["time_shadow"]) - float(a["time_shadow"])
        same(ds, da * (float(r["local_time_rate"]) - 1))
        same(ds / (da + db), float(r["local_time_ara"]) - 1)
        count += 1
    print("T452 observations and interval identities", len(states), count)

    origins = {prefix_key(r): r for r in read(453, "PREFIX_STATES")
               if r["split"] in ("holdout", "external")}
    pred = {}
    err = defaultdict(lambda: defaultdict(list))
    for r in read(453, "PREDICTIONS"):
        if r["outcome"] != "remaining_divisions":
            continue
        key = prefix_key(r)
        y = float(r["actual"])
        same(y, origins[key]["remaining_divisions"])
        p = float(r["prediction"])
        pred[key, r["model"]] = p
        err[r["split"], r["model"]][key[0]].append(abs(y - p))
    for r in read(453, "REGRESSION_METRICS"):
        if r["outcome"] == "remaining_divisions":
            score = cell_errors(err[r["split"], r["model"]])
            same(score, r["cell_mean_mae"])
            print("T453", r["split"], r["model"], round(score, 6))

    errors = defaultdict(lambda: defaultdict(list))
    zeros = Counter()
    cases = Counter()
    gaps = []
    seen = set()
    for r in read(454, "DIRECT_FORECASTS"):
        key = prefix_key(r)
        group = r["split"]
        if key in seen:
            raise ValueError(f"Duplicate forecast for {key}")
        seen.add(key)
        cases[group] += 1
        source = origins[key]
        x = clip(2 * float(source["age_intervals"]) / 11)
        t = clip(2 * float(source["elapsed_hours"]) / (95 / 3))
        same(x, r["x_generation"])
        same(t, r["x_clock"])
        same(t - x, r["ara_phase_gap"])
        simple = {"pure": 2 - x, "relational": 2 - t, "fixed_025": 1.75 - t,
                  "size_child": 2 - t - float(source["x_size"]) / 4,
                  "reverse_control": 2 - 2*x + t}
        if source["x_rpl"]:
            simple["rpl_child"] = 2 - t - float(source["x_rpl"]) / 4
        gaps.append(abs(2 - t - float(r["pred_relational"])))
        y = float(source["remaining_divisions"])
        same(y, float(states[key]["observed_g1_count"]) - key[1])
        if y <= 0:
            raise ValueError("Unexpected terminal observation")
        for model, raw in simple.items():
            p = float(r["pred_" + model])
            same(p, clip(raw))
            if p <= 1e-12:
                zeros[group, model] += 1
            for bounded in (True, False):
                target = clip(2*y/11) if bounded else 2*y/11
                errors[group, model, bounded][key[0]].append(abs(target - p))
        if group == "holdout" and abs(float(r["elapsed_hours"]) - 21) < 1e-9:
            print("21 h", key, "age and history forecasts",
                  round(pred[key, "age_only"], 4), round(pred[key, "ara_2d"], 4),
                  "actual", y, "completed position", states[key]["maturity_A"])
    if seen != set(origins):
        raise ValueError("Different prefix sets")
    print("T454 matched prefixes", dict(cases), "max clock discrepancy", max(gaps))
    for r in read(454, "METRICS"):
        if r["target"] != "generation":
            continue
        group, model = r["split"], r["model"]
        bounded = r["bounded_target"] == "True"
        score = cell_errors(errors[group, model, bounded])
        same(score, r["cell_mean_mae"])
        if not bounded and model in ("pure", "relational", "fixed_025"):
            print("T454", group, model, "zeros", zeros[group, model],
                  "MAE in divisions", round(5.5 * score, 6))


def size_crossings():
    errors = []
    for r in read(462, "SIZE_CELL_PHASES"):
        if r["crossing_status"] != "crossing":
            continue
        a = float(r["parent_coordinate_before"])
        b = float(r["parent_coordinate_after"])
        phase = 2 * (1 - a) / (b - a)
        same(phase, r["child_phase"])
        errors.append(abs(phase - float(r["child_phase"])))
        if r["experiment"] == "Experiment_9" and r["cell_id"] == "cell_2.104":
            print("T462 cell 2.104 interpolated offset in seconds",
                  3600 * float(r["nearest_handover_offset_hours"]))
    print("T462 crossings from bracketing positions", len(errors), "max error", max(errors))


def scores(group):
    by_trajectory = defaultdict(list)
    for trajectory, error in group:
        by_trajectory[trajectory].append(error**2)
    return (median(math.sqrt(mean(s)) for s in by_trajectory.values()),
            math.sqrt(mean(error**2 for _, error in group)))


def engine():
    # Preserve every development candidate and the primary comparison at
    # the recorded retention. All source variables come from archived rows.
    saved, written = defaultdict(list), defaultdict(list)
    changed = Counter()
    for line, r in enumerate(read(474, "FORECAST_ROWS"), 2):
        if r["scale"] != "4x" or r["stable_command"] != "1":
            continue
        split, tr = r["split"], r["trajectory"]
        trend = float(r["parent_coherence"]) + float(r["horizon_s"])*float(r["parent_a_rate"])
        same(clip(trend), r["structural_inertia"])
        y = float(r["future_parent_coherence"])
        for rho in ((25, 50, 75, 100) if split == "development" else (25,)):
            available = float(r[f"parent_availability_r{rho:03}"])
            for gain in (25, 50, 100):
                k = split, rho / 100, gain / 100
                tag = f"r{rho:03}_g{gain:03}"
                inc = gain / 100 * float(r["child_offer"]) * (available / 2) * float(r["receiver_quality"])
                same(inc, r["assimilation_" + tag])
                p = float(r["structural_forecast_" + tag])
                same(clip(clip(trend) + inc), p)
                q = clip(trend + inc)
                saved[k].append((tr, p - y))
                written[k].append((tr, q - y))
                changed[k] += int(abs(p - q) > 1e-12)
                if line == 12304 and rho == 25 and gain == 100:
                    print("T474 line", line, "trend, addition, code, protocol", trend, inc, p, q)
    for group, table, field in (("development", "DEVELOPMENT_SELECTION", "pooled_rmse"),
                                 ("holdout", "STRUCTURAL_HOLDOUT_METRICS", "rmse")):
        for r in read(474, table):
            if r["scale"] == "4x" and r["subset"] == "stable-command":
                k = group, float(r["rho_cycle"]), float(r["gain"])
                middle, pool = scores(saved[k])
                same(middle, r["median_trajectory_rmse"])
                same(pool, r[field])
                same(len(saved[k]), r["rows"])
                same(len({tr for tr, _ in saved[k]}), r["trajectories"])
    for name, record in (("code", saved), ("protocol", written)):
        choice = min((*scores(v), k[1], k[2]) for k, v in record.items() if k[0] == "development")
        print("T474", name, "development selection, median, pooled, retention, gain", choice)
        if choice[2:] != (0.25, 1.0):
            raise ValueError("Check selection before comparing saved holdout rows")
    for k in saved:
        if k[0] == "holdout" or k[1:] == (0.25, 1.0):
            print("T474", k, "changed", changed[k], "of", len(saved[k]),
                  "trajectories", len({tr for tr, _ in saved[k]}),
                  "pooled RMSE", scores(saved[k])[1], scores(written[k])[1])


if __name__ == "__main__":
    lifetimes()
    size_crossings()
    engine()
