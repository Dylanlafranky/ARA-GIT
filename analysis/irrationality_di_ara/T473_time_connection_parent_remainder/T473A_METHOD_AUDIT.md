# T473A method audit — preserved, not silently repaired

The first frozen T473 run completed successfully, but its parent-scale selection
criterion compared raw leave-one-trajectory-out RMSE at two different forecast
horizons. That is not a fair scale comparison:

- the `2 × child wavelength` horizon is intrinsically easier than the longer
  `4 × child wavelength` horizon;
- the two horizons had different eligible forecast origins (4,192 development
  rows at 2× versus 1,366 at 4×);
- a lower raw RMSE could therefore select the shorter horizon without identifying
  the better parent-scale relation.

The T473A outputs in `results/T473_*` are retained as the complete preliminary
run. They are not used for the parent-scale claim.

T473B corrects only the scale-selection comparison. It uses forecast origins
available to both horizons and selects the scale by out-of-trajectory improvement
over the same causal clock-plus-current-parent baseline. The holdout remains
untouched during scale selection.

