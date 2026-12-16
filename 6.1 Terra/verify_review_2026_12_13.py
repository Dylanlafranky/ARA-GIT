"""Recheck selected ARA review numbers from already opened records.

Python 3.10+, standard library by default. Read-only. Run from any directory.
Optional --enso uses NumPy, SciPy and the local IOD_NOAA directory.
Optional --binary uses NumPy, SciPy, h5py and the local T435 data.
No new targets, parameter searches over outcomes, simulations or downloads.
The checks begin at different levels of the evidence chain. See the review.
"""
import csv
import hashlib
import itertools
import json
import math
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, median, pstdev

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "analysis"
Q = DATA / "quantum"
P = DATA / "primes"
LADDER = DATA / "physics_ladder"
HISTORY = DATA / "prime_irrationality_history"


def one(folder, pattern):
    match, = folder.glob(pattern)
    return match


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def saved(number, suffix):
    return table(one(DATA / "irrationality_di_ara", f"T{number}_*/results/T{number}_{suffix}.csv"))


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_fingerprints():
    checks = {}
    for pattern in ("Q16*PROTOCOL_v2*.sha256", "Q25*PROTOCOL*.sha256", "Q25*PREDICTIONS.sha256"):
        digest, name = one(Q, pattern).read_text(encoding="utf-8-sig").split()
        checks[Q / name.lstrip("*")] = digest
    pn = load(P / "PN26_TARGET_FREEZE_MANIFEST.json")["hashes"]
    checks[one(P, "PN26*PROTOCOL*md")] = pn["protocol_sha256"]
    checks[one(P, "pn26*py")] = pn["primary_sha256"]
    checks[P / "validate_pn26_dominant_parent_ridge_locator.py"] = pn["validator_sha256"]
    for filename, digest in load(HISTORY / "freeze_manifest.json")["files"].items():
        checks[ROOT / filename] = digest
    for path, digest in checks.items():
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Byte mismatch {path}")
    print(f"SHA256 matches {len(checks)} local references. This does not verify timing.")


def quantum():
    # Q16. Reconstruct the two axes from saved current counts and development labels.
    blocks = defaultdict(dict)
    for r in table(one(Q, "Q16*RECORDS.csv")):
        a, b = int(r["above"]), int(r["below"])
        require(a+b > 0 and a+b+int(r["ties"]) == int(r["samples"]), "Q16 counts")
        v = 2*a/(a+b)
        require(abs(v-float(r["ara_x"])) < 1e-12, "Q16 coordinate")
        blocks[r["split"], int(r["child"][1:], 2), r["record_index"]][r["cut"]] = v
    cuts = sorted(next(iter(blocks.values())))
    require(len(cuts) == 45 and all(sorted(d) == cuts for d in blocks.values()), "Q16 cuts")
    train = defaultdict(list)
    test = []
    for (split, label, _), raw in blocks.items():
        v = [raw[c] for c in cuts]
        if split == "development":
            train[label].append(v)
        else:
            require(split == "holdout", "Q16 split")
            test.append((label, v))
    require(Counter(i for i, v in test) == {i: 40 for i in range(4)}, "Q16 balance")
    means = [[fmean(col) for col in zip(*train[i])] for i in range(4)]
    center = [fmean(col) for col in zip(*means)]
    u = [(a+b-c-d)/2 for a,b,c,d in zip(*means)]
    v = [(a-b+c-d)/2 for a,b,c,d in zip(*means)]
    correct = nearest = 0
    for label, row in test:
        scores = [sum((x-m)*a for x,m,a in zip(row, center, axis)) for axis in (u,v)]
        correct += 2*(scores[0] < 0) + (scores[1] < 0) == label
        nearest += min(range(4), key=lambda j: math.dist(row, means[j])) == label
    print("Q16 two axes, nearest centroid, total", correct, nearest, len(test))

    # Q25. Link the sealed predictions back to final outcomes by case.
    predictions = load(one(Q, "Q25*PREDICTIONS.json"))["predictions"]
    sealed = {x["case_id"]: x["ara_prediction_connected"] for x in predictions}
    scores = list(table(one(Q, "Q25*PREDICTIONS.csv")))
    require(len(sealed) == len(scores) == 81 and {r["case_id"] for r in scores} == set(sealed),
            "Q25 case set")
    for r in scores:
        require(abs(sealed[r["case_id"]]-float(r["ara_prediction_connected"])) < 1e-12, "Q25 seal")
    primary = [r for r in scores if r["group"] == "primary"]
    paired = [r for r in primary if r["physical_midpoint_prediction_connected"]]
    for group, models in [(primary, ["ara", "ridge", "mean8"]), (paired, ["ara", "physical_midpoint"])]:
        for m in models:
            errors = [abs(float(r["target_connected"])-float(r[m+"_prediction_connected"])) for r in group]
            print("Q25", len(group), m, "MAE", round(fmean(errors), 7))


