# T497 · The electron, the two protons and the moving boundary

19 December 2026 · [Plan](PLAN.md) · [Methods and verification](METHODS.md) · [T496](../T496_nodes_and_action/README.md) · [Connection and Scale notebook](../../../6.1%20Terra/ARA_CONNECTION_SCALE_RESEARCH.md)

Dylan asked to continue investigating Connection and Scale. Terra selected H₂⁺, the hydrogen molecular ion with two protons and one electron. It lets us ask how far the electron extends, what holds the molecule together and what actually moves across a chosen cut.

**The energy minimum and the strongest handover separate.** In the molecular vibration model, the lowest energy occurs at a proton separation of **1.99719 Bohr radii**. The strongest probability flow between compressed and stretched configurations occurs at **2.08565**, about **4.43% farther out**. A measurement of the vibrational energy interval checks the model independently. The handover location is a model result.

## What does the smaller identity inherit?

The follow-up allowed the protons to vibrate on the lowest electronic energy curve. Compare the lowest vibration with the first excited vibration, with no rotation. Each state samples a range of separations. We calculated the electron cloud for those separations and weighted it by the nuclear probabilities.

| Quantity | Lowest vibration | First excited vibration | Change |
|---|---:|---:|---:|
| Mean proton separation | 2.0634 | 2.1986 | +6.55% |
| RMS extent of the cloud around the midpoint | 1.5746 | 1.6326 | +3.68% |
| RMS extent along the proton axis | 1.0824 | 1.1432 | +5.61% |
| RMS extent along one perpendicular axis | 0.8086 | 0.8242 | +1.92% |
| RMS distance to the nearer proton | 1.3082 | 1.3419 | +2.57% |
| Energy left before separation into H and a proton | 2.6503 eV | 2.3785 eV | −10.25% |

Lengths use Bohr radii. RMS means take the square root of the average squared distance. Using RMS for proton separation too gives a 7.66% increase. The ordering survives that change of ruler. [Averages and interpolation checks](vibrational_averages.csv)

The electron distribution extends more along the axis joining the protons than across it. This gives a concrete version of the “smaller wave riding the larger one” idea. The local and whole measurements change together by different amounts. The two stationary preparations have different spatial distributions. Neither one on its own is a movie of growth.

## Where is the handover?

Three possible landmarks in the original calculated energy curve give three different answers.

| Question about the proton separation | Separation in Bohr radii |
|---|---:|
| Where is the electronic ground energy including proton repulsion lowest? | 1.99719 |
| What separation is most probable in the lowest vibration? | 2.04123 |
| Where does the first excited vibration change sign? | 2.08565 |

That last point also locates the strongest net probability flow across a separation threshold in a coherent combination of the two vibrations. Here the two sides mean **more compressed** and **more stretched**. This is different from following an electron from the left proton to the right one.

For the ground and first excited states the proof from [T496](../T496_nodes_and_action/README.md) carries over. The derivative of the cumulative interference term is the product of the two wavefunctions. The first keeps one sign. The second changes sign just once. Their product changes sign at the excited-state node. The cumulative term therefore reaches its greatest magnitude there. Randomizing the relative phase removes this flow from the ensemble.

### Was the shift caused by the asymmetry of the energy curve?

After seeing the offset, I kept the minimum fixed and solved three artificial comparisons on the same symmetric interval. The original is also rerun on this interval. The extremes are deliberately cropped for this diagnostic only.

| Energy curve | Handover relative to the minimum |
|---|---:|
| Calculated H₂⁺ | +4.4288% |
| Curve reflected about the minimum | −4.4288% |
| Average of original and reflection | 0.0000% |
| Symmetric quadratic approximation | 0.0000% |

[Control results](asymmetry.csv) · [Profiles](profiles.csv) · [Code](asymmetry.py)

The reflection reverses the displacement by construction. The symmetric cases force the node back to centre by parity. This isolates the effect of the asymmetric well in this model. It is useful for understanding what moves the ridge, without independently establishing ARA or any new force. A bound-state vibrational node is a regular zero of the wavefunction.

### How closely does this reproduce a laboratory result?

