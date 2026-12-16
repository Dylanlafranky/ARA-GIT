"""Fetch only pinned public calibration inputs; verify against the recorded SHA-256 manifest."""
from pathlib import Path
import hashlib,json,urllib.request,shutil
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'sources';SRC.mkdir(exist_ok=True)
PINNED=json.loads((ROOT/'results/source_manifest.json').read_text())['files']
FILES={'cell_plsv2.zip':'juxdw51w2ec8gedg','cfg.zip':'w049egbgr21pfcm2','Data_Structure_v05.3.xlsx':'47dn6826v0sgdd87'}
for name,fid in FILES.items():
    dst=SRC/name
    if not dst.exists():
        url=f'https://radar.kit.edu/radar-backend/archives/CoNQplSNoVeXExyV/retrieveFile/{fid}'
        request=urllib.request.Request(url,headers={'User-Agent':'ARA battery calibration replication'})
        temp=dst.with_suffix(dst.suffix+'.partial')
        with urllib.request.urlopen(request,timeout=180) as response,temp.open('wb') as output:
            shutil.copyfileobj(response,output)
        if hashlib.sha256(temp.read_bytes()).hexdigest()!=PINNED[name]['sha256']:
            raise RuntimeError(f'Source hash mismatch: {name}; partial file retained for audit')
        temp.replace(dst)
    assert hashlib.sha256(dst.read_bytes()).hexdigest()==PINNED[name]['sha256'], name
    print(name,'verified')
