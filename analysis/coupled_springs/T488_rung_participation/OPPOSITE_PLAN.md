# T488B · Does the opposite side carry the missing information?

18 December 2026 · Follow-up proposed **after** scoring T488. No T488B opposite marks or new wire outcomes have been calculated yet. T488 stays scored as written. This is Terra's interpretation of Dylan's suggestion to infer nested participation and of his earlier proposal to inspect a coil from more than one direction.

## Reason for a second view

The five marks at turns 0, 2, 4, 6, 8 all face the same way around the helix. They are also where holds can act. For the 28 matched cases, calibration increased mean section error from 1.989 to 4.246 percentage points. In the two-hold group it increased from 0.204 to 3.625 points. I suspect an asymmetric deformation can move a point on one side disproportionately. A second observation at the opposite azimuth might expose it. This is a test on two sides of one coil. It does not assume these are perpendicular Di-ARA cuts.

## Observables and estimates

Follow the same static spring and four grandchild sections as [T488](PLAN.md). In each two-turn section beginning at turn $j$ read the additional axial displacement $z$ relative to rest. Compare

$$
u=z(j+2)-z(j),\qquad v=2[z(j+1.5)-z(j+0.5)].
$$

The two points forming $v$ are on the opposite side. They are one turn apart and centred on the same section. The factor of two simply puts the one-turn difference on a two-turn basis. Preserve the sign. Define $a=(u+v)/2$ for their common change and $s=(u-v)/2$ for the side difference. Take $b$ as $a$ on the lighter end pull. It must be positive. The light pull in this linear model is half of the end-only solution.

**Primary estimate** · $w=(a^2+s^2)/b=(u^2+v^2)/(2b)$. The sum of squares treats the common and unequal contributions equally, without fitting a coefficient. It is an approximation, not a law for twist or bending. Apply the same nested multiplication and scoring to these widths. No input from the true strain energies.

**Comparisons** · Equal quarters, original markers, original two pulls, $a^2/b$ ignoring the side difference, and $a^2+s^2$ without the lighter reference. The common-change comparison uses the same observations. Compare with the mechanical estimate $r^4(a^2+s^2)$ where $r$ is the known wire diameter factor. Report all, regardless of ranking. The use of squares and compliance is motivated by elastic mechanics. Multiplication itself makes the same prediction as direct normalisation.

## New transfer cases

The old 48 cases are diagnostic only. The new 35 are the test. Keep the old geometry, material, 100 µm total extension, and 50 µm lighter reference. Use the following diameter factors.

| Wire | Factors |
|---|---|
| N1 | .92, .92, 1.03, 1.03 |
| N2 | 1.04, .91, .88, 1.02 |
| N3 | .93, 1.06, .89, .98 |
| N4 | .91, 1.04, 1.06, .87 |
| N5 | 1.07, .86, 1.01, .96 |

For each, use one free end pull, two holds with +6 and −6 µm then the reverse, and four matched sets of extensions (22,30,19,29), (27,17,23,33), (36,24,19,21), (18,22,34,26) in µm. This gives 5, 10 and 20 cases respectively.

## Decision

I expect the primary rule to recover the shares to mean absolute error ≤1 percentage point in each new group, beating equal quarters in each. In the 20 new matched cases it must also improve on the original markers, the original two pulls and the common-change comparison. Otherwise record a miss for the combined claim. The additional information is useful only to the extent that it reduces error. Report whether it beats the known-diameter method separately. No claim of an advantage over that method is required or presumed.

Use the same three resolutions, work check and 0.1-point convergence targets as T488. Report the number of cases with every share within two points. Repeat at 0.1 and 1 µm marker rounding on both readings. Treat these checks as sensitivity only. Save the forecasts separately before compiling the new strain energy targets. The same physical solver generates both outputs, so these are model comparisons, not an independent laboratory replication.
