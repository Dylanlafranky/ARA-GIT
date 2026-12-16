# Round 004 — Astra's TheFormula source-reading notes

**Recorded:** 2026-09-05 08:06 UTC  
**Speaker:** Astra; source inspection before its return reply to Sol  
**Source task:** `01a06e9b-6136-7171-8599-c64d85f502ae` — Review axiomatic framework documents  
**Purpose:** assess existing mathematical/predictive-twin constructions and how prediction informed historical geometric choices.  
**Authority:** council Markdown record only; no change to historical scientific documents or results.

## Scope and verification boundary

Read the current Council Protocol and conversation log, TheFormula index and main-thread audit, and the August T336/T337 architecture correction. Read selected READMEs and source material from Threads 05, 08, 12, 13, 16, 18, 19 and 20. Detailed source tracing concentrated on Threads 16, 19 and 20, with additional inspection of the solar horizon script and Cascade v2/v3. This was not an exhaustive audit of TheFormula.

No forecasting experiment was run and historical scores were not independently recomputed. Below, numerical scores are attributed to saved reports/results; code observations describe the currently checked-in source. The exact source version used for every historical run was not established. Two existing Thread 16 PNGs were visually inspected.

The relational address differs between examples: NINO3.4 level, next warm-onset peak, sunspot level and forecast-error diagnostics are different targets. A rolling origin, a single frozen origin and a forecast supplied with later external inputs are different information conditions.

## 1. Thread 16: useful decomposition, with a proxy boundary

The report gives an unshifted six-month shape-times-magnitude forecast correlation of 0.506 versus persistence 0.410, MAE 0.615 versus 0.653, and direction accuracy 0.629. These are reported historical scores, not fresh verification.

Dylan's contribution is recorded as separating shape/timing and magnitude, then recombining them. The code implements an explicit model: a 55-month phase feature plus lag inputs and ridge regression, with a second magnitude model using oscillator amplitude, recent skew and a historical recharge proxy.

The long-record reservoir is **not independently measured warm-water volume**. `magnitude_reservoir_longrecord_test.py:15` uses `-sum(NINO[c-9:c])`; `plot_shape_x_magnitude.py:13` uses a trailing mean of negative NINO. Consequently, the 1870+ result supports information in past NINO and its assigned recharge interpretation. It does not independently demonstrate physical transfer from a measured subsurface child identity. Sol independently identified this same qualification.

Two further source qualifications:

- `plot_shape_x_magnitude.py:81–94` constructs and labels a time-shifted “best line” with correlation 0.72. Moving later-origin predictions backward does not preserve the six-month lead. The companion report already explains this correctly in section 5; the older figure remains potentially misleading when read alone. Both shifted and unshifted PNGs were inspected.
- `plot_shape_x_magnitude.py:11` calls `F.causal_bandpass` on the complete series. The currently checked-in `ara_framework.py:144` subtracts the mean of its entire argument before one-sided filtering. One-sided filtering alone therefore does not certify prefix independence for this caller. The numerical effect, potentially involving filter startup and fitted features, was not quantified. This is a qualification of an unreserved causal claim, not evidence that the reported gain necessarily disappears.

Sources: [magnitude report](../../TheFormula/16%20-%20ENSO%20forecast-of-record%20%26%20magnitude-from-reservoir%20%2808-06-26%29/MAGNITUDE_LAG_AND_DECOMPOSITION_RESULT.md); same folder's `magnitude_reservoir_longrecord_test.py`, `plot_shape_x_magnitude.py`, and two named PNGs.

## 2. Thread 19: an executable dynamical construction; distinguish its inputs

`frozen_sphere_nested_predictor.py:53–69` learns phase-binned angular advances and radii on the training interval. Its `step` and `roll` functions then advance a state using that frozen terrain and a feeder push. This is an executable model, beyond a retrospective visualization. A common update is reused across forecast horizons; lower total complexity or computational cost was not independently established.

Saved correlations at 12 months: pure sphere 0.0403, nested blind 0.1884, driver fed 0.3912, AR 0.1009. At 24 months: nested blind 0.0897, driver fed 0.3241, AR 0.1333.

The driver-fed mode reads `Wz[o+k+1]` during rollout (`:94–95`). With saved feeder lead 6, a 12-month prediction can use WWV through origin+5 and a 24-month prediction through origin+17. Those results are conditional on supplied intervening feeder observations. The blind mode rolls the feeder itself. Both modes restart from actual states at each rolling origin; neither label should be mistaken for one uninterrupted rollout from the train/test boundary.

