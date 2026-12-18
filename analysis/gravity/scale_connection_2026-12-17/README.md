# What makes the first turn?

17 December 2026 · Terra's calculations for Dylan La Franchi's ARA notebook

[Read the findings in plain language](<../../../6.1 Terra/ARA_THE_FIRST_TURN_2026-12-17.md>) · [Questions to revisit](<../../../6.1 Terra/ARA_FIRST_TURN_EDGE_CASES_2026-12-17.md>) · [First choices](before.md) · [Challenge choices](challenge_before.md)

## Reproduce offline

Run **python verify.py** from this folder with Python 3.10 or newer and NumPy. The run here used the project's verification environment. No fetching, fitting, random seed or network access is needed. Keep the sibling July compactness CSV and the 16 December light-path folder. The program regenerates the files in results. It checks data hashes, time grids, sample counts, integrations and selected scores. The basic Moon test alone runs with **python lunar.py** and the standard library.

The two plans record the order of choices in this session. They have no external timestamp. The 2025 lunar result was known before choosing Callisto, 2016 and the circular path comparisons. The extra timing, precision, miss and numerical checks are diagnostic. No formal ledger entry or discovery claim is implied.

### Inputs

- [Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html). Saved geometric vectors in ICRF axes, centre of Earth or Jupiter, km and km/s, TDB. Each six-hour series extends from 1 January to the following 1 January inclusive. [2025 Earth](data/horizons.json), [2016 Earth](data/earth2016/horizons.json), [2025 Jupiter](data/jupiter2025/horizons.json) and [15-minute inspection](data/june29/horizons.json) give the exact query URLs, source kernels, headers and file digests. The raw numerical columns were retained. Epoch labels in outputs are calendar TDB. [Horizons documentation](https://ssd.jpl.nasa.gov/horizons/manual.html) distinguishes a planet's centre from its system barycentre.
- The JPL solutions identify DE441 and jup365_merged. These are fitted orbit models. See [Park et al. on the planetary and lunar ephemerides](https://ssd.jpl.nasa.gov/doc/Park.2021.AJ.DE440.pdf). A reference state at a historical date may already reflect later observations. Each forecast receives a fresh starting state. The scores concern short changes along a known trajectory. They are neither independent trials nor a continuous year-long forecast.
- The solar GM of 132712440000 km³/s² comes from the project's [July CSV](../GR_NEWTON_ARA_COMPACTNESS_EXAMPLES.csv). The gravitational parameters for Io, Europa and Ganymede come from [JPL's JUP365 table](https://ssd.jpl.nasa.gov/sats/phys_par/). Each contributor is a point mass in the forecast. No correction for the central planet's nonspherical gravity, additional moons, relativity or other planets is fitted.
- [get_horizons.py](get_horizons.py) is optional. To request the originals from JPL use **python get_horizons.py**, then the same command with **challenge** and **miss** respectively. It refuses to overwrite changed states. A later JPL solution may differ. The 15-minute samples are used only after scoring.

## 1. A single centre and a pair

The starting model is classical mechanics in nonrotating axes. A point with position $\mathbf r$ relative to a fixed centre and any acceleration parallel to that line obeys

$$
\frac{d}{dt}(\mathbf r\times\dot{\mathbf r})=\mathbf r\times\ddot{\mathbf r}=0.
$$

This also holds for the relative coordinate of a mutually attracting pair with central forces. It holds even when the strength varies. With zero starting angular momentum no preferred turn is generated while the separation is nonzero and the solution regular. [Central-force reference](https://books.physics.oregonstate.edu/GCF/angmom.html).

[turn.py](turn.py) checks twelve cases using $\mathbf a=-(1+H)(1+0.2\sin t)\mathbf r/r^3$ with initial radial speed $H$ and sideways speed 0 or ±0.5. Here H is an initial fractional rate in model units. Results are in [central.csv](results/central.csv).

Now let a source be at the origin, the two ends at A and B, $\mathbf q=B-A$ and $\mathbf s=-A$. Let $r=|\mathbf q|$, $R=|\mathbf s|$ and $D=|\mathbf s-\mathbf q|$. For acceleration towards the source with magnitude per unit radius $k(d)$, subtract the two accelerations. Any mutual pull between the ends cancels from this cross product.

$$
\mathbf q\times(\mathbf a_B-\mathbf a_A)
=\big[k(D)-k(R)\big](\mathbf q\times\mathbf s).
$$

For zero initial sideways motion divide the signed planar result by $r^2$ to obtain the initial angular acceleration of the line. The two factors are why the result can reverse while the shape stays fixed. At equal $k$ the line has zero instantaneous torque. The external field may still be strong.

The test pair has midpoint (1,0), length 0.32, and orientation θ. At 45° the identical geometric readings lead to three outcomes in [fields.csv](results/fields.csv).

| Model | $k(d)$ | Initial angular acceleration |
|---|---|---:|
| Outside a compact spherical source | $d^{-3}$ | −1.51448 |
| Inside constant density | 1 | 0 |
| Inside density growing as $d^2$ | $d^2$ | +1.00000 |

All have the same acceleration magnitude at radius 1. By the [spherical shell theorem](https://websites.umich.edu/~yopopov/teaching/physics_160/shell_theorem.pdf), $k=GM(<d)/d^3$. In the third example enclosed mass grows as $d^5$. The interior laws need hold only over the sampled region. They describe test particles, without a claim about what would stabilise the surrounding material. With a known field, using the actual contrast $2k(D)/(k(D)+k(R))$ restores the correct ordering, but the density information then comes from outside the bare triangle.

For [triples.csv](results/triples.csv) all three masses move freely. The source has mass 1, the two ends 0.01 each, and G is 1. Subtract the initial centre of mass and set each velocity to H times that position. Thus every initial separation changes at the same fractional rate. At positive H the three distances are all growing. The inner orbital angular momentum is 0.005 times $\mathbf q\times\dot{\mathbf q}$. The outer one is $0.02/1.02$ times the cross product of the source-to-pair-centre vector and its derivative. They sum to zero to within $1.6\times10^{-16}$ through time 0.25. The reflected starts exchange signs. A turn of the pair is a change in the orientation of their line. It is insufficient to establish a sustained orbit around the source.

## 2. Read the exchange from the current geometry

Use Earth or Jupiter as A, the orbiting moon as B, and one external source at a time. The orbital normal is $\mathbf n=(\mathbf q\times\mathbf v)/h$ where $h=|\mathbf q\times\mathbf v|>0$. A nonzero current velocity is part of this forecast. In the separate zero-turn simulations a chosen page normal defines signs.

$$
x=\frac{2R}{R+D},\qquad
y=1+\frac{\mathbf n\cdot(\mathbf q\times\mathbf s)}{rR}.
$$

The first cut is the project's bounded ratio. The second is my signed projection onto a diameter. For an external point mass with parameter $\mu$, $k(d)=\mu/d^3$. Substitution gives

$$
\dot h=\frac{\mu r}{R^2}(y-1)
\left[\left(\frac{x}{2-x}\right)^3-1\right].
$$

Hence $\operatorname{sign}(\dot h)=\operatorname{sign}[(x-1)(y-1)]$ for a single such source. The sign also holds for any strictly decreasing $k$. The cube and physical magnitude use the Newtonian law. The code independently compares this expression with the difference of the two full acceleration vectors. This is the [ordinary third-body perturbation](https://diposit.ub.edu/server/api/core/bitstreams/2e902785-0871-4540-a141-b2d6818845f0/content#page=151) written in the selected coordinates.

The child turns on the sky in these geometric axes with instantaneous angular speed $\omega=h/r^2$. Its derivative is $\dot h/r^2-2\omega\dot r/r$. The two signs can differ. Units are km²/s for h and radians/s for angular speed. In multiple-source forecasts add the signed rates in native units. A sign vote drops those weights.

### A scale boundary for x

Put the source at angle θ relative to the line to the moon. Squaring $D=R$ gives $\cos\theta=r/(2R)$. If $r>2R$ the distance cut cannot reach its ridge. At $r=2R$ the circles touch on the same ray. In the coplanar case the projected cut also reaches 1 there. For $r<2R$ there are two planar intersections. These statements fix r and R for the construction. Actual trajectories need not visit any allowed angle.

[edges.py](edges.py) checks sampled boundaries, compares changes in the projected Io sign between consecutive predicted midpoints with reversals of Callisto's actual six-hour h changes, and checks the nearest associations are one-to-one and ordered. All times have six-hour resolution. [Boundary results](results/cut_boundaries.csv) · [Timing offsets](results/io_timing.csv).

## 3. How the forecasts were scored

- **start** uses the current derivative times elapsed time. **half** estimates each position halfway by adding its current velocity times half the interval. It uses that single rate for the interval. The observed midpoint never enters.
- **line**, **circle** and **drift** average the torque over the interval by Simpson integration with 48 panels. Each body's path uses its own starting plane and motion. The line has constant velocity. The circle keeps angular speed and radius fixed. Drift keeps angular speed and changes the radius at its initial rate. They are short approximations. The projected torque uses the initial normal throughout, another approximation.
- **sum** adds the source terms. **omit** intentionally drops the acceleration of the centre. **vote** counts only the predicted signs, with equal votes. Ties stay in the denominator. **persistence** uses the preceding interval's measured change, starting with interval two. **no_change** is the two-body baseline for h.
- Score each model against the end magnitude minus start magnitude. The tests are reset at each non-overlapping start. The different interval grids and years probe sensitivity. Counting correlated intervals as independent evidence would overstate precision.
- [Lunar scores](results/lunar_scores.csv) · [Lunar magnitude errors](results/lunar_errors.csv) · [Exceptions](results/lunar_exceptions.csv) · [Rounding](results/rounding.csv) · [Challenge scores](results/challenge_scores.csv) · [Reversals versus continuations](results/changes_of_sign.csv). The individual intervals are in the files ending in 6h, 24h and 72h. [lunar.py](lunar.py) uses scalar arithmetic. [challenge.py](challenge.py) uses arrays. [verify.py](verify.py) also uses squared distances and dot products to reconstruct signs without the two normalised coordinates.
- Doubling the panel count changed no scored sign. The [integration check](results/integration_check.csv) exposed a large numerical issue with Callisto's 72-hour **line** magnitude. The straight extrapolations invent close passages. The original 48-panel mean absolute error of 8,139.51 km²/s becomes **8,541.19** after refinement to 3,072 panels. Use the refined number. Direction remains 70/121. See [convergence](results/line_refinement.csv) and [false approaches](results/line_minima.csv).
- [inspect_miss.py](inspect_miss.py) uses the finer trajectory only to investigate the 29 June miss. Each row in [june29_diagnosis.csv](results/june29_diagnosis.csv) names the path replaced with later information. The last also uses the changing orbital normal. Terms are integrated changes in h, in km²/s. A residual remains after replacing all paths. No part of this exercise upgrades the original score.

## 4. What the signal and clock examples assume

[spacetime.py](spacetime.py) uses two constructed comparisons. Both use existing geometry as input. Neither is a fit to the universe.

**Causal order with different clocks.** Consider four spacetime dimensions in a unit rectangular region, with $c=1$. Compare the flat metric with

$$
ds^2=\Omega(x)^2(-dt^2+dx^2+dy^2+dz^2),\qquad
\Omega^4=1+0.8\sin^3(2\pi x).
$$

All timelike and null directions agree. The volume density integrates to the same total by symmetry. Clocks fixed at 0, ½ and 1 tick identically between the two examples and exchange the same ideal light signals. Interior clocks at ¼ and ¾ run at different rates. The local fourth root of the volume density recovers the factor in this chart. [Clock readings](results/clock_profiles.csv) · [Resolution check](results/clock_resolution.csv). This illustrates why the [causal reconstruction result reviewed by Surya, Theorem 1](https://link.springer.com/article/10.1007/s41114-019-0023-1) still leaves the local scale undetermined. No claim about the physical stress source for this constructed metric is required by the geometry example.

**Same history through delivery, different answer.** Keep the [16 December calculation](../connection_scale_octave_2026-12-16/return_paths.py) up to expansion $b=4$, beyond both deliveries at 3.59406. Normalise H to its launch value and use the [comoving light distance](https://ned.ipac.caltech.edu/level5/Hogg/Hogg4.html) $J=\int_1^b db/(b^2 H)$. The original $H=\sqrt{(1+2/b^3)/3}$ gives $J_\infty=1.479372$. A return across the original gap and back needs 2.

For a counterexample only, let $B=4$, $p_0=3/(B^3+2)$ and $p=0.9$. After B set

$$
H(b)=H(B)(b/B)^{-p}\exp[(p-p_0)(1-B/b)].
$$

This matches H and its first derivative at B. The deceleration parameter $q=p-(p-p_0)B/b-1$ stays negative. The late contribution to J is evaluated with $z=(B/b)^{1-p}$ and independently checked at return using log b. [Reach results](results/future_reach.csv) give a total of 3.041974 and a finite return at about 1,027 times launch scale. Both examples accelerate after the ridge. The second deliberately changes the future expansion law. This breaks the inference from the launch alone to an eternal lack of response. The original constant-vacuum calculation stands under its stated assumption.
