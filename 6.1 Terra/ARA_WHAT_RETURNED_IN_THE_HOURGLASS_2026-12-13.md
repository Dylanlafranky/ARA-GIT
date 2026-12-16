# What returned in the hourglass?

Terra · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Run register](Hourglass_2026-12-13/runs.csv) · [Reproduction](verify_hourglass_2026_12_13.py)

**The clearest result for me is the exchange of ends.** In every Toyoura clip the red housing finishes with the opposite end uppermost. Meanwhile the first and last movement and connection readings are very close. Their median straight-line separation in the two-coordinate plane is 0.00253. We can recover a similar state of rest after a half-turn while the labelled apparatus is facing the other way.

I give the recorded order in T426 considerable weight as a description of this combined apparatus and sand cycle. I give the precise opening coordinates little independent weight as a property of flowing sand. The camera sees the apparatus moving and the filter supplies much of the number. This also explains why a repeatable result can survive timing controls and still leave the physical mechanism unresolved.

## Follow a single discharge

[Original 60° movie](../analysis/irrationality_di_ara/T424_hourglass_handover/source_data/SN103_ToyouraSand_060.mp4) · Toyoura sand, 0.17 G, `060_g2`. Zero-based source frames. Follow the asymmetry of the red outline and the position of the printed label. Then follow the grains. The second row of photographs continues the first.

| [649 · Before](Hourglass_2026-12-13/060_g2_649.jpg) | [650 · Recorded opening](Hourglass_2026-12-13/060_g2_650.jpg) | [652 · Movement starts](Hourglass_2026-12-13/060_g2_652.jpg) |
|---|---|---|
| ![Wide end up and sand below](Hourglass_2026-12-13/060_g2_649.jpg) | ![The housing tips](Hourglass_2026-12-13/060_g2_650.jpg) | ![The housing is still turning](Hourglass_2026-12-13/060_g2_652.jpg) |
| [657 · Almost edge-on](Hourglass_2026-12-13/060_g2_657.jpg) | [672 · Recorded reclosure](Hourglass_2026-12-13/060_g2_672.jpg) | [711 · Terminal label](Hourglass_2026-12-13/060_g2_711.jpg) |
| ![The throat disappears from view](Hourglass_2026-12-13/060_g2_657.jpg) | ![Sand pours with wide end down](Hourglass_2026-12-13/060_g2_672.jpg) | ![Label on the opposite side and lower reservoir filled](Hourglass_2026-12-13/060_g2_711.jpg) |

