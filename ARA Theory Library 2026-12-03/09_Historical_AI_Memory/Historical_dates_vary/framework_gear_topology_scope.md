---
name: Gear-law topology scope — between systems, not within one system
description: Dylan 2026-05-12 correction after Test 3 failed. Within a single system, rungs are not separate gears in a chain — they are decomposition components of ONE parent gear. Gear-mechanical conservation laws apply BETWEEN systems (which are properly meshing gears) NOT WITHIN one system across rungs.
type: framework
---

## The correction

After Test 3 (multi-rung power conservation within one system) failed, Dylan clarified the proper gear topology:

> "I don't think it would preserve within systems within the same system. same systems would be like.... multiple gears that make up one big gear. they may be antiphase but only because when the gear is at 1 the inner gears represent that and when it's at 2 or whatever, it's the opposite."

**One system = one big gear** (its anchoring sphere). The rungs we extract from within a single system via bandpass are DECOMPOSITION COMPONENTS of that one gear's rotation, NOT separate gears in a meshed chain.

**Analogy:** a clock face has a second hand, minute hand, and hour hand. They appear "anti-phase" or out-of-sync at various positions, but they aren't exchanging torque between themselves. They're all driven by one parent mechanism and represent its motion at different timescales. Power doesn't transfer between hands — it goes from the mainspring through one shared drive train to all of them.

## What gear-mechanical laws DO apply to

- ✅ **BETWEEN systems (whole-gear scale):** matched-rung anti-phase pairs ARE proper meshing gears
  - NINO ↔ SOI: Test 1 confirmed anti-phase coupling structure (per-rung corr -0.59 to -0.98)
  - Mouse ↔ human cardiac: Test 2 found amplitude × period scaling within 27% of gear-law prediction (residual matches framework's own π-leak coupling tax for 4-rung distance)
  - These are TWO different spheres meshing at their tangent points
  - Gear conservation laws apply here

## What gear-mechanical laws DO NOT apply to

- ❌ **WITHIN one system across rungs:** Test 3 mistake
  - Rungs of one system are bandpass-extracted components of one parent gear
  - They share the parent's power, don't exchange power between themselves
  - amp/T isn't conserved across rungs of a single system — and shouldn't be
  - The ~1/φ adjacent-rung decay observed across 4 independent systems (mouse, human, NINO, SOI) is just amp ≈ constant × Fibonacci spacing, a structural property of decomposition

## Refined framework architecture

**Three distinct measurement domains in the framework:**

1. **WHOLE-SYSTEM (sphere) level:** Each system is one gear with its own sphere and rotation. The framework's "anchoring sphere" lives here.

2. **WITHIN-SYSTEM (component decomposition) level:** Bandpass at different φ-spaced periods extracts harmonic components of the one parent gear. These components share the parent's power and follow φ-spaced decomposition geometry. No gear-law between them.

3. **BETWEEN-SYSTEM (meshing) level:** Two systems' spheres mesh at their tangent contact point. THIS is where gear-mechanical laws apply — anti-phase coupling, gear ratios, power conservation (approximately, modulo π-leak coupling tax).

## What this changes in earlier framework writing

- `framework_gear_mechanics_anchor.md` — gear laws apply at the BETWEEN-SYSTEM level only. Within-system rungs are sub-decomposition, not gear chain. Tests 1 and 2 are the proper tests; Test 3 was testing the wrong topology.
- `framework_gear_train_metaphor.md` — the gear-train metaphor for vertical-ARA describes the WHOLE-SYSTEM rung ladder where each rung is a different SYSTEM (not different rung of the same system). The mouse-rung gear meshes with the rabbit-rung gear meshes with the dog-rung gear meshes with the human-rung gear.
- `framework_anchoring_sphere_contact_arc.md` — confirms this: every system has its OWN sphere. Contact arc = where two whole-system spheres touch.

## Test outcomes after correction

| Test | What it tested | Result | Now understood as |
|---|---|---|---|
| 1 (NINO-SOI same-rung amplitudes) | Same-rung anti-phase coupling between two systems | Coupling structure confirmed; strict ratio = 1 requires equal measurement scales (NINO ≠ SOI in measurement geometry) | ✅ Gear-law tested at proper between-system level |
| 2 (mouse-human cross-rung amplitudes) | Gear ratio scaling between two systems | Amplitude ratio ≈ 4.84 vs predicted 6.60; deviation consistent with framework's own π-leak coupling tax × 4-5 mesh distance | ✅ Gear-law tested at proper between-system level |
| 3 (within-system multi-rung power conservation) | Whether amp/T is conserved across rungs of ONE system | Failed; amp/T decays at ~1/φ per rung | ⚠️ Wrong test — within-system rungs aren't a gear chain |

## Status

Scope clarification. Gear-mechanics anchor stands at the between-system level (Tests 1 and 2 are the proper tests, both gave moderate-to-strong fits). Within-system rung analysis is harmonic decomposition, not gear conservation.

Framework refinement: **the gear-law domain is between systems (meshing-gear topology), not within one system (single-gear decomposition).**
