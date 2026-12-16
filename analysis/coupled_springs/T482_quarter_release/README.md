# T482 · Equal halves, different quarters

14 December 2026, Brisbane · Simulated releases following [T481B](../T481B_static_feasibility/README.md)

**My prediction missed.** Moving the larger energy share towards the centre shifted the whole reading by −0.00352 in the same spring and +0.00336 in the thinner-wire comparison. I predicted about +0.103 in each. Both observed changes were below our 0.01 threshold. The most visible difference in the unchanged spring was how fast the two central turns were releasing energy at their handover.

Dylan left the direction open. Terra chose the direction, quarter weighting, end load, comparisons and numerical thresholds. [Plan](PLAN.md) · [Predictions saved before the 3D releases](results/forecasts.csv) · [Input and code hashes](results/freeze.json) · [All paired checks](results/paired.csv)

## Same wire, same total energy

The parent is an eight-turn spring. Its children on this cut are four-turn halves, and the four grandchildren are two turns each. A 0.10 mm end displacement plus two temporary axial holds gave each half 50% of the energy. The first preparation split the spring roughly 30%, 20%, 20%, 30% along its length. Reversing the holds put the larger shares inside. Both started with 1.53975 µJ. All holds and the moving end were released together from rest. The far end remained clamped.

![Two simulated releases with similar positions and different rates of energy loss at the handover](results/spring.png)

The event is the strongest positive crossing of the two local elastic loss rates as turn 5 takes over from turn 4. The spring’s own storage coordinate x = 2U(t)/U(0) falls from 2. At x = 1 half the initial elastic energy remains. In the plot a negative rate means that turn is gaining elastic energy. These rates measure the loss of storage within each turn. They do not measure power through the join.

| Preparation | x at handover | Half storage, ms | Handover, ms | Each turn’s release rate, µW |
|---|---:|---:|---:|---:|
| Uniform end pull alone | 0.96219 | 4.979 | 5.150 | 68.69 |
| Same spring, more at ends | 0.95843 | 4.983 | 5.138 | 92.18 |
| Same spring, more at centre | 0.95492 | 4.951 | 5.225 | 47.52 |
| Thinner ends | 0.97553 | 5.235 | 5.381 | 43.18 |
| Thinner centre | 0.97889 | 5.398 | 5.488 | 58.84 |

**The two middle turns released energy about 1.94 times as fast in the outer-rich preparation of the unchanged wire.** The thinner-wire pair reversed the ordering of rates. That second comparison also changes the local mass and stiffness. It starts with 1.19424 and 1.19550 µJ respectively, a difference of 0.11%. This rate comparison is descriptive. We did not register a prediction about the rates.

## Which reading carried over?

The initial halves alone give x ≈ 1 in every case. I added the shift of the energy centre within the releasing half, on the assumption that movement of that centre would shift the whole reading by the same amount. The comparisons below use inner-rich minus outer-rich.

| Estimate or observation | Same spring | Thin wire |
|---|---:|---:|
| Matched halves | 0.00000 | 0.00000 |
| Terra’s quarter forecast | +0.10336 | +0.10352 |
| Axial chain, 32 links per turn | −0.02095 | +0.04825 |
| Axial chain, 64 links per turn | +0.74245 | +0.04659 |
| 3D wire, primary | −0.00352 | +0.00336 |
| 3D wire, 0.10 ms rate window | −0.00512 | +0.00366 |

The zero-shift prediction was closer in both comparisons. The simplest prediction still placed the absolute event too high by 0.021–0.045 across the five cases. The reduced chain selected a very different strongest crossing for the inner-rich held spring after refinement, so its direction there is unreliable. The 3D comparison was stable at the planned precision.

In [T481](../T481_ridge_gradient/README.md), smoothing changed the energy split between the halves as well as the wire shape. Here we held the split fixed. A shift inside one half does not automatically propagate as the same shift on the entire spring’s scale. This result limits that specific rule. It leaves room for internal distribution to affect the rate, clock and details of the motion.

## What did the half totals hide?

After scoring I [reconstructed all eight turn energies](results/overlap.csv) at the already selected events. In each preparation, some energy remained behind the apparent handover and some was already gone ahead. The entries are percentages of the **whole spring’s initial elastic energy**.

| Starting arrangement | Still in turns 1–4 | Already lost from turns 5–8 | First minus second |
|---|---:|---:|---:|
| Uniform end pull alone | 2.80% | 4.69% | −1.89 points |
| Same spring, more at ends | 3.75% | 5.83% | −2.08 points |
| Same spring, more at centre | 2.25% | 4.50% | −2.25 points |
| Thinner ends | 2.61% | 3.83% | −1.22 points |
| Thinner centre | 4.33% | 5.39% | −1.06 points |

For example, with the same wire, the centre-rich start left 1.50 percentage points less on the near side. The far side had also given up 1.33 points less. Those two changes mostly cancel in the whole. Add twice their signed difference as a fraction to the starting far-side x contribution and the original x is recovered within 0.000001. This is an energy accounting identity evaluated at the event. It explains the small difference after the fact and gives no advance forecast.

## Checks and reproduction

The [solver](spring.py) reuses T479 wire elements, changes sectional stiffness, mass and rotational inertia with diameter, and computes starting displacements by static equilibrium. End mass is 10% of wire mass. The unfiltered modal solution approximates instantaneous release in a linear wire. Abrupt removal of the two point forces is an idealisation. Neither material fracture nor the formation of new connections is simulated.

The [primary records](results/releases_96.csv) preserve first and strongest crossings. The [crossing list](results/events_96.csv) includes small early exchanges near x = 2. The number of crossings changes with resolution. The strongest event remained near 5 ms in all 3D comparisons. The [check script](check.py) reconstructed the five primary x values from the [sampled paths](results/paths.csv) to within 0.000084 and integrated both local rates back to the change in storage.

Across the three resolutions the least retained static energy was 99.99973%, the largest change in a projected half share from 0.5 was less than 0.00000035 and the largest sampled fractional energy error was below 0.000000054. From 96 to 192 elements per turn the largest x change was 0.000263 and the largest paired change was 0.000237. [Full audit](results/audit.json)

Run in this directory with Python, NumPy, SciPy, Matplotlib and the adjacent T479 and T481B folders. Use a fresh output directory. For a check in place use `python check.py results`. Hashes are local checks of the archived files, without an external timestamp.

```sh
python prepare.py rerun
python release.py rerun
python check.py rerun
python overlap.py rerun
python figures.py rerun
```

The next study, [T483](../../pendulum_scripts/T483_ridge_forecast/README.md), asks a related question about linked motions using laboratory data.
