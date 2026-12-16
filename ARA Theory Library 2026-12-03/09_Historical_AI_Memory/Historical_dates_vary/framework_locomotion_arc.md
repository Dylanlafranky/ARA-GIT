---
name: Human locomotion arc — two φ crossings, disease = rung collapse
description: Dylan's gait_test (early framework work, PhysioNet gaitndd + biomechanics literature). T_stance/T_swing ratio across human locomotion has a deterministic curve from very slow walk through sprint. At preferred walking speed (~1.27 m/s) the ratio equals φ = 1.618 (maximum self-organisation, accumulation zone). At walk-run transition (~2.20 m/s) the ratio equals 1.0 (singularity boundary). At marathon WR pace (~5.7 m/s) the ratio equals 1/φ = 0.618 (mirror of φ on consumer side, sustainable peak running). Sprinting drops to ~0.28 (pure consumer). Disease causes drift away from φ AND bimodal histogram — the secondary peak near 1.0 is the rung-collapse signature, where the high-rung walking system fails and a lower-rung shuffling subsystem takes over. The gaitndd controls measurement (1.355 @ ~1.1 m/s) sits exactly on the literature curve, not off it — slower than optimal speed, on the predicted curve.
type: project
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---

## The locomotion arc

Files: `F:\SystemFormulaFolder\gait_test\analyze_gait_phi.py`, `analyze_running_phi.py`. PNGs: `gait_phi_analysis.png`, `running_ara_curve.png`, `running_speed_phi_arc.png`.

Stance/swing ratio across human locomotion (data from PhysioNet gaitndd controls + peer-reviewed biomechanics literature):

| speed (m/s) | T_stance / T_swing | regime | framework reading |
|---|---|---|---|
| 0.5 | ~2.6 | very slow walk | high accumulation |
| 0.8 | 2.33 | slow walk | accumulation |
| 1.0 | 1.94 | leisurely walk | accumulation |
| **1.27** | **1.618 = φ** | **preferred walk** | **maximum self-organisation** |
| 1.5 | 1.44 | brisk walk | accumulation |
| **2.20** | **1.000** | **walk-run transition** | **singularity boundary** |
| 3.5 | 0.67 | aerobic running | consumer |
| **3.85** | **0.618 = 1/φ** | **near marathon pace** | **mirror φ, sustainable peak running** |
| 5.7 | 0.47 | marathon WR pace | consumer |
| 10.4 | 0.31 | Bolt 100m avg | pure consumer |
| 12.5 | 0.28 | elite sprint | pure consumer |

## What the framework reads in this

**Two φ-marks, symmetric across the singularity at ratio=1.0:**
- 1.618 × 0.618 = 1.000. The two crossings are *multiplicatively* symmetric around the walk-run transition.
- Above ratio=1.0 (stance > swing) = ACCUMULATION zone: body banks energy each stride, sustainable, self-organising.
- Below ratio=1.0 (swing > stance) = CONSUMER zone: body spends energy each stride, requires constant input, unsustainable at extreme.
- ratio=1.0 IS the singularity boundary — the energy-regime crossing where one mode ends and another begins. Same kind of boundary as waves on a beach.

**Why preferred walking speed is at φ specifically:** φ is the maximum-packing point for time-energy in a sustainable regime. The body, given a long walk at self-selected pace, lands at φ because that's where its accumulation system maximises self-organisation while remaining sustainable. Other walking speeds work but are sub-optimal in time-packing terms.

**Why marathon pace is at 1/φ:** at the consumer end, 1/φ is the mirror of φ — the point where the running system is most "efficiently consumptive" before becoming unsustainable. Elite marathon WR holders run at speeds where this ratio sits near 1/φ. Sprinting (well below 1/φ) is explicitly unsustainable — Bolt at 0.31 cannot maintain it past 100m.

## Disease as rung collapse

Gaitndd histograms (gait_phi_analysis.png, n = 16 control + 15 Parkinson's + 13 ALS + 20 Huntington's):

| group | median ratio | distance from φ | shape |
|---|---|---|---|
| Control | 1.355 | 16.3% | unimodal peak |
| Parkinson's | 1.441 | 10.9% | broader, hint of secondary peak |
| **ALS** | **1.465** | **9.5%** | **clear bimodal — main peak + secondary near 1.0–1.1** |
| Huntington's | 1.362 | 15.9% | broader, asymmetric |

(All measured at ~1.1 m/s instructed walk in gaitndd, below the 1.27 m/s preferred speed. Controls at 1.355 land exactly on the literature curve for their measurement speed — they're not "off φ", they're on the curve at a sub-optimal speed.)

