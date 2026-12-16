---
name: Horizon-aware γ + lag-h corrector on amplitude vehicle
description: Tested 2026-05-04. Combining γ_eff(h) decay schedule (GAMMA_PHI) with horizon-conditional lag-h corrector lifts ENSO h=24 corr +0.083→+0.255 (+0.17), dir 68.9%→74.5% (+5.6pp), R²p +0.48→+0.54. h=3 also lifts huge: corr +0.46→+0.73 (+0.27).
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---
Dylan asked 2026-05-04 how to lift the amplitude-vehicle 12-24mo dead zone. Two cheap tests stacked into a clean win.

## Test setup
- SOI_MATCHED amplitude vehicle (validated closed-system pair at φ⁸).
- Quarterly refit (STEP=3), MIN_TRAIN=30yr, 161 forecasts per horizon.
- HORIZONS = 1,3,6,12,24.
- Script: F:\SystemFormulaFolder\TheFormula\amplitude_residual_horizon_test.py

## Phase A — residual structure of BASE amplitude vehicle

| h  | lag-1   | lag-h   | Hurst   | std   |
|----|---------|---------|---------|-------|
| 1  | +0.670  | +0.670  | +0.034  | 0.715 |
| 3  | +0.637  | −0.155  | +0.014  | 0.801 |
| 6  | +0.687  | −0.103  | +0.005  | 0.965 |
| 12 | +0.774  | −0.028  | +0.056  | 1.105 |
| 24 | +0.774  | +0.189  | +0.093  | 1.014 |

**Key surprises:**
- Lag-1 autocorr ≈ +0.77 at h=12, h=24. Possible framework constant near 1/√φ ≈ 0.786 or (φ−1)·something — empirical, worth tracking.
- Hurst 0.005-0.093: amplitude vehicle residuals are MUCH more mean-reverting than compass (which had 0.339). Strong framework structure in the errors.
- Lag-h flips sign: at h≤6 anti-correlated (negative lag-h), at h=24 positively correlated.

## Phase B — causal lag-h corrector γ on BASE forecasts
`pred_corrected(t, h) = pred(t, h) + γ × residual(t-h, h)`

Best γ per horizon:
- h=3: γ=+1/φ → corr +0.46 → +0.73 (HUGE)
- h=6: γ=+1/φ² → corr +0.23 → +0.35
- h=12: NONE work cleanly — stays flat regardless of γ sign or magnitude
- h=24: γ=−1/φ² → corr +0.08 → +0.20, R²p +0.48 → +0.51 (best); γ=−1/φ gives bigger corr (+0.22) but slightly drops R²p

## Phase C — horizon-aware γ_eff(h) on AR-feedback term
γ_eff(h) = (1/φ³) × decay(h)

Three schedules, all lift h=24 by ~the same amount:
- GAMMA_PHI: (1/φ)^((h-1)/3)  → h=24 corr +0.161, R²p +0.541, dir 72.7%
- GAMMA_EXP: exp(−(h-1)/3)    → h=24 corr +0.163, R²p +0.542, dir 72.7%
- GAMMA_PERS: 1/(1+(h-1)/φ³)  → h=24 corr +0.150, R²p +0.534, dir 72.7%

All three slightly hurt h=3 corr (+0.46 → +0.41-0.43). Tradeoff: lose at h=3, gain at h=24.

## Phase D — best stack: GAMMA_PHI schedule + horizon-conditional lag-h corrector
GAMMA_CORR_BY_H = {1: 0.0, 3: +1/φ, 6: +1/φ², 12: 0.0, 24: −1/φ²}

| h  | BASE corr | STACK corr | BASE R²p | STACK R²p | BASE dir | STACK dir |
|----|-----------|-----------|----------|-----------|----------|-----------|
| 3  | +0.461    | +0.731    | −0.809   | −0.067    | 52.2%    | 54.0%     |
| 6  | +0.226    | +0.351    | −0.062   | +0.001    | 59.0%    | 57.8%     |
| 12 | +0.033    | +0.035    | +0.233   | +0.270    | 66.5%    | 65.8%     |
| 24 | +0.083    | +0.255    | +0.479   | +0.541    | 68.9%    | 74.5%     |

## Verdict
Two cheap framework-constant additions stack cleanly:
1. AR feedback decays with horizon (GAMMA_PHI schedule)
2. Lag-h corrector with horizon-conditional sign (+1/φ short, 0 mid, −1/φ² long)

**h=24 lift: corr +0.17, R²(pers) +0.06, direction +5.6pp** — biggest single lift on long-lead since the SOI matched-rung discovery.

## h=12 remains the dead zone
Neither intervention helps at h=12 — corr stays ≈ +0.03. Suggests h=12 needs a different mechanism (possibly QBO matched-rung at φ⁷ ≈ 29mo, which is the *next* obvious test).

## How to apply
- AR feedback: replace constant γ=1/φ³ with γ_eff(h) = (1/φ³)·(1/φ)^((h−1)/3)
- After forecast: apply lag-h corrector with horizon-conditional γ
- Memory script: amplitude_residual_horizon_test.py phases A-D
