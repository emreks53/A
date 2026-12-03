# -*- coding: utf-8 -*-
"""s2: CUES. Lag of each take against the chosen reference A3 at the nine film cues (three independent methods), absolute onset
position on the grid, whether motion stops at the arrival, and whether the card / logo section is still A3's (level, spectrum)."""
from ortak import *

X = {t: load(t) for t in TAKES}
M = {t: X[t].mean(axis=0) for t in TAKES}
KW = {t: kw(X[t]) for t in TAKES}
R = {}


def flux_curve(m, t0, t1, n=256, hop=8):
    seg = m[si(t0):si(t1)]
    f, t, Z = ss.stft(seg, SR, window='hann', nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    S = np.log1p(1000.0 * np.abs(Z))
    fl = np.maximum(S[:, 1:] - S[:, :-1], 0).sum(axis=0)
    return t[1:] + t0, fl, hop


def onset_time(m, tc):
    """Absolute onset position: first time, searching from 25 ms before the cue, at which the 2 ms RMS of the 150 Hz high-passed
    signal has covered 50 % (in dB) of the rise from the level just before the cue to the peak within the 80 ms after it."""
    h = bp(m[si(tc - 0.2):si(tc + 0.3)], 150.0, None)
    w = 96
    cs = np.concatenate([[0], np.cumsum(h * h)])
    e = 10 * np.log10((cs[w:] - cs[:-w]) / w + 1e-20)
    o = si(0.2) - w // 2
    pre = np.median(e[o - si(0.030):o - si(0.005)])
    post = e[o:o + si(0.080)].max()
    k = np.argmax(e[o - si(0.025):o + si(0.080)] > pre + 0.5 * (post - pre)) - si(0.025)
    return 1000.0 * k / SR, post - pre


print('=== CUE LAGS against A3 (positive = later than A3). a) waveform cross-correlation, mono, 150 Hz high-pass, window cue-10 ms .. cue+250 ms, search +-50 ms;')
print('    b) the same on the 500 Hz-8 kHz band, window cue-5 ms .. cue+60 ms; c) cross-correlation of the spectral-flux onset curve (hop 8 samples = 0.17 ms), search +-50 ms;')
print('    d) absolute position of the onset on the grid (ms after the cue; 50 %% of the dB rise) for each take and the difference to A3')
for tk in [t for t in TAKES if t != 'A3']:
    rows = []
    print('  %s vs A3' % tk)
    for tc in CUES:
        a = bp(M[tk][si(tc - 0.01):si(tc + 0.25)], 150.0, None)
        b = bp(M['A3'][si(tc - 0.01):si(tc + 0.25)], 150.0, None)
        c = ss.correlate(a, b, 'full')
        mid = len(b) - 1
        cc = c[mid - 2400:mid + 2401]
        lag_a = int(np.argmax(cc) - 2400)
        corr_a = float(cc.max() / np.sqrt(np.dot(a, a) * np.dot(b, b)))
        a2 = bp(M[tk][si(tc - 0.2):si(tc + 0.3)], 500.0, 8000.0)[si(0.195):si(0.26)]
        b2 = bp(M['A3'][si(tc - 0.2):si(tc + 0.3)], 500.0, 8000.0)[si(0.195):si(0.26)]
        c2 = ss.correlate(a2, b2, 'full')
        mid2 = len(b2) - 1
        cc2 = c2[mid2 - 2400:mid2 + 2401]
        lag_b = int(np.argmax(cc2) - 2400)
        corr_b = float(cc2.max() / np.sqrt(np.dot(a2, a2) * np.dot(b2, b2)))
        ta, fa, hop = flux_curve(M[tk], tc - 0.15, tc + 0.35)
        tb, fb, hop = flux_curve(M['A3'], tc - 0.15, tc + 0.35)
        fa, fb = fa - fa.mean(), fb - fb.mean()
        c3 = ss.correlate(fa, fb, 'full')
        mid3 = len(fb) - 1
        L = int(0.05 * SR / hop)
        cc3 = c3[mid3 - L:mid3 + L + 1]
        lag_c = float((np.argmax(cc3) - L) * hop / 48.0)
        corr_c = float(cc3.max() / np.sqrt(np.dot(fa, fa) * np.dot(fb, fb)))
        on_t, rise_t = onset_time(M[tk], tc)
        on_r, rise_r = onset_time(M['A3'], tc)
        rows.append(dict(cue=tc, lag_wave=lag_a, corr_wave=corr_a, lag_hi=lag_b, corr_hi=corr_b, lag_flux_ms=lag_c, corr_flux=corr_c, onset_ms=on_t, onset_ref_ms=on_r, rise_db=rise_t, rise_ref_db=rise_r))
        print('    %7.3f s | a) %+4d samples (corr %.4f) | b) %+4d samples (corr %.4f) | c) %+5.2f ms (corr %.3f) | d) onset %+5.2f ms (A3 %+5.2f ms, diff %+5.2f ms; rise %.1f dB, A3 %.1f dB)'
              % (tc, lag_a, corr_a, lag_b, corr_b, lag_c, corr_c, on_t, on_r, on_t - on_r, rise_t, rise_r))
    ok = all(r['lag_wave'] == 0 for r in rows) and all(abs(r['onset_ms'] - r['onset_ref_ms']) < 1.0 for r in rows) and all(abs(r['lag_flux_ms']) < 1.0 for r in rows)
    R[tk] = dict(cues=rows, lags_ok=bool(ok), max_abs_wave_lag=int(max(abs(r['lag_wave']) for r in rows)), max_abs_onset_diff_ms=float(max(abs(r['onset_ms'] - r['onset_ref_ms']) for r in rows)),
                 max_abs_flux_lag_ms=float(max(abs(r['lag_flux_ms']) for r in rows)))
    print('    -> largest |lag| a) %d samples, c) %.2f ms, d) %.2f ms  : %s' % (R[tk]['max_abs_wave_lag'], R[tk]['max_abs_flux_lag_ms'], R[tk]['max_abs_onset_diff_ms'], 'cues on A3\'s grid' if ok else 'CHECK'))

# ------------------------------------------------------------------ motion stops at the arrival
print('\n=== MOTION STOPS AT THE ARRIVAL (57.5 s)')
MOVING = ('motor', 'ped', 'tiz', 'tema', 'bas', 'nabiz_y', 'nabiz_g')
for tk in TAKES:
    S = stems(tk)
    names = [n for n in S if n.startswith(MOVING)]
    mv = ssum(tk, names)
    pk_after = float(db20(np.abs(mv[:, si(57.5 + 0.075):]).max()))
    pk_before = float(db20(np.abs(mv[:, si(55.0):si(57.5)]).max()))
    # last stem activity
    a = np.abs(mv).max(axis=0)
    last = float(np.nonzero(a > 1e-7)[0][-1] / SR)
    # onset detections in the delivered file (sixteenth-resolution flux) before / after
    y = bp(M[tk], 100.0, 6000.0)
    n, hop = 1024, 96
    f, t, Z = ss.stft(y, SR, window='hann', nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    Sg = np.log1p(300 * np.abs(Z))
    fl = np.maximum(Sg[:, 1:] - Sg[:, :-1], 0).sum(axis=0)
    tf = t[1:]
    ref = np.median(fl[(tf > 47.5) & (tf < 57.4)])
    thr = np.percentile(fl[(tf > 47.5) & (tf < 57.4)], 90)
    pk, _ = ss.find_peaks(fl, height=thr, distance=int(0.1 * SR / hop))
    cnt = lambda t0, t1: int(np.sum((tf[pk] >= t0) & (tf[pk] < t1)))
    # modulation of the 60-250 Hz and 150-900 Hz envelopes at the eighth-note (3.2 Hz) and quarter (1.6 Hz) rates

    def modi(lo, hi, t0, t1):
        e = env(bp(M[tk], lo, hi), 30.0)[si(t0):si(t1)][::48]
        tt = np.arange(len(e)) / 1000.0
        w = np.hanning(len(e))
        mean = (e * w).sum() / w.sum()
        return [float(2 * abs(np.sum((e - mean) * w * np.exp(-2j * np.pi * fq * tt)) / w.sum()) / mean) for fq in (1.6, 3.2, 6.4)]
    mb = modi(150, 900, 52.5, 57.5)
    ma = modi(150, 900, 57.8, 59.9)
    lb = modi(60, 250, 52.5, 57.5)
    la = modi(60, 250, 57.8, 59.9)
    R.setdefault(tk, {})['stop'] = dict(moving_peak_after_db=pk_after, moving_peak_before_db=pk_before, moving_last_t=last, onsets_52_5_57_45=cnt(52.5, 57.45), onsets_57_62_59_95=cnt(57.62, 59.95),
                                        mod_150_900_before=mb, mod_150_900_after=ma, mod_60_250_before=lb, mod_60_250_after=la)
    print('  %-3s moving stems (motor, pads, theme, bass layers%s): peak 55-57.5 s %.1f dBFS, peak after 57.575 s %.1f dBFS, last sample above -140 dBFS at %.4f s'
          % (tk, ', new voice' if 'nabiz_y' in S else '', pk_before, pk_after, last))
    print('      delivered file: onset detections (flux peaks above the 90th percentile of bars 20-23) in 52.5-57.45 s: %d ; in 57.62-59.95 s: %d'
          % (cnt(52.5, 57.45), cnt(57.62, 59.95)))
    print('      envelope modulation index at 1.6 / 3.2 / 6.4 Hz: 150-900 Hz band bars 22-23 %s -> after the arrival %s ; 60-250 Hz %s -> %s'
          % (' '.join('%.3f' % v for v in mb), ' '.join('%.3f' % v for v in ma), ' '.join('%.3f' % v for v in lb), ' '.join('%.3f' % v for v in la)))

# ------------------------------------------------------------------ card / logo section against A3 (and A4g against A4)
print('\n=== CARD / LOGO SECTION against the reference (level and spectrum)')
WIN = [('cards 60-64 s', 60.0, 64.0), ('logo 65-70 s', 65.0, 70.0), ('final sonority 67.5-71.5 s', 67.5, 71.5), ('whole tail 59.5-71.5 s', 59.5, 71.5), ('arrival 57.5-59.5 s', 57.5, 59.5)]
fc = np.array(third_octaves(31.5, 12500.0))
pairs = [(t, 'A3') for t in TAKES if t != 'A3'] + ([('A4g', 'A4')] if 'A4g' in TAKES else [])
for (a, b) in pairs:
    print('  %s against %s' % (a, b))
    out = []
    for (lab, t0, t1) in WIN:
        dl = seg_loud(KW[a], t0, t1) - seg_loud(KW[b], t0, t1)
        dr = rms_db(X[a][:, si(t0):si(t1)]) - rms_db(X[b][:, si(t0):si(t1)])
        la, lb = third_levels(X[a], t0, t1, 31.5, 12500.0), third_levels(X[b], t0, t1, 31.5, 12500.0)
        keep = lb > lb.max() - 40.0
        d3 = la - lb
        i = np.argmax(np.abs(d3[keep]))
        va, vb = X[a][:, si(t0):si(t1)].ravel(), X[b][:, si(t0):si(t1)].ravel()
        corr = float(np.dot(va, vb) / np.sqrt(np.dot(va, va) * np.dot(vb, vb)))
        b7a, b7b = band_levels(X[a], t0, t1), band_levels(X[b], t0, t1)
        tm, ma_ = blocks(KW[a], 0.4, 0.05)
        tm, mb_ = blocks(KW[b], 0.4, 0.05)
        k = (tm >= t0 + 0.2) & (tm <= t1 - 0.2) & (mb_ > -60)
        dm = float(np.max(np.abs(ma_[k] - mb_[k])))
        out.append(dict(win=lab, d_loud=dl, d_rms=dr, max_third=float(d3[keep][i]), max_third_fc=float(fc[keep][i]), corr=corr, d_bands=[x_ - y_ for x_, y_ in zip(b7a, b7b)], d_mom_max=dm))
        print('    %-27s loudness %+5.2f LU | RMS %+5.2f dB | largest 1/3-octave difference %+5.2f dB at %5.0f Hz (bands within 40 dB of the strongest) | waveform corr %.5f | largest momentary-loudness difference %.2f LU'
              % (lab, dl, dr, d3[keep][i], fc[keep][i], corr, dm))
        print('    %-27s band level differences (dB) %s' % ('', ' '.join('%s %+.2f' % (l, v) for l, v in zip(BAND_LAB, out[-1]['d_bands']))))
    R.setdefault(a, {})['tail_vs_' + b] = out
    ok = all(abs(o['d_loud']) <= 1.0 and abs(o['max_third']) <= 1.0 for o in out[:4])
    R[a]['tail_ok_vs_' + b] = bool(ok)
    print('    -> cards / logo / final sonority within 1 dB of %s in level and in every 1/3-octave band: %s' % (b, 'YES' if ok else 'NO'))
jdump(R, 's2_isaret.json')
