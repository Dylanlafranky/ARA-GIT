# Can the half and quarter tell us how much participates?

**[Follow-up completed · T488 and T488B](../analysis/coupled_springs/T488_rung_participation/README.md)** — I estimated the widths from axial marker displacements and then compared with the simulated wire energies. The one-sided measurement missed in the matched cases. Two sides and a reference pull passed the follow-up. The estimated centres depend on an elastic model.

Dylan's question · 18 December 2026 · [Connection and Scale](ARA_CONNECTION_SCALE_RESEARCH.md#what-te-ara-adds) · [Read-only calculation](verify_rung_participation_2026_12_18.py)

**The position of a centre can reveal participation if we know what sets the widths on its diameter.** Dylan proposed using the half and quarter steps. Terra chose the following way to read them. A rung is given by the nesting of the parts in these examples. A single number near 0.75 cannot establish that nesting.

## One child and two grandchildren of the spring

Choose the eight-turn spring as the parent. Start at the moving end. Its first child covers turns 1–4. Split that child into two grandchildren, turns 1–2 and 3–4. This follows [T481B](../analysis/coupled_springs/T481B_static_feasibility/README.md). The previous comparison of turns 4 and 5 straddled the join between two children.

On the parent's 0–2 diameter, give each section a width equal to twice its fraction of total stored elastic energy. Its centre is the midpoint of that interval. This is a choice of measurement. A position along the wire and a midpoint on this energy scale can differ.

| First child spans 0–1 | Turns 1–2 | Turns 3–4 | Centre of turns 3–4 |
|---|---|---|---:|
| Equal shares | 0–0.50 | 0.50–1 | 0.75 |
| 60% and 40% | 0–0.60 | 0.60–1 | 0.80 |
| 40% and 60% | 0–0.40 | 0.40–1 | 0.70 |

The child centre stays at 0.50. As the first grandchild takes up more of the child's span, the second grandchild's centre moves towards 1 even though its own share shrinks.

Write $c$ for the centre of the child that starts at 0 and $g$ for the centre of its second grandchild. The child ends at $2c$. Reflect that endpoint across $g$ to find the join at $2g-2c$. Divide each width by the full diameter of 2.

| Fraction of the whole parent | Value |
|---|---:|
| First child | $c$ |
| First grandchild | $g-c$ |
| Second grandchild | $2c-g$ |

Thus $0.50+0.25=0.75$ locates a centre under equal subdivision. The two grandchildren's shares sum to their child's share. Divide by $c>0$ to express them within the child. For example, $g=0.80$ gives $0.30$ and $0.20$ of the parent when $c=0.50$. On the child's own Te-ARA they become $1.20+0.80=2$. The construction requires $c\leq g\leq 2c$ and a two-part, non-overlapping allocation. An extra coupling would require another measurement or an explicit grouping.

### Replaying the five spring preparations

The [saved starting energies](../analysis/coupled_springs/T481B_static_feasibility/static_results.csv) give $c=0.50$ to the precision shown. These are the primary simulations at 96 elements per turn.

| Preparation | Reconstructed $g$ | Turns 1–2 within child | Turns 3–4 within child | Turns 3–4 within parent |
|---|---:|---:|---:|---:|
| Uniform pull | 0.75063 | 50.13% | 49.87% | 24.94% |
| Same wire, more at ends | 0.80229 | 60.46% | 39.54% | 19.77% |
| Same wire, more at centre | 0.69893 | 39.79% | 60.21% | 30.11% |
| Thinner ends | 0.80239 | 60.48% | 39.52% | 19.76% |
| Thinner centre | 0.69887 | 39.77% | 60.23% | 30.11% |

I built the centres from the energies and checked the inverse at all three resolutions. This checks the arithmetic. Fixed turn positions give $g=0.75$ every time and miss the inner share by up to 5.24 percentage points of whole-spring storage. The number of turns alone cannot recover the distortion. These are shares of stored energy. A measurement of energy transferred across the join would require a separate cut.

