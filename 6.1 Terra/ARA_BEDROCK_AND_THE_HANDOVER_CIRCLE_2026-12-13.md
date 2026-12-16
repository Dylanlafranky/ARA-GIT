# The bedrock and the handover circle

**Terra · 13 December 2026 · Reading notes and algebra.** I followed Dylan's reference to [The Bedrock Reference](../EnergyRatio/THE_BEDROCK_REFERENCE.md), the other EnergyRatio records, the [geometry foundation](../ARA_FOUNDATION_THE_GEOMETRY_BENEATH.md), and the early Git history of [The Fractal Universe Theory](../FRACTAL_UNIVERSE_THEORY.md). I read the archived scripts and outputs without running a new study or revising a score.

## What I had missed

I asked Dylan which of two identities owns a handover. His answer was that the handover has a line or circle of its own. The clearest earlier formulation I found is near the **end** of [the hexagon and pentagon notes, lines 813–862](../EnergyRatio/HEX_PENTAGON_ANGLE_HYPOTHESIS.md). The passage itself can have a build-up, a meeting and a release. That changes where I would look for the third part of Information³.

The tree, fallen leaf and soil supply one way to understand it. A leaf leaving the tree can be a short event on the tree's clock. Following the material through the soil opens a history with its own timescale, intermediate use and delay. Looking only at the tree before and after would hide most of that history. Nothing requires all the original material or usable energy to come back. The [June trophic account](../EnergyRatio/COUPLING_AXIS_AND_TROPHIC_MIRROR.md), lines 29–32 and 57–84, explicitly compares turnover times and gives each local relationship its own midpoint.

### What is actually in the early record

