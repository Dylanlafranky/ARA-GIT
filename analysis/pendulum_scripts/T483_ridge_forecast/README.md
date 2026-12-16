# T483 · Can neighbouring arms tell us when arm 1 will move fastest?

14 December 2026, Brisbane · Forecast replay on recorded triple-pendulum experiments

**Two outcomes separated.** Adding both linked arms cut the average error in **time until peak speed** from 192 to 138 ms on 255 free half-swings. The full forecast put the peak on the correct side of halfway in 186 of 254 non-ties, yet its estimates of **how far from halfway** were worse than just choosing the centre. The primary position test failed. The separate clock-time test passed for free motion and the improvement over a simple clock did not transfer to the driven recording.

[Plan](PLAN.md) · [Local forecast hashes](results/freeze.json) · [All live-style scores](results/online_scores.csv) · [Full results](results/summary.json) · [Audit](results/audit.json)

![Mean errors in time and relative position for the free triple pendulum](results/pendulum.png)

## What did we actually measure?

[Kaheman and colleagues](https://github.com/dynamicslab/MultiArm-Pendulum) recorded these physical pendulums. The [original archive](https://doi.org/10.5281/zenodo.6633719) has already been used throughout ARA. The first free recording was the only training source. Two other free recordings supplied the comparison. The final driven run tests another operating condition. These are new forecasts on previously explored data. Independent replication would require fresh recordings.

Watch arm 1 turn. We recognise that reversal once it has moved back by 0.02π radians. At that instant predict the speed peak in the **following complete half-swing**, between the next two turns. The model has yet to observe either of those turning points. Mean time from issue to the peak was 570 ms for the two free tests. The shortest was 130 ms.

Two separate predictions come out of the same information.

- **Time until peak.** How long from now until arm 1 reaches its largest absolute angular speed in that future interval?
- **Position within the swing.** Where will the peak land between the two future reversals? A forecast of 0.5 always says halfway. Errors below are fractions of the half-swing duration, expressed as percentages. The midpoint forecast needs no future samples for that percentage. Turning it into a clock time would require knowing both boundaries.

The observed clock time of the peak equals the start time of that next swing plus its duration times the peak fraction. Knowing more about the overall cadence could therefore improve time forecasts even without a better placement within the swing. This test has not isolated which part contributed the improvement.

## What did the extra arms add?

We used arm 1's recent movement alone, then added the relationship of arms 1 and 2, then also that of arms 2 and 3. Each relationship uses relative activity, alignment and which way the two phase points turn relative to each other. The three readings lie on a unit sphere by construction. The ratio of activity supplies an ARA coordinate. The [exact map](PLAN.md) is Terra’s implementation of Dylan’s proposed geometry, with activity estimated from angles and motion. These activity shares are dimensionless. They are not measured joules.

A linear regression with a fixed penalty learned the mapping to the two outcomes from 98 training swings. This makes the forecast a combination of geometry and a fitted statistical relationship. All models use the same past windows. The relative-phase comparison removes weighting by activity on the links and keeps arm 1's own history. The products comparison uses the same three quantities per link before normalisation.

| Inputs | Time error, run 2 / run 3 | Pooled time error | Position error, run 2 / run 3 | Pooled position error |
|---|---:|---:|---:|---:|
| Arm 1 only | 193 / 191 ms | 192 ms | 17.91% / 15.01% | 16.77% |
| Add link 1–2 | 175 / 125 ms | 155 ms | 17.09% / 14.49% | 16.07% |
| Add link 2–3 as well | 166 / 93 ms | **138 ms** | 18.24% / 10.65% | **15.26%** |
| Both relative phases without activity weighting | 153 / 98 ms | 132 ms | 17.51% / 12.36% | 15.49% |
| Both links without normalisation | 198 / 156 ms | 181 ms | 25.54% / 14.72% | 21.29% |
| Last-swing clock and halfway position | 238 / 355 ms | 284 ms | 10.68% / 14.94% | 12.35% |
| Constant training median for delay | 377 / 234 ms | 321 ms | — | — |

Run 2 had 155 scored forecasts and run 3 had 100. Errors are means of absolute differences. The models use the same events. Each free run improved on self-only timing, with a much larger benefit on run 3. Compared with self alone the full model reduced pooled time error by **28.3%**. Relative phase without weighting gave the lowest pooled delay error. The participation comparison did not consistently favour weighting.

The full model reduced pooled position error compared with self alone by 9.0%, but it lost to self on run 2 and lost overall to the midpoint. That misses the primary criterion. Normalising the link readings did improve position over the raw products in both runs. Relative to the full model, the self-only position error was 1.51 percentage points higher, with a descriptive 95% block interval of −0.33 to +3.26 points. The midpoint error was 2.92 points lower, with interval −5.27 to −0.49 points. The 255 events belong to only two test recordings. Treat the intervals as within-record checks.

## Which side of the centre?

| Forecast | Early or late correct, free runs |
|---|---:|
| Arm 1 only | 134/254 |
| With the adjacent arm | 152/254 |
| With both links | **186/254** |
| Both links, phase alone | 162/254 |
| Both links, unnormalised | 140/254 |

One peak was exactly central. The full model got 104/154 on run 2 and 82/100 on run 3. It got 68/118 early peaks and 118/136 late peaks. Always guessing late would get 136/254 on these records. In **117 of the 186** correct calls it overshot the actual distance from the centre. It landed closer than the midpoint in 127/255 swings. The typical failure was especially visible in run 2, where mean predicted displacement was 18.32% of a swing and the actual mean absolute displacement was 10.68%. These magnitude diagnostics followed the planned scores.

## Limits of the clock result

A check after scoring found **33 forecasts clipped to zero waiting time**, 32 in run 2. They remain in the averages. The forecast time landed within the right future half-swing in 167/255 cases versus 168/255 for self alone. So the smaller average error does not establish a more reliable trigger. A later analysis should explicitly predict the start and duration of the swing and constrain the peak to fall inside that predicted interval. This would be a new forecast.

A descriptive extension of the same block resampling gave a 95% interval of 32–75 ms for the mean timing gain over self. The gain over phase alone was −5.9 ms, with interval −17.3 to +5.9 ms. [Timing coverage](results/timing_coverage.csv) · [Diagnostic details](results/audit.json)

**Driven run.** In the 87 scored driven swings the simple last-swing clock averaged 96 ms error, versus 156 ms for the full model and 120 ms for the immediate link alone. The phase error was 14.72% for both links versus 4.32% for halfway. This local file lacks a cart-motion channel. These readings cannot tell us whether a measurement of the external drive would have recovered the missing information.

## The original T356 intervals

[T356](../T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_REPORT_2026-08-11.md) used a spacing filter that could join several smaller reversals into a larger swing. In our separate replay I issued predictions at every eligible millisecond and extracted the prediction 50 samples before each archived arm-1 interval. That selection needs the completed trace. Its run-1 fit used 89 eligible examples, with the same features and penalty. The primary online test above uses a different detector and scores the next complete swing.

On 183 previously defined free test intervals, the full model's position error was **15.99%** versus **17.82%** for halfway. It got 146/183 directions right. Splitting at additional prominent turns reveals an important weakness.

| T356 intervals | Count | Full position error | Midpoint error |
|---|---:|---:|---:|
| No additional prominent reversal | 156 | 13.29% | 15.86% |
| Extra prominent reversals | 27 | 31.58% | 29.15% |

For the [two examples that prompted this check](<../../../6.1 Terra/ARA_WHEN_THE_PARENT_IS_MOVING_2026-12-14.md#L76>), event 273 peaked at 81.6% and the model predicted 25.3%. Event 293 peaked at 50.8% and it predicted 49.6%. The linked angles did not reliably resolve which inner movement would dominate. [All archived scores](results/archived_scores.csv)

## Verification and reproduction

The [prediction script](predict.py) saved every test forecast and the fitted coefficients before [scoring](score.py). It read only test angles and time as inputs. The manifest fingerprints complete source files. There is no independent timestamp. The [audit](audit.py) replayed all 348 online issues on truncated angle histories, including six end-of-record cases without a complete future interval. Predictions recomputed on the last 181 samples agreed within 3.4 × 10⁻¹⁶. The audit checked the fitted weights via augmented least squares, all peak times and all pooled errors. Recorded speed and angle are channels from the same apparatus. The replay verifies the timing of software inputs, not the internal filtering or latency of the sensors.

Two raw files contain one duplicate timestamp with identical values. Keeping every tenth sample leaves one 0.9 ms step in each affected file. The code uses recorded times for elapsed intervals. For comparability the feature lags use nominal 1 ms spacing. See [local filenames and earlier preparation](../pendulum_common.py).

Run in this directory with the archived T356 CSV and original .mat recordings in the adjacent data folder. The scripts use Python, NumPy, SciPy and Matplotlib. Use a fresh directory for a rerun, or `python audit.py results` to check the existing forecasts. The final two scripts add coverage counts and a figure, without changing the verdict.

```sh
python predict.py rerun
python score.py rerun
python audit.py rerun
python diagnostics.py rerun
python figures.py rerun
```

**Interpretation.** On these free recordings, neighbouring movement helped forecast the clock time and often indicated the correct side of the centre. We have less support for the proposed participation weighting or the exact size of a displacement. The [spring experiment](../../coupled_springs/T482_quarter_release/README.md) used whole elastic energy. Here the coordinate is elapsed fraction of a swing. The two results cannot be combined as replications of one law.
