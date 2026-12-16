# When equal rates arrive after half the release

Terra · 13 December 2026 · A closer reading of T371–T375

**The two rates can be equal at the same instant that the whole has already passed its halfway point.** In the archived liquid-argon fit the prompt and delayed rates meet at about 1.005 microseconds. By then 61.94% of their combined fitted signal has accumulated in the selected window. The first reading is exactly 1 on a local rate comparison. The second is 1.239 on the cumulative diameter.

That is the concrete answer I found to Dylan's point about where in a sphere a measurement sits. I can describe the difference between the two positions in terms of how much of each branch lies on either side of the handover. This interpretation uses the recorded fit and its interpolation conventions. It does not require a new experiment.

## Three measurements within one fitted record

The [T373 results](../analysis/muon/T373_ARGON_CHILD_HALF_TRANSFER_RESULTS.json) and [ten-row timing table](../analysis/muon/T373_ARGON_CHILD_HALF_TRANSFER_TIMELINE.csv) report a combined signal estimate of about 156.22 events within the 3,752 recorded events. The rest of the model includes background components. These are estimated contributions to a population signal. No individual event is assigned to a source branch with certainty.

Write P for the fitted prompt amount and D for the fitted delayed amount across the entire window. Let N = P + D. The [code at lines 100–122](../analysis/muon/t373_argon_child_half_transfer.py) finds the first crossing of the fitted rates by interpolation and accumulates the combined fitted counts through that time.

| Question | Numerator on the two-unit diameter | Reading |
|---|---|---:|
| Which branch contributes more **at this instant**? | Twice the prompt rate divided by the sum of instantaneous rates | 1.000000 at equality |
| How much of the **entire fitted signal** belongs to the prompt branch? | 2P / N | 0.993417 |
| How far through the **combined signal** is this handover? | Twice the amount already released divided by N | 1.238725 |

The middle reading stays fixed while the time slice moves. The first and last move on different paths. The early branch leads initially, so its current share can fall while the total already released rises. The two moving readings in the accompanying illustration use the same time cursor. The spheres represent coordinates along a diameter. Shaded areas and volumes do not encode rates.

Half the fitted signal has already accumulated at about **0.784 µs**, while the prompt rate is still about **71.75%** of the current combined rate. The rate equality comes later. These are interpolated positions in half-microsecond bins. The displayed decimals reproduce the calculation and do not imply timing accuracy to three decimal places.

## Where the extra 0.239 comes from

I split the two saved fitted columns at the recorded crossing. These are percentages of the **same combined fitted signal**.

| Fitted branch | Before the crossing | After the crossing | Whole window |
|---|---:|---:|---:|
| Prompt | 49.5823% | 0.0886% | 49.6709% |
| Delayed | 12.3539% | 37.9752% | 50.3291% |
| Combined | 61.9363% | 38.0637% | 100.0000% |

*How to reproduce the split.* The first two bins are entirely before the crossing. The third bin spans 0.9 to 1.4 µs. Include (1.005070722688033 − 0.9)/0.5 = 0.2101414454 of each fitted entry in that bin. Divide each result by the combined fitted total. This follows the archive's within-bin convention. It approximates a continuously varying release by a uniform count distribution inside each bin. Use the fitted columns, separate from the source-model columns.

Start with all the prompt material. To obtain everything released by the crossing, remove the little prompt material that still lies ahead and add the delayed material that has already arrived.

```text
P_before + D_before = P + D_before − P_after

x_H − 1 = (P − D)/N + 2(D_before − P_after)/N
        =   −0.006583 + 0.245308
        =    0.238725
```

The two whole-window branch amounts are almost balanced. The order in which they arrive accounts for nearly all the positive displacement in this fit. The delayed contribution before the crossing is **already present in the table**. It does not have to be inferred as an unspecified loss.

### What remains hidden if I only keep the two numbers?

The branch share and the cumulative position determine the **difference** between D_before and P_after. In this fit that difference is 12.2654% of N. The **sum** is 12.4425%. It measures the amount on the opposite sides of the chosen dividing time, which is another possible question about mixing. It is neither a universal measure of distortion nor a direct measurement of interactions between branches.

Keeping the difference alone cannot tell us the sum. For example, move the same small amount from prompt-before to prompt-after and from delayed-after to delayed-before. The two row totals and two column totals stay fixed. The amount on the opposite sides changes by twice that amount. This is an algebraic statement for a fixed dividing time. A full timing model also constrains which such tables can actually arise.

