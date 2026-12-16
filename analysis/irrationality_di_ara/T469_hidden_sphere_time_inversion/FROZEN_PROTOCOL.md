# T469 — Hidden-sphere indentation and Time-coordinate inversion

## Question

Does the local scour cavity measured in T467 behave like the visible indentation of a hidden spherical identity, and can its observed radius be used to recover a non-trivial ARA Time coordinate?

The proposed local spherical-cap relation is

\[
r^2 = 2Sh-h^2,
\]

where `r` is the apex-centred cavity rim radius, `h` is maximum cavity depth, and `S` is a latent sphere radius shared across stages. In normalized form,

\[
C=r/S,\qquad T=h/S,\qquad C^2+(T-1)^2=1.
\]

The two inverse branches are

\[
T=1\pm\sqrt{1-C^2}.
\]

The minus branch is the opening/Phase-A cap (`0 <= T <= 1`); the plus branch is the returning/Phase-B cap (`1 <= T <= 2`).

## Scale lock

The primary `r` and `h` must come from the same local child cavity:

- `h`: T467 maximum depth of the selected connected erosion component.
- `r`: T467 median apex-centred rim radius of that same component.

The following are kept separate and may not replace the local radius:

- `L`: displacement from the fixed pier parent at `(0,0)` to the fitted local erosion apex. This is a parent-to-child coupling coordinate.
- `R_parent`: T468 median reach measured from the fixed pier parent. Combining `R_parent` with local depth is an explicit wrong-scale control, not a physical sphere claim.

## Data and grain

- Source: the 15 public NUMPIERS photogrammetric DEMs already audited in T467 and T468.
- Unit of inference: one independently restarted matched experiment at one stop time.
- Development: 10 experiments from 5 minutes through 36 hours.
- Untouched holdout: 5 experiments at 48 hours, 72 hours, 5 days, 8 days, and 11 days.
- These are not repeated scans of one evolving bed. Chronological language means ordered matched realizations, not a directly observed individual trajectory.

## Frozen models

Every fitted parameter is learned from the ten development stages only.

1. **Fixed hidden sphere:** one shared `S`, chosen to minimize development radius RMSE subject to a real cap for all development stages.
2. **Parent-coupled sphere:** infer stagewise diagnostic `S_i=(r_i^2+h_i^2)/(2h_i)` in development, fit `log(S_i)=a+bL`, and predict holdout radius from holdout `h` and independently measured `L`.
3. **Chronology-drift sphere:** fit `log(S_i)=a+b log(1+hours)` in development. This tests whether an evolving sphere scale merely tracks exposure duration.
4. **Cone:** `r=k h`.
5. **Paraboloid/small-cap law:** `r=sqrt(k h)`.
6. **Free power law:** `r=k h^p`.
7. **Physical-time linear:** `r=a+b hours`.
8. **Log-time linear:** `r=a+b log(1+hours)`.
9. **No-growth baseline:** development median radius.

The stagewise `S_i` closes the cap equation by construction and is therefore diagnostic only. Evidence for a sphere must come from cross-stage stability or from parameters frozen before the holdout.

## Primary scores

- Forward holdout radius RMSE and MAE.
- Improvement relative to the no-growth baseline.
- Inverse holdout depth RMSE for models with an analytic inverse.
- Fixed-sphere Phase-A versus Phase-B inverse error.
- Development and holdout variation of diagnostic `S_i`.
- Holdout closure residual under the development-frozen scale.

## Controls and robustness

1. **Exact holdout pairing control:** keep the five holdout radii fixed and enumerate every permutation of their depth labels. The empirical probability is the fraction with RMSE no larger than the actual depth-radius pairing, including the observed case correction.
2. **Wrong phase:** score the plus/Phase-B inverse wherever the fixed sphere has a real inverse.
3. **Wrong scale:** combine local depth with T468 fixed-parent radius and fit a separate sphere. It may be numerically smooth but cannot establish a local spherical cap.
4. **Threshold sensitivity:** rerun the raw DEM registration at 1 mm, 2 mm, and 5 mm erosion thresholds and repeat the fixed-sphere and free-power holdout comparison.
5. **Whole-stage bootstrap:** resample development experiments, refit `S`, and report the 95% interval. Raster cells are not treated as independent samples.

## Frozen interpretation ladder

- **Exact fixed sphere:** fixed sphere improves holdout RMSE by at least 20% over no growth, its holdout pairing probability is at most 0.05, and development `S_i` coefficient of variation is at most 0.25.
- **Evolving curvature scale:** a coupling- or chronology-varying `S` improves materially over the fixed sphere, while stagewise `S_i` is not stable.
- **Local cap resemblance only:** the spherical relation is descriptively useful but does not transfer better than simpler depth-radius laws.
- **No Phase-B observation:** if every frozen-scale `T=h/S` remains below 1, the data show only the opening side and cannot locate ridge crossing or reclosure.

These labels summarize the evidence but do not replace the full shape, residual, threshold, and control displays.

## Falsifiers

- A single development-frozen `S` does not reconstruct holdout radius or depth.
- A simpler cone, paraboloid, or free power law transfers better.
- The actual holdout depth-radius pairing is not unusual among permutations.
- `S_i` varies strongly by stage or threshold.
- Apparent closure appears only after mixing the parent-relative and apex-relative radii.

## Claim boundary

T469 can test a geometric measurement rule on matched scour cavities. It cannot establish that physical time is literally a hidden sphere, that the same sphere is directly observed through time, or that a Phase-B return occurred. A successful equation is a transferable coordinate relation; a physical identity claim requires independent longitudinal data and an independently measured latent scale.
