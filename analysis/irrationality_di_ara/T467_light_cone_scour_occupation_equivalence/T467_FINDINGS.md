# T467 findings — light-cone / local-scour occupation equivalence

## Answer

T467 recovers a real apex-to-rim organizing geometry, but it does **not** support an ideal light cone and the complete local-scour cavity as the same occupation volume under one rescaling.

The strongest defensible ARA interpretation is narrower and more interesting:

> Cone-like geometry is present in some directional child cuts, while the whole scour identity is a compound, anisotropic occupation with a narrow deep core and a broad shallow apron.

## Source and relational address

The official FEUP NUMPIERS archive supplies 15 full XYZ bed surfaces, 15 centreline profiles, one continuous 11-day point-depth history, and a normalized depth/volume history. The surfaces are 15 independently restarted experiments stopped at durations from 5 minutes to 11 days under the same documented setup—not repeated scans of the same sediment bed.

- Physical parent: one complete sediment-bed + complex-pier experiment.
- Ensemble maturity: assigned duration under fixed hydraulic conditions.
- Connection/occupation: measured erosion depth below the original `z=0` bed.
- Traversal/reach: horizontal distance from the robust apex.
- Primary identity: the connected cavity with the greatest integrated eroded depth after sub-resolution fragment rejection.
- Light-cone reference: `r=tau`, with `r=rho/R` and `tau=1-d/dmax`.

The first 10 complete experiments through 36 hours are development data. The 48-hour, 72-hour, 5-day, 8-day and 11-day experiments are untouched holdouts.

## Main numerical results

- 15 physical experiments; 3.29–7.49 million XYZ rows each.
- 10 development experiments and 5 complete holdouts.
- Final registered depth: 19.27 cm, close to the published 19.8 cm equilibrium maximum.
- Linear cone median holdout RMSE: 0.1973 normalized depth.
- Median cone holdout volume IoU: 0.4716.
- Frozen development power exponent: `p=0.345`.
- Whole-experiment bootstrap 95% interval for development-stage median `p`: 0.23–0.53.
- Holdout median stage exponent: 0.55; holdout range 0.39–0.58.
- Literal linear cone exponent: `p=1`, excluded by the development interval.
- Individual holdout winner count: development smoother 3; linear cone 2.
- Correct isotropic registration mean holdout RMSE: 0.1991.
- Wrong obstruction-centre RMSE: 0.3868.
- Reverse-orientation RMSE: 0.4218.
- Depth-shuffled median RMSE: 0.3370; empirical one-sided `p=0.00398`.
- Direction-shuffled median RMSE: 0.2737; empirical one-sided `p=0.00398`.
- Direction-normalized actual RMSE: 0.2022, so permissive directional scaling does not rescue the cone.
- About 22% of holdout directional sectors have a fitted exponent between 0.8 and 1.2.
- The sub-linear exponent and partial 46–47% cone overlap survive 1, 2 and 5 mm erosion thresholds.

## What the residual geometry says

The median holdout cone residual changes sign around normalized reach `r≈0.8`:

- near the apex and through most of the inner bowl, residuals are negative, so the ideal cone assigns too much depth across the annulus;
- near the rim and beyond `r=1`, residuals become positive, so the observed cavity retains a shallow outer apron where the isotropic cone predicts little or no occupation.

This is why a cone can be the best coarse median named model while still occupying less than half of the same detailed volume correctly.

## Component result

The complex pier creates several resolved erosion components in some early matched experiments. By every holdout, the selected primary cavity contains more than 92% of all resolved eroded volume; at 11 days it contains 99.3%.

This is compatible with smaller scour children becoming incorporated into a mature dominant cavity. Because the 3D stages are separate physical runs, it is not evidence that the exact same components merged through time.

## Source-quality discoveries

1. The first DEM contains isolated four-cell photogrammetry fragments 9–10 cm below the bed. The continuous early cavity spans 847 cells and is about 3.6 cm deep. The pre-fit rule rejects components under 50 raster cells and retains their audit metrics.
2. The compact `V_Ve_t_te_ds_dse.dat` file appears to transpose the physical meanings of its final two headers. The column labelled `V/Ve` follows independently extracted DEM depth maturity at `r=0.9956`; the column labelled `ds/dse` follows it at `r=0.9055` and has the slower progression expected of eroded volume. Raw headings and interpreted meanings are both preserved.

## Evidence ladder

1. Raw physical geometry: recovered.
2. Apex-to-rim radial organization: recovered against controls.
3. Local cone-like directional children: partial support.
4. Complete occupation-space equivalence: not supported.
5. Shared light/scour physical mechanism: not tested.

## Recommended next test

Repeat the frozen T467 comparison on a simple cylindrical or foot-like obstruction with repeated 3D scans of the **same** bed:

- preserve the raw physical views;
- freeze the same apex and one isotropic radius;
- retain cone, paraboloid, free-power and flexible competitors;
- show residual sign and volume overlap;
- keep individual directions as children rather than using them to rescue the whole;
- directly watch whether separate triangular scour slivers form, merge and reclose.

That replication distinguishes three possibilities cleanly:

- a simple obstruction approaches `p=1` and high IoU: the cone is a plausible parent geometry and T467 measured compound multi-pile distortion;
- it retains `p≈0.5` and the same core/apron flip: the shared family is a broader power bowl, not a light cone;
- only selected directions remain near `p=1`: the cone belongs to local directional child cuts, not the global occupation identity.

## Deliverables

- `results/T467_LIGHT_CONE_SCOUR_OCCUPATION_REPORT.html`
- `results/T467_RESULT.json`
- `results/T467_VALIDATION.json`
- raw, normalized, residual, component, control and sensitivity CSV ledgers in `results/`

