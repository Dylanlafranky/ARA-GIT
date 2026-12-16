"""Replay causal triggers on prefixes, recalculate forecasts, check held-out targets and summarize diagnostics."""
from predict import *
from statistics import mean
from scipy.linalg import lstsq

def paired_delay(rows):
    # Exploratory extension of the plan's phase uncertainty calculation.
    rng=np.random.default_rng(483)
    chunks=[]
    for run in ('run2','run3'):
        g=[r for r in rows if r['run']==run]
        a=np.array([[abs(float(r[k+'_delay_error'])) for k in ('self','one','both','phase_only','clock')] for r in g])
        ids=(rng.integers(len(g),size=(5000,(len(g)+7)//8,1))+np.arange(8))%len(g)
        chunks.append(a[ids.reshape(5000,-1)[:,:len(g)]])
    groups=np.concatenate(chunks,axis=1).mean(axis=1)*1000
    return {k:np.quantile(groups[:,j]-groups[:,2],[.025,.975]).tolist()
            for j,k in [(0,'self'),(1,'one'),(3,'phase_only'),(4,'clock')]}

def diagnostic(g):
    def v(k):return np.array([float(r[k]) for r in g])
    d=v('phase')-.5
    a=v('both_phase')-.5
    correct=(a*d>0)&(abs(d)>1e-10)
    return dict(n=len(g),earlier=int((d< -1e-10).sum()),later=int((d>1e-10).sum()),
                correct_earlier=int((correct&(d<0)).sum()),correct_later=int((correct&(d>0)).sum()),
                mean_predicted_distance=float(abs(a).mean()),mean_actual_distance=float(abs(d).mean()),
                correct_but_too_far=int((correct&(abs(a)>abs(d))).sum()),
                closer_to_peak_than_midpoint=int((abs(a-d)<abs(d)).sum()),
                delay_improved_over_self=int((abs(v('both_delay_error'))<abs(v('self_delay_error'))).sum()),
                mean_lead_ms=float(1000*v('delay').mean()),minimum_lead_ms=float(1000*v('delay').min()),
                clipped_or_at_phase_edge=int((abs(a)==.5).sum()))

def audit(out):
    assert manifest(out)==json.loads((out/'freeze.json').read_text())
    fits=json.loads((out/'fit.json').read_text())
    summary=json.loads((out/'summary.json').read_text())
    report={}
    t0,a0=angles('run1')
    for kind in ('online','archived'):
        train=read(out/f'training_{kind}.csv')
        x=history(t0,a0,[int(r['issue']) for r in train])
        y=np.array([[float(r['phase']),float(r['delay'])] for r in train])
        for key,v in x.items():
            z=(v-v.mean(axis=0))/v.std(axis=0)
            zz=np.vstack((z,np.sqrt(5)*np.eye(z.shape[1])))
            yy=np.vstack((y-y.mean(axis=0),np.zeros((z.shape[1],2))))
            coef=lstsq(zz,yy)[0]
            assert np.max(abs(coef-np.array(fits[kind]['models'][key]['coef'])))<1e-10
        assert np.allclose(y.mean(axis=0),fits[kind]['centre'])
    rows={k:read(out/f'{k}_scores.csv') for k in ('online','archived')}
    max_diff=0.
    for run in TEST:
        t,a=angles(run)
        speed=target_signal(run)
        raw=loadmat(DATA/FILES[run],variable_names=['Time','Theta1','Theta2','Theta3','dTheta1','dTheta2','dTheta3'])
        duplicates=np.where(np.diff(raw['Time'].ravel())==0)[0]
        for k in ('Theta1','Theta2','Theta3','dTheta1','dTheta2','dTheta3'):
            assert np.array_equal(raw[k][duplicates],raw[k][duplicates+1])
        # Recheck every issue using the truncated history. Later reversals cannot affect an earlier issue.
        future=read(out/(run+'_forecasts.csv'))
        complete=turns(a[:,0])
        for r in future:
            k=int(r['issue'])
            tail=turns(a[:k+1,0])
            assert tail[-1]==(int(r['extreme']),k) and len(tail)==int(r['seq'])+1
            assert abs(max(0,1.5*(t[tail[-1][0]]-t[tail[-2][0]])-(t[k]-t[tail[-1][0]]))-float(r['clock']))<1e-10
        report[run]=dict(duplicate_raw_indices=duplicates.tolist(),prefix_triggers=len(future))
        for kind in rows:
            block=[r for r in rows[kind] if r['run']==run]
            for r in block:
                k=int(r['issue'])
                l,h=int(r['left']),int(r['right'])
                assert START<=k<=l<h
                if kind=='online':
                    # Verify the two future turns directly from the raw angle path.
                    i=int(r['seq'])
                    for j,e in ((i+1,l),(i+2,h)):
                        before,after=complete[j]
                        assert before==e and after>before and abs(a[after,0]-a[e,0])>=H
                        assert np.max(abs(a[e:after,0]-a[e,0]))<H
                else:assert l-k==50
                j=int(r['peak'])
                assert l<j<h and speed[j]==speed[l+1:h].max()
                assert abs(float(r['delay'])-(t[j]-t[k]))<1e-12
                assert abs(float(r['phase'])-((t[j]-t[l])/(t[h]-t[l])))<1e-12
                # Features see only 181 samples and no velocity channel.
                prefix=history(t[k-START:k+1],a[k-START:k+1],[START])
                pred=apply(fits[kind],prefix)
                for f,p in pred.items():
                    max_diff=max(max_diff,abs(float(r[f])-float(p[0])))
            report[run][kind]=diagnostic(block)
    assert max_diff<1e-10
    report['max_prefix_forecast_difference']=max_diff
    for kind,allrows in rows.items():
        block=[r for r in allrows if r['run']!='triple1']
        report['free_'+kind]=diagnostic(block)
        for target in ('phase','delay'):
            for m,w in summary[kind]['free'][target].items():
                mae=mean(abs(float(r[target])-float(r[m+'_'+target])) for r in block)
                assert abs(mae-w['mae'])<1e-10
        if kind=='online':report['delay_gain_95_ms']=paired_delay(block)
    path=out/'audit.json'
    if path.exists():
        assert abs(json.loads(path.read_text())['max_prefix_forecast_difference']-max_diff)<1e-10
    else:dump(path,report)
    print('Prefix replay passed',sum(report[k]['prefix_triggers'] for k in TEST),max_diff)
    print(report['free_online'])
    print(report['delay_gain_95_ms'])

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    audit(p.parse_args().out)
