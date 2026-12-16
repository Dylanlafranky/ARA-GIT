"""Static audit of the canonical T472 report artifact and portable HTML."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
ARTIFACT = RESULTS / "artifact.json"
HTML = RESULTS / "T472_DIRECTIONAL_RAB_PARENT_RIDGE_REPORT.html"


def main() -> None:
    artifact = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    manifest = artifact["manifest"]
    datasets = artifact["snapshot"]["datasets"]
    charts = manifest["charts"]
    tables = manifest["tables"]
    cards = manifest["cards"]
    blocks = manifest["blocks"]
    sources = manifest["sources"]
    html = HTML.read_text(encoding="utf-8")

    source_ids = {source["id"] for source in sources}
    chart_ids = {chart["id"] for chart in charts}
    table_ids = {table["id"] for table in tables}
    block_chart_ids = {block.get("chartId") for block in blocks}
    block_table_ids = {block.get("tableId") for block in blocks}
    narrative = " ".join(block.get("body", "") for block in blocks)

    field_checks = []
    for chart in charts:
        rows = datasets[chart["dataset"]]
        fields = {key for row in rows for key in row}
        required = {encoding["field"] for encoding in chart["encodings"].values()}
        field_checks.append(bool(rows) and required <= fields)

    checks = {
        "surface_is_report": artifact.get("surface") == "report",
        "nineteen_charts": len(charts) == 19,
        "five_tables": len(tables) == 5,
        "eight_metric_cards": len(cards) == 8,
        "thirty_nine_manifest_blocks": len(blocks) == 39,
        "all_chart_datasets_exist": all(item["dataset"] in datasets for item in charts),
        "all_table_datasets_exist": all(item["dataset"] in datasets for item in tables),
        "all_card_datasets_exist": all(item["dataset"] in datasets for item in cards),
        "chart_encoding_fields_exist": all(field_checks),
        "all_charts_referenced_once_or_more": chart_ids <= block_chart_ids,
        "all_tables_referenced_once_or_more": table_ids <= block_table_ids,
        "every_chart_has_explanatory_subtitle": all(len(item.get("subtitle", "")) >= 40 for item in charts),
        "source_ids_resolve": all(item.get("sourceId") in source_ids for item in [*charts, *tables, *cards]),
        "portable_html_exists": HTML.exists() and HTML.stat().st_size > 500_000,
        "portable_html_contains_title": manifest["title"] in html,
        "portable_html_contains_payload_terms": "T472" in html and "Directional RAB" in html and "ridge-local" in html,
        "no_machine_absolute_paths_in_sources": all("F:\\" not in json.dumps(source) and "C:\\" not in json.dumps(source) for source in sources),
        "claim_boundary_visible": "whole-engine health" in narrative and "general directional-warning claim" in narrative,
    }
    passed = sum(checks.values())
    payload = {
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed,
        "total": len(checks),
        "checks": checks,
        "packager": {
            "validation": "passed",
            "package": "passed",
            "verification": "structural_only",
            "browser_note": "The portable packager found no installed Chromium headless shell, and automated file:// inspection was blocked by the in-app browser URL policy. No workaround was attempted.",
        },
    }
    (RESULTS / "T472_REPORT_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
