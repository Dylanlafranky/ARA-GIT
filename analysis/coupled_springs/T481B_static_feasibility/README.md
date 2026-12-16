# T481B · Can we actually prepare two different springs with the same half energies?

14 December 2026, Brisbane · Static feasibility check following [T481](../T481_ridge_gradient/README.md). No release trajectories have been calculated here.

Dylan suggested that a real spring might have thinner or weaker sections. I checked two ways of preparing the comparison, using the [existing wire elements](../T479_coil_grandchild/mechanics.py) in static equilibrium. For this particular cut, the parent is the eight-turn spring, the children are the two four-turn halves and the grandchildren are four two-turn sections. This changes the subdivision from the earlier coil and half-coil work.

## What a slow pull can do

Hold one end fixed and guide the other by 0.10 mm along the axis. Keep both end orientations fixed. The spring has a 20 mm coil radius and 11 mm pitch. In the uniform model these conditions give one equilibrium. The [smoothing settings in T481](../T481_ridge_gradient/T481_PROTOCOL_v1.md) represented different initial shapes. A person pulling the end slowly to the same place and letting the spring settle would not get to select between those shapes.

**Two different springs under the same end displacement.** Tapered wire is used in [real suspension springs](https://www.lesjofors.com/siteassets/corporate-page-blocks-media-and-files/industries/automotive/page-automotive-aftermarket/technical_bulletin_03_parallel_vs_tapered_spring-1.pdf). I used idealised regions of 1.8 and 2.0 mm diameter, keeping the material the same. Each spring has four thin turns and four full turns. There are no cracks in this model. The [usual approximate coil stiffness](https://mechanics.ju.se/MachineElements/springs.html) varies with the fourth power of wire diameter. A thinner section gives more under the same force and can carry more elastic energy. In the simple linear series approximation, U = F²/(2k).

| Starting layout, 96 elements per turn | Turns 1–2 | 3–4 | 5–6 | 7–8 | Total µJ |
|---|---:|---:|---:|---:|---:|
| Uniform, end pull alone | 25.06% | 24.94% | 24.94% | 25.06% | 1.50792 |
| Thin outer quarters | 30.24% | 19.76% | 19.76% | 30.24% | 1.19424 |
| Thin inner quarters | 19.89% | 30.11% | 30.11% | 19.89% | 1.19550 |
| Uniform, temporary holds towards centre | 30.23% | 19.77% | 19.77% | 30.23% | 1.53975 |
| Uniform, temporary holds towards ends | 19.89% | 30.11% | 30.11% | 19.89% | 1.53975 |

Both thin-wire layouts have the same wire mass to numerical precision. Both split storage equally between the halves by symmetry. Their total energies differ by about 0.11%. The locations of stiffness and mass also change. A later difference in release could have several causes. The model uses abrupt diameter changes and ignores local transition stresses.

**One unchanged spring with two temporary holds.** Starting from its ordinary equilibrium, shift the points after turns 2 and 6 by 5 µm each towards one another, then consider a second preparation shifted equally away from one another. About 6.37 mN at each point maintains these positions. The end holding force differs too, 33.34 versus 26.98 mN. The total energies match because the two perturbations are equal and opposite around an equilibrium of a quadratic energy at fixed end displacement. Reflection of the loading about the middle gives equal half shares. In hardware the two holds and the sliding end would have to release together with minimal disturbance. The model does not establish whether that can be done accurately enough.

## What remains open

For every layout the T481 formula 2B/(A+B) predicts x = 1 at the central handover because the starting halves are equal. This equality is built into the preparation. No outcome has been observed here. Before running a release, specify a directional or numerical prediction based on the quarters and fix the event definition and numerical tolerance. A difference would show a limit to the half totals in this model. Predicting that difference from the quarter measurements is a stronger test. A real measurement would be needed to establish how well either prediction transfers.

## Reproduce

Run `python static_check.py` with NumPy, SciPy and the neighbouring T479 code available. Compare standard output with [static_results.csv](static_results.csv). The [script](static_check.py) solves all free degrees of freedom, checks the reaction forces and elastic work, and adds per-element strain energies within each quarter. Wire diameter changes rescale axial stiffness by the square of the diameter ratio and torsional and bending stiffness by its fourth power. The reported shares change by less than 0.01 percentage point over 48, 96 and 192 elements per turn. No time integration, fitted release target or artificial assignment of energy shares enters this calculation.
