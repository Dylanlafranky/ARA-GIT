# T461B frozen correction — genuine cross-child relation

Frozen on 2026-08-30 after the T461A method audit and before any T461B outcome was computed or viewed.

## Unchanged question and source

The parent candidate remains **Time-as-retained cross-slice relation (R_{AB})**.
The primary empirical source remains the 217-cell T453 yeast prefix table with its unchanged development, 12-cell holdout and 119-cell external splits.

The quasar branch is removed from hypothesis gates because its candidate children failed independence and its support threshold truncated established long-delay regions. Exact T457 light-clock closure remains calibration only.

## Correct children

Child (A), state position:

- (a_g=x_{\mathrm{generation}}-1)
- (a_t=x_{\mathrm{clock}}-1)

Child (B), local change:

- (b_i=\mathrm{local\ interval\ ARA}-1)
- (b_s=\mathrm{interval\ trend})
- (b_e=\mathrm{clock\ excess})

## Frozen models

1. **State (A):** the two uncentred source state fields.
2. **Change (B):** the three source change fields.
3. **Additive (A+B):** all five source fields.
4. **Matched-capacity non-crossing control:** additive plus six within-child nonlinear terms
   
   \[
   a_g^2,\ a_t^2,\ a_ga_t,\ b_i^2,\ b_s^2,\ b_e^2.
   \]
5. **Corrected relation (R_{AB}):** additive plus all six cross-child terms
   
   \[
   a_gb_i,\ a_gb_s,\ a_gb_e,\ a_tb_i,\ a_tb_s,\ a_tb_e.
   \]

The matched-capacity control is crucial: it asks whether improvement comes from the *cross-child relation*, not merely from giving the model six more nonlinear columns.

## Estimator and evaluation

Unchanged from T461A:

- weighted ridge regression, alpha 1;
- training and standardisation use development cells only;
- equal total training weight per cell;
- non-negative prediction clipping;
- outcomes are future remaining divisions and remaining hours;
- holdout and external experiment banks evaluated separately;
- cell-mean MAE is primary;
- 2,000 whole-cell bootstraps, seed 4611.

## Gates

1. **B1:** corrected (R_{AB}) improves both holdout outcomes versus additive (A+B).
2. **B2:** corrected (R_{AB}) improves both holdout outcomes versus the matched-capacity non-crossing control.
3. **B3:** corrected (R_{AB}) improves both external outcomes versus the matched-capacity control.
4. **B4:** at least three of four split/outcome comparisons have (P(\text{gain}>0)\ge0.95) against the matched-capacity control.

Passing versus additive but failing versus matched capacity means “nonlinearity helps,” not “the cross-child relation is special.”

## Claim boundary

T461B can test whether this explicit interaction family adds prospective predictive information in yeast. It cannot by itself establish cross-medium transfer or prove that the physical identity is Time.

