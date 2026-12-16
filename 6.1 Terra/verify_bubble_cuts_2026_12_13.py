"""Reconcile stored ARA bubble measurements with the public archive, offline.

Run with Python 3, NumPy and pandas. No new event search or forecast. By
default this also checks the two Terra CSVs if present. --save writes new
CSVs in this directory only, with exclusive creation. No source is modified.
"""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
B = HERE.parent / "analysis/vertical_ara_bubbles"
R = B / "results"
REPORT = json.loads(next(B.glob("T334*RESULTS.json")).read_text(encoding="utf-8-sig"))
LENGTH = 1/1920
AREA = 0.00009375**2
ROUND = 0.0000500001
KEY = ["video", "ID", "frame_number"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(actual, reference, atol=2e-11):
    np.testing.assert_allclose(actual, reference, rtol=0, atol=atol, equal_nan=False)


def read(path):
    return pd.read_csv(path, float_precision="round_trip")


def result(pattern):
    path, = R.glob(pattern)
    return read(path)


def load_tracks():
    archive = B / "data.zip"
    data = archive.read_bytes()
    require(hashlib.md5(data).hexdigest() == "b5f90829bb5fa0e6a4fc711697d69d58", "Zenodo MD5")
    require(hashlib.sha256(data).hexdigest().upper() == REPORT["data_zip_sha256"], "T334 SHA256")
    files = sorted((B / "source_data").glob("*.csv"))
    frames = []
    with zipfile.ZipFile(archive) as z:
        require(sorted(z.namelist()) == [p.name for p in files], "archive file list")
        for p in files:
            require(p.read_bytes() == z.read(p.name), p.name)
            frame = read(p)
            frame["video"] = p.name[:3]
            frames.append(frame)
    d = pd.concat(frames, ignore_index=True).sort_values(KEY).reset_index(drop=True)
    require(not d.duplicated(KEY).any(), "duplicate source key")
    same(d["time [sec]"], d.frame_number / 50)
    print("Matching files / source rows:", len(files), len(d))
    return d


def check_units(d):
    for label in ("cx_pos", "cy_pos", "perimeter", "approx_diameter"):
        px, m = d[label+" [px]"], d[label+" [m]"]
        same(px*LENGTH, m, ROUND)
        print(label, "median mm per pixel", (1000*m/px).median())
    a, am = d["size [px^2]"], d["size [m^2]"]
    same(a * AREA, am, 1.7e-10)
    print("Area-implied mm per pixel", 1000*np.sqrt((am/a).median()))
    print("Scale ratios, radius and area:", LENGTH/np.sqrt(AREA), LENGTH**2/AREA)
    for unit in ("px", "m"):
        ar = d["size ["+unit+"^2]"]
        ratio = np.pi*d["approx_diameter ["+unit+"]"]**2/(4*ar)
        circ = 4*np.pi*ar/d["perimeter ["+unit+"]"]**2
        print(unit, "disc area / listed area", ratio.agg(["min","median","max"]).to_list(),
              "circularity median / max", circ.median(), circ.max())
    # Same tracker ID and adjacent frames only. Test against reporting precision.
    next_row = d.video.eq(d.video.shift()) & d.ID.eq(d.ID.shift()) & d.frame_number.diff().eq(1)
    x, y = d["cx_pos [px]"], d["cy_pos [px]"]
    print("Consecutive pairs:", next_row.sum())
    for name, delta, col in (("dx", x.diff(), "x"), ("dy", y.diff(), "y"),
                             ("current y - previous x", y-x.shift(), "y")):
        error = (delta*50*LENGTH - d[col+"_velocity [m/s]"]).abs()[next_row]
        print(name, "matches", (error <= ROUND).sum(), "median absolute error", error.median())
        same((error <= ROUND).sum(), 1 if name=="dy" else 313357)
    print("Equal previous x and y:", (x.shift()==y.shift())[next_row].sum())


def positions(df, unit="m"):
    return df["cx_pos ["+unit+"]"].to_numpy() + 1j*df["cy_pos ["+unit+"]"].to_numpy()


def check_mergers(d):
    events = result("vertical_ara_bubble_events.csv")
    idx = d.set_index(KEY)
    ids = ["video", "frame", "inherited_id", "joining_id"]
    t329 = result("T329*EVENTS.csv").sort_values(ids).reset_index(drop=True)
    t332 = result("T332*EVENTS.csv").sort_values(ids).reset_index(drop=True)
    require(t329[ids].equals(t332[ids]), "T329 / T332 keys")

    def get(rows, ident, offset=0):
        keys = list(zip(rows.video, rows[ident], rows.frame+offset))
        return idx.loc[keys].reset_index(drop=True)

    a, b = [get(events, col) for col in ("child_small_id", "child_large_id")]
    parent = get(events, "parent_id", 1)
    same(events.child_ratio, b["size [m^2]"]/a["size [m^2]"])
    same(events.parent_ratio, parent["size [m^2]"]/b["size [m^2]"])
    same(events.parent_speed_reported, np.hypot(parent["x_velocity [m/s]"],parent["y_velocity [m/s]"]))
    table = events[["detector","split","video","frame","child_small_id","child_large_id","parent_id"]].copy()
    for unit in ("m", "px"):
        dist = abs(positions(a, unit)-positions(b, unit))
        radii = sum(np.sqrt(row["size ["+unit+"^2]"]/np.pi) for row in (a,b))
        table["distance_"+unit] = dist
        table["sum_radii_"+unit] = radii
        table["separation_"+unit] = dist/radii
    same(table.separation_m, events.separation_norm)
    table["below_065_in_pixels"] = table.separation_px < 0.65
    require(table.below_065_in_pixels.all(), "review the separation ranges")
    seams = set(t329[ids].itertuples(index=False, name=None))
    table["primary_used_by_T329_T332"] = [
        r.detector == "primary" and r.parent_id in (r.child_small_id,r.child_large_id)
        and (r.video,r.frame,r.parent_id,r.child_small_id+r.child_large_id-r.parent_id) in seams
        for r in table.itertuples()]
    same(table.primary_used_by_T329_T332.sum(), len(t329))
    print(table.groupby("detector")[["separation_m","separation_px"]].agg(["size","min","median","max"]))
    print("Below minimum / primary reused:", table.below_065_in_pixels.sum(), table.primary_used_by_T329_T332.sum())

    def step(col, lag):
        return positions(get(t329,col,lag+1)) - positions(get(t329,col,lag))
    first, second, third = [step("inherited_id", j) for j in (-1,1,2)]
    other = step("joining_id",-1)
    same(np.angle(second/first)*t329.contact_sign/np.pi % 2, t329.x_AA)
    same(abs(np.angle(other/first))/np.pi, t332.f_child)
    same(abs(np.angle(third/second))/np.pi, t332.f_parent)
    same(t332.f_child-t332.f_parent, t332.zipper_contraction)
    print("T332 original mean Z by split", t332.groupby("split").zipper_contraction.mean().to_dict())
    return table


def selected_paths(d):
    # Same non-overlapping 32-step windows and same-prefix resolution gate as the original.
    gap = d.video.ne(d.video.shift()) | d.ID.ne(d.ID.shift()) | d.frame_number.diff().ne(1)
    start = np.flatnonzero(gap)
    n = np.diff(np.r_[start, len(d)])
    offsets = [i+j for i,count in zip(start,n) if count>=33 for j in range(0, count-32, 32)]
    z = positions(d)[np.array(offsets)[:,None]+np.arange(33)]
    keep = np.ones(len(z), dtype=bool)
    for size in (1,2,4,8,16):
        keep &= (abs(z[:,size]-z[:,0])>=0.0005) & (abs(z[:,2*size]-z[:,size])>=0.0005)
    keep &= abs(z[:,32]-z[:,0])>=0.0005
    ids = d.iloc[offsets][KEY].astype(str).agg(":".join,axis=1).to_numpy()
    print("Candidate / retained windows:", len(z), keep.sum())
    return dict(zip(ids[keep],z[keep]))


def check_lineages(paths):
    # Recreate the published intact / next-root comparison with the original
    # video exclusions. Each vector spans the first 2, 4, 8, 16 or 32 steps.
    groups = {}
    for k, xy in paths.items():
        video, ident, start = k.split(":")
        groups.setdefault(video, []).append((int(start),int(ident),xy[[2,4,8,16,32]]-xy[0]))
    alpha = REPORT["calibration_fitted_reciprocal_alpha"]

    def score(parts):
        u = np.abs(np.concatenate(parts).ravel())/2
        m = np.median(np.log(u[u<1]))
        p = np.median(np.log(u[u>1]))
        return (abs(m+np.log(alpha))+abs(p-np.log(alpha)))/2

    for split, lo, hi in (("evaluation",8,28),("holdout",29,35)):
        intact, broken = [], []
        for video, members in groups.items():
            if len(members)<2 or not lo<=int(video[1:])<=hi:
                continue
            z = np.array([x[2] for x in sorted(members, key=lambda x:x[:2])])
            intact.append(z[:,1:]/z[:,:-1])
            broken.append(np.roll(z,-1,axis=0)[:,1:]/z[:,:-1])
        ref = REPORT["identity_control"][split]
        scores = [len(intact), score(intact), score(broken)]
        same(scores,[ref["videos"],ref["observed_score"],ref["broken_score"]])
        print(split,"lineage comparison videos / intact / broken:",scores)


def with_key(frame):
    frame["root_key"] = frame.video+":"+frame.track_id.astype(str)+":"+frame.start_frame.astype(str)
    return frame


def decode(paths):
    events = result("T334*EVENTS.csv").sort_values(["root_key","level"]).reset_index(drop=True)
    keys = events.root_key.unique()
    require(set(keys)==set(paths), "raw and saved roots differ")
    n = len(keys)
    same(events.level, np.tile(np.arange(4), n))
    span = events.child_frames.to_numpy()
    same(span, np.tile([2,4,8,16], n))
    xy = np.array([paths[k] for k in keys])
    z = xy[:,[2,4,8,16,32]] - xy[:,[0]]
    q = 2*events.u.to_numpy()*np.exp(1j*events.delta_rad.to_numpy())
    same(abs(q),events.raw_scale)
    same(q, (z[:,1:]/z[:,:-1]).ravel())
    # Decode using only the last vector per window and four stored radial-turn pairs.
    parent = z[:,-1]
    back = [parent]
    for multiplier in q.reshape(n,4).T[::-1]:
        back.append(back[-1]/multiplier)
    rebuilt = np.column_stack(back[::-1])
    same(rebuilt,z)
    print("Max endpoint reconstruction error (m)",abs(rebuilt-z).max())
    print("Max product error",abs(events.u.to_numpy().reshape(n,4).prod(1)-abs(z[:,-1]/z[:,0])/16).max())

    a = rebuilt[:,:-1].ravel()
    b = a*(q-1)
    beta = abs(q-1)
    direct = abs(q)/(1+beta)
    same((1+beta)*direct/2,events.u)
    folded = np.maximum(beta,1/beta)
    old = with_key(result("dyadic_chain_root_levels.csv")).set_index(["root_key","level"])
    same(folded, old.loc[list(zip(events.root_key,events.level+1)),"ratio_real"])
    angles = with_key(result("octave_projection_root_results.csv")).set_index("root_key").loc[keys]
    for k in range(4):
        for name,v in (("a",a),("b",b),("parent",a+b)):
            same(abs(v[k::4]),angles[f"level_{k}_{name}_magnitude"])
            if name!="parent":
                cosine = np.cos(np.angle((a+b)[k::4]/v[k::4]))
                same(cosine,angles[f"level_{k}_{name}_signed_cosine"])
                same(2*abs(cosine),angles[f"level_{k}_{name}_ara_projection"])
    print("Largest absolute dyadic ratio difference",
          abs(folded-old.loc[list(zip(events.root_key,events.level+1)),"ratio_real"].to_numpy()).max())
    out=events[["split","root_key","level","child_frames","quadrant","u","delta_deg"]].copy()
    out["first_mm"],out["second_mm"],out["net_mm"] = abs(a)*1000,abs(b)*1000,abs(a+b)*1000
    out["second_over_first"] = beta
    out["turn_A_to_B_deg"] = np.angle(q-1,deg=True)
    out["two_step_directness"] = direct
    out["original_folded_ratio"] = folded
    out["all_step_sum_mm"] = [1000*sum(abs(np.diff(paths[k][:2*h+1]))) for k,h in zip(events.root_key,span)]
    out["radial_contraction"] = out.u < 1-1e-12
    out["longer_second_despite_contraction"] = out.radial_contraction & (beta>1+1e-10)
    labels = np.where(abs(events.delta_rad)<=1e-12, "boundary",
                      np.char.add(np.where(out.radial_contraction,"contracting_","expanding_"),
                                  np.where(events.delta_rad>0,"forward","reverse")))
    require((labels==events.quadrant.to_numpy()).all(), "T334 quadrant mismatch")
    print(out.groupby("split").agg(videos=("root_key",lambda x:x.str[:3].nunique()),
          windows=("root_key","nunique"),steps=("u","size"),below=("radial_contraction","sum"),
          longer=("longer_second_despite_contraction","sum")))
    print("Marked windows:",out.loc[out.longer_second_despite_contraction,"root_key"].nunique())
    counts=out.groupby("root_key").radial_contraction.sum()
    print("Number of contractions within each window:", counts.value_counts().sort_index().to_dict())
    print(out.loc[((out.root_key=="V30:13:42") & (span==16)) |
                  ((out.root_key=="V35:3594:2212") & (span==4))].to_string(index=False))
    return out


def confirm_summaries(out):
    cells = result("T334*CELLS.csv")
    nulls = result("T334*NULLS.csv")
    for split, s in out.groupby("split"):
        cell = cells[(cells.split==split)&(cells.carrier_name=="primary_two")&(cells.level=="pooled")].iloc[0]
        low, high = s.u[s.u<1],s.u[s.u>1]
        product = low.median()*high.median()
        same(product,cell["product"])
        same(np.exp((np.median(np.log(high))-np.median(np.log(low)))/2), cell.implied_alpha)
        logs = np.log(2*s.u.to_numpy().reshape(-1,4))
        print(split,"product / median geometric climb",product,np.exp(np.median(logs.mean(1))))
        if split != "calibration":
            draws = nulls[nulls.split==split]
            better = (draws.score<=draws.observed_score).sum()
            p=(better+1)/(len(draws)+1)
            same(p,REPORT["temporal_null"][split]["empirical_p"])
            print(split,"stored shuffles at least as close / count / p:",better,len(draws),p)


def check_table(table, filename, save):
    path = HERE / filename
    if save and not path.exists():
        table.to_csv(path,index=False,mode="x",float_format="%.12g")
    if path.exists():
        pd.testing.assert_frame_equal(read(path),table.reset_index(drop=True),
                                      check_dtype=False, rtol=1e-10, atol=1e-10)
        print("Checked",filename)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save",action="store_true",help="save missing Terra tables only")
    opts=parser.parse_args()
    data=load_tracks()
    check_units(data)
    contacts=check_mergers(data)
    paths=selected_paths(data)
    check_lineages(paths)
    readings=decode(paths)
    confirm_summaries(readings)
    check_table(contacts,"bubble_merger_unit_check_2026-12-13.csv",opts.save)
    check_table(readings,"bubble_two_cut_readings_2026-12-13.csv",opts.save)
    print("All selected archive checks passed.")


if __name__=="__main__":
    main()
