# Battery Time investigation — measurement preparation v1

Date: 6 September 2026. Author: Astra, with one bounded Sol council review.
Orientation: up = the longer history of the continuing cell; down = a shorter response episode. No exact octave ratio is assigned.
Status: DRAFT FOR TRANSLATION REVIEW. Battery selection is authorized. This is not a frozen experiment, numbered test, predictive result or promotion of a Time hypothesis.

## Dylan's source and correction

USER PRIOR, verbatim:

> Lets go the battery first.  Charge and discharge may be child input and output but they could also be human terms for something more ''complex'' or contain overlap with what we are trying to find.

AI RESTATEMENT: choose the battery, while treating charge/discharge as external operating descriptions. Their internal relations may overlap or contain several ARA identities; neither an A/B assignment nor a complete child boundary follows from these names.

Back-translation: observe how the same cell responds to the same imposed probe as its history changes. Preserve what enters, what responds immediately, what remains afterward, and what the cell subsequently delivers; determine which ARA cut those observations support.

## First-stage six-question card

- **WHO:** one continuously tracked physical Li-ion cell, in a comparable subset of the Luh–Blank cohort. The circuit/controller and thermal environment remain named external relationships; a recorded probe episode is a candidate smaller identity.
- **WHAT:** compare the ordered relation between imposed current, terminal response and subsequent relaxation at successive check-ups. Charge/discharge, pulse boundaries, resistance and remaining voltage are not assigned Connection/Time roles in advance.
- **WHEN:** use only a completed probe/check-up and preceding records. Any later prediction targets energy delivered at the next standardized capacity check, whose actual future measurements remain withheld.
- **WHERE:** begin at the cell terminals with a declared diagnostic condition, provisionally 25 degrees C and nominal 50% state of charge. Keep the published stimulus sequence intact; positive current means into the cell only after verifying the source convention, and no ARA 0/2 pole assignment is yet frozen.
- **WHY:** locate a reproducible measurement of retained response and ordered change before testing a Time-facing interpretation. A feature that depends on arbitrary segmentation, merely repeats the supplied input, or fails measurement-quality checks cannot support that proposed cut.
- **HOW:** first audit source schema, measurement timing and a declared development subset, preserving native traces and testing a small predeclared set of physically recorded episode boundaries. Geometry and later predictive performance receive separate verdicts; other cells and regimes remain unavailable for tuning.

This card seeks fidelity approval for measurement calibration, not approval of a finished ARA Time estimator. A claim-bearing forecast still needs an explicit, reviewable transformation and update rule.

## Physical measurement contract

Record the sequence:

`pre-probe state -> signed imposed current history -> terminal response -> recorded zero-current relaxation -> later standardized function`

These are observational roles, not four independent geometric dimensions or four disjoint allocation shares.

For episode j, retain the native record

`Gamma_j = {(elapsed_s, current_A, voltage_V, diagnostic_stage, available_temperature_C)}`.

Temperature is context at its documented sampling cadence, not assumed to have pulse-rate resolution. Preserve baseline voltage, preceding stimulation, measured net charge, gross charge in each direction, and the probe's diagnostic setting. Do not treat the source's estimated state of charge as exact or independent of voltage/current history.

After checking the current sign, electrical transfers can be calculated in native units:

- `Q_in = integral max(I, 0) dt`, `Q_out = integral max(-I, 0) dt`, in coulombs.
- `E_in = integral max(V*I, 0) dt`, `E_out = integral max(-V*I, 0) dt`, in joules.

These count electrical boundary transfer. Their difference does not by itself separate stored energy, heat, chemistry or damage, and normalization does not create that separation.

Immediate voltage response and later relaxation are separately timed measurements. A voltage remaining after a finite rest is not automatically retained Connection, irreversible damage, or a failure to return to a universal ridge. Net transferred charge and incomplete equilibration must remain alternative explanations.

