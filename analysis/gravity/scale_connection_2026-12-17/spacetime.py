"""Two constructive counterexamples. The metrics and the late expansion are test cases."""
from pathlib import Path
import math
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'connection_scale_octave_2026-12-16'))
from return_paths import integral, light_distance, arrival
from lunar import save_csv

def clocks():
    # c=1. Metric is Omega(x)^2 times Minkowski. The 4-volume density is Omega^4.
    profiles=[('flat',0.),('redistributed',.8)]
    rows=[]
    intervals=[]
    for label,a in profiles:
        def W(x):
            return 1+a*math.sin(2*math.pi*x)**3
        def omega(x):
            return W(x)**.25
        volume=integral(W,0.,1.)
        assert abs(volume-1)<1e-12
        for x in (0,.25,.5,.75,1):
            # Fixed x. An ideal reflection has no delay. A is at x=0.
            # The null paths have |dx/dt|=1 for both metrics.
            rate=omega(x)
            rows.append(dict(model=label,x=x,total_volume=volume,volume_density=W(x),
                             proper_seconds_per_coordinate_second=rate,
                             echo_on_A_clock=2*x*omega(0),slice_length=integral(omega,0,x)))
            if x in (0.,.5,1.):
                assert math.isclose(rate,1.)
        for n in (1,2,4,8,32,128):
            # What error results if only the average volume of each cell is known?
            e=0.
            for i in range(n):
                mean_W=n*integral(W,i/n,(i+1)/n,128)
                estimate=mean_W**.25
                for j in range(101):
                    e=max(e,abs(estimate-omega((i+j/100)/n)))
            intervals.append(dict(model=label,cells=n,max_sampled_abs_rate_error=e))
    save_csv('clock_profiles.csv',rows)
    save_csv('clock_resolution.csv',intervals)
    print('Same volume and endpoints, quarter-point clocks',rows[6]['proper_seconds_per_coordinate_second'],
          rows[8]['proper_seconds_per_coordinate_second'])

B=4.
HB=math.sqrt((1+2/B**3)/3)
P0=3/(B**3+2)
P=.9

def late_H(b):
    if b<=B:
        return math.sqrt((1+2/b**3)/3)
    return HB*(b/B)**(-P)*math.exp((P-P0)*(1-B/b))

def late_extra(b,panels=1024):
    # Change variables z=(B/b)^(1-p). For p=.9 this removes the endpoint singularity.
    low=(B/b)**.1
    return 10/(B*HB)*integral(lambda z:math.exp(-(P-P0)*(1-z**10)),low,1.,panels)

def futures():
    before=light_distance(1/B)
    original=light_distance(0.)
    alt=before+late_extra(math.inf)
    assert 1<before<original<2<alt
    assert arrival(1)[0]<B
    # Matching H, its first derivative and thus acceleration.
    epsilon=1e-5
    side=[(late_H(B+sgn*epsilon)-HB)/(sgn*epsilon) for sgn in [-1,1]]
    assert max(abs(q+P0*HB/B) for q in side)<1e-6
    assert abs(alt-before-late_extra(math.inf,4096))<1e-9
    assert math.isclose(P,.9)
    lo=B
    hi=B
    while before+late_extra(hi)<2:
        hi*=2
    for _ in range(55):
        mid=(lo+hi)/2
        if before+late_extra(mid)<2:
            lo=mid
        else:
            hi=mid
    # Independent integral of dJ = d(log b)/(b H) to the finite return.
    v=integral(lambda z:math.exp(-z)/late_H(math.exp(z)),math.log(B),math.log(hi),4096)
    assert abs(before+v-2)<1e-10
    rows=[]
    for b in [1.,arrival(.5)[0],arrival(1.)[0],B,8.,16.,hi,math.inf]:
        ref=light_distance(1/b)
        rows.append(dict(scale_since_launch=str(b),standard_J=ref,
                         alternative_J=ref if b<=B else before+late_extra(b),
                         standard_q=3/(b**3+2)-1,alternative_q=(3/(b**3+2) if b<=B else P-(P-P0)*B/b)-1))
    save_csv('future_reach.csv',rows)
    print('Shared through b=4, J=',before,'Total reach:',original,alt,'Alternative echo b=',hi)

if __name__=='__main__':
    clocks()
    futures()
