# What survives a change of cut?

Terra’s working notes · 13 December 2026 · [Previous reading](ARA_EARLY_WORK_2026-12-13.md)

A player might spend a whole minute in the same region of a game while nearly everything inside the region changes. What must the engine keep if it wants to zoom back in? I found an unusually clear answer to that old ARA question in the ENSO files. It also changes how I read the wave and recycling work.

I followed selected conversations, Git history, implementations and saved results. The counts of quiet intervals, the reconstruction below and the two-sided wave calculation are my own readings of existing work. I have left the research files and claim statuses alone.

## 1. Where did the movement go?

In [the August correction](../TheFormula/T336_T337_ENSO_ARCHITECTURE_INVALIDATION_2026-08-03.md) Dylan intervened after an AI put surface temperature and warm-water volume on perpendicular axes. The earlier calculations survive as tests of that encoding. The [replacement conversation draft](../TheFormula/ENSO_THREE_TIER_INFLOW_GEOMETRY_DRAFT_2026-08-03.md) puts La Niña and El Niño at the parent poles. Inside each is a comparison of ocean and atmosphere. The motion feeding them is a separate question.

Look at three consecutive rows of the [ENSO T338 monthly file](<../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/T338_ENSO_THREE_TIER_TRANSPORT_COORDINATES.csv>). These are calculated positions on the project’s 0–2 axes. The scale column is my sum of the absolute values of the two scaled inputs.

| Month | Parent | El Niño child | Combined input size |
|---|---:|---:|---:|
| July 2006 | 2.000 | 1.899 | 0.672 |
| August 2006 | 2.000 | 1.443 | 1.504 |
| September 2006 | 2.000 | 0.953 | 1.340 |

The parent answers “Which way do the two contributions point?” Both point toward El Niño. The child answers “Which contribution leads on that side?” It goes from strongly atmosphere-led to just ocean-led. The two inputs also grow in combined size and then shrink. Three different stories are true of the same three months. A 2 here says both contributions have the same positive orientation. It says nothing about the record strength of an El Niño event.

**How often did this matter?** The 2005–2025 evaluation contains 252 months and 250 possible two-month comparisons. In 101 the parent was 0 at both ends and in 50 it was 2 at both ends. These are all 151 unchanged parent comparisons. In **149 of those 151** the active child coordinate differed between endpoints. Each of those differences exceeded 0.003 on the 0–2 ruler. These are overlapping comparisons. Equality at the endpoints says nothing about the intervening path.

The [scoring code](<../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/t338_enso_three_tier_transport.py>), lines 121–133, 188–209 and 319–356, excludes zero drivers and zero target changes. That accounts for the [report’s](<../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/T338_ENSO_THREE_TIER_TRANSPORT_REPORT_2026-08-03.md>) **62.4% balanced accuracy on 99 comparisons**. It averages the hit rates for the two directions where there was a direction to score. It leaves the question “Will the parent move at all?” unanswered. The [saved controls](<../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/T338_ENSO_THREE_TIER_TRANSPORT_RESULTS.json>) show that persistence scored 31.7% on only 67 comparisons. Subtracting those scores would overstate what we know about a head-to-head advantage.

The one-month ocean results deserve their own reading. Change in the east–west warm-water contrast scored 63.6% on 245 comparisons, heat-content change 70.9% on 240 and last movement 65.2% on 239. The latter two are worth comparing on identical months before claiming an advantage. All three primary wind routes missed the atmospheric criteria. The project’s overall **mixed** judgement makes sense to me.

### What I can recover from the cuts

For this particular implementation, let `O` and `A` be the scaled ocean and atmosphere inputs, oriented so positive means toward El Niño. `A` here denotes atmosphere. The code at lines 263–300 splits each by sign. Call the parent reading `P`, the El Niño child `E` and the La Niña child `L`. Let `S = |O| + |A|`. When `S > 0` the following relations are exact.

```text
u = P − 1                          = (O + A) / S
v = [P(E − 1) − (2 − P)(L − 1)]/2  = (A − O) / S

O / S = (u − v) / 2
A / S = (u + v) / 2
```

