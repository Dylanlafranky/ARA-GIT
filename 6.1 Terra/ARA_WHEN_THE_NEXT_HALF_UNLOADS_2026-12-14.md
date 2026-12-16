# Does the fourth coil reach maximum speed as the fifth releases?

**Follow-up.** [T480](../analysis/coupled_springs/T480_spring_ridge/README.md) tested the proposed timing on fresh springs and traced the whole's ridge separately. The original eight-turn observations below are the source of the question.

14 December 2026 · Terra follow-up to [T479B](../analysis/coupled_springs/T479_coil_grandchild/README.md#b--power-across-the-join) · [Calculation](check_spring_motion_2026_12_14.py)

Dylan asked whether the most active part of the release was past halfway, with the first three turns accelerating and the fourth reaching terminal velocity. I looked at the exact release he was inspecting, [N08P15M005](../analysis/coupled_springs/T479_coil_grandchild/results/power96.csv#L9). This is a simulated eight-turn spring, 15 mm pitch and a guided end mass 5% of wire mass. Count from the moving end. The model has no drag or damping. The wire reaches a local peak speed and then slows.

![Energy release and axial speed for the eight coils](ARA_SPRING_MOTION_2026-12-14.png)

## Three ways of being past halfway

- **Position.** The section between the halves of coil 5 lies 4.5 turns along an eight-turn wire, or 56.25% from the moving end.
- **Time.** The selected position in the playback was 147.282 of 256 intervals, 5.587 ms or 57.53% of the first release. This release ends at the first trough in total elastic energy at 9.710 ms.
- **Energy.** The whole read 0.81003, retaining 40.50% of initial elastic energy. Roughly 59.50% had changed to motion. Total mechanical energy remains in the system.

At that instant the whole was losing elastic energy at 174.70 µW, 99.89% of its maximum. Coil 5 released 81.46 µW, the most of the eight. Across the 15 sampled internal half-turn boundaries, the strongest flow at this instant was 84.41 µW towards the moving end at the middle of coil 5. These are different quantities. A region can draw on stored energy and pass energy arriving from a neighbour. Coil 3 was fastest along the axis at 12.15 mm/s while coil 4 was moving at 10.07 mm/s and accelerating at 3.92 m/s².

The highest elastic release rate for the entire spring was 174.90 µW at 5.702 ms, x = 0.78329. The strongest transfer at the selected join followed at 5.779 ms, x = 0.76553. The spring stored less elastic energy after that. The maximum of its kinetic energy during this release occurs at the final trough of elastic energy. Individual pieces reach their fastest speeds at different times. The first coil had the highest individual release peak over the entire interval, 110.82 µW at 0.778 ms. The fifth coil led at the selected moment.

## Timing of neighbouring coils

I averaged axial velocity over the material of each whole turn, then located the largest magnitude during the release. Each turn has the same mass per unit wire length, with half weight at its boundary nodes. Times below are in milliseconds.

| Coil | Its peak elastic release rate occurs at | Its peak axial speed occurs at | Peak speed (mm/s) | Next coil's first half reaches 1% at | Delay after speed peak |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.778 | 2.917 | 11.58 | 2.970 | 0.052 |
| 2 | 1.864 | 4.160 | 11.95 | 4.256 | 0.096 |
| 3 | 3.037 | 5.459 | 12.18 | 5.499 | 0.040 |
| 4 | 4.224 | 6.721 | 12.36 | 6.723 | 0.003 |
| 5 | 5.382 | 8.008 | 12.50 | 8.038 | 0.031 |
| 6 | 6.555 | 9.164 | 12.47 | 9.216 | 0.052 |
| 7 | 7.753 | Still rising at end | — | Unreached | — |
| 8 | 8.717 | Still rising at end | — | — | — |

**A question for another test.** Could one turn's peak speed predict when the first half of the next turn finishes unloading? All six observable pairs were within 0.10 ms in this case. I noticed this after seeing the fourth coil. I used the earlier 1% energy threshold. The 0.10 ms description is retrospective, the observations share one wave, and this is not confirmation. A further test could choose a tolerance in fractions of a turn's travel time before comparing other springs and end masses. Keep speed averaged over each whole turn distinct from speed at its midpoint.

The fourth turn's peak and the next half's threshold differ by 0.00257 ms in the finer model. The precision of that separation matters less than their proximity. For example, the fourth turn's midpoint speed peaks at 6.669 ms. A 5% threshold for the following half gives 6.337 ms. The half never reaches 0.1% before the first whole trough. A 1% crossing is an observation rule and need not be the exact endpoint of an ARA identity.

## Checks

The script uses the same modes and boundary conditions as T479B, differentiates the wire motion and elastic energy in time, and checks total release against the time derivative of the modal energies. It reproduces both archived peak-transfer readings at their own resolutions. Between 48 and 96 elements per turn the time of maximum whole release moved by 0.008 ms, maximum flow by 0.010 ms and the largest absolute timing shift for the coil speed maxima including the final boundary was 0.017 ms. Use the T479 Python environment and run `python check_spring_motion_2026_12_14.py` from this folder. The optional `--plot` flag reproduces the figure.
