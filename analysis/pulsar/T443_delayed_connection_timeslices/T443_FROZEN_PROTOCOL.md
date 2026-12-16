# T443 — Frozen protocol: delayed connection in genuine pulsar time slices

Frozen before any time-slice trajectory was summarized, fitted, or scored.
Schema inspection and source-quality checks preceded this freeze; no result-level
trajectory was examined beyond the first source rows required to identify units.

## Question

Does an array-wide shared process become measurable before its Hellings–Downs
spatial connection is organized strongly enough to identify, and do early partial
connection states contain information about later connection strength beyond the
ordinary benefits of a longer observing baseline and a larger pulsar array?

This is the empirical, deliberately narrower version of the working idea that a
relation can be "already there" but delayed or strongly asymmetric in its visible
connection. It does **not** by itself test philosophical determinism.

## Who / What / When / Where / Why / How

- **Who:** the NANOGrav 15-year pulsar timing array. Pulsars and pulsar pairs are
  the measured children; the array-wide correlated process in each cumulative
  slice is the measured parent.
- **What:** native squared-amplitude estimates and uncertainties for
  Hellings–Downs (HD), monopole, and dipole spatial patterns, plus their optimal
  statistic signal-to-noise ratios (S/N). HD amount and HD connection recognition
  are kept separate.
- **When:** genuine six-month cumulative slices with a fixed start at MJD 53216.
  The primary series is the official Figure 9 range: more than six years through
  16.03 years, excluding the source notebook's accidental MJD 59072 slice.
- **Where:** official NANOGrav Figure 9 Feather products in the public 15-year
  stochastic-analysis repository. A fixed-end, moving-start series found in the
  same files is retained only as a secondary reverse-window control.
- **Why:** the published slices provide an actual time-facing cut. They can test
  whether connection evidence accumulates later than process amount, rather than
  mistaking posterior draws or a static spatial cross-section for elapsed time.
- **How:** summarize all 500 noise-posterior evaluations per slice; preserve native
  units; compare raw trajectories, uncertainty, component competition, forward and
  reverse windows, and rolling chronological predictions. A 0–2 ARA display is
  secondary and cannot manufacture a TE-ARA closure claim.

## Relational address

1. **Parent identity:** the array-wide correlated process recovered for one
   cumulative observation window.
2. **Child identities:** contributing pulsars and their inter-pulsar pair
   relations. The released file does not contain pair-level values, so the test
   cannot locate which child closes first.
3. **Time axis:** increased end date at fixed start for the primary forward series.
4. **Amount channel:** native `HD` squared-amplitude coefficient.
5. **Connection-recognition channel:** native `HD_SNR = HD / HD_ERR`.
6. **Alternative relation channels:** monopole and dipole amounts/S/N.
7. **Exposure variables:** elapsed years, number of pulsars, and the derived
   available pair count `N(N-1)/2` (capacity only, not a measured pair weight).

## Source and grain

- SCOS file SHA-256:
  `ee157327183b538191f0c62977719b37633f0ab984d6fd0b06044f71f2f4b7af`
- MCOS file SHA-256:
  `7fc3d9358565168a1f2358d0eed59f8ecb732235bdc00e255a6db0cf75849d92`
- Each file: 26,000 rows, 52 windows, 500 noise-posterior evaluations per
  window, 13 columns, no nulls.
- `SCOS` is the single-correlation optimal-statistic cut used in the published
  Figure 9 notebook.
- `MCOS` jointly fits HD, monopole, and dipole components and is a stricter
  component-separation companion, not a duplicate measure.

The 500 rows in a window are posterior-noise evaluations, not 500 independent
chronological events. The cumulative six-month windows overlap heavily, so the
number of independent time observations is the number of slices, not 500 times
that number.

## Frozen hypotheses

### H1 — delayed visible connection

The HD amount trajectory contains a persistent positive parent process before the
HD connection-recognition trajectory reaches its later organized state. Evidence
will be read from the native amount, error, and S/N histories together—not from a
single arbitrary threshold.

### H2 — early state contains later-state information

A rolling, strictly chronological one-step forecast that adds the current
component state (HD amount/error and monopole/dipole competition) should improve
prediction of the next slice's median HD S/N over exposure-only baselines using
elapsed years and pulsar/pair count.

This is the operational form of "the later relation is encoded in the earlier
partial geometry." It is a predictive association, not proof of literal future
causation.

### H3 — asymmetry is relational, not duration alone

At matched or near-matched durations, the forward and reverse-window histories may
differ because they contain different chronology and array composition. Any such
difference must be reported alongside pulsar counts and cannot be attributed to
time alone.

### H4 — HD organization is not interchangeable with every spatial pattern

SCOS may show cross-talk among individually fitted patterns; MCOS should clarify
whether the evolving relation remains HD-dominant after monopole/dipole components
are fitted jointly. A general rise in all three S/Ns is not unique HD organization.

## Geometry-first outputs

1. Native HD amount, uncertainty, and S/N through forward time.
2. Native HD/monopole/dipole S/N histories for SCOS and MCOS.
3. A time-facing amount-versus-connection path, colored by elapsed years and
   annotated with pulsar count changes.
4. Matched-duration forward versus reverse-window histories.
5. Exposure-normalized residuals after the published expectation
   `S/N proportional to N_psr * sqrt(T)` is fitted with a free coefficient.
6. Rolling chronological next-slice prediction errors for:
   - persistence;
   - elapsed time only;
   - elapsed time plus pulsar/pair count;
   - exposure plus the current measured component state.
7. A secondary 0–2 ARA view only after native results are shown.

## Controls and anti-leakage rules

- All forecasts use only slices available before the predicted slice.
- The 500 posterior evaluations supply within-slice uncertainty; they are not used
  as independent time observations in regression significance.
- Random row splits are forbidden.
- Duration/pulsar baselines are reported even if the ARA-state model wins.
- Wrong chronological order and shuffled-state controls are descriptive because
  adjacent cumulative slices are dependent.
- The source notebook's MJD 59072 forward slice is excluded exactly as documented.
- The reverse-window series is secondary because it is present in the files but is
  not used by the published Figure 9 notebook.

## Interpretation boundaries

- A positive result supports delayed **recognition/organization** of spatial
  connection in this measurement. It does not show that gravity literally comes
  into existence at the later slice.
- Because `HD_SNR` is algebraically `HD / HD_ERR`, amount and recognition are not
  independent observables. The useful question is whether uncertainty reduction
  and component separation organize the relation later than the amount appears.
- No pair-level rows means no direct child-to-parent closure or individual pulsar
  handover can be claimed.
- No affine midpoint will be called an ARA ridge unless native closure is shown.
- Gates are frozen diagnostics only. Full distributions and trajectory shapes have
  interpretive priority.

## Outcome classes

- **Supports delayed recognition:** positive/persistent amount visibly precedes
  stronger/reliable HD organization, MCOS preserves HD specificity, and early
  component state improves rolling prediction beyond exposure-only baselines.
- **Exposure explains it:** time and pulsar count explain later S/N as well as or
  better than component state; delayed connection is not required.
- **Ambiguous:** amount and S/N cannot be temporally separated, SCOS/MCOS disagree,
  or too few effective slices support stable rolling comparison.
- **Contradicts the proposed direction:** no earlier parent amount is present, or
  component-state features consistently degrade honest chronological forecasts.
