# ses.py — okuyuş (−16 LUFS, 70 Hz altı SIFIR FAZLA süzülür) + yer yer değişen bahçe ortamı + görülen harekete bağlı yumuşak efektler
# güllerin, kanat inişlerinin ve kamera hızının zamanı ve yeri sahnelerin kendisinden gelir (ses_veri.py → ses_veri.json); elle yazılmış ikinci bir zaman tablosu yoktur
# her efektin seviyesi doğrudan okuyuşa göre verilir: ekle(t, x, LU) → en güçlü 400 ms'si okuyuştan LU kadar kısık
# müzik, ezgi, ritim yok. Son miks −14 LUFS, tepe ≤ −1 dBTP, 48 kHz stereo → ses_miks.wav
import json, subprocess as sp, numpy as np, re, sys
from scipy.signal import butter, sosfilt, sosfiltfilt, stft, istft, lfilter, fftconvolve
from cizim_kapi import kapi_aci, GIRIS, CEVIR          # anahtarın ve kapının sesi çizilen hareketin kendisini izler

SR = 48000
Z = json.load(open('zaman.json', encoding='utf-8'))
K = json.load(open('kelimeler.json', encoding='utf-8'))
V = json.load(open('ses_veri.json', encoding='utf-8'))
SON = Z['son']                    # kapanış dahil video süresi
N = int(round(SON * SR))
tt = np.arange(N) / SR
SES_LUFS = -16.0
rng = np.random.default_rng(118)

