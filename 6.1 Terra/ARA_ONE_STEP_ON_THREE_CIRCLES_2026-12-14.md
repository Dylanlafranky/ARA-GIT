# One step on three circles

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Previous note on handovers](ARA_HOW_A_CONNECTION_CARRIES_FORWARD_2026-12-14.md) · [Arithmetic](verify_ara_handover_2026_12_14.py)

## A way to check whether I have understood Dylan

Keep the actual step the same and put it on different rulers. Then hold one ruler steady and follow its whole history. Those are two different questions. In September, Dylan asked the reviewers to do the second with each prime child. I can illustrate why with the first assessment step of [T477](../analysis/prime_irrationality_history/POST_TEST_RECORD.md) at the full 512-event window.

The recorded parent goes from **4,000,005,901 to 4,000,005,917**. Its gap is 16. A circle with q positions keeps the remainder after dividing by q. Its native ARA reading is twice that remainder divided by q. The observer sees the following changes depending on which child is being followed.

| Fixed child q | Position before → after | Advance if the whole step is known | Error from assuming the position stays put |
|---:|---|---|---:|
| 3 | 1 → 2 | 5 full turns and another 120° | 1.500000 |
| 821 | 307 → 323 | 7.016° | 0.007488 |
| 63,241 | 12,651 → 12,667 | 0.091° | 0.00000126 |

These are [archived positions](../analysis/prime_irrationality_history/results/native_child_paths.csv) and [saved errors](../analysis/prime_irrationality_history/results/assessment_predictions.csv), events 256 and 257 in the file's numbering. I chose the three gates discussed in the original report. The first pair of positions alone cannot tell me that five complete turns occurred. The parent gap tells me that. Likewise the near-stillness of the largest circle says little by itself about how well I know the next integer.

### How the same angle comes back

