# T464 frozen protocol — historical relation carryover through a child handover

Frozen before constructing T464 outcomes. T463 outputs and source architecture were inspected only to define available fields, continuous-pair eligibility, and non-leaking controls.

## Question

Does the historical geometry accumulated during natural child cycle k carry useful information through its observed division handover into the immediately adjacent child cycle k+1, beyond the current cycle's ordinary duration, size, growth and parent maturity?

## Relational address

- **Parent identity:** one continuously tracked *E. coli* cell lifespan.
- **Donor child:** one complete natural division cycle k.
- **Handover:** the exact single-division marker shared by the end of k and the start boundary of k+1.
- **Receiver child:** the immediately adjacent natural division cycle k+1.
- **Current resolved state D_k:** direct net displacement from the donor cycle's start in the development-scaled movement–connection plane.
- **Historical travelled amount S_k:** the donor's accumulated ordered path length in that plane.
- **Historical excess E_k:** S_k - D_k, the additional travelled route not represented by the donor's resolved endpoint.
- **Historical orientation A_k:** signed area of the chronological donor path relative to its start.
- **Tortuosity T_k:** S_k / D_k, with 1 denoting a direct path.

The candidate is historical relational carryover, not a claim that E, A or T is Time. A downstream association may still arise from a stable unmeasured cell property.

## Exact continuous-pair eligibility

T463-eligible cycles are sorted inside each cell. A k→k+1 pair is eligible only when:

1. cycle order is consecutive;
2. donor `end_marker` equals receiver `start_marker` exactly;
3. both cycles retain all T463 length/positivity/state requirements;
4. the receiver contains observations at +4 and +12 minutes for the first observed eight-minute growth outcome;
5. no excluded, multi-division, missing-length or short cycle lies between them.

The exact boundary equality is mandatory. Consecutive row order alone is insufficient.

## Development-only scales

T463's development-frozen movement, connection, arc and net scales are reused without refitting:

- tau_* = 24 minutes;
- g_* = 0.5962973546 net log growth;
- s_* = 1.565493793 accumulated plane distance;
- d_* = 1.428145600 direct net displacement.

For each donor:

\[
S_k=\frac{s_*}{2}R_{CM,k}^{end},
\qquad
D_k=\frac{d_*}{2}X_{net,k}^{end},
\qquad
E_k=S_k-D_k.
\]

The development median positive E fixes `E_scaled = E/E_*`. The development median absolute signed area fixes `A_scaled=A/A_*`. Tested holdouts and receiver outcomes never set a scale.

## Frozen outcomes

### Primary outcome

- receiver historical excess `E_scaled_(k+1)`.

### Secondary outcomes

- receiver signed orientation `A_scaled_(k+1)`;
- receiver duration in minutes;
- receiver net log growth;
- receiver log growth across its first observed eight-minute interval (+4 to +12 minutes after the boundary);
- immediate handover reset `log(L_receiver,start / L_donor,end)`;
- receiver ridge phase and tortuosity, descriptively.

## Frozen models

Every model is fitted on Development Cell 1 only and applied unchanged to:

1. untouched Holdout Cell 1;
2. Lineage transfer Cell 2;
3. Lineage transfer Cell 3.

The baseline contains donor duration, log start length, log end length, net log growth and parent phase. Four fixed linear ridge models (lambda=1 after development standardisation) are compared:

1. **State baseline** — ordinary donor state only.
2. **Baseline + excess** — adds E_scaled.
3. **Baseline + orientation** — adds A_scaled.
4. **Baseline + historical pair** — adds E_scaled and A_scaled.

Tortuosity is withheld from the primary model because it algebraically reuses S and D; it remains a descriptive and sensitivity feature.

Metrics are MAE and out-of-sample R². The tested receiver never contributes to its model or feature scaling.

## Direct sequential test

To distinguish immediate carryover from stable parent differences:

1. residualise current and next excess using the frozen baseline;
2. centre residuals within each parent cell;
3. compute the pooled Spearman correlation for true adjacent k→k+1 pairs;
4. compare it with 2,000 within-cell receiver-order permutations.

Lag-1, lag-2 and lag-3 within-cell centred correlations are displayed. All intermediate handovers must be exact and continuous.

## Handover windows

The report must show observed data from -20 to +20 minutes around the shared division marker:

- log length relative to the donor's handover length;
- accumulated historical excess, using the donor history before zero and the receiver's newly accumulated history after zero;
- cumulative signed area before and after zero;
- sample count at every offset.

Windows are stratified by development-frozen donor-excess terciles. The event at time zero and the four-minute post-handover sampling gap must be explicitly labelled. These visuals precede model scores.

## Required nulls and robustness

- 2,000 within-cell receiver-order permutations for adjacent residual excess;
- 2,000 folder-cluster bootstraps for holdout model-gain intervals;
- lag-1/2/3 decay using only continuous sequences;
- raw T463 length path as primary, plus development-frozen 1st/99th percentile predictor winsorisation and a tortuosity-for-excess model sensitivity;
- model comparison against a donor-state baseline;
- explicit boundary audit and pair loss by reason;
- descriptive high/middle/low historical-excess handover windows;
- negative-control receiver immediate reset, which occurs at the handover before the next path can accumulate.

## Frozen gates

Gates keep the claim honest but remain subordinate to the displayed handover geometry.

1. In untouched Cell 1, baseline + historical pair improves primary next-excess MAE by at least 2% and does not reduce R².
2. Untouched Cell 1 adjacent within-parent residual excess lies outside the central 95% of its receiver-order null.
3. The observed lag-1 excess association is larger in absolute magnitude than both lag 2 and lag 3 in untouched Cell 1.
4. Adding orientation improves untouched prediction of next signed area by at least 2% MAE without lower R².
5. The historical pair improves at least one non-history receiver outcome—duration, net growth or early eight-minute growth—by at least 2% MAE in untouched Cell 1.
6. The primary next-excess MAE improvement has the same positive direction in both CellNum 2 and CellNum 3 lineage transfers.

Interpretation ladder:

- **0–1 gates:** no recovered cross-handover historical carryover.
- **2–3 gates:** local or cohort-specific carryover candidate.
- **4–5 gates:** transferable within-source historical relation candidate.
- **6 gates:** strong within-source candidate requiring an independent medium.

## Claim boundary

Passing would show predictive information carried by pre-handover relational geometry into the immediately adjacent natural cycle after observed-state controls. It would not prove causation, biological memory mechanism, Time as a physical parent, universal ARA geometry, or evolutionary inheritance. The same-cell source cannot fully separate E/A from a hidden persistent physiological variable.
