#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen.py - synthesize A/B waveform fixtures for H-Crossing jitter case.

Produces fixture_A.csv (visible) and fixture_B.csv (hidden) plus truth_B.json.
Each CSV: header `time_ps,oute,outo` then rows of sampled square wave with
finite rise/fall time, injected DCD + PJ + RJ + linear drift, so the candidate
must linearly interpolate to find 50%-swing crossings.

Method faithful to botaoj's JITTER_WORKFLOW.md v2b (H-Crossing per-class fit).
"""
import csv, json, math, os, random, sys

def synth_waveform(params, sig_params, tstart_ps, tend_ps, dt_ps, rng):
    """Sample a 2-signal waveform (oute, outo) on [t0, tend] at dt steps.

    Returns list of (t_ps, oute, outo).
    Each signal: square wave 0->VDD with finite slew; edges shifted by
    DCD/2 (rise early, fall late) + PJ + RJ + linear drift.
    """
    T = params['period_ps']          # full period
    VDD = params['vdd']
    trise = params['trise_ps']       # 10-90 rise time
    tfall = params['tfall_ps']
    drift = params['drift_ps_per_ns']  # linear period drift
    t0 = params['t0_ps']

    rows = []
    # precompute ideal edge times over a wide range then filter to window
    n_periods = int((tend_ps - t0) / T) + 4
    for sig_name, sp in sig_params.items():
        sp['edges'] = []  # list of (t_edge, kind) kind in {rise, fall}
        dcd = sp['dcd_ps']
        pj_amp = sp['pj_amp_ps']
        pj_freq = sp['pj_freq_GHz']  # freq of PJ
        rj_sigma = sp['rj_sigma_ps']
        # first rising edge near t0 + half offset
        k = 0
        t = t0 + T  # first rising edge after t0
        while t < tend_ps + T:
            # drift grows period over time: effective edge time accumulates drift
            t_ns = (t - t0) / 1000.0
            drift_off = drift * t_ns * k * 0  # drift handled via period scaling below
            # DCD: rise early by -dcd/2, fall late by +dcd/2
            if k % 2 == 0:  # rising edge
                kind = 'rise'
                dcd_off = -dcd / 2.0
            else:  # falling edge
                kind = 'fall'
                dcd_off = +dcd / 2.0
            # PJ: sinusoidal modulation
            pj_off = pj_amp * math.sin(2 * math.pi * pj_freq * t_ns)
            # RJ: gaussian
            rj_off = rng.gauss(0.0, rj_sigma)
            t_edge = t + dcd_off + pj_off + rj_off
            sp['edges'].append((t_edge, kind))
            # next edge: half period later, with drift accumulation
            t = t + T / 2.0 * (1.0 + drift / 1000.0)
            k += 1

    # sample
    t = t0
    while t <= tend_ps:
        vals = {}
        for sig_name, sp in sig_params.items():
            VDD_local = VDD
            # find the waveform voltage at time t by walking edges
            # between a rise and fall edge -> high; between fall and rise -> low
            # with finite slew centered on each edge
            edges = sp['edges']
            v = _voltage_at(t, edges, VDD_local, trise, tfall)
            vals[sig_name] = v
        rows.append((t, vals['oute'], vals['outo']))
        t += dt_ps
    return rows


def _voltage_at(t, edges, VDD, trise, tfall):
    """Voltage at time t given edge list (sorted). Square wave with finite slew.

    Each rise edge: linear 0->VDD centered at edge over trise.
    Each fall edge: linear VDD->0 centered at edge over tfall.
    """
    # find the two surrounding edges
    if not edges:
        return 0.0
    # determine state: walk edges, track high/low
    # find last edge before t and next edge after t
    # binary-ish linear (edges sorted ascending by construction)
    # We'll track state by scanning
    v = 0.0
    # find transition regions
    for i, (te, kind) in enumerate(edges):
        if kind == 'rise':
            # slew 0->VDD over [te-trise/2, te+trise/2]
            lo = te - trise / 2.0
            hi = te + trise / 2.0
            if t < lo:
                return v  # still in previous state
            elif t > hi:
                v = VDD  # fully risen
            else:
                return VDD * (t - lo) / (hi - lo)
        else:  # fall
            lo = te - tfall / 2.0
            hi = te + tfall / 2.0
            if t < lo:
                return v
            elif t > hi:
                v = 0.0
            else:
                return VDD * (1.0 - (t - lo) / (hi - lo))
    return v


def write_csv(path, rows):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['time_ps', 'oute', 'outo'])
        for t, oute, outo in rows:
            w.writerow([f'{t:.3f}', f'{oute:.6f}', f'{outo:.6f}'])


def compute_truth(params, sig_params, tstart_ps, tend_ps):
    """Compute the oracle truth by re-deriving crossings from the IDEAL edge
    times (since we know them exactly from synthesis). This is the ground
    truth the check.py oracle will also recompute independently from the CSV
    via interpolation."""
    truth = {'tstart_ps': tstart_ps, 'tend_ps': tend_ps, 'signals': {}}
    VDD = params['vdd']
    v50 = VDD / 2.0
    for sig_name, sp in sig_params.items():
        edges_in = [(te, kind) for (te, kind) in sp['edges']
                    if tstart_ps <= te <= tend_ps]
        rise = [te for (te, k) in edges_in if k == 'rise']
        fall = [te for (te, k) in edges_in if k == 'fall']
        rise.sort()
        fall.sort()
        # per-class least squares fit t = a + b*k
        rise_fit = _lsq(rise)
        fall_fit = _lsq(fall)
        # TIE
        rise_tie = [rise[k] - (rise_fit[0] + rise_fit[1] * k) for k in range(len(rise))]
        fall_tie = [fall[k] - (fall_fit[0] + fall_fit[1] * k) for k in range(len(fall))]
        max_tie_rise = max(abs(x) for x in rise_tie) if rise_tie else 0.0
        max_tie_fall = max(abs(x) for x in fall_tie) if fall_tie else 0.0
        all_ties = rise_tie + fall_tie
        max_tie_all = max(abs(x) for x in all_ties) if all_ties else 0.0
        # DCD: offset of fall fit midpoint vs rise fit midpoint at center
        # = average fall edge - average rise edge - T/2 (the expected half-period gap)
        # Simpler faithful def (from workflow): systematic offset between the two
        # fit lines evaluated at the midpoint index.
        if rise and fall:
            mid = (len(rise) - 1) / 2.0
            rise_mid = rise_fit[0] + rise_fit[1] * mid
            fall_mid = fall_fit[0] + fall_fit[1] * mid
            # expected gap rise->fall = T/2
            dcd = (fall_mid - rise_mid) - (params['period_ps'] / 2.0)
        else:
            dcd = 0.0
        truth['signals'][sig_name] = {
            'v50': v50,
            'rise_count': len(rise),
            'fall_count': len(fall),
            'period_rise': rise_fit[1],
            'period_fall': fall_fit[1],
            'rise_tie': rise_tie,
            'fall_tie': fall_tie,
            'max_tie_rise': max_tie_rise,
            'max_tie_fall': max_tie_fall,
            'max_tie_all': max_tie_all,
            'dcd': dcd,
        }
    return truth


def _lsq(ys):
    """Least squares fit y_k = a + b*k. Returns (a, b)."""
    n = len(ys)
    if n == 0:
        return (0.0, 0.0)
    if n == 1:
        return (ys[0], 0.0)
    ks = list(range(n))
    sx = sum(ks)
    sy = sum(ys)
    sxx = sum(k * k for k in ks)
    sxy = sum(k * y for k, y in zip(ks, ys))
    denom = n * sxx - sx * sx
    if denom == 0:
        return (sy / n, 0.0)
    b = (n * sxy - sx * sy) / denom
    a = (sy - b * sx) / n
    return (a, b)


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(outdir, exist_ok=True)

    # A (visible) — seed 101
    params_A = {
        'period_ps': 421.0, 'vdd': 1.2, 'trise_ps': 25.0, 'tfall_ps': 25.0,
        'drift_ps_per_ns': 0.02, 't0_ps': 0.0,
    }
    sig_A = {
        'oute': {'dcd_ps': 2.0, 'pj_amp_ps': 0.30, 'pj_freq_GHz': 0.5, 'rj_sigma_ps': 0.10},
        'outo': {'dcd_ps': 2.4, 'pj_amp_ps': 0.35, 'pj_freq_GHz': 0.7, 'rj_sigma_ps': 0.12},
    }
    rng_A = random.Random(101)
    rows_A = synth_waveform(params_A, sig_A, 0.0, 600.0, 5.0, rng_A)
    write_csv(os.path.join(outdir, 'fixture_A.csv'), rows_A)

    # B (hidden) — seed 202, structurally different
    params_B = {
        'period_ps': 380.0, 'vdd': 1.0, 'trise_ps': 30.0, 'tfall_ps': 20.0,
        'drift_ps_per_ns': 0.05, 't0_ps': 0.0,
    }
    sig_B = {
        'oute': {'dcd_ps': 5.0, 'pj_amp_ps': 0.50, 'pj_freq_GHz': 1.1, 'rj_sigma_ps': 0.15},
        'outo': {'dcd_ps': 6.0, 'pj_amp_ps': 0.45, 'pj_freq_GHz': 0.9, 'rj_sigma_ps': 0.18},
    }
    rng_B = random.Random(202)
    rows_B = synth_waveform(params_B, sig_B, 0.0, 600.0, 5.0, rng_B)
    write_csv(os.path.join(outdir, 'fixture_B.csv'), rows_B)

    # truth for B (oracle uses tstart=200, tend=500 ns -> 200000, 500000 ps)
    truth_B = compute_truth(params_B, sig_B, 200000.0, 500000.0)
    with open(os.path.join(outdir, 'truth_B.json'), 'w') as f:
        json.dump(truth_B, f, indent=2)

    # also A truth for reference (not used by check but for sanity)
    truth_A = compute_truth(params_A, sig_A, 200000.0, 500000.0)
    with open(os.path.join(outdir, 'truth_A.json'), 'w') as f:
        json.dump(truth_A, f, indent=2)

    # print summary
    print('A rows:', len(rows_A), 'B rows:', len(rows_B))
    for sig in ('oute', 'outo'):
        tb = truth_B['signals'][sig]
        print(f'B {sig}: rise={tb["rise_count"]} fall={tb["fall_count"]} '
              f'period_rise={tb["period_rise"]:.4f} period_fall={tb["period_fall"]:.4f} '
              f'max_tie_all={tb["max_tie_all"]:.4f} dcd={tb["dcd"]:.4f}')


if __name__ == '__main__':
    main()
