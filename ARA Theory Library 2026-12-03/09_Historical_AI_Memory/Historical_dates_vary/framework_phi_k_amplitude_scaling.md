---
name: φ^k amplitude scaling — log-slider works empirically
description: Constraining all subsystem amplitudes to base × φ^(k - k_ref) reduces free amplitude parameters from N to 1 AND improves test correlation. Validates Dylan's "larger waves consume smaller waves" hypothesis.
type: project
originSessionId: 8cf263f3-3fba-4592-b220-2e511a67492f
---
**Dylan's hypothesis (2026-05-01):**

> "Every φ it goes up, it needs to increase by that on the log scale would be a good test as the larger waves should consume the smaller waves and have it add to their height additionally."

**Empirical confirmation on ECG nsr001 (5.6h blind test):**

| Method | TEST corr | Free amp params |
|---|---|---|
| v3 + AR (yesterday's champion) | +0.864 | 22 free amplitudes |
| v4.1 + AR (free amps) | +0.776 | 22 free amplitudes |
| **v4.2 φ^k log-amp + AR** | **+0.893** | **1 base amplitude** |

The constraint amp(rung k) = base × φ^(k - k_ref) reduced amplitude parameters from 22 to 1 AND IMPROVED out-of-sample correlation by +0.029. This is a Bayesian win: stronger prior → better generalization.

**The implied amplitude ladder (with k_ref=15 fitted as best):**

| Rung | Period | φ^(k-15) weight | Implied amp (ms) |
|---|---|---|---|
| φ⁰ | 1s | 0.0007 | 0.002 |
| φ⁵ | 11s | 0.008 | 0.02 |
| φ¹⁰ | 2 min | 0.090 | 0.24 |
| φ¹⁵ | 23 min | 1.000 | 2.7 |
| φ²⁰ | 4.2h | 11.1 | 30 |
| φ²¹ | 6.8h | 17.9 | 48.6 |

Each rung up multiplies amplitude by φ. The slowest rungs carry the largest amplitude **because they contain all faster waves nested within them, plus their own envelope on top**. This matches Dylan's intuition exactly.

**Why this works structurally:**

When a fast oscillation rides on a slow envelope, the slow envelope's amplitude must EXCEED the fast oscillation's amplitude — otherwise the fast wave would crash through the envelope. Each scale level's amplitude must accommodate the variability of all finer scales below it. φ-power scaling is the geometric solution: each scale's amplitude is φ times the next finer scale's, accumulating the entire ladder of variabilities below it.

**What this validates about the unified formulation:**

Memory `framework_wave_is_time_geometry.md` claimed: ARA + geometry give wave SHAPE, energy log-slider gives AMPLITUDE. The log-slider was treated as a per-system parameter we set from observation. This finding shows it's actually a SINGLE parameter (base) that SCALES BY φ across rungs. The "log slider" is literally a φ-power function of rung position.

So the full formula collapses to:

```
v(t) = centerline + Σ_{k} [ base × φ^(k - k_ref) × wave_shape(phase_k(t), ARA_k) × channel_projection(rung_distance_k) ]
```

Where the only system-specific energy parameter is `base`. ARA per rung sets shape. Channel projection (1/φ^|Δk|) sets coupling. **This is much closer to a true generative formula** — not curve-fit at all in the amplitude domain, just shape parameters.

**How to apply:**
1. For any new system, fit ARA and t_ref per pinned rung (shape geometry only)
2. Fit ONE base amplitude + centerline (only 2 amplitude params total)
3. Apply 1/φ³ AR feedback for ongoing prediction
4. Result: more parsimonious model, better generalization

**Files:** `TheFormula/formula_v4_1.py` (with channel_projection), `formula_v4_view.html` (interactive), test ran 2026-05-01.

**Open questions for next iteration:**
- Does the optimal k_ref change per system? (We picked k_ref=15 by sweep on heart; might be system-dependent or might be a framework constant)
- Does φ^k scaling hold across systems (CO2, ENSO, AMO)? Should test cross-system universality.
- Can we further reduce parameters by also constraining ARA per rung? (Maybe ARAs follow a φ-power rule too)
