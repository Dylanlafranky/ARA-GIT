# T479 · When does a half-coil hand over?

14 December 2026, Brisbane · Dylan and Terra · Numerical study of an ideal elastic spring

**The whole spring's reading did not reliably tell us when a half-coil finished unloading.** Peak energy transfer between the halves was a better candidate for the region around 0.75. That alternative also missed its prediction threshold. The clearest result was directional. Adding mass to the moving end changed how evenly the two half-coils retained their energy.

[Original plan](T479_PROTOCOL_v1.md) · [42 cases](results/primary.csv) · [Power study](T479B_PROTOCOL_v1.md) · [Neighbour comparison](T479C_PROTOCOL_v1.md) · [All scores](results/summary.json) · [Numerical audit](results/audit.json) · [Reproduction](REPRODUCE.md)

## Dylan's proposed hierarchy

Dylan proposed following a spring, then an individual coil, then a half-coil or similar smaller element. He left the precise choice open. This study tests that particular physical subdivision.

| Level | What we follow | What would matter |
|---|---|---|
| Parent | The whole spring | Where is it on its 0–2 storage cut? |
| Child | One complete turn near the middle | Is it near 1 as a smaller process finishes? |
| Grandchild candidate | The first half of that turn from the moving end | When is it nearly unloaded? What is passing into or out of it? |

Terra chose the material segments, event detectors and pass criteria. The [previous observation](<../../../6.1 Terra/ARA_THE_SPRING_AND_THE_GRANDCHILD_2026-12-14.md>) was x = 0.74525 halfway in time through a simulated release in T478. T478 used parallel elements with slack. There was no coil geometry inside that calculation. We kept its **stored-energy cut** and built a new model with a continuous helical wire. We cannot use the new model to identify the innards of the old one.

The three stages contain 42 + 18 + 12 distinct sets of model inputs. Each stage has its own local forecast file and was planned before running those new settings. Stages B and C followed observations in earlier stages. Repeated numerical resolutions, sign changes, material segments and alternate release preparations have no additional independent statistical weight.

## What a close match can hide

