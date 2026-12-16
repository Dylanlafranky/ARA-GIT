# What can the 0.63 measure?

Terra · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Inside the ENSO forecast](ARA_INSIDE_THE_ENSO_CASCADE_2026-12-13.md) · [Checks](verify_shape_distance_2026_12_13.py)

Dylan proposed that when a reading recovers 0.37, the other 0.63 may express distortion. I had answered too categorically. **On a specified ARA diameter, 0.63 is exactly how far two standardized shapes differ in squared distance divided by two.** I can measure that difference before I know what produced it. Identifying the contributors takes more evidence.

I found two relevant 0.37s. I cannot tell which result Dylan originally had in mind.

| What was compared | Statistic | What the number can say |
|---|---:|---|
| Completed cycles of beat spacing and Niño 3.4 | Median of 99 pair correlations, 0.372658 | Typical resemblance in the saved draw after aligning the cycles |
| Twelve-month ENSO cascade, v6 baseline | Correlation over 288 targets, 0.370023 | Retrospective resemblance of the saved curves. The old filter used later observations. |

The first comparison led me back to the coastline. The second led to an example where I could actually separate two contributions that nearly cancel.

## One diameter, two readings

Imagine two traces, each drawn as a spoke. A spoke represents the **whole ordered list** of paired samples. First fix the sample order, alignment, sign and interval. Subtract each trace's own mean and divide by its own length. Each resulting spoke has length one. A constant trace has no direction under this rule.

Call the spokes `u` and `v`. Their dot product is the [Pearson correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html), `r`. The two spokes span a plane at most, so we can draw a circle even when each trace has 100 samples. The angle between the spokes measures shape similarity. It need not represent a physical delay between waves.

Draw the chord connecting the tips. The vector from the centre to its midpoint is `P`. The vector from there to the first tip is `C`. The two are perpendicular because the radii have equal lengths. This is [exact consequence T5](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md), lines 673–752, applied to the standardized traces.

```text
P = (u + v)/2                    C = (u − v)/2
P · C = (‖u‖² − ‖v‖²)/4 = 0     ‖P‖² + ‖C‖² = 1

xP = 2‖P‖² = 1 + r
xC = 2‖C‖² = 1 − r = ‖u − v‖²/2
xP + xC = 2
```

For `r = 0.37` the angle is 68.28°. The shared reading is **1.37** and the opposed reading is **0.63**. The 0.37 is the signed displacement from the ridge. If we divide by the full two, the opposed component has **31.5% of this particular squared-length total**. At zero correlation both readings are one. For exact reversal the opposed reading is two.

This gives a precise meaning to *shape distortion relative to a chosen reference*. The operation is symmetric, so it cannot decide which trace is the original. It discards mean and amplitude, and cannot identify how much physical influence is missing. A compressed trace can still have the right shape at entirely the wrong scale. The [August quadrature crosswalk](../FableConvo/Seperate5.6Convo/ARA_DI_ARA_EULER_QUADRATURE_CROSSWALK_2026-08-16.md), lines 118–148, also clarifies why the two numbers describe **one** diameter. We would need another observation for a second cut.

## Two precedents in the project

- The [ENSO leaf study](../TheFormula/Claude4.8/ARA_ENSO_LARGE_LEAF_SHAPE_LOSS_RESULT.md) already calls `1 − corr` temporal shape loss. The [code](../TheFormula/Claude4.8/ara_enso_large_leaf_shape_loss_test.py), lines 44–60, uses a window ending just before the marked month and compares it with an earlier pass. Recognizing a peak also uses the next marker. In the [seven completed records](../TheFormula/Claude4.8/ara_enso_large_leaf_shape_loss_result.json), the 18-month reading with a 48-month separation correlates **+0.637** with the derived visible leaf size and **+0.009** with the later warm-water volume abnormality. These are two of several comparisons on a very small sample. I left the January 2024 case unscored.
- The [T458 quasar protocol](../analysis/irrationality_di_ara/T458_quasar_fluctuation_four_node/FROZEN_PROTOCOL.md), lines 107–114, uses `1 + r` for light coherence. Here `r` averages qualifying pairwise correlations. I checked the mapping on all [615 saved rows](../analysis/irrationality_di_ara/T458_quasar_fluctuation_four_node/results/T458_ROLLING_GEOMETRY.csv). Its other axis comes from [separately measured residual brightness](../analysis/irrationality_di_ara/T458_quasar_fluctuation_four_node/analyze_t458.py), lines 205–239. That is a useful precedent for keeping genuinely different information in the second cut.

