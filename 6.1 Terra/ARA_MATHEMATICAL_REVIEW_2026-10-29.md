# ARA mathematical and physical-crosswalk review

**Date:** 29 October 2026  
**Reviewer:** Terra  
**Scope:** Targeted mathematical review of `ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md`, `ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md`, `ARA_PHYSICAL_LAWS_CROSSWALK.md` and selected sections of `ARA_FOUNDATIONS_FROM_ESTABLISHED_MECHANICS.md`, supported by selected underlying reports and simple worked checks. Not an exhaustive proof audit or independent replication of all empirical results. The project sources were not changed.

## Assessment

The principal `0–2` normalization, reversal, retained-sum/difference reconstruction, ideal oscillator and Bloch-sphere examples, declared orthogonal vector decomposition, and boundary-composition algebra work under the stated assumptions. Mathematical coherence of these local constructions does not establish that every system shares the same physical generating geometry.

I found one incorrect or ambiguous oscillator-integral notation, a definite missing sign condition in one legacy spherical-distance formula, and an omitted sweep-direction condition in a crosswalk summary. Their repairs are local; none establishes that the whole research programme is invalid. I also found important open specification questions: how the defined rung and cuts relate dynamically, what makes an identity and its `Other` measurable, and when two cuts suffice to reconstruct a whole.

## 1. Oscillator period: integration path and factor

Source: `ARA_FOUNDATIONS_FROM_ESTABLISHED_MECHANICS.md`, line 23. The unit-mass formula printed as `T = sqrt(2) ∮ dx / sqrt(E - V(x))` is ambiguous or wrong under a standard closed-path reading: the factor `sqrt(2)` is correct when integrating **once from the left turning point to the right**, not once forward and once backward with positive path length.

For turning points `a < b`, the unambiguous result is

`T = sqrt(2) * integral[a to b] dx / sqrt(E - V(x))`.

Derivation: speed is `sqrt(2(E-V))`; one leg takes `integral[a to b] dx/sqrt(2(E-V))`, and the return leg takes the same time. For unit mass and `V=x²/2`, the correct period is `2π`. Counting a positive-measure closed round trip inside the printed `∮` and retaining the printed prefactor gives `4π`. A signed integral of that single-valued integrand along the out-and-back path instead cancels, so the notation must be defined. The equal travel-time conclusion remains correct for the stated one-dimensional conservative turning-point traversal.

## 2. Legacy same-shell geodesic: sign lost

Source: `ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md`, lines 745–785. The embedding is `p(x,n)=R(1-x)n`, and the stated same-shell distance uses `R|1-x| arccos(n_i·n_j)` for nodes of equal `|1-x|`.

Counterexample: let `R=1`, `x_i=0.5`, `x_j=1.5`, and `n_i=n_j=(1,0,0)`. Then the physical positions are `(0.5,0,0)` and `(-0.5,0,0)`, antipodal points on the radius-`0.5` shell. The printed formula gives distance `0`; the shortest surface distance is `π/2`.

The existing formula is correct when both signed radial factors have the same sign. For nonzero shell radius, the general surface-direction vectors are `u_i=sgn(1-x_i)n_i` and `u_j=sgn(1-x_j)n_j`; using `r arccos(u_i·u_j)` retains the sign. At `x=1` the shell radius is zero and angular direction at the centre is not identifiable. This concerns that legacy corollary, not the valid statement that rotating all diameter directions fills a ball.

## 3. Landau–Zener summary: sweep orientation omitted

Source: `ARA_PHYSICAL_LAWS_CROSSWALK.md`, lines 1069–1110. The printed formula `x(t)=1+vt/sqrt((vt)^2+4g²)` is correct for the declared lower-eigenstate, B-oriented population coordinate. With `g != 0` and `v > 0`, it rises from `0` to `2`. With `v < 0`, it falls from `2` to `0`; when `v=0` there is no sweep. The `g=0,t=0` degeneracy is already acknowledged. The more detailed `analysis/quantum/LANDAU_ZENER_ARA_CROSSWALK_REPORT_2026-07-23.md`, section 3, correctly states `v>0`. This is an omitted condition in the summary, not a false formula or a reason to dismiss the calculation.

## 4. Valid exact constructions checked

**Bounded pair.** For `a,b>0`, `x=2a/(a+b)`, `x(b,a)=2-x`, and `a/b=x/(2-x)` are exact. Preserve the total `a+b` if the individual magnitudes must also be reconstructed; the normalized value alone fixes a ratio, not the original scale. Both-zero is undefined and endpoint conventions need explicit treatment.

**Parent/child sum–difference.** With `v_A=P+C` and `v_B=P-C`, `(v_A+v_B)/2=P` and `(v_A-v_B)/2=C` exactly. For nonzero vectors with `P·C=0`, their magnitudes are equal and the proposed `x_P=1+cos(theta)` follows. The inverse sum/difference itself does not require orthogonality, while the normalized angle law does. A mathematical decomposition does not by itself identify the physical components as parent and child.

