"""T497. Run from this directory with Python 3.10+, NumPy and SciPy."""
from molecule import Molecule, COARSE, FINE, HA_EV, TIME_FS
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar, brentq

BASE = Path(__file__).resolve().parent


def export(filename,rows):
    with (BASE/filename).open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f, fieldnames=rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def time_check(R,m):
    """Construct coherent states directly on the positive half.
    Integrate three incoherent/phase-controlled cases over a whole beat."""
    x,y=m.x[:,None],m.half[None,:]
    w=m.wt[:,None]*m.wh[None,:]*(x*x-y*y)
    g,u=m.amplitude(0,m.half),m.amplitude(1,m.half)
    S=np.sum(w*g*u)
    rows=[]
    for tag,q,vis in (("equal",.5,1),("unequal",.1,1),("mixture",.5,0)):
        for k in range(9):
            theta=k*np.pi/4
            scale=2*np.sqrt(q*(1-q))*vis
            rho=(abs(np.sqrt(1-q)*g+np.exp(-1j*theta)*np.sqrt(q)*u)**2
                 if vis else (g*g+u*u)/2)
            right=np.sum(w*rho)
            expected=.5+scale*S*np.cos(theta)
            assert abs(right-expected)<2e-10
            rows.append(dict(R_a0=R,preparation=tag,beat_fraction=k/8,
                             time_fs=theta*TIME_FS/m.delta,right=right,x_right=2*right,
                             right_to_left_per_fs=scale*m.midpoint_current()*np.sin(theta)/TIME_FS))
    return rows


def main():
    with (BASE/"benchmarks.csv").open(encoding="utf-8") as f:
        data=list(csv.DictReader(f))
    results,checks,phases,planes=[],[],[],[]
    for entry in data:
        R=float(entry["R_a0"])
        m=Molecule(R)
        p=m.properties()
        small=Molecule(R,COARSE).properties()
        results.append(p)
        phases.extend(time_check(R,m))
        assert abs(p["mean_inv_sum_a0"]+m.V[0])<1e-9
        assert p["current_rel_error"]<.001 and abs(p["left_right_x"]-1)<1e-10
        h=R*1e-5
        dedr=(Molecule(R+h).total-Molecule(R-h).total)/(2*h)
        error=abs(m.virial+R*dedr)
        assert error<1e-6, (R,error)
        ref=entry["total_g_Ry"]
        delta=float(entry["gap_Ha"])
        strength=float(entry["oscillator_strength"])
        eerr=abs(m.total-float(ref)/2) if ref else None
        checks.append(dict(R_a0=R,gap_rel=abs(m.delta/delta-1),
                           strength_rel=abs(p['oscillator_strength']/strength-1),
                           total_abs_Ha=eerr,virial_identity_abs_Ha=error,
                           force_Ha_per_a0=-dedr,midpoint_current_rel=p["current_rel_error"],
                           basis_total_abs_Ha=abs(p["total_Ha"]-small["total_Ha"]),
                           **{"basis_"+k+"_rel":abs(p[k]/small[k]-1)
                              for k in ("gap_Ha","peak_flow_per_fs","swing","rms_mid_a0")}))
        for k in range(-10,11):
            z=m.c*k/10
            rel=m.overlap_above(z)/p["overlap_right"]
            planes.append(dict(R_a0=R,z_a0=z,ARA_location=1+k/10,
                               peak_net_rate_per_fs=rel*p["peak_flow_per_fs"],
                               relative_to_centre=rel))
            assert abs(rel-1)<1e-9 if k==0 else rel<1
        print(f"{R:4.1f} {p['rms_mid_a0']:.4f} {p['rms_nearest_a0']:.4f} "
              f"{p['removal_eV']:.4f} {p['dissociation_margin_eV']:.5f} "
              f"{p['swing']:.6f} {p['half_beat_fs']:.5f} {p['peak_flow_per_fs']:.5f}",
              flush=True)
    for key in list(checks[0])[1:]:
        if key!="force_Ha_per_a0":
            print(key,max(row[key] for row in checks if row[key] is not None))
    for c in checks:
        assert c["gap_rel"]<.001 and c["strength_rel"]<.001
        if c["total_abs_Ha"] is not None:
            assert c["total_abs_Ha"]<1e-6
    export("separations.csv",results)
    export("checks.csv",checks)
    export("phases.csv",phases)
    export("planes.csv",planes)
    for key in ["rms_mid_a0","rms_nearest_a0","removal_eV","swing","peak_flow_per_fs"]:
        print(key,"increases",sum(b[key]>a[key] for a,b in zip(results,results[1:])),flush=True)
    landmarks=[]
    def record(name,r):
        p=Molecule(r).properties()
        landmarks.append(dict(landmark=name,**p))
        print(name,r,p["dissociation_margin_eV"],p["virial_full_x"],p["virial_electron_x"],
              p["action_half_width_hbar"],p["wavelength_over_R"],flush=True)
    low=minimize_scalar(lambda r:Molecule(r).total,bounds=(1.6,2.6),method="bounded",
                        options={"xatol":1e-8})
    assert low.success
    record("energy_minimum",low.x)
    vr=brentq(lambda r:Molecule(r).virial,1.6,2.6,xtol=1e-10)
    record("full_virial_ridge",vr)
    assert abs(vr-low.x)<1e-5
    record("zero_dissociation_margin",brentq(lambda r:Molecule(r).total+.5,1,1.5))
    record("action_half_width_one",brentq(lambda r:r/2*np.sqrt(2*Molecule(r).T[0])-1,1.,2.))
    export("landmarks.csv",landmarks)


if __name__=="__main__":
    main()
