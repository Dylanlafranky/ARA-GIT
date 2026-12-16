# T486 · Can the colony help us read one ant’s next move?

15 December 2026, Brisbane · Development pilot on published observations · [Plan](PLAN.md) · [Predictions](results/probabilities.csv) · [Scores](results/scores.csv) · [Audit](results/audit.json)

**Relative fullness was a weak compass. It was a competitive way to compress the two readings.** None of the three primary checks passed its full criterion. The most useful finding was that a nearly perfect balance at the ridge combined two different patterns within a trip.

## The cut

Dylan chose the forager’s fullness F against its colony’s fullness C. Terra proposed the orientation, forecasts, controls and criteria. Following [Axiomatic §11](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L645), use x = 2F/(F+C). At x = 1 both are equally full relative to their own references. At x > 1 the forager is relatively fuller. There were ten one-sided zeros, no zero totals and no exact equalities. These two fractions describe different physical amounts.

[Baltiansky, Frankel and colleagues](https://elifesciences.org/articles/77659) report that foragers with more food in their storage pouch tend to head deeper into the nest. Their [empirical Figure 2 data](https://cdn.elifesciences.org/articles/77659/elife-77659-fig2-data1-v1.csv) contain 896 exchanges across 12 foragers, 182 indexed trips and three experiments. The next interaction's distance from the entrance is recorded as inward, outward or in the same distance bin. An ant can move and remain in that bin. The published load change near 0.45 was known before the test.

[Greenwald and colleagues](https://elifesciences.org/articles/31730) used the eventual saturation level of the colony to normalise C. Its denominator depends on the completed experiment. These scores measure retrospective performance on an experiment omitted from fitting. They cannot establish live prediction or causal control by the colony. The colony reading can partly reflect the ant itself.

## 1 · Which side predicts direction?

My rule predicted inward above 1 and outward below 1. It got **339 of the 639 bin changes** right. Balanced accuracy averages the fraction of inward moves identified and the fraction of outward moves identified. This prevents the more frequent outward moves from dominating the score. The 257 same-bin rows return in the three-way tests.

| Experiment | Changes | Relative fullness | Published F > 0.45 comparator |
|---|---:|---:|---:|
| A | 263 | 47.53% | 58.62% |
| B | 148 | 55.09% | 71.53% |
| C | 228 | 51.67% | 53.74% |
| Equal weight per experiment | 639 total | **51.43%** | **61.30%** |

The rule fell below 50% in A. The published rule was developed from the same data so it has a prior advantage. [Full direction scores](results/binary.csv)

## 2 and 3 · Does the colony add information, and what survives compression?

For each experiment, I fitted all models on the other two. Each model used position, time and the available earlier change of bin. A common quadratic logistic model gave probabilities for all three directions. Each score is the mean sum of squared probability errors (Brier score). **Lower is better.** The model called ARA uses x and its square and is free to learn a curved response. Its result is distinct from the fixed rule above.

| Fullness information supplied | A | B | C | Equal mean |
|---|---:|---:|---:|---:|
| Ant F | 0.64548 | 0.64626 | 0.62769 | 0.63981 |
| Ant and colony F, C | 0.64296 | 0.66812 | 0.62105 | 0.64405 |
| ARA x | 0.64342 | 0.63909 | 0.63036 | **0.63762** |
| Difference F − C | 0.64832 | 0.63534 | 0.63841 | 0.64069 |
| ARA x and sum S | 0.64480 | 0.66315 | 0.61902 | 0.64233 |

- Adding C to F helped A and C, hurt B and worsened the mean. There was no consistent additional benefit.
- The ARA model improved on F by 0.00219 on average. Its descriptive interval from resampling foragers was −0.00358 to +0.00742. The most probable class was correct 45.05% of the time versus 45.57% for F, weighting experiments equally.
- The single ARA coordinate beat the pair on average, driven by B. In C it scored **1.50% worse** than the pair, outside the declared 1% margin. The primary compression criterion failed. The margin is a practical choice for this pilot.
- S = F+C restores the discarded scale. F = xS/2 and C = (2−x)S/2. Predictions from a particular fitted model can change under a reversible transformation because the model allows different curves and penalises their coefficients. No new observed information was added.

The input check found 24 backwards and 16 tied timestamps in 714 consecutive pairs. We kept the original labels and disabled history after a conflict in that trip. Excluding all 32 affected trips left 735 rows. Compression passed in that subset and failed again with the history features removed on all rows. The direction and additional-information criteria failed in both checks. [All decisions and descriptive intervals](results/verdict.json)

## A near balance with two different sources

The near band was set in advance. The split by whether a following row exists was added **after** seeing the near balance. Numbers are counts in order inward / same bin / outward.

| ARA coordinate | All labels | Next exchange visible in this trip | Last listed exchange |
|---|---:|---:|---:|
| Below 0.9 | 85 / 105 / 169 | 78 / 104 / 74 | 7 / 1 / 95 |
| 0.9 to 1.1 | **97 / 83 / 99** | **96 / 82 / 59** | **1 / 1 / 40** |
| Above 1.1 | 65 / 69 / 124 | 65 / 69 / 87 | 0 / 0 / 37 |

Near 1, the first group contributes a net **37 inward**, the last-listed group **39 outward**. These nearly cancel. All 714 labels that could be reconstructed from the next indexed bin agreed with it. For the remaining 182, the CSV supplies a label but no next same-trip row to check. I cannot identify all 182 as exits. The primary analysis retained those labels.

There is an exploratory lead. In **each** experiment, the near band had the largest excess of inward over outward moves per observation among rows with a following entry. But bin position, elapsed time and load also vary. Knowing that another entry will exist requires looking ahead. A future study could use time since entry and the history of earlier exchanges to distinguish continued distribution from a return towards the entrance. Keep trip endings as outcomes and obtain an independently calibrated colony scale. [All counts by experiment](results/trip_check.csv)

## Reproduce

Run in this folder with Python, NumPy and SciPy. The [source CSV](elife-77659-fig2-data1-v1.csv) is retained unchanged. The first command verifies its SHA-256 or retrieves it if absent. Use a new directory for a rerun. To audit the current result run `python verify.py results`.

```sh
python fetch.py
python forecast.py rerun
python grade.py rerun
python verify.py rerun
python inspect_trips.py rerun
```

[Local hashes](results/freeze.json) record the source, plan, scoring code and outputs of the fitting step before the new scores were calculated. This is an internal record. The [verification](verify.py) rebuilt features, checked training gradients, held-out probabilities and scores for 45 fits, verified the binary decisions and checked the indexed next positions. Only three experiments are available. The resampled intervals condition on the existing fits and cannot measure generalisation across a population of colonies.
