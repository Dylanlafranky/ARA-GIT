# T432 — Persistent Whole-Identity Meristem Lineage

**Frozen:** 25 August 2026, before downloading or inspecting any T432 target image

**Status:** predeclared empirical ARA test

## Test identity

- **Who:** four complete *Arabidopsis thaliana* shoot-apical meristems: E35-LD-SAM4, E35-LD-SAM6, E37-LD-SAM5 and E37-LD-SAM7.
- **What:** one parent boundary, persistent biological child/primordium identities, and each child's ordered angular and radial relation to the same parent.
- **When:** raw observations at 0, 5, 10 and 14 hours. Zero and 5 hours define the early relation; 10 hours is the within-identity validation slice; 14 hours is the future holdout slice.
- **Where:** the registered surface-facing parent cut. PI cell-wall structure supplies registration and lineage continuity; PIN1 supplies an independent connection/orientation field; CLV3 supplies a parent-centre crosscheck. Each retained coordinate has its own declared ARA interpretation.
- **Why:** T431 reconstructed anonymous children independently in each frame. T432 asks the stronger question: does a frozen asymmetric generator preserve and predict a complete circular identity when the same children are followed through time?
- **How:** register the raw images without an angular candidate; track child identity through PI/PIN1 continuity; estimate early parent growth and child traversal from 0→5 h; predict 10 h and then untouched 14 h positions under exact Phi and frozen competitors.

## ARA identity and cut

The parent is the complete meristem visible in one registered surface cut. A child is a persistent primordium/convergence lineage, not a peak re-detected and re-ranked independently in every frame.

For each identity and time, child positions are expressed relative to the parent centre and boundary:

\[
r_{i,t}=\frac{\lVert p_{i,t}-c_t\rVert}{R_t},
\qquad
\theta_{i,t}=\operatorname{atan2}(p_{i,t}-c_t).
\]

The ordinary parent ARA is the declared 0–2 diameter coordinate. The generator under test is a same-parent, ordered child-to-child relation around the complete circular identity; it is not a claim that every temporal displacement is Phi. Octave scaling and within-identity ARA position remain distinct projections of the same geometry.

## Source and identity split

Use Zenodo record 3737795, qDII-CLV3-PIN1-PI files only.

- **Development identities:** E35-LD-SAM4 and E35-LD-SAM6.
- **Untouched identity holdouts:** E37-LD-SAM5 and E37-LD-SAM7.

All four time points may be processed geometrically for registration and lineage continuity. Model selection, threshold selection and any fitted generator are restricted to E35. E37 target scores must not be inspected until all E35 choices are frozen in an amendment hash.

## Source-channel rules

1. PI is the primary registration and persistent-boundary channel.
2. PIN1 is the primary independent connection/orientation channel.
3. CLV3 is a parent-centre crosscheck, not the sole boundary detector.
4. DII and TagBFP may be used only as declared quality crosschecks unless a pre-target amendment promotes them.
5. Published primordium labels or alignments that explicitly assume a golden angle are forbidden for target construction.
6. No candidate generator may influence registration, centre selection, segmentation, lineage linking or birth ordering.

## Persistent-lineage construction

1. Register 5, 10 and 14 h PI volumes to 0 h using translation, rotation and scale estimated from PI structure only.
2. Derive a surface projection consistently across all times of an identity.
3. Detect candidate primordium/convergence centres from PIN1 after registration.
4. Link candidates across adjacent times by a cost using registered distance, PI neighbourhood similarity and PIN1 neighbourhood similarity. No angular-step prior is permitted.
5. A persistent lineage must appear in at least three consecutive observations or be a newly born inner child at the final holdout with clear PIN1/PI support.
6. Resolve ambiguous links without looking at Phi or any competitor. Ambiguous children remain explicitly unresolved rather than being forced into a sequence.
7. Birth order is set by first appearance, with radial ordering used only to break same-time ties. Handedness is learned on development identities only.

## Frozen generator candidates

Candidate angular increments are measured around one full turn:

