"""Two-electron spatial singlets in atomic units. Fixed nuclei.
Gaussian primitives in six dimensions, symmetrized before solving.
"""
import os
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name]="1"

from functools import lru_cache
from math import pi
import numpy as np
from scipy.special import erf, ndtr, roots_legendre
from scipy.linalg import eigh

EV=27.211386245981


def basis(R,level):
    """Each exponent triple means a|r1|^2+b|r2|^2+c|r1-r2|^2
    in coordinates displaced by the two Gaussian centres. No energy fits."""
    d=R/2
    shapes=[(-d,d), (d,d)] if R else [(0.,0.)]
    rows=[]
    scales=np.geomspace(.003 if R==0 else .045,2500.,[13,17,21][level] if R==0 else [10,13,16][level])
    for a in scales:
        for b in scales[scales<=a]:
            for A,B in shapes:
                rows.append((a,b,0,A,B))
    count=len(rows)
    # Include both correlation signs and tight pair factors.
    s=np.geomspace(.012 if not R else .09,5.,[3,4,5][level])
    cs=[[.12,1.,10.],[.05,.4,3.,25.],[.04,.22,1.4,9.,60.]][level]
    for a in s:
        for b in s[s<=a]:
            for c in [-.45*a*b/(a+b),*cs]:
                for A,B in shapes:
                    if A!=B and c>2: continue
                    rows.append((a,b,c,A,B))
    if R:
        # Axial polarization, including Gaussians centred between nuclei.
        z=np.geomspace(.11,2.5,[3,4,5][level])
        for a in z:
            for b in z:
                rows.extend([(a,b,0,0,d),(a,b,0,.65*d,-d)])
                if level>0:
                    rows.extend([(a,b,0,.65*d,d),(a,b,0,1.22*d,-d)])
                if b<=a:
                    rows.append((a,b,.3,0,0))
                    if level>0:
                        rows.append((a,b,0,0,0))
                    if level>1:
                        rows.extend([(a,b,0,.65*d,-.65*d),(a,b,.12,.65*d,-.65*d)])
    return np.asarray(rows),count


def inv(a,b,c):
    det=a*b-c*c
    return b/det,a/det,-c/det,det


def params(rows):
    a,b,c,x,y=rows
    a,b,c=a+c,b+c,-c
    return (a,b,c,x,y,*inv(a,b,c))


def core(A,B):
    """Overlap, kinetic, combined centre and one-component covariance."""
    a,b,c,x,y,ia,ib,ic,det=A
    k,l,m,u,v,ik,il,im,detb=B
    h,j,t,detp=inv(a+k,b+l,c+m)
    D,E,F,_=inv(ia+ik,ib+il,ic+im)
    dx,dy=x-u,y-v
    s=D*dx+F*dy
    q=F*dx+E*dy
    overlap=(16*det*detb/detp**2)**.75*np.exp(-s*dx-q*dy)
    kinetic=3*(D+E)-2*(s*s+q*q)
    return overlap,kinetic,x-ia*s-ic*q,y-ic*s-ib*q,h*.5,j*.5,t*.5


def coulomb(d,v):
    z=abs(d)/np.sqrt(2*v)
    return np.divide(erf(z),abs(d),out=np.sqrt(2/(np.pi*v)),where=z>1e-10)


@lru_cache(None)
def rule(n):
    return roots_legendre(n)


def opposite(x,y,v,w,h,n):
    # Opposite signs for a bivariate normal via correlation integration.
    rho=h/np.sqrt(v*w)
    if np.max(abs(rho))>=1:
        raise ArithmeticError("Invalid Gaussian covariance")
    if np.max(abs(x))+np.max(abs(y))==0:
        return .5-np.arcsin(rho)/np.pi
    a=x/np.sqrt(v)
    b=y/np.sqrt(w)
    pa=ndtr(a)
    pb=ndtr(b)
    base=pa*(1-pb)+(1-pa)*pb
    upper=.5*np.arcsin(rho)
    total=0.
    nodes,weights=rule(n)
    for node,weight in zip(nodes,weights):
        angle=upper*(node+1)
        total+=weight*np.exp(-.5*(a*a+b*b-2*np.sin(angle)*a*b)/np.cos(angle)**2)
    return base-upper*total/np.pi


