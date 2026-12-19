"""Neutral H, D and mass sharing. Reuses T495 moments. No classical orbits."""
import csv
from math import isclose, sqrt
from pathlib import Path

BASE=Path(__file__).resolve().parent
PRIOR=BASE.parent/'T495_internal_scale'
MP=1836.152673426
MD=3670.482967655
EH=27.211386245981   # eV
H=6.62607015e-34/1.602176634e-19 # eV s
A0_PM=52.9177210544


def main():
    with (PRIOR/'states.csv').open(encoding='utf-8') as f:
        orbitals=list(csv.DictReader(f))
    rows=[]
    for name,M in [('H',MP),('D',MD)]:
        mu=M/(1+M)
        for s in orbitals:
            n=int(s['n'])
            l=int(s['ell'])
            mean=float(s['mean_a0'])/mu
            rms=sqrt(n*n*(5*n*n+1-3*l*(l+1))/2)/mu
            C=-float(s['potential_Hartree'])*mu
            K=float(s['kinetic_Hartree'])*mu
            ke=mu*K
            kn=K/(1+M)
            binding=C-ke-kn
            electron=mu*mean
            nucleus=mean/(1+M)
            assert isclose(electron+nucleus,mean)
            assert isclose(electron,float(s['mean_a0']))
            assert isclose(binding,mu/(2*n*n))
            assert isclose(ke/kn,M)
            rows.append(dict(isotope=name,orbital=s['orbital'],mu_electron_mass=mu,
                        mean_separation_pm=mean*A0_PM,rms_separation_pm=rms*A0_PM,
                        mean_e_from_COM_pm=electron*A0_PM,mean_nucleus_from_COM_pm=nucleus*A0_PM,
                        rms_e_from_COM_pm=rms*mu*A0_PM,rms_nucleus_from_COM_pm=rms*A0_PM/(1+M),
                        binding_eV=binding*EH,electron_kinetic_eV=ke*EH,nuclear_kinetic_eV=kn*EH,
                        virial_x=4*(ke+kn)/(C+2*(ke+kn)),nuclear_kinetic_x=2*kn/K,
                        normalized_ionization_progress=2*(1-1/n**2)))
    with (BASE/'atom.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
    nu=lambda m:3*EH*m/(8*H*(1+m))
    predicted=(nu(MD)-nu(MP))/1e3
    obs=670994334.606 # kHz, CODATA 2022 XI A5
    with (BASE/'isotope_shift.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['computed_kHz','measured_kHz','u_kHz','error_MHz','error_pct'])
        wr.writerow([predicted,obs,.015,(predicted-obs)/1000,100*(predicted/obs-1)])
    print("H and D checks",len(rows),"H minus D mean separation difference in pm",
          rows[0]['mean_separation_pm']-rows[len(orbitals)]['mean_separation_pm'])
    print('D-H shift, kHz',predicted,'error MHz',(predicted-obs)/1000)
    print('ground H',rows[0])


if __name__=='__main__':
    main()
