# -*- coding: utf-8 -*-
"""s5: RISKS, part 2 (character). Instrument groups in the delivered domain (theme buried? what else moved?), organ-likeness
(long unmodulated tones with fixed harmonic stacks), mechanical repetition, attack sharpness / percussive edge of the new voice,
unexpected level jumps inside the voice, and a sensitivity test of the click detector."""
from ortak import *
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d

X = {t: load(t) for t in TAKES}
M = {t: X[t].mean(axis=0) for t in TAKES}
R = {t: {} for t in TAKES}
B4 = module('A4')
NOTES = B4.nabiz_notalari()
GRP = {'theme': ['tema_korno', 'tema_yay', 'tema_ust', 'tema_syn'], 'motor': ['motor_arp', 'motor_pno', 'motor_syn', 'motor_ust', 'motor_sol'],
       'pads': ['ped_syn', 'ped_yay', 'ped_korno', 'tiz_syn', 'tiz_yay'], 'bass': ['bas1', 'bas_derin', 'bas_hale'], 'voice': ['nabiz_y', 'nabiz_g'], 'hall': ['islak_salon']}
SEC7 = SECS[:7]
C = {}
print('=== 1) INSTRUMENT GROUPS IN THE DELIVERED DOMAIN (each group passed through the identical linear master chain of its take)')
for t in TAKES:
    x = premaster(t)
    comps = [ssum(t, GRP[g]) for g in GRP]
    mm = master_replica(x, comp=comps)
    res = rms_db(mm['y'] - X[t]) - rms_db(X[t])
    C[t] = dict(zip(GRP, mm['comp']))
    R[t]['groups'] = {g: [seg_loud(kw(C[t][g]), a, b) for (_, a, b) in SEC7] for g in GRP}
    R[t]['group_resid_db'] = res
    del mm, x, comps
    print('  %-3s (replica residual %.1f dB)  K-weighted loudness per section (LUFS): b1 b2-5 b6-9 b10-13 b14-17 b18-21 b22-23' % (t, res))
    for g in GRP:
        print('      %-6s ' % g + ' '.join('%7.1f' % v if v > -100 else '      .' for v in R[t]['groups'][g]))
for (a, b) in [(t, 'A3') for t in TAKES[1:]] + ([('A4g', 'A4')] if 'A4g' in TAKES else []):
    print('  %s minus %s (LU): ' % (a, b))
    for g in GRP:
        if R[b]['groups'][g][3] < -100:
            continue
        print('      %-6s ' % g + ' '.join('%+7.2f' % (u - v) for u, v in zip(R[a]['groups'][g], R[b]['groups'][g])))
print('\n=== 2) IS THE THEME BURIED?  theme (its four stems) minus everything else in the delivered file (LU), three weightings')
TH = {}
THSEC = [('b10-13', 22.5, 32.5), ('b14-17', 32.5, 42.5), ('b18-21', 42.5, 52.5), ('b22-23', 52.5, 57.5), ('b18-23', 42.5, 57.5)]
for t in TAKES:
    th = C[t]['theme']
    rest = X[t] - th
    o = {}
    for lab, f in (('full', lambda z: kw(z)), ('above150', lambda z: kw(bp(z, 150.0, None))), ('500-4000', lambda z: bp(z, 500.0, 4000.0))):
        a_, b_ = f(th), f(rest)
        o[lab] = [seg_loud(a_, t0, t1) - seg_loud(b_, t0, t1) for (_, t0, t1) in THSEC]
    o['theme_minus_voice'] = [seg_loud(kw(th), t0, t1) - seg_loud(kw(C[t]['voice']), t0, t1) for (_, t0, t1) in THSEC] if t != 'A3' else None
    # theme against the voice inside the theme's own range
    TH[t] = o
    R[t]['theme'] = o
    for lab in ('full', 'above150', '500-4000'):
        print('  %-3s %-9s ' % (t, lab) + ' '.join('%s %+6.2f' % (s[0], v) for s, v in zip(THSEC, o[lab])))
    if o['theme_minus_voice']:
        print('  %-3s theme minus the new voice (LU, K-weighted): ' % t + ' '.join('%s %+6.2f' % (s[0], v) for s, v in zip(THSEC, o['theme_minus_voice'])))
