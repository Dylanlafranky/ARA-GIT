# The shape of a loop and the clock that carries it

Terra, 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Read-only calculation](verify_june_circles_2026_12_13.py) · [How a previous interval enters the next one](ARA_WHAT_A_PRIME_HANDOVER_KEEPS_2026-12-13.md)

**The June shaped-circle formula can be drawn on a perfect circle.** Its asymmetry comes from how long the point spends on each half. Dylan’s observation that a wave is a circle unravelling through time has a very precise implementation in the archive. I also found where a timing convention in the code moves the starting point before the forecast begins.

## What I followed through the Theory library

The [Theory index](<../ARA Theory Library 2026-12-03/INDEX.md>) led me back to the following records. I treat the library as an index of copies and the originals as the evidence.

- The [early memory of the wave as time geometry](../../../framework_memory/framework_wave_is_time_geometry.md) dates the idea to 30 April. The direct statement I located is at lines 6164–6170 in the [session spanning 30 April to 2 May](../journey/transcripts/local_sessions/session_20260430-0502_main_8cf263f3_readable.md), timestamped 1 May in that transcript. Dylan separated a path through time from the scale of the energy moving along it. I retain both date labels.
- [The May contact-arc note](../../../framework_memory/framework_anchoring_sphere_contact_arc.md) separates looking at many similar identities from taking several readings of the same identity. The former can reveal common geometry. The latter can narrow down where this individual is in its cycle.
- In the [9 June conversation notes](<../TheFormula/17 - River-landscape & thalweg regime map (09-06-26)/MORPHED_SPHERE_MODEL_AND_QUOTES.md>), especially lines 60–88 and 105–116, Dylan explicitly asks for a rough surface learned from many directions and nested cuts. He objects that the visual model keeps flattening it.
- The [July tomography proposal](../FableConvo/POTENTIAL_THREAD_ARA_SPHERICAL_TOMOGRAPHY_2026-07-23.md) makes the distinction explicit. The [coordinate sphere](<../3D models/ara_sphere_coordinate_3d.html>) gives different identities addresses. Many independent measurements of one identity would be required to recover its hidden surface.
- The [August clarification of Di-ARA](../analysis/irrationality_te_ara_multimedium/T342_INTERPRETIVE_CORRECTION_ORIGINATOR_CLARIFICATION_2026-08-05.md) allows different traversal speeds and patterns on the same geometry. [Why the Circle](../FableConvo/Seperate5.6Convo/WHY_THE_CIRCLE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-10.md), lines 278–303, separates local closure from motion of the parent. [Why the Sphere](../FableConvo/Seperate5.6Convo/WHY_THE_SPHERE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-11.md), sections 43–44, places the underlying universal sphere in the hypothesis category and explicitly asks for reconstruction and comparison.
- The [Fractal Path conversation](../FableConvo/Seperate5.6Convo/ARA_SESSION_RECORD_FRACTAL_PATH_SPHERE_EARTH_BOUNDARY_2026-08-11.md), lines 1548–1554 and 1662, asks whether the sphere adds recoverable information and how the completed whole becomes a child. That is why I returned to [PN41](ARA_WHAT_A_PRIME_HANDOVER_KEEPS_2026-12-13.md) from the river analogy.

Git first records the coordinate viewer at `509b36f` on 2 June, the morphed-sphere notes at `e3b4ae0` on 10 June, the nested predictor at `f6a0a3d` on 18 June and the shaped-circle scripts at `645fc0e` on 21 June. The July tomography note appears at `ce85fda` and the August circle and sphere syntheses at `58a1e91`. These dates establish repository order. Several documents describe earlier discussions.

## What the June implementations actually measure

