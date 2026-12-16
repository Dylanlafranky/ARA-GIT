# T478 · When a loaded spring also carries a transfer

**14 December 2026** · Dylan and Terra · Controlled simulation · [Original hypothesis and approved cut](T478_CARD_v1.md) · [Pre-run protocol](T478_PROTOCOL_v1.md) · [Full-size figure](results/T478_geometry.png)

A spring can be at maximum stored energy while the masses are still moving together. In one release, **the left arm received 15.56 mJ, the spring gave up 7.50 mJ and the right arm gave up 8.06 mJ**. Reversing the pair's common motion exchanged left and right. The spring passed through the same loading history in both runs.

![Motion and stored energy on the spring's own cut, load-bearing elements inside it, energy at the two arms and timing errors](results/preview.png)

## What Dylan asked us to follow

Two masses have an outer restoring spring each. A central spring joins them. Zoom in on that connection and ask which smaller parts of it are engaged. Zoom back out and follow what arrives at each mass. The [six-question card](T478_CARD_v1.md#card-presented-before-coding) preserves Dylan's prior and choice to use **only the storage cut**. The relaxed-centre alternative is still unused.

For this cut, 0 means relaxed, 1 means half the calibrated peak stored energy and 2 means full storage. Each reading also carries a label for rising or falling. Extension and compression are separate signed raw observations. A spring with four active parts can have exactly the same energy reading as a single element.

## Geometry verdict

### One complete wave, three different meanings of 1

In [run R246](results/work_scores.csv#L247) the connecting spring has four elastic elements with progressively more slack. Two equal 1 kg masses begin 10 cm farther apart than their equilibrium separation, both moving to the right at 0.15966 m/s. The displacement of each mass is measured from its own resting position. Positive work means energy received by that arm, including its own outer spring. The following values are derived from the [recorded simulated paths](results/example_paths.csv).

| Time from peak | Spring x | Elements under load | Spring energy | Net work into left | Net work into right |
|---:|---:|---:|---:|---:|---:|
| 0.000 s | 2.000 | 4 | 7.50 mJ | 0.00 mJ | 0.00 mJ |
| 0.184 s | 1.585 | 4 | 5.94 mJ | +6.37 mJ | −4.82 mJ |
| 0.369 s | 0.745 | 3 | 2.79 mJ | +11.93 mJ | −7.23 mJ |
| 0.738 s | 0.000 | 0 | 0.00 mJ | +15.56 mJ | −8.06 mJ |
| 1.107 s | 0.745 | 3 | 2.79 mJ | +12.80 mJ | −8.10 mJ |
| 1.476 s | 2.000 | 4 | 7.50 mJ | +7.95 mJ | −7.95 mJ |

- **Whole-pulse duration ratio.** From relaxed through compressed to relaxed again, the spring loads in 0.737893 s and releases in 0.737893 s. Their ratio is 1. All 648 releases have this time symmetry to numerical precision.
- **Half the energy.** On the release the link crosses x = 1 about **0.31245 s** after its peak. At the halfway time, 0.36895 s, it is already at x = 0.74525. Half the energy and half the time separate even in a lossless, symmetric cycle.
- **Equal allocation to the two arms.** This requires a different condition. With both arms initially stationary, each receives 3.75 mJ by the relaxed point. Giving both the same velocity changes that allocation while leaving the spring's wave alone.

The 1.476 s row is especially informative. The spring has returned to its peak energy and all four elements are engaged again. Its deformation has changed from extension to compression. The arms have exchanged a net 7.95 mJ. A completed **energy** return can coexist with a continuing parent history.

### A physical distinction between capacity and current use

| Construction | Installed | Active at peak | Inside loading and release |
|---|---:|---:|---|
| Fixed linear bundle | 4 | 4 | All four carry force until the unloaded instant. |
| Slack bundle | 4 | 3 or 4 | More elements take load on the way up. They unload in reverse order. |
| One equivalent elastic element | 1 | 1 | One element reproduces the entire slack bundle's external force law. |

In all 216 slack releases, the count stepped down inside the release and back up during the next load. At the relaxed instant it reached zero. In the two controls, no switch occurred strictly inside either branch. This difference was designed into the elements. The slack model illustrates one way Dylan's proposed fine-scale process could operate. It supplies no independent observation of new material connections or a measured amount of information.

Across **216 matched pairs**, the slack and single-element interiors differed while the largest scaled discrepancy in outside position, velocity, force, stored energy or clock was 4.58 × 10⁻⁹. The two responses agree by construction. For a magnitude b of deformation and active thresholds bᵢ, summing k(b − bᵢ) over those thresholds gives exactly the single element's piecewise law. Its integrated energy therefore matches as well. No accuracy improvement to that outside record can uniquely identify the number of these internal elements without an additional assumption. A different orientation of the same outside displacement would preserve this ambiguity.

### What is moving at the handover?

At peak load the relative velocity vanishes. In R246, power into one arm is **+31.93 mW** and into the other **−31.93 mW** at that instant. The spring has zero net change in energy while transmitting power between the arms. At a relaxed point, both powers vanish because the force is zero. Both moments have zero storage rate for different reasons.

| Same initial 7.50 mJ, extension and strength | Initial common velocity | Left gains by first unloading | Right gains |
|---|---:|---:|---:|
| [R244](results/work_scores.csv#L245) | −0.15966 m/s | −8.06 mJ | +15.56 mJ |
| [R245](results/work_scores.csv#L246) | 0 m/s | +3.75 mJ | +3.75 mJ |
| [R246](results/work_scores.csv#L247) | +0.15966 m/s | +15.56 mJ | −8.06 mJ |

With centre velocity V and relative velocity ḋ, the endpoint powers are P₁ = FV − U̇/2 and P₂ = −FV − U̇/2. The FV terms cancel at the outer boundary. This is a concrete reading of shared motion inside a larger wave. The half here follows from expressing two velocities about their midpoint. Its appearance cannot prove a universal octave transfer fraction.

### Reconstruction and scale

The isolated reference is an arm launched from its measured initial state with the central link removed. In R246, at first unloading the free displacements would be 0.07041 m and 0.14440 m. Both coupled displacements are 0.10741 m. The history of a coupled child can be compared with its isolated reference because we specified its own frequency and initial state. An unknown isolated system has not been inferred from the coupling alone.

In state coordinates (q, v/ω), median distance from the free reference at first unloading was 0.4828 times the peak separation A in the linear cases and 0.7598 A with slack. The parent budget in R246 starts at 35.4903 mJ. Its TE-ARA shares (left, link, right) move from (0.78867, 0.42265, 0.78867) to (1.66569, 0, 0.33431). The local spring x begins at 2 even though its parent share is 0.42265. They have different denominators.

Doubling mass, natural frequency or the entire length scale separately kept corresponding mean normalised errors within 3 × 10⁻¹⁰. In these scale controls the stiffness ratio and relative amplitude were preserved. Varying **relative** amplitude or coupling changed timing. See [all 108 calibration settings](results/by_case.csv). The related scale copies carry no extra independent evidential weight.

## Benchmark verdict

**The circular timing and moving-parent work predictions pass the linear instrument check. Both fail the exactness threshold with slack.** The nonlinear single element reproduces that same failure. Each law contributed 1,296 timing starts and 216 releases. All were scored. The clock H is measured from peak to peak in a separate calibration at the same amplitude. This is a forecast **given that clock** and correct current direction. The direction label alone determines the next kind of turn for this family.

| Mean absolute error | Fixed linear | Slack | Equivalent single |
|---|---:|---:|---:|
| Time to next turn, circular rule, % of H | <0.000001% | 2.797% | 2.797% |
| Straight movement along the same cut, % of H | 3.628% | 4.754% | 4.754% |
| No direction, quarter-cycle timing, % of H | 9.705% | 9.489% | 9.489% |
| Right-arm work with common motion, % of initial spring energy | <0.000001% | 18.11% | 18.11% |
| Always split equally, same units | 90.33% | 102.75% | 102.75% |

The exactness gate required worst error under 10⁻⁵ of the respective reference. For slack, median, 95th percentile and maximum next-turn errors were 2.900%, 4.199% and 4.365% of H. Maximum receiver work error was 35.03% of peak spring energy. Values above 100% for the equal split are possible because one arm can supply energy to the other.

The circular timing rule had lower *average* error than straight traversal in all 36 slack settings. Its advantage varied within the cut. At x = 1.25 the straight forecast averaged 0.72% error and circular averaged 2.95%. At x = 1.50 the figures were 1.72% and 2.45%. Those locations were examined after scoring. The direction-aware rule named all 3,888 next turns correctly, and a fixed guess got 1,944. Opposite orientations were deliberately paired at each x, so this does not demonstrate prediction of the direction from x alone.

[Cases T1459 and T1460](results/turn_scores.csv#L1460) show the timing failure clearly. Starting at x = 1, the rule gives 0.36895 s to either turn. Actual times are 0.31245 s to the peak when loading and 0.42545 s to zero when releasing. Keeping the direction identifies the destination. The assumed pace through the energy cut misses the time.

### What comes from existing mechanics?

The equal arms obey m q̈₁ = −mω²q₁ + F and m q̈₂ = −mω²q₂ − F. Subtraction for a linear connector gives d̈ = −(ω² + 2k/m)d. Therefore a sine describes d, its square describes U, and the registered arcsine clock follows analytically. A conventional oscillator calculation gives the same result. The fit in that ideal case verifies the translation. It cannot establish a new law or superiority over mechanics.

With slack, different elements carry force at different separations. The force is piecewise linear with a different local equilibrium in each region. As a check, [a separate calculation](audit.py) solved each region analytically and joined the segments. Its next-turn times agreed to 1.27 × 10⁻⁹ H and endpoint work to 1.65 × 10⁻⁸ of peak stored energy. These calculations share the system equations. This is numerical verification by the same investigator, not an independent replication.

## What went into the readings

| Quantity | Origin | Meaning and limit |
|---|---|---|
| Mass, restoring frequency, k, slack lengths, initial conditions | Assigned | The source of the simulated dynamics. No spring was physically measured. |
| Positions, velocities and work | Integrated | Two arm equations and endpoint powers. No future trajectory was supplied to either rule. |
| U, active count and x | Derived | Separate energy and force counts. The normalisation uses the separately calibrated peak. |
| Current orientation, extension or compression | Supplied from the present state | The sign of U̇ gives orientation. The sign of d identifies deformation. |
| H | Prior clock calibration | Separate relative-mode integration at the same amplitude, including for nonlinear links. |
| Arm reconstruction and TE shares | Derived | Mean and difference invert to the observed arms. The parent sum is an accounting check. |

**Scope.** No change of cut, model selection, training fit, gate substitution or removal of failed cases occurred after the forecast tables were written. The selected R246 example and within-cut error comparisons are explanatory follow-ups. This is a deterministic simulation grid with no sampling confidence intervals. The idea that actual microscopic links form or break remains open. A discriminating physical measurement would need an independent indication of which parts of a real spring carry load, or a new intervention that makes the candidate interiors respond differently.

## Reproduction

Run from this directory in a Python environment with NumPy, SciPy and Matplotlib. The recorded environment used Python 3.14.2, NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.10.9. Use a fresh output name to keep the original results intact.

```powershell
python predict.py rerun
python score.py rerun
python figure.py rerun
python audit.py rerun
```

[Forecast hashes](results/forecast_manifest.json) · [Timing forecasts](results/turn_forecasts.csv) · [Scored timings](results/turn_scores.csv) · [Release forecasts](results/work_forecasts.csv) · [Scored releases](results/work_scores.csv) · [All 125,064 history rows](results/release_history.csv.gz) · [Nine worked paths](results/example_paths.csv) · [Distributions and gates](results/summary.json) · [Second calculation](results/audit.json) · [File checksums](results/SHA256SUMS.txt)

The two numerical resolutions use 2,048 and 4,096 steps per H. Their maximum receiver/arm work discrepancy was 1.22 × 10⁻⁷ in peak-energy units. Maximum fine-grid energy drift was 5.00 × 10⁻⁸ of parent energy at recorded points. Both are below the predeclared 10⁻⁶ limit. The card, protocol and predictor hashes are local markers of sequence, without an external timestamp.
