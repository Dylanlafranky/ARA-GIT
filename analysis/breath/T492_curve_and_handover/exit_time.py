"""T492C. Direction and waiting time for the first detectable departure."""
import numpy as np

from curve import MANIFEST, probes, recordings, trailing, write

HORIZONS = (.3, .6, .9, 1.5, 2., 3.)


def departures(y, fs, rows):
    result = []
    for t, span, incoming, outgoing, ruler in rows:
        if abs(incoming) < .10:
            continue
        start = int(t)*fs + round(.1*fs)
        if start+3*fs >= len(y):
            continue
        relative = (y[start+1:start+3*fs+1]-y[start]) * np.sign(incoming) / ruler
        hits = np.flatnonzero(np.abs(relative) >= .10)
        if len(hits):
            i = hits[0]
            lag, direction = (i+1)/fs, np.sign(relative[i])
        else:
            lag, direction = np.inf, 0
        net = 0 if abs(outgoing)<.10 else np.sign(incoming*outgoing)
        result.append((span <= .05, np.sign(incoming), net, lag, direction))
    return np.array(result)


def describe(subset):
    net, lag, direction = subset[:, 2:].T
    out = {"n_all": len(net), "n_small": int(sum(net == 0))}
    def rate(condition, select=None):
        if select is not None:
            condition = condition[select]
        return condition.mean() if len(condition) else np.nan
    out["net_reverse"] = rate(net == -1)
    for t in HORIZONS:
        seen = lag <= t + 1e-10
        out[f"opposite_{t:g}"] = rate(seen & (direction < 0))
        out[f"same_{t:g}"] = rate(seen & (direction > 0))
        out[f"waiting_{t:g}"] = rate(~seen)
    small = net == 0
    for name, mask in (("early", lag <= .8), ("later", (lag > .8) & (lag <= 3))):
        for label, sign in (("opposite", -1), ("same", 1)):
            out["small_"+name+"_"+label] = rate(mask & (direction == sign), small)
    out["small_waiting"] = rate(lag > 3, small)
    assert np.all((direction == 0) == (lag > 3))
    return out


def analyse():
    scores, summary = [], []
    for stage in MANIFEST:
        for rid, fs, raw in recordings(stage):
            y = trailing(raw, fs, .2)
            events = departures(y, fs, probes(y, fs))
            for side, sign in (("both", 0), ("rise", 1), ("fall", -1)):
                sub = events if sign == 0 else events[events[:, 1] == sign]
                for area, value in (("flat", 1), ("other", 0)):
                    scores.append(dict(stage=stage, record=rid, side=side, area=area,
                                       **describe(sub[sub[:, 0] == value])))
        for side in ("both", "rise", "fall"):
            group = [r for r in scores if r["stage"] == stage and r["side"] == side]
            flat, other = group[::2], group[1::2]
            assert len(flat) == 20 and all(a["record"] == b["record"] and a["area"] == "flat"
                                           for a, b in zip(flat, other))
            rng = np.random.default_rng(492)
            for key in list(flat[0])[4:]:
                a, b = (np.array([r[key] for r in col]) for col in (flat, other))
                good = np.isfinite(a+b)
                d = (a-b)[good]
                counts = key.startswith("n_")
                if not len(d):
                    continue
                ci = np.quantile(rng.choice(d, (20000, len(d))).mean(axis=1), [.025, .975])
                summary.append(dict(stage=stage, side=side, measure=key, people=len(d),
                                    flat=a.sum() if counts else a[good].mean(),
                                    other=b.sum() if counts else b[good].mean(),
                                    flat_minus_other=d.mean(), lower=ci[0], upper=ci[1]))
        print("Checked first exits", stage, flush=True)
    write("exits.csv", scores)
    write("exit_summary.csv", summary)


if __name__ == "__main__":
    analyse()

