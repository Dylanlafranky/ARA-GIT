# T474 frozen protocol — octave-scaled child offer, inherited Parent Phase B and availability

## Question

T474 tests the missing rung identified after T473B:

1. Is the current child A/B mixture a *new offer* to Parent Phase A rather than the whole parent?
2. Does a fixed child-to-parent octave gain of `1/2` transfer better than `1` or `1/4`?
3. Does a causal estimate of inherited Parent Phase B change the effect of otherwise similar child offers?
4. Does availability-gated assimilation recover parent amplitude or shape beyond the transferred Time-history signal?

The source, event eligibility, development/holdout split, child wavelength and parent-scale horizon are inherited unchanged from T473B. No T474 holdout outcome may be inspected before this protocol and its implementation are complete.

## Physical and relational address

- Apparatus: controlled gasoline-engine bench.
- Measured parent: combustion–exhaust coherence, not the whole engine.
- Child A: slow thermal/after-treatment retention on a `0–2` Connection-facing coordinate.
- Child B: fast gas-state departure on a `0–2` Movement-facing coordinate.
- External intervention: the recorded fuel-cutoff/restoration command.
- T474 does **not** predict an unknown external command, torque, power, whole-engine failure, death or universal Time.

## Frozen split and scales

- Development trajectories: `10–19` and `30–39`.
- Holdout trajectories: `53–65`.
- Sample interval: `0.1 s`.
- Development-only child wavelength inherited from T473B: `w_C = 2.9 s` (`29` samples).
- Primary parent history and forecast horizon: `4w_C = 11.6 s` (`116` samples).
- Prespecified scale sensitivity: `2w_C = 5.8 s` (`58` samples).

T474 does not reselect the primary `4w_C` scale.

## Causal child offer

At each scale, let `Abar` and `Bbar` be causal trailing means of the two child coordinates. Define a balanced mixture core

`H_C = ((Abar + Bbar) / 2) * (1 - abs(Abar - Bbar) / 2)`.

Let `G_C` be matched child exchange and `U_C` unmatched child participation over the same trailing window. Define directional matching efficiency

`eta_C = 1` when both histories are zero, otherwise `G_C / (G_C + U_C)`.

The frozen child offer is

`M_C = clip(H_C * eta_C, 0, 2)`.

The sign of child transfer remains separately represented by the already frozen directional history `beta_C`; `M_C` is not allowed to infer direction from the future parent.

## Causal parent self-history and legacy Phase B estimator

Parent Phase A is the observed parent coherence `P_A`. The control-adjusted parent shortfall is

`D_P = clip(R_P_expected - P_A, 0, 2)`.

Using a causal three-sample trailing smooth and three-sample difference:

- `R_AtoB_P = min(max(-dP_A, 0), max(dD_P, 0))`;
- `R_BtoA_P = min(max(dP_A, 0), max(-dD_P, 0))`;
- `R_clear_P = max(max(-dD_P, 0) - R_BtoA_P, 0)`;
- `R_external_P = max(max(dD_P, 0) - R_AtoB_P, 0)` is retained as unmatched entry and is not forced into matched `R_AB`.

For a candidate per-child-cycle retention `rho_cycle`, convert to a per-sample retention by

`rho_sample = rho_cycle ** (1 / 29)`.

Within each complete source trajectory, initialise `L_P = 0` at the first available row and update causally:

`L_P(t+1) = clip(rho_sample * L_P(t) + R_AtoB_P(t) - R_BtoA_P(t) - R_clear_P(t), 0, 2)`.

Before exposing the state at each sample, cap retained legacy to the capacity left after current Parent Phase A: `L_P_visible = min(L_P, 2-P_A)`. Record the excess as `parent_overflow` rather than silently discarding or relabelling it. The capped visible legacy is the state carried into the next update. This enforces `P_A + L_P_visible + U_P = 2` exactly.

Candidate retentions are frozen at `{0.25, 0.50, 0.75, 1.00}` per child cycle. This is a **historical estimator**, not an independently observed physical Parent Phase B.

## Availability, receiver quality and assimilation

`U_P = clip(2 - P_A - L_P, 0, 2)`.

Receiver quality reuses the causal development-scaled parent/child mismatch from T473B:

