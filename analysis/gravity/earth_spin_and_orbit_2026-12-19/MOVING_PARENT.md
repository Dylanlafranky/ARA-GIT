# What changes when the Sun carries the system?

[Quarter and half follow-up](LANDMARKS.md) · Four timed arcs recovered the direction of the difference in all 26 orbits. Tracking the shared Earth–Moon centre improved the position-based recovery, while the mean gap remained.

**Dylan’s interpretation of the gap.** The 2° reference describes the undistorted relationship in his proposal. He interprets the remaining difference as distortion in the realised system. In the circular calculation the two ends of the inferred boundary together fall 0.003552° per Earth spin short of 2°. Inverting the exact 2° rule gives about 0.661 fewer spins per orbit than observed. These describe the same mismatch in different units. The size of the mismatch is calculable. Attributing it to particular overlapping systems remains a hypothesis. Dylan suggested checking the difference through the 0.5 and 0.25 landmarks.

19 December 2026 · [Spin and orbit](README.md) · [Reproduction](moving_parent.py) · [Computed values](moving_parent.json)

Dylan pointed out that the Sun carries Earth and the Moon on its own orbit about the Milky Way. The fixed wall in the first comparison meant a boundary with zero rotation about the Sun in nonrotating axes. I left the reference frame implicit. This follow-up separates the movement of the centre from the movement of a point around that centre.

## 1. Keep the motion of the larger system

The [July T309 study](../../phi_calibration/T309_GALACTIC_ORBIT_7_5_15_REPORT_2026-07-31.md) looked at the path of Earth seen from outside the Solar System. Here I take its [alternative Galactic velocity](../../phi_calibration/T309_GALACTIC_ORBIT_7_5_15_RESULTS.json#L464) as a local tangent, magnitude 248.931 km/s. That is an input to the calculation. It is held constant over the short record. The [quasar comparison](../galactic_reference_2026-12-17/README.md) concerns the change in our shared velocity as the larger path curves.

For every one of the 9,498 matched daily [Earth](../../phi_calibration/data/t308/earth_sun_vectors.csv) and [Moon](../../phi_calibration/data/t308/moon_earth_vectors.csv) states, carry the Sun at velocity V, Earth at V + u and the Moon at V + u + w. Here u is Earth's velocity relative to the Sun and w the Moon's relative to Earth. Use the same three ecliptic axes throughout.

| Speed in km/s | Minimum | Maximum |
|---|---:|---:|
| Earth with the Galactic motion included | 235.70 | 264.48 |
| Moon with the Galactic motion included | 235.23 | 265.15 |
| Earth relative to Sun | 29.28 | 30.30 |
| Moon relative to Earth | 0.966 | 1.104 |

Recover u and w by subtraction. The largest numerical discrepancy was below 3 × 10⁻¹⁴ km/s. This checks the arithmetic of a common change of velocity. Even if V changes along a curve, the same V at a given instant drops out of the two differences. A difference in Galactic pull between locations, such as a tide, survives subtraction. This check makes no measurement of that tide.

## 2. Allow the enclosing boundary to turn

Use the [earlier no-slip model](../rolling_scale_2026-12-18/README.md#L13), with a circular centre path of radius d = 1 au, Earth radius r = 6,378.1366 km and boundary radius R = d + r. Extend a radius from the Sun through Earth to the outward contact. Positive turns follow Earth's orbit. This idealisation ignores axial tilt, deformation and eccentricity. The boundary is a hypothetical pattern at Earth's distance. No material wall has been observed.

Let Vₜ be the shared velocity along the tangent in the outside frame. The two speeds at contact include this same term.

- Earth's surface moves at Vₜ + dΩ + rω, where Ω is orbital rate and ω is spin rate.
- The boundary moves at Vₜ + RΩᵦ, where Ωᵦ is the boundary's rotation about the Sun.

Equal contact speeds give **d(Ω − Ωᵦ) = −r(ω − Ωᵦ)**. Rolling inside still requires opposite turns as seen from the boundary. If the boundary advances slightly faster than Earth's orbital direction, Earth can spin prograde while drifting backwards relative to it. Pure radial growth contributes no tangential speed in this ideal geometry.

Using the observed spin rate to solve backwards gives a boundary period of **359.656 days**. In one year its direction would turn 1.015572 times while Earth completes one orbit. The predicted direction of spin can therefore change when the boundary turns. The inferred rate comes from the spin we are trying to explain.

| Assumed movement | Tangential speed contributed at the boundary relative to the Sun |
|---|---:|
| Carried together without turning about the Sun | 0 |
| Turns once per Galactic orbit, about 230 million years | At most 0.130 mm/s |
| Turns at the fitted rate | 30.250 km/s |
| Hypothetically extends a 25–36 day solar spin period rigidly to this distance | 302–435 km/s for aligned axes |

The Sun's [Galactic orbit and latitude-dependent spin](https://science.nasa.gov/sun/facts/) have distinct periods. Locking one side of the boundary to the Galactic centre is an extra assumption, as is rigidly extending the Sun's spin. Neither of these specific assumptions gives the required rate. The circular fit describes a Sun-centred pattern moving near the orbital speed of Earth.

## 3. Two checks on the fit

**Change the date.** Use each day's separation and transverse velocity from the ephemeris. Even allowing the wall radius to follow Earth, the fitted constant rate leaves a tangential mismatch between −1.012 and +1.019 km/s. Matching every date would need a variable rate from 0.96539° to 1.03243° per Earth spin in this aligned model.

**Check the proposed 2°.** The fitted boundary advances 0.998224° per Earth spin. Its two opposite ends together travel 1.996448°. This is a different quantity from Earth's measured orbital advance of 0.982918° and the combined 1.965836° for the Sun–Earth diameter. The boundary rate already uses Earth's measured rotation. To reverse the calculation, suppose the two boundary ends together travel exactly 2° in each Earth spin. Then Ωᵦ = ω/360. The no-slip equation gives ω/Ω = 360d/(d − 359r), or 365.596 rotations per orbit, about 0.661 fewer than observed. That interpretation was chosen after the fit. It is a consistency check.

For the Moon's ideal synchronous orbit, ω = Ω. The same equation gives Ωᵦ = Ω, so the Moon would keep the same side facing Earth and stay at one place on that co-rotating boundary. Phase locking can therefore look like continuous contact without rolling along the surface.

**What remains open.** The larger path matters to an outside observer. To account for spin through rolling, an independent observation would need to identify how a solar feature at Earth's distance moves relative to the Sun, including any drift with date. Matching Earth by solving for that motion does not identify such a feature.

Run `python -B moving_parent.py` from this directory to recompute using the same standard-library setup as [the first check](README.md#reproduce). Use `--write` to refresh the JSON.
