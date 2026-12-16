# T456 frozen protocol — pole (X,Y,Z) and candidate time-facing (W)

Frozen before the T456 analysis or physical-attribution fit is run.

## Why this follows T455

T455 found a scale-coherent annual geographic-pole traversal wave, but most of its forecast value survived a 365-day time shift. T456 asks whether the visible pole path is only an (X,Y) projection and whether a separate phase lead/lag coordinate carries information that is not already compiled into that annual parent.

No T455 gate is altered. T456 is a new test.

## Exact relational address

- **Who:** Earth as the parent rotation identity.
- **What:** IERS geographic polar motion (X,Y), reconstructed spatial sphere component (Z_{space}), and candidate time-facing phase residual (W_{time}).
- **When:** daily 1984–2026 observations, evaluated at 7-, 30- and 90-day grains. Daily rows remain available for spectral and external-excitation attribution, but the primary geometric transfer test excludes the noisy 1-day heading cut.
- **Where:** Earth rotation parent → long-period pole carrier → visible spatial pole path → residual phase child.
- **Why:** determine whether the additional coordinate is merely sphere completion, or carries later chronological information beyond the known annual parent.
- **How:** development-only harmonic parent, untouched validation and holdout, same-season and false-time controls, long-history wave plots, component-energy accounting, and independent AAM/OAM/HAM excitation data where available.

## Coordinate definitions

### Recorded spatial coordinates

IERS supplies geographic pole coordinates (X,Y) in arcseconds. They are converted to radians for sphere completion:

\[
x_r = X\frac{\pi}{180\times3600},
\qquad
y_r = Y\frac{\pi}{180\times3600}.
\]

### Reconstructed spatial (Z)

Assuming the rotation-axis direction is a unit vector:

\[
Z_{space}=\sqrt{1-x_r^2-y_r^2}.
\]

For visibility, the report may display

\[
Z_{deflection}=10^{12}(1-Z_{space}),
\]

but all tests use the unscaled exact value or an explicitly labelled magnification. (Z_{space}) is deterministic from (X,Y); it is a negative/control coordinate, not an independent discovery.

### Development-fitted parent carrier

Fit (X(t)) and (Y(t)) separately on development only (1984–2008) using:

- intercept and linear trend;
- annual period (365.2422) days;
- semiannual period (182.6211) days;
- Chandler period (433.0) days.

Frequencies are fixed before fitting. Coefficients are never refit on validation or holdout.

Let (P(t)=X(t)+iY(t)), (T(t)) be the fitted trend/centre and (C(t)) the sum of the fitted annual, semiannual and Chandler components.

### Candidate time-facing (W)

The candidate phase residual is

\[
\Delta\phi_W(t)
=
\operatorname{wrap}_{[-\pi,\pi)}
\left(
\arg[P(t)-T(t)]-\arg[C(t)]
\right).
\]

Its ARA display coordinate is

\[
W_{ARA}(t)=1+\frac{\Delta\phi_W(t)}{\pi}.
\]

Interpretation: (W_{ARA}<1) is observed phase behind the development-fitted carrier; (W_{ARA}>1) is observed phase ahead. It is a candidate time-facing child because it records relative progress through the parent cycle. It is still derived from the pole history and is not assumed to be Time itself.

Rows where the fitted carrier amplitude is below the development fifth percentile are excluded from primary (W) analysis because phase is unstable near a zero-amplitude carrier.

## Grains and chronology

- grains: 7, 30 and 90 complete days;
- development: target date through 2008-12-31;
- validation: 2009-01-01 through 2016-12-31;
- untouched holdout: 2017-01-01 onward;
- forecast horizons: 1, 2 and 4 same-grain windows.

All aggregations are chronological. No future rows may enter current features.

## Candidate models

Each future-LOD model retains the T455 clock features and is development-standardised with fixed ridge regularisation:

1. clock only;
2. clock + T455 pole amount/traversal Di-ARA;
3. clock + Di-ARA + reconstructed (Z_{space});
4. clock + Di-ARA + (W_{ARA});
5. clock + Di-ARA + (Z_{space}) + (W_{ARA}).

The primary comparison is model 4 versus model 2. Model 3 is the dependent-coordinate control.

## False-time controls

Apply to (W) without changing the frozen clock model:

- (W) shifted by 365 days;
- (W) shifted by half the annual period;
- reversed (W) chronology;
- reflected (W'=2-W);
- year-block-permuted (W).

## Wave and distortion accounting

For development, validation and holdout separately, report:

- raw (X,Y) wave histories;
- T455 amount/traversal histories;
- magnified (Z_{space}) history;
- (W_{ARA}) history and distribution;
- fitted annual, semiannual, Chandler, trend and residual components;
- component energy (E_k=\sum_t |C_k(t)|^2), normalised across named components plus residual;
- full carrier holdout (R^2) and phase-error distribution.

Component energy is mathematical attribution, not causal attribution.

## Independent physical attribution

Use public GFZ/IERS effective angular momentum data for:

- atmosphere (AAM),
- ocean (OAM),
- land hydrology (HAM).

Aggregate mass and motion terms to daily means, join strictly by UTC date, and fit development-only ridge models to the observed residual pole increments and LOD. Report out-of-time incremental error reduction for each subsystem and their combination. Label this as empirical attribution; do not call it a causal percentage of Time or polar motion.

## Frozen gates

G1. Adding (Z_{space}) alone changes holdout MAE by less than 0.1% at at least 2/3 grains, confirming it is not an independent child.

G2. Adding live (W) improves four-window holdout MAE over the T455 Di-ARA model at at least 2/3 grains.

G3. Median four-window live-(W) improvement across grains is positive.

G4. Live (W) beats the 365-day-shift and half-cycle-shift controls at at least 2/3 grains.

G5. Live (W) beats reversed, reflected and year-permuted controls in median across grains.

G6. The development-fitted carrier retains positive joint (X,Y) holdout (R^2).

G7. Annual/Chandler/semiannual component ordering and sign are not required to be universal, but at least two named component-energy shares must remain within 10 percentage points between validation and holdout.

G8. At least one independently measured EAM subsystem improves out-of-time residual prediction over the carrier-only baseline.

Gates constrain claims. All waveform shapes, crossings, occupied regions, phase slips and negative results remain reportable.

## Visual contract

The report must include labelled long-period views with dates, units and visible ridge references:

1. raw (X,Y) from 1984 onward;
2. pole path in the (X,Y) plane by decade;
3. amount and traversal ARA histories at 7, 30 and 90 days;
4. (Z_{deflection}) and (W_{ARA}) histories;
5. observed versus parent-carrier (X,Y);
6. annual, Chandler, semiannual, trend and residual wave components;
7. component-energy attribution by chronological split;
8. (W) forecast gains and false-time controls;
9. AAM/OAM/HAM empirical attribution where source overlap permits.

Waveform evidence is primary. Gates appear after the geometry, not in place of it.

