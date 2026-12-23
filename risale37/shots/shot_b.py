# PLAN B (8.0–14.4): "Evet, biz ücretimizi almışız. Ona göre hizmetle ve ubudiyetle muvazzafız."
# Fikir: A'daki tek ağacın altı, yakından. DOLU SEPET = peşin alınmış ücret: açılışta sepet ve adam kareyi paylaşır, ağaçtan iki elma
# daha sepete iner ("almışız"); adam sepetin yanından geçip seccadeye varır, durur ve kıyamda el bağlar ("muvazzafız").
# Kamera A'nın geri çekilişini sürdürür ve adamla sağa kayar: sonda sepet ARKASINDA, seccade ayağının altında, tek karede.
# Dünya A'nın dünya koordinatlarıdır (ağaç, sepet, seccade, yol, bahçe aynı yerde). Çiziciler A'dan yerel kopya (b2_*).
# Edep: güneş diski/hale yok; başın arkası hep koyu taç; seccade saygılı, yazısız, üstünde leke yok; ekmek yerde değil sepette.
import math, os, numpy as np, cv2
from PIL import Image
import lib
from lib import *
import engine
from engine import Node, Camera, Shot, mT, mS
import figure as FIG

T0, T1 = 8.0, 14.4
TF1, TF2, TFALL = 9.0, 9.4, 0.58         # elmaların kopuşu ve düşüş süresi
T_KIY = 11.3
EVENTS = [
    (8.0, 'cut', 'yakın plan: ağacın altında dolu sepet (peşin ücret) ve yanından geçen adam'),
    (TF1, 'group', 'ağaçtan iki elma daha dolu sepete iner (9.0, 9.4)'),
    (10.1, 'main', 'adam seccadeye basar, yumuşakça durur (yürüyüş -> duruş)'),
    (T_KIY, 'main', 'adam kıyamda el bağlar, başı hafifçe secde yerine eğilir'),
]
SFX = [(TF1 + 0.1 + TFALL, 'pop_soft', 0.3), (TF2 + 0.1 + TFALL, 'pop_soft', 0.26), (10.06, 'cloth', 0.22), (T_KIY, 'cloth', 0.22)]

# ------------------------------------------------------------------ dünya (A ile aynı)
G = 1030.0; S = 1.08
BAS = (252, 1044)                 # sepet adamın ÖNÜNDE durur: A ve B'de aynı yer, figürden sonra çizilir
K = 1.5                          # yakın plan varlıklarının çözünürlük çarpanı (kamera 1.5 -> 1.08)

# ------------------------------------------------------------------ kamera: tek yönde geri çekiliş + sağa kayış (kübik Hermite)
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

Z0, Z1 = 1.50, 1.08
_TS = [8.0, 10.0, 12.0, 14.4]
LZ = _knots(math.log(Z0), [-0.056, -0.062, -0.052, -0.030], _TS, math.log(Z1 / Z0))
CXK = _knots(335.0, [46, 54, 34, 12], _TS, 225.0)
def cam(t):
    z = math.exp(_herm(LZ, t))
    return (_herm(CXK, t), G - 50.0 / z, z)
REF = cam(T1)[:2]                # son kadraj: bütün derinlikler bu noktada çakışır

def cam_e(t, d):
    cx, cy, z = cam(t)
    return REF[0] + (cx - REF[0]) * d, REF[1] + (cy - REF[1]) * d, z ** d

def wpt(t, d, sx, sy):
    ex, ey, ez = cam_e(t, d)
    return ((sx - 540.0) / ez + ex, (sy - 960.0) / ez + ey)

def at_end(img, d, sx, sy, sc=1.0, **kw):
    """görüntüyü son kadrajda (sx, sy) ekran noktasına sc ölçekle koyar"""
    return Node(img, pos=kw.pop('pos', wpt(T1, d, sx, sy)), scale=sc / cam(T1)[2] ** d, depth=d, **kw)

# ------------------------------------------------------------------ rüzgâr: A'nın dalgalarının devamı (aynı zaman ekseni)
GUST_V = 430.0
def gust(t, x):
    g = 0.0
    for k in range(-4, 6):
        xf = -1300.0 + GUST_V * (t - k * 3.0 - 0.7)
        g += math.exp(-((x - xf) / 230.0) ** 2)
    return g

def sway(amp, per, ph=0.0, base=0.0):
    return lambda t: base + amp * math.sin(2 * math.pi * t / per + ph)

def wind(amp, per, ph, x, base=0.0, g=0.8):
    return lambda t: base + amp * (0.55 * math.sin(2 * math.pi * t / per + ph) + g * gust(t, x) - g * 0.25)

# ------------------------------------------------------------------ K kat çözünürlüklü çizim
def kf(f, k=K):
    return lambda d, s: f(d, s * k)

class KS(Sheet):
    """birim koordinatla çizilen, K kat çözünürlüklü tuval"""
    def __init__(self, w, h):
        super().__init__(int(math.ceil(w * K)), int(math.ceil(h * K)))
    def shape(self, fn, base, bbox=None, tk=None, **kw):
        if tk is not None: kw['tk'] = {**tk, **({'r': tk['r'] * K} if 'r' in tk else {})}
        if bbox is not None: bbox = tuple(v * K for v in bbox)
        return super().shape(kf(fn), base, bbox=bbox, **kw)

def kmask(pts_or_fn, w, h):
    fn = pts_or_fn if callable(pts_or_fn) else poly(pts_or_fn)
    return mask_from(kf(fn), int(h * K), int(w * K))

# ============================ çizim yardımcıları (A ile aynı) ============================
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

