"""Recheck saved arithmetic for the Terra notes, 13 December 2026.

Reads only local, previously scored files. No fitting of new predictors.
Run with no arguments for standard-library checks. --matrices additionally
uses NumPy and the large Q44A prediction and simulation caches.
"""

import argparse
from bisect import bisect_left
from collections import defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, median

REPO = Path(__file__).resolve().parents[1]
Q = REPO / "analysis" / "quantum"
DI = REPO / "analysis" / "irrationality_di_ara"
WGD = DI / "T445_lens_te_ara_other_recovery" / "results"
LENSES = DI / "T459_parent_time_imprint_multilens" / "results"


def rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check_equal(actual, expected, tolerance=1e-10):
    if not math.isclose(actual, float(expected), abs_tol=tolerance, rel_tol=tolerance):
        raise ValueError(f"Unmatched values {actual!r} and {expected!r}")


def orbit():
    table = rows(REPO / "analysis" / "virial" / "EARTH_ORBIT_VIRIAL_ARA.csv")
    # Last point closes the drawing by repeating the initial phase.
    x = [float(r["instantaneous_ara"]) for r in table[:-1]]
    u = [2 * (z - 1) / (2 - z) for z in x]
    error = max(abs(1 - k - float(r["radius_au"])) for k, r in zip(u, table))
    check_equal(error, 0)
    check_equal(float(table[-1]["cumulative_channel_ara"]), 1)
    check_equal(x[30], x[150])
    e = (max(u) - min(u)) / 2
    check_equal(e, 0.01671123)
    print(f"Orbit: {len(x)} unique phases, max radius error {error:.3g}, e {e:.8f}")
    print(f"  Phases 30 and 150: {x[30]:.10f}, {x[150]:.10f}")
    print(f"  Far/near bounded reading {1+2*e/math.pi:.9f}, speed reading {1+e:.9f}")
    print(f"  Far/near ratio limit {(math.pi+2)/(math.pi-2):.9f}")


def lens_direction():
    paths = defaultdict(list)
    for row in rows(WGD / "T445_CONTROLLED_PATH.csv"):
        if row["point_type"] == "path":
            paths[row["pair"]].append(row)
    for row in rows(WGD / "T445_DECOMPOSITION.csv"):
        pair = row["pair"]
        path = sorted(paths[pair], key=lambda r: float(r["lambda"]))
        dx, dy = (float(path[-1][k]) - float(path[-2][k])
                  for k in ("geometric_a_arcsec2", "potential_b_arcsec2"))
        # The measured delay cancels from this nonzero, vertical residual split.
        frac = abs(dy) / (abs(dx) + abs(dy))
        check_equal(frac, row["parallel_fraction"])
        print(f"Lens {pair}: parallel share from path alone {frac:.4%}")


def heldout_dispersion(source, image, lag):
    """Recompute T459 at already reported lags with its seasonal offsets."""
    groups = defaultdict(list)
    mag, err = "mag" + image, "e_mag" + image
    for data in source.values():
        data = sorted(data, key=lambda r: float(r["mjd"]))
        times = [float(r["mjd"]) for r in data]
        shifted = [t - lag for t in times]
        for t, obs in zip(times, data):
            j = bisect_left(shifted, t)
            if j == 0 or j == len(shifted):
                continue
            left, right = t - shifted[j-1], shifted[j] - t
            taper = 1 - max(left, right) / 20
            if taper <= 0:
                continue
            a, b = data[j-1], data[j]
            f = left / max(left + right, 1e-12)
            value = (1 - f)*float(a[mag]) + f*float(b[mag])
            var = (float(obs["e_magB"])**2 + ((1-f)*float(a[err]))**2
                   + (f*float(b[err]))**2)
            if var > 0:
                groups[obs["instrument"], obs["season"]].append(
                    (float(obs["magB"]) - value, taper/var))
    instruments = defaultdict(list)
    for (instrument, _), group in groups.items():
        if len(group) >= 3:
            offset = sum(d*w for d, w in group) / sum(w for _, w in group)
            instruments[instrument].extend(((d-offset)**2*w, w) for d, w in group)
    used = [point for g in instruments.values() if len(g) >= 5 for point in g]
    return math.sqrt(sum(v for v, w in used) / sum(w for v, w in used)), len(used)


