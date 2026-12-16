# Three information vertices and the handover

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Earlier consciousness review](ARA_WHAT_CONTINUES_ACROSS_A_LIFE_2026-12-14.md)

Dylan recalls tracking the two child apexes of Phase A and Phase B and the parent ridge. His word **vertices** changes my reading of “triple helix”. The three traces could be histories of landmarks carried by a single structure. The number of traces then says little about the number of independent processes generating them.

The historical support is strongest for Dylan thinking in terms of moving landmarks. I found no April passage that explicitly names those exact three apex/ridge points as the intended meaning of Script 43. My construction below tests the internal geometry of one reading of his clarification. It does not retrospectively attribute these equations to April.

## The early trail

- [20 April, Dylan](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L6005) asks for a system that can be cut differently while its extruded shape stays visible. He describes [a circle stretched through time](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L6022) and [views for shape and stability](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L6104). This predates the three-deck conversation.
- [21 April](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt#L10147) is the direct triple-helix remark. Dylan connects it to the brain's three-phase system. Claude immediately gives it a specific interpretation as three coupled oscillators. [Script 43](../archive/numbered_tests/43_triple_helix_analysis.py#L9) follows that interpretation. Git traces it to 7324e34 on 21 April.
- [22 April, Script 146](../archive/numbered_tests/146_three_nested_circles.py#L5) explicitly records the shared terminal and initial A. [Script 157](../archive/numbered_tests/157_formula_visualisations.py#L99), committed in c9eac6a, draws three helices and [a sphere](../archive/numbered_tests/157_formula_visualisations.py#L146). The three radii are chosen for accumulator, engine and discharge. The horizontal advance is scale gap. This is a constructed display, distinct from a measurement of the brain. [The accompanying exchange](../journey/transcripts/early_sessions/ARA_Session_Transcript_Apr22_PartB.txt#L46) shows Dylan asking for multiple views of the formula.
- [Dylan's raw 22 April message](../../../transcripts/session_20260423_ara_temporal.jsonl#L13185) explicitly associates one wave's top with a possible singularity on a perpendicular system and names “System A, coupler, System B”. [His follow-up](../../../transcripts/session_20260423_ara_temporal.jsonl#L13214) includes troughs and a three-way junction. [Script 200](../archive/numbered_tests/200_perpendicular_singularity.py#L31) already describes a return at troughs. [Script 200b](../archive/numbered_tests/200b_three_way_junction.py#L213), committed in 403de34 on 23 April, sets three initial offsets and [routes exchanges](../archive/numbered_tests/200b_three_way_junction.py#L316) at their extrema. Its third model channel is an internal reservoir. It does not identify the parent ridge from two observed crests.
- [2 May, Dylan](../journey/transcripts/local_sessions/session_20260430-0502_main_8cf263f3_readable.md#L13585) describes “triangulating using the 3 stepped phases as landmarks for the fractal levels”. The [memory](../../../framework_memory/framework_topology_triangulation.md#L7) labels this 3 May. The overlapping transcript copies record the same exchange. On [9 May](../journey/transcripts/local_sessions/session_20260502-0509_main_88903ff3_readable.md#L19162) he describes a data point as the relation between observer and system.
- [July geometry drill](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L666) quotes Dylan directly. “I think its just the 3 hiding in 2… The third might be the resonance or assymetry between them.” The [later equations](../FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md#L6317) explicitly require progress along an axis as well as rotation. [Axiomatic A4–A5](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L119) define two identities and their relation, which together can become a new identity. [A8](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L205) allows a quiet projection at 1 with motion across it.

## One exact construction from today's clarification

**Assumptions.** In one plane place two externally tangent child circles side by side on a common diameter. Their outer ends are the ends of the enclosing parent diameter. Take the two crests on the same side. For the third vertex use the point where the perpendicular through the parent's midpoint meets its upper rim. That point and the centre have the same diameter reading of 1. In three dimensions a whole equator can share that reading. The choice of point requires the cut and side to be stated.

This reading of “apex” means a child crest. The [flat circle drawing](<../3D models/gen_ara_circle_flat.py#L1>) also uses “apex” for the outer poles 0 and 2. Those yield a different construction. A pair of poles and the midpoint on their diameter are collinear. A point off the axis needs extra geometric information.

Write the parent diameter as 0 to 2. Let the first child span 0 to \(d\), and the second span \(d\) to 2, where \(0<d<2\).

| Point | Coordinates | At an equal split |
| --- | --- | --- |
| A, first crest | \((d/2,d/2)\) | (0.5, 0.5) |
| B, second crest | \((1+d/2,1-d/2)\) | (1.5, 0.5) |
| P, upper parent ridge point | \((1,1)\) | (1, 1) |
| H, child contact | \((d,0)\) | (1, 0) |

**The three marked points locate the shared handover.**

\[
H=A+B-P.
\]

From H the vectors to the two crests are proportional to \((-1,1)\) and \((1,1)\). They meet at a right angle. Their vector sum ends at P. Thus H–A–P–B is a rectangle, a square when the two children are equal. The two child crests also sit a quarter turn apart and at equal radii about the parent centre \(O=(1,0)\), since \(A-O\) is a 90° rotation of \(B-O\). These angles refer to crest locations in this section. They do not prescribe a temporal phase lag between the sources.

In the equal case H is the parent's centre. P is one radius away. **Their projections coincide at 1 even though the two points are different.** If the contact moves sideways, the parent midpoint stays at 1 on this ruler. A handover away from 1 occurs even with perfect circles if they have unequal diameters.

To draw histories, rotate the whole section steadily about O while advancing it uniformly along a perpendicular axis. Three off-axis marks give three helical paths. With equal children H traces the straight axis. With unequal children H also traces a helix. A shared rotation and translation preserve \(H=A+B-P\) at every instant. The drawing supplies that motion. Translating the same section without turning would give straight tracks. A static section alone cannot choose the motion.

## What the archive actually measured

**Script 43.** [The angle calculation](../archive/numbered_tests/43_triple_helix_analysis.py#L134) uses the first two simulated positions and sums absolute changes. The comment about pitch is followed by correlation calculations. There is no measured pitch, common axis or comparison of three strand paths. The triple of simultaneous oscillator positions would give one point per time in a three-coordinate plot. The [three model periods](../archive/numbered_tests/43_triple_helix_analysis.py#L185) are also quite different.

I replayed the unmodified simulation and read the same 80,000 post-transient positions used in [its first geometry summary](../archive/numbered_tests/43_triple_helix_analysis.py#L237). The angle travelled 260.613957 turns in the positive direction and 259.553045 in the negative direction. The printed 520.2 is total angular travel. The signed change is about 1.060912 turns. The sampled path is open and the largest single angular step is about 0.486 turn. Neither number is an integer topological winding count or proof of three helices. The earlier [chemical oscillator claim](../archive/numbered_tests/50_chemical_oscillators_ara.py#L396) also checks a ratio's proximity to phi without measuring helix geometry.

**T471 and T472.** There is a precise semicircle reading of an existing engine calculation. The [source transformation](../analysis/irrationality_di_ara/T471_engine_interruption_time_pyramid/analyze_t471.py#L264) constructs slow and fast coherence values. [T472](../analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health/analyze_t472.py#L37) displays the slow value as \(a\) and reverses the fast value to \(b=2-C_\text{fast}\). For this construction the two adjacent lengths are \(u=a\) and \(v=2-b\), both in the same orientation. The script's parent coherence is \(C=\sqrt{uv}\).

For a semicircle of radius \(r=(u+v)/2\), the height directly over the contact is exactly C, because

\[
(u-r)^2+C^2=r^2.
\]

This is the height over H. It reaches the parent peak P only when \(u=v\). In particular a displayed equality \(a=b\) fixes the diameter at 2, whereas a centred contact requires \(a+b=2\). Those two statements coincide only at \(a=b=1\). This gives a geometric reason to keep the [protocol's distinction](../analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health/FROZEN_PROTOCOL.md#L23).

I checked all 586 saved near-equality rows from 69 holdout events. The largest absolute residual of the squared identity was \(6.67\times10^{-16}\) or less. The two closest displayed equalities illustrate the distinction without selecting on a forecast outcome.

| Existing event | Displayed a | Displayed b | Contact on 0–2 ruler | Parent coherence |
| --- | ---: | ---: | ---: | ---: |
| [E109](../analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health/results/T472_EQUALITY_BAND_SAMPLE.csv#L495) | 1.588855 | 1.588860 | 1.588859 | 0.808234 |
| [E091](../analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health/results/T472_EQUALITY_BAND_SAMPLE.csv#L352) | 1.020876 | 1.020898 | 1.020887 | 0.999771 |

The semicircle follows from the geometric mean used to build the parent. It is useful for understanding the coordinate. Independent evidence comes from outcomes beyond that construction. In [T472's forecasting comparison](../analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health/T472_FINDINGS.md#L19) the history of gross exchange improved on instantaneous A/B. The added split by direction missed its frozen primary criterion.

## What to carry forward

- [PN1I](../analysis/primes/PN1I_PRIME_PYRAMID_ARA_REPORT.md#L26) gives a practical reason to retain both sides. At prime 23 the ordered pair carried an additional 0.189765 bits per event for a later target over the best single summary. Adding the gate label reduced the held-out score. This was development on opened rungs.
- [T395](../analysis/muon/T395_INFORMATION3_PARENT_CHILD_LOCK_FINDINGS_2026-08-16.md#L13) separates exact composition when both cuts are supplied from a gain in predicting a hidden child distribution in simulated decays. The latter still leaves individual outcomes uncertain.
- [Q21](../analysis/quantum/Q21_WILLOW_RECURSIVE_CHILD_TOPOLOGY_REPORT_2026-07-26.md#L8) shows local variation under a near-balanced aggregate. Retaining its chosen child summaries failed to improve the transferred prediction. [T462](../analysis/irrationality_di_ara/T462_parent_ridge_child_handover_phase_lock/T462_FINDINGS.md#L20) found no transferable alignment of a size-defined parent ridge and the measured child handover. Neither test assumed the exact tangent construction above.

**The question worth keeping** is whether independent observations of three moving landmarks locate a separately recorded handover after the cut and orientation are fixed. A point reconstructed from the same input formula answers a geometry question. A separately recorded handover could tell us whether those landmarks belong to the proposed physical structure.

For release, put the construction with the geometry and identify the assumed motion in the caption. Keep the [life-and-death interpretation](../FRACTAL_UNIVERSE_THEORY.md#L1250) in its existing Musings context. No claim about experience is required to evaluate the geometry.

[Read-only reproduction](verify_three_vertices_2026_12_14.py) uses Python with NumPy and SciPy. Pass --skip-helix for the standard-library check of the saved engine file alone.
