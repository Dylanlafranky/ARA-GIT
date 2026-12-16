"""Audit the saved Toyoura handovers. Run normally to read only.

Python with numpy and opencv-python. Use --save to also write the Terra
per-run register and unannotated full-frame extracts of SN103 060, runs g0 and g2.
Original inputs and outputs are never modified. No future events are scored.
"""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "analysis" / "irrationality_di_ara"
T = {k: next(BASE.glob(f"T{k}_*")) for k in (424, 425, 426)}
OUT = HERE / "Hourglass_2026-12-13"


def source(k, tag, ext="csv"):
    return T[k] / "results" / f"T{k}_{tag}.{ext}"


def table(k, tag):
    with source(k, tag).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def grouped(k, tag):
    groups = defaultdict(list)
    for row in table(k, tag):
        groups[row["run_id"]].append(row)
    return groups


def col(rows, key, dtype=float):
    return np.array([row[key] for row in rows], dtype=dtype)


def ema(values, alpha):
    y = values.copy()
    for i in range(1, len(y)):
        y[i] = alpha * values[i] + (1 - alpha) * y[i-1]
    return y


def inputs(rows):
    return np.column_stack((np.log1p(col(rows, "trav_raw")),
                            np.arctanh(col(rows, "conn_raw").clip(-.995, .995))))


