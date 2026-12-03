# -*- coding: utf-8 -*-
"""Independent final measurement: shared helpers (measurer's own code).
Nobody has listened to any of this audio; every statement produced with these helpers is a measurement."""
import os
import sys
import json
import numpy as np
import scipy.signal as ss
import soundfile as sf

sys.dont_write_bytecode = True
SR = 48000
BEAT = 30000
BAR = 120000
N = 3480000
# Repository layout: this file lives in tanitim-filmi/muzik/olcum/. The takes are rendered in place first
# (python3 bestele_a3.py / bestele.py / bestele_a4g.py), then their stems with s0_render.sh. Results (JSON, stems)
# go to OUT: $KENZ_MUZIK_OLCUM, or muzik/_olcum/ (ignored by git).
SRC = os.path.dirname(os.path.abspath(__file__)) + '/'
MUZIK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
OUT = os.path.abspath(os.path.expanduser(os.environ.get('KENZ_MUZIK_OLCUM', '').strip() or MUZIK + '_olcum')) + '/'
os.makedirs(OUT, exist_ok=True)
WAV = {'A3': MUZIK + 'a3/muzik.wav', 'A4': MUZIK + 'muzik.wav', 'A4g': MUZIK + 'a4g/muzik.wav'}
SCRIPT = {'A3': MUZIK + 'bestele_a3.py', 'A4': MUZIK + 'bestele.py', 'A4g': MUZIK + 'bestele_a4g.py'}
TAKES = [t for t in ('A3', 'A4', 'A4g') if os.path.isfile(WAV[t])]
CUES = [57.5, 60.0, 61.25, 62.5, 65.0, 65.625, 66.25, 66.875, 67.5]
# sections of the montage as the voice is built (bars, inclusive)
TIERS = [('b1', 1, 1), ('b2-5', 2, 5), ('b6-9', 6, 9), ('b10-13', 10, 13), ('b14-17', 14, 17), ('b18-21', 18, 21), ('b22-23', 22, 23)]
SECS = [('b1', 0.0, 2.5), ('b2-5', 2.5, 12.5), ('b6-9', 12.5, 22.5), ('b10-13', 22.5, 32.5), ('b14-17', 32.5, 42.5),
        ('b18-21', 42.5, 52.5), ('b22-23', 52.5, 57.5), ('arrival', 57.5, 59.5), ('cards', 60.0, 64.0), ('logo', 65.0, 70.0)]


def bar_t(no, beat=0.0):
    return (no - 1) * 2.5 + beat * 0.625


def si(t):
    return int(round(t * SR))


def load(take_or_path):
    p = WAV.get(take_or_path, take_or_path)
    x, sr = sf.read(p, always_2d=True, dtype='float64')
    assert sr == SR, sr
    return np.ascontiguousarray(x.T)


def db20(v):
    return 20.0 * np.log10(np.maximum(np.abs(v), 1e-15))


def db10(v):
    return 10.0 * np.log10(np.maximum(v, 1e-30))


def rms_db(v):
    v = np.asarray(v, dtype=np.float64)
    return float(db10(np.mean(v * v)))


# ---------------------------------------------------------------- BS.1770-4 loudness (own implementation)
def _kcoef(fs=SR):
    """K-weighting biquads derived from the analogue prototype (pre-warped bilinear), not copied tables:
    stage 1 high shelf (+4 dB, f0 1681.97 Hz, Q 0.7072), stage 2 high-pass (f0 38.135 Hz, Q 0.5003)."""
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = np.tan(np.pi * f0 / fs)
    Vh = 10 ** (G / 20.0)
    Vb = Vh ** 0.4996667741545416
    a0 = 1.0 + K / Q + K * K
    b1 = np.array([(Vh + Vb * K / Q + K * K) / a0, 2.0 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0])
    a1 = np.array([1.0, 2.0 * (K * K - 1.0) / a0, (1.0 - K / Q + K * K) / a0])
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = np.tan(np.pi * f0 / fs)
    a0 = 1.0 + K / Q + K * K
    b2 = np.array([1.0, -2.0, 1.0])
    a2 = np.array([1.0, 2.0 * (K * K - 1.0) / a0, (1.0 - K / Q + K * K) / a0])
    return b1, a1, b2, a2


_KC = _kcoef()


