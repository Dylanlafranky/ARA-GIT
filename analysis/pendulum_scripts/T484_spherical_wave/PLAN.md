# T484 · Does motion on the sphere tell us how far the peak will shift?

14 December 2026, Brisbane · Plan written before calculating the new forecasts. [T483 and its outcomes](../T483_ridge_forecast/README.md) are already known. This is development on the same laboratory data. Local file hashes record versions, without an external timestamp.

## Question and cut

Dylan's suggestion is to treat the changing relationship itself as wave motion in spherical geometry. The equations, time step, forecasts and pass criteria below are Terra's choices. I predict that continuing the last arc will beat holding the point still, and that matching the two recent arcs to earlier examples will reduce T483's excessive displacements. The comparisons below can separate those claims from a benefit specific to using a sphere.

- **Who** — Arm 1 of the triple pendulum, plus the two adjacent relationships 1–2 and 2–3.
- **What** — First forecast the future direction of each relationship point on its unit sphere. Separately forecast how far the next complete half-swing's speed peak lies before or after halfway. A third check reconstructs clock time.
- **When** — Use exactly the [T483 live triggers, targets, axes and 20-sample backward differences](../T483_ridge_forecast/PLAN.md). Keep the final incomplete swings for the local comparison wherever possible. The local horizon is 80 samples (about 80 ms). The peak is between the next two turns, generally much later.
- **Where** — Each ordered pair occupies its own mathematical sphere. Its axes are imbalance, alignment and directed relative motion. A point is a description of the two arms together. The measured trajectory is in angle and time. Do not equate an angle on this sphere to elapsed wave phase or to physical energy.
- **Why** — In T483 the side was right in 186/254 untied free cases. Of those, 117 overshot. Check whether the last stretch of the path contains information about the amount, separately from the sign.
- **How** — Training examples come from free run 1 only. Predict on free runs 2 and 3 and the separate driven recording. Save predictions before comparing with future positions and speed peaks. Do not select a forecast model, scale or history from these results.

## Local motion

Call the three points A, B, C in time order, 80 samples apart. The arc angle is atan2(length of cross product, dot product). For the arc B to C its incoming tangent at C is θ[(B·C)C − B]/sin θ. Scale velocities to displacement per 80 ms using recorded time. Transport the earlier tangent from B to C by subtracting (v·C)(B+C)/(1+B·C). Measure bending and change in speed together as the norm of the difference of these tangents. Coincident points mean zero arc. Stop on undefined or antipodal inputs.

Primary forecast continues the last great-circle step from C at its last angular speed for 80 ms. Compare angular error against staying at C and continuing in a straight line then normalising back to the sphere. A secondary forecast continues the rotation about the normal to the plane through A, B, C with the last signed angular step about that axis. Fall back to the great circle for a degenerate plane. The local test against holding still requires lower mean error on each link on each free run. A claim of an advantage over a straight step also requires beating that comparison on each. Score the driven run separately.

## Amount of the shift

Preserve the sign of the T483 both-links forecast relative to 0.5. Match to the nine closest of the 98 training events (fixed odd neighbourhood near √98, ties by training order). Use their median absolute departure from 0.5 as the amount. A sign of zero stays at halfway. The primary distance adds squared central angles of the two current points, plus squared differences of each of the two recent tangent steps per link after transporting the training tangents to the current point along the short arc. Include the same arm-1 term in all matches, squared distance of its present unit doubled phase plus squared relative activity difference [2(p−p′)/(p+p′)]². This retains a reference to the motion shared by the arms. No fitted distance weights.

Controls use (i) current positions only with central angles, and (ii) straight chord distances with the two successive 3D differences, equally time-scaled, without transport. Compare also with halfway, T483, half of T483's displacement and the training median absolute displacement with the T483 sign. Report a separate median **signed** forecast from spherical neighbours without using the T483 sign. As a direct check of representation, also replace the link columns of the original T483 linear fit by the current coordinates and two tangents at C, keeping its nine self terms, standardisation and penalty. These secondary models cannot rescue the primary one.

Primary score is mean absolute error in signed peak position, expressed as a fraction of the actual half-swing. Require ≥5% less than both T483 and halfway over the pooled free events and improvement on both on each free run. Credit to the spherical motion specifically also requires beating the half-displacement, training median, position-only and chord controls on **both** free runs. Report paired differences with descriptive 95% intervals from 5,000 circular block resamples of length eight within each free run, seed 484. Only two free test records. Driven results stand separately.

Inspect mean absolute errors of the size alone, rank correlation between predicted and observed sizes, and counts of overshoot among correct directions. Diagnose T483 by run and by above/below the training 90th percentile in regularised leverage zᵀ(ZᵀZ+5I)⁻¹z, mean link arc and mean change of tangent. These comparisons are descriptive and cannot establish a cause.

## Clock consistency and audit

From the same nine spherical matches take separate medians of the positive delay to the next turn and the duration of the following half-swing. Add predicted position times predicted duration to the delay to the next turn. Compare clock error and actual interval coverage against T483, its phase-only version, the last-swing clock and the same boundaries with a halfway peak. Record any impossible forecasts. Independently reconstruct targets from the instrument files, check the mapping, causal prefix replay, hashes, summary and interval bounds. Record failed comparisons as well as successes.
