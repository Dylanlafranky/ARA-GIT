# T495 · How hydrogen grows internally

18 December 2026 · Terra for Dylan · [Original questions and choices](PLAN.md) · [Exact crossing calculation](CROSSINGS.md) · [Connection and Scale notebook](../../../6.1%20Terra/ARA_CONNECTION_SCALE_RESEARCH.md)

**Ground-state hydrogen is the most compact and hardest to separate of the hydrogen states in this comparison.** Exciting the atom changes how its electron is distributed around the proton. The strength of the binding and the mean extent usually move in opposite directions. The most informative exception is that the cloud can extend both farther out and farther into the centre. The word “size” needs a specified measurement.

The project’s question concerns growth within an identity. We keep the electron–proton pair and its length unit fixed. Energy can arrive from outside. These checks concern the distribution of relative separation inside the pair. They cannot detect a uniform rescaling of every object and every ruler together. They give no classification of all atoms relative to other kinds of identity and no mechanism for gravity.

## What changes at the same energy?

Imagine drawing a series of spheres around the proton and counting how often a measurement of the electron's position would fall inside each sphere. The [model distributions](radial_shape.csv) integrate over all directions. An orbital can have directional structure even though these measuring surfaces are spherical. The Bohr radius $a_0$ is about 0.0529 nm. None of the radii in this report is a hard outer surface.

| State | Mean separation | Inside 1 $a_0$ | Inside 2 $a_0$ | Beyond 6 $a_0$ | Energy still needed for ionization |
|---|---:|---:|---:|---:|---:|
| 1s | 1.5 $a_0$ | 32.33% | 76.19% | 0.052% | 13.5984 eV |
| 2p, $j=1/2$ | 5 $a_0$ | 0.366% | 5.265% | 28.51% | 3.39963 eV |
| 2s | 6 $a_0$ | 3.432% | 5.265% | 46.35% | 3.39962 eV |

The final column comes from the [NIST levels](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable5.htm). The other columns use ideal nonrelativistic wavefunctions. In that approximation 2s and 2p have the same energy. Real hydrogen has small splittings. The 2s state has a 20% larger mean separation than 2p, yet about 9.4 times as much probability inside one Bohr radius. The two states have different amounts in the middle.

**A shared radius.** At exactly 2 $a_0$ in the model both enclose $1-7e^{-2}$ of the probability. The 2s radial density vanishes there. The 2p density is positive. In the next shell, 3s, 3p and 3d all enclose 11.0674% at 6 $a_0$. The [derivation and checks](CROSSINGS.md) came after looking at the 2s and 2p shapes. ARA gives a useful question here. Which two cuts agree, and what does that agreement hide? The solutions of the Coulomb problem supply the answer.

**A direct check of uniform swelling.** The radius containing the innermost 10% grows by 6.12 times from 1s to 2s. The radius enclosing 50% grows by 4.34 times and the one enclosing 90% by 3.43 times. The corresponding 1s to 2p factors are 4.41, 3.49 and 3.00. The mean grows by 4 or 3.33 respectively. A single magnification fails, even between two spherically symmetric s states. These are boundaries of equal probability in separate preparations. No individual particle has been tracked between them.

## How far does the direction hold?

The mean separation $S=\langle r\rangle$ measures extent. The remaining binding $B$ measures the work needed to separate an atom in a particular level into a free proton and electron at rest relative to one another. It is one meaning of Connection. The electron charge and the Coulomb coupling constant do not get smaller. An excited state's lifetime, the chance of getting near the proton and the ability to absorb a particular photon are other questions.

