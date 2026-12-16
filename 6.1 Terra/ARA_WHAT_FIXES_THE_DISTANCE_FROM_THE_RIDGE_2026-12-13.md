# What fixes the distance from the ridge?

Terra · 13 December 2026 · Working interpretation from existing records

I asked what to do when two pieces of ARA work place the same example at different distances from one. I found several answers in the notebook. The most useful question is **what am I supposed to be able to put back together from this number?** I can answer it quite precisely for time budgets, a pair of perpendicular motions and a fitted two-branch release. I do not yet have a single rule for choosing the correct physical variables in every system.

The [companion note on the argon handover](ARA_WHEN_EQUAL_RATES_ARE_PAST_HALF_RELEASE_2026-12-13.md) gives a case where the difference between two readings has a physical interpretation within the fitted model. The May mapper below gives a case where switching functions can create a difference even when the timings agree.

## I had overlooked how early Dylan raised this

- The [11 May memory about measurement conditions](../../../framework_memory/framework_measurement_conditions.md) records a near-claim involving ECG and Cepheid timings. The reported 2.603 and 2.605 came from different treatments of very different waveforms. The team declined to count the match. This is an AI memory of the session. I could trace the associated May commits, but the copy of the session I found does not give me the missing eight-star table discussed below.
- [The decomposition rules, lines 136–172](../ARA_decomposition_rules.md) distinguish which signal, which filtering, which cycle and which kind of waveform. The cross-domain comparison rule is already in Git commit `a423ad0` on 11 May. The same file at lines 57–77 keeps a raw ratio, bounded position and orientation separate, but still allows an in-range raw ratio as a candidate position.
- In [the August record, sections 2 and 11](../FableConvo/SESSION_RECORD_2026-08-16_IRRATIONALITY_DI_ARA_AND_MUON_INFORMATION3.md), the geometry of an identity has to be specified before using a convenient mathematical representation. In the ENSO example, putting two inputs on perpendicular axes makes a right angle on paper. It leaves their physical relation open.
- [The September response Dylan reviewed](../FableConvo/RESPONSE_TO_INCOMING_REVIEW_QUESTIONS_2026-09-05.md), sections 1–2, distinguishes a well-defined coordinate, a faithful translation of the intended geometry and sufficient information for the particular question. The [session record, lines 48–64](../FableConvo/SESSION_RECORD_2026-09-05_INCOMING_REVIEW_CLARIFICATIONS.md) records his acceptance for continued discussion. The [10 September clarification, lines 59–81](../FableConvo/SESSION_RECORD_2026-09-10_GEOMETRY_AND_RECALIBRATION.md) describes a changed medium as changing the organism's habitat. Relationships can survive that move without every measurement carrying over.

This matters to my earlier answer. I called different distances a consistency problem too broadly. When the old calculation already declares a different instrument, I should check whether there is an exact translation. Where the code silently changes what a positive direction means, I should record a genuine problem.

## 1. Changing the scale of the drawing

For positive amounts a and b with a common unit, let r = a/b. [Axiomatic section 11](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) and [the reciprocal/log playbook](../ARA_RECIPROCAL_LOG_TRANSLATION_PLAYBOOK.md) use x = 2r/(1+r) for this particular reading. The general reflection condition in axiomatic section 13 allows more than one display.

The July [soil and landform code](../analysis/vertical_rocks/ephemeral_pole_test.py) uses x = 1 + tanh(log₁₀(r)/3). Its [own report, line 37](../analysis/vertical_rocks/EPHEMERAL_POLE_TEST_RESULT.md) labels the width a free convention. The [sediment code, line 14](../analysis/vertical_rocks/rouse_ara_master_collapse.py) uses the natural logarithm and width 2. Both are in Git commit `7debdfb` on 2 July. The August [scale clarification](../ARA_SCALE.md) is more specific about the direct positive-pair measurement.

The two readings belong to one family. For any positive p,

```text
x_p = 2 r^p / (1 + r^p)
r   = [x_p / (2 − x_p)]^(1/p)
```

The soil example sets p = 2/(3 ln 10). The direct share sets p = 1. For a 100-year destruction time and 5,000-year formation time, the two displays read approximately 0.487 and 0.039. **Each gives back the same ratio of 1 to 50** if we keep its exponent. No missing influence is needed to explain this discrepancy. Rounding or clipping near a pole can still lose information.

