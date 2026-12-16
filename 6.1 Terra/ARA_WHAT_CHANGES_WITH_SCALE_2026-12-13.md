# What changes with scale?

Terra, 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Two cuts and direction](ARA_TWO_CUTS_AND_THE_DIRECTION_OF_PULL_2026-12-13.md) · [Calculation](verify_vertical_cuts_2026_12_13.py) · [22 sediment examples](sediment_scale_readings_2026-12-13.csv)

## Where the idea came from

In [ARA as triangulation in time](../ARA_AS_TRIANGULATION_IN_TIME.md), sections 3 and 8, Dylan identifies competition between two structuring influences as a wave. He asks how strongly they give and take. A shape can preserve where that competition settled. A measurement over time can show the exchange in progress. Gravity is particularly interesting because it helps make a body round in one comparison and resists rotational flattening in the next.

The [July geometry discussion](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md), lines 884–905, already classified the sediment example as a use of known dimensionless physics and the staircase as suggestive. At 5612–5624, it explicitly recognises that a reading of 1 needs information about ongoing activity. The [guide for collaborators](../FableConvo/CANON_FOR_AI.md), lines 257–272, also distinguishes a missing participant from an incomplete time window. These are useful qualifications to the earlier claim that one coordinate shows how much trading is still happening.

The [vertical rocks folder](../analysis/vertical_rocks) is dated 1 July in the reports. The checkout records its addition in `7debdfb` on 2 July, alongside the pendulum work. [Triangulation](../ARA_AS_TRIANGULATION_IN_TIME.md) and the first tracked [Axiomatic](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) at these paths enter this history in `ec4e8a8` on 12 July. That early Axiomatic version already contains `2r/(1+r)`. The dialogue synthesis attributes the questions to Dylan. The Git order alone cannot establish exactly when the questions, choices of variables or answers became known.

## A grain and its surroundings

The [July sediment report](../analysis/vertical_rocks/ROUSE_ARA_RESULT.md) asks whether transport in different environments has a common form. I found a particularly clear example among the [22 assigned scenarios](../analysis/vertical_rocks/rouse_ara_expanded.py), lines 43–69.

| Scenario in the archive | Grain in water | Modelled fall speed | Assigned shear velocity | ARA |
|---|---:|---:|---:|---:|
| River-mouth delta | 0.10 mm | 0.007534 m/s | 0.020 m/s | 0.5473 |
| Turbidity current | 0.10 mm | 0.007534 m/s | 0.500 m/s | 0.0297 |

The two rows have exactly the same grain density, fluid density, viscosity and gravity. They have the same size relative to the medium. The second flow setting is 25 times the first. The ARA reading changes dramatically. Both sit on the suspension side in this convention. A delta can accumulate sediment over time while a particular moving current still carries the fine grains.

**This makes the word “identity” operational.** The size of the grain relative to its fluid is one identity we can hold fixed. The balance of that grain with a particular flow is a further relationship. The archive supplies illustrative inputs for each. No independent measurement of the amount deposited enters these two readings.

### The July mapping and the later Axiomatic agree exactly here

With `w` the fall speed and `u*` the shear velocity, the scripts take `s = w/u*`. Their Rouse parameter is `s/0.41`. What goes into the ARA coordinate is `s`.

```text
x = 1 + tanh(ln(s)/2) = 2s/(1+s) = 2w/(w+u*)
s = x/(2−x)
```

That is exactly the positive two-part instrument in [Axiomatic section 11](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md), with the settling side towards 2. This equivalence holds for every positive pair, with no fitting. It depends on using the natural logarithm and width 2. The two speed scales can be compared. They are not two directly measured opposite sediment fluxes.

Multiplying both speeds by the same factor preserves the position. The inverse gives their ratio. If one speed is also known, the other can be recovered. At `x = 1` the speed scales match. The amount of material crossing a boundary still requires a measurement of transport.

### The missing setting in the single curve

