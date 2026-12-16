"""Read-only record reconciliation for the 14 December 2026 study notes.

Requires Python 3 and NumPy. Reads the existing Pythia and T465 records only.
No model execution, forecasting, fitting, ARA extraction or internet access.
"""
import csv
import hashlib
import math
from pathlib import Path
from statistics import median

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CURVES = ROOT / "LLM" / "pythia_curves"
ROCK = ROOT / "analysis" / "irrationality_di_ara" / "T465_information_transfer_connection_quality"
STEPS = (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1000, 2000, 4000,
         8000, 16000, 32000, 64000, 128000, 143000)


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def capture():
    path = CURVES / "llm_raw_node_series_WHOLE_RUN.npz"
    raw = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    print("Node capture Git blob", blob)
    check(blob == "fff69a2b743d9cce36fc83fe8dc8ac1111595932", "Capture differs from June copy")
    log = table(CURVES / "llm_closure_WHOLE_RUN.csv")
    check(tuple(int(r["step"]) for r in log) == STEPS, "Unexpected checkpoint list")
    with np.load(path, allow_pickle=False) as z:
        check(set(z.files) == {f"410m_step{i}" for i in STEPS} | {"410m_nL", "410m_nH"},
              "Unexpected contents")
        check((int(z["410m_nL"]), int(z["410m_nH"])) == (24, 16), "Unexpected layout")
        for row in log:
            step = row["step"]
            y = z["410m_step" + step]
            check(y.shape == (409, 200) and y.dtype == np.float32, f"Shape or dtype at {step}")
            # Keep the float32 arithmetic of llm_whole_run_octave_sweep.py lines 72-77.
            std = y.std(1)
            active = std > 1e-6
            n = int(active.sum())
            norm = (y - y.mean(1, keepdims=True)) / (std[:, None] + 1e-9)
            norm[~active] = 0
            adj = (np.abs((norm @ norm.T) / 200) > 0.85).astype(np.int32)
            np.fill_diagonal(adj, 0)
            # Trace(A^3) via the elementwise product of A^2 and the transpose of A.
            triangles = int(((adj @ adj) * adj.T).sum() // 6)
            loose = int(((adj.sum(1) < 2) & active).sum())
            got = (n, triangles, round(triangles / n, 4), round(loose / n, 4))
            expected = tuple(float(row[key]) for key in
                             ("n_alive", "n_triangles", "closure_ratio", "loose_fraction"))
            check(got == expected, f"Checkpoint {step} gave {got}, archive shows {expected}")
    print(f"{len(log)} checkpoints match all four archived columns at stored precision")


def rock_records():
    points = table(ROCK / "results" / "T465_ALL_POINTS.csv")
    forecasts = table(ROCK / "results" / "T465_FORECAST_ROWS.csv")
    channels = ("transmissivity", "energy_total", "energy_coda", "dvv_cumulative", "decorrelation_k")
    for sample in dict.fromkeys(r["sample"] for r in forecasts):
        curve = [r for r in points if r["sample"] == sample]
        selected = [(i, r) for i, r in enumerate(forecasts, 2) if r["sample"] == sample]
        path = next((ROCK / "source" / "4tu_processed" / sample).glob("*strainC.txt"))
        saved_strains = set(map(float, path.read_text().split()))
        check(all(float(r["strain"]) in saved_strains for _, r in selected),
              f"Check strain interpolation for {sample}")
        # The intercept in each acoustic channel is set by its first ten finite values.
        def first_ten(key):
            return [r for r in curve if r[key] and math.isfinite(float(r[key]))][:10]
        ready = max(int(first_ten(key)[9]["pulse_index"]) for key in channels)
        early = [int(r["pulse_index"]) for _, r in selected if int(r["pulse_index"]) < ready]
        drops = [i for (_, a), (i, b) in zip(selected, selected[1:])
                 if float(b["strain"]) <= float(a["strain"])]
        print(sample, "scored rows", len(selected), "baseline ready at", ready,
              "earlier pulses", early, "non-increasing strain CSV lines", drops)
        if sample == "RF614":
            k = first_ten("decorrelation_k")
            middle = sorted(k, key=lambda r: float(r["decorrelation_k"]))[4:6]
            base = median(float(r["decorrelation_k"]) for r in k)
            first = selected[0][1]
            relative = base - float(first["decorrelation_k"])
            check(math.isclose(relative, float(first["k_conn_rel"]), abs_tol=1e-12),
                  "RF614 relative decorrelation disagrees with the ten-value median")
            print("RF614 middle pair", [r["pulse_index"] for r in middle],
                  "baseline", base, "first scored k_conn_rel", relative)


if __name__ == "__main__":
    capture()
    rock_records()
