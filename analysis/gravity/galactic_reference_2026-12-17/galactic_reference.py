"""Replay two published summaries. Standard library. No Gaia catalogue fit."""
from math import cos, hypot, isclose, pi, sin, sqrt

KPC_M = 1_000 * 648_000 / pi * 149_597_870_700
RAD_S_TO_UAS_YR = (648_000 / pi * 1e6) * (365.25 * 86400)
C_LIGHT = 299_792_458


def galactic_cut(r_kpc, v_km_s, sigma_r, sigma_v, rho):
    """Approximate local radial field from the circular speed at the Sun's radius."""
    radius, speed = r_kpc * KPC_M, v_km_s * 1000
    connection = (speed / radius)**2
    acceleration = connection * radius
    # First-order covariance propagation for ln(a) = 2 ln(v) - ln(r).
    dv, dr = sigma_v/v_km_s, sigma_r/r_kpc
    rel = sqrt(4*dv**2 + dr**2 - 4*rho*dv*dr)
    peak = acceleration / C_LIGHT * RAD_S_TO_UAS_YR
    return connection, acceleration, acceleration*rel, peak, peak*rel


def profile(x):
    if not 0 <= x <= 2:
        raise ValueError("Diameter coordinate outside [0, 2]")
    return sqrt(x * (2-x))


def main():
    # Reid et al. 2019, Table 3, fit A5. No quasar drift enters the calculation.
    strength, a, da, predicted, uncertainty = galactic_cut(8.15, 236, 0.15, 7, 0.45)
    print(f'Connection proxy (s^-2) {strength:.7g}')
    print(f'Inward acceleration (m/s^2) {a:.7g} +/- {da:.4g}')
    print(f'Galactic X drift coefficient (microarcsec/year) {predicted:.6f} +/- {uncertainty:.6f}')
    # Test the spherical projection separately from the amplitude comparison.
    for i in range(1801):
        angle = i*pi/1800
        x = 1-cos(angle)
        assert isclose(profile(x), abs(sin(angle)), abs_tol=1e-12)
        assert isclose(hypot(x-1, profile(x)), 1, abs_tol=1e-14)
    for x in (0, 0.25, 0.5, 1, 1.5, 1.75, 2):
        print(f'x={x:4.2f}  fraction={profile(x):.6f}  drift={predicted*profile(x):.6f}')
    # Gaia EDR3, Table 2, Galactic X component, distinct from total magnitude.
    observed, error = 5.04, 0.35
    print(f'Gaia X (microarcsec/year) {observed:.2f} +/- {error:.2f}')
    print(f'Gaia minus model {observed-predicted:+.6f}')


if __name__ == '__main__':
    main()