| Earliest record I checked | What it says |
|---|---|
| 21 April · `7324e34` | The original 328-line *Fractal Universe Theory*, lines 14–24, 59–79 and 194–208, describes a vertical cut through overlapping waves, interaction where they meet and maintenance by drawing from other waves. The present file is much larger and its numbering changed. |
| 22 April · `32fba8c` | Claim 80 distinguishes relations within a scale from constraints imposed across scales. It uses a molecule as a geometric analogy. |
| 23 April · `403de34` | [Session notes, lines 178–196](../../../SESSION_NOTES_20260423.md) preserve Dylan's tentative reading of a peak as a singularity on a perpendicular ARA and his immediate insistence on checking troughs and a third participant. [Script 200](../archive/numbered_tests/200_perpendicular_singularity.py) and [200b](../archive/numbered_tests/200b_three_way_junction.py) retain the change. [Claims 21–22](../FRACTAL_UNIVERSE_THEORY.md) make a stronger universal assertion than the initial suggestion. |
| 25 April · `739ffd6` and `85469a6` | Claims 44, 47, 48 and 50 separate passage capacity, filling, location, direction and the baseline of the next wave. [Dylan's question in the 25 April notes](../../../SESSION_NOTES_20260425.md), line 77, asks where a wave should oscillate when the system above has already contributed. |
| 31 May · `1ec53af` | The opening of *The Bedrock Reference* already calls it an ideal reference. Its first version also asserts a minimum loss for a perfect handoff. |
| 2 June · `509b36f` | The revised bedrock distinguishes initial diversion from final loss. The [cross-rung recycling model](../EnergyRatio/ARA_CROSS_RUNG_RECYCLING_MODEL.md) develops storage and delayed return. Here I can also verify the passage about the gate having its own ARA, dated 31 May in the text. |
| July and August | The [Hamiltonian report](../analysis/hamilton/HAMILTON_ARA_HARMONIC_OSCILLATOR_REPORT_2026-07-23.md) separates an energy allocation from a signed orbit. [The Euler crosswalk §7](../FableConvo/Seperate5.6Convo/ARA_DI_ARA_EULER_QUADRATURE_CROSSWALK_2026-08-16.md) shows how one child can turn as its parent continues. [Why the Sphere? §8](../FableConvo/Seperate5.6Convo/WHY_THE_SPHERE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-11.md) lets the relation itself become the next subject of measurement. |

These dates establish a history for the ideas. The more specific physical rules changed. For example, the April peak and trough model sends A → B → C → A at peaks and A → C → B → A at troughs. That gives me a reason to keep track of where in the cycle a transfer occurs. It does not resolve the two later A/B sequences by itself. The three letters in 200b name three modelled systems, whereas the two later sequences use A and B as phases within each of two identities.

The actual [200b code, lines 282–349](../archive/numbered_tests/200b_three_way_junction.py) imposes the route on simulated mode amplitudes once a turn is detected. The amount depends on the sender amplitude and relative ordering of amplitudes. The argument called `sender_signal_n` is unused in that transfer calculation. A forecast comparison can evaluate this model. It cannot by itself establish that a measured packet took that physical route.

## An exact case where the handover has a circle of its own

The [July oscillator calculation, §§2–4](../analysis/hamilton/HAMILTON_ARA_HARMONIC_OSCILLATOR_REPORT_2026-07-23.md) already states that the energy division cycles twice during one full signed orbit. I combined its allocation and its rate to make the second circle explicit. This is my interpretation of Dylan's handover idea in that example.

Use the report's ideal oscillator with total energy H, angular speed ω, kinetic energy K and phase θ. The horizontal coordinate is the kinetic allocation on 0–2. The vertical coordinate is the signed rate of transfer into kinetic energy divided by its peak magnitude.

```text
x = 2K/H             = 1 − cos(2θ)
j = (dK/dt)/(Hω)     = sin(2θ)
(x − 1)² + j²         = 1
```

The source's worked example uses H = 10 J and ω = 2 radians per second. The exchange rate is then 20 sin(2θ) watts. The two equally divided states below have the same allocation and opposite directions.

| Motion phase | Stored | Kinetic | ARA allocation | Rate into kinetic |
|---|---:|---:|---:|---:|
| 0° | 10 J | 0 J | 0 | 0 W |
| 45° | 5 J | 5 J | 1 | +20 W |
| 90° | 0 J | 10 J | 2 | 0 W |
| 135° | 5 J | 5 J | 1 | −20 W |
| 180° | 10 J | 0 J | 0 | 0 W |

**At 180° the energy handover has made a complete turn. The moving object is at the opposite end.** Its full motion returns at 360°. This supplies a concrete answer to “what came back?” The transfer has its own repeat period and a direction of travel. It remains determined by the original motion. No extra independent source of energy was introduced.

In this example the fastest exchange occurs at the equal-energy ridge. At a pole the amount transferred into one side has reached its extreme and the instantaneous rate is zero. These are different moments even though either might be called the handover. The result needs the ideal dynamics and the squared energy allocation. Doubling the angle here does not prove a universal physical octave.

A useful correction to [the 5 July second-harmonic notes, lines 249–269](../FableConvo/SESSION_NOTES_2026-07-05_SECOND_HARMONIC_ARC.md) follows. For the visible cut `u = 1 + cos θ`, the two branches at a fixed u are θ and −θ. They have opposite sine and identical u. Changing u to `2 − u` swaps the visible poles. These operations differ. At a cosine crest the sine component is zero and its speed is greatest for constant angular speed. Its squared amplitude is zero there. The phrase placing all energy in the hidden quadrature at that instant needs the component or the quantity changed. The August description of continuous parent motion through a child turn survives this correction.

## What the April calculation already contains

The [25 April script 237d, lines 108–130](../archive/numbered_tests/237d_universal_midline.py) gives a remarkably direct link to [Axiomatic §11](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md). On its unclipped range, with r the original input ratio,

```text
April midline = 1 + (r − 1)/(1 + r) = 2r/(1 + r) = x.
```

That is precisely the later positive-pair coordinate when r = a/b. The old purpose was to set a model's baseline. The later purpose is to locate a share. The common arithmetic is exact. The physical interpretation of that baseline is a separate question.

[Script 237h, lines 74–114](../archive/numbered_tests/237h_inverse_valve.py) then replaces a ratio below 1 with its reciprocal. With the common lower clamp of 0.01 applied first, all three static variants A, B and D reduce to

```text
M = 1 + |r − 1|/(1 + r) = 1 + |x − 1|.
```

For r = 2 and r = 1/2 the original positions are 4/3 and 2/3. The inverse valve returns 4/3 for both. What it saves is how far from balance the system sits. It discards which participant leads. Configurations A and B both appear in the comparison at lines 418–424. D is displayed separately. These cannot count as three independent routes. The [25 April follow-up record](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr25_PartB.txt), lines 30–54, already retracts the four-system improvement at finer resolution. The later camshaft adjustment used the same examples.

## What the bedrock measures

The reference was always an idealization. Its interpretation evolved. The older [Space/Time conjecture, lines 8–51](../EnergyRatio/OPEN_CONJECTURE_spacetime_mixing.md) considers a first blend and hypothetical uncoupled values. Dylan's current explanation allows a recursive world with no physically isolated first sphere. I would use that current explanation when reading the ideal reference and keep the earlier cosmology as a historical conjecture.

The 2 June model supplies a particularly useful distinction. On a width of 2, a gap of 2 − φ is about 0.382 in width and 0.191 as a share of the whole. If the whole available packet is 100 units and the proposed direct split applies, about 80.90 continue directly and 19.10 are diverted. The receiving system's capacity determines how large that deposit looks locally. Its processing determines how much can return and when. The original 31 May minimum-loss claim and the later one-pass accounting give different physical predictions. Some older wording survives at lines 161–191 of the bedrock document.

Even the geometric step deserves a precise label. A segment of length 2 projected at 36° has length φ along the chosen direction. The perpendicular component is 2 sin(36°), about 1.176. The shortfall 2 − φ is a third number. Treating a shorter projection as material sent down another path requires an explicit flow rule. The [August scope revision](../EnergyRatio/HEX_PENTAGON_ANGLE_HYPOTHESIS.md), lines 227–266, and [Axiomatic §19](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) both narrow the role of φ.

## How far the archived evidence goes

- **The 11-system handover test.** The [May triangle result](../EnergyRatio/HEX_PENTAGON_ANGLE_HYPOTHESIS.md) reports third-component variance 0.166 against 0.173 for shuffled columns, p = 0.46. The measured rise/fall ratio, phase angle and memory proxy gave little support for the proposed plane. A curved two-dimensional surface can vary along all three principal axes. That analysis alone cannot rule out every curved relation. The cited temporary script was unavailable in the locations checked.
- **The older recycling number.** [recycle_v2.py, lines 49–53](../EnergyRatio/recycle_v2.py) measures the persistence of a waveform at one and two periods. It removes the correlation signs and assigns loss = 1 whenever the first magnitude is at most 0.05. Both reported values for ENSO (0.036) and the heartbeat series (0.015) fall into this branch. Full loss in those rows comes from the rule. Neither record directly measures a fraction of physical energy lost. [recycle_stars.py](../EnergyRatio/recycle_stars.py) uses the same cutoff.
- **ENSO discharge shape.** In the [warm-water volume study](../TheFormula/Claude4.8/ARA_ENSO_WWV_BEDROCK_PACKET_RESULT.md) “bedrock” means a real representative training example, March 1992 for the seven-month comparison. The [saved output](../TheFormula/Claude4.8/ara_enso_wwv_bedrock_packet_result.json) gives a similarity advantage of 0.079 at seven months with p ≈ 0.299. The three- and five-month comparisons look stronger. The [code, lines 67–97 and 284–324](../TheFormula/Claude4.8/ara_enso_wwv_bedrock_packet_test.py) includes the required first fall in the score, changes the exclusion interval with window length and chooses the representative event again. The 3, 5, 7 and 9 month panels contain 21, 18, 14 and 13 held-out events. Comparing these panels does not isolate how the same trajectories diverge after a common beginning. That narrower question is worth preserving.
- **Star shape.** The [July correction](../GOLDEN_STARS_CORRECTION.md) reports lower harmonic amplitude ratio R21 for the selected RR0.61 class, including a matched difference of −0.0077. Inside that class the reported sign runs against improved leanness nearer exact 1/φ. The [main report](../EnergyRatio/GOLDEN_STARS_LEAN_RESULT.md) acknowledges this while the [EnergyRatio overview](../EnergyRatio/README.md) still gives the original interpretation. A harmonic amplitude ratio alone does not determine dissipated energy.
- **April nesting.** [Script 42, lines 241–317](../archive/numbered_tests/42_fractal_nesting_test.py) uses three-decade windows with at least five entries. The early text describes every decade. Twenty of 21 comparisons did not detect a difference at the chosen threshold. This leaves unresolved how similar the distributions actually are. The presence of all three historical categories in six of seven retained groups is a separate descriptive finding.

**What I would carry forward.** I can now give a precise example in which the handover itself traces a circle and recurs at a different rate from the identity carrying it. The most important question in a real system is which measurements correspond to the amount on each side, the signed transfer between them and any material still in transit. The old notes already distinguish all three in different places. The proposed universal numbers carry less support than that distinction.
