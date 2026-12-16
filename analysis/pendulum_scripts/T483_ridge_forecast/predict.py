"""T483. Fit with run 1 only. Save test forecasts without opening test velocity."""
from pathlib import Path
from argparse import ArgumentParser
import json,csv,hashlib
import numpy as np
from scipy.io import loadmat

HERE=Path(__file__).resolve().parent
PEN=HERE.parent
DATA=PEN/'data'
FILES=dict(run1='pend_triple.mat',run2='tri2.mat',run3='tri3.mat',
           triple1='TripleDataWithControl_1_Dt_0_0001.mat')
TEST=('run2','run3','triple1')
OLD=PEN/'T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_EVENTS.csv'
MODELS=('self','one','both','phase_only','products')
START=180
H=.02*np.pi
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,rows):
    with path.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
def read(f):
    with f.open(encoding='utf8') as a:
        return list(csv.DictReader(a))
def dump(f,d):
    with f.open('x',encoding='utf8') as w:
        json.dump(d,w,indent=2,allow_nan=False)
        w.write('\n')
def angles(run):
    d=loadmat(DATA/FILES[run],variable_names=['Time','Theta1','Theta2','Theta3'])
    t=d['Time'].ravel()[::10]
    q=np.stack([d[f'Theta{i}'].ravel()[::10] for i in (1,2,3)],axis=1)
    a=(q%(2*np.pi))-np.pi
    assert np.all(np.diff(t)>0) and np.isfinite(a).all() and np.max(abs(np.diff(a,axis=0)))<np.pi
    return t,a
def target_signal(run):
    v=loadmat(DATA/FILES[run],variable_names=['dTheta1'])['dTheta1'].ravel()[::10]
    assert np.isfinite(v).all()
    return abs(v)

def turns(a):
    # Each tuple stores the time stamp of the extreme and the issue index.
    hi=lo=0
    state=0
    out=[]
    for k,x in enumerate(a):
        if state>=0 and x>a[hi]:hi=k
        if state<=0 and x<a[lo]:lo=k
        if state>=0 and a[hi]-x>=H:
            out.append((hi,k))
            state=-1
            lo=k
        elif state<=0 and x-a[lo]>=H:
            out.append((lo,k))
            state=1
            hi=k
    return out

def live(t,a):
    ex=turns(a[:,0])
    rows=[]
    for i in range(1,len(ex)):
        e,k=ex[i]
        if k<START:continue
        span=t[e]-t[ex[i-1][0]]
        rows.append(dict(seq=i,extreme=e,issue=k,issue_s=t[k],
                         clock=max(0,1.5*span-(t[k]-t[e]))))
    return rows,ex

def endpoint(t,speed,k,left,right):
    if right-left<6:return None
    peak=left+1+np.argmax(speed[left+1:right])
    assert peak>k and speed[peak]>0
    return dict(left=left,right=right,peak=peak,delay=t[peak]-t[k],
        phase=(t[peak]-t[left])/(t[right]-t[left]))

def history(t,a,k):
    k=np.asarray(k)[:,None]-np.array([0,80,160])
    assert k.min()>=20
    u=a[k]/np.pi
    v=(a[k]-a[k-20])/((t[k]-t[k-20])[:,:,None]*np.pi*(2*np.pi/1.333))
    p=u*u+v*v
    def cols(*args):
        return np.concatenate(args,axis=1)
    base=cols(p[:,:,0],(u*u-v*v)[:,:,0],(2*u*v)[:,:,0])
    points=[]
    raw=[]
    phases=[]
    for i in (0,1):
        j=i+1
        pi,pj=p[:,:,i],p[:,:,j]
        dot=u[:,:,i]*u[:,:,j]+v[:,:,i]*v[:,:,j]
        cross=u[:,:,i]*v[:,:,j]-v[:,:,i]*u[:,:,j]
        z=cols(pj-pi,2*dot,2*cross)
        raw.append(z)
        s=cols(pi+pj,pi+pj,pi+pj)
        point=np.divide(z,s,out=np.zeros_like(z),where=s>0)
        check=(point.reshape(len(k),3,3)**2).sum(axis=1)
        assert np.allclose(check,((pi+pj)>0).astype(float),atol=1e-10,rtol=1e-10)
        points.append(point)
        d=cols(dot,cross)
        mag=np.sqrt(cols(pi*pj,pi*pj))
        phases.append(np.divide(d,mag,out=np.zeros_like(d),where=mag>0))
    return dict(self=base,one=cols(base,points[0]),both=cols(base,*points),
                phase_only=cols(base,*phases),products=cols(base,*raw))

