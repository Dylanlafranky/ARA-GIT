# Battery pulse geometry across a continuing cell’s history

6 September 2026 · Measurement calibration · Luh–Blank version 2

## The same imposed sequence reveals a changing receiver response

Six cells show a time-dependent voltage response, relaxation after reversal, and changing effective pulse resistance across repeated check-ups. Their gross incoming and outgoing charge nearly cancel, while the voltage trajectory and finite-rest residual remain structured. These are useful measured cuts for the proposed ARA investigation; **the Connection/Time phase assignment and predictive rule are still open**.

The main calibration contains **180 complete eligible episodes and 10,980 samples**. It also exposes two practical limits: a misleading source resistance label and a temperature imbalance between diagnostic stages. No future delivered-energy outcomes were opened, and no forecasting result is claimed. This report completes the approved first measurement stage.

## The measurement starts at the cell boundary

The containing identity is one continuing Li-ion cell. The current source, controller and thermal bath remain explicit external relationships. A **210 s diagnostic sequence** is a candidate child boundary, not an established ARA identity. Recorded “charging” and “discharging” name current directions at the terminals; neither determines a Connection/Time pole.

All six development cells age at 25 °C, in a 10–90% nominal charge-state window, with 1 C discharge. P050, P051 and P052 use 0.33, 1 and 1.67 C charging, respectively; replicas 1 and 2 are opened. Replica 3 and the other conditions remain sealed. There are only two cells per charging condition, so rate comparisons are descriptive.

The primary probe is at nominal 50% charge state, approached from below during the room-temperature check. The secondary probe reaches nominal 50% from above later in the same check-up. **Nominal charge state is not an independently verified identical internal state.**

| Cell | Aging charge rate | Episodes | Covered days | First 1 s response (mΩ) | Latest 1 s response (mΩ) |
| --- | --- | --- | --- | --- | --- |
| P050_1 | 0.33 C | 28 | 594.1 | 21.83 | 27.88 |
| P050_2 | 0.33 C | 28 | 594.1 | 21.91 | 29.19 |
| P051_1 | 1 C | 16 | 300.2 | 20.8 | 31.73 |
| P051_2 | 1 C | 24 | 447.9 | 21.36 | 40.66 |
| P052_1 | 1.67 C | 14 | 279.2 | 20.98 | 38.5 |
| P052_2 | 1.67 C | 10 | 174.3 | 21.26 | 41.16 |

## Reversal happens before the rest interval

The complete sequence is +current for 10 s, −current for 10 s, rest for 10 s, then +current for 60 s, −current for 60 s and rest for 60 s. A transition sample belongs to the preceding segment. This ordering matters: the negative pulse begins in the state left by the positive pulse.

Use the cell buttons within each of the next five figures. The first and latest **eligible** primary episodes are chosen chronologically. Time runs left to right; voltage and current are measured, while the intrasequence time axis is the source’s nominal sequence lookup. Axes are shared across cell choices within each figure. The three charging-cohort history figures also share axes. Time spacing is numeric, so densely sampled switch responses appear close together.

[Interactive figure: Full recorded current sequence](report.html)

[Interactive figure: Full terminal voltage response](report.html)

Centering each trace on its own pre-probe voltage reveals the shape of the response without claiming that its baseline is the same internal state. The imposed waveform is similar across these examples; the response amplitude and trajectory change. This is an input–response observation, not discovery of an autonomous waveform.

[Interactive figure: Voltage relative to each pre-probe state](report.html)

The short sequence preserves both current directions and the following rest. Its 30 s endpoint is compared with its own 0 s starting voltage. The resulting finite residual depends on preceding transfer and incomplete equilibration; it is not a direct amount of retained Connection.

[Interactive figure: Short sequence and first rest](report.html)

The long rest begins at 150 s after both signs of the long pulse. This zoom shows the remaining voltage response over the following 60 s. Its reference is the voltage at 30 s, before that subloop. The first point is still the pre-switch reading, so the immediate jump belongs to the removal of the applied current.

[Interactive figure: Long-rest trajectory](report.html)

## The path contains more than a charge/discharge label

This phase portrait plots measured current against centered voltage for each selected cell’s latest primary episode. Colour indicates the commanded segment type. Arrows and labelled time landmarks show the acquisition direction; use the time plots above to follow the order: positive → negative → rest, then repeat at the longer duration. Multiple points at similar current have different voltages; the controller label alone does not specify the response state. A loop-like portrait is compatible with ordinary battery dynamics and does not establish ARA poles.

[Interactive figure: Current–voltage phase portrait](report.html)

## Pulse resistance increases across the observed history

