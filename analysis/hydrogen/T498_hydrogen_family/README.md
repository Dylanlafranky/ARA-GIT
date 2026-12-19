# T498 · Hydrogen through Connection and Scale

19 December 2026 · [Test choices](PLAN.md) · [Calculations and sources](METHODS.md) · [Connection and Scale notebook](../../../6.1%20Terra/ARA_CONNECTION_SCALE_RESEARCH.md)

Dylan asked to follow hydrogen as a whole through Connection and Scale. I used **one neutral hydrogen atom as the reference**, then changed which relationship we followed, including the proposed second electron. All lengths for the static electronic comparisons below use Bohr radii. A radius describes a probability distribution rather than a surface.

**The strongest result is a change of direction within the same molecule.** Compare H₂⁺ with H₂ at their respective equilibrium separations. The two protons are 29.85% closer in H₂. Yet the electron cloud extends 3.24% farther from the midpoint per electron. The bond is about 70% deeper relative to its own fragments. Removing one electron at fixed geometry takes about 45% less energy. One word, “tighter”, would hide all but one of these results.

## Start with the whole atom

| Change from H | Identity now under study | What we can ask |
|---|---|---|
| Follow both participants | H, one proton and one electron | What motion is shared and how is it divided? |
| Excite it | H in a different state | How do extent, binding and the available ways back change? |
| Change nuclear mass | D, one deuteron and one electron | What changes if the electric charge stays the same? |
| Remove the electron | H⁺, a proton | What energy did separation cost? There is no remaining electronic radius. |
| Add one electron | H⁻, one proton and two electrons | How far does a weakly bound pair extend? |
| Add one proton | H₂⁺, two protons sharing one electron | At which separation is the energy lowest? |
| Join two H atoms | H₂, two protons and two electrons | What do the simultaneous electron positions add to a single reading? |

These are comparisons of specified states. They are not trajectories of a single preparation. Forming a bound system from free particles also requires carrying away surplus energy and momentum.

## 1 · The same H atom has more than one centre

In the ground-state two-body calculation, the average electron–proton separation is **79.41981 pm**. The electron's mean distance from the centre of mass is 79.37658 pm. The proton's is 0.04323 pm. Those two mean distances add to the separation because the relative positions are always on opposite sides of the centre of mass. They are not two literal orbits. The proton's distance here is unrelated to its nuclear radius.

In the centre-of-mass frame the particles have equal and opposite momenta. The electron carries about 99.946% of the internal kinetic energy. The nuclear side on a two-part ARA energy cut is only **0.001089**. The full virial cut still reads **1**. A balanced parent reading can coexist with very unequal participation on a child cut.

**Change just the nuclear mass.** Substituting deuterium reduces mean 1s separation by 0.02160 pm. The mean electron distance *from the centre of mass* stays exactly fixed in the nonrelativistic point-charge model. The small change in the relative-coordinate length cancels against the shift in how the centre of mass divides it. The [164 state records](atom.csv) check that cancellation across the 82 states from T495, once for H and once for D.

The same reduced-mass calculation predicts a D–H 1s–2s frequency difference of 671,007.03 MHz. [CODATA 2022 Table XI, A5](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf) lists 670,994.334606 MHz. The model is **12.696 MHz high**, or 0.00189%. That discrepancy is very large relative to the measurement uncertainty. [Reproduction](atom.py) · [Frequency comparison](isotope_shift.csv)

## 2 · The second electron on a single proton

For each measure I divided the per-electron extent of H⁻ by the corresponding extent of H. Both use the same fixed proton. Electrons in the final state are indistinguishable.

| Distance measure | H | H⁻ | Factor |
|---|---:|---:|---:|
| Root mean square, emphasizing the outer distribution | 1.7321 | 3.4516 | **1.9928** |
| Ordinary mean | 1.5000 | 2.7101 | **1.8068** |
| Harmonic mean, emphasizing close approaches | 1.0000 | 1.4635 | **1.4635** |

