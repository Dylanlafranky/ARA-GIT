"""Independent replay of T485 triggers, peaks, profiles, sphere steps and aggregates."""
from score_halves import *
from scipy.io import loadmat
from scipy.spatial.transform import Rotation


def vector(u,w):
    # Direct real arithmetic from angles and the velocity implied by a pair of observations.
    v = w/(2*np.pi/1.333)
    h = u*u+v*v
    a = np.diff(h,axis=1)
    b = 2*(u[:,:-1]*u[:,1:]+v[:,:-1]*v[:,1:])
    c = 2*(u[:,:-1]*v[:,1:]-v[:,:-1]*u[:,1:])
    return np.stack((a,b,c),axis=2)/(h[:,:-1]+h[:,1:])[...,None]


def verify(out):
    assert manifest(out)==json.loads((out/'freeze.json').read_text())
    all_rows=prev.read(out/'forecasts.csv')
    loc=prev.read(out/'local.csv')
    cyc=prev.read(out/'cycles.csv')
    lby={(v['run'],int(v['arm']),int(v['issue'])):v for v in loc}
    cby={(v['run'],int(v['arm']),int(v['issue'])):v for v in cyc}
    assert len(lby)==len(loc) and len(cby)==len(cyc)
    diffs={}
    def check(name,a,b,tol=1e-8):
        err=float(np.max(np.abs(np.asarray(a,dtype=float)-np.asarray(b,dtype=float))))
        assert err<tol,(name,err)
        diffs[name]=max(diffs.get(name,0.),err)
    counts=dict(triggers=0,angle_cycles=0,local=0,low_mirrors=0)
    archive=np.load(out/'positions.npz')
    for run in RUNS:
        raw=loadmat(prev.DATA/prev.FILES[run],variable_names=['Time','Theta1','Theta2','Theta3'])
        t=raw['Time'].ravel()[::10]
        a=np.column_stack([raw['Theta'+str(j)].ravel()[::10] for j in ARMS])%(2*np.pi)-np.pi
        for j in ARMS:
            y=a[:,j-1]
            rows=[r for r in all_rows if r['run']==run and int(r['arm'])==j]
            ids=columns(rows,'issue').astype(int)
            check('issue',ids,archive[f'{run}_{j}_issue'])
            def get(h):
                k=ids-h
                return vector(a[k],(a[k]-a[k-20])/(t[k]-t[k-20])[:,None])
            c=get(0)
            check('pair',c,archive[f'{run}_{j}_stay'])
            for h in [20,80]:
                prevpoint=get(h)
                axis=np.cross(prevpoint,c)
                sep=2*np.arcsin(np.clip(np.linalg.norm(c-prevpoint,axis=2)/2,0,1))
                rv=axis/np.maximum(np.linalg.norm(axis,axis=2,keepdims=True),1e-15)
                rv*=sep[:,:,None]*(.080/(t[ids]-t[ids-h]))[:,None,None]
                arr=Rotation.from_rotvec(rv.reshape(-1,3)).apply(c.reshape(-1,3)).reshape(c.shape)
                check('arc',arr,archive[f'{run}_{j}_arc{h}'])
            ok=columns(rows,'mirror_available').astype(bool)
            back=2*columns(rows,'turn').astype(int)[ok]-ids[ok]-80
            assert (back>=0).all() and (back+20<=ids[ok]).all()
            copy=vector(a[back],(a[back]-a[back+20])/.020)
            check('reversal',copy,archive[f'{run}_{j}_mirror'][ok])
            real=ids+80<len(t)
            k=ids[real]+80
            q=vector(a[k],(a[k]-a[k-20])/(t[k]-t[k-20])[:,None])
            for name in ('stay','arc20','arc80','mirror'):
                forecast=archive[f'{run}_{j}_{name}'][real]
                good=ok[real] if name=='mirror' else np.ones(len(k),dtype=bool)
                difference=np.linalg.norm(q[good]-forecast[good],axis=2)
                degrees=2*np.degrees(np.arcsin(np.clip(difference/2,0,1)))
                expected=[[lby[run,j,int(idx)][name+'_'+link] for link in LINKS] for idx in ids[real][good]]
                check('angular_errors',degrees,expected)
            counts['local']+=len(k)
            counts['low_mirrors']+=int((ok&real).sum())
            turns=prev.turns(y)
            for row in rows:
                n,i,l,m,p=(int(row[s]) for s in ('seq','issue','left','turn','prior'))
                # Independent local confirmation. Until i there was no threshold retreat from the running extreme.
                start=turns[n-1][1]
                seg=y[start:i+1]
                low=int(row['low'])
                diff=seg-np.minimum.accumulate(seg) if low else np.maximum.accumulate(seg)-seg
                assert not (diff[:-1]>=prev.H).any() and diff[-1]>=prev.H
                assert (np.argmin(seg) if low else np.argmax(seg))+start==m
                counts['triggers']+=1
                if not int(row['eligible']):
                    continue
                check('past_time',[row['mirror_s'],row['previous_s']],[2*t[m]-t[l],t[m]+t[l]-t[p]])
                check('past_height',[row['mirror_angle'],row['previous_angle']],[y[l],y[m]+y[l]-y[p]])
                if n+1>=len(turns):
                    assert (run,j,i) not in cby
                    continue
                event=cby[run,j,i]
                end=turns[n+1][1]
                r=i+np.argmax(y[i:end+1])
                assert i<r and r==int(event['right'])
                check('clock',float(event['clock']),2*(t[m]-t[l])/(t[r]-t[l]))
                for b in BASE:
                    check('peak_time',event[b+'_ms'],1000*abs(float(row[b+'_s'])-t[r]))
                    check('peak_angle',event[b+'_deg'],np.degrees(abs(float(row[b+'_angle'])-y[r])))
                def line(u,v):
                    q=np.linspace(t[u],t[v],101)[1:-1]
                    h=np.searchsorted(t,q)
                    interp=y[h-1]+(q-t[h-1])*(y[h]-y[h-1])/(t[h]-t[h-1])
                    return (interp-y[u])/(y[v]-y[u])
                rise=line(m,r)
                f=np.arange(1,100)*.01
                for name,prof in zip(SHAPES,[line(m,l),f,np.sin(np.pi*f/2)**2,line(p,l)]):
                    check('shape',event[name+'_shape'],np.mean(abs(prof-rise)))
                counts['angle_cycles']+=1
    archive.close()
    assert counts['triggers']==len(all_rows) and counts['angle_cycles']==len(cyc)
    assert counts['local']==len(loc)
    for r in prev.read(out/'phase_summary.csv'):
        a=[v for v in cyc if (v['run'] in FREE if r['run']=='free' else v['run']==r['run'])
           and (r['arm']=='all' or r['arm']==v['arm'])]
        assert len(a)==int(r['n'])
        for key in ('mirror_ms','previous_ms','typical_ms','mirror_deg','ramp_shape','mirror_shape','circle_shape','previous_shape'):
            check('mean',r[key],sum(float(v[key]) for v in a)/len(a))
    for r in prev.read(out/'local_summary.csv'):
        a=[v for v in loc if (v['run'] in FREE if r['run']=='free' else v['run']==r['run'])
           and v['arm']==r['arm'] and (r['scope']=='all' or int(v[r['scope']]))]
        assert len(a)==int(r['n'])
        for link in LINKS:
            check('gain',r['gain_'+link],sum(float(v['stay_'+link])-float(v['arc20_'+link]) for v in a)/len(a))
    audit=dict(checked=counts,maximum_difference=diffs,hashes={p.name:prev.sha(p) for p in sorted(out.iterdir())
               if p.suffix in ('.json','.csv','.npz') and p.name!='audit.json'})
    if (out/'audit.json').exists():
        assert audit['hashes']==json.loads((out/'audit.json').read_text())['hashes']
    else:
        prev.dump(out/'audit.json',audit)
    print(counts,diffs)


if __name__=='__main__':
    verify(Path(sys.argv[1]))
