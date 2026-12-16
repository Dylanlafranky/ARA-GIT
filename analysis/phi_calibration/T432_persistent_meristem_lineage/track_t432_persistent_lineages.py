from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment
from scipy.signal import find_peaks

from develop_t432_lineage_detector import (
    ROOT,
    SOURCE,
    circular_smooth,
    clv3_center,
    load_frame,
    polar_sample,
    robust_normalize,
)


N_CHILDREN = 7
MIN_TROUGH_DISTANCE_BINS = 40  # 20 degrees at 720 angular samples
TROUGH_PROMINENCE_FLOOR = 0.005


def circular_delta_deg(a: np.ndarray | float, b: np.ndarray | float) -> np.ndarray:
    return (np.asarray(a) - np.asarray(b) + 180.0) % 360.0 - 180.0


def pi_polar_signature(frame: dict, diagnostics: dict, angle_count: int = 720) -> np.ndarray:
    cy, cx = diagnostics["centre_y"], diagnostics["centre_x"]
    core_radius = diagnostics["core_radius_px"]
    angles = np.linspace(0, 2 * math.pi, angle_count, endpoint=False)
    radii = np.linspace(0.20 * core_radius, 1.05 * core_radius, 120)
    yy = cy - np.sin(angles)[:, None] * radii[None, :]
    xx = cx + np.cos(angles)[:, None] * radii[None, :]
    image = ndi.gaussian_filter(frame["pi"], 1.5)
    sampled = ndi.map_coordinates(image, [yy, xx], order=1, mode="constant", cval=0)
    sampled -= sampled.mean(axis=0, keepdims=True)
    sampled /= np.maximum(sampled.std(axis=0, keepdims=True), 1e-6)
    return sampled


def pi_rotation_to_reference(reference_signature: np.ndarray, current_signature: np.ndarray) -> tuple[float, float]:
    # Search only the acquisition-scale rotation.  The 40-degree range is
    # deliberately much smaller than any named generator increment.
    shifts = np.arange(-80, 81, dtype=int)  # 0.5 degree bins
    correlations = np.array([
        np.mean(reference_signature * np.roll(current_signature, shift, axis=0))
        for shift in shifts
    ])
    best = int(np.argmax(correlations))
    return float(shifts[best] * 0.5), float(correlations[best])


