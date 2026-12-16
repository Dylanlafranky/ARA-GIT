# T443 — Delayed connection in genuine pulsar time slices

## Outcome first

The time-slice data show a real staged emergence of the array-wide
Hellings–Downs (HD) relation, but they do **not** show that an independently
measured positive parent process was already present before that connection
became visible.

The strongest defensible reading is:

> More observing time and, especially, more participating pulsars/pairs make a
> previously unresolved spatial connection increasingly precise, positive and
> eventually HD-specific. The released coefficient does not independently
> expose the hidden pre-connection process, and the measured early state did
> not improve next-slice prediction beyond ordinary exposure.

This supports delayed **connection recognition/locking**. It does not establish
literal future causation or strict determinism.

## Frozen relational address

- **Parent:** the array-wide correlated process in one cumulative observation
  window.
- **Children:** pulsars and their pair relations. Pair capacity is
  `N(N-1)/2`; this release does not expose each pair's time-slice contribution.
- **Time-facing cut:** the official fixed-start six-month cumulative windows.
- **Amount channel:** the native signed HD squared-amplitude coefficient.
- **Connection-recognition channel:** native `HD_SNR = HD / HD_ERR`.
- **Competing identities:** monopole and dipole spatial templates, jointly fit
  in MCOS.
- **Ordinary exposure:** observing span and number of pulsars, represented by
  the published scaling opportunity `N_psr sqrt(T)`.

The 500 rows per window are posterior-noise evaluations, not 500 chronological
events. The 21 cumulative slices overlap and therefore are not independent
trials.

## What the native data show

Across the 21 official forward slices from `6.03` to `16.04` years:

- SCOS median HD S/N changes from `-2.839` to `+5.013`.
- The signed median HD coefficient shifts from
  `-69.10 × 10^-30` to `+6.05 × 10^-30`.
- HD fit precision improves `20.16×`.
- The median coefficient first becomes and remains positive at `11.535` years
  in both SCOS and MCOS.
- In the stricter joint MCOS fit, HD is the largest of HD, monopole and dipole
  in only `2/21` slices. It becomes persistently larger only at `15.535` years,
  finishing `+0.446` S/N above the strongest alternative.

The geometry is therefore staged:

1. broad, noisy and sometimes negative correlation estimates;
2. a persistent positive HD-oriented relation;
3. much later, a relation that is distinguishably more HD-like than the
   monopole and dipole alternatives.

That staged ordering is the strongest empirical counterpart here to
"connection already assembling before its final identity is locked."

## Exposure and child participation

An affine fit of SCOS HD S/N to `N_psr sqrt(T)` accounts for `R² = 0.940` of
the observed in-sample trajectory. Pulsar count alone accounts for
`R² = 0.926`, while `sqrt(T)` alone accounts for `R² = 0.858`.

At matched duration, the later fixed-end windows contain a median `35.5` more
pulsars and have a median SCOS HD S/N `5.72` higher than the early fixed-start
windows. This is not a clean causal decomposition—chronology and array
composition change together—but it strongly shows that the visible parent
relation depends on which children and pair opportunities participate, not
elapsed duration alone.

In ARA language, this is compatible with a parent connection becoming visible
through accumulating child relations. The public aggregate product cannot tell
which child relation locks first.

## Frozen predictive test

Twelve strictly chronological one-step predictions were available:

- exposure-only MAE: `0.486`;
- persistence MAE: `0.573`;
- exposure plus current multichannel state MAE: `0.597`.

Adding the measured early state made the forecast worse. In 1,000 shuffled-state
controls, the observed state model was unexceptional (`p = 0.738` for control
MAE at least as good as observed under the registered direction).

Therefore this cut does not support the stronger claim that the measured early
geometry contains recoverable next-slice information beyond ordinary exposure.
It does not rule out an unmeasured hidden state; it says this released state
vector did not reveal it.

## Why the "already there" clause remains unresolved

The released HD coefficient is a **signed optimal-statistic estimator**. It is
negative early and is algebraically coupled to HD S/N through its fit error.
It is not an independent measurement of an underlying common uncorrelated
process. Consequently, T443 cannot independently compare:

1. a positive common process already present, and
2. its later HD spatial organization.

That requires a separate common-process/CURN history beside the HD history,
preferably with pulsar- or pair-level dropout/participation values. Without that
second observable, calling the early state "present in the future" would exceed
the data.

## Data quality and audit

- Source hashes match the frozen official files.
- Both files contain 52 windows × 500 rows with no null cells and positive fit
  errors.
- `HD_SNR = HD / HD_ERR` is exact in the source rows.
- The independent recalculation reproduces all 21 forward slices, endpoints and
  the `11.535`-year persistent-positive transition.
- Exact duplicates are rare. Removing them changes the worst window's median HD
  S/N by less than `0.018` and less than `0.28%` of that window's native scale.
- Rolling-forecast target alignment and no-lookahead indexing passed.

## Verdict

**Mixed, informative result.**

- **Supported:** connection recognition becomes progressively more precise and
  identity-specific across genuine time slices; array composition/child
  participation is a major part of that emergence.
- **Not supported:** the chosen early state predicts later HD connection beyond
  exposure.
- **Unresolved by this release:** whether an independently measurable parent
  process is already present before HD organization becomes visible.
- **Not claimed:** TE-ARA closure, a physical ridge at affine `1`, philosophical
  determinism, or pair-level child order.

## Files

- Frozen protocol: `T443_FROZEN_PROTOCOL.md`
- Portable report: `T443_DELAYED_CONNECTION_REPORT.html`
- Geometry-first visual: `results/T443_GEOMETRY_FIRST.png`
- Numeric summary: `results/T443_SUMMARY.json`
- Independent audit: `results/T443_VALIDATION.json`
- Analysis script: `t443_delayed_connection_timeslices.py`
- Validation script: `validate_t443.py`

Source: [NANOGrav 15-year Figure 9 release](https://github.com/nanograv/15yr_stochastic_analysis/tree/main/data_release/figure_9) and the [NANOGrav 15-year gravitational-wave-background paper](https://arxiv.org/html/2306.16213).
