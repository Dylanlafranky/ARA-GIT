from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from develop_t432_lineage_detector import load_frame
from score_t432_generators import PHI, aggregate_scores, lineage_summary, score_candidate
from track_t432_persistent_peak_lineages import track_identity


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "extracted_holdout"
SEED = 43220260825
N_NULL = 2000
CANDIDATES = {
    "exact_phi": 360.0 / PHI**2,
    "sqrt2_minus_1": 360.0 * (math.sqrt(2.0) - 1.0),
}


def identity_frames(identity: str) -> list[tuple[int, dict]]:
    frames = []
    for path in sorted(SOURCE.glob(f"{identity}_T*_projections.npz")):
        hour = int(path.stem.rsplit("_T", 1)[1].split("_", 1)[0])
        frames.append((hour, load_frame(path)))
    return sorted(frames)


def score_one(table: pd.DataFrame, identity: str, candidate: str, delta: float) -> tuple[float, int]:
    summary = lineage_summary(table)
    _, points = score_candidate(table, summary, [identity], candidate, delta)
    points = points[(points.target_hour == 14) & (points.target_type == "persistent")]
    if not len(points):
        return math.nan, 0
    return float(points.cartesian_error_parent.mean()), int(len(points))


def main() -> None:
    identities = sorted({path.stem.rsplit("_T", 1)[0] for path in SOURCE.glob("*_projections.npz")})
    rows = []
    for identity in identities:
        original = identity_frames(identity)
        hours = [hour for hour, _ in original]
        frames = {hour: frame for hour, frame in original}
        for permutation in itertools.permutations(hours):
            shuffled = []
            for destination_hour, source_hour in zip(hours, permutation):
                frame = dict(frames[destination_hour])
                frame["pin1"] = frames[source_hour]["pin1"]
                shuffled.append((destination_hour, frame))
            tracks, _, details = track_identity(identity, shuffled)
            tracks = tracks.assign(identity=identity)
            for candidate, delta in CANDIDATES.items():
                score, point_count = score_one(tracks, identity, candidate, delta)
                rows.append({
                    "identity": identity,
                    "candidate": candidate,
                    "pin1_hour_order": "-".join(map(str, permutation)),
                    "is_native_order": permutation == tuple(hours),
                    "score_14": score,
                    "point_count_14": point_count,
                    "persistent_at_14": details["qa"]["persistent_at_14"],
                    "unambiguous_fraction_14": details["qa"]["unambiguous_fraction_scored_14"],
                })
    table = pd.DataFrame(rows)
    table.to_csv(ROOT / "T432_HOLDOUT_PIN1_TIME_SHUFFLE_ALL_PERMUTATIONS.csv", index=False)

    rng = np.random.default_rng(SEED)
    result_rows = []
    for candidate in CANDIDATES:
        by_identity = {
            identity: table[(table.identity == identity) & (table.candidate == candidate) & table.score_14.notna()].reset_index(drop=True)
            for identity in identities
        }
        native = float(np.mean([
            float(table[(table.identity == identity) & (table.candidate == candidate) & table.is_native_order].score_14.iloc[0])
            for identity in identities
        ]))
        null = []
        gate_pass = []
        for _ in range(N_NULL):
            selected = [data.iloc[int(rng.integers(0, len(data)))] for data in by_identity.values()]
            null.append(float(np.mean([row.score_14 for row in selected])))
            gate_pass.append(all(row.persistent_at_14 >= 5 and row.unambiguous_fraction_14 >= 0.70 for row in selected))
        null = np.asarray(null)
        result_rows.append({
            "candidate": candidate,
            "native_score": native,
            "valid_unique_permutations": int(sum(len(data) for data in by_identity.values())),
            "null_draws": N_NULL,
            "null_median": float(np.median(null)),
            "null_q05": float(np.quantile(null, 0.05)),
            "null_q95": float(np.quantile(null, 0.95)),
            "empirical_p_time_shuffle_as_good_or_better": float((1 + np.sum(null <= native)) / (N_NULL + 1)),
            "draw_fraction_passing_lineage_gates": float(np.mean(gate_pass)),
        })
    result = pd.DataFrame(result_rows)
    result.to_csv(ROOT / "T432_HOLDOUT_PIN1_TIME_SHUFFLE_CONTROL.csv", index=False)
    payload = {
        "seed": SEED,
        "draws": N_NULL,
        "permutations_per_identity": math.factorial(4),
        "results": result.to_dict(orient="records"),
    }
    (ROOT / "T432_HOLDOUT_PIN1_TIME_SHUFFLE_CONTROL.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
