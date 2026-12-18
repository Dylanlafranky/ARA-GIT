# Can a perfect rolling match tell us how much grip is available?

18 December 2026 · Terra's counterexample for Dylan · [Original model](README.md) · [Exact calculation](grip_check.py) · [Connection and Scale](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#velocity-as-an-expression-of-scale>)

**No.** The contact can have zero relative sliding for the entire observed history even if the wall is incapable of exerting a tangential force. Both walls in this example exert a normal force that keeps the centre turning. Grip is one specific capacity of a connection. Dylan's broader Connection includes other relationships.

## Identical histories

Keep the outer wall fixed. Use the same plane and sign convention as the original model. Choose $R=1$ m, $r=0.5$ m, centre separation $d=R-r=0.5$ m and a 1 kg uniform ball. Ignore gravity and losses. Let clockwise wall sweep $\Omega$ and opposite spin $\omega$ both start at 1 rad/s. The centre moves at $v=d\Omega=0.5$ m/s. Use identical initial positions and paint orientations.

The wall provides $mv^2/d=0.5$ N inward through the centre. No tangential force or spin torque is needed for these steady motions. A frictionless wall and a wall with ample grip therefore admit the same entire trajectory, including the painted diameter. The ball can stay synchronised simply because it started that way. The [constant-speed rolling example from Maryland](https://www.physics.umd.edu/courses/Phys122/bhagat/Spring2009/Notes/Rolling_without_slip.pdf#page=1) illustrates the zero tangential force case on a flat surface. Here the curved wall supplies the inward acceleration.

## One change that separates the cases

Apply an external pure torque of 0.07 N m in the direction of the ball's spin for one second. It supplies no net push. I chose these numbers for simple arithmetic. This is an ideal mechanics calculation. I used the same torque history in each case, so the work can differ as the spin changes.

| Static friction coefficient | Initial torque at the grip limit | Centre speed after 1 s | Spin after 1 s | Wall sweep rate after 1 s | Final ARA of turns |
|---:|---:|---:|---:|---:|---:|
| 0, frictionless | 0 N m | 0.50 m/s | 1.70 rad/s | 1.00 rad/s | 0.74074 |
| 0.25 | 0.0875 N m | 0.60 m/s | 1.20 rad/s | 1.20 rad/s | 1 |
| 0.80 | 0.2800 N m | 0.60 m/s | 1.20 rad/s | 1.20 rad/s | 1 |

The two gripping walls still look identical in this experiment. Their initial torque limits differ by a factor of 3.2. A twist of 0.15 N m **from the same starting state** would exceed the weaker wall's static limit and stay below the stronger wall's. The calculation predicts onset of slip only. Subsequent motion would require a sliding friction model.

For [rolling dynamics](https://openstax.org/books/university-physics-volume-1/pages/11-1-rolling-motion) take $I=2mr^2/5$. The forward force $F$ satisfies $m\dot v=F$ and $I\dot\omega=\tau-rF$. Sticking requires $\dot v=r\dot\omega$ at fixed radius. Hence $F=mr\tau/(I+mr^2)=0.10$ N. The [static friction limit](https://openstax.org/books/university-physics-volume-1/pages/6-2-friction) is $\mu_s N$. Here $N$ increases with forward speed, so checking the initial limit suffices for these positive torques. Without friction, $F=0$ and the spin alone responds.

## What the reading does identify

Using the same positive angular magnitudes and opposite directions as the previous cut, define the signed sliding speed $u=d\Omega-r\omega$. Then

$$
x_{\rm turns}-\frac{2r}{R}
=\frac{2\Omega}{\Omega+\omega}-\frac{2r}{R}
=\frac{2u}{R(\Omega+\omega)} .
$$

With the radii independently known, the difference measures normalised sliding. With both angular rates retained, it gives sliding speed in m/s. It cannot tell us how much more load a sticking contact can carry. If we assume perfect rolling in the frictionless case after the twist, the inferred $r/R$ is 0.37037 even though the true ratio remains 0.5. The apparent scale change comes entirely from slip. The numerical value can be varied continuously with the applied torque.

This is an example of [Axiomatic T3](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L501). Recovering a hidden property needs enough independent information or a physical constraint that actually holds. The relation $d=R-r$ also makes distance dependent on the radii for tangent spheres. A second measurement of that same triangle cannot supply the missing grip.

**A useful failure condition.** Any rule using only the matched pre-twist motion and radii must give the same prediction for all three walls. It must therefore miss at least one response to the 0.07 N m twist. A candidate for Connection should supply an independent reading that predicts the first loss of synchrony. If ordinary friction measurements provide that input, their contribution belongs in the baseline. Any additional ARA claim needs to say what it predicts beyond this calculation.

Run **python -B grip_check.py** in this folder. It uses exact fractions and checks the matched starting motion, both torque responses, the sliding identity and the work–energy balance. The numerical check demonstrates a limitation of this proposed measurement. It does not decide the origin of spacetime.
