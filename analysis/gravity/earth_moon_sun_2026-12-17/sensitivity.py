"""Post-fit diagnostic. Noise in each half-width only, directions kept exact."""
import json
from statistics import median
import sky

def run():
    data=sky.sky(2025)
    ref=sky.references()
    cases=[]
    summary={}
    for sigma in [0.001,0.01,0.1]:
        by_level=[]
        for seed in range(18,34):
            fit=sky.fit(sky.measures(sky.noisy(data,seed,sigma)))
            result=dict(sigma_arcsec=sigma, seed=seed, inverse_ratio=fit['lam'])
            for k in ('Q','matched_C_ratio'):
                estimate=fit.get(k)
                result[k]=estimate
                result[k+'_pct']=100*abs(estimate/ref[k]-1) if estimate is not None else None
            result['both_pass']=all(result[k] is not None and result[k]<5
                                    for k in ['Q_pct','matched_C_ratio_pct'])
            cases.append(result)
            by_level.append(result)
        ok=[z for z in by_level if z['Q'] is not None]
        summary[str(sigma)]={'both_pass':sum(z['both_pass'] for z in by_level),
                             'total':len(by_level),'finite':len(ok),
                             'median_scale_error_pct':median(z['Q_pct'] for z in ok) if ok else None,
                             'median_C_error_pct':median(z['matched_C_ratio_pct'] for z in ok) if ok else None}
        print(sigma,summary[str(sigma)],flush=True)
    sky.save('noise.csv',cases)
    (sky.OUT/'noise.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    run()
