---
name: LLM closure index predicts Pythia capability
description: 2026-05-10 — closed Information³ triangles per active component, divided by loose-thread fraction, correlates Spearman ρ=1.000 with 5 of 6 standard NLP benchmarks across Pythia 70M/160M/410M/1B. Pearson r vs log(closure) = +0.886 to +0.997. Computed purely from internal activations during 200-step generation, no benchmark data used in prediction. Largest LLM-application result of the framework so far.
type: project
originSessionId: 88903ff3-94fd-4487-b185-a3c62b46aeee
---

## The result

The framework's "intelligence index" — closed Information³ triangles per active component, divided by loose-thread fraction — was computed on Pythia-deduped 70M / 160M / 410M / 1B from autoregressive generation activations alone. Then matched against published EleutherAI benchmark scores at step 143000.

| Pythia | closure index | LAMBADA | PIQA | ARC-e | ARC-c | SciQ | WinoGrande |
|---|---|---|---|---|---|---|---|
| 70m  | 80    | 0.192 | 0.598 | 0.385 | 0.162 | 0.606 | 0.492 |
| 160m | 756   | 0.342 | 0.618 | 0.440 | 0.201 | 0.720 | 0.497 |
| 410m | 877   | 0.524 | 0.675 | 0.517 | 0.202 | 0.826 | 0.534 |
| 1b   | 6,284 | 0.580 | 0.700 | 0.585 | 0.245 | 0.870 | 0.529 |

**Spearman ρ = +1.000** on LAMBADA, PIQA, ARC-easy, ARC-challenge, SciQ.
**Spearman ρ = +0.800** on WinoGrande (which is a known weak-scaling benchmark).
**Pearson r vs log(closure)** ranges +0.886 to +0.997 across the five clean benchmarks.

## Why this matters

The closure index uses no benchmark data, no behavioural test, no human evaluation. It's computed from how the model's internals couple to each other during 200 generation steps. The framework's "closed triads force consistency where open dyads allow indeterminacy" prediction (from `framework_quantum_entanglement.md`) translates into: more closed structure → more capability. The data fits exactly that prediction across the four Pythia sizes tested.

This is the largest single LLM result of the framework so far. Promotes the framework from "interesting interpretability tool" to "framework metric predicts capability without behavioural testing."

## Two intelligence signatures separable on the same data

- **Hierarchical organisation** (within/across-layer correlation ratio): peaks at Pythia-410M (24 layers). Tracks layer depth.
- **Closure density** (triangles per active node): peaks at Pythia-1B. Tracks total parameters / dynamical richness.

Framework prediction: both matter. Width gives density; depth gives the rungs to organise it on. A model can be deep+narrow (more rungs, sparser per rung) or wide+shallow (fewer rungs, denser per rung). Different organisational shapes of intelligence.

## Caveats (be honest with these in any write-up)

- n=4 model sizes is small. Spearman ρ=1.000 striking but bounded by sample size.
- Single seed, single prompt for the closure measurement.
- Closure index partly driven by global activation drift, not purely fine-grained dynamical coupling. Partial correlation analysis would tighten claim.
- Correlation, not causation. Closure and capability both correlate with model size; the framework predicts a mechanistic link but interventional evidence (changing closure without changing other things) needed to confirm.

## Confirming experiment (cheap, runnable)

Add Pythia-1.4B / 2.8B / 6.9B / 12B to the analysis. If Spearman ρ stays near 1.000 across all eight sizes against multiple benchmarks, the result becomes much harder to dismiss as small-sample luck. Compute is moderate (each size run is ~5-30s on CPU plus model download); fits within an Anthropic API credits budget if running on Anthropic's own models, or on local hardware for Pythia.

## Parameter-count confound test — script built 2026-05-30, awaiting external run

To answer "is closure just a proxy for parameter count?", built `TheFormula/llm_closure_vs_paramcount.py` (self-contained, re-runnable: self-installs torch CPU + transformers, self-fetches Pythia from HF, embeds its own held-out eval text). Two designs:
- **DESIGN A (decisive) `--mode checkpoints`**: one fixed size (default 160M), sweep training-checkpoint revisions step1000..step143000. Params FROZEN, so any closure↔capability correlation cannot be param count.
- **DESIGN B `--mode sizes --rotate`**: sweep sizes, then partial-correlate closure vs capability controlling for log(params). Partial-corr maths unit-tested: confound case collapses (+1.0→+0.42), real-signal case holds (+1.0→+0.99).

Capability proxy = held-out perplexity (capability = −mean token NLL, higher=better), computed on a disjoint input from the closure prompt so neither leaks. Closure metric is byte-identical to `llm_size_series.py` (threshold 0.85, trace(A³)/6, 200 gen steps, seed 42).