def _shift(A, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(A, M, (A.shape[1], A.shape[0]))

HAZE = mix('teal', 'sky', 0.5)
HAZE2 = mix('emerald', 'sky', 0.35)
SUNLEAF = mix('emerald', 'gold', 0.45)
DAWN = mix('peach', 'cream', 0.35)
OLIVE = mix('mustard', 'leaf2', 0.45)

# ============================ GÖK ve UZAK ARAZİ (A'nın çizicileri) ============================
SKY_BOX = (-260, -120, 1320, 1240)
FAR_BOX = (-520, 520, 1700, 560)
MID_BOX = (-640, 620, 1900, 520)
MEAD_BOX = (-900, 700, 2300, 420)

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

# ============================ MEYVE, YAPRAK, KUŞ (A'nın çizicileri; KS: K kat çözünürlük) ============================
def _pomegranate(r, seed=0, crown_up=True):
    w = int(r * 2.6 + 10); h = int(r * 2.9 + 12)
    s = KS(w, h); cx, cy = w / 2, h / 2 + (2 if crown_up else -2)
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
    s = KS(w, h); cx, cy = w / 2, h - r * 1.02 - 4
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
    s = KS(w, h); cx, cy = w / 2, h - r * 1.25 - 4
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
    s = KS(w, h); cx, cy = w / 2, h / 2 + r * 0.2
    pts = path([((cx, cy - r * 1.35), (cx + r * 0.35, cy - r * 1.2), (cx + r, cy - r * 0.6), (cx + r, cy + r * 0.1)),
                ((cx + r, cy + r * 0.1), (cx + r, cy + r * 0.8), (cx + r * 0.4, cy + r), (cx, cy + r)),
                ((cx, cy + r), (cx - r * 0.4, cy + r), (cx - r, cy + r * 0.8), (cx - r, cy + r * 0.1)),
                ((cx - r, cy + r * 0.1), (cx - r, cy - r * 0.6), (cx - r * 0.35, cy - r * 1.2), (cx, cy - r * 1.35))])
    s.shape(poly(pts), 'plum', sh='deep', hi='lav', seed=seed, tk=dict(r=r * 0.55), sh_rng=(0.4, 1.0), hi_amt=0.6)
    return s.img()

def _grapes(seed=0):
    w, h = 64, 76
    s = KS(w, h)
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
    s = KS(w, h); cy = h / 2
    pts = path([((4, cy), (L * 0.3, cy - wd * 0.62), (L * 0.75, cy - wd * 0.5), (L + 4, cy)),
                ((L + 4, cy), (L * 0.75, cy + wd * 0.5), (L * 0.3, cy + wd * 0.62), (4, cy))])
    s.shape(poly(pts), c, sh=sh, hi='mustard', seed=seed, tk=dict(r=4), hi_amt=0.4)
    s.shape(poly([(6, cy - 0.6), (L, cy - 0.3), (L, cy + 0.3), (6, cy + 0.8)]), sh, tone=None)
    return s.img()

def _bread():
    w, h = 104, 58
    s = KS(w, h)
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

def _perched(part):
    """dala konmuş küçük ötücü kuş (B'deki kuş; sola bakar). part: body | head | tail"""
    if part == 'body':
        s = KS(56, 44)
        pts = path([((10, 20), (16, 8), (34, 6), (44, 14)), ((44, 14), (50, 22), (46, 34), (34, 36)), ((34, 36), (24, 38), (14, 34), (10, 20))])
        A = s.shape(poly(pts), 'indigo', sh='night', sh2='deep', hi='lav', seed=800, tk=dict(r=9), hi_amt=0.35)
        s.shape(poly(path([((10, 20), (10, 30), (18, 37), (28, 37)), ((28, 37), (22, 30), (18, 22), (14, 16))])), 'coral', sh='wood', hi='peach', seed=801, tk=dict(r=6), clip=A)
        s.shape(poly(path([((22, 16), (32, 12), (44, 16), (48, 24)), ((48, 24), (40, 28), (30, 28), (22, 16))])), 'night', tone=None, sh='deep', sh_rng=(0, 1), seed=802)
        s.shape(poly([(24, 36), (26, 36), (26, 43), (24, 43)]), 'wood2', tone=None)
        s.shape(poly([(30, 36), (32, 36), (32, 43), (30, 43)]), 'wood2', tone=None)
        return s.img()
    if part == 'head':
        s = KS(34, 30)
        s.shape(ellipse(18, 15, 10, 9.5), 'indigo', sh='night', hi='lav', seed=810, tk=dict(r=5), hi_amt=0.3)
        s.shape(poly(path([((9, 15), (10, 20), (14, 24), (20, 24)), ((20, 24), (16, 20), (12, 17), (9, 15))])), 'coral', tone=None)
        s.shape(poly([(9, 13), (1, 15.5), (9, 17)]), 'mustard', tone=None, sh='wood', sh_rng=(0, 1), seed=811)
        s.shape(ellipse(14, 12.5, 1.8, 1.8), 'deep', tone=None)
        s.shape(ellipse(13.4, 11.9, 0.6, 0.6), 'cream', tone=None)
        return s.img()
    s = KS(34, 18)
    s.shape(poly([(2, 6), (30, 2), (32, 10), (4, 12)]), 'night', tone=None, sh='deep', sh_rng=(0, 1), seed=820)
    return s.img()

def _twig():
    w, h = 150, 64
    s = KS(w, h)
    s.shape(poly(limb((3, 20), (40, 26), (90, 32), (144, 28), 9, 4)), 'wood', tone='auto', sh='wood2', hi='bread', seed=830, tk=dict(r=4))
    for i, (x, y, a) in enumerate([(60, 28, 40), (100, 32, -30), (130, 28, 20), (30, 24, -50)]):
        lf = _leaf(26, 11, 831 + i, 'emerald', 'petrol').rotate(a, resample=Image.BICUBIC, expand=True)
        over(s.a, np.asarray(lf, np.float32) / 255.0, int(x - lf.size[0] / 2), int(y - lf.size[1] / 2 + (8 if a > 0 else -6)))
    return s.img()

def _basket():
    """A'daki hasır sepetin aynısı, K kat çözünürlükte. Taban ortası (135, 213) birim."""
    w, h = 270, 230
    s = KS(w, h); hh_, ww_ = s.a.shape[:2]
    cx, rim_y, rx, ry = 135, 138, 70, 14
    base_y, brx, bry = 204, 54, 9
    s.shape(ellipse(cx, rim_y, rx - 4, ry - 3), 'wood', tone=None, sh='wood2', sh_rng=(0, 1), seed=700)
    body = []
    for a in np.linspace(0, math.pi, 40): body.append((cx + rx * math.cos(a), rim_y + ry * math.sin(a)))
    body.append((cx - brx, base_y))
    for a in np.linspace(math.pi, 0, 40): body.append((cx + brx * math.cos(a), base_y + bry * math.sin(a)))
    body.append((cx + rx, rim_y))
    km = lambda f: mask_from(kf(f), hh_, ww_)
    A = km(poly(body))
    yy, xx = np.mgrid[0:hh_, 0:ww_].astype(np.float32) / K
    v = np.clip((yy - rim_y) / (base_y - rim_y), 0, 1)
    rr = rx + (brx - rx) * v
    u = np.clip((xx - cx) / np.maximum(rr, 1), -0.999, 0.999)
    ang = np.arcsin(u)
    rowc = yy - (ry + (bry - ry) * v) * np.sqrt(1 - u * u)
    rowf = (rowc - rim_y) / 11.0
    row = np.floor(rowf)
    colf = ang / (math.pi / 15.0) + 0.5 * (row % 2)
    fu = colf - np.floor(colf); fv = rowf - row
    cell = np.sin(np.pi * fu) ** 0.6 * np.sin(np.pi * fv) ** 0.8
    light = 0.55 + 0.45 * np.sin(ang + 0.55)
    t = np.clip(light * (1 - 0.25 * v) * (0.35 + 0.65 * cell), 0, 1) * A
    bodylay = paint(A, 'sand', t, 0, 0, 701, [('bread', 0.28, 0.62), ('wood', 0.55, 0.88), ('wood2', 0.84, 1.0)], [('cream', 0.78, 1.0, 0.55)])
    over(s.a, bodylay.copy())
    for sgn in (-1, 1):
        ex = cx + sgn * (rx + 3)
        ring = np.clip(km(ellipse(ex, rim_y + 10, 10, 8)) - km(ellipse(ex, rim_y + 10, 5.5, 4)), 0, 1)
        tt = np.clip(0.4 + 0.5 * sgn, 0, 1) * np.ones_like(ring)
        over(s.a, paint(ring, 'sand', tt, 0, 0, 705 + sgn, [('wood', 0.3, 0.9)], [('cream', 0.7, 1.0, 0.4)]))
    def stamp(img, x, y, rot=0, sc=1.0):
        im = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        if sc != 1.0: im = im.resize((max(1, int(im.size[0] * sc)), max(1, int(im.size[1] * sc))), Image.LANCZOS)
        over(s.a, np.asarray(im, np.float32) / 255.0, int(x * K - im.size[0] / 2), int(y * K - im.size[1] / 2))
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
    lip = np.clip(km(ellipse(cx, rim_y + 3, rx + 1, ry + 6)) - km(ellipse(cx, rim_y, rx + 2, ry + 4)), 0, 1) * (yy > rim_y)
    over(s.a, paint(lip * A, 'wood', np.full((hh_, ww_), 0.3, np.float32), 0, 0, 769, [('wood2', 0.3, 0.9)]))
    ring = np.clip(km(ellipse(cx, rim_y, rx + 3, ry + 4.5)) - km(ellipse(cx, rim_y - 2.5, rx - 5, ry - 1.5)), 0, 1)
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
    """A'daki seccadenin aynısı, K kat çözünürlükte (yazısız; sade kenar şeridi, kemer, püsküller). o: dünya"""
    ox, oy, w, h = 512, 990, 400, 76
    FL, FR, NR, NL = SEC['FL'], SEC['FR'], SEC['NR'], SEC['NL']
    H_, W_ = int(h * K), int(w * K); kx, ky = int(ox * K), int(oy * K)
    res = np.zeros((H_, W_, 4), np.float32)
    km = lambda pts: mask_from(kf(poly(pts)), H_, W_)
    def L(p): return (p[0] - ox, p[1] - oy)
    def P(u, v):
        a = (FL[0] + (FR[0] - FL[0]) * u, FL[1]); b = (NL[0] + (NR[0] - NL[0]) * u, NL[1])
        return (a[0] + (b[0] - a[0]) * v - ox, a[1] + (b[1] - a[1]) * v - oy)
    def quad(u0, u1, v0, v1): return km([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
    side = [L(NL), L(NR), (NR[0] - ox + 1, NR[1] - oy + 4), (NL[0] - ox - 1, NL[1] - oy + 4)]
    over(res, paint(km(side), 'plum', np.full((H_, W_), 0.5, np.float32), kx, ky, 1001, [('deep', 0.3, 0.8)]))
    Af = quad(0, 1, 0, 1)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32) / K
    tl = np.clip(0.5 + 0.48 * (xx / w) - 0.12 * (yy / h), 0, 1)
    over(res, paint(Af, 'cream', tl, kx, ky, 1002, [('peach', 0.35, 0.8), ('coral', 0.8, 1.0)], [('ivory', 0.7, 1.0, 0.5)]))
    Ai = quad(0.055, 0.945, 0.16, 0.84)
    over(res, paint(Ai, 'coral', tl, kx, ky, 1003, [('rose', 0.12, 0.4), ('plum', 0.42, 0.9), ('deep', 0.94, 1.0)], [('peach', 0.7, 1.0, 0.6)]))
    Al = np.clip(quad(0.07, 0.93, 0.25, 0.75) - quad(0.077, 0.923, 0.3, 0.7), 0, 1)
    over(res, paint(Al, 'mustard', tl, kx, ky, 1004, [('wood', 0.5, 1.0)], [('cream', 0.85, 1.0, 0.4)]))
    Aa = km([P(u, v) for u, v in [(0.64, 0.36), (0.8, 0.36), (0.86, 0.42), (0.895, 0.5), (0.86, 0.58), (0.8, 0.64), (0.64, 0.64)]])
    Aai = km([P(u, v) for u, v in [(0.66, 0.42), (0.79, 0.42), (0.84, 0.46), (0.865, 0.5), (0.84, 0.54), (0.79, 0.58), (0.66, 0.58)]])
    over(res, paint(np.clip(Aa - Aai, 0, 1), 'cream', tl, kx, ky, 1005, [('peach', 0.4, 1.0)]))
    over(res, paint(Aai, 'plum', tl, kx, ky, 1006, [('deep', 0.6, 1.0)], [('coral', 0.6, 1.0, 0.5)]))
    for u, sgn in ((0.0, -1), (1.0, 1)):
        for q in range(11):
            x0, y0 = P(u, 0.06 + q * 0.088)
            pts = [(x0, y0 - 0.8), (x0 + sgn * 7, y0 - 0.5), (x0 + sgn * 7, y0 + 0.7), (x0, y0 + 0.9)]
            over(res, paint(km(pts), 'cream', np.full((H_, W_), 0.8 if sgn > 0 else 0.45, np.float32), kx, ky, 1010 + q, [('peach', 0.4, 0.9)], soft=0.3))
    img, (cx0, cy0) = crop(res)
    return img, dict(o=((kx + cx0) / K, (ky + cy0) / K))

def _sprig(seed=0, n=5):
    w, h = 124, 114          # yapraklar tuvalin içinde: kök (22, 24) birim
    H_, W_ = int(h * K), int(w * K)
    res = np.zeros((H_, W_, 4), np.float32)
    rng = np.random.default_rng(seed)
    stem = limb((22, 24), (36, 32), (50, 46), (60, 62), 4.5, 2)
    over(res, paint(mask_from(kf(poly(stem)), H_, W_), 'wood', np.full((H_, W_), 0.5, np.float32), 0, 0, seed, [('wood2', 0.3, 0.9)]))
    for i in range(n):
        u = (i + 0.6) / n
        bx, by = 22 + 38 * u, 24 + 38 * u
        ang = (35 + 70 * rng.random()) * (1 if i % 2 else -1) + 55
        lf = _leaf(24 + rng.random() * 10, 10 + rng.random() * 3, seed + 3 + i, 'emerald' if i % 2 else 'leaf2', 'petrol').rotate(-ang, resample=Image.BICUBIC, expand=True)
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        over(res, np.asarray(lf, np.float32) / 255.0, int((bx + ca * 12) * K - lf.size[0] / 2), int((by + sa * 12) * K - lf.size[1] / 2))
    return rgba_img(res)

def soft_shadow(rx, ry, dens=0.62, color='petrol', seed=60, skew=0.0):
    """yumuşak, ince taneli temas gölgesi (A ile aynı); boyutlar K kat"""
    rx, ry = rx * K, ry * K; pad = 6
    w, h = int(rx * 2 * (1 + abs(skew)) + 2 * pad), int(ry * 2 + 2 * pad)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (xx - w / 2) / (rx * (1 + abs(skew)))
    dx = dx + skew * 0.35 * (1 - np.clip(dx * dx, 0, 1))
    r2 = dx * dx + ((yy - h / 2) / ry) ** 2
    A = smooth(1.0, 0.15, r2) * dens
    A = A * (0.72 + 0.28 * (noise(h, w, seed % 4, seed) < 0.6))
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = col(color); out[..., 3] = cv2.GaussianBlur(A.astype(np.float32), (0, 0), 0.7)
    return rgba_img(out)

# ============================ AĞAÇ (A'nın tree_build'i; K kat çözünürlük, dünya girdileri) ============================
def tree_build(pre, box, masses, parts, roots, sb=400, gt_r=210, hz=0.0, shade_y=830, shade_len=150.0, k=K):
    ox, oy, w, h = [int(round(v * k)) for v in box]
    sp = lambda pts: [(x * k, y * k) for x, y in pts]
    masses = [(cx * k, cy * k, rx * k, ry * k, b, bias) for cx, cy, rx, ry, b, bias in masses]
    parts = [(sp(p), r * k) for p, r in parts]; roots = sp(roots); gt_r = gt_r * k
    res = {}
    masks = [mask(scallop(cx, cy, rx, ry, bumps=b, depth=0.055, seed=sb + i), w, h, ox, oy) for i, (cx, cy, rx, ry, b, _) in enumerate(masses)]
    union = np.max(np.stack(masks), 0)
    gt = tone_auto(union, r=gt_r, vert=0.45, amb=0.16)
    back = np.max(np.stack([mask(scallop(cx - 6 * k, cy + 15 * k, rx * 1.01, ry, bumps=b + 2, depth=0.06, seed=sb + 70 + i), w, h, ox, oy)
                            for i, (cx, cy, rx, ry, b, _) in enumerate(masses)]), 0)
    back = np.maximum(back, union)
    def hzf(a):
        if hz > 0: a[..., :3] = a[..., :3] * (1 - hz) + HAZE2 * hz
        return a
    meta = lambda cx0, cy0: dict(o=(cx0 + ox, cy0 + oy))          # K uzayında köşe
    lay = paint(back, 'leaf2', np.clip(gt * 0.7 + 0.12, 0.18, 1), ox, oy, sb + 80, [('petrol', 0.35, 0.8), ('deep', 0.95, 1.0)], [('emerald', 0.55, 0.9, 0.55)])
    img, (cx0, cy0) = crop(hzf(lay)); res[pre + '_canback'] = (img, meta(cx0, cy0))
    tr = np.zeros((h, w, 4), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :] / k; yy = np.arange(h, dtype=np.float32)[:, None] / k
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
    shadeA = tr[..., 3] * np.clip((shade_y - (yy + oy / k)) / shade_len, 0, 1)
    tr[..., :3][noise(h, w, sb + 130, ox, oy) < shadeA * 0.75] = C['wood2']
    tr[..., :3][noise(h, w, sb + 131, ox, oy) < shadeA * 0.35] = C['deep']
    img, (cx0, cy0) = crop(hzf(tr)); res[pre + '_trunk'] = (img, meta(cx0, cy0))
    prev = np.zeros((h, w), np.float32)
    for i, ((cx, cy, rx, ry, b, bias), m_) in enumerate(zip(masses, masks)):
        lt = tone_auto(m_, r=max(10 * k, rx * 0.42), vert=0.3, amb=0.12)
        t = np.clip(0.56 * gt + 0.44 * lt + bias, 0.2, 0.93)
        lay = paint(m_, 'emerald', t, ox, oy, sb + 140 + i * 3, [('leaf2', 0.22, 0.58), ('petrol', 0.55, 0.92), ('deep', 0.95, 1.0)],
                    [(SUNLEAF, 0.66, 1.0, 0.62), ('gold', 0.9, 1.0, 0.16)])
        cs = np.clip(cv2.GaussianBlur(_shift(m_, -16 * k, 24 * k), (0, 0), 7 * k) - m_, 0, 1) * prev
        g = (noise(h, w, sb + 160 + i, ox, oy) < smooth(0.04, 0.55, cs) * 0.85).astype(np.float32)
        shl = np.zeros((h, w, 4), np.float32); shl[..., :3] = C['petrol']; shl[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.45) * 0.95
        over(shl, lay); prev = np.maximum(prev, m_)
        img, (cx0, cy0) = crop(hzf(shl)); res[f'{pre}_mass{i}'] = (img, meta(cx0, cy0))
        lit = paint(m_, mix('emerald', 'gold', 0.30), np.clip(t + 0.12, 0, 1), ox, oy, sb + 190 + i * 3, [('emerald', 0.3, 0.75), ('leaf2', 0.7, 1.0)],
                    [(mix('gold', 'emerald', 0.25), 0.74, 1.0, 0.5)])
        lit = hzf(np.dstack([lit[..., :3], m_]))
        res[f'{pre}_lit{i}'] = (rgba_img(lit[cy0:cy0 + img.height, cx0:cx0 + img.width]), meta(cx0, cy0))
    return res

# --- tek ağaç (A ile AYNI tasarım; LT_* iki dosyada birebir aynı tutulur)
_GFC = {}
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
# --- bahçenin son ağacı (A'daki a2_o2): solda, tek ağacın arkasında
OR_MASSES = [(-95, -400, 150, 108, 9, -0.06), (110, -410, 138, 100, 9, 0.02), (5, -468, 165, 108, 10, 0.06),
             (-150, -300, 120, 88, 8, -0.12), (150, -308, 124, 84, 8, -0.04), (0, -342, 172, 108, 10, -0.03),
             (-82, -236, 108, 58, 8, -0.18), (96, -240, 104, 56, 8, -0.16)]
OR_FRUIT = [(1, 0.45, 0.05), (1, 0.8, 0.5), (4, 0.55, 0.15), (4, 0.1, 0.75), (4, 0.8, 0.7), (5, 0.35, 0.15), (7, -0.3, 0.75), (7, 0.45, 0.65), (0, 0.15, 0.62), (6, 0.4, 0.8)]
O2 = (-96.0, 1006.0)
def _or_parts():
    m = -1; P = lambda x, y: (m * x, y)
    parts = [(limb(P(-10, 0), P(-6, -90), P(4, -170), P(12, -250), 40, 24), 16), (limb(P(6, -200), P(40, -238), P(80, -258), P(128, -270), 16, 7), 6),
             (limb(P(0, -212), P(-40, -246), P(-80, -262), P(-120, -268), 15, 7), 6), (limb(P(10, -240), P(16, -290), P(20, -320), P(26, -352), 16, 8), 6)]
    roots = [P(-52, 4), P(-40, -3), P(-33, -14), P(-29.5, -32), P(-20, -60), P(0, -60), P(10.5, -32), P(15, -14), P(26, -3), P(46, 4), P(16, 6), P(-30, 6)]
    return parts, roots, [(m * cx, cy, rx, ry, b, bias) for cx, cy, rx, ry, b, bias in OR_MASSES]
def _orch_tree():
    parts, roots, masses = _or_parts()
    return tree_build('b2_o2', (-310, -628, 620, 640), masses, parts, roots, sb=1300, gt_r=150, hz=0.10, shade_y=-30, shade_len=190)

# ============================ ZEMİN ve YOL ============================
GR_BOX = (-130, 950, 1280, 1010)
def ground_top(x):
    k = smooth(-160.0, 60.0, x)
    return 1006.0 * (1 - k) + 964.0 * k + 4 * np.sin(np.asarray(x, np.float32) / 120.0) + 3 * np.sin(np.asarray(x, np.float32) / 47.0) * (1 - k)

def _ground():
    """A'nın zemini, K kat çözünürlükte: ağaç gölgesi, yürüme çizgisinde ışık, bantta tek tonlu sakin orta-koyu, altta koyulaşan çayır"""
    ox, oy, w, h = [int(v * K) for v in GR_BOX]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (xx + ox) / K; Y = (yy + oy) / K
    top = ground_top(X[0])[None, :]
    A = (noise(h, w, 900, ox, oy) < np.clip((Y - top) / 26.0, 0, 1) * 1.25).astype(np.float32)
    A = cv2.GaussianBlur(A, (0, 0), 0.4)
    ryy = np.where(Y > 1014, 120.0, 52.0)
    sh = np.clip(1 - (((X - 230) / np.where(X < 230, 560.0, 430.0)) ** 2 + ((Y - 1014) / ryy) ** 2), 0, 1) ** 0.4
    shb = np.clip(1 - (((X + 330) / 420.0) ** 2 + ((Y - 1012) / 70.0) ** 2), 0, 1) ** 0.6 * 0.55
    lit = np.clip(0.9 - 0.6 * np.maximum(sh, shb) + 0.06 * np.clip(X / 1300.0, -0.5, 1), 0, 1)
    band = np.clip(0.31 + 0.035 * np.sin(X / 270.0 - Y / 95.0 + 0.8 * np.sin(X / 610.0)) - 0.24 * smooth(1330.0, 1800.0, Y), 0, 1)
    k_ = smooth(1036, 1078, Y)
    lay = paint(A, 'emerald', lit * (1 - k_) + band * k_, ox, oy, 901, [('leaf2', 0.22, 0.58), ('petrol', 0.58, 0.95), ('deep', 0.9, 1.0)],
                [(SUNLEAF, 0.72, 1.0, 0.5), ('gold', 0.93, 1.0, 0.1)])
    img, (cx0, cy0) = crop(lay)
    return img, dict(o=((ox + cx0) / K, (oy + cy0) / K))

def _path():
    """A'daki toprak yolun ağaca yaklaşırken çimde biten ucu"""
    ox, oy, w, h = [int(v * K) for v in (-140, 1000, 320, 70)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (xx + ox) / K; Y = (yy + oy) / K
    cy = np.interp(X[0], [-300, -90, 40, 150], [1042, 1035, 1031.5, 1030])[None, :]
    hw = np.interp(X[0], [-300, 40, 150], [13, 10, 8])[None, :]
    d = np.abs(Y - cy) / hw
    f_ = smooth(1.15, 0.55, d) * smooth(150.0, -20.0, X)
    A = ((noise(h, w, 940, ox, oy) < f_ * 1.15) & (f_ > 0.02)).astype(np.float32)
    A = cv2.GaussianBlur(A, (0, 0), 0.4)
    shade = np.clip(1 - (((X - 230) / 560.0) ** 2), 0, 1) ** 0.4
    t = np.clip(0.82 - 0.38 * shade - 0.22 * smooth(0.2, 1.0, d) + 0.08 * (Y < cy), 0, 1)
    lay = paint(A, 'sand', t, ox, oy, 941, [('peach', 0.25, 0.6), ('wood', 0.55, 0.9), ('leaf2', 0.85, 1.0)], [('cream', 0.75, 1.0, 0.55)])
    img, (cx0, cy0) = crop(lay)
    return img, dict(o=((ox + cx0) / K, (oy + cy0) / K))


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
    """bir taç kütlesinin üstünde soldan sağa geçen ışık öbekleri (sabit tane, kayan yumuşak yoğunluk). Görüntü K uzayında."""
    def __init__(self, lit_img, xc, seed, speed=190.0, amt=0.8, lo=0.46, hi=0.76, sc=1.0):
        a = np.asarray(lit_img.convert('RGBA'))
        self.h, self.w = a.shape[:2]; self.speed = speed * K; self.amt = amt; self.lo, self.hi = lo, hi
        self.rgb = a[..., :3]; self.al = a[..., 3]
        self.hs, self.ws = self.h // 4 + 2, self.w // 4 + 2
        span = int(self.speed * (T1 - T0 + 2) / 4) + 8
        self.G = gust_field(self.hs, self.ws + span, 120 * sc * K / 4, 70 * sc * K / 4, seed)
        self.n = noise_raw(self.h, self.w, 2, seed)
        self.xc = xc; self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        fo = (T1 + 1 - t) * self.speed / 4
        off = int(fo); fr = fo - off
        g = self.G[:, off:off + self.ws] * (1 - fr) + self.G[:, off + 1:off + 1 + self.ws] * fr
        dens = smooth(self.lo, self.hi, g) * min(1.0, 0.62 + 0.4 * gust(t, self.xc)) * self.amt
        d = cv2.resize(dens.astype(np.float32), (self.ws * 4, self.hs * 4), interpolation=cv2.INTER_LINEAR)[:self.h, :self.w]
        out = np.empty((self.h, self.w, 4), np.uint8)
        out[..., :3] = self.rgb; out[..., 3] = np.where(self.n < d, self.al, 0)
        _hook_blit(self.node, out, canvas, M, a)

class FieldLight:
    """çayır/zemin üstünde rüzgârla ilerleyen ışık kuşakları. R=(x0,y0,x1,y1) dünya; k: çözünürlük; fade(Y, X)->0..1 (dünya)"""
    def __init__(self, R, fade, c1, c2, seed, speed=230.0, sx=170.0, sy=55.0, lo=0.52, hi=0.8, amt=0.62, k=1.0):
        x0, y0, x1, y1 = [int(v * k) for v in R]; self.o = (x0, y0); self.k = k
        self.w, self.h = x1 - x0, y1 - y0; self.speed = speed * k; self.lo, self.hi = lo, hi
        self.n = (noise_raw(self.h, self.w, 1, seed) * 255).astype(np.uint8)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        self.fade = (np.clip(fade(yy / k, xx / k), 0, 1) * amt * 255).astype(np.float32)
        a1 = (col(c1) * 255).astype(np.uint8); a2 = (col(c2) * 255).astype(np.uint8)
        self.rgb = np.where((noise_raw(self.h, self.w, 2, seed) < 0.55)[..., None], a1[None, None], a2[None, None]).astype(np.uint8)
        span = int(self.speed * (T1 - T0 + 2) / 4) + 8
        self.G = gust_field(self.h // 4 + 3, self.w // 4 + 4 + span, sx * k / 4, sy * k / 4, seed)
        self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        M = M @ mS(1.0 / self.k); x0, y0 = self.o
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

# ============================ ADAM: yürüyüş, duruş, kıyam (kanonik parçalar, KF çözünürlükte) ============================
KF = 2.0
FIG_NAMES = ['head', 'body', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'foot', 'foot_far', 'lid']
def fig_parts():
    names = ['b2_fig_' + n for n in FIG_NAMES]
    ok = all(os.path.exists(os.path.join(ASSET_DIR, n + '.png')) and os.path.exists(os.path.join(ASSET_DIR, n + '.json')) for n in names)
    P_ = None if ok else FIG.build_parts(k=KF)
    out = {}
    for n in FIG_NAMES:
        img, m = cached('b2_fig_' + n, (lambda n=n: (P_[n][0], dict(a=list(P_[n][1])))), meta=True)
        out[n] = (img, tuple(m['a']))
    return out

X0, V = 420.0, 72.0          # A'nın 8.0'daki gövde x'i ve hızı
XC, XE = 566.0, 600.0        # yavaşlamanın başladığı ve durduğu yer (seccade 548–876)
TC = T0 + (XC - X0) / V
ACC = V * V / (2 * (XE - XC))
TS = TC + V / ACC            # tam duruş anı (~10.97)
STEPS = [  # (ayak, x_from, x_to, gövde_b0, gövde_b1) dünya; ilk satır A'nın son adımının aynısı
    ('n', 355.0, 480.0, 390.0, 450.0),
    ('f', 420.0, 535.0, 456.0, 512.0),
    ('n', 480.0, 602.0, 518.0, 568.0),
    ('f', 535.0, 587.0, 574.0, 599.7),
]

def man_x(t):
    if t <= TC: return X0 + V * (t - T0)
    if t >= TS: return XE
    d = t - TC
    return XC + V * d - 0.5 * ACC * d * d

def man_v(t):
    return V if t <= TC else (0.0 if t >= TS else V - ACC * (t - TC))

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
            lift = math.sin(math.pi * s_) * (7.0 if b - a > 100 else 4.0)
            amp = 1.0 if b - a > 100 else 0.5
            rot = amp * (9 * math.sin(math.pi * min(1, s_ * 2)) * (s_ < 0.5) - 7 * math.sin(math.pi * max(0, s_ * 2 - 1)) * (s_ >= 0.5))
            prog = s_
            break
        x = b
    return x, lift, rot, prog

BLINKS = [8.55, 10.75, 12.32, 13.99]
_pc = {}
def pose(t):
    if t in _pc: return _pc[t]
    X = man_x(t)
    xn, _, _, pn = foot_state('n', X)
    xf, _, _, pf = foot_state('f', X)
    d = clamp((xf - xn) / 120.0, -1, 1)
    walk = clamp(man_v(t) / V)
    rest = ease((t - TC) / (TS - TC + 0.25))
    sw = pn if pn is not None else pf
    swing_x = (xn if pn is not None else xf) if sw is not None else X
    br = math.sin(2 * math.pi * t / 3.7)
    bob = (-2.4 * math.sin(math.pi * sw) * max(walk, 0.3) if sw is not None else 0.0) + 0.9 * br
    k1 = ease((t - T_KIY - 0.12) / 0.75); k2 = ease((t - T_KIY) / 0.75)       # önce uzak (sol) el, üstüne yakın (sağ) el
    sh_n = lerp(-14 * d * (1 - rest), KIY['n'][0], k1) - 0.7 * br * k1
    el_n = lerp(-12 - 8 * max(0.0, d) * (1 - rest), KIY['n'][1], k1)
    sh_f = lerp(14 * d * (1 - rest), KIY['f'][0], k2) - 0.7 * br * k2
    el_f = lerp(-10 - 6 * max(0.0, -d) * (1 - rest), KIY['f'][1], k2)
    fs_n = lerp(1.0, KIY['n'][2], k1); fs_f = lerp(1.0, KIY['f'][2], k2)
    head = (1.2 * math.sin(math.pi * sw) * walk if sw is not None else 0.0) + 0.6 * math.sin(2 * math.pi * t / 3.7 + 1.0)
    head += 5.5 * ease((t - T_KIY - 0.3) / 0.9)                                # bakış secde yerine iner
    lean = 1.3 * walk + 0.25 * k1
    # etek: salınan bacağa göre; durunca gecikmeli küçük bir salınımla yatışır, sonra rüzgârla kıpırdar
    hem = (clamp((swing_x - X + 20.0) * 0.07, -5.5, 4.5) + 0.8 * math.sin(2 * math.pi * t / 0.83 + 0.6)) * max(walk, 0.0)
    if t > TS - 0.25: hem += 3.2 * math.sin(2 * math.pi * (t - TS + 0.25) / 0.95) * math.exp(-(t - TS + 0.25) / 0.55)
    hem += (1.0 - walk) * (1.6 * gust(t, X) + 0.7 * math.sin(2 * math.pi * t / 2.6))
    p = dict(sh_n=sh_n, el_n=el_n, sh_f=sh_f, el_f=el_f, fs_n=fs_n, fs_f=fs_f, head=head, lean=lean, bob=bob, hem=hem / S, breath=1 + 0.004 * br)
    if len(_pc) > 4000: _pc.clear()
    _pc[t] = p
    return p

KIY = dict(n=(13.0, -88.0, 0.60), f=(15.0, -93.0, 0.56))       # kıyam: (omuz, dirsek, ön kol kısaltması)

def man_node(depth=1.0):
    """A'daki figür kurgusu + ön kol kısaltması (el basıklaşmaz) ve seccade üstünde basan ayak"""
    P_ = fig_parts(); k = KF
    root = Node(None, pos=lambda t: (man_x(t), G), scale=S / k, depth=depth, name='man')
    def g(key, dv=0.0): return lambda t: pose(t).get(key, dv)
    bimg, banc = P_['body']
    def bpos(t): return (0.0, (-332 + pose(t).get('bob', 0)) * k)
    def arm(nm, q):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]; h_img, h_anc = P_['hand_' + nm]
        hand = Node(h_img, anchor=h_anc, pos=(FIG.WRIST[0] * k, FIG.WRIST[1] * k), sy=lambda t: 1.0 / pose(t)['fs_' + q], name='hand_' + nm)
        fa = Node(None, anchor=f_anc, pos=(FIG.ELBOW[0] * k, FIG.ELBOW[1] * k), rot=g('el_' + q), sy=g('fs_' + q, 1.0), children=[hand, Node(f_img)])
        return Node(u_img, anchor=u_anc, pos=(FIG.SHOULDER[0] * k, FIG.SHOULDER[1] * k), rot=g('sh_' + q), children=[fa])
    himg, hanc = P_['head']; limg, lanc = P_['lid']
    lid = Node(limg, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head', children=[lid])
    robe = Node(bimg, anchor=banc, pos=banc, shear=lambda t: pose(t)['hem'] / 322.0, sy=g('breath', 1.0))
    body = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[robe, head])
    bfar = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('far', 'f')])
    bnear = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('near', 'n')])
    fimg, fanc = P_['foot']; ffimg, ffanc = P_['foot_far']
    def fpos(ft):
        def p(t):
            X = man_x(t); x, lift, _, _ = foot_state(ft, X)
            return ((x - X) / S * k, (-10 - (lift + 1.5 * smooth(545, 562, x)) / S) * k)
        return p
    def frot(ft): return lambda t: foot_state(ft, man_x(t))[2]
    root.children = [Node(ffimg, anchor=ffanc, pos=fpos('f'), rot=frot('f')), bfar, body, Node(fimg, anchor=fanc, pos=fpos('n'), rot=frot('n')), bnear]
    return root

