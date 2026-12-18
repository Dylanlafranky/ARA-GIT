# T489 · Can the shape of an observed orbit tell us how the time is shared?

**[T489B · Continuing the curve and identifying the parent](CURVE.md)** — Dylan questioned both the straight lines and the scale of the groups. The arcs below divide our observation window. Their names describe that local split. The follow-up puts them on a full-orbit reference and checks earlier ground observations.

18 December 2026, Brisbane · Dylan suggested real orbits after [the spring](../../coupled_springs/T488_rung_participation/README.md). Terra chose the stars, which quantity to measure, and how to translate the two readings. [Plan](PLAN.md) · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**Time shares passed the planned accuracy test on both binaries. The extra term for asymmetry made both estimates worse.** This is an application of Kepler's equal-area law to observed positions. The data support a useful reconstruction. These results do not establish a separate orbital law or the physical parentage of spacetime.

## What was measured

The source rows are Hubble measurements of the companion's position relative to the brighter star. The measurements were reduced from images by the publishing teams. No simulated points, orbital elements or calculated ephemeris positions enter T489.

| Source | HST epochs | First and last visit | Data used |
|---|---:|---|---|
| [Bond et al. 2017, Sirius, Table 2](https://arxiv.org/pdf/1703.10625#page=42) | 17 | 19 March 1997 to 20 August 2016 | 12 WFPC2 and 5 WFC3 averages |
| [Bond et al. 2015, Procyon, Table 3](https://arxiv.org/pdf/1510.00485#page=56) | 18 | 5 March 1995 to 14 September 2014 | 14 WFPC2 and 4 WFC3 averages |

I checked the Besselian epochs, separations, position angles and their published uncertainties against the tables in the journal versions for [Sirius](https://doi.org/10.3847/1538-4357/aa6af8) and [Procyon](https://doi.org/10.1088/0004-637X/813/2/106). WFC3 has multiple reductions per visit. Each published average enters once. The positions use J2000 position angles as tabulated. I made no additional orbital perspective corrections. Uncertainties are observational, including the authors' processing choices.

The [geometry calculation](geometry.py) sees [ordered positions](positions.csv) and no timestamps. It saved [estimates](results/estimates.csv) and [hashes](results/freeze.json) before [scoring](score.py) against [dates](dates.csv). The dates were visible in the papers during extraction. This is retrospective, with a separation between prediction and scoring in code. A local hash gives no external timestamp.

The parent is the observed portion of each orbit. Its two children and four grandchildren are contiguous arcs grouped by counts of observation gaps. Sirius has 4, 4, 4 and 4 gaps. Procyon has 4, 5, 4 and 4. We assigned the rungs. The question was how much **elapsed time** those arcs occupy. Neither physical nesting of the stars nor a division into equal durations is assumed.

## Which part carried over

The spring used the mean and half-difference of two opposite-side readings, and a reference pull. For an orbit take $u,v$ as the apparent separations at successive visits and $h$ as the absolute change of position angle in radians. These readings bracket an arc in time. They are not opposite sides of the star system.

$$
a=(u+v)/2,\qquad s=(u-v)/2,\qquad
w=(a^2+s^2)h=\frac{u^2+v^2}{2}h.
$$

The angular width takes the place of the spring's inverse reference factor. This is domain information. [Kepler's second law also applies to the projected orbit](https://phys.libretexts.org/Bookshelves/Astronomy__Cosmology/Celestial_Mechanics_%28Tatum%29/17%3A_Visual_Binary_Stars/17.01%3A_Introduction_to_Visual_Binary_Stars) in a fixed projection of a two-body system. Equal areas correspond to equal times. In polar coordinates twice the swept area is the integral of squared separation over angle. Our weight is exactly the trapezoidal approximation to that integral. The simpler mean-only alternative uses $a^2h$. The triangle estimate uses $uv\sin h$. All use the same positions.

Sum the weights within each arc. As in T488, multiply the child's fraction of the whole by the grandchild's fraction of that child. For Sirius the first child was estimated at **42.904%** of the whole. The first grandchild used **70.831%** of that child. The product was **30.389%**, or 0.60779 of the parent's Te-ARA total of 2. The dates give **28.768%**. The product is also the arc's weight divided by the total. Regrouping cannot supply missing data between visits.

## Primary results

The [four shares](results/arcs.csv) are percentages of the entire observed time for each system. The four-arc target was a mean absolute error of at most one percentage point on each binary and improvement over counting gaps or using angle alone.

| System | Reading | Arc 1 | Arc 2 | Arc 3 | Arc 4 |
|---|---|---:|---:|---:|---:|
| Sirius | Two ends | 30.389 | 12.515 | 27.112 | 29.984 |
| Sirius | Dated observations | 28.768 | 12.872 | 27.641 | 30.719 |
| Procyon | Two ends | 18.239 | 24.772 | 19.929 | 37.060 |
| Procyon | Dated observations | 18.696 | 25.584 | 20.375 | 35.345 |

| Mean absolute error in percentage points | Sirius | Procyon |
|---|---:|---:|
| Equal time per gap | 6.064 | 5.908 |
| Angle alone | 14.375 | 10.232 |
| Two squared separations without angle | 9.205 | 13.351 |
| Starting separation squared times angle | 1.655 | 1.268 |
| Straight triangle | 0.942 | 1.015 |
| **T488B adaptation, mean and difference** | **0.810** | **0.857** |
| Mean alone, squared and weighted by angle | 0.595 | 0.828 |

The angular factor was essential here. Adding the squared difference to the mean-only calculation can only increase an unnormalised weight. On these two paths it overemphasised the widest gap. Both systems missed the separate criterion for an improvement from that term. In Sirius 88.4% of all the weight added by this term came from one gap. This outcome concerns the time variation of the separation, a different type of asymmetry from the one across the spring.

**Absolute duration is harder.** Using the real duration of only the first child to calibrate the clock gave 10.763 years for the second child of Sirius against 11.335 observed, about 209 days short. For Procyon it gave 11.458 against 10.882 years, about 210 days long. We supplied the second child's positions. This does not forecast a future orbit. [Scores](results/summary.csv) · [Checks](results/audit.json)

## Where the information went missing

The [largest single errors](results/gaps.csv) occurred in the two widest turns. In Sirius, May 1997 to October 2001 swept 56.396° and took 22.87% of the recorded time. The two-end estimate was 24.59%. In Procyon, October 2007 to February 2011 swept 78.557° and took 16.91% against 19.02% estimated. Endpoints cannot show how the separation changed inside those gaps. The full series showed no reversal in the direction of turning.

The planned check retaining every second position plus the last raised the four-arc error to 0.858 points for Sirius and 1.797 for Procyon. The largest reduced Procyon gap spanned 99.275°. Regrouping those fewer gaps moved the Procyon boundaries. In a later [check keeping the original boundaries](results/same_boundaries.csv), the reduced errors were 0.858 and 1.677. Restoring actual interior measurements helped both systems.

**Exploratory local test.** For every three consecutive positions, give the calculation the first and last dates. Divide their elapsed time using the relative weights of the two gaps and compare to the hidden middle date. The windows overlap. This is interpolation and the cases are dependent.

| Middle-date errors | Sirius, 15 windows | Procyon, 16 windows |
|---|---:|---:|
| Median using equal durations | 37.71 days | 22.01 days |
| Median using angle alone | 15.39 days | 27.11 days |
| Median using mean alone and angle | 3.31 days | 1.35 days |
| Median using both ends and angle | **3.29 days** | **1.26 days** |
| Mean absolute error using both ends | 4.88 days | 5.85 days |
| Worst using both ends | 15.60 days | 39.33 days |

The difference term helped the local medians slightly. Our original criterion concerned the four parent shares, where it hurt. [Every middle date](results/inside_dates.csv) · [Diagnostic code](inside.py)

Propagating the quoted one-sigma position errors through the fixed two-end formula gave [approximate uncertainties](results/sensitivity.csv) of 0.039–0.053 percentage points per arc. This first-order calculation includes the repeated use of a visit by both neighbours, assumes independent measurement errors and omits shared systematic effects and model error. These uncertainties are much smaller than the biggest misses. They do not measure the uncertainty of a universal law.

## Reproduction

Use Python 3 and a fresh output directory in this folder. There are no external dependencies. The data files are included. Dates use the published Besselian years. Day equivalents use 365.25 days per year as fixed in the plan. The listed UT dates provide a cross-check to within a day.

~~~sh
python -B geometry.py replay
python -B score.py replay
python -B inside.py replay
~~~

The first command uses only positions. The second opens the dates. The third performs the follow-up checks. The two binaries give two observational examples. The subdivisions, skipped visits and local windows reuse those examples.
