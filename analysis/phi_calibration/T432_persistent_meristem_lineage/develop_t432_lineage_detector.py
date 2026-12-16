from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy.signal import find_peaks


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "extracted_development"


def robust_normalize(image: np.ndarray, low: float = 1, high: float = 99.7) -> np.ndarray:
    lo, hi = np.percentile(image[np.isfinite(image)], [low, high])
    return np.clip((image.astype(np.float32) - lo) / max(hi - lo, 1e-9), 0, 1)


def circular_smooth(values: np.ndarray, sigma: float) -> np.ndarray:
    return ndi.gaussian_filter1d(values, sigma=sigma, mode="wrap")


def load_frame(path: Path) -> dict:
    data = np.load(path)
    maximum = data["maximum"].astype(np.float32)
    dii, pin1, pi, tagbfp, clv3 = maximum
    return {
        "path": path,
        "maximum": maximum,
        "pin1": robust_normalize(pin1),
        "pi": robust_normalize(pi),
        "clv3": robust_normalize(clv3),
        "auxin": robust_normalize(-np.log((ndi.gaussian_filter(dii, 1.5) + 1) / (ndi.gaussian_filter(tagbfp, 1.5) + 1))),
    }


def clv3_center(clv3: np.ndarray) -> tuple[float, float]:
    smooth = ndi.gaussian_filter(clv3, 8)
    # The SAM6 0 h acquisition contains a saturated CLV3-positive fragment at
    # the top image edge.  The meristem parent is the central identity, so the
    # centre crosscheck is deliberately restricted to the central 70% of the
    # field.  This rule is learned on E35 only and is independent of every
    # candidate generator angle.
    margin_y = int(round(0.15 * clv3.shape[0]))
    margin_x = int(round(0.15 * clv3.shape[1]))
    roi = np.zeros_like(smooth, dtype=bool)
    roi[margin_y:clv3.shape[0] - margin_y, margin_x:clv3.shape[1] - margin_x] = True
    threshold = np.percentile(smooth[roi], 99.0)
    weights = np.maximum(smooth - threshold, 0) * roi
    yy, xx = np.indices(clv3.shape)
    total = float(weights.sum())
    if total <= 0:
        return (clv3.shape[0] / 2, clv3.shape[1] / 2)
    return float((yy * weights).sum() / total), float((xx * weights).sum() / total)


def polar_sample(image: np.ndarray, center: tuple[float, float], angle_count: int = 720) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    cy, cx = center
    max_radius = int(min(cx, cy, image.shape[1] - 1 - cx, image.shape[0] - 1 - cy))
    radii = np.arange(max_radius + 1, dtype=float)
    angles = np.linspace(0, 2 * math.pi, angle_count, endpoint=False)
    yy = cy - np.sin(angles)[:, None] * radii[None, :]
    xx = cx + np.cos(angles)[:, None] * radii[None, :]
    sampled = ndi.map_coordinates(image, [yy, xx], order=1, mode="constant", cval=0)
    return angles, radii, sampled


def detect_children(frame: dict, tissue_threshold: float = 0.085) -> tuple[pd.DataFrame, dict]:
    center = clv3_center(frame["clv3"])
    tissue = ndi.gaussian_filter(0.65 * frame["pi"] + 0.35 * frame["pin1"], 7)
    tissue = robust_normalize(tissue, 2, 99.5)
    angles, radii, sampled = polar_sample(tissue, center)
    radial_mean = ndi.gaussian_filter1d(sampled.mean(axis=0), sigma=8)
    search_lo = min(180, len(radii) - 1)
    search_hi = min(360, len(radii))
    core_radius = float(search_lo + np.argmin(radial_mean[search_lo:search_hi]))

    annulus_lo = min(int(core_radius + 10), len(radii) - 1)
    annulus_hi = min(int(core_radius + 175), len(radii))
    angular_profile = circular_smooth(sampled[:, annulus_lo:annulus_hi].mean(axis=1), 8)
    prominence_floor = 0.012
    tiled = np.r_[angular_profile, angular_profile, angular_profile]
    peaks, properties = find_peaks(
        tiled,
        distance=50,
        prominence=prominence_floor,
    )
    central = (peaks >= len(angular_profile)) & (peaks < 2 * len(angular_profile))
    peaks = peaks[central] - len(angular_profile)
    prominences = properties["prominences"][central]
    # Seven surrounding organs are independently visible in both E35
    # development identities.  The count is learned only from E35 and is
    # frozen before E37; temporal identity is handled by the lineage tracker,
    # not by re-ranking these peaks at each time.
    strongest = np.argsort(prominences)[-7:]
    peaks = peaks[strongest]
    prominences = prominences[strongest]

    rows = []
    cy, cx = center
    for peak, prominence in sorted(zip(peaks, prominences), key=lambda pair: pair[0]):
        theta = float(angles[peak])
        angular_distance = np.abs(np.angle(np.exp(1j * (angles - theta))))
        wedge = angular_distance <= math.radians(16)
        local = sampled[wedge, annulus_lo:annulus_hi]
        local_radii = radii[annulus_lo:annulus_hi]
        radial_weights = np.maximum(local - tissue_threshold, 0).sum(axis=0)
        radius = float(np.average(local_radii, weights=radial_weights)) if radial_weights.sum() else float(core_radius + 80)
        x = cx + radius * math.cos(theta)
        y = cy - radius * math.sin(theta)
        rows.append(
            {
                "theta_rad": theta,
                "theta_deg": math.degrees(theta),
                "radius_px": radius,
                "annulus_signal": float(angular_profile[peak]),
                "prominence_px": float(prominence),
                "x_px": x,
                "y_px": y,
            }
        )
    children = pd.DataFrame(rows)
    if len(children):
        children = children.sort_values("radius_px", ascending=False).reset_index(drop=True)
        children["development_radial_rank"] = np.arange(len(children))
    diagnostics = {
        "center_y": center[0],
        "center_x": center[1],
        "core_radius_px": core_radius,
        "tissue_threshold": tissue_threshold,
        "prominence_floor_px": prominence_floor,
        "child_count": int(len(children)),
        "angles": angles,
        "angular_profile": angular_profile,
        "radial_mean": radial_mean,
        "tissue": tissue,
    }
    return children, diagnostics