def delays():
    series = defaultdict(lambda: defaultdict(list))
    for row in rows(LENSES / "T459_SOURCE_EPOCHS.csv"):
        if row["split"] == "holdout":
            series[row["system"]][row["instrument"]].append(row)
    improvements, errors = [], []
    for row in rows(LENSES / "T459_DELAY_SUMMARY.csv"):
        system, image = row["system"], row["image"]
        lag = float(row["learned_delay_days"])
        live, nl = heldout_dispersion(series[system], image, lag)
        zero, nz = heldout_dispersion(series[system], image, 0.0)
        check_equal(live, row["holdout_live_dispersion_mag"])
        check_equal(zero, row["holdout_zero_dispersion_mag"])
        improvements.append(100*(1 - live/zero))
        errors.append(abs(lag - float(row["published_delay_days"])))
        print(f"  {system} {image}: {lag:g} days, {improvements[-1]:+.2f}% ({nl}/{nz} matched)")
    print(f"T459: {sum(x>0 for x in improvements)}/{len(errors)} improved, "
          f"median reduction {median(improvements):.3f}%, median landmark gap {median(errors):.2f} days")
    for metric in ("loop_area_norm", "return_ratio"):
        hold = [r for r in rows(LENSES / "T459_PATH_SHUFFLE_CONTROLS.csv")
                if r["split"] == "holdout" and r["metric"] == metric]
        print(f"  {metric}: {sum(float(x['empirical_p']) < .05 for x in hold)} of {len(hold)} below .05")

def connection_readings():
    rock = DI / "T465_information_transfer_connection_quality" / "results"
    cells = DI / "T466_vertical_rrdd_rab_connection_mediation" / "results"
    forecasts = rows(rock / "T465_HOLDOUT_PREDICTIONS.csv")
    for line in rows(rock / "T465_MODEL_METRICS.csv"):
        if line["scope"] != "Frozen holdout" or line["sample"] != "Combined":
            continue
        errors = defaultdict(list)
        for r in forecasts:
            errors[r["sample"]].append(abs(float(r[line["model"]]) - float(r["remaining_fraction"])))
        per_rock = [mean(errors[k]) for k in sorted(errors)]
        check_equal(mean(per_rock), line["mae"])
        print(f"  T465 {line['model']}: {mean(per_rock):.6f}  per specimen {per_rock}")
    cells_data = rows(cells / "T466_HOLDOUT_PREDICTIONS.csv")
    for r in rows(cells / "T466_MODEL_METRICS.csv"):
        if r["battery_id"] != "POOLED":
            continue
        mae = mean(abs(float(x["actual_parent_loss_next5"]) - float(x["predicted_parent_loss_next5"]))
                   for x in cells_data if x["model"] == r["model"])
        check_equal(mae, r["mae"])
        print(f"  T466 {r['model']}: {mae:.6f}")