def matrices(R,level):
    rows,count=basis(R,level)
    A=params(rows.T[:,:,None])
    ns=[0.] if not R else [-R/2,R/2]
    N=len(rows)
    mats=np.zeros((4,N,N))
    transforms=[]
    # One-sided group sum is enough for invariant operators (projector squared).
    for i in [False,True]:
        for sign in ([1,-1] if R else [1]):
            r=rows[:,[1,0,2,4,3]] if i else rows.copy()
            r[:,3:]*=sign
            B=params(r.T[:,None,:])
            transforms.append(B)
            S,T,x,y,v,w,h=core(A,B)
            en=-sum(coulomb(x-z,v)+coulomb(y-z,w) for z in ns)
            ee=coulomb(x-y,v+w-2*h)
            mats[0]+=S
            mats[1]+=S*T
            mats[2]+=S*en
            mats[3]+=S*ee
    return A,transforms,mats,count


def ground(mats,repulsion=1.,cut=1e-10):
    S,T,N,W=mats
    d=1/np.sqrt(np.diag(S))
    ratio=d[:,None]*d[None,:]
    s,P=eigh(S*ratio)
    keep=s>cut
    X=d[:,None]*(P[:,keep]/np.sqrt(s[keep]))
    H=T+N+repulsion*W
    e,vec=eigh(X.T@H@X,subset_by_index=(0,0))
    vec=X@vec[:,0]
    assert abs(vec@S@vec-1)<2e-8
    return float(e[0]),vec,int(sum(keep))


def run(R,level=1,details=True,control=False,quadrature=16,cut=1e-10):
    A,group,M,k=matrices(R,level)
    enuc=1/R if R else 0.
    energy,vec,rank=ground(M,0 if control else 1,cut)
    out=dict(R_a0=R,level=level,repulsion=int(not control),size=len(vec),
             rank=rank,total_Ha=energy+enuc)
    if not details:
        return out
    S,K,V,J=[float(vec@m@vec) for m in M]
    T=V+(0 if control else J)+enuc
    assert abs(K+T-out['total_Ha'])<1e-7
    out.update(kinetic_Ha=K,attraction_Ha=V,ee_Ha=J,nn_Ha=enuc,virial_x=4*K/(2*K+abs(T)))
    acc=np.zeros(9)
    for B in group:
        O,_,x,y,v,w,h=core(A,B)
        pair=O*vec[:,None]*vec[None,:]
        avg=lambda q:np.sum(pair*q)
        axis=.5*(v+w+x*x+y*y)
        transverse=(v+w)*.5
        sep2=(x-y)**2+3*(v+w-2*h)
        # <|z|> of each normal, averaged over the two electron labels.
        folded=lambda d,s:np.sqrt(2*s/pi)*np.exp(-d*d/(2*s))+d*erf(d/np.sqrt(2*s))
        near2=axis+2*transverse+R**2/4-R*.5*(folded(x,v)+folded(y,w))
        other=opposite(x,y,v,w,h,quadrature)
        transverse_split=.5-np.arcsin(h/np.sqrt(v*w))/pi
        # The signed half-space operator is not inversion invariant. Restore the
        # projection on the bra by averaging each term with its reflection.
        marginal=lambda z,s:ndtr(z/np.sqrt(s))+ndtr(-z/np.sqrt(s))
        # Mean radius of a displaced 3D isotropic normal distribution.
        mean_r=lambda d,s:folded(d,s)+s*coulomb(d,s)
        acc+=np.array([avg(axis),avg(transverse),avg(sep2),avg(near2),avg(other),
                       avg(transverse_split),avg((marginal(x,v)+marginal(y,w))*.25),
                       avg((mean_r(x,v)+mean_r(y,w))/2),avg(mean_r(x-y,v+w-2*h))])
    axis,perp,r12,near,p,pt,pr,rmean,rpair=acc
    assert 0<=p<=1 and 0<=pt<=1 and abs(pr-.5)<1e-7, (p,pt,pr)
    out.update(rms_mid_a0=np.sqrt(axis+2*perp),rms_nearest_a0=np.sqrt(near),
               rms_z_a0=np.sqrt(axis),rms_one_transverse_a0=np.sqrt(perp),
               rms_pair_a0=np.sqrt(r12),right_x=2*pr,opposite_z=p,opposite_transverse=pt,
               pair_x=2*p,pair_transverse_x=2*pt,mean_mid_a0=rmean,mean_pair_a0=rpair)
    return out
