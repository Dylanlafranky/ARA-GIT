# T493 · Reading a gravity assist from its curve

18 December 2026, Brisbane · Dylan proposed reading velocity, gravitational strength and a possible flow between scales from a slingshot. Terra chose the two encounters and the measurements. [Research notebook](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>) · [Original plan](PLAN.md) · [Follow-up plan](PLAN_B.md) · [Calculations and sources](METHOD.md)

**We could recover Earth's gravitational strength and estimate the direction and size of the exchange.** Three incoming positions, each a minute apart, gave estimates of Earth's gravity parameter within 0.04% of the published value on both passes. The two spacecraft left with nearly their original Earth-relative speeds. Relative to the Sun, Juno sped up and BepiColombo slowed down.

![The two Earth flybys with their velocity arrows and circular arcs](flybys.png)

Read each row from left to right. On the left the dots mark the incoming and outgoing positions. On the right all the arrows start at zero. The coloured curves follow their tips. The dashed part completes the circle calculated from the three inbound positions. The two drawings in each row use the same orientation. Each row uses its own flyby plane. [Figure code](figure.py)

## Two encounters with the same Earth

The known cases are [Juno on 9 October 2013](https://science.nasa.gov/earth/earth-observatory/getting-a-little-boost-from-home-82713/) and [BepiColombo on 10 April 2020](https://www.esa.int/fi/articles/about-us/directorates/operations/why-is-bepicolombo-back). I knew the directions of their speed changes. I fixed the procedure before retrieving the [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) vectors. The vectors describe mission trajectories estimated using dynamics and tracking. This is a reconstruction from those solutions. It gives two encounters, regardless of the number of samples.

I compared each craft at the same distance from Earth's centre on arrival and departure, about 100,000 km. The three positions were available 147 minutes before Juno's closest approach and 310 minutes before BepiColombo's. The departing trajectory and JPL's craft velocity columns were reserved for comparison. The energy calculation also needed Earth's velocity around the Sun.

| Measurement | Juno | BepiColombo |
|---|---:|---:|
| Closest distance from Earth's centre | 6,932.5 km | 19,064.1 km |
| Approximate acceleration there | 8.29 m/s² | 1.10 m/s² |
| Earth-relative speed on arrival | 10.76597 km/s | 4.88268 km/s |
| Earth-relative speed on departure | 10.76596 km/s | 4.88246 km/s |
| Predicted bend in heading | 40.467° | 65.745° |
| Bend from Horizons | 40.486° | 65.779° |
| Error in the full outgoing direction | 0.024° | 0.033° |
| Speed change relative to the Sun | **+3.969 km/s** | **−4.849 km/s** |
| Predicted solar orbital energy change | +147.64 MJ/kg | −134.86 MJ/kg |
| Change using the two Horizons states | +147.94 MJ/kg | −134.37 MJ/kg |

**The weaker pull produced the larger overall turn.** BepiColombo was moving much more slowly. At closest approach Juno's path was curved more tightly at that instant. BepiColombo accumulated a larger change in heading over the whole passage. The incoming speed, geometry and pull all matter. The chosen distances are finite, so comparisons with published speeds far from Earth need the same endpoints and reference frame.

Both passes met the [original numerical targets](PLAN.md) for this model. Supplying the published Earth gravity parameter instead of estimating it reduced the outgoing direction errors to 0.015° and 0.014°. The three-position calculation uses ordinary Newtonian gravity. The ARA question suggested which relationships to measure. [All cases and sensitivities](scores.csv)

## Where the circle is

A slingshot has an open path in ordinary space. Draw each velocity arrow from the same origin. In the two-body inverse-square model the tips follow a circle, the **Kepler velocity hodograph**. The zero of velocity sits outside the circle for a hyperbolic pass. See [Butikov's explanation](https://butikov.faculty.ifmo.ru/Hodograph.pdf) and the [University of Virginia's Kepler notes](https://galileoandeinstein.phys.virginia.edu/7010/CM_15_Keplerian_Orbits.html).

I used the incoming triple to calculate the centre, plane and radius of that circle. I left them fixed while checking all later tabulated velocities up to the return boundary. The check measures distance to the circle in three dimensions. The drawing shows the projection only.

| Follow-up diagnostic | Juno | BepiColombo |
|---|---:|---:|
| Predicted velocity circle radius | 3.850 km/s | 2.752 km/s |
| Later velocity samples | 1,768 | 3,725 |
| Median distance to circle, as % of radius | 0.117% | 0.056% |
| Largest distance, as % of radius | 0.151% | 0.106% |
| Arc swept around the circle's centre | 209.44° | 211.26° |

The tip can travel over half the circle while the arrow's heading turns by only 40–66°. **The centre from which we measure the angle matters.** [Circle results](circles.csv)

## What Earth gives and receives

The craft gains speed relative to Earth on approach and sheds it on departure. Meanwhile Earth moves around the Sun. A turn that adds a component along Earth's orbital motion can give the visitor solar orbital energy. A turn the other way can return energy to Earth. [NASA's gravity-assist primer](https://science.nasa.gov/learn/basics-of-space-flight/primer/) describes the reciprocal momentum transfer.

I could verify launch masses, but could not confirm both spacecraft masses at these encounters. I therefore report the reaction **per tonne of visiting mass**. These are model estimates over the selected passages.

| Earth's response | Juno | BepiColombo |
|---|---:|---:|
| Predicted orbital energy exchange per tonne, three-position model | −147.64 GJ | +134.86 GJ |
| Integrating the spherical Earth pull along the trajectory | −148.03 GJ | +134.37 GJ |
| Magnitude of Earth's predicted velocity change per tonne | 1.25 × 10⁻¹⁸ m/s | 8.88 × 10⁻¹⁹ m/s |
| Component along Earth's orbital motion per tonne | −8.29 × 10⁻¹⁹ m/s | +7.60 × 10⁻¹⁹ m/s |

Earth's gravity continues to act throughout. The exchange concerns **orbital energy and momentum**. We calculated the reaction from conservation in the pair. No such tiny recoil was measured directly in Earth's ephemeris. A measured total pull cannot say how many underlying connections contributed. One strong contribution and many weaker ones can have the same sum.

## Two handovers on the same flight

I used the [G1 convention](../connection_scale_G1_2026-12-17/README.md) for strength, then chose a separate 0–2 cut for the passage. Add up the **magnitude** of Earth's pull over time and give the whole selected passage a width of two. The beginning is 0 and the end is 2. This ruler is retrospective because it uses the total. The local turn at closest approach occurs almost exactly at 1 under the equal-distance boundary. Time symmetry in an ideal central encounter explains this balance.

| What changed | Juno | BepiColombo |
|---|---:|---:|
| Earth-relative work on approach and departure | +53.51, −53.51 MJ/kg | +16.92, −16.92 MJ/kg |
| Position on cumulative pull at closest approach | 0.99998 | 1.00000 |
| Later reversal of the exchange with Earth's orbital motion | +7.69 min | +57.09 min |
| Position on the same ruler at that reversal | **1.450** | **1.565** |
| Time spent inside twice the closest radius | 10.8% | 30.5% |
| Share of accumulated pull inside that same region | 67.8% | 73.4% |

The local term changes sign when the Earth–craft distance stops shrinking. The exchange term changes sign when the direction of the pull is perpendicular to **Earth's velocity around the Sun**. Those are different alignments. Juno received about 196.37 MJ/kg and returned 48.34 MJ/kg on that second cut. BepiColombo gave up 159.04 MJ/kg and recovered 24.67 MJ/kg. The sign reversal can be hidden by the net result. The times and cumulative positions depend on the encounter and the ruler. [Work and impulse calculations](transfer.csv)

## A second way of reading Connection

This [exploratory follow-up](angular_rates.csv) came after the other results. At the closest point the craft's direction of travel is perpendicular to its radius from Earth. Under a central pull the G1 measure of Connection is then the product of two angular rates, both in radians per second.

- How quickly the line from Earth to the craft turns.
- How quickly the craft's direction of travel turns.

Multiplying these measurements near closest approach recovered 99.981% and 100.012% of the two reference strengths. Near 100,000 km on arrival that simple product captured only **0.92%** and **8.80%**. The geometry had changed. Including the actual angle between the radius and velocity recovered the strength to within 0.36% throughout the sampled arcs. The formula loses its leverage on a purely radial path. [Derivation and limits](METHOD.md#two-turns-and-the-perpendicular-case) · [Full-arc summary](angular_check.csv)

**What I would carry forward.** For this problem the radius, bend and clock constrain the strength. The direction relative to the larger orbit determines the energy exchange. The model does not identify a microscopic count of links or settle whether Connection and Scale generate spacetime. An independent test would need tracking observations with uncertainties and a prediction that distinguishes the proposed parent mechanism from ordinary gravity.