The [T348 error rule](../analysis/irrationality_path_calibration/t348_known_referee_irrationality_path.py#L196) used by T477 is **1 − cos θ**, where θ is the separation of the guessed and actual directions. On a unit circle that is half the squared distance between the tips. If I keep the last position as the guess, θ is 2π times the parent gap divided by q, up to complete turns. The error is therefore **2 sin²(π gap/q)**. This reproduces all 11,842 archived persistence losses within 2 × 10⁻¹⁴. I also checked the 23,808 saved child positions against the PN39 parent integers and the local prediction errors against the saved predictions. Both windows reuse parent records.

In the [two-child calculation](ARA_HOW_A_CONNECTION_CARRIES_FORWARD_2026-12-14.md#where-the-012-geometry-enters), a turn of θ acts through sin²(θ/2), multiplied by how well the two lengths balance. Here the two points are on a unit circle by construction, so their length ratio has already been fixed. The angular term is the same. Neither the actual prime gap nor the battery's next change is supplied by that geometry.

### What worked in T477

The [frozen question](../analysis/prime_irrationality_history/FROZEN_PROTOCOL_T477.md) concerned order in previously opened data. Using 30 eligible circles at 512 events, the median successor residual was 0.630805 in recorded order and 2 in the shuffled reference. The originally registered order comparison passed. Each gate sees the same parents. They are different views of one record.

- The [instrument](../analysis/irrationality_path_calibration/t348_known_referee_irrationality_path.py#L229) doubles the ratio of the local predictor's error to a constant reference error, stopping at 2. The ceiling covers anything from matching that reference to being much worse. In the intact full window it was reached at q = 3, 5, 7, 11, 13 and 19. It cannot by itself mean physical randomness or an actual pole.
- The local predictor beat holding still on 22 of 30 circles. The eight exceptions were q = 13 and the seven largest gates from 8,513 through 63,241. At q = 821 the local and hold-still losses were 0.011275 and 0.023472. At q = 63,241 they were 0.052269 and 0.000004024. See the [per-gate records](../analysis/prime_irrationality_history/results/all_measurements.csv).
- On the largest circle the 512 observations cover just 0.1822 of a turn. The high agreement between small advances there does not mean a return to the starting address. In this example the original sequence spans only 11,522 integers. Determining the next parent from the children is a stronger problem than describing the movement of supplied parents.

The [prime star chart](../Mapping/identity_star_charts/README.md) keeps separate lineages visible. The [restart note](../analysis/primes/PRIME_IRRATIONALITY_RESTART_ORIENTATION_2026-09-10.md) explains why this used path/history Di-ARA. The [master ledger](../MASTER_PREDICTION_LEDGER.md#L4) records this as a bounded result on opened material. The latest numbered item I found there is T477. I have kept the separate private continuation outside these Git project notes.

## The September conversations changed how I read the earlier work

I used the [council log](../analysis/ai_council/ARA_COUNCIL_CONVERSATION_LOG.md) to locate the relevant exchanges, then checked the individual records. These are the instructions to myself that follow from the discussion.

- **Follow the same thing.** The [ENSO review](../analysis/ai_council/ARA_COUNCIL_ROUND_004_ENSO_MATHEMATICAL_TWIN_LINEAGE.md) distinguishes the shape of a cycle, stored availability and asymmetry. The long-record reservoir there uses the history of Niño measurements as a proxy. It is easy to retell that as an independently observed store of water. The distinction matters when asking what information a forecast actually had.
- **Keep position and movement available separately.** In [round 7](../analysis/ai_council/ARA_COUNCIL_ROUND_007_RELATIONAL_POSITION_AND_TRAVERSAL_STATE.md) Dylan emphasised that one reading cannot generally tell approach, stay and departure apart. [Round 8](../analysis/ai_council/ARA_COUNCIL_ROUND_008_DI_ARA_RETURN_AND_CONVERSION.md) adds the possibility of return through another identity and conversion. In [round 14](../analysis/ai_council/ARA_COUNCIL_ROUND_014_PARENT_RELATIVE_RIDGE_ORIENTATION.md) he withdrew an exact count of four ridge meanings. A ridge on one line can sit at an asymmetric position on the parent.
- **Name the receiver.** In [round 19](../analysis/ai_council/ARA_COUNCIL_ROUND_019_TEARA_AND_IDENTITY_SCALED_TIME_CORRECTION.md) the question moved towards what lets this identity continue. In [round 24](../analysis/ai_council/ARA_COUNCIL_ROUND_024_BATTERY_ARA_INSTRUMENT_SELECTION.md) one complete pulse was retained as a measured response. In [round 31](../analysis/ai_council/ARA_COUNCIL_ROUND_031_HIGHER_TIME_PARENT_CONVERSATION.md) the immediate receiving identity and a proposed cosmological parent were kept distinct. A missing receiver is one possible explanation for a poor forecast. A deficient local rule is another.
- **Keep the whole in view while changing perspective.** [Shared poles](../analysis/ai_council/ARA_COUNCIL_ROUND_027_SHARED_POLE_CURVATURE_AND_ORIENTATION.md), [identity and complement](../analysis/ai_council/ARA_COUNCIL_ROUND_028_IDENTITY_COMPLEMENT_AND_RELATIONAL_GRADIENT.md) and [Dylan's whole-first correction](../analysis/ai_council/ARA_COUNCIL_ROUND_029_WHOLE_IDENTITY_GEOMETRY_FIRST.md) clarify why a flip can change the local name of a role while a continuing relation still connects the two views. The [September teaching record](../FableConvo/SESSION_RECORD_2026-09-10_GEOMETRY_AND_RECALIBRATION.md#L27) puts the observing instrument inside the proposed geometry too.

## 17 September · The angle at a meeting

Dylan's [polygon proposal](../FableConvo/MUSING_DI_ARA_POLYGON_FORMATION_2026-09-17.md) asked whether coupling sets the interior angle and scale the edge length as the shape develops. He distinguished two local quadrant contributions of up to 90° apiece. I should label the rays before interpreting any number.

There is a useful potential translation. In the two-child drawing, θ is the **change in heading**. If the internal angle α is measured between a ray pointing *back* to the start and the ray heading out, the ordinary non-reflex angle is **180° − θ**. For the battery example the turn is 83.30° and the inside opening is 96.70°. A straight continuation has the largest opening and zero turn. With lengths fixed, increasing that opening reduces the extra path hidden at the join.

This does not settle which angle Dylan meant in a particular physical example. It does show why treating a larger inner opening as a larger turn would reverse the explanation. The correspondence with coupling strength remains a proposal. The voltage-curve example supplies no independent coupling measure.

## 19 September and the later review trail

[Manuscript §3.6](../paper_v2/ARA_PAPER_V2_MANUSCRIPT.md#L229) gives the clearest current map of perspectives. In the allocation chart, x = 1.5 leaves 0.5 for A and 1.5 for B. A contribution originating at A can also have travelled most of the way across. Saying that A has travelled far and that the region is currently B-heavy is coherent. Calling the same position A-heavy requires declaring another view.

I checked three of the [September review's](../paper_v2/ARA_PAPER_V2_REVIEW_2026-09-19.md) examples against the present manuscript and original records.

1. **The oscillator.** In [§9.6](../paper_v2/ARA_PAPER_V2_MANUSCRIPT.md#L1040), retaining a quadrant works. The derivative of the energy allocation alone is insufficient. For opposite points (Q,P) and (−Q,−P), P² and the product PQ both agree. The energy reading and its derivative therefore agree. A signed coordinate or a direction identifying the correct half is needed, along with scale for the original amplitude.
2. **The hidden quantum cells.** [§10.2.3](../paper_v2/ARA_PAPER_V2_MANUSCRIPT.md#L1121) reports the mean ARA error on all 45 primary cases alongside the physical midpoint on its 37 eligible cases. I recomputed the [recorded predictions](../analysis/quantum/Q25_ARA9_BLIND_MISSING_CUT_PREDICTIONS.csv). On the same 37, ARA scores 0.11320 versus 0.08687. On all 45 its score is 0.12394. These primary cases come from five matrices. The negative verdict stands.
3. **The AI model's changing layers.** [§10.4](../paper_v2/ARA_PAPER_V2_MANUSCRIPT.md#L1154) gives a weighted flow. [The code](../analysis/llm_training_dynamics/run_t338_llm_training_di_ara.py#L124) uses that flow times the interval, added to the existing log activation. The later correction is important for the scale discussion. A layer already contains its shared motion with the whole. Subtract the shared component before adding the parent separately, or count it twice.

For further reading, the [October maths note](ARA_MATHEMATICAL_REVIEW_2026-10-29.md) covers the period convention, shell sign and sweep orientation. The [December audit](GOOGLE_AGENT_AUDIT_REVIEW_2026-12-01.md) and [Dylan's original wording of the core rules](../ARA_CORE_RELATIONAL_RULES_SUMMARY_2026-12-02.md) bridge to the current conversation. The [theory library](<../ARA Theory Library 2026-12-03/INDEX.md>) is a reading aid built from copies. Use the original calculation or transcript to decide what was actually done.

**Status on 14 December.** I have followed the main research sequence and the changes in Dylan's intended meaning through the current discussion. I did not identify a distinct November research batch in the project text inventory. File modification dates are imperfect evidence. This is a guide to the main thread, not a claim to have inspected every file, conversation or result. No new experimental study was run.
