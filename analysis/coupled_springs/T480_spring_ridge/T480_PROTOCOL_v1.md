# T480 · Can one turn locate a neighbour's handover and the spring's ridge?

14 December 2026, Brisbane · Local plan before calculating the new settings. No external registration.

Dylan asked whether the handover geometry might hint at the ridge. The [eight-turn inspection](<../../../6.1 Terra/ARA_WHEN_THE_NEXT_HALF_UNLOADS_2026-12-14.md>) found six visible pairs. After a coil reached its peak axial speed, the next coil's first half reached 1% of its initial elastic energy 0.003 to 0.096 ms later. The last pair had no complete observation. We saw that case before choosing this test. It is a positive check, excluded from all new scores.

## Observation card

- **Who** — The spring, whole turn i and the first half of turn i + 1, counting from the moving end. Keep every adjacent pair, including the one next to the clamp.
- **What** — Check the timing of near-empty storage, whether the mover is in active force balance then, and whether a local exchange of release rates locates a storage ridge.
- **When** — From release at rest through the first whole elastic trough, as in T479. Time units for comparisons come from geometry and static compliance before release.
- **Where** — Stay on the spring storage cut 2U(t)/U(0), ridge 1. Also report this same fraction for a named region using its own initial energy. Separately measure opposing forces, identified as forces. Do not substitute a local balance for a whole ridge.
- **Why** — [A7 to A9](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L199) distinguish roles, the selected scale and endpoints. A local speed maximum implies zero mean axial acceleration in this model. That does not guarantee that an independently chosen neighbouring event identifies the same time, or that the whole is halfway through unloading.
- **How** — Reuse the unchanged [wire model](../T479_coil_grandchild/REPRODUCE.md). Measure events without looking for times closest to 1 or closest to each other. Record missing events, direction and error.

These are Terra's operational readings of Dylan's question. The coil and half-coil subdivision and the storage cut come from the preceding discussion. None of the numerical tolerances is an ARA axiom.

## Fresh settings and clock

Use N = 4, 6, 8, 10, 12 turns so that a physical join lies at the exact midpoint. Each has pitch 12 or 18 mm, and a guided end mass of 0%, 5%, 15% or 50% of wire mass. These 40 geometries and loads exclude the 15 mm source and all T479 grid settings. The 10 at 5% are the replication group. The 30 with changed loads measure transfer. Keep preparation s = 0.10, then s = 0.30 as a separate stress check using the same geometries.

Define τ = √(C m_wire)/N, where C is static tip compliance and m_wire excludes the end mass. This is the time scale √(mass/stiffness) for a uniform series model with mass m_wire/N and stiffness N/C per turn. Use it as a reference clock. No observed transit or future trough sets the tolerance. Use a tenth of τ on either side for coincidence. This is slightly wider than the source's 0.10 ms for a typical turn.

## A · Timing and useful notice

1. Let V_i be the time of the greatest absolute mean axial velocity of whole turn i on the release. Integrate the signed velocity over its wire, then take the magnitude. A maximum at the end of the record while still rising gives no interior peak. H_i is the first downward 1% elastic crossing of the first half of turn i + 1. Keep the signed delay (H_i − V_i)/τ. A near-empty threshold is a proxy for a pole.
2. A coincidence requires both events and absolute delay ≤ 0.10 τ. Count absent events as misses in the full denominator. Show the paired denominator too. Score each spring by the proportion of its N − 1 pairs hitting. Require ≥75% within a spring, then ≥75% of springs in the indicated group. This means 8 of 10 in the replication group and 23 of 30 under changed loading. Report both groups even if one fails. No claim of independent samples from adjacent coils.
3. Check sensitivity to the second half of the same following coil, the moving coil's own first half, its midpoint velocity instead of its mean, and following first-half thresholds 5% and 0.1%. Report these without replacing the chosen timing. Also read the following half's actual retained fraction at V_i.
4. A maximum selected from a completed record is retrospective. Test an online alert separately. Sample every 0.01 τ from time zero. At the first sample confirming a decline after a rise of absolute mean velocity with preceding speed ≥ 0.5 × (0.10 mm)/(Nτ), issue one alert. It succeeds only if the neighbouring 1% crossing is still ahead and within 0.10 τ of the alert. Include late, absent and early alerts. Compare with a travelling-wave clock that predicts H_i one τ after the moving coil's own first half reaches 1%. Issue at that own crossing, require a future target and absolute timing error ≤ 0.10 τ. These rules have different lead times. Report them and use the same spring thresholds. Call the alert useful for advance warning only if it also beats the travelling clock on the full group.

## B · A local force balance and two storage scales

At H_i read the two external axial forces L and R on the wire of coil i, with the boundary node inertia split between adjoining elements. Call this an active balance only if they oppose each other, each exceeds 1% of the static reference force F₀ = 0.10 mm/C in magnitude, and |L + R|/(|L| + |R|) ≤ 0.10. Check the absolute net force relative to F₀ as well. A pair of vanishing forces is insufficient. Compare to V_i as a mechanical check only. Verify L + R against the time derivative of coil momentum.

At H_i read the following full turn's x and that of the two adjacent turns together. Record how often either is in 1 ± 0.10. At the central pair i = N/2 also read the whole x at H_i and V_i. Apply the same ≥75% rule to each named ridge separately. Where a local energy exceeds its initial value, retain the unbounded local reading. There is no change to the whole's clock or energy normalisation.

## C · Can two central turns locate the whole's ridge?

A second candidate is the point when one turn takes the lead from another in releasing stored energy. It is motivated by the equal-rate idea in [H4](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L1030). The rates here come from two whole turns. This is a new test on the storage cut, distinct from the H4 cumulative coordinate.

Let r_i = −dU_i/dt. Take a sign-changing crossing from r_i > r_(i+1) to r_i < r_(i+1), with both above 10⁻⁷ Uwhole(0) ωref. For each pair use the strongest such crossing by common positive rate, earliest on an exact tie. Also retain the first qualifying crossing. Neither is selected by proximity to the ridge. At this exchange measure x of the pair and the whole. A rate crossing alone cannot tell which way power flows through the join.

For the **central pair** predict that the strongest crossing occurs when the whole reads 1 ± 0.10. Require at least 30 of the 40 settings and give each load separately. Record errors in x and in units of τ relative to the first actual downward crossing of x = 1. As elementary clocks use Nτ/2 and half the elapsed time to the first trough. The latter is retrospective. Compare absolute errors on common records. To claim a timing improvement require lower mean absolute error in time than both clocks. Count every absent prediction in the full denominator. Report pair storage at the exchange independently from whole storage. Retain all other joins without using them to pick a better location.

## Verification

Write the input-only plan and checksums first. Use T479 resolutions 48 and 96 elements per turn, with 96 as the full result table. Check the source against its existing values. Require relative energy and axial force accounting residuals < 10⁻⁵. Investigate changes of event availability, pass status or movement > 0.02 τ in primary timing or > 0.005 in the central whole reading. Refine affected settings to 192 elements when needed. Mark unsettled conclusions. Keep alternate loading and smoothing results separate. No laboratory measurement, statistical significance claim, score replacement, fitting or public claim update.
