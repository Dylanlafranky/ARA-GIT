"""GW170817 retrospective geometry check. Standard library, no raw strain input.

See README.md for the frame, approximations and data attribution.
"""
from datetime import datetime
from math import sin, cos, radians, atan2, asin, hypot, isclose

C = 299792458.
# LAL Earth-fixed vertices in metres, followed by X and Y arm unit vectors.
SITES = {
    "H1": (
        (-2161414.92636, -3834695.17889, 4600350.22664),
        (-0.22389266154, 0.79983062746, 0.55690487831),
        (-0.91397818574, 0.02609403989, -0.40492342125),
    ),
    "L1": (
        (-74276.0447238, -5496283.71971, 3224257.01744),
        (-0.95457412153, -0.1415807734, -0.26218911324),
        (0.29774156894, -0.48791033647, -0.82054461286),
    ),
    "V1": (
        (4546374.099, 842989.697626, 4378576.96241),
        (-0.70045821479, 0.20848948619, 0.68256166277),
        (-0.05379255368, -0.96908180549, 0.24080451708),
    ),
}


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def frame(precess=True):
    # SSS17a optical position, J2000. Use UTC as a close proxy for UT1.
    ra = radians(15*(13 + 9/60 + 48.085/3600))
    dec = -radians(23 + 22/60 + 53.343/3600)
    epoch = datetime(2017, 8, 17, 12, 41, 4, 430000)
    days = (epoch - datetime(2000, 1, 1, 12)).total_seconds()/86400
    t = days/36525
    if precess:
        # IAU 1976 precession to mean equator and equinox of date.
        zeta = radians((2306.2181*t + .30188*t*t + .017998*t**3)/3600)
        z = radians((2306.2181*t + 1.09468*t*t + .018203*t**3)/3600)
        theta = radians((2004.3109*t - .42665*t*t - .041833*t**3)/3600)
        x = cos(dec)*cos(ra+zeta)
        y = cos(dec)*sin(ra+zeta)
        ra = z + atan2(y, cos(theta)*x - sin(theta)*sin(dec))
        dec = asin(sin(theta)*x + cos(theta)*sin(dec))
    gmst = radians((280.46061837 + 360.98564736629*days + .000387933*t*t - t**3/38710000) % 360)
    a = ra - gmst
    n = (cos(a)*cos(dec), sin(a)*cos(dec), sin(dec))
    p = (-sin(a), cos(a), 0)
    q = (-cos(a)*sin(dec), -sin(a)*sin(dec), cos(dec))
    return n, p, q


def response(basis, rotation=0.):
    n, p0, q0 = basis
    p = [cos(rotation)*x + sin(rotation)*y for x, y in zip(p0, q0)]
    q = [-sin(rotation)*x + cos(rotation)*y for x, y in zip(p0, q0)]
    out = {}
    for site, (r, x, y) in SITES.items():
        assert max(abs(dot(a, a) - 1) for a in (x, y, p, q, n)) < 1e-7
        assert max(abs(dot(a,b)) for a,b in [(n,p),(n,q),(p,q)]) < 1e-12
        def arm(v):
            a, b = dot(v,p), dot(v,q)
            return (a*a-b*b, 2*a*b, a*a+b*b)
        plus, cross, breathing = [(u-v)/2 for u,v in zip(arm(x),arm(y))]
        out[site] = (-1000*dot(r,n)/C, plus, cross, breathing)
    return out


def null_weights(sites):
    (_, a, b, _), (_, d, e, _), (_, f, g, _) = [sites[k] for k in ("H1","L1","V1")]
    determinant = a*e - b*d
    if abs(determinant) < 1.e-8:
        raise ValueError("Two independent polarizations cannot be resolved")
    return (f*e - g*d)/determinant, (a*g - b*f)/determinant


def check():
    # Only the geometry enters the time shifts and two-mode weights.
    for precess in [True, False]:
        basis = frame(precess)
        sites = response(basis)
        h, l, v = [sites[k] for k in ("H1","L1","V1")]
        a, b = null_weights(sites)
        print("Mean of date" if precess else "J2000 angles used directly as a sensitivity check")
        print("site   arrival vs L1 (ms)    plus      cross   breathing    tensor gain")
        for name, (t, p, q, s) in sites.items():
            print(f"{name}       {t-l[0]:+10.5f}        {p:+.5f}  {q:+.5f}  {s:+.5f}     {hypot(p,q):.5f}")
        print(f"Time-aligned V1 coefficients for H1 and L1   {a:+.5f}   {b:+.5f}")
        print(f"Response left by unit breathing mode   {v[3]-a*h[3]-b*l[3]:+.5f}")
        for angle in [0., .25, .91, 1.52]:
            rotated = response(basis, angle)
            ar, br = null_weights(rotated)
            assert isclose(a, ar, abs_tol=1e-10) and isclose(b, br, abs_tol=1e-10)
            for u, w in [(1.,0.),(0.,1.),(.9,-.33)]:
                sig = {key: u*p + w*q for key, (_,p,q,s) in rotated.items()}
                assert abs(sig["V1"]-a*sig["H1"]-b*sig["L1"]) < 1e-10
        if precess:
            # A feasibility estimate only, scaled to Livingston's reported SNR.
            # Horizon distances approximate relative instrument sensitivity.
            print("Example          tensor gain/L1   breathing gain/L1    SNR tensor   SNR breathing")
            for label, r, distance in [("H1 nominal", h, 107),
                                       ("H1 with 26% gain", h, 107*1.26),
                                       ("V1", v, 58)]:
                tensor = hypot(*r[1:3]) / hypot(*l[1:3])
                breathing = abs(r[3]/l[3])
                scale = 26.4 * distance / 218
                print(f"{label:17s}   {tensor:6.4f}          {breathing:6.4f}       "
                      f"{scale*tensor:8.2f}     {scale*breathing:8.2f}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O for verification")
    check()
