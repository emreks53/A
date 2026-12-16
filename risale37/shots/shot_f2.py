# PLAN F2 (69.5–81.7): "daire-i mümkinat ile beraber esma-i hüsna ve sıfât-ı mukaddesenin dairesine şâmil bir sofra-i nimet
# ve saadet ve lezzet sana fethetmiştir."
# Fikir: gün ışığı, 3/4 kuşbakışı. Çayırın ortasına serilmiş DEV yuvarlak sofra bezi (C'deki bezin aynısı: mercan zemin, krem kenar,
# sade testere dişi şerit); bezin üstünde bütün dünya minyatür olarak serili: tarlalar, bahçeler, nehir, deniz kıyısı, dağlar, kasaba.
# Adam yakın sol kenarda diz çökmüş, sağa (sofraya) bakar; göğsünde iman ışığı (F1'den süreklilik). Kamera yakından geri ve yukarı
# çekilir (yere bakan kuşbakışı; gök/ufuk kadraja hiç girmez), bütün daire görünür. Esma ve sıfatlar okunurken yeni olay yok.
# Sonra dairenin çevresine meyve/ekmek yığınları konur; "fethetmiştir": bezin kenarı dışa açılır, daire genişler.
# Edep: O'nu ima eden ışık, parıltı, hale, madalyon, süslü daire, yazı yok. Bez bir kumaştır (perspektif, kıvrım, gölge, üstünde dünya).
import math, os, json, numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import lib
from engine import Node, Camera, Shot, mT, mS, mR
from scenery import grass_img, flower_img

T0, T1 = 69.5, 81.7

# ------------------------------------------------------------------ zaman çizelgesi
T_PULL = 69.6                       # geri ve yukarı çekiliş (69.6-72.9)
T_PULL_D = 2.8
T_HEAPS = [77.3, 77.6, 77.9, 78.2]  # dairenin çevresine yığınlar
T_OPEN, T_OPEN_D = 80.2, 1.1        # "fethetmiştir": bez kenarı dışa açılır (80.2-81.3)

EVENTS = [
    (69.5, 'cut', 'gün ışığı, 3/4 kuşbakışı: dev sofra bezinin yakın sol kenarında diz çökmüş adam, göğsünde krem ışık; bezin üstünde minyatür dünya'),
    (69.6, 'camera', 'kamera geri ve yukarı (yere bakarak) çekilir: bez açılır gibi yuvarlaklaşır, bütün daire ve dünya görünür (69.6-72.4)'),
    (77.3, 'group', 'dairenin çevresinde meyve ve ekmek yığınları belirir (77.3, 77.6, 77.9, 78.2)'),
    (80.2, 'main', '"fethetmiştir": sofra bezinin kenarı dışa doğru açılır, daire genişler (80.2-81.3)'),
]
SFX = [(69.6, 'whoosh_soft', 0.48), (77.3, 'pop_soft', 0.3), (77.6, 'pop_soft', 0.27), (77.9, 'pop_soft', 0.27),
       (78.2, 'pop_soft', 0.25), (80.2, 'cloth', 0.42), (80.25, 'whoosh_soft', 0.24)]

# ------------------------------------------------------------------ geometri (dünya = geniş an ekranı, yakınlaşma ~1)
PF = 1.4                            # düzlem katmanlarının çizim çözünürlüğü (dünya pikseli başına)
KP = 0.60                           # zemin düzlemi basıklığı (ry/rx) geniş anda
CC = (500.0, 690.0)                 # sofra bezinin merkezi
RC = 430.0                          # sofra bezinin yarıçapı (düzlem birimi)
RW = 0.68 * RC                      # dünya diskinin ortalama yarıçapı
MAN = (205.0, 945.0)                # adamın kökü (diz-kalça tabanı)
REF = MAN
FIG_H = 250.0                       # diz çökmüş adamın boyu (dünya pikseli)
KF = 1.4                            # figür parça çözünürlüğü
FIG_S = FIG_H / 364.0               # figure.py birimi -> dünya

def P2W(u, v):
    """düzlem (u, v) -> dünya (x, y)"""
    return (CC[0] + u, CC[1] + v * KP)

def W2P(x, y):
    return (x - CC[0], (y - CC[1]) / KP)

# ------------------------------------------------------------------ renkler (yerel genişletme)
def col(c): return C[c] if isinstance(c, str) else np.asarray(c, np.float32)
def mix(a, b, k): return col(a) * (1 - k) + col(b) * k
_LOC = dict(madder=hx('#A8473A'), honey=hx('#B9743F'), brass=hx('#D9A441'), date=hx('#6A3A2A'), fig=hx('#7B4A6E'),
            shade=hx('#18594C'))
_LOC['coral_s'] = C['coral'] * 0.62 + _LOC['madder'] * 0.38
_LOC['cream_s'] = C['cream'] * 0.7 + C['sand'] * 0.3
_LOC['mustard_s'] = C['mustard'] * 0.8 + C['wood'] * 0.2
_LOC['olive'] = mix('emerald', 'mustard', 0.48)
_LOC['soil'] = mix('peach', 'wood', 0.42)
_LOC['soil2'] = mix('wood', 'wood2', 0.5)
_LOC['straw'] = mix('sand', 'mustard', 0.45)
_LOC['mtn'] = mix('lav', 'sky', 0.35)
_LOC['mtn2'] = mix('indigo', 'lav', 0.35)
_LOC['sea'] = mix('teal', 'sky', 0.35)
_LOC['sea2'] = mix('teal', 'indigo', 0.35)
_LOC['meadow'] = mix('leaf2', 'emerald', 0.18)
_LOC['haze'] = mix('sky', 'lav', 0.3)
for _k, _v in _LOC.items(): C['f2_' + _k] = _v
def cn(n): return 'f2_' + n

def sway(amp, per, ph=0.0):
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph)

def K(f, k):
    return lambda d, s: f(d, s * k)

# rüzgâr: dünyada sağdan sola ilerleyen yumuşak hamleler (çayır, buğday, ağaçlar, otlar aynı hamleyle)
GUST_V, GUST_L = 205.0, 580.0
GUST_D = (-0.94, 0.34)
def gust_phase(x, y, t):
    """hamle cephesine işaretli uzaklık (dünya px; + önde)"""
    q = x * GUST_D[0] + y * GUST_D[1]
    return (q - GUST_V * (t - T0) + 50000.0) % GUST_L - GUST_L / 2
def gust_prof(d):
    """cephe profili: önde dik, arkada uzun kuyruk (0..1)"""
    return np.where(d > 0, np.exp(-(d / 55.0) ** 2), np.exp(-(d / 150.0) ** 2)) if isinstance(d, np.ndarray) else \
        (math.exp(-(d / 55.0) ** 2) if d > 0 else math.exp(-(d / 150.0) ** 2))
def gust_patch(x, y, t):
    """cephe boyunca yamalı (kesintili) hamle: düz bir ışık şeridi gibi okunmasın"""
    s_ = x * 0.34 + y * 0.94
    k = np.floor((x * GUST_D[0] + y * GUST_D[1] - GUST_V * (t - T0) + 50000.0) / GUST_L) if isinstance(x, np.ndarray) else \
        math.floor((x * GUST_D[0] + y * GUST_D[1] - GUST_V * (t - T0) + 50000.0) / GUST_L)
    sn = np.sin if isinstance(x, np.ndarray) else math.sin
    v = 0.5 + 0.5 * sn(s_ / 83.0 + k * 2.1) * sn(s_ / 37.0 + k * 1.3 + 0.7)
    return smooth(0.25, 0.65, v) if isinstance(x, np.ndarray) else float(smooth(0.25, 0.65, v))
def gust(x, y, t): return gust_prof(gust_phase(x, y, t))

class gs:
    """tane boyu bağlamı: with gs(PF): ... (dünya pikseli başına bir tane)"""
    def __init__(self, g): self.g = g
    def __enter__(self): self.old = lib.GS[0]; lib.GS[0] = self.g
    def __exit__(self, *a): lib.GS[0] = self.old

def stamp(dst, img, x, y, ax=0.5, ay=1.0):
    a = img if isinstance(img, np.ndarray) else np.asarray(img, np.float32) / 255.0
    h, w = a.shape[:2]
    over(dst, a, int(round(x - w * ax)), int(round(y - h * ay)))

def to_arr(img): return np.asarray(img, np.float32) / 255.0

def rim_light(arr, color, width=3.0, dens=0.75, seed=7, dirx=1.0, diry=-0.6):
    """sağ üstten gelen ışığın kenar parlaması (taneli)"""
    A = arr[..., 3]; h, w = A.shape
    Mx = np.float32([[1, 0, -dirx * width], [0, 1, -diry * width]])
    sh = cv2.warpAffine(A, Mx, (w, h), borderValue=0)
    band = cv2.GaussianBlur(np.clip(A - sh, 0, 1), (0, 0), 0.6)
    m = (noise_raw(h, w, seed % 4, seed) < band * dens) & (A > 0.5)
    out = arr.copy(); out[m, :3] = col(color)
    return out

def paint_dens(h, w, base, layers, ox=0, oy=0, soft=0.5):
    """S-033: düz taban + yoğunluk alanlarına göre tane katmanları. layers: [(renk, yoğunluk, tohum)]"""
    out = np.empty((h, w, 3), np.float32); out[:] = col(base)
    for c, dens, sd in layers:
        m = noise(h, w, sd, ox, oy) < dens
        out[m] = col(c)
    if soft: out = cv2.GaussianBlur(out, (0, 0), soft)
    return out

# ------------------------------------------------------------------ çizim motoru (yerel): çeyrek oktav mip ile süzülmüş blit
QO = 2 ** -0.25
def _qmip(node, lvl):
    q = getattr(node, '_qm', None)
    if q is None: q = node._qm = [node.img]
    while len(q) <= lvl:
        f = QO ** len(q); b = q[0]
        q.append(b.resize((max(1, round(b.width * f)), max(1, round(b.height * f))), Image.LANCZOS))
    return q[lvl]

def qblit(canvas, img_node, Mn, a, img=None):
    """engine.blit gibi; küçültmede önceden süzülmüş çeyrek oktav mip kullanır (tane titremesin)"""
    sc = math.sqrt(abs(np.linalg.det(Mn[:2, :2])))
    if sc < 1e-3: return
    lvl = 0
    if sc < 0.995: lvl = max(0, int(math.floor(math.log(sc) / math.log(QO) + 1e-6)))
    if img is None:
        img = _qmip(img_node, lvl); base = img_node.img
    else:
        base = img
        if lvl: img = img.resize((max(1, round(img.width * QO ** lvl)), max(1, round(img.height * QO ** lvl))), Image.LANCZOS)
    fx, fy = base.width / img.width, base.height / img.height
    M2 = Mn @ np.diag([fx, fy, 1.0])
    w, h = img.size
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64).T
    sc_ = M2 @ corners
    x0 = int(math.floor(sc_[0].min())) - 1; x1 = int(math.ceil(sc_[0].max())) + 1
    y0 = int(math.floor(sc_[1].min())) - 1; y1 = int(math.ceil(sc_[1].max())) + 1
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0: return
    Mi = np.linalg.inv(mT(-X0, -Y0) @ M2)
    out = img.transform((X1 - X0, Y1 - Y0), Image.AFFINE, (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2]),
                        resample=Image.BICUBIC)
    if a < 0.999:
        r_, g_, b_, al = out.split()
        al = al.point(lambda v: int(v * a + 0.5))
        out = Image.merge('RGBA', (r_, g_, b_, al))
    if getattr(img_node, 'blend', None) == 'mul':
        base_c = canvas.crop((X0, Y0, X1, Y1))
        arr = np.asarray(base_c, np.float32); o = np.asarray(out, np.float32)
        al_ = o[..., 3:4] / 255.0
        arr[..., :3] = arr[..., :3] * (1 - al_ + al_ * o[..., :3] / 255.0)
        canvas.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA'), (X0, Y0))
    elif getattr(img_node, 'blend', None) == 'add':
        base_c = canvas.crop((X0, Y0, X1, Y1))
        arr = np.asarray(base_c, np.float32); o = np.asarray(out, np.float32)
        arr[..., :3] = np.clip(arr[..., :3] + o[..., :3] * (o[..., 3:4] / 255.0), 0, 255)
        canvas.paste(Image.fromarray(arr.astype(np.uint8), 'RGBA'), (X0, Y0))
    else:
        canvas.alpha_composite(out, (X0, Y0))

def qdraw(canvas, node, M, t, alpha_mul=1.0):
    if node.visible is not None and not node.visible(t): return
    a = node.alpha(t) * alpha_mul
    if a <= 0.002: return
    Mn = M @ node.local(t)
    if abs(np.linalg.det(Mn[:2, :2])) < 1e-8: return
    if node.hook is not None: node.hook(canvas, Mn, t, a)
    if node.img is not None: qblit(canvas, node, Mn, a)
    for c in node.children: qdraw(canvas, c, Mn, t, a)

# ------------------------------------------------------------------ kamera: ekranda adamın kökü + log yakınlaşma; düzlem yükselmesi
def _paths(t):
    """ekranda adamın kökü (sx, sy) ve log yakınlaşma; üç doğrusal yol, kamera yolculuklarıyla hız sürekliliği korunarak harmanlanır"""
    p1 = (345 + 5.0 * (t - T0), 1038.0, math.log(1.95) - 0.03 * (t - T0))
    p2 = (198 - 3.4 * (t - 72.9), 940 + 7.6 * (t - 72.9), math.log(0.98) + 0.025 * (t - 72.9))     # sakin itme (~%2.5/sn)
    p3 = (206 - 3.0 * (t - 81.3), 985.0 + 3.0 * (t - 81.3), math.log(1.105) + 0.015 * (t - 81.3))  # açılışta hafif geri, sonra yine iter
    w1 = cam_curve(t, T_PULL, T_PULL_D, 0.34)
    w2 = cam_curve(t, T_OPEN - 0.05, 1.25, 0.4)
    return [lerp(lerp(a, b, w1), c, w2) for a, b, c in zip(p1, p2, p3)], w1

