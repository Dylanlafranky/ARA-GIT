"""Direct recomputation of T492D and additional sensitivity checks after seeing scores."""
import csv
import hashlib

import numpy as np

from curve import HERE, ROOT, trailing, write


def read(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return {r["record"]: r for r in csv.DictReader(f)}


def recalculate(y, fs, band):
    """Use direct slices, separate upper/lower crossings, and count unresolved as misses."""
    totals = [0, 0]
    opposite = [0, 0]
    for t in range(61, 597, 2):
        k = t*fs
        history = y[k-31*fs:k-fs]
        scale = np.diff(np.quantile(history, [.1, .9]))[0]
        if scale <= 0:
            continue
        before = y[k-round(.3*fs)] - y[k-round(.9*fs)]
        if abs(before)/scale < .10:
            continue
        w = round(fs/10)
        sample = y[k-w:k+w+1]
        flat = int((max(sample)-min(sample))/scale <= .05)
        totals[flat] += 1
        future = (y[k+w+1:k+w+1+3*fs]-sample[-1])/scale
        up = np.where(future >= band)[0]
        down = np.where(future <= -band)[0]
        first_up = up[0] if len(up) else np.inf
        first_down = down[0] if len(down) else np.inf
        opposite[flat] += int(first_up < first_down if before < 0 else first_down < first_up)
    return totals, np.asarray(opposite)/totals


def verify():
    files, scores = read("inputs_f1_later.csv"), read("fixed_by_person.csv")
    assert set(files) == set(scores) and len(files) == 20
    results = {b: [] for b in (.05, .10, .20)}
    for rid, r in files.items():
        path = ROOT.parent / "fantasia_T492" / (rid+".npy")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r["sha256"]
        raw, fs = np.load(path, allow_pickle=False), int(r["fs"])
        window = round(.20*fs)
        # Exact integer window sums independent of T491's cumulative-sum implementation.
        y = np.r_[np.zeros(window-1),
                  np.convolve(raw.astype(float), np.ones(window), mode="valid")/window]
        assert np.array_equal(y[window:], trailing(raw, fs, .2)[window:])
        for band in results:
            totals, rates = recalculate(y, fs, band)
            if band == .10:
                for j, name in enumerate(("other", "flat")):
                    assert totals[j] == int(scores[rid]["n_all_"+name])
                    assert abs(rates[j] - float(scores[rid]["all_"+name+"_3"])) < 1e-12
            results[band].append(rates)
    rows = []
    for band, values in results.items():
        other, flat = np.asarray(values).T
        diff = flat-other
        limits = np.quantile(np.random.default_rng(492).choice(diff, (20000, len(diff))).mean(axis=1),
                             [.025, .975])
        rows.append(dict(band=band, people=len(diff), flat=flat.mean(), other=other.mean(),
                         gain=diff.mean(), lower=limits[0], upper=limits[1],
                         positive=int(sum(diff>0))))
    write("band_check.csv", rows)
    print("Verified all 20 fresh input hashes, probe totals and 3-second rates.")


if __name__ == "__main__":
    verify()

