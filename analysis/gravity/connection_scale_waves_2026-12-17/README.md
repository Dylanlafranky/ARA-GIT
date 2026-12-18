# Can a relationship tell us where a gravitational wave is in its cycle?

17 December 2026 · Terra · [Question and choices](QUESTION.md) · [Nine simulation results](results.csv) · [Clock sensitivity](timing.csv)

Dylan suggests that light is a child of the Time aspect of spacetime, with Connection and Scale as the parent of spacetime. The [earlier account of the flip](../../../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L519) leaves the physical relationship open. Here I follow what can actually be measured at three places.

1. **The source.** Two black holes orbit each other. The line between them is a relationship whose direction and length can change.
2. **The wave.** One part of the outgoing gravitational wave follows that changing direction particularly closely. This is the part tested here.
3. **The receiver.** A [laser interferometer](https://www.ligo.caltech.edu/page/what-is-interferometer) sends light along two perpendicular arms. The relative phase of the returning beams can reveal differential distortion from a passing gravitational wave. This third step motivates the question. The numerical comparison below contains no laser simulation.

Light also gives us a second kind of measurement. In [GW170817 and GRB 170817A](https://arxiv.org/pdf/1710.05834#page=6), gamma rays from a neutron-star merger reached us about 1.74 seconds after the gravitational-wave signal. Uncertainty in when the gamma rays were emitted matters when comparing propagation speeds. This light came from the source. The interferometer's laser light originated here on Earth.

## Why a line can give two cycles

Put two marks on opposite ends of a diameter. Turn the diameter halfway around. The marks swap ends, but the **line** is back where it started. This symmetry permits a repeating pattern every half-turn. Symmetry alone also permits higher even harmonics. The next choice matters.

Let $(x,y)$ be the projected separation vector, $r^2=x^2+y^2>0$, and let $\phi$ be its direction. Use the [squared shares in the Axiomatic](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L705) as inspiration. My first comparison uses the projections onto two perpendicular directions. My second uses a fresh perpendicular pair, rotated by 45 degrees.

$$
X=\frac{2x^2}{r^2},\qquad
Y=\frac{(x+y)^2}{r^2}.
$$

Subtract the ridge from each. Then

$$
X-1=\cos(2\phi),\qquad Y-1=\sin(2\phi).
$$

This is a useful distinction for Di-ARA. A 90° rotation of the first pair only swaps the two contributions. The 45° rotation supplies the missing coordinate because the doubled angle moves by 90°. Together the readings distinguish the two sides of a turn. They cannot say which end carries which black hole.

The circle and doubling follow algebraically from these choices. The physics question is whether the actual wave follows that angle. For nearly circular inspiral the [standard quadrupole calculation](https://dcc.ligo.org/public/0126/P1600161/016/BBHBasicsANDPFullAuth.pdf#page=3) already explains why its leading component does. A perfectly spherical radial expansion or contraction has no changing mass quadrupole and cannot by itself radiate these waves [in general relativity](https://dcc.ligo.org/public/0170/P2000352/001/final.pdf#page=29). Other components of a real wave can have different frequencies. A constant-amplitude rotating dataset can have the same normalized geometry at arbitrarily different physical strengths.

## Reversing the archived calculation

[T435](../../irrationality_di_ara/T435_blind_ara_binary_inversion/T435_RESULTS_SUMMARY.md) used half the phase of the dominant mode in one simulated merger to recover the axis. I went from the simulated centres to the wave using the nine other near-circular, non-precessing [T439 simulations](../../irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/T439_SAMPLE_SELECTION.json), with mass ratios from 1 to 8. The wave records and the horizon trajectories are separate outputs of the same general relativity simulations. These are retrospective comparisons.

The measured target is the phase of the complex $(2,2)$ mode, recovered by undoing the factor of one half in [the stored arrays](../../irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/T439_predict_waveform_only.py#L96). The source geometry comes from the A and B horizon centres in simulation coordinates. I used the sign convention from T435 and fixed one constant phase offset per method per simulation on the first 20% of the overlapping duration. No time shift was fitted.

The errors below are in degrees of **wave phase**, one full cycle being 360°. I took the median absolute wrapped error at evenly spaced times in each simulation, then the median of those nine medians. The last available orbital turn is a subset of the scored window.

| Input to the phase reconstruction | Remaining 80% of time | Last available orbit |
|---|---:|---:|
| One cycle per directed revolution | 90.60° | 100.37° |
| Two squared comparisons | 1.73° | 32.95° |
| Second derivative of the doubled direction | 1.80° | 29.48° |
| Second derivative including separation squared | 1.62° | 38.80° |

The two comparisons gave smaller errors than the single rotation in all nine scored intervals. The median errors with the paired readings ranged from 0.60° to 4.04°. In the last orbits they ranged from 4.97° to 77.79°. Counting unwrapped cycles over the scored windows gave 1.975 to 1.993 wave cycles per orbital revolution.

The last two rows compare the phase of $d^2z/dt^2$ and $d^2(r^2z)/dt^2$ where $z=(X-1)-i(Y-1)$. The latter uses a leading quadrupole approximation with the coordinate separation. Including the radius improved the error relative to the angular derivative in six of nine runs over the main window and **zero of nine** on the last turn. Halving and doubling the difference step left the late result unchanged in direction. This challenges that specific use of scale. It does not isolate its cause.

## Which moment do we compare?

A second check after seeing the errors moved the waveform time relative to the source by $-5,0,+5$ simulation mass units. I used the same shorter interval for all three by trimming another five units at both ends. The clock offsets are illustrations. I did not choose one to replace the original scores.

| Wave time minus source time | Remaining 80% | Last available orbit |
|---|---:|---:|
| −5 M | 1.58° | 61.28° |
| 0 | 1.73° | 27.85° |
| +5 M | 4.24° | 14.71° |

Here $M$ is the time unit $G M_{\rm total}/c^3$. The change at zero shift relative to the first table comes from trimming. The last few samples have unusually large errors. The discrepancy is sensitive to timing. [Hamilton and Hannam](https://arxiv.org/abs/1807.06331) describe why a single time offset need not map near-source motion to wave phase in numerical relativity. Coordinates, radiation propagation and strong-field source dynamics can all matter. None of the three shifts identifies the physical cause.

## What would take the parent proposal further?

- Establish how to pair a source event with the outgoing wave independently of the phase errors. Test whether that rule transports the final turn in untouched systems. A clock chosen to minimize those same errors would be circular.
- Explain which physical variable sets the wave amplitude. The normalized geometry has no amplitude information. The source trajectory and propagation law have to come from somewhere.
- At the receiver, a shared change in equal arms can cancel while a directional distortion survives. [GW170814](https://ligo.org/science-summaries/gw170814/) used differently oriented instruments to test the distortion pattern. Predict a third instrument's signed response using the other two, an independently specified sky direction, the actual instrument orientations and delays, and uncertainty from detector noise. The standard tensor response is the necessary comparison.

[T439's previous timing miss](../../irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/T439_RESULTS_SUMMARY.md) and [T440's real-strain results](../../irrationality_di_ara/T440_real_strain_two_ended_child/T440_FINDINGS.md) stand. The geometry reconstructs a phase given a trajectory. We still lack a derivation of radiation, its propagation or the proposed origin of light from Connection and Scale.

## Reproduce

Use Python with NumPy, SciPy and h5py. Run `python compare.py` and then `python timing.py` in this folder. The [main script](compare.py) checks the nine archived horizon hashes and the wave-product hashes, samples the coordinate trajectories with cubic splines, uses the stored phase by linear interpolation and writes results.csv. The [sensitivity script](timing.py) reconstructs the paired result directly from the orbital angle and writes timing.csv. The original archive and ARA ledgers are unchanged.
