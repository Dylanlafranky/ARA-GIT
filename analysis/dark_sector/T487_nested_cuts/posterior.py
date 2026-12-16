"""Project published flat LCDM posteriors. No refit of the exponents."""
import math
import numpy as np
from inputs import chains
from nested import B,D,V,M,PHI,R,S,XD,XP,FIXED,cuts,landmarks,write

# ACT DR6 (2503.14452, Table 5). Rounded summaries transcribed as published.
# omega_b, sd, omega_c, sd, Omega_m, sd, Omega_b, Omega_c, Omega_L, n_s, sd, sigma8
ACT5=[
 ('ACT',.02259,.00017,.1238,.0021,.337,.013,.0517,.283,.663,.9666,.0077,.8263),
 ('Planck_in_ACT5',.02237,.00015,.1200,.0014,.3158,.0085,.04937,.2650,.6841,.9651,.0044,.8151),
 ('W-ACT',.02263,.00012,.1220,.0018,.326,.011,.05075,.2737,.674,.9660,.0046,.8221),
 ('P-ACT',.02250,.00011,.1193,.0012,.3116,.0071,.04920,.2610,.6883,.9709,.0038,.8149),
 ('P-ACT-LB',.02256,.00011,.1179,.0009,.3032,.0048,.04847,.2534,.6967,.9743,.0034,.8126),
 ('P-ACT-LB2',.02258,.00010,.1174,.0006,.3003,.0035,.04821,.2507,.6997,.9752,.0030,.8119)]
NS=1-(1-math.pi/(2*math.sqrt(3)))/S
SIGMA8=PHI/2
SIGMA8_120=math.pi/(2*S)


def published():
    for label,b,db,c,dc,m,dm,ob,oc,ov,ns,dns,sig in ACT5:
        # Cauchy-Schwarz gives sd(c-R*b) <= dc+R*db, for any correlation.
        yield dict(dataset=label,omega_b=b,sd_b=db,omega_c=c,sd_c=dc,M=m,sd_M=dm,
                   Omega_b=ob,Omega_c=oc,Omega_lambda=ov,ns=ns,sd_ns=dns,sigma8=sig,
                   ratio_of_means_c_b=c/b,ratio_of_means_v_c=ov/oc,
                   residual=c-R*b,sd_upper=dc+R*db,min_abs_standardized=abs(c-R*b)/(dc+R*db),
                   signed_M_offset_in_sd=(M-m)/dm,signed_ns_offset_in_sd=(NS-ns)/dns)


def project(a):
    w,wb,wc,h0,m,ns,sig,v=a.T
    h2=(h0/100)**2
    b,c=wb/h2,wc/h2
    xd,xp=cuts(b,c,v)
    r,s=wc/wb,v/c
    xt,pt=cuts(b,m-b,v)
    arch=landmarks(b,c,v)
    p=dict(omega_b=wb,omega_c=wc,H0=h0,B=b,D=c,V=v,M_all=m,M_bc=b+c,other_matter=m-b-c,
           r=r,s=s,alpha=np.log(r)/np.log(PHI),beta=np.log(s)/np.log(PHI),
           x_D=xd,x_P_bc=xp,x_P_all=pt,
           r_all=(m-b)/b,s_all=v/(m-b),x_D_all=xt,
           z_acc_all=(2*v/m)**(1/3)-1,z_acc_bc=arch['acceleration'],
           z_pair_inverse_phi=arch['inverse_phi_pair'],z_pair_equal=arch['pair_equal'],
           z_total_equal=(v/m)**(1/3)-1,
           z_gap_bc=arch['acceleration']-arch['inverse_phi_pair'],
           handover_ratio_bc=(1+arch['acceleration'])/(1+arch['inverse_phi_pair']),
           ns=ns,sigma8=sig,sigma8_T120=sig)
    return w,p


