"""Read-only numerical review of the RAL silver counts in T382, T390, T391 and T397.
Python 3.12, NumPy and pyhdf. The repository includes a Windows cp312 HDF4 reader.
"""
from pathlib import Path
import csv
import hashlib
import json
import sys

import numpy as np

MU = Path(__file__).resolve().parents[1] / "analysis" / "muon"
sys.path.append(str(MU / "_vendor"))
from pyhdf.SD import SD, SDC


def rows(name):
    with next(MU.glob(name[:4]+"_*/"+name+".csv")).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def record(name):
    return json.loads(next(MU.glob(name[:4]+"_*/"+name+".json")).read_text(encoding="utf-8-sig"))


def check(actual, expected):
    np.testing.assert_allclose(actual, np.asarray(expected, float), atol=2e-10, rtol=2e-9)


def read(row):
    path = MU/"data"/"raw_full"/"1620201"/(row["run"]+".nxs")
    assert hashlib.sha256(path.read_bytes()).hexdigest().upper() == row["sha256"].upper()
    data = SD(str(path), SDC.READ)
    try:
        t = np.asarray(data.select("corrected_time")[:], float)
        c = np.asarray(data.select("counts")[:], float).T
    finally:
        data.end()
    assert c.shape == (2048, 96) and (c >= 0).all() and (np.diff(t) > 0).all()
    return t, c


def window(t, c):
    keep = (t >= .25) & (t < 8.)
    return t[keep], c[keep]


def shares(c):
    w = c.sum(axis=1)
    return w, c/w[:, None] - c.sum(axis=0)/w.sum()


def calibrate(train):
    # T382 detector-share calibration grid. Minimise squared error by
    # maximising its reduction with the shared two-column sinusoidal fit.
    def gain(g, decay):
        gram, cross = np.zeros((2, 2)), np.zeros((2, 96))
        for t, field, w, residual in train:
            z = np.exp((2j*np.pi*g*field - decay)*t)
            z -= np.average(z, weights=w)
            basis = np.stack((z.real, z.imag))
            gram += (basis*w) @ basis.T
            cross += (basis*w) @ residual
        return np.sum(cross*np.linalg.solve(gram, cross))

    def grid(gammas, decays):
        return max((gain(g, r), g, r) for r in decays for g in gammas)

    coarse = grid(np.arange(.005, .0200001, .0002), np.arange(0, .8001, .1))
    _, g, r = coarse
    fine = grid(np.arange(max(.001, g-.0002), g+.0002001, .000005),
                np.arange(max(0, r-.1), r+.1001, .01))
    return max(coarse, fine)[1:]


def cosine(x, y, w):
    return np.sum((x*y).T*w)/np.sqrt(np.sum((x*x).T*w)*np.sum((y*y).T*w))


def error(pred, y, w):
    return np.sqrt(np.sum(((pred-y)**2).T*w)/np.sum((y*y).T*w))


def fold(t, c, frequency):
    bins = np.floor(48*((frequency*t) % 1)).astype(int)
    grouped = np.zeros((48, 96))
    np.add.at(grouped, bins, c)
    wt, p = shares(grouped)
    return p[:24], p[24:], np.sqrt(wt[:24]*wt[24:]), p, wt


def t391(run, field, t, c, g, fields):
    x, y, w, profile, weight = fold(t, c, g*field)
    scores = next(row for row in rows("T391_RUN_SUMMARY") if row["run"] == run)
    a = cosine(x, y, w)
    check(a, scores["half_turn_raw_correlation"])
    banks = np.repeat([1, -1], 48)
    err = [error(p, y, w) for p in (-x, x, -x*banks, x*banks)]
    check(err, [scores["error_"+k] for k in
                ("full_inversion", "direct_repeat", "first_bank_only", "second_bank_only")])
    assert err[0] < min(err[1:])
    shifts = [error(-np.roll(x, j, axis=1), y, w) for j in range(96)]
    check(shifts, [v["full_inversion_error"] for v in rows("T391_DETECTOR_SHIFT_CONTROLS") if v["run"] == run])
    assert shifts[0] < min(shifts[1:])
    for f in fields:
        if f != field:
            xx, yy, ww = fold(t, c, g*f)[:3]
            other = error(-xx, yy, ww)
            control = next(row for row in rows("T391_WRONG_CADENCE_CONTROLS")
                           if row["run"] == run and float(row["timing_field_g"]) == f)
            check(other, control["full_inversion_error"])
            assert err[0] < other
    # Match the historical circular interpolation for the 41 offset values.
    curve = []
    for j in range(30, 71):
        left, frac = divmod(j*48, 100)
        def offset(z):
            return ((100-frac)*np.roll(z, -left, axis=0) + frac*np.roll(z, -left-1, axis=0))/100
        curve.append(cosine(profile, offset(profile), np.sqrt(weight*offset(weight))))
    check(curve, [r["raw_pattern_correlation"] for r in rows("T391_TEMPORAL_SHIFT_CURVES") if r["run"] == run])
    # Diagnostic before pooling repeated phases, with a time-interpolated partner.
    wt, res = shares(c)
    later = t + .5/(g*field)
    keep = later <= t[-1]
    partner = np.array([np.interp(later[keep], t, col) for col in res.T]).T
    native = cosine(res[keep], partner, np.sqrt(wt[keep]*np.interp(later[keep], t, wt)))
    check(native, scores["native_half_turn_correlation"])
    print(f"{field:g} G   half turn {a:.6f}   unpooled {native:.6f}   minimum at {(30+np.argmin(curve))/100:.2f}")