K_START = 0.30                        # başta alçak bakış (zemin basık), sonra yükselir
def gplane(t):
    """zemin düzleminin dikey ölçeği (boyalı KP'ye göre): kamera yükseldikçe 0.70 -> 1"""
    _, w1 = _paths(t)
    return lerp(K_START / KP, 1.0, w1)

def cam(t):
    (sx, sy, lz), _ = _paths(t)
    z = math.exp(lz)
    return (MAN[0] - (sx - 540) / z, MAN[1] - (sy - 960) / z, z)

def plane_S(t):
    g = gplane(t)
    return mT(MAN[0], MAN[1]) @ mS(1.0, g) @ mT(-MAN[0], -MAN[1])

def ppos(p):
    """düzlemdeki bir taban noktasının (dünya) yükselme uygulanmış konumu: dikey öğeler için"""
    x, y = p
    return lambda t: (x, MAN[1] + (y - MAN[1]) * gplane(t))

class F2Shot(Shot):
    def render(self, t):
        canvas = Image.new('RGBA', (W, H), self.bg + (255,))
        for L in self.layers:
            M = self.cam.mat(t, L.depth)
            if getattr(L, 'plane', False): M = M @ plane_S(t)
            qdraw(canvas, L, M, t)
        return canvas

def PNode(*a, **kw):
    n = Node(*a, **kw); n.plane = True; return n

# ------------------------------------------------------------------ düzlem ızgarası (sprite pikseli -> dünya/düzlem)
def grid(box, pf=PF):
    x0, y0, x1, y1 = box
    w, h = int(round((x1 - x0) * pf)), int(round((y1 - y0) * pf))
    xs = x0 + (np.arange(w, dtype=np.float32) + 0.5) / pf
    ys = y0 + (np.arange(h, dtype=np.float32) + 0.5) / pf
    X, Y = np.meshgrid(xs, ys)
    U = X - CC[0]; V = (Y - CC[1]) / KP
    return X, Y, U, V, w, h

def ell_pts(rfun, box, pf=PF, n=360, cx=0.0, cy=0.0):
    """düzlemde r(θ) eğrisinin sprite pikseli koordinatlarında çokgeni"""
    x0, y0 = box[0], box[1]
    out = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        r = rfun(a)
        x, y = P2W(cx + r * math.cos(a), cy + r * math.sin(a))
        out.append(((x - x0) * pf, (y - y0) * pf))
    return out

def sprite_node(arr_or_img, box, pf=PF, **kw):
    img = arr_or_img if isinstance(arr_or_img, Image.Image) else rgba_img(arr_or_img)
    return PNode(img, anchor=(0, 0), pos=(box[0], box[1]), scale=1.0 / pf, **kw)

# ------------------------------------------------------------------ figür (figure.py / C ile aynı biçim; KF çözünürlükte)
# 2. tur düzeltmeleri: çıplak ayak tabanları 'skin2', el ayrı parça (kısaltma eli basıklaştırmaz)
FIG_NAMES = ['head', 'lap', 'torso', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid']
def _parts_hi(k=KF):
    P_ = {}
    def sheet(w, h): return Sheet(int(w * k), int(h * k))
    s = sheet(120, 132)
    s.shape(K(ellipse(60, 66, 34, 38), k), 'skin', sh='skin2', hi='peach', seed=3, tk=dict(r=14 * k))
    s.shape(K(poly([(90, 60), (99, 74), (91, 78)]), k), 'skin', tone=None, sh='skin2', seed=4)
    s.shape(K(poly(path([((52, 78), (62, 80), (80, 82), (92, 80)), ((92, 80), (95, 92), (90, 106), (74, 110)),
                         ((74, 110), (60, 112), (46, 104), (40, 88)), ((40, 88), (38, 78), (44, 76), (52, 78))])), k),
            'hair', tone=None, sh='deep', sh_rng=(0, 1), seed=5)
    s.shape(K(poly(path([((74, 80), (80, 78), (88, 78), (93, 81)), ((93, 81), (88, 84), (80, 84), (74, 82))])), k), 'hair', tone=None)
    s.shape(K(ellipse(52, 64, 6, 9), k), 'skin2', tone=None)
    s.shape(K(poly(path([((24, 52), (24, 24), (50, 18), (64, 19)), ((64, 19), (84, 20), (98, 30), (97, 54)),
                         ((97, 54), (72, 47), (46, 47), (24, 52))])), k), 'cream', sh='peach', hi='ivory', seed=6, tk=dict(r=10 * k))
    s.shape(K(ellipse(82, 62, 2.6, 3.0), k), 'deep', tone=None)
    P_['head'] = (s.img(), (58 * k, 116 * k))
    s = sheet(270, 300)
    sit = path([((60, 18), (84, 10), (104, 12), (116, 24)),
                ((116, 24), (128, 60), (128, 110), (126, 160)),
                ((126, 160), (150, 186), (200, 200), (232, 222)),
                ((232, 222), (250, 236), (252, 262), (236, 272)),
                ((236, 272), (180, 286), (90, 288), (40, 278)),
                ((40, 278), (26, 262), (34, 220), (42, 180)),
                ((42, 180), (42, 120), (44, 60), (60, 18))])
    s.shape(K(poly(sit), k), 'robe', sh='robe2', sh2='deep', hi='lav', seed=9, tk=dict(r=30 * k), sh_rng=(0.3, 0.9))
    s.shape(K(poly(path([((112, 24), (118, 60), (118, 120), (118, 160)), ((118, 160), (115, 160), (115, 120), (109, 26))])), k), 'robe2', tone=None)
    s.shape(K(poly([(42, 160), (128, 156), (128, 168), (42, 172)]), k), 'teal',
            tone=lambda A, x, y: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='petrol', seed=10)
    # çıplak ayak tabanları (arkada): ten rengi gölgede
    s.shape(K(poly(path([((22, 284), (18, 270), (30, 262), (46, 264)), ((46, 264), (60, 268), (62, 282), (54, 288)),
                         ((54, 288), (40, 290), (26, 290), (22, 284))])), k), 'skin2', tone=None, sh='wood', sh_rng=(0.0, 1.0), gamma=2.2, seed=11)
    full = np.asarray(s.img(), np.float32) / 255.0
    h, w = full.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    belt_top = 160 - 4 * (xx - 42) / 86
    lap_m = smooth(-0.6, 0.6, yy - belt_top)
    ext = 6 + 26 * np.clip((xx - 42) / 90, 0, 1)
    tor_m = 1 - smooth(-0.6, 0.6, yy - belt_top - ext)
    lap = full.copy(); lap[..., 3] *= lap_m
    tor = full.copy(); tor[..., 3] *= tor_m
    P_['lap'] = (rgba_img(lap), (85 * k, 288 * k))
    P_['torso'] = (rgba_img(tor), (82 * k, 166 * k))
    for nm, base, sh in (('near', 'robe', 'robe2'), ('far', 'robe2', 'deep')):
        s = sheet(64, 128)
        s.shape(K(poly(path([((14, 14), (14, 2), (46, 2), (46, 14)), ((46, 14), (48, 60), (46, 100), (44, 116)),
                             ((44, 116), (36, 124), (24, 124), (16, 116)), ((16, 116), (12, 90), (12, 50), (14, 14))])), k),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=11, tk=dict(r=12 * k))
        P_['uarm_' + nm] = (s.img(), (30 * k, 14 * k))
        s = sheet(64, 140)
        s.shape(K(poly(path([((14, 12), (14, 2), (46, 2), (46, 12)), ((46, 12), (47, 50), (46, 86), (44, 96)),
                             ((44, 96), (30, 100), (20, 100), (16, 96)), ((16, 96), (13, 60), (13, 30), (14, 12))])), k),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=12, tk=dict(r=12 * k))
        P_['farm_' + nm] = (s.img(), (30 * k, 10 * k))
        s = sheet(40, 44)
        s.shape(K(ellipse(20, 22, 13, 17), k), 'skin' if nm == 'near' else 'skin2', sh='skin2' if nm == 'near' else 'wood', seed=13, tk=dict(r=6 * k))
        P_['hand_' + nm] = (s.img(), (20 * k, 22 * k))
    s = Sheet(int(16 * k), int(14 * k)); c = (8 * k, 7 * k)
    s.shape(ellipse(c[0], c[1], 4.6 * k, 5.2 * k), 'skin', tone=lambda A, xa, ya: np.full_like(A, 0.62), sh='skin2', hi='peach', seed=3)
    s.shape(poly([(c[0] - 3.2 * k, c[1] + 0.2 * k), (c[0] + 3.0 * k, c[1] - 0.2 * k), (c[0] + 3.0 * k, c[1] + 0.9 * k), (c[0] - 3.2 * k, c[1] + 1.1 * k)]),
            'deep', tone=None)
    P_['lid'] = (s.img(), (8 * k, 7 * k))
    return P_

_PH = None
def parts_hi():
    global _PH
    if _PH is None:
        p = os.path.join(lib.ASSET_DIR, 'f2_fig_meta.json')
        if all(os.path.exists(os.path.join(lib.ASSET_DIR, f'f2_fig_{n}.png')) for n in FIG_NAMES) and os.path.exists(p):
            meta = json.load(open(p))
            _PH = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'f2_fig_{n}.png')).copy(), tuple(meta[n])) for n in FIG_NAMES}
        else:
            P_ = _parts_hi()
            for n in FIG_NAMES: P_[n][0].save(os.path.join(lib.ASSET_DIR, f'f2_fig_{n}.png'))
            json.dump({n: list(P_[n][1]) for n in FIG_NAMES}, open(p, 'w'))
            _PH = P_
    return _PH

# göğüsteki iman ışığı (F1, F2, G ortak tanım; F1'in çizimiyle aynı): kalp hizası, göğsün önü (yakın omzun hemen önü);
# yarıçap figür boyunun ~%11'i (aynı kişi: ayakta boy 438 birim); krem merkez, kenarda sıfır; taneli, ışınsız, parıltısız;
# başa ulaşmaz; nefesle en çok %5 yavaş nabız
HEART = (108.0, 106.0)                # gövde parçası birimi (figure.py) — F1 ile aynı nokta
HEART_FIG_H = 438.0
def _heart_glow(k=KF):
    R = 0.11 * HEART_FIG_H * k
    n = int(R * 2.4 + 8)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2) / R
    dens = np.exp(-(d / 0.52) ** 2) * 0.9 * smooth(1.0, 0.75, d)
    g = (noise_raw(n, n, 1, 2500) < dens).astype(np.float32)
    out = np.zeros((n, n, 4), np.float32); out[..., :3] = C['cream']; out[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.7)
    soft = np.zeros((n, n, 4), np.float32); soft[..., :3] = mix('cream', 'peach', 0.35)
    soft[..., 3] = np.exp(-(d / 0.62) ** 2) * smooth(1.05, 0.8, d)
    return rgba_img(out), rgba_img(soft)

BLINKS = [70.9, 74.1, 76.9, 79.6]
def kneel_figure(pose_fn, pos, depth=1.0, k=KF):
    """diz çökmüş adam (profil, sağa bakar). kök = diz-kalça tabanı."""
    P_ = parts_hi()
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    hip = (82 * k - 85 * k, 166 * k - 288 * k)
    timg, tanc = P_['torso']
    br = lambda t: pose_fn(t).get('breath', 1.0)
    def tnode(img=None, kids=None, **kw):
        return Node(img, anchor=tanc, pos=hip, rot=g('lean'), sy=br, children=kids or [], **kw)
    shoulder = (84 * k, 52 * k)
    def arm(nm, ks, ke, kf):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]; h_img, h_anc = P_['hand_' + nm]
        hand = Node(h_img, anchor=h_anc, pos=(31 * k, 112 * k), sy=lambda t: 1.0 / max(0.2, pose_fn(t).get(kf, 1.0)))
        fa = Node(f_img, anchor=f_anc, pos=(30 * k, 112 * k), rot=g(ke), sy=lambda t: pose_fn(t).get(kf, 1.0), children=[hand])
        return Node(u_img, anchor=u_anc, pos=shoulder, rot=g(ks), children=[fa])
    himg, hanc = P_['head']
    lid, lanc = P_['lid']
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head',
                children=[Node(lid, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))])
    limg, lanc2 = P_['lap']
    lap = Node(limg, anchor=lanc2, pos=(0, 0))
    far = tnode(None, [arm('far', 'sh_f', 'el_f', 'fs_f')])
    torso = tnode(timg, [head])
    near = tnode(None, [arm('near', 'sh_n', 'el_n', 'fs_n')])
    gimg = cached('f2_glow', lambda: _heart_glow()[0]); simg = cached('f2_glowsoft', lambda: _heart_glow()[1])
    gscale = lambda t: 1.0 + 0.035 * math.sin(2 * math.pi * (t - T0) / 3.6)        # nefesle yavaş nabız (≤%5)
    light = tnode(None, [Node(simg, anchor=(simg.width / 2, simg.height / 2), pos=(HEART[0] * k, HEART[1] * k), scale=gscale,
                              alpha=0.22, blend='add'),
                         Node(gimg, anchor=(gimg.width / 2, gimg.height / 2), pos=(HEART[0] * k, HEART[1] * k), scale=gscale)])
    return Node(None, pos=pos, scale=FIG_S / k, depth=depth, children=[far, torso, lap, near, light], name='man')

REST = dict(lean=1.5, sh_n=-12.0, el_n=-20.0, sh_f=-8.0, el_f=-20.0, head=6.0, breath=1.0)
def pose(t):
    p = dict(REST)
    ph = 2 * math.pi * (t - T0) / 3.6
    p['breath'] = 1 + 0.007 * math.sin(ph)
    p['lean'] = 1.5 + 1.4 * math.sin(2 * math.pi * (t - T0) / 6.2 + 0.4)
    # bakış: sofraya doğru (hafif aşağı); daire açılırken başını biraz kaldırıp genişleyen sofraya bakar
    p['head'] = 6.0 + 1.2 * math.sin(2 * math.pi * (t - T0) / 5.3 + 1.0) - 4.0 * ease((t - 80.35) / 0.8) - 0.2 * (p['lean'] - 1.5)
    return p

