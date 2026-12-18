# Reproducing the Earth, Moon and Sun calculations

[Findings](README.md) · [Sky plan](PLAN.md) · [Later 1.75 plan](QUARTER_PLAN.md)

## Run offline

Run these in this folder with Python 3.10+ and the standard library. The scripts read archived inputs and regenerate the current results. The first optimisation run is preserved separately.

~~~powershell
python -B sky.py
python -B check.py
python -B sensitivity.py
python -B quarter.py
python -B tidal_turn.py
python -B relative_scale.py
python -B triangle.py
~~~

[sky.py](sky.py) reads the [2025](../scale_connection_2026-12-17/data/horizons.json) and [2016](../scale_connection_2026-12-17/data/earth2016/horizons.json) Earth-centred six-hour geometric positions. [quarter.py](quarter.py) reads [daily distances](data/daily.csv) and the three ten-minute windows. Both check input hashes and cadences. Data are JPL Horizons DE441, ICRF axes, centre 500@399, simultaneous positions, TDB, km. See [Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) and the [daily query and digest](data/daily.json). TDB is the time coordinate in the tables. No correction for light travel, position on Earth's surface, atmospheric refraction, shape of the lunar limb or wavelength-dependent solar radius is included.

Optional retrieval of the extra tables requires internet access. The dates name the centres of the requested date windows. The 2008 minimum fell on the preceding evening. [get_ranges.py](get_ranges.py) preserves an existing table and stops on a change of content.

~~~powershell
python -B get_ranges.py
python -B get_ranges.py 1965-01-02
python -B get_ranges.py 1996-01-05
python -B get_ranges.py 2008-12-27
python -B get_ranges.py --minutes
python -B get_third_side.py
~~~

