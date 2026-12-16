from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tifffile
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment, minimize_scalar


ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "source_raw"
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

FILES = {
    0: SOURCE_DIR / "qDII-CLV3-DR5-E27-LD-SAM7-No-organs.tif",
    5: SOURCE_DIR / "qDII-CLV3-DR5-E27-LD-SAM7-T5-No-organs.tif",
    10: SOURCE_DIR / "qDII-CLV3-DR5-E27-LD-SAM7-T10-No-organs.tif",
}
CHANNELS = ["DIIV", "DR5", "TagBFP", "CLV3"]
CHILD_COUNT = 9
RNG_SEED = 43120260825
RNG = np.random.default_rng(RNG_SEED)

PHI = (1 + math.sqrt(5)) / 2
CANDIDATE_DEGREES = {
    "exact_phi": 360 / PHI**2,
    "three_eighths": 135.0,
    "fibonacci_8_21": 360 * 8 / 21,
    "one_over_e": 360 / math.e,
    "sqrt2": 360 * (math.sqrt(2) - 1),
    "quarter": 90.0,
    "third": 120.0,
    "half": 180.0,
}


@dataclass
class Frame:
    hour: int
    channels: np.ndarray
    mask: np.ndarray
    center_yx: tuple[float, float]
    radius_px: float
    auxin: np.ndarray
    dr5: np.ndarray
    rotation_deg: float = 0.0


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def robust_channel(image: np.ndarray) -> np.ndarray:
    image = image.astype(np.float32, copy=False)
    positive = image[image > 0]
    if positive.size == 0:
        return np.zeros_like(image, dtype=np.float32)
    lo, hi = np.percentile(positive, [10, 90])
    return np.clip((image - lo) / max(hi - lo, 1e-9), 0, 3).astype(np.float32)


def otsu_threshold(values: np.ndarray, bins: int = 256) -> float:
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return 0.0
    hist, edges = np.histogram(finite, bins=bins)
    mids = (edges[:-1] + edges[1:]) / 2
    weight1 = np.cumsum(hist)
    weight2 = np.cumsum(hist[::-1])[::-1]
    mean1 = np.cumsum(hist * mids) / np.maximum(weight1, 1)
    mean2 = (
        np.cumsum((hist * mids)[::-1]) / np.maximum(weight2[::-1], 1)
    )[::-1]
    between = weight1[:-1] * weight2[1:] * (mean1[:-1] - mean2[1:]) ** 2
    return float(mids[int(np.argmax(between))])


def largest_component(mask: np.ndarray) -> np.ndarray:
    labels, count = ndi.label(mask)
    if count == 0:
        return mask.astype(bool)
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    result = labels == int(np.argmax(sizes))
    result = ndi.binary_fill_holes(result)
    result = ndi.binary_closing(result, iterations=4)
    return result


def parent_geometry(channels: np.ndarray) -> tuple[np.ndarray, tuple[float, float], float]:
    reference = channels[2]
    positive = reference[reference > 0]
    threshold = otsu_threshold(positive)
    mask = largest_component(reference > threshold)
    clv3 = channels[3]
    clv_values = clv3[mask]
    clv_threshold = np.percentile(clv_values, 90)
    weights = np.where(mask & (clv3 >= clv_threshold), clv3 - clv_threshold + 1e-6, 0)
    cy, cx = ndi.center_of_mass(weights)
    radius = math.sqrt(float(mask.sum()) / math.pi)
    return mask, (float(cy), float(cx)), float(radius)


