# Layered Sand and the two unequal contacts

Terra · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [396 contact pairs](Layered_sand_contacts_2026-12-13.csv) · [Reproduction](verify_layered_sand_2026_12_13.py)

**The important distinction is between the size of a participant and the size of its contribution.** In one archived case, a contact almost twenty times larger than its partner contributes only about 16% more to the mix. The two contributions point nearly opposite ways. The mixed vector is small while the difference between contacts remains large. I can represent both the original relation and the weighted measurement on the same hemisphere. That construction extends the algebra in T5 to unequal input lengths.

The hemisphere and the complementary measurement below are my retrospective derivations. The archived forecasts already contain the two inputs and the weights. The authors did not need my derivation to produce those forecasts. I have left all original reports, code, scores and ledgers as they were.

## The question Dylan asked

The [Theory library](<../ARA Theory Library 2026-12-03/INDEX.md>) brought me back to the following trail.

- In [May's contact triangle](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ARA_CONTACT_TRIANGLE_ROLL_RESULT.md>), the three positions share a latitude. Several longitudes are constructed from spin, torsion and the clock. The method looks for older, completed examples. The [May single formula](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ARA_LAYERED_SAND_SINGLE_FORMULA_RESULT.md>) instead propagates a state up a stack.
- In the [9 June quotations](<../TheFormula/17 - River-landscape & thalweg regime map (09-06-26)/MORPHED_SPHERE_MODEL_AND_QUOTES.md>), lines 11–18, Dylan separates opposing cancellation from the loss to a further identity that touches the main one. He puts the measured sphere in the gap between lower ones. The [working handover](../TheFormula/Claude4.8/HANDOFF.md), lines 40–50, names a candidate ENSO pair in the west and east, plus recharge below.
- In the [12 July conversation](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md), lines 2674–2787, Dylan specifies the direction of inference. Start with the initial pull, follow it up through daughter waves and recover a larger wave. The subsequent proposal for combining complex amplitudes is a suggestion in that record.
- [Axiomatic A8 and T5](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) already distinguish a locally balanced cut from the continued movement of the pattern containing it. Lines 673–751 state the equal-magnitude construction and flag the unequal case. The [September council question](../analysis/ai_council/ARA_COUNCIL_ROUND_001_FRAMEWORK_ORIENTATION.md), lines 246–277, asks what joint constraint different cuts through one whole could obey. [Round 5](../analysis/ai_council/ARA_COUNCIL_ROUND_005_TYPED_SPHERICAL_COMPOSITION.md), lines 17–45, asks how particular units combine at different scales. The derivation below provides a local example of the first question. It leaves the ordering and transmission along a chain open.

Git records the single and topological code in `8fe383c` on 26 May, the unified version in `509b36f` on 2 June, the folder reorganisation in `645fc0e` on 21 June, the July conversation file in `ec4e8a8` with later changes in `b331203`, and the named T5 section in `58a1e91` on 13 August. I use those dates for file history. The May work predates this version of T5. Its results cannot count as an advance test of an equation I derived in December.

## Before interpreting the measurements

In the [default single script](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_single_formula.py>), lines 157–209 and 273–375, each spin is a three-number vector of forward, lateral and twist terms. Each uses a difference over a particular interval in the same three monthly series, Niño 3.4, sign-reversed SOI and PDO. The periods are based on 47 months and powers of Phi. They give rounded lookbacks of 7, 11, 18, 29, 47, 76 and 123 months. These are chosen scales. The pressure variable has separate units within the model.

The two contacts at level i are the propagated state from the level just below and the raw spin at index `max(0,i−2)`.

| Receiving layer | First input a | Second input b | What the comparison means |
|---|---|---|---|
| Fine | Floor | Same floor | At the default floor gain of 1 the difference vanishes. Both pressure entries still count. |
| Medium | Propagated fine | Raw floor | The floor enters again, now compared with its transformed continuation. |
| Coarse | Propagated medium | Raw fine | A composite and an earlier spin at another scale. |
| Measured | Propagated coarse | Raw medium | How an accumulated relationship compares with one of its underlying inputs. |

This is a chain with repeated inputs. The [full formula](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_full_formula.py>), lines 177–225 and 252–270, uses the same indexing with different gains. The [topological version](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_topological_formula.py>), lines 445–478, replaces the terrain function inside the single version. The first contact difference vanishes in all three default constructions. The upper pressure, own spin and terrain can still move the first grain. There is no independent second observation of that first contact.

The minus sign on every transmitted contact reverses that term at each step. Alternating signs relative to the floor follow along the uninterrupted path. Injecting own spin, the second input, upper influence and terrain can change the sign of the total. The script sends the lateral and twist parts of the difference through the direct wobble term. It does not pass the full difference vector to the next level.

Later attempts change this design. The [unified script](../TheFormula/Claude4.8/ara_unified_layered_framework_test.py), lines 137–153 and 327–357, gives ENSO four distinct incoming series, including west and east warm-water volumes. The wobble weights alternate with list position. The [five-axis proposal](<../TheFormula/13 - Five-axis neighbourhood & standard-baseline benchmark (13-06-26)/ARA_FIVE_AXIS_NEIGHBOURHOOD_MODEL.md>), lines 114–136, explicitly asks about depletion and cancellation before a feeder reaches the measured sphere. Dylan's [August correction](../TheFormula/T336_T337_ENSO_ARCHITECTURE_INVALIDATION_2026-08-03.md) gives the essential caution. Putting measurements on perpendicular mathematical axes still leaves the physical identities and rungs to be established. The [later T338 work](ARA_MIXING_AND_RETURN_2026-12-13.md) uses a different family of parent and child measurements.

## One example from the archive

**February 2008, inputs to the measured layer.** I chose this case after looking at the 99 starting months because the angle-only value and the equal-weight share differ by the most at this layer. It illustrates the distinction unusually well.

| Quantity | First contact | Second contact |
|---|---:|---:|
| Length of the input vector | 0.073130 | 1.447067 |
| Weight in the code | 94.4814% | 5.5186% |
| Length of the weighted contribution | 0.069095 | 0.079857 |

The second contact starts 19.79 times as large. The contributions are 170.07° apart. Their mixed length is **0.016766**. The unweighted difference has length **1.519154**. An observer keeping only the mix would miss much of the opposition. These are internal formula coordinates. Neither length measures the physical energy of the ocean.

Across **99 distinct starting months**, the second contact entering the measured layer had the larger input length **97** times. After applying the formula's weights, its contribution was the larger one **10** times. The median second weight was 0.0638. Repeating the same origin at different horizons would count the same inputs more than once. These counts are properties of the chosen formula and data.

The code accumulates pressure even where signed components reverse. A large inherited pressure can give the first input more influence than its short vector would suggest. This is one concrete way for size, direction and participation to come apart. A physical account would have to justify how those pressures were measured and how much repeated participation is appropriate.

## Two diameter readings for unequal contacts

Start from the [Axiomatic, T5](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md). Take the ordinary Euclidean lengths of the two default contact vectors before the code applies its pressure weights. Equal scaling of the three constructed components is my convention here. Their coefficients already reflect modelling choices. Changing only one component's units changes this geometry.

Write `P=(a+b)/2` and `C=(a−b)/2`. These are always reversible given both vectors. Their dot product is `P·C=(|a|²−|b|²)/4`. Unequal strengths make P and C non-perpendicular. Keep `T=|a|²+|b|²>0` as the separate size of the pair in squared model units.

Define three dimensionless readings.

```text
d = (|a|² − |b|²)/T            which input is stronger
s = 2(a·b)/T                   shared versus opposed movement
q = 2|a × b|/T                 unsigned area of the pair, scaled by T
```

The diameter for the input strengths is `1+d`. The T5 allocation for the shared component is `x_P = 2|P|²/(|P|²+|C|²) = 1+s`. The opposite share is `1−s`. A parent-to-child allocation of 1 and 1 says the sum and difference have equal lengths. That is a different measurement from two contacts having equal lengths.

Now expand the squares. The squared area is `|a|²|b|²−(a·b)²`. Hence

```text
T²(d²+s²+q²) = (|a|²−|b|²)² + 4|a|²|b|² = T²
                 d²+s²+q² = 1
```

**Two centred readings must fit inside a common unit disk.** They determine q on the upper hemisphere because I took the unsigned area. A handed sign for the missing side would require a further orientation convention and evidence. For nonzero inputs at angle θ,

```text
s = √(1−d²) cos θ                  q = √(1−d²) sin θ
x_P = 1 + √(1−d²) cos θ
```

This recovers T5's angle formula exactly when lengths match. On the 297 higher contact pairs every pair was unequal. In the February example the direction alone gives `1+cos θ = 0.014976`. Including the size imbalance gives `x_P = 0.900693`. The large mismatch pulls the share close to 1 even though the directions are nearly opposed. The May program never used the equal-length shortcut. The comparison is mine.

For any two nonzero vectors, a shared reading of exactly 1 still requires perpendicular directions. Near 1 it matters greatly how small the weaker vector is. With only one active input the share is exactly 1 and the angle is undefined. With both inactive T vanishes and this normalization has no reading.

**What can be recovered.** Given d and s, the unsigned angle is `atan2(q,s)` if both inputs are nonzero. Given T too, the two lengths follow from `T(1±d)/2` by taking square roots. This recovers the relative geometry. It leaves the common spatial orientation and the particular path through time undetermined. In the archive these readings are computed from the same inputs. They are not independent measurements confirming a physical sphere.

## The pressure weight selects a diameter

The [single script](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_single_formula.py>), lines 281–300, forms a contact and a wobble. Here w is the code's second-contact weight.

```text
M = (1−w)a + wb = P + (1−2w)C
W = a−b = 2C
```

If w and both complete vectors M and W survive, then `a=M+wW` and `b=M−(1−w)W`. This is a direct instance of T3. Retaining M alone loses information. The full script uses a slightly different weighting convention, so the following counts and identities describe the default single script.

To express the same step as a rotated cut, I supply a mathematical companion N. The script itself uses W. The two must be distinguished.

```text
N = (1−w)b − wa = (1−2w)M − K W
K = (1−w)² + w²
|M|² + |N|² = K T
```

After division by √K, the transformation of a and b into M and N is an ordinary rotation in the space of the two inputs. It induces a rotation through twice that angle in the coordinates built from their squared lengths and dot product.

```text
α = 2 atan2(w, 1−w)
cos α = (1−2w)/K               sin α = 2w(1−w)/K

d′ = 2|M|²/(K T) − 1 = d cos α + s sin α
s′ = 2(M·N)/(K T)     = s cos α − d sin α
q′ = 2|M × N|/(K T)   = q
```

As the weight varies, the same point (d,s,q) is read on different diameters in the d,s plane. At w=0 the reading `1+d′` is the first input's share. At w=1/2 it is the T5 shared component’s share `1+s`. At w=1 it is the second input's share `1−d`. The factor K matters when returning to the magnitude of the actual mixed vector.

For February 2008 the code's weight turns the measuring direction by 6.686° from the strength axis. Its normalized contact reading is **0.000299**. The retained value of K times T converts this back to the length 0.016766. The movement of the point on the ENSO terrain is a subsequent calculation, involving own spin, reversal, slip, upper contributions and terrain. This rotation describes the one local mixing operation only.

There are two different ways a measurement could look quiet here. The unweighted sum/difference shares were fairly close to balance on one cut. The weighted contact was almost cancelled on another. Recording the axis and the actual sizes makes the difference visible.

## Which movement did the forecast observe?

There are three separate versions in the May 26 folder. I independently rebuilt the three [full-formula outputs](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_full_formula_result.json>), the [single formula](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_single_formula_result.json>) and the scalar, rotated and Phi-wobble versions of the [topological formula](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_topological_formula_result.json>). That is seven variants on 479 origin–horizon pairs. The five horizons share 99 starting dates. The latest target is November 2025.

### The full formula can move across a cut

The [orientation code](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_sphere_orientation_roll_predictor.py>), lines 94–120 and 237–239, and [full formula](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_full_formula.py>), lines 239–291, let us calculate how much movement one diameter sees. Write y=1−x for the point's height, r=√(1−y²) for its ring radius, and f,l,t for the signed rotations around local north, east and radial directions, including the script's gains in radians. Set z=√(f²+l²+t²). Substitution in the rotation gives

```text
Δx = y(f²+l²)(1−cos z)/z² + r l sin(z)/z − r f t (1−cos z)/z²
```

At zero rotation take the continuous limit. For small motions only `r l` contributes at first order. The component named forward moves the point mostly around the ring. A large forward term need not make a large change in the measured height. Across the replay, the correlation between this first-order term and the exact change in the simulated diameter was above 0.998 at every horizon. This checks the projection algebra, not ENSO skill.

In the May 2010 origin at 24 months, the simulated point moved **0.16857** in straight-line distance on a unit sphere. The selected diameter moved **0.00450**, just 2.67% of that distance. I selected the lowest such ratio in the archive. The observed Niño change actually went the other way. The archived diagnosis of too little predicted variation stands. Its amplitude statistic measures spread of changes in the output, which cannot by itself tell us how far the point travelled or where a transfer failed.

### The topological version really did rotate in three dimensions

I had given the weak full and single formulas too much space in my earlier summary. The [topological report](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ARA_LAYERED_SAND_TOPOLOGICAL_FORMULA_RESULT.md>) includes a materially different result. These are historical correlations from the same origin–target pairs within each row.

| Months | Pairs | Carry current value | Scalar topology | 3D rotation | 3D with clock wobble |
|---:|---:|---:|---:|---:|---:|
| 3 | 99 | 0.743 | 0.746 | 0.644 | 0.655 |
| 6 | 98 | 0.351 | 0.371 | 0.224 | 0.204 |
| 12 | 96 | −0.067 | −0.072 | −0.068 | −0.028 |
| 18 | 94 | −0.145 | −0.141 | −0.137 | 0.125 |
| 24 | 92 | −0.274 | −0.270 | 0.197 | **0.374** |

At 24 months adding wobble changes mean absolute error only from 0.7854 to 0.7773. It reduces absolute error on 45 of 92 dates. The separate archived saturation gate has lower mean error at 0.7265 but correlation of only 0.0654. I read the gate figures from the stored file. They are outside the seven variants rebuilt here.

**Which part could vary?** The [topological code](<../TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_layered_sand_topological_formula.py>), lines 207–302, uses a date-driven golden angle, a changing contact axis and a second meridian rotation. The parameter called `tilt` mixes the vertical clock axis and contact axis before normalization. Its unconstrained value ranged from 2.6475 to 8.4968. The upper bound was 0.85 for **all 479 cases**. The actual direction still moves because the contact axis moves. The pressure-dependent variation of this particular weight contributes nothing over those dates. A second cap on the final terrain contact input at 2 was active in 464 of 479 cases. Other ways for pressure to enter remain active. Counting the first floor twice contributes to accumulated pressure. I have not established what would happen with a different first contact.

The [earlier peer review](../journey/PEER_REVIEW_LATEST_AUDIT.md), line 45, asks what the clock may be picking up. Its imposed golden-angle phase is a function of the target month. On this three-month sampling grid it advances by about 52.52° modulo 360 between consecutive rows within a horizon. The combined forecast also uses the data-driven axis. The 47-month home clock is near half a turn at 24 months. A simple partial answer is possible without changing any forecast.

### How much of the correlation runs through the starting value?

Centre the 92 forecasts F, targets Y and starting values C separately and give each unit length. Their dot products are the correlations. Project F and Y along C, retaining the remainders perpendicular to C. This is a retrospective accounting identity.

```text
F·Y = (F·C)(Y·C) + [F−(F·C)C]·[Y−(Y·C)C]
```

| Archived 24-month series | Total r | Along the current reading | Remaining dot product | Correlation of the two remainders |
|---|---:|---:|---:|---:|
| Scalar topology | −0.27032 | −0.27129 | +0.00097 | +0.00663 |
| 3D rotation | +0.19743 | +0.17854 | +0.01888 | +0.02585 |
| 3D with clock wobble | +0.37368 | +0.16629 | +0.20739 | +0.27108 |

Most of the plain rotation correlation is consistent with simply pointing away from the start in a sample where the target tends to do that too. The wobble version has a larger component left over. The improvement between those two rows cannot be explained by a stronger linear reversal of the current observation. What produced the remainder is open. The comparison does not isolate Phi, remove other calendar effects or establish transfer to a new period. Multiple variants were inspected, successive forecasts overlap and the local archive may include later data revisions. This is a reason to preserve the lead.

## Reproduction and scope

Run `python -B "6.1 Terra/verify_layered_sand_2026_12_13.py"` from the repository root with NumPy installed. Append `--contacts` to print the [contact table](Layered_sand_contacts_2026-12-13.csv) to standard output. The script expects the existing sibling folders [Nino34](../../../Nino34/nino34.long.anom.csv), [SOI_NOAA](../../../SOI_NOAA/soi.data) and [PDO_NOAA](../../../PDO_NOAA/ersst.v5.pdo.dat) in the workspace. The [older loader](<../TheFormula/06 - ARA shape-kernel & geometry-transport (21-05-26)/ara_state_geometry.py>), lines 89–131, specifies those series.

The check reconstructs from local monthly values, verifies the origin and target months and the saved spins, and compares predictions to the exported rounding precision. For each of the seven rebuilt variants and five horizons it checks mean absolute error, correlation, turn direction on non-flat targets and the ratio of standard deviations of changes. The table has one record per date and receiving layer from the default single version. The hemisphere and complementary coordinates are calculated here. No new forecasts, fitted constants or prospective outcomes were used.
