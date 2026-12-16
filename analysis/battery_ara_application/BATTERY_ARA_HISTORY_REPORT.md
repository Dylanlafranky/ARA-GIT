# Battery response history through ARA

9 September 2026 · T475 · Confirmed response-history cut · Descriptive development analysis

## The endpoint leaves out part of the measured route

The existing ARA historical relation instrument has now been applied to **120 complete response waveforms from six continuing cells**, giving **114 observed transitions**. Each waveform is a smaller diagnostic view; the battery and its later energy-delivery ability remain the larger identity and functional question.

Every cell has positive historical path excess: the measured route is longer than the direct distance from its first response to its latest one. Excess accounts for **14.3–65.1% of sampled route length** under the declared metric. This percentage is geometric route length, not a fraction of energy, damage or information content.

In all six cells, chronological ordering gives a shorter route than every one of its 2,000 fixed-endpoint reorderings. The record is temporally organised, but gradual drift and noise also produce this result. **The cells with the largest endpoint changes do not have the largest excess:** it is not a monotone health or Time score.

This run establishes an implemented ARA history reading at the confirmed cut. It does not identify the complete Connection/Time phases or test future energy prediction.

## One response shape is one measured state

At each primary check-up, keep all 61 voltage samples from the 210 s programmed probe and subtract that probe’s starting voltage. A fixed time-weighted RMS metric compares complete curves in millivolts. Dense millisecond samples are not given extra weight just because they are numerous. The early responses and baseline are still shown separately.

**S** adds the distances between successive response shapes. **D** measures the direct distance from the first shape to the present shape. Historical **R_AB = S − D** records the extra route that an endpoint view leaves out. The signed shape changes and their dates are retained because this scalar alone cannot give direction.

The source sequence is +I for 10 s, −I for 10 s, rest for 10 s, then +I for 60 s, −I for 60 s and rest for 60 s. It is a controlled probe, not evidence that the cell naturally oscillates at those periods. Up means continuing-cell history; down means the smaller response view. No numerical octave or 0/2 pole assignment is imposed.

[Complete response shapes at four chronological points — interactive figure](report.html)

First, one-third, two-thirds and latest observed check-ups. Full probe on the left; early pulse detail on the right. Lines connect actual samples without smoothing.

The imposed schedule supplies the repeated comparison. Voltage response is free to change in amplitude, shape and relaxation. Two snapshots can look similar while their intervening shapes differ; conversely, a substantial final change can follow a relatively direct route. Neither branch is automatically repair, damage, Connection or Time.

[Signed changes between consecutive response shapes — interactive figure](report.html)

Orange means the later response is higher at that probe time; blue means lower. These are signed measured changes, not phase names. Rows are successive observed intervals and can span different numbers of days.

## Excess and endpoint displacement describe different features

The route and endpoint should be read together. P050_1 has a final direct displacement of **6.08 mV** and excess of **11.32 mV**; P052_2 has a much larger displacement of **20.22 mV** but excess of **3.38 mV**. These cells cover different durations, numbers of check-ups and aging conditions. The comparison demonstrates why raw excess cannot rank battery health.

Positive excess can arise from turns, reversals, changes in the relative parts of the waveform, or measurement/context variation. It is not automatically an internal memory mechanism. The plotted route samples check-ups; changes between them are unobserved.

[Travelled route, direct displacement and historical excess — interactive figure](report.html)

All quantities use the same complete-waveform metric in mV. Calendar gaps are drawn at their real spacing; connecting lines do not reconstruct unobserved evolution.

### Exact per-cell history summary

| Cell | Observed states | Covered days | S (mV) | D (mV) | Excess (mV) |
| --- | --- | --- | --- | --- | --- |
| P050_1 | 28 | 594.1 | 17.39 | 6.078 | 11.32 |
| P050_2 | 28 | 594.1 | 17.08 | 6.674 | 10.41 |
| P051_1 | 16 | 300.2 | 13.97 | 10.47 | 3.502 |
| P051_2 | 24 | 447.9 | 27.77 | 20.06 | 7.713 |
| P052_1 | 14 | 279.2 | 21.03 | 17.27 | 3.753 |
| P052_2 | 10 | 174.3 | 23.6 | 20.22 | 3.377 |

