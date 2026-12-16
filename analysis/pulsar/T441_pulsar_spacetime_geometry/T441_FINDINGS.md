# T441 — pulsar Space/Connection geometry versus signed timing relation

**Date:** 27 August 2026  
**Status:** completed geometry-first crosswalk; no arbitrary pass/fail gate  
**ARA hypothesis and interpretation:** Dylan La Franchi  
**Operationalisation, implementation and audit:** Codex

## Answer first

The public NANOGrav 11-year residual product gives us a clean independent
**Space/Connection scaffold**—the angular relation between pulsars—but the
signed timing histories do **not** assemble into the corresponding common
pair relation under this first zero-lag instrument.

Across `36` retained pulsars and all `630` possible pairs:

- Spearman association between the established Hellings–Downs spatial
  coordinate and empirical signed timing correlation was `+0.0302`;
- Pearson association was `+0.0435`;
- the median pair timing correlation was `+0.0112`;
- the 5th–95th percentile timing range was broad, `-0.481` to `+0.454`;
- the real result was ordinary under both sky-label permutation
  (`p=0.447`) and independent circular-history shifts (`p=0.506`).

This is not evidence that pulsar timing lacks spacetime organization. It says
that **daily-average, timing-model-filtered 11-year residuals plus ordinary
zero-lag correlation are not a sufficient Time-facing child cut**. NANOGrav's
later 15-year analysis recovered the Hellings–Downs relation using a joint
noise-aware, frequency-weighted analysis, not this simple statistic.

## Exact relational address

- **Who:** pairs drawn from the NANOGrav 11-year millisecond-pulsar array.
- **What:** known spatial relation versus signed residual-history relation.
- **When:** 2004.63–2015.97, first as the full history and then in independent
  thirds and cumulative slices.
- **Where:** published daily-average residuals, DMX histories and matching
  timing-model sky positions.
- **Why:** test a spacetime-facing relation without replacing Time by ordinary
  material displacement.
- **How:** retain sign; combine onto a common 90-day grid; correlate only
  genuinely overlapping pair histories; compare with sky-label, circular-
  history, chronological-reversal, DMX and coverage controls.

The pair is the measured relational identity. Neither pulsar was declared
Phase A or Phase B. The two independent coordinates were:

1. `S_pair`: angular separation and its established Hellings–Downs relation;
2. `T_pair`: Pearson correlation of signed, robust-normalised timing residuals.

## What the geometry actually looks like

The native pair cloud is a broad vertical distribution around timing
correlation zero. Its angular-bin medians remain near zero instead of tracing
the Hellings–Downs curve. On the later affine 0–2 display this becomes a broad
band around `timing relation = 1`, with more observations on the spatially
close side because of the array's real sky coverage.

That display must not be over-read:

- `timing relation = 1` means **zero empirical correlation under this affine
  display**, not a demonstrated TE-ARA ridge;
- the two axes describe different independent pair quantities, so their sum
  is not constrained to two;
- the cloud does not show a recovered closing/reopening loop or a coupled
  Di-ARA under this instrument.

There is real texture in individual histories and individual pairs. Some pair
correlations exceed `|0.8|`, but their signs and sizes are not organized by
the independent spatial relation. Isolated extremes are therefore not a
common parent wave.

## Time accumulation

The earliest cumulative slice reached `+0.159`, but the association weakened
to `+0.016`, then changed sign to `-0.037`, and finished at `+0.030`. The three
non-overlapping thirds were `+0.111`, `-0.078` and `-0.016`.

The early value used only `85` pairs and did not strengthen as the array and
history grew. In this product it is a sparse early-sample feature, not a
coherent Time-facing buildup.

## Controls and data quality

- The `36` retained pulsars yield exactly `36×35/2 = 630` pairs.
- There are no duplicate unordered pairs and all `630` rows are finite.
- Recomputed Hellings–Downs values agree to `3.2e-16` maximum absolute error.
- Raising the shared-history minimum from `8` to `36` bins moves the observed
  association irregularly between `-0.072` and `+0.123`; it does not reveal a
  stable hidden trend.
- Reversing every second pulsar history gave `+0.0398`, close to the real
  `+0.0302`.
- Median absolute residual–DMX association was `0.120`. Pair timing strength
  versus pair DMX susceptibility was only `+0.0565`, so DMX does not obviously
  explain the full null result, although it remains one source of distortion.

The source README warns that the published residuals have already been
filtered through separate timing models. A stronger astrophysical claim needs
a joint refit of raw times of arrival and appropriate correlated-noise models.

## Framework reading

T441 successfully separates three things that had been at risk of being
collapsed into one label:

1. the **spatial parent scaffold** is independently measurable;
2. each pulsar carries a **signed timing history**;
3. a common **pair-level Time/Connection relation** is not recovered merely
   by correlating those histories at zero lag.

In ARA language, the endpoints and one axis are anchored, but the proposed
Time-facing child operation is too crude or too early in scale to lock the
parent relation. The result therefore narrows the search: “Time” in a pulsar
array is more likely carried by the frequency-resolved, noise-weighted shared
phase/cross-power relation than by raw residual movement alone.

## Best next pulsar test

Use the NANOGrav 15-year detection-era product as a known-science calibration:

1. recover the published pairwise optimal-statistic / Hellings–Downs geometry;
2. keep angular Space/Connection and frequency-resolved signed cross-power
   independent;
3. only after recovery, slice history causally to ask how that parent relation
   forms as time accumulates;
4. compare the mature relation with pulsar-label, phase-scramble, monopole and
   dipole controls.

That test asks a sharper ARA question: can the framework preserve a known
spacetime relation when the correct Time-facing child observable is used?

## Files

- Frozen procedure: `T441_FROZEN_PROTOCOL.md`
- Main script: `t441_pulsar_spacetime_geometry.py`
- Validation script: `validate_t441.py`
- Geometry-first visual: `results/T441_GEOMETRY_FIRST.png`
- Summary: `results/T441_SUMMARY.json`
- Validation: `results/T441_VALIDATION.json`
- Pair table: `results/T441_PAIR_GEOMETRY.csv`

