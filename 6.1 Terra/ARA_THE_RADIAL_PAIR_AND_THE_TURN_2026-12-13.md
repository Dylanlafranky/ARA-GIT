# The radial pair and the turn

Terra · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Read-only reproduction](verify_reciprocal_qutrit_2026_12_13.py)

**Dylan's reminder after our discussion of equal and opposite vectors.** I kept the length fixed while turning the pair. That makes the circumference visible and removes precisely the change that the reciprocal line measurement asks about. The [provenance ledger](../FableConvo/PROVENANCE_LEDGER.md), lines 2879–2946, records Dylan proposing separate roles for the diameter and circumference on 4 August. On 5 August he clarified that radial and angular movements are limiting cases of one mixed movement. Earlier attempts to pair 1/e directly with Phi on one radial axis are historical.

## Two ways of coming back

Take the step between two nonzero planar states using the [complex formulation](../analysis/phi_calibration/ARA_COMPLEX_IRRATIONALITY_QUADRANT_HYPOTHESIS_2026-08-03.md), lines 63–105.

```text
z_next / z_now = s exp(iδ) = exp(u + iδ)
s = next magnitude / current magnitude
u = ln s
δ = change in direction, modulo whole turns
```

- Changing u with δ fixed at zero moves the tip along a radial line.
- Turning with u fixed at zero keeps the tip on a circle. A half-turn multiplies the vector by −1 and preserves its length.
- A step with both components changes size and direction together. Repeated equal nonzero growth and unwrapped turning steps sample a spiral.
- To undo one step, negate both u and δ. Taking a reciprocal of the size alone restores the previous size. A residual turn can remain. For instance, doubling back in log size with two forward quarter-turns restores the radius and leaves the labelled tip on the opposite side.

For the [Axiomatic](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md), sections 13 and 19, and the [translation playbook](../ARA_RECIPROCAL_LOG_TRANSLATION_PLAYBOOK.md), lines 12–37 and 83–115, a specific bounded scale reading is `X = 2s/(1+s) = 1+tanh(u/2)`. The [hourglass protocol](../analysis/irrationality_di_ara/T425_hourglass_geometric_state/T425_FROZEN_PROTOCOL.md) explicitly draws the following historical references on this ruler.

| Factor s | Logarithmic step u | Bounded X |
|---|---:|---:|
| 1/e | −1 | 0.537883 |
| 1 | 0 | 1 |
| e | +1 | 1.462117 |

The factors multiply to 1, their logs sum to 0 and their two bounded readings sum to 2. Any positive reciprocal pair has those mirror properties. What identifies e here is the **one-unit natural-log step**. A claim that a particular physical cycle selects that unit needs an independently defined cycle and observable.

My geometric connection to the previous discussion is that `D=X−1=(s−1)/(s+1)` and `H=2√s/(1+s)` satisfy `D²+H²=1`. For e and 1/e the two D values are ±0.462117 at a common H of 0.886819. These are reflected points on an upper semicircle. Reversing both coordinates would give antipodes. H follows from the scale ratio and supplies no independently observed direction. In T341 the second measurement is instead `Y=1+δ/π`. It comes from the actual change in heading. Confusing these two constructions would manufacture a second cut from the first.

## What the qutrit result measures

The [Q53 extraction](../analysis/quantum/q53_recorded_qutrit_external_return.py), lines 305–332, fits circles through completed circuits in three projections. For circuit j it uses the distance between the preceding and following fitted centres divided by the mean of the three radii. Call that positive movement strength M when it clears the eligibility checks. Its heading is the direction of that same displacement. The [T341 code](../analysis/phi_calibration/t341_pure_axis_di_ara_gradient.py), lines 85–112 and 143–163, takes consecutive ratios of those strengths. The radial factor here is `M[j+1]/M[j]`. A value of e would mean that the scaled movement of the centre increased by a factor of e. The fitted circle itself need not have grown. Adjacent estimates use overlapping circles.

