---
name: ARA framework claims are conditional on three measurement choices
description: Dylan 2026-05-11 honest framework caveat. ARA values and the framework claims built on them depend on three measurement choices that aren't framework-prescribed but materially affect results. (1) Which signal you measure from the system — same heart gives ARA ≈ φ at ECG-waveform level and ARA ≈ 0.84 at HRV/RR-interval level. (2) Which filter isolates each rung — Butterworth and Morlet give 3-10× different per-rung amplitudes and occasionally cross class boundaries. (3) What you call a "cycle" — peak-to-peak vs full-period folding give different ARAs. Reviewers will catch this. State conditions explicitly. Rule 7 in ARA_decomposition_rules.md updated 2026-05-11 to incorporate these caveats.
type: feedback
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---

## The rule

ARA values and the relational claims built on them are conditional on three measurement choices the framework does not prescribe but that materially change the result. **Failing to state these conditions exposes the framework to legitimate criticism that disappears once conditions are explicit.**

**Why:** Two findings this session showed measurement conditions doing material work.

1. *Heart-as-ECG vs heart-as-HRV:* the same organ produces ARA ≈ φ (engine, ECG waveform level) and ARA ≈ 0.84 (absorber, RR-interval level). Both correct; they measure different cycles in the same heart. Dylan was confused by this at one point in the session.

2. *Butterworth vs Morlet filter:* same signal gives per-rung amplitudes that differ by 3–10× between the two filters, and ARA values that occasionally cross class boundaries (shock_absorber under one becomes absorber under the other). Tested on synthetic + ECG + ENSO.

3. *Cycle definition:* per-cycle (peak-to-peak) and full-period (folding) give different ARAs because they aggregate the same signal structure differently.

## How to apply

When stating any framework claim, declare:
- **Signal:** which observable from the system (waveform / variability / envelope / etc.)
- **Filter:** Butterworth-SOS (default for continuous oscillators), Morlet (default for snap-sensitive analyses), or other
- **Cycle definition:** peak-to-peak vs full-period folding

Cross-system ARA comparisons require all three to match — otherwise class differences may be measurement-method artifacts, not framework claims.

## Why this matters for public release

Reviewers will ask "what happens if you change the filter?" or "what if you measure the ECG waveform instead of HRV?" The answer should already be in the writeup: results change, here's by how much, here's why this measurement was chosen for this claim. Treating these as not-worth-mentioning engineering choices is what gets a framework dismissed as Rorschach.

The framework gains credibility from acknowledging the conditioning, not from hiding it.

## Where this is now documented

- `ARA_decomposition_rules.md` Rule 7 updated 2026-05-11 with the "Update: Relational predictions are measurement-conditional" subsection
- `TheFormula/morlet_vs_butterworth_test.py` shows the empirical filter-dependency
- `TheFormula/ara_mapper.py` — the public-facing tool — should eventually warn users which measurement they made

## Status

Standing methodological rule from 2026-05-11. Applies to every framework claim going forward. The three conditions (signal, filter, cycle) should be declared upfront in any new test script or published result.

## Update — caught near-claim (2026-05-11 later)

A clean example of why this matters caught this same day. The mapper's new raw-peak ARA gave ECG = 2.603 at the per-beat home rung. The earlier session result for Cepheid F-mode was 2.605 (phase-folded method). Both numbers within 0.5% of φ². Looked like a stunning cross-domain framework confirmation.

When Cepheids were re-tested with the same raw-peak method (not phase-folded), the result was **1.640**, not 2.605. Different method, different number. The "cross-domain match at φ²" was an artifact of comparing different methodologies.

Further: when ECG was tested with the same phase-folded method that gave Cepheid 2.605, it broke entirely — ECG has multi-feature PQRST cycles (P-Q-R-S-T waves) and the phase-folded method's single-peak / single-trough assumption produces chaotic noisy numbers (4.9 mean across 5 subjects, but with subject-level values ranging 0.03 to 24.0).

**Deeper lesson: ECG and Cepheid have fundamentally different cycle topologies** (single-feature asymmetric vs multi-feature spike-train). No single ARA method applies cleanly to both. Cross-domain shape comparisons require not just method-matching but also matching CYCLE-TOPOLOGY between the systems being compared.

The rule extended:
- **Method-matching:** declared explicitly in the comparison.
- **Cycle-topology-matching:** the systems being compared should have similar internal cycle structure (single asymmetric oscillation vs multi-feature waveform vs continuous-spectrum noise — different categories, different appropriate methods).
- **A numerical match between two ARA values from different methods on different topology classes is coincidence, not framework evidence.**

Saved as memory rather than ledger because no claim was published; the catch happened pre-claim.
