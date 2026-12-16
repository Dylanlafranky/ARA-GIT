"""T476 frozen prospective readout, DOI 10.35097/1969 (2026-09-09).
Only six development cells fit models. Every training target predates forecast.
"""
from pathlib import Path
import itertools, json, hashlib, datetime
import numpy as np
import pandas as pd
from extract import ROOT, OUT, DEV, TEST, parts, hblock, dump, records
LAMBDAS=[100.,10.,1.,.1,.01]
MODEL_BLOCKS={'current':['C'],'history':['C','H'],'function':['C','F'],'combined':['C','H','F'],'raw_history':['C','W','F'],'wrong_order':['C','Hr','F']}
SEEDS=[47601,47602,47603,47604,47605]
def wt(cells):
    unique,counts=np.unique(cells,return_counts=True); counts=dict(zip(unique,counts))
    return np.array([1/counts[c]/len(unique) for c in cells])
def fit(X,y,cells,lam):
    w=wt(cells); mx=w@X; my=w@y
    sd=np.sqrt(w@((X-mx)**2));sd[sd<1e-12]=1.
    Z=(X-mx)/sd; B=Z*np.sqrt(w)[:,None]; a=(y-my)*np.sqrt(w)
    if B.shape[1]<=B.shape[0]: beta=np.linalg.solve(B.T@B+lam*np.eye(B.shape[1]),B.T@a)
    else:beta=B.T@np.linalg.solve(B@B.T+lam*np.eye(B.shape[0]),a)
    return mx,sd,my,beta
def predict(model,X):
    mx,sd,my,beta=model;return my+((X-mx)/sd)@beta
def choose(X,y,cells):
    candidates=[]
    for lam in LAMBDAS:
        scores=[]
        for c in sorted(set(cells)):
            val=cells==c;train=~val
            m=fit(X[train],y[train],cells[train],lam)
            scores.append(float(np.sqrt(np.mean((predict(m,X[val])-y[val])**2))))
        candidates.append((float(np.mean(scores)),lam))
    best=min(x[0] for x in candidates)
    return max(l for e,l in candidates if e<=best+1e-12),candidates
def synthetic():
    tests=[]
    def check(name,value):tests.append({'check':name,'pass':bool(value)});assert value,name
    x=np.array([[0,0],[1,2],[2,4],[3,6]],float)
    check('straight zero excess',parts(x)[2]<1e-12)
    check('return positive excess',np.isclose(parts(np.array([[0,0],[1,0],[0,0]],float))[2],2))
    z=np.random.default_rng(476).normal(size=(25,6))
    check('reversal invariance',np.allclose(parts(z),parts(z[::-1])))
    check('noise produces excess without latent change',parts(z)[2]>0)
    rng=np.random.default_rng(123);xx=rng.normal(size=(40,6));yy=rng.normal(size=40);cs=np.array(['a']*10+['b']*30)
    m=fit(xx,yy,cs,.1);w=wt(cs);mx=w@xx;sd=np.sqrt(w@((xx-mx)**2));Z=np.c_[np.ones(40),(xx-mx)/sd]
    reg=np.diag([0]+[.1]*6);direct=np.linalg.solve(Z.T@(w[:,None]*Z)+reg,Z.T@(w*yy))
    check('ridge independent augmented normal equations',np.allclose(predict(m,xx),Z@direct,atol=1e-12))
    xx2=np.r_[xx,np.ones((4,6))*1e8];yy2=np.r_[yy,[1e8]*4];times=np.arange(44)
    keep=times<40;m2=fit(xx2[keep],yy2[keep],np.r_[cs,['z']*4][keep],.1)
    check('future training rows do not alter fit',np.allclose(predict(m,xx),predict(m2,xx)))
    state=rng.normal(size=(8,61));h=hblock(state[:4]);state[4:]=1e8
    check('future waveform prefix invariance',np.array_equal(h,hblock(state[:4])))
    # Null probe: random independent targets contain no planted history signal.
    a=rng.normal(size=(300,6));b=rng.normal(size=300);labels=np.array(['a']*100+['b']*100+['c']*100)
    null_model=fit(a[:200],b[:200],labels[:200],10)
    null_r2=1-np.mean((predict(null_model,a[200:])-b[200:])**2)/np.var(b[200:])
    check('independent random target gives no strong false recovery',null_r2<.1)
    dump(OUT/'synthetic_checks.json',{'checks':tests,'null_holdout_r2':float(null_r2),'interpretation':'instrument checks only; no real-world evidence'})
    print('synthetic checks',len(tests),'passed')
