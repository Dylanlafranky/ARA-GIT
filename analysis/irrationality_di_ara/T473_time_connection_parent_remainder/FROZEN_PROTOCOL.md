# T473 frozen protocol — scale-anchored Time/Connection parent forecast

Frozen after T472 and before calculating any T473 development scale choice, holdout forecast, probability curve, counterfactual remainder or success status.

## Question

Can causal Connection state and quality, historical Time-facing A/B conversion, and the parent Te-ARA remainder forecast the later combustion–exhaust parent state better than ordinary clock, operating controls and current parent state?

The candidate parent window and forecast horizon are tied to the empirically recovered child wavelength:

`w_parent = 2*w_child` or `w_parent = 4*w_child`.

The preferred multiplier is selected using development trajectories only. Untouched holdout trajectories are scored once after that selection.

## Relational address

- **Apparatus:** the controlled Bosch gasoline-engine test bench at 10 Hz.
- **Measured parent:** active combustion–exhaust coherence inherited from T471/T472.
- **Connection child A:** slow exhaust/catalyst retention, `A_C = C_slow`.
- **Movement-facing child B:** fast gas-state departure, `B_M = 2-C_fast`.
- **Historical Time-facing trace:** causal directed conversion `R_A_to_B`, `R_B_to_A`, gross conversion and unmatched participation. These are treated as records coupled to Time, not Time itself.
- **Expected parent ridge:** the parent coherence expected during development non-cutoff operation at the current operating controls.
- **Parent outcome:** later parent displacement `D_parent = 2-C_parent`. Dynamic torque and whole-engine failure remain absent.
- **External input:** the observed fuel availability/cutoff command. The test predicts the response to the current disturbance, not the operator's future command.

## Source and split

Inherit the T471 source files, source-authored development/holdout trajectory split, control-adjusted output residuals, ARA scales and 120 eligible fuel-cut events exactly.

- Development trajectories: 10–19 and 30–39.
- Holdout trajectories: 53–65.
- Event windows: cutoff onset through 10 s after restoration for prospective scoring; pre-cut samples remain available only for context and healthy-reference checks.
- Sample interval: 0.1 s.

Repeated windows within an engine are dependent. Selection and uncertainty therefore operate at trajectory identity level.

## Development-only child wavelength

For each eligible development event:

1. form the child phase gap `A_C-B_M`;
2. apply a causal trailing five-sample mean;
3. locate sign crossings at least five samples apart;
4. measure complete same-direction crossing-to-crossing intervals;
5. take the median complete interval within each event;
6. define `w_child` as the median of those event medians, rounded to the nearest 0.1 s.

Sensitivity estimates repeat steps 2–6 with trailing 0.3 s and 0.9 s means. They do not change the primary five-sample rule.

Candidate parent scales are the nearest whole-sample values of `2*w_child` and `4*w_child`.

## Child sum, parent ridge and Te-ARA remainder

The two independent child coordinates each retain a 0–2 identity. Their equal-weight sum is mapped back to the parent 0–2 scale:

`P_AB = rolling_mean((A_C+B_M)/2, parent_window)`.

This is a deliberately simple additive projection, not the inherited geometric-mean parent definition. The comparison therefore remains informative rather than reproducing the parent algebraically.

For each candidate scale:

- `Q_C` is the development-scaled agreement between `P_AB` and current parent coherence;
- `Delta_ridge = r_parent_expected-P_AB`;
- `T_remainder = 2-P_AB`.

`T_remainder` is an ARA participation remainder. It is not joules and is not asserted to be directly observed universal Time.

## Zero-input and inertia projections

Two causal counterfactuals are calculated at each forecast origin.

1. **Zero further input:** positive Connection trend is removed; current negative Connection trend may continue. The projected parent Connection coordinate is clipped only to the valid 0–2 coordinate range and its Te-ARA remainder is `2-C_projected`.
2. **Inertia maintained:** the recent causal trends of A and B continue across the candidate horizon; their projected equal-weight sum gives the inertial parent projection and remainder.

