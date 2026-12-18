"""Dimensionless direction tests. Newtonian point particles, G=1."""
import math
import numpy as np
from lunar import save_csv

def cross(a,b):
    return a[0]*b[1]-a[1]*b[0]

def size(x):
    return np.linalg.norm(x)

def simulate(y,deriv,end,steps=160):
    """RK4, fixed steps."""
    seq=[y]
    dt=end/steps
    for i in range(steps):
        t=i*dt
        a=deriv(y,t)
        b=deriv(y+dt*a/2,t+dt/2)
        g=deriv(y+dt*b/2,t+dt/2)
        d=deriv(y+dt*g,t+dt)
        y=y+dt/6*(a+2*b+2*g+d)
        seq.append(y)
    return np.array(seq)

def one_centre():
    rows=[]
    for H in (-.5,0,.5,1.5):
        for vt in (0.,.5,-.5):
            def derivative(y,t):
                p,v=y
                # A varying inward pull. Larger positive H makes the pull stronger.
                return np.stack([v,-(1+H)*(1+.2*np.sin(t))*p/size(p)**3])
            z=simulate(np.array([[1.,0],[H,vt]]),derivative,.25)
            h=np.array([cross(p,v) for p,v in z])
            err=np.max(abs(h-vt))
            assert err<1e-11
            rows.append(dict(expansion=H,sideways=vt,end_radius=size(z[-1,0]),
                             last_angle_deg=np.degrees(math.atan2(*z[-1,0,::-1])),
                             max_abs_h_error=err))
    save_csv('central.csv',rows)
    print('Central control, largest h drift',max(r['max_abs_h_error'] for r in rows))

def geometry(theta):
    # Three bodies. One at the origin and a pair equally spaced about (1,0).
    t=math.radians(theta)
    offset=.16*np.array([math.cos(t),math.sin(t)])
    centre=np.array([1.,0])
    return np.array([[0.,0],centre-offset,centre+offset])

M=np.array([1.,.01,.01])

def forces(p):
    # Compute every pair together so the central object is free to respond.
    out=np.zeros_like(p)
    for i,j in ((0,1),(0,2),(1,2)):
        sep=p[j]-p[i]
        a=sep/size(sep)**3
        out[i]+=M[j]*a
        out[j]-=M[i]*a
    return out

def deriv(z,t):
    return np.stack([z[1],forces(z[0])])

def difference(p):
    return p[2]-p[1]

def between(p):
    return (p[1]+p[2])/2-p[0]

def budgets(z):
    p,v=z
    inner=.005*cross(difference(p),difference(v))
    outer=(.02/1.02)*cross(between(p),between(v))
    e=np.sum(M[:,None]*v*v)/2-sum(M[i]*M[j]/size(p[i]-p[j]) for i,j in ((0,1),(0,2),(1,2)))
    return inner,outer,e

def triples():
    rows=[]
    for theta in (-45.,0.,45.,90.):
        p=geometry(theta)
        p-=np.average(p,axis=0,weights=M)
        d=difference(p)
        a=difference(forces(p))
        alpha=cross(d,a)/size(d)**2
        for H in (-.5,0.,.5,1.5):
            start=np.stack([p,H*p])
            assert np.max(np.abs(budgets(start)[:2]))<1e-16
            seq=simulate(start,deriv,.25)
            comparison=simulate(start,deriv,.25,80)
            vals=np.array([budgets(z) for z in seq])
            err=np.max(np.abs(vals[:,0]+vals[:,1]))
            energy=np.max(np.abs(vals[:,2]/vals[0,2]-1))
            agree=np.max(np.abs(seq[-1]-comparison[-1]))
            end=difference(seq[-1,0])
            turn=math.degrees(math.atan2(cross(d,end),np.dot(d,end)))
            assert err<1e-12 and energy<1e-9 and agree<1e-9
            if theta in (0.,90.):
                assert abs(turn)<1e-10 and abs(alpha)<1e-12
            else:
                assert turn*theta<0 and alpha*theta<0
            rows.append(dict(theta=theta,H=H,alpha=alpha,turn_deg_at_t025=turn,
                             inner_L=vals[-1,0],outer_L=vals[-1,1],max_total_L_error=err,
                             max_rel_energy_error=energy,step_check=agree))
    save_csv('triples.csv',rows)
    print('Three bodies, largest absolute total L',max(r['max_total_L_error'] for r in rows))
    for r in rows:
        if r['theta']==45:
            print('H, initial angular acceleration, final turn, exchanged L:',
                  r['H'],r['alpha'],r['turn_deg_at_t025'],r['inner_L'])

def fields():
    # Same geometrical inputs, three different pull profiles. Test particles.
    rows=[]
    for theta in [-45,0,45,90]:
        _,p1,p2=geometry(theta)
        q=p2-p1
        s=-p1
        R,D=size(p1),size(p2)
        x=2*R/(R+D)
        y=1+cross(q,s)/(size(q)*R)
        for power,field in [(-3,'exterior'),(0,'uniform_interior'),(2,'r_squared_density_interior')]:
            # Acceleration is -k(r) p, k(r) = r^power, matched at r=1.
            da=p1*R**power-p2*D**power
            alpha=cross(q,da)/size(q)**2
            formula=(D**power-R**power)*cross(q,s)/size(q)**2
            assert abs(formula-alpha)<1e-12
            rows.append(dict(theta=theta,x=x,y=y,field=field,alpha=alpha))
    save_csv('fields.csv',rows)
    print('Same distances, field and alpha:',[(r['field'],r['alpha']) for r in rows if r['theta']==45])

if __name__=='__main__':
    one_centre()
    triples()
    fields()
