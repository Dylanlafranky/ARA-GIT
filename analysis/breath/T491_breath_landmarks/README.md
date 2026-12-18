# T491 · Where does a breath turn?

18 December 2026, Brisbane · Dylan asked to move to organic systems and to test which landmarks carry information. Terra chose the data, the detector, the definition of an accurate warning and the correction below. [First plan](PLAN.md) · [Follow-up plan](PLAN_B.md) · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**The two directions have different timing.** In a later interval, the typical recorded rise reached the middle of its height 55.9% of the way through its duration. A fall reached the same level after 32.0%. Using separate timing estimates learned from an earlier group improved the advance score from 45.3% to 55.8%. Repeating a typical duration from the last three matching movements scored 53.7%. That last comparison leaves only a modest advantage.

![Rising and falling respiratory signals compared with equal angular speed on a circle](chart/profile.png)

Each panel shows a completed half, scaled separately in height and time. The solid curve is the median of the participants' median curves. The dots use the median first crossing times. The chart describes the shape using both endpoints. The forecasts below have access only to previous endpoints and the current approach. [Profile values](chart/profile.csv) · [Plot code](figure.py)

## Why these records

The [June breathing report](../BREATHING_PHI_TEST.md) found unequal durations and a sensitivity to filtering. This study asks a different question. Can we anticipate a turn in the measured signal before observing the next extreme? We use the [PhysioNet Fantasia Database](https://physionet.org/content/fantasia/1.0.0/) of resting participants. Each group has ten younger and ten older people. The 40 records are the unit of replication. Repeated turns from one person share history.

| Stage | Participants and minutes | Detected turns scored | Use |
|---|---|---:|---|
| Development | f1, 20 people, 30–40 | 5,789 | Select among four fixed marks and subsequently estimate two timing profiles |
| Initial comparison | f2, 20 other people, 30–40 | 5,752 | Test the original marks and clocks |
| Later comparison | Same f2 people, 70–80 | 5,844 | Test a correction chosen after the initial comparison |

We counted high and low turns separately. These are signal landmarks, not independently verified boundaries of inhalation and exhalation. The recordings do not supply measured lung volume or an explanation of the asymmetry. There is no clinical claim here.

## Defining an opportunity

Use a 200 ms trailing mean of the respiration channel. A high is confirmed after a retreat of 20% of the preceding local range. A low is confirmed on the corresponding rise. The range is the 90th minus 10th percentile in the preceding 30 seconds, fixed when the last turn is confirmed. The first minute of each excerpt supplies history. A flat extreme uses the midpoint of its first and last tied samples. The code retains very short and long movements. Artifacts, pauses and substructure can affect the number of detected turns.

The last low sets 0 and the last high sets 2. For a rise toward 2, a distance of 0.25 means 1.75 on that ruler. For a fall toward 0 it means 0.25. Keep the ruler through the next turn, even when that turn falls short. The prediction becomes available only after both the starting extreme and the first crossing are known. It must give at least **250 ms notice** and miss the recorded turn by **at most 250 ms**. Missing and late triggers count against the score. The tolerances are Terra's research choices. Each person gets equal weight. For the separate error comparisons, smaller values are better.

## T491 · Which mark?

Let $H$ be the previous duration in the **same** direction. For a coming rise, use the last rise. At distance $d$ from the old pole, the circular estimate adds $H\arccos(1-d)/\pi$ to the time of crossing. A uniform straight traversal adds $Hd/2$. The two rules coincide at 1.00. The clock based on the immediately preceding **opposite** direction is scored separately.

| Distance from approaching pole | Share of previous span required | f1 hit rate | f2 timely trigger | f2 hit rate | f2 error on common turns |
|---|---:|---:|---:|---:|---:|
| 0.25 | 87.5% | 36.2% | 60.1% | 29.8% | 463 ms |
| 0.50 | 75.0% | 46.2% | 78.3% | 39.4% | 520 ms |
| 0.75 | 62.5% | 48.7% | 87.9% | 44.0% | 548 ms |
| 1.00 | 50.0% | 49.6% | 93.5% | 44.7% | 562 ms |

**The closer mark gave greater precision when reachable.** The last column uses only the 3,417 f2 turns where every mark was available early enough. In the full set, a small excursion can turn back before reaching 0.25. Reaching a mark requires covering $1-d/2$ of the old span. A signal going 80% as far as before can pass 0.50 and still miss 0.25.

**The broader range mattered more than an exact half.** At 0.45, 0.50 and 0.55, scores were 37.9%, 39.4% and 41.1%. The planned test for a distinctive 0.50 advantage missed. Between 0.75 and 1.00 the score varied from about 44% to 45%. The ridge won among the four choices in f1 and f2. It is also the end of the range tested. This does not establish a unique optimum. Away from 1.00 there is a genuine difference between circular and constant-speed conversions. At 0.50 they scored 39.4% and 33.2%. The circular estimate did better for 19 of 20 f2 participants there.

**Direction was the larger effect.** At 1.00 the previous same-direction duration scored 44.7%, compared with 12.2% for the intervening opposite direction. But repeating the last same-direction duration directly from the start, without a mark, scored **49.3%**. The original landmark rule lost that comparison. It helped peaks (61.7% versus 56.6%) and hurt troughs (27.6% versus 41.9%). At troughs the ridge forecast averaged 484 ms early among timely triggers. Changing the smoother to 80 ms or the reversal threshold to 30% kept the same pattern. [Development](development/summary.csv) · [Confirmation and sensitivities](confirmation/summary.csv) · [Participant scores](confirmation/scores.csv)

**Two different sources of error.** At 0.50, when the new excursion covered less than 90% of the old span, the timely forecasts averaged 159 ms late. Above 110% they averaged 417 ms early. Even within 90–110% of the old span, the average timing error was 103 ms late at highs and 450 ms early at lows. A change in height alone did not account for that split. These bins use the endpoint after the fact. They diagnose error and were never used to issue warnings.

After the return, the paired 0.25 and 0.50 midpoint reconstruction worked on 4,571 of 5,732 f2 turns with a following extreme. It missed peaks by 98 ms and troughs by 300 ms on average. The trough estimate was typically early, with a signed mean of −248 ms. [Reconstruction and amplitude diagnostics](confirmation/diagnostics.csv)

## T491B · Separate the two passes

I had seen the first f2 comparison when I proposed this change. I used **only f1** to estimate the fraction of time remaining after a crossing. First scale completed rises and falls separately from their actual endpoints. Compute the median fraction remaining for each person, then the median across those people. The [saved coefficients](shape_train/timing.json) were fixed before scoring the later interval. At 1.00, use **45.85% of the last rise** after an upward crossing and **64.91% of the last fall** after a downward crossing. The old rule gave both 50%.

In the later interval, the median first crossing on completed movements came later during the rise than during the fall in **all 20 people**. Across the two initial groups this ordering also held for all 40. At halfway through elapsed time, the later group's median position was **0.846 on the rise** and **0.545 on the fall**. Individual falling medians ranged from 0.267 to 0.735. The initial f2 value of 0.496 moved to 0.545 later. This makes 0.50 an interesting neighbourhood and leaves a wide spread. [Initial shapes](shape_revisit/profiles.csv) · [Later shapes](shape_later/profiles.csv)

| Forecast on minutes 70–80 | Peaks | Troughs | Overall |
|---|---:|---:|---:|
| Repeat the previous same-direction duration | 57.9% | 43.0% | 50.4% |
| Ridge with a common 50% remaining | 62.8% | 27.7% | 45.3% |
| Ridge with a separate time fraction per direction | **66.1%** | **45.5%** | **55.8%** |

The correction improved the combined score for 20 of 20 participants relative to the symmetric rule. Mean gain was 10.55 percentage points, with a paired participant bootstrap interval of 8.19–13.12 points. It beat repeating the previous duration in 17 of 20, a gain of 5.39 points (3.01–8.02). Intervals use 20,000 person-level resamples and the 2.5th and 97.5th percentiles. They do not cover choices of model or instrumentation. [Comparisons](validation/paired_comparisons.csv)

The corrected method provided at least 250 ms notice for 5,459 turns, averaging 1.17 s notice on timely triggers. It met both conditions for 3,347 of 5,844 turns. Those pooled counts and the person-weighted percentage use different denominators. Repeating the median duration of the previous **three** movements in the same direction, a later additional check, scored 53.7%. The corrected method beat it in only 11 of 20 people. Filtering retrospectively to half-movements lasting 0.5–5 s gave 56.9% and 54.8%, respectively. [Later comparison](shape_later/summary.csv) · [Extra baseline and checks](validation/audit.csv)

**Interpretation.** Keeping direction as well as position helped. A single shape with one clock for both halves missed a large part of the falling tail. The correction uses empirical timing learned from people. The ridge at 1 is both the linear and circular halfway mark, so the gain there cannot distinguish those geometries. The experiment supports a measurement technique and leaves the physical mechanism open.

## Data checks and reproduction

One public header, f2y02, gives 333 Hz despite the archive's 250 Hz overview. We used 333 for that record, 250 for the others. The later f2y09 excerpt had 60 missing samples at 45.008 s in warmup. [The repair](warmup.py) carries the last valid level through those 240 ms only. Removing that participant gives gains of 10.78 and 4.90 points over the symmetric and single-duration comparisons.

[Data and code checks](REPRODUCE.md) · [Study record](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**Sources.** C.-K. Peng and L. Lipsitz, [Fantasia Database v1.0.0](https://physionet.org/content/fantasia/1.0.0/), [Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/). Original study by [Iyengar et al.](https://pubmed.ncbi.nlm.nih.gov/8898003/). PhysioNet platform described by [Pollard et al.](https://doi.org/10.1038/s44360-026-00096-z). The landmark tests and figures are new analyses of the respiratory signals.
