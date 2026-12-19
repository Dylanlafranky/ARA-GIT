"""Post-result diagnostics for T499. Reads the first pass and the original UCI archive."""
from collections import defaultdict
import argparse
import csv
import hashlib
import math
from pathlib import Path
import statistics as st
from zipfile import ZipFile

import numpy as np
from measure import HERE, RIG, rank, canonical


def read(k):
    with (HERE/"results"/(k+".csv")).open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(k,rows):
    import io
    out=io.StringIO(newline="")
    w=csv.DictWriter(out, fieldnames=list(rows[0]),lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k:canonical(v) for k,v in r.items()})
    name=HERE/"results"/(k+".csv")
    if write:
        name.write_text(out.getvalue(),encoding="utf-8",newline="")
    else:
        assert out.getvalue()==name.read_text(encoding="utf-8"), k


def hydraulics():
    source=read("rig_cycles")
    ids=[int(r["cycle"]) for r in source]
    selected=set(ids)
    hashes=[]
    def channel(z,name,n):
        arr=[]
        h=hashlib.sha256()
        with z.open(name+".txt") as file:
            for i,line in enumerate(file,1):
                h.update(line)
                if i in selected:
                    arr.append(np.fromstring(line,dtype=float,sep=" "))
        a=np.stack(arr)
        assert a.shape==(len(source),n) and np.isfinite(a).all()
        hashes.append(dict(channel=name,sha256=h.hexdigest()))
        return a
    with ZipFile(RIG) as z:
        p,q=channel(z,"PS1",6000),channel(z,"PS2",6000)
        f1=channel(z,"FS1",600).mean(axis=1)
        f2=channel(z,"FS2",600).mean(axis=1)
    save("extra_channels",hashes)
    scores=["V","abs_gap","PS1","PS2","saturated_fraction","V_same_sign","FS1","FS2"]
    cycles=[]
    for i,row in enumerate(source):
        same=p[i]*q[i]>0
        assert int(row["zeros"])==0 and (~same).sum()==int(row["saturated"])
        a,b=p[i,same],q[i,same]
        interior=np.mean(((b-a)/(a+b))**2)
        frac=(~same).mean()
        full=frac+(1-frac)*interior
        assert abs(full-float(row["V"])) < 1.e-11
        assert abs(np.abs(p[i]-q[i]).mean()-float(row["abs_gap"]))<1.e-8
        cycles.append(dict(cycle=ids[i], **{k:int(row[k]) for k in ("cooler","valve","pump","acc")},
                           V=full, abs_gap=float(row["abs_gap"]), PS1=p[i].mean(),PS2=q[i].mean(),
                           saturated_fraction=frac,V_same_sign=interior,FS1=f1[i], FS2=f2[i]))
    save("extra_cycles",cycles)
    print("Ranges",p.min(),p.max(),q.min(),q.max(),"zeros",int((q==0).sum()),"negative",int((q<0).sum()))
    contrasts=[]
    for arm,levels in [("valve",[73,80,90,100]),("pump",[2,1,0])]:
        rest=[k for k in ("cooler","valve","pump","acc") if k!=arm]
        grouped=defaultdict(lambda:defaultdict(list))
        for r in cycles:
            grouped[tuple(r[k] for k in rest)][r[arm]].append(r)
        for key in scores:
            data=np.array([[st.median(r[key] for r in g[j]) for j in levels] for g in grouped.values()])
            dif=np.diff(data,axis=1)
            contrasts.append(dict(arm=arm,measure=key,sets=len(data),
                last_lower=int(sum(data[:,0]>data[:,-1])),last_higher=int(sum(data[:,0]<data[:,-1])),
                strictly_down=int(sum((dif<0).all(axis=1))),strictly_up=int(sum((dif>0).all(axis=1))),
                median_first=np.median(data[:,0]),median_last=np.median(data[:,-1]),
                median_delta=np.median(data[:,-1]-data[:,0])))
    save("extra_grades",contrasts)
    folds=[]
    grades=[73,80,90,100]
    for by in ("cooler","pump"):
        for hold in sorted(set(r[by] for r in cycles)):
            dev=[r for r in cycles if r[by]!=hold]
            test=[r for r in cycles if r[by]==hold]
            for key in scores:
                centres={v:st.median(r[key] for r in dev if r["valve"]==v) for v in grades}
                correct=defaultdict(list)
                for r in test:
                    vote=min(grades,key=lambda g:abs(r[key]-centres[g]))
                    correct[r["valve"]].append(int(r["valve"]==vote))
                recall=[st.mean(correct[g]) for g in grades]
                folds.append(dict(by=by,held_out=hold,measure=key,n=len(test),
                          **{"recall_"+str(k):v for k,v in zip(grades,recall)},balanced_accuracy=st.mean(recall)))
    save("extra_folds",folds)
    for key in scores:
        print(key,*[round(st.mean(r["balanced_accuracy"] for r in folds if r["by"]==by and r["measure"]==key),4)
                    for by in ("cooler","pump")])


def rock():
    data=defaultdict(list)
    for r in read("rock_pulses"):
        data[r["rock"]].append(r)
    results=[]
    for name,obs in data.items():
        y=[float(r["T"]) for r in obs]
        origin=st.median(y[:10])
        for r,v in zip(obs,y):
            assert abs(2*origin/(origin+v)-float(r["xC"]))<1.e-10
        movement={}
        for j in range(9,len(y)-1):
            sl=obs[j-5:j+2]
            if max(abs(int(t["row"])-int(s["row"])-10) for s,t in zip(sl,sl[1:]))>1:
                continue
            a,b=(float(sl[-2][k])-float(sl[0][k]) for k in ("LVDT1","LVDT2"))
            if a==b==0: continue
            movement[j]=((a+b)/2,abs(a-b)/(abs(a)+abs(b)))
        pairs=[]
        separate=[]
        end=-1
        for j,(left,vl) in movement.items():
            if j+5 not in movement: continue
            right,vr=movement[j+5]
            if min(left,right)<=0 or min(left,right)/max(left,right)<.90: continue
            score=(vl-vr)*(y[j+1]-y[j+6])
            good=.5 if score==0 else float(score<0)
            pairs.append(good)
            if j-5>end:
                separate.append(good)
                end=j+6
        original=next(r for r in read("rock_scores") if r["rock"]==name and r["length"]=="5")
        assert int(original["pairs"])==len(pairs) and abs(st.mean(pairs)-float(original["V"]))<1.e-9
        blocks=[]
        part=[]
        for j in movement:
            if part and part[-1]+1!=j: part=[]
            part.append(j)
            if len(part)==20:
                blocks.append(st.correlation(rank([-movement[k][1] for k in part]),
                                             rank([y[k+1] for k in part])))
                part=[]
        results.append(dict(rock=name,whole_rho=float(original["rho"]),blocks=len(blocks),
                            within_rho=st.mean(blocks),positive_blocks=sum(r>0 for r in blocks),
                            pairs=len(pairs),wins=sum(pairs),nonoverlap=len(separate),
                            nonoverlap_wins=sum(separate),nonoverlap_rate=st.mean(separate)))
    save("extra_rock",results)
    print("Block rho and nonoverlap rate",st.mean(r["within_rho"] for r in results),
          st.mean(r["nonoverlap_rate"] for r in results))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    write=p.parse_args().write
    if not __debug__:
        raise RuntimeError("Run without -O")
    rock()
    hydraulics()
    print("Follow-up written." if write else "All follow-up tables matched.")