## The observation window is part of the reading

Cumulative path amount grows as more transitions are observed. A four-state local reading holds the number of transitions at three, but those windows still span unequal time. Most check-up gaps are about 21 days; the largest is about 62.6 days. A sparse record can miss detours and returns.

The first three states have no four-state value. These missing entries remain undefined rather than being replaced by zero. All six cells remain development material; 120 repeated observations are not 120 independent cells.

[Local four-state excess and observation gaps — interactive figure](report.html)

Top: the latest four observed states. Bottom: actual gap since the previous eligible primary check-up. The two panels share their calendar axis.

[Path amount against number of observations — interactive figure](report.html)

Each panel retains one cell. This view changes the horizontal axis from days to observed transitions; it does not convert the measurement into a physical clock.

## Chronological routes are shorter than reordered routes

For every cell, all 2,000 reorderings of the internal states have more excess than the chronological record. The first and last states remain fixed, so this comparison changes route order while leaving direct displacement unchanged.

This shows that nearby-in-time observations tend to form a more economical route through measured response space. Smooth degradation, stable operating progression and correlated measurement variation can also do this. The comparison does not isolate causal carryover or prove that the battery stores this geometrical path. Reversal preserves final S, D and excess, so the scalar cannot distinguish forward from backward chronology.

[Fixed-endpoint order reference — interactive figure](report.html)

Histogram: 2,000 reordered paths for the selected cell. Orange line: chronological result. This is a descriptive reference distribution, not a success gate or universal p-value.

## Changing the metric changes the amount

Positive excess remains in all cells under both planned alternatives: equal weight per recorded sample and time-weighted uncentred voltage. The exact fractions change, sometimes appreciably. The early sampling pattern and the retained voltage baseline therefore matter to the numerical result.

All readings are retained; none was selected afterward for a stronger effect. The primary metric weights the response by nominal elapsed time. Equal-sample weighting gives greater influence to the densely sampled pulse transitions. Uncentred voltage includes the changing pre-probe state as well as the response.

[Metric sensitivity by cell — interactive figure](report.html)

Dots show excess divided by the total sampled route under each declared metric. This is a route fraction, not an ARA phase allocation or a battery efficiency.

## The input and baseline are close, but not identical

The largest successive current-waveform difference is **7.47 mA RMS**, compared with programmed pulses near 1 A. The pre-probe voltage range across a cell’s recorded history is **1.9–18.5 mV**, and the within-cell temperature ranges are **0.41–1.12 °C**. All records pass the inherited 24–26 °C criterion, but they are not identical internal states.

These measurements remain possible contributors to the response route. Current, voltage baseline and temperature are shown in their own units. They are not added to the response vector as interchangeable shares, and this run does not claim to have removed their effects.

[Observed input and context changes — interactive figure](report.html)

Successive changes in imposed current waveform, pre-probe voltage and mean temperature. First-state changes are undefined. The plots expose context variation without interpreting it as a causal explanation.

## Direction needs the path, not only its length

The signed transition heatmap retains how each part of the response changed. This companion two-coordinate view makes chronological direction easier to see using the first positive pulse’s 1 s and 10 s voltage responses. It is a projection; it omits the rest of the waveform and does not supply an independent A/B pair or Di-ARA.

[A two-coordinate view of response history — interactive figure](report.html)

Arrows follow check-up order. Both coordinates come from the same measured voltage wave. Neither is a complete independent ARA phase.

## Why positive excess alone is insufficient

An exactly straight monotone path has zero excess. An out-and-back path has positive excess even when its endpoint returns to its start. Independent measurement noise around an unchanged latent state can also produce substantial excess. These synthetic examples test the instrument’s meaning; their scale is arbitrary and is not a battery noise estimate.

[Synthetic instrument checks — interactive figure](report.html)

Illustrative two-dimensional states only. The noisy example has a fixed latent state and independent simulated measurement error; its travelled path is nevertheless nonzero.

## The bridge from the cell to this ARA reading