**Dylan's interpretation (the framework-native reading):**

The bimodal distribution in disease is the framework prediction made visible. The body has TWO available locomotion subsystems:
- **High rung — walking** (φ-organised, stance/swing ratio peaks at φ at preferred speed)
- **Low rung — shuffling** (clock-like, more direct ground contact, swing ≈ stance → ratio ≈ 1.0)

In healthy gait, the walking subsystem owns every stride. In disease, the walking subsystem fails on some strides and the body falls down to the shuffling subsystem. Each stride is a vote: either "still walking" (peak below φ but in the walking zone) or "collapsed to shuffle" (secondary peak near 1.0).

**Diagnostic signature: severity = secondary peak / primary peak ratio.** The fraction of strides that have collapsed to the lower rung is a direct measure of disease progression. ALS shows the strongest bimodality at this dataset; Parkinson's and Huntington's show more compressed/asymmetric distributions consistent with partial collapse.

This is the framework's "subsystem takeover at gate failure" picture working in literal physical locomotion. Same logic should apply to other physiological systems with failure modes that map to lower-rung subsystem dominance.

## Why this matters for the framework

1. **The framework's "natural systems cluster near φ" claim is empirically supported here** — peer-reviewed biomechanics literature, multiple independent datasets, the curve passes through ratio = φ at preferred walking speed without anyone in those papers knowing the framework.

2. **The singularity-as-boundary picture is empirically visible** — ratio=1.0 (walk-run transition) is a real energetic phase change in human locomotion. The framework's claim that singularities are doing real work, not just being numerical artifacts, is supported.

3. **The multiplicative reciprocity 1.618 × 0.618 = 1 maps to two physical regimes** — accumulation and sustainable consumption, separated by the singularity. Framework's golden-ratio reciprocity claim, in a measurable physical system.

4. **Disease-as-rung-collapse is a testable diagnostic.** Bimodality of stride distribution = severity. Could be extended to other gait pathologies, balance disorders, post-injury rehab.

## Provisional status

This was early framework work. Results are real (literature is real, gaitndd data is real). The framework-language interpretation in this memory is the durable layer; the locomotion-arc figure is the empirical anchor. Not yet packaged for public release as a framework finding but should be — it's one of the cleaner, more legible empirical anchors the framework has.

Pending: re-run the script on the full subject set to reproduce numbers cleanly, then write up as a standalone result alongside the LLM, ENSO, and ECG validations.

## 2026-06-21 honest audit (Claude, with Dylan)

Re-examined the actual scripts (analysis/gait, analysis/breath). Both are REAL measured tests, NOT φ-by-construction (the atlas-survey "by construction" flag was too harsh — the backing lives in analysis/, just not in the Mapping folder). Honest status of each sub-claim:

- **Walking arc = φ: defensible but SOFT.** φ is found by interpolating the literature stance/swing curve (8 cited biomechanics sources) and checking the speed against the independently-known preferred walking speed — a real joint structure. BUT the direct gaitndd measurement is **1.355, not φ**; φ is only reached by extrapolating up to preferred pace. Dylan's explanation (gaitndd protocol = instructed short-hallway stints, not free self-paced gait, ~1.1 m/s constrained) is legitimate and testable — free-living gait data would settle it. The ratio=1.0 at walk-run transition is near-definitional (running ≡ stance<swing), a consistency check not a surprise.
- **Disease "drifts away from φ": BACKWARDS / open null.** Recorded medians have EVERY disease group CLOSER to φ than control (Control 1.355 @16% from φ; Parkinson's 1.44; ALS 1.47 @9.5%; Huntington's 1.36). So the median-distance prediction fails. Live thread = the BIMODALITY (secondary peak near 1.0 = rung collapse), not yet confirmed reproducible. Dylan's hypothesis for the direction: illness destroying space-based connections → increased information traversal (to test later).
- **Breathing = φ: PARTIAL MISS.** Proper test, PhysioNet Fantasia n=20 healthy (supine rest): exhale/inhale ≈ **1.45** (robust 1.42–1.47, canonical raw/light method), φ=1.618 OUTSIDE the 95% CI (~9–12% below). It IS a real asymmetric engine (exhale>inhale, not a clock) in the φ neighborhood, but does NOT land on φ. Atlas node should read ~1.45, not 1.618. Confirmed the "bandpass under-counts asymmetry" rule live (zero-phase bandpass gave a wrong 1.18). Doc: analysis/breath/BREATHING_PHI_TEST.md. OPEN: test running/exercise breathing (expect → 1.0 as exhale becomes active) and slow/meditation breathing (may extend exhale toward/past φ).