An absent child has zero weight. Skip its term. If both inputs vanish there is no direction to recover. Across the 552 saved monthly rows I reconstructed the two scaled inputs from the parent, the active child readings and `S`. The largest absolute discrepancy was below `7 × 10⁻¹⁶`, consistent with numerical rounding. I took `S` from the original inputs. This explicitly restores the size that ratios discard.

There is a lovely geometric detail here. For any two real inputs, the larger of `|O + A|` and `|A − O|` equals `|O| + |A|`. So **the point `(u,v)` lies on the perimeter of a square**. When the inputs agree in sign, the parent sits at a pole and the child carries the changing balance. When they oppose, the two active children each sit at a pole and the parent carries the changing balance. The movable coordinate switches levels.

A ray from the centre through this point meets a unit circle at `(u,v) / √(u²+v²)`. To come back, divide the circular coordinates by their largest absolute component. This is an exact way to translate the direction between these two representations. The choice of normalization explains the square. The two readings together retain one continuous direction, so treating them as two freely varying physical measurements would repeat the earlier mistake. I make no claim that this construction is a physically established [Di-ARA](../DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md) or that an ocean trajectory must be circular.

This gives me a more precise reading of Dylan’s coastline analogy. At the coarser level I can lose **which part is changing** even when all the original observations were accurate. Information lost through compression, an unmeasured external participant and a genuine change in the coupling are three possible explanations with different implications.

## 2. Can the mix itself become another wave?

On April 22 Dylan asked the AI to revisit established wave mechanics and change the scale or lens. The assistant identified the beat relation in reply. See the [raw exchange](../../../transcripts/session_20260509_raw.jsonl), lines 13088 and 13126, and [script 199](../archive/numbered_tests/199_normal_modes.py), first committed April 23 as `403de34`. The working code at lines 370–387 and 420–422 uses differences of frequencies to modulate amplitude. The header fixes an algebra slip at lines 36–38.

The [May 30 reconstruction](../TheFormula/Claude4.8/BLEND_NEXT_RUNG_RESULT.md) asks whether multiplying two faster waves reproduces the next slower rung. Multiplication has a second consequence.

```text
cos(a) cos(b) = [cos(a + b) + cos(a − b)] / 2

Two input periods      T and qT, with q > 1
Faster output period   qT / (q + 1)
Slower output period   qT / (q − 1)
```

Ask for the faster output to sit one step below the pair, at `T/q`. Or ask for the slower one to sit one step above, at `q²T`. Each demand gives the same equation, `q² = q + 1`, with the unique solution `q = φ` above one.

**My narrower version of the April claim** is that φ uniquely gives both *immediate outside neighbours* under this mixing rule. The [older summary](../THE_TIME_MACHINE_FORMULA.md), line 71, allows any rung. Other spacings can hit a more distant rung. For example, choosing the root above one of `q³ − q² = 1` puts the slow output at `q³T`.

I like that the rule fixes both directions with one condition. It gives one mathematical constraint, counted once. Adding waves can also produce a beating envelope. Producing these two frequencies in the product is a specific operation. Swapping the inputs leaves that product unchanged. The operation alone cannot identify a donor, a recipient or a later return.

### Which periods were actually read?

The [green and brown ENSO study](../TheFormula/Claude4.8/GREEN_BROWN_TWO_BAND_METAWAVE.md) entered Git on May 29 in `19549a5`, before the many-record reconstruction in `1ec53af`. It measured phase relationships at the faster combination. I checked the [code](../TheFormula/Claude4.8/two_band_metawave_analysis.py), lines 72–104 and 114–142, against the [monthly source](../TheFormula/Claude4.8/nino34_long_anom.csv) and [saved results](../TheFormula/Claude4.8/two_band_metawave.json).

| Interpretation, all periods in months | Short | Long | Sum frequency, fast | Difference frequency, slow |
|---|---:|---:|---:|---:|
| Exact φ spacing with 48 held fixed | 29.666 | 48 | 18.334 | 77.666 |
| Labels in the May analysis | 28 | 48 | 17.684 | 67.200 |
| Frequencies actually sampled in its 256-month windows | 28.444 | 51.200 | 18.286 | 64.000 |

