# What does a returning signal tell us that a clock cannot?

17 December 2026 · A worked example for Dylan's Connection and Scale hypothesis · Terra

Imagine sending a radio signal from Earth to a spacecraft beyond the Sun. The spacecraft sends a signal back. Several days later the line between Earth and the spacecraft passes closer to the Sun. After allowing for the ordinary change in travel distance, how much **extra** time does the return take?

In ARA, the exchange itself can become the identity we follow. It has two participants, an outward leg, a handover and a return. A number on Earth's clock now carries information about the space between them. Even when both ends work normally, a change along the path can change the result.

[Dylan's proposal](<../../../6.1 Terra/ARA_THE_GEOMETRY_OF_SCALE_AND_CONNECTION_2026-12-14.md#L48>) puts Connection and Scale together in the parent. A continuing record lets us recognise successive encounters. Extent and change in extent give us a spatial comparison. Here the maintained radio link is one example of Connection, and the closest approach to the Sun gives a scale to vary. The experiment starts with clocks and geometry. It cannot establish how spacetime originates.

## A choice the signal can settle

Suppose three descriptions agree on the slowing of stationary clocks near the Sun and the leading acceleration of slowly falling bodies. In the same standard coordinate system, let them disagree only about how much local distance corresponds to a small fixed step on the map. These are **Terra's trial assumptions**. Dylan has not selected one of them as an ARA law.

Move the radio path twice as close to the centre of the Sun, then twice as close again. We use separate passes, with minimum distances of 8, 4 and 2 solar radii. They are illustrative choices. Each entry is an increment in the gravitational part of the round-trip time.

| Spatial factor as the clock factor falls | From 8 to 4 radii | From 4 to 2 radii |
|---|---:|---:|
| Falls by the same fraction | 0 µs | 0 µs |
| Stays fixed | 13.66 µs | 13.66 µs |
| Rises by the same fraction | 27.31 µs | 27.31 µs |

In the first case the two changes cancel in the travel time. In the last case they reinforce each other. Every local observer still measures light at c. This split into clock and spatial factors uses a specified coordinate convention. The comparison with observations concerns the complete radio link.

**What was measured.** [Bertotti, Iess and Tortora](https://pubmed.ncbi.nlm.nih.gov/14508481/) used frequency shifts on radio links with Cassini during solar conjunction. Their fit gave $\gamma=1.000021\pm0.000023$. That favours the third response at leading order, as general relativity predicts. The table uses a simplified calculation. No rows were taken from Cassini telemetry. No observation has been added to the ARA ledger.

## Where ARA enters the calculation

Use the [August reciprocal and logarithmic translation](../../../ARA_RECIPROCAL_LOG_TRANSLATION_PLAYBOOK.md#L12). Let $b$ be the closest approach of the unperturbed path to the centre, $s=b_{\rm after}/b_{\rm before}$ and $x=2s/(1+s)$. Halving $b$ gives $x=2/3$ on both steps. Reverse the comparison and $x=4/3$. This is a comparison of path scales. It does not measure the amount of Connection in the Sun.

There is a useful conditional prediction. Suppose the **change** in delay depends only on the ratio of path scales for a fixed source and distant endpoints. Successive changes add, so $F(st)=F(s)+F(t)$. With continuity, $F(s)=-K\ln s$, since $F(e^u)$ is a continuous additive function of $u$. This yields

$$
\Delta t=K\ln\frac{2-x}{x}.
$$

Equal ratios then give equal increments. A factor of three works too. The [octave rule](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L419) makes halving a natural choice for ARA. Equal increments alone cannot single it out. Ratio dependence is an extra hypothesis about this experiment. The bounded coordinate alone fixes neither that hypothesis nor the value or sign of $K$.

## Where gravity enters the calculation

Use the static, spherical, weak-field limit in standard isotropic post-Newtonian coordinates. Let $U=GM/(rc^2)$ be positive. To first order the stationary clock and spatial factors are $N=1-U$ and $B=1+\gamma U$, so

$$
ds^2=-N^2 c^2 dt^2+B^2 d\ell_{\rm map}^2,\qquad
\frac{c\,dt}{d\ell_{\rm map}}=\frac{B}{N}\simeq 1+(1+\gamma)U
$$

along a light ray. The three illustrative cases have $\gamma=-1,0,+1$. The common clock factor and the inverse-radius profile are supplied. This is a comparison of first-order coefficients. It does not specify three complete theories or describe universal cosmological expansion. See [Will's review, Box 2](https://arxiv.org/pdf/1403.7377#page=31) and [the round-trip delay, equation 62](https://arxiv.org/pdf/1403.7377#page=43).

Integrate the extra travel time along a straight path in both directions. With endpoints at fixed distances $r_1,r_2$ from the Sun, the leading gravitational term is

$$
t_{\rm grav}(b)=2(1+\gamma)\frac{GM}{c^3}
  \left[\operatorname{arcosh}(r_1/b)+\operatorname{arcosh}(r_2/b)\right].
$$

For $r_1,r_2\gg b$ each term approaches $\ln(2r_i/b)$. Subtracting the two passes gives $K=4(1+\gamma)GM/c^3$. The physical coefficient comes from the gravitational model. A useful challenge for ARA is to derive the relative response of the spatial and clock factors from a prior rule, with its signs and scales specified independently. A generic appeal to equal and opposite reactions does not identify the two variables that should obey it.

## Where the equal steps break

[Run the standard-library check](check.py) with `python check.py`. It uses [JPL constants](https://ssd.jpl.nasa.gov/astro_par.html), the [IAU nominal solar radius](https://arxiv.org/abs/1605.09788), and illustrative endpoint radii of 1 and 8.43 astronomical units. It also integrates the path numerically and checks reversal, composition and a different scale ratio.

Keeping the endpoints finite gives **27.317910 µs and 27.314018 µs** in the third case. The difference of about 3.9 nanoseconds is a calculable consequence of including two more scales. These extra digits show the mathematical comparison only. Higher-order effects, motion and the solar plasma would matter in precise radio tracking.

**What survives.** A clock reading alone leaves multiple possibilities for a travelling signal. Measuring the relationship across a path distinguishes them. The strongest evidence here for ARA would come from showing why its parent relationship demands a particular response in a new situation. This example was built with the Cassini result already known.
