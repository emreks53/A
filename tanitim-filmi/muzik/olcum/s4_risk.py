# -*- coding: utf-8 -*-
"""s4: RISKS against the client's constraints, part 1 (delivered files; A3 measured with the same code as the baseline):
harshness (2-6 kHz share, two roughness estimators), boom / mud (20-60, 60-250, 250-500 Hz shares), limiter activity and pumping,
clicks / discontinuities over the whole file, and whether the arrival is still the biggest moment."""
from ortak import *
from scipy.ndimage import uniform_filter1d, median_filter

X = {t: load(t) for t in TAKES}
M = {t: X[t].mean(axis=0) for t in TAKES}
KW = {t: kw(X[t]) for t in TAKES}
R = {t: {} for t in TAKES}
NOTES = module('A4').nabiz_notalari()
T_ON = np.array(sorted(set(nt['t0'] for nt in NOTES)))


def ratio_line(vals, a, b, fmt='%.2f'):
    return ' '.join(('%s x' + fmt) % (s[0], vals[a][i] / vals[b][i]) for i, s in enumerate(SECS))


# ------------------------------------------------------------------ 1) spectrum shares
print('=== 1) BAND SHARES of the delivered file (%% of energy above 20 Hz), per section')
SH = {t: [shares(X[t], t0, t1) for (_, t0, t1) in SECS] for t in TAKES}
for bi, lab in enumerate(BAND_LAB):
    for t in TAKES:
        print('  %-7s %-3s ' % (lab, t) + ' '.join('%s %5.2f' % (s[0], 100 * SH[t][i][bi]) for i, s in enumerate(SECS)))
for t in TAKES:
    R[t]['shares'] = SH[t]
    bars = [shares(X[t], bar_t(n), bar_t(n + 1)) for n in range(1, 24)]
    R[t]['bar_shares'] = bars
    print('  %-3s per bar 2-6 kHz share: max %.2f %% (bar %d) ; 60-250 Hz share: max %.1f %% (bar %d) ; 20-60 Hz share: max %.1f %% (bar %d)'
          % (t, 100 * max(b[5] for b in bars), int(np.argmax([b[5] for b in bars])) + 1, 100 * max(b[1] for b in bars), int(np.argmax([b[1] for b in bars])) + 1,
             100 * max(b[0] for b in bars), int(np.argmax([b[0] for b in bars])) + 1))
print('  absolute band levels (dBFS RMS in band), bars 18-23 (42.5-57.5 s): ')
for t in TAKES:
    R[t]['bands_b18_23'] = band_levels(X[t], 42.5, 57.5)
    print('    %-3s ' % t + ' '.join('%s %.1f' % (l, v) for l, v in zip(BAND_LAB, R[t]['bands_b18_23'])))
cen = {t: [centroid(X[t], bar_t(n), bar_t(n + 1)) for n in range(1, 24)] for t in TAKES}
for t in TAKES:
    R[t]['centroid_bar'] = cen[t]
    print('  %-3s spectral centroid per bar (Hz): ' % t + ' '.join('%4.0f' % v for v in cen[t]))

# ------------------------------------------------------------------ 2) roughness, two estimators


