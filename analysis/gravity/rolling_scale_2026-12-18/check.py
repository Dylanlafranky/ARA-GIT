"""A growing sphere rolling inside a stationary shell. Standard library only.

Signs: wall bearing advances clockwise from the left, spin runs anticlockwise.
The outer radius is one metre. Forces are reported per unit mass.
"""
from math import cos, degrees, hypot, isclose, pi, sin

R, r0, r1 = 1.0, 0.25, 0.5
T, w0 = 4.0, pi/2
v0 = w0*r0


def size(t):
    u = t/T
    b = r1-r0
    return (r0+b*u**3*(10-15*u+6*u*u), 30*b*u*u*(1-u)**2/T,
            60*b*u*(1-u)*(1-2*u)/T**2)


def predicted_speed(r, k):
    # First integral for a mass-conserving sphere with no external drive.
    return v0*((R-r0)/(R-r)*(r0/r)**k)**(1/(1+k))


def state(r, a, b):
    # Centre, current wall contact, and original material mark.
    centre = (-(R-r)*cos(a), (R-r)*sin(a))
    wall = (-R*cos(a), R*sin(a))
    mark = (centre[0]-r*cos(b), centre[1]-r*sin(b))
    return centre, wall, mark


def derivatives(t, y, k):
    # Solve force, torque and differentiated rolling constraint for both
    # angular accelerations. The integrated system never uses predicted_speed.
    A, w, _, _ = y
    r, dr, _ = size(t)
    a = R-r
    dA = dr*((2+k)*A-k*w)/((1+k)*a)
    dw = (a*dA-dr*(A+w))/r
    return dA, dw, A, w


def advance(t, y, h, k):
    def move(slope, dt):
        return tuple(x+dx*dt for x, dx in zip(y, slope))
    p = derivatives(t, y, k)
    q = derivatives(t+h/2, move(p, h/2), k)
    s = derivatives(t+h/2, move(q, h/2), k)
    z = derivatives(t+h, move(s, h), k)
    return move([(a+2*b+2*c+d)/6 for a,b,c,d in zip(p,q,s,z)], h)


def test_growth(k, n=4096):
    h = T/n
    y = (v0/(R-r0), w0, 0., 0.)
    worst, min_normal, friction = 0., float("inf"), 0.
    for i in range(n+1):
        t = i*h
        r, dr, ddr = size(t)
        a = R-r
        A, w, alpha, beta = y
        v = a*A
        dA, dw = derivatives(t, y, k)[:2]
        f = a*dA-2*dr*A
        normal = a*A*A+ddr
        assert normal > 0
        assert abs(k*(r*r*dw+2*r*dr*w)+r*f)<1e-11
        assert abs(v-r*w)<1e-11
        min_normal = min(normal, min_normal)
        friction = max(friction, abs(f)/normal)
        worst = max(worst,abs(v-predicted_speed(r, k)))
        if i<n:
            y = advance(t,y,h,k)
    assert worst < 1e-11
    print(f"k={k:.6f}, max speed discrepancy {worst:.3g} m/s")
    print(f"end v={v:.6f} m/s ({v/v0:.6f} x), wall rate={degrees(A):.5f} deg/s, "
          f"wall arc={degrees(alpha):.5f} deg, spin total={degrees(beta):.5f} deg")
    print(f"min normal per kg {min_normal:.6f} N/kg, max friction/normal {friction:.6f}")
    return alpha, beta


def main():
    for r, expected in ((r0, 30), (r1, 90)):
        A = r*w0/(R-r)
        assert isclose(degrees(A), expected)
        for i in range(1441):
            t = T*i/1440
            centre, wall, mark = state(r, A*t, w0*t)
            assert isclose(hypot(*centre),R-r)
            assert isclose(hypot(wall[0]-centre[0],wall[1]-centre[1]),r)
            if r == r1:
                assert abs(mark[1])<1e-12 and abs(mark[0]+R*cos(A*t))<1e-12
    print("Both fixed-size contacts and the half-radius diameter verified.")
    for k in (2/5, 2/3):
        alpha, beta = test_growth(k)
        # Compare with the midpoint integration used in the visual.
        dt=T/2400
        a = b = driven = 0.
        for i in range(2400):
            r = size((i+.5)*dt)[0]
            v = predicted_speed(r,k)
            a += dt*v/(R-r)
            b += dt*v/r
            driven += dt*w0*r/(R-r)
        assert max(abs(alpha-a),abs(beta-b)) < 1e-9
    print(f"Growth with maintained spin, wall arc={degrees(driven):.5f} deg")
    # Isotropic expansion from rest carries the centre inwards without roll.
    assert all(derivatives(T*i/100,(0.,0.,0.,0.),2/5)==(0.,0.,0.,0.) for i in range(101))


if __name__ == "__main__":
    main()