The next three figures retain individual cells and native milliohms. Effective 1 s pulse resistance is ΔV/ΔI from the pre-pulse state to the 1 s sample. It increases from first to latest eligible primary episode in all six cells, by **27.7% to 93.6%**. These endpoints cover different durations and are not a controlled comparison of aging rates. Within a cell, the same test is reading a changing electrical response.

All plots below run forward in days since that cell’s first eligible diagnostic. Each line is one physical cell; repeated episodes are not independent replications. All are descriptive development data.

[Interactive figure: Native 1 s response — 0.33 C charging cohort](report.html)

The two traces above are P050_1 and P050_2. Their point spacing shows the actual available diagnostic cadence, and their endpoints show the observation boundary. Different final dates and cell-specific variation prevent treating the endpoint change as a universal trajectory or lifespan fraction.

[Interactive figure: Native 1 s response — 1 C charging cohort](report.html)

The two traces above are P051_1 and P051_2. Their point spacing shows the actual available diagnostic cadence, and their endpoints show the observation boundary. Different final dates and cell-specific variation prevent treating the endpoint change as a universal trajectory or lifespan fraction.

[Interactive figure: Native 1 s response — 1.67 C charging cohort](report.html)

The two traces above are P052_1 and P052_2. Their point spacing shows the actual available diagnostic cadence, and their endpoints show the observation boundary. Different final dates and cell-specific variation prevent treating the endpoint change as a universal trajectory or lifespan fraction.

The early and sustained responses differ even within one imposed positive pulse. Comparing 10 ms, 1 s and 10 s effective response at the same check-up retains that time dependence without assigning each value a separate mechanism or adding them into a Te-ARA total.

[Interactive figure: Three response times through the cell history](report.html)

## A 0–2 display preserves a ratio, not a physical phase assignment

For this display only, s is the positive 1 s resistance divided by its first eligible value, and x = 2s/(1+s). Thus x=1 is the initial reference **by construction**. The native resistance above remains the measured quantity behind the chart. This is an exact reciprocal-ratio display; its endpoints are not measured battery singularities and it is not a Time estimator.

[Interactive figure: Reciprocal display of the same 1 s response](report.html)

## Near-balanced charge transfer leaves a finite response

Across the 180 eligible episodes, median incoming charge is **70.106 C**, median absolute net charge is **0.140 C**, and median absolute voltage residual after the long rest is **1.25 mV**. Electrical energy input minus output has median **4.50 J**. The differences are measured/calculated boundary accounts, not a decomposition into heat, stored chemistry or damage.

The two charts below separate signed net charge from the long-rest residual. Choose the same cell in each figure to compare them. A small net transfer does not erase the ordered path, but neither proves that its residue is the missing Time-facing quantity.

[Interactive figure: Signed net charge through the complete probe](report.html)

[Interactive figure: Long-rest residual across check-ups](report.html)

The distributions show the full within-cell spread of the long-rest residual in the primary diagnostic stage. A median alone would hide episodic changes and outliers. All values remain tied to six development cells; this is not a population estimate.

[Interactive figure: Long-rest residual by cell](report.html)

## Diagnostic approach remains a possible confound

There are **56 one-to-one pairs** of ascending and later descending nominal-50% episodes within 48 hours. Their median separation is **17.82 hours**; the descending minus ascending 1 s response has median **−0.428 mΩ**. This difference cannot isolate a history mechanism: the stages have fixed order, approximate charge-state matching, intervening diagnostics and residual temperature differences.

The figure shows every eligible pair for its selected cell. Pairing is chronological and frozen at 48 hours, not chosen from whichever response agrees.

[Interactive figure: Within-check-up stage difference](report.html)

The same paired episodes also differ in starting voltage. This is an ordinary alternative explanation to retain when considering a geometric history effect; nominal 50% does not guarantee identical electrochemical state.

[Interactive figure: Starting-voltage difference for the paired stages](report.html)

## The source “1 s” field matches a different sampled time

The independently calculated 10 ms resistance agrees with the source field within **0.2 mΩ in all 180 episodes** (maximum discrepancy 0.093 mΩ). The independently calculated 1 s resistance agrees in **0 of 180**; its maximum discrepancy is **3.835 mΩ**.

A subsequent diagnostic check found that the field labelled 1 s agrees with the **100 ms** calculation in all 180 episodes (maximum discrepancy 0.095 mΩ). This is consistent with a source naming/index discrepancy, whose upstream cause has not been verified. The analysis retains its original raw-data 1 s definition. The 100 ms comparison is explicitly a post-observation source audit, not a newly selected scientific result.

[Interactive figure: Source reference-field agreement](report.html)

