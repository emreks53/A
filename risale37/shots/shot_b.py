# PLAN B (8.0–14.4): "Evet, biz ücretimizi almışız. Ona göre hizmetle ve ubudiyetle muvazzafız."
# Fikir: A'daki tek ağacın altı, daha yakın. Ağacın dibinde hasır sepet: meyve ve somun = PEŞİN alınmış ücret.
# Adam sakin adımlarla seccadeye yürür; ağaçtan iki meyve sepete düşer ("ücretimizi almışız"); adam seccadeye basıp
# durur ve kıyamda kollarını bağlar ("hizmetle ve ubudiyetle görevliyiz"). Kamera baştan sona yavaş iter, hafifçe sağa kayar.
# Edep: ışık/hale yok; adamın başının arkası koyu yaprak gölgesi; seccade saygılı, yazısız; ekmek yerde değil sepette.
import math, os, numpy as np, cv2
from PIL import Image
from lib import *
from engine import Node, Camera, Shot
from scenery import *
from figure import figure

T0, T1 = 8.0, 14.4
REF = (540, 960)
EVENTS = [
    (8.0, 'cut', 'yakın plan: ağacın altı; dipte meyve ve somunlu hasır sepet, adam seccadeye doğru yürüyor'),
    (9.0, 'group', 'ağaçtan iki meyve sepete düşer (9.0, 9.4)'),
    (10.1, 'main', 'adam seccadeye basar, yumuşakça durur (yürüyüş -> duruş)'),
    (11.3, 'main', 'adam kıyamda kollarını bağlar (ön kol karna, kısaltılmış), başı hafifçe secde yerine eğilir'),
]
SFX = [(9.52, 'pop_soft', 0.3), (9.92, 'pop_soft', 0.26), (10.06, 'cloth', 0.24), (11.3, 'cloth', 0.22)]

G = 1030           # adamın ayak tabanı (dünya y)
S = 1.08           # figür ölçeği (kamera 1.0 -> 1.16 ile ekranda ~1.08 -> 1.25)
CAM0 = (540.0, 960.0, 1.0)
CAM1 = (590.0, 964.5, 1.16)

def _k(t):
    u = clamp((t - T0) / (T1 - T0))
    return 1.12 * u - 0.12 * u * u     # baştan hareketli, sona doğru çok hafif yavaşlar (kesmeye kadar sürer)

def cam(t):
    k = _k(t)
    return (lerp(CAM0[0], CAM1[0], k), lerp(CAM0[1], CAM1[1], k), math.exp(math.log(CAM1[2]) * k))

def sway(amp, per, ph=0.0, base=0.0):
    return lambda t: base + amp * math.sin(2 * math.pi * t / per + ph)

def gust(t, x, per=3.6, lam=1300.0):
    """soldan sağa ilerleyen yumuşak rüzgâr dalgası (0..1)"""
    return max(0.0, math.sin(2 * math.pi * (t / per - x / lam))) ** 1.6

def wind(amp, per, ph, x, base=0.0, g=0.8):
    """ot/yaprak: kendi salınımı + geçen rüzgâr dalgasıyla sağa eğilip geri gelir"""
    return lambda t: base + amp * (0.55 * math.sin(2 * math.pi * t / per + ph) + g * gust(t, x) - g * 0.3)

# ============================ çizim yardımcıları ============================
def col(c):
    return C[c] if isinstance(c, str) else np.asarray(c, np.float32)

def mix(a, b, k):
    return col(a) * (1 - k) + col(b) * k

def paint(A, base, t, ox=0, oy=0, seed=0, shades=(), lights=(), soft=0.45):
    """Taneli boyama: shades=[(renk, a, b)] gölge s=1-t için smooth(a,b,s) yoğunluk;
    lights=[(renk, a, b, oran)] ışık t için. Tane dünyaya bağlı (ox, oy)."""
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
    """bezier merkez çizgisi boyunca incelen dal/gövde poligonu"""
    t = np.linspace(0, 1, n)[:, None]
    P = [np.array(p, np.float64) for p in (p0, p1, p2, p3)]
    B = ((1 - t) ** 3) * P[0] + 3 * ((1 - t) ** 2) * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]
    D = 3 * ((1 - t) ** 2) * (P[1] - P[0]) + 6 * (1 - t) * t * (P[2] - P[1]) + 3 * t * t * (P[3] - P[2])
    D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6)
    N = np.stack([-D[:, 1], D[:, 0]], 1)
    wd = (w0 + (w1 - w0) * t[:, 0] ** 0.85)[:, None] / 2
    L = B + N * wd; R = B - N * wd
    return [tuple(p) for p in L] + [tuple(p) for p in R[::-1]]

def asset_group(names, builder):
    """birden çok varlığı tek seferde üretir (ortak hesap için), sonra önbellekten okur"""
    ok = all(os.path.exists(os.path.join(ASSET_DIR, n + '.png')) and os.path.exists(os.path.join(ASSET_DIR, n + '.json')) for n in names)
    res = None if ok else builder()
    return {n: cached(n, (lambda n=n: res[n]), meta=True) for n in names}

def put(img_meta, depth=1.0, **kw):
    img, m = img_meta
    ox, oy = m['o']
    return Node(img, anchor=kw.pop('anchor', (0, 0)), pos=kw.pop('pos', (ox, oy)), depth=depth, **kw)

# ============================ GÖK ve UZAK ARAZİ ============================
HAZE = mix('teal', 'sky', 0.5)
HAZE2 = mix('emerald', 'sky', 0.35)
SUNLEAF = mix('emerald', 'gold', 0.45)