def rough_peaks(m, n=4096, hop=2048, npk=40, fmin=25.0, fmax=8000.0):
    """Estimator P: Plomp-Levelt (Sethares parametrisation) dissonance over the strongest spectral peaks of each frame, divided by the
    sum of peak amplitudes (level independent)."""
    f, t, Z = ss.stft(m, SR, window='hann', nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    A = np.abs(Z)
    k0, k1 = np.searchsorted(f, fmin), np.searchsorted(f, fmax)
    out = np.zeros(A.shape[1])
    for q in range(A.shape[1]):
        s = A[k0:k1, q]
        pk = np.where((s[1:-1] > s[:-2]) & (s[1:-1] >= s[2:]))[0] + 1
        if len(pk) < 2:
            continue
        pk = pk[np.argsort(s[pk])[::-1][:npk]]
        a = s[pk]
        keep = a > a.max() * 10 ** (-50 / 20.0)
        fr, a = f[k0 + pk[keep]], a[keep]
        i, j = np.triu_indices(len(fr), 1)
        f1, f2 = np.minimum(fr[i], fr[j]), np.maximum(fr[i], fr[j])
        sc = 0.24 / (0.0207 * f1 + 18.96)
        d = f2 - f1
        out[q] = np.sum(np.minimum(a[i], a[j]) * (np.exp(-3.51 * sc * d) - np.exp(-5.75 * sc * d))) / a.sum()
    return t, out


def rough_env(m):
    """Estimator E: envelope fluctuation. 1/3-octave bands 125 Hz - 4 kHz; in each, the 20-150 Hz fluctuation of the Hilbert envelope
    relative to its mean (modulation depth), per 0.5 s frame; bands weighted by their share of the frame energy."""
    fcs = third_octaves(125.0, 4000.0)
    fr = int(0.5 * SR)
    nf = len(m) // fr
    num, den = np.zeros(nf), np.zeros(nf)
    mb = ss.butter(2, [20.0, 150.0], 'band', fs=SR, output='sos')
    for c in fcs:
        b = bp(m, c * 2 ** (-1 / 6.0), c * 2 ** (1 / 6.0), 3)
        e = np.abs(ss.hilbert(b))
        ef = ss.sosfiltfilt(mb, e)
        e2 = e[:nf * fr].reshape(nf, fr)
        ef2 = ef[:nf * fr].reshape(nf, fr)
        depth = np.sqrt((ef2 ** 2).mean(axis=1)) / (e2.mean(axis=1) + 1e-12)
        w = (b[:nf * fr].reshape(nf, fr) ** 2).mean(axis=1)
        num += depth * w
        den += w
    return (np.arange(nf) + 0.5) * 0.5, num / (den + 1e-30)


print('\n=== 2) ROUGHNESS (two independent estimators; ratios are what matters, absolute values have no unit)')
RP, RE = {}, {}
for t in TAKES:
    tp_, rp_ = rough_peaks(M[t])
    te_, re_ = rough_env(M[t])
    RP[t] = [float(rp_[(tp_ >= a) & (tp_ < b)].mean()) for (_, a, b) in SECS]
    RE[t] = [float(re_[(te_ >= a) & (te_ < b)].mean()) for (_, a, b) in SECS]
    R[t]['rough_peaks_sec'], R[t]['rough_env_sec'] = RP[t], RE[t]
    R[t]['rough_peaks_bar'] = [float(rp_[(tp_ >= bar_t(n)) & (tp_ < bar_t(n + 1))].mean()) for n in range(1, 24)]
    R[t]['rough_env_bar'] = [float(re_[(te_ >= bar_t(n)) & (te_ < bar_t(n + 1))].mean()) for n in range(1, 24)]
    print('  %-3s estimator P per section: ' % t + ' '.join('%s %.4f' % (s[0], v) for s, v in zip(SECS, RP[t])))
    print('  %-3s estimator E per section: ' % t + ' '.join('%s %.4f' % (s[0], v) for s, v in zip(SECS, RE[t])))
for (a, b) in [(t, 'A3') for t in TAKES[1:]] + ([('A4g', 'A4')] if 'A4g' in TAKES else []):
    print('  %s / %s  P: ' % (a, b) + ratio_line(RP, a, b))
    print('  %s / %s  E: ' % (a, b) + ratio_line(RE, a, b))
    pb = np.array(R[a]['rough_peaks_bar']) / np.array(R[b]['rough_peaks_bar'])
    eb = np.array(R[a]['rough_env_bar']) / np.array(R[b]['rough_env_bar'])
    R[a]['rough_bar_ratio_vs_' + b] = dict(P=pb.tolist(), E=eb.tolist())
    print('  %s / %s  per bar P: %s   (max x%.2f at bar %d)' % (a, b, ' '.join('%.2f' % v for v in pb), pb.max(), pb.argmax() + 1))
    print('  %s / %s  per bar E: %s   (max x%.2f at bar %d)' % (a, b, ' '.join('%.2f' % v for v in eb), eb.max(), eb.argmax() + 1))

# ------------------------------------------------------------------ 3) limiter
print('\n=== 3) LIMITER (gain curve from my replica of the master chain; the replica reproduces each delivered file to 1 LSB)')
for t in TAKES:
    p = OUT + 'render_%s/_sinir_egri.npy' % t
    if os.path.isfile(p):
        gdb = np.load(p).astype(np.float64)
    else:
        mm = master_replica(premaster(t))
        res = rms_db(mm['y'] - X[t]) - rms_db(X[t])
        print('  %s replica residual %.1f dB' % (t, res))
        gdb = db20(mm['g'])
        np.save(p, gdb.astype(np.float32))
        del mm
    act = gdb < -0.1
    d = np.diff(np.concatenate([[0], act.astype(int), [0]]))
    st, en = np.where(d == 1)[0], np.where(d == -1)[0]
    # merge events closer than 20 ms
    ev = []
    for s_, e_ in zip(st, en):
        if ev and s_ - ev[-1][1] < 960:
            ev[-1][1] = e_
        else:
            ev.append([s_, e_])
    dur = np.array([(e_ - s_) / 48.0 for s_, e_ in ev]) if ev else np.array([0.0])
    depth = np.array([gdb[s_:e_].min() for s_, e_ in ev]) if ev else np.array([0.0])
    per_bar = {}
    for (s_, e_) in ev:
        per_bar[int(s_ // BAR) + 1] = per_bar.get(int(s_ // BAR) + 1, 0) + 1
    # how many events sit on a voice note start (within -10 .. +60 ms)
    on_voice = int(sum(1 for (s_, e_) in ev if np.any((T_ON >= s_ - 2880) & (T_ON <= s_ + 480)))) if ev else 0
    on_beat = int(sum(1 for (s_, e_) in ev if (s_ + 480) % BEAT < 2880)) if ev else 0
    # gain-curve modulation: longest stretch with reduction, and rms of the curve per bar
    R[t]['limiter'] = dict(max_db=float(gdb.min()), frac=float(act.mean()), n_events=len(ev), dur_med_ms=float(np.median(dur)), dur_max_ms=float(dur.max()), depth_med=float(np.median(depth)),
                           events_per_bar=per_bar, total_ms=float(act.sum() / 48.0), on_voice=on_voice, on_beat=on_beat, first_t=float(ev[0][0] / SR) if ev else None, last_t=float(ev[-1][1] / SR) if ev else None,
                           n_deeper_1db=int(np.sum(depth < -1.0)), per_bar_min=[round(float(gdb[i * BAR:(i + 1) * BAR].min()), 2) for i in range(29)])
    L = R[t]['limiter']
    print('  %-3s deepest %.2f dB ; samples with > 0.1 dB reduction %.3f %% = %.0f ms in total ; %d events (first %.2f s, last %.2f s) ; event length median %.1f ms, longest %.1f ms ; median depth %.2f dB ; events deeper than 1 dB: %d'
          % (t, L['max_db'], 100 * L['frac'], L['total_ms'], L['n_events'], L['first_t'] or 0, L['last_t'] or 0, L['dur_med_ms'], L['dur_max_ms'], L['depth_med'], L['n_deeper_1db']))
    print('      events per bar %s ; events that start within 60 ms after a note start of the new voice: %d of %d ; deepest per bar 17-24: %s'
          % (per_bar, on_voice, L['n_events'], ' '.join('%.2f' % v for v in L['per_bar_min'][16:24])))
    # pumping proxy on the delivered file: crest factor per bar and short-term loudness dips right after the loud hits
    cf = [float(db20(np.abs(X[t][:, (n - 1) * BAR:n * BAR]).max()) - rms_db(X[t][:, (n - 1) * BAR:n * BAR])) for n in range(1, 25)]
    R[t]['crest_bar'] = cf
    print('      crest factor per bar 14-24 (dB): ' + ' '.join('%.1f' % v for v in cf[13:]))

# ------------------------------------------------------------------ 4) clicks / discontinuities, whole file
print('\n=== 4) CLICKS / DISCONTINUITIES, whole file (two detectors; A3 is the baseline: an event counts as new if A3 has none within 3 ms)')
EV = {}
for t in TAKES:
    evs = []
    for c in range(2):
        d2 = np.zeros(N)
        d2[1:-1] = X[t][c, 2:] - 2 * X[t][c, 1:-1] + X[t][c, :-2]
        loc = np.sqrt(uniform_filter1d(d2 * d2, size=1920, mode='nearest'))
        z = np.abs(d2) / (loc + 1e-9)
        idx = np.where((z > 9.0) & (np.abs(d2) > 10 ** (-66 / 20.0)))[0]
        evs.extend([(int(i), float(z[i]), float(db20(d2[i]))) for i in idx])
    evs.sort()
    merged = []
    for (i, z_, a_) in evs:
        if merged and i - merged[-1][0] < 240:
            if z_ > merged[-1][1]:
                merged[-1] = (merged[-1][0], z_, a_)
        else:
            merged.append((i, z_, a_))
    # detector B: bursts above 14 kHz
    hb = bp(M[t], 14000.0, None)
    e = np.sqrt(uniform_filter1d(hb * hb, size=24, mode='nearest'))[::12]
    med = median_filter(e, size=801, mode='nearest')            # 200 ms
    k = np.where((e > 12.0 * (med + 1e-9)) & (e > 10 ** (-84 / 20.0)))[0]
    bur = []
    for i in k:
        if bur and i * 12 - bur[-1][0] < 480:
            if e[i] / (med[i] + 1e-9) > bur[-1][1]:
                bur[-1] = (bur[-1][0], float(e[i] / (med[i] + 1e-9)), float(db20(e[i])))
        else:
            bur.append((int(i * 12), float(e[i] / (med[i] + 1e-9)), float(db20(e[i]))))
    EV[t] = (merged, bur)
    R[t]['clicks_d2'] = [(round(i / SR, 4), round(z_, 1), round(a_, 1)) for (i, z_, a_) in merged]
    R[t]['bursts_hf'] = [(round(i / SR, 4), round(z_, 1), round(a_, 1)) for (i, z_, a_) in bur]
    print('  %-3s detector A (second difference > 9 x its local 40 ms RMS and above -66 dBFS): %d events ; detector B (energy above 14 kHz > 12 x its 200 ms median, above -84 dBFS): %d events'
          % (t, len(merged), len(bur)))
for t in TAKES[1:]:
    for which, lab in ((0, 'A'), (1, 'B')):
        ref = np.array([i for (i, _, _) in EV['A3'][which]]) if EV['A3'][which] else np.array([-10 ** 9])
        new = [(round(i / SR, 4), round(z_, 1), round(a_, 1)) for (i, z_, a_) in EV[t][which] if np.min(np.abs(ref - i)) > 144]
        R[t]['new_events_' + lab] = new
        on_grid = sum(1 for (tt_, _, _) in new if min((tt_ * SR) % 7500, 7500 - (tt_ * SR) % 7500) < 1440)
        on_v = sum(1 for (tt_, _, _) in new if np.min(np.abs(T_ON - tt_ * SR)) < 1440)
        print('  %-3s detector %s: %d events that A3 does not have ; %d of them within 30 ms of a sixteenth grid point, %d within 30 ms of a note start of the new voice ; strongest: %s'
              % (t, lab, len(new), on_grid, on_v, sorted(new, key=lambda v: -v[1])[:8]))
if 'A4g' in TAKES:
    for which, lab in ((0, 'A'), (1, 'B')):
        ref = np.array([i for (i, _, _) in EV['A4'][which]]) if EV['A4'][which] else np.array([-10 ** 9])
        new = [(round(i / SR, 4), round(z_, 1), round(a_, 1)) for (i, z_, a_) in EV['A4g'][which] if np.min(np.abs(ref - i)) > 144]
        R['A4g']['new_events_vs_A4_' + lab] = new
        print('  A4g detector %s: %d events that A4 does not have: %s' % (lab, len(new), sorted(new, key=lambda v: -v[1])[:10]))
# boundaries
for t in TAKES:
    o = []
    for (lab, tc) in (('file start', 0.0), ('arrival 57.5', 57.5), ('channel cut 57.57', 57.57), ('logo entry 65.0', 65.0), ('end fade 71.5', 71.5)):
        a, b = max(0, si(tc) - 240), min(N, si(tc) + 240)
        st_ = np.abs(np.diff(X[t][:, a:b], axis=1)).max()
        o.append('%s %.1f' % (lab, db20(st_)))
    print('  %-3s largest sample-to-sample step within +-5 ms of (dBFS): ' % t + ' | '.join(o))
# largest step anywhere relative to level
for t in TAKES:
    st_ = np.abs(np.diff(X[t], axis=1)).max(axis=0)
    i = int(st_.argmax())
    R[t]['max_step'] = (float(db20(st_[i])), i / SR)
    print('  %-3s largest sample-to-sample step in the whole file: %.1f dBFS at %.4f s' % (t, db20(st_[i]), i / SR))

# ------------------------------------------------------------------ 5) is the arrival still the biggest moment?
print('\n=== 5) THE ARRIVAL AS THE BIGGEST MOMENT')
for t in TAKES:
    tm, lm = blocks(KW[t], 0.4, 0.01)
    t3, l3 = blocks(KW[t], 3.0, 0.05)
    t1, l1 = blocks(KW[t], 1.0, 0.01)
    km = tm <= 57.5 - 0.2                       # windows wholly inside the montage
    ka = (tm >= 57.5 + 0.2) & (tm <= 59.5)      # windows wholly after the arrival downbeat
    k1m, k1a = t1 <= 57.0, (t1 >= 58.0) & (t1 <= 59.5)
    k3m, k3a = t3 <= 56.0, (t3 >= 59.0) & (t3 <= 60.5)
    d = dict(mom_max=float(lm.max()), mom_max_t=float(tm[lm.argmax()]), mom_montage=float(lm[km].max()), mom_montage_t=float(tm[km][lm[km].argmax()]), mom_arrival=float(lm[ka].max()),
             mom_arrival_t=float(tm[ka][lm[ka].argmax()]), s1_montage=float(l1[k1m].max()), s1_montage_t=float(t1[k1m][l1[k1m].argmax()]), s1_arrival=float(l1[k1a].max()),
             st_montage=float(l3[k3m].max()), st_montage_t=float(t3[k3m][l3[k3m].argmax()]), st_arrival=float(l3[k3a].max()), st_max_t=float(t3[l3.argmax()]), st_max=float(l3.max()),
             loud_bar23=seg_loud(KW[t], 55.0, 57.5), loud_b22_23=seg_loud(KW[t], 52.5, 57.5), loud_arr_1s=seg_loud(KW[t], 57.5, 58.5), loud_arr_2s=seg_loud(KW[t], 57.5, 59.5), loud_arr_2_5s=seg_loud(KW[t], 57.5, 60.0),
             peak_montage=float(db20(np.abs(X[t][:, :si(57.5)]).max())), peak_arrival=float(db20(np.abs(X[t][:, si(57.5):si(59.5)]).max())),
             rms_bar23=rms_db(X[t][:, si(55.0):si(57.5)]), rms_arr_1s=rms_db(X[t][:, si(57.5):si(58.5)]))
    d['mom_margin'] = d['mom_arrival'] - d['mom_montage']
    d['s1_margin'] = d['s1_arrival'] - d['s1_montage']
    R[t]['arrival'] = d
    print('  %-3s momentary (400 ms) loudness: file maximum %.2f LUFS at %.2f s ; montage maximum %.2f at %.2f s ; arrival maximum %.2f at %.2f s -> margin %+.2f LU'
          % (t, d['mom_max'], d['mom_max_t'], d['mom_montage'], d['mom_montage_t'], d['mom_arrival'], d['mom_arrival_t'], d['mom_margin']))
    print('      1 s windows: montage maximum %.2f (at %.2f s), arrival %.2f -> margin %+.2f LU ; 3 s windows: file maximum %.2f centred at %.2f s (montage-only windows %.2f at %.2f s, post-arrival windows %.2f)'
          % (d['s1_montage'], d['s1_montage_t'], d['s1_arrival'], d['s1_margin'], d['st_max'], d['st_max_t'], d['st_montage'], d['st_montage_t'], d['st_arrival']))
    print('      loudness bar 23 %.2f, bars 22-23 %.2f | arrival first 1 s %.2f, 2 s %.2f, 2.5 s %.2f LUFS | RMS bar 23 %.1f, arrival 1 s %.1f dBFS | sample peak montage %.2f, arrival %.2f dBFS'
          % (d['loud_bar23'], d['loud_b22_23'], d['loud_arr_1s'], d['loud_arr_2s'], d['loud_arr_2_5s'], d['rms_bar23'], d['rms_arr_1s'], d['peak_montage'], d['peak_arrival']))
    sh_b, sh_a = shares(X[t], 55.0, 57.5), shares(X[t], 57.5, 59.5)
    lv_b, lv_a = band_levels(X[t], 55.0, 57.5), band_levels(X[t], 57.5, 59.5)
    R[t]['arrival']['band_step'] = [a - b for a, b in zip(lv_a, lv_b)]
    print('      band level step bar 23 -> arrival (dB): ' + ' '.join('%s %+.1f' % (l, a - b) for l, a, b in zip(BAND_LAB, lv_a, lv_b)))
jdump(R, 's4_risk.json')
