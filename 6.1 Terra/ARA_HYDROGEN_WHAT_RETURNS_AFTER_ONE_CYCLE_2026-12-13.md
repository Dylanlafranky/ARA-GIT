# Hydrogen · What returns after one cycle?

**Terra · 13 December 2026 · Working interpretation.** I read the archived calculations and derived the consequences of their stated equations. I did not rerun the studies, revise scores or change the atlas. The comparison between the May and July definitions below is mine.

Dylan describes the short wave as a child of a larger process. That gives me two questions I can ask of the same trace. How long does it take to turn around? How far does it come back?

## A complete rise and fall can leave most of the rise in place

The [May calculation](../Mapping/quantum_fluorescence_ara_test.py) starts a two-level atom in the ground state and drives the transition with a resonant field. The code times a trough, peak and next trough of the probability of excitation. Its ARA is **time rising divided by time falling**. In the [July Bloch-sphere crosswalk, sections 5–6](../analysis/quantum/BLOCH_SPHERE_ARA_CROSSWALK_REPORT_2026-07-23.md) and [August evidence record, §14.1](../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md), we can instead ask **where is the population on the diameter?** With the excited state at pole 2, that reading is twice the excited-state probability. The population ridge means a 50/50 split.

The [saved May results](../Mapping/quantum_fluorescence_ara_result.json) under `H_Lyman_alpha.regimes` give the following. The maximum is the largest stored sample in `trajectory_sample.rho_ee`. The final column is my application of the July coordinate.

| Drive relative to decay rate | Detected cycles | Median rise/fall | Median period | Largest saved excited fraction | Position at that sample |
|---|---:|---:|---:|---:|---:|
| 0.1 | 0 | undefined | — | 0.94% | 0.019 |
| 1 | 4 | 1.000 | 10.351 ns | 36.26% | 0.725 |
| 5 | 23 | 1.000 | 2.006 ns | 79.85% | 1.597 |
| 20 | 95 | 1.000 | 0.501 ns | 94.52% | 1.890 |

The moderate case is the one the code selected for hydrogen. The continuous equations give this first excursion, rounded to three decimals on the population diameter.

**0 → 0.725 → 0.662**

It spends about 5.18 ns going up and another 5.18 ns coming down. At the second trough the excited fraction is still about 33.08%. Timing is balanced, the population never reaches its halfway point, and a full timed cycle ends a long way from its starting population. At stronger drive the first crest does cross halfway on the way up and passes through it again on the way down. The timing ratio stays at 1.

This makes Dylan's question about what repeats much sharper. Here the spacing between turns survives even as the height changes. The July ideal path `0 → 1 → 2 → 1 → 0` has no damping. May includes spontaneous decay during the drive. The [argon example](ARA_WHEN_EQUAL_RATES_ARE_PAST_HALF_RELEASE_2026-12-13.md) also separates two meanings of balance, there between an instantaneous rate and accumulated release.

### Why the timing result follows from the model

In lines 96–155 of the May code let `P = (1+w)/2`, with Ω the driving angular frequency and Γ the decay rate. Eliminating the other changing Bloch component v gives

```text
P″ + (3Γ/2) P′ + (Ω² + Γ²/2) P = Ω²/2
P(0) = P′(0) = 0
```

For Ω > Γ/4 write `b = √(Ω² − Γ²/16)`, `a = 3Γ/4` and `P∞ = Ω²/(Γ² + 2Ω²)`. The solution and its derivative are

```text
P(t) = P∞ [1 − exp(−at) (cos(bt) + (a/b) sin(bt))]
P′(t) = Ω² exp(−at) sin(bt)/(2b)
```

Successive turns are π/b apart. With `d = exp(−aπ/b)`, the first maximum is `P∞(1+d)` and the next minimum is `P∞(1−d²)`. Each successive excursion covers d times the previous distance in the same time. When Ω = Γ, d ≈ 0.08773. The first fall covers only **8.77% of the first rise**. This percentage describes a change in population. It would be a mistake to read it as a loss of energy per photon. The continuous first peak is 36.2577%. Later peaks are smaller. The saved samples use finite Euler steps and are rounded separately above.

