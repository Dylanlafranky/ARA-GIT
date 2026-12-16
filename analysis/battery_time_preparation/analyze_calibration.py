"""Approved descriptive battery calibration. No EOC/capacity outcomes or held-out cells are read.
Run with Python 3 + numpy, pandas, openpyxl. Sources: DOI 10.35097/1969.
Selection and calculations: EXECUTION_SPEC_2026-09-06.md, recorded before measurements.
"""
from pathlib import Path
import io, json, zipfile, hashlib
import numpy as np
import pandas as pd
import openpyxl

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT/'sources', ROOT/'results'
OUT.mkdir(exist_ok=True)
CELLS = [f'P{p:03d}_{n}' for p in (50,51,52) for n in (1,2)]
RATE = {'P050': '0.33 C', 'P051':'1 C', 'P052':'1.67 C'}

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')

def clean_records(df):
    return json.loads(df.to_json(orient='records'))

wb = openpyxl.load_workbook(SRC/'Data_Structure_v05.3.xlsx', read_only=True, data_only=True)
rows = list(wb['StateValues'].values)
idx = next(i for i,r in enumerate(rows) if r[0]=='pulse_seq_nr')
times = np.array([float(r[1]) for r in rows[idx+1:idx+62]])
assert len(times)==61 and times[0]==0 and times[-1]==210 and np.all(np.diff(times)>0)
dump(OUT/'nominal_timing.json', [{'sequence':i,'nominal_s':t} for i,t in enumerate(times)])