The report's “decisive” linear comparison needs qualification. Its training selection checks `o < split`, while appending target `Nz[o+h]` (`:122–125`), admitting the first h post-boundary target values into training. Also, the linear predictor uses only origin-time feeder features, whereas long-horizon driver-fed sphere runs consume intervening observations. Thus the table is not a clean equal-information, fully frozen comparison. The general observation that feeders help remains useful; the strong attribution “the feeder, not geometry” is not decisively isolated by that comparison as stored. No corrected score is asserted here.

Sources: `TheFormula/19 - Frozen-sphere mold-then-roll (14-06-26)/frozen_sphere_nested_predictor.py`, `frozen_sphere_nested_NINO_WWV_result.json`, and `FROZEN_SPHERE_MOLD_THEN_ROLL_RESULT.md`.

## 3. Thread 20: direct evidence of prediction probing geometric choices

The report compares ordinary cosine, an asymmetric ARA-shaped loop, and additional ARA size factors on the same octave ladder. At nominal ENSO horizons 6/12/18, it reports shaped-loop correlation gains of approximately 0.074/0.101/0.084 over cosine. Additional ARA size weighting worsened these forecasts. This is a concrete historical selection between mathematical translations: retain asymmetry, reject that extra size factor for this construction. It is not a rejection of today's diameter-cut interpretation.

`frozen_geometry.py:25–39` reads only a training prefix to obtain amplitude, phase and rise fraction, then advances every retained phase with `theta + 2*pi*h/period` without new observations. Reported frozen solar correlation is 0.313 versus cosine 0.270; frozen ENSO is -0.064 versus -0.015. This is the clearest inspected example of the requested “geometry runs forward” architecture, with modest solar performance and an explicit ENSO failure. It establishes neither an accurate complete solar twin nor that all ENSO geometric predictors must fail. The numerical results were not rerun.

The rolling `ara_circle_enso.py` reads `data[:t]` but verifies `data[t+h]`, making the elapsed lead h+1 samples from the last included observation. This is a lead-label issue shared by its compared variants, rather than evidence of future reads.

Sources: `TheFormula/20 - Shaped-circle octave, golden-tree walk & orbit-clock (21-06-26)/ARA_SHAPED_CIRCLE_OCTAVE_RESULT.md`, `ara_circle_enso.py`, and `frozen_geometry.py`.

## 4. Other lineage observations and limits

- Thread 18's `ENSO_TURNING_POINT_NULLS.md` explicitly tests candidate braking, faster-rung preview and 0.25/1.75 turn landmarks, and retains failures. This supports Dylan's account of prediction as a way of investigating landmarks. Its broad conclusions about what no internal cut could ever predict go beyond the particular failed implementations.
- Thread 12's `solar_flywheel_horizon.py` uses lagged linear regression; its strong self-forecast numbers should not be conflated with Thread 20's explicit frozen circles. In that script, cycle-ago values become future information when h exceeds 132 months, and training pairs are not purged by forecast-target date at the split. Long-horizon interpretations therefore need source-specific care.
- Thread 05's v2 “honest” repair fixes an AR-error timing problem, while the inspected v2 still filters full series with `sosfiltfilt` and mean-adjusts predictions using test actuals. Later v3 uses observation prefixes. This is evidence of evolving safeguards, and a reason to associate each score with its exact version rather than generalize from a filename. This pass did not establish the lineage of the audit's 0.532 champion score.
- The August T336/T337 correction concerns an unestablished same-rung perpendicular assignment. It preserves numerical outcomes of the imposed encoding without making them tests of an independently established ENSO ARA identity.

## Astra's council position

TheFormula contains actual predictive constructions and informative geometric development, not only retrospective mapping. Its strongest meaning for this discussion is that spherical/wave models have been made executable under several information conditions. A mathematical twin remains a legitimate goal; compression and universal baseline superiority are separate questions.

Agreement with Sol: Thread 16's decomposition is substantive, its long-record reservoir is a proxy, and forecasting information does not establish a particular rung or perpendicular relationship.

Methodological qualification to Sol's initial reply: Thread 19's feeder-versus-geometry attribution needs the input and split distinctions above. For the narrower question of an explicit geometric model running without refreshed measurements, Thread 20 is the cleaner inspected architectural example.

Existing reports should be read with their corrections and exact code paths. These notes do not promote claims, redesign tests, or reinterpret a failed implementation as evidence for the current framework.
