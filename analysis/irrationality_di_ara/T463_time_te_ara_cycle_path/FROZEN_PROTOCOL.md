# T463 frozen protocol — Time Te-ARA as an ordered within-cycle R_AB path

Frozen before opening T463 outcomes. Source capability and earlier-test lineage were inspected first so this test would not silently repeat T452, T454, T461, or T462.

## Question

Does an ordered relation path accumulated across one complete natural child cycle provide a transferable Time-facing Te-ARA coordinate beyond ordinary elapsed time or state growth alone?

## Relational address

- **Parent identity:** one continuously tracked *E. coli* old-pole cell lifespan.
- **Parent scale:** the ordered sequence of natural division cycles from the first usable post-division state to the last observed division before annotated death.
- **Child identity:** one complete interval from the frame immediately after one division marker to the next single-division marker.
- **Child handover:** the annotated division marker ending that interval.
- **Connection-facing child C:** signed log-length displacement from the observed post-division length.
- **Movement-facing child M:** elapsed clock traversal in fixed four-minute source intervals.
- **Candidate relation R_CM:** the accumulated path through the development-scaled (M,C) plane.
- **Candidate Time Te-ARA:** R_CM shown on 0–2 using a development-only typical completed-cycle path. R_CM=1 is the candidate ridge and R_CM=2 is the candidate closure.

The candidate is not declared to be Time. It must add transferable information beyond clock-only, length-only, additive, and endpoint-displacement controls.

## Why this is not a repeat

| Earlier test | Earlier construction | T463 departure |
|---|---|---|
| T452 | completed-lifespan generation progress versus clock progress | one natural division child; no tested-cycle endpoint normalization |
| T454 | R_AB = clock progress − generation progress in a remaining-path ledger | accumulated two-coordinate path rather than a scalar endpoint difference |
| T461 | fitted pointwise state×change interactions | parameter-free path geometry plus matched simple controls |
| T462 | parent size ridge interpolated between G1 boundaries | directly sampled length history inside every child cycle |

## Source and medium change

The source is the published Dryad dataset for *Two stochastic processes shape diverse senescence patterns in a single-cell organism* (doi:10.5061/dryad.m5576kb). `leng3.1.csv` records cell length and `div2.1.csv` records division counts at 1,195 possible four-minute intervals.

This changes the measured identity from yeast mother-cell G1 observations to bacterial old-pole cell length/division histories. It remains a biological lifecycle cut, but the organism, cell geometry, inheritance architecture, and sampling cadence differ. Any transfer claim is restricted to the declared bacterial lineages in this source.

## Cohorts frozen before outcomes

1. **Development:** CellNum 1 rows whose integer Folder is not divisible by 5.
2. **Untouched same-lineage holdout:** CellNum 1 rows whose integer Folder is divisible by 5.
3. **First lineage transfer:** all eligible CellNum 2 rows.
4. **Second lineage transfer:** all eligible CellNum 3 rows.

Development fixes every scale, threshold, logistic calibration, and reference curve. Holdout and lineage-transfer rows are never used to refit them. Folder-level grouping is retained for bootstrap and split checks.

## Eligible natural child cycles

A cycle runs from the frame immediately after a division marker with value exactly 1 to the next division marker with value exactly 1.

It is eligible when:

- all intervening length values are finite and positive;
- it contains at least four sampled states, hence at least three four-minute increments;
- neither boundary is a multi-division marker;
- the parent cell has at least five eligible cycles for parent-scale summaries.

Multi-division markers remain in the audit denominator but do not define primary cycles. No length gaps are interpolated in the primary analysis.

## Development-only scales

For development cycle k with step index i:

\[
\Delta m_{ki}=\frac{4\ \mathrm{min}}{\tau_*},
\qquad
\Delta c_{ki}=\frac{\log L_{ki}-\log L_{k,i-1}}{g_*},
\]

where tau_* is the development median complete-cycle duration and g_* is the development median complete-cycle net log growth.

The cumulative ordered path amount is

\[
s_k(j)=\sum_{i=1}^{j}\sqrt{\Delta m_{ki}^2+\Delta c_{ki}^2}.
\]

