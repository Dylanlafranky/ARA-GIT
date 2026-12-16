# T480 · Which handover locates the ridge?

14 December 2026, Brisbane · Dylan and Terra · Simulated helical springs

**The two middle coils gave the clearest clue about the whole spring.** At the moment one took the lead in releasing elastic energy from the other, the whole was within 0.10 of its storage ridge in **32 of 40** new settings. This met the 30-case criterion. Changing how the spring was initially deflected reduced the count to **5 of 40**. The original speed and near-empty timing match was much more specific to the spring where we first saw it.

[Plan before the main grid](T480_PROTOCOL_v1.md) · [Source example](results/calibration.csv) · [All pairs](results/primary.csv) · [Central turns](results/primary_centres.csv) · [Scale follow-up](T480D_SCALE_PLAN.md) · [Reproduction and limits](REPRODUCE.md)

## The two moments in Dylan's example

The [original spring](<../../../6.1 Terra/ARA_WHEN_THE_NEXT_HALF_UNLOADS_2026-12-14.md>) has eight turns, 15 mm pitch and a moving end mass 5% of wire mass. Its whole storage reading is x = 2U(t)/U(0). It starts at 2 and decreases. The whole passes 1 when half the initial elastic energy remains. A different local event may happen at that same time. We took Dylan's suggestion about the ridge as a question about which event, measured on which part.

![The whole storage reading and the two central release rates in the calibration example](results/two_events.png)

