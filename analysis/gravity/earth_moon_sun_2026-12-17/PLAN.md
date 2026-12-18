# Earth, Moon and Sun · test choices

Terra · 17 December 2026, Brisbane · G1 follow-up proposed by Dylan

Dylan pointed out the close match in the sizes of the Sun and Moon on our sky. I will test what this match removes from a calculation of Scale and Connection. These choices precede computing the new fits. The two JPL years were already used for other questions and the order of magnitude of the real size ratio is known. This is an exploratory reconstruction. No new telescope observations or blind discoveries are implied.

| Question | Choice |
| --- | --- |
| Who | Sun, Earth, Moon. The nested motion is the Earth–Moon pair around the Sun and the relative orbit inside that pair. All three interact. |
| What | Compare apparent diameters, distance ratio, whole-body pull and pull per metre $C=GM/d^3$ at Earth. Infer the physical ratio of the two radii and three strength parameters. |
| When | All six-hour records for 2025 for the fit. Carry the fitted rule and coefficients unchanged to 2016. |
| Where | A geometric view from Earth's centre, with the local sky directions in fixed axes. Exclude light travel time, limb variations, observer location and refraction. |
| Why | Equal-looking discs remove a geometric factor from a strength ratio. Test whether changes of the apparent directions and widths also contain the missing scale. |
| How | Generate angular directions and half-widths from the stored positions and reference radii. Give the inverse only those angular records and a clock. Retain the actual distances, velocities and mass parameters outside the fit. Treat the generated angular data as a model replay. |

## Fixed comparisons

1. Use the [existing six-hour series](../scale_connection_2026-12-17/data/horizons.json) and the corresponding [2016 records](../scale_connection_2026-12-17/data/earth2016/horizons.json). Locate equal angular diameters by linearly interpolating sign changes. Record the angle between the centres separately. Equal disc widths can occur anywhere on the sky. At exact agreement $D_{\rm Sun}/D_{\rm Moon}=R_{\rm Sun}/R_{\rm Moon}$.
2. For the same angular half-width $\alpha$, $C=(GM/R^3)\sin^3\alpha$. Compare lunar and solar $C$ at equality. Report the 0–2 readings and compare with the ordinary acceleration ratio. Any agreement of $C$ with a density ratio at that point is algebraic.
3. Invert the changing sky. Measure each relative position in units of that object's own radius as the centre direction divided by the sine of its half-width. Use seven-point centred differences for both accelerations. Use Newtonian three-body gravity. Project the Moon's acceleration relative to Earth perpendicular to the Earth–Moon line. The direct central term disappears. Fit the remaining solar differential acceleration in least squares using the first-order tide and separately the full finite difference of the Sun's two pulls. Search the Moon/Sun radius ratio from zero up to the nesting limit where the Moon's distance stays smaller than the Sun's. No physical value supplies an initial guess.
4. Use the transverse motion of the Sun relative to Earth to infer the lunar contribution to Earth's motion. Use the remaining radial lunar acceleration to estimate the Earth plus Moon parameter and separate Earth. This tests whether the third participant contributes a distinct measurement. All inferred parameters have units of inverse time squared or are ratios. One physical length is still required for kilometres.
5. Compare the 2025 fitted ratio with the radii used to generate the sky. Compare fitted $C$ ratios with gravitational parameters withheld from the fit. Score absolute percentage error below 5% for each of the physical radius ratio and the equal-disc lunar/solar strength ratio as a practical screen. In 2016 compare root mean squared transverse lunar acceleration error for the fixed full model against the fixed first-order approximation. Report the comparison either way. The 2016 angular series supplies positions and neighbouring samples for scoring. This tests transfer of a relationship, not a forecast of future positions.
6. Check sensitivity to the derivative stencil and to changing the width calibration. Simulate a specified angular measurement error to show the precision dependence. A numerical agreement using model-derived angles is insufficient evidence of performance with telescopes. No interpretation as proof of the proposed parent of spacetime.
