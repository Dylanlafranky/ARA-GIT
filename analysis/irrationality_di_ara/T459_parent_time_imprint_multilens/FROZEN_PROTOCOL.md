# T459 frozen protocol — parent-Time imprint across real Light children

Frozen before inspecting T459 numerical outcomes.

## Result question

Does the timing relation that T458 recovered in one lensed quasar transfer to other real lens systems, and do the independently constructed Light-coherence and unresolved-Connection histories form a reproducible chronological bend or return rather than a merely static trend?

## ARA hierarchy

The naming and direction are fixed as

\[
P_T \longrightarrow C_{L,i}.
\]

- `P_T` is the proposed parent-Time relation.
- `C_{L,i}` is one observed lensed Light branch.
- A measured image delay is called the **parent-Time imprint on a Light child** or `light_branch_timing`; it is not called a Time child and is not claimed to be Time itself.
- The foreground lens is an external Connection parent acting on the Light paths.
- The time-delay distance is a parent-scale model relation. It is not a temporal waveform within one light curve.

## Who / what / when / where / why / how

- **Who:** the same changing quasar observed through several lensed Light branches in each system.
- **What:** branch-to-branch arrival offsets, the aligned shared fluctuation, and the residual/extrinsic relation left between branches.
- **When:** real chronological optical monitoring. The last three complete observing seasons are untouched holdout for every primary system.
- **Where:** public COSMOGRAIL/VizieR light curves for HE 0435−1223, RX J1131−1231 and WFI 2033−4723. PG 1115+080 is a fourth static external comparison only because its public file contains one high-cadence season.
- **Why:** test transfer beyond T458 and distinguish a static population curve from a genuine within-system chronological path.
- **How:** learn delays from early seasons with one frozen estimator, apply them unchanged to late seasons, construct independent 0–2 Light and residual coordinates, and compare their chronological turning/return against destroyed-order controls.

## Primary real chronology

| System | Public source | Retained images | Reference | Holdout |
|---|---|---|---|---|
| HE 0435−1223 | VizieR J/MNRAS/465/4914, fig. 2 | A, B, C, D | B | last 3 seasons |
| RX J1131−1231 | VizieR J/A+A/556/A22, fig. 4 | A, B, C, D | B | last 3 seasons |
| WFI 2033−4723 | VizieR J/A+A/629/A97, C2 + ECAM | A, B, C | B | last 3 seasons |

PG 1115+080 (VizieR J/A+A/616/A183, fig. 2) is retained only in the parent-scale comparison and source audit. It is not counted as a chronological replication.

## Frozen delay estimator

The same rules apply to all primary systems:

1. A gap larger than 60 days starts a new observing season.
2. The last three seasons are never used to choose the delay.
3. Every non-reference image is scanned on the same −120 to +120 day grid in 0.2-day steps.
4. A candidate curve may be interpolated only when both neighbours lie within 20 days; seasonal gaps are never crossed.
5. A magnitude zero-point offset is fitted separately inside each development season. No temporal warp, published delay, lens distance or mass model is used to select the lag.
6. The chosen development lag is frozen and evaluated on holdout against zero lag, wrong sign, chronology shuffled within seasons, and the published scientific landmark.
7. Leave-one-development-season-out estimates expose stability rather than hiding it in one aggregate score.

Published delays are revealed only after the development estimates are frozen. They are comparison landmarks, not model inputs.

## Independent child-plane coordinates

After delay alignment, every rolling window produces two separately constructed coordinates:

\[
C_L=1+\overline{\rho}_{\rm branches},
\]

where the mean pairwise branch correlation is clipped to `[-1,1]`, and

\[
\Gamma_C=2\,\frac{\operatorname{median}(\text{branch residual RMS})}
{Q_{0.95,\,\rm development}(\text{residual RMS})},
\]

clipped to `[0,2]`.

`C_L` and `Γ_C` do **not** sum to two and are not complements. The first measures shared Light information; the second measures unresolved branch separation, which includes lens/extrinsic variation, microlensing, noise and model mismatch.

## Chronological bend and return

- Trajectories are evaluated within seasons only. No line is drawn across an unobserved seasonal gap.
- Raw rolling points remain available; any median phase path is a summary, not replacement data.
- Bend is quantified by accumulated absolute turn and signed orientation.
- Return is quantified by the distance between the early- and late-phase centroids relative to the largest intermediate excursion from the early centroid.
- A return ratio below one means the path ended closer to its start than its furthest excursion; it does not by itself prove a closed physical cycle.
- Shuffling window order within each season destroys chronology while retaining the same point cloud. Time reversal retains the geometric path but must reverse signed orientation. These controls distinguish cloud shape from chronological direction.

## Parent-scale bridge

For each published image delay,

\[
\Delta t = \frac{D_{\Delta t}}{c}\Delta\phi.
\]

Raw days and Mpc remain primary. An implied `Δφ` calculated from published `Δt` and `DΔt` is a **post-hoc science crosswalk**, not an independent Information³ lock, because the public distance inference used the time delays. Systems may be ordered by `DΔt` to inspect a static parent-scale curve, but that ordering is not time and cannot establish a temporal return.

## Frozen interpretation levels

1. **Direct:** light-curve epochs and their chronology.
2. **Estimated from direct chronology:** branch delays and aligned common fluctuation.
3. **Partial proxy:** unresolved/extrinsic branch separation.
4. **External model context:** published time-delay distance.
5. **Derived crosswalk:** implied Fermat-potential difference.

No level may be promoted after inspection.

## Evaluation priorities

The data shape is primary; audit gates summarize rather than replace it.

1. Report every learned lag, published landmark, holdout score and leave-one-season-out spread.
2. A timing transfer is strong only when the frozen lag beats zero on holdout and lands within the published uncertainty or a stated estimator-resolution allowance.
3. A chronological bend/return is replicated only if at least two primary systems beat their within-season shuffled controls in the same directional statistic.
4. A static cross-lens bend remains exploratory with fewer than six independent systems and is never called a wave.

## Stop and pivot rules

- If a public file lacks at least six seasons, exclude it from primary chronological replication and say so.
- If a source combines instruments, retain instrument identity and allow only per-season zero-point removal; do not silently splice raw magnitudes.
- If the lag estimator cannot recover a published dominant branch, report the failure and inspect cadence/microlensing sensitivity without changing the identity or target.
- Any change of medium, scale, identity, source, or test question requires an explicit notice before a new numbered test.