| Candidate | Increment |
|---|---:|
| exact Phi | \(360/\varphi^2\) degrees |
| 3/8 | \(135^\circ\) |
| Fibonacci 8/21 | \(360(8/21)\) degrees |
| \(1/e\) | \(360/e\) degrees |
| \(\sqrt2-1\) | \(360(\sqrt2-1)\) degrees |
| quarter turn | \(90^\circ\) |
| half turn | \(180^\circ\) |
| development-fitted recurrence | fitted on E35 only within \([45^\circ,180^\circ]\) |
| nearest-available-space | deterministic packing control |

Each fixed candidate may learn only phase and handedness from E35 early observations. The fitted recurrence may additionally learn its increment from E35. Parent growth and individual radial traversal are estimated from each identity's 0→5 h history without using 10 h or 14 h positions.

## Prediction targets

### Target A — within-identity future geometry

For each E35 identity, predict persistent-child positions at 10 h and 14 h from 0→5 h. The 10 h slice is validation; the 14 h slice is held out until all extraction settings are frozen.

### Target B — untouched identity transfer

Apply the entire E35-frozen extraction and candidate comparison to E37-LD-SAM5 and E37-LD-SAM7. Within each E37 identity, 0→5 h may set its parent centre, scale, phase, handedness and radial velocity, but may not select among generator candidates. Predict both 10 h and 14 h.

### Target C — newly born child

Where a new inner child appears after 5 h, predict its angular sector from the preceding persistent birth sequence. Score this separately from already persistent children.

## Primary and secondary scores

Primary score: identity-balanced mean Cartesian error in units of parent radius over E37 14 h persistent children.

Secondary scores:

- angular mean absolute error;
- radial mean absolute error;
- 90th-percentile Cartesian error;
- collision count and minimum clearance;
- whole-parent angular coverage;
- correct sector for newly born children;
- consistency of candidate rank at 10 h and 14 h;
- E35 validation and holdout results, reported separately from E37.

Matching is by persistent lineage identifier. Hungarian anonymous matching is a diagnostic only and may not be the primary score.

## Mechanism-breaking controls

- random angular increments;
- shuffled persistent-lineage identifiers;
- reversed chronological order;
- destroyed phase continuity;
- time-shuffled PIN1 against PI;
- parent-centre perturbation within its measured uncertainty;
- lineage-preserving but child-order-shuffled control.

Null draws use a fixed seed of `43220260825` and at least 2,000 draws per stochastic control.

## Data-quality gates

The empirical interpretation is invalid if any of the following fails:

1. channel identity and voxel scale are recoverable from source metadata;
2. every time point registers to its identity's 0 h PI reference with a reported residual;
3. the parent boundary is visible across all four times;
4. at least five persistent children survive to 14 h in each identity, or the result is labelled underpowered;
5. at least 70% of scored 14 h children have unambiguous lineage links;
6. no target construction imports the published golden-angle alignment;
7. source hashes, extraction parameters and protocol hashes are recorded;
8. E37 targets remain unopened until the E35 extraction amendment is frozen.

## Decision rules

**Phi-specific support** requires all of the following:

1. exact Phi has the lowest primary E37 14 h error;
2. exact Phi beats every named fixed and fitted competitor on both E37 identities separately;
3. exact Phi remains first or statistically tied first at both E37 10 h and 14 h;
4. every mechanism-breaking null gives \(p<0.05\);
5. exact Phi wins both persistent-child and new-child sector targets;
6. all data-quality gates pass.

**Structured non-closing support without Phi specificity** is reported if an irrational/quasiperiodic candidate family beats rational, packing and destroyed-lineage controls, but exact Phi does not uniquely win.

**No support** is reported if ordered lineage does not beat the controls or if Phi loses reproducibly to a named competitor.

**Unresolved / instrument-limited** is reported if numerical scores are reproducible but lineage or registration gates fail.

## Scope fence

This test can support or weaken a Phi-specific whole-identity generator in this meristem lineage. It cannot by itself establish Phi as a universal ARA handover constant, prove the universal fractal-sphere hypothesis, or turn a mathematical identity into an empirical law.
