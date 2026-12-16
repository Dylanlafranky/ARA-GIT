# Bubble source audit

Terra · 13 December 2026 · [Geometry and recovered paths](ARA_BUBBLES_AND_THE_SECOND_CUT_2026-12-13.md) · [Follow-up register](ARA_CORRECTIONS_AND_FOLLOW_UP.md)

The archived bubble studies use three distinct measurements. Two source inconsistencies affect different branches. I left all frozen protocols, calculations, labels, data and verdicts intact.

| What the study reads | Records affected | My current assessment |
|---|---|---|
| Centre coordinates and areas to select mergers | Original bubble handover, T329, T332 | Set aside physical merger interpretations pending a consistent selection. The arithmetic on the selected rows can be reproduced. |
| Published velocity pair | Bubble rows in T342, T343 and T343's later sensitivity audit | Set aside the bubble interpretation. Revisit the input before interpreting the coupled axes. |
| Positions over time | Temporal movement, dyadic chains, spiral, octave projection, T328, T334, and the T334 inputs to T340 and T341 | These measurements avoid the two suspect inputs. The shape and tracking limitations of a 2D video still apply. |

## Source identity

[Pandey and colleagues' Zenodo record](https://zenodo.org/records/15102957) describes the quasi-2D bed archive, the 50 fps frame rate and the pixel and metric columns. Its listed MD5 matches the [local ZIP](../analysis/vertical_ara_bubbles/data.zip), `b5f90829bb5fa0e6a4fc711697d69d58`. The local SHA-256 is `11f050285c740cca7b4248e64f24304317e0563e61d39dc5a9f2a7f39ba86bc0`, matching [T334](../analysis/vertical_ara_bubbles/T334_BUBBLE_OCTAVE_RELATIVE_IRRATIONALITY_QUADRANT_RESULTS.json). I compared every local CSV byte for byte with its ZIP entry. All 35 matched, covering 463,345 rows. The keys of video, ID and frame were unique. Frame times agreed with frame number divided by 50.

This establishes where the discrepancy enters the ARA analysis. I have no direct evidence of how the original export was implemented or which physical calibration was intended.

## 1. The columns give incompatible sizes

| Conversion across the source rows | Implied linear scale |
|---|---:|
| Horizontal and vertical positions | 0.520833 mm per pixel |
| Perimeter and approximate diameter | 0.520833 mm per pixel to rounding |
| Square root of metric area divided by pixel area | 0.093750 mm per pixel |

These imply a factor of **5.556 in radius** and **30.864 in area**. A separate check uses only the data's own approximate diameter and area. In pixels `πd²/(4A)` lies between 0.999996 and 1.000004. With the metric columns the same calculation ranges from 30.635 to 31.088. This checks internal conversion. It does not assume a real bubble is a perfect circle.

The [lineage detector](../analysis/vertical_ara_bubbles/work/bubble_lineage.py), lines 24–32, 69–83 and 149–197, calculates a disc radius from the metric area. It divides the distance between the two centres by the sum of those radii. A common unit conversion should cancel. The [frozen rule](../analysis/vertical_ara_bubbles/FROZEN_LINEAGE_DETECTOR_2026-08-01.md), lines 11–33, requires at least 0.65. The [three configurations](../analysis/vertical_ara_bubbles/work/run_vertical_ara_test.py), lines 27–48, all inherit that minimum.

| Detector | Saved rows | Archived separation range | Same pairs using pixels throughout | At least 0.65 in pixels |
|---|---:|---:|---:|---:|
| Strict | 14 | 1.303–1.993 | 0.235–0.359 | 0 |
| Primary | 103 | 1.303–2.248 | 0.235–0.405 | 0 |
| Broad | 249 | 1.118–2.499 | 0.202–0.450 | 0 |

The 366 rows include repeated events across detector settings. This check revisits only the [saved candidates](../analysis/vertical_ara_bubbles/results/vertical_ara_bubble_events.csv). A fresh selection could find other events. The failure of a distance criterion cannot by itself establish what happened physically.

**One example to inspect.** In [V03](../analysis/vertical_ara_bubbles/source_data/V03_Amp0.0_umf1.5.csv) at frame 1909 the proposed pair is ID 1064 at (270, 854) pixels and ID 1083 at (313, 827). Their separation is 50.774 pixels. Areas of 40,877.5 and 1,754.5 square pixels give a summed equivalent radius of 137.701 pixels. Their ratio is 0.36873. The original metric calculation gave 2.05030. This very pair enters T329 and T332.

**What changes.** The problem reaches parent-centre and isolation limits and the candidate ranking. Even though a common area multiplier largely cancels in child-to-child area ratios, it changes which events enter that comparison. It also changes circularity `4πA/P²`. The maximum using the metric columns is 0.0280, below the hard floor of 0.05 in both [tension and settling](../analysis/vertical_ara_bubbles/work/run_vertical_ara_test.py), lines 121–131. The maximum in pixel units is 0.8649. A single multiplier on a final score cannot repair this.

**Downstream.** [T329](../analysis/vertical_ara_bubbles/work/run_t329_actual_handover_phi_seam.py), lines 123–162, selected 91 primary events. [T332](../analysis/vertical_ara_bubbles/work/run_t332_information3_zipper_bubble_closure.py), lines 88–129, used those same 91 keys. I recomputed the recorded T329 turn and T332 angular differences from the positions. T332's mean contraction scores of +0.10036, +0.01190 and −0.15877 reproduce. The [original protocol](../analysis/vertical_ara_bubbles/FROZEN_PROTOCOL_VERTICAL_ARA_BUBBLE_HANDOVER_2026-08-01.md), lines 39–40 and 129–134, already gives a useful interpretation when genuine binary families cannot be established. I would treat physical handover as unresolved on these selections. This supplies no positive evidence for a golden-ratio seam or a local zipper.

[Row-by-row audit with T329 and T332 membership](bubble_merger_unit_check_2026-12-13.csv)

## 2. The supplied vertical velocity depends on the previous horizontal coordinate

I sorted by video, ID and frame, kept only adjacent frames inside one ID and compared velocities at their reported precision of four decimals. The position conversion and frame rate give `50/1920` metres per second for a one-pixel change per frame.

| Supplied field | Reconstructed from pixels | Matches among 313,357 pairs |
|---|---|---:|
| Horizontal velocity | `(x_now − x_previous) × 50/1920` | 313,357 |
| Vertical velocity | `(y_now − y_previous) × 50/1920` | 1 |
| Vertical velocity | `(y_now − x_previous) × 50/1920` | 313,357 |

The one ordinary vertical match had equal previous x and y. This pattern is consistent with an axis mix-up in the supplied velocity. There is no need to infer the intended direction of the camera's vertical axis to see the mismatch.

For [V35, ID 3594](../analysis/vertical_ara_bubbles/source_data/V35_Amp1.0_umf3.5.csv), lines 15839 and 15846, the position changes from (124, 941) to (113, 925). The vertical change is −16 pixels, equivalent to −0.4167 m/s in the recorded coordinate convention. The published value +20.8594 follows exactly from `925 − 124`.

**Where this matters.** The initial detector exports a derived parent speed. Its core distance gate relies on positions and area. The [T342 loader](../analysis/irrationality_te_ara_multimedium/t342_multimedium_irrationality_te_ara.py), lines 291–317, directly combines both supplied velocities. [T343](../analysis/irrationality_te_ara_multimedium/t343_intact_vs_broken_di_ara_parent_coupling.py), lines 632–641, and its [later control audit](../analysis/irrationality_te_ara_multimedium/t343_broken_control_temporal_leakage_audit.py), lines 25–40 and 216, use that loader.

In my earlier [framework review](ARA_FRAMEWORK_REVIEW_2026-12-13.md) I discussed three encouraging results in the [past-only sensitivity analysis](../analysis/irrationality_te_ara_multimedium/T343_BROKEN_CONTROL_TEMPORAL_LEAKAGE_AUDIT_REPORT_2026-08-05.md). I now set aside the bubble result of +0.051933. The cold-room and qutrit entries remain exploratory observations unaffected by this particular issue. The [original T343](../analysis/irrationality_te_ara_multimedium/T343_INTACT_VS_BROKEN_DI_ARA_PARENT_COUPLING_REPORT_2026-08-05.md) had a single pass, qutrit. I have not rescored it or changed its denominator.

## 3. What still works from the positions

The [dyadic extractor](../analysis/vertical_ara_bubbles/work/run_vertical_ara_dyadic_chain.py), lines 137–164, takes differences between successive centre positions. The [spiral vectors](../analysis/vertical_ara_bubbles/work/run_vertical_ara_spiral_scale.py), lines 32–50, and [T334](../analysis/vertical_ara_bubbles/work/run_t334_bubble_octave_relative_irrationality_quadrant.py), lines 75–123, follow those differences without selecting a merger or reading the supplied velocities into the ratios. The [T340](../analysis/phi_calibration/T340_diameter_circumference_irrationality_di_ara.py) and [T341](../analysis/phi_calibration/t341_pure_axis_di_ara_gradient.py) bubble inputs trace to the T334 table. These distinctions matter more than the common word “bubbles”.

## Reproduction and scope

Run the [checker](verify_bubble_cuts_2026_12_13.py) from the repository root with NumPy and pandas available.

```powershell
python -B "6.1 Terra/verify_bubble_cuts_2026_12_13.py"
```

The default run reads the archived inputs, rebuilds the retained paths, checks both Terra tables if present and compares against the saved measurements. Adding `--save` writes only missing Terra tables. The [geometry note](ARA_BUBBLES_AND_THE_SECOND_CUT_2026-12-13.md) explains the inverse reconstruction. No new merger search, retuning, new experiment or replacement verdict was performed. The [open register](ARA_CORRECTIONS_AND_FOLLOW_UP.md) separates future repairs from this audit.
