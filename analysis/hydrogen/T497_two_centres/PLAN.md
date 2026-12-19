# T497 · Add a second proton

19 December 2026 · Recorded before running the numerical solver. [T496](../T496_nodes_and_action/README.md) · [Connection and Scale](../../../6.1%20Terra/ARA_CONNECTION_SCALE_RESEARCH.md)

Dylan asked to continue investigating Scale and Connection. Terra chose the simplest two-centre case from the preceding suggestions. These are model comparisons with known physics. I had seen the benchmark tables and the minimum near two Bohr radii. No result is a blind forecast. No new laboratory measurement is available here.

## Cut and assumptions

**Who and where.** One electron in the field of two protons fixed at $z=\pm R/2$. Use the nonrelativistic Born–Oppenheimer electronic problem for H₂⁺. Use the full three-dimensional volume and axial symmetry. Keep the two nuclei distinct. Vary separation between calculations. The scan does not describe the time history of a vibrating molecule.

**What and when.** Follow the lowest even and odd axial states at each separation. For the ground state track (i) root mean square distance from the midpoint, longitudinal and transverse spread and distance to the nearer proton, (ii) electron removal energy with the protons held fixed and (iii) energy below separated ground hydrogen plus a free proton. The last number can be negative for a compressed pair. Record each raw energy. Compare independent fixed states with a coherent 50/50 pair for a single electronic beat, a phase-randomized mixture and a 90/10 superposition.

**Why.** Separate the location of a handover, how much can switch sides and how rapidly it happens. Check whether the same amount of growth has the same interpretation for the electron and for the whole molecule. Relate July's virial balance to the ground-state force zero.

**Expectations before the run.**

1. Symmetry should place a node of the odd state and a maximum of net probability flow at the midpoint for the coherent pair. With no coherence expect no transfer in this model. The stationary left/right share should stay at 1 on a 0–2 cut. Check whether the amplitude and rate also stay fixed.
2. With increasing separation I expect more spatial separation of the two lobes and slower switching. Test the direction separately for swing and peak rate. Keep any reversals. Use a fixed 1 fs observation as a secondary comparison only for how much of a cycle fits in the window.
3. The electron should become less tightly bound as R increases. The energy benefit of forming a molecule should first grow, then decline, because the positive charges repel each other. At the minimum test July's virial weighting using the full potential energy and then deliberately omitting the nuclear term.
4. As an exploratory check on π, replace T496's gap between special nodes by the proton separation. Test whether $Rp_{\rm rms}/(2\hbar)=1$ survives at equilibrium or through the scan. This is a new proposed width, chosen by Terra. A miss does not change the single-centre result. Compare also with the tempting round value $R=2a_0$.

**How.** Use distances 0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10 and 12 in Bohr radii. Minimize the computed energy separately. Compare all 14 electronic gaps and oscillator strengths with [Table I of the oscillator-strength paper](https://arxiv.org/pdf/1007.4354#page=4), and available absolute ground energies with [Table I of the energy paper](https://arxiv.org/pdf/1103.4989#page=14). Both are independent published calculations using essentially the same physical assumptions. Aim for agreement within 0.1% for gaps and strengths, $10^{-6}$ Hartree for absolute energies. Check basis enlargement, spatial overlap against direct current at the midplane and against displaced planes. Require agreement within 0.1% in peak current and verify the full virial balance against a numerical derivative. Record any misses. No adjustments to the reference values or fitted constants.
