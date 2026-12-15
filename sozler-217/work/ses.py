# ses.py — kodla üretilen yumuşak efektler + okuyucu sesi; seviyeler: ses −16 LUFS, efekt ≥18 LU kısık ve konuşmada
# 4,5 dB bastırılmış; son miks −14 LUFS, ≤ −1 dBTP, 48 kHz stereo. Müzik / tonal zemin yok.
import json, subprocess as sp, numpy as np, re, os
from scipy.signal import butter, sosfilt, sosfiltfilt
import zaman as Z

SR = 48000
N = int(Z.BITIS * SR)
OUT = 'cikti'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2170)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)

def pink(n):
    w = rng.normal(0, 1, n)
    X = np.fft.rfft(w); f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1
    return np.fft.irfft(X / np.sqrt(f), n) / 30

def env(n, a, r, shape=2.0):
    """yumuşak (yükseltilmiş kosinüs) giriş a sn, çıkış r sn"""
    e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, na))) ** (shape / 2)
    e[-nr:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, nr))) ** (shape / 2)
    return e

def nefes(d, f0=300, f1=1400, a=0.45, r=None):
    """hava geçişi: frekansı kayan bant geçiren pembe gürültü"""
    n = int(d * SR); r = r or d - a
    x = pink(n + SR)[:n]
    out = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        u = i / n; fc = f0 * (f1 / f0) ** (np.sin(np.pi * u) ** 1.2)
        j = slice(max(0, i - 2048), min(n, i + seg))
        y = bp(x[j], fc * 0.55, min(fc * 1.8, 9000), 2)
        out[i:i + seg] = y[-len(out[i:i + seg]):]
    return lp(out, 6000) * env(n, a, r)

def alev(d=1.0):
    n = int(d * SR); x = lp(pink(n), 520, 3)
    return x * env(n, 0.12, d - 0.12, 3.0) * 1.6

def kagit(d=0.6, dens=260, f0=1800, f1=4800):
    """kâğıt hışırtısı: seyrek, yumuşatılmış çıtırtılar + hafif hava"""
    n = int(d * SR); x = np.zeros(n)
    k = rng.poisson(dens * d)
    for p in rng.integers(0, n - 400, k):
        L = rng.integers(60, 380); x[p:p + L] += rng.normal(0, 1, L) * np.hanning(L) * rng.uniform(0.2, 1)
    x = bp(x, f0, f1, 2) * 0.5 + bp(pink(n), 400, 2500) * 1.2
    return lp(x, 7000) * env(n, 0.08, d * 0.6)

def kanat(d=0.8, hz=9.0, f=(500, 2600)):
    """kanat çırpışı: yumuşak hava atımları"""
    n = int(d * SR); t = np.arange(n) / SR
    am = np.clip(np.sin(2 * np.pi * hz * t), 0, 1) ** 2.5
    x = bp(pink(n), *f) * am
    return lp(x, 5000) * env(n, 0.05, d * 0.5)

def ruzgar(d, f=700, depth=0.45, per=5.0):
    n = int(d * SR); t = np.arange(n) / SR
    m = 1 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * t / per + rng.uniform(0, 6)))
    return lp(hp(pink(n), 60), f, 2) * m

def su(d):
    n = int(d * SR)
    x = bp(rng.normal(0, 1, n), 350, 2600, 2)
    am = lp(np.abs(rng.normal(0, 1, n)), 18, 2); am = am / (am.max() + 1e-9)
    return lp(x * (0.35 + am), 4500) * 0.35

def ugultu(d):
    """uzak kalabalık mırıltısı (anlaşılmaz, tonal değil)"""
    n = int(d * SR); x = np.zeros(n)
    for k in range(10):
        a = lp(np.abs(rng.normal(0, 1, n)), rng.uniform(3, 6), 2); a /= a.max() + 1e-9
        x += bp(rng.normal(0, 1, n), rng.uniform(250, 400), rng.uniform(900, 1500), 2) * a
    return lp(x, 2500) * 0.25

