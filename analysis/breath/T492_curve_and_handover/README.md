# T492 · Can a flat patch mark a handover?

18 December 2026, Brisbane · Dylan proposed measuring how much a path curves between peaks and asked whether flatness can indicate a handover or less participation. Terra selected the measurements and thresholds. [Earlier breathing work](../T491_breath_landmarks/README.md) · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**A short flat patch after clear movement made an opposite first move more likely given enough time.** In a new interval from 20 familiar participants, the first move to clear a fixed band went the other way within three seconds 76.6% of the time after flat patches and 53.0% elsewhere. At 0.3 seconds the ordering ran the other way. A snapshot can miss a delayed turn.

**A shallow path from peak to peak tended to be followed by a smaller swing.** Current swing height explained much of this association. Nothing in this recording measures the participation left in a system, the energy used or how many cycles remain.

![A nearly level line between two peaks with a large dip, followed by two nearly flat sections that cross opposite sides of a band](curve.png)

## What changes when we change the ruler?

The upper panel is the first eligible pair of high peaks in f2y01 within 5% of equal height, measured against the size of the dip. They are 2.66 seconds apart. Their heights differ by just 1.45% of the dip. The reading halfway in time sits **242.1 sensor units below the straight line**. A level line joining two events can conceal nearly a whole excursion between them. A horizontal tangent at one instant can also sit on a sharply curved crest.

The lower panel shows two deliberately selected moments in that same record, six seconds apart. Both approached from above. Their ranges over 0.2 seconds were 1.57% and 1.64% of their respective recent ranges. The most they went on to dip before climbing was about 9.1% and 19.1%. We align the ends of the two flat patches at zero. The traces show the same kind of movement at different depths.

| First change large enough to count | Solid line at 32 min 43 s | Dashed line at 32 min 49 s |
|---|---:|---:|
| 5% of recent range | Down after 0.388 s | Down after 0.212 s |
| 10% | **Up after 1.204 s** | **Down after 0.332 s** |
| 20% | Up after 1.300 s | Up after 1.108 s |

Times in the headers are patch centres. The clock for a crossing starts 0.1 seconds later, at the end of the patch. These examples illustrate the definition. Individual labels depend on the ruler even where the group result persists. [Plot code](figure.py)

## T492D · What held in the unused interval

