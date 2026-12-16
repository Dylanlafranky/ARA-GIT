# T460 frozen protocol — causal interior, expanding boundary and c

**Status:** frozen before numerical execution  
**Test type:** exact special-relativity crosswalk and ARA formalisation  
**Empirical observations:** zero

## Question

Do the two independently developed threads

1. continued identity as a connected sequence of state slices; and
2. `c` as the interface between a spatially expanding frontier and a temporal
   interior

meet on one exact, non-arbitrary geometry?

## Identity and scale notice

This is not a continuation of T459's empirical quasar population. It changes
medium to ideal flat spacetime and changes target from lens-specific timing to
the causal geometry beneath any local relativistic measurement. Passing is a
faithful typed crosswalk to established relativity, not evidence that ARA causes
relativity or that Time is ontologically a material field.

## Established physics anchor

Use one spatial dimension for calculation and retain the three-dimensional
interpretation of each light-front cross-section:

\[
c^2d\tau^2=c^2dt^2-dx^2.
\]

For inertial speed `v` and `beta=v/c`,

\[
\left(\frac{d\tau}{dt}\right)^2=1-\beta^2.
\]

The future light boundary satisfies `|x|=ct`; timelike continued identities
satisfy `|x|<ct`; spacelike-separated events satisfy `|x|>ct`.

At fixed coordinate time `t`, the three-dimensional light front is the sphere

\[
S^2_t: r=ct,
\]

and its causally reachable spatial interior is the ball

\[
B^3_t: r\le ct.
\]

The whole future causal history is the cone formed by stacking these balls. A
single continued identity is one timelike worldline through the cone, not the
whole interior volume.

## Frozen ARA crosswalk

Define two independently interpretable 0–2 allocations:

\[
S_E=2\left(\frac{v}{c}\right)^2,
\qquad
T_C=2\left(\frac{d\tau}{dt}\right)^2.
\]

- `S_E` is spatial traversal/boundary exposure relative to the null frontier.
- `T_C` is retained proper-time connection of the continued identity relative
  to the selected observer.
- `T_C` is not lifespan. Lifespan is the integral of positive `dτ` along the
  realised identity path.
- The coordinate allocation is observer-relative; proper time along the full
  worldline is invariant.

The exact typed prediction is

\[
\boxed{S_E+T_C=2}.
\]

No fitted coefficient is allowed.

## Predeclared landmarks

- `beta=0`: `(S_E,T_C)=(0,2)` — no spatial traversal in that frame and maximum
  proper-time fraction.
- `beta=1/sqrt(2)`: `(1,1)` — ARA ridge on this declared cut.
- `beta→1`: `(2,0)` — null boundary; a light ray has zero proper time.
- `beta>1`: `T_C<0` — outside the physical timelike identity domain, not a
  valid continuation of the same ARA allocation.

## Information-cubed interpretation

For successive state slices

\[
I_A,\quad I_B,\quad R_{AB},
\]

`R_AB` is the causal/timelike relation demonstrating that `I_B` can continue
`I_A`. The light boundary is the limiting relation at which the proper-time
interior of a massive identity collapses to zero. This is an ARA interpretation
of the causal classification, not an additional physics equation.

## Exact tests

1. Sweep 10,001 speeds from `beta=0` to `0.999999` and verify closure to
   floating-point tolerance.
2. Recover the ridge numerically and compare it with `1/sqrt(2)`.
3. Verify null, timelike and spacelike classification from the interval sign.
4. Transform event increments among observers at rapidities corresponding to
   `beta=-0.6`, `0`, and `+0.8`; verify invariant proper interval.
5. Verify that light speed remains `c` for all three observers under relativistic
   velocity addition.

## Controls

1. **False boundary speeds:** substitute `0.8c` and `1.2c`. They must not remain
   unchanged for boosted observers.
2. **Euclidean interval:** replace subtraction with addition. It must not remain
   invariant under Lorentz boosts.
3. **Linear complement:** use `2(1-|beta|)` instead of the proper-time square.
   It may close algebraically with `2|beta|`, but it must fail the measured
   proper-time relation except at endpoints. This separates arbitrary closure
   from the relativistic geometry.

## Singularity-flip boundary

T460 may identify the null surface as a candidate ARA handover boundary because
the retained timelike proper-time allocation reaches zero there. It may not
claim that a massive identity physically crosses to `beta>1`, nor that a black
hole singularity is involved. Formalising the broader ARA singularity flip is a
subsequent mathematical task.

## Interpretation levels

1. **Exact physics:** interval classification, Lorentz invariance and invariant
   local light speed.
2. **Exact typed crosswalk:** `S_E+T_C=2` under the declared squared ratios.
3. **Conditional ARA interpretation:** causal interior as Time-connection volume,
   light front as Space-expansion boundary, and `c` as their interface.
4. **Not tested:** universal Time field, cosmological expansion as the full Space
   parent, or a physical singularity flip across the null boundary.
