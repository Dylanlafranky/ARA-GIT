# T489 · Can we recover the time inside a real orbital arc?

18 December 2026, Brisbane · Local plan written after identifying two published Hubble series and before extracting their rows. This is a retrospective reconstruction of known observations. The plan has no independent timestamp.

Dylan asked to try [T488B](../../coupled_springs/T488_rung_participation/OPPOSITE_PLAN.md) outside simulation, possibly on orbits. Terra chose the two targets, the clock as the measurable quantity, the definition of the two readings and the thresholds.

## The cut

- **Who** · Sirius B relative to A and Procyon B relative to A, from the Bond et al. HST relative astrometry tables in [Sirius](https://arxiv.org/abs/1703.10625) and [Procyon](https://arxiv.org/abs/1510.00485). Use all published HST epochs with a separation and position angle in each adopted series. Use the authors' combined value when there is more than one reduction for one epoch. Do not use ground-based or predicted positions or fitted orbital elements. Record exceptions.
- **What** · Fraction of the observed elapsed time belonging to each arc. We do not infer the stars' masses or energies from the time fractions.
- **When** · The parent covers the first to last HST observation of that pair. Use chronological order. Reserve elapsed times for scoring and absolute clock calibration.
- **Where** · Read projected separation from the primary and position angle in a common sky frame. Define four consecutive grandchildren by dividing the number of gaps as equally as possible. With $n$ gaps use boundaries $\lfloor j n/4+0.5\rfloor$ for $j=0,1,2,3,4$. Group 1–2 and 3–4 into children. No boundary is chosen by the elapsed time.
- **Why** · Find out whether nested multiplication recovers useful time shares from real geometry and whether retaining the difference between the two readings helps.
- **How** · Freeze weights using a file containing only identity, ordering and positions. Keep observation dates separate from that calculation. Each time share is scored against the dated observations. No simulated observations, fitted ellipse or orbital ephemeris.

## Fixed conversion

Take the separations at the two ends of one gap as $u,v$ in arcseconds. These are the ends of an arc, not the two physical sides of a coil. Let $h$ be the smaller absolute change of position angle, in radians. Report any reversal of direction or gap of at least 90 degrees. The observed motion is assumed to turn less than 180 degrees per gap. With $a=(u+v)/2$ and $s=(u-v)/2$, use

$$
w=(a^2+s^2)h=\frac{u^2+v^2}{2}h.
$$

The old algebra gives this expression when the divisor is $1/h$. This new factor comes from [Kepler's projected equal-area law](https://phys.libretexts.org/Bookshelves/Astronomy__Cosmology/Celestial_Mechanics_%28Tatum%29/17%3A_Visual_Binary_Stars/17.01%3A_Introduction_to_Visual_Binary_Stars). It replaces the spring reference pull. This is also trapezoidal integration of squared separation over angle. Multiplying a child's share by the grandchild's share within that child gives the grandchild's share of the parent. Keep the geometric offset and the amount distinct.

Compare equal time per gap, angle alone, two squared readings without the angular factor, the opening separation squared times angle, mean alone $a^2h$, and the straight triangle $uv\sin h$ from the same two positions. The last expression is twice the area swept by joining successive observations with a straight segment. Factors common to every gap cancel.

## What will count

For each system independently, require mean absolute error over four whole-parent shares at most 1 percentage point and smaller than both equal gaps and angle alone. Report the worst share, the mean absolute error over individual gap shares and both children's local splits. A claim that the difference improves recovery requires lower four-share error than the mean-only method on both systems. Check the triangle separately. Do not count a tie with the trapezoidal formula as independent evidence. Terra expects good recovery and is leaving the direction of the small difference correction open.

Also calibrate a constant time per unit weight using only the first child's duration, then reconstruct the second child's absolute duration and report signed error in days (365.25 days per decimal year). Repeat the share comparison on every other epoch starting at the first and include the final epoch. These are diagnostics on the same observations, not more independent systems. Neither exercise forecasts a position that has yet to be seen.
