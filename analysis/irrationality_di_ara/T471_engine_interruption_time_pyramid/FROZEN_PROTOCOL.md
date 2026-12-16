# T471 frozen protocol — engine interruption and Time-facing pyramid calibration

Frozen after source/schema/event-eligibility audit and before inspecting any event-locked output response, derived ARA trajectory, holdout score, or triangle-like overlay.

## Question

Can a real engine-bench interruption recover the scale-ordered geometry required by the ARA Time-facing working theory?

1. Does removal of a known replenishment branch precede changes in fast combustion children and slower thermal/after-treatment children?
2. Does restoration of that branch reverse the same route closely enough to renew the active combustion identity?
3. Does historical path excess remain after the current state substantially recloses?
4. Can the child geometry reconstruct the known interruption on untouched trajectories after ordinary operating controls are included?
5. Can the same geometry predict an externally commanded interruption before it occurs, or does the record correctly show that the missing coupled input is unknowable from the engine alone?

This is a calibration of measurement order and relational scale. It is not a test of engine death, long-term degradation, cosmological Time, or a universal Time equation.

## Exact relational address

### Primary Bosch fuel-cutoff record

- **Physical apparatus:** one gasoline-engine test-bench system recorded at 10 Hz.
- **Parent used in this test (`P_C`):** the active combustion/exhaust subsystem, not the entire free-running engine. The bench controls engine speed and load, and the archive contains no independent torque output.
- **Natural child:** one complete fuel-available → fuel-cutoff → fuel-restored episode inside one recorded trajectory.
- **Input grandchild (`G_F`):** fuel availability, obtained only from the published fuel-cutoff command.
- **Fast children (`C_fast`):** CO2 and O2 response. CO, HC, NOx and particle number remain visible but do not enter the primary fast composite.
- **Slow children (`C_slow`):** exhaust-manifold and catalyst-temperature response.
- **Operating controls:** engine speed, load, lambda and ignition angle. These are not treated as parent outcomes.
- **Child handover landmarks:** exact cutoff onset and exact fuel-restoration sample from the command channel.
- **Parent renewal landmark:** return of the measured fast/slow combustion coherence toward the pre-cutoff state after fuel restoration. No universal ridge is imposed.
- **Historical bridge:** ordered path excess through `(fuel availability, fast coherence, slow coherence)`.
- **Candidate Time-facing coordinate:** `T_B = 2 - C_A`, inferred only after the output-side Connection/coherence coordinate has been measured.

### Transfer record

The Linköping LiU-ICE record supplies a different real engine-bench interruption: a 4 mm or 6 mm intake-manifold leak introduced at approximately 120 s. It is used only to test whether a separate connection breach propagates through air-path pressure, mass-flow, controller response, injected fuel and engine-speed channels. It does not replicate Bosch fuel cutoff or its ARA scaling.

### Physical-unit crosswalk

The U.S. EPA Honda L15B7 archive records steady-state torque, fuel flow, oil-sump temperature, coolant temperature, pressures and temperatures in physical units. It anchors the full engine architecture and the role of oil as connection-quality support. Because those workbook rows are test points rather than a time-resolved interruption sequence, they are not used to manufacture event timing.

## Frozen Bosch split and event eligibility

The source-authored split is preserved.

- Development trajectories: 10–19 and 30–39.
- Untouched holdout trajectories: 53–65.

The published files are already standardized to the development-set mean and variance. No inverse reconstruction of confidential physical units is attempted.

Fuel cutoff is active when the standardized command exceeds `1.0`. Source profiling shows a normal plateau near `-0.1164` and a full-cut plateau near `8.6822`; intermediate values occur at transitions.

An event is eligible when:

1. cutoff remains active for at least 1.0 s;
2. at least 5.0 s of uninterrupted fuel-available history precedes onset;
3. at least 10.0 s of uninterrupted fuel-available history follows restoration;
4. the complete window lies inside one trajectory;
5. no adjacent cutoff overlaps either context window.

Eligibility is determined from the command channel only. Output behavior cannot select or exclude an event.

The fixed event window is:

- pre-interruption: `-5.0` to `0.0 s` relative to onset;
- cutoff: exact observed duration;
- recovery: `0.0` to `+10.0 s` relative to restoration.

## Raw data are primary

Every reported coordinate must be accompanied by raw or standardized-source plots of:

- fuel-cutoff command;
- speed, load, lambda and ignition angle;
- CO2 and O2;
- CO, HC, NOx and particle number;
- exhaust-manifold and catalyst temperature.

The report must show both individual examples and event medians/interquartile envelopes. No pass/fail label may replace the data shape.

## Operating-state reference

For each primary output, a normal-operation reference is fitted on development samples where cutoff is inactive. It uses only causal operating controls:

- current speed, load, lambda and ignition angle;
- their 0.5 s backward differences;
- their trailing 2.0 s means;
- all degree-two interactions;
- ridge regression with fixed `alpha = 1`.

No future sample, cutoff label, parent coordinate, or output value is a reference-model feature.

For output `y`, define the normal residual

`r_y(t) = y_observed(t) - y_normal_reference(t)`.

Residuals are centered by the development non-cutoff median and divided by `1.4826 * MAD`; a zero MAD falls back to the development interquartile scale. Holdout trajectories use the frozen development reference and scales unchanged.

This reference does not prove a causal counterfactual. It removes the first-order operating-point pattern so fuel-cut episodes are not confused automatically with ordinary speed/load changes.

## Connection/coherence coordinates

Fast and slow departure amounts are:

`D_fast = sqrt(mean(z_CO2^2, z_O2^2))`