def frame_geometry(frame: dict) -> tuple[pd.DataFrame, dict]:
    centre = clv3_center(frame["clv3"])
    tissue = ndi.gaussian_filter(0.65 * frame["pi"] + 0.35 * frame["pin1"], 7)
    tissue = robust_normalize(tissue, 2, 99.5)
    angles, radii, sampled = polar_sample(tissue, centre)
    radial_mean = ndi.gaussian_filter1d(sampled.mean(axis=0), sigma=8)
    search_lo = min(180, len(radii) - 1)
    search_hi = min(360, len(radii))
    core_radius = float(search_lo + np.argmin(radial_mean[search_lo:search_hi]))

    annulus_lo = min(int(core_radius + 10), len(radii) - 1)
    annulus_hi = min(int(core_radius + 175), len(radii))
    raw_profile = sampled[:, annulus_lo:annulus_hi].mean(axis=1)
    profile = circular_smooth(raw_profile, 8)

    used_distance = MIN_TROUGH_DISTANCE_BINS
    used_prominence = TROUGH_PROMINENCE_FLOOR
    used_sigma = 8
    troughs = np.array([], dtype=int)
    prominences = np.array([], dtype=float)
    # Broad neighbouring organs can merge in the annulus at later times.  The
    # fallback relaxes angular separation only, in a deterministic E35-frozen
    # order; it never consults a generator angle or a target score.
    for used_sigma in (8, 6, 4, 2):
        profile = circular_smooth(raw_profile, used_sigma)
        tiled = np.r_[-profile, -profile, -profile]
        for used_prominence in (TROUGH_PROMINENCE_FLOOR, 0.002, 0.0005):
            for used_distance in (MIN_TROUGH_DISTANCE_BINS, 32, 24, 16):
                candidate_troughs, props = find_peaks(
                    tiled,
                    distance=used_distance,
                    prominence=used_prominence,
                )
                central = (candidate_troughs >= len(profile)) & (candidate_troughs < 2 * len(profile))
                troughs = candidate_troughs[central] - len(profile)
                prominences = props["prominences"][central]
                if len(troughs) >= N_CHILDREN:
                    break
            if len(troughs) >= N_CHILDREN:
                break
        if len(troughs) >= N_CHILDREN:
            break
    if len(troughs) < N_CHILDREN:
        raise RuntimeError(f"only {len(troughs)} angular troughs found after deterministic fallback")
    keep = np.argsort(prominences)[-N_CHILDREN:]
    troughs = np.sort(troughs[keep])

    cy, cx = centre
    rows: list[dict] = []
    n = len(profile)
    for sector_index, start in enumerate(troughs):
        stop = int(troughs[(sector_index + 1) % len(troughs)])
        indices = np.arange(start, stop + (n if stop <= start else 0) + 1) % n
        peak_index = int(indices[np.argmax(profile[indices])])
        theta = float(angles[peak_index])
        boundary_level = 0.5 * (float(profile[start]) + float(profile[stop]))
        support = float(profile[peak_index] - boundary_level)

        angular_distance = np.abs(np.angle(np.exp(1j * (angles - theta))))
        half_width = min(18.0, max(8.0, len(indices) * 0.25))
        wedge = angular_distance <= math.radians(half_width)
        local = sampled[wedge, annulus_lo:annulus_hi]
        local_radii = radii[annulus_lo:annulus_hi]
        radial_weights = np.maximum(local - 0.085, 0).sum(axis=0)
        radius = (
            float(np.average(local_radii, weights=radial_weights))
            if radial_weights.sum()
            else float(core_radius + 80)
        )
        x = cx + radius * math.cos(theta)
        y = cy - radius * math.sin(theta)

        yy0, yy1 = max(0, int(y - 24)), min(tissue.shape[0], int(y + 25))
        xx0, xx1 = max(0, int(x - 24)), min(tissue.shape[1], int(x + 25))
        pi_patch = frame["pi"][yy0:yy1, xx0:xx1]
        pin_patch = frame["pin1"][yy0:yy1, xx0:xx1]
        rows.append(
            {
                "sector_index": sector_index,
                "theta_deg": math.degrees(theta),
                "radius_px": radius,
                "radius_parent": radius / core_radius,
                "x_px": x,
                "y_px": y,
                "annulus_signal": float(profile[peak_index]),
                "sector_support": support,
                "pi_mean": float(np.mean(pi_patch)) if pi_patch.size else 0.0,
                "pi_std": float(np.std(pi_patch)) if pi_patch.size else 0.0,
                "pin1_mean": float(np.mean(pin_patch)) if pin_patch.size else 0.0,
                "pin1_std": float(np.std(pin_patch)) if pin_patch.size else 0.0,
            }
        )

    diagnostics = {
        "centre_y": centre[0],
        "centre_x": centre[1],
        "core_radius_px": core_radius,
        "angles": angles,
        "profile": profile,
        "troughs": troughs,
        "trough_distance_bins": used_distance,
        "trough_prominence": used_prominence,
        "profile_smoothing_sigma": used_sigma,
        "tissue": tissue,
    }
    return pd.DataFrame(rows), diagnostics


def link_cost(previous: pd.DataFrame, current: pd.DataFrame) -> np.ndarray:
    angular = np.abs(circular_delta_deg(previous.theta_registered_deg.values[:, None], current.theta_registered_deg.values[None, :])) / 25.0
    radial = np.abs(previous.radius_parent.values[:, None] - current.radius_parent.values[None, :]) / 0.25
    features = ["pi_mean", "pi_std", "pin1_mean", "pin1_std"]
    p = previous[features].to_numpy(float)
    c = current[features].to_numpy(float)
    scale = np.maximum(np.nanstd(np.vstack([p, c]), axis=0), 0.05)
    feature = np.sqrt(np.sum(((p[:, None, :] - c[None, :, :]) / scale) ** 2, axis=2))
    return angular + 0.35 * radial + 0.15 * feature


