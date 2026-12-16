"""T475: approved ARA historical response-path instrument, development only.

Reads only previously opened calibration CSV/JSON outputs; no archive access.
The full confirmed cut and controls are in EXECUTION_SPEC_2026-09-09.md.
"""
from pathlib import Path
import hashlib
import json
import platform
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent / 'battery_time_preparation' / 'results'
OUT = ROOT / 'results'
CELLS = [f'P{p:03d}_{r}' for p in (50, 51, 52) for r in (1, 2)]
STAGE = 'Ascending / RT'
SEED, PERMUTATIONS = 20260909, 2000


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')


def records(frame):
    return json.loads(frame.to_json(orient='records'))


def path_parts(x):
    steps = np.r_[0.0, np.linalg.norm(np.diff(x, axis=0), axis=1)]
    s = np.cumsum(steps)
    d = np.linalg.norm(x - x[0], axis=1)
    excess = s - d
    assert excess.min() >= -1e-9
    return steps, s, d, np.maximum(excess, 0.0)


def weights(t):
    w = np.empty_like(t)
    w[0], w[-1] = (t[1]-t[0])/2, (t[-1]-t[-2])/2
    w[1:-1] = (t[2:]-t[:-2])/2
    assert np.all(w > 0) and np.isclose(w.sum(), t[-1]-t[0])
    return w / (t[-1]-t[0])


def synthetic_checks():
    straight = np.array([[0, 0], [1, 2], [3, 6], [4, 8]], float)
    returned = np.array([[0, 0], [1, 0], [0, 0]], float)
    noise = np.random.default_rng(SEED).normal(0, 1, (24, 2))
    examples, checks = [], []
    for name, x in [('Straight route', straight), ('Return route', returned), ('Unchanged latent state + noise', noise)]:
        step, s, d, e = path_parts(x)
        rev = path_parts(x[::-1])
        assert np.allclose([s[-1], d[-1], e[-1]], [a[-1] for a in rev[1:]])
        for i, xy in enumerate(x):
            examples.append({'example': name, 'index': i, 'x': xy[0], 'y': xy[1], 'S': s[i], 'D': d[i], 'excess': e[i]})
        checks.append({'example': name, 'S': float(s[-1]), 'D': float(d[-1]), 'excess': float(e[-1]), 'reversal_passed': True})
    assert path_parts(straight)[-1].max() < 1e-12
    assert np.isclose(path_parts(returned)[-1][-1], 2)
    assert path_parts(noise)[-1][-1] > 0
    return pd.DataFrame(examples), checks


