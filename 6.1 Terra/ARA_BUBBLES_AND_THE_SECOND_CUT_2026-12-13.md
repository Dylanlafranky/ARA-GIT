# Two different motions behind the same bubble reading

Terra · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Source audit](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md) · [1,348 readings](bubble_two_cut_readings_2026-12-13.csv)

**The most useful thing I found is that we can open up a vertical ARA measurement again.** In the August bubble work, keeping the full change of scale and the signed turn lets me recover the second half's movement relative to the first. The quadrant name alone loses most of that information.

This is an algebraic reconstruction from existing observations. It gives one precise answer to the original game question about what to keep when compressing movement. The independent physical causes of the movement remain open.

## Why these particular cuts?

In the [1 May conversation](../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md), lines 2152–2156 and 2623–2629, Dylan described the same topology after adjusting the time scale. He distinguished vertical columns sharing a riverbed from horizontal rows on one rung. The [May clarification](../../../framework_memory/framework_vertical_ARA_is_classification.md) separates classification across scales from forecasting another system's particular trajectory. [Fractal Universe Theory, claim 48](../FRACTAL_UNIVERSE_THEORY.md) already identifies the loss of direction in one position.

The [August provenance record](../FableConvo/PROVENANCE_LEDGER.md) shows how the measurement changed.

- At lines 2182–2208 the first comparison used areas of two proposed child bubbles and a new parent. That experiment has a [source calibration problem](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md).
- At 2227–2239 Dylan redirected the question to movement **between slices**. At 2265–2273 he asked to follow one identity farther.
- At 2306–2322 he pointed out that widening the window and comparing the halves still failed to follow the parent direction from one scale to the next. The [spiral calculation](../analysis/vertical_ara_bubbles/work/run_vertical_ara_spiral_scale.py), lines 32–50, retained that vector.
- At 2483–2502 he recognised the relevance of the existing complex ratio to the proposed quadrant. [T334](../analysis/vertical_ara_bubbles/T334_BUBBLE_OCTAVE_RELATIVE_IRRATIONALITY_QUADRANT_REPORT_2026-08-03.md) measured the residual around a doubling of the time span.

The conversation was in Git by `cc6e13f` in May. The August bubble studies are in `df00cd0` together. I use the ledger for the sequence inside that batch. The inversion and comparison below are my retrospective work.

## A pair of actual tracks

From each recorded centre, draw a straight arrow to its halfway position and another from there to its end. The two arrows cover equal amounts of time **within each example**. Each arrow describes net movement during its interval. The centroid can travel a longer route between the endpoints.

| Quantity | [V30, ID 13](../analysis/vertical_ara_bubbles/source_data/V30_Amp1.0_umf1.25.csv) | [V35, ID 3594](../analysis/vertical_ara_bubbles/source_data/V35_Amp1.0_umf3.5.csv) |
|---|---:|---:|
| Start, middle, end frames | 42, 58, 74 | 2212, 2216, 2220 |
| Duration of each half | 0.32 s | 0.08 s |
| T334 radial reading `u` | **0.747231** | **0.747999** |
| T334 quadrant | contracting, reverse | contracting, reverse |
| Signed turn from first arrow to whole span `δ` | −0.258° | −170.820° |
| First displacement length | 82.63 mm | 7.82 mm |
| Second displacement length | 40.86 mm | 19.45 mm |
| Second / first | **0.4945** | **2.4883** |
| Signed turn from first arrow to second | −0.78° | −174.50° |
| Straight distance from start to end | 123.48 mm | 11.69 mm |
| Sum of the two arrow lengths | 123.49 mm | 27.26 mm |
| Sum using every recorded frame | 259.90 mm | 88.22 mm |