class RugShadow:
    """seccadenin üstündeki temas gölgesi: yalnız seccade maskesi içinde, kumaşın kendi koyu tonunda, seyrek ve yumuşak (leke değil)"""
    def __init__(self, rug, o):
        a = np.asarray(rug.convert('RGBA'), np.float32)
        self.al = a[..., 3] / 255.0; self.rgb = (a[..., :3] * (1 - 0.5) + col('plum') * 255 * 0.5).astype(np.uint8); self.o = o
        h, w = self.al.shape
        self.Y, self.X = np.mgrid[0:h, 0:w].astype(np.float32) / K; self.X += o[0]; self.Y += o[1]
        self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        X = man_x(t); d = 0.0
        for ft in 'nf':
            x, lift, _, _ = foot_state(ft, X)
            r2 = ((self.X - x - 2) / 44.0) ** 2 + ((self.Y - G - 1) / 7.5) ** 2
            d = np.maximum(d, smooth(1.0, 0.1, r2) * 0.5 * (1 - lift / 14.0))
        r2 = ((self.X - X + 22) / 88.0) ** 2 + ((self.Y - G) / 9.0) ** 2
        d = np.maximum(d, smooth(1.0, 0.0, r2) * 0.30)
        if d.max() < 0.02: return
        out = np.dstack([self.rgb, (self.al * d * 255).astype(np.uint8)])
        _hook_blit(self.node, out, canvas, M @ mT(*self.o) @ mS(1 / K), a)

