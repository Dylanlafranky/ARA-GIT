"""Offline replay plus a different numerical solution of the predicted motion."""
import csv

import numpy as np
from numpy.linalg import norm
from scipy.integrate import solve_ivp

import flyby
import transfer
import rates


def compare(filename, rows):
    with (flyby.HERE / filename).open(encoding="utf8") as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(rows)
    for r, s in zip(rows, saved):
        assert set(r) == set(s)
        for k, x in r.items():
            if isinstance(x,str):
                assert x == s[k], (filename, k, x, s[k])
            else:
                assert np.isclose(x,float(s[k]),rtol=1e-8,atol=1e-7), (filename,k,x,s[k])
    print(filename,len(rows),"rows matched")


def numerical(mission):
    _, _, p, _, _ = flyby.load(mission)
    i = np.flatnonzero(norm(p,axis=1)<=100000)[0]
    # Inputs stop at the final incoming position.
    a, r, b = p[[i-6,i,i+6]]
    v, mu, _ = flyby.incoming(a, r, b, 60)
    out, predicted_position, rp, _, _ = flyby.two_body(r, v, mu)

    def rhs(t, state):
        x = state[:3]
        return np.r_[state[3:], -mu*x/norm(x)**3]

    def leave(t, state):
        return norm(state[:3])-norm(r)

    leave.direction = 1
    leave.terminal = True
    sol = solve_ivp(rhs, (0, 50000), np.r_[r,v], events=leave, method="DOP853",
                    rtol=1e-12, atol=1e-13, max_step=90)
    assert sol.success and sol.status == 1 and sol.t[-1] > 1000
    error = norm(sol.y[3:,-1]-out)
    offset = norm(sol.y[:3,-1]-predicted_position)
    assert error < 1e-7 and offset < .001
    _, shifted, _ = flyby.incoming(a, r+.001*flyby.unit(r), b, 60)
    print(mission, "ODE velocity error m/s", error*1e3, "position error m", offset*1e3,
          "mu change (%) for a 1 m outward middle-point shift", 100*(shifted/mu-1))


if __name__ == "__main__":
    rows = flyby.analyse()
    compare("scores.csv",rows)
    circles, work = transfer.analyse()
    compare("circles.csv",circles)
    compare("transfer.csv",work)
    checked = [rates.check(mission) for mission in flyby.CASES]
    compare("angular_rates.csv", [r for examples, _ in checked for r in examples])
    compare("angular_check.csv", [summary for _, summary in checked])
    for m, row, s, alt in zip(flyby.CASES, rows[::6], work[::2], work[1::2]):
        numerical(m)
        assert row["mission"] == s["mission"] == m
        assert abs(s["solar_exchange_MJ_kg"]-alt["solar_exchange_MJ_kg"]) < .00001
        assert abs(s["local_in_MJ_kg"]-s["expected_local_in"]) < .0001
        assert abs(s["local_net_MJ_kg"]) < 1e-6
        assert abs(row["earth_GJ_per_tonne"]+row["predicted_MJ_kg"]) < 1e-10
        assert abs(row["mu_err_pct"])<1 and row["direction_error_deg"]<1
        assert abs(row["energy_err_pct"])<5 and row["solar_MJ_kg"]*row["predicted_MJ_kg"]>0
    print("Two passes met the planned numerical targets.")

