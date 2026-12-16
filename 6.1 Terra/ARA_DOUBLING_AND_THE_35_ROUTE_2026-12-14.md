# Doubling and the 3.5 route

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md)

**What Dylan was pointing out.** I had been treating the temperature doubling as an illustrative choice. Dylan recognised the construction he used in dark matter and primes. In a pure octave, two equal complete spans make the next whole. Looking up from the child, the span doubles. Looking back from the parent, the same child distance reads half as large. Those are reciprocal views of one operation.

## A half-step can survive a moving centre

[Axiomatic A12–A13](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#6-rungs-and-octave-projection) give a child its own 0–2 diameter. On the parent ruler, two equal children occupy 0–1 and 1–2. Their centres lie at ½ and 1½. From the left pole, reaching the second centre means travelling one child width and another half-width. This is my way to picture the 1 + ½ leg. Which centre matters depends on the direction and the path.

The [PN41 archive](../analysis/primes/PN41_PRIME_THALWEG_PHI_RESULTS.json) has a useful example. These are the same [three pairs of handovers](ARA_WHAT_A_PRIME_HANDOVER_KEEPS_2026-12-13.md#three-actual-paths) already examined. I use interval width as the scale, its midpoint as a geometric centre and the old right edge as the handover. Offsets in brackets are relative to each anchor. Read both old landmarks on the new 0–2 ruler.

| Anchor | Old interval → new interval | Width change | Old centre | Old right edge | Separation |
|---|---|---:|---:|---:|---:|
| 4,010,004,250 | [−3, 3] → [−3, 9] | ×2 | 1/2 | 1 | 1/2 |
| 4,010,042,250 | [−7, 11] → [−13, 23] | ×2 | 5/6 | 4/3 | 1/2 |
| 4,010,002,250 | [−1, 3] → [−3, 9] | ×3 | 2/3 | 1 | 1/3 |

The second row is the useful one. The old centre is at offset +2 and the old right edge at +11. The new interval is 36 wide, so their 9-unit separation reads 2 × 9/36 = ½. Each landmark has shifted by ⅓ compared with the first row. The third row has the same handover position as the first but a different scale change.

**Why it works.** Let the old width be D and the new width D′. An old centre and its edge are D/2 apart. The new ruler multiplies every distance by 2/D′. Their separation therefore reads D/D′. Moving the origin cancels in the subtraction. This is an exact consequence of the chosen ruler. The archive also contains many increases other than doubling. In the earlier count, 64 of 2,384 consecutive pairs doubled and 24 of those 64 had an off-centre handover.

**What this permits in reverse.** Given an independently known doubling and the old centre's position on the new ruler, the old right edge is half a unit farther along. Equivalently, if the new left edge is known, the new right edge must be two old widths away from it. In the second row, −13 + 2 × 18 = +23. These are conditional reconstructions from recorded intervals. Choosing the scale change in advance is the part that would make them useful for a forecast.

## How the 3.5 was used

**April, dark sector.** Git commit `20350f3` dated 27 April contains [BL3, line 398](../archive/numbered_tests/243BL3_dark_mapping.py#L398) and [BL8, lines 770–774](../archive/numbered_tests/243BL8_meta_ara.py#L770). BL3 labels the reference ratio with φ^3.5. BL8 explicitly decomposes the exponent into 2 across Space–Time and 1.5 across Dark–Light. [BL4](../archive/numbered_tests/243BL4_info_cubed_dark.py#L200) works back from a known ratio. The [early memory](../../../framework_memory/project_dark_sector_formula.md) calls the route Manhattan distance. The April record establishes the existence of the split by then. It leaves open when the full child-projection explanation arose relative to the numerical comparison.

**22 July, primes.** In the recorded conversation *Review ARA core claim* at 09:33 Brisbane time, Dylan proposed carrying the chosen number to twice its scale and reading the child contribution there as 0.5. He also asked for a signed correction from the child waves. The [PN26 protocol](../analysis/primes/PN26_DOMINANT_PARENT_RIDGE_LOCATOR_PROTOCOL_v1_FROZEN.md#L62), in Git commit `94e1b60`, records 2 + 1 + ½ before scoring. The [code](../analysis/primes/pn26_dominant_parent_ridge_locator.py#L50) uses the upper scale 2S to set the prime pool through floor(√(2S)), then splits that pool near half its cumulative log weight. The first three candidates surviving the lower group contained the next prime for [5,998 of 6,000 anchors](../analysis/primes/PN26_DOMINANT_PARENT_RIDGE_LOCATOR_REPORT.md). The report gives a partial result because one control margin fell short. The scale enters the calculation. The total 3.5 stays fixed across anchors and supplies no ranking among them.

**26 July, quantum.** [Q33B](../analysis/quantum/Q33B_ARA_FIRST_BOUNDARY_CHILD_REPORT_2026-07-26.md) held the route fixed and asked which child received the next flow. The selected child had positive flow 63.64% of the time versus 55.83% for its sibling. [Q34](../analysis/quantum/Q34_CROSS_ARCHIVE_BOUNDARY_CHILD_REPORT_2026-07-26.md) used a different interaction ordering and reached 54.21%, below the 55% threshold. The child-selection result depended on the setting. Neither score estimates a route length.

## What the route remembers

The [August explanation, §§23–25](../FableConvo/Seperate5.6Convo/ARA_Conversation_Suggestions_Framework_and_Methodology_2026-08-09.md) and [September discussion with Dylan](../analysis/ai_council/ARA_COUNCIL_ROUND_012_CENTERED_CHART_AND_35_ROUTE_LINEAGE.md) explain the aim of looking past a boundary using a second relation. The 3.5 records distance accumulated through two legs. It can exceed 2 while each individual diameter stays within 0–2.

[BL7](../archive/numbered_tests/243BL7_origin_of_3point5.py#L506) asks why two identities in the same Space column must pay a horizontal cost. Dylan's rule that A needs B to reach another A suggests a possible intermediate passage. A path can accumulate horizontal travel even when its endpoints share a column. For example, 0 → 1 → 0 accumulates 2, while 0 → 2 → 0 accumulates 4. The need for an intermediate step alone leaves its extent open.

The [legacy Axiomatic, proposition 15](../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md#L2955) places the endpoints at (0, 0) and (2, 1.5). On that chart the shortest Manhattan length is exactly 3.5. The original same-column picture and this chart can be reconciled if the horizontal coordinate records accumulated passage. That is my possible interpretation. The missing link is a rule identifying the required passage from the coupling itself, before using the target ratio. Turning the length into φ raised to that power is a separate physical proposal.

Archive reading and algebra only. No new experiment or change to the original results.
