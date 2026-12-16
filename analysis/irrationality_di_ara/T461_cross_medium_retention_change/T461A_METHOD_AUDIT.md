# T461A method audit — result quarantined

T461A was frozen and run, then audited before interpretation.

## What it actually measured

The declared children were:

- child (A), state position: `x_generation`, `x_clock`;
- child (B), local change: `local_interval_ara`, `interval_trend`, `clock_excess`.

The added term called `relation_rab` was `ara_phase_product = (x_generation-1)(x_clock-1)`.
Both factors belong to child (A). T461A therefore tested an **intra-state interaction (R_{A_1A_2})**, not the intended cross-child relation (R_{AB}).

## Consequence

- The T461A yeast result cannot support or refute Time-as-(R_{AB}).
- Its generated files are retained as an audit trail.
- Its graphs may describe how two state-position coordinates interact, but must not be labelled the parent-Time relation.

## Quasar measurement failure

The quasar branch also fails as a parent-Time evidence test:

1. dispersion and correlation have 
   
   \[
   |\rho_{\mathrm{Spearman}}|>0.95
   \]
   
   in six of eight branches, so the proposed children are usually one alignment relation viewed in opposite directions;
2. the frozen 80%-of-maximum matched-observation rule excludes the published-delay region for RXJ1131 D−B and WFI2033 C−B and places WFI2033 A−B just beyond the eligible range.

The three quasar selector gates are therefore displayed as **support-truncated diagnostics**, not counted as evidence for the theory.

## Corrective action

T461B is frozen separately before its results. It introduces only genuine cross-child (A_iB_j) interactions and compares them with both the plain additive model and a matched-capacity model containing the same number of within-child nonlinear terms.

