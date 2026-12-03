# -*- coding: utf-8 -*-
"""s3: THE REQUEST ITSELF. Is there a bass voice that A3 does not have, is it there from the first bars, and do its level / density /
brightness grow section by section to the arrival?  With-versus-without numbers in the DELIVERED domain: the voice (its two stems
plus its own share of the hall return) is passed through the identical linear master chain (filters, balance curve, gain, limiter gain
curve), so 'with' is the delivered file and 'without' is the delivered file minus exactly what the voice put into it.
Phone band = 300 Hz - 3.4 kHz.  Nobody has listened: these are measurements."""
from ortak import *

HALL_RT = [(60, 2.2), (250, 2.2), (500, 2.2), (1000, 2.1), (2000, 1.9), (4000, 1.5), (8000, 1.1), (16000, 0.7)]
THIRD = [315.0, 400.0, 500.0, 630.0, 800.0, 1000.0, 1250.0, 1600.0, 2000.0, 2500.0, 3150.0]
GROUPS = [('b2-9', 2, 9), ('b10-17', 10, 17), ('b18-21', 18, 21), ('b22-23', 22, 23)]
R = {}
DEL = {t: load(t) for t in TAKES}
print('stems of A3: %d ; voice stems in A3: %s' % (len(stems('A3')), [n for n in stems('A3') if 'nabiz' in n] or 'none'))
for tk in [t for t in TAKES if t != 'A3']:
    print('=' * 110)
    S = stems(tk)
    new = [n for n in S if n not in stems('A3')]
    print('%s: stems %d ; stems that A3 does not have: %s' % (tk, len(S), new))
    B = module(tk)
    notes = B.nabiz_notalari()
    nb = np.array([nt['no'] for nt in notes])
    r = dict(new_stems=new, n_notes=len(notes))
    # ---------------- rebuild, verify against the delivered file
    x = premaster(tk)
    dry = ssum(tk, ['nabiz_y', 'nabiz_g'])
    ir = B.salon_ir(HALL_RT, 3.2, tohum=11)
    tt = np.arange(N) / SR
    win = (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.30, 0, 1)))[None, :]
    send_v = B.MIKS['nabiz_y'][1] * np.asarray(S['nabiz_y'], dtype=np.float64) + B.MIKS['nabiz_g'][1] * np.asarray(S['nabiz_g'], dtype=np.float64)
    wet_v = B.raf(B.yanki(send_v, ir), 6000.0, 4.0) * win
    # check of the hall computation: all 'salon' sends through the same path must give the script's own hall stem
    send_all = np.zeros((2, N))
    for ad, (kaz, gon, salon) in B.MIKS.items():
        if salon == 'salon' and ad in S:
            send_all += gon * np.asarray(S[ad], dtype=np.float64)
    wet_all = B.raf(B.yanki(send_all, ir), 6000.0, 4.0) * win
    hall = np.asarray(S['islak_salon'], dtype=np.float64)
    r['hall_check_db'] = rms_db(wet_all - hall) - rms_db(hall)
    del send_all, wet_all
    mm = master_replica(x, comp=[dry, wet_v, ssum(tk, ['nabiz_y']), ssum(tk, ['nabiz_g'])])
    y = mm['y']
    q = np.round(y * 8388608.0) / 8388608.0
    r['replica_resid_db'] = rms_db(y - DEL[tk]) - rms_db(DEL[tk])
    r['replica_max_diff_lsb'] = float(np.abs(q - DEL[tk]).max() * 8388608.0)
    r['master_gain_db'] = mm['gain_db']
    g = mm['g']
    gdb = db20(g)
    r['limiter'] = dict(max_db=float(gdb.min()), frac_gt_0_1=float(np.mean(gdb < -0.1)), per_bar_min=[round(float(gdb[i * BAR:(i + 1) * BAR].min()), 3) for i in range(29)],
                        per_bar_frac=[round(float(np.mean(gdb[i * BAR:(i + 1) * BAR] < -0.1)), 5) for i in range(29)])
    print('  check: my rebuild of the hall return from the sends differs from the script\'s hall stem by %.1f dB (relative)' % r['hall_check_db'])
    print('  check: stems -> my replica of the master chain -> differs from the DELIVERED file by %.1f dB relative (largest difference %.2f LSB of 24 bit); master gain %.2f dB'
          % (r['replica_resid_db'], r['replica_max_diff_lsb'], r['master_gain_db']))
    print('  limiter gain curve (replica): deepest %.2f dB ; share of samples with more than 0.1 dB reduction %.3f %% ; deepest per bar 18-24: %s'
          % (r['limiter']['max_db'], 100 * r['limiter']['frac_gt_0_1'], ' '.join('%.2f' % v for v in r['limiter']['per_bar_min'][17:24])))
    np.save(OUT + 'render_%s/_sinir_egri.npy' % tk, gdb.astype(np.float32))
    v_dry, v_wet, v_y, v_g = mm['comp']
    voice = v_dry + v_wet                              # everything the voice put into the delivered file (montage part)
    wo = DEL[tk] - voice                               # the delivered file without the voice
    wo_dry = DEL[tk] - v_dry                           # makers' definition: only the two dry stems removed
    np.save(OUT + 'render_%s/_ses.npy' % tk, voice.astype(np.float32))
    vm, wm, dm = voice.mean(axis=0), wo.mean(axis=0), DEL[tk].mean(axis=0)
    r['voice_mono'] = float(np.abs(voice[0] - voice[1]).max() / (np.abs(voice).max() + 1e-30))
    r['wet_minus_dry_db'] = rms_db(v_wet[:, :si(57.5)]) - rms_db(v_dry[:, :si(57.5)])
    print('  voice in the delivered file: its hall share is %.1f dB below its dry part ; L/R difference of the voice %.1e (dry stems are mono, centred)' % (r['wet_minus_dry_db'], r['voice_mono']))

    # ---------------- score and blind onset count
    sc_bar = [int(np.sum(nb == no)) for no in range(1, 24)]
    e = 20 * np.log10(np.maximum(env(vm, 100.0)[::48], 1e-8))
    d12 = e[12:] - e[:-12]
    td = (np.arange(len(d12)) + 12) / 1000.0
    pk, _ = ss.find_peaks(d12, height=4.0, distance=60)
    pk = [i for i in pk if e[i + 12:i + 60].max() > e.max() - 70]
    tdet = td[pk]
    t_sc = np.array([nt['t0'] / SR for nt in notes])
    det_bar = [int(np.sum((tdet >= bar_t(no) - 0.02) & (tdet < bar_t(no + 1) - 0.02))) for no in range(1, 24)]
    found = int(sum(1 for t in t_sc if np.min(np.abs(tdet - t)) <= 0.03))
    extra = [round(float(t), 3) for t in tdet if t < 57.45 and np.min(np.abs(t_sc - t)) > 0.03]
    r['score_per_bar'], r['detected_per_bar'], r['found'], r['extra'] = sc_bar, det_bar, found, extra
    print('  score: %d note starts ; per bar %s' % (len(notes), sc_bar))
    print('  blind detector on the voice alone (level rise >= 4 dB within 12 ms): per bar %s ; %d of %d scored starts found within 30 ms ; detections elsewhere: %s' % (det_bar, found, len(notes), extra))
    rng = [(min(m for nt in notes if a <= nt['no'] <= b for (m, f0, d) in nt['sesler']), max(m for nt in notes if a <= nt['no'] <= b for (m, f0, d) in nt['sesler'])) for (_, a, b) in TIERS]
    NN = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    nm = lambda m: '%s%d' % (NN[m % 12], m // 12 - 1)
    r['range'] = [(nm(a), nm(b)) for a, b in rng]
    print('  pitch range per section: ' + ' | '.join('%s %s-%s' % (t[0], nm(a), nm(b)) for t, (a, b) in zip(TIERS, rng)))

    # ---------------- per section: level, with-versus-without, brightness
    kv, kwo, kd, kwod = kw(voice), kw(wo), kw(DEL[tk]), kw(wo_dry)
    hp = lambda z, lo, hi: kw(bp(z, lo, hi))
    k150d, k150w, k150wd = hp(DEL[tk], 150.0, None), hp(wo, 150.0, None), hp(wo_dry, 150.0, None)
    pd_, pw_ = bp(DEL[tk], 300.0, 3400.0), bp(wo, 300.0, 3400.0)
    pv_ = pd_ - pw_
    sd_, sw_ = bp(DEL[tk], 400.0, 8000.0, 2), bp(wo, 400.0, 8000.0, 2)
    ld_, lw_ = bp(DEL[tk], 60.0, 250.0), bp(wo, 60.0, 250.0)
    lv_ = ld_ - lw_

    def row(t0, t1):
        f, P = ss.welch(vm[si(t0):si(t1)], SR, nperseg=min(16384, si(t1) - si(t0)), noverlap=min(16384, si(t1) - si(t0)) // 2)
        c = np.cumsum(P) / P.sum()
        sl = slice(si(t0), si(t1))
        return dict(voice_lufs=seg_loud(kv, t0, t1), voice_rms=rms_db(voice[:, sl]), voice_peak=float(db20(np.abs(voice[:, sl]).max())), rest_lufs=seg_loud(kwo, t0, t1), mix_lufs=seg_loud(kd, t0, t1),
                    add_full=seg_loud(kd, t0, t1) - seg_loud(kwo, t0, t1), add_150=seg_loud(k150d, t0, t1) - seg_loud(k150w, t0, t1),
                    add_full_dry=seg_loud(kd, t0, t1) - seg_loud(kwod, t0, t1), add_150_dry=seg_loud(k150d, t0, t1) - seg_loud(k150wd, t0, t1),
                    add_phone=rms_db(pd_[:, sl]) - rms_db(pw_[:, sl]), add_small=rms_db(sd_[:, sl]) - rms_db(sw_[:, sl]), add_low=rms_db(ld_[:, sl]) - rms_db(lw_[:, sl]),
                    phone_v_minus_rest=rms_db(pv_[:, sl]) - rms_db(pw_[:, sl]), low_v_minus_rest=rms_db(lv_[:, sl]) - rms_db(lw_[:, sl]),
                    centroid=float((f * P).sum() / P.sum()), roll85=float(f[np.searchsorted(c, 0.85)]), sh150=float(P[f >= 150].sum() / P.sum()), sh300=float(P[f >= 300].sum() / P.sum()),
                    sh1k=float(P[f >= 1000].sum() / P.sum()), sh2k=float(P[f >= 2000].sum() / P.sum()),
                    cello_rms=rms_db(v_y[:, sl]), body_rms=rms_db(v_g[:, sl]))
    T = []
    for (lab, a, b) in TIERS:
        d = row(bar_t(a), bar_t(b + 1))
        d.update(tier=lab, onsets=float(np.mean(sc_bar[a - 1:b])))
        T.append(d)
    r['tiers'] = T
    r['bars'] = [dict(no=no, **row(bar_t(no), bar_t(no + 1))) for no in range(1, 24)]
    print('\n  PER SECTION (delivered domain)            ' + ''.join('%9s' % t[0] for t in TIERS) + '   growth first->last | rises every step')
    for key, lab, fmt in (('onsets', 'note starts per bar', '%9.2f'), ('voice_lufs', 'voice loudness (LUFS, K-weighted)', '%9.1f'), ('voice_rms', 'voice RMS (dBFS)', '%9.1f'),
                          ('low_v_minus_rest', 'voice minus rest, 60-250 Hz (dB)', '%+9.1f'), ('phone_v_minus_rest', 'voice minus rest, 300-3400 Hz (dB)', '%+9.1f'),
                          ('add_full', 'WITH minus WITHOUT, full band (LU)', '%+9.2f'), ('add_150', 'WITH minus WITHOUT, above 150 Hz (LU)', '%+9.2f'),
                          ('add_low', 'WITH minus WITHOUT, 60-250 Hz (dB)', '%+9.2f'), ('add_phone', 'WITH minus WITHOUT, 300-3400 Hz (dB)', '%+9.2f'),
                          ('add_small', 'WITH minus WITHOUT, 400 Hz-8 kHz (dB)', '%+9.2f'), ('add_150_dry', '  same above 150 Hz, dry stems only (LU)', '%+9.2f'),
                          ('centroid', 'voice spectral centroid (Hz)', '%9.0f'), ('roll85', 'voice 85 %% roll-off (Hz)', '%9.0f'), ('sh150', 'voice energy above 150 Hz', '%9.3f'),
                          ('sh300', 'voice energy above 300 Hz', '%9.3f'), ('sh1k', 'voice energy above 1 kHz', '%9.4f'), ('sh2k', 'voice energy above 2 kHz', '%9.5f'),
                          ('cello_rms', 'cello layer RMS (dBFS)', '%9.1f'), ('body_rms', 'synth body RMS (dBFS)', '%9.1f')):
        v = [t[key] for t in T]
        mono = all(v[i + 1] >= v[i] - 1e-9 for i in range(len(v) - 1))
        print('  %-42s' % lab + ''.join(fmt % q for q in v) + '   %+8.2f | %s' % (v[-1] - v[0], 'yes' if mono else 'NO (falls at: %s)' % ', '.join(TIERS[i + 1][0] for i in range(len(v) - 1) if v[i + 1] < v[i] - 1e-9)))
    print('  per bar 1-23: voice loudness (LUFS):      ' + ' '.join('%6.1f' % b['voice_lufs'] for b in r['bars']))
    print('  per bar: WITH minus WITHOUT above 150 Hz:  ' + ' '.join('%6.2f' % b['add_150'] for b in r['bars']))
    print('  per bar: WITH minus WITHOUT 300-3400 Hz:   ' + ' '.join('%6.2f' % b['add_phone'] for b in r['bars']))
    print('  per bar: WITH minus WITHOUT full band:     ' + ' '.join('%6.2f' % b['add_full'] for b in r['bars']))
    print('  per bar: voice centroid (Hz):              ' + ' '.join('%6.0f' % b['centroid'] for b in r['bars']))
    print('  per bar: voice peak (dBFS):                ' + ' '.join('%6.1f' % b['voice_peak'] for b in r['bars']))
    for key, lab in (('voice_lufs', 'voice loudness'), ('centroid', 'voice centroid'), ('add_150', 'contribution above 150 Hz'), ('add_phone', 'contribution in the phone band')):
        v = [b[key] for b in r['bars']]
        drops = [(i + 2, round(v[i + 1] - v[i], 2)) for i in range(22) if v[i + 1] < v[i] - 1e-9]
        r['bar_drops_' + key] = drops
        print('  bar-to-bar falls of %s (bar, change): %s' % (lab, drops if drops else 'none'))

    # ---------------- per note: phone-band audibility of the note starts
    pdm, pwm = pd_.mean(axis=0), pw_.mean(axis=0)
    pvm = pdm - pwm
    tv = [bp(vm, c * 2 ** (-1 / 6.0), c * 2 ** (1 / 6.0), 3) for c in THIRD]
    tw = [bp(wm, c * 2 ** (-1 / 6.0), c * 2 ** (1 / 6.0), 3) for c in THIRD]
    rows = []
    for nt in notes:
        t0 = nt['t0']
        pre = slice(max(0, t0 - int(0.030 * SR)), max(1, t0 - int(0.002 * SR)))
        post = slice(t0 + int(0.010 * SR), t0 + int(0.060 * SR))
        w = slice(t0, t0 + int(0.080 * SR))
        gain = (rms_db(pdm[post]) - rms_db(pdm[pre])) - (rms_db(pwm[post]) - rms_db(pwm[pre]))
        lift = rms_db(pdm[post]) - rms_db(pwm[post])
        snr = rms_db(pvm[w]) - rms_db(pwm[w])
        bsn = [rms_db(a[w]) - rms_db(b[w]) for a, b in zip(tv, tw)]
        rise_mix = rms_db(pdm[post]) - rms_db(pdm[pre])
        rows.append(dict(no=nt['no'], beat=nt['vurus'], gain=gain, lift=lift, snr=snr, band_max=float(max(bsn)), band_fc=THIRD[int(np.argmax(bsn))], rise_mix=rise_mix))
    r['notes'] = rows
    G = lambda key, a, b: np.array([q[key] for q in rows if a <= q['no'] <= b])
    ph = {}
    print('\n  NOTE STARTS IN THE PHONE BAND 300-3400 Hz (per note; medians per section)')
    print('    section  notes | onset gain: extra rise the voice gives the band at its note start (median dB ; share >= 1 dB) | level lift 10-60 ms after the start (median dB) |'
          ' voice minus rest in the first 80 ms (median dB) | best 1/3-octave band voice minus rest (median dB ; share >= -5 dB ; share >= 0 dB) | rise of the delivered band at the start (median dB)')
    for (lab, a, b) in TIERS + GROUPS:
        gn, lf, sn, bm, rm = G('gain', a, b), G('lift', a, b), G('snr', a, b), G('band_max', a, b), G('rise_mix', a, b)
        ph[lab] = dict(n=int(len(gn)), gain_med=float(np.median(gn)), gain_frac1=float(np.mean(gn >= 1.0)), gain_frac3=float(np.mean(gn >= 3.0)), lift_med=float(np.median(lf)), snr_med=float(np.median(sn)),
                       band_med=float(np.median(bm)), band_frac_m5=float(np.mean(bm >= -5.0)), band_frac_0=float(np.mean(bm >= 0.0)), rise_mix_med=float(np.median(rm)), gain_min=float(gn.min()))
        p = ph[lab]
        print('    %-8s %4d  | %+5.2f ; %3.0f %% | %+5.2f | %+6.1f | %+6.1f ; %3.0f %% ; %3.0f %% | %+5.1f'
              % (lab, p['n'], p['gain_med'], 100 * p['gain_frac1'], p['lift_med'], p['snr_med'], p['band_med'], 100 * p['band_frac_m5'], 100 * p['band_frac_0'], p['rise_mix_med']))
    r['phone'] = ph
    print('    per bar median onset gain: ' + ' '.join('%+5.1f' % np.median(G('gain', no, no)) for no in range(1, 24)))
    print('    per bar median voice minus rest (phone band, 80 ms): ' + ' '.join('%+5.1f' % np.median(G('snr', no, no)) for no in range(1, 24)))
    # ---------------- the landing note at the arrival
    land = ssum(tk, ['varis_nabiz'])
    lm_ = master_replica(x, comp=land)['comp']
    r['landing'] = dict(rms_57_5_58_5=rms_db(lm_[:, si(57.5):si(58.5)]), last_bar_voice_rms=rms_db(voice[:, si(55.0):si(57.5)]), lufs=seg_loud(kw(lm_), 57.5, 58.5), mix_lufs=seg_loud(kd, 57.5, 58.5))
    print('\n  landing note of the voice at the arrival (its own stem, delivered domain): %.1f dBFS RMS in 57.5-58.5 s (voice in bar 23: %.1f dBFS) ; %.1f LUFS against the whole arrival %.1f LUFS'
          % (r['landing']['rms_57_5_58_5'], r['landing']['last_bar_voice_rms'], r['landing']['lufs'], r['landing']['mix_lufs']))
    R[tk] = r
    del x, dry, wet_v, mm, y, voice, wo, wo_dry, kv, kwo, kd, kwod, k150d, k150w, k150wd, pd_, pw_, pv_, sd_, sw_, ld_, lw_, lv_

# ---------------- difference measures on the delivered files alone (no stems): take minus A3
print('\n' + '=' * 110)
print('DELIVERED FILES ONLY (no stems): band level of each take minus A3, per section (dB)')
for (lo, hi) in ((60.0, 250.0), (150.0, 900.0), (300.0, 3400.0)):
    fb = {t: bp(DEL[t], lo, hi) for t in TAKES}
    for tk in TAKES[1:]:
        print('  %4.0f-%4.0f Hz  %-3s minus A3: ' % (lo, hi, tk) + ' '.join('%s %+5.2f' % (s[0], rms_db(fb[tk][:, si(s[1]):si(s[2])]) - rms_db(fb['A3'][:, si(s[1]):si(s[2])])) for s in SECS[:7]))
    if 'A4g' in TAKES:
        print('  %4.0f-%4.0f Hz  A4g minus A4: ' % (lo, hi) + ' '.join('%s %+5.2f' % (s[0], rms_db(fb['A4g'][:, si(s[1]):si(s[2])]) - rms_db(fb['A4'][:, si(s[1]):si(s[2])])) for s in SECS[:7]))
print('envelope modulation index of the delivered file at the quarter / eighth / sixteenth rate (1.6 / 3.2 / 6.4 Hz), per section')
MOD = {}
for (lo, hi) in ((60.0, 250.0), (300.0, 3400.0)):
    for tk in TAKES:
        ee = env(bp(DEL[tk].mean(axis=0), lo, hi), 30.0)
        o = []
        for (lab, t0, t1) in SECS[1:7]:
            e_ = ee[si(t0):si(t1)][::48]
            tq = np.arange(len(e_)) / 1000.0
            w = np.hanning(len(e_))
            mean = (e_ * w).sum() / w.sum()
            o.append([float(2 * abs(np.sum((e_ - mean) * w * np.exp(-2j * np.pi * fq * tq)) / w.sum()) / mean) for fq in (1.6, 3.2, 6.4)])
        MOD['%s_%d_%d' % (tk, lo, hi)] = o
        print('  %4.0f-%4.0f Hz %-3s: ' % (lo, hi, tk) + ' | '.join('%s %.3f %.3f %.3f' % (s[0], v[0], v[1], v[2]) for s, v in zip(SECS[1:7], o)))
R['mod'] = MOD
# blind test: phone-band flux of the delivered file at the voice's scored note starts against the other sixteenth slots, each take
notes4 = module('A4').nabiz_notalari()
slots_v = sorted(set(nt['t0'] for nt in notes4))
print('phone-band (300-3400 Hz) spectral flux of the delivered file at the voice\'s scored note starts, relative to the mean of all sixteenth slots of the same bars (1.00 = no different)')
FL = {}
for tk in TAKES:
    yb = bp(DEL[tk].mean(axis=0), 300.0, 3400.0)
    n_, hop = 1024, 96
    f, t, Z = ss.stft(yb, SR, window='hann', nperseg=n_, noverlap=n_ - hop, boundary=None, padded=False)
    k = (f >= 300) & (f <= 3400)
    Sg = np.log1p(300 * np.abs(Z[k]))
    fl = np.maximum(Sg[:, 1:] - Sg[:, :-1], 0).sum(axis=0)
    tf = t[1:]
    o = []
    for (lab, a, b) in TIERS[1:]:
        allslots = [(no - 1) * BAR + i * 7500 for no in range(a, b + 1) for i in range(16)]
        val = lambda s_: fl[(tf >= s_ / SR - 0.005) & (tf <= s_ / SR + 0.045)].max()
        va = np.mean([val(s_) for s_ in allslots])
        vv = np.mean([val(s_) for s_ in slots_v if (a - 1) * BAR <= s_ < b * BAR])
        o.append(float(vv / va))
    FL[tk] = o
    print('  %-3s ' % tk + ' '.join('%s %.2f' % (s[0], v) for s, v in zip(TIERS[1:], o)))
R['flux_ratio'] = FL
jdump(R, 's3_bas.json')