**Physical identity:** a continuing Li-ion cell coupled to the circuit/controller and thermal environment. **Raw measurement:** its complete terminal voltage response and imposed current under the source protocol. **Transformation:** voltage relative to the observed start, followed by a fixed trapezoidal time-weighted waveform distance. **ARA instrument:** the T470/T463/T464 lineage’s historical path-minus-displacement, plus retained direction and a local four-state view. **Bounded result:** the endpoint omits measurable sampled route geometry.

The weights are w₀=(t₁−t₀)/2, wᵢ=(tᵢ₊₁−tᵢ₋₁)/2 for interior points and w₆₀=(t₆₀−t₅₉)/2. They sum to 210 s. Each coordinate is Xₙ,ᵢ=√(wᵢ/210 s) × 1000[Vₙ(tᵢ)−Vₙ(0)]. Distances and accumulated amounts are in mV.

This is an operational state metric; it is not a literal spatial distance inside the battery. The full waveforms, weights, signed increments and native context are saved. The baseline is retained outside the centred metric. No fitted endpoint, lifespan or future function determines the coordinates.

The current records were already viewed in the broad calibration. The new operator and sensitivities were recorded before this calculation, but this is development work, not a blind discovery or transfer test.

### The accumulated trace has a built-in direction of growth

Appending a state adds a step of length l, while direct displacement can increase by at most l. Therefore the change in excess is l − change in D ≥ 0: cumulative historical excess cannot decrease. This follows from the triangle inequality, even for noise-only observations. Its upward trend is not independent evidence for irreversible physical change or an arrow of Time. The local four-state trace can rise or fall as its observation window moves; signed waveform increments retain additional direction.

## Separate verdicts

**Translation:** Dylan confirmed the new cut with “Yes — that is the intended cut.” The continuing cell, smaller response view and larger energy-delivery function were preserved.

**Implementation:** 56 arithmetic, scope and source-preservation checks pass. A separate direct weighted-sum calculation reproduces the full path and local windows; the maximum full-path discrepancy is about 2.1×10⁻¹⁴ mV. Exact reversal and synthetic straight/return checks pass. These checks validate calculation, not physical theory.

**Geometry:** the historical response route contains excess beyond endpoint displacement, has structured chronological ordering, and depends on the declared metric and observation window.

**Physical interpretation:** complete Connection/Time phases, causal memory, repair/damage and fractal scale transfer remain unresolved. Input/context changes and measurement noise have not been independently removed.

**Prediction:** not tested. No untouched-cell, EIS, capacity or future delivered-energy outcome was opened.

**Pivot log:** no change of confirmed identity, primary stage, cohort, waveform metric, window or interpretation after approval. Fixed weighting and raw/centred alternatives were declared before the run. All exclusions are inherited from the prior calibration; two primary episodes were excluded there for temperature.

## The next bridge is independent function

This ARA layer gives us a concrete history object to carry forward: the current full response, its signed route and its sampled historical excess. The next question is whether that history helps explain or predict the battery’s ability to perform another standardized energy-delivery function.

Before opening new function outcomes, freeze a comparison using the same permitted inputs and history for ARA and conventional models, plus simple current-state and persistence references. A positive result must survive untouched cells; a negative result would constrain this particular history representation.

The remaining geometric question is how the diagnostic relates to retained Connection and its counterpart. We have not answered that by defining the other phase as a remainder. The main empirical questions are which parts of the route reflect changed input/context, which persist in independently measured function, and whether the representation transfers across cells and measurement schedules.

## Sources and reproducibility

Data: Matthias Luh and Thomas Blank, *Comprehensive battery aging dataset*, version 2, [DOI 10.35097/1969](https://doi.org/10.35097/1969); source methods in [Scientific Data (2024)](https://www.nature.com/articles/s41597-024-03831-x). This run reads only the prior six-cell calibration’s saved primary pulse records. Archive/member hashes remain in that calibration’s manifest; this run records checksums of its immediate inputs, approved execution specification and analysis script.

The local companion files are `EXECUTION_SPEC_2026-09-09.md`, `analyze_history.py`, `validate_history.py`, `results/source_manifest.json`, `results/history_metrics.csv`, `results/waveform_states.csv`, `results/order_reference.csv`, `results/cell_summary.csv`, `results/validation.json` and the light/dark SVG exports in `figures/`. The Markdown companion preserves the narrative and exact table. The portable report is a local snapshot, with no live external connection.