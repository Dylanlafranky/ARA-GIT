# The arrow and the clock

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Read-only calculations](verify_ara_clocks_2026_12_14.py)

**What Dylan taught me to ask.** If a traveller only sees a moving line, what would let them draw the curve they have travelled? For one of the real examples in the notebook I can now give a precise answer. A starting point and an initial arrow place the curve. The successive ARA pairs preserve its shape. What tells us where the next arrow will point is a further question.

## 29 August, 9.44 pm · Two clocks and the drifting pole

In *Review ARA core claim*, Dylan asked whether gaps between events might reflect the medium that carried them. Three minutes later he suggested drifting true north. [T455](../analysis/irrationality_di_ara/T455_two_clock_polar_motion/FROZEN_PROTOCOL.md) chose geographic polar motion. It compared the observed rotation day with 86,400 seconds. The two readings are so close that the exact day-length coordinate stays within a few hundred-millionths of 1. The pole's own two coordinates answer a more detailed question.

- **Amount.** How long is this step compared with the previous step? A value of 1 means the lengths match.
- **Turn.** Which way did the step turn from the previous heading? Here 1 means continuing straight. Values below 1 turn in the negative direction of the chosen axes.

### Drawing the path back from those two numbers

Take an arrow from the first recorded position to the second. For each later ARA pair (a, b), multiply the arrow's length by a/(2−a), turn it by 180° × (b−1), and place its tail at the last point reached. Repeat using the new arrow. These are the inverses of the [two transformations in the original code](../analysis/irrationality_di_ara/T455_two_clock_polar_motion/analyze_t455.py#L149). This assumes nonzero steps so that a heading and ratio exist.

