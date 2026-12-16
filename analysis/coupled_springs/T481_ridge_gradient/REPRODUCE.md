# Reproducing T481

Start in this folder with the neighbouring [T479 mechanics](../T479_coil_grandchild/mechanics.py) and [T480 results](../T480_spring_ridge/results/) present. The archived run used Python 3.14.2, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.10.9. Use ordinary Python with assertions enabled. The computational scripts request one OpenBLAS and OpenMP thread.

## Check the archive in place

```sh
python audit.py results
```

This reads the local forecast manifest, recomputes scores and checks the saved diagnostics against [audit.json](results/audit.json). SHA256SUMS.txt uses paths from this directory. Hashes refer to bytes as saved, so a change of line endings matters. They provide an integrity check, with no external timestamp.

## Repeat with a new output directory

```sh
python predict.py rerun
python release.py rerun 96 48
python scores.py rerun
python offcentre.py rerun
python audit.py rerun
python figures.py rerun
```

The first command creates a directory that must be new. It saves the prepared 3D distributions, all predictions and the forecast manifest. The release script checks the hashes before simulating those 3D releases. Scoring writes results.json and flat tables using the rules in [the local plan](T481_PROTOCOL_v1.md). The final three steps add exploratory checks, validation and the static figures. Compare numeric outcomes within tolerance on other machines. The script hashes are for the archived implementation.

## What was calculated

- [Initial conditions and motion](model.py) use a linear small-displacement elastic wire with no dissipation. Helix radius 20 mm, wire radius 1 mm, Young’s modulus 200 GPa, Poisson ratio 0.30 and density 7,800 kg/m³. One end is fixed. The other moves only along the axis. End mass is a fraction of the wire’s mass. Turn 1 starts at the sliding end.
- The starting displacement in each mass-normalised mode equals its static unit tip-force response times exp[−(sω/ωref)²/2], with a common factor restoring the 0.10 mm pull. Here ωref = 1/√(C m), with C the computed axial static compliance and m the attached mass plus one third of wire mass. Initial velocities vanish. Each modal displacement then evolves by cos(ωt). A change in s is a particular family of initial shapes, with no change in the equations during release.
- The whole coordinate falls from 2 to its first elastic trough. Each turn’s strain energy comes from its own beam elements, including cross terms between modes. The loss rate is the negative derivative of that energy. At join j the required root is a positive-to-negative change of the rate difference between turns j and j+1. Both rates must exceed 10⁻⁷ U(0)ωref. Choose the largest common positive rate and save the first qualifying event as well. The target uses the complete trace. A forecast supplies its expected x before release, without an advance forecast of the clock time.
- The [prediction code](predict.py) uses the initial energies, a uniform front, T480 interpolation and a chain with the same load fraction and dimensionless preparation. The historical comparator averages the two earlier pitches per load, interpolates in load and then in s. Pitch 11 and 19 mm lie outside the historical 12 and 18 mm. The comparator ignores pitch after averaging. The chain has unit total static compliance and wire mass, 32 elements per turn and a 64-element sensitivity check.
- The [release code](release.py) measures all nine levels from x = 1.4 to 0.6 on the same falling branch. Balance = 2 min(r₁,r₂)/(r₁+r₂) when both are active and 0 otherwise. Local storage estimate = 2(U₁+U₂)/(U₁₀+U₂₀). Calibrated estimate = 2(U₁+U₂+F₀)/U(0), with F₀ the starting energy of the turns beyond the observed pair towards the clamp. The true x only selects evaluation instants.
- [Scores](scores.py) use forecast minus observed for signed errors. The residual in joins96.csv is observed minus predicted. In profiles.csv, pair_estimate and calibrated_estimate columns report absolute errors, while in levels96.csv they are the estimates themselves. Empty event fields mean no qualifying crossing. Runs of a particular spring are related measurements. The 200 traces are 40 settings × 5 preparations, drawn from one computational model.
- [After scoring](offcentre.py), we also compared release strength and balance on the same nine offsets centred on either 1 or the predicted x. We measured the nonnegative part of the smaller release rate and the signed sum. We checked time errors against half of the measured time to the first elastic trough. These analyses did not change the forecast, eligibility rules or planned scores.

## Numerical checks

| Check | Observed |
|---|---:|
| Archive replay at 96 elements per turn, eight exchanges | Max x difference 1.53 × 10⁻⁸ or less |
| Worst fractional energy accounting error across both resolutions | 7.59 × 10⁻⁹ or less |
| Coverage at 48 and 96 elements per turn | Same 1,340 of 1,400 exchanges |
| Largest x change at any join, 48 to 96 | 0.000724 |
| Largest central x change | 0.0001341 |
| Largest central Δ change | 0.000198 |
| Largest chain x change, 32 to 64 | 0.000442 |
| Largest central x difference from linear interpolation of five saved sample traces | 0.00000122 |

The primary calculation used 128 modes and 8,192 time intervals. The coarse check used 96 modes and 4,096 intervals. No central result met the planned trigger for 192 elements. Of 200 central events, 38 had more than one eligible crossing. The strongest was the first in all 200. All 1,800 evaluation levels were reached. Both rates were active in 1,775 samples. The code reconstructs the residual from the two measured energy differences to within 10⁻⁷.

A consistent numerical solution can still differ from a physical spring. Losses, play in the guides, nonlinearities, contact and different ways of preparing the spring could change the outcome. This test addresses the measurement proposed in the [report](README.md). It leaves open whether the same rule transfers to another class of systems.
