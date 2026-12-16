# T458 chart contract

The report is geometry-first and graph-heavy. Raw physical units precede ARA display coordinates. No chart title uses a pass/fail verdict.

| ID | Question | Chart | X | Y | Series / encoding | Evidence boundary |
|---|---|---|---|---|---|---|
| `raw_light_curves` | What was actually recorded? | line/scatter | MHJD | relative magnitude | image A–D | real observations; magnitude axis direction explained |
| `sampling_cadence` | Where are observations and seasonal gaps? | scatter | MHJD | image branch | development vs holdout | real observation schedule |
| `season_counts` | Is evidence distributed across time? | bar | season | epoch count | development vs holdout | real observations |
| `raw_zoom` | Can one common fluctuation be seen before alignment? | line/scatter | MHJD | centred brightness proxy | A–D | real observations; frozen automatically selected high-variation holdout window |
| `lag_scan_A` | Where does A align best with B? | line | trial delay (days) | development dispersion | live curve + minimum | development only |
| `lag_scan_C` | Where does C align best with B? | line | trial delay (days) | development dispersion | live curve + minimum | development only |
| `lag_scan_D` | Where does D align best with B? | line | trial delay (days) | development dispersion | live curve + minimum | development only |
| `lag_robustness` | Do development seasons agree? | scatter | omitted season | recovered delay | branch A/C/D | leave-one-season-out, not formal CI |
| `delay_comparison` | How close is the blind simple estimator to established science? | grouped bar | branch | delay relative to B | T458 vs published | published values used after fitting only |
| `holdout_unaligned` | What does the unseen period look like without timing correction? | line/scatter | observed MHJD | centred magnitude | A–D | untouched holdout observations |
| `holdout_aligned` | Does one learned delay align unseen fluctuations? | line/scatter | shared-source MHJD | centred magnitude | A–D | frozen delay; vertical nuisance offsets only |
| `holdout_branch_scores` | Which branches transfer? | bar | branch | weighted correlation / dispersion | aligned vs zero-lag | holdout only |
| `control_scores` | Is chronology/sign information doing work? | grouped bar | control | holdout dispersion | branch A/C/D | holdout diagnostics |
| `common_and_residual` | What remains after the shared fluctuation is removed? | line | shared-source time | magnitude departure | common source + residual RMS | derived from frozen alignment |
| `coherence_history` | Does shared Light coherence vary through time? | line | shared-source time | correlation / residual RMS | `L_aB` and `Γ_bA` | independently computed rolling histories |
| `candidate_di_ara` | What lower Light–Connection geometry is exposed? | scatter/path | shared coherence 0–2 | residual activity 0–2 | chronology colour or segment | independently normalised; not forced closure |
| `branch_arrivals` | Where does one source feature arrive in each child? | timeline/scatter | observed MHJD | branch | matched feature identity | descriptive event lineage |
| `time_child_ara` | Where do branch delays sit on the local 0–2 child scale? | bar | branch | `x_T` | delay sign in label | relative within this lens only |
| `four_node_crosswalk` | Which proposed nodes are observed, derived or external? | table | node | measurement/status | evidence level | identity audit |
| `physical_bridge` | How do delay, distance and Fermat difference connect? | scatter/bar | branch | raw/derived quantity | delay and `Δφ` | post-hoc bridge; `DΔt` is external |

## Design rules

- Every axis has units or explicitly says dimensionless.
- Development and holdout are visually distinct.
- Raw magnitudes are accompanied by a plain-language note that lower astronomical magnitude means brighter light.
- ARA axes use 0–2 and name ridge 1, but no line is called universal merely because it approaches 0.5, 1 or 1.5.
- The report explicitly labels observed, derived, external and unresolved quantities.
- Source rows used by each chart are embedded in the portable artifact; the HTML must remain saveable and work offline.
- Geometry, shapes and branch-level differences are described even if a frozen diagnostic gate is missed.