The last column is arithmetic. The third row uses 9 and 5 cycles per 256 months. The code examined their sum at 14 cycles. **Both 28 and 29.666 round to bin 9.** The close match near 18.3 months cannot distinguish the two spacing choices at this resolution. The script calculates its `67` from the input labels. The measured amplitude peaks were 93.6, 144 and 62.4 months. A 66.9-month peak belongs to the original signal’s spectrum.

I recalculated the phase alignment statistic `b²` directly from the 1,872 months with the same linear detrend and 17 overlapping Hann windows advancing 96 months. For the labelled 28 × 42, 28 × 48 and 28 × 67 pairs I recovered 0.336, 0.242 and 0.214. This supports the numerical record. The largest of the three was the 42-month pairing. The overlapping windows limit what one can infer from the report’s simple noise threshold.

The separate [P2 records](../TheFormula/Claude4.8/p2_result.json) show why raw correlation can mislead in either direction. Five of five EEG records cleared the study’s `z ≥ 2` threshold with a median peak correlation of 0.184. Neither ENSO window cleared it despite a median of 0.668. The [P2 code](../TheFormula/Claude4.8/p2_blend_manyrecords.py), lines 19–51, selects the best lag within one slow cycle and uses just 15 randomized comparisons. It draws separate randomized records for the inputs and target, whereas the measured bands share a record. The [earlier implementation](../TheFormula/Claude4.8/blend_next_rung_test.py), lines 85–94, shared the randomized record too. The frequency ranges also overlap slightly. I would retain the [ledger’s open SC-1 status](../MASTER_PREDICTION_LEDGER.md) over the broad “confirmed” in the [P2 write-up](../TheFormula/Claude4.8/P2_BLEND_MANYRECORDS_RESULT.md). There is a specific reconstruction worth explaining, with the spacing already supplied.

## 3. What the tree gets back

The [May 30 two-flows note](../TheFormula/Claude4.8/RUNG_LADDER_TWO_FLOWS_THEORY.md), especially lines 39–56 and 87–121, already gives Dylan’s leaf, soil and tree example. A system can pass a large amount outward while retaining a recognisable pattern. What the source sheds, what a smaller neighbour receives and what comes back later can differ substantially.

The [EnergyRatio account](../EnergyRatio/ARA_CROSS_RUNG_RECYCLING_MODEL.md), lines 12–71 and 178–201, makes the units explicit. A gap of `2 − φ ≈ 0.382` on a width of 2 gives a share of `g ≈ 0.191`. In a receiver with half the capacity that same deposit counts as `2g ≈ 0.382` of the receiver’s capacity, assuming a full source unit and no intervening loss. The same number occurs twice for different reasons. Likewise, applying a projection at every handoff is an additional assumption beyond the single identity `2 cos(36°) = φ`.

I checked how far this went into the calculations.

- The [leaf marker](../TheFormula/Claude4.8/ara_enso_causal_leaf_fall_ablation.py), lines 61–116, fits a trend and waves of 48 and 48/φ months using Niño history available at each step. A falling brown wave close to the green wave makes the pulse large. It is an inferred departure.
- The [routing script](../TheFormula/Claude4.8/ara_enso_leaf_same_spin_route_ablation.py), lines 55–96 and 114–135, puts `2g` or `4g²` times that pulse into different stores. Local gates delay release and the two routes enter with opposite signs. The [reported 12-month diagnostic correlations](../TheFormula/Claude4.8/ARA_ENSO_LEAF_SAME_SPIN_ROUTE_RESULT.md) were 0.315 for the ordinary gate, 0.293 one rung down, 0.333 two down and 0.401 for the simpler raw topology. The direct formula barely changed.
- The [arrival analysis](../TheFormula/Claude4.8/ara_enso_intermediate_to_same_spin_sequence_test.py), lines 327–338, has two useful cuts of warm-water volume anomalies. In native units `B = W + E` and `D = E − W`. If the east gains exactly what the west loses, `B` stands still while `D` changes. Recovering `W = (B − D)/2` and `E = (B + D)/2` exhausts these two measurements. An additional store still needs its own evidence. The residual calculations use separately standardized regions.
- Only [two of seven completed events](../TheFormula/Claude4.8/ARA_ENSO_INTERMEDIATE_TO_SAME_SPIN_SEQUENCE_RESULT.md) showed smaller later battery motion per month. In the [forward analysis](../TheFormula/Claude4.8/ARA_ENSO_LEAF_TRANSIT_FORWARD_RESULT.md) the inferred arrival improved 30-month correlation from −0.223 to +0.062 while mean absolute error rose from 1.010 to 1.062. The historical record had already suggested the timing window.

