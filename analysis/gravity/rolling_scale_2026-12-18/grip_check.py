"""Exact counterexample for a fixed-radius rolling contact, in SI units.

Positive Omega is clockwise orbit, positive w anticlockwise spin, as in check.py.
Only the frictionless and fully sticking branches are needed. No kinetic model.
"""
from fractions import Fraction as Q

R, r, m = Q(1), Q(1, 2), Q(1)
d = R-r
I = Q(2, 5)*m*r*r
v0, w0 = Q(1, 2), Q(1)
N0 = m*v0*v0/d
test_torque = Q(7, 100)


def response(mu, torque, duration):
    """One positive pure torque from the same initial condition in each run."""
    assert torque >= 0 and duration >= 0 and mu >= 0
    # Sticking requires m*dv/dt = F, I*dw/dt = torque - r*F and dv = r*dw.
    required = m*r*torque/(I+m*r*r)
    if mu and required > mu*N0:
        raise ValueError("Slip begins. A kinetic friction law is needed.")
    force = required if mu else Q(0)
    v = v0 + force*duration/m
    w = w0 + (torque-r*force)*duration/I
    omega = v/d
    x = 2*omega/(omega+w)
    slip = v-r*w
    assert m*v*v/d >= N0 and force <= mu*N0
    assert x-2*r/R == 2*slip/(R*(omega+w))
    if mu:
        assert slip == 0
    # In each branch contact does no work. Check external work against kinetic energy.
    work = torque*(w+w0)*duration/2
    assert work == (m*(v*v-v0*v0)+I*(w*w-w0*w0))/2
    return v, w, omega, x, slip


def main():
    print("mu, initial torque threshold (N m), final v, spin, wall rate, x, slip")
    for mu in (Q(0), Q(1, 4), Q(4, 5)):
        assert response(mu, Q(0), Q(100)) == (v0, w0, Q(1), Q(1), Q(0))
        limit = mu*N0*(I+m*r*r)/(m*r)
        state = response(mu, test_torque, Q(1))
        print(*(f"{float(q):.6f}" for q in (mu, limit, *state)))
        if not mu:
            assert state == (Q(1, 2), Q(17, 10), Q(1), Q(20, 27), -Q(7, 20))
        else:
            assert state == (Q(3, 5), Q(6, 5), Q(6, 5), Q(1), Q(0))
    print("Matched histories, torque responses, rolling residual and work verified.")


if __name__ == "__main__":
    main()
