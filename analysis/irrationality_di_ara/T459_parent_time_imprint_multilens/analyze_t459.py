"""T459: real multi-lens test of a parent-Time imprint on Light children.

The analysis deliberately separates three questions:
1. Can the same frozen lag estimator recover transferable branch timing?
2. Does the independent Light/coherence versus residual/connection plane bend or
   return when followed chronologically within an observing season?
3. How do the observed delays sit beside published parent-scale distance context?

The third question is static and descriptive. Published time-delay distances use
the delays in their inference, so they are not an independent Information-cubed
lock and are never used to train or score the timing estimator.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

SEASON_GAP_DAYS = 60.0
HOLDOUT_SEASONS = 3
MAX_INTERP_GAP_DAYS = 20.0
LAG_GRID = np.round(np.arange(-120.0, 120.0 + 0.1, 0.2), 1)
RNG_SEED = 459
C_M_S = 299_792_458.0
MPC_M = 3.085677581491367e22


@dataclass(frozen=True)
class SystemSpec:
    system: str
    images: tuple[str, ...]
    files: tuple[str, ...]
    table_ids: tuple[str, ...]
    published_delays: dict[str, float]
    published_sigmas: dict[str, float]
    ddt_mpc: float
    ddt_plus_mpc: float
    ddt_minus_mpc: float
    source_url: str


SYSTEMS = (
    SystemSpec(
        system="HE0435−1223",
        images=("A", "B", "C", "D"),
        files=("HE0435_fig2.tsv",),
        table_ids=("J/MNRAS/465/4914/fig2",),
        published_delays={"A": -8.8, "B": 0.0, "C": -7.7, "D": 5.0},
        published_sigmas={"A": 0.8, "B": 0.0, "C": 1.06, "D": 1.20},
        ddt_mpc=2707.0,
        ddt_plus_mpc=183.0,
        ddt_minus_mpc=168.0,
        source_url="https://cdsarc.cds.unistra.fr/viz-bin/cat/J/MNRAS/465/4914",
    ),
    SystemSpec(
        system="RXJ1131−1231",
        images=("A", "B", "C", "D"),
        files=("RXJ1131_fig4.tsv",),
        table_ids=("J/A+A/556/A22/fig4",),
        published_delays={"A": 0.7, "B": 0.0, "C": -0.4, "D": 91.4},
        published_sigmas={"A": 1.2, "B": 0.0, "C": 1.5, "D": 1.2},
        ddt_mpc=2096.0,
        ddt_plus_mpc=98.0,
        ddt_minus_mpc=83.0,
        source_url="https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A%2bA/556/A22",
    ),
    SystemSpec(
        system="WFI2033−4723",
        images=("A", "B", "C"),
        files=("WFI2033_c2.tsv", "WFI2033_ecam.tsv"),
        table_ids=("J/A+A/629/A97/c2", "J/A+A/629/A97/ecam"),
        published_delays={"A": 36.2, "B": 0.0, "C": 59.4},
        published_sigmas={"A": 0.75, "B": 0.0, "C": 1.3},
        ddt_mpc=4784.0,
        ddt_plus_mpc=399.0,
        ddt_minus_mpc=248.0,
        source_url="https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A%2bA/629/A97",
    ),
)

PG1115 = {
    "system": "PG1115+080",
    "file": "PG1115_fig2.tsv",
    "table_id": "J/A+A/616/A183/fig2",
    "ddt_mpc": 1470.0,
    "ddt_plus_mpc": 137.0,
    "ddt_minus_mpc": 127.0,
    "pair_delays": {"A−B": 8.3, "A−C": 9.9, "B−C": 18.8},
    "source_url": "https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A%2bA/616/A183",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_vizier(path: Path) -> pd.DataFrame:
    raw = pd.read_csv(path, sep="\t", comment="#", dtype=str)
    raw.columns = [str(column).strip() for column in raw.columns]
    return raw


def load_system(spec: SystemSpec) -> pd.DataFrame:
    blocks: list[pd.DataFrame] = []
    for filename in spec.files:
        raw = read_vizier(SOURCE / filename)
        time_col = "MHJD" if "MHJD" in raw.columns else "HJD"
        rename: dict[str, str] = {time_col: "mjd"}
        for image in spec.images:
            mag_col = f"mag{image}" if f"mag{image}" in raw.columns else f"{image}mag"
            err_col = f"e_mag{image}" if f"e_mag{image}" in raw.columns else f"e_{image}mag"
            rename[mag_col] = f"mag{image}"
            rename[err_col] = f"e_mag{image}"
        required = list(rename)
        missing = [column for column in required if column not in raw.columns]
        if missing:
            raise ValueError(f"{filename}: missing expected columns {missing}")
        part = raw[required + (["Tel"] if "Tel" in raw.columns else [])].rename(columns=rename).copy()
        numeric = ["mjd", *[f"mag{i}" for i in spec.images], *[f"e_mag{i}" for i in spec.images]]
        for column in numeric:
            part[column] = pd.to_numeric(part[column], errors="coerce")
        part = part.dropna(subset=numeric).copy()
        if time_col == "HJD":
            part["mjd"] = part.mjd - 2_400_000.0
        if "Tel" in part.columns:
            part["instrument"] = part.Tel.fillna("unknown").astype(str).str.strip()
            part = part.drop(columns="Tel")
        else:
            part["instrument"] = Path(filename).stem.replace("WFI2033_", "").replace("_fig2", "")
        part["source_file"] = filename
        blocks.append(part)

    data = pd.concat(blocks, ignore_index=True).sort_values(["mjd", "instrument"]).reset_index(drop=True)
    data = data.drop_duplicates(subset=["mjd", "instrument"], keep="first").reset_index(drop=True)
    data["system"] = spec.system
    data["season"] = data.mjd.diff().fillna(0.0).gt(SEASON_GAP_DAYS).cumsum().astype(int) + 1
    seasons = int(data.season.nunique())
    if seasons < HOLDOUT_SEASONS + 3:
        raise ValueError(f"{spec.system}: only {seasons} seasons; frozen split is not supportable")
    first_holdout = seasons - HOLDOUT_SEASONS + 1
    data["split"] = np.where(data.season.ge(first_holdout), "holdout", "development")
    data["year_approx"] = 2000.0 + (data.mjd - 51544.5) / 365.25
    return data


def weighted_offset(values: np.ndarray, weights: np.ndarray) -> float:
    good = np.isfinite(values) & np.isfinite(weights) & (weights > 0)
    if not good.any():
        return np.nan
    return float(np.sum(values[good] * weights[good]) / np.sum(weights[good]))


def interpolate_candidate(
    reference_time: np.ndarray,
    candidate_time: np.ndarray,
    candidate_mag: np.ndarray,
    candidate_err: np.ndarray,
    delay_days: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    shifted = candidate_time - delay_days
    order = np.argsort(shifted)
    shifted, mag, err = shifted[order], candidate_mag[order], candidate_err[order]
    right = np.searchsorted(shifted, reference_time, side="left")
    left = right - 1
    valid = (left >= 0) & (right < len(shifted))
    lc = np.clip(left, 0, len(shifted) - 1)
    rc = np.clip(right, 0, len(shifted) - 1)
    dl, dr = reference_time - shifted[lc], shifted[rc] - reference_time
    valid &= (dl >= 0) & (dr >= 0) & (dl <= MAX_INTERP_GAP_DAYS) & (dr <= MAX_INTERP_GAP_DAYS)
    span = np.maximum(shifted[rc] - shifted[lc], 1e-12)
    alpha = np.clip(dl / span, 0.0, 1.0)
    interp = (1.0 - alpha) * mag[lc] + alpha * mag[rc]
    var = (1.0 - alpha) ** 2 * err[lc] ** 2 + alpha**2 * err[rc] ** 2
    taper = np.clip(1.0 - np.maximum(dl, dr) / MAX_INTERP_GAP_DAYS, 0.0, 1.0)
    return interp, np.sqrt(var), taper, valid


def score_delay(
    frame: pd.DataFrame,
    image: str,
    delay_days: float,
    override: dict[str, np.ndarray] | None = None,
) -> dict[str, float]:
    residuals: list[np.ndarray] = []
    weights_out: list[np.ndarray] = []
    correlations: list[tuple[float, int]] = []
    offsets: list[float] = []
    matched = 0
    # Instruments are kept separate so interpolation never invents a bridge
    # across a camera/telescope boundary.
    for instrument, part in frame.groupby("instrument", sort=False):
        part = part.sort_values("mjd").reset_index(drop=True)
        t = part.mjd.to_numpy(float)
        ref_mag = part.magB.to_numpy(float)
        ref_err = part.e_magB.to_numpy(float)
        cand_mag = (
            override[instrument]
            if override is not None and instrument in override
            else part[f"mag{image}"].to_numpy(float)
        )
        cand_err = part[f"e_mag{image}"].to_numpy(float)
        interp, interp_err, taper, valid = interpolate_candidate(t, t, cand_mag, cand_err, delay_days)
        variance = ref_err**2 + interp_err**2
        weights = np.divide(taper, variance, out=np.zeros_like(taper), where=variance > 0)
        adjusted = np.full(len(part), np.nan)
        for season in sorted(part.season.unique()):
            mask = part.season.eq(season).to_numpy() & valid & (weights > 0)
            if mask.sum() < 3:
                continue
            offset = weighted_offset(ref_mag[mask] - interp[mask], weights[mask])
            adjusted[mask] = interp[mask] + offset
            offsets.append(offset)
        used = valid & (weights > 0) & np.isfinite(adjusted)
        if used.sum() >= 5:
            residuals.append(ref_mag[used] - adjusted[used])
            weights_out.append(weights[used])
            corr = float(np.corrcoef(ref_mag[used], adjusted[used])[0, 1])
            if np.isfinite(corr):
                correlations.append((corr, int(used.sum())))
            matched += int(used.sum())
    if matched < 20:
        return {"delay_days": float(delay_days), "dispersion_mag": np.nan, "correlation": np.nan,
                "matched": matched, "mean_offset_mag": np.nan}
    residual = np.concatenate(residuals)
    weights = np.concatenate(weights_out)
    dispersion = float(np.sqrt(np.average(residual**2, weights=weights)))
    correlation = float(np.average([v for v, _ in correlations], weights=[n for _, n in correlations]))
    return {"delay_days": float(delay_days), "dispersion_mag": dispersion, "correlation": correlation,
            "matched": matched, "mean_offset_mag": float(np.mean(offsets))}


def lag_scan(frame: pd.DataFrame, image: str) -> pd.DataFrame:
    out = pd.DataFrame([score_delay(frame, image, float(lag)) for lag in LAG_GRID])
    out["image"] = image
    valid = out.dropna(subset=["dispersion_mag"])
    if valid.empty:
        raise ValueError(f"No usable lag scores for image {image}")
    best = float(valid.loc[valid.dispersion_mag.idxmin(), "delay_days"])
    minimum = float(valid.dispersion_mag.min())
    out["best_delay_days"] = best
    out["relative_dispersion"] = out.dispersion_mag / minimum
    return out


def shuffled_override(frame: pd.DataFrame, image: str, rng: np.random.Generator) -> dict[str, np.ndarray]:
    answer: dict[str, np.ndarray] = {}
    for instrument, part in frame.groupby("instrument", sort=False):
        part = part.sort_values("mjd").reset_index(drop=True)
        values = part[f"mag{image}"].to_numpy(float).copy()
        for season in sorted(part.season.unique()):
            idx = np.flatnonzero(part.season.eq(season).to_numpy())
            values[idx] = values[rng.permutation(idx)]
        answer[instrument] = values
    return answer


def build_aligned_grid(data: pd.DataFrame, spec: SystemSpec, delays: dict[str, float]) -> pd.DataFrame:
    blocks: list[pd.DataFrame] = []
    for (split, instrument), part in data.groupby(["split", "instrument"], sort=False):
        part = part.sort_values("mjd").reset_index(drop=True)
        t = part.mjd.to_numpy(float)
        block = part[["system", "mjd", "year_approx", "season", "split", "instrument"]].copy()
        for image in spec.images:
            if image == "B":
                values = part.magB.to_numpy(float)
                valid = np.ones(len(part), dtype=bool)
            else:
                values, _, _, valid = interpolate_candidate(
                    t, t, part[f"mag{image}"].to_numpy(float), part[f"e_mag{image}"].to_numpy(float), delays[image]
                )
            centred = np.full(len(part), np.nan)
            for season in sorted(part.season.unique()):
                mask = part.season.eq(season).to_numpy() & valid
                if mask.sum() >= 3:
                    centred[mask] = -(values[mask] - np.nanmedian(values[mask]))
            block[f"brightness_{image}"] = centred
        cols = [f"brightness_{image}" for image in spec.images]
        matrix = block[cols].to_numpy(float)
        block["common_brightness_mag"] = np.nanmedian(matrix, axis=1)
        block["available_images"] = np.sum(np.isfinite(matrix), axis=1)
        block["residual_rms_mag"] = np.sqrt(
            np.nanmean((matrix - block.common_brightness_mag.to_numpy()[:, None]) ** 2, axis=1)
        )
        blocks.append(block)
    return pd.concat(blocks, ignore_index=True).sort_values(["mjd", "instrument"]).reset_index(drop=True)


def rolling_geometry(grid: pd.DataFrame, images: tuple[str, ...]) -> pd.DataFrame:
    rows: list[dict] = []
    columns = [f"brightness_{image}" for image in images]
    for (split, instrument, season), part in grid.groupby(["split", "instrument", "season"], sort=False):
        part = part.sort_values("mjd").reset_index(drop=True)
        if len(part) < 12:
            continue
        half = max(5, min(12, len(part) // 4))
        for idx in range(len(part)):
            lo, hi = max(0, idx - half), min(len(part), idx + half + 1)
            window = part.iloc[lo:hi]
            if len(window) < 10:
                continue
            corrs: list[float] = []
            for first_index, first in enumerate(columns):
                for second in columns[first_index + 1:]:
                    pair = window[[first, second]].dropna()
                    if len(pair) >= 8 and pair[first].std() > 0 and pair[second].std() > 0:
                        value = float(pair[first].corr(pair[second]))
                        if np.isfinite(value):
                            corrs.append(value)
            if len(corrs) < max(1, len(images) - 1):
                continue
            rows.append({
                "system": str(part.loc[idx, "system"]), "mjd": float(part.loc[idx, "mjd"]),
                "year_approx": float(part.loc[idx, "year_approx"]), "season": int(season),
                "split": split, "instrument": instrument, "shared_correlation": float(np.mean(corrs)),
                "residual_rms_mag": float(np.nanmedian(window.residual_rms_mag)),
            })
    geometry = pd.DataFrame(rows)
    if geometry.empty:
        raise ValueError("Rolling geometry produced no usable windows")
    dev = geometry[geometry.split.eq("development")]
    scale = float(dev.residual_rms_mag.quantile(0.95))
    geometry["light_coherence_ara"] = np.clip(1.0 + geometry.shared_correlation, 0.0, 2.0)
    geometry["connection_residual_ara"] = np.clip(2.0 * geometry.residual_rms_mag / scale, 0.0, 2.0)
    geometry["residual_scale_p95_mag"] = scale
    return geometry


def smooth_sequence(values: np.ndarray) -> np.ndarray:
    if len(values) < 5:
        return values.copy()
    return pd.DataFrame(values, columns=["x", "y"]).rolling(5, center=True, min_periods=1).median().to_numpy(float)


def path_metrics(values: np.ndarray) -> dict[str, float]:
    points = smooth_sequence(values)
    steps = np.diff(points, axis=0)
    lengths = np.linalg.norm(steps, axis=1)
    keep = lengths > 1e-10
    steps, lengths = steps[keep], lengths[keep]
    if len(steps) < 3:
        return {key: np.nan for key in ("path_length", "endpoint_distance", "return_ratio", "total_abs_turn_rad",
                                        "signed_turn_rad", "turn_consistency", "loop_area_norm")}
    path_length = float(lengths.sum())
    endpoint = float(np.linalg.norm(points[-1] - points[0]))
    excursion = float(np.max(np.linalg.norm(points - points[0], axis=1)))
    angles = np.arctan2(steps[:, 1], steps[:, 0])
    turns = np.angle(np.exp(1j * np.diff(angles)))
    total_abs = float(np.sum(np.abs(turns)))
    signed = float(np.sum(turns))
    consistency = abs(signed) / total_abs if total_abs > 0 else np.nan
    closed = np.vstack([points, points[0]])
    area = 0.5 * abs(float(np.sum(closed[:-1, 0] * closed[1:, 1] - closed[1:, 0] * closed[:-1, 1])))
    return {
        "path_length": path_length,
        "endpoint_distance": endpoint,
        "return_ratio": endpoint / max(excursion, 1e-12),
        "total_abs_turn_rad": total_abs,
        "signed_turn_rad": signed,
        "turn_consistency": consistency,
        "loop_area_norm": area / max(path_length**2, 1e-12),
    }


def trajectory_tests(geometry: pd.DataFrame, rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    phase_rows: list[dict] = []
    metric_rows: list[dict] = []
    control_rows: list[dict] = []
    for (system, split, instrument, season), part in geometry.groupby(
        ["system", "split", "instrument", "season"], sort=False
    ):
        part = part.sort_values("mjd").reset_index(drop=True)
        if len(part) < 12:
            continue
        part["local_phase"] = np.linspace(0.0, 1.0, len(part))
        part["phase_bin"] = np.minimum((part.local_phase * 10).astype(int), 9)
        binned = part.groupby("phase_bin", as_index=False).agg(
            local_phase=("local_phase", "median"),
            light_coherence_ara=("light_coherence_ara", "median"),
            connection_residual_ara=("connection_residual_ara", "median"),
            points=("mjd", "size"),
        )
        if len(binned) < 7:
            continue
        for row in binned.itertuples(index=False):
            phase_rows.append({"system": system, "split": split, "instrument": instrument,
                               "season": int(season), **row._asdict()})
        values = binned[["light_coherence_ara", "connection_residual_ara"]].to_numpy(float)
        real = path_metrics(values)
        reverse = path_metrics(values[::-1])
        metric_rows.append({"system": system, "split": split, "instrument": instrument,
                            "season": int(season), "ordering": "chronological", **real})
        metric_rows.append({"system": system, "split": split, "instrument": instrument,
                            "season": int(season), "ordering": "time reversed", **reverse})
        shuffled_metrics: list[dict[str, float]] = []
        for _ in range(200):
            shuffled_metrics.append(path_metrics(values[rng.permutation(len(values))]))
        shuffled = pd.DataFrame(shuffled_metrics)
        for metric in ("return_ratio", "turn_consistency", "loop_area_norm"):
            observed = real[metric]
            if metric == "return_ratio":
                p = (1 + int((shuffled[metric] <= observed).sum())) / (1 + len(shuffled))
            else:
                p = (1 + int((shuffled[metric] >= observed).sum())) / (1 + len(shuffled))
            control_rows.append({
                "system": system, "split": split, "instrument": instrument, "season": int(season),
                "metric": metric, "observed": observed, "shuffle_median": float(shuffled[metric].median()),
                "shuffle_q05": float(shuffled[metric].quantile(0.05)),
                "shuffle_q95": float(shuffled[metric].quantile(0.95)), "empirical_p": p,
            })
    return pd.DataFrame(phase_rows), pd.DataFrame(metric_rows), pd.DataFrame(control_rows)


def source_inventory(all_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows: list[dict] = []
    spec_lookup = {spec.system: spec for spec in SYSTEMS}
    for system, data in all_data.items():
        spec = spec_lookup[system]
        for filename, table_id in zip(spec.files, spec.table_ids):
            path = SOURCE / filename
            rows.append({"system": system, "file": filename, "table_id": table_id, "bytes": path.stat().st_size,
                         "sha256": sha256(path), "usable_rows_system": len(data), "seasons": data.season.nunique(),
                         "development_seasons": data[data.split.eq("development")].season.nunique(),
                         "holdout_seasons": data[data.split.eq("holdout")].season.nunique(), "status": "usable real data"})
    pg_path = SOURCE / PG1115["file"]
    pg_raw = read_vizier(pg_path)
    pg_numeric = pd.to_numeric(pg_raw.MHJD, errors="coerce")
    rows.append({"system": PG1115["system"], "file": PG1115["file"], "table_id": PG1115["table_id"],
                 "bytes": pg_path.stat().st_size, "sha256": sha256(pg_path),
                 "usable_rows_system": int(pg_numeric.notna().sum()), "seasons": 1,
                 "development_seasons": 0, "holdout_seasons": 0,
                 "status": "static external comparison only; one season"})
    for bad in sorted(SOURCE.glob("*_invalid_bot_challenge.html")):
        rows.append({"system": "excluded", "file": bad.name, "table_id": "none", "bytes": bad.stat().st_size,
                     "sha256": sha256(bad), "usable_rows_system": 0, "seasons": 0, "development_seasons": 0,
                     "holdout_seasons": 0, "status": "quarantined anti-bot HTML; never analysed"})
    return pd.DataFrame(rows)


def main() -> None:
    rng = np.random.default_rng(RNG_SEED)
    all_data = {spec.system: load_system(spec) for spec in SYSTEMS}
    inventory = source_inventory(all_data)
    data_all = pd.concat(all_data.values(), ignore_index=True)
    season_summary = data_all.groupby(["system", "season", "split", "instrument"], as_index=False).agg(
        start_mjd=("mjd", "min"), end_mjd=("mjd", "max"), epochs=("mjd", "size")
    )
    season_summary["duration_days"] = season_summary.end_mjd - season_summary.start_mjd

    lag_scans: list[pd.DataFrame] = []
    loso_rows: list[dict] = []
    control_rows: list[dict] = []
    delay_rows: list[dict] = []
    grid_rows: list[pd.DataFrame] = []
    geometry_rows: list[pd.DataFrame] = []

    for spec in SYSTEMS:
        data = all_data[spec.system]
        dev = data[data.split.eq("development")].reset_index(drop=True)
        holdout = data[data.split.eq("holdout")].reset_index(drop=True)
        delays = {"B": 0.0}
        for image in spec.images:
            if image == "B":
                continue
            scan = lag_scan(dev, image)
            scan["system"] = spec.system
            lag_scans.append(scan)
            delays[image] = float(scan.best_delay_days.iloc[0])
        # Leave-one-season-out uses the same frozen full grid.
        for omitted in sorted(dev.season.unique()):
            subset = dev[~dev.season.eq(omitted)].reset_index(drop=True)
            for image in spec.images:
                if image == "B":
                    continue
                scan = lag_scan(subset, image)
                best = scan.loc[scan.dispersion_mag.idxmin()]
                loso_rows.append({"system": spec.system, "omitted_season": int(omitted), "image": image,
                                  "delay_days": float(best.delay_days), "dispersion_mag": float(best.dispersion_mag)})
        for image in spec.images:
            if image == "B":
                continue
            shuffled = shuffled_override(holdout, image, rng)
            candidates = (
                ("Learned development delay", delays[image], None),
                ("Zero delay", 0.0, None),
                ("Wrong sign", -delays[image], None),
                ("Within-season chronology shuffled", delays[image], shuffled),
                ("Published landmark", spec.published_delays[image], None),
            )
            scored: dict[str, dict[str, float]] = {}
            for control, lag, override in candidates:
                score = score_delay(holdout, image, lag, override)
                scored[control] = score
                control_rows.append({"system": spec.system, "image": image, "control": control, **score})
            branch_loso = pd.DataFrame(loso_rows)
            branch_loso = branch_loso[(branch_loso.system.eq(spec.system)) & (branch_loso.image.eq(image))]
            live = scored["Learned development delay"]
            zero = scored["Zero delay"]
            delay_rows.append({
                "system": spec.system, "image": image, "branch": f"{image}−B",
                "learned_delay_days": delays[image], "published_delay_days": spec.published_delays[image],
                "published_sigma_days": spec.published_sigmas[image],
                "absolute_error_days": abs(delays[image] - spec.published_delays[image]),
                "loso_median_days": float(branch_loso.delay_days.median()),
                "loso_q25_days": float(branch_loso.delay_days.quantile(0.25)),
                "loso_q75_days": float(branch_loso.delay_days.quantile(0.75)),
                "holdout_live_dispersion_mag": live["dispersion_mag"],
                "holdout_zero_dispersion_mag": zero["dispersion_mag"],
                "holdout_improvement_pct": 100.0 * (zero["dispersion_mag"] - live["dispersion_mag"]) / zero["dispersion_mag"],
                "holdout_live_correlation": live["correlation"], "holdout_zero_correlation": zero["correlation"],
            })
        grid = build_aligned_grid(data, spec, delays)
        geometry = rolling_geometry(grid, spec.images)
        grid_rows.append(grid)
        geometry_rows.append(geometry)

    lag_all = pd.concat(lag_scans, ignore_index=True)
    loso = pd.DataFrame(loso_rows)
    controls = pd.DataFrame(control_rows)
    delays = pd.DataFrame(delay_rows)
    grid = pd.concat(grid_rows, ignore_index=True)
    geometry = pd.concat(geometry_rows, ignore_index=True)
    phase, path_metrics_table, path_controls = trajectory_tests(geometry, rng)

    raw_long_rows: list[pd.DataFrame] = []
    for spec in SYSTEMS:
        data = all_data[spec.system]
        for image in spec.images:
            part = data[["system", "mjd", "year_approx", "season", "split", "instrument", f"mag{image}", f"e_mag{image}"]].copy()
            part.columns = ["system", "mjd", "year_approx", "season", "split", "instrument", "magnitude", "magnitude_error"]
            part["image"] = image
            part["brightness_proxy"] = -(part.magnitude - part.groupby(["season", "instrument"]).magnitude.transform("median"))
            raw_long_rows.append(part)
    raw_long = pd.concat(raw_long_rows, ignore_index=True)

    aligned_long_rows: list[pd.DataFrame] = []
    for spec in SYSTEMS:
        part = grid[grid.system.eq(spec.system)].copy()
        melted = part.melt(
            id_vars=["system", "mjd", "year_approx", "season", "split", "instrument", "common_brightness_mag", "residual_rms_mag"],
            value_vars=[f"brightness_{image}" for image in spec.images], var_name="image", value_name="centred_brightness_mag"
        )
        melted["image"] = melted.image.str.replace("brightness_", "", regex=False)
        aligned_long_rows.append(melted)
    aligned_long = pd.concat(aligned_long_rows, ignore_index=True)

    # Static bridge: delays and distance context are intentionally not used in
    # chronological model fitting. Implied Fermat potential is post-hoc only.
    spec_lookup = {spec.system: spec for spec in SYSTEMS}
    bridge_rows: list[dict] = []
    for row in delays.itertuples(index=False):
        spec = spec_lookup[row.system]
        delta_phi = C_M_S * row.published_delay_days * 86400.0 / (spec.ddt_mpc * MPC_M)
        bridge_rows.append({
            "system": row.system, "branch": row.branch, "published_delay_days": row.published_delay_days,
            "learned_delay_days": row.learned_delay_days, "Ddt_Mpc": spec.ddt_mpc,
            "Ddt_plus_Mpc": spec.ddt_plus_mpc, "Ddt_minus_Mpc": spec.ddt_minus_mpc,
            "implied_delta_phi_1e12": delta_phi * 1e12, "role": "static post-hoc context; not independent",
        })
    for branch, delay in PG1115["pair_delays"].items():
        delta_phi = C_M_S * delay * 86400.0 / (PG1115["ddt_mpc"] * MPC_M)
        bridge_rows.append({
            "system": PG1115["system"], "branch": branch, "published_delay_days": delay,
            "learned_delay_days": np.nan, "Ddt_Mpc": PG1115["ddt_mpc"],
            "Ddt_plus_Mpc": PG1115["ddt_plus_mpc"], "Ddt_minus_Mpc": PG1115["ddt_minus_mpc"],
            "implied_delta_phi_1e12": delta_phi * 1e12, "role": "one-season static comparison only",
        })
    bridge = pd.DataFrame(bridge_rows)
    system_bridge = bridge.groupby("system", as_index=False).agg(
        Ddt_Mpc=("Ddt_Mpc", "first"), median_abs_delay_days=("published_delay_days", lambda s: float(np.median(np.abs(s)))),
        max_abs_delay_days=("published_delay_days", lambda s: float(np.max(np.abs(s)))),
        median_abs_delta_phi_1e12=("implied_delta_phi_1e12", lambda s: float(np.median(np.abs(s)))),
        branches=("branch", "size"),
    ).sort_values("Ddt_Mpc")
    system_bridge["static_order"] = np.arange(1, len(system_bridge) + 1)

    summary_by_system = delays.groupby("system", as_index=False).agg(
        branches=("branch", "size"), median_abs_error_days=("absolute_error_days", "median"),
        branches_beating_zero=("holdout_improvement_pct", lambda s: int((s > 0).sum())),
        median_holdout_improvement_pct=("holdout_improvement_pct", "median"),
    )
    summary_by_system = summary_by_system.merge(
        data_all.groupby("system", as_index=False).agg(epochs=("mjd", "size"), seasons=("season", "nunique"),
                                                        instruments=("instrument", "nunique")), on="system"
    )
    holdout_paths = path_metrics_table[(path_metrics_table.split.eq("holdout")) & (path_metrics_table.ordering.eq("chronological"))]
    path_summary = holdout_paths.groupby("system", as_index=False).agg(
        holdout_paths=("season", "size"), median_return_ratio=("return_ratio", "median"),
        median_turn_consistency=("turn_consistency", "median"), median_loop_area_norm=("loop_area_norm", "median"),
        median_signed_turn_rad=("signed_turn_rad", "median"),
    )
    summary_by_system = summary_by_system.merge(path_summary, on="system", how="left")

    crosswalk = pd.DataFrame([
        {"ara_identity": "Parent Time P_T", "science_measurement": "relative path-arrival delay shared by multiple images",
         "status": "inferred parent imprint; not directly isolated", "unit": "days"},
        {"ara_identity": "Light children C_L,i", "science_measurement": "observed R-band brightness histories A–D",
         "status": "directly observed", "unit": "magnitude"},
        {"ara_identity": "Connection/extrinsic Γ_C", "science_measurement": "post-alignment branch residual RMS",
         "status": "measured mixture of microlensing, calibration, noise and unresolved structure", "unit": "magnitude / 0–2 display"},
        {"ara_identity": "Parent-scale distance context", "science_measurement": "published time-delay distance D_dt",
         "status": "external and model-dependent; not an independent lock", "unit": "Mpc"},
        {"ara_identity": "Bend/reclosure", "science_measurement": "chronological path in independent coherence–residual plane",
         "status": "tested within seasons; separate from static cross-lens ordering", "unit": "dimensionless path geometry"},
    ])

    result = {
        "test": "T459",
        "identity": "Parent Time imprint P_T on observed Light children C_L,i",
        "primary_systems": [spec.system for spec in SYSTEMS],
        "static_only_system": PG1115["system"],
        "real_epochs": int(len(data_all)),
        "real_light_measurements": int(sum(len(all_data[s.system]) * len(s.images) for s in SYSTEMS)),
        "systems": int(len(SYSTEMS)),
        "branches": int(len(delays)),
        "branches_beating_zero_holdout": int((delays.holdout_improvement_pct > 0).sum()),
        "median_absolute_published_delay_error_days": float(delays.absolute_error_days.median()),
        "median_holdout_improvement_pct": float(delays.holdout_improvement_pct.median()),
        "chronological_holdout_paths": int(len(holdout_paths)),
        "median_holdout_return_ratio": float(holdout_paths.return_ratio.median()),
        "median_holdout_turn_consistency": float(holdout_paths.turn_consistency.median()),
        "claim_boundary": (
            "Tests transferable relative timing and chronological geometry in real lensed-light children. "
            "It does not directly observe Time, does not independently separate distance from time, and a static lens ordering is not a waveform."
        ),
    }

    outputs = {
        "T459_SOURCE_INVENTORY.csv": inventory,
        "T459_SOURCE_EPOCHS.csv": data_all,
        "T459_SEASON_SUMMARY.csv": season_summary,
        "T459_RAW_LIGHT_CURVES_LONG.csv": raw_long,
        "T459_LAG_SCANS.csv": lag_all,
        "T459_LAG_LOSO.csv": loso,
        "T459_DELAY_SUMMARY.csv": delays,
        "T459_HOLDOUT_CONTROLS.csv": controls,
        "T459_ALIGNED_GRID.csv": grid,
        "T459_ALIGNED_LONG.csv": aligned_long,
        "T459_ROLLING_GEOMETRY.csv": geometry,
        "T459_PHASE_HISTORIES.csv": phase,
        "T459_PATH_METRICS.csv": path_metrics_table,
        "T459_PATH_SHUFFLE_CONTROLS.csv": path_controls,
        "T459_STATIC_PARENT_BRIDGE.csv": bridge,
        "T459_STATIC_SYSTEM_BRIDGE.csv": system_bridge,
        "T459_SYSTEM_SUMMARY.csv": summary_by_system,
        "T459_ARA_SCIENCE_CROSSWALK.csv": crosswalk,
    }
    for filename, frame in outputs.items():
        frame.to_csv(RESULTS / filename, index=False)
    (RESULTS / "T459_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
