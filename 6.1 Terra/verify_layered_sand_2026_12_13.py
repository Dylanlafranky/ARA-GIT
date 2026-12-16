"""Read-only audit of archived May 2026 Layered Sand forecasts. Python 3.10+, NumPy.
Run without arguments for checks, or with --contacts for one row per origin and layer.
No published modules are imported. No new dates, fitting or parameter search.
"""
import csv
import json
from math import atan2, atanh, cos, degrees, exp, radians, sin, sqrt, tanh
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT.parents[1]
FOLDER = next((ROOT / "TheFormula").glob("10 - Morphed-sphere*"))
PHI = (1 + sqrt(5)) / 2
EPS = 1e-9
HOME = 47.
FIELDS = ("forward", "lateral", "twist")
HORIZONS = (3, 6, 12, 18, 24)
FOCUS = (6, 12, 24)


def load(name):
    return json.loads((FOLDER / f"ara_layered_sand_{name}_formula_result.json").read_text(encoding="utf-8-sig"))


def month(date):
    return int(date[:4]) * 12 + int(date[5:7]) - 1


def sources():
    # Use only dates available to the original experiment.
    stop = month("2025-11")
    with (RAW / "Nino34" / "nino34.long.anom.csv").open(encoding="utf-8-sig") as f:
        next(f)
        nino = {month(t.strip()): float(v) for t, v in csv.reader(f)
                if month(t.strip()) <= stop and float(v) > -50}
    grids = []
    for filename in ("SOI_NOAA/soi.data", "PDO_NOAA/ersst.v5.pdo.dat"):
        g = {}
        for line in (RAW / filename).read_text(encoding="utf-8-sig").splitlines():
            row = line.split()
            if len(row) < 13 or not row[0].isdigit():
                continue
            for j, value in enumerate(row[1:13]):
                t = int(row[0]) * 12 + j
                if t <= stop and abs(float(value)) < 90:
                    g[t] = float(value)
        grids.append(g)
    return {t: np.array([nino[t], -grids[0][t], grids[1][t]]) for t in nino.keys() & grids[0].keys() & grids[1].keys()}


def check(a, b, tol=1e-10):
    if not np.all(np.abs(np.asarray(a) - b) <= tol):
        raise ValueError(f"{a} versus {b} (tolerance {tol})")


def clip(x, low=0., high=2.):
    return min(high, max(x, low))


def native(x):
    return 1.5 * atanh(clip(x - 1., -.985, .985))


def unit(x):
    return x / np.linalg.norm(x)


def vec(r):
    return np.array([r[k] for k in FIELDS])


def raw_spin(data, t, k):
    period = HOME / PHI**(-k) if k < 0 else HOME * PHI**k
    delta = data[t] - data[t - round(period)]
    u = period / HOME
    n, s, p = [tanh(a / b) for a, b in zip(delta, (.75 + .25*u, 1.65 + .20*u, 2.10 + .25*u))]
    gain = sqrt(1/u)
    v = gain * np.array([.43*n + .41*s + .16*p, .48*(n-s) + .22*p,
                         .36*n*s + .24*(n+s) + .18*p])
    pressure = gain * (abs(n) + abs(s) + .55*abs(p))
    x = 1 + tanh((data[t][0] + delta @ [.55, .24, .16])/1.5)
    return v, pressure, x, period


def inputs(data, t, record):
    spins = [raw_spin(data, t, k) for k in range(-4, 1)]
    for (v, p, x, period), saved in zip(spins, record["spins"], strict=True):
        check(v, vec(saved))
        check([p, x, period], [saved["pressure"], saved["ara"], saved["period"]])
    upper = sum(np.r_[v, p] * sqrt(HOME / period) for v, p, _, period in
                (raw_spin(data, t, 1), raw_spin(data, t, 2)))
    upper = np.tanh(upper / [1.4, 1.1, 1.1, 2.5])
    saved = record["upper"]
    check(upper, [saved["direction"], saved["lateral"], saved["twist"], saved["compression"]])
    return spins, upper


