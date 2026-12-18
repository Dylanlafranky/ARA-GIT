"""Offline check of saved SXS horizons. Leaves the original T439 work untouched."""
import hashlib, csv, json
from pathlib import Path
import h5py
import numpy as np

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parents[1]/'irrationality_di_ara'/'T439_spacetime_child_halfcycle_confirmation'
OUT=ROOT/'results'

def check():
    items=json.loads((SOURCE/'T439_DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8-sig'))
    rows=[]
    for item in items:
        obj=item['sxs_id']
        lev=item['selected_level']
        path=SOURCE/'data'/(obj.replace(':','_')+'_Lev'+str(lev))/'Horizons.h5'
        src=next(v for v in item['files'] if v['kind']=='Horizons.h5')
        assert hashlib.md5(path.read_bytes()).hexdigest()==src['md5']
        with h5py.File(path,'r') as f:
            for branch in 'ABC':
                t,irr=f[f'Ah{branch}.dir/ArealMass.dat'][:].T
                r=2*irr
                assert len(t)>10 and np.isfinite(t).all() and np.isfinite(r).all() and min(r)>0
                for stride in (1,10):
                    dt=t[stride:]-t[:-stride]
                    valid=dt>0.
                    early=t[:-stride]-t[0]
                    late=early>=.75*(t[-1]-t[0])
                    dr=r[stride:]-r[:-stride]
                    rate=dr[valid]/dt[valid]
                    final=rate[late[valid]]
                    assert len(final)>0
                    j=np.flatnonzero(valid)[np.argmax(rate)]
                    rows.append(dict(id=obj,level=lev,branch=branch,stride=stride,
                                     n=len(rate),skipped=len(t)-stride-len(rate),
                                     start=t[0],end=t[-1],radius_initial=r[0],radius_final=r[-1],
                                     min_rate=min(rate),peak_rate=max(rate),median_rate=np.median(rate),
                                     peak_start=t[j],peak_end=t[j+stride],
                                     growth_above_c=int(sum(rate>1)),abs_above_c=int(sum(abs(rate)>1)),
                                     late_n=len(final),late_peak=max(final),late_max_abs=max(abs(final)),
                                     late_above_c=int(sum(final>1)),doi=item['doi']))
    assert len(items)==9
    OUT.mkdir(exist_ok=True)
    with (OUT/'sxs.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    for stride in (1,10):
        for group in ('C','AB'):
            series=[r for r in rows if r['branch'] in group and r['stride']==stride]
            peak=max(series,key=lambda r:r['peak_rate'])
            print('SXS',group,stride,'intervals',sum(r['n'] for r in series),'invalid Δt',sum(r['skipped'] for r in series),
                  'peak',peak['id'],round(float(peak['peak_rate']),8),'>1',sum(r['growth_above_c'] for r in series),
                  'late intervals',sum(r['late_n'] for r in series),'late abs max',float(max(r['late_max_abs'] for r in series)))
    return rows

if __name__=='__main__':
    check()