# ------------------------------------------------------------------ sofra bezi (C'deki _cloth'un dev hâli; aynı oran ve renkler)
def wavf(a, amp=1.0):
    return 1 + amp * (0.006 * math.sin(5 * a + 1.1) + 0.004 * math.sin(11 * a + 0.7) + 0.0025 * math.sin(17 * a + 2.3))

def cloth_box(frac, pad=14):
    rr = RC * frac * 1.02
    return (CC[0] - rr - pad, CC[1] - rr * KP - pad, CC[0] + rr + pad, CC[1] + rr * KP + pad + 6)

def cloth_tone(U, V):
    return np.clip(0.70 + 0.22 * U / RC - 0.13 * V / RC, 0, 1)

CREASES = [(-0.25, 0.90, 7.0), (0.42, 0.86, 6.0), (1.05, 0.88, 8.0), (1.62, 0.9, 6.5), (2.35, 0.86, 7.5), (2.95, 0.9, 6.0),
           (3.55, 0.87, 8.0), (4.25, 0.89, 7.0), (4.9, 0.86, 6.5), (5.55, 0.88, 7.0)]
def _crease_dens(U, V, r_in_lo):
    """kumaş kırışıkları: kenardan içe doğru incelen yumuşak kıvrımlar. (gölge yoğunluğu, ışık yoğunluğu)"""
    r = np.hypot(U, V); th = np.arctan2(V, U)
    dsh = np.zeros_like(U); dhi = np.zeros_like(U)
    for (a0, rin, wd) in CREASES:
        rin = max(rin, r_in_lo)
        da = np.angle(np.exp(1j * (th - a0 - 0.05 * np.sin((r / RC) * 9 + a0))))
        dist = da * r                                       # düzlemde kırışık eksenine yanal uzaklık
        u = np.clip((r / RC - rin) / (1.0 - rin), 0, 1)     # 0 içte, 1 kenarda
        width = wd * (0.25 + 0.75 * u)
        fall = smooth(0.0, 0.35, u)
        dsh += np.exp(-((dist + width * 0.45) / width) ** 2) * fall * (dist < width * 0.2)
        dhi += np.exp(-((dist - width * 0.35) / (width * 0.6)) ** 2) * fall * (dist > -width * 0.1)
    return np.clip(dsh, 0, 1), np.clip(dhi, 0, 1)

def _disk(frac, base, sh, sh2=None, hi=None, wav_amp=1.0, teeth=False, crease=None, seed=0, sh_rng=(0.3, 0.95), dk=0.0):
    box = cloth_box(frac)
    X, Y, U, V, w, h = grid(box)
    A = mask_from(poly(ell_pts(lambda a: RC * frac * wavf(a, wav_amp), box)), h, w)
    t = cloth_tone(U, V) - dk
    with gs(PF):
        lay = grain_paint(A, base, t=t, sh=sh, sh2=sh2, hi=hi, sh_rng=sh_rng, sh2_rng=(0.78, 1.0), hi_rng=(0.86, 1.0), hi_amt=0.4,
                          seed=seed, soft=0.55)
        if teeth:
            n = 80
            def tri(d, s):
                for i in range(n):
                    a0 = 2 * math.pi * i / n + 0.03; a1 = 2 * math.pi * (i + 0.5) / n + 0.03; am = (a0 + a1) / 2
                    def p(a, sc):
                        x, y = P2W(RC * sc * math.cos(a), RC * sc * math.sin(a))
                        return ((x - box[0]) * s * PF, (y - box[1]) * s * PF)
                    d.polygon([p(a0, 0.885), p(a1, 0.885), p(am, 0.94)], fill=255)
            At = mask_from(tri, h, w)
            lt = grain_paint(At, 'f2_coral_s', t=t, sh='f2_madder', sh2='wood2', sh_rng=(0.3, 0.95), sh2_rng=(0.8, 1.0), seed=seed + 5, soft=0.55)
            over(lay, lt, 0, 0)
        if crease is not None:
            dsh, dhi = _crease_dens(U, V, crease[2])
            m = (noise(h, w, seed + 7) < dsh * 0.75) & (A > 0.5)
            lay[m, :3] = col(crease[0])
            m = (noise(h, w, seed + 8) < dhi * 0.45) & (A > 0.5)
            lay[m, :3] = col(crease[1])
    return lay, box

def _cloth_shadow():
    box = cloth_box(1.0, pad=24)
    X, Y, U, V, w, h = grid(box)
    pts = ell_pts(lambda a: RC * wavf(a), box)
    pts = [(x - 5 * PF, y + 6 * PF) for x, y in pts]
    A = mask_from(poly(pts), h, w)
    A = cv2.GaussianBlur(A, (0, 0), 2.0 * PF)
    with gs(PF):
        m = noise(h, w, 3) < A * 0.8
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['deep']; out[..., 3] = m * 0.75 * A
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.5)
    return out, box

def cloth_layers():
    """[(ad, img, box, kesir)] alttan üste"""
    specs = [
        ('rim', lambda: _disk(1.0, 'f2_cream_s', 'sand', 'peach', 'ivory', 1.0, teeth=True, crease=('sand', 'ivory', 0.86), seed=91)),
        ('band', lambda: _disk(0.86, 'f2_coral_s', 'f2_madder', 'wood2', None, 0.6, crease=('f2_madder', 'coral', 0.80), seed=92)),
        ('line', lambda: _disk(0.83, 'f2_mustard_s', 'wood', None, 'gold', 0.45, seed=93)),
        ('field', lambda: _disk(0.80, 'f2_coral_s', 'f2_madder', 'wood2', None, 0.3, seed=94, dk=0.04)),
    ]
    out = []
    for nm, fn in specs:
        img, meta = cached('f2_cloth_' + nm, lambda fn=fn: (lambda r: (rgba_img(r[0]), dict(box=list(r[1]))))(fn()), meta=True)
        out.append((nm, img, tuple(meta['box'])))
    return out