Sequence times are nominal source timings. The recorded Unix times span the 210 s sequence and reproduce that lookup; uptime ticks are repeated within an episode and do not independently resolve the millisecond positions. The dictionary also labels current units as Ah in one cell and calls the 60 s long pulse “30 s”; the field definition, current sign and numerical timing table provide the consistent interpretation.

## Temperature filtering is strongly stage-dependent

All 247 selected diagnostic episodes have a complete sequence and pass the other signal checks. The predeclared 24–26 °C mean-temperature window retains 180 and excludes 67: **2 of 122 ascending**, but **65 of 125 descending**. This is a substantial selection limit on the paired-stage analysis. It does not disappear because the nominal operating temperature is 25 °C.

The next figures include every selected episode, with excluded observations visible. The filter was specified before opening responses; it has not been widened after seeing the result.

[Interactive figure: Episode eligibility by diagnostic stage](report.html)

[Interactive figure: Recorded diagnostic temperatures](report.html)

## What was calculated and what remains unresolved

**Measured:** terminal current and voltage; episode-level mean temperature. **Assigned by the source:** diagnostic labels and nominal timing. **Derived here:** centered voltage, timed ΔV/ΔI, finite-rest residuals, segment-aware numerical transfer integrals, chronological pairing and the display-only reciprocal chart.

The bridge is: physical cell + imposed circuit/thermal conditions → recorded terminal probe → timed response and residual → candidate retained-response relation → ordinary electrical pulse/relaxation interpretation. The step to a complete ARA A/B allocation, parent counterpart or Time coordinate is **unresolved**.

Electrical transfer is integrated separately across the six commanded segments so a pre-switch current sample is not extended into the next segment. The full-sequence trapezoid is saved as a numerical sensitivity. Sampling is sparse between some response landmarks, so these integrals are approximate. No smoothing, capacity/EOL labels or future delivered-energy data enter the calibration.

**Boundary sensitivity:** both short and long subloops remain visible inside the same complete 210 s episode. They differ in duration and prior stimulation; their comparison cannot isolate duration alone. Neither boundary is promoted to an ARA child by this result.

## Four separate conclusions

**Measurement fidelity:** the approved terminal-probe cut was retained. Raw timed response is usable for this development calibration, with the reference-label and temperature issues disclosed.

**Recurring geometry:** asymmetric, time-dependent input–response paths and finite relaxation are visible, and effective response changes across the continuing cell’s history. The same external labels contain multiple response times. The normalized plot adds a coordinate expression, not independent evidence.

**Physical interpretation:** these observations are compatible with battery pulse resistance, polarization/relaxation and history-dependent state. Internal mechanisms and a non-overlapping Connection/Time allocation are not isolated by terminal measurements alone.

**Predictive usefulness:** not tested. This stage used no future delivered-energy outcomes. All six opened cells are development material; untouched cells and regimes remain available for a later frozen comparison.

## The next decision is the ARA translation of this measured response

The strongest next step is to inspect the native paths together and select the relation that Dylan recognizes as the intended cut. Preserve the full episode and its prior state. Before a predictive test, state exactly how that relation becomes the proposed ARA coordinates and how it updates a forecast of the next standardized delivered-energy measurement.

Use independently recomputed response features instead of the misleading source 1 s field. Resolve the temperature imbalance and diagnostic-stage ordering before claiming a history-specific effect. Compare a future ARA construction with an ordinary model given the same measurements and history, plus simple persistence references, on untouched physical cells.

The open questions are whether this terminal cut sufficiently distinguishes receiver state, whether a stable complementary relation can be measured without double counting, and whether the chosen relation survives a new cell and operating regime. A later result may support a useful predictive state without establishing a universal Time mechanism.

## Source and audit record

Data: Matthias Luh and Thomas Blank, *Comprehensive battery aging dataset*, version 2 result data, DOI [10.35097/1969](https://doi.org/10.35097/1969). Source methods: [Scientific Data, 2024](https://www.nature.com/articles/s41597-024-03831-x). Current/voltage pulse records are from cell_plsv2.zip; the local manifest records archive and member SHA-256 hashes.

The preparation card preserves Dylan’s selection and overlap correction. His confirmation was “Yes, that sounds great. A detailed report with plenty of visuals afterwards would be appreciated too”. The execution specification records the selected cells, temperature window, raw-data calculations and report scope before opening measurements.

**Pivot log:** no identity, dataset, selected cohort or primary observable changed after confirmation. Timing labels were clarified from the schema. The mismatch in the source 1 s field triggered an additional 100 ms comparison, marked as an audit; the original 1 s calculation was retained. No scientific claim status or framework canon was changed.

The companion files provide the execution specification, analysis code, source manifest, per-episode metrics, quality ledger, stage pairs and selected traces. The report is a local snapshot, with no external data connection.