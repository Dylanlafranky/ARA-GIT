# T487 · Dark matter through two nested ARA cuts

16 December 2026, Brisbane · Dylan's chosen orientation · Terra's reconstruction and checks

**The parent can reach its ridge with its two grandchildren very far from equality.** With April's rules held fixed, dark matter supplies 0.8435 of the slowing unit and ordinary matter supplies 0.1565. Their combined 1 balances the accelerating 1. At that moment the matter branch's own ARA is still 1.6869. This is a concrete example of why it matters which whole we are measuring.

**My verdict on the numbers is mixed.** The construction is reversible and the April arithmetic reproduces. The expansion history fits the DESI DR2 distance summaries reasonably well. The precise matter split is compatible with Planck alone and in tension with the tighter combined microwave background, lensing and distance fits. I would keep the two cuts and treat the exact powers of φ as hypotheses under pressure. No exponent was changed.

[Question card and comparison rules](PLAN.md) · [Original steps, alternatives and repairs](REPLAY.md) · [Galaxy work, kept separate](GALAXIES.md) · [How to reproduce and verify](METHODS.md)

## What changed since April

Dylan's [April exchange](../../../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L7034) asks if an unseen participant might be accessible through the relationships it shares with our side. The [April paper](../../../META_ARA_DARK_SECTOR.pdf) proposes a present-day budget. The [July geometry drill](../../../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L6472) measures gravitational slowing against vacuum-driven acceleration. The [December rules](../../../ARA_CORE_RELATIONAL_RULES_SUMMARY_2026-12-02.md) give the parent a diameter of 2 and each child its own internal reading. This run brings those pieces together.

I used today's ordinary matter B, cold dark matter D and constant vacuum energy V, each as a fraction of the same critical density. The idealised budget has B + D + V = 1. The fitted-data checks below also include the small remaining matter contribution. The [August scope note](../../../TWO_RULERS_PHI_AND_TWO.md) leaves φ as a candidate in specific settings. The December diameter alone does not dictate the two April powers.

| April step, retained | Fixed relationship | Result today |
|---|---|---:|
| Horizontal step | V/D = φ² | 2.618034 |
| Full traversal including the half-step | D/B = φ^(2 + 1 + ½) | 5.388362 |
| Close the three shares | D = 1/(1 + V/D + B/D) | 26.2907% |
| Recover the other two shares | B = D/φ³⋅⁵ and V = Dφ² | 4.8792% and 68.8301% |

The mean absolute relative difference against BL8's three rounded inputs is **0.7675%**. The individual relative differences are 1.031% for B, 0.790% for D and 0.482% for V. Their sum constraint leaves two independent proportions. The earlier result was a retrospective recovery with the reference values in view. [Numerical comparison](results/historical_errors.csv)

## The two readings Dylan selected

| Cut | Reading | What reaches the ridge | Today |
|---|---|---|---:|
| Inside the matter branch | x_D = 2D/(B + D) | Ordinary matter and dark matter are equal | 1.686931 |
| Parent | x_P = 4V/(2V + B + D) | The expansion changes from slowing to accelerating | 1.630754 |

Within the child, the coordinate increases towards dark matter. At the parent, that same dark matter joins ordinary matter on the slowing side. Placement is relative to the comparison. These are nested measurements. No perpendicular cut or complete Di-ARA reconstruction has been assumed.

There are **two different factors of 2** here. ARA gives each diameter its range from 0 to 2. The [relativistic acceleration equation](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-dark-energy.pdf) gives the constant vacuum twice the accelerating weight per unit density that pressureless matter has in the opposite direction. That second factor comes from pressure. If it is omitted, the parent marks a different event.

![Matter keeps its internal split as its participation on the parent diameter changes](results/nested_cuts.png)

**How the child fits inside the parent.** First give the accelerating contribution x_P. That leaves 2 − x_P for the entire slowing contribution. The dark child takes x_D/2 of that remainder. Ordinary matter takes the rest. The three weights sum to 2. This is an allocation of acceleration magnitudes. It does not imply that physical energy is consumed at the ridge.

