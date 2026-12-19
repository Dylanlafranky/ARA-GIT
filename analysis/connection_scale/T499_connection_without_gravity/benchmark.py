"""T499 additional comparisons. Fit grade templates on development cycles only."""
from zipfile import ZipFile
import argparse

import numpy as np
from measure import RIG
import followup


def reports():
    r=followup.read("rig_cycles")
    ix=np.array([int(row["cycle"])-1 for row in r])
    use=set(ix)
    labels=np.array([int(row["valve"]) for row in r])
    classes=np.unique(labels)
    def column(k):
        return np.array([float(row[k]) for row in r])
    with ZipFile(RIG) as z:
        def pressure(name):
            with z.open(name+".txt") as f:
                return np.stack([np.fromstring(line,sep=" ") for j,line in enumerate(f) if j in use])
        p,q=pressure("PS1"),pressure("PS2")
    assert p.shape==q.shape==(1449,6000) and min(p.min(),q.min())==0
    # Calculate V independently from the complement of the product.
    v=(1-4*p*q/(p+q)**2).mean(1)
    assert max(abs(v-column("V")))<1e-10
    def profile(x):
        h=x.reshape(len(x),12,500)
        return np.hstack([h.mean(2),h.std(2)])
    a,b=profile(p),profile(q)
    prev=RIG.parent/"h1_pressure_features.npz"
    if prev.exists():
        with np.load(prev) as h1:
            for data,name in [(a,"PS1"),(b,"PS2")]:
                assert np.allclose(data[:,:12],h1[name][ix,:12],rtol=1e-6,atol=1e-6)
    print("Checked means against H1" if prev.exists() else "Optional H1 cache absent, profiles computed from original pressures")
    features={"V":v,"raw_gap":column("abs_gap"),
        "mean_relative_gap":np.mean(np.abs(p-q)/(p+q),axis=1),
        "rms_gap":np.sqrt(np.mean((p-q)**2,axis=1)),
        "relative_gap_of_means":np.abs((p.mean(1)-q.mean(1))/(p.mean(1)+q.mean(1))),
        "V_5sec":column("V_5sec"),"V_30s_shift":column("V_30s_shift"),
        "profile_24":np.hstack([a[:,:12],b[:,:12]]),"profile_48":np.hstack([a,b])}
    folds=[]
    detail=[]
    for by in ["cooler","pump","acc","forward"]:
        group=column("cooler" if by=="forward" else by)
        for held in np.unique(group):
            train=(group<held) if by=="forward" else (group!=held)
            test=(group==held)
            if not train.any():
                continue
            if by=="forward":
                assert ix[train].max()<ix[test].min()
            for name, values in features.items():
                X=values.reshape(len(group),-1)
                templates=np.stack([np.median(X[train & (labels==k)],axis=0) for k in classes])
                distances=np.linalg.norm(X[test,None,:]-templates[None,:,:],axis=2)
                y=labels[test]
                pred=classes[distances.argmin(axis=1)]
                assert not np.any((distances==distances.min(1,keepdims=True)).sum(1)>1)
                rate=np.array([np.mean(pred[y==k]==k) for k in classes])
                folds.append(dict(by=by,held=int(held),feature=name,n=int(sum(test)),
                                  dimensions=X.shape[1],score=rate.mean()))
                if by in ("forward","cooler","pump") and name=="V":
                    for i,k,g in zip(ix[test],y,pred):
                        detail.append(dict(by=by,held=int(held),cycle=i+1,actual=k,predicted=g))
    summary=[]
    for name in features:
        summary.append(dict(measure=name,**{by:np.mean([e["score"] for e in folds if e["by"]==by and e["feature"]==name])
                              for by in ("cooler","pump","acc","forward")}))
    followup.save("benchmark_folds",folds)
    followup.save("benchmark_summary",summary)
    followup.save("valve_predictions",detail)
    for r in summary:
        print(r["measure"],*[round(100*r[k],2) for k in ("cooler","pump","acc","forward")])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    followup.write=parser.parse_args().write
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    reports()
