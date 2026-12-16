#!/usr/bin/env python3
"""Independent numerical and instrument-quality audit for frozen T431."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def circular_coverage(theta: np.ndarray) -> float:
    ordered = np.sort(np.mod(theta, 2 * np.pi))
    gaps = np.diff(np.r_[ordered, ordered[0] + 2 * np.pi])
    return float(1 - gaps.max() / (2 * np.pi))


def main() -> None:
    saved = json.loads((RESULTS / "T431_RESULTS.json").read_text(encoding="utf-8"))
    scores = pd.read_csv(RESULTS / "T431_CANDIDATE_SCORES.csv")
    nulls = pd.read_csv(RESULTS / "T431_NULL_DISTRIBUTIONS.csv.gz")
    sensitivity = pd.read_csv(RESULTS / "T431_CHILD_COUNT_SENSITIVITY.csv")
    children = pd.read_csv(RESULTS / "T431_DETECTED_CHILDREN.csv")

    exact = scores.set_index("candidate").loc["exact_phi"]
    independent_p = {
        name: float(np.mean(group["mean_error"] <= exact["mean_error"]))
        for name, group in nulls.groupby("null")
    }
    saved_p = saved["diagnostics"]["exact_phi_null_p"]
    p_match = all(abs(independent_p[key] - saved_p[key]) < 1e-12 for key in independent_p)

    independent_wins = int(
        (sensitivity.loc[sensitivity.candidate == "exact_phi", "rank_within_count"] == 1).sum()
    )
    sorted_names = scores.sort_values(["mean_error", "candidate"])["candidate"].tolist()
    score_order_match = sorted_names == scores.sort_values("rank")["candidate"].tolist()

    geometry = []
    auxin = children[children.field == "auxin"]
    for hour, group in auxin.groupby("hour"):
        theta = group.theta_rad.to_numpy(float)
        radii = group.radius_norm.to_numpy(float)
        geometry.append(
            {
                "hour": int(hour),
                "child_count": int(len(group)),
                "parent_radius_px": float(group.parent_radius_px.iloc[0]),
                "angular_coverage_fraction": circular_coverage(theta),
                "radial_min": float(radii.min()),
                "radial_max": float(radii.max()),
                "radial_span": float(radii.max() - radii.min()),
            }
        )

    parent_radii = np.array([row["parent_radius_px"] for row in geometry])
    radius_ratio = float(parent_radii.max() / parent_radii.min())
    min_coverage = float(min(row["angular_coverage_fraction"] for row in geometry))
    source_hash_match = all(
        sha256(HERE / "source_raw" / filename) == expected
        for filename, expected in saved["source_sha256"].items()
    )
    protocol_hash_match = sha256(HERE / "T431_FULL_IDENTITY_MERISTEM_PROTOCOL_FROZEN.md") == saved["protocol_sha256"]
    amendment_hash_match = sha256(HERE / "T431_PROTOCOL_AMENDMENT_A_FROZEN.md") == saved["amendment_sha256"]

    numerical_pass = bool(
        p_match
        and independent_wins == saved["diagnostics"]["exact_phi_sensitivity_wins"]
        and score_order_match
        and source_hash_match
        and protocol_hash_match
        and amendment_hash_match
    )
    instrument_pass = bool(radius_ratio <= 1.5 and min_coverage >= 0.5)
    interpretation = (
        "NO PHI-SPECIFIC SUPPORT; INSTRUMENT-LIMITED FOR ALTERNATIVE GENERATOR CLAIMS"
        if numerical_pass and not instrument_pass
        else "NUMERICALLY AND INSTRUMENTALLY USABLE"
        if numerical_pass
        else "NUMERICAL AUDIT FAILURE"
    )

    output = {
        "test": "T431 independent validation",
        "numerical_audit_pass": numerical_pass,
        "instrument_quality_pass": instrument_pass,
        "interpretation": interpretation,
        "checks": {
            "candidate_order_reproduced": score_order_match,
            "null_p_values_reproduced": p_match,
            "exact_phi_sensitivity_wins_reproduced": independent_wins
            == saved["diagnostics"]["exact_phi_sensitivity_wins"],
            "source_hashes_match": source_hash_match,
            "protocol_hash_matches": protocol_hash_match,
            "amendment_hash_matches": amendment_hash_match,
        },
        "recomputed": {
            "winner": sorted_names[0],
            "exact_phi_rank": int(exact["rank"]),
            "exact_phi_mean_error": float(exact["mean_error"]),
            "exact_phi_null_p": independent_p,
            "exact_phi_sensitivity_wins": independent_wins,
        },
        "instrument_diagnostics": {
            "parent_radius_max_to_min_ratio": radius_ratio,
            "minimum_child_angular_coverage_fraction": min_coverage,
            "frame_geometry": geometry,
            "frozen_quality_rule": "usable only if radius ratio <=1.5 and every frame covers >=0.5 of the circle",
            "note": "Quality gates audit the physical interpretability of the frozen detector; they do not alter candidate scores.",
        },
    }
    target = RESULTS / "T431_INDEPENDENT_VALIDATION.json"
    target.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
