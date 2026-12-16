# T484 · Wave motion on the sphere of a relationship

14 December 2026, Brisbane · Development test on previously studied triple-pendulum recordings

**The strongest clue is how quickly the direction changes.** Over short steps the last arc often pointed the right way. A longer step could span a bend and give the wrong heading. Following the arc at constant speed for 80 ms failed on both links of both free recordings. The second test used the recent path to estimate the displacement of a future speed peak. It improved on T483 but essentially tied the midpoint. Neither primary test passed.

[Plan before the new scoring](PLAN.md) · [Forecast hashes](results/freeze.json) · [Scored swings](results/scores.csv) · [Summary](results/summary.json) · [Audit](results/audit.json) · [Terra’s working notes](<../../../6.1 Terra/ARA_TERRA_WORKING_UNDERSTANDING.md>)

![One measured relationship on a sphere, with angular distance from the forecast origin plotted through time](results/turn.png)

At 11.7519 s of free run 2 the last pair of snapshots were **66.9° apart**. Their shortest arc arrived at the black dot heading to the right. The blue trace, sampled every millisecond, shows how much curvature that description discarded. Over the next 80 ms the measured point went 14.7° away by 44 ms, bent back and finished just **7.8°** away. Its final position was **69.8° from the orange forecast**. These three distances answer different questions. The example is the median 80 ms arc error of the 157 forecasts for this link and run. The grid is rotated to centre the view on the issue point, with the extrapolated great circle horizontal. The right plot measures distance from that centre in any direction.

## What the sphere describes

Dylan proposed treating the changing relationship itself as a moving identity. I kept the [T483 cut and trigger](../T483_ridge_forecast/PLAN.md). For each arm, u measures angular displacement from hanging and v its scaled motion over the preceding 20 ms. Let z = u + iv and p = |z|². On each neighbouring pair i, j use

    S = (pⱼ − pᵢ, 2 Re(conj(zᵢ) zⱼ), 2 Im(conj(zᵢ) zⱼ)) / (pᵢ + pⱼ)
    x = 1 + S₁ = 2pⱼ / (pᵢ + pⱼ)

The first coordinate gives the ARA share after adding one. The two others locate relative phase around that axis. The square of the numerator's length is (pⱼ − pᵢ)² + 4pᵢpⱼ = (pᵢ + pⱼ)². This makes a sphere exactly when the total is positive. A second measurement at x = 1 could be anywhere around the equator. It takes the other coordinates to see that difference, and more than one time slice to see which way the relationship is travelling.

There is also motion **this cut cannot see**. Turn both complex arm points through the same angle and their product conj(zᵢ) zⱼ and both magnitudes are unchanged. The common angle could even change from slice to slice. This is a symmetry of the representation, with no implication that every such transformation is physically possible. The two arms can share a phase advance while their relationship stands still. I therefore retained an arm-1 phase and activity reference in every path match. T483 had its own reference too. See [Dylan’s earlier shared-direction idea](<../../../6.1 Terra/ARA_A_SHARED_DIRECTION_AND_TWO_CLOCKS_2026-12-14.md>).

These are spherical coordinates of a measured relationship. The experiment evaluates forecasts in those coordinates. The apparatus measures angles and angular speeds. This mapping alone cannot establish a physical spherical medium, a universal wave equation, an energy share in joules or a literal parent–grandchild hierarchy.

## 1 · Can we continue the motion?

Use the same 348 confirmed arm-1 turns as T483. Forecast both pair points 80 samples ahead. Each entry is the mean angular error in degrees. Smaller is better. **Hold** keeps the current point. **Projected line** takes one more straight displacement and projects back to the sphere. **Arc** repeats the recent angular speed along the shortest great circle. **Three-point rotation** continues around the axis inferred from the plane through the last three points. The [plan](PLAN.md) specifies the actual time scaling.

| Record | Link | Forecasts | Hold | Projected line | Arc | Three-point rotation |
|---|---|---:|---:|---:|---:|---:|
| Free 2 | 1–2 | 157 | **27.29°** | 35.18° | 61.95° | 60.25° |
| Free 2 | 2–3 | 157 | **38.89°** | 39.62° | 47.61° | 42.25° |
| Free 3 | 1–2 | 102 | **15.79°** | 16.92° | 23.91° | 27.15° |
| Free 3 | 2–3 | 102 | 27.49° | **23.69°** | 28.27° | 26.54° |
| Driven | 1–2 | 89 | **2.34°** | 3.23° | 3.34° | 3.90° |
| Driven | 2–3 | 89 | **4.03°** | 4.47° | 4.88° | 5.41° |

[All 696 comparisons](results/local_degrees.csv) · [Saved 3D points and predictions](results/paths.npz)

