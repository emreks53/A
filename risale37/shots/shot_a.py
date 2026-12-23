# PLAN A (0.0–8.0): "Ey nefis! Ubudiyet, mukaddime-i mükâfat-ı lâhika değil belki netice-i nimet-i sâbıkadır."
# Fikir: Şafak bahçesi. Adam, meyveleri ÇOKTAN verilmiş (baştan dolu) bahçenin içinden, tek ağacın altındaki seccadeye (kulluğa)
# yürür. Kamera onu izleyerek, kesintisiz ve yumuşak ivmeyle geri çekilir: önce adam ve arkasındaki yüklü meyve ağaçları,
# sonra tek ağacın (B'deki ağaç) altında dolu sepet ve seccade: nimet önde, kulluk ardından gelir.
# Dünya B'nin dünya koordinatlarıdır (B'deki ağaç, sepet, seccade aynı yerde; adam 8.0'da B'nin ilk karesindeki noktada).
# Edep: güneş diski/hale yok; adamın başı hep koyu taç önünde; seccade saygılı, yazısız; meyve "ödül" gibi belirmez (baştan dalda).
import math, os, numpy as np, cv2
from PIL import Image
import lib
from lib import *
import engine
from engine import Node, Camera, Shot, mT, mS
import figure as FIG

T0, T1 = 0.0, 8.0
EVENTS = [
    (0.0, 'cut', 'açılış: şafak bahçesi; adam yüklü meyve ağaçlarının önünden tek ağaca doğru yürüyor'),
    (1.0, 'group', 'üç kuş bahçedeki ağacın tacından kalkıp uzaklaşır (1.0, 1.15, 1.3)'),
    (3.4, 'camera', 'kamera yolculuğu: yumuşak ivmeyle geri çekilir — tek ağaç, dolu sepet ve seccade görünür (3.4-6.6)'),
    (4.4, 'group', 'rüzgâr bahçeden geçer: yüklü dallar eğilir, birkaç yaprak kopar (4.4 ilk ağaç, 4.75 ikinci, 5.0 tek ağaç)'),
    (6.4, 'main', 'adam yürürken yakın elini kısa bir an göğsüne koyar, başı hafifçe öne eğilir (şükür)'),
]
SFX = [(1.0, 'wing', 0.42), (3.4, 'whoosh_soft', 0.5), (4.4, 'wind', 0.42), (6.4, 'cloth', 0.22)]

# ------------------------------------------------------------------ dünya (B'nin koordinatları)
G = 1030.0          # adamın ayak tabanı (dünya y)
S = 1.08            # figür ölçeği (B ile aynı)
V = 72.0            # yürüyüş hızı (B ile aynı, dünya px/sn)
XM0 = 420.0 - V * (T1 - T0)     # 8.0'da B'nin ilk karesindeki gövde x'i (420)
def man_x(t): return XM0 + V * (t - T0)

# ------------------------------------------------------------------ kamera
# Adamın ekran x'i, zemin çizgisinin ekran y'si ve log yakınlaşma, hız sürekliliği olan kübik Hermite eğrileriyle verilir.
# Kamera baştan sona TEK YÖNDE geri çekilir ve sağa (adamla) kayar: 0–3.4 sakin (%2.6–3.3/sn), 3.4'te yolculuk hızlanır
# (%8/sn tepe, 5.2), sonra yavaşlayarak %2.4/sn'ye iner (kesmeye kadar sürer). Yön dönüşü yok.
def _herm(kn, t):
    if t <= kn[0][0]: return kn[0][1] + kn[0][2] * (t - kn[0][0])
    for (ta, xa, va), (tb, xb, vb) in zip(kn, kn[1:]):
        if t <= tb:
            h = tb - ta; u = (t - ta) / h
            return ((2 * u ** 3 - 3 * u ** 2 + 1) * xa + (u ** 3 - 2 * u ** 2 + u) * h * va + (-2 * u ** 3 + 3 * u ** 2) * xb + (u ** 3 - u ** 2) * h * vb)
    return kn[-1][1] + kn[-1][2] * (t - kn[-1][0])

def _knots(v0, slopes, ts, total):
    vals = [0.0]
    for i in range(1, len(ts)):
        vals.append(vals[-1] + (ts[i] - ts[i - 1]) * (slopes[i] + slopes[i - 1]) / 2)
    k = total / vals[-1]
    return [(ts[i], v0 + vals[i] * k, slopes[i] * k) for i in range(len(ts))]

Z0, Z1 = 1.15 / S, 0.82 / S       # adam ekranda 1.15 -> 0.82 ölçek
_TS = [0.0, 3.4, 5.0, 6.6, 8.0]
LZ = _knots(math.log(Z0), [-0.026, -0.034, -0.084, -0.045, -0.023], _TS, math.log(Z1 / Z0))
SXK = _knots(400.0, [8, 10, 16, 26, 36], _TS, 140.0)          # adamın ekran x'i: 400 -> 540
SYK = _knots(1030.0, [-1, -2, -6, -4, -1], _TS, -20.0)        # zemin çizgisi: 1030 -> 1010

def cam(t):
    z = math.exp(_herm(LZ, t)); sx = _herm(SXK, t); sy = _herm(SYK, t)
    return (man_x(t) - (sx - 540) / z, G - (sy - 960) / z, z)

REF = (420.0, cam(T1)[1])          # son kadraj: bütün derinlikler bu noktada çakışır

def cam_e(t, d):
    cx, cy, z = cam(t)
    return REF[0] + (cx - REF[0]) * d, REF[1] + (cy - REF[1]) * d, z ** d

def scr(t, d, wx, wy):
    ex, ey, ez = cam_e(t, d)
    return ((wx - ex) * ez + 540.0, (wy - ey) * ez + 960.0)

def wpt(t, d, sx, sy):
    ex, ey, ez = cam_e(t, d)
    return ((sx - 540.0) / ez + ex, (sy - 960.0) / ez + ey)

# ------------------------------------------------------------------ rüzgâr (dünya x'inde soldan sağa ilerleyen dalgalar)
GUST_V = 430.0
def gust(t, x):
    """0..~1.9: düzenli hafif dalgalar (~3 sn'de bir) + 4.4'te bahçeye giren güçlü rüzgâr"""
    g = 0.0
    for k in range(-4, 6):
        tk = k * 3.0 + 0.7
        xf = -1300.0 + GUST_V * (t - tk)
        g += math.exp(-((x - xf) / 230.0) ** 2)
    xf = -470.0 + 470.0 * (t - 4.4)                 # 4.4 olayı: ilk ağaç 4.4–4.6, ikinci 4.75, tek ağaç ~5.0+
    env = clamp((t - 4.15) / 0.25) * (1 - clamp((t - 6.6) / 0.9))
    g += 1.35 * env * math.exp(-((x - xf) / 260.0) ** 2)
    return g

def sway(amp, per, ph=0.0, base=0.0):
    return lambda t: base + amp * math.sin(2 * math.pi * t / per + ph)

def wind(amp, per, ph, x, base=0.0, g=0.8):
    """kendi salınımı + geçen rüzgârla sağa eğilip geri gelme"""
    return lambda t: base + amp * (0.55 * math.sin(2 * math.pi * t / per + ph) + g * gust(t, x) - g * 0.25)

# ============================ çizim yardımcıları (B'den) ============================
def col(c):
    return C[c] if isinstance(c, str) else np.asarray(c, np.float32)

def mix(a, b, k):
    return col(a) * (1 - k) + col(b) * k

def paint(A, base, t, ox=0, oy=0, seed=0, shades=(), lights=(), soft=0.45):
    h, w = A.shape
    s = 1 - t
    out = np.empty((h, w, 3), np.float32); out[:] = col(base)
    for i, (c, a, b) in enumerate(shades):
        m = noise(h, w, seed + i, ox, oy) < smooth(a, b, s)
        out[m] = col(c)
    for j, (c, a, b, amt) in enumerate(lights):
        m = noise(h, w, seed + 7 + j, ox, oy) < smooth(a, b, t) * amt
        out[m] = col(c)
    if soft: out = cv2.GaussianBlur(out, (0, 0), soft)
    return np.dstack([out, A])

def mask(pts, w, h, ox=0, oy=0):
    return mask_from(poly([(x - ox, y - oy) for x, y in pts]), h, w)

def crop(a, pad=3):
    al = a[..., 3]
    ys, xs = np.nonzero(al > 0.004)
    if len(xs) == 0: return rgba_img(a[:2, :2]), (0, 0)
    y0, y1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad + 1)
    return rgba_img(a[y0:y1, x0:x1]), (int(x0), int(y0))

def scallop(cx, cy, rx, ry, bumps=11, depth=0.07, seed=0, k=220, rot=0.0):
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    p1, p2, p3 = rng.random(3) * 6.28
    r = 1 + 0.06 * np.sin(2 * a + p1) + 0.04 * np.sin(3 * a + p2)
    sc = np.abs(np.sin(bumps * a / 2 + p3)) ** 0.55
    r = r * (1 - depth + depth * sc)
    ca, sa = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(k):
        x, y = rx * r[i] * math.cos(a[i]), ry * r[i] * math.sin(a[i])
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts

def limb(p0, p1, p2, p3, w0, w1, n=48):
    t = np.linspace(0, 1, n)[:, None]
    P_ = [np.array(p, np.float64) for p in (p0, p1, p2, p3)]
    B = ((1 - t) ** 3) * P_[0] + 3 * ((1 - t) ** 2) * t * P_[1] + 3 * (1 - t) * t * t * P_[2] + t ** 3 * P_[3]
    D = 3 * ((1 - t) ** 2) * (P_[1] - P_[0]) + 6 * (1 - t) * t * (P_[2] - P_[1]) + 3 * t * t * (P_[3] - P_[2])
    D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6)
    N = np.stack([-D[:, 1], D[:, 0]], 1)
    wd = (w0 + (w1 - w0) * t[:, 0] ** 0.85)[:, None] / 2
    L = B + N * wd; R = B - N * wd
    return [tuple(p) for p in L] + [tuple(p) for p in R[::-1]]

def asset_group(names, builder):
    ok = all(os.path.exists(os.path.join(ASSET_DIR, n + '.png')) and os.path.exists(os.path.join(ASSET_DIR, n + '.json')) for n in names)
    res = None if ok else builder()
    return {n: cached(n, (lambda n=n: res[n]), meta=True) for n in names}

def put(img_meta, depth=1.0, **kw):
    img, m = img_meta
    ox, oy = m['o']
    return Node(img, anchor=kw.pop('anchor', (0, 0)), pos=kw.pop('pos', (ox, oy)), depth=depth, **kw)

def rim_light(arr, color, width=3.0, dens=0.75, seed=7, dirx=1.0, diry=-0.45):
    A = arr[..., 3]; h, w = A.shape
    M = np.float32([[1, 0, -dirx * width], [0, 1, -diry * width]])
    band = np.clip(A - cv2.warpAffine(A, M, (w, h), borderValue=0), 0, 1)
    band = cv2.GaussianBlur(band, (0, 0), 0.6)
    m = (noise_raw(h, w, seed % 4, seed) < band * dens) & (A > 0.5)
    out = arr.copy(); out[m, :3] = col(color)
    return out

def haze(img, k, c):
    """hava perspektifi: rengi sise doğru karıştır (alfa korunur)"""
    a = np.asarray(img, np.float32) / 255.0
    a[..., :3] = a[..., :3] * (1 - k) + col(c) * k
    return rgba_img(a)

HAZE = mix('teal', 'sky', 0.5)
HAZE2 = mix('emerald', 'sky', 0.35)
SUNLEAF = mix('emerald', 'gold', 0.45)
DAWN = mix('peach', 'cream', 0.35)

# ============================ GÖK, BULUT, UZAK ARAZİ ============================
SKY_D, CLOUD_D, FAR_D, MID_D, DTREE_D, MEAD_D, HEDGE_D = 0.10, 0.16, 0.30, 0.50, 0.50, 0.80, 0.78
SKY_BOX = (-260, -120, 1320, 1240)          # (x0, y0, w, h) dünya (d=0.10)

def _sky():
    """S-033 tane gradyanı (B'nin paleti): tepede çivit, ortada gök mavisi, ufukta şeftali. Güneş diski YOK;
    sağdaki ufkun ardında (kadrajın dışında) alçak, küçük bir sıcaklık — baş hiçbir karede onun önüne düşmez."""
    x0, y0, w, h = SKY_BOX
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    Y = yy + y0; X = xx + x0
    out = np.empty((h, w, 3), np.float32); out[:] = C['sky']
    d_top = smooth(0, 1, (380.0 - Y) / 520.0) ** 1.8
    out[noise(h, w, 321, x0, y0) < d_top] = C['indigo']
    d_t2 = smooth(0, 1, (60.0 - Y) / 260.0) ** 1.3
    out[noise(h, w, 322, x0, y0) < d_t2 * 0.7] = C['night']
    hz = 760.0
    d_h = smooth(0, 1, 1 - np.abs(Y - hz) / 175.0) ** 1.7
    out[noise(h, w, 323, x0, y0) < d_h * 0.9] = C['peach']
    d_h2 = smooth(0, 1, 1 - np.abs(Y - hz - 25) / 85.0) ** 1.5 * smooth(500, 1300, X)
    out[noise(h, w, 324, x0, y0) < d_h2 * 0.55] = DAWN
    r = np.sqrt(((X - 1420.0) / 1.25) ** 2 + (Y - 800.0) ** 2)
    out[noise(h, w, 325, x0, y0) < smooth(0, 1, 1 - r / 340.0) ** 1.4 * 0.7] = C['cream']
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

def _cloud(w, h, seed, lobes=5):
    """yassı kümülüs (A–B–C ortak). Taban hafif dalgalı, uçlara doğru yukarı yuvarlanır ve göğe taneyle erir; cetvel çizgisi yok.
    Loblar tuvalin İÇİNDE (her kenarda ≥8 px pay). Alt yüz şafakla şeftali, sol yanı serin."""
    rng = np.random.default_rng(seed)
    pad = 10
    base_y = h * 0.80
    xs = np.linspace(w * 0.2, w * 0.8, lobes)
    fs = []
    for i, x in enumerate(xs):
        rr = h * (0.24 + 0.2 * math.sin(math.pi * (i + 0.5) / lobes)) * (0.85 + 0.3 * rng.random())
        rr = min(rr, (base_y - pad) / 1.55)
        fs.append(ellipse(x, base_y - rr * 0.55, rr * 1.05, rr))
    fs.append(ellipse(w * 0.5, base_y - h * 0.08, w * 0.41, h * 0.17))
    fs.append(ellipse(w * 0.15, base_y - h * 0.11, h * 0.15, h * 0.11)); fs.append(ellipse(w * 0.85, base_y - h * 0.10, h * 0.16, h * 0.10))
    A = mask_from(many(*fs), int(h), int(w))
    hh, ww = A.shape
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    p = rng.random(3) * 6.28; k = h / 128.0
    u = np.clip(np.abs(xx / ww - 0.5) / 0.42, 0, 1.04)
    yb = base_y + k * (2.6 * np.sin(xx / (34 * k) + p[0]) + 1.5 * np.sin(xx / (15 * k) + p[1])) - h * (0.04 * u ** 3 + 0.17 * (1 - np.sqrt(1 - np.clip((u - 0.80) / 0.24, 0, 1) ** 2)))
    A *= cv2.GaussianBlur((noise_raw(hh, ww, 2, seed + 9) < smooth(-1.0, 13.0 * k, yb + 3 * k - yy)).astype(np.float32), (0, 0), 0.45)
    t = np.clip(1 - (yy - hh * 0.3) / (base_y - hh * 0.3), 0, 1) * 0.8 + 0.2 * (xx / ww)
    lay = grain_paint(A, 'cream', t=np.clip(t, 0, 1), sh='peach', sh2=mix('peach', 'coral', 0.35), hi='ivory',
                      sh_rng=(0.42, 1.0), sh2_rng=(0.85, 1.0), hi_rng=(0.85, 1.0), hi_amt=0.5, seed=seed + 30)
    cool = (noise(hh, ww, seed + 3) < smooth(0.35, 0.0, xx / ww) * 0.35) & (A > 0.5)
    lay[cool, :3] = mix('cream', 'lav', 0.5)
    return rgba_img(lay)

