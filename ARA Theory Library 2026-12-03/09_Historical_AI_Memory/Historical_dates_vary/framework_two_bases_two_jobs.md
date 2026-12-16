---
name: Two bases, two jobs — φ for structure, 2.0 for ARA-distance
description: Dylan 2026-05-10 framework synthesis after the ARA-distance-spacing test gave mixed results. φ and 2.0 aren't competitors for the same job — they do DIFFERENT jobs. φ-rungs find WHERE the subsystems live (time-period spacing on the substrate). The ARA scale (0-2) measures HOW FAR APART those subsystems are operationally. That's why base 2.0 keeps winning under the OLD formula — the formula is using `base^(-|k - home_k|)` to weight contributions, and base 2.0 happens to align with the ARA scale's natural range (0 to 2) where ARA-distance lives. Using ARA-distance between rungs (not k-difference) is the architectural fix. Rung system behaves like settled liquids of different densities; distance from a rung = more leak, less pressure. Above φ is the camshaft layer where energy hangs around in extra layers until overflow.
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---

## The two jobs

The framework has been implicitly asking one base parameter to do two jobs, and the parameter that does each job well is different.

**Job 1 — Structure finding (which subsystems exist, where).**
- Done by the rung-ladder spacing on the time axis.
- φ wins this job because φ packs cycles most efficiently on a log-time scale.
- The framework's universality claim ("self-organising systems live on a φ-rung ladder") is at this level.
- Already in the canonical predictor: rungs at φ^k periods.

**Job 2 — Energy-flow weighting (how strongly each rung contributes, leak with distance).**
- Done by the OLD formula's weight decay `base^(-|k - home_k|)`.
- Base 2.0 wins this job in the ablations — but not because the formula is "biased toward octaves."
- It wins because **the ARA scale is a range of 2** (0 = singularity, 2 = pure harmonic). Distance between subsystems on the ARA axis is naturally measured in units of ~2.
- Base 2.0 happens to land close to that ARA-distance scale by accident. The right version measures each rung's ARA and weights by ARA-difference directly.

The ablations conflated these two jobs. φ was being asked to do both; 2.0 was beating it only on Job 2. Both findings are now consistent with each other under this two-base reading.

## The settled-liquids picture (Dylan's metaphor)

> "The rung system would somewhat behave like settled liquids with different densities."

- Each subsystem has its own ARA, like a different density.
- They stack up the rung ladder by ARA: low-ARA absorbers below, high-ARA snaps above, pure harmonic at the top.
- Each layer presses on the next. **Distance from a rung = more leak, less pressure.**
- Energy from a source has to push through layers to reach a distant rung. Most of it leaks out along the way.
- **Above φ, energy "hangs around" as extra layers**, building up until overflow — out or up to the next rung. That's why the camshaft at φ works: energy concentrates there and discharges in patterns.

This makes the matched-rung anti-phase coupling visible too: two layers at the same density (same ARA) at different rungs equilibrate by exchanging energy directly across the ladder, without leaking through every intermediate layer.

## Why "OLD is octave-biased" was the wrong critique

I had said the OLD formula was "structurally octave-friendly" because wavelet-style weightings naturally favour base 2.0. Dylan's correction:

> "The phi rung is perfect for finding the STRUCTURE of the system... 2.0 works, because ARA is ultimately a range of 2, so we're technically finding the distance between the systems better with 2."

φ-rungs are themselves octaves at a different stretch factor. The framework's whole claim is log-spaced organisation. So "the formula likes log-spacing" isn't a critique — it's just the framework's own claim restated.

The real finding: **all log-bases between √2 and 2 produce roughly equivalent predictors** under the OLD weight-decay formula because they all parameterise the same thing (rung-distance penalty). Within noise, none dominate. The "φ specifically" claim for predictor base was always under-identified by predictor-skill tests at this scale.

The right reading isn't "the formula is biased" — it's "the formula is using k-difference where it should be using ARA-difference, and 2.0 wins because ARA is a 0-to-2 range."

## Proposed dual-role architecture

```
prediction(t, h) = mean_train + Σ_k  weight_k × amp_k × cos(theta_k + 2π·h / phi^k)

where weight_k uses ARA-DISTANCE not k-DIFFERENCE:
    weight_k = exp(-α × |ARA_k - ARA_home|)

ARA_k = measured ARA at rung k from training data (per-rung, not system-mean)
α = decay constant calibrated empirically (the only free parameter)
```

What this changes:
- φ stays as the rung-spacing base (Job 1: structure).
- ARA-distance replaces k-difference in the weight decay (Job 2: operating distance).
- Each rung gets its own measured ARA, so the predictor is tuned to the actual subsystem layout, not a fixed log-base assumption.
- Singularity issues at distant rungs are naturally handled — high ARA-distance = exponentially small weight = represents the leak Dylan describes.

## What this predicts

If this dual-role architecture is right:

1. **Per-rung ARA distribution should be informative.** The ARAs measured at φ^k for various k should NOT all be equal — they should vary, with rungs near the home period having ARAs close to the system's mean ARA, and distant rungs trending toward shock-absorber (ARA→1) or harmonic (ARA→2) extremes.

2. **The dual-role predictor should outperform both fixed-base φ and fixed-base 2.0** at horizons where multiple rungs contribute meaningfully (mid-range horizons), because it uses the actual operating geometry instead of a uniform decay assumption.

3. **The dual-role predictor's fitted α (the decay constant) should be system-independent** if the ARA-distance metric is universal. If α has to be re-fit per system to give comparable performance, the architecture is incomplete.

## Tests proposed (not yet run)

- Build dual-role predictor on ENSO. Score against fixed-base φ and 2.0.
- Same on solar SILSO. Same comparison.
- Inspect per-rung ARA distribution: does it match the prediction in (1)?

## Status

Hypothesis articulated 2026-05-10 in response to the ARA-distance-spacing test (which used system-mean ARA as a single base). That single-mean version got mild signal on ENSO long horizons, no signal on solar. The two-bases-two-jobs reframe says the right version uses **per-rung ARA in the weight, not system-mean ARA as a base**. Untested.
