# T494 · Calculation and replay

[Findings and limits](README.md) · [First comparison](PLAN.md) · [Other bearings](PLAN_B.md) · [Lunar branch](PLAN_C.md) · [Solar update](PLAN_D.md) · [Window comparison](PLAN_E.md)

## Same distance ratio as the original study

Let $s$ be the Earth–Sun distance and $r$ the Earth–visitor distance. At the stationary point of $s/r$,

$$
\frac{\dot{s}}{s}=\frac{\dot{r}}{r}.
$$

For nonzero rates the ratio of signed radial velocities equals $s/r$. At any two times with the same ratio $Q$, subtracting $s_1=Qr_1$ from $s_2=Qr_2$ gives $\Delta s/\Delta r=Q$ if $\Delta r\ne0$. The earlier tidal ratio was a constant times $(s/r)^3$, so its turns coincide with those of this length ratio. We use no craft mass. For the visitor-centred alternative, replace $s$ by the Sun–visitor distance. [Original implementation](../earth_moon_sun_2026-12-17/relative_scale.py) · [Current comparison](compare.py)

The signed timing offsets for the five flybys refer to roots inside cubic Hermite interpolants using positions and velocities. The velocity ratio near a stationary length ratio can be ill-conditioned. Shifting the time by one second from Juno's ratio turn changed the quotient from about 21,551 to about +21 or −21. This also explains why the original ratio test has limited practical use near a fast local reversal.

## A distance from two events

Let $\mathbf u$ be the craft velocity relative to Earth, $\mathbf a=d\mathbf u/dt$, and $\mathbf V$ Earth's velocity relative to the Sun. All vectors share a fixed ICRF orientation. We use cubic splines of velocity samples alone for this estimate. The direction estimate assumes a predominantly central acceleration. The first landmark $t_0$ is the speed extremum, where $\mathbf u\cdot\mathbf a=0$. At that instant we estimate the outward unit radius as $\mathbf p=-\mathbf a/|\mathbf a|$. For a central attraction this recovers the radius direction. If other contributions matter, this direction and the time can shift.

