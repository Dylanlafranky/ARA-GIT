"""T496. Python 3.10+, NumPy, SciPy. All lengths in Bohr radii unless marked."""
import csv
from fractions import Fraction as F
from functools import lru_cache
from math import exp, lgamma, log, pi, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import eval_genlaguerre, roots_genlaguerre

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/"T495_internal_scale"
sys.path.insert(0, str(PRIOR))
from check import polynomial, radial, label, A0_NM  # noqa: E402
from crossings import evaluate  # noqa: E402

SHELLS = [*range(2, 13), 50, 100]
H = 6.62607015e-34
HBAR = H/(2*pi)
ME = 9.1093837139e-31
EH = 27.211386245981*1.602176634e-19


def write(name, rows):
    with (HERE/name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


@lru_cache(None)
def coeff(n,l):
    return (-2*log(n)+lgamma(n-l)-lgamma(n+l+1))/2


def wave(n,l,r):
    """Real normalized u=rR, and du/dr. Positive near the origin."""
    t = 2*r/n
    deg = n-l-1
    a = exp(coeff(n,l)+(l+1)*log(t)-t/2)
    L = eval_genlaguerre(deg,2*l+1,t)
    dL = -eval_genlaguerre(deg-1,2*l+2,t) if deg else 0.
    return a*L, a*((l+1)/r-1/n)*L + a*(2/n)*dL


def node(n):
    # Obtain the positive root directly from the last polynomial coefficients.
    p = polynomial(n,n-2)
    assert len(p)==n and all(x==0 for x in p[:-2])
    return -F(n*p[-2],2*p[-1])


def max_at(fn, start, stop):
    answer = minimize_scalar(lambda x:-fn(x),bounds=(start,stop),method="bounded",
                             options={"xatol":1e-11})
    assert answer.success
    return answer.x


def profiles():
    rows=[]
    for n in range(2,13):
        for l in range(n-1):
            # Neighbour density can be stationary at a lower member's
            # node only at this candidate radius (in a0). Check it exactly.
            candidate = (l+1)*(l+2)
            exact = evaluate(polynomial(n,l),F(2*candidate,n))==0
            vals = roots_genlaguerre(n-l-1,2*l+1)[0]*n/2
            for i,r in enumerate(vals,1):
                v,dv = wave(n,l+1,r)
                slope = r*dv/v-1  # logarithmic slope of v/r
                assert abs(slope-(r/(l+1)-(l+2)))<1e-9
                hit = exact and abs(r/candidate-1)<1e-10
                if hit:
                    # With this slope zero, R''/R follows from the radial equation.
                    second = 1/n**2-2/r+(l+1)*(l+2)/r**2
                    assert second<0 and abs(slope)<1e-10
                rows.append(dict(n=n,lower=label(n,l),upper=label(n,l+1),node_index=i,
                                 radius_a0=r,upper_volume_log_slope=2*slope,
                                 peak_at_node=int(hit),one_node=int(len(vals)==1)))
    print("All volume peaks at lower nodes",sum(x["peak_at_node"] for x in rows),"/",len(rows))
    print("Additional matches",[x for x in rows if x["peak_at_node"] and not x["one_node"]])
    write("node_scan.csv",rows)


def integrate(f,r):
    return quad(f,0,float(r),epsabs=2e-13,epsrel=2e-12,limit=300)[0]


def fields(a,b,l,r):
    """Same-l pair. Return baseline, overlap, outward flux at phase pi/2."""
    u = lambda x: wave(a,l,x)[0]
    v = lambda x: wave(b,l,x)[0]
    A=integrate(lambda x:u(x)**2,r)
    B=integrate(lambda x:v(x)**2,r)
    I=integrate(lambda x:u(x)*v(x),r)
    return A,B,I,current(a,b,l,r)


def current(a,b,l,r):
    u,du = wave(a,l,r)
    v,dv = wave(b,l,r)
    return (v*du-u*dv)/2


def one_node():
    out=[]
    for n in SHELLS:
        b=float(node(n))
        d=1/(2*(n-1)**2)-1/(2*n**2)
        l=n-2
        A,B,I,J = fields(n-1,n,l,b)
        baseline=(A+B)/2
        v=lambda r:wave(n,n-1,r)[0]
        peak=max_at(lambda x:(v(x)/x)**2,0.1*n*n,2*n*n)
        peak_shell=max_at(lambda x:v(x)**2,0.1*n*n,2*n*n)
        peak_flux=max_at(lambda x:abs(current(n-1,n,l,x)),0.1*n*n,2*n*n)
        assert abs(peak/b-1)<1e-6 and abs(peak_shell/(n*n)-1)<1e-6
        assert abs(peak_flux/b-1)<1e-6 and abs(J/d-I)<1e-9
        assert 0<baseline-I<baseline+I<1 and I>0
        assert abs(B-integrate(lambda x:v(x)**2,b))<1e-9
        # Check both phase directions and unequal amplitudes using the complex state.
        max_err=0.
        for p in (.5,.1):
            for theta in [0, pi/3, pi/2, pi, 3*pi/2]:
                c1,c2=sqrt(1-p),sqrt(p)*np.exp(-1j*theta)
                def psi(r):
                    return c1*np.array(wave(n-1,l,r))+c2*np.array(wave(n,l,r))
                prob=integrate(lambda x:abs(psi(x)[0])**2,b)
                amp=2*sqrt(p*(1-p))
                expected=(1-p)*A+p*B+amp*I*np.cos(theta)
                w,dw=psi(b)
                max_err=max(max_err,abs(prob-expected),
                            abs((w.conjugate()*dw).imag/d-amp*I*np.sin(theta)))
        assert max_err<1e-9
        out.append(dict(n=n,inner=label(n-1,l),outer=label(n,l),neighbour=label(n,l+1),
                        node_a0=b,volume_peak_a0=peak,shell_peak_a0=peak_shell,
                        flux_peak_a0=peak_flux,lower_inside=A,upper_inside=B,
                        mixed_inside=baseline,half_swing=I,coherent_max_inside=baseline+I,
                        coherent_min_inside=baseline-I,peak_current_au=J,
                        current_over_omega=J/d,imbalance_half_swing=.6*I,
                        max_phase_error=max_err))
    write("flow.csv",out)
    print("One-node checks",len(out), "peak and current checks passed")
    for r in [out[0],out[1],out[-1]]:
        print(r["n"],"max, middle, min inside",r["coherent_max_inside"],
              r["mixed_inside"],r["coherent_min_inside"])
    more=[]
    for r in roots_genlaguerre(2,1)[0]*1.5:
        A,B,I,J=fields(1,3,0,r)
        assert abs(J/(.5-1/18)-I)<1e-10
        more.append(dict(pair="1s + 3s",node_a0=r,signed_overlap=I,flux_at_quarter_au=J))
    write("extra_node.csv",more)
    print(more)


def action():
    out=[]
    for n in SHELLS:
        b= node(n)
        c= node(n+1)
        gap=c-b
        S,R,K,V=radial(n,n-1)
        assert (b+c)/2==R and b*b==R*radial(n-1,n-2)[1]
        assert gap**2*2*K==4 and R**2*2*K==n*n
        p=sqrt(2*ME*EH*float(K))
        lam=H/p
        ratio=lam/(float(gap)*A0_NM*1e-9)
        assert abs(ratio/pi-1)<1e-9
        lower=radial(n-1,n-2)[1]
        period_ratio=F(2*(n-1)**2,n*(2*n-1))
        out.append(dict(n=n,left_a0=int(b),right_a0=int(c),gap_a0=int(gap),
                        harmonic_a0=int(R),mean_max_l_a0=float(S),
                        location_mean_0_2=float(2*(S-b)/gap),
                        previous_to_current_scale_factor=float(R/lower),
                        node_position_between_peaks_0_2=float(2*(b-lower)/(R-lower)),
                        wavelength_nm=lam*1e9,wavelength_over_gap=ratio,
                        gap_over_wavelength=1/ratio,reduced_wavelength_over_gap=1/(2*pi)*ratio,
                        wavelength_over_full_diameter=ratio*float(gap/(2*R)),
                        gap_half_times_p_in_hbar=pi/ratio,
                        april_bohr_action_in_hbar=n,upper_binding_beat_action_in_hbar=float(n*period_ratio),
                        beat_over_bohr_period=float(period_ratio)))
    write("scale.csv",out)
    print("Width and action checks",len(out),"max |lambda/gap - pi|",max(
        abs(row["wavelength_over_gap"]-pi) for row in out))
    with (PRIOR/"frequency_inputs.csv").open(encoding="utf-8") as f:
        freq=next(row for row in csv.DictReader(f) if row["id"]=="A7")
    period=1e12/float(freq["kHz"])
    print("A7 period and quarter period (fs)",period,period/4)


def controls():
    # Integrate products of Y_00 and Y_10 over solid angle for s and p_z.
    # Orthogonal directions remove the radial interference after angular integration.
    angular=quad(lambda z:sqrt(3)*z/2,-1,1)[0]
    assert abs(angular)<1e-14
    rows=[]
    for name,l,visibility,direction in [("1s + 2s",0,1,1),("1s / 2s mixture",0,0,1),
                                         ("1s + 2p_z",1,1,angular)]:
        for i in range(9):
            phase=i*pi/4
            def values(r):
                u,du=wave(1,0,r)
                v,dv=wave(2,l,r)
                cross=visibility*direction
                return ((u*u+v*v)/2+cross*u*v*np.cos(phase),
                        cross*(v*du-u*dv)*np.sin(phase)/2)
            enclosed=integrate(lambda r:values(r)[0],2)
            surface,flux=values(2)
            rows.append(dict(case=name,cycle=i/8,inside=enclosed,
                             density_per_a0=surface,outward_current_au=flux))
    for case in set(x['case'] for x in rows):
        block=[x for x in rows if x['case']==case]
        if case=="1s + 2s":
            assert np.ptp([x['density_per_a0'] for x in block])<1e-12
            assert abs(block[2]['inside']-block[6]['inside'])<1e-12
            assert block[2]['outward_current_au']>0>block[6]['outward_current_au']
        else:
            assert np.ptp([x['inside'] for x in block])<1e-12
            assert max(abs(x['outward_current_au']) for x in block)<1e-12
    write("controls.csv",rows)
    print("Opposite phases, incoherent and angular comparisons passed")


if __name__=="__main__":
    profiles()
    one_node()
    action()
    controls()
