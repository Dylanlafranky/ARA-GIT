# T464 chart contract

All charts are native portable-report charts backed by bounded reviewed datasets. Every chart is full width and has adjacent explanatory prose.

| ID | Analytical question | Family/type | Grain and fields | Supported claim |
|---|---|---|---|---|
| coverage | How many exact adjacent handovers remain? | comparison/bar | cohort × parent/pair count | audit denominator |
| length_window | What happens to observed length around division? | trend/line | relative minutes × excess tercile × cohort | visible handover/reset |
| excess_window | Does donor history separate receiver accumulation? | trend/line | relative minutes × excess tercile × cohort | historical carryover shape |
| area_window | How does orientation behave across the reset? | trend/line | relative minutes × excess tercile × cohort | directional history shape |
| window_counts | How much data supports each offset? | comparison/bar/line | relative minutes × observations | window support |
| individual_examples | What do real adjacent pairs look like? | trend/line | relative minutes × selected pair | event-level heterogeneity |
| primary_model | Does E/A improve next-excess prediction? | comparison/bar | cohort × model × MAE/R² | incremental prediction |
| residual_scatter | Is pre-history related to post-history after controls? | relationship/scatter | pair-level centred residuals | direct carryover relation |
| sequential_null | Is true adjacency unusual under within-parent shuffling? | uncertainty/histogram | null statistic × observed marker | order dependence |
| lag_decay | Does the relation weaken beyond the immediate handover? | trend/line | lag × correlation × cohort | temporal locality |
| orientation_model | Does A predict next A? | comparison/bar | cohort × model | orientation carryover |
| secondary_models | Which downstream child properties retain information? | comparison/bar | outcome × gain × cohort | scope of carryover |
| lineage | Does the primary direction transfer? | comparison/bar | cohort × gain | within-source transfer |
| sensitivity | Are results dependent on extremes or model form? | comparison/bar | sensitivity × metric | robustness |

Palette policy is a hard two-root cap plus neutrals per chart. Three historical-excess strata may use blue, orange and olive because their ordered identity is the comparison.