def clock(g):
    # T424 labels use the entire run when estimating the threshold and endpoint.
    d = ema(col(g, "receive_raw"), .35)
    tail = d[3*len(g)//4:]
    mid = np.median(tail)
    threshold = max(mid + 6*(np.median(abs(tail-mid)) + 1e-9), .12*np.quantile(d, .95))
    active = d > threshold
    np.testing.assert_allclose(d, col(g, "receive_smooth"), atol=1e-10)
    np.testing.assert_array_equal(active, col(g, "direct_active", int))
    end = next((i for i in range(int(d.argmax())+1, len(g)-9)
                if not active[i:i+9].any() and active[i+9:].sum() <= 2), len(g)-1)
    assert end == int(g[0]["closure_index"]) and float(g[0]["fps"]) == 30
    return int(np.flatnonzero(active)[0]), end


def inside(x):
    return (np.abs(x - [.5, 1.5]) <= .25).all(axis=-1)


def route(x, onset, width=3):
    def starts(mask):
        return np.flatnonzero(np.convolve(mask, np.ones(width), "valid") == width)
    c = starts((x[:, 0] < 1) & (x[:, 1] > 1))
    m = starts((x[:, 0] > 1) & (x[:, 1] < 1))
    before, after = c[c+width <= onset], m[m > onset]
    if len(before) and inside(x[onset]) and len(after):
        back = c[c >= after[0]+width]
        if len(back):
            return int(before[-1]), int(after[0]), int(back[0])
    return None


def controls(x, onset, rng):
    # Evaluate each distinct anchor/shift once, then look up the seeded draws.
    n = len(x)
    eligible = np.arange(3, n-6)
    pseudo = rng.choice(eligible, 10000)
    inbox = rng.choice(eligible[inside(x[eligible])], 10000)
    offsets = rng.integers(1, n, 10000)
    hits = np.array([bool(route(x, i)) for i in range(n)])
    shift = np.array([bool(route(np.roll(x, i, axis=0), onset)) for i in range(n)])
    assert route(x[::-1], n-1-onset) is None
    return np.column_stack((hits[pseudo], shift[offsets], hits[inbox]))


def radial(x, frames, saved, events):
    z = (x[:, 0]-1) + 1j*(x[:, 1]-1)
    radius = np.abs(z)
    early = radius[:max(2, int(.4*len(z)))]
    floor = np.quantile(early[early > 0], .05)
    ok = radius > floor
    right = np.flatnonzero(ok[1:] & ok[:-1]) + 1
    q = z[right]/z[right-1]
    keep = (abs(np.log(abs(q))) > 1e-12) & (abs(np.angle(q)) > 1e-12)
    right, q = right[keep], q[keep]
    np.testing.assert_array_equal(frames[right], col(saved, "frame_right", int))
    np.testing.assert_array_equal(frames[right-1], col(saved, "frame_left", int))
    np.testing.assert_allclose(col(saved, "amplitude_floor"), floor)
    np.testing.assert_allclose(col(saved, "x_radial"), 2*abs(q)/(1+abs(q)))
    np.testing.assert_allclose(col(saved, "y_angular"), 1+np.angle(q)/np.pi)
    for v in events:
        i = int(v["frame"])
        assert max(frames[right][frames[right] <= i]) == int(v["transition_frame"])
    return right, floor


def forecast(rows, events, models):
    f = col(rows, "frame", int)
    y = col(rows, "target_next_handover", int)
    leads = np.array([int(v["frame"])-f for v in events])
    np.testing.assert_array_equal(y, ((4 <= leads) & (leads <= 14)).any(axis=0))
    for name, model in models.items():
        xx = np.stack([col(rows, c) for c in model["columns"]], axis=1)
        beta = model["beta"]
        linear = (xx-model["mean"])/model["scale"] @ beta[1:] + beta[0]
        np.testing.assert_allclose(1/(1+np.exp(-linear)), col(rows, "p_"+name), atol=1e-12)
    alarm = col(rows, "p_joint_di_ara") >= models["joint_di_ara"]["threshold"]
    lead = leads[:, alarm]
    broad = [max(t[(1 <= t) & (t <= 75)], default=0) for t in lead]
    return broad, int(((4 <= lead) & (lead <= 14)).any(axis=1).sum())


def camera_area(frame):
    small = cv2.resize(frame, (445, 445), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)[80:364, 124:320]


def check_transition(left, right, row):
    # Reconstruct the fixed T424 image regions at the Toyoura working resolution.
    flow = cv2.calcOpticalFlowFarneback(left, right, None, .5, 3, 17, 3, 5, 1.2, 0)
    def top_fifth(region):
        v = np.abs(region[..., 1]).ravel().astype(float)
        n = int(np.ceil(v.size/5))
        return np.sort(v)[-n:].mean()
    throat = top_fifth(flow[115:177, 66:129])
    receive = top_fifth(flow[177:257, 17:178])
    up = np.s_[39:119, 17:178]
    dx, dy = np.median(flow[up].reshape(-1, 2), axis=0)
    h, w = left[up].shape
    old = cv2.warpAffine(left[up], np.float32([[1, 0, dx], [0, 1, dy]]),
                         (w, h), borderMode=cv2.BORDER_REFLECT)
    u, v = [cv2.Laplacian(i, cv2.CV_32F, ksize=3).ravel() for i in (old, right[up])]
    conn = np.clip(np.corrcoef(u, v)[0, 1], -.999, .999)
    diff = cv2.absdiff(left, right).mean()
    np.testing.assert_allclose([throat, receive, conn, diff],
        [float(row[k]) for k in ("trav_raw", "receive_raw", "conn_raw", "global_diff")],
        atol=2e-5, rtol=2e-5, err_msg=row["run_id"]+" frame "+row["frame"])


def frame_check(video, indices, checks, save):
    """Read source movie by frame number. Red housing is a diagnostic, not a new flow label."""
    cap = cv2.VideoCapture(str(T[424]/"source_data"/video))
    assert cap.isOpened() and cap.get(cv2.CAP_PROP_FPS) == 30
    masks = {}
    areas = {}
    indices = indices | set(checks) | {i-1 for i in checks}
    for i in range(max(indices)+1):
        assert cap.grab()
        if i not in indices:
            continue
        ok, image = cap.retrieve()
        assert ok and image.shape == (816, 816, 3)
        areas[i] = camera_area(image)
        if i in checks:
            check_transition(areas[i-1], areas[i], checks[i])
        blue, green, red = cv2.split(image)
        masks[i] = (cv2.subtract(red, green) > 50) & (cv2.subtract(red, blue) > 50)
        if save and video == "SN103_ToyouraSand_060.mp4" and i in (55, 103, 649, 650, 652, 657, 672, 711):
            run = "g0" if i in (55, 103) else "g2"
            assert cv2.imwrite(str(OUT/f"060_{run}_{i}.jpg"), image, [cv2.IMWRITE_JPEG_QUALITY, 94])
    cap.release()
    return masks


def overlap(left, right):
    return (left & right).sum() / (left | right).sum()


def width_gap(mask):
    # The sign is an orientation cue. Both margins exclude the throat.
    y, x = np.nonzero(mask)
    return x[y < 340].std() - x[y >= 476].std()


def describe(rows, key):
    x = col(rows, key)
    print(f"{key:30s} min {min(x):10.6f}   median {np.median(x):10.6f}   max {max(x):10.6f}")


def audit(save, all_frames):
    if save:
        OUT.mkdir(exist_ok=True)
    model = source(424, "FROZEN_MODEL", "json").read_bytes()
    expected = source(424, "FROZEN_MODEL", "sha256").read_text().split()[0]
    assert any(hashlib.sha256(b).hexdigest() == expected for b in
               [model, model.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")])
    packet = json.loads(model)
    cal = packet["calibration"]
    lo, hi = np.quantile(inputs(table(424, "DEVELOPMENT_RAW_SIGNALS")), [.05, .95], axis=0)
    np.testing.assert_allclose([lo, hi], [[cal[k+"_q"+p] for k in ("trav","conn")] for p in ("05","95")])
    assert cal["ema_alpha"] == .25
    runs = grouped(424, "HOLDOUT_ARA_COORDINATES")
    scores = grouped(424, "HOLDOUT_SCORED_FRAMES")
    q = grouped(425, "HOLDOUT_GEOMETRIC_COORDINATES")
    events = grouped(425, "DIRECT_EVENT_GEOMETRIC_COORDINATES")
    stages = grouped(426, "RUN_STAGE_REGISTER")
    rng = np.random.default_rng(42620260824)
    nulls = np.zeros((10000, 3), dtype=int)
    all_leads, n_narrow = [], 0
    result, needed, checks = [], defaultdict(set), defaultdict(dict)
    widths = [1, 3, 5, 8]
    counts = np.zeros(len(widths), dtype=int)
    assert len(runs) == 16
    for k in (425, 426):
        record = json.loads(source(k, "SUMMARY", "json").read_text(encoding="utf-8-sig"))
        raw = (T[k]/f"T{k}_FROZEN_PROTOCOL.md").read_bytes().replace(b"\r\n", b"\n")
        assert any(hashlib.sha256(b).hexdigest() == record["protocol_sha256"].lower()
                   for b in [raw, raw.replace(b"\n", b"\r\n")])
    for key, g in runs.items():
        s = stages[key][0]
        f = col(g, "frame", int)
        assert np.all(np.diff(f) == 1)
        b, end = clock(g)
        fresh = 2*((inputs(g)-lo)/(hi-lo)).clip(0, 1)
        x = ema(fresh, .25)
        np.testing.assert_allclose(x, np.c_[col(g, "x_trav"), col(g, "x_conn")], atol=1e-11)
        np.testing.assert_allclose(np.gradient(x, axis=0)*30,
                                   np.c_[col(g, "dx_trav_dt"), col(g, "dx_conn_dt")], atol=1e-11)
        history = x[:end+1]
        a, m, r = route(history, b)
        assert (a,b,m,r) == tuple(int(s[k+"_index"]) for k in
                                  ("pre_connection", "opening", "movement", "reclosure"))
        assert int(s["closure_frame"]) == f[end] and s["complete_loop"] == "True"
        counts += [bool(route(history, b, w)) for w in widths]
        nulls += controls(history, b, rng)
        right, floor = radial(history, f[:end+1], q[key], events[key])
        assert len(scores[key]) == end+1 and int(g[r]["direct_active"]) == 1
        wide, narrow = forecast(scores[key], events[key], packet["models"])
        all_leads.extend(wide)
        n_narrow += narrow
        needed[g[0]["video"]].update(f[[0, b-2, b-1, b, b+7, m, r, end, -1]])
        if key == "SN103_ToyouraSand_060_g0":
            # Retrospective illustration. Match by position, then read the incoming steps.
            distances = np.linalg.norm(history[r:]-history[b], axis=1)
            k = r + int(np.argmin(distances))
            assert (f[b], f[k]) == (55, 103)
            needed[g[0]["video"]].add(f[k])
            u, v = x[b]-x[b-1], x[k]-x[k-1]
            angle = np.degrees(np.arctan2(abs(u[0]*v[1]-u[1]*v[0]), u@v))
            print("060_g0 closest later pair", f[b], f[k], "distance", distances.min(),
                  "angle between incoming T424 steps (degrees)", angle)
            for i in (b, k):
                print("Frame", f[i], "previous", x[i-1], "current", x[i],
                      "incoming step", x[i]-x[i-1], "kept in T425", i in right)
        for j in (range(len(g)) if all_frames else (b, m, r-1, r, r+1, end)):
            checks[g[0]["video"]][f[j]] = g[j]
        result.append(dict(
            run_id=key, video=g[0]["video"], initial=f[0], opening=f[b], movement=f[m], reclosure=f[r],
            confirmed=f[r+2], terminal=f[end], final=f[-1], previous_C1=x[b-1,0], previous_C2=x[b-1,1],
            fresh_C1=fresh[b,0], fresh_C2=fresh[b,1], opening_C1=x[b,0], opening_C2=x[b,1],
            opening_midpoint=x[b].mean(), previous_midpoint=x[b-1].mean(),
            distance_to_equality=abs(x[b,1]-x[b,0])/np.sqrt(2),
            movement_C1=x[m,0], movement_C2=x[m,1], reclosure_C1=x[r,0], reclosure_C2=x[r,1],
            terminal_C1=x[end,0], terminal_C2=x[end,1], initial_C1=x[0,0], initial_C2=x[0,1],
            final_C1=x[-1,0], final_C2=x[-1,1], initial_to_final=np.linalg.norm(x[-1]-x[0]),
            prior_to_reclosure=np.linalg.norm(x[b-1]-x[r]), prior_to_terminal=np.linalg.norm(x[b-1]-x[end]),
            active_at_reclosure=int(g[r]["direct_active"]), frames_to_terminal=end-r,
            change_before=float(g[r-1]["global_diff"]), change_at_return=float(g[r]["global_diff"]),
            change_after=float(g[r+1]["global_diff"]),
            frames_after_confirmation=end-r-2, t425_floor=floor, t425_last_right=f[right[-1]],
            t425_gap_to_terminal=end-right[-1], t425_kept=len(right), t425_possible=end,
            t425_kept_from_opening=int((right>=b).sum()), kept_open=int(b in right),
            kept_move=int(m in right), kept_return=int(r in right), kept_terminal=int(end in right),
            event_count=len(wide), alerted_75=sum(t>0 for t in wide), alerted_4_to_14=narrow))
    archive = table(426, "NULL_DISTRIBUTIONS")
    np.testing.assert_array_equal(all_leads, col(table(424, "HOLDOUT_WARNING_LEADS"), "lead_frames"))
    np.testing.assert_array_equal(nulls, np.stack([col(archive, k, int) for k in list(archive[0])[1:]], axis=1))
    print("Loop counts", dict(zip(widths, counts.tolist())), "null means", nulls.mean(axis=0))
    print("Alerts in 1-75, median first lead, alerts in 4-14", sum(t>0 for t in all_leads),
          np.median(all_leads), n_narrow)
    masks = {v:frame_check(v, frames, checks[v], save) for v, frames in needed.items()}
    print("Source transitions checked", sum(map(len, checks.values())))
    print("Reclosure changes below 0.2 greyscale levels", sum(v["change_at_return"] < .2 for v in result))
    for row in result:
        mask = masks[row["video"]]
        k = row["opening"]
        previous = mask[k-1]
        row.update(initial_width_gap=width_gap(mask[row["initial"]]),
                   preceding_overlap=overlap(mask[k-2], previous),
                   opening_overlap=overlap(previous, mask[k]),
                   movement_overlap=overlap(previous, mask[row["movement"]]),
                   prior_width_gap=width_gap(previous), reclosure_width_gap=width_gap(mask[row["reclosure"]]),
                   terminal_width_gap=width_gap(mask[row["terminal"]]), final_width_gap=width_gap(mask[row["final"]]))
    print("Red width sign switches by stage", [int(sum(v["prior_width_gap"]*v[k+"_width_gap"] < 0
          for v in result)) for k in ("reclosure", "terminal", "final")])
    print("Fresh C1 at ceiling", sum(v["fresh_C1"] == 2 for v in result))
    print("First-to-last orientation reversals", sum(v["initial_width_gap"]*v["final_width_gap"] < 0 for v in result))
    print("Kept at or after opening in", sum(v["t425_kept_from_opening"]>0 for v in result), "runs")
    for k in ("t425_possible", "t425_kept", "t425_kept_from_opening", "kept_open", "kept_move",
              "kept_return", "kept_terminal", "active_at_reclosure"):
        print(k, int(col(result,k).sum()))
    for k in ("previous_C1","previous_C2","fresh_C1","fresh_C2","opening_C1","opening_C2","previous_midpoint",
              "opening_midpoint","distance_to_equality","prior_to_reclosure","prior_to_terminal","initial_to_final",
              "frames_to_terminal","frames_after_confirmation","preceding_overlap","opening_overlap","movement_overlap"):
        describe(result,k)
    desc = [v for v in result if v["t425_gap_to_terminal"]]
    describe(desc, "t425_gap_to_terminal")
    if save:
        with (OUT/"runs.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(result[0]))
            writer.writeheader()
            writer.writerows(result)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--save", action="store_true", help="write only the Terra register and frame extracts")
    ap.add_argument("--all-frames", action="store_true", help="recheck all saved Toyoura transitions against the MP4 files")
    args = ap.parse_args()
    audit(args.save, args.all_frames)