Use $R_M=1737.4$ km from [JPL satellite physical parameters](https://ssd.jpl.nasa.gov/sats/phys_par/sep.html) and the [IAU nominal solar radius](https://arxiv.org/abs/1510.07674) $R_S=695700$ km. Reference gravitational parameters $\mu=GM$ come from the [JPL DE440 constants](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc), bodies 301, 10 and 399. In km³/s², use 4902.80011845755, 132712440041.27942 and 398600.43550702266. The inverse excludes these values. The 1.75 comparison uses the lunar and solar values directly, independent of the fitted sky parameters.

## Why a match removes one factor

For a sphere of radius $R$ with centre at distance $d$, the line from Earth tangent to the limb gives $\sin\alpha=R/d$, with $\alpha$ the angular half-width. The acceleration magnitude at the centre of Earth is $g=\mu/d^2$. Our G1 proxy is

$$
C=g/d=(\mu/R^3)\sin^3\alpha.
$$

At equal widths the sine factors cancel, so $C_M/C_S=(\mu_M/R_M^3)/(\mu_S/R_S^3)$. For uniform definitions of spherical volume this is the mean density ratio. It follows from geometry and the inverse-square field. At equality the bulk pull ratio $g_S/g_M$ is the radius ratio divided by the tidal ratio.

At any time, for small displacements $\delta$ from the observer and a unit direction $n$ towards a source, differentiate the point-mass field $\mu(dn-\delta)/|dn-\delta|^3$ at zero. The acceleration change to first order is

$$
\Delta g=C\,[3n(n\cdot\delta)-\delta].
$$

Along the source direction the eigenvalue is $2C$ and across it the two eigenvalues are $-C$. The expression is invariant under $n\mapsto -n$. The uniform part $g n$ reverses. At finite separation the higher-order terms matter. This is a property of the local tidal field, independent of any interpretation of Connection. [Tidal tensor derivation](https://www.mitre.org/sites/default/files/pdf/10_2674.pdf#page=4)

## Working backwards from a changing sky

The two unit directions are $u$ to the Moon and $v$ to the Sun. Write their Earth-relative positions in separate units, $x=Xu$ in lunar radii and $y=Yv$ in solar radii. The observed half-widths give $X=1/\sin\alpha_M$ and $Y=1/\sin\alpha_S$. Define

$$
\lambda=R_M/R_S,\quad q=\lambda X/Y=d_M/d_S,\quad t=u\cdot v,\quad
H=(1-2qt+q^2)^{-3/2}.
$$

The fitted strength parameters are $A=(\mu_E+\mu_M)/R_M^3$, $B=\mu_S/R_S^3$, $L=\mu_M/R_M^3$. They have units of inverse seconds squared. Subtract the acceleration of Earth from the Moon's using [Newtonian third-body acceleration](https://docs.tudat.space/en/latest/user-guide/state-propagation/propagation-setup/translational/third-body-acceleration.html).

$$
x''=-Au/X^2 + B[(v-qu)H-v]/(\lambda Y^2).
$$

1. Project perpendicular to $u$. The central term drops out. The remaining part is $B(H-1)(v-tu)/(\lambda Y^2)$. Its leading tidal approximation is $3BtX(v-tu)/Y^3$. The latter loses $\lambda$. The finite change of solar pull across the Earth–Moon pair contains the information about relative distance. Exact alignment gives zero leverage in this projection.
2. Estimate both accelerations by seven-point centred second differences. For each $\lambda$ fit $B$ by vector least squares. Search 257 grid points over $0\le\lambda<\min(Y/X)$ including the first-order limit at zero, refine the best bracket and compare with the boundaries. This assumes the Moon stays closer than the Sun. The approximate model has a separately fitted coefficient.
3. Project the Sun's relative acceleration perpendicular to $v$. It is $-L\lambda(1-q^3 H)(u-tv)/X^2$. Fit $L$ by least squares. The remaining radial part of the Moon's motion gives $A$. Infer Earth/Moon mass ratio $(A-L)/L$, equal-width strength ratio $L/B$ and radius ratio $1/\lambda$.
4. Freeze the 2025 parameters. Score 1,459 overlapping 2016 windows against accelerations computed from that year's neighbouring samples. Divide the vector residual RMS by the RMS of the transverse acceleration. The full model scored 0.003693% and the leading approximation 0.330581%. Both the training and comparison years come from one ephemeris. These are comparisons of a relation at supplied positions. Neighbouring future samples enter the derivative, so this does not forecast an orbit.

Any common rescaling of lengths by $k$ and gravitational parameters by $k^3$ leaves the angular series and times unchanged. Absolute kilometres and masses cannot be separated by this test alone. The point-mass model omits other planets, multipoles and relativistic terms in the ephemeris.

## Controls and limitations

- [Matches](results/matches.csv) use linear interpolation of width differences across six-hour sign changes. Unit directions are interpolated and renormalised separately. The reported times and angular separations are estimates. The CSV strength columns use fitted parameters.
- [First solver](results/first_solver.json) used the size of the explained sum of squares during refinement. Nearly equal objectives lost precision. On an equivalent rescaling I saw a small numerical discrepancy. I changed the refinement to compare squared residuals directly. The 2025 radius ratio moved from 400.56053 to 400.55878. The [current results](results/summary.json) retain all planned tests. Three-point and five-point estimates give 413.51 and 400.62. The derivative matters.
- [check.py](check.py) checks the transverse calculation against a direct difference of the two solar accelerations. As a follow-up it normalises each distance series by its first distance, separately. These input ratios carry the same relative changes as inverse sines of the half-widths, without a fixed size calibration. The initial Sun/Moon distance ratio fit was 385.490 against 385.362. At the first equal-width time supplied afterwards it gave 400.559. This still needs relative range changes, beyond centre directions alone.
- Removing every seven-sample window touching widths within 1% of one another left 1,113 windows. The ratio fit was 400.720. Doubling the sine of the lunar half-width halves the fitted radius ratio and divides the inferred equal-width strength ratio by eight. The Earth/Moon mass ratio stays fixed. [Control results](results/checks.json)
- [sensitivity.py](sensitivity.py) tested 16 additional random seeds per noise level, independent Gaussian errors on both half-widths with centre directions kept exact. The joint 5% checks passed 16/16 at 0.001 arcsecond, 7/16 at 0.01 and 1/16 at 0.1. In the last set one fit reached zero inverse ratio. Median finite scale errors were 0.54%, 5.39% and 36.50%. These artificial errors do not model an observing instrument. [Trials](results/noise.csv) · [Summary](results/noise.json)

## The quarter-step follow-up

Use $r=(\mu_M/\mu_S)(d_S/d_M)^3$ and $x=2r/(1+r)$. Changing adopted physical radii changes the predicted disc widths but cannot change this $r$ at fixed distances. The reference ratio for exactly 1.75 is $d_S/d_M=361.82771674$. At that ratio $\sin\alpha_M/\sin\alpha_S=0.90360712$.

[Annual extrema](results/quarter_years.csv) use geometric distances from 1960 through 2025, with five padding days on either side. At each local extremum in daily samples, interpolate each distance separately with ten neighbouring daily samples and refine within one day either way. Include year boundaries. Interpolation differed from archived 2016 and 2025 six-hour ratios by less than $9\times10^{-8}$ at the evaluated times. These checks give empirical accuracy at those times only.

I first requested a finer series around the lowest midnight sample in [December 2008](data/fine_2008-12-27.json). The refined minimum was on 26 December. I then checked the deepest interpolated minimum in [January 1996](data/fine_1996-01-05.json) and the closest annual minimum in [January 1965](data/fine_1965-01-02.json). Each [ten-minute comparison](results/quarter.json) uses 433 positions per object and checks the stored directions at the low. The largest absolute interpolation discrepancy in these windows was below $6\times10^{-10}$. This checks the interpolation against the same model. For 1996 the actual ten-minute values themselves cross 1.75. The 0.1% count and the comparison of directions are follow-ups. The 1% count was specified in the plan. Annual minima share the same physical parameters.

One resemblance to keep separate for future discussion is [Dylan's 33° example](<../../../6.1 Terra/ARA_THE_TWO_WAVES_AND_THE_UNKNOWN_VECTOR_2026-12-14.md>). Its squared-component reading $1+\cos 66^\circ=1.406737$ lies close to the matched tidal share 1.406865. Inverting that formula would give 32.996°. I noticed this after calculating the result. The physical directions at equal width span a wide range, so this is no evidence for a particular meeting angle.

## Checking the order of the turns

After the initial comparison Dylan specified Sun 1, Earth ½, Moon ¼ as a reference for the raw tidal ratio. [tidal_turn.py](tidal_turn.py) examines the same three windows retrospectively. For Earth–Sun distance $s$, Earth–Moon distance $m$ and fixed gravitational parameters, [inverse-cube tidal strength](https://oceanservice.noaa.gov/education/tutorial_tides/tides02_cause.html) gives

$$
r=\frac{\mu_M}{\mu_S}\left(\frac{s}{m}\right)^3,\qquad
\frac{\dot r}{r}=3\left(\frac{\dot s}{s}-\frac{\dot m}{m}\right).
$$

The low occurs when the term in parentheses crosses zero upwards. Maximum lunar distance occurs where $\dot m$ crosses zero downwards. Their times can differ. The 1.75 reference enters only the crossing and offset calculations.

For each ten-minute interval use cubic interpolation of both distances through the four surrounding samples. Locate sign changes by bisection, then check the time gap using separate quadratic fits to the three samples around each extremum. The two methods agree within one second on the gaps. This is computational agreement on one model. The original linear crossing estimates are preserved in [quarter.json](results/quarter.json).

For a sampling check I retrieved all 1,441 one-minute records per day including the following midnight. The [1996](data/minute_1996-01-05.csv), [2008](data/minute_2008-12-26.csv) and [1965](data/minute_1965-01-02.csv) records agree in order with both fitted extrema, with each sampled time within 31 seconds of its interpolation. There were 489 one-minute samples below 1.75 in 1996. This checks resolution within DE441. The three days were selected for their known low ratios. [Full results](results/tidal_turn.json)

## Recovering relative Scale

[relative_scale.py](relative_scale.py) uses the signed range rates and distances at the earlier interpolated times. Define $q=s/m$ with the Sun first. At a turn of the tidal ratio, $\dot q=0$ and hence $\dot s/s=\dot m/m=H$. When the common rate is nonzero,

$$
\frac{\dot s}{\dot m}=\frac{s}{m},\qquad \dot s-\dot m=H(s-m).
$$

If both rates vanish their ratio is undefined. Here $H$ names a common instantaneous fractional rate in this pair of distances. Inferring cosmic expansion or a change of physical radius would require other measurements. The solver found the turn by matching the fractional rates. This equality is therefore an algebraic check on the interpretation.

At any two times with equal $r$, fixed positive gravitational parameters imply $q_1=q_2=q_*$. Subtract $s_1=q_* m_1$ from $s_2=q_* m_2$ to obtain $\Delta s=q_* \Delta m$. The ratio of net changes recovers $q_*$ if $\Delta m\ne0$. Dividing each change by the same elapsed time gives the equivalent result for mean signed radial velocities. The Moon reverses so its total distance travelled does not give the net change.

The [output](results/relative_scale.json) includes centred differences using samples a minute either side of each nearby minute and a repeat with the crossing times rounded to whole minutes. These illustrate timing sensitivity in the same ephemeris. The ratios at interpolated turns use full precision before display rounding.

## The third side

[get_third_side.py](get_third_side.py) retrieves target 10 relative to 500@301 in the same geometric frame. The [1965](data/third_1965-01-02.json), [1996](data/third_1996-01-05.json) and [2008](data/third_2008-12-27.json) ten-minute tables match the three prior windows. The [annual table](data/third_1996_hourly.json) uses hourly samples. The 2008 window is named for 27 December and includes the low on 26 December. These are calculated positions from the same DE441 ephemeris.

[triangle.py](triangle.py) checks digests, cadence, common hourly records and the vector difference at each saved sightline. It uses the same four-point interpolation as the earlier timing analysis. Angles in this section use the interpolated low rather than the nearest ten-minute record. Let $s,m$ be the Earth–Sun and Earth–Moon distances, $z$ the Sun–Moon distance and $\theta$ the angle at Earth. The cosine rule gives

$$
z^2=s^2+m^2-2sm\cos\theta.
$$

When $\dot s/s=\dot m/m=H$, differentiation gives

$$
\frac{\dot z}{z}=H+\frac{sm}{z^2}\sin\theta\,\dot\theta .
$$

The angle term vanishes at exact alignment for finite angular speed, or if the angle is momentarily stationary. Near alignment the angle can still change. To separate the contributions between crossings I held the initial angle fixed while replacing the two Earth-centred distances, then allowed the final angle. This is a geometric comparison. It does not isolate a dynamical cause of the angle change.

For the acceleration check, take Earth-centred vectors $\mathbf S,\mathbf M$ and $\mathbf u=(\mathbf S-\mathbf M)/z$. The Earth contribution along the Sun–Moon line, positive inward, is

$$
A_E=\mu_E\,\mathbf u\cdot(\mathbf S/s^3-\mathbf M/m^3).
$$

Compare this with $(\mu_S+\mu_M)/z^2$. The comparison uses point-mass gravitational contributions. The second derivative of separation also contains a transverse velocity term. Separately, the solar acceleration difference between Moon and Earth is $\mu_S[(\mathbf S-\mathbf M)/z^3-\mathbf S/s^3]$. I checked both calculations against the stored vectors. The first scalar implementation missed a distance factor in the Earth projection. The vector check caught it and the corrected calculation passes for all three sightings. [Results](results/triangle.json)
