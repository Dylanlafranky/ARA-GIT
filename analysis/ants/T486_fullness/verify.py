"""Audit the input keys, class scores, fitted gradients and probabilities without using the fitter."""
from pathlib import Path
import sys, csv, json, hashlib
from collections import defaultdict,Counter
import numpy as np
from fetch import FILE, verify
from forecast import manifest


def audit(out):
    verify(FILE.read_bytes())
    assert manifest(out)==json.loads((out/'freeze.json').read_text())
    def load(p):
        with p.open(newline='',encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))
    rows=load(FILE)
    inputs=load(out/'inputs.csv')
    models=json.loads((out/'fits.json').read_text())
    pred={(r['mode'],int(r['row'])):r for r in load(out/'probabilities.csv')}
    scores=load(out/'scores.csv')
    dirs=['outward','stay','inward']
    feats=[]
    tags=[]
    cells={}
    trips=defaultdict(list)
    for i,r in enumerate(rows):
        key=(r['Experiment'],r['Forager ID'],r['Trip number'])
        trips[key].append(i)
        tags.append(key[0])
        idx=key+(int(r['Number of Interaction']),)
        assert idx not in cells
        cells[idx]=i
    diffs=Counter()
    broken=set()
    prior={}
    checks=0
    for key,ids in trips.items():
        ids.sort(key=lambda i:int(rows[i]['Number of Interaction']))
        previous=None
        for idx in ids:
            r=rows[idx]
            prior[idx]=None
            if previous is not None:
                before=rows[previous]
                diff=int(r['Location bin'])-int(before['Location bin'])
                assert before['Step direction']==dirs[1+int(np.sign(diff))]
                checks+=1
                dt=float(r['Time [sec]'])-float(before['Time [sec]'])
                diffs[int(np.sign(dt))]+=1
                if dt<=0:broken.add(key)
                if key not in broken:prior[idx]=int(np.sign(diff))
            previous=idx
    assert checks==714 and diffs[-1]==24 and diffs[0]==16 and len(broken)==32
    allkeys=np.asarray(tags)
    strict=np.array([(r['Experiment'],r['Forager ID'],r['Trip number']) not in broken for r in rows])
    assert strict.sum()==735 and len(pred)==2527
    y=np.eye(3)[[dirs.index(r['Step direction']) for r in rows]]
    def features(i,mode,m):
        r=rows[i]
        f,c=float(r["Forager's Crop after Interaction"]),float(r['Colony State'])
        l,t=int(r['Location bin']),float(r['Time [sec]'])/3600
        base=[l,l*l,float(r['Distance from entrance'])-l,t,t*t]
        if mode!='no_history':base.extend([int(prior[i]==q) for q in (1,-1,None)])
        s=f+c
        contrast=(f-c)/s
        assert abs(1+contrast-float(inputs[i]['x']))<1e-12
        if m=='pair':return base+[f,c,f*f,f*c,c*c]
        if m=='restored':return base+[contrast,s,contrast*contrast,contrast*s,s*s]
        h={'ara':contrast,'ant':f,'difference':f-c}[m]
        return base+[h,h*h]
    max_gap=max_grad=max_score=0.
    for key,pars in models.items():
        mode,e,m=key.split('/')
        good=strict if mode=='strict' else np.ones(len(rows),bool)
        train=good & (allkeys!=e)
        test=good & (allkeys==e)
        assert train.sum()==pars['training'] and test.sum()==pars['test']
        x=np.array([features(i,mode,m) for i in range(len(rows))])
        z=(x-x[train].mean(axis=0))/x[train].std(axis=0)
        z=np.column_stack([np.ones(len(rows)),z])
        a=np.asarray(pars['coef'])
        eta=z@a
        p=np.exp(eta-eta.max(axis=1,keepdims=True))
        p/=p.sum(axis=1,keepdims=True)
        rhs=z[train].T@(p[train]-y[train])
        rhs[1:]+=5*a[1:]
        max_grad=max(max_grad,float(abs(rhs).max()))
        stored=np.array([[float(pred[mode,j+1][m+'_'+d]) for d in dirs] for j in np.where(test)[0]])
        max_gap=max(max_gap,float(abs(p[test]-stored).max()))
        loss=1+(stored*stored).sum(axis=1)-2*(stored*y[test]).sum(axis=1)
        reported=next(r for r in scores if r['mode']==mode and r['exp']==e)
        max_score=max(max_score,abs(loss.mean()-float(reported[m])))
    assert max_gap<1e-10 and max_grad<.0001 and max_score<1e-12
    for rec in load(out/'binary.csv'):
        eligible=strict if rec['mode']=='strict' else np.ones(len(rows),bool)
        if rec['exp']!='pooled':eligible=eligible&(allkeys==rec['exp'])
        hit=Counter()
        n=Counter()
        for j in np.where(eligible)[0]:
            r=rows[j]
            d=r['Step direction']
            n[d]+=1
            f=float(r["Forager's Crop after Interaction"])
            threshold=float(r['Colony State']) if rec['rule']=='relative_call' else .45
            hit[d]+=int((f>threshold and d=='inward') or (f<threshold and d=='outward'))
        assert sum(hit.values())==int(rec['correct']) and n['stay']==int(rec['stays'])
        assert abs((hit['outward']/n['outward']+hit['inward']/n['inward'])/2-float(rec['balanced']))<1e-12
    result=dict(rows=len(rows),ants=len({k[:2] for k in trips}),trips=len(trips),next_bin_matches=checks,
                unpaired=len(rows)-checks,back=diffs[-1],ties=diffs[0],trips_flagged=len(broken),
                fits=len(models),max_gradient=max_grad,max_probability_error=max_gap,
                max_score_error=max_score,source_sha=hashlib.sha256(FILE.read_bytes()).hexdigest())
    print(result)
    if not (out/'audit.json').exists():
        (out/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
