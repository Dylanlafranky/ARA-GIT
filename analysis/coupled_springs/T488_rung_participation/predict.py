"""No solver or energy inputs. Predictions come only from marker readings.
The known-wire comparator also receives diameter factors.
"""
METHODS = ("equal", "markers", "equal_k", "two_pulls", "known_wire")


def increments(z):
    d = [b-a for a, b in zip(z, z[1:])]
    if len(d) != 4 or min(d) <= 0:
        raise ValueError(f"Nonpositive or missing extension: {d}")
    return d


def nested(weights):
    """Return shares for the parent, each child cut, and first two centres."""
    total = sum(weights)
    halves = sum(weights[:2]), sum(weights[2:])
    part = [h/total for h in halves]
    local = [w/halves[i//2] for i, w in enumerate(weights)]
    shares = [part[i//2]*v for i, v in enumerate(local)]
    assert max(abs(f - w/total) for f, w in zip(shares, weights)) < 1e-14
    # C spans [0, 2c]. G is the midpoint of the second interval in C.
    c = part[0]
    g = (2*shares[0] + 2*c)/2
    assert abs((g-c) - shares[0]) < 1e-14 and abs(2*c-g-shares[1]) < 1e-14
    return dict(c=c, g=g, **{f"half{i+1}": f for i, f in enumerate(part)},
                **{f"local{i+1}": f for i, f in enumerate(local)},
                **{f"q{i+1}": f for i, f in enumerate(shares)})


def forecast(z, reference_z, sizes):
    def rounded(values, step):
        return [round(v/step)*step if step else v for v in values]

    for step in (0, .1, 1):
        d = increments(rounded(z, step))
        b = increments(rounded(reference_z, step))
        weights = {"markers": d, "two_pulls": [e*e/r for e, r in zip(d, b)]}
        if not step:
            weights.update(equal=[1]*4, equal_k=[e*e for e in d],
                           known_wire=[s**4*e*e for e, s in zip(d, sizes)])
        for name, values in weights.items():
            yield dict(method=name, rounding_um=step, **nested(values))
