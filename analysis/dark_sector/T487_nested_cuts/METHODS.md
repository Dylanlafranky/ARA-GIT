# T487 · Methods and reproduction

[Results](README.md) · [Original plan](PLAN.md) · [April replay](REPLAY.md) · [Galaxy record](GALAXIES.md)

## Run locally

The source record is the working copy of ARA-GIT at 14baa9e with the individual historical file hashes in [the index](replay/index.csv). The [environment record](results/environment.csv) gives the Python, NumPy and SciPy versions plus the plan hash. Matplotlib 3.10.9 made the figures. The scripts run from this directory with a Python environment containing NumPy, SciPy and Matplotlib. The calculations use no random fitting. The verification sample has a fixed seed.

~~~powershell
python -X utf8 -B inputs.py --fetch
python -X utf8 -B verify.py
python -X utf8 -B replay.py repeat_raw
python -X utf8 -B run.py repeat_results
python -X utf8 -B rates.py repeat_results
python -X utf8 -B figures.py repeat_results
python -X utf8 -B verify.py repeat_results
~~~

The first line downloads missing public files to this directory and checks their SHA-256 digests. Omit the flag for a local-only check. Large archives stay in the ignored downloads directory. The second line checks the supplied record. The three main calculations write to new locations. Use fresh names on subsequent runs. The figure script can regenerate its two images. No command alters an archived program. Reproduction uses the checked-in original logs for the before-and-after diff, with runtime lines removed. The replay executes the original programs as local code in a temporary working directory. Review any changed programs before re-executing.

[Input reader and digests](inputs.py) · [Source URLs](sources.json) · [Replay runner](replay.py) · [Nested model](nested.py) · [Historical corrections](audit.py) · [Distances](distances.py) · [Parameter samples](posterior.py) · [Rates](rates.py) · [Checks](verify.py)

## Definitions

