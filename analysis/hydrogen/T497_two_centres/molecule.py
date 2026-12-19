"""Fixed-proton H2+ in atomic units. Real axial states, even and odd.
Laguerre x Legendre Galerkin variational calculation, no fitted energies.
"""
import os
for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"

from functools import lru_cache
import numpy as np
from scipy.special import roots_laguerre, roots_legendre, eval_legendre
from scipy.linalg import eigh
from numpy.polynomial.laguerre import lagvander

HA_EV = 27.211386245981
TIME_FS = 0.02418884326586
COARSE = (12, 9, 1.25)
FINE = (18, 13, 1.15)


@lru_cache(None)
def grid(N, M):
    # t=alpha*(xi-1). Remove exp(-t/2) from wavefunctions into the weights.
    t, wt = roots_laguerre(2*N+14)
    L = lagvander(t,N-1)
    dL = -np.cumsum(L,axis=1) + .5*L
    # dL stores derivative of exp(-t/2)L_i(t) after removing exp(-t/2).
    y, w = roots_legendre(2*M+4)
    half, wh = (y+1)/2, w/2
    return t,wt,L,dL,y,w,half,wh


def angular(y, degrees):
    return np.stack([np.sqrt(l+.5)*eval_legendre(int(l),y)
                     for l in degrees],axis=-1)


def sandwich(mat, weights):
    return mat.T @ (weights[:,None]*mat)


class Molecule:
    def __init__(self,R,config=FINE):
        self.R = R
        self.c = c = R/2
        N,M,s = config
        self.alpha = a = R*s
        t,wt,L,dL,y,w,half,wh = grid(N,M)
        self.x = x = 1+t/a
        self.L = L
        self.wt = wt
        self.half = half
        self.wh = wh
        X = sandwich(L,wt*x)
        X2 = sandwich(L,wt*x*x)
        # Kinetic gradient and attraction multiplied by the volume weight.
        Tr = sandwich(dL,wt*(x*x-1)*a*a)/(2*c*c)
        self.T = {}
        self.V = {}
        self.E = {}
        self.radial = {}
        self.degrees = {}
        for j in (0,1):
            ell = self.degrees[j] = np.arange(j,2*M,2)
            Y = angular(y,ell)
            S = np.kron(X2,np.eye(M)) - np.kron(np.eye(N),sandwich(Y,w*y*y))
            T = np.kron(Tr,np.eye(M)) + np.kron(np.eye(N),np.diag(ell*(ell+1)/(2*c*c)))
            V = np.kron((-2/c)*X,np.eye(M))
            vals,vecs=eigh(T+V,S,subset_by_index=[0,0],check_finite=True)
            v=vecs[:,0]
            self.E[j]=float(vals[0])
            self.T[j]=float(v @ T @ v)
            self.V[j]=float(v @ V @ v)
            # Weight wt absorbs the common exponential. Common normalization
            # of physical waves is sqrt(alpha/(2*pi*c^3)).
            F=L@v.reshape(N,M)
            if F[0]@angular(1.,ell)<0:
                F=-F
            self.radial[j]=F
            assert abs(self.E[j]-self.T[j]-self.V[j])<2e-10
        self.total=self.E[0]+1/R
        self.delta=self.E[1]-self.E[0]
        self.virial=2*self.T[0]+self.V[0]+1/R

    def amplitude(self,j,eta):
        return self.radial[j]@angular(eta,self.degrees[j]).T

    def overlap_above(self,z):
        """Integral of g*u from plane z outwards. Valid for |z|<=R/2."""
        assert abs(z)<=self.c
        # At each xi, eta ranges from z/(c xi) to 1. g*u is odd in eta.
        start=z/(self.c*self.x[:,None])
        y=start+(1-start)*self.half[None,:]
        w=self.wt[:,None]*self.wh[None,:]*(1-start)*(self.x[:,None]**2-y*y)
        vals=[np.einsum("ij,ikj->ik",self.radial[j],angular(y,self.degrees[j]))
              for j in (0,1)]
        return float(np.sum(w*vals[0]*vals[1]))

    def midpoint_current(self):
        # eta=0. d/dz=(c xi)^(-1) d/deta, dA=2 pi c^2 xi dxi.
        g=self.amplitude(0,0.)
        l=self.degrees[1]
        deriv=np.sqrt(l+.5)*l*eval_legendre(l-1,0.)
        up=self.radial[1]@deriv
        return float(np.dot(self.wt,g*up)/(2*self.c**2))

    def properties(self):
        x,y=self.x[:,None],self.half[None,:]
        c=self.c
        w=self.wt[:,None]*self.wh[None,:]*(x*x-y*y)
        g,u=[self.amplitude(j,self.half) for j in (0,1)]
        assert np.max(abs(2*np.array([np.sum(w*f*f) for f in (g,u)])-1)) < 1e-9
        z=c*x*y
        rho2=c*c*(x*x-1)*(1-y*y)
        avg=lambda f:float(2*np.sum(w*g*g*f))
        S=float(np.sum(w*g*u))
        assert 0<S<.50000001
        # The positive-half overlap sets coherent 50/50 oscillation amplitude.
        dip=float(2*np.sum(w*g*u*z))
        T=self.T[0]
        V=self.V[0]
        vtot=V+1/self.R
        swing=2*S
        j=self.midpoint_current()
        assert abs(S-self.overlap_above(0))<1e-10
        contrast=swing
        return dict(R_a0=self.R,total_Ha=self.total,g_Ha=self.E[0],u_Ha=self.E[1],
                    kinetic_Ha=T,attraction_Ha=V,repulsion_Ha=1/self.R,
                    gap_Ha=self.delta,oscillator_strength=2*self.delta*dip**2/3,
                    removal_eV=-self.E[0]*HA_EV,dissociation_margin_eV=(-.5-self.total)*HA_EV,
                    rms_mid_a0=np.sqrt(avg(z*z+rho2)),rms_z_a0=np.sqrt(avg(z*z)),
                    rms_one_transverse_a0=np.sqrt(avg(rho2)/2),
                    rms_nearest_a0=np.sqrt(avg((c*(x-y))**2)),
                    mean_nearest_a0=avg(c*(x-y)),mean_either_a0=avg(c*x),
                    mean_inv_sum_a0=avg(2*x/(c*(x*x-y*y))),
                    virial_full_x=4*T/(2*T+abs(vtot)),virial_electron_x=4*T/(2*T+abs(V)),
                    virial_residual_Ha=self.virial,
                    left_right_x=2*np.sum(w*g*g),action_half_width_hbar=c*np.sqrt(2*T),
                    wavelength_over_R=np.pi/(c*np.sqrt(2*T)),overlap_right=S,
                    min_right=.5-S,max_right=.5+S,swing=swing,swing_90_10=.6*contrast,
                    half_beat_fs=np.pi*TIME_FS/self.delta,cycles_per_fs=self.delta/(2*np.pi*TIME_FS),
                    peak_flow_per_fs=S*self.delta/TIME_FS,plane_flow_per_fs=j/TIME_FS,
                    current_rel_error=abs(j/(S*self.delta)-1))
