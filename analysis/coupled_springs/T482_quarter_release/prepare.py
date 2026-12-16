"""Commit geometric and reduced-chain estimates locally before 3D motion."""
from spring import *
from argparse import ArgumentParser
def archive(mesh=96):
    initial=[r for r in read(OLD/'static_results.csv') if int(r['mesh'])==mesh]
    a={('uniform',0):'plain',('uniform',5):'held_outer',('uniform',-5):'held_inner',
       ('thin ends',0):'thin_outer',('thin centre',0):'thin_inner'}
    return {a[r['layout'],int(r['offset_um'])]:r for r in initial}
def forecasts(out):
    out.mkdir(exist_ok=False)
    rows=[]
    for name,r in archive().items():
        q=np.array([float(r[f'q{j}_pct'])/100 for j in range(1,5)])
        h=2*(q[2]+q[3])
        rows.append(dict(case=name,half=h,quarter=h+.25*(q[1]-q[0])/(q[0]+q[1]),
                         initial_uJ=r['total_uJ'],moving_share=q[0]+q[1]))
    rows={r['case']:r for r in rows}
    for a,(layout,settings) in CASES.items():
        for mesh in [32,64]:
            b=chain(mesh,layout)
            for name,d in settings:
                tr=Trace(b,d)
                tr.survey(8192 if mesh==32 else 16384)
                hits=tr.events(0)
                rows[name]['chain'+str(mesh)]=max(hits,key=lambda r:r['power_uW'])['x'] if hits else None
    for pair in PAIRS:
        outer,inner=[rows[pair+'_'+k] for k in ('outer','inner')]
        assert abs(inner['moving_share']-outer['moving_share'])<.0001
        assert abs(float(inner['initial_uJ'])/float(outer['initial_uJ'])-1)<(.0001 if pair=='held' else .002)
    save(out/'forecasts.csv',list(rows.values()))
    (out/'freeze.json').write_text(json.dumps(hashes(out),indent=2)+'\n')
def hashes(out):
    files=[HERE/'PLAN.md',HERE/'spring.py',HERE/'prepare.py',OLD/'static_results.csv',
           OLD/'static_check.py',WIRE/'mechanics.py',out/'forecasts.csv']
    return {f.name:sha(f) for f in files}
def locked(out):
    assert hashes(out)==json.loads((out/'freeze.json').read_text())
    return read(out/'forecasts.csv')
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    out=p.parse_args().out
    forecasts(out)
    print((out/'forecasts.csv').read_text())
