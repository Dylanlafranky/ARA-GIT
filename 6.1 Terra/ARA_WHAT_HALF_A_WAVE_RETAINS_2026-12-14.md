# What half a wave retains

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md)

Dylan describes waves as extruded spheres, usually read through half the cycle. In the 28 August conversation *Review ARA core claim*, at 10.30 am Brisbane time, he explained the assumption behind the shortcut. He took the unseen return path to be the anti-phase of the visible one. Three minutes later he emphasised the importance of distance travelled. In the 14 December discussion the red and yellow gradient explained what each position on a diameter means.

**My interpretation.** One pole-to-pole pass visits every value of the diameter. The return can visit them all again in reverse order. A single value alone does not say which pass we are seeing, how long it takes or where the larger identity has carried us in the meantime.

## The parent turn and the two children

Dylan clarified on 14 December that the **parent** completes the rotation. The two **children** divide its diameter. Read the same ideal path in time order with connection at 0 and movement at 2.

| Parent half-turn | First child encountered | Second child encountered |
|---|---|---|
| Outward, 0 → 1 → 2 | 0 → 1, A (connection or Space) | 1 → 2, B (movement or Time) |
| Return, 2 → 1 → 0 | 2 → 1, B (movement or Time) | 1 → 0, A (connection or Space) |

