# T494D · Estimate the lunar correction without importing Moon positions

Follow-up after seeing all three lunar misses and the position-supplied solar diagnostic. The three dates are reused. This is a feasibility check.

Start with the velocity-only estimate on the far branch. Its radius and the measured acceleration direction give a starting vector. Integrate the Moon's Earth-relative velocity from that point to reconstruct the arc up to a constant offset. Use the estimated arc, Earth's heliocentric trajectory and the published solar GM to model the differential solar acceleration. Subtract it when computing inward directions and event times. Use actual velocities for the displacement. Update the offset four times, storing every step with no fit to reference distances. If an event falls outside the window report the failure. Compare the fourth step with the original target at maximum range. Use the reconstructed maximum to estimate the ratio of outer to inner distances and compare the turn separation with the original lunar study.

Earth's Sun-relative position and a physical solar parameter are additional information. This follow-up withholds the Moon's position columns only. It still uses related velocity and position data from one modelled ephemeris. An accurate result here would test the method inside that model.

