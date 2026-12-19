"""Cross-check the calculated tables, exact limits and Gaussian probabilities."""
from electronic import BASE,save
from pair import opposite
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
import csv
from math import exp, sqrt, pi


def read(name):
    with (BASE/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def number(row,key):
    return float(row[key])


def check_prob():
    # Independent conditioning on a first normal deviate, integrated numerically.
    for a,b,c in [(0,0,0),(0,0,.8),(.43,.22,-.5),(-1.,.6,.55),
                  (.3,-2.,-.2),(1.,1.,.97),(-1.,2.,-.95)]:
        def cond(z):
            y=(b+c*z)/sqrt(1-c*c)
            return exp(-z*z/2)/sqrt(2*pi)*ndtr(y if z < -a else -y)
        answer=quad(cond,-np.inf,-a,epsabs=1e-13)[0]+quad(cond,-a,np.inf,epsabs=1e-13)[0]
        out=opposite(np.array([a]),np.array([b]),np.ones(1),np.ones(1),np.array([c]),32)[0]
        assert abs(answer-out)<1e-8, (a,b,c,answer,out)


def main():
    check_prob()
    a=read('atom.csv')
    assert len(a)==164
    assert all(abs(number(r,'virial_x')-1)<1e-12 for r in a)
    for h,d in zip(a[:82],a[82:]):
        assert h['orbital']==d['orbital']
        assert abs(number(h,'mean_e_from_COM_pm')/number(d,'mean_e_from_COM_pm')-1)<1e-12
    data=read('two_electron_states.csv')
    ion=next(r for r in data if r['level']=='2' and r['repulsion']=='1' and float(r['R_a0'])==0)
    gauges=[('rms',sqrt(3),float(ion['rms_mid_a0'])),
            ('mean',1.5,float(ion['mean_mid_a0'])),
            ('harmonic',1.,-2/float(ion['attraction_Ha']))]
    save('atomic_rulers.csv',[dict(ruler=k,H_a0=h,Hminus_a0=v,factor=v/h,
                                     deviation_from_double_percent=100*(v/(2*h)-1)) for k,h,v in gauges])
    tests=read('hydride_check.csv')
    assert all(abs(float(r['relative_error']))<.01 for r in tests)
    table=read('fixed_distance.csv')
    assert len(table)==8
    for r in table:
        assert number(r,'abs_error_Ha')<.001
        assert abs(number(r,'independent_opposite')-.5)<.0003
        assert abs(number(r,'control_rms_rel'))<.001
        assert abs(number(r,'split_basis_change'))<.0001
        assert abs(number(r,'rms_basis_relative_change'))<.001
        assert number(r,'opposite')>number(r,'opposite_t')>.5
    for r in data:
        assert abs(number(r,'right_x')-1)<1e-7
        assert abs(float(r['rms_mid_a0'])**2-float(r['rms_z_a0'])**2-
                   2*float(r['rms_one_transverse_a0'])**2)<1e-8
    # Three comparisons distinguish the initial and final equilibrium geometries.
    neutral,charged=table[-2:]
    rows=[]
    for label,start,end in [('at_ionic_distance',charged,charged),
                            ('at_neutral_distance',neutral,neutral),
                            ('separate_equilibria',charged,neutral)]:
        for name,k1,k2 in [('separation_a0','R_a0','R_a0'),
             ('cloud_rms_a0','ion_rms_a0','H2_rms_a0'),
             ('local_rms_a0','ion_rms_near_a0','H2_rms_near_a0'),
             ('well_depth_eV','ion_bond_eV','H2_ref_bond_eV'),
             ('vertical_removal_eV','ion_vertical_detach_eV','H2_vertical_detach_eV')]:
            x,y=number(start,k1),number(end,k2)
            rows.append(dict(comparison=label,measure=name,H2plus=x,H2=y,change_pct=100*(y/x-1)))
    save('contrasts.csv',rows)
    tests=read("motion.csv")
    assert all(abs(float(d["local_error_pct"]))<10 for d in tests)
    # Added after the primary comparisons. Dickenson et al., Table II.
    # Published BO, adiabatic and nonadiabatic contributions, all in cm^-1.
    benchmarks={'H2':(4163.40350,-1.40284,-.83649),
                'HD':(3633.71956,-.93259,-.62872),
                'D2':(2994.44084,-.52150,-.30447)}
    comparison=[]
    for d in tests:
        b,ad,na=benchmarks[d['molecule']]
        calc=number(d,'extrapolated_cm')
        lab=number(d,'observed_cm')
        comparison.append(dict(molecule=d['molecule'],our_BO=calc,published_BO=b,
            difference_BO=calc-b,measured=lab,our_BO_minus_measured=calc-lab,
            published_adiabatic=ad,published_nonadiabatic=na,
            published_BO_plus_these_terms_minus_measured=b+ad+na-lab))
    save('interval_audit_cm.csv',comparison)
    print("7 Gaussian controls, 164 one-electron states, hydride and 8 molecular geometries passed.")
    print("Copied percentage within 10%:",[d['molecule'] for d in tests if abs(float(d['copied_error_pct']))<10])
    print("Local cubic within 10%:",[d['molecule'] for d in tests if abs(float(d['local_error_pct']))<10])


if __name__=='__main__':
    main()
