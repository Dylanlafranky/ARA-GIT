# What information does each step of ARA give us?

**Connection and Scale · 19 December 2026 · Dylan La Franchi's proposal, reviewed by Terra**

[Evidence by level](EVIDENCE.md) · [Derivations and counterexamples](MATHS.md) · [Recalculated values](checks.csv) · [Source index](sources.csv) · [Research notebook](<../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**My reading.** The strongest thread across the project is that knowing where a relation sits can leave several different histories, sizes or arrangements possible. Sometimes a particular additional reading settles which one occurred. We can show that happening in the records. The proposed order of six roles gives us a way to ask *which reading is missing*. The records do not establish a universal minimum of six observations or a physical origin of spacetime.

## A case where you can watch the information disappear

Take three consecutive months in the [archived ENSO calculation](<../../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/T338_ENSO_THREE_TIER_TRANSPORT_COORDINATES.csv#L311>). The ocean and atmosphere readings are the original indices in that file. The last two columns use the project's scaled, signed inputs.

| Month in 2005 | Ocean, Niño 3.4 | Atmosphere, SOI | Parent ARA | Total activity |
|---|---:|---:|---:|---:|
| October | −0.15 | 2.0 | 0 | 1.4464 |
| November | −0.44 | −0.3 | 0.5556 | 0.6893 |
| December | −0.75 | 0 | 0 | 0.8485 |

If you saw only the October and December parent, you could reasonably ask whether anything had happened. **The middle month shows an excursion. The ending inputs show that the original state was never recovered at that endpoint.** Even the two months reading zero differ in how much each participant contributes.

I checked every such window from January 2005 through December 2025. Of 250 overlapping windows, 151 had identical starting and ending parents. In **150 of those 151** at least one raw input differed. In **25 of the 151** the middle parent differed too. These are separate questions about the endpoints and the path. [All 250 windows](enso_windows.csv) are available for inspection.

There is a precise reason. This particular coordinate sends inputs with the same sign to an endpoint. Fully **198 of 252 months** sit at 0 or 2. Keeping total activity and the two child shares alongside the parent recovers both signed inputs in all 252 months to within $7\times10^{-16}$. All these values come from the original two channels. The children preserve distinctions that compression discarded. The [algebra and scope](MATHS.md#the-ocean-example) explain why.

This gives your idea of a **cut** real content. An apparently still parent can coexist with moving children. It also shows why a pole in the recorded ratio does not by itself establish a singular event in the physical system.

**The most useful new finding is that the question changes at a pole.** Starting at 0 or 2, any change must be inward. What we want to know is whether the parent leaves that pole. Two months later it was away in **25 of 59** windows with inward flow (42.4%) and **20 of 137** with outward flow (14.6%). Both poles showed the same ordering.

Inside the range, both directions are possible. On 54 interior starts the archived inflow measure scored **67.05% balanced accuracy** for direction against 45.45% for always guessing toward the ridge. Across all 99 changes, the simple ridge guess instead won 70.74% to 62.41%, partly because 45 changes started at a pole. These [retrospective comparisons](MATHS.md#separating-a-return-a-departure-and-a-direction) point to two distinct prediction tasks. They need testing on fresh time blocks.

## Two ways to read the same four positions

                  Information 1
                        │
                 Relationship 2
                        │
               ┌────────┴────────┐
          Connection 3        Scale 4
               │                 │
               ↓      FLIP       ↓
             Time 5           Space 6

**Across the proposed flip** the lines are 3 → 5 and 4 → 6. Continuing a recognisable connection makes it possible to follow successive encounters. Comparing spans supplies a way to check spatial extent. That is the proposed inheritance of roles. The [earlier boundary tests](EVIDENCE.md#which-flip-was-tested) distinguish a completed crossing from a change in the way the observer labels a cut.

**Across the ARA diameter** the outer pair is 3 ↔ 6 and the inner pair is 4 ↔ 5. More distinct contacts can require more room. A shorter circuit can repeat more often. Both depend on what is kept fixed. These two readings answer different questions. [Dylan's clarification](<../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#L53>) matters here.

**One exact example of knowing the return before knowing the space** comes from the [alternating-phase model](MATHS.md#when-does-five-give-time). With one flip and the same duration per step, a triangle travelled twice and a hexagon travelled once both first restore position and phase at step six. The return clock alone cannot distinguish three visited locations from six. Recording the intermediate locations can. This is a precise example of the proposed distinction, conditional on those rules.

| Level | What the observer gains | Best evidence in the project | How far I would take it |
|---|---|---|---|
| [1 · Information](EVIDENCE.md#1-information) | A distinguishable mark that can be recognised again | The registration exercise, a named ant or sensor, a recorded value | A starting convention. Even one mark can carry several fields. |
| [2 · Relationship](EVIDENCE.md#2-relationship) | A comparison, including which side is being read | Exact ARA reversal and the parent compression in ENSO and ant behaviour | Strong exact result for a declared cut. Absolute amount and direction of travel can disappear. |
| [3 · Connection](EVIDENCE.md#3-connection) | A way to check what passes between A and B or how they vary together | Information³, Bell records, the third-distance test and a redundant third channel that failed | Strongest match to the axiomatic. Three roles can take many measurements. An independently checked relation is stronger than a calculated one. |
| [4 · Scale](EVIDENCE.md#4-scale) | A comparison of spans or a way to restore magnitude | Perspective, the two-planet work, flybys and the LLM child correction | Strong reason to carry a scale reference. Four landmarks work in a particular construction. Four arbitrary points can still leave size unknown. |
| [5 · Time](EVIDENCE.md#5-time) | A way to tell a return from an unchanged state and to distinguish opposite traversals | Reversed cell paths, hydrogen currents, delayed images and the odd-cycle rule | Order can add information after position and size are known. A duration still needs a rate or clock. The pentagon is one implementation. |
| [6 · Space](EVIDENCE.md#6-space) | A further check on how the parts are arranged | Two alternating triangles, the radio-path example and measured spatial cuts | Strong example of what an extra spatial measurement can settle. Five points already determine some shapes under stronger assumptions. |

## How far back does it go?

| Record | What was already present | What changed |
|---|---|---|
| [20 April session](<../../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L8701>) and [9 May session](<../../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md#L17558>) | The cost of tracing connections at different scales, then the exchange itself carrying information | Strong ancestry for the question. I did not find the finished six labels there. |
| [May–June modelling](<../../TheFormula/Claude4.8/ARA_LINKAGE_SUM_THEORY.md#L11>) and [Dylan's multiple sections](<../../TheFormula/17 - River-landscape & thalweg regime map (09-06-26)/MORPHED_SPHERE_MODEL_AND_QUOTES.md#L46>) | A missing partner, a transfer, several cuts through one moving identity | The number of axes and what was observed versus inferred changed between models. |
| [July geometry drill](<../../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L2355>) | One node, two coupled, three as Information³, four as a mixing quadrant, five possibly Time, six concrete connections | The clearest early six-part precursor. Today's names for four and six are more specific. The [later registration exercise](<../../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L7807>) explains why additional references might be needed. |
| [August legacy proofs](<../../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md#L2343>), [current axiomatic](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L622>) and [sphere synthesis](<../../FableConvo/Seperate5.6Convo/WHY_THE_SPHERE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-11.md#L423>) | Triangle, opposite copy, contracted cycle, recursive edge becoming a node | The formal sequence in the current axiomatic is Information³ → ARA → Di-ARA → ARA⁹. It describes views of a relation. The new sequence assigns roles to what becomes measurable. |
| [August Time theory](<../../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L519>) and [September council](<../../analysis/ai_council/ARA_COUNCIL_ROUND_019_TEARA_AND_IDENTITY_SCALED_TIME_CORRECTION.md#L22>) | A connection-facing Time and an expansion-facing Space at a higher rung, with a different local Time cut | An earlier [fourth reference for Time](<../../analysis/ai_council/ARA_COUNCIL_ROUND_018_FOURTH_TIME_CYCLE_ADDRESS.md#L21>) was a live alternative. It is evidence of the search and a reason to test the numbering. |
| [December geometry](<../../6.1 Terra/ARA_THE_GEOMETRY_OF_SCALE_AND_CONNECTION_2026-12-14.md#L51>), [research record](<../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#L7>) and [working understanding](<../../6.1 Terra/ARA_TERRA_WORKING_UNDERSTANDING.md#L866>) | Explicit Connection and Scale parent, the two flip paths, the outer and inner pairs | The six-level interpretation reviewed here is a synthesis. Earlier numerical work was usually testing narrower questions. |

The July wording is particularly valuable. It establishes that the sequence preceded many later tests. It does not turn those tests into forecasts of December's exact mapping. The dated transcripts, AI interpretations, mathematical derivations and experimental rows play different roles in this review.

### What Git dates independently of the headings

I checked line history with Git against 79157cc. Each entry dates the version of those lines preserved by Git. It cannot establish when a thought first occurred.

| Git date in 2026 | Commit | Lines attributed to that commit |
|---|---|---|
| 21 April | 7324e341 | [Complexity of tracing connections versus Scale](../../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L8701) |
| 10 May | 24358295 | [Three sources per ARA](../../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md#L17558) |
| 31 May | fa1a9fdd | [Unsuccessful angle hypothesis](../../EnergyRatio/HEX_PENTAGON_ANGLE_HYPOTHESIS.md#L16) |
| 12 July | ec4e8a8f | [Dylan's six-part ladder](../../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L2355) |
| 18 July | b331203a | [Registration and restatement](../../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L7807) in the same July file |
| 3 August | d1b11e7b | [Current A4 definition](../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L119) |
| 13 August | 58a1e916 | [An edge becomes a node](../../FableConvo/Seperate5.6Convo/WHY_THE_SPHERE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-11.md#L423) |
| 16 December | 18ce8d35 | [Higher Time and Space roles](../../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L535) and [council review](../../analysis/ai_council/ARA_COUNCIL_ROUND_026_REPOSITORY_GROUNDING_AND_HIGHER_FLIP.md#L31) in documents dated August and September internally |

For the last row I would cite the document dates as the notebook's own record. For a claim of priority based only on this Git history, use the December date for those particular lines.

## What would move this forward?

My first choice is to test **your claim that a time distinction can be settled while a spatial distinction remains open**. The [radio calculation](<../../analysis/gravity/connection_scale_radio_2026-12-17/README.md#L13>) already has three models whose stationary clocks agree but whose returning signals differ. The [cell paths](<../../analysis/irrationality_di_ara/T463_time_te_ara_cycle_path/T463_FINDINGS.md#L7>) show what a real ordered history adds. Neither experiment alone tests the whole order.

Use a marked moving object with separately recorded phase, timing and shape. Before seeing the held-out records, name exactly what each reference contributes. Ask for a return direction first, then a missing spatial quantity. Keep earlier measurements identical when comparing two possible completions. Measure how much the extra reference helps each answer, and repeat with a redundant reference. [The test design](MATHS.md#what-would-distinguish-the-order) spells out what would count against the ordering. The most revealing failure would be a case where the same first four references admit opposite traversals, despite the claimed conditions for confirming Time.

## Scope and reproduction

This is a targeted review of the local ARA-GIT working tree against **79157cc**. It includes selected older records, superseded tests and December files outside that commit. [The source index](sources.csv) lists the exact paths, working-tree status at review, references into each file and a content fingerprint with line endings standardised. The index treats copies and retellings as sources of history. They do not multiply the number of experiments.

[The calculation script](check.py) uses Python 3.10 or later and the standard library. From this folder run **python check.py** to compare all outputs, links and source fingerprints. **python check.py --write** regenerates the three CSVs against the current Git checkout. Preserve the dated snapshot before refreshing it. The script reads archived predictions, coordinates, fold counts and summaries. It does not fit the original models again or independently verify the instruments that produced the data. The new ENSO window analysis and the Q9 zero-direction check are retrospective.

[Evidence and qualifications](EVIDENCE.md) · [Maths and suggested test](MATHS.md) · [All numerical checks](checks.csv) · [Window data](enso_windows.csv) · [Source index](sources.csv)
