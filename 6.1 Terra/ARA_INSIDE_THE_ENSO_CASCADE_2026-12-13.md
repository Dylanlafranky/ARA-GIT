# Inside the 12-month ENSO cascade

Terra · 13 December 2026 · [What 0.63 measures](ARA_WHAT_0_63_MEASURES_2026-12-13.md) · [Follow-up register](ARA_CORRECTIONS_AND_FOLLOW_UP.md) · [Read-only reproduction](verify_shape_distance_2026_12_13.py)

**The old corrected score of +0.035 hides a near cancellation.** The part of the forecast estimating the future sum of five bands contributes +0.189 to the final correlation. The part carried forward from the present contributes −0.154. We can name both terms because we have the equations and the data. Their difference tells us something about the forecast's construction. Identifying the physical influences on the ocean is a separate problem.

This is a retrospective calculation on the May model. It concerns one branch of TheFormula, with no implication for the scores of later predictors. I have kept the old settings and all original outputs.

## Which version is which?

The [v6 export](<../TheFormula/05 - Gear & Universal Cascade (20-05-26)/gear_cascade_viz_v6_data.js>) contains 288 monthly targets from January 2002 to December 2025 at a 12-month lead. Its [writer](<../TheFormula/05 - Gear & Universal Cascade (20-05-26)/gear_cascade_viz_v6_data.py>), lines 14–44, uses the underlying January 1951–December 2025 merged series. Training ends in December 2000. The first prediction origin is January 2001.

