"""Independent arithmetic and serialization audit of the completed T477 artifacts."""
import csv
import json
import math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'

def main():
    data=json.loads((OUT/'report_data.json').read_text())
    summary=data['summary']
    with (OUT/'all_measurements.csv').open(newline='') as f: rows=list(csv.DictReader(f))
    saved=np.load(OUT/'all_closure_histories.npz')['values']
    index=json.loads((OUT/'closure_index.json').read_text())
    perms=json.loads((OUT/'permutations.json').read_text())
    checks=[]
    def check(name,value): checks.append({'name':name,'pass':bool(value)})
    check('All q/window/control records retained',len(rows)==len(summary['gates'])*2*100==len(index)==len(saved))
    lookup={(int(r['q']),int(r['H']),int(r['control'])):r for r in rows}
    closure_lookup={(r['q'],r['H'],r['control']):i for i,r in enumerate(index)}
    max_closure_error=0.; max_openness_error=0.
    for item in data['paths']:
        q,h=item['q'],item['H']; parents=summary['parents'][:h]
        residues=[p%q for p in parents]
        check(f'q{q} H{h}: exact residues match parent integers',residues==item['remainder'])
        a=np.array(residues,dtype=float)/q
        counts=[len({min(int(v*b),b-1) for v in a}) for b in (16,32,64,128,256)]
        x=np.log([16,32,64,128,256]); y=np.log(counts)
        beta=np.sum((x-x.mean())*(y-y.mean()))/np.sum((x-x.mean())**2)
        xp=2*min(1.,max(0.,float(beta)))
        max_openness_error=max(max_openness_error,abs(xp-item['intact']['x_p']))
        for control in (0,1):
            z=a if control==0 else a[np.array(perms[str(h)][0])]
            direct=np.array([np.mean(np.exp(2j*np.pi*(z[lag:]-z[:-lag]))) for lag in range(1,h//4+1)])
            wanted=np.stack([np.abs(direct),np.abs(np.angle(direct))/np.pi])
            actual=saved[closure_lookup[(q,h,control)],:,:h//4]
            max_closure_error=max(max_closure_error,float(np.max(np.abs(wanted-actual))))
        split=h//2; local=item['intact']['local_loss']; null=item['intact']['null_loss']
        persistence=float(np.mean(1-np.cos(2*np.pi*(a[split+1:]-a[split:-1]))))
        check(f'q{q} H{h}: persistence independently reconstructed',abs(persistence-item['intact']['persistence_loss'])<1e-12)
        check(f'q{q} H{h}: clipped residual matches recorded losses',abs(2*min(1,local/max(null,1e-12))-item['intact']['x_r'])<1e-12)
    check('Support slope agrees with independent least-squares calculation',max_openness_error<1e-12)
    check('All intact and first-control closure curves agree with direct lag sums',max_closure_error<1e-10)
    for h in (256,512):
        eligible=[p['q'] for p in data['paths'] if p['H']==h and p['eligible']]
        observed=float(np.median([float(lookup[(q,h,0)]['x_r']) for q in eligible]))
        nulls=[float(np.median([float(lookup[(q,h,c)]['x_r']) for q in eligible])) for c in range(1,100)]
        rank=(1+sum(v<=observed for v in nulls))/100
        b=summary['benchmarks'][str(h)]
        check(f'H{h}: benchmark reconstructed from control CSV',abs(observed-b['observed_median_x_r'])<1e-12 and rank==b['conditional_rank_fraction'] and np.allclose(nulls,b['permutation_medians'],atol=1e-12,rtol=0))
    result={'all_pass':all(c['pass'] for c in checks),'checks':checks,
            'maximum_closure_error':max_closure_error,'maximum_support_slope_error':max_openness_error,
            'scope':'Independent arithmetic audit; not an independent scientific replication'}
    (OUT/'independent_validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['all_pass']

if __name__=='__main__': main()
