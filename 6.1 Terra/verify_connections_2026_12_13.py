"""Recount saved Q33B–Q35 choices and read the original Q40C example.

Read-only. No new simulations, model selection, forecasts or changes to the
frozen records. Requires numpy and h5py. See the companion note for scope.
"""

import argparse
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
from statistics import median
from zipfile import ZipFile

import h5py
import numpy as np

Q = Path(__file__).resolve().parents[1] / "analysis" / "quantum"
DATA = Q / "public_data" / "q40_return_flow_inhomo_v1_greedy"
PAIRS = tuple(itertools.combinations(range(12), 2))
CROSS = ((1, 5), (1, 6), (2, 5), (2, 6))


def only(pattern):
    (path,) = Q.glob(pattern)
    return path


def stored(name):
    return json.loads(only(name).read_text(encoding="utf-8-sig"))


def recount_events(key):
    exact, sibling, timing = [], [], []
    with gzip.open(only(f"Q{key}_*EVENTS.csv.gz"), "rt", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["split"] != "evaluation":
                continue
            assert float(r["exact_start_z"]) <= float(r["sibling_start_z"])
            assert float(r["source_release"]) > 0
            assert float(r["structural_path"]) == 3.5
            exact.append(float(r["exact_flow"]))
            sibling.append(float(r["sibling_flow"]))
            if r["time_flow"]:
                timing.append(float(r["time_flow"]))
    return {label: {"n": len(v), "positive": sum(x > 0 for x in v) / len(v),
                    "median": median(v)}
            for label, v in (("boundary", exact), ("sibling", sibling), ("shifted", timing))}


def counterparts():
    # One development choice per (seed, source). Each node is a PAIR.
    with only("Q35_*CANDIDATES.csv").open(encoding="utf-8-sig") as fh:
        choices = list(csv.DictReader(fh))
    graph = {(int(r["seed"]), int(r["source_pair"])):
             (int(r["counterpart_pair"]), int(r["lag"])) for r in choices}
    diag = stored("Q35_POST_RESULT_ALL_LOOP_DIAGNOSTIC.json")
    assert len(choices) == len(graph) == diag["candidate_lineages"]
    assert all((s, j) in graph and i != j for (s, i), (j, lag) in graph.items())
    loops = set()
    for seed, start in graph:
        # Discard the lead-in, then identify rotations of the same directed loop.
        path = []
        i = start
        while i not in path:
            path.append(i)
            i = graph[seed, i][0]
        cycle = path[path.index(i):]
        k = cycle.index(min(cycle))
        loops.add((seed, tuple(cycle[k:] + cycle[:k])))
    delays = Counter(sum(graph[s, i][1] for i in loop)
                     for s, loop in loops if len(loop) == 4)
    first = min((s, loop) for s, loop in loops if len(loop) == 4)
    assert first == (5, (13, 31, 38, 19))
    with gzip.open(only("Q35_*TRACKS.csv.gz"), "rt", encoding="utf-8-sig") as fh:
        tracks = list(csv.DictReader(fh))
    return {
        "all_choices": len(choices),
        "seam_eligible": len(tracks),
        "lag_zero": sum(d == 0 for _, d in graph.values()),
        "different_endpoints": sum(not (set(PAIRS[i]) & set(PAIRS[j]))
                                   for (_, i), (j, _) in graph.items()),
        "distinct_destinations": len({(s, j) for (s, _), (j, _) in graph.items()}),
        "mutual_directed_choices": sum(graph[s, j][0] == i
                                      for (s, i), (j, _) in graph.items()),
        "cycles": len(loops), "by_length": dict(sorted(Counter(len(c) for _, c in loops).items())),
        "four_cycle_total_lags": dict(sorted(delays.items())),
        "first_four_cycle_seed_5": [(PAIRS[i], graph[5, i][1]) for i in first[1]],
        "opposition_eligible": median(float(r["exact_opposition"]) for r in tracks),
        "opposition_all_in_posthoc_report": diag["summary"]["exact"]["median_opposition"],
    }


def digest(fh, algorithm):
    h = hashlib.new(algorithm)
    for chunk in iter(lambda: fh.read(2**20), b""):
        h.update(chunk)
    return h.hexdigest()


def verify_file(name, path, source):
    with name.open("rb") as fh:
        assert digest(fh, "md5") == source["archive_md5"]
    with ZipFile(name) as z:
        (member,) = (s for s in z.namelist() if Path(s).name == path.name)
        with z.open(member) as fh:
            archived = digest(fh, "sha256")
    with path.open("rb") as fh:
        assert digest(fh, "sha256") == archived
    return archived


def component(rho):
    # The selected matrices have only diagonal entries and real 01/10 coherence.
    assert np.max(np.abs(rho.imag)) < 1e-12
    a, b, c, d = rho.diagonal().real
    xx = 2 * rho[1, 2].real
    expected = np.diag([a, b, c, d])
    expected[1, 2] = expected[2, 1] = xx / 2
    assert np.allclose(rho, expected, atol=1e-12, rtol=0)
    zz = (a - b - c + d) - (a + b - c - d) * (a - b + c - d)
    return zz, np.cbrt(abs(xx * xx * zz))


def read_case(check_source):
    meta = stored("Q40_RETURN_FLOW_RELATION_REVERSAL_RESULTS.json")
    source = meta["source"]
    sample = stored("Q40C_POST_RESULT_DOUBLE_HELIX_RESULTS.json")["sample"]
    index = sample["pair_index"]
    assert sample["seed"] == 0 and PAIRS[index] == tuple(sample["pair"]) == (2, 5)
    assert sample["evaluation_slice"] == [250, 499]
    zip_name = DATA / source["archive"]
    path = zip_name.with_suffix("")
    result = {}
    if check_source:
        result["hdf5_sha256"] = verify_file(zip_name, path, source)
    root = f'12 qubits/{source["branch"]}/unitary energy subspace 1/unitary seed 0/ordering seed greedy'
    with h5py.File(path, "r") as f:
        g = f[root]
        orders = np.array(g["previous_order/orders_list/data"])
        assert orders.shape == (499, 6, 2)
        direct = [t for t, matching in enumerate(orders)
                  if any(set(p) == {2, 5} for p in matching)]
        changes = np.flatnonzero(np.any(orders[1:] != orders[:-1], axis=(1, 2))) + 1
        assert direct == [2] and changes[-1] == 20
        assert all(i in list(map(tuple, orders[20])) for i in ((1, 2), (5, 6)))
        result.update(direct_transition_starts=direct, fixed_from=int(changes[-1]),
                      last_matching=orders[-1].tolist(), fixed_count=len(orders)-int(changes[-1]))
        saved = np.load(DATA / "q40_connected_cache.npy", mmap_mode="r")[0]
        with np.load(DATA / "q40_derived_cache.npz") as d:
            recorded = d["closure"][0]
            assert list(d["pairs"][index]) == [2, 5]
        details = []
        for t in range(250, 266):
            group = g[f"two_qubit_dms/{t}"]
            z, raw = [], []
            for pair in CROSS:
                mat = np.asarray(group[str(pair)][()], dtype=np.complex128)
                tr = float(np.trace(mat).real)
                native_z, native_h = component(mat)
                unit_z, unit_h = component(mat / tr)
                j = PAIRS.index(pair)
                assert abs(native_z - saved[t, j, 2, 2]) < 1e-9
                assert abs(native_h - recorded[t, j]) < 1e-9
                z.append(float(unit_z))
                raw.append(float(native_z))
                if pair == (2, 5):
                    focal = dict(trace=tr, archived_zz=float(native_z),
                                 archived_h=float(native_h), unit_h=float(unit_h),
                                 unit_xx=float(2 * mat[1, 2].real / tr))
            a, b, c, d = z
            u, v, j = (a+b-c-d)/2, (a-b+c-d)/2, (a-b-c+d)/2
            assert abs(sum(z)/4 + (-u+v-j)/2 - c) < 1e-15
            details.append(dict(t=t, cross=z, total=sum(z), U=u, V=v, J=j,
                                raw_total=sum(raw), **focal))
    total = np.array([r["total"] for r in details])
    at_256 = details[6]["cross"]
    recovered = total[0] - (at_256[0]+at_256[1]+at_256[3])
    result.update(total_range=[float(min(total)), float(max(total))],
                  max_minus_min=float(np.ptp(total)), from_250_at_256=float(recovered),
                  archived_unit_at_256=at_256[2],
                  magnitude_ratio_251_to_256=abs(details[1]["cross"][2]/at_256[2]))
    # Arithmetic check of the gate-derived identities, no fitted frequency.
    for label, multiplier in [("U", 1), ("V", 1), ("J", 2)]:
        values = np.array([r[label] for r in details])
        if label == "J":
            values = np.diff(values)  # The constant contribution cancels.
        omega = multiplier * 2 * np.pi / 15
        residual = values[2:] + values[:-2] - 2 * np.cos(omega) * values[1:-1]
        result[label + "_max_recurrence_residual"] = float(np.max(np.abs(residual)))
    result["rows"] = details
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-source", action="store_true",
                        help="Compare the local HDF5 with the published ZIP and its recorded MD5.")
    parser.add_argument("--case-only", action="store_true", help="Skip Q33B, Q34 and Q35.")
    args = parser.parse_args()
    report = {} if args.case_only else {"Q33B": recount_events("33B"),
                                        "Q34": recount_events(34), "Q35": counterparts()}
    report["Q40C_example"] = read_case(args.check_source)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
