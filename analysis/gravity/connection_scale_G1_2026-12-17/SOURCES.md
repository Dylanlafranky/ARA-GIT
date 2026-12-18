# G1 · Sources and how to repeat the calculations

[Findings](README.md) · 17 December 2026 Brisbane · All calculations run locally using Python's standard library.

## Reproduction

From this folder run the following command with Python 3.10 or later. The recorded run used Python 3.14.2.

~~~sh
python -B verify.py
~~~

[verify.py](verify.py) recomputes the study into the results folder. It checks the saved table hashes, dates, controls, original score counts, calculations and numerical comparisons. The raw inputs are read-only during the replay. All plans are local records of choices. They have no external timestamp.

| Order | Choices recorded | Program | Outputs |
| --- | --- | --- | --- |
| First | [G1 plan](PLAN.md), written before requesting June vectors or opening the Earth table values. The general trend was described in the article and known. | [run.py](run.py) | [Control](results/control.csv), [surface reconstructions](results/surface_reference.csv), [paired cuts](results/pairs.csv), [orbits](results/orbits.csv), [Earth](results/earth.csv), [summary](results/summary.json) |
| Second | [Velocity plan](TURN_PLAN.md), added after June and before fetching July. | [turn.py](turn.py) | [Velocity estimates and scores](results/turn.csv), [summary](results/turn.json) |
| Diagnostic | Chosen after the July mismatch, uses actual positions. | [shape.py](shape.py) | [Mars Express shape comparison](results/mars_shape.csv) |
| Transfer | [MAVEN plan](MAVEN_PLAN.md), after diagnosis and before acquiring MAVEN. | [maven.py](maven.py) | [Estimates](results/maven_estimates.csv), [scores](results/maven.csv), [summary](results/maven.json) |

## Trajectories

The [Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html) supplied geometric states relative to each planet centre, in nonrotating ICRF axes, with no light-time or aberration adjustment. Time is TDB. Each request covers 48 hours in 17,280 equal intervals, leaving 17,281 states 10 seconds apart. The headers document the source kernels. See the [Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html). Timestamps in the study are astronomical coordinate time, separate from the dates of the notebook entries.

| Trajectory | First day | Query, header and SHA-256 | Saved state table |
| --- | --- | --- | --- |
| MESSENGER −236 relative to Mercury 199 | 1 June 2014 | [Metadata](data/Mercury.json) | [CSV.gz](data/Mercury.csv.gz) |
| Mars Express −41 relative to Mars 499 | 1 June 2014 | [Metadata](data/Mars.json) | [CSV.gz](data/Mars.csv.gz) |
| MESSENGER −236 relative to Mercury 199 | 1 July 2014 | [Metadata](data/july/Mercury.json) | [CSV.gz](data/july/Mercury.csv.gz) |
| Mars Express −41 relative to Mars 499 | 1 July 2014 | [Metadata](data/july/Mars.json) | [CSV.gz](data/july/Mars.csv.gz) |
| MAVEN −202 relative to Mars 499 | 1 June 2016 | [Metadata](data/maven/Mars.json) | [CSV.gz](data/maven/Mars.csv.gz) |

The numerical columns retain the delivered digits. The SHA-256 refers to the uncompressed CSV including its heading. [fetch.py](fetch.py) is optional. In a separate copy run it without arguments for June, with july for July and with maven for MAVEN. The public service can update orbit solutions. The script refuses to replace differing vector files.

These trajectories already incorporate dynamical assumptions. Nearby samples share the same fitted orbital histories. Holding out positions or later samples in the calculation tests how much one can recover from the retained information. It supplies no independent force measurements and no test of the gravity law against raw radio tracking. Treat the pass totals as coverage.

**Numerical checks.** The main derivative uses five centred samples of velocity. June's three-point replay gave median third-pull errors of 0.0128% and 0.0674% for Mercury and Mars respectively. The July five-point derivative repeated with 20 s spacing gave median exponents of 2.000160 and 2.005380. Halving the integration step from 2 to 1 s changed any predicted pull by less than $10^{-9}$ m/s². The turn solver checks the supplied clock and velocity geometry. It flags nearly radial or nearly circular degeneracies. Dates and mission choices were made by Terra.

