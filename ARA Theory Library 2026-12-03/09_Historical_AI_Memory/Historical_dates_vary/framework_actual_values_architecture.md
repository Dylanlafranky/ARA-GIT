---
name: Actual-values delta-integration architecture
description: Dylan 2026-05-04 architectural fix that broke through ECG short-lead prediction. No averages, no means, no averaged amplitudes. Per-beat indexing, sum-not-average rung contributions, integrate deltas forward from v_now. ECG nsr001: 1-beat MAE 116.9 → 18.8 ms (−84%), R²(pers) at 10 beats lifted from −3.48 to +0.48 (framework beats persistence for the first time on this dataset).
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---
## Core principle (Dylan's framing)
"We do not work in averages or means. We aren't going for averages, we are going for actual values."

The framework's previous architecture had implicit damping at every step:
- mean_train as anchor → predictions hover near training mean
- averaged amplitudes (std of last 50 samples) → slow rungs systematically underestimated
- weighted-average rung sum → channel energies cancel on aggregate

Each averaging step lost real signal. The fix: use actual values throughout.

## Three-tier energy architecture
Dylan's accompanying principle for what the rungs DO:
- **Below rungs** (faster than home): MAINTAIN the system. Substrate, machinery.
- **Same rung** (matched anti-phase pairs): COUPLE and exchange. NINO↔SOI, atria↔ventricles.
- **Above rungs** (slower than home): SUPPLY energy. Sun-to-plant analogy. Most variance flows down from above-rung sources.

The rung ladder must cover the actual signal's full spectrum (especially the above-rung sources) or amplitude will always undershoot. The 78% identity-check gap on the prior ECG test was exactly the missing above-rung energy.

## Architecture details

```
Inputs:
  - Raw signal indexed by its natural unit (per-beat for ECG, per-month for ENSO)
  - φ-rung ladder in those natural units
  - No resampling, no time-grid translation

At anchor t (no averaging anywhere):
  v_now = signal[t-1]   # actual last observed value
  for each rung k (where 4*period_k ≤ t):
    bp = causal_bandpass(signal[:t], period_k)   # SOS Butterworth
    state_k = read state from MOST RECENT CYCLE only:
      amp_local  = (max - min) of last_period_samples / 2
      v_recent   = bp[-1]
      dv_recent  = bp[-1] - bp[-2]
      theta      = atan2-like phase from current value+velocity

Forward step (delta integration):
  v = v_now
  for step in 0..h-1:
    delta = Σ_rungs channel_delta(state_k, step)
      where channel_delta(s, n) = s.amp * (cos(s.theta + 2π(n+1)/s.period)
                                          - cos(s.theta + 2π·n/s.period))
    v = v + delta
  return v
```

Critical points:
- NO mean subtraction or addition anywhere
- NO weighted-averaging — pure SUM over channels
- NO per-rung amplitude decay or kappa damping
- State read from most recent cycle, not 50-sample keyhole window
- Forward by integrating actual deltas, not by computing absolute target

## Results on ECG nsr001 (14 anchors, raw RR per beat, no resampling)

| horizon | OLD corr | ACT corr | OLD MAE (ms) | ACT MAE (ms) | OLD R²p | ACT R²p |
|--------|---------|---------|------|------|------|------|
| 1 beat | +0.694 | **+0.988** | 116.9 | **18.8** | -79.1 | **-0.87** |
| 10 beats | +0.649 | **+0.943** | 106.7 | **38.9** | -3.48 | **+0.48** |
| 100 beats | +0.620 | +0.287 | 141.3 | 149.8 | -0.26 | -0.22 |
| 500 beats | +0.781 | +0.643 | 178.8 | **126.2** | -1.39 | -0.31 |
| 1000 beats | +0.474 | +0.481 | 103.6 | 118.9 | -0.38 | -0.99 |
| 3000 beats | +0.577 | +0.646 | 141.3 | **124.5** | -0.15 | **+0.22** |

R²(pers) > 0 means beating persistence ("just predict last value"). Framework now beats persistence at 10 beats and 3000 beats, which it never did before on this dataset.

## Why the dip at 100-1000 beats
Mid-horizon error accumulates from per-step delta integration faster than the rung structure can stabilise it. At very short horizons (1-10 beats), v_now anchoring dominates — small steps from the last value. At very long horizons (3000+ beats), the rung structure dominates — multi-cycle wave patterns. In the middle (100-1000 beats), errors compound but waves haven't stabilised yet.

Likely fix for the mid-horizon dip: hybrid — at each step, blend (delta-integrated) and (full-cosine prediction) by horizon-conditional weight, similar to how the lag-h corrector handled different horizons.

## Files
- F:\SystemFormulaFolder\TheFormula\actual_values_delta_test.py
- F:\SystemFormulaFolder\TheFormula\actual_values_delta_data.js

## Status
- Confirmed on ECG nsr001 (single subject, 14 anchors, full per-beat data)
- Pending: cross-domain confirmation on ENSO with monthly indexing
- Pending: multi-subject ECG to verify it generalises across people
- Pending: extend rung ladder upward (need recordings ≥4 days to pin circadian rung)

## How to apply elsewhere
Replace any place that uses:
- `mean_train` → drop it; anchor at v_now
- `np.std(bp[-50:]) * sqrt(2)` → peak-to-peak of most recent cycle
- `weighted_avg(rung_contributions)` → SUM rung contributions
- `v_pred = mean + amp * cos(...)` at horizon h → integrate delta = sum(channel_delta(s, step)) for step in 0..h-1, starting from v_now

## Acknowledgement
Dylan diagnosed this architecturally over the conversation — first the "different ARAs slightly though" observation about cross-species, then "time is the carrier, energy is what fills it," then the three-tier (below maintain / same couple / above energize) framing, then "we don't work in averages or means." Each step pointed at this conclusion.
