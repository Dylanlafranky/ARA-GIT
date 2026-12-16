# Escape speed, the diameter and a quarter of a circle

16 December 2026 · Terra · Exploratory follow-up to [T487](../../dark_sector/T487_nested_cuts/README.md)

Dylan asked whether Earth's escape speed and the speed of light scale in proportion to their respective diameters. He also pictured the light cone as a quarter of a larger sphere seen along the path from the light source to us.

**What holds.** Within a family of spherical bodies of the same average density, doubling the diameter doubles the surface escape speed. The July Connection allocation then quadruples. Different densities change the answer. An exact quarter-circle appears when escape speed and gravitational clock rate are measured together. A separate 90° angle on a spacetime diagram depends on how we draw its axes.

**What remains open.** An independently measured diameter and physical content for Dylan's proposed matter envelope still need to be specified. Neither the Earth's escape speed nor the shape of the light cone determines that diameter. I chose a spherical gravitational model, tested a constant-density extrapolation and separately checked the Hubble diameter. Dylan has not identified either of these examples as his enclosing system.

![Gravity and clock readings, a slice through the light cone and a spatial slice of the same flash](geometry.png)

## 1 · What an octave does to escape speed

Take an ideal isolated spherical body. Use the radius R at which escape begins, diameter D = 2R, mass M and mean density ρ inside R. Ignore drag, rotation and further propulsion. [The usual gravitational energy balance](https://openstax.org/books/university-physics-volume-1/pages/13-3-gravitational-potential-energy-and-total-energy) sets the minimum unassisted launch speed for reaching infinity at rest.

$$
v_{\rm esc}=\sqrt{2GM/R}
=D\sqrt{\frac{2\pi G\bar\rho}{3}},
\qquad
\frac{v_2}{v_1}=\frac{D_2}{D_1}\sqrt{\frac{\bar\rho_2}{\bar\rho_1}}.
$$

At fixed density, doubling diameter gives eight times the mass, twice the escape speed and four times the squared speed. At fixed mass, doubling diameter gives 1/√2 times the original escape speed. The quantity being held steady changes even the direction of the effect.

I used Earth as the only reference and compared the seven other planets in [JPL's table of planetary parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html). Diameters use twice the mean radius. The inputs retain the published rounding. All speeds are in km/s.

| Planet | Diameter in km | Earth speed scaled by diameter | Include square root of density ratio | JPL |
|---|---:|---:|---:|---:|
| Mercury | 4,879 | 4.28 | 4.25 | 4.25 |
| Venus | 12,104 | 10.63 | 10.37 | 10.36 |
| Earth, reference | 12,742 | 11.19 | 11.19 | 11.19 |
| Mars | 6,779 | 5.95 | 5.03 | 5.03 |
| Jupiter | 139,822 | 122.79 | 60.22 | 60.20 |
| Saturn | 116,464 | 102.28 | 36.11 | 36.09 |
| Uranus | 50,724 | 44.55 | 21.38 | 21.38 |
| Neptune | 49,244 | 43.25 | 23.57 | 23.56 |

The mean absolute percentage gap over the seven comparisons is 71.58% for diameter alone and 0.036% with density. JPL flags density and escape speed as derived quantities. The tiny second gap checks the calculation and rounding. It gives no independent evidence for ARA. In this model average mass density has a measurable role. I have not equated all forms of Connection with density.

## 2 · Which sphere gives c?

[The adopted vacuum light speed](https://ssd.jpl.nasa.gov/astro_par.html) is about 26,800 times the escape speed of an ideal sphere with Earth's mean density and radius. The calculated speed of 11.18614 km/s uses the unrounded formula with JPL's displayed density. The planetary comparison used the table's rounded 11.19 km/s.

| What stays fixed as we vary the diameter? | Formal diameter where 2GM/(Rc²) = 1 |
|---|---:|
| Earth's mean density | 341.49 million km, about 2.28 au |
| Earth's mass | 17.74 mm |

In both cases the limiting radius is the Schwarzschild radius of the corresponding mass. For an isolated, spherical, nonrotating exterior this is a horizon limit. A stationary surface observer cannot exist there. The density extrapolation is a mass-to-radius calculation and gives no stable model of a material sphere that large. Both numbers use c as an input. Neither locates the physical edge of a universal matter sphere.

The original analogy separates two questions. Passing through a soap film depends on the film and the disturbance. Escaping Earth gravitationally requires enough energy to become unbound. A third question is accelerating matter to the local speed of light in vacuum. For fixed nonzero rest mass m, relativistic kinetic energy is (γ − 1)mc² with γ = 1/√(1 − v²/c²). Even in a small local region the energy has no finite upper bound as v approaches c. No enclosing diameter enters that result. [Relativistic energy](https://openstax.org/books/university-physics-volume-3/pages/5-9-relativistic-energy)

## 3 · The July reading already contains the speed comparison

The [23 July gravity work](../GR_NEWTON_ARA_RUNG_CROSSING_REPORT_2026-07-23.md#L300) used compactness u = 2GM/(Rc²), the Connection allocation t_C = 2u and the Time allocation t_T = 2(1 − u). For a static observer outside a spherical, nonrotating body's Schwarzschild radius, the outward radial escape speed is the reverse of [radial free fall from rest at infinity](https://pages.astro.umd.edu/~mcmiller/teaching/astr680s17/lecture08.pdf#page=1). The rate of a clock held there relative to one at infinity is [the Schwarzschild lapse](https://jila.colorado.edu/~ajsh/courses/bh/schwp.html). The speed is measured locally and the clock comparison uses the static time at infinity.

$$
\beta=\frac{v_{\rm esc}}c=\sqrt{u},
\qquad L=\frac{d\tau_{\rm static}}{dt_\infty}=\sqrt{1-u},
\qquad \beta^2+L^2=1.
$$

Both are nonnegative. Plot β horizontally and L vertically, and the allowed pairs lie on a quarter of a unit circle. Measure θ from the clock axis so that β = sin θ and L = cos θ. The original allocations then give

$$
t_C=2\sin^2\theta=1-\cos(2\theta),\qquad
t_T=2\cos^2\theta=1+\cos(2\theta).
$$

That is the same angle doubling as the [oscillator handover](<../../../6.1 Terra/ARA_BEDROCK_AND_THE_HANDOVER_CIRCLE_2026-12-13.md#L33>). Here θ orders different gravitational conditions. A single object has not been observed rotating through that angle. The relation follows from using complementary squared quantities. It cannot establish an oscillation on its own.

| Condition | Escape speed / c | Clock rate | Connection cut | Projected onto first half of a parent |
|---|---:|---:|---:|---:|
| Weak limit | 0 | 1 | 0 | 0 |
| July Earth, nominal equator | 0.00003729 | 0.999999999305 | 2.7814 × 10⁻⁹ | 1.3907 × 10⁻⁹ |
| July pulsar, spherical estimate | 0.68953 | 0.72426 | 0.95089 | 0.47545 |
| Equal allocation at 45° | 1/√2 | 1/√2 | 1 | ½ |
| Horizon limit from outside | → 1 | → 0 | → 2 | → 1 |

The [four July rows](../GR_NEWTON_ARA_COMPACTNESS_EXAMPLES.csv) all satisfy the identities. Their radii include nominal equatorial values, whereas the JPL planetary comparison uses mean radii. The pulsar rotates and the July report gives substantial uncertainties. Its central estimate near the ridge is illustrative.

**Which ridge?** On this cut the equal allocation occurs at 0.7071c. At the c limit, Connection approaches its endpoint 2. If we assign that child to the first half of a parent using [A13's half-weight](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L458), its endpoint maps to parent 1. This is exactly the geometry of the proposed handover, conditional on the assignment. [A9](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L235) leaves the physical continuation as a separate hypothesis. No second branch has been identified in this calculation.

## 4 · Testing the Hubble diameter as the other scale

The [critical mass-equivalent density](https://ned.ipac.caltech.edu/level5/March03/Lineweaver/Lineweaver3.html) is 3H²/(8πG). With Hubble diameter D_H = 2c/H, the same dimensional expression returns

$$
D_H\sqrt{2\pi G\rho_{\rm crit}/3}=(2c/H)(H/2)=c .
$$

This link is exact. It survives changing H from 67.4 to 73 km/s/Mpc even though the diameter falls from 29.01 to 26.79 billion light-years. Both quantities were defined using H, and the diameter already contains c. The equality cannot independently determine c.

Using only T487's present matter fraction 0.311699 of critical density in this expression instead yields 0.5583c. This substitution illustrates the effect of changing participants. It does not compute a physical escape speed for the universe. An expanding homogeneous universe has different boundary conditions from an isolated body with a vacuum exterior. Vacuum energy also has pressure. The [Hubble sphere](https://arxiv.org/pdf/astro-ph/0310808#page=8) and [acceleration ridge](../../dark_sector/T487_nested_cuts/README.md) refer to different quantities.

## 5 · What could a quarter of the light cone mean?

For a point flash in flat spacetime with no intervening medium, the wavefront at time t is a sphere of radius ct. A point receiver on that front samples one direction from the source. In a diagram using one signed spatial axis x and vertical axis ct, the two opposite light rays are x = ±ct. Their forward opening spans a quarter turn when the axes have equal scales. With vertical axis 2ct the same opening on paper is 53.13°. The emission and reception are unchanged. [UCLA spacetime diagrams](https://www.astro.ucla.edu/~wright/st_diags.htm) · [Light cones and causal structure](https://plato.stanford.edu/archives/sum2022/entries/spacetime-singularities/lightcone.html)

So the ordinary spacetime drawing really can highlight a quadrant. A physical quarter of the emitting surface, or a quarter of a cycle between source and receiver, would need an independent angular or phase reference. The strongest exact quarter here is the positive arc of the escape-speed and clock-rate pair. Both quantities have a specified measurement and the same mathematical circle survives a change of units.

## Reproduce

Run these from this folder. The first script uses the Python standard library and reads [the eight JPL rows](jpl_planets.csv), the original July CSV and the T487 budget. The second uses Matplotlib to regenerate [the diagram](geometry.png).

~~~powershell
python -X utf8 -B check.py
python -X utf8 -B figure.py
~~~

[Calculation and checks](check.py) · [Figure source](figure.py). The April and July records, T487 outputs and claim ledgers are unchanged.
