# T476 report plan — written before new empirical results

Audience: technical scientific review, with a visual geometric reading path for Dylan. Delivery: one portable local HTML report with a Markdown methods/result companion required by the repository protocol. No hosted publication or council exchange.

The final report must distinguish preparation from completed empirical evidence. If acquisition fails, publish a clearly labelled preparation/access report; do not display synthetic curves as battery measurements or assign an empirical verdict to an unrun prediction.

## Intended reading path

1. **What this investigation establishes:** result and scope, or explicit unrun status. No inferred physical Time or Parent B identification.
2. **The same battery through two measured views:** continuing identity, complete 210-second response cut, and separately measured delivered energy. Explain units, cohort and temporal order before any quantitative interpretation.
3. **How the complete response changes:** actual signed waveforms and consecutive differences. Full-waveform lines with an early-pulse enlargement; a signed change matrix uses a centred common colour scale. A cell selector preserves individual identities.
4. **What the history geometry retains:** cumulative route, displacement and excess, followed by the fixed four-state window against actual elapsed time. The accumulated excess is descriptive and cannot by itself distinguish noise, damage or return.
5. **How the independently measured function evolves:** native Wh and corroborating Ah, separately labelled, with function-to-pulse timing. Describe the alignment and missing/excluded checks.
6. **Whether combining the views forecasts better:** future measured energy and forecasts for each of the three reserved cells; compare identical eligible origins. Error dot plots and exact tables use equal-cell macro RMSE in Wh. Separate the gain from adding function and the gain from adding history.
7. **What the controls and limited sample allow:** ordinary full-history rival, wrong-order history, five target shuffles, per-cell/early-late results, exact cell resampling and leave-one-cell-out sensitivity. Three cells cannot establish broad transfer.
8. **What remains unresolved:** geometry verdict, forecast verdict, source limitations, bridge/pivot record and the next missing relation. Dylan's interpretation remains pending until supplied.

## Visual contract

Scientific figures use Matplotlib and standalone SVG exports, following the existing battery-report workflow. Embed them in the canonical artifact report wrapper. This honours the scientific-figure/export requirement and preserves irregular numeric axes; the previous native report chart numeric-axis limitation is already recorded in the prior battery report. No new remote chart runtime.

Use blue/orange plus neutral references, with markers/line styles or direct labels so colour is not the only distinction. White background, readable labels, native units and explicit zero/reference lines. Line plots require a useful observed series; sparse series become exact tables or individual points. Missing data remain gaps or explicit exclusions. Do not interpolate a spherical object or Time phase that has not been measured.

The response and history plots use repeated time-series forms because they address different quantities at different time scales: seconds inside a pulse versus days between diagnostics. Error comparisons use point/bar forms; signed response changes use a matrix. Every figure receives an adjacent interpretation grounded in the actual result and a relevant limitation.

Save the canonical input as `results/artifact.json`, then use the build-report portable packager. Preserve its validation receipt. If browser QA is unavailable, state that limitation and inspect scientific figure exports separately without claiming a full browser pass.

## Evidence dependencies

No result paragraphs or empirical figures can be completed until source integrity, development extraction, transfer freeze, forecasting and validation have succeeded. The independent arithmetic validator is separately written by the same agent, not independent investigator replication. Source attribution comes from SOURCE_RIGHTS.md.