# ============================ KURGU ============================
def ka(img): return (img.width / 2, img.height / 2)

def tree_nodes(pre, masses, builder, sb, base, pivot, depth, amp=1.0, fruits=(), sprigs=(), lit_amt=0.5, wob=0.14, extra=()):
    """gövde kökünden hafif, her taç kütlesi kendi dalının ucunda salınır; meyveler kütleye bağlı. İç uzay K katıdır.
    base: yerel çizim kökünün dünya yeri; fruits=[(kütle, x, y, img, anchor, sc)], sprigs=[(kütle ya da -1, x, y, açı, img)]"""
    n = len(masses)
    TA = asset_group([pre + '_canback', pre + '_trunk'] + [f'{pre}_mass{i}' for i in range(n)] + [f'{pre}_lit{i}' for i in range(n)], builder)
    bx, by = base; px, py = pivot
    root = Node(None, anchor=(px * K, py * K), pos=(bx + px, by + py), scale=1.0 / K,
                rot=lambda t: wob * (math.sin(2 * math.pi * t / 4.6 + sb) + 1.1 * gust(t, bx + px) - 0.3), depth=depth)
    back, trunk = TA[pre + '_canback'], TA[pre + '_trunk']
    root.children += [Node(back[0], pos=tuple(back[1]['o'])), Node(trunk[0], pos=tuple(trunk[1]['o']))]
    def spr(sx_, sy_, a0, im_, ox_, oy_, q):
        return Node(im_, anchor=(22 * K, 24 * K), pos=(sx_ * K - ox_, sy_ * K - oy_), rot=sway(4.5, 1.7 + (q % 4) * 0.33, sx_, base=a0))
    root.children += [spr(x, y, a, im, 0, 0, 1) for mi, x, y, a, im in sprigs if mi < 0]
    for i, (cx, cy, rx, ry, b, _) in enumerate(masses):
        img, m = TA[f'{pre}_mass{i}']; lit, _m = TA[f'{pre}_lit{i}']
        ox_, oy_ = m['o']
        a_ = amp * (1.05 + 0.5 * ((i * 7) % 5) / 4)
        kids = [Node(None, hook=LitWave(lit, bx + cx, sb + 900 + i, amt=lit_amt, sc=clamp(rx / 200.0, 0.55, 1.0)))]
        for mi, sx_, sy_, a0, im_ in sprigs:
            if mi == i: kids.append(spr(sx_, sy_, a0, im_, ox_, oy_, len(kids)))
        for j, (mi, fx, fy, im_, an_, sc_) in enumerate(fruits):
            if mi == i:
                kids.append(Node(im_, anchor=an_, pos=(fx * K - ox_, fy * K - oy_), scale=sc_, rot=wind(3.4, 2.1 + (j % 5) * 0.27, j * 1.7, bx + fx, g=1.5)))
        root.children.append(Node(img, anchor=(cx * K - ox_, (cy + ry * 0.6) * K - oy_), pos=(cx * K, (cy + ry * 0.6) * K),
                                  rot=wind(a_, 2.7 + (i % 5) * 0.41, i * 1.3, bx + cx, g=0.95), children=kids))
    root.children += list(extra)
    return root