def contact_row(date, layer, a, b, w):
    # A and B are original (not pressure-weighted) contact vectors.
    parent, child = (a + b)/2, (a - b)/2
    aa, bb = a @ a, b @ b
    total = aa + bb
    assert min(aa, bb) > 0
    offset = (aa - bb)/total
    shared = 2*(a @ b)/total
    area = 2*np.linalg.norm(np.cross(a, b))/total
    check(shared*shared + offset*offset + area*area, 1.)
    check(1 + shared, 2*(parent @ parent)/(parent @ parent + child @ child))
    check(4*(parent @ child), aa - bb)
    contact = (1-w)*a + w*b
    wobble = a - b
    check(contact, parent + (1-2*w)*child)
    check([contact + w*wobble, contact - (1-w)*wobble], np.array([a,b]))
    # A second axis completes the pressure mix to an orthogonal change of coordinates.
    # The original code does NOT explicitly compute this companion.
    K = (1-w)**2 + w**2
    ca = (1-2*w)/K
    sa = 2*w*(1-w)/K
    companion = (1-w)*b-w*a
    check(companion, (1-2*w)*contact-K*wobble)
    check(contact @ contact + companion @ companion, K*total)
    xr = 2*(contact @ contact)/(K*total)
    check(xr, 1+ca*offset+sa*shared)
    sc = 2*(contact @ companion)/(K*total)
    check(sc, -sa*offset + ca*shared)
    check((xr-1)**2+sc**2+area**2, 1.)
    check(np.cross(contact,companion), K*np.cross(a,b))
    check((1-w)*contact-w*companion, K*a)
    check(w*contact+(1-w)*companion, K*b)
    check(np.linalg.norm(a),sqrt(total*(1+offset)/2))
    check(np.linalg.norm(b),sqrt(total*(1-offset)/2))
    check(shared/sqrt(1-offset**2), (a @ b)/sqrt(aa*bb))
    return dict(origin=date, layer=layer, **{f"a_{k}":v for k,v in zip(FIELDS,a)},
                **{f"b_{k}":v for k,v in zip(FIELDS,b)}, second_weight=w, sum_squared=total,
                strength_offset=offset, shared_offset=shared, unsigned_area=area,
                x_parent=1+shared, x_opposition=1-shared, angle_only=1+(a @ b)/sqrt(aa*bb),
                wobble_norm=np.linalg.norm(wobble),
                magnitude_a=np.linalg.norm(a), magnitude_b=np.linalg.norm(b),
                contribution_a=(1-w)*np.linalg.norm(a), contribution_b=w*np.linalg.norm(b),
                angle_deg=degrees(atan2(area,shared)), cut_deg=degrees(atan2(sa,ca)),
                contact_norm=np.linalg.norm(contact), x_contact=xr, companion_offset=sc)


def old_terrain(x, start, pressure, drive, u):
    # Only the slope, spill and force terms affect the saved outputs.
    load = clip(.72*abs(x-start) + .16*pressure + .10*abs(drive) + .05*u, 0, 1.2)
    direction = int(x-start > EPS) - int(x-start < -EPS)
    def one(depth):
        size = 2/2**depth
        lo = min(int(x/size)*size, 2-size)
        hi = lo + size
        l, r = hi-size/PHI, lo+size/PHI
        delta = abs(x-l)-abs(x-r)
        target = (r if direction >= 0 else l) if abs(delta) <= 1e-8 else (l if delta < 0 else r)
        sign = (1 if target > x else -1) if abs(target-x) > EPS else (direction or 1)
        dist = hi-x if sign > 0 else x-lo
        spill = 1/(1+exp(clip(-3.2*((load-dist)/size-.28), -60, 60)))
        return target-x, spill
    slope, spill = np.average([one(i) for i in range(1,7)], axis=0, weights=PHI**-np.arange(6))
    return slope, spill, load, clip(.25+.58*load+.15*spill, .12, 1.05)


def grid(x):
    # Seven levels, including the whole diameter, unlike old_terrain.
    size = 2. / (2**np.arange(7))
    local = x/size - np.minimum(np.floor(x/size), 2/size-1)
    return np.average([(PHI/2-local)*size, 1-abs(local-(1-PHI/2)), abs(1-2*local)],
                      axis=1, weights=PHI**-np.arange(7))


def new_terrain(x, phase, pressure, drive, u):
    slope, anti, ridge = grid(x)
    slope_p, anti_p, ridge_p = grid((phase % 360)/180)
    ridge = .62*ridge + .38*ridge_p
    pull = .78*slope + .36*.42*slope_p + .08*(anti-anti_p)
    contact = .22*pressure + .18*abs(drive) + .10*u
    gain = clip(.16+.42*.78+.18*.24*ridge+.15*clip(contact), .04, 1.8)
    return pull, clip(x+gain*pull/(1+.55*ridge+.22*u)), contact