**A detail that changes how I read this comparison.** For equal time steps, call the previous point B, the current one C and the angular separation θ. Write B = cos(θ) C − sin(θ) T, with T the incoming unit tangent. Then

    2C − B = (2 − cos θ) C + sin θ T.

The projected line follows **the very same great circle in the same direction**. Normalising this vector gives a shorter angle atan2(sin θ, 2 − cos θ), at most 30° for equal steps. Its advantage over constant speed here comes from how far it travels. This comparison does not choose between a flat world and a spherical one. The subsequent nearest-neighbour chord comparison is a different calculation.

## 2 · How far from halfway will arm 1 peak?

At each trigger, forecast the position of peak absolute speed between the **next two** reversals. It occurs about 570 ms after issue on average in the free tests. Six end cases still have local positions but lack a full target swing. A peak at 0.40 is ten percentage points early. The errors below are mean absolute differences in percentage points of the half-swing.

Keep the earlier prediction's early/late side. Find the nine closest histories from the 98 labelled swings in free run 1. Match the present points and two incoming steps per link, rotating tangent vectors into the same plane for comparison. Take the median **amount** of displacement in those histories. The local 80 ms forecasts above are a separate check. The peak model uses the recent paths directly and never sees the future pair position.

| Position forecast | Free 2 · 155 | Free 3 · 100 | Free pooled · 255 | Driven · 87 |
|---|---:|---:|---:|---:|
| Always halfway | **10.68** | 14.94 | 12.35 | **4.32** |
| T483 both links | 18.24 | 10.65 | 15.26 | 14.72 |
| Half the T483 shift | 12.28 | 10.92 | 11.75 | 7.95 |
| Typical training size, T483 side | 15.94 | 12.67 | 14.66 | 16.31 |
| Match current points | 16.45 | **7.38** | 12.89 | 17.03 |
| Match 3D chords | 15.91 | 7.62 | 12.66 | 12.48 |
| **Match spherical paths, T483 side** | **15.30** | **7.67** | **12.31** | **13.30** |
| Secondary · neighbours supply side and amount together | 13.05 | 8.63 | 11.32 | 11.14 |
| Secondary · T483 linear fit with tangents | 23.30 | 11.67 | 18.74 | 6.07 |

The planned path rule gained **2.96 points** on T483, with a descriptive 95% interval of +1.64 to +4.33. Its gain on halfway was **0.04 points** (−2.25 to +2.43). Against the chord model it gained 0.35 points (−0.27 to +0.99). It missed the required 5% relative improvement over halfway and lost to simpler controls on individual recordings. The 5,000 paired resamples use blocks of eight successive swings within each free run. Two test recordings cannot establish population-level uncertainty.

### Why did the earlier calculation overshoot?

Among the 186 correct early/late calls in T483, **117** overshot. The new rule reduced that to **100**. Halving the old shift reduced it to 59, at the cost of more undershoots. The 186/254 side score is identical by design, with one observed tie excluded. When I let the neighbours estimate a signed median directly, they got only 159/254 sides right, yet put the peaks closer overall. Large wrong-side bets can cost more than many small errors.

There is an exact way to see the trade. If predicted and actual shifts from halfway are g and d, the error is the difference between their **sizes** plus an extra cost of twice the smaller size whenever the signs disagree. For example, a prediction of 0.60 and an outcome of 0.40 agree on size and still miss by 20 points.

| Free swings | Size error | Extra for opposite sides | Full position error |
|---|---:|---:|---:|
| T483 | 12.32 | 2.94 | 15.26 |
| Halve T483 | 9.75 | 1.99 | 11.75 |
| Spherical matches, T483 side | **8.03** | 4.28 | 12.31 |
| Neighbours supply both | 7.16 | 4.16 | 11.32 |

[Exact breakdown before rounding](results/error_parts.csv). The path rule did improve the **amount** substantially. That gain was partly spent on the cases where we kept the wrong side. It ranked large versus small displacements much better on free run 3 (Spearman 0.82) than free run 2 (0.28). Current position alone already gave 0.81 on run 3.

The old fit also extended far beyond familiar combinations of inputs. A high value of the [planned leverage diagnostic](PLAN.md) means an unusual combination relative to run 1. On free run 2, **131/155** cases exceeded run 1’s 90th percentile. In those cases T483 predicted a mean displacement of 20.20 points and observed 11.05. On run 3 only **31/100** exceeded that threshold. Across the two free runs, the 122 cases with large changes in tangent had a mean predicted displacement of 20.12 points versus 9.94 observed. In the other 133, the comparison was 13.63 versus 14.56. These groups differ in multiple ways, including the mix of runs. They locate the problem without proving a causal mechanism.

### Clock consistency

