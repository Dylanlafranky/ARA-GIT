# When the pulsar pattern takes the lead

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Follow-up list](ARA_CORRECTIONS_AND_FOLLOW_UP.md#pulsar-studies-t441-through-t443)

**A relationship can gain ground while both sides of the comparison weaken.** In T443, the expected sky pattern first outranks both alternatives when its own joint signal-to-noise ratio falls. Six months later it strengthens and its lead shrinks. This is a useful example of Dylan's idea that the relationship between readings can have a history of its own.

The history here belongs to a changing measurement of the sky. Dating a physical change in the sky would require other evidence.

## How the question arose

In the Codex conversation *Review ARA core claim* on 27 August, Brisbane time, Dylan questioned whether watching movement through a diamond would measure a child of Time. At 4.48 pm he chose pulsars. After seeing the full-span T442 result, at 6.43 pm he proposed “delayed connection, or more asymmetric connection” before the T443 time analysis. Sol translated the question into comparisons available in the NANOGrav release. By 9.06 pm Dylan was asking about the interval between ridges.

This order matters. The geometry question came first. The known full-span result was already in view when the question about delay took shape. The [T441 protocol](../analysis/pulsar/T441_pulsar_spacetime_geometry/T441_FROZEN_PROTOCOL.md), [T442 protocol](../analysis/pulsar/T442_ng15_optimal_geometry/T442_FROZEN_PROTOCOL.md) and [T443 protocol](../analysis/pulsar/T443_delayed_connection_timeslices/T443_FROZEN_PROTOCOL.md) preserve three different questions.

## The July diameter inside the sky equation

The [23 July session record](../FableConvo/SESSION_RECORD_2026-07-23_MAXWELL_SCALE_AXIS_ARA.md) gives the projection $1-\cos(\Omega t)$ for ideal Rabi motion. The [31 July T308 protocol](../analysis/phi_calibration/T308_PHI_TEMPORAL_RULER_ORBITAL_PROBE_PROTOCOL_v1_FROZEN.md) explicitly calls $1-\cos(\Delta\theta)$ the ARA diameter for orbital phase. I checked those expressions in Git commits `ce85fda` and `7511123`. The [Euler crosswalk](../FableConvo/Seperate5.6Convo/ARA_DI_ARA_EULER_QUADRATURE_CROSSWALK_2026-08-16.md) writes the complementary readings as $1+\cos\theta$ and $1-\cos\theta$.

Now hold one pulsar's direction fixed as a pole on the unit sphere. The second direction projects to $\cos\theta$ on that axis. The distance along the diameter from the first pole to the projection is $d=1-\cos\theta$. A right angle lands at 1. Opposite directions land at 2. Here the angle is **between two sky directions**. A single pair has no orbit or ordered traversal in this construction.

For distinct pulsars, the conventional [Hellings–Downs equations 4 and 5](https://arxiv.org/pdf/2306.16213#page=7) use $x=(1-\cos\theta)/2=d/2$. Substituting the July diameter gives the following three shapes in the [T442 fit](../analysis/pulsar/T442_ng15_optimal_geometry/t442_ng15_optimal_geometry.py).

| Pattern | Response on the diameter | What can change with direction |
|---|---|---|
| Monopole | $1$ | Nothing |
| Dipole | $1-d$ | A straight slope |
| Hellings–Downs (HD) | $H(d)=\frac12-\frac d8+\frac{3d}{4}\ln(d/2)$ | A bend with a specific shape |

**My algebraic reading.** Any mixture of the first two gives a straight line in $d$. They can absorb the constant and slope of the HD formula. Its logarithmic bend is what the other two cannot reproduce. This is a property of the functions in the simultaneous fit. The observations still have to resolve that bend through noise.

One way to see it is to join the ends. HD approaches 0.5 at the near pole for two distinct directions and reaches 0.25 at the far pole. Any straight line through those values gives **+0.375** at the middle. HD gives **−0.145** there. The two ends alone miss even the sign of the middle. These are formula values. The actual [pair angles](../analysis/pulsar/T442_ng15_optimal_geometry/results/T442_PAIRS_FIXED_GAMMA_13_OVER_3.csv) run from about 0.95° to 178.76°.

There are also two landmarks here. The perpendicular cut is at $d=1$. Differentiating the adopted formula gives $H'(d)=5/8+(3/4)\ln(d/2)$, so the lowest response is at $d=2e^{-5/6}\approx0.869$, or 82.48°. A shift away from 1 can follow from the response law even on an ideal sphere. It would be premature to assign this offset to an external distortion.

**Strength of recovery.** The coordinate match is exact and predates this project's pulsar work. The established HD law supplies the bend. I found no earlier ARA derivation of that logarithmic term in the sources reviewed. The substitution above is my comparison. The original T442 panel F uses the angle ruler $2\theta/\pi$ horizontally, which agrees with $d$ at the poles and middle but spaces the interior differently.

## Resistance and a displaced minimum

Dylan suggested that the cost of approaching a pole could grow logarithmically, that an asymmetry could move the ridge, or that both could happen together. His [July geometry discussion §74](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md) already raised rising transfer costs. [Core rule 1](../ARA_CORE_RELATIONAL_RULES_SUMMARY_2026-12-02.md) separates the log coordinate from the proposed physical cost. Here is my mathematical reading of his suggestion. This is an algebraic comparison made after reading the HD law.

**One cut.** The HD response $H$ has its minimum at $d\approx0.869$. Its slope grows without bound in magnitude toward 0 and stays finite toward 2. The response stays finite at both ends. The minimum measures the most negative expected timing correlation. Calling it maximum mixing would require a link between those two quantities.

**Two complementary directions.** Fix one sightline and replace the other by its antipode. The separation changes from $\theta$ to $\pi-\theta$, so $d$ changes to $2-d$. Exchanging the labels of the two pulsars would leave the separation unchanged. I chose to add the two theoretical responses with equal weight. This does not add another observation to the archive.

$$
S(d)=H(d)+H(2-d)
$$

$$
S'(d)=H'(d)-H'(2-d)
=\frac34\ln\frac{d}{2-d},\qquad 0<d<2.
$$

The constant slopes cancel. The difference of the two logarithms gives exactly three quarters of the [August reciprocal-log coordinate](../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md) in Theorem 2.4.2, RL5. Here the positive ratio compares complementary lengths along a diameter. No one measured a ratio of energies. [Current Axiomatic §13](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) describes the broader symmetry condition.

Any smooth curve added to its reflection has zero slope at 1. For HD, $S''(d)=3/[2d(2-d)]>0$, so this is the unique minimum. The logarithmic way the slope steepens toward both poles depends on the HD formula. The centre follows from the reflection.

**What the pairing loses.** Add any small tilt $c(d-1)$ to the original curve. It changes the original minimum but cancels exactly in the sum. That tilt has the same shape as a dipole with the opposite sign. The paired log relation therefore cannot tell us how much asymmetry is present. Preserve the difference $H(d)-H(2-d)$ alongside the sum to recover both original readings. This example illustrates a possibility. It makes no claim about a physical dipole in the observations.

**What would make it a force?** [Romano and Allen, §3.1 and Eq. 48](https://arxiv.org/pdf/2308.05847#page=18) obtain the shape by averaging the product of two timing responses over possible wave directions. [NANOGrav Eqs. 4–5](https://arxiv.org/pdf/2306.16213#page=7) give the normalization used above. The horizontal coordinate compares directions on the sky. No object is being driven from pole to pole here. The slope also depends on the ruler. Per radian of angle it is $S'(d)\sin\theta$, which tends to zero at both poles. Even if a separate model justified treating the sum as an energy after scaling, the change from centre to either end would be finite, $(3/2)\ln 2$ times that energy scale. An increasing marginal cost and an unreachable endpoint are separate claims.

## How a negative child can support a positive parent

[T441](../analysis/pulsar/T441_pulsar_spacetime_geometry/T441_FINDINGS.md) found a rank correlation of +0.0302 between the expected pattern and simultaneous residual correlations across 630 pairs of 36 pulsars. The sky permutation and time-shift results were ordinary. [T442](../analysis/pulsar/T442_ng15_optimal_geometry/T442_FINDINGS.md) used a longer release, 2,211 pairs of 67 pulsars and different timing estimators. Those changes came together. This comparison cannot tell us what changing the estimator alone would have done.

Within T442, the fixed-index pair medians have ordinary Pearson correlation 0.0102 with HD. The noise-weighted template calculation gives mean HD signal-to-noise 4.486 across 20,000 noise evaluations, with standard deviation 1.021. The two numbers measure different quantities. The [calculation at lines 92–106](../analysis/pulsar/T442_ng15_optimal_geometry/t442_ng15_optimal_geometry.py) sums each pair's signed estimate times the expected response, weighted by its precision.

In [bin 9](../analysis/pulsar/T442_ng15_optimal_geometry/results/T442_BINS_FIXED_GAMMA_13_OVER_3.csv), the mean angle is 86.54° and the weighted estimate is −1.400 in the table's units. HD is negative there. A negative pair reading at that angle contributes **positively** to the common-pattern numerator. The adjacent bin at 98.29° has a positive weighted estimate despite the negative expectation. The fit uses individual pairs, so the bins illustrate how to read the signs. They do not all follow the curve.

That is a precise use of the child's position in the parent. A relationship can contribute to the whole by moving in the locally expected opposite direction. The precision weight describes how well we measured a pair. It cannot by itself tell us how much physical energy that pair transferred.

## Three movements in the same half-year

The [published Figure 9](https://arxiv.org/pdf/2306.16213#page=15) grows the observing window in half-year steps, admitting pulsars after three years of data. T443 compares the single-pattern HD fit (SCOS) with the joint fit (MCOS) from the [companion data](https://github.com/nanograv/15yr_stochastic_analysis/tree/main/data_release/figure_9). In the joint fit all three patterns compete at once.

- **At 11.535 years** the median HD coefficient becomes positive and stays positive through the remaining windows. In the joint fit the median HD signal-to-noise is just 0.035 and 52% of the noise evaluations give positive coefficients. The word “stays” uses hindsight.
- **From 15.034 to 15.535 years** the single-pattern HD score rises from 3.282 to 3.383. Joint HD falls from 2.857 to 2.358. Joint monopole falls further, from 3.315 to 1.806. The HD lead therefore moves from −0.458 to +0.552. The joint HD coefficient falls slightly and its estimated error grows, even as the array expands from 54 to 67 pulsars.
- **At 16.036 years** the array still has 67 pulsars. Joint HD strengthens to 2.982 while its lead narrows to +0.446.

The lead is the difference between the median HD score and the larger of the two other medians. The lead grows by 1.010 at the first crossing because HD loses 0.499 and the monopole loses 1.508, using unrounded values. Only the final two windows have a positive lead. The ordering of medians alone does not establish statistical separation. [NANOGrav discusses](https://arxiv.org/pdf/2306.16213#page=13) how a fitted monopole can appear even with a purely HD signal.

Dylan's tree-ring example helps me here. One reading follows the ring. Another follows where the ring sits in the larger shape. Here the measuring array itself changes too. I would record the strength of a component, its standing among alternatives and the changing membership alongside one another. Assigning this crossing to a physical handover would conflate them.

## What the forecast actually asked

The [rolling calculation](../analysis/pulsar/T443_delayed_connection_timeslices/t443_delayed_connection_timeslices.py) at lines 227–285 predicts the next **single-pattern HD score**. The current joint lead is one input. The next joint lead is never the target. So the [forecast results](../analysis/pulsar/T443_delayed_connection_timeslices/results/T443_ROLLING_FORECASTS.csv) leave forecasting the change in leader open.

Across 12 targets the mean absolute errors are 0.486 for exposure, 0.573 for carrying the last score forward and 0.597 for exposure plus the current state. Training outcomes are earlier. Both exposure models also receive the next window's actual pulsar count times the square root of its duration. The count changes on seven targets. The [portable report](../analysis/pulsar/T443_delayed_connection_timeslices/T443_DELAYED_CONNECTION_REPORT.html) acknowledges the later observing opportunity. I found no dated roster establishing what was known at each forecast origin. I read the ranking as conditional on that exposure. The two regressions also differ in how they constrain fitted coefficients.

The [T443 findings](../analysis/pulsar/T443_delayed_connection_timeslices/T443_FINDINGS.md) correctly leave the independent earlier process unresolved. For every noise evaluation, HD signal-to-noise is the signed HD coefficient divided by its positive error. The sign is shared by construction. There is no independent history of a background process in those two columns. The original panel H maps each observed range to 0–2, so 1 is a sample midpoint. This is a different operation from projecting a direction on the sky.

The later [Time-facing theory ``1 and 7](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md) separates a trace from what sustains it across cycles. My reading of T443 is that we have unusually good records of the trace and the instrument. The onset of a physical connection, its persistence mechanism and a claim of determinism remain open.

## All 21 windows

Source columns come from the [single-pattern history](../analysis/pulsar/T443_delayed_connection_timeslices/results/T443_SCOS_EXPOSURE_HISTORY.csv) and [joint history](../analysis/pulsar/T443_delayed_connection_timeslices/results/T443_MCOS_EXPOSURE_HISTORY.csv). All scores are median signal-to-noise ratios. The last column uses unrounded medians. MJD is the end date in Modified Julian Days. Every row starts at MJD 53216, so successive rows share most observations.

| End MJD | Years | Pulsars | HD alone | Joint HD | Joint monopole | Joint dipole | HD lead |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 55420 | 6.034 | 14 | −2.839 | −2.540 | 0.376 | −0.538 | −2.916 |
| 55603 | 6.535 | 15 | −1.459 | −1.342 | 0.161 | −0.636 | −1.504 |
| 55785 | 7.034 | 16 | −1.136 | −0.915 | 0.734 | −0.680 | −1.649 |
| 55968 | 7.535 | 17 | −1.656 | −1.672 | 0.489 | −0.176 | −2.160 |
| 56151 | 8.036 | 20 | −1.546 | −1.473 | 0.352 | −0.173 | −1.825 |
| 56333 | 8.534 | 24 | −0.990 | −0.998 | 0.855 | −0.589 | −1.854 |
| 56516 | 9.035 | 24 | −0.788 | −0.583 | 0.533 | −0.775 | −1.116 |
| 56698 | 9.533 | 24 | −0.846 | −0.629 | 1.087 | −1.056 | −1.715 |
| 56881 | 10.034 | 28 | −0.878 | −0.922 | 1.273 | −0.808 | −2.196 |
| 57064 | 10.535 | 29 | 0.084 | 0.406 | 1.594 | −1.343 | −1.188 |
| 57246 | 11.034 | 34 | −0.368 | −0.384 | 1.848 | −1.171 | −2.232 |
| 57429 | 11.535 | 34 | 0.039 | 0.035 | 2.222 | −1.208 | −2.187 |
| 57612 | 12.036 | 41 | 0.577 | 0.165 | 2.035 | −0.793 | −1.869 |
| 57794 | 12.534 | 45 | 0.536 | 0.205 | 2.085 | −0.871 | −1.880 |
| 57977 | 13.035 | 45 | 0.984 | 0.472 | 1.345 | −0.361 | −0.873 |
| 58159 | 13.533 | 45 | 1.093 | 0.658 | 1.359 | −0.368 | −0.700 |
| 58342 | 14.034 | 45 | 1.294 | 0.870 | 1.594 | −0.608 | −0.723 |
| 58525 | 14.535 | 52 | 2.250 | 2.164 | 2.869 | −2.003 | −0.705 |
| 58707 | 15.034 | 54 | 3.282 | 2.857 | 3.315 | −1.987 | −0.458 |
| 58890 | 15.535 | 67 | 3.383 | 2.358 | 1.806 | −0.180 | +0.552 |
| 59073 | 16.036 | 67 | 5.013 | 2.982 | 2.535 | 1.124 | +0.446 |

**Source check.** I read both original Figure 9 Feather files in the local T442 source copy and checked their SHA-256 values against the T443 protocol. I selected start 53216, end above 55237, excluding 59072 as in the source notebook. Each file gave 21 windows of 500 noise evaluations. The pulsar counts matched. All 294 medians matched exactly for `HD`, `HD_ERR`, `MONO`, `MONO_ERR`, `HD_SNR`, `MONO_SNR` and `DIPOLE_SNR` across both files. This checks the saved summaries against the release. I did not refit timing data, train a model or run a new ARA experiment.
