"""Reverse the binary-axis reconstruction on the nine archived T439 runs.

The archived theta holds half the phase of h22. It is used only for the
reference and the single initial calibration. The source geometry comes
from separate Horizons products. See QUESTION.md for the choices.
"""
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "irrationality_di_ara" / "T439_spacetime_child_halfcycle_confirmation"
RESULTS = ARCHIVE / "results"
TAU = 2 * np.pi


def load_pair(entry, seals):
    key = entry["sxs_id"]
    slug = key.replace(":", "_")
    series = RESULTS / (slug + "_WAVEFORM_ONLY.npz")
    assert hashlib.sha256(series.read_bytes()).hexdigest() == seals[key]
    row = next(r for r in entry["files"] if r["kind"] == "Horizons.h5")
    source = ARCHIVE / "data" / f"{slug}_Lev{entry['selected_level']}" / "Horizons.h5"
    assert hashlib.md5(source.read_bytes()).hexdigest() == row["md5"]
    with np.load(series) as data:
        tw = data["time"]
        wave_phase = 2 * data["theta"]
    with h5py.File(source, "r") as f:
        a, b, common = [np.asarray(f["Ah" + name + ".dir"]["CoordCenterInertial.dat"])
                        for name in ("A", "B", "C")]
    for times in [tw, a[:, 0], b[:, 0]]:
        assert np.all(np.diff(times) > 0)
    lower = max(a[0, 0], b[0, 0], tw[0]) + 2.
    upper = min(a[-1, 0], b[-1, 0], common[0, 0], tw[-1]) - 2.
    assert lower < upper
    t = np.linspace(lower, upper, 32769)
    ref = np.interp(t, tw, wave_phase)
    axy = CubicSpline(a[:, 0], a[:, 1:3])
    bxy = CubicSpline(b[:, 0], b[:, 1:3])

    def separation(s):
        return axy(s) - bxy(s)
    return t, ref, separation


def from_cuts(xy):
    x, y = xy.T
    d2 = x*x + y*y
    assert np.all(d2 > 0)
    first = 2 * x*x / d2
    diagonal = (x+y)**2 / d2
    z = (first-1) - 1j*(diagonal-1)
    assert np.max(np.abs(abs(z)-1)) < 1e-12
    return z, d2


def phase_errors(signal, ref, cal):
    assert np.all(np.isfinite(signal)) and np.min(np.abs(signal)) > 0
    mismatch = np.exp(1j*ref) * np.conj(signal / np.abs(signal))
    mean = mismatch[cal].mean()
    error = np.degrees(np.angle(mismatch * np.exp(-1j*np.angle(mean))))
    return np.abs(error), abs(mean)


def measure(entry, seals):
    t, phase, rel = load_pair(entry, seals)
    xy = rel(t)
    phi = np.unwrap(np.arctan2(xy[:, 1], xy[:, 0]))
    z, d2 = from_cuts(xy)
    assert np.max(abs(z - np.exp(-2j*phi))) < 1e-10
    cal = t < t[0] + (t[-1]-t[0])/5
    later = ~cal
    start = np.flatnonzero(later)[0]
    # Last turn of the measured source axis, not a window chosen from the wave.
    previous = np.flatnonzero(np.abs(phi[-1] - phi) >= TAU)
    assert len(previous) and previous[-1] >= start
    final = np.arange(t.size) > previous[-1]
    assert np.max(abs(np.diff(phase))) < np.pi
    assert np.max(abs(np.diff(phi))) < np.pi/2
    turns = abs(phi[-1] - phi[start])/TAU
    cycles = abs(phase[-1] - phase[start])/TAU
    summary = dict(sxs_id=entry["sxs_id"], q=entry["reference_mass_ratio"],
                   turns=turns, cycles=cycles, cycles_per_turn=cycles/turns,
                   final_turn_start_M=t[previous[-1]+1], end_M=t[-1])
    models = {"single": np.exp(-1j*phi), "paired": z}
    for h, label in [(1., ""), (.5, "_half"), (2., "_double")]:
        p, dp2 = from_cuts(rel(t+h))
        m, dm2 = from_cuts(rel(t-h))
        models["angular"+label] = (p - 2*z + m) / h**2
        models["separation"+label] = (p*dp2 - 2*z*d2 + m*dm2) / h**2
    for name, signal in models.items():
        errors, alignment = phase_errors(signal, phase, cal)
        summary[name+"_cal_coherence"] = alignment
        summary[name+"_later_deg"] = np.median(errors[later])
        summary[name+"_final_deg"] = np.median(errors[final])
        if name == "paired":
            summary["paired_earlier_deg"] = np.median(errors[later & ~final])
            summary["paired_end_deg"] = errors[-1]
    return summary


def run():
    if not __debug__:
        raise SystemExit("Run without -O to enable consistency checks")
    entries = json.loads((ARCHIVE / "T439_DOWNLOAD_MANIFEST.json").read_text(encoding="utf-8-sig"))
    lines = (RESULTS / "T439_WAVEFORM_PREDICTIONS_SHA256.txt").read_text().splitlines()
    seals = dict(line.split()[:2] for line in lines[2:] if line.strip())
    assert len(entries) == 9 and "SXS:BBH:0305" not in seals
    rows = [measure(entry, seals) for entry in entries]
    with (HERE / "results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print("ID    wave cycles per orbit   paired median degrees (later / last turn)")
    for row in rows:
        print(row["sxs_id"], *(f"{row[k]:.5f}" for k in
                               ["cycles_per_turn", "paired_later_deg", "paired_final_deg"]))
    for name in ["single", "paired", "angular", "separation", "angular_half",
                 "separation_half", "angular_double", "separation_double"]:
        print(name, *(round(float(np.median([r[name+"_"+scale+"_deg"] for r in rows])), 5)
                      for scale in ["later", "final"]))
    for scale in ["later_deg", "final_deg"]:
        print("Separation improves on angular", scale, sum(r["separation_"+scale] <
              r["angular_"+scale] for r in rows), "of", len(rows))


if __name__ == "__main__":
    run()
