# T476 — Battery response history and independently measured function

**Orientation:** up = continuing-cell function/history; down = complete 210 s diagnostic response. No universal octave, A/B allocation or physical 0/2 poles are assigned.  
**Registered:** 9 September 2026, before opening new function or transfer-cell measurements.  
**Fidelity:** Dylan answered the complete six-question card: **“EXACT ENOUGH TO TEST — proceed.”** The card is preserved in TEST_CARD_DRAFT_2026-09-09.md; its earlier pending label records the proposal stage.  
**Authorization:** execute this investigation and report; no council or other AI exchange. No universal claim promotion is authorised by a result alone.

## 1. Frozen question and predictions

The same continuing battery has a smaller pulse-response view and a separately measured full-discharge function. Does combining that current function with the approved ARA response-history geometry improve its next-check function forecast?

Two additions receive separate scores: function added to pulse/history, and ARA history added to pulse/current-function. The candidate is useful information carried between these views. The function channel is not identified as Parent B or Time. A conventional regularized readout tests the information in this representation; it is not a derived ARA equation of motion.

Primary prediction: the combined representation reduces equal-cell mean RMSE by at least 5% against each of the history-only, current-function, persistence and recent-function-trend rivals, with lower RMSE on at least two of the three transfer cells for each comparison. It must be no more than 2% worse than the ordinary full-history rival. These thresholds are analyst-assigned practical gates, not geometric constants.

Failure of an improvement gate is NOT SUPPORTED for that prediction. Insufficient comparable measurements is INCONCLUSIVE. Three transfer cells can provide at most preliminary support; this is not independent replication by another investigator. Geometry is reported regardless of the gates.

## 2. Source and fixed cohort

- Luh–Blank result dataset v2, DOI 10.35097/1969. Schema v05.3; method paper https://www.nature.com/articles/s41597-024-03831-x.
- Development cells: P050_1, P050_2, P051_1, P051_2, P052_1, P052_2. Their pulses were previously opened; their full-discharge results have not been inspected in this study before this registration.
- Transfer cells: P050_3, P051_3, P052_3. Selection is based on configuration and the prior reservation, not outcomes. Other cells and all EIS remain outside scope.
- Known operating conditions: 25 °C, nominal 10–90% ageing window, discharge 1 C, charging 0.33/1/1.67 C. Diagnostic conditions are identical across groups.
- Preserve archive SHA-256 and each opened member hash. Development extraction is a distinct stage; transfer extraction and scoring follow code freeze and synthetic checks. Source integrity or matching defects found in development are documented before transfer, without using predictive wins to change the method.

## 3. Extraction and information boundary

Pulse extraction inherits T475's primary ascending/RT, nominal 50% diagnostic: exactly 61 ordered points; finite I/V; V between 0 and 4.3 V; |I| <= 1.2 A; recorded mean temperature 24–26 °C; verified signed pulse/rest sequence. Nominal probe times are the source dictionary's lookup, summing to a complete 210 s probe. Forecast origin is the recorded sequence's latest timestamp, conservatively no earlier than its first timestamp + 210 s.

Full-discharge candidates use EOCV2: cyc_condition=2 (CHECKUP_RT), cyc_charged=0, target voltage limits 2.5 and 4.2 V (tolerance 0.01 V), target discharge -1 A (tolerance 0.02 A), cutoff -0.15 A (tolerance 0.01 A). Delivered function is **E = -delta_e_dischg_Wh**, not cap_aged_est_Ah or SoH. Keep Q = -delta_q_dischg_Ah separately as native corroboration. Require 0 < E <= 16 Wh, 0 < Q <= 3.6 Ah, finite timestamps, 0 < cyc_duration_s <= 14400, and start/end temperatures 24–28 °C. Exclude timestamp_origin 0, 5 and 6; 1–4 retain source-timing qualifications. All candidate exclusions remain in a ledger.

Match each complete pulse to the most recent valid standardized discharge before the pulse starts, no more than 48 h earlier. Multiple pulses matched to one discharge are ambiguous: retain the earliest eligible primary pulse and disclose duplicates. A full-discharge function is kept once per distinct timestamp/block. Exact duplicated rows can be collapsed and counted; conflicting duplicates stop that stage for audit.

The target is the next valid full-discharge function **after the forecast origin**, at least 7 and at most 70 days later. This event forecast does not receive its realised future gap as an input. Report gap distributions and any skipped/invalid/missing functions. The last observed check has no fabricated target. Current function must precede the pulse; the future function cannot enter a current predictor or normalization.

A four-state window uses the latest four eligible primary pulses, retaining actual gaps. At least four states and a previous current-function measurement are required. Scores compare identical eligible origins across all models.

## 4. Frozen geometry and features

Let v_j(t_i) be the complete voltage curve. X_ji = 1000*(v_j(t_i)-v_j(0))*sqrt(w_i/210) in mV, with the original trapezoidal nominal-time weights w_i. No fitted rotation, smoothing or target-derived normalization is used.