for (a, b) in [(t, 'A3') for t in TAKES[1:]] + ([('A4g', 'A4')] if 'A4g' in TAKES else []):
    for lab in ('full', 'above150', '500-4000'):
        print('  %s minus %s %-9s ' % (a, b, lab) + ' '.join('%s %+6.2f' % (s[0], u - v) for s, u, v in zip(THSEC, TH[a][lab], TH[b][lab])))

# ------------------------------------------------------------------ 3) organ-likeness
print('\n=== 3) ORGAN-LIKENESS: partials that stay put (a spectral peak present in >= 95 %% of the frames of a 2 s window, level range < 2 dB)')
print('    and whether >= 4 of them form one harmonic stack (integer multiples of a common fundamental). STFT 8192 / 2048, 40 Hz - 5 kHz.')


def steady(m, t_end=N / SR):
    n, hop = 8192, 2048
    f, t, Z = ss.stft(m, SR, window='hann', nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    k0, k1 = np.searchsorted(f, 40.0), np.searchsorted(f, 5000.0)
    L = 20 * np.log10(np.abs(Z[k0:k1]) + 1e-12)
    fr = f[k0:k1]
    pk = np.zeros_like(L, dtype=bool)
    pk[1:-1] = (L[1:-1] > L[:-2]) & (L[1:-1] >= L[2:]) & (L[1:-1] > L.max(axis=0)[None, :] - 45.0)
    pk2 = pk | np.roll(pk, 1, axis=0) | np.roll(pk, -1, axis=0)          # +-1 bin tolerance
    W = 47
    pres = uniform_filter1d(pk2.astype(float), size=W, axis=1, mode='constant')
    rng = maximum_filter1d(L, size=W, axis=1, mode='nearest') - minimum_filter1d(L, size=W, axis=1, mode='nearest')
    st = (pres >= 0.95) & (rng < 2.0) & pk
    nst = np.zeros(len(t), dtype=int)
    stack = np.zeros(len(t), dtype=int)
    for q in range(len(t)):
        fs_ = fr[st[:, q]]
        if len(fs_) == 0:
            continue
        # merge adjacent bins
        fm = [fs_[0]]
        for v in fs_[1:]:
            if v - fm[-1] > 12.0:
                fm.append(v)
        fm = np.array(fm)
        nst[q] = len(fm)
        best = 1
        for f0 in fm[:8]:
            for div in (1, 2):
                b0 = f0 / div
                if b0 < 30:
                    continue
                h = fm / b0
                best = max(best, int(np.sum(np.abs(h - np.round(h)) * b0 < 9.0)))
        stack[q] = best
    return t, nst, stack


for t in TAKES:
    tt, nst, stack = steady(M[t])
    dt = tt[1] - tt[0]
    o = {}
    for (lab, a, b) in [('montage 0-57.5', 0.0, 57.5), ('b1-9', 0.0, 22.5), ('b10-17', 22.5, 42.5), ('b18-23', 42.5, 57.5), ('arrival 57.5-60', 57.5, 60.0), ('cards+logo 60-71.5', 60.0, 71.5)]:
        k = (tt >= a + 1.0) & (tt < b - 1.0 + 1e-9) if b - a > 2.5 else (tt >= a + 0.3) & (tt < b)
        o[lab] = dict(steady_any_s=float(np.sum(nst[k] >= 1) * dt), stack3_s=float(np.sum(stack[k] >= 3) * dt), stack4_s=float(np.sum(stack[k] >= 4) * dt), max_steady=int(nst[k].max() if k.any() else 0),
                      max_stack=int(stack[k].max() if k.any() else 0), mean_steady=float(nst[k].mean() if k.any() else 0))
    R[t]['organ'] = o
    print('  %-3s ' % t + ' | '.join('%s: steady partials mean %.1f max %d, stack>=3 %.1f s, stack>=4 %.1f s (largest stack %d)' % (lab, v['mean_steady'], v['max_steady'], v['stack3_s'], v['stack4_s'], v['max_stack']) for lab, v in o.items()))
for t in TAKES[1:]:
    v = C[t]['voice'].mean(axis=0)
    tt, nst, stack = steady(v)
    k = tt < 57.5
    dt = tt[1] - tt[0]
    R[t]['organ_voice'] = dict(steady_any_s=float(np.sum(nst[k] >= 1) * dt), stack3_s=float(np.sum(stack[k] >= 3) * dt), stack4_s=float(np.sum(stack[k] >= 4) * dt))
    # decay inside each note: level 60-110 ms after the start against the level in the last fifth of the note (before its release)
    e = 20 * np.log10(np.maximum(env(v, 60.0), 1e-9))
    rows = []
    for nt in NOTES:
        t0, n = nt['t0'], nt['n']
        if n < 0.28 * SR:
            continue
        early = e[t0 + int(0.06 * SR):t0 + int(0.11 * SR)].mean()
        late = e[t0 + int(0.75 * n):t0 + int(0.92 * n) - int(0.025 * SR)].mean()
        rows.append((nt['no'], n / SR, early - late))
    rows = np.array(rows)
    o = {}
    for (lab, a, b) in TIERS:
        k2 = (rows[:, 0] >= a) & (rows[:, 0] <= b)
        if k2.any():
            o[lab] = (float(np.median(rows[k2, 2])), float(rows[k2, 2].min()), float(np.median(rows[k2, 1])))
    R[t]['voice_decay'] = o
    print('  %-3s the voice alone: seconds with a steady partial %.1f, with a steady stack >= 3: %.1f, >= 4: %.1f (of 57.5 s)' % (t, R[t]['organ_voice']['steady_any_s'], R[t]['organ_voice']['stack3_s'], R[t]['organ_voice']['stack4_s']))
    print('      level fall inside each note (60-110 ms after the start -> last fifth), median dB (smallest; note length s): ' + ' | '.join('%s %.1f (%.1f; %.2f s)' % (lab, v_[0], v_[1], v_[2]) for lab, v_ in o.items()))

# ------------------------------------------------------------------ 4) mechanical repetition
print('\n=== 4) MECHANICAL REPETITION')
sc = {no: B4.NABIZ[no][1] for no in B4.NABIZ}
same = [(no, no + 1) for no in range(1, 23) if sc[no].replace('+', ' ').split() == sc[no + 1].replace('+', ' ').split() or sorted(sc[no].split()) == sorted(sc[no + 1].split()) and sc[no] == sc[no + 1]]
ident = [(no, no + 1) for no in range(1, 23) if sc[no] == sc[no + 1] or (set(sc[no].replace('+', ' ').split()) == set(sc[no + 1].replace('+', ' ').split()) and len(sc[no].split()) == len(sc[no + 1].split()) and
                                                                         [s_.replace('+', ' ').split()[0][:-1] for s_ in sc[no].split()] == [s_.replace('+', ' ').split()[0][:-1] for s_ in sc[no + 1].split()])]
print('  score of the voice: consecutive bars with the same note pattern: %s ; distinct bar patterns: %d of 23' % (ident, len(set(sc.values()))))
for t in TAKES[1:]:
    v = C[t]['voice'].mean(axis=0)
    lev = []
    for nt in NOTES:
        t0 = nt['t0']
        lev.append((nt['no'], nt['vurus'], rms_db(v[t0:t0 + int(0.08 * SR)]), float(db20(np.abs(v[t0:t0 + int(0.08 * SR)]).max()))))
    lev = np.array(lev)
    o = {}
    for (lab, a, b) in TIERS[3:]:
        k = (lev[:, 0] >= a) & (lev[:, 0] <= b)
        on = k & (lev[:, 1] == np.floor(lev[:, 1]))
        off = k & (lev[:, 1] != np.floor(lev[:, 1]))
        down = k & (lev[:, 1] == 0)
        spread = np.mean([lev[lev[:, 0] == no, 2].max() - lev[lev[:, 0] == no, 2].min() for no in range(a, b + 1)])
        o[lab] = dict(on_minus_off=float(np.median(lev[on, 2]) - np.median(lev[off, 2])) if off.any() else None, down_minus_rest=float(np.median(lev[down, 2]) - np.median(lev[k & ~down, 2])),
                      spread=float(spread), std=float(np.std(lev[k, 2])))
    R[t]['accent'] = o
    print('  %-3s voice note levels (first 80 ms, delivered domain): ' % t + ' | '.join('%s on-beat minus off-beat %s dB, downbeat minus other notes %+.1f dB, spread inside a bar %.1f dB' % (
        lab, ('%+.1f' % v_['on_minus_off']) if v_['on_minus_off'] is not None else 'n/a', v_['down_minus_rest'], v_['spread']) for lab, v_ in o.items()))
    # bar-to-bar similarity of the voice envelope
    e = np.sqrt(uniform_filter1d(v * v, size=480))[::240]
    nb_ = BAR // 240
    cs = []
    for no in range(2, 23):
        a_, b_ = e[(no - 1) * nb_:no * nb_], e[no * nb_:(no + 1) * nb_]
        cs.append(float(np.dot(a_ - a_.mean(), b_ - b_.mean()) / np.sqrt(np.sum((a_ - a_.mean()) ** 2) * np.sum((b_ - b_.mean()) ** 2) + 1e-30)))
    R[t]['voice_bar_corr'] = cs
    print('      envelope correlation of the voice between each bar and the next (bars 2..22): ' + ' '.join('%.2f' % c for c in cs) + '   ; pairs above 0.95: %d' % sum(1 for c in cs if c > 0.95))
print('  delivered files: similarity of the onset pattern (100 Hz - 6 kHz flux) between each bar and the next; mean over bars 6-13 | 14-17 | 18-22')
for t in TAKES:
    y = bp(M[t], 100.0, 6000.0)
    n_, hop = 1024, 240
    f, tq, Z = ss.stft(y, SR, window='hann', nperseg=n_, noverlap=n_ - hop, boundary=None, padded=False)
    Sg = np.log1p(300 * np.abs(Z))
    fl = np.maximum(Sg[:, 1:] - Sg[:, :-1], 0).sum(axis=0)
    nb_ = BAR // hop
    cs = []
    for no in range(1, 23):
        a_, b_ = fl[(no - 1) * nb_:no * nb_], fl[no * nb_:(no + 1) * nb_]
        cs.append(float(np.dot(a_ - a_.mean(), b_ - b_.mean()) / np.sqrt(np.sum((a_ - a_.mean()) ** 2) * np.sum((b_ - b_.mean()) ** 2) + 1e-30)))
    R[t]['mix_bar_corr'] = cs
    print('    %-3s %.3f | %.3f | %.3f    per bar pair 14..22: %s' % (t, np.mean(cs[5:13]), np.mean(cs[13:17]), np.mean(cs[17:22]), ' '.join('%.2f' % c for c in cs[13:22])))

# ------------------------------------------------------------------ 5) attack sharpness / percussive edge of the voice
print('\n=== 5) ATTACK OF THE NEW VOICE (delivered domain): rise time, peak against its own body, and what it adds above 1 kHz at each note start')
for t in TAKES[1:]:
    v = C[t]['voice'].mean(axis=0)
    wo = M[t] - v
    hv1, hw1 = bp(v, 1000.0, 4000.0), bp(wo, 1000.0, 4000.0)
    hv2, hw2 = bp(v, 2000.0, 6000.0), bp(wo, 2000.0, 6000.0)
    e = env(v, 150.0)
    rows = []
    for nt in NOTES:
        t0, n = nt['t0'], nt['n']
        seg = e[t0:t0 + min(n, int(0.12 * SR))]
        im = int(np.argmax(seg))
        i10, i90 = int(np.argmax(seg > 0.1 * seg[im])), int(np.argmax(seg > 0.9 * seg[im]))
        w = slice(t0, t0 + int(0.04 * SR))
        body = rms_db(v[t0 + int(0.08 * SR):t0 + max(int(0.09 * SR), min(n, int(0.20 * SR)))]) if n > 0.1 * SR else np.nan
        rows.append((nt['no'], (i90 - i10) / 48.0, float(db20(np.abs(v[t0:t0 + int(0.06 * SR)]).max())) - rms_db(v[t0:t0 + n]), rms_db(v[t0 + int(0.005 * SR):t0 + int(0.045 * SR)]) - body,
                     rms_db(hv1[w]) - rms_db(hw1[w]), rms_db(hv2[w]) - rms_db(hw2[w]), rms_db(hv1[w]), float(db20(np.abs(v[t0:t0 + int(0.06 * SR)]).max()))))
    rows = np.array(rows)
    o = {}
    for (lab, a, b) in TIERS:
        k = (rows[:, 0] >= a) & (rows[:, 0] <= b)
        o[lab] = dict(rise_ms=float(np.median(rows[k, 1])), rise_min=float(rows[k, 1].min()), crest=float(np.median(rows[k, 2])), bite_vs_body=float(np.nanmedian(rows[k, 3])), v_minus_rest_1_4k=float(np.median(rows[k, 4])),
                      v_minus_rest_2_6k=float(np.median(rows[k, 5])), peak_max=float(rows[k, 7].max()))
    R[t]['attack'] = o
    print('  %-3s' % t)
    for lab, v_ in o.items():
        print('      %-7s rise 10-90 %% median %.1f ms (shortest %.1f) | note peak minus note RMS %.1f dB | first 40 ms minus the 80-200 ms body %+.1f dB | voice minus rest in the first 40 ms: 1-4 kHz %+.1f dB, 2-6 kHz %+.1f dB | highest voice peak %.1f dBFS'
              % (lab, v_['rise_ms'], v_['rise_min'], v_['crest'], v_['bite_vs_body'], v_['v_minus_rest_1_4k'], v_['v_minus_rest_2_6k'], v_['peak_max']))
    # the voice against the file's peaks: how much of the loudest samples is the voice
    a = np.abs(X[t]).max(axis=0)
    top = np.argsort(a[:si(57.5)])[-2000:]
    R[t]['voice_share_at_peaks_db'] = float(np.median(db20(np.abs(C[t]['voice'][:, top]).max(axis=0)) - db20(a[top])))
    print('      at the 2000 loudest montage samples of the file the voice alone is %.1f dB below the file sample (median)' % R[t]['voice_share_at_peaks_db'])
    # unexpected jumps: level rises >= 4 dB within 12 ms that are not at a scored start
    el = 20 * np.log10(np.maximum(env(v, 100.0)[::48], 1e-8))
    d12 = el[12:] - el[:-12]
    td = (np.arange(len(d12)) + 12) / 1000.0
    pk, _ = ss.find_peaks(d12, height=4.0, distance=60)
    t_sc = np.array([nt['t0'] / SR for nt in NOTES])
    ex = [(round(float(td[i]), 3), round(float(d12[i]), 1), round(float(el[i + 12] - el[int(np.argmin(np.abs(td - t_sc[np.argmin(np.abs(t_sc - td[i]))]))) + 60:][:60].max()), 1) if False else round(float(el[i + 12] - el.max()), 1))
          for i in pk if td[i] > 2.5 and td[i] < 57.45 and np.min(np.abs(t_sc - td[i])) > 0.03]
    R[t]['voice_extra_rises'] = ex
    print('      level rises >= 4 dB / 12 ms inside the voice away from any scored start, after bar 1 (time s, rise dB, level re the voice maximum dB): %s' % ex)

# ------------------------------------------------------------------ 6) sensitivity of the click detector of s4
print('\n=== 6) SENSITIVITY TEST of click detector A (s4): steps of known size injected into a copy of the audio in memory')
rng = np.random.default_rng(7)
t = TAKES[-1]
pos = (rng.uniform(3.0, 57.0, 40) * SR).astype(int)
for stepdb in (-66.0, -60.0, -54.0, -48.0, -40.0):
    y = X[t][0].copy()
    for p in pos:
        y[p:] += 10 ** (stepdb / 20.0) * (1 if p % 2 else -1)
    d2 = np.zeros(N)
    d2[1:-1] = y[2:] - 2 * y[1:-1] + y[:-2]
    loc = np.sqrt(uniform_filter1d(d2 * d2, size=1920, mode='nearest'))
    z = np.abs(d2) / (loc + 1e-9)
    hit = sum(1 for p in pos if np.any((z[p - 3:p + 3] > 9.0) & (np.abs(d2[p - 3:p + 3]) > 10 ** (-66 / 20.0))))
    print('  step of %.0f dBFS at 40 random places between 3 and 57 s of %s: %d of 40 found' % (stepdb, t, hit))
    R[t]['click_test_%d' % int(stepdb)] = hit
jdump(R, 's5_karakter.json')
