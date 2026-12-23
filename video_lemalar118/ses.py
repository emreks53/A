# ses.py — okuyuş (−16 LUFS, 70 Hz altı süzülür) + yumuşak efekt yatağı (≥18 LU kısık, konuşmada 4,5 dB bastırılır)
# son miks −14 LUFS, tepe ≤ −1 dBTP, 48 kHz stereo → ses_miks.wav
import json, subprocess as sp, numpy as np, re
from scipy.signal import butter, sosfilt, sosfiltfilt

SR = 48000
Z = json.load(open('zaman.json', encoding='utf-8'))
SON = 87.40                       # kapanış dahil video süresi
N = int(round(SON * SR))
rng = np.random.default_rng(118)

def oku(yol):
    raw = sp.run(['ffmpeg', '-v', 'error', '-i', yol, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                 capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)

def yaz(yol, x):
    x = np.clip(x, -1, 1).astype(np.float32)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', yol],
           input=x.tobytes(), check=True)

def lufs(x):
    yaz('/tmp/_olc.wav', x)
    o = sp.run(['ffmpeg', '-hide_banner', '-i', '/tmp/_olc.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
               capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
    tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
    return I, tp

def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=4):
    return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x, axis=0)

def gurultu(n):
    return rng.normal(0, 1, (n, 2))
def pembe(n):
    w = rng.normal(0, 1, (n, 2))
    # Paul Kellet pembe gürültü yaklaşığı
    b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786]); a = np.array([1, -2.494956002, 2.017265875, -0.522189400])
    from scipy.signal import lfilter
    return lfilter(b, a, w, axis=0) * 8

def smoothstep(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)

fx = np.zeros((N, 2))
def ekle(t, x, kazanc_db=0.0, pan=0.0):
    i = int(round(t * SR)); j = min(N, i + len(x))
    if j <= i or i >= N: return
    g = 10 ** (kazanc_db / 20)
    L, R = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    x = x[: j - i] * g
    fx[i:j, 0] += x[:, 0] * L * 1.414; fx[i:j, 1] += x[:, 1] * R * 1.414

def zarf_yolculuk(n, ta, td):
    """kamera hızı profili: ta'da hızlanır, td'de yavaşlar (sin² benzeri)"""
    t = np.arange(n) / SR; T = n / SR
    up = np.sin(np.pi / 2 * np.clip(t / ta, 0, 1)) ** 2
    dn = np.sin(np.pi / 2 * np.clip((T - t) / td, 0, 1)) ** 2
    return np.minimum(up, dn)

# ---------------------------------------------------------------- efekt türleri
def suzulme(sure, ta, td, parlak=1.0):
    """hava süzülmesi (kamera yolculuğu): alçak + orta bant, hızla parlaklaşır"""
    n = int(sure * SR); e = zarf_yolculuk(n, ta, td)[:, None]
    g = gurultu(n)
    alcak = bp(g, 140, 520); orta = bp(g, 450, 1800 * parlak)
    x = alcak * (0.7 * e) + orta * (0.55 * e ** 2)
    return lp(x, 8500)

def savrulma(sure=0.38):
    """kesmede çok kısa yumuşak hava savrulması (kesme anında biter)"""
    n = int(sure * SR); t = np.arange(n) / n
    e = (t ** 2.2) * (1 - smoothstep((t - 0.9) / 0.1))
    x = bp(gurultu(n), 600, 3200) * e[:, None]
    return lp(x, 8000)

def kanat(sure=1.3, hiz=6.8):
    """uzaktan geçen güvercin kanatları: yumuşak, seyrek hışırtı darbeleri"""
    n = int(sure * SR); out = np.zeros((n, 2)); t = 0.0
    while t < sure - 0.06:
        m = int(0.05 * SR); i = int(t * SR)
        b = bp(gurultu(m), 500, 3000) * (np.hanning(m) ** 1.5)[:, None]
        out[i:i + m] += b * rng.uniform(0.6, 1.0)
        t += 1 / hiz * rng.uniform(0.9, 1.1)
    ee = np.sin(np.pi * np.arange(n) / n) ** 0.8
    return lp(out * ee[:, None], 7500)

def husirti(anlar, t0):
    """gül açılışları: her adımda çok kısa yaprak/kumaş hışırtısı (tek efekt olarak bir grup)"""
    son = max(anlar) - t0 + 0.4; n = int(son * SR); out = np.zeros((n, 2))
    for a in anlar:
        m = int(0.16 * SR); i = int((a - t0) * SR)
        tt = np.arange(m) / SR
        e = (1 - np.exp(-tt / 0.012)) * np.exp(-tt / 0.05)
        b = bp(gurultu(m), 1800, 6500) * e[:, None] + bp(gurultu(m), 400, 1200) * (0.5 * e)[:, None]
        out[i:i + m] += b * rng.uniform(0.75, 1.0)
    return lp(out, 8500)

