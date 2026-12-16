"""Read-only arithmetic for Terra's 13 December note.

Default: saved records in the checkout. Pass --sources for the original
nsr001, NINO, PDO and SOI files in SystemFormulaFolder. No network, model
selection, future outcome retrieval, or writes. Uses NumPy and SciPy.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, find_peaks, lfilter, sosfiltfilt

REPO = Path(__file__).resolve().parents[1]
TF = REPO / "TheFormula"
HEART = TF / "01 - Compass & Vehicle predictors (20-05-26)"
ENSO = TF / "02 - Cross-system ENSO forecasting & Formula v4 (20-05-26)"
GEAR = TF / "05 - Gear & Universal Cascade (20-05-26)"
QUASAR = REPO / "analysis/irrationality_di_ara/T458_quasar_fluctuation_four_node/results"
PHI = (1 + 5**0.5) / 2


def load(path):
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text.startswith(("{", "[")):
        text = text.split("=", 1)[1].strip().rstrip(";")
    return json.loads(text)


def same(a, b, tol=2e-12):
    np.testing.assert_allclose(a, b, rtol=0, atol=tol, equal_nan=False)


def dot(a, b):
    return (a * b).sum(axis=-1)


def unit(a):
    x = np.asarray(a, float)
    x = x - x.mean(axis=-1, keepdims=True)
    size = np.linalg.norm(x, axis=-1, keepdims=True)
    if not np.all(np.isfinite(size) & (size > 0)):
        raise ValueError("Need paired finite, nonconstant traces")
    return x / size


def split(u, v, q):
    """All inputs are centered unit vectors. q is the archive's fixed clock."""
    p, c = (u + v) / 2, (u - v) / 2
    r = dot(u, v)
    same(dot(p, c), 0)
    same(2 * dot(p, p), 1 + r)
    same(2 * dot(c, c), 1 - r)
    a, b = u @ q, v @ q
    left, right = u - a[..., None] * q, v - b[..., None] * q
    rest = left - right
    same(r, a*b + dot(left, right))
    same(1 - r, (a-b)**2 / 2 + dot(rest, rest) / 2)
    parts = np.stack([r, a*b, dot(left, right), 1-r, (a-b)**2/2,
                      dot(rest, rest)/2, dot(unit(left), unit(right))], axis=-1)
    return parts, left, right


def archived_shapes(raw, engine, q):
    dist = raw["distributions"]
    r = np.array(dist["A_heart_raw_vs_ENSO_raw"])
    same(np.median(r), engine["results"]["Mayer_vs_ENSO"]["pair_median"])
    print("Saved pairs, n / median / mean", len(r), np.median(r), r.mean())
    means = np.array([engine["mean_cycles"][k] for k in ("mayer", "nino")])
    for k, s in zip(("mayer", "nino"), means):
        peak, trough = int(s.argmax()), int(s.argmin())
        down = (trough - peak) % len(s)
        ratio = down / (len(s) - down)
        same(ratio, engine["aras"][k])
        print(k, "peak / trough / peak-to-trough steps / ratio", peak, trough, down, ratio)
    parts, a, b = split(*unit(means), q)
    same(parts[0], engine["results"]["Mayer_vs_ENSO"]["mean_shape"])
    print("Columns: r, clock term, rest term, 1-r, clock gap, rest gap, corr of remainders")
    print("Mean curves", parts, "remainder minima (0-based)", a.argmin(), b.argmin())
    u = load(ENSO / "unified_prediction_data.js")
    same(unit(u["pred_unified"]), unit(u["pred_topology_only"]))
    for key in ("unified", "topology_only"):
        p, y = np.array(u["pred_" + key]), np.array(u["actual_band"])
        scores = [dot(unit(p), unit(y)), np.sqrt(np.mean((p-y)**2))]
        same(scores, [u["metrics"][key][k] for k in ("corr", "rmse")])
        print("BP-9", key, "r / RMSE", *scores)


def precedents():
    atlas = load(TF / "04 - Cross-system shape-matching atlas (15-05-26)" /
                 "decomposition_composition_data.js")
    pairs = atlas["results"]
    for name, agg in atlas["agg"].items():
        scores = [np.mean([row[name][k] for row in pairs]) for k in ("lm_comp", "corr")]
        same(scores, [agg["mean_lm_comp"], agg["mean_traj_corr"]])
        print("Atlas", name, "mean composition cosine / continuation r", *scores)
    print("Max B cosine / A and C identical records", max(row["B_comp"]["lm_comp"] for row in pairs),
          sum(row["A_shape"] == row["C_combined"] for row in pairs))
    obj = load(TF / "Claude4.8/ara_enso_large_leaf_shape_loss_result.json")
    ready = [e for e in obj["events"] if e["month"] < "202401"
             and np.isfinite(e["future_soil_battery_abnormality"])]
    report = obj["one_cycle_raw_shape_loss_panel"]["48m_width_18m"]
    same(len(ready), 7)
    d = unit([e["raw_shape_loss"]["48"]["18"] for e in ready])
    for key, name in (("leaf_marker_size", "visible_leaf_size"),
                      ("future_soil_battery_abnormality", "future_soil_dump")):
        r = dot(d, unit([e[key] for e in ready]))
        same(r, report["shape_loss_to_" + name + "_corr"])
        print("Seven completed leaf records", key, r)
    with (QUASAR / "T458_ROLLING_GEOMETRY.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    err = [abs(float(g["light_coherence_ara"]) - 1 - float(g["shared_correlation"]))
           for g in rows]
    same(max(err), 0)
    print("T458 saved rows / maximum coherence discrepancy", len(rows), max(err))


