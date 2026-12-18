"""Additional tests chosen after the main collapse run. All model units use c=1."""
from math import sqrt
from scipy.integrate import quad,solve_ivp
from collapse import R,shell,ts,horizon_t,save,close,Rm

def forecast(r,v):
    # v is inward positive. Free dust starting from rest at infinity.
    if not (r>0 and 0<v<1):
        raise ValueError('Expected untrapped infall')
    return r*v*v,2*r*(1-v**3)/(3*v)

def early():
    t=-2.
    d=.0001
    rows=[]
    for a in (0.,.45,4/3,1.9):
        for j in range(1,101):
            m=j/100
            if horizon_t(m,a)>=-1e-8: continue  # keep before central focusing
            r=R(m,t,a)
            # Three positions ending at the initial time. No later sample.
            v=-(3*r-4*R(m,t-d,a)+R(m,t-2*d,a))/(2*d)
            target,delay=forecast(r,v)
            truth=horizon_t(m,a)
            rows.append(dict(a=a,m=m,t_start=t,R=r,inward_rate=v,forecast_R=target,
                             true_R=2*m,forecast_t=t+delay,true_t=truth,
                             absolute_time_error=abs(t+delay-truth)))
    save('early_forecast.csv',rows)
    first=min((r for r in rows if r['a']==4/3),key=lambda r:r['forecast_t'])
    close(first['m'],.5)
    assert max(r['absolute_time_error'] for r in rows)<1e-7
    print('Early forecasts:',len(rows),'first graded contact',first['m'],first['forecast_t'],
          'max time error',max(r['absolute_time_error'] for r in rows))
    return rows

def mismatched_energy():
    # Same measured radius and inward rate, different Schwarzschild masses.
    # These are test shells in separate spacetimes. No singularity or
    # crossing occurs before the target. Gamma equals geodesic energy.
    r0=4.
    v0=.5
    basic_r,basic_t=forecast(r0,v0)
    rows=[]
    for gamma2 in (.75,1.,1.125):
        C=1+v0*v0-gamma2
        rs=r0*C
        travel=quad(lambda r:1/sqrt(rs/r+gamma2-1),rs,r0,epsabs=1e-12)[0]
        # Use radial acceleration and stop at the independently specified
        # exterior horizon. No geodesic first integral in this solver.
        def reach(t,y):return y[0]-rs
        reach.terminal=True
        traj=solve_ivp(lambda t,y:[y[1],-rs/(2*y[0]**2)],(0,10),[r0,-v0],
                       rtol=2e-12,atol=1e-13,max_step=.02,events=reach,method='DOP853')
        end=traj.t_events[0][0]
        close(end,travel,1e-10)
        close(-traj.y_events[0][0,1],sqrt(gamma2))
        rows.append(dict(initial_R=r0,inward_rate=v0,Gamma=sqrt(gamma2),mass=rs/2,
                         one_cut_R=basic_r,one_cut_delay=basic_t,
                         crossing_R=rs,delay_with_Gamma=travel,integrated_delay=end))
    save('same_start.csv',rows)
    print('Matched starts:',[(r['crossing_R'],round(r['integrated_delay'],6)) for r in rows])
    return rows

def radial_growth():
    estimates=[]
    for m in (.125,.25,.49,.5,.51,.75,.9):
        t=horizon_t(m)
        step=1e-5
        # Time derivative of the proper gap between two adjacent shells at fixed t.
        def gap(u):
            return R(m+step,u)-R(m-step,u)
        hr=(gap(t+step)-gap(t-step))/(2*step*gap(t))
        ht=shell(m,t)/R(m,t)
        inv=-2*hr/ht
        expected=(Rm(m,t)-2)/Rm(m,t)
        close(inv,expected,2e-6)
        estimates.append(dict(m=m,t=t,radial_fractional_rate=hr,
                              transverse_fractional_rate=ht,reciprocal_sweep=inv,
                              exact_reciprocal=expected))
    save('radial_growth.csv',estimates)
    print('Radial separation and transverse size at outer example:',estimates[-2])

if __name__=='__main__':
    early()
    mismatched_energy()
    radial_growth()
