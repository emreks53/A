# -*- coding: utf-8 -*-
"""s7: CLICKS, second pass. The sensitivity test of s6 showed that the linear-prediction detector is blind on the FULL mix in the loud
final bars (steps below about -36 dBFS are missed after 42.5 s). Anything new in a take must be inside what was ADDED to the reference,
so the detector is run where nothing masks it: (a) on the new voice alone (its exact share of each delivered file), (b) on the
difference signals A4 - A3 and A4g - A4. Each scan comes with its own sensitivity test (steps injected in the loud bars 18-23)."""
from ortak import *
from scipy.linalg import solve_toeplitz
src = open(SRC + 's6_ek.py').read()
exec(src[src.index('def lpc_events'):src.index('def hf_events')])
X = {t: load(t) for t in TAKES}
NOTES = module('A4').nabiz_notalari()
T_ON = np.array(sorted(set(nt['t0'] for nt in NOTES)))
T_OFF = np.array(sorted(set(nt['t0'] + nt['n'] for nt in NOTES)))
R = {}
SIG = {}
for t in TAKES[1:]:
    SIG['voice of ' + t] = np.load(OUT + 'render_%s/_ses.npy' % t).astype(np.float64)
SIG['A4 minus A3'] = X['A4'] - X['A3']
if 'A4g' in TAKES:
    SIG['A4g minus A4'] = X['A4g'] - X['A4']
rng = np.random.default_rng(23)
pos = np.sort((rng.uniform(42.5, 57.0, 30) * SR).astype(int))
for lab, s in SIG.items():
    ev = sorted(lpc_events(s[0], zthr=14.0, floor_db=-90.0) + lpc_events(s[1], zthr=14.0, floor_db=-90.0))
    m = []
    for e_ in ev:
        if m and e_[0] - m[-1][0] < 240:
            if e_[1] > m[-1][1]:
                m[-1] = e_
        else:
            m.append(e_)
    per = np.histogram([e_[0] / SR for e_ in m], bins=[0, 12.5, 22.5, 32.5, 42.5, 52.5, 57.5, 60, 65, 72.5])[0]
    near_on = sum(1 for e_ in m if np.min(np.abs(T_ON - e_[0])) < 720)
    near_off = sum(1 for e_ in m if np.min(np.abs(T_OFF - e_[0])) < 720)
    loud = [e_ for e_ in m if e_[2] > -60.0]
    R[lab] = dict(n=len(m), per=per.tolist(), near_on=near_on, near_off=near_off, louder_than_m60=[(round(i / SR, 4), round(z_, 1), round(a_, 1)) for (i, z_, a_) in loud],
                  strongest=[(round(i / SR, 4), round(z_, 1), round(a_, 1)) for (i, z_, a_) in sorted(m, key=lambda v: -v[2])[:8]])
    print('%-14s level %.1f dBFS RMS in bars 18-23 | %d events (residual > 14 sigma, above -90 dBFS) ; per span (0-12.5|-22.5|-32.5|-42.5|-52.5|-57.5|-60|-65|-72.5 s) %s'
          % (lab, rms_db(s[:, si(42.5):si(57.5)]), len(m), per.tolist()))
    print('      within 15 ms of a note start of the voice: %d ; of a note end: %d ; events whose residual exceeds -60 dBFS: %d ; largest residuals (time s, z, dBFS): %s'
          % (near_on, near_off, len(loud), R[lab]['strongest']))
    # sensitivity in the loud bars
    base = np.array([e_[0] for e_ in lpc_events(s[0], zthr=14.0, floor_db=-90.0)] or [-10 ** 9])
    o = []
    for stepdb in (-78, -66, -54, -42):
        y = s[0].copy()
        for p in pos:
            y[p:] += 10 ** (stepdb / 20.0) * (1 if p % 2 else -1)
        e2 = np.array([e_[0] for e_ in lpc_events(y, zthr=14.0, floor_db=-90.0)] or [-10 ** 9])
        o.append((stepdb, int(sum(1 for p in pos if np.min(np.abs(e2 - p)) <= 48 and np.min(np.abs(base - p)) > 48))))
    R[lab]['sens'] = o
    print('      sensitivity (30 steps injected between 42.5 and 57 s): ' + ' ; '.join('%d dBFS: %d/30' % v for v in o))
# largest sample-to-sample step of the voice alone at note boundaries, relative to the voice level
for t in TAKES[1:]:
    v = SIG['voice of ' + t].mean(axis=0)
    d = np.abs(np.diff(v))
    k = int(np.argmax(d))
    # expected largest step of a smooth signal: compare against the slope of its strongest partials -> ratio to the 99.99th percentile
    R['voice of ' + t]['max_step'] = (float(db20(d[k])), k / SR, float(db20(np.percentile(d, 99.99))))
    print('voice of %s: largest sample-to-sample step %.1f dBFS at %.4f s (99.99th percentile of all steps %.1f dBFS)' % (t, db20(d[k]), k / SR, db20(np.percentile(d, 99.99))))
jdump(R, 's7_tik.json')
