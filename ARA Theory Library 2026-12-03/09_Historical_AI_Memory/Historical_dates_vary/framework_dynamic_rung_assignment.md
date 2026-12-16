---
name: Dynamic per-rung partner assignment
description: 2026-05-04 — populating ALL rungs (φ³–φ¹²) with dynamically-discovered partners breaks h=12 dead zone (R²p +0.151 → +0.451) and lifts h=24 corr +0.116 → +0.172, dir 71.1% → 72.7%. Each partner system gets matched-rung boost only at its DOMINANT rung; same partner at adjacent rungs over-counts.
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---
Dylan asked 2026-05-04 to populate ALL rungs with the best subsystem partner found from training data, dynamically per refit. Strict-causal: per-refit assignment uses arr[:t] only.

## Algorithm
At each rolling refit origin t (training data = arr[:t]):
1. For each rung k in φ³..φ¹²:
   - skip if 2 × period > training_span (rung-pinning rule)
   - compute causal Butterworth bandpass of NINO and each candidate at this rung
   - score each candidate by |corr| × √(rel_power) on warm-stripped tail
2. Find each PARTNER's dominant rung (peak score across rungs)
3. Per-rung pick best partner; mark "matched" only at the partner's dominant rung
4. Anti-phase + dominant + |corr| > 0.20 → matched-rung weight (×5 boost)
5. Otherwise → standard 1/φ⁴ blend at that rung
6. Each partner can hold matched status at exactly ONE rung (no double-count)

## ENSO assignment snapshot (typical refit, training = 40yr)

| rung | period | partner | sign | |rho| | rel_pwr | matched? |
|------|--------|---------|------|------|---------|----------|
| φ³   | 4.2mo  | SOI     | +1   | 0.10 | 0.15    |          |
| φ⁴   | 6.9mo  | TNA     | -1   | 0.19 | 0.15    |          |
| φ⁵   | 11.1mo | SOI     | -1   | 0.53 | 0.12    |          |
| φ⁶   | 17.9mo | SOI     | -1   | 0.85 | 0.23    |          |
| φ⁷   | 29.0mo | SOI     | -1   | 0.95 | 0.36    | ★ MATCHED|
| φ⁸   | 47.0mo | SOI     | -1   | 0.97 | 0.32    |          |
| φ⁹   | 76.0mo | SOI     | -1   | 0.93 | 0.12    |          |
| φ¹⁰  | 123mo  | SUN     | +1   | 0.60 | 0.83    |          |
| φ¹¹  | 199mo  | TNA     | +1   | 0.94 | 0.14    |          |

**Surprising:** SOI is anti-phase to NINO at every rung from φ⁵ to φ¹¹ (Walker Circulation is fractal). The DOMINANT rung for SOI is φ⁷ (~29mo, QBO range), NOT φ⁸ (the canonical NINO ENSO period). The framework's matched-rung pair lives at the partner's strongest expression, which can differ from the target's strongest expression.

## Head-to-head at MIN_TRAIN=40yr, STEP=3, 121 forecasts

|  h  | FIXED (SOI@φ⁸) | DYNAMIC | Δ corr | Δ R²(pers) | Δ dir   |
|-----|----------------|---------|--------|------------|---------|
|  3  | +0.679         | +0.671  | -0.01  | +0.02      | +5.0pp  |
|  6  | +0.241         | +0.246  | +0.01  | +0.11      | +9.9pp  |
| 12  | -0.045         | +0.051  | +0.10  | +0.30 (!)  | +8.3pp  |
| 24  | +0.116         | +0.172  | +0.06  | +0.06      | +1.6pp  |

**h=12 dead zone broken**: R²p +0.151 → +0.451 (almost tripled), corr flipped sign.
**h=24 lift**: corr +0.06, R²p +0.06.

## Key principles confirmed
1. **Slow rungs (φ⁹, φ¹⁰, φ¹¹) own long-horizon prediction.** Adding them with proper partners is what enables h=12, h=24 lift. Wide training window (40yr+) needed to pin them.
2. **Each partner gets matched-rung weight at only ONE rung — its dominant.** Multi-rung matched boosts double-count the same physical signal and hurt accuracy.
3. **Per-refit dynamic assignment** is strict-causal and generalises across systems (no hard-coded SOI@φ⁸ rule).

## Files
- F:\SystemFormulaFolder\TheFormula\dynamic_rung_assignment_test.py
- F:\SystemFormulaFolder\TheFormula\dynamic_rung_assignment_data.js

## How to apply elsewhere
1. List all candidate "feeder" systems for the target
2. Run causal bandpass per rung from training data
3. Score each (rung, partner) by |corr|·√(rel_power)
4. Promote each partner to matched at its dominant rung
5. Use horizon-aware γ_eff and lag-h corrector on top
6. Same algorithm works for any target — replace NINO with your system, keep candidate pool relevant.
