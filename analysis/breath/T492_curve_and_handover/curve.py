"""T492. Separate a level chord, a shallow bow and a short flat patch."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "T491_breath_landmarks"
ROOT = HERE.parents[4] / "_data_cache" / "fantasia_T491"
sys.path.insert(0, str(PREV))
from motion import trailing, turns

MANIFEST = {"f1": "development", "f2": "confirmation", "later": "shape_later"}


def recordings(stage):
    directory = ROOT / ("later" if stage == "later" else "")
    with (PREV / MANIFEST[stage] / "inputs.csv").open(encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    assert len(set(r["record"] for r in records)) == len(records) == 20
    for r in records:
        rid, fs = r["record"], int(r["fs"])
        path = directory / (rid + ".npy")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r["sha256"], path
        raw = np.load(path, allow_pickle=False)
        assert len(raw) == 600*fs
        yield rid, fs, raw


def arches(y, fs, points, side, width=.2):
    """Return one row per eligible A-B-C, with the later D-E comparison."""
    events = []
    skipped = 0
    for i in range(0 if side == "high" else 1, len(points)-4, 2):
        a, b, c, d, e = points[i:i+5]
        if a.first < 60*fs:
            continue
        assert (a.value > b.value) == (side == "high") == (c.value > b.value)
        if d.first - round(width*fs) + 1 <= c.confirmed:
            skipped += 1
            continue
        i0, i1 = a.last, c.first
        chord = np.linspace(a.value, c.value, i1-i0+1)
        gap = np.abs(y[i0:i1+1] - chord)
        bow = np.trapezoid(gap) / (i1-i0)
        height = (abs(a.value-b.value) + abs(c.value-b.value)) / 2
        events.append((bow, height, (i1-i0)/fs, abs(c.value-a.value)/height,
                       abs(e.value-d.value), i0, i1, d.first, e.first))
    return np.asarray(events), skipped


def arch_scores(events, skipped):
    bow, height, duration, tilt, subsequent = events.T[:5]
    shape = bow / height
    rb, rh, rt, rs, rn = rankdata([bow, height, duration, shape, subsequent], axis=1)
    covariates = np.column_stack([np.ones(len(rh)), rh, rt])
    def corr(a, b):
        return np.corrcoef(a, b)[0, 1]
    def residual(x):
        return x - covariates @ np.linalg.lstsq(covariates, x, rcond=None)[0]
    lo, hi = np.quantile(bow, [.25, .75])
    ratio = np.median(subsequent[bow <= lo]) / np.median(subsequent[bow >= hi])
    return dict(n_arch=len(bow), excluded=skipped, level=np.mean(tilt <= .1),
                bow_r=corr(rb, rn), height_r=corr(rh, rn), shape_r=corr(rs, rn),
                adjusted_r=corr(residual(rs), residual(rn)), shallow_over_deep=ratio)


def probes(y, fs, width=.2):
    """Row fields are time, local span, incoming change, outgoing change and ruler."""
    near, middle, far = [round(t*fs) for t in (.1, .3, .9)]
    assert middle-near >= round(width*fs)
    rows = []
    for t in range(61, 600, 2):
        k = fs*t
        p10, p90 = np.percentile(y[k-31*fs:k-fs], [10, 90])
        ruler = p90-p10
        if ruler <= 0:
            continue
        span = np.ptp(y[k-near:k+near+1])
        incoming = y[k-middle]-y[k-far]
        outgoing = y[k+far]-y[k+middle]
        rows.append((t, span/ruler, incoming/ruler, outgoing/ruler, ruler))
    return np.asarray(rows)


def patch_scores(rows, limit, change=.10):
    span, incoming, outgoing = rows.T[1:4]
    flat = span <= limit
    moving = np.abs(incoming) >= change
    slight = np.abs(outgoing) < change
    reverse = (~slight) & (incoming*outgoing < 0)
    same = (~slight) & (incoming*outgoing > 0)
    ans = dict(n_probes=len(rows), n_flat=int(flat.sum()))
    for name, mask in (("arrive", flat & moving), ("other", ~flat & moving),
                       ("slow", flat & ~moving)):
        n = int(mask.sum())
        ans["n_"+name] = n
        outcomes = {"small": slight}
        if name != "slow":
            outcomes.update(reverse=reverse, same=same)
            assert sum(int(events[mask].sum()) for events in outcomes.values()) == n
        for key, events in outcomes.items():
            ans[name+"_"+key] = events[mask].mean() if n else np.nan
    ans["reverse_gain"] = ans["arrive_reverse"] - ans["other_reverse"]
    ans["small_gain"] = ans["slow_small"] - ans["arrive_small"]
    return ans


def write(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def pool(rows, stage, cut):
    group = [r for r in rows if r["stage"] == stage and r["cut"] == cut]
    assert len(group) == 20
    rng = np.random.default_rng(492)
    for key in list(group[0])[3:]:
        x = np.array([r[key] for r in group], dtype=float)
        x = x[np.isfinite(x)]
        if not len(x):
            continue
        counts = key.startswith("n_") or key == "excluded"
        ci = np.quantile(rng.choice(x, (20000, len(x))).mean(axis=1), [.025, .975])
        yield dict(stage=stage, cut=cut, measure=key, people=len(x),
                   total=int(x.sum()) if counts else "", mean=x.mean(),
                   lower=ci[0], upper=ci[1], positive=int(sum(x > 0)))


def analyse():
    cycles, patches, summary = [], [], []
    for stage in MANIFEST:
        for rid, fs, raw in recordings(stage):
            y = trailing(raw, fs, .2)
            points = list(turns(y, fs, .2))
            for side in ("high", "low"):
                metrics = arch_scores(*arches(y, fs, points, side))
                cycles.append(dict(stage=stage, cut=side, record=rid, **metrics))
            rows = probes(y, fs)
            for limit in (.05, .025, .10):
                patches.append(dict(stage=stage, cut=limit, record=rid,
                                    **patch_scores(rows, limit)))
        for side in ("high", "low"):
            summary.extend(pool(cycles, stage, side))
        for limit in (.05, .025, .10):
            summary.extend(pool(patches, stage, limit))
        print("Verified inputs and analysed", stage, flush=True)
    write("cycles.csv", cycles)
    write("patches.csv", patches)
    write("summary.csv", summary)


if __name__ == "__main__":
    analyse()

