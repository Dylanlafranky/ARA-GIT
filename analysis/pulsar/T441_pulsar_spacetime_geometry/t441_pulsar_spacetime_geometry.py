"""T441: geometry-first pulsar spatial-connection / timing-relation audit.

Uses the public NANOGrav 11-year published residuals and matching timing-model
positions.  This is an exploratory/crosswalk instrument, not a refit of raw
TOAs and not a claim to measure Time as a standalone substance.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
RES_ROOT = SOURCE / "nanograv_11y_residuals"
TIMING_ROOT = SOURCE / "nanograv_11y_timing" / "NANOGrav_11y"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

BIN_DAYS = 90.0
BIN_YEARS = BIN_DAYS / 365.25
ORIGIN_YEAR = 2005.0
MIN_PULSAR_BINS = 12
MIN_PAIR_BINS = 8
N_SKY_PERMUTATIONS = 1000
N_HISTORY_SHIFTS = 250
RNG = np.random.default_rng(441)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def weighted_mean(values: np.ndarray, errors: np.ndarray) -> tuple[float, float]:
    good = np.isfinite(values) & np.isfinite(errors) & (errors > 0)
    if not good.any():
        return float("nan"), float("nan")
    weights = 1.0 / np.square(errors[good])
    return (
        float(np.sum(weights * values[good]) / np.sum(weights)),
        float(np.sqrt(1.0 / np.sum(weights))),
    )


def robust_scale(x: np.ndarray) -> float:
    x = x[np.isfinite(x)]
    if not len(x):
        return float("nan")
    med = np.median(x)
    scale = 1.4826 * np.median(np.abs(x - med))
    if not np.isfinite(scale) or scale <= 0:
        scale = np.std(x, ddof=1)
    return float(scale if scale > 0 else 1.0)


def read_residual(path: Path) -> pd.DataFrame:
    raw = pd.read_csv(
        path,
        sep=r"\s+",
        comment="#",
        header=None,
        names=["telescope", "backend", "band", "year", "residual_us", "error_us"],
    )
    raw = raw.replace([np.inf, -np.inf], np.nan).dropna(
        subset=["year", "residual_us", "error_us"]
    )
    raw = raw[raw["error_us"] > 0].copy()

    same_day = []
    for year, g in raw.groupby("year", sort=True):
        mean, error = weighted_mean(g["residual_us"].to_numpy(), g["error_us"].to_numpy())
        same_day.append((float(year), mean, error, int(len(g))))
    daily = pd.DataFrame(same_day, columns=["year", "residual_us", "error_us", "source_rows"])
    daily["bin"] = np.floor((daily["year"] - ORIGIN_YEAR) / BIN_YEARS).astype(int)

    binned = []
    for bin_id, g in daily.groupby("bin", sort=True):
        mean, error = weighted_mean(g["residual_us"].to_numpy(), g["error_us"].to_numpy())
        binned.append(
            (
                int(bin_id),
                float(ORIGIN_YEAR + (bin_id + 0.5) * BIN_YEARS),
                mean,
                error,
                int(g["source_rows"].sum()),
                int(len(g)),
            )
        )
    out = pd.DataFrame(
        binned,
        columns=["bin", "year", "residual_us", "error_us", "source_rows", "days"],
    )
    weights = 1.0 / np.square(out["error_us"].to_numpy())
    centre = float(np.sum(weights * out["residual_us"]) / np.sum(weights))
    scale = robust_scale(out["residual_us"].to_numpy() - centre)
    out["residual_z"] = (out["residual_us"] - centre) / scale
    out["residual_centre_us"] = centre
    out["residual_scale_us"] = scale
    return out


def read_position(path: Path) -> tuple[str, float, float]:
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] in {"PSR", "LAMBDA", "BETA"}:
            values[parts[0]] = parts[1]
    return values["PSR"], float(values["LAMBDA"]), float(values["BETA"])


def unit_vector(lon_deg: float, lat_deg: float) -> np.ndarray:
    lon, lat = np.radians([lon_deg, lat_deg])
    return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def hd_value(theta_rad: float) -> float:
    x = (1.0 - math.cos(theta_rad)) / 2.0
    if x <= 0:
        return 0.5
    return 0.5 + 1.5 * x * math.log(x) - 0.25 * x


def pair_corr(a: np.ndarray, b: np.ndarray, min_bins: int = MIN_PAIR_BINS):
    good = np.isfinite(a) & np.isfinite(b)
    n = int(good.sum())
    if n < min_bins:
        return float("nan"), float("nan"), n
    xa, xb = a[good], b[good]
    if np.std(xa) == 0 or np.std(xb) == 0:
        return float("nan"), float("nan"), n
    return float(pearsonr(xa, xb).statistic), float(spearmanr(xa, xb).statistic), n


def relation_stat(frame: pd.DataFrame) -> dict[str, float | int]:
    f = frame.dropna(subset=["hd", "pearson_r"])
    if len(f) < 3:
        return {"pairs": int(len(f)), "spearman_hd_vs_time": float("nan"), "pearson_hd_vs_time": float("nan")}
    return {
        "pairs": int(len(f)),
        "spearman_hd_vs_time": float(spearmanr(f["hd"], f["pearson_r"]).statistic),
        "pearson_hd_vs_time": float(pearsonr(f["hd"], f["pearson_r"]).statistic),
    }


def read_dmx(path: Path) -> pd.DataFrame:
    raw = pd.read_csv(
        path,
        sep=r"\s+",
        comment="#",
        header=None,
        names=["mjd", "dmx", "dmx_error", "mjd_start", "mjd_end", "f_low", "f_high", "id"],
    )
    if raw.empty:
        return raw
    raw["year"] = 2000.0 + (raw["mjd"] - 51544.5) / 365.25
    raw["bin"] = np.floor((raw["year"] - ORIGIN_YEAR) / BIN_YEARS).astype(int)
    rows = []
    for bin_id, g in raw.groupby("bin"):
        mean, error = weighted_mean(g["dmx"].to_numpy(), g["dmx_error"].to_numpy())
        rows.append((int(bin_id), mean, error))
    out = pd.DataFrame(rows, columns=["bin", "dmx", "dmx_error"])
    out["dmx_z"] = (out["dmx"] - np.median(out["dmx"])) / robust_scale(out["dmx"].to_numpy())
    return out


def main() -> None:
    residual_paths = sorted((RES_ROOT / "res_ave").glob("*.ares"))
    par_paths = sorted((TIMING_ROOT / "par").glob("*.gls.par"))
    par_by_name = {p.name.split("_NANOGrav")[0]: p for p in par_paths}

    histories: dict[str, pd.DataFrame] = {}
    positions = []
    profile_rows = []
    for path in residual_paths:
        name = path.stem
        history = read_residual(path)
        if len(history) < MIN_PULSAR_BINS or name not in par_by_name:
            continue
        histories[name] = history
        psr, lon, lat = read_position(par_by_name[name])
        vec = unit_vector(lon, lat)
        positions.append((psr, lon, lat, *vec))
        profile_rows.append(
            {
                "pulsar": name,
                "bins": int(len(history)),
                "source_rows": int(history["source_rows"].sum()),
                "year_min": float(history["year"].min()),
                "year_max": float(history["year"].max()),
                "residual_centre_us": float(history["residual_centre_us"].iloc[0]),
                "residual_scale_us": float(history["residual_scale_us"].iloc[0]),
            }
        )

    pos = pd.DataFrame(positions, columns=["pulsar", "lambda_deg", "beta_deg", "vx", "vy", "vz"]).set_index("pulsar")
    names = sorted(histories)
    all_bins = sorted(set().union(*(set(h["bin"]) for h in histories.values())))
    bin_to_col = {b: i for i, b in enumerate(all_bins)}
    matrix = np.full((len(names), len(all_bins)), np.nan)
    for i, name in enumerate(names):
        for row in histories[name].itertuples():
            matrix[i, bin_to_col[row.bin]] = row.residual_z
    years = np.array([ORIGIN_YEAR + (b + 0.5) * BIN_YEARS for b in all_bins])

    pairs = []
    pair_indices = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            dot = float(np.clip(np.dot(pos.loc[a, ["vx", "vy", "vz"]], pos.loc[b, ["vx", "vy", "vz"]]), -1, 1))
            theta = float(np.arccos(dot))
            pr, sr, n = pair_corr(matrix[i], matrix[j])
            pairs.append(
                {
                    "pulsar_a": a,
                    "pulsar_b": b,
                    "theta_deg": float(np.degrees(theta)),
                    "hd": hd_value(theta),
                    "pearson_r": pr,
                    "spearman_r": sr,
                    "shared_bins": n,
                    "connection_ara": float(2.0 * (1.0 - theta / np.pi)),
                    "timing_ara": float(pr + 1.0) if np.isfinite(pr) else float("nan"),
                }
            )
            pair_indices.append((i, j))
    pair_frame = pd.DataFrame(pairs)
    valid = pair_frame.dropna(subset=["pearson_r"]).copy()
    observed = relation_stat(valid)

    # Sky-label permutation: histories stay fixed, sky directions are reassigned.
    vectors = pos.loc[names, ["vx", "vy", "vz"]].to_numpy(float)
    time_values = valid["pearson_r"].to_numpy(float)
    valid_pair_rows = valid.index.to_numpy(int)
    valid_indices = [pair_indices[k] for k in valid_pair_rows]
    print(f"Loaded {len(names)} pulsars and {len(valid)} valid pairs", flush=True)
    sky_null = np.empty(N_SKY_PERMUTATIONS)
    for k in range(len(sky_null)):
        perm = RNG.permutation(len(names))
        hd_perm = []
        for i, j in valid_indices:
            theta = float(np.arccos(np.clip(np.dot(vectors[perm[i]], vectors[perm[j]]), -1, 1)))
            hd_perm.append(hd_value(theta))
        sky_null[k] = spearmanr(hd_perm, time_values).statistic

    # Circular-history control, preserving each pulsar's series and coverage.
    print(f"Completed {N_SKY_PERMUTATIONS} sky-label permutations", flush=True)
    time_null = np.empty(N_HISTORY_SHIFTS)
    for k in range(len(time_null)):
        shifted = np.empty_like(matrix)
        for i in range(len(names)):
            shift = int(RNG.integers(5, max(6, len(all_bins) - 5)))
            shifted[i] = np.roll(matrix[i], shift)
        shifted_r = []
        shifted_hd = []
        for row_idx, (i, j) in zip(valid_pair_rows, valid_indices):
            pr, _, n = pair_corr(shifted[i], shifted[j])
            if np.isfinite(pr) and n >= MIN_PAIR_BINS:
                shifted_r.append(pr)
                shifted_hd.append(pair_frame.loc[row_idx, "hd"])
        time_null[k] = spearmanr(shifted_hd, shifted_r).statistic if len(shifted_r) >= 3 else np.nan
    print(f"Completed {N_HISTORY_SHIFTS} circular-history controls", flush=True)

    # Chronological reversal of every second pulsar.
    reversed_matrix = matrix.copy()
    for i in range(1, len(names), 2):
        occupied = np.flatnonzero(np.isfinite(reversed_matrix[i]))
        reversed_matrix[i, occupied] = reversed_matrix[i, occupied][::-1]
    reversed_r, reversed_hd = [], []
    for row_idx, (i, j) in zip(valid_pair_rows, valid_indices):
        pr, _, n = pair_corr(reversed_matrix[i], reversed_matrix[j])
        if np.isfinite(pr) and n >= MIN_PAIR_BINS:
            reversed_r.append(pr)
            reversed_hd.append(pair_frame.loc[row_idx, "hd"])
    reversed_stat = float(spearmanr(reversed_hd, reversed_r).statistic)

    # Non-overlapping thirds and cumulative slices.
    temporal_rows = []
    edges = np.linspace(years.min(), years.max() + 1e-9, 4)
    for idx in range(3):
        mask = (years >= edges[idx]) & (years < edges[idx + 1])
        rows = []
        for base, (i, j) in zip(pairs, pair_indices):
            pr, _, n = pair_corr(matrix[i, mask], matrix[j, mask])
            if np.isfinite(pr):
                rows.append({"hd": base["hd"], "pearson_r": pr, "shared_bins": n})
        stat = relation_stat(pd.DataFrame(rows))
        temporal_rows.append(
            {"kind": "non_overlapping", "label": f"third {idx + 1}", "start_year": edges[idx], "end_year": edges[idx + 1], **stat}
        )
    for end_year in [2009.0, 2011.0, 2013.0, 2015.0, years.max() + 1e-9]:
        mask = years <= end_year
        rows = []
        for base, (i, j) in zip(pairs, pair_indices):
            pr, _, n = pair_corr(matrix[i, mask], matrix[j, mask])
            if np.isfinite(pr):
                rows.append({"hd": base["hd"], "pearson_r": pr, "shared_bins": n})
        stat = relation_stat(pd.DataFrame(rows))
        temporal_rows.append(
            {"kind": "cumulative", "label": f"through {min(end_year, years.max()):.1f}", "start_year": years.min(), "end_year": min(end_year, years.max()), **stat}
        )
    temporal = pd.DataFrame(temporal_rows)

    # DMX contamination audit.
    dmx_rows = []
    for name in names:
        path = RES_ROOT / "dmx_vals" / f"{name}.dmx"
        if not path.exists():
            continue
        dmx = read_dmx(path)
        merged = histories[name][["bin", "residual_z"]].merge(dmx[["bin", "dmx_z"]], on="bin")
        if len(merged) >= MIN_PAIR_BINS:
            dmx_rows.append(
                {
                    "pulsar": name,
                    "shared_bins": int(len(merged)),
                    "pearson_residual_dmx": float(pearsonr(merged["residual_z"], merged["dmx_z"]).statistic),
                    "spearman_residual_dmx": float(spearmanr(merged["residual_z"], merged["dmx_z"]).statistic),
                }
            )
    dmx_frame = pd.DataFrame(dmx_rows)

    sky_p = float((1 + np.sum(np.abs(sky_null) >= abs(observed["spearman_hd_vs_time"]))) / (1 + len(sky_null)))
    time_p = float((1 + np.sum(np.abs(time_null[np.isfinite(time_null)]) >= abs(observed["spearman_hd_vs_time"]))) / (1 + np.isfinite(time_null).sum()))
    summary = {
        "purpose": "geometry-first exploratory/crosswalk audit; no pass-fail gate",
        "source": "NANOGrav 11-year published daily-average residuals and timing models",
        "pulsars_available": len(residual_paths),
        "pulsars_retained": len(names),
        "pair_relations_total": len(pair_frame),
        "pair_relations_retained": int(len(valid)),
        "observation_year_min": float(years.min()),
        "observation_year_max": float(years.max()),
        "bin_width_days": BIN_DAYS,
        "observed": observed,
        "sky_permutation_two_sided_p": sky_p,
        "sky_permutation_median": float(np.nanmedian(sky_null)),
        "history_shift_two_sided_p": time_p,
        "history_shift_median": float(np.nanmedian(time_null)),
        "chronological_reversal_spearman_hd_vs_time": reversed_stat,
        "timing_correlation_median": float(valid["pearson_r"].median()),
        "timing_correlation_q05": float(valid["pearson_r"].quantile(0.05)),
        "timing_correlation_q95": float(valid["pearson_r"].quantile(0.95)),
        "shared_bins_median": float(valid["shared_bins"].median()),
        "dmx_audit_pulsars": int(len(dmx_frame)),
        "median_abs_residual_dmx_spearman": float(dmx_frame["spearman_residual_dmx"].abs().median()) if len(dmx_frame) else None,
        "source_hashes": {
            "residual_archive_sha256": sha256(SOURCE / "res_dmx_nanograv_11y.tgz"),
            "timing_archive_sha256": sha256(SOURCE / "NANOGrav_11y_20180226.tgz"),
        },
    }

    pd.DataFrame(profile_rows).to_csv(RESULTS / "T441_PULSAR_PROFILE.csv", index=False)
    pos.reset_index().to_csv(RESULTS / "T441_PULSAR_POSITIONS.csv", index=False)
    pair_frame.to_csv(RESULTS / "T441_PAIR_GEOMETRY.csv", index=False)
    temporal.to_csv(RESULTS / "T441_TEMPORAL_SLICES.csv", index=False)
    dmx_frame.to_csv(RESULTS / "T441_DMX_AUDIT.csv", index=False)
    pd.DataFrame({"sky_permutation": sky_null}).to_csv(RESULTS / "T441_SKY_NULL.csv", index=False)
    pd.DataFrame({"history_shift": time_null}).to_csv(RESULTS / "T441_TIME_NULL.csv", index=False)
    (RESULTS / "T441_SUMMARY.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    make_figure(names, positions, histories, pair_frame, valid, temporal, sky_null, time_null, summary)
    print(json.dumps(summary, indent=2))


def make_figure(names, positions, histories, pair_frame, valid, temporal, sky_null, time_null, summary):
    plt.style.use("dark_background")
    fig, axes = plt.subplots(3, 2, figsize=(18, 20), constrained_layout=True)
    fig.patch.set_facecolor("#08111f")
    for ax in axes.flat:
        ax.set_facecolor("#0c1626")
        ax.grid(alpha=0.16)

    # 1. Sky connection geometry.
    ax = axes[0, 0]
    p = pd.DataFrame(positions, columns=["pulsar", "lon", "lat", "vx", "vy", "vz"])
    lon = np.radians(((p["lon"].to_numpy() + 180) % 360) - 180)
    lat = np.radians(p["lat"].to_numpy())
    counts = pd.DataFrame([{"pulsar": n, "n": int(histories[n]["source_rows"].sum())} for n in names]).set_index("pulsar")
    sizes = 18 + 75 * np.sqrt(counts.loc[p["pulsar"], "n"].to_numpy() / counts["n"].max())
    sc = ax.scatter(-lon, lat, s=sizes, c=np.log10(counts.loc[p["pulsar"], "n"]), cmap="viridis", edgecolor="white", lw=0.4)
    ax.set_xticks(np.radians([-150, -120, -90, -60, -30, 0, 30, 60, 90, 120, 150]))
    ax.set_xticklabels(["150", "120", "90", "60", "30", "0", "330", "300", "270", "240", "210"])
    ax.set_yticks(np.radians([-60, -30, 0, 30, 60]))
    ax.set_yticklabels(["-60", "-30", "0", "30", "60"])
    ax.set(xlabel="Ecliptic longitude λ (degrees; sky displayed east-left)", ylabel="Ecliptic latitude β (degrees)")
    ax.set_title(f"Spatial endpoints: {len(names)} independently timed pulsars")
    fig.colorbar(sc, ax=ax, label="log10 published residual rows")

    # 2. Representative signed timing histories.
    ax = axes[0, 1]
    top = sorted(names, key=lambda n: histories[n]["source_rows"].sum(), reverse=True)[:6]
    offsets = np.arange(len(top))[::-1] * 6.0
    for off, name in zip(offsets, top):
        h = histories[name]
        ax.plot(h["year"], h["residual_z"] + off, lw=1.0, alpha=0.85)
    ax.axhline(0, color="white", ls=":", alpha=0.4)
    ax.set_yticks(offsets)
    ax.set_yticklabels(top, fontsize=8)
    ax.set(xlabel="Calendar year", ylabel="Pulsar (signed robust-z history; vertically offset)")
    ax.set_title("Representative Time-facing histories retain early/late sign")

    # 3. Native pair relationship.
    ax = axes[1, 0]
    s = ax.scatter(valid["theta_deg"], valid["pearson_r"], s=10 + valid["shared_bins"] * 0.28,
                   c=valid["shared_bins"], cmap="viridis", alpha=0.42, edgecolor="none")
    bins = np.linspace(0, 180, 13)
    valid = valid.copy()
    valid["angle_bin"] = pd.cut(valid["theta_deg"], bins, include_lowest=True)
    med = valid.groupby("angle_bin", observed=True).agg(theta=("theta_deg", "median"), r=("pearson_r", "median"), n=("pearson_r", "size")).reset_index()
    ax.plot(med["theta"], med["r"], color="#f59e0b", marker="o", lw=2.0, label="observed angular-bin median")
    theta = np.linspace(0.001, np.pi, 500)
    hd = np.array([hd_value(x) for x in theta])
    ax.plot(np.degrees(theta), hd, color="white", ls="--", lw=1.8, label="established Hellings–Downs reference")
    ax.axhline(0, color="white", ls=":", alpha=0.55)
    ax.set(xlim=(0, 180), ylim=(-1, 1), xlabel="Pulsar-pair angular separation (degrees)", ylabel="Empirical signed residual correlation")
    ax.set_title(f"Native Space/Time pair geometry; {len(valid)} adequately overlapping pairs")
    ax.legend(fontsize=8)
    fig.colorbar(s, ax=ax, label="shared 90-day bins")

    # 4. Control distributions.
    ax = axes[1, 1]
    all_null = np.concatenate([sky_null[np.isfinite(sky_null)], time_null[np.isfinite(time_null)]])
    bins_null = np.linspace(np.nanmin(all_null), np.nanmax(all_null), 45)
    ax.hist(sky_null, bins=bins_null, alpha=0.55, color="#60a5fa", label="sky-label permutation")
    ax.hist(time_null, bins=bins_null, alpha=0.50, color="#f59e0b", label="independent history shifts")
    ax.axvline(summary["observed"]["spearman_hd_vs_time"], color="#f472b6", lw=3,
               label=f"observed {summary['observed']['spearman_hd_vs_time']:.3f}")
    ax.axvline(0, color="white", ls=":", alpha=0.5)
    ax.set(xlabel="Spearman(HD spatial relation, empirical timing correlation)", ylabel="control count")
    ax.set_title("Does Time-facing organization depend on real sky and chronology?")
    ax.legend(fontsize=8)

    # 5. Time accumulation.
    ax = axes[2, 0]
    cumulative = temporal[temporal["kind"] == "cumulative"]
    thirds = temporal[temporal["kind"] == "non_overlapping"]
    ax.plot(cumulative["end_year"], cumulative["spearman_hd_vs_time"], marker="o", lw=2.3, color="#60a5fa", label="cumulative history")
    mid = (thirds["start_year"] + thirds["end_year"]) / 2
    ax.scatter(mid, thirds["spearman_hd_vs_time"], s=80, marker="s", color="#f59e0b", label="independent thirds")
    for x, y, n in zip(mid, thirds["spearman_hd_vs_time"], thirds["pairs"]):
        if np.isfinite(y):
            ax.annotate(f"n={int(n)}", (x, y), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8)
    ax.axhline(0, color="white", ls=":", alpha=0.55)
    ax.set(xlabel="End or midpoint of observation slice (year)", ylabel="Spatial/timing shape association (Spearman)")
    ax.set_title("Does the pair geometry accumulate, disappear or change sign with history?")
    ax.legend(fontsize=8)

    # 6. ARA display only after native units.
    ax = axes[2, 1]
    hb = ax.hexbin(pair_frame["connection_ara"], pair_frame["timing_ara"], gridsize=28,
                   extent=(0, 2, 0, 2), mincnt=1, bins="log", cmap="magma")
    ax.axhline(1, color="white", ls=":", alpha=0.65)
    ax.axvline(1, color="white", ls=":", alpha=0.65)
    ax.set(xlim=(0, 2), ylim=(0, 2), xlabel="Spatial closeness display: 0=opposite sky, 2=same direction",
           ylabel="Timing-relation display: 0=anticorrelated, 1=uncorrelated, 2=correlated")
    ax.set_title("Affine 0–2 display of the same pair observations (not an energy scale)")
    fig.colorbar(hb, ax=ax, label="log pair count")

    fig.suptitle("T441 geometry-first pulsar timing audit — Connection geometry versus signed clock relation",
                 fontsize=19, fontweight="bold")
    fig.savefig(RESULTS / "T441_GEOMETRY_FIRST.png", dpi=190, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    main()
