# Paper V2 review — 19 September 2026

**Reviewer:** Codex, AI-assisted internal review requested by Dylan.  
**Disposition:** substantial working manuscript; scientific and editorial revision needed before release.  
**Reviewed source:** [ARA_PAPER_V2_MANUSCRIPT.md](ARA_PAPER_V2_MANUSCRIPT.md), SHA-256 `9C67930FF1CF5EEF30EEA3855A72CE60C3ABD41A01B6F64F140F9EE02CEE5114`. Line references below refer to this snapshot.

This is a manuscript/source-consistency review, not independent human peer review or a numerical replication. The manuscript, migration table, selected canonical definitions, source reports, one forecast implementation, later theory/results and saved HTML were inspected. Selected reported numbers were checked against their source reports. No scientific test was run, no claim status changed, and the manuscript was not edited. Private prime research was not inspected or incorporated. The existing PDF was not visually reviewed.

## Overall assessment

The manuscript already contains a useful framework explanation, explicit claim classes, substantial crosswalks, positive and negative case studies, and a candid AI-assistance statement. Preserve those features and the prominent statement of the generative hypothesis.

The principal release issues are internal coordinate inconsistencies, a few incomplete mathematical statements, missing developments after early August, and incomplete evidence navigation. The current source contains approximately 15,449 whitespace-delimited tokens, no embedded figures and no internal Markdown links. Its saved HTML is stale: it omits T341, which is present in the manuscript. This needs more than figure selection alone.

## A. Corrections needed before release

### R01 — Phase allocation and traversal orientation switch without an explicit map

**Locations:** §§4.2, 5.1 and 12.4; lines 308–322, 403 and 1286–1293.

The explicit allocation is `t_A=2-x`, `t_B=x`. Thus `x>1` is B-heavy in that chart. Section 5.1 calls the above-ridge part A-leading and the below-ridge part B-leading, without announcing a new orientation or observable. Section 12.4 places complete Connection occupation at 2 when Connection is launched from 0, although under §4.2 the source-side A allocation is then zero.

This may reflect a switch between **progress of the A wave** and **present allocation to A**, rather than an incorrect intended geometry. Those are different quantities. Declare their relation explicitly, or use one allocation convention consistently. Domain-specific reversal remains allowed; an unannounced reversal does not. Check the companion axiomatic too, since some inherited wording is shared.

### R02 — A projection coefficient, a projected reading and a fraction of the parent are conflated

**Locations:** §§5.2–5.3 versus §12.2 and Appendix A; lines 422–450, 1270 and 1520.

The equations give `c_B=x_c/2`: a child ridge of 1 reads as 0.5, and a child endpoint of 2 reads as 1. Section 12.2 and the glossary instead say a complete child contributes **total parent weight 0.5**, divided by its internal poles. The text does not supply a conversion reconciling these statements.

Distinguish: (a) multiplying a native reading by one half; (b) the resulting value in parent coordinate units; (c) a fraction of a parent total of 2. For example, a reading of 1 is half of a total-2 parent, while a reading of 0.5 is one quarter. Do not resolve this by silently changing the geometry. Publish a labelled child-to-parent numerical example and align the abstract, main equations and glossary with it.

The [current axiomatic, Definition A13](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md) supports the directional equations and explicitly says the two alternative directional readings must not automatically be added.

### R03 — Physical octave scaling is not derived by normalization alone

**Locations:** §§4.1–4.2 and 5.1; especially lines 261–269 and 385–405.

The complementary construction gives `t_A+t_B=2` exactly. Two full directed paths each of coordinate length 2 give a gross count of 4. These are correct under the stated counting conventions. They do not by themselves derive physical opposition or `Lambda_(k+1)=2 Lambda_k`.

Two physical quantities of magnitude 10 and 30 can each be normalized to total 2. Their physical ratio is still 3. To obtain an ideal doubling relation, specify the additional composition rule, equal-scale assumption and additive quantity that define a pure octave. A physical implementation then tests that rule.

