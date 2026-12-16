"""Static feasibility only. Never solves the release or measures a handover."""
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'T479_coil_grandchild'))
from mechanics import R, TIP, AREA, RHO, element

def prepare(mesh, scales, offset_um=(0,)):
    # Same eight full turns, 11 mm pitch, axial extension and end orientations as T481.
    t = np.arange(8 * mesh + 1) / mesh
    xyz = np.column_stack((R*np.cos(2*np.pi*t), R*np.sin(2*np.pi*t), .011*t))
    edges = np.diff(xyz, axis=0)
    B = np.array([element(d)[0] for d in edges])
    radius = np.repeat(np.array(scales, dtype=float), 2*mesh)
    # The energy amplitudes use sqrt(area) for axial extension and sqrt(I) or
    # sqrt(J) for bending and twist. Keep the material moduli fixed.
    B[:,0] *= radius[:,None]
    B[:,1:] *= radius[:,None,None]**2
    mass_g = 1.e3*RHO*AREA*(np.linalg.norm(edges, axis=1) @ radius**2)
    idx = 6*np.arange(len(edges))[:,None] + np.arange(12)
    Kloc = B.transpose(0,2,1) @ B
    row, col = np.broadcast_arrays(idx[:,:,None],idx[:,None,:])
    K = coo_matrix((Kloc.ravel(), (row.ravel(),col.ravel())),shape=(6*len(t),)*2).tocsc()
    free = np.arange(6,6*len(edges))
    u0 = np.zeros(K.shape[0])
    u0[2] = -TIP
    lu = splu(K[free,:][:,free])
    u0[free] = lu.solve(-(K@u0)[free])
    # Two optional temporary axial restraints, at the quarter and three-quarter nodes.
    j = 6*mesh*np.array([2,6])+2
    loads = np.zeros((len(free),2))
    loads[j-6, np.arange(2)] = 1.
    compliance = lu.solve(loads)
    for off in offset_um:
        target = off*1.e-6*np.array([1.,-1.])
        forces = np.linalg.solve(compliance[j-6],target)
        u = u0.copy()
        u[free] += compliance@forces
        assert np.max(abs(u[j]-u0[j]-target)) < 1.e-12
        e = .5*np.einsum('ijk,ik->ij', B, u[idx])**2
        q = e.reshape(4,-1).sum(axis=1)
        f = K@u
        error = np.max(abs(f[free]-loads@forces))
        assert error < 1.e-7
        assert abs(q.sum()-.5*(f[2]*u[2]+forces@u[j])) < q.sum()*1.e-6
        shares = 100*q/q.sum()
        assert abs(shares[:2].sum()-50.) < 1.e-4
        yield dict(mesh=mesh, offset_um=off, wire_g=mass_g, tip_force_mN=-1000*f[2],
                   hold2_mN=1000*forces[0], hold6_mN=1000*forces[1], total_uJ=q.sum()*1e6,
                   q1_pct=shares[0], q2_pct=shares[1], q3_pct=shares[2], q4_pct=shares[3])

def rows():
    cases = [('uniform',[1]*4,(0,5,-5)),
             ('thin ends',[.9,1,1,.9],(0,)),
             ('thin centre',[1,.9,.9,1],(0,))]
    for mesh in [48,96,192]:
        block = []
        for name,scales,offsets in cases:
            for record in prepare(mesh,scales,offsets):
                block.append(dict(layout=name, **record))
        normal, outer, inner, ends, centre = block
        assert abs(outer['total_uJ']/inner['total_uJ']-1)<1.e-6
        assert abs(ends['wire_g']/centre['wire_g']-1)<1.e-10
        assert outer['q1_pct'] > normal['q1_pct'] > inner['q1_pct']
        assert ends['q1_pct'] > normal['q1_pct'] > centre['q1_pct']
        yield from block

if __name__ == '__main__':
    data = list(rows())
    writer = csv.DictWriter(sys.stdout, fieldnames=list(data[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
