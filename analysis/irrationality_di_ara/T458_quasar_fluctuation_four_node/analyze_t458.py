"""Run the frozen T458 real lensed-quasar fluctuation test."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
RESULTS = ROOT / "results"
DATA_PATH = SOURCE / "J_MNRAS_465_4914_fig2.tsv"

IMAGES = ("A", "B", "C", "D")
REFERENCE = "B"
LAG_GRID = np.round(np.arange(-25.0, 25.0 + 0.05, 0.1), 1)
MAX_INTERP_GAP_DAYS = 7.0
SEASON_GAP_DAYS = 60.0
HOLDOUT_SEASONS = 4
RNG_SEED = 458
# Bonvin et al. quote A-anchored pair differences:
# dt_AB=-8.8 d, dt_AC=-1.1 d, dt_AD=-13.8 d.  T458 uses image B as
# its zero, so the same landmarks are A=-8.8, C=-7.7 and D=+5.0 days.
PUBLISHED_DELAYS = {"A": -8.8, "B": 0.0, "C": -7.7, "D": 5.0}
# A is direct; C and D are algebraic B-relative combinations.  Their displayed
# uncertainties use quadrature only as a visual landmark, not a formal covariance.
PUBLISHED_SIGMA = {
    "A": 0.8,
    "B": 0.0,
    "C": float(np.sqrt(0.8**2 + 0.7**2)),
    "D": float(np.sqrt(0.8**2 + 0.9**2)),
}
PUBLISHED_A_ANCHORED = {"AB": -8.8, "AC": -1.1, "AD": -13.8}
D_DT_MPC = 2612.0
C_M_S = 299_792_458.0
MPC_M = 3.085677581491367e22


def load_source() -> pd.DataFrame:
    raw = pd.read_csv(DATA_PATH, sep="\t", comment="#", dtype=str)
    expected = ["MHJD", *[f"mag{i}" for i in IMAGES], *[f"e_mag{i}" for i in IMAGES]]
    missing = [column for column in expected if column not in raw.columns]
    if missing:
        raise ValueError(f"Missing expected source columns: {missing}")
    for column in expected:
        raw[column] = pd.to_numeric(raw[column], errors="coerce")
    data = raw.dropna(subset=expected).sort_values("MHJD").reset_index(drop=True)
    if len(data) < 800:
        raise ValueError(f"Expected at least 800 real epochs, received {len(data)}")
    gaps = data.MHJD.diff().fillna(0.0)
    data["season"] = gaps.gt(SEASON_GAP_DAYS).cumsum().astype(int) + 1
    season_count = int(data.season.nunique())
    if season_count < 8:
        raise ValueError(f"Frozen split requires at least 8 seasons, received {season_count}")
    first_holdout = season_count - HOLDOUT_SEASONS + 1
    data["split"] = np.where(data.season.ge(first_holdout), "holdout", "development")
    data["year_approx"] = 2000.0 + (data.MHJD - 51544.5) / 365.25
    return data


def weighted_offset(values: np.ndarray, weights: np.ndarray) -> float:
    good = np.isfinite(values) & np.isfinite(weights) & (weights > 0)
    if not np.any(good):
        return np.nan
    return float(np.sum(values[good] * weights[good]) / np.sum(weights[good]))


def interpolate_candidate(
    reference_time: np.ndarray,
    candidate_time: np.ndarray,
    candidate_mag: np.ndarray,
    candidate_err: np.ndarray,
    delay_days: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Interpolate a delayed image onto reference source-times without crossing gaps."""
    shifted = candidate_time - delay_days
    order = np.argsort(shifted)
    shifted = shifted[order]
    mag = candidate_mag[order]
    err = candidate_err[order]
    right = np.searchsorted(shifted, reference_time, side="left")
    left = right - 1
    valid = (left >= 0) & (right < len(shifted))
    left_clip = np.clip(left, 0, len(shifted) - 1)
    right_clip = np.clip(right, 0, len(shifted) - 1)
    dl = reference_time - shifted[left_clip]
    dr = shifted[right_clip] - reference_time
    valid &= (dl >= 0) & (dr >= 0) & (dl <= MAX_INTERP_GAP_DAYS) & (dr <= MAX_INTERP_GAP_DAYS)
    span = np.maximum(shifted[right_clip] - shifted[left_clip], 1e-12)
    alpha = np.clip(dl / span, 0.0, 1.0)
    interp_mag = (1.0 - alpha) * mag[left_clip] + alpha * mag[right_clip]
    interp_var = (1.0 - alpha) ** 2 * err[left_clip] ** 2 + alpha**2 * err[right_clip] ** 2
    taper = np.clip(1.0 - np.maximum(dl, dr) / MAX_INTERP_GAP_DAYS, 0.0, 1.0)
    return interp_mag, np.sqrt(interp_var), taper, valid


