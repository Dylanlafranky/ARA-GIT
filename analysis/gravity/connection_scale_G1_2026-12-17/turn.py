"""G1 additional inverse test. The estimator sees five velocities and sample spacing."""
from datetime import datetime, timedelta
import math
import json
from statistics import median
from run import OUT, DT, states, pull, percent, save

START=datetime(2014,7,1)
DELTA=900


def dot(a,b):
    return math.fsum(x*y for x,y in zip(a,b))


def plus(a,b,scale):
    return tuple(x+scale*y for x,y in zip(a,b))


def recover(velocities, step):
    vm2,vm,v,vp,vp2=velocities
    a=tuple((vm2[k]-8*vm[k]+8*vp[k]-vp2[k])/(12*step) for k in range(3))
    j=tuple(math.fsum([-vm2[k],16*vm[k],-30*v[k],16*vp[k],-vp2[k]])/(12*step**2)
            for k in range(3))
    return resolve(v,a,j)


def resolve(v,a,j):
    g=math.hypot(*a)
    normal=tuple(-x/g for x in a)
    vr=dot(v,normal)
    vt=plus(v,normal,-vr)
    vtmag=math.hypot(*vt)
    if vtmag<1:
        raise ValueError('insufficient transverse speed')
    C=-dot(j,vt)/vtmag**2
    if C<=0:
        raise ValueError('nonpositive restoring coefficient')
    S=g/C
    if abs(vr)<1:
        raise ValueError('insufficient radial speed')
    p=dot(j,normal)/(C*vr)
    resid=plus(plus(j,normal,-p*vr*C),vt,C)
    info=dict(g0=g, radial_m_s=vr, transverse_m_s=vtmag, C_s2=C, S_km=S/1000,
              p=p, p_abs_error=abs(p-2), unexplained_jerk_pct=100*math.hypot(*resid)/math.hypot(*j))
    return info, tuple(S*u for u in normal)+v


def predict(initial,g0,p,dt):
    r0=math.hypot(*initial[:3])
    def rhs(state):
        r=math.hypot(*state[:3])
        a=-g0*(r0/r)**p/r
        return state[3:]+tuple(a*x for x in state[:3])
    y=initial
    assert DELTA%dt==0
    for _ in range(DELTA//dt):
        a=rhs(y)
        b=rhs(plus(y,a,dt/2))
        c=rhs(plus(y,b,dt/2))
        d=rhs(plus(y,c,dt))
        y=tuple(u+dt*(k+2*l+2*m+n)/6 for u,k,l,m,n in zip(y,a,b,c,d))
    return g0*(r0/math.hypot(*y[:3]))**p


def crossings(vel):
    last=pull(vel,2,5)
    for i in range(3,len(vel)-2):
        now=pull(vel,i,5)
        if last>=2.5>now:
            yield i
        last=now


def compute(vel, i, stride):
    window=[vel[i+j*stride] for j in (-2,-1,0,1,2)]
    info, start=recover(window,DT*stride)
    estimates={'constant':info['g0']}
    change=[]
    for mode,p in [('estimated',info['p']),('sphere',2),('circle',1)]:
        y=predict(start,info['g0'],p,2)
        estimates[mode]=y
        change.append(abs(y-predict(start,info['g0'],p,1)))
    return info,estimates,max(change)


def summarize(rows):
    keys=['S_km','C_s2','range_km','p','p_abs_error','unexplained_jerk_pct','range_error_pct',
          'g0','g_future','estimated_prediction','sphere_prediction','circle_prediction',
          'estimated_error_pct','sphere_error_pct','circle_error_pct','constant_error_pct']
    med={k:median(row[k] for row in rows) for k in keys}
    success=(med['range_error_pct']<2 and med['p_abs_error']<0.1
             and med['estimated_error_pct']<min(2,med['circle_error_pct'],med['constant_error_pct']))
    return dict(n=len(rows), median=med, passed=success,
                p_range=[fn(z['p'] for z in rows) for fn in [min,max]],
                max_RK_change_m_s2=max(z['max_RK_change_m_s2'] for z in rows),
                estimated_beats_fixed=sum(z['estimated_error_pct']<z['sphere_error_pct'] for z in rows),
                worst_estimated_error_pct=max(z['estimated_error_pct'] for z in rows))


def run():
    OUT.mkdir(exist_ok=True)
    records=[]
    skipped=[]
    report={}
    for body in ['Mercury','Mars']:
        radius,vel=states(body,july=True)
        times=list(crossings(vel))
        report[body]={}
        for stride in (1,2):
            group=[]
            for i in times:
                when=(START+timedelta(seconds=i*DT)).isoformat()
                target=i+DELTA//DT
                ident=dict(body=body,tdb=when,step_s=stride*DT)
                if i<2*stride or target+2>=len(vel):
                    skipped.append(dict(**ident,reason='incomplete'))
                    continue
                try:
                    info,est,change=compute(vel,i,stride)
                except ValueError as e:
                    skipped.append(dict(**ident,reason=str(e)))
                    continue
                # First use of centre distance and later velocities for this trial.
                r=radius[i]/1000
                observed=pull(vel,target,5)
                group.append(dict(**ident,**info,range_km=r,range_error_pct=percent(info['S_km'],r),
                                  **{k+'_prediction':v for k,v in est.items()},g_future=observed,
                                  **{k+'_error_pct':percent(v,observed) for k,v in est.items()},
                                  max_RK_change_m_s2=change))
            records.extend(group)
            report[body][str(DT*stride)]=summarize(group) if group else {'n':0,'passed':False}
        print(body,report[body]['10'])
    report['excluded']=skipped
    print('Excluded',skipped)
    save('turn.csv',records)
    (OUT/'turn.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    run()
