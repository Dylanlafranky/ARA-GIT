# What goes round, what moves up and what repeats?

16 December 2026 · Dylan's spring idea · [Reconstruction](verify_helix_directions_2026_12_16.py) · [Original T479B](../analysis/coupled_springs/T479_coil_grandchild/README.md#b--power-across-the-join)

Dylan describes a circumference unwinding as it advances, with upward and downward pathways, directional preferences and a spherical grid that becomes visible again on zooming in. My interpretation below separates the wire, the directions it offers, and the actual transfer at a particular time. This is a retrospective look at the spring we already simulated. All earlier forecasts and scores stand.

## The same direction one level higher

Imagine putting the tip of a pencil against the wire, pointing along it towards the clamp. Carry the pencil once around the coil. It points in its original direction again, one pitch higher. The direction closes while the position advances. Seen from the end the turn closes too. Following the actual wire takes us to a different place.

Draw every such arrow with unit length from a common centre. Their tips lie on a sphere by construction. For the [T479 reference helix](../analysis/coupled_springs/T479_coil_grandchild/mechanics.py#L49), radius R = 20 mm and pitch h = 15 mm in series B. With angle θ in radians and b = h/(2π), the position and the unit tangent towards the clamp are

    r(θ) = (R cos θ, R sin θ, bθ)
    T(θ) = (−R sin θ, R cos θ, b) / √(R² + b²)

A complete turn spans 126.556 mm of ideal wire. Its tangent has a constant vertical component of 0.118525. The tips trace a circle at **+6.807° latitude**. The opposite direction gives the antipodal circle at **−6.807°**. The two options at one location are opposite through the centre. This construction is called the [tangent spherical image](https://theronhitchman.github.io/differential-geometry/projects/sphere_image.pdf).

An enlarged or reduced copy preserves these circles if h/R stays fixed. The vertical spacing in physical units changes. Different pitch angles give different latitudes. The single constant-pitch helix supplies just one pair of circles. The grid is a coordinate system I chose for the arrows. To locate a point on the wire we also need the turn number. In the present model a turn has no direct bridge across the air gap to the one above it.

## Two ends feeding one region

I revisited [the original worked example](../analysis/coupled_springs/T479_coil_grandchild/results/power96.csv#L9) of eight turns and a moving mass equal to 5% of the wire mass. I kept its earlier 5.77926 ms peak time at 4½ turns, counting from the moving end. I chose the other cuts after inspecting the solution. Values below are total mechanical power, including force and torque. Each direction is the net transfer through that wire section. Drawing it on the undeformed tangent is my convention. Only the scalar transfer through each section was calculated.

| Turns from moving end | Power across that cut | Towards |
|---:|---:|---|
| 2½ | 30.791 µW | Clamp |
| 3 | 26.744 µW | Clamp |
| 3½ | 11.962 µW | Moving end |
| 4 | 69.389 µW | Moving end |
| 4½ | 86.181 µW | Moving end |
| 5½ | 43.697 µW | Moving end |

At 2½ and 4½ turns the reference wire points the same way. Energy enters the intervening section from **both ends**. The cuts at 4½ and 5½ share both their reference heading and transfer direction but the powers differ by almost a factor of two. Geometry locates possible directions. A history of loading, inertia and motion is still needed to predict which one and how much.

Define P(s) as positive towards the moving end. A segment from a to b, where a < b, gains total energy at rate P(b) − P(a). Positive gain includes motion and elastic storage together. This is an instantaneous rate, so it gives no duration or amount held on its own.

| Scale | Net rate of gain in each piece from the lower turn number upwards, µW | Combined, µW |
|---|---|---:|
| Two turns together | 116.972 | 116.972 |
| One turn each | 42.754 and 74.219 | 116.972 |
| Half a turn each | 4.047, 38.707, 57.427 and 16.792 | 116.972 |

Totals use unrounded values. The 11.962 µW crossing 3½ matters to each child. One loses exactly what the other gains there. That crossing disappears from the combined balance. This is the [July shared-boundary rule](../analysis/physics_ladder/ARA_CHILD_PARENT_COMPOSITION_REPORT_2026-07-23.md#L65) in a concrete example. The accounting repeats at every cut. The shares differ. Subdivision on a computer cannot itself show that the material contains smaller springs.

## Preferred direction for this release

I integrated each positive and negative part of the [archived T479B power traces](../analysis/coupled_springs/T479_coil_grandchild/results/power_paths.csv) separately from release to the first trough of total elastic energy. The chosen join is halfway through turn floor(N/2) + 1. A recrossing contributes again to gross transfer. Signed transfer subtracts the two amounts. The figures concern this join and window, not a full cycle.

| End mass as a fraction of wire mass, eight turns | Towards moving end | Towards clamp | Clamp share of gross |
|---|---:|---:|---:|
| 0 | 184.11 nJ | 90.42 nJ | 32.94% |
| 0.05 | 190.12 nJ | 59.23 nJ | 23.75% |
| 0.50 | 515.34 nJ | 0.019 nJ | 0.004% |

The moving-end direction had the greater integral in all 18 simulations. In each of the six lengths the clamp share decreased as the added mass increased. The end conditions were asymmetric throughout. We started from a displacement applied at one end, with the other clamped. This establishes a preference during that preparation. It does not establish a one-way property of the wire, a second physical route or a closed flow around the spring. A net power reading also cannot separate simultaneous waves passing one another.

## A physical change of scale

The entire spring was pulled along its axis. The [element energy terms](../analysis/coupled_springs/T479_coil_grandchild/mechanics.py#L14) show that **97.89% of its initial elastic energy** in this example was twist of the wire about its own local axis. At 5.77926 ms twist still accounted for **97.59% of the elastic energy remaining**. This is a share of storage. It says nothing by itself about the proportion of transfer carried by torque.

[Fletcher, Tarnopolskaya and de Hoog (2001), pp. 34–35 and figure 1](https://www.phys.unsw.edu.au/music/people/publications/Fletcheretal2001.pdf#page=3) describe how a long-wave twist at the rod scale can appear as longitudinal motion at the spring scale. Their paper also models a *hyperhelix*, a smaller helix wound into a larger helix. That provides a specific comparison for Dylan's zoom idea. Their nested winding is built into the object. In the ordinary wire here the repeated structure so far is in the directions and in how we account for energy.

## Reproduction and open question

Run `python verify_helix_directions_2026_12_16.py` from this folder. The default checks the archived hashes, integrates the 257 samples per case with linear interpolation across zeroes and checks against the derivative of regional energy. Add `--replay` for the 48- and 96-element reconstructions with NumPy and SciPy. At the chosen time the two meshes differed by at most 0.89 µW across the 15 sections. The two-turn gain changed from 117.24 to 116.97 µW. The dense 96-element integration gave 190.14 and 59.25 nJ at 4½ turns. `--frames` emits a 96-element replay at eighth-turn cuts, with the original peak time inserted. The same solver supplies both calculations. No laboratory observations have been added.

I would reverse the winding while keeping the axial load, clamp and mass fixed. For the symmetric wire model I expect a reversal of the circumferential sense with unchanged power towards each end at the matching cut. Then exchange which end is held and which is released. This separates a preference tied to the loading from a proposed preference tied to the winding. Dylan has yet to specify a separate prediction for that comparison.

## Which points are neighbours?

Dylan connected the atomic response of the spring to electric current in a coil. Near equilibrium, small relative displacements of atoms can be modelled with [spring-like restoring forces](https://www.feynmanlectures.caltech.edu/II_39.html). This repeats a force law at another scale. It does not imply miniature helical wires between atoms.

Pick two points on the wire's centreline exactly one turn apart. In our undeformed example the distance along the wire is 126.56 mm. Their straight-line separation is just 15 mm. T479B connects them mechanically through the intervening wire. If the wire carries a current, its [electromagnetic field can carry energy in the surrounding space](https://www2.oberlin.edu/physics/dstyer/Electrodynamics/VisualizingZ.pdf). The turns can also exert a force across the gap. These are distinct quantities. Magnetic attraction alone does not demonstrate a transfer of energy from one turn to the other.

**For the [later textbook work](ARA_TEXTBOOK_AND_MEASUREMENT_PLAN_2026-12-15.md).** The [University of Illinois PHYS 212 review, question 8, page 6](https://courses.physics.illinois.edu/PHYS212/fa2024/practice/212FinalReviewSlides-Solutions.pdf#page=6) asks how a conducting spring with electrically isolated turns responds to current. My extension is to reverse the current in the entire winding, then consider reversing only one of two separately driven loops. In the ideal magnetic comparison, reversing both currents preserves the attraction. Reversing only one makes the loops repel. [Stony Brook demonstration](https://labdemos.physics.sunysb.edu/k.-electromagnetic-principles/k1.-forces-on-moving-charges/force_between_current_carrying_coils). Keep heating and material effects separate. The answer is known and this is a worked-example candidate. No electrical interaction was included in the spring simulation.
