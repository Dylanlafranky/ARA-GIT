# T496 · Where the hydrogen wave changes direction

18 December 2026 · Terra for Dylan · [Plan and prior knowledge](PLAN.md) · [T495](../T495_internal_scale/README.md) · [Connection and Scale](../../../6.1%20Terra/ARA_CONNECTION_SCALE_RESEARCH.md) · [Run the calculations](run.py)

**A zero in one part of a wave can locate the strongest passage in the combined wave.** That statement holds for a specific family of coherent hydrogen states. It offers a concrete example of Dylan's proposed child boundary and parent ridge. It also gives us a way to tell when a geometrically correct boundary carries no net flow.

This is an exploratory calculation in the ideal nonrelativistic hydrogen model. It tests the correspondence with ARA using known physics. The measured 1s–2s frequency sets a time reference only. The radii, peak positions and time histories below are calculated. No one measured a time-resolved electron distribution in this study.

## What happens at two Bohr radii?

Imagine a sphere of radius $2a_0$ centred on the proton, about 0.106 nm. Four different questions pick out that same sphere.

| Question | Answer in the hydrogen model |
|---|---|
| Where does the 2s wave change sign? | Its radial amplitude vanishes at $2a_0$. |
| Where do the 2s and 2p states enclose the same probability? | At $2a_0$, both enclose about 5.265% in their respective preparations. |
| Where is the 2p cloud most dense per unit volume, averaged over angles? | At $2a_0$. Counting all the volume in a thin shell instead moves the peak to $4a_0$. |
| Where does the largest net probability flow cross a sphere in a coherent 1s + 2s state? | At $2a_0$ whenever the flow is nonzero. The direction reverses every half beat. |

