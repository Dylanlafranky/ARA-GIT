"""Transfer T497's proton-separation calculation to the neutral molecule.
Use the published electronic curve, independent of our Gaussian basis.
"""
from electronic import potential,save,BASE,PRIOR
from pair import EV
import csv
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.linalg import eigh_tridiagonal

MP=1836.152673426
MD=3670.482967655
CM=EV*1.602176634e-19/(6.62607015e-34*299792458*100)
# Dickenson et al. 2013 experimental rotationless intervals (cm^-1).
OBS={'H2':(4161.16632,.00018),'HD':(3632.16054,.00024),'D2':(2993.61713,.00017)}
masses={'H2':MP/2,'HD':(MP*MD)/(MP+MD),'D2':MD/2}


def estimate(s,eq,mu):
    k,g=s(eq,2),s(eq,3)
    return -100*g/(3*k**1.5*np.sqrt(mu)*eq)


def states(s,dx,mu,left=.4,right=6.0):
    r=np.linspace(left,right,round((right-left)/dx)+1)[1:-1]
    k=1/(mu*dx**2)
    energies,psi=eigh_tridiagonal(k+s(r),np.full(len(r)-1,-k/2),
                    select="i",select_range=(0,1),tol=1e-14)
    a,b=psi.T/np.sqrt(dx)
    sa,sb=CubicSpline(r,a),CubicSpline(r,b)
    eq=brentq(s.derivative(),1.35,1.48)
    node=brentq(sb,1.2,1.65)
    F=CubicSpline(r,a*b).antiderivative()
    peak=r[np.argmax(abs(F(r)-F(left)))]
    assert abs(peak-node)<dx
    swing=2*abs(F(node)-F(left))
    gap=energies[1]-energies[0]
    flux=abs(sb(node)*sa(node,1)-sa(node)*sb(node,1))/(2*mu)
    diff=abs(2*flux/(gap*swing)-1)
    assert diff<.001
    return dict(dx=dx,eq_a0=eq,ground_mean_a0=dx*(r@(a*a)),excited_mean_a0=dx*(r@(b*b)),
                node_a0=node,shift_pct=100*(node/eq-1),swing=swing,current_check=diff,
                D0_eV=(-1-energies[0])*EV,gap_cm=gap*CM)


def main():
    with (PRIOR/'isotope.csv').open(encoding="utf8") as f:
        earlier=float(next(csv.DictReader(f))['computed_pct'])
    full=potential(5)
    eq=brentq(full.derivative(),1.35,1.48)
    predictions={name:estimate(full,eq,mu) for name,mu in masses.items()}
    print("Local predictions before diagonalization",predictions)
    tests=[]
    summary=[]
    for name,mu in masses.items():
        for order in (3,5,7):
            s=potential(order)
            for dx in [.002,.001,.0005]:
                point=states(s,dx,mu)
                tests.append(dict(ion=name,order=order,**point))
            if order==5:
                numeric=(4*tests[-1]['gap_cm']-tests[-2]['gap_cm'])/3
                shift=point['shift_pct']
                obs,unc=OBS[name]
                check=states(s,.0005,mu,.5,5.)
                summary.append(dict(molecule=name,mu=mu,**point,
                    extrapolated_cm=numeric,observed_cm=obs,u_cm=unc,error_cm=numeric-obs,
                    error_pct=100*(numeric/obs-1),copied_H2plus_pct=earlier,
                    copied_error_pct=100*(earlier/shift-1),local_estimate_pct=predictions[name],
                    local_error_pct=100*(predictions[name]/shift-1),
                    domain_difference_cm=check['gap_cm']-point['gap_cm']))
        print(name,summary[-1])
    save('motion.csv',summary)
    save('motion_checks.csv',tests)


if __name__=="__main__":
    main()
