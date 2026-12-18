"""Independent arithmetic replay and an exploratory change of viewing angle.

The same 35 outcomes were already available. Keep T488B's estimator but
observe two one-turn interior spans a quarter-turn away from the holds.
This changes the sampling windows as well as azimuth. It is a sensitivity
check, not a fresh prediction.
"""
import argparse
from collections import defaultdict
from pathlib import Path
from statistics import mean
import numpy as np

from opposite import trials, read, save


def direct(z, b):
    # Direct evaluation without nested functions or the energy field.
    near = np.diff(z[:5])
    far = 2*(z[6::2] - z[5::2])
    ref = np.diff(b[:5]) + 2*(b[6::2] - b[5::2])
    w = (near**2+far**2)/ref
    return w/w.sum()


def rotated(u, mesh):
    # Two opposite azimuths, each observed over one full turn inside the section.
    turns = np.arange(8*mesh//(mesh//4))[1::2].reshape(4, 4)
    readings = u[6*turns*(mesh//4)+2]*1e6
    return 2*(readings[:, 2:]-readings[:, :2])


def main(out):
    inputs = {r["case"]: r for r in read(out/"markers.csv")}
    truth = {r["case"]: r for r in read(out/"targets.csv")}
    estimates = {r["case"]: r for r in read(out/"predictions.csv")
                 if r["method"] == "opposite" and float(r["rounding_um"]) == 0}
    assert len(inputs) == len(truth) == len(estimates) == 249
    rows = []
    for key, mesh, series, group, _, spring, state in trials():
        row = inputs[key]
        def marks(prefix):
            return np.array([float(row[prefix+str(n)]) for n in
                             [0,2,4,6,8,.5,1.5,2.5,3.5,4.5,5.5,6.5,7.5]])
        p = direct(marks("z"), marks("b"))
        def fractions(source):
            return np.array([float(source[key][f"q{i}"]) for i in range(1, 5)])
        assert max(abs(p - fractions(estimates))) < 1e-12
        t = fractions(truth)
        # Recompute each element's quadratic form, independent of strain aggregation.
        local_k = spring.B.transpose(0, 2, 1) @ spring.B
        q = state[spring.index]
        energy = np.einsum("ni,nij,nj->n", q, local_k, q).reshape(4, -1).sum(axis=1)*.5e6
        assert abs(energy.sum()/float(truth[key]["total_uJ"])-1) < 1e-5
        assert max(abs(t - energy/energy.sum())) < 1e-5
        if series != "new":
            continue
        pair = rotated(state, mesh)
        ref = rotated(spring.base*.5, mesh).sum(axis=1)
        assert min(ref) > 0
        alt = (pair**2).sum(axis=1)/ref
        alt /= alt.sum()
        rows.append(dict(case=key, mesh=mesh, group=group,
                         original_mae_pp=100*abs(p-t).mean(), rotated_mae_pp=100*abs(alt-t).mean(),
                         rotated_worst_pp=100*max(abs(alt-t)),
                         **{f"rotated_q{i+1}": x for i,x in enumerate(alt)}))
    assert len(rows) == 105
    print("Recomputed predictions and strain energies in",len(estimates),"mesh cases.")
    for group in ("end", "holds", "matched"):
        sample = [r for r in rows if r["mesh"]==96 and r["group"]==group]
        print(group, "original/alternate mean, alternate worst",
              mean(r["original_mae_pp"] for r in sample),
              mean(r["rotated_mae_pp"] for r in sample), max(r["rotated_worst_pp"] for r in sample))
    save(out/"orientation.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    main(parser.parse_args().out)
