"""Reconstruct T319's polygon lengths and trace two-step returns.

Read-only. The phase, parity and diameter checks below are Terra's extension.
They do not change the archived experiment or provide physical observations.
"""
import cmath
import json
import math
from pathlib import Path

RESULTS = (Path(__file__).resolve().parents[1] / "analysis" / "phi_cross_scale"
           / "T319_PENTAGON_PHI_PILLAR_GEOMETRY_RESULTS.json")


def paths(n):
    remaining = set(range(n))
    routes = []
    while remaining:
        k = min(remaining)
        route = []
        while k in remaining:
            remaining.remove(k)
            route.append(k)
            k = (k + 2) % n
        assert k == route[0]
        routes.append(route)
    return routes


def main():
    source = json.loads(RESULTS.read_text(encoding="utf-8-sig"))
    controls = {row["n"]: row["two_edge_shortcut"] for row in source["polygon_controls"]}
    assert sorted(controls) == list(range(3, 13))
    print("n | two-edge chord / side | vertex and phase return in laps | opposite | routes (start 0)")
    worst = 0.0
    for n, expected in sorted(controls.items()):
        # Use unit radius. Dividing lengths gives the side-one T319 comparison.
        z = [cmath.exp(2j * math.pi * k / n) for k in range(n)]
        ratio = abs(z[2] - z[0]) / abs(z[1] - z[0])
        worst = max(worst, abs(ratio - expected))
        assert math.isclose(ratio, expected, abs_tol=1e-12, rel_tol=0)
        routes = paths(n)
        assert len(routes) == math.gcd(n, 2)
        assert all(len(x) == n // len(routes) for x in routes)
        phase, location, steps = 0, 0, 0
        while True:
            steps += 1
            phase ^= 1
            location = (location + 1) % n
            if (location, phase) == (0, 0):
                break
        assert steps == 2 * len(routes[0])
        if n % 2:
            opposite = (z[n // 2] + z[n // 2 + 1]) / 2
            assert abs(opposite + math.cos(math.pi/n)) < 1e-12
            description = "edge midpoint"
        else:
            assert abs(z[n // 2] + 1) < 1e-12
            description = "vertex " + ("B" if (n // 2) % 2 else "A")
        if n == 6:
            for path, channel in zip(routes, ("A", "B")):
                expected_angles = source["hexagon"][f"triangle_{channel}_angles_degrees"]
                assert [360 * k/n for k in path] == expected_angles
        print(f"{n:2} | {ratio:.9f} | {steps // n} | {description:13} | {routes}")
    print(f"Max difference from T319 {worst:.3g}")


if __name__ == "__main__":
    main()
