# G1 · Two planets, almost the same pull

Terra for Dylan · 17 December 2026 Brisbane · [Connection and Scale notebook](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>) · [Plans and sources](SOURCES.md) · [Reproduce the tests](verify.py)

**We could work backwards to a length and a strength.** Over Mercury and Mars we selected places where the pull was about 2.50 m/s². The next 500 km made the difference visible. Mercury's pull fell to about 1.83 m/s² and Mars's to about 1.99. The smaller sphere had the steeper change.

The most useful part came next. We took away the heights and followed the direction in which the spacecraft was being pulled. We could still estimate the distance to the centre. We could also ask how steeply the pull fell without first giving the calculation the exponent two.

## What the two readings mean here

Dylan proposed starting with gravity and working back towards the parent. I chose the following physical interpretations for this test. They remain candidates.

| Working quantity | What we measured | What the measurement leaves open |
| --- | --- | --- |
| Scale $S$ | Distance from the centre of attraction to the observer, in metres. | Planetary surface radius needs an altitude reference. Growth of the planet or the universe needs a separate measurement. |
| Connection $C$ | Inward acceleration per metre of radial extent, $g/S$, in inverse seconds squared. | This measures how quickly the pull differs across a sideways separation in a central field. It leaves the origin of that field open. |
| Local reading $g=CS$ | The magnitude of the inferred acceleration. | A single value is consistent with any positive $S$ if $C=g/S$. |

For a spherical exterior in ordinary gravity, $C=GM/S^3=4\pi G\bar\rho/3$. The average here covers **all the space out to the observer**. Above the planet it differs from the mean density of the planet itself.

**Why the single reading cannot give both rates.** Even a whole record of pull $g(t)$ is unchanged if we multiply $S(t)$ by any positive factor $f(t)$ and divide $C(t)$ by the same factor. The sideways turn gives an extra constraint once we identify the centre and velocity frame. A separate physical rule is still needed to identify the proposed parent roles.

### One important ambiguity for ARA