The [physical laws crosswalk](../../../ARA_PHYSICAL_LAWS_CROSSWALK.md#L864) separates the established expansion law from the proposed extension. In a flat matter plus cosmological constant background at late times, the acceleration source in GR is proportional to minus the sum of density and three times pressure in units with c = 1. Nonrelativistic matter has negligible pressure and vacuum has pressure −V. Thus the opposing magnitudes are B + D and 2V. See the [PDG review](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-dark-energy.pdf). Assigning Connection and Scale to this opposition is an ARA interpretation.

Write r = D₀/B₀, s = V₀/D₀, g = (1 + z)³, B = B₀g, D = D₀g and V = V₀. Here B, D and V use today's critical density as a common unit. Fractions at any epoch require dividing by their sum. Time evolution here assumes separately conserved matter with zero pressure and a constant vacuum. We omit radiation and a separate neutrino evolution in the three-component model. No transfer, viscosity or local dark energy clustering is being inferred.

$$
x_D=\frac{2r}{1+r},\qquad
x_P=\frac{4V}{2V+B+D}=\frac{2x_Ds}{x_Ds+g}.
$$

The child is a split of contributions to one side of the parent. Its two terms have the same sign in the acceleration equation. A child reading of 1 describes equal shares of slowing. On the parent, 1 has an independent dynamical meaning because the signs oppose each other. The parent does not determine the child.

The inverse at any one epoch returns the density shares

$$
(\Omega_B,\Omega_D,\Omega_V)=
\frac{1}{4-x_P}
\left((2-x_D)(2-x_P),\,x_D(2-x_P),\,x_P\right).
$$

Densities are nonnegative across the closed 0–2 range. If x_P = 2, no matter remains and its split cannot be inferred. If both matter components vanish, the forward child reading is undefined. If all three vanish there is no parent. Absolute physical densities need an external scale.

The positive acceleration weights on Te-ARA are

$$
\left((2-x_D)(2-x_P)/2,\,x_D(2-x_P)/2,\,x_P\right).
$$

They sum to 2. They reproduce the opposing unit contributions at the ridge. This accounting does not model microscopic energy exchange. The weight left for the slowing side is an observable allocation in the model. It never replaces the fixed half-rung in the April path length.

## Time and handovers

Dividing out dilution gives

$$
r=\frac{x_D}{2-x_D},\qquad
s=\frac{g x_P}{x_D(2-x_P)} .
$$

The physical vacuum-to-dark ratio at a given epoch is s/g. At z = 1 it is one eighth of its current value. The scaled expression for s is constant by construction. The statements in BL3–BL5 and the paper about a constant raw ratio would require different dynamics. A constant raw ratio together with constant D/B would keep x_P fixed and preclude any crossing within this three-component model.

For the two nearby events, with D restricted to the same component in both equations,

$$
(1+z_a)^3 = 2V_0/(B_0+D_0)=x_Ds,\qquad
(1+z_p)^3 = \varphi V_0/D_0=\varphi s.
$$

Their quotient determines the child. A simultaneous pair event and acceleration ridge requires x_D = φ, hence r = φ/(2 − φ) = φ³. This is conditional on the pair landmark and the adopted background. The fitted three-component timing ratio in [posterior.csv](results/posterior.csv) is 1.01374 [1.01224, 1.01524] for Planck with lensing and 1.01237 [1.01135, 1.01337] for P-ACT-LB. The fixed value 1.013997 lies outside the latter interval. These are re-expressions of the child test. Using total matter for one event and only cold dark matter for the other requires explicitly retaining the residual matter term.

## The rate check

This additional calculation followed the initial comparisons. It is an internal analytic consequence motivated by Dylan's scale and clock distinction. Define u = 2V₀a³/M₀ with M₀ = B₀ + D₀, and x = x_P = 2u/(1+u). Then

$$
\frac{dx}{d\ln a}=\frac{6u}{(1+u)^2}
=\frac32 x(2-x)=\frac32\left[1-(x-1)^2\right].
$$

That derivative peaks at u = 1, so x = 1. The circle with centre (1,0) and radius 1 satisfies y² = 1 − (x − 1)². Its squared height here is proportional to speed along the diameter **per logarithmic increase of scale**. This is a logistic curve in ln a. Any history with u proportional to a positive power of a has the same normalised shape on this ruler. The coefficient 3/2 here comes from volume dilution and the 0–2 range. It gives no independent derivation of the vertical 1½ path cost.

For equal increments in a, divide by a. The rate is proportional to u^(2/3)/(1+u)², maximal at u = ½ and x = 2/3. For equal increments in cosmic time, multiply the logarithmic derivative by H(a). With the same expansion law,

$$
\frac{1}{H_0}\frac{dx}{dt}
=6\sqrt{V_0}\frac{\sqrt{u(u+2)}}{(1+u)^2}.
$$

Squaring and setting w = (1+u)² reduces the maximum to that of (w − 1)/w² at w = 2. Thus x = 2 − √2. A maximum of this ratio's time derivative is a different event from the expansion's acceleration changing sign. As a numerical check, [rates.py](rates.py) uses small density differences divided by actual ruler increments, including integration of elapsed cosmic time. It locates the maxima for four matter shares. The redshifts shift while the coordinates remain fixed. All twelve numerical scale factors agree with the analytic ones within 0.00001. An arbitrary H₀ changes only the rate's physical units. [Results](results/rates.csv)

## Expansion and distance data

The same parent gives the dimensionless expansion law

$$
E(z)=\frac{H(z)}{H_0}
=\sqrt{\frac{4/x_P(z)-1}{4/x_P(0)-1}}
=\sqrt{M_0(1+z)^3+1-M_0}.
$$

The deceleration parameter is q = (1 + z) d ln H/dz − 1 = 2(1 − x_P)/(4 − x_P). Holding M₀ fixed makes E and x_P independent of the child split. In the control the pair ratio s is recomputed as V₀/D₀ for each chosen child. Holding the sound horizon calibration free is important to that degeneracy.

For the historical exercise the original 41 entries come from a literal assignment in the source. The time-only and wave kernels use BL's lookback time, M = 0.315, H₀ = 67.4. To test the expansion curves with a common calibration rule I fitted H₀ on the other 40 entries for every held-out point, with weights given by inverse reported variance. This is a diagnostic on a reused list of summary values. Neighbouring or repeated measurements may be correlated.

For the independent calculation of the [DESI DR2 distance fit](https://pure.port.ac.uk/ws/portalfiles/portal/112032813/DESI_DR2_Results_II.pdf#page=20), I used the [13 observables and covariance](https://github.com/CobayaSampler/bao_data/tree/master/desi_bao_dr2) for the combined tracers at seven redshifts. The entries are dimensionless BAO distances in sound horizon units. Shape f is 1/E for radial distances, the integral of 1/E from 0 to z for transverse distances, and the cube root of z times transverse squared times radial for the angle-averaged distance. Each row is read by its label. The last pair is in reverse order.

With covariance C and measurements y, fit one shared amplitude A = c/(H₀r_d) = (fᵀC⁻¹y)/(fᵀC⁻¹f). Minimise the squared whitened residual. There are 12 degrees of freedom per fixed model and 11 when also fitting M. The free result M = 0.297462 and h r_d = 101.540 Mpc reproduces the published 0.2975 ± 0.0086 and 101.54 ± 0.73 Mpc. The h in this expression is H₀ divided by 100 km/s/Mpc.

| Model | M | χ² | Degrees of freedom | Goodness-of-fit tail area | Δχ² from free |
|---|---:|---:|---:|---:|---:|
| Free | 0.29746 | 10.27 | 11 | 0.506 | 0 |
| April BL8 | 0.31170 | 12.86 | 12 | 0.379 | 2.59 |
| Earlier π | 0.30901 | 11.99 | 12 | 0.446 | 1.72 |
| Rounded BL8 shares rescaled to sum to one | 0.31452 | 13.95 | 12 | 0.304 | 3.68 |
| Original BL background | 0.31500 | 14.15 | 12 | 0.291 | 3.88 |
| Early 1/φ² matter | 0.38197 | 82.29 | 12 | 1.51 × 10⁻¹² | 72.01 |

A goodness-of-fit screen asks whether the total residual looks large. The one-parameter profile screen asks how much is lost relative to optimising M. The 0.315 background illustrates how the answers can differ. The [Δχ² = 3.84 interval](results/desi_intervals.csv) is approximately 95% under the usual one-parameter likelihood approximation. These diagnostics neither identify a unique cosmology nor assign probabilities to the theories. [All residuals](results/desi_residuals.csv)

## Published parameter samples

The primary comparison identifies D with cold dark matter. B and D come from physical densities divided by h². Planck supplies ΩΛ. For the ACT chain I use the late-time flat approximation V = 1 − Ωₘ. The total-matter version of the parent uses reported Ωₘ. The B + D version omits the small residual contribution, about 0.14 percentage points in P-ACT-LB. In a separate sensitivity comparison D = Ωₘ − B absorbs it. All resulting event redshifts are inferred in the chosen background.

| Release | Samples used | Treatment |
|---|---:|---|
| [Planck base TT,TE,EE+lowE](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/) | 24,497 | Four chains. Release metadata confirms burn-in removed. |
| Same plus lensing | 25,225 | Four chains, same convention. |
| [ACT DR6.02 P-ACT-LB](https://lambda.gsfc.nasa.gov/product/act/act_dr6.02/act_dr6.02_chains_lcdm_get.html) | 55,863 | Four CLASS chains. Discard first 10% of rows in each as in the [release guide](https://portal.nersc.gov/project/act/dr6.02/chains/README_chains.html). The archive explicitly identifies DESI 2024. |

Frequency weights are applied after burn-in. Row counts are stored samples, not independent experiments. The [chain checks](results/chain_check.csv) and [weighted means](results/posterior.csv) match the corresponding [Planck Table 2](https://arxiv.org/pdf/1807.06209#page=16) and [ACT Table 5](https://arxiv.org/pdf/2503.14452#page=31) within release and rounding precision for the density inputs. ACT Table 5's Planck column uses its own configuration. Use the matching Planck release for checking the first two rows. Each ratio and each difference is formed within a sample before weighted averaging. The 68% and 95% intervals use the weighted inverse empirical CDF.

For the fixed pair, squared distance from the weighted mean uses the inverse weighted covariance in the two specified coordinates. Correlation of r with s is −0.970, −0.962 and −0.935. The three squared distances are 4.86, 4.93 and 18.56, compared with 5.99 for a two-dimensional Gaussian 95% ellipse. Empirical 95th percentiles of the same distances are 6.02, 6.13 and 5.92. On the bounded nested coordinates the classification is unchanged. The ellipse is approximate and coordinate-dependent. These are consistency diagnostics on external posteriors, with no new model likelihood, model-selection odds or combination of the overlapping experiments. [Joint results](results/joint.csv)

**LB2 is a separate table comparison.** The later DESI DR2 combination is available in [ACT DR6 Table 5](https://arxiv.org/pdf/2503.14452#page=31). I used its rounded marginals without inferring a covariance. The fixed r implies ω_c − rω_b = 0. The central values give −0.0042692 and the standard deviation is at most 0.0006 + r × 0.00010 = 0.0011388 by the triangle inequality for standard deviations. The gap is about 3.75 times that upper bound using the printed precision. This is conditional on the published model and rounding. It is not a tail probability. [All six transcribed columns and calculations](results/act_table5.csv)

## Checks and provenance limits

The plan was written after earlier archival review and knowledge of published central values, before running the replay or processing these files. The two-route residuals, comparison of rate maxima and more detailed historical repairs are exploratory additions. No held-out discovery claim is made.

The verifier checks source hashes allowing checkout line-ending changes, the plan, both galaxy JSON files, 10,000 random positive mixtures, edge cases, q by differentiating H numerically, the calibrated historical forecasts by separate refits, all BAO predictions with Gauss–Legendre integration and direct covariance solves, and weighted intervals by integer-frequency expansion. It also recomputes the joint statistic and paired differences. These checks establish that the implementation does the stated calculations. They cannot establish that the ingredients describe new physics.
