# T473 chart contract

Primary surface: one self-contained technical HTML report from canonical `artifact.json`.

| ID | Analytical question | Grain | Family/type | Required fields | Boundary |
|---|---|---|---|---|---|
| address | What is being forecast at each scale? | relation | table | layer, coordinate, physical reading, limitation | exact relational address |
| wavelength | What child wavelength was recovered without holdout data? | smoothing rule | bar | smoothing, event medians, wavelength | development-only scale |
| phase_sum | How do A, B, their additive parent projection and the observed ridge move? | normalised event phase | line | phase, A, B, P_AB, expected ridge, observed parent | 0–2 relative coordinates |
| remainder_2x | What do zero-input and inertia remainders imply at 2×? | normalised event phase | line | observed, zero-input, inertia remainder | counterfactual, not observed Time |
| remainder_4x | What do the same projections imply at 4×? | normalised event phase | line | observed, zero-input, inertia remainder | counterfactual, not observed Time |
| scale_selection | Which scale won development-only identity CV? | candidate scale/model | bar | multiplier, CV RMSE | no holdout selection |
| model_rmse | Does the joint model beat its components? | model/scale horizon | bar | holdout RMSE, model, multiplier | untouched trajectories |
| fixed_horizons | Does the result persist across ordinary clock horizons? | horizon/model | line | seconds, RMSE, model | diagnostic only |
| bootstrap | Is improvement robust across engine identities? | bootstrap | histogram/bar | paired RMSE gain | identity-clustered |
| probability | Does joint information improve collapse probability? | model/scale | bar | Brier, AUC | source-specific threshold |
| calibration | Are forecast probabilities calibrated? | probability bin | line | mean predicted, observed fraction, count | selected scale |
| example_state | What happened in one untouched engine event? | 0.1 s sample | line | A, B, parent, ridge | illustrative holdout event |
| example_forecast | What did the selected-scale forecast say before the future arrived? | target time | line | actual, baseline, Connection, Time, joint | causal origins only |
| example_probability | How did collapse probability rise and fall? | target time | line | baseline probability, joint probability, realised state | secondary gate |
| predicted_actual | Does the model preserve the holdout outcome gradient? | sample | scatter | predicted, actual, model | continuous outcome |
| trajectory_gain | Is improvement broad or driven by one engine? | trajectory | bar | baseline RMSE, joint RMSE, gain | identity-level variation |
| shift_null | Does chronological Time-history alignment matter? | null replicate | histogram/bar | aligned gain, shifted gains | alignment, not causality |
| validation | Were scale, chronology and metrics independently checked? | check | table | observed, expected, pass | audit only |

All chart titles remain neutral descriptions. Adjacent narrative carries interpretation. The palette uses blue for Connection, orange for Movement, purple for parent state and gold/olive for Time-history or counterfactual comparisons, with line labels and styles so colour is not the sole distinction.

