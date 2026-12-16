# How to reproduce T480

[Results](README.md) · [Main plan](T480_PROTOCOL_v1.md) · [Scale plan](T480D_SCALE_PLAN.md)

Use the [T479 environment](../T479_coil_grandchild/REPRODUCE.md) from this directory. The recorded versions were Python 3.14.2, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.10.9. The unchanged T479 mechanical and event modules must remain in the sibling folder. No internet access or private data is required. Use a fresh output name.

```powershell
python plan.py rerun
python measure.py rerun 48 96
python convergence.py rerun 48 96
python measure.py rerun 192 --cases N06P12M005 N08P12M005 N08P18M005 N08P18M050
python convergence.py rerun 96 192
python limit_check.py rerun
python score.py rerun full
python scale.py rerun plan
python scale.py rerun 48 96
python score.py rerun follow
python scale.py rerun 192 --settings N11P13 N11P17
python -c "from score import sensitivity, Path; print(sensitivity(Path('rerun'),96,192))"
python audit.py rerun
python figures.py rerun
```

The [main manifest](results/plan.json) and [scale manifest](results/scale_manifest.json) give local hashes. There was no third-party timestamp. The [first 280 locations](results/predictions.csv) were written before the new trajectories were calculated. [The 64 input sets for the follow-up](results/scale_plan.csv) were written after inspecting the first study and before observing the follow-up. A future rerun may expose additional mesh-sensitive rows. Inspect the printed checks before interpreting them.

## How the clock and balance were calculated

- [measure.py](measure.py) uses T479's 3D helical beam modes and eigenfrequencies. Effective time is in units of τ = √(C m_wire)/N. C is the compliance of the guided spring tip with rotations constrained. It is calculated by a static solve, independently of motion. The 0.10 mm amplitude is the initial displacement of the moving end.
- Each turn's mean axial velocity integrates signed nodal velocities with trapezoidal weights, including half of each boundary node. The maximum uses its absolute value. The end of the observation window is the first trough of the whole's elastic energy. A greatest speed at the final sample provides no interior maximum for the test.
- Axial end forces use the elastic element action plus the inertia associated with that side of the boundary node. Their sum is checked throughout the release against mass times the turn's mean acceleration. Fields L, R and net are divided by the reference force F₀. The active balance condition also requires opposite signs and individual magnitudes > 0.01 F₀.
- Stored-energy rates use analytic time derivatives of the modal amplitudes. Crossings are refined by a bracketed root solve. A release-rate exchange measures two regions changing their own elastic storage. Power across a specific cross-section is a separate quantity. No target spring value selects a rate crossing.
- The speed alert sees the current and preceding samples. It has no access to the later maximum. The known first trough only closes scoring. The full-record maximum, strongest crossing and half elapsed duration are offline measurements. The scale follow-up passes the exact fractional mass to the eigenproblem and sets the smoothing factor separately using the equations in the scale plan.

## File guide

| File | Content |
|---|---|
| [calibration.csv](results/calibration.csv) | Seven original pairs, excluded from scores |
| [primary.csv](results/primary.csv) and [smooth.csv](results/smooth.csv) | 280 adjacent pairs under each preparation. V is the speed crest, H the 1% threshold and B the strongest rate exchange. Event times are in τ unless labelled ms. Blank means unobserved |
| [primary_centres.csv](results/primary_centres.csv) and [smooth_centres.csv](results/smooth_centres.csv) | 40 midpoint joins under each preparation. The columns ending in _ms use milliseconds |
| [centre_paths.csv](results/centre_paths.csv) | 513 samples per original-preparation eight-turn configuration, including the source. Signed rates are in µW. The first-half fraction is ordinary retained energy, without doubling |
| [summary.json](results/summary.json) | Group scores and timing comparisons. The 5% group appears under both replication and end5. These are the same observations. For uncentred values, mae in a generic statistics block is the mean absolute value. Use x_errors for deviations from the ridge |
| [scale_pairs.csv](results/scale_pairs.csv) and [scale_summary.json](results/scale_summary.json) | Four preparations per geometry. Every time field except tau_ms and delay_ms uses τ. The central indicator is only defined as 1 for a true midpoint join in an even-turn spring. No odd-turn central score enters the summary |
| [audit.json](results/audit.json) | Separate scoring checks, eight-turn sample checks, energy and force residuals |

## Numerical sensitivity

All main tables use 96 elements per turn, 128 low modes and 8,192 sampling intervals per first release. We used 48/96/4,096 for the lower resolution. Selected checks use 192/160/16,384 and one additional smooth-case check at 256/128/16,384. The [first comparison](results/comparison48_96.csv) and [second comparison](results/comparison96_192.csv) retain the differences. Raw measurements and environment metadata are alongside them.

- One speed alert in N06P12M005 switched from late at 48 to timely at 96 and stayed timely at 192. The main timing and central ridge classifications were unchanged between 48 and 96.
- In the smoother N08P18M050 case, pair 3 gave a gap of +0.100365 τ at 48 elements, +0.100069 at 96, +0.099994 at 192 and [about +0.099983](results/boundary256.json) at 256. The uniform 96 table gives 13/280 smooth timing hits. Substituting the refined decision would give 14/280. Neither affects a conclusion.
- In the scale follow-up, two pair classifications changed from 48 to 96. In N11P13 M, coil 1 was just outside the tolerance. In N11P17 W, coil 2's largest speed peak moved to a different local maximum. Both 96 decisions persisted at 192. The choice of global maximum can be sensitive when several peaks have similar heights.
- [audit.py](audit.py) separately interpolated archived samples for nine eight-turn paths. The largest discrepancy in whole x at the selected exchange was below 0.000005. At 96 elements the worst whole-energy discrepancy was below 9 × 10⁻⁹ relative to starting energy. The axial momentum discrepancy was below 2.5 × 10⁻⁸ in units of F₀. The selected refinements remained within 10⁻⁵. These are same-model numerical checks.
