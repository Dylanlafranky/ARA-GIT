"""Independent background diagnostic with the 13 DESI DR2 BAO summaries."""
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar,brentq
from scipy.stats import chi2
from inputs import source
from nested import E, E_from_parent, PHI, M, PI_B, PI_D, ARCHIVE, write


def shape(z,observable,m,use_parent=False):
    hubble=E_from_parent if use_parent else lambda u:E(u,m)
    dh=1/hubble(z)
    dm=quad(lambda u:1/hubble(u),0,z,epsabs=1.e-12)[0]
    return {'DM_over_rs':dm, 'DH_over_rs':dh, 'DV_over_rs':(z*dm**2*dh)**(1/3)}[observable]


def run(out):
    data=np.loadtxt(source('desi_mean.txt'),dtype=[('z',float),('y',float),('type','U16')])
    y=data['y']
    cov=np.loadtxt(source('desi_cov.txt'))
    assert cov.shape==(13,13) and np.allclose(cov,cov.T)
    L=np.linalg.cholesky(cov)
    yw=np.linalg.solve(L,y)

    def profile(m,parent=False):
        f=np.array([shape(z,t,m,parent) for z,t in zip(data['z'],data['type'])])
        fw=np.linalg.solve(L,f)
        a=(fw@yw)/(fw@fw)
        w=yw-a*fw
        return w@w,a,a*f

    def loss(m):
        return profile(m)[0]

    opt=minimize_scalar(loss,bounds=(.05,.7),method='bounded',options={'xatol':1e-12})
    assert opt.success
    m0=opt.x
    assert np.allclose(profile(M)[2],profile(M,True)[2],rtol=1e-13,atol=0)
    bounds=[]
    for d in (1.,3.84):
        def eq(m):
            return loss(m)-opt.fun-d
        bounds.append(dict(delta_chi2=d,lower=brentq(eq,.05,m0),best=m0,upper=brentq(eq,m0,.7)))
    write(out,'desi_intervals.csv',bounds)
    models={'free_matter':m0,'fixed_BL8':M,'pi_alternative':PI_B+PI_D,
            'AprilBL8_normalized':sum(ARCHIVE[:2])/sum(ARCHIVE),
            'AprilBL_standard':.315,'early_BL_inverse_phi_squared':PHI**-2}
    summaries=[]
    residuals=[]
    for name,m in models.items():
        q,a,pred=profile(m,name=='fixed_BL8')
        dof=len(y)-1-int(name=='free_matter')
        summaries.append(dict(model=name,M=m,amplitude=a,h_rd_Mpc=2997.92458/a,
                          chi2=q,dof=dof,p_gof=chi2.sf(q,dof),delta_chi2=q-opt.fun))
        for point,obs,sd,p in zip(data,y,np.sqrt(np.diag(cov)),pred):
            residuals.append(dict(model=name,z=point['z'],kind=point['type'],observed=obs,
                                  prediction=p,residual=obs-p,marginal_sd=sd))
    write(out,'desi_fits.csv',summaries)
    write(out,'desi_residuals.csv',residuals)