def oku(yol):
    raw = sp.run(['ffmpeg', '-v', 'error', '-i', yol, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
def yaz(yol, x, bicim='pcm_s24le'):
    """pcm_f32le: 0 dBFS üstü tepeler KIRPILMAZ (sınırlayıcıya sağlam gider)"""
    if bicim != 'pcm_f32le': x = np.clip(x, -1, 1)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', bicim, yol], input=x.astype(np.float32).tobytes(), check=True)
def lufs(x):
    yaz('_olc.wav', x, 'pcm_f32le')
    o = sp.run(['ffmpeg', '-hide_banner', '-i', '_olc.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
def kagirlik(x):                  # BS.1770 K ağırlığı (48 kHz)
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    return lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y, axis=0)
def anlik(x, pencere=0.4):
    """anlık yükseklik eğrisi (LUFS), her örnek için pencere ortası"""
    p = (kagirlik(x) ** 2).sum(1); w = int(pencere * SR); c = np.concatenate([[0], np.cumsum(np.pad(p, (w // 2, w - w // 2)))])
    return -0.691 + 10 * np.log10(np.maximum(c[w:] - c[:-w], 0)[:len(x)] / w + 1e-14)

# ---------------------------------------------------------------- yapı taşları
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=1): return sosfilt(butter(o, [a, b], 'bandpass', fs=SR, output='sos'), x, axis=0)
def yumusak(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def can(u, tepe=0.4):             # sin² ile yükselen, cos² ile sönen çan (0..1)
    return np.where(u < tepe, np.sin(np.pi / 2 * np.clip(u / tepe, 0, 1)) ** 2, np.cos(np.pi / 2 * np.clip((u - tepe) / (1 - tepe), 0, 1)) ** 2)
def panla(m, p):
    a = (np.asarray(p) + 1) * np.pi / 4; return np.stack([m * np.cos(a), m * np.sin(a)], 1) * 1.414
def titrek(n, fm):                # düzensiz 0..1 kıpırtı
    r = np.abs(sosfiltfilt(butter(2, fm, 'lowpass', fs=SR, output='sos'), rng.normal(0, 1, n + 9600))[4800:4800 + n]); return (r / (r.max() + 1e-9)) ** 0.8
def yavas(n, a, b, std=1.0):      # çok yavaş düzensiz eğri (a–b Hz)
    q = sosfiltfilt(butter(1, [a, b], 'bandpass', fs=1000, output='sos'), rng.normal(0, 1, n // 48 + 4000))[2000:2002 + n // 48]
    return std * np.interp(np.arange(n), np.arange(len(q)) * 48, q / (q.std() + 1e-9))
def tepe(n, fc, gen, alt=1.0, ust=1.4, kor=0.3, nfft=2048, altkes=150):
    """tepesi gezen gürültü: fc(t) merkez (Hz), gen(t) genlik; alt/ust: iki yandaki eğim (×6 dB/oktav); kor: sol-sağ ortaklığı"""
    fc = np.broadcast_to(np.asarray(fc, float), (n,)); c = rng.normal(0, 1, n + nfft); out = []
    for _ in range(2):
        f, t, X = stft(np.sqrt(kor) * c + np.sqrt(1 - kor) * rng.normal(0, 1, n + nfft), SR, nperseg=nfft, noverlap=nfft * 3 // 4)
        F = np.maximum(f, 20)[:, None] / fc[np.clip((t * SR).astype(int), 0, n - 1)][None]
        X *= 1 / np.sqrt(F ** (-2 * alt) + F ** (2 * ust)) / np.sqrt(1 + (altkes / np.maximum(f, 1)) ** 8)[:, None]
        out.append(istft(X, SR, nperseg=nfft, noverlap=nfft * 3 // 4)[1][:n])
    y = np.stack(out, 1); return y / np.sqrt((y ** 2).mean()) * np.broadcast_to(np.asarray(gen, float), (n,))[:, None]
_HF = np.geomspace(500, 9000, 14); _HV = [(lambda y: y / y.std())(bp(rng.normal(0, 1, SR * 2), f / 1.45, min(f * 1.45, 20000), 2)) for f in _HF]
def taneler(n, oran, siddet, f0, f1, ms, yay):
    """yaprak/taç yaprağı temasları: saniyede oran(t) adet, ms uzunlukta, f0–f1 Hz bandında minik gürültü taneleri"""
    out = np.zeros((n, 2)); c = np.cumsum(np.broadcast_to(np.asarray(oran, float), (n,)) / SR); sd = np.broadcast_to(np.asarray(siddet, float), (n,))
    lo, hi = np.searchsorted(_HF, [f0 * 0.98, f1 * 1.02])
    for i in np.searchsorted(c, np.sort(rng.uniform(0, c[-1], rng.poisson(c[-1])))):
        m = int(rng.uniform(*ms) * SR / 1000); p = _HV[int(rng.integers(lo, max(lo + 1, hi)))]; j0 = int(rng.integers(0, len(p) - m)); j = min(n, i + m)
        out[i:j] += panla(p[j0:j0 + m] * np.hanning(m) * sd[min(i, n - 1)] * np.exp(rng.normal(-0.2, 0.65)), rng.uniform(-yay, yay))[:j - i]
    return out
def birim(x): return x / (np.sqrt((x ** 2).mean()) + 1e-12)

def pan_(x): return float(np.clip((x - 540) / 540, -1, 1))

# ---------------------------------------------------------------- efektler (hepsi gürültü tabanlı; perdesiz, metalsiz, ritimsiz)
def hisirti(sure=0.65, fc=1200, fm=22, d=0.6, tane=0.35, pan=0.0):
    """gül açılışı: taç yaprağının/kâğıdın yumuşak hışırtısı. 0,25 sn'de yükselir, 0,40 sn'de söner; vuruş gibi duyulmaz"""
    n = int((sure + 0.05) * SR); e = can(np.arange(n) / SR / sure, 0.38)
    y = birim(tepe(n, fc * (0.8 + 0.4 * e), e * ((1 - d) * 0.45 + d * titrek(n, fm)), 1.0, 1.4, 0.5, 512))
    y = y + tane * birim(taneler(n, 120 * e + 1e-6, np.sqrt(e), 1500, 5000, (3, 9), 0.25))
    return lp(y * panla(np.ones(1), pan), 7000)
def gul_obegi(guller, t0):
    """guller: [(an, ekran_x, boy)] → hepsi tek yumuşak hışırtı bulutu; her hışırtının tepesi gülün tam açıldığı ana (an+0,15) gelir"""
    n = int((max(a for a, _, _ in guller) - t0 + 1.2) * SR); y = np.zeros((n, 2))
    for a, x, b in guller:
        s = rng.uniform(0.55, 0.95); h = hisirti(s, rng.uniform(1000, 1500), pan=pan_(x) * 0.55) * b
        i = max(0, int((a + 0.15 - 0.38 * s - t0 + rng.uniform(-0.06, 0.10)) * SR)); j = min(n, i + len(h)); y[i:j] += h[:j - i]
    return y
def cirpis(ms=110):
    """bir kanat çırpışı: yumuşak hava itişi (120–1200 Hz) + tüy hışırtısı"""
    n = int(ms * SR / 1000); e = can(np.arange(n) / n, 0.35)
    y = lp(bp(rng.normal(0, 1, n + 4800), 120, 1200), 1200, 1)[4800:] * e; z = bp(rng.normal(0, 1, n + 480), 1800, 5200)[480:] * e ** 2
    return y / np.abs(y).max() + 0.5 * z / np.abs(z).max()
def suru(vuruslar, t0):
    """vuruslar: [(an, ekran_x, güç)] çizilen kanat iniş (1) ve kalkışlarının (0,45) en hızlı anı; ses tam o anda, kuşun ekrandaki yerinden gelir"""
    n = int((max(v[0] for v in vuruslar) - t0 + 0.3) * SR); y = np.zeros((n, 2)); a, z = min(v[0] for v in vuruslar), max(v[0] for v in vuruslar)
    for t, x, g in vuruslar:
        c = cirpis() * g * np.sin(np.pi * (0.12 + 0.80 * (t - a) / max(z - a, 0.1))) ** 0.8 * rng.uniform(0.7, 1.0); i = int((t - t0 - 0.0385) * SR)
        if 0 <= i < n - len(c): y[i:i + len(c)] += panla(c, pan_(x) * 0.6)
    return lp(y, 6000)
def hava_yolu(hiz, yatay, us=1.3):
    """kamera yolculuğu: yükseklik de renk de kameranın GÖRÜLEN hızını izler (hiz: ekran genişliği/sn, 30 Hz); kamera sağa giderken hava sağdan sola akar"""
    n = int(len(hiz) / 30 * SR); u = np.linspace(0, len(hiz) - 1, n); v = np.interp(u, np.arange(len(hiz)), hiz); vm = v.max(); f1 = 700 + 400 * min(1.0, vm / 0.6) ** 0.5
    h = np.clip((v - v.min()) / (vm - v.min()), 0, 1) if v.min() < 0.6 * vm else v / vm; m = int(0.35 * SR); r = yumusak(np.arange(m) / m); h[:m] *= r; h[-m:] *= r[::-1]
    d = np.exp(yavas(n, 0.4, 1.8, 0.2)); y = tepe(n, (360 + (f1 - 360) * h) * d ** 0.6, h ** us * d, 1.0, 1.4, 0.45, 2048, 140)
    yy = np.interp(u, np.arange(len(yatay)), yatay); o = float((yy * h).sum() / (v * h).sum())                 # −1..1: hareketin ne kadarı yatay
    if abs(o) > 0.25: y *= panla(np.ones(n), o * 0.45 * (1 - 2 * np.cumsum(h) / h.sum()))
    return lp(y, 6500)
def sayfa(sure=0.95, fc=1000):
    """kesme: albüm yaprağı çevrilir gibi yumuşak kâğıt/kumaş; tepesi kesmede (sürenin %45'i), kuyruğu yeni yere taşar"""
    n = int((sure + 0.05) * SR); u = np.arange(n) / SR / sure; e = can(u, 0.45)
    y = birim(tepe(n, fc * (0.7 + 0.5 * np.clip(u, 0, 1)), e * (0.35 * 0.45 + 0.65 * titrek(n, 24)), 1.0, 1.4, 0.5, 512))
    return lp(y + 0.7 * birim(taneler(n, 90 * e + 1e-6, np.sqrt(e), 1500, 5000, (4, 14), 0.35)), 6500)
def giris(t, sure=0.010): return np.sin(np.pi / 2 * np.clip(t / sure, 0, 1)) ** 2      # vuruş değil, dayanma: temas sesleri de yumuşak girer
def tahta(kok, lpf=2200, temas=0.4):
    """yumuşak ahşap teması: 7 uyumsuz, çok sönümlü kip (Q≈4: perde duyulmaz) + kısa temas gürültüsü; 10 ms'lik yumuşak giriş"""
    m = int(0.16 * SR); t = np.arange(m) / SR; s = np.zeros(m)
    for r in (1, 1.62, 2.38, 3.31, 4.72, 6.4, 8.9):
        f = kok * r * rng.uniform(0.96, 1.04); s += np.sin(2 * np.pi * f * t + rng.uniform(-0.6, 0.6)) * np.exp(-t * np.pi * f / 4) * r ** -0.6
    z = bp(rng.normal(0, 1, m), 500, 2600, 2) * np.exp(-t / 0.006); s = s / np.abs(s).max() + temas * z / np.abs(z).max()
    s = lp(s * giris(t), lpf); return s / np.abs(s).max()
def govde(f=700, tau=0.022):
    n = int(0.10 * SR); t = np.arange(n) / SR; y = bp(rng.normal(0, 1, n), 160, f) * np.exp(-t / tau) * giris(t); return y / np.abs(y).max()
def dizi(*p):
    y = np.zeros(int(max(t * SR + len(s) for t, s, _ in p)) + 1)
    for t, s, g in p: i = int(t * SR); y[i:i + len(s)] += s * g
    return np.stack([y, y], 1)
def avlu(x, db=-12, t60=0.28, f=2600):
    """avlu duvarının kısa, yumuşak yankısı: 4 ilk yansıma (9–37 ms) + 0,28 sn'de sönen dağınık kuyruk; kuru 'tak'ı uzaktaki ahşaba çevirir"""
    n = int(1.2 * t60 * SR); t = np.arange(n) / SR; r = lp(rng.normal(0, 1, (n, 2)), f) * (np.exp(-6.9 * t / t60) * (1 - np.exp(-t / 0.010)))[:, None]
    r /= np.sqrt((r ** 2).sum(0).mean())
    for i, (d, k) in enumerate(((0.009, 0.5), (0.017, 0.4), (0.026, 0.33), (0.037, 0.25))): r[int(d * SR), i % 2] += k
    w = lp(np.stack([fftconvolve(x[:, c], r[:, c]) for c in (0, 1)], 1), f, 1); return np.vstack([x, np.zeros((len(w) - len(x), 2))]) + 10 ** (db / 20) * w
def kilide_giris(sure):
    """anahtar deliğe süzülür (çok hafif sürtünme), sonunda yumuşakça dayanır; tepesi sure anında"""
    n = int(sure * SR); e = np.sin(np.pi * np.arange(n) / n) ** 1.3; s = tepe(n, 750 + 350 * e, e * (0.55 + 0.45 * titrek(n, 26)), 1.4, 1.6, 0.7, 512)
    t = dizi((0, tahta(300), 0.38), (0.036, tahta(185), 1.0), (0.036, govde(), 0.35)); y = np.zeros((n + len(t), 2)); y[:n] += 0.13 * s / np.abs(s).max(); i = n - int(0.036 * SR); y[i:i + len(t)] += t
    return y
def kilitte_donme(): return dizi((0, tahta(260), 0.30), (0.045, tahta(170, 2000), 0.9), (0.045, govde(600, 0.026), 0.35))
def kapi_acilis():
    """ahşap kapı, çizilen dönüşün kendisiyle: dil kurtulur (0,02) → kanatlar açısal hızları kadar eşiği sıyırır → yavaşlayıp yerlerine yumuşakça dayanır (sol kanat 2 kare geriden)"""
    n = int(1.65 * SR); t = np.arange(n) / SR; q = np.arange(0, 1.65, 1 / 240); aci = np.array([kapi_aci(x, 0.0) for x in q]); dur = float(q[aci.argmax()])
    hz = np.clip(np.gradient(aci, 1 / 240), 0, None) * (q < dur); h = np.interp(t, q, hz / hz.max())
    s = tepe(n, 170 + 430 * h, h ** 1.2 * (0.45 + 0.55 * titrek(n, 26)), 1.5, 1.6, 0.6, 1024); y = 0.14 * s / np.abs(s).max()
    for a, m, g, p in ((0.02, tahta(190, 1400), 0.42, 0.0), (0.02, govde(480, 0.03), 0.22, 0.0), (dur, tahta(182, 1300), 0.20, 0.25), (dur + 0.067, tahta(170, 1300), 0.20, -0.25)):
        i = int(a * SR); y[i:i + len(m)] += panla(m * g, p)
    return y

# ---------------------------------------------------------------- yerleşim
fx = np.zeros((N, 2)); efekt_say = 0; DOKUM = []
def ekle(t, x, lu, ad=''):
    """x'i, en güçlü 400 ms'si okuyuştan lu LU kısık olacak biçimde t anına koyar (konuşmada ayrıca 4,5 dB bastırılır)"""
    global efekt_say
    pay = np.zeros((SR // 5, 2)); g = 10 ** ((SES_LUFS - lu - anlik(np.vstack([pay, x, pay])).max()) / 20)
    i = int(round(t * SR)); j = min(N, i + len(x)); fx[i:j] += x[:j - i] * g; efekt_say += 1; DOKUM.append((round(t, 2), ad, len(x) / SR, lu))
OLAY = [o for o in Z['olaylar'] if o['tur'] != 'ikincil']; SAHNE = [(s['t0'], s['t1']) for s in Z['sahneler']]
def sahnesi(t): return next(i for i, (a, b) in enumerate(SAHNE) if a <= t < b or b == SAHNE[-1][1])
# kamera yolculukları: seviye görülen en yüksek hızla (ekranın %60'ı/sn → 19,5 LU, %15 → 22, %4 → 25)
for o in OLAY:
    if o['tur'] not in ('yolculuk', 'itis'): continue
    i = sahnesi(o['t']); k = V['kamera'][i]; hz, yt = np.array(k['hiz']), np.array(k['yatay']); a = int(round((o['t'] - k['t0']) * 30)); a = max(0, a - 6)
    sonra = [q['t'] for q in OLAY if q['tur'] in ('yolculuk', 'itis') and q['t'] > o['t'] and sahnesi(q['t']) == i]; b = int(round((sonra[0] - k['t0']) * 30)) if sonra else len(hz)
    p = a + int(hz[a:b].argmax()); dus = np.flatnonzero(hz[p:b] < 0.12 * hz[p]); b = p + int(dus[0]) if len(dus) else b            # hareket sönünce ses de biter
    if o['t'] - k['t0'] < 2.0: a = 0                                                                                             # sahnenin başından beri süren kayma
    ekle(k['t0'] + a / 30, hava_yolu(hz[a:b], yt[a:b]), float(np.interp(np.log(hz[p]), np.log([0.03, 0.04, 0.15, 0.30, 0.60]), [26, 25, 22, 21, 19.5])), 'yolculuk')
for o in Z['olaylar']:
    if o['tur'] == 'kesme': q = rng.uniform(0.80, 1.05); ekle(o['t'] - 0.45 * q, sayfa(q, rng.uniform(850, 1200)), 23.5, 'kesme')
for i in range(len(SAHNE)):
    v = [tuple(q) for k in V['kuslar'] if k['sahne'] == i + 1 for q in k['vurus']]
    if v: t0 = max(0.0, min(q[0] for q in v) - 0.1); ekle(t0, suru(v, t0), 22.5, 'guvercin')
def seyrelt(g, ara=0.2, en=3):
    """kalabalık adımlarda 0,2 sn'de en çok 3 gül seslenir; ekrana yayılmış olanlar seçilir → kesintisiz yumuşak bulut, vuruş yok"""
    out = []; g = sorted(g)
    while g:
        k = [q for q in g if q[0] < g[0][0] + ara]; g = g[len(k):]; k.sort(key=lambda q: q[1]); out += k if len(k) <= en else [k[int(round(j * (len(k) - 1) / (en - 1)))] for j in range(en)]
    return out
GUL = [o['t'] for o in OLAY if o['tur'] == 'gul']
for t, sonra in zip(GUL, GUL[1:] + [1e9]):
    i = sahnesi(t); g = [(q['t'], q['x'], q['boy']) for q in V['guller'] if q['sahne'] == i + 1 and t - 0.15 <= q['t'] < sonra - 0.15]
    b = max(q[2] for q in g); g = seyrelt([(a, x, max(0.55, (s / b) ** 0.5)) for a, x, s in g])
    ekle(t - 0.2, gul_obegi(g, t - 0.2), float(np.interp(len(g), [1, 5, 15], [21.8, 21.3, 20.6])), 'gul')
# anahtar, kilit, kapı: anlar sahne 10–11'in olaylarından
an = {o['tur']: o['t'] for o in OLAY}
ekle(an['kol'] + 0.02, hisirti(0.75, 900, 10, 0.6, 0.12, -0.15), 23.5, 'kol')                       # kol kalkarken kumaş hışırtısı
ekle(GIRIS[0], avlu(kilide_giris(GIRIS[1] - GIRIS[0] - 0.05) * panla(np.ones(1), 0.1)), 23.5, 'anahtar')    # anahtar kilide girer, oturur
ekle(CEVIR[1] - 0.09, avlu(kilitte_donme() * panla(np.ones(1), 0.1)), 24, 'donus')               # dönüş biter
ekle(an['kapi'], avlu(kapi_acilis(), -14), 20, 'kapi')

# ---------------------------------------------------------------- ortam: her yerin kendi sesi; esinti okuyuşun nefes aralarında kabarır
DURAK = []; son_ = 0.0            # ≥0,5 sn'lik duraksamalar
for w in K + [dict(s=K[-1]['e'] + 1.1, e=SON)]:
    if w['s'] - son_ >= 0.5: DURAK.append((son_, w['s']))
    son_ = w['e']
v = 0.50 + 0.05 * yavas(N, 0.05, 0.35)
for a, b in DURAK:
    L = b - a; g = np.interp(L, [0.5, 1.1], [0.12, 0.30]); c = a + 0.45 * L; x = tt - c
    v += g * np.where(x < 0, np.cos(np.pi / 2 * np.clip(-x / (0.45 * L + 0.30), 0, 1)) ** 2, np.cos(np.pi / 2 * np.clip(x / (0.55 * L + 0.9), 0, 1)) ** 2)
v += 0.12 * yumusak((tt - an['kapi'] - 0.3) / 1.3) + 0.05 * yavas(N, 0.08, 0.4) * yumusak((tt - an['kapi'] - 1.1) / 1.0)       # kapı açılınca bahçenin esintisi; kapanışta sürer
v = np.clip(v, 0.25, 1.0)
kip = yavas(N, 0.3, 3.0, 1.0), yavas(N, 0.3, 3.0, 1.0)
R2 = np.stack([np.exp(kip[0]), np.exp(kip[1])], 1)                                                     # yaprakların düzensiz kıpırtısı
esinti = birim(tepe(N, 260 + 620 * v, v ** 1.3, 1.0, 1.0, 0.3, 4096, 200))                             # selvi esintisi: 250–900 Hz, −6 dB/oktav
yap = birim(tepe(N, 1700 * (0.75 + 0.45 * v), v ** 3.0, 1.2, 1.0, 0.1, 1024) * R2)
yap = birim(yap + 0.8 * birim(taneler(N, 70 * v ** 3.0 * R2.mean(1), v ** 1.5, 1200, 4500, (5, 22), 0.9)))   # yaprak: esinti artınca uyanır
def duzle(x, k):                  # yavaş (1,5 sn) seviye farkını k oranında kapatır: esinti sözde kaybolmaz, arada kabarmaz; dokusu kalır
    L = anlik(x, 1.5); return birim(x * 10 ** (k * (np.median(L) - L) / 20)[:, None])
esinti, yap = duzle(esinti, 0.3), duzle(yap, 0.45)
def sapirti(n, nk, r1, ara=(1.1, 2.7)):
    """su: taş/çimen kıyısında seyrek, yumuşak şıpırtılar. Kabarcık kipleri f=3/r, sönüm 0,13/r+0,0072 r^-1,5 (van den Doel)"""
    e = np.zeros(n); t = 0.4
    while t < n / SR:
        m = int(rng.uniform(0.45, 1.0) * SR); i = int(t * SR); j = min(n, i + m); e[i:j] += (rng.uniform(0.35, 1) * can(np.arange(m) / m, 0.3))[:j - i]; t += rng.uniform(*ara)
    e = np.clip(e, 0, 1.2); y = np.zeros((n, 2)); c = np.cumsum((20 + 60 * e) / SR)
    for i in np.searchsorted(c, np.sort(rng.uniform(0, c[-1], rng.poisson(c[-1])))):
        r = np.exp(rng.uniform(np.log(1.6e-3), np.log(r1))); f = 3 / r; d = 0.13 / r + 0.0072 * r ** -1.5; m = int(min(0.09, 5.5 / d) * SR); q = np.arange(m) / SR; j = min(n, i + m)
        s = np.sin(2 * np.pi * f * (1 + 0.5 * rng.uniform(0, 0.12) * d * q) * q) * np.exp(-d * q) * (1 - np.exp(-q / 0.0012)) * (r / r1) ** 0.9 * rng.uniform(0.15, 1) ** 2 * (0.35 + 0.65 * np.sqrt(e[min(i, n - 1)]))
        y[i:j] += panla(s, rng.uniform(-0.7, 0.7))[:j - i]
    return birim(lp(birim(y) + nk * birim(tepe(n, 600 * (0.8 + 0.5 * e), 0.12 + e, 1.4, 1.3, 0.2, 1024)), 5500))
havuz, gol = sapirti(N, 0.4, 9e-3), sapirti(N, 1.0, 9e-3, (1.6, 3.4))
def yer(*dugum):
    """sahne sahne kazanç (dB): kesmelerde 0,2 sn'lik, kapanışın çapraz geçişinde görüntüyle aynı 0,7 sn'lik eş güçlü geçiş. dugum: [(t0, t1, dB)]"""
    y = np.zeros(N); ge = lambda q: 0.35 if q == S[-1] else 0.10
    for a, b, db in dugum: y += 10 ** (db / 10) * (yumusak((tt - a + ge(a)) / (2 * ge(a))) if a > 0 else 1) * (1 - yumusak((tt - b + ge(b)) / (2 * ge(b))))
    return np.sqrt(y)[:, None]
S = [s['t0'] for s in Z['sahneler']] + [Z['gecis_bas'] + 0.35]                    # 0, 8.2, 14.85, 18.6, 22.9, 39.6, 45.2, 54.27, 65.9, 74.4, 78.9, 82.7
KAP = yumusak((tt - an['kapi'] - 0.2) / 1.2)[:, None]                                  # kapı açıldıkça duvarın ardındaki bahçe duyulur
ort = esinti * yer((0, S[1], 0), (S[1], S[2], -2), (S[3], S[7], 0), (S[7], S[8], -2), (S[8], S[9], 0), (S[9], S[10], -2), (S[10], S[11], -3), (S[11], SON, -2))
ort += lp(esinti, 480, 2) * yer((S[2], S[3], 4))                          # içeride: esinti yalnız pencereden, boğuk
ort += yap * yer((0, S[1], 0), (S[1], S[2], -6), (S[3], S[4], 0), (S[4], S[7], -1), (S[7], S[8], -8), (S[8], S[9], -1), (S[9], S[10], -10), (S[11], SON, -3))
ort += yap * yer((S[10], S[11], 0)) * (0.30 + 0.70 * KAP)
ort += havuz * yer((S[1], S[2], 1)) + gol * yer((S[7], S[8], 1), (S[11], SON, -3))
ort *= (yumusak(tt / 0.8) * np.cos(np.pi / 2 * np.clip((tt - (SON - 1.6)) / 1.5, 0, 1)) ** 2)[:, None]
ORTAM_LU = 23.0                   # en güçlü 400 ms'si (nefes aralarındaki esinti) okuyuştan ORTAM_LU kadar kısık
ort *= 10 ** ((SES_LUFS - ORTAM_LU - np.percentile(anlik(ort)[::480], 99.5)) / 20)

# ---------------------------------------------------------------- okuyuş
ses = sosfiltfilt(butter(1, 45, 'highpass', fs=SR, output='sos'), oku('ses.mp3'), axis=0)      # 70 Hz'te −3 dB; sıfır faz: dalga biçimi ve tepeler değişmez
ses = np.vstack([ses, np.zeros((max(0, N - len(ses)), 2))])[:N]
I_s, _ = lufs(ses); ses *= 10 ** ((SES_LUFS - I_s) / 20)
# konuşmada 4,5 dB bastırma: 0,5 sn'den kısa aralar kapanır; geçiş 0,5 sn'lik yumuşak rampa (pompalama yok)
mask = np.zeros(N)
for w in K: mask[max(0, int((w['s'] - 0.05) * SR)):int((w['e'] + 0.10) * SR)] = 1
kenar = np.flatnonzero(np.diff(np.concatenate([[1], mask, [1]])))
for a, b in zip(kenar[::2], kenar[1::2]):
    if a > 0 and b < N and b - a < 0.5 * SR: mask[a:b] = 1
h = np.hanning(int(0.5 * SR)); h /= h.sum()
g = 10 ** (-4.5 * np.clip(fftconvolve(np.pad(mask, len(h), mode='edge'), h, 'same')[len(h):-len(h)], 0, 1) / 20)
bed = bp(fx + ort, 90, 8000, 2) * g[:, None]      # yatakta 90 Hz altı gümbürtü ve 8 kHz üstü tıslama yok

miks = ses + bed
I_m, _ = lufs(miks); km = 10 ** ((-13.9 - I_m) / 20)
yaz('ses_miks_ham.wav', miks * km, 'pcm_f32le')          # 32 bit kayan: sınırlayıcıdan önce kırpma yok
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'ses_miks_ham.wav', '-af',
        'aresample=192000,alimiter=limit=0.83:attack=4:release=60:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', 'ses_miks.wav'], check=True)
yaz('efekt_yatagi.wav', bed)

# ---------------------------------------------------------------- denetim
I_b, _ = lufs(bed); I_f, tp = lufs(oku('ses_miks.wav')); a4 = anlik(bed)[::480]; tepe_lu = a4.max(); tp_t = a4.argmax() / 100
olay_say = sum(o['tur'] != 'ikincil' for o in Z['olaylar']) + 1
print(f'okuyuş {I_s:.1f}→{SES_LUFS} LUFS | efekt+ortam {I_b:.1f} LUFS (okuyuştan {SES_LUFS - I_b:.1f} LU kısık); en güçlü 400 ms {tepe_lu:.1f} LUFS @ {tp_t:.2f} sn ({SES_LUFS - tepe_lu:.1f} LU kısık)')
print(f'son miks {I_f:.1f} LUFS, gerçek tepe {tp:.1f} dBTP | sınırlayıcı öncesi tepe {20 * np.log10(np.abs(miks * km).max()):+.2f} dBFS | efekt {efekt_say} ≤ olay {olay_say}')
assert SES_LUFS - tepe_lu >= 18 and efekt_say <= olay_say and tp <= -1
if '--govde' in sys.argv:
    np.savez('govdeler.npz', ses=(ses * km).astype(np.float32), fx=(fx * km).astype(np.float32), yatak=(ort * km).astype(np.float32), g=g.astype(np.float32), miks=oku('ses_miks.wav').astype(np.float32), v=v[::480].astype(np.float32))
