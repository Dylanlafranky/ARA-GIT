# T462 frozen protocol — parent ridge versus repeated child handovers

## Test question

Does an independently constructed, connection-facing **parent cell-state ridge** occur at a reproducible phase of the repeated **child division cycle**, and is that phase specifically near a child handover rather than merely somewhere consistent inside the cycle?

This is a hierarchical event-phase test. It is not the T461 pointwise product test.

## Relational address

- **Medium:** single trapped yeast mother cells observed from first numeric G1 to the last numeric G1 before the omitted death image.
- **Parent identity:** the continuing observed mother-cell lifespan.
- **Connection-facing parent witness:** cell cross-sectional area. It is measured at each G1 observation and is available in every cohort.
- **Parent coordinate:** a development-frozen log-area-growth coordinate, `P_size`.
- **Parent ridge:** `P_size = 1` on its own 0–2 ARA display.
- **Child identity:** one division interval between consecutive G1 observations in the same cell.
- **Child Phase A:** traversal through that interval from its first boundary (`0`) to its next boundary (`2`).
- **Child handovers:** the observed G1 boundaries at child phase `0/2`.
- **Tested relation:** the phase of the child cycle at which the parent ridge is crossed.

The parent ridge is therefore a size-facing proxy for a parent-scale landmark. It is not labelled as Time itself, death, the published Senescence Entry Point, or a universal biological ridge.

## Who, what, when, where, why, and how

**Who.** All 225 usable published single-cell histories already parsed in T452: 94 development cells (experiments 7–8), 12 untouched same-platform holdout cells (experiment 9), and 119 external-platform cells (experiments 1–6).

**What.** Locate one parent state ridge without using division duration, total lifespan, or the location of a child handover as a fitting target; then measure its phase inside the child interval that brackets it.

**When.** From each cell's first observed G1 (`t=0`) to its last observed G1 before the omitted death image. The test is retrospective because the full observed history is available, but the ridge threshold itself is learned only from development cells.

**Where.** Microfluidic mother-cell traps at 30 °C, with source images acquired every 20 minutes. The numeric table contains G1 observations rather than a continuous within-cycle state record.

**Why.** T461 showed that a pointwise `A_i × B_j` term did not improve prediction. T462 tests the alternative ARA proposal that the relation is carried by cross-scale phase alignment through history: parent ridge versus child handover.

**How.** For cell `i`, let `S_ij` be area at G1 observation `j` and `S_i0` its first area. On development cells only, calculate

\[
L_i=\log(S_{i,\mathrm{last}}/S_{i0}),
\qquad
L_*=\operatorname{median}_{i\in\mathrm{development}} L_i.
\]

The transferred parent coordinate is

\[
P_{\mathrm{size},ij}=2\frac{\log(S_{ij}/S_{i0})}{L_*}.
\]

`P_size=0` is the cell's observed starting area; `P_size=2` is the development cohort's median terminal log-area growth. Values may lie outside 0–2 and are not clipped for calculations.

The parent ridge time `t_r` is the first upward crossing of `P_size=1`, found by linear interpolation between consecutive G1 observations. This construction does not use interval duration as a predictor, although duration enters the interpolation's physical-time location.

If `t_j <= t_r <= t_{j+1}`, the local child phase is

\[
\phi_i=2\frac{t_r-t_j}{t_{j+1}-t_j},\qquad 0\leq\phi_i\leq 2.
\]

The distance to the nearest child handover is

\[
d_i=\min(\phi_i,2-\phi_i),\qquad 0\leq d_i\leq1.
\]

- `d=0`: exact child handover.
- `d=1`: midpoint of the child interval.
- `0<d<1`: distorted offset from the nearest handover.

The signed nearest-handover offset is `phi` when `phi<=1` and `phi-2` otherwise. Positive values mean the ridge occurred after the prior handover; negative values mean it occurred before the next handover.

## Frozen cohorts and eligibility

