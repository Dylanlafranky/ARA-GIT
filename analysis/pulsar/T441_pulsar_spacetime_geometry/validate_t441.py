"""Independent consistency and sensitivity checks for T441 derived tables."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def hd(theta_rad: np.ndarray) -> np.ndarray:
    x = (1.0 - np.cos(theta_rad)) / 2.0
    out = 0.5 + 1.5 * x * np.log(np.maximum(x, 1e-300)) - 0.25 * x
    return np.where(x == 0, 0.5, out)


pairs = pd.read_csv(RESULTS / "T441_PAIR_GEOMETRY.csv")
profile = pd.read_csv(RESULTS / "T441_PULSAR_PROFILE.csv")
dmx = pd.read_csv(RESULTS / "T441_DMX_AUDIT.csv").set_index("pulsar")

recomputed_hd = hd(np.radians(pairs["theta_deg"].to_numpy(float)))
thresholds = []
for minimum in [8, 12, 16, 20, 24, 30, 36]:
    cut = pairs[pairs["shared_bins"] >= minimum]
    thresholds.append(
        {
            "minimum_shared_bins": minimum,
            "pairs": int(len(cut)),
            "spearman_hd_vs_timing": float(spearmanr(cut["hd"], cut["pearson_r"]).statistic)
            if len(cut) >= 3
            else None,
            "median_timing_r": float(cut["pearson_r"].median()) if len(cut) else None,
        }
    )

dmx_abs = dmx["spearman_residual_dmx"].abs().to_dict()
pair_dmx = []
for row in pairs.itertuples():
    if row.pulsar_a in dmx_abs and row.pulsar_b in dmx_abs:
        pair_dmx.append((abs(row.pearson_r), (dmx_abs[row.pulsar_a] + dmx_abs[row.pulsar_b]) / 2.0))
pair_dmx = np.asarray(pair_dmx, dtype=float)

angle_bins = pd.cut(pairs["theta_deg"], np.linspace(0, 180, 13), include_lowest=True)
angle_summary = (
    pairs.assign(angle_bin=angle_bins)
    .groupby("angle_bin", observed=True)
    .agg(
        pairs=("pearson_r", "size"),
        median_theta_deg=("theta_deg", "median"),
        median_timing_r=("pearson_r", "median"),
        q25_timing_r=("pearson_r", lambda x: x.quantile(0.25)),
        q75_timing_r=("pearson_r", lambda x: x.quantile(0.75)),
    )
    .reset_index(drop=True)
)

validation = {
    "rows": int(len(pairs)),
    "expected_complete_pair_count": int(len(profile) * (len(profile) - 1) / 2),
    "duplicate_unordered_pairs": int(
        pairs.assign(key=pairs.apply(lambda r: "|".join(sorted([r.pulsar_a, r.pulsar_b])), axis=1))["key"].duplicated().sum()
    ),
    "finite_pair_rows": int(np.isfinite(pairs[["theta_deg", "hd", "pearson_r", "spearman_r"]]).all(axis=1).sum()),
    "theta_min_deg": float(pairs["theta_deg"].min()),
    "theta_max_deg": float(pairs["theta_deg"].max()),
    "maximum_hd_recalculation_error": float(np.max(np.abs(recomputed_hd - pairs["hd"].to_numpy(float)))),
    "minimum_shared_bins": int(pairs["shared_bins"].min()),
    "threshold_sensitivity": thresholds,
    "abs_timing_vs_dmx_contamination_spearman": float(spearmanr(pair_dmx[:, 0], pair_dmx[:, 1]).statistic),
    "angle_bin_summary": angle_summary.to_dict(orient="records"),
}

(RESULTS / "T441_VALIDATION.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
angle_summary.to_csv(RESULTS / "T441_ANGLE_BIN_SUMMARY.csv", index=False)
print(json.dumps(validation, indent=2))
