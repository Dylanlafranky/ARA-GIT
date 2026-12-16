# T458 — Real lensed-quasar fluctuation timing and four-node separation

**Status:** frozen before execution  
**Test type:** real public-data, chronological development/holdout test  
**Primary system:** quadruply lensed quasar HE 0435−1223  
**Primary observations:** 884 R-band epochs of images A, B, C and D from COSMOGRAIL/VizieR

## Question

Can the same real quasar fluctuation be recovered through four gravitationally lensed light branches, with its branch delays learned from earlier years and transferred unchanged to later unseen years?

The ARA question is deliberately narrower than “does this reveal the parent Time wave?” It asks whether a child-scale mixed system can keep four proposed roles separate:

\[
T_{Ab}\longleftrightarrow S^{\mathrm{exp}}_{Ba},
\qquad
L_{aB}\longleftrightarrow \Gamma_{bA}.
\]

Here `T` is relative arrival delay, `L` is the observed light fluctuation, `Γ` is the lens/connection contribution, and `Sexp` is the expansion-dependent distance scale. The test must report which roles are directly observed, derived, or imported from an external lens model.

## Who, what, when, where, why and how

- **Who:** one variable quasar, four observed lensed images A–D, the foreground lens galaxy and the observer.
- **What:** observed heliocentric dates, relative magnitudes, measurement errors, common fluctuation structure, image-to-image delays, slow extrinsic residuals and published lens-distance context.
- **When:** the real 2003–2016 monitoring history. Seasons are identified only from gaps longer than 60 days. The final four seasons are untouched timing holdout data; all earlier seasons are development data.
- **Where in ARA:** the quasar fluctuation is the shared parent event. Images A–D are retained light children/branches. Their relative arrival offsets are the time-facing child relation. The lens is the connection-heavy coupling that creates the branches. The time-delay distance is an external parent-scale distance relation, not a fluctuating child in this dataset.
- **Why:** move from T457’s exact/synthetic light-clock calibration to a real system in which the same information is seen through several paths and at several arrival times.
- **How:** learn branch delays from development seasons only, freeze them, align the held-out seasons, compare against zero-lag/wrong-sign/shuffled controls, and then inspect the residual geometry without allowing gates to replace the data.

## Primary data and scientific bridge

Primary table:

- VizieR `J/MNRAS/465/4914/fig2`, Bonvin et al. (2017), DOI `10.26093/cds/vizier.74654914`.
- Columns: `MHJD`, magnitudes and uncertainties for images A–D.
- The source table is preserved verbatim under `source/` with a retrieval record and hash.

Primary paper:

- Bonvin et al. (2017), *H0LiCOW V. New COSMOGRAIL time delays of HE 0435−1223*, DOI `10.1093/mnras/stw3006`, arXiv `1607.01790`.

The physical bridge retained in raw units is:

\[
\Delta t_{ij}=\frac{D_{\Delta t}}{c}\,\Delta\phi_{ij},
\]

where `Δt` is the observed branch delay, `DΔt` is the expansion-dependent time-delay distance, and `Δφ` contains the lens geometric and gravitational-potential difference. Published `DΔt` is context only and is not used to learn the fluctuation delays.

## Frozen chronology split

1. Sort observations by `MHJD`.
2. Start a new observing season after any gap greater than 60 days.
3. Assign the final four complete seasons to holdout.
4. All preceding seasons are development.
5. No holdout magnitude or published delay may influence the fitted delay.

If the automatic gap rule yields fewer than eight total seasons, stop and report the mismatch rather than redefining the split.

## Frozen delay estimator

Image B is the reference branch because the source paper expresses the delays relative to B. For each of A, C and D:

1. Search an arrival-delay grid from −25 to +25 days in 0.1-day steps.
2. Convert each trial delay into a shared-source time by shifting only the candidate image timestamps.
3. Form cross-image pairs within a 7-day decorrelation window.
4. Weight pairs by photometric uncertainty and linearly taper their weight to zero at 7 days.
5. Remove one weighted magnitude offset per observing season. This is a nuisance correction for slow extrinsic brightness differences; it cannot move a point in time.
6. Score the remaining cross-image dispersion. The development minimum is the frozen delay.

Uncertainty/robustness is described by leaving out one development season at a time and re-estimating the delay. This is not promoted to a formal posterior interval.

## Frozen holdout transfer

The development delay is applied unchanged to every holdout season. Only a vertical magnitude offset may be re-estimated within each holdout season. The report must show:

- aligned and unaligned holdout histories;
- pairwise weighted dispersion and correlation;
- the number and temporal distribution of matched observations;
- each branch separately, not only a four-branch average.

## Frozen controls

1. **Learned live delay:** development delay, correct sign, correct chronology.
2. **Zero delay:** same preprocessing with no temporal shift.
3. **Wrong sign:** negative of the learned delay.
4. **Chronology shuffled:** candidate-image magnitudes permuted within each holdout season using seed `458` while retaining timestamps and errors.
5. **Published-delay landmark:** evaluated only after the blind development fit; it is a scientific comparison, not a fitting input.

The controls are diagnostics. A binary gate may summarize them, but graphs and raw effect sizes remain primary.

## ARA/Di-ARA representations

Raw days and magnitudes are always shown before any 0–2 coordinate.

### Time-facing branch coordinate

For branch `i` relative to B:

\[
x_{T,i}=2\frac{|\tau_i|}{\max_j |\tau_j|}.
\]

This is a within-system relative child coordinate. It does not establish a universal Time scale and it does not force a complementary partner to sum to two.

### Lower Light–Connection candidate Di-ARA

After applying the frozen delays:

- `L_aB` is represented by rolling shared four-image coherence on its natural correlation scale and by a labelled 0–2 display map `1 + r`.
- `Γ_bA` is represented by the independently computed rolling RMS of the image-specific residuals after the common fluctuation is removed, shown first in magnitudes and then on a robust 0–2 display map.

The two axes are independently normalised. They are **not** complements and are not forced to sum to two. A path in this plane is a candidate child Di-ARA trajectory only; it becomes stronger evidence only if its chronology and structure transfer to holdout.

### Expansion node boundary

The published effective time-delay distance `DΔt = 2612^{+208}_{−191} Mpc` is external context from the lens model. It is constant within this one system. It may locate the Space-expansion node in the crosswalk, but it cannot supply a temporal waveform here.

## Interpretation boundary

A successful timing transfer would show that the real child system contains separable shared Light information and branch-relative Time information, while lens/extrinsic connection effects remain visible in the residual. It would not prove that `c` is a cosmic parent, that Space and Time form the proposed universal Di-ARA, or that the expansion parent has been observed fluctuating. Failure to reproduce the publication-grade delays with this deliberately simple estimator is informative about method resolution, not evidence against the underlying lens delays.

## Post-execution coordinate amendment (not a model change)

The frozen protocol correctly chose image B as the estimator's zero, but its prose initially treated the paper's `AB`, `AC` and `AD` pair values as though all three were already B-relative. They are A-anchored pair differences. Before interpreting the fit, the published landmarks were translated to the estimator's B-relative coordinate:

\[
A-B=-8.8\ \mathrm d,\qquad
C-B=(-8.8)-(-1.1)=-7.7\ \mathrm d,\qquad
D-B=(-8.8)-(-13.8)=+5.0\ \mathrm d.
\]

No observed value, delay search, split, score, or fitted parameter changed. This amendment corrects only the crosswalk used after fitting. The first uncorrected summary is not used as evidence.
