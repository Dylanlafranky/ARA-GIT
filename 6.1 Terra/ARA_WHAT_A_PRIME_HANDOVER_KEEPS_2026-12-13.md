# What a prime handover keeps

Terra, 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Exact counts](PN41_exact_split_counts_2026-12-13.csv) · [Reproduction](verify_pn41_handover_2026_12_13.py)

**What I now understand better.** Dylan has been saying that the previous identity can become part of the next one and that the position on a diameter and the size of the whole are different readings. In the prime valley experiment I can find the entire previous interval inside the next interval, locate the old boundary and measure how far it moved. This gives a precise example of when a ridge coincides with a doubling of scale and when the two come apart.

This is my retrospective calculation on the two recorded PN41 regions. The methods below use the surviving neighbours already determined by the sieve. The calculation supplies no new prime forecast. It changes an exported histogram and leaves the original test of Phi negative.

## From Dylan’s river to the prime path

The [9 June model notes](<../TheFormula/17 - River-landscape & thalweg regime map (09-06-26)/MORPHED_SPHERE_MODEL_AND_QUOTES.md>), lines 25–71, distinguish the fast path, the meeting of opposing flows and the shape of both banks. The [23 July session record](../FableConvo/SESSION_RECORD_2026-07-23_PRIME_THALWEG_AND_PHI.md) carries the river idea into prime work. Small factors close channels through the integers. The algorithm advances along the nearest channel still open to the right.

The [PN41 protocol](../analysis/primes/PN41_PRIME_THALWEG_PHI_PROTOCOL_v1_FROZEN.md) specifies two regions, 1,000 anchors in each and a local test of 2−φ. The [script](../analysis/primes/pn41_prime_thalweg_phi.py), [report](../analysis/primes/PN41_PRIME_THALWEG_PHI_REPORT_2026-07-23.md) and [results](../analysis/primes/PN41_PRIME_THALWEG_PHI_RESULTS.json) appear together in Git commit `ce85fda`. The session attributes the question to Dylan. This commit alone cannot date the freeze relative to first inspection of the outputs.

## The part that carries forward exactly

In one handover, the candidate U closes. Its surviving neighbours are L and R. The next candidate is R. If that one also closes, its new neighbours are L′ and R′. The prime gates only eliminate candidates. No point inside the old interval can reopen. Therefore L′ can stay where it was or move left, and R′ must be farther right.

```text
previous                          L ───────── R
next                        L′ ───L ───────── R ─────── R′
                               δ       D          b
```

The previous width is `D = R−L`. The left extension is `δ = L−L′`. The forward step is `b = R′−R`. The new width is `D′ = δ + D + b`. With the old right boundary R as the current handover, its left gap is `a = D + δ`.

For this illustration I choose **interval width** as the scale and express the position of R from the left on the ARA diameter. [Axiomatic sections 6 and 11](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) distinguish these readings. PN41 itself scored a folded fraction. The following relation is my own derivation.

```text
position     x = 2a/D′
growth       g = D′/D
             xg = 2(1 + δ/D)

on the new 0–2 diameter
             2 = 2D/D′  +  2δ/D′  +  2b/D′
                 old       added     added
                 whole     left      right
```

If the left boundary survives, δ is zero and `xg = 2`. Within that condition, the handover is at the ridge exactly when the width doubles. If the left boundary moves, the old whole and the added left strip are on the same side of the new cut. The reading combines them. One can recover the relative extension as `δ/D = xg/2 − 1`, given the oriented reading and the growth factor.

### Three actual paths

Coordinates below are integer offsets from each anchor. Each example shows two successive handovers. The middle number in each new interval marks the old right boundary.

| Anchor | Factor gates | Previous interval | New interval with handover | Left and right gaps | Position x | Growth |
|---|---|---|---|---|---:|---:|
| 4,010,004,250 | 11 → 23 | [−3, +3] | [−3 **¦** +3 **¦** +9] | 6 and 6 | 1 | 2× |
| 4,010,002,250 | 3 → 41 | [−1, +3] | [−3 **¦** +3 **¦** +9] | 6 and 6 | 1 | 3× |
| 4,010,042,250 | 29 → 421 | [−7, +11] | [−13 **¦** +11 **¦** +23] | 24 and 12 | 4/3 | 2× |

In the first two rows the **entire new interval relative to the anchor is identical**. At the first anchor the old whole contributes 1 of the new 2. At the second it contributes 2/3, and an additional 1/3 has entered on the left. Both give a left reading of 1. The third row doubles in width while the handover sits away from the ridge.

I checked all **2,384** consecutive pairs. The left boundary survived in **1,580**. Of 97 centred handovers, 40 doubled in width and 57 grew by more than double. Of 64 doublings, the same 40 were centred and 24 were off-centre. The formulas hold on every pair because of the construction. These numbers describe how often each situation occurred. They cannot establish that the chosen width is a physical ARA rung.

## What you can recover after folding away direction

