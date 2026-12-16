# T470 frozen protocol - directional DDRR pyramid and the coupled Time-facing trace

Frozen after source and methods audit but before constructing T470 diagnostic values or opening outcome trajectories.

## Question

Can a repeatedly stressed and intentionally recovered identity expose the directional pyramid proposed in the working Time theory?

1. Does an outward stress interval reduce independently measured Connection participation?
2. Does the following recovery interval restore structural Connection and/or functional information transfer?
3. Do the gross inward and outward flows contain more geometry than their net balance alone?
4. Does historical path excess remain distinct from the inferred Time complement?
5. Does the Connection-integrity layer transfer to an independent long-duration fuel-cell stack?

This test does **not** ask whether a fuel cell proves that Time is a physical parent. It tests whether the proposed measurement architecture can be instantiated without defining Time from lifespan, elapsed clock time or failure.

## Relational address

- **Parent identity P:** one physical 50 cm2 PEM fuel cell across the 20,000-cycle development record.
- **Natural child:** one 2,500-cycle voltage-stress interval followed by one intentional shutdown/recovery interval.
- **Child handover:** the source-defined boundary between the diagnostic immediately before shutdown and the diagnostic after restart plus one hour of conditioning.
- **Grandchild outward branches:** losses in catalyst-active-area proxy, inverse LF resistance, high-load voltage and polarization-shape coherence from the previous recovered state to the next pre-recovery state.
- **Grandchild inward branches:** gains in those same physical channels from pre-recovery to post-recovery.
- **Parent renewal state:** the combined Connection state after recovery.
- **Historical bridge:** ordered path excess through independently measured Connection coordinates.
- **Candidate Time-facing coordinate:** the complement `T_B = 2 - C_A`, calculated only after `C_A` has been measured. It is an inferred accounting coordinate, not an independently observed field.

## Source sequence

Primary complete children are fixed at 2,500, 5,000, 7,500, 10,000, 12,500, 15,000, 17,500 and 20,000 cycles. Filename suffixes are interpreted from the published schedule:

- no suffix: diagnostic before the recovery interval;
- `_a`: diagnostic after the first recovery interval;
- `_b`: diagnostic after the additional 91-hour (10,000) or six-week (15,000) recovery-only interval.

The `_b` observations are displayed and audited but excluded from the eight-child primary DDRR ledger.

## Raw physical diagnostics

All source units remain visible.

1. **Performance:** mean ascending/descending cell voltage interpolated at 10 A, 30 A and 80 A (0.2, 0.6 and 1.6 A cm-2).
2. **EIS structural/transport integrity:** LF real-axis intercept (maximum real impedance across the full sweep), HF intercept and LF-HF span.
3. **CV catalyst-active-area proxy:** final-cycle positive hysteresis area from 0.05 to 0.40 V, obtained by integrating the positive difference between ascending and descending current branches. This is labelled a proxy; it is not asserted to reproduce the authors' exact ECSA baseline correction.
4. **LSV crossover:** median current density from 0.35 to 0.45 V.
5. **Information coherence:** preservation of the complete polarization mapping, `1 - RMSE(V_state - V_BoL) / range(V_BoL)`, clipped to 0-1 after interpolation on a common current grid.

No ARA coordinate may replace the raw diagnostic plots.

## Connection coordinates

Each retention channel is a dimensionless fraction relative to beginning of life, clipped to `[0, 1.1]` only to prevent a single rebound from dominating the composite:

- `P = V80 / V80_BoL`;
- `E = CV_area / CV_area_BoL`;
- `Z = LF_R_BoL / LF_R`;
- `I = polarization_coherence`.

Connection integrity is `Q_C = geometric_mean(E, Z)` over available channels. The post-7,500-cycle state has EIS but no CV file and is explicitly marked as three-of-four-channel coverage.

The retained Connection allocation is

`C_A = 2 * geometric_mean(P, E, Z, I)`

over available channels. Its candidate relative Time complement is

`T_B = 2 - C_A`.

This maps loss relative to the cell's own beginning-of-life Connection state. It does not claim that beginning of life is universal `T_B = 0` or that the test reaches death/closure.

## Historical R_AB bridge

At ordered state n, use the vector `X_n = (P_n, Q_C,n, I_n)`:

`S_n = sum ||X_i - X_(i-1)||`

`D_n = ||X_n - X_0||`

`R_AB_hist,n = S_n - D_n`.

A local four-state version uses the same path-minus-displacement calculation on the latest four states. R_AB is a historical relation trace. It is not inserted into `C_A` and does not define `T_B`.

## Directional DDRR ledger

For each component fraction x in a primary child:

- previous recovered state: `x_prev`;
- pre-recovery state after stress: `x_pre`;
- post-recovery state: `x_post`;
- gross stress loss: `L = max(x_prev - x_pre, 0)`;
- support during recovery: `S = max(x_post - x_pre, 0)`;
- reversible degradation: `D = min(L, S)`;
- persistent damage: `M = max(x_prev - x_post, 0)`;
- excess support beyond the previous recovered state: `X = max(x_post - x_prev, 0)`.

Structural channels are E and Z. Functional/information channels are P and I.

- `Repair = 0.5 * mean(structural support)`;
- `Replenishment = 0.5 * mean(functional support)`;
- `Degradation = mean(reversible degradation across available channels)`;
- `Damage = mean(persistent damage across available channels)`;
- `J_in = Repair + Replenishment`;
- `J_out = Degradation + Damage`;
- `B_RRDD = J_in - J_out`.

All four gross flows remain visible. A quiet low-flow balance and a high-turnover balance are not treated as equivalent.

## Chronology and controls

1. Reverse the ordered state history: final path amount and final path excess must be invariant; displayed orientation must reverse where an oriented plane is used.
2. Enumerate all 8! primary-child orderings for the signed area of the `(J_out, J_in)` trajectory. Report the observed two-sided empirical rank without converting it into a universal gate.
3. Enumerate receiver-order permutations for the association between current `B_RRDD` and the next child's change in recovered `C_A`. With only seven adjacent pairs, treat this as descriptive.
4. Recompute the development geometry excluding the incomplete post-7,500-cycle CV state.
5. Keep intervention type and soak duration visible; do not attribute chronological change to Time when shutdown procedure also changed.
6. Transfer only the EIS-derived Connection-integrity coordinate to the independent stack. No transfer claim is allowed for Repair, Replenishment or inferred `T_B`.

## Evidence ladder (not pass/fail gates)

- **Measurement recovery:** inward and outward arrows are visible in raw physical diagnostics.
- **Pyramid recovery:** structural and functional channels support a coherent directional ledger while retaining important disagreements.
- **Historical coupling:** R_AB changes around the repeated handovers but remains algebraically independent of the complement.
- **Chronological evidence:** observed ordering differs materially from order-preserving null expectations after intervention labels are considered.
- **Partial transfer:** inverse-resistance Connection retention declines or reorganizes in chronological order in the independent stack.

The report must preserve a negative or mixed result at any rung. No overall `PASS/FAIL` title is used.

## Claim boundary

At most, T470 can show that a four-diagnostic physical identity exposes the proposed directional maintenance/loss pyramid and a distinct historical trace, and that part of the Connection layer recurs in another fuel-cell experiment. It cannot establish a universal Time equation, prove cosmological Space/Time phase roles, identify death, or distinguish ageing from intervention confounding with one development cell.

