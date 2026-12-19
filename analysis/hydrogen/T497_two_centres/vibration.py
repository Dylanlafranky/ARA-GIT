"""Follow-up after the separation scan. One-surface N=0 nuclear motion.
No spectroscopic datum enters the Hamiltonian or the grid selection.
"""
from molecule import Molecule,HA_EV,TIME_FS,FINE
import numpy as np
from scipy.linalg import eigh_tridiagonal
from scipy.interpolate import make_interp_spline, CubicSpline
from scipy.optimize import brentq, minimize_scalar
from run import export

MU=1836.152673426/2
HA_CM=HA_EV*1.602176634e-19/(6.62607015e-34*299792458*100)
OBS=2191.126614
U=0.000017


def nuclear(surface,dx,left,right,mu=MU):
    r=np.linspace(left,right,round((right-left)/dx)+1)[1:-1]
    diag=1/(mu*dx**2)+surface(r)
    off=np.full(len(r)-1,-.5/(mu*dx**2))
    E,P=eigh_tridiagonal(diag,off,select="i",select_range=(0,1),tol=1e-14)
    u,v=P.T/np.sqrt(dx)
    u*=np.sign(u[np.argmax(abs(u))])
    v*=np.sign(v[np.searchsorted(r,1.8)])
    assert abs(np.dot(u,v)*dx)<1e-10
    su,sv=CubicSpline(r,u),CubicSpline(r,v)
    node=brentq(sv,1.8,2.4)
    peak=minimize_scalar(lambda x:-su(x)**2,bounds=(1.75,2.4),method="bounded",
                         options={"xatol":1e-12}).x
    def integral(vals):
        return CubicSpline(r,vals).integrate(left,node)
    I=integral(u*v)
    gap=E[1]-E[0]
    flow=abs(su(node)*sv(node,1)-sv(node)*su(node,1))/(2*mu)
    F0,F1=integral(u*u),integral(v*v)
    # Verify the antiderivative maximum and current independently of node finder.
    primitive=CubicSpline(r,u*v).antiderivative()
    largest=r[np.argmax(abs(primitive(r)-primitive(left)))]
    assert abs(largest-node)<dx
    assert abs(flow/(gap*I)-1)<1e-4
    return dict(grid_a0=dx,left=left,right=right,gap_cm_inv=gap*HA_CM,
                ground_mean_a0=dx*np.dot(r,u*u),first_mean_a0=dx*np.dot(r,v*v),
                density_peak_a0=peak,node_a0=node,flow_grid_max_a0=largest,
                ground_inside=F0,first_inside=F1,swing=2*I,
                node_peak_rate_per_fs=gap*I/TIME_FS,flux_rel_error=abs(flow/(gap*I)-1),
                period_fs=2*np.pi*TIME_FS/gap)


def main():
    convergence=[]
    for name,spacing,config in [("small",.04,(12,8,1.25)),("large",.02,(15,10,1.15))]:
        R=np.linspace(.4,7.6,round(7.2/spacing)+1)
        potential=[Molecule(x,config).total for x in R]
        surface=make_interp_spline(R,potential,k=5)
        eq=brentq(surface.derivative(),1.8,2.2)
        harmonic=np.sqrt(surface(eq,2)/MU)*HA_CM
        print(name,eq,harmonic,flush=True)
        if name=="large":
            export("potential.csv",[dict(R_a0=x,total_Ha=y) for x,y in zip(R,potential)])
        for dx in [.004,.002,.001,.0005]:
            result=nuclear(surface,dx,.4,7.6)
            convergence.append(dict(model=name,eq_a0=eq,harmonic_cm_inv=harmonic,**result))
            print(dx,result["gap_cm_inv"],result["node_a0"],result["flux_rel_error"],flush=True)
        # Leading O(dx^2) mesh error is removed by Richardson extrapolation.
        corrected=(4*convergence[-1]["gap_cm_inv"]-convergence[-2]["gap_cm_inv"])/3
        print("extrapolation",corrected,flush=True)
    extra=nuclear(surface,.0005,.48,7.0)
    assert abs(extra["gap_cm_inv"]-result["gap_cm_inv"])<1e-5
    assert abs(extra["node_a0"]-result["node_a0"])<1e-7
    convergence.append(dict(model="large",eq_a0=eq,harmonic_cm_inv=harmonic,**extra))
    export("vibration_convergence.csv",convergence)
    print(result)
    print("relative to observation",corrected-OBS,100*(corrected/OBS-1),
          "period observed fs",1e13/(OBS*299792458))
    print("node vs equilibrium",100*(result["node_a0"]/eq-1))
    print("ground clamped virial at node",Molecule(result["node_a0"],FINE).properties()["virial_full_x"])
    export("vibration_comparison.csv",[dict(harmonic_cm_inv=harmonic,computed_cm_inv=corrected,
           measured_cm_inv=OBS,uncertainty_cm_inv=U,difference_cm_inv=corrected-OBS,
           error_percent=100*(corrected/OBS-1),measured_period_fs=1e13/(OBS*299792458))])


if __name__=="__main__":
    main()