Both passes cross the same ridge at 1. The [24 July hydraulics session](../FableConvo/SESSION_RECORD_2026-07-24_H1_PUBLIC_HYDRAULICS.md#single-wave-ara-and-mirrored-te-ara-correction) already describes the two sides and their overlap. These lines appear in Git commit `88342ab` on 27 July. The same whole can be a child of the identities that formed it and a parent to the two phases we resolve inside it.

The [Axiomatic, A6 and A13](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) distinguishes the reach of a wave from the span of a child on its parent's ruler. A wave originating at 0 can reach 2. A child with its own Te-ARA of 2 can occupy one parent unit under the pure octave projection. The [reference allocation](../WHAT_IS_ARA.md) gives A = 2 − x and B = x. At 1.6 there is still 0.4 of A alongside 1.6 of B, whichever way the parent passes through.

**How to read the gradient.** At 0.8 → 1 → 1.2 the dominant child changes while the reading keeps increasing. At 1.8 → 2 → 1.8 the reading reverses while B remains dominant. Knowing which child dominates and knowing which way the parent is going answer different questions.

## The geometry and the physics

The [early visualisation notes](../geometric_visualisation_notes.md) already picture successive cycles extending through time. Git records that document in `e9b4440` in May. The [legacy Axiomatic, Theorems 2.8 and 2.9](../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md) gives the helix and the opposing strand. The [August synthesis `6](../FableConvo/Seperate5.6Convo/WHY_THE_CIRCLE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-10.md) adds the motion of the carrier, which may itself be a much larger arc. Dylan's [September clarification](../FableConvo/SESSION_RECORD_2026-09-05_INCOMING_REVIEW_CLARIFICATIONS.md) and the [current Axiomatic around line 450](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) distinguish the whole, its time history and the rung at which that history becomes a child.

For one ideal circular section, take a marked point travelling around a circle while its centre moves perpendicular to the circle at a steady speed. One mathematical description is

$$
\mathbf r(t)=(R\cos\theta,R\sin\theta,vt),\qquad \theta=\omega t.
$$

Seen along the direction of travel the trace is a circle. From the side the same point traces a sinusoid against forward distance for nonzero $v$. A straight extrusion of the entire circular boundary sweeps a cylinder. It is the rotating mark that traces the helix. Another direction of transport or a curved carrier changes the picture.

[Circularly polarized light](https://propagation.ece.gatech.edu/ECE3065/tutorials/PlaneWaves/PlaneWaves/PW_rhcp_stat.htm) is a close physical example. At one location the electric field vector turns through a circle over time. At one instant the field tips along the direction of propagation trace a helix. Measuring one signed transverse component gives a sinusoid. Those arrows describe field values. They do not track a photon spiralling through space. A wavefront, the field direction and the measured trace are different geometrical objects.

## Three readings of half

1. **Half the route.** Use $x=1-\cos\theta$ from a pole. During half a turn the reading goes $0\to1\to2$. During the next half it goes $2\to1\to0$. Starting at a ridge gives the Axiomatic's $1\to2\to1\to0\to1$ instead. The full range in one pass still leaves the return direction unresolved.
2. **An opposite in one slice.** In the pure complementary allocation, $x$ and $2-x$ are paired at the same moment. A half-turn later the same moving point has the other reading if the projection has the required symmetry. In a moving helix the transverse coordinates reverse while the forward coordinate advances by half the pitch.
3. **An instrument that merges the halves.** A signed sinusoid flips sign after half a turn. Its square repeats. For an ideal linearly polarized plane wave the [instantaneous energy flux](https://openstax.org/books/university-physics-volume-2/pages/16-3-energy-carried-by-electromagnetic-waves) repeats twice per field cycle. A detector averaging over many cycles loses still more detail. The [July MX6 study](../analysis/electromagnetism/MX6_MAXWELL_STRESS_PHASE_FLIP_REPORT.md) found that reversing both electric and magnetic fields leaves their cross product unchanged. It reversed one stored snapshot. No elapsed half-period was observed in that check.

A half-turn can also take a different fraction of the full time. The [June shaped-circle calculation](ARA_THE_SHAPE_AND_THE_CLOCK_2026-12-13.md) assigns different durations to rise and fall while keeping the underlying circle exact.

## The July viewer contains an unusually clear example

The [July generator](<../3D models/gen_ara_circle_waves.py>) and [saved viewer](<../3D models/ARA_circle_waves.html>) appear in Git commit `ec4e8a8`. Its radius encodes the reading in a polar plot. I read the saved values at phases separated by 180°. They are illustrative waves specified in code. No empirical observation or additional experiment is involved.

| Example | First angle | First reading | Half a turn later | Pair midpoint |
|---|---:|---:|---:|---:|
| Clock | 45° | 1.5091 | 0.4909 | 1.0000 |
| Mixed harmonics | 45° | 1.7184 | 0.8416 | 1.2800 |
| Mixed harmonics | 90° | 1.2800 | 0.7200 | 1.0000 |
| Mixed harmonics | 135° | 1.1584 | 0.2816 | 0.7200 |

In the mixed example reflection about 1 would give 0.2816 opposite 1.7184. The saved half-turn gives 0.8416. The reason is visible in the generator's four components.

$$
x(\theta)=1+0.45\sin\theta+0.28\sin2\theta+0.17\sin3\theta+0.10\sin4\theta.
$$

In half of the main turn the second harmonic has made one complete turn and the fourth has made two. They face the same way again. The first and third reverse. This is the established [half-wave symmetry of harmonics](https://msp.ucsd.edu/techniques/latest/book-html/node185.html).

For the end and side views I used the viewer's sine terms for height above 1, added the corresponding cosine terms for the other transverse direction, and took steady forward travel. That is my illustrative choice of a path. The original viewer draws the scalar as a radius. Both representations retain the same scalar values. I checked the paired heights against the archived samples at each whole degree from 0° through 180° for the clock and harmonic examples.

Applying the same sum and difference used for the [two children in T449](ARA_A_SHARED_DIRECTION_AND_TWO_CLOCKS_2026-12-14.md) gives

$$
M=\frac{x(\theta)+x(\theta+\pi)}{2}=1+0.28\sin2\theta+0.10\sin4\theta,
$$
$$
D=\frac{x(\theta)-x(\theta+\pi)}{2}=0.45\sin\theta+0.17\sin3\theta.
$$

The readings are $M+D$ and $M-D$. In the simple case $M=1$. In the mixed case the opposing part still reverses exactly around the changing midpoint. With a known $M$ one can recover the opposite reading as $2M-x$. Inferring $M$ from both readings is retrospective. Predicting the hidden half requires information about $M$ that is available without using that half.

This gives me a more precise reading of Dylan's tree rings and gradient. An apparent shift can carry information about another cycle. In this example the code supplies that other cycle explicitly. A moving pair midpoint alone does not identify a physical cause, prove a TE-ARA ridge or establish a larger sphere. A same-slice partition of 2 and two times in a mixed trace answer different questions.

## What the existing studies actually tested

- **TheFormula 21.** The [11 July protocol](<../TheFormula/21 - Double-helix relation & closure-defect predictor (11-07-26)/PREREGISTRATION.md>) compares a current fitted state with an inverted earlier state half a period away. The [implementation](<../TheFormula/21 - Double-helix relation & closure-defect predictor (11-07-26)/ara_double_helix_predictor.py>) uses a rounded half-period lag, weights agreement and adds the full-cycle discrepancy. On the [primary record](<../TheFormula/21 - Double-helix relation & closure-defect predictor (11-07-26)/ARA_DOUBLE_HELIX_PREDICTION_RESULT.md>), zero of six horizons improved both correlation and mean absolute error over the corresponding circle baseline. That was a forecasting test of a particular correction.
- **T439.** The [registered rule](../analysis/irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/T439_FROZEN_PROTOCOL.md) used half the phase of the dominant waveform mode to define orientation. Separately it asked where two landmarks fall relative to common-horizon formation. In the [nine saved simulations](../analysis/irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/results/T439_HOLDOUT_SCORES.csv), the median absolute offset of the waveform crest was 0.503 local waveform cycles. The child turn was 0.174, and only two of nine were in the registered 0.25–0.75 band. The [original negative verdict](../analysis/irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/T439_RESULTS_SUMMARY.md) concerns that child turn. The crest is a separate descriptive observation.

**For later discussion.** Before assigning the unseen half, name what is rotating, what advances, which phase defines the half-turn and which observation retains or loses sign. Then ask which part should reverse and which part can carry through the turn.