manifest = {'dataset_doi':'10.35097/1969','cells_opened':CELLS,'unopened':'all other pulse members; EIS and EOC/capacity measurements', 'files':{}}
for f in [SRC/'cell_plsv2.zip',SRC/'cfg.zip',SRC/'Data_Structure_v05.3.xlsx',ROOT/'EXECUTION_SPEC_2026-09-06.md']:
    manifest['files'][f.name]={'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}

metrics, audit, traces = [], [], []
with zipfile.ZipFile(SRC/'cell_plsv2.zip') as archive:
    assert len(archive.namelist())==228
    for cell in CELLS:
        member=next(n for n in archive.namelist() if f'_{cell}_' in n)
        raw=archive.read(member)
        manifest.setdefault('members',{})[cell]={'name':member,'sha256':hashlib.sha256(raw).hexdigest()}
        d=pd.read_csv(io.BytesIO(raw),sep=';')
        # Only metadata is used to select stages, and all selected-stage rows stay in audit.
        d=d[(d.soc_nom==50) & (((d.is_rt==1)&(d.cyc_charged==1)) | ((d.is_rt==0)&(d.cyc_charged==0)))].copy()
        for (block,rt),g in d.groupby(['sd_block_id','is_rt'],sort=False):
            stage='Ascending / RT' if rt==1 else 'Descending / OT'
            g=g.sort_values('seq_nr',kind='stable')
            reasons=[]
            if len(g)!=61 or not np.array_equal(g.seq_nr.to_numpy(),np.arange(61)): reasons.append('incomplete/duplicate sequence')
            if not np.isfinite(g[['v_raw_V','i_raw_A']].to_numpy()).all(): reasons.append('nonfinite signal')
            if not g.v_raw_V.between(0,4.3).all() or not g.i_raw_A.abs().le(1.2).all(): reasons.append('signal range')
            if not g.t_avg_degC.between(24,26).all(): reasons.append('temperature outside 24–26 C')
            if g.timestamp_s.isna().any(): reasons.append('missing timestamp')
            row={'cell':cell,'stage':stage,'block':int(block),'timestamp':float(g.timestamp_s.iloc[0]),'rows':len(g),'eligible':not reasons,'reason':'; '.join(reasons) or 'eligible','timestamp_span_s':float(g.timestamp_s.max()-g.timestamp_s.min()),'uptime_span_ticks':int(g.uptime_ticks.max()-g.uptime_ticks.min()),'temperature_C':float(g.t_avg_degC.iloc[0])}
            audit.append(row)
            if reasons: continue
            v=g.v_raw_V.to_numpy(float); current=g.i_raw_A.to_numpy(float)
            # Polarity is independently checked against recorded current/configuration.
            for lo,hi,sgn in [(1,10,1),(10,19,-1),(19,28,0),(28,39,1),(39,50,-1),(50,61,0)]:
                seg=current[lo:hi]
                if sgn and not (sgn*np.median(seg)>.8): raise ValueError((cell,block,'pulse sign',lo))
                if not sgn and abs(np.median(seg))>.05: raise ValueError((cell,block,'rest current',lo))
            def res(i): return 1000*(v[i]-v[0])/(current[i]-current[0])
            r10,r1=res(3),res(7)
            # Post-observation source-field audit only; the primary 1 s definition stays unchanged.
            r100=res(5)
            source10=float(g.r_ref_10ms_mOhm.iloc[0]); source1=float(g.r_ref_1s_mOhm.iloc[0])
            # At transition points the sample is still from the preceding segment.
            # Replace its current only for the interval immediately AFTER the switch.
            transfer={'q_in_C':0.,'q_out_C':0.,'e_in_J':0.,'e_out_J':0.}
            for lo,hi in [(0,9),(9,18),(18,27),(27,38),(38,49),(49,60)]:
                t=times[lo:hi+1]; vv=v[lo:hi+1]; ii=current[lo:hi+1].copy(); ii[0]=ii[1]
                transfer['q_in_C']+=np.trapezoid(np.maximum(ii,0),t)
                transfer['q_out_C']+=np.trapezoid(np.maximum(-ii,0),t)
                transfer['e_in_J']+=np.trapezoid(np.maximum(vv*ii,0),t)
                transfer['e_out_J']+=np.trapezoid(np.maximum(-vv*ii,0),t)
            transfer['q_net_C']=transfer['q_in_C']-transfer['q_out_C']
            transfer['e_net_J']=transfer['e_in_J']-transfer['e_out_J']
            transfer['q_net_trapezoid_C']=float(np.trapezoid(current,times))
            transfer['q_in_trapezoid_C']=float(np.trapezoid(np.maximum(current,0),times))
            rec={**row,**transfer,'charge_rate':RATE[cell[:4]],'pre_voltage_V':v[0], 'r10ms_mOhm':r10,'r1s_mOhm':r1,'r10s_mOhm':1000*(v[9]-v[0])/np.median(current[1:10]),'source_r10ms_mOhm':source10,'source_r1s_mOhm':source1,'error_r10ms_mOhm':abs(r10-source10),'error_r1s_mOhm':abs(r1-source1),'short_residual_mV':1000*(v[27]-v[0]),'long_residual_mV':1000*(v[60]-v[27]),'end_residual_mV':1000*(v[60]-v[0]),'short_rest_start_mV':1000*(v[18]-v[0]),'long_rest_start_mV':1000*(v[49]-v[27])}
            rec['audit_r100ms_mOhm']=r100
            rec['audit_error_source1s_vs100ms']=abs(r100-source1)
            metrics.append(rec)
            for seq,(tt,vv,ii) in enumerate(zip(times,v,current)):
                traces.append({'cell':cell,'stage':stage,'block':int(block),'timestamp':row['timestamp'],'seq':seq,'nominal_s':float(tt),'voltage_V':float(vv),'delta_voltage_mV':float(1000*(vv-v[0])),'current_A':float(ii),'short_relax_mV':float(1000*(vv-v[0])) if seq>=18 and seq<=27 else None,'long_relax_mV':float(1000*(vv-v[27])) if seq>=49 else None})

m=pd.DataFrame(metrics).sort_values(['cell','stage','timestamp']).reset_index(drop=True)
a=pd.DataFrame(audit).sort_values(['cell','stage','timestamp']).reset_index(drop=True)
t=pd.DataFrame(traces)
starts=m.groupby('cell').timestamp.min().to_dict()
m['day']=m.apply(lambda r:(r.timestamp-starts[r.cell])/86400,axis=1)
m['check_index']=m.groupby(['cell','stage']).cumcount()+1
refs=m.groupby(['cell','stage']).r1s_mOhm.first().to_dict()
m['r1s_ratio']=m.apply(lambda r:r.r1s_mOhm/refs[(r.cell,r.stage)],axis=1)
m['display_x']=2*m.r1s_ratio/(1+m.r1s_ratio)
assert ((m.display_x>0)&(m.display_x<2)).all()
t=t.merge(m[['cell','stage','block','day','check_index']],on=['cell','stage','block'],validate='many_to_one')
m.to_csv(OUT/'episode_metrics.csv',index=False)
a.to_csv(OUT/'quality_ledger.csv',index=False)
t.to_csv(OUT/'selected_pulse_traces.csv',index=False)

# Fixed nearest one-to-one stage pairing within 48h, no fitting or outcome selection.
pairs=[]
for cell,mc in m.groupby('cell'):
    down=mc[mc.stage=='Descending / OT']; used=set()
    for _,up in mc[mc.stage=='Ascending / RT'].iterrows():
        cand=down[~down.index.isin(used)].copy()
        cand['delay']=(cand.timestamp-up.timestamp)/3600
        cand=cand[(cand.delay>=0)&(cand.delay<=48)]
        if cand.empty: continue
        ix=cand.delay.idxmin(); dn=down.loc[ix]; used.add(ix)
        pairs.append({'cell':cell,'day':up.day,'delay_hours':float(cand.loc[ix,'delay']),'up_block':int(up.block),'down_block':int(dn.block),'up_r1s_mOhm':up.r1s_mOhm,'down_r1s_mOhm':dn.r1s_mOhm,'difference_r1s_mOhm':dn.r1s_mOhm-up.r1s_mOhm,'difference_pre_voltage_mV':1000*(dn.pre_voltage_V-up.pre_voltage_V),'difference_temperature_C':dn.temperature_C-up.temperature_C,'difference_long_residual_mV':dn.long_residual_mV-up.long_residual_mV})
p=pd.DataFrame(pairs); p.to_csv(OUT/'stage_pairs.csv',index=False)

summ=[]
for (cell,stage),g in m.groupby(['cell','stage']):
    first,last=g.iloc[0],g.iloc[-1]
    summ.append({'cell':cell,'stage':stage,'charge_rate':first.charge_rate,'episodes':len(g),'span_days':last.day-first.day,'first_r1s_mOhm':first.r1s_mOhm,'last_r1s_mOhm':last.r1s_mOhm,'change_r1s_pct':100*(last.r1s_mOhm/first.r1s_mOhm-1),'median_short_residual_mV':g.short_residual_mV.median(),'median_long_residual_mV':g.long_residual_mV.median(),'median_abs_long_residual_mV':g.long_residual_mV.abs().median(),'median_q_net_C':g.q_net_C.median(),'median_e_net_J':g.e_net_J.median()})
s=pd.DataFrame(summ);s.to_csv(OUT/'cell_summary.csv',index=False)
summary={'cells':len(CELLS),'episodes_total':len(a),'episodes_eligible':len(m),'excluded':len(a)-len(m),'samples':len(t),'primary_episodes':int((m.stage=='Ascending / RT').sum()),'paired_episodes':len(p),'pair_delay_hours_median':float(p.delay_hours.median()),'r10ms_abs_error_max':float(m.error_r10ms_mOhm.max()),'r1s_abs_error_max':float(m.error_r1s_mOhm.max()),'r1s_agree_0p2_mOhm':int((m.error_r1s_mOhm<=.2).sum()),'r10ms_agree_0p2_mOhm':int((m.error_r10ms_mOhm<=.2).sum()),'audit_source1s_vs100ms_agree':int((m.audit_error_source1s_vs100ms<=.2).sum()),'audit_source1s_vs100ms_max_error':float(m.audit_error_source1s_vs100ms.max()),'temperature_range':[float(m.temperature_C.min()),float(m.temperature_C.max())],'timestamp_span_values':sorted(a.timestamp_span_s.unique().tolist()),'mean_pair_r1s_difference':float(p.difference_r1s_mOhm.mean()),'median_pair_r1s_difference':float(p.difference_r1s_mOhm.median()),'median_abs_qnet_C':float(m.q_net_C.abs().median()),'median_qin_C':float(m.q_in_C.median()),'median_ein_J':float(m.e_in_J.median()),'median_enet_J':float(m.e_net_J.median()),'median_abs_long_residual_mV':float(m.long_residual_mV.abs().median()),'cell_summary':clean_records(s),'exclusions':clean_records(a[~a.eligible])}
dump(OUT/'summary.json',summary);dump(OUT/'source_manifest.json',manifest)
dump(OUT/'report_datasets.json',{'metrics':clean_records(m),'quality':clean_records(a),'traces':clean_records(t),'pairs':clean_records(p),'cell_summary':clean_records(s)})
print(json.dumps({k:v for k,v in summary.items() if k not in ['cell_summary','exclusions']},indent=2))
print(s[['cell','stage','episodes','change_r1s_pct','median_long_residual_mV']].to_string(index=False))