def tahta_tik(f1=420, f2=980):
    """yumuşak ahşap 'tok' (kilit, ahşap kapı): sönümlü iki rezonans, metalik değil"""
    m = int(0.18 * SR); t = np.arange(m) / SR
    s = (np.sin(2 * np.pi * f1 * t) * np.exp(-t / 0.035) + 0.45 * np.sin(2 * np.pi * f2 * t) * np.exp(-t / 0.02))
    s *= (1 - np.exp(-t / 0.002))
    s += 0.15 * bp(rng.normal(0, 1, m), 300, 2500) * np.exp(-t / 0.01)
    return lp(np.stack([s, s], 1), 6000)

def kapi_acilis(sure=1.6):
    """ahşap kanatların yumuşak sürtünmesi + açılan bahçenin havası"""
    n = int(sure * SR); t = np.arange(n) / SR
    surt = bp(gurultu(n), 110, 480) * (np.sin(np.pi * np.clip(t / 0.95, 0, 1)) ** 2)[:, None]
    hava = bp(gurultu(n), 400, 2600) * (smoothstep((t - 0.3) / 0.6) * (1 - smoothstep((t - 0.9) / 0.7)))[:, None]
    return lp(0.8 * surt + 0.5 * hava, 8000)

def kabarma(sure=1.2, lo=300, hi=2200):
    """hafif hava kabarması (açılım, geçiş)"""
    n = int(sure * SR); t = np.arange(n) / n
    e = np.sin(np.pi * t) ** 2
    return lp(bp(gurultu(n), lo, hi) * e[:, None], 8000)

# ---------------------------------------------------------------- yerleşim (zaman.json'dan)
YOLCULUK = {1.6: (1.6, 5.4, 1.2, 2.0), 11.5: (11.5, 14.6, 1.2, 1.9), 19.0: (19.0, 22.9, 1.2, 1.4),
            33.7: (33.7, 36.9, 1.2, 2.0), 46.4: (46.4, 54.9, 1.6, 3.6), 58.0: (58.0, 66.7, 1.4, 3.6),
            70.7: (70.7, 73.68, 1.2, 1.7)}
ITIS = {6.3: (6.3, 8.2, 0.7, 1.2), 16.2: (16.2, 18.4, 0.9, 1.3), 40.8: (40.8, 44.0, 1.0, 1.5)}
KAYMA = {28.4: (28.4, 33.2, 1.6, 2.4), 43.9: (43.9, 45.2, 0.5, 0.8)}
GULLER = {26.6: [26.6], 29.1: [29.1, 29.5], 41.9: [41.9],
          52.0: [52.0, 52.4, 52.8, 53.2], 55.8: [55.8, 56.2, 56.6, 57.0, 57.4, 57.8],
          61.5: [61.5, 61.9, 62.3, 62.7, 63.1], 63.9: [63.9], 81.4: [81.4, 81.8, 82.2]}
efekt_say = 0
olay_say = 0
for o in Z['olaylar']:
    t, tur = o['t'], o['tur']
    if tur == 'ikincil': continue
    olay_say += 1
    s = None
    if tur == 'yolculuk':
        a, b, ta, td = YOLCULUK[t]; s = (a, suzulme(min(b, SON) - a, ta, td), -2.0, 0.0)
    elif tur == 'itis':
        a, b, ta, td = ITIS[t]; s = (a, suzulme(b - a, ta, td, 0.8), -6.0, 0.0)
    elif tur == 'kayma':
        a, b, ta, td = KAYMA[t]; s = (a, suzulme(b - a, ta, td, 0.7), -8.0, 0.1)
    elif tur == 'kesme' and t > 0:
        s = (t - 0.38, savrulma(), -12.0, 0.0)
    elif tur == 'guvercin':
        s = (t + 0.5, kanat(), -10.0, 0.25)
    elif tur == 'gul':
        k = min(GULLER, key=lambda g: abs(g - t)); s = (GULLER[k][0], husirti(GULLER[k], GULLER[k][0]), -9.0, 0.0)
    elif tur == 'acilim':
        s = (t - 0.2, kabarma(1.4), -10.0, 0.15)
    elif tur == 'anahtar':
        s = (t - 0.02, kabarma(0.45, 900, 4000), -14.0, 0.1)
    elif tur == 'kol':
        s = (76.12, tahta_tik(), -11.0, 0.12)        # anahtar kilide oturur
    elif tur == 'donus':
        s = (78.68, tahta_tik(360, 820), -13.0, 0.12)     # anahtar kilitte döner: yumuşak ahşap ses
    elif tur == 'kapi':
        s = (t, kapi_acilis(), -3.0, 0.1)
    if s:
        ekle(s[0], s[1], s[2], s[3]); efekt_say += 1
