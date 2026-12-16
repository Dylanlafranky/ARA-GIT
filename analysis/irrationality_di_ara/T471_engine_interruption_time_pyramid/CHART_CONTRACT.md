# T471 chart contract

Primary surface: self-contained technical HTML report generated from canonical `artifact.json`.

Raw and standardized-source data precede all ARA coordinates. Every visual states its relational scale and whether units are physical, standardized, residual, relative, display or inferred.

| ID | Question | Grain | Chart | Required encodings | Claim boundary |
|---|---|---|---|---|---|
| architecture | What is input, child, parent and missing? | relation | compact table/flow | physical role, source channel, ARA role | measurement address only |
| source_profile | Is event coverage adequate and separated? | trajectory | bar/table | split, rows, events, duration | repeated events are clustered |
| raw_examples | What actually happens around individual cutoffs? | 0.1 s sample | faceted line | raw standardized channels, exact onset/release | no hidden coordinate |
| controls_examples | Did speed/load/lambda/ignition also change? | 0.1 s sample | faceted line | control input series | confounding visible |
| median_onset | What is the median child shape around onset? | event-aligned sample | highlighted line + IQR | CO2, O2, gas channels | onset only |
| median_release | What is the median recovery shape after restoration? | event-aligned sample | highlighted line + IQR | gas and thermal channels | release only |
| latency | In what order do children respond? | event/channel | dot + interval | median latency, clustered interval | detection rule dependent |
| normal_residuals | What remains after operating controls? | event-aligned sample | line + IQR | causal residual z by channel | reference model, not causal proof |
| ara_threads | How do fuel, fast and slow threads open and reclose? | event phase | line + IQR | F_A, C_fast, C_slow, C_A, T_B | triangle/crossings unscored |
| ara_plane | What chronological path is traced? | event phase | phase-plane line | C_fast x, C_slow y, phase marker | descriptive path |
| history | Does path excess remain after current-state recovery? | event sample | line + distribution | C_A, R_AB, onset/release | R_AB separate from state |
| reconstruction | Can children recover cutoff state on holdout trajectories? | model | bar/table | AP, ROC AUC, balanced accuracy | detection, not forecast |
| forecast | Can past state foresee cutoff within 1 s? | model | bar/table | AP vs prevalence | prospective only |
| shift_null | Is reconstruction tied to the correct event order? | shift | histogram | shifted score, observed marker | empirical null |
| closure | How often does the subsystem reclose and what history remains? | event | scatter/distribution | recovery error x, final R_AB y | no death claim |
| liu_raw | Does a physical air leak propagate through another branch? | 0.05 s sample | faceted line | leak-minus-nominal channels | alternate branch transfer |
| epa_crosswalk | Where do fuel, oil, torque and temperatures sit physically? | steady-state point | scatter/table | physical units and roles | no event timing |

Palette roots:

- fuel/support: blue;
- fast combustion children: orange;
- slow thermal memory: gold;
- measured Connection/coherence: olive;
- inferred Time complement: purple;
- historical `R_AB`: charcoal/teal;
- onset/release references: dark neutral with distinct line styles.

Color is redundant with labels, marker fill and line style. The three-thread plot is never scored for triangles.

