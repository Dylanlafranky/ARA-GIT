# The same radius twice

Terra · 16 December 2026 · Proposed test of Scale, inward pull and turning

**Dylan's proposal.** Scale supplies the forward vector. A smaller identity rides within a larger sphere that is also growing. Dylan suspects that sharing the larger sphere's inertia strengthens the inward pull and contributes to turning around its core. The [earlier forward vector](ARA_THE_TWO_WAVES_AND_THE_UNKNOWN_VECTOR_2026-12-14.md) can itself curve on a larger rung.

**My modelling choices.** I selected a tangent in the drawing and calculated the inward acceleration required to stay on a circle. That constructed the turn. To test its cause we need a change in the larger sphere measured separately from the child's path. The pulsating star below is my candidate for a local test. Dylan has yet to identify a changing stellar surface with his Scale wave or predict a direction, size or delay for this comparison.

## The two passages

[April's Script 33](../archive/numbered_tests/33_planetary_orbital_ARA.py#L204) and the [rolling tyre](ARA_THE_ROLLING_TYRE_AND_SPHERICAL_COLLAPSE_2026-12-14.md) give a useful way to choose the cut. Find two visits to one radius. This time the radius belongs to the source of the pull. Measure the response in a different body.

| Question | Proposed choice |
|---|---|
| Who | A radially pulsating star and its companion. The companion is outside the stellar material and inside the binary system. |
| What | Test whether the companion's inward acceleration changes with the star's expansion phase after accounting for ordinary orbital effects. |
| When | Compare expansion and contraction at the same stellar radius. Match the absolute expansion and contraction speeds where possible. Record the two turning points separately. |
| Where | Keep the star's radius and the distance between the two centres separate. Match the centre distance or account for it in the orbit fit. |
| Why | For a spherically symmetric source of fixed mass, [Newton's shell theorem](https://www.math.k-state.edu/~dbski/writings/shell.pdf) predicts the same exterior pull at equal distance throughout the pulse. |
| How | Estimate pulse phase and radius change independently of the companion's motion. Use the companion's measured line-of-sight velocities to compare the predicted orbits. |

Let $g_+$ and $g_-$ be **positive inward accelerations** compared at matched separation on the expanding and contracting passes. Keep the native difference and its uncertainty. One ARA reading is

$$
x = \frac{2g_+}{g_+ + g_-}.
$$

A reading above 1 favours stronger pull on the outward pass. Below 1 favours the return. At 1 the two pulls agree. Signed velocity residuals cannot go straight into this ratio. An effect that depends on speed alone can give 1 on these two passes. Testing that version requires a separate contrast between fast motion and the turnarounds, with size effects accounted for.

**A second cut for the forward vector.** In the ideal central model the product of separation and sideways speed is conserved. A [force pointing at the centre supplies no torque](https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/mit8_01scs22_chapter25new.pdf#page=8). If Scale continuously supplies sideways motion, specify the predicted change in this product and where the angular momentum comes from. If the child inherits its sideways motion, a changing inward pull can bend its path while the product stays fixed. The velocity data below alone do not provide a full three-dimensional path.

## Can existing data see an effect?

[Pilecki et al. (2013)](https://arxiv.org/pdf/1308.5023) report 123 spectra at 116 epochs for OGLE-LMC-CEP-0227. The [archived measurements](https://cdsarc.cds.unistra.fr/viz-bin/w/VizieR-3?-source=J%2FMNRAS%2F436%2F953) include companion velocities. The star pulses every 3.797086 days and the observed binary period is 309.669 days. That gives about 81.55 pulses per orbit. The published separation of pulsation and orbit uses a Keplerian fit. For a physical test, keep the pulse timing independent where possible and refit the orbit jointly with a possible extra signal.

I checked sensitivity using the times in Table 4 and companion velocity amplitude and scatter from Table 5. I have not fitted an ARA effect. These are planning estimates.

- **Example signal.** Assume a sinusoidal 1% modulation of the inward acceleration solely to size the measurement. Approximate the orbit as circular and take the most favourable projection. The characteristic orbital acceleration is $2\pi K_2/P_{\rm orb}$. Integrating a rapid sinusoidal acceleration gives velocity amplitude near $0.01 K_2 P_{\rm pulse}/P_{\rm orb}$, about **4 m/s** for $K_2=32.31$ km/s. The real orbit is eccentric and the projection changes.
- **Illustrative precision.** With the orbit known, take independent scatter of 440 m/s per entry. At the 123 published times form sine and cosine columns at the pulse period, and subtract each column's mean. For a fixed phase, divide 440 m/s by the square root of the sum of squared values of its centred unit sine. The range over phase is about **55–58 m/s** for one standard error. Close or shared epochs, instrumental errors, orbit uncertainty and a changing projection make this simple benchmark unsuitable as an actual exclusion limit.

**First practical step.** Insert a known change in inward acceleration into a model orbit, project it onto the line of sight, sample at the real observation times, add realistic errors and refit. Check that the process recovers injected effects and gives the expected false alarms with zero input. A central effect must follow the direction to the star as seen at different orbital phases. Inspect line blending, tides, light from the pulsating star and instrumental offsets. Reserve independent cycles or a second system for confirmation.

Before interpreting a result, specify which aspect of Scale the pulse represents, the phase and delay to test, and an effect large enough to measure. A reliable null can constrain that particular coupling. A repeated excess with the expected timing and direction would merit follow-up. Neither outcome alone decides the larger origin of gravity.
