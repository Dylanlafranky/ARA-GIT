"""Local rechecks for the six-level evidence review. Python 3.10+, standard library.
Read existing predictions, coordinates and model summaries. Never refit a model.
Run from any directory. --write refreshes only the three generated CSVs here.
"""
import argparse
import csv
import io
import itertools
import json
import math
import re
import statistics as st
import subprocess
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHECKS = []
USED = set()


def source(pattern):
    found = list(ROOT.glob(pattern))
    if len(found) != 1:
        raise ValueError(f"{pattern} has {len(found)} matches")
    path = found[0]
    USED.add(path)
    return path


def table(pattern):
    with source(pattern).open(encoding="utf-8-sig", newline="") as fp:
        return list(csv.DictReader(fp))


def record(group, basis, metric, value, expected=None, tol=1e-6):
    if expected is not None and abs(value-expected) > tol:
        raise ValueError(f"{group} {metric}: {value} vs {expected}")
    if not math.isfinite(value):
        raise ValueError(metric)
    CHECKS.append((group, basis, metric, value))


def average_recall(pairs):
    classes = sorted({y for y, _ in pairs})
    return st.mean(st.mean(y == p for y,p in pairs if y == c) for c in classes)


def enso():
    data = table("TheFormula/23 - */T338_ENSO_THREE_TIER_TRANSPORT_COORDINATES.csv")
    rows = [r for r in data if "2005-01" <= r["date"] < "2026-01"]
    assert len(rows) == 252
    windows = []
    numbers = []
    for i, r in enumerate(rows):
        assert r["date"][:7] == f"{2005+i//12}-{1+i%12:02d}"
        o, a, x = map(float, (r["ocean_state"],r["atmos_state"],r["ara_parent"]))
        s = abs(o) + abs(a)
        assert s > 0 and abs(x - (1+(o+a)/s)) < 1e-12
        p = x/2
        l = float(r["ara_la_child"] or 0)/2
        e = float(r["ara_el_child"] or 0)/2
        # A missing child share multiplies zero. Never impute an active share.
        if not r["ara_la_child"]:
            assert p == 1
        if not r["ara_el_child"]:
            assert p == 0
        ohat = s*(p*(1-e)-(1-p)*(1-l))
        ahat = s*(p*e-(1-p)*l)
        numbers.append((x,s,abs(o-ohat),abs(a-ahat)))
    xs = [v[0] for v in numbers]
    zero = [v[1] for v in numbers if v[0]==0]
    for i in range(len(rows)-2):
        first,mid,last = rows[i:i+3]
        same = xs[i] == xs[i+2]
        changed = any(float(first[k])!=float(last[k]) for k in ("nino34_raw","soi_raw"))
        flow = float(first["ara_parent_flow"])-1
        diff = xs[i+2]-xs[i]
        windows.append((first["date"],mid["date"],last["date"],*xs[i:i+3],same,changed,
                        same and xs[i+1]!=xs[i],numbers[i][1],numbers[i+2][1],
                        (1 if diff>0 else -1 if diff<0 else 0),
                        (1 if flow>0 else -1 if flow<0 else 0)))
    def emit(k,v,ref=None):
        record("T338","monthly coordinates",k,v,ref)
    emit("months",len(rows),252)
    emit("months at zero",len(zero),126)
    emit("months at two",xs.count(2.),72)
    emit("smallest activity at zero",min(zero))
    emit("largest activity at zero",max(zero))
    emit("max ocean reconstruction error",max(t[2] for t in numbers),0)
    emit("max atmospheric reconstruction error",max(t[3] for t in numbers),0)
    emit("two-month windows",len(windows),250)
    emit("identical endpoint parent",sum(w[6] for w in windows),151)
    emit("of those, changed raw inputs",sum(w[6] and w[7] for w in windows),150)
    emit("of those, different middle parent",sum(w[8] for w in windows),25)
    pairs=[(w[-2],w[-1]) for w in windows if w[-2] and w[-1]]
    emit("nonzero target and predictor",len(pairs),99)
    emit("balanced accuracy, changed parent",round(average_recall(pairs),4),.6241)
    # Retrospective diagnostic on shared nonzero signs, not the original scoring.
    shared=[]
    for i,w in enumerate(windows):
        prev=xs[i-1] if i else float(data[data.index(rows[0])-1]["ara_parent"])
        d=xs[i]-prev
        if d and w[-2] and w[-1]:
            shared.append((w[-2],w[-1],1 if d>0 else -1))
    emit("common nonzero target, flow and previous change",len(shared))
    for j, label in [(1,"flow"),(2,"previous change"),(-2,"reverse previous change")]:
        emit("matched balanced accuracy "+label,
             average_recall([(v[0],v[abs(j)]*(1 if j>0 else -1)) for v in shared]))
    # Exploratory comparisons. At a pole, nonzero changes can only be inward.
    assert all(w[-1] and w[3]!=1 for w in windows)
    for side in ("all","pole","interior"):
        a=[w for w in windows if side=="all" or (w[3] in (0,2))==(side=="pole")]
        moved=[w for w in a if w[-2]]
        emit(side+" starts",len(a))
        emit(side+" changed",len(moved))
        for label,guess in [("flow",lambda w:w[-1]),("toward 1",lambda w:1 if w[3]<1 else -1)]:
            emit(side+" changed, balanced accuracy "+label,average_recall([(w[-2],guess(w)) for w in moved]))
    for poles in [(0,2),(0,),(2,)]:
        a=[(bool(w[-2]),w[-1]*(1-w[3])>0) for w in windows if w[3] in poles]
        name="pole "+" or ".join(map(str,poles))
        emit(name+" departure balanced accuracy",average_recall(a))
        for inward in (True,False):
            d=[y for y,pred in a if pred==inward]
            label=name+(" inward" if inward else " outward")
            emit(label+" starts",len(d))
            emit(label+" departures",sum(d))
            emit(label+" departure fraction",st.mean(d))
    return windows


