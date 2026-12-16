"""T487 consistency checks. No imports or execution of scripts from the archive."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from inputs import HERE,source,chains
from nested import PHI,R,S,B,D,V,M,XD,XP,cuts,inverse,parent_at,E,E_from_parent

ROOT=HERE.parents[2]
PLAN='52165371951feab24f18a8b80a4fbf6b3aa3af51acb3b925730c05200454f2dd'


def records(root,name):
    with (root/(name+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def history():
    assert hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest()==PLAN
    log=records(HERE/'replay','index')
    assert len(log)==len({r['source'] for r in log})==21
    for r in log:
        content=(ROOT/r['source']).read_bytes()
        lf=content.replace(b'\r\n',b'\n')
        assert r['sha256'] in {hashlib.sha256(v).hexdigest() for v in (content,lf,lf.replace(b'\n',b'\r\n'))}
        assert r['exit']=='0'
        assert (r['stderr']=='True')==('243BL4_' in r['source'])
        assert int(r['lines'])==len((HERE/'replay'/r['stdout']).read_text(encoding='utf-8').splitlines())
    original_json=list((HERE/'replay').glob('*.json'))
    assert len(original_json)==2
    for p in original_json:
        assert json.loads(p.read_text(encoding='utf-8'))==json.loads((ROOT/'Mapping'/p.name).read_text(encoding='utf-8'))
    print('Plan, 21 original programs, transcripts and both archived galaxy JSON comparisons verified.')


def geometry(out):
    assert abs(B+D+V-1)<1e-14 and abs(D/B-R)<1e-13 and abs(V/D-S)<1e-13
    rng=np.random.default_rng(487)
    mix=rng.dirichlet(np.ones(3),10000).T
    np.testing.assert_allclose(inverse(*cuts(*mix)),mix,rtol=1e-11,atol=1e-14)
    assert cuts(1,0,0)==(0,0) and cuts(0,1,0)==(2,0)
    assert cuts(1,1,1)==(1,1)
    assert np.allclose(inverse(1.2,2),(0,0,1)) # no measurable D/B in a vacuum-only universe
    z=np.linspace(0,2.33,401)
    np.testing.assert_allclose(E_from_parent(z),E(z),rtol=1e-13)
    for row in records(out,'same_parent'):
        assert max(float(row[k]) for k in ('max_delta_xP','max_delta_E'))<1e-13
    hand={row['event']:row for row in records(out,'handovers') if row['event']!='grid'}
    assert len(hand)==5
    a,p=(float(hand[k]['z']) for k in ('acceleration','inverse_phi_pair'))
    assert abs(parent_at(a)-1)<1e-12 and abs(p-1/PHI)<1e-12
    assert abs(V/(D*(1+p)**3)-1/PHI)<1e-12
    assert abs(PHI*((1+a)/(1+p))**3-XD)<1e-12
    for r in records(out,'q_check'):
        m,z=float(r['M']),float(r['z'])
        h=1.e-5
        q=(1+z)*(np.log(E(z+h,m))-np.log(E(z-h,m)))/(2*h)-1
        assert abs(q-float(r['q_repaired']))<1e-8
        assert abs(float(r['q_bad_formula'])-q-.5)<1e-8
        assert abs(float(r['old_phi_2q'])/float(r['repaired_phi_2q'])-PHI)<1e-12
        x=float(r['x_P'])
        assert abs(q-2*(1-x)/(4-x))<1e-8
    assert abs(float(records(out,'age')[0]['log_integral_Gyr'])-13.805)<1e-4
    raw=records(out,'h_points')
    assert len(raw)==41 and sum(t['kind']=='CC' for t in raw)==31
    z,y,sd=(np.array([float(p[k]) for p in raw]) for k in ('z','observed','error'))
    for m,label in [(M,'nested_BL8'),(.315,'April_BL')]:
        # Independently refit on the other forty points.
        for j in range(len(y)):
            idx=np.arange(len(y))!=j
            f=E(z,m)
            h0=np.linalg.lstsq((f[idx]/sd[idx])[:,None],y[idx]/sd[idx],rcond=None)[0][0]
            assert abs(h0*f[j]-float(raw[j][label+'_H0_LOO']))<1e-10
    print('10,000 round trips, handovers, unchanged-parent check, q derivative and 82 refits verified.')


def bao(out):
    y=np.loadtxt(source('desi_mean.txt'),usecols=1)
    C=np.loadtxt(source('desi_cov.txt'))
    all_rows=records(out,'desi_residuals')
    # Independent distances by 48-point Gauss-Legendre, then direct normal equations.
    x,w=np.polynomial.legendre.leggauss(48)
    for model in records(out,'desi_fits'):
        m=float(model['M'])
        rows=[r for r in all_rows if r['model']==model['model']]
        assert len(rows)==len(y)==13
        z=np.array([float(r['z']) for r in rows])
        dh=1/E(z,m)
        dm=z/2*((1/E(z[:,None]*(x+1)/2,m))@w)
        f=np.array([{ 'DH':dh,'DM':dm,'DV':np.cbrt(dm*dm*dh*z)}[r['kind'][:2]][j]
                    for j,r in enumerate(rows)])
        a=(f@np.linalg.solve(C,y))/(f@np.linalg.solve(C,f))
        e=y-f*a
        assert abs(e@np.linalg.solve(C,e)-float(model['chi2']))<1.e-9
        np.testing.assert_allclose(f*a,[float(r['prediction']) for r in rows],rtol=1e-12)
        if model['model']=='free_matter':
            assert abs(m-.2975)<.0001 and abs(float(model['h_rd_Mpc'])-101.54)<.01
    print('All 78 distance predictions and all six full-covariance chi-squares verified.')


def published(out):
    # Rounded official table values, with tolerance for archive and release differences.
    ref={'Planck':(.02236,.1202,.3166),'Planck+lensing':(.02237,.1200,.3153),
         'P-ACT-LB':(.02256,.1179,.3032)}
    for name,_,a in chains():
        rows={r['quantity']:r for r in records(out,'posterior') if r['dataset']==name}
        w,b,c,h,m,ns,sig,v=a.T
        means=np.average(a[:,[1,2,4]],axis=0,weights=w)
        assert np.allclose(means,ref[name],atol=[1e-5,1.e-4,3.e-4],rtol=0), (name,means)
        assert np.all(w==w.astype(int))
        for key,values in [('r',c/b),('s',v*(h/100)**2/c),('x_P_all',2/(1+.5*m/v))]:
            r=rows[key]
            # Compare inverse weighted CDF with integer-frequency expansion.
            q=np.quantile(np.repeat(values,w.astype(int)),[.025,.16,.5,.84,.975],method='inverted_cdf')
            np.testing.assert_allclose(q,[float(r[k]) for k in ('p025','p16','median','p84','p975')],rtol=1e-12)
        xy=np.stack((c/b,v*(h/100)**2/c))
        diff=np.array([R,S])-np.average(xy,weights=w,axis=1)
        cov=np.cov(xy,fweights=w.astype(int),ddof=0)
        d2=diff@np.linalg.solve(cov,diff)
        row,=[r for r in records(out,'joint') if r['dataset']==name and r['X']=='r']
        assert abs(d2-float(row['D2']))<1.e-8
        assert (d2<5.991)==(name!='P-ACT-LB')
        paths={r['quantity']:r for r in records(out,'two_routes') if r['dataset']==name}
        for key,values in [('from_B_minus_D',(R*b-c)/(h/100)**2),
                           ('from_V_minus_D',v/S-c/(h/100)**2)]:
            assert abs(float(paths[key]['mean'])-np.average(values,weights=w))<1.e-12
    print('Released density means, weighted quantiles, joint distances and two route differences verified.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O so all checks execute.')
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'
    history()
    geometry(folder)
    bao(folder)
    published(folder)