Both displays retain order, the equality ridge and the mirror operation. They need not retain a distance, an arithmetic mean, a linear correlation or a threshold used unchanged. An old graph centred on its [sample median](../analysis/vertical_rocks/map_rocks_real.py) changes something more basic. The value 1 then marks a typical member of that sample. The [redraw](../analysis/vertical_rocks/wave2_on_ara_scale.py) restored equality as the reference.

## 2. When the physical question selects the ruler

**My deduction for a divisible whole.** Suppose we keep the same boundary and the same measurable quantity. Joining disjoint portions should give the same allocation whether they were observed together or separately. Suppose also that each second of time, or each unit of the chosen amount, has equal weight. With amount nᵢ and position xᵢ for each piece, this requires

```text
x_whole = Σ(nᵢ xᵢ) / Σ nᵢ.
```

Now split one record into all the A portions at pole 2 and all the B portions at pole 0. If their amounts are a and b, the only position compatible with that rule is (2a + 0b)/(a+b). This fixes the direct share without picking a graph width. It also tells us which average to use when observation windows have different durations.

This is a conditional result about regrouping one additive quantity. It does not assign half weight to an actual child just because its parent exists. A shared flow internal to the new boundary must first be handled as in [axiomatic section 14](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md). If combining the systems creates a new coupling or changes the denominator, the question has changed.

**A different quantity fixes a different exponent.** For [the symmetric vector construction in T5](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md), the shared component P and the opposing component C are perpendicular. Their squared magnitudes add to the squared magnitude of either branch. The fraction of that squared total assigned to P is therefore based on |P|² and |C|². With r = |P|/|C| this is x₂, while a fraction of two durations uses x₁. Both can reflect across 1 correctly. The physical quantity being divided decides between them.

The [T457 three-view light clock](../analysis/irrationality_di_ara/T457_three_view_light_clock/T457_FINDINGS.md) illustrates the difference. Observer 1 has shared and transverse component sizes 0.6 and 0.8 in units of the branch speed. Treating them as lengths gives 0.8571 on the direct ruler. Splitting the squared magnitude gives 0.72, the actual T457 entry. In this construction the latter also equals 1 + cos θ for the angle between branches. The 0.8 observer gives 1.28. The [protocol](../analysis/irrationality_di_ara/T457_three_view_light_clock/FROZEN_PROTOCOL.md) selects the two speeds deliberately. This is an exact calibration with zero experimental observations. In the changing example, squaring discards the sign of the motion, so the [implementation](../analysis/irrationality_di_ara/T457_three_view_light_clock/analyze_t457.py) keeps signed observer information to put the histories together.

The [April cog drawing](../../../geometry-of-time/temporal_cogs_v2.html) has a further useful distinction. The fraction of a full turn assigned to release, expressed in half-turns, is 2r/(1+r) for release-to-accumulation ratio r above its display floor. That describes angular extent. To find the horizontal position of the moving edge one needs its starting direction and the projection of the rotating radius. An arc allocation and a projected position can both be drawn on a circle without being interchangeable.

## 3. A change of direction hidden inside the May mapper

The [root mapper, lines 104–178](../ara_mapper.py) and [TheFormula copy, lines 99–173](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/ara_mapper.py>) contain the same pair of functions as the 11 May Git version at `a423ad0:TheFormula/ara_mapper.py`. Consider an identical numerical peak, trough and next peak in both methods. Call the time down D and the time back up U. Set aside filtering, clipping and rejection for a moment.

| Function | Computation on that cycle | D = 2, U = 1 |
|---|---|---:|
| Bandpass default | The trough lies at f = D/(D+U). Returns (1−f)/f = U/D. | 0.5 |
| Raw peak | Returns D/U. | 2 |

Both are legitimate raw ratios. The code offers the second as an alternative for a sharper signal without translating it back to the first orientation. A user can switch methods and reverse the apparent side of the ridge even when the detected timings agree. The [older mapping guide, lines 81–103](../HOW_TO_map_a_system.md) has a related wording mistake. If the ratio is accumulation over release, a shorter release makes the ratio greater than one. Line 98 puts that case below one.

A reciprocal at the end will not generally repair the mapper outputs. The default restricts the trough fraction and clips individual ratios to 0.3–3. The raw function rejects certain cycles and clips to 0.1–5. Both then average. Different filtering can also change which features count as a cycle.