def biological_fields(channels: np.ndarray, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    dii = channels[0]
    dr5 = channels[1]
    tag = channels[2]
    valid = mask & (tag > np.percentile(tag[mask], 10))
    qdii = np.full_like(dii, np.nan, dtype=np.float32)
    denominator_floor = 0.05 * float(np.percentile(tag[valid], 90))
    qdii[valid] = dii[valid] / np.maximum(tag[valid], denominator_floor)
    qlo, qhi = np.nanpercentile(qdii[valid], [5, 95])
    auxin = np.zeros_like(dii, dtype=np.float32)
    auxin[valid] = 1 - np.clip((qdii[valid] - qlo) / max(qhi - qlo, 1e-9), 0, 1)
    dlo, dhi = np.percentile(dr5[mask], [5, 95])
    dr5_field = np.zeros_like(dr5, dtype=np.float32)
    dr5_field[mask] = np.clip((dr5[mask] - dlo) / max(dhi - dlo, 1e-9), 0, 1)
    return auxin, dr5_field


def load_projection(path: Path) -> np.ndarray:
    with tifffile.TiffFile(path) as tf:
        volume = tf.series[0].asarray()
    if volume.shape[1] != 4:
        raise RuntimeError(f"Expected ZCYX with 4 channels, received {volume.shape}")
    projection = np.percentile(volume.astype(np.float32), 95, axis=0)
    return np.stack([robust_channel(image) for image in projection])


def shift_to_image_center(channels: np.ndarray, center_yx: tuple[float, float]) -> np.ndarray:
    target = np.array([(channels.shape[-2] - 1) / 2, (channels.shape[-1] - 1) / 2])
    shift = target - np.array(center_yx)
    return np.stack(
        [ndi.shift(channel, shift=shift, order=1, mode="constant") for channel in channels]
    )


def registration_angle(fixed: np.ndarray, moving: np.ndarray) -> float:
    # The same plant was returned to the microscope at fixed orientation. Search a
    # generous local range without allowing the phyllotactic recurrence to align it.
    fixed_small = fixed[::4, ::4]
    moving_small = moving[::4, ::4]
    yy, xx = np.indices(fixed_small.shape)
    cy, cx = (np.array(fixed_small.shape) - 1) / 2
    radial = np.hypot(yy - cy, xx - cx)
    crop = radial < 105
    fixed_hp = fixed_small - ndi.gaussian_filter(fixed_small, 5)
    best = (-np.inf, 0.0)
    for angle in np.linspace(-30, 30, 121):
        rotated = ndi.rotate(moving_small, angle, reshape=False, order=1, mode="constant")
        moving_hp = rotated - ndi.gaussian_filter(rotated, 5)
        a = fixed_hp[crop]
        b = moving_hp[crop]
        denom = np.std(a) * np.std(b)
        score = float(np.mean((a - np.mean(a)) * (b - np.mean(b))) / max(denom, 1e-9))
        if score > best[0]:
            best = (score, float(angle))
    return best[1]


def prepare_frames() -> dict[int, Frame]:
    original: dict[int, tuple[np.ndarray, np.ndarray, tuple[float, float], float]] = {}
    for hour, path in FILES.items():
        channels = load_projection(path)
        mask, center, radius = parent_geometry(channels)
        original[hour] = (channels, mask, center, radius)

    centered = {
        hour: shift_to_image_center(channels, center)
        for hour, (channels, _, center, _) in original.items()
    }
    fixed_reference = centered[0][2]
    rotations = {0: 0.0}
    for hour in (5, 10):
        rotations[hour] = registration_angle(fixed_reference, centered[hour][2])

    frames: dict[int, Frame] = {}
    for hour in (0, 5, 10):
        channels = centered[hour]
        if rotations[hour] != 0:
            channels = np.stack(
                [
                    ndi.rotate(channel, rotations[hour], reshape=False, order=1, mode="constant")
                    for channel in channels
                ]
            )
        mask, center, radius = parent_geometry(channels)
        auxin, dr5 = biological_fields(channels, mask)
        frames[hour] = Frame(hour, channels, mask, center, radius, auxin, dr5, rotations[hour])
    return frames


def detect_children(frame: Frame, count: int, field_name: str = "auxin") -> pd.DataFrame:
    field = frame.auxin if field_name == "auxin" else frame.dr5
    sigma = max(1.0, 0.025 * frame.radius_px)
    smooth = ndi.gaussian_filter(field, sigma=sigma)
    background = ndi.gaussian_filter(smooth, sigma=4 * sigma)
    prominence = smooth - background
    yy, xx = np.indices(field.shape)
    cy, cx = frame.center_yx
    radius_px = np.hypot(yy - cy, xx - cx)
    annulus = (
        frame.mask
        & (radius_px >= 0.18 * frame.radius_px)
        & (radius_px <= 0.92 * frame.radius_px)
    )
    separation = max(3, int(round(0.08 * frame.radius_px)))
    window = 2 * separation + 1
    maxima = (prominence == ndi.maximum_filter(prominence, size=window, mode="constant")) & annulus
    coords = np.argwhere(maxima)
    coords = sorted(coords, key=lambda yx: float(prominence[tuple(yx)]), reverse=True)

    selected: list[tuple[int, int]] = []
    for y, x in coords:
        if all(math.hypot(y - sy, x - sx) >= separation for sy, sx in selected):
            selected.append((int(y), int(x)))
        if len(selected) == count:
            break
    if len(selected) < count:
        flat_order = np.argsort(np.where(annulus, prominence, -np.inf).ravel())[::-1]
        for index in flat_order:
            y, x = np.unravel_index(index, prominence.shape)
            if all(math.hypot(y - sy, x - sx) >= separation for sy, sx in selected):
                selected.append((int(y), int(x)))
            if len(selected) == count:
                break
    if len(selected) != count:
        raise RuntimeError(f"Could detect only {len(selected)} of {count} children at {frame.hour} h")

    rows = []
    for y, x in selected:
        dx = (x - cx) / frame.radius_px
        dy = -(y - cy) / frame.radius_px
        rows.append(
            {
                "hour": frame.hour,
                "field": field_name,
                "x_px": x,
                "y_px": y,
                "x_norm": dx,
                "y_norm": dy,
                "radius_norm": math.hypot(dx, dy),
                "theta_rad": math.atan2(dy, dx) % (2 * math.pi),
                "prominence": float(prominence[y, x]),
                "signal": float(smooth[y, x]),
                "parent_radius_px": frame.radius_px,
                "rotation_deg": frame.rotation_deg,
            }
        )
    result = pd.DataFrame(rows).sort_values("radius_norm").reset_index(drop=True)
    result["radial_rank"] = np.arange(len(result))
    return result


def wrap(angle: np.ndarray | float) -> np.ndarray | float:
    return (np.asarray(angle) + math.pi) % (2 * math.pi) - math.pi


def phase_for(theta: np.ndarray, delta: float, handedness: int) -> tuple[float, float]:
    n = np.arange(len(theta))
    residual_base = theta - handedness * n * delta
    phase = float(np.angle(np.mean(np.exp(1j * residual_base)))) % (2 * math.pi)
    residual = wrap(theta - (phase + handedness * n * delta))
    return phase, float(np.mean(np.abs(residual)))


def fit_development(theta0: np.ndarray, theta5: np.ndarray, delta: float) -> dict:
    options = []
    for handedness in (-1, 1):
        phase0, error0 = phase_for(theta0, delta, handedness)
        phase5, error5 = phase_for(theta5, delta, handedness)
        options.append((error0 + error5, handedness, phase0, phase5, error0, error5))
    total, handedness, phase0, phase5, error0, error5 = min(options)
    phase_step = float(wrap(phase5 - phase0))
    return {
        "handedness": handedness,
        "phase0": phase0,
        "phase5": phase5,
        "phase10": (phase5 + phase_step) % (2 * math.pi),
        "development_angular_mae_rad": total / 2,
        "development_angular_mae_0_rad": error0,
        "development_angular_mae_5_rad": error5,
    }


def predict_fixed(
    points0: pd.DataFrame, points5: pd.DataFrame, delta: float
) -> tuple[np.ndarray, dict]:
    fit = fit_development(points0.theta_rad.to_numpy(), points5.theta_rad.to_numpy(), delta)
    radii = np.clip(
        2 * points5.radius_norm.to_numpy() - points0.radius_norm.to_numpy(), 0.18, 0.92
    )
    n = np.arange(len(radii))
    theta = (
        fit["phase10"] + fit["handedness"] * n * delta
    ) % (2 * math.pi)
    xy = np.column_stack([radii * np.cos(theta), radii * np.sin(theta)])
    fit["predicted_radii"] = radii.tolist()
    fit["predicted_theta"] = theta.tolist()
    return xy, fit


def fit_delta(points0: pd.DataFrame, points5: pd.DataFrame) -> float:
    theta0 = points0.theta_rad.to_numpy()
    theta5 = points5.theta_rad.to_numpy()

    def objective(delta: float) -> float:
        return fit_development(theta0, theta5, delta)["development_angular_mae_rad"]

    coarse = np.linspace(math.radians(60), math.radians(180), 2401)
    coarse_scores = np.array([objective(delta) for delta in coarse])
    center = coarse[int(np.argmin(coarse_scores))]
    step = coarse[1] - coarse[0]
    optimum = minimize_scalar(
        objective,
        bounds=(max(math.radians(45), center - 3 * step), min(math.pi, center + 3 * step)),
        method="bounded",
    )
    return float(optimum.x)


def predict_nearest_space(points0: pd.DataFrame, points5: pd.DataFrame) -> tuple[np.ndarray, dict]:
    radii = np.clip(
        2 * points5.radius_norm.to_numpy() - points0.radius_norm.to_numpy(), 0.18, 0.92
    )
    theta0 = points0.theta_rad.to_numpy()
    theta5 = points5.theta_rad.to_numpy()
    outer_phase = (theta5[-1] + float(wrap(theta5[-1] - theta0[-1]))) % (2 * math.pi)
    theta = np.full(len(radii), np.nan)
    theta[-1] = outer_phase
    placed = [len(radii) - 1]
    grid = np.linspace(0, 2 * math.pi, 1440, endpoint=False)
    for n in range(len(radii) - 2, -1, -1):
        candidates = np.column_stack([radii[n] * np.cos(grid), radii[n] * np.sin(grid)])
        existing = np.column_stack(
            [radii[placed] * np.cos(theta[placed]), radii[placed] * np.sin(theta[placed])]
        )
        distances = np.sqrt(((candidates[:, None, :] - existing[None, :, :]) ** 2).sum(axis=2))
        theta[n] = grid[int(np.argmax(distances.min(axis=1)))]
        placed.append(n)
    xy = np.column_stack([radii * np.cos(theta), radii * np.sin(theta)])
    return xy, {"predicted_radii": radii.tolist(), "predicted_theta": theta.tolist()}


def score_prediction(predicted: np.ndarray, observed: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    actual = observed[["x_norm", "y_norm"]].to_numpy()
    cost = np.sqrt(((predicted[:, None, :] - actual[None, :, :]) ** 2).sum(axis=2))
    pred_idx, obs_idx = linear_sum_assignment(cost)
    matched_error = cost[pred_idx, obs_idx]
    pred_r = np.linalg.norm(predicted[pred_idx], axis=1)
    obs_r = np.linalg.norm(actual[obs_idx], axis=1)
    pred_theta = np.arctan2(predicted[pred_idx, 1], predicted[pred_idx, 0])
    obs_theta = np.arctan2(actual[obs_idx, 1], actual[obs_idx, 0])
    angular_error = np.abs(wrap(pred_theta - obs_theta))
    pairwise = np.sqrt(((predicted[:, None, :] - predicted[None, :, :]) ** 2).sum(axis=2))
    pairwise[pairwise == 0] = np.inf
    theta_sorted = np.sort(np.arctan2(predicted[:, 1], predicted[:, 0]) % (2 * math.pi))
    gaps = np.diff(np.r_[theta_sorted, theta_sorted[0] + 2 * math.pi])
    metrics = {
        "mean_error": float(np.mean(matched_error)),
        "median_error": float(np.median(matched_error)),
        "p90_error": float(np.percentile(matched_error, 90)),
        "mean_angular_error_deg": float(np.degrees(np.mean(angular_error))),
        "mean_radial_error": float(np.mean(np.abs(pred_r - obs_r))),
        "minimum_clearance": float(np.min(pairwise)),
        "largest_angular_gap_deg": float(np.degrees(np.max(gaps))),
        "coverage_fraction": float(1 - np.max(gaps) / (2 * math.pi)),
        "collision_count": int(np.sum(pairwise[np.triu_indices(len(predicted), 1)] < 0.08)),
    }
    rows = []
    for pi, oi, err, aerr in zip(pred_idx, obs_idx, matched_error, angular_error):
        rows.append(
            {
                "predicted_index": int(pi),
                "observed_index": int(oi),
                "predicted_x": float(predicted[pi, 0]),
                "predicted_y": float(predicted[pi, 1]),
                "observed_x": float(actual[oi, 0]),
                "observed_y": float(actual[oi, 1]),
                "cartesian_error": float(err),
                "angular_error_deg": float(np.degrees(aerr)),
                "radial_error": float(abs(pred_r[list(pred_idx).index(pi)] - obs_r[list(pred_idx).index(pi)])),
            }
        )
    return metrics, pd.DataFrame(rows)


def run_candidate_family(
    points0: pd.DataFrame, points5: pd.DataFrame, points10: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, np.ndarray]]:
    fitted_delta = fit_delta(points0, points5)
    candidates = dict(CANDIDATE_DEGREES)
    candidates["development_fitted"] = math.degrees(fitted_delta)
    rows = []
    matches = []
    predictions: dict[str, np.ndarray] = {}
    for name, degrees in candidates.items():
        predicted, fit = predict_fixed(points0, points5, math.radians(degrees))
        metrics, matched = score_prediction(predicted, points10)
        rows.append(
            {
                "candidate": name,
                "angle_deg": degrees,
                "family": (
                    "irrational"
                    if name in {"exact_phi", "one_over_e", "sqrt2", "development_fitted"}
                    else "rational"
                ),
                **metrics,
                "handedness": fit["handedness"],
                "development_angular_mae_deg": math.degrees(
                    fit["development_angular_mae_rad"]
                ),
            }
        )
        matched.insert(0, "candidate", name)
        matches.append(matched)
        predictions[name] = predicted

    predicted, _ = predict_nearest_space(points0, points5)
    metrics, matched = score_prediction(predicted, points10)
    rows.append(
        {
            "candidate": "nearest_available_space",
            "angle_deg": np.nan,
            "family": "packing",
            **metrics,
            "handedness": np.nan,
            "development_angular_mae_deg": np.nan,
        }
    )
    matched.insert(0, "candidate", "nearest_available_space")
    matches.append(matched)
    predictions["nearest_available_space"] = predicted
    result = pd.DataFrame(rows).sort_values("mean_error").reset_index(drop=True)
    result["rank"] = np.arange(1, len(result) + 1)
    return result, pd.concat(matches, ignore_index=True), predictions


def run_nulls(
    points0: pd.DataFrame, points5: pd.DataFrame, points10: pd.DataFrame, draws: int = 2000
) -> pd.DataFrame:
    rows = []
    delta = math.radians(CANDIDATE_DEGREES["exact_phi"])
    radii = np.clip(
        2 * points5.radius_norm.to_numpy() - points0.radius_norm.to_numpy(), 0.18, 0.92
    )
    for draw in range(draws):
        random_theta = RNG.uniform(0, 2 * math.pi, len(radii))
        random_xy = np.column_stack([radii * np.cos(random_theta), radii * np.sin(random_theta)])
        metrics, _ = score_prediction(random_xy, points10)
        rows.append({"null": "random_angle", "draw": draw, "mean_error": metrics["mean_error"]})

        permutation = RNG.permutation(len(points0))
        shuffled0 = points0.iloc[permutation].reset_index(drop=True)
        predicted, _ = predict_fixed(shuffled0, points5, delta)
        metrics, _ = score_prediction(predicted, points10)
        rows.append({"null": "shuffled_lineage", "draw": draw, "mean_error": metrics["mean_error"]})

        broken0 = points0.copy()
        broken5 = points5.copy()
        broken0["theta_rad"] = RNG.permutation(broken0.theta_rad.to_numpy())
        broken5["theta_rad"] = RNG.permutation(broken5.theta_rad.to_numpy())
        predicted, _ = predict_fixed(broken0, broken5, delta)
        metrics, _ = score_prediction(predicted, points10)
        rows.append({"null": "broken_phase", "draw": draw, "mean_error": metrics["mean_error"]})
    return pd.DataFrame(rows)


def sensitivity(frames: dict[int, Frame]) -> pd.DataFrame:
    rows = []
    major = {
        "exact_phi": CANDIDATE_DEGREES["exact_phi"],
        "three_eighths": CANDIDATE_DEGREES["three_eighths"],
        "fibonacci_8_21": CANDIDATE_DEGREES["fibonacci_8_21"],
        "one_over_e": CANDIDATE_DEGREES["one_over_e"],
        "sqrt2": CANDIDATE_DEGREES["sqrt2"],
    }
    for count in (7, 8, 9, 10):
        points = {hour: detect_children(frame, count) for hour, frame in frames.items()}
        fitted = math.degrees(fit_delta(points[0], points[5]))
        current = dict(major)
        current["development_fitted"] = fitted
        for name, degrees in current.items():
            predicted, _ = predict_fixed(points[0], points[5], math.radians(degrees))
            metrics, _ = score_prediction(predicted, points[10])
            rows.append(
                {
                    "child_count": count,
                    "candidate": name,
                    "angle_deg": degrees,
                    "mean_error": metrics["mean_error"],
                }
            )
    result = pd.DataFrame(rows)
    result["rank_within_count"] = result.groupby("child_count")["mean_error"].rank(method="min")
    return result


def save_detector_figure(frames: dict[int, Frame], children: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(18, 6), constrained_layout=True)
    for axis, hour in zip(axes, (0, 5, 10)):
        frame = frames[hour]
        points = children[(children.hour == hour) & (children.field == "auxin")]
        axis.imshow(frame.auxin, cmap="viridis", origin="upper")
        axis.scatter(points.x_px, points.y_px, s=70, facecolors="none", edgecolors="#ffdd55", lw=2)
        for row in points.itertuples():
            axis.text(row.x_px + 8, row.y_px, str(row.radial_rank), color="white", fontsize=10)
        circle = plt.Circle(
            (frame.center_yx[1], frame.center_yx[0]), frame.radius_px, fill=False, color="white", lw=1.4
        )
        axis.add_patch(circle)
        axis.scatter([frame.center_yx[1]], [frame.center_yx[0]], marker="+", s=100, color="red")
        axis.set_title(f"{hour} h — Phi-blind children and parent")
        axis.set_xlabel("x pixel")
        axis.set_ylabel("y pixel")
        axis.set_xlim(80, 940)
        axis.set_ylim(900, 100)
    fig.suptitle("T431 raw reconstruction: the detector never receives a candidate angle", fontsize=16)
    fig.savefig(RESULTS_DIR / "T431_PHI_BLIND_DETECTOR.png", dpi=170)
    plt.close(fig)


def classify(scores: pd.DataFrame, nulls: pd.DataFrame, sensitivities: pd.DataFrame) -> tuple[str, dict]:
    exact = scores.set_index("candidate").loc["exact_phi"]
    null_quantiles = nulls.groupby("null").mean_error.quantile(0.05).to_dict()
    null_p = {
        name: float(np.mean(group.mean_error <= exact.mean_error))
        for name, group in nulls.groupby("null")
    }
    sensitivity_wins = int(
        (
            sensitivities[sensitivities.candidate == "exact_phi"].rank_within_count
            == 1
        ).sum()
    )
    named_required = {
        "three_eighths",
        "fibonacci_8_21",
        "development_fitted",
        "nearest_available_space",
    }
    beats_required = all(
        exact.mean_error < scores.set_index("candidate").loc[name].mean_error
        for name in named_required
    )
    phi_specific = (
        exact["rank"] == 1
        and beats_required
        and all(value < 0.05 for value in null_p.values())
        and sensitivity_wins >= 3
    )
    best = scores.iloc[0]
    if phi_specific:
        label = "PHI-SPECIFIC PRELIMINARY SUPPORT"
    elif best.candidate in {"nearest_available_space", "development_fitted"} or sensitivity_wins < 3:
        label = "PACKING / GENERAL RECURRENCE"
    elif best.family == "irrational" and all(value < 0.05 for value in null_p.values()):
        label = "STRUCTURED IRRATIONALITY, NOT PHI-SPECIFIC"
    else:
        label = "NO USABLE GENERATOR EVIDENCE"
    return label, {
        "exact_phi_null_p": null_p,
        "exact_phi_null_fifth_percentile": null_quantiles,
        "exact_phi_sensitivity_wins": sensitivity_wins,
        "exact_phi_beats_required_controls": beats_required,
    }


def main() -> None:
    for path in FILES.values():
        if not path.exists():
            raise FileNotFoundError(path)
    frames = prepare_frames()
    auxin_points = pd.concat(
        [detect_children(frame, CHILD_COUNT, "auxin") for frame in frames.values()],
        ignore_index=True,
    )
    dr5_points = pd.concat(
        [detect_children(frame, CHILD_COUNT, "dr5") for frame in frames.values()],
        ignore_index=True,
    )
    all_children = pd.concat([auxin_points, dr5_points], ignore_index=True)
    all_children.to_csv(RESULTS_DIR / "T431_DETECTED_CHILDREN.csv", index=False)
    save_detector_figure(frames, all_children)

    get = lambda data, hour: data[data.hour == hour].sort_values("radial_rank").reset_index(drop=True)
    scores, matches, predictions = run_candidate_family(
        get(auxin_points, 0), get(auxin_points, 5), get(auxin_points, 10)
    )
    scores.to_csv(RESULTS_DIR / "T431_CANDIDATE_SCORES.csv", index=False)
    matches.to_csv(RESULTS_DIR / "T431_MATCHED_POINTS.csv", index=False)
    nulls = run_nulls(get(auxin_points, 0), get(auxin_points, 5), get(auxin_points, 10))
    nulls.to_csv(RESULTS_DIR / "T431_NULL_DISTRIBUTIONS.csv.gz", index=False, compression="gzip")
    sensitivities = sensitivity(frames)
    sensitivities.to_csv(RESULTS_DIR / "T431_CHILD_COUNT_SENSITIVITY.csv", index=False)

    dr5_scores, _, _ = run_candidate_family(
        get(dr5_points, 0), get(dr5_points, 5), get(dr5_points, 10)
    )
    dr5_scores.to_csv(RESULTS_DIR / "T431_DR5_POST_RESULT_SCORES.csv", index=False)

    label, diagnostics = classify(scores, nulls, sensitivities)
    summary = {
        "test": "T431 full-identity meristem generator",
        "classification": label,
        "primary_source": "raw qDII-CLV3-DR5 SAM7 0/5/10 h images",
        "development_frames_hours": [0, 5],
        "holdout_frame_hours": [10],
        "child_count_primary": CHILD_COUNT,
        "rng_seed": RNG_SEED,
        "registration_rotations_deg": {str(hour): frame.rotation_deg for hour, frame in frames.items()},
        "parent_radius_px": {str(hour): frame.radius_px for hour, frame in frames.items()},
        "candidate_ranking": scores.to_dict(orient="records"),
        "dr5_post_result_ranking": dr5_scores.to_dict(orient="records"),
        "diagnostics": diagnostics,
        "source_sha256": {path.name: sha256(path) for path in FILES.values()},
        "protocol_sha256": sha256(ROOT / "T431_FULL_IDENTITY_MERISTEM_PROTOCOL_FROZEN.md"),
        "amendment_sha256": sha256(ROOT / "T431_PROTOCOL_AMENDMENT_A_FROZEN.md"),
        "evidence_limit": "one meristem sequence; preliminary within-source result only",
    }
    (RESULTS_DIR / "T431_RESULTS.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    np.savez_compressed(
        RESULTS_DIR / "T431_PREDICTIONS.npz",
        **{name: value for name, value in predictions.items()},
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