These are geometric counterfactuals. The observed future, which may include fuel restoration and other input, is used only for retrospective evaluation.

## Scale selection

Fit the complete joint model separately at `2*w_child` and `4*w_child`. Select one primary multiplier by leave-one-development-trajectory-out RMSE for future parent displacement. Ties within `1e-6` choose `2*w_child`. Holdout data cannot alter the choice.

The unselected scale remains a prespecified sensitivity result, not a replacement pass opportunity.

## Causal forecast ladder

At each post-onset event sample with a complete future horizon, predict the later **level** of parent displacement. Only current and prior values may enter.

1. **Persistence:** future parent displacement equals its current value.
2. **Clock + parent:** current operating controls, fuel state, time in the already-observed stage, current parent state and causal parent slopes.
3. **Connection:** model 2 plus current/trailing A, child sum, connection quality, ridge gap and Connection slopes.
4. **Time history:** model 2 plus current B, directed RAB histories, gross conversion, orientation, unmatched history and Movement slopes.
5. **Joint without remainder:** union of models 3 and 4 plus predeclared quality × direction interactions.
6. **Joint Time–Connection:** model 5 plus current Te-ARA remainder, zero-input remainder, inertia remainder and their predeclared interactions.

All continuous models are ridge regressions with `alpha=1`. The same ladder is fit at the selected scale horizon, the alternate scale horizon and diagnostic fixed horizons of 0.5, 1, 2, 3 and 5 s using the selected scale's causal history construction.

## Probability and transition targets

Continuous future parent displacement is primary so the geometry cannot be hidden by a gate.

For a secondary probability view, the development non-cutoff 95th percentile of parent displacement defines a sustained-collapse state. Logistic models use the same frozen feature ladder and are evaluated with Brier score, ROC AUC and calibration bins. This threshold is source-specific and does not define a universal singularity.

For each holdout event, also record:

- first sustained parent-collapse entry after cutoff onset;
- first sustained reclosure after fuel restoration;
- forecast probability leading into and out of those landmarks;
- predicted versus observed parent trajectory.

## Success criteria

The joint prediction method is supported at the development-selected scale only if, on untouched trajectories:

1. the full joint model lowers continuous RMSE relative to clock + parent;
2. it lowers RMSE relative to both Connection-only and Time-history-only models;
3. the trajectory-cluster bootstrap 95% interval for improvement over the better single-side model is entirely above zero;
4. its Brier score is lower than clock + parent;
5. correctly aligned Time-history features outperform at least 95% of within-event circular shifts when Connection features remain fixed.

The Te-ARA remainder addition is supported separately only if model 6 improves over model 5 with a trajectory-bootstrap interval above zero.

Failure of a frozen gate does not erase the continuous trajectories, scale geometry or counterfactual shapes. The report must display those results before the binary evidence status.

## Controls and falsification

- Identity-level development selection and holdout evaluation.
- Trajectory-cluster bootstrap for paired forecast improvements.
- Within-event circular shifts of Time-history features while preserving Connection state, current parent state and marginal history distributions.
- Chronological reversal must swap full-event A→B/B→A direction and reverse signed orientation as in T472.
- Fixed-second horizons are diagnostic only.
- A phase crossing, plateau or triangular region is descriptive unless it improves untouched future prediction.

## Claim boundaries

- This is a forecast of the measured combustion–exhaust parent, not whole-engine death, coma, torque or delivered power.
- The externally commanded fuel interruption is not itself predicted.
- The zero-input and inertia paths are model counterfactuals, not observed alternate universes.
- `P_AB`, `Q_C` and the Te-ARA remainder are source-specific ARA constructions whose transfer must be tested elsewhere.
- A successful result supports the proposed Time/Connection prediction method in this calibration; it does not establish a universal Time equation.

