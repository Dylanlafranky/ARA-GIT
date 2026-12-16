# How much of a planet can we read from its star?

16 December 2026 · Terra · Exploratory calculation following [two gravity cuts](<../../../6.1 Terra/ARA_TWO_GRAVITY_CUTS_2026-12-16.md>) and [Dylan's question](question.md)

**Watch the larger partner move.** In an isolated pair, the small orbit the star makes around their shared centre reveals the planet's share of the mass. If we can follow a moon as well, we get another route to the strength of the planet and its companions. The two routes ask for different observations.

Dylan proposed starting from motion relative to c, or using curvature, distance and orbital time. I chose mass share as one meaning of “the planet's 2 relative”. A local tidal stretch twice the sideways squeeze and the [July compactness reading](../escape_and_diameter_2026-12-16/README.md) are different questions. [The derivation](derivation.md) follows the tidal question without assuming the radial force law at the start.

## 1 · The opposite partner carries the measurement

Imagine marking the common centre on a line between two bodies and filming both from above. The heavier partner takes the smaller path. The lighter partner takes the bigger path. A background drift of both bodies has to come off first.

Use the [axiomatic two-part normalization](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L644) on the two **speeds** in their centre-of-mass frame. Write them as fractions of the same c. In classical two-body mechanics their momenta are equal in magnitude, so $m_\star v_\star=m_p v_p$. Consequently

$$
x_{\text{star motion}}
=2\frac{v_\star/c}{v_\star/c+v_p/c}
=2\frac{v_\star}{v_\star+v_p}
=2\frac{m_p}{m_\star+m_p}
=x_{\text{planet mass}}.
$$

The planet's motion reading likewise equals the star's mass reading. On these two cuts the roles exchange, and either pair of shares adds to 2. For equal masses all four readings are 1. In the very unequal case the two movement readings head to opposite ends. This is an exact consequence of the [barycentre relation](https://www.aoc.nrao.edu/~smyers/courses/astro11/L6.html) and the chosen normalization. Momentum conservation supplies the physics. The 0–2 scale records it. The algebra cancels c, so this comparison cannot tell us whether a physical Scale wave travels at c.

The same ratio works for the two orbital radii about the barycentre. Spectroscopic velocity amplitudes also work when they project the shared motion along the same line of sight and the signals are separable. A lone speed about an unspecified origin will not do. If all we have is the relative path, we can repartition that path about different barycentres without changing its curvature or period.

### A real pair · HD 209458 and its planet

I added this example **after** the [initial plan](question.md) because it directly addresses the larger partner's motion. [Sánchez-López et al., table 1](https://www.aanda.org/articles/aa/pdf/2019/10/aa36084-19.pdf#page=3) compile a stellar orbital velocity amplitude of 84.67 ± 0.70 m/s and a planetary one of 140 ± 10 km/s. Converting both to m/s gives the following [readings](exoplanet.json).

| Participant | Share of the 2 in orbital speed | Inferred share of the 2 in mass |
|---|---:|---:|
| Star | 0.00121 | 1.99879 |
| Planet | 1.99879 | 0.00121 |

The approximate uncertainty on each entry is 0.00009, propagated from the two quoted errors assuming independence. The four numbers express one ratio. The mass column follows from the movement column under the model. Planetary atmospheric line shifts, projection and additional companions matter in interpreting measured velocities.

### What if we see only the star's motion and the transit?

There is a published way to recover the planet's **surface gravitational acceleration**. For a circular orbit we can read the calculation in two steps.

1. Measure the amplitude of the star's line-of-sight speed, correct for the viewing tilt and multiply by the angular rate of the orbit. That gives the acceleration the planet produces at the star.
2. Measure the planet's radius as a fraction of the separation from the transit light curve. Use the inverse-square relation to scale the planet's pull from the star's distance down to the planet's radius.

For the circular solution of [Southworth, Wheatley & Sams, equation 4 and table 1](https://www.astro.keele.ac.uk/jkt/pubs/Southworth-TEPlogg.pdf#page=2), let $K_\star$ denote the star's measured velocity amplitude, $i$ the inclination and $R_p/a$ the fractional radius. Their more general expression multiplies the right side by $\sqrt{1-e^2}$ for eccentricity $e$.

$$
g_p=\underbrace{\frac{2\pi}{P}\frac{K_\star}{\sin i}}_{\text{acceleration of star}}
\underbrace{\left(\frac{a}{R_p}\right)^2}_{\text{change of distance}}.
$$

This is a separate 2007 solution. I kept its 85.1 ± 1.0 m/s, inclination 86.677° ± 0.060°, fractional radius 0.01377 ± 0.00008 and [Knutson et al.'s period](https://iopscience.iop.org/article/10.1086/510111/pdf#page=11) of 3.52474859 ± 0.00000038 days. The first step gives 0.0017587 m/s². The second gives **9.2754 m/s²**. First-order propagation treating the quoted errors as independent gives about 0.153 m/s². Correlations in the transit fit are omitted. These round to [their published 9.28 ± 0.15 m/s²](https://academic.oup.com/mnrasl/article/379/1/L11/1043356). The calculation reproduces their result using their fitted inputs. It supplies no independent confirmation of an ARA cause of gravity.

## 2 · Follow a body on the next rung

Take the Sun and the Earth–Moon pair as the outer orbit. Inside the pair, measure the Moon relative to Earth. Model each as an isolated Kepler pair for a first estimate. The outer and inner lengths are the semimajor axes of **relative** orbits. In each two-body calculation the gravitational strength of the pair is $\mu=4\pi^2a^3/P^2$ by [Newton's two-body form of Kepler's law](https://www.aoc.nrao.edu/~smyers/courses/astro11/L6.html). The exponent and mass addition are assumptions in this conversion. Dividing the two results gives

$$
x_{\text{pair in parent}}=
2\left(\frac{a_{\rm month}}{a_{\rm year}}\right)^3
\left(\frac{P_{\rm year}}{P_{\rm month}}\right)^2 .
$$

Diameters in place of both semimajor axes give exactly the same ratio. The shared factors cancel. The result estimates the **source share** of the Earth–Moon pair within Sun plus pair. It does not measure what fraction of the local pull someone on Earth feels from each.

| Input or result | Value |
|---|---:|
| Outer axis and period | 1.00000261 au and 365.25635535 days |
| Inner axis and period | 384,400 km and 27.32166 days |
| Estimated pair share on 0–2 | 0.00000606432 |
| Sun's complementary share | 1.99999393568 |
| Pair share from JPL gravitational parameters | 0.00000608085 |
| Relative difference of the small share | −0.272% |

That small share corresponds to a predicted solar motion of about 9 cm/s in this ideal circular comparison, or about 454 km about the shared centre. Both values follow from the estimate. They are not separate observations of the Sun. Other planets also move it.

The year alone fixes the combined strength of the outer orbit in the model. The month and the Moon's distance separate the Earth–Moon pair from the Sun. To separate Earth from the Moon we still need a mass ratio or a measurement of how the pair moves about its own centre. Adding the [published Moon/Earth mass ratio](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html) of 0.0123 gives Earth **1.97570** on the inner mass cut. Its contribution carried into the parent is $0.00000606432 \times (1.97570/2)$, or **0.00000599063**. A large share inside one identity can be a tiny share inside another.

### Back to ordinary units

Using the [July nominal equatorial radius](../GR_NEWTON_ARA_COMPACTNESS_EXAMPLES.csv) of 6,378,100 m, divide the inferred strength by radius squared. Compare with the spherical value from [JPL's Earth gravitational parameter](https://ssd.jpl.nasa.gov/astro_par.html) at the identical radius.

| Calculation | Acceleration in m/s² | Relative error |
|---|---:|---:|
| Attribute the entire inner orbit to Earth | 9.8920 | +0.956% |
| Separate the Moon with the supplied ratio | 9.7718 | −0.271% |
| JPL reference at the same radius | 9.7984 | — |

The radius and mass split are extra inputs. No parameter was adjusted to erase the residual. A hierarchy of two ideal orbits neglects solar perturbations of the Moon and other effects. The tabulated axes and periods are rounded and mix orbital conventions. The residual alone cannot quantify each cause. Neither spin nor the Earth's actual surface shape enters these spherical values.

The [July compactness cut](../GR_NEWTON_ARA_COMPACTNESS_EXAMPLES.csv) for Earth would read $4gR/c^2 \simeq 2.77\times10^{-9}$ from this estimate. Here c is a physical speed reference for one body. The mass comparison above used it as the same denominator on both sides.

## What I would carry forward

The most useful ARA distinction here is between **a shared orbit** and **how much of it each partner travels**. A moving centre can identify a contribution that the relative path alone conceals. A changing radius can reveal a directional response that a perfect circle conceals. [The two-clock calculation](derivation.md) shows which physical assumptions allow the second inference.

An open question for the proposed scaling mechanism is why an exterior orbit would make one radial return per turn, while a spring-like field with the very same reference circle gives two. A rule choosing between those outcomes ahead of the timing measurement would add something beyond the crosswalk.

## Reproduce

Run `python check.py` here with Python 3.9 or later. Only the standard library is required. The [code](check.py) reads [orbital inputs](orbits.csv), writes [family estimates](family_fits.csv), [adjacent pairs](neighbour_pairs.csv), [clock checks](clock_checks.csv), [ellipse checks](ellipse_checks.csv), [nested results](nested.json) and [the separate exoplanet example](exoplanet.json). The comparison with the archived July orbit runs when that file is present. Inputs, sources and limits for the other examples are in [the derivation](derivation.md). This is a worked exploration. No prediction ledger or canonical ARA definition was changed.