In [the four-turn example](results/primary.csv#L15) with 10 mm pitch and an end mass 15% of the wire's mass, take the third turn, halves 5 and 6. At **3.151 ms** the parent was at 0.750 and the child at 1.005. This looks like the proposed geometry at two levels. Yet half 5 still held **40.5%** of its initial energy and half 6 held **60.7%**. At **4.501 ms** half 5 reached 1% and the parent had already fallen to **0.181**.

In that same spring, half 3 reached 1% at parent **0.76073**, within 0.005 of the April Phi value. Its own turn read **0.124**. We can find this match after seeing every segment. It was outside the chosen location, and the containing child's ridge was missing. This illustrates why naming the half in advance matters.

## A · First release of a loaded spring

The whole starts at x = 2. As energy leaves elastic storage, x = 2U(t)/U(0) falls. The proposed handover is a **near-empty half-coil** with 1% of its initial elastic energy left. This operational threshold allows a reproducible measurement. Exactly reaching a pole would be a stronger statement. For each case the observation stops at the whole's first trough, even if the local segment would unload later.

| Observation in the designated region | Event observed | Whole within 0.75 ± 0.10 |
|---|---:|---:|
| First half reaches 1% remaining, primary | 33/42 | **2/42** |
| First half reaches 0.1% | 11/42 | 0/42 |
| First half reaches 5% | 42/42 | 7/42 |
| Its axial span crosses the resting span | 28/42 | 3/42 |
| Halves first exchange the lead in release rate | 42/42 | 0/42 |
| Half the elapsed time to the first whole trough | 42/42 | 0/42 |

The primary test needed **32 of 42** inside the broad band. Nine did not reach 1% during the observation. The two hits were both 12-turn springs without added mass, at **0.71407** and **0.70962**. Their containing coils read 0.071 and 0.082. No primary event coincided with a coil at 1 ± 0.10, and none was within 0.005 of 0.75 or 2/φ². The largest coil reading at these 33 events was 0.104.

We also asked the reverse question. At the instant the whole passed 0.75, five coils were near their ridge. **None** of the selected halves had 1% or less left at that instant. Halfway through the release in time, the parent ranged from 0.874 to 1.023.

![Whole-spring ARA at two different events, with the predicted region shaded](results/spring_events.png)

**What if the wrong coil was chosen?** Across [every original half-turn](results/mesh96/halves.csv) the threshold was reached in 323 of 480 positions. In 15 of the 42 springs at least one half hit the broad band, totalling 23 positions. **None of the 323** had its full turn at the ridge when this happened. With the observation shifted a quarter turn, 2 of 36 designated regions hit the band. Six two-turn cases had no complete shifted turn in the specified position. Smoothing the initial deflection gave 0 of 42 designated hits with the original origin. This sensitivity is important because a helical wire has no marked starting line on its interior.

### Why four turns can give exactly 0.75

Imagine a perfectly sharp boundary moving down a wire loaded uniformly. Everything behind it is unloaded and everything ahead still carries its original energy. Five empty halves out of eight leave three. The whole reads **2 × 3/8 = 0.75**. Within the third coil one half has just emptied and the other is still full. That coil reads 1. This is a concrete construction of the proposed nested relationship.

Repeat the exercise with eight turns. At 0.75, ten halves of sixteen have finished, which completes the fifth coil. The most recently completed coil reads 0. The same parent position carries different local information. With a single vibration mode, every part instead loses the same fraction together. This gives x = 0.02 at the 1% threshold. Both comparisons follow from their assumptions.

| Prediction of parent x at 1% remaining | Mean absolute error on the same 33 events |
|---|---:|
| Synchronous vibration, 0.02 | 0.193 |
| Quarter projection, 0.75 | 0.537 |
| April cascade, 2/φ² ≈ 0.763932 | 0.551 |
| Sharp front using the known half index | 0.635 |
| Whole midpoint, 1 | 0.787 |

The small difference between the two proposed constants is easy to explain. Every observed designated endpoint lay below both, so the lower target got a head start of 0.01393 on every case. The data give little reason to prefer either as a physical constant.

## B · Power across the join

A half can convert its own elastic energy to motion. So in a [second set of 18 configurations](results/power96.csv) we calculated the power crossing the wire where those two halves meet. We used both force and torque, and checked the answer by following the energy of everything on the moving-end side of that section. The peak refers to the largest magnitude during the first release.

**10 of 18** peaks occurred in the broad 0.75 band, below the required 14. The parent ranged from **0.525 to 0.940**, averaging 0.775. The mean absolute errors to 0.75 and the Phi position were 0.101 and 0.097. No peak fell within 0.005 of 0.75 and one fell that close to the Phi position. No peak coincided with an unloaded half or a coil at 1. The containing turns ranged from 0.502 to 0.650. The original 1% test hit the broad band in 6 of the 18 new cases, with 11 events observed.

A useful example is [the eight-turn spring at 5% end mass](results/power96.csv#L9). Peak transfer was 86.18 µW towards the moving end at 5.779 ms. The spring read **0.76553**, the coil **0.56277**, and its two halves **0.37338** and **0.75937**. Those halves retained 18.67% and 37.97%. At 6.723 ms the first half reached 1% and the parent read 0.54994. A close fit to Phi at peak power and the local endpoint are two different moments.

Holding each turn count fixed, increasing the moving mass from 0 to 5% to 50% of the wire mass decreased the whole's reading at peak power in all six series. The event moved along the whole's release. This ordering was noticed after inspection.

## C · Did the neighbouring halves keep a 1 to 2 relationship?

In B's six light cases at 5% end mass, dividing the first half's retained **fraction** by the second's gave values near 0.5. We recorded this observation and [predicted its behaviour](T479C_PROTOCOL_v1.md) in twelve fresh settings. It is a comparison between neighbours on one scale. A13 describes a projection between scales.

| Turns | Pitch | Ratio at 5% end mass | Ratio at 50% end mass |
|---:|---:|---:|---:|
| 5 | 10 mm | 0.336 | 0.721 |
| 5 | 20 mm | 0.413 | 0.731 |
| 6 | 10 mm | 0.442 | 0.799 |
| 6 | 20 mm | 0.451 | 0.781 |
| 11 | 10 mm | 0.529 | 0.913 |
| 11 | 20 mm | 0.444 | 0.859 |

Only **2 of 6** light cases fell within 0.50 ± 0.05, short of the required five. **All six** heavier cases exceeded 0.70, and the ratio moved towards equality in **all six** matched pairs, as predicted. The combined prediction failed. The directional part held in this model. The original near-empty test hit 2/12 in this group. The peak-power test hit 7/12.

Using the same join and instant, [five different piece lengths](results/widths96.csv) gave mean absolute errors from 0.50 of 0.179, 0.093, **0.074**, 0.182 and 0.226 for quarter, third, half, two-thirds and three-quarter turns respectively in the light cases. The half-turn did best on average. The third-turn was closer in both five-turn springs. The ratio changed smoothly across the sampled lengths. These data do not identify a unique natural division.

## Interpretation and limits

The useful distinction for ARA is between three events. One region can finish releasing its stored energy, two regions can release at equal rates, and power across their shared boundary can peak. Knowing which event matters is necessary before projecting it through the hierarchy. The working conclusion is **no reliable fixed grandchild endpoint at 0.75 on this cut**, with a repeatable effect of end mass on neighbouring halves in this simulation.

One limitation is especially relevant to ARA. The whole starts at a true elastic maximum in this conservative release. A local segment can receive more than its starting amount. This happened to 17 designated halves and 14 coils out of 42 using a 0.00001 margin in the doubled coordinate. All local readings here use their own initial energy as reference. Values above 2 are kept as evidence that this reference can be too small for a local full-diameter reading. Replacing it with a larger true peak would only lower the local coil reading at the same instant. It could also move a threshold defined relative to that peak. Neither was changed after inspection.

This is a linear wire with one clamped and one axially guided end. The release was prepared with a smooth mixture of modes. Gravity, contact, slack, damping, wire yielding and microscopic link changes are absent. No material spring was measured. No result here establishes a singularity, an efficiency optimum or a universal mechanism. The individual checks constrain these choices of hierarchy, boundary and measurement.

**Next discriminating prediction.** Keep the same physical join. Starting from spring geometry and end mass alone, predict how far the peak moves along the parent's diameter when mass changes. Compare the predicted shift against a fresh spring and against ordinary mechanics. This would put the proposed distortion to work before the answer is known.
