# T476 — battery ARA history and independent function

**Registered; empirical execution pending source access.** The approved comparison is preserved in [FROZEN_PROTOCOL_T476.md](FROZEN_PROTOCOL_T476.md). Eight synthetic instrument checks pass. No new empirical forecast has been made, and the separate function archive has not been acquired.

The [preparation report](report.html) explains the confirmed cut, forecast timing, comparisons and current access limitation. It is not a result report. See [ACCESS_LOG.md](ACCESS_LOG.md) and [SOURCE_RIGHTS.md](SOURCE_RIGHTS.md).

## Files and execution order

1. `fetch_source.py`: download and verify the public full-discharge archive against the published size/MD5, and record SHA-256. Run this integrity check even when the archive is obtained through a browser.
2. `extract.py --stage development`: open only the six development cells, preserving quality and matching ledgers. Stop on source/schema defects and document corrections before transfer.
3. `forecast.py --synthetic-only`: constructed-array checks, already run successfully. These are not battery evidence.
4. `extract.py --stage transfer`: verify the frozen scientific-file hashes before extracting the three reserved cells. Requires saved development extraction.
5. `forecast.py`: causal per-origin comparisons; no future development targets or transfer outcomes in fitting.
6. `validate.py`: separately written arithmetic/source/causality checks after predictions exist. This is same-investigator validation.

The scientific scripts require Python, NumPy and pandas. `build_preparation_report.py` additionally uses Matplotlib; it builds only the unrun preparation artifact. A completed empirical report still requires the actual results and validated interpretation, following REPORT_PLAN.md. No end-to-end real-data run is claimed.

`PROTOCOL_FREEZE.json` and `CODE_FREEZE.json` record the original pre-acquisition hashes. The transport integrity addition is documented in PRE_EXECUTION_NOTES.md; it did not alter those scientific files.

## Source credit

Luh, Matthias; Blank, Thomas (2024), *Comprehensive battery aging dataset: capacity and impedance fade measurements of a lithium-ion NMC/C-SiO cell [dataset – version 2: result data]*, KIT, [DOI 10.35097/1969](https://doi.org/10.35097/1969), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our selections, transformations, figures and ARA interpretations are our changes; neither the authors nor KIT endorse them. Retain supplied notices with source redistribution. Full attribution and warranty context are in SOURCE_RIGHTS.md.
