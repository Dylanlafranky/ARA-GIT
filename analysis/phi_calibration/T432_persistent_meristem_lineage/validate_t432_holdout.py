from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from score_t432_generators import (
    PHI,
    circular_delta_deg,
    early_lineage_angles,
    fit_identity_model,
    lineage_summary,
    radial_prediction,
)


ROOT = Path(__file__).resolve().parent
SEED = 43220260825
N_NULL = 2000
TARGET_HOUR = 14

CANDIDATES = {
    "exact_phi": 360.0 / PHI**2,
    "three_eighths": 135.0,
    "fibonacci_8_21": 360.0 * 8.0 / 21.0,
    "one_over_e": 360.0 / math.e,
    "sqrt2_minus_1": 360.0 * (math.sqrt(2.0) - 1.0),
    "quarter_turn": 90.0,
    "half_turn": 180.0,
    "development_fitted": 114.15,
}


def valid_persistent(summary: pd.DataFrame, identity: str) -> set[str]:
    return set(summary[
        (summary.identity == identity)
        & summary.persistent
        & summary.lineage_unambiguous
    ].lineage_id)


def identity_components(table: pd.DataFrame, summary: pd.DataFrame, identity: str) -> dict:
    early = early_lineage_angles(table, summary, identity)
    keep = valid_persistent(summary, identity)
    target = table[
        (table.identity == identity)
        & (table.hour == TARGET_HOUR)
        & table.lineage_id.isin(keep)
        & (table.first_hour <= 5)
    ].copy()
    target = target.sort_values("lineage_id")
    predicted_r = np.asarray([
        radial_prediction(table, identity, row.lineage_id, TARGET_HOUR)
        for row in target.itertuples()
    ])
    return {
        "early": early,
        "target": target,
        "predicted_r": predicted_r,
    }


def cartesian_errors(pred_theta: np.ndarray, pred_r: np.ndarray, obs_theta: np.ndarray, obs_r: np.ndarray) -> np.ndarray:
    angular = np.radians(np.abs(circular_delta_deg(pred_theta, obs_theta)))
    return np.sqrt(np.maximum(0.0, pred_r**2 + obs_r**2 - 2 * pred_r * obs_r * np.cos(angular)))


def score_delta(parts_by_identity: dict[str, dict], delta: float, rank_maps: dict[str, dict[int, int]] | None = None) -> tuple[float, dict[str, float]]:
    per_identity = {}
    for identity, parts in parts_by_identity.items():
        early = parts["early"].copy()
        target = parts["target"].copy()
        if rank_maps is not None:
            mapping = rank_maps[identity]
            early["birth_rank"] = early.birth_rank.map(mapping)
            target["birth_rank"] = target.birth_rank.map(mapping)
        model = fit_identity_model(early, delta)
        pred_theta = (model["phase_deg"] + model["handedness"] * target.birth_rank.to_numpy(int) * delta) % 360.0
        errors = cartesian_errors(
            pred_theta,
            parts["predicted_r"],
            target.theta_registered_deg.to_numpy(float),
            target.radius_parent.to_numpy(float),
        )
        per_identity[identity] = float(np.mean(errors))
    return float(np.mean(list(per_identity.values()))), per_identity


def shuffled_target_score(parts_by_identity: dict[str, dict], delta: float, rng: np.random.Generator) -> float:
    values = []
    for identity, parts in parts_by_identity.items():
        early = parts["early"]
        target = parts["target"]
        model = fit_identity_model(early, delta)
        pred_theta = (model["phase_deg"] + model["handedness"] * target.birth_rank.to_numpy(int) * delta) % 360.0
        permutation = rng.permutation(len(target))
        errors = cartesian_errors(
            pred_theta,
            parts["predicted_r"],
            target.theta_registered_deg.to_numpy(float)[permutation],
            target.radius_parent.to_numpy(float)[permutation],
        )
        values.append(float(np.mean(errors)))
    return float(np.mean(values))


def destroyed_phase_score(parts_by_identity: dict[str, dict], delta: float, rng: np.random.Generator) -> float:
    values = []
    for identity, parts in parts_by_identity.items():
        early = parts["early"]
        target = parts["target"]
        model = fit_identity_model(early, delta)
        pred_theta = (model["phase_deg"] + model["handedness"] * target.birth_rank.to_numpy(int) * delta) % 360.0
        obs_theta = (target.theta_registered_deg.to_numpy(float) + rng.uniform(0, 360)) % 360.0
        errors = cartesian_errors(pred_theta, parts["predicted_r"], obs_theta, target.radius_parent.to_numpy(float))
        values.append(float(np.mean(errors)))
    return float(np.mean(values))


