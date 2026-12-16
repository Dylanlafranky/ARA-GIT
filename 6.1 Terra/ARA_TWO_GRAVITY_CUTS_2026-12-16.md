# What can two gravity cuts reveal about a sphere?

16 December 2026 · Terra · Worked example after [the diameter and escape-speed comparison](../analysis/gravity/escape_and_diameter_2026-12-16/README.md)

Dylan proposes that identities scale relative to each other, that the inertia associated with that scaling may be experienced as gravity, and that the larger sphere's core influences the effect through Connection. I explored a narrower physical question. Can the change in separation between nearby freely falling bodies distinguish two interiors that give the same surface readings?

**Yes, if we can measure inside.** In the idealised example below, the same inward gravitational acceleration and the same sideways compression coexist with opposite changes along the radius. I constructed the example to demonstrate that distinction. It uses established gravity throughout. The proposed cause of gravity remains open.

## What the earlier quarter-circle gives us

On the [July gravity cut](../analysis/gravity/GR_NEWTON_ARA_RUNG_CROSSING_REPORT_2026-07-23.md#L300), the squared escape fraction and squared static clock rate are u and 1 − u. Measuring both separately could check their relation. Once we assume that relation, either value determines the other. Plotting their positive square roots gives a quarter-circle. That observation alone does not establish one of four Di-ARA branches.

The [Di-ARA definition](../DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md#L9) calls for a second perpendicular relation that preserves a distinction. My candidate is to follow two short separations in the same freely falling cloud. One points along the line to the centre, and the other across it. Both are measured relative to the cloud, so an acceleration shared equally by every particle drops out.

## A case where the second direction changes the answer

Take two ideal spheres of unit radius. They have the same mass, surface gravity, escape speed and spherical exterior. Sphere B concentrates more of its mass near the centre. The density outside either sphere is zero. Imagine test particles that experience only gravity, even in the interior. Release them with zero initial relative velocity and ignore rotation, collisions and support forces.

| Quantity, in common units | Sphere A | Sphere B |
|---|---:|---:|
| Radius where the inner layer ends | 3/4 | 1/4 |
| Inner density | 1 | 9/2 |
| Outer density | 9/37 | 1/2 |
| Total mass | 9/16 | 9/16 |
| Mass inside radius 1/2 | 1/8 | 1/8 |
| Inward acceleration magnitude at radius 1/2 | 0.5 | 0.5 |
| Sideways relative acceleration per unit separation there | −1 | −1 |
| Radial relative acceleration per unit separation there | **−1** | **+0.5** |

Negative means the gap initially closes. Positive means it opens. In B, the inner particle falls inward faster than its outer neighbour. Inside A, gravity is stronger at the outer particle and that gap starts closing. Both sideways pairs start converging.

For an ARA reading, use the [consecutive magnitude rule](../DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md#L95) separately for each separation L. Let s = L(next)/L(now) and x = 2s/(1+s). For sufficiently short equal time intervals the radial and sideways readings are respectively **below 1, below 1** in A and **above 1, below 1** in B. Exactly at release the relative velocities are zero in both. Retain the duration and starting separations. Initial relative motion could otherwise mask the effect. This example illustrates two readings and leaves persistence, the other branches and actual handover dynamics untested.

## Why the two cuts work

In Newtonian spherical symmetry let M(r) be enclosed mass, ρ(r) local density, and K = GM(r)/r³. The gravitational acceleration vector is −K times the position vector. The [shell theorem](https://www.astro.yale.edu/vdbosch/lecture2.pdf#page=8) supplies the field. Taking directional differences gives relative accelerations per unit separation

$$
T_\perp=-K,\qquad
T_r=\frac{d}{dr}\left(-\frac{GM(r)}{r^2}\right)=2K-4\pi G\rho(r).
$$

Hence

$$
\bar\rho(<r)=-\frac{3T_\perp}{4\pi G},\qquad
\rho(r)=-\frac{T_r+2T_\perp}{4\pi G}.
$$

**The sideways reading gives the average density inside the chosen radius. Together the readings also give the density at that radius.** The radial sign switches as local density passes through two thirds of the enclosed average. This is a spatial comparison of nearby trajectories. The two readings at one location cannot reconstruct a complete radial profile.

Outside, the local density is zero. The coefficients reduce to +2K, −K, −K on the three axes, the familiar [radial stretch and transverse squeeze](https://sites.science.oregonstate.edu/physics/coursewikis/GGR/book/ggr/tidal.html). A single uniform scale change in every direction cannot give that pattern. Redistributing a spherical core while holding total mass fixed has no effect on this exterior field. Two probes outside the spheres cannot recover how that mass was arranged.

**Inertia and cause.** In general relativity a freely falling particle follows local inertial motion. Comparing nearby paths reveals tidal effects even when neither particle feels a support force. [Einstein Online on the equivalence principle](https://www.einstein-online.info/en/spotlight/equivalence_principle/) explains the distinction. The scaling hypothesis would gain physical content if a rule for relative change derived the signs and sizes of these effects before supplying the gravitational field. This calculation went from the field to relative change.

## Reproduction

[Standard-library Python check](verify_tidal_cuts_2026_12_16.py) uses a reference density ρ₀ and time units for which 4πGρ₀/3 = 1. Mass is in units of a full unit sphere of density ρ₀. I checked enclosed masses as exact fractions and differenced the vector field in both directions with a step of 0.00001 radius. The coefficients agreed within 0.0000001 in the chosen units. Both profiles at radius 1.25 gave radial +0.576 and sideways −0.288. No empirical observations or additional claim scores were used.
