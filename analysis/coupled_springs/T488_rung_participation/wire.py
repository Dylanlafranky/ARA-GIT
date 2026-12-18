"""T488. Static wire solver. Markers and energy readouts are separate."""
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

HERE = Path(__file__).resolve().parent
ELEMENTS = HERE.parent / "T479_coil_grandchild"
sys.path.insert(0, str(ELEMENTS))
from mechanics import R, TIP, element

LAYOUTS = {
    "U": (1, 1, 1, 1), "E": (.88, 1, 1, .88), "C": (1, .88, .88, 1),
    "A": (.9, .94, 1, 1.05), "B": (1.05, 1, .94, .9),
    "X": (.86, 1.04, .96, 1.02), "Y": (1.02, .96, 1.04, .86),
}
MATCHED = [(25, 25, 25, 25), (32, 18, 22, 28), (18, 32, 28, 22), (31, 26, 24, 19)]
MESHES = (96, 48, 192)


@lru_cache(maxsize=3)
def bare_wire(mesh):
    t = np.arange(8*mesh + 1) / mesh
    xyz = np.column_stack((R*np.cos(2*np.pi*t), R*np.sin(2*np.pi*t), .011*t))
    return np.array([element(edge)[0] for edge in np.diff(xyz, axis=0)])


class Wire:
    def __init__(self, mesh, sizes):
        self.B = bare_wire(mesh).copy()
        scale = np.repeat(sizes, 2*mesh)
        self.B[:, 0] *= scale[:, None]
        self.B[:, 1:] *= scale[:, None, None]**2
        ne = 8*mesh
        self.index = 6*np.arange(ne)[:, None] + np.arange(12)
        local = self.B.transpose(0, 2, 1) @ self.B
        row = np.broadcast_to(self.index[:, :, None], local.shape)
        col = np.broadcast_to(self.index[:, None, :], local.shape)
        self.K = coo_matrix((local.ravel(), (row.ravel(), col.ravel())),
                            shape=(6*(ne+1),)*2).tocsc()
        # Hold both ends fixed in all degrees of freedom after setting the extension.
        self.marks = 6*(2*mesh)*np.arange(5) + 2
        inner = self.marks[1:-1]
        free = np.arange(6, 6*ne)
        rhs = np.zeros((len(free), 4))
        rhs[:, 0] = self.K[free, 2].toarray().ravel()*TIP
        rhs[inner-6, np.arange(1, 4)] = 1
        weights = diags(np.where(free % 6 >= 3, 1/R, 1.))
        solve = splu((weights @ self.K[free][:, free] @ weights).tocsc())
        # Columns give the free pull and three unit-load responses.
        states = np.zeros((6*(ne+1), 4))
        states[2, 0] = -TIP
        states[free] = weights @ solve.solve(weights @ rhs)
        self.base = states[:, 0]
        self.response = states[:, 1:]

    def held(self, which, increments_um):
        jac = self.response[:, which]
        force = np.linalg.solve(jac[self.marks[1:-1][which]], np.array(increments_um)*1e-6)
        return self.base + jac @ force

    def cases(self):
        yield "end", "free", self.base
        for label, delta in [("plus", 4), ("minus", -4)]:
            yield "holds", label, self.held([0, 2], [delta, -delta])
        for number, lengths in enumerate(MATCHED):
            target = np.cumsum(lengths)[:-1] - 100.
            state = self.held([0, 1, 2], target - self.z(self.base)[1:-1])
            assert np.max(abs(np.diff(self.z(state)) - lengths)) < 1e-7
            yield "matched", f"M{number}", state

    def z(self, u):
        return u[self.marks]*1e6

    def score_state(self, u):
        # Full 3D extension, bending and twist at every element.
        strain = np.einsum("ijk,ik->ij", self.B, u[self.index])
        energy = .5*(strain**2).reshape(4, -1).sum(axis=1)
        reaction = self.K @ u
        work = .5*(reaction[self.marks] @ u[self.marks])
        error = abs(work / energy.sum()-1)
        assert min(energy) > 0 and error < 1e-5, error
        return energy*1e6, error


def cases():
    for mesh in MESHES:
        for label, sizes in LAYOUTS.items():
            spring = Wire(mesh, sizes)
            for group, setting, state in spring.cases():
                if group == "end" and label == "U":
                    continue
                yield f"{mesh}-{label}-{setting}", mesh, label, group, setting, spring, state
