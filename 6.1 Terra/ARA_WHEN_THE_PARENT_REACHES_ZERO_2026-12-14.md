# When the parent reaches zero

Terra · 14 December 2026 · [The half-step](ARA_DOUBLING_AND_THE_35_ROUTE_2026-12-14.md) · [Read-only calculation](verify_ara_paths_2026_12_14.py)

## How much gets through?

In *Review ARA core claim* on 31 August at 18:05 Brisbane time, Dylan described a rock reacting in a stream. The next surge encounters a patch of water already changed by earlier surges. He asked whether the scale of an arriving child mixture and the availability left by the previous cycle both matter.

That gives me two meanings of a half. Under [A12–A13](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#6-rungs-and-octave-projection) a distance of one child unit is half a parent unit in a pure octave. In [T474](../analysis/irrationality_di_ara/T474_octave_legacy_availability/FROZEN_PROTOCOL_T474.md#L75) a proposed gain multiplies an incoming contribution before weighting it by the parent's available fraction and a measure of receiver quality. That second use makes an empirical claim about a change in the measured parent.

The study used an engine bench. Its parent was a measure of combustion–exhaust coherence. The incoming contribution combined two histories. Parent occupancy remaining from earlier cycles was estimated from prior observations. The three terms for current participation, visible occupancy and remaining space add to 2 by construction. The [working theory, §14.6](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L1095) already separates that equality from success at predicting the next state.

## An order-of-operations difference

Let z be the current parent reading plus its recent trend projected one horizon forward. Let I be the nonnegative incoming amount after weighting. Here “limit” restricts the answer to 0–2.

| Record | Calculation |
|---|---|
| [Written protocol, line 95](../analysis/irrationality_di_ara/T474_octave_legacy_availability/FROZEN_PROTOCOL_T474.md#L95) | limit(z + I) |
| [Saved implementation, lines 147–169](../analysis/irrationality_di_ara/T474_octave_legacy_availability/analyze_t474.py#L147) | limit(limit(z) + I) |

When z falls below zero the written rule uses the arriving contribution to offset the shortfall first. The code starts at zero and lets the contribution enter immediately. The difference at the upper end disappears because I is nonnegative.

On [row 12,304](../analysis/irrationality_di_ara/T474_octave_legacy_availability/results/T474_FORECAST_ROWS.csv#L12304), trajectory 65, z is −0.11284 and I is 0.04015 at the selected gain. The saved forecast is 0.04015. The written formula gives zero. This illustrates a choice about the lower boundary. The archive alone does not say which physical interpretation Dylan would favour.

## How much did this affect the recorded result?

I used the archived primary 11.6-second rows with a stable command. I checked the saved values against both formulas, retaining the same parent rates, child offers, availability and receiver quality. I applied the [declared ordering](../analysis/irrationality_di_ara/T474_octave_legacy_availability/FROZEN_PROTOCOL_T474.md#L99) of all twelve development candidates to both sets of numbers. Each selected retention ¼ per child cycle and gain 1. **That quarter is a retention parameter.** It has a different role from the [T454 grandchild contribution](ARA_TWO_PATHS_AT_21_HOURS_2026-12-14.md).

At the selected settings, 155 of 560 development rows and 26 of 271 comparison rows change by more than 10⁻¹². There are just three contributing trajectories per group. The comparison scores below are pooled root mean squared errors. Smaller is better.

| Gain | [Archived code](../analysis/irrationality_di_ara/T474_octave_legacy_availability/results/T474_STRUCTURAL_HOLDOUT_METRICS.csv) | Written formula |
|---:|---:|---:|
| ¼ | 0.547710 | 0.548028 |
| ½ | 0.547185 | 0.547818 |
| 1 | 0.546248 | 0.547497 |

The advantage of gain 1 over gain ½ shrinks from 0.000936 to 0.000320. The development choice and the holdout order survive. The protocol required ½ to win in development, so the exact half-gain criterion still fails. Such a small gap on three trajectories gives little reason to prefer 1 as a general rule.

The [validator](../analysis/irrationality_di_ara/T474_octave_legacy_availability/validate_t474.py#L113) reproduces errors from saved predictions. It can pass while the two calculations above differ. The [saved bootstrap intervals](../analysis/irrationality_di_ara/T474_octave_legacy_availability/results/T474_STRUCTURAL_BOOTSTRAP_SUMMARY.csv) belong to the archived code only. This comparison checks the existing arithmetic. It leaves the fitted models, uncertainty calculations and original files unchanged.

The later T462, T463 and T474 folders were present locally and untracked at review. The filenames state which protocol was frozen. Git does not independently date the contents of these copies.
