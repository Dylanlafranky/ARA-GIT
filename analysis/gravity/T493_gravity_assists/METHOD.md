# T493 · Equations, data and reproduction

[Findings](README.md) · [First plan](PLAN.md) · [Exploratory follow-up](PLAN_B.md)

## Inputs

Four [JPL Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html) queries use geometric vectors in ICRF axes, kilometres and seconds, with TDB times. Each covers 16 hours. The spacecraft state is relative to Earth's centre every 10 seconds. Earth's state relative to the Sun is sampled every 120 seconds. The JSON manifests include the full query, source header and SHA-256 of the uncompressed response. The compressed responses are retained beside the manifests.

| Pass | Craft about Earth | Earth about Sun |
|---|---|---|
| 9 October 2013 | [Juno −61](data/Juno.json) | [Earth during Juno](data/Juno_Earth.json) |
| 10 April 2020 | [MPO-BepiColombo −121](data/BepiColombo.json) | [Earth during BepiColombo](data/BepiColombo_Earth.json) |

Reference constants from [JPL astrodynamic parameters](https://ssd.jpl.nasa.gov/astro_par.html) are Earth GM = 398600.435507 km³/s² and solar GM = 132712440041.279419 km³/s². [JPL planetary physical parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html) give Earth's mass of 5.97217 × 10²⁴ kg. The plot uses 6,371 km for the Earth disc. The mission sheets give [Juno launch information](https://www.jpl.nasa.gov/news/press_kits/juno/facts/) and [BepiColombo launch mass](https://www.esa.int/articles/about-us/directorates/science/bepicolombo/bepicolombo-factsheet). Flight manoeuvres use propellant. The reported impulse and reaction therefore use a common unit of visiting mass.

## From positions to an outgoing vector

Let $\mathbf r$ be the craft's Earth-relative position, $S=|\mathbf r|$, $\mathbf u$ its Earth-relative velocity, $\mu=GM$ and $\mathbf V$ Earth's heliocentric velocity. Take the first sampled radius within 100,000 km, then the positions one minute either side. Write $d=60$ seconds. Use the central differences

$$
\mathbf u \simeq \frac{\mathbf r_+ - \mathbf r_-}{2d},\qquad
\mathbf a \simeq \frac{\mathbf r_+ - 2\mathbf r +\mathbf r_-}{d^2},\qquad
\hat\mu = -(\mathbf a \cdot \hat{\mathbf r}) S^2 .
$$

The midpoint's departure from the straight chord is proportional to acceleration. This is one physical meaning of the third point in [T492](../../breath/T492_curve_and_handover/README.md). The known time spacing and centre supply additional information. The inferred GM errors were −0.03765% and −0.03089%. At this distance the middle point only departs from the neighbouring chord's midpoint by about 72 metres. Moving that middle position 1 metre radially outward in an illustrative sensitivity check changes each inferred GM by about +1.394%. The public ephemeris is a smooth model solution. Three noisy independent observations can behave very differently.

For a central inverse-square field, form the specific angular momentum $\mathbf h=\mathbf r\times\mathbf u$ and eccentricity vector $\mathbf e=(\mathbf u\times\mathbf h)/\hat\mu-\hat{\mathbf r}$. Let $\hat{\mathbf p}=\mathbf e/|\mathbf e|$ point to closest approach. In the orbital plane, the velocity component along that axis reverses sign at the equal-radius return. This symmetry gives the prediction

$$
\mathbf u_{\rm out}=\mathbf u_{\rm in}-2(\mathbf u_{\rm in}\cdot\hat{\mathbf p})\hat{\mathbf p}.
$$

The position reflects about that axis. For the comparison state, cubic Hermite interpolation of tabulated positions and velocities plus a root search finds the return to the exact sampled incoming radius. The same interpolation evaluates Earth's state. See the [hyperbolic orbit equations](https://orbital-mechanics.space/the-orbit-equation/hyperbolic-trajectories.html) and [flyby geometry](https://orbital-mechanics.space/interplanetary-maneuvers/planetary-arrival-flyby.html).

The first plan's 0–2 **direction** coordinate is the distance between the two unit velocity arrows, $2\sin(\delta/2)$ for bend angle $\delta$. The JPL values are 0.692 and 1.086. This measures net redirection. Reversing the order of the endpoints preserves its value. It loses the sign of the energy exchange. The follow-up's 0–2 **accumulated pull** is a separate coordinate.

## From a local circle to speed

At closest approach, where the velocity is tangential, the acceleration in a spherical field points along the normal to the path. Let $\rho$ be the radius of the small circle matching that path locally. Then

$$
g=\frac{v^2}{\rho}=\frac{\mu}{S^2}, \qquad
v=\frac{\sqrt{\mu\rho}}{S},\qquad
C=\frac{g}{S}=\frac{v^2}{\rho S}.
$$

For this retrospective check I used the circumcircle of the nearest position sample and its two neighbours at ±10 s. It yields $\rho$ of 26,879 km for Juno and 52,590 km for BepiColombo. Supplying the published Earth GM predicts 14.93076 and 7.59459 km/s against 14.93079 and 7.59511 km/s in the spacecraft velocity columns. The nearest sample is only approximately perpendicular, and Earth deviates from a sphere. The nearest 10 s sample and the interpolated minimum can differ by tens of metres.

A dimensionless way to compare the two length scales is $2S/\rho=v_{\rm esc}^2/v^2$ at closest approach. It gives 0.516 and 0.725 for the two local circles. This number is 1 for a parabolic escape trajectory and below 1 for these unbound trajectories. The bend between ideal asymptotes obeys $\sin(\delta_\infty/2)=S/(\rho-S)$ since $\rho/S=1+|\mathbf e|$ there. A finite pair of endpoints gives a different angle. The absolute speed still needs a clock or a gravity parameter. These values carry no independent claim about fixed ARA landmarks.

## The other circle lives in velocity space

The local radius $\rho$ above is a length. The [Kepler hodograph](https://butikov.faculty.ifmo.ru/Hodograph.pdf) has a radius in **speed units**. Define $H=|\mathbf h|$, $\hat{\mathbf n}=\mathbf h/H$ and $\hat{\boldsymbol\theta}=\hat{\mathbf n}\times\hat{\mathbf r}$. The two-body velocity can be written

$$
\mathbf u=\frac{\mu}{H}\left(\hat{\mathbf n}\times\mathbf e+\hat{\boldsymbol\theta}\right).
$$

The first term is a fixed offset and the second rotates at fixed length. Thus the circle radius is $\mu/H$. At closest approach the ratio of that velocity radius to speed is $S/\rho$. This is the particular geometric link between the two circles. I used only the inbound estimate for the circle, then measured the orthogonal distances of later velocity tips to it. For a relative tip with perpendicular offset $z$ and in-plane distance $b$ from the centre, that distance is $\sqrt{z^2+(b-\hat\mu/H)^2}$. The reported errors are distances to a locus, with no requirement to arrive at a specified time. Predicting the outgoing direction is the separate first test.

## Which way does the energy go?

In the approximation of a constant Earth velocity and equal Earth-relative speeds at both ends, subtracting the two values of $|\mathbf V+\mathbf u|^2/2$ gives

$$
\Delta\epsilon=\mathbf V\cdot\Delta\mathbf u
=|\mathbf V|\,|\Delta\mathbf u|\cos\psi.
$$

Here $\psi$ is the angle between Earth's motion and the change in the craft's Earth-relative velocity. It was estimated at 48.34° and 148.89°. The solar-energy comparison instead evaluates $|\mathbf V+\mathbf u|^2/2-\mu_\odot/|\mathbf R+\mathbf r|$ at both epochs, using Earth's actual Sun-relative position $\mathbf R$ and velocity at each epoch. Kilometres squared per second squared equal MJ/kg. The two approaches differed by 0.20% and 0.37% in magnitude. Conservation of momentum in the ideal pair gives $\Delta\mathbf V_\oplus\simeq-(m/M_\oplus)\Delta\mathbf u$ for a visitor of mass $m\ll M_\oplus$. The energy per tonne is numerically the same in GJ as the energy per kg in MJ. The sign reverses for Earth.

For the second calculation, the spherical Earth acceleration along the ephemeris is $\mathbf a_E=-\mu\mathbf r/S^3$. Its contribution to the craft's heliocentric specific power splits into

$$
(\mathbf V+\mathbf u)\cdot\mathbf a_E =
\underbrace{\mathbf u\cdot\mathbf a_E}_{\text{local}}
+\underbrace{\mathbf V\cdot\mathbf a_E}_{\text{exchange}}.
$$

The local integral equals the change in $\mu/S$ and cancels at equal radii. The other term is the opposite of Earth's specific contribution to the paired exchange, expressed per unit craft mass. Its sign changes at $\mathbf V\cdot\mathbf r=0$. Integrals use the trajectory at one-second intervals with extra knots at boundaries, interpolated closest approach and crossings of twice that radius. Changing to two seconds shifted the net exchange by less than 0.00001 MJ/kg. Residuals in the integrated vector impulse against the velocity columns were 6.10 and 0.82 m/s. Solar and lunar differential gravity, Earth's multipoles, spacecraft forces and ephemeris interpolation can all contribute. We did not isolate those contributions.

Our follow-up coordinate is $x(t)=2\int_{t_0}^{t}|\mathbf a_E|\,dt/\int_{t_0}^{t_1}|\mathbf a_E|\,dt$. For a central inverse-square field $|\mathbf a_E|\,dt=(\mu/H)d\theta$, so this reads the share of the planet-centred angle swept. It counts accumulated magnitudes. The vector sum, which allows directions to cancel, and the signed energy are different.

## Two turns and the perpendicular case

This check was chosen after examining the previous results. Let $\alpha$ be the angle between the radius and the craft's Earth-relative velocity. Let $\omega_r$ measure how fast the radius direction turns and $\omega_u$ how fast the velocity direction turns. For an inward central acceleration of magnitude $g$,

$$
\omega_r=\frac{v\sin\alpha}{S},\qquad
\omega_u=\frac{g\sin\alpha}{v},\qquad
\omega_r\omega_u=C\sin^2\alpha,\qquad C=\frac{g}{S}.
$$

At the perpendicular turn $\sin^2\alpha=1$. Elsewhere the projection matters. For purely radial motion the two angular rates vanish and this inverse calculation fails. In a general noncentral field, the heading rate responds to normal acceleration only.

[The rate check](rates.py) uses the angular differences between the two bracketing radius vectors and the two bracketing velocity vectors 20 s apart. Each sample's own radius and velocity give the projection. Across 1,775 and 3,732 overlapping samples, dividing the product by $\sin^2\alpha$ yielded median absolute errors of 0.030% and 0.015% relative to the spherical value $\mu/S^3$. These samples reuse the same two trajectories.

## Offline reproduction

The original run used Python 3.14.2, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.10.9. From this directory the following scripts read the four archived responses. Run the verifier first to compare against the saved results. The remaining commands regenerate outputs.

~~~sh
python -B verify.py
python -B flyby.py
python -B transfer.py
python -B rates.py
python -B figure.py
~~~

[The verifier](verify.py) checks input hashes, compares the five output tables and solves the two-body differential equations independently of the reflection formula. At the return boundary the two implementations agreed within 0.001 m in position and 0.000001 m/s in velocity. This numerical agreement checks implementation. The larger comparison errors against the trajectory remain. The 50,000 km boundary and 30 s and 120 s spacing cases in [scores.csv](scores.csv) overlap the original passes. All outgoing direction errors stayed below 0.034°.

[The reader](fetch.py) can request the four public tables in a fresh copy without a data directory using `python -B fetch.py`. It checks existing files and leaves them intact. Horizons can update mission solutions. Even an identical trajectory can have a different response timestamp. [Geometry samples](geometry.py) reproduce the plane projections at 401 equally spaced values of accumulated pull. The visual uses each mission's own plane and velocity scale.