def _land(w, h, top_pts, base, tone_fn, shades, lights, seed, soft=0.45):
    pts = list(top_pts) + [(w, h), (0, h)]
    A = mask(pts, w, h)
    xs = np.array([p[0] for p in top_pts]); ys = np.array([p[1] for p in top_pts])
    top = np.interp(np.arange(w), xs, ys)[None, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    t = np.clip(tone_fn(xx, yy, top), 0, 1) * np.ones_like(A)
    lay = paint(A, base, t, 0, 0, seed, shades, lights, soft)
    return lay

def _ridge(w, y_left, y_right, amps, seed, x_drop=(0.45, 0.85)):
    """sırt: sağa doğru alçalır (şafağın doğduğu vadi)"""
    rng = np.random.default_rng(seed)
    ph = rng.random(len(amps)) * 6.28
    xs = np.arange(0, w + 1, 6, dtype=np.float32)
    k = smooth(x_drop[0] * w, x_drop[1] * w, xs)
    ys = y_left + (y_right - y_left) * k
    for i, (a, wl) in enumerate(amps):
        ys = ys + a * np.sin(xs / wl * 2 * np.pi + ph[i])
    return list(zip(xs.tolist(), ys.tolist()))

FAR_BOX = (-520, 520, 1700, 560)
MID_BOX = (-640, 620, 1900, 520)
MEAD_BOX = (-900, 700, 2300, 420)

def _far():
    x0, y0, w, h = FAR_BOX
    top = _ridge(w, 60, 190, [(30, 900), (13, 260), (5, 90)], 331)
    def tf(xx, yy, top):
        d = (yy - top) / 260.0
        return 0.74 - 0.22 * (1 - xx / w) + 0.6 * np.clip(d - 0.15, 0, 1)
    lay = _land(w, h, top, HAZE, tf, [('teal', 0.35, 0.95)], [('sky', 0.55, 1.0, 0.85), ('cream', 0.9, 1.0, 0.25)], 332)
    # ışık alan sırt kenarı (sağ üstten şafak): ince şeftali tane
    a = rim_light(lay, mix('peach', 'sky', 0.6), width=7.0, dens=0.35, seed=333, diry=-1.0)
    return rgba_img(a)

def _mid():
    x0, y0, w, h = MID_BOX
    top = _ridge(w, 75, 205, [(24, 700), (10, 210), (4, 70)], 341, x_drop=(0.5, 0.9))
    def tf(xx, yy, top):
        d = (yy - top) / 220.0
        return 0.78 - 0.4 * np.clip(d, 0, 1) + 0.15 * (xx / w) + 0.55 * np.clip(d - 0.55, 0, 1)
    lay = _land(w, h, top, HAZE2, tf, [('teal', 0.3, 0.8), ('petrol', 0.75, 1.0)], [(mix('gold', HAZE2, 0.5), 0.8, 1.0, 0.4)], 342)
    a = lay
    return rgba_img(a), top

def _dtree(seed, w=70, h=96):
    s = Sheet(w, h)
    s.shape(poly(limb((w / 2, h - 4), (w / 2, h - 22), (w / 2 + 1, h - 32), (w / 2 + 2, h - 42), 6, 3, 12)), mix('petrol', 'sky', 0.3), tone=None)
    s.shape(poly(scallop(w / 2, h * 0.42, w * 0.38, h * 0.33, bumps=9, depth=0.08, seed=seed)), mix('emerald', 'sky', 0.25),
            sh=mix('petrol', 'sky', 0.25), hi='mustard', seed=seed, tk=dict(r=12), hi_amt=0.3)
    return s.img()

def _meadow():
    x0, y0, w, h = MEAD_BOX
    top = [(x, 52 + 8 * math.sin(x / 260.0) + 4 * math.sin(x / 90.0) + 30 * smooth(1300, 2000, x)) for x in range(0, w + 1, 10)]
    def tf(xx, yy, top):
        d = (yy - top) / 300.0
        band = 0.05 * np.sin(yy / 7.0 + np.sin(xx / 160.0) * 1.2) * np.clip(1 - d, 0, 1)
        return 0.8 - 0.5 * np.clip(d, 0, 1) + 0.18 * (xx / w - 0.45) + band + 0.1 * np.clip(1 - d * 6, 0, 1)
    lay = _land(w, h, top, mix('emerald', 'gold', 0.3), tf, [(mix('emerald', 'gold', 0.12), 0.15, 0.45), ('emerald', 0.4, 0.75), ('leaf2', 0.72, 1.0)],
                [(mix('gold', 'emerald', 0.35), 0.72, 1.0, 0.45), (mix(HAZE2, 'cream', 0.3), 0.94, 1.0, 0.3)], 352)
    return rgba_img(lay)

def _hedge(w=2200, h=96, seed=370):
    s = Sheet(w, h)
    rng = np.random.default_rng(seed)
    x = 30
    while x < w - 30:
        r = 16 + rng.random() * 18
        r = min(r, (h - 10) / 1.75)
        s.shape(poly(scallop(x, h - r * 0.72 - 4, r * 1.3, r, bumps=7, depth=0.06, seed=seed + int(x))), mix('leaf2', 'sky', 0.15),
                sh=mix('petrol', 'sky', 0.1), hi='mustard', seed=seed + int(x) % 97, tk=dict(r=r * 0.5), hi_amt=0.25,
                bbox=(x - r * 1.5, 0, x + r * 1.5, h))
        x += r * 1.6 + rng.random() * 40 + (170 if rng.random() < 0.3 else 0)
    yy = np.arange(h, dtype=np.float32)[:, None]                       # taban çimene taneli erir (kesik kenar yok)
    s.a[..., 3] *= np.where(noise_raw(h, w, 2, seed) < smooth(h - 5, h - 24, yy + 5 * np.sin(np.arange(w) / 9.0)[None, :]), 1.0, 0.0)
    return s.img()

# ============================ AĞAÇLAR (B'nin taç dili: loblu kütleler, her biri kendi salınımıyla) ============================
def _shift(A, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(A, M, (A.shape[1], A.shape[0]))

def tree_build(pre, box, masses, parts, roots, sb=400, gt_r=210, hz=0.0, shade_y=830, shade_len=150.0):
    """B'nin _tree_build'inin genelleştirilmiş yerel kopyası. box=(ox, oy, w, h) dünya; masses=[(cx, cy, rx, ry, tümsek, ton)]
    arkadan öne; parts=[(limb_pts, r)]; roots: kök genişlemesi poligonu. hz: hava perspektifi (HAZE2'ye)."""
    ox, oy, w, h = box
    res = {}
    shapes = [scallop(cx, cy, rx, ry, bumps=b, depth=0.055, seed=sb + i) for i, (cx, cy, rx, ry, b, _) in enumerate(masses)]
    masks = [mask(pts, w, h, ox, oy) for pts in shapes]
    union = np.max(np.stack(masks), 0)
    gt = tone_auto(union, r=gt_r, vert=0.45, amb=0.16)
    back = np.max(np.stack([mask(scallop(cx - 6, cy + 15, rx * 1.01, ry, bumps=b + 2, depth=0.06, seed=sb + 70 + i), w, h, ox, oy)
                            for i, (cx, cy, rx, ry, b, _) in enumerate(masses)]), 0)
    back = np.maximum(back, union)
    def hzf(a):
        if hz > 0: a[..., :3] = a[..., :3] * (1 - hz) + HAZE2 * hz
        return a
    lay = paint(back, 'leaf2', np.clip(gt * 0.7 + 0.12, 0.18, 1), ox, oy, sb + 80, [('petrol', 0.35, 0.8), ('deep', 0.95, 1.0)], [('emerald', 0.55, 0.9, 0.55)])
    img, (cx0, cy0) = crop(hzf(lay))
    res[pre + '_canback'] = (img, dict(o=(cx0 + ox, cy0 + oy)))
    tr = np.zeros((h, w, 4), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :]; yy = np.arange(h, dtype=np.float32)[:, None]
    k = 1.0
    # gövde + dallar + kökler TEK biçim (ek yeri/basamak yok); çatal araları yumuşak dolgulu, her dal kendi yuvarlaklığıyla tonlanır
    Ms = [mask(pts, w, h, ox, oy) for pts, _ in parts]
    U = np.maximum(np.max(np.stack(Ms), 0), mask(roots, w, h, ox, oy))
    fxy = np.mean(parts[0][0][47:49], axis=0)                       # çatal: gövdenin üst ucu
    q = 2 * int(17 * k) + 1
    C_ = cv2.GaussianBlur(cv2.morphologyEx(U, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q))), (0, 0), 0.6)
    near = smooth(150 * k, 95 * k, np.hypot(xx * k + ox - fxy[0], yy * k + oy - fxy[1]))
    U = np.maximum(U, C_ * near)
    fib = 0.07 * np.sin(xx / 3.7 + np.sin(yy / 41.0) * 2.4) + 0.04 * np.sin(xx / 9.0 + yy / 70.0)
    t = tone_auto(U, r=parts[0][1], k=1.4, vert=0.0, amb=0.12) + fib
    away = smooth(18 * k, 80 * k, np.hypot(xx * k + ox - fxy[0], yy * k + oy - fxy[1]))
    for (pts, r), m_ in list(zip(parts, Ms))[1:]:
        wl = cv2.GaussianBlur(m_, (0, 0), 1.2 * k) * away * (1 - Ms[0])
        t = t * (1 - wl) + tone_auto(m_, r=r, k=1.4, vert=0.0, amb=0.12) * wl
    over(tr, paint(U, 'wood', np.clip(t, 0, 1), ox, oy, sb + 100, [('wood2', 0.28, 0.78), ('deep', 0.82, 1.0)], [('bread', 0.72, 1.0, 0.55), ('peach', 0.9, 1.0, 0.35)]))
    Y = yy + oy
    shadeA = tr[..., 3] * np.clip((shade_y - Y) / shade_len, 0, 1)
    m = noise(h, w, sb + 130, ox, oy) < shadeA * 0.75
    tr[..., :3][m] = C['wood2']
    m = noise(h, w, sb + 131, ox, oy) < shadeA * 0.35
    tr[..., :3][m] = C['deep']
    img, (cx0, cy0) = crop(hzf(tr))
    res[pre + '_trunk'] = (img, dict(o=(cx0 + ox, cy0 + oy)))
    prev = np.zeros((h, w), np.float32)
    for i, ((cx, cy, rx, ry, b, bias), m_) in enumerate(zip(masses, masks)):
        lt = tone_auto(m_, r=max(10, rx * 0.42), vert=0.3, amb=0.12)
        t = np.clip(0.56 * gt + 0.44 * lt + bias, 0.2, 0.93)
        lay = paint(m_, 'emerald', t, ox, oy, sb + 140 + i * 3, [('leaf2', 0.22, 0.58), ('petrol', 0.55, 0.92), ('deep', 0.95, 1.0)],
                    [(SUNLEAF, 0.66, 1.0, 0.62), ('gold', 0.9, 1.0, 0.16)])
        cs = np.clip(cv2.GaussianBlur(_shift(m_, -16, 24), (0, 0), 7) - m_, 0, 1) * prev
        dens = smooth(0.04, 0.55, cs) * 0.85
        g = (noise(h, w, sb + 160 + i, ox, oy) < dens).astype(np.float32)
        shl = np.zeros((h, w, 4), np.float32); shl[..., :3] = C['petrol']; shl[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.45) * 0.95
        over(shl, lay)
        prev = np.maximum(prev, m_)
        img, (cx0, cy0) = crop(hzf(shl))
        res[f'{pre}_mass{i}'] = (img, dict(o=(cx0 + ox, cy0 + oy), c=(cx, cy)))
        # ışıklı eş: rüzgârla dönen yaprakların açık yüzü (LitWave bunu öbek öbek açar)
        lit = paint(m_, mix('emerald', 'gold', 0.30), np.clip(t + 0.12, 0, 1), ox, oy, sb + 190 + i * 3, [('emerald', 0.3, 0.75), ('leaf2', 0.7, 1.0)],
                    [(mix('gold', 'emerald', 0.25), 0.74, 1.0, 0.5)])
        lit = np.dstack([lit[..., :3], m_]); lit = hzf(lit)
        res[f'{pre}_lit{i}'] = (rgba_img(lit[cy0:cy0 + img.height, cx0:cx0 + img.width]), dict(o=(cx0 + ox, cy0 + oy)))
    return res

# --- tek ağaç: B'dekiyle AYNI tasarım (LT_* iki dosyada birebir aynı tutulur; 4. turda B ile birlikte yenilendi)
LT_BOX = (-80, 60, 1080, 1000)
LT_MASSES = [
    (250, 318, 232, 138, 10, -0.06), (712, 318, 182, 116, 9, 0.02), (482, 262, 238, 126, 11, 0.06),
    (118, 474, 176, 128, 9, -0.12), (706, 436, 184, 104, 10, -0.02), (414, 436, 238, 138, 11, -0.04),
    (864, 398, 80, 62, 6, 0.0), (738, 520, 118, 60, 8, -0.14), (238, 612, 162, 88, 9, -0.2), (510, 592, 196, 86, 11, -0.18),
]
LT_PIVOT = (205, 700)
LT_PARTS = [
    (limb((150, 1012), (156, 880), (178, 780), (212, 668), 66, 38), 22),
    (limb((196, 760), (238, 716), (306, 690), (386, 640), 26, 8), 8),
    (limb((182, 742), (140, 706), (118, 686), (106, 648), 22, 8), 8),
    (limb((206, 700), (222, 640), (236, 600), (250, 560), 26, 14), 8),
    (limb((206, 712), (330, 668), (600, 640), (905, 560), 30, 4), 8),      # sağ yarıyı taşıyan uzun dal (ucu sürgünle biter)
    (limb((716, 606), (752, 592), (776, 566), (790, 530), 9, 4), 4),        # ondan sağ alt kütleye çıkan ince dal
]
LT_ROOTS = [(96, 1016), (118, 1004), (128, 986), (136, 962), (166, 962), (176, 986), (190, 1002), (214, 1016), (180, 1019), (130, 1019)]
LT_FRUIT = [(268, 690), (306, 682), (150, 650), (470, 420), (396, 466), (742, 600), (800, 470), (640, 398), (330, 360),
            (140, 440), (590, 330), (366, 566), (250, 250), (884, 480)]   # ilk ikisi B'de sepete düşer
