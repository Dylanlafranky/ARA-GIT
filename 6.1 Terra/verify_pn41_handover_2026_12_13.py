"""Read-only verification of the two published PN41 regions. Python 3.10+, NumPy.

Default prints counts and checks the archived decisions. --counts prints
a corrected CSV. --paths prints each transition and its reconstruction.
No additional prime regions are evaluated.
"""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import sqrt, isqrt
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "analysis/primes/PN41_PRIME_THALWEG_PHI_RESULTS.json"
REF = dict(phi_mirror=(3-sqrt(5))/2, quarter=0.25, third=1/3, two_fifths=0.4, half=0.5)


def recover(previous_width, short, long, retained):
    """No knowledge of which of the current gaps is on the left."""
    if short == long:
        return "symmetric", short
    if short < previous_width:
        return "width", long
    if short == previous_width:
        return ("retained", short) if retained else ("moved", long)
    return "unresolved", None


def primes_to(n):
    flags = bytearray([1]) * (n+1)
    flags[:2] = b"\0\0"
    for p in range(2, isqrt(n)+1):
        if flags[p]:
            flags[p*p::p] = bytes((n-p*p)//p+1)
    return [p for p, flag in enumerate(flags) if flag]


def revisit(name, data, mode, writer):
    summary = data["summary"]
    ev = data["event_rows"]
    by_anchor = defaultdict(list)
    for row in ev:
        by_anchor[row["anchor"]].append(row)
    lo, hi = data["interval"]
    assert [a["anchor"] for a in data["anchor_rows"]] == list(range(lo+250, hi, 1000))
    bound = isqrt(max(a["final_prime"] for a in data["anchor_rows"]))
    primes = primes_to(bound)

    def factor(x):
        for p in primes:
            if p*p > x:
                break
            if x % p == 0:
                return p
        return None

    def next_open(x, direction, gate):
        while True:
            x += direction
            # All these candidate values greatly exceed every gate.
            for p in primes:
                if p > gate:
                    return x
                if x % p == 0:
                    break
            else:
                return x

    sides = defaultdict(Counter)
    types, gates, scale, thirds = Counter(), Counter(), Counter(), Counter()
    weighted = Counter()
    legacy_float = Counter()
    samples = []
    for info in data["anchor_rows"]:
        anchor = info["anchor"]
        rows = by_anchor[anchor]
        assert len(rows) == info["handover_events"]
        prev = None
        candidate = anchor + 1
        assert candidate == info["initial_candidate"] and candidate % 2 == 1
        folds = []
        for idx, e in enumerate(rows, 1):
            g = factor(candidate)
            assert g == e["gate"] and g is not None and e["event_index"] == idx
            left, right = next_open(candidate,-1,g), next_open(candidate,1,g)
            assert [left,candidate,right] == [e["left_survivor"], e["killed_candidate"], e["right_survivor"]]
            a, b, d = candidate-left, right-candidate, right-left
            assert [a,b,d] == [e["left_gap"],e["right_gap"],e["full_gap"]]
            short, long = sorted((a,b))
            m = Fraction(short,d)
            folds.append(float(m))
            weighted[m] += Fraction(1,len(rows))
            s = a/d
            assert min(s,1-s) == e["folded_split"]
            legacy_float[e["folded_split"]] += 1
            sides[m]["left_short" if a<b else "right_short" if b<a else "equal"] += 1
            gates[g] += 1
            if prev is not None:
                old_left, old_width, last_gate = prev
                assert g > last_gate and old_left >= left
                assert a == old_width + (old_left - left)
                # A declared length dissection in this one archive.
                back = old_left - left
                x = Fraction(2*a,d)
                growth = Fraction(d,old_width)
                assert x*growth == 2 + Fraction(2*back,old_width)
                assert Fraction(2*old_width,d)+Fraction(2*back,d)+Fraction(2*b,d) == 2
                scale[(x==1,growth==2)] += 1
                if not back:
                    assert (x==1) == (growth==2)
                    if m==Fraction(1,3):
                        thirds[growth] += 1
                status, answer = recover(old_width, short, long, old_left == left)
                types[status] += 1
                if answer is not None:
                    assert answer == a
                if mode == "paths":
                    writer.writerow([name,anchor,idx,old_width,d,str(m),int(old_left==left),
                                     status,answer,a,b,left,candidate,right,g,
                                     back,str(x),str(growth),str(Fraction(2*old_width,d))])
            prev = left,d,g
            candidate = right
        assert candidate == info["final_prime"] and not factor(candidate)
        if folds:
            samples.append(np.asarray(folds))
    assert len(samples) == summary["anchors_with_handover"]
    assert sum(v.total() for v in sides.values()) == len(ev) == summary["handover_events"]
    assert types.total() == len(ev) - len(samples)
    original = summary["folded_split_distribution"]
    # Reproduce the original float-key overwrite separately from the integer count.
    assert {format(v,".12g"):legacy_float[v] for v in sorted(legacy_float)} == original
    assert len(sides) == len(original)
    lost = 0
    changed = 0
    for m, counts in sorted(sides.items()):
        old = original[format(float(m),".12g")]
        delta = counts.total() - old
        assert delta >= 0
        lost += delta
        changed += int(delta != 0)
        if mode == "counts":
            writer.writerow([name, m.numerator, m.denominator, format(float(m),".12g"),
                             counts["left_short"],counts["equal"],counts["right_short"],
                             counts.total(), old, delta])
    assert sum(original.values()) + lost == len(ev)
    if mode != "summary":
        return

    print(name, "events", len(ev), "exported", sum(original.values()), "lost", lost,
          "affected bins", changed, "third", sides[Fraction(1,3)])
    print("gate 3", gates[3], "gate 5", gates[5], "half", sides[Fraction(1,2)].total(),
          "transitions", types)
    print("(balanced, doubled)",scale,"growth on retained thirds",thirds)
    print("oriented 4,2 and reverse",
          [sum((e["left_gap"],e["right_gap"]) == pair for e in ev) for pair in [(4,2),(2,4)]])
    # Preserve the frozen equal-anchor means. Recompute from exact folded integer ratios.
    distances, occupancy = {}, {}
    for label, x in REF.items():
        scores = np.array([abs(v-x).mean() for v in samples])
        distances[label] = scores
        occupancy[label] = np.mean([(abs(v-x)<=.025).mean() for v in samples])
        np.testing.assert_allclose(scores.mean(), summary["mean_absolute_distance_by_landmark"][label],
                                   rtol=0, atol=1e-13)
        np.testing.assert_allclose(occupancy[label], summary["occupancy_within_0_025_by_landmark"][label],
                                   rtol=0, atol=1e-13)
    grid = np.arange(.05,.5001,.001)
    weights = np.array([float(z) for z in weighted.values()])
    folds = np.array(list(map(float,weighted)))
    loss = abs(grid[:,None]-folds) @ weights / weights.sum()
    np.testing.assert_allclose([grid[loss.argmin()],loss.min()],
                               [summary["grid_optimum"]["landmark"],
                                summary["grid_optimum"]["mean_absolute_distance"]], atol=1e-13, rtol=0)
    before = sum(z for m,z in weighted.items() if m < Fraction(1,3))/weighted.total()
    through = before + weighted[Fraction(1,3)]/weighted.total()
    assert before < Fraction(1,2) < through
    assert min(distances,key=lambda s:distances[s].mean()) == "third"
    assert max(occupancy,key=occupancy.get) == "half"
    deltas = distances["phi_mirror"] - distances["third"]
    boot = summary["phi_minus_best_control"]
    seed = {"A":4100000000, "B":4020000000}[name]
    assert boot["bootstrap_seed"] == seed and boot["bootstrap_count"] == 5000
    rng = np.random.default_rng(seed)
    sim = [deltas[rng.integers(0,len(deltas),len(deltas))].mean() for _ in range(5000)]
    bounds = np.quantile(sim,[.025,.975])
    np.testing.assert_allclose(bounds,boot["bootstrap_95_percent_interval"], rtol=0,atol=1e-13)
    print("weight below and through 1/3",float(before),float(through),
          "mean distances (third,phi)",distances["third"].mean(),distances["phi_mirror"].mean(),
          "grid",grid[loss.argmin()], "bootstrap",bounds)


def main():
    opts = argparse.ArgumentParser(description=__doc__)
    group = opts.add_mutually_exclusive_group()
    group.add_argument("--counts",action="store_true")
    group.add_argument("--paths",action="store_true")
    args = opts.parse_args()
    mode = "counts" if args.counts else "paths" if args.paths else "summary"
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if mode == "counts":
        writer.writerow(["region","numerator","denominator","folded_decimal","left_short","equal",
                         "right_short","exact_total","archived_total","missing_from_export"])
    if mode == "paths":
        writer.writerow(["region","anchor","event_index","previous_width","width","folded",
                         "previous_left_open","reason","recovered_left_gap","left_gap","right_gap",
                         "left_survivor","killed_candidate","right_survivor","gate",
                         "left_extension","oriented_x","growth","old_width_share_on_0_2"])
    for k,v in json.loads(SOURCE.read_text(encoding="utf-8-sig"))["targets"].items():
        revisit(k,v,mode,writer)


if __name__ == "__main__":
    main()
