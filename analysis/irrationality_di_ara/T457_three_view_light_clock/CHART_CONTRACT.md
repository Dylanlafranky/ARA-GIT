# T457 chart contract

The report is geometry-first. Every chart states whether it is exact calibration or synthetic extension; no chart title uses a pass/fail verdict.

| ID | Question | Chart | X | Y | Series / encoding | Evidence boundary |
|---|---|---|---|---|---|---|
| `half_tick` | How long is each retained child for each perception? | bar | perception | half-traversal duration | one bar per perception | exact calibration |
| `ara_allocation` | How do observer cuts move across the 0–2 diameter? | stacked bar | perception | ARA share | shared parent vs opposed child | exact calibration; speeds deliberately selected |
| `branch_vectors` | Where do child A and B sit on the unit-speed circle? | scatter | shared/parallel fraction | signed transverse fraction | perception + branch | exact calibration |
| `angle_curve` | How does branch angle map to the ARA coordinate? | scatter | beta | branch angle | dense theorem curve + three landmarks | exact calibration |
| `event_paths` | How do the same bounces look spatially to the three views? | line | horizontal displacement | mirror-normal position | perception | exact calibration |
| `event_times` | How do the same event indices accumulate coordinate time? | line | reflection-event index | elapsed coordinate time | perception | exact calibration |
| `parent_ticks` | Is the parent tick formed only after pairing the children? | line | parent tick index | elapsed coordinate time | perception | exact calibration |
| `dynamic_relations` | What does the three-relation candidate time wave look like? | line | half-traversal index | signed rapidity | clock–observer 1, clock–observer 2, observer 1–observer 2 | synthetic extension |
| `dynamic_ara_o1` | How does the first observer cut traverse one ARA diameter? | stacked area | half-traversal index | ARA share | shared parent vs opposed child | synthetic extension |
| `dynamic_ara_o2` | How does the second observer cut traverse one ARA diameter? | stacked area | half-traversal index | ARA share | shared parent vs opposed child | synthetic extension |
| `relation_plane` | What geometry is visible when both observer cuts are retained? | scatter | Observer 1 parent share | Observer 2 parent share | macro-cycle | synthetic extension; not called a Di-ARA by itself |
| `elapsed_dynamic` | How do proper and observer times separate through the dynamic relation? | line | proper half-traversal index | elapsed time | clock, observer 1, observer 2 | synthetic extension |
| `reconstruction` | Does Information³ reconstruct the third event history? | scatter | direct Observer 2 coordinate | reconstructed coordinate | time-like and space-like coordinates | exact calculation |
| `control_errors` | Which information is required for dynamic prediction? | bar | control | gamma prediction MAE | one bar per control | synthetic diagnostic |
| `prediction_parity` | How does live closure differ from destroyed lineage? | scatter | actual Observer 2 gamma | predicted Observer 2 gamma | live, shuffled, wrong lineage, unsigned orientation | synthetic diagnostic |

## Design rules

- Axes carry units or explicitly say dimensionless.
- Exact and synthetic sections use adjacent plain-language explanation.
- ARA axes use the canonical 0–2 scale; ridge 1 is named in text even when the portable chart cannot render a reference line.
- Blue and orange distinguish the two ARA shares. Green/purple identify relational views. Controls use restrained categorical colors.
- The report includes at least one bar, stacked composition, scatter, and line family so the visual grammar matches the question rather than repeating one chart style.
- All source rows are embedded in the portable artifact; the generated HTML must remain saveable and viewable offline.