# kapanışa geçiş (zaman atlaması) — yumuşak kabarma
ekle(Z['gecis_bas'] - 0.2, kabarma(1.3, 250, 1600), -12.0); efekt_say += 1; olay_say += 1

# ---------------------------------------------------------------- ortam yatağı (gürültü tabanlı; ezgisiz)
yatak = np.zeros((N, 2))
tt = np.arange(N) / SR
hava = lp(hp(pembe(N), 120), 1300) * (0.85 + 0.15 * np.sin(2 * np.pi * tt / 9.0))[:, None]
su = bp(gurultu(N), 260, 1300)
su_mod = np.zeros(N)
for f, ph in [(0.37, 0.1), (0.61, 0.5), (0.83, 0.8)]:
    su_mod += np.maximum(0, np.sin(2 * np.pi * (f * tt + ph))) ** 3
su = su * (0.25 + 0.4 * su_mod / 3)[:, None]
def bolge(a, b, kenar=0.06):
    return (smoothstep((tt - a) / kenar + 0.5) * (1 - smoothstep((tt - b) / kenar + 0.5)))[:, None]
GB = Z['gecis_bas']
dis = 1.0 * (bolge(0, 14.85) + bolge(18.6, GB)) + 0.45 * bolge(14.85, 18.6) + 0.5 * bolge(GB, SON)
yatak += hava * dis
yatak += su * (bolge(8.2, 14.85) + bolge(54.1, 65.9)) * 0.9
basla = smoothstep(tt / 0.6); bit = 1 - smoothstep((tt - (SON - 1.2)) / 1.1)
yatak *= (basla * bit)[:, None]
# yatak, efektlerin ~12 dB altında
I_fx, _ = lufs(fx); I_y, _ = lufs(yatak)
yatak *= 10 ** (((I_fx - 12) - I_y) / 20)
bed = fx + yatak

# ---------------------------------------------------------------- okuyuş
ses = hp(oku('ses.mp3'), 70, 2)
ses = np.vstack([ses, np.zeros((max(0, N - len(ses)), 2))])[:N]
I_s, _ = lufs(ses)
ses *= 10 ** ((-16.0 - I_s) / 20)

# konuşma maskesi → bastırma (4,5 dB), 80 ms atak / 300 ms bırakma
K = json.load(open('kelimeler.json', encoding='utf-8'))
mask = np.zeros(N)
for w in K:
    a, b = int((w['s'] - 0.05) * SR), int((w['e'] + 0.1) * SR)
    mask[max(0, a):min(N, b)] = 1
# 0,35 sn'den kısa boşlukları kapat
i = 0; idx = np.flatnonzero(np.diff(mask) != 0)
segs = np.split(np.arange(N), idx + 1)
for sg in segs:
    if mask[sg[0]] == 0 and 0 < sg[0] and sg[-1] < N - 1 and len(sg) < 0.35 * SR:
        mask[sg] = 1
g = np.ones(N); hedef = 10 ** (-4.5 / 20)
cur = 1.0; at, rl = np.exp(-1 / (0.08 * SR)), np.exp(-1 / (0.30 * SR))
dh = np.where(mask > 0, hedef, 1.0)
# hızlı tek kutuplu izleyici (vektörel yaklaşık: blok blok)
from scipy.signal import lfilter
asagi = lfilter([1 - at], [1, -at], dh); yukari = lfilter([1 - rl], [1, -rl], dh)
g = np.where(dh < 1, np.minimum(asagi, yukari), np.maximum(asagi, yukari))
g = np.clip(g, hedef, 1.0)

# efekt yatağı seviyesi: okuyuştan ≥18 LU kısık (−36 LUFS hedefi)
I_b, _ = lufs(bed)
bed *= 10 ** ((-35.0 - I_b) / 20)
bed_d = bed * g[:, None]
I_bd, _ = lufs(bed_d)

miks = ses + bed_d
I_m, _ = lufs(miks)
miks *= 10 ** ((-13.7 - I_m) / 20)
yaz('ses_miks_ham.wav', miks)
# 4× örneklemede tepe sınırlayıcı (gerçek tepe ≤ −1 dBTP)
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'ses_miks_ham.wav', '-af',
        'aresample=192000,alimiter=limit=0.83:attack=4:release=60:level=disabled,aresample=48000',
        '-c:a', 'pcm_s24le', 'ses_miks.wav'], check=True)
yaz('efekt_yatagi.wav', bed_d)
I_f, tp_f = lufs(oku('ses_miks.wav'))
I_v, _ = lufs(ses * 10 ** ((-14.0 - I_m) / 20))
print(f'okuyuş {I_s:.1f}→-16.0 LUFS | efekt yatağı (bastırılmış) {I_bd:.1f} LUFS (okuyuştan {-16.0 - I_bd:.1f} LU kısık)')
print(f'son miks {I_f:.1f} LUFS, gerçek tepe {tp_f:.1f} dBTP | efekt {efekt_say} ≤ olay {olay_say}')
