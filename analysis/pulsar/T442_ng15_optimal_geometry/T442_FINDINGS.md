# T442 — NANOGrav 15-year optimal-statistic spacetime geometry

## Result in plain language

The known pulsar spacetime relation is present, but it is not visible by giving
every pulsar pair equal weight.

The official product contains `2,211` distinct pairs from `67` pulsars and
`20,000` posterior noise states for each pair. The raw posterior-median pair
cloud is extremely broad. Its ordinary association with the Hellings--Downs
spatial response is only Pearson `0.0102` and Spearman `0.0836` in the fixed
spectral-index product. Some individual pair estimates reach tens of thousands
of `10^-30` amplitude-squared units, but those same pairs have comparably huge
uncertainties and contribute almost no reliable weight.

Once the published noise-aware relational instrument is used, the established
positive--negative--positive angular pattern is recovered:

- fixed `gamma = 13/3`: Hellings--Downs S/N `4.486 ± 1.021` across posterior
  noise states;
- varied `gamma`: Hellings--Downs S/N `4.983 ± 1.100`;
- posterior-median best-fit fixed-gamma amplitude squared:
  `(6.941 ± 1.587) × 10^-30`;
- posterior-median best-fit varied-gamma amplitude squared:
  `(6.208 ± 1.264) × 10^-30`.

These independently reproduce NANOGrav's published approximately `4 ± 1` and
`5 ± 1` optimal-statistic S/N results. The full-pair figure retains the noisy
cloud; the equal-count panel shows how reliable pair identities collectively
trace the Hellings--Downs curve.

## Exact scientific crosswalk

NANOGrav defines each pair estimator so that

\[
E[\rho_{ab}] = A^2\,\Gamma(\xi_{ab}),
\]

where `xi_ab` is the pulsar-pair angular separation, `Gamma` is the
Hellings--Downs spatial response and `A^2` is the shared-process amplitude
squared. The optimal statistic is the inverse-variance-weighted,
template-matched combination of all pair estimators.

In the present ARA reading:

- `xi` and `Gamma(xi)` are the independently fixed Space/Connection scaffold;
- signed `rho_ab` is the pair's time-facing shared relation;
- `sigma_ab` records how strongly that pair can participate in the parent
  measurement;
- the optimal statistic is the compressed parent/common-process reading.

This is an exact crosswalk to an established instrument, not an independent ARA
prediction of the Hellings--Downs formula.

## What changed relative to T441

T441 used ordinary zero-lag correlation between published, timing-model-filtered
11-year residual histories. It found Pearson `0.0435` and Spearman `0.0302`
against the Hellings--Downs coordinate.

T442 does not erase that result. It explains its measurement boundary. The
common relation lives in a noise-aware, spectrum-aware cross-covariance, not in
ordinary simultaneous movement of the filtered residual values. In ARA terms,
T441 looked for the relation in each pair's visible motion; T442 measures the
pair's reliable participation in the shared parent.

The result therefore supports a central methodological rule of the framework:
changing the relational cut changes which part of the geometry is exposed.

## Geometry and impurity

The fixed- and varied-spectral-index pair medians are exceptionally stable with
one another (Pearson `0.99966`; Spearman `0.97859`), so the visible pair geometry
is not an artefact of choosing one of those two products after inspection.

Single-template posterior-median fits in the fixed-gamma product give:

| template | amplitude squared (`×10^-30`) | S/N |
|---|---:|---:|
| Hellings--Downs | `6.941 ± 1.587` | `4.374` |
| monopole | `1.141 ± 0.288` | `3.963` |
| dipole | `1.486 ± 0.435` | `3.417` |

Those single-template responses are not independent identities: one true
correlation form can excite another template. In a simultaneous fixed-gamma
three-component fit, the median-state components become:

| component | amplitude squared (`×10^-30`) | S/N |
|---|---:|---:|
| Hellings--Downs | `5.188 ± 1.793` | `2.894` |
| monopole | `0.771 ± 0.327` | `2.360` |
| dipole | `0.299 ± 0.530` | `0.564` |

The Hellings--Downs component remains strongest, monopole participation remains,
and the dipole largely weakens. This is compatible with NANOGrav's own
multiple-correlation warning: the observed parent is not a perfectly isolated
one-template laboratory identity.

## Controls

A fixed-seed diagnostic that permuted the Hellings--Downs values among the
`2,211` pair positions produced no S/N as large as the correct ordering in
`2,000` trials (`p=(0+1)/(2000+1)=0.000500`) for either spectral treatment.
This shows that the angular ordering matters. It is not a physical sky scramble
and must not replace the publication's official phase-shift and sky-scramble
calibrations.

The exact released geometry also passed numerical reconstruction:

- `2,211 = 67 choose 2`;
- all values finite and all uncertainties positive;
- stored Hellings--Downs response versus recalculation maximum error
  `2.22 × 10^-16`;
- independent recomputation of selected posterior S/N values maximum error
  `1.78 × 10^-15`.

## ARA boundary

The secondary 0--2 figure uses

\[
x_{\rm Space}=\frac{2\xi}{\pi},\qquad
x_{\rm shared}=1+\frac{\rho}{\hat A^2}.
\]

Its horizontal value `1` means zero normalized correlation under this affine
display. It is **not** declared a TE-ARA ridge or closure point. No complement
was forced and no pair was pre-labelled Phase A or Phase B.

## What remains unresolved

T442 recovers the full-baseline parent relation. It does not yet show how that
relation accumulates through chronological time. The `20,000` rows are posterior
noise states, not event ticks.

The official repository does, however, contain the Figure 9 six-month
accumulation analysis. That is the correct next pulsar test: preserve the known
Hellings--Downs instrument and examine genuine expanding time baselines, while
separating growth caused by longer observation from growth caused by adding new
pulsars and therefore new pair identities.

## Sources and files

- [NANOGrav 15-year evidence paper](https://arxiv.org/abs/2306.16213)
- [Official NANOGrav 15-year analysis repository](https://github.com/nanograv/15yr_stochastic_analysis)
- Frozen protocol: `T442_FROZEN_PROTOCOL.md`
- Main analysis: `t442_ng15_optimal_geometry.py`
- Independent validation: `validate_t442.py`
- Geometry-first figure: `results/T442_GEOMETRY_FIRST.png`
- Pair tables, posterior statistics, bins, controls and summaries: `results/`
