# T469 findings — hidden-sphere indentation and Time-coordinate inversion

## Result in plain language

The corrected same-scale test recovered a real **shallow curvature relation** between the local scour cavity's maximum depth and its apex-centred rim radius.

A sphere scale frozen on ten development experiments (`S = 0.676 m`) was the best late-radius model on five untouched experiments:

- holdout radius RMSE: `0.1027 m`;
- improvement over no growth: `42.6%`;
- exact depth-label pairing probability: `p = 0.0167` (`2/120` pairings were as good or better).

This means the late depths and radii are not merely two independently smooth maturity trends. Their correct pairing carries useful geometry.

## What it does not prove

The result does **not** identify one exact hidden sphere.

- The sphere is virtually tied with a local paraboloid: only `0.00077 m` separates their holdout RMSE.
- The maximum observed normalized depth is only `T = h/S = 0.285`, while the proposed ridge is at `T=1`.
- At such a shallow cap, the sphere equation

  \[
  r^2=2Sh-h^2
  \]

  reduces locally to

  \[
  r\approx\sqrt{2Sh},
  \]

  which is the fitted paraboloid/square-root law.

The dataset therefore resolves the **indentation/curvature shadow**, not enough of the parent surface to distinguish its global closure.

## The sphere scale is not stable

The per-stage diagnostic

\[
S_i=\frac{r_i^2+h_i^2}{2h_i}
\]

closes each stage by construction, so it cannot independently confirm a sphere. Its variation is instead a distortion diagnostic:

- development `S_i` coefficient of variation: `0.768`;
- development range: `0.107–1.517 m`;
- whole-stage bootstrap 95% interval for frozen `S`: `0.444–0.947 m`;
- threshold-frozen `S`: `1.020 m` at 1 mm, `0.676 m` at 2 mm, and `0.274 m` at 5 mm.

The exact fixed-sphere gate is therefore false. The transferable envelope is real, but it contains substantial stage, direction and erosion-layer asymmetry.

## ARA relational address

- `h`: local child indentation depth; candidate Time-facing traversal coordinate.
- `r`: local child rim/circumference coordinate from the same connected component.
- `S`: candidate hidden parent scale, frozen before holdout.
- `C=r/S`: normalized connection coordinate.
- `T=h/S`: candidate normalized Time coordinate.
- `L`: fixed-parent to child-apex displacement; a separate coupling coordinate.
- `R_parent`: T468 fixed-parent reach; a larger relational cut and an explicit wrong-scale control here.

Mixing local depth with `R_parent` produces a numerical sphere scale of `3.015 m`, more than four times the local value. That is algebraically valid and relationally invalid: it combines different lineage scales.

## Branch and handover result

Every experimental point lies on the proposed opening branch (`T<1`).

- Phase-A/opening inverse holdout depth RMSE: `0.101 m`.
- Phase-B/returning inverse holdout depth RMSE: `1.013 m`.
- Phase-B or ridge points observed: `0`.

The branch orientation is identifiable—the opening inverse is about ten times better—but radius alone is not yet a precise depth/Time estimator. The Phase-A error is about 59% of mean holdout depth.

No ridge crossing, child handover or reclosure was observed in this cut.

## Parent and directional distortion

The parent-to-apex displacement does not explain most of the moving curvature scale:

- Spearman relation between `L` and diagnostic `S_i`: `0.293`;
- the parent-coupled sphere is worse than the fixed sphere;
- it cannot invert two of five holdout radii because the observed local rim exceeds its predicted sphere scale.

Sector-level rim radii also imply a wide range of directional curvature scales within the same cavity. The visible cap is anisotropic even when its median radius follows a useful shallow-cap law.

## Threshold result

| Erosion boundary | Frozen S | Holdout RMSE | Improvement vs no growth | Exact pairing p |
|---|---:|---:|---:|---:|
| 1 mm | 1.020 m | 0.129 m | 8.8% | 0.1333 |
| 2 mm | 0.676 m | 0.103 m | 42.6% | 0.0167 |
| 5 mm | 0.274 m | 0.144 m | 37.2% | 0.0167 |

The ordered relation is clearest in the deeper active erosion child. It is not a scale-invariant sphere across all boundary definitions.

## Evidence ladder

1. Same-scale depth–rim relation: recovered.
2. Correct late depth–rim pairing: supported.
3. Shallow spherical-cap/parabolic curvature: supported.
4. Unique global sphere topology: unresolved.
5. One stable sphere radius: not recovered.
6. Opening/Phase-A orientation: compatible and favoured.
7. Ridge, handover or Phase-B return: not observed.
8. Physical Time as the hidden parent: not established.

## Recommended next test

Use repeat 3D scans of one cavity as it develops far enough to approach its widest slice. Freeze the local apex rule and `S` on an early interval, then predict later radius and depth. Track the signed closure residual cycle by cycle and test whether it turns near `T=1` before the rim contracts.

That longitudinal test can separate a bounded sphere from its locally equivalent paraboloid and ask whether the residual itself is the parent-coupled Time wave.

## Validation

All `31/31` independent checks pass. The assessment is **share with caveats** because the experiments are matched independent stop-time runs, the observed range is shallow, the sphere scale is unstable, and no ridge or reclosure is present.
