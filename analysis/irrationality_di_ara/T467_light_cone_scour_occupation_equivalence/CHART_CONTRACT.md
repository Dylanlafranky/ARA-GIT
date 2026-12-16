# T467 visual contract

The report will be a technical self-contained HTML report built from the canonical analytics artifact.

## Required visuals

1. **Relational address:** raw physical axes and the fixed light-cone orientation map.
2. **Raw bed geometry:** DEM elevation heatmaps for representative development and untouched experiments.
3. **Raw cross-sections:** centreline and angular bed profiles in physical units; no normalization.
4. **Normalized occupation plane:** observed `(r,tau)` points with the ideal `r=tau` boundary and occupied side labelled.
5. **Interior overlap:** observed-versus-ideal occupancy heatmap or binned difference map.
6. **Model competition:** holdout error for cone, paraboloid, power bowl, Gaussian bowl, and flexible smoother.
7. **Exponent evidence:** experiment-level fitted `p` values with uncertainty and reference `p=1`.
8. **Residual geometry:** signed residual versus normalized radius for every named model.
9. **Direction sensitivity:** opening slope or overlap by azimuth.
10. **Stage sensitivity:** opening slope, exponent, depth, and radius over available scour development time.
11. **Controls:** actual, wrong-centre, shuffled-depth, angle-shuffled, and reverse-orientation results.
12. **Individual holdouts:** one complete panel per untouched experiment so population averaging cannot hide failures.

## Reading rules

- Raw geometry always precedes normalized geometry.
- The ideal light-cone boundary is a dark-neutral reference, never the same colour as observations.
- Cone and alternative models retain fixed line styles across every chart.
- Comparable panels use identical axes.
- Every visual has adjacent plain-language interpretation.
- A fit gate never replaces the visible residual shape.
- No perspective 3D plot is used as the sole evidence; elevation heatmaps and cross-sections remain auditable.