def main():
    OUT.mkdir(exist_ok=True)
    synthetic, synthetic_summary = synthetic_checks()  # Before real data reads.
    synthetic.to_csv(OUT/'synthetic_examples.csv', index=False)
    write_json(OUT/'synthetic_checks.json', synthetic_summary)

    input_files = [PREV/n for n in ['selected_pulse_traces.csv', 'episode_metrics.csv', 'quality_ledger.csv', 'nominal_timing.json', 'source_manifest.json']]
    input_files += [ROOT/'EXECUTION_SPEC_2026-09-09.md', ROOT/'ARA_RESPONSE_HISTORY_CUT_CARD_2026-09-09.md', Path(__file__)]
    provenance = {'test': 'T475', 'scope': 'previously opened development records only', 'cells': CELLS,
                  'stage': STAGE, 'seed': SEED, 'permutations': PERMUTATIONS,
                  'python': platform.python_version(), 'numpy': np.__version__, 'pandas': pd.__version__,
                  'inputs': [{'file': str(p.relative_to(ROOT.parent)) if p.is_relative_to(ROOT.parent) else str(p),
                              'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in input_files]}
    write_json(OUT/'source_manifest.json', provenance)
    m_all = pd.read_csv(PREV/'episode_metrics.csv')
    tr_all = pd.read_csv(PREV/'selected_pulse_traces.csv')
    audit = pd.read_csv(PREV/'quality_ledger.csv')
    m = m_all[m_all.stage.eq(STAGE)].copy().sort_values(['cell', 'timestamp'])
    tr = tr_all[tr_all.stage.eq(STAGE)].copy()
    assert sorted(m.cell.unique()) == CELLS
    assert not m.duplicated(['cell', 'block']).any()
    assert len(m) == 120 and len(tr) == 120*61
    timing = pd.DataFrame(json.loads((PREV/'nominal_timing.json').read_text()))
    t = timing.nominal_s.to_numpy(float)
    assert len(t) == 61 and t[0] == 0 and t[-1] == 210
    wt = weights(t)
    pd.DataFrame({'seq': np.arange(61), 'nominal_s': t, 'normalized_time_weight': wt}).to_csv(OUT/'metric_weights.csv', index=False)

    histories, waveform_rows, null_rows, summaries = [], [], [], []
    rng = np.random.default_rng(SEED)
    for cell, meta in m.groupby('cell', sort=True):
        meta = meta.sort_values('timestamp').reset_index(drop=True)
        vv, ii = [], []
        for row in meta.itertuples():
            z = tr[(tr.cell == cell) & (tr.block == row.block)].sort_values('seq')
            assert np.array_equal(z.seq.to_numpy(), np.arange(61))
            assert np.array_equal(z.nominal_s.to_numpy(), t)
            vv.append(z.voltage_V.to_numpy(float))
            ii.append(z.current_A.to_numpy(float))
        v, current = np.array(vv), np.array(ii)
        y = 1000*(v-v[:, :1])
        x = y*np.sqrt(wt)[None, :]
        x_equal = y/np.sqrt(61)
        x_raw = 1000*v*np.sqrt(wt)[None, :]
        xp = current*np.sqrt(wt)[None, :]
        views = {'primary': x, 'equal_sample': x_equal, 'uncentred': x_raw}
        parts = {name: path_parts(state) for name, state in views.items()}
        current_parts = path_parts(xp)
        n = len(meta)
        times_days = (meta.timestamp.to_numpy()-meta.timestamp.iloc[0])/86400
        gaps = np.r_[np.nan, np.diff(times_days)]
        x_delta = np.vstack([np.full(61, np.nan), np.diff(x, axis=0)])
        y_delta = np.vstack([np.full(61, np.nan), np.diff(y, axis=0)])
        for j, row in enumerate(meta.itertuples()):
            h = {'cell': cell, 'block': int(row.block), 'timestamp': row.timestamp, 'day': times_days[j],
                 'check_index': j+1, 'observed_steps': j, 'gap_days': gaps[j], 'baseline_mV': 1000*v[j, 0],
                 'baseline_change_mV': 1000*(v[j, 0]-v[j-1, 0]) if j else np.nan,
                 'temperature_C': row.temperature_C,
                 'temperature_change_C': row.temperature_C-meta.temperature_C.iloc[j-1] if j else np.nan,
                 'input_step_RMS_A': current_parts[0][j] if j else np.nan, 'input_from_first_RMS_A': current_parts[2][j],
                 'response_1s_mV': y[j, 7], 'response_10s_mV': y[j, 9], 'charge_rate': row.charge_rate}
            for name, state in views.items():
                step, s, d, e = parts[name]
                h.update({f'{name}_step_mV': step[j], f'{name}_S_mV': s[j], f'{name}_D_mV': d[j], f'{name}_R_mV': e[j]})
                h[f'{name}_local4_R_mV'] = path_parts(state[j-3:j+1])[-1][-1] if j >= 3 else np.nan
            h['mean_step_mV'] = h['primary_S_mV']/j if j else np.nan
            histories.append(h)
            for k in range(61):
                waveform_rows.append({'cell': cell, 'block': int(row.block), 'check_index': j+1,
                    'day': times_days[j], 'seq': k, 'nominal_s': t[k], 'voltage_V': v[j, k],
                    'response_mV': y[j, k], 'current_A': current[j, k], 'weighted_coordinate_mV': x[j, k],
                    'signed_response_step_mV': y_delta[j, k], 'signed_weighted_step_mV': x_delta[j, k]})
        obs = parts['primary']
        rev = path_parts(x[::-1])
        reversal_error = float(np.max(np.abs(np.array([p[-1] for p in obs[1:]])-np.array([p[-1] for p in rev[1:]]))))
        assert reversal_error < 1e-9
        assert np.allclose(np.diff(x[::-1], axis=0), -np.diff(x, axis=0)[::-1])
        for b in range(PERMUTATIONS):
            order = np.r_[0, rng.permutation(np.arange(1, n-1)), n-1]
            _, s, d, e = path_parts(x[order])
            null_rows.append({'cell': cell, 'draw': b, 'S_mV': s[-1], 'D_mV': d[-1], 'R_mV': e[-1]})
        null = np.array([r['R_mV'] for r in null_rows[-PERMUTATIONS:]])
        sm = {'cell': cell, 'episodes': n, 'span_days': times_days[-1], 'charge_rate': meta.charge_rate.iloc[0],
              'median_gap_days': float(np.nanmedian(gaps)), 'max_gap_days': float(np.nanmax(gaps)),
              'observed_R_percentile': float(100*(1+np.count_nonzero(null <= obs[-1][-1]))/(PERMUTATIONS+1)),
              'permutation_R_median_mV': float(np.median(null)), 'permutation_R_p05_mV': float(np.quantile(null, .05)),
              'permutation_R_p95_mV': float(np.quantile(null, .95)), 'reversal_error_mV': reversal_error,
              'max_input_step_RMS_A': float(current_parts[0].max()),
              'max_input_from_first_RMS_A': float(current_parts[2].max()),
              'baseline_range_mV': float(1000*np.ptp(v[:, 0])), 'temperature_range_C': float(np.ptp(meta.temperature_C)),
              'first_1s_mV': float(y[0, 7]), 'last_1s_mV': float(y[-1, 7])}
        for name, (step, s, d, e) in parts.items():
            sm.update({f'{name}_S_mV': float(s[-1]), f'{name}_D_mV': float(d[-1]), f'{name}_R_mV': float(e[-1]),
                       f'{name}_R_fraction_S': float(e[-1]/s[-1]) if s[-1] else 0.0})
        summaries.append(sm)

    h, waves, null, summary = map(pd.DataFrame, [histories, waveform_rows, null_rows, summaries])
    h.to_csv(OUT/'history_metrics.csv', index=False)
    waves.to_csv(OUT/'waveform_states.csv', index=False)
    null.to_csv(OUT/'order_reference.csv', index=False)
    summary.to_csv(OUT/'cell_summary.csv', index=False)
    qa = audit[audit.stage.eq(STAGE)].copy()
    qa.to_csv(OUT/'primary_quality_ledger.csv', index=False)
    headline = {'test': 'T475', 'cells': len(summary), 'episodes': len(h), 'waveform_samples': len(waves),
                'transitions': int(len(h)-len(summary)), 'eligible_primary': int(qa.eligible.sum()),
                'excluded_primary': int((~qa.eligible).sum()),
                'min_primary_R_fraction_S': float(summary.primary_R_fraction_S.min()),
                'max_primary_R_fraction_S': float(summary.primary_R_fraction_S.max()),
                'cell_summary': records(summary), 'scope': 'descriptive development; no forecast or independent phase allocation'}
    write_json(OUT/'summary.json', headline)
    print(summary.to_string(index=False, float_format=lambda x: f'{x:.6g}'))


if __name__ == '__main__':
    main()