def score(p):
    out=[]
    for (model,cell),g in p.groupby(['model','cell']):
        err=g.prediction_Wh-g.target_E_Wh
        out.append({'model':model,'cell':cell,'n':len(g),'rmse':float(np.sqrt(np.mean(err**2))),'mae':float(abs(err).mean()),'bias':float(err.mean()),'direction_accuracy':float((np.sign(g.prediction_Wh-g.current_E_Wh)==np.sign(g.target_E_Wh-g.current_E_Wh)).mean())})
    return pd.DataFrame(out)
def main():
    OUT.mkdir(exist_ok=True);synthetic()
    df=pd.read_csv(OUT/'development_rows.csv');tf=pd.read_csv(OUT/'transfer_rows.csv')
    dv=dict(np.load(OUT/'development_features.npz'));tv=dict(np.load(OUT/'transfer_features.npz'))
    assert set(df.cell)==set(DEV) and set(tf.cell)==set(TEST)
    matrices={m:(np.column_stack([dv[b] for b in blocks]),np.column_stack([tv[b] for b in blocks])) for m,blocks in MODEL_BLOCKS.items()}
    y=df.target_E_Wh.to_numpy();cs=df.cell.to_numpy();preds=[];audit=[];cvrows=[];cache={}
    for k,row in tf.sort_values('origin').iterrows():
        keep=df.target_timestamp.to_numpy()<row.origin
        n=int(keep.sum());nc=len(set(cs[keep]));a={'cell':row.cell,'index':int(row['index']),'origin':row.origin,'training_rows':n,'training_cells':nc,'latest_training_target':float(df.loc[keep,'target_timestamp'].max()) if n else None,'eligible':n>=20 and nc>=4}
        audit.append(a)
        if not a['eligible']:continue
        base={'cell':row.cell,'index':int(row['index']),'origin':row.origin,'target_timestamp':row.target_timestamp,'day':row.day,'target_E_Wh':row.target_E_Wh,'current_E_Wh':row.current_E_Wh,'horizon_days':row.horizon_days,'training_rows':n}
        for model,(X,T) in matrices.items():
            key=(model,tuple(np.flatnonzero(keep)))
            if key not in cache:
                lam,cv=choose(X[keep],y[keep],cs[keep]);fitmodel=fit(X[keep],y[keep],cs[keep],lam);cache[key]=(fitmodel,lam,cv)
            m,lam,cv=cache[key]
            preds.append({**base,'model':model,'prediction_Wh':float(predict(m,T[k:k+1])[0]),'lambda':lam})
            for error,l in cv:cvrows.append({'cell':row.cell,'index':int(row['index']),'model':model,'lambda':l,'cv_macro_rmse':error,'chosen':lam==l})
            if model=='combined':
                for seed in SEEDS:
                    yy=y[keep].copy();cc=cs[keep];rng=np.random.default_rng(seed)
                    for c in sorted(set(cc)):yy[cc==c]=rng.permutation(yy[cc==c])
                    mm=fit(X[keep],yy,cc,lam)
                    preds.append({**base,'model':f'target_shuffle_{seed}','prediction_Wh':float(predict(mm,T[k:k+1])[0]),'lambda':lam})
        preds += [{**base,'model':'persistence','prediction_Wh':row.current_E_Wh,'lambda':None},{**base,'model':'function_trend','prediction_Wh':row.trend_Wh,'lambda':None}]
        print('forecast',row.cell,int(row['index']),n,'past development targets',flush=True)
    p=pd.DataFrame(preds);pd.DataFrame(audit).to_csv(OUT/'training_audit.csv',index=False);pd.DataFrame(cvrows).to_csv(OUT/'penalty_selection.csv',index=False)
    p.to_csv(OUT/'predictions.csv',index=False)
    if p.empty:dump(OUT/'summary.json',{'verdict':'INCONCLUSIVE','reason':'no origin meets frozen training minimum'});return
    sc=score(p);sc.to_csv(OUT/'cell_scores.csv',index=False)
    macro=sc.groupby('model').agg(macro_rmse=('rmse','mean'),macro_mae=('mae','mean'),macro_bias=('bias','mean'),cells=('cell','nunique'),forecasts=('n','sum')).reset_index()
    macro.to_csv(OUT/'model_scores.csv',index=False);mp=macro.set_index('model').macro_rmse.to_dict()
    counts=sc[sc.model=='combined'].set_index('cell').n.to_dict();measurement=all(counts.get(c,0)>=6 for c in TEST)
    comparisons=[];boot=[];combined=sc[sc.model=='combined'].set_index('cell').rmse
    for rival in ['history','function','persistence','function_trend','raw_history','wrong_order']:
        rr=sc[sc.model==rival].set_index('cell').rmse
        gain=100*(1-mp['combined']/mp[rival]);wins=int((combined<rr).sum())
        gains=[]
        for sample in itertools.product(TEST,repeat=3):
            if all(c in combined.index and c in rr.index for c in sample):
                value=100*(1-combined.loc[list(sample)].mean()/rr.loc[list(sample)].mean());gains.append(value);boot.append({'rival':rival,'sample':','.join(sample),'gain_percent':value})
        comparisons.append({'rival':rival,'gain_percent':gain,'cell_wins':wins,'resample_p025':float(np.quantile(gains,.025)) if gains else None,'resample_p975':float(np.quantile(gains,.975)) if gains else None,'pass':bool(gain>=5 and wins>=2) if rival in ['history','function','persistence','function_trend'] else bool(gain>=-2) if rival=='raw_history' else bool(gain>1e-8)})
    pd.DataFrame(comparisons).to_csv(OUT/'comparisons.csv',index=False);pd.DataFrame(boot).to_csv(OUT/'cell_resampling.csv',index=False)
    halves=[]
    for (m,c),g in p.groupby(['model','cell']):
        g=g.sort_values('origin');half=len(g)//2
        for label,z in [('early',g.iloc[:half]),('late',g.iloc[half:])]:
            if len(z):halves.append({'model':m,'cell':c,'half':label,'n':len(z),'rmse':float(np.sqrt(np.mean((z.prediction_Wh-z.target_E_Wh)**2)))})
    pd.DataFrame(halves).to_csv(OUT/'split_half_scores.csv',index=False)
    summary={'test':'T476','measurement_gate':measurement,'counts':counts,'verdict':'INCONCLUSIVE' if not measurement else 'SUGGESTIVE' if all(c['pass'] for c in comparisons) else 'NOT SUPPORTED','model_scores':records(macro),'comparisons':comparisons,'outside_0_16_Wh':int(((p.prediction_Wh<0)|(p.prediction_Wh>16)).sum()),'scope':'three reserved cells; same investigator; no physical Time/Parent B identification'}
    dump(OUT/'summary.json',summary)
    files=['extract.py','forecast.py','FROZEN_PROTOCOL_T476.md']
    dump(OUT/'run_manifest.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'numpy':np.__version__,'pandas':pd.__version__,'files':[{'file':f,'sha256':hashlib.sha256((ROOT/f).read_bytes()).hexdigest()} for f in files]})
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    import sys
    if '--synthetic-only' in sys.argv:OUT.mkdir(exist_ok=True);synthetic()
    else:main()