The published pattern includes both current directions and zero-current periods. Do not invent a separate rest following every pulse if the actual sequence immediately reverses direction. Start with the complete diagnostic sequence; a narrower pulse–rest boundary is eligible only where the source supports it. Episode-boundary sensitivity belongs in development, with frozen transfer afterward.

## Candidate source and version audit

EXTERNAL LOOKUP — documentation reviewed, no target measurements downloaded or fitted:

- [Luh and Blank, Scientific Data (2024)](https://www.nature.com/articles/s41597-024-03831-x): diagnostic sequence and data-quality description. The authors describe pulse-domain measurements as more precise than their EIS. This supports a provisional preference for pulse response, with EIS as corroboration, rather than relying on the compressed resistance view used in T466.
- [Original repository record](https://radar.kit.edu/radar/en/dataset/zYYmSEIWMwoELRCK), DOI 10.35097/1947: its metadata flags an incomplete original EIS archive.
- [EIS addendum](https://radar.kit.edu/radar/en/dataset/krk531nmj4bsshha), DOI 10.35097/krk531nmj4bsshha: supplies the corrected complete archive.
- [Version 2 result-data description](https://zenodo.org/records/14555851), DOI 10.35097/1969: updated result data; companion log DOI 10.35097/kww7jv8ajuvchcah. The Zenodo record contains only a small README redirect, not the measurements.

Before acquisition, pin matching result/log versions, obtain the schema and cell/condition map, and establish selective file access and checksums. Direct RADAR page access timed out in the web tool during preparation; indexed repository metadata and the paper were accessible. Download access is not yet verified. Initial acquisition will focus on the schema, cell map and selected diagnostic files.

Before declaring new holdouts, check whether the selected data were previously used in ARA. Prior NASA cells from T466 are development material. The reviewed sources do not establish that the Luh–Blank records are untouched throughout the notebook.

## Prospective stage after calibration

Proposed target: delivered energy at the next standardized check, using only the completed current check-up and earlier history. Capacity measurement precedes EIS within a check-up, so predicting that same capacity from its later EIS is retrospective.

Compare persistence and simple development references, a current-state/age/input model, an ordinary model with ordered raw diagnostic histories, and the ARA representation with the same permitted information and comparable fitting effort. Known future operating policy can be shared; realized future current, temperature, duration and voltage cannot be supplied as if known at forecast time.

Choose exact cohort, boundary candidates, permitted history, scales, missing-data handling, forecast rule and acceptance gates before accessing holdout outcomes. Score errors in native energy units with cell-level weighting and uncertainty; overlapping cycles are not independent cells.

Keep calendar time, cycle count, throughput and actual temperature history as rivals/context. Calendar-storage cells also experience diagnostic cycling. No normalization by the tested cell's eventual lifespan, future cycle length or final capacity is allowed.

## Fidelity limits and remaining decisions

AI ADDITIONS: the terminal probe is the proposed first measurement perspective; the whole physical cell is the proposed containing identity; later deliverable energy is the proposed functional target. Dylan has selected the battery but has not yet confirmed these exact cuts.

Information not resolved: internal spatial structure and specific electrochemical mechanisms, the complete A/B allocation, a physical Te-ARA denominator, the parent counterpart, or a universal Time coordinate. Multiple internal mechanisms may share a terminal response.

Forbidden substitutions: charge = Connection; discharge = Time; a controller label = an ARA handover; rest = no internal activity; finite relaxation = independently measured repair; two normalized traces = an independently observed complementary pair; good prediction alone = a literal fourth dimension.

The first requested decision is whether the repeated probe/retained-response relation is the correct starting cut. Exact ARA poles and the prediction operator remain open; they will be brought back explicitly before a status-bearing test.

Relevant local authority and lineage: [Test protocol](../../FableConvo/TEST_PROTOCOL.md), [Translation fidelity](../../FableConvo/ARA_TRANSLATION_FIDELITY_PROTOCOL.md), [T466 findings](../irrationality_di_ara/T466_vertical_rrdd_rab_connection_mediation/T466_FINDINGS.md), [Time working theory](../../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md).