TR = np.zeros((N, 2))
def koy(sig, t, gain_db=0.0, pan=0.0):
    i = int(t * SR); g = 10 ** (gain_db / 20)
    sig = sig[:max(0, N - i)]
    L = np.cos((pan + 1) * np.pi / 4); R = np.sin((pan + 1) * np.pi / 4)
    TR[i:i + len(sig), 0] += sig * g * L * 1.41
    TR[i:i + len(sig), 1] += sig * g * R * 1.41

def yatak(sig, t0, t1, gain_db, fade=0.35):
    n = min(int((t1 - t0) * SR), len(sig)); s = sig[:n] * env(n, fade, fade)
    koy(s, t0, gain_db)

def norm(x):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)

# ---- yataklar (çok kısık, sahneyle değişir)
yatak(norm(ruzgar(9.0, 600)), 0.0, 8.65, -12)                  # A gece rüzgârı
yatak(norm(ruzgar(5.4, 650, per=3.4)), 8.45, 13.70, -12.5)      # B servili yer
yatak(norm(ruzgar(5.8, 800)), 13.50, 19.20, -13.5)              # C şehir üstü rüzgâr
yatak(norm(ruzgar(1.3, 400)), 19.00, 20.30, -16)                # D oda (çok sessiz)
yatak(norm(su(9.8)), 20.10, 29.85, -14)                         # D bahçe ırmağı
yatak(norm(ruzgar(9.8, 900, per=4)), 20.10, 29.85, -15)
yatak(norm(ugultu(3.6)), 29.65, 33.10, -11.5, fade=0.3)         # E kalabalık, yolcu sıyrılınca söner
yatak(norm(ruzgar(4.0, 700)), 31.20, 34.80, -14.5)              # E şafak patikası
yatak(norm(ruzgar(10.6, 850, per=4.5)), 34.60, 45.10, -14, fade=0.6)   # F + kapanış: sabah esintisi

# ---- olaylar
koy(norm(alev(1.1)), 0.95, -4)                                   # fener yanar
koy(norm(nefes(1.6, 220, 1200, a=0.55)), 4.55, -6)               # ışık öne yayılır
koy(norm(kagit(0.7)), 10.32, -9)                                 # kuyu ağzı kapıya dönüşür (kâğıt katlanışı)
koy(norm(nefes(1.0, 260, 1000, a=0.35)), 10.36, -10)
koy(norm(nefes(1.4, 200, 1100, a=0.4)), 12.25, -6.5)             # kapı açılır, itme
for k, t in enumerate((14.90, 15.30, 15.70)):                    # pencereler (çok hafif)
    koy(norm(kagit(0.25, dens=120, f0=1500, f1=3800)), t - 0.02, -15 + k, pan=(-0.3, 0.1, 0.35)[k])
koy(norm(nefes(2.2, 180, 900, a=0.9)), 16.30, -7)                # geri çekilme
for t in (17.80, 18.22, 18.64):                                  # parmaklıklar kademeli iner
    koy(norm(kagit(0.32, dens=180, f0=1300, f1=3400)), t - 0.02, -12)
koy(norm(kanat(0.5, 11)), 19.55, -14)                            # kafeste huzursuz çırpınma
koy(norm(kagit(0.35, dens=150)), 20.05, -12)                     # kafes kapısı
koy(norm(kanat(1.1, 8.5)), 20.15, -8)                            # kuş çıkar
koy(norm(nefes(1.8, 240, 1000, a=0.6)), 20.20, -10)
koy(norm(nefes(1.2, 260, 900, a=0.45)), 22.40, -11)              # ağaca döner
koy(norm(kanat(0.45, 7.5)), 24.80, -10)                          # dala konar, kanat toplar
koy(norm(kagit(0.3, dens=90, f0=900, f1=2600)), 25.05, -15)
koy(norm(kanat(1.2, 8.0)), 28.40, -8)                            # havalanır, sürüye katılır
koy(norm(nefes(1.6, 220, 950, a=0.5)), 28.50, -10)
koy(norm(nefes(1.6, 200, 900, a=0.6)), 31.25, -9)                # yolcu sıyrılır
koy(norm(nefes(1.4, 160, 700, a=0.7)), 31.70, -14)               # sis perdesi
for k, t in enumerate((35.80, 36.20, 36.60)):                    # çiçekler açar
    koy(norm(kagit(0.3, dens=110, f0=1200, f1=3200)), t - 0.02, -15, pan=(-0.25, 0.25, 0.0)[k])
