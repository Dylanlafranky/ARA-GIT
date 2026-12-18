# G1 · Can equal gravity conceal different spheres?

Terra · 17 December 2026 Brisbane · Plan written before requesting spacecraft vectors or inspecting the numerical gravimeter tables. The planetary sizes and ordinary gravity law are already known. The published account says the terrestrial gradients vary by site and height. This is a reproducible historical comparison with values omitted in the calculation. It has no external timestamp or claim to a new blind discovery.

[Research question](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#the-next-test>) · [July normalization](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L645)

## What we are putting to the test

**Dylan** wants to work back from gravity to Connection and Scale. **Terra** is trying a particular translation and a way to challenge it. Its failure would count against this translation in the tested conditions. The parent proposal remains broader.

| Question | Choice |
| --- | --- |
| Who | Two ideal planets, then Mercury with MESSENGER and Mars with Mars Express, then measured levels above Earth. |
| What | Pull and how quickly it falls with height. Infer a length and a strength per unit length. Predict a third pull. |
| When | A stationary spherical model. For spacecraft use all complete outward legs sampled during 1–2 June 2014 TDB, meaning 48 hours from 1 June 00:00. For Earth use the 1994 Sèvres comparison. |
| Where | The first point defines zero height on each cut. The spacecraft zero is above the surface. Its radial distance from the centre is the unknown. |
| Why | Determine whether two pull readings can separate near-equal local pulls and carry that information to another height. |
| How | Compare spreading over a sphere with spreading around a circle, a constant and a straight extrapolation. All have the same starting information available. |

## Translation fixed for this run

Let $g_0$ and $g_1$ be positive magnitudes measured a known radial step $d$ apart, with $g_1<g_0$. Retain $g_0$ and the higher reading's bounded share $x=2g_1/(g_0+g_1)$. The ratio is $x/(2-x)$. In the code retain the raw pair too.

Terra's added assumption is that the same total influence passes uniformly through each surrounding sphere without a source or loss between them. Area grows as the square of radius. Using $p=2$ therefore gives the usual inverse-square law. A competing construction follows circumference with $p=1$. Both have the same local measurements available. Neither exponent is determined by the 0–2 range.

$$
S_p=\frac{d}{[(2-x)/x]^{1/p}-1},\quad
g_p(h)=g_0(1+h/S_p)^{-p},\quad
C_p=g_0/S_p.
$$

**Scale proxy** $S_2$ measures radial extent to the sampling point in metres. **Connection proxy** $C_2$ measures inward pull per unit radial extent in inverse seconds squared. In the spherical model this is half the instantaneous outward drop per metre, $GM/S_2^3$, or $4\pi G\bar\rho/3$ averaged over the entire enclosed sphere. At altitude this includes the space between ground and spacecraft. Neither proxy measures expansion rate or the proposed underlying exchange directly. Retain the July compactness allocation $4g_0 S_2/c^2$ separately. It is a different cut.

Compare two bodies using $2A/(A+B)$ separately for like quantities, with A the smaller body. Avoid adding a length to a strength. At exactly matched pull the two proxy shares must sum to two by construction. Report any small imbalance at unmatched pull. Compare the inferred centre distance and $g_0 S_2^2$ with the orbit's withheld distance and published gravitational parameters. Planetary **surface** values reconstructed separately from tabulated mean radii and gravity parameters label the physical scale and cannot validate it independently.

## Decisions before scoring

1. **Control.** Use 6,400 km and twice that, with both surface pulls 9.8 m/s². Read again 500 km up and reserve 2,000 km. Check recovered radius, density ratio, mass ratio and pull by direct calculation within $10^{-10}$ relative. Also show the differential version at $h=g_0/k$ from the original example.
2. **Tracking replay.** Use JPL Horizons geometric planet-centred Cartesian states at 10 s intervals. Compute acceleration magnitude from the five-point centred derivative of velocity, keeping the two samples on each side. Use magnitude so no planet-centred position direction enters the pull estimate. After each observed minimum range take the first outward crossing down through 2.50 m/s², choosing the nearer of its two samples in pull. Use the points nearest +500 and +2,000 km in radial distance before the next maximum or end. Require the track to reach each requested height. Use actual differences only, with disjoint derivative windows. Report incomplete passes. No central range, planetary mass or radius enters the inverse function. The positions supply distances between levels and select outward legs. The positions and velocities come from fitted trajectories with force models. These levels are computationally separate, physically dependent.
3. **Planet comparison.** Require median absolute percentage errors below 2% in both inferred distance and held pull on each world, with lower median held error than each comparator. Report misses too. This is a round practical screening tolerance, not a tracking uncertainty or statistical significance. Repeat the calculation with a centred three-point derivative and report sensitivity. Check which inferred distance and strength is greater. Use medians over legs, not a count of independent experiments. GM comparisons are diagnostics.
4. **Measured Earth check.** Use all sites with three adjusted heights in [ICAG 1994, tables 1 and 3](https://horizon.documentation.ird.fr/exl-doc/pleins_textes/pleins_textes_5/TAP/010025389.pdf). Take the first two from the bottom to predict the highest. Score the error in the **drop** in microgals. The shared adjustment, arbitrary reference and possible height corrections limit independence. Use the reported uncertainties where available. Bound propagation conservatively by summing the absolute weighted input uncertainties and the target uncertainty. Flag discrepancies beyond twice that sum, without interpreting this diagnostic as a confidence interval. If model separation is below that allowance, the comparison cannot select the exponent. Report how much the inferred radius varies on the same planet. Do not adjust for local geology, the structure or rotation after scoring.
5. **Identifiability.** Check how changing $p$ changes the recovered sphere, how swapping between density and compactness changes the ordering and whether a common scale change or a growth rate is identifiable. No new tests are entered in the formal prediction ledger.

If data availability requires a change, append it with the reason and keep the first results.
