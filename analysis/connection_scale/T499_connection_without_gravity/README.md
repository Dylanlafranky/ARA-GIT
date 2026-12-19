# T499 · Measuring Connection without gravity

19 December 2026 · Dylan's hypothesis, tested by Terra · Retrospective study of two public archives

[Original idea](<../../../6.1 Terra/ARA_GRAVITY_AS_AN_EXPRESSION_OF_SCALE_2026-12-19.md>) · [Plan before scoring](PLAN.md) · [First follow-up](FOLLOWUP.md) · [Additional comparisons](BENCHMARK.md) · [Reproduce](#reproduction)

**We can measure how well a connection carries a particular input without using gravity.** A transmitter repeatedly sent an ultrasonic signal through a rock. A receiver told us how much amplitude arrived. A second experiment varied a valve's switching behaviour on a hydraulic rig. This gave us two ways to check Dylan's suggestion that less information variance means more Connection.

The strongest positive result was on the rig. A single number from two pressure channels separated four valve grades surprisingly well. The strongest limit came from that same rig. The same number usually moved the opposite way when pump leakage improved. In the rocks the association over an entire run largely disappeared between nearby intervals.

**My interpretation.** Name the two endpoints, the exchange and the time window before interpreting a reading as Connection. The ability to carry a signal, the amount currently flowing and the number of paths are three different quantities. We measured the first in a particular apparatus and looked at the second. Neither archive gives a count of the microscopic links.

## The two cuts

| Question | Sandstone | Hydraulic rig |
|---|---|---|
| What was independently observed? | Maximum received shear-wave amplitude at each pulse | Valve switching grade, pump leakage setting and separate flow sensors |
| What else was measured? | Motion of the loading plate at two gauges | Two simultaneous pressures, PS1 and PS2 |
| What did I propose as information variance? | Relative difference between the two changes in displacement over about 50 seconds, squared | Relative pressure difference squared, averaged over a minute |
| What was held comparable? | Same specimen, nearby intervals, similar mean travel | Same equipment, three other settings fixed |
| What would support this version? | The lower-disagreement interval is followed by the stronger pulse more often than half the time | Disagreement falls as switching improves in the majority of matched sets |
| Primary result | 47.99% giving each specimen equal weight. Criterion missed. | All 36 sets fell at each grade improvement. Criterion met. |

For two comparable readings $a,b$ at the same instant or over the same interval, I used the [ARA diameter](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L645) with a signed extension for displacements.

$$
x=1+\frac{b-a}{|a|+|b|},\qquad V=(x-1)^2,\qquad h^2=1-V.
$$

For nonnegative readings this gives $x=2b/(a+b)$. The two normalised children $x$ and $2-x$ have mean 1 and population variance V. A smaller V puts the point higher on the semicircle. This is the algebra from [the previous note](<../../../6.1 Terra/ARA_GRAVITY_AS_AN_EXPRESSION_OF_SCALE_2026-12-19.md>). It is also the ordinary squared relative gap. It supplies no independent evidence for a sphere. The check comes from a separate channel or an equipment setting.

This is one choice of what varies. It measures agreement in a common unit. A difference in composition, variation in a retained phase relationship and the spread across all participants inside a parent remain distinct candidates. Reversing a cut leaves V unchanged, so V alone cannot say which partner led. If both readings vanish the cut is undefined. No zero totals occurred in either primary analysis.

## A · A direct reading of transmission

The [Veltmeijer, Naderloo and Barnhoorn paper](https://research.tudelft.nl/files/205435530/s40948-024-00812-7.pdf) describes the two displacement sensors, repeated source and receiver on the loading apparatus. The [4TU data](https://doi.org/10.4121/21557910) were already in [T465](../../irrationality_di_ara/T465_information_transfer_connection_quality/SOURCE_SELECTION.md). We used all 1,372 pulse records from eight Bentheimer sandstone specimens.

Let $T$ be the recorded amplitude and $B$ the median of the first ten amplitudes in the same run. Keep $T$, its relative value $T/B$, and the bounded coordinate

$$
x_C=\frac{2B}{T+B}.
$$

The baseline is 1. A stronger arriving signal moves toward the Connection pole at 0, and a weaker one moves toward 2. The separate pressure or gauge score V has no role in this definition. Using a within-run baseline makes the ratio insensitive to a fixed gain multiplier. Changes in source contact, receiver coupling, load and specimen geometry can still affect it. It measures a path including the apparatus. It is neither an absolute bond strength nor an energy fraction.

**One actual path.** In RF614 at 20 MPa, the received amplitude reached 2.611 times its initial reference at pulse index 75, then finished at 0.226 times that reference at index 172. The corresponding readings were **0.554 and 1.632**. The same specimen was on both sides of 1 during loading. In RF615 the last reading was 0.766. A final recorded pulse does not have a universal interpretation as the end of the connection. [Pulse records](results/rock_pulses.csv) · [All eight paths](results/rock_paths.csv)

### Did lower variance tell us when the path was stronger?

I located each pulse by matching both its processed stress and strain exactly to one row of the full mechanical series. The published row alignment is assumed. The mechanical gauges track the loading plate and could measure tilt or instrumentation differences. They do not observe grain positions. I used the uppercase LVDT1 and LVDT2, subtracted each gauge's own earlier position, and kept comparisons with positive mean travel within 10% of each other. RF69 has a 218-row jump before pulse 248. Six five-interval starts spanning that gap were excluded. RF68 has a nine-row interval, within the specified tolerance.

| Sample | Pressure MPa | Matched pairs | Lower V followed by higher amplitude | Whole-run rank correlation of agreement with next amplitude |
|---|---:|---:|---:|---:|
| RF610 | 0 | 59 | 45.8% | +0.263 |
| RF613 | 2.5 | 88 | 42.0% | +0.146 |
| RF28 | 5 | 108 | 47.2% | +0.256 |
| RF23 | 10 | 135 | 40.0% | +0.148 |
| RF68 | 20 | 178 | 56.2% | +0.260 |
| RF69 | 40 | 192 | 48.4% | +0.383 |
| RF614, earlier replicate | 20 | 154 | 53.2% | +0.488 |
| RF615, earlier replicate | 40 | 198 | 51.0% | +0.228 |

**The time window matters.** The eight whole-run correlations were positive with an equal-specimen mean of +0.271. The mean within 20-start blocks was +0.023, with 31 of 60 blocks positive. Slow changes common to both readings could explain much of the apparent agreement. In the five-interval comparison the development mean was 46.61%. Both previous replication specimens were slightly above 50%, but the combined criterion required the development group to pass too.

Across 1,112 overlapping pairs there were 545 wins, 49.01% pooled and **47.99% weighting each rock equally**. Using two or ten intervals instead of five gave 50.80% and 51.02% respectively with equal rock weights. After seeing those results I also kept only the first available pair whose span did not overlap the last selected pair. That gave 57 of 98 wins and 55.67% with equal weights. This sensitivity to selection and the small number of rocks prevent a strong conclusion from that subset.

The raw gauge gap gave 47.87%, differing in direction from V on just 12 of the main pairs. Comparing each interval's most recent available ultrasonic amplitude gave 96.91%. This last comparison uses the path's own history and overlapping windows. It measures persistence across these paired intervals. It is not an independent forecast of rock failure.

[Matched pairs](results/rock_pairs.csv) · [Scores by specimen](results/rock_scores.csv) · [Window comparisons](results/rock_summary.csv) · [Local blocks and disjoint pairs](results/extra_rock.csv)

## B · What a valve tells us that a pump does not

I used [ZeMA's hydraulic rig data on UCI](https://doi.org/10.24432/C5CW21), already used for [H1](../../hydraulics/H1_PUBLIC_HYDRAULIC_TWO_CUT_REPORT_2026-07-24.md). The target here is valve grade. H1 asked about the accumulator. We retained the 1,449 stable cycles out of 2,205. Each lasted 60 seconds and contained 6,000 paired pressure samples. For each of 144 settings I took the median of the cycle scores. The four valve grades go from 73, close to failure, through 80 and 90 to 100, optimal switching. They are labels for equipment conditions.

![Matched changes in pressure disagreement by valve and pump condition](matched.svg)

For each combination of cooler, pump and accumulator, the relative disagreement fell at **every** step of better valve switching. Across all 36 combinations the median went from 0.16560 to 0.16086. The raw pressure gap and a version shifted by half a cycle also preserved the order in all 36 sets. Ranking the settings alone is insufficient evidence that synchronisation or the particular ARA formula caused the result.

For the pump comparison, I instead held valve, cooler and accumulator fixed. Only **8 of 48** sets showed lower disagreement with no leakage than with severe leakage. The separate FS1 flow reading increased at every improvement step in **48 of 48** sets. A better functioning pump can accompany a larger pressure difference on this cut. The pressure measure does not track all forms of transport in the machine.

Every matched valve group runs in the same order from 73 to 100, and every pump group from severe leakage to none. Equipment history and drift therefore remain possible explanations. These are matched settings on one machine, not independent machines or randomised trials.

[All stable cycles](results/rig_cycles.csv) · [Condition medians](results/rig_cells.csv) · [Matched contrasts](results/rig_contrasts.csv) · [Primary summaries](results/rig_scores.csv) · [Flow comparisons](results/extra_grades.csv)

### Did one number travel across settings?

I asked this **after seeing the ranking**. For each grade, find its median score in the training cycles. Give a withheld cycle the grade with the nearest median. A four-class balanced accuracy gives each grade equal weight. Average the withheld settings equally. The procedure uses a finished cycle to identify its grade, without access to the matching partners at classification time.

| Reading supplied to the classifier | Withhold cooler setting | Withhold pump setting | Withhold accumulator setting |
|---|---:|---:|---:|
| Raw mean absolute pressure difference | 30.42% | 41.69% | 44.55% |
| Mean unsigned relative difference | 76.18% | 77.97% | 77.23% |
| Mean V after a 30-second shift | 70.56% | 82.98% | 82.94% |
| Mean V from original paired samples | **88.19%** | **87.59%** | **88.02%** |
| Two pressure profiles, 12 means and 12 standard deviations each | 68.40% | 94.04% | 87.36% |
| Mean V after averaging each gauge in 5-second bins | **97.08%** | **97.22%** | **97.13%** |

The five-second instrument first averages each pressure within 12 bins, then compares the two averages in each bin and averages the 12 squared relative differences. Averaging the pressures over the whole minute before taking a single relative gap gave 25.14% in the cooler comparison. The order and time scale of the operations matter. Five seconds came from H1's existing bin size. We inspected its transfer after seeing the first result and have no evidence that it is the optimal window.

With raw V, the three individual cooler scores were 64.58%, 100% and 100%. In the forward diagnostic I used the first cooler block to classify the second, then those two blocks to classify the third. Raw V got 969 of 969 eligible later cycles right. This split never tests the difficult first block. The more informative all-block average is 88.19%. Temperature, test order, repeated cycles and the fixed load programme limit generalisation. The comparison covers a few simple classifiers on the same archive. It does not establish an advantage over the best available monitoring method.

[Benchmark definitions](BENCHMARK.md) · [All comparisons](results/benchmark_summary.csv) · [Every withheld setting](results/benchmark_folds.csv) · [Raw V predictions](results/valve_predictions.csv)

### What happened at the poles?

PS2 read exactly zero at 1,172,640 of 8,694,000 stable samples. PS1 remained positive. All these points give V of 1. At the other points both pressures are positive. If $f$ is the fraction at that pole, the cycle score is exactly

$$
\overline{V}=f+(1-f)\overline{V}_{\rm both\ positive}.
$$

Did the pole fraction alone explain the score? Withholding cooler settings, it gave 27.22% balanced accuracy. The mean over the positive part alone gave 26.04%. Their original combination gave 88.19%. A count of zero readings and a measure of the rest of the cycle each lose something that their combination retains under this classifier. The two terms can compensate for changes irrelevant to the valve. No extra independently measured information is created by the arithmetic.

[Cycle decomposition](results/extra_cycles.csv) · [Individual controls](results/extra_folds.csv)

## What I would take back to Connection and Scale

**First measure a particular exchange. Then test whether the proposed geometry estimates it.** The rock receiver gives a direct reference for path transmission while the hydraulic rig shows that a relative pressure reading can reveal one functioning component and mislead us about another. A single unqualified “amount of Connection” would combine those questions.

For a next test I would lock the five-second rule before using a second rig or a new run with the valve grades randomised. Record the commanded valve change and actual response delay independently. The decisive question is whether lower V still predicts shorter delay under matched load when the operating order changes. To test the literal number of connections, use a system with an independently known number of active paths and vary conductance separately. These observations do not yet identify a gravitational cause, or establish that lower information variance implies a greater link count.

## Reproduction

From this directory run the following with Python 3.10 or later and NumPy. The original run used NumPy 2.4.6. Verification reads the original files and checks the saved tables. Adding **--write** to each of the first three commands regenerates the corresponding tables in results. The chart uses only the standard library and redraws the SVG.

    python -B measure.py
    python -B followup.py
    python -B benchmark.py
    python -B chart.py

The [primary input manifest](results/source_files.csv) and [extra channel fingerprints](results/extra_channels.csv) identify the inputs. The rock files live in the [T465 source archive](../../irrationality_di_ara/T465_information_transfer_connection_quality/source/4tu_processed). The UCI archive is present locally at [the H1 data directory](../../hydraulics/public_data/README.md) and is ignored by Git. For a fresh checkout, obtain the [UCI ZIP](https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip) there as condition_monitoring_of_hydraulic_systems.zip. The code reads the pressure and flow rows directly from that ZIP. If the H1 feature cache is present, the benchmark also checks its five-second means.

Sources are [Veltmeijer, Naderloo and Barnhoorn, 2024](https://doi.org/10.1007/s40948-024-00812-7), the [4TU archive](https://doi.org/10.4121/21557910) and [Helwig, Pignanelli and Schütze's hydraulic data](https://doi.org/10.24432/C5CW21). Derived scores and the matched comparisons are this study's calculations.
