"""A worked comparison, not a fit to Cassini tracking data. See README.md."""
from math import acosh, isclose, log, sqrt

C = 299792458.0                    # m/s, JPL
GM = 1.32712440041279419e20        # m^3/s^2, JPL DE440 Sun
AU = 149597870700.0                # m
R = 6.957e8                       # m, IAU nominal solar radius
T = GM / C**3 * 1e6               # microseconds
ENDPOINTS = (AU, 8.43 * AU)        # illustration, held fixed
PASSES = (8, 4, 2)                 # nearest approach in solar radii


def bounded(step):
    return 2 * step / (1 + step)


def log_increment(before, after, gamma):
    x = bounded(after / before)
    return 4 * (1 + gamma) * T * log((2 - x) / x)


def finite_delay(b, gamma):
    # First order in GM. Integrate 1/r along the flat ray to finite endpoints.
    return 2 * (1 + gamma) * T * sum(acosh(r / (b * R)) for r in ENDPOINTS)


def quadrature(b, gamma, n=16384):
    # Independent numerical integral of the same first-order profile.
    def side(r):
        stop = sqrt((r / (b * R))**2 - 1)
        # Use a nonuniform grid in distance with more points near the Sun.
        def integrand(u):
            return 2 * stop * u / sqrt(1 + (stop * u**2)**2)
        total = integrand(0) + integrand(1)
        total += sum((4 if k % 2 else 2) * integrand(k/n) for k in range(1, n))
        return total / (3*n)
    return 2 * (1 + gamma) * T * sum(side(r) for r in ENDPOINTS)


def check():
    for gamma in (-1, 0, 1):
        first = log_increment(8, 4, gamma)
        second = log_increment(4, 2, gamma)
        total = log_increment(8, 2, gamma)
        assert isclose(first, second) and isclose(first + second, total)
        assert isclose(total, -log_increment(2, 8, gamma), abs_tol=1e-12)
        assert isclose(first, 4 * (1 + gamma) * T * log(2))
        assert log_increment(8, 8, gamma) == 0
        assert isclose(log_increment(18, 6, gamma), log_increment(6, 2, gamma))
        print(f"gamma {gamma:+d}   leading steps {first:.6f}, {second:.6f} us   total {total:.6f} us")
        delays = [finite_delay(b, gamma) for b in PASSES]
        for b, value in zip(PASSES, delays):
            assert isclose(value, quadrature(b, gamma), abs_tol=1e-8, rel_tol=0)
        print(f"           finite steps  {delays[1]-delays[0]:.6f}, "
              f"{delays[2]-delays[1]:.6f} us")
    assert finite_delay(2, -1) == 0
    assert isclose(finite_delay(2, 1), 2 * finite_delay(2, 0))
    print("Ray bending beyond leading order, plasma and moving endpoints are not modeled.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks execute.")
    check()