LT_SPRIGS = [(7, 690, 572, 15), (1, 888, 330, -80), (4, 884, 470, -60), (6, 936, 410, -90), (-1, 898, 562, 6)]   # -1: uzun dalın ucu

def _lone_tree():
    return tree_build('a2_lt', LT_BOX, LT_MASSES, LT_PARTS, LT_ROOTS, sb=400)

# --- bahçe ağaçları (d=0.9): aynı el, daha küçük; şablon gövde dibine göre (0,0), ölçeklenir
OR_MASSES = [(-95, -400, 150, 108, 9, -0.06), (110, -410, 138, 100, 9, 0.02), (5, -468, 165, 108, 10, 0.06),
             (-150, -300, 120, 88, 8, -0.12), (150, -308, 124, 84, 8, -0.04), (0, -342, 172, 108, 10, -0.03),
             (-82, -236, 108, 58, 8, -0.18), (96, -240, 104, 56, 8, -0.16)]
def _or_parts(f, flip):
    m = -1 if flip else 1
    P = lambda x, y: (m * x * f, y * f)
    parts = [(limb(P(-10, 0), P(-6, -90), P(4, -170), P(12, -250), 40 * f, 24 * f), 16 * f),
             (limb(P(6, -200), P(40, -238), P(80, -258), P(128, -270), 16 * f, 7 * f), 6 * f),
             (limb(P(0, -212), P(-40, -246), P(-80, -262), P(-120, -268), 15 * f, 7 * f), 6 * f),
             (limb(P(10, -240), P(16, -290), P(20, -320), P(26, -352), 16 * f, 8 * f), 6 * f)]
    roots = [P(-52, 4), P(-40, -3), P(-33, -14), P(-29.5, -32), P(-20, -60), P(0, -60), P(10.5, -32), P(15, -14), P(26, -3), P(46, 4), P(16, 6), P(-30, 6)]
    masses = [(m * cx * f, cy * f, rx * f, ry * f, b, bias) for cx, cy, rx, ry, b, bias in OR_MASSES]
    return parts, roots, masses

ORCH = [  # (ad, dünya gövde dibi x, y, ölçek, ayna, tohum, meyve türü, derinlik, sis)
    ('a2_o1', -352.0, 1004.0, 0.95, False, 1200, 'apricot', 0.90, 0.10),
    ('a2_o2', -96.0, 1006.0, 1.00, True, 1300, 'pom', 0.90, 0.10),
    ('a2_o3', -600.0, 990.0, 0.78, True, 1400, 'apple', 0.84, 0.18),
]

def _orch_tree(spec):
    nm, bx, by, f, flip, sb, kind, d, hz = spec
    parts, roots, masses = _or_parts(f, flip)
    W_, H_ = int(620 * f), int(640 * f)
    ox, oy = -W_ / 2, -H_ + 12 * f
    res = tree_build(nm, (int(ox), int(oy), W_, H_), masses, parts, roots, sb=sb, gt_r=150 * f, hz=hz, shade_y=-30 * f, shade_len=190 * f)
    return res

# ============================ MEYVE, YAPRAK, KUŞ, SEPET, SECCADE (B'den) ============================
def _pomegranate(r, seed=0, crown_up=True):
    w = int(r * 2.6 + 10); h = int(r * 2.9 + 12)
    s = Sheet(w, h); cx, cy = w / 2, h / 2 + (2 if crown_up else -2)
    s.shape(poly(blob(cx, cy, r, n=6, jit=0.05, seed=seed)), 'coral', sh='plum', sh2='deep', hi='peach', seed=seed,
            tk=dict(r=r * 0.6), sh_rng=(0.3, 0.95), sh2_rng=(0.85, 1.0), hi_amt=0.7)
    s.shape(ellipse(cx + r * 0.38, cy - r * 0.4, r * 0.16, r * 0.12), 'rose', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.6, seed=seed + 1)
    sgn = -1 if crown_up else 1
    by = cy + sgn * r * 0.92
    crown = [(cx - r * 0.3, by), (cx - r * 0.34, by + sgn * r * 0.34), (cx - r * 0.14, by + sgn * r * 0.18), (cx, by + sgn * r * 0.4),
             (cx + r * 0.14, by + sgn * r * 0.18), (cx + r * 0.34, by + sgn * r * 0.34), (cx + r * 0.3, by)]
    s.shape(poly(crown), 'coral', tone=None, sh='plum', sh_rng=(0, 1), seed=seed + 2)
    return s.img()

def _apple(r, seed=0, leaf=True):
    w = int(r * 3.2 + 10); h = int(r * 2.9 + 12)
    s = Sheet(w, h); cx, cy = w / 2, h - r * 1.02 - 4
    body = path([((cx, cy - r * 0.72), (cx + r * 0.35, cy - r * 1.02), (cx + r * 1.02, cy - r * 0.92), (cx + r * 1.02, cy - r * 0.1)),
                 ((cx + r * 1.02, cy - r * 0.1), (cx + r * 1.02, cy + r * 0.62), (cx + r * 0.5, cy + r * 0.98), (cx, cy + r * 0.9)),
                 ((cx, cy + r * 0.9), (cx - r * 0.5, cy + r * 0.98), (cx - r * 1.02, cy + r * 0.62), (cx - r * 1.02, cy - r * 0.1)),
                 ((cx - r * 1.02, cy - r * 0.1), (cx - r * 1.02, cy - r * 0.92), (cx - r * 0.35, cy - r * 1.02), (cx, cy - r * 0.72))])
    s.shape(poly(body), 'coral', sh='plum', sh2='deep', hi='rose', seed=seed, tk=dict(r=r * 0.6), sh_rng=(0.3, 0.92), sh2_rng=(0.86, 1.0), hi_amt=0.75)
    s.shape(ellipse(cx + r * 0.42, cy - r * 0.38, r * 0.2, r * 0.13), 'peach', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.7, seed=seed + 1)
    s.shape(poly([(cx - 1.1, cy - r * 0.7), (cx + 1.1, cy - r * 0.7), (cx + 2.6, cy - r * 1.6), (cx + 0.6, cy - r * 1.6)]), 'wood2', tone=None)
    if leaf:
        s.shape(poly(path([((cx + 1.5, cy - r * 1.35), (cx + r * 0.55, cy - r * 1.95), (cx + r * 1.25, cy - r * 1.75), (cx + r * 1.45, cy - r * 1.45)),
                           ((cx + r * 1.45, cy - r * 1.45), (cx + r * 0.95, cy - r * 1.15), (cx + r * 0.45, cy - r * 1.2), (cx + 1.5, cy - r * 1.35))])),
                'emerald', sh='petrol', hi='mustard', seed=seed + 2, tk=dict(r=3), hi_amt=0.4)
    return s.img()

def _apricot(r, seed=0, stem=True):
    w = int(r * 2.5 + 8); h = int(r * 2.5 + 8 + (r * 0.7 if stem else 0))
    s = Sheet(w, h); cx, cy = w / 2, h - r * 1.25 - 4
    s.shape(ellipse(cx, cy, r, r * 0.94), 'mustard', sh='coral', sh2='wood', hi='cream', seed=seed, tk=dict(r=r * 0.6),
            sh_rng=(0.3, 0.9), sh2_rng=(0.85, 1.0), hi_amt=0.55)
    s.shape(poly(path([((cx - r * 0.1, cy - r * 0.9), (cx - r * 0.35, cy - r * 0.3), (cx - r * 0.3, cy + r * 0.3), (cx - r * 0.05, cy + r * 0.85)),
                       ((cx - r * 0.05, cy + r * 0.85), (cx - r * 0.22, cy + r * 0.3), (cx - r * 0.26, cy - r * 0.3), (cx - r * 0.1, cy - r * 0.9))])),
            'coral', tone=None, sh='wood', sh_rng=(0, 1), seed=seed + 1)
    if stem:
        s.shape(poly([(cx - 1.0, cy - r * 0.86), (cx + 1.0, cy - r * 0.86), (cx + 1.8, cy - r * 1.5), (cx + 0.2, cy - r * 1.5)]), 'wood2', tone=None)
    return s.img()

def _fig(r, seed=0):
    w = int(r * 2.4 + 8); h = int(r * 2.9 + 8)
    s = Sheet(w, h); cx, cy = w / 2, h / 2 + r * 0.2
    pts = path([((cx, cy - r * 1.35), (cx + r * 0.35, cy - r * 1.2), (cx + r, cy - r * 0.6), (cx + r, cy + r * 0.1)),
                ((cx + r, cy + r * 0.1), (cx + r, cy + r * 0.8), (cx + r * 0.4, cy + r), (cx, cy + r)),
                ((cx, cy + r), (cx - r * 0.4, cy + r), (cx - r, cy + r * 0.8), (cx - r, cy + r * 0.1)),
                ((cx - r, cy + r * 0.1), (cx - r, cy - r * 0.6), (cx - r * 0.35, cy - r * 1.2), (cx, cy - r * 1.35))])
    s.shape(poly(pts), 'plum', sh='deep', hi='lav', seed=seed, tk=dict(r=r * 0.55), sh_rng=(0.4, 1.0), hi_amt=0.6)
    return s.img()

def _grapes(seed=0):
    w, h = 64, 76
    s = Sheet(w, h)
    rng = np.random.default_rng(seed)
    pts = []
    for row in range(6):
        n = max(1, 5 - row)
        for k in range(n):
            pts.append((w / 2 + (k - (n - 1) / 2) * 9.5 + rng.random() * 2, 14 + row * 9.5 + rng.random() * 2))
    s.shape(poly([(w / 2 - 1, 0), (w / 2 + 2, 0), (w / 2 + 1, 12), (w / 2 - 1, 12)]), 'wood2', tone=None)
    for i, (x, y) in enumerate(sorted(pts, key=lambda p: p[1])):
        s.shape(ellipse(x, y, 6.2, 6.6), 'lav', sh='plum', sh2='indigo', hi='cream', seed=seed + i, tk=dict(r=3.5),
                sh_rng=(0.25, 0.85), sh2_rng=(0.8, 1.0), hi_amt=0.7, bbox=(x - 9, y - 9, x + 9, y + 9))
    return s.img()

def _leaf(L=30, wd=12, seed=0, c='emerald', sh='petrol'):
    w, h = int(L + 8), int(wd + 8)
    s = Sheet(w, h); cy = h / 2
    pts = path([((4, cy), (L * 0.3, cy - wd * 0.62), (L * 0.75, cy - wd * 0.5), (L + 4, cy)),
                ((L + 4, cy), (L * 0.75, cy + wd * 0.5), (L * 0.3, cy + wd * 0.62), (4, cy))])
    s.shape(poly(pts), c, sh=sh, hi='mustard', seed=seed, tk=dict(r=4), hi_amt=0.4)
    s.shape(poly([(6, cy - 0.6), (L, cy - 0.3), (L, cy + 0.3), (6, cy + 0.8)]), sh, tone=None)
    return s.img()

def _bread():
    w, h = 104, 58
    s = Sheet(w, h)
    pts = path([((8, 44), (6, 22), (30, 8), (54, 8)), ((54, 8), (80, 8), (100, 22), (97, 42)),
                ((97, 42), (96, 50), (70, 52), (52, 52)), ((52, 52), (32, 52), (10, 51), (8, 44))])
    A = s.shape(poly(pts), 'bread', sh='wood', sh2='wood2', hi='gold', seed=610, tk=dict(r=16, vert=0.3), sh_rng=(0.32, 0.9), sh2_rng=(0.85, 1.0), hi_amt=0.6)
    s.shape(poly([(10, 46), (96, 44), (94, 51), (12, 52)]), 'wood', tone=None, sh='wood2', sh_rng=(0.0, 1.0), seed=611, clip=A)
    for i, x in enumerate((30, 50, 70)):
        sl = path([((x - 7, 26), (x - 3, 18), (x + 3, 14), (x + 8, 12)), ((x + 8, 12), (x + 4, 18), (x - 1, 22), (x - 7, 26))])
        s.shape(poly(sl), 'sand', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.6, seed=612 + i)
    rng = np.random.default_rng(9)
    for i in range(16):
        x, y = 22 + rng.random() * 62, 14 + rng.random() * 18
        s.shape(ellipse(x, y, 0.9, 0.7), 'deep', tone=None, bbox=(x - 3, y - 3, x + 3, y + 3))
    return s.img()

