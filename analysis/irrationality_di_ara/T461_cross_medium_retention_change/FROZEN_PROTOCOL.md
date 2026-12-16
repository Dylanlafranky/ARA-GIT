# T461 frozen protocol — cross-medium retention–change relation

Frozen on 2026-08-30 before any T461 model was run or T461 result was viewed.
The source datasets and their earlier T453, T457 and T459 results are already known; therefore this is a **prospective re-analysis of the yeast holdout/external cells**, an **exact calibration check**, and a **post-audit exploratory quasar re-analysis**. It is not a new blind discovery test across all three media.

## Question

Does the candidate parent identity called **Time-as-retained-relation** transfer as a *measurement rule* across unlike children?

The proposed ARA identity is:

\[
P_T \equiv R_{AB},
\]

where (A) is the observed state/connection-facing coordinate, (B) is local change/movement, and (R_{AB}) is the relation that allows the same identity to be followed across successive slices.

This test does **not** ask whether yeast, lensed quasars and a light clock have the same raw waveform. It asks whether an explicit state–change relation contains information that neither child alone, nor their merely additive union, contains.

## Identity and medium warning

The medium changes three times and must be stated in every interpretation:

| Medium | Parent candidate | Child (A) | Child (B) | Independently evaluated target | Status |
|---|---|---|---|---|---|
| Light-clock calibration | Lorentz/proper-time relation | spatial displacement ratio | elapsed/tick traversal ratio | exact third-view reconstruction | constructed, zero empirical observations |
| Yeast lifespan | retained cell identity across prefixes | prefix state position | local interval change | future remaining divisions and hours | real, prospective evaluation |
| Lensed-quasar timing | common source chronology retained across lensed branches | branch correlation/coherence | residual disagreement/dispersion | published delay landmark and previously held-out seasons | real, but T461 rule is post-audit exploratory |

No raw units or raw ARA coordinates will be pooled between media. Only within-medium model or selector differences may be compared.

## Included sources

### Exact calibration: T457

- `T457_RESULT.json`
- `T457_DYNAMIC_EVENTS.csv`
- `T457_CONTROL_METRICS.csv`

T457 is retained only to confirm that a genuinely known parent relation can be recovered from its children. It receives zero weight as empirical replication.

### Prospective empirical test: T453 yeast

- `T453_PREFIX_STATES.csv`
- 217 usable cells: development 86, untouched holdout 12, external experiments 119.
- Every predictor is calculated from an observed prefix. Completed lifespan information is used only as the target.

Frozen feature families:

1. **State/connection-facing child (A)**
   - `x_generation`
   - `x_clock`
2. **Local-change/movement child (B)**
   - `local_interval_ara`
   - `interval_trend`
   - `clock_excess`
3. **Additive (A+B)**
   - union of the five fields above
4. **Relation (R_{AB})**
   - the additive fields plus `ara_phase_product = (x_generation-1)(x_clock-1)`

`ara_phase_gap` and `ara_phase_sum` are excluded because they are linear combinations of the two state coordinates; including them would change ridge shrinkage without adding independent relational information.

Frozen estimator:

- weighted ridge regression, alpha (=1);
- development cells only fit the model and standardisation;
- each cell has equal total training weight regardless of prefix count;
- negative predictions are clipped to zero, matching T453;
- outcomes: `remaining_divisions` and `remaining_hours`;
- evaluation: holdout and external splits separately;
- primary error: mean of each cell's prefix-level MAE;
- uncertainty: 2,000 whole-cell bootstrap resamples, seed 461.

Primary empirical comparison: (R_{AB}) versus additive (A+B). Comparisons with either child alone are secondary.

### Exploratory empirical bridge: T459 lensed quasars

- `T459_LAG_SCANS.csv`
- original VizieR light curves loaded by the frozen T459 parser;
- original development/last-three-seasons split remains unchanged.

For each non-reference branch, candidate lags must have finite correlation and dispersion and at least

\[
\max(20,\,0.8\times\text{branch maximum matched observations}).
\]

Three selectors are frozen:

1. **Change/disagreement only:** minimum development residual dispersion.
2. **Connection/coherence only:** maximum development correlation.
3. **Joint relation:** minimise the worse of two within-branch percentile ranks:

\[
L_R=\max\left(r_{\mathrm{dispersion}}, r_{1-\mathrm{correlation}}\right).
\]

Ties are resolved by more matched observations, then lower dispersion, then smaller absolute lag.

Selected lags are evaluated against the published delay and on the unchanged T459 holdout seasons. Because T459 outcomes were already inspected, these results are exploratory and cannot be called a fresh holdout confirmation.

The Pearson and Spearman association between dispersion and correlation will be reported for every branch. If they are nearly deterministic transforms, the two quantities are not accepted as independent Information³ children.

## Excluded source

T450 fly pose is shown in the evidence audit but excluded from analysis because it has no uninterrupted birth-to-death record, only two holdout flies, and its previously frozen scale failed to transfer to either holdout fly. It cannot be used to rescue or refute the parent-Time claim.

## Frozen gates and interpretation

Gates are guardrails, not substitutes for reading the shapes.

1. **Y1 — added relation:** (R_{AB}) has lower cell-mean MAE than additive (A+B) for both yeast outcomes on holdout.
2. **Y2 — external direction:** (R_{AB}) has lower cell-mean MAE than additive (A+B) for both outcomes on external experiments.
3. **Y3 — uncertainty:** at least three of the four yeast split/outcome comparisons have bootstrap probability (P(\text{gain}>0)\ge0.95).
4. **Q1 — timing bridge:** the quasar joint selector has no worse median absolute published-delay error than both single selectors.
5. **Q2 — future bridge:** the quasar joint selector has no worse median holdout improvement than both single selectors.
6. **I1 — independence warning:** at least half of quasar branches have 
   
   \[
   |\rho_{\mathrm{Spearman}}(\mathrm{dispersion},\mathrm{correlation})|<0.95.
   \]
   
   Failure means the apparent two-child lock is mostly one measurement viewed twice.

Interpretation ladder:

- **Strongly promising:** Y1–Y3 pass and the quasar bridge improves without failing I1.
- **Medium-specific relation:** yeast relation gain is supported but quasar adds no independent information.
- **Constructed/additive only:** relation does not beat additive in yeast; exact light-clock closure cannot rescue it.
- **No universal Time claim:** regardless of gates, T461 cannot establish Time as a physical parent without a future independent medium and a pre-registered external replication.

## Claim boundary

T461 may support or weaken this operational statement:

> A retained identity can sometimes be predicted more accurately when state and change are represented through an explicit relation rather than treated as separate measurements.

T461 cannot prove that Time is (R_{AB}), that ARA is a physical law, that the 0–2 display is a universal energy scale, or that unrelated physical media share one literal waveform.

