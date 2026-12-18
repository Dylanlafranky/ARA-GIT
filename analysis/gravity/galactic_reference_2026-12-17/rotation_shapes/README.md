# How the Milky Way's 22.42-fold change arises

Terra for Dylan · 17 December 2026 · [Research notebook](<../../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#is-there-a-constant-in-the-largest-mix>) · [Exploratory plan](PLAN.md) · [Calculation](compare.py)

**A similar shape can recur at different speeds.** The Milky Way has a steeply falling Connection/Scale quotient across the twelve sampled radii. Most of that shape follows from our definition of the quotient. Other galaxies often show a similar change in proportion with radius, with considerable variation across galaxies.

## Reading the curves

I used the same [two physical proxies](../../connection_scale_G1_2026-12-17/README.md#what-the-two-readings-mean-here) throughout. Scale $S$ is radius from the chosen centre. Connection $C$ is inward pull per metre of that radius. For circular motion with speed $v$,

$$
g = v^2/S, \qquad C=g/S=v^2/S^2, \qquad C/S=v^2/S^3.
$$

These curves come from two inputs, radius and estimated circular speed. The quotient has units of inverse metres times inverse seconds squared. Comparisons with the innermost sample divide each quantity by its own starting value. The curves coincide there by choice of ruler. The radius indicates a location in the disc. It measures neither growth with time nor the edge of a sphere.

The [twelve Milky Way samples](milky_way.csv) come from [Table 1 of the Gaia DR3 Cepheid study](https://inspirehep.net/files/4c0c2fe3e0f82c1047e08b7aa5eabfbd#page=4) via the project's [Mapping table](../../../../Mapping/galactic_rotation_phi_test.py). They span 6.58 to 17.58 kpc. The quotient falls to 4.46% of its initial value. The **factor of 22.42** compares these endpoints. Statistical variance would measure spread around a mean.

| Source of the change | Calculation | Fold decrease |
|---|---|---:|
| Radius, holding the circular speed steady | $(17.58/6.58)^3$ | 19.071 |
| Additional effect of the change in speed | $(242.92/224.03)^2$ | 1.176 |
| Combined | Product of both factors | 22.423 |

The same total follows from dividing the pull per metre by 8.39 and increasing the radius by a factor of 2.67. With the first speed held fixed, the quotient would finish at 5.24%. Relative to that reference, the measured quotient finishes 14.95% lower. Taking the reference out at every bin leaves the squared speed relative to the first bin. This exposes the dip at 10.52 kpc and the partial recovery around 13.5 to 15.21 kpc, even though the quotient falls throughout. A constant quotient would require the circular speed to rise to about 1,061 km/s at the outer bin.

The velocity errors in the source table are bootstrap estimates. Treating both endpoint errors as independent and radii as fixed gives a first-order uncertainty of about 0.45 on 22.42. Model assumptions, shared calibrations and possible correlations between bins lie outside that estimate. The plotted trend joins spatial bins, with no observation of a time sequence.

## Do other galaxies follow the same shape?

I wrote down the [doubling comparison](PLAN.md) after the Milky Way work and before loading SPARC for this check. I used the [Lelli, McGaugh and Schombert rotation curves](https://doi.org/10.3847/0004-6256/152/6/157) and [quality criteria](https://astroweb.case.edu/ssm/papers/ApJv836n152.pdf#page=2) with the precise cuts in the plan. The galaxy cuts left 153 of 175 galaxies. In these files 149 had at least one eligible speed reading, for 2,700 retained points. The radial coverage requirement left **117 galaxies** with an [outer pair](outer.csv). The end of a measured curve depends on how far that galaxy was observed. Each galaxy contributes once to each comparison.

| Quantity at the outer point divided by the inner value | Median | Middle half |
|---|---:|---:|
| Radius | 2.000 | 1.981 to 2.045 |
| Circular speed | 1.055 | 0.972 to 1.150 |
| Pull per metre | 0.279 | 0.227 to 0.334 |
| Connection/Scale quotient | 0.139 | 0.113 to 0.169 |

These are spread measures across galaxies. Each column uses separate quantiles, so the medians need not describe one object. At exactly double the radius with steady speed, the last two fractions would be 0.25 and 0.125. With the actual radii, constant speed gave the closest prediction among the three simple models for 107 of 117 galaxies. The point-mass model was closest for four and solid rotation for six. Their respective median absolute log speed errors were 0.085, 0.389 and 0.639. Winning among three alternatives can still leave a substantial miss.

**How close?** 64 of 117 outer speeds came within 10% of that galaxy's preceding speed. Only 15 were within 10% of the previously used Milky Way reference of 236 km/s. The middle half of outer speeds ran from 83.2 to 196 km/s. The data favour a rough local scaling over a shared numerical orbital speed.

**Does the starting position matter?** For 82 galaxies we could make [the preceding comparison](paired_inner.csv) as well. The median fraction of pull per metre remaining went from 0.296 for the inner step to 0.258 for the outer one. The speed was closer to unchanged in the outer step for 49 of 82 galaxies. Both steps share the middle observation. With the wider radius range of 1.6 to 2.4, 133 galaxies gave a median of 0.280 on the outer step, and 65 of 107 favoured the outer step in the paired check.

**Additional comparison chosen after the first results.** For [101 galaxies](similar_span.csv) I could compare endpoints with a radius factor within 10% of the Milky Way's 2.672, taking the nearest observed radius to the outermost radius divided by 2.672. The median fold decrease in the quotient was 16.86, with the middle half from 12.81 to 21.53. Twenty came within 10% of 22.42. Tightening the radius window to 5% left 75 galaxies and a median of 17.36. This sample overlaps the doubling sample. The exact radius factors differ, which itself contributes to the spread.

**What survives.** An approximately level rotation curve automatically gives close to a quarter of $C$ and an eighth of $C/S$ when radius doubles. The remaining variation tells us how much the speed changes. A further ARA prediction would need a way to specify that change independently of the two speeds used to calculate it. This test leaves the proposed larger parent and any common limit open.

## Reproduce

Run `python -B compare.py` here with Python 3.10 or later and the surrounding project. It reads [the two archived SPARC input files](https://zenodo.org/records/16284118) locally, checks their SHA-256 digests, writes the four CSV tables and prints both radius windows. The archive MD5 values match the published files. The catalogue uses whitespace-separated fields for name, inclination and quality. Each curve gives radius, speed and quoted speed error in the first three columns. Ties in nearest radius go to the smaller radius. CSV ratios run from inner to outer as outer divided by inner. To express a fold decrease take the reciprocal. The SPARC tables contain observational uncertainties, and this comparison uses central speeds after quality cuts. It does not estimate the underlying population distribution.
