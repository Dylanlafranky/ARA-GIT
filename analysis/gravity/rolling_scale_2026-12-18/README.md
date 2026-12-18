# When a growing sphere carries the contact forward

18 December 2026 · Dylan's proposal, Terra's mechanical example · [Research notebook](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md>) · [Reproduce the calculation](check.py)

Dylan proposed that a sphere growing relative to a larger sphere around it could carry the contact forward. He wondered whether more surface touching caused the advance. This question brings together his [rolling tyre](<../../../6.1 Terra/ARA_TERRA_WORKING_UNDERSTANDING.md#rolling-contact-and-movement-through-time>), the [earlier gear analogy](<F:/SystemFormulaFolder/framework_memory/framework_gear_train_metaphor.md>) and his [relative size and turning example](<../../../6.1 Terra/ARA_CONNECTION_SCALE_AND_SPACETIME_2026-12-16.md#when-size-cancels>).

**The contact can advance faster even while the sphere's centre travels more slowly.** To see how, mark the spot on the smaller sphere that touches the wall at the start. Follow three things separately.

- The centre moves on a circle of radius $R-r$ while the size is fixed. Growth also carries the centre inward.
- The contact is the place on the large wall where the two surfaces meet now. Successive pieces of both surfaces occupy that role.
- The paint stays with the same material. Its path can leave the wall and cross the interior.

## Same spin, different sizes

Choose a fixed outer sphere of radius $R=1$ m and a great-circle plane. Keep the inner sphere tangent and rolling without slip. Exclude any additional spin about the contact normal. Ignore gravity, rolling resistance and deformation at the contact. The parent frame sees clockwise travel around the wall at rate $\Omega$ and anticlockwise spin about the child's own centre at rate $\omega$. Both rates denote positive magnitudes. We measure forward speed $v$ along the tangent, separate from any inward growth motion.

The surface particle touching the wall has zero instantaneous velocity relative to it under [rolling without slipping](https://openstax.org/books/university-physics-volume-1/pages/11-1-rolling-motion). At the contact, radial expansion at $\dot r$ cancels inward centre motion at $\dot r$. The tangential velocities must also cancel.

$$
v=(R-r)\Omega=r\omega,\qquad
\Omega=\frac{r}{R-r}\,\omega .
$$

For the same spin of 90° per second, a quarter-radius child sweeps 30° per second around the parent. A half-radius child sweeps 90° per second. Its centre moves twice as fast along a circular path with two thirds the radius, so the contact direction turns three times as fast. This comparison holds each size fixed for the whole roll.

If we keep the forward speed fixed instead, the contact rate goes from 30° to 45° per second. If we keep the bearing fixed and enlarge the child with radial support, contact stays at the same location. There is no preferred forward direction in symmetric growth at rest. The ideal spheres touch at one point throughout. Real materials can flatten into a [load-dependent patch](https://ocw.mit.edu/courses/2-002-mechanics-and-materials-ii-spring-2004/ada113f8904250a71dee71f0fdd8c20b_lab_1.pdf#page=8). Measuring that patch or any shift in its pressure centre calls for a material model.

**Which turn?** The contact direction sweeps past material on the child at rate $\Omega+\omega$. The portion of that relative phase seen as advance around the parent is $\Omega/(\Omega+\omega)=r/R$. For fixed size, when the original mark next touches the wall, contact has advanced a quarter of a lap at $r/R=1/4$ or half a lap at $r/R=1/2$. The common clock in the earlier comparison measured the child's spin against the room. A return of the mark to the wall measures another interval.

## A line made by two circles

Start at the left pole. Let $\alpha$ be the accumulated clockwise wall angle and $\beta$ the accumulated opposite spin, both measured from the starting configuration. With the parent centre as origin, the marked point is

$$
(X,Y)=\left(-(R-r)\cos\alpha-r\cos\beta,\ (R-r)\sin\alpha-r\sin\beta\right).
$$

At a fixed half radius, $\alpha=\beta$. The two vertical motions cancel and the horizontal motions add. The mark follows $X=-R\cos\alpha,\ Y=0$. This is the [Tusi couple](https://mathworld.wolfram.com/Hypocycloid.html). The actual mark moves along the diameter. No sideways motion is hidden by projecting onto a line.

On Dylan's ruler from the left, $x=1+X/R=1-\cos\alpha$. The mark runs **0 → 1 → 2 → 1 → 0**. At the first quarter-turn, the wall contact is at the top. The mark is at the opposite end of the child's diameter, exactly at the [parent's ridge](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L205). With constant spin it also has its greatest speed there. At each endpoint it is momentarily at rest.

For any size, the child's surface point diametrically opposite contact is a signed distance $R-2r$ from the parent centre along the contact direction. It reaches that centre at exactly half size. **Reaching half size during growth does not force the original paint onto that point.** The accumulated angles must also put the paint opposite contact. The position of contact remembers the roll history.

## One child growing during a roll

I chose a smooth four-second expansion from $r_0=0.25$ to $r_1=0.50$ m with fixed mass. Write $u=t/4$ in seconds and set $r=r_0+(r_1-r_0)(10u^3-15u^4+6u^5)$. The initial forward speed is 0.39270 m/s and the contact starts at 30°/s. A mechanism supplies the expansion. In the maintained-spin case a drive imposes the original spin throughout. In the other two cases the only external forces are the normal reaction and static friction of the wall. Expansion preserves a uniform volume or a thin uniform shell, with no extra internal spin.

| Conditions during growth | Final forward speed | Final contact rate | Total wall angle |
|---|---:|---:|---:|
| Spin held at 90°/s | 0.78540 m/s | 90.00°/s | 229.50° |
| Uniform ball, no spin drive | 0.43036 m/s | 49.32°/s | 153.11° |
| Thin shell, no spin drive | 0.37958 m/s | 43.50°/s | 142.42° |

By comparison the unchanged quarter-radius ball covers 120° in four seconds. Both undriven examples have the same final size and contact geometry. The uniform ball ends 9.6% faster than it started. The shell ends 3.3% slower. Intermediate speeds can turn. Mechanical energy can change through the prescribed expansion. These are model predictions only.

### Force and torque check

Let $a=R-r$ and $I=kmr^2$ with [inertia coefficients](https://ameyertholen.physics.ucsd.edu/phys2a/Lect14.pdf#page=9) $k=2/5$ for the uniform ball and $k=2/3$ for the shell. Isotropic radial material motion carries no angular momentum about the centre. With $F$ the forward static friction, use the [rate of change of angular momentum](https://live.ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/mit8_01scs22_chapter19.pdf#page=2) including the changing inertia. Positive forward friction opposes the spin.

$$
F=m(\dot v-\dot r\,v/a),\qquad
\frac{d}{dt}(kmr^2\omega)=-rF .
$$

Substitute $\omega=v/r$ and eliminate $F$ for the undriven examples. For $v>0$,

$$
(1+k)\frac{\dot v}{v}=\dot r\left(\frac{1}{R-r}-\frac{k}{r}\right),\qquad
\frac{v}{v_0}=\left[\frac{R-r_0}{R-r}\left(\frac{r_0}{r}\right)^k\right]^{1/(1+k)} .
$$

Forward speed decreases during positive growth below $r/R=k/(1+k)$ and increases above it. The contact's angular rate starts increasing earlier, above $k/[2(1+k)]$. This is why both contact rates rise throughout the chosen growth interval, while the forward speeds first fall and then rise at different points.

Run **python -B check.py** with Python 3.10 or later. The script integrates the angular equations separately from the closed-form speed, checks no slip and positive normal reaction $N/m=v^2/a+\ddot r$ on 4,097 time slices, and checks the half-size diameter at 1,441 positions. The maximum speed difference was below $3\times10^{-15}$ m/s. Peak $|F|/N$ was 0.2254 or less for the ball and 0.3452 or less for the shell. Sufficient static friction is an assumption. Agreement of the calculations verifies the model implementation. These imposed contact constraints have yet to be established for any gravitational system.
