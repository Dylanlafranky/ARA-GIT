"""Rebuild the tests without a network, leaving all old inputs alone."""
import csv
import math
import collapse, cuts, mergers, before_trapping
from collapse import close, R, horizon_t, OUT

def rows(name):
    with (OUT/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def check():
    if not __debug__: raise SystemExit('Assertions required. Run without -O.')
    main=collapse.follow()
    collapse.boundaries()
    samples=collapse.tides()
    collapse.pressure()
    cuts.comparison()
    sims=mergers.check()
    before_trapping.early()
    before_trapping.mismatched_energy()
    before_trapping.radial_growth()
    # Direct time finite differences of both R and the mass label of a boundary.
    # Compare with the sweep found from the local tidal changes.
    for target in (.25,.75):
        i=0 if target<.5 else -1
        t=-.25
        dt=1e-6
        lo,hi=[collapse.roots(t+sgn*dt)[i] for sgn in (-1,1)]
        dR=(R(hi,t+dt)-R(lo,t-dt))/(2*dt)
        dL=(R(hi,t)-R(lo,t))/(2*dt)
        close(dR,3 if target>.5 else -3)
        close(dL,4 if target>.5 else -2)
        case=next(r for r in samples if r['profile']=='graded' and r['m']==target)
        close(case['predicted_sweep'],dL,2e-7)
    assert len(samples)==70
    assert sum(1 for r in samples if r['original_rel_error']>=.0002)==1
    assert max(r['relative_error'] for r in samples)<2e-8
    close(main['event_R'],1.9952233944673852)
    close(main['event_dR_dt'],.03861527114365)
    assert main['inner_R']<main['outer_R']<main['event_R']<main['surface_R']
    close(horizon_t(.5),-1/3)
    states=rows('slice.csv')
    assert sum(r['local']=='future trapped' for r in states)==199
    assert sum(r['local']=='marginal' for r in states)==2
    rays=rows('two_signals.csv')
    assert all(float(r['start_out'])>0 for r in rays)
    assert [int(r['escapes']) for r in rays]==[0,1]
    for r in rows('directions.csv'):
        if float(r['C'])==1:
            close(float(r['X']),1)
            close(float(r['Y']),2 if float(r['U'])>0 else 0)
    for r in rows('pressure.csv'):
        close(float(r['perfect_fluid_sweep']),-(1+3*float(r['w']))/2,2e-9)
    common=[row for row in sims if row['branch']=='C' and row['stride']==1]
    assert sum(r['n'] for r in common)==34862
    assert sum(r['growth_above_c'] for r in common)==0
    assert sum(r['late_n'] for r in common)==2830
    assert .15060<max(r['peak_rate'] for r in common)<.15061
    print('All black hole checks passed, including the preserved pressure and frame counterexamples.')

if __name__=='__main__': check()
