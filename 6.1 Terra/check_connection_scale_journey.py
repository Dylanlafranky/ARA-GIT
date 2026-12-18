"""Read-only arithmetic checks for ARA_JOURNEY_TO_CONNECTION_AND_SCALE.md.

Run with Python 3.10+ from any directory. Only the standard library is needed.
These checks use saved rows, a local solar series and worked algebraic examples.
They do not train models, run simulators, refresh data or write any files.
"""
import argparse
import ast
from collections import Counter, defaultdict
from csv import DictReader
from itertools import chain
import json
import math
from pathlib import Path
from statistics import fmean, median, pstdev

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
EM = ANALYSIS / "electromagnetism"
GR = ANALYSIS / "gravity"
DI = ANALYSIS / "irrationality_di_ara"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from DictReader(stream)


def check(actual, expected, tol=1e-8):
    if not math.isclose(actual, expected, rel_tol=0, abs_tol=tol):
        raise ValueError(f"Expected {expected} within {tol}, found {actual}")


def dot(a, b):
    return math.fsum(u * v for u, v in zip(a, b, strict=True))


def norm(a):
    return math.sqrt(dot(a, a))


def early_papers():
    """Recompute catalogue summaries from literals and saved coordinates only."""
    archive = ROOT / "archive/numbered_tests"

    def literal(filename, name):
        # The original scripts also run analyses at import time. Read only data.
        tree = ast.parse((archive / filename).read_text(encoding="utf-8-sig"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == name for t in node.targets
            ):
                return ast.literal_eval(node.value)
        raise ValueError(f"No literal assignment to {name} in {filename}")

    def describe(values, lower, upper, expected):
        # Script 19 uses left-closed log bins and full five-decade windows.
        counts = Counter(math.floor(v) for v in values if lower <= v < upper)
        windows = {k: sum(counts[i] for i in range(k-2, k+3))
                   for k in range(lower+2, upper-2)}
        peaks = [k for k, n in windows.items() if n == max(windows.values())]
        filled, empty = len(counts), upper - lower - len(counts)
        result = (sum(counts.values()), filled, empty, max(windows.values()), peaks)
        if result != expected:
            raise ValueError(f"Catalogue [{lower},{upper}): {result} != {expected}")
        print(f"Ladder        [{lower},{upper}) n={result[0]}, {filled}/{empty}="
              f"{filled/empty:.6f}, best five bins {result[3]} at {peaks}")

    points = literal("19_ladder_density_ARA.py", "all_points")
    values = [v for _, v in points]
    check(len(values), 37)
    low, high = math.floor(min(values)), math.ceil(max(values))
    describe(values, low, high, (37, 26, 97, 10, [0, 1]))
    print(f"Ladder        largest possible ratio with 37 rows in 123 bins "
          f"{len(values)/(high-low-len(values)):.6f}")

    atlas = json.loads((ROOT / "Mapping/ara_mapping_atlas_data.json").read_text(encoding="utf-8-sig"))
    nodes = [n for n in atlas["nodes"] if (n.get("action_pi") or 0) > 0]
    check(len(nodes), 135)
    check(len({n["system"] for n in nodes}), 31)
    for n in nodes:
        check(math.log10(n["action_pi"]), math.log10(n["period_seconds"]*n["energy_j"]/math.pi))
    logs = [math.log10(n["action_pi"]) for n in nodes]
    lo, hi = math.floor(min(logs)), math.ceil(max(logs))
    describe(logs, low, high, (131, 55, 68, 29, [-2]))
    describe(logs, lo, high, (135, 56, 68, 29, [-2]))
    describe(logs, lo, hi, (135, 56, 33, 29, [-2]))

    script = "20_complexity_scale_ARA.py"
    systems, regions = literal(script, "systems"), literal(script, "regions")
    check(len(systems), 24)
    modes = [[m for _, x, m, _ in systems if a <= x < b] for _, a, b in regions]
    totals = [sum(group) for group in modes]
    widths = [b-a for _, a, b in regions]
    above = sum(w for w, n in zip(widths, totals, strict=True) if n > fmean(totals))
    peak = totals.index(max(totals))
    check(above, 30)
    check(sum(widths)-above, 105)
    check(sum(totals[:peak+1]), 45)
    check(sum(totals[peak+1:]), 21)
    check(fmean(modes[peak]), 31/11)
    check(max(map(fmean, modes)), 11/2)
    print(f"Complexity    modes {totals}, width ratio {above/(sum(widths)-above):.6f}, "
          f"mode ratio {sum(totals[:peak+1])/sum(totals[peak+1:]):.6f}")

    # Check the saved direction by projecting the centred points onto it.
    curve = json.loads((archive / "38_curve_data.json").read_text(encoding="utf-8-sig"))
    pts, fit = curve["points"], curve["fit_params"]
    check(len(pts), 136)
    coords = [(p["logT"], p["logARA"], p["logAction"]) for p in pts]
    centre = list(map(fmean, zip(*coords)))
    offsets = [[a-b for a, b in zip(row, centre, strict=True)] for row in coords]
    direction = fit["pc1_direction"]
    check(norm(direction), 1)
    share = sum(dot(row, direction)**2 for row in offsets) / sum(dot(row, row) for row in offsets)
    check(share, fit["pc1_variance_ratio"])
    bulk = [(t, a) for t, a, _ in coords if -2 < a < 2]
    check(len(bulk), 124)
    t0, a0 = map(fmean, zip(*bulk))
    slope = sum((t-t0)*(a-a0) for t, a in bulk) / sum((t-t0)**2 for t, _ in bulk)
    check(slope, fit["ara_slope"])
    print(f"3D map        saved direction captures {100*share:.4f}%, "
          f"log ARA slope {slope:.8f} over {len(bulk)} rows")


def rung_position():
    source = ROOT / "TheFormula" / "05 - Gear & Universal Cascade (20-05-26)"
    data = (source / "ara_rung_coordinate_proper_data.js").read_text(encoding="utf-8-sig")
    obj = json.loads(data.partition("=")[2].strip().removesuffix(";"))
    for name, h, better in (("enso", 12, 0), ("solar", 60, 3)):
        score = obj[name]["scores"]
        baseline, local = score["2-sub + 2-k"], score["2-sub + coord"]
        check(len(baseline), 5)
        if baseline.keys() != local.keys():
            raise ValueError("Mismatched May horizons")
        count = sum(local[j]["mae"] < baseline[j]["mae"] for j in baseline)
        check(count, better)
        left, right = baseline[str(h)]["mae"], local[str(h)]["mae"]
        print(f"May rungs     {name} {h} months MAE {left:.7f} to {right:.7f}, "
              f"lower with position at {count}/{len(baseline)} horizons")


def solar():
    """Recover the 31 May statistic from the local monthly data without NumPy."""
    import cmath
    import hashlib

    source = ROOT / "TheFormula" / "Claude4.8" / "SN_m_tot.csv"

    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    print("Solar SHA256 ", digest)
    y = [float(line.split(";")[3]) for line in raw.decode("utf-8-sig").splitlines()]
    n = len(y)
    if n != 3328 or min(y) < 0:
        raise ValueError("Expected the 3,328 observed months ending April 2026")
    t = [i - (n - 1) / 2 for i in range(n)]
    slope = dot(t, y) / dot(t, t)
    avg = fmean(y)
    x = [v - avg - slope * j for v, j in zip(y, t)]
    windowed = [v * (1 - math.cos(math.tau * i / (n - 1))) / 2 for i, v in enumerate(x)]

    def power(k):
        # Same Hann window and discrete frequencies as recycle_v2.py.
        step = -1j * math.tau * k / n
        return abs(sum(v * cmath.exp(step * j) for j, v in enumerate(windowed))) ** 2

    peak = max((k for k in range(1, n // 2 + 1) if 6 < n / k < n / 4), key=power)
    period = n / peak

    def acf(lag):
        a, b = x[:-lag], x[lag:]
        ma, mb = fmean(a), fmean(b)
        u, v = [z - ma for z in a], [z - mb for z in b]
        return abs(dot(u, v)) / (norm(u) * norm(v))

    f1, f2 = acf(round(period)), acf(round(2 * period))
    loss = 1 - min(f2 / f1, 1.0) if f1 > 0.05 else 1.0
    check(period, 133.12)
    check(f1, 0.55720213)
    check(f2, 0.34898842)
    check(loss, 0.37367715)
    print(f"Solar         {n} months, P={period:.6f}, lags {round(period)}, {round(2 * period)}, "
          f"|ACF| {f1:.8f}, {f2:.8f}, loss {loss:.8f}, retained {1-loss:.8f}")


def handover():
    """The two readings in the July quantum crosswalk. This checks its equations."""
    base = ANALYSIS / "quantum"
    path = list(rows(base / "LANDAU_ZENER_ARA_PATH.csv"))
    outcomes = list(rows(base / "LANDAU_ZENER_ARA_OUTCOMES.csv"))
    check(len(path), 11)
    check(len(outcomes), 9)
    by_gamma = {}
    for row in outcomes:
        gamma = float(row["gamma_g2_over_hbar_v"])
        x = float(row["ara_handover_outcome"])
        check(x, -2 * math.expm1(-math.tau * gamma))
        by_gamma[gamma] = x

    # The July example has coupling g=1/2, sweep v=1, hbar=1.
    # Doubling g and v together is an algebraic control added for this reading.
    for g, v in ((0.5, 1.0), (1.0, 2.0)):
        for row in path:
            time = float(row["time"])
            gap = math.hypot(v * time, 2 * g)
            x = 1 + v * time / gap
            check(x, float(row["ara_structural_path"]))
            check(v * (2 * g) ** 2 / gap**3, float(row["ara_dx_dt"]))
            check(x * (2 - x), (2 * g / gap) ** 2)
        mid = next(entry for entry in path if float(entry["time"]) == 0)
        m = float(mid["ara_dx_dt"])
        outcome = by_gamma[g * g / v]
        inferred = -math.log1p(-outcome / 2) / math.tau
        check(2 * m * inferred, g)
        check(4 * m**2 * inferred, v)
        print(f"July handover g={g:.1f} v={v:.1f} same {len(path)} path samples, "
              f"ridge slope {m:.3f}, final probability {outcome/2:.8f}")


def stones():
    """Read the original tabulated inputs as literals, without executing the scripts."""
    import ast
    base = ANALYSIS / "vertical_rocks"

    def table(file, key):
        tree = ast.parse((base / file).read_text(encoding="utf-8-sig"))
        return next(ast.literal_eval(node.value) for node in tree.body
                    if isinstance(node, ast.Assign) and any(
                        isinstance(t, ast.Name) and t.id == key for t in node.targets))

    def ranks(values):
        # Mean rank for ties, centred on zero.
        return [(sum(x < v for x in values) - sum(x > v for x in values)) / 2
                for v in values]

    def rho(a, b):
        u, v = ranks(a), ranks(b)
        return dot(u, v) / (norm(u) * norm(v))

    rock = table("scurve_rungjump_test.py", "B")
    shapes = [((a*b*c)**(1/3), c/a) for _, (a, b, c), _ in rock]
    for low in (True, False):
        r, q = zip(*((r, q) for r, q in shapes if (r < 166) == low))
        check(rho(r, q), -0.032967 if low else 0.782143, 1e-6)
        print(f"July shapes   below 166 km={low}, n={len(q)}, rank correlation {rho(r,q):.6f}")

    body = table("jump2_rotation_test.py", "BODY")
    f = [(a-c)/a for _, a, c, _, _ in body]
    spin = [(math.tau / (p * 3600))**2 * (a * 1000)**3 / (6.674e-11 * mass)
            for _, a, c, p, mass in body]
    corr = [rho(f, z) for z in (spin, [b[1] for b in body], [b[4] for b in body])]
    for r, target in zip(corr, (0.963224, 0.147111, 0.140105)):
        check(r, target, 1e-6)
    print("July rotation", len(body), "bodies, flattening against spin, size and mass",
          [round(x, 6) for x in corr])


def fault_windows():
    """Rebuild T364 and T365 from the 15 stress windows and supplied scales."""
    from itertools import accumulate

    base = ANALYSIS / "irrationality_path_calibration"
    title364 = "T364_FAULT_TENSION_CHILD_QUADRANT_HANDOVER"
    title365 = "T365_FAULT_TENSION_SCALE_LADDER_FORECAST"

    def key(row):
        return row["medium"], int(row["event"])

    def events(title):
        return {key(r): r for r in rows(base / (title + "_REPLICATION_EVENTS.csv"))}

    result364, result365 = events(title364), events(title365)
    records = defaultdict(list)
    for row in rows(base / "T363_SOURCE_ACOSTA_STRESS_EVENTS_15.csv"):
        records[key(row)].append((int(row["relative_row"]), float(row["stress_mpa"])))
    check(len(records), 15)
    scales = {r["medium"]: r for r in rows(base / "T363_SOURCE_ACOSTA_STRESS_MEDIUM_SCALES.csv")}
    ladder = {(r["medium"], int(r["rung"])): r
              for r in rows(base / "T365_SOURCE_ACOSTA_TENSION_SCALE_LADDER.csv")}

    def trailing(values, width):
        sums = list(accumulate(values, initial=0.0))
        return [sums[i] - sums[max(0, i - width)] for i in range(1, len(sums))]

    def child(stress, scale, width, span):
        lo = float(scale["smoothed_stress_q05_mpa"])
        hi = float(scale["smoothed_stress_q95_mpa"])
        sm = [s / min(i, width) for i, s in enumerate(trailing(stress, width), 1)]
        delta = [0.0] + [b - a for a, b in zip(sm, sm[1:])]
        gain = trailing((max(d, 0) for d in delta), span)
        loss = trailing((max(-d, 0) for d in delta), span)
        h, gap = [], []
        for value, a, b in zip(sm, gain, loss):
            xs = min(2, max(0, 2 * (value - lo) / (hi - lo)))
            xf = 2 * b / (a + b) if a + b > 1e-15 else 1.0
            gap.append(abs(xs - xf))
            # Twice the excess over 1 is the local coordinate. The factor cancels.
            s, f = xs - 1, xf - 1
            h.append(2 * f / (s + f) if min(s, f) >= 0 and s + f > 5e-16 else math.nan)
        return h, gap

    def nearest(h, mark, t):
        options = [t[i] for i in range(1, len(t))
                   if abs(t[i]) <= 128 and h[i - 1] < mark <= h[i]]
        return min(options, key=abs, default=None)

    crossings, hits, ordered, early, at_cross = [], [], 0, 0, []
    for pair, raw in sorted(records.items()):
        medium, _ = pair
        t, stress = zip(*sorted(raw))
        h, _ = child(stress, scales[medium], 31, 101)
        turn = nearest(h, 1, t)
        if turn is None:
            raise ValueError(("No T364 crossing", pair))
        check(turn, int(result364[pair]["child_cross_relative_row"]))
        crossings.append(turn)
        at_cross.append(float(result364[pair]["child_x_S_at_cross"]))
        layers = []
        for rung in (-2, -1, 0, 1, 2):
            scale = ladder[medium, rung]
            layers.append(child(stress, scale, int(scale["smooth_width"]),
                                int(scale["transfer_width"])))
        columns = ("grandchild_half", "child_half", "current_full", "parent_full",
                   "grandparent_full")
        timing = [nearest(layer[0], mark, t)
                  for layer, mark in zip(layers, (0.5, 0.5, 1, 1, 1))]
        for col, when in zip(columns, timing):
            ref = result365[pair][col + "_relative_row"]
            if when != (int(float(ref)) if ref else None):
                raise ValueError((pair, col, ref, when))
        a, b, c = timing[:3]
        early += int(None not in (a, c) and a <= c)
        ordered += int(None not in (a, b, c) and a <= b <= c)
        (hgc, gc_gap), (hc, c_gap), (h0, _) = layers[:3]
        alarms = [i for i in range(5, len(t))
                  if hgc[i] >= 0.5 and hc[i - 1] < 0.5 <= hc[i]
                  and (math.isnan(h0[i]) or h0[i] < 1)
                  and gc_gap[i] < gc_gap[i - 3]
                  and c_gap[i] < c_gap[i - 5]]
        starts = [t[i] for j, i in enumerate(alarms) if j == 0 or i - alarms[j - 1] > 101]
        hit = any(-101 <= s <= 0 for s in starts)
        if hit != (result365[pair]["forecast_contains_drop"] == "True"):
            raise ValueError((pair, starts))
        if hit:
            hits.append(pair)
    check(sum(abs(j) <= 16 for j in crossings), 15)
    check(ordered, 2)
    check(early, 5)
    check(len(hits), 3)
    print(f"T364          15 windows, nearest crossing range {min(crossings)} to "
          f"{max(crossings)} rows, median {median(crossings)}. "
          f"xS at crossing {min(at_cross):.5f} to {max(at_cross):.5f}")
    print(f"T365          {early}/15 grandchild no later than current, "
          f"{ordered}/15 in order, alarms covering drop {hits}")


def two_flashes():
    """Geometric examples added for this review. Time in s and c=1 light-second/s."""
    distance = 2.0
    for delay in (0.0, 1.5, -1.5):
        d = delay / distance
        first = (distance + delay) / 2
        ridge = (math.sqrt(2*distance**2 - delay**2) + delay) / 2
        x0 = 2 * first / distance
        for t in (first, ridge, ridge + 0.7):
            a, b = t, t - delay
            z = (distance**2 + a*a - b*b) / (2 * distance)
            radius2 = a*a - z*z
            u = (a + b) / distance
            check(2 * z / distance, 1 + u*d)
            check(4 * radius2 / distance**2, (u*u - 1) * x0 * (2 - x0))
            # Dot product of unit rays via their projections along and across AB.
            shared = 1 + (z*(z-distance) + radius2) / (a*b)
            check(shared, 2 * (u*u - 1) / (u*u - d*d))
            if t == first:
                check(shared, 0)
            elif t == ridge:
                check(shared, 1)
        inferred = 2 * (ridge - first) / (math.sqrt(2 - (x0-1)**2) - 1)
        check(inferred, distance)
        print(f"Two flashes   delay {delay:+.1f} s  first x={x0:.2f}  "
              f"interval {ridge-first:.6f} s  recovered D={inferred:.3f} light-seconds")


def wave_and_state():
    # Two columns of a real Gram matrix. Examples illustrate the algebra only.
    for a, b in [((1, 0), (1, 0)), ((1, 0), (-1, 0)), ((1, 0), (0, 1)),
                 ((1, 0), (2, 0)), ((3, -4), (-1, 2)), ((0, 0), (3, 1))]:
        p = [(u + v) / 2 for u, v in zip(a, b)]
        c = [(u - v) / 2 for u, v in zip(a, b)]
        total = dot(a, a) + dot(b, b)
        s1 = 2 * dot(a, b) / total
        s3 = (dot(b, b) - dot(a, a)) / total
        check(2 * dot(p, p) / (dot(p, p) + dot(c, c)), 1 + s1)
        check(-4 * dot(p, c) / total, s3)
        det = dot(a, a) * dot(b, b) - dot(a, b) ** 2
        check(1 - s1**2 - s3**2, 4 * det / total**2)
    print("T5 and MX9    Six worked pairs agree with the Gram identities.")


def mx5():
    # Same active mask and angle floor as MX4. 'Vector correlation' is cosine.
    data = [r for r in rows(EM / "MX5_CHILD_ARA_TEARA_GRID_CELLS.csv")
            if r["active_interior"] == "1"]
    check(len(data), 9266)

    def vectors(stem):
        return [tuple(float(r[f"{stem}_{i}"]) for i in "xyz") for r in data]

    targets = vectors("child_total")
    y = list(chain.from_iterable(targets))
    for field, expected in [("flat_total", (0.47706, 0.8878, 61.68)),
                            ("first_moment_total", (0.60451, 0.8019, 48.47))]:
        estimates = vectors(field)
        x = list(chain.from_iterable(estimates))
        similarity = dot(x, y) / (norm(x) * norm(y))
        nrmse = math.sqrt(fmean((i-j)**2 for i, j in zip(x, y))) / pstdev(y)
        floor = max(map(norm, targets + estimates)) * 1e-12
        cosines = [dot(a, b) / (norm(a) * norm(b)) for a, b in zip(targets, estimates)
                   if min(norm(a), norm(b)) > floor]
        angle = median(math.degrees(math.acos(max(-1., min(1., t)))) for t in cosines)
        for value, reference, tol in zip((similarity, nrmse, angle), expected,
                                         (5e-6, 5e-5, .005)):
            check(value, reference, tol)
        print(f"MX5 {field:19} cosine {similarity:.6f}  NRMSE {nrmse:.6f}"
              f"  median angle {angle:.4f} deg")
    balance = median(float(r["x_species_ion"]) for r in data)
    coherence = median(float(r["te_species_pair"]) for r in data)
    check(balance, 1.000231, 5e-7)
    check(coherence, .071836, 5e-7)
    print(f"MX5 {len(data)} cells   medians of ion share and coherence {balance:.6f}, {coherence:.6f}")


def mx10():
    obj = json.loads((EM / "MX10_CROSS_RUNG_STATE_CONTRACTION_RESULTS_v2.json")
                     .read_text(encoding="utf-8-sig"))
    for split, n in (("heldout_warp", 120), ("external_picongpu", 837)):
        data = obj["scored_predictions"][split]
        check(len(data), n)
        for method in ("common", "flat", "pair_specific"):
            mae = fmean(abs(math.log(r["prediction"][method] / r["D"])) for r in data)
            check(mae, obj["metrics"][split]["all_scored_rungs"][method]["mean_absolute_log_error"])
            print(f"MX10 {split:18} {method:13} mean absolute log error {mae:.6f}")

def composition():
    path = ANALYSIS / "physics_ladder/ARA_CHILD_PARENT_COMPOSITION_BOUNDED_SAMPLE.csv"
    errors = defaultdict(list)
    for r in rows(path):
        i = abs(float(r["flux_interface"]))
        t1, t2 = (float(r[f"child_{j}_total"]) for j in (1, 2))
        x1, x2 = (float(r[f"child_{j}_ara"]) for j in (1, 2))
        t = t1 + t2 - 2*i
        left, right = float(r["flux_left"]), float(r["flux_right"])
        outward = max(-left, 0) + max(right, 0)
        if t <= 0 or abs(left)+abs(right) == 0:
            continue
        direct = 2*outward / (abs(left) + abs(right))
        from_children = (x1*t1 + x2*t2 - 2*i) / t
        check(direct, from_children, 1e-11)
        errors[r["model"]].append(abs(direct - from_children))
    check(len(errors), 3)
    for name, err in errors.items():
        print(f"Composition {name:36} {len(err)} sampled rows, maximum error {max(err):.2e}")


def tracking():
    path = ANALYSIS / "physics_ladder/O2A3_STATE_SPACE_COMPARATOR_TRIALS.csv"
    a, b = "ara_fixed_lineage", "causal_state_space"
    matched = defaultdict(dict)
    for r in rows(path):
        if r["model"] == "Open two-level probability" and float(r["snr_db"]) == 12:
            if r["method"] in (a, b):
                matched[r["replicate"]][r["method"]] = r
    check(len(matched), 32)
    for field, expected in (("correlation", 32), ("nrmse", 32), ("integrated_error", 0)):
        pairs = [(float(r[a][field]), float(r[b][field])) for r in matched.values()]
        wins = sum(x > y if field == "correlation" else x < y for x, y in pairs)
        check(wins, expected)
        print(f"O2-A3 {field:16} medians {median(x for x, _ in pairs):.5f}"
              f" vs {median(y for _, y in pairs):.5f}, ARA better in {wins}/32")


def virial():
    data = list(rows(ANALYSIS / "virial/EARTH_ORBIT_VIRIAL_ARA.csv"))
    c, r, instant = 0., 0., []
    # The final row closes the display by copying the first instantaneous point.
    check(len(data), 181)
    check(float(data[-1]["phase_fraction"]), 1.)
    check(float(data[-1]["radius_au"]), float(data[0]["radius_au"]))
    for row in data[:-1]:
        binding = 1 / float(row["radius_au"])
        traversal = 2 * binding - 1
        c += binding
        r += traversal
        instant.append(2 * traversal / (binding + traversal))
        check(instant[-1], float(row["instantaneous_ara"]))
        check(2*r / (r+c), float(row["cumulative_channel_ara"]))
    check(2*r / (r+c), 1.)
    print(f"Virial {len(instant)} phases  {min(instant):.8f} to {max(instant):.8f}"
          f"  ratio of totals {2*r/(r+c):.9f}  mean of ratios {fmean(instant):.9f}")

def quantum():
    path = ANALYSIS / "quantum/Q26_ARA9_LARGER_WAVE_TRAJECTORIES.csv"
    data = [r for r in rows(path) if r["model"] == "ara" and r["partition"] == "primary"]
    check(len(data), 28)
    trough = sum(float(r["final_ara_x"]) <= .5 for r in data)
    flips = sum(r["stable_orientation_flip"] == "True" for r in data)
    check(trough, 25)
    check(flips, 1)
    print(f"Q26           final trough {trough}/28, stable orientation reversal {flips}/28")


def crossing(data, p, d):
    # First crossing from prompt-dominant to delayed-dominant.
    diff = [float(r[p]) - float(r[d]) for r in data]
    i = next(i for i in range(len(diff)-1) if diff[i] >= 0 > diff[i+1])
    f = diff[i] / (diff[i] - diff[i+1])
    t = (1-f)*float(data[i]["time_us"]) + f*float(data[i+1]["time_us"])
    return i, f, t


def muons():
    path = ANALYSIS / "muon"
    # The archived display series retains every fifth sample and the native cumulative sum.
    data = list(rows(path / "T372_CHILD_HALF_HANDOVER_NATIVE_SERIES.csv"))
    i, f, t = crossing(data, "prompt_rate", "delayed_rate")
    x = (1-f)*float(data[i]["cumulative_ara"]) + f*float(data[i+1]["cumulative_ara"])
    check(t, .63608, .0001)
    check(x, .4374, .0001)
    print(f"T372          sampled reconstruction {t:.6f} us, x={x:.6f}")

    ladder = list(rows(path / "T375_LIQUID_ARGON_ENERGY_PLACEMENT_LADDER.csv"))
    xs = [float(r["handover_x"]) for r in ladder]
    offsets = [abs(x-1.25) for x in xs]
    for expected, r, delta in zip([1, 2, 3, 5, 12], ladder, offsets, strict=True):
        check(int(r["energy_groups"]), expected)
        check(delta, float(r["distance_to_1_25"]))
    check(sum(a > b for a, b in zip(offsets, offsets[1:])), 4)
    print("T375          distance to 1.25 by energy resolution",
          " ".join(f"{d:.6f}" for d in offsets))
    print(f"T375          span of last three estimates {max(xs[-3:])-min(xs[-3:]):.6f}")

    data = list(rows(path / "T378_coherent_2017_holdout/T378_timing_components.csv"))
    p, d = "prompt_neutrino_fit", "delayed_neutrino_fit"
    i, f, t = crossing(data, p, d)
    # Integrate the linear interpolant exactly, constant on the two end half bins.
    times = [float(r["time_us"]) for r in data]
    total = [float(r[p]) + float(r[d]) for r in data]
    areas = [(b-a)*(x+y)/2 for a, b, x, y in zip(times, times[1:], total, total[1:])]
    left = total[0]*times[0]
    end = left + sum(areas) + (6-times[-1])*total[-1]
    part = (t-times[i]) * (total[i] + f*(total[i+1]-total[i])/2)
    x = 2*(left + sum(areas[:i]) + part) / end
    background = sum(float(r["steady_fit"]) for r in data) / sum(float(r["beam_on_C"]) for r in data)
    check(t, 1.039419, .000001)
    check(x, .749497, .000001)
    print(f"T378          {t:.6f} us, x={x:.6f}, steady background fraction {background:.4f}")

def weir():
    prefix = "T344_BAW_WEIR_IRRATIONALITY_DI_ARA_"
    for tag, count, targets in (("", 5365, (.04872, .05941, .03725, .00527)),
                                ("NUMERICAL_REPLICATION_", 5400, (-.11876, .01488, .02406, .02422))):
        data = list(rows(ANALYSIS / "hydraulics" / (prefix + tag + "TRACK_SCORES.csv")))
        check(len(data), count)
        baseline = ("radial_child", "turn_child", "broken_parent", "additive_children")
        gains = [fmean(float(r["loss_" + k]) - float(r["loss_intact_parent"]) for r in data)
                 for k in baseline]
        for delta, target in zip(gains, targets):
            check(delta, target, .000005)
        print(f"T344 {count} tracks  mean gains over radial, turn, broken and additive",
              " ".join(f"{v:+.6f}" for v in gains))


def engine():
    events = [r for r in rows(DI / "T472_directional_rab_parent_ridge_health/results/T472_CROSSINGS.csv")
              if r["split"] == "holdout"]
    check(len(events), 575)
    check(len({r["event_id"] for r in events}), 70)
    print("T472          575 crossings in 70 holdout events")
    # Each group shares a target, a time horizon and a data split.
    for filename, field in (
        (DI / "T473_time_connection_parent_remainder/results/T473B_SELECTED_SCALE_PREDICTIONS.csv",
         "future_parent_displacement"),
        (DI / "T474_octave_legacy_availability/results/T474_HOLDOUT_PREDICTIONS.csv",
         "future_parent_coherence"),
        (DI / "T474_octave_legacy_availability/results/T474_STRUCTURAL_HOLDOUT_PREDICTIONS.csv",
         "future_parent_coherence"),
    ):
        errors, trajectories = defaultdict(list), defaultdict(set)
        for r in rows(filename):
            if "gain" in r and (r["scale"] != "4x" or r["subset"] != "stable-command"):
                continue
            model = r["model"] if "gain" not in r else "gain " + r["gain"]
            errors[model].append((float(r["prediction"]) - float(r[field]))**2)
            trajectories[model].add(r["trajectory"])
        refs = {
            "T473B": {"time_history": .493831, "joint_remainder": .572104},
            "T474": {"availability_gated": .515651, "time_history": .493134, "schedule_parent": .353955},
            "structural": {"gain 0.5": .547185, "gain 1.0": .546248},
        }
        key = "structural" if "STRUCTURAL" in filename.name else filename.name.split("_")[0]
        for name, target in refs[key].items():
            check(math.sqrt(fmean(errors[name])), target, 5.1e-7)
        for model, err in errors.items():
            rmse = math.sqrt(fmean(err))
            check(len(err), 271 if "gain " in model else 1528)
            print(f"{filename.name.split('_')[0]:5} {model:22} "
                  f"{len(err)} rows, {len(trajectories[model])} trajectories, RMSE {rmse:.6f}")


def spring():
    path = ANALYSIS / "coupled_springs/T488_rung_participation/opposite_results"
    targets = {r["case"]: r for r in rows(path / "targets.csv")
               if r["series"] == "new" and r["mesh"] == "96"}
    check(len(targets), 35)
    errors = defaultdict(dict)
    for pred in rows(path / "predictions.csv"):
        key = pred["case"]
        if key not in targets or float(pred["rounding_um"]) != 0:
            continue
        ref = targets[key]
        for record in (pred, ref):
            for i in range(1, 5):
                half = float(record[f"half{1 if i <= 2 else 2}"])
                check(half * float(record[f"local{i}"]), float(record[f"q{i}"]))
        errors[pred["method"]][key] = 100 * fmean(
            abs(float(pred[q]) - float(ref[q])) for q in ("q1", "q2", "q3", "q4"))
    for method, scores in errors.items():
        check(len(scores), 35)
        matched = [v for k, v in scores.items() if targets[k]["group"] == "matched"]
        check(len(matched), 20)
        print(f"T488B {method:12} MAE in percentage points, 35 new {fmean(scores.values()):.5f}"
              f"  20 matched {fmean(matched):.5f}")
    check(fmean(errors["opposite"].values()), .075, .0005)
    check(sum(errors["opposite"][k] < errors["common"][k]
              for k in targets if targets[k]["group"] != "end"), 30)


def breath():
    data = list(rows(ANALYSIS / "breath/T492_curve_and_handover/fixed_by_person.csv"))
    check(len({r["record"] for r in data}), 20)
    for column, n in (("n_all_flat", 1095), ("n_all_other", 2753)):
        check(sum(int(r[column]) for r in data), n)
    for t in ("0.3", "0.6", "0.9", "1.5", "2", "3"):
        flat = [float(r["all_flat_" + t]) for r in data]
        other = [float(r["all_other_" + t]) for r in data]
        gains = [100 * (x-y) for x, y in zip(flat, other)]
        print(f"T492D {t:3}s  {100*fmean(flat):.3f}% vs {100*fmean(other):.3f}%"
              f"  difference {fmean(gains):+.3f} points (flat minus other),"
              f"  positive for {sum(g > 0 for g in gains)}/20")
    check(fmean(gains), 23.5, .05)


def flybys():
    path = GR / "T494_scale_between_turns"
    refs = {r["mission"]: float(r["reference_km"]) for r in rows(path / "comparison.csv")
            if r["spacing_s"] == "10"}
    seen = set()
    for r in rows(path / "estimates.csv"):
        if r["spacing_s"] != "10":
            continue
        mission = r["mission"]
        seen.add(mission)
        length = -float(r["projected_km"]) / float(r["projection"])
        check(length, float(r["estimated_km"]))
        err = 100 * (length / refs[mission] - 1)
        check(err, 0, .05)
        print(f"T494 {mission:15} {length:.3f} km  {err:+.5f}%")
    check(len(seen), 5)
    for days, count in (("3", 6), ("9", 25)):
        eligible = [r for r in rows(path / "annual.csv") if r["days"] == days]
        distances = [abs(float(r["final_km"]) - float(r["reference_km"]))
                     for r in eligible if r["status"] == "ok"]
        check(len(eligible), 25)
        check(len(distances), count)
        print(f"T494 lunar {days} days each side  {count}/25"
              f"  median absolute error when available {median(distances):.3f} km")

def dark_sector():
    path = ANALYSIS / "dark_sector/T487_nested_cuts/results"
    phi = (1 + math.sqrt(5)) / 2
    d = 1 / (1 + phi**2 + phi**-3.5)
    b, v = d / phi**3.5, d * phi**2
    x_d = 2*d/(d+b)
    z_a = (2*v/(b+d))**(1/3) - 1
    handovers = list(rows(path / "handovers.csv"))
    check(len(handovers), 15)
    # Paper 7 specified only the sign and balance. These are T487 coordinates.
    errors = []
    for r in handovers:
        q, x = float(r["q"]), float(r["x_P"])
        matter, vacuum = float(r["Omega_b"]) + float(r["Omega_d"]), float(r["Omega_v"])
        check(q, (.5*matter-vacuum)/(matter+vacuum), 1e-12)
        check(x, 4*vacuum/(matter+2*vacuum), 1e-12)
        check(q, 2*(1-x)/(4-x), 1e-12)
        errors.append(abs(x-(2-4*q)/(2-q)))
    check(max(errors), 0, 1e-12)
    print(f"T487          q to parent coordinate, {len(errors)} rows, max error {max(errors):.2g}")
    events = {r["event"]: r for r in handovers}
    check(z_a, float(events["acceleration"]["z"]))
    check(x_d, float(events["acceleration"]["x_D"]))
    check(1/phi, float(events["inverse_phi_pair"]["z"]))
    splits = list(rows(path / "same_parent.csv"))
    check(len(splits), 4)
    for s in splits:
        check(float(s["x_P"]), 4*v/(2*v+b+d))
        check(float(s["z_acc"]), z_a)
    print(f"T487          B={b:.6f} D={d:.6f} V={v:.6f}, acceleration z={z_a:.6f}"
          f"  inverse phi z={1/phi:.6f}")
    print("T487          same parent, child coordinates", [round(float(r["x_D"]), 5) for r in splits])


def gravity():
    path = GR / "connection_scale_G1_2026-12-17/results"
    june = [r for r in rows(path / "orbits.csv") if r["stencil"] == "5"]
    july = [r for r in rows(path / "turn.csv") if r["step_s"] == "10"]
    check(len(june), 13)
    check(len(july), 13)
    for body in ("Mercury", "Mars"):
        group = [r for r in june if r["body"] == body]
        errors = []
        for r in group:
            g0, g1, d, h, g2 = (float(r[k]) for k in ("g0", "g1", "d_km", "h_km", "g2"))
            scale = d/(math.sqrt(g0/g1)-1)
            check(scale, float(r["S_km"]))
            predicted = g0/(1+h/scale)**2
            check(predicted, float(r["sphere_prediction"]))
            errors.append(100*abs(predicted/g2-1))
        new = [r for r in july if r["body"] == body]
        for r in new:
            check(float(r["g0"])/float(r["C_s2"])/1000, float(r["S_km"]))
        print(f"G1 {body:10} June third-pull error {median(errors):.5f}%"
              f"  July median exponent {median(float(r['p']) for r in new):.6f}")
    path = GR / "earth_moon_sun_2026-12-17/results/turn_levels.csv"
    lows = {r["year"]: r for r in rows(path) if r["event"] == "annual_low"}
    check(len(lows), 96)
    dips = [k for k, v in lows.items() if float(v["reference"]) < 1.75]
    if sorted(dips) != ["1930", "1996"]:
        raise ValueError(f"Unexpected years below 1.75: {dips}")
    record = lows["1996"]
    lengths = float(record["sun_km"])/float(record["moon_km"])
    rates = float(record["sun_km_h"])/float(record["moon_km_h"])
    check(lengths, rates, 2e-7)
    print(f"Tidal turn    1996 distance ratio {lengths:.8f}, radial speed ratio {rates:.8f}")
    print("Tidal minima  under 1.75", [(k, round(float(lows[k]['reference']), 7)) for k in dips])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tracked-only", action="store_true",
        help="Use just the groups whose input files were tracked at ARA-GIT revision 404488a.",
    )
    args = parser.parse_args()
    local = {
        solar: "local monthly sunspot file",
        gravity: "G1 and the 1930-2025 tidal series",
        spring: "T488B wire predictions and targets",
        breath: "T492D person-level summaries",
        flybys: "T494 flyby and Moon estimates",
    }
    checks = (early_papers, rung_position, solar, stones, handover, wave_and_state, composition,
              tracking, virial, mx5, mx10, quantum, weir, fault_windows, muons,
              engine, dark_sector, gravity, spring, breath, flybys, two_flashes)
    completed = 0
    for task in checks:
        if args.tracked_only and task in local:
            print("Omitted local group:", local[task])
            continue
        try:
            task()
        except FileNotFoundError as error:
            hint = " Use --tracked-only for the 404488a subset." if task in local else ""
            parser.error(f"Missing input for {task.__name__}: {error.filename}.{hint}")
        completed += 1
    print(f"Completed {completed} check groups with {len(checks)-completed} omitted.")
    print("No original models refitted or simulations rerun.")


if __name__ == "__main__":
    main()