`D_slow = sqrt(mean(z_T_exhaust^2, z_T_catalyst^2))`.

Their display scales `S_fast` and `S_slow` are the development 95th percentiles measured during eligible cutoff samples. They are frozen before holdout evaluation.

`C_fast = 2 * (1 - clip(D_fast / S_fast, 0, 1))`

`C_slow = 2 * (1 - clip(D_slow / S_slow, 0, 1))`

`C_A = sqrt(C_fast * C_slow)`.

Interpretation:

- `C_fast / 2` is a rapid combustion-information-coherence proxy;
- `C_slow / 2` is a slower thermal/after-treatment continuity proxy;
- `C_A` is their combined retained combustion-subsystem coordinate.

These are event-calibration coordinates in standardized units, not direct measures of metal connection integrity or universal ARA energy.

The input coordinate is:

`F_A = 2 * (1 - clip((fuel_cutoff - baseline) / (full_cut - baseline), 0, 1))`,

where `baseline` and `full_cut` are the development modal plateaus.

The candidate complement is:

`T_B = 2 - C_A`.

Scientific content lies in the independently recorded output trajectory, ordering and transfer. The complement equation itself is an accounting identity.

## Historical relation

For the chronological event path `X_t = (F_A, C_fast, C_slow)`:

`S_t = sum ||X_i - X_(i-1)||`

`D_t = ||X_t - X_start||`

`R_AB_hist(t) = S_t - D_t`.

Path excess is expected to remain non-negative and can remain positive after the current state returns near its start. Time reversal must preserve final path length, displacement and path excess. Chronological orientation is tested separately with signed area in the `(C_fast, C_slow)` plane, which must change sign under reversal.

## Partial DDRR ledger

This source observes replenishment interruption and restoration. It does not independently observe oil-system repair, maintenance, wear or permanent structural damage. Therefore T471 does not claim a complete RRDD Di-ARA.

For each event:

- **interruption loss:** drop from pre-event `C_A` to the minimum during cutoff;
- **restoration support:** rise from the pre-restoration state to the maximum recovery state;
- **persistent residual:** pre-event `C_A` minus `C_A` at +10 s, clipped below at zero;
- **historical carry:** final `R_AB_hist`.

Repair remains `not observed`, not zero. The ledger is a replenishment/interruption/recovery slice of the larger DDRR pyramid.

## Primary analyses

### A. Event-order recovery

For each output child, report the first post-onset sample at which the causal residual exceeds `3` development MAD units for at least 0.3 s. Repeat after fuel restoration for return toward the pre-event band. Report trajectory-clustered bootstrap intervals.

### B. Holdout reconstruction

Fit standardized logistic ridge models on development trajectories and evaluate only on holdout trajectories.

1. **Controls only:** causal speed/load/lambda/ignition features.
2. **Children only:** current and causal 0.5, 1.0 and 2.0 s differences of the eight output channels.
3. **Combined:** controls plus children.

Target: whether cutoff is currently active. Report average precision, ROC AUC, balanced accuracy and onset/release detection delay. This is reconstruction/detection, not prediction.

### C. One-second prospective boundary forecast

At samples where cutoff is not yet active, predict whether cutoff begins within the next 1.0 s using only past/current controls and child histories. Evaluate on holdout trajectories. Compare against event prevalence and controls-only forecasting.

Failure to predict an externally commanded cutoff is a meaningful calibration result: the internal identity cannot know an unmeasured coupled input merely because its later response is geometrically recoverable.

### D. Closure and retained history

Report how often `C_A` returns within 10% of its pre-event median by +10 s and how much `R_AB_hist` remains. Closure of current state and persistence of historical route are kept separate.

## Chronology and negative controls

1. Reverse each complete event window: path amount and final path excess must remain invariant; signed orientation must reverse.
2. Circularly shift cutoff labels within each trajectory while preserving event durations; reconstruction skill should fall toward the shifted-label distribution.
3. Match true events to non-cutoff pseudo-events using operating-control state only and compare event-locked raw responses.
4. Keep the source-authored trajectory split; repeated events within one trajectory are not independent parent identities.
5. Repeat the primary result with only events lasting at least 2.0 s.

## Triangle/crossing visualization boundary

Fuel support, fast coherence and slow coherence are overlaid without optimization. Any triangular wedge, crossing or opening that appears is recorded descriptively with its exact event phase. It is not an eligibility rule, a target, a score, or evidence of a singularity by itself.

## Evidence ladder

- **Raw propagation:** independently recorded children change after the interruption.
- **Scale ordering:** fuel command precedes fast children, which precede or differ from slow thermal memory.
- **Relational reconstruction:** child geometry recovers known cutoff state beyond operating controls on untouched trajectories.
- **Historical separation:** current state can reclose while path excess remains.
- **Prospective boundary information:** past engine state improves prediction of the next externally imposed boundary.
- **Alternate-branch transfer:** the LiU physical leak produces a coherent but different branch response.

Each rung stands or fails separately.

## Claim boundaries

- Bosch gengine1 is real bench data but standardized, and torque/oil channels are absent.
- The parent is the active combustion/exhaust subsystem, not the complete engine identity.
- The exact cutoff command is an external cause; post-event reconstruction cannot be relabelled as pre-event prediction.
- Thermal response is memory/continuity, not independently observed repair.
- EPA steady-state data provide a physical crosswalk, not chronology.
- LiU leak data provide branch transfer, not like-for-like replication.
- A visible triangle is a by-product only.
- T471 cannot establish engine death, a universal Time wave, or causal metaphysics.