FALL = [  # (LT_FRUIT dizini, kopma anı, sepetteki yeri (dünya; elma gövde merkezi), dönüş yönü)
    (0, TF1, (BAS[0] - 26, BAS[1] - 112), -1), (1, TF2, (BAS[0] + 3, BAS[1] - 101), 1)]

def settle(t):
    """elma sepete değince sepetin yaylanıp oturması (dikey ezilme oranı)"""
    s = 0.0
    for _, ta, _, _ in FALL:
        v = t - ta - 0.1 - TFALL
        if v > 0: s += 0.028 * math.exp(-v / 0.16) * math.cos(2 * math.pi * v / 0.26 - 0.9) * clamp(v / 0.04)
    return s

def faller(j, ta, land, dr, img):
    """sapından sallanır, kopar, düşer, meyvelerin üstünde küçük bir sekmeyle oturur; sonra sepetle birlikte kalır"""
    R = 13.0; fx, fy = LT_FRUIT[j]; top = (fx, fy - 26)
    an = (img.width / 2, img.height - (R * 1.02 + 4) * K); dcs = an[1] / K - 3
    td = ta + 0.1
    def base(t): return 3.0 * math.sin(2 * math.pi * t / (2.2 + j * 0.23) + j) + 2.2 * gust(t, fx)
    def rot(t):
        if t < ta: return base(t)
        if t < td: return base(t) + 11 * math.sin((t - ta) / 0.1 * math.pi / 2)
        u = clamp((t - td) / TFALL); r0 = base(td) + 11
        if u < 1: return lerp(r0, dr * 34.0, u)
        return dr * (34.0 - 16.0 * ease((t - td - TFALL) / 0.35))
    def hang(t):
        r = math.radians(rot(t)); return top[0] - dcs * math.sin(r), top[1] + dcs * math.cos(r)
    def pos(t):
        if t < td: return hang(t)
        x0, y0 = hang(td - 1e-6); u = clamp((t - td) / TFALL)
        x = lerp(x0, land[0], u); y = lerp(y0, land[1], u ** 1.9)
        if u >= 1:
            v = clamp((t - td - TFALL) / 0.32)
            y = land[1] - 11 * math.sin(math.pi * v) * (1 - v) + (BAS[1] - land[1]) * settle(t)
        return x, y
    def sy(t):
        v = t - td - TFALL
        return 1 - 0.14 * math.sin(math.pi * v / 0.14) if 0 <= v < 0.14 else 1.0
    return Node(img, anchor=an, pos=pos, rot=rot, sy=lambda t: sy(t) / K, sx=lambda t: (2 - sy(t)) / K, depth=1.0)

