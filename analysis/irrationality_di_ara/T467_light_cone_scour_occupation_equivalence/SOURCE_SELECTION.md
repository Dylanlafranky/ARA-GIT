# T467 source selection

## Preferred source

NUMPIERS DB, Faculty of Engineering of the University of Porto (FEUP): experimental three-dimensional characterization of scour-cavity development around a complex bridge pier.

The source advertises:

- 15 physical flume experiments;
- 32.2 m recirculating flume, 1 m wide;
- 0.86 mm median sand grain diameter;
- fixed hydraulic conditions documented by the source;
- centreline bed profiles;
- photogrammetric XYZ digital elevation models;
- time evolution of scour depths and eroded volume.

Source page: https://www.fe.up.pt/numpiers/NUMPIERSDB/doku.php?id=start

## Why it fits the question

The primary T467 question is about observed three-dimensional occupation geometry, not a published terminal scour-depth coefficient. Raw DEMs and profiles permit competing surfaces to be fitted without tracing points from a figure.

## Source acceptance checks

- archive downloads resolve and have readable documentation;
- experiment and stage identifiers can be recovered;
- XYZ units and reference bed are identifiable;
- profiles/DEMs contain sufficient unmasked points around the cavity;
- experiments are distinct physical runs rather than duplicated exports;
- transformations do not silently interpolate away the original geometry;
- time/stage files can be joined without many-to-many multiplication;
- missing azimuths and occlusion around the pier are recorded explicitly.

If the DEM archive is inaccessible or lacks recoverable experiment identity, T467 must stop or switch sources before fitting. A digitized figure is not an acceptable silent substitute.

## Completed source audit

- The four advertised archives downloaded successfully and passed the 7z signature check.
- `dem_xyz.7z` contains 15 XYZ DEMs, one at each duration from 5 minutes to 11 days (about 1.72 GB uncompressed).
- `bed_profiles.7z` contains 15 spreadsheet profiles at the same nominal durations.
- `scour_depths_t.7z` contains the continuous 11-day point-depth record.
- `v_ve_t_te_ds_dse.7z` contains 15 normalized time, maximum-depth, and eroded-volume observations.
- The source article states that the surfaces come from 15 separate experiments whose stop times were selected to characterize development. They are matched runs, not longitudinal scans of one bed.
- The DEM vertical datum is physically coherent: the undisturbed bed is near `z=0`, and the final minimum elevation is approximately `-0.194 m`, close to the reported equilibrium maximum scour depth of `0.198 m`.
- Horizontal point-cloud extents vary by experiment. Registration therefore has to use the physical bed datum and observed cavity/apex; no common array index or unexamined bounding-box normalization is allowed.
- The compact `V_Ve_t_te_ds_dse.dat` header appears to transpose its final two physical meanings: the column labelled `V/Ve` correlates with independently extracted DEM maximum-depth maturity at about 0.996, whereas the column labelled `ds/dse` correlates at about 0.906 and has the slower progression expected for eroded volume. T467 preserves the raw labels and reports the physically cross-validated interpretation separately.
