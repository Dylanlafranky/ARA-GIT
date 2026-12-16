"""Independent arithmetic and scope validation from saved traces and metadata."""
from pathlib import Path
import json, math
import pandas as pd
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'results'
t=pd.read_csv(OUT/'selected_pulse_traces.csv'); m=pd.read_csv(OUT/'episode_metrics.csv'); q=pd.read_csv(OUT/'quality_ledger.csv')
checks=[]
def check(name,value,details=''):
    checks.append({'check':name,'passed':bool(value),'details':details})
check('Six development cells only',set(t.cell)=={f'P{p:03d}_{r}' for p in [50,51,52] for r in [1,2]})
check('Every retained episode has 61 distinct points',t.groupby(['cell','stage','block']).seq.nunique().eq(61).all())
check('Quality ledger reconciles',len(q)==len(m)+(~q.eligible).sum())
err=[];int_err=[]
for _,r in m.iterrows():
    g=t[(t.cell==r.cell)&(t.stage==r.stage)&(t.block==r.block)].set_index('seq').sort_index()
    independent=1000*(g.loc[7,'voltage_V']-g.loc[0,'voltage_V'])/(g.loc[7,'current_A']-g.loc[0,'current_A'])
    err.append(abs(independent-r.r1s_mOhm))
    net=0.
    for a,b in [(0,9),(9,18),(18,27),(27,38),(38,49),(49,60)]:
        for k in range(a,b):
            i0=g.loc[k+1,'current_A'] if k==a else g.loc[k,'current_A']
            i1=g.loc[k+1,'current_A'];dt=g.loc[k+1,'nominal_s']-g.loc[k,'nominal_s']
            net+=(i0+i1)*dt/2
    int_err.append(abs(net-r.q_net_C))
check('1 s resistance reproduced independently',max(err)<1e-8,f'maximum error {max(err):.3g} mOhm')
check('Segment-aware charge integral reproduced independently',max(int_err)<1e-8,f'maximum error {max(int_err):.3g} C')
check('Source 10 ms comparison meets predeclared tolerance',m.error_r10ms_mOhm.le(.2).all())
check('Mislabelled source 1 s issue remains visible',m.error_r1s_mOhm.gt(.2).all(),'This checks disclosure of a source issue, not a pass for the source field.')
check('100 ms source-field audit is consistent',m.audit_error_source1s_vs100ms.le(.2).all(),'Post-observation metadata/measurement audit only.')
check('Normalized values preserve native ratio',((m.display_x/(2-m.display_x)-m.r1s_ratio).abs()<1e-10).all())
check('Only temperature causes exclusions',q.loc[~q.eligible,'reason'].eq('temperature outside 24–26 C').all())
check('No forecast outcomes present',not any('capacity' in c.lower() or 'eol' in c.lower() for c in m.columns))
check('No future EOC archive acquired',not (ROOT/'sources/cell_eocv2.zip').exists())
checks.append({'check':'Whole-sequence trapezoid sensitivity','passed':True,'details':f'Median absolute difference in net charge: {(m.q_net_C-m.q_net_trapezoid_C).abs().median():.6g} C; max {(m.q_net_C-m.q_net_trapezoid_C).abs().max():.6g} C'})
(OUT/'validation.json').write_text(json.dumps({'checks':checks,'passed':all(x['passed'] for x in checks)},indent=2))
print(json.dumps({'passed':sum(x['passed'] for x in checks),'total':len(checks),'failed':[x for x in checks if not x['passed']]},indent=2))