def envelope(t, y, bg, tau, sel):
    # Nonnegative Poisson amplitude via bisection rather than the original Newton fit.
    e = np.exp(-t/tau)
    lo, hi = 0., float((y[sel]/e[sel]).max()+1)
    for _ in range(64):
        a = (lo+hi)/2
        if np.sum(e[sel]*(y[sel]/(a*e[sel]+bg)-1)) > 0:
            lo = a
        else:
            hi = a
    return (lo+hi)*.5*e + bg


def t390(run, field, t, c, fixed):
    mask = (t >= .25) & (t < 10.)
    total = c.sum(axis=1)
    bg = total[(t >= 12) & (t < 30)].mean()
    t, y = t[mask], total[mask]
    pred = envelope(t, y, bg, fixed["parent"]["tau_us"], slice(None))
    child = fixed["child"]
    turns = child["gamma_mhz_per_g"]*field*t + child["phi0_rad"]/(2*np.pi)
    centre = (7.5-child["phi0_rad"]/(2*np.pi))/(child["gamma_mhz_per_g"]*field)
    parent = -2*np.expm1(-centre/fixed["parent"]["tau_us"])
    print(f"T390 at 7.5 turns: {centre:.6f} us, T382 parent coordinate {parent:.6f}")
    target = abs(turns-7.5) <= .125
    result = [y[target].sum(), pred[target].sum()]
    saved = next(v for v in record("T390_RESULTS")["candidate_7p5"]["field_rows"] if v["run"] == run)
    check(centre, saved["centre_us"])
    check(result, [saved["observed_counts"], saved["expected_counts"]])
    return result


def t397(data, held, totals):
    saved = rows("T397_RUN_SCORES")
    balance = np.r_[np.ones(48), np.full(48, totals[:48].sum()/totals[48:].sum())]
    weight = {"U": np.ones(96), "V": balance, "W": np.median(totals)/totals}
    for parity in ("odd", "even"):
        scores = {ch: np.zeros(2) for ch in "OUVW"}
        for run, field in held.items():
            full_t, full_c = data[run]
            t, c = window(full_t, full_c)
            turns = .01382*field*t
            train = (np.floor(turns).astype(int) % 2) == int(parity == "odd")
            test = ~train
            phase = np.exp(2j*np.pi*turns)
            basis = np.c_[phase.real, phase.imag]
            for ch in scores:
                if ch == "O":
                    n, y = shares(c)
                    # Keep the archive's whole-run reference share, including even cycles.
                    x = basis - np.average(basis[train], axis=0, weights=n[train])
                    x = np.sqrt(n[:, None])*x
                    y = np.sqrt(n[:, None])*y
                else:
                    series = full_c @ weight[ch]
                    bg = series[(full_t >= 12) & (full_t < 30)].mean()
                    observed = c @ weight[ch]
                    predicted = envelope(t, observed, bg, 2.1928, train)
                    x = np.sqrt(predicted[:, None])*basis
                    y = (observed-predicted)/np.sqrt(predicted)
                fit = np.linalg.lstsq(x[train], y[train], rcond=None)[0]
                pair = np.array([np.sum(y[test]**2), np.sum((y[test]-x[test]@fit)**2)])
                row = next(v for v in saved if v["train_parity"] == parity and
                           v["run"] == run and v["channel"] == ch)
                check(pair, [row["null_sse"], row["phase_sse"]])
                scores[ch] += pair
        for ch, (null, fitted) in scores.items():
            gain = 1 - fitted/null
            row = next(v for v in saved if v["train_parity"] == parity and
                       v["run"] == "POOLED" and v["channel"] == ch)
            check(gain, row["gain"])
            print(f"T397 train {parity}, channel {ch}, pooled gain {gain:.4%}")

def main():
    manifest = rows("T397_SOURCE_MANIFEST")
    data = {row["run"]: read(row) for row in manifest}
    train, totals = [], np.zeros(96)
    for v in manifest:
        if v["split"] == "calibration":
            t, c = window(*data[v["run"]])
            totals += c.sum(axis=0)
            train.append((t, float(v["field_g"]), *shares(c)))
    fixed = record("T382_DETECTOR_SHARE_RESULTS")
    g, decay = calibrate(train)
    check([g, decay], [fixed["child"]["gamma_mhz_per_g"], fixed["child"]["relaxation_per_us"]])
    print("Calibration", len(train), "runs, MHz/G", g, "relaxation", decay)
    held = {r["run"]: float(r["field_g"]) for r in manifest if r["split"] == "holdout"}
    counts = np.zeros(2)
    for run, field in held.items():
        t, c = data[run]
        t391(run, field, *window(t, c), g, held.values())
        counts += t390(run, field, t, c, fixed)
    print("T390 observed, expected, ratio", counts, counts[0]/counts[1])

    t397(data, held, totals)


if __name__ == "__main__":
    main()