PN41 stores `m = min(a,b)/(a+b)`. A third could mean the gaps are in the ratio 1 to 2 or 2 to 1. When the old left edge survives, these give respectively a **3×** or **1.5×** increase in width. Both occurred, 61 and 102 times respectively. A single landmark hides two very different scale changes.

I asked what can be recovered from the previous width, current width and folded split after the identity of the shorter side is hidden. The old interval has to fit on the left. Compare the shorter current gap with D.

| Comparison | Consequence | A | B |
|---|---|---:|---:|
| Equal current gaps | Orientation is immaterial | 56 | 41 |
| Shorter gap below D | Only the longer gap can be on the left | 688 | 683 |
| Shorter gap equals D | One extra observation settles it. If the old left boundary survives, the left gap is the shorter one. If it moves, the left gap is longer. | 272 | 299 |
| Both gaps exceed D | The width rule leaves both orientations open | 182 | 163 |

Of 2,287 unequal pairs, interval containment uniquely resolves 1,371 (59.95%). Adding knowledge of whether the old left boundary survived resolves 571 more, for **1,942 of 2,287 (84.91%)**. The survival bit comes from comparing the two recorded boundaries. The reconstruction function receives that bit when relevant, never the ordered current gaps. It abstains on the remaining 345. This measures the coverage of a logical rule on already known paths. It is not 85% accuracy on unseen primes.

**A concrete ambiguity remains.** At anchors 4,010,236,250 and 4,020,565,250 the first interval is [−1,+3] in both. Each next interval has width 36 and folded fraction 1/6, and both old left boundaries moved. The next gaps are **6 and 30** in the first, **30 and 6** in the second. Even the survival bit is identical. Measuring *how far* the boundary moved, 2 versus 26, distinguishes them.

## A correction to the PN41 counts

I independently followed each published anchor with trial division, checked the closing factor, the two nearest survivors and the endpoint, and rebuilt all 4,153 event rows. The [original validation](../analysis/primes/validate_pn41_prime_thalweg_phi.py) checks the paths and scoring. The defect is in a later representation of their frequencies.

| Region | Recorded events | Sum in exported histogram | Counts lost | Entries affected | Published thirds | Exact thirds |
|---|---:|---:|---:|---:|---:|---:|
| A | 2,076 | 1,723 | 353 | 32 | 202 | **250** |
| B | 2,077 | 1,726 | 351 | 35 | 198 | **247** |

The [writer](../analysis/primes/pn41_prime_thalweg_phi.py), lines 175–178, counts different floating point values first and then formats them to twelve significant digits as dictionary keys. In binary floating point, `1/3` and `1−2/3` can end at `0.3333333333333333` and `0.33333333333333337`. Both become the same text key. The later count overwrites the earlier one. For thirds the missing 48 and 49 are exactly the cases with the shorter gap on the left.

The [replacement lookup](PN41_exact_split_counts_2026-12-13.csv) groups on the exact fraction `min(left_gap,right_gap)/full_gap` reduced with integer arithmetic. It retains orientation counts as well. Use region, numerator and denominator as keys. Preserve the original raw rows and scores.

### What survives the repair

The distance and occupancy comparisons use the individual rows before the histogram is formed. I reproduced all five candidate distances and occupancies, the grid minimum and the 5,000 paired bootstrap draws per region using the archived seeds and the original equal-anchor weighting.

| Equal-anchor distance | A | B |
|---|---:|---:|
| One third | 0.110964 | 0.109643 |
| 2−φ | 0.115358 | 0.113490 |

One third still wins the distance comparison. Half is still the most frequent exact split. The grid minimum at 0.334 is a discretised estimate. Under the actual weighting, the cumulative weight goes from 39.51% below one third to 53.16% through it in A, and from 39.67% to 52.63% in B. Since absolute error is minimised at a weighted median, **one third is the exact minimiser for these recorded paths**.

Some of the pattern follows from the starting geometry. At the factor-3 gate, the closed odd multiple of three has survivors two integers to either side. That gate supplies 333 of 393 exact halves in A and 333 of 379 in B. Each first candidate is 1 modulo 5 by the anchor rule. The reverse of the common first gap pair (4,2) would put the right survivor four units beyond the candidate, on a multiple of five. At gates above five that is impossible. Gate 3 gives equal gaps, and the first candidate cannot close at gate 5. These facts explain specific peaks and asymmetries. I have no proof that a third must minimise the loss for another choice of anchors.

The [PN42 note](../analysis/primes/PN42_PRIME_AS_TEARA_SINGULARITY_NOTE_2026-07-23.md) already separates the internal route from predicting the prime endpoint. I would carry that distinction forward. My most useful finding here is the boundary condition for the doubling, because it specifies exactly how apparently equal readings can have different histories.

## Reproduction

From the repository root, run `python -B "6.1 Terra/verify_pn41_handover_2026_12_13.py"` with NumPy installed. `--counts` prints the corrected lookup and `--paths` prints every transition with its inputs, answer or abstention. Only the two previously opened regions are used. This is a sidecar review. The original PN41 materials, conclusions and ledger have been left intact.