Retain the same-geometry interpretation as the modelling proposal, but label the steps as definitions/assumptions or conditional consequences. Avoid presenting a dimensional scale law as forced by a dimensionless normalization. The later [T474 result](../analysis/irrationality_di_ara/T474_octave_legacy_availability/results/T474_RESULT.json) explicitly does not support its tested universal 2:1 construction; that result needs to accompany the updated discussion.

### R04 — The LLM forecast equation omits the state update

**Location:** §10.4, lines 1124–1128.

The manuscript writes the next child value as half child flow plus half parent flow. The [T338 implementation](../analysis/llm_training_dynamics/run_t338_llm_training_di_ara.py), lines 131–143, actually forms a forecast flow and then uses `pred_log = current_log + flow * dt`.

A faithful notation is:

\[
\widehat v=\tfrac12 v_{\rm child}+\tfrac12 v_{\rm parent},\qquad
\widehat y_{n+1}=y_n+\widehat v\,(\tau_{n+1}-\tau_n),
\]

where `y` is log activation and `tau=log2(step+1)` is the training coordinate. If the intended equation describes only flow, label its left-hand side as flow. Also replace “a true scale rule” at line 1154 with language that does not assume the empirical truth of the proposed rule after showing an algebraic identity.

### R05 — The harmonic-oscillator reconstruction needs an additional sign distinction

**Location:** §9.6, lines 999–1013.

The circle and allocation equations are correct for the stated positive-energy oscillator. However, the claim that a quadrant “or an equivalent derivative” completes the state is insufficient if the derivative means the derivative of the displayed energy coordinate.

Both `(Q,P)` and `(-Q,-P)` have the same `x_H=2P²/(Q²+P²)` and the same `dx_H/dt=-4 omega P Q/(Q²+P²)`. The antipodal states remain distinct. Retain the quadrant/sign information, or specify precisely which additional observable makes reconstruction unique. Native energy is also needed for amplitude. State `m>0`, `k>0`, `omega=sqrt(k/m)` and `H>0`; at `H=0` the allocation ratio is undefined.

### R06 — Complex phase needs branch, sampling and zero-value conditions

**Location:** §§13.1–13.3, lines 1313–1355.

For positive real `r_0`, `arg z=omega t` is an unwrapped-phase statement; principal argument is only defined modulo `2 pi`. The quotient `z_(n+1)/z_n` requires a nonzero denominator, and a finite logarithmic rate requires nonzero numerator too. A sampled phase increment cannot identify arbitrarily many turns between observations without an unwrapping/sampling assumption.

Specify unwrapped versus principal phase, how ties at the branch cut are treated, what happens at zero magnitude, and the assumed observable turn range. Rational phase rotation closes its **phase address**, but a growing or contracting radius need not return to the same full state. Finite empirical non-return does not establish mathematical irrationality.

### R07 — Q25's headline comparator uses different eligible sets

**Location:** §10.2.3, line 1094.

The quoted MAEs match the source, but `0.12394` for ARA and `0.08687` for the physical midpoint are not the clean matched-set comparison. The [Q25 report](../analysis/quantum/Q25_ARA9_BLIND_MISSING_CUT_REPORT_2026-07-26.md) gives ARA `0.11320` versus midpoint `0.08687` on the same 37 eligible records. Report that matched comparison as well.

Explain that the 81 predictions comprise 45 primary hidden-cell cases from five matrices plus 36 secondary cases from four measurement operators. They are not 81 independent experimental identities. The **not-supported** verdict remains unchanged.

## B. Mathematical definitions needing sharper boundaries

### R08 — State what makes a measurement a compatible cut of the geometry

**Locations:** §§3.1, 6.4 and 7.3.

Three definitions need more detail for another researcher to implement them:

