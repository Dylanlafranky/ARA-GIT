# Battery ARA application — response-history cut for Dylan's review

Date: 9 September 2026. Author: Astra, following one Sol lineage consultation.

**Status: proposed translation, not frozen or run.** This document prepares the next ARA application. It contains no new battery measurements, prediction result or claim-status entry.

Orientation: up = the continuing cell across successive check-ups; down = its shorter terminal-response record. No exact octave ratio is assigned.

## Source and intended meaning

Dylan's current instruction, verbatim:

> OKay, this was a good firist broad stroak cut, but I think we need to run it through ARA now and not just do aa test scientifically adjacent to it.

Earlier constraint, verbatim:

> Lets go the battery first. Charge and discharge may be child input and output but they could also be human terms for something more ''complex'' or contain overlap with what we are trying to find.

Back-translation: keep one battery in view while repeatedly presenting the same kind of influence. Treat each complete measured response as a smaller-scale diagnostic view, and trace how those response shapes change, return or depart across the battery's history. The larger functional question remains its ability to deliver a later standardized energy output; a probe response is not automatically the whole battery identity.

## Six-question card

- **WHO:** the same six development cells already opened in the calibration, tracked separately. The continuing cell is the containing identity; each complete terminal probe is a smaller diagnostic view whose status as a complete natural ARA child remains unestablished.
- **WHAT:** apply the existing historical relation instrument, `R_hist = travelled path S − direct displacement D`, to the complete voltage-response shapes across check-ups. This measures departure from a direct route; it does not assign charge/discharge to Connection/Time or reconstruct their complete allocation.
- **WHEN:** successive completed ascending/room-temperature check-ups, preserving their actual dates and gaps. Show the cumulative history and the existing T470 four-observed-state local window; neither implies continuous observation between check-ups.
- **WHERE:** the existing nominal 50% state-of-charge, 24–26 °C terminal cut, with the imposed current waveform retained beside each voltage response. Higher/lower response displacement and its chronological direction remain visible; no physical 0/2 pole is assigned by this history instrument.
- **WHY:** determine how much of the measured response route an endpoint-only view loses, and whether apparent returns or changes of direction survive input, baseline and sampling checks. A positive path excess alone is insufficient: a straight route has zero excess, while noise, changed input or an unmeasured excursion can create apparent excess.
- **HOW:** use the fixed waveform metric below, preserve individual shapes and increments, and check reversal, fixed-endpoint order permutations, path-length versus number-of-check-ups, and raw-versus-centred response sensitivity. Produce a visual development report with separate implementation, geometry and interpretation verdicts; future function and untouched cells remain for a separately frozen transfer/prediction stage.

**Fidelity question:** does this place the repeated response at the right smaller scale, with the continuing battery and its energy-delivery function above it?

## Executable mathematical bridge

For eligible check-up `n`, retain all 61 voltage observations `V_n(t_i)`, current observations, baseline voltage, temperature context, timestamp and source identifiers from the existing calibration. Use the unchanged source timing lookup, `0 = t_0 < ... < t_60 = 210 s`.

The proposed response curve is

`y_n,i = 1000 * (V_n(t_i) − V_n(t_0))`, in millivolts.

The subtracted baseline is saved and plotted; centring selects response shape and does not declare the baseline irrelevant or a physical ridge.

Use fixed trapezoidal time weights:

- `w_0 = (t_1 − t_0)/2`;
- `w_i = (t_(i+1) − t_(i−1))/2` for interior points;
- `w_60 = (t_60 − t_59)/2`.

Thus `sum(w_i) = 210 s`. Define

`X_n,i = sqrt(w_i / 210 s) * y_n,i`.

The Euclidean distance `||X_a − X_b||` is the trapezoidal time-weighted RMS difference of the two observed response curves, in millivolts. This is an explicitly chosen measurement metric, not an ARA allocation or a universal physical distance. It prevents dense millisecond samples from receiving extra weight merely because more samples were recorded there; the original early-time traces remain visible, and an equal-sample-weight metric is reported as sensitivity rather than selected afterward.

For the sequence available through check-up `n`:

`S_n = sum_(j=1..n) ||X_j − X_(j−1)||`

`D_n = ||X_n − X_0||`

`R_hist,n = S_n − D_n`.

The local version applies the same calculation to the latest four observed states, once four exist. Store each signed waveform increment `X_j − X_(j−1)` and its timestamp as well as the scalar; `R_hist` alone loses direction.

Exact mathematical checks: `R_hist >= 0` within round-off; a straight monotone route has zero excess; a return along the same route can have positive excess even with zero final displacement; reversing a fixed complete sequence preserves final `S`, `D` and `R_hist`. These are properties of the instrument, not battery evidence. A fixed-endpoint permutation changes internal ordering without changing endpoint displacement, but its result is not by itself proof of physical memory or causal carryover.

## What is inherited, added and still unresolved

**Existing ARA machinery:** T470's historical path-minus-displacement and four-state local instrument, with T463/T464's separation of path amount from chronological orientation. T466 provides battery lineage and its failed mediation result; T472's directed phase-exchange construction is deferred because independent phase coordinates have not yet been justified here.

**Astra's proposed translation:** use a complete terminal-response curve as each observed state and select the fixed time-weighted waveform metric above. Sol proposed full-waveform state vectors with development-frozen scaling; the time weights are Astra's specific implementation choice and require fidelity review with the rest of this card.

**Information retained outside the scalar:** baseline voltage, imposed current, chronological direction, gaps, native response magnitude, all early/late timing structure, cell identity, temperature context and measurement exclusions. The full vector remains a joint response shape; its timepoints are not treated as independent channels or added as Te-ARA shares.

**Unresolved:** whether these terminal measurements identify any particular internal A/B pair, how probe-history geometry relates to retained functional Connection, and whether it improves later energy prediction. A continuing cell's complete Time/Connection allocation remains open; no `T_B = 2 − proxy` is constructed.

**Forbidden substitutions:** path excess = Time; positive excess = biological/physical memory; return of terminal voltage = restoration of the full cell; controller pulse boundary = natural identity handover; finite rest = repair; 61 coordinates = 61 independent identities; source sampling intervals = ARA rungs; successful accounting = a new empirical law.

## Lineage and next step

- [Existing calibration specification](../battery_time_preparation/EXECUTION_SPEC_2026-09-06.md)
- [T470 historical relation instrument](../irrationality_di_ara/T470_directional_ddrr_time_pyramid/FROZEN_PROTOCOL.md)
- [T464 historical carryover distinction](../irrationality_di_ara/T464_historical_relation_handover_carryover/FROZEN_PROTOCOL.md)
- [T466 battery findings](../irrationality_di_ara/T466_vertical_rrdd_rab_connection_mediation/T466_FINDINGS.md)
- [Current Time working theory](../../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md)
- [Six-question test protocol](../../FableConvo/TEST_PROTOCOL.md)
- [Translation fidelity protocol](../../FableConvo/ARA_TRANSLATION_FIDELITY_PROTOCOL.md)

Fidelity verdict is pending Dylan's confirmation/correction of this new waveform-state cut. The earlier terminal calibration remains valid within its recorded scope and is not reclassified as an ARA Time test. Once the cut is confirmed, record the approved scope before implementation; any later predictive claim needs its own frozen target, controls and holdout rule before outcomes are opened.
