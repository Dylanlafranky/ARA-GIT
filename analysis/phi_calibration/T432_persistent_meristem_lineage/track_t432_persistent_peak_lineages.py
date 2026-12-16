from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from develop_t432_lineage_detector import ROOT, SOURCE, detect_children, load_frame
from track_t432_persistent_lineages import circular_delta_deg, pi_polar_signature, pi_rotation_to_reference


MAX_REGISTERED_LINK_ANGLE_DEG = 35.0
MAX_LINK_COST = 3.0
AMBIGUOUS_ANGLE_DEG = 25.0
AMBIGUOUS_MARGIN = 0.15


def child_features(children: pd.DataFrame, frame: dict) -> pd.DataFrame:
    children = children.copy()
    rows = []
    for child in children.itertuples():
        yy0, yy1 = max(0, int(child.y_px - 24)), min(frame["pi"].shape[0], int(child.y_px + 25))
        xx0, xx1 = max(0, int(child.x_px - 24)), min(frame["pi"].shape[1], int(child.x_px + 25))
        pi_patch = frame["pi"][yy0:yy1, xx0:xx1]
        pin_patch = frame["pin1"][yy0:yy1, xx0:xx1]
        rows.append({
            "pi_mean": float(np.mean(pi_patch)) if pi_patch.size else 0.0,
            "pi_std": float(np.std(pi_patch)) if pi_patch.size else 0.0,
            "pin1_mean": float(np.mean(pin_patch)) if pin_patch.size else 0.0,
            "pin1_std": float(np.std(pin_patch)) if pin_patch.size else 0.0,
        })
    for key in rows[0] if rows else []:
        children[key] = [row[key] for row in rows]
    return children


def diagnostics_for_signature(diagnostics: dict) -> dict:
    return {
        "centre_y": diagnostics["center_y"],
        "centre_x": diagnostics["center_x"],
        "core_radius_px": diagnostics["core_radius_px"],
    }


def link_cost(previous: pd.DataFrame, current: pd.DataFrame) -> np.ndarray:
    angular = np.abs(circular_delta_deg(
        previous.theta_registered_deg.values[:, None], current.theta_registered_deg.values[None, :]
    )) / 25.0
    radial = np.abs(previous.radius_parent.values[:, None] - current.radius_parent.values[None, :]) / 0.25
    features = ["pi_mean", "pi_std", "pin1_mean", "pin1_std"]
    p = previous[features].to_numpy(float)
    c = current[features].to_numpy(float)
    scale = np.maximum(np.nanstd(np.vstack([p, c]), axis=0), 0.05)
    feature = np.sqrt(np.sum(((p[:, None, :] - c[None, :, :]) / scale) ** 2, axis=2))
    return angular + 0.35 * radial + 0.15 * feature


def max_consecutive(hours: list[int]) -> int:
    if not hours:
        return 0
    allowed = {(0, 5), (5, 10), (10, 14)}
    best = run = 1
    for a, b in zip(hours, hours[1:]):
        if (a, b) in allowed:
            run += 1
            best = max(best, run)
        else:
            run = 1
    return best