def measurements():
    p="analysis/quantum/"
    folds=table(p+"Q2_PUBLIC_HARDWARE_IQ_FOLDS.csv")
    for arm in ("i_only","ara_twocut"):
        a=[r for r in folds if r["run"]=="primary_first_readout" and r["arm"]==arm]
        assert len(a)==6
        ba=st.mean((int(r["tp"])/(int(r["tp"])+int(r["fn"]))+
                    int(r["tn"])/(int(r["tn"])+int(r["fp"])))/2 for r in a)
        record("Q2","condition counts",arm,ba,.882838 if arm=="i_only" else .882808)
    a=table("analysis/hydraulics/H1_PUBLIC_HYDRAULIC_PREDICTIONS.csv")
    assert len(a)==2205
    for key, ref in [("single",.711848),("pair",.877304),("raw_pair",.877304),
                     ("phase_destroyed",.266827),("forest",.955753)]:
        score=average_recall([(r["truth"],r[key+"_prediction"]) for r in a])
        record("H1","cycle predictions",key,score,ref)
    record("H1","cycle predictions","raw vs ARA disagreements",
           sum(r["pair_prediction"]!=r["raw_pair_prediction"] for r in a),0)
    a=table(p+"Q4_BELL_PARENT_CHILD_PROJECTIONS.csv")
    for key in ("local_child","same_axis_parent"):
        v=[abs(float(r["expectation"])) for r in a if r["group"]==key]
        record("Q4","measured projections","mean absolute "+key, st.mean(v))
    a=table(p+"Q9_INFORMATION3_BELL_ALLOCATIONS.csv")
    record("Q9","88 matrix summaries","max full reconstruction error",
           max(float(r["rho_reconstruction_fro_error"]) for r in a))
    b=table(p+"Q9_INFORMATION3_BELL_COMPLETIONS.csv")
    assert (len(a),len(b))==(88,72)
    signs = [(float(r["actual_hidden_v"]),float(r["ara_information3_fill"])) for r in b]
    # In Q9 sign_of(0) is +1. Also score strict agreement for transparency.
    record("Q9","72 masked values","sign accuracy, zero assigned positive",
           st.mean((x>=0)==(p>=0) for x,p in signs),.625)
    record("Q9","72 masked values","strictly same nonzero sign, share of all",
           st.mean(x*p>0 for x,p in signs))
    record("Q9","72 masked values","zero predictions",sum(p==0 for x,p in signs))
    record("Q9","72 masked values","zero targets",sum(x==0 for x,p in signs),0)
    a=[r for r in table(p+"Q25_ARA9_BLIND_MISSING_CUT_PREDICTIONS.csv") if r["group"]=="primary"]
    for name,rows in [("primary",a),("common", [r for r in a if r["physical_midpoint_prediction_connected"]])]:
        record("Q25","masked predictions",name+" rows",len(rows))
        for model in ["ara","ridge"]+(["physical_midpoint"] if name=="common" else []):
            mae=st.mean(abs(float(r["target_connected"])-float(r[model+"_prediction_connected"])) for r in rows)
            record("Q25","masked predictions",name+" MAE "+model,mae)
    a=table("analysis/muon/T396*/T396_NLL_COMPARISON.csv")
    scores={r["model"]:float(r["mean_nll"]) for r in a}
    for key in ["joint_information3","additive_factorized"]:
        record("T396","simulation model scores","NLL improvement "+key,scores["parent_only"]-scores[key])
    prefix="analysis/irrationality_di_ara/"
    a=table(prefix+"T465*/results/T465_HOLDOUT_PREDICTIONS.csv")
    for key in ["Mechanical state","State + R_AB","State + connection array"]:
        # T465 gives each sample the same total weight, not each sensor row.
        v=[st.mean(abs(float(r[key])-float(r["remaining_fraction"])) for r in a
                   if r["sample"]==s) for s in set(r["sample"] for r in a)]
        record("T465","two equally weighted specimens",key,st.mean(v))
    a=table(prefix+"T459*/results/T459_DELAY_SUMMARY.csv")
    v=[100*(1-float(r["holdout_live_dispersion_mag"])/float(r["holdout_zero_dispersion_mag"])) for r in a]
    record("T459","8 branch summaries","better than zero lag",sum(x>0 for x in v),7)
    record("T459","8 branch summaries","median improvement percent",st.median(v))
    record("T459","8 branch summaries","median absolute delay difference days",
           st.median(abs(float(r["learned_delay_days"])-float(r["published_delay_days"])) for r in a),1.5)
    a=table(prefix+"T469*/results/T469_MODEL_METRICS.csv")
    scores={r["model"]:float(r["holdout_rmse_m"]) for r in a if r["holdout_rmse_m"]}
    record("T469","model summaries","paraboloid minus sphere RMSE in m",
           scores["paraboloid"]-scores["fixed hidden sphere"])
    p="analysis/gravity/"
    a=table(p+"connection_scale_G1*/results/orbits.csv")
    for body in ("Mercury","Mars"):
        v=[abs(float(r["sphere_error_pct"])) for r in a if r["stencil"]=="5" and r["body"]==body]
        record("G1","primary 5-point stencil","median absolute percent error "+body,st.median(v))
    a=[r for r in table(p+"T494*/comparison.csv") if r["spacing_s"]=="10"]
    assert len(a)==5
    for key in ["error_pct","speed_times_gap_error_pct"]:
        record("T494","five flybys at 10 s","max absolute "+key,max(abs(float(r[key])) for r in a))
    a=table("analysis/dark_sector/T487*/results/same_parent.csv")
    record("T487","comparison models","distinct internal readings",len(set(r["x_D"] for r in a)))
    record("T487","comparison models","largest parent discrepancy",max(float(r["max_delta_xP"]) for r in a))
    a=table("analysis/hydrogen/T496*/controls.csv")
    b=[r for r in a if r["case"]=="1s + 2s" and float(r["cycle"]) in (.25,.75)]
    record("T496","two coherent cuts","enclosed probability difference",abs(float(b[0]["inside"])-float(b[1]["inside"])),0.)
    for r in b:
        record("T496","two coherent cuts","outward current at "+r["cycle"],float(r["outward_current_au"]))
    a=table("analysis/hydrogen/T498*/partitions.csv")
    record("T498","24 count summaries","max total error",
           max(abs(float(r["pair_x"])+float(r["delta"])+2*(float(r["x"])-1)**2-2) for r in a),0.)

    assert len(a)==24 and len(b)==2
    a=table("analysis/ants/T486*/results/scores.csv")
    for model in ["ant","pair","ara","difference","restored"]:
        v=[float(r[model]) for r in a if r["mode"]=="all" and r["exp"] in ("A","B","C")]
        assert len(v)==3
        record("T486","equally weighted experiments","Brier "+model,st.mean(v))
    for run in ("T338","T339"):
        a=table("analysis/llm_training_dynamics/"+run+"_SUMMARY_METRICS.csv")
        scores={r["predictor"]:float(r["mae"]) for r in a if r["level"]!="stream" and r["split"]=="holdout"}
        for model in (["ara","persistence","local_trend"] if run=="T338" else ["ara_corrected","equal_average_t338"]):
            record(run+" LLM","holdout summaries","log MAE "+model,scores[model])
    a=table(prefix+"T447*/results/T447_METHOD_METRICS.csv")
    for r in a:
        record("T447","method summaries","MAE "+r["method"],float(r["mae"]))
    a=table(prefix+"T463*/results/T463_CLOSURE_METRICS.csv")
    for r in a:
        if r["cohort"]=="Holdout Cell 1":
            record("T463","3621 held-out cycles","closure MAE "+r["method"],float(r["closure_mae"]))
    a=table(prefix+"T463*/results/T463_REVERSAL_EXAMPLES.csv")
    record("T463","archived reversal examples","examples",len(a))
    for key,sign in [("amount",1),("area",-1)]:
        record("T463","archived reversal examples","max error on reversal "+key,
               max(abs(float(r["forward_"+key])-sign*float(r["reverse_"+key])) for r in a),0.)


