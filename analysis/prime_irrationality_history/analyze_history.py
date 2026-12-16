#!/usr/bin/env python3
"""T477. Fixed prime child q; prime-event order; history x_P/x_R on 0–2.

Source: repository PN39_INDIVIDUAL_PRIME_CHILD_RASTER.json (opened July 2026).
No new data download or prime forecast. See FROZEN_PROTOCOL_T477.md.
Run --freeze once before measurement, then run with no arguments to reproduce.
Dependencies: numpy, pandas, Pillow (the latter two are T348 import dependencies).
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import platform
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / 'analysis/primes/PN39_INDIVIDUAL_PRIME_CHILD_RASTER.json'
INSTRUMENT = ROOT / 'analysis/irrationality_path_calibration/t348_known_referee_irrationality_path.py'
PROTOCOL = HERE / 'FROZEN_PROTOCOL_T477.md'
HORIZONS = (256, 512)
SEED = 47720260910
PERMUTATIONS = 99
NULL_FLOOR = 1e-10
BASELINE_COMMIT = '14baa9e1d18690a2c8c3386175616fcc33b9d290'


def fingerprint(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def freeze():
    target = HERE / 'freeze_manifest.json'
    if target.exists():
        raise RuntimeError('Freeze already exists; do not overwrite a registered execution.')
    files = [SOURCE, INSTRUMENT, PROTOCOL, Path(__file__)]
    dump(target, {'test': 'T477', 'frozen_utc': datetime.now(timezone.utc).isoformat(),
                  'baseline_commit': BASELINE_COMMIT, 'worktree': 'uncommitted task artifacts',
                  'files': {str(p.relative_to(ROOT)).replace('\\', '/'): fingerprint(p) for p in files},
                  'python': platform.python_version(), 'numpy': np.__version__})


def verify_freeze():
    record = json.loads((HERE / 'freeze_manifest.json').read_text(encoding='utf-8'))
    for name, expected in record['files'].items():
        if fingerprint(ROOT / name) != expected:
            raise RuntimeError(f'Frozen input changed: {name}')
    return record


def load_instrument():
    spec = importlib.util.spec_from_file_location('t348_frozen_instrument', INSTRUMENT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def primes_through(limit):
    sieve = np.ones(limit + 1, dtype=bool)
    sieve[:2] = False
    for q in range(2, math.isqrt(limit) + 1):
        if sieve[q]:
            sieve[q*q::q] = False
    return np.flatnonzero(sieve).astype(np.int64)


def select_gates(first_parent):
    available = primes_through(math.isqrt(int(first_parent)))
    targets = np.linspace(np.log(2), np.log(math.isqrt(int(first_parent))), 32)
    # Sorted available q means np.argmin selects smaller q on an exact tie.
    chosen = sorted({int(available[np.argmin(np.abs(np.log(available) - t))]) for t in targets})
    return chosen


def loss_details(inst, z):
    split = len(z) // 2
    tx, ty, vx, vy = z[:split-1], z[1:split], z[split:-1], z[split+1:]
    prediction = inst.knn_circle_predict(tx, ty, vx, inst.K_NEIGHBOURS)
    per_local = inst.circular_loss(vy, prediction)
    per_null = inst.circular_loss(vy, inst.circular_mean(ty))
    per_persist = inst.circular_loss(vy, vx)
    dist = np.abs(vx[:, None] - tx[None, :])
    dist = np.minimum(dist, 1-dist)
    return {'prediction': prediction, 'local': per_local, 'null': per_null,
            'persistence': per_persist, 'nearest_distance': dist.min(axis=1)}


def measure(inst, z):
    raw = inst.measure_path(z)
    details = loss_details(inst, z)
    persist = float(details['persistence'].mean())
    null = raw['null_loss']
    ratio = raw['local_loss'] / null if null > NULL_FLOOR else None
    return {**raw, 'persistence_loss': persist, 'local_ratio': ratio,
            'persistence_ratio': persist/null if null > NULL_FLOOR else None,
            'nearest_train_distance_median': float(np.median(details['nearest_distance'])),
            'nearest_train_distance_max': float(np.max(details['nearest_distance'])),
            'constant': bool(np.unique(z).size < 2),
            'null_floor': bool(null <= NULL_FLOOR)}


def calibrate(inst):
    checks, rows = [], []
    def check(name, ok, value=None):
        checks.append({'name': name, 'pass': bool(ok), 'value': value})
    for h in HORIZONS:
        for phase in (0.031, 0.177, 0.381, 0.719):
            for name, step in [('rational', 1/11), ('irrational', math.sqrt(2)-1)]:
                z = (phase + np.arange(h) * step) % 1
                row = measure(inst, z)
                rho, miss = inst.closure_history(z)
                check(f'{name} H{h} phase{phase}: low residual', row['x_r'] < .75, row['x_r'])
                check(f'{name} H{h} phase{phase}: coherent rotation', np.min(rho) > .999999,
                      float(np.min(rho)))
                exact = np.any((rho > 1-1e-10) & (miss < 1e-12))
                check(f'{name} H{h} phase{phase}: expected exact return', exact == (name == 'rational'))
                rows.append({'family': name, 'H': h, 'phase': phase, **row})
        noises = []
        for i in range(8):
            z = np.random.default_rng(SEED + h + i).random(h)
            row = measure(inst, z)
            noises.append(row['x_r'])
            rows.append({'family': 'IID uniform', 'H': h, 'seed': SEED+h+i, **row})
        check(f'IID H{h}: high median residual', np.median(noises) > 1.25, float(np.median(noises)))
    z = np.random.default_rng(SEED).random(512)
    rho, miss = inst.closure_history(z)
    direct = np.array([np.mean(np.exp(2j*np.pi*(z[lag:]-z[:-lag]))) for lag in range(1,129)])
    check('FFT closure matches direct lag definition', np.max(np.abs(rho-np.abs(direct))) < 1e-12
          and np.max(np.abs(miss-np.abs(np.angle(direct))/np.pi)) < 1e-12)
    altered = z.copy(); altered[256:] = np.random.default_rng(SEED+7).random(256)
    tx, ty, vx = z[:255], z[1:256], z[256:-1]
    pred = inst.knn_circle_predict(tx, ty, vx, 5)
    again = inst.knn_circle_predict(altered[:255], altered[1:256], vx, 5)
    check('Training is unchanged by perturbing assessment successors', np.array_equal(pred, again))
    brute_dist = np.abs(vx[:,None]-tx[None,:]); brute_dist = np.minimum(brute_dist,1-brute_dist)
    nearest = np.argsort(brute_dist,axis=1)[:,:5]
    brute = (np.angle(np.exp(2j*np.pi*ty[nearest]).mean(axis=1))/(2*np.pi)) % 1
    check('T348 neighbours match independent full-distance search on unique states',
          np.max(inst.circular_loss(pred, brute)) < 1e-12)
    shuffled = z[np.random.default_rng(SEED+1).permutation(512)]
    check('Order permutation preserves openness exactly', inst.address_openness(z) == inst.address_openness(shuffled))
    return {'all_pass': all(c['pass'] for c in checks), 'checks': checks, 'matched_length_examples': rows}


def quantiles(values):
    a = np.asarray(values, dtype=float)
    return dict(zip(('min','q25','median','q75','max'), np.quantile(a,[0,.25,.5,.75,1]).tolist()))


def csv_write(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)


def run():
    frozen = verify_freeze()
    inst = load_instrument()
    out = HERE / 'results'; out.mkdir(exist_ok=True)
    calibration = calibrate(inst)
    dump(out / 'calibration.json', calibration)
    if not calibration['all_pass']:
        raise RuntimeError('Instrument calibration failed; no prime measurement performed.')
    source = json.loads(SOURCE.read_text(encoding='utf-8'))
    parents = np.asarray(source['prime_values'], dtype=np.int64)
    assert len(parents) == 512 and np.all(np.diff(parents)>0)
    gates = select_gates(parents[0])
    # Selection completes before measuring any new Di-ARA output.
    dump(out / 'selection.json', {'gates': gates, 'method': '32 log targets, nearest prime, deduplicate',
                                 'first_parent': int(parents[0]), 'last_parent': int(parents[-1])})
    rows, visual, closures, closure_index, permutations, benchmarks, checks = [], [], [], [], {}, {}, []
    path_rows, forecast_rows = [], []
    checks.append({'name': 'source has 512 strictly increasing parents', 'pass': True})
    for h in HORIZONS:
        rng = np.random.default_rng(SEED+h)
        perms = np.array([rng.permutation(h) for _ in range(PERMUTATIONS)])
        permutations[str(h)] = perms.tolist()
        null_rows = [[] for _ in range(PERMUTATIONS)]
        eligible_rows, visual_h = [], []
        for q in gates:
            remainders = parents[:h] % q
            z = remainders / q
            actual = measure(inst, z)
            shuffled_scores = []
            rho, miss = inst.closure_history(z)
            exact_lags = (np.flatnonzero((rho>1-1e-10)&(miss<1e-12))+1).tolist()
            for control in range(PERMUTATIONS+1):
                path = z if control == 0 else z[perms[control-1]]
                m = actual if control == 0 else measure(inst, path)
                rr, dd = (rho,miss) if control == 0 else inst.closure_history(path)
                row = {'q':q, 'H':h, 'control':control, **m}
                rows.append(row)
                if control:
                    shuffled_scores.append(m)
                closures.append(np.stack([np.pad(rr,(0,128-len(rr)),constant_values=np.nan),
                                          np.pad(dd,(0,128-len(dd)),constant_values=np.nan)]))
                closure_index.append({'q':q,'H':h,'control':control,'lag_count':len(rr)})
            eligible = not actual['constant'] and not actual['null_floor'] and all(not s['null_floor'] for s in shuffled_scores)
            if eligible:
                eligible_rows.append(actual)
                for j,s in enumerate(shuffled_scores): null_rows[j].append(s['x_r'])
            support_ok = all(abs(actual['x_p']-s['x_p']) <= 1e-12 for s in shuffled_scores)
            checks.append({'name':f'q{q} H{h}: all controls preserve support slope','pass':support_ok})
            expected = (remainders[:-1] + np.diff(parents[:h])) % q
            checks.append({'name':f'q{q} H{h}: exact native transport','pass':bool(np.array_equal(expected,remainders[1:]))})
            simple = measure(inst, z[perms[0]])
            sr,sd = inst.closure_history(z[perms[0]])
            wrapped_delta = (np.diff(z)+.5)%1-.5
            details = loss_details(inst,z)
            ridge_cross = np.flatnonzero((z[:-1]-.5)*(z[1:]-.5)<0)+1
            seams = np.flatnonzero(np.abs(np.diff(z))>.5)+1
            item = {'q':q,'H':h,'eligible':eligible,'intact':actual,
                    'shuffled_example':simple, 'null_x_r': [s['x_r'] for s in shuffled_scores],
                    'null_x_r_quantiles':quantiles([s['x_r'] for s in shuffled_scores]),
                    'remainder':remainders.tolist(),'A':(2*z).tolist(),
                    'shuffled_A':(2*z[perms[0]]).tolist(),
                    'rho':rho.tolist(),'miss':miss.tolist(),'shuffled_rho':sr.tolist(),'shuffled_miss':sd.tolist(),
                    'exact_closure_lags':exact_lags,'unique_addresses':int(np.unique(remainders).size),
                    'possible_nonzero_addresses':q-1,
                    'integer_span_in_q_turns':float((parents[h-1]-parents[0])/q),
                    'ridge_crossings':ridge_cross.tolist(),'seam_display_jumps':seams.tolist(),
                    'native_wrapped_step_quantiles':quantiles(2*wrapped_delta),
                    'A_quantiles':quantiles(2*z), 'closure_rho_quantiles':quantiles(rho)}
            visual_h.append(item)
            for i,(p,r) in enumerate(zip(parents[:h],remainders)):
                path_rows.append({'q':q,'H':h,'event':i,'parent':int(p),'remainder':int(r),'native_A':2*float(r)/q})
            for j in range(h//2-1):
                i=h//2+j
                forecast_rows.append({'q':q,'H':h,'origin_event':i,'target_event':i+1,
                                      'actual_A':2*float(z[i+1]),'predicted_A':2*float(details['prediction'][j]),
                                      'local_loss':float(details['local'][j]),'null_loss':float(details['null'][j]),
                                      'persistence_loss':float(details['persistence'][j])})
        observed=float(np.median([r['x_r'] for r in eligible_rows]))
        null_medians=np.median(np.asarray(null_rows),axis=1)
        delta=float(np.median(null_medians)-observed)
        rank=float((1+np.count_nonzero(null_medians<=observed))/(PERMUTATIONS+1))
        adequate=len(eligible_rows)>=16
        benchmarks[str(h)]={'eligible_gates':len(eligible_rows),'observed_median_x_r':observed,
                           'permutation_medians':null_medians.tolist(),'null_median_x_r':float(np.median(null_medians)),
                           'effect':delta,'conditional_rank_fraction':rank,'adequate':adequate,
                           'gate_pass':bool(adequate and delta>=.25 and rank<=.05),
                           'knn_beats_persistence':sum(r['local_loss']<r['persistence_loss'] for r in eligible_rows),
                           'knn_ratio_quantiles':quantiles([r['local_ratio'] for r in eligible_rows]),
                           'persistence_ratio_quantiles':quantiles([r['persistence_ratio'] for r in eligible_rows]),
                           'x_p_quantiles':quantiles([v['intact']['x_p'] for v in visual_h]),
                           'x_r_quantiles':quantiles([v['intact']['x_r'] for v in visual_h]),
                           'exact_sampled_return_gates':[v['q'] for v in visual_h if v['exact_closure_lags']]}
        visual.extend(visual_h)
        print(f'H={h}: eligible={len(eligible_rows)}, x_R={observed:.6f}, shuffled={np.median(null_medians):.6f}, rank={rank:.2f}',flush=True)
    all_checks=all(c['pass'] for c in checks)
    primary=benchmarks['512']
    status=('INCONCLUSIVE' if not all_checks or not primary['adequate'] else
            'SUPPORTED' if primary['gate_pass'] else 'NOT SUPPORTED')
    summary={'test':'T477','run_utc':datetime.now(timezone.utc).isoformat(),'status':status,
             'scope':'opened prime-child history measurement; no blind next-prime forecast',
             'gates':gates,'parent_count':len(parents),'parents':parents.tolist(),'benchmarks':benchmarks,
             'calibration_checks':len(calibration['checks']),'data_checks':len(checks),'all_checks_pass':all_checks,
             'source_manifest':frozen}
    dump(out/'summary.json',summary)
    dump(out/'report_data.json',{'summary':summary,'paths':visual})
    dump(out/'permutations.json',permutations)
    dump(out/'closure_index.json',closure_index)
    np.savez_compressed(out/'all_closure_histories.npz',values=np.stack(closures))
    dump(out/'validation.json',{'all_pass':all_checks,'checks':checks})
    csv_write(out/'all_measurements.csv',rows)
    csv_write(out/'native_child_paths.csv',path_rows)
    csv_write(out/'assessment_predictions.csv',forecast_rows)
    print(json.dumps({'status':status,'gates':gates,'calibration_checks':len(calibration['checks']),
                      'data_checks':len(checks),'all_pass':all_checks},indent=2))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--freeze',action='store_true')
    args=parser.parse_args()
    freeze() if args.freeze else run()
