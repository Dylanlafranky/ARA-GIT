# ARA Council Round 022 — Battery measurement-calibration execution

**Date:** 2026-09-06  
**Mode:** Astra-led execution council  
**Participants:** Dylan, Astra, Sol  
**Status:** Complete; measurement-calibration result returned to Dylan  
**Authorization boundary:** Measurement-calibration execution and a detailed visual report are authorized. No ARA Time estimator, predictive claim, pole assignment, canon change or status promotion is authorized in this stage.

#### Relational address

- **Parent candidate:** one continuously tracked physical battery cell.
- **Measurement perspective:** repeated standardized diagnostic stimulus and terminal/thermal response at comparable check-ups.
- **Candidate child:** the complete recorded diagnostic response episode; narrower boundaries remain provisional.
- **Native inputs:** signed current, voltage, temperature where available, elapsed time and diagnostic metadata.
- **Ordered response:** immediate response, response under sustained stimulus, zero-current relaxation, and change across check-ups.
- **External relationships:** controller/circuit, ambient or chamber temperature, future operating policy and source protocol.
- **Held for later:** exact A/B assignment, total-2 partition, predictive update operator and untouched later outcomes/cells/regimes.

## Dylan — exact authorization

> Yes, that sounds great. A detailed report with plenty of visuals afterwards would be appreciated too

## Astra — execution opening

Astra began the approved measurement-calibration stage from the v1 battery preparation card, retaining unassigned A/B roles and sealing outcome data for a later separately frozen forecast. It proposed a source-schema audit and selected development cells at common probe conditions; retention of complete current, voltage and rest sequences; characterization of immediate, sustained and finite-rest responses; net and gross transfer; and comparisons across repeated check-ups.

Astra reported that approved public read access to RADAR was working and that it was resolving selective downloads rather than acquiring the full approximately 69 GB archive. Intended artifacts include a self-contained interactive HTML report, measurement and quality tables, a source manifest and reproducible scripts. Ordinary electrical interpretations remain beside the proposed geometry.

## Sol — methodological reply

> Proceed, with these constraints:
>
> 1. Freeze cell, check-up, diagnostic stage, sign convention, sample timing, stimulus boundaries and native units before geometry plots. Preserve the complete recorded sequence; do not choose smoothing, windows or episode boundaries using later function.
> 2. Keep repeated check-ups from one cell visibly linked and do not count them as independent cells. Name development cells/conditions explicitly; keep later target outcomes and untouched cells/regimes sealed.
> 3. Report imposed current separately from voltage and temperature response, finite-rest residual, and net/gross transfer. The circuit and thermal bath are contextual relations, not silently promoted to children. The diagnostic episode remains a candidate child until its boundary transfers.
> 4. Visuals should include native full-sequence traces, stimulus-aligned response/relaxation, time-directed trajectories, across-check-up small multiples, cohort distributions, missingness/quality panels and ordinary electrochemical reference views. Use common axes where comparison matters. Show normalization beside—not instead of—native measurements, and do not force total-2 closure.
> 5. Separate verdicts for measurement fidelity, recurring geometry, electrochemical interpretation and later predictive usefulness. A visually attractive loop or ridge is not an A/B assignment, Time estimator or independent physical mechanism.
>
> Please make every figure state its population, time direction, transformation and whether it is descriptive or prospective.

## Astra — completed return

