# -*- coding: utf-8 -*-
"""s1: DELIVERY of each take (and the A3 reference, same method): format, length, BS.1770 loudness (own code, cross-checked with
pyloudnorm and ffmpeg ebur128), true peak (8x / 16x polyphase and FFT oversampling, ffmpeg), clipping, DC, start / end silence,
mono compatibility below 120 Hz, limiter traces readable from the file alone."""
import subprocess
import re
import hashlib
from ortak import *

R = {}
for tk in TAKES:
    p = WAV[tk]
    info = sf.info(p)
    x = load(tk)
    r = dict(path=p, md5=hashlib.md5(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p), sr=info.samplerate, ch=info.channels,
             subtype=info.subtype, fmt=info.format, frames=info.frames, seconds=info.frames / info.samplerate)
    print('=' * 100)
    print('%s  %s\n  md5 %s  %d bytes' % (tk, p, r['md5'], r['bytes']))
    print('  format %s / %s, %d Hz, %d ch, %d frames = %.6f s   -> %s' % (r['fmt'], r['subtype'], r['sr'], r['ch'], r['frames'], r['seconds'],
          'OK' if (r['sr'], r['ch'], r['subtype'], r['frames']) == (48000, 2, 'PCM_24', 3480000) else 'NOT AS SPECIFIED'))
    # real 24-bit content? (not 16-bit data padded): share of samples whose low 8 bits are non-zero
    q = sf.read(p, dtype='int32', always_2d=True)[0] >> 8
    r['low8_nonzero'] = float(np.mean((q & 0xFF) != 0))
    print('  24-bit words with non-zero low byte: %.1f %% (a padded 16-bit file would give 0)' % (100 * r['low8_nonzero']))
    # ---- loudness
    y = kw(x)
    r['lufs'] = integrated(x, y)
    try:
        import pyloudnorm
        r['lufs_pyloudnorm'] = float(pyloudnorm.Meter(SR).integrated_loudness(x.T))
    except Exception as e:                                  # noqa
        r['lufs_pyloudnorm'] = None
    ff = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = ff[ff.rfind('Summary:'):]
    g = lambda pat: (float(re.search(pat, tail).group(1)) if re.search(pat, tail) else None)
    r['ff_I'], r['ff_LRA'], r['ff_TP'] = g(r'I:\s+(-?[\d.]+) LUFS'), g(r'LRA:\s+(-?[\d.]+) LU'), g(r'Peak:\s+(-?[\d.]+) dBFS')
    tm, lm = blocks(y, 0.4, 0.01)
    t3, l3 = blocks(y, 3.0, 0.1)
    r['mom_max'], r['mom_max_t'] = float(lm.max()), float(tm[lm.argmax()])
    r['st_max'], r['st_max_t'] = float(l3.max()), float(t3[l3.argmax()])
    print('  integrated loudness: own BS.1770 %.3f LUFS | pyloudnorm %s | ffmpeg ebur128 %s   -> %s (target -16.0 +-0.1)'
          % (r['lufs'], '%.3f' % r['lufs_pyloudnorm'] if r['lufs_pyloudnorm'] is not None else 'n/a', r['ff_I'], 'OK' if abs(r['lufs'] + 16.0) <= 0.1 else 'OUT'))
    print('  loudness range (ffmpeg) %s LU | momentary max %.2f LUFS at %.2f s | short-term (3 s) max %.2f LUFS at %.2f s' % (r['ff_LRA'], r['mom_max'], r['mom_max_t'], r['st_max'], r['st_max_t']))
    # ---- peaks
    r['sample_peak'] = float(db20(np.abs(x).max()))
    r['sample_peak_t'] = float(np.abs(x).max(axis=0).argmax() / SR)
    r['tp4'], r['tp8'], r['tp16'] = true_peak(x, 4), true_peak(x, 8), true_peak(x, 16)
    # FFT (ideal band-limited) oversampling 8x around the 200 largest sample peaks, as a second method
    a = np.abs(x).max(axis=0)
    idx = np.argsort(a)[-200:]
    best = 0.0
    for i in idx:
        lo = max(0, i - 512)
        seg = x[:, lo:lo + 1024]
        if seg.shape[1] < 1024:
            continue
        up = ss.resample(seg * np.hanning(1024)[None, :] ** 0.0, 8192, axis=-1)
        best = max(best, float(np.abs(up[:, 2048:6144]).max()))
    r['tp_fft8'] = float(db20(best))
    r['tp'] = max(r['tp4'], r['tp8'], r['tp16'], r['tp_fft8'])
    print('  sample peak %.3f dBFS at %.3f s | true peak 4x %.3f, 8x %.3f, 16x %.3f, FFT-8x (around the 200 largest peaks) %.3f, ffmpeg %s dBFS   -> %s (limit <= -1.5)'
          % (r['sample_peak'], r['sample_peak_t'], r['tp4'], r['tp8'], r['tp16'], r['tp_fft8'], r['ff_TP'], 'OK' if r['tp'] <= -1.5 else 'OVER'))
    # ---- clipping
    full = int(np.sum(np.abs(x) >= 0.9999))
    pk = np.abs(x).max()
    at_pk = np.abs(x) >= pk * 10 ** (-0.01 / 20)
    runs = 0
    for c in range(2):
        d = np.diff(np.concatenate([[0], at_pk[c].astype(int), [0]]))
        ln = np.where(d == -1)[0] - np.where(d == 1)[0]
        runs = max(runs, int(ln.max()) if len(ln) else 0)
    r['clip_fullscale'] = full
    r['flat_run_max'] = runs
    ceil = 10 ** (-2.0 / 20)
    near = np.where(a >= ceil * 10 ** (-0.05 / 20))[0]
    ev = (np.split(near, np.where(np.diff(near) > 48)[0] + 1) if len(near) else [])
    r['ceiling_samples'] = int(len(near))
    r['ceiling_events'] = int(len(ev))
    r['ceiling_event_bars'] = sorted(set(int(e[0] // BAR) + 1 for e in ev))
    r['ceiling_events_per_bar'] = {int(b): int(sum(1 for e in ev if e[0] // BAR + 1 == b)) for b in r['ceiling_event_bars']}
    print('  clipping: samples at full scale %d ; longest run of consecutive samples within 0.01 dB of the file peak: %d' % (full, runs))
    print('  limiter trace readable from the file (ceiling -2.0 dBFS): %d samples within 0.05 dB of it, in %d separate events; events per bar %s'
          % (r['ceiling_samples'], r['ceiling_events'], r['ceiling_events_per_bar']))
    # ---- DC
    r['dc'] = [float(v) for v in x.mean(axis=1)]
    blk = x[:, :29 * BAR].reshape(2, 29, BAR).mean(axis=2)
    r['dc_block_max_db'] = float(db20(np.abs(blk).max()))
    print('  DC: mean L %.2e R %.2e (%.1f / %.1f dBFS) ; largest 2.5 s block mean %.1f dBFS' % (r['dc'][0], r['dc'][1], db20(r['dc'][0]), db20(r['dc'][1]), r['dc_block_max_db']))
    # ---- start
    nz = np.nonzero(a)[0]
    r['first_nonzero'] = int(nz[0])
    r['first_sample_zero'] = bool(a[0] == 0.0)
    r['first_val_db'] = float(db20(a[nz[0]]))
    r['start_1ms_peak_db'] = float(db20(a[:48].max()))
    r['start_10ms_peak_db'] = float(db20(a[:480].max()))
    r['start_100ms_rms_db'] = rms_db(x[:, :4800])
    r['start_jump_db'] = float(db20(np.abs(np.diff(x[:, :480], axis=1)).max()))
    r['t_minus40'] = float(np.argmax(a > 0.01) / SR)
    print('  start: sample 0 is %s ; first non-zero sample %d (%.1f dBFS) ; peak in first 1 ms %.1f dBFS, 10 ms %.1f dBFS ; largest sample-to-sample step in first 10 ms %.1f dBFS ; first sample above -40 dBFS at %.4f s'
          % ('zero' if r['first_sample_zero'] else 'NOT zero', r['first_nonzero'], r['first_val_db'], r['start_1ms_peak_db'], r['start_10ms_peak_db'], r['start_jump_db'], r['t_minus40']))
    # ---- end
    r['last_nonzero'] = int(nz[-1])
    r['last_nonzero_t'] = float(nz[-1] / SR)
    r['tail_zero_from_71_5'] = bool(np.all(x[:, int(71.5 * SR):] == 0.0))
    r['zero_samples_end'] = int(N - 1 - nz[-1])
    for (t0, t1) in ((69.0, 70.0), (70.0, 71.0), (71.0, 71.25), (71.25, 71.5)):
        r['rms_%.2f_%.2f' % (t0, t1)] = rms_db(x[:, si(t0):si(t1)])
    r['end_step_db'] = float(db20(np.abs(np.diff(x[:, int(70.9 * SR):int(71.5 * SR) + 2], axis=1)).max()))
    print('  end: last non-zero sample %d = %.5f s ; everything from 71.5 s is digital zero: %s (%d zero samples = %.3f s) ; RMS 69-70 s %.1f, 70-71 s %.1f, 71-71.25 s %.1f, 71.25-71.5 s %.1f dBFS ; largest step in the fade %.1f dBFS'
          % (r['last_nonzero'], r['last_nonzero_t'], r['tail_zero_from_71_5'], r['zero_samples_end'], r['zero_samples_end'] / SR, r['rms_69.00_70.00'], r['rms_70.00_71.00'], r['rms_71.00_71.25'],
             r['rms_71.25_71.50'], r['end_step_db']))
    # ---- mono compatibility
    lo = bp(x, None, 120.0)
    mid, side = (lo[0] + lo[1]) / 2, (lo[0] - lo[1]) / 2
    r['low_corr'] = float(np.sum(lo[0] * lo[1]) / np.sqrt(np.sum(lo[0] ** 2) * np.sum(lo[1] ** 2)))
    r['low_side_minus_mid_db'] = rms_db(side) - rms_db(mid)
    r['low_mono_loss_db'] = rms_db(mid) - 0.5 * (rms_db(lo[0]) + rms_db(lo[1]))
    worst = (9, None)
    for (lab, t0, t1) in SECS:
        a0, b0 = lo[0, si(t0):si(t1)], lo[1, si(t0):si(t1)]
        c = float(np.sum(a0 * b0) / np.sqrt(np.sum(a0 ** 2) * np.sum(b0 ** 2) + 1e-30))
        if c < worst[0]:
            worst = (c, lab)
    r['low_corr_worst'] = worst
    fmid, fside = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2
    r['full_corr'] = float(np.sum(x[0] * x[1]) / np.sqrt(np.sum(x[0] ** 2) * np.sum(x[1] ** 2)))
    r['full_mono_loss_db'] = rms_db(fmid) - 0.5 * (rms_db(x[0]) + rms_db(x[1]))
    r['lufs_mono_sum'] = integrated(np.vstack([fmid, fmid]))
    r['lr_balance_db'] = rms_db(x[0]) - rms_db(x[1])
    secc = []
    for (lab, t0, t1) in SECS:
        a0, b0 = x[0, si(t0):si(t1)], x[1, si(t0):si(t1)]
        secc.append((lab, float(np.sum(a0 * b0) / np.sqrt(np.sum(a0 ** 2) * np.sum(b0 ** 2) + 1e-30)), rms_db(a0) - rms_db(b0)))
    r['sec_corr'] = secc
    print('  below 120 Hz: L/R correlation %.5f (worst section %.5f in %s) ; side minus mid %.1f dB ; level change when summed to mono %.3f dB'
          % (r['low_corr'], worst[0], worst[1], r['low_side_minus_mid_db'], r['low_mono_loss_db']))
    print('  full band: L/R correlation %.3f ; mono-sum level change %.2f dB ; loudness of the mono sum %.2f LUFS ; L minus R level %.2f dB ; lowest section correlation %.3f (%s) ; largest section L-R imbalance %.2f dB'
          % (r['full_corr'], r['full_mono_loss_db'], r['lufs_mono_sum'], r['lr_balance_db'], min(c for _, c, _ in secc), min(secc, key=lambda v: v[1])[0], max(abs(d) for _, _, d in secc)))
    # ---- crest per section
    r['sec_loud'] = [seg_loud(y, t0, t1) for (_, t0, t1) in SECS]
    r['bar_loud'] = [seg_loud(y, bar_t(n), bar_t(n + 1)) for n in range(1, 30)]
    r['sec_peak'] = [float(db20(np.abs(x[:, si(t0):si(t1)]).max())) for (_, t0, t1) in SECS]
    print('  section loudness (LUFS, ungated): ' + ' '.join('%s %.1f' % (s[0], v) for s, v in zip(SECS, r['sec_loud'])))
    print('  bar loudness 1-29: ' + ' '.join('%.1f' % v for v in r['bar_loud']))
    r['delivery_ok'] = bool((r['sr'], r['ch'], r['subtype'], r['frames']) == (48000, 2, 'PCM_24', 3480000) and abs(r['lufs'] + 16.0) <= 0.1 and r['tp'] <= -1.5
                            and r['clip_fullscale'] == 0 and r['tail_zero_from_71_5'] and r['first_sample_zero'])
    print('  DELIVERY %s' % ('OK' if r['delivery_ok'] else 'NOT OK'))
    R[tk] = r
jdump(R, 's1_teslim.json')