def score_delay(
    frame: pd.DataFrame,
    image: str,
    delay_days: float,
    candidate_mag_override: np.ndarray | None = None,
) -> dict[str, float]:
    t = frame.MHJD.to_numpy(float)
    ref_mag = frame.magB.to_numpy(float)
    ref_err = frame.e_magB.to_numpy(float)
    cand_mag = (
        candidate_mag_override.astype(float)
        if candidate_mag_override is not None
        else frame[f"mag{image}"].to_numpy(float)
    )
    cand_err = frame[f"e_mag{image}"].to_numpy(float)
    interp_mag, interp_err, taper, valid = interpolate_candidate(t, t, cand_mag, cand_err, delay_days)
    variance = ref_err**2 + interp_err**2
    weights = np.divide(taper, variance, out=np.zeros_like(taper), where=variance > 0)
    weights[~valid] = 0.0
    adjusted = interp_mag.copy()
    offsets: list[float] = []
    for season in sorted(frame.season.unique()):
        mask = frame.season.eq(season).to_numpy() & valid & (weights > 0)
        if mask.sum() < 3:
            continue
        offset = weighted_offset(ref_mag[mask] - interp_mag[mask], weights[mask])
        adjusted[mask] = interp_mag[mask] + offset
        offsets.append(offset)
    used = valid & (weights > 0) & np.isfinite(adjusted)
    if used.sum() < 20:
        return {
            "delay_days": float(delay_days),
            "dispersion_mag": np.nan,
            "correlation": np.nan,
            "matched": int(used.sum()),
            "mean_offset_mag": np.nan,
        }
    residual = ref_mag[used] - adjusted[used]
    dispersion = float(np.sqrt(np.average(residual**2, weights=weights[used])))
    corr = float(np.corrcoef(ref_mag[used], adjusted[used])[0, 1])
    return {
        "delay_days": float(delay_days),
        "dispersion_mag": dispersion,
        "correlation": corr,
        "matched": int(used.sum()),
        "mean_offset_mag": float(np.mean(offsets)) if offsets else np.nan,
    }


def lag_scan(frame: pd.DataFrame, image: str) -> pd.DataFrame:
    rows = [score_delay(frame, image, float(delay)) for delay in LAG_GRID]
    out = pd.DataFrame(rows)
    out["image"] = image
    best_idx = out.dispersion_mag.idxmin()
    out["best_delay_days"] = float(out.loc[best_idx, "delay_days"])
    out["relative_dispersion"] = out.dispersion_mag / float(out.loc[best_idx, "dispersion_mag"])
    return out


def shuffled_magnitudes(frame: pd.DataFrame, image: str, rng: np.random.Generator) -> np.ndarray:
    shuffled = frame[f"mag{image}"].to_numpy(float).copy()
    for season in sorted(frame.season.unique()):
        indices = np.flatnonzero(frame.season.eq(season).to_numpy())
        shuffled[indices] = shuffled[rng.permutation(indices)]
    return shuffled


