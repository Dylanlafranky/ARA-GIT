"""Render independent static QA sheets for the T458 portable report."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "t458_matplotlib_cache"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


RESULTS = ROOT / "results"
COLORS = {"A": "#ef4444", "B": "#3b82f6", "C": "#22c55e", "D": "#a855f7"}


def style(fig: plt.Figure) -> None:
    fig.patch.set_facecolor("#0b1220")
    for axis in fig.axes:
        axis.set_facecolor("#111827")
        axis.tick_params(colors="#d1d5db")
        axis.xaxis.label.set_color("#e5e7eb")
        axis.yaxis.label.set_color("#e5e7eb")
        axis.title.set_color("#f9fafb")
        axis.grid(color="#334155", alpha=0.35)
        for spine in axis.spines.values():
            spine.set_color("#64748b")


def main() -> None:
    raw = pd.read_csv(RESULTS / "T458_RAW_LIGHT_CURVES_LONG.csv")
    scans = pd.read_csv(RESULTS / "T458_LAG_SCANS.csv")
    delays = pd.read_csv(RESULTS / "T458_DELAY_SUMMARY.csv")
    controls = pd.read_csv(RESULTS / "T458_HOLDOUT_CONTROLS.csv")
    aligned = pd.read_csv(RESULTS / "T458_ALIGNED_LONG.csv")
    geometry = pd.read_csv(RESULTS / "T458_ROLLING_GEOMETRY.csv")

    fig, axes = plt.subplots(2, 2, figsize=(18, 11), constrained_layout=True)
    for image in ("A", "B", "C", "D"):
        part = raw[raw.image.eq(image)]
        axes[0, 0].plot(part.year_approx, part.magnitude, lw=0.8, alpha=0.8, color=COLORS[image], label=image)
    axes[0, 0].set(title="Real HE 0435−1223 light curves", xlabel="Approximate calendar year", ylabel="Relative R-band magnitude")
    axes[0, 0].invert_yaxis()
    axes[0, 0].legend(ncol=4)

    for image in ("A", "C", "D"):
        part = scans[scans.image.eq(image)]
        axes[0, 1].plot(part.delay_days, part.dispersion_mag, color=COLORS[image], label=image)
        best = delays.loc[delays.image.eq(image), "learned_delay_days"].iloc[0]
        axes[0, 1].axvline(best, color=COLORS[image], ls="--", alpha=0.7)
    axes[0, 1].set(title="Frozen development lag valleys", xlabel="Delay relative to B (days)", ylabel="Weighted dispersion (magnitude)")
    axes[0, 1].legend()

    x = np.arange(len(delays))
    axes[1, 0].bar(x - 0.18, delays.learned_delay_days, 0.36, color="#38bdf8", label="T458 blind fit")
    axes[1, 0].bar(x + 0.18, delays.published_delay_days, 0.36, color="#f59e0b", label="Published B-relative")
    axes[1, 0].set_xticks(x, delays.image)
    axes[1, 0].axhline(0, color="#94a3b8", lw=1)
    axes[1, 0].set(title="Coordinate-aligned timing comparison", xlabel="Image relative to B", ylabel="Delay (days)")
    axes[1, 0].legend()

    live = controls[controls.control.eq("Learned live delay")].set_index("image")
    zero = controls[controls.control.eq("Zero delay")].set_index("image")
    improvement = 100 * (zero.dispersion_mag - live.dispersion_mag) / zero.dispersion_mag
    axes[1, 1].bar(improvement.index, improvement.values, color=[COLORS[i] for i in improvement.index])
    for idx, value in enumerate(improvement.values):
        axes[1, 1].text(idx, value + 0.8, f"{value:.1f}%", ha="center", color="#f9fafb")
    axes[1, 1].set(title="Untouched holdout improvement", xlabel="Image relative to B", ylabel="Dispersion reduction vs zero lag (%)")
    style(fig)
    fig.suptitle("T458 QA sheet 1 — observations and timing", color="#f9fafb", fontsize=18)
    fig.savefig(RESULTS / "T458_QA_TIMING.png", dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(18, 11), constrained_layout=True)
    holdout = aligned[aligned.split.eq("holdout")].dropna(subset=["centred_brightness_mag"])
    for image in ("A", "B", "C", "D"):
        part = holdout[holdout.image.eq(image)]
        axes[0, 0].plot(part.source_mhjd, part.centred_brightness_mag, lw=0.9, alpha=0.8, color=COLORS[image], label=image)
    axes[0, 0].set(title="Holdout after frozen timing alignment", xlabel="Shared-source MHJD (days)", ylabel="Centred brightness departure (mag)")
    axes[0, 0].legend(ncol=4)

    control_order = ["Learned live delay", "Zero delay", "Wrong sign", "Chronology shuffled", "Published landmark"]
    width = 0.24
    xpos = np.arange(len(control_order))
    for offset, image in zip((-width, 0, width), ("A", "C", "D")):
        part = controls[controls.image.eq(image)].set_index("control").loc[control_order]
        axes[0, 1].bar(xpos + offset, part.dispersion_mag, width, label=image, color=COLORS[image])
    axes[0, 1].set_xticks(xpos, ["learned", "zero", "wrong sign", "shuffled", "published"], rotation=15)
    axes[0, 1].set(title="Frozen holdout controls", xlabel="Control", ylabel="Weighted dispersion (magnitude)")
    axes[0, 1].legend()

    for split, marker, alpha in (("development", ".", 0.35), ("holdout", "o", 0.65)):
        part = geometry[geometry.split.eq(split)]
        axes[1, 0].scatter(part.light_coherence_ara, part.connection_residual_ara, s=18, alpha=alpha, label=split, marker=marker)
    axes[1, 0].axvline(1, color="#94a3b8", ls=":")
    axes[1, 0].axhline(1, color="#94a3b8", ls=":")
    axes[1, 0].set(xlim=(0, 2), ylim=(0, 2), title="Candidate lower Light–Connection Di-ARA", xlabel="L_aB shared Light coherence (0–2)", ylabel="Γ_bA residual connection activity (0–2)")
    axes[1, 0].legend()

    for field, label, color in (
        ("light_coherence_ara", "L_aB shared Light", "#38bdf8"),
        ("connection_residual_ara", "Γ_bA residual connection", "#f59e0b"),
    ):
        axes[1, 1].plot(geometry.source_mhjd, geometry[field], lw=0.9, alpha=0.85, label=label, color=color)
    axes[1, 1].axhline(1, color="#94a3b8", ls=":")
    axes[1, 1].set(ylim=(0, 2), title="Independent lower coordinates through time", xlabel="Shared-source MHJD (days)", ylabel="ARA display coordinate (0–2)")
    axes[1, 1].legend()
    style(fig)
    fig.suptitle("T458 QA sheet 2 — holdout and relational geometry", color="#f9fafb", fontsize=18)
    fig.savefig(RESULTS / "T458_QA_GEOMETRY.png", dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)

    print(RESULTS / "T458_QA_TIMING.png")
    print(RESULTS / "T458_QA_GEOMETRY.png")


if __name__ == "__main__":
    main()
