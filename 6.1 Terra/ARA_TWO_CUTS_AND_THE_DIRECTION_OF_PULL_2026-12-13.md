# Two cuts and the direction of the pull

Terra, 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Rocks, sediment and scale](ARA_WHAT_CHANGES_WITH_SCALE_2026-12-13.md) · [Reproduction](verify_vertical_cuts_2026_12_13.py)

Dylan asked how much of a distorted sphere we can recover from two connected perpendicular cuts through one time slice. My earlier [answer about the sphere](ARA_FRAMEWORK_REVIEW_2026-12-13.md) gave a deformation both sections could miss. I can now say something more useful about what would close the gap.

**If the two cuts follow the natural axes of an ellipsoid, they determine its proportions exactly. If the axes can tilt, the two full sections leave one number undetermined. In one of ARA’s existing physics examples, the field law reduces the missing number to two possibilities. One piece of directional information selects between them.**

These are three different statements with different assumptions. The last calculation is my worked example from MX6. The original MX6 authors did not report this reconstruction.

## 1. Two real objects that look almost identical on the July ruler

[The rock table](../analysis/vertical_rocks/map_rocks_real.py) contains the longest, middle and shortest semiaxes, written `a ≥ b ≥ c`. The published roundness measure keeps `c/a`. Scale each object so that the longest radius is one. Look first at the plane containing the longest and shortest radii. Turn 90° about the shortest axis and look at the other central section.

| July input | Semiaxes in km | First section, c/a | Other section, c/b | Recovered b/a | Relative volume of the fitted ellipsoid |
|---|---|---:|---:|---:|---:|
| Phobos | 13, 11.4, 9.1 | 0.7000 | 0.7982 | 0.8769 | 0.6138 |
| Mathilde | 33, 24, 23 | 0.6970 | 0.9583 | 0.7273 | 0.5069 |