def single_terrain(x, start, phase, pressure, drive, u):
    slope, spill, _, gain = old_terrain(x, start, pressure, drive, u)
    q = (phase % 360)/180
    lo = int(q*16)/16
    target = min((lo+(1-1/PHI)/16, lo+1/PHI/16), key=lambda y: abs(y-q))
    pull = .78*slope+.42*(target-q)
    return pull, clip(x+pull*(.78*gain+.24*spill)), None


def cascade(spins, upper, phase, kind, saved=None, date=None):
    v, p, _, _ = spins[0]
    u = upper[3]
    pairs = []
    for i in range(1, 5):
        b, second, _, _ = spins[max(0, i-2)]
        own, _, start, period = spins[i]
        load = p+second+EPS
        speed = sqrt(period/spins[i-1][3])
        wobble = v-b
        if kind == "full":
            normal = 1+.45*u
            mix = (p*v + second*b)/load
            slip = 1/(1+exp(.85*normal-1.2*abs(wobble[1])-.9*abs(wobble[2])))
            transfer = (.72+.28*slip)*tanh(speed*load/3.4)/normal
            x = clip(start-.18*mix[0])
            slope, spill, force, _ = old_terrain(x, start, load, mix[0], u)
            v = -transfer*mix + .18*own + [.06,.05,.05]*upper[:3]
            v += np.array([slope*(.30+.42*force+.20*spill),
                           .32*slip*wobble[1], .28*slip*wobble[2]])
            p = load*(.55+.45*normal)
        else:
            w = .46*second/load
            if kind == "single":
                pairs.append(contact_row(date, saved[i]["name"], v, b, w))
                check(w, saved[i]["second_mix"])
            mix = (1-w)*v + w*b
            grip, brake = 1+.22*u, 1+.20*u
            transfer = .34*tanh(speed*load/3)*grip/brake
            slip = 1/(1+exp(.65*brake-.52*(abs(wobble[1])+.7*abs(wobble[2]))))
            v = -transfer*mix + .12*own + np.array([0.,.52,.52])*slip*wobble
            v += [.05,.04,.04]*upper[:3]
            x = clip(start+.34*v[0])
            if kind == "single":
                slope = single_terrain(x, start, phase+31*i, load, v[0], u)[0]
            else:
                slope = new_terrain(x, phase+31*i, load, v[0], u)[0]
            v[0] += .78*slope
            p = load*(.65+.35*grip)
        if saved:
            tol = 5.01e-7 if kind == "full" else 2e-10
            check(v, vec(saved[i]), tol)
            check([p, slip, transfer], [saved[i][k] for k in ("pressure","slip","transfer")], tol)
    return v, p, pairs


def point(x, deg):
    y, lon = 1-x, radians(deg)
    ring = sqrt(1-y*y)
    return np.array([ring*cos(lon), y, ring*sin(lon)])


def rotate(v, axis, a):
    # Independent matrix form of the rotation.
    x,y,z = unit(axis)
    K = np.array([[0,-z,y], [z,0,-x], [-y,x,0]])
    return (np.eye(3) + sin(a)*K + (1-cos(a))*(K @ K)) @ v


def check_full(x, phase, state, u, h, saved):
    v,p,_ = state
    radial = point(x, phase)
    east = unit(np.cross([0,1,0], radial))
    north = np.cross(radial, east)
    limits = np.array([1.8,1.4,1.2])
    f,l,t = np.radians([42,34,24]*np.clip(v*sqrt(h/HOME), -limits, limits))
    omega = north*f + east*l + radial*t
    z = np.linalg.norm(omega)
    dest = rotate(radial, omega, z)
    arrival = 1-dest[1]
    # Independent exact projection onto the recorded diameter.
    y = 1-x
    ring = sqrt(1-y*y)
    radial_change = (1-cos(z))*(f*f+l*l)/z**2
    north_component = -l*sin(z)/z + f*t*(1-cos(z))/z**2
    check(arrival-x, y*radial_change-ring*north_component)
    slope, spill, _, gain = old_terrain(arrival, x, p, v[0], u)
    force = clip(arrival+slope*gain)
    water = clip(.18+.35*abs(v[0])+.18*spill+.12*u,.12,.88)
    vals = [native(arrival), native(force), saved["current"]+water*(native(force)-saved["current"])]
    check([arrival, force, *vals], [saved[k] for k in
          ("arrival_ara","force_ara","layered_arrival","layered_fractal","layered_water")], 5.01e-7)
    return vals, (ring*l, arrival-x, np.linalg.norm(dest-radial))


