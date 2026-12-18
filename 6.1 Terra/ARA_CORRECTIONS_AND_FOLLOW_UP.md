# ARA corrections and follow-up

Terra · Opened 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md)

**17 December · [Connection and Scale research](ARA_CONNECTION_SCALE_RESEARCH.md)** brings together the results and [current test order](ARA_CONNECTION_SCALE_RESEARCH.md#open-work). The [pressure follow-up](../analysis/gravity/black_hole_scale_2026-12-17/TIDAL_STRENGTH.md) recovered the recorded model cases with both signed strengths and radius. Pressure gradients and the connection to shared expansion remain open.

**17 December · [Six black hole questions](ARA_BLACK_HOLE_SCALE_2026-12-17.md#cases-to-work-through-with-dylan).** Keep the tracked matter, the boundary of trapping and the global return question separate. Check radial stretching during collapse, pressure, half-radius, the first missing frame and zero normal derivatives. [Calculations](../analysis/gravity/black_hole_scale_2026-12-17/README.md)

**17 December · [The first turn, nine cases for discussion](ARA_FIRST_TURN_EDGE_CASES_2026-12-17.md).** Start with the transfer between the pair and its parent, the three density profiles and the distance ridge that can become unreachable. The June Callisto miss remains in the score. [Findings](ARA_THE_FIRST_TURN_2026-12-17.md) · [Reproduction](../analysis/gravity/scale_connection_2026-12-17/README.md)

These entries remain open for deeper review. The original research files, scores and verdicts are preserved. The checklists below are proposed work for a later session. [Scale and Connection · testing queue](#scale-and-connection-when-testing-begins) · [Pythia and sandstone](#the-pythia-and-sandstone-records)

## Five topics Dylan wants to revisit

**14 December 2026.** Keep these together for the discussion before testing. All five questions are open. The checklist records what we want to understand, without setting a test order or outcome.

- [ ] **Pulsars · [Resistance and a displaced minimum](<ARA_WHEN_THE_PULSAR_PATTERN_TAKES_THE_LEAD_2026-12-14.md#resistance-and-a-displaced-minimum>).** Dylan's alternatives are rising opposition as participation approaches a pole, distortion shifting the balance, or both. The single Hellings–Downs response reaches its minimum at 0.869. The sum with its equal reflection has slope ¾ ln[d/(2−d)]. Keep the difference too, since a tilt can disappear in the sum. Identify a physical measure of participation and work before treating steepness as a force. Ask what could distinguish extra distortion from the asymmetry already in the published response.
- [ ] **[Hydrogen](ARA_HYDROGEN_WHAT_RETURNS_AFTER_ONE_CYCLE_2026-12-13.md).** What returns after one or two child cycles, and which clock measures it? Keep the light period, driven population cycle and excited-state lifetime distinct. Resolve the short interval in test 32.
- [ ] **[Dark matter](ARA_DARK_MATTER_AND_TWO_COSMIC_LANDMARKS_2026-12-13.md).** Can an independently measured connection scale locate a galaxy's core? Keep the galactic question separate from the cosmic density landmarks and the history of the 3.5 exponent.
- [ ] **[Primes](ARA_WHAT_A_PRIME_HANDOVER_KEEPS_2026-12-13.md).** Which features of a handover can be inferred before the next closure, and which require knowing the shorter side or retaining a sieve? Use the corrected PN41 fractions. Keep locating the next prime separate from checking one candidate.
- [ ] **[Gravity](<ARA_WHAT_THE_LENS_BEND_CAN_TELL_US_2026-12-14.md>).** Dylan proposes that gravity may be a symptom of Connection relative to Scale. Ask how independently measured surroundings determine the bending or travel time of a path. Keep any proposed energy loss separate from a change of direction or a delay. See the [lens follow-up](#lens-studies-t444-through-t446).

## Q44A and Q44 — Fourth-quadrant labels

**Confirmed export error. A verified Q44A lookup is available. The downstream impact is still open.**

The [Q44A writer](../analysis/quantum/q44a_sparse_group_ara_mixing_prediction.py) appended the fourth label twice per cycle at lines 188 and 196–199. The resulting array has 10,556 labels for 5,278 cycles. Reading one label per row from the front assigned the wrong quadrant to **3,882 cycles**. For example, cycle 16 was exported as `2 → 1 → 0 → 2`. Its direction requires `2 → 1 → 0 → 3`.

**What is safe to reuse now.** Join the [verified lookup](Q44A_quadrant_lookup_2026-12-13.csv) to the [original Q44A cycle table](../analysis/quantum/Q44A_SPARSE_GROUP_ARA_MIXING_CYCLES.csv.gz) by `cycle_id`. Confirm `seed`, `pair_index` and `q4_as_exported` against the original row, then group by `q4_verified`. All 5,278 IDs are unique and matched. The prediction calculations used the intended groups and the scoring windows were intact. The saved aggregate errors reproduced. A later chart or conclusion grouped by the exported label could still change.

**Next review**

- [ ] Trace which later tables, figures and interpretations actually read the exported `q4` field. Separate them from work using the stored time intervals or an independently calculated quadrant.
- [ ] Rebuild affected summaries with both labels on the same rows. Record changes in group counts, errors and any conclusions about which phase leads or reverses.
- [ ] Inspect the [older Q44 writer](../analysis/quantum/q44_ara_mixing_prediction_test.py), lines 410 and 418–421. It has the same duplicate append. Establish which outputs exist before assigning any impact to Q44 itself. The lookup applies only to Q44A.
- [ ] In a separately versioned repair, write one label per cycle. Check the array length, agreement with the scalar record for every interval, and unchanged predictions and scores. Keep links to the originals and any revised outputs.

**Evidence** · [Detailed review](ARA_WHAT_A_SECOND_CUT_REVEALS_2026-12-13.md) · [Read-only checker](verify_hidden_readings_2026_12_13.py) with `--matrices` · [Original results](../analysis/quantum/Q44A_SPARSE_GROUP_ARA_MIXING_RESULTS.json)

## Q40 and Q40C — Numerical sensitivity near a trough

**Confirmed sensitivity in one example. The effect on the wider results is unknown.**

The [Q40 calculation](../analysis/quantum/q40_return_flow_relation_reversal_test.py), lines 146–175, uses stored matrix entries directly. Their diagonal sum, called the trace, can differ slightly from one. When two nearly equal quantities are subtracted, that small discrepancy can noticeably change what remains.

In the [Q40C example](../analysis/quantum/Q40C_POST_RESULT_DOUBLE_HELIX_RESULTS.json), run 0, pair 2–5, step 256, the trace was 1.000020535. Dividing the matrix by its trace before forming the connected readings gave the following comparison.

| Reading | Original calculation | After restoring trace to one |
|---|---:|---:|
| Signed ZZ component | −0.0000323334 | −0.0000186435 |
| Combined closure `h` | 0.0008976133 | 0.0007470937 |

**Keep two effects separate.** From step 256 to 257 the magnitude of ZZ rises while the combined reading falls under both conventions. The XX component changes sign and becomes small. That explains how different cuts can move in opposite directions. Numerical sensitivity affects the depth of the trough. This example alone cannot settle the physical interpretation of a singularity.

**Next review**

- [ ] Start with the saved example and reproduce both columns. Then compare both conventions across the same Q40 runs, pairs and times. Record the trace error, absolute change and any sign or threshold crossings, especially near zero.
- [ ] First hold the original windows and calibration fixed to measure the numerical effect alone. Then repeat the original calibration and selection procedures with trace restored, keeping the original development and evaluation split. Count changes in trough timing, quadrant assignments, retained cycles, one-turn versus two-turn labels and scores.
- [ ] Check which later studies inherit those arrays or apply the same calculation. Document which conclusions hold under both conventions and which require a qualification or a separately versioned correction.

**Evidence** · [Detailed review and derivation](ARA_WHEN_FOUR_CONNECTIONS_MOVE_2026-12-13.md) · [Read-only checker](verify_connections_2026_12_13.py) with `--case-only` · [Original Q40 quality checks](../analysis/quantum/Q40_RETURN_FLOW_RELATION_REVERSAL_RESULTS.json)

## May cycle comparisons — Clock orientation and the order of averaging

**The numerical results reproduce. Two interpretations need correction.** The saved clock starts at a trough and the measured cuts aim to start at a peak. Flipping the clock reverses the correlations exactly. The sign alone cannot distinguish an engine from a sinusoid. The ENSO value 0.818 is the peak-to-trough duration divided by the return duration on the average curve. The arithmetic mean of the 33 individual ratios under that convention is 1.421. The code calls the maximum-to-minimum duration `rise`.

- [ ] Check which tables or explanations inherit the sign argument in [BP-10](../MASTER_PREDICTION_LEDGER.md), lines 5179–5197, or the average-of-ratios explanation in the [May conversation](../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md), lines 5574–5586. Record start landmark, direction, averaging order and bounded conversion for each comparison.
- [ ] If revisited on new records, specify the alignment, reference waveform and peak rule before examining the curves. The shared minimum at index 82 is a retrospective observation on two averaged remainders. Check how much its location depends on the cut and whether it repeats across independent records.
- [ ] Keep the [BP-9 template comparison](<../TheFormula/02 - Cross-system ENSO forecasting & Formula v4 (20-05-26)/unified_prediction_test.py>) separate. Both branches used the same feeder-selected template, and the Fourier filter saw the completed record. Check later claims of independent selection or a blind forecast against those dependencies.

**Evidence** · [Derivation, original dialogue and numerical checks](ARA_WHAT_0_63_MEASURES_2026-12-13.md) · [Read-only checker](verify_shape_distance_2026_12_13.py) with `--sources`

## May ENSO cascade — Which forecast was corrected?

**Correction already present in the May ledger. The July summary is stale.** The [July audit](../TheFormula/THEFORMULA_MAIN_THREAD_RESULTS_AUDIT_2026-07-11.md), line 34, calls the old +0.532 score leak-free. The [May withdrawal](../MASTER_PREDICTION_LEDGER.md), lines 6894–6919, covers the backward filter. With the replacement filter I reproduced +0.03470 without memory and +0.00252 with six-month memory. Full-record centering before filtering and target-mean adjustment before absolute-error scoring still need separate treatment.

- [ ] Trace downstream use of the old +0.532 and baseline +0.370 numbers. Distinguish retrospective fits, historical reproductions and forecasts computed as of the issue date.
- [ ] For a later timing audit, hold the configuration fixed and check every forecast against the result using only inputs then available. Fit centering on training data, preserve raw forecasts and score absolute errors before any evaluation adjustment. Keep six-month memory matched between versions.
- [ ] Retain the current band sum, estimated future sum, multiplier and carried remainder. Track their signed contributions with a common denominator. Check whether the opposition recurs independently. Avoid choosing the better-looking component on the evaluation record.
- [ ] When testing a claim about coupling strength, check whether free coefficients absorb the constants. The 23 columns in this example span 20 directions. Keep the effects of band location and time-varying interactions separate.

**Evidence** · [Inside the ENSO cascade](ARA_INSIDE_THE_ENSO_CASCADE_2026-12-13.md) · [Read-only checker](verify_shape_distance_2026_12_13.py) with `--sources`

## Bubble mergers — Inconsistent distance and area scales

**Confirmed source mismatch. Physical event selection needs review.** The position and diameter columns give about 0.521 mm per pixel. Area implies 0.09375 mm per pixel in length. All 103 primary pairs fall below the original 0.65 minimum when the same separation is calculated entirely in pixels. T329 and T332 reuse 91 of those primary events. The scores reproduce on the historical rows. Membership in a physically defensible merger sample is unresolved.

- [ ] Check for a published calibration clarification or source erratum. Verify position, area, perimeter and equivalent diameter together, including any image resizing. Start with V03, frame 1909, IDs 1064 and 1083.
- [ ] In a separate version, apply the original geometry to all candidates in consistent units. Recompute radii, isolation, centre distances, ranking and circularity before looking at outcomes. Compare membership by IDs and frame. Inspect candidate images if available.
- [ ] Report coverage against the original minimums before any handover interpretation. If feasible, follow revised membership through T329 and T332 separately. Preserve the previous samples and account for the archive having been opened already.

**Evidence** · [Source audit](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md) · [366 detector rows](bubble_merger_unit_check_2026-12-13.csv) · [Checker](verify_bubble_cuts_2026_12_13.py)

## Bubble velocities — Previous horizontal position enters the vertical field

**Confirmed numerical pattern.** For all 313,357 adjacent same-ID pairs, reported vertical velocity agrees with current y minus previous x times the conversion factor. This affects the bubble input in T342, T343 and its control audit. The revised assessment sets aside the bubble part of the later three-domain sensitivity result.

- [ ] Verify the camera convention and any documented definition of velocity. Start with V35, ID 3594, frames 2215 and 2216. Check the handling of first samples and gaps.
- [ ] Retain the original columns. In a separately labelled review reconstruct both components from consecutive same-axis positions, with a declared rule for missing predecessors. Check whether the original time blocks and phase assignments survive before comparing scores.
- [ ] Trace changes through the bubble rows of T342, T343 and the past-only control audit. Keep the original frozen verdicts and the later exploratory comparisons distinct. The centre-position method in T334 has a different dependency.

**Evidence** · [Source audit](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md) · [Independent reconstruction from positions](ARA_BUBBLES_AND_THE_SECOND_CUT_2026-12-13.md) · [Scale and turn table](bubble_two_cut_readings_2026-12-13.csv)

## Sediment · Which flow goes with the master curve?

**13 December 2026. The reported spread reproduces for seven fixed-stage media. The physical interpretation needs narrowing.** The [22 scenarios](../analysis/vertical_rocks/rouse_ara_expanded.py) cover eight media. The [curve](../analysis/vertical_rocks/rouse_ara_master_collapse.py) omits the pyroclastic case and sets relative forcing K to 0.15 everywhere. At the same dimensionless grain diameter, replacing a scenario’s own K with the reference K puts 9 of 22 across the ridge, including the pyroclastic example when the formula is extended to it. This compares assumptions about the flow. The assigned examples have no paired transport measurements to score.

- [ ] Distinguish the eight-medium table and seven-medium figures wherever this result is summarised. Preserve the two group statistics and the calculation of the spread.
- [ ] For claims about actual transport, identify which rows have co-measured grain, shear and settling or transport observations. Keep mode labels, observed transport and calculated settling separate.

**Evidence** · [Derivation](ARA_WHAT_CHANGES_WITH_SCALE_2026-12-13.md) · [All 22 scenarios](sediment_scale_readings_2026-12-13.csv) · [Read-only calculation](verify_vertical_cuts_2026_12_13.py)

## Rock staircase · Shape, supporting strength and the proposed endpoint

**13 December 2026. The rank correlations reproduce. Two physical labels require correction.** [Itokawa](https://pubmed.ncbi.nlm.nih.gov/16741107/) is a rubble pile despite its elongated shape. The [Haumea occultation](https://www.nature.com/articles/nature24051) conflicts with the simple homogeneous equilibrium description used in [the staircase](../analysis/vertical_rocks/RUNG_STAIRCASE_RESULT.md) and [Triangulation section 8](../ARA_AS_TRIANGULATION_IN_TIME.md). Its spin parameter calculated with the long axis cannot establish breakup or the origin of its satellites. Omitting it leaves a rank correlation of +0.952 in the remaining eleven rows.

- [ ] Check the axes, precision, surface descriptions and structure labels against mission records before assigning mechanisms to other outliers. In particular keep the Proteus and Mimas surface descriptions distinct from the order of their shortest-to-longest ratios.
- [ ] Keep the fitted 165.8 km and 179.9 km locations distinct from the 133.7 km reference stress calculation. There are no sampled radii between 135.0 and 198.2 km. Review independent constraints on supporting strength before identifying a precise threshold.
- [ ] Trace claims about reaching the endpoint through the figures and later summaries. A physical limit needs a gravity and shape model for the rotating body. Keep the original rank result.

**Evidence** · [Calculation and sources](ARA_WHAT_CHANGES_WITH_SCALE_2026-12-13.md) · [What the middle radius adds](ARA_TWO_CUTS_AND_THE_DIRECTION_OF_PULL_2026-12-13.md)

## Formation and erosion · What the clocks measure

**13 December 2026. Equality was assigned for the ripple. The apparent optimum in the rock times is set by the age cap.** The [ripple input](../analysis/vertical_rocks/ephemeral_pole_test.py) supplies 5.7 × 10⁻⁵ years twice. The [cited study](https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2021.662389/full) supports a growth timescale. I found no matching independent 30-minute erasure interval there. The boulder input of 3 × 10⁻⁵ years equals about 947 seconds or 15.8 minutes. Record this value explicitly when using the approximate seconds label.

- [ ] Separate pattern growth, grain replacement, travel and disappearance of the same pattern. Require paired times before describing a measured turnover ridge.
- [ ] Preserve the first plot’s sample-median reference and the later equality reference. Record log base and width next to any numerical landmark.
- [ ] For the 107.96° reading, keep the assumed lifetime law, the 4.6 Gyr cap, the 4.785 km intersection, the grid of bodies and the equal-decade convention with the angle. Check independent lifetime information before giving the angle physical significance.

**Evidence** · [Time comparisons and derivation](ARA_WHAT_CHANGES_WITH_SCALE_2026-12-13.md) · [Original redraw](../analysis/vertical_rocks/wave2_on_ara_scale.py) · [Feature report](../analysis/vertical_rocks/EPHEMERAL_POLE_TEST_RESULT.md)

## PN41 · Mirror fractions overwritten in the prime handover counts

**13 December 2026. Confirmed export error. Corrected lookup available.** The [writer](../analysis/primes/pn41_prime_thalweg_phi.py) at lines 175–178 groups by binary floating point values, then stores the counts under rounded text keys. Some distinct keys have the same text. Later counts replace earlier ones. The histogram omits 353 occurrences in A and 351 in B across 67 region-specific entries. The exact one-third counts in the [report](../analysis/primes/PN41_PRIME_THALWEG_PHI_REPORT_2026-07-23.md) should be 250 and 247 in place of 202 and 198.

**Safe to use now.** All 4,153 [original event rows](../analysis/primes/PN41_PRIME_THALWEG_PHI_RESULTS.json) agree with the independent replay from the 2,000 anchors. Use [exact fraction counts](PN41_exact_split_counts_2026-12-13.csv) for frequencies. The five candidate distances and occupancies, grid optimum and paired bootstrap intervals reproduce. One third remains the winner by mean absolute distance. Phi remains unsupported for this local coordinate.

- [ ] When revising the original writer, group integer gaps as reduced fractions before formatting, and keep shorter-left and shorter-right counts separately. Require histogram totals to equal the number of events in each region.
- [ ] Trace later displays that used the histogram or copied the printed peaks. Keep the [boundary reconstruction](ARA_WHAT_A_PRIME_HANDOVER_KEEPS_2026-12-13.md) separate from the historical verdict.

**Evidence** · [Calculation](verify_pn41_handover_2026_12_13.py) · [Derivation and examples](ARA_WHAT_A_PRIME_HANDOVER_KEEPS_2026-12-13.md)

## TheFormula 19 · Frozen model and dates of incoming information

**13 December 2026. Reproduced the saved sphere scores.** The [nested program](<../TheFormula/19 - Frozen-sphere mold-then-roll (14-06-26)/frozen_sphere_nested_predictor.py>) openly permits new water-volume measurements in its updated condition. They extend 5 months beyond a 12-month origin and 17 months beyond a 24-month origin. The rolled-feeder scores are +0.188 and +0.090. Its separate linear baseline admits targets beyond the training cutoff at lines 122–129. Restricting the response dates changes +0.416 to +0.404 and +0.281 to +0.279. The adjusted comparison wins both fixed-origin cases.

- [ ] Carry these dates and input policies into any later restatement of the [13 June ledger entry](../FableConvo/MASTER_PREDICTION_LEDGER.md). The fitted six-month separation is applied as seven months in the update. Resolve whether the difference is intended.
- [ ] The self-contained code applies a slope push every step. Identify any separate implementation that specifically gates on fast-cycle completion before drawing conclusions about handover. Its stored 24-month correlations are −0.1117 coupled and −0.1466 uncoupled. The report rounds both to −0.11 in error.

## TheFormula 20 · Forecast horizon and starting phase

**13 December 2026. Confirmed one-month scoring offset in the two rolling scripts.** Inputs end at t−1. The code advances h months, then compares with t+h. Keeping the same predictions and using t+h−1 preserves the modest ENSO advantage over cosine at 6, 12 and 18 months. The separate fully frozen script already uses the correct indexing.

- [ ] For a later publication, keep the original table and label the corrected dates. The rolling solar script never scores shape alone. Do not attribute that comparison to it.
- [ ] Decide whether the forecast compares common elapsed time or a common observed position. The original starting angle changes the implied starting height in 768 of 954 ENSO rung readings. The exact inverse has been checked only at zero steps.
- [ ] The [June river report](../Retrodiction/RIVER_LANDSCAPE_AND_THALWEG_RESULT.md) names temporary scripts for its 31% high-energy lane result. Recover the event dates, lane definition, period estimate, preprocessing, selected forecast column and bootstrap units before treating the result as independently verified.

**Evidence for both June studies** · [Timing, assumptions and corrected scores](ARA_THE_SHAPE_AND_THE_CLOCK_2026-12-13.md) · [Reproduction](verify_june_circles_2026_12_13.py)

## TheFormula 10 · Which contacts and directions actually vary?

**13 December 2026. Implementation findings and an interpretation correction.** The [independent replay](ARA_LAYERED_SAND_AND_UNEQUAL_CONTACTS_2026-12-13.md) reproduces four scores for seven variants at each of five horizons. No change to published scores is needed. The broader May summary underplays the separate topological wobble result. A small output change also need not mean the simulated sphere moved only a small distance.

- [ ] **First contact.** The default full, single and topological cascades reuse the same floor vector on both sides of the fine layer. The difference vanishes and the pressure is counted twice. Determine whether that represents two equal contacts by design or a missing neighbour. At higher layers the two inputs share earlier sources. Distinguish these from independently observed neighbours.
- [ ] **Tilt weight.** In the topological model the uncapped mix coefficient ranges from 2.647 to 8.497. All 479 rows use the ceiling of 0.85. The final terrain contact term also reaches its ceiling in 464 rows. Audit the pressure scales and repeated floor contribution before attributing skill to a variable tilt weight. Realised axes can still change.
- [ ] **Projection.** In the full formula, the component called forward changes longitude to first order. The lateral term carries the first-order diameter change. Preserve both distance moved and movement visible through the declared cut. Clarify how moving the surface under a fixed point relates to moving the reading point over a surface.
- [ ] **Historical lead.** At 24 months the clock wobble variant has r = 0.37368 versus 0.19743 for rotation alone. A linear decomposition through the current value leaves partial correlations 0.271 and 0.026. The calendar, orientation rule, choice among variants and dependence between overlapping forecasts are still unresolved. Any future assessment needs its own record.

[Reproduction](verify_layered_sand_2026_12_13.py) · [Single-formula contact pairs](Layered_sand_contacts_2026-12-13.csv). No forecast changes or fresh outcomes were used.

## T341 and T342 · How small a centre movement can be resolved?

**13 December 2026. Measurement sensitivity.** The [reconstruction](ARA_THE_RADIAL_PAIR_AND_THE_TURN_2026-12-13.md) reproduced both archived qutrit summaries. On the final 30% of the record, the radial-cone median absolute log step changes from 1.018559 to 0.896140 when the additional calibration-based minimum is applied to both strengths. The final T342 result is 0.896260. The two original reports stand.

- [ ] Determine whether the very small centre displacements are resolvable given uncertainty in the fitted centres. Choose a minimum from that evidence independently of closeness to e.
- [ ] Keep ratio symmetry, the size of a typical radial step, and actual ordered contraction–expansion returns separate. The two directional medians alone do not establish a sequence of reciprocal steps.

## T424–T426 · Apparatus motion, opening coordinates and gaps in the return

**13 December 2026. Physical interpretation and timing.** The [illustrated review](ARA_WHAT_RETURNED_IN_THE_HOURGLASS_2026-12-13.md), [run register](Hourglass_2026-12-13/runs.csv) and [reproduction](verify_hourglass_2026_12_13.py) preserve the original results. I verified 4,475 Toyoura transitions against the movies and reproduced the T426 16/16 count and all three sampled controls. No fresh trial was performed.

- [ ] **Define the moving identity.** The T424 protocol describes exclusion of flip motion, occupancy targets, median throat speed and three texture lags. The implementation keeps the apparatus flip, uses downstream motion to label activity, takes the upper fifth of absolute vertical flow and uses one texture lag. Label this history as a measurement of the combined apparatus and sand. For grain-specific claims, establish when the throat is visible, register regions to the housing and account for the original camera clock.
- [ ] **Opening and equality.** The first filtered point after an ideal switch is (2α, 2−2α). At α = 0.25 it is exactly the reported landmark. Retain the unfiltered input, the filter and the physical reference time. A parent midpoint of 1 and child equality are different constraints.
- [ ] **Coverage.** Carry both the transition time and age beside each T425 event. In 12/16 terminal rows the last eligible transition was before opening. No run has an eligible step ending at the T426 movement or reclosure start. Do not infer a resolved turn across a missing section. Check how the early calibration period sets the minimum radius before choosing a future instrument.
- [ ] **Clock and forecasting.** Preserve T424’s failed prediction gate. The fitted slopes include one future frame. Activity thresholds depend on the full run. The 17/17 alarm tally uses a 75-frame lookback, while 16/17 had an alarm in the 4–14 frame target interval. Three-frame reclosure is confirmable two frames after its assigned start. Investigate closely repeated images and the 25/30 fps discrepancy before treating short leads as physical times.

## April dark sector · Galaxy evidence and cosmic landmarks

**16 December 2026.** Dylan chose nested cuts and separate galaxy work. [T487 results](../analysis/dark_sector/T487_nested_cuts/README.md) · [Replay and repairs](../analysis/dark_sector/T487_nested_cuts/REPLAY.md) · [Local galaxy record](../analysis/dark_sector/T487_nested_cuts/GALAXIES.md)

- [x] **Terra's 13 December sum.** Corrected 100.03% to 99.93%. The mean absolute relative gap of 0.7675% uses the raw inputs and remains unchanged.
- [x] **BL and BL3 deceleration.** Repaired in replay copies. The formula added 0.5 to q. At M = 0.315, q today changes from −0.0275 to −0.5275 and φ^(2q) from 0.97388 to 0.60189. The separately calculated transition at z = 0.63231 was correct. The BL3 density proxy equals 2 there. BL8's budget is unaffected.
- [x] **BL4 integration and units.** Replayed with logarithmic integration and verified analytically. The printed −0.0 Gyr becomes 13.805 Gyr. Its supplied 0.000047 Gyr equals 47 kyr. Neither result measures a radiation-era transition with the late-time model.
- [x] **BL expansion scores.** The four ARA settings never entered the neighbour weights. The old mean baseline includes the target. Genuine leave-one-out gives 38.19 instead of 37.25. The nested expansion prediction at a fixed matter share is algebraically the Friedmann prediction.
- [x] **Test the fixed April pair.** Inside the approximate Planck joint regions. Outside P-ACT-LB even with residual matter on the dark side. The two estimates of D can agree with each other and both overshoot the fitted D. Preserve all outcomes.
- [ ] **What forces the extra passage?** Specify which boundary requires two units of horizontal travel for same-column D and B. Test the proposed rule without choosing a new exponent from the recovered ratio.
- [ ] **Clock or scale.** The [derivative calculation](../analysis/dark_sector/T487_nested_cuts/METHODS.md#the-rate-check) gives peaks at 1, 2/3 and 2 − √2 using three rulers on the same ideal history. When examining apparent displacement in another system, declare the ruler before measuring the peak.

**13 December 2026.** [Review and source trail](ARA_DARK_MATTER_AND_TWO_COSMIC_LANDMARKS_2026-12-13.md) · [Numerical reproduction](verify_dark_sector_2026_12_13.py). The original paper, ledgers and code remain unchanged.

- [ ] **118 and E19–E24.** Carry 0.47 cm²/g as an upper limit. Zero remains possible. Test 4 is set to true, and the 58.49% void enhancement comes from an assumed 0.2 dex. Separate measured quantities, assigned category scores and assumptions before reusing the 9/9 tally.
- [ ] **119 and E25/E29.** The older baryon gap is 0.393 percentage points or 8.02% relative. Test 6 describes active galaxies as cusped, then scores cores as a pass. The ledger follows the code. Recover any earlier direction commitment. The proposed coupling length and core radius remain untested by the slope comparison.
- [ ] **Meta-ARA pages 2, 5 and 6.** The DM-to-baryon step uses 3.5 in the calculation and 1.5 in the printed cascade. Explain the extra traversal if intended. Preserve BL4's observed 3.49494 and BL6's grid minimum 3.47750 alongside BL8's fixed 3.5. The latter gives 5.38836 against 5.19929 in the P-ACT-LB2 base cosmology fit.
- [ ] **122, BL5 and page 7.** Resolve the constant ratio versus evolving physical densities. The inverse-φ event and acceleration ridge are at different epochs for exponent 3.5. Equality of those epochs would require exponent 3 in the adopted three-component model. Keep the two density equalities separate as well.
- [ ] **Possible revival.** Define a coupling length independently of the dark core. Write down how ARA predicts core radius beyond the known dependence on stellar size and star formation history before comparing against galaxy dynamics.

## May mapper and Cepheids · Phase direction and sample history

**13 December 2026.** [Detailed source trail and algebra](ARA_WHAT_FIXES_THE_DISTANCE_FROM_THE_RIDGE_2026-12-13.md). This review did not rerun any of the original studies.

- [ ] **Map the numerator before comparing functions.** In the root and TheFormula mappers the default uses time up divided by time down. The raw-peak function takes the reciprocal before applying different filters and limits. The difference is already present in Git commit `a423ad0`. Check the mapping guide's line 98 and the two LLM base-wave scripts that display both outputs. Preserve individual phase times and periods. Inverting a clipped average does not restore the opposite mean.
- [ ] **Keep a raw mean separate from a parent balance.** Equal-duration mirror cycles with raw ratios 2 and 0.5 average to 1.25 in either orientation, yet pooled time gives 1. Check each pilot's intended quantity and the correct aggregation before assigning a class or comparing to a landmark.
- [ ] **Cepheid sign.** Folding passes magnitudes as measured. The fitted Fourier curve already uses those magnitudes, then is negated at the call sites in lines 212, 215 and 228. Check all mode comparisons for reversed bright and faint extrema. Keep the direct folded column separate from this issue.
- [ ] **Cepheid sample.** The May memory and ledger in `e6cf799` give eight per group and 2.605 for the fundamental group. The linked data and three copies examined have three per group, averaging 3.372294 for that column. The claim was removed from the ledger in `03bbbbd` and survives in Two Rulers. Find the larger run before relying on the figure. These records do not establish why it differs.

## T373–T375 · What the liquid-argon handover identifies

**13 December 2026.** [Full derivation and existing records](ARA_WHEN_EQUAL_RATES_ARE_PAST_HALF_RELEASE_2026-12-13.md). The original T373 identity correction, T374 failure across axes and T375 intermediate placement result remain separate.

- [ ] **State the two axes and the clock.** T373 equality of interpolated rates puts the instantaneous rate share at 1, the whole-window prompt share at 0.993417 and the cumulative position at 1.238725. For any future comparison retain the timing convention and the separate contributions before and after equality.
- [ ] **Landmark discrimination.** T375's stored profiles give x = 1.244424 for a 50/50 total mixture at all resolutions. A share of 0.503231 would give 1.25. All targets strictly between about 1.231402 and 1.250618 receive the same perfect distance ordering on the saved centres. This is a property of the ranking statistic. It supplies no confidence limits.
- [ ] **Reporting corrections.** The order controls sampled 5, 20 and 21 distinct alternatives out of 21 rows at 3, 5 and 12 energy groups respectively. The original native order still wins. The last three centres span 0.05329, despite the later audit's wording about 0.027. For uncertainty use the detector's own profile and bootstrap information.

## Hydrogen · Naming the clock and checking the return

**13 December 2026.** [Source trail and derivation](ARA_HYDROGEN_WHAT_RETURNS_AFTER_ONE_CYCLE_2026-12-13.md). The original studies and atlas are unchanged.

- [ ] **Resolve the short interval in test 32.** The 2.36 million figure uses 0.676 fs. Its comment gives a formula for 0.0644 fs. April uses a full Lyman-alpha period of about 0.405 fs. Keep a proposed child period separate from a measured emission duration.
- [ ] **Separate the atlas questions.** Keep the April optical-period/lifetime comparison and the May driven population dynamics labelled separately. The weak drive yielded no cycle. The selected moderate case has a median period of 10.35 ns. The atlas stores the 1.596 ns lifetime. Identify whether each energy is the binding or transition energy before reusing the action column.
- [ ] **Check June’s direction of drift.** The reported period/lifetime endpoints give an exponent of about +0.046. The inverse count has the negative sign. Locate the original dipole calculation and confirm the intermediate levels before revising the claim.

## EnergyRatio and the early Fractal Universe records

**13 December 2026.** [Evidence, Git history and calculations](ARA_BEDROCK_AND_THE_HANDOVER_CIRCLE_2026-12-13.md). Review only. Preserve the original historical claims and their later corrections.

- [ ] **Early nesting and midline.** Script 42 groups three decades per window and counts non-rejections. In 237h the static A, B and D formulas are algebraically identical with the same input clamp. Keep the 237i resolution correction beside the first four-system result.
- [ ] **Two different flips.** The 5 July second-harmonic notes §13 exchange rising and falling at a fixed reading and reflect the reading across 1 as though they were the same operation. At a cosine extremum the sine amplitude is zero. Separate amplitude, speed and stored energy before stating which component carries the handover.
- [ ] **Loss and recycling.** The initial bedrock lower bound survives in parts of the revised document. Distinguish projected width, diverted share, permanent loss and delayed return. The scripts set loss to 1 when the first absolute correlation is at most 0.05. Flag those cases as below the chosen threshold when interpreting the physical claim.
- [ ] **WWV comparison.** The 3, 5, 7 and 9 month profiles change the event set, exclusion period and training reference. The triggering negative increment appears in the similarity score. A future check of the subsequent path should retain common starts and controls and score what follows the trigger separately.
- [ ] **EnergyRatio summary.** Carry the July star correction through the overview's reversed within-class sign. The 11-system triangle test checks concentration around a plane. It leaves more general curved relations open.

## What was chosen before scoring

**14 December 2026 · Source and scope checks.** I read the original Codex conversation *Review ARA core claim* with Sol and compared it with the archived reports. The following items matter for a later presentation. The source files remain unchanged.

- **PN26 and PN27.** In the 22 July exchange from 9.47 to 10.22 am Brisbane time, Dylan proposed locating the ridge from a chosen number. He challenged the use of a sieve as soon as he queried how Sol had generated the child waves. The [PN26 result](../analysis/primes/PN26_DOMINANT_PARENT_RIDGE_LOCATOR_REPORT.md) belongs to the partial sieve. The [validated rows](../analysis/primes/PN26_DOMINANT_PARENT_RIDGE_VALIDATED_ROWS_V1_1.csv) give 5,639 first hits and 5,998 top-three hits out of 6,000. The no-sieve rule developed later that morning in the 35 example has its own [PN27 report](../analysis/primes/PN27_EXACT_FIT_CHILD_LIFT_REPORT.md). PN27 asked whether one candidate was prime. PN26 ranked locations for the very next prime. Keep these tasks and scores separate.
- **T382, T389 and T391.** All three run summaries list EMU00066578, EMU00066579 and EMU00066580 at 63, 160 and 400 G. Compare [T382](../analysis/muon/T382_ral_silver_traversal_child/T382_RUN_SUMMARY.csv), [T389](../analysis/muon/T389_spin_antiphase_diara/T389_RUN_SUMMARY.csv) and [T391](../analysis/muon/T391_raw_detector_antiphase/T391_RUN_SUMMARY.csv). These fields were outside the 20/25 G calibration. The archive already contained earlier outcomes for these runs. Describe the chronology as a new comparison on previously examined records. The T391 detector check changes the representation of the same measurements.
- **Prime-wheel reference to check.** [Claims Status](../CLAIMS_STATUS.md) around line 980 and [Provenance](../FableConvo/PROVENANCE_LEDGER.md) around line 2732 cite T230 for supported inheritance. The [master ledger](../MASTER_PREDICTION_LEDGER.md) lists T229 (PN1G, through 29) as supported and T230 (PN1H, through 31) as frozen and unrun, agreeing with [Mapping Primes §§9–10](../FableConvo/ARA_MAPPING_PRIMES.md). The same numbering and statuses appear in the first Git commit containing the T230 heading, `b331203`. For the demonstrated transfer through 29, cite T229. I found no basis in these records to count T230 as a completed success.

## Pulsar studies T441 through T443

**14 December 2026 · [Reading and source comparison](<ARA_WHEN_THE_PULSAR_PATTERN_TAKES_THE_LEAD_2026-12-14.md>)**. All 294 selected medians and both source hashes matched the archived release. The original evidence and scores are unchanged.

- [ ] **T442 figure wording.** The [findings](../analysis/pulsar/T442_ng15_optimal_geometry/T442_FINDINGS.md) around line 127 describe a “horizontal value” of 1. In [panel F](../analysis/pulsar/T442_ng15_optimal_geometry/t442_ng15_optimal_geometry.py) lines 438–455 the horizontal line at y = 1 denotes zero normalized correlation. The horizontal coordinate x = 1 means 90° separation. Give both labels when reusing the figure. The comparison with T441 also changes data span and sample membership.
- [ ] **T443 forecast information.** The [protocol](../analysis/pulsar/T443_delayed_connection_timeslices/T443_FROZEN_PROTOCOL.md) lines 115–128 specifies earlier slices only. The [implementation](../analysis/pulsar/T443_delayed_connection_timeslices/t443_delayed_connection_timeslices.py) lines 230–274 uses earlier training outcomes and the next slice's realized pulsar count in both exposure models. The report mentions the later opportunity at line 992 of the script. Counts change in 7 of 12 forecasts, including 54 to 67. The [validator](../analysis/pulsar/T443_delayed_connection_timeslices/validate_t443.py) lines 118–129 checks indexing and target alignment. Establish when the roster was available before describing this as a forecast from earlier information alone. Keep the existing result conditional on exposure.
- [ ] **T443 comparison and target.** The registered time-only forecast has no rows in the [saved rolling scores](../analysis/pulsar/T443_delayed_connection_timeslices/results/T443_ROLLING_FORECASTS.csv). The full-series time fit answers a separate question. Exposure uses ordinary least squares and the augmented model uses ridge regression. A later comparison isolating added state should hold the fitting rule fixed. The scored target is next-window single-pattern HD signal-to-noise. Predicting the lead in the joint fit would be a separate question.
- [ ] **January distribution.** At local Git commit `14baa9e` the [master ledger](../MASTER_PREDICTION_LEDGER.md) links to T441–T443. The commit contains no files under `analysis/pulsar/`. That directory and `6.1 Terra/` are locally untracked. Before distribution, check a fresh copy for the protocols, scripts, findings, tables, report, figure and instructions for obtaining the source data. Keep local dependency caches and third-party data archives separate from the files selected for release. No Git changes were made in this review.

## Lens studies T444 through T446

**14 December 2026 · [Source trail and derivation](<ARA_WHAT_THE_LENS_BEND_CAN_TELL_US_2026-12-14.md>)**. Interpretation and scope. The recorded numbers and verdicts stand.

- [ ] **T444 scale.** In the [seven rows](<../analysis/irrationality_di_ara/T444_gravitational_lens_distance_time/results/T444_SYSTEM_RESULTS.csv>) the point-mass geometric term equals the isothermal model's total by algebra. The point-mass share follows from the ratio of the two image radii. Keep the match against observed delays separate from these identities.
- [ ] **T445 and T446 direction.** For AD the [78.93% tangent share](<../analysis/irrationality_di_ara/T445_lens_te_ara_other_recovery/results/T445_DECOMPOSITION.csv>) and the roughly 15° starting error describe the same model geometry. Holding the first coordinate fixed forces a vertical displacement. I recovered both relative win flags in all 12,000 [archived rows](<../analysis/irrationality_di_ara/T446_other_path_di_ara_distortion/results/T446_TRANSFER_DRAWS.csv>) from the model tangent and the two retained children without the omitted child's measured delay. Its actual delay sets the signed distance and absolute error. Preserve the original distinction between the internal AB and terminal AD cases.
- [ ] **Identifying the Other.** Distinguish choosing between opposite turns, beating a straight continuation and predicting an independently measured point. For AD the first holds in 99.65% and 99.95% of the local draws under the two AC choices. The second drops from 73.2% to 16.8%. For the third, identify which observation could detect movement in the coordinate that was held fixed. Additional children alone leave that constraint intact.

## The clock in T448 and T449

**14 December 2026 · [Chronology, derivation and source trail](<ARA_A_SHARED_DIRECTION_AND_TWO_CLOCKS_2026-12-14.md>)**. The stored scores stand. These are questions of interpretation and alignment for the later review.

- [ ] **T448 and T448B.** The follow-up was defined after the point result, on the same 16 comparison individuals. Of the [94 paired hours](<T448_point_and_direction_2026-12-14.csv>), 79 aligned positively and 37 were nearer the common centre. The two AUROCs also compare different groups of earlier hours. Distinguish recorded collapse from death. Keep the filename and index identifiers separate.
- [ ] **T449 parent ordering.** The [1,330 exchange rows](<T449_exchange_to_hour_lookup_2026-12-14.csv>) share 702 hour pairs. Both directions map to the same hourly change in 373 pairs. The window establishing the exchange lies inside the hour called “after” in 637 rows. Keep this as an overlapping measurement. A later study of precedence would need separate before and after observations and an explicit treatment of shared hours. Report the short-scale activity inversion separately from the failed lifecycle forecast.
- [ ] **T449 time reversal.** Reversing both already extracted histories necessarily mirrors the first-difference lag correlations. All 338 finite mirrored correlations agreed to rounding. Retain that as an indexing check, separate from any directional evidence. Preserve the original zero-lag result.

## Lifespan and octave readings · 14 December 2026

- [ ] **T454 interpretation.** [The archived forecast](ARA_TWO_PATHS_AT_21_HOURS_2026-12-14.md#t454--what-survives-the-subtraction) uses A + (B − A) = B. Across all 1,486 comparison rows, 2 − B reproduced the relational estimate within 2.1 × 10⁻¹⁵. Describe the change of ruler separately from the subsequent ¼ increment. The saved numbers stand. Keep the division and hour targets separate.
- [ ] **T462 timing.** The two recorded parent positions reproduce every one of 212 interpolated size phases. Cell 2.104's estimated 1.21-second offset comes from bracketing observations three hours apart. Preserve the interpolation label when showing the example.
- [ ] **T474 lower boundary.** [Code and written protocol differ](ARA_WHEN_THE_PARENT_REACHES_ZERO_2026-12-14.md) on whether a negative projected trend is brought to zero before the child contribution arrives. For retention ¼ and gain 1, 26 of 271 primary comparison rows change. The ordering survives, but the gap between gain 1 and ½ falls from 0.000936 to 0.000320. Keep both calculations for review. Any revised uncertainty intervals would have to use the same boundary rule as their point estimates.

[Read-only arithmetic check of the saved rows](verify_ara_paths_2026_12_14.py). No original result was edited.

## T455–T461 · Which information survives the cut?

**14 December 2026 · [Record, sources and interpretation](ARA_THE_ARROW_AND_THE_CLOCK_2026-12-14.md) · [Arithmetic check](verify_ara_clocks_2026_12_14.py)**

- [ ] **T456 calendar alignment.** 150 of 8,214 ledger rows use a longer calendar horizon after filtering. Label lags in retained windows or align on original window IDs throughout. W still increased holdout error at every four-window grain when restricting stored forecasts to exact calendar spans. A proper fixed-calendar rerun remains open.
- [ ] **T457 sign.** The protocol's changing wave stays positive. The script's first recorded version crosses zero. The orientation control has zero error for the former and 0.05033 for the latter. Preserve both versions. T461's light-clock interpretation depends on the implemented one. No change to the fixed-view calibration.
- [ ] **T458–T459 direct reference pairs.** Distinguish values derived through image A from [Bonvin et al., Fig. 3](https://arxiv.org/pdf/1607.01790#page=7) direct estimates and uncertainties. The estimator and later-season alignment comparison used no such change of reference to fit lags.
- [ ] **T459 signed turns.** The August audit identified WFI season 14. Across all 42 stored paths seven forward + reverse sums are ±2π, with one in holdout. Test signed cancellation before reduction modulo 2π. Preserve unsigned U-turns separately. Report actual end-to-end return versus the stated centroid rule, and distinguish three systems from the number of branches.

## Sand, time and the receiver · 14 December 2026

**[Record with the five later cuts](ARA_HOW_A_CONNECTION_CARRIES_FORWARD_2026-12-14.md) · [Arithmetic](verify_ara_handover_2026_12_14.py)**

- [ ] **T469 interpretation.** The calculation of 2/120 checks alignment when depths are reassigned among the five later beds. It also destroys their ordering in time. Withdraw the inference in the findings that common maturation has been excluded. Keep the opening-branch result and its limits. The sphere and paraboloid exchange first place under the two reported errors. A different restarted bed at each time cannot establish a return within one continuing bed.
- [ ] **T473A/B.** Keep the original audit and distinguish a scale selected in development from forecast success on held-out runs. T473B used common starting rows and favoured four spans there. The combined forecast on those later records lost to history alone. The separate T474 clipping question is above.
- [ ] **T475 and T476.** The historical excess has a nonnegative contribution at each join by geometry. It is unchanged by reversing a complete path. Keep direction, observation spacing and the independent function measurement separate. T476 has preparation checks only. No outcome to promote or reject.

## September primes and manuscript · 14 December 2026

**[Reading record and sources](ARA_ONE_STEP_ON_THREE_CIRCLES_2026-12-14.md)**

- [ ] **T477.** Preserve the raw losses alongside the bounded residual. Six eligible full-window gates reached the ceiling. The local predictor's eight losses against persistence include all seven largest gates. Report the opened-history comparison separately from any held-out prime generation claim.
- [ ] **Polygon angle.** Identify the actual rays. For the non-reflex opening between the backward and departing rays, turn and opening add to 180°. A larger one means a smaller other. Establish independently which physical relationship the angle is intended to measure.
- [ ] **Paper §§3–5 and 12.** Mark current allocation, progress of a named lineage, projection coefficient, contribution in parent units and fraction of the whole. Section 3.6 clarifies the alternatives. Section 5.1 still needs an explicit orientation when naming the leading phase.
- [ ] **Paper §§9.6, 10.2.3 and 10.4.** A derivative of the oscillator energy allocation leaves an antipodal ambiguity. Use the matched Q25 comparison 0.11320 versus 0.08687 over 37 eligible primary cells. For T338 write the predicted flow and the update of log activation as distinct steps. See the [September review](../paper_v2/ARA_PAPER_V2_REVIEW_2026-09-19.md).

## Measuring a moving parent · 14 December 2026

**[Reading record, figure and calculations](ARA_WHEN_THE_PARENT_IS_MOVING_2026-12-14.md)**

- [ ] **T309, T317 and T318.** Mark the supplied Galactic velocity in each diagram. T317's deviation can be reconstructed from the internal residual alone. Keep the simultaneous Sun versus collective cut separate from Earth or Jupiter observed half a period apart. Adding Pluto's system lowered the velocity residual on every date and raised the position residual on 6,124 of 14,683 dates.
- [ ] **T356.** Confirm whether each use of a half-swing means one interval at the June detector's scale or uninterrupted travel in one direction. Of 905 free triple intervals, 55 included prominent internal turns and 88 had midpoint velocity opposite to the endpoint label. Events 273 and 293 show why a high absolute speed alone cannot identify the branch. Preserve the 5/7 and 4/5 verdicts and all missed intervals.
- [ ] **Cart phase.** [The early description](../analysis/pendulum_scripts/PENDULUM_DRIVEN_ARA_RESULT.md#L27) and [the transfer table](../analysis/pendulum_scripts/PENDULUM_DRIVEN_ARA_RESULT.md#L33) disagree. The saved calculation gives −0.267° at about 0.49745 Hz in single run 1. Establish the channel, orientation and frequency used for the earlier near-opposition claim before quoting it. Both driven single files contain the cart. The local driven double and triple files lack its trace.

## Oscillators and the parent curve · 14 December 2026

**[T361 source, scores and limits](ARA_WHEN_TWO_GROUPS_SHARE_A_CLOCK_2026-12-14.md)**

- [ ] **Available direction at entry.** The T361B full-cycle sign routine supplied later child information to 5,343 of 690,618 lookups after an initially flat step. At 2,671 of 546,044 scored directions, the first resolved sign also supplied the incoming label. Retain a separate record of unresolved entries in any later causal check. T361's recursive lookup used only the two supplied B points to initialise. Its all-step direction score uses inherited signs, while T361B scores non-flat outgoing steps.
- [ ] **One-cycle clock.** Each 64-point segment spans 63 steps. Concatenating both endpoints retains 10,779 duplicate joins across the held-out pairs. Revisit the lag-63 closure diagnostic and the angular successor record with explicit boundary handling. These quantities do not enter the six whole-wave gates.
- [ ] **Which relationship belongs to the group?** Recoveries at 150, 170 and 190 Ω align with the original synchronisation band. The last known cycle replay had lower whole-cycle error at all three. All nine settings had lower one-step error with the direction split and lower whole-cycle error without it. The next pair's table also met the descriptive local bar at all nine. Keep the shared network, chosen indexing and particular history distinct.
- [ ] **Parent construction.** At 170 Ω inspect which phase groups contribute to the pointwise median before interpreting the 0.993 typical child and 0.495 aggregate correlations. Only 190 Ω passed the aggregate criterion. Inspect the actual and restored aggregate traces at 290 and 340 Ω before calling their negative correlations a flip.

## Locating a reaction · 14 December 2026

**[Sleep, the tension ladder and the granite work](ARA_WHICH_WAY_THROUGH_THE_SAME_POINT_2026-12-14.md)**

- [ ] **Sleep.** Script 64's fourth check evaluates descent only, using assigned values. The April chart supplies the waking and sleeping durations. Separate a ratio of durations, an instantaneous position and the direction of travel when using this example.
- [ ] **T364 and T365.** Compare the same window widths before interpreting differences in replication timing. The two scripts use 31/101 and 10/50 source rows respectively for the replication comparison. In T365 the five scales use overlapping trailing averages of one stress signal. Separate averaging delays from physical lead times.
- [ ] **T365 landmarks and alarm.** [All 83 holdout crossings](T365_all_holdout_crossings_2026-12-14.csv) are now indexed alongside the original 15 nearest the displacement marker. The child half-ridge crossed once, the grandchild half-ridge 61 times. The alarm fired once, seven bins before the largest displacement increment. The fault was already moving. Date each block by when its last sample was available when discussing live use. Keep the failed repetition gate visible.
- [ ] **T366 and T367.** An early acoustic bout can be a genuine event and still fail to locate the larger collapse. The 31 early bouts have no individual causal assignment here. In T367 all five weights were inactive before scoring. Preserve that distinction from a zero holdout score.

## Early consciousness work · 14 December 2026

**[Original proposal, seven replays and EEG sources](ARA_WHAT_CONTINUES_ACROSS_A_LIFE_2026-12-14.md)** · [Reproduce the numerical checks](verify_three_deck_replay_2026_12_14.py)

- [ ] **Script 43 and the April transcript.** Preserve the original record. Correct the flat-line interpretation in any release summary. Both baseline and “full collapse” scored 349 cycles. The final peak-to-peak ranges were 6.578744 and 0.677364. No parent is tracked across the runs.
- [ ] **Script 108 and Claim 78.** The energy comparison failed at 35.71% despite the closing text. Separate the Vicente single case from Xu's four patients. Distinguish absolute gamma power, relative power, metabolism and subjective duration. O1 and O20 remain open.
- [ ] **Scripts 45, 64, 129 and 135.** Review the blind and empirical labels before release. P1 in 45 relaxes its criterion, 64 groups by the value under test, 129 supplies nine true entries and 135 supplies all ten PASS labels. Trace the May memory's reference to 120, which is cosmology in this archive.
- [ ] **EEG provenance.** Recover the exact 600–1200 second segment used for the 30 May Mapping result before claiming replication. Record the rise/decay direction and pairing convention.

## Three vertices and the handover · 14 December 2026

**[Construction and source trail](ARA_THREE_VERTICES_AND_THE_HANDOVER_2026-12-14.md)** · [Read-only checks](verify_three_vertices_2026_12_14.py)

- [ ] **Script 43, first simulation.** The quoted 520.2 turns measure unsigned angular travel in one projection. The sampled net change is 1.061 turns. Neither measures helix pitch or the number of strands. Script 50's ATP statement also needs a narrower label.
- [ ] **Which ridge point?** Name the cut, crest side, parent centre and handover independently. In the ideal tangent construction the two crests and upper parent point determine the contact. An independent record of that contact could test the selected geometry. Unequal child sizes move the contact even for perfect circles.
- [ ] **T472.** The 586 saved near-equality rows match the semicircle identity by construction. Displayed child equality fixes the sum of the native lengths, while a centred join requires those lengths to be equal. Retain the original forecast verdict.

## Phase returns on polygons · 14 December 2026

**[July record and December interpretation](ARA_WHEN_A_PHASE_RETURNS_TO_THE_SAME_VERTEX_2026-12-14.md)** · [Read-only T319 comparison](verify_polygon_returns_2026_12_14.py)

- [x] **Meaning of the first triangle, corrected 14 December.** [Dylan's April and May wording](ARA_WHEN_A_PHASE_RETURNS_TO_THE_SAME_VERTEX_2026-12-14.md#what-the-plus-sign-carries) counts two participant roles and their relative exchange. The changing pair I cited already satisfies his Information³ description. A second physical route is unnecessary.
- [ ] **Phase paths.** Test the alternating phase rule on a route identified independently of its phase record. The parity result follows if every edge flips the signal. Information³ alone does not require that walk.
- [ ] **Six versus eight.** A full lap restores the phase for both. The halfway point carries opposite phase at six and the original phase at eight. Check which relation the Connection reading uses. Keep perimeter count, tiling, number of incident triangles and physical time as separate observables.

## Information exchange and recursive identity · 14 December 2026

- [ ] **MX3E release text.** Two placeholders remain in the [verdict](../analysis/electromagnetism/MX3E_GRANDDAUGHTER_REPORT.md#L64). The [generator](../analysis/electromagnetism/mx3e_granddaughter_harmonic_test.py#L334) uses a plain string for this final section. The [saved results](../analysis/electromagnetism/MX3E_GRANDDAUGHTER_RESULTS.json#L183) give a mean field-power fraction of 0.00173931 and a field/particle state correlation of 0.9988. These values also appear earlier in the report. Preserve the original development status.
- [ ] **A new participant.** Separate first sustained visibility of a pattern from evidence that the pattern enters another exchange. Check the proposed next interaction against competing routes before attributing a unique lineage. The [MX3G comparison](../analysis/electromagnetism/MX3G_GREAT_GRANDCHILD_FLOOR_REPORT.md#L29) is an existing example.

## Scale and Connection when testing begins

**14 December 2026 · [Working hypothesis, examples and April sources](ARA_THE_GEOMETRY_OF_SCALE_AND_CONNECTION_2026-12-14.md) · Proposed work**

For each check, record the cut, scale, phase orientation, prediction, comparison and what would count against the prediction before scoring. Keep the original measurements alongside the 0–2 readings.

- [ ] **Two cogs and a receiver.** Hold the individual wave shapes and periods fixed. Compare aligned cycles with a half-cycle shift. Then change the strength of the link at fixed timing. Predict how much the receiver will carry into the following cycle and check it against an independent reading. Record the opportunity to transfer separately from what crosses.
- [ ] **Scale and shape.** Use the [three illustrative cycles](ARA_THE_GEOMETRY_OF_SCALE_AND_CONNECTION_2026-12-14.md#one-rung-up-same-position-on-the-diameter) to check what the ratio preserves when both durations double and when only their split changes. Then predict the phase split at another observed scale without recalibrating. The arithmetic example alone cannot settle whether the shape recurs in nature.
- [ ] **The link as an identity.** Record source, medium and receiver separately. On unseen cycles, does the link's own accumulation and release improve predictions beyond period, relative phase, overlap, delay, coupling strength and prior receiver response? Use [T361](ARA_WHEN_TWO_GROUPS_SHARE_A_CLOCK_2026-12-14.md#what-the-apparatus-connected) and [T465](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/T465_FINDINGS.md#L7) to identify what was actually measured.
- [ ] **Which pass through the same point?** At the same local reading on the outward and returning paths, see whether an independently measured parent state identifies direction or the next handover better than local history alone. Reserve the timestamps that reveal the answer for scoring. See the [returning circle](ARA_THE_ROLLING_TYRE_AND_SPHERICAL_COLLAPSE_2026-12-14.md#what-changes-on-the-return) and [muon example](ARA_MUON_HALF_TURN_AND_PARENT_TIME_2026-12-13.md#L7).
- [ ] **The unknown vector and light.** From the [two-wave picture](ARA_THE_TWO_WAVES_AND_THE_UNKNOWN_VECTOR_2026-12-14.md#what-survives-moving-the-origin), identify a relative effect that survives moving the origin. Specify what tying the shared direction to expansion and the speed of light would predict beyond the usual expansion and redshift calculation. Keep wavelength and period as separate measurements.
- [ ] **Could Space and Time be children of Connection and Scale?** Define connection, expansion and the order of handovers independently of the distance or clock reading to be explained. Name a distinct prediction and a result that would count against it. Link the proposed role of gravity to the [existing gravity question](#five-topics-dylan-wants-to-revisit). A successful handover test would still leave this parent claim open.

## The Pythia and sandstone records

**14 December 2026 · [Evidence and source trail](ARA_WHAT_AN_ACTIVE_CONNECTION_MEASURES_2026-12-14.md) · [Read-only record checks](check_archive_records_2026_12_14.py)**

- [x] **Locate the 410M recording.** The [3 July loss report](../FableConvo/AUDIT_LLM_FOLDER_2026-07-03.md#L119) is superseded for the [19-checkpoint trace file](../LLM/pythia_curves/llm_raw_node_series_WHOLE_RUN.npz). The June Git blob and all 19 rows of the [closure table](../LLM/pythia_curves/llm_closure_WHOLE_RUN.csv) match. This resolves the file question only. No recapture is necessary to inspect these summaries.
- [ ] **State which ruler each result used.** Reconcile the original 1.272 and 2.187 readings with the mapper, phase orientation and per-cycle transformation before quoting them as bounded diameter values. Preserve the difference between the May triangles per loose trace, June triangles per active trace and actual transfer. Check per-model generation length and active population before comparing runs.
- [ ] **Pythia T338 and T339.** Account for shared motion once. On a fresh hierarchy, distinguish the child relative to its parent from the whole child in the observer's frame. Estimate the parent independently where possible. Compare the proposed half contribution with other weights that also carry a shared shift once. Preserve the original mixed and negative verdicts.
- [ ] **T465 timing.** The [September finding](../../../reviews/ARA_ANALYSIS_AND_RANDOMNESS_REVIEW_ROUND1_2026-09-05.md#L91) applies to 24 development and eight holdout rows. [RF614 pulse 15](ARA_WHAT_AN_ACTIVE_CONNECTION_MEASURES_2026-12-14.md#a-future-pulse-inside-an-earlier-reading) specifically uses pulse 18. A later comparison should start after each baseline is available, refit on eligible development rows and compare all methods on the same eligible holdout rows. Preserve the archived 15.8% gain as originally scored. The effect of the correction remains unknown.
- [ ] **T465 strain and landmarks.** Reconcile the [strain rule](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/FROZEN_PROTOCOL.md#L49) with the seven RF69 decreases retained in the forecast table. Preserve the native paths. Distinguish a maximum found within a window ending at peak stress from a turn recognised during loading. Check the September source-name discrepancy before release.

## T478 spring handover · 14 December 2026

**[First storage cut](../analysis/coupled_springs/T478_spring_handover/README.md) · Simulated measurement and forecast calibration.** This addresses part of the two-cog question. No material test or second orientation has been run.

- [x] **Separate storage and through-flow.** [R244 to R246](../analysis/coupled_springs/T478_spring_handover/results/work_scores.csv#L245) have the same link storage path but different receiver work. A second calculation verifies the timing and both arms. The link count is ambiguous from exterior motion alone.
- [ ] **Follow Dylan's choice of cut.** Discuss whether the next question is pace through the loading cycle or the internal mechanism. If pace, keep this first cut and compare timing at known engagement thresholds with the unchanged failed circular rule. If mechanism, seek independent local engagement evidence. Flipping the outside ruler alone cannot distinguish the matched interiors.

- [x] **[Dylan's grandchild handover](ARA_THE_SPRING_AND_THE_GRANDCHILD_2026-12-14.md).** [T479](../analysis/coupled_springs/T479_coil_grandchild/README.md) used a spring, one turn and one half-turn. At 1% energy remaining, 2/42 selected halves landed within 0.10 of 0.75 on the whole and neither had its coil near 1. The new helix differs from T478's parallel links. The broad physical claim remains open.
- [ ] **Predict the displacement of peak transfer.** In [T479B](../analysis/coupled_springs/T479_coil_grandchild/results/power96.csv), peak power moved to a lower whole reading as the end mass rose in all six series. In [T479C](../analysis/coupled_springs/T479_coil_grandchild/results/pairs.csv), the neighbouring halves retained more similar fractions in all six heavier pairs. A fixed one-half ratio missed. Specify a quantitative shift from geometry and mass before measuring it on fresh examples. Keep storage loss and through-flow separate.

## T480 handover and ridge · 14 December 2026

- [x] **[Peak speed and the next half-coil](ARA_WHEN_THE_NEXT_HALF_UNLOADS_2026-12-14.md).** The original six visible pairs were close. [T480](../analysis/coupled_springs/T480_spring_ridge/README.md) yielded 49/280 timing matches with a reference clock for one turn. The two new eight-turn 5% cases repeated 11/12 observable pairs. The order sometimes reversed. In T480D matching the preparation and the end mass to one turn increased the count from 24 to 55 out of 112, below the consistency requirement.
- [x] **Separate the events.** When the two middle turns traded the lead in their release rates, the whole read 1 ± 0.10 in 32/40 initial settings and 5/40 smoother settings. The whole's storage ridge and a local force balance occurred at different times in the original example. The retrospective halfway clock did better overall.
- [x] **Predict the shift before changing preparation.** The [matched comparison](../analysis/coupled_springs/T480_spring_ridge/results/ridge_shift.png) revealed higher whole storage at the exchange in all 40 smoother releases. This was noticed after scoring. [T481](../analysis/coupled_springs/T481_ridge_gradient/README.md) tested the direction and magnitude on fresh combinations. The first and strongest qualifying central exchanges agreed in all 200 releases. Half the measured release duration remained a more accurate retrospective clock for the whole’s x = 1.
- [ ] **Pitch and speed.** Does pitch change the sign of the speed-to-unloading delay near eight turns? This is separate from predicting where the two central release rates cross.

## T481 gradient and initial energy · 14 December 2026

- [x] **Check both sides of the ridge.** The two turns released more evenly at 1 than at 1.4 and 0.6 in 200/200 cases. The strict gradient passed in only 63/200. Estimating whole storage using those two turns alone gave a smaller error at 1 than at both outer readings in 105/200. [Counts and measurements](../analysis/coupled_springs/T481_ridge_gradient/results/gradient_checks.csv)
- [x] **Score the initial split.** Higher x at each of 160 steps. The end-to-end change was within 0.05 in 34/40. Mean absolute error was 0.0226, against 0.0399 for the reduced chain and 0.0029 for T480 interpolation. The initial split overshot in 37/40. [Matched changes](../analysis/coupled_springs/T481_ridge_gradient/results/change_scores.csv)
- [x] **Hold the split fixed.** The [T482 comparison](../analysis/coupled_springs/T482_quarter_release/README.md) found both shifts below 0.01. The quarter-centre rule missed. The [two overlap terms](../analysis/coupled_springs/T482_quarter_release/results/overlap.csv) changed in the same direction and largely cancelled in each pair.
  - [T481B static feasibility](../analysis/coupled_springs/T481B_static_feasibility/README.md) checked Dylan’s thinner-wire idea and a second preparation with one uniform spring held at two extra points. Both gave 50% in each half while reversing which quarters held more. The extra holds also matched total energy. The release test remains open.
- [ ] **Check the centre of shared release on fresh examples.** After scoring, centring the nine levels on predicted x gave strict falloff in combined rate in 153/200 versus 34/200 around 1. Keep this exploratory finding distinct from the original rate-balance question. [Details](../analysis/coupled_springs/T481_ridge_gradient/results/exploratory.json)

## T482 and T483 · 14 December 2026

- [x] **Timed and relative positions.** [T483](../analysis/pendulum_scripts/T483_ridge_forecast/README.md) used 255 recorded free test swings and 87 driven swings. The free clock comparison passed. The main position comparison failed. Activity weighting gave inconsistent gains. Keep the T356 retrospective comparison separate.
- [ ] **Can the rate difference be predicted?** [T482](../analysis/coupled_springs/T482_quarter_release/results/paired.csv) found 92.18 versus 47.52 µW per turn at the strongest central crossing in the uniform held spring. The ordering reversed with thin wire. Keep local loss separate from power across a boundary. The rate observation was exploratory.
- [ ] **Make the forecast physically consistent.** The T483 fits for delay and position were independent. In [the coverage check](../analysis/pendulum_scripts/T483_ridge_forecast/results/timing_coverage.csv), 33/255 delays clipped to zero. Predict the next start and positive duration, then a bounded within-swing position. Compare against the prior clocks, phase alone and the original fitted rules on independent recordings where possible. Preserve the misses in run 2, the driven case and the inner reversals.

## T484 · 14 December 2026

- [x] **Separate direction from distance on the reused pendulum runs.** [T484](../analysis/pendulum_scripts/T484_spherical_wave/README.md) kept T483's 186/254 early/late calls. Spherical path matching reduced overshoots among those correct calls from 117 to 100. Its peak error went from 15.26 to 12.31 points, with 12.35 for halfway and 11.75 for half the original shift. The planned comparison failed. [Error breakdown](../analysis/pendulum_scripts/T484_spherical_wave/results/error_parts.csv)
- [x] **Check the boundary construction on these recordings.** T484 put 348/348 forecasts inside their own predicted future intervals. Its free clock missed by 230 ms versus T483's 138 ms. Only 156/255 landed inside the actual target swing. This resolves the zero-delay construction on this replay. Improving that clock or confirming it independently remains open.
- [ ] **Does the short useful horizon follow the arm that just turned?** The [20 → 80 ms check](../analysis/pendulum_scripts/T484_spherical_wave/results/horizons.csv) was exploratory. In each free run it beat holding for 2–3 and lost for 1–2. On a fresh recording compare triggers on each arm, keeping the links, timing and controls fixed. Report the driven condition separately. Using the actual future step length is a diagnostic only. T485 below completed the replay on the existing recordings.

## T485 · 14 December 2026

- [x] **Compare arm triggers on the existing records.** [T485](../analysis/pendulum_scripts/T485_mirrored_phases/README.md) found the relative gain for 2–3 versus 1–2 shifted from +18.06° at arm 1 to −0.93° at arm 3. The expected ordering changed in runs 2 and 3. The stronger prediction failed. Both links improved on holding at arm 3 and the small contrast could plausibly have either sign. No switch on run 1 or driven.
- [x] **Read high → low → high in two halves.** The reversed fall gave 5.33% profile error after rescaling each completed side, compared with 4.28% for a circular projection. Copying the fall's duration missed by 167 ms versus 112 ms for using the previous rise. The middle arm's small profile advantage needs a fresh check. [Cycle results](../analysis/pendulum_scripts/T485_mirrored_phases/results/cycles.csv)
- [ ] **Shared and individual turn times.** On fresh data declare the 20 ms alignment window in advance. Separate high–low and low–low alignments. Compare the shared reflection with reflections at each arm's own known turn, linear continuation and holding. Keep 80 ms after confirmation as the target. The [existing 51 close partner readings](../analysis/pendulum_scripts/T485_mirrored_phases/results/alignment_cases.csv) are exploratory and can share physical events.

## T486 · 15 December 2026

- [x] **Run the three pilot checks.** [Report](../analysis/ants/T486_fullness/README.md) · [Results](../analysis/ants/T486_fullness/results/verdict.json). None of the primary criteria passed. Compression passed only in the sensitivity check excluding trips with timestamp conflicts. Do not replace the primary result.
- [ ] **Is near equality associated with continued distribution?** All three experiments had their largest inward minus outward share near 1 among rows with another listed exchange. The 182 last-listed labels have no later bin in the trip to verify. Treat that split as exploratory. Seek separate trip-end observations, earlier calibration of colony state and a new experiment before testing a direction again.
- [ ] **Later textbook work.** Use the [proposed sequence](ARA_TEXTBOOK_AND_MEASUREMENT_PLAN_2026-12-15.md) to test units, inverse recovery, ambiguity and comparison with independent physical records.

- [ ] **Do the two cuts work together?** [Repeated visits](ARA_TWO_PASSES_OF_THE_SAME_ANT_2026-12-15.md) illustrate Dylan’s Di-ARA suggestion. Terra proposed change in distance from the entrance. Separate the benefit of finer measurement from an interaction with fullness. Compare both with ordinary movement history on fresh data. Keep the next location and the trip ending out of the inputs.

## T479B revisited · 16 December 2026

- [x] **Check directional preference and subdivision on the existing release.** [The spring replay](ARA_THE_COIL_AND_THE_SPHERE_OF_DIRECTIONS_2026-12-16.md) found greater integrated transfer towards the moving end at the selected join in 18/18 cases. The clamp share fell with increasing end mass in 6/6 lengths. The two-turn balance was recovered from both turns and all four halves. These are retrospective observations under asymmetric loading.
- [ ] **Which direction would reverse?** Mirror the winding alone, then exchange the end conditions separately. Compare circumferential direction, section power in fixed laboratory coordinates and section power towards the released end. Keep the same cut and window in corresponding coordinates. Distinguish repeating a direction map from physically nesting a spring within another spring.

## Connection, cooling and attention · 16 December 2026

- [x] **Check the archived oxygen spacing.** [Ice calculation](ARA_WHAT_OPENS_WHEN_WATER_FREEZES_2026-12-16.md) used the April 2.75 Å input plus ideal hexagonal stacking. Volume increased 7.02% against 9.07% in the density tables. Using measured cell dimensions reproduces 9.06%. Keep all three readings and their different inputs.
- [ ] **Can the local rule choose the arrangement?** Compare the four neighbours of ordinary ice with four neighbours on each of the two interpenetrating networks of ice VI. Account for pressure and temperature explicitly. Decide what is meant by adding relational information before measuring it.

- [ ] **Revisit [July M2](../FableConvo/PROVENANCE_LEDGER.md#L702).** Retrieve the full original exchange if available. Did Dylan predict closer packing or a more persistent arrangement? The excerpt alone leaves this uncertain. Keep the [water mapping](../FableConvo/ARA_MAPPING_WATER.md#L13) alongside the original verdict.
- [ ] **Which relation survives a wave of steps?** [Penguin huddles](ARA_WHAT_A_CONNECTION_KEEPS_2026-12-16.md) could separate individual movement, neighbour retention and the persistence of group packing. Heat savings would require a separate measurement.

## From dark matter to two moving spheres · 16 December 2026

- [x] **Check Dylan's −1, −1, +2 observation.** [The branch record](ARA_FROM_DARK_MATTER_TO_THE_TWO_SPHERES_2026-12-16.md) shows both launch equations, the corresponding gap rates at all 15 stored stages, nine radius pairs and the later signal paths. The exact arithmetic holds. A homogeneous expanding background gives zero relative acceleration in every direction at its acceleration ridge.
- [ ] **Can one handover predict two transverse measurements?** Specify how an independently identified pair of surfaces would generate a radial stretch and two perpendicular squeezes in a freely falling cloud. Derive the signs and the conversion from speed to acceleration per unit separation. Compare with the [gravity example](ARA_TWO_GRAVITY_CUTS_2026-12-16.md). Repeating one inward rate cannot establish the second perpendicular response.

## Early papers and the ladder · 18 December 2026

- [x] **Check the universal action identity.** [Derivation and source passages](ARA_CONNECTION_AND_SCALE_IN_THE_EARLY_PAPERS.md#when-does-energy-times-period-equal-action). For Paper 5’s convention, a linear restoring force gives $J=ET$ and a cubic restoring force gives $J=4ET/3$. This settles the universal equality only. The original catalogue calculations still use their declared $TE/\pi$ weight.
- [ ] **Before reusing the ladder as mechanical action**, identify the period, energy definition, reference level and conversion to $\oint p\,dq$ for each system. Revisit [Paper 5](../archive/early_papers/The%20Geometry%20of%20Time%20-%20Paper%205.md#L48), the [June synthesis](../ACTION_AXIS_AND_KAM_GROUNDING.md#L8) and the [precision screen](../Mapping/precision_action_ladder_test.py#L5) together. Flag entries for which only a descriptive weight is available.
- [ ] **Separate peak location from occupancy.** [The catalogue comparison](ARA_CONNECTION_AND_SCALE_IN_THE_EARLY_PAPERS.md#what-survives-a-change-of-range) gives 0.8235 and 1.6970 for the same 135 entries with two upper limits. Fix the range and unit of sampling before an independent extension. Keep the five-band peak and any ties.
- [ ] **Keep direction in the half-cycle test.** [Paper 9](../archive/early_papers/paper9_KAM_bridge.md#L64) describes above/below. [Script 21](../archive/numbered_tests/21_KAM_golden_torus_ARA.py#L719) uses longer/shorter. Recover both means before interpreting a change as movement towards a particular pole.

## When revisiting an item

Add the date, files checked, scope, before-and-after results and any change in interpretation here. Mark each item resolved only for the records actually reviewed.