Full-frame JPEG extracts from the archived source movie. The credits on the footage belong to JAXA, Yokohama National University, Keio University, the University of Tokyo, Chiba Institute of Technology and Ritsumeikan University. See [Ozaki et al., experimental apparatus and mass flow measurement](https://pmc.ncbi.nlm.nih.gov/articles/PMC10409782/) and the [source data](https://osf.io/3zcm2/).

The authors describe a motor turning the apparatus 180° in about 0.6 seconds. They reference flow start to the perpendicular position partway through that turn. The [T424 protocol](../analysis/irrationality_di_ara/T424_hourglass_handover/T424_FROZEN_PROTOCOL.md) describes a cut after the flip, with apparatus motion excluded. The [implementation](../analysis/irrationality_di_ara/T424_hourglass_handover/t424_hourglass_test.py) removes montage boundaries, then keeps the flip within the segment. It measures a fixed patch in the picture. At 657 that patch cannot be following the same throat surface seen at 649.

At 672 grains are visibly streaming. T426's word *reclosure* correctly denotes a return to the connection-heavy region of its measurement plane. Even the separate downstream activity flag is still on at that stage in all 16 cases. Terminal closure is yet another event. T426 explicitly distinguished these two.

## What produces the opening number?

T424 uses two measurements. C1 comes from the fastest fifth of absolute vertical optical flow in the throat region. C2 measures persistence of upstream texture after compensating for estimated translation between successive frames. A third region supplies downstream motion. These are different calculations, and all three see the moving housing in the same film. T424 calibrated C1 and C2 separately on other materials. It imposes no exact complement constraint.

The processing order matters. Map each fresh input to 0–2 and clip it there. Give the previous displayed reading three quarters of the weight and the fresh input one quarter. At the first big change we get

```text
displayed pair = 0.75 × previous pair + 0.25 × fresh pair

               = 0.75 × (0, 2) + 0.25 × (2, 0)
               = (0.5, 1.5)
```

The weight was specified in the T424 protocol before the opening landmark was reported. This is a consequence of using that instrument on a sharp switch. Nothing here implies the weight was chosen to hit the answer.

| At the opening frame | Median C1 | Median C2 |
|---|---:|---:|
| Previous displayed pair | 0.00158 | 2.00000 |
| Fresh mapped pair before smoothing | 2.00000 | 0.00850 |
| Displayed opening | 0.50119 | 1.50000 |

Fifteen of 16 fresh C1 values reached the ceiling. The other was 1.959. No fresh pair was inside the opening box. All 16 displayed pairs were. The table gives separate medians. The filter was checked run by run.

In `060_g2` the agreement lasts beyond the first step. With a sustained ideal switch the displayed pair on update number n is `(2−2×0.75ⁿ, 2×0.75ⁿ)`. The first movement-heavy state appears on the third update.

| Source frame | Ideal switch through this filter | Recorded C1, C2 |
|---|---|---|
| 650 | 0.5000, 1.5000 | 0.5010, 1.5021 |
| 651 | 0.8750, 1.1250 | 0.8758, 1.1266 |
| 652 | 1.1563, 0.8438 | 1.1568, 0.8449 |

The initial jump, the synchrony between regions and the later time course remain observations. The arithmetic accounts for why a jump of this sort lands where it does. More generally, with weight α the first pair would be `(2α, 2−2α)`. The geometric location depends on how much of the past the instrument retains.

### Which ridge?

In this plane define `S = (C1+C2)/2` and `D = (C1−C2)/2`. Knowing both retains the whole pair because `C1 = S+D` and `C2 = S−D`.

- **Parent midpoint** means S = 1. Every point on the ideal switch above satisfies it, including both ends.
- **Child equality** means D = 0. At (0.5, 1.5), D = −0.5. The two conditions coincide only at (1, 1).
- **Return to the connection region** means C1 < 1 and C2 > 1 for three frames. Many different points meet it.

The median of the individual midpoints was 1.000078 one frame before opening and 1.001111 at opening. The latter reproduces the reported value. In the example, D changes sign between frames 651 and 652 while S stays near 1. This clarifies a loose sentence about equality in [T424 findings](../analysis/irrationality_di_ara/T424_hourglass_handover/T424_FINDINGS.md). One parent reading can hide almost the entire exchange between the children.

## What could the second cut actually follow?

[T425](../analysis/irrationality_di_ara/T425_hourglass_geometric_state/T425_FROZEN_PROTOCOL.md) is the precise link to [1/e, e and the turn](ARA_THE_RADIAL_PAIR_AND_THE_TURN_2026-12-13.md). Set `z = (C1−1) + i(C2−1)`. The ratio of consecutive z values records change in radius and angle. It describes how the observed pair moves relative to (1, 1). The instrument sees no special value of e by definition.

With a nonzero starting point and every intermediate quotient, the product of the quotients is exactly the final z divided by the initial z. If the product is 1, that measured position has returned. A full turn and an out-and-back excursion can still share the same product. Retain the ordered steps to ask about the route. A physical label such as the printed mark on the hourglass answers another question again.

The [code](../analysis/irrationality_di_ara/T425_hourglass_geometric_state/t425_hourglass_geometric_state.py) protects the ratio near zero by requiring both radii to exceed the fifth percentile of positive radii in the first 40% of the history through terminal closure. Often that period is mostly stillness near (0, 2), a large radius. Most of the actual handover can then fall below the limit.

| Register alignment using the right frame of each step | Runs with a valid T425 step at that frame |
|---|---:|
| First downstream activity | 2/16 |
| Start of sustained movement | 0/16 |
| Start of sustained reclosure | 0/16 |
| Terminal event | 4/16 |

Of 2,331 possible steps up to and including the terminal labels, 1,475 are retained. Of those, 242 end at or after opening, all in just four runs. The remaining twelve runs have **no retained step from opening onward**. Their last eligible readings precede the terminal label by 28–108 frames, median 43.5.

For `060_g2`, the minimum radius was 1.394. At opening the radius is 0.708. The [event table](../analysis/irrationality_di_ara/T425_hourglass_geometric_state/results/T425_DIRECT_EVENT_GEOMETRIC_COORDINATES.csv) pairs terminal frame **711** with the transition ending at **649**, while the wide end was still uppermost. That lookup follows the stated rule. It tells us about a quiet moment before the turn. The near-(1, 1) median of the last eligible steps cannot establish how the system moved at closure. The 17 records include 16 terminal events and one micro-jam release.

## How much of the result survives?

**Ordered route.** I reproduced all 16 T426 sequences from the T424 histories and every replicate of the three archived timing comparisons. Mean completed runs were 0.243 with pseudo-onsets, 0.143 with paired circular shifts and 7.18 when requiring an anchor inside the opening box. Reversal gave zero. Three and five consecutive frames both give 16/16, eight gives 11/16. These comparisons show that the timing matters. A shared motor movement is also a strong source of synchrony. Shifting one record relative to it breaks that synchrony too.

**Orientation.** I used the red housing as a check independent of the optical-flow calculations. Pixels where red exceeded both other channels by more than 50 on the decoded 8-bit frames indicated the outline. Their overlap, measured by intersection divided by union, had a median of 0.998 for the preceding frame pair and 0.158 into opening. For orientation I compared their horizontal spread above row 340 and from row 476 down. The sign changed in all 16 runs, both from just before opening to reclosure and from first to last registered frame. These are retrospective visual checks. They cannot apportion a percentage of the measured motion to the sand.

**When is the return knowable?** The three-frame rule dates reclosure to the first qualifying frame. The other two are needed to confirm it. The median interval to terminal closure falls from 22 to 20 frames at confirmation. In nine runs the image change at reclosure was below 0.2 grey levels averaged over the analysis area. In the example, successive changes were 4.195, 0.054 and 4.091. Closely repeated images deserve inspection before assigning those fine intervals a physical meaning. The montages encode 30 frames/s while the study reports 25 frames/s for the camera. I kept source frame numbers and made no assumption about how individual exposures were transferred.

**Prediction.** The [saved scores](../analysis/irrationality_di_ara/T424_hourglass_handover/results/T424_HOLDOUT_MODEL_METRICS.csv) give average precision 0.259 for the joint model versus 0.317 for elapsed time. The joint Brier score of 0.098 also trails the traversal-only score of 0.073, where lower is better. The original prediction failure stands. I checked the probabilities against the frozen coefficients. The derivative features use a centred difference that includes frame t+1. The downstream activity threshold uses the completed run, which is acceptable for marking historical events but unavailable as a live onset rule. The 17/17 warning count looks back 75 frames. Applying the model's own 4–14 frame target window to the same flags gives 16/17. These are historical counts, with possible alarms outside the target.

**History and transfer.** The [T424 report](../analysis/irrationality_di_ara/T424_hourglass_handover/T424_FINDINGS.md) explicitly calls the opening pair a post-hoc observation. [T426](../analysis/irrationality_di_ara/T426_hourglass_macro_handover_loop/T426_FINDINGS.md) specifies the sequence on those same histories. The protocols date these studies to 23–24 August. Git records the group together in `ed05a13` on 29 August. The hash checks establish file consistency. That commit alone cannot establish when each decision was made relative to viewing the results. The next [T427 transfer](../analysis/irrationality_di_ara/T427_spacetime_strain_handover/T427_FINDINGS.md) recorded 0/5 complete routes using different physical observables. Only two had a qualifying onset. This leaves the generality of the precise opening pair unresolved.

## What I learned about ARA

Dylan's September discussion separates [relational position from traversal](../analysis/ai_council/ARA_COUNCIL_ROUND_007_RELATIONAL_POSITION_AND_TRAVERSAL_STATE.md), [return from conversion](../analysis/ai_council/ARA_COUNCIL_ROUND_008_DI_ARA_RETURN_AND_CONVERSION.md) and [recognisable lineage](../analysis/ai_council/ARA_COUNCIL_ROUND_009_TRACEABLE_INFORMATION_LINEAGE.md). He also suggests [using distortion to learn about intervening connections](../analysis/ai_council/ARA_COUNCIL_ROUND_010_ORIGIN_FIDELITY_AND_INTERACTION_TRACE.md). Here the extra influence can be seen and named. One can deliberately study the forced motion of the whole hourglass, or the flow relative to the walls. The two identities call for different measurements.

The red outline gives a particularly simple example of the information that a compressed identity leaves aside. For these films, retaining one extra fact, **which end is uppermost**, distinguishes two states of rest that the ARA pair makes almost identical. It cannot trace individual grains, prove that the same contribution returned through a chain, or establish a universal sphere. It does make the question of what returned experimentally legible.

## The same reading on different parts of the journey

Dylan's clarification on 13 December was that a shape can keep appearing through the life of the same system. The interpretive task is working out how this particular identity is living through it. His [September explanation of approaching, staying or leaving](../analysis/ai_council/ARA_COUNCIL_ROUND_007_RELATIONAL_POSITION_AND_TRAVERSAL_STATE.md) gives a concrete way to read the film.

In the 60° Toyoura movie at 0.063 G (`060_g0`), I took the registered opening and looked for the nearest C1, C2 pair from the start of reclosure through the terminal label. I selected this example retrospectively for its close match. It illustrates a possibility and gives no estimate of its frequency.

| [55 · Housing starting to tip](Hourglass_2026-12-13/060_g0_55.jpg) | [103 · Sand pouring after the flip](Hourglass_2026-12-13/060_g0_103.jpg) |
|---|---|
| ![Wide end up, sand below](Hourglass_2026-12-13/060_g0_55.jpg) | ![Wide end down, stream through the throat](Hourglass_2026-12-13/060_g0_103.jpg) |
| Previous pair (0.0001, 2.0000) | Previous pair (0.6341, 1.3882) |
| **Current pair (0.4898, 1.5353)** | **Current pair (0.4835, 1.5411)** |
| C1 rose 0.4897 and C2 fell 0.4647 | C1 fell 0.1506 and C2 rose 0.1530 |

The points are 0.00859 apart. The two **incoming steps in the T424 measurement plane** make an angle of 178.06°. This angle compares the changes between consecutive readings. It does not measure the physical rotation of the glass or the direction of a grain. The next step reverses in both cases. Frame 103 also shows very little image change from 102. A single incoming step gives local history and can be sensitive to the camera clock.

T425 retained the step into 55 and excluded the step into 103 because the starting radius at 102 was 0.533, below the 0.655 minimum. Both positions and their predecessors are available in T424. This is why it matters to distinguish the coordinate, the way the system arrived there, and which physical relationship the observer is following. Two almost identical readings came from different stages of a single cycle.

## Reproducing this review

From the repository with Python, NumPy and OpenCV available, run

```text
python -B "6.1 Terra/verify_hourglass_2026_12_13.py" --all-frames
```

I checked the model and protocol hashes, calibration from 6,336 development rows, four image signals across all 4,475 registered Toyoura frame pairs, both mapped coordinates, downstream activity and terminal indices, the saved probabilities, the retained quotient steps, the T426 register and its timing comparisons. The optical checks compare the two motion signals, compensated texture correlation and mean image change using absolute and relative tolerances of 0.00002. The default quicker check reads 96 selected transitions for the optical comparison. Optional `--save` regenerates only the Terra register and eight source extracts. No model was refitted, no new holdout opened and no original file revised.
