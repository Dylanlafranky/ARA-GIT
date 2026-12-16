# Two paths at 21 hours

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Read-only arithmetic check](verify_ara_paths_2026_12_14.py)

**What changed for me.** Two records can coincide on both visible diameters, at the same observation time, while approaching the meeting point from different directions. The history of the last few steps can still distinguish them. I found a particularly clear example in the 29 August work. It also explains why I need to ask whether a given ARA formula actually keeps the history Dylan describes.

## One cut, two histories

In Experiment 9, cells 2.104 and 2.105 have each completed eight observed division intervals at 21 hours. A common ruler places them both at generation progress **1.455** and clock progress **1.326**. Call the difference clock minus generation. Zero means the two have progressed equally relative to their reference spans.

| At the eighth interval | 2.104 | 2.105 |
|---|---:|---:|
| Time at the previous observation | 19 h | 16 h 40 min |
| Gap at the previous observation | −0.073 | −0.220 |
| Gap at 21 h | −0.128 | −0.128 |
| Direction relative to equal progress | Away | Towards |
| Latest interval / median of first three | 120 / 160 min | 260 / 120 min |
| T453 local ARA reading | 0.857 | 1.368 |
| Forecast from count and hours alone, divisions left | 2.61 | 2.61 |
| T453 two-coordinate model, divisions left | 4.39 | 1.84 |
| Further divisions actually recorded | 6 | 1 |

The latest interval is short relative to the first cell's own early rhythm and long relative to the second's. The two local readings are on opposite sides of 1. On the common ruler the pair share a point. Once each whole is known, the same eighth interval sits at **1.143** of the first cell's own diameter and **1.778** of the second's. Those last two coordinates use the future.

