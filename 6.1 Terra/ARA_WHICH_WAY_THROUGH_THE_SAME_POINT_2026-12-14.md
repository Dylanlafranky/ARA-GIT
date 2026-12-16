# Which way through the same point?

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Moving parent](ARA_WHEN_THE_PARENT_IS_MOVING_2026-12-14.md) · [Follow-up list](ARA_CORRECTIONS_AND_FOLLOW_UP.md)

## What Dylan added

The sphere can be used to ask several different questions. Dylan mentioned gathering sections through one identity, mapping where its shape departs from a reference, inferring the other half from relationships already known, and locating ourselves within an ongoing reaction. The right partner for a reading depends on which question we are asking.

I picture a surveyor on Earth. A local arc together with an assumed spherical reference lets the surveyor continue the curvature around the far side. The arc alone leaves the far side's mountains unknown. A series of sections can show where the real surface departs from that continuation. Explaining a particular mountain still calls for information about what acted there. Earth's spin and orbit help put observations in a common frame and give us clocks.

The same distinction applies to time. For a vertical stick on level ground, two identical shadow lengths can go with the Sun climbing or descending. Watching whether the shadow is shortening or lengthening distinguishes the two passages away from a turning point. Measuring the stick's height more accurately would improve the elevation estimate and still leave that ambiguity intact. **The useful second cut is the one on which the two possible histories differ.**

