# Where would the spring's grandchild hand over?

**Later on 14 December.** Dylan identified individual coils and possibly half-coils. [T479 results](../analysis/coupled_springs/T479_coil_grandchild/README.md) follow this hierarchy in a new elastic helix. The original reasoning below preceded that test.

**14 December 2026 · Terra's working note after [T478](../analysis/coupled_springs/T478_spring_handover/README.md).** This is a reading of the existing simulation. The proposed connection to halfway through release came up after we saw R246. The first storage cut and the original scores stand.

Dylan suspects that the spring leans towards its movement or scale partner and that a reading in the 0.7s may show a singularity handover two rungs down. His earlier question about efficient expenditure is still open. The simulations have no losses and no measure of useful work per cost to optimise.

## Two earlier ways to reach the same neighbourhood

- The [25 April theoretical cascade](../archive/session_notes/SESSION_NOTES_20260425.md#L454) starts at 2, then gives 2/φ ≈ 1.23607 and 2/φ² ≈ 0.76393. These two values sum to 2. The larger divided by the smaller gives φ ≈ 1.618. So 1.618 as a **ratio between the partners** can coexist with 0.764 as a **position on the diameter**. Placing 1.618 on the diameter itself is a different proposal.
- The [August T406 protocol](../analysis/muon/T406_GRANDCHILD_QUARTER_COMPLETION_PROTOCOL_2026-08-18.md#L38) assigns a projected span of 0.25 starting at 0.50. Its endpoint is 0.75, paired with 1.25, a 5 to 3 ratio. T406 used a corrected muon release crest. Its [repeatability check](../analysis/muon/T406_T407_GRANDCHILD_AND_INDIVIDUAL_MUON_FINDINGS_2026-08-18.md#L52) found 7 of 20 splits inside the chosen band, below the required 75%.

The proposed smaller shares differ by about 0.014 on this scale. The choice of reference matters. If we simply halve a full 0–2 diameter twice, the four spans have width 0.5 and 0.75 lies in the middle of the second. T406 uses a quarter of a **unit phase** projected from 0.5. That extra choice needs a reason in the spring.

## Reading the spring on its own cut

At [R246 halfway through release](../analysis/coupled_springs/T478_spring_handover/results/example_paths.csv#L999), 2.795 mJ of the initial 7.500 mJ remain. On the agreed cut x = 2U/Upeak = 0.74525. Its complement 2 − x = 1.25475 measures the net energy already released on this branch. That is 37.26% stored and 62.74% released. The latter is a possible reading of the movement side. It does not tell us which arm received the energy.

Borrowing T406's interval gives local xG = 8(x − 0.5) = 1.962. With the orientation unchanged, the coordinate is falling and has just passed 0.75. Mapping that point near a pole follows from the chosen interval. We still need an independent sign of a handover.

The [slack model](../analysis/coupled_springs/T478_spring_handover/T478_PROTOCOL_v1.md#L16) provides one observable. In R246 the fourth link unloads at a separation of 0.75 L, which gives **x = 0.93333** on the energy cut. The third unloads at 0.50 L, or **x = 0.33333**. Three links therefore carry load throughout the crossing of both proposed landmarks. The [matched single element R462](../analysis/coupled_springs/T478_spring_handover/results/example_paths.csv#L1578) has the same stored energy trace by construction.

### Halfway through release in the nine base slack settings

From [the saved release history](../analysis/coupled_springs/T478_spring_handover/results/release_history.csv.gz), take t/H = 0.25 and join by ID to [the run settings](../analysis/coupled_springs/T478_spring_handover/results/work_scores.csv). Use the base scale, positive extension and motion 0.75. H is peak to opposite peak. Entries give x and the number of links carrying load in parentheses.

| k/(mω²) | A/L = 0.6 | A/L = 1 | A/L = 1.4 |
|---|---|---|---|
| 0.2 | R222 · 0.83050 (2) | R228 · 0.76787 (3) | R234 · 0.77732 (4) |
| 0.8 | R240 · 0.81012 (2) | R246 · 0.74525 (3) | R252 · 0.75935 (4) |
| 2 | R258 · 0.80098 (2) | R264 · 0.73655 (3) | R270 · 0.75293 (4) |

All nine are on the released-majority side. Seven are above the proposed 0.75 endpoint at that instant. These are related settings in one model. The actual instant of a smaller handover could be elsewhere.

## Pin down the scale before another run

If the pair is the parent, the spring is its child and the individual links are grandchildren. If the spring is the parent, the model stops at its links. A subdivision of the spring's own cycle is a third possibility. Choose the whole, name the smaller event and specify how to recognise it independently of x. Then read x at that event, keeping loading and release separate. Selecting a time by x = 0.75 would guarantee the answer.
