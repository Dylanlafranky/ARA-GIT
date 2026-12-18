# T490 · Can the quarter and half locate a turn on a line?

18 December 2026 · Dylan requested a more linear test after [T489C](../../gravity/T489_visual_binary_participation/LANDMARKS.md). Terra chose the experiment, cut, rules and criteria. Use motion in one spatial dimension. Speed may change.

## Data and split

Use [Marco P. M. de Souza's camera records](https://doi.org/10.5281/zenodo.23121777), version 1.0. The archive README, methods, file list and Fig. 4 record were available during design. The paper's aggregate period summary is known. Use Fig. 4 for setup only. Score all 15 Table 3 repeats after fixing the code. Avoid the coupled pendulum series. Use timestamps and the exported displacement only. The camera app smoothed this series. Its velocity column is derived. We cannot certify the app's output as live or obtain an independent clock from that column.

## Geometry and observation

- **Who and what** — A suspended mass and its spring. Observe the vertical position of the mass in pixels. Time the reversal of vertical motion, without inferring microscopic contacts, energy or a physical singularity.
- **When** — Follow whole up-and-down cycles. Test top and bottom separately as well as together. A turn is the extreme sample of a complete excursion between equilibrium crossings. For a flat extreme use the midpoint in time of the tied extreme samples. Also check a local parabola through the extreme and its neighbours as a sensitivity analysis.
- **Where** — The last two completed opposite extremes set a straight diameter with top 0 and bottom 2. At each new approach measure distance from the expected pole. The upper marks 0.25 and 0.50 correspond to 1.75 and 1.50 below. Keep the ruler fixed across both passes. Let the mass undershoot or overshoot. Do not use the upcoming extreme to place a mark.
- **Why** — Check whether an unseen turn can be reconstructed using matching positions and whether the incoming pair alone anticipates a turn. In a damped system a previous endpoint can drift. Measure how far it drifts.
- **How** — Use signed excursions through the source equilibrium to identify complete turns and confirm the preceding extreme. Interpolate mark times between bracketing frames. Use actual sampling times. Use the first approach crossing after the last extreme and the first return through that mark after entering it. Keep the last two prior extrema at least 12 pixels apart for the main test, following the source's 6-pixel amplitude resolution convention for Fig. 8. Report small spans separately. Count missing crossings and any inputs too late to anticipate the turn.

## Comparisons fixed before the repeated trajectories

1. **After return.** Average the two midpoint estimates from the 0.25 and 0.50 marks. Compare each mark separately, the 0.75 mark, and the midpoint between the two equilibrium crossings bracketing the turn. Also compare inward and outward durations between 0.25 and 0.50. Report absolute differences so early and late errors cannot cancel.
2. **Before return.** At the first sample confirming the 0.25 crossing, use the time from 0.50 to 0.25 to estimate remaining travel. For a circle projected onto a line take angle from the pole as arccos(1 − d) and continue at constant angular speed. Compare constant speed along the line, constant acceleration to rest at the pole, repeating the last half-cycle duration, and using that last half-duration to set the angular speed at the quarter mark. Compare only identical eligible turns. Report usable lead from the confirming sample. For the smoothed export this is a prefix calculation, with unknown camera-processing latency.
3. **Evaluation.** Primary target is the recorded turning time. Use mean absolute timing error in milliseconds per run and then average the runs equally. Compare the two-sided estimate with one nominal frame (33.3 ms) and the equilibrium midpoint. For the incoming pair check improvement against both constant speed and the previous half-cycle duration. Show all comparison scores, directions, and number of run-level wins. Treat the 15 recordings as replications of one apparatus, not every turn as an independent experiment. No tuning to these scores.