def kw(x):
    b1, a1, b2, a2 = _KC
    return ss.lfilter(b2, a2, ss.lfilter(b1, a1, x, axis=-1), axis=-1)


def blocks(y, win_s, hop_s):
    """Mean-square sum over channels of an already K-weighted signal in sliding blocks -> (centre times, loudness LUFS)."""
    y = np.atleast_2d(y)
    w, h = int(round(win_s * SR)), int(round(hop_s * SR))
    cs = np.concatenate([np.zeros((y.shape[0], 1)), np.cumsum(y * y, axis=1)], axis=1)
    st = np.arange(0, y.shape[1] - w + 1, h)
    z = ((cs[:, st + w] - cs[:, st]) / w).sum(axis=0)
    return (st + w / 2.0) / SR, -0.691 + db10(z)


def integrated(x, y=None):
    y = kw(x) if y is None else y
    t, l = blocks(y, 0.4, 0.1)
    z = 10 ** ((l + 0.691) / 10.0)
    a = l > -70.0
    thr = -0.691 + db10(z[a].mean()) - 10.0
    b = a & (l > thr)
    return float(-0.691 + db10(z[b].mean()))


def seg_loud(y, t0, t1):
    """Ungated K-weighted loudness of [t0, t1) from an already K-weighted (channels, n) signal."""
    y = np.atleast_2d(y)[:, si(t0):si(t1)]
    return float(-0.691 + db10((y * y).mean(axis=1).sum()))


def true_peak(x, os_=8):
    return float(db20(np.max(np.abs(ss.resample_poly(x, os_, 1, axis=-1)))))


# ---------------------------------------------------------------- filters / spectra
def bp(x, lo, hi, order=4):
    if lo is None:
        sos = ss.butter(order, hi, 'low', fs=SR, output='sos')
    elif hi is None:
        sos = ss.butter(order, lo, 'high', fs=SR, output='sos')
    else:
        sos = ss.butter(order, [lo, hi], 'band', fs=SR, output='sos')
    return ss.sosfiltfilt(sos, x, axis=-1)


def psd(x, t0, t1, nper=16384):
    seg = np.atleast_2d(x)[:, si(t0):si(t1)]
    n = min(nper, seg.shape[-1])
    f, P = ss.welch(seg, SR, nperseg=n, noverlap=n // 2, axis=-1)
    return f, P.mean(axis=0)


BANDS = [(20, 60), (60, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 6000), (6000, 24000)]
BAND_LAB = ['20-60', '60-250', '250-500', '500-1k', '1-2k', '2-6k', '>6k']


def shares(x, t0, t1, bands=BANDS):
    f, P = psd(x, t0, t1)
    tot = P[f >= 20.0].sum()
    return [float(P[(f >= a) & (f < b)].sum() / tot) for a, b in bands]


def band_levels(x, t0, t1, bands=BANDS):
    f, P = psd(x, t0, t1)
    df = f[1] - f[0]
    return [float(db10(P[(f >= a) & (f < b)].sum() * df)) for a, b in bands]


def third_octaves(lo=25.0, hi=16000.0):
    fc = 1000.0 * 2.0 ** (np.arange(-18, 14) / 3.0)
    return [c for c in fc if lo <= c <= hi]


def third_levels(x, t0, t1, lo=25.0, hi=16000.0):
    f, P = psd(x, t0, t1, 32768)
    df = f[1] - f[0]
    out = []
    for c in third_octaves(lo, hi):
        k = (f >= c * 2 ** (-1 / 6.0)) & (f < c * 2 ** (1 / 6.0))
        out.append(float(db10(P[k].sum() * df)))
    return np.array(out)


def centroid(x, t0, t1, lo=20.0):
    f, P = psd(x, t0, t1)
    k = f >= lo
    return float((f[k] * P[k]).sum() / P[k].sum())


def env(m, fc=40.0):
    a = np.abs(ss.hilbert(m))
    return ss.sosfiltfilt(ss.butter(2, fc, 'low', fs=SR, output='sos'), a)


# ---------------------------------------------------------------- stems rendered by this measurer (s0_render.sh)
_ST = {}


def stems(take):
    if take not in _ST:
        d = OUT + 'render_%s/' % take
        names = open(d + '_govde.txt').read().split('\n')
        arr = np.load(d + '_govde.npy', mmap_mode='r')
        assert arr.shape[0] == len(names), (arr.shape, len(names))
        _ST[take] = {n: arr[i] for i, n in enumerate(names)}
    return _ST[take]


def ssum(take, names, n1=None):
    s = stems(take)
    o = np.zeros((2, N if n1 is None else n1))
    for n in names:
        if n in s:
            o += s[n][:, :o.shape[1]]
    return o


def module(take):
    """The take's own script, loaded for READING its data (score, send levels, hall response). main() is guarded; nothing is written."""
    import importlib.util
    os.environ.setdefault('KENZ_MUZIK_ONBELLEK', OUT + 'cache_unused')
    spec = importlib.util.spec_from_file_location('take_' + take, SCRIPT[take])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def premaster(take):
    """Pre-master mix rebuilt from the stems exactly as the scripts' mix function sums them."""
    s = stems(take)
    dry = [n for n in s if not n.startswith('islak_')]
    kuru = ssum(take, dry)
    tt = np.arange(N) / SR
    fader = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 64.2) / 0.75, 0, 1))
    lg = ssum(take, ['logo', 'logo_akor'])
    x = (kuru - lg + ssum(take, ['islak_salon', 'islak_uzun', 'islak_kart'])) * fader[None, :] + lg + ssum(take, ['islak_logo'])
    return x


