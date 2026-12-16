"""Small-displacement wire. All dynamics use SI units and never see an ARA target."""
from dataclasses import dataclass
import math
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import eigsh, splu, LinearOperator

E, NU, RHO = 2.0e11, 0.30, 7800.
R, WIRE, TIP = .020, .001, .00010
AREA = math.pi * WIRE**2
I = math.pi * WIRE**4 / 4
J = 2*I
G = E / (2*(1+NU))

def element(d):
    """B maps two [displacement, rotation] vectors to six energy amplitudes.
    U = |B q|^2/2. Bending includes both chord shear of the Hermite
    interpolant (relative slope) and its end slope difference.
    """
    h = np.linalg.norm(d)
    a = d/h
    b = np.cross([0.,0.,1.],a)
    b /= np.linalg.norm(b)
    c = np.cross(a,b)
    B = np.zeros((6,12))
    B[0,6:9] = np.sqrt(E*AREA/h)*a
    B[1,9:] = np.sqrt(G*J/h)*a
    for i, transverse in enumerate((b,c)):
        rot = np.cross(a,transverse)
        B[i+2,9:] = np.sqrt(E*I/h)*rot
        B[i+4,6:9] = np.sqrt(12*E*I/h**3)*transverse
        B[i+4,9:] = -np.sqrt(3*E*I/h)*rot
    B[:,:6] = -B[:,6:]
    B[4:,3:6] = B[4:,9:]
    # Each end receives half the mass and half the sectional inertia.
    M = np.zeros((6,6))
    M[:3,:3] = np.eye(3)*AREA
    M[3:,3:] = I*np.eye(3)+(J-I)*np.outer(a,a)
    return B, M*(RHO*h/2)

@dataclass
class Modes:
    n: int
    mesh: int
    xyz: np.ndarray
    mwire: float
    compliance: float
    ref: float
    freq: np.ndarray
    tip: np.ndarray
    u: np.ndarray
    strain: np.ndarray

def solve(n,pitch_mm,cap,mesh,count):
    """Nodes begin at the moving end. Only z is free there, all DOF fixed at far end."""
    ne = n*mesh
    turn = np.arange(ne+1)/mesh
    xyz = np.column_stack((R*np.cos(2*np.pi*turn), R*np.sin(2*np.pi*turn),
                           pitch_mm*.001*turn))
    data = [element(d) for d in np.diff(xyz,axis=0)]
    B, Me = (np.array(x) for x in zip(*data))
    mwire = 2*Me[:,0,0].sum()
    indices = 6*np.arange(ne)[:,None] + np.arange(12)
    shape = (6*(ne+1),)*2
    keep = np.r_[2,6:6*ne]
    def assemble(local):
        r = np.broadcast_to(indices[:,:,None],local.shape)
        c = np.broadcast_to(indices[:,None,:],local.shape)
        A = coo_matrix((local.ravel(), (r.ravel(),c.ravel())),shape=shape).tocsc()
        return A[keep,:][:,keep]
    K = assemble(B.transpose(0,2,1) @ B)
    m = np.zeros_like(B,shape=(ne,12,12))
    m[:,:6,:6] = m[:,6:,6:] = Me
    m[0,2,2] += cap*mwire
    M = assemble(m)
    # Scale the rotation variables for conditioning, then undo after solving.
    scale = np.where(keep%6>=3,1/R,1.)
    D = diags(scale,format='csc')
    K, M = (D@A@D for A in (K,M))
    decomp = splu(K)
    f = np.zeros(len(keep))
    f[0] = 1
    C = decomp.solve(f)[0]
    ref = 1/math.sqrt(C*(cap+1/3)*mwire)
    inv = LinearOperator(K.shape,matvec=decomp.solve,dtype=float)
    val, V = eigsh(K,k=count,M=M,sigma=0.,which='LM',OPinv=inv,
                   v0=np.random.default_rng(479).normal(size=len(f)),tol=1e-11)
    assert val.min() > 0
    order = np.argsort(val)
    val, V = val[order], V[:,order]
    assert np.max(abs(V.T @ (M@V) - np.eye(count))) < 1e-6
    Q = np.zeros((shape[0],count))
    Q[keep] = scale[:,None]*V
    strain = B @ Q[indices]
    # Re-evaluate eigenvalues as strain norms, avoiding subtraction in q'Kq.
    w = np.sqrt((strain**2).sum(axis=(0,1)))
    return Modes(n,mesh,xyz,mwire,C,ref,w,Q[2],Q.reshape(ne+1,6,count)[:,:3],strain)

class Trace:
    """Gram matrices aggregate adjacent elements. Time y = omega_ref * seconds."""
    def __init__(self, modes, smooth, steps, sign=1, single=False):
        self.ref = modes.ref
        self.m = modes
        w = modes.freq
        filt = np.exp(-.5*(smooth*w/modes.ref)**2)
        amp = modes.tip*filt/(w*w)
        if single:
            i = np.argmax((amp*w)**2)
            amp = amp * (np.arange(len(w))==i)
        # Extension is a negative displacement because the fixed end is at +z.
        amp *= -sign*TIP/(modes.tip@amp)
        k = np.flatnonzero(abs(w*amp) > 1.e-13*np.max(abs(w*amp)))
        self.k = k
        self.r = w[k]/modes.ref
        self.modal = .5*(w[k]*amp[k])**2
        self.U0 = self.modal.sum()
        self.vertices = modes.u[:,:,k]*amp[k]
        self.z = self.vertices[::modes.mesh//4,2,:]
        S = (modes.strain[:,:,k]*amp[k]).reshape(4*modes.n,-1,len(k))
        self.gram = S.transpose(0,2,1) @ S / (2*self.U0)
        self.y = np.linspace(0,np.pi,steps+1)
        p = self.r[:,None]*self.y
        co = np.cos(p)
        der = -self.r[:,None]*np.sin(p)
        # Quarter-turn elastic energy divided by initial whole energy and d/dy.
        # Symmetric off-diagonal products enter twice.
        a,b = np.triu_indices(len(k))
        wt = self.gram[:,a,b]*np.where(a==b,1.,2.)
        self.e = np.empty((4*modes.n,steps+1))
        self.de = np.empty_like(self.e)
        chunk = max(32,1600000//len(a))
        for lo in range(0,len(self.y),chunk):
            span = slice(lo,lo+chunk)
            ca, cb = co[a,span], co[b,span]
            self.e[:,span] = wt @ (ca*cb)
            self.de[:,span] = wt @ (der[a,span]*cb+ca*der[b,span])
        self.axial = self.z @ co
        self.total = self.e.sum(axis=0)
        self.dtotal = self.de.sum(axis=0)
        kinetic = (self.modal/self.U0) @ np.sin(p)**2
        self.err = float(np.max(abs(self.total + kinetic - 1)))
        self.filter_at_last = float(filt[-1])

    def at(self,y):
        arg = self.r*y
        c = np.cos(arg)
        dc = -self.r*np.sin(arg)
        g = self.gram @ c
        return g@c, 2*(g@dc), self.z@c

    def positions(self,y):
        return self.vertices @ np.cos(self.r*y)

    def wave(self, y):
        """Independent scalar whole energy in the mode representation."""
        return float(self.modal @ (np.cos(self.r*y)**2)/self.U0)