- **Low shells.** The [25 entries](level_check.csv) in the NIST handbook represent 15 distinct spatial orbitals when grouped by $n,\ell$. Each next shell through $n=5$ has lower remaining binding and greater model mean extent in all 40 adjacent-shell shape comparisons. These comparisons reuse states.
- **Extended model.** Through $n=12$, [514 of 572 pairs](shell_pairs.csv) expand. The first reversal is 6s versus 7i. Binding falls to $36/49$ while the mean falls from 54 to 52.5 $a_0$. These are possible endpoints. The pair cannot be joined by one ordinary electric dipole photon.
- **The path matters.** All 121 pairs meeting the orbital condition $|\Delta\ell|=1$ expand on moving to the next shell. In $2\Delta S/a_0$, raising $\ell$ by one costs $2(\ell+1)$ against a gain of $6n+3$. Since $\ell\leq n-1$, the gain always wins. Lowering $\ell$ adds to the gain. This extends to larger positive shell jumps. [NIST lists the other selection rules](https://physics.nist.gov/Pubs/AtSpec/AtSpec.PDF#page=18). The count only screens the orbital condition.
- **Within one shell.** The measured 2s to $2p_{3/2}$ interval is positive, about 9.9112 GHz. The leading spatial model has a *smaller* final mean, 5 versus 6 $a_0$. This is a counterexample to translating every energy increase into increased mean extent. The elementary model by itself predicts zero energy splitting.
- **Extremes.** The model 100s mean is 793.77 nm, 10,000 times the 1s value. The largest-$\ell$ state in that shell has mean 531.82 nm, or 6,700 times the 1s value. Both retain 1/10,000 of the ideal 1s binding. Their root mean square electronic speed in this model is 1/100 of 1s because kinetic energy falls. Increasing atomic extent does not imply faster internal motion. These are ideal Rydberg states. Fields, environment and finite lifetimes matter for their preparation.

## Three readings of the same atom

**1. Balance inside a state.** Keep July's [virial cut](../../../ARA_PHYSICAL_LAWS_CROSSWALK.md#L385). Take $C=|\langle V\rangle|$ and $R=2\langle T\rangle$. The [calculation](check.py) integrates the kinetic gradient and the potential separately. All [82 model states](states.csv) have $2R/(R+C)=1$ exactly. Both channels get smaller together. In this model $B=-(\langle T\rangle+\langle V\rangle)=C/2$. Calling both quantities “binding” can obscure this factor of two. The energy added to the atom makes its total energy less negative. This can happen even while its average kinetic energy falls.

**2. Progress towards ionization.** Terra's additional cut puts the excitation energy $E$ already supplied against the energy $B$ remaining. With ground-state ionization energy $I$, the [positive two-part normalization](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L645) gives $x=2E/(E+B)=2(1-B/I)$. The limiting endpoints are 0 at ground and 2 at threshold. Ideal shells give 0, 1.5, 1.7778, 1.875, 1.92 and eventually 1.9998 at $n=100$. There is no stationary principal shell at 1. A value at 1 would mean half the energy budget, with no claim of a physical event there. This cut measures excitation. It cannot tell 2s from 2p in the ideal model.

**3. Time in the earlier simulation.** The [May script](../../../Mapping/quantum_fluorescence_ara_test.py#L81) treated Lyman-alpha as a driven 1s–2p pair. The [saved populations](../../../Mapping/quantum_fluorescence_ara_result.json) were reused. The population diameter is $2p$ for excited probability $p$. Orthogonality of s and p angular functions removes the interference term from any angle-integrated radial measurement. This gives $S/a_0=1.5+3.5p$ and mean remaining binding relative to ground $1-3p/4$ for the field-free energy operator. The latter is an expectation over components. It is not a single ionization threshold for the driven state.

| Saved point in moderate drive | Time (ns) | Population diameter | Mean extent relative to 1s | Mean remaining binding relative to 1s |
|---|---:|---:|---:|---:|
| Start | 0 | 0 | 1.000 | 1.000 |
| First sampled crest | 5.172 | 0.7253 | 1.846 | 0.7280 |
| Following sampled trough | 10.343 | 0.6615 | 1.772 | 0.7519 |

The [December return question](../../../6.1%20Terra/ARA_HYDROGEN_WHAT_RETURNS_AFTER_ONE_CYCLE_2026-12-13.md) now has a spatial translation. The cloud contracts after the crest but stays substantially larger than at preparation. [All 2,000 saved samples](driven.csv) use the original time grid. The calculation transforms one simulated observable into others under explicit assumptions. It supplies no additional independent measurement or record of an electron flying between two tracks. A stationary 1s state's radial probability is constant. The [April Bohr comparison](../hydrogen_ara_analysis.py#L42) cannot establish a literal radial oscillation.

## Can size recover the strength?

Terra tested $B/B_1=S_1/S$ with two possible lengths. We fixed the energy scale with ground hydrogen and compared all other handbook entries. The tolerance of 1% was chosen for a rough comparison. Spin partners share the same model radius.

| Length used | NIST excited levels within 1% | Largest absolute relative error |
|---|---:|---:|
| Ordinary mean separation $S=\langle r\rangle$ | 4 / 24 | 36.365% |
| Harmonic mean separation $H=1/\langle1/r\rangle$ | 24 / 24 | 0.001032% |

All four successes for ordinary size were s states. The positive control works because the Coulomb potential weights separation as $1/r$. Close approaches count more heavily. For ideal hydrogen,

$$
S/a_0 = [3n^2-\ell(\ell+1)]/2,\qquad H/a_0=n^2,\qquad B/B_1=1/n^2.
$$

Consequently $S/S_1=(H/H_1)[1-\ell(\ell+1)/(3n^2)]$. The missing input for the ordinary mean is the orbital shape label. Choosing $H$ imports the interaction law. It is a useful check of the physical interpretation, with no independent derivation of that law from ARA.

### Laboratory frequencies at higher excitation

[CODATA 2022, Table XI](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf) gives measured frequency intervals. For either length $L$, multiply A7's 1s–2s frequency by $(1/L_i-1/L_f)/(1/L_{1s}-1/L_{2s})$. The [six higher-shell entries](frequency_check.csv) all fall within 1% for *both* choices. That loose result hides a large difference. The ordinary mean gives absolute errors from 6.69 to 2,157.49 parts per million. The interaction-weighted length gives 6.43 to 6.97 parts per million. Even the latter misses by about 5 GHz, far beyond the kilohertz measurement uncertainties. The common starting level dominates these high-lying intervals. Two entries measure the same transition. These comparisons are correlated.

The same-shell A28 case separates the two approximations sharply. The ordinary mean predicts the wrong sign. The harmonic rule predicts zero. Neither resolves the observed splitting. A precision comparison requires physics beyond the simple Coulomb spectrum, including relativistic and radiative terms. The published measurements test energies. No laboratory radii have been inferred independently here.

## Reproduction and sources

From this directory run the following. Python 3.10+ suffices for the first two scripts. The final independent check uses SciPy.

~~~console
python check.py
python -B crossings.py
python -B -W error verify.py
~~~

- [Level inputs](levels.csv) transcribe all [NIST neutral hydrogen handbook levels and the ionization limit](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable5.htm) in inverse centimetres. Convert to eV with $100hc/e$ using SI constants. These are reference levels, some theory-informed. They are not 25 separate direct experiments.
- [Frequency inputs](frequency_inputs.csv) transcribe the hydrogen rows A7, A10–12, A16–17, A23 and A28 of the table above in kHz with reported standard uncertainties. A7 sets the unit. A28 is the separate same-shell check. Compare [Brandt et al.](https://doi.org/10.1103/PhysRevLett.128.023001) for A23.
- [Radial functions](https://www.physchem.no/physchem_book/chapters-11-hydrogen.html), [MIT moments](https://live.ocw.mit.edu/courses/5-61-physical-chemistry-fall-2017/b60ff731b52c100d86dbf7647ce99985_MIT5_61F17_lec20.pdf#page=6) and [virial relation](https://courses.physics.illinois.edu/phys514/sp2015/lectures/L1hydrogen.pdf#page=8). Use a fixed proton and the [July length unit](../../virial/VIRIAL_CROSS_SCALE_LADDER.csv). Finite reduced mass would rescale the lengths together at leading order. Frequencies are normalized to a real hydrogen interval.
- [Exact moments](check.py) use integer polynomial coefficients and rational integrals of the radial function and its derivative. [Numerical validation](verify.py) uses special functions and quadrature. All 246 normalization and moment checks agreed to better than $10^{-9}$ relative. The radial quantiles and node examples were independently integrated.

**Next question.** Can ARA specify a radius or response for a named external probe before using the hydrogen wavefunctions? The most useful additional data would probe the spatial distribution independently of the energy intervals. Keep the direction, the strength, the shared cut and the cause as separate claims.
