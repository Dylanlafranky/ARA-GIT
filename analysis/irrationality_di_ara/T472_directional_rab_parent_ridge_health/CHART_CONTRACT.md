# T472 chart contract

Primary surface: self-contained technical HTML from canonical `artifact.json`.

| ID | Question | Grain | Family | Required fields | Boundary |
|---|---|---|---|---|---|
| address | What is parent, A, B and missing function? | relation | table | ARA role, physical channel, limitation | measurement address |
| raw_example | What do the source children do? | sample | line | time, CO2, O2, temperatures, command | source-standardised |
| derived_example | How are A, B and parent displacement related? | sample | line | time, A_C, B_M, D_parent | 0–2 relative coordinates |
| directional_example | When does each conversion direction accumulate? | sample | line | time, R_A_to_B, R_B_to_A, G_AB | causal trailing history |
| median_onset | Does the shape recur? | aligned sample | line | time, median A/B/parent/beta | holdout event median |
| phase_plane | Does the event trace an opening/reclosure path? | phase | line | A_C, B_M, stage | descriptive geometry |
| crossing | Where are A=B crossings relative to exact landmarks? | crossing | histogram/bar | relative time, stage | no universal gate |
| ridge_beta | At equal A/B, does direction relate to later parent loss? | sample | scatter | beta, future parent change, trajectory | descriptive band plus correlation |
| lead | Does the child move before parent displacement? | event | distribution/bar | child time, parent time, lead | source-specific threshold |
| forecast | Does directed history beat gross exchange? | model/horizon | line/bar | horizon, RMSE, model | untouched trajectories |
| improvement | How uncertain is the directional gain? | bootstrap | histogram | paired RMSE change | trajectory-clustered |
| reversal | Does reversal swap conversion direction? | event | scatter | beta forward, beta reverse | algebraic chronology check |
| shift_null | Is gain tied to correct alignment? | shift | histogram | null gain, observed gain | alignment, not causality |
| pseudo | Do matched non-events show the same exchange burst? | aligned sample | line | time, G_AB, kind | control-state matching |
| validation | Were definitions and saved outputs independently checked? | check | table | observed, expected, pass | audit only |

All titles remain neutral descriptions. Interpretive claims sit in adjacent report text.
