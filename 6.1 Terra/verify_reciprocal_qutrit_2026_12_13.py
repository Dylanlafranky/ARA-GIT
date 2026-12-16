"""Rebuild the two cone summaries for the previously studied Q53 qutrit data.
Read-only. Python 3 with NumPy. Uses no new data or fitted forecasts.
"""
from pathlib import Path
import csv
import hashlib
import math
import numpy as np

base = Path(__file__).resolve().parents[1] / 'analysis'
src = base/'quantum'/'Q53_RECORDED_QUTRIT_EXTERNAL_RETURN_EVENTS.npz'
assert hashlib.sha256(src.read_bytes()).hexdigest().upper() == 'B84918CFF03F2D268DF1C8317CFE16BD93B507BD8CF4CA44A0DBAC79F9F0CE12'
raw = np.load(src, allow_pickle=False)
planes = ('psi0_psi1', 'psi1_psi2', 'psi2_psi0')
def components(plane):
    t,err,a,h = [raw[plane+'_'+k].astype(float) for k in ('time','residual','circle_strength','circle_heading')]
    ok = np.isfinite(a) & np.isfinite(h) & np.isfinite(err) & (a>=.01) & (err<=.25)
    i, = np.where(ok[1:] & ok[:-1] & (np.diff(t)<=2200))
    return len(a), i, a, np.log(a[i+1]/a[i]), np.angle(np.exp(2j*np.pi*(h[i+1]-h[i])))

def cuts(u,delta):
    # Same absolute radial offset as |2s/(1+s) - 1|, with u=log s.
    return np.degrees(np.arctan2(abs(delta)/np.pi, abs(np.tanh(u/2))))

def summary341():
    tab=base/'phi_calibration'/'T341_PURE_AXIS_DI_ARA_GRADIENT_CONE_SENSITIVITY.csv'
    with tab.open(encoding='utf-8-sig') as f:
        refs = [r for r in csv.DictReader(f) if r['domain']=='recorded_qutrit']
    assert len(refs)==6
    sets = {split:[] for split in ('calibration','holdout')}
    for plane in planes:
        n, i, a, u, delta = components(plane)
        for split, keep in [('calibration',i+1<n//2),('holdout',i>=n//2)]:
            sets[split].append((u[keep],delta[keep]))
    for ref in refs:
        part = ref['split']
        angle = float(ref['cone_degrees'])
        u,delta = (np.concatenate(items) for items in zip(*sets[part]))
        gamma = cuts(u,delta)
        line,circle = gamma<=angle,gamma>=90-angle
        r = np.median(abs(u[line]))
        c = np.median(abs(delta[circle]))/(2*np.pi)
        assert line.sum()==int(ref['line_n']) and circle.sum()==int(ref['circle_n'])
        np.testing.assert_allclose([r,c],[float(ref[k]) for k in ('line_R_median','circle_C_median')],atol=1e-11,rtol=0)
        print('T341',part,angle,line.sum(),round(r,7),circle.sum(),round(c,7))
        if part=='holdout' and angle==15:
            print('All lag-1 eligible',len(u),'absolute log quartiles, radial subset',np.quantile(abs(u[line]),[.25,.5,.75]))
            for name, sign in [('contraction',-1),('expansion',1)]:
                values = u[line & (u*sign>0)]
                print(name, len(values), 'median log step',np.median(values),'median ratio',np.median(np.exp(values)), 'median X',np.median(1+np.tanh(values/2)))
            for plane,(v,turn) in zip(planes,sets[part]):
                m=cuts(v,turn)<=angle
                print(plane,m.sum(),np.median(abs(v[m])))

# Compare the recorded selection steps, keeping the same archive. Intermediate
# summaries are retrospective diagnostics, never additional prediction trials.
def summary342():
    stages = {}
    def store(label, u, delta):
        stages.setdefault(label,[]).append((u,delta))
    for j,plane in enumerate(planes):
        n,i,a,u,delta = components(plane)
        floor = np.quantile(a[:int(.4*n)][a[:int(.4*n)]>0], .05)
        keep = i>=int(.7*n)
        store("final 30% before amplitude floor",u[keep],delta[keep])
        above = (a[i]>floor) & (a[i+1]>floor)
        print(plane, "minimum from calibration", floor)
        store("only lost to extra floor",u[keep & ~above],delta[keep & ~above])
        keep &= above
        store("plus calibration p05 floor",u[keep],delta[keep])
        keep &= (abs(u)>1e-12)&(abs(delta)>1e-12)
        idx = np.flatnonzero(keep)
        runs = np.split(idx,np.where(np.diff(i[idx])!=1)[0]+1)
        blocks = [run[k:k+256] for run in runs for k in range(0,len(run),256) if len(run)-k>=2]
        ix = np.concatenate(blocks)
        store("plus sector and run rules",u[ix],delta[ix])
        count = 33334 if j==0 else 33333
        first = np.unique(np.linspace(0,len(blocks)-1,math.ceil(count/256)).round().astype(int))
        used = set(first)
        rest = [v for v in range(len(blocks)) if v not in used]
        selected=[]
        for rank in [*first,*rest]:
            if count<2:
                break
            sub = blocks[rank][:count]
            selected.extend(sub)
            count -= len(sub)
        store("T342 published selection",u[selected].astype(np.float32),delta[selected].astype(np.float32))
    for stage, parts in stages.items():
        u,delta = (np.concatenate(items) for items in zip(*parts))
        gamma = cuts(u,delta)
        line = gamma<=15
        circle = gamma>=75
        r = np.median(abs(u[line]))
        c = np.median(abs(delta[circle])/(2*np.pi))
        print(stage,len(u),"line n / R / contractions / expansions",line.sum(),r, np.sum(line & (u<0)),np.sum(line & (u>0)), "circle n / C",circle.sum(),c)
    with (base/'irrationality_te_ara_multimedium'/'T342_MULTIMEDIUM_IRRATIONALITY_TE_ARA_LANDMARKS.csv').open(encoding='utf-8-sig') as f:
        ref=next(v for v in csv.DictReader(f) if v['domain']=='qutrit' and v['split']=='holdout')
    assert line.sum()==int(ref['line_n']) and circle.sum()==int(ref['circle_n'])
    np.testing.assert_allclose([r,c],[float(ref[k]) for k in ('line_R_median','circle_C_median_turns')],rtol=0,atol=1e-6)


if __name__ == '__main__':
    summary341()
    summary342()