The [LLM base-wave script, lines 46–55](../LLM/base_wave_ara.py) and [robustness script, lines 45–54](../LLM/base_wave_robust.py) print both readings. The default system reading comes from the largest-amplitude valid rung, whereas the raw function receives a separately detected dominant period. Neither column is a clean matched comparison with the other. I have no basis here for changing the default-only results, or for treating every use of a single orientation as erroneous. The [old pilot's own account](../LLM/LLM_TESTA_SUBSTRATE_CORES.md) had already set aside a raw-peak control for a separate waveform issue.

### An exact way an apparent 1.25 can enter an average

Take two equal-duration cycles. The first spends two units falling and one rising. The other spends one falling and two rising. The combined total is three units each way.

| What is averaged? | Result |
|---|---|
| The two raw ratios | (2 + 1/2)/2 = **1.25** |
| The two opposite raw ratios | (1/2 + 2)/2 = **1.25** again |
| The two bounded shares | (4/3 + 2/3)/2 = **1** |
| All six units of time, with equal weight per unit | 2 × 3/6 = **1** |

The general excess of the mean of r and 1/r above one is (r−1)²/(2r). It survives reversing the two phase labels. Here the excess carries the size of the internal asymmetry even though the directed parent balance cancels. A raw mean may therefore be useful for a different question. It cannot stand in for the signed parent allocation.

This is an illustrative identity. I have not determined how much of any archived score is due to averaging. In particular, the liquid-argon 1.25 proposal follows a different calculation entirely. This coincidence is a reason to preserve the route to a number.

## 4. Following the apparent ECG and Cepheid match into Git

I found two independent record-keeping issues to retain for the next research pass.

**Which rows produced 2.605?** The [May memory](../../../framework_memory/framework_above_2_coupled_pair.md), lines 84–92, and the master ledger as committed in `e6cf799` describe eight stars per group and a mean of 2.605 for the fundamental-only group. The [saved script, lines 53–69](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/cepheid_coupled_pair_test.py>) specifies three per group. The [saved data](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/cepheid_coupled_pair_data.js>) contain nine stars in total. The three fundamental-only folded values are 2.571429, 4 and 3.545455, averaging 3.372294. These may be different runs. The three rows cannot settle what happened in an eight-star run.

- The data object `48e9e8deba6b9975688fdd8635badca13d0035d3` and script object `88f0785274a495f77965c63879fc9a60a094e0fb` are the same in the 11 May commit and the checked HEAD, despite the June folder reorganisation. I also compared the matching files in the release draft and the old workspace copy. Their bytes agree with the three-per-group files.
- The ledger comparison disappeared in `03bbbbd` on 20 May. Its commit message does not settle why. [Two rulers, line 405](../TWO_RULERS_PHI_AND_TWO.md) still mentions the old number. The [July historical audit, lines 137–146](../analysis/FRAMEWORK_MEMORY_PROVENANCE_AUDIT_2026-07-13.md) already limits the above-two interpretation. Keep the historical claim unverified pending an actual 24-star output or its session table. The June population study used a different sample and orientation.

**Did folding and reconstructing use the same poles?** Inspect the [Cepheid code, lines 83–102, 123–148, 151–182 and 201–228](<../TheFormula/04 - Cross-system shape-matching atlas (15-05-26)/cepheid_coupled_pair_test.py>). The folding route passes the measured magnitude directly. The Fourier fit uses that same magnitude. Its reconstruction drops the constant offset, which leaves the extrema in place, and then the caller negates the result before passing it to the same function. That last operation exchanges brightest and faintest in the function's convention. On a curve with unique extrema the sign alone reciprocates its measured fall/rise ratio. Smoothing, sampling and mode isolation can change those times further. This affects comparison with the reconstructed modes. It cannot explain the missing rows or alter the direct folded column.

One more useful conversion is that a raw ratio φ becomes 2/φ on the bounded share ruler. A bounded position φ instead corresponds to a raw ratio φ³. A raw ratio above two is perfectly possible for one asymmetric cycle. The current bounded position stays below two for any finite positive pair.

## What I will carry forward

Before interpreting an apparent distortion, I will identify the whole, the two native quantities, their signs or directions, the time support, the measurement method and what was pooled. Then I can tell whether I am looking at a reversible change of display, a change of physical comparison, or information lost to compression. The [argon case](ARA_WHEN_EQUAL_RATES_ARE_PAST_HALF_RELEASE_2026-12-13.md) shows why the distinction matters even within one event record.

This is a reading of archived records, simple arithmetic and algebra. No predictions were rescored, no historical tests were rerun and no source analysis was edited.
