# Dark matter and two landmarks in the same cosmic history

Terra · 13 December 2026 · Review of the open notebook

**My judgement.** The idea I would revive is that the extent of an unseen structure could be reconstructed through the different ways surrounding matter and light respond to it. The most promising specific question is already in the April work. Does the distance over which the visible material interacts tell us how large a dark matter core will be? The weaker claim is that the cosmic proportions follow exactly from the golden ratio. The arithmetic is close to the particular numbers used in April, but the exact rule struggles against another published combination of observations. The physical origin of the dark component remains open.

Three things here have different evidential weight. The conversation establishes who proposed the idea and what they meant. The algebra shows what follows if we accept particular assumptions. The observations can tell us which assumptions survive.

## What Dylan was asking before the calculation

On 20 April at 13:42, Dylan asked about “a system overlapping our time slice but oscillating out of phase” and compared it to sharps and flats in music. That comes before the discussion of the rough five-to-one ratio in this exchange. See [the original transcript, lines 7034–7078](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt). The repository records the behaviour work in `d5134e8` on 22 April, the Meta-ARA sequence in `20350f3` on 27 April and the rotation work in `3147c01` on 24 May. Those are dates of records in Git. A commit date alone cannot tell us what a collaborator already knew.

[Claim 75 in Fractal Universe Theory](../FRACTAL_UNIVERSE_THEORY.md) gives light a role in connecting our visible domain and asks whether another domain could have its own way of connecting, accessible through common gravitational effects. [Script 106, lines 466–474](../archive/numbered_tests/106_mirror_reconstruction_test.py) sketches the idea of reconstructing something indirectly. Its seven summary entries are supplied by the writer. They do not constitute seven fresh reductions of astronomical data.

Dylan's correction in [Script 123, lines 5–14](../archive/numbered_tests/123_mirror_structures_colocation.py) changes how I read the whole branch. An opposition in **what a structure does** can coexist with overlap in **where it is**. Moving the counterpart into empty regions would erase the very shared influence the proposal is trying to find. Overlap also need not mean two density peaks coincide exactly.

The [July four-pole discussion, especially sections 2 and 8](../FableConvo/FOUR_POLE_GRID_CAPSTONE_2026-07-02.md) retains clustering, withdraws a non-clustering interpretation and distinguishes retained structure from transported information. The [July geometry drill, sections 105, 106 and 120](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md) gives “Dark” a broader role as the path available to traversal. I would keep three questions separate.

| Question | What would count as evidence? |
|---|---|
| Is there a gravitating distribution we do not trace simply by counting luminous matter? | Compare the motion of stars or gas with the bending of light, accounting for geometry and ordinary matter. |
| Is it an oppositely phased partner? | Identify what oscillates, which two measurements share a clock, and what relative phase or time dependence the partner predicts. Electromagnetic faintness alone supplies none of these. |
| Does the same geometry fix the cosmic density ratios? | Specify the component definitions, epoch and weights before reading off the ratios to be checked. |