Preserve cumulative and four-state S, D and R_AB=S-D, signed differences, actual dates and current/context variation in saved geometry. Cumulative R is nondecreasing by construction and is descriptive only here. The forecast's ARA history window is always four states, preventing varying record length from acting as hidden history amount.

Feature blocks:

- **C (current):** all 60 nonconstant current X coordinates; baseline voltage; temperature; declared ageing charge rate; days since this cell's first eligible primary pulse; previous pulse gap; number of prior eligible pulses; completed operating-cycle count from the current full-discharge record. All are available at the origin.
- **H (ARA history):** all 60 signed last-step X changes; four-state direct displacement D, path excess R, latest step norm, and cosine between the last two nonzero steps. If either step is zero, cosine is set to zero with a separate zero-step indicator. Geometry scalars remain in their native units; no phase allocation is implied.
- **F (function):** current independently measured delivered energy E, in Wh.
- **W (ordinary waveform history):** all 60 X coordinates at each of the previous three pulses and their elapsed-day lags. C provides the current curve. W and H are derived from the same four response observations; different compression is the question.
- All models also receive the three prior pulse gaps so no information advantage comes simply from unequal sampling. C/H models' source metadata may come from the EOC record but cannot include its energy, charge, estimated capacity or SoH except the explicitly enabled F block.

Models: C; C+H; C+F; C+H+F; C+W+F. Predict absolute next energy using the same weighted ridge-regression family. All transformations are recomputed inside training folds. Each development cell has equal total weight. Standardize predictors by training weighted mean/SD; zero-variance columns receive scale 1. The intercept is unpenalized. Minimize weighted mean squared error + lambda*sum(beta²), lambdas {0.01, 0.1, 1, 10, 100}. Select by leave-one-development-cell-out mean RMSE; ties choose larger lambda. This is a fixed regularization menu, not a constants search.

For every forecast, training is restricted to development rows whose target function timestamp is **strictly earlier than that origin**. Require at least 20 training pairs across at least four development cells; otherwise record insufficient training and do not score. Holdout outcomes never fit the readout or choose a penalty. A training target available after an earlier training example's origin is permitted only once observed before the current forecast's origin. Save the latest training target date for each forecast.

Additional rivals: current energy persistence; recent-function linear trend using the two most recent completed functions, extrapolated by the median of up to three prior observed function gaps. No future interval is supplied and no result is clipped to plausible bounds. Out-of-range predictions are disclosed.

## 5. Controls, scoring and verdicts

Before data: verify straight/return/reversed/noise-only path cases; weighted-ridge solution against an independent normal-equation computation; feature-prefix invariance when future records change; exact exclusion of future training outcomes. Synthetic signals validate an instrument only.

Primary score is macro RMSE: calculate RMSE within each transfer cell, then average the three. Also show per-cell MAE, bias, next-change direction agreement, all forecast trajectories, and early/late chronological halves within each cell. A score without enough observations must remain undefined.

Measurement gate: each of all three transfer cells needs at least six common scored origins, with valid training at each origin. If it fails, report measured rows and descriptive scores but rate the registered three-cell claim INCONCLUSIVE.

For each of the four primary rivals, report macro percentage gain and per-cell gains. Exact cell-resampling bootstrap uses all 27 ordered triples drawn with replacement from the three transfer identities; also report leave-one-cell-out gains. These quantify sample sensitivity, not population-level certainty with n=3.

Negative controls: (a) deterministic permutations of development target values within each eligible training-cell prefix, using five fixed seeds, with the genuine selected penalty and unchanged holdout target; (b) reverse the earlier three states inside each four-state window while keeping the current state fixed, then recompute H. Fit this wrong-order control with the same method. Report shared structure and any control beating the intended history. A predictive-history interpretation is withheld if the wrong-order version performs as well or better; no gate is silently discarded.

## 6. Reporting and reproducibility

Save extraction manifests, quality/join ledgers, complete selected pulse/functional histories, predictors, forecast rows, per-origin training bounds and penalties, per-cell and aggregate scores, controls, sensitivity and validation. Independent validation here means a separately written arithmetic implementation by the same agent, not independent human/model replication.

The report begins with the observed response-history/parent-function geometry and individual cells, then compares predictions and controls. Show complete waveforms, signed histories, four-state route geometry, actual current/next function, predicted trajectories, error comparisons, timing/coverage and rival behaviour. Do not draw a measured sphere or name a physical Time pole that this cut has not resolved.

Produce self-contained HTML using the existing battery report packaging workflow, standalone scientific SVGs, a Markdown companion and the full post-test bridge/pivot record. Update this test's ledger with raw results and bounded verdicts; Dylan's interpretation remains pending until he supplies it. Preserve all earlier studies unchanged.