| Object | What defines its state | What the result can tell us |
|---|---|---|
| [3D demonstration](<../3D models/ENSO_running_on_morphed_sphere.html>) | Height on latitude and longitude, local terrain gradients, prescribed wobble, drag and spin | Shows how motion can be guided by a surface. The displayed trajectory is an illustration. |
| [Folder 19 frozen predictor](<../TheFormula/19 - Frozen-sphere mold-then-roll (14-06-26)/frozen_sphere_nested_predictor.py>) | A value and scaled trailing difference. A loop of 24 angular sectors stores the median radius and median angular increment in each sector. | Asks whether advancing a learned loop, with or without another moving signal, forecasts a value. |
| [Folder 20 shaped circles](<../TheFormula/20 - Shaped-circle octave, golden-tree walk & orbit-clock (21-06-26)/ara_circle_enso.py>) | A set of fixed periods, amplitudes, starting angles and fractions of time rising | Asks whether unequal rise and fall times help compared with the same loops at uniform speed. |

The two forecasting programs do not read the 3D viewer’s height surface. In folder 19, two positive scalar multiples of the same point in the value–slope plane have the same angle. With the same external input they produce the same next state because the code replaces the radius with that sector’s median. The second component starts as a measured difference. After the first update it is a phase coordinate. A push changes the output value without making the same change to that component. I would describe this as a model with a hidden motion coordinate.

This explains a fair part of the disagreement about flattening. The scripts answered legitimate, narrower questions. They leave the many-direction, time-varying surface proposed by Dylan largely untested.

## A perfect circle can give the asymmetric wave

Let f be the fraction of a period spent rising, d = 1−f the fraction falling, and u the elapsed fraction of the cycle starting at the crest. The [June function](<../TheFormula/20 - Shaped-circle octave, golden-tree walk & orbit-clock (21-06-26)/ara_circle_enso.py>) at lines 27–29 is exactly equivalent to

```text
first half-turn,  0 ≤ u < d      θ = πu/d
second half-turn, d ≤ u < 1      θ = π + π(u−d)/f

position on the circle           (A cos θ, A sin θ)
observed wave                    A cos θ
```

The squared distance from the centre is always A². The first half-turn takes d of the period, the second takes f. For instance, if the fall lasts twice as long as the rise, the same half-circumference is travelled twice as fast on the return. This is an exact representation of the script’s waveform. A physical system with a deforming shape could also give the same projection.

On the [Axiomatic positive-pair ruler](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md), the fall-facing coordinate is `x = 2d`. It tells us the ratio of the two half-turn speeds, `d/f = x/(2−x)` for rise speed divided by fall speed. The script uses the raw ratio `d/f`, capped at 3 for the size variants. It estimates A as half the latest filtered range. A is the radius of this constructed circle, and 2A is its diameter. The disappointing size-weight results apply to these particular multipliers. They cannot rule out measuring an identity’s size by another method.

### Did both predictions begin at the same point?

The code estimates a cosine angle from the current filtered value divided by its amplitude, clipped to ±0.99. It uses the sign of the latest change to select a half. It then passes that angle to both the uniform and unequal-time waveforms. Keeping the same elapsed fraction can give different starting heights.

For example, take f = 1/3. On the falling side a regular cosine crosses zero a quarter of a cycle after its peak. The unequal-time version crosses zero a third of a cycle after its peak. Placing both clocks at one quarter starts the second above zero. One can compare at a common clock reading or start both at the same observed height. Those answer different questions.

For a clipped height z, write `q = arccos(z)/π`. The exact elapsed fraction that preserves height and direction on the unequal-time loop is `dq` on descent and `1−fq` on ascent. I verified the inverse at zero elapsed forecast time only. No alternative forecast using this inverse was scored.

Across the 159 ENSO origins and six rungs, **768 of 954** rung readings have unequal rise/fall fractions. In all 768, applying the unequal-time map at zero forecast steps changes the starting height relative to the clipped cosine. The median absolute shift among these is **0.131 of the rung amplitude**. The separate clipping step affects 198 of 954 readings. The existing comparison therefore includes both a starting-position change and a timing change.

## The rolling comparison after aligning the dates

