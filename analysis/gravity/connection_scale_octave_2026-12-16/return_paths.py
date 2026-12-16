"""A crossing, a delivery and a reply in the T487 cosmology.

Run with Python 3.9+ and no packages. Reads the original data without writing.
All receivers in this extension are comoving. The two radii in check.py
that track c/H and 2c/H are a separate comparison.
"""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
T487 = HERE.parents[1] / "dark_sector" / "T487_nested_cuts" / "results"


def row(filename, label, name):
    with (T487 / filename).open(encoding="utf-8-sig", newline="") as stream:
        item, = [r for r in csv.DictReader(stream) if r[label] == name]
    return item


def same(a, b, tol=2e-10):
    if not math.isclose(a, b, rel_tol=tol, abs_tol=tol):
        raise AssertionError((a, b))


def integral(f, left, right, n=1024):
    """Composite Simpson integration."""
    if n < 2 or n % 2:
        raise ValueError("Use a positive, even number of panels.")
    step = (right - left) / n
    return step / 3 * math.fsum(
        f(left + i * step) * (1 if i in (0, n) else 2 + 2 * (i % 2))
        for i in range(n + 1)
    )


def light_distance(u):
    """Distance from launch with u = a_launch / a in [0,1]."""
    return integral(lambda v: math.sqrt(3 / (1 + 2*v**3)), u, 1)


def arrival(distance):
    """Expansion b and elapsed H_launch * proper time on a comoving clock."""
    if distance < 0:
        raise ValueError("Distance cannot be negative.")
    if distance >= light_distance(0):
        return None
    lo, hi = 0., 1.
    for _ in range(58):
        mid = (lo + hi) / 2
        if light_distance(mid) > distance:
            lo = mid
        else:
            hi = mid
    b = 2 / (lo + hi)
    elapsed = 2 / math.sqrt(3) * (
        math.asinh(b**1.5 / math.sqrt(2)) - math.asinh(1 / math.sqrt(2))
    )
    return b, elapsed


def integrate_proper_time(matter, a_start, elapsed, n=1024):
    """Evolve a and a light path in cosmic time from the stored budget.

    h = H / H0. Time here uses 1/H_launch. Distance units are the launch
    Hubble radius carried with the comoving grid. This RK4 calculation
    does not use the closed time formula or dJ/du used for the first route.
    """
    h = lambda a: math.sqrt(matter/a**3 + 1 - matter)
    step = elapsed/n
    h_start = h(a_start)
    a, dist = a_start, 0.

    def increment(value):
        return step * value * h(value)/h_start, step * a_start/value

    for _ in range(n):
        u1, v1 = increment(a)
        u2, v2 = increment(a + u1/2)
        u3, v3 = increment(a + u2/2)
        u4, v4 = increment(a + u3)
        a += (u1 + 2*u2 + 2*u3 + u4)/6
        dist += (v1 + 2*v2 + 2*v3 + v4)/6
    return a/a_start, dist


def main():
    saved = json.loads((HERE / "paths.json").read_text(encoding="utf-8"))
    budget = row("budgets.csv", "case", "fixed_BL8")
    event = row("handovers.csv", "event", "acceleration")
    m = float(budget["normalized_M"])
    start = (m/(2*(1-m)))**(1/3)
    same(start, float(event["a"]))
    same(start, saved["a_launch"])
    same(float(event["q"]), 0)
    reach = light_distance(0)
    same(reach, saved["total_comoving_reach"])
    # Pointwise integrand is > 1 on [0,1) and strictly < sqrt(3) on (0,1].
    if not 1 < reach < math.sqrt(3) < 2:
        raise AssertionError("Unexpected light reach.")
    print(f"Launch a = {start:.10f}. Light reach = {reach:.10f}.")
    print(f"One-way gap < {reach:.10f}. Echo gap < {reach/2:.10f}.")
    moments = []
    for distance in (.5, 1.):
        b, elapsed = arrival(distance)
        for n in (256, 1024):
            b_check, j_check = integrate_proper_time(m, start, elapsed, n)
            same(b_check, b)
            same(j_check, distance)
        moments.append((b, elapsed))
        print(f"J = {distance:.1f}, a/a_start = {b:.10f}, "
              f"elapsed H_start*t = {elapsed:.10f}")
    same(moments[0][0], saved["a_meet_over_a_launch"])
    if arrival(2.) is not None or arrival(reach) is not None:
        raise AssertionError("An asymptotic endpoint is not a finite arrival.")
    print(f"After delivery, remaining light travel < {reach-1:.10f}.")
    print(f"Midpoint echo: radar distance / initial Hubble radius = "
          f"{moments[1][1]/2:.10f}.")
    print(f"Midpoint event: simultaneous FLRW distance in those units = "
          f"{moments[0][0]/2:.10f}.")
    print("A reply from the other endpoint cannot arrive in this model.")


if __name__ == "__main__":
    main()