def track_identity(identity: str, frames: list[tuple[int, dict]]) -> tuple[pd.DataFrame, list[dict], dict]:
    detections: list[tuple[int, dict, pd.DataFrame, dict]] = []
    for hour, frame in frames:
        children, diagnostics = frame_geometry(frame)
        detections.append((hour, frame, children, diagnostics))

    reference_signature = pi_polar_signature(detections[0][1], detections[0][3])
    for index, (hour, frame, children, diagnostics) in enumerate(detections):
        if index == 0:
            rotation_to_reference, registration_correlation = 0.0, 1.0
        else:
            rotation_to_reference, registration_correlation = pi_rotation_to_reference(
                reference_signature, pi_polar_signature(frame, diagnostics)
            )
        children["pi_rotation_to_reference_deg"] = rotation_to_reference
        children["pi_registration_correlation"] = registration_correlation
        children["theta_registered_deg"] = (children.theta_deg + rotation_to_reference) % 360.0

    first_hour, _, first, first_diag = detections[0]
    # Same-time birth ties are resolved by radial order, as frozen.  Larger
    # parent-normalised radius is treated as older; handedness is not assumed.
    first = first.sort_values(["radius_parent", "theta_deg"], ascending=[False, True]).reset_index(drop=True)
    first["lineage_id"] = [f"C{i}" for i in range(len(first))]
    first["birth_rank"] = np.arange(len(first))
    first["hour"] = first_hour
    first["link_cost"] = 0.0
    first["link_angle_deg"] = 0.0
    first["link_ambiguous"] = False
    tracked = [first]
    registration = []
    previous = first.copy()
    previous_diag = first_diag

    for hour, _, current, diagnostics in detections[1:]:
        cost = link_cost(previous, current)
        # Primordia retain their circular order even while the whole identity
        # translates, scales and slowly rotates.  Test every cyclic shift of
        # the ordered detections and choose the minimum-cost, non-crossing
        # linkage.  This is a lineage constraint, not an angular generator.
        previous_order = np.argsort(previous.theta_registered_deg.values)
        current_order = np.argsort(current.theta_registered_deg.values)
        cyclic_options = []
        for shift in range(len(current_order)):
            cols_option = np.roll(current_order, -shift)
            option_cost = float(cost[previous_order, cols_option].sum())
            option_rotation = float(np.median(circular_delta_deg(
                current.theta_registered_deg.values[cols_option], previous.theta_registered_deg.values[previous_order]
            )))
            cyclic_options.append((option_cost, abs(option_rotation), shift, previous_order, cols_option))
        locally_registered = [item for item in cyclic_options if item[1] <= 20.0]
        if locally_registered:
            cyclic_options = locally_registered
        cyclic_options.sort(key=lambda item: item[0])
        _, _, selected_shift, rows, cols = cyclic_options[0]
        linked = current.iloc[cols].copy().reset_index(drop=True)
        source = previous.iloc[rows].reset_index(drop=True)
        linked["lineage_id"] = source.lineage_id.values
        linked["birth_rank"] = source.birth_rank.values
        linked["hour"] = hour
        linked["link_cost"] = cost[rows, cols]
        linked["link_angle_deg"] = np.abs(circular_delta_deg(source.theta_registered_deg.values, linked.theta_registered_deg.values))

        signed_delta = circular_delta_deg(linked.theta_registered_deg.values, source.theta_registered_deg.values)
        rotation = float(np.median(signed_delta))
        residual_angle = np.abs(circular_delta_deg(signed_delta, rotation))
        cyclic_margin = float(cyclic_options[1][0] - cyclic_options[0][0]) if len(cyclic_options) > 1 else math.inf
        linked["link_margin"] = cyclic_margin
        linked["link_residual_angle_deg"] = residual_angle
        linked["link_ambiguous"] = (residual_angle > 22.5) | (cyclic_margin < 0.75)
        registration.append(
            {
                "identity": identity,
                "from_hour": int(previous.hour.iloc[0]),
                "to_hour": hour,
                "translation_px": float(
                    math.hypot(
                        diagnostics["centre_x"] - previous_diag["centre_x"],
                        diagnostics["centre_y"] - previous_diag["centre_y"],
                    )
                ),
                "scale_ratio": float(diagnostics["core_radius_px"] / previous_diag["core_radius_px"]),
                "pi_rotation_to_t0_deg": float(linked.pi_rotation_to_reference_deg.iloc[0]),
                "residual_lineage_rotation_deg": rotation,
                "pi_registration_correlation": float(linked.pi_registration_correlation.iloc[0]),
                "median_residual_angle_deg": float(np.median(residual_angle)),
                "unambiguous_fraction": float(np.mean(~linked.link_ambiguous)),
            }
        )
        tracked.append(linked)
        previous = linked.copy()
        previous_diag = diagnostics

    table = pd.concat(tracked, ignore_index=True)
    qa = {
        "identity": identity,
        "lineage_count": int(table.lineage_id.nunique()),
        "observation_count": int(len(table)),
        "unambiguous_fraction_post_seed": float(np.mean(~table.loc[table.hour > first_hour, "link_ambiguous"])),
        "minimum_sector_support": float(table.sector_support.min()),
        "parent_radius_min_px": float(min(d[3]["core_radius_px"] for d in detections)),
        "parent_radius_max_px": float(max(d[3]["core_radius_px"] for d in detections)),
    }
    return table, registration, {"qa": qa, "detections": detections}


