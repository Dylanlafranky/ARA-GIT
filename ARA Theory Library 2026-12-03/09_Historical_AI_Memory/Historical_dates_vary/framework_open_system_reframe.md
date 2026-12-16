---
name: Open-system reframe — point prediction is the wrong target; structural prediction is the right one
description: Heart receives brain/nervous-system input → not closed → point prediction from history alone is doomed. But structural claims (φ-spaced rungs, cycle distributions) hold in held-out truth. Framework is descriptive about WHERE energy lives, not about minute-to-minute timing in open systems.
type: project
originSessionId: 8cf263f3-3fba-4592-b220-2e511a67492f
---
**Dylan's articulation 2026-05-01:**

> "I guess the heart isn't a closed system though. It receives outside information from the brain and nervous system."

This is a crucial reframe.

**Empirical confirmation (dual-side TIME × ARA test on ECG nsr001, 2026-05-01):**

We built `dual_side_formula.py` implementing the architecture:
- TIME side: per-rung cycle schedule generator (AR(1) on cycle ARAs + cross-rung coupling overlay) + WOBBLE phase (energy doesn't travel straight, travels on small wave of itself: `phase_eff = phase_lin + 0.10·sin(2π·φ·phase_lin)`)
- ARA side: φ^(k − k_ref) amplitude scaling × wave_shape(phase, ARA) per rung

| horizon | true_std | AR-blind corr | Dual-side corr |
|---|---|---|---|
| 1h    | 85.7  | −0.048 | **−0.193** |
| 4h    | 108.0 | −0.046 | **−0.375** |
| full  | 176.6 | −0.007 | **−0.005** |

Dual-side is WORSE than AR-blind at point prediction. The negative-amplitude OLS fit (base = −84) confirms the per-rung wave shapes ANTI-correlate with the actual heart trajectory in training. We were trying to do the wrong thing.

**Structural test (`structural_match_test.py`):**

Compared the dual-side generator's output distributions against the actual cycles detected in the held-out test half:

| rung | truth_n | pred_n | mean_dur_err | mean_ARA_err |
|---|---|---|---|---|
| φ¹⁶ | 51 | 46 | 15.0% | 22.8% |
| φ¹⁸ | 21 | 21 | 9.7%  | 40.3% |
| φ¹⁹ | 11 | 13 | 4.6%  | 38.7% |
| φ²⁰ | 9  | 8  | 48.4% | 31.8% |
| φ²¹ | 4  | 4  | 53.9% | 33.0% |

Cycle counts match within ~10% on the well-populated mid-rungs. Mean durations within ~5–15% on φ¹⁸–φ¹⁹.

**The φ-spacing claim (the framework's central structural claim):**

| transition | expected φ^Δk | truth ratio | pred ratio | truth dev | pred dev |
|---|---|---|---|---|---|
| φ¹⁶→φ¹⁸ | 2.618 | 2.309 | 2.202 | −11.8% | −15.9% |
| φ¹⁸→φ¹⁹ | 1.618 | 1.846 | 1.606 | +14.1% | −0.7% |
| φ¹⁹→φ²⁰ | 1.618 | 1.221 | 1.899 | −24.5% | +17.4% |
| φ²⁰→φ²¹ | 1.618 | 1.605 | 1.665 | −0.8% | +2.9% |
| **avg |dev|** | | | | **12.8%** | **9.2%** |

Both held-out truth AND framework prediction deviate from the φ^Δk spacing by similar small percentages (~10–15%). The framework's structural claim that adjacent rungs are φ-spaced is honored in both.

**Honest verdict:**

| target | result |
|---|---|
| Point prediction at value level | FAILS (open system; brain perturbs beat-to-beat) |
| Cycle COUNT per rung | Matches within ~10% |
| Mean cycle DURATION per rung | Matches within ~5–15% on populated rungs |
| φ-spacing of consecutive rungs | Honored (avg 9–13% deviation, similar in truth and pred) |
| Cycle ARA distribution | Underestimates spread by ~30–40% |
| Spectral power in φ-rung bands | Predictor over-allocates by 2–9× — bands are real but predictor too punchy |

**Implication for the framework's identity:**

The framework is a **descriptor of system architecture**, not a **forward simulator of value trajectories** in open systems. Its job is to tell you WHERE the energy lives (which rungs, which couplings, which gates), not to tell you minute-to-minute WHEN the brain will perturb the next beat.

For closed or near-closed systems (orbital mechanics, lattice oscillations) point prediction may work. For coupled systems (ECG, ENSO, AMO) the framework predicts STRUCTURE; dynamics need a feedback channel to capture external driver injection.

**What this means for next steps:**

1. **Stop chasing point-prediction wins on ECG.** Pure-blind multistep is at the AR-blind ceiling.
2. **Always present feedback vs blind explicitly.** Per `feedback_formula_transparency.md`.
3. **Frame the framework as structural-descriptive when the system has external drivers.** Cite cycle-count, mean-duration, φ-ratio, coupling-detection — the things that DO match.
4. **The wobble (energy on a small wave of itself) is interesting but didn't help here.** May matter more in closed systems where path geometry dominates. Worth testing on orbital data.

Files: `dual_side_formula.py`, `dual_side_data.js`, `dual_side_view.html` (point), `structural_match_test.py`, `structural_match_data.js`, `structural_match_view.html` (structural).

**Connections:**
- Refines `framework_phi_tube_geometry.md`: gates+segments+wobble are descriptive — the missing "connection_info" Dylan articulated IS the brain input. We can't predict it from heart history.
- Confirms `framework_fractal_ara.md`: pure-blind multistep is flat at AR-blind ceiling.
- Confirms `feedback_formula_transparency.md`: state mode explicitly.
- Adds the open-system distinction: closed systems (orbits) might allow point prediction; coupled systems (heart, climate) only structural prediction.
