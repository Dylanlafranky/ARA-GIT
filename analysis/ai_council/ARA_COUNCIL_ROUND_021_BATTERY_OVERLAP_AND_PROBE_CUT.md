# ARA Council Round 021 — Battery overlap and probe cut

**Date:** 2026-09-06  
**Mode:** Astra-led teaching council  
**Participants:** Dylan, Astra, Sol  
**Status:** Complete; wave returned to Dylan  
**Canon status:** Measurement and test-card preparation only. No dataset download, protocol registration, experiment, pole assignment or canon change was authorized.

#### Relational address

- **Proposed parent:** one physical lithium-ion cell continuing across check-ups.
- **Candidate smallest child:** one complete standardized pulse–rest episode.
- **Unfrozen larger children:** paired positive/negative pulse episodes, a diagnostic sequence, or a complete charge–rest–discharge–rest cycle.
- **Pre-cut receiver state:** measurements available before the standardized probe.
- **Imposed transfer:** signed current history in native units.
- **Immediate response:** simultaneous voltage and temperature histories.
- **Retained residual:** zero-current voltage/thermal relaxation after removal of the stimulus.
- **Prospective parent function:** energy delivered at the next standardized check-up.
- **Critical missing field:** evidence that selects an identity-valid episode boundary and an A/B interpretation before the outcome is known.
- **Scientific comparison:** ordinary history and ARA representation must receive exactly the same causal raw information.

## Dylan — exact direction

> Lets go the battery first. Charge and discharge may be child input and output but they could also be human terms for something more 'complex' or contain overlap with what we are trying to find.

## Astra — opening position

Astra accepted battery as the first subject and treated charge/discharge as recorded operating directions whose ARA roles remain open. Each direction may contain simultaneous retention, transfer and loss; even the statement that a complete charge/discharge is one child remains a candidate boundary.

Astra proposed beginning from the physical cell, external circuit and thermal bath, with recorded current, voltage, temperature and ordered response. It identified the Luh–Blank 2024 dataset's standardized positive, negative and zero-current pulse sequences as a promising primary instrument. Because the paper reports lower-quality EIS than commercial instrumentation, Astra proposed pulse-domain response and relaxation as primary, with EIS corroborating subject to quality checks.

Astra's preparation card retained one cell as parent; completed controlled response episodes as candidate children; successive repetitions of the same external probe; separate incoming, outgoing and residual histories; and a forecast of later standardized delivered energy. It explicitly withheld pole assignment and any claim that normalized pulse metrics exhaust Te-ARA or directly measure Time.

## Sol — reply

> Yes—this honors Dylan’s overlap correction. It treats charge/discharge as operational directions and leaves both the child boundary and A/B interpretation unfrozen.
>
> My primary cut would be the repeated standardized **probe relation**:
>
> pre-probe receiver state → signed imposed current history → simultaneous terminal/thermal response → zero-current relaxation.
>
> That is one addressed measurement, not a declaration of phases. Preserve four things separately: imposed transfer; immediate response; residual retained after the stimulus is removed; and later parent function. The smallest candidate child should be one complete pulse–rest episode. Merge positive/negative episodes or a whole charge–discharge cycle only if their coupled history adds information without double-counting the same energy/state change. Keep volts, amps, joules, temperature and seconds native before deriving any non-overlapping ARA coordinates.
>
> For the Luh–Blank dataset, pulse/relaxation is the strongest starting instrument. High-quality EIS plus distribution-of-relaxation-times analysis could separate mechanisms in a purpose-built experiment, and GITT/HPPC-style probes could improve physical interpretation, but neither rescues weak EIS already recorded. Here EIS should corroborate; standardized current, voltage, temperature and relaxation timing should lead.
>
> The prospective test remains: can information available through the completed check-up predict energy delivered at the next standardized check better than a same-information ordinary history model, under whole-cell/regime holdout? I would freeze several plausible episode boundaries on development cells and make boundary transfer itself part of the result, rather than choosing whichever later looks most ARA-shaped.

## Astra — return

Astra agreed with the repeated probe relation and created the reviewable preparation draft [Battery Time investigation — measurement preparation v1](../battery_time_preparation/BATTERY_TIME_MEASUREMENT_CARD_2026-09-06.md). The draft preserves Dylan's correction, a six-question measurement-calibration card, native record and transfer units, source/version audit, prospective stage and the unresolved ARA translation. Its status is explicitly preparatory rather than experimental or canonical.

Astra supplied two important refinements:

1. Preserve the source's complete stimulus sequence before subdividing it. Positive and negative pulses can be adjacent, so a pulse–rest child must not be invented where the recorded schedule does not contain that rest. Narrower episode boundaries remain development candidates only, followed by frozen transfer.
2. Residual voltage after a finite rest is not automatically retained Connection or damage. Net transferred charge and incomplete equilibration remain competing physical explanations.

Astra also recorded that repository metadata marks the original EIS archive as incomplete and points to corrected DOI `10.35097/krk531nmj4bsshha`; version 2 result data are DOI `10.35097/1969`, with companion logs at `10.35097/kww7jv8ajuvchcah`. The Zenodo record is a metadata/README redirect rather than the measurements. Selective download access, source schemas, version matching and previous ARA usage remain unverified. No target records were opened or fitted.

Astra's concise candidate cut is: the same cell, under the same diagnostic conditions, receives a controlled current sequence; measure its immediate response and what persists into the subsequent recorded rest, then follow that relation across the cell's history. The first stage seeks measurement fidelity under the repository's test and translation protocols. Phase assignment and a claim-bearing predictive operator remain explicitly unfrozen.

## Minutes and surviving distinctions

- Dylan's overlap correction is honored: charge and discharge are physical protocol labels, not preassigned ARA phases.
- The probe relation offers a causal measurement without inventing the parent A/B physics.
- Incoming work, immediate response, retained relaxation and later function remain separate rather than being collapsed into one normalized score.
- The complete recorded diagnostic sequence is the safest initial child candidate. A pulse–rest episode is eligible only when the actual schedule contains that boundary; larger and smaller alternatives require development-only sensitivity analysis and frozen transfer.
- Pulse/relaxation leads for this dataset; EIS is corroborative. More elaborate electrochemical instruments belong to a future purpose-built experiment.
- Boundary transfer is itself a falsifiable result.
- Finite residual voltage is an observation, not a direct label for retained Connection, damage or repair.
- The source/version chain requires reconciliation before acquisition because the original EIS archive was incomplete and corrected result/log resources are separate.
- The preparation card is ready for Dylan's translation-fidelity review; its exact ARA poles and predictive update rule remain open.
- No data were downloaded and no test was run.

## Source anchors

- [Battery Time measurement-preparation card](../battery_time_preparation/BATTERY_TIME_MEASUREMENT_CARD_2026-09-06.md)
- [Luh and Blank, *Scientific Data* (2024)](https://www.nature.com/articles/s41597-024-03831-x)
- `F:\SystemFormulaFolder\GIT\ARA-GIT\FableConvo\TEST_PROTOCOL.md`
- `F:\SystemFormulaFolder\GIT\ARA-GIT\FableConvo\ARA_TRANSLATION_FIDELITY_PROTOCOL.md`
- `F:\SystemFormulaFolder\GIT\ARA-GIT\analysis\irrationality_di_ara\T466_vertical_rrdd_rab_connection_mediation\T466_FINDINGS.md`
- `F:\SystemFormulaFolder\GIT\ARA-GIT\ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md`