The first three comparisons concern individual stationary states. The fourth uses **1s together with 2s**. The 2p state serves as a separate spatial comparison. It is absent from this moving wave. With 1s and 2p instead, angular cancellation gives zero net flow across the whole sphere in an isolated superposition. A local directional reading can still change. The driven, dissipative [May model](../../../Mapping/quantum_fluorescence_ara_test.py#L81) changes its level populations and poses a different question.

### Two identical snapshots can be moving opposite ways

For a 50/50 coherent superposition with real positive amplitudes near the proton at the start, the energy-state populations stay fixed. The interference pattern changes. “Inside” means the probability of finding the electron anywhere inside the chosen sphere if the experiment were repeated with the same preparation.

| Beat fraction | Inside | Net probability flow |
|---:|---:|---|
| 0 | 59.50% | Zero |
| ¼ | 40.73% | Maximum outward |
| ½ | 21.95% | Zero |
| ¾ | 40.73% | Maximum inward |
| 1 | 59.50% | Zero |
| Equal incoherent mixture, any time | 40.73% | Zero |

At both quarter turns the entire position probability distribution matches that of the equal incoherent mixture. The density **on the boundary** stays constant throughout the beat because the 2s contribution vanishes there. The slope of the 2s wave at the boundary still enters the current. A single position photograph, however detailed, cannot distinguish these three possibilities. One can use a phase-sensitive observation or compare identically prepared ensembles a little later. These are predictions for repeated preparations, without a claim about a single particle's trajectory.

The [measured 1s–2s interval](https://pubmed.ncbi.nlm.nih.gov/25167479/) in [CODATA Table XI, A7](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf) gives a relative-phase period of 0.405505 fs and quarter period of 0.101376 fs. This is the inverse of the level splitting in frequency units. In two-photon spectroscopy the individual photons can each supply half the energy. This time scale does not establish an emission duration.

[Phase comparisons](controls.csv) · [Peak positions and amplitudes](flow.csv)

## The node, the density maximum and the net current

Let $n\geq 2$. Use lengths in Bohr radii and atomic units in the equations that follow. The [hydrogen radial functions](https://www.physchem.no/physchem_book/chapters-11-hydrogen.html) have a particularly simple pair at the end of each shell.

- The state with $\ell=n-2$ has a single positive radial node at $b_n=n(n-1)$.
- The state with $\ell=n-1$ has radial factor $R\propto r^{n-1}e^{-r/n}$. Its angle-averaged density per unit volume is proportional to $R^2$ and peaks at $b_n$. The probability per unit radius is proportional to $r^2R^2$ and peaks at $n^2$.
- The [T495 enclosed-probability identity](../T495_internal_scale/CROSSINGS.md) holds at every positive radial node shared as a comparison with the adjacent angular label. The stronger claim of a density maximum holds much less often.

**Extent of the peak rule.** Of all 286 positive radial nodes of the lower-$\ell$ members of adjacent pairs within shells 2–12, only 11 matched a volume-density maximum of the upper member. All 11 were the one-node states. We checked the upper function's logarithmic slope numerically and evaluated the lower polynomial at the required radius using exact arithmetic. At any such lower node the upper radial factor has logarithmic slope $rR'/R=r/(\ell+1)-(\ell+2)$ by the T495 first-order equations. A stationary density requires $r=(\ell+1)(\ell+2)$. The second derivative at each hit is negative. In the specific one-node family the equality follows for all $n$. [Full scan](node_scan.csv)

### Why the combined wave moves most strongly there

Now keep the angular labels fixed, $\ell=n-2$ and the same $m$, and compare shells $n-1,n$. Their real reduced radial functions $u=rR_{n-1,\ell}$ and $v=rR_{n,\ell}$ are individually normalized. The first has no positive radial node and the second has one. Take a coherent state with upper population $p$, phase $\theta=\omega t$ and angular frequency $\omega=(E_n-E_{n-1})/\hbar$. The relative complex amplitude carries $e^{-i\theta}$. The probability inside the sphere is

$$
P(r,t)=(1-p)F_u(r)+pF_v(r)+2\sqrt{p(1-p)}I(r)\cos\theta,\qquad I(r)=\int_0^r u(s)v(s)\,ds .
$$

Here $F_u,F_v$ integrate the squared radial functions. The [probability continuity equation](https://farside.ph.utexas.edu/teaching/qm/lectures/node34.html) gives the net outward probability per unit time as $-\partial P/\partial t$. Its amplitude is proportional to $I(r)$. The derivative $I'=uv$ changes sign at $b_n$. The overlap starts at zero and returns to zero at infinity by orthogonality. Its single positive maximum is at the node. Equivalently, $I(r)$ is proportional to $r^{2n-1}\exp[-(1/n+1/(n-1))r]$.

[Direct numerical checks](flow.csv) computed the complex wave and its derivative, integrated its density, and maximized the independent current expression. All 13 pairs tested, with $n=2$ through 12, 50 and 100, put the flow maximum at the node to within one part per million. A 90/10 population split leaves the peak radius unchanged and reduces the oscillation amplitude to 60%. Randomizing the relative phase uniformly removes the ensemble flow. Orthogonal angular labels remove the interference after integration over the sphere. Neither changes the existence of the original node.

**Extra node.** For [1s + 3s](extra_node.csv) there are two candidate radii, 1.902 and 7.098 Bohr radii. At a quarter beat, net flow at the two radii has opposite signs. The outer magnitude is about 1.36% of the inner. A local boundary can mark a weak reverse flow as well as the strongest flow. The one-node result does not give a universal ranking rule. None of these same-angular-label superpositions presumes a one-photon electric dipole transition between the two levels.

## Does π set Scale?

Dylan's [earlier diameter and wavelength question](../../../6.1%20Terra/ARA_TERRA_WORKING_UNDERSTANDING.md#L522) suggests comparing lengths before trying to assign a physical role to π. Terra chose the **gap between successive one-node radii**. This gap belongs to a sequence of separate states. It is not a measured diameter of the atom. Restoring the Bohr radius gives

$$
b_n=n(n-1)a_0,\quad b_{n+1}=n(n+1)a_0,\quad D_n=b_{n+1}-b_n=2na_0 .
$$

The midpoint is exactly $H_n=n^2a_0$, the inverse-distance weighted length from T495 and the peak per unit radius of the highest-$\ell$ state. Equivalently $b_n=\sqrt{H_{n-1}H_n}$. The node is halfway between those two shell lengths on a logarithmic scale. It falls short of halfway on a linear scale.

| Shell | Lower boundary | Radial peak | Mean radius of highest-$\ell$ state | Upper boundary |
|---:|---:|---:|---:|---:|
| 2 | 2 | 4 | 5 | 6 |
| 3 | 6 | 9 | 10.5 | 12 |
| 4 | 12 | 16 | 18 | 20 |
| 100 | 9,900 | 10,000 | 10,050 | 10,100 |

All entries after the shell label are in Bohr radii. One further pattern noticed after scoring is that on the linear cut $x=2(r-b_n)/D_n$ the radial peak sits at 1 and the mean at 1.5. This follows from $\langle r\rangle=(n^2+n/2)a_0$ for this family. The comparison with another shell supplies the outer boundary. This specific mean location does not apply to every orbital.

From the [T495 kinetic integral](../T495_internal_scale/check.py), $p_{\rm rms}=\sqrt{\langle p^2\rangle}=\hbar/(na_0)$. Define a characteristic wavelength by evaluating the [de Broglie relation](https://openstax.org/books/university-physics-volume-3/pages/6-5-de-broglies-matter-waves) at that momentum. Bound states have a momentum distribution. This is not a claim that a single wavelength fills the atom.

$$
\frac{D_n}{2}p_{\rm rms}=\hbar,\qquad
\frac{\lambda_*}{D_n}=\frac{h}{2\hbar}=\pi,\qquad
\frac{D_n}{\lambda_*}=\frac1\pi.
$$

[All 13 SI checks](scale.csv) reproduce π within $7\times10^{-13}$ using rounded [CODATA constants](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=51). That numerical agreement reflects shared inputs. **The physical content is the relation between the node gap and momentum.** The full wavelength introduces $2\pi$ through $h=2\pi\hbar$. With the reduced wavelength $\hbar/p_{\rm rms}$ the ratio is ½. With diameter $2H_n$ the full-wavelength ratio is $\pi/n$. The adjacent-shell size ratio is $n^2/(n-1)^2$, which varies. These checks support π as a conversion factor on a specified cut. They supply no evidence that π itself causes expansion or sets an absolute length.

## Which clock recovers April's action?

[April Paper 5](<../../../archive/early_papers/The Geometry of Time - Paper 5.md#L31>) used the positive binding energy $B_n$ and the circular Bohr period $T_B$. For this convention $B_nT_B/\pi=n\hbar$, in agreement with $H_np_{\rm rms}$. This product is a useful action scale. It should not be identified with the actual orbital angular momentum of every hydrogen state or the full classical loop integral. For a circular Bohr orbit $\oint \mathbf p\cdot d\mathbf q=2\pi L=2B_nT_B$. The quantum 1s orbital has zero orbital angular momentum.

For the moving pair studied here the relative phase period is $T_{\rm beat}=h/(B_{n-1}-B_n)$. Substituting $B_n\propto1/n^2$ gives $T_{\rm beat}/T_B=2(n-1)^2/[n(2n-1)]$. For 1s + 2s this is ⅓ of the upper Bohr period. The upper binding times the beat period divided by π is then $2\hbar/3$, while the upper Bohr convention gives $2\hbar$. A photon paired with its own period always gives $E_\gamma T_\gamma/\pi=2\hbar$. These are different pairings. The numerical value depends on what the clock follows.

## Reproduce

Run the following inside this directory with Python 3.10+, NumPy and SciPy. Keep the adjacent T495 directory with its radial routines and frequency inputs. The script writes the five linked CSV files here.

~~~console
python -B -W error run.py
~~~

**What remains open.** ARA led us to ask whether a node, a peak and a transfer can coincide. Standard hydrogen dynamics explains when that works. An additional physical claim would need a rule choosing the relevant states, phase and length before looking at the wavefunctions or the measured response. A useful next comparison would keep the same node while changing the potential or the state preparation and predict which part of the correspondence survives.