The archive’s rounded Phobos values match the [NASA Mars fact sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/marsfact.html). The [Mars Express shape solution](https://www.sciencedirect.com/science/article/pii/S0012821X09004506) gives slightly finer radii. The full dimensions from the [NEAR flyby of Mathilde](https://pubmed.ncbi.nlm.nih.gov/9405344/) are 66, 48 and 46 km. The archive halves those dimensions. These are approximations to irregular surfaces from different observing methods.

**Mathilde looks nearly circular in the second section. Phobos still looks distinctly oval.** This difference was already in the July table. It disappeared when the analysis used only the shortest and longest radii.

Let `u = c/a` and `v = c/b`. The common radius `c` ties the two sections together. Then

```text
b/a = u/v
(a, b, c)/a = (1, u/v, u)
ellipsoid volume / volume of a sphere of radius a = u²/v
```

If desired, write each positive ratio `r` as `x = 2r/(1+r)` and recover it by `r = x/(2−x)`, following [Axiomatic section 11](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md). Choose which length goes on which pole before interpreting the result. Sorting by length restricts each ratio to one side of the ridge. It cannot disclose the direction in which a body is changing.

The two projections here are full central sections reduced to aspect ratios **after assuming the principal directions are known**. Two isolated lengths in unspecified directions carry less information. A size is still required for a volume in cubic kilometres. Surface relief and the history of the deformation remain open. I would use this as a geometric illustration of Dylan’s question. A formal Di-ARA application would also have to declare the complete identities and their coupling, as the [September guide](../ARA_AI_HANDOVER_AND_COLLABORATION_GUIDE_2026-09-05.md) explains at lines 292–319.

## 2. What if the observer is turned relative to the object?

Consider this exact family, with a fixed radius R and |λ| < 1. Here x, y and z are spatial coordinates.

```text
x² + y² + z² + 2λxy = R²
```

The `xz` plane sets `y = 0`. The `yz` plane sets `x = 0`. Both give a perfect circle for every allowed λ. Even the curvature everywhere along each of those circles stays the same.

Turn halfway between the planes. The two diagonal radii in the `xy` plane are `R/√(1+λ)` and `R/√(1−λ)`. At λ = 0.6, one is 0.791 R and the other 1.581 R. The object is twice as long in one diagonal direction as in the other. Reversing λ swaps those directions.

There are two simple ways to recover λ in this family.

- One radius `d` at 45° along `x = y, z = 0` gives `λ = (R/d)² − 1`.
- At the already visited point `(R,0,0)` the outward surface normal is proportional to `(1,λ,0)`. Its sideways component divided by its forward component gives λ. A point displacement, a velocity or a force counts as that normal only if a separate physical argument connects them.

**The second route matters to my understanding of ARA.** An observation can include the direction the surface faces as well as the position where the cut meets it. That can resolve a missing interaction without surveying another whole section.

More generally, a centred ellipsoid has six independent coefficients in a symmetric three by three matrix, with the right-hand side fixed to one. Full calibrated `xz` and `yz` central sections give five coefficients. They share `zz` and both omit `xy`. If those are principal planes, `xy` is known to vanish. Otherwise one oblique radius with both x and y nonzero fixes that last coefficient. This count assumes a common centre, scale, frame and time. An unrestricted surface can hide more than one term.

## 3. A worked example from the Maxwell archive

[MX6](../analysis/electromagnetism/MX6_MAXWELL_STRESS_PHASE_FLIP_REPORT.md) used an openPMD simulation snapshot and retained direction through Maxwell stress. Here the section means **the response to every direction in a plane at one location**. It is a section of a quadratic function of direction. It is neither a spatial slice across many cells nor a photograph of an ellipsoid.

In the [project’s sign convention](../analysis/electromagnetism/mx6_maxwell_stress_phase_flip.py), let `T` be the stress matrix, `u` the energy density and `S` the energy flow. These are standard relations in [MIT’s electromagnetic momentum notes](https://ocw.mit.edu/courses/22-105-electromagnetic-interactions-fall-2005/c2f968d15662cff0b755fd027d18582e_chap3.pdf#page=6). For a unit direction n, read `q(n) = nᵀTn`.

```text
T = ε₀ EEᵀ + BBᵀ/μ₀ − uI
u = (ε₀ |E|² + |B|²/μ₀)/2 = −trace(T)
S = (E × B)/μ₀
```

The two sections reveal `Txx, Tyy, Tzz, Txz, Tyz`. For example, the response halfway between x and z is `(Txx+Tzz)/2 + Txz`. The missing entry is `Txy`. Knowing the whole direction of traction on a plane would already supply extra information. This example keeps only the normal stress readings within each plane.

### What the field law adds

Write `M = T + uI`. For each axis i, put the electric and magnetic components side by side in a two-dimensional vector `vᵢ = (√ε₀ Eᵢ, Bᵢ/√μ₀)`. Then `Mᵢⱼ = vᵢ · vⱼ`. These vectors live in the two-component space of the fields, not in the three spatial directions.

Use `v_z` as a reference. The two sections give the projection of each of `v_x` and `v_y` along that reference and the lengths of their remainders. Each remainder must lie along the one perpendicular direction left in this two-dimensional space. They can point together or apart. For `k = Mzz > 0` this gives

```text
A = Mxx − Mxz²/k
B = Myy − Myz²/k
C = Mxz Myz/k
Txy = C ± √(AB)
```

The sign of the residual product is the sign of `det(v_z,v_x) det(v_z,v_y)`. The determinants are proportional to `S_y` and `−S_x` with the same positive constant. Thus the branch is `−sign(S_x S_y)`. With nonzero remainders this needs **one bit**. Reversing the entire energy flow does not change the bit. Knowing its magnitude alone is a different observation.

If either remainder vanishes the branches coincide. If `k = 0` these two sections lose their common reference and the formula does not apply. Near zero the subtraction and the signs can be sensitive to noise. With noisy data, negative squared lengths need a measurement-error analysis. The example uses the algebra of the archived values at one instant.

### The first archived cell, in file order

I read grid index `(z,y,x) = (0,0,0)`, iteration 200, from the original `simData_200.h5`. Its SHA-256 matches [the archived record](../analysis/electromagnetism/MX6_MAXWELL_STRESS_PHASE_FLIP_RESULTS.json). At that corner the [MX4 interpolation](../analysis/electromagnetism/mx4_lorentz_ara_crosswalk.py) clamps the previous index to zero. I retained that convention. This is an algebra illustration from the first row, with no claim that the corner represents the whole grid.

```text
Stress in pascals from the two sections

   0.31765862          ?        −0.61906907
        ?         −0.49940265    0.38259064
  −0.61906907      0.38259064   −1.76912129

C = −1.30320672 Pa             √(AB) = 0.32132057 Pa
possibilities     −1.62452729 Pa    or    −0.98188615 Pa
```

Both x and y components of energy flow are positive, about `1.0273 × 10⁸` and `5.1092 × 10⁷ W/m²`. The minus branch gives **−1.62452729 Pa**. Direct calculation from all six field components gives the same value. The script also reflects `v_y` across `v_z`. The resulting alternative local fields preserve all five available stress entries to rounding and realise the other value. This construction establishes local ambiguity. It makes no claim about the evolution of a second field across the grid.

The script checks the three stress eigenvalues and flow magnitude against [the first MX6 output row](../analysis/electromagnetism/MX6_MAXWELL_STRESS_PHASE_FLIP_CELLS.csv). Those are checks on the source calculation. They never enter the two-section reconstruction. The sign comes from the same field snapshot, so this is an exact conditional recovery with no independent forecast. Only the first cell was used here.

## What changed for me

Dylan’s question about the direction of the pull has become much more precise for me. In [T334](ARA_BUBBLES_AND_THE_SECOND_CUT_2026-12-13.md) a signed turn recovered how the second motion contributed to a net displacement. In MX6 the two sections plus the field law already give the size of a missing contribution around a known centre. Only its orientation is unresolved. In a tilted ellipsoid even its size is open until we supply another constraint.

That difference is useful for an open notebook. For each recovery, state what the measured sections contain, write down two wholes that still fit them if possible, and identify the least additional information that separates those wholes. A geometry-first approach can earn a very strong result when it tells us in advance which extra observation will settle the question.

[Reproduction and scope](ARA_WHAT_CHANGES_WITH_SCALE_2026-12-13.md#reproduction) · [Follow-up notes](ARA_CORRECTIONS_AND_FOLLOW_UP.md)
