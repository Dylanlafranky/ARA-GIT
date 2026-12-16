# What survived the replay

[T487 findings](README.md) · [21 program hashes and logs](replay/index.csv) · [Numerical methods](METHODS.md) · [Separate galaxy record](GALAXIES.md)

I ran the archived programs in a temporary folder with their original inputs. Each returned exit code zero. BL4 emitted an integration warning. Numerical errors and interpretive problems can survive a successful exit. The saved logs contain historical claims in the programs' own words. The judgements below are mine.

## From the original question to the three shares

The [20 April exchange](../../../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L7034) raises an out-of-phase system before discussing the rough mass ratio in that exchange. Git records the behaviour scripts in d5134e8 on 22 April, the BL sequence in 20350f3 on 27 April and the two rotation tests in 3147c01 on 24 May. A shared commit does not settle the order of discovery inside it. The [13 December review](<../../../6.1 Terra/ARA_DARK_MATTER_AND_TWO_COSMIC_LANDMARKS_2026-12-13.md>) gives more source history.

| Step | What the code did | What to keep |
|---|---|---|
| [65](replay/65_cosmology_ara.txt), [106](replay/106_mirror_reconstruction_test.txt), [107](replay/107_void_temporal_flow_test.txt) | Describe cosmic phases, indirect reconstruction and void time flow. | The starting question is whether a shared influence reveals an otherwise unseen participant. The scores include classifications and supplied evidence. They do not measure its wave phase. |
| [118](replay/118_dark_matter_behavior.txt) | Lists several dark matter behaviours. Floats 6 − 1/φ = 5.3820 as a possible D/B. | The five-to-one relationship predates the final exponent. 5.3820 and φ³⋅⁵ differ by only 0.12%. The rounded reference cannot select the route. |
| [119](replay/119_dark_matter_deep_dive.txt) | Assigns B = (π − 3)/π. Divides the rest between D and V with V/D = φ². Reports 7/8. | This gives 4.5070%, 26.3936% and 69.0994%. Its ordinary-matter reference was 4.90%. The gap is 0.393 percentage points or 8.02% relative. Its dark/light test failed at 21.19 versus 19.41. |
| [120](replay/120_fourth_observable.txt) | Looks for another observable beyond the three fractions. | Preserve the **0/3**. The proposed clustering amplitude σ₈ = π/(2φ²) gives 0.6000 against 0.8111. A printed discussion of a 2.5% gap conflicts with a relative difference of about 26%. |
| [121](replay/121_spectral_tilts_from_ara.txt) | Changes σ₈ to φ/2 = 0.8090. Gives spectral tilt nₛ = 1 − [1 − π/(2√3)]/φ² = 0.96444. | Both are within the Planck intervals. The revised σ₈ remains inside P-ACT-LB, and nₛ falls below its interval [0.9673, 0.9804]. The log reports 6/6. The conditional tensor guesses 16(1 − 3/π)² ≈ 0.03250 and −2(1 − 3/π)² ≈ −0.00406 are unscored here. An upper bound cannot confirm a specific value. |
| [122](replay/122_dark_sector_mirror_evolution.txt), [123](replay/123_mirror_structures_colocation.txt) | Apply the dilution rules and explore co-location, scoring 7/8 and 8/10. | 122 distinguishes several events in its table but uses “handoff” in multiple ways. An era ratio of 1.262 is 22% below φ. 123's structural analogies supply no new cosmic proportions. |