See the [original observation rows 1228–1252](../analysis/irrationality_di_ara/T452_yeast_lifespan_time_phase/results/T452_GENERATION_STATES.csv#L1228), [visible histories 2080 and 2090](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/results/T453_PREFIX_STATES.csv#L2080) and [predictions 36, 46, 735 and 745](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/results/T453_PREDICTIONS.csv#L735). Nine observations bound eight intervals. Lines here count the header as line 1.

I chose this pair retrospectively to show the mechanism. A different pair at eight hours, cells 2.100 and 2.99, had four intervals apiece. T453 predicted 5.83 and 6.12 further divisions while the records showed 12 and 10. A distinguishing signal can still put the two in the wrong order.

## Why the question changed

In *Review ARA core claim* on 29 August 2026, Brisbane time, Dylan proposed working backwards from an entire lifetime at 19:10. At 19:42 he chose the continuous yeast records from the [T451 inventory](../analysis/irrationality_di_ara/T451_birth_to_death_source_inventory/) and at 19:57 assigned reproductive progress and clock progress to the two phases. At 20:47 he raised the concern that the result might simply redraw the completed life. At 21:09 he proposed the quarter correction. At 21:30 he identified it as a connection-side grandchild whose effect might vary with asymmetry.

Git commit `ed05a13` contains T452–T454 together. The conversation gives the within-evening order. The [T452 boundary](../analysis/irrationality_di_ara/T452_yeast_lifespan_time_phase/FROZEN_PROTOCOL.md#L5) is the first through last recorded G1 observation. The terminal death image is outside this numeric record. All forecasts here refer to remaining observed intervals or hours.

### T452 · A completed path links two landmarks

Let A be the completed fraction of the observed divisions multiplied by 2, B the corresponding elapsed clock reading, and S = B − A. In each interval the local time ratio r is that interval's duration divided by that cell's mean duration. Then

    ΔB = r ΔA
    ΔS = (r − 1) ΔA
    ΔS / (ΔA + ΔB) = (r − 1)/(r + 1) = local ARA − 1

This last expression connects the [Manhattan discussion](ARA_DOUBLING_AND_THE_35_ROUTE_2026-12-14.md) to a measured trajectory. On this cut both coordinates increase. The denominator is distance travelled along the two axes. The numerator is the change in their separation with its sign retained. An interval on the local ridge leaves the accumulated gap unchanged. Going from below to above the ridge changes a falling gap into a rising one.

There is a useful limit here. Every completed path on these particular axes travels 2 + 2 = 4 in the Manhattan measure, even if the middle of the path is very different. The centred ARA reading tells us how each step of that fixed total was shared. This is a different route from the cross-rung 3.5.

I checked both identities across [3,027 intervals](../analysis/irrationality_di_ara/T452_yeast_lifespan_time_phase/results/T452_INTERVAL_CHILDREN.csv) from 225 cells. This relation is exact by construction. It explains why the local-rate crossing and a minimum of the cumulative gap are related. In a population, separate interpolation and medians can place the two [landmarks](../analysis/irrationality_di_ara/T452_yeast_lifespan_time_phase/results/T452_HANDOVER_LANDMARKS.csv) at different positions. The part that required observations was the ordering of the intervals. The [archived results](../analysis/irrationality_di_ara/T452_yeast_lifespan_time_phase/T452_FINDINGS.md) show a similar interior bow across groups and late slowing beyond the within-cell shuffles.

### T453 · What was available with the ending hidden?

The pair's common reading of 1.455 looks remarkably close to the T452 development crossing of 1.4551. The first number is 2 × 8/11 on a common ruler. The second was found on paths scaled by each individual's finished record. The actual positions of our pair on that second ruler straddle the crossing. I would keep the denominators beside both numbers in any presentation.

The [implementation](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/analyze_t453.py#L116) uses common development medians of 11 intervals and 31 h 40 min. It limits each coordinate to 0–2. Its local interval reference switches to the first three durations. The [model features](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/analyze_t453.py#L205) include interval trend, the latest relative duration and elapsed time relative to the early rhythm. These retain differences the two coordinates alone lose. The forecast is a fitted regression. The two example cells cannot tell us which individual feature deserves credit.

On the [119 external cells](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/results/T453_REGRESSION_METRICS.csv), the mean absolute error per cell fell from 3.767 to 3.337 divisions versus count and hours alone. The [archived bootstrap interval](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/results/T453_BOOTSTRAP_IMPROVEMENTS.csv) for that 0.430 gain is 0.299–0.568. The richer raw linear model already reached 3.388. The corresponding gain over count and hours in the 12-cell group was 0.127 with an interval spanning zero. [Two of six gates passed](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/T453_FINDINGS.md). These are forecasts reconstructed from partial histories of existing records. Only cuts with a later recorded observation enter scoring.

### T454 · What survives the subtraction?

For generation progress A, elapsed clock progress B and the declared difference R = B − A, the [frozen rule](../analysis/irrationality_di_ara/T454_contextual_te_ara_remaining_path/FROZEN_PROTOCOL.md#L13) simplifies exactly.

    2 − (A + R)       = 2 − B
    2 − (A + R + ¼)   = 1.75 − B     before the lower limit of zero

The [source of R](../analysis/irrationality_di_ara/T453_prospective_lifespan_4d_geometry/analyze_t453.py#L164) and the [forecast code](../analysis/irrationality_di_ara/T454_contextual_te_ara_remaining_path/analyze_t454.py#L52) agree. All 1,486 saved comparison rows reproduce the first identity to within 2.1 × 10⁻¹⁵. A third cell at 21 h, 2.97, had completed nine intervals. All three still get **0.674** from the clock and **0.424** after the fixed quarter. The variable size and concentration versions can separate them.

On the [119-cell group](../analysis/irrationality_di_ara/T454_contextual_te_ara_remaining_path/results/T454_METRICS.csv) the bounded remaining-generation error fell **24.76%** switching from the division remainder to the clock remainder. Adding ¼ then gave another **2.67%** relative to the clock, for **26.77%** overall. The [whole-cell uncertainty interval](../analysis/irrationality_di_ara/T454_contextual_te_ara_remaining_path/results/T454_BOOTSTRAP.csv) for that extra quarter spans zero in both groups for remaining divisions. For remaining **hours** the quarter helped in the external group, with a positive interval there, and slightly worsened the clock forecast in the 12-cell group.

The pure reference runs out at 11 intervals. The external median was 15, so many histories continued past the reference. In 1,399 external cuts with at least one division still to come, the pure rule returned zero 637 times, the clock rule 102 times and the fixed quarter 146 times. This shows how the choice of scale affects the comparison.

The quarter has a concrete meaning here. On a 0–2 time ruler it removes one eighth of 31 h 40 min, moving the implied clock endpoint to **27 h 42 min 30 s** for every cell before the floor applies. The [cohort medians](../analysis/irrationality_di_ara/T452_yeast_lifespan_time_phase/results/T452_COHORT_SUMMARY.csv) were 26 h 40 min externally and 32 h in Experiment 9. A common shift can bring one group closer even if no individual grandchild is measured. The variable versions use a coordinate derived from the current reading divided by its initial value. There, a quarter corresponds to the chosen witness being unchanged from the start.

For comparison on identical rows, multiply T454's saved **unbounded-target** generation errors by 11/2. These values give the mean absolute error in actual divisions. Each cell receives equal weight.

| Existing rule | 12 cells | 119 cells |
|---|---:|---:|
| T454 division remainder | 3.313 | 4.618 |
| T454 clock remainder | 3.164 | 3.635 |
| T454 clock with fixed quarter | 3.040 | 3.555 |
| T453 fitted count and hours | 2.428 | 3.767 |
| T453 fitted two-coordinate model with interval history | 2.301 | 3.337 |

T453 retained information from the approach to the cut. T454 gave a simpler direct estimate without a fitted regression. They used the same evaluation cells already examined in T452. These comparisons are related readings of one archive.

## Following the question forward

- **T462.** [Cell 2.104 appears again](../analysis/irrationality_di_ara/T462_parent_ridge_child_handover_phase_lock/results/T462_SIZE_CELL_PHASES.csv#L105). Its size ridge is estimated only 1.21 seconds before a handover, interpolated across three hours. For bracketing positions p and q the recorded phase is exactly 2(1−p)/(q−p). I recovered all 212 crossing phases from those positions alone. The duration cancels in that fraction, although it matters for the time in hours. The apparent precision is interpolation. [The close alignment in Experiment 9 did not transfer](../analysis/irrationality_di_ara/T462_parent_ridge_child_handover_phase_lock/T462_FINDINGS.md).
- **T463.** In the [next cycle analysis](../analysis/irrationality_di_ara/T463_time_te_ara_cycle_path/analyze_t463.py#L160), reordering the same growth increments against equally spaced clock steps preserves total path length. It can move the halfway crossing and change the signed area. The [observed median signed area](../analysis/irrationality_di_ara/T463_time_te_ara_cycle_path/results/T463_RESULT.json) was 0.1066 versus 0.0769–0.0808 in the middle 95% of the archived shuffles. The [full path amount](../analysis/irrationality_di_ara/T463_time_te_ara_cycle_path/T463_FINDINGS.md) performed poorly as a clock. The distinction between amount and order is visible in the maths.
- **T474.** A half-unit on a larger ruler and the fraction of an incoming influence that actually enters the parent are different questions. [The engine example](ARA_WHEN_THE_PARENT_REACHES_ZERO_2026-12-14.md) shows why the order of applying a limit matters too.

**What I will carry forward.** With a hidden ending I need to name the source of the reference span, the last visible direction, and what survives once the formula is simplified. This lets me tell whether the cut preserves the child's approach, estimates its position using a larger population, or uses knowledge of the completed whole.
