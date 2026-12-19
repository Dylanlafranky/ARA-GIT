"""Use the same curve with deuterons. No change to electronic charges."""
from vibration import nuclear,MU
from run import export
from scipy.interpolate import make_interp_spline
from scipy.optimize import brentq
from pathlib import Path
import numpy as np
import csv

MD=3670.482967655/2
def main():
    R,V=np.loadtxt(Path(__file__).with_name("potential.csv"),
                   delimiter=",",skiprows=1,unpack=True)
    U=make_interp_spline(R,V,k=5)
    eq=brentq(U.derivative(),1.8,2.2)
    k,g=U(eq,2),U(eq,3)
    print("k, g",k,g)
    with Path(__file__).with_name("vibration_convergence.csv").open(encoding="utf-8") as f:
        h=next(row for row in csv.DictReader(f) if row["model"]=="large"
               and float(row["left"])==.4 and float(row["grid_a0"])==.0005)
    h_node=float(h["node_a0"])
    rows=[]
    for name,m in [("H2+",MU),("D2+",MD)]:
        predicted=-g/(3*k**1.5*np.sqrt(m))
        # Prior hydrogen result for the empirical mass rescaling comparison.
        scaled=(h_node-eq)*np.sqrt(MU/m)
        print(name,"cubic and scaled predictions in %",100*predicted/eq,100*scaled/eq)
        results=[nuclear(U,d,.4,7.6,mu=m) for d in (.001,.0005)]
        gap=(4*results[-1]["gap_cm_inv"]-results[0]["gap_cm_inv"])/3
        delta=results[-1]["node_a0"]-eq
        assert abs(results[-1]["node_a0"]-results[0]["node_a0"])<1e-6
        rows.append(dict(ion=name,mu_electron_mass=m,k=k,third_derivative=g,
                         cubic_pct=100*predicted/eq,scaled_H_pct=100*scaled/eq,
                         computed_pct=100*delta/eq,scaled_error_pct=100*(scaled/delta-1),
                         cubic_error_pct=100*(predicted/delta-1),interval_cm_inv=gap,
                         node_a0=results[-1]["node_a0"]))
        print(rows[-1])
    export("isotope.csv",rows)

if __name__=="__main__":
    main()
