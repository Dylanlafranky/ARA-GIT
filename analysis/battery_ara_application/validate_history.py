"""Independent arithmetic and scope checks for T475; no claim validation implied."""
from pathlib import Path
import hashlib
import json
import math
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
PREV = ROOT.parent/'battery_time_preparation'/'results'
checks = []


def check(name, condition, detail=''):
    checks.append({'check': name, 'passed': bool(condition), 'detail': detail})
    if not condition:
        raise AssertionError(name)


h = pd.read_csv(OUT/'history_metrics.csv')
s = pd.read_csv(OUT/'cell_summary.csv')
waves = pd.read_csv(OUT/'waveform_states.csv')
w = pd.read_csv(OUT/'metric_weights.csv')
original = pd.read_csv(PREV/'selected_pulse_traces.csv')
primary = original[original.stage.eq('Ascending / RT')]
check('Approved cohort and primary stage', len(s)==6 and len(h)==120 and len(waves)==7320 and len(h)-6==114)
merged = waves.merge(primary, on=['cell','block','seq'], suffixes=('_new','_source'), validate='one_to_one')
check('Original voltage and current unchanged', len(merged)==7320 and np.array_equal(merged.voltage_V_new, merged.voltage_V_source) and np.array_equal(merged.current_A_new, merged.current_A_source))
check('Time weights are positive and close to one', (w.normalized_time_weight>0).all() and abs(w.normalized_time_weight.sum()-1)<1e-12)
max_error = 0.0
max_local_error = 0.0
for cell in s.cell:
    hc = h[h.cell.eq(cell)].sort_values('check_index')
    g = waves[waves.cell.eq(cell)]
    y = g.pivot(index='check_index', columns='seq', values='response_mV').to_numpy()
    def independent_distance(a,b):
        return math.sqrt(math.fsum(float(ww)*float(aa-bb)**2 for aa,bb,ww in zip(a,b,w.normalized_time_weight)))
    cumulative = 0.0
    for j,row in enumerate(hc.itertuples()):
        if j:
            cumulative += independent_distance(y[j], y[j-1])
        direct = independent_distance(y[j], y[0])
        max_error=max(max_error,abs(cumulative-row.primary_S_mV),abs(direct-row.primary_D_mV),abs(cumulative-direct-row.primary_R_mV))
        if j>=3:
            local = math.fsum(independent_distance(y[k],y[k-1]) for k in range(j-2,j+1))-independent_distance(y[j],y[j-3])
            max_local_error=max(max_local_error,abs(local-row.primary_local4_R_mV))
        else:
            check(f'{cell} early local window {j+1} undefined', math.isnan(row.primary_local4_R_mV))
    check(f'{cell} chronological timestamps', (np.diff(hc.timestamp)>0).all())
check('Independent full-waveform distance/path reconstruction',max_error<1e-9,f'max absolute error {max_error:.3g} mV')
check('Independent four-state reconstruction',max_local_error<1e-9,f'max absolute error {max_local_error:.3g} mV')
check('Triangle inequality and initial zero',h.primary_R_mV.min()>=-1e-9 and (h[h.check_index.eq(1)][['primary_S_mV','primary_D_mV','primary_R_mV']].abs()<1e-12).all().all())
check('Cumulative excess is nondecreasing by the triangle inequality',h.groupby('cell').primary_R_mV.diff().dropna().ge(-1e-9).all())
check('Reversal invariance',s.reversal_error_mV.max()<1e-9)
null=pd.read_csv(OUT/'order_reference.csv')
check('Permutation denominator',len(null)==12000 and null.groupby('cell').size().eq(2000).all())
for row in s.itertuples():
    z=null[null.cell.eq(row.cell)]
    check(f'{row.cell} fixed endpoint displacement',np.allclose(z.D_mV,row.primary_D_mV,atol=1e-10))
    rank=100*(1+(z.R_mV<=row.primary_R_mV).sum())/2001
    check(f'{row.cell} descriptive percentile',abs(rank-row.observed_R_percentile)<1e-10)
check('All declared sensitivity outputs retained',h[['equal_sample_R_mV','uncentred_R_mV']].notna().all().all())
check('First input/context changes are undefined',h[h.check_index.eq(1)][['input_step_RMS_A','baseline_change_mV','temperature_change_C','gap_days']].isna().all().all())
manifest=json.loads((OUT/'source_manifest.json').read_text())
for item in manifest['inputs']:
    p=ROOT.parent/item['file']
    check('Source checksum '+p.name,hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'])
syn=json.loads((OUT/'synthetic_checks.json').read_text())
check('Synthetic straight, return and noise conditions',syn[0]['excess']<1e-12 and abs(syn[1]['excess']-2)<1e-12 and syn[2]['excess']>0)
result={'test':'T475','status':'passed','checks':checks,'count':len(checks),
        'meaning':'Arithmetic, input preservation and scope only. Not evidence of Time, causal memory or predictive benefit.'}
(OUT/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(f'{len(checks)}/{len(checks)} checks passed; independent maximum error {max_error:.3g} mV.')
