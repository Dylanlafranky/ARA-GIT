# T442 — NANOGrav 15-year optimal-statistic spacetime geometry

Frozen before opening or scoring the official correlation arrays.

## Relational address

- **Who:** pairs drawn from the 68-pulsar NANOGrav 15-year array.
- **What:** the published, noise-weighted pair-correlation relation, not the
  zero-lag similarity of post-fit timing residuals used in T441.
- **When:** the complete 15-year inference product. No chronological claim will
  be made unless an official product contains genuine time-resolved estimates.
- **Where:** angular separation on the sky versus the signed correlation carried
  by that pulsar pair.
- **Why:** test whether a Time-facing observable designed to recover a common
  spacetime process restores the spatial relation that T441's raw proxy missed.
- **How:** preserve native quantities first; compare the measured pair relation
  with the Hellings--Downs spatial template and explicit alternatives; show any
  0--2 ARA rendering only as a labelled secondary coordinate map.

## Frozen identities and scale

The observational grain is one pulsar pair within one posterior draw of the
15-year optimal-statistic product:

- `xi`: pair angular separation;
- `rho`: signed pair correlation estimate;
- `sig`: the corresponding uncertainty;
- `hd`: the Hellings--Downs response evaluated for that pair.

Posterior draws are repeated inference states for the same 15-year data, not
successive time slices. They must not be plotted or described as chronology.

The ARA address is therefore:

1. **Space/Connection scaffold:** the pair's sky separation and its associated
   Hellings--Downs response;
2. **Time-facing shared relation:** the signed, noise-weighted correlation
   inferred for the pair over the complete observing baseline;
3. **Parent/common process:** the fitted common-spectrum amplitude recovered by
   combining pair relations against a spatial template.

This is a crosswalk/calibration against established science. It is not an
independent discovery test of the gravitational-wave background.

## Frozen analyses

1. Profile every official array: keys, shapes, finite values, pair count,
   posterior-draw count, ranges, and whether `xi` and `hd` vary by draw.
2. Run both official variants without selecting between them after inspection:
   fixed spectral index `gamma = 13/3`, and varied spectral index.
3. Reproduce the repository's optimal-statistic amplitude and signal-to-noise
   calculation from `rho`, `sig`, and `hd`.
4. Display the complete native pair cloud using posterior medians and uncertainty
   intervals. Do not show only angle-binned summaries.
5. Compare spatial templates on the same pair estimates:
   Hellings--Downs, monopole, and dipole (`cos(xi)`). Each template receives its
   own best weighted amplitude; no forced common normalization.
6. Use posterior-draw distributions and a fixed-seed pair-label permutation as
   secondary controls. The observed geometry remains visible even if a frozen
   summary threshold is not met.
7. Compare T442 directly with T441, while keeping their different observables
   explicit: T441 is zero-lag residual correlation; T442 is noise-weighted
   common-process pair correlation.
8. Render a final labelled 0--2 coordinate view only after the native analysis.
   An affine midpoint at 1 is not called a TE-ARA ridge unless closure is
   independently demonstrated.

## Interpretation boundaries

- Recovery of the Hellings--Downs curve demonstrates that the correct published
  observable contains the known spatial spacetime relation. It does not by itself
  show that ARA uniquely predicts that relation.
- Failure of a raw zero-lag proxy alongside success of the optimal statistic is
  evidence about the measurement cut, not permission to discard T441.
- The official correlation arrays are downstream inference products. Their
  uncertainties and assumed noise/common-spectrum models remain part of the
  measurement architecture.
- No causal handover, pulsar-by-pulsar temporal propagation, or irrationality
  Di-ARA traversal will be claimed from posterior draws.
- No arbitrary pass/fail gate may replace inspection of the full distribution,
  geometry, controls, and uncertainty.

## Frozen output set

- native pair table for both spectral treatments;
- posterior optimal-statistic summary;
- template comparison and permutation controls;
- data-quality and independent-validation records;
- one saveable geometry-first visual with native quantities and a secondary
  0--2 panel;
- findings document stating what was recovered, what was instrument-dependent,
  and what remains unresolved.
