# Can the Milky Way give us a shared reference?

17 December 2026 · Terra for Dylan · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>) · [Calculation](galactic_reference.py)

**[Follow-up with 26 binary pulsars and the Moon](pulsar_transfer/README.md)** — An outside reference reveals the acceleration we share. A clock inside the Galaxy reveals how the acceleration differs between two places. The second question needs information about how the field changes between them.

Dylan suggested that Connection and Scale could supply a reference for systems within galaxies. I tried a local version. The Solar System shares an acceleration as it travels through the Milky Way. Compare two ways of measuring it, using radio observations of sources inside the Galaxy and optical observations of sources well outside it. This is a retrospective calculation from published estimates. I read both papers before calculating. The Gaia paper itself gives the underlying explanation and a comparable estimate.

## One parent seen from two directions

The [July Solar System calculation](<../../../6.1 Terra/ARA_WHEN_THE_PARENT_IS_MOVING_2026-12-14.md#what-did-the-galactic-calculation-recover>) used a frame moving with the Solar System's centre of mass. Subtracting a common velocity from every body leaves their relative velocities unchanged. A distant background can reveal a **change** in our shared velocity through its effect on the directions from which light appears to arrive.

**Inside the Galaxy.** Keep the [G1 physical definitions](../connection_scale_G1_2026-12-17/README.md#what-the-two-readings-mean-here) of Scale $S$ as distance to the centre and Connection $C$ as inward acceleration per unit distance. I chose the Milky Way's centre and the Solar System's location for this cut. [Reid et al. (2019), Table 3, fit A5](https://arxiv.org/pdf/1910.03357#page=44) give $S=8.15\pm0.15$ kpc and a local circular speed $v_c=236\pm7$ km/s from radio measurements of star-forming regions. In the axisymmetric approximation,

$$
C=(v_c/S)^2,\qquad a_{\rm inward}=CS=v_c^2/S.
$$

This gives $C=8.81\times10^{-31}$ s$^{-2}$ and $a_{\rm inward}=(2.215\pm0.119)\times 10^{-10}$ m/s². The circular speed describes the local radial field. The Sun also has motion relative to a circular orbit. Substituting the full Solar velocity from T309 would mix the two readings. A flattened galaxy can have different gradients in different directions, so $C$ alone does not specify its entire tidal field.

**Looking out of the Galaxy.** As the observer accelerates, the apparent directions of faraway quasars drift in a pattern across the sky. To first order, the component along the Galactic centre axis has a maximum angular drift $a_{\rm inward}/c$. Here $c$ enters through the established aberration law. The fitted sky pattern measures our acceleration relative to distant sources. See [Gaia Collaboration, Eq. 2 and Section 3](https://arxiv.org/pdf/2012.02036#page=5).

| Galactic centre component | Microarcseconds per year |
|---|---:|
| Calculated from radio observations and the above model | $4.81\pm0.26$ |
| [Gaia EDR3, Table 2, Galactic X](https://arxiv.org/pdf/2012.02036#page=14) | $5.04\pm0.35$ |

Gaia's total vector amplitude is 5.05. I used the signed X component because the calculation estimates the inward contribution. No tuning to Gaia entered the calculation. The input uncertainty uses the reported speed–distance correlation of 0.45. For fractional speed and radius errors $u,w$ the first-order fractional variance of the estimate is $4u^2+w^2-4(0.45)uw$. It excludes model systematics such as the bar, spiral structure and other accelerations.

## How it looks on the ARA diameter

Use the [July sky projection](<../../../6.1 Terra/ARA_WHEN_THE_PULSAR_PATTERN_TAKES_THE_LEAD_2026-12-14.md#the-july-diameter-inside-the-sky-equation>) $x=1-\cos\theta$. Here $\theta$ measures the angle on the sky from the Galactic centre. For the component along that axis, the fraction of peak drift visible sideways is $y=\sin\theta$ over $0\le\theta\le\pi$. Hence

$$
y=\sqrt{x(2-x)},\qquad (x-1)^2+y^2=1.
$$

The apparent drift due to this component vanishes at both poles and is strongest on the ring at right angles to the axis. The upper semicircle describes different sightlines at one epoch. It is a geometric consequence of projection. The amplitude comparison above is the observational check. I used Gaia's published coefficient and did not fit the individual quasar motions. The two poles give the same magnitude, so retain the drift directions to identify which way the acceleration points.

**Scope.** The two measurements agree within their stated uncertainties. This illustrates a shared local reference and an external way to read it. Different locations have different values of $C$ and $S$. The same rule can be taken elsewhere with new local inputs. This calculation supplies neither an absolute rest frame nor evidence that cosmic expansion causes gravity. A distinct ARA prediction across systems remains open. The [cosmic and galaxy comparisons](../../dark_sector/T487_nested_cuts/GALAXIES.md) remain separate.

Run **python -B galactic_reference.py** here with Python 3.10 or newer. The script reproduces the numbers using the published inputs and checks the projection at 1,801 angles.