def aligned_grid(data: pd.DataFrame, delays: dict[str, float]) -> pd.DataFrame:
    """Build an image-retaining common-source grid on the B observation times."""
    rows: list[pd.DataFrame] = []
    for split in ("development", "holdout"):
        part = data[data.split.eq(split)].copy().reset_index(drop=True)
        t = part.MHJD.to_numpy(float)
        block = pd.DataFrame({"source_mhjd": t, "season": part.season, "split": split})
        for image in IMAGES:
            if image == REFERENCE:
                values = part.magB.to_numpy(float)
                valid = np.ones(len(part), dtype=bool)
            else:
                values, _, _, valid = interpolate_candidate(
                    t,
                    t,
                    part[f"mag{image}"].to_numpy(float),
                    part[f"e_mag{image}"].to_numpy(float),
                    delays[image],
                )
            centred = np.full(len(part), np.nan)
            for season in sorted(part.season.unique()):
                mask = part.season.eq(season).to_numpy() & valid
                if mask.sum() < 3:
                    continue
                centred[mask] = -(values[mask] - np.median(values[mask]))
            block[f"brightness_{image}"] = centred
        brightness_cols = [f"brightness_{image}" for image in IMAGES]
        matrix = block[brightness_cols].to_numpy(float)
        block["common_brightness_mag"] = np.nanmedian(matrix, axis=1)
        block["available_images"] = np.sum(np.isfinite(matrix), axis=1)
        block["residual_rms_mag"] = np.sqrt(
            np.nanmean((matrix - block.common_brightness_mag.to_numpy()[:, None]) ** 2, axis=1)
        )
        rows.append(block)
    return pd.concat(rows, ignore_index=True).sort_values("source_mhjd").reset_index(drop=True)


