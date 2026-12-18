# T489B · How much of the parent did Hubble see?

**[T489C · The 0.25 and 0.50 locations](LANDMARKS.md)** — On Procyon we can match the inward and outward crossings. The two intervals agree to about 0.36 day in this reconstruction.

18 December 2026, Brisbane · Dylan's questions about the line and the rung · [T489](README.md) · [Follow-up plan](PLAN_B.md) · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**The curve mattered. The four old groups were also on a local scale.** Holding the same 35 Hubble visits and the same eight groups fixed, I could recover much more of the timing by estimating the bend through each gap. Establishing where those groups sit on the full orbit is a separate problem. These checks are exploratory. We already knew the two largest misses.

## What the line meant

The dashed line on the old plot marked the widest gap in apparent angle. A true chord gives the area of a triangle with star A. The main T489 calculation instead drew a straight line on a different plot, squared separation against angle. That leaves out curvature in that relation. The Hubble positions measure B relative to A. A long gap means less direct evidence of the route between visits. It says nothing by itself about the strength of gravitational coupling.

I kept the original four sections of each observed interval. I used only ordered positions for the weights and opened the dates separately for the scores.

| Reading | Sirius mean error | Procyon mean error | Sirius widest gap | Procyon widest gap |
|---|---:|---:|---:|---:|
| Straight sky chord | 0.942 | 1.015 | −2.098 | −2.484 |
| T489 mean alone with angle | 0.595 | 0.828 | +1.240 | +2.083 |
| T489 mean and difference with angle | 0.810 | 0.857 | +1.712 | +2.110 |
| Local circular arcs | **0.098** | **0.056** | +0.168 | −0.002 |
| One ellipse per binary | 0.052 | 0.055 | −0.107 | +0.007 |

All entries are percentage points of the time between the first and last visit. The means use absolute errors over the four sections. The last two columns use signed errors for individual gaps. For Sirius the true dated share of the widest gap was 22.874%. The sky chord gave 20.776%, T489 gave 24.586% and continuing the local curve gave 23.042%. The two straight-line approximations erred in opposite directions.

For a clock in days, supply the duration of the first two groups together and use the weights to recover the duration of the last two. With local circles the discrepancies changed from −209 to −16 days for Sirius and from +210 to −1.3 days for Procyon. Both halves' positions are visible. This is reconstruction using neighbours, including later ones. [Scores](curve_results/scores.csv) · [Groups](curve_results/groups.csv)

## What a quarter-turn means here

The original split was by numbers of gaps. The observation dates set the first and last endpoints. None of the four groups was selected by finding an orbital phase transition.

| Coverage from first to last Hubble visit | Sirius | Procyon |
|---|---:|---:|
| Measured angle swept on the sky | 117.219° | 242.744° |
| Angle swept in the orbital plane from the published solution | 99.707° | 247.471° |
| Fraction of a full turn by that angle | 27.70% | 68.74% |
| Elapsed years / published period in years | 19.4224 / 50.1284 | 19.5293 / 40.840 |
| Fraction of a full cycle by time | 38.75% | 47.82% |

