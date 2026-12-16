"""T487. The three-component late-time model. No fits or data loading here."""
import csv
import math
import numpy as np

PHI=(1+math.sqrt(5))/2
R=PHI**(2+1+1/2)                  # D/B
S=PHI**2                          # V/D at a=1
GAMMA=5.38e-5                     # historical BL8 axes only
ARCHIVE=(.0493,.265,.685)         # B,D,V rounded, sums to 0.9993
PI_B=1-3/math.pi
PI_D=(1-PI_B)/(1+S)
PI=(PI_B,PI_D,S*PI_D)
D=1/(1+1/R+S)
B,V=D/R,S*D
M=B+D
FIXED=(B,D,V)
XD=2*R/(1+R)
XP=2*XD*S/(1+XD*S)
BUDGETS={'April119':(.049,.265,.686),'AprilBL8_reference':ARCHIVE,
         'pi_alternative':PI,'fixed_BL8':FIXED}


def write(out,name,rows):
    rows=list(rows)
    with (out/name).open('x',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def cuts(b,d,v):
    return 2*d/(b+d),4*v/(2*v+b+d)


def inverse(child,parent):
    """Fractional densities of B,D,V from two bounded coordinates."""
    t=(2-parent)/(4-parent)
    return (2-child)*t, child*t, parent/(4-parent)


def accel_shares(child,parent):
    """Unsigned participation, B and D slow expansion, V drives acceleration."""
    return (2-child)*(2-parent)/2, child*(2-parent)/2, parent


def parent_at(z,child=XD,s=S):
    return 2*child*s/(child*s+(1+z)**3)


def E(z,m=M):
    return np.sqrt(m*(1+z)**3+1-m)


def E_from_parent(z,child=XD,s=S):
    x=parent_at(z,child,s)
    return np.sqrt((4/x-1)/(4/parent_at(0,child,s)-1))


def landmarks(b,d,v):
    s=v/d
    return dict(acceleration=(2*v/(b+d))**(1/3)-1,
                inverse_phi_pair=(s*PHI)**(1/3)-1,
                pair_equal=s**(1/3)-1,
                total_density_equal=(v/(b+d))**(1/3)-1,
                phi_pair=(s/PHI)**(1/3)-1)


def track(z,event='grid'):
    g=(1+z)**3
    b,d,v=B*g,D*g,V
    child,parent=cuts(b,d,v)
    fb,fd,fv=accel_shares(child,parent)
    bb,dd,vv=inverse(child,parent)
    assert np.allclose([bb,dd,vv],np.array([b,d,v])/(b+d+v),rtol=1e-12,atol=0)
    assert abs(parent-parent_at(z))<1e-13
    assert abs(g*parent/(child*(2-parent))-S)<1e-12
    assert abs(fb+fd+fv-2)<1e-12
    return dict(event=event,z=z,a=1/(1+z),D_over_B=d/b,V_over_D=v/d,V_over_M=v/(b+d),
                x_D=child,x_P=parent,B_accel_weight=fb,D_accel_weight=fd,V_accel_weight=fv,
                Omega_b=bb,Omega_d=dd,Omega_v=vv,q=(.5*(b+d)-v)/(b+d+v),
                H_over_H0=E_from_parent(z))


def reconstruct(out):
    summaries=[]
    err=[]
    for label,(b,d,v) in BUDGETS.items():
        child,parent=cuts(b,d,v)
        ratios=[(b+d)/v,(d+v)/(b+GAMMA),d/b]
        summaries.append(dict(case=label,B=b,D=d,V=v,raw_sum=b+d+v,
            normalized_M=(b+d)/(b+d+v),D_over_B=d/b,V_over_D=v/d,
            BL8_A1=ratios[0],BL8_A2=ratios[1],BL8_A3a=(d+GAMMA)/(b+v),
            BL8_A3b=(b+d)/(v+GAMMA),BL8_A3c=ratios[2],
            bounded_A1=2*ratios[0]/(1+ratios[0]),bounded_A2=2*ratios[1]/(1+ratios[1]),
            x_D=child,x_P=parent,**landmarks(b,d,v)))
        if label in ['fixed_BL8','pi_alternative']:
            for ref in ['April119','AprilBL8_reference']:
                gaps=100*(np.array([b,d,v])/BUDGETS[ref]-1)
                err.append(dict(case=label,reference=ref,B_signed_pct=gaps[0],
                       D_signed_pct=gaps[1],V_signed_pct=gaps[2],
                       mean_absolute_pct=np.mean(abs(gaps)),largest_absolute_pct=max(abs(gaps))))
    write(out,'budgets.csv',summaries)
    write(out,'historical_errors.csv',err)
    rows=[track(z,k) for k,z in landmarks(*FIXED).items()]
    rows.extend(track(z) for z in [0,.295,.3,.51,.706,.934,1,1.321,1.484,2.33])
    write(out,'handovers.csv',sorted(rows,key=lambda r:r['z'],reverse=True))
    # Change the child, retaking S from V/D so V and M are identical.
    test=[]
    zs=np.linspace(0,2.33,501)
    for fraction in [XD/2,.5,.75,.95]:
        d=M*fraction
        child,parent=cuts(M-d,d,V)
        s=V/d
        dp=np.max(abs(parent_at(zs,child,s)-parent_at(zs)))
        dh=np.max(abs(E_from_parent(zs,child,s)-E(zs)))
        assert max(dp,dh)<1e-13
        test.append(dict(D_share_of_M=fraction,D_over_B=d/(M-d),V_over_D=s,
                         x_D=child,x_P=parent,max_delta_xP=dp,max_delta_E=dh,
                         z_acc=landmarks(M-d,d,V)['acceleration']))
    write(out,'same_parent.csv',test)
    # Historical alternatives, compared on the same rounded inputs only.
    def trial(r):
        d=1/(1+S+1/r)
        values=np.array([d/r,d,S*d])
        return dict(r=r,exponent=math.log(r,PHI),B=d/r,D=d,V=S*d,
                    mean_abs_relative_pct=100*np.mean(abs(values/ARCHIVE-1)))
    best=min((trial(PHI**a) for a in np.linspace(.5,5,10000)),key=lambda row:row['mean_abs_relative_pct'])
    options={'118_six_minus_inverse_phi':6-1/PHI,'BL2_three':PHI**3,
             'BL4_input_ratio':ARCHIVE[1]/ARCHIVE[0],'BL6_grid_min':best['r'],
             'vertical_in_isolation':PHI**1.5,'BL8_additive':R}
    write(out,'historical_routes.csv',[dict(route=k,**trial(r)) for k,r in options.items()])
    # The two equations share D. Multiplying cancels D and gives the third edge.
    assert abs(S*R-V/B)<1.e-12
    assert abs(XD/PHI-((1+rows[0]['z'])/(1+rows[1]['z']))**3)<1e-13
