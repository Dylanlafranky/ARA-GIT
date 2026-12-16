"""Run the historical programs in isolation. No writes in the source directories."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD=ROOT/'archive/numbered_tests'
ORDER=['65','106','107','118','119','120','121','122','123','243BL',
       *['243BL'+str(i) for i in range(2,9)],'243BL19','243BL21']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    programs=[]
    for prefix in ORDER:
        source,=OLD.glob(prefix+'_*.py')
        programs.append(source)
    programs.extend(ROOT/'Mapping'/name for name in
                    ['galactic_rotation_phi_test.py','galactic_structure_time_phi_test.py'])
    log=[]
    with tempfile.TemporaryDirectory(prefix='ara487_replay_') as staging:
        folder=Path(staging)
        for f in programs:
            local=folder/f.name
            original=digest(f)
            shutil.copyfile(f,local)
            assert digest(local)==original
            result=subprocess.run([sys.executable,'-I','-B','-X','utf8',local.name],cwd=folder,
                                  capture_output=True,timeout=150,check=False)
            transcript=out/(f.stem+'.txt')
            stdout=result.stdout.decode('utf-8').replace(str(folder),'<scratch>').replace('\r\n','\n')
            transcript.write_text(stdout,encoding='utf-8',newline='\n')
            stderr=result.stderr.decode('utf-8').replace(str(folder),'<scratch>').replace('\r\n','\n')
            if stderr:
                (out/(f.stem+'.stderr.txt')).write_text(stderr,encoding='utf-8')
            assert original==digest(f)
            row=dict(source=f.relative_to(ROOT).as_posix(),sha256=original,exit=result.returncode,
                     stdout=transcript.name,lines=len(stdout.splitlines()),stderr=bool(stderr))
            log.append(row)
            print(f.stem,result.returncode,len(stdout),stderr[-240:] if stderr else '',flush=True)
        for f in folder.glob('*.json'):
            dest=out/f.name
            shutil.copyfile(f,dest)
            old=ROOT/'Mapping'/f.name
            print(f.name, 'equals stored JSON:', old.is_file() and
                  json.loads(f.read_text(encoding='utf-8'))==json.loads(old.read_text(encoding='utf-8')))
    with (out/'index.csv').open('x',encoding='utf-8',newline='') as handle:
        w=csv.DictWriter(handle,fieldnames=list(log[0]))
        w.writeheader()
        w.writerows(log)
    assert not any(r['exit'] for r in log)


if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'replay')