def q44a(use_matrices, export_lookup=False):
    report = json.loads((Q / "Q44A_SPARSE_GROUP_ARA_MIXING_RESULTS.json").read_text())
    data = rows(Q / "Q44A_SPARSE_GROUP_ARA_MIXING_CYCLES.csv.gz")
    by_pair = defaultdict(list)
    lookup = []
    for i, row in enumerate(data):
        by_pair[int(row["seed"]), int(row["pair_index"])].append(row)
        if int(row["q3_end"]) >= int(row["q4_start"]):
            raise ValueError("Overlap within a cycle")
        direction = int(row["direction"])
        path = [(int(row["q1"]) + step*direction) % 4 for step in range(4)]
        if direction not in (-1, 1) or path[:3] != [int(row[f"q{j}"]) for j in (1,2,3)]:
            raise ValueError(f"Inconsistent visible quadrants on row {i}")
        check_equal(i, row["cycle_id"])
        lookup.append((i, int(row["seed"]), int(row["pair_index"]), int(row["q4"]), path[3]))
    conflicts = sum(r[-1] != r[-2] for r in lookup)
    print(f"  {conflicts} saved q4 labels disagree with the visible rotation sequence")
    print(f"Q44A: {len(data)} cycles, {len(by_pair)} lineages, {len(set(s for s,p in by_pair))} seeds")
    for method, metrics in report["seed_balanced_methods"].items():
        group = defaultdict(list)
        for (seed, _), events in by_pair.items():
            group[seed].append(mean(float(e[method + "_scaled_error"]) for e in events))
        score = mean(mean(values) for values in group.values())
        check_equal(score, metrics["scaled_error"])
        print(f"  {method} {score:.6f}")
    destination = Path(__file__).with_name("Q44A_quadrant_lookup_2026-12-13.csv")
    if destination.exists():
        expected = [tuple(int(r[k]) for k in ("cycle_id", "seed", "pair_index", "q4_as_exported", "q4_verified"))
                    for r in rows(destination)]
        if lookup != expected:
            raise ValueError("Terra lookup differs from the recorded rotation")
    if not use_matrices and not export_lookup:
        return

    import numpy as np
    cache = Q / "public_data" / "q44_mixing_inhomo_v1_mimic"
    sealed = cache / "q44a_frozen_predictions.npz"
    digest = hashlib.sha256(sealed.read_bytes()).hexdigest()
    if digest != report["frozen_artifacts"]["prediction_sha256"]:
        raise ValueError("Prediction hash differs from Q44A report")
    connected = np.load(cache / "q44_connected_cache.npy", mmap_mode="r", allow_pickle=False)
    with np.load(cache / "q44_derived_cache.npz", allow_pickle=False) as archive:
        closure = archive["closure"].astype(float)
    lo, hi = np.quantile(closure[:, :250], [0.05, 0.95], axis=1)
    centre = ((lo + hi) / 2)[:, None, :]
    above = closure[:, :-1] >= centre
    rising = np.diff(closure, axis=1) >= 0
    labels = np.where(rising, np.where(above, 0, 1), np.where(above, 3, 2))
    with np.load(sealed, allow_pickle=False) as frozen:
        matrix = frozen["predictions"].astype(float)
        methods = list(map(str, frozen["methods"]))
        coefs = json.loads(frozen["mixing_coefficients_json"].item())
        families = frozen["family"]
        if len(data) != len(matrix):
            raise ValueError("Inconsistent cycle count")
        correct = np.asarray([r[-1] for r in lookup])
        if not np.array_equal(frozen["q4"], np.repeat(correct, 2)):
            raise ValueError("Check Q44A artifact version, metadata layout differs")
        if not np.array_equal(frozen["q4"][:len(data)], [r[-2] for r in lookup]):
            raise ValueError("Q44A CSV and seal differ")
        groups = defaultdict(int)
        max_diff = 0.0
        for i, r in enumerate(data):
            s, p = int(r["seed"]), int(r["pair_index"])
            fourth = int(correct[i])
            sl = slice(int(r["q4_start"]), int(r["q4_end"])+1)
            if not np.all(labels[s, sl, p] == fourth):
                raise ValueError(f"Q4 disagrees with the recorded scalar signal at cycle {i}")
            def quadrant(j):
                start, end = int(r[f"q{j}_start"]), int(r[f"q{j}_end"])
                return connected[s, start:end+1, p].mean(axis=0, dtype=float)
            x, y, z, actual = map(quadrant, (1, 2, 3, 4))
            d, v = x-y, z-y
            denom = (d*d).sum()
            other = v - d*(v*d).sum()/denom if denom > 1e-12 else np.zeros_like(v)
            key = repr((str(families[i]), fourth))
            groups[key] += 1
            alpha, beta = coefs[key]
            reconstructed = z + alpha*d + beta*other
            delta = np.max(np.abs(reconstructed - matrix[i, methods.index("ara_mixing")]))
            max_diff = max(max_diff, delta)
            errors = np.linalg.norm(matrix[i] - actual, axis=(1,2)) / (float(r["lineage_scale"]) + 1e-12)
            for method, error in zip(methods, errors):
                check_equal(error, r[method+"_scaled_error"])
        if dict(groups) != report["sample"]["evaluation_group_counts"]:
            raise ValueError("Group counts differ")
        print(f"  Hash and group counts matched. Largest prediction difference {max_diff:.3g}")
        check_equal(max_diff, 0, tolerance=1e-7)
    if export_lookup:
        # Exclusive creation. Historical research files and earlier exports remain untouched.
        with destination.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["cycle_id", "seed", "pair_index", "q4_as_exported", "q4_verified"])
            writer.writerows(lookup)
        print(f"Wrote {destination.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrices", action="store_true", help="Use the saved Q44A NumPy arrays as well")
    parser.add_argument("--export-lookup", action="store_true", help="After matrix checks, create the Terra lookup once")
    args = parser.parse_args()
    orbit()
    lens_direction()
    delays()
    connection_readings()
    q44a(args.matrices, args.export_lookup)