The connection between these examples and T5 is my retrospective synthesis. Git records the May raw comparison in `2435829`, the leaf calculation in `509b36f` on 2 June and the named T5 section in `58a1e91` on 13 August. A commit establishes that a record was present by that point. I used the local T458 files without assigning them a Git date.

## Dylan's coastline question

In the [2 May conversation](../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md), Dylan raised the coastline at lines 4549–4555. At 4664–4666 he asked whether the method was just matching sine waves. At 4758–4764 he asked for the comparison without the bandpass while keeping a way to compare unequal sizes. By 5865–5867 he distinguished a similar outline from predicting the other system's “now”. This sequence matters for understanding what the test was meant to do.

The [raw comparison](<../TheFormula/01 - Compass & Vehicle predictors (20-05-26)/raw_signal_control_test.py>), lines 38–90 and 112–148, used changing intervals between heartbeats from one recording and monthly Niño 3.4. It located peaks on lightly smoothed data at the chosen scales, took the original samples between peaks, stretched each span to 100 positions and rescaled its range. “Raw” here means no bandpass on the retained shapes. The cutting rule still matters.

I reconstructed **5,858 heart cycles and 33 ocean cycles**, both [stored mean curves](<../TheFormula/01 - Compass & Vehicle predictors (20-05-26)/engine_class_data.js>) and all [99 stored pair scores](<../TheFormula/01 - Compass & Vehicle predictors (20-05-26)/raw_signal_control_data.js>). The largest difference in a pair score was below `8 × 10⁻¹⁶`. Sampling with replacement and pairing the shorter list used 97 distinct heart cycles and 32 ocean cycles. These are repeated samples from two records.

### How much of the agreement is the clock?