def _land(w, h, top_pts, base, tone_fn, shades, lights, seed, soft=0.45, alpha_dither=0):
    pts = list(top_pts) + [(w, h), (0, h)]
    A = mask(pts, w, h)
    xs = np.array([p[0] for p in top_pts]); ys = np.array([p[1] for p in top_pts])
    top = np.interp(np.arange(w), xs, ys)[None, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    t = np.clip(tone_fn(xx, yy, top), 0, 1) * np.ones_like(A)
    return rgba_img(paint(A, base, t, 0, 0, seed, shades, lights, soft))

def _sky():
    return sky_img(1320, 1000, base='sky', top='indigo', horizon='peach', hy=0.8, top_frac=0.42, sun=(1500, 700),
                   halo=560, horizon_frac=0.13, seed=320)

def _far():
    w, h = 1500, 420
    top = ridge(w, 70, [(34, 900), (14, 260), (5, 90)], seed=331)
    def tf(xx, yy, top):
        d = (yy - top) / 260.0
        return 0.75 - 0.25 * (1 - xx / w) + 0.6 * np.clip(d - 0.15, 0, 1)   # aşağı doğru sis (açık)
    return _land(w, h, top, HAZE, tf, [('teal', 0.35, 0.95)], [('sky', 0.55, 1.0, 0.85), ('cream', 0.9, 1.0, 0.25)], 332)

def _mid():
    w, h = 1500, 420
    top = ridge(w, 70, [(26, 700), (10, 210), (4, 70)], seed=341)
    def tf(xx, yy, top):
        d = (yy - top) / 220.0
        return 0.78 - 0.4 * np.clip(d, 0, 1) + 0.15 * (xx / w) + 0.55 * np.clip(d - 0.55, 0, 1)
    return _land(w, h, top, HAZE2, tf, [('teal', 0.3, 0.8), ('petrol', 0.75, 1.0)], [('mustard', 0.82, 1.0, 0.35), ('sky', 0.9, 1.0, 0.4)], 342)

def _dtree(seed, w=70, h=96):
    """uzak, sisli küçük ağaç"""
    s = Sheet(w, h)
    s.shape(poly(limb((w / 2, h), (w / 2, h - 20), (w / 2 + 1, h - 30), (w / 2 + 2, h - 40), 6, 3, 12)), mix('petrol', 'sky', 0.3), tone=None)
    s.shape(poly(scallop(w / 2, h * 0.42, w * 0.42, h * 0.36, bumps=9, depth=0.08, seed=seed)), mix('emerald', 'sky', 0.25),
            sh=mix('petrol', 'sky', 0.25), hi='mustard', seed=seed, tk=dict(r=12), hi_amt=0.3)
    return s.img()

def _meadow():
    w, h = 1600, 420
    top = [(x, 40 + 8 * math.sin(x / 260.0) + 4 * math.sin(x / 90.0)) for x in range(0, w + 1, 10)]
    def tf(xx, yy, top):
        d = (yy - top) / 300.0
        band = 0.05 * np.sin(yy / 7.0 + np.sin(xx / 160.0) * 1.2) * np.clip(1 - d, 0, 1)
        return 0.8 - 0.5 * np.clip(d, 0, 1) + 0.2 * (xx / w - 0.45) + band + 0.1 * np.clip(1 - d * 6, 0, 1)
    return _land(w, h, top, mix('emerald', 'gold', 0.3), tf, [(mix('emerald', 'gold', 0.12), 0.15, 0.45), ('emerald', 0.4, 0.75), ('leaf2', 0.72, 1.0)],
                 [(mix('gold', 'cream', 0.4), 0.8, 1.0, 0.35), (mix(HAZE2, 'cream', 0.3), 0.92, 1.0, 0.45)], 352)

def _hedge(w=1500, h=90, seed=370):
    """çayırın ortasında uzak çit/çalı sırası (derinlik)"""
    s = Sheet(w, h)
    rng = np.random.default_rng(seed)
    x = -20
    while x < w:
        r = 16 + rng.random() * 18
        s.shape(poly(scallop(x, h - r * 0.7, r * 1.3, r, bumps=7, depth=0.06, seed=seed + int(x))), mix('leaf2', 'sky', 0.15),
                sh=mix('petrol', 'sky', 0.1), hi='mustard', seed=seed + int(x) % 97, tk=dict(r=r * 0.5), hi_amt=0.25,
                bbox=(x - r * 1.5, 0, x + r * 1.5, h))
        x += r * 1.6 + rng.random() * 40 + (160 if rng.random() < 0.25 else 0)
    return s.img()

# ============================ AĞAÇ ============================
TX, TY, TW, TH = -80, 60, 1080, 1000        # ağaç tuvalinin dünya konumu ve boyu
MASSES = [  # (cx, cy, rx, ry, tümsek, ton kayması) dünya — arkadan öne
    (250, 300, 232, 150, 10, -0.06), (712, 300, 182, 122, 9, 0.02), (482, 236, 238, 136, 11, 0.06),
    (118, 470, 176, 130, 9, -0.12), (694, 466, 192, 112, 10, -0.02), (414, 432, 238, 140, 11, -0.04),
    (858, 420, 76, 62, 6, 0.0), (726, 590, 128, 70, 8, -0.16), (238, 612, 162, 88, 9, -0.2), (484, 592, 178, 86, 10, -0.18),
]
PIVOT = (205, 700)
FRUIT_SPOTS = [(268, 690), (306, 682), (150, 650), (470, 420), (396, 466), (770, 628), (800, 470), (660, 470), (330, 360)]
FALLERS = [(0, 9.0), (1, 9.4)]   # (meyve indeksi, kopma anı)

def _shift(A, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(A, M, (A.shape[1], A.shape[0]))

def _tree_build():
    w, h = TW, TH
    ox, oy = TX, TY
    res = {}
    shapes = [scallop(cx, cy, rx, ry, bumps=b, depth=0.055, seed=400 + i) for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES)]
    masks = [mask(pts, w, h, ox, oy) for pts in shapes]
    union = np.max(np.stack(masks), 0)
    gt = tone_auto(union, r=210, vert=0.45, amb=0.16)
    # ---- alt yüz / arka kütle: biraz aşağı kaymış, koyu (taç hacmi) ----
    back = np.max(np.stack([mask(scallop(cx - 6, cy + 15, rx * 1.01, ry, bumps=b + 2, depth=0.06, seed=470 + i), w, h, ox, oy)
                            for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES)]), 0)
    back = np.maximum(back, union)
    lay = paint(back, 'leaf2', np.clip(gt * 0.7 + 0.12, 0.18, 1), ox, oy, 480, [('petrol', 0.35, 0.8), ('deep', 0.95, 1.0)], [('emerald', 0.55, 0.9, 0.55)])
    img, (cx0, cy0) = crop(lay)
    res['b_canback'] = (img, dict(o=(cx0 + ox, cy0 + oy)))
    # ---- gövde ve görünen dallar ----
    tr = np.zeros((h, w, 4), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :]; yy = np.arange(h, dtype=np.float32)[:, None]
    parts = [
        (limb((150, 1012), (156, 880), (178, 780), (212, 668), 66, 38), 22),
        (limb((196, 760), (238, 716), (300, 690), (372, 676), 26, 11), 8),
        (limb((182, 742), (140, 706), (104, 680), (70, 664), 22, 9), 8),
        (limb((206, 700), (222, 640), (236, 600), (250, 560), 26, 14), 8),
    ]
    for i, (pts, r) in enumerate(parts):
        A = mask(pts, w, h, ox, oy)
        t = tone_auto(A, r=r, k=1.4, vert=0.0, amb=0.12)
        fib = 0.07 * np.sin(xx / 3.7 + np.sin(yy / 41.0) * 2.4) + 0.04 * np.sin(xx / 9.0 + yy / 70.0)
        t = np.clip(t + fib * (i == 0), 0, 1)
        over(tr, paint(A, 'wood', t, ox, oy, 500 + i, [('wood2', 0.28, 0.78), ('deep', 0.82, 1.0)], [('bread', 0.72, 1.0, 0.55), ('peach', 0.9, 1.0, 0.35)]))
    roots = [(96, 1016), (118, 1004), (128, 986), (136, 962), (166, 962), (176, 986), (190, 1002), (214, 1016), (180, 1019), (130, 1019)]
    Ar = mask(roots, w, h, ox, oy)
    over(tr, paint(Ar, 'wood', np.clip(tone_auto(Ar, r=9) * 0.85, 0, 1), ox, oy, 520, [('wood2', 0.28, 0.78), ('deep', 0.82, 1.0)], [('bread', 0.8, 1.0, 0.4)]))
    # taç altındaki gövde kısmı gölgede
    Y = yy + oy
    shadeA = tr[..., 3] * np.clip((830 - Y) / 150.0, 0, 1)
    m = noise(h, w, 530, ox, oy) < shadeA * 0.75
    tr[..., :3][m] = C['wood2']
    m = noise(h, w, 531, ox, oy) < shadeA * 0.35
    tr[..., :3][m] = C['deep']
    img, (cx0, cy0) = crop(tr)
    res['b_trunk'] = (img, dict(o=(cx0 + ox, cy0 + oy)))
    # ---- taç kütleleri: her biri kendi altına düşen gölgeyle birlikte ayrı katman ----
    prev = np.zeros((h, w), np.float32)
    for i, ((cx, cy, rx, ry, b, bias), m_) in enumerate(zip(MASSES, masks)):
        lt = tone_auto(m_, r=max(10, rx * 0.42), vert=0.3, amb=0.12)
        t = np.clip(0.56 * gt + 0.44 * lt + bias, 0.2, 0.93)
        lay = paint(m_, 'emerald', t, ox, oy, 540 + i * 3, [('leaf2', 0.22, 0.58), ('petrol', 0.55, 0.92), ('deep', 0.95, 1.0)],
                    [(SUNLEAF, 0.66, 1.0, 0.62), ('gold', 0.9, 1.0, 0.16)])
        # düşen gölge (sol alta): önceki kütlelerin üstüne, tane yoğunluğuyla
        cs = np.clip(cv2.GaussianBlur(_shift(m_, -16, 24), (0, 0), 7) - m_, 0, 1) * prev
        dens = smooth(0.04, 0.55, cs) * 0.85
        g = (noise(h, w, 560 + i, ox, oy) < dens).astype(np.float32)
        shl = np.zeros((h, w, 4), np.float32); shl[..., :3] = C['petrol']; shl[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.45) * 0.95
        over(shl, lay)
        prev = np.maximum(prev, m_)
        img, (cx0, cy0) = crop(shl)
        res[f'b_mass{i}'] = (img, dict(o=(cx0 + ox, cy0 + oy), c=(cx, cy)))
    return res

