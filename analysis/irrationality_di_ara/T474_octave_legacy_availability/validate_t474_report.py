"""Structural and evidentiary audit of the delivered T474 portable report."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
ARTIFACT = RESULTS / "artifact.json"
HTML = RESULTS / "T474_OCTAVE_LEGACY_AVAILABILITY_REPORT.html"


def main() -> None:
    artifact = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    result = json.loads((RESULTS / "T474_RESULT.json").read_text(encoding="utf-8"))
    validation = json.loads((RESULTS / "T474_VALIDATION.json").read_text(encoding="utf-8"))
    html = HTML.read_text(encoding="utf-8")
    manifest = artifact["manifest"]
    datasets = artifact["snapshot"]["datasets"]
    checks: list[dict] = []

    def check(group, name, passed, observed, expected, note=""):
        checks.append({
            "group": group,
            "check": name,
            "passed": bool(passed),
            "observed": str(observed),
            "expected": str(expected),
            "note": note,
        })

    check(
        "artifact", "report surface and title are declared",
        artifact.get("surface") == "report"
        and manifest.get("surface") == "report"
        and "T474" in manifest.get("title", ""),
        manifest.get("title"), "T474 report",
    )
    check("artifact", "chart contract is fully represented", len(manifest["charts"]) == 18, len(manifest["charts"]), 18)
    check("artifact", "seven audit tables are present", len(manifest["tables"]) == 7, len(manifest["tables"]), 7)
    check("artifact", "all datasets satisfy the portable row limit", max(map(len, datasets.values())) <= 2000, max(map(len, datasets.values())), "<=2000")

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
    check("artifact", "all chart/table fields exist", widget_ok, issues, [])

    chart_ids = {x["id"] for x in manifest["charts"]}
    table_ids = {x["id"] for x in manifest["tables"]}
    refs_ok = all(
        (block.get("type") != "chart" or block.get("chartId") in chart_ids)
        and (block.get("type") != "table" or block.get("tableId") in table_ids)
        for block in manifest["blocks"]
    )
    check("artifact", "all blocks reference declared widgets", refs_ok, len(manifest["blocks"]), "valid references")
    source_ok = all(s.get("query", {}).get("executed_at") and s.get("query", {}).get("tables_used") for s in manifest["sources"])
    check("provenance", "all sources include execution metadata", source_ok, len(manifest["sources"]), "all")

    narrative = "\n".join(block.get("body", "") for block in manifest["blocks"] if block.get("type") == "markdown")
    whole_text = json.dumps(artifact)
    required_numbers = ["0.25", "g=1", "0.546", "0.547", "0.354", "0.493"]
    check("narrative", "headline numbers are present", all(x in narrative for x in required_numbers), required_numbers, "all present")
    check(
        "narrative", "central negative result is explicit",
        "does not validate the proposed `2:1` octave ratio" in narrative
        and "inherited-availability predictor" in narrative,
        "negative theory result", "explicit",
    )
    boundary_terms = ["not an independent sensor", "future external fuel program", "does not isolate an internal Time equation"]
    check("narrative", "measurement and causal boundaries are explicit", all(term in whole_text for term in boundary_terms), boundary_terms, "all present")
    check(
        "narrative", "shape is interpreted separately from the frozen gate",
        "shape correlation" in narrative and "amplitude" in narrative and "schedule" in narrative,
        "geometry-first interpretation", "present",
    )

    check("validation", "independent result validation passed", validation["status"] == "passed" and validation["passed"] == 26, [validation["status"], validation["passed"]], ["passed", 26])
    check("validation", "report states the independent check count", "26/26" in whole_text, "26/26", "present")
    check("result", "report disposition agrees with result file", result["status"] == "not_supported_in_this_construction", result["status"], "not_supported_in_this_construction")

    check("html", "portable HTML exists and is substantial", HTML.exists() and HTML.stat().st_size > 750_000, HTML.stat().st_size if HTML.exists() else 0, ">750,000 bytes")
    check("html", "portable HTML has no external script or stylesheet", not re.search(r"<(script|link)[^>]+(?:src|href)=['\"]https?://", html, flags=re.I), "dependency scan", "none")
    check("html", "all chart titles appear in HTML", all(c["title"] in html for c in manifest["charts"]), sum(c["title"] in html for c in manifest["charts"]), 18)
    check("html", "no obvious undefined numeric placeholders", not re.search(r">\s*(?:undefined|NaN)\s*<", html), "undefined/NaN scan", "none")

    passed = sum(c["passed"] for c in checks)
    payload = {
        "status": "passed" if passed == len(checks) else "failed",
        "passed": passed,
        "total": len(checks),
        "browser_render_verification": "structural_only — packaged Chromium headless-shell was unavailable",
        "checks": checks,
    }
    (RESULTS / "T474_REPORT_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    import csv
    with (RESULTS / "T474_REPORT_VALIDATION_CHECKS.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(checks[0]))
        writer.writeheader()
        writer.writerows(checks)
    print(json.dumps({k: payload[k] for k in ("status", "passed", "total", "browser_render_verification")}, indent=2))
    if passed != len(checks):
        for item in checks:
            if not item["passed"]:
                print(json.dumps(item, indent=2))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
