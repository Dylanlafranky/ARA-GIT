# T485 · Peak to trough, trough to peak

14 December 2026, Brisbane · Three linked arms, two phases per local angle cycle

**A visible mirror can keep its shape while changing its timing.** Across 397 complete angle cycles in the two free comparison recordings, the reversed falling side matched the rising side to within **5.33% of its height on average**, after giving each side its own duration and height. A simple cosine profile averaged 4.28%. Copying the fall's duration missed the next peak by 167 ms, compared with 112 ms for copying the previous rise's duration. The most interesting exception was the middle arm.

[Phase plan](PHASE_PLAN.md) · [Trigger plan](TRIGGER_PLAN.md) · [Saved forecasts](results/forecasts.csv) · [Cycles](results/cycles.csv) · [Decisions and intervals](results/verdict.json) · [Audit](results/audit.json)

![Recorded high, trough and next high on arm 2, with a reflected trajectory and the two shapes compared at the same fractional duration and height](results/halves.png)

This is the middle case by shape error among the 397 cycles, free run 2, arm 2, turn 142. The left peak was at 50.7709 s, the low at 51.5289 s and the next high at 52.0869 s. The peaks differed by only 0.44°. The right peak arrived **200 ms before** the equal-time reflection. The right plot uses the true duration and height of each completed half. Its shape mismatch is 2.95%. The left plot's orange trace shows the mirror construction from the trough. We could first recognise that trough 142 ms later.

## The chosen handover

