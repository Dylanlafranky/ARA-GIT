# G1 follow-up · Can the turn itself supply Scale?

17 December 2026 · Added after the June results, before requesting July data. Terra's extension of Dylan's inverse question. The June run used the difference of two centre distances to supply height. Here the inverse gets velocity samples and time steps only. This is a second test on the same kinds of fitted trajectories. The June comparison and Earth results stand.

## Choice and prediction

- **Who and where.** Same spacecraft, same planet-centred nonrotating coordinates. Use every downward crossing through a pull of 2.50 m/s² between 1 July 2014 and 3 July 2014 TDB, half-open. Select when the centred estimate first falls below the threshold. Require complete derivative samples and a complete target, retaining the exclusion count.
- **What and when.** From five velocities 10 seconds apart recover acceleration and its rate of change at the middle moment. The selection uses one preceding derivative too. The latest allowed input is 20 seconds after the centre. Predict pull 900 seconds after the centre, with no later heights or velocities. The target derivative starts at +880 seconds. Compare radius with the unused position at the start. No planet name, size, mass or position enters the estimator.
- **Why.** Determine radial distance from the rate the pull direction turns. Then test the rate the pull magnitude falls per radial step. The radial exponent is left free in the inverse.
- **How.** Assume a single stationary centre in this frame and acceleration directed towards it. Let $a$ be acceleration, $j$ its time derivative, $g=|a|$, $n=-a/g$ the outward unit vector. Write $v_r=v\cdot n$ and $v_t=v-v_r n$.

Since the acceleration vector is $-g n$ and $\dot n=v_t/S$, its transverse change is $j_t=-(g/S)v_t$. Thus

$$
C=-\frac{j\cdot v_t}{|v_t|^2},\qquad
S=g/C,\qquad p=\frac{j\cdot n}{v_r C}.
$$

Here $p=-d\log(g)/d\log(S)$ when the magnitude depends only on distance. This uses a moving observer's two directional components of one changing force. It cannot recover a general three-dimensional gravity gradient. Record the part of $j$ unexplained by this model. At zero transverse speed there is no turning ruler, at zero radial speed there is no slope from this pass. Flag either speed below 1 m/s or nonpositive C, with no replacement.

**Fixed comparisons.** Predict motion under $g(r)=g_0(S/r)^p$ with identical estimated initial states and exponents 2, 1 and the inferred $p$. Also compare holding $g$ constant. Integrate with fourth-order Runge–Kutta, 2 s steps, check against 1 s. Score the future acceleration magnitude from five velocity samples. Use the absolute percentage error per leg, median by planet. Report all failures. Check sensitivity by re-estimating at the same centres using every second point for a 20 s derivative spacing, as a retrospective diagnostic.

**Decision.** On each world require median absolute centre-distance error below 2%, median $|p-2|$ below 0.1, and median held pull error below 2% for the inferred exponent and below those for the circumference and constant predictions. Report separately whether fitting $p$ improves on the fixed inverse-square rule. These are screening choices. They do not supply measurement uncertainty. In a central force with supplied clocks, velocities and a model-based trajectory we can recover effective length and strength. This cannot by itself identify a deeper physical origin.
