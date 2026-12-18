"""Compare April's escape boundary, July's exterior chart and two oriented cuts."""
import math, csv, json
from collapse import ROOT,save,close

def pair(U,Gamma):
    denom=U*U+Gamma*Gamma
    if denom==0: raise ValueError('Both normal derivatives vanish')
    plus=U+Gamma
    minus=U-Gamma
    X=2*U**2/denom
    Y=2*plus**2/(plus**2+minus**2)
    C=1+plus*minus
    close((X-1)**2+(Y-1)**2,1)
    close((X-1)*denom,C-1)
    if plus<0 and minus<0: state='future trapped'
    elif plus>0 and minus>0: state='past trapped'
    elif plus==0: state='outgoing marginal'
    elif minus==0: state='ingoing marginal'
    else: state='untrapped'
    return dict(U=U,Gamma=Gamma,L_out=plus,L_in=minus,X=X,Y=Y,S=denom,C=C,classification=state)

def comparison():
    rows=[]
    raw=(ROOT.parent/'GR_NEWTON_ARA_COMPACTNESS_EXAMPLES.csv').open(encoding='utf-8-sig')
    with raw:
        for line in csv.DictReader(raw):
            C=float(line['compactness_u'])
            close(2*C,float(line['connection_allocation_proposed']),2e-13)
            close(2-2*C,float(line['time_allocation_proposed']),2e-13)
            rows.append(dict(case=line['name'],compactness=C,July_C=2*C,July_T=2*(1-C),July_half_C=C))
    save('exterior.csv',rows)
    # Use the existing two-sphere launch rates as a sign convention check.
    launch=json.loads((ROOT.parent/'connection_scale_octave_2026-12-16'/'paths.json').read_text(encoding='utf-8'))
    assert 0<launch['a_launch']<1
    with (ROOT.parent/'connection_scale_octave_2026-12-16'/'launch_rates.csv').open(encoding='utf-8') as f:
        ridge=next(r for r in csv.DictReader(f) if r['event']=='acceleration')
    close(float(ridge['q']),0)
    close(pair(1.,1.)['L_out'],float(ridge['light_out']))
    close(pair(2.,1.)['L_in'],float(ridge['light_in']))
    close(pair(1.,1.)['L_out'],float(ridge['outer_boundary']))
    close(pair(2.,1.)['L_in'],float(ridge['inner_boundary']))
    cases=[]
    for z in (.5,math.sqrt(.5),1.,math.sqrt(2),2.):
        for sign,label in [(1,'flat expanding universe'),(-1,'infall from rest at infinity')]:
            r=pair(sign*z,1.)
            close(r['C'],z*z)
            cases.append(dict(model=label,**r))
    save('directions.csv',cases)
    print('Same scale, opposite sides of time',cases[-2],cases[-1])
    # Timelike radial geodesics in Schwarzschild. Gamma=E on the chosen outward radial axis.
    obs=[]
    for C in (.25,.5,.8,1.,1.1,1.25,1.5,2.,2.5,4.):
        for E in (.25,.5,1.,1.5,2.):
            if E*E-1+C<0:continue
            u=-math.sqrt(E*E-1+C)
            r=pair(u,E)
            close(r['C'],C)
            if C==1: close(r['X'],1.);close(r['Y'],0.)
            if C>1: assert r['L_out']<0 and r['L_in']<0
            if C>2: assert abs(u)>1
            obs.append(dict(R_over_rs=1/C,E=E,**r))
    save('observers.csv',obs)
    # Test the boost-invariant side and the minimum possible |U| in the trapped region.
    # A radial Lorentz boost multiplies the two light derivatives by reciprocal factors.
    tested=0
    for j in range(1,401):
        C=j/100
        U=-math.sqrt(C)
        for i in range(-30,31):
            b=i/10
            V=U*math.cosh(b)+math.sinh(b)
            G=math.cosh(b)+U*math.sinh(b)
            close(V+G,(U+1)*math.exp(b),1e-10)
            close(V-G,(U-1)*math.exp(-b),1e-10)
            close(V*V-G*G,C-1,1e-10)
            if C>1: assert V<0 and V*V>=C-1-1e-10
            if C>2: assert V<-1
            tested+=1
        if C>1:
            # Axis where the spatial derivative vanishes. Interior observer need not
            # have fallen from infinity. This is the local lower bound, not a static clock.
            b=math.atanh(1/math.sqrt(C))
            close(math.cosh(b)+U*math.sinh(b),0.)
            close(U*math.cosh(b)+math.sinh(b),-math.sqrt(C-1))
    print('Observer tests',tested)
    try: pair(0.,0.)
    except ValueError: pass
    else: raise AssertionError('Undefined normalisation accepted')

if __name__=='__main__':
    comparison()
