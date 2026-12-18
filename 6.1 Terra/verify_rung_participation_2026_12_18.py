"""Read-only reconstruction of T400/T406 and the T481B spring shares.

No new event fits. Python standard library, run with python -B.
"""
from bisect import bisect_right
import csv
from itertools import accumulate
from pathlib import Path
from statistics import median


ANALYSIS = Path(__file__).resolve().parents[1] / "analysis"
MU = ANALYSIS / "muon"
T400 = MU / "T400_nested_child_window_population_to_event"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def linear(x, y, value):
    """T406's two-neighbour interpolation, extending the end segments."""
    j = min(len(x) - 1, max(1, bisect_right(x, value)))
    f = (value - x[j - 1]) / (x[j] - x[j - 1])
    return y[j - 1] + f * (y[j] - y[j - 1])


def leave_one_out(x, y):
    assert len(set(x)) == len(x) == len(y)
    predictions = []
    for i, value in enumerate(x):
        pairs = sorted((a, b) for j, (a, b) in enumerate(zip(x, y)) if i != j)
        xx, yy = zip(*pairs)
        predictions.append(linear(xx, yy, value))
    return predictions


def audit_muon():
    waves = read(MU / "T398_population_neutrino_wave_overlap/T398_NATIVE_WAVE_OVERLAP.csv")
    source = {r["salt"]: r for r in read(T400 / "T400_REPEATED_SPLITS.csv")}
    rows = read(MU / "T406_grandchild_quarter_completion/T406_SPLIT_RESULTS.csv")
    time = [float(r["time_us"]) for r in waves]

    def normalize(key):
        values = [float(r[key]) for r in waves]
        total = sum(values)
        return [v / total for v in values]

    prompt = normalize("prompt_fitted_events_per_native_ns")
    delayed = normalize("delayed_total_fitted_events_per_native_ns")
    peak_time = time[delayed.index(max(delayed))]
    q, recovered, x, widths, precrest = [], [], [], [], []
    for row in rows:
        raw = source[row["salt"]]
        np, nd = float(raw["n_prompt"]), float(raw["n_delayed"])
        q.append(np / (np + nd))
        assert abs(q[-1] - float(row["prompt_participation"])) < 1e-12
        left, right = float(raw["left_time_us"]), float(raw["right_time_us"])
        assert time[0] < left < peak_time < right < time[-1]
        # Invert equality of the fitted prompt and delayed rates.
        a, b = linear(time, prompt, left), linear(time, delayed, left)
        recovered.append(b / (a + b))
        weight = recovered[-1]
        parent = list(accumulate(2 * (weight*p + (1-weight)*d)
                                 for p, d in zip(prompt, delayed)))
        start, crest, end = [linear(time, parent, t) for t in (left, peak_time, right)]
        x.append(float(row["observed_child_crest"]))
        widths.append((end-start) / 2)
        precrest.append((crest-start) / 2)
        assert abs(precrest[-1] - widths[-1]*x[-1]/2) < 1e-12
        if row["salt"] == "400":
            print("Primary parent coordinates (L, peak, R)", start, crest, end)
            print("Primary local crest, prompt share", x[-1], weight)
            print("Parent Te-ARA (pre-crest, post-crest, outside)",
                  crest-start, end-crest, 2-(end-start))
            # Two interior readings from the recorded child reconstruct its width.
            curve = read(T400 / "T400_LOCAL_CHILD_CURVE.csv")
            def delta(key):
                return float(curve[-1][key]) - float(curve[0][key])
            ratio = delta("parent_ara") / delta("local_child_ara")
            assert abs(ratio - widths[-1]) < 1e-12
            print("Share from two interior landmarks", ratio)

    errors = [abs(v-w) for v, w in zip(q, recovered)]
    print("Number of splits, largest equality inversion error", len(rows), max(errors))
    assert max(errors) < 1e-12
    for label, series in (("crest", x), ("child share", widths),
                          ("pre-crest share of parent", precrest)):
        print(label, "min, median, max", min(series), median(series), max(series))
    print("Crests above .75", sum(v > .75 for v in x))
    forward = leave_one_out(q, x)
    assert max(abs(v - float(row["loo_predicted_child_crest"]))
               for row, v in zip(rows, forward)) < 1e-12
    reverse = leave_one_out(x, q)
    quarter = leave_one_out([(v - .5) / .25 for v in x], q)
    assert max(abs(a-b) for a, b in zip(reverse, quarter)) < 1e-12
    errors = [100 * abs(v-w) for v, w in zip(q, reverse)]
    print("Reverse median/max absolute error in percentage points", median(errors), max(errors))


def audit_spring():
    data = read(ANALYSIS / "coupled_springs/T481B_static_feasibility/static_results.csv")
    print("mesh, layout, offset, child centre, second grandchild centre,"
          " 1-2 and 3-4 as % of half, 3-4 as % of whole, fixed-location error in pp")
    fixed_errors = []
    for row in data:
        u, v = (float(row[key]) / 100 for key in ("q1_pct", "q2_pct"))
        # Lengths on this diameter are proportional to stored energy.
        child = (0 + 2*(u+v)) / 2
        grandchild = (2*u + 2*(u+v)) / 2
        outer = grandchild - child
        inner = 2*child - grandchild
        assert abs(outer-u) < 1e-12 and abs(inner-v) < 1e-12
        # Fixed turn positions put the centres at 0.50 and 0.75 in every case.
        fixed_errors.append(100*abs((2*.5-.75)-v))
        if row["mesh"] == "96":
            print(row["mesh"], row["layout"], row["offset_um"],
                  f"{child:.5f} {grandchild:.5f} {outer/child:.2%} {inner/child:.2%}"
                  f" {inner:.2%} {fixed_errors[-1]:.3f}")
    print("Spring rows, worst fixed-location error (percentage points)",
          len(data), max(fixed_errors))


if __name__ == "__main__":
    audit_muon()
    audit_spring()