def main() -> None:
    paths = sorted(SOURCE.glob("*_projections.npz"))
    identities = sorted({p.stem.rsplit("_T", 1)[0] for p in paths})
    all_tracks = []
    all_registration = []
    identity_details = {}
    for identity in identities:
        identity_paths = sorted(SOURCE.glob(f"{identity}_T*_projections.npz"))
        frames = []
        for path in identity_paths:
            hour = int(path.stem.rsplit("_T", 1)[1].split("_", 1)[0])
            frames.append((hour, load_frame(path)))
        tracks, registration, details = track_identity(identity, sorted(frames))
        all_tracks.append(tracks.assign(identity=identity))
        all_registration.extend(registration)
        identity_details[identity] = details

    table = pd.concat(all_tracks, ignore_index=True)
    table.to_csv(ROOT / "T432_DEVELOPMENT_PERSISTENT_LINEAGES.csv", index=False)
    pd.DataFrame(all_registration).to_csv(ROOT / "T432_DEVELOPMENT_REGISTRATION.csv", index=False)

    fig = plt.figure(figsize=(16, 5.2 * len(identities)), constrained_layout=True)
    subfigs = fig.subfigures(len(identities), 1, squeeze=False).ravel()
    colours = plt.cm.tab10(np.linspace(0, 1, N_CHILDREN))
    for subfig, identity in zip(subfigs, identities):
        axes = subfig.subplots(1, 3)
        tracks = table[table.identity == identity]
        latest_hour = int(tracks.hour.max())
        latest_path = next(SOURCE.glob(f"{identity}_T{latest_hour:02d}_projections.npz"))
        latest_frame = load_frame(latest_path)
        latest_children, latest_diag = frame_geometry(latest_frame)
        overlay = axes[0]
        overlay.imshow(latest_diag["tissue"], cmap="magma", origin="upper")
        latest = tracks[tracks.hour == latest_hour]
        for row in latest.itertuples():
            idx = int(row.lineage_id[1:])
            overlay.scatter(row.x_px, row.y_px, s=90, facecolors="none", edgecolors=[colours[idx]], lw=2)
            overlay.text(row.x_px + 7, row.y_px, row.lineage_id, color="white", fontsize=10)
        overlay.add_patch(plt.Circle((latest_diag["centre_x"], latest_diag["centre_y"]), latest_diag["core_radius_px"], fill=False, color="#5ee6ff", lw=2))
        overlay.set_title(f"{identity}: persistent children at {latest_hour} h")
        overlay.set_xlabel("x pixel")
        overlay.set_ylabel("y pixel")

        angle_axis = axes[1]
        radial_axis = axes[2]
        for lineage_id, lineage in tracks.groupby("lineage_id"):
            idx = int(lineage_id[1:])
            lineage = lineage.sort_values("hour")
            unwrapped = np.degrees(np.unwrap(np.radians(lineage.theta_registered_deg.values)))
            angle_axis.plot(lineage.hour, unwrapped, "o-", color=colours[idx], label=lineage_id)
            radial_axis.plot(lineage.hour, lineage.radius_parent, "o-", color=colours[idx], label=lineage_id)
            ambiguous = lineage[lineage.link_ambiguous]
            if len(ambiguous):
                positions = [unwrapped[list(lineage.index).index(i)] for i in ambiguous.index]
                angle_axis.scatter(ambiguous.hour, positions, marker="x", s=80, color="red", zorder=4)
        angle_axis.set_title("Identity-preserving angular histories")
        angle_axis.set_xlabel("hours")
        angle_axis.set_ylabel("unwrapped angle around parent (degrees)")
        angle_axis.set_xticks(sorted(tracks.hour.unique()))
        angle_axis.legend(ncol=4, fontsize=8)
        radial_axis.axhline(1, ls="--", color="grey", lw=1, label="parent boundary")
        radial_axis.set_title("Same children in parent-radius units")
        radial_axis.set_xlabel("hours")
        radial_axis.set_ylabel("child radius / parent radius")
        radial_axis.set_xticks(sorted(tracks.hour.unique()))
        subfig.suptitle(identity_details[identity]["qa"], fontsize=10)

    figure_path = ROOT / "T432_DEVELOPMENT_PERSISTENT_LINEAGES.png"
    fig.suptitle("T432 development-only persistent-lineage QA — angular troughs define organs; no candidate angle used", fontsize=16)
    fig.savefig(figure_path, dpi=160)
    plt.close(fig)

    qa = {
        "constants": {
            "n_children": N_CHILDREN,
            "minimum_trough_distance_bins": MIN_TROUGH_DISTANCE_BINS,
            "trough_prominence_floor": TROUGH_PROMINENCE_FLOOR,
        },
        "identities": {key: value["qa"] for key, value in identity_details.items()},
        "registration": all_registration,
    }
    (ROOT / "T432_DEVELOPMENT_PERSISTENT_LINEAGE_QA.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(json.dumps(qa, indent=2))
    print(f"wrote {figure_path}")


if __name__ == "__main__":
    main()
