# T464 findings — historical relation carryover through a child handover

## Result first

T464 recovered a real, temporally local bridge in historical excess path across exact bacterial division handovers, but that bridge is too small and insufficiently transferable to call a strong predictive parent variable.

The test retained 20,234 exact k→k+1 handovers across 1,070 parent-cell lifespans. It excluded 2,316 row-adjacent cycle pairs because their event markers were not exactly continuous; no pair was admitted merely because it appeared next in an output table.

After removing the effect of each cycle's duration, start and end length, net growth and parent maturity, then centring residual history inside each parent, excess path remained associated across the immediately adjacent handover:

- Development Cell 1: Spearman rho = 0.217;
- untouched Holdout Cell 1: rho = 0.220;
- Lineage transfer Cell 2: rho = 0.175;
- Lineage transfer Cell 3: rho = 0.313.

The holdout value is far outside its within-parent receiver-order null: null 95% interval 0.0001–0.0723, p = 0.00050. CellNum 2 also gives p = 0.00050 and CellNum 3 p = 0.0175.

The association decays with separation in the untouched holdout:

- lag 1: rho = 0.220;
- lag 2: rho = 0.139;
- lag 3: rho = 0.0676.

That is the strongest evidence in this test. It locates the effect at or near the handover rather than as a generic parent-lifespan trend.

## What the handover windows show

All donor-history groups undergo a similar physical division reset. In the untouched holdout, the median log length ratio at the first +4-minute receiver observation is approximately -0.55 to -0.60, corresponding to the receiver being around 55–58% of the donor's handover length.

The exported historical coordinate resets to zero for the newly measured receiver path because a new child path begins. It then partially re-separates by donor history. At +20 minutes:

- high donor-history cycles have median receiver excess 0.989;
- middle donor-history cycles have median receiver excess 0.880;
- low donor-history cycles have median receiver excess 0.748.

The observed size trajectory separates much less. This is consistent with a relation-history bridge that is not reducible to the immediate physical size reset, but it remains descriptive stratification rather than a causal mechanism.

## Why the predictive gate remains narrow

Adding pre-handover excess and signed orientation to the ordinary state baseline improves untouched next-cycle excess MAE from 2.785 to 2.761: a gain of 0.87%. The folder-cluster bootstrap 95% interval is -0.04% to 1.93%, so zero improvement remains plausible and the frozen 2% gate fails.

The same model:

- worsens CellNum 2 MAE by 0.23%;
- improves CellNum 3 MAE by 0.27% while reducing R²;
- does not improve orientation, next-cycle duration, net growth or early eight-minute growth by the frozen 2% threshold.

Winsorising the predictors raises holdout gain to 1.29%. Replacing excess with tortuosity raises it to 1.51%. Both remain below the frozen threshold and were sensitivity analyses, not new primary models.

The combination of a strong rank/order signal and weak MAE improvement suggests a modest, distributed or nonlinear persistence rather than a large additive amount carried unchanged across division.

## ARA interpretation

- **Resolved state:** largely resets through the division handover.
- **Historical amount:** its child-local coordinate restarts, but the receiver's subsequent route remains statistically conditioned by the donor's unresolved excess.
- **Orientation:** does not transfer independently in a useful predictive form here.
- **Scale:** the effect is strongest across the immediately neighbouring child cycles and weakens over later children.
- **Status:** local or cohort-specific carryover candidate, not a recovered universal Time parent.

Two of six frozen gates pass: direct sequential order and lag decay. The other four—useful primary prediction, orientation prediction, secondary physical outcomes and both-lineage transfer—fail.

The most defensible statement is:

> Pre-handover relational excess leaves a measurable statistical imprint on the immediately following child path, even after ordinary state and stable within-parent differences are removed; the imprint is temporally local but presently too weak and inconsistent for a strong predictive or causal claim.

## Important source correction

T463's step export used the column name `length` for the length-only 0–2 ARA coordinate, overwriting its temporary physical-length field. T464 therefore reloads physical length directly from the public source by exact Folder, SliceNum, CellNum and frame. No cycle was excluded because of this interface correction, and the final source lengths and boundary outcomes were independently traced in validation.

## Limits

The relation is observational. A persistent physiological state could cause both donor and receiver excess without E itself being transmitted. The within-parent centring and order permutation remove stable parent offsets, but not all slowly varying hidden states. Length is the only continuously sampled physical state channel. The +4-minute first receiver observation means the molecular division event and immediate post-division interval are not directly resolved.

CellNum 2 and CellNum 3 are lineage branches inside the same study, not independent media. Evolutionary inheritance is an appropriate future scale analogue, but T464 does not test species evolution, genes, selection or heredity.

## Smart next test

Keep the exact handover and residual sequence design, but add a second independently observed physiological channel sampled on both sides of division. Test whether pre-handover E predicts that channel's post-handover trajectory and whether including the channel removes or strengthens the E bridge.

- If E remains after the physiological channel, historical geometry has independent carryover value.
- If E disappears, it is a useful shadow of that hidden state rather than the parent variable itself.
- If E strengthens and transfers across an independent experiment, it becomes a credible higher-scale relational-memory candidate.