The [published sample comparisons](results/posterior.csv) use the same σ₈ and nₛ definitions as the [Planck base fit](https://arxiv.org/pdf/1807.06209#page=16) and [ACT DR6 table](https://arxiv.org/pdf/2503.14452#page=31). These additional observables do not enter the nested cut fit.

## From the flip to the 3.5 route

| Step | Historical calculation and outcome |
|---|---|
| [243BL](replay/243BL_dark_energy.txt) | A single whole-matter guess M = 1/φ² implies V = 0.6180 versus 0.685, a 9.8% relative miss. It also tries a cosmic ARA = φ^(2q), a scan of 41 expansion-rate summaries, wave predictions and a local Hubble comparison. See the repairs below. |
| [BL2](replay/243BL2_dark_flip.txt) | Changes the participants. Supplying V and dividing by φ² gives D ≈ 0.2616 vs 0.266. The next step D/φ³ gives B ≈ 0.0628 vs 0.049. The first number uses a supplied vacuum share. |
| [BL3](replay/243BL3_dark_mapping.txt) | Already labels the D/B ratio with 3.5. Proposes constant D/V across epochs and local clustering of the dark energy component. Those require further dynamics if retained. This run uses 122 for the background and leaves local maps separate. |
| [BL4](replay/243BL4_info_cubed_dark.txt) | Reading the supplied ratio gives log base φ of 0.265/0.0493 = 3.49494. Nearest half step is 3.5. The 1.262 era ratio and numerical warning are retained. |
| [BL5](replay/243BL5_spacetime_lightdark.txt) | Distinguishes horizontal and vertical crossings. Dividing 0.265 directly by φ¹⋅⁵ gives approximately 0.12875, far above 0.0493. This is the difference between a partial passage and the full route. |
| [BL6](replay/243BL6_coupled_grid.txt) | The simple independent grid fails. The eigenvalue ratio is 13.9013 against φ². The horizontal and vertical solutions do not select the final weights. The separate three-component scan of 10,000 exponents gives 3.47750 and 0.4258% mean absolute relative error on the three rounded targets. |
| [BL7](replay/243BL7_origin_of_3point5.txt) | Explores why a 2 + 1.5 route would arise. It recognises the same-column problem. Its printed sequence (2n − 1)/2 runs 1.5, 2.5, 3.5. Each increment is 1 despite a line saying 0.5. |
| [BL8](replay/243BL8_meta_ara.txt) | Fixes D/B = φ^(7/2), V/D = φ² and closes the budget. The calculated mean gap 0.7675% holds. The statement that every component is within 1% fails for baryons at 1.031%. The golden interpolation of pair exponents gives 3.1799 vs 3.4949. The equality-to-CMB redshift ratio gives 3.1214 vs φ² = 2.6180. |
| [BL19](replay/243BL19_gravity_ara.txt), [BL21](replay/243BL21_universe_ara.txt) | Discuss gravity as a coupler and reframe the cosmic budget. BL21 uses D = 0.268 and V = 0.683, so identical fixed formulas now give relative gaps of 1.9% and 0.8%. Its separate comparison of 0.268 to 1/φ² = 0.382 is weak. |

BL2 also searches local Hubble offsets. Starting from 67.4 and selecting the factor 1 + φ⁻⁵ yields **73.48 km/s/Mpc** near the supplied 73.0. The input and candidate search are part of this result. The freely calibrated BAO fit in this study cannot determine H₀ separately from the sound horizon.

[Historical routes recalculated on one reference](results/historical_routes.csv) holds V/D at φ² and recloses the budget each time. That makes the alternatives comparable. It differs from the old one-step divisions where a component was supplied directly. The 6 − 1/φ and 1.5 rows are diagnostic substitutions. The 3.47750 optimum remains a fitted historical result. None replaced the original 3.5 in the present test.

## What was carried across the rungs

- The [April BL7 source](../../../archive/numbered_tests/243BL7_origin_of_3point5.py#L506) puts D and B in the same Space column. The [legacy Axiomatic, propositions 15 onward](../../../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md#L2955) instead declares displacements 2 and 1½. A monotone Manhattan path between those declared endpoints does have minimum length 3½. Converting that length to a density ratio uses an additional multiplicative rule.
- I followed Dylan's [2 + 1 + ½ explanation](<../../../6.1 Terra/ARA_DOUBLING_AND_THE_35_ROUTE_2026-12-14.md>). The child unit read at double scale contributes ½. Q33 in the legacy Axiomatic explains why a realised capacity ratio cannot replace that geometric coefficient. The measured 0.8435 dark share is not a replacement for ½ either.
- A possible reconciliation treats the horizontal coordinate as accumulated travel. A return 0 → 1 → 0 covers 2 even with zero net displacement. A return 0 → 2 → 0 covers 4. The need for a mediator alone leaves a question about which boundary forces the return. This is a hypothesis about the route. The current mean-density calculation does not trace an individual signal.
- The [June figure audit](../../../Supporting/AUDIT_META_ARA_DARK_SECTOR_FIGURES_2026-06-14.md) and [provenance suggestions](../../../Supporting/PROVENANCE_SUGGESTIONS_META_ARA_DARK_SECTOR_2026-06-14.md) should accompany any revision. On page 6 of the [paper](../../../META_ARA_DARK_SECTOR.pdf), the displayed D-to-B step uses 1.5 while the numerical fractions require the full 3.5.
- BL8's raw pair labels are recorded in [budgets.csv](results/budgets.csv). A₁ uses (B+D)/V in code. A₂ uses (D+V)/(B+γ). A₃ tries (D+γ)/(B+V), (D+B)/(V+γ) and D/B. I retained the last as the child. The parent uses pressure-weighted acceleration with orientation toward the vacuum. The original A₁ is a density comparison facing the other direction. The small historical photon term belongs only to the archived axes.

## Three numerical repairs

**Deceleration.** In [BL line 102](../../../archive/numbered_tests/243BL_dark_energy.py#L102) and [BL3 line 476](../../../archive/numbered_tests/243BL3_dark_mapping.py#L476), the code evaluates (3fₘ − 1)/2. Differentiating the same H(z) gives (3fₘ − 2)/2, with fₘ the matter fraction at that epoch. The old function adds exactly 0.5 to q, multiplying every computed φ^(2q) by φ. Its separately entered transition and limiting rows mask this problem.

| Same BL input M = 0.315 | As coded | Repaired |
|---|---:|---:|
| q today | −0.0275 | −0.5275 |
| Historical φ^(2q) today | 0.97388 | 0.60189 |
| Zero of the function | z = 0.02829 | z = 0.63231 |

The separately calculated BL transition redshift of 0.63231 was already correct for its inputs. BL3's “Lens/z” is a density proxy. At acceleration balance that proxy is 2. A claim of equal measured lensing and redshift signals would need actual observables. The newer parent points toward acceleration, whereas the historical φ^(2q) grows toward deceleration. BL8's fractions never use q. [Before-and-after rows](results/q_check.csv)

**Age and units.** BL4's integral from 0 to 10⁶ in z returned −0.0 Gyr with a [warning](replay/243BL4_info_cubed_dark.stderr.txt). Using u = ln(1+z) over the same limits gives 13.804994 Gyr and agrees with the analytic integral. Its later era calculation uses a separately supplied 13.8 Gyr. The display of 0.000047 Gyr should be 47 kyr. The fixed-value conversion is separate from any measurement of equality. This late-time approximation omits radiation and is insufficient for precision early-universe timing. [Arithmetic-only diff from rerun copies](results/arithmetic.diff) · [Integral check](results/age.csv)

**Expansion predictor.** [BL lines 416–445](../../../archive/numbered_tests/243BL_dark_energy.py#L416) compute an ARA value but never use it in the weights. The four ARA choices were the same predictor. The printed “sine” score of 37.25 uses the full-sample mean, including each held-out value. The genuine leave-one-out mean gives 38.19.

| Archived 41-point exercise | Mean absolute error in km/s/Mpc |
|---|---:|
| Wave weights with φ², φ³, φ⁴ Gyr periods | 23.11, 28.23, 30.40 |
| Time-only neighbours with two Gyr decay | 14.64 |
| BL at 0.315 matter, H₀ fixed at 67.4 | 8.47 |
| Fixed BL8 via nested parent, H₀ fixed at 67.4 | 8.44 |
| BL at 0.315 matter, H₀ fitted on the other forty | 8.75 |
| Fixed BL8 via nested parent, H₀ fitted on the other forty | 8.70 |

The final pair is my additional comparison. The nested parent supplies the expansion curve through the inherited Friedmann law. It agrees algebraically with the usual formula at the same total matter. The small difference between 8.75 and 8.70 arises from the changed matter fraction. The original 1,000-point scan still selects M = 0.2471 by in-sample absolute error after fitting H₀ by weighted least squares. It selects 0.2493 by squared weighted error. The 31 chronometer and ten BAO entries in the historical list lack the joint covariance and provenance needed for a new precision constraint. I kept them separate from DESI DR2.

[Pointwise predictions](results/h_points.csv) · [Scores](results/h_scores.csv) · [Original scan reproduced](results/h_scan.csv)
