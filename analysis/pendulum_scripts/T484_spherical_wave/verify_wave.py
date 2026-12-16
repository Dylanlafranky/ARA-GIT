"""Independent geometry and target checks, plus replay on truncated inputs."""
from pathlib import Path
import sys, json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.io import loadmat
from wave import (prev, OLD, PHASE, CLOCK, LOCAL, DIAG, DT, manifest, training, features,
                  forecast, local_forecasts)
from diagnose import pair, point_at


def rotate(x, y, vec):
    # Rotate reference vectors by the short rotation that sends x to y.
    n = np.cross(x, y)
    s = np.linalg.norm(n, axis=-1)
    theta = np.arctan2(s, np.sum(x*y,axis=-1))
    rv = n/np.where(s>0,s,1)[...,None]*theta[...,None]
    return Rotation.from_rotvec(rv.reshape(-1,3)).apply(vec.reshape(-1,3)).reshape(n.shape)


def arcdeg(x, y):
    return np.degrees(2*np.arcsin(np.clip(np.linalg.norm(x-y,axis=-1)/2,0,1)))


def verify(out):
    assert manifest(out) == json.loads((out/'freeze.json').read_text())
    outputs = ['freeze.json','local_degrees.csv','scores.csv','summary.json','turns_by_step.csv',
               'step_summary.csv','error_parts.csv']
    hashes = {name:prev.sha(out/name) for name in outputs}
    hashes['T483_online_scores'] = prev.sha(OLD/'results/online_scores.csv')
    data = json.loads((out/'summary.json').read_text())
    bank = training()
    assert len(bank['k']) == 98
    paths = np.load(out/'paths.npz')
    forecasts = prev.read(out/'forecasts.csv')
    measured = {(r['run'],int(r['issue'])):r for r in prev.read(out/'scores.csv')}
    local = {(r['run'],int(r['issue']),r['link']):r for r in prev.read(out/'local_degrees.csv')}
    err = dict(prefix=0., geometry=0., transport=0., local_degrees=0., matched=0., peak=0., summary=0.)
    def check(test, u, v, tol=1e-10):
        gap = np.max(np.abs(np.asarray(u)-np.asarray(v)))
        assert gap < tol, (test,gap)
        err[test] = max(err[test],float(gap))
    attr = dict(issued=0, scored=0, local_pairs=0, incomplete=0, interior_forecasts=0)
    for run in prev.TEST:
        t,a = prev.angles(run)
        speed = abs(loadmat(prev.DATA/prev.FILES[run],variable_names=['dTheta1'])['dTheta1'].ravel()[::10])
        turns = prev.turns(a[:,0])
        rows = [r for r in forecasts if r['run']==run]
        ks = np.array([int(r['issue']) for r in rows])
        np.testing.assert_array_equal(ks,paths[run+'_issue'])
        for j,r in enumerate(rows):
            seq = int(r['seq'])
            k = int(r['issue'])
            assert turns[seq][1]==k and prev.turns(a[:k+1,0])[-1]==turns[seq]
            f = features(t[k-180:k+1],a[k-180:k+1],[180])
            values, near = forecast(f,bank)
            for name,v in values.items():
                check('prefix',v[0],float(r[name]))
            for name,ids in near.items():
                assert [int(i) for i in r[name+'_issues'].split()]==list(bank['k'][ids[0]])
            pred,_ = local_forecasts(f)
            for name,p in pred.items():
                check('prefix',p[0],paths[run+'_'+name][j])
            attr['issued'] += 1
            start, dur = float(r['wait']), float(r['duration'])
            assert 0<start<float(r['sphere_delay'])<start+dur
            attr['interior_forecasts'] += 1
            if seq+2>=len(turns):
                assert (run,k) not in measured
                attr['incomplete'] += 1
                continue
            L,R = turns[seq+1][0], turns[seq+2][0]
            i = L+1+np.argmax(speed[L+1:R])
            assert k<L<i<R
            z = measured[run,k]
            for field, val in [('phase',(t[i]-t[L])/(t[R]-t[L])),('delay',t[i]-t[k]),
                               ('left_s',t[L]),('right_s',t[R]),('peak_s',t[i])]:
                check('peak', val,float(z[field]))
            for key in [*(m+'_phase' for m in PHASE),*(m+'_delay' for m in CLOCK),*DIAG]:
                check('peak',float(z[key]),float(r[key]))
            attr['scored'] += 1
        A,B,C,Y = (point_at(t,a,ks+h) for h in [-160,-80,0,80])
        f = features(t,a,ks)
        for p,q in zip((A,B,C),f['points']):
            check('geometry',p,q)
        for p,q,name,h in [(A,B,'w',160),(B,C,'v',80)]:
            axis = np.cross(p,q)
            theta = np.radians(arcdeg(p,q))
            tangent = np.cross(axis,q)*((theta/np.sin(theta))*DT/(t[ks-h+80]-t[ks-h])[:,None])[...,None]
            if name=='w':
                tangent=rotate(B,C,tangent)
            check('transport',tangent,f[name])
        # Check the matching rule independently with rotation matrices.
        x = bank['c'][None]
        y = f['c'][:,None]
        shared = np.linalg.norm(f['ref'][:,None]-bank['ref'][None],axis=2)**2
        pa,pb = f['p'],bank['p'].T
        dist = shared + 4*((pa-pb)/(pa+pb))**2 + (np.radians(arcdeg(x,y))**2).sum(axis=-1)
        for key in ('v','w'):
            v = rotate(x,y,np.broadcast_to(bank[key],(len(ks),)+bank[key].shape))
            dist += np.sum((v-f[key][:,None])**2,axis=(2,3))
        ids = np.argsort(dist,axis=1,kind='stable')[:,:9]
        for j,r in enumerate(rows):
            np.testing.assert_array_equal(bank['k'][ids[j]],[int(v) for v in r['sphere_issues'].split()])
            amt = np.median(abs(bank['shift'][ids[j]]))
            check('matched',.5+np.sign(float(r['old_phase'])-.5)*amt,float(r['sphere_phase']))
        # For equal steps the exact continuation is the reflection 2(B.C)C - B.
        # For unequal steps use Rodrigues rotation about B cross C instead.
        ratio = DT/(t[ks]-t[ks-80])[:,None]
        theta = np.radians(arcdeg(B,C))
        axis = np.cross(B,C)
        axis /= np.linalg.norm(axis,axis=2,keepdims=True)
        q = Rotation.from_rotvec((axis*(theta*ratio)[...,None]).reshape(-1,3))
        check('geometry',q.apply(C.reshape(-1,3)).reshape(C.shape),paths[run+'_arc'])
        gamma = np.arctan2(ratio*np.sin(theta),1+ratio*(1-np.cos(theta)))
        check('geometry',np.degrees(gamma),arcdeg(C,paths[run+'_line']))
        for name in LOCAL:
            expected = np.array([[float(local[run,k,l][name]) for l in ('12','23')] for k in ks])
            check('local_degrees',arcdeg(paths[run+'_'+name],Y),expected,1e-8)
        attr['local_pairs'] += 2*len(ks)
    paths.close()
    assert attr['issued']==348 and attr['scored']==len(measured)==342
    assert len(local)==attr['local_pairs']==696
    for run in ('free',*prev.TEST):
        def select(r):
            return r['run'] in prev.TEST[:2] if run=='free' else r['run']==run
        rows = [r for r in measured.values() if select(r)]
        score = data['swings'][run]
        assert len(rows)==score['n']
        for field, models, dest, factor in [('phase',PHASE,'phase',1), ('delay',CLOCK,'clock',1000)]:
            for name in models:
                result = np.mean([abs(float(r[name+'_'+field])-float(r[field])) for r in rows])*factor
                check('summary',result,score[dest][name]['mae' if factor==1 else 'mae_ms'])
        for link in ('12','23'):
            for model in LOCAL:
                check('summary',np.mean([float(r[model]) for r in local.values() if select(r) and r['link']==link]),
                      data['paths'][run][link][model])
    # A common phase change cannot change the two relative points.
    z = np.array([[.2-.1j,.3+.5j,-.6+.15j]])*np.exp(1j*np.arange(50)[:,None])
    common = float(np.max(abs(pair(z)-pair(z[:1]))))
    assert common<1e-12
    audit = dict(counts=attr, maximum_discrepancy=err, common_rotation_change=common, hashes=hashes)
    saved = out/'audit.json'
    if saved.exists():
        assert json.loads(saved.read_text())['hashes']==hashes
    else:
        prev.dump(saved,audit)
    print(attr,err,'common rotation',common)


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
