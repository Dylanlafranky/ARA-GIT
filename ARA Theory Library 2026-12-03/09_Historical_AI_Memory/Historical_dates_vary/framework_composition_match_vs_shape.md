---
name: Composition-match vs shape-match — the bridge to cross-species prediction
description: Dylan 2026-05-12. Pool-sweep test failed because we matched landmark windows by surface shape (z-scored curves), not by ARA-composition (per-rung profile). The framework's claim is that shared composition transfers trajectories. Two windows can have identical shapes from different rung-mixtures by coincidence — shape-match is a coincidence detector. Need to match by per-rung ARA profile instead. Pigs as intermediate-rung target also worth testing.
type: framework
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---
## What happened

The pool-sweep test (2026-05-12, `decomposition_pool_sweep.py`) tried to demonstrate Dylan's "pool-matching should filter for high-quality cross-species pairs" principle. Result: 70 (mouse, human-segment) pairs, mean landmark correlation 0.86–0.96 across landmark lengths 7–56, mean trajectory correlation around 0 across ALL landmark lengths. The correlation between (landmark_corr, trajectory_corr) was essentially zero. High-landmark-corr pairs gave the SAME quality decomposition as low-landmark-corr pairs.

Reading: pool-matching by surface shape didn't operationally improve cross-species prediction.

## Dylan's interpretation — the "rock" metaphor

> "Right now we're seeing one rock and saying it is the same as another rock, whereas we need to be matching the weird shaped clay and concrete rock to the weird shaped clay and concrete rock, whereas right now we're probably comparing it to the clay and limestone rock."

Two windows can have identical z-scored curves (same outline) while being produced by different underlying ARA-rung mixtures (different composition). Shape-match alone is a coincidence detector. Composition-match would be the actual framework predicate for cross-species transfer.

## The bridge

Replace surface-shape-matching with per-rung ARA-composition-matching:

1. For each candidate landmark window, compute its per-rung ARA profile: which rungs carry energy, with what asymmetry value, at what relative fraction.
2. Match pairs only if their ARA profiles agree across rungs (not just if their z-scored curves agree).
3. Re-run decomposition on the composition-matched pool.
4. Compare to the shape-only matched pool.

Framework prediction: composition-matched pairs should transfer trajectories better than shape-matched pairs. If they do, the framework's "shared composition → shared trajectory" claim is confirmed operationally. If they don't, the framework's predictive scope has a clean limit at "shared map only, no trajectory transfer even with composition match."

## Why this is worth pursuing

Biomedical research already uses mice and pigs as human models. Drug trials, surgical practice, cardiac research — all premised on cross-species transfer working at some level. The framework's contribution isn't discovering that animal models work; it's formalising **why** and giving a method for extracting the transferable part from the noise.

If composition-matching cleanly separates "transfers" from "doesn't transfer," that's an immediately useful practical tool. Researchers could check whether their mouse-model experiment is operating on a composition-matched window before running expensive validation in humans.

## Pigs as the intermediate rung

Mouse→human is ~4 φ-rungs apart (period ratio ~6.6). Pig→human is ~0.4 rungs (period ratio ~1.2 — both ~60-80 bpm). Under the Kevin-Bacon coupling-decay rule (`framework_coupling_distance_decay.md`):
- Pig→human coupling ≈ (1 − π_leak)^0.4 ≈ 0.98 (near-neighbour strength)
- Mouse→human coupling ≈ (1 − π_leak)^4 ≈ 0.83 (substantially attenuated)

Framework prediction: pig-derived prediction should transfer substantially better than mouse-derived for the same task. Testable if pig HRV data is available (PhysioNet veterinary/research-animal collections; BIDMC/MIMIC surgical-training pig data).

## Status — TESTED 2026-05-12 — FALSIFIED

`TheFormula/decomposition_composition_match.py` ran the test the same day Dylan proposed it. 70 (mouse-specimen × human-segment) pairs, three matching strategies: shape-best, composition-best, combined-best.

Results:
- Composition-best achieved cosine similarity 1.000 (literally identical FFT-magnitude profiles at φ-spaced periods).
- Trajectory correlation at chance level across ALL strategies (−0.015, +0.002, −0.010).
- Correlation between composition-similarity and trajectory-correlation across 210 pair-strategy results: +0.035 (zero).

**The "composition-match → trajectory transfer" version of vertical-ARA is operationally falsified.** Position-independence holds even under perfect composition matching. The bridge metaphor was correct (we did successfully match clay-to-clay) but the bridge doesn't lead to trajectory transfer.

Caveat on Strategy B's apparent MAE win: composition-best selects windows in stable RR regimes where persistence MAE is also lower (49.8 vs A's 78.9). The "lower MAE" is mostly "less to predict in those windows," not better prediction. Δvs persistence stays negative for all strategies.

What this confirms: vertical-ARA's "shared map, not shared position" rule is more fundamental than any specific window-matching criterion. It holds under shape-match, composition-match, longer landmarks, multi-pair pools — every variant tested. This is geography of the framework, not tool-shortage.

Still in play (different mechanism, not falsified by this test): Future Test 1 — aggregate multi-mouse + multi-human framework-prior ML, where the framework provides structural priors and a small model learns the residual phase-position. That's not landmark-matching; that's learned-residual.

The Pigs path (Future Test 1b) is also untouched by this falsification — it's a coupling-distance test, not a matching-criterion test.
