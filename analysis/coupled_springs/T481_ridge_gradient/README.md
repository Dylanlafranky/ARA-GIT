# T481 · Can the children tell us where the parent is?

14 December 2026, Brisbane · Dylan and Terra · 40 simulated helical springs, five preparations each

**The middle turns gave a consistent clue to the whole spring’s stage.** They released energy more evenly at the whole’s ridge than at either outer checkpoint in **200/200** releases. The balance fell at every step away from that ridge on both sides in **63/200**. There is a broad gradient. Where it peaks depends on how the spring started.

Dylan proposed the gradient. Terra chose the preparation, the rate measurement and a prediction based on the energy in the two halves. The [plan](T481_PROTOCOL_v1.md), [forecasts](results/forecasts.csv) and [local hashes](results/forecast_manifest.json) preceded the new 3D releases. [T480](../T480_spring_ridge/README.md) had already suggested the direction. This is a test on fresh combinations in the same mechanical model, with no laboratory measurements.

## What to picture

Hold a spring 0.10 mm longer than its resting length. There are many ways to divide that extra length among the coils. For the smoother start I reduced the contribution of the faster vibration modes to the resting displacement and restored the same end pull. In every run the wire started still. The setting only changes the preparation. We let the simulated wire move freely under the same equations after release, with one end fixed and the other guided.

Take the eight-turn example below. Turn 1 carries 10.3% of the spring’s starting energy in blue and 4.5% in orange. The energy on the fixed side, turns 5–8, grows from **51.4% to 58.5%** of the total. Total starting energy also changes, from 1.512 to 1.553 µJ. The normalised reading is insensitive to a uniform change in amplitude in this linear model. Redistributing the initial deformation changes the relative contributions.

![Starting energy per turn and central rate balance during release](results/preparation.png)

- **Parent** here means the whole spring’s elastic storage. Its reading x = 2U(t)/U(0) falls from 2. At x = 1 half the starting elastic energy remains. This reference stays fixed.
- **Children** here are the two adjacent turns spanning the midpoint. As the spring unloads, first one loses elastic energy faster, then the other does. We locate their strongest equal positive release rate as the lead passes to the later turn. This local handover can occur before x reaches 1 (x > 1) or after (x < 1).
- The vertical scale on the right is a separate 0–1 measure of how evenly the two turns release. It reaches 1 at equal positive rates by construction. The independently read **horizontal position** of that event is the target. The test measures each coil’s loss of stored energy. Power passing through their common boundary is another quantity.

| Eight turns, 11 mm pitch, end mass 10% of wire mass | s = 0.10 | s = 0.30 |
|---|---:|---:|
| Parent reaches x = 1 | 4.975 ms | 4.976 ms |
| Turn 5 takes the lead from turn 4 | 5.058 ms | 4.519 ms |
| Predicted x at handover | 1.028 | 1.170 |
| Observed x at handover | 0.981 | 1.118 |

The observed move was **+0.137**. The prediction was **+0.142**. Both predicted readings were high by about 0.05, so the change was easier to predict than the absolute position. At the lighter smoothing the forecast even placed it on the wrong side of 1. [Example traces](results/example_paths.csv) · [Starting shape of each turn](results/starting_shapes.csv)

## 1. Is there a gradient along the wire?

Yes, particularly across the centre. In [Dylan’s original eight-turn case](../T480_spring_ridge/results/mesh96.csv), moving from the free-to-slide end towards the clamp, the seven handovers read **1.795 → 1.526 → 1.256 → 0.988 → 0.721 → 0.458 → 0.238**. In the original T480 primary grid, 15 of the 32 close central events were before x = 1 and 17 after. All eight outside the band were early.

The table follows the three adjacent joins around the centre. Each of the first three columns is a median over 40 spring configurations. Closest compares all three **within the same release**.

| Preparation | Previous x | Middle x | Next x | Middle closest to 1 | Middle within 0.10 of 1 |
|---|---:|---:|---:|---:|---:|
| T480 at 0.10 | 1.343 | 1.019 | 0.761 | 34/40 | 32/40 |
| T480 at 0.30 | 1.437 | 1.146 | 0.874 | 18/40 | 5/40 |
| T481 at 0.10 | 1.320 | 1.006 | 0.746 | 36/40 | 36/40 |
| T481 at 0.15 | 1.330 | 1.031 | 0.763 | 36/40 | 34/40 |
| T481 at 0.20 | 1.349 | 1.062 | 0.786 | 32/40 | 30/40 |
| T481 at 0.25 | 1.385 | 1.098 | 0.816 | 27/40 | 23/40 |
| T481 at 0.30 | 1.421 | 1.136 | 0.856 | 19/40 | 5/40 |

The three joins appeared in that order in all 200 new runs. With the strongest smoothing the next join came closer in 21/40. Farther out, 1,340 of 1,400 possible exchanges met the rule. All 60 missing ones were on the moving side, at least two turns away from the middle. One trace, N08P11R025 at 0.25, reversed the expected order at the first join. Both resolutions show that exception. [All joins](results/joins96.csv) · [Every offset and absolute distance](results/results.json)

## 2. Does the influence fall off as the spring passes the ridge?

We watched the **same two coils** at nine whole-spring readings from 1.4 to 0.6 in steps of 0.1. The comparison at 1.4, 1 and 0.6 corresponds to 70%, 50% and 30% elastic energy remaining. The outer test asks whether the reading at 1 beats **both** outer points. The strict version also checks every intermediate step, separately on each side. Our planned threshold was 150 of 200.

