# What the maths establishes

[Overview](README.md) · [Evidence by level](EVIDENCE.md) · [Checks](checks.csv)

The simplest way I know to test an information requirement is to try to construct **two possible worlds that agree on everything already measured**. If the answer we want differs between them, something is still missing. A useful next observation separates at least those two worlds.

Write $M(z)$ for what we can measure about state or history $z$, and $q(z)$ for the answer sought. In an exact deterministic model, recovery is possible precisely when

$$
M(z_1)=M(z_2)\quad\Longrightarrow\quad q(z_1)=q(z_2)
$$

for all allowed cases. Necessity follows because the same readings must give the same answer. For sufficiency, assign to each observed reading the shared answer of all cases that produce it. [A14 and T3](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L494>) give the full-state version. Here only the requested answer needs to agree. Noisy measurements require a stated tolerance, and forecasts require evaluation on unseen outcomes.

This also explains why adding $f(M)$ cannot break an existing tie in $M$. It may still help a limited prediction model use information more effectively. An observation can add information even when it is strongly correlated with earlier ones. The relevant test is whether it distinguishes alternatives left open by the earlier readings.

## What is being counted?

| Count | Example in this review | What it says |
|---|---|---|
| Roles | A, B and the interaction | Three questions one can ask about a pair |
| Reference positions | Two endpoints on each of two disjoint spans | Four landmarks before any overlap |
| Possible states | Two sides of each of two cuts | Four joint addresses if all combinations can occur |
| Independent coordinates | Two signs and their product | Two freely chosen signs, three columns |
| Repeated observations | A return to the original vertex in another phase | One location can supply multiple samples |
| Bits | Four equally likely addresses | Two bits at most, attained for uniform probabilities |

These are different units. The hierarchy is most coherent when its numbers label the **roles or positions in a specified construction**. Treating each number as a universal sample count would add a much stronger hypothesis.

## From one to three

A recorded mark becomes a position only within a specified comparison. For the [positive two-part map](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L645>) with $a,b\ge0$ and $S=a+b>0$,

$$
x=\frac{2b}{S}=1+\frac{b-a}{S},\qquad
x(b,a)=2-x(a,b).
$$

The pairs $(1,1)$ and $(100,100)$ both give $x=1$. Knowing the total restores $a=S(1-x/2)$ and $b=Sx/2$. The same idea appears in [T5](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L673>) and [parent plus retained difference](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L873>). Given $u=a+b$ and $v=b-a$, the inverse is $a=(u-v)/2$, $b=(u+v)/2$. Calling $u$ the parent and $v$ the contrast preserves two independent numbers. The ratio alone discards the amount. If $a=b=0$ the formula cannot choose a position. An implementation may set a convention, which must travel with the result.

