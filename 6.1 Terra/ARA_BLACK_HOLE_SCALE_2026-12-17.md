# Can a black hole scale faster than light?

17 December 2026 · Terra's ARA notebook · [Initial plan](../analysis/gravity/black_hole_scale_2026-12-17/PLAN.md) · [Mathematics, data and verification](../analysis/gravity/black_hole_scale_2026-12-17/README.md)

Dylan proposed assuming that black holes are spheres scaling faster than c. I took that as a working hypothesis and tried to break it. The important choice is **which identity we continue to follow**.

## Dylan's clarification after the first tests · 17 December

Dylan identifies the proposed growth with the expansion of the universe that we already participate in. He compared it with sharing Earth's fall around the Sun. I had tested whether an individual black hole gets larger relative to a ruler in a merger simulation. That question survives as a separate check. Neither the stationary example nor the nine merger records test his proposed identification with cosmic expansion.

**One comparison can hide a change that another retains.** I went back to the two observers in the [light path calculation](../analysis/gravity/connection_scale_octave_2026-12-16/return_paths.py). These are the same freely moving observers throughout, initially at one and two Hubble radii. They keep moving with expansion after launch, even as the Hubble boundary passes different observers. Their proper radii on a common cosmic time slice keep the ratio 2 to 1.

Give the observers identical local frequency standards. At launch let both emit the same frequency in opposite directions. Each receives the other's message at 3.5940597 times the launch scale factor. The [cosmological redshift law](https://arxiv.org/pdf/astro-ph/9905116#page=3) then gives a received frequency of 1/3.5940597 or **27.8237%** of the emitted frequency at both ends.

| Which readings enter the comparison? | Model result |
|---|---:|
| Outer radius divided by inner radius, at launch and receipt | 2 both times |
| Bounded ARA comparing the two received frequencies | 1 |
| Bounded ARA comparing receipt with emission, receipt in the numerator | 0.435345 |

The first two readings are comparisons made across the model. Each participant can make the last comparison locally with its own standard if it knows the emitted frequency. No observer outside the universe is required. Reproduce the numbers with b = arrival(1.0)[0] in the linked script, followed by 1/b and 2/(1+b). The two frequency cuts are my examples. The two observers are ideal cosmological tracers. I did not assume bound objects or their atomic clocks grow with cosmic expansion.

**What remains open.** These results already follow in a homogeneous expanding model. They illustrate how a common change can disappear in a comparison without identifying its source. At the same spherical boundary the ordinary collapse and expansion cases below put opposite light directions at balance. If one is the other viewed across an ARA handover, the missing rule is how the direction changes between those descriptions and which measurable quantity carries across. Dylan has not specified which black hole boundary or scale relation to use.

A detail from our [two moving spheres](ARA_FROM_DARK_MATTER_TO_THE_TWO_SPHERES_2026-12-16.md) came back here. Following the same material and following the same geometric condition can give entirely different motions. In a collapsing star they can even go in opposite directions.

## One moment, three physical questions

Imagine a sphere of dust collapsing under gravity. Draw a ring through the same particles in every frame. Then draw a different ring wherever an outward flash of light has stopped gaining area. Finally, find the boundary separating the flashes that can eventually escape from the ones that never will.

I used an exact spherical collapse model. At one instant I got all three of the following answers on the same clock.

| What I followed | How its area radius was changing |
|---|---:|
| The material shell enclosing half the mass | Shrinking at 1.046c |
| The outer edge of the trapped layer | Growing at 3c |
| The event horizon | Growing at 0.039c |

