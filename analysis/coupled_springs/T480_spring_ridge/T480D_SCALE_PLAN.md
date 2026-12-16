# T480D · Which scale does a handover follow?

Local follow-up plan, 14 December 2026. The T480 timing, balance and ridge scores stand. The original 5% grid produced 11 timing coincidences out of 12 observable pairs for eight turns. Across all ten springs at 5%, the count was 17 out of 56 observable pairs. Many of the longer springs passed the 1% point before the speed crest. These results motivated this extension. No new settings below have been run.

## Two things changed along with turn count

T479 prepares the initial state with a smooth spectral weight exp[−(sω/ωref)²/2]. Its smoothing time is σ = s/ωref. The parameter s is a fraction of a clock of the whole spring. Changing the number N of turns changes the smoothing time relative to one turn even at fixed s. The ratio β of end mass to whole wire mass also entails a different ratio to a single turn's mass.

On the [T480 reference clock](T480_PROTOCOL_v1.md), τ = √(C m_wire)/N, so

- σ/τ = s N √(β + 1/3).
- End mass / mass of one turn = β N.

In the source N = 8, s = 0.10 and β = 0.05. Therefore σ/τ ≈ 0.4953 and the moving end mass is 0.4 turn masses. These are exact transformations of **the model inputs**. No measured event went into these equations. They do not imply an exact physical width of the travelling pulse. This is Terra's diagnostic prompted by Dylan's distinction between a whole and its internal scale.

## Fresh two-by-two comparison

Use pitch 13 and 17 mm for N in {4,5,6,7,9,10,11,12}. Exclude the reference length, 8. Sixteen new geometry groups, each measured under the four conditions. All other terms, the observation interval, cut, 1% event, peak definition and τ clock are unchanged. Reusing modes when only the preparation changes is exact for this linear model.

| Code | Smoothing time in turn units | End mass in turn masses |
|---|---|---|
| W | 0.10 N √(0.05 + 1/3) | 0.05 N |
| P | 0.80 √(0.05 + 1/3) | 0.05 N |
| M | 0.10 N √(0.05 + 1/3) | 0.40 |
| PM | 0.80 √(0.05 + 1/3) | 0.40 |

Recover β from the mass column. Recover s from the smoothing column by dividing by N √(β + 1/3). No search over widths or masses. W repeats the original scaling. P holds smoothing fixed relative to a turn. M holds relative end mass fixed. PM holds both fixed.

## Predictions

1. If the local geometry sets the coincidence, PM will meet the original timing rule for at least 12 of 16 groups and give more hits than W in at least 12 of 16. All N − 1 locations count. An absent event is a miss.
2. P will improve more than M. Require P to give strictly more hits than M in at least 12 of 16. Include ties in the denominator.
3. Keep the ridge check at the central join for even N only. Report it as a diagnostic. Preserve the separation between a half reaching 1%, the local force balance and exchange of release rates.

Report results for every setting. Do not reclassify W failures. Compare 48 and 96 elements per turn. Refine changed timing classifications at 192 elements and retain uncertain cases. The study manipulates a numerical preparation, with no claim that it identifies a unique property of a physical coil.
