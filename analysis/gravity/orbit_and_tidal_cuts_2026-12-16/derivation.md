# Recovering the three tidal directions from motion

16 December 2026 · [Back to the two partners](README.md) · [The original question and comparison plan](question.md)

**A circular orbit fixes the inward acceleration at its radius. How that acceleration changes between neighbouring radii is the missing piece.** A slightly varying orbit supplies another clock. This can recover the relative stretch and squeeze without assuming an inverse-square force at the start.

## What we learn before we know the force law

Use classical motion about a fixed centre. Assume the acceleration always points inward with smooth, time-independent magnitude $g(r)>0$ depending only on distance, and that the reference circle is stable. Follow a small freely falling cloud in axes that are instantaneously radial and transverse, with no frame rotation. Compare points initially at rest relative to one another. A common acceleration drops out.

For a radius $r$, period $T_\phi$, speed $v$ and angular frequency $\Omega$, the circular path fixes

$$
v=2\pi r/T_\phi,\qquad g=v^2/r,\qquad
K=g/r=\Omega^2=(c/r)^2(v/c)^2 .
$$

This form makes the role of c clear. A number such as the Earth's circular-equivalent orbital speed divided by c, about 0.00009935, compares speeds. Length or time information is needed to turn it into relative acceleration per metre. Changing the common speed reference would give the same K. Away from a circle, $v^2/\rho$ gives the **normal** acceleration using the path's local radius of curvature $\rho$. That radius generally differs from distance to the star. The mean period alone gives no instantaneous speed on a general curve.

- **Sideways.** Shift a particle a small distance $s$ across the radius. Its inward arrow turns by about $s/r$ radians. The arrow's length stays the same to first order. The new sideways component points back by $gs/r$. Both sideways directions therefore give $-K$ per unit gap.
- **Radial.** Shift a particle directly out by $s$. Its arrow points the same way. The difference in acceleration along the outward axis is $-g'(r)s$. This time the answer depends on whether the inward pull is stronger or weaker farther out.

Write $p=-d\ln g/d\ln r$. The three coefficients in units of $K$ are then **$(p,-1,-1)$**. The sign records the initial acceleration of a separation. The question is what supplies p. These are physical differences in free fall, distinct from the effective forces in a co-rotating frame.

## Two clocks in one orbit

I separated the motion into progress around the centre and progress from near to far and back. In a perfect circle the latter clock has no visible tick. Apply a small radial disturbance. Let $T_r$ be the time from one closest approach to the next and $\kappa=2\pi/T_r$. Let $T_\phi$ be the mean time for a full turn relative to fixed directions. A near-to-far trip is half of the radial cycle.

The acceleration is central, so specific angular momentum $h=r^2\dot\phi$ stays constant. The radial motion obeys

$$
\ddot r=h^2/r^3-g(r).
$$

At the reference circle $r_0$, the two terms cancel. Write $r=r_0+\delta r$ and keep first-order changes. The derivative of the first term is $-3 h^2/r_0^4=-3\Omega^2$. The other term gives $-g'(r_0)=p\Omega^2$. Thus

$$
\delta\ddot r=-(3-p)\Omega^2\delta r,\quad
\kappa^2=(3-p)\Omega^2,\quad
\boxed{p=3-\left(\frac{T_\phi}{T_r}\right)^2}.
$$

