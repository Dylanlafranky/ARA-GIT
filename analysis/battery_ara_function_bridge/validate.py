"""Separately written T476 validation. Same investigator; not independent replication.
Source DOI 10.35097/1969. Run after frozen forecasts are saved.
"""
from pathlib import Path
import json, hashlib, zipfile, io
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'results'
checks=[]
def check(name,ok,detail=''):
    checks.append({'check':name,'pass':bool(ok),'detail':str(detail)})
def direct_predict(X,y,c,lam,test):
    w=np.array([1/np.sum(c==cc) for cc in c]);w=w/w.sum()
    mean=np.sum(w[:,None]*X,axis=0);std=np.sqrt(np.sum(w[:,None]*(X-mean)**2,axis=0));std[std<1e-12]=1
    A=np.column_stack([np.ones(len(X)),(X-mean)/std]);R=np.diag(np.r_[0,np.repeat(lam,X.shape[1])])
    b=np.linalg.solve(A.T@(w[:,None]*A)+R,A.T@(w*y))
    return np.c_[np.ones(len(test)),(test-mean)/std]@b
def main():
    p=pd.read_csv(OUT/'predictions.csv');d=pd.read_csv(OUT/'development_rows.csv');t=pd.read_csv(OUT/'transfer_rows.csv');a=pd.read_csv(OUT/'training_audit.csv')
    dv=dict(np.load(OUT/'development_features.npz'));tv=dict(np.load(OUT/'transfer_features.npz'))
    code=json.loads((ROOT/'CODE_FREEZE.json').read_text(encoding='utf-8-sig'))
    for f in code['files']:check('frozen '+f['file'],hashlib.sha256((ROOT/f['file']).read_bytes()).hexdigest()==f['sha256'])
    check('development only replicas 1/2',all(c[-1] in '12' for c in d.cell))
    check('transfer only three reserved replicas',set(t.cell)=={'P050_3','P051_3','P052_3'})
    check('disjoint cells',set(d.cell).isdisjoint(set(t.cell)))
    allrows=pd.concat([d,t]);check('independent function predates origin',(allrows.function_timestamp<allrows.origin).all())
    check('future target follows origin',(allrows.target_timestamp>allrows.origin).all())
    check('horizons satisfy freeze',allrows.horizon_days.between(7,70).all())
    check('target days match timestamps',np.allclose(allrows.horizon_days,(allrows.target_timestamp-allrows.origin)/86400))
    check('current function matching within 48h',allrows.function_to_pulse_h.between(0,48).all())
    check('features finite',all(np.isfinite(v).all() for z in [dv,tv] for v in z.values()))
    timing=json.loads((ROOT.parent/'battery_time_preparation/results/nominal_timing.json').read_text());tt=np.array([r['nominal_s'] for r in timing]);W=np.zeros(61)
    for i in range(60):W[i]+=(tt[i+1]-tt[i])/420;W[i+1]+=(tt[i+1]-tt[i])/420
    check('time weights close',np.isclose(W.sum(),1))
    for stage,rows,features in [('development',d,dv),('transfer',t,tv)]:
        wave=pd.read_csv(OUT/f'{stage}_waveforms.csv');geom=pd.read_csv(OUT/f'{stage}_geometry.csv')
        err=[];herr=[]
        for cell,g in geom.groupby('cell'):
            raw=wave[wave.cell==cell].pivot(index='index',columns='seq',values='V').sort_index().to_numpy()
            centered=1000*(raw-raw[:,:1]);coords=centered*np.sqrt(W)
            for _,gr in g.iterrows():
                j=int(gr['index']);v=coords[:j+1];S=sum(np.sqrt(np.sum((v[i]-v[i-1])**2)) for i in range(1,len(v)));D=np.sqrt(np.sum((v[-1]-v[0])**2))
                err.append(abs(gr.R_mV-(S-D)))
            for i,r in rows[rows.cell==cell].iterrows():
                j=int(r['index']);v=coords[j-3:j+1];delta=v[-1]-v[-2];prior=v[-2]-v[-3];n=np.linalg.norm(delta);b=np.linalg.norm(prior);D=np.linalg.norm(v[-1]-v[0]);S=sum(np.linalg.norm(v[k]-v[k-1]) for k in range(1,4))
                expected=np.r_[delta[1:],D,max(0,S-D),n,delta@prior/(n*b) if n*b>1e-15 else 0,float(n*b<=1e-15)]
                herr.append(np.max(abs(expected-features['H'][i])))
                check(stage+' current shape '+cell+' '+str(j),np.allclose(features['C'][i,:60],coords[j,1:],atol=1e-10))
        check(stage+' full path arithmetic',max(err)<1e-9,max(err));check(stage+' H independently reconstructed',max(herr)<1e-9,max(herr))
    with zipfile.ZipFile(ROOT/'sources/cell_eocv2.zip') as z:
        for cell,g in allrows.groupby('cell'):
            member=next(n for n in z.namelist() if f'_{cell}_' in n and n.endswith('.csv'))
            raw=pd.read_csv(io.BytesIO(z.read(member)),sep=';')
            for col,ts in [('current_E_Wh','function_timestamp'),('target_E_Wh','target_timestamp')]:
                dif=[]
                for _,r in g.iterrows():
                    rr=raw[np.isclose(raw.timestamp_s,r[ts],rtol=0,atol=.001)&raw.cyc_charged.eq(0)&raw.cyc_condition.eq(2)]
                    if len(rr)!=1:dif.append(np.inf)
                    else:dif.append(abs(r[col]+rr.delta_e_dischg_Wh.iloc[0]))
                check(cell+' raw source '+col,max(dif)<1e-9,max(dif))
    for _,r in a[a.eligible].iterrows():
        pool=d[d.target_timestamp<r.origin]
        check('causal training '+r.cell+' '+str(int(r['index'])),len(pool)==r.training_rows and pool.cell.nunique()==r.training_cells and abs(pool.target_timestamp.max()-r.latest_training_target)<.001)
    comb=p[p.model=='combined'].sort_values('origin')
    for _,row in pd.concat([comb.head(1),comb.tail(1)]).iterrows():
        keep=(d.target_timestamp<row.origin).to_numpy();ix=t.index[(t.cell==row.cell)&(t['index']==row['index'])][0]
        X=np.c_[dv['C'],dv['H'],dv['F']];T=np.c_[tv['C'],tv['H'],tv['F']]
        pred=direct_predict(X[keep],d.target_E_Wh.to_numpy()[keep],d.cell.to_numpy()[keep],row['lambda'],T[ix:ix+1])[0]
        check('independent model '+row.cell+' '+str(int(row['index'])),abs(pred-row.prediction_Wh)<1e-8,abs(pred-row.prediction_Wh))
    scores=pd.read_csv(OUT/'cell_scores.csv');macro=pd.read_csv(OUT/'model_scores.csv')
    for model,g in p.groupby('model'):
        vals=[]
        for cell,z in g.groupby('cell'):
            e=np.sqrt(sum((z.prediction_Wh-z.target_E_Wh)**2)/len(z));saved=scores[(scores.cell==cell)&(scores.model==model)].rmse.iloc[0];check('score '+model+' '+cell,abs(e-saved)<1e-10);vals.append(e)
        check('equal cell macro '+model,abs(np.mean(vals)-macro[macro.model==model].macro_rmse.iloc[0])<1e-10)
    sets=[set(zip(g.cell,g['index'])) for _,g in p.groupby('model')];check('models use identical origins',all(s==sets[0] for s in sets))
    sh=p[p.model.str.startswith('target_shuffle')];check('five fixed shuffle controls',sh.model.nunique()==5)
    check('forecast values finite',np.isfinite(p.prediction_Wh).all())
    result={'passed':sum(r['pass'] for r in checks),'total':len(checks),'all_passed':all(r['pass'] for r in checks),'checks':checks,'replication':'Separate arithmetic code by the same agent. Not independent physical replication.'}
    (OUT/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))
    for r in checks:
        if not r['pass']:print(r)
    assert result['all_passed']
if __name__=='__main__':main()
