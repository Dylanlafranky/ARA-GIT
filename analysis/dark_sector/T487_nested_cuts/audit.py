"""Corrections to selected numerical steps. Never change the source programs."""
import ast
import difflib
import math
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from replay import OLD
from inputs import HERE
from nested import M, E, E_from_parent, PHI, parent_at, write


def original(k):
    path,=OLD.glob('243BL'+k+'_*.py')
    return path


def changes(out):
    age='age = 977.8/67.4 * integrate.quad(lambda zp: 1/((1+zp)*math.sqrt(0.3143*(1+zp)**3+0.6857)), 0, 1e6)[0]'
    newage='age = 977.8/67.4 * integrate.quad(lambda u: 1/math.sqrt(0.3143*math.exp(3*u)+0.6857), 0, math.log1p(1e6))[0]'
    pairs=[('',[('/ Ez2 - 1)','/ Ez2 - 2)')]),('3',[('/ Ez2 - 1)','/ Ez2 - 2)')]),
           ('4',[(age,newage),('t_datum_era*1000:.1f} kyr','t_datum_era*1e6:.1f} kyr')])]
    diff=[]
    with tempfile.TemporaryDirectory(prefix='ara487_corrected_') as t:
        for k,fixes in pairs:
            src=original(k)
            code=src.read_text(encoding='utf-8')
            for before,after in fixes:
                assert code.count(before)==1
                code=code.replace(before,after)
            copy=Path(t)/src.name
            copy.write_text(code,encoding='utf-8')
            r=subprocess.run([sys.executable,'-I','-B','-X','utf8',copy.name],cwd=t,
                             capture_output=True,timeout=120,check=True)
            assert not r.stderr,r.stderr
            old=(HERE/'replay'/(src.stem+'.txt')).read_text(encoding='utf-8')
            def numeric_lines(s):
                return [row.rstrip() for row in s.splitlines() if 'Runtime:' not in row]
            diff.extend(difflib.unified_diff(numeric_lines(old),numeric_lines(r.stdout.decode('utf-8')),
                       fromfile='original/'+src.name,tofile='arithmetic_only/'+src.name,n=1,lineterm=''))
    (out/'arithmetic.diff').write_text('\n'.join(diff)+'\n',encoding='utf-8',newline='\n')
    # Same limits after u=log(1+z). Check analytically as well as by quadrature.
    age0=977.8/67.4*quad(lambda u:1/math.sqrt(.3143*math.exp(3*u)+.6857),0,math.log1p(1e6))[0]
    def age_at(z):
        return 977.8/67.4*2/(3*math.sqrt(.6857))*math.asinh(math.sqrt(.6857/.3143)/(1+z)**1.5)
    assert abs(age_at(0)-age_at(1e6)-age0)<1e-10
    write(out,'age.csv',[dict(BL4_M=.3143,zmax=1e6,log_integral_Gyr=age0,
                              analytic_Gyr=age_at(0)-age_at(1e6),analytic_to_infinity_Gyr=age_at(0))])
    records=[]
    for model,m in [('BL',.315),('BL8',M)]:
        zero_old=((1-m)/(2*m))**(1/3)-1
        zero=(2*(1-m)/m)**(1/3)-1
        for z in sorted([0,zero_old,.3,zero,1,3,10]):
            u=m*(1+z)**3
            v=1-m
            q0=.5*(3*u/(u+v)-1)
            q=(.5*u-v)/(u+v)
            xp=4*v/(2*v+u)
            records.append(dict(model=model,M=m,z=z,q_bad_formula=q0,q_repaired=q,
                                old_phi_2q=PHI**(2*q0),repaired_phi_2q=PHI**(2*q),
                                x_P=xp,zero_bad_formula=zero_old,zero_correct=zero))
    write(out,'q_check.csv',records)


def hubble(out):
    tree=ast.parse(original('').read_text(encoding='utf-8'))
    points,=[ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
             and any(getattr(t,'id',None)=='H_Z_DATA' for t in n.targets)]
    points.sort(key=lambda x:x[0])
    z,y,err=np.array([p[:3] for p in points]).T
    t=np.array([977.8/67.4*quad(lambda u:1/((1+u)*E(u,.315)),0,zi)[0] for zi in z])
    dt=abs(t[:,None]-t[None,:])
    # The original ara_pred was unused. Its four variants have identical weights.
    def kernel(w):
        np.fill_diagonal(w,0)
        return (w@y)/w.sum(axis=1)
    preds={'mean_in_sample':np.full_like(y,y.mean()),'mean_LOO':(y.sum()-y)/(len(y)-1),
           'time_LOO':kernel(np.exp(-dt/2))}
    for p in (2,3,4):
        T=PHI**p
        preds[f'wave_phi{p}_LOO']=kernel(.5*(1+np.cos(2*np.pi*dt/T))*np.exp(-dt/(T*PHI)))
    def fit_h(f):
        return sum(y*f/err**2)/sum((f/err)**2)
    def loo(f):
        a=y*f/err**2
        b=(f/err)**2
        return f*(sum(a)-a)/(sum(b)-b)
    # Redo BL's in-sample selection, which minimises MAE after fitting H0 by chi2.
    scan=[]
    for m in np.linspace(.05,.60,1000):
        f=E(z,m)
        h0=fit_h(f)
        resid=y-h0*f
        scan.append(dict(M=m,H0=h0,MAE=np.mean(abs(resid)),chi2=sum((resid/err)**2)))
    write(out,'h_scan.csv',[dict(selected_by=key,**min(scan,key=lambda row:row[key]))
                            for key in ['MAE','chi2']])
    for name,f in [('April_BL',E(z,.315)),('nested_BL8',E_from_parent(z))]:
        preds[name+'_H0_fixed']=67.4*f
        preds[name+'_H0_LOO']=loo(f)
    write(out,'h_scores.csv',[dict(method=k,N=len(y),MAE=np.mean(abs(y-p)),
          RMSE=np.sqrt(np.mean((y-p)**2)),MAE_CC=np.mean([abs(a-b) for a,b,row in zip(y,p,points)
                                                        if row[3]=='CC']))
          for k,p in preds.items()])
    write(out,'h_points.csv',[dict(z=zi,kind=kind,observed=h,error=sd,lookback_BL_Gyr=ti,
              x_P_BL8=parent_at(zi),**{k:p[i] for k,p in preds.items()})
              for i,((zi,h,sd,kind),ti) in enumerate(zip(points,t))])
