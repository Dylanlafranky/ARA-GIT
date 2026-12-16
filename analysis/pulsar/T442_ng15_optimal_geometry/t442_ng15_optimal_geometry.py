"""T442: geometry-first audit of the official NANOGrav 15-year
pair-correlation products used for the noise-marginalized optimal statistic.

The official arrays contain 20,000 posterior noise states for each of 2,211
pulsar pairs. Posterior rows are inference states, not chronological samples.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / ".pydeps"))
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr


SOURCE = ROOT / "source"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
T441_PAIRS = ROOT.parent / "T441_pulsar_spacetime_geometry" / "results" / "T441_PAIR_GEOMETRY.csv"

VARIANTS = {
    "fixed_gamma_13_over_3": "correlations_gamma4p33_nfreq14",
    "varied_gamma": "correlations_variedgamma_nfreq14",
}
SCALE = 1.0e30
N_BINS = 15
N_PERMUTATIONS = 2000
RNG = np.random.default_rng(442)

BLUE = "#377dcb"
GOLD = "#e4a52c"
PINK = "#d85b8c"
GREEN = "#3aa981"
INK = "#202734"
MUTED = "#748094"
LIGHT = "#d9dee7"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_variant(stem: str) -> dict[str, np.ndarray]:
    folder = SOURCE / stem
    return {
        name: np.load(folder / f"{name}.npy", mmap_mode="r")
        for name in ("xi", "rho", "sig", "hd", "monopole", "dipole")
    }


def column_quantiles(a: np.ndarray, scale: float = 1.0, block: int = 96) -> np.ndarray:
    """Return q05/q25/q50/q75/q95 without copying the complete 2-D array."""
    out = np.empty((5, a.shape[1]), dtype=float)
    qs = [0.05, 0.25, 0.50, 0.75, 0.95]
    for start in range(0, a.shape[1], block):
        stop = min(start + block, a.shape[1])
        out[:, start:stop] = np.quantile(np.asarray(a[:, start:stop]) * scale, qs, axis=0)
    return out


def posterior_template_statistics(
    rho: np.ndarray,
    sig: np.ndarray,
    templates: dict[str, np.ndarray],
    block: int = 256,
) -> pd.DataFrame:
    """Reproduce the single-template optimal statistic for every posterior row."""
    rows: dict[str, np.ndarray] = {"posterior_draw": np.arange(rho.shape[0])}
    for name in templates:
        rows[f"{name}_amplitude2_x1e30"] = np.empty(rho.shape[0])
        rows[f"{name}_sigma_x1e30"] = np.empty(rho.shape[0])
        rows[f"{name}_snr"] = np.empty(rho.shape[0])
        rows[f"{name}_chi2"] = np.empty(rho.shape[0])

    for start in range(0, rho.shape[0], block):
        stop = min(start + block, rho.shape[0])
        y = np.asarray(rho[start:stop]) * SCALE
        e = np.asarray(sig[start:stop]) * SCALE
        w = 1.0 / np.square(e)
        base = np.sum(np.square(y) * w, axis=1)
        for name, template in templates.items():
            numerator = np.sum(y * w * template[None, :], axis=1)
            denominator = np.sum(w * np.square(template)[None, :], axis=1)
            amplitude = numerator / denominator
            amplitude_sigma = 1.0 / np.sqrt(denominator)
            rows[f"{name}_amplitude2_x1e30"][start:stop] = amplitude
            rows[f"{name}_sigma_x1e30"][start:stop] = amplitude_sigma
            rows[f"{name}_snr"][start:stop] = amplitude / amplitude_sigma
            rows[f"{name}_chi2"][start:stop] = base - np.square(numerator) / denominator
    return pd.DataFrame(rows)


def weighted_single_fit(y: np.ndarray, e: np.ndarray, template: np.ndarray) -> dict[str, float]:
    w = 1.0 / np.square(e)
    numerator = float(np.sum(y * template * w))
    denominator = float(np.sum(np.square(template) * w))
    amplitude = numerator / denominator
    sigma = 1.0 / math.sqrt(denominator)
    residual = y - amplitude * template
    return {
        "amplitude2_x1e30": amplitude,
        "sigma_x1e30": sigma,
        "snr": amplitude / sigma,
        "chi2": float(np.sum(np.square(residual / e))),
    }


def weighted_multi_fit(y: np.ndarray, e: np.ndarray, templates: dict[str, np.ndarray]) -> dict:
    names = list(templates)
    x = np.column_stack([templates[name] for name in names])
    w = 1.0 / np.square(e)
    normal = x.T @ (w[:, None] * x)
    rhs = x.T @ (w * y)
    covariance = np.linalg.inv(normal)
    coefficient = covariance @ rhs
    residual = y - x @ coefficient
    return {
        "components": {
            name: {
                "amplitude2_x1e30": float(coefficient[i]),
                "sigma_x1e30": float(math.sqrt(covariance[i, i])),
                "snr": float(coefficient[i] / math.sqrt(covariance[i, i])),
            }
            for i, name in enumerate(names)
        },
        "chi2": float(np.sum(np.square(residual / e))),
    }


def weighted_corr(x: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
    w = w / np.sum(w)
    xm = np.sum(w * x)
    ym = np.sum(w * y)
    return float(np.sum(w * (x - xm) * (y - ym)) /
                 math.sqrt(np.sum(w * np.square(x - xm)) * np.sum(w * np.square(y - ym))))


def equal_count_bins(x: np.ndarray, y: np.ndarray, e: np.ndarray, n_bins: int = N_BINS) -> pd.DataFrame:
    order = np.argsort(x)
    records = []
    for number, idx in enumerate(np.array_split(order, n_bins), start=1):
        w = 1.0 / np.square(e[idx])
        records.append({
            "bin": number,
            "pairs": int(len(idx)),
            "theta_mean_deg": float(np.average(x[idx], weights=w)),
            "theta_min_deg": float(np.min(x[idx])),
            "theta_max_deg": float(np.max(x[idx])),
            "rho_weighted_mean_x1e30": float(np.average(y[idx], weights=w)),
            "rho_standard_error_x1e30": float(1.0 / math.sqrt(np.sum(w))),
            "rho_unweighted_median_x1e30": float(np.median(y[idx])),
        })
    return pd.DataFrame(records)


def hd_formula(xi: np.ndarray) -> np.ndarray:
    x = (1.0 - np.cos(xi)) / 2.0
    return 1.5 * x * np.log(x) - 0.25 * x + 0.5


def permutation_null(y: np.ndarray, e: np.ndarray, template: np.ndarray) -> np.ndarray:
    w = 1.0 / np.square(e)
    values = np.empty(N_PERMUTATIONS)
    for i in range(N_PERMUTATIONS):
        shuffled = template[RNG.permutation(template.size)]
        numerator = np.sum(y * shuffled * w)
        denominator = np.sum(np.square(shuffled) * w)
        values[i] = numerator / math.sqrt(denominator)
    return values


def profile_array(a: np.ndarray) -> dict:
    return {
        "shape": list(a.shape),
        "dtype": str(a.dtype),
        "finite": bool(np.isfinite(a).all()),
        "minimum": float(np.min(a)),
        "maximum": float(np.max(a)),
    }


def main() -> None:
    all_summary: dict = {
        "test": "T442",
        "frozen_before_data_open": True,
        "posterior_rows_are_chronology": False,
        "source_repository": "https://github.com/nanograv/15yr_stochastic_analysis",
        "official_archive_drive_id": "19I8qAnLCrCo7PBa5k5rXUG27U9S7LkWS",
        "archive_sha256": sha256(SOURCE / "correlations.tar.gz"),
        "variants": {},
    }
    variant_data: dict[str, dict] = {}

    for variant, stem in VARIANTS.items():
        arrays = load_variant(stem)
        xi = np.asarray(arrays["xi"])
        hd = np.asarray(arrays["hd"])
        monopole = np.asarray(arrays["monopole"])
        dipole = np.asarray(arrays["dipole"])
        templates = {"hd": hd, "monopole": monopole, "dipole": dipole}

        rho_q = column_quantiles(arrays["rho"], SCALE)
        sig_q = column_quantiles(arrays["sig"], SCALE)
        rho_median = rho_q[2]
        sig_median = sig_q[2]
        theta_deg = np.degrees(xi)

        posterior = posterior_template_statistics(arrays["rho"], arrays["sig"], templates)
        posterior.to_csv(RESULTS / f"T442_POSTERIOR_{variant.upper()}.csv", index=False)

        pairs = pd.DataFrame({
            "pair_index": np.arange(xi.size),
            "xi_rad": xi,
            "theta_deg": theta_deg,
            "hd": hd,
            "monopole": monopole,
            "dipole": dipole,
            "rho_q05_x1e30": rho_q[0],
            "rho_q25_x1e30": rho_q[1],
            "rho_median_x1e30": rho_median,
            "rho_q75_x1e30": rho_q[3],
            "rho_q95_x1e30": rho_q[4],
            "sig_q05_x1e30": sig_q[0],
            "sig_median_x1e30": sig_median,
            "sig_q95_x1e30": sig_q[4],
        })
        pairs.to_csv(RESULTS / f"T442_PAIRS_{variant.upper()}.csv", index=False)

        bins = equal_count_bins(theta_deg, rho_median, sig_median)
        bins.to_csv(RESULTS / f"T442_BINS_{variant.upper()}.csv", index=False)

        single = {
            name: weighted_single_fit(rho_median, sig_median, template)
            for name, template in templates.items()
        }
        multi = weighted_multi_fit(rho_median, sig_median, templates)
        null = permutation_null(rho_median, sig_median, hd)
        np.savetxt(RESULTS / f"T442_HD_PAIR_PERMUTATION_{variant.upper()}.csv", null,
                   delimiter=",", header="permuted_hd_snr", comments="")
        observed_snr = single["hd"]["snr"]

        variant_summary = {
            "source_stem": stem,
            "array_profiles": {name: profile_array(a) for name, a in arrays.items()},
            "pulsars_implied": int((1 + math.sqrt(1 + 8 * xi.size)) / 2),
            "pairs": int(xi.size),
            "posterior_draws": int(arrays["rho"].shape[0]),
            "theta_degrees": [float(theta_deg.min()), float(theta_deg.max())],
            "hd_formula_max_abs_error": float(np.max(np.abs(hd - hd_formula(xi)))),
            "dipole_cosine_max_abs_error": float(np.max(np.abs(dipole - np.cos(xi)))),
            "single_template_median_state": single,
            "three_component_median_state": multi,
            "pair_relation": {
                "pearson_rho_median_vs_hd": float(pearsonr(rho_median, hd).statistic),
                "spearman_rho_median_vs_hd": float(spearmanr(rho_median, hd).statistic),
                "inverse_variance_weighted_correlation": weighted_corr(
                    rho_median, hd, 1.0 / np.square(sig_median)
                ),
            },
            "posterior_hd_snr": {
                "mean": float(posterior["hd_snr"].mean()),
                "sd": float(posterior["hd_snr"].std(ddof=1)),
                "median": float(posterior["hd_snr"].median()),
                "q05": float(posterior["hd_snr"].quantile(0.05)),
                "q95": float(posterior["hd_snr"].quantile(0.95)),
            },
            "posterior_template_mean_snr": {
                name: float(posterior[f"{name}_snr"].mean()) for name in templates
            },
            "fixed_median_state_pair_label_permutation": {
                "permutations": N_PERMUTATIONS,
                "observed_hd_snr": observed_snr,
                "null_mean": float(null.mean()),
                "null_sd": float(null.std(ddof=1)),
                "one_sided_p_plus_one": float((1 + np.sum(null >= observed_snr)) / (N_PERMUTATIONS + 1)),
                "warning": "Pair-label permutation is a diagnostic, not the publication's physical sky scramble.",
            },
        }
        all_summary["variants"][variant] = variant_summary
        variant_data[variant] = {
            "pairs": pairs,
            "bins": bins,
            "posterior": posterior,
            "null": null,
            "summary": variant_summary,
        }

    fixed_pairs = variant_data["fixed_gamma_13_over_3"]["pairs"]
    varied_pairs = variant_data["varied_gamma"]["pairs"]
    all_summary["variant_pair_median_stability"] = {
        "pearson": float(pearsonr(
            fixed_pairs["rho_median_x1e30"], varied_pairs["rho_median_x1e30"]
        ).statistic),
        "spearman": float(spearmanr(
            fixed_pairs["rho_median_x1e30"], varied_pairs["rho_median_x1e30"]
        ).statistic),
    }

    t441 = pd.read_csv(T441_PAIRS)
    all_summary["t441_comparator"] = {
        "pairs": int(len(t441)),
        "pearson_hd_vs_zero_lag_timing": float(pearsonr(t441["hd"], t441["pearson_r"]).statistic),
        "spearman_hd_vs_zero_lag_timing": float(spearmanr(t441["hd"], t441["pearson_r"]).statistic),
        "meaning": "T441 zero-lag residual correlation; not the T442 optimal-statistic observable.",
    }

    with (RESULTS / "T442_SUMMARY.json").open("w", encoding="utf-8") as handle:
        json.dump(all_summary, handle, indent=2)

    make_figure(variant_data, t441, all_summary)


def make_figure(variant_data: dict, t441: pd.DataFrame, summary: dict) -> None:
    fixed = variant_data["fixed_gamma_13_over_3"]
    varied = variant_data["varied_gamma"]
    pairs = fixed["pairs"]
    bins = fixed["bins"]
    amp = fixed["summary"]["single_template_median_state"]["hd"]["amplitude2_x1e30"]

    plt.rcParams.update({
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.labelsize": 10,
        "figure.titlesize": 22,
        "figure.facecolor": "white",
        "axes.facecolor": "#f7f8fa",
        "axes.edgecolor": "#8b95a5",
        "grid.color": "#d7dce5",
        "grid.alpha": 0.7,
    })
    fig, axes = plt.subplots(3, 2, figsize=(16, 18), constrained_layout=False)
    fig.subplots_adjust(top=0.935, bottom=0.055, hspace=0.30, wspace=0.13)
    fig.suptitle("T442 — the published pulsar spacetime relation appears only in the correct pairwise cut",
                 x=0.5, y=0.982, fontweight="bold")
    fig.text(
        0.5, 0.958,
        "Official NANOGrav 15-year optimal-statistic products · 67 pulsars · 2,211 pairs · 20,000 posterior noise states",
        ha="center", color=MUTED, fontsize=11,
    )

    # A — every pair in native amplitude-squared units.
    ax = axes[0, 0]
    ax.scatter(pairs["theta_deg"], pairs["rho_median_x1e30"], s=10, alpha=0.30,
               color=BLUE, edgecolors="none", label="all 2,211 pair medians")
    theta = np.linspace(0.01, 179.99, 600)
    xi = np.radians(theta)
    ax.plot(theta, amp * hd_formula(xi), color=PINK, lw=2.5,
            label=f"best-fit $A^2\\Gamma(\\xi)$; $A^2$={amp:.2f}×10⁻³⁰")
    ax.axhline(0, color=INK, lw=1)
    ax.set_yscale("symlog", linthresh=5, linscale=1.0)
    ax.set_xlabel("pulsar-pair angular separation ξ (degrees)")
    ax.set_ylabel("median pair correlation ρab (×10⁻³⁰ amplitude² units)")
    ax.set_title("A. Native pair cloud — no binning hides the distribution", loc="left", fontweight="bold")
    ax.text(0.02, 0.03, "symmetric-log axis: linear within ±5; imprecise extreme pairs remain visible",
            transform=ax.transAxes, color=MUTED, fontsize=8)
    ax.grid(True)
    ax.legend(frameon=False, fontsize=9, loc="upper right")

    # B — weighted equal-count bins.
    ax = axes[0, 1]
    ax.errorbar(bins["theta_mean_deg"], bins["rho_weighted_mean_x1e30"],
                yerr=bins["rho_standard_error_x1e30"], fmt="o", ms=6,
                color=BLUE, ecolor=BLUE, capsize=3, label="15 equal-count bins")
    ax.plot(theta, amp * hd_formula(xi), color=PINK, lw=2.5, label="fitted Hellings–Downs relation")
    ax.axhline(0, color=INK, lw=1)
    ax.set_xlabel("pulsar-pair angular separation ξ (degrees)")
    ax.set_ylabel("inverse-variance weighted ρab (×10⁻³⁰)")
    ax.set_title("B. The known Space/Connection pattern recovered", loc="left", fontweight="bold")
    ax.grid(True)
    ax.legend(frameon=False, fontsize=9)

    # C — official posterior S/N distributions.
    ax = axes[1, 0]
    for data, color, label in [
        (varied["posterior"]["hd_snr"], BLUE, "varied spectral index"),
        (fixed["posterior"]["hd_snr"], GOLD, "fixed γ = 13/3"),
    ]:
        ax.hist(data, bins=55, density=True, histtype="step", lw=2.2, color=color, label=label)
        ax.axvline(data.mean(), color=color, lw=1.5, ls="--")
    ax.set_xlabel("Hellings–Downs optimal-statistic S/N")
    ax.set_ylabel("posterior density")
    ax.set_title("C. 20,000 inference states — not a time sequence", loc="left", fontweight="bold")
    ax.grid(True)
    ax.legend(frameon=False, fontsize=9)

    # D — simple permutation diagnostic.
    ax = axes[1, 1]
    ax.hist(fixed["null"], bins=45, density=True, color=LIGHT, edgecolor=MUTED,
            label="2,000 pair-label permutations")
    observed = fixed["summary"]["fixed_median_state_pair_label_permutation"]["observed_hd_snr"]
    p = fixed["summary"]["fixed_median_state_pair_label_permutation"]["one_sided_p_plus_one"]
    ax.axvline(observed, color=PINK, lw=3, label=f"correct pair ordering: S/N={observed:.2f}")
    ax.set_xlabel("matched S/N at the posterior-median state")
    ax.set_ylabel("density")
    ax.set_title("D. The angular ordering carries information", loc="left", fontweight="bold")
    ax.text(0.03, 0.95, f"diagnostic permutation p={p:.4g}\n(not the official sky-scramble p-value)",
            transform=ax.transAxes, va="top", color=INK)
    ax.grid(True)
    ax.legend(frameon=False, fontsize=9)

    # E — compare the instruments rather than treating T441 as erased.
    ax = axes[2, 0]
    ax.scatter(t441["hd"], t441["pearson_r"], s=10, alpha=0.20, color=MUTED,
               label="T441: raw zero-lag residual similarity")
    ax.errorbar(
        hd_formula(np.radians(bins["theta_mean_deg"].to_numpy())),
        bins["rho_weighted_mean_x1e30"] / amp,
        yerr=bins["rho_standard_error_x1e30"] / abs(amp),
        fmt="o", color=BLUE, capsize=3, label="T442: optimal-statistic pair relation",
    )
    line = np.linspace(-0.18, 0.52, 200)
    ax.plot(line, line, color=PINK, lw=2, label="expected relation after amplitude normalization")
    ax.axhline(0, color=INK, lw=0.8)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlabel("Hellings–Downs spatial response Γ(ξ)")
    ax.set_ylabel("measured signed relation (instrument-specific normalization)")
    ax.set_title("E. Same sky, different cut: T441 versus T442", loc="left", fontweight="bold")
    ax.grid(True)
    ax.legend(frameon=False, fontsize=8)

    # F — explicit secondary 0–2 map.
    ax = axes[2, 1]
    x_ara = 2.0 * np.radians(bins["theta_mean_deg"]) / np.pi
    y_ara = 1.0 + bins["rho_weighted_mean_x1e30"] / amp
    yerr_ara = bins["rho_standard_error_x1e30"] / abs(amp)
    dense_x = np.linspace(0.001, 1.999, 600)
    dense_hd = hd_formula(dense_x * np.pi / 2.0)
    ax.errorbar(x_ara, y_ara, yerr=yerr_ara, fmt="o", color=BLUE, capsize=3,
                label="measured equal-count bins")
    ax.plot(dense_x, 1.0 + dense_hd, color=PINK, lw=2.5,
            label="1 + Hellings–Downs response")
    ax.axhline(1, color=INK, ls=":", lw=1.2, label="affine zero-correlation line")
    ax.axvline(1, color=MUTED, ls="--", lw=1)
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_xlabel("angular Space/Connection coordinate: 2ξ/π (0–2)")
    ax.set_ylabel("time-facing pair relation: 1 + ρab/A² (0–2 display)")
    ax.set_title("F. Secondary ARA view — midpoint is not assumed TE-ARA closure", loc="left", fontweight="bold")
    ax.grid(True)
    ax.legend(frameon=False, fontsize=8)

    fixed_snr = fixed["summary"]["posterior_hd_snr"]
    varied_snr = varied["summary"]["posterior_hd_snr"]
    fig.text(
        0.01, 0.012,
        f"Result: fixed-γ HD S/N {fixed_snr['mean']:.2f}±{fixed_snr['sd']:.2f}; "
        f"varied-γ {varied_snr['mean']:.2f}±{varied_snr['sd']:.2f}. "
        "T441's raw timing cut remains near-null; T442 recovers the established spatial relation because it uses the correct noise-weighted pair observable.",
        ha="left", va="bottom", color=INK, fontsize=10,
    )
    fig.savefig(RESULTS / "T442_GEOMETRY_FIRST.png", dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
