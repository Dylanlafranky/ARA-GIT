# Approved battery ARA response-history application

Recorded before implementation and before calculating new ARA response-history results, 9 September 2026.

## Authorization

Dylan confirmed the proposed cut with **“Yes — that is the intended cut”** in response to the full battery / smaller response / historical R_AB / larger energy-function question. Fidelity verdict: **EXACT ENOUGH TO TEST** for the response-history layer described in `ARA_RESPONSE_HISTORY_CUT_CARD_2026-09-09.md`. This is a descriptive development application, not an independently blinded hypothesis test, Time estimator or future-function forecast.

Three governing rules: retain the identity, boundary and rung; retain native magnitude and the full response rather than scalar-only state; separate the history trace from physical Connection/Time allocation. The full six-question card and forbidden proxies are inherited unchanged.

## Fixed execution choices

1. Inputs are only the existing calibration `results/selected_pulse_traces.csv`, `episode_metrics.csv`, `quality_ledger.csv`, `nominal_timing.json` and source manifest. Reuse six cells P050_1, P050_2, P051_1, P051_2, P052_1, P052_2, primary `Ascending / RT` stage, unchanged prior eligibility. Do not read other archive members, EIS or capacity/energy outcomes.
2. Sort complete 61-point episodes by timestamp within each cell. Preserve original block, timestamp, day, check index, current, baseline voltage, temperature and actual check-up gaps. The expected primary cohort from the previous calibration is 120 episodes; verify rather than impose that count by dropping records.
3. Primary state is the centred response in millivolts multiplied by `sqrt(trapezoidal_time_weight / 210 seconds)`. Compute cumulative S, D, S−D; the last-four-observed-state version; signed waveform increments; step lengths; and distance from the first state. None is normalized to 0–2 or labelled complete Time/Connection allocation.
4. Sensitivities are the same calculations using (a) equal sample weights on centred responses and (b) the fixed time weights on uncentred voltage in millivolts. Report all three without choosing the strongest after inspection.
5. For each cell, use 2,000 fixed-endpoint permutations of the internal states with seed 20260909, plus complete reversal. Save the reference distribution and empirical percentile as a descriptive order benchmark, not a causal-memory test or a pass threshold. Reversal must preserve final S, D and excess; signed increments reverse and change sign.
6. Show S and excess against both elapsed days and number of observed steps, and show per-step path amount and four-state local excess beside the actual observation gaps. Different cell lengths and gaps forbid ranking raw cumulative excess as health or Time.
7. Quantify changes in the imposed current with the identical time weights, in amperes, and keep baseline voltage and temperature beside response-history changes. No cross-unit ratio or combined allocation is built. These checks expose possible input/context confounding; they do not remove it.
8. Synthetic instrument checks precede real-data execution: an exactly straight monotone route, a closed return route, reversal and an unchanged latent state with independently generated measurement noise. The noise example is illustrative in arbitrary units, not an estimated battery noise floor.
9. Individual waveform examples are the first, one-third, two-thirds and latest eligible observations by chronology. Signed-increment heatmaps preserve every transition; no attractive event is selected after looking at shape. The optional two-dimensional explanatory path uses the fixed raw 1-second and 10-second response coordinates, explicitly a projection and not the 61-coordinate metric.
10. Save code, source hashes, long-form waveform coordinates, per-check histories, context changes, per-cell summaries, permutation records, synthetic checks, independent validation, and a self-contained visual report with a Markdown companion. Geometry, implementation, causal interpretation and prediction have separate verdicts. The six development cells provide no untouched-cell transfer result.

## Report plan and chart contract

Audience: technical scientific notebook, with plain-language geometric explanations. Delivery: local portable HTML, matching the existing battery report workflow; standard scientific SVG figures are embedded in canonical report blocks because the previous battery report established material numeric-axis limitations in the installed native renderer.

The report defines the response-state metric before presenting: full-waveform overlays and early-time detail; signed transition heatmaps; cumulative S/D/excess; four-state histories and observation gaps; fixed-endpoint order distributions; paired metric-sensitivity comparisons; input/baseline/temperature context; and a labelled synthetic instrument illustration. Exact cell summaries use a table. Blue/orange plus neutral tones and line styles distinguish roles. No 3D sphere is drawn as though its geometry were measured.

All trajectories are sampled observations with straight visual connectors, not reconstructed continuous evolution. Heatmap rows are successive observed transitions, not equally long time intervals. Figures retain units, cell/stage, sample count and chronology. Source provenance and report verification are recorded alongside the report.

## Evidence boundary

The current response curves have already been inspected in the broad calibration; all six cells are development data. The application can expose and quantify history discarded by an endpoint view. Nonzero path excess, a smooth chronological route, a return, or a metric-sensitive result does not establish physical memory, an internal A/B conversion, independent receiver integrity, fractal scaling, Time or predictive superiority. The later function question is reserved for a frozen, equal-information comparison using independently measured function and untouched cells.
