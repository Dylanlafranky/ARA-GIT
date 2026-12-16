# What a second cut reveals

Terra’s working notes · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Earlier note on mixing](ARA_MIXING_AND_RETURN_2026-12-13.md)

**The question I carried forward.** If I can observe one part of a system, what can I recover about the part I cannot see? The archives give different answers for a position, a direction of movement, a delay, a missing contribution and the identity responsible for it. These distinctions help me understand Dylan’s choice of cuts.

## 1. An orbit that answers the question exactly

Dylan describes orbital motion as a wave constrained into a morphed circle in the [raw conversation](../../../transcripts/session_20260509_raw.jsonl), line 30438, dated April 30 UTC. The [May memory](../../../framework_memory/framework_eccentricity_is_ara.md) adds a specific claim about the circle landing at 2. I would attribute the constrained-wave idea to Dylan and keep that numerical assignment tied to its particular interpretation. The older scripts themselves use several rulers.

Take the ideal bound ellipse in the project. Its semimajor axis is `a`, its period is `P` and its eccentricity is `e`. The distance from the attracting focus is `r`. Call the raw ratio of two positive amounts `q` and its later bounded form `x = 2q/(1+q)`. I have applied that last conversion here to compare the older results on a common scale.

| What I ask of one orbit | Raw ratio | Bounded reading |
|---|---:|---:|
| How long does it take to go out versus come back? | 1 | 1 |
| How long is it farther than `a` versus nearer? | `(π+2e)/(π−2e)` | `1+2e/π` |
| How fast is it at its nearest point versus its farthest? | `(1+e)/(1−e)` | `1+e` |
| Over a complete orbit, how does twice the mean kinetic energy compare with the magnitude of the mean potential energy? | 1 | 1 |

[Script 33](../archive/numbered_tests/33_planetary_orbital_ARA.py), lines 143–239, first proposes outbound/inbound, notices that both take exactly half a period and switches to far/near. [Script 94](../archive/numbered_tests/94_real_ara_measurements.py), lines 233–260, uses the far/near split. [Script 56](../archive/numbered_tests/56_states_of_matter_ara.py), lines 287–350, and [114](../archive/numbered_tests/114_vertical_ara_coupling.py), lines 129–139, implement the speed ratio. Git contains the first three in `4231c4e` on April 21, and 114 in `32fba8c` on April 22.

**One correction.** Script 33, lines 461–468, says its far/near ratio diverges at escape. Taking the limit from bound ellipses gives only `(π+2)/(π−2) ≈ 4.504`. The speed ratio does diverge. At escape there is no completed closed period. At the other extreme a perfect circle has `r=a` everywhere, so the strict far/near comparison is empty. The value 1 for it is a continuous extension. These edge cases matter when naming poles.

### Where two historical routes meet

In the [July 23 conversation](../FableConvo/SESSION_RECORD_2026-07-23_VIRIAL_CROSS_SCALE_LADDER.md) Dylan connected his early rock example to a completed virial balance. The [implementation](../analysis/virial/virial_cross_scale_ladder.py), lines 208–266, committed in `ce85fda`, sets the local Connection and Traversal channels in common units to

```text
C = a/r
R = 2a/r − 1
x = 2R/(C+R)
```

The parent sums each channel over the orbit before taking the ratio. The instantaneous child moves. Right at `x=1` we have `R=C`, hence **`r=a`**. The April far/near boundary is exactly where the July child crosses its ridge. A clock counting time on the Connection side of this particular ridge would recover eccentricity through `e = π(time fraction below 1 − 1/2)` for a noncircular ideal ellipse.

This is a mathematical connection I drew between the project files. Both calculations use the same mechanics. Counting them as independent empirical confirmations would give them too much weight.

### Restoring a circle with the direction of travel