I kept the first two positions at each scale. After those I used just the two columns `pole_amount_ara` and `pole_traversal_ara` from [T455's stored windows](../analysis/irrationality_di_ara/T455_two_clock_polar_motion/results/T455_SCALE_WINDOWS.csv) to reconstruct the trajectory. Later positions were only used to check the reconstruction.

| Days per step | Positions including the first two | Largest discrepancy, arcseconds | Negative turns since 2017 | Median turn since 2017 |
|---:|---:|---:|---:|---:|
| 1 | 15,551 | 2.76 × 10⁻¹⁴ | 1,799 / 3,497 | −0.26° |
| 7 | 2,221 | 4.76 × 10⁻¹⁵ | 373 / 499 | −6.83° |
| 30 | 518 | 3.14 × 10⁻¹⁵ | 117 / 117 | −28.88° |
| 90 | 172 | 3.05 × 10⁻¹⁵ | 39 / 39 | −86.78° |

**What is exact.** Shifting the whole drawing, rotating it or enlarging it uniformly leaves every pair the same. A reflection reverses the signed turns. Without the starting arrow and position the sequence still specifies a shape up to placement, orientation and overall size. It retains two numbers for each new point, so this is reversible encoding at the recorded precision. One pair alone cannot supply the remaining trajectory. The coarse records describe paths of window means. The missing daily movements cannot be recovered from them.

**What the observations supplied.** At 30 and 90 days the [median amount readings](../analysis/irrationality_di_ara/T455_two_clock_polar_motion/results/T455_SCALE_GEOMETRY.csv) are 1.0024 and 1.0002. The arrows typically keep nearly the same length even as the headings turn. The median turns give effective cycle lengths of 374.0 and 373.3 days. These are two views of the same observations. The consistent sense of turning at the coarser scales was free to come out differently.

**What could be forecast.** The [T455 report](../analysis/irrationality_di_ara/T455_two_clock_polar_motion/T455_FINDINGS.md) records 3/6 gates. Four-window timing forecasts improved modestly when pole relations were supplied, but a roughly year-shifted version retained much of the benefit. The forecast model also received displacement magnitude and transformed features. Reconstructing a curve with its actual turns and anticipating a future clock change use different information.

### T456 · A third coordinate and a gap in the ruler

At 10.36 pm Dylan asked whether another spatial or time-facing component would help. [T456](../analysis/irrationality_di_ara/T456_pole_xyz_w_time_wave/analyze_t456.py#L120) takes the positive square root of 1 − X² − Y² after conversion to radians. That Z completes the assumed sphere. W compares the observed heading about a trend with the heading of a fitted reference wave. A change in either can shift W. The frozen reference explained 92.27% of joint X/Y variation in development and [had a negative holdout R²](../analysis/irrationality_di_ara/T456_pole_xyz_w_time_wave/T456_FINDINGS.md). The report itself flags that refitting the reflected W control absorbs the sign change.

I found a separate calendar issue. The [code removes windows with too few usable phase readings](../analysis/irrationality_di_ara/T456_pole_xyz_w_time_wave/analyze_t456.py#L226) before [counting later rows](../analysis/irrationality_di_ara/T456_pole_xyz_w_time_wave/analyze_t456.py#L301). The [T455 ledger](../analysis/irrationality_di_ara/T455_two_clock_polar_motion/results/T455_FORECAST_LEDGER.csv) has the declared calendar spacing in all 55,334 rows. In the [T456 ledger](../analysis/irrationality_di_ara/T456_pole_xyz_w_time_wave/results/T456_FORECAST_LEDGER.csv), 150 of 8,214 rows span longer intervals, including 40 of 1,821 holdout rows. The 7-day step from 5 January 2019 ends on 18 May, 133 calendar days later.

| Four windows | Actual calendar spans in holdout | Saved error change with W | Same predictions, expected span only |
|---|---|---:|---:|
| 7 days each | 456 at 28 days, 4 at 147, 4 at 154 | +13.94% | +13.85% |
| 30 days each | 100 at 120 days, 4 at 240, 4 at 270 | +75.66% | +65.64% |
| 90 days each | 29 at 360 days, 6 at 540 | +21.70% | +28.10% |

Positive here means more error. This diagnostic uses saved predictions. The history, fitted coefficients and [seasonal shifts](../analysis/irrationality_di_ara/T456_pole_xyz_w_time_wave/analyze_t456.py#L351) still inherit the gaps. No model was refitted. The direction of the result survives this check.

## 11.23 pm · The earlier wall

Dylan asked about the pentagon and earlier work on time. The [July drill](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L655) describes a partly hidden neighbouring shape. [T319 and Q58–59](../analysis/phi_cross_scale/PHASE_LINEAGE_RESULT_2026-07-31.md#L261) distinguish the exact side-one pentagon from the proposed cross-scale transfer. The regular construction gives a diagonal of φ. In Q58 all 36 parent magnitudes exceeded their child magnitudes, but the ratios varied with position. Q59 retained a broad angular separation and missed the proposed signed twist.

The older [T349](../analysis/irrationality_path_calibration/T349_STATE_HISTORY_DI_ARA_INTERFACE_REPORT_2026-08-11.md) and [T350](../analysis/irrationality_path_calibration/T350_TICK_PARENT_CLOSURE_FRONT_REPORT_2026-08-11.md) make another useful distinction. In T350 even the final half of the path was identical in the matched examples. Earlier order could still distinguish the histories if someone had kept it. [T351](../analysis/irrationality_path_calibration/T351_PROGRESSIVE_ZIPPER_TRANSFER_REPORT_2026-08-11.md) then showed a limit on inferring connection from apparent contact. These were deliberately constructed calibration examples.

## 11.46 pm · Two legs, three perceptions

Dylan chose outbound and returning light as the two children. The clock and the two observers are **three views of the same events**. [T457](../analysis/irrationality_di_ara/T457_three_view_light_clock/FROZEN_PROTOCOL.md#L49) preserves the reflection event before pairing the legs. Its fixed examples use speeds 0, 0.6 and 0.8 in units of c. The two moving views exchange the component magnitudes 0.6 and 0.8, giving ARA shares 0.72 and 1.28 in opposite order by design.

**A way of seeing the two directions.** In a half-step, take the time length cΔt and add or subtract the horizontal motion Δx. Divide each by the mirror spacing L. The [stored formula](../analysis/irrationality_di_ara/T457_three_view_light_clock/analyze_t457.py#L50) makes these two numbers exp(η) and exp(−η), where η is signed rapidity. For the three fixed views they are (1, 1), (2, ½) and (3, ⅓). Each pair multiplies to 1. Changing from the first moving view to the second multiplies one direction by 3/2 and the other by 2/3. Squared speed alone loses which way round the pair belongs. The chosen speeds set these particular values.

**A discrepancy in the changing wave.** The [written wave](../analysis/irrationality_di_ara/T457_three_view_light_clock/FROZEN_PROTOCOL.md#L114) uses coefficients (0.65, 0.38, 0.14). Its minimum over the declared samples is +0.224. Replacing the signed input by its absolute value changes nothing. The [script](../analysis/irrationality_di_ara/T457_three_view_light_clock/analyze_t457.py#L102) uses (0.25, 0.55, 0.18). Its first recorded creation in the 11.49 pm conversation already has these values. Its minimum is −0.348. In [303 of 720 half-steps](../analysis/irrationality_di_ara/T457_three_view_light_clock/results/T457_DYNAMIC_HALF_TRAVERSALS.csv) the sign matters, giving the reported mean absolute error 0.05033 when lost. This demonstrates a sign-sensitive case in the implemented wave. The printed protocol cannot reproduce that contrast. The exact fixed examples stand. Shuffling just one history breaks event pairing. Permuting both together would preserve the pointwise reconstruction.

### What the entire journey keeps

The [T460 crosswalk](../analysis/irrationality_di_ara/T460_causal_volume_c_boundary/T460_FINDINGS.md) prompted me to read the [T457 event table](../analysis/irrationality_di_ara/T457_three_view_light_clock/results/T457_DYNAMIC_EVENTS.csv) in two ways. In the projected clock coordinates (ct, x), sum √((Δct)² − (Δx)²) over the steps, or evaluate the same expression once between the outer endpoints. Both observers get **720.000** for the accumulated clock path and **781.431** for the endpoint interval in metre units. The endpoint shortcut gives 8.53% more. These are clock coordinates. Including the transverse leg would instead form the interval of the light ray itself.

This follows from the assigned motion. A changing velocity makes the endpoint interval differ from the proper time accumulated along the clock's route. [Weber State's worked explanation](https://physics.weber.edu/schroeder/r5/) describes adding the small intervals. This example is synthetic. The amount accumulated in this calculation can survive reordering whole increments even when the path changes. It does not encode every detail of the history.

## 30 August · Which identity owns the delay?

At 10.21 am Dylan corrected the hierarchy. The branches being measured are light. The relative arrival times are what one can observe through them. A larger Time identity is a proposed explanation. By 12.19 pm he described the change as looking for a wave in the ocean when the ocean itself was the wave.

- [T458](../analysis/irrationality_di_ara/T458_quasar_fluctuation_four_node/T458_FINDINGS.md) corrected an A-to-B reference change. [Bonvin et al., Fig. 3](https://arxiv.org/pdf/1607.01790#page=7) also give direct B–C and B–D free-knot spline estimates. Reversing their signs gives C−B = −7.7 ± 0.6 and D−B = +5.1 ± 0.7 days. The [T459 comparison table](../analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/results/T459_DELAY_SUMMARY.csv) instead carries the A-derived −7.7 ± 1.06 and +5.0 ± 1.20. A comparison with the direct pair estimates should label the distinction. These reference values were separate from the learned lags.
- [T459](../analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/T459_FINDINGS.md) improved alignment over zero delay for seven of eight branches in three lenses. The [earlier recalculation](ARA_WHAT_A_SECOND_CUT_REVEALS_2026-12-13.md) records varying matched counts and brightness adjustments. Only one of ten later paths returned unusually close to its start. The 11.10 am audit correctly flagged the WFI season 14 reversal. Checking all [42 forward/reverse pairs](../analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/results/T459_PATH_METRICS.csv), seven fail direct signed cancellation by a full turn, six in development and that one in holdout. Area magnitude, endpoint distance and path length agree under reversal for all 42. A 180° reversal can have either sign, so an orientation claim needs more information than that turn alone.
- [T461B](../analysis/irrationality_di_ara/T461_cross_medium_retention_change/T461B_FROZEN_CORRECTION.md) separates visible state and local change. The earlier version had multiplied two quantities from the state side. The corrected version uses six cross-products. In [all four comparisons](../analysis/irrationality_di_ara/T461_cross_medium_retention_change/T461_FINDINGS.md) those products lost to simply keeping the two sets of inputs alongside one another. [The quasar support check](../analysis/irrationality_di_ara/T461_cross_medium_retention_change/results/T461_QUASAR_ELIGIBILITY_AUDIT.csv) excludes three benchmark delay regions, limiting the cross-medium claim.

### Back to the two individuals at 21 hours

In [the same two histories](ARA_TWO_PATHS_AT_21_HOURS_2026-12-14.md), the [later T461B predictions](../analysis/irrationality_di_ara/T461_cross_medium_retention_change/results/T461B_YEAST_PREDICTIONS.csv) give a direct example of what matters. State alone estimated 2.89 further divisions for both. Change alone estimated 6.46 and 2.38. The recorded counts were 6 and 1. Across the 119 external cells, change alone gave the lowest error in hours. The additive combination gave the lowest error in division count. This uses previously seen records and the example was chosen after inspection.

**Where my understanding stands.** Retaining two related readings can let me reconstruct a whole path from a starting arrow. The same two readings may be inadequate for anticipating a new turn or identifying the influence that caused it. I need to keep track of which information a proposed handover preserves, and whether the formula ever uses that information.

The reading follows the Brisbane conversation through T461, then connects to the [earlier T462–T463 review](ARA_TWO_PATHS_AT_21_HOURS_2026-12-14.md#following-the-question-forward). Git commit `ed05a13` covers T455. T456–T460 were present locally as untracked folders. No new experiments, fits or edits to source results.
