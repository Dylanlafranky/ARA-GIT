# Can the moving triangle recover 1.75?

17 December 2026 · Terra for Dylan · [Choices recorded before calculation](VELOCITY_PLAN.md) · [Every event](results/turn_levels.csv) · [Summary and checks](results/turn_levels.json) · [Research notebook](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**We can recover tidal ratios near 1.75 from motion and geometry without putting 1.75 into the recovery.** The level depends on how far each motion reaches. The handover tells us when the relationship turns. Many turns happen elsewhere on the scale.

Dylan proposes that Connection and Scale together give rise to spacetime, through which we measure distance, velocity and acceleration. For this physical example I kept the [G1 choices](../connection_scale_G1_2026-12-17/PLAN.md) of distance as a measure of Scale and pull per metre as a measure of Connection. These are working measurements of a particular relationship. The larger parent remains hypothetical.

## The two directions of motion

Imagine drawing two lines from Earth, one to the Moon and one to the Sun. Each line changes length and sweeps across the sky.

- **Across the line.** The rate at which a line sweeps out area changes partly because the third body pulls differently on its ends. Using the motion of both lines and Newtonian gravity, we can estimate how strongly the Sun and Moon gravitate without supplying either body's mass.
- **Along the line.** Follow the two lengths. At the turn of their ratio, they change by the same fraction per hour. When that fraction is nonzero, their signed radial velocities give the same proportion as their lengths. This holds whether both are growing or both are shrinking.

Let $s$ and $m$ be the Earth–Sun and Earth–Moon distances. Let $k$ be the Moon/Sun ratio of gravitational parameters estimated from the sideways motion. The raw ratio of lunar to solar tidal strength at Earth is

$$
R=\frac{C_M}{C_S}=k\left(\frac{s}{m}\right)^3,
\qquad \frac{\dot R}{R}=3\left(\frac{\dot s}{s}-\frac{\dot m}{m}\right).
$$

At a turn with nonzero radial rates this gives

$$
R_{\rm turn}=k\left(\frac{s}{m}\right)^3
             =k\left(\frac{\dot s}{\dot m}\right)^3.
$$

The two expressions agree by the condition used to locate the turn. They count as one result. If both rates vanish, the first expression remains usable and the velocity quotient is undefined. At a passage through 1.75 away from a turn, the velocity substitution generally fails.

The earlier [1.75 comparison](README.md#dylans-assignment-for-tidal-strength) uses a raw strength ratio. The bounded ARA share at that level is $14/11$. Dylan's Sun 1, Earth ½ and Moon ¼ are proposed successive offsets on the [octave construction](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#6-rungs-and-octave-projection). The tide calculation measures one ratio and cannot identify those three offsets separately.

## The additional thirty years

I fixed the rule before retrieving JPL ranges for 1930–1959. The previously examined years were 1960–2025. Both blocks describe the same system in the same [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) ephemeris. The extra years check how the description travels across time. They supply no new independent physical system.

| Which events were kept? | 1930–1959 median | Within 1% of 1.75 | 1960–2025 median | Within 1% of 1.75 |
|---|---:|---:|---:|---:|
| Every local low of the distance ratio | 1.85633 | 38/398 | 1.85704 | 79/875 |
| Every lunar far point | 1.85644 | 38/398 | 1.85711 | 79/875 |
| Lunar far point nearest in time to the annual solar near point | 1.76567 | 18/30 | 1.76339 | 38/66 |
| Lowest tidal reading in each calendar year | 1.75587 | 27/30 | 1.75733 | 58/66 |

The rows overlap. Annual lows include the calendar boundaries, following [the original calculation](quarter.py). A single low around New Year can contribute to two calendar years. Only **3 of 398** local lows in the extra block were within 0.1% of 1.75. Changing the strength calibration to the published values left all these counts unchanged. The bands are descriptive.

**My timing prediction missed.** My expectation was that more closely timed reversals would bring the ratio closer to 1.75. In 1930–1959 the closer half missed by a median 0.01638 and the farther half by 0.01088. The 1960–2025 medians were 0.01516 and 0.01142 respectively. No extra-block pair lay within one day. Five earlier-studied pairs did. Of those five only one was within 0.1% of 1.75.

As a constant estimate of the 30 events selected by timing, 1.75 beat the fixed 1960–2025 median in 11 cases. Its median absolute error was 0.01567 against 0.01058 for that median. This tests my choice of a typical paired value. Dylan allows distortion either way around a reference. The concentration near the low end merits keeping that separate question open.

### How far the wave reaches

After seeing the timing result I paired the Moon's local maximum distance with the Sun's minimum distance even when the two happened hours apart. The last column is a geometric comparison of two separately recorded extremes. It does not simulate moving the bodies onto different orbits.

| January pair | Time between reversals | Moon's reach | Ratio at lunar far point | Combining the separate extremes |
|---|---:|---:|---:|---:|
| 1965 | 5 h 10 min | 406,552 km | 1.750024 | 1.750023 |
| 2016 | 10 h 56 min | 404,277 km | 1.779645 | 1.779642 |

The Moon reached about 2,275 km farther in the first case. For each row, using the solar minimum instead changed the result by less than 0.000003. This separates **when the wave turns** from **how far it extends**. The difference in reach matters because the distance ratio is cubed.

## Two dips with opposite directions

Among the 1,273 local lows identified in 1930–2025, two were below the reference. I checked the 1930 event again with ten-minute JPL positions. The 1996 check used the archived ten-minute series. In both cases I located the turn on the daily series before reading the finer data.

| Tidal low, TDB | Common fractional rate per hour | Ratio from distances with fitted $k$ | From finer radial rates at the daily turn time | Reference low, ten-minute samples | Approximate time below 1.75 |
|---|---:|---:|---:|---:|---:|
| 1 Jan 1930 | −0.31645 parts per million | 1.749397 | 1.749576 | 1.749408 | 17 h 10 min |
| 5 Jan 1996 | +0.31298 parts per million | 1.749869 | 1.749885 | 1.749880 | 8 h 9 min |

**The direction changes while a very similar proportion survives.** In 1930 both distances were shrinking at the low. In 1996 both were growing. The similar magnitudes of the two fractional rates were noticed after inspecting the two cases. The turn equation only requires equality within an event. It makes no prediction about matching magnitudes between events.

The velocity reading is extremely sensitive to timing. In the 1930 interpolation I shifted the sampling time by one second each way. Applying the turn formula then gave 1.76374 a second early and 1.73556 a second late. The distance reading stayed at 1.749397 to six decimals. The lunar radial speed was close to zero. This is an error from using the formula off the turn, while the physical tidal strength barely changed. The finer rates were calculated from ten-minute positions. Both grids share an ephemeris.

## How the moving triangle gives the strength ratio

Write $\mathbf m$ and $\mathbf s$ for the geocentric position vectors. The third distance is $d=|\mathbf s-\mathbf m|$. For each line use $\mathbf h=\mathbf r\times\mathbf v$, twice the oriented area swept per unit time. Its time derivative is $\mathbf r\times\mathbf a$. Any acceleration along that line drops out. Subtracting Earth's acceleration gives the [third-body acceleration](https://docs.tudat.space/en/latest/user-guide/state-propagation/propagation-setup/translational/third-body-acceleration.html) of each endpoint relative to Earth. For three Newtonian point masses,

$$
\begin{aligned}
\dot{\mathbf h}_M &= \mu_S(\mathbf m\times\mathbf s)(d^{-3}-s^{-3}),\\
\dot{\mathbf h}_S &= \mu_M(\mathbf m\times\mathbf s)(m^{-3}-d^{-3}).
\end{aligned}
$$

The third body leaves a signature on each line. When the triangle collapses to a straight line the cross product vanishes. Even with a triangle, $d=s$ removes this particular measurement of the Sun's contribution. Using a full orbit avoids dividing by a nearly vanished instantaneous signal.

For each of 366 days of 2016, I took the change of each $\mathbf h$ between the two midnights. I integrated each right-hand side without its unknown $\mu$ using the five six-hour positions and weights $(7,32,12,32,7)/90$ times one day. For integrated vector $\mathbf b$ and measured change $\Delta\mathbf h$, fitting each body gave $\widehat\mu=\sum\mathbf b\cdot\Delta\mathbf h/\sum|\mathbf b|^2$.

| Quantity | Fitted from 2016 positions and velocities | [JPL reference](https://ssd.jpl.nasa.gov/astro_par.html) |
|---|---:|---:|
| Sun $\mu_S$ in km³/s² | 132,712,272,375 | 132,712,440,041 |
| Moon $\mu_M$ in km³/s² | 4,902.7627 | 4,902.8001 |
| $k=\mu_M/\mu_S$ | $3.69427983\times10^{-8}$ | $3.69430335\times10^{-8}$ |

The ratio was low by **0.000637%**. This is the error in the strength calibration. It is separate from the error in predicting 1.75. A separate 2025 fit gave $3.69436689\times10^{-8}$. I kept the 2016 fit for every result above. Using the 2016 coefficients on 2025 geometry gave relative root mean square residuals of 0.0061% for the Sun's effect and 0.2554% for the Moon's. The three-body approximation omits other planets and smaller effects in JPL's model. This is a reconstruction from modelled histories using known gravitational dynamics.

Multiplying every position and velocity vector by two while keeping the clock fixed multiplied each inferred $\mu$ by eight and left their ratio unchanged. That cancellation is useful for ARA's scale-free comparison. It follows directly from the powers of length in the equations and cannot choose a particular tidal level.

## What remains open

Dylan's [grandchild core construction](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#finding-the-grandchild-core-from-the-parent>) already gives $1+1/2+1/4$ on the parent's ruler. What remains open is why the low of the raw lunar-to-solar tidal ratio should display that coordinate. One way forward is to predict the signed departure from 1.75 using an earlier measure of the size of the lunar swing and the Sun's approach. The timing alone was insufficient. Compare those predictions with ordinary orbital motion on unused passages.

## Reproduce

Run `python -B turn_levels.py` here with Python 3.10+ and the standard library. The script checks the input hashes, the 37 shared daily records and the older annual results. Daily turns use ten consecutive samples per interpolated distance and zeros of the signed rate. For each January take the solar near point within 25 days of New Year and pair it with the nearest lunar far point on either side. In 2016 and 2025 I checked the interpolation against the six-hour vectors. The largest lunar distance difference was 0.0041 km or less and the largest radial speed difference was under 0.00056 km/h. The original annual reference series agreed within $2.4\times10^{-9}$.

[Vector fit](velocity_triangle.py) · [Turns and scoring](turn_levels.py) · [2016 vectors](../scale_connection_2026-12-17/data/earth2016/horizons.json) · [2025 vectors](../scale_connection_2026-12-17/data/horizons.json) · [Extra ranges and query](data/daily_1930_1959.json) · [Earlier ranges](data/daily.json) · [1930 check](data/check_1930.json) · [1996 check](data/fine_1996-01-05.json)
