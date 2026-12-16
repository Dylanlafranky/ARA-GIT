# T481 · Can a spring's initial energy split predict where its coils trade the lead?

14 December 2026, Brisbane · Local plan before the new releases. No external timestamp.

Dylan asked whether the original exchanges came just before and after the ridge and whether the relationship weakens as we move away. He agreed to test whether we can predict the displacement. [T480](../T480_spring_ridge/README.md) already revealed a higher storage reading at the strongest central exchange in all 40 comparisons of s = 0.30 with 0.10. In that original grid 15 close events were before the ridge and 17 after. The eight other central exchanges were earlier. The new study is motivated by these results.

## Observation card

- **Who** — The spring, adjacent whole turns and the two turns on opposite sides of the material midpoint. Start at the moving end. No half-turn threshold is used here.
- **What** — The whole reading at a local change of lead, the variation of this reading from one join to the next, and what two local readings say about the whole over time.
- **When** — Prepare from rest. Record forecasts before observing the new releases. Follow through the first trough in elastic energy. The event being predicted is selected from a completed trace.
- **Where** — Keep the [T478 cut](../T478_spring_handover/T478_CARD_v1.md). Whole x = 2U(t)/U(0), falling from 2. The reference ridge stays at 1. Earlier than the ridge means x > 1. Displacement d = x at the exchange minus 1. A change between preparations is a change in this displacement.
- **Why** — Separate three claims. Does the handover move in a consistent direction? Can the size of the change be estimated in advance? Can a local observer recover the whole better near the ridge than farther away?
- **How** — Use the same linear 3D beam model and the strongest positive exchange rule as T480. Keep other estimates and observed energy differences alongside the main prediction. This is a test of Terra's proposed implementation of the ARA geometry. The equations below are hypotheses about a release, beyond the ARA coordinate definition.

## Inputs and smoothing

Use 4, 6, 8, 10 or 12 turns, pitch 11 or 19 mm, end mass 2.5%, 10%, 25% or 40% of wire mass. These 40 new combinations each have s = 0.10, 0.15, 0.20, 0.25 and 0.30. Hold the end extension at 0.10 mm and launch from rest. T479 sets a mode's initial displacement proportional to its response to static axial force times exp[−(sω/ωref)²/2], then normalises the end displacement. Higher s reduces faster components more. It does not smooth the resulting data. Record initial energy per coil and total energy because equal tip extension need not give equal elastic energy. Share the same modal basis across preparations of a spring.

## A · Direction and size before release

For each join j between turns j and j+1, define the exchange by both positive elastic loss rates crossing from the earlier turn leading to the later one leading. Keep the largest common positive rate as in T480, along with the first eligible crossing. The central join j=N/2 is primary. Never choose an exchange by x or agreement with a forecast.

**Frozen geometric prediction.** In the [moving-front construction](../T479_coil_grandchild/README.md), the part behind the front has emptied and the part ahead still carries its initial energy. Replace equal amounts per turn with each prepared turn's actual starting amount. If A and B are the starting joules on the moving and clamped sides of the join, the whole reading predicted at that join is 2B/(A+B). At the middle, predicted displacement is (B−A)/(A+B). A and B are material regions. The two half energies are supplied by the model at time zero. This is a conditional simulation prediction with full initial energy information. It needs no future clock, target or fitted coefficient. No ARA axiom guarantees the premise about a sharp front.

Record forecasts of x and d for all preparations and the change Δ = x(0.30) − x(0.10) for each geometry. Also keep the 160 successive steps and all intermediate exchange readings. The historical directional prediction is Δ > 0. Its stronger version predicts strictly increasing x at every step. Use a 0.001 margin for a resolved positive or negative direction. Report small or missing changes separately. The endpoint result meets the directional criterion if at least 30 of 40 changes exceed the margin. Test strict stepwise order separately on the same 30-of-40 rule.

**Comparisons fixed before release**

1. A uniform moving front gives 2(1−j/N), or 1 at the middle and zero change between preparations.
2. For the central join, interpolate earlier T480 readings. Average the two historical pitches at each turn count, load and preparation. Interpolate in load using the two surrounding historical mass fractions, then linearly between s = 0.10 and 0.30. This comparison uses earlier labelled runs. It cannot see the new outputs.
3. A reduced one-dimensional mechanical simulation has the same mass ratio, turn count, dimensionless smoothing and endpoint conditions. Use a chain of 32 identical axial elements per turn with half wire-node mass at the tip plus the attached mass. Set wire mass and total static compliance to one. Use the original modal preparation and positive exchange rule. It omits helical geometry. Check 64 elements per turn as a numerical sensitivity. This gives a conventional benchmark with known physical inputs, not a separate physical experiment.

Score mean and median absolute errors for whole x, d and Δ. Errors of x and d are identical. Check the geometry's sign, and require absolute error in Δ ≤ 0.05 in ≥30 of 40 settings for a useful size prediction. Require smaller mean absolute error than all three comparisons on shared cases for an advantage, separately for x and Δ. An absent central exchange counts as a miss in all coverage tests. Treat all prepared widths of a geometry as related.

## B · Two meanings of a gradient

**From join to join.** At all interior joins report order, missing exchanges, median x and absolute distance from 1 by signed turn offset from the centre. For the direct matched comparison use the previous, middle and next joins present for all lengths. Report how often x falls strictly across the three, how often the middle is closest to 1, and errors relative to the initial-energy and uniform front predictions. Do not infer predictive accuracy from order alone. Use the same summaries on the old T480 data as context.

**From moment to moment.** At the fixed central pair, sample each release on first passing x = 1.4, 1.3, …, 0.6. These true levels select evaluation instants only. Neither local estimate gets x or time as an input. Record

- Rate balance = 2 min(r₁,r₂)/(r₁+r₂) when both loss rates are positive and meaningful, 0 otherwise. It equals 1 at equal positive release and drops if one dominates. Also retain signed rates and activity, since two weak rates can be equal.
- The local pair's storage estimate 2(U₁+U₂)/(U₁₀+U₂₀). This needs only the two actual local readings and their initial values.
- A partial observation estimate using both live central energies and initial calibration of the whole. Treat earlier turns as emptied and later turns as still at their initial energy. This assumes the active transition stays within the observed pair. Its restricted range can favour the middle mechanically.

For each trace and measure compare x = 1 with x = 1.4 and 0.6 separately. Count whether balance is higher at 1 than at **both** outer levels and, separately, whether each absolute estimation error is lower at 1 than at both. Also count strict stepwise falloff in balance and rise in errors on both sides. Require ≥75% of traces for each claim and give the results separately for each s. A gradient in participation and a gradient in measurement accuracy are different claims.

## Checks and scope

Core grid uses 96 beam elements per turn and the corresponding T480 modes. Check 48 elements per turn, refine changes in event coverage, central x > 0.005, Δ > 0.005 or changes to the primary direction and size classification at 192 elements. Require energy accounting within 10⁻⁵, and compare a replay of earlier cases to their archived central readings. Reconstruct the instant-of-exchange errors directly from what remains behind the proposed front and what has left ahead of it. Keep input-only files with hashes before scoring. No refitting or exclusion of unfavourable outcomes. No material spring observations or claim of universal behaviour.