# ============================ MEYVE, YAPRAK, KUŞ ============================
def _pomegranate(r, seed=0, crown_up=True):
    w = int(r * 2.6 + 10); h = int(r * 2.9 + 12)
    s = Sheet(w, h); cx, cy = w / 2, h / 2 + (2 if crown_up else -2)
    # gövde: hafif köşeli küre
    s.shape(poly(blob(cx, cy, r, n=6, jit=0.05, seed=seed)), 'coral', sh='plum', sh2='deep', hi='peach', seed=seed,
            tk=dict(r=r * 0.6), sh_rng=(0.3, 0.95), sh2_rng=(0.85, 1.0), hi_amt=0.7)
    # parlak nokta
    s.shape(ellipse(cx + r * 0.38, cy - r * 0.4, r * 0.16, r * 0.12), 'rose', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.6, seed=seed + 1)
    # taç (çiçek ucu)
    sgn = -1 if crown_up else 1
    by = cy + sgn * r * 0.92
    crown = [(cx - r * 0.3, by), (cx - r * 0.34, by + sgn * r * 0.34), (cx - r * 0.14, by + sgn * r * 0.18), (cx, by + sgn * r * 0.4),
             (cx + r * 0.14, by + sgn * r * 0.18), (cx + r * 0.34, by + sgn * r * 0.34), (cx + r * 0.3, by)]
    s.shape(poly(crown), 'coral', tone=None, sh='plum', sh_rng=(0, 1), seed=seed + 2)
    return s.img()

def _apple(r, seed=0, leaf=True, hang=True):
    """mercan elma: sapı ve yaprağıyla; anchor için sap ucu (w/2, 3)"""
    w = int(r * 3.2 + 10); h = int(r * 2.9 + 12)
    s = Sheet(w, h); cx, cy = w / 2, h - r * 1.02 - 4
    body = path([((cx, cy - r * 0.72), (cx + r * 0.35, cy - r * 1.02), (cx + r * 1.02, cy - r * 0.92), (cx + r * 1.02, cy - r * 0.1)),
                 ((cx + r * 1.02, cy - r * 0.1), (cx + r * 1.02, cy + r * 0.62), (cx + r * 0.5, cy + r * 0.98), (cx, cy + r * 0.9)),
                 ((cx, cy + r * 0.9), (cx - r * 0.5, cy + r * 0.98), (cx - r * 1.02, cy + r * 0.62), (cx - r * 1.02, cy - r * 0.1)),
                 ((cx - r * 1.02, cy - r * 0.1), (cx - r * 1.02, cy - r * 0.92), (cx - r * 0.35, cy - r * 1.02), (cx, cy - r * 0.72))])
    A = s.shape(poly(body), 'coral', sh='plum', sh2='deep', hi='rose', seed=seed, tk=dict(r=r * 0.6),
                sh_rng=(0.3, 0.92), sh2_rng=(0.86, 1.0), hi_amt=0.75)
    s.shape(ellipse(cx + r * 0.42, cy - r * 0.38, r * 0.2, r * 0.13), 'peach', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.7, seed=seed + 1)
    s.shape(poly([(cx - 1.1, cy - r * 0.7), (cx + 1.1, cy - r * 0.7), (cx + 2.6, cy - r * 1.6), (cx + 0.6, cy - r * 1.6)]), 'wood2', tone=None)
    if leaf:
        s.shape(poly(path([((cx + 1.5, cy - r * 1.35), (cx + r * 0.55, cy - r * 1.95), (cx + r * 1.25, cy - r * 1.75), (cx + r * 1.45, cy - r * 1.45)),
                           ((cx + r * 1.45, cy - r * 1.45), (cx + r * 0.95, cy - r * 1.15), (cx + r * 0.45, cy - r * 1.2), (cx + 1.5, cy - r * 1.35))])),
                'emerald', sh='petrol', hi='mustard', seed=seed + 2, tk=dict(r=3), hi_amt=0.4)
    return s.img()

def _apricot(r, seed=0):
    w = int(r * 2.5 + 8); h = int(r * 2.5 + 8)
    s = Sheet(w, h); cx, cy = w / 2, h / 2
    s.shape(ellipse(cx, cy, r, r * 0.94), 'mustard', sh='coral', sh2='wood', hi='cream', seed=seed, tk=dict(r=r * 0.6),
            sh_rng=(0.3, 0.9), sh2_rng=(0.85, 1.0), hi_amt=0.55)
    s.shape(poly(path([((cx - r * 0.1, cy - r * 0.9), (cx - r * 0.35, cy - r * 0.3), (cx - r * 0.3, cy + r * 0.3), (cx - r * 0.05, cy + r * 0.85)),
                       ((cx - r * 0.05, cy + r * 0.85), (cx - r * 0.22, cy + r * 0.3), (cx - r * 0.26, cy - r * 0.3), (cx - r * 0.1, cy - r * 0.9))])),
            'coral', tone=None, sh='wood', sh_rng=(0, 1), seed=seed + 1)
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
            x = w / 2 + (k - (n - 1) / 2) * 9.5 + rng.random() * 2
            y = 14 + row * 9.5 + rng.random() * 2
            pts.append((x, y))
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
    A = s.shape(poly(pts), 'bread', sh='wood', sh2='wood2', hi='gold', seed=610, tk=dict(r=16, vert=0.3),
                sh_rng=(0.32, 0.9), sh2_rng=(0.85, 1.0), hi_amt=0.6)
    # alt kenar: koyu pişmiş taban
    s.shape(poly([(10, 46), (96, 44), (94, 51), (12, 52)]), 'wood', tone=None, sh='wood2', sh_rng=(0.0, 1.0), seed=611, clip=A)
    # üstte üç verev çentik (açık iç)
    for i, x in enumerate((30, 50, 70)):
        sl = path([((x - 7, 26), (x - 3, 18), (x + 3, 14), (x + 8, 12)), ((x + 8, 12), (x + 4, 18), (x - 1, 22), (x - 7, 26))])
        s.shape(poly(sl), 'sand', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.6, seed=612 + i)
    # çörek otu
    rng = np.random.default_rng(9)
    for i in range(16):
        x, y = 22 + rng.random() * 62, 14 + rng.random() * 18
        s.shape(ellipse(x, y, 0.9, 0.7), 'deep', tone=None, bbox=(x - 3, y - 3, x + 3, y + 3))
    return s.img()

