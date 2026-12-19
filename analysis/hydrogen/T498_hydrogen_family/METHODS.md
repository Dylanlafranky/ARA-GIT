# T498 · Methods and source trail

19 December 2026 · [Results](README.md) · [Initial plan](PLAN.md)

## Reproduction

Run from this directory with the neighbouring T495 and T497 folders in place. The calculation here used Python 3.14.2, NumPy 2.4.6 and SciPy 1.17.1. No downloads, randomness or fitting to experimental data are required. The scripts rewrite the local output tables. The electronic solves take the most time.

    python -B -W error atom.py
    python -B -W error electronic.py
    python -B -W error motion.py
    python -B -W error verify.py
    python -B -W error partitions.py

To regenerate the [figure](cuts.png) after the last step, run [figure.py](figure.py) with Matplotlib installed.

[atom.py](atom.py) reads [T495 state moments](../T495_internal_scale/states.csv). [electronic.py](electronic.py) uses [pair.py](pair.py), the [T497 molecular ion solver](../T497_two_centres/molecule.py) and its [landmarks](../T497_two_centres/landmarks.csv). [motion.py](motion.py) uses the prior [ion percentage](../T497_two_centres/isotope.csv). Both molecular calculations use the [59 transcribed energy points](pachucki_table_iv.csv) from [Pachucki, Table IV](https://arxiv.org/pdf/1007.0322#page=12). These are electronic theory values including nuclear repulsion. They serve as a benchmark for the Gaussian calculation and as **input** to the vibration solver. [verify.py](verify.py) checks saved outputs and writes short comparisons. [partitions.py](partitions.py) is an exploratory follow-up after the planned analysis.

Units use electron masses, Bohr radii and Hartree energies unless labelled. See [CODATA constants](https://physics.nist.gov/cuu/Constants/) and the [2022 adjustment, Table XI](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf). Numerical tolerances are checks on implementation. They do not bound the error of a physical model.

## H and D with a moving nucleus

For an isolated point nucleus of mass $M$ and unit charge, use $\mu=M/(1+M)$. The two-body Coulomb problem separates into centre-of-mass and relative motion. For fixed-nucleus mean distance $s$ and kinetic energy $K_0$ in a given orbital,

$$
\langle r\rangle=s/\mu,\quad \langle r_e^{\rm CM}\rangle=\mu\langle r\rangle=s,\quad
\langle r_N^{\rm CM}\rangle=\langle r\rangle/(1+M).
$$

In the centre-of-mass frame $K=\mu K_0$, $K_e=\mu K$, $K_N=K/(1+M)$ because both momenta have the same magnitude. The two kinetic shares add to one. The nuclear coordinate is $2K_N/K$. The virial reading is $4K/(2K+|V|)$, with $V$ the total mean Coulomb potential. The ionization progress column is $2(1-1/n^2)$ relative to ground and continuum. It does not resolve angular states.

The isotope shift uses the difference of $3\mu E_h/(8h)$ for D and H. Compare with datum A5, 670994334.606(15) kHz. Fine structure, nuclear size, radiative effects and recoil beyond reduced mass are outside this model. [State table](atom.csv) · [Shift](isotope_shift.csv)

## H⁻ and H₂ with fixed nuclei

Solve the spin-singlet electronic ground state, with each nucleus carrying one unit of charge. The symbol R = 0 in the data denotes **one proton**, never two coincident nuclei. For H₂ the centres are at $z=\pm R/2$. Use

$$
H=-\tfrac12\sum_i\nabla_i^2-\sum_{i,A}1/r_{iA}+\lambda/r_{12}+V_{NN},
$$

where $V_{NN}=1/R$ for H₂ and zero for H⁻. Use $\lambda=1$ for the interacting calculation and re-solve with $\lambda=0$ for the artificial comparison. The electron repulsion column always reports the matrix expectation of $1/r_{12}$ before multiplying by $\lambda$.

Use normalized Gaussians $\exp[-a|q_1|^2-b|q_2|^2-c|q_1-q_2|^2]$ with $q_i$ measured from each basis centre. Project onto exchange symmetry and even molecular inversion. For Gaussian exponent matrices $P,Q$ in the electron indices, the normalized product density has covariance $\tfrac12(P+Q)^{-1}$ along each Cartesian component. With axial centre difference $d$ and $D=(P^{-1}+Q^{-1})^{-1}$, the kinetic matrix element divided by overlap is $3\,\mathrm{tr}(D)-2|Dd|^2$. Each Coulomb integral uses $\mathrm{erf}(|d'|/\sqrt{2v})/|d'|$ for the relevant Gaussian separation mean $d'$ and variance $v$, evaluated by its limit at zero. Drop normalized overlap eigenvalues at or below $10^{-10}$, then diagonalize in the remaining orthonormal space.

**Development changes.** An initial H⁻ basis lacked enough diffuse functions and missed the RMS radius by roughly 4%. I extended the exponent range after seeing this. A one-sided symmetry projection initially gave the wrong single-electron right-side probability. I restored the reflected contribution for this observable. The final centred one-electron result is fixed by symmetry. Treat the H⁻ accuracy as a numerical convergence exercise with known benchmarks. The octave comparison and displaced planes were added after seeing results.

- H⁻ used 115, 203 and 321 functions. Compare energy, distances and repulsion to the infinite-mass column of [Table IV](https://arxiv.org/pdf/1807.01839#page=27). Refer detachment to $-0.5$ Hartree and compare the lab result separately with [Lykke et al. via NIST](https://webbook.nist.gov/cgi/cbook.cgi?ID=C12385136&Mask=20). [Checks](hydride_check.csv) · [Rulers](atomic_rulers.csv)
- H₂ used 346 and 582 functions. Over six planned geometries and the two equilibrium comparisons the largest absolute energy discrepancy against the benchmark curve was below 0.000069 Hartree. The relative error in the energy below H + H reached 1.56% at R = 6. The largest relative RMS change between basis sizes was below 0.015%. The largest change in the midplane split probability was below 0.004 percentage points. The medium-basis minimum is 1.401048 versus 1.401083 from the interpolated benchmark. The ion comparison uses T497's full virial crossing within 0.000002 of its energy minimum. [Minima](equilibrium.csv) · [Comparisons](contrasts.csv)
- For H₂, the energy below H + H is $-1-U_{H_2}(R)$ and the vertical electron removal is $U_{H_2^+}(R)-U_{H_2}(R)$. For H₂⁺, use $-1/2-U_{H_2^+}(R)$ and $1/R-U_{H_2^+}(R)$. All use the same zero and the initial nuclear geometry. The energy-cycle assertion is an accounting check. Away from a minimum, a bond margin is the remaining energy below dissociation at that geometry. [Fixed-distance data](fixed_distance.csv)

## Electron counts

Integrate each Gaussian product over opposite signs along the bond or a perpendicular direction. For zero-mean normals the probability is $1/2-\arcsin(\rho)/\pi$. For shifted means integrate the derivative of the bivariate normal probability in correlation angle by 16-point Gauss–Legendre quadrature. Compare with 32 points at R = 1.4 and 6 for the medium basis. Seven separate test distributions compare against direct numerical conditioning on the first variable. With $\lambda=0$ the exact ground state is the product of two equal one-electron orbitals. The numerical midplane split differed from 50% by less than 0.023 percentage points. RMS differed from T497 by less than 0.076%. [All computations](two_electron_states.csv)

The displaced-plane check repeats the medium basis with both interaction choices. For H⁻ the planes are at 0, 0.5 and 1.0 Bohr radii. For H₂ they are at $0,R/4,R/2$ from the midpoint. Integrate the two same-side probabilities directly in correlation with 32 quadrature points and the split probability in angle. Average the two inversions for sharp cuts that break molecular symmetry. Check normalization and the independently integrated marginal. The H⁻ medium basis is less accurate than the largest basis. See [counts](partitions.csv) and the [derivation](README.md#the-displaced-cut).

[Real-space electron counts, equation 38 and Table 1](https://pubs.rsc.org/en/content/articlehtml/2023/cp/d2cp05540f) give 58.33% at equilibrium for a sharp QTAIM partition in a different electronic model, about 0.84 percentage points above our large-basis 57.49%. Their 57.49% for a fuzzy Becke partition uses different weights. Matching the rounded number there would be misleading. Neither comparison is a measured coincidence frequency.

## Nuclear motion

Interpolate the 59 published points on $0.4\le R\le6$ with a fifth-degree spline. Solve the one-surface, zero-rotation Born–Oppenheimer equation

$$
[-(2\mu)^{-1}d^2/dR^2+U(R)]\chi_v=E_v\chi_v
$$

with nuclear reduced mass $\mu$, zero endpoint values and centred second differences. Compare meshes of 0.002, 0.001 and 0.0005, spline degrees 3, 5 and 7, and a restricted interval 0.5–5. The reported gap extrapolates the finest two via $(4G_{h/2}-G_h)/3$. The reported node uses the finest grid. Varying the endpoints changed the finest gap by less than 0.000004 cm⁻¹. Spline choice matters more. [Grid tests](motion_checks.csv) · [Results](motion.csv)

For an equal coherent superposition the amplitude of the current across a separation threshold is proportional to $|\int^R \chi_0\chi_1\,dR'|$. Orthogonality and the single sign change put its maximum at the first excited node. The direct derivative current and integral agree within 0.000003 fractionally on the finest quintic runs. A stationary vibration alone has no such net flow. Reuse the [T497 first-order estimate](../T497_two_centres/METHODS.md#mass-dependence-of-the-offset) $\delta R\simeq-U'''(R_e)/(3[U''(R_e)]^{3/2}\sqrt{\mu})$. Divide by $R_e$ to compare fractional offsets. The estimate and solved offset share the same potential.

I added a [model-by-model interval comparison](interval_audit_cm.csv) using [Dickenson et al., Table II](https://arxiv.org/pdf/1304.6390#page=4). Our three Born–Oppenheimer intervals are within 0.001 cm⁻¹ of their corresponding Born–Oppenheimer calculations. Their separate adiabatic and nonadiabatic corrections account for most of the discrepancy with experiment. I did not add those published corrections to our predictions. Neither the electronic correlation nor the node position is directly tested by the spectral interval.
