"""T476: acquire one public v2 EOC archive; no measurement member is opened.
Source: Luh & Blank, DOI 10.35097/1969, requested 2026-09-09.
Public RADAR metadata were inspected before measurement acquisition.
"""
from pathlib import Path
import hashlib, json, urllib.request, shutil, datetime
ROOT=Path(__file__).resolve().parent
URL='https://radar.kit.edu/radar-backend/archives/CoNQplSNoVeXExyV/retrieveFile/15a3gtgdzdeffbr8'
EXPECTED_BYTES=93167507
EXPECTED_MD5='b4f42914c8eaf176fd47e33e6f112d7c'

def integrity(path):
    raw=path.read_bytes()
    if len(raw)!=EXPECTED_BYTES or hashlib.md5(raw).hexdigest()!=EXPECTED_MD5:
        raise RuntimeError('Archive does not match published size/MD5; do not extract measurements')
    if raw[:4]!=b'PK\x03\x04':raise RuntimeError('Not a ZIP archive')
    return hashlib.sha256(raw).hexdigest()
def main():
    src=ROOT/'sources'; src.mkdir(exist_ok=True)
    dst=src/'cell_eocv2.zip'; manifest=src/'acquisition.json'
    if not dst.exists():
        part=src/'cell_eocv2.zip.partial'
        request=urllib.request.Request(URL,headers={'User-Agent':'ARA T476 reproducible public research'})
        with urllib.request.urlopen(request,timeout=120) as response, part.open('wb') as output:
            shutil.copyfileobj(response,output)
        integrity(part)
        part.replace(dst)
    digest=integrity(dst)
    if manifest.exists():
        assert json.loads(manifest.read_text())['sha256']==digest, 'source changed'
    else:
        manifest.write_text(json.dumps({'doi':'10.35097/1969','url':URL,'bytes':dst.stat().st_size,'publisher_md5':EXPECTED_MD5,'publisher_size_and_md5_verified':True,'sha256':digest,'acquired_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'measurement_members_opened':False},indent=2))
    print(dst.name,dst.stat().st_size,digest)
if __name__=='__main__': main()
