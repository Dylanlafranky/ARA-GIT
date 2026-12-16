# T472 frozen protocol — directional RAB and parent-ridge health

Frozen after the T471 source/schema audit and before calculating any T472 directed exchange, forecast, crossing, lead/lag or holdout result.

## Question

Does preserving the two directions of child-scale Connection/Movement exchange improve causal forecasts of the engine subsystem's future parent-coherence displacement beyond ordinary operating controls, the current parent state, the instantaneous A/B cut and unsigned gross exchange?

This is the first implementation of theory §14.4. It is a **partial coherence calibration**. The Bosch source has no time-resolved torque, delivered power, oil state or failure outcome, so T472 cannot establish realised engine health, death, or failure prediction.

## Relational address

- **Apparatus:** one controlled gasoline-engine test bench, recorded at 10 Hz.
- **Parent under test:** active combustion–exhaust coherence, inherited unchanged from T471 as `C_parent = sqrt(C_fast * C_slow)`.
- **Connection-facing child A:** slow exhaust/catalyst retention, `A_C = C_slow`.
- **Movement-facing child B:** rapid gas-state departure, `B_M = 2 - C_fast`. It is independently sourced from CO2/O2 residual magnitude; it is not `2 - A_C` and is not labelled Time itself.
- **External replenishment command:** fuel availability `F_A`, measured from the published fuel-cutoff command.
- **Operating controls:** speed, load, lambda and ignition angle.
- **Parent displacement:** `D_parent = 2 - C_parent`.
- **Exact event landmarks:** fuel-cut onset and fuel restoration from the command channel.
- **Empirical healthy manifold:** development, non-cutoff operation after the T471 causal control reference has been applied.

The A/B equality line is a child mixing landmark. It is not automatically the parent ridge and it is not forced to equal the universal numerical landmark `1.0`.

## Source and split

Use the same Bosch `gengine1` archive, columns, 10 Hz sample interval, source-authored split and T471 eligible events.

- Development trajectories: 10–19 and 30–39.
- Untouched holdout trajectories: 53–65.
- Eligible windows: 5 s before cutoff onset, the exact cutoff, and 10 s after restoration.

T471's control-adjusted output residuals, development-only scales and event eligibility are inherited exactly. T472 may import the T471 construction code; all T472 metrics and checks are separately saved and validated.

## Directed exchange construction

Use trailing three-sample means of `A_C` and `B_M`; this is a causal 0.3 s noise reduction. Let `Delta` be the current smoothed value minus its value 0.3 s earlier.

`r_A_to_B = min(max(-Delta A_C, 0), max(Delta B_M, 0))`

`r_B_to_A = min(max(Delta A_C, 0), max(-Delta B_M, 0))`

Unmatched movement is retained:

`u_step = abs(Delta A_C) + abs(Delta B_M) - 2*(r_A_to_B + r_B_to_A)`.

The two directed histories are trailing 2.0 s sums:

`R_A_to_B = rolling_sum_20(r_A_to_B)`

`R_B_to_A = rolling_sum_20(r_B_to_A)`

`G_AB = R_A_to_B + R_B_to_A`

`beta_AB = (R_A_to_B - R_B_to_A) / (G_AB + 1e-9)`.

The development-event 95th percentile of `G_AB` is frozen as the display scale; it does not alter model features or targets.

## Healthy parent reference

The T471 normal-operation model already conditions the physical output channels on causal speed/load/lambda/ignition histories. On that inherited scale, `C_parent` measures retained subsystem coherence and `D_parent` measures displacement from its development-frozen healthy reference.

This does not make `C_parent = 2` a universal healthy ridge. It is the top of this particular residual-coherence display coordinate. All conclusions are relative to this engine subsystem and source construction.

## Prospective targets

At each eligible event-window sample with a complete future horizon, predict:

`Delta D_parent(h) = D_parent(t+h) - D_parent(t)`

for `h = 0.5, 1.0, 2.0, 5.0 s`.

Only current and past features are allowed. Models are fixed ridge regressions with `alpha = 1`; no holdout tuning is permitted.

Model ladder:

1. **Persistence:** predict zero future change.
2. **Parent + controls:** current fuel command, speed/load/lambda/ignition, current parent displacement and causal 0.5/1/2 s parent differences.
3. **Instantaneous A/B:** model 2 plus current `A_C`, `B_M`, their sum and gap.
4. **Gross exchange:** model 3 plus `G_AB` and unmatched history, without direction.
5. **Directed RAB:** model 4 plus `R_A_to_B`, `R_B_to_A` and `beta_AB`.

Primary metric: holdout RMSE at each horizon. Secondary metrics: MAE, R-squared and sign accuracy for non-negligible changes (`abs(target) >= 0.05`). Report trajectory-cluster bootstrap intervals for paired RMSE improvement of model 5 over model 4.

The directional warning claim requires model 5 to improve future parent displacement beyond model 4. Improvement over persistence alone is insufficient.

The predeclared inferential landmark is the `1.0 s` horizon. Call the directional warning **supported in this calibration** only when all three conditions hold: model 5 has lower holdout RMSE than model 4, the trajectory-cluster 95% bootstrap interval for that paired improvement is entirely above zero, and the correctly aligned improvement exceeds at least 95% of the 200 circular-shift controls. Otherwise report the geometry as descriptive or ambiguous. The other horizons show scale dependence and are not substitute pass opportunities.

## Equality-line / handover reading

The child equality landmark is `A_C = B_M`. Crossings are found by chronological sign changes of `A_C - B_M`; no outcome-based event selection is allowed.

For a descriptive direct test of the user's proposed ridge logic, retain samples with `abs(A_C - B_M) <= 0.10` ARA units and report the association between `beta_AB` and one-second future parent displacement. This band is not used for fitting or eligibility and does not become a universal gate.

## Child-to-parent lead

Development non-cutoff 95th percentiles define sustained three-sample thresholds for:

- rapid movement `B_M`;
- parent displacement `D_parent`.

Within each eligible event, report the first post-onset threshold time. Positive `parent time - child time` means the child moved first. This is a source-specific lead check, not death prediction.

## Falsification and controls

1. Reverse each event's A/B order. Full-window `A→B` and `B→A` totals must swap and `beta` must change sign within numerical tolerance.
2. Circularly shift the directed histories within each holdout event 200 times while preserving their marginal values. Compare the observed model-5 versus model-4 RMSE improvement at 1 s with this alignment null.
3. Match every true event onset to one non-cutoff anchor using only operating controls and split membership. Compare gross exchange around true and pseudo events.
4. Preserve trajectory-level holdouts; repeated windows within one trajectory are not independent engines.
5. Keep unmatched participation visible rather than forcing it into directed conversion.

## Claim boundaries

- `B_M` is a fast movement/departure proxy, not an independently observed universal Time coordinate.
- Directional exchange is a causal construction from two independently sourced child composites, not proof that physical energy literally transfers in those amounts.
- `C_parent` is parent coherence, not torque or whole-engine health.
- The exact interruption is externally commanded. T472 forecasts the parent's response after current measurements; it does not predict the operator's future command.
- A crossing or triangle remains descriptive unless its direction improves untouched future-parent prediction.
- Failure of directional features to improve the gross model rejects this implementation's warning claim even if the visual geometry is interesting.
