"""T482. Eigensolutions of the beam and reduced axial model from actual held shapes."""
from pathlib import Path
import sys, csv, json, hashlib
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu, eigsh, LinearOperator
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'T481B_static_feasibility'
WIRE=HERE.parent/'T479_coil_grandchild'
sys.path.append(str(WIRE))
from mechanics import element, TIP, R, WIRE as wire_radius, G
CASES={'plain':([1]*4,[('plain',0),('held_outer',5),('held_inner',-5)]),
       'ends':([.9,1,1,.9],[('thin_outer',0)]),
       'centre':([1,.9,.9,1],[('thin_inner',0)])}
PAIRS=('held','thin')
def read(p):
    with p.open(encoding='utf8') as f:
        return list(csv.DictReader(f))
def save(p,rows):
    with p.open('x',encoding='utf8',newline='') as f:
        d=csv.DictWriter(f,fieldnames=rows[0].keys())
        d.writeheader()
        d.writerows(rows)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def beam(mesh,scales,modes):
    ne=8*mesh
    t=np.arange(ne+1)/mesh
    xyz=np.column_stack((R*np.cos(2*np.pi*t),R*np.sin(2*np.pi*t),.011*t))
    B,m=(np.array(a) for a in zip(*(element(d) for d in np.diff(xyz,axis=0))))
    ratio=np.repeat(scales,2*mesh).astype(float)
    B[:,0]*=ratio[:,None]
    B[:,1:]*=ratio[:,None,None]**2
    m[:,:3,:3]*=ratio[:,None,None]**2
    m[:,3:,3:]*=ratio[:,None,None]**4
    mass=2*m[:,0,0].sum()
    MI=np.zeros((ne,12,12))
    MI[:,:6,:6]=MI[:,6:,6:]=m
    MI[0,2,2]+=.1*mass
    idx=6*np.arange(ne)[:,None]+np.arange(12)
    keep=np.r_[2,6:6*ne]
    row,col=np.broadcast_arrays(idx[:,:,None],idx[:,None,:])
    D=diags(np.where(keep%6>=3,1/R,1.))
    def assemble(blocks):
        a=coo_matrix((blocks.ravel(),(row.ravel(),col.ravel())),shape=(6*(ne+1),)*2).tocsc()
        return (D@a[keep,:][:,keep]@D).tocsc()
    K=assemble(B.transpose(0,2,1)@B)
    M=assemble(MI)
    lu=splu(K)
    inv=LinearOperator(K.shape,matvec=lu.solve,dtype=float)
    lam,V=eigsh(K,k=modes,M=M,sigma=0.,which='LM',OPinv=inv,
                v0=np.random.default_rng(482).normal(size=len(keep)),tol=1e-11)
    assert lam.min()>0 and np.max(abs(V.T@(M@V)-np.eye(modes)))<1e-6
    def strain(q):
        u=np.zeros((6*(ne+1),q.shape[1]))
        u[keep,:]=D@q
        return (B@u[idx]).reshape(8,-1,q.shape[1])
    F=np.zeros((len(keep),3))
    F[np.searchsorted(keep, [2,12*mesh+2,36*mesh+2]),np.arange(3)]=1.
    H=lu.solve(F)
    compliance=F.T@H
    ref=1/np.sqrt(compliance[0,0]*mass*(1/3+.1))
    return strain(V),strain(H),compliance,ref

def chain(mesh,scales):
    n=8*mesh
    ratio=np.repeat(scales,2*mesh)
    k=mesh*G*(2*wire_radius)**4/(8*(2*R)**3)*ratio**4
    linkmass=ratio**2/np.sum(ratio**2)
    mass=(linkmass+np.r_[0.,linkmass[:-1]])*.5
    mass[0]+=.1
    d=(k+np.r_[0.,k[:-1]])/mass
    off=-k[:-1]/np.sqrt(mass[:-1]*mass[1:])
    lam,V=eigh_tridiagonal(d,off)
    V/=np.sqrt(mass[:,None])
    nodes=np.array([0,2*mesh,6*mesh])
    H=np.cumsum(((np.arange(n)[:,None]>=nodes)/k[:,None])[::-1],axis=0)[::-1]
    def strain(q):
        return (np.sqrt(k)[:,None]*np.diff(q,axis=0,append=np.zeros((1,q.shape[1])))).reshape(8,mesh,-1)
    return strain(V),strain(H),H[nodes],1/np.sqrt(H[0,0]*(1/3+.1))