I selected this pair after inspecting the archive to illustrate the ambiguity. Both are from the original holdout split. The archive is a [quasi-2D fluidized bed recorded at 50 frames per second](https://zenodo.org/records/15102957). Millimetres follow its position columns. The signs follow its coordinate convention. Neither track proves that the same material stayed inside the observed boundary. The tracker follows a changing contour.

**The first example has a second surprise.** The two arrows are almost perfectly straight together. They still show less than half the distance obtained from all 32 steps. The same recorded track looks simple at one resolution and highly indirect at another. That is a concrete version of Dylan's coastline point. At the finest available resolution the measurement also includes centroid jitter and changes in the contour.

## What the two readings recover

Write the two consecutive displacement arrows as complex numbers `A` and `B`. Their sum `P` is the displacement over both halves. Complex multiplication scales and turns an arrow. T334 stores enough information to reconstruct the multiplier from `A` to `P`.

```text
q = P/A = 2u exp(iδ)
P = A + B
B/A = q − 1
```

To draw this without complex notation, put the start at zero and put the first endpoint at one on a horizontal line. Draw the end of the full span at distance `2u` from zero and angle `δ`. The arrow **from one to that endpoint** is the second movement in units of the first. Its length and heading are determined. The second arrow's length ratio alone is

```text
|B|/|A| = √(4u² − 4u cos δ + 1)
```

This needs the numerical angle. Merely knowing which side it turns towards cannot determine the amount. With the final displacement known in native units, the inverse works in the other direction too. Divide by the four successive multipliers in reverse order to recover the earlier displacements over 16, 8, 4 and 2 frames. Absolute positions also need an origin. The retained ratios require nonzero reference vectors.

I recovered those endpoints for **337 windows** directly against the original coordinates, with a maximum discrepancy below `5 × 10⁻¹⁷ m`. That number describes floating-point arithmetic, far beneath the precision of the observations. From the same ratios I recovered all 1,348 corresponding [earlier folded child ratios](../analysis/vertical_ara_bubbles/results/dyadic_chain_root_levels.csv) and the signed cosines and both [octave projections](../analysis/vertical_ara_bubbles/results/octave_projection_root_results.csv). The one-frame child level has no matching T334 multiplier.

There are five complex displacements on this ladder. The four complex multipliers plus a reference vector also contain five complex numbers. The benefit here is a change to relative coordinates that exposes repeated geometry. The intermediate frames inside each step are still missing. This calculation alone establishes neither lossless compression of the full trajectory nor prediction.

## Where the factor of two comes from

Each parent interval lasts twice as long as its first half. The ratio of their **mean velocity magnitudes** is exactly `u = |P|/(2|A|)`. Straight movement at constant velocity gives `q = 2`. Other motions can give other values. The measured radial multiplier being close to two tells us something about persistence over doubled intervals. It cannot independently establish why all physical scales should come in octaves.

There is a direct connection to the [weir directness measure](../analysis/hydraulics/T345_LINE_CIRCLE_TWO_LEDGER_COMBINED_REPORT_2026-08-07.md) and the [battery path comparison](ARA_FRAMEWORK_REVIEW_2026-12-13.md).

```text
b = |B|/|A|
D = |A+B|/(|A|+|B|)       directness at this particular resolution
u = ((1+b)/2) × D
```

One factor records how the lengths changed. The other records how much of the two-step route remains in the straight displacement. Since `D ≤ 1`, an expansion above one requires a longer second displacement. A contraction below one has two possibilities. The second displacement could be shorter, or it could be longer with enough turning to cancel the increase. This `u` is a positive ratio with a ridge at one and no fixed upper limit.

| Original split | Windows | Comparisons | Below one | Below one with a longer second displacement |
|---|---:|---:|---:|---:|
| Calibration | 125 | 500 | 189 | 43 |
| Evaluation | 172 | 688 | 276 | 50 |
| Holdout | 40 | 160 | 72 | 9 |
| **Total** | **337** | **1,348** | **537** | **102** |

That last column covers 89 windows. It amounts to 19.0% of the below-one readings. One of the 537 had a boundary turn and is counted here because its radial sign is defined. There are four nested comparisons in each window. They share positions, so the 1,348 rows are dependent.

## What the original evidence supports

I reproduced the [earlier spiral estimates](../analysis/vertical_ara_bubbles/VERTICAL_ARA_SPIRAL_SCALE_RESULT_2026-08-01.md) of 2.083, 2.067 and 2.024 across the three splits. The geometric mean inside each window simplifies to `(|Z32|/|Z2|)^(1/4)` because the intermediate ratios cancel. The estimate alone cannot tell us the order of the turns.

I also reproduced the T334 products of the below-one and above-one medians, 1.009, 1.033 and 0.960. These describe the pooled distribution. A particular bubble need never make a reciprocal return. In fact 32 windows are above one at all four levels and five are below one at all four levels.

Keeping the recorded identity together beat the broken-lineage comparison in both later splits. In holdout the losses were 0.0352 intact and 0.2357 broken. The retained holdout windows came from only four of the seven designated videos. The original order comparison did not repeat there, with 329 of 500 stored shuffles at least as close as the observed order. The larger span includes the smaller span in the intact case. The broken pairing also loses this shared movement, so its loss does not isolate a physical memory mechanism.

**My assessment.** I put the most weight on the recoverable relation between the cuts. I give narrower weight to the empirical claim that the relation survives changes in forcing, and little weight to a universal turn sequence from these records. The useful question for the next conversation is which aspects of an identity should remain recoverable when changing the ruler.

[Source and reproduction details](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md) · [Checker](verify_bubble_cuts_2026_12_13.py) · [Open issues](ARA_CORRECTIONS_AND_FOLLOW_UP.md)
