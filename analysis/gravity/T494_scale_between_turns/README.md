# T494 · How much scale is in the gap between two turns?

18 December 2026, Brisbane · Dylan connected the [two flyby handovers](../T493_gravity_assists/README.md) with the earlier [Sun–Earth–Moon scale calculation](../earth_moon_sun_2026-12-17/README.md#when-speed-gives-relative-scale). Terra chose the measurements, the additional cases and the checks. [Initial plan](PLAN.md) · [Equations and replay](METHOD.md) · [Research record](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**The same broad idea worked through a different geometric condition.** A turn in a ratio gives equal fractional rates. A reversal of orbital energy exchange gives a right angle. Between the two flyby events we can track movement along a known direction. That supplies enough information to reconstruct the distance from Earth's centre. The delay in minutes alone leaves the length undetermined.

![Two projected passes showing the distance inferred from the spacecraft's movement along Earth's orbital direction](turns.png)

The black curve tracks the craft from the local speed peak to the estimated change of flow between Earth and the craft. Earth is the bottom point. The axes are chosen so that Earth's orbital velocity at the second event points right. The orange segment measures how much of the displacement lay along that axis, with the sign omitted in the drawing. At the second event the craft lies on the dashed perpendicular in this projection. The initial direction of the pull then gives the teal length. Each panel has its own length scale. [Figure code](figure.py)

## What the five flybys gave us

I first gave the estimator only the time stamps and velocity vectors in kilometres per second. The positions were held out of the calculation. The dates and earlier Juno and BepiColombo results were known. I then ran the same rule on all three [Rosetta Earth passes](https://www.esa.int/ESA_Multimedia/Images/2007/11/Rosetta_closes_in_on_Earth). All distances below are from Earth's **centre**. The reference is the interpolated JPL closest distance.

| Visit | Gap from T493 geometry | Estimated distance | JPL reference | Signed error |
|---|---:|---:|---:|---:|
| Juno | 7.69 min | 6,932.68 km | 6,932.49 km | +0.0027% |
| BepiColombo | 57.09 min | 19,056.72 km | 19,064.09 km | −0.0386% |
| Rosetta 2005 | 11.59 min | 8,331.83 km | 8,332.44 km | −0.0073% |
| Rosetta 2007 | 28.31 min | 11,683.45 km | 11,677.62 km | +0.0499% |
| Rosetta 2009 | 10.27 min | 8,857.15 km | 8,858.61 km | −0.0165% |

The gap column uses the position-based events, shown for comparison. The estimator located its own two times from velocity data. It used the local speed maximum and the reversal of the acceleration component along Earth's motion. The speed peak differed from closest approach by up to 0.45 seconds. The second event differed from its T493 reference by up to 1.07 seconds. [Motion estimates](estimates.csv) · [Positions opened for scoring](comparison.csv)

**How the scale changed during the gap.** Juno's Earth distance grew by 31.15% and BepiColombo's by 46.19% in the reference trajectories. The velocity estimates gave 31.10% and 46.20%. On G1's spherical measure of Connection, strength per unit distance falls with the cube of distance. It therefore fell to 44.33% and 32.01% of its closest value respectively. That translation assumes the inverse-cube relationship.

**How the scales compare across the visits.** The two delays differ by a factor of 7.42. The two closest distances differ by a factor of 2.74996. The motion estimate gave 2.74882. With the actual Earth–Sun length supplied on each date, the estimated outer-to-inner ratios were 21,550.88 for Juno and 7,864.95 for BepiColombo, against 21,551.46 and 7,861.91 from the positions.

**A numerical resemblance to record.** Subtracting one from the closest-distance ratio gives 1.74996. I noticed this after seeing the distances. It measures the extra distance of one separate mission relative to another. The original 1.75 was the Moon-to-Sun tidal coefficient ratio in one system. Normalising the two flybys by their respective Earth–Sun distances also changes the cross-mission factor to 2.74125. These observations supply no independent test of the proposed 1.75 rule.

## Which part of the old method survived?

In the [earlier 1996 example](../earth_moon_sun_2026-12-17/results/relative_scale.json), the Sun's distance divided by the Moon's distance reached a minimum about 6.86 minutes before lunar apogee. Both lengths were growing by the same fraction at that instant. The ratio of signed radial speeds reproduced the distance ratio, 361.82. The equality follows from selecting a stationary ratio.

Replace the Moon by the craft and retain Earth as the common endpoint. On the flyby the ratio reaches a **maximum**. The corresponding event lies about 0.001 seconds before closest approach for Juno and 0.033 seconds after it for BepiColombo in the interpolated solution. These offsets are far shorter than the ten-second sampling interval. They describe the interpolation. They are not independently resolved timings.

The energy exchange reversal came minutes later. At that second crossing the ratios of signed radial speeds were −0.062 and +0.120, nowhere near the distance ratios of 16,433 and 5,378. The two constructions answer different questions. Choosing the craft as shared endpoint also puts the scale turn within half a second of closest approach. [Both cuts and paired crossings](same_rule.csv)

The old two-passage method also worked algebraically. For Juno I selected two times at half the maximum distance ratio. Between them the Earth–Sun length changed by −971.512 km while the Earth–craft length changed by just −90.16 metres. Their quotient recovered 10,775.73. Rounding both times to the nearest ten-second samples gave 22.52. The algebra is exact at the matching times, while the measurement is very sensitive to how those times are found.

## What the second event adds

This is a concrete version of Dylan's [July idea of triangulation in time](../../../ARA_AS_TRIANGULATION_IN_TIME.md#4-ara-is-triangulation-in-time--motion).

1. Changes in the craft's velocity give a direction towards Earth's centre under the central-pull approximation.
2. Following the velocity over time gives the craft's displacement in kilometres. Speed multiplied by elapsed time without the change of heading missed the 2007 Rosetta distance by 81.6%.
3. The sign change in orbital exchange supplies a perpendicular reference. It fixes which component of the final radius vanishes.

I tested whether the third observation had to be that particular handover. Moving the second reading to exactly ten minutes after peak speed and still assuming a right angle produced errors of 2.73% to 85.08%. Measuring a second bearing from the acceleration instead brought all five errors below 0.065%. The value of the handover is that it identifies a convenient reference plane. Other well-separated bearings can do the job. [Follow-up choice](PLAN_B.md) · [Comparison](bearings.csv)

## Going back to the Moon

I reversed the question. Could the flyby technique reconstruct the earlier lunar distances with the Moon's positions withheld? These three dates concern the far side of the orbit, so I used the speed minimum. The first pass underestimated all three farthest distances by 1.78–1.88%. The slowest moment was hours away from the farthest one. At those distances the Sun pulls differently on Earth and Moon.

A diagnostic using the known lunar positions to account for that difference greatly improved the results. I then withheld the Moon's position again, started from the initial estimate and integrated the velocities to construct a provisional lunar path. I used Earth's solar trajectory and the published solar gravity parameter to update the differential pull. Four successive corrections were specified before rerunning these cases.

| Day | First estimate | Corrected estimate | Reference farthest distance | Recovered ratio-turn time relative to farthest point |
|---|---:|---:|---:|---:|
| 2 January 1965 | 398,895 km | 406,551.80 km | 406,551.71 km | 0.79 min after |
| 5 January 1996 | 399,055 km | 406,525.08 km | 406,525.08 km | 6.86 min before |
| 26 December 2008 | 399,382 km | 406,601.24 km | 406,601.18 km | 34.64 min after |

For 1996, the corrected motion gave 361.819459 against 361.819457 in the original record. The actual orbital-exchange reversal was **9.26 hours after** apogee. This is another way to see why the 6.86-minute gap and Juno's 7.69-minute gap have different meanings. [Lunar plan](PLAN_C.md) · [Position-supplied diagnostic](moon.csv) · [Withholding the lunar positions](PLAN_D.md) · [Every update](lunar_estimates.csv)

## How often could we see it?

The [archived 2016 and 2025 records](../scale_connection_2026-12-17/data/) gave 27 sampled lunar speed minima. Two lacked nine days of coverage on each side. The same 25 eligible moments were used for both windows. These older samples were six hours apart.

| Window around each speed minimum | Exchange crossing available | Corrected within 1% | Median absolute distance error when available |
|---|---:|---:|---:|
| Three days each side | 6 of 25 | 6 of 25 | 1.40 km |
| Nine days each side | 25 of 25 | 25 of 25 | 0.56 km |

In the longer windows, 16 of 25 initial estimates were within 1%. After accounting for the Sun, the largest absolute error was 2.89 km in the window centred on 20 November 2025. All 25 recovered the order of the ratio turn and greatest distance. The largest calculated time difference from the interpolated reference was 21 seconds. Timing to seconds here reflects two calculations on the same coarse ephemeris.

These are reconstructions from [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html). The velocities and reference positions come from the same dynamical solutions. The solver already has length units in km/s and the lunar correction uses an external solar reference. The results show what geometric information can be recovered under those conditions. They do not establish an independent tracking accuracy or a physical origin of spacetime.

[Window plan](PLAN_E.md) · [All windows, misses and edge cases](annual.csv) · [Reproduction and assumptions](METHOD.md)