## Reference planets and gravity

[Table](data/planets.csv) uses JPL [mean radii](https://ssd.jpl.nasa.gov/planets/phys_par.html) and [DE440 NAIF gravitational parameters](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc), bodies 199, 499 and 399. Mars uses the planet's value, excluding its moons. [JPL constants](https://ssd.jpl.nasa.gov/astro_par.html) give $G=6.67430\times10^{-11}$ in SI and $c=299792458$ m/s. No planetary mass or radius is supplied to the June inverse or July velocity-only estimate. Planet identity is used to select the frame and compare results. Reference values for the smooth spherical surface can differ from equatorial or effective surface gravity.

[June formulas](PLAN.md) · [July velocity derivation](TURN_PLAN.md) · [ARA's two-part normalization](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L645) · [July compactness work](../GR_NEWTON_ARA_RUNG_CROSSING_REPORT_2026-07-23.md).

## Mars distortion

I used $J_2=0.0019566$ and a gravity-field reference radius of 3,396.0 km from [the Mars gravity model table and discussion of Eq. 49](https://iopscience.iop.org/article/10.3847/1538-4357/aeaae3). The [NAIF frame example](https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/MATLAB/req/frames.html) supplies the linear pole approximation in degrees, with $T$ in Julian centuries from J2000. The approximate pole is $(317.68143-0.1061T,\ 52.88650-0.0609T)$ in right ascension and declination. This simplified axis and a single gravity term cannot reproduce the entire Mars field.

[The standard quadrupole acceleration](https://docs.poliastro.space/en/stable/autoapi/poliastro/core/perturbations/index.html#poliastro.core.perturbations.J2_perturbation) can be written using radial unit vector $n$, pole $z$ and $u=n\cdot z$ as

$$
a(r)=\frac{\mu}{r^2}\left[-n+\frac32J_2(R_{\rm ref}/r)^2((5u^2-1)n-2uz)\right].
$$

For the instantaneous derivative take the difference along the velocity over ±0.01 s of displacement, then repeat at half spacing. The July diagnostic checks this and the zero-quadrupole limit. MAVEN uses only the recovered position to predict the error. Multiplying both acceleration and its derivative by the same constant leaves their inferred distance and exponent invariant. This was checked with a factor of two. The dimensioned quadrupole and the pole remain external inputs.

## Gravimeter records

[ICAG 1994, Metrologia 32, 145–152](https://doi.org/10.1088/0026-1394/32/3/002) · [Tables 1 and 3, IRD copy](https://horizon.documentation.ird.fr/exl-doc/pleins_textes/pleins_textes_5/TAP/010025389.pdf) · [Alternate table transcription](https://www.academia.edu/18634916/Microgravimetric_measurements_at_the_1994_International_Comparison_of_Absolute_Gravimeters) · [Numerical subset](data/sevres.csv).

All eight sites with the three heights are included. The original PDF host blocked a fresh local copy. I checked the indexed table text against the alternate transcription, including the ambiguous 1.52 microgal uncertainties at 9800 and 949600. The script also checks the two drops against the printed gradients, allowing for rounding. A2 is the assigned datum. Its zero uncertainty reflects that choice. The final two sites used one adjusted instrument. A microgal is $10^{-8}$ m/s².

Gravity differences at 0.90 and 1.30 m relative to 0.05 m are the observations used here. The relative measurements share adjustments, reference and height reductions. The apparent radii use the assigned absolute level. The third-height drop is withheld from our inverse but appears in the published network. Direct numerical scoring uses the reported drops to preserve the small differences.

For the discrepancy allowance let $D$ be the first drop and $q=1.25/0.85$. The first-order sensitivities of the predicted drop to $D$ and $g_0$ are bounded in magnitude by $q$ and $qD/g_0$ respectively. Use twice the sum of the quoted final-drop uncertainty, $q$ times the first-drop uncertainty and $qD/g_0$ times the base uncertainty. This deliberately avoids assuming zero correlation. It is a screening allowance on reported numerical errors only. It does not quantify uncertainty due to local masses, the building, ordinary rotation, imperfect vertical alignment or the physical model.