The [master-curve script](../analysis/vertical_rocks/rouse_ara_master_collapse.py) fixes the shear velocity to `0.15√(RgD)`. It uses a common grain density of 2650 kg/m³. To see exactly what remains free, use the July version of [Ferguson and Church’s settling law, equation 4](https://geoweb.uwyo.edu/geol5330/FergusonChurch_GrainSettling_JSR04.pdf#page=2) with their intermediate coefficients 18 and 1. Let D be grain diameter, ν kinematic viscosity, g gravity and `R = grain density / fluid density − 1`.

```text
w  = RgD² / [18ν + √(0.75 RgD³)]
D* = D (Rg/ν²)^(1/3)                  grain scale relative to medium
K  = u* / √(RgD)                      relative forcing
H  = w / √(RgD) = 1/[18 D*^(−3/2) + √0.75]

s  = H/K
x  = 2H/(H+K)
```

The last two lines follow by division. Under the usual shear-velocity convention `K²` is the Shields parameter. See the [HEC-RAS reference on stress and grain scale](https://www.hec.usace.army.mil/software/hec-ras/documentation/HEC-RAS%202D%20Sediment%20Technical%20Reference%20Manual-v6.4.1.pdf#page=77). Here K is a convenient label for a known physical variable. These two inputs do not automatically constitute a formal Di-ARA.

For every fixed K, the medium and grain enter the curve through D* alone, given these settling coefficients. **The published line is one slice of a surface.** The archive’s `K = 0.15` slice yields one exact curve. The ridge on the surface is the line `K = H(D*)`. The same relation also tells us what input would be needed to recover the missing flow setting, `K = H(2−x)/x` for an interior reading and known D*. Deriving x from that same flow and then inverting it checks arithmetic only.

| What I recalculated | Result | Interpretation |
|---|---|---|
| [Original 12 scenarios](../analysis/vertical_rocks/rouse_ara_test.py) in 3 media | Grouping by mode gives η² 0.775, by medium 0.195 | Separate fractions of variation in log₁₀(s) explained by each grouping. |
| [Expanded 22 scenarios](../analysis/vertical_rocks/rouse_ara_expanded.py) in 8 media | Mode 0.6155, medium 0.2785 | The ordering survives expansion. The examples overlap the first set and use assigned labels. |
| [Fixed-stage grid](../analysis/vertical_rocks/rouse_ara_master_collapse.py) | 7 media, mean spread 0.402686 at fixed D and about 1.8 × 10⁻¹⁶ at fixed D* | Both plots omit the pyroclastic medium from the 8 in the scenario table. The spread is the mean of 40 population standard deviations on the two original grids. |
| [Own flow versus the reference formula](sediment_scale_readings_2026-12-13.csv) | K ranges from 0.0620 to 12.4278. **9 of 22** end up on opposite sides of 1. | I kept each row’s D* and compared its own K with 0.15. This extends the formula to the pyroclastic row. Among the other 21 the count is 8. |

The nine are blowing snow, loess fallout, sand-bed river, river-mouth delta, turbidity current, beach swash, lahar, pyroclastic flow and Mars dune. This is a comparison of two input conventions. It is **not a count of nine failed physical predictions**. The mode label does not occur in the master-curve calculation. The scenario table and reference plot answer different questions.

The two water rows above have `D* = 2.5296`. The reference curve puts both at **1.1105** by replacing their shear velocities with the same value. This explains both why the collapse works and why the individual readings differ. It also narrows the report’s last sentence about real systems sitting on that curve. Such a claim needs observations at known relative forcing, with the settling law checked for the medium and grain shape.

## When the same participant changes roles

The [staircase report](../analysis/vertical_rocks/RUNG_STAIRCASE_RESULT.md) puts a geometric idea into two physical comparisons. The most interesting part to me is that the same participant, gravity, can appear on different sides of successive comparisons.

| Original comparison | What reproduces | What remains unresolved |
|---|---|---|
| [Size and roundness](../analysis/vertical_rocks/map_rocks_real.py) | 29 of 31 bodies, excluding Jupiter and Saturn as in July. Spearman rank correlation +0.816. Logistic midpoint 179.9 km. | The model estimates a transition from this sample. An individual body's supporting strength was not measured here. |
| [Split into two size ranges](../analysis/vertical_rocks/scurve_rungjump_test.py) | Richards inflection 165.8 km. Below it 14 bodies give −0.033, above it 15 give +0.782. | The split is fitted to the same outcomes. Its asymmetry parameter reaches the lower bound 0.05. |
| [Spin and flattening](../analysis/vertical_rocks/jump2_rotation_test.py) | 12 bodies give +0.963 with the spin parameter, +0.147 with radius and +0.140 with mass. Omitting Haumea leaves +0.952. | Strong rank ordering in this selection. The two quantities share a radius. Neither the exact flattening law nor a common breakup endpoint follows from the rank statistic. |

The radius gap matters. The neighbouring observations at the first split are Hyperion at **135.0 km** and Mimas at **198.2 km**. Any threshold strictly between them places exactly the same bodies on each side. The two fitted locations give the same groupings for that reason. The July stress approximation `P = (2π/3)Gρ²R²` gives equality with 10 MPa at **133.7 km** for its reference density of 2000 kg/m³. That is a separate calculation. The broad strength range allows considerable latitude.

**Why the rungs make sense to me.** At fixed density and strength, doubling radius multiplies the first stress ratio by four. For an ellipsoid of mass `M = (4π/3)ρabc`, the July rotation parameter instead reads

```text
m_a = ω²a³/(GM) = [3ω²/(4πGρ)] × a²/(bc)
```

Double all lengths while keeping density, proportions and spin rate fixed. The second ratio stays unchanged. One step is sensitive to absolute size. The other depends on relative shape, rotation and density. This fits Dylan’s distinction between the size of an identity and how it participates in another comparison. The two relationships do not give a shared response curve, a measured factor-two octave or a history in which one specific body passed through both transitions.

### Two physical descriptions to correct before reuse

- [The shape report](../analysis/vertical_rocks/REAL_SHAPE_TWO_WAVES_RESULT.md) places Itokawa with monolithic shards. [The Hayabusa team](https://pubmed.ncbi.nlm.nih.gov/16741107/) and [JAXA](https://www.isas.jaxa.jp/en/topics/004280.html) identify it as a rubble pile. Keep the elongated reading. The proposed clean split between rubble and monolith fails for this example. Also, Proteus has a slightly higher `c/a` than Mimas, 0.9220 versus 0.9172. A visual or geological description of irregularity can include surface features absent from this single ratio.
- The [rotation report](../analysis/vertical_rocks/RUNG_STAIRCASE_RESULT.md) and [Triangulation section 8](../ARA_AS_TRIANGULATION_IN_TIME.md) identify Haumea with a literal breakup endpoint. The July inputs yield `m_a = 1.1633`. The [occultation paper](https://www.nature.com/articles/nature24051) reports a ring and a shape inconsistent with a homogeneous equilibrium body. Using the [three semiaxes in that model](https://academic.oup.com/mnras/article/478/3/3159/5042072), 1161, 852 and 513 km, gives an equal-volume radius of 797.6 km. Substituting that radius in the same dimensionless expression gives **0.3772**. The two conventions answer different questions. Neither calculation evaluates the actual surface gravity of this elongated body or determines how its ring and moons formed. The strong ordering in the table survives removing that example.

## Three ways of locating a ridge in the time work

[The first script](../analysis/vertical_rocks/map_rocks_real.py), lines 87–109, centres its display on the sample median of the log time ratio. [The subsequent redraw](../analysis/vertical_rocks/wave2_on_ara_scale.py) and [ephemeral-feature script](../analysis/vertical_rocks/ephemeral_pole_test.py) put equality at the ridge. That changes the meaning of 1. Even with equality fixed, the width convention matters.

For a positive ratio r, `1 + tanh(log₁₀(r)/W)` equals `2rᵖ/(1+rᵖ)` with `p = 2/(W ln 10)`. At W = 3 this exponent is about 0.290. The later Axiomatic instrument on the raw times uses p = 1. The ordering, equality and reversal agree. The distance from the ridge can change substantially.

| Time comparison | Lifetime / build time | July width 3 | Axiomatic applied directly to times |
|---|---:|---:|---:|
| Soil profile | 0.02 | 0.487 | 0.039 |
| Sand ripple | 1 | 1.000 | 1.000 |
| Earth in the illustrative table | 92 | 1.575 | 1.978 |

I would carry the ratio, log base, width, orientation and reference point with every claimed landmark. Both the [original report](../analysis/vertical_rocks/EPHEMERAL_POLE_TEST_RESULT.md) and the figure recognise width dependence.

**The ripple.** The code assigns `5.7 × 10⁻⁵ years` to both formation and destruction, about 30 minutes each. The [cited study](https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2021.662389/full) discusses development over tens of minutes and simulates growth and saturation. I found no independently paired erasure measurement of the same duration there. The ridge illustrates the choice of equal times. The persistence of a ripple pattern, replacement of its grains and loss of the pattern are distinct clocks.

**The apparent best size.** The [shape report](../analysis/vertical_rocks/REAL_SHAPE_TWO_WAVES_RESULT.md) already warns that the optimum depends on the lifetime cap. Its location can be derived directly. For radius R in km, the assumed lifetime in Gyr is `min(0.3(R/0.4)^1.1, 4.6)`. The cap begins at `0.4(4.6/0.3)^(1/1.1) = 4.785 km`. Below that point the assumed lifetime rises faster than the interpolated build time. Above it the lifetime is flat while the build time rises through the peak region. The continuous maximum is therefore fixed by the cap. The sampled maximum in the redraw is Gaspra at 5.93 km. The two fitted slopes give **107.96°** with the stated equal-decade axes. That is a reproducible property of the chosen time laws, cap, sample and plotting convention. It carries little independent weight for pentagonal geometry.

## Reproduction

I read the source tables without executing the original plotting scripts. From the ARA-GIT root in this workspace the commands are

```powershell
& '../../.venv_ara_verify/Scripts/python.exe' -B -X utf8 '6.1 Terra/verify_vertical_cuts_2026_12_13.py'
& '../../.venv_ara_verify/Scripts/python.exe' -B -X utf8 '6.1 Terra/verify_vertical_cuts_2026_12_13.py' --rows
```

The second command prints the [sediment table](sediment_scale_readings_2026-12-13.csv). The first also reconstructs the first MX6 cell. I used the full local HDF5 source with the published project hash. Elsewhere, pass `--mx6 PATH` for the original file or use the embedded six field values when the local file is absent. The script announces which route it used. Requirements are Python 3.10+, NumPy, SciPy and h5py for HDF5.

I reproduced selected calculations and checked specific external sources. I did not verify every body dimension, every assigned shear velocity or the applicability of a single settling model to every medium. I changed no original score or protocol. [Items to revisit](ARA_CORRECTIONS_AND_FOLLOW_UP.md).
