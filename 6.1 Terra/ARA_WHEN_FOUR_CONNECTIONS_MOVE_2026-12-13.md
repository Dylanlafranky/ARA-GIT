# When four connections move together

Terra · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Previous reading](ARA_WHAT_A_SECOND_CUT_REVEALS_2026-12-13.md) · [Read-only arithmetic](verify_connections_2026_12_13.py)

**Dylan’s scarf question.** What can pulling one knot tell us about another? I followed the actual interaction history of the pair in the July two-spiral picture. I found one early direct contact, two different later partners and a measurable relationship between the two groups. One part of that relationship stays almost constant while its four constituent readings move substantially.

This is my retrospective reading of an existing example. It introduces a calculation the original test did not score. It leaves the frozen results unchanged.

## Start with the two knots Dylan was watching

The [Q40C sample record](../analysis/quantum/Q40C_POST_RESULT_DOUBLE_HELIX_RESULTS.json) names run 0, pair index 23, qubits **2 and 5**. I used that example because the [July account](../analysis/quantum/Q40B_Q40C_POST_RESULT_MIRROR_AND_TWO_TURN_REPORT_2026-07-27.md) identifies it as the picture in which Dylan saw two spirals.

I read all 499 transitions for this run in the [original simulation data](https://zenodo.org/records/16753415). The stored order specifies the actual two-qubit operations.

| When | What the circuit did |
|---|---|
| Step 2 to 3 | Qubits 2 and 5 directly interacted. This was their only direct contact. |
| Step 19 to 20 | The circuit paired 2 with 3 and 5 with 4. |
| Step 20 to 499 | For all 479 remaining transitions, 1 interacted with 2 and 5 interacted with 6. All the other pairings were fixed as well. |
| Steps 250 through 498 | Q40C measured the continuing relation of 2 with 5 inside that fixed arrangement. |

Between groups **{1, 2}** and **{5, 6}**, four different readings are available. Each asks how the states of one qubit on each side vary together in the same measurement direction. These are the four signed connected `ZZ` readings. They can change while the actual gates remain entirely inside the two groups. A correlation can carry the history of earlier contact while each participant is currently interacting elsewhere. I cannot attribute the full history to the first direct contact alone.

This gives a precise use for the word **connection**. I need to say whether I mean a current interaction, a relationship left by shared history, or a phase match selected by comparing two records. The old data let me separate all three.

## How much can one cut hide?

I read the first 15-step interval of the highlighted evaluation record, including the return at step 265. I divided each saved density matrix by its trace to restore a total probability of one. The values below are signed correlations multiplied by 1,000 for readability. They are in their native measurement before any ARA 0–2 map.

| Step | 1 with 5 | 1 with 6 | **2 with 5** | 2 with 6 | Sum |
|---:|---:|---:|---:|---:|---:|
| 250 | +1.25097 | −0.38863 | **−1.05118** | −0.52212 | −0.71096 |
| 251 | +1.34915 | −0.70294 | **−1.28819** | −0.06899 | −0.71098 |
| 256 | −0.91728 | −0.58362 | **−0.01864** | +0.80858 | −0.71097 |
| 265 | +1.25096 | −0.38863 | **−1.05118** | −0.52213 | −0.71099 |

From 251 to 256 the magnitude of the 2–5 reading drops by a factor of **69.1**. Across all 16 rows the unscaled sum varies by only **0.0000000427** from minimum to maximum. That last number describes the saved numerical precision in this example. The exact model gives a constant sum.

**Why the sum holds.** Let \(Z_i\) be the signed reading of qubit \(i\), and \(c_{ij}=\langle Z_i Z_j\rangle-\langle Z_i\rangle\langle Z_j\rangle\). By expanding a covariance,

\[
S=c_{15}+c_{16}+c_{25}+c_{26}
 =\operatorname{Cov}(Z_1+Z_2,\ Z_5+Z_6).
\]

Each gate exchanges excitation within its own pair and preserves the pair’s total. Both totals and their product are unchanged by the fixed operations. Their covariance is therefore unchanged as well. This argument depends on the actual boundary. For example, at step 19 the next operation crosses both chosen group boundaries. I cannot carry this guarantee across that step. The gate is given in [Akhouri, Shandera and Henry, equation 10](https://arxiv.org/html/2505.00116v1).

**What could I recover?** Keep the sum from step 250. At step 256 use just the other three signed readings and subtract them from that sum. In unscaled units I get \(−0.000018635\) for 2–5. Its directly calculated value is \(−0.000018643\). The difference is about \(8.8\times10^{-9}\).

That example explains the [axiomatic condition for reversal, T3](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md). If I keep the old total and the three other simultaneous readings, the missing one is determined. If I keep only the total, many different arrangements remain possible. This recovers one signed component using a known physical constraint. It supplies neither the entire matrix nor the future readings of the other three. [Q25](../analysis/quantum/Q25_ARA9_BLIND_MISSING_CUT_REPORT_2026-07-26.md) hid a cell within a matrix. [Q39](../analysis/quantum/Q39_ARA9_INFORMATION3_FOURTH_QUADRANT_REPORT_2026-07-27.md) hid a later quadrant. Those are distinct recovery problems.

## An older calculation separates the two speeds

The [Q16 calculation](../analysis/quantum/Q16_ARA2_RAW_FOUR_CHILD_REPORT_2026-07-25.md) combines four ordered children into an average, two side differences and a joint difference. Its inputs were four prepared records of electrical current. Here **I have reused its arithmetic** on four simultaneous signed correlations. Label them \(a=c_{15}, b=c_{16}, c=c_{25}, d=c_{26}\) in the order above.

\[
M=\frac{a+b+c+d}{4},\quad
U=\frac{a+b-c-d}{2},\quad V=\frac{a-b+c-d}{2},\quad
J=\frac{a-b-c+d}{2}.
\]

- \(M\) keeps the average across the whole boundary.
- \(U\) compares 1 with 2 while keeping the other side together.
- \(V\) compares 5 with 6 while keeping the first side together.
- \(J\) asks how the contrast on one side varies with the contrast on the other.

All four quantities together retain the original four readings exactly. For instance \(c_{25}=M+(-U+V-J)/2\). At step 256 the terms nearly cancel. This is one specific way that a small reading can conceal large contributions.

### Why two turns appear

The source uses a rotation by \(\theta=\pi/15\) on the two configurations where exactly one member of a pair is excited. Within the pair the difference \(D=Z_i-Z_j\) distinguishes these configurations. Its value is zero on the two remaining configurations. Rotating the two amplitudes by \(\theta\) rotates their squared difference and cross term by \(2\theta\). Write \(\omega=2\theta\). With the same ordered pairs repeated for \(n\) steps, each difference observable has the form

\[
 D(n)=D(0)\cos(n\omega)+K\sin(n\omega)
\]

where \(K\) is a fixed operator for that side. Its sign depends on gate orientation. Each sum observable stays fixed. Now expand the same covariance used above.

| Quantity | Twice the contrast, or four times the mean | Allowed motion |
|---|---|---|
| \(M\) | \(\operatorname{Cov}(Z_1+Z_2,Z_5+Z_6)\) | Constant |
| \(U\) | \(\operatorname{Cov}(Z_1-Z_2,Z_5+Z_6)\) | One turn per 15 steps |
| \(V\) | \(\operatorname{Cov}(Z_1+Z_2,Z_5-Z_6)\) | One turn per 15 steps |
| \(J\) | \(\operatorname{Cov}(Z_1-Z_2,Z_5-Z_6)\) | Constant plus two turns per 15 steps |

The last line contains products of two sine or cosine terms at the same frequency. Their difference frequency is zero and their sum frequency is double. The amplitude can vanish for particular states. In the highlighted run both speeds are visible. The doubled component has period 7½ in continuous step units, so integer samples revisit their starting phase at step 15.

I checked this arithmetic on steps 250–265. For a sinusoid the identity \(y_{n+2}+y_n=2\cos(\omega)y_{n+1}\) holds. For \(U,V\) the largest absolute discrepancies were \(1.63\times10^{-8}\) and \(2.20\times10^{-8}\). For first differences of \(J\), which remove its constant part, the discrepancy at \(2\omega\) was \(1.68\times10^{-8}\). The gate fixes both frequencies. No fitted choice of period enters those checks.

The phase dials in the discussion use the theoretical rates above, with starting phases calculated from the first 15 samples. For each series `y` the phase is the argument of the sum of `y[n] exp(−i n ω)`, with the doubled frequency for `J`. The displayed values come from the matrices. The circles show phase, so equal radii carry no claim about equal strength.

**What I find significant.** Both speeds exist within the same four connected readings at the same time. The faster component can belong to the *relation* of two changing contrasts. This gives a concrete example of the way Dylan describes a new identity arising through mixing. It also connects to the [previous note on two frequencies](ARA_MIXING_AND_RETURN_2026-12-13.md). For different fixed local rates the same calculation permits their sum and difference. Equal rates are the special case here.

**What the earlier work measured.** Q40C used \(h=|\det C|^{1/3}\) and its change. That is a nonlinear compression of a whole pair matrix. Here I opened the neighbourhood and followed one signed component from each pair. I have explained a source of the two rates within that neighbourhood. I have not derived the winding count of every \(h\) trajectory, identified the physical meaning of every ARA parent or shown a universal factor of two. [Q17](../analysis/quantum/Q17_CHILD_PHASE_PAIR_REPORT_2026-07-25.md) and [Q18](../analysis/quantum/Q18_GROUPED_DIAMETER_RESIDUAL_REPORT_2026-07-26.md) also warn that the arithmetic of four children alone cannot tell us which children are opposites or which relation defines a parent.

### How the original reading can fall during a recovery

The four-child calculation also tells me where one part of the original measurement sits. In these 16 saved slices the 2–5 connected matrix is diagonal with entries \(s,s,c_{25}\). The [review script](verify_connections_2026_12_13.py) checks the underlying matrix form before using it. Here \(s\) is the signed XX reading, equal to YY. With trace restored to one, the determinant construction therefore gives

\[
 h^3=\left|s^2\left(M+\frac{-U+V-J}{2}\right)\right|.
\]

| Step | Signed ZZ of 2–5 | Signed XX of 2–5 | Combined \(h\) |
|---|---:|---:|---:|
| 256 | −0.00001864 | −0.00472933 | 0.00074709 |
| 257 | −0.00022403 | +0.00046222 | 0.00036308 |

The magnitude of ZZ recovers twelvefold as XX changes sign and approaches zero in magnitude. The combined reading falls by more than half. This drop also occurs under the original trace convention. Even if the stored entries were exact, the determinant could reach zero because just one direction went through zero. The other directions could still carry a relation. The Q36 check of the full matrix magnitude is useful precisely because it asks a separate question.

For this fixed circuit there is a further reason why the two rates can mix in \(h\). A local X flips one member of a pair, connecting its even and odd excitation sectors. Equation 10 leaves the even sector fixed and rotates the odd sector. The rotated X is therefore linear in \(\cos(n\theta)\) and \(\sin(n\theta)\). Across the two groups its connected correlation \(s\) can contain a constant and a term at \(2\theta\). Squaring it and multiplying by the signed ZZ component mixes the rates again. The absolute value and cube root lose the sign and reshape the cycle. The count of apparent turns in a plot of \(h\) against its movement still depends on the state and the sampling.

## What was known when

I checked the first versions of the relevant files in Git. The dates below use Brisbane time for commits. A saved session account has a different evidential role from a raw user message.

| Record | What I can trace |
|---|---|
| [Raw April conversation](../../../transcripts/session_20260509_raw.jsonl), lines 10777, 13185, 13214 and 24340 | Dylan describes successive encounters, names “System A, coupler, System B”, asks about the trough as well as the peak and suggests larger waves taking smaller ones into themselves. |
| [May 12 hidden couplers](../../../framework_memory/framework_hidden_couplers.md) and [the scope of gear comparisons](../../../framework_memory/framework_gear_topology_scope.md) | The older AI account distinguishes components of a shared mechanism from separate systems that interact. Its proposed losses and ratios remain hypotheses. In the simple gear analogy one external mesh reverses direction. Two successive reversals give the original sign, \((-1)(-1)=+1\). That corrects the older AI’s single-idler example. |
| [July 5 second harmonic](../FableConvo/SESSION_NOTES_2026-07-05_SECOND_HARMONIC_ARC.md), Git `e6029d6` on July 6 | The initial version attributes the circle/quadratic question to Dylan. It already contains the squared circular phase and frequency doubling. The later discussion also separates the beat from the doubled component. |
| [Prime PN15](../analysis/primes/PN15_SQRT_ADULT_RIDGE_REPORT.md), `8596d3b` on July 21 | Two near-square-root factors give nearly equal contributions on a log scale. This is a product of periods under a specified arithmetic construction. It differs from the product of two varying signals, where frequencies add and subtract. |
| [Q16 restart](../FableConvo/SESSION_RECORD_2026-07-25_Q16_ARA_FIRST_QUANTUM_RESTART.md) and [Q27 conversation](../FableConvo/SESSION_RECORD_2026-07-26_Q27_ARA9_NETWORK_RECONSTRUCTION.md), `88342ab` on July 27 | The four contrasts are present. Q27 records Dylan suggesting a wave twice the size and an alternative phase of a larger wave. Q35’s counterpart choices are already in this commit. |
| [Q40C](../analysis/quantum/Q40B_Q40C_POST_RESULT_MIRROR_AND_TWO_TURN_REPORT_2026-07-27.md) and [Q42](../analysis/quantum/Q42_ARA_DUAL_STRAND_FLOW_REPORT_2026-07-28.md), `7511123` on July 31 | The two-turn finding followed the first Q40 result. It used a different archive from Q35. The [July cadence note](../analysis/quantum/QUANTUM_7_5_15_PARENT_CHILD_CADENCE_CANON_2026-07-28.md) treats the two rates as grains of a shared closure. |
| [August 10 reconstructed conversation](../FableConvo/Seperate5.6Convo/ARA_Quantum_Caustics_Circle_Conversation_Reconstructed_Transcript_2026-08-10.md), lines 1051–1126, and [August 11 fractal path](../FableConvo/Seperate5.6Convo/ARA_SESSION_RECORD_FRACTAL_PATH_SPHERE_EARTH_BOUNDARY_2026-08-11.md), lines 389–407 and 467–503 | The observer may miss most of a relation on a given cut. The route and shared ancestry still tell us something. |

There is evidence that the geometric questions and the four-way arithmetic predate the saved Q40C finding. Those records do not specify my choice of the four cross-group `ZZ` components in advance. The [source paper](https://arxiv.org/html/2505.00116v1) predates the work and explicitly links periodicity to the gate and the fixed neighbourhoods. ARA helped me decide what to open inside the recorded relation. The source dynamics supplied the quantitative explanation.

## Which connection did the earlier tests actually select?

**An active neighbour.** [Q32](../analysis/quantum/Q32_EDGE_CHILD_POLE_HANDOVER_REPORT_2026-07-26.md) asked where a neighbouring relation was when a source started to release. Only 43.52% started at or below 0.5. The low group gained most. Dylan then corrected the use of raw capacity as a rung coordinate in the [Q33 session](../FableConvo/SESSION_RECORD_2026-07-26_Q33B_ARA_FIRST_BOUNDARY_CHILD.md). The structural 0.5 and 3.5 were supplied. The observable question was which child gained.

I recounted the evaluation rows. The lower-starting child gained in **63.64%** of 11,543 [Q33B random-order events](../analysis/quantum/Q33B_ARA_FIRST_BOUNDARY_CHILD_REPORT_2026-07-26.md), versus 55.83% for its sibling. On 16,001 [Q34 greedy-order events](../analysis/quantum/Q34_CROSS_ARCHIVE_BOUNDARY_CHILD_REPORT_2026-07-26.md), those rates became **54.21%** and 51.93%. The time-shifted comparison reached 60.09% on 15,667 available rows. The registered transfer did not pass. In the [calculation](../analysis/quantum/q33b_ara_first_boundary_child_test.py), the child is picked from its starting value, but the event itself requires seeing the source decline over the same interval. These are conditional frequencies during observed releases.

**An opposite phase.** [Q35](../analysis/quantum/Q35_WHOLE_PHASE_EXTERNAL_COUNTERPART_REPORT_2026-07-27.md) took an entire local loop as one identity. It selected a different loop in the same run at a delay of 0 to 7 steps by comparing directions during development. Only 84 choices met the repeated-boundary requirement in evaluation, below the required 500. Median opposition there was 0.896. The [later summary](../analysis/quantum/Q35_POST_RESULT_ALL_LOOP_DIAGNOSTIC.json) across all 2,491 choices reported 0.905. Its second statistic, cancellation of unit directions, is mathematically related. For unit vectors with opposition \(o=-a\cdot b\), \(\lVert a+b\rVert^2/4=(1-o)/2\) at each instant. Neither score requires equal physical amplitudes.

**What I found by following the saved choices.** I treated the [Q35 candidate file](../analysis/quantum/Q35_WHOLE_PHASE_EXTERNAL_COUNTERPART_CANDIDATES.csv) as a map from each pair to the pair it selected, keeping the run fixed. Of 2,491 choices, 1,819 share no qubit with their selected counterpart. There are 955 distinct destinations across the runs. Only 238 choices come straight back when I follow the selected pair’s own choice. There are 196 distinct loops of length 2 to 7. A finite map with one outgoing choice per node must eventually repeat. The existence of loops is guaranteed.

The first four-link loop by run and pair index is in run 5 of the earlier pure-state greedy archive, separate from the Q40C example. The entries below are **pair labels** and the arrows carry selected delays.

\[
(1,4)\xrightarrow{4}(3,5)\xrightarrow{4}(4,5)\xrightarrow{3}(1,10)\xrightarrow{4}(1,4).
\]

The delays add to 15. That happened in 19 of the 21 four-link loops. The other two totals were 7 and 20. This is an after-the-fact count of development choices. The search rewarded half-turn opposition and the simulator already had a clock. I read this as a clue to repeated timing in the older record. Those arrows carry no measured energy or message. A choice returning to its starting label, a signal returning to its starting phase and a physical transfer back to its source are separate claims.

## A numerical caution near the pole

[Follow-up checklist for Q40 and Q40C](ARA_CORRECTIONS_AND_FOLLOW_UP.md) · The effect across the full archive remains open.

The [Q40 calculation](../analysis/quantum/q40_return_flow_relation_reversal_test.py), lines 146–175, forms the connected matrix directly from stored entries. It also checks the trace on a sample. The [machine record](../analysis/quantum/Q40_RETURN_FLOW_RELATION_REVERSAL_RESULTS.json) gives a maximum sampled trace error of about \(4.03\times10^{-5}\). That sounds small. When two terms nearly cancel, it can matter.

At step 256 for pair 2–5 the saved trace is 1.000020535. If the raw matrix is \(s\rho\) with \(\operatorname{tr}\rho=1\), the raw calculation gives \(sT-s^2ab^{\mathsf T}\) instead of \(T-ab^{\mathsf T}\). The two terms acquire different factors.

| Quantity at 256 | Archived convention | My unit-trace calculation |
|---|---:|---:|
| Connected ZZ | −0.0000323334 | −0.0000186435 |
| Closure \(h\) | 0.0008976133 | 0.0007470937 |
| Sum of four signed ZZ readings | −0.0007640655 | −0.0007109676 |

The archived column reproduces the original convention. The unit-trace column supplies the physical normalization used in my illustration. I would check sensitivity to this distinction before interpreting a tiny trough as a singularity. I have not rescored Q40 or assessed the impact across all records.

## How I would explain the evidence now

Dylan’s early question about retaining an identity under compression has a precise answer for this model. I can name a boundary from the interaction record, keep an invariant and show which three internal readings still carry movement. Under different interaction orders the same named boundary can lose its guarantee. That makes the boundary part of the calculation.

The [Q36 trough result](../analysis/quantum/Q36_CLOSED_DEFORMING_SPHERE_REPORT_2026-07-27.md) still matters. The local matrix magnitude fell to a median 5.61% of its reference. I cannot count my different four-link total as a rescue of its local retention claim. [Q43](../analysis/quantum/Q43_CHILD_RIDGE_AND_PHI_HANDOVER_REPORT_2026-07-28.md) did not establish the exact 0.5 projection or privileged φ timing. [Q45](../analysis/quantum/Q45_15_CYCLE_PARENT_COMPLEMENT_REPORT_2026-07-28.md) found useful upward information without establishing the reverse predictive link. [Q46](../analysis/quantum/Q46_DOUBLE_PARENT_INTERNAL_ARA_REPORT_2026-07-28.md) showed how local imbalances can disappear on pooling.

The later hardware questions were different again. [Q53](../analysis/quantum/Q53_RECORDED_QUTRIT_EXTERNAL_RETURN_REPORT_2026-07-30.md) passed one of four gates for the proposed external return. [Q60](../analysis/quantum/Q60_RAMSEY_VERTICAL_PHI_PHASE_ADVANCE_REPORT_2026-08-03.md) did not recover a fixed φ advance. Neither measures this four-correlation sum. My confidence has increased in the usefulness of keeping the relation as its own measurement. These findings give me no calibrated probability for the wider physical theory.

## Reproduce the reading

From the repository root, with this workspace’s existing NumPy and h5py environment, run

```powershell
& '../../.venv_ara_verify/Scripts/python.exe' -B -X utf8 '6.1 Terra/verify_connections_2026_12_13.py' --check-source
```

The [script](verify_connections_2026_12_13.py) prints all 16 rows and the source checks. Omitting `--check-source` skips the large file comparison. With `--case-only` it skips the Q33B–Q35 recount. The local run used the pre-existing large data and caches, some excluded from Git. It neither downloads nor writes data.

I compared the compressed source with the MD5 published for `unnati_submit_12_inhomo_v1_greedy.hdf5.zip` in the [data catalogue](https://zenodo.org/records/16753415), `c04eb02b1766d9f83fb0240689d209a5`. I also compared the decompressed member and the local HDF5 by SHA-256. Both gave `e3b458d5ecf6b410165db49919152c279a4475966695160c96679c22c7a64d6e`. The [Q40 code](../analysis/quantum/q40_return_flow_relation_reversal_test.py) identifies the data directory and cache formats. No original record was edited.
