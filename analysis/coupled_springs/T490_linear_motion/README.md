# T490 · Timing a spring's turn on a straight line

18 December 2026, Brisbane · [Plan](PLAN.md) · [Procyon comparison](../../gravity/T489_visual_binary_participation/LANDMARKS.md) · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**The same height on the way in and out helped locate the turn. For advance timing, the last half-cycle gave a better clock than speed measured between two nearby marks.** This is a test of one-dimensional position and timing. The spring can change speed along that line.

## One real cycle

![Run 1, first scored turn, with the previous extremes and the two matched heights](first_turn.png)

The preceding top at 0.328 s and bottom at 0.661 s established both the ruler and a half-cycle duration of 0.333 s. The mass came back past 0.50 at 0.926 s. On a circular reference that leaves 60° of a 180° half-turn. Adding one third of the last half-cycle gave **1.037 s**. The highest recorded sample was at **1.028 s**. After the return the two pairs gave a combined **1.035 s**. This is the first eligible turn, selected by order. [Figure code](example.py)

## What we measured

Dylan asked for a more linear comparison after the binary stars. Terra selected the vertical motion of a suspended mass. [Marco P. M. de Souza's experiment](https://doi.org/10.5281/zenodo.23121777) used a smartphone camera to track the bottom of the mass. Its software exported smoothed displacement, in pixels increasing downward. We used the measured positions and timestamps. The velocity column is derived and was omitted. Camera distance and starting amplitude varied across repeats.

I used the long Fig. 4 recording for development. The source's description and aggregate period were known. I saved [the rule and data hashes](pilot/inputs.json) before scoring the trajectories of all 15 Table 3 repetitions. The separate [repeat hashes](results/inputs.json) match. This is a local record, without an external timestamp. The two subsequent checks using other marks and a full prior period are exploratory.

The 15 runs contain 7,070 samples and 648 complete excursions between crossings of the recorded equilibrium. We used two turns per run to initialise the ruler, leaving **618**. All had prior spans at least 12 pixels. The pilot's smaller swings are reported separately in [its scores](pilot/scores.csv). The median sampling interval was 33 ms in each repeat.

- Set the most recent top to 0 and the most recent bottom to 2. Hold those endpoints fixed through the next reversal. A new maximum can overshoot an old endpoint. Use 0.25 and 0.50 coming into a top and 1.75 and 1.50 coming into a bottom. These are the same distances from the relevant pole.
- Estimate each crossing time by straight interpolation between bracketing camera samples. The timing target is the observed extreme of each signed excursion, using the midpoint of the first and last tied samples. The graph's connecting lines show interpolation. The camera did not measure the intervening points.
- Average absolute timing discrepancies within each run, then give the 15 runs equal weight. Counts are pooled. Successive turns share measurements. They are not independent replications.

## After seeing both passes

Average the two times at each matching height. Then average those two midpoints. The paired estimate on **597** comparable turns was within 33.3 ms of the recorded target **596 times**. Eight turns lacked a usable incoming quarter crossing and 13 more lacked a full set of paired marks through 0.75 within the comparison window.

| Method | Mean absolute discrepancy | Runs where paired marks did better |
|---|---:|---:|
| Quarter alone | 8.43 ms | 6 of 15 |
| Quarter and half | **8.50 ms** | — |
| Half alone | 8.73 ms | 12 of 15 |
| Three quarters alone | 9.04 ms | 14 of 15 |
| Two crossings of the source equilibrium | 9.66 ms | 15 of 15 |

The quarter did just as well by itself. The extra half mark also lets us compare travel times. Going from 0.50 to 0.25 took **39.96 ms** on average, and returning took **40.63 ms**. Averaging the absolute difference turn by turn gave **3.38 ms**. The near agreement of the two aggregate means hides variation.

The first analysis allowed a sample at the extreme to help bracket a mark. Requiring all mark crossings to use samples outside the extreme and any plateau left **568 turns**. The combined error was **8.46 ms**, against 9.46 ms at equilibrium. The app's own smoothing can still mix nearby frames. A second sensitivity check locating the turn with a local parabola instead gave a combined error of 3.02 ms on the 597 turns. Changing the target changes the number.

## Before the return

Use the previous endpoints again. Write $d$ for distance from the approaching pole and $\theta(d)=\arccos(1-d)$. Let $t_q,t_h$ be the incoming times at distances 0.25 and 0.50. Continuing their angular rate gives

$$
\widehat{t}_{turn}=t_q+\frac{\theta(0.25)}{\theta(0.50)-\theta(0.25)}(t_q-t_h)
=t_q+2.22748(t_q-t_h).
$$

The two marks are only about 40 ms apart, barely more than one camera interval. Timing errors there are magnified by extrapolation. The comparison using an older clock replaces that local rate by $\pi/H$, where $H$ is the elapsed time between the two previous turns.

On 587 of 618 turns the first sample confirming the quarter crossing arrived before the first sample at the extreme. The average available lead was **65 ms**. Another 23 arrived too late and eight lacked the trigger. We count those separately. The [audit](audit.py) rechecks all 587 prefixes without future observations. This is an advance estimate within a smoothed export. Real-time performance and camera latency remain unknown.

| Fixed comparison on the same 587 turns | Mean absolute discrepancy | Runs where the incoming circular pair did better |
|---|---:|---:|
| Continue at constant speed on the line | 41.21 ms | 15 of 15 |
| Constant acceleration to rest at the old pole | 27.96 ms | 15 of 15 |
| Continue the angular rate from the two marks | **25.04 ms** | — |
| Repeat the last half-cycle duration | 23.66 ms | 5 of 15 |
| Quarter mark with the last half-cycle's angular rate | **16.07 ms** | 0 of 15 |

The incoming pair missed the planned comparison with simply repeating the last half. Its top and bottom errors were 20.45 and 29.66 ms respectively. With the older rate at the quarter they fell to 14.24 and 17.93 ms. These timings do not measure the strength of a connection or the fraction of the spring's energy participating.

## Which mark and which parent?

In a follow-up I kept the same 587 events and used the previous half-cycle as a clock at each distance. Lead starts at the camera sample confirming the mark. The 1.00 mark is the geometric midpoint of the previous extremes. The independently supplied equilibrium can differ.

| Distance from the approaching pole | Mean warning | Mean absolute discrepancy |
|---|---:|---:|
| 0.25 | 65 ms | 16.07 ms |
| 0.50 | 103 ms | **14.73 ms** |
| 0.75 | 133 ms | 15.70 ms |
| 1.00 | 155 ms | 16.25 ms |

The half mark had the smallest error in 10 of 15 runs. This comparison uses the common subset where the quarter was available early. It does not count extra opportunities at earlier marks. [All timing checks](results/diagnostics_by_run.csv)

I then used the most recent **complete** turn back to the same side to estimate the angular rate. At 0.50 the rule adds one sixth of that period. The [574 comparable turns](results/parent_comparison.csv) gave 14.41 ms versus 14.78 ms at the same mark using the last half-cycle. That difference is very small relative to the recording interval. It does not establish a preferred rung.

**Limits.** This is one apparatus. Three sharp excursions in runs 9, 14 and 15 moved a later reference pole by more than a whole diameter unit. We retained them. The exports cannot tell us whether those jumps came from the apparatus or the tracking. A sub-frame average expresses agreement with an estimated or sampled timestamp. The basic circle relation is also the [standard projection for simple harmonic motion](https://phys.libretexts.org/Bookshelves/College_Physics/College_Physics_1e_%28OpenStax%29/16%3A_Oscillations/16.06%3A__Uniform_Circular_Motion_and_Simple_Harmonic_Motion). The new observation for this notebook is how the previous swing and current landmark performed together under damping and sampling noise.

## Reproduce

[Counts](results/counts.csv) · [Every turn](results/turns.csv) · [Scores](results/scores.csv) · [By run](results/by_run.csv) · [Additional checks](results/diagnostic_summary.csv) · [Code](linear.py)

Run in this folder using Python with NumPy. Matplotlib is needed only to redraw the figure. Use fresh directories for the two stages. The repeat command checks the saved original pilot hashes. The example command redraws the same image.

~~~sh
python -B linear.py setup replay_setup
python -B linear.py repeat replay
python -B audit.py replay
python -B parent.py replay
python -B example.py
~~~

**Data credit.** Marco P. M. de Souza, *Data for Investigating nonlinear dynamics in a mass-spring oscillator using real-time computer vision*, version 1.0, Zenodo, [DOI 10.5281/zenodo.23121777](https://doi.org/10.5281/zenodo.23121777), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [source archive](data/mass_spring_data.zip) is unchanged and contains the source README and methods. Its MD5 matches the published f2b838a469eb61cb42a43bf58046ac46. The ARA conversions, timing comparisons, tables and figure are new analyses.
