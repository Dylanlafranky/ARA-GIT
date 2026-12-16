# A child, a parent twice its size and two light signals

**[Read the branch from dark matter through Dylan's −1, −1, +2 observation](<../../../6.1 Terra/ARA_FROM_DARK_MATTER_TO_THE_TWO_SPHERES_2026-12-16.md>)** · [Check the two signed balances](verify_balance.py)

16 December 2026 · Terra · Exploratory calculation using [T487's saved expansion history](../../dark_sector/T487_nested_cuts/README.md) · [Run the calculation](check.py)

Dylan proposes that spacetime is a child of Connection and Scale and that the parent has twice the child's span. The [existing octave rule](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L418) assigns a full child one half of the next parent diameter. This gives a relative scale. The physical quantity that doubles still needs a choice.

**What I found.** In one particular model, both light signals momentarily keep pace with their respective targets at the T487 parent ridge. Later the two signals meet, yet only one ever reaches its target. The calculation selects a gap of one Hubble radius. It selects a size ratio of two when the inner radius is itself one Hubble radius.

## How I translated the idea

I chose two concentric reference spheres. The inner one has radius $R_H=c/H$. The outer one has radius $2R_H$. The ratio of their diameters is also two. Both change with the expansion rate H. I chose the Hubble sphere because of [our earlier speed comparison](../escape_and_diameter_2026-12-16/README.md#L85). There is no measured boundary of spacetime in this exercise. The two surfaces are markers on a map, with no requirement that material particles can follow them.

I also chose the comparison. At one cosmic time, send light outwards from the inner surface and inwards from the outer one along the same line. Ask how fast each signal's **remaining distance to its target** is changing at launch. A rate of zero is a momentary balance. The distance between the two shells is initially nonzero.

This uses two radial paths on one line. The [earlier two-wave example](<../../../6.1 Terra/ARA_THE_TWO_WAVES_AND_THE_UNKNOWN_VECTOR_2026-12-14.md>) used opposing light directions perpendicular to the common expansion. No perpendicular Di-ARA branch is inferred here.

## What the ridge gives us

Use cosmic time and proper radial distance D from a chosen comoving centre in a flat, homogeneous expanding universe. In these coordinates radial light changes distance at $HD+c$ outwards or $HD-c$ inwards. [Davis & Lineweaver, equations 19–21](https://arxiv.org/pdf/astro-ph/0310808#page=19) give the velocity decomposition. A local observer moving with the expansion measures c in either direction. A distance rate of 2c on this map is allowed.

At T487's balance of matter-driven slowing and vacuum-driven acceleration, the deceleration parameter $q=-a\ddot a/\dot a^2$ passes through zero. Differentiating $R_H=c/H$ with $H=\dot a/a$ gives $\dot R_H=c(1+q)$. At the balance instant this is c. The inner marker keeps pace with the expanding surroundings there. The outer marker does the same at twice the distance.

| Signal at launch | Rate of change of its distance from the centre | Target radius growth | Rate of change of remaining gap |
|---|---:|---:|---:|
| Inner → outer | $c+c=2c$ | $2c$ | 0 |
| Outer → inner | $2c-c=c$ | $c$ | 0 |

The inward pulse travels locally towards the centre while its distance from that centre increases. The inner boundary increases its own radius just as fast at this instant. Similarly the outer target initially moves away as fast as the outward pulse advances.

Across [all 15 saved T487 stages](launch_rates.csv), the two signed gap rates are $2qc$ and $-qc$. Each row is a fresh launch. Positive means the gap opens.

| Stage | Parent ARA | Outward gap rate in units of c | Inward gap rate in units of c |
|---|---:|---:|---:|
| Redshift 1 | 0.71139 | +0.35105 | −0.17552 |
| Acceleration handover | 1.00000 | 0 | 0 |
| Today in the model | 1.63075 | −1.06490 | +0.53245 |

The two signs reverse together. Both rates depend on the same q, so there is one balance condition. The fixed April proportions set the epoch in T487. The equality itself follows from the kinematics whenever q reaches zero.

## What actually picks two?

Let the radii be $sR_H$ and $ksR_H$, with constant $s>0$ and $k>1$. At the ridge both remaining gaps have the same initial rate

$$
\frac{\dot g}{c}=s(k-1)-1
=\frac{R_{\rm outer}-R_{\rm inner}}{R_H}-1 .
$$

Thus the balanced gap is one Hubble radius. The following pairs all work, as the [nine comparisons](radii_at_ridge.csv) illustrate.

| Inner radius in Hubble radii | Outer radius in Hubble radii | Size ratio |
|---:|---:|---:|
| ½ | 1½ | 3 |
| 1 | 2 | 2 |
| 2 | 3 | 1½ |

There is a useful reverse reading. If Dylan's factor of two is fixed first, requiring the two gaps to balance selects $R_{\rm inner}=c/H$. Equally, if we first define the inner surface as where an inward ray momentarily holds its distance from the centre, then $HR_{\rm inner}=c$, and the matched outer surface has twice its radius. Either reading uses my extra condition of balanced signal gaps. Nothing here establishes that the two surfaces are separate physical rungs of reality.

## Do the signals arrive?

Keep the **same** two signals launched at the ridge. Continue T487's flat, pressureless matter plus constant positive vacuum model into the future. This is a conditional extrapolation. The markers continue to follow $R_H(t)$ and $2R_H(t)$. Material receivers travelling with the expansion would have different paths.

| Event | Scale factor divided by its launch value | T487 scale factor, today = 1 |
|---|---:|---:|
| Launch at the ridge | 1 | 0.609503 |
| The signals pass one another | 1.690127 | 1.030137 |
| The outward signal reaches the outer marker | 1.906976 | 1.162308 |
| The inward signal reaches the inner marker | Never in this model | — |

The signals' meeting is a crossing of paths, with no assumed interaction. The time order shows why matching the motion at launch and completing a transfer are different checks.

### Calculation and long-term limit

Use a ruler that expands with the background, and measure comoving distances in units of the inner comoving radius at launch. Let $u=a_{\rm launch}/a$, which falls from 1 to 0. Matter density at launch is twice the vacuum density. With matter diluting as $a^{-3}$, $H/H_{\rm launch}=\sqrt{(1+2u^3)/3}$. Define

$$
f(u)=\sqrt{\frac{3}{1+2u^3}},\qquad
B(u)=u f(u),\qquad
J(u)=\int_u^1 f(w)\,dw .
$$

The inner and outer markers are at B and 2B. The light pulses are at $1+J$ and $2-J$ by the [comoving light-distance integral](https://ned.ipac.caltech.edu/level5/Hogg/Hogg4.html). The signals meet when $J=1/2$. The outward pulse reaches the outer marker when $1+J=2B$. After launch B decreases and J increases.

The remaining inward gap is $2-J-B$. Its derivative with respect to u is $-u f'(u)>0$ for $u>0$. Since u decreases with time, the gap approaches its minimum in the infinite future. Even then $J(0)<\sqrt{3}<2$ and $B(0)=0$. The computed limiting gap is **0.520628** in the chosen comoving units. This proves the missed arrival in the stated model without choosing a simulation end date.

## Scope and reproduction

Run `python check.py` here using Python 3.9 or later. The script reads [budgets](../../dark_sector/T487_nested_cuts/results/budgets.csv) and [handovers](../../dark_sector/T487_nested_cuts/results/handovers.csv) without changing those files. It checks the radius growth rate by central differences, varies both radii and verifies the light paths at two integration resolutions and in the original model's scale factor. See [computed crossings and limits](paths.json).

This was a follow-up to a discussion, with the model and known ridge in view. I chose the radial comparison and inspected the model before writing this note. It is a crosswalk and a conditional consequence, with no new measurement of the size of spacetime or independent derivation of c. The physical question is what would identify the child boundary and the second surface independently of this construction.
