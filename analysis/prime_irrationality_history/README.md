# T477 — prime child history

**Orientation:** parent context above retained child q; prime-event order; x_P reused→open support, x_R low→unresolved history residual. No physical Time assignment.

Open [the interactive report](report.html). Follow a fixed gate through its native circle and compare intact order with the preselected shuffle. The [3D reference star chart](../../Mapping/identity_star_charts/prime_star_chart.html) remains a separate schematic atlas.

The primary shuffled-order comparison is SUPPORTED on the opened PN39 sequence. This is not a blind next-prime prediction. Persistence remains a strong rival, especially when the later path lies outside training coverage. Dylan's interpretation of the completed result is pending.

## Reproduce

Python dependencies: NumPy 2.3.5, pandas, Pillow, matplotlib (matplotlib only for presentation). Match the NumPy version for reproducible neighbour tie handling. The source and T348 module are already repository files; no data network access is required.

1. `python analyze_history.py` verifies pre-run fingerprints, calibrates the inherited instrument, then reproduces all scientific outputs.
2. `python validate_results.py` independently reconstructs support slopes, closure curves and benchmark arithmetic.
3. `python build_report.py` builds the standalone HTML and scientific SVGs. It does not rerun the analysis.

Do not rerun `--freeze`: the existing `freeze_manifest.json` is the preserved pre-run record. Task files are uncommitted against the recorded baseline commit.

On this workstation, Matplotlib 3.11.1 and its presentation dependencies were installed in the isolated folder `F:/SystemFormulaFolder/.ara_report_tools`; the scientific analysis used the original bundled runtime and its frozen NumPy version. For local presentation rebuilding, prepend that tools directory to `sys.path` and run `build_report.py`. No system Python installation was changed. `requirements.txt` names the portable dependencies.

`results/all_closure_histories.npz` contains `values[row, coordinate, lag]`, coordinates 0=rho and 1=miss. Look up each row in `closure_index.json`. 256-event records use 64 lags, padded to 128 with NaN only in the unused archive tail. Control 0 is intact; controls 1–99 are the stored shared permutations. JSON score files contain no non-finite values.

All measurements, individual native paths, assessment predictions, 99 control permutations, calibration and arithmetic checks are preserved. See `POST_TEST_RECORD.md` for the full Bridge Map, Pivot Log, separate geometry/benchmark verdicts and claim boundary.