def offsets(v, u, h):
    f,l,t = v
    gain = sqrt(h/HOME)/(1+.20*u)
    return .34*gain*(f+.18*l), 360*h/HOME+92*gain*(l+.45*t+.18*f)


def check_topo(x, phase, state, u, h, t, saved):
    v,p,_ = state
    f,l,tw = v
    dx, da = offsets(v,u,h)
    tilt_raw = .18+.42*p/(1+u)
    tilt = clip(tilt_raw,.10,.85)
    raw = unit(np.array([l+.35*tw,.30*tw,f-.25*l]))
    pole = np.array([0.,1.,0.])
    out = []
    for mode in ("formula","rotated","phi_wobble"):
        record = saved["topological"][mode]
        check([dx, da],[record["delta_ara"],record["delta_phase"]])
        if mode == "formula":
            x1, lam = clip(x+dx), (phase+da)%360
        else:
            axis, meridian = raw, phase
            if mode == "phi_wobble":
                q = ((t+h-month("2000-01"))*(360/PHI**2))%360
                a = radians(q)
                clock = unit(np.array([cos(a), sin(a+2*np.pi/PHI)/PHI, sin(a)]))
                axis = unit(rotate(raw,pole,a)/PHI + (1-1/PHI)*clock)
                meridian += q/PHI
            axis = unit((1-tilt)*pole + tilt*axis)
            check(axis, record["true_rotation"]["rotation_axis"])
            check(tilt, record["true_rotation"]["tilt"])
            dest = rotate(point(x,phase), axis, radians(da))
            m = radians(meridian)
            dest = unit(rotate(dest, [-sin(m),0,cos(m)], clip(dx*1.35,-1.4,1.4)))
            x1,lam = 1-dest[1], degrees(atan2(dest[2],dest[0])) % 360
        _, force, contact = new_terrain(x1, lam, p, f, u)
        check([x1,lam,force], [record[k] for k in ("arrival_ara","arrival_phase","force_ara")],1e-9)
        check(native(force),saved["topological_"+mode],5.01e-7)
        out.append(saved["topological_"+mode])
    return out, (tilt_raw, contact, p, da)


def metrics(pred, current, actual):
    truth = actual-current
    delta = pred-current
    mask = abs(truth)>EPS
    return np.array([np.mean(abs(pred-actual)), np.corrcoef(pred,actual)[0,1],
                     np.mean(np.sign(truth[mask])==np.sign(delta[mask])), np.std(delta)/np.std(truth)])


def run():
    full, one, topo = (load(k) for k in ("full","single","topological"))
    data = sources()
    report = []
    contacts = []
    raw = {}
    for h in HORIZONS:
        group = []
        assert len(topo["records_by_horizon"][str(h)]) == {3:99,6:98,12:96,18:94,24:92}[h]
        for r,s,z in zip(full["viz_records"][str(h)], one["viz_records"][str(h)],
                         topo["records_by_horizon"][str(h)], strict=True):
            date = r["origin"]
            t = month(date)
            assert t == month("2001-02")+3*len(group)
            for row in (r,s,z):
                assert row["origin"] == date and month(row["target"]) == t+h
                check([row["current"],row["actual"]],[data[t][0],data[t+h][0]])
            x = 1+tanh(data[t][0]/1.5)
            phase = ((t-month("1951-01"))/HOME*360)%360
            check([x,phase], [s["ara_current"],s["phase_clock_origin"]], 5.01e-7)
            record = s["formula"]
            spins, upper = inputs(data, t, record)
            u = upper[-1]
            first = cascade(spins, upper, phase, "full", r["layers"])
            second = cascade(spins, upper, phase, "single", record["layers"], date)
            third = cascade(spins, upper, phase, "topo")
            if date not in raw:
                contacts.extend(second[2])
            else:
                check(raw[date],second[0])
            raw[date] = second[0]
            vals, geometry = check_full(x,phase,first,u,h,r)
            v,p,_ = second
            dx,da = offsets(v,u,h)
            check([dx,da], [record["delta_ara"],record["delta_phase"]])
            xf = single_terrain(clip(x+dx),x,phase+da,p,v[0],u)[1]
            check(xf,record["force_ara"])
            check(native(xf),s["Formula"],5.01e-7)
            check(native(xf),z["legacy_layered_formula"],5.01e-7)
            new, params = check_topo(x,phase,third,u,h,t,z)
            group.append([r["current"], r["actual"], *vals, native(xf), *new])
            report.append((date,h,*geometry,*params))
        array = np.array(group).T
        for j, name in enumerate(("layered_arrival","layered_fractal","layered_water","Formula",
                                 "topological_formula","topological_rotated","topological_phi_wobble")):
            values = metrics(array[j+2],array[0],array[1])
            if j < 4:
                d = full if j<3 else one
                point = d["point_scores"][name][str(h)]
                original = [point["mae"], point["corr"], d["direction_scores"][name][str(h)]["accuracy"],
                            d["amplitude"][name][str(h)]["std_ratio"]]
            else:
                score = topo["scores"][name][str(h)]
                original = [score[k] for k in ("mae","corr","direction","amp_ratio")]
            check(values, original, 1e-9)
    assert len(contacts)==396 and len(report)==479
    return contacts, report, topo