def forecast_table(v):
    y = np.array(v["actual"])
    print("12-month targets", v["dates"][0], v["dates"][-1], len(y))
    print("Columns: r, 1-r, MAE, forecast SD, squared bias, size term, shape term, MSE")
    for k in ("baseline", "amp_compass", "honest_champion", "persistence"):
        p = np.array(v[k])
        r = dot(unit(p), unit(y))
        mae, mse = abs(p-y).mean(), np.mean((p-y)**2)
        terms = [(p.mean()-y.mean())**2, (p.std()-y.std())**2, 2*p.std()*y.std()*(1-r)]
        same([r, mae, sum(terms)], [v[k+"_corr"], v[k+"_mae"], mse])
        print(k, np.array([r, 1-r, mae, p.std(), *terms, mse]))


def cycles(x, period, dt):
    """Match the archive's peak finder, exclude the next peak and stretch to 100."""
    y = gaussian_filter1d(x - x.mean(), max(1, int(period * 0.15 / dt)))
    peaks = find_peaks(y, distance=int(period * 0.7 / dt))[0]
    n = int(period / dt)
    spans = [(a, b) for a, b in zip(peaks, peaks[1:]) if 0.5*n <= b-a <= 2.5*n]
    grid = np.linspace(0, 1, 100)
    shapes = np.array([np.interp(grid, np.linspace(0, 1, b-a), x[a:b]) for a, b in spans])
    return shapes, spans


