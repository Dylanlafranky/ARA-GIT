"""Locked outcome selection and paired comparisons for T483."""
from predict import *
from scipy.signal import find_peaks

def evaluate(out,model,run,kind):
    t,a=angles(run)
    v=target_signal(run)
    rows=[]
    count=dict(censored=0,short=0,early=0)
    if kind=='online':
        forecast=read(out/(run+'_forecasts.csv'))
        _,ex=live(t,a)
        for r in forecast:
            i,k=int(r['seq']),int(r['issue'])
            assert ex[i][1]==k
            if i+2>=len(ex):
                count['censored']+=1
                continue
            e=endpoint(t,v,k,ex[i+1][0],ex[i+2][0])
            if not e:
                count['short']+=1
                continue
            rows.append(dict(run=run,**r,**e,extra='',event=''))
    else:
        turns2=np.sort(np.r_[find_peaks(a[:,0],prominence=H)[0],find_peaks(-a[:,0],prominence=H)[0]])
        with np.load(out/(run+'_grid.npz')) as data:
            grid={k:data[k] for k in data.files}
        for r in read(OLD):
            if r['run']!=run or int(r['arm'])!=1:continue
            left,right=int(r['left_index']),int(r['right_index'])
            k=left-50
            if k<START:
                count['early']+=1
                continue
            e=endpoint(t,v,k,left,right)
            assert e and int(r['target_index'])==e['peak']
            assert grid['issue'][k-START]==k
            extra=int(((turns2>left)&(turns2<right)).sum())
            pred={field:value[k-START] for field,value in grid.items() if field!='issue'}
            rows.append(dict(run=run,issue=k,issue_s=t[k],**pred,**e,extra=extra,event=r['event_id']))
    for d in rows:
        d['midpoint_phase']=.5
        d['median_delay']=model['median_delay']
        if kind=='online':d['clock_delay']=float(d['clock'])
        d['peak_s']=t[d['peak']]
        d['left_s']=t[d['left']]
        d['right_s']=t[d['right']]
        d['lead_ms']=1000*d['delay']
        for target in ('phase','delay'):
            for choice in MODELS+('midpoint','median','clock'):
                field=choice+'_'+target
                if field in d:
                    d[field]=float(d[field])
                    d[field+'_error']=d[field]-d[target]
    count['scored']=len(rows)
    return rows,count

def stats(rows):
    if not rows:return dict(n=0)
    res=dict(n=len(rows))
    for target in ('phase','delay'):
        res[target]={}
        true=np.array([r[target] for r in rows])
        for key in MODELS+('midpoint','median','clock'):
            f=key+'_'+target
            if f not in rows[0]:continue
            err=np.array([r[f+'_error'] for r in rows])
            s=dict(mae=float(np.mean(abs(err))),median=float(np.median(abs(err))),
                   bias=float(err.mean()))
            if target=='phase':
                pred=np.array([r[f] for r in rows])
                active=abs(true-.5)>1e-10
                s.update(directional_n=int(active.sum()),
                    correct=int(np.sum(((true-.5)*(pred-.5)>0)&active)))
            res[target][key]=s
    return res

def paired(a,b):
    rng=np.random.default_rng(483)
    left=[];right=[]
    for rows in (a,b):
        n=len(rows)
        starts=rng.integers(0,n,(5000,(n+7)//8))
        ids=(starts[:,:,None]+np.arange(8))%n
        ids=ids.reshape(5000,-1)[:,:n]
        err=np.array([[abs(r[m+'_phase_error']) for m in MODELS+('midpoint',)] for r in rows])
        left.append(err)
        right.append(err[ids])
    direct=np.vstack(left).mean(axis=0)
    sim=np.concatenate(right,axis=1).mean(axis=1)
    res={}
    for i,j in ((0,1),(1,2),(0,2),(5,2),(3,2),(4,2)):
        names=MODELS+('midpoint',)
        res[names[i]+'_minus_'+names[j]]=dict(gain=float(direct[i]-direct[j]),
                interval=np.quantile(sim[:,i]-sim[:,j],[.025,.975]).tolist())
    return res

def score(out):
    assert manifest(out)==json.loads((out/'freeze.json').read_text())
    model=json.loads((out/'fit.json').read_text())
    q={}
    for kind in ('online','archived'):
        groups={}
        counts={}
        for r in TEST:
            groups[r],counts[r]=evaluate(out,model[kind],r,kind)
        both=groups['run2']+groups['run3']
        save(out/(kind+'_scores.csv'),both+groups['triple1'])
        result={k:stats(v) for k,v in groups.items()}
        result['free']=stats(both)
        result['counts']=counts
        if kind=='archived':
            result['inner']=stats([r for r in both if r['extra']])
            result['plain']=stats([r for r in both if not r['extra']])
        result['uncertainty']=paired(groups['run2'],groups['run3'])
        q[kind]=result
    def error(m,record='free',target='phase'):
        return q['online'][record][target][m]['mae']
    def improved(over,target='phase'):
        return all(error('both',k,target)<error(over,k,target) for k in ('run2','run3'))
    q['decision']={'stepwise':error('both')<error('one')<error('self'),
        'five_percent':error('both')<=.95*min(error('self'),error('midpoint')),
        'each_free':improved('self'),'participation':improved('phase_only'),
        'normalization':improved('products'),
        'delay':improved('self','delay') and all(error('both','free','delay')<error(k,'free','delay')
                        for k in ('self','clock','median'))}
    q['decision']['primary']=all(q['decision'][k] for k in ('stepwise','five_percent','each_free'))
    dump(out/'summary.json',q)
    print(q['decision'])
    for k in ('online','archived'):
        print(k,q[k]['counts'])
        for j in ('run2','run3','free','triple1'):
            print(j, 'phase', [round(z['mae'],5) for z in q[k][j]['phase'].values()],
                  'delay', [round(z['mae'],4) for z in q[k][j]['delay'].values()])
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    score(p.parse_args().out)
