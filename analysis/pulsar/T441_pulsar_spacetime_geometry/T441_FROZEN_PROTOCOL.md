# T441 — pulsar spatial-connection / timing-relation geometry

**Status:** instrument frozen before calculating pairwise geometry  
**Date:** 27 August 2026 (Australia/Brisbane)  
**ARA hypothesis and geometry:** Dylan La Franchi  
**Operationalisation and implementation:** Codex

## Exact relational address

- **Who:** the 45 millisecond pulsars in the public NANOGrav 11-year timing
  release. A pair of pulsars is one relational observation; neither pulsar is
  labelled Phase A or Phase B beforehand.
- **What:** compare a spatial Connection coordinate derived only from the two
  pulsars' sky positions with a Time-facing coordinate derived only from their
  signed timing residual histories.
- **When:** the published 2005–2015 baseline. The full-baseline relation is
  displayed first; then cumulative and non-overlapping time slices show
  whether the geometry changes as timing history accumulates.
- **Where:** NANOGrav's published 11-year timing models and its separately
  published residuals/DMX companion archive.
- **Why:** test whether clock/causal deviations retain organization by known
  spatial relation at a spacetime-facing scale, without substituting ordinary
  material movement for Time.
- **How:** reconstruct sky directions from the timing-model parameters; bin
  daily-average residuals on a common 90-day grid; normalize within each
  pulsar; calculate pairwise zero-lag residual correlation only where both
  pulsars have adequate coverage; and compare that temporal relation with the
  spatial angle and its established Hellings–Downs relational coordinate.

## Identity and tier boundary

This is a **pair-relation / Di-ARA instrument**, not yet a TE-ARA decomposition
of one pulsar and not a claim to measure Time as a standalone substance. The
two coordinates remain independent:

1. `S_pair`: angular separation and the corresponding Hellings–Downs spatial
   relation, calculated solely from timing-model sky position;
2. `T_pair`: empirical correlation of signed timing residuals, calculated
   solely from chronological residual histories.

The Hellings–Downs curve is established science and is treated as a crosswalk
reference, not an ARA prediction. ARA is tested only by what additional
relational shape, scale behavior or temporal organization survives the
controls.

## Frozen preparation

1. Use the published daily-average residual files (`res_ave`).
2. Combine simultaneous rows for one pulsar by inverse-variance weighting.
3. Aggregate onto fixed 90-day bins by inverse-variance weighting.
4. Remove each pulsar's weighted mean and divide by its robust MAD scale. Do
   not take absolute values; retain the sign of early and late arrival.
5. Retain pulsars with at least 12 occupied 90-day bins.
6. For a pair, use bins occupied by both members; retain pairs with at least 8
   shared bins.
7. `T_pair` is the Pearson correlation of the two normalized signed residual
   histories on those shared bins. Spearman is a descriptive robustness
   companion.
8. Convert ecliptic `LAMBDA/BETA` or equatorial `RAJ/DECJ` model positions to
   unit vectors and calculate their great-circle separation.
9. For distinct pulsars use the standard Hellings–Downs coordinate
   `HD = 1/2 + 3*x*ln(x)/2 - x/4`, where `x=(1-cos(theta))/2`, with the
   `x=0` limit handled analytically.

No ARA 0–2 map may be applied until the physical coordinates and their full
distributions have been displayed. Any later 0–2 view must preserve rank,
sign, endpoints and the native axes beside it.

## Frozen controls

1. **Sky-label permutation:** preserve every residual history but randomly
   reassign sky directions across pulsars. This tests whether observed
   Time/Connection alignment depends on the real spatial pairing.
2. **History circular shift:** independently shift each pulsar by at least one
   year on the 90-day grid before pair correlation. This preserves individual
   autocorrelation and coverage while breaking shared timing.
3. **Chronological reversal:** reverse every second pulsar's occupied history
   within its observed span. This preserves values and approximate coverage
   but reverses causal order.
4. **DMX contamination audit:** compare residual structure with the published
   dispersion-measure variations where temporal overlap permits. A relation
   dominated by DMX is propagation through plasma, not a clean spacetime-time
   result.
5. **Uncertainty/coverage display:** pairwise plots must show shared-bin count
   or otherwise expose sparse relations; low-coverage pairs cannot silently
   carry the shape.

## Outputs required before interpretation

1. sky map and angular-separation distribution;
2. native Hellings–Downs coordinate versus empirical timing correlation;
3. pairwise density with point coverage visible;
4. cumulative and non-overlapping temporal-slice histories;
5. correct-sky result beside sky-permutation and time-order controls;
6. representative signed pulsar residual histories;
7. explicit data-quality and model-filtering caveats.

## Interpretation boundary

- A visible Hellings–Downs-shaped relation would first recover established
  pulsar-timing geometry; it would not prove ARA.
- No relation in the 11-year published residuals would not show that Time lacks
  spatial organization. The release predates the stronger 15-year evidence,
  residuals are timing-model dependent, and the 90-day lens may be too coarse.
- The published residual README explicitly warns that residuals have been
  filtered by their timing models. Any scientifically stronger claim must be
  repeated by jointly refitting raw TOAs and the proposed relation.
- Geometry and controls are reported before any frozen benchmark. This first
  test has no arbitrary pass/fail gate.