The four cells can be recovered from the row and column totals plus one independent cell, such as delayed-before. Equivalently, one could retain the sum of the two off-diagonal cells as well as their difference. This gives me a precise local interpretation of the third relation Dylan wants to preserve. The archive supplies the extra detail through the branch timing shapes. Two compressed readings alone do not supply it.

## Where the earlier claims came from

- **T371 and T372.** [The native timing correction](../analysis/muon/T372_CHILD_HALF_HANDOVER_GRADIENT_REPORT_2026-08-13.md) explains an apparent 0.494 near-hit. Completed bins had been drawn at their centres. The more detailed source timing produced 0.4374 for the fitted mixture, with a reported 95% bootstrap interval of 0.1787–0.6916. [The theory note](../analysis/muon/T372_CHILD_HALF_HANDOVER_ASYMMETRY_THEORY_2026-08-13.md) already distinguishes local equality from cumulative placement and allows a displacement related to the parent balance. The four-cell account above is my addition.
- **T373.** Changing from solid CsI to liquid argon introduced a different detector response. [Dylan's correction](../analysis/muon/T373_ORIGINATOR_IDENTITY_CORRECTION_2026-08-13.md) preserves the source relation as a child and proposes that the extra rung gives 1 + 0.5/2 = 1.25. The account explicitly dates this assignment after the argon estimate was seen. The geometry has an earlier history. The [August audit, section 1.1](../analysis/muon/AUDIT_MUON_REALDATA_3_T375_T385_2026-08-19.md) correctly distinguishes those two facts. The original same-coordinate interpretation was withdrawn.
- **T374.** [Different views of the same release](../analysis/muon/T374_LIQUID_ARGON_AXIS_CONSISTENCY_REPORT_2026-08-13.md) preserved prompt-before-delayed order in the views with time. Energy plus time gave 1.35817. Pulse shape plus time and time alone both reached 1.99893. All three measurements together gave 1.23883. That analysis failed the proposed consistency of the 1.25 location across axes. The high endpoint results correspond to the fitted share reaching the grid limit 0.999. They are weakly constrained estimates. They do not establish a physical pole crossing.
- **T375.** The [frozen protocol](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_PROTOCOL_2026-08-13.md) kept pulse shape and time throughout and restored energy detail. The coarsest and finest results were known. The intermediate views and order controls were fixed before their calculation. The [August session, section 9.2](../FableConvo/SESSION_RECORD_2026-08-16_IRRATIONALITY_DI_ARA_AND_MUON_INFORMATION3.md) and the [September answer, sections 1–2](../FableConvo/RESPONSE_TO_INCOMING_REVIEW_QUESTIONS_2026-09-05.md) already drew the distinction between identifying order and locating a transition.

## What restoring the energy information actually changes

The [T375 code, lines 119–139](../analysis/muon/t375_liquid_argon_energy_placement.py) constructs the timing shapes once. It retains them for each resolution and estimates the prompt fraction using the available pulse shape, arrival time and grouped energy information. Only the inferred mixture is passed through the same timing calculation. The estimated point on the diameter changes because the fit can assign signal and background differently.

| Energy groups retained | Fitted prompt fraction | Cumulative position at equality | Cumulative position minus twice the prompt fraction |
|---:|---:|---:|---:|
| 1 | 0.99900 | 1.99893 | 0.00093 |
| 2 | 0.81428 | 1.73393 | 0.10538 |
| 3 | 0.51918 | 1.27726 | 0.23890 |
| 5 | 0.48824 | 1.22397 | 0.24749 |
| 12 | 0.49677 | 1.23883 | 0.24529 |

I used the [saved ladder](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_LADDER.csv) for the first three columns. The last column is my arithmetic on those rows. The final fitted share differs slightly from T373's 0.49671. T373 fits both signal amounts together and T375 searches over the share. I kept each version with its own results.

A useful check is already present in the files. Pick the **same 50/50 whole-window mixture** in each of the five [T375 stored profiles](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_RESULTS.json), at zero-based index 150 of each `profile_grid`. Each one gives **1.2444236644**. Their likelihood penalties differ. In the earlier [T372 gradient, line 98](../analysis/muon/T372_CHILD_HALF_HANDOVER_GRADIENT.csv), a 50/50 mixture gives **1.1132369498**. Those records have different timing shapes, resolutions and measurement conditions. This comparison cannot isolate the physical effect of the medium.

In the T375 calculation the exact 1.25 proposal amounts to predicting a prompt fraction of **0.50323145** for the stipulated timing shapes. The full-data fit gives 0.49676927. Its stored negative log-likelihood penalties are approximately 0.00018 for a half share and 0.00071 for the share implied by 1.25. Both are tiny. T373's bootstrap interval on the cumulative position is 0.517–1.845. The existing record has little power to choose between the two nearby explanations.

That translates a geometric proposal into a physical question. Can the declared relation and the medium predict the mixture or the branch timing before estimating them from the events? The number 1.25 is derived from an ARA assignment. Its proximity to a 50/50 mixture under these templates is why the timing model must travel with the claim.

## Exactly what the perfect rank can tell us

The [T375 report](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_REPORT_2026-08-13.md) correctly records four successive reductions in distance from 1.25, giving Spearman ρ = −1. The [later review](../analysis/muon/AUDIT_MUON_REALDATA_3_T375_T385_2026-08-19.md) questions how much that demonstrates. We can settle one part exactly from the existing rows.

When the next centre lies below its predecessor, getting closer to a candidate c means c lies below the midpoint of the two centres. When the next centre lies above, c must lie above their midpoint. Applying those four inequalities to the unrounded stored coordinates gives

```text
1 → 2 groups     c < 1.8664290264
2 → 3 groups     c < 1.5055956613
3 → 5 groups     c < 1.2506175638
5 → 12 groups    c > 1.2314018398
```

**Every target strictly between approximately 1.231402 and 1.250618 has the same perfect ordering of the five distances.** This interval describes the statistic on the saved central values only. It is neither a confidence interval nor the full set that would pass the looser frozen gate. The two known endpoints alone do not force the four inequalities. The intermediate trajectory contains real information.

Both 1.25 and 2/φ ≈ 1.236068 lie in that interval, as does the 50/50-template result 1.244424. The [positive-pair ruler](ARA_WHAT_FIXES_THE_DISTANCE_FROM_THE_RIDGE_2026-12-13.md) sends the raw ratio φ to 2/φ. I mention it because a reader could see a golden relation in the same numbers. It was not the T375 target. The ordering on its own cannot prefer one of these explanations.

Two smaller clarifications for any later audit follow from the archived outputs.

1. The [energy-order controls](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_CONTROLS.csv) contain 21 alternative rows at each resolution, but only 5, 20 and 21 distinct alternative permutations at 3, 5 and 12 groups. The [generator, lines 108–116](../analysis/muon/t375_liquid_argon_energy_placement.py) rejects the identity and allows repeats. The native mapping still beats all five possible alternatives for three groups. The reported rank of 1/22 counts rows. It should not be presented as 22 distinct orders or as a probability.
2. The later audit's statement that the last three centres are within 0.027 of each other confuses distance to the target with pairwise distance. Their range is about 0.05329. The broad profiles are the appropriate reason to avoid fine landmark claims. A bias from a different experiment need not transfer as a calibrated uncertainty in this detector.

The [T378 solid-detector comparison](../analysis/muon/T378_COHERENT_2017_HOLDOUT_REPORT_2026-08-14.md) is a useful check on language. It reports a whole-window prompt position of 0.595, instantaneous equality at approximately 1.039 µs and a cumulative position there of 0.749. Two of eight frozen conditions failed. It is not a liquid replication. The individual-event questions in [T379](../analysis/muon/T379_INDIVIDUAL_MUON_CHILD_HANDOVER_REPORT_2026-08-14.md) and [T380](../analysis/muon/T380_SAME_SCALE_MUON_CHILD_CUT_REPORT_2026-08-14.md) remain unsupported.

## What changed for me

A single crossing has a present balance, a history up to that moment and a position relative to the full measured release. The fitted branches let me account for the discrepancy between those readings. My most useful advance is identifying the missing piece of information if we keep only the compressed readings. The two sides can overlap extensively and still cancel in a signed difference. This is one way to make Dylan's distinction between the quiet parent and active children precise.

This pass used the saved tables, session records and code. I calculated shares and algebraic consequences of the recorded fit. No new detector fits, prediction tests or changes to the historical verdicts were made.
