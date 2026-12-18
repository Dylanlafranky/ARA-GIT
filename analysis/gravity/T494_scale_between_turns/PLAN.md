# T494 · How much scale is in the gap between turns?

18 December 2026, Brisbane. Written before calculating the new turns and the velocity-only estimates. Dylan linked the two [T493 handovers](../T493_gravity_assists/README.md) to the [Sun–Earth–Moon comparison](../earth_moon_sun_2026-12-17/README.md#when-speed-gives-relative-scale). Terra chose the following interpretations and tests.

## Keep the earlier rule intact

Use the Earth as the shared endpoint. Follow the two centre distances, s to the Sun and r to the visitor. The Moon in the earlier study is replaced by the craft. Track the ratio s/r. Its turn is also the turn of any fixed positive multiple of its cube. We do not need to assign a craft mass or a lunar 1.75 target to find this point. Check the corresponding calculation with the craft as the shared endpoint as well, using the Sun–craft distance for s. This second description compares the two gravitational sources acting at the craft.

* Compare the time when r is smallest with the nearby turn of s/r and with the reversal of the spherical Earth orbital exchange used in T493. Test the old equality between radial speed ratio and length ratio at each relevant turn. Report the order of events and sensitivity to shifting the time by one second.
* Repeat the earlier two-passage calculation using half the maximum distance ratio on each flyby, about twice closest distance, a region already examined in T493. Compare the ratio of net changes with the level and with using the nearest spacecraft samples. The time of the turn and the paired endpoints are selected from the distances. These are tests of an identity and its conditioning.

## Try the actual T493 handovers without positions

Use the time stamps, the three components of the Earth-relative craft velocity and those of Earth's heliocentric velocity. No position columns, orbital constants, published altitudes or fitted correction factors in the estimator. Differentiate cubic splines of the velocities. The local event is maximum Earth-relative speed. Choose the nearest sign crossing of spacecraft acceleration dotted into Earth's heliocentric velocity on either side within the supplied 16 hours. Keep a negative time gap when the crossing comes first. No crossing counts as unavailable. Approximate Earth-relative acceleration as pointing to Earth's centre. Integrate the velocity over the signed interval. Project that displacement along Earth's direction of motion at the exchange event and solve for the initial distance. Compare with assuming constant velocity over the gap and with speed times absolute time. Repeat at 30 and 60 s craft cadence.

After making the estimates, compare with closest distances from the JPL position columns. Divide a supplied Earth–Sun length by the estimated local length to give the earlier scale ratio. Report the changing Earth–craft radius between handovers as well. This is retrospective reconstruction from modelled trajectories. The velocities already have scale in km/s.

## Which examples were known?

The T493 answers, positions and the 7.69 and 57.09 minute delays were known. I also noticed before this follow-up that dividing BepiColombo's closest centre distance by Juno's gives 2.74996. Their excess relative to Juno is close to 1.75. That numerical resemblance was found after seeing the distances. It is a different observable from the earlier lunar tidal ratio.

For a check beyond those two, use all three of ESA Rosetta's Earth passes in 2005, 2007 and 2009, if archived vectors are available. The mission dates and approximate altitudes are public and were visible when choosing the windows. Use the same estimator with no tuning. My practical target is within 1% of the closest Earth-centre distance, for each pass with a crossing. Count misses and missing results. The observations are separate episodes of the same mission. No blind empirical or new-gravity claim.

