"""T498 static hydrogen-family calculations. Run in place."""
from pair import run,EV
import sys
from pathlib import Path
import csv
import numpy as np
from scipy.interpolate import make_interp_spline
from scipy.optimize import minimize_scalar

BASE=Path(__file__).resolve().parent
PRIOR=BASE.parent/'T497_two_centres'
sys.path.insert(0,str(PRIOR))
from molecule import Molecule


def save(name,rows):
    with (BASE/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def potential(k=5):
    r,e=np.loadtxt(BASE/'pachucki_table_iv.csv',delimiter=',',skiprows=1,unpack=True)
    assert len(r)==59 and np.all(np.diff(r)>0)
    return make_interp_spline(r,e,k=k)


def main():
    runs=[]
    def calc(r,l,control=False,**kw):
        p=run(r,l,control=control,**kw)
        p['q']=kw.get('quadrature',16)
        runs.append(p)
        print(r,l,p['repulsion'],p['total_Ha'],p['rms_mid_a0'],p['opposite_z'],flush=True)
        return p

    Hminus=[calc(0,k) for k in (0,1,2)][-1]
    ref={'total_Ha':-.5277510165443772,'mean_mid_a0':2.71017827844442,
         'rms_mid_a0':np.sqrt(11.91369967805126),'mean_pair_a0':4.412694497991728,
         'rms_pair_a0':np.sqrt(25.202025291240332),'ee_Ha':.31102150221430005}
    Hminus_det=(-.5-Hminus['total_Ha'])*EV
    atomic=[dict(measure=k,computed=Hminus[k],reference=v,relative_error=Hminus[k]/v-1)
            for k,v in ref.items()]
    for k,v in [('detachment_fixed_Ha_to_eV',(-.5-ref['total_Ha'])*EV),
                ('detachment_lab_eV',.754195)]:
        atomic.append(dict(measure=k,computed=Hminus_det,reference=v,relative_error=Hminus_det/v-1))
    save("hydride_check.csv",atomic)
    # The artificial one-centre control is two independent 1s electrons.
    i=calc(0,2,True)
    assert abs(i['total_Ha']+1)<.0003 and abs(i['opposite_z']-.5)<.001
    curve=potential()
    r2=minimize_scalar(curve,bounds=(1.35,1.45),method="bounded",
                       options={"xatol":1e-10}).x
    rion=float(next(r['R_a0'] for r in csv.DictReader(
        (PRIOR/'landmarks.csv').read_text().splitlines()) if r['landmark']=='full_virial_ridge'))
    comparisons=[]
    for r in [1.,1.4,2.,3.,4.,6.,r2,rion]:
        prior=Molecule(r).properties()
        h2ref=float(curve(r))
        mid=calc(r,1)
        high=calc(r,2)
        control=calc(r,1,True)
        est=high['total_Ha']
        bond=(-1-est)*EV
        ref_bond=(-1-h2ref)*EV
        margin=prior['dissociation_margin_eV']
        detach=(prior["total_Ha"]-est)*EV
        # Two paths from H+p+e to H2 agree by energy conservation.
        assert abs(detach+margin-(.5*EV+bond))<1e-9
        comparisons.append(dict(R_a0=r,H2_ref_Ha=h2ref,H2_est_Ha=est,abs_error_Ha=abs(est-h2ref),
             bond_rel_error=bond/ref_bond-1,H2_bond_eV=bond,H2_ref_bond_eV=ref_bond,
             ion_bond_eV=margin,H2_vertical_detach_eV=detach,
             ion_vertical_detach_eV=prior["removal_eV"],
             ion_rms_a0=prior["rms_mid_a0"],H2_rms_a0=high["rms_mid_a0"],
             ion_rms_near_a0=prior["rms_nearest_a0"],H2_rms_near_a0=high["rms_nearest_a0"],
             H2_rms_axis=high["rms_z_a0"],H2_rms_transverse=high["rms_one_transverse_a0"],
             opposite=high["opposite_z"],opposite_t=high["opposite_transverse"],
             independent_opposite=control["opposite_z"],
             independent_target_Ha=2*prior["g_Ha"]+1/r,
             control_error_Ha=control["total_Ha"]-(2*prior["g_Ha"]+1/r),
             control_rms_rel=control["rms_mid_a0"]/prior["rms_mid_a0"]-1,
             rms_basis_relative_change=high['rms_mid_a0']/mid['rms_mid_a0']-1,
             split_basis_change=high['opposite_z']-mid['opposite_z']))
        if r in (1.4,6.):
            repeat=calc(r,1,quadrature=32)
            assert abs(repeat['opposite_z']-mid['opposite_z'])<1e-5
    save("two_electron_states.csv",runs)
    save("fixed_distance.csv",comparisons)
    for k in ['abs_error_Ha','bond_rel_error','control_error_Ha','control_rms_rel',
              'rms_basis_relative_change','split_basis_change']:
        print(k, max(abs(d[k]) for d in comparisons))
    # A variational minimum, independent of the interpolated reference curve.
    test=minimize_scalar(lambda r:run(r,1,details=False)['total_Ha'],
                         bounds=(1.3,1.5),method="bounded",options={"xatol":2e-5})
    assert test.success
    print('minima',test.x,r2,rion)
    values=[dict(method="variational_medium",R_a0=test.x,U_Ha=test.fun),
            dict(method="published_curve",R_a0=r2,U_Ha=float(curve(r2)))]
    save("equilibrium.csv",values)


if __name__=='__main__':
    main()
