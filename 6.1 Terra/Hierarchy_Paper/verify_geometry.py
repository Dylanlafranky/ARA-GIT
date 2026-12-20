"""Run with python -B verify_geometry.py. Only the Python 3 standard library is used.

These numerical checks test the geometry under the stated assumptions. They
cannot establish that a physical system follows those assumptions.
"""

from cmath import phase, rect
from math import cos, pi, sin, sqrt


R = 1.0                    # Fixed outer radius and unit of length
INTERVALS = 4096           # Includes 4097 positions counting both endpoints


def check(actual, expected, label, tolerance=1e-12):
    """Check an absolute error, including Euclidean errors of points x + i*y."""
    error = abs(actual - expected)
    if not error <= tolerance:
        raise AssertionError(f"{label}: got {actual}, expected {expected}")
    return error


def share(a, b):
    """First share on a 0 to 2 scale. Two zero inputs have no defined share."""
    if min(a, b) < 0 or a + b == 0:
        raise ValueError("Need nonnegative inputs with positive total")
    return 2 * a / (a + b)


def painted_roll(r, alpha):
    """Use complex numbers for points, with x right and y up.

    H starts at the left wall. Its bearing advances clockwise by alpha.
    No slip makes the centre's arc length equal to the child's spin arc
    length. The child turns anticlockwise by beta in the fixed parent frame.
    """
    beta = (R - r) * alpha / r
    bearing = rect(1, -alpha)
    centre = -(R - r) * bearing
    contact = -R * bearing
    # Rotate both initial paint offsets. Neither path uses the predicted cuts.
    a, b = (centre + offset * rect(1, beta) for offset in (-r, r))
    return contact, a, b


def coordinates(point):
    """Use x,y pairs in the output, rounding only for display."""
    x, y = (round(value, 6) + 0.0 for value in (point.real, point.imag))
    return f"({x:g}, {y:g})"


def check_roll(r):
    """Compare the two fixed sizes with their trigonometric predictions."""
    previous = None
    max_position_error = max_turn_error = 0.0
    for i in range(INTERVALS + 1):
        alpha = 2 * pi * i / INTERVALS
        h, a, b = painted_roll(r, alpha)
        c, s = cos(alpha), sin(alpha)
        errors = [
            check(abs(h), R, "Contact radius"),
            check(abs(a - b), 2 * r, "Paint separation"),
            check((a + b) / 2, (1 - r / R) * h, "Centre from the paint pair"),
        ]
        if r == R / 2:
            errors.extend([
                check(a, -R * c, "Horizontal path"),
                check(b, 1j * R * s, "Vertical path"),
                check(complex(a.real, b.imag), h, "Contact from the two cuts"),
            ])
        elif r == R / 4:
            # Here beta = 3 alpha. Expand cos(3 alpha) and sin(3 alpha).
            errors.extend([
                check(a, R * complex(-c**3, s**3), "Quarter-size A"),
                check(b, R * complex(c**3 - 1.5*c, 1.5*s - s**3), "Quarter-size B"),
            ])
        else:
            raise ValueError("Only the two sizes in the worked examples are checked")
        max_position_error = max(max_position_error, *errors)

        # Recover both positive angles from successive vectors. Each step is
        # shorter than a half turn, so phase() resolves the signed increments.
        if previous is not None:
            prev_h, prev_line = previous
            advance = -phase(h / prev_h)
            spin = phase((b - a) / prev_line)
            turns = share(advance, spin)
            # Dividing by a small step amplifies floating-point roundoff.
            error = check(turns, 2*r/R, "Angular share", tolerance=1e-11)
            max_turn_error = max(max_turn_error, error)
        previous = h, b - a

        if i == INTERVALS // 4:
            check(h, 1j * R, "First quarter sweep H")
            check(a, 0j if r == R / 2 else 1j * R, "First quarter sweep A")
            check(b, 1j * R if r == R / 2 else 0.5j * R, "First quarter sweep B")
            print(f"r/R = {r/R:g}, first quarter sweep: H = {coordinates(h)}, "
                  f"A = {coordinates(a)}, B = {coordinates(b)}")

    print(f"  {INTERVALS + 1} positions, max error {max_position_error:.3g} R")
    print(f"  {INTERVALS} intervals, angular share {2*r/R:g}, "
          f"max error {max_turn_error:.3g}")


def check_coordinates():
    for a, b in [(1, 1), (1, 2), (2, 1), (3, 1), (7, 1)]:
        x = share(a, b)
        check(x + share(b, a), 2, "Complement")
        check(x / (2 - x), a / b, "Ratio recovery")
        check(share(3*a, 3*b), x, "Common scaling")

    for i in range(361):
        theta = i * pi / 180
        x, y = 1 - cos(theta), sin(theta)
        check((x - 1)**2 + y**2, 1, "Shifted unit circle")
        check(y**2, x * (2 - x), "Squared transverse coordinate")

        # T5 uses two equal-length vectors. Their shared and opposed parts
        # are orthogonal, and the squared shares recover the angle's cosine.
        u, v = 1 + 0j, rect(1, theta)
        p, q = (u + v) / 2, (u - v) / 2
        check(p + q, u, "T5 first vector")
        check(p - q, v, "T5 second vector")
        check((p.conjugate() * q).real, 0, "T5 dot product")
        check(share(abs(p)**2, abs(q)**2), 1 + cos(theta), "T5 shared")
        check(share(abs(q)**2, abs(p)**2), 1 - cos(theta), "T5 opposed")
    print("Ratio, unit circle and T5 checks passed.")