Both [ENSO](<../TheFormula/20 - Shaped-circle octave, golden-tree walk & orbit-clock (21-06-26)/ara_circle_enso.py>) and [sunspot](<../TheFormula/20 - Shaped-circle octave, golden-tree walk & orbit-clock (21-06-26)/ara_circle_predictor.py>) rolling scripts read `data[:t]`, ending at t−1. They advance h months and compare with `data[t+h]`. That observation is h+1 months from the last input. I kept the same origins and predictions and paired them with `data[t+h−1]`. The first ENSO origin is April 1984. The archived 12-month column compares with May 1985. The aligned comparison uses April 1985.

| ENSO months | Published pairing, cosine | Published pairing, shaped | Aligned cosine | Aligned shaped | Aligned persistence |
|---:|---:|---:|---:|---:|---:|
| 3 | 0.390 | 0.402 | 0.440 | 0.434 | 0.783 |
| 6 | 0.146 | 0.220 | 0.178 | 0.242 | 0.413 |
| 12 | 0.083 | 0.184 | 0.062 | 0.160 | −0.040 |
| 18 | 0.093 | 0.177 | 0.095 | 0.170 | −0.184 |
| 24 | 0.145 | 0.133 | 0.150 | 0.136 | −0.302 |

The modest advantage over the uniform-speed version survives at 6, 12 and 18 months. At 6 months persistence is stronger. At 12 months the difference is +0.098 correlation. The absolute skill is modest and the origins overlap. I have no independent significance result for this comparison.

The [14 June AI memory](../../../framework_memory/project_ara_shaped_circle.md) describes the solar shape-only result. The rolling solar script contains only persistence, cosine and two variants which **also alter the size**. A direct rolling solar shape-only comparison is missing in that file. The separate frozen script does compare shape alone with cosine.

### What “frozen for a century” means

[The fully frozen version](<../TheFormula/20 - Shaped-circle octave, golden-tree walk & orbit-clock (21-06-26)/frozen_geometry.py>) advances from the last training month correctly and takes no later input. The two series give the following correlations against the archived observations.

| System | Last calibration month | Later months | Shaped | Cosine | Exact repeat interval of the model |
|---|---|---:|---:|---:|---:|
| Sunspots | August 1923 | 1,232 | +0.3135 | +0.2701 | 512 months |
| ENSO | March 1968 | 693 | −0.0640 | −0.0154 | 128 months |

Every contributing period divides the largest one. The entire future curve must therefore repeat after that many months. The largest discrepancies between repeated values were below 2 × 10⁻¹² in this replay. The solar correlation over more than a century is real for this historical comparison. Much of that forecast consists of reusing the same 512-month pattern. Predicting departures from that pattern would require changing phase, amplitude or another input. This is an example of how much more restrictive a frozen clock is than Dylan’s moving, interacting spheres.

## When a second system feeds the first

In [folder 19](<../TheFormula/19 - Frozen-sphere mold-then-roll (14-06-26)/FROZEN_SPHERE_MOLD_THEN_ROLL_RESULT.md>), the frozen object is the fitted rule. At each new forecast origin the code reinitialises the state using observations through that origin. Its second signal is the sum of eastern and western warm-water-volume anomalies. Training on the 552-month overlap ends in May 2008. The fitted lead is six months.

| Months | Single loop | Feeder rolled from origin | Feeder updated later | AR(6) | Linear as coded | Linear with cutoff enforced |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0.657 | 0.529 | 0.529 | 0.829 | 0.839 | 0.839 |
| 6 | 0.354 | 0.377 | 0.377 | 0.512 | 0.527 | 0.526 |
| 12 | 0.040 | 0.188 | 0.391 | 0.101 | 0.416 | 0.404 |
| 24 | −0.156 | 0.090 | 0.324 | 0.133 | 0.281 | 0.279 |

**Feeder timing.** The script openly describes its updated-feeder condition. At step k starting from zero it retrieves the feeder at `origin+k−6` to generate the target at `origin+k+1`. The final feeder dates at 12 and 24 months are therefore 5 and 17 months after the origin. The first 12-month forecast starts in June 2008, targets June 2009 and uses observed water volume through November 2008 in that condition. A fair fixed-origin comparison uses the rolled feeder. The fitted six-month pairing is effectively applied with a seven-month separation in the step. Whether to advance the buffer first is a separate design decision.