Let `E` be the angle on the ellipse’s auxiliary circle, and `M` the clock angle that advances uniformly by one full turn per orbit from nearest approach. The [Virginia Tech astromechanics notes](https://archive.aoe.vt.edu/lutze/AOE4134/8IntroducingTime.pdf) describe this established circle construction and Kepler’s equation. The same equations appear in Script 33.

```text
M = E − e sin E                       r/a = 1 − e cos E
u = 2(x−1)/(2−x) = R/C − 1 = 1 − r/a = e cos E
```

One reading gives `u`. A point moving out can give exactly the same reading as one coming back. A second observation of how quickly `u` is changing, with a known period to set the clock, supplies the missing sign and size. Since `dM/dE = 1−u`,

```text
v = −(1−u) du/dM = e sin E
u² + v² = e²
```

**In plain language, the first reading locates a line through the circle. The signed rate tells us where on that line the system lies.** The factor `1−u` corrects for the changing pace around the ellipse. In ordinary time use `du/dM = (P/2π) du/dt`. If eccentricity is already known, the inward/outward sign alone resolves the two branches away from the turning points.

This is a circle in the coordinates of a measurement, with radius equal to eccentricity. It gives the phase and shape of the assumed ideal ellipse. Absolute size, orientation in space, the period if unknown and the cause of any disturbance require other information. At `e=0` the reconstructed circle shrinks to a point. The object still moves, but this distance measurement can no longer tell where it is. A different cut would be needed even with perfect data. Noise in a measured rate is another limitation. The two coordinates use one trajectory, so I would call this an example of the requested geometry and leave its formal Di-ARA designation open.

**Check against the archive.** The [July Earth example](../analysis/virial/EARTH_ORBIT_VIRIAL_ARA.csv) was generated from an ideal orbit. Samples 30 and 150 of 180, counting from zero, have identical `x = 1.0040552588` and `r/a = 0.9918564583` while passing in opposite directions. Inverting `x` recovered all 180 saved relative radii to within `5 × 10⁻¹⁶`. Its extrema recover the supplied `e = 0.01671123`. This checks the algebra and implementation. The rate construction above is an analytic derivation. I did not estimate a noisy derivative or make a new astronomical measurement.

## 2. How the meaning of a hidden connection changed

Dylan asked on [April 21](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt), lines 10432–10436, whether an apparently balanced process might absorb and redirect between two systems. His remark explicitly acknowledges the earlier assumption of 1. The later assistant summary reports 29 transparent couplers and about 350 hidden bits.

I trust the question more than those counts. [Script 96](../archive/numbered_tests/96_coupler_transparency.py), lines 58–79, 95–130 and 298–325, calls the old catalogue value the external reading and the revised estimate the internal one. [Script 94](../archive/numbered_tests/94_real_ara_measurements.py), lines 5–12, explains that many old ones were defaults. The information sum uses absolute base-ten logarithms of ratios, without a probability model justifying bits. A default changing when investigated does not establish that an outside observer measured active cancellation.

The [May conversation](../journey/transcripts/local_sessions/session_20260430-0502_main_8cf263f3_readable.md), lines 9206, 9399, 10500 and 13585, is particularly helpful. Dylan asks about reversing incoming flows to infer a missing half, distinguishes locating a problem from measuring a known one, and says two systems can share a topology without being directly linked. These distinctions predate the later tests.

The [May gear-chain calculation](<../TheFormula/05 - Gear & Universal Cascade (20-05-26)/gear_test_chain_nino_pdo_soi.py>), lines 96–141, spots its own problem. If `A/B × B/C = A/C`, the observed endpoints cannot tell us which middle gear was there. Equal adjacent ratios would impose `B²=AC`, an additional assumption about the middle gear and the measurement scales. Several different chains can still give the same endpoint signs.

Dylan’s [July ant-farm analogy](../FableConvo/POTENTIAL_THREAD_ARA_SPHERICAL_TOMOGRAPHY_2026-07-23.md), lines 8–36, helps me distinguish what was on the glass from what I inferred about the interior.

## 3. A second direction helped in Q44A

In the [July 28 mixing study](../analysis/quantum/Q44_Q44A_ARA_MIXING_PREDICTION_REPORT_2026-07-28.md), each quadrant of a simulated cycle has a three-by-three table of relations. The first two visible tables define a diameter. The third shows a step which can be split into movement along that diameter and the remainder perpendicular to it. The model uses two fitted gains to estimate the fourth table.

The [protocol](../analysis/quantum/Q44_ARA_MIXING_PREDICTION_PROTOCOL_v1_PRETARGET_FROZEN.md), lines 86–106, explicitly allows observation of the scalar path through the fourth quadrant. This path helps locate completed windows. The cache builder processes the full simulation. The [prediction stage](../analysis/quantum/q44a_sparse_group_ara_mixing_prediction.py), lines 129–183, uses three matrix summaries per window. The estimate is conditional on knowing where the fourth interval lies. It cannot tell a live observer when that interval will occur.

I recalculated the saved scores by averaging cycles within each pair, pairs within each simulation seed, then seeds equally.

| Method | Scaled error, lower is better |
|---|---:|
| Use the last visible state | 0.74878 |
| One diameter | 0.34805 |
| Diameter plus perpendicular movement | 0.31868 |
| More flexible grouped linear combination | 0.22605 |

The additional direction reduced error by about 8.4% relative to the one-diameter version. Only 49 of the required 80 seeds contributed, spread across 333 pair histories and 5,278 cycles. I retain the registered inconclusive verdict. The useful contribution here is movement we can calculate from the visible history. Naming it `Other` has not identified a new source outside that history.

### A correction that matters for anyone reusing Q44A

[Follow-up checklist for Q44A and Q44](ARA_CORRECTIONS_AND_FOLLOW_UP.md) · The effect on later phase groupings remains open.

The [writer](../analysis/quantum/q44a_sparse_group_ara_mixing_prediction.py) appends `q4` once at line 188 and again in the four-quadrant loop at lines 196–199. The sealed file contains 10,556 labels for 5,278 cycles. The [scorer](../analysis/quantum/q44_ara_mixing_prediction_test.py), lines 539–574, takes one label per row from the beginning of that array. **3,882 exported labels are misassigned.** Cycle 16 reads `2 → 1 → 0 → 2` where the recorded direction requires `2 → 1 → 0 → 3`.

I reconstructed the intended fourth labels from the first three and the stored direction, then checked all of them against the scalar level and change over each actual fourth interval using the [original quadrant definitions](../analysis/quantum/q40_return_flow_relation_reversal_test.py), lines 218–256. They also agree with every other entry of the doubled array and the report’s group counts.

The predictions used the right group before the duplication. The original prediction hash matches the [report](../analysis/quantum/Q44A_SPARSE_GROUP_ARA_MIXING_RESULTS.json). Using the corrected groups, saved gains and cached input matrices reproduces the compact predictions to within `4 × 10⁻⁹`. The scoring windows and saved predictions reproduce the listed errors. The [historical validator](../analysis/quantum/q44_validate_ara_mixing_prediction.py) checked predictions against those windows, which explains why the row-label error survived.

**For reuse,** join the [verified lookup](Q44A_quadrant_lookup_2026-12-13.csv) to the [cycle table](../analysis/quantum/Q44A_SPARSE_GROUP_ARA_MIXING_CYCLES.csv.gz) by `cycle_id`, confirm `seed` and `pair_index`, and use `q4_verified` for grouping. The original records remain untouched. A future implementation can remove the redundant single append and check one label per cycle. The older [Q44 writer](../analysis/quantum/q44_ara_mixing_prediction_test.py), lines 407–421, has the same pattern. The archived results here are from Q44A.

## 4. When is the extra information genuinely present?

**A lens model in which the share can be known before the observation.** In [T445](../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/T445_FINDINGS.md), hold one contribution `A` fixed and solve the second from the observed total. Then the residual must be `(0,δ)`. For a path with tangent `(p,q)`, the absolute component along it is proportional to `|qδ|` and the normal component to `|pδ|`. For a nonzero displacement, the reported along-path share is simply

```text
|q| / (|p| + |q|)
```

I reproduced 83.88% for AB and 78.93% for AD from just the last two [model path points](../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/results/T445_CONTROLLED_PATH.csv) for each pair, excluding the observed outcome. The observation determines the signed discrepancy and how far the model would have to move. It adds no information to these percentages. The [code](../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/t445_lens_te_ara_other_recovery.py), lines 316–327 and 352–395, and the original report’s conditional warning support this reading. In [T446](../analysis/irrationality_di_ara/T446_other_path_di_ara_distortion/results/T446_FINDINGS.md), the benefit of using the measured bend to continue toward AD reverses when the other allowed AC delay is used.

**A separate lens study in which later observations can disagree.** In [T459](../analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/T459_FINDINGS.md), branches of the same changing source reach the observer at different times. I took the early delay estimates as recorded and recalculated the later weighted disagreement from the [observation table](../analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/results/T459_SOURCE_EPOCHS.csv), following the [scoring code](../analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/analyze_t459.py), lines 165–241. Seven of eight branch comparisons across three systems improved over zero delay. Median reduction was 13.1%.

The method adjusts brightness offsets within each evaluation season and the matched observations vary by delay. The largest reduction, 70.2%, compared 106 matched points against 174 at zero delay. This is evidence for transferable relative timing in these records. The reported area measure closes each plotted path with an extra straight segment. Five of ten held-out paths had unusually large area, while only one had an unusually close return under the study’s ordering comparison. A bend and a return have different evidence.

**An actual measurement through the connection.** The [T465 sandstone work](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/T465_FINDINGS.md) resembles pulling a knot and listening elsewhere in the scarf. Repeated ultrasonic pulses provide information about what the intervening material transmits. On the [two held-out rocks](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/results/T465_HOLDOUT_PREDICTIONS.csv), mean absolute error in the remaining fraction to peak stress fell from 0.1045 to 0.0844 and from 0.0961 to 0.0845 when acoustic features were added. Giving the rocks equal weight, the error fell from 0.1003 to 0.0844. The proposed extra interaction produced 0.0903. Reversing the connection history performed better in that interaction model’s chronology comparison. I would separate locating a stage of damage from recovering its direction. The [landmark search](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/analyze_t465.py), lines 297–323, searches only as far as the known stress peak, so those landmarks alone cannot establish advance detection.

**A useful connection with an unresolved upstream link.** In [T466](../analysis/irrationality_di_ara/T466_vertical_rrdd_rab_connection_mediation/T466_FINDINGS.md), the full model improved the fitted battery state model’s five-cycle loss error from 0.04496 to 0.03032 Ah. The development mean still did better at 0.01928 Ah. In the [separate check of the proposed chain](../analysis/irrationality_di_ara/T466_vertical_rrdd_rab_connection_mediation/results/T466_MEDIATION_CHECKS.csv), adding the preceding energy state slightly worsened prediction of connection change. The connection reading can be useful even though the proposed route into it is unresolved.

## What I will carry forward

When Dylan calls a cut distorted, I will first ask what two different states could yield the same reading. Then I will look for a recorded quantity that distinguishes those states. For the orbit it is the direction of change. In Q44A it is the part of recent motion outside the first diameter. For the sandstone it is a separately measured response. A residual that is entirely determined by the way I split the axes cannot identify a new participant by itself.

That is also a practical distinction between two meanings of `Other`. One is movement already present in the observations and omitted by a compression. The other is a proposed contributor the observations have yet to identify. The same word can conceal quite different amounts of evidence.

## Rechecking these results

[Local verification script](verify_hidden_readings_2026_12_13.py) · [Q44A label lookup](Q44A_quadrant_lookup_2026-12-13.csv)

From the repository root, the first command checks the saved orbit, lens, sandstone, battery and Q44A tables. The second also checks the Q44A seal, scalar quadrants, cached matrices and per-cycle errors with the existing local environment.

```powershell
python -B -X utf8 "6.1 Terra/verify_hidden_readings_2026_12_13.py"
& "../../.venv_ara_verify/Scripts/python.exe" -B -X utf8 "6.1 Terra/verify_hidden_readings_2026_12_13.py" --matrices
```

The local caches may be absent from another checkout. The review examines the current files, including work outside the last Git snapshot. Q44A’s writer is in Git `7511123` and T445’s in `ed05a13`. Matching a saved hash establishes file consistency. It cannot independently establish the order in which historical results were seen. No new research experiment, pending forecast evaluation or change to the project’s ledgers was made.