| What should improve towards x = 1? | Beats both outer points | Every step on both sides |
|---|---:|---:|
| More even release by the two coils | **200/200** | 63/200 |
| Smaller error estimating the whole from the two coils’ own storage | 105/200 | 15/200 |
| Smaller error using those coils and the starting distribution across the whole | **179/200** | 47/200 |

![Mean rate balance and mean error in the two-coil storage estimate at the nine whole-spring readings](results/gradient.png)

The two-coil estimate applies the same storage formula to just their combined energy. At 0.10 smoothing it was closer at 1 than at both outer points in 40/40. At 0.25 and 0.30 it did so in **0/40 each**. A strong local balance can coexist with a poor numerical estimate of the parent.

The calibrated estimate also knows the starting energies outside the pair. It assumes the nearer turns have emptied and the farther turns retain their original amounts. Its restricted range naturally favours middle values. Even a constant guess of 1 would win the comparison at 1 by construction. The 179/200 result describes **where** it is more accurate. It cannot demonstrate a superior instrument. [Per-preparation counts](results/results.json) · [Mean and median profiles](results/profiles.csv) · [All local measurements](results/levels96.csv)

## 3. Could we predict the displacement before release?

Imagine a narrow region of release travelling from the moving end. At the point it reaches the middle, suppose the near half has emptied and the far half still has its starting energy. With A and B the initial energies on the moving and fixed sides, respectively,

**Predicted x = 2B/(A+B)** and **predicted displacement from 1 = (B−A)/(A+B)**.

These letters label portions of wire. The model supplies their energies before motion. The moving front is a physical assumption added to the [ARA storage cut](../T478_spring_handover/T478_CARD_v1.md). See [T479](../T479_coil_grandchild/README.md) for the equal-turn version and [A8–A9](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L205) for the scale interpretation.

From s = 0.10 to 0.30, the handover moved to higher x in **40/40** springs. Each of the **160/160** individual increments also moved it higher by more than 0.001. All occurred earlier in milliseconds as well. The overall change Δ ranged from +0.041 to +0.163 and averaged +0.108. The initial split predicted +0.130 on average. It overshot in 37/40. All three planned direction, step and size criteria passed.

| Estimate | Correct direction of Δ | Δ error ≤ 0.05 | Mean / median absolute error in Δ | Mean / median absolute error in x |
|---|---:|---:|---:|---:|
| Uniform front, x = 1 | 0/40 | 2/40 | 0.1078 / 0.1066 | 0.0787 / 0.0751 |
| Initial energy split | **40/40** | **34/40** | 0.0226 / 0.0143 | 0.0484 / 0.0473 |
| 1D mass and spring chain | 36/40 | 24/40 | 0.0399 / 0.0439 | 0.0574 / 0.0559 |
| Interpolation from T480 | 40/40 | 40/40 | **0.0029 / 0.0023** | **0.0112 / 0.0100** |

The simple split improved on the uniform and 1D estimates. The planned criterion for beating **all** comparisons failed for both targets. Earlier labelled runs made the best predictions here. The split uses more detailed knowledge of the actual 3D starting shape than the chain has. The methods use different information.

![Predicted versus measured shifts with the 0.05 tolerance marked](results/prediction.png)

All four sign disagreements between the chain and the split involved long springs with a heavy end mass. The 3D runs supported the split’s direction. It still overestimated both 12-turn shifts at that load by about 0.06. The remaining four size misses were three four-turn cases and one six-turn case. [All 40 changes](results/change_scores.csv) · [All 200 central forecasts and outcomes](results/central_scores.csv)

### What the prediction leaves out

At every central handover the near side **still held energy** and the far side **had already given some up**. This is a measurable overlap. In x units, the exact discrepancy is

**Observed x − predicted x = energy remaining behind the front − energy already lost ahead**, with both terms multiplied by 2/U(0).

In the plotted spring, at 0.10 those two terms were 0.064 and 0.111. At 0.30 they were 0.144 and 0.196. Their differences were similar even while both grew. That explains why this example gave a good shift estimate. These quantities use the completed motion and cannot be used to correct a forecast made at release.

## 4. Exploratory checks after scoring

- At x = 1 the **weaker** of the two positive release rates exceeded its value at both outer checkpoints in 200/200. The **sum** of the two rates did so in 199/200. This addresses the possibility of nearly equal but negligible release.
- Repeating the nine-point comparison around the **forecast** handover instead of 1 raised the strict count for rate balance from 63 to 109 and for the combined release rate from 34 to 153. This changes which moments we sample. The combined-rate finding is a candidate for a new test, discovered after scoring.
- For locating the parent’s fixed ridge, halfway through the measured release duration was closer in mean absolute time error (0.085 ms) than the central handover (0.359 ms). It landed in the ±0.10 band 200/200 times versus 128/200. This clock needs the end of the release. It answers a different question from forecasting the whole’s reading at a local event.

[Additional measurements](results/exploratory.csv) · [Additional counts](results/exploratory.json) · [Reproduction and checks](REPRODUCE.md)

**What I would carry forward.** The location of shared release contains information about the parent, and the initial distribution helps forecast how that location moves. An individual pair’s storage alone gives an unreliable reading of the entire spring. The strongest next test would hold the starting split fixed while changing how broadly the deformation is spread within each half. The present formula predicts the same handover reading for both. A reproducible difference would isolate information that the two totals leave out.
