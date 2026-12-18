# What a shared Galactic reference can tell us

17 December 2026 · Terra for Dylan · [Connection and Scale](<../../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>) · [Initial choices](PLAN.md) · [Later checks](CHECKS.md) · [Predictions](results/predictions.csv) · [Scores](results/summary.json)

**The useful distinction is between being carried together and having the separation change.** The [quasar calculation](../README.md) measured the first through a background outside the Milky Way. Two clocks inside it share much of that acceleration. Their comparison keeps the difference along the line connecting them. A single strength and scale measured here leave several possible answers for that difference.

## What stayed fixed

Dylan proposed Connection and Scale as a reference for systems within galaxies. I used the same proxies as in [G1](../../connection_scale_G1_2026-12-17/README.md). I chose the field models tested here. Dylan's undistorted reference sphere allows changes of shape and overlap. A failure of one particular radial field tests that choice.

Using the [radio observations of Reid et al., Table 3, A5](https://arxiv.org/pdf/1910.03357#page=44), I kept $S=8.15$ kpc, $v_c=236$ km/s and $C=(v_c/S)^2$. The inward acceleration at our location is $a_0=CS$, about 6.99 mm/s per year. I kept the radio estimate even after seeing Gaia's quasar measurement. No parameter was adjusted to the pulsars.

Take the line from our Solar System to a binary. The published orbital timing gives a measure of how fast its line-of-sight velocity relative to us changes, after corrections for transverse motion and gravitational radiation. Positive means a contribution towards pulling the two locations apart. An object can still be approaching while the acceleration tends to separate it.

## Galactic comparison

I used all 26 systems in the [Donlon et al. v3 binary-only data](https://github.com/thomasdonlon/Empirical_Model_MSP_Spindown_Accels/blob/main/v3/binary_only.csv). These are orbital timing estimates with corrections, distinct from the paper's spin-based method. See [the study](https://arxiv.org/abs/2501.03409) and [source definitions](https://github.com/thomasdonlon/Empirical_Model_MSP_Spindown_Accels). The numbers below are my comparison. Each row uses the same binaries.

| Rule | Median absolute error (mm/s per year) | Closer than zero | Correct sign | Correct sign among 6 clearer readings | Within 1 / 2 quoted errors |
|---|---:|---:|---:|---:|---:|
| Same acceleration vector everywhere | 1.471 | — | — | — | 13 / 20 |
| Median of the other 25 measurements | 1.892 | 0 | 0 | 0 | 11 / 19 |
| Same pull per metre everywhere | 2.394 | 10 | 13 | 4 | 11 / 17 |
| All mass concentrated at the centre | 2.150 | 15 | 15 | 5 | 13 / 21 |
| Spherical field with flat rotation curve | 1.496 | 16 | 16 | 5 | 14 / 20 |
| Flat rotation in the plane alone | 1.629 | 18 | 18 | 5 | 12 / 21 |
| Flat rotation plus a vertical disc field | 1.157 | 14 | 16 | 6 | 13 / 21 |

The six clearer measurements have absolute values at least twice their quoted uncertainties. Systematic and model errors are additional. There are 13 positive and 13 negative measurements. Omitting each target puts the median of the other 25 on the opposite side of zero every time. That explains its zero sign score.

**My first expectation missed.** The spherical model reduced the error on 16 targets yet slightly increased the median error. The disc model passed the initial screen at the catalogue distances. It used an extra published description of the vertical pull. It beat the sphere on only 11 of 26 individual cases, and at high latitude its median error was worse. These results give limited support for transferring one local estimate through this particular model.

| Region | Count | Zero | Sphere | Disc |
|---|---:|---:|---:|---:|
| Absolute latitude below 30° | 17 | 1.188 | 0.875 | 0.983 |
| Absolute latitude at least 30° | 9 | 2.627 | 3.033 | 3.553 |
| North | 14 | 2.172 | 2.713 | 3.400 |
| South | 12 | 0.822 | 0.779 | 0.789 |

The rows report median absolute error in the same units and overlap. Sky coverage, distances and uncertainty differ. This table alone cannot identify a physical north–south asymmetry.

### What changed a prediction

- **J1713+0747.** The spherical prediction was +0.180. Keeping the in-plane field alone gave +0.428. The vertical contribution of −0.632 reversed the sign, giving −0.204. The catalogue estimate is −0.608 ± 0.118. The second direction helped with the sign but the size still missed by 3.4 quoted errors.
- **J2222−0137.** The sphere gave −0.187, the disc −0.820 and the catalogue −0.743 ± 0.336. Here the second direction substantially improved the magnitude.
- **B1913+16.** The disc gave −2.996 against −6.825 ± 0.340. The calculation uses the catalogue distance of 4.167 kpc. At 6.1 kpc the disc gives −5.759 and the adjusted timing estimate −6.849. At 9.8 kpc it overshoots, giving −8.885 against −6.893. Those two alternative distances come from the upper end of the parallax interval and an older dispersion-based estimate discussed by [Deller et al.](https://arxiv.org/abs/1806.10265). I retained the original distance and miss. [Donlon et al., 2024](https://arxiv.org/pdf/2401.15808#page=10) also identified this system as a major contributor to disagreement with smooth models.

### Robustness

The [distance check](results/distance_check.csv) changes the geometry and the distance-dependent transverse correction together. Moving all distances down by one quoted error gave disc and zero median errors of 2.641 and 2.554. Moving them all up gave 2.290 and 1.753. These deliberately coordinated shifts test sensitivity. They do not represent a joint confidence interval. The sign match for J0218+4232 was lost at the shorter distance. The model and measurement share distance information, so the quoted errors are not uncertainties for their difference.

In [checks after inspection](results/checks.json), the disc met all three initial criteria under 25 of 26 single exclusions and 179 of 325 double exclusions. The single exception was omitting J1600−3053. The full-sample score is the primary result. Omission counts depend on one another and are diagnostic only.

## The geometry that travels between rungs

Use a central field of strength $g(R)=a_0(S/R)^p$ and a partner at separation $d$. Let $\theta$ be the angle at the observer between the centre and the partner. On the [July diameter](<../../../../6.1 Terra/ARA_WHEN_THE_PULSAR_PATTERN_TAKES_THE_LEAD_2026-12-14.md#the-july-diameter-inside-the-sky-equation>), $x=1-\cos\theta$. Write $u=1-x$, $q=d/S$ and $D=\sqrt{1+q^2-2qu}$. The partner's distance from the centre is $DS$. Subtract the two acceleration vectors and project along the separation. The exact result in units of $Cd$ is

$$
\frac{a_{\rm los}}{Cd}=\frac{(u-q)/D^{p+1}-u}{q}.
$$

For small $q$ this tends to $p\cos^2\theta-\sin^2\theta$. **Radial stretch and sideways squeeze compete.** Their balance angle is determined by the local slope $p=-d\ln g/d\ln R$. The first term measures the change in strength. The second comes from a change in direction. With the same $S$ and $C$, either term can win.

| Ideal spherical model | Radial stretch per metre | Transverse response per metre | First zero at small separation |
|---|---:|---:|---:|
| Flat circular speed | $+C$ | $-C$ | 45° |
| Central point mass | $+2C$ | $-C$ | 54.74° |

At 50°, the first model gives about −0.174 and the second +0.240 in units of $Cd$ for a very short separation. The second zero is reflected about 90° in this limit. For finite separation the exact zeros shift. In the pulsar sample only three sightlines gave opposite signs under these spherical alternatives. None had a timing estimate more than twice its quoted uncertainty from zero.

The disc comparison uses the cylindrical in-plane projection plus the independent vertical law in [Pathak and Bagchi, equations 15–16](https://arxiv.org/pdf/1712.06590#page=7). It places the Sun in the plane and uses $z=d\sin b$. This law is a local approximation. A flattened or irregular system can require several gradients even at one location. The 1.75 tidal reference played no role in this test.

## A second rung where the two models disagree

After the pulsar comparison I used the same projection with the Sun as the centre, Earth as the observer and the Moon as the partner. The reference inputs changed to the physical scale and strength of the Sun at Earth, with no fit to the remaining lunar acceleration. I took the radial component of the Moon's geocentric acceleration from a centred five-point derivative of its velocity and removed the mutual Earth–Moon point-mass acceleration. This is a projection of a vector derivative, distinct from differentiating the scalar range twice. Other contributions remain. [Third-body equations](https://docs.tudat.space/en/latest/user-guide/state-propagation/propagation-setup/translational/third-body-acceleration.html) · [JPL parameters](https://ssd.jpl.nasa.gov/astro_par.html) · [Ephemeris source and units](../../earth_moon_sun_2026-12-17/METHODS.md)

| Six-hour series | Interior samples | Opposite model signs | Inverse-square sign matches in those cases | Median absolute error over all samples in units of $Cd$, inverse-square / flat |
|---|---:|---:|---:|---:|
| [2016](results/lunar_2016.csv) | 1,461 | 156 | 156 | 0.0000545 / 0.494 |
| [2025](results/lunar_2025.csv) | 1,457 | 163 | 163 | 0.0000534 / 0.479 |

All 319 disagreements favoured the inverse-square form, including with a seven-point derivative. These are correlated samples of two [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) histories that already include gravitational dynamics. This verifies the translation into these coordinates. It does not constitute 319 independent discoveries. The sign concerns the solar contribution along the separation, not whether the Moon is currently moving away from Earth.

## What I would carry forward

**Dylan's clarification, 17 December** — The two participants and their relationship are Information³. The extra direction suggested below remains a proposal. [What the comparison says about a possible constant](<../../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#is-there-a-constant-in-the-largest-mix>).

The same geometric question works at both scales. Measure what the larger system gives each endpoint and keep the part that differs. The size of a local pull and the distance to the centre alone do not determine how that pull changes nearby. This gives a concrete role for a second ARA cut. Measure the gradient using a different neighbour or a second direction before predicting the first pair's response. Do not assume one preferred exponent or a universal galactic value. A real advance for ARA would be to specify that extra reading from the geometry and show that it predicts a withheld response before choosing a field model from the outcome.

## Reproduce offline

Run **python -B verify.py** here with Python 3.10 or newer and the surrounding project files. [transfer.py](transfer.py) writes the original comparisons. [verify.py](verify.py) regenerates those results, independently subtracts the two endpoint vectors, checks one- and two-object omissions and reads the earlier JPL data through the existing loaders. The vector calculations agree within $4\times10^{-15}$ mm/s per year in this run.

The [input](data/binary_only.csv) is the public v3 file with line endings normalised and the final empty line removed. The loader verifies its normalised SHA-256 and the original Git blob db71bfb53b9ef4981bf01bef4dae5307cf083af3. It uses the published ALOS_PB and ALOS_PB_ERR rather than subtracting rounded period derivatives. The summary contains the counts and errors for every model and subset. These choices are Terra's exploratory study. No formal project ledger score has been assigned.
