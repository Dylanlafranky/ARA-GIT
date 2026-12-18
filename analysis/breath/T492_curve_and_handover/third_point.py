"""T492B. Follow-up on three heights, arrival direction and window choices."""
import numpy as np
from scipy.stats import rankdata

from curve import (MANIFEST, arch_scores, arches, patch_scores, pool, probes,
                   recordings, trailing, turns, write)


def midpoints(y, events):
    """Use only A, halfway in time, C to estimate how far the trace bows."""
    a, c = events[:, 5:7].astype(int).T
    mid = (y[(a+c)//2] + y[(a+c+1)//2]) / 2
    gap = np.abs(mid - (y[a]+y[c])/2)
    r = np.corrcoef(rankdata(gap), rankdata(events[:, 0]))[0, 1]
    test = events.copy()
    test[:, 0] = gap
    scores = arch_scores(test, 0)
    return dict(n_arch=len(events), midpoint_vs_bow=r,
                midpoint_vs_next=scores["bow_r"], adjusted_r=scores["adjusted_r"],
                shallow_over_deep=scores["shallow_over_deep"])


def split(rows):
    ref = patch_scores(rows, .05)
    out = dict(n_flat_arrivals=ref["n_arrive"], fewer_same=ref["other_same"]-ref["arrive_same"],
               reverse_gain=ref["reverse_gain"])
    for side, sign in (("rise", 1), ("fall", -1)):
        s = patch_scores(rows[rows[:, 2]*sign >= .10], .05)
        out["n_"+side] = s["n_arrive"]
        for key in ("reverse", "small", "same"):
            out[side+"_"+key] = s["arrive_"+key]
    out["rise_minus_fall"] = out["rise_reverse"] - out["fall_reverse"]
    assert out["n_fall"] + out["n_rise"] == out["n_flat_arrivals"]
    return out


def shorter(y, fs, rows):
    k = rows[:, 0].astype(int)*fs
    near, far = round(.3*fs), round(.6*fs)
    test = rows.copy()
    test[:, 2] = (y[k-near]-y[k-far]) / rows[:, 4]
    test[:, 3] = (y[k+far]-y[k+near]) / rows[:, 4]
    return test


def analyse():
    cycles, patches, summary = [], [], []
    for stage in MANIFEST:
        for rid, fs, raw in recordings(stage):
            y = trailing(raw, fs, .2)
            points = list(turns(y, fs, .2))
            for side in ("high", "low"):
                events, _ = arches(y, fs, points, side)
                cycles.append(dict(stage=stage, cut=side, record=rid, **midpoints(y, events)))
            rows = probes(y, fs)
            narrow = probes(trailing(raw, fs, .08), fs, .08)
            for name, p in (("original", rows), ("smooth80", narrow),
                            ("short", shorter(y, fs, rows))):
                patches.append(dict(stage=stage, cut=name, record=rid, **split(p)))
        for side in ("high", "low"):
            summary.extend(pool(cycles, stage, side))
        for name in ("original", "smooth80", "short"):
            summary.extend(pool(patches, stage, name))
        print("Checked three points and direction", stage, flush=True)
    write("midpoints.csv", cycles)
    write("direction.csv", patches)
    write("followup.csv", summary)


if __name__ == "__main__":
    analyse()

