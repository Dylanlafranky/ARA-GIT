# A shared direction and two clocks

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Points to revisit](ARA_CORRECTIONS_AND_FOLLOW_UP.md#the-clock-in-t448-and-t449)

**Reading position.** This follows the Brisbane conversation on 29 August 2026 through T450A. Git commit `ed05a13` contains the analyses and original comparison tables. Later work appears in earlier Terra notes where I followed a particular question forward.

**The finding I would keep.** Two individuals can move in a similar direction from different starting points. Even within one individual, movement along that direction can take it farther from a fixed destination. In the existing T448 and T448B records, both things happen together in 53 of 94 matched hours. On the shorter clock, two opposite local movements can also sit inside one step of a larger trajectory.

## Where the question changed

I followed Dylan's conversation with Sol, *Review ARA core claim*, on 29 August.

- **9.34–9.55 am.** Dylan recalled the original search for three readings, distinguished a third observation from the difference of two, and proposed looking for the influence of a larger shape through its shadow.
- **11.45–11.48 am.** After the drone example, he clarified the idea of intersecting views and asked for a study of individual lifecycles.
- **1.21–1.53 pm.** After the first point and direction results, he said he expected a gradient, questioned the universal destination and asked for two children on the same or demonstrably coupled scale. This clarification followed the first scores. It should not be credited as a prior prediction of those scores.
- **3.21–3.31 pm.** Dylan asked what actually happened at a local inversion. He suggested the analogy of walking speed declining in a human. The ability to move could be changing on its own schedule within the life of the whole.
- **3.46–5.10 pm.** He asked how those events overlap across scales, leading to the pose inventory and the T450A scale comparison. By 7.10 pm he was asking what a completed lifetime could reveal if read backwards from the endpoint.

## What the drone and the fly have in common

[T447](<../analysis/irrationality_di_ara/T447_hidden_sphere_shadow/results/T447_FINDINGS.md>) has a known constraint. For a unit quaternion, the first three components determine the magnitude of the fourth through $|w|=\sqrt{1-x^2-y^2-z^2}$. Adding $x-y$ to $x,y$ gives no extra degree of freedom. The raw-record mean absolute error was about 0.00000175. Normalizing with all four components beforehand makes the answer exact by construction. The primary hidden component never crossed zero during this flight, leaving the sign-change question open. See the [earlier check](ARA_FRAMEWORK_REVIEW_2026-12-13.md).

[T448](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/FROZEN_PROTOCOL.md>) has a different constraint. Four resolved behavioural shares add to one. Three coordinates can describe that composition. The [hourly calculation](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/remote_behavior_aggregate.py>) compares movement with grooming, those two with proboscis activity, and the geometric mean of all three with idle time. These are three log ratios. Each of the three two-dimensional views shares coordinates with the other views. Having enough coordinates to represent the measured behaviour still leaves the shape of a lifetime to be learned.

The [original study](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1012753) already reports increasing idle time and weakening daily patterns. The ARA question here is whether a particular point or a direction derived from one set of records carries over to another. The [source index](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/source/analysis_data_index.csv>) records collapse and death separately. In 14 of the 16 comparison individuals those hours differ. The timing below uses **recorded collapse**.

## Same hours, different questions

[T448's point calculation](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/analyze_lifecycle_geometry.py>) measures distance to a common reference derived from the last six hours before collapse in 31 development individuals. [T448B](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/analyze_directional_followup.py>) instead takes each individual's change over 24 hours and projects it onto a direction learned from the development group. The [follow-up protocol](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/T448B_FROZEN_DIRECTIONAL_FOLLOWUP.md>) records that T448 had already failed. The same 16 comparison individuals supplied both sets of results. Their first results informed the choice to ask the second question.

I joined the [distance pairs](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/results/T448_holdout_24h_pairs.csv>) to the [directional states](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/results/T448B_24h_directional_states.csv>) using source filename and hour index. All 94 final-hour pairs matched. Each comparison uses the same individual at the same clock hour the previous day. There were no distance ties.

| Relative to 24 hours earlier | Along the learned direction | Opposed or perpendicular | Total |
|---|---:|---:|---:|
| Nearer to the reference | 26 | 11 | 37 |
| Farther from the reference | **53** | 4 | 57 |
| Total | 79 | 15 | 94 |

[Inspect the 94 joined comparisons](<T448_point_and_direction_2026-12-14.csv>). The final columns record whether the distance decreased and whether the projection was positive. The 84% figure describes 79 hourly comparisons, with repeated observations per individual. It is not a probability of death or a count of independent individuals.

The distinction is visible in the recording ending in `flid32.h5`. At hour index 28 its distance to the reference grew from 0.321 to 0.413 compared with the previous day. The direction cosine was +0.930. All six of this individual's final comparisons were farther out while pointing along the learned direction. The recording has file ID 32 and index ID 33. Both identifiers are preserved.

Even a very simple geometry permits this. If the starting point is $p$, the reference is $c$ and the movement is $v$, the change in squared distance is $2(p-c)\cdot v+\|v\|^2$. Agreement with a shared direction puts no fixed sign on that expression. It matters where the individual started. This is why the table supports keeping direction and location separate. It does not identify a hidden sphere or show that everyone passed through the reference.

There is an important limit to the three-cut result. The learned unit direction has components approximately −0.148, +0.006 and −0.989. Most of it lies on the participation versus idle axis. In the [saved comparison](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/results/T448B_RESULT.json>) that axis alone ranked final versus earlier hours slightly better than all three combined, 0.712 versus 0.703 AUROC. T448's point score used a different comparison group, so its 0.397 AUROC should not be subtracted from 0.703 as a direct improvement.

## How a colour can look pure

**Dylan's 14 December clarification.** The red–yellow example says that a clean view of the identity can still show both phases. The gradient is present before any extra distortion. The study's behavioural scale gives an example of how a display can hide a small contribution.

In the [original hourly table](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/results/T448_hourly_states_with_geometry.csv>), recording `20220418_cam2_flid38.h5` (index ID 39), hour index 71, has 99.4985% idle, 0.3711% traversal and 0.1305% grooming among resolved observations. The [underlying shares](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/remote_behavior_aggregate.py>) exclude 0.5447% of all frames as unresolved in this hour. Its midpoint is 0.5 hours before indexed collapse and 5.5 hours before recorded death.

The participation versus quiescence coordinate was −1.34833 after centring and scaling. The [display conversion at lines 135–140](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/analyze_lifecycle_geometry.py>) multiplies by 0.9, adds 1 and restricts the result to 0–2. That turns −0.21350 into **0**. Here the low end means more idle relative to the combined activity measure. These display numbers are not linear phase percentages. T448 and T448B calculated distance and direction using the underlying standardized values, so the display limit did not erase that information from their scores.

The same display can also leave the extreme. In `20220418_cam1_flid35.h5` the last three recorded pre-collapse hours show 0, 0.279 and 0.432 in sequence. A displayed extreme need not be irreversible. These examples illustrate a measurement issue. The proposal that some individuals physically get closer to an ARA singularity than others remains open.

## When the children exchange, where is the parent?

[T449](<../analysis/irrationality_di_ara/T449_time_facing_children/T449_FINDINGS.md>) compares staying in the same state with the variability of what comes next. It builds both readings from the same ten-minute behavioural history. In 16 of 16 comparison individuals, changes in the two readings were inversely correlated at zero lag. The median correlation was modest at −0.136. Only 48.1% of the ten-minute windows met eligibility criteria across the full recording set.

The [later breakdown](<../analysis/irrationality_di_ara/T449_time_facing_children/analyze_posthoc_geometry.py>) keeps both the average of the standardized readings and half their difference. With $M=(z_A+z_B)/2$ and $D=(z_A-z_B)/2$ we can recover $z_A=M+D$ and $z_B=M-D$. That is a useful rotation and scaling of two measurements. It creates no third observation.

- **Which child is ahead?** A change of sign in $D$ records an exchange. The archive has 1,607 such changes in 4,259 adjacent eligible pairs in the comparison group. The [event review](<../analysis/irrationality_di_ara/T449_time_facing_children/analyze_inversion_events.py>) associates them with local changes in activity and idling. These outcomes share the underlying behaviour record.
- **How is the pair moving together?** Across the available final 72 hours, the average $M$ tended to fall toward collapse in 15 of 16 individuals. Its median rank correlation with hours remaining was 0.365. For $D$ it was 0.049. This exploratory pattern is consistent with a slow change in the whole while the children keep exchanging places. The two directions of exchange do not identify a one-way lifecycle transition.

## What the hourly score measures

One more level of nesting is easy to miss. Let $s_h$ be the hourly state projected on the learned T448B direction. The saved hourly progress is $P_h=s_h-s_{h-24}$. The T449 response at a pair of adjacent hours is

$$
P_{h+1}-P_h=(s_{h+1}-s_h)-(s_{h-23}-s_{h-24}).
$$

In words, **how different was this hour's movement from the same step yesterday?** It is a comparison between two changes. That makes it a particularly clear example of a relationship becoming the next thing measured.

In the first two [response rows](<../analysis/irrationality_di_ara/T449_time_facing_children/results/T449_exchange_parent_response.csv>), the same recording switches from traversal to retention and back again. The ten-minute windows have midpoints 24 hours 55 minutes and 25 hours 5 minutes into the recording. Both switches are assigned the same pair of hourly points, centred at 24 hours 30 minutes and 25 hours 30 minutes. The projected step today was +0.55275 and yesterday's was −0.02456. Both switches receive the identical parent change of **+0.57731**.

I traced every response back to the [hourly states](<../analysis/irrationality_di_ara/T448_fruitfly_lifecycle_tomography/results/T448B_24h_directional_states.csv>) using the [matching code, lines 187–207](<../analysis/irrationality_di_ara/T449_time_facing_children/analyze_time_children.py>). The routine takes the closest hourly midpoints on either side of the child's midpoint. Every ten-minute window involved belongs to one of those hours.

| Where the two child windows fall | Recorded exchanges |
|---|---:|
| Both in the hour labelled before | 693 |
| One in each hour | 218 |
| Both in the hour labelled after | 419 |
| Total | 1,330 |

The 1,330 rows use **702 distinct pairs of hourly readings**. Of those pairs, 373 receive exchanges in both directions. The hours also overlap across neighbouring pairs. In 637 rows the current child contributes to the hour called “after”. That hour cannot demonstrate an entirely subsequent response.

[Inspect the exchange-to-hour lookup](<T449_exchange_to_hour_lookup_2026-12-14.csv>). Each row preserves the original exchange and shows the two hour indices and all exchanges sharing them. This is useful for studying nesting. The [frozen Q3 question](<../analysis/irrationality_di_ara/T449_time_facing_children/FROZEN_PROTOCOL.md>) asked about the hour following versus the hour preceding an exchange. The stored comparison answers a narrower question about movement across surrounding hourly midpoints. Keep the recorded Q3 failure. The stronger timing claim remains unresolved.

The reversal check also deserves a precise label. The code reverses the indices of both **already computed** ten-minute histories. Both first differences reverse sign and their order reverses. The correlation at lag $k$ must then match the original at $-k$ on the corresponding pairs. Across the [original](<../analysis/irrationality_di_ara/T449_time_facing_children/results/T449_holdout_fly_lags.csv>) and [reversed](<../analysis/irrationality_di_ara/T449_time_facing_children/results/T449_reversed_holdout_fly_lags.csv>) tables, all 400 pair counts match after reflection. The 338 finite correlations agree to within $2\times10^{-16}$. That is an indexing check. It cannot independently establish a physical arrow of time. The zero-lag peak and failed directional gate remain as reported.

## Did a finer cut supply the missing rung?

[T450A's correction record](<../analysis/irrationality_di_ara/T450_multiscale_event_web/T450A_SELECTION_CORRECTION.md>) is worth retaining for January. Several unrelated features appeared to favour the same two scales in the development data. The team found similar choices after scrambling time and corrected the selection procedure before opening the comparison pose records. It preserved the first result and the reason for the revision.

Only a tentative body span scale near 0.64 seconds survived development. [Neither of the two later individuals supported that frozen choice](<../analysis/irrationality_di_ara/T450_multiscale_event_web/results/T450A_holdout_transfer.csv>). Movement speed appeared in the neighbourhood for both, but the measured feature had changed. The [original conclusion](<../analysis/irrationality_di_ara/T450_multiscale_event_web/T450A_FINDINGS.md>) stands. There is no established universal rung in these short segments.

**What I would carry forward.** Keep the current position, direction of change, shared movement of the pair and ordering of events separate. This archive shows why a local handover can be real even when its ability to locate the larger transition remains open. The two CSV files are lookups reconstructed from saved rows. I did not change a score, run a new experiment or edit the source studies.
