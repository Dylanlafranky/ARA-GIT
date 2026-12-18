# T488 · Can marker positions recover participation?

18 December 2026, Brisbane · Local plan written before computing these new cases. The earlier [five preparations](../T481B_static_feasibility/README.md) and the [centre reconstruction](<../../../6.1 Terra/ARA_RUNG_POSITION_AND_PARTICIPATION_2026-12-18.md>) were already known. No external timestamp or independent laboratory data.

Dylan suggested using the half and quarter scale steps to recover how much each part participates. Terra chose the measurements, the mechanical comparisons, the extra calibration and the numerical criteria below. An unsuccessful mapping will count against that mapping.

## Cut

- **Who** · Eight-turn parent, two four-turn children and four two-turn grandchildren. Start at the moving end. Follow the original T481B wire model and its end constraints.
- **What** · Predict each grandchild's fraction of the parent's stored elastic energy. Determine the physical reference later by summing the energies of the 3D wire elements. Also score both half shares and the within-half splits. This measures storage, not transfer across the join.
- **When** · Static equilibrium under 100 µm total axial extension. For the second reading, first observe a separate 50 µm end pull without additional holds on the same wire.
- **Where** · Track axial displacement relative to rest at turns 0, 2, 4, 6 and 8. A single shape means these five axial marks. Keep the same orientation on all three rungs.
- **Why** · Determine when the extent of one identity within another can be inferred without already knowing the energy distribution.
- **How** · Save the predictions from the markers before scoring with the strain energies. A second mechanical comparison can also use the known wire diameters. Keep the T481B records as a solver check only.

## Cases

Use radius 20 mm, pitch 11 mm and nominal wire diameter 2 mm. Multiply the wire diameter in the four sections by these factors in order.

| Wire | Factors |
|---|---|
| U | 1, 1, 1, 1 |
| E | .88, 1, 1, .88 |
| C | 1, .88, .88, 1 |
| A | .90, .94, 1, 1.05 |
| B | 1.05, 1, .94, .90 |
| X | .86, 1.04, .96, 1.02 |
| Y | 1.02, .96, 1.04, .86 |

1. **End pull** · Let all interior marks settle freely. Six nonuniform cases. Keep uniform U as a solver reference outside the 48 scores.
2. **Two holds** · From the free position at 100 µm, displace turns 2 and 6 by +4 and −4 µm respectively along the axis, then do a separate trial with the signs reversed. Turn 4 remains free. Fourteen cases.
3. **Matched marks** · Independently constrain turns 2, 4 and 6 to give the following four sets of additional lengths between marks in µm. Use each on all seven wires. The sets are (25,25,25,25), (32,18,22,28), (18,32,28,22) and (31,26,24,19). Twenty-eight cases. The marks coincide across wires by design. Transverse motion and section rotations remain free at those marks.

## Rules and advance expectations

Let $d_i$ be the observed axial extension of section $i$ and $b_i$ its extension on the light reference pull. Flag any nonpositive extension. For each rule use positive widths $w_i$. Let $W$ be their sum and $H$ the sum for the relevant half. Estimate the share of the child as $H/W$ and the grandchild within it as $w_i/H$. Multiply them. The product equals $w_i/W$ exactly, which is also the direct, unnested reference. Te-ARA units on the parent are twice the resulting shares.

| Rule | Widths | Input and expectation |
|---|---|---|
| Equal | 1 | Quarter reference from turn count |
| Markers | $d_i$ | Primary ARA cut. I expect a good recovery under a simple end pull and loss of accuracy with intermediate holds. This is also the equal-force estimate for ideal springs in series. |
| Equal stiffness | $d_i^2$ | Same marks, ideal equal-stiffness springs. I expect it to help on uniform wire under holds. |
| Two pulls | $d_i^2/b_i$ | A proposed second reading. Use the light-pull response to estimate each section's relative compliance. I expect smaller errors than markers in both held groups. This rule uses an elastic energy assumption. |
| Known wire | $s_i^4 d_i^2$ | A mechanical comparison using diameter factors $s_i$. I expect competitive accuracy. |

The two-pull and known-wire rules use [elastic energy for a linear spring](https://openstax.org/books/university-physics-volume-1/pages/8-key-equations). The latter uses the [approximate helical spring stiffness](https://istam.iitkgp.ac.in/resources/2014/proceedings/59-istam-sm-fp-166.pdf#page=2) for otherwise equal sections. A single overall force cancels on normalisation. The detailed 3D model can depart from the four independent spring approximation.

## Scoring

Primary resolution 96 elements per turn. Score the mean absolute error in percentage points over four grandchild shares per case, averaged equally over cases within each group. Report worst absolute error for a single share and counts of cases with all errors at most 2 points. For each group require a mean at most 1 point and improvement over equal shares. To call a rule reliable across the three groups it must meet both conditions in each. For two pulls additionally require improvement over markers in both held groups. The 1 and 2 point cutoffs are working precision targets chosen by Terra, smaller than the roughly 5 point changes in T481B. These are structured examples with mirror pairs, not independent trials for statistical significance.

At equal 25 µm marks I predict opposite leading pairs on E and C, with the thicker sections holding more in each. For any matched shapes, half the range in true share across wires sets a worst-case error floor for every predictor using only those marks. Record the largest floor.

Check 48 and 192 elements per turn against 96. Require changes of less than 0.1 percentage point per true section share and 0.1 point per group mean error. Check elastic work against the sum of element energies within 0.00001 relative error. Repeat the marker and two-pull readings with each individual axial displacement rounded to the nearest 0.1 and 1 µm. These sensitivity checks cannot replace the primary result. No fitting or revising the rules after opening the targets.
