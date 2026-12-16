---
name: Gear mechanics as the framework's testable conservation-law anchor
description: Dylan 2026-05-12 extension. Each sphere is a gear; matched anti-phase pairs are meshing gears rotating in opposite directions. Gives the framework rigorous mechanical conservation laws (tangent velocity, gear ratio, power) to test against — much more grounded than classical Apollonian for quantitative prediction. Caveat: we still only see the contact arc, so gear math applies at the meshing point, not the whole sphere.
type: framework
originSessionId: 46fad5a9-37ee-41b2-a96a-1fae9fe156e5
---
## The extension

Dylan's deeper claim 2026-05-12: each system's anchoring sphere is a gear. Matched anti-phase pairs are *meshing* gears, rotating in opposite directions (which is what "anti-phase" literally means in gear terms — adjacent gears in a gear train must rotate opposite ways because they're coupled at the teeth).

The mechanical reading of the framework's "matched-rung anti-phase coupling" claim:
- Two systems with anti-phase coupling = two meshing gears
- They tangent at the coupling point
- They rotate in opposite directions
- Their motions are tied by gear ratios

## Testable conservation laws

Gear engineering provides rigorous conservation laws that the framework can be tested against:

**1. Tangent linear velocity conservation at the mesh:**
ω₁ × r₁ = ω₂ × r₂
(angular velocity × radius is equal at the contact point)

**2. Gear ratio = radius ratio = inverse rotation ratio:**
r₁/r₂ = -ω₂/ω₁
(the negative sign captures opposite rotation)

**3. Power conservation across the mesh (ignoring friction):**
P = ω × τ = constant
(angular velocity × torque is conserved through the gear train)

## Framework predictions if gear math holds

**For same-rung anti-phase pairs (NINO ↔ SOI, atria ↔ ventricles, Walker Circulation halves):**
- Gear ratio = 1 (same period)
- Equal-sized gears
- Amplitudes should be equal but opposite (which is what "anti-phase" already claims)
- This is the framework's existing claim with mechanical justification added

**For cross-rung vertical-ARA pairs (mouse ↔ human cardiac):**
- Gear ratio = period ratio = 760/115 ≈ 6.6 for mouse-human cardiac
- Under gear law, amplitudes should scale inversely: human amplitude ≈ mouse amplitude × 6.6
- Recent test data: mouse ~4ms, human ~17-20ms = 4-5× ratio. **In the neighbourhood of 6.6× but not exact.** A clean test would compare measured amplitude ratios to predicted gear ratios across multiple paired systems.

**For triplet rungs (φ-rung chain):**
- The gear-train product rule applies: ratio across N meshes = product of individual ratios
- For three rungs at φ-spacing: ω₁/ω₃ = φ² (overall ratio)
- Power should be conserved end-to-end: P₁ = P₂ = P₃

## Why gear math is a much stronger anchor than classical Apollonian

- **Apollonian:** rigorous but rigid geometry; the test (Descartes' theorem on per-rung amplitudes) failed by 84% on cardiac data
- **Gear math:** rigorous AND has explicit dynamics (rotation, velocity, torque, power). It accommodates ARA-driven perturbation naturally because each gear has its own ω and τ that can vary
- **Engineering precedent:** involute curves, gear meshing efficiency, planetary gear sets, harmonic drive ratios — all textbook math the framework can draw from

If the framework's couplings satisfy gear-law conservation at the contact points, we gain a huge library of established formulas. If they don't, we learn something specific about where the analogy breaks.

## Dylan's caveat — contact arc only

Important constraint: we still only access the **contact arc** of each gear (see `framework_anchoring_sphere_contact_arc.md`). The full gear teeth and the wider rotation are hidden behind the meshing point.

This means:
- Gear math applies LOCALLY at the meshing point (the contact arc)
- Conservation laws should hold at that point
- But reconstructing the whole gear from one mesh observation is still fundamentally limited
- Gear-math anchor and contact-arc anchor are complementary, not competing — gear math handles local conservation; contact-arc handles the global geometry problem

## Connection to existing framework memories

- `framework_gear_train_metaphor.md` — gear-train as vertical ARA. This memory generalises: not just a metaphor for rungs, but a rigorous mechanical anchor for coupling
- `framework_anchoring_sphere_contact_arc.md` — we only see the contact arc. Gear math applies AT the contact arc
- `framework_apollonian_anchor.md` — the unperturbed Apollonian skeleton; gear math is the rigorous dynamics on top of that skeleton, replacing pure Apollonian as the quantitative anchor
- `framework_coupling_distance_decay.md` — π-leak coupling tax. In gear terms this is meshing friction / efficiency loss
- `framework_branch_geometry.md` — ARA = branch shape. In gear terms: ARA = the geometry of how the gear teeth bite into each other (involute curve shape)

## Testable next steps

1. **Same-rung amplitude equality test:** for known anti-phase pairs (NINO-SOI, atria-ventricles), measure amplitude ratio. Gear law predicts ≈1 with opposite sign.
2. **Cross-rung amplitude scaling test:** for vertical-ARA pairs (mouse-human cardiac), measure (amplitude ratio) × (period ratio). Gear law predicts ≈1 (because power conservation: ω₁τ₁ = ω₂τ₂, with amplitude as τ proxy).
3. **Multi-rung power conservation test:** measure ω×amplitude at three consecutive rungs of a single system. Gear law predicts constant.

The data for tests 1 and 2 already exists on disk. Test 3 just needs the per-rung amplitude data from the existing apollonian_descartes_test_v2.py output.

## Status

Mechanical reframe of the framework's coupling claims with rigorous engineering math behind it. Untested empirically as of 2026-05-12 but the tests are within reach using existing data — no compute budget required.

Replaces classical Apollonian as the framework's primary quantitative anchor while keeping Apollonian as the structural skeleton metaphor.
