# T473B frozen protocol — corrected parent-scale selection

## Reason for the B run

T473A is preserved but its raw-RMSE comparison across unequal horizons is not a
valid parent-scale selector. This correction was frozen before inspecting T473B
holdout results.

## What remains unchanged

- Bosch real engine-bench source and T471/T472 event construction.
- Development trajectories 10–19 and 30–39; holdout trajectories 53–65.
- Child wavelength estimator, causal features, candidate scales 2× and 4×.
- Additive child projection, expected parent ridge, directional R_AB histories,
  zero-input and inertia Te-ARA remainder constructions.
- Forecast model ladder, collapse definition, bootstrap, shift control, and
  claim boundary.

## Corrected scale selector

1. Form the intersection of development forecast origins `(event_id,
   source_index)` for which both 2× and 4× targets are available.
2. At each candidate scale, perform leave-one-development-trajectory-out fits
   for both:
   - causal clock + current parent baseline;
   - full joint Time–Connection + remainder model.
3. Compute pooled out-of-trajectory RMSE for each model.
4. Define normalized scale skill as

   `skill = (baseline RMSE - full RMSE) / baseline RMSE`.

5. Select the scale with larger skill. Break an exact tie by lower full-model
   RMSE, then by the shorter scale.
6. Do not inspect or use holdout outcomes during selection.

The selected-scale holdout evaluation then uses every eligible origin for that
scale. A separate common-origin sensitivity is retained so the 2×/4× comparison
remains visible.

## Interpretation

Passing or failing the frozen prediction gates does not erase the measured
geometry. The report must show the child wavelength, both scale envelopes,
ridge/remainder histories, forecast errors, event-level variation, calibration,
and the no-new-input/inertia counterfactuals.

