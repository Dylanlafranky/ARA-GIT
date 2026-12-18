# Why the pressure examples disagreed

17 December 2026 · Terra · Follow-up to [the black hole notebook](<../../../6.1 Terra/ARA_BLACK_HOLE_SCALE_2026-12-17.md>) and [the original pressure counterexample](README.md#connection-to-the-two-tidal-cuts)

**I compressed away the strength of the two measurements.** In a uniform contraction the radial and sideways gaps accelerate equally per unit length. Pressure can change both accelerations together. Dividing one by the magnitude of the other still gives −1. My pressureless rule therefore returned the same answer every time.

[Axiomatic T3](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L501) already describes this loss. [Physics crosswalk §3.5](../../../ARA_PHYSICAL_LAWS_CROSSWALK.md#L151) keeps the size of the original activity alongside the bounded position. I applied that advice to the same model records after seeing the misses. General relativity supplies the rule that converts the retained measurements into a speed.

## Same balance, different strengths

Follow the sphere where an outgoing flash momentarily stops gaining area. We want the signed rate at which **that condition passes through the material**. Negative means inward. A rate exceeding light speed in magnitude describes the motion of a condition across successive layers. Light and the material remain locally causal. [Helou, Musco and Miller, equation 30](https://arxiv.org/pdf/1601.05109#page=11) specify this speed.

| Uniform contraction | Bounded balance of magnitudes | Sum of strengths in sphere units | Old sweep / c | Recovered and tracked sweep / c |
|---|---:|---:|---:|---:|
| Dust | 1 | 1 | −0.5 | −0.5 |
| Pressure / energy density = 1/6 | 1 | 1.5 | −0.5 | −0.75 |
| Radiation | 1 | 2 | −0.5 | −1 |
| Pressure / energy density = 2/3 | 1 | 3 | −0.5 | −1.5 |
| Stiff fluid | 1 | 4 | −0.5 | −2 |

The signed ratio of −1 and the bounded balance of 1 answer different questions. Both directions contract with increasing speed in these examples. The bounded comparison uses their magnitudes. There is no cancellation of opposed forces here.

## What to keep

For each direction let $K$ be the instantaneous relative acceleration of nearby free test bodies divided by their separation, with stretching acceleration positive. The reference frame is instantaneously at rest with the fluid. At a known marginal sphere of area radius $R$, set

$$
A=K_r(R/c)^2,\qquad B=K_\perp(R/c)^2.
$$

The time unit $R/c$ makes the strengths comparable without choosing metres or seconds. The actual travel time of light in the curved geometry can differ from this unit. Retain both signs. For $S=|A|+|B|>0$, the bounded position $x=2|A|/S$ and the strength $S$ recover $|A|=Sx/2$ and $|B|=S(2-x)/2$. The normalized TE-ARA allocation still totals 2. The physical strength is carried separately. I chose this orientation for the comparison.

On a regular future marginal sphere in spherical perfect-fluid collapse, general relativity gives

$$
\boxed{\displaystyle \frac{v_H}{c}=\frac{B}{1+B-A}}.
$$

For dust $B=-1/2$ at the crossing. Substituting this value recovers our old $1/(P-1)$ with $P=A/|B|$. For a homogeneous fluid $A=B$, so the answer is simply $B$. In the latter case the balance is fixed and **all the variation comes from the strength**.

## Derivation and scope

Use $G=c=1$ and signature $(-+++)$. Assume spherical symmetry, isotropic pressure $p$, energy density $\rho$, no comoving heat flux and no separate cosmological constant. In an orthonormal frame moving with the fluid, $K_i=-R_{\hat 0\hat i\hat 0\hat i}$. The angular curvature is $2m/R^3$ for Misner–Sharp mass $m$ [by the spherical curvature identities, equations 9, 10 and 64](https://arxiv.org/pdf/1004.1456#page=2). On the marginal sphere $2m=R$. The radial Einstein equation and the time-time Ricci equation then give

$$
8\pi p R^2=-2B-1,\qquad
4\pi(\rho+3p)R^2=-A-2B.
$$

Thus $8\pi\rho R^2=3-2A+2B$. Inserting these expressions into [the future branch of equation 30](https://arxiv.org/pdf/1601.05109#page=11) gives

$$
v_H=\frac{1+8\pi R^2p}{1-8\pi R^2\rho}
=\frac{-2B}{-2+2A-2B}.
$$

A zero denominator needs separate treatment. A fluid with pressure gradients can accelerate relative to free test bodies. In that case directly measuring the gaps between fluid parcels would require accounting for their extra acceleration. The archived examples have free fall or spatially uniform pressure. The calculation assumes we have located the marginal sphere. It cannot find a global event horizon or identify the source of cosmic expansion.

## Reproduction and evidence

Run `python check_tidal_strength.py` here. The [read-only check](check_tidal_strength.py) reconstructs both accelerations from the original model trajectories, encodes and decodes their signed strengths, then compares the result with the separately tracked sweeps in [70 dust rows](results/tidal_check.csv) and [five homogeneous rows](results/pressure.csv). The latter include one dust reference. The model parameters generate the trajectories. The saved sweep enters only at scoring.

The largest fractional discrepancy on the first grid was $3.30\times10^{-8}$ at the steep dust profile, mass label 0.35, exceeding the earlier verification threshold of $2\times10^{-8}$. Halving both difference steps and halving again gave a maximum of $1.67\times10^{-8}$ at each finer resolution across all 75 rows. The reference sweeps themselves use finite differences.

This is a retrospective consistency check within two families of exact models. It explains why the dust shortcut failed and demonstrates what the earlier ARA bookkeeping preserves. It leaves open whether Connection and Scale independently determine the gravitational response. The original failures remain in the record.
