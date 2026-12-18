"""Run the complete offline comparison, including numerical and geometric checks."""
from contextlib import redirect_stdout
import csv
import io
import json
import math
from statistics import median
import run as base
import turn
import shape
import maven


def read(name):
    with (base.OUT/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def sanity():
    # Manufactured instantaneous fields with arbitrary local exponents.
    # Outward along x, signed velocity along x and y, no gravity-model fitting.
    for p in (-1, 0, 1, 1.5, 2, 3):
        for vr in (-1200,1200):
            for vt in (-2000,2000):
                g,S=2.5,4e6
                C=g/S
                v=(vr,vt,0)
                a=(-g,0,0)
                j=(p*vr*C,-vt*C,0)
                recovered,_=turn.resolve(v,a,j)
                for k,z in [('S_km',4000),('C_s2',C),('p',p)]:
                    assert math.isclose(recovered[k],z,rel_tol=1e-11,abs_tol=1e-15)
    for v,msg in [((100,0,0),'transverse'),((0,100,0),'radial')]:
        try:
            turn.resolve(v,(-2.5,0,0),(0,-0.0001,0))
        except ValueError as ex:
            assert msg in str(ex)
        else:
            raise AssertionError('Degenerate case must be flagged')
    for args in [(1,0,1,2),(1,1,1,2),(1,-1,1,2)]:
        try:
            base.forward(*args)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid gravity drop')
    # At matched pull, forming pair shares on C and S creates complementary shares.
    for m in [0.1,0.7,1,2,5,19]:
        assert math.isclose(base.share(m,1)+base.share(1/m,1),2)
    # Independent check of the closed orbit integrator against a circular orbit.
    assert abs(turn.predict((4e6,0,0,0,math.sqrt(2.5*4e6),0),2.5,2,2)-2.5)<1e-10


def replay():
    if not __debug__:
        raise RuntimeError('Run Python without optimization to enable the checks')
    sanity()
    with redirect_stdout(io.StringIO()):
        base.run()
        turn.run()
        shape.run()
        maven.run()
    june=json.loads((base.OUT/'summary.json').read_text(encoding='utf-8'))
    july=json.loads((base.OUT/'turn.json').read_text(encoding='utf-8'))
    transfer=json.loads((base.OUT/'maven.json').read_text(encoding='utf-8'))
    assert not june['incomplete'] and not july['excluded'] and not transfer['excluded']
    for body,n in [('Mercury',6),('Mars',7)]:
        for group in [june[body]['5'],june[body]['3'],july[body]['10'],july[body]['20']]:
            assert group['n']==n and group['passed']
        assert july[body]['10']['estimated_beats_fixed']==0
        assert july[body]['10']['max_RK_change_m_s2']<1e-9
    assert len(read('earth.csv'))==8 and june['sevres']['resolved']==0
    assert not june['sevres']['flagged']
    # Compare every orbit estimate with the algebraic radial-step expression.
    for z in read('orbits.csv'):
        d,h,g0,g1=map(float,[z['d_km'],z['h_km'],z['g0'],z['g1']])
        r=d/(math.sqrt(g0/g1)-1)
        assert math.isclose(r,float(z['S_km']),rel_tol=1e-12)
        q=g0*(r/(r+h))**2
        assert math.isclose(q,float(z['sphere_prediction']),rel_tol=1e-12)
    assert len(read('mars_shape.csv'))==7
    for z in read('mars_shape.csv'):
        assert abs(float(z['residual_range_pct']))<abs(float(z['observed_range_shift_pct']))
    mv=read('maven.csv')
    assert len(mv)==22 and transfer['pooled']['improved']==22
    for branch in ['rising pull','falling pull']:
        rows=[z for z in mv if z['branch']==branch]
        assert len(rows)==11 and transfer[branch]['passed']
        assert all((float(z['S_km'])<float(z['range_km']))==(branch=='rising pull') for z in rows)
    for k in ['S_km','corrected_km']:
        print('MAVEN',k,'median absolute km',median(abs(float(z[k])-float(z['range_km'])) for z in mv))
    print('Verified controls, 5 source tables, 13 June and 13 July passes, 8 Earth sites and 22 MAVEN crossings.')
    print('All original failure and ambiguity counts retained.')


if __name__=='__main__':
    replay()
