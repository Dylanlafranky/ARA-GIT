# T478 · Protocol and decision rules

14 December 2026, Brisbane · [Approved direction and source](T478_CARD_v1.md) · Local pre-run record, no external timestamp or independent replication

## System and identities

Two equal point masses m move horizontally about fixed equilibrium points, with displacements q1 and q2 in metres. Each mass has its own restoring spring of stiffness mω². The central spring sees d = q2 − q1. Positive d is extension, negative d compression. Its signed restoring magnitude is F(d) = dU/dd. Its forces on the two masses are +F and −F. There is no damping or drive. The zero for U is the relaxed spring. Each arm's energy is Eᵢ = m(vᵢ² + ω²qᵢ²)/2. The parent stores E = E1 + U + E2. Keep the separate joule values and their TE-ARA shares 2(E1,U,E2)/E. The local 0–2 spring coordinate has a different denominator.

With positive power into an arm, P1 = F v1 and P2 = −F v2 in watts. Spring storage changes at −P1−P2. At an instant both arms can be moving even if U has stopped increasing. Count the instant once. Predict the net work going into each arm by the next unloading, and check it against both integrated power and change of arm energy.

## Fixed grid

Base parameters are m = 1 kg, ω = 1 rad/s and length L = 0.10 m. The three separate scale controls double m, ω or L, one at a time. Each has k/(mω²) in {0.2, 0.8, 2} and calibrated peak |d| = A in {0.6, 1, 1.4} L. There are 36 parameter sets per construction. These are deterministic related cases. The scale copies are checks of units and symmetry, not independent evidence.

- **Fixed** has four always-attached linear links in parallel, each stiffness k/4. Total F = kd.
- **Slack** has four reversible bilateral elements, each stiffness k, with slack lengths b = 0, L/4, L/2, 3L/4. Each contributes sign(d) k max(|d|−b, 0) and stores k max(|d|−b, 0)²/2. An element at the threshold has zero force. A new link here means an existing link takes load.
- **Effective** has one permanent element with a continuous piecewise-linear force law. In region j = min(3, floor(4|d|/L)), the magnitude is k[(1+j)|d| − L j(j+1)/8]. Integrate from zero for its potential. Its outside law was constructed to equal the slack bundle. This is a test of what can be inferred, never evidence that the two physical constructions coincide in nature.

Count nonzero forces, using a numerical zero band of 10⁻⁸ kL for force and reporting interior phases separately from the unloaded instant. A change in count strictly inside a loading or unloading branch is the discriminating event. A step from zero at the relaxed endpoint alone is insufficient. Preserve the individual contributions. The slack example builds in engagement and serves as a positive control. If two records agree externally within 10⁻⁶ in natural units while their counts differ, an external count is non-unique in this class. A persistent disagreement in external motion fails the matched-control construction.

## Forecast from the first cut

The same coordinate spans an energy pulse in stretch or compression. Set x = 2U/U(A) and retain loading or releasing as the orientation of that cut. Set H to the time from one storage maximum to the next. Supply it as prior calibration by integrating a separate relative-motion cycle from the relaxed point to its first maximum and doubling the elapsed time. This supplies a clock for the specified amplitude. There is no claim of discovering that clock from a single point.

Query x in {0.10, 0.25, 0.50, 0.75, 1, 1.25, 1.50, 1.75, 1.90}, crossing two directions and both signs of d. Initialise at the corresponding displacement with the relative speed from the conserved relative energy. Each query is a separate starting state at time zero. Supply x, the current direction and calibrated H to the rule. No sample from the future trajectory enters it. The current direction could also be read from sufficiently close prior observations away from turns. No noisy direction estimator is being tested.

**Terra's proposed circular rule.** Let a = asin(sqrt(x/2)). Predict a peak in H(1/2 − a/π) while loading and zero in Ha/π while releasing. The next release onset (peak) on a falling branch is Ha/π + H/2 away. This uses the projection U/Umax = sin²(phase) of an ideal harmonic displacement. It is a specific hypothesis about speed along the cut. The bounded coordinate alone does not entail it.

Use a straight traversal on the same cut as a rival, with next-turn times H(2−x)/4 while loading and Hx/4 while releasing. The direction-blind reference predicts H/4 and always guesses a peak. Its best possible balanced turn-type accuracy is 50% because each value occurs equally on both branches. Uniform phase progression of a linear oscillator is an algebraically equivalent physics reference. An exact match there cannot establish an advantage over mechanics.

The full grid gives 3,888 timing queries. Score next-turn type, absolute timing error divided by H, and next-peak error. The linear check requires the correct type throughout and maximum timing error below 10⁻⁵ H. Apply the same exactness rule to the slack set. Report the observed errors and both references even on failure. The effective set is a duplicate outside law. Report it separately.

## Receiver, individual arms and whole

For each parameter set start at d = ±A, zero relative velocity and zero mean displacement. Give both masses a common velocity V = {−0.75, 0, +0.75} Aπ/H. There are 648 release runs. Predict net energy received by the right arm from the peak to H/2, when the link should be relaxed. These are additional readings of the same cut with the native velocities retained.

The spring-only forecast gives each arm U(A)/2. The moving-parent forecast for the right arm is U(A)/2 − F(d₀)V I, where I is the integral of cos(πt/H) cos(ωt) from 0 to H/2. The left gets the balance. This follows from v2 = V cos(ωt) + ḋ/2 and the cosine-force assumption. The rule uses known mechanical inputs. In a nonlinear link the cosine is deliberately left unchanged. Score absolute error divided by U(A), both averages and worst cases, plus how often one arm loses energy over a full release. The same 10⁻⁵ tolerance defines exactness on each construction. A negative work value means that arm supplied energy.

Reconstruct the isolated reference of each arm by freely rotating its initial (q, v/ω) through angle ωt. Report the change from that reference at H/2 in units of A. Reconstruct each coupled arm using the observed mean and relative coordinates. Check the recovered parent budget, the centre motion and each arm's work independently. Track the timing ratio of a complete zero–peak–zero pulse as a separate duration statistic. Retain the raw energy history, signs, per-link forces and event examples.

## Execution and limitations

Write and hash the input-only prediction tables before scoring. Use both physical mass equations for numerical truth, with fourth-order Runge–Kutta and crossing interpolation. Keep an independent repeat at twice the time resolution. Require parent energy and power budget errors <10⁻⁶ relative to E, and agreement of turn times and release work between resolutions within 10⁻⁶ in the same units as their scores. If any numerical check fails, report it before interpreting forecasts.

Publish all rows, summaries by condition and examples, including negative results, within this study directory. No fit, parameter search, empirical data, mechanism claim or change to public claim tiers. The thresholds are numerical accuracy checks for a deterministic grid. They are not statistical significance thresholds. The recorded dimensions, amplitudes, prior clock and nonlinear laws delimit every result.
