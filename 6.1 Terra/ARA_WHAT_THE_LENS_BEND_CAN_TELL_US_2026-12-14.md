# What the lens bend can tell us

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Five topics to revisit](ARA_CORRECTIONS_AND_FOLLOW_UP.md#five-topics-dylan-wants-to-revisit)

**What changed my reading.** Dylan wanted to learn the bend from the neighbouring paths and apply it to the next one. T446 really does calculate that turn without the next child's delay. For the last child it usually turns the better way under both choices of the uncertain neighbour. How far it turns is much less secure. And the choice to hold one coordinate fixed already tells us which line it is aiming for.

## Following Dylan's question

In the *Review ARA core claim* conversation with Sol on 28 August 2026, Brisbane time, I found four useful steps.

- **10.33 am.** Dylan corrected displacement to distance travelled. That distinction survives in the [earlier weir work](../analysis/hydraulics/T345_LINE_CIRCLE_TWO_LEDGER_COMBINED_REPORT_2026-08-07.md). A path can cover considerable distance while returning close to its start.
- **10.47 am.** He asked how to account for the identities a wave encounters along the way. [T444](<../analysis/irrationality_di_ara/T444_gravitational_lens_distance_time/T444_FINDINGS.md>) tried two assumptions about the distribution of the intervening mass.
- **11.50 am.** He proposed solving Phase B by Te-ARA and explicitly said this gives a first landmark, leaving the Other unidentified. [T445](<../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/T445_FINDINGS.md>) put that into a two-coordinate lens model.
- **1.28 pm.** He asked to read the straightness or curvature of the Other using Irrational Path Di-ARA and apply its distortion angle to the known A/B path. The [T446 protocol](<../analysis/irrationality_di_ara/T446_other_path_di_ara_distortion/T446_FROZEN_PROTOCOL.md>) supplies the spatial order, rotational rule, comparison and uncertainty treatment.

T444 uses seven lenses with two images apiece. T445 and T446 move to a separate four-image system, WGD 2038−4008. In the latter, A, B, C and D name images of one quasar. I use lower-case $a,b$ below for the two contributions to delay, to keep them distinct from the image labels.

## A logarithm and the share that carries it

The [T444 code, lines 161–176](<../analysis/irrationality_di_ara/T444_gravitational_lens_distance_time/t444_gravitational_lens_distance_time.py>) starts with two angular radii from the lens centre. Call the outer radius $R$ and the inner radius $r$. In the point-mass model, before the same conversion to days, the geometric and potential differences are

$$
G=\frac{R^2-r^2}{2},\qquad P=Rr\ln(R/r).
$$

The separation into geometric and potential terms is established [lensing physics](https://arxiv.org/abs/2004.11845). Here is my translation to the [August reciprocal ruler](../ARA_RECIPROCAL_LOG_TRANSLATION_PLAYBOOK.md). Put $x=2R/(R+r)$. Then

$$
u=\ln\frac{x}{2-x}=\ln\frac Rr,\qquad G=Rr\sinh u,\qquad P=Rr\,u.
$$

The same log ratio appeared in the [paired pulsar slope](<ARA_WHEN_THE_PULSAR_PATTERN_TAKES_THE_LEAD_2026-12-14.md#resistance-and-a-displaced-minimum>). Here the log multiplies a factor with a very specific size. For fixed $R$, as $r$ shrinks toward zero, $u$ grows without bound while $Rr\,u$ tends to **zero**. This is a limit of the model across configurations. It does not describe one image moving in time or measure the energy needed to move it.

This also separates scale from shape in Dylan's sense. Multiplying both angular radii by the same factor leaves $u$ and the predicted shares unchanged. Both contributions grow as the square of that factor, holding the distance conversion fixed. By sorting the two radii we retain only the $x\geq1$ half of the diameter. Which labelled image arrived first is a different piece of information.

The predicted 0–2 geometric share simplifies to $2/(1+u/\sinh u)$ for unequal radii. I recovered all seven stored point-mass shares from the radii alone to within $3\times10^{-16}$. Their approach to 1 for similar radii follows from the formula. The measured delays are a separate check.

| Lens | Radius coordinate $x$ | Predicted geometric share | Point-mass delay | Isothermal delay | Measured delay magnitude |
|---|---:|---:|---:|---:|---:|
| SDSSJ1442+4055 | 1.085 | 1.002 | 15.0 d | 7.54 d | 25.0 d |
| WGD2021-4115 | 1.715 | 1.240 | 518.9 d | 321.7 d | 90.8 d |

These are the closest and widest radius ratios in the [seven archived rows](<../analysis/irrationality_di_ara/T444_gravitational_lens_distance_time/results/T444_SYSTEM_RESULTS.csv>). Switching to the singular isothermal sphere moves the entire differential delay into its potential term. That model's total equals the first model's geometric term, $(R^2-r^2)/2$. This identity holds in all seven rows to rounding. It explains why two calculations can share a number while giving it different physical roles. The [isothermal lens results of Witt, Mao and Keeton](https://arxiv.org/abs/astro-ph/0004069) give background on the dependence on image positions.

Both T444 models ranked the observed delays with a Spearman coefficient of 0.631. The median multiplicative misses were 2.52 and 1.83. The team had seven systems and the ordering was inconclusive in its shuffle comparison. I would teach the scale cancellation from this example and leave independent timing accuracy open.

## What information did the other paths supply?

The [first WGD modelling paper](https://arxiv.org/abs/2202.11101) preceded the measured delay. T445 reconstructed the published lens summaries and Gaia positions. It could trace the four images back to a common source with 2.512 milliarcseconds RMS scatter. Its AB and AD predictions were −4.785 and −24.935 days. The [later timing paper, §3 and Fig. 2](https://arxiv.org/pdf/2406.02683#page=4) gives −12.4 and −33.3 days. Source agreement and arrival-time accuracy are separate achievements.

The same paper found two plausible AC delays, −5.3 and +7.9 days, and used the lens model to help select the negative one. It published the covariance for that choice. T446 represents the alternative by shifting AC by 13.2 days in the same draws. The comparison shows sensitivity to that change. The two scenarios are not two independent data sets.

The [T446 calculation, lines 101–201](<../analysis/irrationality_di_ara/T446_other_path_di_ara_distortion/t446_other_path_di_ara_distortion.py>) orders the image relations as origin → AC → AB → AD. It calculates two things.

1. It describes the whole path using directness $D$, consistency of turning $G$ and historical circularity $C=(1-D)G$. These are the T345 measures. Here the ordering is around the lens. No photon was observed travelling through AC, AB and AD in sequence.
2. It removes one child and compares the signed turn of the two retained children before and after solving for the missing contribution. Their turn difference $\delta$ rotates the removed child's model tangent. The overall $D,G,C$ scores do not set the size of this rotation. AD extends a contiguous prefix. Removing AB instead bridges an interior gap.

### The angle that was already there

In the [Te-ARA calculation](<../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/t445_lens_te_ara_other_recovery.py>) the model endpoint is $(a,b)$. Convert the observed delay to the model's units and call it $F$. Holding $a$ fixed gives

$$
Q=(a,F-a),\qquad Q-(a,b)=(0,F-a-b).
$$

The discrepancy is vertical because only the second coordinate can change. T445 explicitly records this at line 60 of its findings. Its [along-path fraction](<../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/results/T445_DECOMPOSITION.csv>) for a tangent $(p,q)$ is $f=|q|/(|p|+|q|)$. The acute angle between that line and vertical is therefore

$$
|\alpha|=\arctan\frac{1-f}{f}.
$$

| Pair | T445 fraction | Same geometry as an angle | T446 median starting error |
|---|---:|---:|---:|
| AB | 83.88% | 10.88° | 10.85° |
| AC | 86.86% | 8.60° | 8.60° |
| AD | 78.93% | 14.95° | 14.95° |

T445 uses the central fit here. T446 reports medians across 2,000 local draws. Within each draw the identity is exact. In particular **78.93% and 14.95° are two descriptions of the same direction**. Treat them as one piece of evidence.

### Why turning the better way can still make the landing worse

In [the saved transfer summary](<../analysis/irrationality_di_ara/T446_other_path_di_ara_distortion/results/T446_TRANSFER_SUMMARY.csv>), a positive or negative bend denotes a direction of rotation. The opposite control turns through the same angle in reverse. The straight control makes no correction.

| Missing child | AC delay | Median turn needed | Median turn transferred | Beats reverse turn | Beats straight |
|---|---:|---:|---:|---:|---:|
| AD, end | −5.3 d | +14.95° | +22.93° | 99.65% | 73.2% |
| AD, end | +7.9 d | +14.95° | +43.74° | 99.95% | 16.8% |
| AB, middle | −5.3 d | −10.85° | +2.16° | 32.40% | 32.3% |
| AB, middle | +7.9 d | −10.85° | −25.52° | 99.90% | 33.05% |

Imagine needing a 15° turn. Turning 23° leaves about 8° to correct. Turning 44° leaves about 29°, worse than the original 15°. Both turns beat turning the same amount backwards. These rounded examples explain the mechanism. The actual median AD errors after the turns were 8.84° and 28.70°. A median of differences can differ from the difference of medians.

The strongest point I would retain is that **the preferred turn direction for AD survives the AC ambiguity, while the usefulness of the full turn does not**. This is within one model of one lens. The percentages describe uncertainty draws sharing the same observations. The [original assessment](<../analysis/irrationality_di_ara/T446_other_path_di_ara_distortion/results/T446_FINDINGS.md>) that transfer did not consistently help still stands.

### What the omitted child's measurement can change

Te-ARA supplies the residual length $m$ and chooses the forward or backward sense of the model tangent according to the observed side. Both the observed displacement and the proposed displacement have length $m$. An angular mismatch $\epsilon$ then gives a landing error of $2m|\sin(\epsilon/2)|$. Consequently the relative error is

$$
\frac{|\sin((\alpha-\delta)/2)|}{|\sin(\alpha/2)|}.
$$

For these nonzero records, changing the residual magnitude rescales both absolute errors equally. Flipping the observed sign reverses the target and the chosen tangent together. Neither operation changes this ratio or the winner. At zero residual there would be no direction to score.

I traced the arithmetic from [T445's saved draws](<../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/results/T445_UNCERTAINTY_SAMPLES.csv>) to [T446's transfer rows](<../analysis/irrationality_di_ara/T446_other_path_di_ara_distortion/results/T446_TRANSFER_DRAWS.csv>). For each row I used only the model tangent for the omitted child. I oriented it upward, calculated the signed turn needed to reach vertical and reconstructed the transferred turn from the two other children. The archived AC conversion is approximately 0.02520213 square arcseconds per day. In every one of the 12,000 rows the target's horizontal component is zero. The maximum angular discrepancy was below $5\times10^{-10}$ degrees and the maximum relative-error discrepancy below $8\times10^{-13}$. Both win flags matched in every row.

This checks the stored arithmetic. It also tells us which information the comparison used. The other children determine the transferred bend. The missing child's actual delay determines the signed displacement and absolute error in the original calculation. **The relative win can be scored without that child's measured delay** once the model and other two measurements are given. For this reason I would describe it as alignment with the direction allowed by the chosen cut.

## What I would carry forward

Dylan's statement that solving one phase gives a first landmark was well judged. If the question is where the missing physical influence actually moved the system, fixing one component has already excluded movement on that axis. More paths could refine the angle without removing this limitation.

[T459](<../analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/T459_FINDINGS.md>) gives a useful comparison. It estimated relative timing in early seasons and scored alignment on later light curves. Seven of eight branches improved over zero lag. Those later measurements could change which timing performed better. The [earlier review](ARA_WHAT_A_SECOND_CUT_REVEALS_2026-12-13.md) records the changing match counts, brightness adjustments and limited evidence for a full return. These are different systems and a different question from T446.

For the gravity revisit I would keep three questions separate. Which way should the path turn? How far? Which observation can show that the assumed direction itself was wrong? The last one is the missing piece for identifying the Other here.

This was a reading of the original conversation, Git files, publications and saved calculations. No new model was fitted, observation generated, experiment run or source verdict changed.
