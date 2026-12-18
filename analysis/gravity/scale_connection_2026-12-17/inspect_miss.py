"""Diagnostic after seeing Callisto's six-hour sign miss. Uses later positions."""
import csv, hashlib, json
from pathlib import Path
import numpy as np
from lunar import save_csv, ROOT, OUT
from challenge import STRENGTH, norm, dot, at

def precise(name):
    d=ROOT/'data'/'june29'
    signature=json.loads((d/'horizons.json').read_text(encoding='utf-8'))[name]
    p=d/(name+'.csv')
    assert signature['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
    all_states=np.loadtxt(ROOT/'data'/'jupiter2025'/(name+'.csv'),delimiter=',',skiprows=1)
    sample=np.loadtxt(p,delimiter=',',skiprows=1)
    assert len(sample)==25 and np.max(abs(np.diff(sample[:,0])*96-1))<1e-6
    j=int(np.searchsorted(all_states[:,0],sample[0,0]))
    assert np.allclose(sample[[0,-1]],all_states[j:j+2],atol=1e-9,rtol=1e-13)
    return sample[:,1:].reshape(-1,2,3)

def inspect():
    moon=precise('callisto')
    obs={k:precise(k) for k in STRENGTH}
    h=np.cross(moon[:,0],moon[:,1])
    normal=h/norm(h)[:,None]
    change=float(norm(h)[-1]-norm(h)[0])
    info=next(t for t in csv.DictReader((OUT/'callisto2025_challenge_6h.csv').read_text().splitlines()) if t['start_tdb']=='2025-06-29T12:00')
    assert abs(change-float(info['actual']))<1e-7
    rows=[]
    for step in (2,1):
        times=np.arange(0,21601,900*step)[:,None]
        n=len(times)-1
        weights=(21600/(3*n))*np.array([1]+[4 if k%2 else 2 for k in range(1,n)]+[1])
        def forecast(state):
            return at(state[0,0],state[0,1],times,'circle')
        for label in ('circle','replace_callisto','replace_io','replace_europa','replace_ganymede',
                      'replace_sun','replace_all','replace_all_normal'):
            follow=lambda k: label.startswith('replace_all') or label=='replace_'+k
            q=moon[::step,0] if follow('callisto') else forecast(moon)
            pole=normal[::step] if label=='replace_all_normal' else normal[0]
            parts={}
            for k,v in obs.items():
                s=v[::step,0] if follow(k) else forecast(v)
                da=STRENGTH[k]*((s-q)/norm(s-q)[:,None]**3-s/norm(s)[:,None]**3)
                parts[k]=np.dot(weights,dot(pole,np.cross(q,da)))
            calc=sum(parts.values())
            rows.append(dict(minutes=step*15,path=label,**parts,sum_km2s=calc,
                             reference_km2s=change,reference_minus_calc=change-calc))
    save_csv('june29_diagnosis.csv',rows)
    for r in rows:
        if r['minutes']==15 or r['path']=='replace_all_normal':
            print(r['minutes'],r['path'],round(float(r['sum_km2s']),6),
                  'reference minus integrated',round(float(r['reference_minus_calc']),6))

if __name__=='__main__':
    inspect()
