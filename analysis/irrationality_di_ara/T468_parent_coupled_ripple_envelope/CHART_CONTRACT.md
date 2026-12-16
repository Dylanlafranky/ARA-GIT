# T468 chart contract

**Surface:** one self-contained interactive HTML technical report built from the canonical Data Analytics artifact contract.

**Question:** Are the observed scour stages organized as parent-coupled distorted ripple shells, and does their stack form a tapered envelope?

**Takeaway policy:** Visuals show raw geometry before normalized or modelled summaries. Titles remain descriptive; interpretation sits in adjacent report text.

## Planned visuals

1. Raw parent-relative boundary overlays for representative early, middle, and late stages — line relationship chart.
2. All-stage shell silhouette (`+R` and `-R`) against log exposure — multi-series line chart.
3. Median radius and resolved shell area against exposure — normalized multi-series line chart.
4. Adjacent outward fraction by stage transition — bar chart with 0.5 reference described in text.
5. Angular shell histories — line chart by selected stage.
6. Stage-by-angle outward/inward increments — heatmap.
7. Constant-circle, order-two, and order-five shell errors — line chart by stage and model.
8. Parent anchoring and centre drift — line/scatter evidence.
9. Development-frozen envelope model predictions — multi-series line chart.
10. Holdout model RMSE — horizontal comparison bar.
11. Chronology-shuffle null distribution — histogram-style binned bar.
12. Directional-memory rotation null distribution — histogram-style binned bar.
13. Threshold sensitivity — line chart across 1, 2, and 5 mm.
14. Exact stage metrics and validation ledger — tables.

## Visual rules

- Use one blue root for observed shell geometry, orange for model comparison, and neutrals for controls; no green/red pass/fail encoding.
- Preserve metres, hours, degrees, and normalized fractions explicitly.
- Do not connect boundaries across missing sectors.
- Use log10 exposure for display only where the 5-minute-to-11-day range would otherwise compress early stages; calculations retain physical hours.
- Every chart has an adjacent paragraph explaining what is measured, what the shape says, and the source limitation.
- No chart can label separate experiments as repeated scans of one bed.

