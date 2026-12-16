# T475 report QA

Overall assessment: **Share with caveats** as a descriptive development application of the confirmed ARA history cut.

## Scientific calculation

- 56/56 independent arithmetic, input preservation and scope checks pass. Full path quantities were recomputed using direct weighted sums separately from the analysis implementation; maximum discrepancy is approximately 2.13e-14 mV.
- Primary coverage is fixed at 120 eligible states from 122 selected probes across six cells. All 7,320 selected waveform samples match the earlier calibration; no EIS, capacity, future-energy or other-cell source was opened.
- The three metrics, fixed-endpoint order controls, synthetic counterexamples, signed increments and actual observation gaps are retained. Cumulative excess is explicitly identified as nondecreasing by construction.
- During final review, the nonexistent first input change was made undefined rather than an accumulator's initialization zero. This corrects the output representation to the frozen change definition; no observed transition, waveform distance, summary or scientific conclusion changed.

## Visual and packaging checks

- Eleven figure groups: ten scientific SVG groups and one native categorical coverage chart. Ninety light/dark SVG exports are saved; detailed figures have six cell selections with common axes within each figure.
- Scientific PNG previews were inspected for complete/early response shapes, signed increments, S/D/excess, local windows/gaps, metric sensitivity and synthetic controls. An unnecessarily broad early-time axis was corrected to 0–10 s without changing data. Labels and numerical scales in these inspected figures are readable.
- The canonical report validator and portable packager pass. Exact artifact embedding and required enhanced/semantic reader roots pass structural verification.
- Automated browser verification is **not complete**: the packaged runner found no compatible headless-shell installation. An explicit attempt using the installed Edge executable failed its requested extraction-environment check. No browser was installed; final delivery uses the successful structural-only package.
- Consequently, whole-report browser interaction, source-dialog interaction, mobile, print and cross-browser behavior are not certified. This is a presentation limitation, not a failed numerical check. Individual SVG files remain available independently.
- The report's primary scientific table is a canonical Markdown table, preserving the actual Python provenance. The native coverage chart is backed by an actual SQLite count query over the unchanged eligibility CSV; no invented SQL is used for the scientific calculations.

## Claim checks

The report distinguishes sampled route length from physical energy/information content; mathematical accumulation from an arrow of Time; temporal organisation from causal memory; and response-history description from independent Connection/Time allocation or forecast benefit. Cell duration, observation count, probe input, voltage baseline, temperature and unresolved measurement noise remain visible limits.

No broad claim-status or framework-canon promotion was made. T475 is recorded in the master ledger as completed descriptive development geometry; Dylan's post-result interpretation is pending.
