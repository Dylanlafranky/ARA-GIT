# T467 frozen protocol — light-cone / local-scour occupation equivalence

## Question

Do an ideal light cone and an observed local-scour cavity occupy the same scale-free geometric volume after a declared change of orientation, or does the scour surface require a different bowl geometry?

This is a direct geometry test. It does not assume that light propagation and sediment scour share a physical mechanism.

## Relational address

- **Physical parent:** the local sediment-bed identity around one fixed obstruction in one flume experiment.
- **Repeated child:** one recorded stage of scour development; where within-wave measurements are unavailable, stage is cumulative flow exposure rather than a single wave.
- **Connection coordinate:** observed bed elevation relative to the undisturbed bed.
- **Traversal/history coordinate:** radial reach from the deepest scour point, with experiment time retained separately when available.
- **Candidate singularity/apex:** the deepest connected component of the scour cavity in a development DEM.
- **Candidate occupation volume:** the set of eroded points below the undisturbed bed, expressed relative to the registered apex and cavity edge.
- **Reference light-cone geometry:** one future-directed nappe with normalized boundary `rho = tau` and interior `rho <= tau`.

## Frozen orientation map

For each scour cavity:

1. Let `d(x,y) = z_bed - z(x,y)` be positive erosion depth.
2. Let `d_max` be the deepest valid erosion depth.
3. Let `(x0,y0)` be the deepest connected scour location estimated from development data.
4. Let `rho` be horizontal distance from `(x0,y0)`.
5. Let `R(theta)` be the first robust return to the undisturbed bed along direction `theta`.
6. Define normalized radial reach `r = rho / R(theta)`.
7. Define the oriented vertical coordinate `tau = (d_max - d) / d_max`, so the apex is `(r,tau)=(0,0)` and the undisturbed rim is near `(1,1)`.

The ideal single-nappe light-cone boundary is therefore `r = tau`. Its occupied interior is `r <= tau`. This orientation is fixed before viewing any result.

The primary isotropic analysis uses one experiment-level robust radius `R`. The direction-dependent `R(theta)` registration is a secondary distortion analysis and cannot rescue a failed isotropic result.

Before fitting, the numerical registration is fixed as follows: rasterize each DEM to 5 mm square cells using mean elevation; treat erosion deeper than 2 mm as occupied; discard sub-resolution connected fragments smaller than 50 raster cells; select the remaining eight-neighbour connected component with the greatest integrated eroded depth; set the apex location to the depth-weighted centroid of the deepest 0.5% of that component; estimate each of 36 directional rim radii as the 95th percentile of occupied radial reach in that sector; and use the median directional radius as the single primary `R`. Threshold sensitivities at 1 mm and 5 mm are secondary checks.

The minimum-area rule was added during source QA, before any candidate geometry was fitted, because the first DEM contains isolated four-cell photogrammetric fragments 9–10 cm below the bed while the physically continuous early cavity spans 847 cells and is about 3.6 cm deep. Rejected-fragment counts and depths remain auditable source-quality evidence.

## Candidate models

All models predict erosion depth or the equivalent normalized boundary from horizontal position.

1. **Light-cone / linear cone:** `d_hat = a * max(1 - r, 0)`.
2. **Paraboloid:** `d_hat = a * max(1 - r^2, 0)`.
3. **Power bowl:** `d_hat = a * max(1 - r^p, 0)`, with `p` learned on development experiments only.
4. **Gaussian bowl:** `d_hat = a * exp(-b r^2)` with a fitted rim offset where required.
5. **Flexible radial smoother:** descriptive upper bound, never evidence for a named geometry.

An elliptical-cone variant is a registered distortion test. It is reported separately from the primary isotropic cone.

## Development and holdout policy

- Split by complete physical experiment, never by DEM point.
- Use approximately two thirds of eligible experiments for development and the remainder as untouched holdouts.
- If time stages exist, keep the final available stage of every holdout experiment untouched until all registration and fitting rules are fixed.
- Learn clipping, smoothing, radius rules, exponents, and nuisance parameters on development experiments only.
- Preserve raw physical units and show raw profiles before normalized ARA coordinates.

## Source-audit amendment (recorded before fitting)

The NUMPIERS paper and archive audit show that the 15 full DEMs are **15 independently restarted experiments**, each stopped at a different duration under the same documented setup. They are not 15 repeated scans of one continuously evolving sediment bed. The 11-day experiment additionally contains a continuous point-depth history and the archive supplies a normalized depth/volume history.

Accordingly:

- each full DEM is one matched physical parent observed at one assigned maturity;
- experiment duration is an ensemble maturation coordinate, not a within-parent repeated-child sequence;
- the primary geometric test uses early-duration experiments for development and complete later-duration experiments for holdout;
- the scalar 11-day history is a separate within-parent chronology check;
- T467 cannot claim to track the same grains or the exact same cavity through every 3D stage.

This amendment narrows the temporal claim without changing the frozen orientation map, competing geometries, or falsifiers.

## Primary tests

1. **Boundary equivalence:** compare the normalized scour boundary with `r=tau` on untouched experiments/directions.
2. **Occupation equivalence:** compare observed eroded-volume occupancy with the ideal cone interior `r<=tau` using intersection-over-union and signed excess/missing area.
3. **Shape competition:** compare cone, paraboloid, power-bowl, Gaussian-bowl, and smoother predictive error on untouched profiles.
4. **Exponent test:** estimate the power `p` without forcing `p=1`; report its experiment-level and bootstrap uncertainty.
5. **Angle stability:** test whether the inferred opening slope remains stable across radius, direction, experiment, and available development stage.

## Falsifiers

The proposed equivalence is not supported if any of the following dominate the untouched evidence:

- the power exponent is consistently separated from `p=1`;
- a paraboloid or another named model materially outpredicts the cone;
- cone residuals retain systematic curvature rather than noise-like distortion;
- the apparent cone requires direction-by-direction endpoint normalization that removes the very shape being tested;
- the opening slope changes monotonically with radius or stage instead of remaining an approximately common boundary;
- overlap with the ideal cone is no better than shuffled or wrong-centre controls.

## Controls

- Wrong-centre registration using the obstruction centre instead of the deepest scour location.
- Depth-shuffled-within-experiment null preserving the radius distribution.
- Angle-shuffled null preserving each radial profile.
- Reverse orientation `tau -> 1-tau`.
- Raw-unit fits and scale-normalized fits reported separately.
- Isotropic and direction-dependent registrations reported separately.
- Sensitivity to erosion threshold and rim definition.

## Interpretation ladder

1. **Descriptive resemblance:** normalized profiles look triangular.
2. **Scour-cone support:** cone beats named alternatives on untouched data.
3. **Occupation equivalence support:** boundary, interior overlap, exponent, and angle stability jointly transfer.
4. **ARA interpretation:** the two systems are compatible with a shared normalized occupation geometry.

No level establishes a shared physical cause between light and scour.