# ------------------------------------------------------------------ çayır (bezin serildiği sakin, koyu zemin)
MEADOW_BOX = (-300.0, -280.0, 1420.0, 2260.0)
def _meadow():
    box = MEADOW_BOX
    X, Y, U, V, w, h = grid(box)
    rng = np.random.default_rng(5)
    # düşük frekanslı dalgalanma (çim yamaları)
    lo = cv2.resize(rng.random((h // 64 + 2, w // 64 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    t = 0.56 + 0.10 * np.clip((X - 500) / 900, -1, 1) - 0.06 * np.clip((Y - 700) / 900, -1, 1)
    t = t + 0.08 * (lo - 0.5) * (1 - smooth(1000, 1150, Y) * smooth(1450, 1350, Y))      # mana bandı bölgesi düz
    t = t - 0.20 * smooth(1500, 2200, Y)                                                   # alta doğru koyulaşır
    # bezin çevresinde hafif koyulaşma (kumaş zemine yapışık, çim dibi gölgesi)
    rr = np.hypot(U, V) / RC
    t = t - 0.07 * np.exp(-((rr - 1.04) / 0.05) ** 2)
    # güneşli yamalar (üstte ve yanlarda; bant bölgesi hariç) ve kenarlara doğru hafif kararma
    band_k = 1 - smooth(980, 1080, Y) * smooth(1460, 1360, Y)
    sun = np.zeros_like(X)
    for (sx_, sy_, r1, r2) in [(840, 150, 260, 150), (120, 300, 220, 130), (1080, 640, 160, 240), (-80, 820, 160, 220), (560, -120, 300, 140)]:
        sun += np.exp(-(((X - sx_) / r1) ** 2 + ((Y - sy_) / r2) ** 2))
    t = t + 0.09 * np.clip(sun, 0, 1) * band_k
    t = t - 0.07 * smooth(380, 640, np.abs(X - 500)) * band_k
    A = np.ones((h, w), np.float32)
    with gs(PF):
        lay = grain_paint(A, 'f2_meadow', t=np.clip(t, 0, 1), sh='petrol', sh2='deep', hi='emerald', sh_rng=(0.22, 0.85),
                          sh2_rng=(0.6, 1.0), hi_rng=(0.78, 1.0), hi_amt=0.45, seed=31, soft=0.5)
        # çim dokusu: eğik kısa saplar (anizotropik tane), bantta çok seyrek
        n1 = noise(h, w, 1, 7, 3)
        k = np.zeros((9, 9), np.float32); cv2.line(k, (3, 8), (5, 0), 1.0, 1); k /= k.sum()
        st = cv2.filter2D(n1, -1, k)
        band = smooth(1020, 1080, Y) * smooth(1420, 1360, Y)
        dens_hi = smooth(0.62, 0.70, st) * (0.55 - 0.45 * band) * (1 - smooth(1600, 2100, Y) * 0.5)
        lay[(noise(h, w, 2, 5, 9) < dens_hi), :3] = mix('emerald', 'f2_meadow', 0.35)
        dens_lo = smooth(0.36, 0.30, st) * (0.6 - 0.4 * band)
        lay[(noise(h, w, 3, 2, 6) < dens_lo), :3] = C['petrol']
    # uzak (üst) bölümde hava perspektifi: serin, hafif açık (gök gibi değil; çayır)
    hz = 0.22 * smooth(380, -250, Y)
    lay[..., :3] = lay[..., :3] * (1 - hz[..., None]) + col('f2_haze') * hz[..., None]
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.35)
    return lay, box

# ------------------------------------------------------------------ minyatür dünya (bezin üstüne serili disk)
SLAB_BOX = (CC[0] - 318, CC[1] - 318 * KP - 12, CC[0] + 318, CC[1] + 318 * KP + 26)
SLAB_TH = 7.0                       # yakın kenarın kalınlığı (dünya pikseli)
def rland(a):
    return RW * (1 + 0.022 * math.sin(3 * a + 1.0) + 0.014 * math.sin(7 * a + 2.0) + 0.008 * math.sin(13 * a + 0.5))
def rland_np(a):
    return RW * (1 + 0.022 * np.sin(3 * a + 1.0) + 0.014 * np.sin(7 * a + 2.0) + 0.008 * np.sin(13 * a + 0.5))

SEA_C = (-150.0, -92.0)
def rsea_np(a):
    return 92 * (1 + 0.13 * np.sin(3 * a + 0.4) + 0.08 * np.sin(5 * a + 2.0) + 0.05 * np.sin(9 * a + 1.0))
TOWN_C = (118.0, -4.0)
RIVER = [(52.0, -226.0), (34.0, -186.0), (58.0, -146.0), (30.0, -104.0), (-8.0, -84.0), (-38.0, -74.0), (-66.0, -80.0)]
RIVER2 = [(168.0, -170.0), (130.0, -150.0), (92.0, -152.0), (60.0, -140.0)]
ROADS = [[(118.0, -4.0), (70.0, 40.0), (10.0, 92.0), (-60.0, 150.0), (-110.0, 205.0)],
         [(118.0, -4.0), (150.0, 70.0), (176.0, 150.0)],
         [(118.0, -4.0), (60.0, -40.0), (10.0, -64.0), (-40.0, -40.0), (-82.0, -16.0)]]
HILLS = [(-40.0, 60.0, 70.0, 0.55), (60.0, 120.0, 60.0, 0.45), (-150.0, 120.0, 55.0, 0.4), (190.0, -60.0, 55.0, 0.5),
         (-10.0, -150.0, 60.0, 0.5), (170.0, 90.0, 45.0, 0.35), (-210.0, 30.0, 40.0, 0.3)]
FTYPE = {   # tür: (taban, gölge, derin gölge, ışık)
    'wheat': ('mustard', 'bread', 'wood', 'gold'),
    'stubble': (cn('straw'), 'bread', 'wood', 'cream'),
    'green': ('emerald', 'leaf2', 'petrol', 'mustard'),
    'olive': (cn('olive'), 'leaf2', 'petrol', 'gold'),
    'plow': (cn('soil'), 'wood', 'wood2', 'peach'),
    'vine': (cn('olive'), 'leaf2', 'petrol', 'gold'),
    'orchard': ('emerald', 'leaf2', 'petrol', 'mustard'),
    'pasture': (mix('emerald', 'mustard', 0.25), 'emerald', 'leaf2', 'gold'),
    'lav': ('lav', 'plum', 'indigo', 'rose'),
    'poppy': ('coral', cn('madder'), 'plum', 'peach'),
    'garden': (cn('soil'), 'leaf2', 'wood2', 'peach'),
    'forest': ('leaf2', 'petrol', 'deep', 'emerald'),
}
POOL = [('wheat', 3.0), ('green', 2.4), ('olive', 2.0), ('plow', 1.4), ('stubble', 0.8), ('vine', 1.0), ('orchard', 1.7),
        ('pasture', 1.1), ('lav', 0.35), ('poppy', 0.22), ('garden', 0.5)]

def catmull(pts, n=12):
    P_ = np.array(pts, np.float32)
    P_ = np.vstack([P_[0] * 2 - P_[1], P_, P_[-1] * 2 - P_[-2]])
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for u in np.linspace(0, 1, n, endpoint=False):
            u2, u3 = u * u, u * u * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(P_[-2])
    return np.array(out, np.float32)

def strip_mask_plane(pts, w0, w1, box, h, w, pf=PF):
    """düzlemde kalınlığı w0->w1 değişen eğri şerit (ırmak/yol) maskesi, sprite pikselinde"""
    C_ = catmull(pts, 16)
    tg = np.gradient(C_, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    u = np.linspace(0, 1, len(C_))[:, None]
    wd = (w0 + (w1 - w0) * u) / 2
    up = C_ + nr * wd; dn = C_ - nr * wd
    def to_px(p):
        x, y = P2W(p[0], p[1]); return ((x - box[0]) * pf, (y - box[1]) * pf)
    poly_pts = [to_px(p) for p in up] + [to_px(p) for p in dn[::-1]]
    return mask_from(poly(poly_pts), h, w), C_

def _crown(r, seed, kind='round', sc=4, lit='mustard'):
    """minik ağaç tacı (üstten 3/4): sc kat çizilip küçültülür. r: dünya pikseli"""
    R = r * PF * sc
    rng = np.random.default_rng(seed)
    w, h = int(R * 2.6 + 6), int(R * 2.5 + 6)
    s = Sheet(w, h); cx, cy = w / 2, R * 1.15 + 3
    if kind == 'round':
        fs = [ellipse(cx, cy, R, R * 0.92)]
        for i in range(4):
            a = rng.random() * 6.28
            fs.append(ellipse(cx + math.cos(a) * R * 0.4, cy + math.sin(a) * R * 0.3, R * 0.62, R * 0.56))
        s.shape(many(*fs), 'emerald', sh='leaf2', sh2='petrol', hi=lit, sh_rng=(0.3, 0.8), sh2_rng=(0.66, 1.0), hi_rng=(0.74, 1),
                hi_amt=0.8, seed=seed, tk=dict(r=R * 0.5, vert=0.3))
    else:   # servi
        pts = path([((cx, cy - R * 1.1), (cx + R * 0.35, cy - R * 0.5), (cx + R * 0.5, cy + R * 0.4), (cx + R * 0.3, cy + R * 0.95)),
                    ((cx + R * 0.3, cy + R * 0.95), (cx, cy + R * 1.05), (cx - R * 0.1, cy + R * 1.05), (cx - R * 0.3, cy + R * 0.95)),
                    ((cx - R * 0.3, cy + R * 0.95), (cx - R * 0.5, cy + R * 0.4), (cx - R * 0.35, cy - R * 0.5), (cx, cy - R * 1.1))])
        s.shape(poly(pts), cn('shade'), sh='petrol', sh2='deep', hi=cn('olive'), sh_rng=(0.3, 0.8), sh2_rng=(0.7, 1.0), hi_rng=(0.7, 1),
                hi_amt=0.85, seed=seed, tk=dict(r=R * 0.35, vert=0.2))
    a = rim_light(s.a, lit, width=max(2.0, R * 0.14), dens=0.7, seed=seed)
    im = rgba_img(a).resize((max(1, round(w / sc)), max(1, round(h / sc))), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0, (cx / sc, cy / sc + R * 0.85 / sc)

_CR = {}
def crown(r, seed, kind='round', lit='mustard'):
    key = (round(r * 2) / 2, seed % 4, kind, lit)
    if key not in _CR: _CR[key] = _crown(key[0], 300 + seed % 4, kind, lit=lit)
    return _CR[key]

def _blob_shadow(rx, ry, dens=0.7, color='petrol', seed=60, alpha=0.8):
    w, h = int(rx * 2 + 6), int(ry * 2 + 6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.clip(1 - (((xx - w / 2) / rx) ** 2 + ((yy - h / 2) / ry) ** 2), 0, 1) ** 0.5
    m = noise_raw(h, w, seed % 4, seed) < A * dens
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = col(color); out[..., 3] = m * alpha
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.5)
    return out

def put_tree(arr, box, u, v, r, seed, kind='round', lit='mustard'):
    """düzlem (u,v) tabanına ağaç; gölge sol alta düşer (ışık sağ üstten)"""
    x, y = P2W(u, v); px, py = (x - box[0]) * PF, (y - box[1]) * PF
    rp = r * PF
    stamp(arr, _blob_shadow(rp * 1.05, rp * 0.55, dens=0.75, seed=seed), px - rp * 0.75, py + rp * 0.1, 0.5, 0.5)
    img, (ax, ay) = crown(r, seed, kind, lit)
    hh, ww = img.shape[:2]
    over(arr, img, int(round(px - ax)), int(round(py - ay)))

def _house(wd, seed, roof='coral', sc=4):
    """3/4 kuşbakışı köy evi: üstten görünen kırma çatı (ışıkta sağ yamaç), önde krem duvar şeridi. wd: dünya pikseli"""
    Wp = wd * PF * sc
    w, h = int(Wp * 1.25 + 8), int(Wp * 1.25 + 8)
    s = Sheet(w, h)
    bx, by = 4, h - 4
    dep = Wp * 0.55                      # çatının derinliği (yukarı doğru, basık)
    wall = Wp * 0.32
    fl, fr = bx, bx + Wp
    s.shape(poly([(fl, by), (fr, by), (fr, by - wall), (fl, by - wall)]), 'cream', tone=lambda A, xa, ya: np.full_like(A, 0.5),
            sh='sand', sh2='peach', sh_rng=(0.2, 0.9), seed=seed)
    s.shape(poly([(fl + Wp * 0.42, by), (fl + Wp * 0.58, by), (fl + Wp * 0.58, by - wall * 0.75), (fl + Wp * 0.42, by - wall * 0.75)]), 'wood2', tone=None)
    s.shape(poly([(fl + Wp * 0.14, by - wall * 0.45), (fl + Wp * 0.28, by - wall * 0.45), (fl + Wp * 0.28, by - wall * 0.8), (fl + Wp * 0.14, by - wall * 0.8)]), 'wood2', tone=None)
    top = by - wall
    ridge_y = top - dep * 0.5
    s.shape(poly([(fl - 2, top + 1), (fr + 2, top + 1), (fr - Wp * 0.18, ridge_y), (fl + Wp * 0.18, ridge_y)]), cn('madder'),
            tone=lambda A, xa, ya: np.full_like(A, 0.55), sh='wood2', sh_rng=(0.3, 1), seed=seed + 1)
    s.shape(poly([(fl + Wp * 0.18, ridge_y), (fr - Wp * 0.18, ridge_y), (fr + 2, top - dep + 1), (fl - 2, top - dep + 1)]), roof,
            tone=lambda A, xa, ya: np.full_like(A, 0.85), sh=cn('madder'), hi='peach', hi_rng=(0.6, 1), hi_amt=0.6, seed=seed + 2)
    s.shape(poly([(fr - Wp * 0.18, ridge_y), (fr + 2, top + 1), (fr + 2, top - dep + 1)]), 'peach', tone=None, sh='coral', sh_rng=(0, 1), gamma=1.5, seed=seed + 3)
    im = s.img().resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0

def _mosque(sc=4):
    """sade kasaba camii (3/4 üstten): kübik gövde, kubbe, ince minare; süs/yazı yok"""
    u = PF * sc
    w, h = int(30 * u), int(44 * u)
    s = Sheet(w, h)
    bx, by = 3 * u, h - 3 * u
    gw, wall, dep = 20 * u, 5 * u, 11 * u
    s.shape(poly([(bx, by), (bx + gw, by), (bx + gw, by - wall), (bx, by - wall)]), 'cream', tone=lambda A, xa, ya: np.full_like(A, 0.5), sh='sand', sh2='peach', seed=71)
    s.shape(poly([(bx, by - wall), (bx + gw, by - wall), (bx + gw, by - wall - dep), (bx, by - wall - dep)]), 'sand', tone=lambda A, xa, ya: np.full_like(A, 0.8), sh='peach', hi='cream', hi_amt=0.5, seed=72)
    dcx, dcy, dr = bx + gw * 0.5, by - wall - dep * 0.5, 7.5 * u
    s.shape(ellipse(dcx, dcy - dr * 0.25, dr, dr * 0.85), 'cream', sh='sand', sh2='peach', hi='ivory', seed=73, tk=dict(r=dr * 0.6), hi_amt=0.7)
    mx = bx + gw + 3 * u
    s.shape(poly([(mx - 1.3 * u, by - 1 * u), (mx + 1.3 * u, by - 1 * u), (mx + 1.2 * u, by - 34 * u), (mx - 1.2 * u, by - 34 * u)]), 'cream',
            tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='sand', sh2='peach', seed=74)
    s.shape(poly([(mx - 2 * u, by - 27 * u), (mx + 2 * u, by - 27 * u), (mx + 2 * u, by - 28.2 * u), (mx - 2 * u, by - 28.2 * u)]), 'sand', tone=None)
    s.shape(poly([(mx - 1.3 * u, by - 34 * u), (mx + 1.3 * u, by - 34 * u), (mx, by - 39 * u)]), 'coral', tone=None, sh=cn('madder'), seed=75)
    im = s.img().resize((w // sc, h // sc), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0, (bx / sc, by / sc)

def _slab():
    box = SLAB_BOX
    X, Y, U, V, w, h = grid(box)
    rng = np.random.default_rng(11)
    th = np.arctan2(V, U); r = np.hypot(U, V)
    Atop = mask_from(poly(ell_pts(rland, box)), h, w)
    land_in = r < rland_np(th) + 2
    # kabartı ve ışık (sağ-uzak üstten)
    Hm = np.zeros((h, w), np.float32)
    for (hx_, hy_, hr, ha) in HILLS:
        Hm += ha * np.exp(-(((U - hx_) / hr) ** 2 + ((V - hy_) / hr) ** 2))
    Hm += 0.9 * smooth(-150, -250, V) * np.exp(-((U - 40) / 210) ** 2)            # dağ eteği
    gu = np.gradient(Hm, axis=1) * PF; gv = np.gradient(Hm, axis=0) * PF * KP
    light = np.clip(gu * 26 - gv * 30, -0.35, 0.35)                               # sağa/uzağa bakan yamaç aydınlık
    # parseller: eğri sınırlı Voronoi; çoğunun içinde yönü kendine özgü şerit tarlalar (havadan bakılan tarım arazisi gibi)
    wu = U + 9 * np.sin(V / 47 + 0.7) + 4 * np.sin(V / 19 + 2.1)
    wv = V + 8 * np.sin(U / 53 + 1.9) + 4 * np.sin(U / 21 + 0.4)
    seeds = []; tries = 0
    while len(seeds) < 64 and tries < 6000:
        tries += 1
        a_ = rng.random() * 2 * math.pi; rr_ = (RW + 25) * math.sqrt(rng.random())
        p_ = (rr_ * math.cos(a_), rr_ * math.sin(a_))
        if all((p_[0] - q[0]) ** 2 + (p_[1] - q[1]) ** 2 > 42 ** 2 for q in seeds): seeds.append(p_)
    best = np.full((h, w), 1e9, np.float32); par = np.zeros((h, w), np.int32)
    for i, (su, sv) in enumerate(seeds):
        d = (wu - su) ** 2 + (wv - sv) ** 2
        m = d < best; best[m] = d[m]; par[m] = i
    npar = len(seeds)
    phi = rng.random(npar) * math.pi
    sw = 11 + rng.random(npar) * 12
    off = rng.random(npar) * 30
    POOLS = {'grain': ['wheat', 'wheat', 'stubble', 'green', 'plow', 'wheat'], 'mixed': ['green', 'olive', 'wheat', 'plow', 'green', 'lav'],
             'garden': ['vine', 'garden', 'green', 'olive'], 'meadow': ['pasture', 'green', 'olive']}
    kind = []
    for i, (su, sv) in enumerate(seeds):
        if sv < -165: kind.append(('single', 'forest'))
        elif math.hypot(su - TOWN_C[0], sv - TOWN_C[1]) < 50: kind.append(('strips', 'garden'))
        elif math.hypot(su - SEA_C[0], sv - SEA_C[1]) < 125: kind.append(('single', ['pasture', 'olive', 'green', 'orchard'][i % 4]))
        else:
            r_ = rng.random()
            if r_ < 0.18: kind.append(('single', ['orchard', 'pasture', 'orchard', 'green', 'forest'][i % 5]))
            elif r_ < 0.55: kind.append(('strips', 'grain'))
            elif r_ < 0.85: kind.append(('strips', 'mixed'))
            else: kind.append(('strips', 'garden'))
    for (u_, v_, ty_) in [(-20, 150, 'orchard'), (40, 175, 'orchard'), (150, 120, 'orchard'), (-150, 230, 'orchard')]:
        i = int(np.argmin([(u_ - a_) ** 2 + (v_ - b_) ** 2 for a_, b_ in seeds])); kind[i] = ('single', ty_)
    phm = phi[par]
    Q = wu * np.cos(phm) + wv * np.sin(phm) + off[par]
    strip = np.floor(Q / sw[par]).astype(np.int32)
    single = np.array([k_[0] == 'single' for k_ in kind])[par]
    cell = par * 1000 + np.where(single, 0, (strip % 997 + 997) % 997)
    uk, inv = np.unique(cell, return_inverse=True); inv = inv.reshape(cell.shape)
    tn = []
    for c_ in uk:
        i = int(c_) // 1000; k_ = kind[i]
        if k_[0] == 'single': tn.append(k_[1])
        else:
            pool_ = POOLS[k_[1]]; tn.append(pool_[rng.integers(0, len(pool_))])
    tn = np.array(tn, dtype=object)
    tmap = tn[inv]
    Ur2 = Q
    jit = np.array([(rng.random() - 0.5) * 0.18 for _ in uk], np.float32)[inv]
    T = np.clip(0.58 + light + jit - 0.05 * np.clip(-V / RW, 0, 1), 0, 1).astype(np.float32)
    out = np.zeros((h, w, 3), np.float32)
    with gs(PF):
        for ti, (ty, (b, s1, s2, hi)) in enumerate(FTYPE.items()):
            m = (tmap == ty)
            if not m.any(): continue
            t2 = T.copy()
            if ty in ('plow', 'vine', 'garden', 'stubble', 'lav', 'orchard'):
                per = {'plow': 3.6, 'vine': 4.8, 'garden': 5.5, 'stubble': 4.4, 'lav': 4.4, 'orchard': 8.0}[ty]
                q2 = wu * np.cos(phm + math.pi / 2) + wv * np.sin(phm + math.pi / 2)
                st = 0.5 + 0.5 * np.sin(q2 / per * 2 * math.pi)
                t2 = T - {'plow': 0.2, 'vine': 0.3, 'garden': 0.26, 'stubble': 0.12, 'lav': 0.3, 'orchard': 0.08}[ty] * (st > 0.55)
            if ty == 'wheat':
                t2 = T + 0.05 * np.sin(Q / 2.2)
            lay = grain_paint(m.astype(np.float32), b, t=np.clip(t2, 0, 1), sh=s1, sh2=s2, hi=hi, sh_rng=(0.42, 0.92), sh2_rng=(0.78, 1.0),
                              hi_rng=(0.78, 1.0), hi_amt=0.6, seed=40 + ti * 3, soft=0.0)
            if ty == 'poppy':
                for ci, (cc_, dd) in enumerate((('coral', 0.2), ('rose', 0.12), ('cream', 0.06))):
                    mm = m & (noise(h, w, ci, 50 + ci) < dd); lay[mm, :3] = C[cc_]
            out[m] = lay[..., :3][m]
        # çitler: parsel sınırı kalın (çalı), şerit sınırı ince (karık)
        pe = np.zeros((h, w), np.float32)
        pe[:, 1:] = np.maximum(pe[:, 1:], (par[:, 1:] != par[:, :-1])); pe[1:, :] = np.maximum(pe[1:, :], (par[1:, :] != par[:-1, :]))
        pe = cv2.dilate(pe, np.ones((2, 2), np.uint8))
        se = np.zeros((h, w), np.float32)
        se[:, 1:] = np.maximum(se[:, 1:], (cell[:, 1:] != cell[:, :-1])); se[1:, :] = np.maximum(se[1:, :], (cell[1:, :] != cell[:-1, :]))
        se = se * (1 - pe)
        out[noise(h, w, 3, 9, 9) < 0.7 * pe] = C['leaf2']
        out[noise(h, w, 2, 4, 4) < 0.22 * pe] = C['petrol']
        out[noise(h, w, 1, 6, 2) < 0.35 * se] = mix('wood', 'leaf2', 0.5)
        edge = pe
        # kasaba zemini
        dtown = np.hypot(U - TOWN_C[0], (V - TOWN_C[1]) * 1.1)
        At = smooth(46, 40, dtown + 4 * np.sin(np.arctan2(V - TOWN_C[1], U - TOWN_C[0]) * 5))
        tl = paint_dens(h, w, 'sand', [('peach', 0.35 + 0.3 * (1 - T), 61), (cn('soil'), 0.18, 62), ('cream', 0.25 * T, 63)], soft=0)
        out = out * (1 - At[..., None]) + tl * At[..., None]
        # deniz (iç körfez) ve kıyı
        ts = np.arctan2(V - SEA_C[1], U - SEA_C[0]); ds = np.hypot(U - SEA_C[0], V - SEA_C[1])
        rs = rsea_np(ts)
        lim = rland_np(th) - r      # kenara uzaklık
        sea_sd = np.minimum(rs - ds, lim - 20)
        beach = smooth(-5.5, -1.5, sea_sd) * (sea_sd < 0.5)
        bl = paint_dens(h, w, 'sand', [('cream', 0.4, 64), ('peach', 0.25, 65)], soft=0)
        out = out * (1 - beach[..., None]) + bl * beach[..., None]
        Asea = smooth(-0.6, 0.6, sea_sd * KP * PF)
        depth = smooth(0, 38, sea_sd)
        sl = paint_dens(h, w, cn('sea'), [(cn('sea2'), 0.15 + 0.75 * depth, 66), ('indigo', 0.35 * smooth(0.5, 1, depth), 67),
                                          ('sky', 0.4 * (1 - depth) * smooth(0, 6, sea_sd), 68), ('cream', 0.5 * smooth(2.5, 0.0, sea_sd), 69)], soft=0)
        out = out * (1 - Asea[..., None]) + sl * Asea[..., None]
        # ada
        di = np.hypot(U + 176, (V + 120) * 1.05)
        Ai = smooth(13, 11, di)
        il = paint_dens(h, w, 'emerald', [('leaf2', 0.4 + 0.4 * smooth(-12, 12, U + 176), 70), ('sand', smooth(9, 12.5, di), 71)], soft=0)
        out = out * (1 - Ai[..., None]) + il * Ai[..., None]
        # ırmaklar
        water = Asea.copy()
        for pts, w0, w1 in ((RIVER, 5.0, 9.0), (RIVER2, 3.0, 5.0)):
            RA, _ = strip_mask_plane(pts, w0, w1, box, h, w)
            bank = np.clip(cv2.dilate(RA, np.ones((3, 3), np.uint8)) - RA, 0, 1)
            out[(noise(h, w, 1, 72, 3) < bank * 0.9)] = C['sand']
            rv = paint_dens(h, w, cn('sea'), [('sky', 0.5, 73), (cn('sea2'), 0.25, 74), ('cream', 0.12, 75)], soft=0)
            out = out * (1 - RA[..., None]) + rv * RA[..., None]
            water = np.maximum(water, RA)
        # yollar
        for pts in ROADS:
            RA, _ = strip_mask_plane(pts, 1.6, 1.3, box, h, w)
            RA = RA * (1 - Asea) * (1 - At)
            rl = paint_dens(h, w, 'sand', [('peach', 0.5, 76), (cn('soil'), 0.3, 77)], soft=0)
            out = out * (1 - RA[..., None] * 0.75) + rl * RA[..., None] * 0.75
    arr = np.dstack([cv2.GaussianBlur(out, (0, 0), 0.4), Atop]).astype(np.float32)
    # ağaçlar: meyve bahçeleri sıra sıra, ormanlar sık, çitlerde tek tük
    placed = []
    for c_ in np.unique(cell[(tmap == 'orchard') & (Atop > 0.95)]):
        ys2, xs2 = np.nonzero((cell == c_) & (Atop > 0.95) & (Asea < 0.1))
        if len(xs2) < 30: continue
        for j in range(0, len(xs2), max(1, len(xs2) // 26)):
            xw, yw = box[0] + xs2[j] / PF, box[1] + ys2[j] / PF
            u, v = W2P(xw, yw)
            if (round(u / 8) + round(v / 7)) % 2: continue
            placed.append((u, v, 3.2 + rng.random() * 0.8, 'round'))
    for c_ in np.unique(cell[(tmap == 'forest') & (Atop > 0.95)]):
        ys2, xs2 = np.nonzero((cell == c_) & (Atop > 0.95) & (Asea < 0.1))
        for j in rng.choice(len(xs2), size=min(len(xs2), 60), replace=False) if len(xs2) else []:
            u, v = W2P(box[0] + xs2[j] / PF, box[1] + ys2[j] / PF)
            placed.append((u, v, 3.4 + rng.random() * 1.4, 'cypress' if rng.random() < 0.35 else 'round'))
    eys, exs = np.nonzero((edge > 0) & (Atop > 0.95) & (Asea < 0.1) & (At < 0.1))
    for j in rng.choice(len(exs), size=min(len(exs), 70), replace=False):
        u, v = W2P(box[0] + exs[j] / PF, box[1] + eys[j] / PF)
        placed.append((u, v, 3.0 + rng.random() * 1.5, 'cypress' if rng.random() < 0.3 else 'round'))
    # kıyı ve ırmak boyu ağaçları
    for k_ in range(18):
        a = rng.random() * 6.28
        rr_ = rsea_np(np.array([a]))[0] + 9 + rng.random() * 6
        u, v = SEA_C[0] + rr_ * math.cos(a), SEA_C[1] + rr_ * math.sin(a)
        if math.hypot(u, v) < rland(math.atan2(v, u)) - 12: placed.append((u, v, 3.0 + rng.random(), 'round'))
    placed = [p for p in placed if math.hypot(p[0] - TOWN_C[0], (p[1] - TOWN_C[1]) * 1.1) > 44]
    # kasaba evleri ve cami
    homes = []
    for k_ in range(60):
        a = rng.random() * 6.28; rr_ = 38 * math.sqrt(rng.random())
        u, v = TOWN_C[0] + rr_ * math.cos(a), TOWN_C[1] + rr_ * math.sin(a) / 1.1
        if all(math.hypot(u - a_, (v - b_) * 1.3) > 10.5 for a_, b_, _ in homes) and math.hypot(u - TOWN_C[0] - 4, v - TOWN_C[1] + 4) > 13:
            homes.append((u, v, 'h'))
    homes.append((TOWN_C[0] - 4, TOWN_C[1] - 2, 'm'))
    things = [(p[1], 't', p) for p in placed] + [(hm[1], 'h', hm) for hm in homes]
    things.sort(key=lambda q: q[0])
    for _, kind, p in things:
        if kind == 't':
            put_tree(arr, box, p[0], p[1], p[2], int(p[0] * 7 + p[1] * 13) % 997, p[3])
        else:
            x, y = P2W(p[0], p[1]); px, py = (x - box[0]) * PF, (y - box[1]) * PF
            if p[2] == 'm':
                img, (ax, ay) = _mosque()
                stamp(arr, _blob_shadow(9 * PF, 4 * PF, dens=0.7, color='petrol', seed=5), px - 4 * PF, py + 1, 0.5, 0.5)
                over(arr, img, int(round(px - ax)), int(round(py - ay)))
            else:
                sd = int(abs(p[0] * 31 + p[1] * 17)) % 5
                img = _HS[sd] if sd in _HS else _HS.setdefault(sd, _house(8.0 + sd * 0.8, 80 + sd, roof='coral' if sd % 3 else cn('madder')))
                stamp(arr, _blob_shadow(6 * PF, 2.6 * PF, dens=0.7, color='petrol', seed=6 + sd), px - 3.5 * PF, py + 1, 0.5, 0.5)
                stamp(arr, img, px, py + 2, 0.5, 1.0)
    # yakın kenar: kalınlık (toprak katmanları) ve kenarda çim dudağı
    TH = int(round(SLAB_TH * PF))
    face = np.zeros_like(Atop)
    for d in range(1, TH + 1):
        face = np.maximum(face, np.roll(Atop, d, axis=0) * (1 - d / (TH + 1.5)) ** 0.15)
    face = np.clip(face - Atop, 0, 1)
    face[:TH + 2] = 0
    yy = np.arange(h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    # yüzde derinlik: üst kenardan uzaklık
    topy = np.zeros(w, np.float32)
    colmax = np.where(Atop.max(0) > 0.5, h - 1 - np.argmax(Atop[::-1] > 0.5, axis=0), 0)
    dd = np.clip((yy - colmax[None, :]) / TH, 0, 1)
    with gs(PF):
        fl = paint_dens(h, w, cn('soil2'), [('wood', 0.5 * (1 - dd) * smooth(-300, 300, U), 80), ('wood2', 0.3 + 0.5 * dd, 81),
                                            ('deep', smooth(0.55, 1.0, dd) * 0.8, 82), ('peach', 0.12 * (dd < 0.35), 83)], soft=0)
    arr[..., :3] = arr[..., :3] * (1 - face[..., None]) + fl * face[..., None]
    arr[..., 3] = np.maximum(Atop, face)
    # kenar dudağı: uzak-sağ kenarda ışık, yakın kenarda koyu çim saçağı
    lip = np.clip(Atop - cv2.erode(Atop, np.ones((3, 3), np.uint8)), 0, 1)
    lit_side = smooth(-0.2, 0.6, (U / RW) * 0.6 - (V / RW) * 0.8)
    with gs(PF):
        arr[(noise(h, w, 2, 84, 1) < lip * lit_side * 0.8), :3] = C['mustard']
        arr[(noise(h, w, 1, 85, 2) < lip * (1 - lit_side) * 0.7), :3] = C['petrol']
    meta = dict(box=list(box))
    np.save(os.path.join(lib.ASSET_DIR, 'f2_water.npy'), (water * Atop).astype(np.float16))
    np.save(os.path.join(lib.ASSET_DIR, 'f2_wheat.npy'), ((tmap == 'wheat') | (tmap == 'stubble')).astype(np.uint8) * (Atop > 0.9))
    return rgba_img(np.clip(arr, 0, 1)), meta
_HS = {}

def _slab_shadow():
    box = SLAB_BOX
    X, Y, U, V, w, h = grid(box)
    pts = [(x - 6 * PF, y + 9 * PF) for x, y in ell_pts(rland, box)]
    A = cv2.GaussianBlur(mask_from(poly(pts), h, w), (0, 0), 3.0 * PF)
    with gs(PF):
        m = noise(h, w, 1, 4, 4) < A * 0.85
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['wood2']; out[..., 3] = m * 0.7 * A
    return rgba_img(out), dict(box=list(box))

# ------------------------------------------------------------------ dağlar (uzak kenarda, dikey öğeler)
PEAKS = [  # (u, v) taban, genişlik, yükseklik (dünya), tohum — solda büyük bir kütle, sağa doğru alçalan sıradağ
    (-150.0, -196.0, 150.0, 92.0, 1), (-62.0, -236.0, 210.0, 156.0, 2), (36.0, -240.0, 170.0, 114.0, 3),
    (118.0, -220.0, 150.0, 82.0, 4), (186.0, -176.0, 120.0, 54.0, 5), (-12.0, -202.0, 150.0, 66.0, 6), (238.0, -112.0, 90.0, 34.0, 7),
]
def _peak(wd, ht, seed):
    """sade dağ: ışıkta sağ yüz (krem/şeftali tane), gölgede sol yüz (çivit), karlı tepe, yeşil etek"""
    rng = np.random.default_rng(seed)
    pf = PF
    w, h = int(wd * pf + 8), int(ht * pf + 8)
    s = Sheet(w, h)
    bx0, bx1, by = 4, w - 4, h - 3
    tx = w * (0.46 + 0.1 * (rng.random() - 0.5)); ty = 4
    def side(x0, y0, x1, y1, bow, n=24, wob=0.0, sd=0):
        out = []
        for i in range(n + 1):
            u = i / n
            x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
            nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) + 1e-6
            off = bow * math.sin(math.pi * u) + wob * math.sin(u * 17 + sd) * math.sin(math.pi * u)
            out.append((x + nx / L * off, y + ny / L * off))
        return out
    left = side(bx0, by, tx, ty, -0.05 * wd * pf, wob=2.2 * pf, sd=seed)
    right = side(tx, ty, bx1, by, -0.04 * wd * pf, wob=2.0 * pf, sd=seed + 3)
    outline = left + right[1:]
    A = mask_from(poly(outline), h, w)
    # sırt çizgisi: tepeden aşağı, hafif sağa kıvrılan
    ridge = [(tx + (w * 0.12) * (u ** 1.3) + 3 * pf * math.sin(u * 7 + seed), ty + (by - ty) * u) for u in np.linspace(0, 1, 40)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rx = np.interp(yy[:, 0], [p[1] for p in ridge], [p[0] for p in ridge])[:, None]
    lit = smooth(-2.0, 2.0, xx - rx)                      # 1: sağ yüz (ışık)
    vert = yy / h
    t = 0.30 + 0.55 * lit - 0.12 * vert * lit + 0.1 * (1 - lit) * (1 - vert)
    with gs(pf):
        lay = grain_paint(A, cn('mtn'), t=np.clip(t, 0, 1), sh=cn('mtn2'), sh2='indigo', hi='peach', sh_rng=(0.35, 0.85),
                          sh2_rng=(0.72, 1.0), hi_rng=(0.7, 1.0), hi_amt=0.6, seed=200 + seed, soft=0.5)
        # kar: tepeden aşağı dalgalı sınır
        snow_y = ty + (by - ty) * (0.30 + 0.06 * math.sin(seed)) + 4 * pf * np.sin(xx / (5 * pf) + seed) + 3 * pf * np.sin(xx / (2.3 * pf))
        As = A * smooth(1.5, -1.5, yy - snow_y)
        sl = grain_paint(As, 'ivory', t=np.clip(0.25 + 0.75 * lit, 0, 1), sh='lav', sh2=cn('mtn2'), sh_rng=(0.3, 0.9), sh2_rng=(0.75, 1.0),
                         seed=210 + seed, soft=0.5)
        over(lay, sl, 0, 0)
        # etek: aşağı doğru serinleşen yeşilimsi gölge taneleri (ormana geçiş)
        foot = smooth(0.55, 0.95, vert)
        m = (noise(h, w, 1, seed, 9) < foot * 0.55) & (A > 0.5)
        lay[m, :3] = mix('petrol', 'f2_mtn2', 0.4)
    lay = rim_light(lay, 'cream', width=2.2 * pf, dens=0.6, seed=seed)
    # taban: dağ gövdesi tane eşiğiyle çözülür (alttaki dünyanın ormanı görünür), önüne bir sıra ağaç
    with gs(pf):
        keep = noise(h, w, 2, seed, 3) < 1 - smooth(0.80, 0.99, vert)
    lay[..., 3] *= keep
    pad = int(9 * pf)
    big = np.zeros((h + pad, w + 2 * pad, 4), np.float32); big[:h, pad:pad + w] = lay
    rng2 = np.random.default_rng(seed + 50)
    xs_ = np.sort(rng2.random(int(wd / 7)) * (w - 2 * pf * 6) + pad + pf * 6)
    for j, x_ in enumerate(xs_):
        r_ = 3.2 + rng2.random() * 1.6
        img, (ax, ay) = crown(r_, seed * 13 + j, 'cypress' if rng2.random() < 0.3 else 'round')
        y_ = h - 1 - rng2.random() * 4 * pf
        stamp(big, _blob_shadow(r_ * pf, r_ * pf * 0.5, dens=0.7, seed=j), x_ - r_ * pf * 0.7, y_ + 1, 0.5, 0.5)
        over(big, img, int(round(x_ - ax)), int(round(y_ - ay)))
    return rgba_img(big)

# ------------------------------------------------------------------ yığınlar (meyve ve ekmek; 77.3'ten itibaren)
def _fruit_dot(s, x, y, r, kind, seed):
    if kind == 'pom':
        s.shape(ellipse(x, y, r, r * 0.95), 'coral', sh=cn('madder'), sh2='plum', hi='cream', sh_rng=(0.3, 0.9), sh2_rng=(0.72, 1),
                hi_rng=(0.84, 1), hi_amt=0.7, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - r * 0.25, y - r * 0.85), (x - r * 0.3, y - r * 1.25), (x, y - r * 1.05), (x + r * 0.3, y - r * 1.25), (x + r * 0.25, y - r * 0.85)]),
                cn('madder'), tone=None)
    elif kind == 'apr':
        s.shape(ellipse(x, y, r, r * 0.92), 'mustard', sh='coral', sh2=cn('madder'), hi='cream', sh_rng=(0.35, 0.95), sh2_rng=(0.8, 1),
                hi_rng=(0.8, 1), hi_amt=0.7, seed=seed, tk=dict(r=r * 0.6))
    elif kind == 'apple':
        s.shape(ellipse(x, y, r, r * 0.9), 'rose', sh='coral', sh2=cn('madder'), hi='cream', sh_rng=(0.3, 0.9), sh2_rng=(0.75, 1),
                hi_rng=(0.8, 1), hi_amt=0.7, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - r * 0.08, y - r * 0.8), (x + r * 0.1, y - r * 0.8), (x + r * 0.2, y - r * 1.2), (x + r * 0.05, y - r * 1.2)]), 'wood2', tone=None)
    elif kind == 'fig':
        s.shape(poly(path([((x, y - r * 1.4), (x + r * 0.4, y - r * 1.0), (x + r * 1.05, y - r * 0.5), (x + r, y)),
                           ((x + r, y), (x + r * 0.9, y + r * 0.85), (x - r * 0.9, y + r * 0.85), (x - r, y)),
                           ((x - r, y), (x - r * 1.05, y - r * 0.5), (x - r * 0.4, y - r * 1.0), (x, y - r * 1.4))])),
                cn('fig'), sh='plum', sh2='deep', hi='lav', sh_rng=(0.3, 0.9), hi_rng=(0.82, 1), hi_amt=0.8, seed=seed, tk=dict(r=r * 0.6))
    elif kind == 'grape':
        for i in range(7):
            a = i * 2.4; rr = r * 0.55 * math.sqrt(i / 7)
            s.shape(ellipse(x + rr * math.cos(a), y + rr * math.sin(a) * 0.8, r * 0.42, r * 0.44), 'lav', sh='plum', sh2='indigo', hi='ivory',
                    sh_rng=(0.2, 0.85), hi_rng=(0.88, 1), hi_amt=0.85, seed=seed + i % 3, tk=dict(r=r * 0.25))
    elif kind == 'date':
        s.shape(ellipse(x, y, r, r * 0.55), cn('date'), sh='wood2', sh2='deep', hi='bread', sh_rng=(0.3, 0.9), hi_rng=(0.8, 1), hi_amt=0.85,
                seed=seed, tk=dict(r=r * 0.4))
    elif kind == 'melon':
        s.shape(ellipse(x, y, r, r * 0.85), cn('olive'), sh='leaf2', sh2='petrol', hi='gold', sh_rng=(0.3, 0.9), hi_rng=(0.8, 1), hi_amt=0.6,
                seed=seed, tk=dict(r=r * 0.6))
        for k_ in (-0.5, 0.0, 0.5):
            s.shape(poly([(x + k_ * r - r * 0.05, y - r * 0.8), (x + k_ * r + r * 0.05, y - r * 0.8), (x + k_ * r * 1.3 + r * 0.05, y + r * 0.8),
                          (x + k_ * r * 1.3 - r * 0.05, y + r * 0.8)]), 'leaf2', tone=None)
    elif kind == 'bread':
        L, Hh = r * 2.3, r * 1.0
        body = path([((x - L / 2, y + Hh * 0.4), (x - L / 2 - 2, y - Hh * 0.2), (x - L * 0.3, y - Hh), (x, y - Hh)),
                     ((x, y - Hh), (x + L * 0.3, y - Hh), (x + L / 2 + 2, y - Hh * 0.2), (x + L / 2, y + Hh * 0.4)),
                     ((x + L / 2, y + Hh * 0.4), (x + L * 0.2, y + Hh * 0.6), (x - L * 0.2, y + Hh * 0.6), (x - L / 2, y + Hh * 0.4))])
        s.shape(poly(body), 'bread', sh='wood', sh2='wood2', hi='sand', sh_rng=(0.3, 0.9), sh2_rng=(0.75, 1), hi_rng=(0.8, 1), hi_amt=0.7,
                seed=seed, tk=dict(r=Hh * 0.6, vert=0.35))
        for k_ in (-0.25, 0.05, 0.33):
            cx_ = x + k_ * L
            s.shape(poly([(cx_ - r * 0.28, y - Hh * 0.45), (cx_ - r * 0.05, y - Hh * 0.88), (cx_ + r * 0.12, y - Hh * 0.85), (cx_ - r * 0.12, y - Hh * 0.4)]),
                    'sand', tone=None, sh='bread', sh_rng=(0, 1), gamma=1.8, seed=seed + 1)

def leaf_poly(cx, cy, L, wdt, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(14):
        u = i / 13; pts.append(((u - 0.5) * L, math.sin(u * math.pi) * wdt * 0.5))
    for i in range(14):
        u = 1 - i / 13; pts.append(((u - 0.5) * L, -math.sin(u * math.pi) * wdt * 0.5))
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]

def _heap(kind, seed):
    """doğal bir yığın: tabanda iki sıra, üstte daralan katlar; boy ve yer hafif düzensiz, arada yaprak, biri yana yuvarlanmış.
    temas gölgesi sol alta. Çapa: taban ortası"""
    pf = PF * 2.0
    rr = {'pom': 6.0, 'bread': 6.2, 'grape': 7.0, 'apr': 5.0, 'fig': 5.2, 'apple': 5.6, 'date': 4.4}[kind] * pf * 1.75
    sp = 2.3 if kind == 'bread' else 1.85
    layers = {'bread': [(3, 0.0, 0.0), (2, 0.9, 0.25)], 'grape': [(3, 0.0, 0.0), (2, 0.85, 0.3), (1, 1.6, 0.5)]}.get(
        kind, [(4, 0.0, 0.0), (3, 0.45, -0.5), (3, 0.95, 0.15), (2, 1.55, 0.0), (1, 2.15, 0.1)])
    wd = rr * 2.5 * 4 + 10 * pf; ht = rr * 5.4 + 8 * pf
    w, h = int(wd), int(ht)
    s = Sheet(w, h)
    cx, by = w / 2, h - 3 * pf
    rng = np.random.default_rng(seed)
    stamp(s.a, _blob_shadow(4 * rr * 1.1, rr * 0.8, dens=0.8, color='wood2', seed=seed, alpha=0.75), cx - rr * 0.7, by - rr * 0.25, 0.5, 0.5)
    items = []
    for li, (n, lift, dx) in enumerate(layers):
        for j in range(n):
            x = cx + (j - (n - 1) / 2 + dx * 0.3) * rr * sp + (rng.random() - 0.5) * rr * 0.35
            y = by - rr * 0.85 - lift * rr * 1.25 + (rng.random() - 0.5) * rr * 0.25
            items.append((y + (0 if lift > 0.3 else rr * 0.4), x, y, rr * (0.9 + 0.18 * rng.random()) * (0.97 - 0.03 * li)))
    if kind != 'bread':     # yana yuvarlanmış bir tane
        items.append((by, cx + rr * 4.3, by - rr * 0.8, rr * 0.92))
    items.sort(key=lambda q: q[0])
    leaves = [] if kind == 'bread' else [(cx - rr * 1.4, by - rr * 2.0, -35), (cx + rr * 1.7, by - rr * 1.7, 25)]
    for k_, (_, x, y, r_) in enumerate(items):
        _fruit_dot(s, x, y, r_, kind, seed * 10 + k_ % 3)
        if k_ == len(items) // 2:
            for (lx, ly, la) in leaves:
                s.shape(poly(leaf_poly(lx, ly, rr * 1.6, rr * 0.7, la)), 'emerald', sh='leaf2', hi='mustard', seed=seed + 7, tk=dict(r=rr * 0.3), hi_amt=0.5)
    a = rim_light(s.a, 'cream', width=1.6 * pf, dens=0.55, seed=seed)
    return rgba_img(a).resize((max(1, round(w / 2.0)), max(1, round(h / 2.0))), Image.LANCZOS)

# yığın yerleri: bezin mercan payında (r ~ 0.72 RC), adamın ve dağların önünü kapatmadan
HEAPS = [  # (açı derece, yarıçap oranı, tür, adım)
    (101.0, 0.725, 'bread', 0), (70.0, 0.73, 'pom', 0),
    (38.0, 0.725, 'grape', 1), (10.0, 0.73, 'apr', 1),
    (-18.0, 0.725, 'fig', 2), (196.0, 0.73, 'apple', 2),
    (-44.0, 0.72, 'date', 3), (219.0, 0.722, 'bread', 3),
]


def _cluster(r, seed, under=0.4, lit=1.0, base='emerald', sh='leaf2', sh2='petrol', hi='mustard'):
    """yaprak kümesi (C'deki _cluster ile aynı dil): kabarık loblar, alt kenarda sarkan yaprak saçağı; ışık sağ üstten"""
    rng = np.random.default_rng(seed)
    pad = int(r * 0.35)
    w, h = int(2 * r + 2 * pad), int(1.6 * r + 2 * pad)
    cx, cy = w / 2, h / 2
    s = Sheet(w, h)
    lobes = [(cx, cy, r * 0.82, r * 0.62)]
    for i in range(9):
        a = rng.random() * 2 * math.pi; rr = r * (0.3 + 0.22 * rng.random())
        lobes.append((cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.36, rr, rr * 0.86))
    whole = mask_from(many(*[ellipse(*l) for l in lobes]), h, w)
    tw = tone_auto(whole, r=r * 0.5, vert=under)
    lobes.sort(key=lambda l: -l[1])
    for j, (bx, by, rx, ry) in enumerate(lobes):
        f = ellipse(bx, by, rx, ry)
        loc = tone_auto(mask_from(f, h, w), r=rx * 0.45)
        s.shape(f, base, tone=(lambda A, xa, ya, loc=loc: np.clip((0.45 * tw + 0.55 * loc) * lit, 0, 1)),
                sh=sh, sh2=sh2, hi=hi, sh_rng=(0.25, 0.75), sh2_rng=(0.62, 0.98), hi_rng=(0.84, 1.0), hi_amt=0.55, seed=seed * 7 + j)
    for i in range(int(r / 4)):
        px = cx + (rng.random() * 2 - 1) * r * 0.95
        col_ = np.nonzero(whole[:, min(w - 1, max(0, int(px)))] > 0.5)[0]
        if len(col_) == 0: continue
        py = col_.max() - 4
        L_ = r * (0.12 + 0.08 * rng.random()); ang = 75 + (rng.random() - 0.5) * 70
        b_ = sh if rng.random() < 0.6 else sh2
        s.shape(poly(leaf_poly(px + math.cos(math.radians(ang)) * L_ * 0.4, py + math.sin(math.radians(ang)) * L_ * 0.4, L_, L_ * 0.42, ang)),
                b_, tone=None, sh=sh2 if b_ == sh else 'deep', sh_rng=(0.0, 1.0), seed=seed + i % 4, gamma=1.6)
    for i in range(int(r / 8)):
        a = math.radians(-80 + rng.random() * 85)
        px, py = cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.62
        if not (0 < px < w and 0 < py < h) or whole[int(py), int(px)] < 0.5: continue
        L_ = r * (0.1 + 0.07 * rng.random()); ang = math.degrees(a) + (rng.random() - 0.5) * 50
        s.shape(poly(leaf_poly(px + math.cos(math.radians(ang)) * L_ * 0.35, py + math.sin(math.radians(ang)) * L_ * 0.35, L_, L_ * 0.42, ang)),
                base, tone=lambda A, xa, ya: np.full_like(A, 0.9), sh=sh, hi=hi, hi_rng=(0.5, 1), hi_amt=0.6, seed=seed + 5 + i % 4)
    return s.img()

def _blades(w, h, n, seed):
    """geniş yapraklı çim öbeği: koyu dip, açık (hardal) uçlar; dipten salınır. çapa (w/2, h)"""
    rng = np.random.default_rng(seed)
    s = Sheet(w, h)
    order = list(range(n)); rng.shuffle(order)
    for i in order:
        bx = w / 2 + (rng.random() - 0.5) * w * 0.4
        lean = (rng.random() - 0.5) * w * 0.8
        bh = h * (0.55 + 0.45 * rng.random()); bw = w * (0.06 + 0.04 * rng.random())
        tip = (bx + lean, h - bh)
        pts = path([((bx - bw, h), (bx - bw * 0.7, h - bh * 0.5), (tip[0] - lean * 0.15, tip[1] + bh * 0.2), tip),
                    (tip, (tip[0] - lean * 0.05, tip[1] + bh * 0.3), (bx + bw * 0.7, h - bh * 0.45), (bx + bw, h))])
        base = ['emerald', 'leaf2', 'teal', 'emerald'][i % 4]
        s.shape(poly(pts), base, tone=lambda A, x0, y0: np.clip(tone_lin(A.shape[0], A.shape[1], (0, 0), (0, A.shape[0])) * 1.05, 0, 1),
                sh='petrol', sh2='deep', hi='mustard', sh_rng=(0.4, 0.95), sh2_rng=(0.8, 1.0), hi_rng=(0.78, 1.0), hi_amt=0.75, seed=seed + i)
    return s.img()

# ------------------------------------------------------------------ çayırdaki ağaçlar (üstten 3/4), ön plan
def _big_crown(r, seed, base='leaf2', lit='emerald', sh='petrol', sh2='deep', hi='mustard', pf=PF):
    """çayır ağacı: loblu taç, ışık sağ üstten, alt-sol gölge; gövde görünmez (üstten)"""
    rng = np.random.default_rng(seed)
    R = r * pf
    w, h = int(R * 2.7 + 8), int(R * 2.5 + 8)
    s = Sheet(w, h); cx, cy = w / 2, h / 2
    lobes = [(cx, cy, R * 0.85, R * 0.75)]
    for i in range(10):
        a = rng.random() * 2 * math.pi; rr = R * (0.3 + 0.2 * rng.random())
        lobes.append((cx + math.cos(a) * R * 0.62, cy + math.sin(a) * R * 0.5, rr, rr * 0.9))
    whole = mask_from(many(*[ellipse(*l) for l in lobes]), h, w)
    tw = tone_auto(whole, r=R * 0.5, vert=0.3)
    lobes.sort(key=lambda l: l[1])
    with gs(pf):
        for j, (bx, by, rx, ry) in enumerate(lobes):
            f = ellipse(bx, by, rx, ry)
            loc = tone_auto(mask_from(f, h, w), r=rx * 0.45)
            s.shape(f, lit, tone=(lambda A, xa, ya, loc=loc: np.clip(0.5 * tw + 0.5 * loc, 0, 1)), sh=base, sh2=sh, hi=hi,
                    sh_rng=(0.25, 0.75), sh2_rng=(0.62, 0.98), hi_rng=(0.84, 1.0), hi_amt=0.5, seed=seed * 7 + j)
    a = rim_light(s.a, hi, width=2.0 * pf, dens=0.5, seed=seed)
    return rgba_img(a)

MTREES = [  # çayırdaki ağaçlar (dünya tabanı), yarıçap, tohum
    (-60.0, 190.0, 70.0, 1), (40.0, 40.0, 52.0, 2), (1010.0, 120.0, 64.0, 3), (1110.0, 330.0, 58.0, 4), (930.0, -40.0, 48.0, 5),
    (-120.0, 520.0, 58.0, 6), (1150.0, 760.0, 62.0, 7), (-150.0, 1000.0, 66.0, 8), (150.0, 230.0, 46.0, 9), (60.0, 400.0, 30.0, 10),
    (-10.0, 700.0, 44.0, 11), (1050.0, 560.0, 46.0, 12), (1030.0, 930.0, 50.0, 13), (860.0, 170.0, 40.0, 14), (260.0, 60.0, 44.0, 15),
]

# ------------------------------------------------------------------ döngüler: dünya-sabit taneli kaplamalar (her karede yeniden rastgele DEĞİL)
def wnoise(k, ox, oy, h, w):
    """dünyaya bağlı tane: sprite ızgarasının tam sayı kökü (ox, oy) üzerinden aynı gürültü"""
    n = lib._NOISE[k % 4]
    ys = (np.arange(h) + oy + 517 * k) % 2048; xs = (np.arange(w) + ox + 1031 * k) % 2048
    return n[np.ix_(ys, xs)]

class _Blend:
    def __init__(self, b): self.blend = b

class SlabFX:
    """dünya diski üstünde: su yüzünde akan ışık çizgileri (deniz, ırmak) ve buğdayda rüzgâr dalgası (tane eşiğiyle)"""
    def __init__(self):
        box = SLAB_BOX
        self.box = box
        X, Y, U, V, w, h = grid(box)
        self.U, self.V = U, V
        self.water = np.load(os.path.join(lib.ASSET_DIR, 'f2_water.npy')).astype(np.float32)
        self.wheat = np.load(os.path.join(lib.ASSET_DIR, 'f2_wheat.npy')).astype(np.float32)
        self.ox, self.oy = int(round(box[0] * PF)), int(round(box[1] * PF))
        self.n1 = wnoise(1, self.ox, self.oy, h, w); self.n2 = wnoise(2, self.ox, self.oy, h, w)
        ys, xs = np.nonzero((self.water > 0.05) | (self.wheat > 0))
        self.bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        self.node = _Blend(None)
    def __call__(self, canvas, Mn, t, a):
        x0, y0, x1, y1 = self.bb
        U = self.U[y0:y1, x0:x1]; V = self.V[y0:y1, x0:x1]
        wat = self.water[y0:y1, x0:x1]; wh = self.wheat[y0:y1, x0:x1]
        n1 = self.n1[y0:y1, x0:x1]; n2 = self.n2[y0:y1, x0:x1]
        # su: eğik, yavaş kayan ince parıltı çizgileri (flaşsız)
        ph = U * 0.21 + V * 0.09 - (t - T0) * 1.35
        lines = (0.5 + 0.5 * np.sin(ph + 0.8 * np.sin(U * 0.05 + 1.3))) ** 14
        dash = smooth(0.35, 0.9, 0.5 + 0.5 * np.sin(U * 0.13 - V * 0.04 + (t - T0) * 0.7))
        dw = wat * lines * dash * 0.4
        # buğday: rüzgâr kuşağı (sağdan sola ilerler, ~5.2 sn'de bir)
        gp = gust_phase(CC[0] + U, CC[1] + V * KP, t)
        band = gust_prof(gp)
        dl = wh * band * 0.5
        dd = wh * np.exp(-((gp - 40) / 14.0) ** 2) * 0.3
        h, w = U.shape
        arr = np.zeros((h, w, 4), np.float32)
        m = n1 < dw; arr[m, :3] = C['ivory']; arr[m, 3] = 0.7
        m2 = n2 < dl; arr[m2, :3] = C['gold']; arr[m2, 3] = 0.9
        m3 = (n1 > 0.6) & ((n1 - 0.6) * 2.5 < dd); arr[m3, :3] = C['bread']; arr[m3, 3] = 0.8
        img = rgba_img(arr)
        qblit(canvas, self.node, Mn @ mT(self.box[0], self.box[1]) @ mS(1 / PF) @ mT(x0, y0), a, img=img)

# ------------------------------------------------------------------ sandallar (denizde ağır ağır)
def _boat(sc=4):
    u = PF * sc
    w, h = int(22 * u), int(20 * u)
    s = Sheet(w, h); cx, by = w / 2, h - 3 * u
    hull = path([((cx - 8 * u, by - 3 * u), (cx - 4 * u, by), (cx + 4 * u, by), (cx + 9 * u, by - 3.5 * u)),
                 ((cx + 9 * u, by - 3.5 * u), (cx + 3 * u, by - 4.5 * u), (cx - 3 * u, by - 4.5 * u), (cx - 8 * u, by - 3 * u))])
    s.shape(poly(hull), 'wood', sh='wood2', hi='honey' if False else 'peach', seed=3, tk=dict(r=2 * u))
    s.shape(poly([(cx - 0.4 * u, by - 4 * u), (cx + 0.4 * u, by - 4 * u), (cx + 0.4 * u, by - 16 * u), (cx - 0.4 * u, by - 16 * u)]), 'wood2', tone=None)
    s.shape(poly([(cx + 0.6 * u, by - 15.5 * u), (cx + 7 * u, by - 5.5 * u), (cx + 0.6 * u, by - 5 * u)]), 'ivory',
            tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.7 + 0.3, sh='sand', seed=4)
    s.shape(poly([(cx - 0.6 * u, by - 14 * u), (cx - 5.5 * u, by - 5.5 * u), (cx - 0.6 * u, by - 5 * u)]), 'cream', tone=None, sh='sand', sh_rng=(0, 1), seed=5)
    im = s.img().resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return im

def _wake(sc=3):
    w, h = int(30 * PF), int(8 * PF)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.clip(1 - ((xx - w) / w) ** 2 - ((yy - h / 2) / (h / 2 * (0.3 + 0.7 * (1 - xx / w)))) ** 2, 0, 1) * (xx / w)
    m = noise_raw(h, w, 1, 7) < d * 0.7
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['ivory']; out[..., 3] = m * 0.7
    return rgba_img(out)

# ------------------------------------------------------------------ ekran -> dünya (ön plan yerleşimi için)
def s2w(d, sx, sy, t):
    cx, cy, z = cam(t)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d
    zd = z ** d
    return (ex + (sx - 540) / zd, ey + (sy - 960) / zd)

def w2s(d, wx, wy, t):
    cx, cy, z = cam(t)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d
    zd = z ** d
    return (540 + zd * (wx - ex), 960 + zd * (wy - ey))

# ------------------------------------------------------------------ "fethetmiştir": bez kenarı dışa açılır
OPEN_SPEC = {'shadow': (0.0, 0.2), 'rim': (0.0, 0.2), 'band': (0.05, 0.195), 'line': (0.08, 0.19), 'field': (0.12, 0.185)}
def open_s(t, key):
    dl, amp = OPEN_SPEC[key]
    x = (t - T_OPEN - dl) / 0.95
    if x <= 0: return 1.0
    return 1.0 + amp * back_out(min(x, 1.0), 1.15)

def _ripple():
    """bezde dışa doğru ilerleyen yumuşak kumaş kıvrımı: yalnız gölge taneleri (ışık/hale gibi okunmasın)"""
    box = cloth_box(1.0, pad=30)
    X, Y, U, V, w, h = grid(box)
    r = np.hypot(U, V) / RC
    lo = np.exp(-((r - 1.0) / 0.016) ** 2)
    out = np.zeros((h, w, 4), np.float32)
    with gs(PF):
        m2 = noise(h, w, 2, 3, 3) < lo * 0.5; out[m2, :3] = C['wood2']; out[m2, 3] = 0.4
    return rgba_img(out), dict(box=list(box))

def ripple_r(t):
    return lerp(0.72, 1.12, ease_out((t - T_OPEN - 0.04) / 0.85))
def ripple_a(t):
    x = (t - T_OPEN - 0.04) / 0.85
    return 0.0 if x <= 0 or x >= 1 else math.sin(math.pi * x) ** 0.8

# ------------------------------------------------------------------ ön plan (alt bölüm; mana bandının DIŞINDA)
T_REF = 76.0
FG_TREES = [(-70.0, 1890.0, 230.0, 1.85, 11), (1150.0, 1800.0, 210.0, 1.75, 12)]
FG_BUSH = [(260.0, 1800.0, 110.0, 1.55, 13), (820.0, 1880.0, 120.0, 1.6, 14), (560.0, 1930.0, 90.0, 1.65, 15)]
FG_TOP = [  # üstte kameraya yakın yaprak kümeleri (ekran x, y @T_REF, yarıçap, derinlik, tohum): sahneyi üstten çerçeveler
    (-60.0, 60.0, 230.0, 2.15, 16), (160.0, -40.0, 200.0, 2.2, 18), (400.0, -110.0, 190.0, 2.25, 20), (650.0, -120.0, 200.0, 2.2, 21),
    (880.0, -50.0, 210.0, 2.2, 19), (1120.0, 50.0, 240.0, 2.15, 17)]

def build():
    L = []
    mimg, mmeta = cached('f2_meadow', lambda: (lambda r: (rgba_img(r[0]), dict(box=list(r[1]))))(_meadow()), meta=True)
    L.append(sprite_node(mimg, mmeta['box']))
    for (x, y, r, sd) in MTREES:
        sh = cached(f'f2_mtsh{sd}', lambda r=r, sd=sd: rgba_img(_blob_shadow(r * PF * 1.15, r * PF * 0.6, dens=0.75, color='deep', seed=sd, alpha=0.7)))
        L.append(PNode(sh, anchor=(sh.width / 2, sh.height / 2), pos=(x - r * 0.55, y + r * 0.35), scale=1 / PF))
    msh = cached('f2_mansh', lambda: rgba_img(_blob_shadow(150 * 1.0, 26, dens=0.7, color='deep', seed=8, alpha=0.65)))
    # sofra bezi (her halka kendi ölçeğiyle açılır)
    sh, smeta = cached('f2_cloth_sh', lambda: (lambda r: (rgba_img(r[0]), dict(box=list(r[1]))))(_cloth_shadow()), meta=True)
    box = smeta['box']
    L.append(PNode(sh, anchor=((CC[0] - box[0]) * PF, (CC[1] - box[1]) * PF), pos=CC, scale=lambda t: open_s(t, 'shadow') / PF))
    for nm, img, box in cloth_layers():
        L.append(PNode(img, anchor=((CC[0] - box[0]) * PF, (CC[1] - box[1]) * PF), pos=CC, scale=lambda t, nm=nm: open_s(t, nm) / PF,
                       name='cloth_' + nm))
    rimg, rmeta = cached('f2_ripple', _ripple, meta=True)
    box = rmeta['box']
    L.append(PNode(rimg, anchor=((CC[0] - box[0]) * PF, (CC[1] - box[1]) * PF), pos=CC, scale=lambda t: ripple_r(t) / PF, alpha=ripple_a,
                   visible=lambda t: T_OPEN < t < T_OPEN + 0.95))
    # adamın gölgesi (sol alta)
    L.append(PNode(msh, anchor=(msh.width / 2, msh.height / 2), pos=(MAN[0] - 6, MAN[1] + 1)))
    # dünya
    ssh, ssm = cached('f2_slab_sh', _slab_shadow, meta=True)
    L.append(sprite_node(ssh, ssm['box']))
    simg, sm = cached('f2_slab', _slab, meta=True)
    L.append(sprite_node(simg, sm['box']))
    L.append(PNode(None, hook=SlabFX()))
    # sandallar (denizde ağır ağır)
    bimg = cached('f2_boat', _boat); wimg = cached('f2_wake', _wake)
    for j, (u, v, amp, per, ph) in enumerate([(-178.0, -58.0, 14.0, 13.0, 0.0), (-122.0, -128.0, 11.0, 11.0, 2.0)]):
        def bpos(t, u=u, v=v, amp=amp, per=per, ph=ph):
            return P2W(u + amp * math.sin(2 * math.pi * (t - T0) / per + ph), v + 3 * math.sin(2 * math.pi * (t - T0) / per * 0.5 + ph))
        def bdir(t, per=per, ph=ph): return 1 if math.cos(2 * math.pi * (t - T0) / per + ph) >= 0 else -1
        L.append(PNode(wimg, anchor=(wimg.width, wimg.height / 2), pos=bpos, scale=1 / PF, sx=lambda t, bdir=bdir: bdir(t),
                       alpha=lambda t, per=per, ph=ph: 0.4 + 0.6 * abs(math.cos(2 * math.pi * (t - T0) / per + ph))))
    # dikey öğeler: tabana göre sıralı (dağlar, sandallar, yığınlar, ağaçlar, adam)
    upr = []
    for j, (u, v, amp, per, ph) in enumerate([(-178.0, -58.0, 14.0, 13.0, 0.0), (-122.0, -128.0, 11.0, 11.0, 2.0)]):
        def bpos2(t, u=u, v=v, amp=amp, per=per, ph=ph):
            x, y = P2W(u + amp * math.sin(2 * math.pi * (t - T0) / per + ph), v + 3 * math.sin(2 * math.pi * (t - T0) / per * 0.5 + ph))
            return ppos((x, y))(t)
        upr.append((P2W(u, v)[1], Node(bimg, anchor=(bimg.width / 2, bimg.height - 3), pos=bpos2, scale=1 / PF,
                                        rot=lambda t, j=j: 2.0 * math.sin(2 * math.pi * t / (2.3 + j * 0.4) + j))))
    for (u, v, wd, ht, sd) in PEAKS:
        img = cached(f'f2_peak{sd}', lambda wd=wd, ht=ht, sd=sd: _peak(wd, ht, sd))
        x, y = P2W(u, v)
        upr.append((y, Node(img, anchor=(img.width / 2, img.height - 3), pos=ppos((x, y)), scale=1 / PF)))
    for i, (ad, fr, kind, step) in enumerate(HEAPS):
        img = cached(f'f2_heap{i}_{kind}', lambda kind=kind, i=i: _heap(kind, 30 + i))
        a_ = math.radians(ad)
        t0 = T_HEAPS[step] + (0.0 if i % 2 == 0 else 0.07)
        def hpos(t, a_=a_, fr=fr):
            rr = RC * fr * open_s(t, 'field')
            return ppos(P2W(rr * math.cos(a_), rr * math.sin(a_)))(t)
        upr.append((P2W(RC * fr * math.cos(a_), RC * fr * math.sin(a_))[1],
                    Node(img, anchor=(img.width / 2, img.height - 2), pos=hpos, scale=lambda t, t0=t0: pop(t, t0, 0.15) / PF)))
    for (x, y, r, sd) in MTREES:
        img = cached(f'f2_mtree{sd}', lambda r=r, sd=sd: _big_crown(r, sd))
        upr.append((y, Node(img, anchor=(img.width / 2, img.height * 0.7), pos=ppos((x, y - r * 0.35 + img.height * 0.2 / PF)), scale=1 / PF,
                            rot=lambda t, x=x, y=y, sd=sd: 0.6 * math.sin(2 * math.pi * t / (3.9 + sd * 0.27) + sd) - 2.6 * gust(x, y, t),
                            sx=lambda t, x=x, y=y: 1.0 + 0.015 * gust(x, y, t))))
    upr.append((MAN[1], kneel_figure(pose, ppos(MAN))))
    upr.sort(key=lambda q: q[0])
    L += [n for _, n in upr]
    # çayır ayrıntıları (zemin düzleminde, bandın altında): başta ve genişte alt bölümü doldurur
    rng0 = np.random.default_rng(33)
    for i in range(46):
        x = -140 + (i % 30) * 46 + rng0.random() * 30; y = 1425 + (i // 30) * 260 + rng0.random() * 260
        g = cached(f'f2_mtuft{i % 4}', lambda i=i: grass_img(70, 90, n=6, seed=700 + i, base='leaf2', sh='petrol', hi='emerald'))
        def wv(t, x=x, y=y, i=i):
            return 2.0 * math.sin(2 * math.pi * t / (2.4 + (i % 4) * 0.3) + i) - 6.0 * gust(x, y, t) + 1.0
        L.append(Node(g, anchor=(35, 90), pos=ppos((x, y)), rot=wv, scale=0.8 + 0.35 * rng0.random()))
    for j, (x, y, r, sd) in enumerate([(70.0, 1720.0, 62.0, 51), (540.0, 1800.0, 70.0, 52), (950.0, 1700.0, 58.0, 53)]):
        bsh = cached(f'f2_pbsh{sd}', lambda r=r, sd=sd: rgba_img(_blob_shadow(r * PF * 1.1, r * PF * 0.5, dens=0.75, color='deep', seed=sd, alpha=0.7)))
        L.append(PNode(bsh, anchor=(bsh.width / 2, bsh.height / 2), pos=(x - r * 0.5, y + r * 0.2), scale=1 / PF))
        img = cached(f'f2_pbush{sd}', lambda r=r, sd=sd: _big_crown(r, sd, base='petrol', lit='leaf2', sh='deep', sh2='deep', hi='emerald'))
        L.append(Node(img, anchor=(img.width / 2, img.height * 0.7), pos=ppos((x, y)), scale=1 / PF,
                      rot=lambda t, x=x, y=y, sd=sd: 0.7 * math.sin(2 * math.pi * t / (3.7 + sd * 0.1) + sd) - 2.0 * gust(x, y, t)))
    for i in range(9):
        x = -60 + i * 150 + rng0.random() * 70; y = 1455 + rng0.random() * 380
        fl = cached(f'f2_mflower{i % 3}', lambda i=i: flower_img(15, seed=120 + i, stem_h=46, base='cream', sh='peach', center='mustard', csh='coral'))
        L.append(Node(fl, anchor=(fl.width / 2, fl.height), pos=ppos((x, y)),
                      rot=lambda t, x=x, y=y, i=i: 3.5 * math.sin(2 * math.pi * t / (2.3 + (i % 3) * 0.4) + i) - 7.0 * gust(x, y, t)))
    # ön plan: ağaç tepeleri, çalılar, sık ot yatağı, çiçekler, kelebekler (alt bölüm; mana bandının DIŞINDA)
    def ground_of(sx, sy): return s2w(1.0, sx, sy, T_REF)
    for (sx, sy, r, d, sd) in FG_TREES + FG_BUSH:
        img = cached(f'f2_fgc{sd}', lambda r=r, sd=sd: _big_crown(r / 1.0, sd + 40, base='petrol', lit='leaf2', sh='deep', sh2='deep', hi='emerald', pf=1.0))
        wx, wy = s2w(d, sx, sy, T_REF); gx, gy = ground_of(sx, sy)
        L.append(Node(img, anchor=(img.width / 2, img.height * 0.75), pos=(wx, wy + img.height * 0.25),
                      rot=lambda t, gx=gx, gy=gy, sd=sd: 0.7 * math.sin(2 * math.pi * t / (3.9 + sd * 0.2) + sd) - 1.6 * gust(gx, gy, t), depth=d))
    # üst köşelerde kameraya yakın ağaç tepeleri (yükselirken yanından geçilen ağaç; derinlik ve paralaks)
    for (sx, sy, r, d, sd) in FG_TOP:
        img = cached(f'f2_canopy{sd}', lambda r=r, sd=sd: _cluster(r, sd + 60, under=0.35, base='emerald', sh='leaf2', sh2='petrol', hi='mustard'))
        wx, wy = s2w(d, sx, sy, T_REF); gx, gy = ground_of(sx, 600.0)
        L.append(Node(img, anchor=(img.width / 2, img.height * 0.25), pos=(wx, wy), depth=d,
                      rot=lambda t, gx=gx, gy=gy, sd=sd: 1.8 * math.sin(2 * math.pi * t / (3.4 + sd * 0.13) + sd) - 5.0 * gust(gx, gy, t)))
    rng = np.random.default_rng(21)
    tufts = []
    for i in range(84):
        sx = -70 + (i % 28) * 44 + rng.random() * 34; sy = 1648 + (i // 28) * 95 + rng.random() * 140
        tufts.append((sy, sx, i))
    tufts.sort()
    for (sy, sx, i) in tufts:
        d = 1.35 + 0.42 * (sy - 1648) / 300
        g = cached(f'f2_blades{i % 6}', lambda i=i: _blades(150, 190, 9, 600 + i * 11))
        wx, wy = s2w(d, sx, sy, T_REF); gx, gy = ground_of(sx, sy)
        def wave(t, gx=gx, gy=gy, i=i):
            return 3.0 * math.sin(2 * math.pi * t / (2.3 + (i % 4) * 0.35) + i) - 11.0 * gust(gx, gy, t) + 2.0
        L.append(Node(g, anchor=(75, 190), pos=(wx, wy), rot=wave, scale=0.8 + 0.3 * rng.random(), depth=d))
    for i, (sx, sy) in enumerate([(120, 1660), (190, 1710), (660, 1640), (985, 1720), (430, 1810)]):
        d = 1.4 + 0.3 * (sy - 1590) / 340
        fl = cached(f'f2_flower{i % 3}', lambda i=i: flower_img(24, seed=90 + i, stem_h=90, base='sand', sh='peach', center='mustard', csh='wood'))
        wx, wy = s2w(d, sx, sy, T_REF); gx, gy = ground_of(sx, sy)
        L.append(Node(fl, anchor=(fl.width / 2, fl.height), pos=(wx, wy), depth=d,
                      rot=lambda t, gx=gx, gy=gy, i=i: 3.5 * math.sin(2 * math.pi * t / (2.1 + (i % 3) * 0.4) + i) - 9.0 * gust(gx, gy, t)))
    bf = [cached('f2_bfly_o', lambda: _butterfly(True)), cached('f2_bfly_c', lambda: _butterfly(False))]
    for k_, (sx0, sy0, per, d) in enumerate([(300.0, 1700.0, 7.4, 1.5), (820.0, 1760.0, 8.6, 1.55)]):
        wx, wy = s2w(d, sx0, sy0, T_REF)
        def bpos(t, wx=wx, wy=wy, per=per, k_=k_):
            a_ = 2 * math.pi * (t - T0) / per + k_ * 2.0
            return (wx + 110 * math.sin(a_) + 22 * math.sin(3.1 * a_), wy - 34 * math.sin(2 * a_ + 0.5) - 10 * math.sin(5.3 * a_))
        for m_, img in enumerate(bf):
            L.append(Node(img, anchor=(img.width / 2, img.height / 2), pos=bpos, scale=0.85, depth=d,
                          rot=lambda t, per=per, k_=k_: 14 * math.cos(2 * math.pi * (t - T0) / per + k_ * 2.0),
                          visible=lambda t, m_=m_, k_=k_: int((t - T0) * 9 + k_ * 0.5) % 2 == m_))
    return F2Shot(T0, T1, Camera(cam, ref=REF), L, bg=(24, 70, 60))

def _butterfly(open_):
    s = Sheet(70, 56); cx, cy = 35, 28
    if open_:
        s.shape(ellipse(cx - 14, cy - 6, 14, 12), 'mustard', sh='coral', hi='cream', seed=90, tk=dict(r=5), hi_amt=0.5)
        s.shape(ellipse(cx + 14, cy - 6, 14, 12), 'mustard', sh='coral', hi='cream', seed=91, tk=dict(r=5), hi_amt=0.5)
        s.shape(ellipse(cx - 10, cy + 8, 9, 8), 'coral', tone=None, sh=cn('madder'), seed=92)
        s.shape(ellipse(cx + 10, cy + 8, 9, 8), 'coral', tone=None, sh=cn('madder'), seed=93)
    else:
        s.shape(poly([(cx, cy), (cx - 6, cy - 20), (cx + 2, cy - 22), (cx + 4, cy)]), 'mustard', tone=None, sh='coral', seed=94)
        s.shape(poly([(cx, cy + 2), (cx - 4, cy + 12), (cx + 3, cy + 12)]), 'coral', tone=None)
    s.shape(ellipse(cx, cy, 2.6, 10), 'deep', tone=None)
    return s.img()