koy(norm(nefes(2.0, 180, 850, a=0.8)), 36.95, -9)                # ileri süzülme
koy(norm(nefes(2.4, 120, 600, a=1.0)), 37.90, -10)               # güneş doğar: sıcak hava kabarması
koy(norm(nefes(1.4, 150, 700, a=0.6)), 40.15, -11)               # kapanışa geçiş

TR = lp(TR.T, 8500, 4).T                                         # 8,5 kHz üstü kısık

# ---- konuşma bastırması (kelime aralıkları)
W = json.load(open('kelimeler.json', encoding='utf-8'))
duck = np.zeros(N)
for w in W:
    a, b = int((w['s'] + Z.OFS - 0.08) * SR), int((w['e'] + Z.OFS + 0.12) * SR)
    duck[max(0, a):b] = 1
# 0,35 sn'den kısa boşlukları doldur
gap = int(0.35 * SR); i = 0
on = np.flatnonzero(np.diff(duck) != 0)
d2 = duck.copy()
st = None
for k in range(len(duck) // 2400):
    pass
from scipy.ndimage import binary_closing
d2 = binary_closing(duck > 0, structure=np.ones(gap)).astype(float)
g_db = -4.5 * d2
# yumuşatma: atak 0,15 / bırakma 0,4 sn (tek kutuplu)
sm = np.zeros(N); a_att = np.exp(-1 / (0.15 * SR)); a_rel = np.exp(-1 / (0.4 * SR))
# hızlı vektörel: aşağı-yukarı ayrı süzgeç yaklaşımı
from scipy.signal import lfilter
down = lfilter([1 - a_att], [1, -a_att], g_db)
up = lfilter([1 - a_rel], [1, -a_rel], g_db)
sm = np.minimum(down, up)
TR *= (10 ** (sm / 20))[:, None]

def wav(path, x):
    x = np.clip(x, -1, 1)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', path],
           input=x.astype(np.float32).tobytes(), check=True)

def lufs(path):
    o = sp.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
    return I, P

# ---- okuyucu: 70 Hz altı süzülür, 0,5 sn kaydırılır, −16 LUFS
raw = sp.run(['ffmpeg', '-v', 'error', '-i', '../in/030_Sozler_17Soz.mp3', '-af', 'highpass=f=70', '-ar', str(SR), '-ac', '2',
              '-f', 'f32le', '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
V = np.zeros((N, 2)); i0 = int(Z.OFS * SR); V[i0:i0 + len(v)] = v[:N - i0]
wav(f'{OUT}/_ses.wav', V); Iv, _ = lufs(f'{OUT}/_ses.wav')
V *= 10 ** ((-16 - Iv) / 20)
wav(f'{OUT}/_efekt.wav', TR); Ie, _ = lufs(f'{OUT}/_efekt.wav')
TR *= 10 ** ((-35.0 - Ie) / 20)                                  # efekt yatağı −35 LUFS (sesin 19 LU altı)
wav(f'{OUT}/ses_16.wav', V); wav(f'{OUT}/efekt_35.wav', TR)
print('ses', lufs(f'{OUT}/ses_16.wav'), 'efekt', lufs(f'{OUT}/efekt_35.wav'))
M = V + TR
wav(f'{OUT}/_miks.wav', M); Im, _ = lufs(f'{OUT}/_miks.wav')
M *= 10 ** ((-13.45 - Im) / 20)
wav(f'{OUT}/_miks14.wav', M)
# gerçek tepe sınırlayıcı: 4x örnekleme üzerinde yumuşak sınırlama, sonra 48 kHz
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/_miks14.wav', '-af',
        'aresample=192000,alimiter=limit=0.84:attack=4:release=80:level=false:asc=1,aresample=48000',
        '-c:a', 'pcm_s24le', f'{OUT}/miks.wav'], check=True)
print('miks', lufs(f'{OUT}/miks.wav'))