The second landmark $t_1$ is the nearest sign crossing of $\mathbf V\cdot\mathbf a$. For a radial force, the instantaneous contribution to the exchange of orbital energy vanishes when $\mathbf V\cdot\mathbf r_1=0$. [T493 energy derivation](../T493_gravity_assists/METHOD.md#which-way-does-the-energy-go) · [NASA gravity-assist explanation](https://science.nasa.gov/learn/basics-of-space-flight/primer/)

Set $\mathbf e=\mathbf V(t_1)/|\mathbf V(t_1)|$ and integrate the signed displacement $\mathbf D$ between the two events. The same **final** direction is used to project the entire displacement, even as Earth moves.

$$
\mathbf D=\int_{t_0}^{t_1}\mathbf u(t)\,dt,\qquad
\mathbf r_1=r_0\mathbf p+\mathbf D,\qquad
\boxed{r_0=-\frac{\mathbf e\cdot\mathbf D}{\mathbf e\cdot\mathbf p}}.
$$

The second distance is the magnitude of $\mathbf r_1$. For Juno, the projection of the displacement was +4,612.52 km and that of the outward unit direction was −0.66533. They give 6,932.68 km. BepiColombo's projections were −16,269.96 km and +0.85376. The signs are meaningful. If the denominator is close to zero the construction has little leverage. If the clock is known without velocities or any external length, changing the overall scale can leave the times unchanged. Doubling all craft velocities left the detected delays unchanged and doubled every recovered distance in verification.

The five flight comparisons are retrospective. The program processes the entire window to identify the speed maximum and select the nearest exchange reversal. It uses no specified gravity parameter to estimate the distance. The zero crossing uses measured velocity derivatives and amounts to a proxy for a radial-force exchange. The exact [T493 reference](../T493_gravity_assists/transfer.py) uses the actual radius direction under the spherical Earth assumption. These two timings need not coincide. [Inputs and estimator](motion.py) · [Reference and errors](compare.py)

The [two-bearing comparison](bearings.py) estimates a second outward direction $\mathbf q$ from acceleration and solves $r_0\mathbf p-r_1\mathbf q=-\mathbf D$ by least squares. This is usable at other times when the two directions are sufficiently separated. At the exchange crossing, the projection onto Earth's orbital direction is one component of this geometry. If the acceleration directions are parallel, the two-bearing system is singular.

## The Moon and a third body

The 1965, 1996 and 2008 comparison starts from the opposite branch, near maximum lunar distance. The [initial lunar calculation](moon.py) uses the speed minimum and the same velocity projection as the spacecraft. A diagnostic then uses the full ephemeris to subtract the Sun's differential pull. To keep the comparison honest, this diagnostic is a separate output from the [iterative estimate](lunar_offset.py).

Use $\mathbf S$ for Earth's Sun-relative position and $\mathbf r$ for the Moon's Earth-relative position. With $\mathbf f(\mathbf x)=-\mu_\odot\mathbf x/|\mathbf x|^3$, subtract $\mathbf f(\mathbf S+\mathbf r)-\mathbf f(\mathbf S)$ from the measured relative acceleration to approximate its Earth–Moon central part. This is the standard [third-body acceleration](https://docs.tudat.space/en/latest/user-guide/state-propagation/propagation-setup/translational/third-body-acceleration.html). The sole gravitational parameter supplied for this update is the [JPL solar GM](https://ssd.jpl.nasa.gov/astro_par.html) of 132712440041.279419 km³/s². The relative mutual pull includes Earth's response to the Moon. Only its direction is needed here.

1. Integrating the velocities gives a path $\mathbf P(t)$ up to an unknown constant vector $\mathbf b$. The two-event measurement supplies an initial estimate $\mathbf b=r_0\mathbf p-\mathbf P(t_0)$.
2. Use $\mathbf r(t)=\mathbf b+\mathbf P(t)$ inside the differential solar pull. Use the corrected acceleration for the two direction tests. Leave the measured velocities intact for the integration.
3. Update $\mathbf b$ using the new times and directions. Perform four updates as specified. At each step read the maximum of reconstructed lunar range and the nearby minimum of the ratio from their zero derivatives. The local root is chosen nearest the middle of the supplied window.
4. Open the reference positions to score the reconstructed range and timing. The [year check](annual.py) selects windows solely from discrete speed minima. The Sun in those original tables was Earth-relative, so both its position and velocity were negated.

The earlier three reference days recur in the model data. The iterative check was devised after examining those three misses. The 25 additional windows are correlated observations of one system. The degree of agreement needs a test with measured velocity uncertainties before it can be interpreted as measurement precision.

## Data and sources

[Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html) geometric vectors use TDB times, kilometres and seconds. The compressed responses and query manifests contain the targets, origins, sampling and hashes. The first two missions use [T493's retained inputs](../T493_gravity_assists/data/). The three Rosetta visits used 10-second geocentric craft vectors and 120-second heliocentric Earth vectors. The three six-day lunar windows used 600-second samples for both. The earlier [2016](../scale_connection_2026-12-17/data/earth2016/horizons.json) and [2025](../scale_connection_2026-12-17/data/horizons.json) tables use six-hour samples.

| Date | Relative to Earth | Earth relative to Sun | Date reference |
|---|---|---|---|
| 4 March 2005 | [Rosetta](data/Rosetta2005.json) | [Earth](data/Rosetta2005_Earth.json) | [ESA first swing-by](https://www.esa.int/Newsroom/Press_Releases/Rosetta_performs_ESA_s_closest-ever_Earth_fly-by) |
| 13 November 2007 | [Rosetta](data/Rosetta2007.json) | [Earth](data/Rosetta2007_Earth.json) | [ESA second swing-by](https://www.esa.int/ESA_Multimedia/Images/2007/11/Rosetta_closes_in_on_Earth) |
| 13 November 2009 | [Rosetta](data/Rosetta2009.json) | [Earth](data/Rosetta2009_Earth.json) | [ESA final Earth swing-by](https://www.esa.int/Enabling_Support/Operations/Follow_Rosetta_s_final_Earth_boost) |
| 2 January 1965 | [Moon](data/Moon1965.json) | [Earth](data/Moon1965_Earth.json) | [Earlier distances](../earth_moon_sun_2026-12-17/data/minute_1965-01-02.csv) |
| 5 January 1996 | [Moon](data/Moon1996.json) | [Earth](data/Moon1996_Earth.json) | [Earlier distances](../earth_moon_sun_2026-12-17/data/minute_1996-01-05.csv) |
| 26 December 2008 | [Moon](data/Moon2008.json) | [Earth](data/Moon2008_Earth.json) | [Earlier distances](../earth_moon_sun_2026-12-17/data/minute_2008-12-26.csv) |

## Replay

From this directory use Python with NumPy, SciPy and Matplotlib. The original environment used Python 3.14.2, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.10.9. Run the verifier first. It reads the saved files, checks hashes and reproduces all seven numerical outputs with guards on the input columns. Every overlapping ten-minute distance on the three earlier days agreed with the archived distance columns to within one millimetre. This comparison checks source consistency. The old and new files depend on the same underlying trajectory solution.

~~~sh
python -B verify.py
~~~

The commands below rebuild the output tables and figure offline. [Rosetta retrieval](rosetta.py) and [lunar retrieval](fetch_moon.py) are optional for a fresh copy without the new tables. The [verifier](verify.py) includes the unchanged-clock double-length test. The [figure](figure.py) uses a projection containing the first radius and the orbital direction at the second turn. The final radius can extend out of that plane.

~~~sh
python -B motion.py
python -B compare.py
python -B bearings.py
python -B moon.py
python -B lunar_offset.py
python -B annual.py
python -B figure.py
~~~