`Q_P = clip(Q_C_T473 / 2, 0, 1)`.

For frozen octave gain `g` in `{1, 1/2, 1/4}`:

`N_A_P(g) = g * M_C`

and

`I_P(g) = N_A_P(g) * (U_P / 2) * Q_P`.

## Fixed structural forecast — the only exact gain test

The current parent trend is the causal slope across the selected history window. The fixed no-refit structural forecast is

`P_A_hat(t+h; g, rho) = clip(P_A(t) + h * slope_P_A(t) + I_P(t; g, rho), 0, 2)`.

Because `g` is applied directly and no fitted coefficient can absorb it, this forecast is the only test allowed to identify the exact octave ratio.

### Development selection

On development identities only, at the primary `4w_C` horizon:

1. retain origins where the binary external cutoff state does not change during the forecast interval;
2. score every `(rho, g)` pair by median trajectory RMSE;
3. break ties by pooled RMSE, then lower `rho`, then lower `g`;
4. preserve all-origin and `2w_C` sensitivity results without using them to select the primary pair.

### Holdout transfer

Evaluate the selected `(rho, g)` once on untouched holdout identities. Compare the selected gain against the other two gains at the same selected `rho` using trajectory-level bootstrap intervals. `g=1/2` is supported only if it is development-selected and both holdout intervals for `RMSE_alternative - RMSE_half` are wholly above zero.

## Flexible forecast ladder — parent-history and gating test

The flexible ridge models may test whether variables carry information, but they cannot establish an exact octave gain because coefficients can rescale features.

At the primary horizon fit on development rows and evaluate on holdout rows:

1. `persistence` — current parent coherence;
2. `clock_parent` — ordinary controls, stage/clock and current parent;
3. `time_history` — the transferred T473B Time-history side;
4. `direct_remainder` — the rejected T473B direct remainder construction;
5. `child_only` — clock/current parent plus `M_C`, directed child histories and the fixed offered packet;
6. `legacy_only` — clock/current parent plus parent loading, return, clearance, legacy occupancy and availability;
7. `additive` — child and parent-history features without their assimilation interaction;
8. `availability_gated` — additive features plus the fixed `I_P`, `M_C * U_P`, `M_C * Q_P`, and `M_C * L_P` interactions.

A secondary schedule-conditioned pair adds only externally knowable command descriptors over the forecast interval:

- fraction of the interval under fuel cutoff;
- whether a cutoff-state transition occurs;
- mean scheduled fuel-cutoff command.

These secondary models answer “what happens under this specified future input schedule?” They are not blind predictions of the external command.

## Evaluation dimensions

Continuous future Parent Phase A is primary. Report separately:

- pooled and trajectory-equalised RMSE/MAE;
- identity-bootstrap RMSE differences;
- event-level correlation;
- aggregate phase-curve correlation;
- predicted/observed amplitude ratio;
- turning-direction agreement;
- high-displacement landmark timing and event coverage;
- stable-command subset versus all origins;
- `4w_C` primary versus `2w_C` sensitivity.

No holdout event may be retrospectively shifted, stretched, rescaled or phase-aligned beyond the already frozen onset/release event coordinates.

## Controls

- A chronological circular-shift control must break the alignment of legacy/availability histories while preserving their marginal distributions within each event.
- A direction-reversal check must swap parent `A→B` and `B→A` primitives within numerical tolerance.
- Unmatched parent entry and child participation remain explicit.
- Source identities, not individual forecast rows, are the bootstrap unit.

## Decision rules

Report three separate statuses.

1. **Exact `2:1` octave ratio**: pass only under the strict fixed-forecast transfer rule above.
2. **Inherited-phase/availability information**: pass only if `availability_gated` beats both `time_history` and `additive` on holdout with identity-bootstrap lower bounds above zero. The schedule-conditioned comparison is reported separately and cannot rescue a failed blind status.
3. **Shape/amplitude recovery**: pass only if the gated model improves aggregate shape correlation, brings amplitude ratio closer to `1`, and does not reduce turning agreement relative to Time-history.

The overall theory is `supported` only if all three pass. Otherwise it is `partially supported` when at least one passes and `not supported in this construction` when none pass. A visible curve alone is never a pass.