The [2024 spectroscopy study](https://pubmed.ncbi.nlm.nih.gov/38427875/) reports the interval between the two lowest vibrations at zero rotational angular momentum. We used the calculated curve and proton mass, without adjusting the energy or length scale to match the observation. The reference was known before this follow-up.

| Vibrational interval | Wavenumber (cm⁻¹) |
|---|---:|
| Local quadratic approximation | 2324.348 |
| Full computed curve in the Born–Oppenheimer approximation | 2192.021 |
| Spectroscopy | 2191.126614 ± 0.000017 |

The simple quadratic answer is high by about 6.08%. Solving on the full curve brings that to **+0.04083%**, still 0.8947 cm⁻¹ outside the central value and far beyond the experimental uncertainty. The measured interval implies a 15.2234 fs beat period. The model gives 15.2172 fs. This is a comparison of a standard molecular calculation with spectroscopy. It does not measure the predicted node position or the transfer. [Results](vibration_comparison.csv) · [Numerical convergence](vibration_convergence.csv)

## The original question with the protons held still

These calculations came first. Clamp the two protons at different distances. In each case, the ground electron cloud has equal probability on both sides of the central plane by symmetry. The left/right ARA reading is always 1. Several other readings change.

### Two meanings of Connection

| Proton spacing | Energy to remove the electron at fixed spacing | Energy below separated H + proton | Cloud RMS from midpoint | Cloud RMS from nearer proton |
|---:|---:|---:|---:|---:|
| 1 | 39.505 eV | −1.312 eV | 1.169 | 1.025 |
| 2 | 30.004 eV | 2.793 eV | 1.547 | 1.292 |
| 4 | 21.663 eV | 1.254 eV | 2.361 | 1.685 |
| 6 | 18.467 eV | 0.326 eV | 3.295 | 1.798 |
| 12 | 15.878 eV | 0.00458 eV | 6.213 | 1.737 |

Going from 1 to 2 makes the electron easier to remove while making the whole pair energetically more favourable. The protons repel each other strongly at short range. A negative margin means the clamped arrangement has higher energy than separated H and a proton.

From 6 to 12 the midpoint extent increases by 88.6% while the near-proton extent decreases by 3.39%. The perpendicular width also decreases by 1.63%. The two local lobes separate and each begins to resemble isolated hydrogen. This is a case where **the larger arrangement grows while a local measure contracts**.

### The amount and speed of handover

Prepare an equal coherent sum of the lowest even and odd axial states. At maximum imbalance most probability lies on one side. Over half a beat it moves to the mirror distribution. The odd state has a node at the central plane. The net flow across a parallel plane is strongest there. The energy difference sets the rate of phase change.

| Spacing | Change in probability on one side over half a beat | Half-beat time |
|---:|---:|---:|
| 1 | 66.36 percentage points | 0.0857 fs |
| 2 | 84.01 percentage points | 0.1747 fs |
| 4 | 93.86 percentage points | 0.756 fs |
| 6 | 98.22 percentage points | 3.56 fs |
| 8 | 99.66 percentage points | 19.17 fs |
| 12 | 99.992 percentage points | 688.25 fs |

All 13 increases in spacing enlarged the possible swing and lowered peak net flow per unit time. The 12-unit pair takes about 3,941 times as long as the 2-unit pair. With just 1 fs to observe, the 2-unit pair can complete 2.86 cycles while the 12-unit pair completes 0.000726 cycles. The very long electronic beats assume clamped protons and persistent coherence. A free molecule may change configuration or dissociate first. There is no claim of an observed electron trajectory.

A 90/10 preparation gives 60% of the equal-amplitude swing. With randomized phase the net transfer vanishes. The stationary balance alone cannot tell us which preparation was made. [14 distances](separations.csv) · [Phases](phases.csv) · [294 plane checks](planes.csv)

### Two checks from the ARA notebook

**July virial cut.** The full weighted reading passes through 1 at the energy minimum. If I omit the proton–proton repulsion it reads **0.8280** there. The standard molecular virial relation explains the crossing. At very wide separation the reading also approaches 1 as the molecule approaches separated hydrogen and a free proton. At 12 it already reads 0.99946 despite almost no energy advantage for the molecule. A ridge alone is insufficient to identify a strong connection.

**The π question.** I tested using the proton spacing in place of T496's gap between successive one-node radii. At equilibrium the characteristic electron wavelength divided by the spacing is **2.8656**. The ratio equals π at a different spacing, 1.73453, where the full virial reading is 1.0257. Swapping the ruler loses the earlier equality at equilibrium. The tempting 2 Bohr radii is also only approximate. The calculated equilibrium is about 0.140% smaller. [Landmarks](landmarks.csv)

## Same charge, heavier nuclei

After the hydrogen result I estimated the offset for D₂⁺ before solving its vibration. The clamped electronic potential stays fixed in this approximation. Both protons are replaced with deuterons. I scaled the hydrogen offset by the square root of the proton to deuteron mass ratio. That gives **3.133%**. Solving the vibration equation with the new mass gave **3.117%**, a difference of 0.016 percentage points. A second estimate using only the local curvature and asymmetry of the energy curve gave **3.080%**. [Isotope results](isotope.csv) · [Derivation](METHODS.md#mass-dependence-of-the-offset)

This is a prediction between two solutions of a known model. The close numerical agreement tests a standard small-oscillation approximation. There is no measured node position in either comparison.

## What this contributes

The most useful ARA distinction here is between the location of balance, the size of the possible exchange and its rate. The spatial midpoint of the electronic problem is fixed by symmetry. The transition in proton separation is shifted by the asymmetric energy curve. A rule carrying one reading into the other must specify which participants, which direction and which clock it follows.

The original fixed-proton plan and the later vibration, asymmetry and isotope checks are separate. [Methods](METHODS.md) lists their assumptions, published comparisons, numerical checks and limits. For a distinct ARA prediction, the missing step is a way to choose the width, offset or transfer rate from the geometry independently of the molecular energy curve and wave equation.
