"""T478 referee. Integrate two physical masses and both port powers. No training."""
from pathlib import Path
from hashlib import sha256
import argparse
import csv
import gzip
import io
import json
import sys

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parent
FAMILIES = ("fixed", "slack", "effective")


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def fingerprint(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest().upper()


def col(rows, key):
    return np.array([float(row[key]) for row in rows])


def save(dest, records):
    with dest.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def worst(x):
    return float(np.max(np.abs(x)))


def stats(a):
    return dict(zip(("min", "p05", "p50", "p95", "max", "mean"),
                    [float(x) for x in np.quantile(a, [0, .05, .5, .95, 1])] + [float(np.mean(a))]))


def launch(rows):
    return np.array([col(rows, n) for n in ("q1_m", "q2_m", "v1_m_s", "v2_m_s")]
                    + [np.zeros(len(rows)), np.zeros(len(rows))])


class Referee:
    def __init__(self, rows, nt):
        self.rows, self.nt = rows, nt
        self.m, self.om, self.L, self.k, self.A, self.H, self.um = (
            col(rows, n) for n in ("mass_kg", "omega_rad_s", "L_m", "k_N_m", "A_m", "H_s", "U_peak_J"))
        self.inv_m = 1/self.m
        self.om2 = self.om**2
        kinds = np.array([r["kind"] for r in rows])
        self.fixed = kinds == "fixed"
        self.single = kinds == "effective"
        self.y0 = launch(rows)
        self.e1, self.e2 = self.arms(self.y0)
        self.E = self.e1 + self.e2 + self.potential(self.y0[1]-self.y0[0])
        self.b1, self.b2, self.b3 = self.L/4, self.L/2, 3*self.L/4
        self.checks = {}
        self.energies = None
        self.sl = np.flatnonzero((kinds == "slack") & (np.arange(len(rows)) >= nt))
        self.eq = np.flatnonzero((kinds == "effective") & (np.arange(len(rows)) >= nt))
        self.fx = np.flatnonzero((kinds == "fixed") & (np.arange(len(rows)) >= nt))
        for pair in zip(self.sl, self.eq):
            if any(rows[pair[0]][k] != rows[pair[1]][k] for k in ("case", "motion", "sign")):
                raise ValueError("Control mismatch")

    def force(self, d):
        x = np.abs(d)
        bundled = x + np.maximum(x-self.b1, 0) + np.maximum(x-self.b2, 0) + np.maximum(x-self.b3, 0)
        # The one-element law is evaluated as a distinct piecewise stiffness, not a link sum.
        j = np.minimum(3, np.floor(x/self.b1))
        single = (j+1)*(x-j*self.L/8)
        return self.k*np.sign(d)*np.where(self.fixed, x, np.where(self.single, single, bundled))

    def potential(self, d):
        x = np.abs(d)
        b = self.L / 4
        z = sum(np.maximum(x-j*b, 0)**2 for j in range(4))
        j = np.minimum(3, np.floor(x/b))
        eff = (j+1)*(x*x-j*b*x+j*(2*j+1)*b*b/6)
        return .5*self.k*np.where(self.fixed, x*x, np.where(self.single, eff, z))

    def links(self, d):
        # Signed contribution to the total F on mass 1. Empty slots on the single model carry zero.
        each = np.array([np.copysign(np.maximum(np.abs(d)-j*self.L/4, 0), d)*self.k
                         for j in range(4)])
        each[:, self.fixed] = (self.k*d/4)[self.fixed]
        each[:, self.single] = 0
        each[0, self.single] = self.force(d)[self.single]
        return each, np.sum(np.abs(each) > 1.e-8*self.k*self.L, axis=0)

    def arms(self, y):
        return .5*self.m*(y[2]**2+self.om2*y[0]**2), .5*self.m*(y[3]**2+self.om2*y[1]**2)

    def rhs(self, y):
        q1, q2, v1, v2 = y[:4]
        F = self.force(q2-q1)
        a = self.inv_m*F
        return np.array((v1, v2, -self.om2*q1+a, -self.om2*q2-a, F*v1, -F*v2))

    def check(self, name, arr):
        self.checks[name] = max(self.checks.get(name, 0.), worst(arr))

    def inspect(self, y, fraction, store):
        q1, q2, v1, v2, work1, work2 = y
        t = fraction*self.H
        d, w = q2-q1, v2-v1
        c, z = (q2+q1)/2, (v1+v2)/2
        F, U = self.force(d), self.potential(d)
        e1, e2 = self.arms(y)
        self.check("total_energy_over_E", (e1+e2+U-self.E)/self.E)
        self.check("arm1_work_over_E", (e1-self.e1-work1)/self.E)
        self.check("arm2_work_over_E", (e2-self.e2-work2)/self.E)
        self.check("port_balance_over_E", (U+work1+work2-(self.E-self.e1-self.e2))/self.E)
        self.check("instant_power_over_E_per_H", (F*v1-F*v2+F*w)*self.H/self.E)
        self.check("centre_over_A", (c-(self.y0[2]+self.y0[3])*.5*np.sin(self.om*t)/self.om)/self.A)
        self.check("reconstruct_q_over_A", np.array([q1-c+d/2, q2-c-d/2])/self.A)
        self.check("reconstruct_v_over_Aomega", np.array([v1-z+w/2, v2-z-w/2])/(self.A*self.om))
        sl, eq = self.sl, self.eq
        for vec, norm, name in ((q1,self.A,"q1"),(q2,self.A,"q2"),(v1,self.om*self.A,"v1"),
                                (v2,self.om*self.A,"v2"),(F,self.k*self.A,"force"),(U,self.um,"energy")):
            self.check("matched_"+name, (vec[sl]-vec[eq])/norm[sl])
        each, count = self.links(d)
        self.check("links_force_over_kA", (each.sum(0)-F)/(self.k*self.A))
        self.check("matched_clock", (self.H[sl]-self.H[eq])/self.H[sl])
        if store is not None:
            cols = [t, q1, q2, v1, v2, d, w, F, *each, count, U, 2*U/self.um, F*w,
                    F*v1, -F*v2, work1, work2, e1, e2, e1+e2+U, 2*e1/self.E, 2*U/self.E, 2*e2/self.E]
            store.append(np.column_stack(cols)[self.nt:])

    def integrate(self, n, retain=False):
        """Independent RK4 equations. H sets recording resolution only, not the measured turns."""
        dt = self.H/n
        half = dt/2
        y = self.y0.copy()
        self.checks = {}
        ncases = len(self.H)
        peak, zero, zero2 = (np.full(ncases, np.nan) for _ in range(3))
        store = [] if retain else None
        self.inspect(y, 0., store)
        start_u = self.potential(y[1]-y[0])
        supplied = col(self.rows[:self.nt], "x")
        self.check("starting_x", 2*start_u[:self.nt]/self.um[:self.nt]-supplied)
        self.check("starting_peak", start_u[self.nt:]/self.um[self.nt:]-1)
        for i in range(3*n//2 + 2):
            a = self.rhs(y)
            b = self.rhs(y+a*half)
            c = self.rhs(y+b*half)
            d = self.rhs(y+c*dt)
            new = y + (a+2*b+2*c+d)*(dt/6)
            for offset, target in ((0,zero), (2,peak)):
                left = y[offset+1]-y[offset]
                right = new[offset+1]-new[offset]
                mask = (left*right <= 0) & (left != 0)
                if mask.any():
                    idx = np.flatnonzero(mask)
                    when = (i+left[idx]/(left[idx]-right[idx]))*dt[idx]
                    if offset == 0:
                        second = np.isfinite(zero[idx]) & ~np.isfinite(zero2[idx])
                        zero2[idx[second]] = when[second]
                    first = ~np.isfinite(target[idx])
                    target[idx[first]] = when[first]
            y = new
            if (i+1) == n//2:
                released = y.copy()
            if (i+1) % (n//128) == 0:
                self.inspect(y, (i+1)/n, store)
        if not np.all(np.isfinite(np.concatenate((zero, peak, zero2[self.nt:])))):
            raise RuntimeError("Turning event missing")
        return dict(peak=peak, zero=zero, zero2=zero2, released=released,
                    checks=self.checks.copy(), history=None if store is None else np.array(store))

TRACE = ("t_s q1_m q2_m v1_m_s v2_m_s separation_m rel_v_m_s F_N link1_N link2_N "
         "link3_N link4_N active_links U_J spring_x Udot_W P1_W P2_W W1_J W2_J E1_J E2_J "
         "E_total_J TE1 TE_link TE2").split()


def write_history(out, work, history):
    """One row for each of 193 positions about the release and next complete pulse."""
    with (out/"release_history.csv.gz").open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
            with io.TextIOWrapper(gz, encoding="utf-8", newline="") as buf:
                w = csv.writer(buf, lineterminator="\n")
                w.writerow(["id", "t_over_H"]+TRACE)
                for ri, row in enumerate(work):
                    for step, vals in enumerate(history[:,ri,:]):
                        w.writerow([row["id"],step/128]+[format(x, ".10g") for x in vals])


def evaluate(out, model, turn, work, sol, low):
    n = len(turn)
    timing, release = [], []
    for i, row in enumerate(turn):
        peak, zero, H = sol["peak"][i], sol["zero"][i], model.H[i]
        label = "peak" if peak < zero else "empty"
        first = min(peak,zero)
        timing.append(dict(**row, event=label, turn_s=first, next_peak_s=peak,
                           type_ok=int(row["predicted_event"]==label),
                           blind_ok=int(row["blind_event"]==label),
                           error_H=abs(first-float(row["predicted_turn_s"]))/H,
                           peak_error_H=abs(peak-float(row["predicted_peak_s"]))/H,
                           straight_error_H=abs(first-float(row["straight_turn_s"]))/H,
                           blind_error_H=abs(first-float(row["blind_turn_s"]))/H))
    sl = slice(n,None)
    y = sol["released"]
    e1, e2 = model.arms(y)
    EA = model.e1
    EB = model.e2
    shift = model.om*model.H/2
    reference = []
    for j in (0,1):
        q, v = model.y0[j], model.y0[j+2]
        qi = q*np.cos(shift)+(v/model.om)*np.sin(shift)
        vi = v*np.cos(shift)-model.om*q*np.sin(shift)
        reference.append((qi, vi, np.hypot(qi-y[j], (vi-y[j+2])/model.om)/model.A))
    hist = sol["history"]
    idxN = TRACE.index("active_links")
    counts = hist[:,:,idxN].astype(int)
    counts_release = counts[0:64]
    counts_loading = counts[65:129]
    for j, row in enumerate(work):
        i = j+n
        a, b, c = sol["zero"][i], sol["peak"][i], sol["zero2"][i]
        left, right = e1[i]-EA[i], e2[i]-EB[i]
        up = c-b
        build = b-a
        rel = counts_release[:,j]
        load = counts_loading[:,j]
        release.append(dict(**row, E_total_J=model.E[i], P1_at_peak_W=hist[0,j,TRACE.index("P1_W")],
                            P2_at_peak_W=hist[0,j,TRACE.index("P2_W")], left_J=left,right_J=right,
                            left_integral_J=y[4,i],right_integral_J=y[5,i],
                            right_fraction=right/model.um[i],
                            arm_lost=int(min(left,right) < -1.e-8*model.um[i]),
                            err_equal_U=abs(right-float(row["equal_right_J"]))/model.um[i],
                            err_moving_U=abs(right-float(row["moving_right_J"]))/model.um[i],
                            err_left_U=abs(left-float(row["moving_left_J"]))/model.um[i],
                            relaxed_s=a, following_peak_s=b, next_relaxed_s=c,
                            load_s=build, release_s=up, duration_ratio=build/up,
                            timing_x=2*build/(c-a), interior_count_min=min(rel), peak_count=rel[0],
                            switches_off=int(np.sum(np.diff(rel)<0)),
                            switches_on=int(np.sum(np.diff(load)>0)),
                            monotone=int(np.all(np.diff(rel)<=0) and np.all(np.diff(load)>=0)),
                            free_q1_m=reference[0][0][i],free_v1_m_s=reference[0][1][i],
                            free_q2_m=reference[1][0][i],free_v2_m_s=reference[1][1][i],
                            actual_q1_m=y[0,i],actual_q2_m=y[1,i],actual_v1_m_s=y[2,i],actual_v2_m_s=y[3,i],
                            change1_over_A=reference[0][2][i],change2_over_A=reference[1][2][i]))
    checks = dict(sol["checks"])
    checks["timing_resolution_H"] = max(worst((sol[t]-low[t])/model.H) for t in ("zero","peak"))
    checks["work_resolution_U"] = worst((sol["released"][4:,sl]-low["released"][4:,sl])/model.um[sl])
    checks["duration_calibration_H"] = worst(sol["zero"][sl]/model.H[sl]-.5)
    checks["duration_cycle_H"] = worst((sol["zero2"][sl]-sol["zero"][sl])/model.H[sl]-1)
    save(out/"turn_scores.csv",timing)
    save(out/"work_scores.csv",release)
    bycase = []
    for kind in FAMILIES:
        for case in dict.fromkeys(r["case"] for r in work):
            sub = [r for r in timing if r["kind"]==kind and r["case"]==case]
            end = [r for r in release if r["kind"]==kind and r["case"]==case]
            bycase.append(dict(kind=kind,case=case,H_s=end[0]["H_s"],U_peak_J=end[0]["U_peak_J"],
                               timing_MAE_H=col(sub,"error_H").mean(),max_turn_error_H=col(sub,"error_H").max(),
                               straight_MAE_H=col(sub,"straight_error_H").mean(),
                               work_MAE_U=col(end,"err_moving_U").mean(),equal_MAE_U=col(end,"err_equal_U").mean(),
                               peak_count=end[0]["peak_count"], changes_in_load=end[0]["switches_on"],
                               releases_with_loss=int(col(end,"arm_lost").sum())))
    save(out/"by_case.csv",bycase)
    summary = dict(numerical_checks=checks,
                   checks_pass=all(0 <= v < 1.e-6 for v in checks.values()),
                   coarse_checks=low["checks"],steps_per_H=[2048,4096],families={})
    for kind in FAMILIES:
        sub = [r for r in timing if r["kind"]==kind]
        end = [r for r in release if r["kind"]==kind]
        angular = col(sub,"error_H")
        work_err = col(end,"err_moving_U")
        summary["families"][kind] = dict(
            turn_n=len(sub),work_n=len(end),
            types_correct=int(col(sub,"type_ok").sum()),blind_correct=int(col(sub,"blind_ok").sum()),
            turn_accuracy_pass=bool(max(angular.max(),col(sub,"peak_error_H").max()) < 1.e-5
                                    and col(sub,"type_ok").min() == 1),
            transfer_accuracy_pass=bool(max(work_err.max(),col(end,"err_left_U").max()) < 1.e-5),
            repeats_with_negative_work=int(col(end,"arm_lost").sum()),
            changes_inside_release=int((col(end,"switches_off")>0).sum()),
            changes_inside_loading=int((col(end,"switches_on")>0).sum()),
            monotone=int(col(end,"monotone").sum()),
            **{k:stats(col(sub,k)) for k in ("error_H","peak_error_H","straight_error_H","blind_error_H")},
            **{k:stats(col(end,k)) for k in ("err_equal_U","err_moving_U","right_fraction","timing_x",
                                             "duration_ratio","change1_over_A","change2_over_A","peak_count")})
    both = (counts[:64,model.sl-n] != counts[:64,model.eq-n])
    summary["outside_match"] = dict(paired_runs=len(model.sl),
                                    differing_internal_counts=int(np.sum(np.any(both,axis=0))),
                                    max_scaled_difference=max(v for k,v in checks.items() if k.startswith("matched_")))
    summary["runtime"] = dict(python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",encoding="utf8")
    print("Numerics",summary["checks_pass"],max(checks.items(), key=lambda z:z[1]),flush=True)
    for k,v in summary["families"].items():
        print(k,"turn/receiver",v["turn_accuracy_pass"],v["transfer_accuracy_pass"],
              "mean absolute timing (H)",v["error_H"]["mean"],"mean work (U)",v["err_moving_U"]["mean"],flush=True)
    write_history(out,work,hist)
    print("Saved",len(work)*len(hist),"history rows")
    return summary["checks_pass"]


def main():
    cmd = argparse.ArgumentParser()
    cmd.add_argument("out",type=Path)
    out = cmd.parse_args().out
    if (out/"summary.json").exists():
        raise FileExistsError("Use a fresh output directory with predict.py first.")
    manifest = json.loads((out/"forecast_manifest.json").read_text(encoding="utf8"))
    for parent, section in [(out,"files_sha256_lf"),(ROOT,"protocol_sha256_lf")]:
        for name, value in manifest[section].items():
            if fingerprint(parent/name) != value:
                raise ValueError("Changed record "+name)
    if fingerprint(ROOT/"predict.py") != manifest["prediction_code_sha256_lf"]:
        raise ValueError("Changed predictor")
    turns = read(out/"turn_forecasts.csv")
    work = read(out/"work_forecasts.csv")
    if (len(turns),len(work)) != (3888,648):
        raise ValueError("Missing records")
    model = Referee(turns+work,len(turns))
    print("Forecasts verified. Integrating",len(model.H),"starting states at two resolutions.",flush=True)
    low = model.integrate(2048)
    high = model.integrate(4096,retain=True)
    if not evaluate(out, model, turns, work, high, low):
        sys.exit("Numerical gates failed. Inspect the record before interpretation.")


if __name__=="__main__":
    main()
