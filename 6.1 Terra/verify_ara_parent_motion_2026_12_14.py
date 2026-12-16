"""Read-only audit of existing ARA orbit, pendulum and wave calculations.

Uses the original local archives and saved parameter choices. Requires NumPy
and SciPy. No source imports from the project, downloads, fitting or new
scientific trials. Pass 'orbit', 'ridge' or 'wave' to check one part only.
The wave audit verifies inputs and saved aggregates. It does not rerun
the nearest-neighbour decoder or score a changed method.
"""
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np


ANALYSIS = Path(__file__).resolve().parents[1] / "analysis"
CAL = ANALYSIS / "phi_calibration"
PEN = ANALYSIS / "pendulum_scripts"
SYN = ANALYSIS / "irrationality_path_calibration"
GM = dict(sun=132712440041.279419, mercury=22031.868551, venus=324858.592000,
          emb=398600.435507+4902.800118, mars=42828.375816, jupiter=126712764.100000,
          saturn=37940584.841800, uranus=5794556.400000, neptune=6836527.100580, pluto=975.5)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def col(rows, name):
    return np.array([float(r[name]) for r in rows])


def record(n):
    return json.loads(next(CAL.glob(f"T{n}_*RESULTS.json")).read_text(encoding="utf-8-sig"))


def verify_hash(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest.lower():
        raise ValueError(f"Different bytes: {path}")


def close(x, y, atol=1.e-10):
    np.testing.assert_allclose(x, y, rtol=1.e-10, atol=atol)


def length(v):
    return np.linalg.norm(v, axis=-1)


def angle(v, w):
    # Independent, stable even very close to parallel.
    return np.degrees(np.arctan2(length(np.cross(v, w)), (v*w).sum(axis=-1)))


def horizons(path):
    rows = read(path)
    return col(rows, "jd_tdb"), np.column_stack([col(rows, name) for name in
          ("x_km", "y_km", "z_km", "vx_km_s", "vy_km_s", "vz_km_s")])


def orbit_angles(n, jd, child):
    # Use the archived calibration period and the two stored Galactic vectors.
    src = record(n)
    half = src["period_days_from_calibration"]/2
    if n == 309:
        frames = [src["primary_galactic_frame"], src["modern_measured_galactocentric_control"]]
        start = 2456293.5
    else:
        frames = [src["frames"]["rounded_t309"], src["frames"]["modern_measured"]]
        start = 2433282.5  # 1950-01-01 00:00 TDB
    use = (jd >= start) & (jd+half <= jd[-1])
    one = child[use]
    two = np.column_stack([np.interp(jd[use]+half, jd, c) for c in child.T])
    for frame in frames:
        p = np.array(frame["parent_unit_ecliptic_j2000"]) * frame["parent_speed_km_s"]
        left = one+p
        right = two+p
        alpha, beta = angle(left, p), angle(left, right)
        close(len(alpha), frame["n_pairs"])
        for key, vals in (("alpha_deg", alpha), ("beta_deg", beta)):
            close(max(vals), frame[key]["max"], 1e-8)
            close(np.median(vals), frame[key]["median"], 1e-8)
        print(f"T{n} n={len(alpha)}, supplied {length(p):.5f} km/s, "
              f"max branch {max(alpha):.6f}, max opening {max(beta):.6f} degrees")
    # T309 and T318 paired two epochs. Subtracting a common translation
    # cancels it identically in a velocity difference.


def orbits():
    res = record(317)
    series = read(next(CAL.glob("T317_*SERIES.csv")))
    jd = col(series, "jd_tdb")
    year = col(series, "year")
    vectors = {}
    for k, meta in res["source"]["files"].items():
        path = CAL / "data/t317" / (k+"_vectors.csv")
        raw = path.with_name(k+"_horizons_raw.txt")
        verify_hash(raw, meta["raw_sha256"])
        verify_hash(path, meta["parsed_sha256"])
        times, vectors[k] = horizons(path)
        np.testing.assert_array_equal(jd, times)
    print(f"T317 ten raw and ten parsed file hashes match, {len(jd)} aligned epochs")
    sample = next(i for i,r in enumerate(series) if "1977-Sep-24" in r["calendar_tdb"])
    for kind, idx in [("position", slice(0,3)), ("velocity", slice(3,6))]:
        p = {k:GM[k]*v[:,idx] for k,v in vectors.items()}
        a = p["sun"]
        b8 = sum(p[k] for k in GM if k not in ("sun","pluto"))
        b9 = b8+p["pluto"]
        others = {}
        for m,b in [(8,b8),(9,b9)]:
            total = length(a)+length(b)
            xa = 2*length(a)/total
            xb = 2*length(b)/total
            delta = angle(a, -b)
            other = 2*length(a+b)/total
            for key,v in [("x_a",xa),("x_b",xb),("other",other)]:
                close(v, col(series, f"{kind}_{key}_{m}"))
            # Original arccos has lower precision close to zero.
            close(delta, col(series, f"{kind}_opposition_deg_{m}"), 2e-6)
            # Exact separation of magnitude imbalance and angular misalignment.
            close(other**2, (xa-xb)**2+4*xa*xb*np.sin(np.radians(delta)/2)**2, 1.e-16)
            others[m] = other
        q8, q9 = others[8], others[9]
        print(kind, "normalized decrease/equal/increase", int((q9<q8).sum()),
              int((q9==q8).sum()), int((q9>q8).sum()), "raw norm decreased",
              int((length(a+b9)<length(a+b8)).sum()))
        print("  medians", np.median(q8), np.median(q9), "1977-Sep-24",q8[sample],q9[sample])
        print("  9-body collective, median x_A",np.median(xa),"median opposition miss",np.median(delta))
        if kind == "velocity":
            miss = length(a+b9) * 1000 / sum(GM.values())
            close(miss, col(series,"external_parent_deviation_m_s"), 5e-10)
            print("  deviation using only internal terms (m/s)",np.median(miss))
            print("  external vector not used in this reconstruction of the deviation")
            composition = read(next(CAL.glob("T317_*COMPOSITION.csv")))
            for k in ("jupiter","saturn"):
                share=(p[k]*b9).sum(axis=-1)/length(b9)**2
                for r in composition:
                    if r["body"]==k:
                        close(np.mean(share[year==int(r["year"])]),float(r["mean_projection_share"]))
                print(k,"1982 and 2030 projected shares",*(np.mean(share[year==y]) for y in (1982,2030)))
    path = CAL/"data/t308/earth_sun_vectors.csv"
    verify_hash(path,record(309)["source"]["sha256"])
    times, earth = horizons(path)
    orbit_angles(309,times,earth[:,3:])
    orbit_angles(318,jd,(vectors["jupiter"]-vectors["sun"])[:,3:])


def synthetic():
    children = read(next(SYN.glob("T355_*_CHILDREN.csv")))
    pairs = read(next(SYN.glob("T355_*_PAIRS.csv")))
    identities = read(next(SYN.glob("T355_*_IDENTITIES.csv")))
    def key(r):
        return (r["pair_id"], r["condition"], r["window"])
    estimates = {(key(r), r["direction"]): float(r["predicted_ridge"]) for r in children}
    grouped = defaultdict(list)
    for r in pairs:
        a, b = (estimates[key(r), way] for way in ("irrational_to_rational", "rational_to_irrational"))
        centre = float(r["true_center"])
        mid = (a+b)/2
        close(mid, float(r["parent_ridge"]))
        close(abs(mid-centre), float(r["parent_abs_error"]))
        grouped[key(r)[:2]].append((abs(mid-centre), min(abs(a-centre),abs(b-centre)),mid))
    for row in identities:
        vals = np.array(grouped[row["pair_id"], row["condition"]])
        close(np.median(vals[:,0]), float(row["paired_abs_error_median"]))
        close(np.median(vals[:,1]), float(row["better_single_error_median"]))
        close(np.ptp(vals[:,2]), float(row["paired_parent_range"]))
    print("T355 saved child, pair, identity-condition rows",len(children),len(pairs),len(identities))
    for kind in ("clean","asymmetric"):
        data = [r for r in identities if r["condition"]==kind]
        print(kind,len(data),"paired / better single / wrong pair medians, states",
              *(np.median(col(data,k)) for k in
                 ["paired_abs_error_median","better_single_error_median","wrong_pair_abs_error_median"]))


def load_arm_files():
    double_path = ANALYSIS.parents[2]/"external_data/MultiArm-Pendulum/DoublePendulum"
    return {
        "run1": PEN/"data/pend_triple.mat",
        "run2": PEN/"data/tri2.mat",
        "run3": PEN/"data/tri3.mat",
        "triple1": PEN/"data/TripleDataWithControl_1_Dt_0_0001.mat",
        "double1": PEN/"data/pend_double.mat",
        **{f"double{i}":double_path/f"DoubleDataFreeSwing_{i}_Dt_0_001.mat" for i in (2,3,4)}
    }


def arm_trace(raw, run, arm):
    step = 1 if run.startswith("double") else 10
    def series(k):
        return raw[k].ravel()[::step]
    t, q, w = series("Time"), series(f"Theta{arm}"), series(f"dTheta{arm}")
    rest = np.arctan2(np.sin(q).mean(), np.cos(q).mean())
    x = (q-rest+np.pi)%(2*np.pi)-np.pi
    fs = 1/(step * float(raw["dt"].ravel()[0]))
    return t,x,w,fs


def turns(x, spacing):
    from scipy.signal import find_peaks
    found = []
    for polarity in (1,-1):
        pos = find_peaks(polarity*x, prominence=.02*np.pi, distance=spacing)[0]
        found.extend((int(k),polarity) for k in pos)
    return sorted(found)


def audit_arm(raw, run, arm, rows):
    t,x,w,fs = arm_trace(raw,run,arm)
    saved = turns(x, round(.4*1.333*fs))
    spans = [(l,r) for (l,a),(r,b) in zip(saved,saved[1:]) if a!=b and r-l>=6]
    if len(rows)!=len(spans):
        raise AssertionError((run,arm,len(rows),len(spans)))
    # Look inside the existing intervals for angle extrema clearing the
    # original prominence floor. No additional interval or score is created.
    prominent = np.array([i for i,_ in turns(x,None)])
    results = []
    for (l,r),row in zip(spans,rows):
        mid = (l+r)/2
        low,high = int(np.floor(mid)), int(np.ceil(mid))
        stop = int(np.argmax(np.abs(w[l+1:r])))+l+1
        if (l,r,stop)!=(int(row["left_index"]),int(row["right_index"]),int(row["target_index"])):
            raise AssertionError((run,arm,l,r,stop))
        signed = (w[low]+w[high])/2
        speed = (abs(w[low])+abs(w[high]))/2
        time = (t[low]+t[high])/2
        error, flow = abs(stop-mid)/(r-l), speed/abs(w[stop])
        close([t[l],t[r],time,t[stop],error,flow],
              [float(row[k]) for k in ("left_time_s","right_time_s","pred_time_s",
                                      "target_time_s","error_plain","flow_fraction")])
        sgn = np.sign(x[r]-x[l])
        if row["direction"]!=("increasing" if sgn>0 else "decreasing"):
            raise AssertionError("endpoint direction")
        internal = prominent[(prominent>l)&(prominent<r)]
        results.append(dict(run=run,arm=arm,regime=row.get("regime","double"),
                            event=int(row["event_id"]),count=len(internal),
                            reversed=bool(sgn*signed<0),
                            same_sign_bracket=bool(w[low]*w[high]>0),
                            error=error,flow=flow))
        if run=="run2" and arm==1 and int(row["event_id"]) in (273,293,279):
            print("T356 event",row["event_id"],"endpoints and inner extrema (s, rad)",
                  [(round(float(t[i]),5),round(float(x[i]),5)) for i in [l,*internal,r]])
            print("  midpoint and peak (s, rad/s), timing error fraction, speed retained",
                  time,signed,t[stop],w[stop],error,flow)
    return results


def pendulum():
    from scipy.io import loadmat
    groups=defaultdict(list)
    for p in ["T356_PLAIN*EVENTS.csv","T356_PHYSICAL*EVENTS.csv"]:
        for r in read(next(PEN.glob(p))):
            groups[r["run"],int(r["arm"])].append(r)
    results=[]
    for name,path in load_arm_files().items():
        raw=loadmat(path)
        for arm in range(1,3 if name.startswith("double") else 4):
            results.extend(audit_arm(raw,name,arm,groups.pop((name,arm))))
    if groups:
        raise AssertionError("Unmatched run or arm")
    for regime in ("free","driven","double"):
        subset=[r for r in results if r["regime"]==regime]
        error=col(subset,"error")
        inner=col(subset,"count")>0
        reverse=col(subset,"reversed")>0
        print(regime,len(subset),"median error, p95, retained",np.median(error),
              np.quantile(error,.95),np.median(col(subset,"flow")))
        print("  with inner extrema / opposite midpoint / both / large misses / large with turns:",
              inner.sum(),reverse.sum(),(inner&reverse).sum(),(error>=.25).sum(),
              (inner&(error>=.25)).sum())
        if regime=="free":
            print("  two and four extra turns:",*((col(subset,"count")==z).sum() for z in (2,4)))
            print("  opposite with consistent sign on both samples:",
                  sum(r["reversed"] and r["same_sign_bracket"] for r in subset))
            print("  runs by arm with median below 0.12:",
                  sum(np.median([r["error"] for r in subset if r["run"]==n and r["arm"]==i])<.12
                      for n in ("run1","run2","run3") for i in (1,2,3)))
        if regime=="double":
            for i in (1,2):
                s=[r for r in subset if r["arm"]==i]
                print("  arm",i,len(s),"median error and retained",np.median(col(s,"error")),
                      np.median(col(s,"flow")))


def drive():
    from scipy.io import loadmat,whosmat
    from scipy.signal import welch,csd,coherence
    d = PEN/"data"
    saved = json.loads((PEN.parent/"pendulum_viz/_driven_data.json").read_text())
    for f in sorted(d.glob("*WithControl*.mat")):
        print(f.name, ", ".join(k for k,_,_ in whosmat(f)))

    def dominant_period(z,fs):
        z = (z-z.mean())*np.hanning(len(z))
        pk = np.argmax(np.abs(np.fft.rfft(z))[1:]**2)+1
        return len(z)/(pk*fs)

    def transfer(tag,x,y,fs=100):
        # Same segmentation, scaling and closest grid point as transfer_add.
        x,y=x-x.mean(),y-y.mean()
        ns=int(fs*16)
        f,power = welch(x,fs,nperseg=ns)
        H = csd(x,y,fs,nperseg=ns)[1]/power
        co = coherence(y,x,fs,nperseg=ns)[1]
        fp,pp = welch(x,fs,nperseg=len(x)//8)
        f0 = fp[np.argmax(pp[1:])+1]
        grid = np.linspace(.4,4.,80)
        q = grid[np.argmin(abs(grid-1))]*f0
        h = np.interp(q,f,H.real)+1j*np.interp(q,f,H.imag)
        h1 = [round(float(a),3) for a in [abs(h),np.angle(h,deg=True),np.interp(q,f,co)]]
        s = saved["transfer"][tag]
        if s["h1"]!=h1 or s["f0"]!=round(float(f0),3):
            raise AssertionError((tag,h1,f0))
        print(tag,"reference Hz / sampled Hz / saved gain, phase, coherence",
              round(float(f0),6),round(float(q),6),h1)

    m=loadmat(d/"SingleDataWithControl_1_Dt_0_0001.mat",squeeze_me=True,struct_as_record=False)
    cart,theta = (m[k].signals.values.ravel() for k in ("Distance","Theta1"))
    fs = 1/np.median(np.diff(m["Distance"].time))
    p = dominant_period(cart,fs)
    if round(float(p),2)!=saved["drive"]["period"]:
        raise AssertionError(p)
    print("Single cart full-record period (s)",p)
    transfer("cart_arm1",cart[::100],theta[::100])
    tri=loadmat(d/"TripleDataWithControl_1_Dt_0_0001.mat",squeeze_me=True)
    def angle(i,decimate):
        q=tri[f"Theta{i}"].ravel()[::decimate]
        r=np.arctan2(np.sin(q).mean(),np.cos(q).mean())
        return (q-r+np.pi)%(2*np.pi)-np.pi
    for i in range(1,4):
        p=dominant_period(angle(i,20),1/(tri["dt"]*20))
        if round(float(p),2)!=saved["driven"]["geom"][str(i)]["domP"]:
            raise AssertionError(p)
        print("Triple arm",i,"full-record period (s)",p)
    for i,name in enumerate(["arm1_arm2","arm2_arm3"],1):
        transfer(name,angle(i,100),angle(i+1,100),1/tri["dt"]/100)


def clock_inputs():
    """Trace the saved T361/T361B addresses and scores without training a decoder."""
    from collections import Counter
    archive = SYN/"T358_SOURCE_DATA.zip"
    if hashlib.md5(archive.read_bytes()).hexdigest()!="abe81a3631481b58977925daf453ede5":
        raise ValueError(archive)
    def table(p): return read(next(SYN.glob(p)))
    qa = table("T361_*SOURCE_QA.csv")
    records = [r for r in qa if r["filename"]]
    pairs = {(r["delta_r"],int(float(r["pair"]))):r for r in qa if r["pair"]}
    totals = Counter()
    for doc in records:
        d = doc["delta_r"]
        filename=doc["filename"]
        path=SYN/"T358_SOURCE_DATA/figure4_extracted"/Path(filename).stem/filename
        verify_hash(path,doc["sha256"])
        raw=np.fromstring(path.read_text(encoding="utf-8-sig"),sep=" ").reshape((-1,80))[2000:]
        close(raw.shape,[float(doc["rows_after_10s"]),80])
        entry=Counter()
        for ix in range(40):
            pair = pairs[d,ix+1]
            a,b = raw[:,ix],raw[:,ix+40]
            low,high = np.quantile(a,[.35,.65])
            armed = False
            events = []
            for i in range(1,len(a)):
                if a[i] <= low:
                    armed=True
                if armed and a[i-1]<high<=a[i]:
                    events.append(i-1+(high-a[i-1])/(a[i]-a[i-1]))
                    armed=False
            ntrain=int(.60*(len(events)-1))
            close([len(events),ntrain,len(events)-1-ntrain],
                  [float(pair[k]) for k in ("events","train_cycles","test_cycles")])
            lo,hi=np.quantile(b[int(np.floor(events[0])):int(np.ceil(events[ntrain]))],[.05,.95])
            close([lo,hi],[float(pair["b_q05"]),float(pair["b_q95"])])
            ticks = np.arange(len(b))
            ev=events[ntrain:]
            samples=np.stack([np.linspace(l,r,64) for l,r in zip(ev,ev[1:])])
            x=2*np.clip((np.interp(samples,ticks,b)-lo)/(hi-lo),0.,1.)
            close(x[1:,0],x[:-1,-1])
            delta=np.diff(x,axis=1)
            entry["cycles"]+=len(x)
            entry["duplicated_boundaries"]+=len(x)-1
            entry["queries"]+=len(x)*62
            entry["scored_directions"]+=int((abs(delta[:,1:])>=.01).sum())
            for row in delta:
                known=np.flatnonzero(abs(row)>.01)
                if not len(known):
                    entry["fully_flat"]+=1
                    continue
                first=int(known[0])
                if first:
                    entry["first_step_flat"]+=1
                    entry["backfilled_queries"]+=min(first,62)
                    entry["first_nonflat_scored"]+=int(abs(row[first])>=.01)
                    entry["backfilled_negative"]+=int(row[first]<0)
        print("T361",d,"cycles / backfilled at entry / negative later sign",
              entry["cycles"],entry["first_step_flat"],entry["backfilled_negative"])
        totals.update(entry)
    print("T361 saved inputs:",dict(totals))
    for code,rowpat,statpat,keys in [
        ("T361","T361_*CYCLE_METRICS.csv","T361_*RECORD_SUMMARY.csv",
         ["RMSE_ARA","waveform_r","direction_agreement","quadrant_agreement","turn_error","endpoint_error","angular_path_error"]),
        ("T361B","T361B_*PAIR_ROWS.csv","T361B_*RECORD_SUMMARY.csv",
         ["delta_RMSE_ARA","next_position_RMSE_ARA","direction_agreement"])]:
        rows=table(rowpat)
        groups=defaultdict(list)
        for r in rows:
            groups[r["delta_r"],r["method"]].append(r)
        stats=table(statpat)
        for s in stats:
            group=groups.pop((s["delta_r"],s["method"]))
            for k in keys:
                close(np.median(col(group,k)),float(s[k]))
        if groups: raise ValueError("unverified rows")
        print(code,len(rows),"source rows,",len(stats),"aggregate rows verified on",keys)
        if code=="T361":
            close(sum(r["method"]=="primary" for r in rows),totals["cycles"])
        else:
            close(sum(int(r["transitions"]) for r in rows if r["method"]=="primary"),totals["queries"])
            for m in ("primary","direction_blind","wrong_lineage"):
                r=[s for s in stats if s["method"]==m]
                e,acc=col(r,"next_position_RMSE_ARA"),col(r,"direction_agreement")
                print(m,"next RMSE and direction range, local descriptive bar count",
                      e.min(),e.max(),acc.min(),acc.max(),sum((e<=.1)&(acc>=.75)))

    wave_rows=table("T361_*PARENT_WAVES.csv")
    summary=table("T361_*RECORD_SUMMARY.csv")
    passes=[[] for _ in range(6)]
    for r in records:
        d=r["delta_r"]
        wave=[s for s in wave_rows if s["delta_r"]==d]
        close(col(wave,"fraction_index"),np.arange(64))
        a,b=col(wave,"actual_parent_child"),col(wave,"recovered_parent_child")
        rmse=np.sqrt(np.mean((a-b)**2))
        cor=np.corrcoef(a,b)[0,1]
        close(col(wave,"parent_RMSE_ARA"),rmse)
        close(col(wave,"parent_waveform_r"),cor)
        methods={s["method"]:{k:float(v) for k,v in s.items() if k!="method"}
                 for s in summary if s["delta_r"]==d}
        p,m,q=methods["primary"],methods["direction_blind"],methods["wrong_lineage"]
        checks=[
            p["waveform_r"]>=.80 and p["RMSE_ARA"]<=.30,
            min(p["direction_agreement"],p["quadrant_agreement"])>=.75 and p["turn_error"]<=.1,
            p["endpoint_error"]<=.20 and p["angular_path_error"]<=.15,
            max(m["RMSE_ARA"]-p["RMSE_ARA"],p["direction_agreement"]-m["direction_agreement"])>=.05,
            max(q["RMSE_ARA"]-p["RMSE_ARA"],p["waveform_r"]-q["waveform_r"])>=.05,
            cor>=.90 and rmse<=.20]
        for i,ok in enumerate(checks):
            if ok: passes[i].append(int(d))
        print("T361",d,"cycle RMSE (primary / no quadrant split / last prefix replay)",
              *(round(methods[t]["RMSE_ARA"],5) for t in ("primary","direction_blind","previous_cycle")),
              "population RMSE and r",round(float(rmse),5),round(float(cor),5))
    gates=table("T361_*FROZEN_GATES.csv")
    close([len(x) for x in passes],col(gates,"record_hits"))
    print("T361 qualifying settings by registered gate",passes)


if __name__=="__main__":
    part = sys.argv[1] if len(sys.argv)>1 else "all"
    if part not in ("orbit","ridge","wave","all"):
        raise SystemExit("choose orbit, ridge, wave or all")
    if part in ("orbit","all"):
        orbits()
    if part in ("ridge","all"):
        synthetic()
        pendulum()
        drive()
    if part in ("wave","all"):
        clock_inputs()
