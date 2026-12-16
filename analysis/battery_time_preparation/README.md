# Battery terminal-probe measurement calibration

Open **[report.html](report.html)** for the full visual report. It is self-contained and can be opened locally without an internet connection. Each detailed figure has its own cell controls; select the same cell in neighbouring figures when comparing them. The [Markdown companion](BATTERY_CALIBRATION_REPORT.md) contains the narrative and exact cohort table.

This is the first measurement stage approved by Dylan on 6 September 2026. It is descriptive development work, not an ARA Time estimator or a held-out forecast. Charging/discharging remain observed terminal-current directions; Connection/Time roles are unresolved.

## Evidence and scope

- Source: Luh and Blank, version 2 result data, [DOI 10.35097/1969](https://doi.org/10.35097/1969); [methods paper](https://www.nature.com/articles/s41597-024-03831-x).
- Six physical cells: P050–P052, replicas 1 and 2. All selected from configuration metadata before opening responses.
- 247 selected diagnostic episodes; 180 eligible, 67 excluded by the frozen temperature rule; 10,980 retained samples.
- Primary ascending stage: 120 eligible episodes. Secondary descending stage: 60. These are repeated measurements of six cells, not 180 independent specimens.
- Only six pulse members were opened from the archive. Other cells, EIS and delivered-energy/capacity outcome records remain unexamined in this study.

The [measurement card](BATTERY_TIME_MEASUREMENT_CARD_2026-09-06.md) preserves the intended cut. The [execution specification](EXECUTION_SPEC_2026-09-06.md) was written before opening measurement rows and has not been retrospectively rewritten.

## Reproduction

Python 3.12 was used for analysis with pandas, NumPy and openpyxl. Scientific plots use Matplotlib 3.11.1; plot dependencies were installed only in the repository's `.codex_tmp/battery_plot_deps` folder. They are not needed to read the finished report.

Run from this directory with a Python environment containing those packages:

```powershell
python fetch_sources.py
python inspect_source.py
python analyze_calibration.py
python validate_calibration.py
python build_report.py
```

`fetch_sources.py` verifies the three pinned source-file hashes and downloads a missing input only from the public RADAR record. It does not open additional measurement members. The plot builder also requires Matplotlib's ordinary dependencies. For the temporary plotting installation used here, set `PYTHONPATH` to the repository's `.codex_tmp/battery_plot_deps` directory and `MPLCONFIGDIR` to `.codex_tmp/battery_mpl_config` before running the builder.

The final packaging step uses the installed Data Analytics plugin's `skills/build-report/scripts/deliver_portable_artifact.mjs`:

```powershell
node path/to/deliver_portable_artifact.mjs --input results/artifact.json --output report.html
```

The canonical artifact retains the narrative, source metadata and bounded datasets. Most figures use scientific SVGs in its supported HTML blocks after native plotting failed visual checks; the categorical eligibility chart uses the native renderer. This preserves actual numeric time spacing and makes all six detailed cell views available. No measurements were altered for presentation.

## Audit files

- `results/source_manifest.json`: source/archive/member and execution-specification hashes.
- `results/episode_metrics.csv`: all eligible episode metrics in native units and the display-only ratio coordinate.
- `results/selected_pulse_traces.csv`: full retained sequences, with raw I/V and nominal time.
- `results/quality_ledger.csv`: every selected episode and exclusion reason.
- `results/stage_pairs.csv`: chronological matched-stage pairs and delays.
- `results/cell_summary.csv`: per-cell coverage and endpoint response.
- `results/validation.json`: 13 independent arithmetic/scope checks; source-field disagreement is disclosed rather than treated as a successful reference calibration.
- `results/figure_rendering.json` and `results/REPORT_QA.md`: rendering fallback and final visual checks.
- `figures/`: individual SVGs in light and dark appearances, usable independently of the report.

The 100 ms comparison was added after observing the mismatch in the source field labelled 1 s. It is a source audit, not a predeclared hypothesis success. The independently calculated 1 s metric was retained. No framework canon, claim status or prediction ledger was promoted by this study.