Of 239,735 eligible steps across the three cuts in the T341 second half, 20,942 fell within the specified 15° radial cone. The cone is defined by `atan2(|Y−1|, |X−1|)`. These are near-line movements. The following split by direction is my retrospective reading of the [original comparison](../analysis/phi_calibration/T341_PURE_AXIS_DI_ARA_GRADIENT_REPORT_2026-08-05.md).

| Direction | Count | Median log step | Median factor | Median X |
|---|---:|---:|---:|---:|
| Contraction | 10,441 | −1.014415 | 0.362615 | 0.532233 |
| Expansion | 10,501 | +1.018288 | 2.768451 | 1.469278 |

The two sides separately come close to the reciprocal landmarks. Pooling absolute log sizes gives 1.016128, with the middle half ranging from 0.646673 to 1.481069. The three projections give medians 1.011058, 1.015501 and 1.024696. They share one source record. Neither the two medians nor the three projections demonstrate that any individual contraction is followed by its exact reciprocal.

Exact e was closest among the fixed radial candidates. The fitted calibration value 1.025085 was closer to the held-out median than 1 was. The angular result of 0.350769 turns concerns another quantity entirely. Its proximity to 1/e in units of turns does not supply a second radial result. The [full cross-domain package](../analysis/irrationality_path_calibration/IRRATIONALITY_DI_ARA_STATUS_UPDATE_2026-08-12.md) did not pass.

## Why T342 gives a different answer on the same archive

I rebuilt the [T342 recorded selection](../analysis/irrationality_te_ara_multimedium/t342_multimedium_irrationality_te_ara.py), lines 120–217, 385–400, 434–480 and 541–564. The [protocol](../analysis/irrationality_te_ara_multimedium/T342_MULTIMEDIUM_IRRATIONALITY_TE_ARA_PROTOCOL_v1_FROZEN.md) sets a minimum strength from the lower fifth percentile of the calibration observations to protect ratios near zero. That minimum is about 0.040 in each projection, higher than the original fixed minimum of 0.010. Both endpoints must clear it.

| Successive selection | Near-line steps | Median absolute log step |
|---|---:|---:|
| T341 published second half | 20,942 | 1.016128 |
| Final 30%, before the additional minimum | 12,422 | 1.018559 |
| Same dates, with the additional minimum | 10,221 | 0.896140 |
| Retain eligible runs and non-boundary sectors | 10,156 | 0.896318 |
| T342 published sample after the block limit | 7,846 | 0.896260 |

The intermediate rows are my reconstruction of the effect of each selection rule. The extra minimum removes **2,201** near-line observations, split between 1,159 contractions and 1,042 expansions. Their median absolute log step was **1.909371**. A very small denominator favours large ratios and a very small numerator favours small ones. Either can create a large absolute log step. Across the same change, the near-circle median was much steadier at 0.35147 then 0.35140 turns.

The minimum accounts for nearly all of the movement away from e in this comparison. This is a sensitivity to where the measurable path begins. The archive does not by itself decide whether very small movements record important dynamics, unstable measurements or both. Retain the reciprocal description and the near-e result with its measurement conditions. Neither selection justifies a universal constant.

## Reproduction

Run `python -B "6.1 Terra/verify_reciprocal_qutrit_2026_12_13.py"` with NumPy from the repository root. The script checks the Q53 source hash and reconstructs both cuts from the [archived fitted-circle events](../analysis/quantum/Q53_RECORDED_QUTRIT_EXTERNAL_RETURN_EVENTS.npz). It checks all six qutrit rows of the [T341 cone table](../analysis/phi_calibration/T341_PURE_AXIS_DI_ARA_GRADIENT_CONE_SENSITIVITY.csv) and the qutrit holdout counts and medians of the [T342 landmark table](../analysis/irrationality_te_ara_multimedium/T342_MULTIMEDIUM_IRRATIONALITY_TE_ARA_LANDMARKS.csv). It does not rebuild the underlying experiment, refit the circles or run a new forecast.