class Trace:
    def __init__(self,basis,offset):
        V,H,C,self.ref=basis
        # Solve static equilibrium with one prescribed end displacement
        # and two signed increments from its natural equilibrium.
        z=-TIP*C[:,0]/C[0,0]+np.array([0,offset,-offset])*1e-6
        forces=np.linalg.solve(C,z)
        s=H@forces
        U=.5*(s*s).sum(axis=1)
        self.static=U.sum()
        self.q0=U.reshape(4,2).sum(axis=1)/self.static
        flat=V.reshape(-1,V.shape[-1])
        w=np.sqrt(np.einsum('ij,ij->j',flat,flat))
        amp=(flat.T@s.ravel())/(w*w)
        self.modal=.5*(w*amp)**2
        self.total=self.modal.sum()
        self.frac=self.modal/self.total
        self.w=w
        self.grams=[]
        for i in (3,4):
            v=V[i]*amp
            self.grams.append(v.T@v/(2*self.total))
        self.q=(.5*((V@amp)**2).sum(axis=1)).reshape(4,2).sum(axis=1)/self.total
        self.V=V
        self.amp=amp
        self.tpeak=0.

    def x(self,t):
        return float(2*self.frac@np.cos(self.w*t)**2)

    def total_rate(self,t):
        return float((self.w*self.frac)@np.sin(2*self.w*t))

    def rate(self,t,window):
        w=self.w
        # Windowed difference is exactly the integral of loss rate divided by duration.
        if window:
            c=np.cos(w*(t-window/2))
            d=np.cos(w*(t+window/2))
            return np.array([((c-d)@g@(c+d))/window for g in self.grams])
        c=np.cos(w*t)
        d=2*w*np.sin(w*t)
        return np.array([c@g@d for g in self.grams])

    def survey(self,samples):
        temp=np.linspace(0,np.pi/self.ref,samples+1)
        rate=np.concatenate([(self.w*self.frac)@np.sin(2*self.w[:,None]*part)
                             for part in np.array_split(temp,16)])
        ii=np.flatnonzero((rate[:-1]>0)&(rate[1:]<=0))[0]
        self.stop=brentq(self.total_rate,temp[ii],temp[ii+1],xtol=1e-15)
        self.ridge=brentq(lambda t:self.x(t)-1,0,self.stop,xtol=1e-15) if self.x(self.stop)<1 else None
        self.time=np.linspace(0,self.stop,samples+1)
        raw=[]
        for part in np.array_split(self.time,16):
            phase=self.w[:,None]*part
            c=np.cos(phase)
            d=2*self.w[:,None]*np.sin(phase)
            a,b=(g@c for g in self.grams)
            raw.append(np.vstack((2*self.frac@(c*c),np.sum(a*c,axis=0),np.sum(b*c,axis=0),
                                  np.sum(a*d,axis=0),np.sum(b*d,axis=0))))
        self.arr=np.hstack(raw)
        self.step=self.time[1]
        # Independent check against physical strain at a selection of instants.
        phase=self.w[:,None]*self.time[::max(1,samples//64)]
        E=.5*np.sum((self.V.reshape(-1,len(self.w))@(self.amp[:,None]*np.cos(phase)))**2,axis=0)
        self.err=max(abs(E/self.total+self.frac@np.sin(phase)**2-1))
        assert self.err<1e-5

    def events(self,window):
        if window:
            t=self.time[(self.time>=window/2)&(self.time<=self.stop-window/2)]
            signal=self.arr[1]-self.arr[2]
            v=(np.interp(t-window/2,self.time,signal)-np.interp(t+window/2,self.time,signal))/window
        else:
            t=self.time
            v=self.arr[3]-self.arr[4]
        hits=[]
        def gap(u):
            r=self.rate(u,window)
            return r[0]-r[1]
        for j in np.flatnonzero((v[:-1]>0)&(v[1:]<=0)):
            l=max(t[0],t[j]-self.step*.25)
            h=min(t[-1],t[j+1]+self.step*.25)
            if gap(l)<0 or gap(h)>0: continue
            root=brentq(gap,l,h,xtol=1e-15)
            r=self.rate(root,window)
            if min(r)>1e-7*self.ref and gap(root-1e-11)>0>gap(root+1e-11):
                hits.append(dict(time_ms=root*1000,x=self.x(root),power_uW=r.mean()*self.total*1e6))
        return hits
