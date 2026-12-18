"""Regenerate the results and check independent calculations. No web access."""
import sys, math, csv
from pathlib import Path
import numpy as np
import lunar, challenge, turn, spacetime, inspect_miss, edges

def read(filename):
    with (lunar.OUT/filename).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def independent():
    rows=[]
    for system,year,folder,satellite,bodies in (
            ('moon2025',2025,'','moon',['sun']),
            ('moon2016',2016,'earth2016','moon',['sun']),
            ('callisto2025',2025,'jupiter2025','callisto',list(challenge.STRENGTH))):
        # Compare grid refinements. The 48-step result is still the scored forecast.
        for step in (1,4,12):
            saved=read(f'{system}_challenge_{step*6}h.csv')
            _,fine=challenge.evaluate(system,year,folder,satellite,bodies,step,96,write=False)
            for path in ('sum_circle','sum_drift','sum_line'):
                coarse=np.array([float(r[path]) for r in saved])
                flips=np.count_nonzero(np.sign(coarse)!=np.sign(fine[path]))
                rows.append(dict(system=system,hours=step*6,path=path,
                                 changed_signs=flips,max_abs_change=float(np.max(abs(coarse-fine[path])))))
        # Independent sign calculation at t=3h using distances and angles.
        # No solar GM, no angular normal estimated from an endpoint.
        p=lunar.read_states(satellite,folder,year)
        s=lunar.read_states('sun',folder,year)
        truth=read(f'{system}_challenge_6h.csv')
        count=0
        for (q,v),(sun,u),row in zip(p,s,truth):
            q=np.asarray(q)
            v=np.asarray(v)
            qh=q+10800*v
            sh=np.asarray(sun)+10800*np.asarray(u)
            # Compare squared distances and use Lagrange's identity for the oriented projection.
            length_side=2*(sh@qh)-qh@qh
            direction=(q@qh)*(v@sh)-(q@sh)*(v@qh)
            prediction=np.sign(length_side*direction)
            assert prediction==np.sign(float(row['sun_half']))
            count+=int(prediction==np.sign(float(row['actual'])))
        print('Independent single Sun signs',system,count,'/',len(truth))
    lunar.save_csv('integration_check.csv',rows)
    print('Signs changed under refinement:',sum(r['changed_signs'] for r in rows))

def test_scores():
    scores={(r['system'],int(r['hours']),r['method']):r for r in read('challenge_scores.csv')}
    for name,hours,rule,hits in [
        ('moon2025',6,'sum_start',1431),('moon2025',6,'sum_half',1460),
        ('moon2016',6,'sum_half',1464),('moon2016',72,'sum_half',120),
        ('moon2025',72,'sum_half',119),('callisto2025',6,'sum_half',1444),
        ('callisto2025',6,'sum_circle',1459),('callisto2025',72,'sum_circle',120)]:
        assert int(scores[name,hours,rule]['hits'])==hits
    intervals=read('lunar_6h.csv')
    assert sum(int(r['h_wrong']) for r in intervals)==29
    assert all(not int(r['h_wrong']) or int(r['x_switch'])+int(r['y_switch'])==1 for r in intervals)
    assert sum(float(r['actual_dh'])*float(r['actual_dw'])<0 for r in intervals)==661
    report=[]
    for system in ('moon2025','moon2016','callisto2025'):
        rows=read(f'{system}_challenge_6h.csv')[1:]
        for case in ('reversed','same'):
            group=[r for r in rows if (float(r['actual'])*float(r['persistence'])<0)==(case=='reversed')]
            report.append(dict(system=system,case=case,count=len(group),
                               **{k:sum(float(r['actual'])*float(r[k])>0 for r in group)
                                  for k in ('sum_start','sum_half','sum_line','sum_circle','sum_drift')}))
    lunar.save_csv('changes_of_sign.csv',report)
    for source in (lunar.ROOT/'before.md',lunar.ROOT/'challenge_before.md'):
        assert source.is_file()
    print('Directional counts and exceptions verified.')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimisation so checks are active.')
    print(sys.version.split()[0],np.__version__)
    lunar.main()
    challenge.main()
    inspect_miss.inspect()
    turn.one_centre()
    turn.triples()
    turn.fields()
    spacetime.clocks()
    spacetime.futures()
    independent()
    edges.boundaries()
    edges.line_failure()
    test_scores()
