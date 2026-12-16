"""T479 numerical audit. No imports from the mechanics, scoring or event code."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from functools import lru_cache
import csv, json, math
import numpy as np

ROOT=Path(__file__).resolve().parent

def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def sha(p):
    return sha256(p.read_bytes()).hexdigest()

@lru_cache(maxsize=None)
def compliance(n,pitch,ne):
    """Independent strain energy under a unit end wrench, condensed to guided z.
    Two Gauss points integrate the square of the linearly varying moment exactly.
    """
    E=200e9
    r=.001
    area=math.pi*r*r
    I=area*r*r/4
    G=E/2.6
    t=np.arange(ne*n+1)/ne
    x=np.array([.02*np.cos(t*2*np.pi),.02*np.sin(t*2*np.pi),t*pitch*.001]).T
    flexibility=np.zeros((6,6))
    F=np.eye(6)[:3]
    torque=np.eye(6)[3:]
    for pos,d in zip(x[:-1],np.diff(x,axis=0)):
        h=np.linalg.norm(d)
        axis=d/h
        axial=axis@F
        for point in (.5-.5/math.sqrt(3),.5+.5/math.sqrt(3)):
            arm=x[0]-pos-point*d
            moment=torque+np.cross(arm,F.T).T
            twist=axis@moment
            bend=moment-np.outer(axis,twist)
            flexibility += h/2*(np.outer(axial,axial)/(E*area)+
                    np.outer(twist,twist)/(2*G*I)+bend.T@bend/(E*I))
    return 1/np.linalg.inv(flexibility)[2,2]

def main(out):
    chk={}
    for name in ('forecast_manifest','power_manifest','width_manifest'):
        for path,expected in json.loads((out/(name+'.json')).read_text()).items():
            assert sha((out if path.endswith('.csv') else ROOT)/path)==expected
    rows=read(out/'primary.csv')
    forecasts={r['case']:r for r in read(out/'forecasts.csv')}
    assert len(rows)==len(forecasts)==42
    assert [x['half'] for x in rows]==[str(2*(int(x['turns'])//2)+1) for x in rows]
    hits=[x for x in rows if x['empty_spring'] and .65<=float(x['empty_spring'])<=.85]
    assert len(hits)==2 and all(x['turns']=='12' and float(x['mass_ratio'])==0 for x in hits)
    assert sum(bool(x['empty_spring']) for x in rows)==33
    assert all(not x['empty_coil'] or abs(float(x['empty_coil'])-1)>.1 for x in rows)
    counts=read(out/'power96.csv')
    assert len(counts)==18 and sum(.65<=float(d['peak_spring'])<=.85 for d in counts)==10
    pairs=read(out/'pairs.csv')
    assert len(pairs)==12
    assert len({d['case'] for d in rows+counts+pairs})==72
    assert sum(.45<=float(d['ratio'])<=.55 for d in pairs[::2])==2
    for l,h in zip(pairs[::2],pairs[1::2]):
        assert l['pitch']==h['pitch'] and l['turns']==h['turns']
        assert float(h['ratio'])>.7 and float(h['ratio'])>float(l['ratio'])
    for pairfile in ('power','widths'):
        a,b=[read(out/(pairfile+str(m)+'.csv')) for m in (48,96)]
        for u,v in zip(a,b,strict=True):
            assert u['case']==v['case']
            assert float(u['peak_W'])*float(v['peak_W'])>0
            assert abs(float(u['peak_spring'])-float(v['peak_spring']))<.005
            for r in (u,v):
                assert max(float(r[k]) for k in ('balance_error','energy_error','rotation_check'))<1e-5
    errs=[]
    detail={}
    for m in (24,48,96,192):
        sub=out/f'mesh{m}'
        info=json.loads((sub/'run.json').read_text())
        for path,h in info['code_sha256'].items():
            assert sha(ROOT/path)==h
        for row in read(sub/'cases.csv'):
            p=forecasts[row['case']]
            assert float(row['energy_error'])<1e-5
            c=compliance(int(p['turns']),float(p['pitch_mm']),m)
            errs.append(abs(float(row['C_m_N'])/c-1))
            if row['width']=='0.1':
                assert float(row['mirror_error'])<1e-7 and float(row['sync_error'])<1e-7
        detail[m]={(r['case'],r['width'],r['offset_turn'],r['half']):r for r in read(sub/'halves.csv')}
    chk['max_static_compliance_relative_error']=max(errs)
    assert max(errs)<1e-5
    def compare(a,b,key):
        if bool(a[key])!=bool(b[key]):
            return math.inf
        return abs(float(a[key])-float(b[key])) if a[key] else 0
    errs=[]
    for k,ref in detail[96].items():
        delta=compare(ref,detail[48][k],'empty_spring')
        if delta>.005:
            delta=compare(detail[192][k],ref,'empty_spring')
        errs.append(delta)
        if ref['selected']=='True' and k[2]=='0.0':
            swap=compare(ref,detail[48][k],'swap_spring')
            if swap>.005:
                assert compare(detail[192][k],ref,'swap_spring')<.005
    chk['max_all_halves_1pct_difference_after_checks']=max(errs)
    assert max(errs)<.005
    # Re-read saved native joules at 257 times. Linear interpolation here
    # is deliberately independent of the solver's root refinement.
    group={}
    for r in read(out/'mesh48/release.csv'):
        group.setdefault(r['case'],[]).append(r)
    errors=[]
    for key,path in group.items():
        assert len(path)==257
        x=np.array([float(r['spring']) for r in path])
        u=np.array([[float(r[f'h{j+1}_U_J']) for j in range(2*int(forecasts[key]['turns']))] for r in path])
        assert np.max(abs(2*u.sum(axis=1)/u[0].sum()-x))<1e-5
        j=int(forecasts[key]['half'])
        row=detail[48][key,'0.1','0.0',str(j)]
        e=u[:,j-1]/u[0,j-1]
        cross=np.flatnonzero(e<=.01)
        assert bool(len(cross))==bool(row['empty_spring'])
        if len(cross):
            i=cross[0]
            xh=x[i-1]+(.01-e[i-1])/(e[i]-e[i-1])*(x[i]-x[i-1])
            errors.append(abs(xh-float(row['empty_spring'])))
    chk['saved_path_endpoints_found']=len(errors)
    chk['max_interpolated_x_error']=max(errors)
    assert max(errors)<.005
    chk['status']='passed'
    (out/'audit.json').write_text(json.dumps(chk,indent=2)+'\n',encoding='utf8')
    print(chk)

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('output',type=Path)
    main(p.parse_args().output)
