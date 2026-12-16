# T482 · Does the initial distribution inside each half matter?

14 December 2026, Brisbane · Written before computing either release. Local record, no external timestamp.

## Six questions

- **Who** — The eight-turn spring in [T481B](../T481B_static_feasibility/README.md), 11 mm pitch, guided end with an attached mass equal to 10% of this wire’s mass as in the T481 example. The far end remains clamped.
- **What** — The whole’s elastic storage x = 2U(t)/U(0) at the strongest positive transfer of the release-rate lead from turn 4 to turn 5. Start at x = 2. Half storage means x = 1. Higher x means earlier on the first falling branch. Also record clock times.
- **When** — Release from rest at the original 0.10 mm extension. Remove both temporary axial holds and the end restraint together, or the end restraint alone for the other preparations. No damping or smoothing of the initial deformation.
- **Where** — The two halves are the children. Four successive two-turn sections are the grandchildren on this spatial cut. This tests internal distribution, separate from a reproductive Time child or the creation of new bonds.
- **Why** — Check whether matching the two half totals fixes the event and whether a quarter-based prediction helps. The previous [handover rule](../T481_ridge_gradient/T481_PROTOCOL_v1.md) remains the reference.
- **How** — Compare the uniform wire held 5 µm each way at turns 2 and 6 (primary), then thin outer versus thin inner quarters (transfer within the model). Keep the uniformly pulled wire as reference. The two comparisons share the same model and dimensions. They are not statistical replicates.

## Forecasts before outcome

Q1 through Q4 are the starting quarter energy shares from the archived static calculation, counting from the moving end. For each pair use Δ = x(inner-rich) − x(outer-rich). The halves predict x = 2(Q3+Q4) and Δ = 0 to rounding. The split must agree within 0.0001 of total energy between preparations. Require a relative difference in total energy below 0.0001 in the held pair and below 0.002 for the thin-wire pair.

Terra’s proposed geometric estimate adds the displacement of the moving half’s energy centre along the parent’s diameter. On the interval 0–1 the two quarter centres are 0.25 and 0.75. Their weighted mean minus 0.5 is 0.25(Q2−Q1)/(Q1+Q2). Add it to the halves prediction. The moving end gives the direction. The intuition is that concentrating storage farther along the releasing half can leave more still stored when the two central turns trade the lead. Using unit gain and this sign is my hypothesis, motivated by T481. It is not implied by symmetry or an ARA axiom. A reduced axial chain with the same quarter thicknesses, load fraction and temporary displacements is a separate mechanical comparison.

A difference of at least 0.01 in absolute Δ counts as resolved if both events are numerically stable. Score sign, Δ within 0.05, and absolute x error separately. For a transferable result require a resolved positive Δ and size within tolerance in both pairs. Compare absolute shift errors with the zero-shift and chain estimates. Do not infer a universal rule from these two contrasts.

## Verification

Use the T479 linear beam elements with local diameter scaling of axial and bending/twisting stiffness and of mass and rotational inertia. Project the actual static displacement onto vibration modes without a taper. Report retained energy, projected quarter shares and peak energy accounting error. Check 48 and 96 elements per turn with 128 and 256 modes respectively, then 192 with 384 modes for sensitivity. Use the first whole energy minimum after release. At a join require both rates above 10⁻⁷ U(0)ωref and a change of lead towards the fixed side. Save all eligible crossings and the first as well as the strongest. Root finding uses the analytic time evolution. Double the temporal sampling for the final check.

Primary values use 96 elements per turn. Require retained static energy ≥99.5%, projected half-energy shares within 0.002 of the static values, energy accounting error below 0.00001 and agreement between the 96 and 192 central x and paired Δ within 0.005. Flag any changes of winner or resolution. If raw rates are sensitive to abrupt removal of point forces, also report a separate 0.10 ms centred average loss rate, with a complete window required. It cannot replace an unstable primary result. Record unobserved events. In a separate 1D chain check 32 and 64 links per turn using all its modes. These are numerical comparisons, not laboratory releases.
