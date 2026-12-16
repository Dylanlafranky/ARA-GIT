# T479 reproducibility notes

[Findings](README.md) · [Input plan](T479_PROTOCOL_v1.md) · [T479B](T479B_PROTOCOL_v1.md) · [T479C](T479C_PROTOCOL_v1.md)

Use Python with NumPy, SciPy and Matplotlib. The recorded runs used Python 3.14.2, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.10.9. Run from this directory. Use a new directory name to keep the original outputs. The scripts use local files only.

```powershell
python predict.py rerun
python simulate.py rerun 24 48 96
python simulate.py rerun 192 --cases N02P20M000 N03P20M015 N04P10M015 N05P10M100 N05P20M000 N06P10M015
python predict_power.py rerun
python power.py rerun 48 96
python widths.py rerun predict
python widths.py rerun 48 96
python score.py rerun
python edge.py rerun
python audit.py rerun
python figure.py rerun
```

The three forecast manifests record local SHA-256 values. They provide integrity checks, without external timestamps. The second and third questions arose after reviewing the preceding data. T479's primary outputs always use the same 96-element-per-turn calculation across all cases. Finer checks diagnose sensitivity without replacing individual scores.

## Model and measurements

This is an original, small-displacement finite element implementation. Published studies provide background for the modelling choices. [Sawanobori and Fukushima](https://www.jstage.jst.go.jp/article/jsme1958/26/221/26_221_2002/_article) examined free vibration, pitch and turn count. [Renno and Mace](https://www.sciencedirect.com/science/article/abs/pii/S0022460X12001071) describe modelling a helix using straight or curved beam elements and the importance of ends. Those papers provide context for the helix model. The ARA landmarks and the simulation outputs here belong to this project.

- [mechanics.py](mechanics.py) assembles local axial stretch, twist and bending of circular Euler–Bernoulli elements in global coordinates. If h is the chord length and the two end slopes in one bending plane are b₁ and b₂, the energy terms in that plane are EI(b₂−b₁)²/(2h) and 6EI(Δu/h−(b₁+b₂)/2)²/h. Torsion and stretch have stiffnesses GJ/h and EA/h. The wire has lumped translational and rotary inertia. End rotations are fixed.
- The frequency solver handles Kφ = ω²Mφ with mass-normalised modes. Each starts from rest at its specified deflection and evolves as cos(ωt). Axial compliance sets a reference clock for filtering and sampling. Release is a smooth imposed preparation, with no forces applied after time zero apart from the guide and clamp constraints. Low-mode counts of 64, 96, 128 and 160 correspond to 24, 48, 96 and 192 elements per turn. Negligible modal amplitudes below 10⁻¹³ of the largest energy amplitude are omitted. The mesh comparison also changes mode count and sampling.
- [observe.py](observe.py) locates crossings using samples and a refined root. Each local fraction refers to that region's initial elastic energy. The time coordinate in the solver is ωref t. All saved event times are in milliseconds. An empty CSV field means the event was absent during this release. The axial span is the signed change from its resting value. A downward 1% crossing has local x = 0.02.
- [power.py](power.py) reconstructs nodal rotations from rotations along each chord and the fixed end. At the cut it computes the action from the internal elastic end force and torque of the tip-side element plus its assigned inertia. The scalar product with translational and angular velocity is the signed power into the moving-end portion. [widths.py](widths.py) integrates actual per-element energies on both sides over equal material lengths. A peak determined from the full release is a retrospective landmark.
- [score.py](score.py) collects the comparisons. [audit.py](audit.py) recomputes guided static compliance directly using forces and moments along the polygonal wire. It integrates the squared moment at two Gauss points per straight chord and eliminates the constrained end coordinates. It also recovers the unloading events by linear interpolation from saved joules. The checks are by the same investigator and do not constitute an independent experimental replication.

## Checks

[All case summaries](results/mesh96/cases.csv) · [Detailed events](results/mesh96/halves.csv) · [Summary and convergence](results/summary.json) · [Audit](results/audit.json) · [Boundary checks](results/edge192.json)

- The 24-to-48 comparison changed one designated 1% event from absent to observed. For N03P20M015 the spring readings at 48, 96 and 192 elements per turn were 0.23460, 0.23712 and 0.23769. For all 42 primary cases, 48 and 96 agreed on presence and the largest change was 0.002513. Supplementary checks include the shifted observation and smoother release.
- Release-rate swaps can be more sensitive. For N02P20M000 the first eligible crossing moved from 0.370 at 48 elements to 1.793 at 96 and 1.794 at 192. Two designated swaps differed by more than 0.005 at 48 versus 96. Both settled within 0.0013 at the next refinement. At the upper band edge N03P20M000 had a swap at 0.849994, 0.850243 and 0.850305 across those levels. It falls narrowly outside. At the lower edge the power peak in N04P15M000 was 0.648998 with 192 elements. Rounding to two decimals before scoring would be misleading.
- The largest A-stage elastic plus kinetic energy discrepancy was 1.35 × 10⁻⁸ of initial energy. Negating the displacement reversed axial signs without changing energy histories in the primary mirror check. The isolated single-mode check reproduces x = 0.02 at the specified 1% time within 4 × 10⁻¹⁸. Static compliance agrees to 5.76 × 10⁻⁸ relative. All 33 events reappear in [257 snapshots per primary case](results/mesh48/release.csv), with maximum whole-coordinate difference 0.000305 from the 48-element roots.
- In the [power study](results/power96.csv) the 48-to-96 change in peak position was at most 0.000290. The two power calculations agreed to 1.49 × 10⁻⁸ in units of U(0) ωref at 96 elements. In the [span study](results/widths96.csv), the largest ratio change with refinement was 0.00103. These checks concern the numerical calculations only.

## File guide

| File | Contents |
|---|---|
| [forecasts.csv](results/forecasts.csv) | Material locations and five predictions determined before solving |
| [primary.csv](results/primary.csv) | One designated region per spring, including missing events |
| [halves.csv](results/mesh96/halves.csv) | All original and shifted regions under both preparations. Two halves in one turn share a release-rate swap, which is scored once for the designated turn |
| [release.csv](results/mesh48/release.csv) | One row per saved time per primary spring, with energy in joules, release rate in watts and signed axial span change in metres for each half. The six accompanying NPZ files include rest coordinates and displacement vectors in metres |
| [power forecasts](results/power_forecasts.csv) and [power paths](results/power_paths.csv) | T479B plans and 257 snapshots per spring. In the paths, first and second are doubled fractions. Divide by 2 for retained fractions |
| [width forecasts](results/width_forecasts.csv) and [pairs.csv](results/pairs.csv) | T479C plan and 12 scored half-turn comparisons. The first_fraction and second_fraction columns here are ordinary fractions |
| [SHA256SUMS.txt](results/SHA256SUMS.txt) | Original files, excluding this checksum list itself. Machine-specific binary output can differ on another platform |
