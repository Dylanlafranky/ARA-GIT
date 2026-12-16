"""Independent consistency checks for T461/T461B outputs and artifact."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def main():
    checks = []

    def check(name: str, passed: bool, detail: str):
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    required_docs = ["FROZEN_PROTOCOL.md", "T461A_METHOD_AUDIT.md", "T461B_FROZEN_CORRECTION.md", "DESIGN.md", "CHART_CONTRACT.md"]
    check("Frozen and audit documents exist", all((ROOT / name).exists() for name in required_docs), ", ".join(required_docs))

    metrics = pd.read_csv(RESULTS / "T461B_YEAST_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T461B_YEAST_PREDICTIONS.csv")
    bootstrap = pd.read_csv(RESULTS / "T461B_YEAST_BOOTSTRAP.csv")
    coefficients = pd.read_csv(RESULTS / "T461B_YEAST_COEFFICIENTS.csv")
    gates = pd.read_csv(RESULTS / "T461B_GATES.csv")
    dependence = pd.read_csv(RESULTS / "T461_QUASAR_DEPENDENCE.csv")
    eligibility = pd.read_csv(RESULTS / "T461_QUASAR_ELIGIBILITY_AUDIT.csv")
    audit = pd.read_csv(RESULTS / "T461_SOURCE_AUDIT.csv")
    preview = pd.read_csv(RESULTS / "T461_REVIEWED_PREVIEW.csv")
    artifact = json.loads((RESULTS / "artifact.json").read_text(encoding="utf-8"))

    check("Model metric grid complete", len(metrics) == 20 and metrics.model.nunique() == 5, f"rows={len(metrics)}, models={metrics.model.nunique()}")
    check("Prediction grid complete", len(predictions) == (87 + 1399) * 2 * 5, f"rows={len(predictions)}")
    check("No required model outputs missing", not predictions[["actual", "prediction", "absolute_error"]].isna().any().any(), "actual/prediction/error are complete")

    max_difference = 0.0
    for (split, outcome, model), group in predictions.groupby(["split", "outcome", "model"]):
        recomputed = group.groupby("cell_key").absolute_error.mean().mean()
        reported = metrics[(metrics.split.eq(split)) & (metrics.outcome.eq(outcome)) & (metrics.model.eq(model))].cell_mean_mae.iloc[0]
        max_difference = max(max_difference, abs(recomputed - reported))
    check("Metrics reproduce from prediction rows", max_difference < 1e-12, f"max_abs_difference={max_difference:.3g}")

    cross = coefficients[(coefficients.model.eq("relation_rab")) & coefficients.feature.str.startswith("cross_")]
    check("Corrected model contains six A_i x B_j terms per outcome", len(cross) == 12 and cross.feature.nunique() == 6, f"rows={len(cross)}, unique={cross.feature.nunique()}")
    within = coefficients[(coefficients.model.eq("capacity_control")) & coefficients.feature.str.startswith("within_")]
    check("Matched control contains six within-child terms per outcome", len(within) == 12 and within.feature.nunique() == 6, f"rows={len(within)}, unique={within.feature.nunique()}")

    add = bootstrap[bootstrap.baseline.eq("additive_ab")]
    check("Corrected relation loses to additive in all four evaluations", bool((add.percent_cell_mae_improvement < 0).all()), add[["split", "outcome", "percent_cell_mae_improvement"]].to_json(orient="records"))
    check("Whole-cell bootstrap grid complete", len(bootstrap) == 8 and bootstrap.cells.min() == 12 and bootstrap.cells.max() == 119, f"rows={len(bootstrap)}, cells={bootstrap.cells.min()}..{bootstrap.cells.max()}")

    hour = metrics[metrics.outcome.eq("remaining_hours")]
    winners = hour.loc[hour.groupby("split").cell_mean_mae.idxmin(), ["split", "model"]]
    check("Local-change child is best remaining-hours model in both splits", set(winners.model) == {"change_b"} and len(winners) == 2, winners.to_json(orient="records"))

    check("Quasar child independence failure preserved", int(dependence.independent_below_0_95.sum()) == 2, f"independent_below_0.95={int(dependence.independent_below_0_95.sum())}/8")
    check("Quasar support truncation preserved", int((~eligibility.published_inside_eligible_range).sum()) == 3, f"published_regions_excluded={int((~eligibility.published_inside_eligible_range).sum())}/8")
    check("Source roles are explicit", set(audit.status) == {"included_calibration", "included_primary", "included_exploratory", "excluded"}, ", ".join(audit.status))
    check("Reviewed preview contains ten rows", len(preview) == 10, f"rows={len(preview)}")

    manifest, snapshot = artifact["manifest"], artifact["snapshot"]
    check("Artifact title block matches manifest", manifest["blocks"][0]["type"] == "markdown" and manifest["blocks"][0]["body"] == f"# {manifest['title']}", manifest["title"])
    check("Artifact contains native charts and tables", len(manifest["charts"]) == 11 and len(manifest["tables"]) == 5, f"charts={len(manifest['charts'])}, tables={len(manifest['tables'])}")
    max_rows = max(len(rows) for rows in snapshot["datasets"].values())
    check("Bounded report datasets", max_rows <= 2000, f"max_rows={max_rows}")
    widgets = [*manifest["cards"], *manifest["charts"], *manifest["tables"]]
    check("Every report asset has source and dataset", all(widget.get("sourceId") and widget.get("source") and widget.get("dataset") in snapshot["datasets"] for widget in widgets), f"assets={len(widgets)}")
    check("T461B frozen gates preserved", gates.passed.astype(str).str.lower().eq("true").sum() == 1, f"passed={gates.passed.astype(str).str.lower().eq('true').sum()}/4")

    result = {"test": "T461", "passed": bool(all(row["passed"] for row in checks)), "checks": checks}
    (RESULTS / "T461_VALIDATION.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

