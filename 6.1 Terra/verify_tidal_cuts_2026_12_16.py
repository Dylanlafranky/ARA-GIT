"""Worked example only. Unit radius, 4*pi*G*rho_reference/3 = 1.
The two density profiles were chosen to make the usual scalar readings match.
"""
from fractions import Fraction as Q
from math import sqrt

# Transition radius, inner density, outer density. Outside r=1 the density is zero.
PROFILES = {"A": (Q(3,4), 1, Q(9,37)), "B": (Q(1,4), Q(9,2), Q(1,2))}


def mass(r, profile):
    b, inner, outer = profile
    return inner*min(b,r)**3 + outer*max(0,min(r,1)**3-b**3)


def field(x, y, profile):
    r = sqrt(x*x+y*y)
    k = float(mass(r,profile))/r**3
    return -k*x, -k*y


def cuts(r, profile, h=1e-5):
    # Nearby test particles initially comoving. Difference the same vector field
    # in orthogonal directions, without putting in either expected tidal sign.
    radial = (field(r+h,0,profile)[0]-field(r-h,0,profile)[0])/(2*h)
    lateral = (field(r,h,profile)[1]-field(r,-h,profile)[1])/(2*h)
    return radial, lateral


def main():
    for name,profile in PROFILES.items():
        assert mass(Q(1),profile) == Q(9,16)
        assert mass(Q(1,2),profile) == Q(1,8)
        for r in (.5,1.25):
            gr = field(r,0,profile)[0]
            radial,lateral = cuts(r,profile)
            local = (1 if name=="A" else .5) if r==.5 else 0
            mean = 1 if r==.5 else .5625/r**3
            assert abs(gr+mean*r)<1e-12
            assert abs(lateral+mean)<1e-7
            assert abs(radial-2*mean+3*local)<1e-7
            assert abs(-(radial+2*lateral)/3-local)<1.e-7
            print(f"{name}  r={r:.2f}  g={gr:.6f}  radial={radial:+.6f}  "
                  f"lateral={lateral:+.6f}  mean={-lateral:.6f}  "
                  f"local={-(radial+2*lateral)/3:.6f}")


if __name__ == "__main__":
    main()
