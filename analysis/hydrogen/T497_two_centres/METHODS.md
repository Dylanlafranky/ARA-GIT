# T497 methods and checks

19 December 2026 · [Interpretation](README.md) · [Pre-run plan for the electronic comparison](PLAN.md)

Run in this directory with Python 3.10+, NumPy and SciPy. Tested with Python 3.14, NumPy 2.4.6 and SciPy 1.17.1. These commands regenerate the numerical outputs locally using the included [reference rows](benchmarks.csv). Keep assertions enabled.

~~~console
python -B -W error run.py
python -B -W error vibration.py
python -B -W error asymmetry.py
python -B -W error isotope.py
~~~

## Two fixed protons

In atomic units take $c=R/2$, $\xi=(r_L+r_R)/R$, $\eta=(r_L-r_R)/R$. The electron's axial position is $z=c\xi\eta$, its squared transverse radius is $c^2(\xi^2-1)(1-\eta^2)$, and its distance to the nearer proton is $c(\xi-|\eta|)$. Integrate with volume element $c^3(\xi^2-\eta^2)d\xi\,d\eta\,d\phi$. The RMS distance to the nearer proton uses both sides of the distribution. It does not follow the trajectory of an electron labelled as belonging to one proton.

[Molecule solver](molecule.py) solves for the lowest axial state of each parity with the Hamiltonian $-\nabla^2/2-1/r_L-1/r_R$. Use a product basis of Laguerre polynomials times $\exp(-t/2)$ with $t=sR(\xi-1)$ and normalized Legendre polynomials of the chosen parity in $\eta$. In the weak form the overlap weight is $\xi^2-\eta^2$, the attraction weight is $-2\xi/c$, and the gradient terms have weights $(\xi^2-1)/(2c^2)$ and $(1-\eta^2)/(2c^2)$. Gauss quadrature and a symmetric generalized eigenvalue solve give the normalized vectors. Add $1/R$ once for the proton repulsion. This is the clamped electronic problem in [Turbiner and Olivares-Pilón](https://arxiv.org/pdf/1103.4989).

If the electronic eigenvalues are $\epsilon_g,\epsilon_u$, let $U=\epsilon_g+1/R$ and $\Delta=\epsilon_u-\epsilon_g$. The fixed-nuclei removal cost is $-\epsilon_g$ because the two bare protons still repel. The dissociation margin is $-1/2-U$ with the infinite-mass H threshold of this model. These use different reference states. The nuclear binding calculation below includes vibration and uses the same model threshold.

For the total kinetic and potential energies at fixed R, scaling all coordinates in the variational problem gives $2T+V=-R\,dU/dR$. Thus $4T/(2T+|V|)=1$ at a stationary point for negative V. This uses the July [virial weighting](../../../ARA_PHYSICAL_LAWS_CROSSWALK.md#L385) with the nuclear term included. [The energy minimizer and virial zero](landmarks.csv) agree to $1.6\times 10^{-6}$ Bohr radii. The independent interpolated curve gives 1.99719332. The extra digits are useful for numerical checks only.

## Which handover was measured?

Normalize real $g,u$ and select $u>0$ on the positive side. For the coherent wave $\sqrt{1-p}\,g+\sqrt{p}\,e^{-i\theta}u$ with $\theta=\Delta t/\hbar$, the probability on the right is

$$
P_+=\tfrac12+2\sqrt{p(1-p)}\,S\cos\theta,\qquad S=\int_{z>0}gu\,d^3r .
$$

For equal amplitudes the full swing is $2S$, the time to the opposite extreme is $\pi\hbar/\Delta$ and the peak net probability per unit time crossing the middle is $S\Delta/\hbar$. Rates can exceed one per femtosecond when the oscillation is much faster than a femtosecond. This is a derivative, not a probability. The [continuity equation](https://farside.ph.utexas.edu/teaching/qm/lectures/node34.html) gives an independent surface calculation at $z=0$ by integrating $g\,\partial_z u/2$ in atomic units. The overlap integral above a displaced plane decreases for positive z because $gu$ has one sign on that side. Reflection gives the same magnitude on the other side. The numerical check used 21 planes between the protons for each separation. Direction is fixed by phase. The ground state alone has no such oscillation.

### Reference and convergence checks

[Run](run.py) · [Checks](checks.csv) · [Computed values](separations.csv)

- [Tsogbayar and Banzragch, Table I](https://arxiv.org/pdf/1007.4354#page=4) supplies 14 $\sigma_g\to\sigma_u$ gaps and oscillator strengths. We use the higher precision strength column and $f=2\Delta|\langle g|z|u\rangle|^2/3$. Worst relative differences are $7.72\times10^{-9}$ and $6.84\times10^{-9}$ respectively. [Turbiner and Olivares-Pilón, Table I](https://arxiv.org/pdf/1103.4989#page=14) supplies independent total energies at 1, 2, 6 and 10 in Rydbergs. Divide by two for Hartree. Maximum absolute discrepancy is below $8\times10^{-11}$ Hartree. These check implementation against theory.
- Changing the basis from 12 radial × 9 angular functions at $s=1.25$ to 18 × 13 at $s=1.15$ changed the peak rates by less than $6\times10^{-8}$ relative and RMS midpoint distance by less than $1.3\times10^{-6}$ relative. The two midplane rate calculations differed by less than $4\times10^{-10}$ relative. The worst residual against a symmetric finite-difference derivative in the virial identity was $1.15\times10^{-7}$ Hartree or less.
- The time checks explicitly integrate a complex state for equal and 90/10 populations, plus an incoherent mixture, at nine phase points. See [phase data](phases.csv) and [displaced planes](planes.csv). These are closed, two-state comparisons. At large R a fixed-proton description may break down over the electronic beat time.

## Follow-up with moving nuclei

[Vibration code](vibration.py) · [Potential](potential.csv) · [Grid checks](vibration_convergence.csv) · [Observed interval comparison](vibration_comparison.csv)

After the fixed-proton scan, the question was whether an independent molecular measurement supports the calculated potential. For zero rotation solve the reduced nuclear equation

$$
[-(2\mu)^{-1}d^2/dR^2+U(R)]\chi_v=E_v\chi_v.
$$

Use the [proton mass in electron units](https://physics.nist.gov/cgi-bin/cuu/Value?mpsme%7Csearch_for=ratio) divided by two. This is a single-surface [Born–Oppenheimer model](https://physchem.no/physchem_book/chapters-17-born-oppenheimer.html). There are no nonadiabatic couplings, diagonal mass corrections, relativistic effects, radiative terms or hyperfine structure. We have not assigned the residual to a particular omitted effect.

- Compare a 12 × 8 electronic basis on a 0.04 grid with a 15 × 10 basis on a 0.02 grid. Interpolate the potential with a quintic spline from 0.4 to 7.6 Bohr radii. Solve a centered second-difference tridiagonal system with zero endpoint values. Extrapolate the leading mesh error using $(4G_{h/2}-G_h)/3$ for gaps at $h=0.001$ and $0.0005$. The two extrapolations differ by about $0.0000011$ cm⁻¹. Changing the domain to 0.48–7.0 changed the finest gap by less than $10^{-5}$ cm⁻¹. The reported offsets use the 0.0005 grid.
- Compare with [the zero-field spectroscopic result](https://pubmed.ncbi.nlm.nih.gov/38427875/) for $N=0$, $v=0$ to $v=1$ ([experimental procedure](https://arxiv.org/pdf/2401.09194)). The observed number is only used for comparison. Laboratory accuracy exceeds that of this model. The time reference is the full relative phase cycle $1/(c\tilde\nu)$.
- The vibrational current describes crossing a **threshold in proton separation**, not electronic charge crossing the midpoint. Replace $g,u$ by the two reduced nuclear functions and the spatial integral by the integral from the left boundary up to R. The current contains an extra $1/\mu$. The maximum from cumulative integration occurred within one grid cell of the first excited node. The direct derivative and integral currents at the finest resolution agreed to better than one part per million.
- [Artificial controls](asymmetry.py) use $x=R-R_e$ over $|x|\leq1.59$. Reflect the curve using $x\to-x$ or average the original and reflected potentials. This preserves the value and curvature at the minimum. The common smaller interval changes the unreflected shift by about 0.00033 percentage points. [Profiles](profiles.csv) give the energy above the minimum and peak flow across each cut divided by that curve's own largest value. [Vibrational averages](vibrational_averages.csv) use the longer original interval, averaging second moments before taking square roots. Two spacings for interpolating electronic observables agree within 0.00002 in the recorded units. The vertical removal column is a mean over fixed-separation costs. It is not a fitted molecular ionization line.

## Mass dependence of the offset

[Isotope calculation](isotope.py) · [Results](isotope.csv) · [Deuteron mass](https://physics.nist.gov/cgi-bin/cuu/Value?mdsme%7Csearch_for=ratio)

The hydrogen offset was known before this check. With positive curvature $k=U''(R_e)$ and cubic derivative $g=U'''(R_e)$, expand the potential as $U_e+kx^2/2+gx^3/6+\cdots$. Put $a=(\mu k)^{-1/4}$, $y=x/a$. In oscillator energy units, the perturbation is $\gamma y^3$ with $\gamma=ga/(6k)$. First-order oscillator perturbation theory mixes states 0, 2 and 4 into state 1 with coefficients $\gamma(3/(2\sqrt{2}),-3,-1/\sqrt{3})$. At zero the correction divided by the unperturbed slope is $2\gamma$. The node therefore shifts by

$$
\delta R \simeq -2\gamma a = -\frac{g}{3k^{3/2}\sqrt{\mu}} .
$$

The local derivatives predict a positive shift because the calculated third derivative is negative. A second estimate scales the known hydrogen shift by $\sqrt{\mu_H/\mu_D}$ without recomputing the electronic potential. Comparison uses the same nuclear solver with the deuteron reduced mass. This tests the approximation between two calculated systems. A correspondence between a first excited node and a maximum in cumulative transfer already follows from the signs of the two wavefunctions. Neither comparison identifies a new mechanism beyond the specified Hamiltonian.
