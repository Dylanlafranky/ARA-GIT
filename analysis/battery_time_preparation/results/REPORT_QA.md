# Report QA — 6 September 2026

## Numerical and source checks

The independent validation file reports 13/13 checks passed. This is a pass for arithmetic and scope checks, not for an ARA hypothesis. The source field labelled 1 s fails the predefined raw-1-s comparison, and that failure is retained prominently. All three acquired input files pass the saved SHA-256 hashes through `fetch_sources.py`.

## Visual correction record

The initial canonical native renderer passed structural validation but failed visual scientific checks: its line plots spaced unequal numeric times categorically, its report did not expose the intended partial cell filter, and its box plots did not form one distribution per category. The initial report was not delivered.

The final canonical report retains all 19 planned figure groups. Eighteen use standard Matplotlib SVGs embedded in supported HTML blocks, with continuous numeric axes, per-figure cell choices, no smoothing and shared axes within each set of cell choices. The eligibility count chart remains native and has two distinct stacked values. Full raw/derived records remain in the supporting CSVs; only the bounded native table/card/chart datasets are duplicated in the portable artifact.

The figure export folder contains light and dark SVG versions. The embedded vectors use system-appearance colours without duplicating geometry. Direction arrows and staggered return-time labels preserve the phase portrait's chronology. Box plots also show every observation. This is a presentation correction; no measurement selection, analysis definition or reported number changed.

## Browser checks

The final report was opened in the Codex in-app browser using a read-only local HTTP server. The complete report narrative, 18 embedded scientific-figure frames, native eligibility chart, cohort table and metric cards loaded. Accessibility inspection exposed all figure titles, numerical axes and cell radio controls. Representative screenshots inspected pulse timing, centered voltage, phase-portrait direction, diagnostic temperature and eligibility counts. A cell change from P050_1 to P052_2 in the centered-voltage figure updated the checked control, cell label and response geometry while retaining common axes. The native chart's source menu and data-source dialog opened. Source metadata was corrected to exact opened CSV member names so the SQL-oriented reader would not infer table names from Python import statements. No browser errors were reported by the inspected error log.

The packaged structural/schema checks pass. The bundled automatic Chromium verifier was unavailable; an installed Edge attempt did not return its extraction probe. Browser inspection therefore supplements structural verification rather than constituting a full automated browser pass. Visual inspection used the current desktop viewport and dark system appearance. Narrow/mobile layouts, light-mode browser rendering, printing and other browsers are not certified. Some embedded figures have a small internal scrollbar in this reader; individual SVG exports provide an unrestricted view.

## Scope conclusion

Measurement calibration complete. Geometry is descriptive. Connection/Time assignment and the executable prediction rule remain unresolved. No future delivered-energy outcome, held-out-cell response, new scientific claim status or framework-canon change was used to obtain this result.
