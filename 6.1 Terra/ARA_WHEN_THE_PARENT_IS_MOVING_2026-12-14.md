# When the parent is moving

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Two waves and the unknown vector](ARA_THE_TWO_WAVES_AND_THE_UNKNOWN_VECTOR_2026-12-14.md) · [When two groups share a clock](ARA_WHEN_TWO_GROUPS_SHARE_A_CLOCK_2026-12-14.md)

**What I changed in my picture.** I used to ask whether the parent could be recovered. I now need to specify which property of it survived the cut. I can sometimes find when the children meet even when their overall travel has disappeared from the measurements. In a different record I can see the whole interval rising while the motion inside it is falling. Both fit Dylan's insistence that we need the rung and the viewpoint for a reading to have meaning.

## The Solar System and the missing heading

On 31 July, in *Review ARA core claim*, Dylan asked at 2.36 pm about the shape made by our orbit together with the direction and speed of our travel. At 3.11 pm he corrected the pairing to “Sun Phase A, Planets Phase B.” At 3.35 pm he checked whether the completed system had then been tested against the Galactic centre. At 3.41 pm he requested the earlier Earth procedure with Jupiter substituted. That sequence distinguishes three separate calculations. Git snapshot `7511123` preserves the work that evening.

### Which motions are simultaneous?

[Axiomatic T5](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L673) gives the clean symmetric case. We see two arrows P + C and P − C from the same outside frame. Averaging them recovers P. Taking half their difference recovers C. Equal lengths make P and C perpendicular. If we first subtract the common motion from both arrows, the stored pair is C and −C. Any value of P could have preceded that subtraction.

