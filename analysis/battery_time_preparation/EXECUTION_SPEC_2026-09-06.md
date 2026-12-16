# Approved battery measurement calibration — execution specification

Recorded before opening pulse measurement rows. Date: 6 September 2026.
Scope: descriptive measurement calibration, with a visual geometry report. No Time estimator, causal claim, held-out prediction or claim-status promotion is included.

## Authorization and fidelity

Dylan confirmed the preceding measurement card with: “Yes, that sounds great. A detailed report with plenty of visuals afterwards would be appreciated too”. Recorded fidelity verdict: **EXACT ENOUGH TO TEST**, for the terminal probe/response calibration described in the card. Phase identity and a predictive operator remain unassigned.

The three applicable canon rules are: retain the exact identity/cut/rung; keep native magnitude and contextual couplings separate from normalized coordinates; and preserve ordered history and overlap rather than treating an aggregate or an operating label as the whole state.

## Selection made from configuration and schema only

Dataset: Luh–Blank version 2 result data, DOI 10.35097/1969. File: cell_plsv2.zip, repository file id juxdw51w2ec8gedg. Configuration and dictionary version v05.3 were inspected first. Source file checksums will be recorded before analysis.

Development cells: **P050_1, P050_2, P051_1, P051_2, P052_1, P052_2**. All age at 25 C over the same 10–90% nominal window with discharge rate 1 C; the charge rates are 0.33, 1 and 1.67 C respectively. These are six cells, not six populations. Replicate 3 of each condition, every other cell, EIS measurements and delivered-capacity/energy outcome files remain unopened.

Primary diagnostic condition: nominal 50% charge state, room-temperature diagnostic stage, approached from lower nominal charge state (`is_rt=1`, `cyc_charged=1`). Secondary contextual comparison: nominal 50%, operating-temperature stage (`is_rt=0`, `cyc_charged=0`); these cells also have operating temperature 25 C. The two stages occur in a fixed order and differ in intervening history. This is not a randomized reversal or matched exact electrochemical state.

Keep all records for those selected diagnostic conditions in the quality audit. The main metric set requires all 61 sequence points once, finite current and voltage, documented sequence order, mean temperature 24–26 C, voltage 0–4.3 V and absolute current no greater than 1.2 A. Show exclusions and incomplete episodes. No smoothing or outcome-based selection is permitted.

## Time and episode contract

Group an episode by its recorded SD block identifier, diagnostic stage and cell; verify the resulting sequence-number set and temporal span before computing metrics. If the documented identifier does not uniquely resolve episodes, diagnose the source organization and log the correction before analysis.

Use the dictionary's sequence-index time lookup as **nominal probe time**, not independently measured millisecond time. Keep Unix timestamps and uptime ticks for integrity checks. Uptime ticks have 0.01048576 s resolution and cannot independently verify the earliest millisecond samples.

Full sequence: +current for 10 s, -current for 10 s, rest for 10 s, +current for 60 s, -current for 60 s, rest for 60 s. Samples at the transition boundaries are taken before the new segment begins. Preserve the entire 210 s sequence. The short 0–30 s and long 30–210 s subloops are secondary descriptive views, not established separate ARA children.

Source dictionary inconsistencies: i_raw_A's unit cell says Ah although its field name, description and configuration identify amperes; the long-pulse text says 30 s although its timing is 60 s. Use the documented field meaning and numerical time lookup, verified against measured current. Report these corrections.

## Predeclared calculations and comparisons

1. Raw stimulus I, terminal voltage V, and V minus the episode's pre-probe voltage; mean temperature is an episode-level context measurement.
2. Independent reproduction of source 10 ms and 1 s pulse resistance: 1000*(V_at_t - V_at_0)/(I_at_t - I_at_0), in milliohms. Compare absolute errors with source reference fields; report all errors and agreement within 0.2 milliohm, allowing for rounded recorded voltage/current.
3. Effective 10 s positive response from V(10)-V(0) divided by the observed positive current. Compare with the early-time response; their difference is response-time dependence, not a separately identified mechanism.
4. Short-rest endpoint residual: V(30)-V(0). Long-subloop residual: V(210)-V(30). Report millivolts, both signed and absolute. Also retain the complete relaxation curves and net transferred charge; finite rest is not equilibrium or independently measured repair.
5. Gross incoming/outgoing charge and electrical energy and their differences. Integrate separately within prescribed constant-current segments using observed post-switch current, preserving the pre-switch voltage at the end of each interval. Compare a simple whole-sequence trapezoid as a numerical sensitivity, not as a physical null.
6. Across-check-up trajectories per cell and diagnostic stage, with the first eligible measurement as the local reference. Early/late illustrative traces are the earliest and latest complete eligible episodes by timestamp; intermediate examples are chronological quartiles, never chosen for attractive geometry.
7. A display-only reciprocal chart for positive independently computed R_1s: s=R_1s/R_1s_first, x=2*s/(1+s). Show native milliohms beside it. x=1 is the initial reference by construction; its 0/2 limits are mathematical, not identified battery poles or Time locations. Keep other quantities in native units.
8. Within-check-up stage pairs are nearest ascending/descending episodes within 48 hours, one-to-one. Report pairing coverage and actual delay; fixed order and approximate charge-state matching preclude a causal history-effect claim.

No p-value or universal health threshold will be inferred from six development cells. Report per-cell results, cohort ranges and direction counts. No measured capacity, EOL label or future response is used to choose the current cut. There is no frozen predictive gate to pass in this stage.

## Report and audit outputs

Produce native complete-sequence plots, stimulus-aligned short and long response/relaxation views, directed current–voltage trajectories, across-check-up trends and small multiples, within-cell distributions, source/reference calibration comparisons, missingness/exclusion figures and native-versus-normalized views. State population, transformation, time direction and descriptive status beside each figure.

Save measurement metrics, quality ledger, source hashes, selected-cell manifest, reproducible code and a self-contained interactive HTML report. Preserve the user's wording, the relational bridge, boundary sensitivities, missing internal identities and separate measurement/geometry/interpretation/prediction verdicts.