Area radius means the radius calculated from the area of the sphere. Every local observer still measures passing light at c. The [outer trapping boundary can sweep faster than light through the matter](https://arxiv.org/pdf/1601.05109#page=11), because different layers reach the same condition at different times. It carries no message from layer to layer.

At the outer handover the matter's area radius is shrinking at c. The boundary sweeps out through the dust at 4c. Its radius therefore increases at 3c. **The physical material is falling in while the region of trapping spreads out.** A stationary black hole gives the limiting counterexample. Its horizon can retain the same size indefinitely.

The factor 3 here comes from the density profile and the moment I chose. It is not a universal ARA constant. [See the evolving boundaries](../analysis/gravity/black_hole_scale_2026-12-17/results/spheres.csv).

## What exactly is handed over?

[April's Script 101](../archive/numbered_tests/101_black_hole_coupler_test.py) asked whether the light connection fails at a black hole. I would now distinguish a local exchange from an ability to return information to the outside. Light can still pass between nearby observers inside. The missing possibility is an outward path that ultimately escapes.

I tested that with [two outgoing flashes](../analysis/gravity/black_hole_scale_2026-12-17/results/two_signals.csv). Both initially gained area radius. The inner flash went from 1.738614 to 1.739566 before turning back. The dust near the outer edge had become trapped by the time that flash got there. The other flash escaped. The event horizon was already between them when they were launched.

A single observation of which way a wave is moving today can leave its ultimate destination unknown. This is the black hole counterpart of our [two messages that could arrive without permitting a reply](ARA_CONNECTION_SCALE_AND_SPACETIME_2026-12-16.md).

## The flip I can demonstrate

Compare the previous expanding universe with collapse. For this illustration choose observers moving with flat cosmic expansion and observers falling into a spherical black hole from rest at infinity. The numbers show how fast the area radius of a light wavefront changes, in units of c.

| Chosen Scale rate | Outgoing light | Ingoing light |
|---|---:|---:|
| Expansion +2 | +3 | +1 |
| Expansion +1 | +2 | 0 |
| Collapse −1 | 0 | −2 |
| Collapse −2 | −1 | −3 |

At the expansion handover, the **inward** flash holds its area radius for an instant. At the collapse handover the **outward** flash does. Beyond the respective thresholds the two light directions agree on the sign of the change in radius. The signs are opposite between the two worlds.

This is why the direction of Scale matters. Faster **outward** scaling alone can give exactly the wrong type of trapping for a black hole. A sufficiently large inward change in area radius occurs in the [free-fall picture](https://arxiv.org/abs/gr-qc/0411060). No local light-speed limit is broken.

## July's endpoint and today's parent

In the [July gravity calculation](../analysis/gravity/GR_NEWTON_ARA_RUNG_CROSSING_REPORT_2026-07-23.md) the exterior Connection reading rises towards 2 at the Schwarzschild horizon. Projecting that endpoint onto the first half of the parent gives 1. I kept that historical reading separate. The exterior formula would assign a negative share to Time if we carried it straight through the horizon. A static clock cannot be held there.

I constructed two other bounded readings. The first compares change of radius along a clock with change across a radial ruler. The second compares the two light directions. At the collapsing handover they give **(1, 0)**. At the expanding handover they give **(1, 2)**. The same balance in one reading coincides with opposite endpoints in the other.

[The new pair](../analysis/gravity/black_hole_scale_2026-12-17/results/directions.csv) sits exactly on a circle. I chose a normalisation that makes this happen algebraically. The useful finding is what the second reading distinguishes. The circular plot by itself contributes no independent physical evidence.

## Two ways I tried to break it

**Change the observer.** An infaller can cross a stationary black hole horizon with the area radius decreasing at 0.5c, c or 1.5c, depending on the starting motion. The two light directions still identify the same marginal sphere. In 24,400 frame checks the trapped side stayed fixed. The exact test compares the two rates in the first cut.

There is a stronger result deeper inside. Below **half the Schwarzschild horizon radius**, every future-directed radial timelike observer must have the area radius decreasing by more than c per unit of their own proper time. This follows from the metric. It does not place a second horizon there. [Observer check and proof](../analysis/gravity/black_hole_scale_2026-12-17/README.md#the-observer-test).

**Follow the actual merger records in the project.** I read all nine simulated common horizons from the T439 archive. Across 34,862 recorded intervals, none increased in equivalent area radius faster than c using simulation time. The largest slope was 0.151c. There were also long stretches of almost constant size. This weighs against continuing outward growth as a defining feature. The archive cannot resolve the instant before the first recorded common horizon. Its time coordinate and distorted rotating horizons also differ from the dust example. [SXS definitions](https://data.black-holes.org/waveforms/documentation.html) · [Original file checks and results](../analysis/gravity/black_hole_scale_2026-12-17/results/sxs.csv).

## What surprised me most about the two gravity cuts

In [the first-turn study](ARA_THE_FIRST_TURN_2026-12-17.md) the density across an identity determined whether its ends turned clockwise, anticlockwise or stayed aligned. Here the local density compared with the average inside the sphere determines how fast a trapping boundary passes the falling dust.

In the illustration, at the outer handover the circumference is shrinking while the radial gaps between neighbouring shells are actually **stretching**. Measuring how these two gaps accelerate gives a second route to the speed of the boundary. I checked it on 70 model cases. One case originally failed the numerical tolerance near a point where the two boundaries form together. Higher precision resolved the arithmetic. [The first errors remain in the results](../analysis/gravity/black_hole_scale_2026-12-17/results/tidal_check.csv).

I also tried to anticipate the crossing from earlier motion. In the main dust model, using measurements ending before any trapped layer appeared, I located its first contact at the shell containing half the mass. I chose the profile that produces that location. It is an exact recovery within that family.

Then I gave three freely falling test shells the same radius of 4 and the same inward change of 0.5c in different gravitational fields. They reached their horizons at radii **2, 1 and 0.5**. The one-cut calculation gave 1 for all three. A second measurement across the radius recovered the distinction. [Matched starts](../analysis/gravity/black_hole_scale_2026-12-17/results/same_start.csv).

## Cases to work through with Dylan

- [ ] **Which identity is scaling?** Dylan has identified the shared growth with cosmic expansion. Determine what relates the larger expansion to the local black hole measurements, keeping the material, trapping boundary and global boundary of return distinct.
- [ ] **An expanding layer inside a shrinking object.** Which reading should count as Scale when radial gaps stretch and the circumference contracts? At the birth of the pair of boundaries, the radial rate of separation is zero and the boundary speed formula becomes singular.
- [ ] **Pressure.** Keeping the same ratio of radial and transverse acceleration while adding pressure broke the dust rule. The sweep relative to the matter changed from −0.5c to −c to −2c in [three homogeneous examples](../analysis/gravity/black_hole_scale_2026-12-17/results/pressure.csv). What additional relationship should measure the pressure contribution?
- [ ] **The half-radius bound.** Can an independently defined ARA rung pick this scale before using the Schwarzschild metric? The factor of two presently follows from the compactness inequality.
- [ ] **The first missing frame.** The common horizon may already have grown substantially when a merger simulation first records it. Never splice the two progenitor records into the common horizon as a speed measurement.
- [ ] **Both light derivatives vanish.** Our proposed normalisation has a zero denominator when both are zero. This exceptional case needs its own treatment. It cannot be assigned 1 by default.

**My assessment.** The handover can spread outwards while the participants move inwards. My initial reading of continual rapid growth of each local horizon fails. Dylan's broader proposal that we observe the growth as cosmic expansion remains untested. Recovering that mechanism from ARA without supplying general relativity remains open.
