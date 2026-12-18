"""T492D. Fixed rules for f1 minutes 70–80, after fetching available records."""
import hashlib

import numpy as np

from curve import (ROOT, arch_scores, arches, probes, trailing, turns, write)
from exit_time import departures, describe
from fetch_f1 import CACHE, GROUP
from third_point import midpoints


def score(y, fs):
    p = probes(y, fs)
    events = departures(y, fs, p)
    info = {}
    for side, sign in (("all", 0), ("rise", 1), ("fall", -1)):
        subset = events if not sign else events[events[:, 1] == sign]
        flat = describe(subset[subset[:, 0] == 1])
        other = describe(subset[subset[:, 0] == 0])
        info["n_"+side+"_flat"] = flat["n_all"]
        info["n_"+side+"_other"] = other["n_all"]
        if not sign:
            info.update(n_small=flat["n_small"], delayed=flat["small_later_opposite"],
                        same_3=flat["same_3"], waiting_3=flat["waiting_3"])
        for t in (".3", ".6", ".9", "1.5", "2", "3") if not sign else (".9", "3"):
            suffix = "0"+t if t.startswith(".") else t
            key = "opposite_"+suffix
            info[side+"_flat_"+suffix] = flat[key]
            info[side+"_other_"+suffix] = other[key]
            info[side+"_gain_"+suffix] = flat[key] - other[key]
    info["rise_minus_fall_0.9"] = info["rise_flat_0.9"] - info["fall_flat_0.9"]
    events, skipped = arches(y, fs, list(turns(y, fs, .2)), "high")
    a = arch_scores(events, skipped)
    info.update(n_arch=a["n_arch"], excluded=a["excluded"],
                shallow_over_deep=a["shallow_over_deep"],
                midpoint_vs_bow=midpoints(y, events)["midpoint_vs_bow"],
                adjusted_r=a["adjusted_r"])
    return info


def check():
    files, rows, summary = [], [], []
    for rid in GROUP:
        path = CACHE / (rid+".npy")
        if not path.exists():
            print("No valid file for", rid)
            continue
        fs = len(np.load(ROOT / (rid+".npy"), allow_pickle=False))//600
        raw = np.load(path, allow_pickle=False)
        assert raw.shape == (600*fs,) and raw.dtype == np.int16
        files.append(dict(record=rid, fs=fs, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        rows.append(dict(record=rid, **score(trailing(raw, fs, .2), fs)))
    rng = np.random.default_rng(492)
    for key in list(rows[0])[1:]:
        x = np.array([row[key] for row in rows])
        x = x[np.isfinite(x)]
        low, high = np.quantile(rng.choice(x, (20000, len(x))).mean(axis=1), [.025, .975])
        counts = key.startswith("n_") or key == "excluded"
        summary.append(dict(measure=key, people=len(x), total=x.sum() if counts else "",
                            mean=x.mean(), lower=low, upper=high, positive=int(sum(x > 0))))
        if key == "all_gain_3":
            print("Primary proportion difference", x.mean(), "interval", low, high)
    write("inputs_f1_later.csv", files)
    write("fixed_by_person.csv", rows)
    write("fixed_summary.csv", summary)


if __name__ == "__main__":
    check()

