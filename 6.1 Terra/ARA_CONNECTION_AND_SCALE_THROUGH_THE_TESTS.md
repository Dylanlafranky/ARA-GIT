# Connection and Scale through the tests

Dylan La Franchi’s ARA · Terra’s review of the project records · 18 December 2026

[The journey](ARA_JOURNEY_TO_CONNECTION_AND_SCALE.md) · [Early papers](ARA_CONNECTION_AND_SCALE_IN_THE_EARLY_PAPERS.md) · [The mathematics](ARA_CONNECTION_AND_SCALE_FROM_THE_AXIOMS.md) · [Light](ARA_LIGHT_IN_THE_AXIOMATIC_2026-12-18.md) · [Current notebook](ARA_CONNECTION_SCALE_RESEARCH.md) · [Recheck the arithmetic](#rechecking-the-numbers)

**Where did the connection start doing measurable work?** My clearest answer is the capacitor example. An imbalance could be located **on the link between two things**. That is unusually close to the original idea of following the connection as an identity. The next question is harder. Does keeping that link let us predict what the larger whole will do? Different tests give different answers.

This is a selection of cases grouped by question. The linked reports keep the full procedures. *Frozen* means the project recorded its choices before the relevant evaluation, to the extent indicated by the record. It does not guarantee outside preregistration or independent replication. *Held out* describes the specific quantity withheld. For instance, a position can be withheld while a velocity from the same fitted trajectory is available. A check below starts from saved rows. Reading a report, recalculating a score, and running an experiment from raw inputs are different levels of work.

| Follow the question | Most informative cases | What I would carry forward |
|---|---|---|
| [What did a change of scale reveal?](#the-solar-calculation-and-what-0374-measures) | Solar cycles, small bodies and rotation | Track the denominator and the physical comparison before carrying a number across levels. |
| [Where does the exchange go?](#the-connection-as-an-identity) | Continuity, capacitors, O2-A3 | The link can have an observable balance. A good waveform estimate can give a poor total. |
| [What did averaging remove?](#what-an-average-hides) | MX4–10, T488 | Hold onto position, direction and a scale reference when they matter to the physics. |
| [Can the parent tell us the missing child?](#the-missing-child) | Q24–26, Q33–34, PN37 | A whole relation can fade without reversing. Reconstruction depends on how children interact. |
| [When does contact count?](#when-contact-becomes-connection) | T342–347, T351 | A meeting, a continuing response and a common sequence are different observations. |
| [Does a child locate a larger transition?](#a-child-ridge-near-175) | T350, T355–356, T364–365 | Local alignment can survive when advance warning fails. |
| [Where is the handover?](#the-muon-clock) | T371–378, T400, T418, T423 | Declare the identity, time resolution, rate and accumulated amount separately. |
| [What lasts across a turn?](#time-memory-and-scale) | T470–474, T483–485, T491–492 | Earlier motion can matter. The response horizon and the external inputs can matter more. |
| [How much can motion give back?](#working-backwards-from-gravity) | Dark sector, G1, Sun–Earth–Moon, T493–494 | Relative length can be recovered under specific conditions. A common expansion remains unresolved. |

## Finding the reference

### The solar calculation and what 0.374 measures

[Bedrock](../EnergyRatio/THE_BEDROCK_REFERENCE.md#L161) compared two correlations of the detrended monthly sunspot series, one cycle apart and two cycles apart. [The Python calculation](../EnergyRatio/recycle_v2.py#L48) uses their absolute values. In the branch used for the Sun it reports $1-\min(1,f_2/f_1)$. I repeated the detrending, windowed frequency search and lagged correlations in the [checker](check_connection_scale_journey.py).

| The 3,328 months from January 1749 through April 2026 | Recalculated |
|---|---:|
| Selected period | 133.12 months |
| Absolute correlation at 133 months | 0.557202 |
| Absolute correlation at 266 months | 0.348988 |
| Retained ratio | 0.626323 |
| Drop in that ratio | 0.373677 |

This reproduces the May number from the local `TheFormula/Claude4.8/SN_m_tot.csv`. That input is outside the tracked history. Its SHA-256 is `d8a3346019a4c21f6ccc4d260642eef363262c5650acc54fd71a6d1605f60022`. The checker prints the digest during the full run. The [Git-only option](#rechecking-the-numbers) omits this calculation.

[The July e discussion](../FableConvo/SESSION_NOTES_2026-07-02_E_ARC.md#L51) recognised that $1/e$, $3/8$ and $2-\varphi$ are close together. One statement there needs correction. Suppose the magnitude of the correlation decays as $e^{-t/\tau}$ and a cycle takes exactly one decay time. Then the **retained ratio** between one and two cycles is $1/e\approx0.368$. The statistic called *loss* by the code would be $1-1/e\approx0.632$. The observation is a decline in a correlation measure. Turning it into a fraction of physical energy shed would require a separate calibration. Neither the one-cycle exponential explanation nor a fixed golden transfer follows from proximity to 0.374.

### When size stops explaining shape

The [1 July staircase](../analysis/vertical_rocks/RUNG_STAIRCASE_RESULT.md#L8) reads the same body twice. First ask when it becomes round as self-gravity competes with material strength. Then ask how far rotation carries a rounded body from that reference. In the [first script](../analysis/vertical_rocks/scurve_rungjump_test.py#L70) the reported 166 km is the fitted location of a change of shape in the 29 examples. The broader 42–338 km crossover band comes from varying the assumed strength and density. There is no universal 166 km step in the construction.

I used the reported split and recalculated the rank correlations from the [29 shapes](../analysis/vertical_rocks/scurve_rungjump_test.py#L19) and [12 rotation records](../analysis/vertical_rocks/jump2_rotation_test.py#L20). Rank correlation compares the ordering of two quantities.

| Comparison in the project tables | Rank correlation |
|---|---:|
| Radius and roundness below the split, 14 bodies | −0.033 |
| Radius and roundness above the split, 15 bodies | +0.782 |
| Flattening and equatorial radius, 12 bodies | +0.147 |
| Flattening and mass, same 12 | +0.140 |
| Flattening and rotation relative to gravity, same 12 | +0.963 |

The last row uses $m=\omega^2 a^3/(GM)$. It already combines motion, a size and a gravitational parameter. The flattening $(a-c)/a$ also uses the equatorial radius $a$. Here $c$ is the polar radius. The samples are small and selected, the split was fitted and the two rotation measures share an input. I would use this as a worked example of **a changing comparison**. Gravity helps explain how a rounded whole forms on one cut. On the next it supplies the reference against which rotational distortion is measured. This is a July counterpart of the [December dark-sector example](#where-the-grandchild-disappears).

## The connection as an identity

### Taking the line around both children

The [23 July composition test](../analysis/physics_ladder/ARA_CHILD_PARENT_COMPOSITION_REPORT_2026-07-23.md#L33) asked the same question of a classical string, a transmission line and a free Gaussian quantum probability distribution. Suppose the two adjoining regions each report a total traffic and a release share. Can we recover what crossed the boundary of the combined region?

A transfer from the first child to the second is counted twice in their combined activity, once out and once in. [The code](../analysis/physics_ladder/ara_child_parent_composition_test.py#L175) removes it on both sides before forming the parent. The rule was specified on the string, checked on the transmission line and carried into the Gaussian example.

| Across 4,097 times per model, as reported | Simple child mean, mean absolute error | Activity weighted, internal exchange still counted, mean absolute error | Boundary corrected, largest error |
|---|---:|---:|---:|
| String energy | 0.4224 | 0.3127 | $5.33\times10^{-15}$ |
| Electrical line | 0.4446 | 0.3024 | $2.15\times10^{-14}$ |
| Probability | 0.4160 | 0.5343 | $2.44\times10^{-15}$ |

[Original results](../analysis/physics_ladder/ARA_CHILD_PARENT_COMPOSITION_REPORT_2026-07-23.md#L119) · I recalculated the parent independently from the two outer fluxes and from the two child readings plus the internal transfer on all 161 archived sample rows per model. The largest difference was $4.00\times10^{-15}$. The generality comes from conservation and the same arrangement of boundaries. The inputs already describe each system’s flows.

### Giving the link its own account

The [hidden Other experiment](../analysis/physics_ladder/ARA_HIDDEN_OTHER_RESIDUAL_REPORT_2026-07-23.md#L10) withheld the loss law in three controlled models. It supplied the stored quantity $q_i$ and declared internal transfers $g_i$. The residual $\dot q_i-g_i$ located a sink on oscillator 2, on the resistive link between the capacitors, and on state 2 in the open quantum model. The reports give the correct sink sign for every active sample. In the [capacitor example](../analysis/physics_ladder/ARA_HIDDEN_OTHER_RESIDUAL_REPORT_2026-07-23.md#L54) the link stored no energy. What entered it exceeded what emerged by $RI^2$ in power.

That is one answer to “Who owns the handover?” The upstream side can release more than the downstream side receives. A separate account for the route tells us where to look. If two mechanisms generate the same missing power history, the residual by itself still leaves their identities ambiguous.

### Following the same child through noise

[O2-A2](../analysis/physics_ladder/O2A2_TIME_STREAM_LINEAGE_REPORT_2026-07-23.md#L67) kept a designated stream through time. Its location was supplied. The [implementation](../analysis/physics_ladder/o2a2_time_stream_lineage.py#L233) used past samples to estimate a derivative, subtracted declared transfer and smoothed the result. The [development choices](../analysis/physics_ladder/O2A2_TIME_STREAM_LINEAGE_REPORT_2026-07-23.md#L82) used a trailing cubic over 4% of a record and an exponential half-life of 2%. These are substantial parts of what was being tested.

[O2-A3](../analysis/physics_ladder/O2A3_STATE_SPACE_COMPARATOR_REPORT_2026-07-23.md#L29) compared that method with a causal state-space filter using the same noisy observations. I paired the 32 archived runs of the simulated two-state probability example at 12 dB and recalculated the medians.

| Score | ARA with the child held fixed | State-space filter | Runs favouring ARA |
|---|---:|---:|---:|
| Waveform correlation, higher is better | 0.76161 | 0.68726 | 32/32 |
| Peak-normalised error, lower is better | 0.16457 | 0.23492 | 32/32 |
| Integrated error, lower is better | 0.11751 | 0.03799 | 0/32 |

The shape advantage was specific to this target, noise range and comparator. At [−6 dB](../analysis/physics_ladder/O2A3_STATE_SPACE_COMPARATOR_REPORT_2026-07-23.md#L72) it went away. The [secondary capacitor comparison](../analysis/physics_ladder/O2A3_STATE_SPACE_COMPARATOR_REPORT_2026-07-23.md#L120) had too little signal left in the scored interval. If the question is when a wave bends, the first two rows matter. If the question is how much has reached the next identity, the third matters.

## What an average hides

### July · Force, direction and the apparent balance at 1

[MX4](../analysis/electromagnetism/MX4_LORENTZ_ARA_DATA_REPORT.md#L118) shows why multiplying the average charge density by the average electric field loses part of the force. Charge can be concentrated exactly where the field is different. The missing part is the average product of the two local departures from their means. [MX5](../analysis/electromagnetism/MX5_CHILD_ARA_TEARA_CLOSURE_REPORT.md#L22) measured the effect using one PIConGPU plasma simulation snapshot.

There were three different achievements. Reassembling the resolved children worked to numerical precision. Adding back the **known** discrepancy also closed the account, as it must. The risky calculation tried to estimate some of that discrepancy using where the charge and current were concentrated within each cell and the local field gradients.

I recalculated all three headline scores on the same 9,266 occupied interior cells from the [saved vectors](../analysis/electromagnetism/MX5_CHILD_ARA_TEARA_GRID_CELLS.csv). The [metric called vector correlation](../analysis/electromagnetism/mx4_lorentz_ara_crosswalk.py#L163) is the cosine between the two full lists of vector components. An angle in the third column below is measured separately in each cell.

| Force estimate | Vector similarity ↑ | Median direction error ↓ | Normalised error ↓ |
|---|---:|---:|---:|
| Separate averages | 0.47706 | 61.68° | 0.88785 |
| With child position information | 0.60451 | 48.47° | 0.80186 |
| [Full recovery criteria](../analysis/electromagnetism/mx5_child_ara_teara_closure.py#L175) | ≥ 0.70 | ≤ 45° | ≤ 0.70 |

All improved. None reached the stronger threshold. The median ion share was 1.00023 while the median pair coherence was 0.07184 on 0–2. These are two distribution summaries. They show how a population of nearly balanced strengths can exhibit substantial cancellation. [MX5’s assessment](../analysis/electromagnetism/MX5_CHILD_ARA_TEARA_CLOSURE_REPORT.md#L143) limits this to an instantaneous reconstruction.

The next steps are revealing in their order.

- [MX6](../analysis/electromagnetism/MX6_MAXWELL_STRESS_PHASE_FLIP_REPORT.md) and [MX9](../analysis/electromagnetism/MX9_SCALE_AXIS_ARA_MAXWELL_REPORT_2026-07-23.md#L21) change the sign of one field and then both. Equal channel strengths can stay equal while the direction of energy transport reverses. Reversing both keeps the direction. The relation contains a sign missing from the strengths.
- [MX8](../analysis/electromagnetism/MX8_INFORMATION3_TETRAHEDRON_TRANSFER_REPORT.md#L5) adds the interaction of two binary signs as a third coordinate. It closes the four routes as a tetrahedron exactly. A fixed coefficient for the interaction improved held-out relative error by just 0.00736%, with the interval spanning zero. Representing the relation and estimating its future strength are separate achievements.
- [MX9](../analysis/electromagnetism/MX9_SCALE_AXIS_ARA_MAXWELL_REPORT_2026-07-23.md#L73) builds a ball from two strengths and coherence. [MX10](../analysis/electromagnetism/MX10_CROSS_RUNG_STATE_CONTRACTION_REPORT_2026-07-23.md#L34) asks how fast its measured radius contracts when spatial blocks double. I rescored [version 2](../analysis/electromagnetism/MX10_CROSS_RUNG_STATE_CONTRACTION_RESULTS_v2.json) after the project’s grid alignment correction. Across 120 held-out Warp predictions, mean absolute log error was **0.05775** for one common exponent, **0.05454** for no contraction and **0.04335** for pair-specific exponents. One component held [99.912% of the mean field energy in the stated calculation](../analysis/electromagnetism/MX10_CROSS_RUNG_STATE_CONTRACTION_REPORT_2026-07-23.md#L160). In the [external PIConGPU check](../analysis/electromagnetism/MX10_CROSS_RUNG_STATE_CONTRACTION_REPORT_2026-07-23.md#L175) the common model narrowly improved on flat over all scored rungs, yet had 6.25 times the local model’s error on the larger rungs.

This puts a limit on reading the ball literally. The mathematics permits the same state geometry while the speed of mixing depends strongly on the chosen pair and its participation.

### December · How the wire changed the question

[T478](../analysis/coupled_springs/T478_spring_handover/README.md#L5) keeps storage separate from transfer through either end. A spring can be most loaded while its two ends still travel together. [T479](../analysis/coupled_springs/T479_coil_grandchild/README.md#L5) could not reliably locate the end of a half-coil release from the whole reading. The apparent 0.75 alternative also missed. [T480](../analysis/coupled_springs/T480_spring_ridge/README.md#L5) then looked where the two middle coils traded the lead in releasing energy. In 32 of 40 new simulated settings the whole was within 0.10 of its storage ridge at that exchange.

The order matters. [T481](../analysis/coupled_springs/T481_ridge_gradient/README.md#L5) found that the central pair released more evenly at the ridge than at either outer checkpoint in 200 of 200 simulated releases. That is evidence about the *region*. In [T482](../analysis/coupled_springs/T482_quarter_release/README.md#L5) Dylan left direction open. I predicted a shift of about +0.103 after moving energy within the two halves. The two shifts were −0.00352 and +0.00336. My proposed weighting failed to forecast the shift.

[T488](../analysis/coupled_springs/T488_rung_participation/README.md#L27) turned the problem around. Could outside markers reveal what the four grandchildren actually held? The same four extensions were compatible with 26.72% or 40.09% of the energy in the first section. The first method missed its combined criterion. [T488B](../analysis/coupled_springs/T488_rung_participation/README.md#L47) added the opposite side of the wire and a lighter reference pull, then checked 35 new simulations.

| Mean absolute error in percentage points of whole energy | 35 new cases | 20 with matched marks |
|---|---:|---:|
| Equal quarters | 6.790 | 6.605 |
| Original markers | 1.419 | 2.268 |
| Both sides with their difference, no reference | 6.224 | 6.451 |
| Two sides averaged, with reference | 0.307 | 0.426 |
| Two sides retaining their difference, with reference | **0.075** | **0.081** |

I recalculated the errors from the [predictions](../analysis/coupled_springs/T488_rung_participation/opposite_results/predictions.csv) and [wire energies](../analysis/coupled_springs/T488_rung_participation/opposite_results/targets.csv) at 96 elements per turn, before rounding. The two views plus reference beat the average plus reference in all 30 held configurations. The [resolution check](../analysis/coupled_springs/T488_rung_participation/README.md#L79) raised error to 1.017 points at 1 µm rounding. This is a static, linear elastic model. The successful inverse needed a stiffness reference. It did not observe microscopic connections breaking.

## The missing child

### What the two-level checks established

The [July Landau–Zener report](../analysis/quantum/LANDAU_ZENER_ARA_CROSSWALK_REPORT_2026-07-23.md#L249) records twelve passed checks. The [first 10,000 random cases](../analysis/quantum/validate_landau_zener_ara_crosswalk.py#L100) solve a two-by-two eigenvector problem and compare the answer with the proposed structural coordinate. The [other 10,000](../analysis/quantum/validate_landau_zener_ara_crosswalk.py#L169) form the final probabilities from the stated exponential and test their range, sum and normalisation. Those two checks have different strengths. The latter uses the transition formula to construct the values it checks. It does not independently evolve 10,000 driven systems. [My equal-path comparison](ARA_CONNECTION_AND_SCALE_FROM_THE_AXIOMS.md#a-complete-curve-that-still-leaves-the-scale-unknown) uses the same ideal formula to show what another measurement could distinguish.

### July · A relationship with an amplitude of its own

[Q24](../analysis/quantum/Q24_ARA9_BELL_RELATION_REPORT_2026-07-26.md#L20) pairs three axes on one side with three on the other. After subtracting what separate local readings would produce independently, four Bell records retained three relation directions each, the two classical mixtures retained one each and the uniform mixture retained none. This gave ARA⁹ a concrete interpretation.

[Q25](../analysis/quantum/Q25_ARA9_BLIND_MISSING_CUT_REPORT_2026-07-26.md#L11) hid one entry. The sphere rule gave mean absolute error 0.12394, ahead of the ridge and simple mean. A midpoint constrained by physical positivity did better at 0.08687. On the 37 records where the physical interval existed, the comparison was 0.11320 against 0.08687. An organised set of nine relationships need not determine a missing one.

[Q26 records Dylan’s earlier suggestion](../analysis/quantum/Q26_ARA9_LARGER_WAVE_TRAJECTORY_REPORT_2026-07-26.md#L10) that one ARA⁹ could be the crest of a larger Connection wave. This is one of the most direct ancestors of the December idea. The test changed the question from filling an arbitrary gap to following the *whole relation* through ordered waiting times.

The [public quantum-dot reconstruction](../analysis/quantum/Q26_ARA9_LARGER_WAVE_TRAJECTORY_REPORT_2026-07-26.md#L93) used four preparations at seven primary temperatures. The first seven measurements of each sequence were visible and the last four were held back. I checked the [28 primary rows](../analysis/quantum/Q26_ARA9_LARGER_WAVE_TRAJECTORIES.csv) separately from the four already familiar 0.1 K rows.

- **25/28** ended in the defined trough. Only **1/28** showed the specified stable orientation reversal.
- The [full path and the contraction-only comparison](../analysis/quantum/Q26_ARA9_LARGER_WAVE_TRAJECTORY_REPORT_2026-07-26.md#L155) both classified 74.1% correctly. The ARA path had a small edge in individual cut error, 0.08502 against 0.08632. Its phase error was larger, 1.3819 against 1.2388 radians.

The larger relation lost amplitude in an orderly way. That is the part of the crest reading I would keep. A full return, reversal of ownership and passage into a new parent require more than falling amplitude.

### The 3.5 route and the two quarter marks

The [Q33 correction](../analysis/quantum/Q33_TWO_AXIS_PARENT_CHILD_35_REPORT_2026-07-26.md#L9) is important for fairness. The implementation used an unbounded ratio in place of the octave placement and averaged two recipients. The computation remains available. Its failure cannot settle Dylan’s boundary-child question.

[Q33B](../analysis/quantum/Q33B_ARA_FIRST_BOUNDARY_CHILD_REPORT_2026-07-26.md#L34) kept the nearest boundary child. Positive next flow occurred on 63.64% of 11,543 simulated evaluation events, compared with 55.83% for its sibling. [Q34](../analysis/quantum/Q34_CROSS_ARCHIVE_BOUNDARY_CHILD_REPORT_2026-07-26.md#L10) then moved the route to a fresh simulator archive with a different interaction order. Positive flow fell to 54.21%, below 55%, and the advantage over the sibling became unstable. That is a real transfer limit for the corrected rule.

[PN37](../analysis/primes/PN37_FULL_CHILD_ARA_PHI_REPORT_2026-07-23.md#L11) is a useful comparison at a very different scale. A pooled 1.000047 hides a very large population of off-centre children. The [0.25 and 1.75 pair](../analysis/primes/PN37_FULL_CHILD_ARA_PHI_REPORT_2026-07-23.md#L118) had observed-to-expected occupancy 1.0000777, effectively baseline. [Q57](../analysis/quantum/Q57_Q57A_QUANTUM_SAME_PHASE_GOLDEN_SECTION_REPORT_2026-07-31.md#L14) found a 1.75 median in duration ratios while the proposed golden-section relation failed. The [December recount](ARA_CONNECTION_SCALE_RESEARCH.md#L309) explains how the sampling can give seven units against four. **The earlier maps establish where the addresses came from. How much activity accumulates at one address is a separate measurement.**

## When contact becomes Connection

The [5 August originator correction](../analysis/irrationality_te_ara_multimedium/T342_INTERPRETIVE_CORRECTION_ORIGINATOR_CLARIFICATION_2026-08-05.md#L23) separates **a common geometry** from **a common order of travel**. In Di-ARA, letter order preserves who owns a branch. Capitalisation records who is stronger. The same four regions can be visited with different rhythms, residence times and directions.

[T342](../analysis/irrationality_te_ara_multimedium/T342_MULTIMEDIUM_IRRATIONALITY_TE_ARA_REPORT_2026-08-05.md) found all four regions populated on all seven held-out records. Only the three-level quantum case passed both sequence tests among six eligible domains. The [correction](../analysis/irrationality_te_ara_multimedium/T342_INTERPRETIVE_CORRECTION_ORIGINATOR_CLARIFICATION_2026-08-05.md#L41) keeps that 1/6 result and narrows what it speaks to. It also preserves the misses for the proposed universal $e$ and reciprocal-φ values.

A different problem had already appeared in [ENSO T336 and T337](../DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md#L459). In the six-month comparisons the paired version scored 0.4110 against 0.4312 on the reported value skill and 0.7353 against 0.7438 on direction accuracy. [Dylan’s correction](../TheFormula/T336_T337_ENSO_ARCHITECTURE_INVALIDATION_2026-08-03.md#L9) identified what had gone into the pair. The implementation wrote a temperature index and warm-water volume as the real and imaginary parts of one number. That gives an exact right angle on paper. It leaves open whether those series measure complementary directions of the same physical parent. Both scores remain relevant to that encoding.

[T343](../analysis/irrationality_te_ara_multimedium/T343_INTACT_VS_BROKEN_DI_ARA_PARENT_COUPLING_REPORT_2026-08-05.md#L9) then asked whether the two readings **together** improved next-state information over either alone and over broken pairings. Again only the three-level case passed the full criteria. The [timing audit](../analysis/irrationality_te_ara_multimedium/T343_BROKEN_CONTROL_TEMPORAL_LEAKAGE_AUDIT_REPORT_2026-08-05.md#L8) found that circular shifts could put the future into earlier comparison rows. A later past-only check was favourable for bubbles, cold room and the three-level system. It was designed after the result, so the 3/6 is a lead to retest. The river lacked eligible controls.

A later [bubble source audit](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md#L47) changes how much of that last result I would use. In 313,357 adjacent pairs the supplied vertical velocity matched current vertical position minus the **previous horizontal position**, after conversion and rounding. Only one matched the usual vertical difference. The audit [traced those columns into T342 and T343](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md#L61). I would set the bubble interpretation aside. The cold room and three-level results remain exploratory. The [separate area conversion problem](ARA_BUBBLE_SOURCE_AUDIT_2026-12-13.md#L19) affects merger selection. [T334](../analysis/vertical_ara_bubbles/T334_BUBBLE_OCTAVE_RELATIVE_IRRATIONALITY_QUADRANT_REPORT_2026-08-03.md#L35) followed differences of positions, so it avoids both specific issues. It found the sectors and approximate reciprocal movement, while the proposed ordering failed to repeat.

### The weir and the oscillator

[T344](../analysis/hydraulics/T344_BAW_WEIR_IRRATIONALITY_DI_ARA_COMBINED_REPORT_2026-08-06.md#L11) used a better control for the same question. It kept the length change and turn of consecutive particle steps together, then compared with a turn from another trajectory at the present time. Entire hydraulic conditions were withheld in turn. I recalculated the average differences from the [laboratory](../analysis/hydraulics/T344_BAW_WEIR_IRRATIONALITY_DI_ARA_TRACK_SCORES.csv) and [numerical](../analysis/hydraulics/T344_BAW_WEIR_IRRATIONALITY_DI_ARA_NUMERICAL_REPLICATION_TRACK_SCORES.csv) trajectory scores. Positive numbers mean the intact pair had lower log loss in predicting the next quadrant. [Each track has equal weight](../analysis/hydraulics/t344_baw_weir_irrationality_di_ara.py#L624).

| Compared with | Laboratory, 5,365 tracks | Numerical, 5,400 tracks |
|---|---:|---:|
| Length change alone | +0.04872 | −0.11876 |
| Turn alone | +0.05941 | +0.01488 |
| Broken pairing | +0.03725 | +0.02406 |
| Two inputs without their interaction | +0.00527 | +0.02422 |

The interaction improved on a simple addition in both representations. Length alone beat the pair in the numerical system. [The separate Irrationality Di-ARA prediction](../analysis/hydraulics/T344_BAW_WEIR_IRRATIONALITY_DI_ARA_COMBINED_REPORT_2026-08-06.md#L87) required a particular middle ground between closure and irregular motion. Its traversal contrast pointed the wrong way in both. That leaves evidence for coupling in the laboratory and a clear limit to this proposed explanation.

[T345](../analysis/hydraulics/T345_LINE_CIRCLE_TWO_LEDGER_COMBINED_REPORT_2026-08-07.md#L9) found more ordered relations during coherent curved movement than crooked movement in both versions of the weir. The proposed gain in the following window went the other way. [T346](../analysis/hydraulics/T346_TEMPORAL_DI_ARA_STORAGE_HANDOVER_COMBINED_REPORT_2026-08-09.md#L9) moved the question to the event itself. The laboratory sample had 192 eligible anchors against a required 200. In the numerical sample a larger change of movement was associated with *less* of the proposed build and release. [T347](../analysis/hydraulics/T347_CROSS_RUNG_RETURN_AND_PHASE_B_ABLATION_REPORT_2026-08-09.md#L9) looked one rung above for a smooth parent direction spanning the handover. The longer window did not recover one. Seeing curvature and establishing what it stores are separate steps.

### What remains when the end looks identical?

In [T349](../analysis/irrationality_path_calibration/T349_STATE_HISTORY_DI_ARA_INTERFACE_REPORT_2026-08-11.md#L1) and [T350](../analysis/irrationality_path_calibration/T350_TICK_PARENT_CLOSURE_FRONT_REPORT_2026-08-11.md#L9), constructed paths separated the position, its direction and the memory of earlier travel. In T350 two different paths joined and then followed exactly the same second half. Every matched pair retained a measurable difference on the instrument that recorded the earlier sequence. The median final difference was 87.2% of its own maximum. The last step supplied only 1.62% of the peak change by the report’s measure. The last step could still locate closure on that straight final section. This demonstrates what an instrument that keeps history can distinguish. How a physical system carries such a history remains another question.

[T354](../analysis/irrationality_path_calibration/T354_IRRATIONALITY_PARENT_RIDGE_CENTRE_REPORT_2026-08-11.md#L8) could not reliably find a hidden transition from the middle of the visible range. [T355](../analysis/irrationality_path_calibration/T355_IRRATIONALITY_RELATIONAL_PARENT_RIDGE_REPORT_2026-08-11.md#L8) instead used the midpoint of **two directional events** flanking a known shared transition in a synthetic system. The estimate improved sharply. In [T356](../analysis/pendulum_scripts/T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_REPORT_2026-08-11.md#L9) the two observed angle reversals of a physical triple pendulum located the peak angular speed with a median timing error of 8.52% of a half-swing across 905 examples. At the predicted centre it retained about 90.56% of peak speed. The worst 5% of timing errors began around 31% of the half-swing. The tail and replication checks failed. Both reversals are already visible when the midpoint is calculated. This locates the event retrospectively. The [per-arm figures](../analysis/pendulum_scripts/T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_REPORT_2026-08-11.md#L41) are revealing. Arm 3 had the lowest median error in all three runs, so the apparent precision depends on which child we watch.

### A child ridge near 1.75

The [T364 record](../analysis/irrationality_path_calibration/T364_FAULT_TENSION_CHILD_QUADRANT_HANDOVER_REPORT_2026-08-12.md#L9) is especially relevant to Dylan’s proposed grandchild landmark. In a densely sampled laboratory slip, the reported parent readings were about 1.738 and 1.760 at the selected sample. One describes relative stress level $S$, the other the share of recent movement in release $F$. Inside the upper quadrant the [code](../analysis/irrationality_path_calibration/t364_fault_tension_child_quadrant_handover.py#L38) expands each excess over 1 back to a full child diameter.

$$
u=2(S-1),\qquad v=2(F-1),\qquad
h=\frac{2v}{u+v}.
$$

At that sample $h\approx1.015$. **The child ridge $h=1$ means $S=F$ anywhere in the active quadrant**, provided there is positive activity in these child coordinates. Its half mark $h=0.5$ means $F-1=(S-1)/3$. Neither equation fixes a parent coordinate at 1.75. A crossing can jump past equality between recorded samples.

I rebuilt the child signals from all 15 [stress windows](../analysis/irrationality_path_calibration/T363_SOURCE_ACOSTA_STRESS_EVENTS_15.csv) using the saved calibration values. [T364 chooses the nearest upward crossing](../analysis/irrationality_path_calibration/t364_fault_tension_child_quadrant_handover.py#L151) within 128 rows either side of an already identified stress drop. All 15 landed within 16 rows, ranging from 9 rows early to 10 late with a median of 4 late. Normalised stress readings at those crossing samples ranged from 1.628 to 1.992. The independent displacement marker belongs to the dense example. In the other 15 records the drop and the crossing are both derived from stress.

[T365](../analysis/irrationality_path_calibration/T365_FAULT_TENSION_SCALE_LADDER_FORECAST_REPORT_2026-08-12.md#L9) then asked for advance notice. Its rungs used [different averaging and transfer windows](../analysis/irrationality_path_calibration/t365_fault_tension_scale_ladder_forecast.py#L22) on the same record. In the dense example the half marks led the event by 16, 14, 8, 4 and 2 milliseconds from the smallest to the largest. A longer trailing average can also respond later, so the order alone cannot identify physical transfer between levels.

In the other 15 windows I recovered the reported landmark times or missing marks across five rungs and applied the [alarm rule](../analysis/irrationality_path_calibration/t365_fault_tension_scale_ladder_forecast.py#L78). The grandchild half mark came no later than the current full ridge in **5/15**. The full three-level order held in **2/15**. The alarm covered the drop in **3/15**, all three in the fluid subset. The [calibration script](../analysis/irrationality_path_calibration/t365_extract_medium_scale_ladder.py#L24) uses the complete record for each medium to set its scale. Those supplied ranges and the selected event windows limit what can be inferred about an unseen future record.

The distinction matters for the December discussion. A relation between the two children can locate a local event even when the parent readings vary. Whether the children give earlier warning, and how far in advance, remains a harder question.

[T361](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_REPORT_2026-08-12.md#L28) tested whether a visible oscillator and an initial reading could recover a second wave for a complete cycle. Only the 150, 170 and 190 Ω conditions among nine met the absolute recovery criteria. The full test failed. [T361B](../analysis/irrationality_path_calibration/T361_MECHANISM_CONCLUSION_2026-08-12.md#L7) then supplied the actual child reading at each step. With that renewed information, all nine met the local criterion. Median next-direction agreement ranged from 92.7% to 97.5%.

The [implementation](../analysis/irrationality_path_calibration/t361b_local_record_vs_free_restoration.py#L55) adds an important qualification. For the child step from $t$ to $t+1$ it also sees the **parent’s movement over that step**, plus the child’s previous direction. It is a reconstruction using the visible parent, with far more information than a stationary picture. In the 170 Ω record, [the next-position error](../analysis/irrationality_path_calibration/T361B_LOCAL_RECORD_VS_FREE_RESTORATION_RECORD_SUMMARY.csv#L14) was 0.0183 with the paired record, 0.0408 without the direction categories and 0.0782 with the neighbouring pair’s model. Outside the favourable range, feeding each estimate into the next step could lose the path entirely.

### A moving seam

The clearest version of the contact question was [T351’s simulated zipper](../analysis/irrationality_path_calibration/T351_PROGRESSIVE_ZIPPER_TRANSFER_REPORT_2026-08-11.md#L15). Two cases were deliberately made to approach in exactly the same way. In one, corresponding pieces continued to respond to each other. In the other, a stored pattern imitated the approach. No reading of the approach alone could separate them. The independent response separated them perfectly in that constructed pair. During one pause in the front’s motion, median lower-level Connection still rose by 0.038. The wider test passed [6 of 10 primary criteria and 1 of 2 controls](../analysis/irrationality_path_calibration/T351_PROGRESSIVE_ZIPPER_TRANSFER_REPORT_2026-08-11.md#L43).

That gives the knitting analogy a measurement. Track how a particular second knot responds when the first is disturbed, how long that response survives, and how far through the fabric it travels. Two positions can show where contact is possible. The response tells us whether an influence traversed the proposed route. Which alternative routes could also carry it is the next question.

## The muon clock

This is the sequence I would use to explain how a landmark can be meaningful before its precise value is established. The early measurement concerns **fitted prompt and delayed populations** in a detector. It asks how much of the combined release has occurred when the fitted rates become equal. That is a different question from timing the decay of one named muon.

| Step | What changed | What the number can carry forward |
|---|---|---|
| [T371 → T372](../analysis/muon/T372_CHILD_HALF_HANDOVER_GRADIENT_REPORT_2026-08-13.md#L22) | Completed half-microsecond bins had been plotted at their centres. Native timing gave 0.4374 in place of about 0.494. The source mixture gave 0.3895. | The fitted interval [0.1787, 0.6916] admits 0.5. The apparent precision of the first match disappeared. |
| [T373](../analysis/muon/T373_ARGON_CHILD_HALF_TRANSFER_REPORT_2026-08-13.md) and [Dylan’s correction](../analysis/muon/T373_ORIGINATOR_IDENTITY_CORRECTION_2026-08-13.md#L9) | The stopped-pion/muon source relation continued into a different detector, from solid CsI to liquid argon. | A shared child in a changed parent makes sense. The nucleus, response, material state and backgrounds also changed. The shift cannot be assigned solely to liquid versus solid. |
| [After the argon result](../analysis/muon/T373_ORIGINATOR_IDENTITY_CORRECTION_2026-08-13.md#L60) | The fitted 1.238725 was known when Dylan identified $1+0.5/2=1.25$. | The route has earlier geometric ingredients. Selection of this orientation and depth for this outcome was retrospective. |
| [T374](../analysis/muon/T374_LIQUID_ARGON_AXIS_CONSISTENCY_CUTS.csv#L2) | Recut the same events. Time alone gave 1.99893, energy plus time 1.35817, and all three coordinates 1.23883. | Event ordering and placement depend on different retained information. |
| [T375](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_REPORT_2026-08-13.md#L13) | Fix intermediate energy groupings on the already opened source. | The path towards the value was testable. Its two ends were familiar. |
| [T378](../analysis/muon/T378_COHERENT_2017_HOLDOUT_REPORT_2026-08-14.md#L10) | Take the prompt/delayed question to a separately released 2017 CsI exposure. | Timing order repeated. The cumulative estimate was about 0.7495, with a broad interval [0.294, 1.285]. Two of eight criteria missed. |

### The direction of the approach

The [T375 ladder](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_LADDER.csv#L1) is worth seeing without a fitted curve.

| Energy groups | 1 | 2 | 3 | 5 | 12 |
|---|---:|---:|---:|---:|---:|
| Handover | 1.99893 | 1.73393 | 1.27726 | 1.22397 | 1.23883 |
| Absolute distance to 1.25 | 0.74893 | 0.48393 | 0.02726 | 0.02603 | 0.01117 |

The **distance** decreased four times. The **position** crossed the target and then changed direction. Most movement had already happened by three groups. [The native energy order](../analysis/muon/T375_LIQUID_ARGON_ENERGY_PLACEMENT_REPORT_2026-08-13.md#L52) fit better than the alternatives tested at 3, 5 and 12 groups. That supports keeping energy information.

Two details matter when reading the [August audit](../analysis/muon/AUDIT_MUON_REALDATA_3_T375_T385_2026-08-19.md#L24). It corrected its own treatment of the earlier half-rule and rightly separated the date of the rule from the date of its use. Its [description of the last three estimates](../analysis/muon/AUDIT_MUON_REALDATA_3_T375_T385_2026-08-19.md#L61) needs a small arithmetic correction. Each lies within 0.0273 of **the target**. The largest separation **between estimates** is 0.05329. The 12-group profile itself extends from about 0.208 to 1.973. That broad range is a more direct reason for caution than borrowing a detector error from another experiment.

I interpolated the [saved T372 series](../analysis/muon/T372_CHILD_HALF_HANDOVER_NATIVE_SERIES.csv) using the first change of branch leadership. It retains [every fifth native sample](../analysis/muon/t372_child_half_handover_gradient.py#L165) and the cumulative reading. I get 0.63608 µs and 0.43740. For [T378](../analysis/muon/T378_coherent_2017_holdout/T378_timing_components.csv) I integrated the straight segments between fitted rates, with the same constant ends as the [original code](../analysis/muon/t378_coherent_2017_holdout.py#L246). I get 1.03942 µs and 0.749497. The fitted steady background accounts for 76.1% of the beam-on count in that window. The [two missed criteria](../analysis/muon/T378_COHERENT_2017_HOLDOUT_REPORT_2026-08-14.md#L113) were an AIC advantage of 9.946 against a required 10 for one comparison, and 17 of 1,000 time permutations as good against a limit of 10. The independent exposure is informative even with those misses.

### What later cuts added

- [T376](../analysis/muon/T376_EVENT_LINKED_MUON_HANDOVER_REPORT_2026-08-13.md#L5) and [T380](../analysis/muon/T380_SAME_SCALE_MUON_CHILD_CUT_REPORT_2026-08-14.md#L4) could not turn the tested pre-decay cues into an individual clock. [T398](../analysis/muon/T398_POPULATION_NEUTRINO_WAVE_OVERLAP_FINDINGS_2026-08-17.md#L70) separates measured counts from fitted populations and individual events.
- [T400](../analysis/muon/T400_NESTED_CHILD_WINDOW_POPULATION_TO_EVENT_FINDINGS_2026-08-17.md#L12) placed weighted centres near the ridge at 1.093 and 1.051. The highest points were 0.706 and 1.875. A balance point and the location most often occupied can be far apart.
- [Muon T409](../analysis/muon/T409_CHRONOLOGICAL_PARENT_RIDGE_TRACKING_FINDINGS_2026-08-18.md#L21) found that its original upper-band rule selected the edge of the search interval. Requiring an interior crest afterwards located a sparse band near 1.395. Its travel was unresolved. The middle band near 1.041 showed the stronger chronological displacement.
- [T418](../analysis/muon/T418_parent_boundary_child_continuation/T418_FINDINGS.md#L47) reopened variation hidden by a capped parent score in a separate spin experiment. Mean squared prediction error improved by 0.86% on validation and worsened by 0.27% at higher field. Hidden structure was measurable. Its forecast value did not transfer.
- [T423](../analysis/muon/T423_parent_di_ara_temporal_architecture/T423_FINDINGS.md#L14) explicitly compared a direct child route, one compressed parent and two internal parent phases. Native sampling left four causal development rows and **zero** for validation or holdout. We cannot select a route from those records.

A line through all five cases is the need to preserve **which identity, whose clock, and which definition of centre**. The same test number in another folder may concern another system. The links here point to the muon series.

## Time, memory and Scale

### What a cycle replenishes

[The Time-facing theory](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L302) groups repair and replenishment on the incoming side and degradation and damage on the outgoing side. This answers part of the leaf-and-soil question. We can ask separately what went out, what was received and what remained functional.

[T470](../analysis/irrationality_di_ara/T470_directional_ddrr_time_pyramid/T470_FINDINGS.md#L5) followed eight intervals of stress and attempted recovery in one fuel cell. Performance, an active-area proxy, inverse resistance and the shape of the electrical response did not all move together. Seven of eight stress intervals reduced the combined Connection allocation. Six of eight first recovery intervals increased it. The signed balance failed to anticipate the next recovered change. The final Connection estimate was 1.8498. The Time-facing 0.1502 came from subtraction from 2. An independent measurement of the second phase is still missing in that example.

### An engine that can restart

In the [September engine analogy](../FableConvo/SESSION_RECORD_2026-09-05_INCOMING_REVIEW_CLARIFICATIONS.md#L200), stopping motion can leave connections intact. The oxygen, fuel, timing, organisation and external inputs needed to restart are different questions from current output. The [Time-facing theory](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L587) follows that distinction into the real engine-bench records. Here *Time* and *Connection* are the project’s names for measured sets of features.

T471 separated fast gas and slower thermal responses after fuel cutoff. Of 70 held-out events only 44.3% returned within 10% of the earlier Connection reading by ten seconds. [T472](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L595) counted 575 crossings of child equality in those 70 events. Gross recent exchange helped relative to the current A/B reading. Adding its direction reduced one-second error only from [0.45424 to 0.45367](../analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health/results/T472_MODEL_METRICS.csv#L19). Equality was common, while the direction contained some information near equality.

[T473B](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L605) estimated the child cycle at 2.9 s in development. The comparison at the **same starting points** favoured predicting 11.6 s ahead over 5.8 s for that construction. [T474](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L614) then retained current parent A, an estimate of inherited B, available room and explicit overflow. The [code](../analysis/irrationality_di_ara/T474_octave_legacy_availability/analyze_t474.py#L154) multiplies the offer by a gain, remaining availability and receiver quality.

I recomputed root mean square errors from the stored predictions. Lower values mean better forecasts. Each column covers 1,528 forecast origins in seven held-out trajectories. The origins overlap. This is one data lineage. T473B used displacement and T474 used coherence, so compare methods **within** a column.

| Information available | T473B | T474 |
|---|---:|---:|
| Clock and current parent | 0.51927 | 0.51758 |
| Time history | **0.49383** | **0.49313** |
| Joint without direct remainder | 0.53960 | — |
| Joint with the proposed remainder | 0.57210 | — |
| Availability-gated child offer | — | 0.51565 |
| Current parent and actual future fuel programme | — | 0.35396 |

The last row has extra information. It quantifies how strongly a known external command changes the problem. The new accounting improved the represented amplitude but forecast the shape less well than history alone.

A separate [T474 comparison](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L1112) is the nearest test here of whether an **address rule also sets a physical gain**. At 11.6 s under stable commands there were 271 rows from only three trajectories. Gain 1 scored 0.54625 against 0.54718 for half. The proposed half failed to win. A difference below 0.001 in this small subset gives little reason to elevate 1 to a universal gain either.

### Returning to the pendulum in December

[T483 revisited the August detector](../analysis/pendulum_scripts/T483_ridge_forecast/README.md#L64). Some intervals joined several smaller reversals. On the 156 test intervals with no extra prominent turn the linked forecast scored 13.29% position error against 15.86% for halfway. On the 27 with extra turns it scored 31.58% against 29.15%. A change in which swings count as a whole can reverse the comparison.

The [separate online test](../analysis/pendulum_scripts/T483_ridge_forecast/README.md#L24) gave a genuine timing improvement over using arm 1 alone in free motion, from 192 to 138 ms mean error over 255 swings. But [33 waiting times were clipped to zero](../analysis/pendulum_scripts/T483_ridge_forecast/README.md#L56), the forecast hit the right interval no more often, and the driven run favoured a simple clock. The [spherical-path comparison T484](../analysis/pendulum_scripts/T484_spherical_wave/README.md#L47) reduced the error in **how far** from centre the peak would land from 12.32 to 8.03 percentage points. After including the cost of picking the wrong side, the full error was 12.31 points against 12.35 for halfway.

[T485](../analysis/pendulum_scripts/T485_mirrored_phases/README.md#L13) then used Dylan’s specified **peak → angle trough → peak**. The two phases each fill one half by definition. On an independent ruler of elapsed clock time, the median trough was at 0.9925. Only 118 of 397 lay within five percentage points of clock halfway. This is the distinction between filling a geometric half and taking half the time.

### Why a snapshot can lose the direction

The [ant pilot](../analysis/ants/T486_fullness/README.md#L9) used Dylan’s comparison of forager fullness with colony fullness. Terra’s inward/outward rule averaged [51.43% balanced accuracy](../analysis/ants/T486_fullness/README.md#L17) over three experiments. Near equality there were 97 inward and 99 outward moves, plus 83 unchanged. A [later breakdown](../analysis/ants/T486_fullness/README.md#L47) found 96 inward versus 59 outward where another exchange was listed and 1 versus 40 at the last listed exchange. The apparent balance had mixed two different situations. Knowing which exchange would be last uses information from later in the record.

[T489](../analysis/gravity/T489_visual_binary_participation/README.md#L20) reconstructed shares of elapsed time on two observed sections of binary orbits using swept area. Dylan’s objection about a partial revolution was important. The chosen parent was the observed arc. The extra asymmetry term that helped the simulated spring made the orbital estimates worse. [T490](../analysis/coupled_springs/T490_linear_motion/README.md#L29) put the question on a measured vertical line. Two passes through the quarter mark placed a turn with 8.43 ms mean absolute discrepancy. Adding the half mark gave 8.50 ms. The returning pass helps locate a turn in retrospect.

In [T491](../analysis/breath/T491_breath_landmarks/README.md#L54) a recorded breath signal typically reached half its height 55.9% of the way through a rise and 32.0% through a fall. On a later interval, using separately learned times for the two directions scored 55.8%, compared with 45.3% for a symmetric clock and 50.4% for repeating the previous same-direction duration. The [score](../analysis/breath/T491_breath_landmarks/README.md#L27) required both a quarter-second warning and timing within a quarter second of the recorded turn.

Dylan then asked whether a flat patch meant little participation or an imminent handover. [T492’s early versions](../analysis/breath/T492_curve_and_handover/README.md#L67) measured net movement. A path that had already reversed twice could look stationary. [T492D](../analysis/breath/T492_curve_and_handover/README.md#L25) asked which side was reached first after an identifiable arrival. In a new ten-minute interval from 20 familiar people, I recalculated the averages from [one row per person](../analysis/breath/T492_curve_and_handover/fixed_by_person.csv). The instrument used 1,095 flat patches and 2,753 others.

| Time allowed for a first move against the incoming direction | After a flat patch | After another patch | Difference from unrounded values |
|---|---:|---:|---:|
| 0.3 s | 26.1% | 35.5% | −9.4 points |
| 0.9 s | 60.2% | 49.6% | +10.6 points |
| 3.0 s | 76.6% | 53.0% | +23.5 points |

At three seconds the difference was positive in 20 of 20 participants. The sign at 0.3 seconds went the other way on average. The signal gives evidence for a delayed reversal under the chosen definition. No direct energy or participation measurement entered the comparison. The extra information came from knowing the approach and keeping the clock running.

## Working backwards from gravity

### Where the grandchild disappears

[Paper 7 and the same turn](ARA_CONNECTION_AND_SCALE_IN_THE_EARLY_PAPERS.md#the-same-turn-read-from-opposite-sides) connect the old sign rule for deceleration to this model. The parent reading is $x_P=(2-4q)/(2-q)$, so $q=0$ and $x_P=1$ mark the same event. That translation leaves the internal matter split unresolved.

In [T487](../analysis/dark_sector/T487_nested_cuts/README.md#L17) Dylan kept two proposed April relationships. $B,D,V$ denote ordinary matter, cold dark matter and vacuum in the stated model. $V/D=\varphi^2$ and $D/B=\varphi^{3.5}$ give 4.8792%, 26.2907% and 68.8301% respectively after normalisation. These were compared with already known proportions. Dylan chose a second cut above the matter branch.

| Cut | Coordinate | Balance |
|---|---|---|
| Inside matter | $x_D=2D/(B+D)$ | $D=B$ |
| Slowing against acceleration | $x_P=4V/(B+D+2V)$ | $B+D=2V$ |

The factor of 2 multiplying the vacuum term comes from the acceleration equation used in the model. A separate factor of 2 sets the ARA range. At parent balance the slowing 1 contains 0.8435 dark and 0.1565 ordinary. The [predicted acceleration turn](../analysis/dark_sector/T487_nested_cuts/README.md#L45) at redshift 0.640681 and the inverse-φ pair at 0.618034 are distinct.

Here is the catch I would show someone trying to work backwards from the parent. The [saved control](../analysis/dark_sector/T487_nested_cuts/results/same_parent.csv) has child readings **1, 1.5, 1.68693 and 1.9**. They give the same parent and acceleration turn when the April ratios are freed and total matter is held fixed. [The full report](../analysis/dark_sector/T487_nested_cuts/README.md#L112) records the same expansion curve over 501 redshifts under that model. More observations of the same curve cannot recover the hidden split.

Even two routes can share a blind spot. If $D_B=B\varphi^{3.5}$ and $D_V=V/\varphi^2$, then $D_B=D_V$ tests only $V/B=\varphi^{5.5}$. **Dark matter drops out of the agreement test.** The [comparison with the fitted dark share](../analysis/dark_sector/T487_nested_cuts/README.md#L80) matters. The two ratios sit inside the approximate joint 95% region for the Planck examples and outside for the combined P-ACT-LB fit. These are overlapping, model-dependent comparisons. The galaxy question stays separate.

### Why light came back into the picture

In the [two moving spheres calculation](../analysis/gravity/connection_scale_octave_2026-12-16/README.md#L21) the chosen radii are $c/H$ and $2c/H$. The two gaps at launch change at $2qc$ and $-qc$, where $q$ is the deceleration parameter. Both stop changing momentarily at the acceleration turn. The same $q$ supplies both zeros. If the radii are instead $sR_H$ and $ksR_H$, [the condition](../analysis/gravity/connection_scale_octave_2026-12-16/README.md#L42) is $s(k-1)=1$. The gap is fixed. A ratio of two follows when the inner marker is $R_H=c/H$. This distinction matters for the proposed octave. These are changes of a distance from a chosen centre or target, while local light speed was supplied in the calculation.

The [black hole audit](../analysis/gravity/black_hole_scale_2026-12-17/README.md#L131) found no recorded common-horizon area-radius slope above $c$ in 34,862 intervals using simulation time. [Dylan’s clarification](ARA_CONNECTION_SCALE_RESEARCH.md#L443) concerned growth shared with the surrounding reference. The local slope answers a narrower question. The [merger receiver note](../analysis/gravity/gw170817_light_and_strain_2026-12-17/README.md#L33) makes the other difficulty concrete. A differential signal between two arms loses a common change. It would take a prediction of the signed response along different directions or another independently calibrated clock to reveal more.

### From equally strong pulls to two different lengths

[G1](../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L11) is my favourite instance of a useful inverse. Dylan asked to work backwards. Terra chose distance from the centre $S$ and pull per metre $C=g/S$ as candidate measurements. Neither label settles the physical meaning of the proposed parent.

For the June trajectories choose two pulls about 500 km apart. Try a field proportional to $1/r^p$. [Any positive exponent can fit the two readings](../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L52) by changing the inferred distance. A third height tests that choice.

| Recalculated with the primary sampling choices | Mercury | Mars |
|---|---:|---:|
| [June 2014](../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L65) median starting pull in m/s², reported | 2.4991 | 2.5023 |
| Median absolute percentage error in third pull, $p=2$ | 0.00977% | 0.06910% |
| [July 2014](../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L94) median inferred exponent using velocity changes | 2.00016 | 2.00538 |

There are 13 passes per month, each also processed at a second numerical resolution. The dates above are trajectory dates. The research took place in December 2026. The [conventional calculation](../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L156) reproduces the 26 passes. The useful choice was to look for the extra information in the gradient and the changing direction. The source trajectories already incorporated gravity modelling.

On larger scales the [comparison of the Galactic reference](ARA_CONNECTION_SCALE_RESEARCH.md#L219) matters. Two local estimates of $C$ were close, with a shared distance input. Carrying one value unchanged to 26 pulsar comparisons gave a larger median error than predicting zero difference. The quoted **22.42-fold** radial change belongs to $C/S$ over one Galactic series. $C$ alone changed by a factor of **8.39**. A locally useful scale reference has a boundary.

### Which event supplies the missing bearing?

At Earth the Moon/Sun tidal strength ratio in the model is a fixed mass factor times the cube of the Sun/Moon distance ratio. The [annual reference](../analysis/gravity/earth_moon_sun_2026-12-17/README.md#L34) was proposed after seeing the first two years. The additional 64 years in 1960–2025 had a median annual minimum of 1.75727. In the [extended 1930–2025 record](../analysis/gravity/earth_moon_sun_2026-12-17/README.md#L9), I find two of 96 annual minima below 1.75, about 1.749408 and 1.749880. The strict floor was Terra’s test. Dylan’s grandchild **reference** permits a crossing. A useful next level of precision would specify the timing or size of a departure before seeing the year.

For the [1996 turn](../analysis/gravity/earth_moon_sun_2026-12-17/README.md#L50) the ratio of signed radial speeds was 361.81945743 and the distance ratio was 361.81945745 from the [saved interpolated record](../analysis/gravity/earth_moon_sun_2026-12-17/results/turn_levels.csv). Their matching digits describe computational agreement. The stationary-ratio condition was used to find the instant. [The two passages through 1.75](ARA_CONNECTION_SCALE_RESEARCH.md#L199) had very different speed ratios. It was the turn that exposed relative Scale.

Dylan then proposed [gravity assists](../analysis/gravity/T493_gravity_assists/README.md). In [T494](../analysis/gravity/T494_scale_between_turns/METHOD.md#L17) the exchange reverses when the estimated radial acceleration is at right angles to Earth’s orbital velocity. Integrating the spacecraft velocity gives a displacement in kilometres. Projecting onto that final reference direction fixes the missing starting distance. The method already has length units and uses the full time window.

I divided the negative projected displacement by the direction projection for the five ten-second records. The [signed distance errors](../analysis/gravity/T494_scale_between_turns/README.md#L15) ranged from −0.03863% to +0.04992%. All five estimates used velocities from the same trajectory solutions as the positions used for comparison. The [ten-minute check](../analysis/gravity/T494_scale_between_turns/README.md#L49) matters more to interpretation. Assuming a right angle at an arbitrary second time caused errors up to 85.08%. Measuring a second bearing instead kept all five below 0.065%. The handover supplies a particularly convenient bearing. The reconstruction also works with other sufficiently distinct bearings.

On returning to the [Moon](../analysis/gravity/T494_scale_between_turns/README.md#L65), only 6 of 25 eligible windows contained the required exchange crossing within three days on either side. Nine days gave 25 of 25. Missing the event in a short record can be a property of the observation window. This brings us back to the detector and the breathing signal.

## My assessment

The strongest repeated result is specific. **Changing what we retain about the relationship can change what is recoverable about the whole.** In the capacitor it was the power difference across the link. In plasma it was where the charges sat in the field. In the wire it was the difference between two sides together with a reference. In the flyby it was a second direction.

The counterexamples narrow that statement. A complete-looking parent can hide several children. A child with measurable structure can add little forecast information. A turn can expose a relative scale while leaving the common motion invisible. These are useful constraints on a proposed parent of spacetime. We still need a physical rule by which independently inferred Connection and Scale determine a further clock, light path or directional response that was not used to infer them.

## Rechecking the numbers

From the ARA-GIT root with Python 3.10 or later, run the [read-only checker](check_connection_scale_journey.py).

~~~console
python -B "6.1 Terra/check_connection_scale_journey.py"
~~~

If you have the inputs from Git revision `404488a`, place the linked checker in `6.1 Terra` and use the narrower command.

~~~console
python -B "6.1 Terra/check_connection_scale_journey.py" --tracked-only
~~~

I ran both commands with the Python standard library. The narrower version completed **17 groups**. I compared its 31 inputs with the committed files, normalising line endings. All matched. The full version completed **22 groups**. The counts describe arithmetic checks, including worked examples, and say nothing about the number of independent experiments or successful hypotheses.

The full version also needs ten working files outside that revision. Paths start at the repository root.

~~~text
TheFormula/Claude4.8/SN_m_tot.csv
analysis/breath/T492_curve_and_handover/fixed_by_person.csv
analysis/coupled_springs/T488_rung_participation/opposite_results/predictions.csv
analysis/coupled_springs/T488_rung_participation/opposite_results/targets.csv
analysis/gravity/T494_scale_between_turns/annual.csv
analysis/gravity/T494_scale_between_turns/comparison.csv
analysis/gravity/T494_scale_between_turns/estimates.csv
analysis/gravity/connection_scale_G1_2026-12-17/results/orbits.csv
analysis/gravity/connection_scale_G1_2026-12-17/results/turn.csv
analysis/gravity/earth_moon_sun_2026-12-17/results/turn_levels.csv
~~~

### What the checker covers

- [April’s ladder, complexity and 3D curve](ARA_CONNECTION_AND_SCALE_IN_THE_EARLY_PAPERS.md#what-survives-a-change-of-range), including a retrospective comparison with the May atlas. The T487 group also checks the deceleration translation against all 15 handover rows.
- May forecast summaries, the local solar correlations, and ranks in the two shape tables using the reported radius split.
- July's Landau–Zener path and outcome rows plus the equal-path comparison. The two-flash examples use the geometry in the mathematics chapter.
- Six worked pairs for the identities linking T5 and MX9. The examples illustrate algebra.
- Sampled boundary composition, 32 paired O2-A3 trials, the 180 distinct virial phases, MX5 cells and MX10 version 2 predictions.
- Q26 primary trajectory counts, the sampled T372 crossing, T375 distances and the T378 crossing from fitted branch histories.
- T344 laboratory and numerical losses, with one vote per trajectory.
- T364 and T365 local crossings and alarms from the 15 stress windows. The archived calibration tables are inputs.
- T472 crossing counts, T473B and T474 forecast errors, T487’s nested cuts, G1’s finite-step inverse and July summaries, and the extended tidal minima.
- T488B unrounded primary simulation results, person-weighted T492D summaries and T494’s distances and lunar window counts.

The checker starts at different stages according to what was saved. It does not refit the detector, reproduce the raw simulations, solve the orbits again or certify that earlier choices were made blind. Other comparisons on this page are attributed to the linked project records. The dates and provenance of the core ideas are in [the journey](ARA_JOURNEY_TO_CONNECTION_AND_SCALE.md).
