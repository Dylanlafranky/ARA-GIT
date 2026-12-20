# One Earth spin on the Sun–Earth–Moon scale

[Can the quarter and half recover the difference from 2°?](LANDMARKS.md) · [Cycle results](landmark_cycles.csv)

19 December 2026 · Exploratory check · [Connection and Scale notebook](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>) · [Calculation](check.py) · [Results](summary.json)

Dylan asked whether one Earth rotation advances about 2° on the larger Sun sphere, and how many spins Earth would need to roll around the inside. The tests below distinguish a direction, a pair of opposite directions and physical rolling. The second interpretation and the comparison to lunar distance are follow-up interpretations by Ai companions. They were chosen after seeing the mean rates.

[Moving parent follow-up](MOVING_PARENT.md) checks the Sun’s Galactic movement and a rotating boundary separately.

## Which rotation?

Earth's centre moves around the Sun. Earth's surface spins about its own axis. The Moon moves about Earth. For the first two motions we use a common clock measured in seconds, and count one Earth turn against the sky as a mean sidereal day. The [older vertical ARA example](../../../archive/numbered_tests/114_vertical_ara_coupling.py#L55) used 1 day for Earth’s spin, a good approximation for its purpose. Here the one extra turn matters.

| Quantity | Mean reading |
|---|---:|
| Mean Earth spins in a sidereal year | 366.256 |
| Mean solar days in the same year | 365.256 |
| Earth around Sun in one spin | 0.982918° |
| Earth around Sun in one 24-hour day | 0.985609° |
| Spins for 2° of actual orbital travel at the mean rate | 2.03476 |
| Earth spins per lunar orbit | 27.3965 |
| Moon around Earth in one Earth spin | 13.1404° |

The [JPL time and length constants](https://ssd.jpl.nasa.gov/astro_par.html) give 365.25636 days per sidereal year, a mean sidereal day of 86,164.09054 seconds and 149,597,870.7 km per au. So the spin count is 365.25636 × 86,400 / 86,164.09054. Divide 360° by this count. Earth's spin and revolution are prograde. Each orbit adds about one turn relative to the stars compared with counting successive mean solar noons. Precession, variable Earth rotation and the distinction between sidereal and stellar days are below the precision needed here.

## Two ends of a diameter

Take the direction from the Sun to Earth on a circle and mark the direction directly opposite it. This is the [rotating diameter](../../../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md#L723) applied to directions. Only one end represents Earth. The other is a geometric reference, never a second planet or the Moon.

Each end advances by the same angle. Add their unsigned arcs and one Earth spin averages **1.965836°** of combined travel, 1.71% below 2°. The diameter itself turns by 0.982918°. After a half orbit the ends exchange places. Between them they have covered the circle once. The mean half period is 183.128 spins. Over a full orbit the two endpoint paths total 720° and each end returns to its own place. This factor of two follows from counting both ends of any rotating diameter. It cannot predict Earth's spin period.

### Check against the recorded trajectory

Inputs are the archived [Earth relative to Sun](../../phi_calibration/data/t308/earth_sun_vectors.csv) and [Moon relative to Earth](../../phi_calibration/data/t308/moon_earth_vectors.csv) vectors from [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html), with [Earth header](../../phi_calibration/data/t308/earth_sun_horizons_raw.txt#L9) and [Moon header](../../phi_calibration/data/t308/moon_earth_horizons_raw.txt#L9). These are fitted DE441 ephemerides. The 9,498 paired states are one day apart from 1 January 2000 through 1 January 2026 at midnight TDB. The dates are correlated samples, not 9,498 independent experiments.

For each start with a complete following interval, interpolate the position one mean sidereal day later with the two positions and velocities (cubic Hermite interpolation). Compute the signed angle between the start and end in the fixed J2000 ecliptic plane. For a half orbit, accumulate angles to bracket 180° and solve for the crossing time between the two daily states.

| Measurement | Starts | Minimum | Maximum |
|---|---:|---:|---:|
| Earth angle over one spin | 9,497 | 0.95034° | 1.01686° |
| Combined arc over one spin | 9,497 | 1.90068° | 2.03373° |
| Spins to exchange ends | 9,315 | 179.225 | 187.031 |

The combined arc reached or exceeded 2° on 3,062 starts. A single end never did. From 1 January 2024 the diameter first reversed ends after 182.903 spins and the labelled direction returned after 366.256 spins. A return of direction does not require the same orbital radius, Earth spin phase or lunar position.

## How many turns would rolling require?

Use the [existing rolling construction](../rolling_scale_2026-12-18/README.md#L13). In the circular idealisation let the centre separation d be one au, the smaller body radius r, and the enclosing radius R = d + r. This is a hypothetical boundary at the orbit. The Sun’s visible surface lies far inside it. Use equatorial radius 6,378.1366 km from [JPL's planet table](https://ssd.jpl.nasa.gov/planets/phys_par.html). Take the two rotation axes as parallel, so [Earth’s actual tilt](https://science.nasa.gov/earth/facts/) is omitted. Give the orbital motion the positive sign.

At the outward point of contact with a fixed wall, [no slip](https://openstax.org/books/university-physics-volume-1/pages/11-1-rolling-motion) requires the tangential velocity of the centre plus that from spin to be zero. Therefore dΩ + rω = 0. Over one lap the number of turns relative to fixed axes is −d/r. The number of times a painted point returns to the contact is 1 + d/r. These counts differ by one.

| Fixed inner wall | Predicted signed turns per lap | Observed mean turns |
|---|---:|---:|
| Earth on a circle of radius 1 au | −23,454.79 | +366.26 |
| Moon on a circle of radius 384,400 km, Moon mean radius 1,737.4 km | −221.25 | +1 |

The [lunar orbital period and size](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html) and [synchronous rotation](https://science.nasa.gov/moon/facts/) make the Moon a useful second case. It turns once relative to the sky and presents nearly the same face to Earth. Both systems contradict a rigid roll on a stationary inside wall. For a boundary that itself moves tangentially the condition becomes dΩ + rω = RΩ_wall. One would need an independent estimate of that motion. Choosing it to match an observed spin would fit the result.

## Could the Moon mark the reach of a larger Earth identity?

Ignore the sign only for this size comparison. A literal 2° per spin would mean 180 spins and a rolling radius of 831,099 km. Matching the actual spin count instead gives 1 au / 366.2564 = **408,451 km**. This is 64.039 Earth equatorial radii, numerically close to six doublings. That closeness was noticed after calculation. The radius is 6.26% above the Moon's orbital semimajor axis. Using 384,400 km as the rolling radius would give about 389.17 reverse turns. The Moon itself takes roughly 27.3 days to go around Earth, so it does not turn as a rigid part of a daily wheel.

There is a stronger check than comparing two averages. At each date compute the transverse speed of Earth about the Sun by removing the radial component from the 3D orbital velocity. Divide the remaining speed by Earth’s mean spin rate in radians per second. This gives the instantaneous radius needed to match the **magnitude** of the transverse speed. It allows the hypothetical boundary to change size and leaves the wrong sign unresolved.

- Required radius over all 9,498 dates was **401,499–415,511 km**. The measured Earth–Moon distance in the same records was **356,573–406,706 km**.
- The radii were within 1% of the lunar distance on **1,174 of 9,498** dates. One per cent is a descriptive tolerance.
- The same-date Pearson correlation was **+0.00347**. Their changes show essentially no simultaneous linear tracking. This comparison tests the specific choice of the current Moon distance as the rolling radius.

The two-tip geometry accounts for the near doubling. The instantaneous lunar distance does not supply a working no-slip radius. These checks leave the interpretation of a moving, non-material boundary open.

## Reproduce

Run `python -B check.py` in this directory for the full summary. The calculation uses Python 3.10 or later and the standard library. Use `--year 2025` for date, angle over the next spin, inferred radius and lunar distance. Use `--diagram` for the 361 ecliptic bearings from 0° to 360° starting 1 January 2024. Each row gives elapsed spins, lunar bearing relative to Earth's initial solar direction, and Earth's advance over the next spin. Use `--write` to refresh the saved summary.