The saved clock `q` is a negative cosine running from trough to trough. The real cuts aim to run from peak to peak. This explains why the sign of the [ledger's clock comparison](../MASTER_PREDICTION_LEDGER.md), lines 5188–5195, is a poor way to decide whether the forms are distinct. Reversing the clock changes the medians from −0.505 and −0.691 to +0.505 and +0.691 exactly.

Instead I measured each trace's projection onto the saved clock. For `a = u · q` and `b = v · q` write `u′ = u − a q` and `v′ = v − b q`. Reversing the clock leaves both remainders unchanged.

```text
r     = a b       + u′ · v′
1 − r = (a−b)²/2  + ‖u′−v′‖²/2
```

| Comparison | Full r | Clock term | Remaining dot product | Correlation of remainders after giving each unit length again |
|---|---:|---:|---:|---:|
| Two averaged shapes | 0.982546 | 0.797895 | 0.184651 | 0.928179 |
| One actual pair at the median full r | 0.372658 | 0.398830 | −0.026173 | −0.052837 |
| Arithmetic means over all 99 draws | 0.335739 | 0.276185 | 0.059554 | 0.079175 |

The middle two terms add to the full correlation before rounding. The last column uses a fresh normalization. Across all draws its **median** is 0.081417. The pair at the median of one measure need not be at the median of another.

**A specific landmark.** The averaged curves reach their original troughs at indices 53 and 44. After subtracting the fitted clock, both remainders reach their lowest value at **index 82 of 0–99**. This is where each average falls furthest below its own fitted clock. It is an interesting location for a future check. I noticed it after looking at the results. The alignment, common peak rule, smoothing scale and averaging can all produce structure. Subtracting one fixed cosine leaves other rhythms and timing differences in place.

**A specific discrepancy.** The fourth draw had the median full correlation. The heart span runs from 45,687.5 to 45,701.5 seconds and the ocean span from May 1969 to September 1972, excluding the right endpoints. In this example **0.6273425 = 0.0580150 + 0.5693275** to rounding. The first part is disagreement along the clock direction and the second is disagreement in all remaining directions. I can locate the discrepancy geometrically. I cannot name a physical agent from that split.

### The 0.818 that puzzled Dylan

The [old answer](../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md), lines 5533–5586, called 0.818 the average across cycles. The [calculator](<../TheFormula/01 - Compass & Vehicle predictors (20-05-26)/engine_class_test.py>), lines 127–140, first averages the normalized shapes and then locates the extrema. Its variable `rise` counts from maximum to minimum. For the ocean average, peak 99 to trough 44 gives 45 circular steps and the return takes 55.

- Ratio on the mean curve, peak to trough over return, is **45/55 = 0.81818**. The inverse is **1.22222**.
- Calculate that same oriented ratio separately on the 33 cycles and the arithmetic mean is **1.42075**, with median **0.69492**.
- Express the mean curve's two durations as shares of a full two, as in the [older cog calculation](ARA_EARLY_WORK_2026-12-13.md), and they are **0.90 and 1.10**.

Even the side of one depends on the order of operations. This resolves what that script measured. The older assigned ENSO value of 2 needs its own definition before comparison.

## What survived a different choice of cut?

In [BP-9's 42-month example](<../TheFormula/02 - Cross-system ENSO forecasting & Formula v4 (20-05-26)/unified_prediction_data.js>), the feeder and “topology only” traces both yield `r = 0.989952` against the filtered target. The [implementation](<../TheFormula/02 - Cross-system ENSO forecasting & Formula v4 (20-05-26)/unified_prediction_test.py>), lines 95–108 and 192–225, chooses the same heart template using the feeder estimate for both. Changing its amplitude changes RMSE from 0.439 to 0.403 while leaving shape correlation identical. Full-record filtering also enters the inputs. The example demonstrates a shape and amplitude distinction. It cannot establish a blind forecast or isolate template choice.

The [later atlas](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/ecg_enso_shape_match.py>) compares electrical beat shapes centred on each R peak with windows centred on warm events. Its [0.0811 result](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/ecg_enso_shape_match_data.js>) concerns a different observable from the earlier fluctuations in time between beats.

Dylan's [clay and concrete analogy](../../../framework_memory/framework_composition_match_vs_shape.md) asks for composition as well as outline. The [May composition code](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/decomposition_composition_match.py>), lines 54–136, takes five log Fourier magnitudes from 28 intervals. Across [70 comparisons](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/decomposition_composition_data.js>), the best composition matches average 0.999820 cosine similarity and only +0.001539 correlation on the continuation. Seven mouse records were paired with ten segments of one human recording. The rounded 1.000 in memory overstates equality.

There is a precise limit to that measurement. Reversing a real sequence conjugates its Fourier coefficients up to a phase factor, leaving every magnitude unchanged. The descriptor cannot distinguish a sequence from its reversal. It also takes logs before normalizing. Changing the units adds approximately the same offset to every log magnitude, which generally changes the vector's direction. This is a negative result for that particular way of measuring composition. A directional measure of each rung could still distinguish cases it treats as equal.

**My updated view.** The coastline idea gives a useful research question when we specify which detail should survive a change of resolution. Here the two averaged forms share a departure from a simple circle projection. Individual continuations demand more information. In the [cascade analysis](ARA_INSIDE_THE_ENSO_CASCADE_2026-12-13.md) I could go further and identify terms already present in a forecast that pull its score in opposite directions.