def leaf_nodes():
    lf = [cached('b2_leaf0', lambda: _leaf(26, 11, 690, mix('emerald', 'gold', 0.4), 'leaf2')), cached('b2_leaf1', lambda: _leaf(24, 10, 691, 'mustard', 'coral'))]
    fall, rest = [], []
    # A'nın rüzgârıyla inmiş yapraklar (8.0'da yerdeki yerleri)
    for x, y, r, q in [(210, 1022, 8, 1), (330, 1010, 8, 0), (366, 1040, 8, 1), (62, 1003, -12, 0)]:
        rest.append(Node(lf[q], anchor=ka(lf[q]), pos=(x, y), rot=r, scale=1 / K, depth=1.0))
    # süzülen yapraklar: tacın ARKASINDAN çıkar (çizim sırası), sağa süzülür, çimene iner (seccadeye değil)
    for q, (x0, y0, x1, y1, ta, dur) in enumerate([(300, 600, 470, 1003, 7.1, 3.3), (560, 560, 930, 1008, 8.4, 3.6), (60, 580, 130, 1012, 9.7, 3.2),
                                                   (700, 540, 1010, 1004, 10.6, 3.7), (420, 590, 500, 1001, 11.5, 3.4), (760, 500, 1070, 1012, 12.0, 3.6), (240, 590, 60, 1018, 12.9, 3.2)]):
        def u_(t, ta=ta, dur=dur): return clamp((t - ta) / dur)
        def lp(t, x0=x0, y0=y0, x1=x1, y1=y1, u_=u_, q=q):
            u = u_(t); e = 1 - (1 - u) ** 1.5
            return (lerp(x0, x1, e) + 22 * math.sin(2 * math.pi * u * 1.7 + q) * (1 - u * u), lerp(y0, y1, u ** 1.15))
        def lr(t, u_=u_, q=q): u = u_(t); return 42 * math.sin(2 * math.pi * u * 1.7 + 0.5 + q) * (1 - u) + 8 * u
        def lsy(t, u_=u_, q=q): u = u_(t); return (1.0 - (1 - u) * 0.45 * (0.5 + 0.5 * math.sin(2 * math.pi * u * 3.1 + q))) / K
        im = lf[q % 2]
        fall.append(Node(im, anchor=ka(im), pos=lp, rot=lr, sx=1 / K, sy=lsy, alpha=(lambda t, ta=ta: clamp((t - ta) / 0.3)), depth=1.0, visible=(lambda t, ta=ta: t >= ta)))
    return fall, rest

def bird_node():
    """uzun dalda konmuş kuş (sola, bahçeye bakar): baş hareketleri, kuyruk, arada kanat-gövde silkinmesi. İç uzay K katı (ağaç kökünün çocuğu)."""
    bb, bh, bt = (cached('b2_bird_' + q, lambda q=q: _perched(q)) for q in ('body', 'head', 'tail'))
    keys = [(7.0, -4), (8.7, 8), (9.9, -6), (11.0, 4), (12.3, -9), (13.5, 3), (15.0, 0)]
    def hrot(t):
        for (ta, a), (tb, b) in zip(keys, keys[1:]):
            if ta <= t < tb: return lerp(a, b, ease((t - tb + 0.18) / 0.18))
        return 0
    bx, by = 868, 569
    return Node(None, anchor=(28 * K, 43 * K), pos=lambda t: (bx * K, (by - 0.9 * abs(math.sin(2 * math.pi * t / 1.9))) * K), rot=lambda t: 2.0 * math.sin(2 * math.pi * t / 2.9), children=[
        Node(bt, anchor=(2 * K, 7 * K), pos=(44 * K, 24 * K), rot=lambda t: -12 + 12 * max(0, math.sin(2 * math.pi * (t - 8.3) / 2.7)) ** 8),
        Node(bb), Node(bh, anchor=(20 * K, 24 * K), pos=(16 * K, 14 * K), rot=hrot)])

