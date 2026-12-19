# Gravity as an expression of Scale

19 December 2026 · Dylan's clarification and Terra's mathematical reading · Open hypothesis

[Connection and Scale](ARA_CONNECTION_SCALE_RESEARCH.md#L417) · [Information hierarchy](Information_Hierarchy_2026-12-19/README.md) · [Two gravity cuts](ARA_TWO_GRAVITY_CUTS_2026-12-16.md)

**First measurement without gravity, 19 December.** [T499](../analysis/connection_scale/T499_connection_without_gravity/README.md) compares two gauge readings with an independent ultrasonic receiver and tests pressure disagreement across matched valve and pump conditions. The measurement described valve switching well on one rig. It did not consistently identify the stronger nearby pulse or better pump condition. Keep transmission strength, quality of switching and link count separate.

> Gravity is the expression of scale and influenced by connection amount within that scale. The less information variance, the more connections.
>
> — Dylan, 19 December 2026

This makes the proposed direction clearer. In Dylan's account, Scale is expressed through the gravitational behaviour we observe. How much Connection is maintained within that scale influences the result. The second sentence proposes a way to investigate the internal Connection before measuring gravity. The wording leaves the mathematical form, the direction of any feedback and the meaning of variance open.

## What has to be specified before Connection?

**Dylan’s clarification after T499.** Information comes first. Participation / Relationship comes second. Connection depends on both. I read “before” here as dependence within the [hierarchy](Information_Hierarchy_2026-12-19/README.md). The order in physical time remains open.

**Terra's reading.** Identify which information can be distinguished. Specify what the participants share or exchange, and keep both their relative contributions and the amount involved. Then ask what independently observed response would confirm how they are connected. These are three roles. Two participants and the trace of their exchange can supply them. A third physical participant is optional.

This extends the [earlier distinction between a connection and its current activity](ARA_WHAT_A_CONNECTION_KEEPS_2026-12-16.md#L5). A closed valve can remain part of a circuit while no fluid crosses it. The [axiomatic](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L327) already preserves the amount separately from the normalised shares. The [spring example](ARA_RUNG_POSITION_AND_PARTICIPATION_2026-12-18.md#L13) shows the complementary question of how a fixed total is divided.

**A check against the saved hydraulic readings.** For each of 12 cooler and accumulator combinations, start with the median readings for valve grade 73 and severe pump leakage. Compare each change separately against that same starting condition. The entries below are medians of those 12 within-setting changes.

| Change | Pressure disagreement V | Flow at FS1 (L/min) |
|---|---:|---:|
| Improve valve switching to 100, keep severe leakage | −0.004742 | +0.039 |
| Remove pump leakage, keep valve grade 73 | +0.000166 | +0.301 |

In every combination the larger absolute change in V accompanied the valve change. The larger change in FS1 accompanied the pump change. Comparing the two routes into the same improved final condition gave the same ordering. These comparisons reuse the same four conditions. They are one retrospective observation on a single rig with a fixed operating order. [Cycle data](../analysis/connection_scale/T499_connection_without_gravity/results/extra_cycles.csv) · [Reproduce the paired comparisons](../analysis/connection_scale/T499_connection_without_gravity/compare_participation.py)

The pressure relationship and the amount moving through a sensor distinguish different changes. I would treat FS1 as one candidate for expressed participation on that flow path. Neither reading counts connections. The original [T499](../analysis/connection_scale/T499_connection_without_gravity/README.md) pump result still limits the idea that low pressure disagreement alone indicates better transfer.

## What information varies?

The May notes on [density as maintained connections](<../ARA Theory Library 2026-12-03/09_Historical_AI_Memory/Historical_dates_vary/framework_density_is_connections.md#L10>), [matching composition](<../ARA Theory Library 2026-12-03/09_Historical_AI_Memory/Historical_dates_vary/framework_composition_match_vs_shape.md#L13>) and [coupling across rungs](<../ARA Theory Library 2026-12-03/09_Historical_AI_Memory/Historical_dates_vary/framework_coupling_distance_decay.md#L9>) give three antecedents. They ask how many links persist, what the participants share internally and how the strengths change with relative scale.

My first reading is **differences among participants on a comparable cut within one parent**. A second possibility is variation over time in the relationship they maintain. These differ. Two moving participants may each vary widely while keeping the same separation or phase relation. That fits Dylan's earlier [“keep each other relative”](ARA_WHAT_A_CONNECTION_KEEPS_2026-12-16.md#L5) account. A common input can also make two unconnected records look alike.

I would specify the parent boundary, rung, orientation, window and measured attribute before interpreting a spread. For complementary phases, compare one with the declared reverse of the other if that is the physical relationship proposed. A pair constructed from a single reading and its exact complement has guaranteed agreement after reversal. It cannot independently confirm a connection.

## One exact result already inside the geometry

The [hydrogen work](../analysis/hydrogen/T498_hydrogen_family/README.md#L85) uses twice the squared height of the unit semicircle. Call this reading $H(x)$ here. Keep it distinct from Te-ARA's full allocation of 2.

$$
H(x)=2x(2-x)=2[1-(x-1)^2].
$$

Take comparable child readings $x_i$ between 0 and 2 with equal weights. Let $m$ be their average and $V$ their population variance, the mean of $(x_i-m)^2$. Expanding the square gives

$$
\overline{H(x_i)}=2[1-(m-1)^2]-2V=H(m)-2V.
$$

The gap between evaluating the curve at the average and averaging the children's curve readings is exactly **twice their variance**. A parent calculated by some other aggregation need not be at $m$. This example uses a mean explicitly.

| Child readings | Mean position | Variance | Mean of the children's H |
|---|---:|---:|---:|
| 0.5 and 1.5 | 1 | 0.25 | 1.50 |
| 0.9 and 1.1 | 1 | 0.01 | 1.98 |
| 0.1 and 0.1 | 0.1 | 0 | 0.38 |

At a fixed mean, less spread always gives a higher average on this curve. At a different mean, even zero spread can coexist with a low reading. This separates **where the group sits** from **how tightly its children cluster**. The variance here is across child positions. In the hydrogen calculation the variance was of a particle count over repeated preparations. The two use the same quadratic geometry with different physical questions.

**Does this count connections?** An independently observed network is needed to answer that. For example, suppose a link requires positions within 0.15 of one another. The four readings 0.8, 0.8, 0.8, 1.6 give three qualifying pairs. The readings 0.9, 0.9, 1.1, 1.1 give only two. Both means are 1, yet the variance falls from 0.12 to 0.01. This deliberately simple rule illustrates why the number of links and their combined strength deserve separate measurements. The threshold is an example I chose, with no claim that ARA specifies it.

## Which gravitational reading would reveal the difference?

In the [two-planet analysis](../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L11), Terra used the distance from the centre $r$ as one expression of Scale and $g/r$ as a candidate for Connection. Multiplying the two returns $g$ by construction. This leaves the proposed mechanism untested. An independent estimate of Connection from the participants would change what we could ask.

The [two-interior example](ARA_TWO_GRAVITY_CUTS_2026-12-16.md#L15) already distinguishes two possible answers. At half-radius the spheres have equal enclosed mass and the same inward acceleration of 0.5. In one sphere the material inside that cut is uniform. In the other it is layered. The radial response of neighbouring falling particles is −1 in the first and +0.5 in the second, in the example's units. Their separation initially closes in one and opens in the other.

Under the [existing spherical model](ARA_TWO_GRAVITY_CUTS_2026-12-16.md#L33), subtracting the sideways response from the radial response gives

$$
T_r-T_\perp=4\pi G[\bar\rho(<r)-\rho(r)].
$$

This measures a local density contrast. It does not measure the variance of information, and the calculation already follows from ordinary gravity. It points to a useful choice of observable. The same overall pull can conceal differences in how the pull changes across a neighbourhood.

**What I would keep for a test.** Fix a parent and a comparable scale. Estimate information spread and count separately observed transfers or sustained links without using gravity to define either. Decide beforehand whether the prediction concerns the inward pull, its spatial change or both. Compare with the ordinary prediction from the mass distribution. If the connection count simply restates mass density, agreement would establish a translation. An additional prediction requires a case where the two explanations expect different measurements.
