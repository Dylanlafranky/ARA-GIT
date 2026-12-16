---
name: ACT/OLD predictor crossover horizon
description: 2026-05-04 — actual-values vs structured-wave predictors crossover at system-specific horizons. ENSO at h≈8.8mo (φ⁻³·⁵×home, below); ECG at h≈109 beats (φ⁺¹·⁷⁵×home, above). Both involve exponent 1.75 = 7/4 with sign depending on whether system is closed (ENSO+SOI) or open (single-channel ECG).
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---
## What the test answered
Two predictors, same topology coordinates:
- **ACT** (actual-values): v(h) = v_now + Σ amp×(cos(θ+2πh/p) − cos(θ))
- **OLD** (structured wave): v(h) = mean + Σ rung_weight × amp × cos(θ+2πh/p)

ACT wins at short lead, OLD wins at long lead. Where do they cross?

## Empirical crossovers
ENSO (NINO 3.4 monthly, 492 anchors, 18 horizons):
- Crossover h ≈ 8.8 months
- Home period 47 months
- Ratio 0.187 ≈ φ⁻³·⁴⁹ (offset −3.49 φ-rungs below home)

ECG (PhysioNet nsr001, 17 anchors, 18 horizons):
- Crossover h ≈ 109 beats
- Home period 47 beats
- Ratio 2.328 ≈ φ⁺¹·⁷⁶ (offset +1.76 φ-rungs above home)

## The 1.75 (= 7/4) pattern
- ENSO offset: −3.49 ≈ **−2 × 1.75**
- ECG offset: +1.76 ≈ **+1.75**
- 1.75 = 7/4, possibly related to (π−3)/π·(some φ-power) or a Fibonacci-style ratio

Not yet derived analytically; observed empirically across two domains.

## Hypothesis: sign depends on closed vs open
- **Closed systems** (with a tight matched-rung partner like NINO+SOI): crossover BELOW home period. The partner stabilises the structured wave faster, so OLD takes over earlier.
- **Open systems** (single-channel like ECG, without a partner at home rung): crossover ABOVE home period. v_now anchoring stays useful longer because no partner constrains the structured prediction.

## Practical canonical-predictor formulation
Don't bake in a single constant. Use horizon-conditional smooth blend:

```
weight_act(h) = sigmoid(steepness × (cross_h - h) / cross_h)
predict(h)    = weight_act × predict_act(h) + (1 - weight_act) × predict_old(h)
```

Where `cross_h` is either:
- Measured per system from a calibration window, OR
- Set as `home_period × φ^(±7/4)` with sign by closed-vs-open

## Files
- F:\SystemFormulaFolder\TheFormula\crossover_horizon_test.py
- F:\SystemFormulaFolder\TheFormula\crossover_horizon_data.js

## Status
- Two-system empirical confirmation
- Pending: derive 7/4 from framework first principles
- Pending: test on a third domain (geophysical or astrophysical) to firm up the closed-vs-open sign rule
