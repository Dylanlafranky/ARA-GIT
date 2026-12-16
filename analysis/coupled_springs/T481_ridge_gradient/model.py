"""Static preparation and readout for T481. Energy modes are mass-normalised."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import csv,hashlib,sys,math
from dataclasses import dataclass
import numpy as np
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parent
SPRING=ROOT.parent/'T479_coil_grandchild'
OLD=ROOT.parent/'T480_spring_ridge'/'results'
sys.path.insert(0,str(SPRING))
from mechanics import solve, TIP
WIDTHS=(10,15,20,25,30)
SPECS={48:(96,4096),96:(128,8192),192:(160,16384)}

def read(p):
    with p.open(encoding='utf8') as f:
        return list(csv.DictReader(f))
def write(p,records):
    with p.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def grid():
    for n in (4,6,8,10,12):
        for pitch in (11,19):
            for permille in (25,100,250,400):
                yield f'N{n:02}P{pitch}R{permille:03}',n,pitch,permille/1000

@dataclass
class Basis:
    turns:int
    omega:np.ndarray
    tip:np.ndarray
    strain:np.ndarray
    ref:float
    z:np.ndarray

def helix(n,pitch,load,mesh):
    m=solve(n,pitch,load,mesh,SPECS[mesh][0])
    return Basis(n,m.freq,m.tip,m.strain,m.ref,m.u[::mesh//4,2,:])

def chain(n,load,per_turn):
    # Compliance 1, total wire mass 1. Index 0 moves, index L fixed.
    L=n*per_turn
    mass=np.full(L,1./L)
    mass[0]=load+.5/L
    diag=2*L/mass
    diag[0]*=.5
    off=-L/np.sqrt(mass[:-1]*mass[1:])
    lam,vec=eigh_tridiagonal(diag,off,select='i',select_range=(0,min(96,L)-1))
    q=vec/np.sqrt(mass[:,None])
    z=np.vstack([q,np.zeros((1,q.shape[1]))])
    strain=math.sqrt(L)*np.diff(z,axis=0)
    return Basis(n,np.sqrt(lam),q[0],strain,1/math.sqrt(load+1/3),z[::per_turn//4])

class Initial:
    """All initial conditions and spatial predictions, no motion required."""
    def __init__(self,b,s):
        self.n=b.turns
        self.ref=b.ref
        self.filter=np.exp(-.5*(s*b.omega/b.ref)**2)
        amp=b.tip*self.filter/b.omega**2
        amp*=-TIP/(b.tip@amp)
        k=np.flatnonzero(abs(b.omega*amp)>1.e-13*max(abs(b.omega*amp)))
        self.r=b.omega[k]/b.ref
        self.q=amp[k]
        self.z0=b.z[:,k]@self.q
        self.modal=.5*(self.q*b.omega[k])**2
        self.S=(b.strain[...,k]*self.q).reshape(b.turns,-1,len(k))
        self.turn_uj=.5e6*(self.S.sum(axis=2)**2).sum(axis=1)
        self.total=self.turn_uj.sum()*1e-6
        self.u0=self.turn_uj/self.turn_uj.sum()
        self.front=2*(1-self.u0.cumsum()[:-1])
        assert abs(self.z0[0]+TIP)<1e-11

def falls(t,signal,fn):
    ids=np.flatnonzero((signal[:-1]>0)&(signal[1:]<=0))
    for i in ids:
        l,r=t[i:i+2]
        a,b=fn(l),fn(r)
        if a*b<=0:
            yield brentq(fn,l,r,xtol=1.e-13)
        elif min(abs(a),abs(b))<1.e-10:
            yield l if abs(a)<abs(b) else r
        else:
            raise ArithmeticError('bad root interval')

class Release:
    """Independent energy traces per turn. Time variable y = omega_ref t."""
    def __init__(self,a,steps):
        self.init=a
        self.n=a.n
        self.r=a.r
        self.G=a.S.transpose(0,2,1)@a.S/(2*a.total)
        norm=a.modal/a.total
        self.norm=norm
        y=np.linspace(0,math.pi,steps+1)
        rate=norm@(self.r[:,None]*np.sin(2*self.r[:,None]*y))
        self.stop=next(falls(y,rate,lambda t:float(norm@(self.r*np.sin(2*self.r*t)))))
        self.y=np.linspace(0,self.stop,steps+1)
        arg=self.r[:,None]*self.y
        c=np.cos(arg)
        d=-self.r[:,None]*np.sin(arg)
        e,r=[],[]
        for g in self.G:
            gc=g@c
            e.append((gc*c).sum(axis=0))
            r.append(-2*(gc*d).sum(axis=0))
        self.u=np.array(e)
        self.rate=np.array(r)
        self.x=2*self.u.sum(axis=0)
        self.error=np.max(abs(self.x/2+norm@np.sin(arg)**2-1))
        assert self.error<1.e-5 and np.diff(self.x).max()<1.e-6
    def at(self,y):
        q=np.cos(self.r*y)
        g=self.G@q
        return g@q,2*(g@(self.r*np.sin(self.r*y)))
    def passage(self,target):
        if self.x[-1]>target:
            return None
        return brentq(lambda t:2*self.norm@(np.cos(self.r*t)**2)-target,0,self.stop,xtol=1.e-13)
    def trade(self,j):
        # j whole turns on moving side. Require the same direction and activity as T480.
        m=self.G[j-1]-self.G[j]
        def fn(t):
            return 2*(np.cos(self.r*t)@m@(self.r*np.sin(self.r*t)))
        events=[]
        for y in falls(self.y,self.rate[j-1]-self.rate[j],fn):
            u,r=self.at(y)
            if min(r[j-1:j+1])>1.e-7 and fn(y-1.e-7)>0>fn(y+1.e-7):
                events.append((r[j],y,u))
        if not events:
            return None
        best=max(events,key=lambda item:item[0])
        return best,events[0],len(events)
