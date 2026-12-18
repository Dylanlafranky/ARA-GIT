# Additional checks after the first pulsar comparison

17 December 2026 · [First choices](PLAN.md)

The 26 binary scores were visible before adding these checks. An initial calculation already suggested that omitting one binary often leaves the disc result intact. I will retain every combination of one or two omissions in a count, trace a large miss at B1913+16, check how the sign depends on distance and recalculate each field by direct vector subtraction. None changes the original selection or model.

## Changing the parent from the Milky Way to the Sun

The same geometry gives two different predictions for the sign of the differential pull. With a central field whose magnitude falls as the inverse p-th power of distance, let $q=d/S$, $u=1-x$ and $D^2=1+q^2-2qu$. The dimensionless response is

$$
L_p=\frac{1}{q}\left[\frac{u-q}{D^{p+1}}-u\right],\qquad
L_p\longrightarrow (p+1)u^2-1\text{ as }q\to 0.
$$

Here acceleration along the separation is measured in units of $Cd$. At the same local $C$ and $S$, a flat circular speed ($p=1$) and a point mass ($p=2$) disagree between 45° and 54.74° and in the reflected interval for short separations. Compare exact signs for the real separations.

Before scoring this extension I choose the two existing Earth–Moon runs (2016 and 2025). Set the Sun as centre, Earth as the shared endpoint and Moon as partner. Use the earlier mass parameters, archived six-hour geocentric positions and a centred five-point derivative of the Moon's velocity. Remove the direct relative Earth–Moon acceleration. Project the remainder along Earth to Moon. Include all available interior times, count signs where the models disagree, and measure median absolute error in units of $Cd$. Compare a seven-point derivative for sensitivity. The ephemeris already models gravity. This is a check of the mathematical translation and the choice of field, with no independent discovery claim.
