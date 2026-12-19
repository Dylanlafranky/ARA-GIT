"""T499 retrospective measurements. Python 3.10+ and NumPy. Read-only by default."""
import argparse
import csv
import hashlib
import io
import math
import statistics as st
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROCK = ROOT / "irrationality_di_ara/T465_information_transfer_connection_quality/source/4tu_processed"
RIG = ROOT / "hydraulics/public_data/condition_monitoring_of_hydraulic_systems.zip"
PRESSURE = {"RF610": 0, "RF613": 2.5, "RF28": 5, "RF23": 10,
            "RF68": 20, "RF69": 40, "RF614": 20, "RF615": 40}
REPLICATES = {"RF614", "RF615"}
OUTPUT = {}
HASHES = []


def track(path, data):
    HASHES.append(dict(source=path, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
    return data


def read(folder, pattern):
    f, = folder.glob(pattern)
    return track(f.relative_to(ROOT).as_posix(), f.read_bytes())


def vector(folder, pattern):
    return list(map(float, read(folder, pattern).split()))


def rank(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0]*len(order)
    i = 0
    while i < len(order):
        j = i+1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        for k in order[i:j]:
            out[k] = (i+j+1)/2
        i = j
    return out


def vote(score1, score2, target1, target2):
    v = (score2-score1)*(target2-target1)
    return .5 if v == 0 else float(v > 0)


def load_sample(name):
    d = ROCK / name
    raw = list(csv.reader(io.StringIO(read(d, "*.csv").decode("latin-1")), delimiter=";"))
    cols = raw[1]
    rows = raw[3:]
    lx, ly = [cols.index(k) for k in ("LVDT1", "LVDT2")]
    assert all(int(row[0]) == i for i, row in enumerate(rows))
    full = list(zip(vector(d, "*Stress.txt"), vector(d, "*strain.txt"), strict=True))
    assert len(full) == len(rows)
    where = defaultdict(list)
    for i, key in enumerate(full):
        where[key].append(i)
    seq = []
    for s, x, t in zip(vector(d, "*Stressnew.txt"), vector(d, "*strainnew.txt"),
                       vector(d, "*max_Samp.txt"), strict=True):
        i, = where[(s, x)]
        assert t > 0 and (not seq or seq[-1][0] < i)
        seq.append((i, float(rows[i][lx]), float(rows[i][ly]), t))
    return seq


def rock_test():
    pulses, pairs, results, samples = [], [], [], []
    for name, pressure in PRESSURE.items():
        seq = load_sample(name)
        base = st.median(r[3] for r in seq[:10])
        ratio = [r[3]/base for r in seq]
        gaps = {j for j in range(1, len(seq)) if not 9 <= seq[j][0]-seq[j-1][0] <= 11}
        label = "replicate" if name in REPLICATES else "development"
        samples.append(dict(rock=name, group=label, MPa=pressure, pulses=len(seq),
                            initial_median=base, min_ratio=min(ratio), max_ratio=max(ratio),
                            final_ratio=ratio[-1], final_xC=2/(1+ratio[-1]),
                            gaps_before=" ".join(map(str, sorted(gaps)))))
        for j, (row, left, right, t) in enumerate(seq):
            pulses.append(dict(rock=name, pulse=j, row=row, LVDT1=left, LVDT2=right,
                               T=t, ratio=ratio[j], xC=2/(1+ratio[j])))
        for n in (5, 2, 10):
            readings = {}
            zero = saturated = skipped = 0
            for j in range(max(9, n), len(seq)-1):
                if any(j-n < k <= j+1 for k in gaps):
                    skipped += 1
                    continue
                a, b = (seq[j][k]-seq[j-n][k] for k in [1, 2])
                denom = abs(a)+abs(b)
                if not denom:
                    zero += 1
                    continue
                saturated += int(a*b <= 0)
                readings[j] = dict(V=((a-b)/denom)**2, raw=abs(a-b), travel=(a+b)/2,
                                   previous=ratio[j], target=ratio[j+1])
            rows = []
            for j, u in readings.items():
                if j+n not in readings:
                    continue
                v = readings[j+n]
                lo, hi = sorted((u["travel"],v["travel"]))
                if lo <= 0 or lo < .9*hi:
                    continue
                first, second = u["target"], v["target"]
                oriented = (second/first if v["V"] < u["V"] else
                            first/second if u["V"] < v["V"] else 1)
                rec = dict(rock=name, length=n, start1=j, start2=j+n,
                           **{k+"1":x for k,x in u.items()}, **{k+"2":x for k,x in v.items()},
                           advantage_pct=100*(oriented-1), later_win=vote(0,1,first,second))
                for k in ("V", "raw", "travel", "previous"):
                    sign = -1 if k in ("V","raw") else 1
                    rec[k+"_win"] = vote(sign*u[k], sign*v[k], first, second)
                rows.append(rec)
            pairs.extend(rows)
            rho = st.correlation(rank([1-r["V"] for r in readings.values()]),
                                 rank([r["target"] for r in readings.values()]))
            results.append(dict(rock=name, group=label, length=n, starts=len(readings),
                                zero=zero, saturated=saturated, gap_omitted=skipped, pairs=len(rows),
                                ties=sum(r["V_win"] == .5 for r in rows),
                                **{k:st.mean(r[k+"_win"] for r in rows) if rows else ""
                                   for k in ("V","raw","travel","later","previous")},
                                median_advantage_pct=st.median(r["advantage_pct"] for r in rows) if rows else "",
                                rho=rho))
    OUTPUT["rock_pulses"] = pulses
    OUTPUT["rock_pairs"] = pairs
    OUTPUT["rock_scores"] = results
    OUTPUT["rock_paths"] = samples
    summary = []
    for length in (5,2,10):
        for group in ("development","replicate","all"):
            valid = [r for r in results if r["length"] == length and (r["group"] == group or group == "all") and r["pairs"]]
            summary.append(dict(length=length, group=group, rocks=len(valid),
                                pairs=sum(r["pairs"] for r in valid),
                                **{k:st.mean(r[k] for r in valid) for k in ("V","raw","travel","later","previous","rho")}))
    OUTPUT["rock_summary"] = summary
    assert len(pulses) == 1372


def rig_test():
    def get(z, name):
        return track(RIG.relative_to(ROOT).as_posix()+"!"+name,z.read(name))
    cycles = []
    with ZipFile(RIG) as z:
        status = np.loadtxt(io.BytesIO(get(z,"profile.txt")),dtype=int)
        assert status.shape == (2205,5)
        indices = np.flatnonzero(status[:,4] == 0)
        def sensor(k):
            # Keep each minute separate. Parsing one 80 MB buffer is slow on Windows.
            buf = io.BytesIO(get(z,k+".txt"))
            rows = np.empty((len(indices),6000))
            wanted = {i:j for j,i in enumerate(indices)}
            for i,line in enumerate(buf):
                if i in wanted:
                    vec = np.fromstring(line,dtype=float,sep=" ")
                    assert vec.size == 6000
                    rows[wanted[i]] = vec
            assert i+1 == len(status) and np.isfinite(rows).all()
            return rows
        a,b = sensor("PS1"),sensor("PS2")
    def score(x,y):
        den = np.abs(x)+np.abs(y)
        ratio = np.divide(y-x,den,out=np.full_like(x,np.nan),where=den>0)
        return np.nanmean(ratio**2,axis=1)
    def bins(v):
        return v.reshape(len(v),12,500).mean(axis=2)
    metrics = {"V":score(a,b), "abs_gap":np.mean(abs(a-b),axis=1),
               "pressure":(a.mean(axis=1)+b.mean(axis=1))/2,
               "gap_of_means":abs(a.mean(axis=1)-b.mean(axis=1)),
               "V_5sec":score(bins(a),bins(b)),
               "V_30s_shift":score(a,np.roll(b,3000,axis=1))}
    zero = ((a==0)&(b==0)).sum(axis=1)
    sat = ((a*b<=0)&((a!=0)|(b!=0))).sum(axis=1)
    groups = defaultdict(list)
    for i, index in enumerate(indices):
        cooler,valve,pump,acc = key = tuple(int(x) for x in status[index,:4])
        row = dict(cycle=int(index)+1, cooler=cooler,valve=valve,pump=pump,acc=acc,
                   zeros=int(zero[i]),saturated=int(sat[i]),
                   **{k:float(v[i]) for k,v in metrics.items()})
        cycles.append(row)
        groups[key].append(row)
    assert len(groups)==144
    cells = []
    for (c,v,p,a0),rr in sorted(groups.items()):
        cells.append(dict(cooler=c,valve=v,pump=p,acc=a0,n=len(rr),first=rr[0]["cycle"],last=rr[-1]["cycle"],
                          **{k:st.median(r[k] for r in rr) for k in metrics}))
    scores = []
    contrasts = []
    for arm, levels in [("valve",[73,80,90,100]),("pump",[2,1,0])]:
        keep = [k for k in ("cooler","valve","pump","acc") if k != arm]
        matched = defaultdict(dict)
        for r in cells:
            matched[tuple(r[k] for k in keep)][r[arm]] = r
        for key, block in matched.items():
            assert set(block) == set(levels)
            order = [block[j] for j in levels]
            for metric in metrics:
                values = [r[metric] for r in order]
                contrasts.append(dict(arm=arm, metric=metric, fixed=" ".join(f"{k}={v}" for k,v in zip(keep,key)),
                    first=values[0], second=values[1], third=values[2],
                    fourth=values[3] if len(values)==4 else "", last=values[-1],
                    delta=values[-1]-values[0], lower=int(values[-1]<values[0]),
                    decreasing=int(all(x>y for x,y in zip(values,values[1:]))),
                    increasing=int(all(x<y for x,y in zip(values,values[1:]))),
                    ordered_in_time=int(all(x["last"]<y["first"] for x,y in zip(order,order[1:])))))
        for metric in metrics:
            subset = [r for r in contrasts if r["arm"] == arm and r["metric"] == metric]
            scores.append(dict(arm=arm, metric=metric, sets=len(subset),
                **{k:sum(x[k] for x in subset) for k in ("lower","decreasing","increasing","ordered_in_time")},
                median_first=st.median(x["first"] for x in subset),
                median_last=st.median(x["last"] for x in subset),
                median_change=st.median(x["delta"] for x in subset)))
    OUTPUT["rig_cycles"] = cycles
    OUTPUT["rig_cells"] = cells
    OUTPUT["rig_contrasts"] = contrasts
    OUTPUT["rig_scores"] = scores


def canonical(x):
    return format(x,".12g") if isinstance(x,float) else x


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError("Use Python without -O.")
    rock_test()
    rig_test()
    OUTPUT["source_files"]=HASHES
    path=HERE/"results"
    if args.write:
        path.mkdir(exist_ok=True)
    for name, rows in OUTPUT.items():
        text=io.StringIO(newline="")
        writer=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k:canonical(v) for k,v in row.items()})
        f=path/(name+".csv")
        if args.write:
            f.write_text(text.getvalue(),encoding="utf-8",newline="")
        elif f.read_text(encoding="utf-8") != text.getvalue():
            raise ValueError(f"Changed values or sources in {f.name}")
        if name in {"rock_summary","rig_scores"}:
            print(text.getvalue())
    print(len(OUTPUT),"files", "written" if args.write else "matched")


if __name__=="__main__":
    main()