There is also an explicit answer here to the question about a second cut. In this model the same population P can occur on both sides of a peak. The sign of P′ distinguishes the two. Given the drive and decay rates, the equations give `v = −2(P′ + ΓP)/Ω` for nonzero Ω, while `w = 2P−1` and `u = 0` throughout for these initial conditions. The missing perpendicular component can be inferred from the changing first reading **with the dynamics supplied**. A single still reading leaves that ambiguity open.

The symmetry is an exact consequence of the assumed resonant two-level dynamics. It is strong evidence that the two cuts have different meanings in this model. It gives no independent experimental confirmation of a universal sphere or a particular duration for an emitted photon.

## Which short wave belongs to which whole?

- **April.** In the [original exchange, lines 6565 onward](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt), Dylan proposes multiplying how fast by how much and dividing by π. The assistant identifies action and anticipates ħ before the numerical example. With positive binding energy and a circular Bohr period, the product divided by π equals angular momentum. The model already supplies its quantization. The [earlier review](<../ARA Theory Library 2026-12-03/10_AI_Working_Notes_and_Handover/ARA_ARCHIVE_SWEEP_AND_REVIVAL_NOTES_2026-12-03.md>) examines the seven scored claims separately.
- **Light versus parent.** The [April script, lines 53–61](../analysis/hydrogen/hydrogen_ara_analysis.py) divides a 0.405 fs optical period by a 1.596 ns mean 2p lifetime. That gives 2.54 × 10⁻⁷, or about 3.94 million optical periods per lifetime. The values are consistent with the [NIST hydrogen lines and transition rates](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable3.htm). A count of periods that fit within a mean lifetime does not establish how long an individual emission lasts.
- **June.** The [energy-per-cycle notes, tests 1–3](../ENERGY_PER_CYCLE_LOGIC.md) retain the failed φ direction and then consider a Bohr-period proxy divided by the lifetime. At n = 2 that period is three times the Lyman-alpha optical period in the ideal model. About 1.3 million of these longer periods fit. Across n = 2–8 the reported ratio rises from 7.62 to 8.12 in units of 10⁻⁷. The endpoint exponent is about **+0.046**. The reciprocal cycle count has the negative exponent. If the numerator grows as n³, the lifetime grows slightly more slowly over those endpoints. The cited temporary calculation was unavailable for an independent check.
- **The partner matters.** With ideal binding magnitude `Bₙ = R/n²` for an energy constant R and Bohr period `Tₙ = n³h/(2R)`, the transition period is `h/(Bₘ − Bₙ)` for m < n. Thus `Tₙ / T_light = (n/2)[(n/m)² − 1]`. From 3p the ratio is 12 for 1s and 15/8 for 2s. Both branches appear in the [NIST line table](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable3.htm). One upper state can supply two different optical clocks. If “smallest wave” means the emitted wave, naming the destination is part of naming the cut. The old 3p → 2p example also needs the [electric dipole selection rule](https://physics.nist.gov/Pubs/AtSpec/node17.html) checked.

## Why the atlas contains two Lyman-alpha answers

[Archived test 32, lines 153–160 and 214–218](../archive/numbered_tests/32_quantum_atomic_ARA.py) uses 1.596 ns divided by **0.676 fs**, giving 2.36 million. The stated formula `1/(2π × 2.47 × 10¹⁵)` gives **0.0644 fs**. The April full optical period was **0.405 fs**. Changing the direction of division alone cannot reconcile those inputs. I found no justification for 0.676 fs in the cited code. Test 32 itself distinguishes spontaneous emission from resonant driving in its opening discussion.

The [May audit](../Mapping/ARA_OVER2_AUDIT.md) and [atlas, lines 671–701 and 3267–3303](../Mapping/ara_mapping_atlas_data.json) retain `catalog_h_lyman` at 2.54 × 10⁻⁷ and replace the old `catalog_q_lyman` value with 1. The replacement measures driven oscillations. The script explicitly says that a freely decaying initially excited state has no return cycle. The weak drive also gave no detected cycle. Both atlas rows keep 1.596 ns and 2.18 × 10⁻¹⁸ J. The selected driven period is about 10.35 ns and the script gives 1.634 × 10⁻¹⁸ J for the line photon. Label each energy and clock before interpreting their product.

**What I would preserve.** The simple question “has it turned?” can have a clear answer when “has it come home?” has a different one. For the next review keep the opening, crest and closing readings alongside both durations, the driving conditions and the named pair of states. No new experiment is required to recover that distinction from this record.