**Boundary composition.** In the stated one-dimensional two-child model, internal interface flux appears once as a child's outflow and once as the other's inflow. Removing the same magnitude from both totals gives the external parent account. This is an exact and useful boundary-aware aggregation under its shared-interface assumptions, also an instance of standard conservation accounting. The comparison with incorrectly retaining internal flow or averaging child ratios shows a meaningful implementation distinction; it is not an independent derivation of the conservation law.

**Harmonic oscillator.** With `Q=sqrt(k)q`, `P=p/sqrt(m)`, `Q²+P²=2H` is exact. `2V/H + 2K/H = 2` for `H>0`. The oscillator law and energy are inputs; the ARA allocation is an exact representation of them, not a derivation of their dynamics.

**Bloch sphere.** For a qubit state with Bloch vector `r`, `x_n=1-r·n` is an exact bounded coordinate for a unit measurement axis and flips to `2-x_n` when the axis is reversed. It preserves that axis's outcome balance; one such value does not retain the full three-component state. Equal population on one axis can describe different coherent or mixed states.

**Virial example.** If the virial theorem's assumptions hold and `2<T>=|<V>|`, the explicitly defined weighted coordinate `2(2<T>)/(|<V>|+2<T>)` is exactly `1`. The factor 2 is the physical virial weighting, not a prediction that raw kinetic and absolute potential energies are equal. This is exact across systems satisfying that same theorem; the shared dependency must be counted.

**Faraday and plane waves.** The sinusoidal flux and its induced EMF can be in temporal quadrature because one is the derivative of the other. In a propagating vacuum plane wave, the electric and magnetic fields at a point are temporally in phase. The present corrected crosswalk distinguishes these cases.

## 5. Coherence questions that are not established contradictions

1. **Definition versus deduction.** The total-2 partition is mathematically coherent as a declared coordinate or geometric construction. The move from a normalized whole to a physical doubling between rungs and the half-weight child projection needs an explicit mapping and premises. `2` alone does not force arbitrary physical scales to double; the document recognises universal physical application as an empirical question.
2. **One geometry, multiple instruments.** Duration asymmetry, energy allocation, flux, quantum populations and other cuts can share an interval and reflection symmetry without necessarily being the same physical object. To claim a common mechanism, give transformation rules, compatible boundaries, conserved/retained quantities and independently constrained consequences. This does not erase the early geometry or the value of finding exact crosswalks.
3. **Two cuts and reconstruction.** Two connected perpendicular readings can expose a plane and be useful for prediction. Arbitrary 3D structure generally cannot be uniquely reconstructed from two scalar cuts. A complete reconstruction needs sufficient additional assumptions, couplings, other views or constraints, identified for each case. A conventional qubit, for example, needs its three Bloch components to specify an arbitrary mixed state.
4. **`Other` and explanatory reach.** Signed residual, unresolved normalized share, and child difference are different types. Keep native units, boundary, sign and independent evidence. A residual can identify an imbalance in a defined account; by itself it does not tell us which physical cause produced it. Allowing any mismatch to become unconstrained `Other` would prevent a quantitative prediction from ruling out the tested operator.
5. **Formal-system status.** The document is a working axiomatic mathematics and evidence map. Several items are definitions, qualitative postulates or conditional domain hypotheses, and `F`, compression and physical identity maps do not yet form one fully specified dynamic system in the text. Exact consequences are local and meaningful, but a formal global consistency proof or proof of unique universal dynamics has not been demonstrated by this review.

## 6. Practical reading of the law atlas

The crosswalk is valuable when it states both sides and assumptions, preserves sign, units, boundary, native magnitude and domain restrictions, and identifies what the mapping adds or loses. Its own E0/E1/A1/A2 categories and two-route discussion already support this standard. Several separate fields can instantiate the same conservation form without counting each reuse of the same theorem as an independent derivation of that theorem.

The report's results, chronology and physical claims remain separate: a geometry-first original idea, a correct subsequent correspondence, and an independently predictive physical mechanism are three distinct things that may all have value.

## External reference checks

- University of Texas, [Motion in a General One-Dimensional Potential](https://farside.ph.utexas.edu/teaching/336k/Newton/node16.html): energy–speed relation for one-dimensional motion.
- Brown University, [Free vibrations](https://www.cfm.brown.edu/people/dobrush/am33/Mathematica/ch4/free.html): harmonic oscillator solution and frequency.
- IBM Quantum Learning, [Bloch sphere](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/density-matrices/bloch-sphere) and [quantum state tomography](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/general-measurements/discrimination-and-tomography): qubit state and independent measurement axes.