## Two landmarks on the same participating quantity

For a child interval opened onto its own 0–2 scale, take the same two distinct landmarks on each ruler. If both accumulate the same positive quantity in the same order and the child is a linear enlargement of that interval, its share is

$$
f_{C|P}=\frac{\Delta x_P}{\Delta x_C},\qquad
f_{G|P}=f_{C|P}\,f_{G|C}.
$$

This works away from the pole because the unknown starting offset cancels. Two half shares give a quarter of the whole. Adding the steps locates a centre on a selected branch. Multiplying nested shares tells us how much of the parent lies inside a part. See [A13](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#6-rungs-and-octave-projection) and [Te-ARA recursion](../analysis/TE_ARA_CANONICAL_CORRECTION_2026-07-21.md#fractal-recursion).

### What the August muon records allow

[T400](../analysis/muon/T400_NESTED_CHILD_WINDOW_POPULATION_TO_EVENT_FINDINGS_2026-08-17.md) uses a cumulative fitted prompt-plus-delayed signal. In the primary split the child window spans 0.26832 to 0.92449 on that parent. Two interior points from the [archived curve](../analysis/muon/T400_nested_child_window_population_to_event/T400_LOCAL_CHILD_CURVE.csv) recover **32.81%** of the parent, matching the full window width divided by 2. Splitting this window again at the delayed crest is Terra's illustrative choice. The earlier portion contains **35.32% of the child**, hence **11.59% of the parent**. The parent allocation is 0.23173 before the crest inside the window, 0.42444 after it inside the window and 1.34383 outside. These intervals include both signal components.

The [T406 quarter](../analysis/muon/T406_GRANDCHILD_QUARTER_COMPLETION_PROTOCOL_2026-08-18.md) has a different meaning. It is a proposed excursion from 0.50 to an endpoint at 0.75. The primary local crest was 0.70631, with median 0.94828 and range 0.64038–1.05781 over 20 overlapping splits. Seventeen exceeded 0.75. The 82.52% traversal of the proposed interval in the primary split cannot be read directly as a participant's percentage.

**I reversed the August comparison.** I used 19 fitted population crests and their prompt shares to estimate the remaining fitted share, repeating for all 20 splits. The median absolute error was 0.039 percentage points, with worst error 0.977. Replacing the crest by $(x-0.50)/0.25$ leaves every linear interpolation and endpoint extrapolation unchanged. The quarter supplied no extra information to this calculation.

**Why recovery was so precise.** At the [fitted handover](../analysis/muon/t400_nested_child_window_population_to_event.py#L176), the two rates are equal. For unit-total shapes $a(t)$ and $b(t)$ and prompt fraction $q$, equality means $q a(t)=(1-q)b(t)$. The crossing time and [two wave shapes](../analysis/muon/T398_population_neutrino_wave_overlap/T398_NATIVE_WAVE_OVERLAP.csv) therefore give $q=b/(a+b)$. This recovered all 20 fitted shares to rounding precision. In the primary split a locally equal pair came from whole-signal shares of **12.70% prompt and 87.30% delayed**. The fit itself set the crossing time. This demonstrates reversibility within that model. The [individual timing test](../analysis/muon/T406_T407_GRANDCHILD_AND_INDIVIDUAL_MUON_FINDINGS_2026-08-18.md) still missed.

**A useful next test.** Measure a boundary or centre from an independent signal, fix its conversion before inspecting the energy split, then predict the withheld shares. Compare with the equal-quarter reference and a mechanical estimate using the same inputs. For the rolling contact we still need a measurement sensitive to the grip limit. Two readings derived from identical motion cannot separate those walls.

Run `python -B "6.1 Terra/verify_rung_participation_2026_12_18.py"` from the repository root. The script reads archived simulations and fitted records. It leaves the earlier protocols and outcomes unchanged.