def rolling_geometry(grid: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    brightness_cols = [f"brightness_{image}" for image in IMAGES]
    for split in ("development", "holdout"):
        part = grid[grid.split.eq(split)].reset_index(drop=True)
        for idx in range(len(part)):
            lo = max(0, idx - 12)
            hi = min(len(part), idx + 13)
            window = part.iloc[lo:hi]
            if window.season.nunique() != 1 or len(window) < 10:
                continue
            corrs: list[float] = []
            for first_index, first in enumerate(brightness_cols):
                for second in brightness_cols[first_index + 1 :]:
                    pair = window[[first, second]].dropna()
                    if len(pair) >= 8 and pair[first].std() > 0 and pair[second].std() > 0:
                        corrs.append(float(pair[first].corr(pair[second])))
            if len(corrs) < 3:
                continue
            rows.append(
                {
                    "source_mhjd": float(part.loc[idx, "source_mhjd"]),
                    "season": int(part.loc[idx, "season"]),
                    "split": split,
                    "shared_correlation": float(np.mean(corrs)),
                    "residual_rms_mag": float(np.nanmedian(window.residual_rms_mag)),
                }
            )
    geometry = pd.DataFrame(rows)
    dev_scale = float(geometry.loc[geometry.split.eq("development"), "residual_rms_mag"].quantile(0.95))
    geometry["light_coherence_ara"] = np.clip(1.0 + geometry.shared_correlation, 0.0, 2.0)
    geometry["connection_residual_ara"] = np.clip(2.0 * geometry.residual_rms_mag / dev_scale, 0.0, 2.0)
    geometry["residual_scale_p95_mag"] = dev_scale
    geometry["chronology"] = np.arange(len(geometry))
    return geometry


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    data = load_source()
    development = data[data.split.eq("development")].reset_index(drop=True)
    holdout = data[data.split.eq("holdout")].reset_index(drop=True)
    source_hash = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()

    season_summary = (
        data.groupby(["season", "split"], as_index=False)
        .agg(start_mhjd=("MHJD", "min"), end_mhjd=("MHJD", "max"), epochs=("MHJD", "size"))
    )
    season_summary["duration_days"] = season_summary.end_mhjd - season_summary.start_mhjd

    scans: list[pd.DataFrame] = []
    delays = {REFERENCE: 0.0}
    for image in ("A", "C", "D"):
        scan = lag_scan(development, image)
        scans.append(scan)
        delays[image] = float(scan.best_delay_days.iloc[0])
    lag_scans = pd.concat(scans, ignore_index=True)

    loso_rows: list[dict] = []
    for omitted in sorted(development.season.unique()):
        subset = development[~development.season.eq(omitted)].reset_index(drop=True)
        for image in ("A", "C", "D"):
            scan = lag_scan(subset, image)
            best = scan.loc[scan.dispersion_mag.idxmin()]
            loso_rows.append(
                {
                    "omitted_season": int(omitted),
                    "image": image,
                    "delay_days": float(best.delay_days),
                    "dispersion_mag": float(best.dispersion_mag),
                }
            )
    loso = pd.DataFrame(loso_rows)

    rng = np.random.default_rng(RNG_SEED)
    control_rows: list[dict] = []
    for image in ("A", "C", "D"):
        shuffled = shuffled_magnitudes(holdout, image, rng)
        controls = [
            ("Learned live delay", delays[image], None),
            ("Zero delay", 0.0, None),
            ("Wrong sign", -delays[image], None),
            ("Chronology shuffled", delays[image], shuffled),
            ("Published landmark", PUBLISHED_DELAYS[image], None),
        ]
        for control, delay, override in controls:
            score = score_delay(holdout, image, delay, candidate_mag_override=override)
            control_rows.append({"image": image, "control": control, **score})
    controls = pd.DataFrame(control_rows)

    delay_summary_rows: list[dict] = []
    for image in ("A", "C", "D"):
        branch_loso = loso[loso.image.eq(image)]
        live = controls[(controls.image.eq(image)) & (controls.control.eq("Learned live delay"))].iloc[0]
        zero = controls[(controls.image.eq(image)) & (controls.control.eq("Zero delay"))].iloc[0]
        delay_summary_rows.append(
            {
                "image": image,
                "learned_delay_days": delays[image],
                "published_delay_days": PUBLISHED_DELAYS[image],
                "published_sigma_days": PUBLISHED_SIGMA[image],
                "absolute_error_days": abs(delays[image] - PUBLISHED_DELAYS[image]),
                "loso_median_days": float(branch_loso.delay_days.median()),
                "loso_q25_days": float(branch_loso.delay_days.quantile(0.25)),
                "loso_q75_days": float(branch_loso.delay_days.quantile(0.75)),
                "holdout_live_dispersion_mag": float(live.dispersion_mag),
                "holdout_zero_dispersion_mag": float(zero.dispersion_mag),
                "holdout_dispersion_improvement_pct": float(
                    100.0 * (zero.dispersion_mag - live.dispersion_mag) / zero.dispersion_mag
                ),
                "holdout_live_correlation": float(live.correlation),
                "holdout_zero_correlation": float(zero.correlation),
            }
        )
    delay_summary = pd.DataFrame(delay_summary_rows)
    max_delay = max(abs(value) for key, value in delays.items() if key != REFERENCE)
    delay_summary["time_child_ara"] = 2.0 * delay_summary.learned_delay_days.abs() / max_delay

    grid = aligned_grid(data, delays)
    geometry = rolling_geometry(grid)

    holdout_grid = grid[grid.split.eq("holdout") & grid.available_images.ge(3)].copy()
    variation = holdout_grid.common_brightness_mag.abs()
    feature_row = holdout_grid.loc[variation.idxmax()]
    feature_source_mhjd = float(feature_row.source_mhjd)
    arrivals = pd.DataFrame(
        [
            {
                "feature": "strongest aligned holdout departure",
                "image": image,
                "source_mhjd": feature_source_mhjd,
                "arrival_mhjd": feature_source_mhjd + delays[image],
                "delay_days": delays[image],
            }
            for image in IMAGES
        ]
    )

    bridge_rows: list[dict] = []
    for image in ("A", "C", "D"):
        delay_days = delays[image]
        fermat = C_M_S * delay_days * 86400.0 / (D_DT_MPC * MPC_M)
        bridge_rows.append(
            {
                "image_pair": f"{image}−B",
                "learned_delay_days": delay_days,
                "published_delay_days": PUBLISHED_DELAYS[image],
                "external_Ddt_Mpc": D_DT_MPC,
                "derived_delta_phi": fermat,
                "derived_delta_phi_1e12": fermat * 1e12,
            }
        )
    physical_bridge = pd.DataFrame(bridge_rows)

    crosswalk = pd.DataFrame(
        [
            {
                "ara_node": "T_Ab — relative arrival Time",
                "measurement": "image-to-image fluctuation delay",
                "unit": "days",
                "evidence_level": "directly estimated from real chronology",
                "temporal_degrees": "varies by branch; transferred to holdout",
            },
            {
                "ara_node": "L_aB — Light/information traversal",
                "measurement": "R-band magnitude fluctuation in images A–D",
                "unit": "magnitude",
                "evidence_level": "directly observed",
                "temporal_degrees": "full 13-year history",
            },
            {
                "ara_node": "Γ_bA — lens/connection",
                "measurement": "branch creation plus slow extrinsic residual",
                "unit": "residual magnitude; lens model context",
                "evidence_level": "partly observed, not uniquely separated from noise/microlensing",
                "temporal_degrees": "residual history only",
            },
            {
                "ara_node": "Sexp_Ba — expansion-dependent distance",
                "measurement": "published effective time-delay distance",
                "unit": "Mpc",
                "evidence_level": "external model context, not fitted here",
                "temporal_degrees": "one constant for this system; no waveform",
            },
        ]
    )

    long_raw_rows: list[pd.DataFrame] = []
    for image in IMAGES:
        part = data[["MHJD", "year_approx", "season", "split", f"mag{image}", f"e_mag{image}"]].copy()
        part.columns = ["MHJD", "year_approx", "season", "split", "magnitude", "magnitude_error"]
        part["image"] = image
        part["brightness_proxy"] = -(part.magnitude - part.groupby("season").magnitude.transform("median"))
        long_raw_rows.append(part)
    raw_long = pd.concat(long_raw_rows, ignore_index=True)

    aligned_long = grid.melt(
        id_vars=["source_mhjd", "season", "split", "common_brightness_mag", "residual_rms_mag"],
        value_vars=[f"brightness_{image}" for image in IMAGES],
        var_name="image",
        value_name="centred_brightness_mag",
    )
    aligned_long["image"] = aligned_long.image.str.replace("brightness_", "", regex=False)

    result = {
        "test": "T458",
        "test_type": "real public lensed-quasar chronology; child-scale four-node separation",
        "source_epochs": int(len(data)),
        "source_image_measurements": int(len(data) * len(IMAGES)),
        "source_sha256": source_hash,
        "mhjd_start": float(data.MHJD.min()),
        "mhjd_end": float(data.MHJD.max()),
        "seasons": int(data.season.nunique()),
        "development_seasons": int(development.season.nunique()),
        "holdout_seasons": int(holdout.season.nunique()),
        "development_epochs": int(len(development)),
        "holdout_epochs": int(len(holdout)),
        "learned_delays_days_relative_B": delays,
        "published_delays_days_relative_B": PUBLISHED_DELAYS,
        "published_pair_differences_days_A_anchored": PUBLISHED_A_ANCHORED,
        "median_absolute_delay_error_days": float(delay_summary.absolute_error_days.median()),
        "branches_beating_zero_lag_dispersion": int((delay_summary.holdout_dispersion_improvement_pct > 0).sum()),
        "median_holdout_dispersion_improvement_pct": float(delay_summary.holdout_dispersion_improvement_pct.median()),
        "median_holdout_correlation_gain": float(
            (delay_summary.holdout_live_correlation - delay_summary.holdout_zero_correlation).median()
        ),
        "feature_source_mhjd": feature_source_mhjd,
        "external_Ddt_Mpc": D_DT_MPC,
        "direct_nodes": ["T_Ab", "L_aB"],
        "partial_node": "Γ_bA",
        "external_node": "Sexp_Ba",
        "claim_boundary": (
            "Tests real child timing and Light/connection separation; does not observe a parent Space-expansion waveform."
        ),
    }

    outputs = {
        "T458_SOURCE_EPOCHS.csv": data,
        "T458_RAW_LIGHT_CURVES_LONG.csv": raw_long,
        "T458_SEASON_SUMMARY.csv": season_summary,
        "T458_LAG_SCANS.csv": lag_scans,
        "T458_LAG_LOSO.csv": loso,
        "T458_DELAY_SUMMARY.csv": delay_summary,
        "T458_HOLDOUT_CONTROLS.csv": controls,
        "T458_ALIGNED_GRID.csv": grid,
        "T458_ALIGNED_LONG.csv": aligned_long,
        "T458_ROLLING_GEOMETRY.csv": geometry,
        "T458_FEATURE_ARRIVALS.csv": arrivals,
        "T458_PHYSICAL_BRIDGE.csv": physical_bridge,
        "T458_FOUR_NODE_CROSSWALK.csv": crosswalk,
    }
    for filename, frame in outputs.items():
        frame.to_csv(RESULTS / filename, index=False)
    (RESULTS / "T458_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