def primes():
    # Rebuild exactly the three PN26 windows. No next-prime library or private cases.
    manifest = load(P / "PN26_TARGET_FREEZE_MANIFEST.json")["parameters"]
    windows = manifest["target_ranges"]
    cap = math.isqrt(2*max(low for name, low, high, seed in windows))
    sieve = bytearray([1])*(cap+1)
    for n in range(2, math.isqrt(cap)+1):
        if sieve[n]:
            sieve[n*n::n] = bytes((cap-n*n)//n+1)
    small = [n for n in range(2, cap+1) if sieve[n]]
    predictions = list(table(one(P, "PN26*PREDICTIONS.csv")))
    labels = {int(r["anchor"]): int(r["actual_next_prime"]) for r in table(one(P, "PN26*V1_1.csv"))}
    require(len(set(int(r["anchor"]) for r in predictions)) == len(predictions) == len(labels) == 6000,
            "PN26 anchors")
    hits = [0, 0, 0]
    wheel_hits = 0
    for name, low, high, _ in windows:
        ps = small[:bisect_right(small, math.isqrt(2*low))]
        logs = list(itertools.accumulate(map(math.log, ps)))
        k = 1+min(range(len(logs)), key=lambda i: abs(logs[i]-logs[-1]/2))
        stop = high+manifest["maximum_offset"]
        require(stop <= 2*low, "PN26 sieve coverage")
        mask = bytearray([1])*(stop-low)
        for i, p in enumerate(ps, start=1):
            start = (-low) % p
            if start < len(mask):
                mask[start::p] = bytes(1+(len(mask)-1-start)//p)
            if p == 29:
                wheel = [low+j for j, flag in enumerate(mask) if flag]
            if i == k:
                quiet = [low+j for j, flag in enumerate(mask) if flag]
        actual = [low+j for j, flag in enumerate(mask) if flag]
        subset = [r for r in predictions if r["cohort"] == name]
        require(len(subset) == 2000, "PN26 cohort")
        for r in subset:
            n = int(r["anchor"])
            require(low <= n < high, "PN26 range")
            truth = actual[bisect_right(actual, n)]
            j, w = bisect_right(quiet, n), bisect_right(wheel, n)
            require(quiet[j:j+3] == [int(r[f"phase_a_candidate_{i}"]) for i in (1,2,3)], "PN26 list")
            require(truth == labels[n], "PN26 target")
            wheel_hits += truth in wheel[w:w+3]
            for ix in range(3):
                hits[ix] += truth in quiet[j:j+ix+1]
        print("PN26", name, "lower primes used", k, "of", len(ps))
    print("PN26 cumulative hits", hits, "of 6000. Wheel top three", wheel_hits)
    # T477. Summarize the original 99 orderings and the intact data, without resampling.
    by_control = defaultdict(list)
    for r in table(HISTORY / "results" / "all_measurements.csv"):
        if int(r["H"]) == 512 and int(r["q"]) != 2:
            require(r["null_floor"] == "False" and r["constant"] == "False", "T477 eligibility")
            by_control[int(r["control"])].append(r)
    require(len(by_control) == 100 and all(len(g) == 30 for g in by_control.values()), "T477 groups")
    intact = by_control.pop(0)
    observed = median(float(r["x_r"]) for r in intact)
    null = [median(float(r["x_r"]) for r in group) for group in by_control.values()]
    rank = (1+sum(v <= observed for v in null))/(1+len(null))
    print("T477 median x_R, shuffled median, rank", observed, median(null), rank)
    print("T477 local wins", sum(float(r["local_loss"]) < float(r["persistence_loss"]) for r in intact),
          "of 30. Median loss/null local, persistence",
          *[median(float(r[f]) for r in intact) for f in ("local_ratio", "persistence_ratio")])


def physics():
    # Only the published subset of the three analytic examples is read here.
    diffs = []
    for r in table(one(LADDER, "ARA_CHILD*BOUNDED*csv")):
        l, i, h = [float(r["flux_"+side]) for side in ("left", "interface", "right")]
        inward_total = max(l,0)+abs(i)+max(-h,0)
        outward_total = max(-l,0)+abs(i)+max(h,0)
        parent = 2*(outward_total-abs(i))/(inward_total+outward_total-2*abs(i))
        diffs.append(abs(parent-float(r["parent_ara_direct"])))
    print("Shared boundary", len(diffs), "saved examples, max absolute error", max(diffs))
    selected = [r for r in table(one(DATA / "electromagnetism", "MX5*CELLS.csv"))
                if int(r["active_interior"])]
    def vector(prefix):
        return [float(r[prefix+"_"+axis]) for r in selected for axis in "xyz"]
    def norm(a):
        return math.sqrt(math.fsum(v*v for v in a))
    target = vector("child_total")
    for method in ("child_ara", "flat_total", "first_moment_total"):
        model = vector(method)
        cosine = math.fsum(a*b for a,b in zip(model,target))/(norm(model)*norm(target))
        nrmse = math.dist(model,target)/(math.sqrt(len(target))*pstdev(target))
        print("MX5", len(selected), method, "cosine, NRMSE", cosine, nrmse)
    for k in ("x_species_ion", "species_pair_angle", "te_force_coherence"):
        finite = [float(r[k]) for r in selected if math.isfinite(float(r[k]))]
        print("MX5", k, "eligible nodes, median", len(finite), median(finite))
    sim = defaultdict(dict)
    for r in table(one(LADDER, "O2A3*TRIALS.csv")):
        if r["snr_db"] == "12" and r["model"] == "Open two-level probability":
            sim[r["method"]][r["replicate"]] = r
    ara, ref = sim["ara_fixed_lineage"], sim["causal_state_space"]
    require(ara.keys() == ref.keys() and len(ara) == 32, "O2-A3 pairs")
    for metric in ("nrmse", "integrated_error"):
        print("O2-A3", metric, "median ARA, state space, ARA wins",
              *[median(float(r[metric]) for r in method.values()) for method in (ara,ref)],
              sum(float(ara[j][metric]) < float(ref[j][metric]) for j in ara))


def orientation():
    # The raw sensitivity is informative here. No holdout w enters the norm estimate.
    records = []
    src = one(DATA / "irrationality_di_ara", "T447_*/source/MH_01_easy_state_groundtruth.csv")
    for row in table(src):
        clean = {name.strip(): value for name,value in row.items()}
        records.append((int(clean["#timestamp"]), [float(clean[f"q_RS_{k} []"]) for k in "wxyz"]))
    records.sort()
    require(len(records) == len(set(t for t,q in records)) == 36382, "T447 timestamp coverage")
    cut = int(.7*len(records))
    radius = median(math.hypot(*q) for t,q in records[:cut])
    errors = []
    for t, (w,x,y,z) in records[cut:]:
        pred = math.sqrt(max(0, radius**2-x*x-y*y-z*z))
        errors.append(abs(pred-abs(w)))
    print("T447 raw visible coordinates", len(errors), "rows, MAE in |w|", fmean(errors))


def curvature():
    # Fit the frozen forms from T467's depth and radius only. The sphere
    # squared radius-error derivative is monotone in S.
    stage = list(saved(467, "SOURCE_PROFILE"))
    def pairs(role):
        return [(float(r["dmax_m"]), float(r["rim_radius_m"])) for r in stage if r["split"] == role]
    dev, test = pairs("development"), pairs("holdout")
    require((len(dev), len(test)) == (10,5), "T469 cases")
    def sphere(h, s):
        return math.sqrt(h*(2*s-h))
    lo, hi = max(max(r,h/2) for h,r in dev)*(1+1e-9), 100
    for _ in range(80):
        s = (lo+hi)/2
        if sum(h*(1-r/sphere(h,s)) for h,r in dev) > 0:
            hi = s
        else:
            lo = s
    s = (lo+hi)/2
    k = load(one(DATA / "irrationality_di_ara", "T469_*/results/T469_PARAMETERS.json"))["paraboloid"]["k"]
    baseline = median(r for h,r in dev)
    preds = [sphere(h,s) for h,r in test]
    def rmse(y):
        return math.sqrt(fmean((p-r)**2 for p,(_,r) in zip(y,test)))
    err = rmse(preds)
    print("T469 S(m), max h/S", s, max(h/s for h,r in dev+test))
    print("T469 RMSE(m) sphere, saved paraboloid, no growth", err,
          rmse([math.sqrt(k*h) for h,r in test]), rmse([baseline]*len(test)))
    print("T469 as good or better pairings of 120", sum(rmse(p) <= err+1e-12 for p in itertools.permutations(preds)))


def forecasts():
    per_cell = defaultdict(lambda: defaultdict(list))
    for r in saved(453, "PREDICTIONS"):
        if r["outcome"] not in ("remaining_divisions", "remaining_hours"):
            continue
        key = (r["split"], r["outcome"], r["model"])
        per_cell[key][r["cell_key"]].append(abs(float(r["actual"])-float(r["prediction"])))
    for (split, outcome, model), unit in per_cell.items():
        print("T453", split, outcome, model, len(unit), "cell-weighted MAE",
              round(fmean(fmean(e) for e in unit.values()), 7))

    engine = defaultdict(list)
    trajectories = defaultdict(set)
    for r in saved(474, "HOLDOUT_PREDICTIONS"):
        method = r["model"]
        trajectories[method].add(r["trajectory"])
        engine[method].append((float(r["future_parent_coherence"])-float(r["prediction"]))**2)
    for model, errors in engine.items():
        print("T474", model, len(trajectories[model]), "trajectories", len(errors),
              "origins, pooled RMSE", round(math.sqrt(fmean(errors)), 7))


def batteries():
    folder = DATA / "battery_ara_application" / "results"
    weights = {int(r["seq"]): float(r["normalized_time_weight"]) for r in table(folder / "metric_weights.csv")}
    observed = defaultdict(lambda: defaultdict(dict))
    for r in table(folder / "waveform_states.csv"):
        observed[r["cell"]][int(r["check_index"])][int(r["seq"])] = float(r["voltage_V"])
    for cell, history in sorted(observed.items()):
        path = []
        for _, samples in sorted(history.items()):
            require(samples.keys() == weights.keys(), "T475 coverage")
            path.append([1000*(samples[j]-samples[0])*math.sqrt(w) for j,w in weights.items()])
        distance = math.dist(path[0],path[-1])
        length = sum(math.dist(a,b) for a,b in zip(path,path[1:]))
        print("T475", cell, len(path), "states. S D S-D (mV), % excess",
              *[round(v,4) for v in [length, distance, length-distance, 100*(1-distance/length)]])


def binary():
    """Re-score T435 waveform-only file against the previously opened SXS horizon data."""
    import h5py
    import numpy as np
    from scipy.stats import spearmanr

    folder = one(DATA / "irrationality_di_ara", "T435_*")
    out = folder / "results"
    receipt = dict(line.split() for line in (out / "T435_PREDICTION_SHA256.txt").read_text().splitlines())
    pred = out / "T435_WAVEFORM_ONLY_PREDICTION.npz"
    for key, path in (("protocol", folder / "T435_FROZEN_PROTOCOL.md"), ("prediction", pred)):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == receipt[key+"_sha256"], key)
    with h5py.File(folder / "data" / "SXS_BBH_0305_Lev6_Horizons.h5", "r") as source:
        a, b, c = (source[f"Ah{label}.dir/CoordCenterInertial.dat"][:] for label in "ABC")
    with np.load(pred, allow_pickle=False) as data:
        tp = data["time"]
        lower, upper = max(a[0,0], b[0,0], tp[0]), min(a[-1,0], b[-1,0], c[0,0], tp[-1])
        t = a[(a[:,0] >= lower) & (a[:,0] <= upper),0]
        vec = np.column_stack([np.interp(t, a[:,0], a[:,k])-np.interp(t, b[:,0], b[:,k])
                               for k in (1,2,3)])
        direction = np.arctan2(vec[:,1], vec[:,0])
        separation = np.linalg.norm(vec, axis=1)
        phase = np.interp(t, tp, data["parent_phase"])
        for factor in (.5, 1):
            # Magnitude removes a constant rotation. Doubling makes an unoriented axis.
            result = max(abs(np.mean(np.exp(2j*(direction+j*factor*phase)))) for j in (-1, 1))
            print("T435 phase factor, axis coherence", factor, result)
        for name in ("relation_ara", "relation_science"):
            print("T435", name, "rank correlation", spearmanr(np.interp(t,tp,data[name]), separation).statistic)
        handover = np.median(data["landmark_times"])
        cycle = np.pi/np.interp(handover, tp, data["cadence"])
        print("T435 handover error, allowed cycle", abs(handover-c[0,0]), cycle)


def enso_thread15():
    """Optional code audit on the original windows. Needs NumPy, SciPy and local DMI data."""
    import numpy as np
    from scipy.signal import butter, sosfilt

    source = ROOT / "TheFormula" / "Claude4.8"

    def monthly(path, minimum):
        values = {}
        for line in path.read_text().splitlines():
            fields = line.split()
            if len(fields) == 13 and len(fields[0]) == 4 and fields[0].isdigit():
                for month, value in enumerate(fields[1:], 1):
                    if float(value) > minimum:
                        values[f"{fields[0]}{month:02d}"] = float(value)
        return values

    def water(name):
        data = (source / name).read_text().splitlines()
        return {key: float(x)/1e14 for key, _, x in (s.split() for s in data if len(s.split()) == 3)
                if len(key) == 6 and key.isdigit()}

    with (source / "nino34_long_anom.csv").open(encoding="utf-8-sig") as f:
        nino = {date[:7].replace("-", ""): float(v) for date,v in csv.reader(f)
                if date[:4].isdigit() and float(v) > -99.989}
    soi = monthly(source / "soi.data", -99.989)
    iod = monthly(ROOT.parents[1] / "IOD_NOAA" / "dmi.had.long.data", -9990)
    west, east = water("wwv_west.dat"), water("wwv_east.dat")
    keys = sorted(nino.keys() & west.keys() & east.keys() & soi.keys() & iod.keys())
    ni, w, e, so, io = (np.array([d[k] for k in keys]) for d in (nino,west,east,soi,iod))
    cut = int(len(ni)/((1+math.sqrt(5))/2))
    print("Thread 15", keys[0], keys[cut], keys[-1], "first, test start, last")

    def standard(x):
        return (x-x[:cut].mean())/x[:cut].std()

    charge = w+e
    linear = np.column_stack([standard(charge), standard(np.diff(charge, prepend=charge[0]))])
    ara = 1+np.tanh(linear/2)
    sos = butter(2, [1.5/55, 2.5/55], btype="bandpass", output="sos")
    omega = 2*np.pi/55

    def run(h, center, extra):
        signal = sosfilt(sos, ni-center)
        velocity = np.diff(signal, prepend=signal[0])/omega
        angle = np.arctan2(-velocity, signal)+omega*h
        amp = np.hypot(signal, velocity)
        origin = np.arange(60, len(ni)-h)
        train, test = origin+h < cut, origin >= cut
        features = [ni[origin-lag] for lag in (1,2,3,6,12,24,48)]
        features += [x[origin] for x in (amp*np.cos(angle), amp*np.sin(angle), so, io)]
        features += [x[origin] for x in extra.T] if extra is not None else []
        x = np.column_stack(features)
        sd = x[train].std(axis=0)
        x = (x-x[train].mean(axis=0))/np.where(sd < 1e-9, 1, sd)
        y = ni[origin+h]-ni[origin]
        # Equivalent unpenalized intercept because all training features have mean zero.
        fit = x[train]
        coef = np.linalg.solve(fit.T @ fit + .1*np.eye(x.shape[1]), fit.T @ (y[train]-y[train].mean()))
        pred = ni[origin[test]]+y[train].mean()+x[test] @ coef
        return pred, np.corrcoef(pred, ni[origin[test]+h])[0,1]

    print("h, published-method r (base, linear, mirrored), train-mean r, max reflection delta")
    deltas = []
    for h in (3,6,9,12,18,24):
        modes = (None, linear, 2-ara)
        original = [run(h, ni.mean(), x) for x in modes]
        earlier = [run(h, ni[:cut].mean(), x)[1] for x in modes]
        deltas.extend(abs(x[1]-y) for x,y in zip(original, earlier))
        reflected, _ = run(h, ni.mean(), ara)
        print(h, [round(float(x[1]), 7) for x in original], [round(float(x), 7) for x in earlier],
              np.max(np.abs(reflected-original[-1][0])))

    print("Largest correlation change with training mean", max(deltas))


if __name__ == "__main__":
    check_fingerprints()
    quantum()
    primes()
    physics()
    orientation()
    curvature()
    forecasts()
    batteries()
    if "--enso" in sys.argv:
        enso_thread15()
    if "--binary" in sys.argv:
        binary()