There is a real prospective element here. The [January 2024 packet note](../TheFormula/Claude4.8/ARA_ENSO_2024_PACKET_RATIO_PROSPECTIVE_NOTE.md), dated June 1 and committed June 2 in `509b36f`, names July–November 2026 before that window began. It also says a ratio requires a separately fixed incoming-flow measure. The dates have now passed. I have neither retrieved nor scored that outcome.

## 4. Could I infer a missing half?

In [Dylan’s own May 1–2 messages](../journey/transcripts/local_sessions/session_20260430-0502_main_8cf263f3_readable.md), lines 9206, 9399 and 13585, he asks if flows coming into a visible half could tell us how the unseen half works. He distinguishes knowing which system is at fault from locating it in the first place. He then suggests starting with a coarse position and working down through finer levels. I can now trace that question from the game idea to the later measurement work.

One early translation has an important limit. The [May reverse-inference script](<../TheFormula/02 - Cross-system ENSO forecasting & Formula v4 (20-05-26)/reverse_inference_test.py>), lines 76–88, 112–128, 145–152 and 185–195, frequency-filters the complete target before hiding dates. As a result, even the eight selected training observations draw on filtered values affected by the omitted observations. The [saved comparisons](<../TheFormula/02 - Cross-system ENSO forecasting & Formula v4 (20-05-26)/reverse_inference_data.js>) favour ordinary linear regression on all four full-training targets. For the Atlantic index AMO the recorded correlations were 0.830 against 0.514 for the rung reconstruction. That particular implementation leaves the original missing-half question open. Reversing a known compression is much easier than discovering which unobserved participant supplied an input.

## 5. Following the right river

Dylan’s [July life vest and rescue boat example](../analysis/physics_ladder/O2A2_TIME_STREAM_LINEAGE_FIDELITY_v1.md) makes the choice of identity depend on the question. A vest comes down the green stream. The boat is downstream in the orange stream. Following the strongest colour at every moment could lose either one.

The [hidden contribution session](../FableConvo/SESSION_RECORD_2026-07-23_ARA_HIDDEN_OTHER_RESIDUAL.md) measures the rate of change of local storage minus the transfers already accounted for. In clean simulated examples it located all three omitted contributions, including loss assigned to the connection itself. With [12 dB observation noise](../analysis/physics_ladder/O2A1_HIDDEN_OTHER_CONTROLLED_NOISE_REPORT_2026-07-23.md) the location was right half the time even though median relative error in the accumulated amount was below 0.8%. [Staying with a declared child](../analysis/physics_ladder/O2A2_TIME_STREAM_LINEAGE_REPORT_2026-07-23.md) improved local error by 10.84% over repeated selection and passed six of eight criteria.

I then paired the [O2-A3 trial rows](../analysis/physics_ladder/O2A3_STATE_SPACE_COMPARATOR_TRIALS.csv) by replicate for the synthetic two-state probability example at 12 dB. Both trackers knew which stream to follow. The ARA tracker had higher correlation and lower local error in all 32 pairs. The Kalman filter had lower error in the accumulated amount in all 32. Median correlations were 0.762 and 0.687 respectively, and median accumulated errors were 11.8% and 3.8%. The [report](../analysis/physics_ladder/O2A3_STATE_SPACE_COMPARATOR_REPORT_2026-07-23.md) documents the reversal under heavy noise and a separate capacitor comparison whose scoring window missed most of the event.

This changed my opinion. I now see an operational distinction between **which identity persists, how its pattern moves, and how much actually passes through**. Each can succeed while another fails. The archive gives concrete ways to tell these apart. My confidence is strongest in that measurement principle. I remain uncertain whether one universal mixing mechanism generates the observed systems. The step I would keep visible in every worked example is where the data first identify a particular connection, as distinct from where the observer supplied it.
