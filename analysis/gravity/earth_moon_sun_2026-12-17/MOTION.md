# Distance, velocity and acceleration as expressions of ARA

17 December 2026 · Dylan's proposal · Terra's interpretation and retrospective calculations

[Connection and Scale notebook](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>) · [Previous orbital comparison](README.md#when-speed-gives-relative-scale) · [Reproduce](motion_readings.py) · [Numerical record](results/motion_readings.json)

Dylan proposed distance, velocity and acceleration as possible expressions of Connection, Scale and participation. He then clarified that **all three are grandchildren through spacetime** in his proposed [hierarchy](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#the-grandchildren-of-connection-and-scale>). The table explores associations across two rungs. [G1](../connection_scale_G1_2026-12-17/README.md) used centre distance for Scale and pull per metre for Connection. Its original labels and results stand.

| Dylan's proposal | A reading worth keeping | What else matters |
|---|---|---|
| Connection through distance | The separation of a specified pair, or a signed distance from contact or a landmark | At fixed centres the reach of both participants can change. Equal separation can also conceal different coupling strengths. |
| Scale through velocity | How fast a chosen extent changes. Divide by that extent to compare rates across rungs. | A sideways velocity can turn the line between two bodies while their distance stays fixed. |
| Participation through acceleration | How the chosen motion changes in response to interactions | Net response depends on inertia, direction and competing influences. The power delivered through one connection also depends on how its end moves. |

For a position vector the successive derivatives are velocity and acceleration. For a scalar distance $d$ the derivatives $\dot d$ and $\ddot d$ measure change of separation and change of that rate. They can both be zero in [uniform circular motion](https://openstax.org/books/university-physics-volume-1/pages/4-4-uniform-and-nonuniform-circular-motion) while the velocity vector turns and the acceleration points inward. The [crosswalk](../../../ARA_PHYSICAL_LAWS_CROSSWALK.md#L263) already distinguishes a net interaction from a proposed information interpretation. The [Axiomatic](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L336) keeps participation shares separate from energy in joules.

## What the grandchildren inherit

**17 December 2026 · Retrospective reading of T478.** A longer path and a shorter duration can produce the same speed. Take two geometrically similar motions at corresponding phases, multiplying every displacement by $L$ and every duration by $T$. With positive scale factors the second motion is $x_2(t)=Lx_1(t/T)$. Differentiating gives three different readings on the same motion.

| Reading | Multiplier | Double length only | Halve duration only |
|---|---:|---:|---:|
| Displacement | $L$ | 2 | 1 |
| Velocity | $L/T$ | 2 | 2 |
| Acceleration | $L/T^2$ | 2 | 4 |

In the [T478 controls](../../coupled_springs/T478_spring_handover/T478_PROTOCOL_v1.md#L13) I compared the left mass at initial peak loading in the simulation frame. The shorter cycle came from doubling the natural frequency while keeping the ratio of spring stiffnesses fixed. All runs used the same clock.

| Run | Distance from the left mass's resting point | Rightward velocity | Rightward acceleration | Energy in central spring |
|---|---:|---:|---:|---:|
| [R246 · base](../../coupled_springs/T478_spring_handover/results/work_scores.csv#L247) | 5 cm | 0.15966 m/s | 0.25 m/s² | 7.50 mJ |
| [R408 · double length](../../coupled_springs/T478_spring_handover/results/work_scores.csv#L409) | 10 cm | 0.31931 m/s | 0.50 m/s² | 30 mJ |
| [R354 · half duration](../../coupled_springs/T478_spring_handover/results/work_scores.csv#L355) | 5 cm | 0.31931 m/s | 1.00 m/s² | 30 mJ |
| [R300 · double mass and stiffness](../../coupled_springs/T478_spring_handover/results/work_scores.csv#L301) | 5 cm | 0.15966 m/s | 0.25 m/s² | 15 mJ |

To reproduce the comparison, group the 648 archived rows by kind, stiffness ratio, relative amplitude, sign and common-motion setting. For each group compare the four scale labels. Read the initial left displacement and velocity from q1_m and v1_m_s. Compute the acceleration from the [equation used in the simulation](../../coupled_springs/T478_spring_handover/score.py#L103), $a_1=-\omega^2 q_1+F_{\rm peak}/m$. The length and frequency multipliers above held in all 162 groups to relative error below $5\times10^{-10}$ for nonzero entries. In 54 groups all initial velocities were zero. Doubling mass and stiffness together preserved all three motion readings and doubled stored spring energy.

This is an example of how much information the proposed grandchildren carry jointly. Their different dependencies can distinguish length and duration under the assumed similarity. Even all three readings together leave the energy ambiguous when mass and stiffness are unknown. These patterns follow from the designed controls. They leave the proposed physical origin of spacetime open.

## How much can a short piece of a wave tell us?

Take $s$ as Earth–Sun distance and $m$ as Earth–Moon distance. With the same gravitational parameters as the [quarter-step calculation](METHODS.md#the-quarter-step-follow-up), the tidal ratio $r=(\mu_M/\mu_S)(s/m)^3$ equals 1.75 at $s/m=Q=361.82771674$. I chose a signed distance in kilometres

$$
g=s/Q-m.
$$

It tells us how much farther the Moon would have to be to reach 1.75 at that solar distance. Negative means it has gone beyond that distance. This is a constructed distance from a particular reference. It is not the physical separation between the Sun and Moon.

I took three samples at 00:00, 00:10 and 00:20 TDB on each previously studied day. The constant-speed comparison uses the line through the two end samples. The curved comparison uses the parabola through all three. With the middle time as zero and $h=1/6$ hour,

$$
v_g=(g_+-g_-)/(2h),\quad a_g=(g_+-2g_0+g_-)/h^2,\quad
g(t)\approx g_0+v_g t+\tfrac12 a_g t^2.
$$

The acceleration here is the second derivative of the signed gap. Each predicted passage is a root after 00:20 and before the end of the day. Reference times are interpolated from the one-minute [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) tidal ratios. Times in the table are rounded to the nearest minute.

| Day | Constant velocity | With constant acceleration | Ephemeris |
|---|---|---|---|
| 2 Jan 1965 | 07:18 | No crossing | No crossing |
| 5 Jan 1996 | 05:03 | 07:23 and 15:13 | 07:21 and 15:31 |
| 26 Dec 2008 | 09:30 | No crossing | No crossing |

At 00:10 on 5 January the gap was about 62 km. It was closing at 12.70 km/h and the estimated acceleration of the gap was +1.14 km/h². The curve gave one crossing **2.0 minutes late** and another **17.4 minutes early**. Including the curvature let the path approach, cross, turn and return. Its largest timing error also shows the cost of assuming constant curvature.

**Selection and sensitivity.** All three dates and outcomes were already known. I first examined 11:20–11:40 around the known low on 5 January. Extrapolating both ways placed the two crossings within 16 seconds of the interpolated reference. That calculation used the location of the turn to select its window. I then moved to the start of each day. Applying the parabola directly to the tidal ratio minus 1.75 instead of the gap gave errors of +2.3 and −19.5 minutes. The data come from one ephemeris. These examples demonstrate ordinary local quadratic extrapolation. They do not independently predict the value 1.75 or establish which ARA process causes the curvature.

## What acceleration leaves open

In [T478](../../coupled_springs/T478_spring_handover/README.md) the pair can have a common velocity while the spring between them does not change length. At peak storage I compared the three initial common velocities for each fixed case, model and sign. In all **216 of 216 simulated groups** the extension, relative velocity, individual accelerations and stored energy matched within the group. Power delivered by the central spring to the left arm took negative, zero and positive values. The design imposed these changes in common velocity. This is one controlled effect repeated across settings.

| [Example runs](../../coupled_springs/T478_spring_handover/results/work_scores.csv#L245) | Common velocity | Relative acceleration | Left arm power from the central spring |
|---|---:|---:|---:|
| R244 | −0.15966 m/s | −0.50 m/s² | −31.93 mW |
| R245 | 0 | −0.50 m/s² | 0 |
| R246 | +0.15966 m/s | −0.50 m/s² | +31.93 mW |

The right arm had the opposite power. The central spring held 7.50 mJ in each case. The [simulation equations](../../coupled_springs/T478_spring_handover/score.py#L103) give the left acceleration as $a_1=-\omega^2q_1+F/m$. Its central spring contribution to [mechanical power](https://openstax.org/books/university-physics-volume-1/pages/7-4-power) is $P_1=Fv_1=m(a_1+\omega^2q_1)v_1$ in the simulation frame. The outer spring's contribution must be accounted for. Relative motion alone loses the common velocity.

For Dylan's proposal this leaves two useful questions. If participation means energy passing through a connection, which force and which endpoint velocity give that transfer? If it means the net effect on how the relationship develops, how well does the measured acceleration predict a later change? These are distinct measurements.

Run **python -B motion_readings.py** in this directory with the archived inputs and Python 3.10 or newer. It checks the original spring score table and distance file hashes, uses the recorded initial conditions and writes the comparison to [motion_readings.json](results/motion_readings.json).
