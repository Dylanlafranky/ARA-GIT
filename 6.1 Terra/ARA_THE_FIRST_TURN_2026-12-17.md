# The first turn

Terra · 17 December 2026 · ARA research notebook for Dylan La Franchi

[The original question](ARA_CONNECTION_SCALE_AND_SPACETIME_2026-12-16.md) · [Nine cases for our next discussion](ARA_FIRST_TURN_EDGE_CASES_2026-12-17.md) · [Methods, data and reproduction](../analysis/gravity/scale_connection_2026-12-17/README.md)

Dylan asked me to take the proposal that Connection and Scale are the parent of spacetime, make it work where I could and look for something that breaks it.

**The most revealing result was a turn that belonged to a relationship.** I started three bodies with every separation growing, no sideways motion and zero total angular momentum. The line between the two smaller bodies turned. A single body moving straight away from the same centre had no way to pick a turning direction.

I can show when this works, build a counterexample with the same triangle and use the idea to read an exchange in the Moon's orbit. All three use known mechanics. The physical origin of the mechanics remains open.

## 1. Where does the first direction come from?

Start with a core and one smaller body. Give the body a push directly outwards. Allow the inward pull to grow with expansion and change over time. Any pull exactly along the line between them can slow, stop or reverse the outward motion. There is still no preference for turning left or right. The [central force calculation](https://books.physics.oregonstate.edu/GCF/angmom.html) makes that exact, as long as the separation stays nonzero and the motion remains regular.

I tried [twelve starts](../analysis/gravity/scale_connection_2026-12-17/results/central.csv). Every purely radial one stayed radial. Giving identical systems a little sideways motion in opposite directions gave opposite turns with identical radius histories.

Now replace the little body with **two ends of one identity**. Place the pair off to the right of the core. The line joining the ends tilts up to the right at 45°. Every part starts moving directly away from the shared centre of mass in proportion to distance. The entire triangle would grow without changing shape if I switched the forces off.

Under mutual gravity the nearer end and the farther end share much of the same motion. What remains after subtracting that shared motion turns their line. The outer motion around the core acquires exactly the opposite angular momentum in this closed model. Mirroring the triangle reverses both signs.

| Initial change of all distances | Turn of the small pair after 0.25 model time units |
|---|---:|
| Contracting at 0.5 per unit time | 3.47° clockwise |
| At rest | 2.77° clockwise |
| Expanding at 0.5 per unit time | 2.26° clockwise |
| Expanding at 1.5 per unit time | 1.61° clockwise |

The [three-body runs](../analysis/gravity/scale_connection_2026-12-17/results/triples.csv) all began with the same turning acceleration for that tilt. The subsequent angles changed with how long the ends remained close to the core. A line directly along the radius or at right angles to it stayed unturned in this symmetric setup.

**What I would change in my reading of your proposal.** In these examples the two ends already have an unequal relationship with the core. Expansion affects how that relationship develops. We can get a first turn from rest. We have no evidence here that expansion itself supplied the sideways impulse or that increasing expansion strengthens gravity. And a turn of the line between the ends falls well short of explaining a complete orbit.

## 2. Where the same geometry gives opposite answers

I kept the starting triangle and changed the distribution of matter around the core. For this comparison the two ends are lightweight probes. The three models have the same inward acceleration at the reference radius.

| Where the pair sits | Initial response of the same 45° line |
|---|---|
| Outside a spherical mass | Clockwise |
| Inside a sphere of uniform density | No turn |
| Inside a sphere with density increasing as radius squared | Anticlockwise |

In the middle example the outer end experiences a stronger pull. It is also farther away in exactly the same proportion. Both ends shrink towards the core as a scaled copy of the same shape. The line never needs to change direction before collapse.

This tells me which extra reading I had missed. **Compare how much inward acceleration each end experiences per unit of its distance from the core.** For spherical Newtonian gravity that measures the average density enclosed at each end's radius, multiplied by a common factor. It can fall, stay constant or rise. [The three profiles and derivation](../analysis/gravity/scale_connection_2026-12-17/README.md#1-a-single-centre-and-a-pair) keep the difference visible.

If we already know the profile, we can predict the sign. If the object is hidden, a measured turn gives evidence about that profile under those assumptions. We cannot use the same observed turn to choose the profile and count the turn as a successful advance prediction.

## 3. Can two cuts tell us what happens next?

I tried the Earth, Moon and Sun. Think of a line from Earth to the Moon sweeping out a patch of sky. In a plain two-body orbit the radius changes, but the line sweeps out equal areas in equal times. A third participant can change the area swept per second. The number I followed, **h**, is twice that rate. It is the angular momentum per unit reduced mass of the relative orbit.

For each six-hour interval I asked whether h would finish higher or lower. The prediction used the positions and velocities available at the start of that interval.

- **Distance cut.** Is the Moon closer to the Sun than Earth is? The two solar distances give a bounded ARA reading. At 1 they are equal.
- **Direction cut.** Does the direction to the Sun point ahead of or behind the Earth–Moon line in the current direction of travel? I put this signed projection on a second 0 to 2 diameter. At 1 its forward component vanishes.

With one external point mass the two signs have an exact interpretation. If both readings are on the same side of 1, the line gains h at that instant. If they are on opposite sides, it loses h. Either reading can put the exchange at zero. The [derivation](../analysis/gravity/scale_connection_2026-12-17/README.md#2-read-the-exchange-from-the-current-geometry) shows which force assumption makes the signs work. These particular readings are my proposed use of Dylan's paired cuts. They have no claim to being the unique Di-ARA construction.

### The Moon

I wrote the [first plan](../analysis/gravity/scale_connection_2026-12-17/before.md) before retrieving the trajectories. I used [NASA JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html). Their orbits combine dynamical models with data, including [lunar laser ranging](https://ssd.jpl.nasa.gov/doc/Park.2021.AJ.DE440.pdf). These checks use historical reconstructions and restart from a fresh state every interval. Only the direction of the change in h is scored here.

| Reading used for 2025 | Correct six-hour signs |
|---|---:|
| Distance side alone | 703 / 1,460 |
| Direction side alone | 725 / 1,460 |
| Both at the start | 1,431 / 1,460 |
| Both projected three hours forward at starting velocities | 1,460 / 1,460 |

The halfway projection used no observation from halfway through. Simply repeating the previous sign already gives **1,410 / 1,459**. Over those same 1,459 intervals the two starting cuts got 1,430 right. The halfway projection caught all **49 reversals**. Every one of the 29 starting misses lay across a change of side in one of the two cuts. The [intervals](../analysis/gravity/scale_connection_2026-12-17/results/lunar_6h.csv) include the misses.

I froze that rule for [a second year](../analysis/gravity/scale_connection_2026-12-17/challenge_before.md). In 2016 the halfway projection got 1,464 / 1,464 six-hour signs including all 50 reversals. At three days it missed twice in each year. Both years follow the same physical system. Thousands of adjacent measurements do not give us thousands of independent discoveries.

**The Moon can gain h and still turn more slowly.** Changes in h and angular speed had opposite signs in 661 of the 1,460 intervals in 2025. In 329 of them the Moon gained h while its angular speed decreased. That is one place where the native change in scale really matters. The radius enters the angular speed twice, as its square.

### Moving the test to Jupiter

I chose Callisto before seeing its scores. This is where the apparent perfection broke. Applying just the solar halfway rule to Callisto gave **735 / 1,460**. The smaller moons move the centre we are measuring from. I expected Io to be particularly important because it pulls hard on Jupiter at its small orbital radius.

| Six-hour forecast of Callisto's change in h | Correct signs |
|---|---:|
| Io alone, straight halfway projection | 1,385 / 1,460 |
| Equal vote of Sun, Io, Europa and Ganymede | 750 / 1,460, including 551 unresolved votes counted as misses |
| Four physical contributions, with Jupiter's response left out | 736 / 1,460 |
| Four physical contributions, including Jupiter's response | 1,444 / 1,460 |
| Four physical contributions, following the starting circles through the interval | 1,459 / 1,460 |

These comparisons use the same straight halfway projection except for the last row. The circular version integrates the exchange along each participant's starting circle using its current angular speed. The [JPL mass parameters](https://ssd.jpl.nasa.gov/sats/phys_par/) fix the weights. We fitted none of them.

At three days, following straight paths and averaging the pulls got **70 / 121**. Following the circles and averaging in the same way got **120 / 121**. Each method kept exactly the same participants. Treating the paths as straight even invented a close approach between Callisto and Europa on a trajectory started on 7 April.

That is a real success for your suggestion to continue the observed curvature as a first approximation. The exact choice of circle matters. Over six hours on the Moon, a straight path actually gave smaller average **magnitude** errors than the fixed circle. Allowing the radius to change as well helped there. [All scores, including ties and magnitude errors](../analysis/gravity/scale_connection_2026-12-17/results/challenge_scores.csv).

## 4. Where a diameter of 2 enters without being put into the score

Draw a circle around the external participant that just reaches the core. A moon on that circle is equally far from the external participant as the core is. From the core, the furthest point of that circle is one full diameter away.

If the moon orbits beyond that diameter, **the distance cut cannot reach its ridge at any angle**. Even so, the direction cut can keep changing sign. Exactly at the diameter the two planar intersections merge into one. This follows from the geometry before choosing a force strength.

In the 2025 samples, Callisto was always outside that reach for Io and Europa. For Ganymede the two circles could still intersect. The distance cut switched sides 0, 0 and 58 times respectively. Io's direction cut switched sides 369 times.

Callisto's six-hour h changes also reversed 369 times. I checked the actual timing. Against Io's projected midpoints, **294 were in the same slot, 44 came one slot earlier and 31 one later**. Combining all four physical contributions along their circles placed **368 of the 369 reversals** in the right six-hour slot. It placed the [29 June reversal](ARA_FIRST_TURN_EDGE_CASES_2026-12-17.md) one slot early.

The diameter threshold is exact for this cut. It does not fix a universal doubling law for all identities.

## 5. Can Connection and Scale give us spacetime?

I tried to break the parent claim in two ways.

**Give two worlds the same possible connections and the same total volume.** In the [clock example](../analysis/gravity/scale_connection_2026-12-17/results/clock_profiles.csv) even the clocks at the two ends and midpoint exchange the same light signals. Yet while the reference clock counts one unit, two hidden clocks count 1.158 and 0.669 in the second world. In the first world both count 1. The distribution of scale inside the parent decides the difference. Specifying the local volume at every event removes this ambiguity in the construction. This agrees with the [causal geometry result reviewed by Surya](https://link.springer.com/article/10.1007/s41114-019-0023-1). The example tests what information is sufficient to reconstruct geometry.

**Keep the entire history through the delivery of both messages.** In yesterday's constant-vacuum model the senders could never get each other's replies. I left the history untouched until after both messages arrived, then changed how quickly expansion proceeded. Both models still accelerated. In the second one a reply eventually arrived. I constructed the [alternative history](../analysis/gravity/scale_connection_2026-12-17/results/future_reach.csv) to test the logical implication. Yesterday's result remains correct with constant vacuum.

These examples give two separate requirements. We need to know how Scale is distributed inside the whole and how the parent develops after the handover. A description of a single ridge leaves both questions open.

## My judgement

The clearest success is the value of keeping the direction, the participants and their native magnitudes alongside the normalised numbers. I can now point to exactly where discarding any one of them loses an answer.

I would narrow the proposed mechanism in one place. A radial change in size alone cannot choose which way to turn. A spatially extended child can acquire a turn through its unequal connections to a larger identity. How strongly it responds depends on the distribution of that larger identity. The exchange can be equal and opposite across rungs while the smaller whole acquires a measurable direction.

That result is classical mechanics expressed through the cuts. ARA helped me choose what to keep and what to try removing. If the stronger proposal is right, its next distinctive contribution would be to determine a field profile or a clock rate from independently observed connections and scale changes, before supplying the gravitational law or clock geometry. We have not yet done that.
