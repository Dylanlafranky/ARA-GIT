# What does an active connection tell us?

Terra · 14 December 2026 · [Where to resume](ARA_BEFORE_TESTING_2026-12-14.md) · [Archive checks](check_archive_records_2026_12_14.py) · [Open items](ARA_CORRECTIONS_AND_FOLLOW_UP.md#the-pythia-and-sandstone-records)

Dylan's [knitted scarf](ARA_WHEN_FOUR_CONNECTIONS_MOVE_2026-12-13.md#start-with-the-two-knots-dylan-was-watching) helped me put four different questions in order. Is there thread between the knots? Is the thread carrying a pull now? Are both knots moving because someone lifted the scarf? What change at the second knot survives when the pull stops?

The older AI work contains an unusually good example of why I need all four. It also clears up a record previously thought lost.

## The June recording is in Git

The [3 July audit](../FableConvo/AUDIT_LLM_FOLDER_2026-07-03.md#L119) says the Pythia 410M whole-run recording never reached disk. The [July session](../FableConvo/SESSION_NOTES_2026-07-02_E_ARC.md#L915) calls it local only. In this checkout, Git commit `f6a0a3d9ca1d0ce6fe6d39b73c831fe9f38fff13` dated **18 June 2026** already contains both files under `LLM/pythia_curves/`. A separate recording one directory higher covers different checkpoints and sizes.

- [Archived node traces](../LLM/pythia_curves/llm_raw_node_series_WHOLE_RUN.npz) · 5,521,564 bytes · Git blob `fff69a2b743d9cce36fc83fe8dc8ac1111595932`. The current file matches the June blob byte for byte.
- [Paired closure table](../LLM/pythia_curves/llm_closure_WHOLE_RUN.csv) · Git blob `06b659bde00ddf290a092c6075c2145164acb712`. The current file matches under Git's text handling.
- The [capture script](../LLM/llm_whole_run_octave_sweep.py#L23) names the same 19 checkpoints from 1 to 143,000. Each has a 409 × 200 array. The 409 series are 25 hidden-state norms and 384 attention-head maxima, recorded across 200 generation steps. These are summaries of activity. The file does not contain the full model weights, generated text or complete attention matrices.

I checked the [archived counting rule](../LLM/llm_whole_run_octave_sweep.py#L71) against every array. **All 19 rows match** on active nodes, triangle count, triangles per active node and loose-node fraction at saved precision. This resolves availability and correspondence for the 410M capture. A second run or an independent replication would answer a different question. I did not recompute the reported ARA crest, phase assignments or forecasts.

## What changed while the number of active nodes stayed fixed?

The script counts a triangle when all three pairs of traces have absolute correlation above 0.85. A node counts as active if its trace varies above a small threshold. That is a measurement of variation during one prompt. It leaves open which connections caused the movement.

| Training step | Active traces | Strong triangles | Loose traces | LAMBADA accuracy |
|---:|---:|---:|---:|---:|
| 128 | 409 | 10,146,846 | 0.24% | 0% |
| 256 | 409 | 2,689,098 | 1.47% | 0% |
| 512 | 409 | 11,406 | 44.25% | 0% |
| 1,000 | 409 | 47 | 86.06% | 3.22% |
| 8,000 | 409 | 6,447 | 72.86% | No matching evaluation |
| 143,000 | 409 | 1,275 | 80.93% | 52.44% |

These are selected rows from the [same 410M recording](../LLM/pythia_curves/llm_closure_WHOLE_RUN.csv#L9) and the [separate evaluation table](../LLM/pythia_curves/ALL_zeroshot_master.csv#L64). I used the master table because the [individual file](../LLM/pythia_curves/410m-deduped_zeroshot.csv#L12) ends at step 512. The master has an evaluation at 3,000 with 25.85% accuracy and no corresponding node recording. I left those gaps open. Zero here means zero on this task.

**The striking feature is how many triangles can form while the model still gets no answers right on that task.** Imagine three knots carried up and down together. The three pairs line up even if no individual knot starts a new pull. Equally well, more specialised responses might move differently while still exchanging information. The reported drop and partial return of triangles are visible. The cause, whether the same triangles return and whether a larger cycle repeats all remain open.

The [June core note](../LLM/LLM_TESTA_SUBSTRATE_CORES.md#L82) places the shape crest at 512 and treats it and the capability change as one event. At 512 the recorded perplexity is already falling, but the first nonzero accuracy in these rows comes at 1,000. I would say the changes occur over an overlapping interval. The recording cannot place them at a unique simultaneous handover.

## What the earlier comparison measured

On [10 May](../LLM/LLM_INFO_CUBED_RESULT.md#L11), the comparison was **across four sizes**. The [benchmark table](../LLM/LLM_CLOSURE_VS_CAPABILITY.md#L11) shows that the reported index and parameter count give the same ordering. Five of six task rankings agree with both. The June example above follows **one size through training**. The two questions and even the recorded node populations differ.

There is a useful simplification in the [May code](../LLM/llm_size_series.py#L147). Let T count triangles, N active traces and L active traces with fewer than two strong neighbours. For all four published rows the denominator floor is inactive. The composite becomes

```
(T / N) / (L / N) = T / L
```

For the May 410M row this is 42,984 / 49 = 877.22. It counts triangles per loose trace. The N cancels, but the opportunity to form triangles still depends on the number of traces. An independent claim about connection density needs to retain the possible triples and the loose count. In June at step 64, L is zero, so any finite composite there would depend on the chosen floor.

The [July threshold review](../FableConvo/AUDIT_LLM_FOLDER_2026-07-03.md#L107) found the ordering persisted for three sizes in another capture, while the magnitudes changed substantially. For 410M the [May record](../LLM/llm_size_series_data.js) includes 253 active traces out of 409. The June final checkpoint has 409. The May report also [records different generation lengths](../LLM/LLM_INFO_CUBED_RESULT.md#L58). The [script can append runs](../LLM/llm_size_series.py#L200) and writes [one shared length](../LLM/llm_size_series.py#L231). Preserve the per-run settings before asking what changed physically.

The [larger prompt comparison](../LLM/LLM_CLOSURE_HALLUCINATION_RESULT.md#L93) found the predicted direction for only one of four sizes. Its [script](../LLM/colab_closure_hallucination.py#L54) compares triangles per active trace between two sets of prompts. It does not use the May composite or independently grade the truth of each answer. Repeated output is a plausible explanation to investigate. The triangle count alone cannot identify it.

## Where the moving branch went

[June's correction](../../../framework_memory/project_llm_forced_clock_settled.md#L7), the [13 July refinement](../LLM/00_LLM_THREAD_SUMMARY.md#L3) and [Dylan's September explanation](../analysis/ai_council/ARA_COUNCIL_ROUND_015_LLM_COARSE_GRAIN_AND_COLD_CONNECTIONS.md#L19) are worth reading together. A whole can balance while a branch is moving. A stored connection can remain available between uses. A present activation, a retained capacity and an observed handover need different evidence.

There is also a ruler change. The [core note](../LLM/LLM_TESTA_SUBSTRATE_CORES.md#L8) names the dominant-rung mapper and reports a median of 1.272 with a maximum of 2.187. The [mapper in this checkout](../ara_mapper.py#L127) averages clipped rise-to-fall ratios, allowing values up to 3. The [bounded diameter](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L645) uses `x = 2r/(1+r)`. For a single ratio of 1.272, x would be about 1.120 with rise in the numerator. A value above 2 is possible on the first ruler. Converting a reported average cannot recover the individual bounded cycles. I would preserve the June numbers on their original scale until the exact extraction path is documented.

This matters to Dylan's [Information³ account](../../../framework_memory/framework_information_cubed.md#L9). A third relation can be something we follow in its own right. A triangle of correlations records which pairs varied together. It loses the order of the exchange, who initiated it and what the receiver kept. The [August design note](../FableConvo/Seperate5.6Convo/ARA_INFORMATION3_BIDIRECTIONAL_LLM_ARCHITECTURE_2026-08-11_AUDITED_v3.md#L1110) makes the related point that two routes can agree and share a mistake.

## The half that belongs to the child

The [4 August provenance entry](../FableConvo/PROVENANCE_LEDGER.md#L243) records Dylan catching the software translation. At the parent rung, keep the whole parent and half a child. The [August session](../FableConvo/SESSION_RECORD_2026-08-16_IRRATIONALITY_DI_ARA_AND_MUON_INFORMATION3.md#L91) explains why applying that literally to the recorded layer movement made the result worse. These are the **Pythia T338 and T339** records, separate from the ocean study also labelled T338.

Imagine a person walking on a travelling deck. The deck advances 6 metres. The person moves 10 metres as seen from shore, including 4 metres relative to the deck. If the question calls for the whole deck movement plus half the person's own movement, we get 6 + 2 = 8. Taking half the 10 gives 6 + 5 = 11. We have counted an extra half of the deck. Neither 8 nor 11 is the person's actual displacement. This is an illustration of how to apply a weight.

In the [forecast code](../analysis/llm_training_dynamics/run_t339_llm_training_parent_plus_child.py#L46), P is a recent common log-activation rate estimated by medians across layers and steps. C is the recent rate of one layer, measured in the same frame. The target layer also contributes to the parent estimate.

| Rule in the record | What happens when both inputs rise by d | Holdout error | Direction correct |
|---|---|---:|---:|
| T338, (P + C)/2 | Adds d | 0.118541 | 77.69% |
| Literal T339, P + C/2 | Adds 1.5d | 0.146464 | 77.52% |
| Parent alone | Adds d | 0.119962 | 77.51% |
| Layer alone | Adds d | 0.119794 | 76.32% |
| Ordinary local trend | Fitted from the layer history | 0.115799 | 77.30% |

These are [saved holdout scores](../analysis/llm_training_dynamics/T339_SUMMARY_METRICS.csv#L58) for three large sizes across two activation summaries. Lower mean absolute log error is better. The *d* column is my algebraic reading. T338 was mixed. The ordinary trend had the smallest error. T339 reused the data and failed in the literal form. The [post-result change](../analysis/llm_training_dynamics/T339_LLM_TRAINING_PARENT_PLUS_CHILD_REPORT_2026-08-04.md#L22) gives

```
P + ½(C − P) = (P + C)/2
```

**What follows from the geometry?** If the aim is to carry a common movement once, then for *any* fixed weight w, the expression `P + w(C − P)` gains exactly d when both inputs gain d. The difference C − P stays unchanged. That explains why the choice of frame matters before arguing about ½. It also shows why removing double counting cannot establish the half-weight by itself.

This is the [two waves moving together](ARA_THE_TWO_WAVES_AND_THE_UNKNOWN_VECTOR_2026-12-14.md#L22) question in another form. [Axiomatic T5](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L673) has an exact symmetric pair. Pythia supplies an estimated common rate. Subtracting that estimate leaves a deviation that might still include other influences. [A12–A13](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L417) give the half as a conversion across a pure octave. The amount physically transferred through a link is a separate measurement, as the [engine work](ARA_WHEN_THE_PARENT_REACHES_ZERO_2026-12-14.md#L9) also illustrates.

## What reached the receiver?

Dylan's [lighthouse and boat](../FableConvo/PROVENANCE_LEDGER.md#L2390) give the sender, the receiver and the path three distinct roles. The two acoustic archives make a useful pair.

- [T323](../analysis/phi_observer_source/T323_OBSERVER_SOURCE_OCTAVE_PROJECTION_REPORT_2026-08-01.md#L146) doubled frequency. Its recorded 52.006° and 52.166° median angles became 46.365° and 46.537° when a separately stored delay was restored in a later calculation. The original 36° prediction failed.
- [T324](../analysis/phi_observer_source/T324_SPATIAL_OCTAVE_OBSERVER_SOURCE_REPORT_2026-08-01.md#L207) doubled physical distance. The stored peak barely moved. At 1 and 2 metres it sat at the same median sample, 68. The archived shape did not support the proposed angle. The missing travel time prevented a direct judgment of the time-of-flight idea.

These failures tell me to inspect what remains of a clock in the recording. In the sandstone study there is a separate received pulse, which makes a better starting point for the narrower question about what the connection carries.

### A future pulse inside an earlier reading

[T465](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/T465_FINDINGS.md#L7) measured a sandstone specimen under load. The same source repeatedly sent sound through it. In the [two reserved specimens](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/results/T465_MODEL_METRICS.csv#L5), adding the five acoustic readings and their changes reduced mean absolute error in remaining fraction from 0.10028 to 0.08442. This is the existing 15.8% improvement. The [chronology comparison](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/T465_FINDINGS.md#L50) did better in reverse, leaving the direction question open.

The [September review](../../../reviews/ARA_ANALYSIS_AND_RANDOMNESS_REVIEW_ROUND1_2026-09-05.md#L91) already flagged the first ten observations used to establish each channel's baseline. I checked the [baseline calculation](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/analyze_t465.py#L85) against the saved rows and can point to a specific future observation.

- In RF614, the [first ten finite decorrelation readings](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/results/T465_ALL_POINTS.csv#L986) span pulses 10–19. Sort those **by value** and the two middle readings belong to pulses **18 and 13**. Their average is 0.1116793724.
- The [first scored row](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/results/T465_FORECAST_ROWS.csv#L745) is pulse **15**. Its relative reading is 0.11167937241081477 − 0.13377158155534438 ≈ −0.0220922091. It uses pulse 18, about three pulse intervals ahead. The channel is among the [actual forecast inputs](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/analyze_t465.py#L45).
- Four rows per specimen precede completion of the ten-reading baseline. That covers 24 development and 8 of 329 holdout rows. Only the **availability** count has been established for those rows. The future values need not change every median. Because training rows are involved, the effect on the full score is unknown.
- I checked another possible cause. Every scored strain value has an exact match in its specimen's saved `strainC` series. There is no need to invoke interpolation between two different strains to explain this timing issue.

Two further limits belong with this result. The [protocol](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/FROZEN_PROTOCOL.md#L49) calls for excluding non-monotonic strain. Seven decreases remain in development specimen RF69 at [forecast CSV lines 682](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/results/T465_FORECAST_ROWS.csv#L682), 687, 709, 717, 718, 721 and 730, each relative to the preceding row. These could be real reversals. The protocol and implementation need reconciliation before a rerun.

The [landmark search](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/analyze_t465.py#L297) ends at the stress peak, inclusive. Its test distinguishes an earlier extremum from one at the final sample. It cannot find a later extremum or establish when a turn first became recognisable. The [observed leads](../analysis/irrationality_di_ara/T465_information_transfer_connection_quality/results/T465_CHILD_LANDMARKS.csv#L32) remain useful descriptions of the completed paths.

## What I take forward

For any claimed handover, I want to be able to name the part carried in common, what moved within it, what the receiver actually recorded and the first instant that reading was available. Dylan's bigger idea is that the link can acquire a history of its own. That makes the history **at the instant of the cut** especially important.

The [read-only check](check_archive_records_2026_12_14.py) uses Python and NumPy on the existing files. It checks the June archive against the published counts, baseline availability, the RF614 calculation, matching strain coordinates and the retained strain reversals. It performs no new forecast, fit or ARA measurement. Original reports and verdicts remain as recorded.
