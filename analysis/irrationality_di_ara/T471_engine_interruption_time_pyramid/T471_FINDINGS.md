# T471 findings — engine interruption as a Time-thread calibration

## Answer first

The engine is a useful **calibration subject for upward handover propagation**, but this public record instantiates only part of the proposed RRDD Time pyramid.

Across 120 eligible fuel-cut episodes in 33 real gasoline-engine bench trajectories, a commanded fuel interruption opens a strongly asymmetric child response and fuel restoration starts a reclosure. On the 13 untouched holdout trajectories:

- the median combined Connection loss during interruption is `1.5975` on the constructed 0–2 scale;
- median restoration support is `0.9139`;
- only `44.3%` of events return within 10% of their pre-cut Connection coordinate by ten seconds;
- the combined state detector identifies onset with a median `0.2 s` delay and release with a median `0.3 s` delay;
- fast CO2 and O2 children respond at a median `0.3 s`, while their median recovery after fuel restoration takes `6.5 s` and `5.9 s` respectively;
- the retained ordered-path excess has median final `R_AB = 26.49` in unnormalised three-coordinate path units.

This is evidence for a reproducible **interruption → child opening → delayed reclosure → retained history** geometry. It is not evidence that the engine sees the externally commanded cut in advance, and it is not yet a direct measurement of a universal Time field.

## Exact relational address

| Layer | Physical identity in T471 | ARA role | What is missing |
|---|---|---|---|
| apparatus | controlled gasoline-engine bench | containing experimental system | not assigned an ARA coordinate |
| parent | active combustion–exhaust subsystem | renewed parent identity | whole-engine output/torque is not recorded dynamically |
| input child | fuel available → cutoff → restored | interruption/replenishment branch | fuel flow is represented by the cutoff command, not measured mass flow |
| fast grandchildren | CO2 and exhaust O2 residuals | rapid conversion/information response | exhaust transport delay remains present |
| slow grandchildren | exhaust and catalyst temperatures | retained thermal/connection response | oil pressure/temperature is absent |
| controls | speed, load, lambda and ignition | measured context/distortion | drive-cycle scheduling can anticipate some cuts |
| history | excess path through fuel, fast and slow coordinates | `R_AB` recorder | not Time itself |
| inferred complement | `T_B = 2 - C_A` | Time-facing accounting share | not independently observed |

The output labelled `O2` is **exhaust oxygen**, not an intake-oxygen input. Oil is not measured in the Bosch trajectories. Therefore the intuitive fuel–oxygen–oil pyramid is only partially present here and must not be back-filled from theory.

## What physically happens

Fuel cutoff is an exact controller event. The fast gas children respond first: holdout median onset is `0.3 s` for both CO2 and O2. The thermal children respond less consistently because a short fuel cut can end before the exhaust/catalyst mass moves enough to cross the frozen residual threshold. This is the expected branch asymmetry: rapid chemistry is nested inside slower stored heat.

Restoring fuel does not instantly restore the exhaust state. The combined detector can recognise the release quickly because it uses controls and child state together, but the physical CO2/O2 residuals take several seconds to return. At `+5 s` after release, median holdout `C_A` has risen to `1.474`, while the pre-interruption median is about `1.6–1.7`. The difference between event recognition and physical recovery is a central result, not a model error.

## Detection is not prediction

On untouched holdout trajectories, current cutoff reconstruction achieves:

| Inputs | Average precision | ROC AUC | Balanced accuracy |
|---|---:|---:|---:|
| controls only | 0.915 | 0.997 | 0.969 |
| children only | 0.672 | 0.984 | 0.919 |
| controls + children | 0.924 | 0.998 | 0.972 |

The cutoff prevalence is only `0.0221`, so child-only reconstruction is real. However, controls alone are stronger because fuel cuts are embedded in a repeatable drive cycle.

For onset within the next one second, combined average precision falls to `0.112` against prevalence `0.00736`. Controls alone retain `0.0875` and children alone `0.0664`. The remaining forecast is therefore substantially schedule-facing. It does **not** establish that the engine state predicts a freely imposed external interruption.

The correct next causal calibration is a bench record with randomised or otherwise unforeseeable cut timing. Under that design, a pre-onset child forecast should collapse to chance while post-onset handover recovery should remain.

## ARA interpretation

T471 fits the working Time theory at the following bounded level:

1. current Connection and conversion quality can fall rapidly after an input child is removed;
2. alternative children move with different lags, so the parent response is not a pure mirror;
3. restoration begins a reclosure but often leaves current-state non-closure and ordered path history;
4. `R_AB` remains non-negative and unchanged by chronological reversal, while signed path orientation reverses exactly;
5. the complement `T_B` exposes unallocated parent participation but adds no independent measurement by itself.

The visible thread overlaps may form triangle-like regions as fast and slow branches separate and reconverge. They are retained as an **unscored visual by-product**, exactly as requested. No event or forecast is selected from a triangle in T471.

## Transfer and physical crosswalk

The LiU-ICE transfer uses a real intake-manifold leak introduced near 120 seconds. Relative to a matched no-fault run, median air mass flow falls by `2.07 g/s` for the 4 mm leak and `2.25 g/s` for the 6 mm leak, while intake-manifold pressure changes by `+1.74 kPa` and `+7.61 kPa`. This supports propagation through an alternative air/connection child, but it is a single fault onset without recovery and does not transfer the full loop.

The EPA Honda L15B7 crosswalk contributes 190 usable steady-state operating points with physical torque, fuel flow, rail pressure, coolant temperature, oil-sump temperature and exhaust temperatures. It confirms the architecture: fuel is a conversion input, oil temperature belongs to connection-quality support, and torque is a parent output. Because these are steady points rather than one interrupted history, they cannot test handover timing.

## Evidence ladder

| Claim | T471 reading |
|---|---|
| exact commanded interruption exists | observed |
| child response propagates after the command | observed and holdout-replicated |
| fast and slow children are asymmetric | observed |
| restoration and retained history coexist | observed |
| current child state reconstructs interruption | supported |
| child state forecasts an externally imposed cut | not isolated from drive-cycle schedule |
| full fuel–oxygen–oil RRDD pyramid | not observed in one source |
| death/terminal handover | not tested |
| unique Time field or universal equation | not tested |

## Recommended continuation

Keep this relational address and move to a time-resolved engine or rotating-machine bench with:

- randomised fuel or air interruption times;
- direct intake air/oxygen and fuel-flow measurements;
- oil pressure and oil temperature as connection-quality support;
- torque/power as the parent identity output;
- repeated interruption and restoration episodes across multiple engines;
- development engines and untouched engine-level holdouts.

That experiment can test the intended directional chain directly:

`support input → grandchild conversion → connection quality → parent output → restoration/non-closure → R_AB carry-over`.

The triangle hunch can remain on every phase plot, but it should become a target only if its appearance is frozen prospectively and predicts a later parent event across unseen engines.
