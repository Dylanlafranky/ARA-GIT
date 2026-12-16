# T466 frozen protocol

Frozen before inspecting holdout outcomes or fitting predictive models.

## Question

Within a repeatedly replenished real identity, where does the useful handover information reside?

1. current replenishment-versus-spend/damage state;
2. independently measured connection quality;
3. historical excess path `R_AB` between the grandchild state and parent persistence;
4. or a combination in which connection quality mediates grandchild effects on the parent.

## Relational address, stated explicitly

- **Who:** one NASA Li-ion battery cell (`P`).
- **What repeats:** matched charge-discharge cycles.
- **Grandchild cut (`G`):** accepted charge energy versus discharged energy; discharge thermal burden is retained as a separate damage child.
- **Child cut (`C_Q`):** latest causally available electrolyte and charge-transfer resistance from EIS.
- **Parent state (`P`):** discharge capacity.
- **Parent handover landmark:** first `capacity <= 1.4 Ah`.
- **Vertical historical cut:** the causal path of `(G, P)` across cycles.
- **Prediction target:** parent capacity loss over the next five discharge cycles.

No change of relational rung is permitted without an explicit report note.

## Frozen data split and eligibility

- Development: B0005, B0006.
- Holdout: B0007, B0018.
- A discharge row is eligible after discharge index 9, has finite capacity and paired charge/discharge energy, has a preceding EIS measurement, and has a five-cycle-ahead capacity observation.
- Latest prior EIS is used causally; its operation-age and hour-age are retained.
- No future interpolation is allowed for prediction features.

## Frozen coordinates

### Parent handover coordinate

Let `C0` be the median capacity of the first ten discharge observations for that cell. The descriptive parent degradation ARA is

`P_A = clip(2 * (C0 - C_n) / (C0 - 1.4), 0, 2)`.

It is 0 near the cell's beginning and 2 at the published EOL landmark. Prediction models also retain physical capacity in Ah so the ARA display mapping cannot manufacture forecast skill.

### Grandchild energy cut

The same-unit replenishment/spend pair is

`G_RR = 2 * E_charge / (E_charge + E_discharge)`

`G_DD = 2 * E_discharge / (E_charge + E_discharge)`.

By construction `G_RR + G_DD = 2`. The resulting anti-diagonal is a coordinate identity, not evidence of a discovered law. Thermal burden is an independent damage proxy and is not added to energy before normalization.

The primary scalar grandchild state is `G = G_DD`; higher values mean a larger share of the observed input-output energy pair left through discharge rather than remaining in the charge requirement.

### Child connection-quality coordinate

`C_Q` is modeled from physical `log(Re)` and `log(Rct)`. For descriptive 0-2 display only, resistance increase is measured relative to each cell's first ten causally observed EIS-linked discharge rows, with the upper scale fixed from the development cells' near-EOL resistance change. That scale is then applied unchanged to B0007 and B0018.

### Vertical historical `R_AB^(G:P)`

At cycle `n`, for the causal point history `X_i=(G_i,P_i)`:

`S_n = sum_i ||X_i - X_(i-1)||`

`D_n = ||X_n - X_0||`

`R_AB_cumulative(n) = S_n - D_n`.

The primary local history uses the same calculation over the latest eight eligible points: `R_AB_local8`. Window lengths 4 and 16 are sensitivity checks only.

For shared 0-2 visual overlays only, `R_AB_local8` is divided by the development 95th percentile and multiplied by 2, then clipped to 0-2. Predictive models retain the uncompressed path value.

## Frozen target

`parent_loss_next5 = capacity_n - capacity_(n+5)`.

Positive values indicate capacity loss. This asks about the next parent change rather than merely reconstructing the current lifespan position.

## Frozen model ladder

All models are standardized ridge regressions with fixed `alpha = 1` fitted on development cells only.

Continuous features are winsorized to the development 1st/99th percentiles, then centered on the development median and scaled by the development interquartile range. This was frozen after source QA found five finite but physically anomalous low-charge-energy rows; they remain in the analysis and visible in the raw data rather than being outcome-filtered away.

1. **State/clock baseline:** current capacity, discharge index, elapsed days, discharge endpoint voltage, current load, and EIS age.
2. **+ Grandchild:** energy cut, charge/discharge energy, energy efficiency, and thermal burden.
3. **+ Connection child:** `log(Re)`, `log(Rct)`, and their causal one-step changes.
4. **+ Vertical history:** cumulative and local-8 `R_AB` plus cumulative discharged-energy throughput.
5. **Combined:** baseline + grandchild + connection child + vertical history.

No holdout-driven feature deletion or replacement is permitted. Missing optional one-step changes are filled with the development median after missingness indicators are added.

## Competing hypotheses

- **H1 — direct state:** the current grandchild cut is sufficient; `C_Q` and `R_AB` add no stable holdout information.
- **H2 — connection mediation:** grandchild state predicts later `C_Q`, `C_Q` predicts later parent loss, and adding `C_Q` reduces the grandchild contribution.
- **H3 — historical relation:** `R_AB^(G:P)` improves future parent prediction after controlling current parent state, operating phase, grandchild state, and `C_Q`.
- **H4 — mixed:** current state, connection quality, and historical relation each carry non-redundant information.

## Mediation-compatible checks

These are observational and cannot establish causation by themselves.

1. Does current grandchild state predict five-cycle change in `log(Re + Rct)`?
2. Does current `C_Q` predict five-cycle parent loss after baseline controls?
3. Does adding `C_Q` reduce the out-of-sample contribution of grandchild features?
4. Does `R_AB` still add information after both are present?

## Chronology and null controls

- 1,000 deterministic within-cell circular shifts of the grandchild/connection/history block on holdouts.
- Reverse-history `R_AB` mapped back to forward rows as a descriptive anti-causal null.
- Local window sensitivity at 4, 8, and 16 points.
- Simple clocks—discharge index, elapsed days, and cumulative energy throughput—remain explicit competitors.

## Scoring

- Primary: holdout MAE for `parent_loss_next5` pooled across eligible rows.
- Secondary: per-cell MAE, RMSE, out-of-sample R-squared, sign accuracy, and error around the EOL window.
- Report both physical units and relative improvement over the state/clock baseline.
- Physical-cell count and row count are always reported separately.

## Claim boundaries

- A predictive gain supports localization of information, not a new law of time.
- Mediation-compatible ordering is not proof of causation.
- The battery is a scale-specific test bed for the proposed ARA relation, not proof that rocks, organisms, and batteries share identical mechanisms.
- Failure of a threshold gate does not erase visible geometry; gates are reported after the data shape and exact relational address.
