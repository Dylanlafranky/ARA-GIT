# Spherical collapse, superluminal scaling and two directions of light

17 December 2026 · Exploratory calculations by Terra · [Dylan's question and initial plan](PLAN.md) · [Plain-language findings and open cases](<../../../6.1 Terra/ARA_BLACK_HOLE_SCALE_2026-12-17.md>)

## How to reproduce

Run **python verify.py** in this directory using Python 3.10 or later with NumPy, SciPy and h5py. No downloads or fitting. The script recreates results and reads the existing July compactness file, the December launch record and nine T439 SXS files. [collapse.py](collapse.py) can run separately with SciPy. [mergers.py](mergers.py) needs NumPy and h5py. [cuts.py](cuts.py) and [before_trapping.py](before_trapping.py) share the collapse utilities.

The rate notation matters throughout. Area radius is $R=\sqrt{A/(4\pi)}$. It is a measure of the size of a sphere. It need not be the proper radial distance to the centre. A derivative of this radius with respect to a clock is not generally a local speed measured with a passing ruler. A trapping surface is a condition on a family of light rays. Its location can sweep across different shells at a spacelike rate. An event horizon is a global null boundary. Its generators move at local light speed. See [Helou, Musco and Miller, sections 2 and 3](https://arxiv.org/pdf/1601.05109#page=6), especially equations 15, 18 and 30.

The code uses $G=c=M_{\rm total}=1$. Multiply a dimensionless time by $GM_{\rm total}/c^3$, a radius by $GM_{\rm total}/c^2$ and a radius rate by c for physical units. The absolute zero of the dust clock is the central focusing time in the main example. A negative time means before that event.

## 1. An exact collapse with two local boundaries

I chose the marginally bound Lemaître–Tolman–Bondi solution. It describes concentric, pressureless freely falling shells in spherical symmetry. See the [dust solution and null equations](https://arxiv.org/pdf/1406.3087#page=2). Label each shell by its enclosed mass $0<m\le1$. Write $t_s(m)$ for its focusing time, and $R_m$ for a partial derivative at fixed t.

$$
 ds^2=-dt^2+R_m^2dm^2+R^2d\Omega^2,\qquad
 R=\left[\frac92m(t_s-t)^2\right]^{1/3},\qquad
 U=\partial_tR=-\sqrt{2m/R}.
$$

Here the proper radial separation of nearby shells on a dust time slice is $R_m\,dm$. The outward and inward future light rays have $dR/dt=U+1$ and $U-1$. The radial proper speed relative to the dust is ±1. At $R=2m$, $U=-1$ and outward light instantaneously holds area radius. Where $R<2m$ both future light directions decrease R.

For the main example I chose $t_s=4m^2/3$ to obtain an analytic pair of roots. This profile is my example and the resulting symmetry of the radii is constructed. $R_m>0$ before shell focusing. The vacuum exterior is Schwarzschild of mass 1. The boundary times and radii inside the dust are

$$
t_H=t_s-\frac43m,\qquad R_H=2m,\qquad
R_\pm(t)=1\pm\sqrt{1+3t},\quad -1/3\le t<0.
$$

At $t=-1/3$ one marginal sphere first appears. At the double root the time slice is tangent to the locus, so the derivative as a function of t is undefined. At $t=-1/4$ the two radii are 0.5 and 1.5. The outer and inner derivatives are +3 and −3. Radii in between correspond to future-trapped round spheres. The centre is still regular at this instant. This is one explicit model in a particular slicing.

| Surface at this instant | R | dR/dt | Sweep relative to the dust |
|---|---:|---:|---:|
| Inner marginal sphere | 0.500000 | −3 | −2 |
| Dust enclosing half the mass | 0.914826 | −1.045516 | 0 |
| Outer marginal sphere | 1.500000 | +3 | +4 |
| Event horizon | 1.995223 | +0.038615 | +1 |
| Cloud surface | 2.242775 | −0.944326 | 0 |

The two speeds of a moving boundary are related by $dR_H/dt=U+v_H$ in this slicing. The outer example gives $3=-1+4$. No particle takes the boundary's path. In a settled Schwarzschild black hole the event horizon has constant R. The [stationary infall picture](https://arxiv.org/abs/gr-qc/0411060) can still have $|U|>1$ inside.

[400 shells at the selected instant](results/slice.csv) · [Radii over time](results/spheres.csv) · [Boundary rates and density ratios](results/boundary_rates.csv)

### The event horizon and two outward signals

The exterior horizon has R = 2. The falling cloud surface reaches it at t = 0. Integrating the escaping-limit null ray backwards from this known final condition picks out the event horizon in the dust. With $x=m^{1/3}$ the equation is $dt/dx=R_x$. Two integrators agree on the backward curve. As a check, for a uniform model $t_s=0$ the generator reaches the centre at −4.5, as obtained by integrating the homogeneous scale factor. In the graded model its central origin is at −4.05636, well before the first marginal sphere.

At −0.25 I launched [two outgoing signals](results/two_signals.csv) on either side of the event horizon. Both started outside the outer marginal sphere. The one from R = 1.738614 first grew to 1.739566, then lost ground and met the outermost dust shell inside R = 2. The other started at 2.117239 and met the dust surface outside R = 2. The exterior vacuum settles the escape outcome. The interior light paths only use regular shells, including when the inner ray crosses the surface after central focusing. The initial sign of the light's area change cannot decide global escape.

## 2. Can a pair of local measurements recover the speed of the handover?

On a marginal sphere the density $\rho=1/(4\pi R^2R_m)$ and the mean enclosed density $\bar\rho=3m/(4\pi R^3)$ give $\delta=\rho/\bar\rho=2/(3R_m)$. Since $t'_H=R_m-2$, the horizon's sweep through the dust is

$$
 v_H=R_m\frac{dm_H}{dt}
     =\frac{R_m}{R_m-2}
     =\frac{1}{1-3\delta}.
$$

This is the pressureless collapse case of [Helou et al., equation 30](https://arxiv.org/pdf/1601.05109#page=11). The factor 3 comes from relating local to average density in a sphere. The homogeneous interior gives $\delta=1$ and $v_H=-1/2$. In that example the marginal sphere sweeps inward more slowly than light relative to the matter, while the vacuum horizon outside is null.

### Connection to the two tidal cuts

Follow two small separations in the dust. Divide each separation's second time derivative by that separation. Across a shell the gap is proportional to R. Along the radius it is proportional to $R_m$. From $\ddot R=-m/R^2$,

$$
 K_\perp=-m/R^3,\qquad K_\parallel=2m/R^3-4\pi\rho,\qquad
 P=\frac{K_\parallel}{|K_\perp|}=2-3\delta,\qquad v_H=\frac1{P-1}.
$$

This carries the [two earlier gravity cuts](<../../../6.1 Terra/ARA_TWO_GRAVITY_CUTS_2026-12-16.md>) into a dynamical problem. The last step requires the marginal surface and pressureless assumptions. It cannot locate a black hole from a tidal measurement alone. For the main outer example the measured ratio is 1.25, giving +4. The inner one is 0.5, giving −2.

There is also a relation between two first derivatives in the marginally bound dust. Let $H_r=\dot R_m/R_m$ and $H_\perp=\dot R/R$. Differentiating U in m gives $H_r/H_\perp=(3\delta-1)/2$. On the marginal sphere,

$$
 \frac1{v_H}=-2\frac{H_r}{H_\perp}.
$$

This form stays finite at the birth of the pair. In the +4 example neighbouring shells separate radially at fractional rate $+1/12$ while the circumference shrinks at fractional rate $-2/3$. [Radial and transverse growth checks](results/radial_growth.csv).

**Numerical test.** Four profiles $t_s=a m^2$ with $a=0,0.45,4/3,1.9$ gave 70 regular pre-focusing checks after excluding the double root. I estimated both accelerations by finite differences of shell positions. Separately, I located the zero of the outgoing-light expansion on adjacent shells and divided radial separation by the difference in crossing times. Both routes use the same exact model. [All errors](results/tidal_check.csv) include the first calculation. A steep case at m = 0.35 initially failed the chosen fractional tolerance of 0.0002. Its ratio was within 0.0017 of the pole at 1. I increased arithmetic precision to 42 decimal digits and reduced both differences. The largest remaining relative discrepancy was $1.67\times10^{-8}$. Precision can fix arithmetic, but near the pole physical uncertainty is strongly amplified.

**Breaking the rule with pressure.** In flat homogeneous contraction with $p=w\rho$, set $a(t)=(-t/n)^n$, $n=2/[3(1+w)]$. At $t=-n$ all examples have H = −1, marginal radius 1, and $P=-1$. Yet the marginal surface has radius $-t/n$ and sweep relative to matter $1-1/n=-(1+3w)/2$. Dust, radiation and stiff matter give −0.5, −1 and −2 respectively. [Pressure cases](results/pressure.csv) · [FLRW horizon reference](https://arxiv.org/pdf/1106.4427#page=7). These are local homogeneous controls, with no claim that each universe is an isolated black hole.

## 3. Which side of the ridge is this?

Define two derivatives of the area radius in an orthonormal radial frame. U is change per clock time in units of c. Γ is change per unit proper outward radial distance at that instant. For a spherical mass function m, write $C=2m/R$ for compactness. The [Misner–Sharp relation](https://arxiv.org/pdf/1601.05109#page=7) gives

$$
 L_+=U+\Gamma,\quad L_-=U-\Gamma,\quad
 L_+L_-=U^2-\Gamma^2=C-1.
$$

The light derivatives refer to local equal clock normalisation. Positive means the wavefront gains area radius. Two negatives indicate future trapping. Two positives indicate past trapping, as for sufficiently large spheres in a flat expanding cosmology. At an ordinary marginal sphere one vanishes. These statements concern round spheres. Locating a global event horizon requires more.

**My candidate ARA readings.** Keep $S=U^2+\Gamma^2$ and the signed raw inputs. When S is positive define

$$
 X=\frac{2U^2}{S},\qquad
 Y=\frac{2L_+^2}{L_+^2+L_-^2}.
$$

Then $S(X-1)=C-1$ and $(X-1)^2+(Y-1)^2=1$. The circle follows by algebra for any two real inputs. It is a consistency check on the normalisation. Nothing in the data selected the squaring or the axes. X alone loses the orientation. With Γ positive, Y = 0 at the collapsing handover and 2 at the expanding one. When both derivatives vanish, these coordinates are undefined. Keep the original signs in all cases.

[July's original static exterior allocation](../GR_NEWTON_ARA_RUNG_CROSSING_REPORT_2026-07-23.md#7-real-compactness-examples-where-the-newtonian-rung-fails) is $t_C=2C$, $t_T=2(1-C)$. Its equal point is C = ½. At the horizon limit $t_C=2$, which gives parent 1 under the selected half-weight projection. This new X also reaches 1 there, but it is a different coordinate. For marginally bound infall $X=2C/(1+C)$. Never extend the static clock interpretation to C above 1. See [July replay](results/exterior.csv) and [collapsing and expanding cases](results/directions.csv).

### The observer test

For [radial Schwarzschild geodesics](https://people.tamu.edu/~c-pope/GravPhys2017/grav-phys.pdf#page=118) of energy per unit rest mass E, $U=-\sqrt{E^2-1+C}$ and $\Gamma=E$ for the positive-energy branch. Infall from rest at infinity has E = 1. At the horizon $U=-E$ so a literal threshold at magnitude 1 depends on the observer. At $C=1.1$ an E = 0.5 infaller has $U=-0.5916$ inside. At C = 0.25 an E = 1.5 infaller has $U=-1.2247$ outside. The sign of $L_+L_-$ survives all 24,400 tested radial boosts because the two factors transform by reciprocal positive factors. The numerical values of X and Y generally change.

There is a sharper bound for a **stationary Schwarzschild interior**. For a future-directed radial timelike observer $|U|\ge\sqrt{C-1}$. At $R<r_s/2$, C exceeds 2 and all such observers see their area coordinate decreasing by more than c per unit proper time. The limiting local frame has Γ = 0. This is a bound on a radius derivative. It gives neither a second horizon nor a superluminal signal. [Observer examples](results/observers.csv) · [Boost checks](cuts.py).

## 4. Early readings and a failed generalisation

This follow-up came after seeing the collapse results. From the last three positions through t = −2, estimate the inward rate $v=-U$. In marginally bound dust $2m=Rv^2$, so the future crossing radius and remaining time are

$$
 R_H=Rv^2,\qquad \Delta t=\frac{2R}{3v}(1-v^3).
$$

[Pre-trapping estimates](results/early_forecast.csv) use 369 shell starts across the four models with crossings before the central focusing time. The first crossing of the main graded profile was located at half the mass and t = −1/3. The largest absolute crossing-time error was $1.72\times10^{-9}$ in model units. The equations supply the solution family, and a known profile was used to select the regular test cases.

For a counterexample, keep R = 4 and inward rate 0.5, but give three freely falling shells different energies in three Schwarzschild geometries. The one-cut prediction always gives radius 1. The actual horizon radii are 2, 1 and 0.5. Measuring Γ resolves the ambiguity within the assumed model using $C=1+U^2-\Gamma^2$. I checked the remaining times both by quadrature and by integrating the geodesic equation until the horizon. [Same starting readings](results/same_start.csv) · [Code](before_trapping.py).

## 5. Numerical black hole mergers

[mergers.py](mergers.py) checks the original MD5 values in the [T439 manifest](../../irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/T439_DOWNLOAD_MANIFEST.json). In [SXS terminology](https://data.black-holes.org/waveforms/documentation.html), ArealMass.dat contains irreducible mass $\sqrt{A/(16\pi)}$. Hence the equivalent area radius is twice this value in geometrised units. For distorted, spinning mergers this is a size summary. It does not impose spherical dynamics on the system.

I took successive time differences on each recorded apparent horizon separately. For the nine common horizons C, **0 of 34,862** positive time intervals exceeded +1. The maximum of 0.15060679 was the first interval in [SXS:BBH:1906](https://doi.org/10.5281/zenodo.13147978). Ten-sample differences peaked at 0.12178. The maximum absolute adjacent slope during the last quarter of elapsed time was below $10^{-7}$ across 2,830 intervals. The 223,194 adjacent intervals on the individual progenitors also had none above +1.

These are slopes in simulation coordinates. No sampled slope tells us how fast the boundary moved between unrecorded times, before the first sample, or relative to local matter. A and B cannot be joined to C as if they were one continuous material surface. The simulations are an existing selected cohort, not independent observations of astrophysical interiors. The [original T439 timing verdict](../../irrationality_di_ara/T439_spacetime_child_halfcycle_confirmation/T439_RESULTS_SUMMARY.md) is unchanged. [All 54 series summaries and source DOIs](results/sxs.csv).