def geometry():
    for n in range(3,13):
        def first_return(flips):
            phase=1
            for step in range(1,2*n+1):
                phase*=(-1)**flips[(step-1)%n]
                if step%n==0 and phase==1:
                    return step
        record("Cycles","one switch per edge","steps to joint return C"+str(n),
               first_return([1]*n),math.lcm(n,2))
        if n==5:
            record("Cycles","two switches on first visible step","steps to joint return C5",
                   first_return([2,1,1,1,1]),5)
    def area(v):
        return abs(sum((x*b-y*a) for (x,y),(a,b) in zip(v,v[1:]+v[:1])))/2
    h=[(math.cos(j*math.pi/3),math.sin(j*math.pi/3)) for j in range(6)]
    record("Geometry","circumradius one","hexagon / alternating triangle area",area(h)/area(h[::2]),2)
    for x in [1.,.5]:
        # The same first five vertices. Last vertex is x times its regular height above its base.
        alt=h[1::2]
        base=tuple((a+b)/2 for a,b in zip(*alt[:2]))
        last=tuple(b+x*(v-b) for b,v in zip(base,alt[2]))
        record("Geometry","sixth vertex height fraction "+str(x),"second / first triangle area",
               area(alt[:2]+[last])/area(h[::2]),x)
    p=[2/6,1/6,1/6,1/6,1/6]
    record("Geometry","six equiprobable positions, one pair merged","conditional entropy bits",
           math.log2(6)+sum(x*math.log2(x) for x in p),1/3)
    states=list(itertools.product((-1,1),repeat=2))
    record("Geometry","two binary cuts","distinct (a,b,ab)",len({(a,b,a*b) for a,b in states}),4)