def _basket():
    """yuvarlak hasır sepet (yandan-hafif üstten), üstü meyve ve somun dolu. Taban ortası (130, 206)."""
    w, h = 270, 230
    s = Sheet(w, h)
    cx, rim_y, rx, ry = 135, 138, 70, 14
    base_y, brx, bry = 204, 54, 9
    # iç arka duvar (ağzın arka yarısı)
    s.shape(ellipse(cx, rim_y, rx - 4, ry - 3), 'wood', tone=None, sh='wood2', sh_rng=(0, 1), seed=700)
    # gövde maskesi
    body = []
    for a in np.linspace(0, math.pi, 40):          # ağzın ön yayı (sağdan sola)
        body.append((cx + rx * math.cos(a), rim_y + ry * math.sin(a)))
    body.append((cx - brx, base_y))
    for a in np.linspace(math.pi, 0, 40):          # taban ön yayı
        body.append((cx + brx * math.cos(a), base_y + bry * math.sin(a)))
    body.append((cx + rx, rim_y))
    # gövde sırası: sol ve sağ kenar düz değil, hafif şişkin
    A = mask_from(poly(body), h, w)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip((yy - rim_y) / (base_y - rim_y), 0, 1)
    rr = rx + (brx - rx) * v
    u = np.clip((xx - cx) / np.maximum(rr, 1), -0.999, 0.999)
    ang = np.arcsin(u)                                # silindirik açı
    rowc = (yy - (rim_y + (base_y - rim_y) * v) * 0) - (ry + (bry - ry) * v) * np.sqrt(1 - u * u)  # öne doğru eğrilen sıralar
    rowf = (rowc - rim_y) / 11.0
    row = np.floor(rowf)
    colf = ang / (math.pi / 15.0) + 0.5 * (row % 2)
    fu = colf - np.floor(colf); fv = rowf - row
    cell = np.sin(np.pi * fu) ** 0.6 * np.sin(np.pi * fv) ** 0.8
    light = 0.55 + 0.45 * np.sin(ang + 0.55)          # sağdan ışık
    vshade = 1 - 0.25 * v
    t = np.clip(light * vshade * (0.35 + 0.65 * cell), 0, 1) * A
    bodylay = paint(A, 'sand', t, 0, 0, 701, [('bread', 0.28, 0.62), ('wood', 0.55, 0.88), ('wood2', 0.84, 1.0)],
                    [('cream', 0.78, 1.0, 0.55)])
    over(s.a, bodylay.copy())
    # kulplar
    for sgn in (-1, 1):
        ex = cx + sgn * (rx + 3)
        ring = mask_from(ellipse(ex, rim_y + 10, 10, 8), h, w) - mask_from(ellipse(ex, rim_y + 10, 5.5, 4), h, w)
        ring = np.clip(ring, 0, 1) * (1 - A * (sgn < 0) * 0)
        tt = np.clip(0.4 + 0.5 * sgn, 0, 1) * np.ones_like(ring)
        over(s.a, paint(ring, 'sand', tt, 0, 0, 705 + sgn, [('wood', 0.3, 0.9)], [('cream', 0.7, 1.0, 0.4)]))
    # meyve yığını (arka -> ön)
    def stamp(img, x, y, rot=0, sc=1.0):
        im = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        if sc != 1.0: im = im.resize((max(1, int(im.size[0] * sc)), max(1, int(im.size[1] * sc))), Image.LANCZOS)
        a = np.asarray(im, np.float32) / 255.0
        over(s.a, a, int(x - im.size[0] / 2), int(y - im.size[1] / 2))
    lf = [_leaf(34, 13, 720 + i) for i in range(4)]
    stamp(lf[0], cx - 64, rim_y - 10, 25); stamp(lf[1], cx + 66, rim_y - 14, -30); stamp(lf[2], cx - 30, rim_y - 40, -70)
    stamp(_bread(), cx + 16, rim_y - 36, -10, 1.18)                  # somun: arkada, yığının üstünde
    pom = [_apple(15, 730), _pomegranate(17, 731), _apple(15.5, 732)]
    apr = [_apricot(11.5, 740 + i) for i in range(4)]
    fig = [_fig(10, 750 + i) for i in range(2)]
    stamp(apr[0], cx - 44, rim_y - 22); stamp(fig[0], cx - 24, rim_y - 24, 12)
    stamp(pom[0], cx - 52, rim_y - 4, 6)
    stamp(pom[1], cx + 50, rim_y - 10, -8)
    stamp(apr[1], cx + 24, rim_y - 6); stamp(apr[2], cx - 18, rim_y - 2)
    stamp(pom[2], cx + 4, rim_y + 2, -4); stamp(fig[1], cx + 34, rim_y + 4, 15); stamp(apr[3], cx - 36, rim_y + 6)
    stamp(_leaf(30, 12, 726), cx - 8, rim_y + 7, 10); stamp(_apricot(11, 745), cx + 14, rim_y + 7); stamp(_fig(9.5, 752), cx - 26, rim_y + 8, -10)
    # ön yüz: ağzın ön kenarının altında kalan meyve parçaları gövdenin arkasında kalır
    hb = rim_y - 3 + (ry - 2) * np.sqrt(np.clip(1 - ((xx - cx) / (rx - 6)) ** 2, 0, 1))
    front = bodylay.copy(); front[..., 3] *= (yy > hb)
    over(s.a, front)
    # örgülü ağız kenarı (önde, yığının önünde)
    # ağız kenarının altındaki ince gölge
    lip = np.clip(mask_from(ellipse(cx, rim_y + 3, rx + 1, ry + 6), h, w) - mask_from(ellipse(cx, rim_y, rx + 2, ry + 4), h, w), 0, 1) * (yy > rim_y)
    over(s.a, paint(lip * A, 'wood', np.full((h, w), 0.3, np.float32), 0, 0, 769, [('wood2', 0.3, 0.9)]))
    ring = np.clip(mask_from(ellipse(cx, rim_y, rx + 3, ry + 4.5), h, w) - mask_from(ellipse(cx, rim_y - 2.5, rx - 5, ry - 1.5), h, w), 0, 1)
    ring = ring * (yy > rim_y - 2)
    ang2 = np.arctan2((yy - rim_y) / ry, (xx - cx) / rx)
    twist = 0.5 + 0.5 * np.sin(ang2 * 30 + (yy - rim_y) * 0.9)
    tr = np.clip(0.42 + 0.5 * (0.5 + 0.4 * np.cos(ang2 - 0.5)) * (0.5 + 0.5 * twist), 0, 1)
    over(s.a, paint(ring, 'sand', tr, 0, 0, 770, [('bread', 0.35, 0.7), ('wood', 0.62, 1.0)], [('cream', 0.6, 1.0, 0.7), ('ivory', 0.85, 1.0, 0.4)]))
    stamp(lf[3], cx + 60, rim_y + 8, 200)
    stamp(_grapes(760), cx - 64, rim_y + 22, -18)
    return s.img()

def _bird(part):
    """dala konmuş küçük ötücü kuş (sola bakar). part: body | head | tail"""
    if part == 'body':
        w, h = 56, 44
        s = Sheet(w, h)
        pts = path([((10, 20), (16, 8), (34, 6), (44, 14)), ((44, 14), (50, 22), (46, 34), (34, 36)),
                    ((34, 36), (24, 38), (14, 34), (10, 20))])
        A = s.shape(poly(pts), 'indigo', sh='night', sh2='deep', hi='lav', seed=800, tk=dict(r=9), hi_amt=0.35)
        # göğüs (mercan)
        s.shape(poly(path([((10, 20), (10, 30), (18, 37), (28, 37)), ((28, 37), (22, 30), (18, 22), (14, 16))])), 'coral',
                sh='wood', hi='peach', seed=801, tk=dict(r=6), clip=A)
        # kanat
        s.shape(poly(path([((22, 16), (32, 12), (44, 16), (48, 24)), ((48, 24), (40, 28), (30, 28), (22, 16))])), 'night',
                tone=None, sh='deep', sh_rng=(0, 1), seed=802)
        # ayaklar
        s.shape(poly([(24, 36), (26, 36), (26, 43), (24, 43)]), 'wood2', tone=None)
        s.shape(poly([(30, 36), (32, 36), (32, 43), (30, 43)]), 'wood2', tone=None)
        return s.img()
    if part == 'head':
        w, h = 34, 30
        s = Sheet(w, h)
        s.shape(ellipse(18, 15, 10, 9.5), 'indigo', sh='night', hi='lav', seed=810, tk=dict(r=5), hi_amt=0.3)
        s.shape(poly(path([((9, 15), (10, 20), (14, 24), (20, 24)), ((20, 24), (16, 20), (12, 17), (9, 15))])), 'coral', tone=None)
        s.shape(poly([(9, 13), (1, 15.5), (9, 17)]), 'mustard', tone=None, sh='wood', sh_rng=(0, 1), seed=811)
        s.shape(ellipse(14, 12.5, 1.8, 1.8), 'deep', tone=None)
        s.shape(ellipse(13.4, 11.9, 0.6, 0.6), 'cream', tone=None)
        return s.img()
    w, h = 34, 18
    s = Sheet(w, h)
    s.shape(poly([(2, 6), (30, 2), (32, 10), (4, 12)]), 'night', tone=None, sh='deep', sh_rng=(0, 1), seed=820)
    return s.img()

def _twig():
    w, h = 150, 60
    s = Sheet(w, h)
    s.shape(poly(limb((2, 18), (40, 24), (90, 30), (146, 26), 9, 4)), 'wood', tone='auto', sh='wood2', hi='bread', seed=830, tk=dict(r=4))
    for i, (x, y, a) in enumerate([(60, 26, 40), (100, 30, -30), (132, 26, 20), (30, 22, -50)]):
        lf = _leaf(26, 11, 831 + i, 'emerald', 'petrol').rotate(a, resample=Image.BICUBIC, expand=True)
        arr = np.asarray(lf, np.float32) / 255.0
        over(s.a, arr, int(x - lf.size[0] / 2), int(y - lf.size[1] / 2 + (8 if a > 0 else -6)))
    return s.img()

def _sprig(seed=0, n=5, L=58, down=True):
    """taç kenarından sarkan küçük yaprak demeti; kök (6, 8)"""
    w, h = 96, 84
    res = np.zeros((h, w, 4), np.float32)
    rng = np.random.default_rng(seed)
    stem = limb((6, 8), (20, 16), (34, 30), (44, 46), 4.5, 2)
    over(res, paint(mask_from(poly(stem), h, w), 'wood', np.full((h, w), 0.5, np.float32), 0, 0, seed, [('wood2', 0.3, 0.9)]))
    for i in range(n):
        u = (i + 0.6) / n
        bx, by = 6 + 38 * u, 8 + 38 * u
        ang = (35 + 70 * rng.random()) * (1 if i % 2 else -1) + 55
        lf = _leaf(24 + rng.random() * 10, 10 + rng.random() * 3, seed + 3 + i, 'emerald' if i % 2 else 'leaf2', 'petrol').rotate(-ang, resample=Image.BICUBIC, expand=True)
        arr = np.asarray(lf, np.float32) / 255.0
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        over(res, arr, int(bx + ca * 12 - lf.size[0] / 2), int(by + sa * 12 - lf.size[1] / 2))
    return rgba_img(res)