def _basket():
    """B'deki hasır sepetin birebir kopyası: meyve ve somun dolu (peşin alınmış ücret). Taban ortası (135, 213)."""
    w, h = 270, 230
    s = Sheet(w, h)
    cx, rim_y, rx, ry = 135, 138, 70, 14
    base_y, brx, bry = 204, 54, 9
    s.shape(ellipse(cx, rim_y, rx - 4, ry - 3), 'wood', tone=None, sh='wood2', sh_rng=(0, 1), seed=700)
    body = []
    for a in np.linspace(0, math.pi, 40): body.append((cx + rx * math.cos(a), rim_y + ry * math.sin(a)))
    body.append((cx - brx, base_y))
    for a in np.linspace(math.pi, 0, 40): body.append((cx + brx * math.cos(a), base_y + bry * math.sin(a)))
    body.append((cx + rx, rim_y))
    A = mask_from(poly(body), h, w)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip((yy - rim_y) / (base_y - rim_y), 0, 1)
    rr = rx + (brx - rx) * v
    u = np.clip((xx - cx) / np.maximum(rr, 1), -0.999, 0.999)
    ang = np.arcsin(u)
    rowc = (yy - (rim_y + (base_y - rim_y) * v) * 0) - (ry + (bry - ry) * v) * np.sqrt(1 - u * u)
    rowf = (rowc - rim_y) / 11.0
    row = np.floor(rowf)
    colf = ang / (math.pi / 15.0) + 0.5 * (row % 2)
    fu = colf - np.floor(colf); fv = rowf - row
    cell = np.sin(np.pi * fu) ** 0.6 * np.sin(np.pi * fv) ** 0.8
    light = 0.55 + 0.45 * np.sin(ang + 0.55)
    vshade = 1 - 0.25 * v
    t = np.clip(light * vshade * (0.35 + 0.65 * cell), 0, 1) * A
    bodylay = paint(A, 'sand', t, 0, 0, 701, [('bread', 0.28, 0.62), ('wood', 0.55, 0.88), ('wood2', 0.84, 1.0)], [('cream', 0.78, 1.0, 0.55)])
    over(s.a, bodylay.copy())
    for sgn in (-1, 1):
        ex = cx + sgn * (rx + 3)
        ring = np.clip(mask_from(ellipse(ex, rim_y + 10, 10, 8), h, w) - mask_from(ellipse(ex, rim_y + 10, 5.5, 4), h, w), 0, 1)
        tt = np.clip(0.4 + 0.5 * sgn, 0, 1) * np.ones_like(ring)
        over(s.a, paint(ring, 'sand', tt, 0, 0, 705 + sgn, [('wood', 0.3, 0.9)], [('cream', 0.7, 1.0, 0.4)]))
    def stamp(img, x, y, rot=0, sc=1.0):
        im = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        if sc != 1.0: im = im.resize((max(1, int(im.size[0] * sc)), max(1, int(im.size[1] * sc))), Image.LANCZOS)
        over(s.a, np.asarray(im, np.float32) / 255.0, int(x - im.size[0] / 2), int(y - im.size[1] / 2))
    lf = [_leaf(34, 13, 720 + i) for i in range(4)]
    stamp(lf[0], cx - 64, rim_y - 10, 25); stamp(lf[1], cx + 66, rim_y - 14, -30); stamp(lf[2], cx - 30, rim_y - 40, -70)
    stamp(_bread(), cx + 16, rim_y - 36, -10, 1.18)
    pom = [_apple(15, 730), _pomegranate(17, 731), _apple(15.5, 732)]
    apr = [_apricot(11.5, 740 + i, stem=False) for i in range(4)]
    fig = [_fig(10, 750 + i) for i in range(2)]
    stamp(apr[0], cx - 44, rim_y - 22); stamp(fig[0], cx - 24, rim_y - 24, 12)
    stamp(pom[0], cx - 52, rim_y - 4, 6)
    stamp(pom[1], cx + 50, rim_y - 10, -8)
    stamp(apr[1], cx + 24, rim_y - 6); stamp(apr[2], cx - 18, rim_y - 2)
    stamp(pom[2], cx + 4, rim_y + 2, -4); stamp(fig[1], cx + 34, rim_y + 4, 15); stamp(apr[3], cx - 36, rim_y + 6)
    stamp(_leaf(30, 12, 726), cx - 8, rim_y + 7, 10); stamp(_apricot(11, 745, stem=False), cx + 14, rim_y + 7); stamp(_fig(9.5, 752), cx - 26, rim_y + 8, -10)
    hb = rim_y - 3 + (ry - 2) * np.sqrt(np.clip(1 - ((xx - cx) / (rx - 6)) ** 2, 0, 1))
    front = bodylay.copy(); front[..., 3] *= (yy > hb)
    over(s.a, front)
    lip = np.clip(mask_from(ellipse(cx, rim_y + 3, rx + 1, ry + 6), h, w) - mask_from(ellipse(cx, rim_y, rx + 2, ry + 4), h, w), 0, 1) * (yy > rim_y)
    over(s.a, paint(lip * A, 'wood', np.full((h, w), 0.3, np.float32), 0, 0, 769, [('wood2', 0.3, 0.9)]))
    ring = np.clip(mask_from(ellipse(cx, rim_y, rx + 3, ry + 4.5), h, w) - mask_from(ellipse(cx, rim_y - 2.5, rx - 5, ry - 1.5), h, w), 0, 1)
    ring = ring * (yy > rim_y - 2)
    ang2 = np.arctan2((yy - rim_y) / ry, (xx - cx) / rx)
    twist = 0.5 + 0.5 * np.sin(ang2 * 30 + (yy - rim_y) * 0.9)
    trr = np.clip(0.42 + 0.5 * (0.5 + 0.4 * np.cos(ang2 - 0.5)) * (0.5 + 0.5 * twist), 0, 1)
    over(s.a, paint(ring, 'sand', trr, 0, 0, 770, [('bread', 0.35, 0.7), ('wood', 0.62, 1.0)], [('cream', 0.6, 1.0, 0.7), ('ivory', 0.85, 1.0, 0.4)]))
    stamp(lf[3], cx + 60, rim_y + 8, 200)
    stamp(_grapes(760), cx - 64, rim_y + 22, -18)
    return s.img()

SEC = dict(FL=(554, 1008), FR=(844, 1008), NR=(876, 1050), NL=(548, 1050))
def _seccade():
    """B'deki seccadenin birebir kopyası (yazısız; sade kenar şeridi, kıbleye bakan kemer, püsküller)"""
    ox, oy, w, h = 512, 990, 400, 76
    FL, FR, NR, NL = SEC['FL'], SEC['FR'], SEC['NR'], SEC['NL']
    res = np.zeros((h, w, 4), np.float32)
    def L(p): return (p[0] - ox, p[1] - oy)
    def quad_at(u0, u1, v0, v1):
        def P(u, v):
            a = (FL[0] + (FR[0] - FL[0]) * u, FL[1]); b = (NL[0] + (NR[0] - NL[0]) * u, NL[1])
            return (a[0] + (b[0] - a[0]) * v - ox, a[1] + (b[1] - a[1]) * v - oy)
        return [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], P
    side = [L(NL), L(NR), (NR[0] - ox + 1, NR[1] - oy + 4), (NL[0] - ox - 1, NL[1] - oy + 4)]
    over(res, paint(mask_from(poly(side), h, w), 'plum', np.full((h, w), 0.5, np.float32), ox, oy, 1001, [('deep', 0.3, 0.8)]))
    full, P = quad_at(0, 1, 0, 1)
    Af = mask_from(poly(full), h, w)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    tl = np.clip(0.5 + 0.48 * (xx / w) - 0.12 * (yy / h), 0, 1)
    over(res, paint(Af, 'cream', tl, ox, oy, 1002, [('peach', 0.35, 0.8), ('coral', 0.8, 1.0)], [('ivory', 0.7, 1.0, 0.5)]))
    inner, _ = quad_at(0.055, 0.945, 0.16, 0.84)
    Ai = mask_from(poly(inner), h, w)
    over(res, paint(Ai, 'coral', tl, ox, oy, 1003, [('rose', 0.12, 0.4), ('plum', 0.42, 0.9), ('deep', 0.94, 1.0)], [('peach', 0.7, 1.0, 0.6)]))
    l1, _ = quad_at(0.07, 0.93, 0.25, 0.75); l2, _ = quad_at(0.077, 0.923, 0.3, 0.7)
    Al = np.clip(mask_from(poly(l1), h, w) - mask_from(poly(l2), h, w), 0, 1)
    over(res, paint(Al, 'mustard', tl, ox, oy, 1004, [('wood', 0.5, 1.0)], [('cream', 0.85, 1.0, 0.4)]))
    arch = [P(u, v) for u, v in [(0.64, 0.36), (0.8, 0.36), (0.86, 0.42), (0.895, 0.5), (0.86, 0.58), (0.8, 0.64), (0.64, 0.64)]]
    archi = [P(u, v) for u, v in [(0.66, 0.42), (0.79, 0.42), (0.84, 0.46), (0.865, 0.5), (0.84, 0.54), (0.79, 0.58), (0.66, 0.58)]]
    Aa = mask_from(poly(arch), h, w); Aai = mask_from(poly(archi), h, w)
    over(res, paint(np.clip(Aa - Aai, 0, 1), 'cream', tl, ox, oy, 1005, [('peach', 0.4, 1.0)]))
    over(res, paint(Aai, 'plum', tl, ox, oy, 1006, [('deep', 0.6, 1.0)], [('coral', 0.6, 1.0, 0.5)]))
    for u, sgn in ((0.0, -1), (1.0, 1)):
        for k in range(11):
            v = 0.06 + k * 0.088
            x0, y0 = P(u, v)
            pts = [(x0, y0 - 0.8), (x0 + sgn * 7, y0 - 0.5), (x0 + sgn * 7, y0 + 0.7), (x0, y0 + 0.9)]
            over(res, paint(mask_from(poly(pts), h, w), 'cream', np.full((h, w), 0.8 if sgn > 0 else 0.45, np.float32), ox, oy, 1010 + k,
                            [('peach', 0.4, 0.9)], soft=0.3))
    img, (cx0, cy0) = crop(res)
    return img, dict(o=(ox + cx0, oy + cy0))

def _perched(part):
    """dala konmuş küçük ötücü kuş (B'deki kuş; sola bakar). part: body | head | tail"""
    if part == 'body':
        s = Sheet(56, 44)
        pts = path([((10, 20), (16, 8), (34, 6), (44, 14)), ((44, 14), (50, 22), (46, 34), (34, 36)), ((34, 36), (24, 38), (14, 34), (10, 20))])
        A = s.shape(poly(pts), 'indigo', sh='night', sh2='deep', hi='lav', seed=800, tk=dict(r=9), hi_amt=0.35)
        s.shape(poly(path([((10, 20), (10, 30), (18, 37), (28, 37)), ((28, 37), (22, 30), (18, 22), (14, 16))])), 'coral', sh='wood', hi='peach', seed=801, tk=dict(r=6), clip=A)
        s.shape(poly(path([((22, 16), (32, 12), (44, 16), (48, 24)), ((48, 24), (40, 28), (30, 28), (22, 16))])), 'night', tone=None, sh='deep', sh_rng=(0, 1), seed=802)
        s.shape(poly([(24, 36), (26, 36), (26, 43), (24, 43)]), 'wood2', tone=None)
        s.shape(poly([(30, 36), (32, 36), (32, 43), (30, 43)]), 'wood2', tone=None)
        return s.img()
    if part == 'head':
        s = Sheet(34, 30)
        s.shape(ellipse(18, 15, 10, 9.5), 'indigo', sh='night', hi='lav', seed=810, tk=dict(r=5), hi_amt=0.3)
        s.shape(poly(path([((9, 15), (10, 20), (14, 24), (20, 24)), ((20, 24), (16, 20), (12, 17), (9, 15))])), 'coral', tone=None)
        s.shape(poly([(9, 13), (1, 15.5), (9, 17)]), 'mustard', tone=None, sh='wood', sh_rng=(0, 1), seed=811)
        s.shape(ellipse(14, 12.5, 1.8, 1.8), 'deep', tone=None)
        s.shape(ellipse(13.4, 11.9, 0.6, 0.6), 'cream', tone=None)
        return s.img()
    s = Sheet(34, 18)
    s.shape(poly([(2, 6), (30, 2), (32, 10), (4, 12)]), 'night', tone=None, sh='deep', sh_rng=(0, 1), seed=820)
    return s.img()

def _twig():
    w, h = 150, 64
    s = Sheet(w, h)
    s.shape(poly(limb((3, 20), (40, 26), (90, 32), (144, 28), 9, 4)), 'wood', tone='auto', sh='wood2', hi='bread', seed=830, tk=dict(r=4))
    for i, (x, y, a) in enumerate([(60, 28, 40), (100, 32, -30), (130, 28, 20), (30, 24, -50)]):
        lf = _leaf(26, 11, 831 + i, 'emerald', 'petrol').rotate(a, resample=Image.BICUBIC, expand=True)
        over(s.a, np.asarray(lf, np.float32) / 255.0, int(x - lf.size[0] / 2), int(y - lf.size[1] / 2 + (8 if a > 0 else -6)))
    return s.img()

def _sprig(seed=0, n=5):
    w, h = 124, 114          # yapraklar tuvalin içinde: kök (22, 24)
    res = np.zeros((h, w, 4), np.float32)
    rng = np.random.default_rng(seed)
    stem = limb((22, 24), (36, 32), (50, 46), (60, 62), 4.5, 2)
    over(res, paint(mask_from(poly(stem), h, w), 'wood', np.full((h, w), 0.5, np.float32), 0, 0, seed, [('wood2', 0.3, 0.9)]))
    for i in range(n):
        u = (i + 0.6) / n
        bx, by = 22 + 38 * u, 24 + 38 * u
        ang = (35 + 70 * rng.random()) * (1 if i % 2 else -1) + 55
        lf = _leaf(24 + rng.random() * 10, 10 + rng.random() * 3, seed + 3 + i, 'emerald' if i % 2 else 'leaf2', 'petrol').rotate(-ang, resample=Image.BICUBIC, expand=True)
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        over(res, np.asarray(lf, np.float32) / 255.0, int(bx + ca * 12 - lf.size[0] / 2), int(by + sa * 12 - lf.size[1] / 2))
    return rgba_img(res)

