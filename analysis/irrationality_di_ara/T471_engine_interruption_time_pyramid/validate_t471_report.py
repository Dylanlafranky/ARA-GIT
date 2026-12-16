"""Static audit of the canonical T471 report artifact and portable HTML."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
ARTIFACT = RESULTS / "artifact.json"
HTML = RESULTS / "T471_ENGINE_INTERRUPTION_TIME_PYRAMID_REPORT.html"


def main() -> None:
    artifact = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    manifest = artifact["manifest"]
    datasets = artifact["snapshot"]["datasets"]
    charts = manifest["charts"]
    tables = manifest["tables"]
    cards = manifest["cards"]
    blocks = manifest["blocks"]
    html = HTML.read_text(encoding="utf-8")

    checks = {
        "surface_is_report": artifact.get("surface") == "report",
        "twenty_charts": len(charts) == 20,
        "six_tables": len(tables) == 6,
        "eight_metric_cards": len(cards) == 8,
        "forty_one_manifest_blocks": len(blocks) == 41,
        "all_chart_datasets_exist": all(item["dataset"] in datasets for item in charts),
        "all_table_datasets_exist": all(item["dataset"] in datasets for item in tables),
        "all_card_datasets_exist": all(item["dataset"] in datasets for item in cards),
        "all_charts_referenced": {item["id"] for item in charts} <= {block.get("chartId") for block in blocks},
        "all_tables_referenced": {item["id"] for item in tables} <= {block.get("tableId") for block in blocks},
        "every_chart_has_explanatory_subtitle": all(len(item.get("subtitle", "")) >= 40 for item in charts),
        "source_ids_resolve": all(item.get("sourceId") in {source["id"] for source in manifest["sources"]} for item in [*charts, *tables, *cards]),
        "portable_html_exists": HTML.exists() and HTML.stat().st_size > 500_000,
        "portable_html_contains_title": manifest["title"] in html,
        "portable_html_contains_report_payload": "T471" in html and "Engine Interruption" in html,
        "no_machine_absolute_paths_in_sources": all("F:\\" not in json.dumps(source) and "C:\\" not in json.dumps(source) for source in manifest["sources"]),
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
            "browser_note": "Automated file:// visual inspection was blocked by the in-app browser URL policy; no workaround was attempted.",
        },
    }
    (RESULTS / "T471_REPORT_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
