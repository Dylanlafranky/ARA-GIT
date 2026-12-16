---
name: Compass refinements — tanh tick + log rung weights
description: Two architectural refinements to compass vehicle (Dylan 2026-05-03). Tanh-saturation continuous tick lifts h=3 MAE −2.5%; log rung weights lift h=24 R²(pers) +0.08, dir +2.3pp. Different horizons benefit from different refinements.
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---
Tested 2026-05-03 in `compass_continuous_logweight_test.py` on ENSO monthly refit, strict-causal.

**Two refinements suggested by Dylan, both validated:**

1. **Soft-tanh continuous tick**: replace `step = sign(δ) × min(|δ|, step_mean·φ)` with `step = step_mean × tanh(δ / step_mean)`. Wave wiggles directionally with finer resolution — small predicted Δ → small step, large Δ saturates near step_mean. Dylan: "Tighten event tick happening to be like X under the measurement of whats being measured ... so it can wiggle directionally a bit more."

2. **Log rung weights**: replace `RW = φ^(-|k-k_ref|)` with `RW = 1/(1+log(|k-k_ref|+1))`. Flatter weights let distant rungs contribute more. Dylan: "Maybe we need the log scaling between sub-systems."

**Results (ENSO monthly refit, 528 forecasts):**

| variant | h=3 corr | h=3 MAE | h=24 R²(pers) | h=24 dir |
|---|---|---|---|---|
| BASELINE (φ + binary) | +0.759 | 0.475 | +0.279 | 66.5% |
| CONT (φ + tanh) | +0.777 | 0.463 | +0.243 | 64.9% |
| LOG (log + binary) | +0.762 | 0.466 | +0.357 | 68.8% |
| BOTH | +0.776 | 0.458 | +0.299 | 66.3% |

**Horizon-dependent rule:**
- **Short lead (h=3)**: tanh tick + log weights gives best (MAE 0.458, −3.6% from baseline)
- **Long lead (h=24)**: log weights alone gives best (MAE 0.918, R²(pers) +0.36, dir 68.8%)

**Why each helps where:**
- Tanh tick: lets compass take small steps when framework is uncertain → bounded short-lead drift
- Log weights: distant (long-period) rungs carry more signal at long lead → fresh long-period info contributes properly

**How to apply:** Use BOTH at h ≤ 6mo. Use LOG only at h > 6mo. The tanh tick adds noise that compounds at long horizons; log weights are universally helpful but more important at long lead.

**Additional methods tested 2026-05-03:**

- **GATE_SMOOTH (camshaft phase gate)** — per-rung contribution multiplied by 0.5×(1+tanh(slope×(cos(θ)+(1−2v)))) where v = 1/(1+ARA_k). Adds +0.003 corr at h=3, +0.014 at h=6. Keep in stack.
- **REVERSE (adjacent-rung product coupling)** — each rung k gets kick from a_k·a_{k+1}·cos(θ_k)·cos(θ_{k+1}) at weight 1/φ⁴. Tiny but positive (+0.001 corr at h=3, +0.001 at h=6). Keep.
- **DIAMOND (ARA-weighted phase shift)** — applying phase rotation by (ARA-φ)·π/(2φ) per rung. **Neutral**. Same information as raw cosine. Skip.
- **GATE INERTIA (step-rate bounding)** — limit step magnitude change between τ and τ+1. **Actively harmful** — direction at h=3 drops 58.7% → 44.6%. Over-smooths the forward random walk. Skip; this method belongs in regression contexts not the compass.

**Final stack** (CONT + LOG + GATE_SMOOTH + REVERSE) gives the best ENSO monthly-refit results we've achieved:
- h=3: corr +0.781, MAE 0.454, dir 59.1%
- h=6: corr +0.430, MAE 0.718, R²(pers) +0.119

**Framework finding:** the compass's forward-walk physics is incompatible with rate-bounding (inertia). Methods that constrain *how much the prediction can move per step* break the directional integration. This is a meaningful constraint on which framework concepts transfer between architectures.

**Files:**
F:\SystemFormulaFolder\TheFormula\compass_continuous_logweight_test.py
F:\SystemFormulaFolder\TheFormula\compass_continuous_logweight_data.js
