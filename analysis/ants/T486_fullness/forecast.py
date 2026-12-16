"""Compute three-class probabilities with one full experiment omitted per fit."""
import csv, json, sys
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, logsumexp
from fetch import FILE, verify

HERE=Path(__file__).resolve().parent
CLASSES=('outward','stay','inward')
MODES=('all','strict','no_history')
MODELS=('ant','pair','ara','difference','restored')
EXPS=('A','B','C')


def read(f):
    with f.open(encoding='utf-8-sig',newline='') as fd:
        return list(csv.DictReader(fd))


def save(f,rows):
    with f.open('x',encoding='utf-8',newline='') as fd:
        w=csv.DictWriter(fd,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def dump(f,data):
    with f.open('x',encoding='utf-8') as fd:
        json.dump(data,fd,indent=2,allow_nan=False)
        fd.write('\n')


def prepare():
    verify(FILE.read_bytes())
    rows=read(FILE)
    items=[]
    labels=[]
    for n,r in enumerate(rows,1):
        f=float(r["Forager's Crop after Interaction"])
        c=float(r['Colony State'])
        assert f>=0 and c>=0 and f+c>0
        items.append(dict(row=n,exp=r['Experiment'],ant=int(r['Forager ID']),trip=int(r['Trip number']),
                          step=int(r['Number of Interaction']),time=float(r['Time [sec]']),
                          loc=int(r['Location bin']),dist=float(r['Distance from entrance']),
                          F=f,C=c,x=2*f/(f+c),S=f+c))
        labels.append(CLASSES.index(r['Step direction']))
    order=sorted(items,key=lambda r:(r['exp'],r['ant'],r['trip'],r['step']))
    last={}
    bad=set()
    for r in order:
        key=(r['exp'],r['ant'],r['trip'])
        old=last.get(key)
        r['history']='missing'
        r['time_flag']='first'
        if old is not None:
            assert old['step']+1==r['step']
            r['time_flag']='later' if r['time']>old['time'] else 'tie' if r['time']==old['time'] else 'back'
            if r['time_flag']!='later':
                bad.add(key)
            if key not in bad:
                r['history']=CLASSES[1+int(np.sign(r['loc']-old['loc']))]
        last[key]=r
    for r in items:
        r['strict_ok']=int((r['exp'],r['ant'],r['trip']) not in bad)
        r['relative_call']='inward' if r['F']>r['C'] else 'outward' if r['F']<r['C'] else 'tie'
        r['prior_call']='inward' if r['F']>.45 else 'outward'
    assert len(bad)==32 and len(items)==896
    return items,np.array(labels)


def design(items,history=True):
    def arr(k):
        return np.asarray([r[k] for r in items])
    f,c=arr('F'),arr('C')
    loc,t=arr('loc'),arr('time')/3600
    ctx=[loc,loc**2,arr('dist')-loc,t,t*t]
    if history:
        ctx.extend([arr('history')==v for v in ('inward','outward','missing')])
    def cols(u,v=None):
        extra=[u,u*u] if v is None else [u,v,u*u,u*v,v*v]
        return np.column_stack(ctx+extra)
    return dict(ant=cols(f),pair=cols(f,c),ara=cols(arr('x')-1),
                difference=cols(f-c),restored=cols(arr('x')-1,arr('S')))


def fit(x,y,q):
    mu,sigma=x.mean(0),x.std(0)
    sigma[sigma<1e-12]=1.
    z=np.column_stack([np.ones(len(x)),(x-mu)/sigma])
    test=np.column_stack([np.ones(len(q)),(q-mu)/sigma])
    onehot=np.eye(3)[y]
    def fgrad(flat):
        a=flat.reshape(z.shape[1],3)
        logits=z@a
        reg=a.copy()
        reg[0]=0
        loss=logsumexp(logits,axis=1).sum()-(logits*onehot).sum()+2.5*(reg*reg).sum()
        grad=z.T@(softmax(logits,axis=1)-onehot)+5*reg
        return loss,grad.ravel()
    res=minimize(fgrad,np.zeros(z.shape[1]*3),jac=True,method='L-BFGS-B',
                 options=dict(maxiter=2000,gtol=1e-9,ftol=1e-15,maxls=60))
    gradient=float(np.max(abs(res.jac)))
    assert res.success and gradient<.0001, (res.message,gradient)
    a=res.x.reshape(z.shape[1],3)
    return softmax(test@a,axis=1),dict(training=len(z),test=len(q),gradient=gradient,
                                      mean=mu.tolist(),sd=sigma.tolist(),coef=a.tolist())


def manifest(out):
    files=[FILE,*[HERE/n for n in ('PLAN.md','fetch.py','forecast.py','grade.py')],
           *[out/n for n in ('inputs.csv','fits.json','probabilities.csv')]]
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in files}


def generate(out):
    items,y=prepare()
    testset=np.array([r['exp'] for r in items])
    prob_rows=[]
    fits={}
    for mode in MODES:
        features=design(items,mode!='no_history')
        include=np.array([r['strict_ok']==1 or mode!='strict' for r in items])
        for ex in EXPS:
            train=include&(testset!=ex)
            test=include&(testset==ex)
            assert not (train&test).any()
            outrows=[dict(mode=mode,row=i+1,held=ex) for i in np.flatnonzero(test)]
            for m in MODELS:
                p,pars=fit(features[m][train],y[train],features[m][test])
                fits['/'.join([mode,ex,m])]=pars
                for r,v in zip(outrows,p):
                    for j,s in enumerate(CLASSES):
                        r[m+'_'+s]=v[j]
            prob_rows.extend(outrows)
            print(mode,ex,'train',sum(train),'held',sum(test))
    out.mkdir(exist_ok=False)
    save(out/'inputs.csv',items)
    save(out/'probabilities.csv',prob_rows)
    dump(out/'fits.json',fits)
    dump(out/'freeze.json',manifest(out))
    print('Digest',sha256((out/'freeze.json').read_bytes()).hexdigest())


if __name__=='__main__':
    generate(Path(sys.argv[1]))