def main() -> None:
    paths = sorted(SOURCE.glob("*_projections.npz"))
    if not paths:
        raise RuntimeError("no development projections")
    fig, axes = plt.subplots(len(paths), 2, figsize=(13, 5 * len(paths)), constrained_layout=True)
    axes = np.atleast_2d(axes)
    records = []
    all_children = []
    for row, path in enumerate(paths):
        frame = load_frame(path)
        children, diagnostic = detect_children(frame)
        label = path.stem.replace("_projections", "")
        identity, time_text = label.rsplit("_T", 1)
        hour = int(time_text)
        if len(children):
            children.insert(0, "hour", hour)
            children.insert(0, "identity", identity)
            all_children.append(children)
        records.append({
            "identity": identity,
            "hour": hour,
            "child_count": diagnostic["child_count"],
            "center_y": diagnostic["center_y"],
            "center_x": diagnostic["center_x"],
            "core_radius_px": diagnostic["core_radius_px"],
            "tissue_threshold": diagnostic["tissue_threshold"],
            "prominence_floor_px": diagnostic["prominence_floor_px"],
        })

        image_axis, profile_axis = axes[row]
        image_axis.imshow(diagnostic["tissue"], cmap="magma", origin="upper")
        circle = plt.Circle(
            (diagnostic["center_x"], diagnostic["center_y"]),
            diagnostic["core_radius_px"], fill=False, color="#5ee6ff", lw=2,
        )
        image_axis.add_patch(circle)
        if len(children):
            image_axis.scatter(children.x_px, children.y_px, s=90, facecolors="none", edgecolors="#ffe45e", lw=2)
            for child in children.itertuples():
                image_axis.text(child.x_px + 6, child.y_px, str(child.development_radial_rank), color="white", fontsize=10)
        image_axis.set_title(f"{identity} {hour} h: parent core and candidate persistent children")
        image_axis.set_xlabel("x pixel")
        image_axis.set_ylabel("y pixel")

        profile_axis.plot(np.degrees(diagnostic["angles"]), diagnostic["angular_profile"], color="#7cb7ff")
        if len(children):
            profile_axis.scatter(children.theta_deg, children.annulus_signal, color="#ffe45e", zorder=3, label="child lobe")
        profile_axis.set_xlim(0, 360)
        profile_axis.set_xlabel("angle around parent (degrees)")
        profile_axis.set_ylabel("outer-annulus tissue signal")
        profile_axis.set_title("Parent-to-child annulus; no generator angle used")
        profile_axis.legend()

    figure_path = ROOT / "T432_DEVELOPMENT_LINEAGE_DETECTOR.png"
    fig.suptitle("T432 development-only parent/child detector", fontsize=16)
    fig.savefig(figure_path, dpi=150)
    plt.close(fig)
    children_table = pd.concat(all_children, ignore_index=True) if all_children else pd.DataFrame()
    children_table.to_csv(ROOT / "T432_DEVELOPMENT_CHILD_CANDIDATES.csv", index=False)
    (ROOT / "T432_DEVELOPMENT_DETECTOR_QA.json").write_text(
        json.dumps(records, indent=2), encoding="utf-8"
    )
    print(json.dumps(records, indent=2))
    print(f"wrote {figure_path}")


if __name__ == "__main__":
    main()
