"""Grade the saved out-of-experiment probabilities. No fitting or rule selection."""
from forecast import *


def val(rows,key):
    return np.asarray([float(r[key]) for r in rows])


def group(rows,key):
    return [r for r in rows if r['exp']==key]


def macro(rows,key):
    return float(np.mean([val(group(rows,e),key).mean() for e in EXPS]))


def score_rows(out):
    data=read(out/'inputs.csv')
    target=[r['Step direction'] for r in read(FILE)]
    by_step={(r['exp'],r['ant'],r['trip'],int(r['step'])):r for r in data}
    scored=[]
    for pred in read(out/'probabilities.csv'):
        i=int(pred['row'])-1
        a=data[i]
        assert a['exp']==pred['held'] and i==int(a['row'])-1
        actual=target[i]
        gold=np.array([int(label==actual) for label in CLASSES])
        nxt=by_step.get((a['exp'],a['ant'],a['trip'],int(a['step'])+1))
        check=''
        if nxt:
            check=CLASSES[1+int(np.sign(int(nxt['loc'])-int(a['loc'])))]
        r=dict(mode=pred['mode'],**a,actual=actual,from_next_bin=check)
        for m in MODELS:
            p=np.array([float(pred[m+'_'+s]) for s in CLASSES])
            assert abs(p.sum()-1)<1e-10 and p.min()>=0
            r[m+'_loss']=np.sum((p-gold)**2)
            r[m+'_right']=int(CLASSES[p.argmax()]==actual)
        scored.append(r)
    return scored


def directions(rows,mode):
    result,regions=[],[]
    for ex in (*EXPS,'pooled'):
        sample=group(rows,ex) if ex!='pooled' else rows
        moves=[r for r in sample if r['actual']!='stay']
        for name in ('relative_call','prior_call'):
            def recall(d):
                sub=[r for r in moves if r['actual']==d]
                return sum(r[name]==d for r in sub)/len(sub)
            ok=sum(r[name]==r['actual'] for r in moves)
            inward,outward=recall('inward'),recall('outward')
            result.append(dict(mode=mode,exp=ex,rule=name,n=len(sample),moves=len(moves),
                            stays=len(sample)-len(moves),correct=ok,accuracy=ok/len(moves),
                            inward_recall=inward,outward_recall=outward,balanced=(inward+outward)/2))
        for label in ('below','near','above'):
            z=[r for r in sample if ('below' if float(r['x'])<.9 else 'above' if float(r['x'])>1.1
                else 'near')==label]
            counts={k:sum(r['actual']==k for r in z) for k in CLASSES}
            regions.append(dict(mode=mode,exp=ex,band=label,n=len(z),**counts,
                            net_inward=(counts['inward']-counts['outward'])/len(z) if z else ''))
    return result,regions


def intervals(rows):
    rng=np.random.default_rng(486)
    def differences(sub):
        ant,pair,ara,diff,rest=[val(sub,m+'_loss') for m in MODELS]
        return np.column_stack([ant-pair,ant-ara,pair-ara,diff-ara,ara-rest])
    keys=('ant_minus_pair','ant_minus_ara','pair_minus_ara','difference_minus_ara','ara_minus_restored')
    sims=[]
    actual=[]
    for ex in EXPS:
        part=group(rows,ex)
        ants=sorted({r['ant'] for r in part})
        bundles=[differences([r for r in part if r['ant']==a]) for a in ants]
        ids=rng.integers(len(ants),size=(5000,len(ants)))
        sums=np.array([a.sum(0) for a in bundles])
        n=np.array([len(a) for a in bundles])
        sims.append(sums[ids].sum(1)/n[ids].sum(1)[:,None])
        actual.append(differences(part).mean(0))
    lo,hi=np.quantile(np.mean(sims,axis=0),[.025,.975],axis=0)
    return {k:dict(difference=v,low=l,high=h) for k,v,l,h in zip(keys,np.mean(actual,0),lo,hi)}


def grade(out):
    assert json.loads((out/'freeze.json').read_text())==manifest(out)
    scored=score_rows(out)
    scores,binary,bands=[],[],[]
    summary={}
    for mode in MODES:
        rows=[r for r in scored if r['mode']==mode]
        d,b=directions(rows,mode)
        binary.extend(d)
        bands.extend(b)
        metrics={}
        print(mode,len(rows),'binary',[(r['exp'],r['rule'],round(r['balanced'],4)) for r in d])
        for ex in (*EXPS,'equal_mean'):
            sub=group(rows,ex) if ex!='equal_mean' else rows
            def avg(k):
                return float(val(sub,k).mean()) if ex!='equal_mean' else macro(rows,k)
            rec=dict(mode=mode,exp=ex,n=len(sub))
            for m in MODELS:
                rec[m]=avg(m+'_loss')
                rec[m+'_accuracy']=avg(m+'_right')
            scores.append(rec)
            metrics[ex]=rec
            print(ex,*[round(rec[m],6) for m in MODELS])
        rel,prior=[np.array([r['balanced'] for r in d if r['exp'] in EXPS and r['rule']==name])
                    for name in ('relative_call','prior_call')]
        consistent=all(metrics[e]['pair']<metrics[e]['ant'] for e in EXPS)
        compress=metrics['equal_mean']['ara']<metrics['equal_mean']['ant'] and all(
            metrics[e]['ara']<=1.01*metrics[e]['pair'] for e in EXPS)
        summary[mode]=dict(relative_balanced_mean=rel.mean(),published_balanced_mean=prior.mean(),
            fixed_direction=bool((rel>.5).all()),
            better_than_published=bool(rel.mean()>prior.mean() and (rel>prior).sum()>=2),
            consistent_added_value=consistent,compression=compress,
            checked_directions=sum(bool(r['from_next_bin']) for r in rows),
            label_disagreements=sum(bool(r['from_next_bin']) and r['from_next_bin']!=r['actual'] for r in rows),
            interval=intervals(rows))
    for name,table in [('events',scored),('scores',scores),('binary',binary),('bands',bands)]:
        save(out/(name+'.csv'),table)
    dump(out/'verdict.json',summary)


if __name__=='__main__':
    grade(Path(sys.argv[1]))