This is the [standard epicycle calculation](https://galaxiesbook.org/chapters/II-03.-Orbits-in-Disks_3-Close-to-circular-orbits%3A-the-epicycle-approximation.html) read backwards under spherical symmetry. For these assumptions stability requires $p<3$. The 3 in the timing equation comes from the derivative at fixed angular momentum. It is distinct from the three spatial directions of the cloud.

**One radial return in one turn supplies the missing 2.** Then the three coefficients are $+2,-1,-1$, as in [the usual exterior tidal field](https://sites.science.oregonstate.edu/physics/coursewikis/GGR/book/ggr/tidal.html). Equality of the clocks is additional dynamical information. Finding it locally determines a local slope. Finding it throughout a connected interval lets us integrate the slope to $g\propto 1/r^2$ there.

In the [May calculation](../../../Mapping/galactic_rotation_phi_test.py#L28) the same geometry ran the other way. A circular speed slope $\beta=d\ln v/d\ln r$ gave $\kappa/\Omega=\sqrt{2(1+\beta)}$. Since $g=v^2/r$, $p=1-2\beta$. That earlier work gives a precedent for this choice of clocks. Inferring the out-of-plane response of a flattened galaxy would require further information. No galaxy fit enters this exercise.

### What a perfect circle hides

In each invented field below the same unit circle has unit speed and period $2\pi$. I used a radial displacement of 0.0001 and the same angular momentum, integrated the radial and angular equations with fourth-order Runge–Kutta, then measured the angle between successive maximum radii. Each full $360^\circ$ divided by that angle counts radial returns per turn. The code recovers p from this count.

| Input acceleration magnitude | Angle per radial return | Returns per turn | Recovered radial coefficient |
|---|---:|---:|---:|
| $r$ · ideal central spring | 180° | 2 | −1 |
| $1/r$ · constant circular speed | 254.56° | 1.4142 | +1 |
| $1/r^2$ · inverse square | 360° | 1 | +2 |

The [two step sizes](clock_checks.csv) agree to better than one part in a million in absolute p. This checks the inversion on known models. In the accompanying illustration the difference is magnified using exact example ellipses with the same period and the same minimum and maximum distances, 0.74 and 1.26. With angle $u=2\pi t/T$, the focus ellipse uses $(\cos E-0.26,\sqrt{1-0.26^2}\sin E)$ with $E-0.26\sin E=u$. The centred spring ellipse uses $(0.74\cos u,1.26\sin u)$. Both examples have the indicated exact return counts. The local timing equation need not hold at large amplitude for other fields.

### Real clocks can disagree

The Moon takes [27.32166 days relative to the stars and 27.55455 days on average from perigee to perigee](https://eclipse.gsfc.nasa.gov/SEhelp/moonorbit.html). Putting these into the simplified timing formula gives **2.01683**. The Sun perturbs the orbit and the direction of closest approach advances. This number is an apparent slope if we force a single central model onto the timings. It is not a measurement that Earth's exterior force exponent differs from 2. The year and month in the [nested calculation](README.md) are two different orbits, whereas these two months describe one orbit.

## An alternative through the actual curvature

Use the [focus ellipse and equal-area timing](https://science.nasa.gov/solar-system/orbits-and-keplers-laws/) as empirical inputs. At the near and far tips the curve has identical radius of curvature, $b^2/a$, with $a,b$ the semiaxes. Velocity is perpendicular to the radial line there. Equal areas per time give $r_{\rm near}v_{\rm near}=r_{\rm far}v_{\rm far}$. At these tips the acceleration is entirely normal, so

$$
\frac{g_{\rm near}}{g_{\rm far}}=
\frac{v_{\rm near}^2}{v_{\rm far}^2}
=\left(\frac{r_{\rm far}}{r_{\rm near}}\right)^2.
$$

Two tips determine a finite comparison. For the full ideal path write $\mathbf r=(a(\cos E-e),b\sin E)$, $b=a\sqrt{1-e^2}$ and $nt=E-e\sin E$. Here $n=2\pi/P$ and $r=a(1-e\cos E)$. Differentiating twice with $dE/dt=n/(1-e\cos E)$ gives

$$
\ddot{\mathbf r}=-\frac{n^2\mathbf r}{(1-e\cos E)^3},
\qquad g r^2=n^2a^3.
$$

The shape and timing together already carry that dynamical restriction. [Numerical second derivatives](ellipse_checks.csv) from 360 positions with additional nearby time samples and two step sizes recover the exponent to within $10^{-6}$ for both Earth-like and Mercury-like ellipses. The unit-axis Earth-like radius agrees with all 181 samples of the [July virial calculation](../../virial/EARTH_ORBIT_VIRIAL_ARA.csv) to about $2.3\times10^{-16}$ au. [Script 33](../../../archive/numbered_tests/33_planetary_orbital_ARA.py#L204) and [the earlier orbit note](<../../../6.1 Terra/ARA_WHAT_A_SECOND_CUT_REVEALS_2026-12-13.md>) use the same Kepler geometry. This is shared mathematics, so the agreement carries no independent observational weight.

## A comparison across orbits

If a set of comparable orbits follows $T\propto a^\alpha$, the circular-equivalent acceleration $4\pi^2a/T^2$ scales as $a^{1-2\alpha}$. Under a common power-law interpretation $p=2\alpha-1$. Fit an unconstrained straight line with intercept to log period against log axis within each family. Give each object equal weight. No mass, G, fixed slope or origin point enters the fit. For elliptical orbits the semimajor axis is a scale, not an instantaneous radius.

| Family | Objects | Fitted period slope | Implied p | Range from adjacent pairs |
|---|---:|---:|---:|---:|
| Figures attributed to Copernicus | 6 | 1.502990 | 2.005981 | 1.8931 to 2.2207 |
| Modern JPL planets | 8 | 1.499856 | 1.999711 | 1.9989 to 2.0011 |
| Galilean moons | 4 | 1.500247 | 2.000494 | 2.0000 to 2.0009 |

The [adjacent pairs](neighbour_pairs.csv) show how much the early global fit conceals. [Leaving one object out](family_fits.csv) gives a historical range of 1.9693 to 2.0279. These are sensitivity ranges. They do not measure statistical confidence. These fits concern different orbital sizes around a common primary. They do not measure the two timings of a single disturbed orbit or the differential force in a freely falling cloud. Modern orbital solutions contain dynamical modelling. Rounded values, orbital perturbations and varying companion masses also limit the interpretation.

### Input trail

- [Historical table, Universidad Industrial de Santander, slide 23](https://halley.uis.edu.co/astronomia/wp-content/uploads/2014/01/clase7-MecanicaCeleste.pdf#page=23). This is a modern teaching compilation of values attributed to Copernicus. Use 365.26 days for its listed year, matching its Earth entry. No claim of original observational independence.
- [JPL elements, table 1](https://ssd.jpl.nasa.gov/planets/approx_pos.html) for semimajor axes and example eccentricities, [planetary parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html) for sidereal periods and [astronomical constants](https://ssd.jpl.nasa.gov/astro_par.html) for units and reference gravitational parameters. The Earth entry pairs the Earth–Moon barycentre's axis with Earth's tabulated year. Modern years use 365.25 days.
- [NASA Jovian satellite data](https://nssdc.gsfc.nasa.gov/planetary/factsheet/joviansatfact.html?level=1) and [lunar data](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html) for orbital axes, Jovian periods and the lunar mass ratio. The lunar periods use the NASA eclipse reference above. See [input rows](orbits.csv) and [code](check.py).

## From spherical geometry alone

A patch of fixed solid angle has four times the area when the radius doubles. **If** the total inward acceleration flux through every concentric shell stays the same outside the source, $4\pi r^2g$ is constant and we recover p = 2. Spherical shape alone leaves that flux law open. Constant propagation speed does too. Conservation of energy carried by a wave would require a further rule relating energy flux to gravitational acceleration.

Equivalently, for a tiny initially comoving cloud the sum of its three directional responses is $(p-2)K$. Asking for zero initial volume acceleration in the exterior gives the same result. A uniform expansion in every direction cannot reproduce those opposite signs. Zero initial volume acceleration is an added physical condition, not a promise that the cloud keeps a constant volume at later times.

For the Sun alone, the [nested estimate](nested.json) gives $K_\odot\simeq3.9640\times10^{-14}$ per second squared at the representative Earth orbit. Over one Earth diameter the initial solar relative acceleration of two freely falling points is about **+1.01 micrometres per second squared** along the radius and **−0.506** along each perpendicular axis. These figures exclude Earth's binding, spin, the Moon and material response.

One possible ARA cut compares radial opening with the **sum** of both perpendicular closings. Only when those signs apply, its normalized reading is $2p/(p+2)$. For p = 2 the reading is **1**, a balance. Here the factor of two belongs to the directional response. The parent 2 belongs to the normalization. This comparison would have to be specified in advance of any use as a test of the framework.