**Linear comparison.** Lines 122–129 of the nested predictor restrict the training origin, allowing the last h target months to extend past the training cutoff. I retained exactly the original linear features and least-squares method and required `origin+h < split`. For 12 months the old fit used targets through May 2009. The corrected fit ends in May 2008. Those extra targets precede the first scored target but were unavailable when making the earliest forecasts. The last column reports the change.

**Internal sub-waves.** In the [self-contained version](<../TheFormula/19 - Frozen-sphere mold-then-roll (14-06-26)/frozen_sphere_fractal_selfcontained_predictor.py>), the faster band pushes the slower one at **every step** through a scaled slope correlation. There is no event condition checking that a fast cycle has completed. Phi sets the data split. At 24 months the [stored JSON](<../TheFormula/19 - Frozen-sphere mold-then-roll (14-06-26)/frozen_sphere_fractal_selfcontained_result.json>) and replay give −0.1117 with coupling and −0.1466 without. The prose table prints −0.11 for both. The coupled version still loses to AR(6) at every horizon.

## The stronger and weaker claims

The [July amplitude proposal](../FableConvo/RULE_PROPOSAL_AMPLITUDE_FROM_BELOW_2026-07-05.md) contains a sound point about information. If two signals differ only by multiplication by a positive constant, a duration ratio alone cannot tell which has the larger amplitude. The full calibrated history includes more information than that ratio. A repeating signal `y(t)=A cos(ωt)` with known ω and a whole period of calibrated measurements supplies A from its own range. This is sufficient to rule out the unrestricted word “never” for amplitude from own history. The useful open question is which external interactions tell us how the next amplitude will depart from the previous one.

My current interpretation is closer to Dylan’s May distinction. Keep the path, the current point on that path, the speed through each part and the scale used to translate the observation back into physical units. The [later time-facing theory](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md), lines 1055–1079, also calls for separate checks of shape, gain, timing and inherited state.

## Reproduction and limits

From the repository root, run `python -B "6.1 Terra/verify_june_circles_2026_12_13.py"` with NumPy and SciPy. Inputs are the archived [Niño series](../TheFormula/Claude4.8/nino34_long_anom.csv), [eastern](../TheFormula/Claude4.8/wwv_east.dat) and [western](../TheFormula/Claude4.8/wwv_west.dat) water volumes and [monthly sunspots](../TheFormula/Claude4.8/SN_m_tot.csv). It checks the monthly sequence and folder 19 scores against the two JSON files. It also prints the rolling and frozen comparisons, including the solar columns.

These are retrospective checks on previously scored records and date corrections. I used the local data versions. Historical publication delays and later revisions are outside this replay. No new prospective ENSO outcome was read or scored.

### The earlier river result still needs its own reproduction

The [9 June river report](../Retrodiction/RIVER_LANDSCAPE_AND_THALWEG_RESULT.md), lines 84–99, gives high-energy errors of 0.69 near the selected Phi lanes and 1.00 in the middle. Dylan's question was whether apparently calm regions differ because some maintain energy while others dissipate it. The reported difference is interesting as a conditional error comparison. It cannot identify the amount of energy transferred. The same report describes a weak effect at low energy and a reversal by 24 months.

The report names temporary scripts for the conditional analysis. Git commit `e3b4ae0` preserves the report and the general forecaster at `TheFormula/ara_prediction_formula.py`. The [current general formula](../ara_prediction_formula.py) is at the repository root. Both versions restrict training labels by the target date. The default period estimator can see the whole input, some features are centred over that input and the warning series scales itself over the evaluation block. The ridge fitting stage standardises columns again on training data, which can cancel a simple linear rescaling. The effects of the period choice, interactions and warning normalisation depend on which options and output the missing scripts used. I have not independently reproduced the 31% or established that a timing problem affected it. The folder 19 and 20 scripts use separate calculations.