def area(vertices):
    """Shoelace area, using the imaginary part of conjugate(a) * b."""
    edges = zip(vertices, vertices[1:] + vertices[:1])
    return abs(sum((a.conjugate() * b).imag for a, b in edges)) / 2


def check_explanations():
    # A passage through the shared pipe occurs in both local ledgers.
    inside = 4
    intake, release = 6 + inside, 2 + inside
    check(share(release, intake), .75, "All local crossings")
    check(share(release-inside, intake-inside), .5, "Outer boundary")
    for span in (0, 1):
        for local in (0, 1, 2):
            x = span + local / 2
            check(2*(x-span), local, "Child position on an equal half")
    check(.5*.5, .25, "Repeated halving")
    # Reconstruct two possible contacts from the same horizontal reading.
    from math import acos
    first = acos(.6)
    for alpha, expected in [(first, 1.8), (2*pi-first, .2)]:
        h, a, b = painted_roll(.5, alpha)
        check(1 + a.real, .4, "Same first reading")
        check(1 + b.imag, expected, "Second reading")
        check(complex(a.real, b.imag), h, "Recovered contact")
    for n, percent in ((6, 13.4), (12, 3.4)):
        check(round(100*(1-cos(pi/n)), 1), percent, "Inscribed polygon gap")
    # Record vertices reached in each phase over two complete laps.
    for n in range(3,7):
        a = {i % n for i in range(0, 2*n, 2)}
        b = {i % n for i in range(1, 2*n, 2)}
        check(len(a), n if n%2 else n//2, "Sites reached by one phase")
        check(len(a & b), n if n%2 else 0, "Shared sites")
    print("Tank, nested spans, two-pass example and same-phase paths passed.")


def check_reader_examples():
    for year, expected in [(((2,2),(2,2)), (0,0)), (((1,3),(3,1)),(1,0))]:
        left, right = -4, 4
        for (l,r),mid in zip(year,expected):
            x=share(r,l)
            left-=l
            right+=r
            check((left+right)/2,mid,"Ring centre")
            check((l+r)*(x-1)/2,(r-l)/2,"One year’s shift")
        check(left,-8,"Left edge")
        check(right,8,"Right edge")
    check(share(1.25,.25),5/3,"Pair cut")
    check(1.25/2,.625,"Participation in the parent")
    check(.25+1.25+.50,2,"Te-ARA total")
    check(1+(1+1/2)/2,1.75,"Right grandchild")
    check((.6+1)/2,.8,"Unequal shares")
    check((1-.6)/2,.2,"Fraction of the parent")
    check((100/20)/(50/10),1,"Two views, same height")
    check((100/20)/(50/20),2,"Two views, different heights")
    # Same two inner masses, different local densities. Density units set
    # 4*pi*G*rho0 = 3 and GM(r) = sum of density times differences in r**3.
    for boundary,core,shell,slope in [(.75,1,9/37,-1),(.25,4.5,.5,.5)]:
        def mass(r):
            return core*min(r,boundary)**3 + shell*max(0,r**3-boundary**3)
        def pull(r):
            return -mass(r)/r**2
        check(mass(1),9/16,"Full mass")
        check(mass(.5),1/8,"Enclosed mass")
        check(pull(.5),-.5,"Pull at half-radius")
        eps=1e-5
        check((pull(.5+eps)-pull(.5-eps))/(2*eps),slope,"Local response",1e-7)
    print("Ring, allocation, size and two-interior examples passed.")


def check_polygons():
    for n in range(3, 7):
        vertex, sign = 0, 1
        for step in range(1, 2*n + 1):
            vertex = (vertex + 1) % n
            sign = -sign
            if (vertex, sign) == (0, 1):
                break
        check(step, n if n % 2 == 0 else 2*n, "First joint return")
        print(f"{n} vertices, first position and phase return at step {step}")

    hexagon = [rect(R, k * pi / 3) for k in range(6)]
    triangle = hexagon[::2]
    check(area(triangle), 3 * sqrt(3) * R**2 / 4, "Triangle area")
    check(area(hexagon), 3 * sqrt(3) * R**2 / 2, "Hexagon area")
    check(area(hexagon) / area(triangle), 2, "Area ratio at equal circumradius")
    print("Regular hexagon / triangle area at equal circumradius = 2")
    # The order and first five locations stay fixed while the last height varies.
    midpoint = (hexagon[1] + hexagon[3]) / 2
    for pct in range(25, 101):
        moved = midpoint + (hexagon[5] - midpoint) * pct / 100
        check(area([hexagon[1], hexagon[3], moved]) / area(triangle),
              pct / 100, "Sixth vertex and second triangle area")
    print("Sixth-point height and area checked at all 76 slider positions.")


if __name__ == "__main__":
    check_roll(R / 2)
    check_roll(R / 4)
    check_coordinates()
    check_polygons()
    check_explanations()
    check_reader_examples()
    print("All geometry checks passed under the specified assumptions.")
