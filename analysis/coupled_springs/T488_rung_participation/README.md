# T488 · How much of a spring's energy does each pair of turns hold?

18 December 2026, Brisbane · [Dylan's question and the earlier inverse](<../../../6.1 Terra/ARA_RUNG_POSITION_AND_PARTICIPATION_2026-12-18.md>) · [First plan](PLAN.md) · [Follow-up plan](OPPOSITE_PLAN.md) · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>)

**Two views of a coil and a reference pull recovered the distribution of elastic energy in this model.** In 35 new simulations the mean absolute error was **0.075 percentage points** per two-turn section. The worst section missed by 0.265 points. The first attempt, using just one side, failed when the marks were forced to line up.

Dylan suggested using the nested half and quarter relationships to measure participation. Terra chose the cuts, predictors and thresholds. The forecasts used observable displacements. The targets came from the elastic energy of all the wire elements. Both were computed from the same static simulation. We have no independent laboratory validation here.

## Where multiplication enters

The whole spring is eight turns. Each child is four turns. Each grandchild is two turns. Two equal splits give each grandchild 25% of the energy. One observed share of 25% could also come from unequal splits, for example 40% times 62.5%.

Consider the first two turns of N5 under matched loading M2, labelled C in the interactive comparison. The [observations](opposite_results/markers.csv) gave the following [prediction](opposite_results/predictions.csv) before we evaluated the [wire energies](opposite_results/targets.csv). Look for 96-N5-M2.

| Reading | Prediction | Wire energy |
|---|---:|---:|
| Turns 1–4 within the whole | 70.677% | 70.702% |
| Turns 1–2 within turns 1–4 | 64.763% | 64.761% |
| Turns 1–2 within the whole | **45.772%** | **45.787%** |

Multiplying $0.7067697$ by $0.6476290$ gives approximately $0.45772$ of the parent, or **0.91545 of its Te-ARA total of 2**. The same grandchild has a contribution of about 1.29526 on the first child's own 0–2 scale.

The first child centre $c$ on the predicted participation diameter is 0.70677. Its second grandchild centre $g$ is 1.16449. Their difference gives the first grandchild's share, 0.45772. A centre can cross 1 on this ruler even though the actual coils retain their order. These centres are derived from the marker readings. No sensor directly observed a centre of energy.

For widths $w_i$ within a half of width $H$ and parent width $W$, the multiplication $(H/W)(w_i/H)=w_i/W$ is exact. The empirical risk lies in predicting the widths. Multiplication adds no accuracy over direct normalisation. The hierarchy lets us read both the internal split and each part's contribution to the parent without adding a child twice.

## T488 · What one side missed

We marked turns 0, 2, 4, 6 and 8. All five marks face the same way around the wire. We measured how much each two-turn interval extended along the spring axis under a total extension of 100 µm. The original marker rule assigned each interval its fraction of the total extension. A second estimate used a lighter 50 µm pull to infer relative stiffness.

**The first test failed its combined criterion.** Each group needed a mean absolute error of at most 1 percentage point and an improvement over equal quarters. The lighter reference made both held groups worse with this one-sided estimator.

| Mean absolute error in percentage points | End pull, 6 | Two holds, 14 | Matched marks, 28 |
|---|---:|---:|---:|
| Equal quarters | 6.044 | 6.133 | 4.559 |
| Extension on one side | 0.057 | 0.204 | 1.989 |
| Squared extension, assuming equal stiffness | 5.916 | 5.667 | 3.215 |
| One side with reference pull | 0.057 | 3.625 | 4.246 |
| One side with known wire diameters | 0.057 | 3.625 | 4.246 |

[Scores](results/summary.csv) · [Numerical checks](results/audit.json) · [Predictions](results/predictions.csv) · [Targets](results/targets.csv)

**A limit we can put a number on.** In matched case M1 the four extensions were 32, 18, 22 and 28 µm on every wire. The first two turns held 26.72% on wire A and 40.09% on B. Any method seeing only these five axial marks at this load must make the same prediction for both. Its worst error on this pair is therefore at least **6.69 percentage points**, half their separation. The [bounds](results/floors.csv) concern those measurements alone. The rest of the wire was free to deform differently.

For E and C with all four extensions equal, I predicted the correct direction but overstated the difference. The reference-pull estimate put the first section at 18.74% and 31.26%. The detailed calculation gave 24.49% and 25.62%.

## T488B · Looking around the coil

I selected this method after seeing T488. The [second plan](OPPOSITE_PLAN.md) designated five new thickness profiles and seven loading arrangements per profile. The earlier 48 cases were for diagnosis only. The following table uses **only the 35 new cases**.

For each section measure the original extension $u$ and a second reading $v$ from the opposite side. The opposite marks are half a turn in from each edge. Double the extension between them to express it per two turns. Call their average $a=(u+v)/2$ and their half-difference $s=(u-v)/2$. Let $b$ be the corresponding average during the lighter end pull with no holds.

$$
w=\frac{a^2+s^2}{b}=\frac{u^2+v^2}{2b}.
$$

If the front reading increases while the back falls by the same amount, the average hides the change. The difference preserves it. The two readings are on opposing sides of the helix. This experiment does not establish two perpendicular Di-ARA cuts or assign each signal to a fundamental phase.

| Mean absolute error in percentage points | End pull, 5 | Two holds, 10 | Matched marks, 20 |
|---|---:|---:|---:|
| Equal quarters | 6.526 | 7.293 | 6.605 |
| Original markers | 0.064 | 0.397 | 2.268 |
| One side with reference pull | 0.064 | 5.163 | 5.524 |
| Both sides, average only, with reference | 0.064 | 0.191 | 0.426 |
| Both sides including difference, no reference | 5.991 | 5.884 | 6.451 |
| **Both sides including difference, with reference** | **0.064** | **0.066** | **0.081** |
| Both sides including difference, known diameters | 0.064 | 0.066 | 0.081 |

**The second estimate passed the planned criteria.** Keeping the side difference improved the mean error over the four sections in every one of the 30 held cases relative to keeping only the average with the same calibration. Under free pulls it made no material difference. The average alone already put all 35 cases within the two-point tolerance. The difference improved precision. Removing both the reference and the knowledge of thickness lost much of the accuracy.

[Group scores](opposite_results/summary.csv) · [Individual errors](opposite_results/scores.csv) · [Checks](opposite_results/audit.json) · [Estimator](opposite.py)

### Why the mechanics comparison matters

Under a common force a linear spring stores $F\delta/2$, so extension alone can recover shares for ideal sections in series. If local forces differ, [linear spring energy](https://openstax.org/books/university-physics-volume-1/pages/8-key-equations) suggests weighting squared displacement by stiffness. The [helical spring approximation](https://istam.iitkgp.ac.in/resources/2014/proceedings/59-istam-sm-fp-166.pdf#page=2) gives stiffness proportional to wire diameter to the fourth power when the other dimensions and material are fixed.

The calibration supplied approximately the same relative stiffness through $1/b$. The known-diameter estimate used the same two-sided geometry with the fourth power of diameter in its place. Their largest difference across 140 new section shares was **0.000026 percentage points**, smaller than the resolution sensitivity. This supports estimating relative stiffness from the light pull within this model. It gives no evidence of extra accuracy over the diameter-based calculation. Neither simplified calculation uses the full 3D strain field.

### Limits and reproducibility

- **Precision matters.** Rounding each axial displacement to 0.1 µm gave mean error 0.089 points, with all 35 cases within two points per section. At 1 µm it gave 1.017 points, with 22 of 35 within two points. Rounding is only one measurement limitation.
- **Viewing direction matters.** After scoring, I tried two interior one-turn spans a quarter-turn around the wire. Mean error for the 20 matched cases rose from 0.081 to 0.445 points. Both the azimuth and the sampling intervals changed. [Exploratory check](opposite_results/orientation.csv)
- **Solver checks.** The earlier 15 T481B preparations replayed within 0.000006 points per section. Across 48, 96 and 192 elements per turn, the largest section change relative to 96 was 0.023 points or less. The largest relative mismatch with external elastic work was below 0.00000025. A [separate numerical check](check.py) reproduced the direct normalisation and the element energies from local stiffness matrices.
- **Scope.** The simulations use a linear elastic wire at rest with step changes of thickness at two-turn boundaries. All holds are applied at a common azimuth. The lighter pull is the scaled end-only solution of that same linear system. These cases do not measure energy flow between coils, release timing, or available grip. The next practical check would independently measure deformation and strain under a load placed between the marks, with thickness changes away from the chosen boundaries.

Run in this folder with Python, NumPy and SciPy. The recorded run used Python 3.14.2, NumPy 2.4.6 and SciPy 1.17.1. Use fresh output names. Keep the adjacent T479 and T481B folders and the archived first-run results for the replay checks.

~~~sh
python -B prepare.py replay
python -B score.py replay
python -B opposite.py prepare replay_opposite
python -B opposite.py score replay_opposite
python -B check.py replay_opposite
~~~

The [first](results/freeze.json) and [second](opposite_results/freeze.json) manifests hash the forecasts, observations, plans and calculation inputs locally before each scoring step. They supply no external timestamp. A clean rerun reproduced all sixteen output files byte for byte on this machine.