def shuffled_order_score(parts_by_identity: dict[str, dict], delta: float, rng: np.random.Generator) -> float:
    rank_maps = {}
    for identity, parts in parts_by_identity.items():
        ranks = np.unique(np.r_[parts["early"].birth_rank.to_numpy(int), parts["target"].birth_rank.to_numpy(int)])
        rank_maps[identity] = dict(zip(ranks.tolist(), rng.permutation(ranks).tolist()))
    return score_delta(parts_by_identity, delta, rank_maps=rank_maps)[0]


def centre_perturbed_winners(parts_by_identity: dict[str, dict], rng: np.random.Generator) -> dict[str, float]:
    wins = {name: 0 for name in CANDIDATES}
    models = {
        name: {identity: fit_identity_model(parts["early"], delta) for identity, parts in parts_by_identity.items()}
        for name, delta in CANDIDATES.items()
    }
    for _ in range(N_NULL):
        scores = {}
        for name, delta in CANDIDATES.items():
            identity_scores = []
            for identity, parts in parts_by_identity.items():
                target = parts["target"]
                model = models[name][identity]
                pred_theta = (model["phase_deg"] + model["handedness"] * target.birth_rank.to_numpy(int) * delta) % 360.0
                theta = np.radians(target.theta_registered_deg.to_numpy(float))
                radius_px = target.radius_px.to_numpy(float)
                vx = radius_px * np.cos(theta)
                vy = radius_px * np.sin(theta)
                # Five pixels is a conservative one-pixel-to-segmentation neighbourhood
                # sensitivity, not a newly fitted parent radius.
                angle = rng.uniform(0, 2 * math.pi)
                radius = 5.0 * math.sqrt(rng.uniform())
                vx = vx - radius * math.cos(angle)
                vy = vy - radius * math.sin(angle)
                obs_theta = np.degrees(np.arctan2(vy, vx)) % 360.0
                core_radius = radius_px / target.radius_parent.to_numpy(float)
                obs_r = np.hypot(vx, vy) / core_radius
                errors = cartesian_errors(pred_theta, parts["predicted_r"], obs_theta, obs_r)
                identity_scores.append(float(np.mean(errors)))
            scores[name] = float(np.mean(identity_scores))
        winner = min(scores, key=scores.get)
        wins[winner] += 1
    return {name: count / N_NULL for name, count in wins.items()}


def reverse_time_table(table: pd.DataFrame) -> pd.DataFrame:
    reversed_table = table.copy()
    reversed_table["hour"] = reversed_table.hour.map({14: 0, 10: 5, 5: 10, 0: 14}).astype(int)
    rows = []
    for identity, identity_table in reversed_table.groupby("identity"):
        at_zero = identity_table[identity_table.hour == 0].sort_values(["radius_parent", "theta_registered_deg"], ascending=[False, True])
        mapping = dict(zip(at_zero.lineage_id, range(len(at_zero))))
        identity_table = identity_table[identity_table.lineage_id.isin(mapping)].copy()
        identity_table["birth_rank"] = identity_table.lineage_id.map(mapping).astype(int)
        identity_table["first_hour"] = 0
        identity_table["link_ambiguous"] = False
        identity_table["lineage_unambiguous"] = True
        rows.append(identity_table)
    return pd.concat(rows, ignore_index=True)


def clear_new_child_scores(table: pd.DataFrame, points: pd.DataFrame) -> pd.DataFrame:
    summary = lineage_summary(table)
    clear_ids = set(zip(
        summary[(summary.first_hour > 5) & (summary.max_consecutive >= 2) & summary.lineage_unambiguous].identity,
        summary[(summary.first_hour > 5) & (summary.max_consecutive >= 2) & summary.lineage_unambiguous].lineage_id,
    ))
    new_points = points[points.target_type == "new_child"].copy()
    new_points = new_points[[
        (row.identity, row.lineage_id) in clear_ids for row in new_points.itertuples()
    ]]
    rows = []
    for (candidate, hour), group in new_points.groupby(["candidate", "target_hour"]):
        identity_mean = group.groupby("identity").angular_error_deg.mean()
        rows.append({
            "candidate": candidate,
            "target_hour": int(hour),
            "identity_count": int(group.identity.nunique()),
            "child_count": int(len(group)),
            "identity_balanced_angular_mae_deg": float(identity_mean.mean()),
        })
    result = pd.DataFrame(rows)
    if len(result):
        result["rank"] = result.groupby("target_hour").identity_balanced_angular_mae_deg.rank(method="min")
        result = result.sort_values(["target_hour", "rank", "candidate"])
    return result


