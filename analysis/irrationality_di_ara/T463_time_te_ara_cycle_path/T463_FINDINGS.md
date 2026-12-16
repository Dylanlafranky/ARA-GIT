# T463 findings — ordered cycle path as a Time Te-ARA candidate

## Result first

The proposed whole-cycle relation path recovered a stable, chronological child-cycle shape, but it did **not** recover a standalone Time coordinate in this cut.

Across 1,070 eligible parent-cell lifespans and 23,620 natural division cycles, the relation coordinate crossed its nominal ridge at child phase 1.090 in development, 1.108 in the untouched same-lineage holdout, 1.011 in CellNum 2, and 1.029 in CellNum 3. Its signed curvature was also strongly order-sensitive: the holdout median signed area was 0.1066, outside the 95% shuffle interval 0.0769–0.0808 (empirical two-sided p = 0.00050). Explicit time reversal preserved accumulated path amount to 1.8e-15 while reversing signed area to 6.1e-16 numerical error.

That is genuine ordered geometry. It means the cell does not merely occupy the same endpoints; the chronological arrangement of its growth increments bends the path consistently.

However, the amount accumulated along that path was not a better clock:

- holdout closure MAE was 0.750 for the relation path, versus 0.672 for elapsed time and 0.589 for length;
- holdout eight-minute division-warning Brier score was 0.2235 for the relation path, 0.2233 for elapsed time, and 0.1682 for length;
- holdout AUROC was 0.704 for the relation path, 0.690 for elapsed time, and 0.822 for length;
- the parent-scale completed-path endpoint did not trend coherently through the lifespan (holdout median Spearman rho = -0.0236, cycle-order-null p = 0.297).

Two of six frozen gates passed: ridge transfer and order-sensitive curvature. The frozen interpretation is therefore **local within-cycle geometry only**.

## What is actually located in ARA terms

- **Parent:** one continuously tracked bacterial cell lifespan.
- **Child:** one natural post-division-to-next-division interval.
- **Connection-facing child:** log-length displacement from the observed post-division length.
- **Movement-facing child:** elapsed four-minute sampling intervals.
- **R_CM / R_AB candidate:** accumulated distance through the jointly scaled movement–connection plane.
- **Recovered landmark:** a transferable midpoint-like crossing slightly after child phase 1.0.
- **Recovered orientation:** a small but repeatable chronological bow, revealed by signed area.
- **Not recovered:** an amount coordinate that outperforms its component children or forms a parent-scale Time wave across successive cycles.

The strongest ARA-consistent reading is therefore: the relation carries **orientation and local distortion**, while the total travelled amount mostly recompiles ordinary time and growth. Calling the whole path amount “Time” would collapse this distinction.

## Why this was not another pass around the same circle

T463 deliberately separated four ideas that earlier tests had mixed:

| Earlier test | What it measured | What T463 changed |
|---|---|---|
| T452 | completed lifespan progress against clock progress | used natural child cycles without normalising each tested cycle by its own endpoint |
| T454 | scalar residual `clock − generation` | accumulated an ordered two-coordinate path |
| T461 | fitted pointwise state×change interactions | used parameter-free path geometry and mandatory simple controls |
| T462 | parent size-ridge interpolated into child phase | sampled the connection-facing history continuously inside each child cycle |

The new result tells us *which part* of the repeated idea survives: not the scalar amount, but the ordered bend and its ridge location.

## Limits

This is one public mother-machine study with four-minute sampling. Length is the only continuously sampled biological state channel used here, and bacterial elongation is close to monotonic inside many cycles. The movement coordinate is therefore already an ordinary clock, while the connection coordinate is itself strongly proximal to division. A path made from those two children can be geometrically meaningful without supplying an independent parent identity.

The lineage-transfer cohorts are internal descendants from the same experiment, not independent laboratories, media, or species. The result does not establish a universal 0–2 scale, Time as a physical parent, death prediction, or transfer to yeast, animals, light clocks, gravity, or spacetime.

## Smart next test

Do not simply accumulate the same path again. Freeze the ridge and orientation result from T463, then move to a source with two **independently measured, continuously sampled state children** within each natural cycle—for example size plus a physiological or gene-expression channel—while keeping elapsed time outside the proposed relation until evaluation. If the ordered relation between those two state children predicts the held-out ridge or division better than either child and the ordinary clock, it would test whether R_AB contributes a missing Time-facing component rather than merely redescribing clock plus growth.

The sharper candidate produced by T463 is therefore:

> A Time-facing contribution, if present here, is more likely encoded in chronological orientation/curvature or in how successive child cycles couple than in the cumulative R_AB path amount alone.

