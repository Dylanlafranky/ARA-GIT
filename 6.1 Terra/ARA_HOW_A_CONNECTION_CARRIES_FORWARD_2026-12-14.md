# How a connection carries forward

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Check the saved arithmetic](verify_ara_handover_2026_12_14.py)

**Dylan's question as I understand it.** A traveller follows one line. The parent may be turning. If I join the ends of the journey, what remains of everything the traveller passed through? And what must the receiving identity be capable of doing with it?

The clearest answer I found spans three of the notebook's subjects. [The moving pole](ARA_THE_ARROW_AND_THE_CLOCK_2026-12-14.md) gives me an amount and a turn. The sand cavity gives me a circle cut. The battery gives me a record of what disappears when I replace a route by a single line. There is an exact mathematical connection between those three constructions. Each physical interpretation has its own evidence.

## Two children sharing one point

Draw a line from home to a bend, then a second from the bend to the destination. Give each child its own detailed route underneath its line. Let the two straight lines have lengths **u** and **v**, and the parent's straight line have length **D**.

For each route, measure excess as distance travelled minus straight distance. This is the historical quantity used in [T475's measurement card](../analysis/battery_ara_application/ARA_RESPONSE_HISTORY_CUT_CARD_2026-09-09.md#L48). Subtracting the two child excesses from the parent gives

**Parent excess = first child excess + second child excess + (u + v − D).**

The last term belongs to how the two lines meet. Each child can be perfectly straight and leave no internal excess, yet together they can leave a large one. Walk one unit out and one directly back. Each child has zero excess. The parent has two. Going straight on for the second step would give the parent zero with exactly the same child lengths. This is a precise example of why I would keep the relation in Dylan's [Information³](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) description. It is a third piece of the description. No extra energy has been created.

### Where the 0–1–2 geometry enters

Write **a = 2v/(u+v)** as in T455. Measure the change of heading θ from straight ahead, so 0° continues forward, 90° turns a corner and 180° reverses. For two nonzero arrows in any Euclidean space,

- The ordinary sum of vectors gives D² = u² + v² + 2uv cos θ.
- Dividing by (u+v)² gives **1 − [D/(u+v)]² = a(2−a) sin²(θ/2)**.
- The factor **a(2−a) = 1 − (a−1)²** is the squared height of a unit semicircle on Dylan's diameter. It is the [balance factor already in the framework](ARA_FRAMEWORK_REVIEW_2026-12-13.md#L223). The other factor records how far the two headings turned.

At a fixed total length and a fixed nonzero turn, the largest amount hidden by joining the endpoints occurs at the ridge, when the two lengths match. At full reversal the amount hidden is exactly **twice the shorter length**. Whatever exceeds the smaller contribution survives in the overall displacement. At zero turn there is no loss at the join even when the amount reading is perfectly balanced. If either line has zero length, its direction is undefined and the join contributes zero.

That corrects a possible mistake in my own reading. Balance gives the *capacity* for cancellation here. The direction determines how much is expressed. And the shape of the ridge is a consequence of the two-vector calculation. This derivation is my comparison of existing records. It supplies no independent evidence of a universal sphere or an independently predicted force.

The construction can be repeated. Group adjacent journeys, replace each by its displacement, and keep its internal excess. The total at the end is the same whichever consecutive groups I form. Which join receives which amount can change. Keep the endpoints or vectors if another join is needed. Scalar excess by itself loses left versus right, forward versus reverse and the timing of the journey. In particular, T455 has a signed turn in a plane. The battery comparison below uses an unsigned angle between two response changes.

### One actual battery, first five checks

I chose the first cell by name and the first two intervals on each side of check 3 for illustration. Both children have two steps. Their calendar durations differ. This is an arithmetic example inside one history, with no assumption of naturally occurring octaves.

| P050_1 | Distance along the sampled route (mV) | Direct distance (mV) | Excess (mV) |
|---|---:|---:|---:|
| Checks 1 to 3 | 1.4984 | 1.1596 | 0.3388 |
| Checks 3 to 5 | 1.6008 | 0.8051 | 0.7957 |
| Checks 1 to 5 | 3.0992 | 1.4869 | 1.6123 |

The two child lines turn about **83.30°** relative to one another. Their amount reading is **0.81953**. Joining them hides **0.47785 mV** on top of what each child already hid. The total is 0.33877 + 0.79571 + 0.47785 = **1.61233 mV**. These distances compare whole voltage response curves. The excess is neither voltage consumed nor a quantity of missing charge.

I also took each [saved waveform](../analysis/battery_ara_application/results/waveform_states.csv), subtracted its first voltage, applied the [declared weights](../analysis/battery_ara_application/results/metric_weights.csv) and accumulated the contributions of successive joins. Against all 120 rows of [saved history](../analysis/battery_ara_application/results/history_metrics.csv), the largest difference was below 5 × 10⁻¹⁵ mV. This verifies the decomposition of an existing calculation. Both descriptions use the same observations.

## 30 August · What crosses a handover?

In *Review ARA core claim* Dylan went from the timing of the child handover to what has been exchanged over the whole cycle, then to the quality of the connection receiving it. The [Time working theory](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L180) distinguishes the history of the relation from the ability to maintain an identity. On this particular cut the present Time-facing share is 2 minus measured Connection. A record of the previous route has a different job. An additional independently measured clock would have another.

- [T464](../analysis/irrationality_di_ara/T464_historical_relation_handover_carryover/T464_FINDINGS.md) kept 20,234 exact division handovers in 1,070 parent lifespans. It rejected 2,316 apparent neighbours whose event boundaries disagreed. A new path starts at zero by definition. Twenty minutes later, the median excess in the next cycle was 0.748, 0.880 and 0.989 across low, middle and high previous-history groups. The holdout association after accounting for size, duration, growth and maturity weakened from 0.220 to 0.139 to 0.0676 over the first three separations. The old reading contains some information about the neighbour. What carried it remains open.
- [T465](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/T465_FINDINGS.md) asked the sandstone a more direct question by sending a pulse through it. Five response landmarks turned before peak stress across eight specimens. In the two reserved specimens the measured responses reduced the mean absolute distance-to-event error from 0.1003 to 0.0844. On the chronology comparison's matched rows, reversing the connection history scored 0.0861 against 0.0934 forward. The approach to failure was easier to locate than the direction of time. **14 December qualification.** The extrema were selected through peak stress. The [early baseline and RF69 checks](ARA_WHAT_AN_ACTIVE_CONNECTION_MEASURES_2026-12-14.md#a-future-pulse-inside-an-earlier-reading) limit a real-time interpretation. The reported scores are unchanged.
- [T466](../analysis/irrationality_di_ara/T466_vertical_rrdd_rab_connection_mediation/T466_FINDINGS.md) asked whether the smaller energy reading changed a connection which then changed later battery performance. Combining readings improved over a fitted state and clock model, 0.04496 to 0.03032 Ah. A simple mean from development did better at 0.01928 Ah. Adding the grandchild to forecast later connection change made that estimate slightly worse. The proposed intermediate link remains unestablished.

## From the beach to the indentation

Dylan described slivers of a triangle spreading at the beach, then a half-circle extended towards an identity and finally the impression a hidden sphere might leave. These three views answer different questions.

1. [T467](../analysis/irrationality_di_ara/T467_light_cone_scour_occupation_equivalence/T467_FINDINGS.md) put the apex inside the eroded region. A narrow deep part and a broad shallow apron could resemble a cone in certain directions. A single rescaled light cone did poorly as a model of the whole cavity.
2. [T468](../analysis/irrationality_di_ara/T468_parent_coupled_ripple_envelope/T468_FINDINGS.md) used the pier as the fixed parent. The erosion occupied a median 25.4% of angular sectors from there. The pier preserved direction across stages slightly better than the fitted local apex, 0.460 versus 0.442. The local apex gave more consistent outward nesting, 0.793 versus 0.640. The pier can be located before seeing the hole. The local centre is learnt from the hole.
3. [T469](../analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion/FROZEN_PROTOCOL.md) kept both depth and radius on the local child. Depth h is the maximum erosion. Radius r summarises reaches in different directions around a fitted local apex, using a 2 mm erosion boundary. It is a chosen description of an irregular rim. The 15 stages were **separately restarted beds** stopped at different times. They do not follow one hole continuously.

### What one cut of the sphere can tell us

A sphere of radius S cut at depth h has r² = h(2S−h). Write T = h/S. Then **(r/S)² = T(2−T)**. This is exactly the semicircle factor above. Here its input is a normalized depth. In the two-arrow calculation its input is a relative length. Identical mathematics does not tell us that the two inputs measure the same physical thing.

A rim alone allows **two** depths, T = 1 ± √[1−(r/S)²], provided r ≤ S. The same width can appear on the way to the ridge and the way back. Knowing which side one is on is exactly the issue in [the parent rotation](ARA_WHAT_HALF_A_WAVE_RETAINS_2026-12-14.md). T469 fixed S at 0.676407 m from ten earlier beds. Every measured depth is on the shallow side. The largest T is only 0.285. The turning point and return were outside this record.

| [Later bed](../analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion/results/T469_STAGE_GEOMETRY.csv) | Depth (mm) | Measured radius (mm) | Fixed sphere (mm) |
|---|---:|---:|---:|
| 48 hours | 146.3 | 293.2 | 420.2 |
| 72 hours | 153.1 | 327.6 | 428.6 |
| 5 days | 173.9 | 374.5 | 452.7 |
| 8 days | 191.8 | 606.0 | 471.9 |
| 11 days | 192.7 | 520.9 | 472.8 |

The last two depths differ by **0.90 mm**. One fixed sphere would widen the rim radius by **0.93 mm**. Instead the deeper bed has an **85.15 mm smaller radius**. These are separate outcomes. We cannot infer that an individual rim actually contracted. Nor did the pier-to-apex offset alone solve this discrepancy.

[Comparing the recorded errors](../analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion/results/T469_MODEL_METRICS.csv), the sphere reduces root mean square error from 178.93 mm for no growth to 102.74 mm. A paraboloid gives 103.51 mm. Switching to mean absolute error reverses the narrow lead, 97.71 mm for the sphere versus 96.77 mm. At small depths the sphere equation starts with the same term as a paraboloid, r² proportional to h. Picking erosion boundaries of 1, 2 and 5 mm changes the estimated S from 1.020 to 0.676 to 0.274 m.

**A narrower interpretation of the pairing result.** The [original wording](../analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion/T469_FINDINGS.md#L13) goes beyond the [calculation](../analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion/analyze_t469.py#L343). Only 2 of 120 saved shuffles were as good as the observed pairing, including the observed order itself. Shuffling depths also breaks their ordering with age. On this shallow branch the calculated radius rises with depth. Matching the two sorted lists gives the smallest sum of squared errors because it maximises the sum of the products of matched radii. The observed lists are already in that order except for the last two. [Entry 1](../analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion/results/T469_HOLDOUT_PAIRING_NULL.csv), exchanging just those two depths, wins. A shared growth trend is still possible. This comparison shows alignment with ordering and leaves the cause of that alignment unresolved.

## 30–31 August · Maintaining the larger identity

Dylan's RRDD distinction puts repair and replenishment on one side, degradation and damage on the other. Zero net change can conceal large amounts moving both ways. In [T470](../analysis/irrationality_di_ara/T470_directional_ddrr_time_pyramid/T470_FINDINGS.md) both directions were present in all eight stress and recovery cycles of one fuel cell. Seven stress intervals moved outwards and six initial recoveries moved inwards. Gross inward and outward readings summed to 0.1110 and 0.1856. The balance of −0.0746 omits most of that activity. The current balance was a poor guide to the next recovered change.

The engine work asks whether the larger identity comes back when the input comes back.

- [T471](../analysis/irrationality_di_ara/T471_engine_interruption_time_pyramid/T471_FINDINGS.md) marked 120 fuel interruptions in 33 trajectories. In held-out records a detector located onset and release with median delays of 0.2 and 0.3 seconds. Only 44.3% returned within 10% of the earlier Connection reading by ten seconds. A command boundary, an initial response and the recovery of a whole are separate events.
- [T472](../analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health/T472_FINDINGS.md) compared how much was exchanged with the direction of exchange. Adding direction moved overall error from 0.454241 to 0.453671, about 0.13%, with uncertainty spanning zero. The stronger local result near the ridge needs its own scope.
- [T473A's preserved audit](../analysis/irrationality_di_ara/T473_time_connection_parent_remainder/T473A_METHOD_AUDIT.md) caught a comparison of different horizons on different cases. [T473B](../analysis/irrationality_di_ara/T473_time_connection_parent_remainder/results/T473B_RESULT.json) compared both at the same 1,366 starting rows across eight development trajectories, each against its own clock and current-state baseline. Four child spans (11.6 s) gained 12.51% there. Two spans lost 12.63%. On reserved records at the selected four spans, history alone scored 0.49383, the combined model 0.53960 and adding the proposed remainder 0.57210. Lower is better. The selected rung did not rescue the combined forecast.
- [T474 and the rock in the stream](ARA_WHEN_THE_PARENT_REACHES_ZERO_2026-12-14.md) moved the question to how much of a new input can enter if older participation is still present. The ideal change of ruler by ½ survives. The particular engine rule that multiplied remaining availability by ½ did poorly relative to 1. The order of applying the lower limit matters.

## September · What the battery can actually tell us

The [calibration](../analysis/battery_time_preparation/BATTERY_CALIBRATION_REPORT.md) documented 180 complete episodes. [T475](../analysis/battery_ara_application/BATTERY_ARA_HISTORY_REPORT.md) used 120 primary responses, each sampled at 61 points over 210 s, giving 114 transitions across six cells. A cell is the continuing parent. One response is one observed child. The source, controller and bath participate in the measurement. Charge and discharge signs alone do not assign the two ARA phases.

The excess ranged from 14.3% to 65.1% of each sampled path. These proportions depend on which states were observed, the gaps between them and the distance chosen between two curves. The route is shorter in time order than in all 2,000 recorded fixed-endpoint rearrangements for each cell. Gradual drift can also do that. Reversing the entire path leaves total excess unchanged. Adding a step can only maintain or increase cumulative excess, exactly as the nonnegative join term shows. Neither property identifies an arrow of physical Time.

[T476](../analysis/battery_ara_function_bridge/PREPARATION_REPORT.md) is the unresolved next question. Can the diagnostic history add information about *the next measured functioning of the same cell*, once the present independently measured function is known? Its intended output is delivered energy in watt-hours. The source archive was unavailable at preparation. Eight constructed checks passed. I found no empirical forecast in the folder and left the study untouched.

**What I should carry forward.** Keep the same identity while changing the view. Track what each child retains, how they meet, and which independent observation could tell whether that relationship reaches the next state. In this notebook the mathematical handover is sometimes exact, the physical receiver sometimes measurable and the forecast sometimes weak. All three observations belong in the account.