**Could NOT run in the Cowork sandbox** (confirmed 2026-05-30): root disk 1.2 GB < torch ~1.7 GB; big mount too slow to finish install inside 45s/call ceiling; /dev/shm only 512 MB; detached jobs reaped at call end. HF + torch wheel download fine — fetching is not the blocker, install/storage/runtime is. **Dylan is having a friend run it on a real machine and will send results.** When results arrive, this resolves caveat in line ~40 ("partial correlation analysis would tighten claim").

## NEXT TEST — KEYSTONE looseness (not aggregate), Dylan 14 Jun
Aggregate loose-count test FAILED (repetition confound + wrong quantity). Refined hypothesis: **hallucination spikes when a KEYSTONE/foundational load-bearing node is a loose thread** — NOT total loose count, NOT the late/peripheral threads. A loose keystone makes everything built on it ungrounded (arch metaphor). Measure: identify keystone nodes (centrality/hub OR early-layer/base-rung OR early subject/premise tokens), test whether THOSE being loose predicts hallucination, CONTROLLING for total loose count (which shouldn't predict). Define keystone by role/centrality not raw coupling (repetition confound). Proposed, not run — the live internal direction.

## Falsifying experiment

A larger Pythia model with lower closure index than a smaller one would break the rank correlation immediately. Or: a different model family (GPT-2, OLMo, Llama) where closure index and benchmark scores diverge.

## Closure → hallucination CAUSAL FIRST CUT (14 Jun 2026 — was untested, now run)
Within-model test: pythia-70m, n=30 grounded vs n=30 false-premise/forced-confabulation, per-generation closure.
**Closure SEPARATES in the predicted direction — confab lower (median 0.136 vs 0.182, Mann-Whitney p=0.017, AUC 0.64).** **⚠️ SCRATCHED (bigger-model rarity-matched run, 14 Jun): does NOT generalise.** 160M/410M/1B all point WRONG way (confab HIGHER closure, AUC 0.39/0.37/0.48); only 2.8B right (AUC 0.82). MECHANISM: small models confabulate by REPEATING the made-up token → repetition RAISES closure → opposite of 'loose'. The trace(A³) metric conflates grounded structure with repetitive echoing. The 70M positive was likely rarity-confound + repetition artifact. **Internal closure = NOT a robust hallucination detector.** Only the BEHAVIORAL Gemini signal (consistency/uncertainty) holds. 2.8B lone win → test 6.9B/12B.
Significant but MODEST. `loose_frac` does NOT separate (both 0.909, saturated on 70m). Fences: 70m hallucinates on
everything (muddy labels), and a token-rarity confound (confab prompts have rare/fictional words → could lower closure
independent of hallucination). Promising first signal, NOT clean. Next: bigger model (160M/410M, unsaturates loose_frac)
+ rarity-matched prompts + per-token. Connects to this session's one-sided/lossy-flywheel (flow without closing structure).
See LLM/LLM_CLOSURE_HALLUCINATION_RESULT.md. GEMINI behavioral shadow (closed model): self-consistency separates ~2× (ground 0.65 vs confab 0.33, predicted) — a frontier model can't converge on a non-existent fact → indeterminacy = behavioral signature of unclosed/loose. (Uncertainty detector failed/under-counted but previews show Gemini DID hedge.) CROSS-MODEL: 70m confabulates confidently w/ low internal closure; Gemini surfaces it as low consistency + hedging — same signal inside vs outside, matches φ-deep×φ-wide 'honest uncertainty not confident fiction'.

## Future direction: closure → hallucination prediction

Framework predicts closure forces consistency; therefore high-closure models should hallucinate less. Pythia-1B is empirically known to hallucinate substantially less than Pythia-70M; closure index 78× higher. Causal version: same model, two prompts inducing different activation density patterns; score outputs for factuality; predict high-closure generations are more accurate. Untested but concrete.

## φ-deep × φ-wide all-closed prediction

Speculative extension: an LLM with depth and width both at φ-rung optimum, every active component participating in closed Information³ structure, would substantially eliminate hallucinations on within-knowledge content. Out-of-knowledge questions would surface as honest uncertainty rather than confident fiction. Cost: reduced creative-generation flexibility.

## Files

- `LLM_CLOSURE_VS_CAPABILITY.md` — full writeup
- `LLM_SIZE_SERIES_RESULT.md` — depth-vs-width finding
- `LLM_INFO_CUBED_RESULT.md` — closure scaling
- `LLM_ARA_PILOT_RESULT.md` — earlier dynamic vs static methodology
- `TheFormula/llm_size_series.py` — coupling-graph + closure metric
- `TheFormula/llm_closure_vs_capability.html` — visualisation with inlined data
- `TheFormula/llm_node_map.py` + viz — Pythia-70M coupling map
- `TheFormula/llm_ara_per_concept.py` + viz — eight-prompt-type ARA test

## Status

Confirmed at n=4 with strong rank correlation. Released as preliminary to public repo with caveats explicit. Real research direction to extend to full Pythia size series and other model families.
