"""T476 frozen data adapter; source DOI 10.35097/1969, acquired 2026-09-09.
Run --stage development before --stage transfer. No EIS or other cells opened.
"""
from pathlib import Path
import argparse, hashlib, io, json, zipfile, runpy, datetime
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
PREV=ROOT.parent/'battery_time_preparation'
OUT=ROOT/'results'
DEV=[f'P{p:03d}_{r}' for p in (50,51,52) for r in (1,2)]
TEST=[f'P{p:03d}_3' for p in (50,51,52)]
def dump(p,x): p.write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf-8')
def records(x): return json.loads(x.to_json(orient='records'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def weights(t): return np.r_[np.diff(t)[0]/2,(t[2:]-t[:-2])/2,np.diff(t)[-1]/2]/210
def parts(x):
    steps=np.linalg.norm(np.diff(x,axis=0),axis=1)
    D=float(np.linalg.norm(x[-1]-x[0])); S=float(steps.sum())
    return S,D,max(0.,S-D)
def hblock(window):
    delta=window[-1]-window[-2]; prior=window[-2]-window[-3]
    a,b=np.linalg.norm(delta),np.linalg.norm(prior)
    cos=float(delta@prior/(a*b)) if a*b>1e-15 else 0.
    S,D,R=parts(window)
    return np.r_[delta[1:],D,R,a,cos,float(a*b<=1e-15)]
def member(archive,cell,kind,manifest):
    names=[n for n in archive.namelist() if f'_{cell}_' in n and n.endswith('.csv')]
    assert len(names)==1,(kind,cell,names)
    raw=archive.read(names[0]); manifest.append({'cell':cell,'kind':kind,'member':names[0],'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
    return pd.read_csv(io.BytesIO(raw),sep=';')
def pulse_rows(d,cell,t):
    d=d[(d.soc_nom==50)&(d.is_rt==1)&(d.cyc_charged==1)]
    rows=[]; ledger=[]; curves=[]; currents=[]
    for block,g in d.groupby('sd_block_id',sort=False):
        g=g.sort_values('seq_nr',kind='stable'); bad=[]
        if len(g)!=61 or not np.array_equal(g.seq_nr,np.arange(61)): bad.append('sequence')
        if not np.isfinite(g[['v_raw_V','i_raw_A','timestamp_s','t_avg_degC']]).all().all(): bad.append('nonfinite')
        if not g.v_raw_V.between(0,4.3).all() or not g.i_raw_A.abs().le(1.2).all(): bad.append('signal_range')
        if not g.t_avg_degC.between(24,26).all(): bad.append('temperature')
        entry={'cell':cell,'block':int(block),'timestamp':float(g.timestamp_s.iloc[0]),'rows':len(g),'eligible':not bad,'reason':';'.join(bad) or 'eligible'}
        ledger.append(entry)
        if bad: continue
        v=g.v_raw_V.to_numpy(float); i=g.i_raw_A.to_numpy(float)
        for lo,hi,sign in [(1,10,1),(10,19,-1),(19,28,0),(28,39,1),(39,50,-1),(50,61,0)]:
            assert (sign*np.median(i[lo:hi])>.8) if sign else abs(np.median(i[lo:hi]))<.05,(cell,block,'polarity')
        rows.append({**entry,'origin':max(float(g.timestamp_s.max()),entry['timestamp']+210),'baseline_V':v[0],'temperature_C':float(g.t_avg_degC.mean())})
        curves.append(v); currents.append(i)
    order=np.argsort([r['timestamp'] for r in rows])
    return pd.DataFrame([rows[k] for k in order]),np.array(curves)[order],np.array(currents)[order],ledger
def functions(d,cell):
    selected=d[(d.cyc_condition==2)&(d.cyc_charged==0)].copy()
    ledger=[]; good=[]
    for idx,r in selected.iterrows():
        bad=[]
        fields=['timestamp_s','v_max_target_V','v_min_target_V','i_dischg_min_A','i_dischg_cutoff_A','delta_e_dischg_Wh','delta_q_dischg_Ah','cyc_duration_s','t_start_degC','t_end_degC','num_cycles_op']
        if not np.isfinite(r[fields].to_numpy(float)).all():bad.append('nonfinite')
        if abs(r.v_max_target_V-4.2)>.010001 or abs(r.v_min_target_V-2.5)>.010001:bad.append('voltage_limits')
        if abs(r.i_dischg_min_A+1)>.020001 or abs(r.i_dischg_cutoff_A+.15)>.010001:bad.append('current_settings')
        E=-float(r.delta_e_dischg_Wh); Q=-float(r.delta_q_dischg_Ah)
        if not 0<E<=16 or not 0<Q<=3.6:bad.append('energy_charge_range')
        if not 0<r.cyc_duration_s<=14400:bad.append('duration')
        if not 24<=r.t_start_degC<=28 or not 24<=r.t_end_degC<=28:bad.append('temperature')
        if int(r.timestamp_origin) not in (1,2,3,4):bad.append('timestamp_origin')
        rr={'cell':cell,'block':int(r.sd_block_id),'timestamp':float(r.timestamp_s),'E_Wh':E,'Q_Ah':Q,'cycles':float(r.num_cycles_op),'checkup_count':int(r.num_cycles_checkup),'start_T':float(r.t_start_degC),'end_T':float(r.t_end_degC),'duration_s':float(r.cyc_duration_s),'timestamp_origin':int(r.timestamp_origin),'eligible':not bad,'reason':';'.join(bad) or 'eligible'}
        ledger.append(rr)
        if not bad:good.append(rr)
    f=pd.DataFrame(good).sort_values('timestamp').reset_index(drop=True) if good else pd.DataFrame(columns=['timestamp','block'])
    if len(f):
        f=f.drop_duplicates()
        assert not f.duplicated(['timestamp']).any() and not f.duplicated(['block']).any(),(cell,'conflicting function duplicates')
    return f,ledger
def main(stage):
    OUT.mkdir(exist_ok=True)
    if not (PREV/'sources/cell_plsv2.zip').exists():runpy.run_path(str(PREV/'fetch_sources.py'),run_name='__main__')
    if not (ROOT/'sources/cell_eocv2.zip').exists():runpy.run_path(str(ROOT/'fetch_source.py'),run_name='__main__')
    if stage=='transfer':
        frozen=json.loads((ROOT/'CODE_FREEZE.json').read_text(encoding='utf-8-sig'))
        for x in frozen['files']:assert sha(ROOT/x['file'])==x['sha256'],x['file']
        assert (OUT/'development_rows.csv').exists()
    cells=DEV if stage=='development' else TEST
    times=np.array([r['nominal_s'] for r in json.loads((PREV/'results/nominal_timing.json').read_text())])
    w=weights(times); assert len(times)==61 and np.isclose(w.sum(),1)
    config=json.loads((PREV/'sources/cell_config.json').read_text())
    manifests=[]; qa=[]; fq=[]; geom=[]; waves=[]; joined=[]; joins=[]; vectors=[]; functions_all=[]
    with zipfile.ZipFile(PREV/'sources/cell_plsv2.zip') as pz,zipfile.ZipFile(ROOT/'sources/cell_eocv2.zip') as ez:
      for cell in cells:
        p,v,cur,pa=pulse_rows(member(pz,cell,'pulse',manifests),cell,times);qa+=pa
        f,fa=functions(member(ez,cell,'full_discharge',manifests),cell);fq+=fa;functions_all+=records(f)
        assert len(p)>0,(cell,'no eligible pulses')
        cfg=next(c for c in config if int(c['parameter_id'])==int(cell[1:4]) and int(c['parameter_nr'])==int(cell[-1]))
        X=1000*(v-v[:,:1])*np.sqrt(w); seen=set()
        for j,r in p.iterrows():
            gaps=np.diff(p.timestamp.iloc[max(0,j-3):j+1].to_numpy())/86400
            S,D,R=parts(X[:j+1]);window=X[max(0,j-3):j+1];ls,ld,lr=parts(window)
            gx={'cell':cell,'index':j,'block':int(r.block),'timestamp':r.timestamp,'origin':r.origin,'day':(r.timestamp-p.timestamp.iloc[0])/86400,'S_mV':S,'D_mV':D,'R_mV':R,'local_S_mV':ls if j>=3 else None,'local_D_mV':ld if j>=3 else None,'local_R_mV':lr if j>=3 else None,'baseline_V':r.baseline_V,'temperature_C':r.temperature_C,'response_1s_mV':1000*(v[j,7]-v[j,0]),'response_10s_mV':1000*(v[j,9]-v[j,0]),'gap_days':gaps[-1] if len(gaps) else None,'input_step_mA':float(np.linalg.norm((cur[j]-cur[j-1])*np.sqrt(w))*1000) if j else None}
            geom.append(gx)
            for k in range(61): waves.append({'cell':cell,'index':j,'block':int(r.block),'seq':k,'t_s':times[k],'V':v[j,k],'I':cur[j,k],'response_mV':1000*(v[j,k]-v[j,0]),'X':X[j,k],'signed_change_mV':1000*((v[j,k]-v[j,0])-(v[j-1,k]-v[j-1,0])) if j else None})
            before=f[(f.timestamp<r.timestamp)&(f.timestamp>=r.timestamp-48*3600)]
            reason='eligible'; row={'cell':cell,'block':int(r.block),'origin':r.origin,'reason':''}
            if before.empty:reason='no_current_function_within_48h'
            else:
                current=before.iloc[-1]; fi=f.index[f.timestamp==current.timestamp][0]
                if current.block in seen:reason='duplicate_pulse_for_current_function'
                seen.add(current.block)
                after=f[f.timestamp>r.origin]
                if reason=='eligible' and after.empty:reason='no_next_function'
                if reason=='eligible':
                    target=after.iloc[0]; horizon=(target.timestamp-r.origin)/86400
                    if not 7<=horizon<=70:reason='target_gap_outside_7_70_days'
                if reason=='eligible' and j<3:reason='fewer_than_four_pulses'
                if reason=='eligible' and fi<1:reason='no_previous_function'
            row['reason']=reason;joins.append(row)
            if reason!='eligible':continue
            prior=f.iloc[fi-1]; fgaps=np.diff(f.timestamp.iloc[max(0,fi-3):fi+1].to_numpy())/86400
            predtrend=current.E_Wh+(current.E_Wh-prior.E_Wh)/fgaps[-1]*np.median(fgaps)
            C=np.r_[X[j,1:],r.baseline_V,r.temperature_C,float(cfg['age_chg_rate']),gx['day'],j,float(current.cycles),gaps]
            H=hblock(window); Hr=hblock(np.vstack([window[:3][::-1],window[3]]))
            W=np.r_[X[j-3:j,1:].ravel(),(r.timestamp-p.timestamp.iloc[j-3:j].to_numpy())/86400]
            F=np.array([current.E_Wh]); vectors.append({'C':C,'H':H,'Hr':Hr,'W':W,'F':F})
            joined.append({**gx,'origin':r.origin,'function_timestamp':current.timestamp,'current_E_Wh':current.E_Wh,'current_Q_Ah':current.Q_Ah,'previous_E_Wh':prior.E_Wh,'previous_function_timestamp':prior.timestamp,'target_timestamp':target.timestamp,'target_E_Wh':target.E_Wh,'target_Q_Ah':target.Q_Ah,'horizon_days':horizon,'function_to_pulse_h':(r.timestamp-current.timestamp)/3600,'trend_Wh':predtrend,'stage':stage})
    for name,data in [('pulse_quality',qa),('function_quality',fq),('geometry',geom),('waveforms',waves),('functions',functions_all),('join_quality',joins),('rows',joined)]:pd.DataFrame(data).to_csv(OUT/f'{stage}_{name}.csv',index=False)
    if vectors:np.savez_compressed(OUT/f'{stage}_features.npz',**{key:np.array([v[key] for v in vectors]) for key in ['C','H','Hr','W','F']})
    dump(OUT/f'{stage}_source_manifest.json',{'stage':stage,'opened_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'members':manifests,'EOC_archive_sha256':sha(ROOT/'sources/cell_eocv2.zip'),'pulse_archive_sha256':sha(PREV/'sources/cell_plsv2.zip'),'script_sha256':sha(Path(__file__)),'protocol_sha256':sha(ROOT/'FROZEN_PROTOCOL_T476.md')})
    summary={'stage':stage,'cells':cells,'pulse_reasons':records(pd.DataFrame(qa).groupby('reason').size().rename('n').reset_index()),'function_reasons':records(pd.DataFrame(fq).groupby('reason').size().rename('n').reset_index()),'joins':records(pd.DataFrame(joins).groupby(['cell','reason']).size().rename('n').reset_index()),'pairs':len(joined)}
    dump(OUT/f'{stage}_extraction_summary.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['development','transfer'],required=True);main(ap.parse_args().stage)