def train_rows(t,a,y,kind):
    rows=[]
    if kind=='online':
        prev,ex=live(t,a)
        for r in prev:
            j=r['seq']
            if j+2>=len(ex):continue
            e=endpoint(t,y,r['issue'],ex[j+1][0],ex[j+2][0])
            if e:rows.append({**r,**e})
    else:
        # Stop at the end of the run1 section of the old event file.
        with OLD.open(encoding='utf8') as f:
            for r in csv.DictReader(f):
                if r['run']!='run1':break
                if int(r['arm'])!=1:continue
                left,right=int(r['left_index']),int(r['right_index'])
                k=left-50
                if k<START:continue
                e=endpoint(t,y,k,left,right)
                if e:rows.append(dict(issue=k,issue_s=t[k],**e))
    assert len(rows)>20
    return rows

def fit(X,Y):
    models={}
    for key,x in X.items():
        mu=x.mean(axis=0)
        sd=x.std(axis=0)
        sd[sd<1e-10]=1
        z=(x-mu)/sd
        coef=np.linalg.solve(z.T@z+5*np.eye(z.shape[1]),z.T@(Y-Y.mean(axis=0)))
        models[key]=dict(mean=mu.tolist(),sd=sd.tolist(),coef=coef.tolist())
    return dict(n=len(Y),centre=Y.mean(axis=0).tolist(),median_delay=float(np.median(Y[:,1])),models=models)
def apply(model,X):
    pred={}
    for key,c in model['models'].items():
        y=(X[key]-c['mean'])/c['sd']@np.asarray(c['coef'])+model['centre']
        pred[key+'_phase']=np.clip(y[:,0],0,1)
        pred[key+'_delay']=np.maximum(y[:,1],0.)
    return pred

def manifest(out):
    files=[HERE/'PLAN.md',HERE/'predict.py',HERE/'score.py',OLD]+[DATA/f for f in FILES.values()]
    files+=[out/f for f in ['fit.json','training_online.csv','training_archived.csv']]
    for run in TEST:
        files.extend([out/(run+'_forecasts.csv'),out/(run+'_grid.npz')])
    return {p.name:sha(p) for p in files}
def freeze(out):
    out.mkdir(exist_ok=False)
    t,a=angles('run1')
    y=target_signal('run1')
    model={}
    for kind in ('online','archived'):
        rows=train_rows(t,a,y,kind)
        save(out/f'training_{kind}.csv',rows)
        X=history(t,a,[r['issue'] for r in rows])
        Y=np.array([[r['phase'],r['delay']] for r in rows])
        model[kind]=fit(X,Y)
        print('Training',kind,len(rows))
    dump(out/'fit.json',model)
    for run in TEST:
        t,a=angles(run)
        rows,ex=live(t,a)
        pred=apply(model['online'],history(t,a,[r['issue'] for r in rows]))
        for j,r in enumerate(rows):
            r.update({k:v[j] for k,v in pred.items()})
        save(out/(run+'_forecasts.csv'),rows)
        ids=np.arange(START,len(t))
        full=apply(model['archived'],history(t,a,ids))
        np.savez_compressed(out/(run+'_grid.npz'),issue=ids,**full)
        print('Saved',run,len(rows),len(ids),flush=True)
    dump(out/'freeze.json',manifest(out))
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    freeze(p.parse_args().out)
