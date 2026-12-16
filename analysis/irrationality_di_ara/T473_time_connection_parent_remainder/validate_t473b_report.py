"""Structural and evidentiary audit of the delivered T473B portable report."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
ARTIFACT = RESULTS / "artifact.json"
HTML = RESULTS / "T473B_TIME_CONNECTION_PARENT_REMAINDER_REPORT.html"


def main() -> None:
    artifact = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    result = json.loads((RESULTS / "T473B_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T473B_VALIDATION.json").read_text(encoding="utf-8"))
    html = HTML.read_text(encoding="utf-8")
    manifest = artifact["manifest"]
    datasets = artifact["snapshot"]["datasets"]
    checks: list[dict] = []

    def check(group, name, passed, observed, expected, note=""):
        checks.append({"group": group, "check": name, "passed": bool(passed), "observed": str(observed), "expected": str(expected), "note": note})

    check("artifact", "report surface and title are declared", artifact.get("surface") == "report" and manifest.get("surface") == "report" and "T473B" in manifest.get("title", ""), manifest.get("title"), "T473B report")
    check("artifact", "chart contract is fully represented", len(manifest["charts"]) == 22, len(manifest["charts"]), 22)
    check("artifact", "five audit tables are present", len(manifest["tables"]) == 5, len(manifest["tables"]), 5)
    check("artifact", "all packaged datasets satisfy row limit", max(map(len, datasets.values())) <= 2000, max(map(len, datasets.values())), "<=2000")

    widget_ok = True
    issues = []
    for chart in manifest["charts"]:
        rows = datasets.get(chart["dataset"], [])
        fields = set().union(*(row.keys() for row in rows)) if rows else set()
        for encoding in chart["encodings"].values():
            if encoding["field"] not in fields:
                widget_ok = False
                issues.append(f"{chart['id']}:{encoding['field']}")
    for table in manifest["tables"]:
        rows = datasets.get(table["dataset"], [])
        fields = set().union(*(row.keys() for row in rows)) if rows else set()
        for column in table["columns"]:
            if column["field"] not in fields:
                widget_ok = False
                issues.append(f"{table['id']}:{column['field']}")
    check("artifact", "all chart/table fields exist in their datasets", widget_ok, issues, [])

    chart_ids = {x["id"] for x in manifest["charts"]}
    table_ids = {x["id"] for x in manifest["tables"]}
    refs_ok = all(
        (block.get("type") != "chart" or block.get("chartId") in chart_ids)
        and (block.get("type") != "table" or block.get("tableId") in table_ids)
        for block in manifest["blocks"]
    )
    check("artifact", "all report blocks reference declared widgets", refs_ok, len(manifest["blocks"]), "52 valid blocks")
    source_ok = all(s.get("query", {}).get("executed_at") and s.get("query", {}).get("tables_used") for s in manifest["sources"])
    check("provenance", "all sources include execution metadata", source_ok, len(manifest["sources"]), 5)

    selected = pd.DataFrame(result["selected_holdout_metrics"]).set_index("model")
    narrative = "\n".join(block.get("body", "") for block in manifest["blocks"] if block.get("type") == "markdown")
    exact_values = [
        f"{result['wavelength']['child_wavelength_s']:.1f}",
        f"{result['wavelength']['candidate_windows']['4x']['seconds']:.1f}",
        f"{selected.loc['time_history','rmse']:.3f}",
        f"{selected.loc['clock_parent','rmse']:.3f}",
        f"{selected.loc['joint_remainder','rmse']:.3f}",
    ]
    check("narrative", "headline numerical claims are source-backed", all(v in narrative for v in exact_values), exact_values, "all present")
    artifact_text = json.dumps(artifact)
    boundary_ok = "cannot be read as a whole-engine death forecast" in narrative and "not Time itself" in artifact_text and "counterfactuals are not alternate observations" in artifact_text
    check("narrative", "physical and counterfactual boundaries are explicit", boundary_ok, boundary_ok, True)
    check("narrative", "failed gate does not erase geometry", "remainder has visible shape but not predictive validity" in narrative and "scale result is the strongest finding" in narrative, "geometry-first sections", "present")

    check("validation", "independent result validation passed", validation["status"] == "passed" and validation["passed"] == 19, [validation["status"], validation["passed"]], ["passed", 19])
    check("validation", "report states independent validation count", "19/19 checks pass" in narrative, "19/19 checks pass", "present")

    check("html", "portable HTML exists and is substantial", HTML.exists() and HTML.stat().st_size > 750_000, HTML.stat().st_size if HTML.exists() else 0, ">750,000 bytes")
    check("html", "portable HTML contains no external script or stylesheet dependency", not re.search(r"<(script|link)[^>]+(?:src|href)=['\"]https?://", html, flags=re.I), "external dependency scan", "none")
    check("html", "all chart titles appear in packaged HTML", all(c["title"] in html for c in manifest["charts"]), sum(c["title"] in html for c in manifest["charts"]), 22)
    check("html", "no obvious undefined numeric placeholders", not re.search(r">\s*(?:undefined|NaN)\s*<", html), "undefined/NaN tag scan", "none")

    out = pd.DataFrame(checks)
    passed = int(out.passed.sum())
    total = int(len(out))
    payload = {
        "status": "passed" if passed == total else "failed",
        "passed": passed,
        "total": total,
        "browser_render_verification": "structural_only — packaged browser unavailable and controlled file navigation is blocked by browser URL policy",
        "checks": checks,
    }
    out.to_csv(RESULTS / "T473B_REPORT_VALIDATION_CHECKS.csv", index=False)
    (RESULTS / "T473B_REPORT_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"status": payload["status"], "passed": passed, "total": total, "browser_render_verification": payload["browser_render_verification"]}, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
