# -*- coding: utf-8 -*-
"""s8: last checks and the summary numbers. (1) organ-likeness again with a 1 s window (a 1.5 s held arrival chord cannot be 'steady
for 2 s'); (2) bar loudness of A4g against A4 and of both against A3; (3) compact summary read back from the result files."""
from ortak import *
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d
X = {t: load(t) for t in TAKES}
M = {t: X[t].mean(axis=0) for t in TAKES}
R = {}
print('=== 1) steady partials, 1 s window (peak present in >= 95 %% of frames, level range < 1.5 dB), STFT 4096 / 1024, 40 Hz - 5 kHz')


def steady(m, W=47, rngdb=1.5, n=4096, hop=1024):
    f, t, Z = ss.stft(m, SR, window='hann', nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    k0, k1 = np.searchsorted(f, 40.0), np.searchsorted(f, 5000.0)
    L = 20 * np.log10(np.abs(Z[k0:k1]) + 1e-12)
    fr = f[k0:k1]
    pk = np.zeros_like(L, dtype=bool)
    pk[1:-1] = (L[1:-1] > L[:-2]) & (L[1:-1] >= L[2:]) & (L[1:-1] > L.max(axis=0)[None, :] - 45.0)
    pk2 = pk | np.roll(pk, 1, axis=0) | np.roll(pk, -1, axis=0)
    pres = uniform_filter1d(pk2.astype(float), size=W, axis=1, mode='constant')
    rng = maximum_filter1d(L, size=W, axis=1, mode='nearest') - minimum_filter1d(L, size=W, axis=1, mode='nearest')
    st = (pres >= 0.95) & (rng < rngdb) & pk
    nst, stack = np.zeros(len(t), dtype=int), np.zeros(len(t), dtype=int)
    for q in range(len(t)):
        fs_ = fr[st[:, q]]
        if len(fs_) == 0:
            continue
        fm = [fs_[0]]
        for v in fs_[1:]:
            if v - fm[-1] > 24.0:
                fm.append(v)
        fm = np.array(fm)
        nst[q] = len(fm)
        best = 1
        for f0 in fm[:8]:
            for div in (1, 2):
                b0 = f0 / div
                if b0 >= 30:
                    h = fm / b0
                    best = max(best, int(np.sum(np.abs(h - np.round(h)) * b0 < 14.0)))
        stack[q] = best
    return t, nst, stack


for t in TAKES:
    tt, nst, stack = steady(M[t])
    dt = tt[1] - tt[0]
    o = {}
    for (lab, a, b) in [('montage 0.5-57', 0.5, 57.0), ('arrival 58.0-59.0 (window centres)', 58.0, 59.0), ('cards 60.5-64', 60.5, 64.0), ('logo + final 65.5-71', 65.5, 71.0)]:
        k = (tt >= a) & (tt <= b)
        o[lab] = dict(any_s=float(np.sum(nst[k] >= 1) * dt), stack3_s=float(np.sum(stack[k] >= 3) * dt), stack4_s=float(np.sum(stack[k] >= 4) * dt), max_n=int(nst[k].max()), max_stack=int(stack[k].max()))
    R[t] = dict(organ1s=o)
    print('  %-3s ' % t + ' | '.join('%s: with a steady partial %.1f s, stack>=3 %.1f s, stack>=4 %.1f s, most steady partials at once %d (largest stack %d)' % (lab, v['any_s'], v['stack3_s'], v['stack4_s'], v['max_n'], v['max_stack'])
                                      for lab, v in o.items()))
# the arrival chord: level fluctuation of its strongest partials while held (57.7-58.9 s)
print('  arrival chord while held (57.7-58.9 s): the five strongest partials, level range over the hold (dB)')
for t in TAKES:
    f, tq, Z = ss.stft(M[t][si(57.6):si(59.0)], SR, window='hann', nperseg=4096, noverlap=4096 - 512, boundary=None, padded=False)
    L = 20 * np.log10(np.abs(Z) + 1e-12)
    k = (f > 60) & (f < 5000)
    mean = L[k].mean(axis=1)
    idx = np.where(k)[0]
    pk = [i for i in range(1, len(mean) - 1) if mean[i] > mean[i - 1] and mean[i] >= mean[i + 1]]
    pk = sorted(pk, key=lambda i: -mean[i])[:5]
    print('    %-3s ' % t + ' | '.join('%.0f Hz: range %.1f dB, slope %.1f dB/s' % (f[idx[i]], L[idx[i]].max() - L[idx[i]].min(), np.polyfit(tq, L[idx[i]], 1)[0]) for i in sorted(pk)))
print('\n=== 2) bar loudness')
KW = {t: kw(X[t]) for t in TAKES}
BL = {t: np.array([seg_loud(KW[t], bar_t(n), bar_t(n + 1)) for n in range(1, 24)]) for t in TAKES}
for t in TAKES[1:]:
    d = BL[t] - BL['A3']
    print('  %s minus A3, bars 1-23: %s  (largest %+.2f at bar %d)' % (t, ' '.join('%+.2f' % v for v in d), d[np.argmax(np.abs(d))], np.argmax(np.abs(d)) + 1))
    R[t]['bar_minus_A3'] = d
if 'A4g' in TAKES:
    d = BL['A4g'] - BL['A4']
    print('  A4g minus A4: %s  (range %+.3f .. %+.3f)' % (' '.join('%+.2f' % v for v in d), d.min(), d.max()))
    R['A4g']['bar_minus_A4'] = d
for t in TAKES:
    r_ = BL[t]
    print('  %-3s rise bars 2-5 -> bars 20-23: %.2f LU ; largest bar-to-bar fall %.2f LU ; steps > 1.5 LU at bars %s' % (
        t, seg_loud(KW[t], 47.5, 57.5) - seg_loud(KW[t], 2.5, 12.5), -min(0.0, np.diff(r_).min()), [(i + 2, round(float(v), 2)) for i, v in enumerate(np.diff(r_)) if v > 1.5]))
print('\n=== 3) summary from the result files')
S3 = json.load(open(OUT + 's3_bas.json'))
for t in TAKES[1:]:
    T = S3[t]['tiers']
    print('  %s voice minus rest, full band (LU): %s' % (t, ' '.join('%s %+.1f' % (q['tier'], q['voice_lufs'] - q['rest_lufs']) for q in T)))
    print('  %s voice loudness growth: bar 1 -> bars 22-23 %+.1f LU ; bars 2-5 -> bars 22-23 %+.1f LU' % (t, T[-1]['voice_lufs'] - T[0]['voice_lufs'], T[-1]['voice_lufs'] - T[1]['voice_lufs']))
    ph = S3[t]['phone']
    print('  %s phone-band onset gain medians (dB): %s | makers\' groups: %s' % (t, ' '.join('%s %+.2f' % (k[0], ph[k[0]]['gain_med']) for k in TIERS), ' '.join('%s %+.2f' % (g, ph[g]['gain_med']) for g in ('b2-9', 'b10-17', 'b18-21', 'b22-23'))))
    n3 = [q for q in S3[t]['notes']]
    for thr in (1.0, 3.0):
        print('  %s notes with onset gain >= %.0f dB: %d of %d ; first bar in which at least half the notes reach it: %s' % (
            t, thr, sum(1 for q in n3 if q['gain'] >= thr), len(n3), next((no for no in range(1, 24) if np.mean([q['gain'] >= thr for q in n3 if q['no'] == no]) >= 0.5), None)))
    print('  %s first bar from which EVERY later bar has a phone-band with-minus-without of >= 0.5 dB: %s ; >= 1 dB: %s' % (
        t, next((no for no in range(1, 24) if all(b['add_phone'] >= 0.5 for b in S3[t]['bars'][no - 1:])), None), next((no for no in range(1, 24) if all(b['add_phone'] >= 1.0 for b in S3[t]['bars'][no - 1:])), None)))
jdump(R, 's8_son.json')