[T309](../analysis/phi_calibration/T309_GALACTIC_ORBIT_7_5_15_REPORT_2026-07-31.md#L7) and [T318](../analysis/phi_calibration/T318_JUPITER_GALACTIC_ORBIT_7_5_15_REPORT_2026-07-31.md#L7) compare the motion of **one orbit at two times**, separated by half a calibrated orbital period. They supply a Galactic vector. I reconstructed both sets of angles from the archived velocities, periods and frames. The two maxima below can occur at different times.

| Orbit | Pairs | Supplied speed in km/s | Largest angle from parent | Largest opening between branches |
|---|---:|---:|---:|---:|
| Earth | 4,566 | 230.278 | 7.5192° | 14.7260° |
| Earth | 4,566 | 248.931 | 6.9602° | 13.6357° |
| Jupiter system | 10,596 | 230.278 | 3.4064° | 6.4927° |
| Jupiter system | 10,596 | 248.931 | 3.1452° | 6.0042° |

Direction changed a little between the two supplied frames too. The 7.5° and 15° clue is close to Earth's outer envelope in the first frame. The archive already reports the sensitivity. Jupiter standing in for Earth leaves open Dylan's question about the complete collective.

[T317](../analysis/phi_calibration/T317_SOLAR_SYSTEM_BARYCENTRIC_ARA_REPORT_2026-07-31.md) makes the simultaneous cut. It takes the Sun against the combined planetary systems, weighting each vector by GM, proportional to its mass. The starting records are already relative to the Solar System centre of mass. The [raw file](../analysis/phi_calibration/data/t317/sun_horizons_raw.txt#L9) identifies DE441. These are computed ephemeris states, including dates into 2100, drawn from one solution. The [JPL Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html) describes that solution. The [JPL parameter table](https://ssd.jpl.nasa.gov/astro_par.html) gives the DE440 mass parameters used here.

All six [registered crosswalk criteria](../analysis/phi_calibration/T317_SOLAR_SYSTEM_BARYCENTRIC_ARA_PROTOCOL_v1_REGISTERED.md#L109) passed. With Pluto's system included, the median velocity reading for the Sun was 1.000000016. The weighted arrows missed direct opposition by a median of about 0.000082°. The reference frame and the near-complete mass inventory give a reason to expect this. The useful information is what varies inside the balance.

### A known contributor can move two cuts in different directions

I verified the ten raw and ten parsed file hashes and reconstructed the [five-day series](../analysis/phi_calibration/T317_SOLAR_SYSTEM_BARYCENTRIC_ARA_SERIES.csv) from the parsed vectors. For each date I compared the two inventories already in the study. Smaller *Other* means a smaller residual of the two opposing vectors.

| After adding Pluto's system | Smaller residual | Larger residual | Median before | Median after |
|---|---:|---:|---:|---:|
| Weighted velocity | 14,683 | 0 | 0.0000031154 | 0.0000016441 |
| Weighted position | 8,559 | 6,124 | 0.00015537 | 0.00014637 |

The unnormalised vector lengths gave the same counts. On 24 September 1977, one example selected after inspection, the velocity residual fell from 0.000003720 to 0.000001338 while position rose from 0.00011580 to 0.00015984. If two omitted arrows partly cancel, accounting for just one can expose the other. This gives a concrete reason that adding a real connection need not improve every reading monotonically.

The [composition record](../analysis/phi_calibration/T317_SOLAR_SYSTEM_BARYCENTRIC_ARA_COMPOSITION.csv) gives a second view. In 1982 the mean signed contributions along the collective momentum were +0.797 for Jupiter and +0.170 for Saturn. In the modelled 2030 year they were +1.378 and −0.328. A share above one is possible because another component points back. The near-1 balance at the larger rung hides very different internal arrangements.

For vectors A and B, set x_A = 2|A|/(|A|+|B|), x_B = 2−x_A and δ equal to the angle between A and −B. The stored residual is Other = 2|A+B|/(|A|+|B|). Expanding the squared length gives

**Other² = (x_A − x_B)² + 4 x_A x_B sin²(δ/2).**

I checked the identity across the stored epochs. Even at x_A = x_B = 1, a directional miss leaves a residual. This is one place where I can put numbers on two distinct kinds of mismatch. Neither term alone gives a percentage of hidden matter or a literal share of distortion.

### What did the Galactic calculation recover?

[The last step of T317](../analysis/phi_calibration/t317_solar_system_barycentric_ara.py#L659) adds the external velocity P to the residual internal velocity R, then compares the result with P. The difference is (P + R) − P = R. I reproduced the deviations for all dates without supplying a Galactic vector to that calculation. Their median was about 0.00002051 m/s. This gives a precise check on internal balance. The common Galactic heading was supplied, as the original report explains. Estimating an unknown shared velocity would require a measurement that still carries it.

## Two displaced markers can locate a centre

On 11 August Dylan questioned the rung used for the dusk example and later asked what the parent was. [T354](../analysis/irrationality_path_calibration/T354_IRRATIONALITY_PARENT_RIDGE_CENTRE_REPORT_2026-08-11.md) passed 1 of 6 checks. The two directions missed on different sides of the transition. A [post-result inspection](../analysis/irrationality_path_calibration/T354_IRRATIONALITY_PARENT_RIDGE_CENTRE_POSTHOC_DIRECTION_PAIR_AUDIT.md) suggested pairing the marks. [T355](../analysis/irrationality_path_calibration/T355_IRRATIONALITY_RELATIONAL_PARENT_RIDGE_REPORT_2026-08-11.md) then tested the midpoint on constructed histories, including asymmetric ones. The [generator](../analysis/irrationality_path_calibration/t355_irrationality_relational_parent_ridge.py#L254) gives both paths a common centre. The [reading rule](../analysis/irrationality_path_calibration/t354_irrationality_parent_ridge_centre.py#L126) sees the paths, including their later portions.

For asymmetric pair `q19:d59:t288:r0` the known transition is at state 1376. The [saved directional readings](../analysis/irrationality_path_calibration/T355_IRRATIONALITY_RELATIONAL_PARENT_RIDGE_PAIRS.csv) show why this worked.

| Observer window | First mark | Opposing mark | Midpoint |
|---:|---:|---:|---:|
| 128 | 1600.00 | 1165.81 | 1382.90 |
| 512 | 1768.04 | 994.55 | 1381.29 |

The two readings moved about 170 states each while the midpoint moved 1.61. Across the 72 asymmetric cases, taking each case's median over four windows first, the median absolute error was 6.67 states for the pair, 389.46 for the better single mark and 290.92 for a mismatched pair. The six calibration criteria passed. This is a real success at locating an imposed common centre. It still requires a way to recognise a suitable partnership in nature.

## One rising interval can contain a falling child

[The June detector](../analysis/pendulum_scripts/PENDULUM_ARA_RESULT.md#L46) was intended to pick out large swings while suppressing tiny fluctuations. The [June code](../analysis/pendulum_scripts/02_leadership_rung_dominance.py#L23) and [August detector](../analysis/pendulum_scripts/t356_plain_ara_physical_parent_ridge.py#L32) use a prominence of 0.02π radians and about 0.533 seconds between retained peaks of the same type. Maxima and minima are filtered separately. August uses a different sampling interval and rounds the spacing in samples. A retained pair can span more than one local reversal.

[T356's frozen rule](../analysis/pendulum_scripts/T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_PROTOCOL_v1_FROZEN.md#L9) is simple. Given two opposite reversals, estimate the time of fastest motion as halfway between them. Check against the largest absolute angular velocity inside the interval. This is retrospective location given the end of the swing. The direction label compares the two endpoint angles. A high speed in either direction earns credit.

![Two intervals from arm 1 in run 2. Both end higher in angle, both turn twice inside, and both have negative angular velocity at halfway. The fastest motion occurs on different branches.](T356_Two_turns_inside_one_swing_2026-12-14.png)

I chose these examples after reading the [saved events](../analysis/pendulum_scripts/T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_EVENTS.csv). Angles are radians relative to the circular mean. Times below are seconds on the same recorded clock. Both traces come from [Kaheman and colleagues’ experimental data](https://zenodo.org/records/6633719), free triple pendulum, run 2, arm 1.

| Event | Endpoints and inner turns in time order | Outer midpoint | Inner falling midpoint | Fastest motion |
|---|---|---:|---:|---:|
| 273 | −0.474 → +0.056 → −0.306 → +0.727 | 0.5990 | 0.5705 | 0.8070, rising |
| 293 | −0.019 → +0.185 → −0.168 → +0.041 | 13.0444 | 13.0439 | 13.0489, falling |

In 293 the inner turn times were 12.9399 and 13.1479. **The two midpoints are half a millisecond apart.** The broader angle change is positive, the inner change negative, and the speed at halfway is 99.25% of the interval maximum. In 273 the inner times were 0.481 and 0.660. The outer midpoint lands on the fall again. This time the largest speed is on the later rise and the midpoint retains only 48.70%. The inner midpoints are my descriptive arithmetic on those two examples, outside the frozen score. These are two time windows on one arm. Calling the smaller one a child is an ARA interpretation.

### How often was the label ambiguous?

I recovered the existing endpoints, target times, midpoint errors and retained speeds from the stored angle and velocity channels. I left the event list fixed, then counted inner turns clearing the same prominence threshold without the spacing rule. Separately I compared the signed midpoint velocity with the net angle change.

| Original set | Intervals | Additional prominent turns inside | Opposite direction at halfway | Both |
|---|---:|---:|---:|---:|
| Free triple | 905 | 55 | 88 | 52 |
| Driven triple | 266 | 0 | 2 | 0 |
| Free double | 2,109 | 101 | 126 | 99 |

Of 196 free triple intervals with a timing miss of at least one quarter of the interval, 47 had additional prominent turns and **149 did not**. The detector issue explains why the label can be ambiguous. It cannot explain away the whole tail. I did not exclude any reading or change the score.

- [Free triple](../analysis/pendulum_scripts/T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_REPORT_2026-08-11.md) passed 5/7. Median timing error was 8.52% of the interval and the 95th percentile was 31.01%. Only 4 of 9 run/arm groups cleared the 12% median threshold, with 8 required. Median speed retained was 90.56%. The driven transfer had median error 3.69% and retained 96.69%.
- [Double pendulum](../analysis/pendulum_scripts/T356_PHYSICAL_RUNG_DIAGNOSTIC_REPORT_2026-08-11.md) passed 4/5. Timing improved from 2.92% to 1.45% on the deeper arm. Its retained speed was slightly lower, 97.88% against 98.45%. Both frozen verdicts remain unsupported.

## Which clock did the cart supply?

The [driven study](../analysis/pendulum_scripts/PENDULUM_DRIVEN_ARA_RESULT.md#L7) correctly flags a missing channel. In the local driven files both singles carry cart distance and velocity. Neither double nor the triple contains those fields. I reproduced the [full-record periods](../analysis/pendulum_viz/build_driven_data.py#L26) of 1.556 s for each driven triple arm and 2.128 s for the cart in the first driven single. This establishes a shared triple response. The single apparatus recording cannot supply a missing measurement of the triple cart's trajectory.

[Line 27](../analysis/pendulum_scripts/PENDULUM_DRIVEN_ARA_RESULT.md#L27) describes gain near 1.5 and near opposition, while [the later table](../analysis/pendulum_scripts/PENDULUM_DRIVEN_ARA_RESULT.md#L33) describes gain 1.07 and almost aligned phases. The [saved transfer calculation](../analysis/pendulum_viz/transfer_add.py#L9) reproduces 1.073 rad/m, −0.267° for the single cart to arm, then 1.240, +2.094° and 1.293, +2.305° between the triple arms. The cart and arm gains have different units. The transfer calculation uses shorter spectral windows and a nearby grid point, 0.49745 Hz for the single and 0.68051 Hz for the triple. Those are different from the full-record peaks. I found no saved calculation establishing the near-opposition statement for the same channels at the same frequency.

## How to reproduce this reading

[Read-only verification script](verify_ara_parent_motion_2026_12_14.py) uses the existing data in this workspace. Run it from the repository with the local verification environment.

```powershell
& '..\..\.venv_ara_verify\Scripts\python.exe' -B -X utf8 '6.1 Terra/verify_ara_parent_motion_2026_12_14.py'
```

Optional arguments are `orbit`, `ridge` or `wave`. The double-pendulum replay also uses the workspace's external_data folder. The T355 check starts with saved directional estimates. The T361 check verifies raw inputs and archived scoring, documented in [the oscillator reading](ARA_WHEN_TWO_GROUPS_SHARE_A_CLOCK_2026-12-14.md). All extra counts here are descriptive checks of existing material. The original tests, ledgers and verdicts are unchanged.