All 348 reconstructed peaks came after their predicted next turn and before the following predicted turn. This fixes T483's zero delays by construction. The new clock's mean error on free swings was **230 ms**, worse than 138 ms for T483 and 132 ms for relative phases alone. Its peaks landed in 156/255 actual future intervals versus 167/255 for T483. Using the same new boundaries with a halfway peak gave 245 ms. On the driven run the new clock missed by 222 ms, compared with 96 ms for the last-swing clock. Predicting plausible boundaries does not by itself make those boundaries accurate.

## 3 · Exploratory check after the miss

An 80 ms step may hide a turn. I repeated the motion calculation with a 20 ms and a 40 ms step, then varied the past and future windows independently. The 20 ms trailing angle difference used to define each arm stayed fixed. Every row uses the same 259 free triggers per link. An angle greater than 90° here means that the direction toward the actual next endpoint points back against the incoming tangent at issue. It need not indicate a reversal of either physical arm.

| Past → future | 1–2 hold / arc error | 1–2 turns over 90° | 2–3 hold / arc error | 2–3 turns over 90° |
|---|---:|---:|---:|---:|
| 20 → 20 ms | 7.88° / **5.14°** | 11 | 10.08° / **3.32°** | 12 |
| 40 → 40 ms | **13.68°** / 18.65° | 35 | 19.58° / **12.49°** | 26 |
| 80 → 80 ms, planned | **22.76°** / 46.97° | 112 | **34.40°** / 39.99° | 83 |
| 20 → 80 ms | **22.76°** / 36.64° | 52 | 34.40° / **30.22°** | 45 |

At 20 → 20 ms the arc beat holding still for each link on each free run. The projected line did slightly better overall on both links (4.38° and 3.29°). The driven record kept a counterexample on 1–2 (1.27° holding versus 1.63° continuing).

**Same future, fresher heading.** At 20 → 80 ms the arc beat holding on 2–3 in both free runs and lost on 1–2 in both. Most of the time the first link's fresh direction still pointed into the correct half of the tangent plane (207/259). The projected amount could be very poor. As a diagnostic I supplied the actual future angular distance and kept the estimated direction. That brought 1–2 error down from 36.64° to 17.00°. This calculation uses the answer for distance and cannot be issued as a forecast. In the original 80 → 80 ms comparison even supplying the true distance left 26.65° of 1–2 error, worse than holding. The old direction itself was a problem.

[Step-by-step checks](results/turns_by_step.csv) · [Same-length steps](results/step_summary.csv) · [All nine past and future combinations, including driven](results/horizons.csv)

**My reading for ARA.** The relationship has a direction that can be useful for a short time. On these triggers, one link lost that usefulness sooner than the other. We issue forecasts specifically when arm 1 has just turned, so link 1–2 may differ simply because of where we take the cut. We do not yet have evidence that the effect follows an intrinsic scale rung. A clean next check would trigger in turn on arms 1, 2 and 3 in a fresh recording, keeping the 20 → 80 ms comparison fixed. If the worse link follows the turning arm, the timing of observation matters. If the same link stays worse, its mechanical role merits closer inspection. The previous outcomes cannot decide that question.

## Scope and reproduction

[Kaheman and colleagues' recordings](https://github.com/dynamicslab/MultiArm-Pendulum) come from the [archive already used by T483](https://doi.org/10.5281/zenodo.6633719). Free run 1 alone supplied training examples. The other recordings have been explored previously, including their speed outcomes. This is a development replay. No prediction is claimed as an independent blind result. The angle-based trigger and target dates agree with T483. Time steps are nominal after decimation. One 80-sample forecast interval covered 79.9 ms. Recorded time is used for incoming motion. Sensor filtering and latency are outside the software audit.

The [prediction script](wave.py) saves all new forecasts before the [scorer](grade_wave.py) reads future positions and T483's outcome table. The [audit](verify_wave.py) repeats all 348 predictions using only the last 181 angle samples and verifies the triggers on truncated histories. It checks the tangent rotation and nearest matches with rotation matrices, reconstructs the 342 peak outcomes directly from instrument speed, and recomputes all 696 local angular errors and mean errors. The largest forecast difference on prefix replay was below 4 × 10⁻¹⁵. The local plan and hashes establish file versions. They have no independent timestamp.

Run in this directory with the existing T483 study and adjacent data files, Python, NumPy, SciPy and Matplotlib. Use a fresh directory name for a new run. To check the saved study alone run `python verify_wave.py results`. The two exploratory scripts leave the original forecasts and decisions intact.

```sh
python wave.py rerun
python grade_wave.py rerun
python diagnose.py rerun
python horizons.py rerun
python verify_wave.py rerun
python figure.py rerun
```
