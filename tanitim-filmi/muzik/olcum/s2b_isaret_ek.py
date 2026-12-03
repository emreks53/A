# -*- coding: utf-8 -*-
"""s2b: follow-up on s2. (1) Are the card / logo STEMS the same in all takes? (2) Where does the spectrum under the cards differ from A3
and what causes it? (3) What are the flux detections after the arrival: new note starts or the arrival chord's own shape?"""
from ortak import *
X = {t: load(t) for t in TAKES}
M = {t: X[t].mean(axis=0) for t in TAKES}
R = {}
print('=== (1) card / logo stems, pre-master: difference to A3 (dB re the A3 stem RMS in its active window; -inf = identical)')
for tk in [t for t in TAKES if t != 'A3']:
    for nm, t0, t1 in (('kart', 59.9, 64.5), ('islak_kart', 59.9, 66.0), ('logo', 64.9, 71.5), ('logo_akor', 67.4, 71.5), ('islak_logo', 64.9, 71.5)):
        a = np.asarray(stems(tk)[nm][:, si(t0):si(t1)], dtype=np.float64)
        b = np.asarray(stems('A3')[nm][:, si(t0):si(t1)], dtype=np.float64)
        g = np.sum(a * b) / np.sum(b * b)
        res = a - g * b
        print('  %-3s %-10s gain re A3 %+6.3f dB ; residual after gain match %7.1f dB re stem' % (tk, nm, db20(g), rms_db(res) - rms_db(b)))
        R['%s_%s' % (tk, nm)] = dict(gain_db=float(db20(g)), resid_db=rms_db(res) - rms_db(b))
print('\n=== (2) cards window 60-64 s: 1/3-octave levels (dB re strongest A3 band), delivered files; and the arrival chord tail under the cards (stems)')
fc = np.array(third_octaves(25.0, 16000.0))
L = {t: third_levels(X[t], 60.0, 64.0) for t in TAKES}
ref = L['A3'].max()
print('   fc Hz : ' + ' '.join('%6.0f' % c for c in fc))
for t in TAKES:
    print('   %-5s : ' % t + ' '.join('%6.1f' % (v - ref) for v in L[t]))
for t in TAKES[1:]:
    print('   %s-A3: ' % t + ' '.join('%+6.1f' % v for v in (L[t] - L['A3'])))
R['cards_third'] = dict(fc=fc, **{t: L[t] - ref for t in TAKES})
for tk in TAKES:
    S = stems(tk)
    tail = ssum(tk, [n for n in S if n.startswith('varis')] + ['islak_uzun'])
    card = ssum(tk, ['kart', 'islak_kart'])
    print('  %-3s pre-master, 60-64 s: card tones + their hall %6.1f dB RMS | arrival chord tail (arrival stems + long hall) %6.1f dB | tail band levels %s'
          % (tk, rms_db(card[:, si(60):si(64)]), rms_db(tail[:, si(60):si(64)]), ' '.join('%s %.1f' % (l, v) for l, v in zip(BAND_LAB, band_levels(tail, 60.0, 64.0)))))
    print('      card tones band levels %s' % ' '.join('%s %.1f' % (l, v) for l, v in zip(BAND_LAB, band_levels(card, 60.0, 64.0))))
# windows right at the card words (first 0.6 s of each): level and bands vs A3
print('  first 0.6 s after each card cue, delivered: loudness and band differences to A3')
KW = {t: kw(X[t]) for t in TAKES}
for tk in TAKES[1:]:
    for tc in (60.0, 61.25, 62.5):
        d = [a - b for a, b in zip(band_levels(X[tk], tc, tc + 0.6, ), band_levels(X['A3'], tc, tc + 0.6))]
        print('    %-3s %.2f s: loudness %+5.2f LU | %s' % (tk, tc, seg_loud(KW[tk], tc, tc + 0.6) - seg_loud(KW['A3'], tc, tc + 0.6), ' '.join('%s %+.1f' % (l, v) for l, v in zip(BAND_LAB, d))))
print('\n=== (3) after the arrival: flux detections and what the arrival stems do')
for tk in TAKES:
    y = bp(M[tk], 100.0, 6000.0)
    n, hop = 1024, 96
    f, t, Z = ss.stft(y, SR, window='hann', nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    Sg = np.log1p(300 * np.abs(Z))
    fl = np.maximum(Sg[:, 1:] - Sg[:, :-1], 0).sum(axis=0)
    tf = t[1:]
    k = (tf > 47.5) & (tf < 57.4)
    thr, med = np.percentile(fl[k], 90), np.median(fl[k])
    pk, _ = ss.find_peaks(fl, height=thr, distance=int(0.1 * SR / hop))
    sel = [(round(float(tf[i]), 3), round(float(fl[i] / thr), 2)) for i in pk if 57.62 <= tf[i] < 59.95]
    mx = np.max(fl[(tf > 52.5) & (tf < 57.45)]) / thr
    print('  %-3s threshold = 90th percentile of bars 20-23; strongest montage peak %.1f x threshold; detections after 57.62 s (time, height / threshold): %s' % (tk, mx, sel))
    # absolute comparison: same absolute threshold for all takes (A3's)
    if tk == 'A3':
        thrA = thr
    pk2, _ = ss.find_peaks(fl, height=thrA, distance=int(0.1 * SR / hop))
    print('      with A3\'s absolute threshold: %d detections in 57.62-59.95 s, %d in 52.5-57.45 s' % (int(np.sum((tf[pk2] >= 57.62) & (tf[pk2] < 59.95))), int(np.sum((tf[pk2] >= 52.5) & (tf[pk2] < 57.45)))))
    S = stems(tk)
    ar = ssum(tk, [n_ for n_ in S if n_.startswith('varis')]).mean(axis=0)
    e = 20 * np.log10(env(ar, 60.0)[::48] + 1e-9)
    d50 = e[50:] - e[:-50]
    tt = (np.arange(len(d50)) + 50) / 1000.0
    kk = (tt > 57.65) & (tt < 59.95)
    print('      arrival stems (sum): largest level RISE over 50 ms between 57.65 and 59.95 s: %+.2f dB at %.3f s ; largest fall %+.2f dB at %.3f s ; level 57.6 / 58.0 / 58.5 / 59.0 / 59.5 s: %s dB'
          % (d50[kk].max(), tt[kk][d50[kk].argmax()], d50[kk].min(), tt[kk][d50[kk].argmin()], ' '.join('%.1f' % e[int(v * 1000)] for v in (57.6, 58.0, 58.5, 59.0, 59.5))))
    # per arrival stem: any onset later than 57.6 s?
    late = []
    for n_ in [q for q in S if q.startswith('varis')]:
        m_ = np.asarray(S[n_], dtype=np.float64).mean(axis=0)
        if np.abs(m_).max() < 1e-6:
            continue
        ee = 20 * np.log10(env(m_, 60.0)[::48] + 1e-9)
        dd = ee[50:] - ee[:-50]
        k2 = (tt > 57.65) & (tt < 59.95) & (ee[50:] > ee.max() - 30)
        if k2.any() and dd[k2].max() > 3.0:
            late.append((n_, round(float(dd[k2].max()), 1), round(float(tt[k2][dd[k2].argmax()]), 3)))
    print('      arrival stems with a level rise > 3 dB / 50 ms after 57.65 s (while within 30 dB of their peak): %s' % (late if late else 'none'))
jdump(R, 's2b_isaret_ek.json')
