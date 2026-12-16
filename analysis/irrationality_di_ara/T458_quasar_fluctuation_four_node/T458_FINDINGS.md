# T458 findings — real lensed-quasar fluctuations

## Outcome

T458 recovered a real child-scale timing relation from 13 years of public COSMOGRAIL observations of HE 0435−1223.

Using only development seasons 1–9, the frozen estimator learned these arrival delays relative to image B:

| Branch | T458 blind fit | Published B-relative landmark | Absolute difference |
|---|---:|---:|---:|
| A−B | −10.3 d | −8.8 d | 1.5 d |
| C−B | −6.3 d | −7.7 d | 1.4 d |
| D−B | +5.6 d | +5.0 d | 0.6 d |

The median absolute difference is 1.4 days. The estimator is intentionally simpler than the publication's spline/regression methods, so this is a strong child-scale recovery rather than publication-grade precision.

## Untouched holdout transfer

The delays were frozen and applied unchanged to seasons 10–13. Relative to zero lag, weighted point-to-point dispersion fell by:

- A−B: 37.5%
- C−B: 27.7%
- D−B: 12.7%

All three branch directions transfer. Wrong-sign timing is worse for every branch and chronology shuffling is much worse. Raw correlation increases only slightly because slow common variation already makes the zero-lag curves correlate around 0.99; dispersion is the more informative timing measure.

## ARA reading

This test directly supports two child roles:

- `L_aB`: real R-band Light/information fluctuations are observed in four retained branches.
- `T_Ab`: relative arrival Time is recovered from their chronology and transfers to unseen seasons.

It partly exposes a third:

- `Γ_bA`: the foreground lens creates the branches, while the aligned residual history retains extrinsic microlensing, method error and detector noise. T458 cannot uniquely separate these, so it is a connection proxy rather than pure gravity.

The proposed fourth node remains external:

- `Sexp_Ba`: the published effective time-delay distance is 2612 Mpc, but it is one constant for this lens and has no temporal waveform in the light curves.

Therefore T458 is a successful **child-scale four-role separation**, not a direct observation of the proposed parent Time–Space-expansion Di-ARA.

## Lower Light–Connection candidate Di-ARA

After the frozen timing alignment, T458 formed two independent histories:

1. shared Light coherence, displayed as `1 + rolling mean cross-image correlation` on 0–2;
2. connection/extrinsic residual activity, displayed from rolling residual RMS using one development-fixed scale on 0–2.

The axes are not complements and are not forced to sum to two. Their plane contains a broad real band rather than an imposed diagonal. Development mostly occupies high Light coherence with variable residual activity. Holdout retains the high-coherence edge but contains both a quiet residual branch and later elevated residual excursions. This is promising geometry for a lower child Di-ARA, but the residual's mixed physical identity prevents a stronger claim.

## Coordinate correction

Bonvin et al. publish A-anchored pair differences `AB`, `AC` and `AD`. T458 uses B as zero. The correct translation is:

\[
A-B=-8.8\ \mathrm d,\qquad C-B=-7.7\ \mathrm d,\qquad D-B=+5.0\ \mathrm d.
\]

The first post-fit lookup copied `AC=-1.1` and `AD=-13.8` directly into B-relative slots. This was an identity-label error, not a model result. It was corrected before interpretation, and the amendment is recorded in `FROZEN_PROTOCOL.md`. No observation, search grid, split, fitted delay or holdout score changed.

## Scientific bridge

Established lens science relates the quantities by:

\[
\Delta t_{ij}=\frac{D_{\Delta t}}{c}\Delta\phi_{ij}.
\]

T458 measures `Δt`. Lens modelling is required for the combined geometric/gravitational Fermat difference `Δφ`. The expansion-dependent distance `DΔt` comes from a separate model and dataset. Using the published distance to compute `Δφ` is a useful crosswalk, but not an independent Information³ lock because one input is external and the distance analysis itself uses the measured delays.

## Limits and next rung

- The observing cadence is roughly 4–16 days with annual gaps, so sub-day structure is not directly available to this estimator.
- Seasonal vertical offsets reduce slow microlensing bias but do not reproduce the publication's full extrinsic-variability model.
- One lens cannot make the expansion-distance node vary through time.
- The 0–2 displays are local measurement maps, not universal landmarks.

The clean next test is a **multi-lens population transfer**: hold this timing method fixed, recover early-to-late delays for several independently monitored lensed quasars, retain each lens model's `Δφ`, and then test the higher-scale relation across varying redshifts and `DΔt`. That is the first rung capable of testing whether the child timing relation connects consistently to the proposed Space-expansion node.