For **Connection**, take four paired records in which A reads $+,+,-,-$. In one world B reads $+,+,-,-$. In another B reads $-,-,+,+$. Both individual averages are zero in either world. The mean paired product is +1 in one and −1 in the other. A and B as separate averages lose the relationship. Pairing the original observations restores it. This is the structure behind the [Bell comparison](<../../analysis/quantum/Q4_BELL_PARENT_CHILD_REPORT_2026-07-24.md#L11>), illustrated here with ordinary signs.

[A4's](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L119>) three roles are not constrained to one number each. A two-qubit density matrix is a Hermitian four-by-four matrix of trace one. There are four real diagonal entries and six complex off-diagonal pairs, minus one trace constraint, giving 15 real coefficients. The three groups in [Q9](<../../analysis/quantum/Q9_INFORMATION3_BELL_COMPLETION_REPORT_2026-07-24.md#L35>) are 3 + 3 + 9. Given all coefficients, reconstruction is a change of representation. Predicting a hidden one is a different test.

**Dylan's 2 + 2 − 1.** Let the first two references be $\{A,H\}$ and the second $\{H,B\}$. The two lists share the handover $H$, so their union has three members. This is Terra's interpretation of the subtraction. For equal and opposite forces the vector sum instead vanishes. The [crosswalk's mechanics](<../../ARA_PHYSICAL_LAWS_CROSSWALK.md#L217>) still permits relative motion. Neither force cancellation nor energy conservation supplies the rule for counting shared records.

## How many references establish Scale?

[December's proposal](<../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#L20>) counts the target among four references. Two labelled endpoints for each of two disjoint spans give a ratio

$$
s=\frac{\lVert B-A\rVert}{\lVert D-C\rVert}.
$$

That is a valid four-landmark instrument. If $A=C$, three landmarks suffice. If the reference unit is supplied externally, one measured span may suffice. The lost scale is the unobserved calibration, wherever it enters.

**The forced-perspective example.** In an ideal pinhole view, take two upright objects parallel to the image plane, at depths $d_1,d_2$. Their image heights obey $h_i=fH_i/d_i$. Therefore

$$
\frac{H_1}{H_2}=\frac{h_1}{h_2}\frac{d_1}{d_2}.
$$

Two equal image heights can come from equal objects at the same depth, or one object twice as tall and twice as far away. The top and bottom of both images give four visible points in either case. A known depth ratio resolves the ambiguity. The fourth *useful reference* is whatever constrains the missing depth in the chosen setup.

**The four-state square.** [A15](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L525>) and the [Di-ARA note](<../../DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md#L223>) let two binary cuts address four combinations. For $a,b\in\{-1,1\}$, adding $ab$ yields four possible triples. Their pairwise distances are all $2\sqrt 2$, a regular tetrahedron in the three-column representation. One still chooses only two signs. The [MX8 controls](<../../analysis/electromagnetism/MX8_INFORMATION3_TETRAHEDRON_TRANSFER_REPORT.md#L52>) examine precisely this distinction. Magnifying any of these pictures changes no address.

**What gravity did recover.** Under the [G1 definitions](<../../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L11>), $g=CS$. For every $k>0$, the pair $(C/k,kS)$ produces the same $g$. The ambiguity is exact. Assume a power law $g(r)=K/r^p$, two radii $S,S+d$ with known $d>0$, and measured ratio $q=g(S)/g(S+d)>1$. Then

$$
S=\frac{d}{q^{1/p}-1}.
$$

Given $p$, this is a determination of $S$. Letting $p$ vary gives different answers that fit the same two readings. The third pull in [G1](<../../analysis/gravity/connection_scale_G1_2026-12-17/README.md#L52>) can test a specified exponent. Also, $C=g/S$ already has units of inverse time squared. Computing $1/\sqrt C$ gives a time scale precisely because the acceleration input already used time. This is an important limit on a claim to derive Time from that definition.

**Rungs and overlapping information.** [A12–A13](<../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L419>) specify a factor of two for a pure octave. If total child motion $L$ already contains the parent $P$, then the proposed parent plus half the child-specific part is

$$
P+\tfrac12(L-P)=\tfrac12(P+L).
$$

[T339](<../../analysis/llm_training_dynamics/T339_LLM_TRAINING_PARENT_PLUS_CHILD_REPORT_2026-08-04.md#L28>) checked the equality on 11,792 targets. The identity explains why the literal $P+L/2$ double counts part of the parent. It does not give independent experimental support for the factor one half.

## The ocean example

[ENSO T338](<../../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/t338_enso_three_tier_transport.py#L283>) starts with a scaled ocean reading $O$ and a scaled, sign-reversed atmospheric reading $A$. Separate each into positive and negative parts. This makes four nonnegative entries from two signed numbers. Let

$$
S=|O|+|A|,\qquad P=\frac{\max(O,0)+\max(A,0)}{S},\qquad
x=2P=1+\frac{O+A}{S}.
$$

Here $S$ is activity on the chosen scale. It has no automatic interpretation as physical energy or spatial expansion. All 252 analysed months have $S>0$. Both nonnegative gives 2. Both nonpositive gives 0. At an interior point the signs differ. Consequently the endpoints hide whole ranges of different input pairs. A physical system need not stop when the displayed coordinate stops.

Let $e$ be the atmosphere's share of the positive branch and $l$ its share of the negative branch. Each is half the corresponding recorded child ARA. An absent branch has zero weight, so its unused share can be set to zero. The inverse is

$$
O=S[P(1-e)-(1-P)(1-l)],\qquad
A=S[Pe-(1-P)l].
$$

The [recheck](check.py) applied this inverse to the [archived months](<../../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/T338_ENSO_THREE_TIER_TRANSPORT_COORDINATES.csv#L302>) and compared against both signed series. Largest absolute errors were $6.66\times10^{-16}$ for the ocean and $4.44\times10^{-16}$ for the atmosphere.

**A further consequence.** Even keeping the total is sometimes insufficient. The pairs $(O,A)=(-3,-1)$ and $(-1,-3)$ have exactly the same $x=0$ and $S=4$. Their negative-branch child readings are 0.5 and 1.5. The identity of the leading participant lives in that child. This is why simply asking for “more scale” can fail even when the measured magnitude is exact.

### Separating a return, a departure and a direction

The [original score](<../../TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/t338_enso_three_tier_transport.py#L123>) excludes zero changes and zero predictors. For every start month in the observation window I compared the parent two months later with its initial value, using exact equality of the stored numeric coordinates. There are no zero flow signs or exactly central starts in those 250 windows. Raw inputs changed means that at least one of the two raw index values differed at the endpoints. It says nothing about what happened between samples.

| Starting position | Windows | Same end reading | Changed end reading | Inflow direction score on changes | Always guess toward 1 on changes |
|---|---:|---:|---:|---:|---:|
| At a pole | 196 | 151 | 45 | 55.43% | 100% |
| Strictly inside | 54 | 0 | 54 | 67.05% | 45.45% |
| All | 250 | 151 | 99 | 62.41% | 70.74% |

Scores are balanced accuracy, the average of the two direction recalls. The aggregate recalculates the recalls over all eligible rows. The 100% is forced by conditioning on change at a boundary. From 0 the only possible nonzero displacement is positive, and from 2 it is negative. The simple comparison wins overall, while **flow wins on the interior subset**, where both directions are geometrically possible.

At a pole the informative question becomes **will the reading be away from this pole two months later?** Define inward as a positive flow at 0 or a negative flow at 2. We can answer on every pole start, including ties.

| Start | Away after inward flow | Away after outward flow |
|---|---:|---:|
| 0 | 14/37 = 37.8% | 9/87 = 10.3% |
| 2 | 11/22 = 50.0% | 11/50 = 22.0% |
| Both | **25/59 = 42.4%** | **20/137 = 14.6%** |

Using inward flow to predict departure gives sensitivity $25/45$ and specificity $117/151$, hence 66.52% balanced accuracy. Most inward readings still ended on the same pole. The 25 departures in the inward group are different windows from the 25 returns with a distinct middle point. The equal counts are coincidental.

These are **new retrospective comparisons**. They reuse a known evaluation period, overlap in calendar time and share inputs with the earlier work. The archived interval for the original score cannot be applied to these subgroups. In a future evaluation keep ties, freeze the split into pole and interior at the starting date, compare both questions against a history-based forecast, and separate time blocks. The [window CSV](enso_windows.csv) includes all endpoints, middle readings, raw-change flags and signs needed to inspect the new counts.

## When does five give Time?

Suppose a signal advances one edge per step around an $n$-cycle and changes phase sign at every edge. After $k$ steps its position is $k\bmod n$ and its phase is $(-1)^k$ times the initial phase. Returning to both requires a multiple of $n$ that is even. The first such step is $\operatorname{lcm}(n,2)$.

| Cycle | First position return | Phase then | First joint return |
|---|---:|---|---:|
| Triangle | 3 | Reversed | 6 |
| Square | 4 | Restored | 4 |
| Pentagon | 5 | Reversed | 10 |
| Hexagon | 6 | Restored | 6 |

This [older phase calculation](<../../6.1 Terra/ARA_WHEN_A_PHASE_RETURNS_TO_THE_SAME_VERTEX_2026-12-14.md#L88>) is an exact distinction between the two vertical lines of the proposed flip. It also applies to 7, 8 and higher cycles. Oddness accounts for the doubling. Selecting the pentagon as Time requires an extra rule. The rank flip from parent role to child role and the switch on each physical edge are two assumptions.

**One exact bridge within Dylan's proposal.** The triangle after two laps and the hexagon after one lap both restore position and phase in six equal steps. The two trajectories visit different numbers of vertices. Even a perfect clock reading of six steps cannot tell us which spatial route occurred. A second observation that identifies distinct positions can separate them. The square and pentagon do not share this equality. They return jointly at four and ten steps. I would preserve that asymmetry between the two pairs.

**A genuine fifth step or a sixth step hidden?** The [legacy contraction](<../../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md#L2398>) merges two neighbouring vertices of a six-cycle. If the physical circuit still has six switches, one recorded step can hide two. The phase then returns after five visible steps. If the physical circuit has only five switches, it returns reversed and needs another lap to restore both. A marked phase observed at the same place on the next lap distinguishes these models under the switch assumption. Contracting a graph alone cannot tell us how many physical switches remain.

With six equally likely starting vertices and one pair merged, a third of observations land on the ambiguous combined vertex. There two equally likely preimages remain. The mean missing information is therefore $(2/6)\times1=1/3$ bit. This is the [legacy entropy argument](<../../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md#L2417>) with explicit probabilities. Different occupancy changes the loss. The arithmetic costs neither a fixed amount of energy nor a fixed amount of time.

**Scale and Time as the inner pair.** A circuit of length $L$ traversed at constant speed $v>0$ takes $T=L/v$. At fixed $v$, shortening the circuit doubles frequency if length halves. Speed itself stays fixed. Conversely, a static shape with specified contacts and size can be traversed at $v$ or $2v$, in either direction. It admits multiple durations and directions. To infer a duration from Connection and Scale, a law for the rate or another clock reference is required. An ordered return, a direction and a duration are separate answers.

## What changes at six?

For a regular triangle on a circle of radius $R$, the vertices have angles $0,120,240$ degrees. Add 180 degrees to each. The sorted union visits every 60 degrees, giving a [regular hexagon](<../../ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md#L2367>). The areas are

$$
A_3=\frac{3\sqrt3}{4}R^2,\qquad A_6=\frac{3\sqrt3}{2}R^2=2A_3.
$$

This is exact at equal circumradius. The triangles overlap and leave gaps in the hexagon. The area ratio compares shapes. It does not divide the hexagon into two non-overlapping triangles. The pentagon's factor of two counts steps to phase restoration. It has different units and follows from a different rule.

**Why a sixth reading may help.** Measure vertices 1 through 5 of a proposed alternating pair. Triangle 1,3,5 now has a measured area. Triangle 2,4,6 has only its base. In one admissible completion put vertex 6 at its regular position. In a second move it halfway toward the midpoint of the 2,4 base. All five earlier positions remain identical. The second triangle now has half its former area. This verifies the extra information supplied by an independent sixth observation *when distortion of that vertex is allowed*. If regularity is assumed exactly, the missing point can already be predicted. Measuring it checks that assumption.

**A spatial caution.** Three non-collinear points determine a circle in their plane. Four non-coplanar points determine a sphere in three dimensions, as subtracting the first squared-distance equation from the other three gives three independent linear equations for the centre. Six points on the same circle in one plane admit spheres with centres anywhere along the normal through the circle centre. At height $h$ the sphere radius is $\sqrt{R^2+h^2}$. The content and arrangement of the observations matter more than their number for that question.

**Connection and Space as the outer pair.** If each of $N$ contacts needs at least area $a>0$ and the patches cannot overlap, available area must be at least $Na$. A spherical surface then requires $R\ge\sqrt{Na/(4\pi)}$. Sharing patches or shrinking them breaks that inference. In the [beeswax example](<../../6.1 Terra/ARA_BEESWAX_SCALE_AND_THE_SUN_2026-12-19.md#L13>), regular hexagons with width $w$ have perimeter $2\sqrt3w$ and area $\sqrt3 w^2/2$. Dividing boundary by two because walls are shared gives $2/w$ per unit area. This is a distinct route to more contact in the same space.

**Why the labels alone cannot force the pairs.** The outer 3 and 6 sum to 9, as do the inner 4 and 5. This follows for the ends and middle of any four consecutive integers. Only the outer pair has a numerical ratio of two. The [shared-reference extension](<../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#L36>) gives $3+3-1=5$ if two triples share exactly one reference and $3+3=6$ if they share none. These counts describe overlap. They do not assign physical meanings, select regular angles or choose the direction of causation.

## The hydrogen check

In [T498](<../../analysis/hydrogen/T498_hydrogen_family/README.md#L81>), let $N$ count particles in a selected region of a two-particle system. Write $p_j=P(N=j)$, $x=E[N]$, $s=2p_1$ and $\delta=2\operatorname{Var}(N)$. Then

$$
E[(N-1)^2]=p_0+p_2=1-p_1
=\operatorname{Var}(N)+(x-1)^2.
$$

Consequently

$$
s+\delta+2(x-1)^2=2,\qquad s+\delta=2[1-(x-1)^2].
$$

This is twice the squared height of the unit semicircle centred at 1. The maximum at the ridge and the zeros at the poles follow from counting. At the ridge all three possibilities $N=1$ always, $N=0$ or 2 equally often, and intermediate mixtures can give the same total. Their split between $s$ and $\delta$ differs. That is an especially clear example of a Te-ARA total preserving the whole while the children distinguish its composition.

## What would distinguish the order?

This is a proposed test of Dylan's interpretation. The examples above are existing results or retrospective arithmetic. **No new physical trial has been run.**

1. **Define the two answers.** For Time, predict whether the next visit to a marked place carries the same phase. Score elapsed duration separately. For Space, predict the signed area and orientation of a second triangle relative to the first. Name the allowed distortions and the measurement tolerance first.
2. **Hold the first information fixed.** Track a marked loop with a phase sensor and an independent camera. Record which marker, which partner, the exchange trace and the calibrated reference span. State whether each record is one number, a time series or a set of landmarks. Hide the return phase, clock interval and final corner. Use the same observations for competing explanations.
3. **Try the strongest claim first.** If Connection and Scale alone confirm Time, predict the return from those four roles before reading the fifth. Compare a five-switch loop with a six-switch loop whose double step is concealed. If both are admissible and give the same four observations but opposite return phases, the four roles are insufficient for that target. Recording the fifth would still resolve it. That is a weaker, useful claim.
4. **Keep timing fixed while varying shape.** Match the measured returns and first five positions across two configurations with different last corners. Check whether the spatial prediction remains ambiguous until an independently measured spatial reference enters. Also test a regular control where the sixth point is predictable from the others. Never use the held-out corner itself as a predictor of its own position. Use a separate view or distance to predict area and keep the camera truth sealed.
5. **Swap what arrives last.** Supply the independent spatial reading before the phase reading on matched trials. If Space can be confirmed first, this ordering belongs to the observation procedure in that setup. If the ordering survives the swap, missing-sensor controls and a new family of loops, we have evidence for a more specific constraint. An assumed switch rule alone cannot establish a physical origin of time or space.

The decisive distinction is between **the fifth measurement checking a prediction already implied by the first four** and **the fifth measurement supplying the missing answer**. This is the distinction I would preserve in every future ARA test card.

[Back to overview](README.md) · [Evidence](EVIDENCE.md) · [Source index](sources.csv)