def track_identity(identity: str, frames: list[tuple[int, dict]]) -> tuple[pd.DataFrame, list[dict], dict]:
    detections = []
    for hour, frame in frames:
        children, diagnostics = detect_children(frame)
        children = child_features(children, frame)
        children["radius_parent"] = children.radius_px / diagnostics["core_radius_px"]
        detections.append((hour, frame, children, diagnostics))

    ref_signature = pi_polar_signature(detections[0][1], diagnostics_for_signature(detections[0][3]))
    for index, (_, frame, children, diagnostics) in enumerate(detections):
        if index == 0:
            rotation, correlation = 0.0, 1.0
        else:
            rotation, correlation = pi_rotation_to_reference(
                ref_signature, pi_polar_signature(frame, diagnostics_for_signature(diagnostics))
            )
        children["pi_rotation_to_reference_deg"] = rotation
        children["pi_registration_correlation"] = correlation
        children["theta_registered_deg"] = (children.theta_deg + rotation) % 360.0

    first_hour, _, first, first_diag = detections[0]
    first = first.sort_values(["radius_parent", "theta_registered_deg"], ascending=[False, True]).reset_index(drop=True)
    first["lineage_id"] = [f"C{i}" for i in range(len(first))]
    first["birth_rank"] = np.arange(len(first))
    first["first_hour"] = first_hour
    first["hour"] = first_hour
    first["link_cost"] = 0.0
    first["link_angle_deg"] = 0.0
    first["link_margin"] = math.inf
    first["link_ambiguous"] = False
    tables = [first]
    active = first.copy()
    next_lineage = len(first)
    next_birth_rank = len(first)
    registration = []
    previous_diag = first_diag

    for hour, _, current, diagnostics in detections[1:]:
        current = current.copy().reset_index(drop=True)
        cost = link_cost(active, current)
        rows, cols = linear_sum_assignment(cost)
        accepted = []
        for r, c in zip(rows, cols):
            angle = float(abs(circular_delta_deg(
                active.theta_registered_deg.iloc[r], current.theta_registered_deg.iloc[c]
            )))
            if angle <= MAX_REGISTERED_LINK_ANGLE_DEG and cost[r, c] <= MAX_LINK_COST:
                accepted.append((int(r), int(c), angle))

        linked_rows = []
        used_current = set()
        for r, c, angle in accepted:
            row = current.iloc[c].to_dict()
            alternatives = np.delete(cost[r], c)
            margin = float(np.min(alternatives) - cost[r, c]) if len(alternatives) else math.inf
            source = active.iloc[r]
            row.update({
                "lineage_id": source.lineage_id,
                "birth_rank": int(source.birth_rank),
                "first_hour": int(source.first_hour),
                "hour": hour,
                "link_cost": float(cost[r, c]),
                "link_angle_deg": angle,
                "link_margin": margin,
                "link_ambiguous": bool(angle > AMBIGUOUS_ANGLE_DEG or margin < AMBIGUOUS_MARGIN),
            })
            linked_rows.append(row)
            used_current.add(c)

        # Unmatched detections are explicit candidate births, never forced onto
        # a disappearing old child merely to preserve a fixed count.
        unmatched = [c for c in range(len(current)) if c not in used_current]
        unmatched = sorted(unmatched, key=lambda c: current.radius_parent.iloc[c], reverse=True)
        for c in unmatched:
            row = current.iloc[c].to_dict()
            row.update({
                "lineage_id": f"C{next_lineage}",
                "birth_rank": next_birth_rank,
                "first_hour": hour,
                "hour": hour,
                "link_cost": math.nan,
                "link_angle_deg": math.nan,
                "link_margin": math.nan,
                "link_ambiguous": False,
            })
            linked_rows.append(row)
            next_lineage += 1
            next_birth_rank += 1

        linked = pd.DataFrame(linked_rows)
        tables.append(linked)
        registration.append({
            "identity": identity,
            "from_hour": int(active.hour.iloc[0]),
            "to_hour": hour,
            "translation_px": float(math.hypot(
                diagnostics["center_x"] - previous_diag["center_x"],
                diagnostics["center_y"] - previous_diag["center_y"],
            )),
            "scale_ratio": float(diagnostics["core_radius_px"] / previous_diag["core_radius_px"]),
            "pi_rotation_to_t0_deg": float(current.pi_rotation_to_reference_deg.iloc[0]),
            "pi_registration_correlation": float(current.pi_registration_correlation.iloc[0]),
            "linked_count": len(accepted),
            "birth_count": len(unmatched),
            "dropout_count": len(active) - len(accepted),
            "unambiguous_fraction": float(np.mean([not row["link_ambiguous"] for row in linked_rows if row["first_hour"] < hour])) if accepted else 0.0,
        })
        active = linked.copy()
        previous_diag = diagnostics

    table = pd.concat(tables, ignore_index=True)
    lineage_qa = []
    for lineage_id, lineage in table.groupby("lineage_id"):
        hours = sorted(lineage.hour.astype(int).tolist())
        lineage_qa.append({
            "lineage_id": lineage_id,
            "hours": hours,
            "observations": len(hours),
            "max_consecutive": max_consecutive(hours),
            "persistent": max_consecutive(hours) >= 3,
            "present_at_14": 14 in hours,
            "ambiguous_links": int(lineage.link_ambiguous.sum()),
        })
    qa_table = pd.DataFrame(lineage_qa)
    unambiguous_by_lineage = dict(zip(qa_table.lineage_id, qa_table.ambiguous_links.eq(0)))
    table["lineage_unambiguous"] = table.lineage_id.map(unambiguous_by_lineage).astype(bool)
    scored_14 = table[(table.hour == 14) & table.lineage_id.isin(qa_table.loc[qa_table.persistent, "lineage_id"])]
    qa = {
        "identity": identity,
        "seed_count": int(len(first)),
        "lineage_count_total": int(table.lineage_id.nunique()),
        "persistent_lineages": int(qa_table.persistent.sum()),
        "persistent_at_14": int(len(scored_14)),
        "unambiguous_fraction_scored_14": float(np.mean(scored_14.lineage_unambiguous)) if len(scored_14) else 0.0,
        "parent_radius_min_px": float(min(item[3]["core_radius_px"] for item in detections)),
        "parent_radius_max_px": float(max(item[3]["core_radius_px"] for item in detections)),
    }
    return table, registration, {"qa": qa, "lineage_qa": lineage_qa, "detections": detections}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--prefix", default="T432_DEVELOPMENT")
    args = parser.parse_args()
    source = args.source
    prefix = args.prefix

    paths = sorted(source.glob("*_projections.npz"))
    identities = sorted({p.stem.rsplit("_T", 1)[0] for p in paths})
    all_tracks = []
    all_registration = []
    details_by_identity = {}
    for identity in identities:
        frames = []
        for path in sorted(source.glob(f"{identity}_T*_projections.npz")):
            hour = int(path.stem.rsplit("_T", 1)[1].split("_", 1)[0])
            frames.append((hour, load_frame(path)))
        tracks, registration, details = track_identity(identity, sorted(frames))
        all_tracks.append(tracks.assign(identity=identity))
        all_registration.extend(registration)
        details_by_identity[identity] = details

    table = pd.concat(all_tracks, ignore_index=True)
    table.to_csv(ROOT / f"{prefix}_PERSISTENT_PEAK_LINEAGES.csv", index=False)
    pd.DataFrame(all_registration).to_csv(ROOT / f"{prefix}_PEAK_REGISTRATION.csv", index=False)

    colours = plt.cm.tab20(np.linspace(0, 1, max(12, table.lineage_id.nunique())))
    fig, axes = plt.subplots(len(identities), 3, figsize=(17, 5.3 * len(identities)), constrained_layout=True)
    axes = np.atleast_2d(axes)
    for row_index, identity in enumerate(identities):
        tracks = table[table.identity == identity]
        latest_hour = int(tracks.hour.max())
        latest_path = next(source.glob(f"{identity}_T{latest_hour:02d}_projections.npz"))
        frame = load_frame(latest_path)
        _, diag = detect_children(frame)
        image_axis, angle_axis, radius_axis = axes[row_index]
        image_axis.imshow(diag["tissue"], cmap="magma", origin="upper")
        image_axis.add_patch(plt.Circle((diag["center_x"], diag["center_y"]), diag["core_radius_px"], fill=False, color="#5ee6ff", lw=2))
        for child in tracks[tracks.hour == latest_hour].itertuples():
            idx = int(child.lineage_id[1:])
            image_axis.scatter(child.x_px, child.y_px, s=90, facecolors="none", edgecolors=[colours[idx]], lw=2)
            image_axis.text(child.x_px + 6, child.y_px, child.lineage_id, color="white", fontsize=9)
        image_axis.set_title(f"{identity}: actual lineages at {latest_hour} h")
        image_axis.set_xlabel("x pixel")
        image_axis.set_ylabel("y pixel")

        for lineage_id, lineage in tracks.groupby("lineage_id"):
            idx = int(lineage_id[1:])
            lineage = lineage.sort_values("hour")
            unwrapped = np.degrees(np.unwrap(np.radians(lineage.theta_registered_deg.values)))
            angle_axis.plot(lineage.hour, unwrapped, "o-", color=colours[idx], label=lineage_id)
            radius_axis.plot(lineage.hour, lineage.radius_parent, "o-", color=colours[idx], label=lineage_id)
            bad = lineage.link_ambiguous.values.astype(bool)
            angle_axis.scatter(lineage.hour.values[bad], unwrapped[bad], marker="x", s=75, color="red", zorder=4)
        angle_axis.set_title("Persistent angle histories; gaps are dropouts/births")
        angle_axis.set_xlabel("hours")
        angle_axis.set_ylabel("registered, unwrapped angle (degrees)")
        angle_axis.set_xticks([0, 5, 10, 14])
        angle_axis.legend(ncol=4, fontsize=7)
        radius_axis.axhline(1, ls="--", color="grey", lw=1)
        radius_axis.set_title("Radial traversal in parent-radius units")
        radius_axis.set_xlabel("hours")
        radius_axis.set_ylabel("child radius / parent radius")
        radius_axis.set_xticks([0, 5, 10, 14])

    fig.suptitle(f"{prefix} extraction QA — variable child count, persistent IDs, explicit births/dropouts; no candidate angle", fontsize=16)
    out = ROOT / f"{prefix}_PERSISTENT_PEAK_LINEAGES.png"
    fig.savefig(out, dpi=160)
    plt.close(fig)

    qa = {
        "constants": {
            "max_registered_link_angle_deg": MAX_REGISTERED_LINK_ANGLE_DEG,
            "max_link_cost": MAX_LINK_COST,
            "ambiguous_angle_deg": AMBIGUOUS_ANGLE_DEG,
            "ambiguous_margin": AMBIGUOUS_MARGIN,
        },
        "identities": {key: value["qa"] for key, value in details_by_identity.items()},
        "lineages": {key: value["lineage_qa"] for key, value in details_by_identity.items()},
        "registration": all_registration,
    }
    (ROOT / f"{prefix}_PERSISTENT_PEAK_QA.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(json.dumps(qa, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
