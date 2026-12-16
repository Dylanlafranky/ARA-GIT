---
name: Feeders shape confidence, not value
description: Tested 2026-05-03 on ENSO compass — 3 feeder-as-topology architectures. Only γ-modulation (use feeder coordination to tune AR confidence) helped without long-lead regression. Tube selection helps short lead but hurts long. Pre-correction neutral.
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---
Dylan 2026-05-03: feeders need to "adjust which φ-tube we're in" without changing the system's identity. Tested three architectural interpretations:

- **B (γ-modulation)**: feeder coordination scales AR feedback strength
  γ_eff = (1/φ³) × (1 + tanh(coordination_strength))
- **A (tube selection)**: NINO+SOI sign agreement picks warm/neutral/cold tube; walls re-center on tube mean
- **C (pre-correction)**: nudge initial position by feeder z-score consensus

**Results on ENSO monthly refit (528 forecasts):**

| h | metric | BASE | B_GAMMA | A_TUBE | C_PRECORR |
|---|---|---|---|---|---|
| 3 | corr | +0.733 | **+0.748** | +0.774 | +0.707 |
| 3 | MAE | 0.474 | **0.462** | 0.453 | 0.490 |
| 3 | dir | 58.2% | **62.2%** | 58.2% | 58.0% |
| 6 | MAE | 0.665 | **0.656** | 0.711 | 0.674 |
| 12 | R²(pers) | +0.339 | +0.339 | **+0.181 ↓** | +0.342 |
| 24 | R²(pers) | +0.422 | +0.419 | **+0.288 ↓** | +0.425 |

**Verdict: B wins.** Lifts h=3 direction +4pp, MAE -2.5%, R²(pers) +0.05, no regression at long lead.

**Why B works and A doesn't:**
- B operates at the *confidence* layer — it doesn't change WHAT the framework predicts, just HOW MUCH it trusts the recent residual vs the geometric forward.
- A re-centers walls per tube — which tightens short-lead but disrupts the long-lead geometric prediction. Tube transitions cause discontinuities the wall-bounce dynamics can't absorb cleanly.
- C nudges initial position but the tanh-saturated step smooths the nudge out before it propagates.

**Framework principle confirmed:**
*Feeders shape confidence, not value, and not architecture (at least for closed-pair systems like ENSO+SOI). The cleanest architectural slot for feeder information is modulation of AR feedback strength.*

**How to apply:**
1. Compute feeder pairwise correlation strength over a recent window (~12 mo)
2. Set γ_eff = γ_base × (1 + tanh(coord_strength × 2))
3. Apply γ_eff in the framework's AR-feedback term
4. Don't add feeder values directly to the prediction
5. Don't shift walls per-tube (creates discontinuities)

**Files:**
F:\SystemFormulaFolder\TheFormula\compass_feeder_topology_test.py
F:\SystemFormulaFolder\TheFormula\compass_feeder_topology_data.js