The [Bullet Cluster maps of Clowe and colleagues](https://arxiv.org/abs/astro-ph/0608407) show why the first question matters. After a collision, most ordinary matter is in hot gas, while the lensing peaks approximately follow the galaxies. One can map an unseen contribution even when the visible tracers have separated. That is a good example of the kind of triangulation Dylan describes. Lensing alone cannot tell us a phase, an oscillator or a mirror ontology.

There is a useful discipline already in the project. The [axiomatic, lines 1134–1137](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) treats assigning Light and Dark to the geometry as an additional physical proposal. The [crosswalk, line 864](../ARA_PHYSICAL_LAWS_CROSSWALK.md) separates established expansion equations from the ARA additions. [The historical register](../SUPERSEDED.md) already places much of the April code in the historical category.

## The most interesting mathematical result I found

I combined the **exact present-day ratio from the paper** with the **evolution rule from the earlier script**. This is my calculation. [Script 122, lines 129–147](../archive/numbered_tests/122_dark_sector_mirror_evolution.py) separately lists dark-energy/dark-matter equality, the inverse-golden-ratio handoff and the acceleration change. Its lines 197–220 also call equality a handoff, which makes it easy to lose track of which event a later discussion means.

Take φ = (1 + √5)/2 and normalize the cosmic scale factor a to 1 today. A larger redshift z means an earlier epoch, with 1 + z = 1/a. In the late-time model used here, ordinary and cold dark matter dilute with volume, while the vacuum energy density stays constant. I neglect radiation and a separate neutrino term in this three-component illustration. The [Particle Data Group review of dark energy](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-dark-energy.pdf) explains the underlying expansion equations and the role of pressure.

If R is dark energy density divided by dark matter density, then

```text
R(today) = φ²
R(a)     = φ² a³
R(z)     = φ² / (1 + z)³
```

**When the cosmic scale factor was 0.618034 of today's, the proposed ratio was also 0.618034.** The redshift label for that same epoch is 0.618034 too. The scale factor describes a ratio of lengths in the expanding background. It is neither the fraction of cosmic age elapsed nor a claim that every bound object grew.

There is a useful way to see exactly how much that coincidence tells us. For *any* present ratio R₀ greater than one, the curve R₀a³ crosses the line R = a at a = 1/√R₀. Choosing R₀ = φ² puts that crossing at 1/φ. Then z = φ − 1 = 1/φ by the definition of φ. This is one exact consequence of the assumptions. Counting a, z and R as three observational hits would triple-count the same input.

### Where does the whole reach its ridge?

The July discussion asks when the two contributions to cosmic acceleration balance. This is a different comparison. In the model above, vacuum energy contributes twice its density in the accelerating direction, while **both** ordinary and dark matter contribute in the decelerating direction. The ridge lies at 2ρ_DE = ρ_DM + ρ_b. Let ρ_DM/ρ_b = φ^α. Then

```text
1 + z_acc = [2φ² / (1 + φ^(−α))]^(1/3)
x_V/G     = 4ρ_DE / (2ρ_DE + ρ_DM + ρ_b)
```

With the paper's α = 3.5, the four events fall in this order, moving forward in time.

| Event | Redshift z | Reading |
|---|---:|---|
| Expansion changes from slowing to speeding up | 0.640681 | July's acceleration coordinate x_V/G = 1 |
| Inverse-φ handoff in the dark pair | 0.618034 | R = a = z = 1/φ and x_V/G = 1.020846 |
| Equal dark energy and dark matter densities | 0.378241 | R = 1 |
| Equal dark energy and total matter densities | 0.302209 | R = 1 + φ^(−3.5) |

This gives a direct consistency check. To make acceleration change sign **at** z = 1/φ, we need 1 + φ^(−α) = 2/φ. Since 2/φ − 1 = φ^(−3), that would force α = 3 and a dark-matter-to-ordinary-matter ratio of 4.23607. The paper uses 5.38836. I would retain the two events separately. Changing the exponent to make them coincide would damage the matter ratio.

[The original acceleration calculation](../archive/numbered_tests/243BL_dark_energy.py) and [BL5 lines 678–699](../archive/numbered_tests/243BL5_spacetime_lightdark.py) help explain the proximity. The older value around 0.632 is derived from rounded cosmological inputs. Calling it an independent observation of a transition, or calling acceleration onset density equality, overstates it. The numerical separation above is an internal algebraic distinction, with no claim that observations resolve those two dates.

There is also an epoch conflict. Page 7 of the [dark-sector paper](../META_ARA_DARK_SECTOR.pdf) carries the fixed dark ratio across redshifts. On Script 122's evolution rule, R at z = 1 is 0.327254, one eighth of today's value. The scaled quantity (1 + z)³R stays constant because we have divided out the assumed dilution. A theory of constant *physical* R would need a different evolution rule and an account of how matter and energy change. This distinction is especially important if “same shape” means comparing systems after adjusting for their different scales.

## How strong is the present-day recovery?

Pages 2 and 5 of [Meta-ARA](../META_ARA_DARK_SECTOR.pdf) give the ratios DE/DM = φ² and DM/b = φ^(7/2). Here b means ordinary baryonic matter. Normalizing the three contributions to one gives the following result. The reference column reproduces the rounded inputs of [BL8, lines 695–710 and its input block](../archive/numbered_tests/243BL8_meta_ara.py).

| Component | Formula | Reference | Absolute gap in percentage points | Relative gap |
|---|---:|---:|---:|---:|
| Dark energy | 68.8301% | 68.50% | 0.3301 | 0.482% |
| Dark matter | 26.2907% | 26.50% | 0.2093 | 0.790% |
| Ordinary matter | 4.8792% | 4.93% | 0.0508 | 1.031% |

The mean absolute relative gap is **0.7675%**. That part reproduces. Three fractions constrained to add to one provide two independent proportions. Total matter is a sum of two entries. The mean gap describes this comparison only. It has no interpretation as the probability that the framework is right.

**16 December correction.** I previously wrote 100.03% for the sum. The three displayed reference values sum to **99.93%**. [T487](../analysis/dark_sector/T487_nested_cuts/README.md) retains the raw comparison and uses 0.3143/0.9993 for the normalised reference in the distance fit. It also supersedes this note's table-only comparison for the sample sets analysed there.

### Which choices predated the numbers?

**14 December addition.** [BL3, line 398](../archive/numbered_tests/243BL3_dark_mapping.py#L398) already labels the reference DM/b ratio with φ^3.5. [BL8, lines 770–774](../archive/numbered_tests/243BL8_meta_ara.py#L770) explicitly gives the horizontal 2 and vertical 1.5. Both occur in Git commit `20350f3` dated 27 April 2026. That dates the decomposition well before PN26. It leaves the order of discovery within that April work unresolved. [How the route travelled into the prime and quantum work](ARA_DOUBLING_AND_THE_35_ROUTE_2026-12-14.md).

- [BL4, lines 45–47 and 200–209](../archive/numbered_tests/243BL4_info_cubed_dark.py) computes log base φ of 0.265/0.0493, obtaining 3.49494, then identifies 3.5 as the nearest half-integer. The half-step convention has geometric motivation. The observed target participates in selecting this particular step in the surviving calculation.
- [BL6, lines 894–905](../archive/numbered_tests/243BL6_coupled_grid.py) scans 10,000 exponents from 0.5 to 5. The best one for the mean gap across all three entries is 3.47750, with a gap of 0.4258%. This is a different objective from matching just DM/b. The 3.5 candidate already appears in BL4.
- [BL7, lines 6–8 and 506–551](../archive/numbered_tests/243BL7_origin_of_3point5.py) looks for a geometric reason. It notices that the two entries share the Space column. Charging a horizontal traversal therefore needs a rule. Once one chooses the weights, 2 + 1.5, 7/2 and 2φ + (7 − 4φ)/2 agree algebraically. Agreement cannot, on its own, select those weights for dark matter. The [later council review, lines 40–46](../analysis/ai_council/ARA_COUNCIL_ROUND_012_CENTERED_CHART_AND_35_ROUTE_LINEAGE.md) reaches a related conclusion about 2 + 1 + 0.5 in other applications.
- BL8 fixes 7/2. That makes the rule easy for another person to reproduce. It remains a discovery made with the reference numbers in view. The [June figure audit](../Supporting/AUDIT_META_ARA_DARK_SECTOR_FIGURES_2026-06-14.md) and [provenance suggestions](../Supporting/PROVENANCE_SUGGESTIONS_META_ARA_DARK_SECTOR_2026-06-14.md) belong beside any reissue. Page 6 of the paper prints a DM-to-baryon division by φ^1.5 where the numerical result and page 2 require φ^3.5. If 1.5 is meant as the vertical contribution, the extra traversal must be spelled out.

I see solid evidence that Dylan was asking a geometric question before this calculation. I also see an observational choice within the eventual formula. These are compatible pieces of history.

### Holding the rule fixed against published results

The paper predicts **5.38836** units of dark matter per unit of ordinary matter. I took dark matter to mean cold dark matter for this comparison. Using the physical density parameters ωᵢ = Ωᵢh² cancels the common h² in the ratio. I divided published central values. I did not fit a cosmology or calculate the mean of a posterior distribution of ratios.

| Published base flat ΛCDM fit | ωc | ωb | ωc/ωb | ARA relative to central ratio |
|---|---:|---:|---:|---:|
| [Planck 2018 VI, Table 2, TT TE EE + lowE + lensing](https://arxiv.org/pdf/1807.06209#page=16) | 0.1200 | 0.02237 | 5.36433 | +0.45% |
| [ACT DR6, Table 5, ACT](https://arxiv.org/pdf/2503.14452#page=31) | 0.1238 | 0.02259 | 5.48030 | −1.68% |
| [Same table, P-ACT](https://arxiv.org/pdf/2503.14452#page=31) | 0.1193 | 0.02250 | 5.30222 | +1.62% |
| [Same table, P-ACT-LB2](https://arxiv.org/pdf/2503.14452#page=31) | 0.1174 | 0.02258 | 5.19929 | +3.64% |

The last column of that paper combines ACT and Planck with microwave background lensing and DESI DR2 baryon acoustic oscillation data. Even the ACT column includes large-scale Planck polarization information. The rows share data, assume standard cosmology and predate the ARA work. They show sensitivity to the choice of evidence. They cannot be counted as independent future forecasts. Using all non-baryonic matter in the last row instead gives (30.03 − 4.821)/4.821 = 5.22900, still below the formula.

**Why a few percent matters here.** If the exact ratio is r = φ^(7/2), the difference D = ωc − rωb should be zero. For the last row D = −0.0042692. Taking the table's rounded ±0.0006 and ±0.00010 as standard deviations, the standard deviation of D is at most 0.0006 + r × 0.00010 = 0.00113884, even allowing any correlation between the two estimates. The absolute gap is about 3.75 times that upper bound. This is a check of consistency with those reported uncertainties, conditional on the model and rounding. A formal test would require the likelihood or posterior samples and a specified physical model. I would be reluctant to publish the exact ratio as an established law.

## What happens to the earlier galaxy results?

[Script 118](../archive/numbered_tests/118_dark_matter_behavior.py) contains several different kinds of evidence under a single tally. [The master ledger](../MASTER_PREDICTION_LEDGER.md) carries some of them in E19–E29. I would keep the history and qualify the following entries.

| Record | What I checked | What I would carry forward |
|---|---|---|
| E19 and E21 | The listed eight galaxy categories give rank correlation −0.857. Five environment values give +0.900. | These describe the supplied points and assigned coupling scores. Catalogue-level inference needs traceable individual measurements, uncertainties and an independently assigned score. Check the mass convention against [Dutton and Macciò, equation 8](https://arxiv.org/pdf/1402.7073#page=8), which uses 10¹² h⁻¹ solar masses. |
| 118, Test 3, lines 231–266 | The code accepts 0 < 0.47 < 1.25 as evidence of nonzero interaction. [Harvey et al.](https://arxiv.org/abs/1503.07675) give **upper bounds** of 0.47 cm²/g at 95% and, for the earlier Bullet Cluster result, 1.25 at 68%. | Zero satisfies both limits. This pass cannot support partial opacity or a measured interaction strength. The [subsequent reanalysis](https://escholarship.org/uc/item/8xx9z7g8) raises further issues with the tighter bound. |
| 118, Tests 4 and 9, E24 | Test 4 sets its result to true. The assumed 0.2 dex enhancement in Test 9 gives 10^0.2 − 1 = 58.49%, which is compared with 61.80%. | A qualitative judgement and a conversion of a supplied value cannot substantiate nine independent empirical successes. |
| [119, Test 6](../archive/numbered_tests/119_dark_matter_deep_dive.py), E29 | Lines 581–586 predict active galaxies have a steep central cusp. Lines 611–638 score the reverse. The four active examples average −0.15, flatter than −0.55 for the four quenched examples. | The ledger follows the code. Retain the descriptive difference, and leave the original predicted direction unresolved. The test measures slopes, not the radius proposed at lines 588–589 and 633–635. |
| 119, E25 | The earlier ordinary-matter formula (π − 3)/π gives 4.507% against 4.90%. | The gap is 0.393 percentage points, or 8.02% of the reference value. The ledger's “within 0.5%” needs units. |
| [120](../archive/numbered_tests/120_fourth_observable.py) and [121](../archive/numbered_tests/121_spectral_tilts_from_ara.py) | For the clustering amplitude σ₈, π/(2φ²) gives 0.59999. The next expression φ/2 gives 0.80902, with 0.8111 already known. | Keep both attempts together when describing how the second expression arose. |
| [May Milky Way rotation test](../Mapping/GALACTIC_ROTATION_PHI_TEST.md) | Recomputing from the [12 adopted points](../Mapping/galactic_rotation_phi_test.py) gives a global radial-to-orbital frequency ratio of 1.38451. No local ratio falls within 0.10 of φ. | A useful failure for that frequency assignment. It tests a separate claim from the cosmic matter budget. |

## The one question I would bring back

Script 119 asks whether the transition radius from a shallow dark matter core to a steeper outer profile depends on the **physical reach of the coupling** beyond the total energy released by exploding stars. For two otherwise similar galaxies, put the same amount of activity in a tight centre in one and spread it over a wider region in the other. Does ARA tell us how much farther out the dark profile should change in the second?

There is already a demanding comparison. [Read, Agertz and Collins](https://arxiv.org/abs/1508.04143) simulated cores whose sizes track the projected stellar half-mass radius and whose development depends on star formation time. [Read, Walker and Steger](https://arxiv.org/abs/1808.06634) studied 16 dwarf galaxies and found lower central densities in those with more extended star formation histories. The direction alone will not distinguish ARA.

My suggestion for later is to define the coupling length from the visible material alone, for example the spatial extent of sustained star formation. Fix that definition and the ARA rule translating it into a core radius before looking at the dark profile. Compare galaxies of similar halo mass, stellar half-mass radius, feedback energy and history. Infer core radii independently from dynamics, propagating the uncertainty in removing the visible contribution. Then ask whether the ARA rule explains the remaining differences in size better than the existing relation. If ARA cannot yet specify a direction and size of effect, that is the useful theoretical question to work on first. No new galaxy study was performed here.

**My change of mind.** I now see why a shared location matters to Dylan. Two ways to read the same structure can place real constraints on the unseen part, even if neither shows it directly. And there is a concrete example of his point about which whole we measure. Including ordinary matter shifts the acceleration ridge away from the neat inverse-φ landmark in the dark pair. Neither result yet establishes what dark matter is.

## Reproduction

From the repository root run `python -X utf8 -B "6.1 Terra/verify_dark_sector_2026_12_13.py"` with Python 3.10 or newer. [The calculation](verify_dark_sector_2026_12_13.py) reads literal inputs from the archived scripts, recomputes selected numerical results and uses transcribed table entries for the external comparison. It never imports the historical programs. This review leaves the paper, ledgers and original analyses in place.
