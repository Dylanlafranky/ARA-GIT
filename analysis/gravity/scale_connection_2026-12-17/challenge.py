"""Cross-system test. No fitting or online calls. See challenge_before.md."""
from datetime import datetime,timedelta
import numpy as np
import lunar as m

# JPL Satellite Physical Parameters, JUP365, km^3/s^2.
STRENGTH={'sun':m.MU,'io':5959.91547,'europa':3202.71210,'ganymede':9887.83275}

def norm(x):
    return np.linalg.norm(x,axis=-1)

def dot(a,b):
    return np.sum(a*b,axis=-1)

def at(q,v,t,path):
    # q and v have shape (number of starts,1,3)
    if path=='line':
        return q+v*t
    r=norm(q)[...,None]
    axis=q/r
    radial=dot(axis,v)[...,None]
    transverse=v-axis*radial
    theta=norm(transverse)[...,None]*t/r
    tangent=transverse/norm(transverse)[...,None]
    distance=r if path=='circle' else r+radial*t
    assert np.all(distance>0)
    return distance*(axis*np.cos(theta)+tangent*np.sin(theta))

def average(ends,others,duration,method,parts=48):
    if method in ('start','half'):
        t=np.array([0. if method=='start' else duration/2])[None,:,None]
        weights=np.ones(1)
        shape='line'
    else:
        assert parts>0 and parts%2==0
        t=np.linspace(0,duration,parts+1)[None,:,None]
        weights=np.array([1]+[4 if j%2==1 else 2 for j in range(1,parts)]+[1])/(3*parts)
        shape=method
    n=np.cross(ends[:,0],ends[:,1])
    n=(n/norm(n)[:,None])[:,None,:]
    q=at(ends[:,0,None,:],ends[:,1,None,:],t,shape)
    out={}
    omit=np.zeros(len(ends))
    for name,vecs in others.items():
        s=at(vecs[:,0,None,:],vecs[:,1,None,:],t,shape)
        R=norm(s)
        D=norm(s-q)
        x=2*R/(R+D)
        y=1+dot(n,np.cross(q,s))/(norm(q)*R)
        scale=STRENGTH[name]*norm(q)/R**2
        rate=scale*(y-1)*((x/(2-x))**3-1)
        # Check the paired reading against direct third-body Newtonian torque.
        a=STRENGTH[name]*((s-q)/D[...,None]**3-s/R[...,None]**3)
        assert np.allclose(rate,dot(n,np.cross(q,a)),atol=2e-13,rtol=2e-11)
        out[name]=duration*(rate@weights)
        omit+=duration*((scale*(y-1)*(R/D)**3)@weights)
    return out,omit

def evaluate(name,year,folder,target,bodies,step,parts=48,write=True):
    t0=datetime(year,1,1)
    states={key:m.read_states(key,folder,year) for key in [target]+bodies}
    starts=np.arange(0,len(states[target])-step,step)
    pair=np.asarray(states[target])
    end=pair[starts+step]
    beginning=pair[starts]
    influence={k:np.array(states[k])[starts] for k in bodies}
    sec=step*21600.
    raw={}
    for kind in ('start','half','line','circle','drift'):
        sources,omit=average(beginning,influence,sec,kind,parts)
        for k,val in sources.items():
            raw[k+'_'+kind]=val
        raw['sum_'+kind]=sum(sources.values())
        if len(bodies)>1:
            raw['vote_'+kind]=np.sign(sum(np.sign(v) for v in sources.values()))
        raw['omit_'+kind]=omit
    # The target at the end appears only after all physics-based forecasts.
    angular=lambda a:norm(np.cross(a[:,0],a[:,1]))
    actual=angular(end)-angular(beginning)
    raw['no_change']=np.zeros(len(actual))
    raw['persistence']=np.r_[np.nan,actual[:-1]]
    scores=[]
    for key,forecast in raw.items():
        ok=np.isfinite(forecast)
        values=forecast[ok]
        real=actual[ok]
        e=values-real
        vote=key.startswith('vote_')
        scores.append(dict(system=name,hours=step*6,method=key,n=int(ok.sum()),
                           hits=int(np.sum(np.sign(values)==np.sign(real))),
                           predicted_ties=int(np.sum(values==0)),observed_ties=int(np.sum(real==0)),
                           mae='' if vote else np.mean(np.abs(e)),
                           rmse='' if vote else np.sqrt(np.mean(e**2)),
                           largest_abs='' if vote else np.max(np.abs(e))))
    if write:
        rows=[{'start_tdb':(t0+timedelta(hours=int(idx)*6)).isoformat(timespec='minutes'),
               'actual':actual[j], **{k:(v[j] if np.isfinite(v[j]) else '') for k,v in raw.items()}}
              for j,idx in enumerate(starts)]
        m.save_csv(f'{name}_challenge_{step*6}h.csv',rows)
    if target=='moon':
        orig=m.cadences(states[target],states['sun'],step,t0)
        for k,saved in [('start','pred_dh_start'),('half','pred_dh_half')]:
            assert np.allclose([r[saved] for r in orig],raw['sum_'+k],rtol=1e-9,atol=1e-7)
        assert np.allclose(actual,[r['actual_dh'] for r in orig],rtol=1e-10,atol=1e-8)
    return scores,raw

def main():
    scores=[]
    rounding=[]
    for name,year,folder,target,bodies in [
            ('moon2025',2025,'','moon',['sun']),
            ('moon2016',2016,'earth2016','moon',['sun']),
            ('callisto2025',2025,'jupiter2025','callisto',list(STRENGTH))]:
        for step in (1,4,12):
            scoring,raw=evaluate(name,year,folder,target,bodies,step)
            scores.extend(scoring)
            print(name,6*step,'h',scoring[0]['n'],'intervals')
            print('  ',[(s['method'],s['hits'],round(s['mae'],2) if s['mae']!='' else '-') for s in scoring
                        if s['method'].startswith('sum_') or s['method'] in ('sun_half','io_half','vote_half','persistence','no_change')])
            if name=='moon2016':
                m.save_csv(f'moon2016_{6*step}h.csv',m.cadences(m.read_states('moon',folder,year),
                           m.read_states('sun',folder,year),step,datetime(year,1,1)))
            elif name=='moon2025':
                rows=m.cadences(m.read_states('moon'),m.read_states('sun'),step)
                for suffix in ('','_half_linear'):
                    for decimals in (3,4,5):
                        p=[m.sign(round(r['x'+suffix],decimals)-1)*m.sign(round(r['y'+suffix],decimals)-1) for r in rows]
                        rounding.append(dict(hours=step*6,rule='half' if suffix else 'start',decimals=decimals,
                                             n=len(p),correct=sum(i==r['h_sign'] for i,r in zip(p,rows)),
                                             predicted_ties=p.count(0),opposite=sum(i*r['h_sign']==-1 for i,r in zip(p,rows))))
    m.save_csv('challenge_scores.csv',scores)
    m.save_csv('rounding.csv',rounding)

if __name__=='__main__':
    main()
