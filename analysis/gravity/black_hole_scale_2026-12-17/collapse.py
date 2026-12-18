"""Collapsing, marginally bound dust. Units G=c=total mass=1. No external data."""
from pathlib import Path
import csv, math
from decimal import Decimal, localcontext
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'

def save(name,rows):
    OUT.mkdir(exist_ok=True)
    with (OUT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def close(a,b,eps=1e-9):
    assert math.isclose(a,b,abs_tol=eps,rel_tol=eps),(a,b)

# Each shell m contains fraction m of the total gravitational mass.
# ts is its proper time of zero radius. All sampled shells are regular.
def ts(m,a=4/3):
    return a*m*m

def R(m,t,a=4/3):
    time=ts(m,a)-t
    if time<=0 or m<0:
        raise ValueError('Outside regular dust solution')
    return (4.5*m*time*time)**(1/3)

def Rm(m,t,a=4/3):
    return R(m,t,a)*(1/m+4*a*m/(ts(m,a)-t))/3

def shell(m,t,a=4/3):
    return -math.sqrt(2*m/R(m,t,a))

def horizon_t(m,a=4/3):
    return ts(m,a)-4*m/3

def roots(t):
    if t < -1/3: return []
    if t == -1/3: return [.5]
    return [(1+s*math.sqrt(1+3*t))/2 for s in (-1,1) if 1+s*math.sqrt(1+3*t)>0]

def radial_rhs(x,t,a):
    # Parameter x=m^(1/3) makes the centre regular before the singularity.
    # Radial outgoing null rays have dt/dx = partial R / partial x.
    time=a*x**6-t
    if time<=0: raise ValueError('Ray hit shell focusing')
    return (4.5)**(1/3)*(time**(2/3)+4*a*x**6*time**(-1/3))

def integrate(x0,x1,t0,a=4/3,method='DOP853',step=.01):
    traj=solve_ivp(lambda x,y:[radial_rhs(x,y[0],a)],(x0,x1),[t0],method=method,
                   max_step=step,rtol=2e-12,atol=3e-14,dense_output=True)
    assert traj.success
    return lambda x:float(traj.sol(x)[0])

def follow():
    # Match the outer edge to vacuum. The outgoing light ray at R=2 when
    # the edge reaches R=2 is the event-horizon generator. Integrate back.
    a=4/3
    event=integrate(1,0,horizon_t(1))
    check=integrate(1,0,horizon_t(1),method='RK45',step=.003)
    for j in range(101): close(event(j/100),check(j/100),2e-10)
    uniform=integrate(1,0,horizon_t(1,0),a=0)
    close(uniform(0),-4.5)
    print('Central origin of event horizon',event(0),'uniform control',uniform(0))
    series=[]
    for t in [-1.,-.5,-1/3,-.32,-.3,-.25,-.2,-.15,-.1,-.05,-.01,-.001]:
        x=brentq(lambda z:event(z)-t,0,1,xtol=1e-14)
        m=x**3
        rad=R(m,t)
        gap=1+shell(m,t)
        h=1e-6
        derivative=(R((x+h)**3,event(x+h))-R((x-h)**3,event(x-h)))/(event(x+h)-event(x-h))
        close(derivative,gap,3e-8)
        horizons=roots(t)
        for b in horizons:
            close(R(b,t),2*b)
            close(shell(b,t),-1.)
        if horizons: assert max(horizons)<m
        series.append(dict(t=t,inner_R=2*min(horizons) if horizons else '',
                           outer_R=2*max(horizons) if horizons else '',
                           event_m=m,event_R=rad,event_dR_dt=gap,
                           event_sweep_relative_to_dust=1.,surface_R=R(1,t)))
    save('spheres.csv',series)
    main=next(row for row in series if row['t']==-.25)
    print('Key slice',main)
    t=-.25
    shells=[]
    for j in range(1,401):
        m=j/400
        u=shell(m,t)
        status='future trapped' if .25<m<.75 else ('marginal' if m in (.25,.75) else 'untrapped')
        assert (u<-1.-1e-12)==(status=='future trapped')
        shells.append(dict(m=m,R=R(m,t),shell_dR_dt=u,outgoing_dR_dt=u+1,incoming_dR_dt=u-1,
                       local=status,inside_event=int(m<main['event_m'])))
    save('slice.csv',shells)
    print('Middle shell',shells[199])
    # Two light signals start where BOTH can grow in radius. Cross the
    # dust surface on opposite sides of R=2 in its vacuum exterior.
    rays=[]
    for tag,m in [('inside',(.75+main['event_m'])/2),('outside',(1+main['event_m'])/2)]:
        start=m**(1/3)
        ray=integrate(start,1,t)
        assert 1+shell(m,t)>0
        boundary=R(1,ray(1))
        assert (boundary<2)==(tag=='inside')
        peak_m=''
        peak_r=''
        if tag=='inside':
            peak_x=brentq(lambda x:1+shell(x**3,ray(x)),start,1)
            peak_m=peak_x**3
            peak_r=R(peak_m,ray(peak_x))
            close(peak_r,2*peak_m)
        rays.append(dict(start_side_of_event=tag,start_m=m,start_R=R(m,t),start_out=shell(m,t)+1,
                         peak_m=peak_m,peak_R=peak_r,at_surface_t=ray(1),
                         at_surface_R=boundary,escapes=int(boundary>2)))
    save('two_signals.csv',rays)
    print('Outward rays',rays)
    return main

def boundaries():
    rows=[]
    for a,m in [(0,.5)]+[(4/3,j/100) for j in range(1,101)]+[(4/3,.125)]:
        t=horizon_t(m,a)
        rm=Rm(m,t,a)
        close(rm,2/3+2*a*m)
        close(shell(m,t,a),-1.)
        delta=2/(3*rm)
        fold=abs(rm-2)<1e-12
        if fold:
            speed=sweep=''
        else:
            speed=2/(rm-2)
            sweep=rm/(rm-2)
            close(sweep,1/(1-3*delta))
            close(speed,-1+sweep)
        rows.append(dict(profile='uniform' if a==0 else 'graded',m=m,t=t,R=2*m,
                         rho_over_mean=delta,shell_dR_dt=-1.,outgoing_dR_dt=0.,
                         dR_boundary_dt=speed,sweep_relative_to_dust=sweep,
                         tangent_to_time_slice=int(fold)))
    save('boundary_rates.csv',rows)

def precise_ratio(m,t,a):
    # Third numerical resolution. Increase precision before decreasing the
    # step because in the radial cut we subtract nearly equal differences.
    with localcontext() as ctx:
        ctx.prec=42
        z,u,b=map(lambda x:Decimal(str(x)),(m,t,a))
        dm=Decimal("0.000003")*z
        dt=Decimal("0.00001")*z
        def dist(s,w):
            return (Decimal('4.5')*s*(b*s*s-w)**2)**(Decimal(1)/3)
        def frac(f):
            return (f(u+dt)-2*f(u)+f(u-dt))/(dt*dt*f(u))
        aa=frac(lambda v:dist(z+dm,v)-dist(z-dm,v))
        cc=frac(lambda v:dist(z,v))
        return float(aa/abs(cc))

def tides():
    # A second route. Estimate tidal changes from free separations with
    # separate time and mass differences. Locate handovers by numerical
    # roots of outgoing-light stagnation. Neither route fits a density law.
    rows=[]
    for label,a in [('uniform',0.),('gentle',.45),('graded',4/3),('steep',1.9)]:
        for j in range(5,96,5):
            m=j/100
            # Only sample before the central focusing time. Skip the fold.
            if horizon_t(m,a)>=-1e-4 or abs(2*a*m-4/3)<1e-6: continue
            def crossing(z):
                return brentq(lambda u:1+shell(z,u,a),ts(z,a)-3*z,ts(z,a)-.1*z,xtol=1e-14)
            t=crossing(m)
            close(t,horizon_t(m,a))
            estimates=[]
            for refinement in (1,2):
                dm=.0006*m/refinement
                dt=.002*m/refinement
                def fractional_acceleration(f):
                    middle=f(t)
                    return math.fsum([f(t+dt),-2*middle,f(t-dt)])/(dt*dt*middle)
                radial=fractional_acceleration(lambda u:R(m+dm,u,a)-R(m-dm,u,a))
                across=fractional_acceleration(lambda u:R(m,u,a))
                p=radial/abs(across)
                predicted=1/(p-1)
                travel=(R(m+dm,t,a)-R(m-dm,t,a))/(crossing(m+dm)-crossing(m-dm))
                error=abs(predicted/travel-1)
                estimates.append((p,predicted,travel,error))
            base_p,base_pred,travel,base_error=estimates[-1]
            p=precise_ratio(m,t,a)
            predicted=1/(p-1)
            error=abs(predicted/travel-1)
            assert error<.0002,(label,m,p,predicted,travel,error)
            rows.append(dict(profile=label,a=a,m=m,t=t,radial_over_abs_transverse=p,
                       predicted_sweep=predicted,tracked_sweep=travel,
                       coarse_relative_error=estimates[0][3],original_p=base_p,
                       original_prediction=base_pred,original_rel_error=base_error,
                       relative_error=error))
    save('tidal_check.csv',rows)
    print('Tidal comparisons',len(rows),'max fractional difference',max(r['relative_error'] for r in rows))
    print('Original runs over tolerance',sum(r['original_rel_error']>=.0002 for r in rows),
          'max',max(r['original_rel_error'] for r in rows))
    return rows

def pressure():
    # Flat contracting perfect-fluid models. Match |H|=1 at the sample,
    # a=(-t/n)^n, t=-n, R_H=1. Distances at fixed comoving labels
    # have identical radial and transverse acceleration per unit distance.
    rows=[]
    for w in [0,1/6,1/3,2/3,1]:
        n=2/(3*(1+w))
        t=-n
        dt=1e-5
        def b(u): return (-u/n)**n
        def marker(u): return (-u/n)/b(u)
        sweep=b(t)*(marker(t+dt)-marker(t-dt))/(2*dt)
        close(sweep,-(1+3*w)/2,2e-9)
        rows.append(dict(w=w,H=-1,R=1,radial_over_abs_transverse=-1,dust_prediction=-.5,
                         perfect_fluid_sweep=sweep,areal_rate=-1/n))
    save('pressure.csv',rows)

if __name__=='__main__':
    follow()
    boundaries()
    tides()
    pressure()
