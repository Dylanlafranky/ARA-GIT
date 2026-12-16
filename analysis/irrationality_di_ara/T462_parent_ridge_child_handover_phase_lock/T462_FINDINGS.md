# T462 — parent ridge versus child handover phase lock

## Result in one sentence

The size-facing parent ridge is unusually close to a child handover in the small experiment-9 holdout, but development and the 119-cell external bank do not reproduce it, so the frozen outcome is **cohort-specific geometry**, not a transferred parent-ridge/child-handover lock.

## Exact relational address

- **Parent identity:** one continuing mother-cell lifespan.
- **Connection-facing parent witness:** cell cross-sectional area.
- **Parent coordinate:** `P_size = 2 log(S/S0) / L*`, where `L*` is the development median terminal log-area growth.
- **Parent ridge:** `P_size=1`, which equals area reaching `1.442×` the cell's observed starting area.
- **Child identity:** one division interval.
- **Child Phase A:** traversal from the prior G1 boundary (`0`) to the next G1 boundary (`2`).
- **Child handover:** phase `0/2`.
- **Measured relation:** the child phase at which the parent ridge is crossed.

This is a size-facing parent-state proxy. It is not Time itself, death, or the published Senescence Entry Point.

## Main numbers

| Cohort | All cells | Ridge crossings | Coverage | Median handover distance `d` | Broken-time null median | Empirical `p(d)` | Circular mean phase |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development, experiments 7–8 | 94 | 88 | 93.6% | 0.539 | 0.499 | 0.767 | 1.334 |
| Holdout, experiment 9 | 12 | 11 | 91.7% | 0.229 | 0.499 | 0.023 | 1.886 |
| External, experiments 1–6 | 119 | 113 | 95.0% | 0.514 | 0.501 | 0.601 | 1.498 |

`d=0` is an exact child handover; `d=1` is the child midpoint.

## What the geometry says

The parent coordinate itself transfers well enough to be measurable: 212 of 225 cells cross the frozen ridge. The key relation does not transfer. Experiment 9 piles up near the joined `0/2` handover pole, whereas development is broad and the external bank is almost exactly as far from handover as its broken-time control.

The holdout result is narrow in two senses:

1. it contains only 11 eligible cells;
2. it is unusually close under the within-cell time-offset control (`p=0.023`) but only borderline under cross-cell lifecycle pairing (`p=0.057`).

The post-result threshold sweep does not reveal one nearby universal ridge. Experiment 9 reaches its lowest median distance at the frozen `P=1`, while the external bank's lower values occur at other thresholds and reduced coverage. That pattern cannot be promoted to a new gate because the sweep was opened after the frozen result.

## Potential distortions

Local child-cycle duration does not explain the mismatch cleanly. Its Spearman correlation with signed phase offset is weak in development (`0.183`), holdout (`0.138`) and external (`0.132`). The holdout distance correlation is larger (`-0.415`) but rests on 11 cells and does not transfer.

Experiment 9 is also unusual relative to development experiments 7 and 8, even though all three belong to the Rpl13A platform. The observed pattern therefore cannot be reduced to “same platform versus different platform.” Batch biology, a small-sample fluctuation, source-specific distortion, and an incorrect parent witness remain live alternatives.

## Rpl13A sensitivity

The concentration-loss coordinate has strong phase concentration in development against the within-cell time-offset null (`p=0.00020`), but not against cross-cell lifecycle pairing (`p=0.585`), and not in the holdout (`p=0.443` for concentration). External experiments have no Rpl13A observations. Rpl13A therefore does not provide transferred confirmation.

## Validation and data quality

- Source rows: 3,252.
- Source cells: 225.
- Duplicate grain rows: 0.
- Missing size rows: 0.
- Non-increasing within-cell time steps: 0.
- External Rpl13A missingness: 1,994/1,994 rows, structural by source design.
- Independent checks: 32/32 passed.

## What this does not establish

- It does not show a scale-invariant Time relation.
- It does not directly observe the parent ridge inside the child cycle: parent state is sampled at G1 boundaries and the crossing is linearly interpolated.
- It does not predict a future ridge from a partial live history.
- It does not establish why experiment 9 differs.
- It does not justify tuning a new ridge threshold on the same cells.

## Recommended next test

Keep the same hierarchical ARA question, but change the **measurement architecture**: use a parent state channel sampled continuously between child handovers. Freeze one development ridge, locate it directly rather than by interpolation, and test its child phase in same-platform and external cohorts. At least two independent parent witnesses should be present in every cohort so a transferred relation cannot depend on one proxy.