Dylan specified the trough of the **signed angle**. Read the high L at phase 0, the low C at 1 and the next high R at 2. The first wave falls from L to C. Its partner rises from C to R. The two each occupy half the phase ruler, however much clock time they take. This is the cut for this study. It leaves the [earlier ARA meanings of 0–1 and 1–2](../../../FableConvo/SESSION_RECORD_2026-07-24_H1_PUBLIC_HYDRAULICS.md#single-wave-ara-and-mirrored-te-ara-correction) available without identifying height or duration with energy.

On a separate, uniform **clock** ruler, the trough is at 2(tC − tL)/(tR − tL). Its median was **0.9925**. The median absolute distance from 1 was 0.1760, or 8.8% of a full cycle. Only **118/397** were within 5% of a cycle of the halfway time. Early and late troughs can balance in aggregate. The downward vertical was crossed on 325 of the 397 descents, a median 233 ms before the trough in those cases. This is why the choice of centre matters.

## What the first half tells us

I kept the [T483](../T483_ridge_forecast/PLAN.md) reversal rule. Confirm a low on a rebound of 0.02π radians, then issue the next-high prediction. The earlier complete rise is from the preceding low P up to L. The typical rise comes from free run 1 for each arm. No times or heights were fitted to free runs 2 or 3.

| Record | Cycles | Time error using the fall | Using the prior rise | Using the typical rise | Mirror shape | Cosine shape | Prior rise shape |
|---|---:|---:|---:|---:|---:|---:|---:|
| Free 2 | 233 | 139 ms | 112 ms | 220 ms | 4.87% | 3.95% | 5.01% |
| Free 3 | 164 | 206 ms | 112 ms | 133 ms | 5.98% | 4.76% | 4.64% |
| **Free 2 + 3** | **397** | **167 ms** | **112 ms** | **184 ms** | **5.33%** | **4.28%** | **4.86%** |
| Free 1, reference | 160 | 216 ms | 143 ms | 133 ms | 6.84% | 5.21% | 5.90% |
| Driven | 133 | 80 ms | 93 ms | 241 ms | 2.90% | 2.19% | 3.13% |

- **When.** The copied fall lost to the previous rise by 54.8 ms on average on the free comparison runs. The approximate 95% interval for this excess error was 25.3 to 84.7 ms. Four mirrored predictions had already expired by confirmation. We kept them. On average there were 343 ms from confirmation to the actual high.
- **How high.** Predicting the same signed angle as the last peak missed by 15.49° on average, compared with 22.04° for adding the previous rise's height to this trough and 19.62° using a typical rise. The mirror's height prediction is also the simple last-peak forecast. It needs no information about the detailed curve.
- **What shape.** Reading outward from the trough, we compared the two sides at 99 interior fractions of their individual durations. Each height is expressed relative to its own total rise from the trough. The mirror beat a straight ramp (8.25% error) in both comparison runs. The circular projection (1 − cos πs)/2 beat the mirror overall. Scaling time alone while preserving physical heights left 8.40° of average profile error, 37.31% when divided by each cycle's right height before averaging. Small rises can make this ratio large. The fully scaled comparison uses the answer for the second peak's time and height. It tests shape retrospectively.

[Full phase summaries by arm and run](results/phase_summary.csv)

### The middle arm merits another look

| Free 2 + 3 | Cycles | Reversed fall | Circular projection | Previous rise | Mirror closer than circular |
|---|---:|---:|---:|---:|---:|
| Arm 1 | 127 | 7.89% | 5.68% | 6.57% | 50/127 |
| Arm 2 | 123 | 3.45% | 3.94% | 4.05% | 69/123 |
| Arm 3 | 147 | 4.68% | 3.37% | 4.06% | 47/147 |

The arm-2 advantage over the circular projection is 0.33 percentage points in run 2 and 0.75 in run 3. Even free run 1 has a small advantage of 0.21. In the driven recording it reverses to a 1.08-point disadvantage. I noticed this arm after scoring. The [exploratory interval](results/shape_checks.csv) for its pooled 0.49-point gain spans −0.06 to +1.01. The middle position and the two direct connections are possible explanations. We cannot tell from this sample why it differs.

## Can a trough in one arm mirror the others?

At the confirmed low, predict each arm's angle 80 ms ahead by reflecting the requested instant about the **same** low. Across 402 free issues, including five with a local reading but no completed next peak, the triggering arm's error was 4.92° versus 9.29° holding. The other arms together missed by 19.88° versus 7.16° holding. Rebuilding both T484 sphere points from the mirrored angles and motion lost to holding on both links for every trigger arm in each free comparison run. That remains true in the pooled subset where the reflected instant stays inside the observed descending wave.

After seeing that difference I sorted the other arms by the distance in time from their latest **already confirmed** high or low to the source trough. A delayed confirmation can leave an older extreme on record. I also added a control that extends the most recent 20 ms of angular motion linearly. These exploratory comparisons use the raw arm angle.

| Other arm's known turn | Readings | Hold | Shared mirror | Linear continuation | Mirror closer than hold |
|---|---:|---:|---:|---:|---:|
| Within 20 ms | 51 | 11.83° | 3.87° | 3.75° | 49/51 |
| 21–80 ms apart | 110 | 11.03° | 13.44° | 2.67° | 43/110 |
| Over 80 ms apart | 643 | 6.13° | 22.25° | 3.52° | 98/643 |

In the closest group, 26 other arms were near a **high** when the source arm was at a **low**. In all 26 the mirror beat holding. For the 25 near another low it won 23 times. A peak and a trough can share a time of reversal even when their orientations differ. Close timing appears informative. Linear continuation was slightly better on average for the 51 readings together and also on the source arm (3.61°). The close-turn cases were selected after seeing the broader results. They include two partner readings per issue and can share physical events. This is a clue about when a mirror is reasonable, with no established advantage unique to ARA. The driven run behaved differently, with mirroring beating holding even for the distant group.

[Alignment by group](results/alignment.csv) · [Each partner and known turn](results/alignment_cases.csv) · [Both spherical links, including the first-wave subset](results/local_summary.csv)

## Does the weaker relationship move with the trigger?

This is the [previous T484 question](../T484_spherical_wave/README.md). Keep **all** confirmed turns and the 20 ms arc projected 80 ms forward. Gain is how many degrees of error the projected arc saves against holding the current sphere point. These degrees measure separation on the relationship sphere, distinct from the physical angles in the table above.

| Trigger | Free issues | Gain for 1–2 | Gain for 2–3 | Difference, 2–3 minus 1–2 |
|---|---:|---:|---:|---:|
| Arm 1 | 259 | −13.87° | +4.19° | +18.06° |
| Arm 2 | 251 | −12.83° | −1.09° | +11.74° |
| Arm 3 | 297 | +1.85° | +0.91° | −0.93° |

The predicted ordering switched in both comparison runs. The contrast changed from +23.50° to −1.07° in run 2, and from +9.68° to −0.77° in run 3. The stronger prediction failed. With arm 3 triggering, both links improved on holding. The estimated interval for the arm-3 contrast spans −3.57° to +1.79°, and the switch was absent in free run 1 and the driven run. **The large arm-1 disadvantage mostly disappeared.** A general rule that the touching link always becomes harder remains unsupported.

## Reproduction and limits

Source recordings are [Kaheman and colleagues' triple pendulum](https://doi.org/10.5281/zenodo.6633719), using the [same prepared files](../pendulum_common.py) as T483–484. These are previously explored recordings. The plans and [local hashes](results/freeze.json) document this implementation, without an external timestamp or fresh replication. The 5,000 descriptive resamples use blocks of eight events within each arm and recording. They cannot resolve dependence among arms or replace additional recordings.

Across the four runs, 1,400 triggers yielded 1,399 local forecasts with an observable endpoint. There were 695 eligible troughs and 690 complete scored waves. [Counts](results/counts.csv) · [Audit](results/audit.json). The audit reconstructed each confirmation, checked the mirror against earlier angles, repeated the angular propagation with rotation matrices and reconstructed the profile and peak errors. It also matched the T484 arm-1 control. The output files keep each trigger and cycle identifiable.

Use Python, NumPy, SciPy and Matplotlib in this directory with the earlier scripts and local data in place. For existing outputs run `python verify_halves.py results`. For a fresh directory run the following commands in order.

```sh
python predict_halves.py rerun
python score_halves.py rerun
python check_mirrors.py rerun
python verify_halves.py rerun
python figure.py rerun
```

**Next test.** On fresh recordings, lock the 20 ms coincidence window and separate high–low from low–low pairs in advance. Predict through the next 80 ms with each arm's known reversal time as well as the shared time. Keep the linear control. This would test whether giving each participant its own handover adds predictive information.