def lone_tree():
    ap = [cached(f'b2_apple{j}', lambda j=j: _apple(12.5 + j, 650 + j)) for j in range(2)]
    own = [8, 9, 8, 5, 5, 7, 6, 4, 5, 3, 2, 9, 0, 6]
    fr = [(mi, fx, fy - 26, ap[j % 2], (ap[j % 2].width / 2, 3 * K), 1.0) for j, ((fx, fy), mi) in enumerate(zip(LT_FRUIT, own)) if j > 1]
    spg = [cached(f'b2_sprig{q}', lambda q=q: _sprig(620 + q * 11)) for q in range(4)]
    sp = [(mi, x, y, a, spg[q % 4]) for q, (mi, x, y, a) in enumerate(LT_SPRIGS)]
    return tree_nodes('b2_lt', LT_MASSES, lambda: tree_build('b2_lt', LT_BOX, LT_MASSES, LT_PARTS, LT_ROOTS, sb=400), 400, (0, 0), (178, 1010), 1.0,
                      fruits=fr, sprigs=sp, lit_amt=0.82, extra=[bird_node()])

def orchard():
    pom = [cached(f'b2_pom{j}', lambda j=j: _pomegranate(14.5 + j, 640 + j, crown_up=False)) for j in range(2)]
    _, _, masses = _or_parts(); fr = []
    for j, (mi, u, v) in enumerate(OR_FRUIT):
        cx, cy, rx, ry, *_ = masses[mi]
        fr.append((mi, cx + u * rx * 0.85, cy + v * ry * 0.85 - 10, pom[j % 2], (pom[j % 2].width / 2, 6 * K), 1.0))
    return tree_nodes('b2_o2', masses, _orch_tree, 1300, O2, (0, 0), 0.90, amp=1.15, fruits=fr, lit_amt=0.6, wob=0.2)

SKY_D, CLOUD_D, FAR_D, MID_D, MEAD_D = 0.10, 0.16, 0.28, 0.42, 0.62

def build():
    L = []
    # --- gök, bulutlar, uzak araziler: son kadrajın ekran yerleriyle kurulur
    L.append(at_end(cached('b2_sky', _sky), SKY_D, -150, -70))
    for i, (sx, sy, w, h, sp, sc) in enumerate([(905, 640, 250, 96, 9.0, 0.9), (1010, 210, 380, 146, 10.0, 1.0), (60, 60, 330, 128, 8.0, 0.9), (1180, 430, 260, 100, 10.0, 1.0)]):
        c = cached(f'b2_cloudb{i}', lambda w=w, h=h, i=i: _cloud(w, h, 330 + i))
        wx, wy = wpt(T1, CLOUD_D, sx, sy)
        L.append(at_end(c, CLOUD_D, 0, 0, sc, anchor=(w / 2, h * 0.8), pos=(lambda t, x=wx, y=wy, sp=sp: (x + sp * (t - T1), y))))
    L.append(at_end(cached('b2_far', _far), FAR_D, -520, 600))
    def mk_mid():
        im, top = _mid(); return im, dict(top=[[float(a), float(b)] for a, b in top])
    mimg, mm = cached('b2_mid', mk_mid, meta=True)
    tp = np.array(mm['top']); MX, MY = -620, 668
    L.append(at_end(mimg, MID_D, MX, MY))
    for i, (sx, sc) in enumerate([(-60, 1.0), (30, 0.8), (430, 0.9), (690, 1.15), (770, 0.85), (930, 1.25), (1015, 0.95), (1130, 1.1)]):
        dt = cached(f'b2_dtree{i % 3}', lambda i=i: _dtree(360 + i, 105, 144))
        sy = MY + float(np.interp(sx - MX, tp[:, 0], tp[:, 1])) + 10
        L.append(at_end(dt, MID_D, sx, sy, sc / 1.5, anchor=(dt.width / 2, dt.height), rot=wind(1.4, 3.1 + i * 0.3, i, sx, g=1.2)))
    MD = (-640, 752)
    L.append(at_end(cached('b2_meadow', _meadow), MEAD_D, *MD))
    fl = FieldLight((0, 45, 2300, 330), lambda Y, X: smooth(60, 105, Y), mix('emerald', 'gold', 0.66), mix('emerald', 'gold', 0.5), 57, speed=170, sx=190, sy=26, amt=0.54)
    L.append(at_end(None, MEAD_D, *MD, hook=fl))
    hg = cached('b2_hedge', _hedge)
    L.append(at_end(hg, MEAD_D, -560, 846, 1.12, anchor=(0, 92)))
    # --- bahçenin son ağacı (A'dan), arkada solda
    osh = cached('b2_osh', lambda: soft_shadow(190, 20, dens=0.6, seed=64, skew=0.25))
    L.append(Node(osh, anchor=ka(osh), pos=(O2[0] - 40, O2[1] + 2), scale=1 / K, depth=0.90))
    L.append(orchard())
    # --- zemin, yol, zemin otları
    gimg, gm = cached('b2_ground', _ground, meta=True)
    L.append(Node(gimg, pos=tuple(gm['o']), scale=1 / K, depth=1.0))
    L.append(Node(None, depth=1.0, hook=FieldLight((GR_BOX[0], 1240, GR_BOX[0] + GR_BOX[2], 1950), lambda Y, X: 0.3 * smooth(1262, 1350, Y) + 0.7 * smooth(1330, 1430, Y),
                                                   mix('emerald', 'gold', 0.34), mix('leaf2', 'emerald', 0.8), 41, speed=170, sx=130, sy=44, amt=0.6, k=K)))
    pimg, pm = cached('b2_path', _path, meta=True)
    L.append(Node(pimg, pos=tuple(pm['o']), scale=1 / K, depth=1.0))
    for i, (gx, gy, s_) in enumerate([(-52, 1004, 0.9), (20, 1000, 1.0), (92, 1002, 0.9), (330, 1004, 0.9), (398, 1000, 0.75), (520, 1002, 1.0), (930, 1012, 1.1), (1010, 1006, 0.9), (690, 996, 0.7), (760, 996, 0.8), (1070, 1016, 1.0)]):
        g = cached(f'b2_gtuft{i % 3}', lambda i=i: _blades(int(70 * K), int(58 * K), n=8, seed=380 + i, base='emerald', sh='petrol', hi=SUNLEAF))
        L.append(Node(g, anchor=(g.width / 2, g.height), pos=(gx, gy + 3), scale=s_ / K, rot=wind(3.6, 2.3 + (i % 4) * 0.35, i * 1.9, gx, g=1.8), depth=1.0))
    fall, rest = leaf_nodes()
    L += rest + fall
    L.append(lone_tree())
    # --- adamın çimendeki temas gölgesi (seccadenin ALTINDA kalır), seccade, kumaş üstündeki yumuşak gölge
    ms = cached('b2_mansh', lambda: soft_shadow(84, 8, dens=0.6, seed=63, skew=0.3))
    L.append(Node(ms, anchor=ka(ms), pos=lambda t: (man_x(t) - 14, G + 2), scale=1 / K, depth=1.0))
    simg, sm = cached('b2_seccade', _seccade, meta=True)
    ss = cached('b2_secsh', lambda: soft_shadow(176, 8, dens=0.5, seed=61))
    L.append(Node(ss, anchor=ka(ss), pos=(708, 1050), scale=1 / K, depth=1.0))
    L.append(Node(simg, pos=tuple(sm['o']), scale=1 / K, depth=1.0))
    L.append(Node(None, depth=1.0, hook=RugShadow(simg, tuple(sm['o']))))
    L.append(man_node(1.0))
    # --- dolu sepet; düşen iki elma (adamın önünde: A ile aynı sıra)
    bs = cached('b2_bassh', lambda: soft_shadow(88, 10, dens=0.62, seed=62, skew=0.2))
    L.append(Node(bs, anchor=ka(bs), pos=(BAS[0] - 10, BAS[1] + 1), scale=1 / K, depth=1.0))
    L.append(Node(cached('b2_basket', _basket), anchor=(135 * K, 213 * K), pos=BAS, sx=lambda t: (1 + 0.5 * settle(t)) / K, sy=lambda t: (1 - settle(t)) / K, depth=1.0))
    fa = [cached(f'b2_fapple{j}', lambda j=j: _apple(13.0, 650 + j)) for j in range(2)]
    for q, (j, ta, land, dr) in enumerate(FALL): L.append(faller(j, ta, land, dr, fa[q]))
    # --- polen (bandın üstünde, seyrek)
    mote = cached('b2_mote', _mote); rng = np.random.default_rng(31)
    for q in range(16):
        mx, my = -60 + rng.random() * 1050, 640 + rng.random() * 340
        p1, p2, ph, vx = 2.8 + rng.random() * 1.8, 3.4 + rng.random() * 1.6, rng.random() * 6.28, 12 + rng.random() * 12
        L.append(Node(mote, anchor=(6, 6), pos=(lambda t, mx=mx, my=my, p1=p1, ph=ph, vx=vx: (mx + vx * (t - T0) + 8 * math.sin(2 * math.pi * t / p1 + ph), my - 3 * (t - T0) + 6 * math.sin(2 * math.pi * t / (p1 * 1.4) + ph * 2))),
                      scale=0.5 + 0.35 * rng.random(), alpha=(lambda t, p2=p2, ph=ph: 0.2 + 0.3 * (0.5 + 0.5 * math.sin(2 * math.pi * t / p2 + ph))), depth=1.02))
    L += foreground()
    return Shot(T0, T1, Camera(cam, ref=REF), L)

