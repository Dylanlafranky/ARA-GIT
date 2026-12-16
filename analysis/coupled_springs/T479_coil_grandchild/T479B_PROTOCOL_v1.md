# T479B · Power at the join between the two half-coils

14 December 2026 · Additional interpretation after T479's original grid, before calculating any power at a wire section. Keep [T479](T479_PROTOCOL_v1.md) and its full denominator unchanged. This is a proposed operational test of the exchange itself, motivated by [Rule 9](../../../ARA_decomposition_rules.md#L205). The investigator has already seen two broad hits from 42 designated half-turns, and no joint hit.

## What is being measured

- **Who** — Keep the parent, coil and both half-turns. The join is the cross-section of wire shared by those halves. Orient from the moving end towards the clamp.
- **What** — Instantaneous mechanical power across that section. Include both forces acting through translation and torques acting through rotation. Positive means power into the part on the moving-end side. Report the direction. A release rate of elastic energy within a region can differ because that very region can gain kinetic energy.
- **When** — First whole release as before. Choose the largest absolute crossing power over this interval, earliest on an exact tie. Include boundaries and identify them. This is an offline event location. A peak of flow and an endpoint of stored energy are distinct proposals.
- **Where** — Same designated turn floor(N/2) + 1, same join j = 2 floor(N/2) + 1 half-turns in from the moving end. Use the entire spring's 2U/U(0) exactly as before. Retain both halves and the coil at that moment.
- **Why** — Does 0.75 mark transfer even when the first half remains loaded? Can the new settings reproduce the old unloading pattern?
- **How** — Use T479's wire with 15 mm pitch, 4, 7, 8, 9, 10 or 12 turns, tip masses 0, 0.05 or 0.5 times wire mass, s = 0.10. This is an 18-case extension within the same model family. A modelling choice by Terra. No empirical replication or tuning. Score every case including absent or unstable peaks.

Use 48 then 96 elements per turn and the same grids of modes and times as T479. Split the interface's lumped mass by the adjacent elements' contributions. Compute power from the end action needed by the moving-end portion, including inertia at the cut. Compare with d/dt of the sum of elastic and kinetic energies of that entire portion. Require agreement to 10⁻⁵ in units of U(0) ωref. Check whole energy as before. Refine any shift in parent x > 0.005 or change of peak direction using 192 elements and report unresolved peaks. Resolve the largest sampled magnitude using bounded time optimisation between adjacent samples. A maximum at the final endpoint is an interval limit.

Use the same broad requirement, at least 75% within 0.75 ± 0.10. Report continuous errors to 0.75 and 2/φ², the number within ±0.005, the simultaneous coil ridge and the count of halves with ≤1% elastic energy remaining at the power peak. Also repeat T479's original 1% test as a separate check on these fresh settings. No substitution of the power peak into the original results.