- `Omega=(boundary, rung, window, orientation, retained relations)` primarily specifies the measurement context. Give the physical state/data and the actual measurement map for at least one complete example, so `P_n(Omega)` is executable.
- Decide when “projection” means a literal geometric projection and when it means a typed measurement. If two readings are orthogonal projections of a point on one unit sphere, they obey `(x-1)²+(y-1)² <= 1`; arbitrary pairs in `[0,2]²` need not. Two independently normalized ARA relations may legitimately use the square, but their embedding into the parent sphere needs its own map. This is a request for a distinction, not a claim that the Di-ARA square is automatically wrong.
- `f(-ell)=2-f(ell)` establishes reflection symmetry, not invertibility. The constant function `f=1` satisfies it and discards all ratio information. Require injectivity/monotonicity when claiming a reversible log coordinate; label non-injective instruments as lossy.

The [axiomatic's symmetric sum/difference construction](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md), including `x_P=1+cos(theta)`, is a useful existing bridge to add. Preserve its equal-branch/orthogonality assumptions and explain that its angle is not automatically the angle in every other ARA instrument.

## C. Material to add or update

### R09 — Distinguish state Di-ARA from path/history Di-ARA

**Location:** §13 and the abstract. The paper currently presents primarily the earlier radial/turning instrument.

Add the later distinction between `D_state=(x_L,x_C)` and the history object retaining address openness, history-residual predictability and the full closure-history curve. Link [T348](../analysis/irrationality_path_calibration/T348_IRRATIONALITY_PATH_KNOWN_REFEREE_REPORT_2026-08-11.md) and [T349](../analysis/irrationality_path_calibration/T349_STATE_HISTORY_DI_ARA_INTERFACE_REPORT_2026-08-11.md).

Their status is **synthetic instrument/interface calibration**. Include the deterministic-chaos limitation and explain that the instruments are not interchangeable. This is central current methodology, not an optional additional example. Do not describe the older state instrument as having been abolished.

### R10 — Give the recent Time/Connection programme a bounded account

**Locations:** §§10, 12.5, 13 and 14.

The manuscript does not include the mature historical-relation/receiving-function question. Add a concise subsection covering:

- the [current working theory](../ARA_TIME_FACING_COMPONENT_WORKING_THEORY.md): local Connection Phase A versus Time Phase B; historical `R_AB` as a trace rather than Time itself; RRDD and receiving quality as proposed components;
- the local versus higher-parent rung distinction, so “Time,” “Connection” and “Space” are not collapsed across scales;
- a balanced selection of recent results, including the explicit [T474 failure boundary](../analysis/irrationality_di_ara/T474_octave_legacy_availability/results/T474_RESULT.json);
- [T475 battery history](../analysis/battery_ara_application/BATTERY_ARA_HISTORY_REPORT.md) as descriptive measured geometry, with metric/window dependence and no established causal Time or health score;
- [T476](../analysis/battery_ara_function_bridge/results/preparation_status.json) as pending source access in the saved status: no empirical forecast result exists there.

The [recent-work orientation](../analysis/REVIEWER_ORIENTATION_RECENT_TIME_WORK_2026-09-11.md) is a navigation aid, not a substitute for the primary test artifacts. Select the essential tests rather than adding the whole chronology. The recent polygon musing can remain outside this release's evidence section.

### R11 — Restore the discovery route and the Lorentz example

**Locations:** §§1.4, 2.6 and 9.

The paper distinguishes the original preprint from the current formalism, but does not adequately show that the broad circle/wave/coupling ideas already existed before the later axiomatic. Add a compact, source-linked timeline that distinguishes earliest documented concept, later executable rule, formalization and subsequent test. The [early-provenance audit](../analysis/REVIEWER_ORIENTATION_EARLY_GEOMETRY_PROVENANCE_2026-09-11.md) identifies specific transcript passages and Git commits to use. Do not imply every modern rule was frozen in May, or that absence from the first paper means absence from the earlier thinking.

The Lorentz-force route is absent from the manuscript despite its relevance to the framework's treatment of retained child relations. Add a worked example from [MX4](../analysis/electromagnetism/MX4_LORENTZ_ARA_DATA_REPORT.md) and [MX5](../analysis/electromagnetism/MX5_CHILD_ARA_TEARA_CLOSURE_REPORT.md), or a concise box linking to it. Show separately the exact particle-level force-channel representation, failure of naive grid aggregation, missing covariance and partial compressed repair. This uses a simulation snapshot and is not independent dynamical confirmation or an ARA derivation of the Lorentz law. The [physical-laws crosswalk](../ARA_PHYSICAL_LAWS_CROSSWALK.md) already distinguishes these evidential levels.

### R12 — Report evidence provenance and independence at test level

**Locations:** §§8, 10 and Appendices C/D.

Add columns for real measurement versus simulation/synthetic data; exploratory versus frozen analysis; prior data exposure; independent unit; strongest matched comparator; full-gate verdict; and validation type.

For example, [T341](../analysis/phi_calibration/T341_PURE_AXIS_DI_ARA_GRADIENT_REPORT_2026-08-05.md) explicitly says all three archives were already opened. It froze a new conditional question, not a pristine untouched-source discovery. “Holdout” alone does not tell a reader this. An AI-written independent validator also is not an outside human replication. Preserve both forms of work, named accurately.

Where newer methods are added, carry forward the [T343 causal-control audit](../analysis/irrationality_te_ara_multimedium/T343_BROKEN_CONTROL_TEMPORAL_LEAKAGE_AUDIT_REPORT_2026-08-05.md): a circular shift can expose future information in a forecast. This does not automatically invalidate descriptive order-shuffle tests; control validity depends on the question.

The claims-status file and prediction ledger need reconciliation with the selected later primary reports before being presented as a complete release index. Do not calculate evidence strength by adding gate counts across studies or treating many rows from one identity as independent replications.

## D. Reader navigation and publication readiness

### R13 — Build the actual breadcrumbs and rebuild the outputs

Twenty explicit repository-relative file references extracted from inline code resolved locally. That is useful, but none of the manuscript's internal references is a Markdown link; some entries point only to folders or unnamed reports. External readers still cannot follow the promised chain directly.

Assign stable claim/equation identifiers and link each selected empirical claim to a precise report, protocol version, script, result, validation artifact and source-data record. Give a minimal reproduction command and expected output per case. Pin public links to the release commit or versioned deposit. Verify availability in a fresh release package; existence on this machine is not proof that a reader can retrieve it.

The current saved HTML contains no T341 discussion, while the Markdown does. Rebuild HTML/PDF from the finalized source and record their source revision/checksum. Check the rendered equations, links, figure legibility and the PDF's date/footer. The builder currently hard-codes August 2026 in the footer. Several inline mathematical expressions are also plain parenthesized text, such as `(R_{AB})`, rather than properly delimited mathematics.

### R14 — Add a small set of explanatory figures and reduce repetition

Recommended figure sequence:

1. Whole circle/sphere, two phases, ridge, oriented diameter and one measured cut.
2. One identity viewed through different cuts, including what is preserved and what is lost.
3. A child-to-parent example distinguishing scale coefficient, projected coordinate and parent fraction.
4. State versus history: similar endpoints with different retained routes.
5. One fully worked crosswalk, followed by one empirical comparison against controls.

State which parts are measured, defined or hypothesized. These figures should teach the geometry rather than imply that a drawing is independent evidence.

Shorten the abstract's first-pass vocabulary load, add a concrete measurement example early, and consolidate repeated caveats without removing their scope from individual claims. Add a compact related-work comparison with established normalization, state-space reconstruction, coarse-graining and memory/forecasting methods. Clearly identify what is a renamed known operation and what additional restriction ARA proposes.

### R15 — Separate invalid tests from scientific falsification

**Locations:** §§2.4, 8.1 and 14.1.

Not every empirical observation must be preregistered; distinguish exploratory/descriptive evidence from confirmatory testing. Section 14.1 mixes leakage, post-hoc choices, tautological results, underdetermination and clean failed predictions. Give these separate dispositions: invalid evaluation, guaranteed mathematical result, unresolved measurement and valid negative result.

Keep the pre-test translation check, but make its written criteria usable by an outside researcher. A previously agreed operationalization that fails must retain its result; a later identified mismatch should be documented with specific reasons and a new test. Reader acceptance should not depend on learning an unwritten geometric convention after seeing the outcome.

## Checks that supported retaining the present text

- The reflection map, positive-ratio inverse, signed-flux factorization and integer parent/difference inverse are algebraically sound on their stated domains.
- The ideal oscillator circle and Hamiltonian flow equations are consistent after defining their parameters; the state-reconstruction qualification is identified above.
- The Maxwell passage correctly distinguishes perpendicular spatial fields from temporal anti-phase in a travelling vacuum wave. [MIT's electromagnetic-wave notes](https://ocw.mit.edu/courses/8-02t-electricity-and-magnetism-spring-2005/13e4e0069a9ffca5ae3f909083695c2b_chapte13em_waves.pdf) support that distinction. Add the nonzero-energy condition to the normalized allocation, and avoid implying a literal alternating E-to-B energy handover from the curl equations alone.
- Q16's balanced accuracy, parent cosines and shuffle threshold match its [report](../analysis/quantum/Q16_ARA2_RAW_FOUR_CHILD_REPORT_2026-07-25.md). Its caveats about prior exposure and acquisition archives should remain.
- Q25's reported values and failed-gate verdict match its source, subject to the matched-sample correction above.
- Selected T335 endpoint, null and lineage values match its [report](../analysis/hydraulics/T335_RIVER_IRRATIONALITY_DI_ARA_REPORT_2026-08-03.md). The [publisher's source article](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007387) confirms the experimental flume context and linked dataset; distinguish spatial bed paths from a measured temporal evolution.
- T338's holdout performance and loss to local trend match its report; its formula needs the state-update clarification.
- T341's numerical lead and failed stronger/universal gates match its source report.
- The distinctions among definitions, crosswalks, predictions and the open generative hypothesis, together with the AI-assistance statement, should remain central.

These checks do not certify every number, reference, theorem or software dependency in the paper. A complete release audit must still check the final selected evidence end to end.

## Recommended revision order

1. Resolve R01–R03 with a single labelled worked example and synchronize the affected axiomatic definitions.
2. Correct the equations and comparison details in R04–R08.
3. Add the essential later methodology/results and provenance in R09–R12, with a declared evidence cutoff date.
4. Build the figures, stable evidence links and concise reading route in R13–R15.
5. Reconcile the claims/migration companions, rebuild the outputs and check the complete release package before outside review.

The findings do not justify discarding the manuscript or declaring the framework invalid. They identify specific work required for readers to understand and independently assess the version being released.

## Follow-up — perspective clarification, 19 September 2026

Dylan explained that the recursive geometry is applied from multiple angles and to multiple identities, and that these applications can become mixed in the exposition. In response, manuscript §3.6 now distinguishes orientation, traversal, allocation, total participation, parent/child conversion, perpendicular state cuts and ordered history, with explicit examples. The original review and its line references remain tied to the snapshot hash above; lines in the edited manuscript have shifted.

R01 and R02 should be resolved by identifying the intended measurement perspective in each passage before changing a convention. The new section explains possible compatible readings; it does not certify an unstated transformation or resolve every existing passage. Formula/source mismatches and evidence-reporting issues remain separate. No empirical result or scientific claim status was changed by this editorial addition. HTML/PDF rebuilding remains part of the final revision workflow.