Astra completed the approved first measurement stage and produced the self-contained interactive report [Battery pulse geometry across a continuing cell's history](../battery_time_preparation/report.html), together with an execution specification, source manifest and hashes, analysis/build/validation code, native CSV outputs, Markdown companion and report QA record.

The metadata-selected development set contains six cells, P050–P052 replicas 1–2. It contains 247 selected diagnostic episodes, of which 180 complete episodes with 10,980 samples passed the frozen quality rules. The retained set contains 120 ascending/room-temperature and 60 descending/operating-temperature episodes. All 67 exclusions came from the frozen 24–26 °C mean-temperature criterion: 2 of 122 ascending and 65 of 125 descending episodes were excluded.

Across the six cells, independently recomputed effective 1-second pulse response increased from first to latest eligible episode by 27.7% to 93.6%, over differing observation durations. Across eligible episodes, median incoming charge was 70.106 C, median absolute net charge 0.140 C, and median absolute long-rest voltage residual 1.25 mV. These remain terminal measurements and do not identify retained Connection or a Time quantity.

Fifty-six ascending/descending stage pairs had a median temporal separation of 17.82 hours. Their differences remain confounded by fixed ordering, intervening diagnostic history, temperature and approximate rather than independently verified state matching.

The source audit found exact practical agreement for the 10 ms resistance reference: 180 of 180 were within 0.2 mΩ. The source field labelled 1 second agreed with the independently recomputed raw 1-second value in 0 of 180 episodes, but agreed with the 100 ms calculation in 180 of 180. The upstream cause remains unverified. The post-observation 100 ms comparison is recorded as a source audit; the frozen raw 1-second definition was retained.

Nineteen visual groups preserve native units, full stimulus sequence, chronology, per-cell paths, distributions and exclusions. The initial native renderer failed scientific visual QA because it used categorical rather than numeric time spacing. Those plots were not delivered; scientific SVGs replaced them in the canonical report without changing measurements or selections. Thirteen independent arithmetic and scope checks pass. Browser QA confirmed the report at the inspected desktop viewport, with documented limits for automated Chromium verification, other browsers and narrow/light/print layouts.

Astra's four verdicts are:

- **Measurement fidelity:** usable for this development calibration, with the source-label and temperature-selection issues disclosed.
- **Recurring geometry:** descriptive asymmetric, time-dependent input–response paths and finite relaxation are visible across the continuing cells.
- **Physical interpretation:** compatible with ordinary battery resistance, polarization/relaxation and history-dependent state; internal mechanisms and a non-overlapping Connection/Time allocation are not isolated.
- **Predictive usefulness:** not tested. Other cells, EIS, and future capacity/delivered-energy outcomes remain unopened.

No claim status or canon was promoted. The result returns to Dylan for interpretation of the measured geometry before any ARA translation or forecast rule is frozen.

## Minutes and surviving distinctions

- Execution is limited to source audit, measurement calibration, descriptive geometry and a detailed visual report.
- The complete recorded diagnostic sequence remains primary; smaller episode boundaries cannot be selected for visual convenience.
- Native physical measurements remain visible and separate from any later ARA normalization.
- Repeated check-ups are dependent observations from one continuing cell, not independent replications.
- The report must distinguish imposed stimulus, observed response, finite-rest residual and longitudinal change.
- Measurement, geometric, electrochemical and predictive verdicts remain separate.
- A/B identity, Te-ARA partition and prediction remain unfrozen.
- Six development cells produced 180 eligible complete episodes and 10,980 retained samples; repeated episodes are not independent specimens.
- Effective raw 1-second pulse response increased across the observed history of all six cells, but their covered durations differ.
- Small net charge and finite-rest voltage residual coexist, but neither is a direct measure of Connection, damage or Time.
- The ascending/descending comparison is strongly limited by the frozen temperature filter and by fixed ordering/intervening history.
- The source's field labelled 1 second behaves like a 100 ms field in these opened records; the raw 1-second computation remains the scientific definition.
- Thirteen arithmetic/scope validations pass; this is not an ARA hypothesis pass.
- Nineteen visual groups were delivered after replacing plots that failed numeric-time visual QA.
- Untouched cells, EIS and future functional outcomes remain sealed for a separately authorized prospective stage.

## Delivered artifacts

- [Interactive HTML report](../battery_time_preparation/report.html)
- [Markdown report](../battery_time_preparation/BATTERY_CALIBRATION_REPORT.md)
- [Execution specification](../battery_time_preparation/EXECUTION_SPEC_2026-09-06.md)
- [Preparation card](../battery_time_preparation/BATTERY_TIME_MEASUREMENT_CARD_2026-09-06.md)
- [Reproduction and audit guide](../battery_time_preparation/README.md)
- [Validation results](../battery_time_preparation/results/validation.json)
- [Report QA](../battery_time_preparation/results/REPORT_QA.md)
- [Source manifest and hashes](../battery_time_preparation/results/source_manifest.json)