1. **Development:** experiments 7–8. Estimates `L_*` and displays discovery geometry.
2. **Untouched same-platform holdout:** experiment 9. No threshold, centring, scale, or null rule is refit.
3. **External cohort:** experiments 1–6. Uses the identical size rule and tests transfer across device/strain mixture.

All source cells remain in the audit denominator. A cell is eligible for the primary phase calculation only when it has a finite positive starting area and at least one observed upward crossing of `P_size=1`. Non-crossers and cells already above the ridge at the first observation are reported; they are not silently discarded.

## Frozen statistics

For each cohort:

1. **Handover distance:** median `d`.
2. **Handover-oriented score:** `H = mean(cos(pi*phi))`; `+1` is exact handover, `0` is no preferred handover direction, and `-1` is the child midpoint.
3. **Any-phase concentration:** `R = |mean(exp(i*pi*phi))|`; a high value means a consistent phase even if it is not at a handover.
4. **Mean phase:** circular mean of `phi` on the 0–2 cycle.
5. **Coverage:** eligible crossing cells divided by all cells.

## Frozen controls

Each confirmatory cohort uses 5,000 deterministic null replicates (`seed=462`).

1. **Within-cell time-offset null.** Add a random offset to each observed ridge time modulo that cell's observed time span, then recalculate its phase in the preserved child-cycle schedule. This keeps each cell's lifespan and uneven cycle spacing but breaks the ridge/handover relation.
2. **Cross-cell lifecycle-pairing null.** Retain each ridge's fractional observed age, pair it with a different cell's child-cycle schedule within the same cohort, and recalculate phase. This preserves cohort-level ridge-age and child-schedule distributions but breaks their within-cell pairing.
3. **Uniform phase reference.** Shown only as a transparent mathematical reference (`median d=0.5`, expected `H=0`), not as the sole control.

Empirical one-sided probabilities use `(extreme + 1)/(replicates + 1)`:

- lower tail for median `d`;
- upper tail for `H`;
- upper tail for `R`.

## Frozen interpretation ladder

- **Child-handover lock:** both holdout and external cohorts have time-offset-null `p<=0.05` for median `d` or `H`, and their circular mean phases are each within `0.25` ARA of phase `0/2`.
- **Stable distorted phase:** both holdout and external cohorts have `p<=0.05` for `R`, their mean phases differ by at most `0.25`, but the handover-lock condition is not met.
- **Cohort-specific geometry:** only one validation cohort meets either pattern.
- **No transferred phase lock:** neither transferred pattern survives.

These labels are secondary summaries. The full phase distributions, individual traces, coverage, and null envelopes remain primary evidence.

## Rpl13A sensitivity (not external confirmation)

Experiments 7–9 additionally receive a concentration-loss coordinate:

\[
P_{\mathrm{Rpl}}=2\frac{-\log(C/C_0)}{M_*},
\]

where `M_*` is the development median terminal concentration loss. Its ridge-phase analysis repeats the size method. Because experiments 1–6 have no Rpl13A measurements, this sensitivity cannot satisfy the external-transfer requirement.

## Fixed limitations

- Size and Rpl13A are sampled at child handover boundaries, not continuously inside each division cycle. Linear interpolation estimates the within-cycle crossing; it does not directly observe it.
- The parent coordinate is a connection-facing state proxy. A phase lock would support hierarchical geometry, not identify Time as an ontological field.
- The terminal numeric G1 is not exact physical death.
- The test does not predict a future ridge from a partial live history.
- The same observed interval contributes the two timestamps used to interpolate the ridge and to define child phase. The null controls reduce, but cannot remove, this sampling-architecture dependence.

## Required outputs

- source-quality and eligibility audit;
- frozen development anchor values;
- cell-level ridge crossings and child phases;
- cohort phase distributions and circular summaries;
- both null-control distributions and exact empirical probabilities;
- individual traces showing parent coordinate, ridge, child boundaries, and local phase;
- Rpl13A same-platform sensitivity;
- a technical report with labelled axes, units, plain-language relational address, result-first interpretation, limitations, and next test.