Let s_* be the development median final s_k. The candidate coordinate is

\[
R_{CM,k}(j)=2\frac{s_k(j)}{s_*}.
\]

The tested cycle's final duration, final length, total path, division time, and death time are not used to construct R_CM.

## Mandatory comparison coordinates

All use development-only scales and the tested cycle's observed start state:

1. **Clock only:** X_M = 2 elapsed_minutes / tau_*.
2. **Length only:** X_C = 2 log(L/L_birth) / g_*.
3. **Additive L1:** cumulative |delta m|+|delta c|, normalized by its development median endpoint.
4. **Net displacement:** Euclidean distance from the cycle start in the (M,C) plane, normalized by its development median endpoint.
5. **Ordered path R_CM:** cumulative Euclidean step length, normalized as above.

The additive and net controls separate “a relation exists” from the specific claim that the traversed ordered path matters.

## Orientation and distortion

Path amount is intentionally invariant to reversal. Chronological direction is therefore carried separately by the signed area of the path relative to its start:

\[
A_k=\frac12\sum_i(m_i c_{i+1}-m_{i+1}c_i).
\]

The reversed path must have equal path amount and opposite signed area to numerical tolerance. Tortuosity is final path amount divided by final net displacement. Within-cycle growth-increment shuffles preserve duration, total growth and the increment distribution while breaking curvature ordering.

## Primary evaluations

1. **Closure calibration:** absolute error |X_end−2| at the true division marker.
2. **Candidate ridge:** physical child phase at the first upward R_CM=1 crossing, where physical child phase is 2 × elapsed/observed cycle duration and is used only for retrospective evaluation.
3. **Prospective event score:** a one-feature development-fitted logistic model predicts whether division occurs within the next two source frames (eight minutes) from each coordinate separately. Evaluation uses AUROC and Brier score on untouched cohorts.
4. **Ordered curvature:** observed signed-area distribution versus 2,000 within-cycle growth-increment shuffles.
5. **Parent-scale modulation:** cycle endpoint, ridge phase, signed area and tortuosity across population-normalized parent cycle index. These curves are descriptive unless a frozen gate below names them.

## Frozen gates

Gates keep the claim honest but do not replace the displayed geometry.

1. Holdout R_CM closure MAE is at least 5% lower than both clock-only and length-only MAE.
2. Holdout R_CM prospective Brier score is at least 2% lower than both clock-only and length-only Brier score, without lower AUROC than both.
3. R_CM improves closure MAE over both clock-only and length-only in each lineage-transfer cohort.
4. Median R_CM ridge phase differs by no more than 0.15 child ARA between development and holdout and by no more than 0.25 in each lineage transfer.
5. Holdout signed-area magnitude is outside the central 95% of the within-cycle shuffle null, while explicit reversal preserves path amount and flips area sign.
6. The primary parent-scale feature, completed-cycle R_CM endpoint, has the same early-to-late direction in development, holdout, CellNum 2, and CellNum 3 and exceeds its cycle-order shuffle limit in the holdout. Ridge phase, signed area, and tortuosity remain descriptive secondary curves.

Interpretation ladder:

- **0–1 gates:** no recovered Time-facing relation.
- **2–3 gates:** local within-cycle geometry only.
- **4–5 gates:** transferable candidate Time Te-ARA in this source.
- **6 gates:** strong within-source candidate requiring an independent experiment and medium.

## Required nulls and robustness

- 2,000 within-cycle growth-increment shuffles for signed area and ridge-order effects;
- 2,000 parent cycle-order shuffles for early-to-late parent modulation;
- folder-cluster bootstrap confidence intervals;
- raw-length primary analysis plus a fixed three-point median-length sensitivity;
- exclusion audit for multi-division markers, missing length, short cycles, and parents with fewer than five cycles;
- matched one-feature event models for every candidate coordinate;
- exact forward/reversal amount and signed-area checks.

## Claim boundary

Passing would show that a development-frozen ordered state/movement path is a more transferable within-cycle clock than its component coordinates in this bacterial source. It would not prove that R_CM is Time, that the 0–2 geometry is universal, that death is predicted, or that the result transfers to yeast, animals, light clocks, gravity, or spacetime.