def master_replica(x, target=-16.0, ceil_db=-2.0, comp=None):
    """Measurer's replica of the scripts' master chain (same in A3 / A4 / A4g). Returns the output and every curve it applied,
    so the same LINEAR chain (filters, balance curve, scalar gain, limiter gain curve) can be applied to one component alone.
    comp: optional component(s) (2, N) passed through the identical linear chain -> its exact share of the delivered file."""
    hp = ss.butter(2, 23.0, 'high', fs=SR, output='sos')
    shp = ss.butter(2, 120.0, 'high', fs=SR, output='sos')

    def lin1(v):
        v = ss.sosfilt(hp, v, axis=-1)
        mid, side = (v[0] + v[1]) / 2, (v[0] - v[1]) / 2
        side = ss.sosfiltfilt(shp, side)
        return np.vstack([mid + side, mid - side])

    x1 = lin1(x)
    x1 = x1 - x1.mean(axis=1, keepdims=True)
    nb = N // BAR
    r = np.array([np.log(np.sqrt((np.mean(x1[1, i * BAR:(i + 1) * BAR] ** 2) + 1e-12) / (np.mean(x1[0, i * BAR:(i + 1) * BAR] ** 2) + 1e-12))) for i in range(nb)])
    r = np.clip(np.convolve(np.pad(r, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid'), -0.17, 0.17)
    curve = np.interp(np.arange(N), (np.arange(nb) + 0.5) * BAR, r)
    bal = np.vstack([np.exp(curve / 2), np.exp(-curve / 2)])
    f0, f1 = int(71.0 * SR), int(71.5 * SR)
    fade = np.ones(N)
    fade[f0:f1] = 0.5 + 0.5 * np.cos(np.pi * np.arange(f1 - f0) / (f1 - f0))
    fade[f1:] = 0.0
    fade[0] = 0.0
    x2 = x1 * bal * fade[None, :]

    def limit(v):
        ceil = 10 ** (ceil_db / 20.0)
        pk = np.max(np.abs(v), axis=0)
        need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
        w = int(0.006 * SR)
        from scipy.ndimage import minimum_filter1d
        g = minimum_filter1d(need, size=2 * w + 1, mode='nearest')
        win = np.hanning(2 * w + 1)
        g = np.convolve(np.pad(g, w, mode='edge'), win / win.sum(), mode='valid')
        g = np.minimum(g, need)
        return v * g[None, :], g

    gain = 1.0
    y, g = x2, np.ones(N)
    for _ in range(4):
        l = integrated(y)
        k = 10 ** ((target - l) / 20.0)
        x2 = x2 * k
        gain *= k
        y, g = limit(x2)
    out = dict(y=y, gain_db=float(db20(gain)), g=g, bal=bal, fade=fade)
    if comp is not None:
        cs = comp if isinstance(comp, (list, tuple)) else [comp]
        res = [lin1(c) * bal * fade[None, :] * gain * g[None, :] for c in cs]
        out['comp'] = res if isinstance(comp, (list, tuple)) else res[0]
    return out


def jdump(obj, name):
    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))
    with open(OUT + name, 'w') as f:
        json.dump(obj, f, indent=1, default=conv)