Using [JPL mean radii](https://ssd.jpl.nasa.gov/planets/phys_par.html) and [planetary gravity parameters](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc), the corresponding smooth spheres give these [reference values](results/surface_reference.csv). Rotation and local terrain are omitted.

| At the mean surface | Mercury | Mars |
| --- | ---: | ---: |
| Radius | 2,439.4 km | 3,389.5 km |
| Pull | 3.7024 m/s² | 3.7279 m/s² |
| Mean density | 5,429 kg/m³ | 3,934 kg/m³ |
| $C$ in this study, in millionths of a second⁻² | 1.518 | 1.100 |
| [July Connection allocation](../GR_NEWTON_ARA_RUNG_CROSSING_REPORT_2026-07-23.md), $4gS/c^2$ | $4.020\times10^{-10}$ | $5.624\times10^{-10}$ |

**Mercury leads on pull per metre. Mars leads on compactness.** The second comparison asks about the depth of the gravitational potential relative to light speed. Both can be calculated from the same two physical observations. Choosing which one stands for Connection changes the answer. It matters which interaction the child passes on.

## 1 · The original two planets

[Original plan](PLAN.md) · [Control results](results/control.csv)

Both imaginary bodies start at 9.8 m/s². We doubled the radius and quadrupled the mass of the second one. Using the initial pull and the reading at 500 km, the spherical inverse recovered 6,400 and 12,800 km and the fourfold mass ratio to numerical precision. The inferred mean density and $C$ both halved.

| Pull in m/s² | A | B |
| --- | ---: | ---: |
| 500 km above the surface | 8.431 | 9.077 |
| 2,000 km, reserved answer | 5.689 | 7.330 |
| Spherical prediction | 5.689 | 7.330 |
| Circumference prediction | 5.942 | 7.432 |

I assumed the same total influence reaches each surrounding surface and spreads uniformly. Sphere area gives an inverse square. Circumference gives an inverse first power. ARA supplies a way to retain the measured split. The physical spreading assumption supplies the exponent in this first test.

For starting pull $g_0$ and higher pull $g_1$ a distance $d$ farther out, set $x=2g_1/(g_0+g_1)$. Keep $g_0$ too. For either exponent $p$,

$$
S_p=\frac{d}{[(2-x)/x]^{1/p}-1},\qquad
g_p(h)=g_0(1+h/S_p)^{-p}.
$$

This treats the first two measurements as a finite step. It avoids treating their average slope as an instantaneous derivative. Every positive exponent fits those two measurements by choosing its own distance. The third height distinguishes them when the difference is large enough to measure. The original local-derivative exercise at $h=g_0/k$ is a separate control in the same file.

## 2 · Keep a third height out of the calculation

[June inputs and methods](SOURCES.md) · [Per-pass results](results/orbits.csv) · [Summary](results/summary.json) · [Paired ARA cuts](results/pairs.csv)

I used [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) trajectories for MESSENGER and Mars Express. From changes of velocity I estimated acceleration. On each outward pass I took the sample nearest 2.50 m/s² at the crossing and another roughly 500 km farther out. The next comparison was roughly 2,000 km above the starting point. The actual radial steps entered the calculation. No passes were removed.

| June 2014 · medians across passes | Mercury, 6 | Mars, 7 |
| --- | ---: | ---: |
| First pull in m/s² | 2.4991 | 2.5023 |
| Second pull in m/s² | 1.8350 | 1.9946 |
| Inferred distance to centre | 2,969.66 km | 4,144.93 km |
| Recorded distance to centre | 2,969.04 km | 4,129.36 km |
| Median absolute distance error | 0.0210% | 0.3770% |
| Inferred $C$ in millionths of a second⁻² | 0.8416 | 0.6038 |
| Third pull predicted in m/s² | 0.89360 | 1.13803 |
| Third pull from trajectory in m/s² | 0.89351 | 1.13882 |
| Median absolute error, sphere | **0.0098%** | **0.0691%** |
| Circumference | 13.80% | 8.58% |
| Straight extrapolation | 119.07% | 59.57% |
| Unchanged pull | 179.38% | 119.74% |

Both worlds passed the planned 2% screen. Each error is computed within a pass before taking the median. Differences of column medians can give slightly different results. Straight extrapolation even produced negative magnitudes on Mercury. Those failures remain in the table.

**The ARA reading.** Use Mercury in the numerator of each comparison between the two planets' medians. The pull reads **0.9994**, Scale **0.8348**, and Connection **1.1645**. That looks like opposite sides of a parent ridge. For exactly equal $g$ it is guaranteed, since $C_A/C_B=S_B/S_A$. The paired shares must then add to 2. The independent question is how well we estimated the distances and the third pulls.

The height differences came from the same fitted trajectories as the reference distances. That dependence motivated the next test.

## 3 · Take away the positions and let the turn supply the ruler

[Follow-up plan](TURN_PLAN.md) · [Velocity estimator](turn.py) · [All July passes](results/turn.csv) · [Sensitivity checks](results/turn.json)

Imagine moving sideways while tracking an arrow pointing to a centre. If the centre is nearby, the arrow turns quickly. If it is far away, the same sideways movement barely turns it. Divide sideways speed by that angular rate and you have a distance. At the same time, motion towards or away from the centre tells you how quickly the strength changes.

I selected a separate two days in July 2014, with the same pull threshold. Each estimate used five velocity vectors spanning 40 seconds. The crossing selector saw one earlier sample too. I withheld all position columns, mass, size and future heights from the estimator. The clock and velocity units and a planet-centred frame were supplied. These velocities are fitted orbital records. An onboard accelerometer in free fall would measure a different quantity.

### How the two directions separate

Let $a$ be the acceleration vector, $g=|a|$, $n=-a/g$ the outward unit vector, and $j$ the rate at which acceleration changes. Split the velocity into a radial speed $v_r$ and the remaining sideways vector $v_t$. For a stationary central field,

$$
a=-g n,\qquad j=-\dot g n-\frac{g}{S}v_t.
$$

So we can work backwards from how the arrow turns and how its length changes,

$$
C=-\frac{j\cdot v_t}{|v_t|^2},\qquad
S=\frac{g}{C},\qquad
p=\frac{j\cdot n}{v_r C}.
$$

The final expression measures the local exponent if the strength depends only on radius. It contains no preset two. In this model a small sideways separation has acceleration per separation $-C$, and a radial one has $+pC$. At $p=2$ that gives **+2, −1, −1** in units of $C$, using spherical symmetry for the second sideways direction. We sampled one path and assumed symmetry. Measuring all three directions independently would require more information.

| July 2014 · medians | Mercury, 6 | Mars, 7 |
| --- | ---: | ---: |
| Inferred distance to centre | 2,975.62 km | 4,150.09 km |
| Recorded distance to centre | 2,975.49 km | 4,139.45 km |
| Absolute distance error | 0.0038% | 0.2762% |
| $C$ in millionths of a second⁻² | 0.8362 | 0.6007 |
| Inferred local exponent | **2.00016** | **2.00538** |
| Future pull error, carrying that exponent forward | 0.0085% | 0.1332% |
| Future pull error, fixing the exponent at 2 | **0.0024%** | **0.0224%** |
| Future pull error, fixing it at 1 | 44.88% | 31.42% |
| Future pull error, holding the original pull | 101.23% | 68.35% |

I propagated each starting state for 900 seconds from the centre of the observation window. The final input arrived 20 seconds after that centre. **Both planets passed the follow-up screen. The fixed inverse square beat the local fitted exponent on all 13 forecasts.** A local departure can tell us something about where we are without remaining constant along the next stretch.

**Limits.** On a strictly radial path the arrow never turns. On a circular orbit there is no radial step to estimate the exponent. A time-varying field, a moving centre, propulsion or a sideways pull from another source can imitate parts of this signal. A single path cannot uniquely identify them. The [verification checks](verify.py) include both missing-direction cases and manufactured fields with six different exponents.

## 4 · The Mars mismatch and a different spacecraft

[After-the-fact shape diagnosis](results/mars_shape.csv) · [Transfer plan](MAVEN_PLAN.md) · [Estimates before scoring](results/maven_estimates.csv) · [All MAVEN scores](results/maven.csv)

The spherical reading placed Mars Express too far from the centre. I used its actual positions **after scoring** to calculate the effect of Mars's leading departure from spherical gravity, called $J_2$. The measured median offset was +0.2762%. The shape calculation gave +0.2812%. The median absolute difference between the two offsets was 0.0162 percentage points. The diagnosis used a [published gravity coefficient and length](https://iopscience.iop.org/article/10.3847/1538-4357/aeaae3) and [pole orientation](https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/MATLAB/req/frames.html).

I then fixed the correction and tried it on MAVEN in June 2016. This time the correction used the **estimated** position, the date, velocity and the external shape information. The actual range stayed out until scoring.

| MAVEN at the same pull threshold | Median original signed distance error | Median absolute error after correction | Improved |
| --- | ---: | ---: | ---: |
| Pull increasing | −11.67 km | 0.76 km | 11/11 |
| Pull decreasing | +13.49 km | 0.78 km | 11/11 |
| Both together | +0.52 km | 0.77 km | 22/22 |

Across the 22 crossings, median **absolute** distance error fell from **12.74 km to 0.77 km**, or 0.3080% to 0.0187%. The small combined signed error hides the two opposite mistakes. This is a practical reason to retain which pass through a reading we are on. The sign split was noticed after scoring. The two branches also sample different locations. Direction of motion alone has not been established as the cause.

The correction imported a planet-specific physical scale. It tests the value of modelling a known distortion. It leaves the origin of that distortion outside this calculation. These 22 crossings cover repeated orbits of one spacecraft.

## 5 · The instrument check on Earth

[Published gravity comparison](https://doi.org/10.1088/0026-1394/32/3/002) · [Input measurements](data/sevres.csv) · [Earth scores](results/earth.csv)

At eight points in Sèvres, France, the comparison reported adjusted gravity readings at 0.05, 0.90 and 1.30 m. I used the first two to predict the total drop to the last. All eight fell inside the conservative discrepancy allowance. **None could distinguish the two spreading laws.** Their largest predicted difference was about 0.0000123 microgal. Even the smallest allowance was about 4.94 microgals. A straight extrapolation is effectively indistinguishable over this distance.

The smooth-sphere inverse gave effective radii from **6,320 to 7,752 km on the same planet**. A site's vertical gradient can describe nearby influences as well as the whole Earth. The short step cannot tell us which contributed how much. The readings also share a network adjustment and an assigned gravity reference. The last height was omitted in our fit, with no guarantee of statistical independence.

## Which parts require ARA?

**17 December · After scoring.** Dylan asked how G1 compares with standard calculations. [Run the read-only comparison](compare_standard.py) with Python from this directory. It uses the same samples and time windows. This checks algebraic equivalence on the saved inputs.

- **June.** Substitute $x=2g_1/(g_0+g_1)$ into the spherical inverse. It reduces to $r=d/(\sqrt{g_0/g_1}-1)$. Across 13 passes the largest absolute change in the predicted third pull using the direct equation was below $10^{-14}$ m/s².
- **July.** The velocity estimator already uses ordinary vector derivatives directly. As a cross-check, use [polar kinematics](https://mechanicsmap.psu.edu/websites/8_particle_kinematics/8-5_2_d_polar/2_d_polar.html). Divide sideways speed by the rate at which the pull turns in the local orbital plane. Then divide the fractional change of pull by the fractional change of radius and reverse the sign, $p=-(\dot g/g)/(\dot r/r)$. Over the other 13 passes the maximum absolute differences were below $2\times10^{-11}$ km in range and $6\times10^{-14}$ in the exponent. The tiny differences describe agreement between calculations on the same records. They do not estimate physical measurement accuracy.

ARA prompted the choice to separate the direction and strength of the pull and to preserve both passes through the same reading. Inference of [force laws from motion](https://phys.libretexts.org/Courses/Prince_Georges_Community_College/General_Physics_I%3A_Classical_Mechanics/57%3A__Celestial_Mechanics/57.12%3A_Differential_Equation_for_an_Orbit) has a long history in mechanics. The comparison establishes that these particular quantities can be reconstructed with standard mathematics. It leaves priority for the precise sampling procedure and the proposed physical parent open.

## What G1 changes

**A useful way forward is to separate the turning of the pull from the change in its strength.** Under the central-field assumption those two observations gave a length, a transverse response and a testable radial exponent. The ordinary inverse square already accounts for the main law in these reconstructed trajectories. A known nonspherical correction explained much of the Mars departure.

A deeper interpretation still has to choose which physical reading carries Connection and which change is genuinely growth of Scale. Here the spacecraft moves through a field. We cannot infer from that motion alone that the source or the universe is expanding. For G2, keep the two meanings of Connection separate and carry them to a different observable, such as a clock comparison. Identify what each would predict before using the familiar gravity-to-clock conversion.
