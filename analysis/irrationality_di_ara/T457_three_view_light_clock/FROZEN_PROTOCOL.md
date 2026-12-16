# T457 — Three-view light-clock ARA calibration

**Status:** frozen before execution  
**Test type:** exact analytical calibration plus a clearly labelled synthetic dynamic extension  
**Empirical observations:** zero

## Question

Can the same light-clock reflection events be represented as:

1. two independently retained half-traversal children;
2. one compressed round-trip parent tick; and
3. three simultaneous relational cuts—the clock frame and two inertial observer frames—while preserving the exact ARA parent/child allocation and Information³ closure?

A secondary question asks what a changing, local observer relation would look like if it were plotted as a candidate time-facing wave. This secondary construction is a mechanism calibration, not evidence that nature contains the proposed universal wave.

## Who, what, when, where, why and how

- **Who:** one ideal transverse light clock and two observers of the same mirror-reflection events.
- **What:** event index, half-traversal identity, elapsed coordinate time, clock displacement, branch-vector components, rapidity and ARA coordinates.
- **When:** exact constant-velocity calibration over 240 half traversals; synthetic dynamic extension over 720 half traversals.
- **Where in ARA:** whole clock = parent identity; upward and downward light legs = child A and child B; reflection = child handover; full round trip = compressed parent tick. Observer cuts are relations to the same parent, not additional children.
- **Why:** determine whether the proposed measurement architecture is internally exact before seeking public three-view experimental data.
- **How:** use the canonical ARA sum–difference theorem, the typed transverse-boost light crosswalk, rapidity addition, Lorentz reconstruction, and chronology/lineage controls.

## Frozen constants and calibration views

- Mirror separation: `L = 1 metre`.
- Exact vacuum light speed: `c = 299,792,458 m/s`.
- One half traversal in the clock frame: `L/c`.
- One round-trip parent tick: `2L/c`.
- Clock frame: `beta = 0`.
- Observer 1: `beta = 0.6`.
- Observer 2: `beta = 0.8`.
- Constant calibration length: 240 half traversals = 120 parent ticks.

The chosen observer speeds are deliberate landmarks. They place the two observer cuts equally on opposite sides of the ARA ridge:

\[
x_P=2\beta^2,
\qquad
x_C=2(1-\beta^2),
\qquad
x_P+x_C=2.
\]

Thus Observer 1 is `(0.72, 1.28)` and Observer 2 is `(1.28, 0.72)`. This symmetry is designed and must not be reported as a discovered empirical regularity.

## Retained children

For every interval `n -> n+1`:

- child A is the half traversal from mirror 0 to mirror 1;
- child B is the half traversal from mirror 1 to mirror 0;
- even and odd reflection events retain the mirror identity;
- only the ordered pair `A + B` is compressed into one parent tick.

No analysis may replace the two children with a round-trip average before the child rows have been written.

## Exact branch geometry

For each constant observer cut:

\[
\mathbf v_A/c=(\beta,+1/\gamma),
\qquad
\mathbf v_B/c=(\beta,-1/\gamma).
\]

The canonical sum–difference lock gives:

\[
\mathbf P/c=(\beta,0),
\qquad
\mathbf C/c=(0,1/\gamma).
\]

The branch magnitude must remain one, the shared/opposed components must be orthogonal, and:

\[
\cos\theta=x_P-1=2\beta^2-1.
\]

## Three-view relational closure

Use signed rapidity:

\[
\eta_i=\operatorname{artanh}(\beta_i).
\]

For the two observer cuts:

\[
\Delta\eta=\eta_2-\eta_1,
\qquad
\beta_{12}=\tanh(\Delta\eta).
\]

Observer 2 event coordinates must be reconstructible from Observer 1 event coordinates and `Delta eta` using the Lorentz boost:

\[
ct_2=\cosh(\Delta\eta)ct_1+\sinh(\Delta\eta)x_1,
\]

\[
x_2=\sinh(\Delta\eta)ct_1+\cosh(\Delta\eta)x_1.
\]

This is the frozen Information³ test: two observed event-coordinate histories plus their relation reconstruct the third history.

## Synthetic dynamic extension

The clock rapidity relative to Observer 1 is varied slowly across 720 half traversals:

\[
\eta_1(n)=0.65+0.38\sin(2\pi n/240)+0.14\sin(2\pi n/80+0.7).
\]

Observer 2 remains at a fixed rapidity offset:

\[
\eta_2(n)=\eta_1(n)+0.32.
\]

For each proper half-tick `d tau = L/c`, integrate:

\[
d(ct_i)=L\cosh\eta_i,
\qquad
dx_i=L\sinh\eta_i.
\]

This is an adiabatic/local construction: the relation changes slowly compared with one half bounce. It does not solve the engineering problem of a Born-rigid accelerating mirror pair.

The candidate time-facing object is the ordered relational web

\[
\big(\eta_{C1}(n),\eta_{C2}(n),\eta_{12}\big),
\]

with its paired ARA projections—not one isolated scalar claimed to be Time.

## Frozen controls

1. **Chronology shuffle:** randomly permute Observer 1 rapidity before predicting Observer 2.
2. **Wrong lineage:** set the observer-to-observer rapidity relation to zero.
3. **Orientation loss:** discard the sign of Observer 1 rapidity before applying the relation.
4. **Exact live relation:** retain event order, signed orientation and the fixed `Delta eta`.

Controls are scored by MAE and RMSE of predicted Observer 2 local dilation `gamma_2`. They are diagnostics, not headline gates.

## Interpretation boundary

Passing exact closure confirms that this ARA representation is algebraically faithful to the declared light-clock geometry. It does **not** independently establish that every identity is a sphere, that the dynamic extension is a physical universal time wave, or that an absolute background frame exists. An empirical follow-up requires event-linked records of the same clock from at least three independently specified worldlines or gravitational potentials.

