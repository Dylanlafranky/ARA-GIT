"""T478. Generate the known-clock inputs and freeze forecasts before truth integration."""
from pathlib import Path
import argparse
import csv
from hashlib import sha256
from itertools import product
import json
from math import asin, copysign, pi, sin, sqrt
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parent
DOCS = {
    "T478_CARD_v1.md": "F1FFC00AD8BB4967682838AB2BEECA08EFD16FD0AD09F7DD66E9B78F4FB114E2",
    "T478_PROTOCOL_v1.md": "D53C82ED1E5CE83EDAF3AFDA2334EEB0DEC7932F7B98D1D62DBB267A6BD0ED82",
}
SCALES = {"base": (1., 1., .1), "mass2": (2., 1., .1),
          "frequency2": (1., 2., .1), "length2": (1., 1., .2)}
X = (.1, .25, .50, .75, 1., 1.25, 1.50, 1.75, 1.90)


def digest(path):
    return sha256(path.read_bytes()).hexdigest().upper()


def fingerprint(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest().upper()


def write_csv(path, records):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def elastic(kind, k, L, d):
    """Return F in N, U in J. Scalar implementation for calibration only."""
    b = abs(d)
    if kind == "fixed":
        return k*d, k*d*d/2
    if kind == "slack":
        u = [max(0., b - j*L/4) for j in range(4)]
        return copysign(k*sum(u), d), k*sum(z*z for z in u)/2
    j = min(3, int(4*b/L))
    a1 = L*j*(j+1)/8
    a2 = L*L*j*(j+1)*(2*j+1)/96
    return copysign(k*((1+j)*b-a1), d), k*((1+j)*b*b - 2*b*a1 + a2)/2


def calibration(kind, m, om, L, k, A):
    """Only the separately calibrated peak energy and peak-to-peak time are passed on."""
    u0 = elastic(kind, k, L, A)[1]
    def rhs(t, y):
        return (y[1], -om**2*y[0] - 2*elastic(kind, k, L, y[0])[0]/m)
    def peak(t, y):
        return y[1]
    peak.terminal = True
    peak.direction = -1
    sol = solve_ivp(rhs, (0, pi/om), (0, sqrt((om*A)**2 + 4*u0/m)),
                    method="DOP853", events=peak, atol=1.e-14, rtol=2.e-12, max_step=.03/om)
    if len(sol.t_events[0]) != 1 or abs(sol.y_events[0][0, 0]-A) > A*1.e-8:
        raise ValueError("Peak calibration failed")
    return 2*float(sol.t_events[0][0]), u0


def forecast_turn(x, direction, H):
    """Only the one oriented cut and earlier clock are read here."""
    a = asin(sqrt(x/2))/pi
    up = direction == "loading"
    turn = H*(.5-a if up else a)
    return dict(predicted_event="peak" if up else "empty",
                predicted_turn_s=turn, predicted_peak_s=turn if up else turn+H/2,
                straight_turn_s=H*((2-x) if up else x)/4,
                blind_turn_s=H/4, blind_event="peak")


def forecast_work(H, U, F, V, om):
    """Native endpoint forecast including the signed shared velocity. No future state."""
    def term(freq):
        return H/2 if abs(freq*H) < 1.e-9 else sin(freq*H/2)/freq
    I = (term(pi/H-om)+term(pi/H+om))/2
    return dict(equal_right_J=U/2, moving_right_J=U/2-F*V*I, moving_left_J=U/2+F*V*I)


def build():
    turn, release, clocks = [], [], []
    for kind, scale, ratio, amp in product(("fixed", "slack", "effective"), SCALES,
                                            (.2, .8, 2.), (.6, 1., 1.4)):
        m, om, L = SCALES[scale]
        k, A = ratio*m*om**2, L*amp
        H, U = calibration(kind, m, om, L, k, A)
        common = dict(case=f"{scale}_{ratio:g}_{amp:g}", kind=kind, scale=scale,
                      mass_kg=m, omega_rad_s=om, L_m=L, k_N_m=k, ratio=ratio,
                      amplitude_L=amp, A_m=A, H_s=H, U_peak_J=U)
        clocks.append(common)
        for x in X:
            d0 = brentq(lambda b: elastic(kind, k, L, b)[1]-U*x/2, 0., A, xtol=1.e-15)
            v0 = sqrt(om**2*(A*A-d0*d0) + 4*(U-U*x/2)/m)
            for sign, branch in product((-1, 1), ("loading", "releasing")):
                d = sign*d0
                w = sign*v0*(1 if branch == "loading" else -1)
                turn.append(dict(id=f"T{len(turn)+1:04}", **common, x=x, branch=branch,
                                 sign=sign, q1_m=-d/2, q2_m=d/2, v1_m_s=-w/2, v2_m_s=w/2,
                                 **forecast_turn(x, branch, H)))
        for sign, motion in product((-1, 1), (-.75, 0., .75)):
            d = sign*A
            V = motion*A*pi/H
            F = elastic(kind, k, L, d)[0]
            release.append(dict(id=f"R{len(release)+1:03}", **common, sign=sign,
                                motion=motion, q1_m=-d/2, q2_m=d/2, v1_m_s=V, v2_m_s=V,
                                F_peak_N=F, **forecast_work(H, U, F, V, om)))
    return {"clocks.csv": clocks, "turn_forecasts.csv": turn, "work_forecasts.csv": release}


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("out", type=Path, help="New output directory")
    out = arg.parse_args().out
    for filename, sha in DOCS.items():
        if fingerprint(ROOT / filename) != sha:
            raise ValueError(f"Protocol mismatch in {filename}")
    out.mkdir(parents=True, exist_ok=False)
    files = build()
    for name, records in files.items():
        write_csv(out / name, records)
    checks = {"protocol_sha256_lf": DOCS, "prediction_code_sha256_lf": fingerprint(Path(__file__)),
              "files_sha256_lf": {name: fingerprint(out / name) for name in files},
              "rows": {name: len(records) for name, records in files.items()}}
    (out/"forecast_manifest.json").write_text(json.dumps(checks, indent=2)+"\n", encoding="utf8")
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