def summary(contacts, report, topo):
    print("Replayed",len(report),"archived cases across",len(contacts)//4,"origins. Four scores checked for each of seven variants per horizon.")
    for layer in ("fine","medium","coarse","measured"):
        g = [r for r in contacts if r["layer"]==layer]
        deviation = np.array([abs(r["x_parent"]-r["angle_only"]) for r in g])
        print(layer,"identical",sum(r["wobble_norm"]==0 for r in g),"equal length", sum(abs(r["strength_offset"])<1e-10 for r in g),
              "median absolute offset, median and max angle-only error", np.median([abs(r["strength_offset"]) for r in g]),
              np.median(deviation), max(deviation))
        print("Cut angle min, median, max", np.percentile([r["cut_deg"] for r in g],[0,50,100]))
        print("B larger, before and after weighting", sum(r["magnitude_b"]>r["magnitude_a"] for r in g),
              sum(r["contribution_b"]>r["contribution_a"] for r in g))
    measured = [r for r in contacts if r["layer"]=="measured"]
    extreme = max(measured,key=lambda r:abs(r["x_parent"]-r["angle_only"]))
    print("Measured, widest angle-only discrepancy", extreme["origin"])
    for k,v in extreme.items():
        if k not in ("layer","origin"):
            print(k,round(float(v),9))
    a = np.array([row[1:] for row in report])
    h, linear, change, chord, tilt, contact, p, angle = a.T
    print("Raw tilt range, number capped", min(tilt),max(tilt),int(sum(tilt>=.85)))
    print("Last terrain contact range, number capped", min(contact), max(contact),int(sum(contact>=2)))
    print("Pressure range", min(p),max(p))
    for k in HORIZONS:
        mask = h==k
        print("Months",k,"cases",int(sum(mask)),
              "diameter vs linear corr",np.corrcoef(change[mask],linear[mask])[0,1],
              "median |diameter| / median chord",np.median(abs(change[mask])),np.median(chord[mask]),
              "angle range",min(angle[mask]),max(angle[mask]))
        for name in ("persistence","topological_formula","topological_rotated","topological_phi_wobble","topological_saturation_gate"):
            sc = topo["scores"][name][str(k)]
            print(name, "r, MAE, current r",*(round(sc[m],6) for m in ("corr","mae","corr_with_current")))
    print("Most hidden displacement by ratio of diameter to chord:",min(report, key=lambda r:abs(r[3])/r[4]))
    turns = topo["records_by_horizon"]["24"]
    def trace(name):
        v = np.array([row[name] for row in turns])
        return unit(v-v.mean())
    c,y = trace("current"),trace("actual")
    for mode in ("topological_formula","topological_rotated","topological_phi_wobble"):
        f = trace(mode)
        joint = (y @ c)*(f @ c)
        yr, fr = y-(y @ c)*c, f-(f @ c)*c
        check(y @ f, joint+(yr @ fr))
        print("24m",mode,"r, current component, remainder, partial r",y@f,joint,yr@fr,unit(yr)@unit(fr))
    print("24 months",len(turns),turns[0]["origin"],turns[-1]["origin"])
    print("Wobble vs rotation MAE, number of rows where wobble has smaller error",
          sum(abs(r["topological_phi_wobble"]-r["actual"])<abs(r["topological_rotated"]-r["actual"]) for r in turns))


if __name__ == "__main__":
    rows, checks, archive = run()
    if sys.argv[1:] == ["--contacts"]:
        writer = csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    else:
        summary(rows, checks, archive)