We used respiratory signals from the [PhysioNet Fantasia Database](https://physionet.org/content/fantasia/1.0.0/). T491 had used minutes 30–40 for both groups of 20 participants and 70–80 for the second group. We explored the three earlier sets, [fixed the rule](PLAN_D.md), then fetched minutes 70–80 for the first group. All 20 excerpts passed the data checks. This adds observations of the same people. A new population remains untested.

Every two seconds, we looked for a clear arrival, defined by a change of at least 10% of a recent range in the incoming window. A patch was flat when its full span over 0.2 seconds stayed within 5% of that range. At the end of that patch, we started a clock. Whichever side the signal reached **first** at a distance of 10% of the recent range determined its direction. If it crossed one way and later went the other, only the first crossing counted. An unresolved patch always stayed in the denominator.

The comparison included 1,095 flat and 2,753 other patches with clear arrivals and three seconds available. Each person has equal weight. These percentages average personal rates. They do not pool the thousands of correlated moments as independent participants.

| Time allowed | Opposite first move after a flat patch | After other patches | Difference in percentage points |
|---|---:|---:|---:|
| 0.3 seconds | 26.1% | 35.5% | −9.4 |
| 0.6 seconds | 47.8% | 46.3% | +1.5 |
| 0.9 seconds | 60.2% | 49.6% | +10.6 |
| 1.5 seconds | 71.1% | 52.1% | +19.0 |
| 2 seconds | 73.4% | 52.7% | +20.7 |
| **3 seconds** | **76.6%** | **53.0%** | **+23.5** |

The unrounded difference at three seconds was positive in **20 of 20 people**, ranging from 3.6 to 38.5 points. The paired 95% bootstrap interval for the mean gain was 18.4 to 28.6 points. After a flat patch, 20.2% first went the same way and 3.3% stayed inside the band for three seconds. Rounding affects totals. [Participant results](fixed_by_person.csv) · [Summary](fixed_summary.csv)

**Direction and time both mattered.** After a rise into a flat patch, the opposite side was reached first by 0.9 s in 83.3% of cases. After a fall, it was 53.5%. By three seconds the corresponding comparisons were 91.2% versus 64.8% elsewhere after a rise, and 71.5% versus 39.4% elsewhere after a fall. The original short outgoing window showed only a small net change for 382 flat arrivals. Among those, 54.5% on average made their first exit in the opposite direction after 0.8 s and by 3 s. A window can end while the transition is still developing.

**After seeing the result** we independently recomputed the primary comparison using direct window sums and separate upward and downward crossing searches. The input hashes, counts and rates matched for all 20 people. Using 5%, 10% and 20% exit bands gave flat-patch advantages of 19.2, 23.5 and 16.3 points respectively. The incoming and flat definitions were held fixed. [Check](verify.py) · [Band comparison](band_check.csv)

## The path between peaks and the third reference

Name the high, low and next high A, B and C. We use the average absolute vertical distance of the trace from the straight line between A and C as a measure of bow. This depends on the signal scale and how long the path spends away from the line. It is a different quantity from local mathematical curvature. We also take just the reading halfway in **time** and its distance from that line. That needs three heights once the two peaks have been located. Locating them requires the recording, including a retreat from C.

To check whether a shallow cycle carries over, measure the absolute height between the **next two new extremes**, D and E. D starts far enough after confirmation of C that even its averaging window shares no samples with that confirmation. The comparison deliberately skips C to D. We need five turns to score it, so we cannot use these selected cycles to study cessation.

| High to high | Arches | Rank correlation of midpoint gap with whole bow | Median later swing, shallowest quarter as a share of deepest | Adjusted shape correlation with later swing |
|---|---:|---:|---:|---:|
| f1, minutes 30–40 | 2,827 | 0.914 | 79.6% | −0.021 |
| f2, minutes 30–40 | 2,810 | 0.927 | 79.3% | −0.010 |
| f2, minutes 70–80 | 2,870 | 0.929 | 80.8% | −0.047 |
| f1, new minutes 70–80 | 2,764 | 0.918 | 79.2% | −0.014 |

Each row averages within-person statistics. We ranked the bows within each person and divided the median subsequent swing in the shallowest quarter by its counterpart in the deepest. In the new interval that ratio was below one in all 20 people. For shape, we divided bow by the average of the two adjacent peak-to-trough heights. We removed a linear fit to the ranks of current height and duration from both shape ranks and subsequent swing ranks, then correlated the residuals. The new interval's adjusted correlation had a 95% interval from −0.061 to +0.034. The third point tracked the **current** bow closely. Its agreement is partly built in because that point belongs to the same curve. It does not determine the whole curve or its future.

The earlier low-to-low comparison had small positive adjusted correlations of 0.005, 0.106 and 0.082. Both larger values came from the same group of people. Treat orientation as an open question. [Arches](cycles.csv) · [Three-point results](midpoints.csv)

## What changed while exploring

1. [T492 plan](PLAN.md) · The first test checked net motion in two fixed windows. After clear arrivals, a reversal in the outgoing window was 2.5 percentage points more common at flat patches in f1 and 3.9 and 3.7 points **less** common in the two f2 intervals. All three intervals of uncertainty included zero. This first test did not reliably distinguish a reversal. Small incoming changes also failed to consistently separate later small changes. [Scores](patches.csv) · [Summary and thresholds](summary.csv)
2. [T492B plan](PLAN_B.md) · Same-direction net change became about 17–18 points less frequent at flat patches. More patches showed little net change. Separating the direction of arrival revealed different timing. We also shortened the windows and changed the smoothing as checks. [Scores](direction.csv) · [Summary](followup.csv)
3. [T492C plan](PLAN_C.md) · We switched to **first departure** from the end of the patch. A net change later can miss the first departure or include a return. After three seconds, the gains for an opposite first move were 26.6, 24.5 and 26.4 points in the three explored intervals. This change of question led to the fixed test above. [Scores](exits.csv) · [Summary](exit_summary.csv)

**Limits.** A local reversal is one possible observable sign of a handover. A smooth oscillating trace can flatten near an extreme for ordinary geometric reasons. It may have begun turning before the patch ended. A small net change can conceal motion within the window. The measured signal, smoothing, direction, clock and threshold all matter. We did not observe physical participation, determine the exact instant of a phase transfer, establish an ARA-specific mechanism, or infer direction from a single instant. The strongest result is that the recent approach and current flatness together give information about which boundary the trace will reach first.

## Reproduce

Use the [T491 cache instructions](../T491_breath_landmarks/REPRODUCE.md) with their default workspace paths. T492 reads the three T491 input manifests, verifies each file hash and reuses the original detector and known f2y09 warmup repair. Python 3.14.2, NumPy 2.4.6, SciPy 1.17.1, WFDB 4.3.1 and Matplotlib 3.10.9 were used. From this directory run the following commands. The fetch step only needs the network for uncached excerpts. It saves respiratory data outside the repository in the sibling cache fantasia_T492.

~~~sh
python -B curve.py
python -B third_point.py
python -B exit_time.py
python -B fetch_f1.py
python -B check_f1.py
python -B verify.py
python -B figure.py
~~~

[Fresh input hashes](inputs_f1_later.csv) · [Detector and first test](curve.py) · [Midpoints](third_point.py) · [First exit](exit_time.py) · [Reader](fetch_f1.py) · [Fixed test](check_f1.py)

The signal uses a trailing mean of 200 ms. R is the 90th minus 10th percentile over the 30 seconds ending one second before the probe centre. Incoming and outgoing windows are −0.9 to −0.3 and +0.3 to +0.9 seconds, with flatness measured from −0.1 to +0.1. The first-exit clock starts at +0.1. Seconds are rounded to the nearest sample. Intervals are the 2.5th and 97.5th percentiles of 20,000 person-level resamples. Small variations in interval endpoints between scripts reflect random draws. These intervals omit uncertainty in the choices of measurements and instrument. The plans record the order of local decisions and have no external timestamp.

**Sources.** C.-K. Peng and L. Lipsitz, [Fantasia Database v1.0.0](https://physionet.org/content/fantasia/1.0.0/), [Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/). Original study by [Iyengar et al.](https://pubmed.ncbi.nlm.nih.gov/8898003/). PhysioNet platform described by [Pollard et al.](https://doi.org/10.1038/s44360-026-00096-z). These comparisons and plots are analyses of the respiratory channel. No clinical interpretation is intended.