SPRIGS = [  # (kütle, dünya x, y, açı)
    (8, 128, 690, 30), (7, 724, 654, 15), (7, 812, 640, -30),
    (1, 888, 318, -80), (4, 880, 488, -60), (6, 928, 434, -90), (3, -40, 560, 60),
]

def _bfly_wing():
    """kelebeğin tek kanadı (üst+alt), gövde tarafı sağda"""
    w, h = 34, 40
    s = Sheet(w, h)
    up = path([((w, 18), (w - 10, 4), (8, -2), (3, 8)), ((3, 8), (0, 16), (14, 20), (w, 20))])
    lo = path([((w, 21), (22, 22), (8, 30), (12, 37)), ((12, 37), (18, 41), (28, 32), (w, 24))])
    s.shape(poly(up), 'mustard', sh='coral', hi='cream', seed=880, tk=dict(r=6), hi_amt=0.4)
    s.shape(poly(lo), 'coral', sh='plum', seed=881, tk=dict(r=5))
    s.shape(ellipse(9, 9, 3.2, 3.2), 'cream', tone=None)
    return s.img()

def _bfly_body():
    s = Sheet(10, 26)
    s.shape(ellipse(5, 13, 2.6, 10), 'deep', tone=None)
    return s.img()

def _mote():
    w = 12
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.sqrt((xx - 5.5) ** 2 + (yy - 5.5) ** 2)
    a = np.clip(1 - d / 3.2, 0, 1) ** 1.3
    out = np.zeros((w, w, 4), np.float32); out[..., :3] = C['cream']; out[..., 3] = a
    return rgba_img(out)