The [July ant-farm discussion](../FableConvo/POTENTIAL_THREAD_ARA_SPHERICAL_TOMOGRAPHY_2026-07-23.md#L8) concerns the sections. The [orbital calculation](ARA_WHAT_A_SECOND_CUT_REVEALS_2026-12-13.md#L38) gives an exact example of completing a known shape. A distance can occur twice in an orbit. Radial motion distinguishes the inbound and outbound passages. The [pendulum](ARA_WHEN_THE_PARENT_IS_MOVING_2026-12-14.md) explains why we also need to say *over which interval* we mean rising.

## Waking and sleeping

Dylan's example ties two questions together. Knowing a pattern repeats gives us a rough expectation of the next handover. To locate the current observation within that pattern we need a relationship to the cycle's history. A handover can simultaneously be the end of a stretch of wakefulness and the beginning of sleep. A larger disruption can alter the timing or interrupt repetition altogether.

The archive already contains a particularly clean illustration. The [sleep chart](../archive/early_visualizations/sleep_cycle_analysis.html#L716) traces back through Git to `ab82886` on 20 April. In the chart the model's sleep pressure S builds for 16 hours, then declines over the next eight. Borbély's [two-process account](https://onlinelibrary.wiley.com/doi/full/10.1111/jsr.13598) distinguishes sleep pressure and the circadian clock. The [model overview](https://pubmed.ncbi.nlm.nih.gov/10607028/) describes the rise and fall. The example here uses the notebook's own illustrative parameters.

I picked **S = 0.50** because it is a labelled level on this plot. It is a pressure coordinate on the chart's own scale, with no special status as an ARA landmark. Solving its two curves continuously between plotted points gives the following.

| Where the same level occurs | Elapsed time from that handover | Rate of change per hour |
|---|---:|---:|
| During waking, as pressure rises | 9 h 39 min after waking | +0.0275 |
| During sleep, as pressure falls | 42 min after sleep begins | −0.1750 |

For the rising side the chart uses S = 1 − 0.85 exp(−t/18.2). At 16 hours it reaches 0.647124. On the returning side it uses S = 0.15 + (0.647124 − 0.15) exp(−t/2), with time restarted at sleep onset. The two passages have opposite slopes and different speeds. The chart supplies the handover times. This is a worked illustration of the ambiguity. It provides no measured prediction of when a person falls asleep.

Two other files address different questions.

- [Script 64](../archive/numbered_tests/64_sleep_consciousness_ara.py#L384), in Git by 21 April, labels its fourth check “descent then ascent”. It checks only the descending list 1.59, 1.43, 1.20, 1.00. The stage values are supplied. The following 16/8 = 2 is an ordinary duration ratio. If we instead allocate two units over the full 24 hours in proportion to duration, the shares are 4/3 and 2/3. None of these readings alone locates the observer in the day.
- The [29 May heart study](../HEART_TIME_SINGULARITY_CEILING_RESULT.md#L3) examined how far ahead heart intervals could be forecast in different records labelled asleep and awake. It had two records per group. It did not trace a single person's transition in both directions.

## One reaction, five readings of direction

In *Review ARA core claim* on 12 August, Dylan distinguished movement from tension at 12.39 pm, pointed out at 2.47 pm that a reaction could occupy just one child quadrant, then proposed at 3.46 pm that smaller tension children might move before the parents. Those are separate choices of measured identity, part of the cycle and timing. The August scripts are preserved in Git snapshot `58a1e91`.

[T362](../analysis/irrationality_path_calibration/T362_LAB_FAULT_IRRATIONALITY_DI_ARA_REPORT_2026-08-12.md) used stress and movement. [T363](../analysis/irrationality_path_calibration/T363_FAULT_TENSION_IRRATIONALITY_DI_ARA_REPORT_2026-08-12.md) used stored tension and the recent balance of stress increases and decreases. Both complete claims failed. [T364](../analysis/irrationality_path_calibration/T364_FAULT_TENSION_CHILD_QUADRANT_HANDOVER_REPORT_2026-08-12.md) zoomed in on the active child and passed four descriptive checks after the archive was open. It selected the upward crossing [nearest the known displacement marker](../analysis/irrationality_path_calibration/t364_fault_tension_child_quadrant_handover.py#L71). T365 separately specified an [alarm rule](../analysis/irrationality_path_calibration/t365_fault_tension_scale_ladder_forecast.py#L78) without using that marker to generate its alarm.

### The same instant in T365

I traced the [saved readings](../analysis/irrationality_path_calibration/T365_FAULT_TENSION_SCALE_LADDER_FORECAST_DENSE_TIMESERIES.csv#L22109) back to [Event 101's two-millisecond averages](../analysis/irrationality_path_calibration/T362_SOURCE_EVENT101_QA_2MS.npz). At 7774.66437 s the alarm first fired. All five storage readings were exactly 2 because the [calculation](../analysis/irrationality_path_calibration/t365_fault_tension_scale_ladder_forecast.py#L50) caps the scale at the 95th percentile of each rung's calibration history. The five smoothed stresses were different. Each rung applies its own trailing smoothing before measuring recent changes.

| Rung | Smoothing | Transfer interval | Change in smoothed stress, MPa | Storage x_S | Transfer x_F |
|---|---:|---:|---:|---:|---:|
| Grandchild | 6 ms | 26 ms | −0.048342 | 2 | 1.490 |
| Child | 10 ms | 50 ms | −0.030375 | 2 | 1.369 |
| Current | 20 ms | 100 ms | +0.001191 | 2 | 0.968 |
| Parent | 40 ms | 200 ms | +0.005791 | 2 | 0.744 |
| Grandparent | 80 ms | 400 ms | +0.004076 | 2 | 0.714 |

The two shortest views already showed net release. The longer three still showed net accumulation, with the current rung close to balance. This is an observable instance of opposite answers at one timestamp. The smoothed stress and the direction both come from the same sensor. A second physical channel, displacement, provides a separate timing marker.

**Why that works.** Call the total increases A and the magnitude of the decreases R over the selected interval. The smoothed stress change is A − R. Total travel up and down is A + R. For nonzero travel,

**x_F = 2R/(A + R) = 1 − change / total travel.**

This tells us exactly which relationship gives the direction. Above 1 means more release, below 1 means more accumulation. Reversing the traversal exchanges them. At 1 there is an ambiguity to retain. Equal nonzero activity in both directions gives 1, and the code also assigns 1 when activity is effectively zero. The additional reading that distinguishes an active balance from stillness is A + R. The locally expanded handover h is a separate quantity comparing the excesses of storage and transfer above 1.

The five views overlap and use successively longer averaging periods. Such averages can themselves delay a response. An ordered set of crossings on this trace leaves the physical propagation time between scales unresolved.

### What the child's 0.5 meant here

At the two samples bracketing the alarm, child storage x_S was capped at 2. Substituting that value in the [local handover formula](../analysis/irrationality_path_calibration/t365_fault_tension_scale_ladder_forecast.py#L59) gives h = 2(x_F − 1)/x_F. Setting h = 0.5 then gives x_F = 4/3. Since x_F = 2R/(A + R), **the child half-ridge here means R = 2A**. Two thirds of the total movement in the smoothed stress is release.

The [two recorded rows](../analysis/irrationality_path_calibration/T365_FAULT_TENSION_SCALE_LADDER_FORECAST_DENSE_TIMESERIES.csv#L22108) move from 61.24% to 68.43% release, or h = 0.367 to 0.539. The threshold sits between those samples. This is a conditional algebraic consequence of the selected geometry and the storage cap. If x_S falls below 2, the same h = 0.5 instead requires x_F = 1 + (x_S − 1)/3. Quoting 2 to 1 without the storage condition would lose the very relationship we need to specify.

### What “early” meant

The displacement marker is the [largest positive step between successive two-millisecond averages](../analysis/irrationality_path_calibration/t365_fault_tension_scale_ladder_forecast.py#L220). At the alarm the displacement had already changed by +0.306 µm from the preceding bin. Seven bins later it made its largest step, +34.866 µm. **The alarm preceded that largest step by 14 ms.** No onset of first motion was established here.

The [binning script](../analysis/irrationality_path_calibration/inspect_t362_synced_event.py#L21) dates each average at the block centre. The last raw sample enters 0.998 ms after the label. This applies to both channels, preserving the seven-bin separation. For any real-time claim, date data availability at the end of each block and distinguish the time of a large step from when it can be identified as the largest.

### Every upward crossing

The [protocol](../analysis/irrationality_path_calibration/T365_FAULT_TENSION_SCALE_LADDER_FORECAST_PROTOCOL_v1_FROZEN.md#L102) requested all holdout crossings. The [saved landmark table](../analysis/irrationality_path_calibration/T365_FAULT_TENSION_SCALE_LADDER_FORECAST_DENSE_LANDMARKS.csv) reports the nearest one per rung and landmark, selected within 250 bins of the marker. I extracted [all 83 upward crossings](T365_all_holdout_crossings_2026-12-14.csv) from the existing traces without changing a threshold. The extra columns identify the original 15 selections and the alarm time.

| Child handover h | Grandchild | Child | Current | Parent | Grandparent |
|---|---:|---:|---:|---:|---:|
| 0.50 | 61 | 1 | 6 | 4 | 1 |
| 0.75 | 1 | 1 | 1 | 1 | 1 |
| 1.00 | 1 | 1 | 1 | 1 | 1 |

There were 61 smaller approaches, one qualifying child half-ridge crossing and one combined alarm. An individual crossing is not itself a false alarm. The child crossing is required by the rule. On this recording it already isolates the one sample, so the extra conditions had no other qualifying child crossing to reject.

I reproduced all 15 [replication event readings](../analysis/irrationality_path_calibration/T365_FAULT_TENSION_SCALE_LADDER_FORECAST_REPLICATION_EVENTS.csv) from the supplied stress extracts and stored scales. Five fluid events showed the grandchild half-ridge by the current full ridge, two had the complete three-rung order, and three had alarms that covered the drop. None of the ten dry records produced a qualifying alarm. The [repeated-order gate failed](../analysis/irrationality_path_calibration/T365_FAULT_TENSION_SCALE_LADDER_FORECAST_FROZEN_GATES.csv). The replication markers came from stress itself.

The comparison across versions needs care. T364's [replication windows](../analysis/irrationality_path_calibration/t364_fault_tension_child_quadrant_handover.py#L38) were 31 and 101 rows. T365's [current rung](../analysis/irrationality_path_calibration/t365_fault_tension_scale_ladder_forecast.py#L22) uses 10 and 50 rows there, matching the dense calculation's bin counts. In the first fluid event the local crossing therefore has two reported locations, −9 and −32 rows. Avoid treating both as the same measurement.

## What the acoustic work adds

At 5.07 pm on 12 August Dylan asked whether earlier acoustic bouts were connections breaking before the larger collapse. That is a question about what each event is part of. At 6.09 pm he asked about structure forming before a larger event.

- [T366](../analysis/irrationality_path_calibration/T366_ACOUSTIC_CHILD_LADDER_REPORT_2026-08-12.md#L33) labelled one of 32 acoustic bouts in Wgn23 as associated with the large stress drop. It led by 0.5976 s. The other 31 occurred too early for that target. Their role in individual local failures is unresolved. A detector covering 54.3% of comparison markers cannot identify the larger event reliably here.
- [T367](../analysis/irrationality_path_calibration/T367_GRANITE_PREFORMATION_LAYER_REPORT_2026-08-12.md#L14) looked for tightening before isolated acoustic bursts. On the development records three proposed differences went negative and two were zero. All five weights were inactive. The 59 holdout events were identified, but the combined rule stopped before scoring. There is no measured zero accuracy for that unformed score.

## What to retain

For a future reading, specify the whole, the measured quantity and what endpoint counts as a handover. Ask what another cut would show differently on the two possible passages. Preserve the native scale and activity before compressing them, and record when the information actually became available. When describing a distortion, distinguish the observed deviation, the assumed reference and the evidence linking it to a particular influence.

[Verification script](verify_ara_direction_2026_12_14.py) starts from the archived binned Event 101 and the replication extracts. It checks all five T365 series and alarms, the selected landmarks, replication order and selected T366/T367 counts. I also inspected the T362–T367 protocols, scripts and reports. No additional trial, fitted threshold or change to a frozen verdict was made.
