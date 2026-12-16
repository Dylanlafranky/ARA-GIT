# T475 — Battery ARA response-history application

Open **[report.html](report.html)** for the visual report. The [Markdown companion](BATTERY_ARA_HISTORY_REPORT.md) carries the narrative and exact per-cell table; [POST_TEST_RECORD.md](POST_TEST_RECORD.md) records the relational bridge, fidelity, separate verdicts and pivot log.

This is the first confirmed ARA history layer after the [terminal calibration](../battery_time_preparation/report.html). It applies the T470-lineage historical path-minus-displacement instrument to complete response waveforms from six previously opened development cells. It is not a complete Connection/Time allocation or a future-function forecast.

## Reproduce

Python needs NumPy and pandas. The report additionally uses Matplotlib; the existing project-local plotting dependencies are in `.codex_tmp/battery_plot_deps` at the repository root.

```powershell
python analyze_history.py
python validate_history.py
python build_report.py
node path/to/data-analytics/skills/build-report/scripts/deliver_portable_artifact.mjs --input results/artifact.json --output report.html
```

Set `PYTHONPATH` to the existing plotting dependency directory and `MPLCONFIGDIR` to the existing project-local Matplotlib cache when using the bundled Python runtime. No new download or installation is required by this study.

The analysis reads only the first calibration's saved CSV/JSON files. It never opens raw archive members, EIS, capacity or future energy outcomes. `results/source_manifest.json` identifies and hashes the exact inputs, script and approved specification.

## Contents

- `ARA_RESPONSE_HISTORY_CUT_CARD_2026-09-09.md`: original proposal preserved.
- `EXECUTION_SPEC_2026-09-09.md`: Dylan's confirmation and fixed execution choices, recorded before calculations.
- `results/history_metrics.csv`: 120 check-up states, signed/context measures and all declared history metrics.
- `results/waveform_states.csv`: all 7,320 sample values, weighted coordinates and signed increments.
- `results/metric_weights.csv`: source nominal times and the fixed metric weights.
- `results/cell_summary.csv`: six cell summaries and metric sensitivities.
- `results/order_reference.csv`: 2,000 fixed-endpoint order draws per cell.
- `results/primary_quality_ledger.csv`: all 122 selected primary episodes, including the two inherited exclusions.
- `results/synthetic_examples.csv`: illustrative straight, return and noise-only paths in arbitrary units.
- `results/validation.json`: independent arithmetic and scope verification.
- `results/artifact.json`: canonical portable report input.
- `figures/`: standalone scientific SVG exports; PNGs marked `qa` are inspection previews.

The report uses independent cell selectors within each detailed figure; select the same cell in neighboring figures when comparing them. Baselines, signed direction, sample counts and calendar gaps remain essential to interpreting the unsigned historical excess.
