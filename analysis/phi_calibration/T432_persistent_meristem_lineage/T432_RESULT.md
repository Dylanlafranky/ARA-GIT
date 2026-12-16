# T432 — Persistent Whole-Identity Meristem Lineage Result

## Status

**The frozen persistent-lineage test supports an ordered temporal child relation inside the complete meristem parent, but it does not support exact Phi as the unique generator.** The leading holdout candidate was `sqrt(2)-1`; exact Phi ranked second.

## Exact ARA cut

- **Parent identity:** one complete Arabidopsis shoot-apical meristem.
- **Children:** persistent primordium-associated peaks detected without a candidate angle.
- **Connection-facing information:** PIN1-supported peak structure and child order.
- **Traversal/time information:** the same registered children followed through `0`, `5`, `10` and `14 h`.
- **Development identities:** E35-SAM4 and E35-SAM6.
- **Untouched holdout identities:** E37-SAM5 and E37-SAM7.
- **Primary question:** does one frozen asymmetric child sequence preserve and predict the later whole-parent identity?

This is a whole-parent longitudinal cut. It is not a test of one anonymous child, a still image, or the visual resemblance of a golden spiral.

## Main holdout result

At `14 h`, using 11 persistent children across the two untouched identities, the identity-balanced Cartesian errors were:

| Rank | Candidate | Error (parent radii) | Angular MAE |
|---:|---|---:|---:|
| 1 | `sqrt(2)-1` | `0.477789` | `23.014°` |
| 2 | exact Phi | `0.528354` | `26.369°` |
| 3 | Fibonacci `8/21` | `0.533303` | `26.643°` |
| 4 | `3/8` | `0.564209` | `28.251°` |
| 5 | `1/e` | `0.614443` | `31.079°` |
| 6 | nearest available space | `0.723622` | `37.195°` |
| 7 | E35-fitted `114.15°` | `0.925081` | `51.428°` |
| 8 | half turn | `1.019616` | `52.184°` |
| 9 | quarter turn | `1.114589` | `60.213°` |

The top-three order was the same at `10 h`. A five-pixel target-centre perturbation left `sqrt(2)-1` first in all 2,000 draws.

## What survives the controls

For exact Phi:

- shuffled persistent identities: `p = 0.0009995`;
- destroyed phase continuity: `p = 0.006497`;
- shuffled child order: `p = 0.022989`;
- shuffled PIN1 time labels: `p = 0.046977`;
- arbitrary random increments: `p = 0.129435` — **failed**.

For `sqrt(2)-1`, all five corresponding controls passed, including arbitrary random increments at `p = 0.042979` and PIN1-time shuffling at `p = 0.023488`.

Reversing time changed the ranking: the E35-fitted rule became first, exact Phi second and `sqrt(2)-1` sixth. The observed result therefore depends on ordered temporal history rather than only the final static child arrangement.

## New-child sector

Only one child was newly observed at `10 h` and persisted at `14 h`, so this part is explicitly underpowered. Its `14 h` angular errors were:

1. nearest available space: `3.411°`;
2. `1/e`: `9.773°`;
3. `3/8`: `17.288°`;
4. Fibonacci `8/21`: `23.785°`;
5. exact Phi: `24.907°`.

This raises a useful ARA distinction for a future frozen test: preservation of an established parent layout may follow a different relational rule from insertion of a genuinely new child. One event cannot establish that split.

## ARA interpretation

The strongest warranted interpretation is:

> A complete circular parent retains an ordered, phase-sensitive child relation through time. The test detects that temporal relational structure, but it does not identify exact Phi as its universal generator.

This is compatible with the ARA proposal that a parent identity is generated and maintained by asymmetric child relations. It does not establish `sqrt(2)-1` as a new ARA constant. The winner differs between the development and holdout identities, and exact Phi does not win separately in both E37 identities.

## Instrument boundary

Both holdout identities passed the persistent-lineage gates:

- E37-SAM5: 5 persistent children, all primary lineages unambiguous;
- E37-SAM7: 6 persistent children, all primary lineages unambiguous.

However, the frozen E37 parent-radius detector reached its `359 px` search ceiling in every holdout frame. Consequently:

- child order and angular comparisons remain interpretable;
- the absolute parent-radius estimate is capped;
- radial and Cartesian magnitudes are instrument-limited and must not be promoted as clean physical scale measurements.

## Frozen verdict

- **Persistent ordered whole-identity relation:** supported in this dataset.
- **Exact Phi as the unique whole-identity generator:** not supported.
- **`sqrt(2)-1` as a universal replacement:** unresolved; it is the best frozen candidate here, not a law.
- **Different rules for established-layout persistence and new-child insertion:** promising but unresolved.

## Recommended next test

Use an independently acquired meristem series with at least six time slices, uncapped parent segmentation and directly annotated primordium birth order. Keep the candidate family and the two targets separate and frozen:

1. preservation of persistent child lineages around the whole parent;
2. insertion sector for every genuinely new child.

The complete portable report is `T432_WHOLE_IDENTITY_LINEAGE_REPORT.html`. It passed artifact validation and structural packaging verification; no compatible local Chromium executable was available for browser-level QA.
