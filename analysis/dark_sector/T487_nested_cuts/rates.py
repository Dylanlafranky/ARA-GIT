"""Exploratory extension of T487. Same history, three rulers, no fitting."""
from pathlib import Path
from math import log,sqrt
import sys
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from nested import E,M,parent_at,write

# H0 only converts the last slope to physical time, never used to choose the maximum.
HUBBLE_GYR=977.8/67.4


def candidates():
    # u = 2 V a^3/M. The parent coordinate is 2u/(1+u).
    return {'log_a':1.,'a':.5,'time_Gyr':sqrt(2)-1}


def finite_slope(a,m,ruler):
    # Evaluate the contributions directly at two slightly different epochs.
    def reading(y):
        matter=m/y**3
        vacuum=1-m
        return 4*vacuum/(2*vacuum+matter)
    lo,hi=a*(1-2.e-5),a*(1+2.e-5)
    if ruler=='log_a':
        dt=log(hi/lo)
    elif ruler=='a':
        dt=hi-lo
    else:
        dt=HUBBLE_GYR*quad(lambda p:1/(p*sqrt(m/p**3+1-m)),lo,hi)[0]
    return (reading(hi)-reading(lo))/dt


def test():
    for label,m in [('BL8',M),('BL',.315),('sensitivity_low',.2),('sensitivity_high',.5)]:
        for ruler,u in candidates().items():
            a=(u*m/(2*(1-m)))**(1/3)
            z=1/a-1
            x=2*u/(1+u)
            slope=1.5*x*(2-x)
            peak=slope*{'log_a':1.,'a':1/a,'time_Gyr':E(z,m)/HUBBLE_GYR}[ruler]
            fit=minimize_scalar(lambda y:-finite_slope(y,m,ruler),
                               bounds=(.12,1.4),method='bounded',options={'xatol':1.e-7})
            assert fit.success and abs(fit.x-a)<1.e-5
            assert abs(-fit.fun-peak)<1.e-8
            if label=='BL8':
                assert abs(parent_at(z)-x)<1e-14
            yield dict(model=label,M=m,ruler=ruler,a=a,z=z,x_P=x,peak_rate=peak,
                       finite_peak_a=fit.x,finite_peak_rate=-fit.fun)


if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'results'
    write(out,'rates.csv',test())
    print('Verified all three maxima for each of four matter shares.')