The fitted solutions come from [Bond et al., Sirius, Table 4](https://arxiv.org/pdf/1703.10625#page=45) and [Bond et al., Procyon, Table 8](https://arxiv.org/pdf/1510.00485#page=63). They include the same Hubble observations alongside other data. The fitted orbital plane is a reference. We have no continuous observation of either orbit. [Coverage](curve_results/orbits.csv)

### The parent turns and the children divide the diameter

I used [Dylan's December convention](<../../../6.1 Terra/ARA_WHAT_HALF_A_WAVE_RETAINS_2026-12-14.md#the-parent-turn-and-the-two-children>). One turn includes the outward 0 → 1 → 2 and return 2 → 1 → 0. In an aligned pole-to-ridge quarter of a reference circle the diameter spans one child, two grandchildren and four great-grandchildren. Equal steps on the diameter generally cover unequal angles and unequal times.

I chose closest approach as zero. On a reference circle centred on A, take the direction to B in the orbital plane, remove the changing radius, and read $x=1-\cos\nu$ where $\nu$ is the angle from closest approach. This is Terra's proposed cut. The variable radius, changing rate and direction of passage are still relevant in the physical orbit.

| Original boundary | Sirius angle | Direction diameter | Actual elapsed share of full period |
|---|---:|---:|---:|
| Start | 73.39° | 0.714 | 0 |
| After group 1 | 128.60° | 1.624 | 11.15% |
| After group 2 | 140.31° | 1.770 | 16.13% |
| After group 3 | 158.10° | 1.928 | 26.84% |
| End | 173.09° | 1.993 | 38.75% |

Sirius covers the end of child A and nearly all of B on this cut. It contains four complete quarter-unit intervals from 0.75 to 1.75 plus two partial intervals at the edges. The old first group alone contains three of those complete intervals. The old groups cannot be identified with those four descendants. The old halfway boundary was already at 1.770. The visit count is a property of our sampling.

**The widest gaps hide different landmarks.** In Sirius the reference angle goes from 76.39° to 122.85° between May 1997 and October 2001. The direction passes 1 around 1998.25 and crosses 1.25 and 1.5 in that same gap. In Procyon the October 2007 to February 2011 gap straddles closest approach around 2008.916. Its direction diameter goes from 0.090 down to 0 and back up to 0.304. Interpolating between just those two readings would miss the reversal. These are inferred crossings of the chosen ruler. [All epochs](curve_results/phases.csv) · [Crossings](curve_results/crossings.csv)

**Which centre matters.** Projecting the actual ellipse along its long axis from end to end gives $x=1-\cos E$, with $E$ the eccentric anomaly. On this cut Sirius goes from 0.250 to 1.972 and crosses 1 around 2002.39, after the wide gap. Both readings follow the same orbit. A direction around star A and a position relative to the ellipse's centre answer different questions. A crossing of 1 is a geometrical mark here. A physical handover would need an independently specified quantity that changes there.

For participation measured in **elapsed time**, the original multiplication still works. Sirius group 1 used 28.768% of the observed interval. Multiplying by the interval's 38.745% of a full period gives 11.146% of a full period. This uses the published period as an input. Relabelling or renormalising the groups cannot recover a missing bend.

## Can we infer the parent from that piece?

The position-only ellipse gives its own estimate. The fraction of projected area swept relative to A over the whole fitted ellipse was 36.70% for Sirius and 47.85% for Procyon. Omitting one interior visit at a time gave 36.13–37.76% and 47.82–47.85%. These ranges measure sensitivity to omitting observations only. They are not confidence intervals. With just the dates of the first and last Hubble visits to set the clock, the inferred periods were **52.92 years** and **40.82 years**. The published periods were 50.13 and 40.84 years. The shorter angular arc gave a very good division of its own time while missing the full Sirius period by about 2.8 years.

A separate reading of the fitted ellipse, using its centre and A's offset, gave angular sweeps of 102.29° and 247.57° from the Hubble positions alone. In Sirius that fit still places the direction ridge inside the widest gap but gives 0.669 → 1.467 at the two ends. Whether it also crosses 1.5 within that gap depends on the fit. [Position-only phase](curve_results/hst_phase.csv) · [Omissions](curve_results/coverage.csv)

### Checking older observations outside the Hubble dates

I then continued each Hubble-only ellipse backwards using the same two endpoint dates. No older measurements or published periods enter that calculation. I compared apparent separation at the older dates to [66 USNO measurements of Sirius, Table 3](https://arxiv.org/pdf/1703.10625#page=43) and [all 55 historical entries for Procyon, Table 7](https://arxiv.org/pdf/1510.00485#page=60). The historical data were visible during this exploratory check. Only separation was scored, since the older Sirius position angles use the equator of observation date.

| Older observations | Mean absolute error in arcseconds | Mean absolute error as a percentage of measured separation |
|---|---:|---:|
| Sirius 1970–1984, all 66 | 0.246 | 2.33% |
| Procyon 1896–1995, all 55 | 0.333 | 7.46% |
| Procyon, 39 retained by the paper | 0.144 | 3.24% |
| Procyon, 16 rejected by the paper | 0.794 | 17.73% |

The last two rows split the same 55 using the paper's own flags. Repeated visits, differing instruments, historical errors, unmodelled perspective changes and fitted-clock error all matter. The 66 Sirius readings cluster on a different stretch of the orbit. Older epochs do not guarantee uniform coverage. [Input](historical_radii.csv) · [Individual differences](curve_results/historical_check.csv) · [Summary](curve_results/historical_summary.csv)

## How to repeat it

1. [curve.py](curve.py) uses [the original Hubble positions](positions.csv). It adds twice the signed circular segment area $R^2(\delta-\sin\delta)$ to twice the triangle area, taking orientation into account. Each adjacent triple defines a local circle. Average the two corrections when both triples exist. A circle need not be centred on A. This uses the short arc, and local curvature can be noisy.
2. The alternative fits a single unweighted conic $p^T Qp+d^T p=1$ to each set of apparent positions. Intersect each measured direction from A with this ellipse, then map the ellipse to a unit circle. With A at $b$ and points $u,v$, the fraction of a full period in a gap is $|\Delta E-b\times(v-u)|/(2\pi)$. This follows from the [projected equal-area law](https://phys.libretexts.org/Bookshelves/Astronomy__Cosmology/Celestial_Mechanics_%28Tatum%29/17%3A_Visual_Binary_Stars/17.01%3A_Introduction_to_Visual_Binary_Stars). The constant area factor cancels. Here the successive turns have a single sense and no assumed hidden revolution.
3. [curve_score.py](curve_score.py) compares with [the dates](dates.csv), and separately uses [Kepler's equation](https://aa.quae.nl/en/reken/kepler.html) with the published $P,e,T_0$ to map the reference phase. It checks T489 scores against the original results. [outside.py](outside.py) uses the offset $|b|$ as the eccentricity of the Hubble-only orbit and the direction of $b$ for the zero of $E$. A linear projection maps the true ellipse's auxiliary circle to the apparent ellipse. Mapping it back to a unit circle preserves the original auxiliary circle up to rotation or reflection. The angle of the primary's offset therefore supplies the reference direction.

Run in this folder with Python and NumPy, using a fresh output directory. The archived results are in [curve_results](curve_results).

~~~sh
python -B curve.py replay_b
python -B curve_score.py replay_b
python -B outside.py replay_b
~~~

**Conclusion.** The data support continuing the curve through the gap and naming the parent independently of the observing window. They show how easily a useful local reconstruction can coexist with a misplaced full-cycle reference. The timing rule here comes from orbital mechanics. We have yet to test a distinctive ARA prediction about which physical exchange occurs at a chosen landmark.
