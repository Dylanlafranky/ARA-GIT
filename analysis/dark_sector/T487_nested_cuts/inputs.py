"""Pin public research files. Read only numeric samples from the two archives."""
from pathlib import Path
import hashlib
import json
import sys
import tarfile
import zipfile
import numpy as np

HERE=Path(__file__).resolve().parent
SOURCES=json.loads((HERE/'sources.json').read_text(encoding='utf-8'))
DIGESTS={
    'planck.zip':'52cf6793f14e250ffc1436ce7f6fe6d92f6a066c433ec9efc66e4178f3d45a1f',
    'act_lb.tar.gz':'19d68fad804ea88696cf85f1dade107676bde4db86904e9f26a9041afc870b2a',
    'desi_cov.txt':'252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509',
    'desi_mean.txt':'9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585'
}


def source(key,fetch=False):
    path=HERE/('data' if key.endswith('.txt') else 'downloads')/key
    if fetch and not path.exists():
        from urllib.request import urlopen
        with urlopen(SOURCES[key],timeout=180) as f:
            blob=f.read(80_000_000)
        if hashlib.sha256(blob).hexdigest()!=DIGESTS[key]:
            raise ValueError('Unexpected content '+key)
        path.parent.mkdir(exist_ok=True)
        with path.open('xb') as f:
            f.write(blob)
    with path.open('rb') as f:
        h=hashlib.sha256()
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    if h.hexdigest()!=DIGESTS[key]:
        raise ValueError('Hash mismatch '+key)
    return path


def planck(lensing=False):
    name='plikHM_TTTEEE_lowl_lowE'+('_lensing' if lensing else '')
    root='base/'+name+'/base_'+name
    with zipfile.ZipFile(source('planck.zip')) as z:
        assert b'burn_removed=T' in z.read(root+'.properties.ini')
        header=['weight','neglog']+[s.split()[0].strip('*') for s in
           z.read(root+'.paramnames').decode().splitlines() if s.strip()]
        use=[header.index(n) for n in ['weight','omegabh2','omegach2','H0','omegam',
                                       'ns','sigma8','omegal']]
        for i in range(1,5):
            with z.open(root+f'_{i}.txt') as f:
                a=np.loadtxt(f,usecols=use)
            yield i,a


def act():
    tag='p-actbase-l-b_lcdm_class'
    with tarfile.open(source('act_lb.tar.gz'),'r:gz') as t:
        for m in t:
            if m.name not in [f'{tag}/{tag}.{i}.txt' for i in range(1,5)]:
                continue
            assert m.isfile() and m.size<40_000_000
            with t.extractfile(m) as f:
                head=f.readline().decode().lstrip('#').split()
                assert 'chi2__bao.desi_2024_bao_all' in head
                use=[head.index(n) for n in ['weight','omega_b','omega_cdm','H0','Omega_m',
                                                'n_s','sigma8']]
                a=np.loadtxt(f,usecols=use)
            # NASA DR6.02 readme line 304. Remove the initial 10% of stored rows per chain.
            a=a[int(.1*len(a)):]
            yield int(m.name.split('.')[-2]),np.column_stack((a,1-a[:,4]))


def chains():
    for name,parts in [('Planck',planck()),('Planck+lensing',planck(True)),('P-ACT-LB',act())]:
        batches=dict(parts)
        assert sorted(batches)==[1,2,3,4]
        samples=np.vstack([batches[i] for i in sorted(batches)])
        assert np.isfinite(samples).all() and (samples[:,0]>0).all()
        assert np.max(abs(samples[:,4]+samples[:,7]-1))<.0002
        yield name,batches,samples


if __name__=='__main__':
    for key in DIGESTS:
        print(source(key,fetch='--fetch' in sys.argv))
    for name,_,a in chains():
        print(name,len(a),np.average(a[:,1:],axis=0,weights=a[:,0]))