def _flyer(phase, span=40, sc=4):
    """uçan kuş (yandan, sola-yukarı uzaklaşan küçük ötücü): gövde + iki kavisli kanat; phase -1..1 (kanat yukarı..aşağı)"""
    S_ = span * sc
    w, h = int(S_ * 1.2), int(S_ * 0.95)
    s = Sheet(w, h); cx, cy = w / 2, h * 0.52
    lift = -0.34 * phase if phase < 0 else -0.34 * phase * 0.9
    lift = -0.30 + 0.55 * (phase + 1) / 2          # -0.30 (yukarı) .. 0.25 (aşağı)
    bend = 0.12 - 0.12 * (phase + 1) / 2
    for sgn in (-1, 1):
        tip = (cx + sgn * S_ * 0.5, cy + S_ * lift)
        elb = (cx + sgn * S_ * 0.22, cy - S_ * bend + S_ * lift * 0.35)
        up = path([((cx + sgn * S_ * 0.03, cy - S_ * 0.02), (cx + sgn * S_ * 0.1, cy - S_ * bend * 1.2), elb, elb),
                   (elb, (elb[0] + sgn * S_ * 0.1, elb[1] + S_ * lift * 0.2), (tip[0] - sgn * S_ * 0.08, tip[1] - S_ * 0.01), tip)])
        dn = path([(tip, (tip[0] - sgn * S_ * 0.1, tip[1] + S_ * 0.05), (elb[0] + sgn * S_ * 0.04, elb[1] + S_ * 0.08), (elb[0], elb[1] + S_ * 0.07)),
                   ((elb[0], elb[1] + S_ * 0.07), (cx + sgn * S_ * 0.1, cy + S_ * 0.06), (cx + sgn * S_ * 0.04, cy + S_ * 0.06), (cx, cy + S_ * 0.06))])
        s.shape(poly(up + dn), 'indigo' if sgn > 0 else 'night', tone=None)
    s.shape(ellipse(cx, cy + S_ * 0.03, S_ * 0.07, S_ * 0.075), 'indigo', tone=None)
    s.shape(ellipse(cx - S_ * 0.005, cy + S_ * 0.055, S_ * 0.045, S_ * 0.04), 'coral', tone=None)
    s.shape(poly([(cx - S_ * 0.035, cy + S_ * 0.08), (cx + S_ * 0.035, cy + S_ * 0.08), (cx, cy + S_ * 0.16)]), 'night', tone=None)
    a = rim_light(s.a, 'peach', width=sc * 1.0, dens=0.55, seed=9, diry=-0.9)
    return rgba_img(a).resize((w // sc, h // sc), Image.LANCZOS)

def _bfly_wing():
    w, h = 36, 42
    s = Sheet(w, h)
    up = path([((w - 1, 19), (w - 11, 5), (9, 0), (4, 9)), ((4, 9), (1, 17), (15, 21), (w - 1, 21))])
    lo = path([((w - 1, 22), (23, 23), (9, 31), (13, 38)), ((13, 38), (19, 41), (29, 33), (w - 1, 25))])
    s.shape(poly(up), 'mustard', sh='coral', hi='cream', seed=880, tk=dict(r=6), hi_amt=0.4)
    s.shape(poly(lo), 'coral', sh='plum', seed=881, tk=dict(r=5))
    s.shape(ellipse(10, 10, 3.2, 3.2), 'cream', tone=None)
    return s.img()

def _bfly_body():
    s = Sheet(10, 28)
    s.shape(ellipse(5, 14, 2.6, 10), 'deep', tone=None)
    return s.img()

def _mote():
    w = 12
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.sqrt((xx - 5.5) ** 2 + (yy - 5.5) ** 2)
    a = np.clip(1 - d / 3.2, 0, 1) ** 1.3
    out = np.zeros((w, w, 4), np.float32); out[..., :3] = C['cream']; out[..., 3] = a
    return rgba_img(out)

def soft_shadow(rx, ry, dens=0.62, color='petrol', seed=60, skew=0.0):
    """yumuşak, ince taneli temas gölgesi: düzgün alfa düşüşü × ince tane (siyah benek değil). skew: sola uzama"""
    pad = 6
    w, h = int(rx * 2 * (1 + abs(skew)) + 2 * pad), int(ry * 2 + 2 * pad)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = w / 2 + rx * skew * 0.0; cy = h / 2
    dx = (xx - w / 2) / (rx * (1 + abs(skew)))
    dx = dx + skew * 0.35 * (1 - np.clip(dx * dx, 0, 1))
    r2 = dx * dx + ((yy - cy) / ry) ** 2
    A = smooth(1.0, 0.15, r2) * dens
    g = noise(h, w, seed % 4, seed)
    A = A * (0.72 + 0.28 * (g < 0.6))
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = col(color); out[..., 3] = cv2.GaussianBlur(A.astype(np.float32), (0, 0), 0.7)
    return rgba_img(out)

# ============================ ZEMİN ve YOL ============================
GR_BOX = (-760, 950, 2100, 1520)          # d=1 zemin (dünya)

def ground_top(x):
    """d=1 zeminin üst kenarı: bahçe tarafında (x<0) biraz aşağıda (bahçe ağaçları çayırın üstünde, bu kenarın ardında durur)"""
    k = smooth(-160.0, 60.0, x)
    return 1006.0 * (1 - k) + 964.0 * k + 4 * np.sin(np.asarray(x, np.float32) / 120.0) + 3 * np.sin(np.asarray(x, np.float32) / 47.0) * (1 - k)

def _ground():
    """ağaç gölgesi (ışık sağdan: gölge sola uzar), yürüme çizgisinde ışık, aşağı doğru sakin orta-koyu bant tonu,
    altta koyulaşan zemin. Mana bandına düşen kısım (dünya y ~1075–1560) tek tonlu ve sakindir."""
    ox, oy, w, h = GR_BOX
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = xx + ox; Y = yy + oy
    top = ground_top(X[0])[None, :]
    edge = np.clip((Y - top) / 26.0, 0, 1)
    A = (noise(h, w, 900, ox, oy) < edge * 1.25).astype(np.float32)
    A = cv2.GaussianBlur(A, (0, 0), 0.4)
    # tek ağacın gölgesi (B ile aynı merkez; ışık sağdan alçak: sola daha uzun)
    ryy = np.where(Y > 1014, 120.0, 52.0)
    sh = np.clip(1 - (((X - 230) / np.where(X < 230, 560.0, 430.0)) ** 2 + ((Y - 1014) / ryy) ** 2), 0, 1) ** 0.4
    # bahçe tarafı: ağaçların arkasında, hafif gölgeli
    shb = np.clip(1 - (((X + 330) / 420.0) ** 2 + ((Y - 1012) / 70.0) ** 2), 0, 1) ** 0.6 * 0.55
    lit = np.clip(0.9 - 0.6 * np.maximum(sh, shb) + 0.06 * np.clip(X / 1300.0, -0.5, 1), 0, 1)
    band = np.clip(0.35 + 0.045 * np.sin(X / 270.0 - Y / 95.0 + 0.8 * np.sin(X / 610.0)) - 0.30 * smooth(1560.0, 2150.0, Y), 0, 1)
    k = smooth(1036, 1078, Y)
    t = lit * (1 - k) + band * k
    lay = paint(A, 'emerald', t, ox, oy, 901, [('leaf2', 0.22, 0.58), ('petrol', 0.58, 0.95), ('deep', 0.9, 1.0)],
                [(SUNLEAF, 0.72, 1.0, 0.5), ('gold', 0.93, 1.0, 0.1)])
    img, (cx0, cy0) = crop(lay)
    return img, dict(o=(ox + cx0, oy + cy0))

PATH_PTS = [(-760, 1060), (-520, 1051), (-300, 1042), (-90, 1035), (40, 1031.5), (150, 1030)]
def _path():
    """toprak yol: soldan (yakından) gelip yürüme çizgisine kıvrılır, ağaca yaklaşırken çimde soluklaşıp biter"""
    ox, oy, w, h = -780, 1000, 960, 90
    xs = np.array([p[0] for p in PATH_PTS], np.float32); ys = np.array([p[1] for p in PATH_PTS], np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = xx + ox; Y = yy + oy
    cy = np.interp(X[0], xs, ys)[None, :]
    hw = np.interp(X[0], [-760, -300, 40, 150], [17, 13, 10, 8])[None, :]
    d = np.abs(Y - cy) / hw
    fade = smooth(150.0, -20.0, X) * smooth(-790.0, -740.0, X)
    edge = smooth(1.15, 0.55, d)
    A = ((noise(h, w, 940, ox, oy) < edge * fade * 1.15) & (edge * fade > 0.02)).astype(np.float32)
    A = cv2.GaussianBlur(A, (0, 0), 0.4)
    shade = np.clip(1 - (((X - 230) / 560.0) ** 2), 0, 1) ** 0.4
    t = np.clip(0.82 - 0.38 * shade - 0.22 * smooth(0.2, 1.0, d) + 0.08 * (Y < cy), 0, 1)
    lay = paint(A, 'sand', t, ox, oy, 941, [('peach', 0.25, 0.6), ('wood', 0.55, 0.9), ('leaf2', 0.85, 1.0)], [('cream', 0.75, 1.0, 0.55)])
    img, (cx0, cy0) = crop(lay)
    return img, dict(o=(ox + cx0, oy + cy0))

def _blades(w, h, n=7, seed=0, base='emerald', sh='petrol', hi=None, spread=0.8, lean=0.0):
    """B'nin ince ot öbeği: taban daralır ve tane ile toprağa karışır. Yapraklar tuvalin içinde. anchor (w/2, h)"""
    rng = np.random.default_rng(seed)
    res = np.zeros((h, w, 4), np.float32)
    for i in range(n):
        bx = w / 2 + (rng.random() - 0.5) * w * 0.3
        lx = (rng.random() - 0.5 + lean) * w * spread
        lx = float(np.clip(lx, -(bx - 4), (w - 4) - bx))
        bh = h * (0.45 + 0.55 * rng.random()); bw = w * (0.022 + 0.022 * rng.random())
        tip = (bx + lx, max(3.0, h - bh))
        pts = path([((bx - bw, h + 2), (bx - bw * 0.7, h - bh * 0.45), (tip[0] - lx * 0.25, tip[1] + bh * 0.18), tip),
                    (tip, (tip[0] - lx * 0.12, tip[1] + bh * 0.3), (bx + bw * 0.6, h - bh * 0.42), (bx + bw, h + 2))])
        A = mask_from(poly(pts), h, w)
        t = tone_lin(h, w, (0, h - bh), (0, h)) * 0.9 + 0.1 * (i % 2)
        over(res, paint(A, base, t, 0, 0, seed + i, [(sh, 0.35, 0.95)], [(hi, 0.8, 1.0, 0.5)] if hi is not None else ()))
    yy = np.arange(h, dtype=np.float32)[:, None]
    fade = np.clip((h - yy) / (h * 0.22), 0, 1)
    res[..., 3] *= noise(h, w, seed + 40) < fade * 1.1
    return rgba_img(res)

# ---------------- ön plan (D'nin eli: kalın, kıvrık yapraklar, ışığa bakan kenarda altın tane; 2x çizilip küçültülür) ----------------
def _blade_pts(bx, by, h, w, lean, curl, n=18):
    tip = (bx + lean, by - h)
    c1 = (bx + lean * 0.12, by - h * 0.45); c2 = (bx + lean * 0.68 + curl, by - h * 0.84)
    left = bez((bx - w / 2, by), (c1[0] - w * 0.42, c1[1]), (c2[0] - w * 0.16, c2[1]), tip, n)
    right = bez(tip, (c2[0] + w * 0.2, c2[1] + h * 0.04), (c1[0] + w * 0.48, c1[1] + h * 0.05), (bx + w / 2, by), n)
    return left + right

def _leaf_pts(bx, by, L, wdt, ang, n=16, rnd=False):
    a = math.radians(ang); ux, uy = math.sin(a), -math.cos(a); vx, vy = -uy, ux
    P = lambda s_, t_: (bx + ux * L * s_ + vx * wdt * t_, by + uy * L * s_ + vy * wdt * t_)
    if rnd:
        side1 = bez(P(0, 0), P(0.1, 0.7), P(0.8, 0.78), P(1, 0.04), n); side2 = bez(P(1, 0.04), P(1.04, -0.5), P(0.3, -0.62), P(0, 0), n)
    else:
        side1 = bez(P(0, 0), P(0.25, 0.55), P(0.7, 0.5), P(1, 0), n); side2 = bez(P(1, 0), P(0.72, -0.42), P(0.28, -0.5), P(0, 0), n)
    return side1 + side2

def _shade_mix(a, k=0.22, tint='petrol'):
    a = a.copy(); a[..., :3] = a[..., :3] * (1 - k) + col(tint) * k
    return a

OLIVE = mix('mustard', 'leaf2', 0.45)

def _fg_tuft(seed, w, h, base='leaf2', sh='petrol', rim='gold', rim2=None, n=None, wide=1.0, tip=None, shade=0.0):
    """dolgun ot öbeği: kalın, kıvrık yapraklar; ışığa (sağ üst) bakan kenar altın/zeytin tane. Yan paylar eğimi karşılar."""
    sc = 2.0
    W_, H_ = int(w * sc), int(h * sc)
    s = Sheet(W_, H_)
    rng = np.random.default_rng(seed)
    n = n or int(7 + rng.integers(0, 4))
    bl = []
    for j in range(n):
        bx = W_ / 2 + (rng.random() - 0.5) * W_ * 0.3
        hh = H_ * (0.5 + 0.48 * rng.random())
        ww = W_ * (0.09 + 0.05 * rng.random()) * wide
        lean = (rng.random() - 0.6) * W_ * 0.5
        lean = float(np.clip(lean, -(bx - ww - 6), (W_ - 6 - ww) - bx))
        curl = (rng.random() - 0.5) * W_ * 0.08
        bl.append((hh, bx, ww, lean, curl))
    bl.sort(key=lambda b: -b[0])
    for j, (hh, bx, ww, lean, curl) in enumerate(bl):
        pts = _blade_pts(bx, H_ + 2, min(hh, H_ - 8), ww, lean, curl)
        A_ = s.shape(poly(pts), base if j % 3 else sh, sh=sh, sh2=mix('petrol', 'deep', 0.55), hi=rim, sh_rng=(0.38, 0.92), sh2_rng=(0.8, 1.0), hi_rng=(0.8, 1.0), hi_amt=0.5,
                     seed=seed * 7 + j, tk=dict(r=ww * 0.45, vert=0.55))
        if tip is not None and j % 2 == 0:
            yy_ = np.arange(H_, dtype=np.float32)[:, None]
            dt_ = smooth(H_ + 2 - hh * 0.62, H_ + 2 - hh * 0.98, yy_) * A_
            m_ = (noise_raw(H_, W_, j % 4, seed * 3 + j) < dt_ * 0.8) & (A_ > 0.5)
            s.a[m_, :3] = col(tip)
    a = rim_light(s.a, rim2 or rim, width=1.4 * sc, dens=0.85, seed=seed % 97, diry=-0.8)
    a = rim_light(a, rim, width=3.0 * sc, dens=0.4, seed=seed % 89 + 1, diry=-0.8)
    if shade: a = _shade_mix(a, shade)
    yy_ = np.arange(H_, dtype=np.float32)[:, None]
    fade = smooth(H_ + 1, H_ * 0.84, yy_)
    a[..., 3] *= np.where(noise_raw(H_, W_, seed % 4, seed) < fade, 1.0, 0.0)
    return rgba_img(a).resize((W_ // 2, H_ // 2), Image.LANCZOS)

def _fg_flower(kind, r, stem_h, seed, shade=0.12, n=1):
    """kır çiçeği öbeği (papatya / gelincik / düğün çiçeği): kıvrık saplar, yaprak; ışığa bakan kenar altın"""
    sc = 2.0
    rng = np.random.default_rng(seed)
    R = r * sc; Hs = stem_h * sc
    W_, H_ = int(R * 3.6 + n * R * 2.4 + 16), int(Hs + R * 2.8 + 12)
    s = Sheet(W_, H_)
    if kind == 'daisy': pc, ps, cc, cs = 'cream', 'sand', 'mustard', 'bread'
    elif kind == 'poppy': pc, ps, cc, cs = mix('coral', 'plum', 0.13), mix('coral', 'plum', 0.45), 'night', 'deep'
    else: pc, ps, cc, cs = 'mustard', 'bread', 'gold', 'bread'
    heads = []
    for q in range(n):
        bx = W_ / 2 + (q - (n - 1) / 2) * R * 1.25 + (rng.random() - 0.5) * R * 0.4
        hh = Hs * [1.0, 0.68, 0.86][(q + seed // 60) % 3] * (0.94 + 0.06 * rng.random()) if n > 1 else Hs
        tx = W_ / 2 + (q - (n - 1) / 2) * R * 2.15 + (rng.random() - 0.5) * R * 0.7; ty = H_ - 2 - hh
        tx = float(np.clip(tx, R * 1.25 + 4, W_ - R * 1.25 - 4))
        st = bez((bx, H_ - 1), (bx, H_ - hh * 0.4), (tx + (bx - tx) * 0.3, ty + hh * 0.35), (tx, ty), 16)
        th = 1.3 * sc
        s.shape(poly([(x - th, y) for x, y in st] + [(x + th, y) for x, y in st[::-1]]), mix('emerald', 'leaf2', 0.35), tone=None, seed=seed + q)
        lf = _leaf_pts(bx, H_ - hh * 0.32, hh * 0.3, hh * 0.08, 38 + rng.random() * 20)
        s.shape(poly(lf), mix('emerald', 'leaf2', 0.4), sh='petrol', seed=seed + 10 + q, tk=dict(r=hh * 0.04))
        heads.append((tx, ty))
    stems_a = s.a.copy(); s.a[:] = 0
    for q, (tx, ty) in enumerate(heads):
        if kind == 'poppy':
            # gelincik: dört geniş, üst üste binen, kenarı dalgalı taç yaprağı (arkada 2, önde 2); göbek yalnız öndekilerin arasından görünür
            tilt = [-13.0, 9.0, -4.0, 14.0, -9.0][(q * 2 + seed // 60) % 5]
            c_, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            tr = lambda P: [(tx + x * c_ - y * s_, ty + x * s_ + y * c_) for x, y in P]
            mir = 1 if (q + seed // 60) % 2 else -1
            def petal(ang, L_, hw, ph, y0=0.60):
                v = np.linspace(-1, 1, 49); aa = np.radians(mir * (ang + hw * v))
                rr = L_ * np.sqrt(np.maximum(0, 1 - np.abs(v) ** 3.4)) * (1 + (0.045 * np.sin(7.5 * v + ph) + 0.030 * np.sin(14.0 * v + 2 * ph)) * smooth(1.0, 0.75, np.abs(v)))
                return tr([(R * r_ * math.sin(a_), R * y0 - R * r_ * math.cos(a_) * 0.95) for a_, r_ in zip(aa, rr)])
            j0 = float(rng.random() * 6.28)
            dk = mix(pc, 'plum', 0.30)
            for ang, L_, hw, e in ((36, 1.52, 50, 0), (-24, 1.66, 54, 1)):
                s.shape(poly(petal(ang, L_, hw, j0 + e)), dk, sh=mix('coral', 'plum', 0.62), sh2='plum', hi=mix(pc, 'peach', 0.25), sh_rng=(0.4, 1.1), sh2_rng=(0.9, 1.1), hi_rng=(0.65, 1), hi_amt=0.5,
                        seed=seed + 19 + q + 7 * e, tk=dict(r=R * 0.25))
            gx, gy = tr([(mir * 0.16 * R, -0.24 * R)])[0]
            s.shape(ellipse(gx, gy, R * 0.34, R * 0.25), 'plum', tone=None)
            for i in range(9):
                a_ = i / 9 * 2 * math.pi + j0
                s.shape(ellipse(gx + R * 0.27 * math.cos(a_), gy - R * 0.04 + R * 0.20 * math.sin(a_), R * 0.045, R * 0.045), 'mustard', tone=None)
            s.shape(ellipse(gx, gy - R * 0.03, R * 0.15, R * 0.13), mix('leaf2', 'night', 0.6), tone=None)
            for ang, L_, hw, e in ((68, 1.10, 46, 2), (-46, 1.12, 62, 3)):
                s.shape(poly(petal(ang, L_, hw, j0 + e)), pc, sh=ps, sh2=mix('coral', 'plum', 0.7), hi='peach', sh_rng=(0.45, 1.1), sh2_rng=(0.92, 1.1), hi_rng=(0.8, 1), hi_amt=0.3,
                        seed=seed + 20 + q + 7 * e, tk=dict(r=R * 0.25))
        else:
            npet = 8 if kind == 'daisy' else 5
            for i in range(npet):
                a = i / npet * 2 * math.pi + q
                L_ = R * (0.95 if kind == 'daisy' else 0.75)
                pts = _leaf_pts(tx, ty, L_, R * (0.34 if kind == 'daisy' else 0.5), math.degrees(a) + 90, 8)
                pts = [(tx + (x - tx), ty + (y - ty) * 0.72) for x, y in pts]
                s.shape(poly(pts), pc, sh=ps, sh_rng=(0.35, 1.0), seed=seed + 30 + i, tk=dict(r=R * 0.15))
            s.shape(ellipse(tx, ty, R * 0.3, R * 0.22), cc, sh=cs, sh_rng=(0.3, 0.9), seed=seed + 50 + q, tk=dict(r=R * 0.15))
    a = rim_light(_shade_mix(s.a, shade), 'gold', width=1.2 * sc, dens=0.7, seed=seed % 50 + 3)
    st_ = _shade_mix(stems_a, shade)
    over(st_, a, 0, 0)
    yy_ = np.arange(H_, dtype=np.float32)[:, None]
    st_[..., 3] *= np.where(noise_raw(H_, W_, seed % 4, seed) < smooth(H_ + 1, H_ * 0.9, yy_), 1.0, 0.0)
    im = rgba_img(st_)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

def _fg_bush(w, h, seed, base='leaf2', blossom=None, shade=0.0):
    """yuvarlak çalı (kümelenmiş yaprak öbekleri, kenarda tek tek yapraklar); blossom: üstünde küçük çiçekler (krem/gül)"""
    sc = 2.0
    W_, H_ = int(w * sc), int(h * sc)
    s = Sheet(W_, H_)
    rng = np.random.default_rng(seed)
    blobs = []
    for j in range(7):
        r = H_ * (0.18 + 0.12 * rng.random())
        bx = W_ * (0.2 + 0.6 * rng.random()); by = H_ * (0.52 + 0.26 * rng.random())
        bx = float(np.clip(bx, r * 1.55 + 8, W_ - r * 1.55 - 8)); by = float(max(by, r * 1.35 + 8))
        blobs.append((by, bx, r))
    blobs.append((H_ * 0.76, W_ * 0.5, H_ * 0.24))
    blobs.sort()
    for j, (by, bx, r) in enumerate(blobs):
        fs = [ellipse(bx, by, r * 1.15, r * 0.95)]
        for q in range(8):
            a = -math.pi * (0.04 + 0.92 * q / 7) + (rng.random() - 0.5) * 0.2
            rr = r * (0.3 + 0.12 * rng.random())
            fs.append(ellipse(bx + math.cos(a) * r * 1.0, by + math.sin(a) * r * 0.82, rr, rr * 0.9))
        s.shape(many(*fs), base if j % 2 else mix('leaf2', 'petrol', 0.35), sh='petrol', sh2='deep', hi=OLIVE, sh_rng=(0.25, 0.8), sh2_rng=(0.62, 1.0),
                hi_rng=(0.78, 1), hi_amt=0.6, seed=seed + j, tk=dict(r=r * 0.55, vert=0.3))
    if blossom is not None:
        U = s.a[..., 3].copy()
        tl = tone_auto(U, r=H_ * 0.2, vert=0.4)
        k = 0
        for _ in range(400):
            x = rng.random() * W_; y = rng.random() * H_ * 0.9
            xi, yi = int(x), int(y)
            if U[yi, xi] < 0.95 or tl[yi, xi] < 0.42: continue
            if xi < 14 or xi > W_ - 14 or yi < 14: continue
            rr = (3.2 + rng.random() * 2.4) * sc
            for i in range(5):
                a = i / 5 * 2 * math.pi + rng.random()
                s.shape(ellipse(x + math.cos(a) * rr * 0.55, y + math.sin(a) * rr * 0.45, rr * 0.5, rr * 0.42), blossom[0], sh=blossom[1], sh_rng=(0.4, 1.0),
                        seed=seed + 100 + k, tk=dict(r=rr * 0.3), bbox=(x - rr * 1.3, y - rr * 1.3, x + rr * 1.3, y + rr * 1.3))
            s.shape(ellipse(x, y, rr * 0.22, rr * 0.2), 'mustard', tone=None, bbox=(x - rr, y - rr, x + rr, y + rr))
            k += 1
            if k >= 14: break
    a = rim_light(s.a, 'gold', width=1.4 * sc, dens=0.8, seed=seed % 30 + 2, diry=-0.75)
    a = rim_light(a, OLIVE, width=3.4 * sc, dens=0.4, seed=seed % 30 + 3, diry=-0.75)
    if shade: a = _shade_mix(a, shade)
    yy_ = np.arange(H_, dtype=np.float32)[:, None]
    a[..., 3] *= np.where(noise_raw(H_, W_, seed % 4, seed) < smooth(H_ + 1, H_ * 0.9, yy_), 1.0, 0.0)
    im = rgba_img(a)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

# ============================ ADAM (kanonik figür: figure.build_parts, KF çözünürlükte) ============================
KF = 1.5
FIG_NAMES = ['head', 'body', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'foot', 'foot_far', 'lid']
def fig_parts():
    """kanonik parçalar (figure.build_parts(k=KF)); a2_fig_* olarak önbellekte. Işık kenarı yok (B ile aynı adam)."""
    names = ['a2_fig_' + n for n in FIG_NAMES]
    ok = all(os.path.exists(os.path.join(ASSET_DIR, n + '.png')) and os.path.exists(os.path.join(ASSET_DIR, n + '.json')) for n in names)
    P_ = None if ok else FIG.build_parts(k=KF)
    out = {}
    for n in FIG_NAMES:
        img, m = cached('a2_fig_' + n, (lambda n=n: (P_[n][0], dict(a=list(P_[n][1])))), meta=True)
        out[n] = (img, tuple(m['a']))
    return out

# --- adım planı (B'nin foot_state yaklaşımı): yere basan ayak dünyada sabit; son iki adım B'nin ilk adımlarıyla aynı
# (ayak, x_from, x_to, gövde_b0, gövde_b1)
STEPS = []
for _i in range(7):
    tn = 355.0 - 120.0 * _i; tf = 420.0 - 120.0 * _i
    STEPS.append(('f', tf - 120.0, tf, tf - 90.0, tf - 34.0))
    STEPS.append(('n', tn - 120.0, tn, tn - 85.0, tn - 29.0))
STEPS.append(('n', 355.0, 480.0, 390.0, 450.0))
STEPS.sort(key=lambda s: s[3])

def foot_state(ft, X):
    x, lift, rot, prog = None, 0.0, 0.0, None
    for f, a, b, b0, b1 in STEPS:
        if f != ft: continue
        if X < b0:
            if x is None: x = a
            break
        if X <= b1:
            s_ = (X - b0) / (b1 - b0)
            x = a + (b - a) * ease(s_)
            lift = math.sin(math.pi * s_) * 7.0
            rot = 9 * math.sin(math.pi * min(1, s_ * 2)) * (s_ < 0.5) - 7 * math.sin(math.pi * max(0, s_ * 2 - 1)) * (s_ >= 0.5)
            prog = s_
            break
        x = b
    return x, lift, rot, prog

def _ik(target, s0=(84.0, 52.0), L1=62.0, L2=50.0, elbow_back=True):
    """omuzdan bileğe iki kemik: (sh, el) derece (figure.py yönleri: 0 aşağı, + geri)"""
    dx, dy = target[0] - s0[0], target[1] - s0[1]
    d = clamp(math.hypot(dx, dy), abs(L1 - L2) + 1e-3, L1 + L2 - 1e-3)
    a0 = math.atan2(-dx, dy)                         # aşağıdan saat yönünde (geri +)
    c = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    a1 = math.acos(clamp(c, -1, 1))
    sh = a0 + (a1 if elbow_back else -a1)
    c2 = (L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2)
    el = (math.pi - math.acos(clamp(c2, -1, 1))) * (-1 if elbow_back else 1)
    return math.degrees(sh), math.degrees(el)

CHEST = _ik((104.0, 73.0))         # yakın el göğüste (şükür): bilek hedefi gövde yerelinde
BLINKS = [1.62, 4.05, 6.95]
T_GR = 6.4                           # şükür hareketi

_pc = {}
def pose(t):
    if t in _pc: return _pc[t]
    X = man_x(t)
    xn, _, _, pn = foot_state('n', X)
    xf, _, _, pf = foot_state('f', X)
    d = clamp((xf - xn) / 120.0, -1, 1)
    sw = pn if pn is not None else pf
    swing_x = (xn if pn is not None else xf) if sw is not None else X
    bob = -2.4 * math.sin(math.pi * sw) if sw is not None else 0.0
    br = math.sin(2 * math.pi * t / 3.7)
    bob += 0.9 * br                                                     # nefes
    g = ease((t - T_GR) / 0.55) * (1 - ease((t - 7.2) / 0.6))           # şükür: yakın el göğüse gelir, sonra iner
    sh_n = lerp(-14 * d, CHEST[0], g)
    el_n = lerp(-12 - 8 * max(0.0, d), CHEST[1], g)
    sh_f = 14 * d * (1 - 0.35 * g)
    el_f = -10 - 6 * max(0.0, -d)
    head = (1.2 * math.sin(math.pi * sw) if sw is not None else 0.0) + 0.6 * math.sin(2 * math.pi * t / 3.7 + 1.0)
    head += 4.0 * ease((t - T_GR - 0.1) / 0.6) * (1 - ease((t - 7.25) / 0.6))      # baş hafifçe ÖNE eğilir (asla yukarı değil)
    lean = 1.3 + 0.3 * g
    # etek: salınan bacak tarafına (öne/geriye) hafif kayma; uçta gecikmeli dalga
    hem = clamp((swing_x - X + 20.0) * 0.07, -5.5, 4.5) + 0.8 * math.sin(2 * math.pi * t / 0.83 + 0.6)
    p = dict(sh_n=sh_n, el_n=el_n, sh_f=sh_f, el_f=el_f, head=head, lean=lean, bob=bob, hem=hem / S, breath=1 + 0.004 * br)
    if len(_pc) > 4000: _pc.clear()
    _pc[t] = p
    return p

def man_node(depth=1.0):
    """kanonik figür; etek salınımı yalnız cübbe görüntüsüne (baş ve kollar değil), göz kırpma (lid), çıplak ayaklar adım planıyla"""
    P_ = fig_parts(); k = KF
    root = Node(None, pos=lambda t: (man_x(t), G), scale=S / k, depth=depth, name='man')
    def g(key, dv=0.0): return lambda t: pose(t).get(key, dv)
    body_y = -332 * k
    bimg, banc = P_['body']
    def bpos(t):
        p = pose(t); return (0.0, body_y + p.get('bob', 0) * k)
    def arm(nm, ks, ke):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]; h_img, h_anc = P_['hand_' + nm]
        hand = Node(h_img, anchor=h_anc, pos=(FIG.WRIST[0] * k, FIG.WRIST[1] * k), name='hand_' + nm)
        sleeve = Node(f_img, pos=(0, 0))
        fa = Node(None, anchor=f_anc, pos=(FIG.ELBOW[0] * k, FIG.ELBOW[1] * k), rot=g(ke), children=[hand, sleeve])
        return Node(u_img, anchor=u_anc, pos=(FIG.SHOULDER[0] * k, FIG.SHOULDER[1] * k), rot=g(ks), children=[fa])
    himg, hanc = P_['head']; limg, lanc = P_['lid']
    lid = Node(limg, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head', children=[lid])
    robe = Node(bimg, anchor=banc, pos=banc, shear=lambda t: pose(t)['hem'] / 322.0, sy=g('breath', 1.0))
    body = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[robe, head])
    bfar = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('far', 'sh_f', 'el_f')])
    bnear = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('near', 'sh_n', 'el_n')])
    fimg, fanc = P_['foot']; ffimg, ffanc = P_['foot_far']
    def fpos(ft):
        def p(t):
            X = man_x(t); x, lift, _, _ = foot_state(ft, X)
            return ((x - X) / S * k, (-10 - lift / S) * k)
        return p
    def frot(ft): return lambda t: foot_state(ft, man_x(t))[2]
    foot_far = Node(ffimg, anchor=ffanc, pos=fpos('f'), rot=frot('f'))
    foot_near = Node(fimg, anchor=fanc, pos=fpos('n'), rot=frot('n'))
    root.children = [foot_far, bfar, body, foot_near, bnear]
    return root


# ============================ RÜZGÂR IŞIĞI (C'nin LitWave / FieldWind yaklaşımı: sabit tane, kayan yumuşak yoğunluk; flaş yok) ============================
_GFC = {}
def gust_field(h, w, sx, sy, seed):
    key = (h, w, seed)
    if key in _GFC: return _GFC[key]
    rng = np.random.default_rng(seed)
    g = rng.random((h // 4 + 8, w // 4 + 8)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), sx / 4, sigmaY=sy / 4)
    g = cv2.resize(g, ((w // 4 + 8) * 4, (h // 4 + 8) * 4), interpolation=cv2.INTER_CUBIC)[:h, :w]
    g = (g - g.mean()) / (g.std() + 1e-6)
    _GFC[key] = (0.5 + 0.5 * np.tanh(g * 0.9)).astype(np.float32)
    return _GFC[key]

def _hook_blit(node, out, canvas, M, a):
    node.img = Image.fromarray(out, 'RGBA'); node._mip = None; node.__dict__.pop('_pmc', None)
    engine.blit(canvas, node, M, a)

class LitWave:
    """bir taç kütlesinin üstünde soldan sağa geçen ışık öbekleri"""
    def __init__(self, lit_img, wx0, seed, speed=190.0, amt=0.8, lo=0.46, hi=0.76, sc=1.0):
        a = np.asarray(lit_img.convert('RGBA'))
        self.h, self.w = a.shape[:2]; self.ds = 3; self.speed = speed; self.amt = amt; self.lo, self.hi = lo, hi
        self.rgb = a[..., :3]; self.al = a[..., 3]
        self.hs, self.ws = self.h // 3 + 1, self.w // 3 + 1
        span = int(speed * (T1 - T0 + 2) / 3) + 8
        self.G = gust_field(self.hs, self.ws + span, 120 * sc / 3, 70 * sc / 3, seed)
        self.n = noise_raw(self.h, self.w, 2, seed)
        self.xc = wx0 + self.w / 2; self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        fo = (T1 + 1 - t) * self.speed / 3
        off = int(fo); fr = fo - off
        g = self.G[:, off:off + self.ws] * (1 - fr) + self.G[:, off + 1:off + 1 + self.ws] * fr
        dens = smooth(self.lo, self.hi, g) * min(1.0, 0.62 + 0.4 * gust(t, self.xc)) * self.amt
        d = cv2.resize(dens.astype(np.float32), (self.ws * 3, self.hs * 3), interpolation=cv2.INTER_LINEAR)[:self.h, :self.w]
        out = np.zeros((self.h, self.w, 4), np.uint8)
        out[..., :3] = self.rgb; out[..., 3] = np.where(self.n < d, self.al, 0)
        _hook_blit(self.node, out, canvas, M, a)

class FieldLight:
    """çayır/zemin üstünde rüzgârla ilerleyen ışık (ya da bulut gölgesi) kuşakları. R=(x0,y0,x1,y1) dünya; fade(Y, X)->0..1"""
    def __init__(self, R, fade, c1, c2, seed, speed=230.0, sx=170.0, sy=55.0, lo=0.52, hi=0.8, amt=0.62):
        x0, y0, x1, y1 = R; self.R = R; self.w, self.h = x1 - x0, y1 - y0; self.speed = speed; self.lo, self.hi = lo, hi
        self.n = (noise_raw(self.h, self.w, 1, seed) * 255).astype(np.uint8)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        self.fade = (np.clip(fade(yy, xx), 0, 1) * amt * 255).astype(np.float32)
        a1 = (col(c1) * 255).astype(np.uint8); a2 = (col(c2) * 255).astype(np.uint8)
        self.rgb = np.where((noise_raw(self.h, self.w, 2, seed) < 0.55)[..., None], a1[None, None], a2[None, None]).astype(np.uint8)
        span = int(speed * (T1 - T0 + 2) / 4) + 8
        self.G = gust_field(self.h // 4 + 3, self.w // 4 + 4 + span, sx / 4, sy / 4, seed)
        self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        x0, y0 = self.R[:2]
        wc = np.linalg.inv(M) @ np.array([[0, 0, 1], [canvas.width, 0, 1], [0, canvas.height, 1], [canvas.width, canvas.height, 1]], np.float64).T
        X0 = int(max(0, math.floor(wc[0].min() - x0) - 2)); X1 = int(min(self.w, math.ceil(wc[0].max() - x0) + 2))
        Y0 = int(max(0, math.floor(wc[1].min() - y0) - 2)); Y1 = int(min(self.h, math.ceil(wc[1].max() - y0) + 2))
        if X1 <= X0 or Y1 <= Y0: return
        fo = (T1 + 1 - t) * self.speed / 4; off = int(fo); fr = fo - off
        gx0, gx1 = X0 // 4, X1 // 4 + 2; gy0, gy1 = Y0 // 4, Y1 // 4 + 2
        g = self.G[gy0:gy1, gx0 + off:gx1 + off] * (1 - fr) + self.G[gy0:gy1, gx0 + off + 1:gx1 + off + 1] * fr
        d = cv2.resize(smooth(self.lo, self.hi, g).astype(np.float32), ((gx1 - gx0) * 4, (gy1 - gy0) * 4), interpolation=cv2.INTER_LINEAR)
        d = d[Y0 - gy0 * 4:Y0 - gy0 * 4 + (Y1 - Y0), X0 - gx0 * 4:X0 - gx0 * 4 + (X1 - X0)] * self.fade[Y0:Y1, X0:X1]
        out = np.empty((Y1 - Y0, X1 - X0, 4), np.uint8)
        out[..., :3] = self.rgb[Y0:Y1, X0:X1]; out[..., 3] = (self.n[Y0:Y1, X0:X1] < d) * np.uint8(255)
        _hook_blit(self.node, out, canvas, M @ mT(x0 + X0, y0 + Y0), a)

# ============================ KURGU ============================
def tree_nodes(pre, masses, box, sb, roots_pivot, depth, amp=1.0, fruits=(), sprigs=(), lit_amt=0.5, wob=0.14):
    """tree_build parçalarından ağaç: gövde kökünden hafif, her taç kütlesi kendi dalının ucunda salınır; meyveler kütleye bağlı.
    masses dünya koordinatında; fruits=[(kütle, dünya x, y, img, anchor)], sprigs=[(kütle, x, y, açı, img)]"""
    n = len(masses)
    names = [pre + '_canback', pre + '_trunk'] + [f'{pre}_mass{i}' for i in range(n)] + [f'{pre}_lit{i}' for i in range(n)]
    TA = asset_group(names, box)
    bx, by, px, py = roots_pivot                  # yerel çizim kökü (dünya) ve salınım çapası
    root = Node(None, anchor=(px, py), pos=(bx + px, by + py), rot=lambda t: wob * (math.sin(2 * math.pi * t / 4.6 + sb) + 1.1 * gust(t, bx + px) - 0.3), depth=depth)
    root.children += [put(TA[pre + '_canback']), put(TA[pre + '_trunk'])]
    root.children += [Node(im_, anchor=(20, 22), pos=(sx_, sy_), rot=sway(4.5, 2.03, sx_, base=a0)) for (mi, sx_, sy_, a0, im_) in sprigs if mi < 0]   # dal ucu sürgünü
    for i, (cx, cy, rx, ry, b, _) in enumerate(masses):
        img, m = TA[f'{pre}_mass{i}']; lit, _m = TA[f'{pre}_lit{i}']
        ox_, oy_ = m['o']
        a_ = amp * (1.05 + 0.5 * ((i * 7) % 5) / 4)
        kids = [Node(None, hook=LitWave(lit, bx + ox_, sb + 900 + i, amt=lit_amt, sc=clamp(rx / 200.0, 0.55, 1.0)))]
        for (mi, sx_, sy_, a0, im_) in sprigs:
            if mi == i: kids.append(Node(im_, anchor=(20, 22), pos=(sx_ - ox_, sy_ - oy_), rot=sway(4.5, 1.7 + (len(kids) % 4) * 0.33, sx_, base=a0)))
        for j, (mi, fx, fy, im_, an_, sc_) in enumerate(fruits):
            if mi == i:
                kids.append(Node(im_, anchor=an_, pos=(fx - ox_, fy - oy_), scale=sc_, rot=wind(3.4, 2.1 + (j % 5) * 0.27, j * 1.7, bx + fx, g=1.5)))
        root.children.append(Node(img, anchor=(cx - ox_, cy - oy_ + ry * 0.6), pos=(cx, cy + ry * 0.6),
                                  rot=wind(a_, 2.7 + (i % 5) * 0.41, i * 1.3, bx + cx, g=0.95), children=kids))
    return root

def _fruit_sprites(kind):
    if kind == 'pom': return [cached(f'a2_pom{j}', lambda j=j: _pomegranate(14.5 + j, 640 + j, crown_up=False)) for j in range(2)]
    if kind == 'apple': return [cached(f'a2_apple{j}', lambda j=j: _apple(12.5 + j, 650 + j)) for j in range(2)]
    return [cached(f'a2_apr{j}', lambda j=j: _apricot(12.5 + j, 660 + j)) for j in range(2)]

# bahçe ağaçlarında meyve yerleri: (kütle, u, v) kütle yarıçapına göre; hepsi baştan dalda
OR_FRUIT = [(0, -0.45, 0.1), (0, 0.15, 0.62), (0, -0.75, 0.62), (1, 0.45, 0.05), (1, -0.1, 0.55), (1, 0.8, 0.5), (2, -0.35, -0.15), (2, 0.4, -0.25), (2, 0.05, 0.35),
            (3, -0.5, 0.2), (3, 0.05, 0.72), (3, -0.75, 0.75), (4, 0.55, 0.15), (4, 0.1, 0.75), (4, 0.8, 0.7), (5, -0.45, 0.3), (5, 0.35, 0.15), (5, 0.0, 0.8),
            (6, -0.35, 0.7), (6, 0.4, 0.8), (7, -0.3, 0.75), (7, 0.45, 0.65)]

def orchard_nodes():
    out = []
    for q, (nm, bx, by, f, flip, sb, kind, d, hz) in enumerate(ORCH):
        parts, roots, masses = _or_parts(f, flip)
        spr = _fruit_sprites(kind); fr = []
        for j, (mi, u, v) in enumerate(OR_FRUIT):
            if q == 1 and (mi == 6 or j in (15, 16, 21)): continue   # açılışta adamın sırtına/beline/göğsüne teğet narlar yok;               # yürürken elin hizasına düşen meyve olmasın (elinde tutuyor gibi okunur)
            cx, cy, rx, ry, *_ = masses[mi]
            im = spr[j % 2]
            an = (im.width / 2, 3 if kind != 'pom' else 6)
            fr.append((mi, cx + u * rx * 0.85, cy + v * ry * 0.85 - 10 * f, im, an, f * (1.0 + 0.1 * ((j * 5) % 3 - 1))))
        out.append(tree_nodes(nm, masses, (lambda q=q: _orch_tree(ORCH[q])), sb, (bx, by, 0, 0), d, amp=1.15, fruits=fr, lit_amt=0.5, wob=0.2))
    return out

def lone_tree_node():
    ap = _fruit_sprites('apple')
    fr = []
    own = [8, 9, 8, 5, 5, 7, 6, 4, 5, 3, 2, 9, 0, 6]                       # meyvenin bağlı olduğu kütle
    for j, ((fx, fy), mi) in enumerate(zip(LT_FRUIT, own)):
        fr.append((mi, fx, fy - 26, ap[j % 2], (ap[j % 2].width / 2, 3), 1.0))
    spg = [cached(f'a2_sprig{k}', lambda k=k: _sprig(620 + k * 11)) for k in range(4)]
    sp = [(mi, x, y, a, spg[k % 4]) for k, (mi, x, y, a) in enumerate(LT_SPRIGS)]
    return tree_nodes('a2_lt', LT_MASSES, _lone_tree, 400, (0, 0, 178, 1010), 1.0, amp=1.0, fruits=fr, sprigs=sp, lit_amt=0.72)

def _birds(L):
    """üç küçük kuş 1.0'da bahçe ağacının tacından kalkar; 4–6 pozlu yumuşak kanat çırpma"""
    NP = 7
    poses = [cached(f'a2_fly{k}', lambda k=k: _flyer(-1 + 2 * k / (NP - 1), span=58)) for k in range(NP)]
    out = []
    for i, (t0, p0, p1, p2, dur, sc) in enumerate(BIRDS):
        def pos(t, t0=t0, p0=p0, p1=p1, p2=p2, dur=dur):
            u = clamp((t - t0) / dur, 0, 1.6); e = u * (0.45 + 0.55 * min(u, 1)) if u < 1 else 1 + (u - 1) * 1.55
            x = (1 - e) ** 2 * p0[0] + 2 * (1 - e) * e * p1[0] + e * e * p2[0]
            y = (1 - e) ** 2 * p0[1] + 2 * (1 - e) * e * p1[1] + e * e * p2[1]
            return (x, y + 5 * math.sin(2 * math.pi * (t - t0) / 0.9 + i))
        for k in range(NP):
            def vis(t, k=k, t0=t0, i=i, dur=dur):
                if not (t0 <= t < t0 + dur * 1.6): return False
                ph = math.sin(2 * math.pi * (t - t0) / (0.30 + 0.02 * i))
                return int(round((ph + 1) / 2 * (NP - 1))) == k
            im = poses[k]
            out.append(Node(im, anchor=(im.width / 2, im.height * 0.52), pos=pos, scale=(lambda t, t0=t0, sc=sc: sc * (0.55 + 0.45 * ease((t - t0) / 0.25))),
                            rot=8 - 4 * i, visible=vis, depth=0.9))
    return out

BIRDS = [(1.0, (-135, 442), (-190, 330), (-440, 262), 1.5, 1.1), (1.15, (-78, 436), (-60, 300), (-300, 205), 1.6, 1.0), (1.3, (-22, 450), (60, 340), (-170, 190), 1.7, 0.92)]

def build():
    L = []
    # --- gök, bulutlar
    L.append(Node(cached('a2_sky', _sky), pos=SKY_BOX[:2], depth=SKY_D))
    for i, (sx, sy, w, h, sp) in enumerate([(120, 250, 330, 128, 9.0), (930, 170, 380, 146, 11.0), (560, 95, 250, 96, 8.0), (-190, 150, 280, 108, 10.0), (1180, 400, 260, 100, 10.0)]):
        c = cached(f'a2_cloudb{i}', lambda w=w, h=h, i=i: _cloud(w, h, 330 + i))
        wx, wy = wpt(5.0, CLOUD_D, sx, sy)
        L.append(Node(c, anchor=(w / 2, h * 0.8), pos=(lambda t, x=wx, y=wy, sp=sp: (x + sp * (t - 5.0), y)), depth=CLOUD_D))
    # --- uzak ve orta tepeler, uzak ağaçlar, çit, çayır
    L.append(Node(cached('a2_far', _far), pos=FAR_BOX[:2], depth=FAR_D))
    ridge_pts = []
    def mk_mid():
        im, top = _mid(); return im, dict(top=[[float(a), float(b)] for a, b in top])
    mimg, mm = cached('a2_mid', mk_mid, meta=True)
    tp = np.array(mm['top'])
    def ridge_y(x): return MID_BOX[1] + float(np.interp(x - MID_BOX[0], tp[:, 0], tp[:, 1]))
    L.append(Node(mimg, pos=MID_BOX[:2], depth=MID_D))
    for i, (x, sc) in enumerate([(-300, 0.9), (-215, 0.7), (60, 0.8), (140, 1.0), (690, 0.85), (760, 0.65), (930, 1.0), (1040, 0.75), (1110, 0.95)]):
        dt = cached(f'a2_dtree{i % 3}', lambda i=i: _dtree(360 + i))
        L.append(Node(dt, anchor=(dt.width / 2, dt.height), pos=(x, ridge_y(x) + 10), scale=sc, rot=wind(1.2, 3.1 + i * 0.3, i, x), depth=DTREE_D))
    L.append(Node(cached('a2_meadow', _meadow), pos=MEAD_BOX[:2], depth=MEAD_D))
    x0, y0, w, h = MEAD_BOX
    L.append(Node(None, depth=MEAD_D, hook=FieldLight((x0, y0 + 50, x0 + w, y0 + h - 100), lambda Y, X: smooth(770, 815, Y), mix('emerald', 'gold', 0.62), mix('emerald', 'gold', 0.5), 57,
                                                     speed=180, sx=190, sy=30, amt=0.36)))
    L.append(Node(cached('a2_hedge', _hedge), anchor=(0, 92), pos=(-700, 838), depth=HEDGE_D))
    # --- bahçe: üç yüklü ağaç (baştan dolu)
    orch = orchard_nodes()
    o1, o2, o3 = orch
    birds = _birds(L)
    osh = cached('a2_osh', lambda: soft_shadow(190, 20, dens=0.6, seed=64, skew=0.25))
    for spec, nd in ((ORCH[2], o3), (ORCH[0], o1)):
        L.append(Node(osh, anchor=(osh.width / 2, osh.height / 2), pos=(spec[1] - 40, spec[2] + 2), scale=spec[3], depth=spec[7])); L.append(nd)
    L += birds
    L.append(Node(osh, anchor=(osh.width / 2, osh.height / 2), pos=(ORCH[1][1] - 40, ORCH[1][2] + 2), depth=ORCH[1][7])); L.append(o2)
    # --- zemin ve yol; tek ağaç (kök zeminin üstünde)
    gimg, gm = cached('a2_ground', _ground, meta=True)
    L.append(Node(gimg, pos=tuple(gm['o']), depth=1.0))
    gx0, gx1 = GR_BOX[0], GR_BOX[0] + GR_BOX[2]
    L.append(Node(None, depth=1.0, hook=FieldLight((gx0, 1400, gx1, 2460), lambda Y, X: (0.35 * smooth(1420, 1520, Y) + 0.65 * smooth(1510, 1660, Y)) * (0.8 + 0.2 * smooth(1640, 2000, Y)), mix('emerald', 'gold', 0.34),
                                                   mix('leaf2', 'emerald', 0.8), 41, speed=230, sx=190, sy=60, amt=0.46)))
    pimg, pm = cached('a2_path', _path, meta=True)
    L.append(Node(pimg, pos=tuple(pm['o']), depth=1.0))
    for i, (gx, gy, s_) in enumerate([(-640, 1012, 0.9), (-500, 1008, 0.8), (-250, 1010, 0.9), (-190, 1012, 0.7), (20, 1000, 1.0), (92, 1002, 0.9), (330, 1004, 0.9), (520, 1002, 1.0),
                                      (930, 1012, 1.1), (1010, 1006, 0.9), (760, 996, 0.8), (1090, 1016, 1.0), (1180, 1010, 1.1)]):
        g = cached(f'a2_gtuft{i % 3}', lambda i=i: _blades(70, 58, n=8, seed=380 + i, base='emerald', sh='petrol', hi=SUNLEAF))
        L.append(Node(g, anchor=(35, 58), pos=(gx, gy + 3), scale=s_, rot=wind(3.4, 2.3 + (i % 4) * 0.35, i * 1.9, gx, g=1.6), depth=1.0))
    L.append(lone_tree_node())
    # --- seccade: baştan yerinde
    simg, sm = cached('a2_seccade', _seccade, meta=True)
    ss = cached('a2_secsh', lambda: soft_shadow(176, 8, dens=0.5, seed=61))
    L.append(Node(ss, anchor=(ss.width / 2, ss.height / 2), pos=(708, 1050), depth=1.0))
    L.append(Node(simg, pos=tuple(sm['o']), depth=1.0))
    # --- adam ve temas gölgesi
    ms = cached('a2_mansh', lambda: soft_shadow(84, 8, dens=0.6, seed=63, skew=0.3))
    L.append(Node(ms, anchor=(ms.width / 2, ms.height / 2), pos=lambda t: (man_x(t) - 14, G + 2), depth=1.0))
    L.append(man_node(1.0))
    # --- dolu sepet yolun ön kenarında: adam arkasından geçer, sepet hiç örtülmez
    bs = cached('a2_bassh', lambda: soft_shadow(88, 10, dens=0.62, seed=62, skew=0.2))
    L.append(Node(bs, anchor=(bs.width / 2, bs.height / 2), pos=(BAS[0] - 10, BAS[1] + 1), depth=1.0))
    L.append(Node(cached('a2_basket', _basket), anchor=(135, 213), pos=BAS, depth=1.0))
    # --- polen
    mote = cached('a2_mote', _mote); rng = np.random.default_rng(31)
    for k in range(16):
        mx, my = -520 + rng.random() * 1500, 620 + rng.random() * 360
        p1, p2, ph, vx = 2.8 + rng.random() * 1.8, 3.4 + rng.random() * 1.6, rng.random() * 6.28, 12 + rng.random() * 12
        L.append(Node(mote, anchor=(6, 6), pos=(lambda t, mx=mx, my=my, p1=p1, ph=ph, vx=vx: (mx + vx * t + 8 * math.sin(2 * math.pi * t / p1 + ph), my - 3 * t + 6 * math.sin(2 * math.pi * t / (p1 * 1.4) + ph * 2))),
                      scale=0.7 + 0.5 * rng.random(), alpha=(lambda t, p2=p2, ph=ph: 0.2 + 0.3 * (0.5 + 0.5 * math.sin(2 * math.pi * t / p2 + ph))), depth=1.02))
    L += leaf_nodes()
    L += foreground()
    return Shot(T0, T1, Camera(cam, ref=REF), L)

BAS = (252, 1044)                 # sepet adamın ÖNÜNDE durur: A ve B'de aynı yer, figürden sonra çizilir

def leaf_nodes():
    """rüzgârla kopan yapraklar: 4.4 dalgasıyla ağaçlardan sağa süzülür, çimene iner"""
    lf = [cached('a2_leaf0', lambda: _leaf(26, 11, 690, mix('emerald', 'gold', 0.4), 'leaf2')), cached('a2_leaf1', lambda: _leaf(24, 10, 691, 'mustard', 'coral'))]
    out = []
    for k, (x0, y0, x1, y1, ta, dur) in enumerate([(-250, 700, 60, 1002, 4.45, 2.6), (-190, 640, 210, 1022, 4.6, 3.1), (-20, 660, 330, 1010, 4.85, 2.9), (30, 730, 366, 1040, 4.95, 2.4),
                                                    (560, 640, 930, 1016, 5.15, 3.0), (760, 640, 1090, 1012, 5.3, 2.8), (-330, 620, -160, 1012, 0.2, 3.2), (420, 690, 470, 1006, 1.4, 3.6)]):
        def u_(t, ta=ta, dur=dur): return clamp((t - ta) / dur)
        def lp(t, x0=x0, y0=y0, x1=x1, y1=y1, u_=u_, k=k):
            u = u_(t); e = 1 - (1 - u) ** 1.6
            return (lerp(x0, x1, e) + 20 * math.sin(2 * math.pi * u * 1.7 + k) * (1 - u * u) * min(1, u * 5), lerp(y0, y1, u ** 1.25))
        def lr(t, u_=u_, k=k): u = u_(t); return 42 * math.sin(2 * math.pi * u * 1.7 + 0.5 + k) * (1 - u) + 8 * u
        def lsy(t, u_=u_, k=k): u = u_(t); return 1.0 - (1 - u) * 0.45 * (0.5 + 0.5 * math.sin(2 * math.pi * u * 3.1 + k))
        im = lf[k % 2]
        out.append(Node(im, anchor=(im.width / 2, im.height / 2), pos=lp, rot=lr, sy=lsy, alpha=(lambda t, ta=ta: clamp((t - ta) / 0.12)), depth=1.0, visible=(lambda t, ta=ta: t >= ta)))
    return out

# ---------------- ön plan: kameraya doğru yükselen çiçekli çayır. Yer düzlemi: 8.0'daki ekran taban çizgisi -> derinlik (perspektif tutarlı)
def fg_d(sy8): return 1.0 + 0.40 * clamp((sy8 - 1400) / 600.0)

def foreground():
    rng = np.random.default_rng(77)
    items = []
    TIP = mix('emerald', 'gold', 0.4)
    def place(u, sy8):
        d = fg_d(sy8)
        a = wpt(0.0, d, -140, 0)[0]; b = wpt(T1, d, 1220, 0)[0]
        return a + (b - a) * u, wpt(T1, d, 0, sy8)[1], d
    def rot(amp, per, wx, i, lean=1.0): return lambda t: lean + amp * (0.5 * math.sin(2 * math.pi * t / per + wx / 260.0 + i) + 1.25 * gust(t, wx) - 0.3)
    tf = [cached(f'a2_fgt{i}', lambda i=i: _fg_tuft(300 + i, 190, 200, base=[mix('emerald', 'leaf2', 0.65), mix('emerald', 'leaf2', 0.25), 'leaf2'][i % 3], n=[7, 5, 9, 6, 4, 8][i], rim=OLIVE, rim2='gold',
                                                    tip=TIP if i % 2 else None, shade=0.05)) for i in range(6)]
    # sıralar: taban çizgisi 1405..2010 (8.0 ekranı); uzaktan yakına büyür ve seyrelir
    rows = [(1370, 12, 0.19), (1412, 13, 0.26), (1466, 13, 0.36), (1525, 12, 0.48), (1600, 11, 0.6), (1690, 10, 0.76), (1795, 10, 0.92), (1905, 10, 1.1), (2010, 11, 1.25)]
    q = 0
    for r, (sy, n, sc) in enumerate(rows):
        for i in range(n):
            u = (i + 0.5 + 0.22 * math.sin(i * 2.4 + r) + 0.7 * (rng.random() - 0.5)) / n        # öbek öbek, düzensiz aralık
            wx, wy, d = place(u, sy + (rng.random() - 0.5) * 44)
            z8 = cam(T1)[2] ** d
            s_ = sc * (0.8 + 0.45 * rng.random()) / z8 * 0.92
            im = tf[(q * 5 + r) % 6]; q += 1
            items.append((d, Node(im, anchor=(im.width / 2, im.height), pos=(wx, wy), scale=s_, rot=rot(3.2, 2.3 + (i % 4) * 0.35, wx, i), depth=d)))
    kinds = [('daisy', 22, 112, 3), ('poppy', 22, 120, 2), ('butter', 17, 98, 3), ('daisy', 25, 132, 2), ('poppy', 20, 104, 3), ('butter', 18, 112, 2)]
    fl = [cached(f'a2_fflb{i}', lambda i=i, k=k: _fg_flower(k[0], k[1], k[2], 500 + 60 * i, n=k[3], shade=0.03)) for i, k in enumerate(kinds)]
    for i, (u, sy, sc) in enumerate(FLOWERS):
        wx, wy, d = place(u, sy); z8 = cam(T1)[2] ** d
        im = fl[i % 6]
        items.append((d + 0.004, Node(im, anchor=(im.width / 2, im.height), pos=(wx, wy), scale=sc / z8, rot=rot(4.2, 2.0 + (i % 3) * 0.35, wx, i * 1.3, lean=0.3), depth=d)))
    bu = [cached(f'a2_fbush{i}', lambda i=i: _fg_bush(330, 210, 820 + i * 9, blossom=[('rose', 'coral'), ('cream', 'sand'), None][i])) for i in range(3)]
    for i, (u, sy, sc, b) in enumerate(BUSHES):
        wx, wy, d = place(u, sy); z8 = cam(T1)[2] ** d
        items.append((d + 0.002, Node(bu[b], anchor=(165, 208), pos=(wx, wy), scale=sc / z8, rot=rot(0.9, 3.1, wx, i, lean=0.0), depth=d)))
    items.sort(key=lambda p: p[0])
    out = [n for _, n in items]
    # kelebekler: alt çiçeklerin üstünde
    wing = cached('a2_bwing', _bfly_wing); bb = cached('a2_bbody', _bfly_body); ww, wh = wing.size
    for k, (u, sy, per) in enumerate([(0.30, 1500, 7.4), (0.62, 1560, 8.3)]):
        wx, wy, d = place(u, sy)
        def bpos(t, wx=wx, wy=wy, per=per, k=k):
            a = 2 * math.pi * t / per + k * 2.0
            return (wx + 40 * t + 130 * math.sin(a) + 24 * math.sin(3.1 * a), wy - 60 - 40 * math.sin(2 * a + 0.5) - 14 * math.sin(5.3 * a))
        flap = lambda t, k=k: 0.2 + 0.8 * abs(math.cos(math.pi * t / 0.34 + k))
        out.append(Node(None, pos=bpos, rot=lambda t, per=per, k=k: 12 * math.cos(2 * math.pi * t / per + k * 2.0), scale=0.95, depth=d, children=[
            Node(wing, anchor=(ww, wh / 2), sx=flap), Node(wing, anchor=(ww, wh / 2), sx=(lambda t, f=flap: -f(t))), Node(bb, anchor=(bb.width / 2, bb.height / 2))]))
    return out

FLOWERS = [(0.10, 1470, 0.62), (0.17, 1560, 0.8), (0.25, 1500, 0.66), (0.33, 1640, 1.0), (0.42, 1540, 0.78), (0.50, 1470, 0.6), (0.56, 1650, 1.05), (0.64, 1530, 0.75), (0.72, 1700, 1.15),
           (0.79, 1500, 0.7), (0.88, 1610, 0.95), (0.95, 1740, 1.2), (0.46, 1760, 1.25), (0.06, 1690, 1.1), (0.37, 1840, 1.4), (0.68, 1850, 1.4), (0.84, 1860, 1.45)]
BUSHES = [(0.02, 1640, 1.1, 0), (0.405, 1600, 0.85, 1), (0.93, 1660, 1.05, 0)]