# ============================ ZEMİN, SECCADE ============================
def _ground():
    """ağaç altı ve öndeki zemin tek parça (dünya x -220..1300, y 950..2060): gölge, gün lekeleri, yol;
    aşağı doğru koyulaşır — mana bandı (ekran 1075–1345) sakin, orta-koyu, tek ton"""
    ox, oy, w, h = -220, 950, 1520, 1110
    top = [(x, 14 + 4 * math.sin(x / 120.0)) for x in range(0, w + 1, 10)]
    A = mask(top + [(w, h), (0, h)], w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = xx + ox; Y = yy + oy
    edge = np.clip((yy - 14) / 30.0, 0, 1)
    A = A * (noise(h, w, 900, ox, oy) < edge * 1.25)
    A = cv2.GaussianBlur(A.astype(np.float32), (0, 0), 0.4)
    # ağaç gölgesi (güneş sağ üstten: gölge sola kayar); öne doğru bant tonuna yumuşakça iner
    ryy = np.where(Y > 1014, 120.0, 52.0)
    sh = np.clip(1 - (((X - 250) / 470.0) ** 2 + ((Y - 1014) / ryy) ** 2), 0, 1) ** 0.4
    lit = np.clip(0.88 - 0.6 * sh + 0.08 * (X / 1300.0), 0, 1)
    band = np.clip(0.34 + 0.025 * np.sin(X / 110.0 + Y / 70.0) - 0.32 * np.clip((Y - 1420) / 560.0, 0, 1), 0, 1)
    k = smooth(1036, 1130, Y)
    t = lit * (1 - k) + band * k
    lay = paint(A, 'emerald', t, ox, oy, 901, [('leaf2', 0.22, 0.58), ('petrol', 0.58, 0.95), ('deep', 0.9, 1.0)],
                [(SUNLEAF, 0.72, 1.0, 0.5), ('gold', 0.93, 1.0, 0.1)])
    img, (cx0, cy0) = crop(lay)
    return img, dict(o=(ox + cx0, oy + cy0))

def _dapples():
    """yaprak arasından düşen gün lekeleri (ayrı katman; taç salındıkça kayar)"""
    ox, oy, w, h = -140, 968, 860, 96
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = xx + ox; Y = yy + oy
    d = np.zeros((h, w), np.float32)
    rng = np.random.default_rng(4)
    for i in range(15):
        px, py = -100 + rng.random() * 760, 990 + rng.random() * 48
        rxx, ryy = 14 + rng.random() * 26, 3.0 + rng.random() * 3.5
        d = np.maximum(d, np.clip(1 - (((X - px) / rxx) ** 2 + ((Y - py) / ryy) ** 2), 0, 1) ** 0.6)
    g = (noise(h, w, 960, ox, oy) < smooth(0.0, 0.8, d) * 0.62).astype(np.float32)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = mix('emerald', SUNLEAF, 0.6)
    hot = noise(h, w, 961, ox, oy) < smooth(0.55, 1.0, d) * 0.3
    out[..., :3][hot] = SUNLEAF
    out[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.45)
    img, (cx0, cy0) = crop(out)
    return img, dict(o=(ox + cx0, oy + cy0))

SEC = dict(FL=(554, 1008), FR=(844, 1008), NR=(876, 1050), NL=(548, 1050))

def _seccade():
    ox, oy, w, h = 512, 990, 400, 76
    FL, FR, NR, NL = SEC['FL'], SEC['FR'], SEC['NR'], SEC['NL']
    res = np.zeros((h, w, 4), np.float32)
    def L(p): return (p[0] - ox, p[1] - oy)
    def quad_at(u0, u1, v0, v1):
        # seccade üstünde (u: boy 0..1 sol->sağ, v: en 0..1 uzak->yakın) dörtgen
        def P(u, v):
            a = (FL[0] + (FR[0] - FL[0]) * u, FL[1]); b = (NL[0] + (NR[0] - NL[0]) * u, NL[1])
            return (a[0] + (b[0] - a[0]) * v - ox, a[1] + (b[1] - a[1]) * v - oy)
        return [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], P
    # kalınlık (yakın kenar yan yüzü)
    side = [L(NL), L(NR), (NR[0] - ox + 1, NR[1] - oy + 4), (NL[0] - ox - 1, NL[1] - oy + 4)]
    over(res, paint(mask_from(poly(side), h, w), 'plum', np.full((h, w), 0.5, np.float32), ox, oy, 1001, [('deep', 0.3, 0.8)]))
    # zemin (kenar şeridi rengi)
    full, P = quad_at(0, 1, 0, 1)
    Af = mask_from(poly(full), h, w)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    tl = np.clip(0.5 + 0.48 * (xx / w) - 0.12 * (yy / h), 0, 1)
    over(res, paint(Af, 'cream', tl, ox, oy, 1002, [('peach', 0.35, 0.8), ('coral', 0.8, 1.0)], [('ivory', 0.7, 1.0, 0.5)]))
    # iç alan (mercan)
    inner, _ = quad_at(0.055, 0.945, 0.16, 0.84)
    Ai = mask_from(poly(inner), h, w)
    over(res, paint(Ai, 'coral', tl, ox, oy, 1003, [('rose', 0.12, 0.4), ('plum', 0.42, 0.9), ('deep', 0.94, 1.0)], [('peach', 0.7, 1.0, 0.6)]))
    # ince hardal çizgi
    l1, _ = quad_at(0.07, 0.93, 0.25, 0.75); l2, _ = quad_at(0.077, 0.923, 0.3, 0.7)
    Al = np.clip(mask_from(poly(l1), h, w) - mask_from(poly(l2), h, w), 0, 1)
    over(res, paint(Al, 'mustard', tl, ox, oy, 1004, [('wood', 0.5, 1.0)], [('cream', 0.85, 1.0, 0.4)]))
    # mihrap kemeri (yere yatmış, kıbleye = sağa bakar) — sade geometrik, yazısız
    arch = []
    for u, v in [(0.64, 0.36), (0.8, 0.36), (0.86, 0.42), (0.895, 0.5), (0.86, 0.58), (0.8, 0.64), (0.64, 0.64)]:
        arch.append(P(u, v))
    archi = []
    for u, v in [(0.66, 0.42), (0.79, 0.42), (0.84, 0.46), (0.865, 0.5), (0.84, 0.54), (0.79, 0.58), (0.66, 0.58)]:
        archi.append(P(u, v))
    Aa = mask_from(poly(arch), h, w); Aai = mask_from(poly(archi), h, w)
    over(res, paint(np.clip(Aa - Aai, 0, 1), 'cream', tl, ox, oy, 1005, [('peach', 0.4, 1.0)]))
    over(res, paint(Aai, 'plum', tl, ox, oy, 1006, [('deep', 0.6, 1.0)], [('coral', 0.6, 1.0, 0.5)]))
    # püsküller (iki kısa uç)
    for u, sgn in ((0.0, -1), (1.0, 1)):
        for k in range(11):
            v = 0.06 + k * 0.088
            x0, y0 = P(u, v)
            pts = [(x0, y0 - 0.8), (x0 + sgn * 7, y0 - 0.5), (x0 + sgn * 7, y0 + 0.7), (x0, y0 + 0.9)]
            over(res, paint(mask_from(poly(pts), h, w), 'cream', np.full((h, w), 0.8 if sgn > 0 else 0.45, np.float32), ox, oy, 1010 + k,
                            [('peach', 0.4, 0.9)], soft=0.3))
    img, (cx0, cy0) = crop(res)
    return img, dict(o=(ox + cx0, oy + cy0))

# ============================ ÖN PLAN ============================
def _blades(w, h, n=7, seed=0, base='emerald', sh='petrol', hi=None, spread=0.8, lean=0.0):
    """ince, sivri ot öbeği: tabanı daralır ve tane ile toprağa karışır (düz taban kenarı yok). anchor (w/2, h)"""
    rng = np.random.default_rng(seed)
    res = np.zeros((h, w, 4), np.float32)
    for i in range(n):
        bx = w / 2 + (rng.random() - 0.5) * w * 0.3
        lx = (rng.random() - 0.5 + lean) * w * spread
        bh = h * (0.45 + 0.55 * rng.random()); bw = w * (0.022 + 0.022 * rng.random())
        tip = (bx + lx, h - bh)
        pts = path([((bx - bw, h + 2), (bx - bw * 0.7, h - bh * 0.45), (tip[0] - lx * 0.25, tip[1] + bh * 0.18), tip),
                    (tip, (tip[0] - lx * 0.12, tip[1] + bh * 0.3), (bx + bw * 0.6, h - bh * 0.42), (bx + bw, h + 2))])
        A = mask_from(poly(pts), h, w)
        t = tone_lin(h, w, (0, h - bh), (0, h)) * 0.9 + 0.1 * (i % 2)
        lay = paint(A, base, t, 0, 0, seed + i, [(sh, 0.35, 0.95)], [(hi, 0.8, 1.0, 0.5)] if hi is not None else ())
        over(res, lay)
    yy = np.arange(h, dtype=np.float32)[:, None]
    fade = np.clip((h - yy) / (h * 0.2), 0, 1)
    keep = noise(h, w, seed + 40) < fade * 1.1
    res[..., 3] *= keep
    return rgba_img(res)

def _mounds(w, h, seed, lights=True):
    """ön plan tümsekleri (tek geniş parça): yuvarlak öbekler, altı dolu; öbek altları dolgu tonuna iner (dikiş yok)"""
    rng = np.random.default_rng(seed)
    blobs = []
    x = 30
    while x < w - 10:
        r = 95 + rng.random() * 75
        blobs.append((x, 150 + rng.random() * 100 + r * 0.15, r))
        x += r * 1.2 + rng.random() * 40
    blobs.sort(key=lambda b: b[1])
    res = np.zeros((h, w, 4), np.float32)
    yy = np.arange(h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    fill = mask([(0, 360), (w, 360), (w, h), (0, h)], w, h)
    over(res, paint(fill, mix('leaf2', 'petrol', 0.25), np.full((h, w), 0.18, np.float32) - 0.15 * np.clip((yy - 400) / 400, 0, 1), 0, 0, seed,
                    [('petrol', 0.3, 0.8), ('deep', 0.84, 1.0)]))
    for j, (bx, by, r) in enumerate(blobs):
        pts = scallop(bx, by + r * 0.2, r * 1.25, r, bumps=11, depth=0.055, seed=seed + j)
        x0, y0 = int(bx - r * 1.5), int(max(0, by - r * 1.2))
        bw, bh = int(r * 3.0), int(min(h - y0, r * 2.6))
        A = mask(pts, bw, bh, x0, y0)
        lt = tone_auto(A, r=r * 0.45, vert=0.55, amb=0.05)
        Y = np.arange(bh, dtype=np.float32)[:, None] + y0
        t = np.clip(0.18 + (lt - 0.05) * 0.9 - 0.25 * np.clip((Y - 200) / 300.0, 0, 1) - 0.06 * (j % 2), 0.18, 1)
        lay = paint(A, mix('leaf2', 'petrol', 0.25) if j % 3 else 'leaf2', t, x0, y0, seed + 10 + j, [('petrol', 0.3, 0.8), ('deep', 0.84, 1.0)],
                    [(SUNLEAF, 0.72, 1.0, 0.42)] if lights else ())
        over(res, lay, x0, y0)
    return rgba_img(res)

# ============================ ADAM: yürüyüş, duruş, kıyam ============================
X0, V = 420.0, 72.0          # başlangıç gövde x'i, yürüyüş hızı (dünya px/sn)
XC, XE = 566.0, 600.0        # yavaşlamanın başladığı ve durduğu yer
TC = T0 + (XC - X0) / V
ACC = V * V / (2 * (XE - XC))
TS = TC + V / ACC            # tam duruş anı
STEPS = [  # (ayak, x_from, x_to, gövde_b0, gövde_b1) dünya
    ('n', 355, 480, 390, 450),
    ('f', 420, 535, 456, 512),
    ('n', 480, 596, 520, 568),
    ('f', 535, 589, 574, 600),
]

def body_x(t):
    if t <= TC: return X0 + V * (t - T0)
    if t >= TS: return XE
    d = t - TC
    return XC + V * d - 0.5 * ACC * d * d

def body_v(t):
    if t <= TC: return V
    if t >= TS: return 0.0
    return V - ACC * (t - TC)

def foot_state(ft, X):
    """ayağın dünya x'i, kalkışı ve dönüşü (gövde konumuna göre)"""
    x, lift, rot, prog = None, 0.0, 0.0, None
    for f, a, b, b0, b1 in STEPS:
        if f != ft: continue
        if X < b0:
            if x is None: x = a
            break
        if X <= b1:
            s = (X - b0) / (b1 - b0)
            e = ease(s)
            x = a + (b - a) * e
            lift = math.sin(math.pi * s) * (7.0 if (b - a) > 100 else 4.5)
            rot = 9 * math.sin(math.pi * min(1, s * 2)) * (s < 0.5) - 7 * math.sin(math.pi * max(0, s * 2 - 1)) * (s >= 0.5)
            prog = s
            break
        x = b
    return x, lift, rot, prog

_pc = {}
def pose(t):
    if t in _pc: return _pc[t]
    X = body_x(t)
    xn, ln_, rn, pn = foot_state('n', X)
    xf, lf, rf, pf = foot_state('f', X)
    d = clamp((xf - xn) / 140.0, -1, 1)
    walk = clamp(body_v(t) / V)
    sw = pn if pn is not None else pf
    bob = -2.4 * math.sin(math.pi * sw) * walk if sw is not None else 0.0
    bob += 0.9 * math.sin(2 * math.pi * t / 3.7)                        # nefes
    k = ease((t - 11.3) / 0.7)                                             # kıyam
    rest = ease((t - TC) / (TS - TC + 0.2))
    sh_n = lerp(-14 * d * (1 - rest), 5.0, k)
    el_n = lerp(-12 - 8 * max(0.0, d) * (1 - rest), -75.0, k)
    sh_f = lerp(14 * d * (1 - rest), 3.0, k)
    el_f = lerp(-10, -80.0, k)
    fs_n = lerp(1.0, 0.52, ease((t - 11.36) / 0.6))
    fs_f = lerp(1.0, 0.5, ease((t - 11.36) / 0.6))
    head = 1.2 * math.sin(math.pi * sw) * walk if sw is not None else 0.0
    head += 5.0 * ease((t - 11.55) / 0.8) + 0.6 * math.sin(2 * math.pi * t / 3.7 + 1.0)
    lean = 1.3 * walk + 0.25 * k
    p = dict(sh_n=sh_n, el_n=el_n, sh_f=sh_f, el_f=el_f, fs_n=fs_n, fs_f=fs_f, head=head, lean=lean, bob=bob)
    if len(_pc) > 4000: _pc.clear()
    _pc[t] = p
    return p

def man(depth=1.0):
    root = figure(pose, lambda t: (body_x(t), G), scale=S, depth=depth)
    far_foot, near_foot = root.children[0], root.children[3]
    def fpos(ft):
        def p(t):
            X = body_x(t); x, lift, rot, _ = foot_state(ft, X)
            on_rug = 2.0 if x > 562 else 0.0
            return ((x - X) / S, -10 - (lift + on_rug) / S)
        return p
    def frot(ft):
        def r(t):
            X = body_x(t); return foot_state(ft, X)[2]
        return r
    far_foot.pos, far_foot.rot = fpos('f'), frot('f')
    near_foot.pos, near_foot.rot = fpos('n'), frot('n')
    return root

# ============================ KURULUM ============================
def build():
    L = []
    # --- gök ve bulutlar
    L.append(Node(cached('b_sky', _sky), pos=(-120, -40), depth=0.12))
    for i, (x, y, w, h, sp) in enumerate([(850, 470, 220, 84, 10.0), (730, 120, 260, 100, 8.0), (960, 250, 180, 68, 9.0), (1010, 380, 150, 58, 11.0)]):
        c = cached(f'b_cloud{i}', lambda w=w, h=h, i=i: cloud_img(w, h, seed=330 + i))
        L.append(Node(c, pos=(lambda t, x=x, y=y, sp=sp: (x + sp * (t - T0), y)), depth=0.18))
    # --- uzak ve orta tepeler, uzak ağaçlar, çit sırası, çayır
    L.append(Node(cached('b_far', _far), pos=(-200, 552), depth=0.3))
    L.append(Node(cached('b_mid', _mid), pos=(-200, 660), depth=0.5))
    rp = ridge(1500, 70, [(26, 700), (10, 210), (4, 70)], seed=341)       # orta tepe sırtı: ağaçlar sırtın üstünde dursun
    def ridge_y(x): return 660 + float(np.interp(x + 200, [p[0] for p in rp], [p[1] for p in rp]))
    for i, (x, sc) in enumerate([(930, 0.9), (985, 0.7), (1080, 1.0), (40, 0.8), (-60, 1.0), (700, 0.75)]):
        dt = cached(f'b_dtree{i % 3}', lambda i=i: _dtree(360 + i))
        L.append(Node(dt, anchor=(dt.size[0] / 2, dt.size[1]), pos=(x, ridge_y(x) + 9), scale=sc, rot=sway(0.8, 3.1 + i * 0.4, i), depth=0.5))
    L.append(Node(cached('b_meadow', _meadow), pos=(-260, 748), depth=0.8))
    L.append(Node(cached('b_hedge', _hedge), anchor=(0, 90), pos=(-240, 836), depth=0.78))
    # --- ağaç: arka kütle, gövde, kütleler (ayrı salınım)
    names = ['b_canback', 'b_trunk'] + [f'b_mass{i}' for i in range(len(MASSES))]
    TA = asset_group(names, _tree_build)
    def rot_(amp, per, ph):
        return lambda t: amp * math.sin(2 * math.pi * t / per + ph)
    tree_root = Node(None, anchor=PIVOT, pos=PIVOT, rot=rot_(0.32, 4.6, 0.3), depth=0.985)
    tree_root.children.append(put(TA['b_canback']))
    tree_root.children.append(put(TA['b_trunk']))
    for i in range(len(MASSES)):
        img, m = TA[f'b_mass{i}']
        ox_, oy_ = m['o']; ccx, ccy = m['c']
        # her kütle kendi dalının ucunda (alt-merkez yakınında) salınır
        an = (ccx - ox_, ccy - oy_ + MASSES[i][3] * 0.6)
        amp = 0.95 + 0.5 * ((i * 7) % 5) / 4
        mn = Node(img, anchor=an, pos=(ccx, ccy + MASSES[i][3] * 0.6), rot=wind(amp * 1.1, 2.7 + (i % 5) * 0.41, i * 1.3, ccx, g=0.7))
        for k, (mi, sx_, sy_, a_) in enumerate(SPRIGS):
            if mi != i: continue
            sp = cached(f'b_sprig{k % 4}', lambda k=k: _sprig(620 + k * 11))
            mn.children.append(Node(sp, anchor=(6, 8), pos=(sx_ - ox_, sy_ - oy_), rot=sway(4.0, 1.7 + (k % 4) * 0.33, k * 2.1, base=a_)))
        tree_root.children.append(mn)
    L.append(tree_root)
    # --- zemin (ağaç gölgesi, gün lekeleri, yol; aşağıda koyu ve sakin)
    gimg, gm = cached('b_ground', _ground, meta=True)
    L.append(Node(gimg, pos=tuple(gm['o']), depth=1.0))
    # --- zemin otları
    for i, (gx, gy) in enumerate([(100, 1004), (330, 1006), (520, 1010), (930, 1016), (1010, 1008), (1080, 1020), (-60, 1012), (20, 1000), (760, 1004)]):
        g = cached(f'b_gtuft{i % 3}', lambda i=i: _blades(70, 58, n=8, seed=380 + i, base='emerald', sh='petrol', hi=SUNLEAF))
        L.append(Node(g, anchor=(35, 58), pos=(gx, gy + 3), rot=sway(3.0, 2.3 + (i % 4) * 0.35, i * 1.9), depth=1.0))
    dimg, dm = cached('b_dapple', _dapples, meta=True)
    L.append(Node(dimg, pos=(lambda t, o=tuple(dm['o']): (o[0] + 7 * math.sin(2 * math.pi * t / 3.3 + 0.4), o[1] + 1.2 * math.sin(2 * math.pi * t / 2.7))),
                  alpha=(lambda t: 0.8 + 0.2 * math.sin(2 * math.pi * t / 4.1)), depth=1.0))
    # --- seccade
    simg, sm = cached('b_seccade', _seccade, meta=True)
    L.append(Node(cached('b_secsh', lambda: shadow_img(170, 7, dens=0.45, seed=61)), anchor=(178, 11), pos=(714, 1050), depth=1.0))
    L.append(Node(simg, pos=tuple(sm['o']), depth=1.0))
    # --- sepet (ağaç dibinde) ve gölgesi
    BAS_X, BAS_Y = 252, 1013          # taban ortası (dünya)
    L.append(Node(cached('b_bassh', lambda: shadow_img(84, 9, dens=0.6, seed=62)), anchor=(92, 13), pos=(BAS_X + 6, BAS_Y + 1), depth=1.0))
    bas = cached('b_basket', _basket)
    L.append(Node(bas, anchor=(135, 213), pos=(BAS_X, BAS_Y), depth=1.0))
    # --- ağaçtaki elmalar (salınır), ikisi sepete düşer
    hang = cached('b_apple_hang', lambda: _apple(12.5, 640))
    aw, ah = hang.size
    LAND = [(BAS_X - 40, BAS_Y - 98), (BAS_X + 36, BAS_Y - 94)]
    for j, (fx, fy) in enumerate(FRUIT_SPOTS):
        fall = [f for f in FALLERS if f[0] == j]
        if not fall:
            L.append(Node(hang, anchor=(aw / 2, 3), pos=(fx, fy - 26), rot=sway(3.0, 2.2 + j * 0.23, j), depth=0.995))
            continue
        td = fall[0][1]
        lx, ly = LAND[FALLERS.index(fall[0])]
        TF = 0.42
        an = (aw / 2, ah - 12.5 * 1.02 - 4)        # gövde merkezi
        dcs = an[1] - 3                            # sap ucundan merkeze
        def base(t, j=j): return 3.0 * math.sin(2 * math.pi * t / (2.2 + j * 0.23) + j)
        def fr(t, td=td, j=j, base=base):
            if t < td: return base(t)
            if t < td + 0.1: return base(t) + 16 * math.sin((t - td) / 0.1 * math.pi)
            u = clamp((t - td - 0.1) / TF)
            dr = -1 if j == 0 else 1
            if u < 1: return base(td + 0.1) * (1 - u) + dr * 40 * u
            return dr * (40 - 22 * ease(clamp((t - td - 0.1 - TF) / 0.35)))
        def fp(t, fx=fx, fy=fy, td=td, lx=lx, ly=ly, fr=fr):
            sx_, sy_ = fx, fy - 26                 # sap ucu (asılı elmalarla aynı)
            if t < td + 0.1:                       # sapından sallanır
                r = math.radians(fr(t))
                return (sx_ - dcs * math.sin(r), sy_ + dcs * math.cos(r))
            r = math.radians(fr(td + 0.1))
            x0, y0 = sx_ - dcs * math.sin(r), sy_ + dcs * math.cos(r)
            u = clamp((t - td - 0.1) / TF)
            x = lerp(x0, lx, u); y = lerp(y0, ly, u * u)
            if u >= 1:
                v = clamp((t - td - 0.1 - TF) / 0.3)
                y = ly - 8 * math.sin(math.pi * v) * (1 - v)
            return (x, y)
        def fsy(t, td=td):
            v = (t - td - 0.1 - 0.42)
            return 1 - 0.13 * math.sin(math.pi * v / 0.15) if 0 <= v < 0.15 else 1.0
        L.append(Node(hang, anchor=an, pos=fp, rot=fr, sy=fsy, sx=(lambda t, f=fsy: 2 - f(t)), depth=1.0))
    # --- düşen yapraklar (yavaş, döngü)
    leafimg = cached('b_leaf', lambda: _leaf(30, 12, 690))
    for k, (x0, y0, x1, y1, ta, dur) in enumerate([(860, 560, 940, 1012, 7.2, 3.6), (290, 690, 170, 1008, 9.1, 2.9), (120, 640, 50, 1004, 11.6, 3.6)]):
        def lp(t, x0=x0, y0=y0, x1=x1, y1=y1, ta=ta, dur=dur):
            u = clamp((t - ta) / dur)
            return (lerp(x0, x1, u) + 22 * math.sin(2 * math.pi * u * 1.6) * (1 - u * u), lerp(y0, y1, u))
        def lr(t, ta=ta, dur=dur):
            u = clamp((t - ta) / dur)
            return 40 * math.sin(2 * math.pi * u * 1.6 + 0.5) * (1 - u) + (8 if u >= 1 else 0)
        L.append(Node(leafimg, anchor=(17, 10), pos=lp, rot=lr,
                      sy=(lambda t, ta=ta, dur=dur: 1.0 if t >= ta + dur else 0.55 + 0.45 * abs(math.cos(2 * math.pi * clamp((t - ta) / dur) * 1.6))),
                      depth=1.0, visible=(lambda t, ta=ta: t >= ta)))
    # --- ışık tozu (sepet üstü, çok seyrek ve yavaş)
    mote = cached('b_mote', _mote)
    rng = np.random.default_rng(31)
    for k in range(8):
        mx, my = BAS_X - 70 + rng.random() * 150, BAS_Y - 230 + rng.random() * 100
        p1, p2, ph = 2.6 + rng.random() * 1.6, 3.2 + rng.random() * 1.5, rng.random() * 6.28
        L.append(Node(mote, anchor=(6, 6), pos=(lambda t, mx=mx, my=my, p1=p1, ph=ph: (mx + 9 * math.sin(2 * math.pi * t / p1 + ph), my - 6 * (t - T0) + 5 * math.sin(2 * math.pi * t / (p1 * 1.3) + ph * 2))),
                      scale=0.7 + 0.5 * rng.random(), alpha=(lambda t, p2=p2, ph=ph: 0.16 + 0.3 * (0.5 + 0.5 * math.sin(2 * math.pi * t / p2 + ph))), depth=1.0))
    # --- sabah havasında süzülen seyrek polen (orta plan, yavaş, flaşsız)
    for k in range(14):
        mx, my = -40 + rng.random() * 1100, 600 + rng.random() * 380
        p1, p2, ph = 2.8 + rng.random() * 1.8, 3.4 + rng.random() * 1.6, rng.random() * 6.28
        vx = 7 + rng.random() * 6
        L.append(Node(mote, anchor=(6, 6), pos=(lambda t, mx=mx, my=my, p1=p1, ph=ph, vx=vx: (mx + vx * (t - T0) + 8 * math.sin(2 * math.pi * t / p1 + ph), my - 3 * (t - T0) + 6 * math.sin(2 * math.pi * t / (p1 * 1.4) + ph * 2))),
                      scale=0.6 + 0.4 * rng.random(), alpha=(lambda t, p2=p2, ph=ph: 0.2 + 0.3 * (0.5 + 0.5 * math.sin(2 * math.pi * t / p2 + ph))), depth=0.97))
    # --- dalda kuş (sağda, taçtan çıkan ince dal)
    twig = cached('b_twig', _twig)
    BX, BY = 872, 600
    L.append(Node(twig, anchor=(2, 18), pos=(BX - 66, BY + 6), rot=sway(1.0, 3.3, 0.7, base=-4), depth=0.995))
    bb = cached('b_bird_body', lambda: _bird('body')); bh = cached('b_bird_head', lambda: _bird('head')); bt = cached('b_bird_tail', lambda: _bird('tail'))
    def bird_head(t):
        keys = [(7.0, -4), (8.7, 8), (9.9, -6), (11.0, 4), (12.3, -9), (13.5, 3), (15.0, 0)]
        for (ta, a), (tb, b) in zip(keys, keys[1:]):
            if ta <= t < tb:
                return lerp(a, b, ease((t - tb + 0.14) / 0.14)) if t > tb - 0.14 else a
        return 0
    L.append(Node(None, pos=(lambda t: (BX - 28, BY - 43 - 1.0 * abs(math.sin(2 * math.pi * t / 1.9)))), depth=0.995,
                  children=[Node(bt, anchor=(2, 7), pos=(44, 24), rot=lambda t: -12 + 12 * max(0, math.sin(2 * math.pi * (t - 8.3) / 2.7)) ** 8),
                            Node(bb, anchor=(0, 0), pos=(0, 0)),
                            Node(bh, anchor=(20, 24), pos=(16, 14), rot=bird_head)]))
    # --- adam ve gölgesi
    L.append(Node(cached('b_mansh', lambda: shadow_img(74, 7, dens=0.55, seed=63)), anchor=(82, 11), pos=lambda t: (body_x(t) + 4, G + 2), depth=1.0))
    L.append(man(1.0))
    # --- ön plan (sakin, koyu): bantta seyrek alçak ot; altta tümsekler, arkasında uzun ot, önünde çiçek
    rng = np.random.default_rng(14)
    for i in range(8):
        gx = -40 + i * 160 + rng.random() * 70; gy = 1150 + rng.random() * 210
        g = cached(f'b_tuft{i % 3}', lambda i=i: _blades(60, 46, n=5, seed=470 + i, base='leaf2', sh='petrol', hi=None))
        L.append(Node(g, anchor=(30, 46), pos=(gx, gy), rot=sway(2.0, 2.6 + (i % 4) * 0.4, i * 1.7), depth=1.03))
    for i in range(13):
        gx = -420 + i * 165 + rng.random() * 70; gy = 1560 + rng.random() * 90
        g = cached(f'b_fgrass{i % 4}', lambda i=i: _blades(160, 230, n=11, seed=490 + i, base='emerald', sh='leaf2', hi=SUNLEAF))
        L.append(Node(g, anchor=(75, 230), pos=(gx, gy), rot=wind(4.0, 2.4 + (i % 3) * 0.5, i, gx), depth=1.26))
    mo = cached('b_mounds', lambda: _mounds(2300, 760, 1500))
    L.append(Node(mo, anchor=(mo.size[0] / 2, mo.size[1]), pos=(560, 2270), depth=1.28))
    for i in range(7):
        fx = -300 + i * 270 + rng.random() * 90; fy = 1640 + rng.random() * 120
        fl = cached(f'b_flower{i % 3}', lambda i=i: flower_img(26, seed=510 + i, stem_h=120))
        L.append(Node(fl, anchor=(fl.size[0] / 2, fl.size[1]), pos=(fx, fy), rot=wind(5.5, 2.1 + i * 0.3, i, fx), depth=1.3))
    # --- kelebek: alttaki çiçeklerin arasında dolaşır (bandın altında, sakin)
    wing = cached('b_bwing', _bfly_wing); bbody = cached('b_bbody', _bfly_body)
    def bpos(t):
        return (300 + 230 * math.sin(2 * math.pi * t / 8.3 + 0.6) + 50 * math.sin(2 * math.pi * t / 2.3),
                1560 + 55 * math.sin(2 * math.pi * t / 5.1 + 1.0) + 22 * math.sin(2 * math.pi * t / 1.4))
    def bflap(t): return 0.22 + 0.78 * abs(math.cos(2 * math.pi * t / 0.36))
    def btilt(t):
        x0 = bpos(t - 0.05)[0]; x1 = bpos(t + 0.05)[0]
        return clamp((x1 - x0) * 0.6, -18, 18)
    ww, wh = wing.size
    L.append(Node(None, pos=bpos, rot=btilt, depth=1.25, children=[
        Node(wing, anchor=(ww, wh / 2), pos=(0, 0), sx=bflap),
        Node(wing, anchor=(ww, wh / 2), pos=(0, 0), sx=(lambda t: -bflap(t))),
        Node(bbody, anchor=(bbody.size[0] / 2, bbody.size[1] / 2), pos=(0, 0))]))
    return Shot(T0, T1, Camera(cam, ref=REF), L)