| Time from release | Observation | Whole spring x |
|---:|---|---:|
| 4.756 ms | Half of the original elastic energy remains | 1.000 |
| 4.809 ms | Coils 4 and 5 each release 70.66 µW. Coil 5 takes the lead | 0.988 |
| 5.779 ms | Power through the middle of coil 5 peaks in [T479B](../T479_coil_grandchild/results/power96.csv#L9) | 0.766 |
| 6.721 ms | Coil 4 reaches peak mean axial speed | 0.551 |
| 6.723 ms | The first half of coil 5 has 1% of its initial elastic energy left | 0.550 |

At the last event the axial forces acting on coil 4 opposed one another. The residual was **0.82% of the sum of their magnitudes**. This is a plausible local force balance in the example. At that instant coil 5 itself read 0.072 on its storage cut. The balance of forces on coil 4 and the storage ridge of the whole spring are separate observations.

This example determined our question and sits outside every new score. The model is an ideal linear three-dimensional wire, with one end clamped and the other guided along its axis. No laboratory spring was measured.

## A · Does a speed peak locate the following half-turn's endpoint?

Across 40 new settings we observed 280 adjacent pairs. The 10 springs at the source load of 5% gave 70 pairs. The other 30 changed the end mass. We kept the initial preparation rule, varied pitch between 12 and 18 mm and used 4, 6, 8, 10 and 12 turns. A match required a speed peak and a 1% crossing within a tenth of a reference time for one turn, τ. This local clock comes from the wire's static compliance and mass. A 1% crossing is our working approximation to unloading. It does not establish an exact singularity.

| Group | Pairs | Both events seen | Timing matches | Springs with ≥75% matches |
|---|---:|---:|---:|---:|
| Original 5% end mass | 70 | 56 | 17 | 1/10 |
| Other end masses | 210 | 116 | 32 | 0/30 |
| All | 280 | 172 | 49 | 1/40 |

The timing prediction missed the criteria in both groups. Even with missing events set aside, 49 of the 172 observable pairs matched. The first 1% crossing happened **after** the speed maximum in 24 of the 49 matches. The order can reverse.

**The eight-turn pattern did recur.** In the two new eight-turn springs at 5% end mass, 11 of the 12 observable pairs matched, out of 14 total positions. At the central join the next half emptied **0.0230 ms before** peak speed for 12 mm pitch and **0.0234 ms after** it for 18 mm pitch. In the earlier 15 mm case the gap was 0.0026 ms. This is an interesting local pattern revealed by comparing the runs. Pitch alone has not been established as a general predictor of the sign.

**Can it warn us in time?** Locating the greatest speed from a completed trace uses later information. A detector limited to samples already seen gave a timely warning for **26/280** pairs. The simple rule of waiting one τ after the preceding half reached 1% gave **88/280** correct forecasts. These rules have different lead times. Neither met the consistency criterion.

For context, using speed at the midpoint of the wire segment gave 56 matches. Taking the next turn's second half instead of its first gave 17. Changing the endpoint threshold to 5% gave 24 and to 0.1% gave zero. The original scores remain in place. [Detailed comparisons](results/summary.json)

## B · Where does balance occur?

[A8 and A9](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L205) allow the same moment to have different meanings at different scales. We checked three readings at the following half-turn's 1% crossing.

- The preceding turn had active, closely opposing axial forces in **38 of 211** observed crossings. We required both forces to exceed 1% of a static reference and their net magnitude to be at most 10% of the sum of magnitudes. Twenty of the 49 timing matches also met this force condition.
- The following complete turn was near 1 in **0 of 211** crossings. Combining the adjacent turns also gave **0 of 211**. On these local cuts the reference is initial storage. Later incoming energy can exceed that reference.
- At the designated middle position the whole was near 1 in **0 of 26** observed near-empty events and **0 of 28** interior speed peaks. Missing central events make the full denominator 40 in each test.

At an interior maximum of nonzero mean axial speed, mean axial acceleration vanishes. The net axial force must therefore vanish for this fixed material segment. That fact checks the mechanics. The independent question is whether the neighbouring half's energy determines that moment.

## C · When two central coils trade the lead

We measured the decrease of stored energy per second separately in each central turn. We found times when both were releasing, the two rates were equal and the lead passed from the turn nearer the moving end to the next one. When there was more than one crossing, the plan used the largest common positive rate. This uses the completed release. The spring's ARA was read only after locating the crossing. The rate equality is inspired by [H4](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L1030), with two different measured regions and the T478 storage coordinate.

| End mass as % of wire mass | Whole ARA at exchange, range | Within 1 ± 0.10 | Smoother preparation, same test |
|---:|---:|---:|---:|
| 0% | 1.018–1.077 | 10/10 | 0/10 |
| 5% | 0.986–1.025 | 10/10 | 1/10 |
| 15% | 0.974–1.009 | 10/10 | 4/10 |
| 50% | 1.066–1.201 | 2/10 | 0/10 |
| **All** | **0.974–1.201** | **32/40** | **5/40** |

Twenty of 40 original releases had multiple eligible central crossings. Taking the first qualifying crossing gave 31/40. The same exchange rule applied to every pair placed that pair's own combined storage near 1 in 124/280 positions. The successful whole-spring comparison specifically used the two turns spanning the midpoint.

**Does it beat simpler timing estimates?** Mean absolute timing error over the 40 primary settings was 0.212 τ for the strongest exchange, 0.672 τ for a uniform propagation estimate, and 0.105 τ for half the measured release duration. The latter landed in the band in 40/40 cases and also needs the end of the record. The exchange met the proximity criterion and missed the timing superiority criterion. At the original 5% mass the exchange was closer on average than either comparison, with errors 0.035, 0.193 and 0.088 τ respectively.

![Matched springs under two different initial preparations](results/ridge_shift.png)

**A direction discovered after inspection.** A smoother initial deflection, giving less weight to high vibration frequencies, shifted the strongest exchange towards a higher whole storage reading in **all 40** matched configurations. The change ranged from +0.010 to +0.167. The same x = 1 reference remained fixed. What moved was the event relative to it. [Both releases](results/primary_centres.csv) can be compared by case ID with [the smoother release](results/smooth_centres.csv).

## D · How much does the chosen scale matter?

The eight-turn result prompted a [separate follow-up plan](T480D_SCALE_PLAN.md). A mass fixed as a percentage of the whole becomes heavier relative to an individual coil as turns are added. Likewise, a release smoothed relative to the whole spring spans a different time relative to a turn. These are features of the mechanical inputs. They can change the observed timings even though both unitless settings seem constant.

We used **16 new geometries**, excluding eight turns. Each was simulated four ways. The reference eight-turn spring carries 0.4 turn masses at the moving end and its smoothing time is 0.4953 τ. Matching both means maintaining those two local ratios across different spring lengths.

| Input held to the source's local value | Timing matches | Both events observed | Median absolute gap on observable pairs | Springs meeting 75% |
|---|---:|---:|---:|---:|
| Neither, original whole-based preparation | 24/112 | 93 | 0.176 τ | 1/16 |
| Smoothing time only | 44/112 | 96 | 0.110 τ | 2/16 |
| End mass only | 33/112 | 96 | 0.139 τ | 2/16 |
| Both | **55/112** | 93 | **0.084 τ** | 2/16 |

Matching both local inputs improved the count in **13 of 16 geometries**. That met the directional prediction of at least 12. Only 2 of 16 reached the required consistency within a spring, so the combined prediction failed. Smoothing alone beat mass alone in 8 of 16, below the required 12. [All paired counts](results/scale_comparison.csv)

## What I would carry forward

**The rate exchange and the near-empty event belong to different parts of this release.** The middle exchange is a useful candidate for locating the whole's storage ridge in the original light-load preparation. Its displacement depends strongly on how the release starts. When testing speed against a neighbour's endpoint, keeping the conditions comparable at the smaller scale helped substantially. It did not give a general handover law.

These settings share equations, parameter families and neighbouring wave histories. Counts measure coverage of those settings and have no independent-trial interpretation. The numerical checks support the implementation rather than proving a universal mechanism. An informative next prediction would specify the direction **and size** of the exchange shift for a different preparation in advance, including a real spring if independent local measurements become available.