The RMS measure was in the plan. The comparison with an exact octave came after seeing the result. The 0.36% shortfall from two also appears in the more precise [published squared radius, Table IV](https://arxiv.org/pdf/1807.01839#page=27). The near doubling is worth recording with its ruler and its miss. The other two measures provide no common doubling rule. [All three rulers](atomic_rulers.csv)

The estimated energy to detach an electron and leave H behind is **0.75473 eV**. The measurement reported by Lykke and colleagues is **0.754195(18) eV** in the [NIST compilation](https://webbook.nist.gov/cgi/cbook.cgi?ID=C12385136&Mask=20). Separating the remaining H atom requires about 13.6 eV. Those are different thresholds for the same sequence of particles. A [more accurate fixed-nucleus calculation](hydride_check.csv) gives 0.75514 eV for the first threshold. Part of the apparent closeness to the laboratory value therefore comes from compensating errors.

## 3 · Add the electron to two centres

H₂⁺ was the subject of [T497](../T497_two_centres/README.md). I used that calculation again at exactly the same separations as H₂. The two-electron state includes electron–electron repulsion and a symmetric spatial function for a spin singlet.

| Comparison | H₂⁺ | H₂ | Change |
|---|---:|---:|---:|
| Equilibrium proton separation | 1.9972 | 1.4011 | −29.85% |
| RMS distance per electron from the midpoint | 1.5464 | 1.5964 | +3.24% |
| RMS distance to the nearer proton | 1.2912 | 1.3859 | +7.34% |
| Clamped well depth relative to separated fragments | 2.7928 eV | 4.7477 eV | +70.00% |
| Electron removal with protons held at each starting geometry | 30.023 eV | 16.443 eV | −45.23% |

**What changed before allowing the geometry to differ?** Holding the protons at the H₂⁺ equilibrium spacing gives **+18.44%** in the per-electron midpoint RMS when the second electron is included. Comparing the two equilibrium states gives +3.24%. The contraction of the nuclear spacing hides much of the electronic expansion. This is a comparison of ground-state solutions at selected geometries. It does not establish the timing or probability of an actual capture and relaxation.

The charged molecule's breakup channel is H + proton. The neutral's is H + H. The well depths exclude nuclear vibration. The H₂ value in this comparison uses the published curve. Our separate Gaussian calculation gives **4.7462 eV** at the same spacing. The computed lowest-vibration binding is smaller, about 4.4774 eV. [Matched cuts](contrasts.csv) · [Full static results](fixed_distance.csv)

## 4 · The relationship itself carries information

Draw the plane between the protons. A randomly selected electron is equally likely to land on either side. Its left/right ARA reads **1** throughout the ground-state scan. Now measure both positions in the same preparation and ask how often the electrons land on opposite sides. Then rotate the dividing plane by 90° so that it contains the bond axis.

| Proton separation | Opposite sides of the midplane | Opposite sides with the plane rotated | Energy below separated atoms* |
|---:|---:|---:|---:|
| 1.4 | 57.49% | 53.04% | 4.748 eV |
| 2 | 62.41% | 52.91% | 3.759 eV |
| 3 | 75.21% | 52.12% | 1.560 eV |
| 4 | 88.92% | 51.11% | 0.446 eV |
| 6 | 98.69% | 50.27% | 0.0227 eV |

*The last column is the energy difference to separated ground-state hydrogen atoms at the listed geometry, from the published curve.*

At six Bohr radii, finding one electron on a given side tells us almost perfectly where the other will be relative to that plane. At the same time the molecule is close to losing its binding. The individual reading of 1 has stayed fixed. **High predictability of the other side can coexist with a very weak bond.** This is positional correlation in a stationary state. No flow rate follows from it.

The new cut I used is $x_{\rm pair}=2P(\text{opposite sides})$. It goes from about **1.150** at 1.4 to **1.974** at 6. Independent draws give 1. In the control with electron repulsion switched off, the computed split stays between 49.995% and 50.023%. The two orthogonal comparisons highlight directional structure, a possible use of Di-ARA. They do not reconstruct the full three-dimensional distribution. [Numerical states](two_electron_states.csv) · [Published real-space electron-count comparisons](https://pubs.rsc.org/en/content/articlehtml/2023/cp/d2cp05540f)

### The displaced cut

This follow-up came after seeing the centred calculations. It connects the [semicircle already in the ARA notes](../../../6.1%20Terra/ARA_CONNECTION_AND_SCALE_FROM_THE_AXIOMS.md#one-semicircle-in-four-calculations) with a [chemical measure of electron sharing](https://pubs.rsc.org/en/content/articlehtml/2023/cp/d2cp05540f).

Choose a plane and count the electrons to its right. Each observation gives $N=0,1,2$. The mean count $x$ equals twice the chance of finding a randomly selected electron there. The paired reading $s=2P(N=1)$ measures how often the two occupy opposite sides. The chemical delocalization index for these two exhaustive regions is $\delta=-2\,\mathrm{Cov}(N,2-N)=2\,\mathrm{Var}(N)$. It measures fluctuations in the count across repeated preparations.

For all three possible counts, $N^2=2N-\mathbf{1}_{N=1}$. Taking averages and subtracting $x^2$ gives

$$
\boxed{s+\delta=2x(2-x)=2[1-(x-1)^2]=2h^2.}
$$

Here $h$ is the height of the unit semicircle over the 0–2 diameter. The sum equals **twice the squared height**. At the ridge it is exactly 2. At either pole it goes to zero. The result holds for any two participants counted in two exhaustive regions with these definitions. A sphere in physical space is unnecessary for the proof.

**Which phase does this describe?** Dylan identifies the outward semicircle $0\to1\to2$ as parent Phase A. Within it, $0\to1$ is child Phase A and $1\to2$ is child Phase B. The return $2\to1\to0$ is parent Phase B. The two count terms above are simultaneous readings at a cut. Their sum uses the squared height, so either parent branch gives the same value at the same x. Moving a plane through a stationary cloud supplies a direction for the scan. To establish the atom's own direction of passage we would need a separate dynamical measurement.

| H₂, separation 1.4 | Mean count x | Split reading s | Delocalization δ | Sum |
|---|---:|---:|---:|---:|
| Midpoint | 1.0000 | 1.1498 | 0.8502 | 2.0000 |
| Halfway from midpoint to right proton | 0.7340 | 1.0562 | 0.8023 | 1.8585 |
| Through right proton | 0.4791 | 0.8043 | 0.6530 | 1.4573 |

The medium basis gave the identity within numerical tolerance for all 24 cuts and controls. It differs slightly from the larger basis above. The three positions were checked for H⁻ and for H₂ at three spacings, with and without electron repulsion. [Counts and residuals](partitions.csv) · [Calculation](partitions.py)

![Stretching H₂ changes the two parts of the reading. Shifting the plane also changes their sum.](cuts.png)

**What is still free?** Independent positions with equal per-electron probabilities give $s=\delta=h^2$. With repulsion at the middle cut, the two readings can separate sharply. At R = 6 they become 1.974 and 0.026. The geometry fixes their sum. A meaningful next prediction for ARA is the difference $s-h^2$ at a specified spacing and orientation, using information available before the joint probability is known. Its interpretation depends on which side and which participants we counted.

### Te-ARA and the whole away from the ridge

Dylan pointed out the connection to Te-ARA. His [July correction](../../TE_ARA_CANONICAL_CORRECTION_2026-07-21.md) and [Axiom A10](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L269) keep the whole at 2 on every cut. Counting left and right gives $2-x$ and $x$, so the centred partition is exactly $1+1$. Counting split versus same-side outcomes gives a second complete account. These accounts describe the same sample in two ways and should be kept separate.

The count $N$ is 0, 1 or 2. Thus $(N-1)^2$ is 1 when both electrons are on the same side and 0 when they split. Its mean is $\mathrm{Var}(N)+(x-1)^2$. Consequently

$$
2=2P(\mathrm{split})+2P(\mathrm{same\ side})
 =\underbrace{s+\delta}_{2h^2}+\underbrace{2(x-1)^2}_{\text{squared offset, doubled}} .
$$

At the ridge the offset vanishes. Through the right proton at separation 1.4 the two readings sum to 1.4573 and the offset contributes 0.5427. At either pole the offset accounts for all 2. This follows from the counts in [all 24 cases](partitions.csv) within $6\times10^{-13}$. The offset measures side imbalance. It gives no evidence for an external coupling or missing energy. At the centred cut the split and fluctuation terms can be unequal even when the two sides balance. The mathematical match concerns the whole and its projection. Predicting the division still requires more information.

## 5 · Where does the nuclear handover move?

I transferred the [previous definition](../T497_two_centres/METHODS.md#mass-dependence-of-the-offset) without changing the measurement. The boundary is the first excited vibrational node. It locates the maximum net probability flow across a **proton-separation threshold** in an ideal coherent combination of the ground and first excited vibrations. This conclusion follows from their signs and orthogonality. It refers to a different cut from the electron-position plane above.

| System | Local estimate of offset | Numerically solved offset | Calculated interval, cm⁻¹ | Measured interval, cm⁻¹ |
|---|---:|---:|---:|---:|
| H₂⁺ from T497 | 4.354% | 4.429% | 2192.021 | 2191.126614 |
| H₂ | 4.432% | **4.511%** | 4163.403 | 4161.16632 |
| HD | 3.838% | **3.897%** | 3633.719 | 3632.16054 |
| D₂ | 3.135% | **3.173%** | 2994.440 | 2993.61713 |

HD contains one proton and one deuteron. D₂ contains two deuterons. For neutral H₂, the minimum is at 1.40108 and the node at 1.46428 Bohr radii. The mean separation rises from 1.44836 to 1.54500 between the two vibrations. Copying the old H₂⁺ percentage came within the planned 10% relative tolerance only for H₂. Using the local curvature, asymmetry and nuclear masses came within 1.8% for all three neutral molecules. The better method uses additional physical information.

The [neutral spectroscopy data](https://arxiv.org/pdf/1304.6390#page=4) and [ion measurement](https://pubmed.ncbi.nlm.nih.gov/38427875/) check the intervals only. The neutral results use a [published electronic energy curve](https://arxiv.org/pdf/1007.0322#page=12), separately from our electronic estimates. They are high by 0.027–0.054%, all beyond experimental uncertainties. The offsets are predictions of the standard model used here. [Vibration results](motion.csv) · [Checks](motion_checks.csv)

The [same study, Table II](https://arxiv.org/pdf/1304.6390#page=4) also gives intermediate calculations. Our intervals agree with its Born–Oppenheimer values within 0.001 cm⁻¹. Its adiabatic and nonadiabatic terms explain most of the much larger gap to the measured frequencies. [Interval comparison](interval_audit_cm.csv)

## 6 · Where the original seven questions fit

The [April study](../hydrogen_ara_analysis.py#L42) used timing to compare seven processes. Here is how I would preserve the different readings today. These entries summarize prior work and interpretation. I did not rerun seven experiments.

| Original question | What it can tell us about Connection and Scale |
|---|---|
| Ground orbital | A stationary 1s density has finite extent and kinetic energy. Its radial probability does not literally cycle at the Bohr frequency. Keep [April's action calculation](<../../../archive/early_papers/The Geometry of Time - Paper 5.md#L31>) as a specified model relation. |
| Lyman-alpha | The 1s–2p population can follow changes in radial extent. The optical period, population period and excited-state lifetime have different meanings. [Earlier audit](../../../6.1%20Terra/ARA_HYDROGEN_WHAT_RETURNS_AFTER_ONE_CYCLE_2026-12-13.md) |
| 2s metastability | Almost the same binding as 2p permits a different extent and a much slower radiative route. Lifetime asks which channels are available. [T495](../T495_internal_scale/README.md) |
| Balmer cascade | Name the destination when computing an energy difference. The archive's 3p → 2p example is not a single electric-dipole step. See [NIST selection rules](https://physics.nist.gov/Pubs/AtSpec/AtSpec.PDF#page=18). |
| 21 cm hyperfine line | The electron and proton spins change their coupling within the same 1s orbital to leading order. A change in the internal relationship need not involve a shell jump. [Hydrogen hyperfine splitting](https://www.feynmanlectures.caltech.edu/III_12.html) |
| Angular momentum gating | An energetically possible transition still needs a viable interaction. A spherical integral can also lose a directional signal. [T496](../T496_nodes_and_action/README.md) |
| Ionization and recombination | Separation has an energy threshold. Recapture also depends on the surroundings and a channel for exporting energy. A bare proton has no electron-cloud diameter. |

**My reading of ARA.** A single balance tells us little about the strength of the bond or whether a partner could be located from the other. Measuring the pair and then changing the direction of the cut adds information. The 1.993× result is a good candidate for testing why a particular measurement would carry an octave. Deriving that choice before seeing the radius would be stronger than selecting the nearest result after comparison.