def targets():
    arch=landmarks(*FIXED)
    return dict(B=B,D=D,V=V,M_all=M,M_bc=M,r=R,s=S,alpha=3.5,beta=2.,
                x_D=XD,x_P_bc=XP,x_P_all=XP,r_all=R,s_all=S,x_D_all=XD,
                z_acc_all=arch['acceleration'],z_acc_bc=arch['acceleration'],
                z_pair_inverse_phi=arch['inverse_phi_pair'],z_pair_equal=arch['pair_equal'],
                z_total_equal=arch['total_density_equal'],
                z_gap_bc=arch['acceleration']-arch['inverse_phi_pair'],
                handover_ratio_bc=(XD/PHI)**(1/3),
                ns=NS,sigma8=SIGMA8,sigma8_T120=SIGMA8_120)


def marginal(w,x):
    mean=np.average(x,weights=w)
    sd=np.sqrt(np.average((x-mean)**2,weights=w))
    i=np.argsort(x)
    cdf=np.cumsum(w[i])/w.sum()
    q=x[i[np.searchsorted(cdf,[.025,.16,.5,.84,.975])]]
    return dict(mean=mean,sd=sd,p025=q[0],p16=q[1],median=q[2],p84=q[3],p975=q[4])


def ellipse(name,w,p,key1,key2):
    # Weighted posterior population covariance, not the MC error on the mean.
    xy=np.column_stack((p[key1],p[key2]))
    centre=np.average(xy,axis=0,weights=w)
    z=xy-centre
    cov=(z.T*w)@z/w.sum()
    inv=np.linalg.inv(cov)
    shift=np.array([targets()[key1],targets()[key2]])-centre
    d2=shift@inv@shift
    radius=np.sum((z@inv)*z,axis=1)
    return dict(dataset=name,X=key1,Y=key2,meanX=centre[0],meanY=centre[1],
                varX=cov[0,0],varY=cov[1,1],covXY=cov[0,1],
                correlation=cov[0,1]/math.sqrt(cov[0,0]*cov[1,1]),
                D2=d2,inside_gaussian95=d2<=5.991465,
                empirical_D2_95=marginal_radius(radius,w,.95),
                weight_inside_fixed_radius=np.average(radius<=d2,weights=w))


def marginal_radius(x,w,prob):
    i=np.argsort(x)
    return x[i[np.searchsorted(np.cumsum(w[i]),prob*w.sum())]]


def run(out):
    write(out,'act_table5.csv',published())
    ms=[]
    js=[]
    diagnostics=[]
    paths=[]
    for name,parts,a in chains():
        for i,part in sorted(parts.items()):
            w,p=project(part)
            diagnostics.append(dict(dataset=name,chain=i,rows=len(w),weight=sum(w),
                          **{k:np.average(p[k],weights=w) for k in ('omega_b','omega_c','M_all','r','s')}))
        w,p=project(a)
        # Exploratory triangulation prompted by the joint results. Propagate the
        # differences within the same samples so shared uncertainties cancel.
        a_b=R*p['B']
        a_v=p['V']/S
        tests={'D_from_B':a_b,'D_from_V':a_v,'D_in_fit':p['D'],
               'from_B_minus_D':a_b-p['D'],'from_V_minus_D':a_v-p['D'],
               'from_B_minus_from_V':a_b-a_v,'V_over_B':p['V']/p['B']}
        for key,x in tests.items():
            paths.append(dict(dataset=name,quantity=key,**marginal(w,x)))
        for key,x in p.items():
            assert np.isfinite(x).all()
            stats=marginal(w,x)
            test=targets().get(key)
            flag='' if test is None else stats['p025']<=test<=stats['p975']
            ms.append(dict(dataset=name,quantity=key,**stats,fixed=test,inside95=flag))
        for pair in [('r','s'),('x_D','x_P_bc'),('r_all','s_all'),('x_D_all','x_P_all')]:
            js.append(ellipse(name,w,p,*pair))
    write(out,'posterior.csv',ms)
    write(out,'joint.csv',js)
    write(out,'chain_check.csv',diagnostics)
    write(out,'two_routes.csv',paths)