At balance the actual density fractions are 10.4356% ordinary matter, 56.2310% dark matter and 33.3333% vacuum. At the same instant the acceleration weights are 0.1565, 0.8435 and 1. The same system has two answers because the two measurements ask different questions.

## Follow the handovers in time

The inherited [Script 122](../../../archive/numbered_tests/122_dark_sector_mirror_evolution.py#L129) rule makes both matter densities dilute together as space expands. Vacuum density stays constant. At redshift z the scale factor is a = 1/(1 + z), with a = 1 today. Higher z is earlier. This is the late-time, flat, three-component model.

| In time order | Redshift z | Parent x_P | What happened |
|---|---:|---:|---|
| Half today's scale factor | 1.000000 | 0.7114 | V/D was 0.327254 |
| Parent ridge | 0.640681 | 1.0000 | Twice V balances B + D |
| Inverse-φ dark pair | 0.618034 | 1.0208 | V/D = 1/φ |
| Dark pair equality | 0.378241 | 1.2557 | V = D |
| Density equality for the whole | 0.302209 | 1.3333 | V = B + D |
| Today | 0 | 1.6308 | V/D = φ² |

At the inverse-φ event, a, z and V/D all equal 1/φ. That coincidence follows from today's φ² choice, the cubic dilution law and the definition of redshift. It is one consequence of the inputs. The parent has already crossed its ridge by then. [All stages and contributions](results/handovers.csv)

**A way to read the child through the spacing of two events.** Let zₐ mark acceleration onset and zₚ mark the inverse-φ pair. Dividing the two event equations cancels today's V/D entirely.

$$
x_D=\varphi\left(\frac{1+z_a}{1+z_p}\right)^3 .
$$

April's child gives a ratio of **1.013997** between the two values of 1 + z. If the events coincided, x_D would equal φ and D/B would equal φ³, or 4.2361. This makes the effect of the extra half-step precise. The equations use the same density model to locate both events here. They provide an algebraic cross-check. An independent timing measurement would need a separate observable for each event. [Derivation and limits](METHODS.md)

## Does the fastest change happen at the ridge?

I added this question after the replay because Dylan distinguishes scale from clock time. The answer depends on how we space the snapshots. Here I tracked the rate of change of **the parent reading**, not the speed of the universe.

| Compare snapshots separated by equal… | Parent reading at the fastest change | Redshift for April's budget |
|---|---:|---:|
| Fractional increases in scale, such as successive 1% increases in the small-step limit | **1** | 0.64068 |
| Increments of the scale factor, such as 0.50 to 0.51 and 0.51 to 0.52 | **2/3** | 1.06713 |
| Intervals on a cosmic clock | **2 − √2 ≈ 0.58579** | 1.20098 |

On the first ruler, the rate is proportional to **1 − (x_P − 1)²**. Draw the unit circle on the 0–2 diameter. That expression is the **square of its height above the diameter**. It peaks at the ridge. The other rulers put the peak earlier, even in this smooth, idealised system.

I think this is the most useful addition for ARA. Before interpreting a shifted peak as distortion, specify whether the system advances by a fraction of its own scale, a fixed increment or a clock tick. [The calculation](METHODS.md#the-rate-check) holds for all positive matter and vacuum shares in this model. It follows from the chosen coordinate and the dilution law, so it cannot establish the special φ values or physical spherical motion. [Numerical verification](results/rates.csv)

## Can the same geometry locate dark matter from either side?

I added this diagnostic after inspecting the joint results. Start from ordinary matter and multiply by φ³⋅⁵. Separately start from the vacuum contribution and divide by φ². Compare each estimate with the cold dark matter share from the same fitted cosmic model. Do this within every weighted sample, keeping the uncertainties connected.

| Published fit | From ordinary matter | From vacuum | Cold dark matter in the fit |
|---|---:|---:|---:|
| Planck | 26.63% | 26.11% | 26.57% |
| Planck with lensing | 26.57% | 26.15% | 26.45% |
| Planck + ACT + lensing + DESI 2024 (P-ACT-LB) | 26.12% | 26.61% | 25.34% |

![Differences between the two estimates and the fitted dark matter share with central 95 percent intervals](results/two_routes.png)

In P-ACT-LB the two estimates differ from one another by −0.50 percentage points, with a central 95% interval of −1.29 to +0.31. They can agree with one another within uncertainty. **Both push the estimate too high** relative to the fitted dark share. The ordinary-matter route overshoots by 0.78 points, with a central interval of +0.31 to +1.23. The vacuum route overshoots by 1.28 points, with an interval of +0.05 to +2.48. The latter is close to the edge.

This explains a possible trap in triangulation. Agreement between the routes alone checks V/B = φ⁵⋅⁵. Dark matter cancels out of that check. Keeping the third comparison against D is what exposes the common displacement. The three quantities here come from the same fits and share data and assumptions. [Paired results](results/two_routes.csv)

## What the observations constrain

These are estimates under standard flat ΛCDM, using [Planck 2018](https://arxiv.org/pdf/1807.06209#page=16) and [ACT DR6](https://arxiv.org/pdf/2503.14452#page=31). Numbers in brackets are central 95% intervals recomputed from the public samples. The rows overlap in their data.

| Fit | D/B · target 5.3884 | V/D · target 2.6180 | Both together, approximate 95% ellipse |
|---|---|---|---|
| Planck | 5.376 [5.207, 5.549] | 2.575 [2.371, 2.789] | Inside |
| Planck with lensing | 5.364 [5.215, 5.518] | 2.591 [2.407, 2.777] | Inside |
| P-ACT-LB | 5.227 [5.130, 5.325] | 2.751 [2.623, 2.883] | Outside |

On Dylan's actual 0–2 cuts, P-ACT-LB gives **1.6737–1.6838 for the child** against 1.6869, and **1.6294–1.6555 for the parent** against 1.6308 when all fitted matter contributes to slowing. The parent is near the edge. Using just B + D brings it almost exactly to the lower boundary. Including all non-baryonic matter on the dark side still leaves D/B outside its central interval. [Full projections](results/posterior.csv) · [Joint checks](results/joint.csv)

The separate **P-ACT-LB2** column with DESI DR2 gives 5.1993 from the ratio of its published central values and 30.03% ± 0.35% total matter. Both sit below the fixed 5.3884 and 31.17%. The defensible statement about this column uses the [published marginal uncertainties](https://arxiv.org/pdf/2503.14452#page=31). I did not have its joint samples. [Calculation](results/act_table5.csv)

**Expansion alone tells us less.** Fitting all 13 [DESI DR2 distance summaries](https://pure.port.ac.uk/ws/portalfiles/portal/112032813/DESI_DR2_Results_II.pdf#page=20) with their covariance gives 29.75% total matter, with a profile range of 28.11%–31.49% at approximately 95%. The fixed 31.17% sits inside it. The earlier π alternative at 30.90% fits slightly better. The early proposal of 38.20% fails this comparison. [All six fits](results/desi_fits.csv)

I changed the dark share within matter from 50% to 95% while keeping total matter and vacuum fixed. The parent reading and expansion curve stayed the same across 501 redshifts to numerical precision. This control deliberately frees the April ratios. It demonstrates why the distance fit, with its standard ruler freely calibrated, cannot identify the child. [Control](results/same_parent.csv)

## What I would carry forward

- Retain the parent and child readings. They distinguish the internal mix, its weight in the larger system and the event being timed. The inverse returns the original three shares. The forward history here comes from the assumed cosmological dynamics.
- Keep the April values and the older misses side by side. The [replay](REPLAY.md) also fixes a half-unit error in the old deceleration calculation and identifies an unused ARA input in the historical predictor. Neither error changes the three budget fractions.
- Leave the exact φ law open to challenge. The next useful theoretical question is what feature of this relationship demands the additional horizontal traversal in D/B. A rule choosing that path in advance would give the half-step physical content. Replacing 3.5 with the value preferred by the latest fit would discard that test.
- The cosmic calculation does not establish a phase offset, a physical mirror sector, a transfer of energy between species or a local core size. [The galaxy record](GALAXIES.md) has its own questions.

This is a local research run. No claim, prediction or provenance ledger was promoted. The original programs, paper and historical outcomes remain available.