# ---------------- ön plan: A'nın çiçekli çayırı, daha yakından. Yer düzlemi: son kadrajdaki ekran taban çizgisi -> derinlik
def fg_d(sy1): return 1.0 + 0.62 * clamp((sy1 - 1380) / 640.0)

def foreground():
    rng = np.random.default_rng(83)
    items = []; Q = 1.6; z1 = cam(T1)[2]
    TIP = mix('emerald', 'gold', 0.4)
    def place(sx, sy):
        d = fg_d(sy); wx, wy = wpt(T1, d, sx, sy); return wx, wy, d
    def rot(amp, per, wx, i, lean=1.0): return lambda t: lean + amp * (0.5 * math.sin(2 * math.pi * t / per + wx / 260.0 + i) + 1.25 * gust(t, wx) - 0.3)
    tf = [cached(f'b2_fgt{i}', lambda i=i: _fg_tuft(300 + i, int(190 * Q), int(200 * Q), base=[mix('emerald', 'leaf2', 0.65), mix('emerald', 'leaf2', 0.25), 'leaf2'][i % 3], n=[7, 5, 9, 6, 4, 8][i], rim=OLIVE, rim2='gold',
                                                    tip=TIP if i % 2 else None, shade=0.05)) for i in range(6)]
    rows = [(1392, 13, 0.24), (1436, 13, 0.33), (1492, 13, 0.45), (1560, 12, 0.6), (1645, 11, 0.76), (1745, 10, 0.95), (1860, 10, 1.15), (1985, 10, 1.4)]
    q = 0
    for r, (sy, n, sc) in enumerate(rows):
        for i in range(n):
            u = (i + 0.5 + 0.22 * math.sin(i * 2.4 + r) + 0.8 * (rng.random() - 0.5)) / n
            wx, wy, d = place(-420 + 1900 * u, sy + (rng.random() - 0.5) * 46)
            im = tf[(q * 5 + r) % 6]; q += 1
            items.append((d, Node(im, anchor=(im.width / 2, im.height), pos=(wx, wy), scale=sc * (0.75 + 0.5 * rng.random()) / z1 ** d / Q, rot=rot(3.4, 2.3 + (i % 4) * 0.35, wx, i), depth=d)))
    kinds = [('daisy', 22, 112, 3), ('poppy', 22, 120, 2), ('butter', 17, 98, 3), ('daisy', 25, 132, 2), ('poppy', 20, 104, 3), ('butter', 18, 112, 2)]
    fl = [cached(f'b2_fflb{i}', lambda i=i, k=k: _fg_flower(k[0], k[1] * Q, k[2] * Q, 500 + 60 * i, n=k[3], shade=0.03)) for i, k in enumerate(kinds)]
    for i, (sx, sy, sc, kd) in enumerate(FLOWERS):
        wx, wy, d = place(sx, sy); im = fl[kd]
        items.append((d + 0.004, Node(im, anchor=(im.width / 2, im.height), pos=(wx, wy), scale=sc / z1 ** d / Q, rot=rot(4.4, 2.0 + (i % 3) * 0.35, wx, i * 1.3, lean=0.3), depth=d)))
    bu = [cached(f'b2_fbush{i}', lambda i=i: _fg_bush(int(330 * 1.4), int(210 * 1.4), 820 + i * 9, blossom=[('rose', 'coral'), ('cream', 'sand')][i])) for i in range(2)]
    for i, (sx, sy, sc, b) in enumerate(BUSHES):
        wx, wy, d = place(sx, sy)
        items.append((d + 0.002, Node(bu[b], anchor=(bu[b].width / 2, bu[b].height - 3), pos=(wx, wy), scale=sc / z1 ** d / 1.4, rot=rot(0.9, 3.1, wx, i, lean=0.0), depth=d)))
    st = [cached(f'b2_stone{i}', lambda i=i: _stone(74 + 16 * i, 34 + 5 * i, 860 + i)) for i in range(2)]
    for i, (sx, sy, sc, b) in enumerate(STONES):
        wx, wy, d = place(sx, sy)
        items.append((d - 0.003, Node(st[b], anchor=(st[b].width / 2, st[b].height * 0.8), pos=(wx, wy), scale=sc / z1 ** d / K, depth=d)))
    items.sort(key=lambda p: p[0])
    out = [n for _, n in items]
    wing = cached('b2_bwing', _bfly_wing); bb = cached('b2_bbody', _bfly_body); ww, wh = wing.size
    for q, (sx, sy, per) in enumerate([(330, 1600, 7.4), (700, 1690, 8.3)]):
        wx, wy, d = place(sx, sy)
        def bpos(t, wx=wx, wy=wy, per=per, q=q):
            a = 2 * math.pi * t / per + q * 2.0
            return (wx + 26 * (t - T1) + 120 * math.sin(a) + 22 * math.sin(3.1 * a), wy - 60 - 36 * math.sin(2 * a + 0.5) - 13 * math.sin(5.3 * a))
        flap = lambda t, q=q: 0.2 + 0.8 * abs(math.cos(math.pi * t / 0.34 + q))
        out.append(Node(None, pos=bpos, rot=lambda t, per=per, q=q: 12 * math.cos(2 * math.pi * t / per + q * 2.0), scale=0.95 / z1 ** d, depth=d, children=[
            Node(wing, anchor=(ww, wh / 2), sx=flap), Node(wing, anchor=(ww, wh / 2), sx=(lambda t, f=flap: -f(t))), Node(bb, anchor=(bb.width / 2, bb.height / 2))]))
    return out

def _stone(rx, ry, seed):
    """yassı kır taşı: üst yüz ışıkta (krem/lavanta), alt yüz çivit; tabanı ota taneli karışır"""
    w, h = int(rx * 2 + 20), int(ry * 2 + 16)
    s = KS(w, h); cx, cy = w / 2, h / 2
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, 80, endpoint=False); p = rng.random(2) * 6.28
    r = 1 + 0.05 * np.sin(2 * a + p[0]) + 0.05 * np.sin(3 * a + p[1])
    pts = [(cx + rx * r[i] * math.cos(a[i]) * 0.95, cy + ry * r[i] * (math.sin(a[i]) if math.sin(a[i]) < 0 else 0.75 * math.sin(a[i]))) for i in range(80)]
    s.shape(poly(pts), mix('lav', 'petrol', 0.3), sh='indigo', sh2='petrol', hi='cream', seed=seed, tk=dict(r=ry * 0.6, vert=0.4), sh_rng=(0.3, 0.8), sh2_rng=(0.68, 1.0), hi_amt=0.4)
    H_, W_ = s.a.shape[:2]
    yy = np.arange(H_, dtype=np.float32)[:, None] / K
    s.a[..., 3] *= np.where(noise_raw(H_, W_, 1, seed) < smooth(cy + ry * 0.78, cy + ry * 0.5, yy), 1.0, 0.0)
    return s.img()

# düzensiz kümeler (son kadrajın ekran yeri): (x, y taban, ölçek, tür 0/3 papatya 1/4 gelincik 2/5 düğün çiçeği)
FLOWERS = [(150, 1520, 0.62, 0), (205, 1560, 0.72, 3), (90, 1585, 0.7, 5), (820, 1500, 0.6, 1), (880, 1545, 0.72, 4), (770, 1575, 0.7, 0), (430, 1640, 0.8, 2),
           (300, 1740, 1.05, 0), (225, 1795, 1.1, 1), (640, 1770, 1.05, 3), (720, 1820, 1.15, 5), (930, 1760, 1.1, 0), (1010, 1690, 0.95, 2), (80, 1880, 1.35, 3), (520, 1900, 1.35, 4),
           (960, 1930, 1.45, 3), (1130, 1840, 1.2, 1), (-60, 1700, 0.95, 4), (1190, 1600, 0.8, 3), (-170, 1800, 1.1, 0), (1290, 1750, 1.05, 0)]
BUSHES = [(20, 1670, 0.95, 0), (985, 1640, 0.8, 1), (-260, 1780, 1.2, 1), (1290, 1850, 1.2, 0)]
STONES = [(560, 1700, 0.85, 0), (400, 1590, 0.55, 1), (870, 1850, 1.1, 1)]
