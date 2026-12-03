# -*- coding: utf-8 -*-
"""s6: follow-ups. (1) a more sensitive click detector (linear-prediction residual) with a sensitivity test, plus the sensitivity of the
high-band burst detector of s4; (2) where the envelope-roughness increase of A4g sits (which bands); (3) evenness of the low band
(boom); (4) a harsher phone-speaker model (600 Hz high-pass) for the with-versus-without numbers; (5) the late level rise inside
the voice at 46.32 s."""
from ortak import *
from scipy.linalg import solve_toeplitz
from scipy.ndimage import uniform_filter1d, median_filter

X = {t: load(t) for t in TAKES}
M = {t: X[t].mean(axis=0) for t in TAKES}
R = {t: {} for t in TAKES}
NOTES = module('A4').nabiz_notalari()
T_ON = np.array(sorted(set(nt['t0'] for nt in NOTES)))


def lpc_events(x, order=20, fr=4096, hop=2048, zthr=14.0, floor_db=-80.0):
    out = []
    w = np.hanning(fr)
    for i in range(0, len(x) - fr, hop):
        seg = x[i:i + fr]
        if np.max(np.abs(seg)) < 1e-6:
            continue
        sw = seg * w
        r = np.correlate(sw, sw, 'full')[fr - 1:fr + order]
        r[0] *= 1.0 + 1e-9
        try:
            a = solve_toeplitz(r[:order], r[1:order + 1])
        except Exception:                       # noqa
            continue
        lo = max(0, i - order)
        res = ss.lfilter(np.concatenate([[1.0], -a]), [1.0], x[lo:i + fr])[i - lo:]
        c = res[fr // 4:fr // 4 + hop]
        sig = 1.4826 * np.median(np.abs(c)) + 1e-12
        z = np.abs(c) / sig
        k = np.where((z > zthr) & (np.abs(c) > 10 ** (floor_db / 20.0)))[0]
        out.extend([(i + fr // 4 + int(j), float(z[j]), float(db20(c[j]))) for j in k])
    out.sort()
    m = []
    for (i, z_, a_) in out:
        if m and i - m[-1][0] < 240:
            if z_ > m[-1][1]:
                m[-1] = (m[-1][0], z_, a_)
        else:
            m.append((i, z_, a_))
    return m


def hf_events(m_):
    hb = bp(m_, 14000.0, None)
    e = np.sqrt(np.maximum(uniform_filter1d(hb * hb, size=24, mode='nearest'), 0))[::12]
    med = median_filter(e, size=801, mode='nearest')
    k = np.where((e > 12.0 * (med + 1e-9)) & (e > 10 ** (-84 / 20.0)))[0]
    bur = []
    for i in k:
        if bur and i * 12 - bur[-1][0] < 480:
            continue
        bur.append((int(i * 12), float(e[i] / (med[i] + 1e-9)), float(db20(e[i]))))
    return bur


print('=== 1) CLICK DETECTOR C: linear-prediction residual (order 20, 4096-sample frames), event = residual > 14 x its robust frame sigma and above -80 dBFS; both channels')
EV = {}
for t in TAKES:
    ev = sorted(lpc_events(X[t][0]) + lpc_events(X[t][1]))
    m = []
    for e_ in ev:
        if m and e_[0] - m[-1][0] < 240:
            if e_[1] > m[-1][1]:
                m[-1] = e_
        else:
            m.append(e_)
    EV[t] = m
    per = np.histogram([e_[0] / SR for e_ in m], bins=[0, 12.5, 22.5, 32.5, 42.5, 52.5, 57.5, 60, 65, 72.5])[0]
    R[t]['lpc_events'] = len(m)
    R[t]['lpc_per_section'] = per.tolist()
    print('  %-3s %d events ; per span (0-12.5 | -22.5 | -32.5 | -42.5 | -52.5 | -57.5 | -60 | -65 | -72.5 s): %s ; strongest: %s'
          % (t, len(m), per.tolist(), [(round(i / SR, 3), round(z_, 0), round(a_, 0)) for (i, z_, a_) in sorted(m, key=lambda v: -v[1])[:6]]))
for (a, b) in [(t, 'A3') for t in TAKES[1:]] + ([('A4g', 'A4')] if 'A4g' in TAKES else []):
    ref = np.array([e_[0] for e_ in EV[b]]) if EV[b] else np.array([-10 ** 9])
    new = [e_ for e_ in EV[a] if np.min(np.abs(ref - e_[0])) > 240]
    on_v = sum(1 for e_ in new if np.min(np.abs(T_ON - e_[0])) < 1440)
    after = [e_ for e_ in new if e_[0] > si(57.6)]
    R[a]['lpc_new_vs_' + b] = [(round(i / SR, 4), round(z_, 1), round(a_, 1)) for (i, z_, a_) in new]
    print('  %s: %d events that %s does not have within 5 ms ; %d of them within 30 ms of a note start of the new voice ; %d after 57.6 s ; strongest: %s'
          % (a, len(new), b, on_v, len(after), [(round(i / SR, 3), round(z_, 0), round(a_, 0)) for (i, z_, a_) in sorted(new, key=lambda v: -v[1])[:10]]))
    zs = sorted([e_[1] for e_ in new], reverse=True)
    print('      z of the new events: max %.0f, median %.0f ; z of ALL events of %s: max %.0f, median %.0f' % (zs[0] if zs else 0, np.median(zs) if zs else 0, b, max(e_[1] for e_ in EV[b]), np.median([e_[1] for e_ in EV[b]])))
print('  sensitivity: steps injected into the left channel of %s at 40 random places (3-57 s); found = an event within 1 ms that the clean file does not have' % TAKES[-1])
rng = np.random.default_rng(7)
t = TAKES[-1]
pos = (rng.uniform(3.0, 57.0, 40) * SR).astype(int)
base = np.array([e_[0] for e_ in lpc_events(X[t][0])] or [-10 ** 9])
baseh = np.array([e_[0] for e_ in hf_events(X[t][0])] or [-10 ** 9])
for stepdb in (-72.0, -66.0, -60.0, -54.0, -48.0):
    y = X[t][0].copy()
    for p in pos:
        y[p:] += 10 ** (stepdb / 20.0) * (1 if p % 2 else -1)
    y = y - np.linspace(0, y[-1] - X[t][0][-1], N) * 0                 # (steps cancel in pairs only approximately; irrelevant for the detectors)
    ev = np.array([e_[0] for e_ in lpc_events(y)] or [-10 ** 9])
    hit = sum(1 for p in pos if np.min(np.abs(ev - p)) <= 48 and np.min(np.abs(base - p)) > 48)
    evh = np.array([e_[0] for e_ in hf_events(y)] or [-10 ** 9])
    hith = sum(1 for p in pos if np.min(np.abs(evh - p)) <= 96 and np.min(np.abs(baseh - p)) > 96)
    R[t]['sens_%d' % int(stepdb)] = (hit, hith)
    print('    step %.0f dBFS: detector C finds %d of 40 ; detector B (above 14 kHz) finds %d of 40' % (stepdb, hit, hith))

print('\n=== 2) ENVELOPE ROUGHNESS (estimator E of s4) split by band group, bars 14-23 (35 s - 57.5 s by section)')
mb = ss.butter(2, [20.0, 150.0], 'band', fs=SR, output='sos')
GR = [('125-400 Hz', 125.0, 400.0), ('500-1250 Hz', 500.0, 1250.0), ('1.6-4 kHz', 1600.0, 4000.0)]
E = {}
for t in TAKES:
    E[t] = {}
    for (lab, lo, hi) in GR:
        o = []
        for c in third_octaves(lo, hi):
            b = bp(M[t], c * 2 ** (-1 / 6.0), c * 2 ** (1 / 6.0), 3)
            e = np.abs(ss.hilbert(b))
            ef = ss.sosfiltfilt(mb, e)
            o.append([(np.sqrt(np.mean(ef[si(a):si(b_)] ** 2)) / np.mean(e[si(a):si(b_)]), np.mean(b[si(a):si(b_)] ** 2)) for (_, a, b_) in SECS[4:7]])
        o = np.array(o)                                   # (bands, sections, 2)
        E[t][lab] = (o[:, :, 0] * o[:, :, 1]).sum(axis=0) / o[:, :, 1].sum(axis=0)
    R[t]['rough_env_groups'] = {k: v.tolist() for k, v in E[t].items()}
    print('  %-3s ' % t + ' | '.join('%s: %s' % (lab, ' '.join('%s %.3f' % (s[0], v) for s, v in zip(SECS[4:7], E[t][lab]))) for (lab, _, _) in GR))
for (a, b) in [(t, 'A3') for t in TAKES[1:]] + ([('A4g', 'A4')] if 'A4g' in TAKES else []):
    print('  %s / %s ' % (a, b) + ' | '.join('%s: %s' % (lab, ' '.join('%s x%.2f' % (s[0], u / v) for s, u, v in zip(SECS[4:7], E[a][lab], E[b][lab]))) for (lab, _, _) in GR))

print('\n=== 3) LOW BAND EVENNESS (60-250 Hz, 100 ms RMS, delivered): level percentiles and the peak-to-median spread per section (dB)')
for t in TAKES:
    lb = bp(M[t], 60.0, 250.0)
    e = 10 * np.log10(np.maximum(uniform_filter1d(lb * lb, size=4800, mode='nearest'), 1e-20))[::480]
    te = np.arange(len(e)) / 100.0
    o = []
    for (lab, a, b) in SECS[2:7]:
        k = (te >= a) & (te < b)
        o.append((float(np.percentile(e[k], 50)), float(e[k].max()), float(e[k].max() - np.percentile(e[k], 50)), float(np.percentile(e[k], 95) - np.percentile(e[k], 5))))
    R[t]['low_even'] = o
    print('  %-3s ' % t + ' | '.join('%s median %.1f max %.1f (max-median %.1f, 5-95 %% range %.1f)' % (s[0], v[0], v[1], v[2], v[3]) for s, v in zip(SECS[2:7], o)))
    sb = bp(M[t], 20.0, 60.0)
    R[t]['sub_levels'] = [rms_db(sb[si(a):si(b)]) for (_, a, b) in SECS[:8]]
    print('      20-60 Hz level per section (dBFS): ' + ' '.join('%s %.1f' % (s[0], v) for s, v in zip(SECS[:8], R[t]['sub_levels'])))

print('\n=== 4) HARSHER PHONE MODEL: 4th-order high-pass at 600 Hz (to 8 kHz): WITH minus WITHOUT the voice (dB), per section; and the share of note starts whose band level 10-60 ms after the start rises by >= 1 dB because of the voice')
for t in TAKES[1:]:
    v = np.load(OUT + 'render_%s/_ses.npy' % t).astype(np.float64)
    wo = X[t] - v
    pd_, pw_ = bp(X[t], 600.0, 8000.0), bp(wo, 600.0, 8000.0)
    o = [rms_db(pd_[:, si(a):si(b)]) - rms_db(pw_[:, si(a):si(b)]) for (_, a, b) in SECS[:7]]
    pdm, pwm = pd_.mean(axis=0), pw_.mean(axis=0)
    lift = np.array([(nt['no'], rms_db(pdm[nt['t0'] + 480:nt['t0'] + 2880]) - rms_db(pwm[nt['t0'] + 480:nt['t0'] + 2880])) for nt in NOTES])
    fr = [float(np.mean(lift[(lift[:, 0] >= a) & (lift[:, 0] <= b), 1] >= 1.0)) for (_, a, b) in TIERS]
    md = [float(np.median(lift[(lift[:, 0] >= a) & (lift[:, 0] <= b), 1])) for (_, a, b) in TIERS]
    R[t]['phone600'] = dict(add=o, frac1=fr, lift_med=md)
    print('  %-3s with minus without: ' % t + ' '.join('%s %+.2f' % (s[0], x_) for s, x_ in zip(SECS[:7], o)))
    print('      median level lift at the note starts: ' + ' '.join('%s %+.2f' % (s[0], x_) for s, x_ in zip(TIERS, md)) + ' ; share of starts with >= 1 dB: ' + ' '.join('%s %.0f %%' % (s[0], 100 * x_) for s, x_ in zip(TIERS, fr)))

print('\n=== 5) THE LATE RISE INSIDE THE VOICE AT 46.32 s (bar 19, third beat: dyad E3+A2 starts at 46.250 s)')
for t in TAKES[1:]:
    v = np.load(OUT + 'render_%s/_ses.npy' % t).astype(np.float64).mean(axis=0)
    mix = M[t]
    ev_, em_ = 20 * np.log10(np.maximum(env(v, 100.0), 1e-9)), 20 * np.log10(np.maximum(env(bp(mix, 60.0, 500.0), 100.0), 1e-9))
    ts = [46.25 + k * 0.01 for k in range(-2, 16)]
    print('  %-3s voice level (dBFS) every 10 ms from 46.23 s: ' % t + ' '.join('%.1f' % ev_[si(q)] for q in ts))
    print('      delivered file 60-500 Hz (dBFS):            ' + ' '.join('%.1f' % em_[si(q)] for q in ts))
    # compare with the same dyad position one bar earlier / later for reference
    ts2 = [43.75 + k * 0.01 for k in range(-2, 16)]
    print('      voice level at the matching place of bar 18 (from 43.73 s): ' + ' '.join('%.1f' % ev_[si(q)] for q in ts2))
jdump(R, 's6_ek.json')
