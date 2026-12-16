from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
PHI = (1 + math.sqrt(5)) / 2


def circular_delta_deg(a: np.ndarray | float, b: np.ndarray | float) -> np.ndarray:
    return (np.asarray(a) - np.asarray(b) + 180.0) % 360.0 - 180.0


def circular_mean_deg(values: np.ndarray) -> float:
    radians = np.radians(values)
    return float(np.degrees(np.angle(np.mean(np.exp(1j * radians)))) % 360.0)


def lineage_summary(table: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (identity, lineage_id), lineage in table.groupby(["identity", "lineage_id"]):
        hours = sorted(lineage.hour.astype(int).tolist())
        allowed = {(0, 5), (5, 10), (10, 14)}
        best = run = 1
        for a, b in zip(hours, hours[1:]):
            if (a, b) in allowed:
                run += 1
                best = max(best, run)
            else:
                run = 1
        rows.append({
            "identity": identity,
            "lineage_id": lineage_id,
            "max_consecutive": best,
            "persistent": best >= 3,
            "first_hour": int(lineage.first_hour.min()),
            "birth_rank": int(lineage.birth_rank.min()),
            "lineage_unambiguous": not bool(lineage.link_ambiguous.astype(bool).any()),
        })
    return pd.DataFrame(rows)


def early_lineage_angles(table: pd.DataFrame, summary: pd.DataFrame, identity: str) -> pd.DataFrame:
    persistent = set(summary[
        (summary.identity == identity)
        & summary.persistent
        & summary.lineage_unambiguous
    ].lineage_id)
    early = table[(table.identity == identity) & (table.hour <= 5) & table.lineage_id.isin(persistent)].copy()
    rows = []
    for lineage_id, lineage in early.groupby("lineage_id"):
        rows.append({
            "lineage_id": lineage_id,
            "birth_rank": int(lineage.birth_rank.iloc[0]),
            "theta_deg": circular_mean_deg(lineage.theta_registered_deg.to_numpy(float)),
        })
    return pd.DataFrame(rows)


def fixed_layout(rank: np.ndarray, delta: float, phase: float, handedness: int) -> np.ndarray:
    return (phase + handedness * rank * delta) % 360.0


def nearest_space_offsets(max_rank: int, handedness: int) -> np.ndarray:
    offsets = [0.0]
    grid = np.linspace(0, 360, 720, endpoint=False)
    while len(offsets) <= max_rank:
        distances = np.min(np.abs(circular_delta_deg(grid[:, None], np.asarray(offsets)[None, :])), axis=1)
        best_distance = np.max(distances)
        candidates = grid[np.isclose(distances, best_distance)]
        selected = float(np.min(candidates) if handedness > 0 else np.max(candidates))
        offsets.append(selected)
    return np.asarray(offsets)


def fit_identity_model(early: pd.DataFrame, delta: float | None, nearest_space: bool = False) -> dict:
    ranks = early.birth_rank.to_numpy(int)
    observed = early.theta_deg.to_numpy(float)
    best = None
    for handedness in (-1, 1):
        if nearest_space:
            offsets = nearest_space_offsets(int(ranks.max()), handedness)[ranks]
        else:
            offsets = handedness * ranks * float(delta)
        phase = circular_mean_deg(observed - offsets)
        predicted = (phase + offsets) % 360.0
        residuals = np.abs(circular_delta_deg(predicted, observed))
        candidate = {
            "phase_deg": phase,
            "handedness": handedness,
            "early_angular_mae_deg": float(np.mean(residuals)),
        }
        if best is None or candidate["early_angular_mae_deg"] < best["early_angular_mae_deg"]:
            best = candidate
    return best


def fit_development_delta(table: pd.DataFrame, summary: pd.DataFrame, identities: list[str]) -> tuple[float, pd.DataFrame]:
    rows = []
    for delta in np.linspace(45.0, 180.0, 2701):
        errors = []
        for identity in identities:
            early = early_lineage_angles(table, summary, identity)
            model = fit_identity_model(early, delta)
            errors.append(model["early_angular_mae_deg"])
        rows.append({"delta_deg": float(delta), "identity_balanced_early_mae_deg": float(np.mean(errors))})
    grid = pd.DataFrame(rows)
    winner = grid.loc[grid.identity_balanced_early_mae_deg.idxmin()]
    return float(winner.delta_deg), grid


def radial_prediction(table: pd.DataFrame, identity: str, lineage_id: str, target_hour: int) -> float:
    lineage = table[(table.identity == identity) & (table.lineage_id == lineage_id)].sort_values("hour")
    r0 = lineage.loc[lineage.hour == 0, "radius_parent"]
    r5 = lineage.loc[lineage.hour == 5, "radius_parent"]
    if len(r0) and len(r5):
        velocity = (float(r5.iloc[0]) - float(r0.iloc[0])) / 5.0
        return float(r5.iloc[0]) + velocity * (target_hour - 5)

    velocities = []
    for _, other in table[(table.identity == identity) & table.hour.isin([0, 5])].groupby("lineage_id"):
        a = other.loc[other.hour == 0, "radius_parent"]
        b = other.loc[other.hour == 5, "radius_parent"]
        if len(a) and len(b):
            velocities.append((float(b.iloc[0]) - float(a.iloc[0])) / 5.0)
    median_velocity = float(np.median(velocities)) if velocities else 0.0
    early = lineage[lineage.hour <= 5]
    if len(early):
        last = early.iloc[-1]
        return float(last.radius_parent) + median_velocity * (target_hour - int(last.hour))
    return math.nan


def predict_angle(rank: int, model: dict, delta: float | None, nearest_space: bool) -> float:
    if nearest_space:
        offset = nearest_space_offsets(rank, model["handedness"])[rank]
    else:
        offset = model["handedness"] * rank * float(delta)
    return float((model["phase_deg"] + offset) % 360.0)


def score_candidate(
    table: pd.DataFrame,
    summary: pd.DataFrame,
    identities: list[str],
    candidate: str,
    delta: float | None,
    nearest_space: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    model_rows = []
    point_rows = []
    for identity in identities:
        early = early_lineage_angles(table, summary, identity)
        model = fit_identity_model(early, delta, nearest_space=nearest_space)
        model_rows.append({"identity": identity, "candidate": candidate, "delta_deg": delta, **model})
        persistent = set(summary[
            (summary.identity == identity)
            & summary.persistent
            & summary.lineage_unambiguous
        ].lineage_id)
        for target_hour in (10, 14):
            target = table[(table.identity == identity) & (table.hour == target_hour)].copy()
            for observed in target.itertuples():
                is_persistent_target = observed.lineage_id in persistent and observed.first_hour <= 5
                is_new_target = observed.first_hour > 5 and bool(observed.lineage_unambiguous)
                if not (is_persistent_target or is_new_target):
                    continue
                predicted_theta = predict_angle(int(observed.birth_rank), model, delta, nearest_space)
                angular_error = float(abs(circular_delta_deg(predicted_theta, observed.theta_registered_deg)))
                if is_new_target:
                    # A child first seen after the early window has no causal
                    # 0->5 radial history.  Score only its predeclared angular
                    # sector; using its observed radius would leak the target.
                    predicted_radius = math.nan
                    radial_error = math.nan
                    cartesian_error = math.nan
                else:
                    predicted_radius = radial_prediction(table, identity, observed.lineage_id, target_hour)
                    if not np.isfinite(predicted_radius):
                        continue
                    radial_error = abs(predicted_radius - float(observed.radius_parent))
                    theta_error_rad = math.radians(angular_error)
                    cartesian_error = math.sqrt(max(
                        0.0,
                        predicted_radius**2 + observed.radius_parent**2
                        - 2 * predicted_radius * observed.radius_parent * math.cos(theta_error_rad),
                    ))
                point_rows.append({
                    "identity": identity,
                    "candidate": candidate,
                    "target_hour": target_hour,
                    "lineage_id": observed.lineage_id,
                    "birth_rank": int(observed.birth_rank),
                    "target_type": "persistent" if is_persistent_target else "new_child",
                    "observed_theta_deg": float(observed.theta_registered_deg),
                    "predicted_theta_deg": predicted_theta,
                    "angular_error_deg": angular_error,
                    "observed_radius_parent": float(observed.radius_parent),
                    "predicted_radius_parent": predicted_radius,
                    "radial_error_parent": radial_error,
                    "cartesian_error_parent": cartesian_error,
                    "observed_link_ambiguous": bool(observed.link_ambiguous),
                })
    return pd.DataFrame(model_rows), pd.DataFrame(point_rows)


def aggregate_scores(points: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (candidate, target_hour, target_type), group in points.groupby(["candidate", "target_hour", "target_type"]):
        identity_means = group.groupby("identity").agg(
            cartesian=("cartesian_error_parent", "mean"),
            angular=("angular_error_deg", "mean"),
            radial=("radial_error_parent", "mean"),
        )
        if target_type == "new_child":
            score_metric = "angular_mae_deg"
            identity_balanced_score = float(identity_means.angular.mean())
        else:
            score_metric = "cartesian_error_parent"
            identity_balanced_score = float(identity_means.cartesian.mean())
        rows.append({
            "candidate": candidate,
            "target_hour": int(target_hour),
            "target_type": target_type,
            "identity_count": int(group.identity.nunique()),
            "point_count": int(len(group)),
            "identity_balanced_cartesian_error": float(identity_means.cartesian.mean()),
            "identity_balanced_angular_mae_deg": float(identity_means.angular.mean()),
            "identity_balanced_radial_mae": float(identity_means.radial.mean()),
            "cartesian_p90": float(group.cartesian_error_parent.quantile(0.90)),
            "score_metric": score_metric,
            "identity_balanced_score": identity_balanced_score,
        })
    scores = pd.DataFrame(rows)
    scores["rank"] = scores.groupby(["target_hour", "target_type"])["identity_balanced_score"].rank(method="min")
    return scores.sort_values(["target_hour", "target_type", "rank", "candidate"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", type=Path, default=ROOT / "T432_DEVELOPMENT_PERSISTENT_PEAK_LINEAGES.csv")
    parser.add_argument("--cohort", choices=["development", "holdout"], default="development")
    parser.add_argument("--fitted-delta", type=float)
    args = parser.parse_args()

    table = pd.read_csv(args.table)
    summary = lineage_summary(table)
    identities = sorted(table.identity.unique())
    if args.cohort == "development":
        fitted_delta, fitted_grid = fit_development_delta(table, summary, identities)
        fitted_grid.to_csv(ROOT / "T432_DEVELOPMENT_FITTED_DELTA_GRID.csv", index=False)
    else:
        if args.fitted_delta is None:
            raise RuntimeError("holdout scoring requires the E35-frozen fitted delta")
        fitted_delta = args.fitted_delta

    candidates = [
        ("exact_phi", 360.0 / PHI**2, False),
        ("three_eighths", 135.0, False),
        ("fibonacci_8_21", 360.0 * 8.0 / 21.0, False),
        ("one_over_e", 360.0 / math.e, False),
        ("sqrt2_minus_1", 360.0 * (math.sqrt(2.0) - 1.0), False),
        ("quarter_turn", 90.0, False),
        ("half_turn", 180.0, False),
        ("development_fitted", fitted_delta, False),
        ("nearest_available_space", None, True),
    ]
    all_models = []
    all_points = []
    for candidate, delta, nearest in candidates:
        models, points = score_candidate(table, summary, identities, candidate, delta, nearest_space=nearest)
        all_models.append(models)
        all_points.append(points)
    models = pd.concat(all_models, ignore_index=True)
    points = pd.concat(all_points, ignore_index=True)
    scores = aggregate_scores(points)

    prefix = "T432_DEVELOPMENT" if args.cohort == "development" else "T432_HOLDOUT"
    models.to_csv(ROOT / f"{prefix}_CANDIDATE_MODELS.csv", index=False)
    points.to_csv(ROOT / f"{prefix}_PREDICTED_POINTS.csv", index=False)
    scores.to_csv(ROOT / f"{prefix}_CANDIDATE_SCORES.csv", index=False)
    result = {
        "cohort": args.cohort,
        "identities": identities,
        "fitted_delta_deg": fitted_delta,
        "persistent_lineages": summary[summary.persistent].to_dict(orient="records"),
        "scores": scores.to_dict(orient="records"),
    }
    (ROOT / f"{prefix}_GENERATOR_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({
        "cohort": args.cohort,
        "fitted_delta_deg": fitted_delta,
        "scores": scores.to_dict(orient="records"),
    }, indent=2))


if __name__ == "__main__":
    main()