def reproduce_pairs(root, nino, raw, engine, q):
    t, rr = np.loadtxt(root / "TheFormula/nsr001_rr.csv", skiprows=1, delimiter=",").T
    grid = np.arange(t[0], t[-1], 0.5)
    heart, ha = cycles(np.interp(grid, t, rr), PHI**5, 0.5)
    ocean, ob = cycles(np.array(list(nino.values())), PHI**8, 1)
    u, v = unit(heart), unit(ocean)
    dist = raw["distributions"]
    for k, x, lab in (("mayer", heart, "F_heart"), ("nino", ocean, "I_ENSO")):
        scaled = 2 * (x - x.min(axis=1, keepdims=True)) / np.ptp(x, axis=1, keepdims=True) - 1
        same(scaled.mean(axis=0), engine["mean_cycles"][k])
        clock_r = unit(x) @ q
        same(clock_r, dist[lab + "_raw_vs_synth_clock"])
        down = (x.argmin(axis=1) - x.argmax(axis=1)) % 100
        ratios = down / (100-down)
        print(k, "count / clock median / individual mean and median ratios",
              len(x), np.median(clock_r), ratios.mean(), np.median(ratios))
    rng = np.random.RandomState(0)
    i = rng.choice(len(u), min(200, len(u)*3), replace=True)
    j = rng.choice(len(v), min(200, len(v)*3), replace=True)
    i, j = i[:len(j)], j[:len(i)]
    parts, _, _ = split(u[i], v[j], q)
    saved = np.array(dist["A_heart_raw_vs_ENSO_raw"])
    same(parts[:, 0], saved)
    print("Distinct cycles / maximum discrepancy", len(set(i)), len(set(j)),
          np.max(np.abs(parts[:, 0] - saved)))
    k = np.argsort(saved)[len(saved)//2]
    print("Median draw, heart, ocean (0-based)", k, i[k], j[k],
          grid[list(ha[i[k]])], [list(nino)[idx] for idx in ob[j[k]]])
    print("Median draw", parts[k])
    print("Arithmetic means", parts.mean(axis=0))
    print("Median remainder correlation", np.median(parts[:, -1]))


def months(path, skip):
    data = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines()[skip:]:
        cols = line.split()
        if len(cols) != 13 or not cols[0].isdigit():
            continue
        for month, s in enumerate(cols[1:], 1):
            if -90 < float(s) < 90:
                data[f"{cols[0]}-{month:02d}"] = float(s)
    return data


def reproduce_cascade(root, nino, saved):
    """Re-express the two archived calculators with one fit to the sum of bands.

    Keep the original full-record preprocessing and evaluation centering for
    comparability. This is a retrospective identity check, not a new forecast.
    """
    soi = months(root / "SOI_NOAA/soi.data", 1)
    pdo = months(root / "PDO_NOAA/ersst.v5.pdo.dat", 2)
    keys = sorted(nino.keys() & soi.keys() & pdo.keys())
    y, *feeds = np.array([[data[k] for k in keys] for data in (nino, soi, pdo)])
    end = sum(k < "2001" for k in keys)
    t = np.arange(end, len(y)-12)
    target = y[t+12]
    same(target, saved["actual"])
    same(y[t], saved["persistence"])
    if [keys[i+12] + "-01" for i in t] != saved["dates"]:
        raise ValueError("Original 12-month target dates no longer align")
    mu = y[:end].mean()
    for style in ("v6", "half_phi"):
        def bands(x):
            result = []
            for power in range(-2, 3):
                period = 48 * PHI**power
                freqs = [2/(period*1.4), 2/(period*0.7)]
                if style == "v6":
                    filt = butter(4, freqs, btype="band", output="sos")
                    result.append(sosfiltfilt(filt, x))
                else:
                    b, a = butter(4, freqs, btype="band")
                    result.append(lfilter(b, a, x-x.mean()))
            return np.array(result)

        rungs = bands(y)
        total = rungs.sum(axis=0)
        cols = []
        a = 1 / (1 + np.exp(-3))
        for i, z in enumerate(rungs):
            cols.append(np.sign(z) * (a*abs(z) + (1-a)*np.log1p(abs(z))))
            if i > 0:
                cols.append((2/PHI) * rungs[i-1])
            if i < 4:
                cols.append((1/PHI**2) * rungs[i+1])
        for f in feeds:
            cols.extend(bands((f - f[:end].mean()) / f[:end].std()))
        x = np.array(cols).T
        design = x[:end-12]
        print(style, "training matrix and rank", design.shape, np.linalg.matrix_rank(design))
        for j, k in [(1, 6), (4, 9), (7, 12)]:
            same(x[:, k], 2*PHI*x[:, j])

        def predicted_sum(h):
            coef = np.linalg.lstsq(x[:end-h], total[h:end], rcond=None)[0]
            return x @ coef

        future = predicted_sum(12)
        gain = y[:end].std()/future[:end-12].std()
        carry = y[t] - gain*total[t]
        compass = carry + gain*future[t]
        tick_coef = np.linalg.lstsq(design, total[12:end]-total[:end-12], rcond=None)[0]
        same(compass, y[t] + gain*(x[t] @ tick_coef), tol=1e-9)
        fixed = compass.copy()
        fixed[6:] += (y[t[6:]] - mu - predicted_sum(6)[t[:-6]]) / PHI**3
        print(style, "gain / current carry SD / scaled predicted sum SD / observed target SD",
              gain, carry.std(), (gain*future[t]).std(), target.std())
        # A common denominator makes the two contributions additive. These
        # are signed projections on the observed series, not independent r's.
        terms = np.array([carry, gain*future[t]])
        component_r = unit(terms) @ unit(target)
        pieces = component_r * terms.std(axis=1) / compass.std()
        same(pieces.sum(), dot(unit(compass), unit(target)))
        print(style, "carry / modeled bands, individual r", component_r)
        print(style, "carry / modeled bands, signed contributions", pieces)
        print(style, "correlation between components", dot(*unit(terms)))
        variants = {"amp_compass": compass, "honest_champion": fixed}
        if style == "v6":
            variants["baseline"] = mu + future[t]
        for k, p in variants.items():
            adj = p - p.mean() + target.mean()
            r = dot(unit(p), unit(target))
            mae = abs(adj-target).mean()
            label = k if style == "v6" else ("no AR" if k == "amp_compass" else "fixed 6")
            print(style, label, "r / MAE after and before matching means", r, mae, abs(p-target).mean())
            if style == "v6":
                print("  max difference from exported vector", np.max(abs(adj-saved[k])))
                same(adj, saved[k], tol=1e-8)
            elif k == "amp_compass":
                same([r, mae], [0.035, 1.413], tol=0.00051)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", action="store_true", help="also replay the archived inputs")
    parser.add_argument("--root", type=Path, default=REPO.parents[1], help="SystemFormulaFolder")
    args = parser.parse_args()
    raw = load(HEART / "raw_signal_control_data.js")
    engine = load(HEART / "engine_class_data.js")
    q = unit(raw["synthetic_templates"]["clock"])
    same(q, unit(-np.cos(np.linspace(0, 2*np.pi, 100))))
    saved = load(GEAR / "gear_cascade_viz_v6_data.js")["predictions"]["12"]
    archived_shapes(raw, engine, q)
    precedents()
    forecast_table(saved)
    if args.sources:
        with (args.root / "Nino34/nino34.long.anom.csv").open(encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            next(reader)
            nino = {date.strip()[:7]: float(v) for date, v in reader
                    if date.strip()[:7] <= "2025-12" and float(v) > -90}
        same(len(nino), 1872)
        reproduce_pairs(args.root, nino, raw, engine, q)
        reproduce_cascade(args.root, nino, saved)
    print("All selected archive checks passed.")


if __name__ == "__main__":
    main()