def empirical_p(null_scores: np.ndarray, observed: float) -> float:
    return float((1 + np.sum(null_scores <= observed)) / (len(null_scores) + 1))


def main() -> None:
    rng = np.random.default_rng(SEED)
    table = pd.read_csv(ROOT / "T432_HOLDOUT_PERSISTENT_PEAK_LINEAGES.csv")
    summary = lineage_summary(table)
    identities = sorted(table.identity.unique())
    parts = {identity: identity_components(table, summary, identity) for identity in identities}

    observed = {}
    per_identity = []
    for name, delta in CANDIDATES.items():
        score, details = score_delta(parts, delta)
        observed[name] = score
        for identity, value in details.items():
            per_identity.append({"candidate": name, "identity": identity, "target_hour": TARGET_HOUR, "mean_cartesian_error_parent": value})
    pd.DataFrame(per_identity).to_csv(ROOT / "T432_HOLDOUT_PER_IDENTITY_SCORES.csv", index=False)

    controls = []
    for candidate in ("exact_phi", "sqrt2_minus_1"):
        delta = CANDIDATES[candidate]
        reference = observed[candidate]
        random_increment = np.asarray([score_delta(parts, rng.uniform(45, 180))[0] for _ in range(N_NULL)])
        shuffled_ids = np.asarray([shuffled_target_score(parts, delta, rng) for _ in range(N_NULL)])
        destroyed_phase = np.asarray([destroyed_phase_score(parts, delta, rng) for _ in range(N_NULL)])
        shuffled_order = np.asarray([shuffled_order_score(parts, delta, rng) for _ in range(N_NULL)])
        for control, values in (
            ("random_increment", random_increment),
            ("shuffled_persistent_ids", shuffled_ids),
            ("destroyed_phase_continuity", destroyed_phase),
            ("child_order_shuffled", shuffled_order),
        ):
            controls.append({
                "candidate": candidate,
                "control": control,
                "draws": N_NULL,
                "observed_score": reference,
                "null_median": float(np.median(values)),
                "null_q05": float(np.quantile(values, 0.05)),
                "null_q95": float(np.quantile(values, 0.95)),
                "empirical_p_null_as_good_or_better": empirical_p(values, reference),
            })
    controls_table = pd.DataFrame(controls)
    controls_table.to_csv(ROOT / "T432_HOLDOUT_MECHANISM_CONTROLS.csv", index=False)

    centre_wins = centre_perturbed_winners(parts, rng)
    centre_table = pd.DataFrame([
        {"candidate": name, "win_fraction_under_5px_target_centre_perturbation": fraction}
        for name, fraction in centre_wins.items()
    ]).sort_values("win_fraction_under_5px_target_centre_perturbation", ascending=False)
    centre_table.to_csv(ROOT / "T432_HOLDOUT_CENTRE_SENSITIVITY.csv", index=False)

    reverse = reverse_time_table(table)
    reverse_summary = lineage_summary(reverse)
    reverse_parts = {identity: identity_components(reverse, reverse_summary, identity) for identity in sorted(reverse.identity.unique())}
    reverse_rows = []
    for name, delta in CANDIDATES.items():
        score, _ = score_delta(reverse_parts, delta)
        reverse_rows.append({"candidate": name, "reversed_time_score": score})
    reverse_table = pd.DataFrame(reverse_rows).sort_values("reversed_time_score")
    reverse_table["rank"] = reverse_table.reversed_time_score.rank(method="min")
    reverse_table.to_csv(ROOT / "T432_HOLDOUT_REVERSED_TIME.csv", index=False)

    points = pd.read_csv(ROOT / "T432_HOLDOUT_PREDICTED_POINTS.csv")
    clear_new = clear_new_child_scores(table, points)
    clear_new.to_csv(ROOT / "T432_HOLDOUT_CLEAR_NEW_CHILD_SCORES.csv", index=False)

    result = {
        "seed": SEED,
        "null_draws": N_NULL,
        "target_hour": TARGET_HOUR,
        "observed_candidate_scores": observed,
        "candidate_ranking": sorted(observed, key=observed.get),
        "mechanism_controls": controls_table.to_dict(orient="records"),
        "centre_sensitivity": centre_table.to_dict(orient="records"),
        "reversed_time": reverse_table.to_dict(orient="records"),
        "clear_new_children": clear_new.to_dict(orient="records"),
        "quality_note": "E37 parent-radius detector reached its frozen 359-pixel search ceiling in all eight frames; angular rankings remain interpretable, radial/Cartesian scale is instrument-limited.",
    }
    (ROOT / "T432_HOLDOUT_VALIDATION.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
