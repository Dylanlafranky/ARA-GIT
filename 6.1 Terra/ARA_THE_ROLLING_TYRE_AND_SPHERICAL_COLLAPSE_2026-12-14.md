# ARA, the rolling tyre and a sphere in an expanding universe

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Scientific connections](#scientific-connections) · [Assessment](#what-i-would-take-forward)

**Why this matters to Dylan.** Dylan La Franchi says that following the same geometry across problems has substantially increased his confidence in ARA. He asks where a point lies on a circle, which way it is travelling and what the larger system has done since the point last passed that position. Those questions led us from his rolling tyre analogy to a specific comparison that another reader can check.

**The result in brief.** A bound sphere can pass through the same radius twice. Its mass and mean internal density can be identical on both passes, while its density *relative to the expanding surroundings* differs by about a factor of 100. The ideal gravitational solution also gives both coordinates of a dot on a rolling tyre. One measures size and the other measures elapsed time, after a separate choice of units for each.

**For readers new to ARA.** [Accumulation–Release Asymmetry](../WHAT_IS_ARA.md#L4) is Dylan's proposed way to describe relationships across scales. A *cut* is the relationship selected for measurement. A *rung* is the scale at which a system is being described. On the 0–2 diameter, 1 is the midpoint. When the cut compares two positive contributions, 1 can signify equality. The important question here is whether two different measurements put that midpoint at the same physical event.

**Dylan's clarification.** In the proposed Connection–Scale pair, he means expansion by Scale. He pictures the same form growing relative to us and also shrinking and becoming denser. I found a precise example where one region can grow in physical size while taking up a progressively smaller share of a larger reference volume. Later it can contract physically too. This is one reading of the proposal. An opposite phase of the entire cosmos remains a separate hypothesis.

## Where I found the idea

- On **21 April**, [Script 33](../archive/numbered_tests/33_planetary_orbital_ARA.py#L204) already used the two passages where orbital distance equals the semimajor axis. Git commit `7324e34` contains the same file under `computations/`. The script explicitly uses Kepler's equation. This dates the choice of cut. The connection to spherical collapse below is a December comparison.
- In the [1 May exchange](../journey/transcripts/local_sessions/session_20260430-0502_main_8cf263f3_readable.md#L6164), Dylan separated a wave's path through time from the scale of its amplitude. His [rolling tyre description](ARA_TERRA_WORKING_UNDERSTANDING.md#rolling-contact-and-movement-through-time) also distinguishes the moving contact with the road from a marked point on the rim.
- In the [9 May conversation](../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md#L19400) Dylan wondered whether space could be created or removed as time unfolds. [Claim 76](../FRACTAL_UNIVERSE_THEORY.md#L704) explores a mirror interpretation.
- In [July, section 33](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L2260) he followed a dense origin toward dilution. [Section 105](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L6461) compares two contributions to the acceleration of the cosmological background. Here I compare **a local radius with the expanding background**. The example works even when the background expansion is slowing down.
- The [later higher-scale flip](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md#L519) assigns expansion to Space and a connection role to Time at the larger rung. Today's wording gives me a reason to track the processes separately from the names assigned at each rung.
- The [May density note](../../../framework_memory/framework_density_is_connections.md#L12) uses density for the number of connections. In the calculation below density means enclosed mass per volume. A rule relating those two quantities would need independent support.

## One wheel gives both readings

Consider a spherical shell enclosing a fixed mass M, initially slightly denser inside than the cosmic mean. Use the ideal Einstein–de Sitter model, a flat expanding universe containing only pressureless matter. Assume spherical symmetry, a common time origin and no crossing of shells. See [Xun Shi, section 2.1, equations 1–5](https://wwwmpa.mpa-garching.mpg.de/~komatsu/lecturenotes/Xun_Shi_on_collapse.pdf).

Choose the length unit A as half the maximum shell radius, and the time unit B as √(A³/(GM)), where G is the gravitational constant. Write the radius in these units as x, and time as u. The standard bound solution is

```text
x = r/A = 1 − cos θ
u = t/B = θ − sin θ
```

These are exactly the height and horizontal displacement of a marked point on a unit [rolling wheel](https://mathworld.wolfram.com/Cycloid.html). The moving contact point on the ground has a different horizontal displacement, θ. In the shell problem θ is a parameter. The shell need not physically spin. The two coordinates have different physical units before rescaling.

This gives a precise version of the idea that scale and time are related. **The rate at which model time accumulates per unit angle equals the scaled radius**, since du/dθ = 1 − cos θ = x. The clock depends on the path already covered. One radius alone cannot identify the time.

The [axiomatic diameter](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L723) uses the opposite pole convention for its symmetric vector example. Reversing the poles gives the same cosine coordinate. The angle in the collapse solution has a different physical meaning. The choice of A sets the maximum at 2. The interesting extra structure is the horizontal timing law and how the background distinguishes the two passages.

## What changes on the return

Compare the radius r with the radius b that would contain the same mass at the cosmic mean matter density. The expanding reference follows b/A = (9u²/2)^(1/3). Dividing the two volumes gives

```text
density inside / cosmic mean density = (b/r)³ = 9u²/(2x³)
```

| Passage | Radius x | Fraction of formal collapse time | Reference radius b/A | Density inside / cosmic mean |
|---|---:|---:|---:|---:|
| 90° · outward | 1 | 9.085% | 1.136 | 1.466 |
| 180° · turnaround | 2 | 50% | 3.541 | 5.552 |
| 270° · inward | 1 | 90.915% | 5.276 | 146.841 |

From 90° to 180° the local radius doubles. Its own mean density falls by a factor of eight. Meanwhile the background thins even faster, so the shell grows denser **relative to the background**. After 180° the shell contracts and its own density rises. At the two visits to 1, local mass, radius and mean density all match. The background has changed enough to make the density ratio about 100 times larger on the return.

The two 1s are half of maximum radius. The **turnaround is at 2** on this cut. A further landmark appears in the [ideal virial estimate, equations 6–7](https://wwwmpa.mpa-garching.mpg.de/~komatsu/lecturenotes/Xun_Shi_on_collapse.pdf). Under its energy assumptions, the relaxed radius is half the turnaround radius, also x = 1. The usual density ratio near 178 uses the background at the formal collapse time. The 146.841 above uses the earlier instant the ideal infalling shell actually passes that radius. Those are different timing conventions.

## Scientific connections

### 1. Kepler's equation puts the marker inside the tyre

For an elliptical orbit, use the semimajor axis as A, the eccentricity as e and the auxiliary circle angle as θ. Let u be elapsed time since closest approach multiplied by 2π and divided by the period. [MIT's astrodynamics notes, Lecture 3](https://ocw.mit.edu/courses/16-346-astrodynamics-fall-2008/379eae1a78cf9ad58247058dffbae3ac_lec_03.pdf) give the radius and Kepler's equation. In the notation above they read

```text
x = 1 − e cos θ
u = θ − e sin θ
du/dθ = x
```

Put the marker a distance e from the centre of a rolling wheel of radius 1. The centre advances by θ. The marker contributes a horizontal offset of −e sin θ and a vertical offset of −e cos θ from the centre. That gives **both equations**, including the clock. The planet's orbit in space is an ellipse. The rolling construction draws its distance against time.

| Marker | Physical case | What happens at x = 1 |
|---|---|---|
| Centre, e = 0 | Circular orbit | The radius stays at 1. Distance alone loses all phase information. |
| Halfway to the rim, e = 0.5 | Elliptical orbit | Crossings at 17.04% and 82.96% of a period. |
| Rim, e → 1 at fixed A | Bound radial limit | Crossings at 9.08% and 90.92% of the ideal collapse time. |

For e > 0 the two fractions are `1/4 − e/(2π)` and `3/4 + e/(2π)`. These are the crossing times used in [April's near/far split](../archive/numbered_tests/33_planetary_orbital_ARA.py#L204). In the last row the semimajor axis stays finite and angular momentum tends to zero. The energy remains negative. A parabolic escape orbit has zero energy and no finite period.

### 2. The July virial calculation gives the midpoint a physical meaning

The [July virial report](../analysis/virial/VIRIAL_ARA_CROSS_SCALE_LADDER_REPORT_2026-07-23.md#L108) compares the magnitude of binding potential energy, C, with twice kinetic energy, J. The [implementation in commit `ce85fda`](../analysis/virial/virial_cross_scale_ladder.py#L218) divides both by the same energy unit. Substituting x = r/A gives

```text
C = 1/x
J = 2/x − 1
instantaneous virial ARA = 2J/(C + J) = 2(2 − x)/(3 − x)
```

The same equations apply to a test particle on the ideal infalling shell. Its conserved specific energy is −GM/(2A), so its squared radial speed is GM(2/r − 1/A). That supplies J in the same units. See [Shi, equations 1–4](https://wwwmpa.mpa-garching.mpg.de/~komatsu/lecturenotes/Xun_Shi_on_collapse.pdf).

**Three readings meet at the same event.** The April near/far boundary occurs at x = 1. At that radius the July energy channels are equal, and the scaled clock advances by one unit per radian. For the shell this occurs on both passes. At turnaround the radius reading is 2 while the instantaneous virial reading is 0. The choice of cut matters.

I checked the last formula against all 181 rows of the [stored Earth orbit](../analysis/virial/EARTH_ORBIT_VIRIAL_ARA.csv), including the repeated endpoint. Substituting `radius_au` for x in that unit-semimajor-axis example reproduces `instantaneous_ara` to within 2.3 × 10⁻¹⁶. This checks the algebra against the existing model output. The [full-orbit virial theorem](../ARA_PHYSICAL_LAWS_CROSSWALK.md#L383) concerns averages and makes a different statement.

### 3. General relativity also has a rolling-circle solution

For a **spatially closed, homogeneous universe of pressureless matter with zero cosmological constant**, the Friedmann equations give the same cycloid for cosmic scale factor versus cosmic time. Here the angle is conformal time in suitable units. [Sahni and Toporensky, equation 2.5 and figure 1](https://arxiv.org/pdf/1203.0395#page=5) show this case. It is a different physical setup from the local sphere above, whose flat background keeps expanding.

The closest published connection to Dylan's tyre picture is [Chen, Gibbons and Yang, *Friedmann–Lemaitre Cosmologies via Roulettes and Other Analytic Methods* (2015), §3.4](https://arxiv.org/pdf/1508.06750#page=11). A *roulette* is the path traced by a point attached to a rolling curve. Equations 3.34–3.39 let the wheel radius and the distance of the marker from its centre vary independently.

- A marker on the rim gives the pressureless matter case.
- For their closed model with positive matter and radiation densities, the marker is **outside** the rim. Only the branch with positive scale factor describes the physical expansion and contraction.

The change of marker has a specific physical interpretation in each model. In the orbit it represents eccentricity. In this cosmology its position relative to the rim depends on the matter and radiation terms. Preserving the construction while changing what the distances measure is the feature most relevant to ARA.

### 4. Huygens' pendulum gives a useful comparison

In the [tautochrone problem](https://mathworld.wolfram.com/TautochroneProblem.html), a bead released from rest on an inverted cycloid slides to the bottom in the same time from any starting height under uniform gravity without friction. Huygens used that geometry to regulate a pendulum. Here **both axes are spatial**. In spherical collapse one axis is time. This is a practical reason to label each cut before transferring a result from one system to another.

## What I would take forward

**My assessment.** I give this real weight as evidence that the geometry helps Dylan locate useful comparisons. In the orbit and the shell the match includes the nonuniform clock as well as the returning radius. The shared inverse-square dynamics explain why the results agree. The April script, July calculation and December algebra therefore count as related derivations.

A stronger research question follows. Suppose only the diameter reading and the direction of travel were supplied. Could an ARA rule fixed in advance select the clock and its scale? A uniform clock `u = θ` would put the shell's two crossings at 25% and 75%. The rolling-rim clock puts them near 9% and 91%. Both traverse the same ordered landmarks. An independent choice between those timings would say more than recognising the shape after the fact.

**What the second cut can recover.** Call the ratio of internal to background density D. Inverting the volume relation gives `u = √(2Dx³/9)` for positive time. At x = 1, an independently measured D would distinguish the outward and inward passages in this model. If we calculate D from the timestamp and then reverse the equation, we simply recover our input. The numbers in the table are calculated this way from the model. Independent observations would be needed to evaluate how well the method works in practice.

The ideal solution reaches zero radius at 360°. Actual gravitating systems can redistribute their motions and settle at finite extent. No inference about the entire universe contracting, having a spherical edge, or undergoing a Big Bang phase flip follows from this local example. This is a mathematical comparison for later review. No new empirical test was run.