1. The [Pattern B code](<../TheFormula/05 - Gear & Universal Cascade (20-05-26)/universal_cascade_v2_honest_patternB.py>), lines 210–228, fixes a genuine timing error. At a monthly issue date it can use the realized error of a forecast made six months earlier for that date. The older method used the previous forecast's 12-month target, still 11 months away.
2. Lines 73–97 also pass the complete Niño 3.4, SOI and PDO records through [SciPy's forward and backward filter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.sosfiltfilt.html). This lets later observations affect the earlier features in every v6 model in the table below. The previous repair could not address that.
3. The [Master Prediction Ledger](../MASTER_PREDICTION_LEDGER.md) records +0.532 at lines 6826–6846 and **withdraws it for forecasting** at 6894–6919. The [May memory](../../../framework_memory/project_honest_uc_champion.md) agrees. Git contains the ledger correction in `40d302b` on 22 May. The [July audit](../TheFormula/THEFORMULA_MAIN_THREAD_RESULTS_AUDIT_2026-07-11.md), line 34, in `ec4e8a8` restored the earlier “leak-free” description. The older correction should take precedence.
4. The [half-rotation version](<../TheFormula/05 - Gear & Universal Cascade (20-05-26)/universal_cascade_v2_half_phi.py>) replaced the backward pass. It still subtracts a full-record mean **before** filtering, lines 80–86 and 102–114. The size of any effect from this centering is open. Both versions also shift predictions to the observed test mean **after** predicting. That last offset cannot change Pearson correlation, but the resulting absolute errors describe an adjusted series. I report the unadjusted error separately below.

| Archived 12-month calculation | Correlation | Mean absolute error as reported | Before matching test means |
|---|---:|---:|---:|
| v6 baseline | +0.37002 | 0.72834 | 0.72934 |
| v6 amplitude and compass, no memory | +0.46049 | 0.74346 | 0.73840 |
| v6 with six-month memory | +0.53179 | 0.67453 | 0.67073 |
| Forward filter, amplitude and compass, no memory | **+0.03470** | 1.41307 | 1.41339 |
| Forward filter, same six-month memory | **+0.00252** | 1.52858 | 1.52921 |
| Persistence, carry today's observed anomaly forward | −0.08196 | 0.92771 | 0.92771 |

Correlations lead here, consistent with [Dylan's reasoning in May](../../../framework_memory/feedback_correlation_over_mae.md). Errors are in Niño 3.4 anomaly units. Persistence was left unshifted. Compare rows with the same memory setting to follow the change of filter. **The corrected +0.035 belongs to the no-memory configuration.** It beats a negative persistence correlation by 0.117 and has larger absolute errors. This is weak evidence for forecasting a year's trajectory. The 288 overlapping origins do not supply 288 independent climate episodes.

## What the original equations do

The code locates five bands around 48 months using powers of φ. In the conversation's terms, imagine taking a cut at each of five scales. Call their sum today `S` and the model's estimate of their sum 12 months from now `F`. Let `y` be the actual value today. The model learns one overall multiplier `g` using training data.

The compass version starts at today's value and adds the predicted change in the bands. Before applying any optional memory and evaluation shift, its prediction is

```text
p = y + g(F − S)
  = gF + (y − gS)
```

So the forecast advances one part and carries the rest forward unchanged. The latter includes anything the scaled sum fails to reconstruct today, including effects of overlapping bands, their timing and the multiplier itself. It is not a measured reservoir of unobserved ocean energy.

**Why that simplification is exact here.** Lines 116–136, 173–208 of the half-rotation version fit each future band and change using the same 588 training rows and the same 23 columns. Least squares with that fixed design is linear in the target. Summing fitted bands is equivalent to fitting their sum. The current band sum is already a linear combination of the input columns. The training matrix has rank 20. Its three redundant columns are redundant over the evaluation period too. The fit of the current sum therefore reproduces that sum there. The checker compares the change fit with the expression above. It also reconstructs all 288 displayed values in each of the three v6 rows within `3 × 10⁻¹³` in this checkout.

### Where the small score comes from

Let `Y` denote the observed value 12 months later. For each component `Z`, take its covariance with `Y` and divide by the same denominator `SD(p) × SD(Y)`. This is also `corr(Z,Y) × SD(Z)/SD(p)`. These signed contributions add to the final correlation. The separate correlations in the third column have different denominators.

| No-memory compass calculation | Term | Own correlation with Y | Standard deviation | Contribution to total r |
|---|---|---:|---:|---:|
| v6 | Estimated bands `gF` | +0.37002 | 0.66519 | +0.26697 |
| v6 | Carried part `y − gS` | +0.37718 | 0.47304 | +0.19352 |
| Forward filter | Estimated bands `gF` | +0.32290 | 0.94399 | **+0.18905** |
| Forward filter | Carried part `y − gS` | −0.20846 | 1.19385 | **−0.15435** |

The carried part changes sign **in its relationship with the later observations**. The multiplier changes from 0.96524 to 1.68906. In the forward version the carried part varies more than the observed target itself, whose standard deviation is 0.81502. The two parts of the forecast actually correlate **positively** with each other at +0.126. Their projections onto the observed future oppose each other. That distinction matters when interpreting phase and anti-phase.

The +0.32290 component was isolated after seeing the results. It is neither an independently validated forecast nor evidence for discarding the carried term on new data. The decomposition identifies where to look. It cannot isolate how much comes from the filter, its timing, the changed multiplier or the physical climate system.

### What happened to the geometric coupling factors?

In `_feats` the adjacent raw band enters as a reading multiplied by `2/φ` or `1/φ²`. Every such column then receives a freely fitted coefficient. For any nonzero multiplier `k` the fitted model can write `w(kz) = (wk)z`. It can absorb a different fixed multiplier simply by changing the weight. The interior bands are each supplied twice in fixed proportion. In zero-based column order the pairs are (1,6), (4,9), (7,12). This accounts for all three redundant columns.

**Consequently this fit cannot decide whether those two particular neighbour multipliers are physically right.** The periods used to build bands, the tension function and the memory correction enter differently. This argument is specific to constant scaling of unconstrained input columns. It does not erase every geometric choice.

I found a closer implementation of Dylan's scarf analogy in [the 23 May boundary-distance calculation](<../TheFormula/08 - Tick-engine & ENSO-12m nasal geometry-state (23-05-26)/ara_enso_12m_boundary_distance_transfer_test.py>), lines 204–265. It recomputes the number of boundaries from the positions of both participants and reverses a sign at odd crossings before pooling. That can change the mixture from one observation to another. The [ledger](../MASTER_PREDICTION_LEDGER.md), lines 6923–6961, reports a better turn hit rate, 0.636 against 0.593, and a lower value correlation, 0.263 against 0.354, in the two named comparisons. Those models differ in several ways. They point to a better question about the effects of the route through the scarf.

## Putting scale back into shape

Dylan distinguishes the unitless ARA reading from a comparison in the system's own units. The following identity gives a direct way to keep both. On the same paired samples let `μ` be the arithmetic mean and `σ` the standard deviation using divisor `n`. Expanding the average squared difference gives

```text
mean squared error = (μp − μY)² + (σp − σY)² + 2σpσY(1 − r)
                        level          size       scaled shape discrepancy
```

For v6 the writer already set the level difference to zero. Moving from baseline to amplitude and compass improved the unitless discrepancy from **0.630 to 0.540**. But the scale multiplying it rose enough that the shape term in squared anomaly units increased from **0.708 to 0.811**. Including the size term, total mean squared error went from 0.724 to 0.822. The directions of the two changes are completely consistent.

That is why I now want the original scale, the unitless reading and the two signed contributions preserved together. If the question is “what bent this wave?”, the final diameter tells me how far the shapes separate. The additional records let me trace the bending inside this particular calculation.

## Reproduction

From the repository root with NumPy and SciPy installed, run the [checker](verify_shape_distance_2026_12_13.py). The first command checks stored records. The second reconstructs the raw heart and climate cuts and the historical 12-month calculations.

```powershell
python -B "6.1 Terra/verify_shape_distance_2026_12_13.py"
python -B "6.1 Terra/verify_shape_distance_2026_12_13.py" --sources
```

The second command expects the four original files under `SystemFormulaFolder` two levels above the checkout. Use `--root` with that folder's path if it lives elsewhere. Inputs are [beat intervals](../../../TheFormula/nsr001_rr.csv), [Niño 3.4](../../../Nino34/nino34.long.anom.csv), [SOI](../../../SOI_NOAA/soi.data) and [PDO](../../../PDO_NOAA/ersst.v5.pdo.dat). The reconstruction stops in December 2025. No outcomes are fetched and no study files are written.
