"""Independent checks for T442 outputs and frozen geometric identities."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / ".pydeps"))

import numpy as np
import pandas as pd


SOURCE = ROOT / "source" / "correlations_gamma4p33_nfreq14"
RESULTS = ROOT / "results"
SCALE = 1.0e30


def main() -> None:
    xi = np.load(SOURCE / "xi.npy", mmap_mode="r")
    hd = np.load(SOURCE / "hd.npy", mmap_mode="r")
    rho = np.load(SOURCE / "rho.npy", mmap_mode="r")
    sig = np.load(SOURCE / "sig.npy", mmap_mode="r")
    pair_table = pd.read_csv(RESULTS / "T442_PAIRS_FIXED_GAMMA_13_OVER_3.csv")
    posterior = pd.read_csv(RESULTS / "T442_POSTERIOR_FIXED_GAMMA_13_OVER_3.csv")
    summary = json.loads((RESULTS / "T442_SUMMARY.json").read_text(encoding="utf-8"))

    x = (1.0 - np.cos(xi)) / 2.0
    hd_rebuilt = 1.5 * x * np.log(x) - 0.25 * x + 0.5

    # Recalculate a deterministic subset of official posterior rows directly.
    selected = np.array([0, 137, 999, 4096, 10001, 19999])
    direct = []
    for row in selected:
        y = np.asarray(rho[row]) * SCALE
        e = np.asarray(sig[row]) * SCALE
        w = 1.0 / np.square(e)
        numerator = np.sum(y * hd * w)
        denominator = np.sum(np.square(hd) * w)
        direct.append(float(numerator / math.sqrt(denominator)))
    recorded = posterior.loc[selected, "hd_snr"].to_numpy()

    checks = {
        "pair_count_is_67_choose_2": bool(len(xi) == 67 * 66 // 2 == len(pair_table)),
        "posterior_shape_is_20000_by_2211": bool(rho.shape == sig.shape == (20000, 2211)),
        "all_arrays_finite": bool(all(np.isfinite(a).all() for a in (xi, hd, rho, sig))),
        "all_uncertainties_positive": bool(np.min(sig) > 0),
        "hd_formula_max_abs_error": float(np.max(np.abs(hd - hd_rebuilt))),
        "pair_table_xi_max_abs_error": float(np.max(np.abs(pair_table["xi_rad"].to_numpy() - xi))),
        "pair_table_hd_max_abs_error": float(np.max(np.abs(pair_table["hd"].to_numpy() - hd))),
        "selected_posterior_snr_max_abs_error": float(np.max(np.abs(np.asarray(direct) - recorded))),
        "summary_mean_snr_abs_error": float(abs(
            posterior["hd_snr"].mean()
            - summary["variants"]["fixed_gamma_13_over_3"]["posterior_hd_snr"]["mean"]
        )),
        "figure_exists_and_nonempty": bool((RESULTS / "T442_GEOMETRY_FIRST.png").stat().st_size > 100_000),
    }
    checks["validation_pass"] = bool(
        checks["pair_count_is_67_choose_2"]
        and checks["posterior_shape_is_20000_by_2211"]
        and checks["all_arrays_finite"]
        and checks["all_uncertainties_positive"]
        and checks["hd_formula_max_abs_error"] < 1e-12
        and checks["pair_table_xi_max_abs_error"] < 1e-12
        and checks["pair_table_hd_max_abs_error"] < 1e-12
        and checks["selected_posterior_snr_max_abs_error"] < 1e-12
        and checks["summary_mean_snr_abs_error"] < 1e-12
        and checks["figure_exists_and_nonempty"]
    )
    (RESULTS / "T442_VALIDATION.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