def references():
    lines={}
    for md in HERE.glob("*.md"):
        for href in re.findall(r"\]\((<[^>\n]+>|[^()\n]+)\)",md.read_text(encoding="utf-8")):
            name,_,frag=href.strip("<>").partition("#")
            if not name or name.startswith("https://"):
                continue
            target=(HERE/unquote(name)).resolve()
            if not target.is_file() or not target.is_relative_to(ROOT):
                raise ValueError(f"{md.name}: broken link {href}")
            if target.parent==HERE:
                continue
            if frag.startswith("L"):
                if int(frag[1:])>target.read_bytes().count(b"\n")+1:
                    raise ValueError(f"{md.name}: broken line {href}")
            lines.setdefault(target,set()).add(md.name+("#"+frag if frag else ""))
    return lines


def csv_text(cols,rows):
    buf=io.StringIO(newline="")
    w=csv.writer(buf,lineterminator="\n")
    w.writerow(cols.split())
    w.writerows(rows)
    return buf.getvalue()


def emit(name,content,write):
    path=HERE/name
    if write:
        path.write_text(content,encoding="utf-8",newline="")
    elif path.read_text(encoding="utf-8")!=content:
        raise ValueError(f"{name} differs. Review inputs before using --write.")


def main():
    import hashlib
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O so assertions remain active.")
    windows=enso()
    measurements()
    geometry()
    emit("checks.csv",csv_text("study basis metric value",CHECKS),args.write)
    emit("enso_windows.csv",csv_text("start mid end parent0 parent1 parent2 same_endpoints raw_changed "
        "returned_after_change activity0 activity2 target_sign flow_sign",windows),args.write)
    lines=references()
    paths=sorted(USED|lines.keys(),key=lambda f:f.as_posix())
    rows=[]
    def git(*options):
        return subprocess.check_output(["git","-c","safe.directory="+ROOT.as_posix(),"-C",str(ROOT),*options])
    if args.write:
        head=git("rev-parse","--short","HEAD").decode().strip()
        tracked=set(git("ls-tree","-r","--name-only","-z","HEAD").decode().split("\0"))
        modified=set(git("diff","--name-only","-z","HEAD","--",*[f.relative_to(ROOT).as_posix() for f in paths]).decode().split("\0"))
    else:
        with (HERE/"sources.csv").open(encoding="utf-8",newline="") as inp:
            snapshot={r["path"]:(r["base"],r["at_review"]) for r in csv.DictReader(inp)}
    for f in paths:
        rel=f.relative_to(ROOT).as_posix()
        if args.write:
            state="local" if rel not in tracked else "modified" if rel in modified else "tracked"
            info=(head,state)
        else:
            info=snapshot[rel]
        # Ignore CRLF vs LF checkout settings.
        digest=hashlib.sha256(f.read_bytes().replace(b"\r\n",b"\n")).hexdigest()
        rows.append((rel,*info,int(f in USED)," ".join(sorted(lines.get(f,()))),digest))
    emit("sources.csv",csv_text("path base at_review used_in_calculation cited_from sha256_lf",rows),args.write)
    print(f"{len(CHECKS)} checks, {len(windows)} overlapping windows, {len(paths)} linked or calculated sources, "
          f"{len(USED)} calculation inputs. "+("CSV files written." if args.write else "All files match."))


if __name__=="__main__":
    main()
