"""Exploratory control after observing the vibration node offset.
Run after vibration.py. The reflected and symmetrized wells are artificial.
"""
from pathlib import Path
from molecule import Molecule, HA_EV
from run import export
from vibration import nuclear, MU, HA_CM
import numpy as np
from scipy.interpolate import make_interp_spline, CubicSpline
from scipy.optimize import brentq
from scipy.linalg import eigh_tridiagonal


def main():
    data=np.loadtxt(Path(__file__).with_name("potential.csv"),
                    delimiter=",",skiprows=1)
    U=make_interp_spline(data[:,0],data[:,1],k=5)
    eq=brentq(U.derivative(),1.8,2.2)
    dx=.0005
    # The even control preserves the depth, minimum and quadratic curvature.
    controls={"original":U, "reflected":lambda r:U(2*eq-r),
              "even_part":lambda r:.5*(U(r)+U(2*eq-r)),
              "harmonic":lambda r:U(eq)+.5*U(eq,2)*(r-eq)**2}
    rows=[]
    profiles=[]
    for name,fn in controls.items():
        # Common symmetric domain contained in the original positive-R table.
        result=nuclear(fn,dx,eq-1.59,eq+1.59)
        rows.append(dict(control=name,eq_a0=eq,shift_pct=100*(result["node_a0"]/eq-1),**result))
        print(name,"shift %",rows[-1]["shift_pct"],"gap",result["gap_cm_inv"])
        r=eq+np.arange(-3179,3180)*dx
        D=1/(MU*dx**2)+fn(r)
        O=np.full(len(r)-1,-.5/(MU*dx**2))
        _,vec=eigh_tridiagonal(D,O,select="i",select_range=(0,1),tol=1e-14)
        overlap=CubicSpline(r,vec[:,0]*vec[:,1]/dx).antiderivative()
        peak=abs(overlap(result["node_a0"])-overlap(r[0]))
        assert abs(2*peak-result["swing"])<1e-7
        for offset in np.arange(-80,81)*.01:
            separation=eq+offset
            profiles.append(dict(control=name,offset_a0=offset,separation_a0=separation,
                          above_min_eV=HA_EV*(fn(separation)-U(eq)),
                          relative_flow=abs(overlap(separation)-overlap(r[0]))/peak))
    assert abs(rows[0]["shift_pct"]+rows[1]["shift_pct"])<1e-6
    assert max(abs(row["shift_pct"]) for row in rows[2:])<1e-6
    export("asymmetry.csv",rows)
    export("profiles.csv",profiles)

    # Average the ground electronic state over each nuclear wavefunction.
    # Symmetry permits a common orientation with the protons on the z axis.
    r=np.linspace(.4,7.6,14401)[1:-1]
    diag=1/(MU*dx**2)+U(r)
    off=np.full(len(r)-1,-.5/(MU*dx**2))
    energies,P=eigh_tridiagonal(diag,off,select="i",select_range=(0,1),tol=1e-14)
    assert abs((energies[1]-energies[0])*HA_CM-2192.02071)<1e-4
    # Sample the odd and even points for a weight interpolation check.
    raw=[Molecule(float(R),(12,9,1.25)).properties() for R in data[::2,0]]
    rows=[]
    for step in [2,1]:
        sample=raw[::step]
        R=[p["R_a0"] for p in sample]
        for v in (0,1):
            w=P[:,v]**2
            record={"v":v,"electronic_spacing_a0":.04*step,"mean_R_a0":w@r,
                    "rms_R_a0":np.sqrt(w@(r*r))}
            for key in ("rms_mid_a0","rms_nearest_a0","rms_z_a0","rms_one_transverse_a0",
                        "mean_nearest_a0","removal_eV","dissociation_margin_eV"):
                power=2 if key.startswith("rms") else 1
                avg=w@CubicSpline(R,[p[key]**power for p in sample])(r)
                record[key]=avg**(1/power)
            # Includes zero-point or excited nuclear kinetic energy.
            record["binding_to_H_plus_p_eV"]=(-.5-energies[v])*HA_EV
            rows.append(record)
    for a,b in zip(rows[:2],rows[2:]):
        assert max(abs(b[k]-a[k]) for k in a if k!="electronic_spacing_a0")<2e-5
    export("vibrational_averages.csv",rows)
    for k in rows[2]:
        if k not in ("v","electronic_spacing_a0"):
            print(k, *(round(row[k],7) for row in rows[2:]),round(100*(rows[3][k]/rows[2][k]-1),5))


if __name__=="__main__":
    main()
