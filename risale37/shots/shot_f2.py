# PLAN F2 (69.5–81.7): "daire-i mümkinat ile beraber esma-i hüsna ve sıfât-ı mukaddesenin dairesine şâmil bir sofra-i nimet
# ve saadet ve lezzet sana fethetmiştir."
# Fikir: gün ışığı, 3/4 kuşbakışı. Çayırın ortasına serilmiş DEV yuvarlak sofra bezi (C'deki bezin aynısı: mercan zemin, krem kenar,
# sade testere dişi şerit — 44 diş, C'nin oranı; geniş planda dişler düşük kontrastlı şeftali); bezin üstünde bütün dünya minyatür
# olarak serili: tarlalar, bahçeler, ırmak, deniz kıyısı, dağlar, kasaba. Adam yakın sol kenarda diz çökmüş, sağa (sofraya) bakar;
# göğsünde iman ışığı (F1'den süreklilik). Kamera yakından geri ve yukarı çekilir (yere bakan kuşbakışı; gök/ufuk kadraja hiç girmez),
# bütün daire görünür; çekiliş YÖN DEĞİŞTİRMEDEN, yavaşlayarak sonuna kadar sürer (esma ve sıfatlar okunurken itme yok, yön dönüşü yok;
# üst bölümde hiçbir şey ekranda aşağı inmez). Esma ve sıfatlar okunurken yeni olay yok; yalnız döngüler (rüzgâr, su, sandallar, duman).
# Sonra dairenin çevresine meyve/ekmek yığınları konur; "fethetmiştir": bez, adamın dizindeki yakın kenarı sabit kalarak ondan
# uzağa doğru açılır (halkaların eni ve dişlerin boyu sabit; kumaş şişmez, yayılır).
# Edep: O'nu ima eden ışık, parıltı, hale, madalyon, süslü daire, yazı yok. Bez bir kumaştır (perspektif, kıvrım, gölge, üstünde dünya).
import math, os, json, numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import lib
from engine import Node, Camera, Shot, mT, mS, mR

T0, T1 = 69.5, 81.7

# ------------------------------------------------------------------ zaman çizelgesi
T_PULL = 69.6                       # geri ve yukarı çekiliş: çan 69.6–~73, sonra aynı yönde yavaşlayan kuyruk
T_HEAPS = [77.3, 77.6, 77.9, 78.2]  # dairenin çevresine yığınlar
T_OPEN, T_OPEN_D = 80.2, 1.05       # "fethetmiştir": bez adamdan uzağa açılır (80.2-81.25)

EVENTS = [
    (69.5, 'cut', 'gün ışığı, 3/4 kuşbakışı: dev sofra bezinin yakın sol kenarında diz çökmüş adam, göğsünde krem ışık; bezin üstünde minyatür dünya'),
    (69.6, 'camera', 'kamera geri ve yukarı (yere bakarak) çekilir: bez yuvarlaklaşır, bütün daire ve dünya görünür (69.6-~73; '
                     'sonra aynı yönde çok yavaş sürer, yön değişmez)'),
    (77.3, 'group', 'dairenin çevresinde meyve ve ekmek yığınları belirir (77.3, 77.6, 77.9, 78.2)'),
    (80.2, 'main', '"fethetmiştir": sofra bezi adamın önündeki kenarı sabit kalarak ondan uzağa doğru açılır, daire genişler (80.2-81.25)'),
]
SFX = [(69.6, 'whoosh_soft', 0.48), (77.3, 'pop_soft', 0.3), (77.6, 'pop_soft', 0.27), (77.9, 'pop_soft', 0.27),
       (78.2, 'pop_soft', 0.25), (80.2, 'cloth', 0.42), (80.25, 'whoosh_soft', 0.24)]

# ------------------------------------------------------------------ geometri (dünya = geniş an ekranı, yakınlaşma ~1)
PF = 1.4                            # düzlem katmanlarının çizim çözünürlüğü (dünya pikseli başına)
KP = 0.60                           # zemin düzlemi basıklığı (ry/rx) boyandığı hâliyle
CC = (500.0, 690.0)                 # sofra bezinin merkezi
RC = 430.0                          # sofra bezinin yarıçapı (düzlem birimi)
RW = 0.68 * RC                      # dünya diskinin ortalama yarıçapı
MAN = (205.0, 945.0)                # adamın kökü (diz-kalça tabanı)
REF = MAN
FIG_H = 300.0                       # diz çökmüş adamın boyu (dünya pikseli) — 2. tur: adam biraz daha büyük, önde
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
_LOC['stone'] = mix('lav', 'indigo', 0.35); _LOC['stone2'] = mix('lav', 'cream', 0.45)
for _k, _v in _LOC.items(): C['f2_' + _k] = _v
def cn(n): return 'f2_' + n

def sway(amp, per, ph=0.0):
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph)

def K(f, k):
    return lambda d, s: f(d, s * k)

C['f2_tooth'] = mix('peach', 'cream', 0.3); C['f2_tooth_s'] = mix('peach', 'coral', 0.4)
C['f2_wheat_dk'] = mix('bread', 'wood', 0.45)

# rüzgâr: dünyada sağdan sola ve hafifçe UZAĞA (ekranda yukarı) ilerleyen yumuşak hamleler; hiçbir dalga ekranda aşağı akmaz
GUST_V, GUST_L = 205.0, 580.0
GUST_D = (-0.94, -0.34)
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
    s_ = x * 0.34 - y * 0.94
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

# ------------------------------------------------------------------ kamera
# Kamera; adamın kökünün ekrandaki yeri (sx, sy), log yakınlaşma lz ve zemin düzleminin dikey ölçeği g ile tanımlanır. Hepsi hız
# profillerinden sayısal olarak tümlenir (sürekli hız): ana çekiliş 69.6'da başlayan yumuşak bir çan (k=5, tepe ~70.85'te %29/sn,
# hızlanma ~0.3 oranında), ardından AYNI YÖNDE uzun, yavaşlayan kuyruk: esma ve sıfatlar okunurken çekiliş %5→%2.6/sn yavaşlayarak
# sürer; itme ya da yön dönüşü yok. Kuyrukta kamera yükselmeyi de sürdürür (g artar) ve adam ekranda yavaşça yükselir: böylece
# 72.04–77.18 arasında karenin üst bölümündeki hiçbir şey ekranda aşağı inmez (yere bakan kamera gökten uzaklaşır).
K_START = 0.30                        # başta alçak bakış (zemin basık), sonra yükselir
Z0, Z_W = 1.69, 1.05                  # 69.5'teki ve 72.9'daki yakınlaşma
def _bell(t, t0=T_PULL, tp=1.25, k=5.0):
    x = np.clip((t - t0) / tp, 0, None)
    return np.where(x > 0, x ** k * np.exp(k * (1 - x)), 0.0)
def _knots(t, ks):
    a = np.array(ks, np.float64); return np.interp(t, a[:, 0], a[:, 1])
def _open_bump(t):
    x = np.clip((t - T_OPEN) / 1.1, 0, 1); return np.sin(np.pi * x) ** 2
_TS = np.arange(T0 - 0.3, T1 + 0.3, 1 / 1200.0)
def _integ(v):
    out = np.concatenate([[0.0], np.cumsum((v[1:] + v[:-1]) * 0.5 / 1200.0)])
    return out - np.interp(T0, _TS, out)
def _solve(start, target, tail, tt=72.9):
    B = _bell(_TS); iB = _integ(B); it = _integ(tail)
    A = (target - start - np.interp(tt, _TS, it)) / np.interp(tt, _TS, iB)
    return start + A * iB + it
_LZ = _solve(math.log(Z0), math.log(Z_W), -(_knots(_TS, [(69.4, 0.03), (72.9, 0.03), (77.2, 0.02), (81.8, 0.02)]) + 0.02 * _open_bump(_TS)))
_LG = _solve(math.log(K_START / KP), math.log(0.95), _knots(_TS, [(69.4, 0.0), (71.5, 0.01), (72.6, 0.022), (77.2, 0.014), (80.2, 0.008), (81.8, 0.006)]))
_SX = _solve(345.0, 205.0, _knots(_TS, [(69.4, 0.0), (71.5, -2.0), (72.6, -5.0), (77.2, -4.0), (80.2, -3.0), (81.8, -3.0)]))
_SY = _solve(1032.0, 1000.0, _knots(_TS, [(69.4, 0.0), (71.5, -6.0), (72.6, -12.0), (77.2, -6.0), (80.2, -3.0), (81.8, -3.0)]))
_CC_ = {}
def _cam_state(t):
    r = _CC_.get(t)
    if r is None:
        r = (float(np.interp(t, _TS, _SX)), float(np.interp(t, _TS, _SY)), math.exp(float(np.interp(t, _TS, _LZ))),
             math.exp(float(np.interp(t, _TS, _LG))))
        if len(_CC_) > 4000: _CC_.clear()
        _CC_[t] = r
    return r

def gplane(t):
    """zemin düzleminin dikey ölçeği (boyalı KP'ye göre): kamera yükseldikçe 0.5 -> ~1.07"""
    return _cam_state(t)[3]

def cam(t):
    sx, sy, z, _ = _cam_state(t)
    return (MAN[0] - (sx - 540) / z, MAN[1] - (sy - 960) / z, z)

def plane_S(t):
    g = gplane(t)
    return mT(MAN[0], MAN[1]) @ mS(1.0, g) @ mT(-MAN[0], -MAN[1])

def ppos(p):
    """düzlemdeki bir taban noktasının (dünya) yükselme uygulanmış konumu: dikey öğeler için. p sabit ya da t -> (x, y)"""
    if callable(p):
        return lambda t: (lambda q: (q[0], MAN[1] + (q[1] - MAN[1]) * gplane(t)))(p(t))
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

# ------------------------------------------------------------------ "fethetmiştir": bez adamdan uzağa açılır
# Pivot: bezin adama en yakın kenar noktası (adamın dizi). Bezin merkezi C(t) adamdan uzaklaşır, yarıçap dR kadar büyür;
# halkalar (krem kenar + dişler, mercan şerit, hardal çizgi) ENİ SABİT kalarak dR kadar dışa kayar; dünya ve yığınlar kumaşla taşınır.
OPEN_AMT = 0.16
_pu, _pv = MAN[0] - CC[0], (MAN[1] - CC[1]) / KP
PIV_D = (_pu / math.hypot(_pu, _pv), _pv / math.hypot(_pu, _pv))      # merkezden adama (düzlem birim vektörü)
def open_s(t):
    x = (t - T_OPEN) / T_OPEN_D
    if x <= 0: return 1.0
    return 1.0 + OPEN_AMT * back_out(min(x, 1.0), 1.1)
def open_dr(t): return RC * (open_s(t) - 1.0)
def wshift(t):
    """bez merkezinin (ve üstündeki dünyanın) dünya ötelemesi (yükselme öncesi düzlem-dünya)"""
    d = open_dr(t)
    return (-PIV_D[0] * d, -PIV_D[1] * d * KP)
def ccen(t):
    dx, dy = wshift(t); return (CC[0] + dx, CC[1] + dy)
# ------------------------------------------------------------------ düzlem ızgarası (sprite pikseli -> dünya/düzlem)
def grid(box, pf=PF):
    x0, y0, x1, y1 = box
    w, h = int(round((x1 - x0) * pf)), int(round((y1 - y0) * pf))
    xs = x0 + (np.arange(w, dtype=np.float32) + 0.5) / pf
    ys = y0 + (np.arange(h, dtype=np.float32) + 0.5) / pf
    X, Y = np.meshgrid(xs, ys)
    U = X - CC[0]; V = (Y - CC[1]) / KP
    return X, Y, U, V, w, h

def ell_pts(rfun, box, pf=PF, n=720, cx=0.0, cy=0.0):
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

# ------------------------------------------------------------------ figür: KANONİK (figure.build_parts, 3. tur) — aynı kişi
# Doğru kol oranı (üst kol 62, ön kol 50), yeni sakal ve yen; el yenin arkasında. Gün ışığına göre kenar parlaması (ten şeftali, kumaş
# lavanta). Oturuş gövdesi kuşak hizasından ikiye ayrılır: üst gövde kalçadan eğilir ve nefes alır, kucak yerde sabit kalır.
FIG_NAMES = ['head', 'lap', 'torso', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid']
HIP_C = (82.0, 128.0)                 # oturuş gövdesinde kalça/kuşak pivotu (kanonik kuşak y 118–135.5)
def _parts_hi(k=KF):
    import figure as FG
    P0 = FG.build_parts(k=k, rim=('peach', 'lav'))
    P_ = {n: P0[n] for n in ('head', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid')}
    simg, _ = P0['sitbody']
    full = to_arr(simg); h, w = full.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    belt_top = 122 - 4 * (xx - 40) / 92
    lap_m = smooth(-0.6, 0.6, yy - belt_top)
    ext = 5 + 22 * np.clip((xx - 40) / 90, 0, 1)
    tor_m = 1 - smooth(-0.6, 0.6, yy - belt_top - ext)
    lap = full.copy(); lap[..., 3] *= lap_m
    tor = full.copy(); tor[..., 3] *= tor_m
    P_['lap'] = (rgba_img(lap), (85 * k, 288 * k))
    P_['torso'] = (rgba_img(tor), (HIP_C[0] * k, HIP_C[1] * k))
    return P_

_PH = None
def parts_hi():
    global _PH
    if _PH is None:
        p = os.path.join(lib.ASSET_DIR, 'f2_cfig_meta.json')
        if all(os.path.exists(os.path.join(lib.ASSET_DIR, f'f2_cfig_{n}.png')) for n in FIG_NAMES) and os.path.exists(p):
            meta = json.load(open(p))
            _PH = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'f2_cfig_{n}.png')).copy(), tuple(meta[n])) for n in FIG_NAMES}
        else:
            P_ = _parts_hi()
            for n in FIG_NAMES: P_[n][0].save(os.path.join(lib.ASSET_DIR, f'f2_cfig_{n}.png'))
            json.dump({n: list(P_[n][1]) for n in FIG_NAMES}, open(p, 'w'))
            _PH = P_
    return _PH

# göğüsteki iman ışığı (F1, F2, G ortak tanım): kalp hizası, göğsün önü (yakın omzun hemen önü); yarıçap figür boyunun ~%11'i;
# krem merkez, kenarda sıfır; taneli, ışınsız, parıltısız; başa ulaşmaz; nefesle en çok %5 yavaş nabız.
# 2. tur: merkezde yumuşak, DOLU bir krem çekirdek (krem/şeftali; merkezde alfa ~0.85, kenara doğru sıfır) + seyrek, düşük
# kontrastlı krem ve şeftali taneleri:
# lacivert cübbe üstünde beyaz benek ya da sim tozu gibi değil, sıcak krem bir ışık olarak okunur.
HEART = (111.0, 84.0)                 # gövde birimi (kanonik figür): kalp hizası, göğsün önü (yakın omzun hemen önü)
HEART_FIG_H = 438.0
def _heart_glow(k=KF):
    R = 0.11 * HEART_FIG_H * k
    n = int(R * 2.4 + 8)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2) / R
    dens = np.exp(-(d / 0.5) ** 2) * 0.45 * smooth(1.0, 0.72, d)
    g = (noise_raw(n, n, 1, 2500) < dens).astype(np.float32)
    pe = noise_raw(n, n, 2, 2600) < 0.5
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = np.where(pe[..., None], mix('cream', 'peach', 0.55), mix('cream', 'peach', 0.15))
    out[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.8) * 0.7
    soft = np.zeros((n, n, 4), np.float32); soft[..., :3] = mix('cream', 'peach', 0.32)
    soft[..., 3] = (0.6 * np.exp(-(d / 0.36) ** 2) + 0.26 * np.exp(-(d / 0.68) ** 2)) * smooth(1.02, 0.7, d)
    return rgba_img(out), rgba_img(soft)

BLINKS = [70.9, 74.1, 76.9, 79.6]
def kneel_figure(pose_fn, pos, depth=1.0, k=KF):
    """diz çökmüş adam (profil, sağa bakar; kanonik parçalar). kök = diz-kalça tabanı (oturuş gövdesinde (85, 288))."""
    import figure as FG
    P_ = parts_hi()
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    hip = (HIP_C[0] * k - 85 * k, HIP_C[1] * k - 288 * k)
    timg, tanc = P_['torso']
    br = lambda t: pose_fn(t).get('breath', 1.0)
    def tnode(img=None, kids=None, **kw):
        return Node(img, anchor=tanc, pos=hip, rot=g('lean'), sy=br, children=kids or [], **kw)
    shoulder = (FG.SHOULDER[0] * k, FG.SHOULDER[1] * k)
    def arm(nm, ks, ke):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]; h_img, h_anc = P_['hand_' + nm]
        hand = Node(h_img, anchor=h_anc, pos=(FG.WRIST[0] * k, FG.WRIST[1] * k))
        sleeve = Node(f_img, pos=(0, 0))
        fa = Node(None, anchor=f_anc, pos=(FG.ELBOW[0] * k, FG.ELBOW[1] * k), rot=g(ke), children=[hand, sleeve])   # el yenin ARKASINDA
        return Node(u_img, anchor=u_anc, pos=shoulder, rot=g(ks), children=[fa])
    himg, hanc = P_['head']
    lid, lanc = P_['lid']
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head',
                children=[Node(lid, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))])
    limg, lanc2 = P_['lap']
    lap = Node(limg, anchor=lanc2, pos=(0, 0))
    far = tnode(None, [arm('far', 'sh_f', 'el_f')])
    torso = tnode(timg, [head])
    near = tnode(None, [arm('near', 'sh_n', 'el_n')])
    gimg = cached('f2_glow3', lambda: _heart_glow()[0]); simg = cached('f2_glowsoft3', lambda: _heart_glow()[1])
    gscale = lambda t: 1.0 + 0.035 * math.sin(2 * math.pi * (t - T0) / 3.6)        # nefesle yavaş nabız (≤%5)
    light = tnode(None, [Node(simg, anchor=(simg.width / 2, simg.height / 2), pos=(HEART[0] * k, HEART[1] * k), scale=gscale),
                         Node(gimg, anchor=(gimg.width / 2, gimg.height / 2), pos=(HEART[0] * k, HEART[1] * k), scale=gscale)])
    return Node(None, pos=pos, scale=FIG_S / k, depth=depth, children=[far, torso, lap, near, light], name='man')

# dinlenme pozu: kollar dirsekte bükülü, eller uyluğun üstünde dinlenir (boru gibi düz kol değil; dirsek ve yen ağzı okunur)
REST = dict(lean=1.5, sh_n=-10.0, el_n=-40.0, sh_f=-6.0, el_f=-36.0, head=6.0, breath=1.0)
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
    """kumaş kenarının yumuşak dalgası: yalnız düşük frekans (uçlarda kırık/köşe yok)"""
    return 1 + amp * (0.0045 * math.sin(2 * a + 1.1) + 0.0035 * math.sin(3 * a + 0.4) + 0.0015 * math.sin(5 * a + 2.3))
def wavf_np(a, amp=1.0):
    return 1 + amp * (0.0045 * np.sin(2 * a + 1.1) + 0.0035 * np.sin(3 * a + 0.4) + 0.0015 * np.sin(5 * a + 2.3))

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
        dist = da * r
        u = np.clip((r / RC - rin) / (1.0 - rin), 0, 1)
        width = wd * (0.25 + 0.75 * u)
        fall = smooth(0.0, 0.35, u)
        dsh += np.exp(-((dist + width * 0.45) / width) ** 2) * fall * (dist < width * 0.2)
        dhi += np.exp(-((dist - width * 0.35) / (width * 0.6)) ** 2) * fall * (dist > -width * 0.1)
    return np.clip(dsh, 0, 1), np.clip(dhi, 0, 1)

N_TEETH = 44                          # C'deki bezin biçimi: 44 diş, 0.875–0.955
def _disk(frac, base, sh, sh2=None, hi=None, wav_amp=1.0, teeth=False, crease=None, seed=0, sh_rng=(0.3, 0.95), dk=0.0, box=None,
          mask=True):
    box = box or cloth_box(frac)
    X, Y, U, V, w, h = grid(box)
    A = mask_from(poly(ell_pts(lambda a: RC * frac * wavf(a, wav_amp), box)), h, w) if mask else np.ones((h, w), np.float32)
    t = cloth_tone(U, V) - dk
    with gs(PF):
        lay = grain_paint(A, base, t=t, sh=sh, sh2=sh2, hi=hi, sh_rng=sh_rng, sh2_rng=(0.78, 1.0), hi_rng=(0.86, 1.0), hi_amt=0.4,
                          seed=seed, soft=0.55)
        if teeth:
            n = N_TEETH
            def tri(d, s):
                for i in range(n):
                    a0 = 2 * math.pi * i / n + 0.03; a1 = 2 * math.pi * (i + 0.5) / n + 0.03; am = (a0 + a1) / 2
                    def p(a, sc):
                        x, y = P2W(RC * sc * math.cos(a), RC * sc * math.sin(a))
                        return ((x - box[0]) * s * PF, (y - box[1]) * s * PF)
                    d.polygon([p(a0, 0.875), p(a1, 0.875), p(am, 0.955)], fill=255)
            At = mask_from(tri, h, w)
            # geniş planda düşük kontrast: krem üstünde şeftali (gölge yanında mercana döner), parlak mercan rozet gibi okunmasın
            lt = grain_paint(At, 'f2_tooth', t=t, sh='f2_tooth_s', sh2='f2_coral_s', sh_rng=(0.45, 1.0), sh2_rng=(0.85, 1.0), seed=seed + 5, soft=0.55)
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

RING_BOX = cloth_box(1.0)
def _rings():
    """krem kenar (dişli) + mercan şerit + hardal çizgi: tek sprite (açılışta birlikte, eni sabit kayarlar)"""
    box = RING_BOX
    rim, _ = _disk(1.0, 'f2_cream_s', 'sand', 'peach', 'ivory', 1.0, teeth=True, crease=('sand', 'ivory', 0.86), seed=91, box=box)
    band, _ = _disk(0.86, 'f2_coral_s', 'f2_madder', 'wood2', None, 0.6, crease=('f2_madder', 'coral', 0.80), seed=92, box=box)
    line, _ = _disk(0.83, 'f2_mustard_s', 'wood', None, 'gold', 0.45, seed=93, box=box)
    over(rim, band, 0, 0); over(rim, line, 0, 0)
    return rim, box

FIELD_FR = 0.80
def _field_full():
    """mercan iç zemin: açılışta büyüyebilsin diye 1.0 RC'ye kadar boyanır; kenarı her karede maskeyle verilir"""
    box = RING_BOX
    lay, _ = _disk(FIELD_FR, 'f2_coral_s', 'f2_madder', 'wood2', None, 0.3, seed=94, dk=0.04, box=box, mask=False)
    return lay, box

def _ripple():
    """açılan bezde dışa doğru ilerleyen yumuşak kumaş kıvrımı: çarpımlı, geniş ve düşük karşıtlıklı gölge (krem ve mercan üstünde aynı
    kumaşın kıvrımı okunur; kir ya da ışık halkası gibi değil)"""
    box = cloth_box(1.0, pad=40)
    X, Y, U, V, w, h = grid(box)
    r = np.hypot(U, V) / RC; th = np.arctan2(V, U)
    r = r + 0.006 * np.sin(5 * th + 0.7) + 0.004 * np.sin(9 * th)
    lo = np.exp(-(np.clip(r - 1.0, 0, None) / 0.014) ** 2) * (r >= 1.0) + np.exp(-(np.clip(1.0 - r, 0, None) / 0.05) ** 2) * (r < 1.0)
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = mix('bread', 'cream', 0.42)
    with gs(PF):
        g = cv2.GaussianBlur((noise(h, w, 2, 3, 3) < lo).astype(np.float32), (0, 0), 0.7)
    out[..., 3] = np.clip(0.55 * lo + 0.45 * g, 0, 1) * 0.62
    return rgba_img(out), dict(box=list(box))

def ripple_r(t):
    return lerp(0.74, 1.0 + OPEN_AMT * 0.9, ease_out((t - T_OPEN - 0.04) / 0.85))
def ripple_a(t):
    x = (t - T_OPEN - 0.04) / 0.85
    return 0.0 if x <= 0 or x >= 1 else math.sin(math.pi * x) ** 0.8

def _premul(img):
    a = np.asarray(img.convert('RGBA'), np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0
    return a

def _unpremul(a):
    al = a[..., 3:4]
    rgb = a[..., :3] * (255.0 / np.maximum(al, 1e-3))
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 255)]).astype(np.uint8), 'RGBA')

class RingFX:
    """halka sprite'ı (kaynak kutusu box, merkez CC): açılışta merkez C(t)'ye taşınır ve her nokta radyal olarak dR kadar dışa kayar
    (r' = r - dR). Halkaların eni ve dişlerin boyu sabit kalır; tane büyümez. dR=0'da kaynak ile birebir aynı (ızgara hizalı)."""
    def __init__(self, img, box, rmax):
        self.src = _premul(img); self.box = box
        sx0 = (CC[0] - box[0]) * PF; sy0 = (CC[1] - box[1]) * PF          # merkezin kaynak piksel konumu
        nx = int(math.ceil(rmax * PF)); ny = int(math.ceil(rmax * KP * PF))
        # çıktı ızgarası: merkezden -nx..nx piksel, kaynakla aynı kesirli hizada (dR=0'da tamsayı örnekleme)
        self.w, self.h = 2 * nx, 2 * ny
        xs = np.arange(self.w, dtype=np.float32) - nx
        ys = np.arange(self.h, dtype=np.float32) - ny
        # çıktı pikseli j'nin merkezden uzaklığı (dünya): kaynakta merkeze göre aynı tamsayı ofsetli piksel
        self.fx0 = math.floor(sx0) - nx; self.fy0 = math.floor(sy0) - ny      # dR=0'da çıktı (0,0) = kaynak (fx0, fy0)
        U = (xs[None, :] + math.floor(sx0) + 0.5 - sx0) / PF
        Vw = (ys[:, None] + math.floor(sy0) + 0.5 - sy0) / PF
        V = Vw / KP
        self.r = np.hypot(U, V).astype(np.float32)
        rr = np.maximum(self.r, 1e-4)
        self.cs = (U / rr).astype(np.float32); self.sn = (V / rr).astype(np.float32)
        self.node = Node(img)
        self.static = img.crop((self.fx0, self.fy0, self.fx0 + self.w, self.fy0 + self.h))
        self.snode = Node(self.static)
    def image(self, dR):
        if dR <= 1e-4: return self.snode, None
        r2 = np.maximum(self.r - dR, 0.0)
        sx0 = (CC[0] - self.box[0]) * PF; sy0 = (CC[1] - self.box[1]) * PF
        mx = sx0 + r2 * self.cs * PF - 0.5
        my = sy0 + r2 * self.sn * KP * PF - 0.5
        o = cv2.remap(self.src, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        return self.snode, _unpremul(o)
    def origin_world(self, t):
        """çıktı sprite'ının sol üst köşesinin dünya konumu"""
        cx, cy = ccen(t)
        return (cx + (self.fx0 - (CC[0] - self.box[0]) * PF) / PF, cy + (self.fy0 - (CC[1] - self.box[1]) * PF) / PF)
    def hook(self, canvas, Mn, t, a):
        dR = open_dr(t)
        node, img = self.image(dR)
        ox, oy = self.origin_world(t)
        M2 = Mn @ mT(ox, oy) @ mS(1.0 / PF)
        if img is None: qblit(canvas, node, M2, a)
        else: qblit(canvas, _Blend(None), M2, a, img=img)

class FieldFX:
    """mercan iç zemin: bezle birlikte katı öteleme (tane sabit); kenarı (0.80 RC + dR) her karede analitik maskeyle"""
    def __init__(self, arr, box):
        self.rgb = arr[..., :3].copy(); self.A = arr[..., 3].copy(); self.box = box
        X, Y, U, V, w, h = grid(box)
        self.r = np.hypot(U, V).astype(np.float32)
        self.redge = (RC * FIELD_FR * wavf_np(np.arctan2(V, U), 0.3)).astype(np.float32)
        ys, xs = np.nonzero(self.r < RC * (FIELD_FR + OPEN_AMT * 1.1) + 4)
        self.bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        self.static = self._img(0.0); self.snode = Node(self.static)
    def _img(self, dR):
        x0, y0, x1, y1 = self.bb
        al = np.clip((self.redge[y0:y1, x0:x1] + dR - self.r[y0:y1, x0:x1]) * PF + 0.5, 0, 1) * self.A[y0:y1, x0:x1]
        return rgba_img(np.dstack([self.rgb[y0:y1, x0:x1], al]))
    def hook(self, canvas, Mn, t, a):
        dR = open_dr(t)
        dx, dy = wshift(t)
        M2 = Mn @ mT(self.box[0] + dx + self.bb[0] / PF, self.box[1] + dy + self.bb[1] / PF) @ mS(1.0 / PF)
        if dR <= 1e-4: qblit(canvas, self.snode, M2, a)
        else: qblit(canvas, _Blend(None), M2, a, img=self._img(dR))

def _shade_variant(arr, k=0.80, dens=0.62, seed=21):
    """kumaşın kıvrım gölgesindeki hâli: aynı sprite, taneyle koyulaşmış (rüzgâr kıvrımı bununla karışır)"""
    out = arr.copy(); h, w = arr.shape[:2]
    m = cv2.GaussianBlur((noise_raw(h, w, seed % 4, seed) < dens).astype(np.float32), (0, 0), 0.5)[..., None]
    tint = np.array([1.0, 0.90, 0.78], np.float32)
    out[..., :3] = arr[..., :3] * (1 - m) + arr[..., :3] * k * tint * m
    return out

class ClothWind:
    """sofra bezinde rüzgâr: hamle cephesiyle ilerleyen yumuşak kumaş kıvrımı (gölge varyantıyla karışım). Bez daire simgesi gibi değil,
    çayıra serilmiş bir kumaş gibi okunsun; döngüdür, olay değildir."""
    def __init__(self, ring, field): self.parts = [ring, field]
    def hook(self, canvas, Mn, t, a):
        Mi = np.linalg.inv(Mn)
        c = ccen(t); R_ = RC * 1.02 + open_dr(t)
        p0 = Mn @ np.array([c[0] - R_, c[1] - R_ * KP, 1.0]); p1 = Mn @ np.array([c[0] + R_, c[1] + R_ * KP, 1.0])
        x0, y0 = max(0, int(p0[0]) - 2), max(0, int(p0[1]) - 2); x1, y1 = min(W, int(p1[0]) + 3), min(H, int(p1[1]) + 3)
        if x1 - x0 < 8 or y1 - y0 < 8: return
        gx = np.arange(x0, x1 + 8, 8, dtype=np.float32); gy = np.arange(y0, y1 + 8, 8, dtype=np.float32)
        X, Y = np.meshgrid(gx, gy)
        wx = Mi[0, 0] * X + Mi[0, 1] * Y + Mi[0, 2]; wy = Mi[1, 0] * X + Mi[1, 1] * Y + Mi[1, 2]
        ph = gust_phase(wx, wy, t) - 40.0
        d = np.exp(-(np.clip(ph, 0, None) / 26.0) ** 2) * (ph >= 0) + np.exp(-(np.clip(-ph, 0, None) / 70.0) ** 2) * (ph < 0)
        d = d * (0.5 + 0.5 * gust_patch(wx, wy, t))
        al = cv2.resize(d.astype(np.float32), (len(gx) * 8, len(gy) * 8), interpolation=cv2.INTER_LINEAR)[:y1 - y0, :x1 - x0]
        if al.max() < 0.01: return
        tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for q in self.parts: q.hook(tmp, Mn, t, 1.0)
        hi = np.asarray(tmp.crop((x0, y0, x1, y1)), np.float32)
        base = np.asarray(canvas.crop((x0, y0, x1, y1)), np.float32).copy()
        m = (al * hi[..., 3] / 255.0 * a)[..., None]
        base[..., :3] = base[..., :3] * (1 - m) + hi[..., :3] * m
        canvas.paste(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGBA'), (x0, y0))

class _Blend:
    def __init__(self, b): self.blend = b

# ------------------------------------------------------------------ çayır (bezin serildiği sakin, koyu zemin)
MEADOW_BOX = (-300.0, -420.0, 1420.0, 2260.0)
def _meadow(lift=0.0, seed=31):
    box = MEADOW_BOX
    X, Y, U, V, w, h = grid(box)
    rng = np.random.default_rng(5)
    lo = cv2.resize(rng.random((h // 64 + 2, w // 64 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    t = 0.56 + 0.10 * np.clip((X - 500) / 900, -1, 1) - 0.06 * np.clip((Y - 700) / 900, -1, 1)
    t = t + 0.08 * (lo - 0.5) * (1 - smooth(1000, 1150, Y) * smooth(1450, 1350, Y))      # mana bandı bölgesi düz
    t = t - 0.20 * smooth(1500, 2200, Y)                                                   # alta doğru koyulaşır
    rr = np.hypot(U, V) / RC
    t = t - 0.07 * np.exp(-((rr - 1.04) / 0.05) ** 2)
    band_k = 1 - smooth(980, 1080, Y) * smooth(1460, 1360, Y)
    sun = np.zeros_like(X)
    for (sx_, sy_, r1, r2) in [(840, 150, 260, 150), (120, 300, 220, 130), (1080, 640, 160, 240), (-80, 820, 160, 220), (560, -120, 300, 140)]:
        sun += np.exp(-(((X - sx_) / r1) ** 2 + ((Y - sy_) / r2) ** 2))
    t = t + 0.09 * np.clip(sun, 0, 1) * band_k
    t = t - 0.07 * smooth(380, 640, np.abs(X - 500)) * band_k
    t = t + lift
    A = np.ones((h, w), np.float32)
    with gs(PF):
        lay = grain_paint(A, 'f2_meadow', t=np.clip(t, 0, 1), sh='petrol', sh2='deep', hi='emerald', sh_rng=(0.22, 0.85),
                          sh2_rng=(0.6, 1.0), hi_rng=(0.78, 1.0), hi_amt=0.45 + 0.6 * lift, seed=seed, soft=0.5)
        n1 = noise(h, w, 1, 7, 3)
        k = np.zeros((9, 9), np.float32); cv2.line(k, (3, 8), (5, 0), 1.0, 1); k /= k.sum()
        st = cv2.filter2D(n1, -1, k)
        band = smooth(1020, 1080, Y) * smooth(1420, 1360, Y)
        dens_hi = smooth(0.62, 0.70, st) * (0.55 - 0.45 * band) * (1 - smooth(1600, 2100, Y) * 0.5)
        lay[(noise(h, w, 2, 5, 9) < dens_hi * (1 + 1.4 * lift)), :3] = mix('emerald', 'f2_meadow', 0.35) if lift == 0 else mix('emerald', 'mustard', 0.25)
        dens_lo = smooth(0.36, 0.30, st) * (0.6 - 0.4 * band) * (1 - 2.5 * lift)
        lay[(noise(h, w, 3, 2, 6) < dens_lo), :3] = C['petrol']
    hz = 0.22 * smooth(380, -250, Y)
    lay[..., :3] = lay[..., :3] * (1 - hz[..., None]) + col('f2_haze') * hz[..., None]
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.35)
    return lay, box

class MeadowWind:
    """çayırda rüzgâr: önceden boyanmış daha açık (otların ters yüzü) çayır varyantı, hamle cephesinin yoğunluğuyla karışır.
    Tane dünyaya bağlıdır (mip ile süzülen sabit sprite); yalnız karışım alanı hareket eder. Mana bandında (y 1060–1360) çok zayıf."""
    def __init__(self, img, box):
        # dünyaya bağlı tane alfa kanalında taşınır: kuşak bulanık bir ışık lekesi gibi değil, tane yoğunluğuyla girer (S-033)
        a_ = np.asarray(img.convert('RGBA')).copy(); h, w = a_.shape[:2]
        nz = cv2.GaussianBlur(noise_raw(h, w, 2, 77).astype(np.float32), (0, 0), 1.25)         # küçültmede kaybolmayan iri tane
        nz = np.clip(0.5 + (nz - nz.mean()) / nz.std() * 0.30, 0, 1)
        a_[..., 3] = (255 * (0.35 + 0.65 * nz)).astype(np.uint8)
        self.node = Node(Image.fromarray(a_, 'RGBA')); self.box = box
        sy = np.arange(0, H, 8, dtype=np.float32) + 4
        f = 1 - 0.90 * smooth(1000, 1070, sy) * smooth(1580, 1370, sy)
        self.fade = f
    def hook(self, canvas, Mn, t, a):
        tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        qblit(tmp, self.node, Mn @ mT(self.box[0], self.box[1]) @ mS(1.0 / PF), 1.0)
        gx = np.arange(0, W, 8, dtype=np.float32) + 4; gy = np.arange(0, H, 8, dtype=np.float32) + 4
        X, Y = np.meshgrid(gx, gy)
        Mi = np.linalg.inv(Mn)
        wx = Mi[0, 0] * X + Mi[0, 1] * Y + Mi[0, 2]; wy = Mi[1, 0] * X + Mi[1, 1] * Y + Mi[1, 2]
        ph = gust_phase(wx, wy, t)
        d = gust_prof(ph) * (0.35 + 0.65 * gust_patch(wx, wy, t))
        al = np.clip(d, 0, 1) * self.fade[:, None] * 0.9 * a
        al = cv2.resize(al.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        if al.max() < 0.01: return
        base = np.asarray(canvas, np.float32); hi = np.asarray(tmp, np.float32)
        n_ = np.clip((hi[..., 3] / 255.0 - 0.35) / 0.65, 0, 1)
        m = (al ** 0.6 * smooth(-0.16, 0.16, al * 1.05 - n_) * (hi[..., 3] > 0) * 0.72)[..., None]
        # cephenin önünde dar, yumuşak bir gölge (eğilen otun koyu yüzü)
        dk = np.exp(-((ph - 105.0) / 58.0) ** 2) * (0.35 + 0.65 * gust_patch(wx, wy, t)) * self.fade[:, None]
        dk = cv2.resize(dk.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        out = base.copy(); out[..., :3] = (base[..., :3] * (1 - m) + hi[..., :3] * m) * (1 - 0.09 * dk)
        canvas.paste(Image.fromarray(out.astype(np.uint8), 'RGBA'), (0, 0))

class GrassWind:
    """alt bölümdeki ot örtüsünden geçen aynı hamle: cephede ot uçları açılır, önünde hafif koyulaşır. Mana bandına girmez (y > 1375)."""
    Y0 = 1372
    def hook(self, canvas, Mn, t, a):
        y0 = self.Y0
        gx = np.arange(0, W, 8, dtype=np.float32) + 4; gy = np.arange(y0, H + 8, 8, dtype=np.float32) + 4
        X, Y = np.meshgrid(gx, gy); Mi = np.linalg.inv(Mn)
        wx = Mi[0, 0] * X + Mi[0, 1] * Y + Mi[0, 2]; wy = Mi[1, 0] * X + Mi[1, 1] * Y + Mi[1, 2]
        ph = gust_phase(wx, wy, t); pt = 0.35 + 0.65 * gust_patch(wx, wy, t)
        k = (0.20 * gust_prof(ph) - 0.08 * np.exp(-((ph - 105.0) / 58.0) ** 2)) * pt * smooth(y0 + 20, y0 + 200, Y)
        k = cv2.resize(k.astype(np.float32), (len(gx) * 8, len(gy) * 8), interpolation=cv2.INTER_LINEAR)[:H - y0, :W][..., None]
        b = np.asarray(canvas.crop((0, y0, W, H)), np.float32).copy()
        b[..., :3] = np.clip(b[..., :3] * (1 + k * np.array([1.05, 1.0, 0.8], np.float32)), 0, 245)
        canvas.paste(Image.fromarray(b.astype(np.uint8), 'RGBA'), (0, y0))

# ------------------------------------------------------------------ minyatür dünya (bezin üstüne serili disk)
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
    meta = dict(box=list(box), homes=[[float(a_), float(b_)] for a_, b_, k_ in homes if k_ == 'h'])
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
    rr = {'pom': 6.0, 'bread': 8.0, 'grape': 7.0, 'apr': 5.0, 'fig': 5.2, 'apple': 5.6, 'date': 4.4}[kind] * pf * 1.75
    sp = 2.3 if kind == 'bread' else 1.85
    layers = {'bread': [(2, 0.0, 0.0), (1, 0.62, 0.0)], 'grape': [(3, 0.0, 0.0), (2, 0.85, 0.3), (1, 1.6, 0.5)]}.get(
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

def _heap2(kind, seed):
    """okunur yığın (1.4 kat): koyu meyveler (hurma, incir) açık hasır tabak üstünde; ekmekte krem kenar ışığı ve kesik çizgiler"""
    pf = PF * 2.0
    rr = {'pom': 6.0, 'bread': 8.0, 'grape': 7.0, 'apr': 5.0, 'fig': 5.2, 'apple': 5.6, 'date': 4.4}[kind] * pf * 1.75 * 1.4
    sp = 2.3 if kind == 'bread' else 1.85
    layers = {'bread': [(2, 0.0, 0.0), (1, 0.62, 0.0)], 'grape': [(3, 0.0, 0.0), (2, 0.85, 0.3), (1, 1.6, 0.5)]}.get(
        kind, [(4, 0.0, 0.0), (3, 0.45, -0.5), (3, 0.95, 0.15), (2, 1.55, 0.0), (1, 2.15, 0.1)])
    wd = rr * 2.5 * 4 + 14 * pf; ht = rr * 5.4 + 12 * pf
    w, h = int(wd), int(ht)
    s = Sheet(w, h)
    cx, by = w / 2, h - 4 * pf
    rng = np.random.default_rng(seed)
    stamp(s.a, _blob_shadow(4 * rr * 1.15, rr * 0.85, dens=0.8, color='wood2', seed=seed, alpha=0.75), cx - rr * 0.7, by - rr * 0.2, 0.5, 0.5)
    if kind in ('date', 'fig', 'grape'):
        # açık hasır tabak: koyu meyve mercan bez üstünde leke gibi değil, bir bakışta "tabakta yemiş" okunur
        tw, th = rr * 4.6, rr * 1.25
        s.shape(ellipse(cx, by - rr * 0.55, tw / 2, th / 2), 'f2_straw', sh='bread', hi='cream', sh_rng=(0.35, 0.95), hi_rng=(0.75, 1.0),
                hi_amt=0.6, seed=seed + 3, tk=dict(r=th * 0.5, vert=0.4))
        s.shape(ellipse(cx, by - rr * 0.62, tw / 2 - rr * 0.35, th / 2 - rr * 0.22), 'sand', sh='f2_straw', hi='ivory', sh_rng=(0.4, 0.95),
                hi_amt=0.5, seed=seed + 4, tk=dict(r=th * 0.4))
        for j in range(5):
            a = math.pi * (0.1 + 0.8 * j / 4)
            s.shape(poly(leaf_poly(cx + math.cos(a) * tw * 0.33, by - rr * 0.7 - math.sin(a) * th * 0.25, rr * 1.4, rr * 0.55,
                                   math.degrees(a) + 180)), 'emerald', sh='leaf2', hi='mustard', seed=seed + 7 + j, tk=dict(r=rr * 0.3), hi_amt=0.5)
    items = []
    for li, (n, lift, dx) in enumerate(layers):
        for j in range(n):
            x = cx + (j - (n - 1) / 2 + dx * 0.3) * rr * sp + (rng.random() - 0.5) * rr * 0.35
            y = by - rr * 0.95 - lift * rr * 1.25 + (rng.random() - 0.5) * rr * 0.25
            items.append((y + (0 if lift > 0.3 else rr * 0.4), x, y, rr * (0.9 + 0.18 * rng.random()) * (0.97 - 0.03 * li)))
    if kind not in ('bread', 'date', 'fig', 'grape'):     # yana yuvarlanmış bir tane
        items.append((by, cx + rr * 4.3, by - rr * 0.8, rr * 0.92))
    items.sort(key=lambda q: q[0])
    leaves = [] if kind in ('bread', 'date', 'fig', 'grape') else [(cx - rr * 1.4, by - rr * 2.0, -35), (cx + rr * 1.7, by - rr * 1.7, 25)]
    for k_, (_, x, y, r_) in enumerate(items):
        if kind == 'bread':
            _bread_loaf(s, x, y, r_, seed * 10 + k_ % 3)
        else:
            _fruit_dot(s, x, y, r_, kind, seed * 10 + k_ % 3)
        if k_ == len(items) // 2:
            for (lx, ly, la) in leaves:
                s.shape(poly(leaf_poly(lx, ly, rr * 1.6, rr * 0.7, la)), 'emerald', sh='leaf2', hi='mustard', seed=seed + 7, tk=dict(r=rr * 0.3), hi_amt=0.5)
    a = rim_light(s.a, 'cream', width=1.8 * pf, dens=0.65, seed=seed)
    return rgba_img(a).resize((max(1, round(w / 2.0)), max(1, round(h / 2.0))), Image.LANCZOS)

def _bread_loaf(s, x, y, r, seed):
    """somun: sıcak kabuk, üstte krem ışık, üç kesik (krem) — kahverengi topak gibi değil, ekmek okunur"""
    L, Hh = r * 2.3, r * 1.0
    body = path([((x - L / 2, y + Hh * 0.4), (x - L / 2 - 2, y - Hh * 0.2), (x - L * 0.3, y - Hh), (x, y - Hh)),
                 ((x, y - Hh), (x + L * 0.3, y - Hh), (x + L / 2 + 2, y - Hh * 0.2), (x + L / 2, y + Hh * 0.4)),
                 ((x + L / 2, y + Hh * 0.4), (x + L * 0.2, y + Hh * 0.6), (x - L * 0.2, y + Hh * 0.6), (x - L / 2, y + Hh * 0.4))])
    s.shape(poly(body), 'bread', sh='wood', sh2='wood2', hi='cream', sh_rng=(0.38, 0.95), sh2_rng=(0.8, 1), hi_rng=(0.72, 1), hi_amt=0.85,
            seed=seed, tk=dict(r=Hh * 0.6, vert=0.35))
    for k_ in (-0.25, 0.05, 0.33):
        cx_ = x + k_ * L
        s.shape(poly([(cx_ - r * 0.30, y - Hh * 0.42), (cx_ - r * 0.04, y - Hh * 0.9), (cx_ + r * 0.16, y - Hh * 0.86), (cx_ - r * 0.1, y - Hh * 0.36)]),
                'cream', tone=None, sh='sand', sh_rng=(0, 1), gamma=2.2, seed=seed + 1)

# yığın yerleri: bezin mercan payında (r ~ 0.735 RC), çoğu yakın ve yan bantta; dağların dibinde, adamın başının hizasında ve
# sağ güvenli alan dışında yığın yok. (açı derece, yarıçap oranı, tür, belirme anı)
HEAP_S = 1.16                          # telefon boyunda bir bakışta meyve/ekmek okunsun
HEAPS = [
    (102.0, 0.735, 'bread', 77.30), (78.0, 0.74, 'pom', 77.37),
    (54.0, 0.735, 'grape', 77.60), (30.0, 0.74, 'apr', 77.67),
    (6.0, 0.735, 'apple', 77.90), (-18.0, 0.74, 'fig', 77.97),
    (212.0, 0.735, 'date', 78.20),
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

# ------------------------------------------------------------------ çayır örtüsü çizicileri (D'nin yamaç örtüsüyle aynı dil, gün ışığında)
# Dipler düz kesik bitmez: yapraklar zemine taneli geçişle karışır (_fg_tuft/_fg_flower içindeki dip geçişi ve altlarındaki gölge).
def _shade_mix(a, k=0.22, tint='petrol'):
    a = a.copy(); a[..., :3] = a[..., :3] * (1 - k) + C[tint] * k
    return a

def _blade_pts(bx, by, h, w, lean, curl, n=18):
    """kalın, uca doğru incelen, hafif kıvrık ot yaprağı; taban (bx, by)"""
    tip = (bx + lean, by - h)
    c1 = (bx + lean * 0.12, by - h * 0.45); c2 = (bx + lean * 0.68 + curl, by - h * 0.84)
    left = bez((bx - w / 2, by), (c1[0] - w * 0.42, c1[1]), (c2[0] - w * 0.16, c2[1]), tip, n)
    right = bez(tip, (c2[0] + w * 0.2, c2[1] + h * 0.04), (c1[0] + w * 0.48, c1[1] + h * 0.05), (bx + w / 2, by), n)
    return left + right

def _leaf_pts(bx, by, L, wdt, ang, n=16, rnd=False):
    """badem biçimli geniş yaprak: sap ucu (bx, by), ang derece (0 yukarı, + sağa); rnd: yuvarlak uç"""
    a = math.radians(ang); ux, uy = math.sin(a), -math.cos(a); vx, vy = -uy, ux
    P = lambda s_, t_: (bx + ux * L * s_ + vx * wdt * t_, by + uy * L * s_ + vy * wdt * t_)
    if rnd:
        side1 = bez(P(0, 0), P(0.1, 0.7), P(0.8, 0.78), P(1, 0.04), n)
        side2 = bez(P(1, 0.04), P(1.04, -0.5), P(0.3, -0.62), P(0, 0), n)
    else:
        side1 = bez(P(0, 0), P(0.25, 0.55), P(0.7, 0.5), P(1, 0), n)
        side2 = bez(P(1, 0), P(0.72, -0.42), P(0.28, -0.5), P(0, 0), n)
    return side1 + side2

def _fg_tuft(seed, w, h, base, sh, rim, rim2, k=1.6, n=None, wide=1.0, sh2='deep', tip=None):
    """ters ışıkta dolgun ot öbeği: kalın, kıvrık yapraklar; ışığa (sağ üst) bakan kenarlarda altın/zeytin tane; yel sağdan"""
    sc = 2.0
    W_, H_ = max(8, int(w * k * sc)), max(8, int(h * k * sc))
    s = Sheet(W_, H_)
    rng = np.random.default_rng(seed)
    n = n or int(7 + rng.integers(0, 4))
    bl = []
    for j in range(n):
        bx = W_ / 2 + (rng.random() - 0.5) * W_ * 0.4
        hh = H_ * (0.48 + 0.52 * rng.random())
        ww = W_ * (0.11 + 0.06 * rng.random()) * wide
        lean = (rng.random() - 0.62) * W_ * 0.55
        curl = (rng.random() - 0.5) * W_ * 0.1
        bl.append((hh, bx, ww, lean, curl))
    bl.sort(key=lambda b: -b[0])                       # uzunlar arkada
    for j, (hh, bx, ww, lean, curl) in enumerate(bl):
        pts = _blade_pts(bx, H_ + 2, hh, ww, lean, curl)
        A_ = s.shape(poly(pts), base if j % 3 else sh, sh=sh, sh2=sh2, hi=rim, sh_rng=(0.32, 0.86), sh2_rng=(0.7, 1.0), hi_rng=(0.8, 1.0), hi_amt=0.5,
                     seed=seed * 7 + j, tk=dict(r=ww * 0.45, vert=0.55))
        if tip is not None and j % 2 == 0:          # uçlarda hardal/zeytin tane (kontursuz, yoğunlukla)
            yy_ = np.arange(H_, dtype=np.float32)[:, None]
            dt_ = smooth(H_ + 2 - hh * 0.62, H_ + 2 - hh * 0.98, yy_) * A_
            m_ = (noise_raw(H_, W_, j % 4, seed * 3 + j) < dt_ * 0.8) & (A_ > 0.5)
            s.a[m_, :3] = col(tip)
    a = rim_light(s.a, rim2, width=1.4 * sc * k, dens=0.85, seed=seed % 97, diry=-0.8)
    a = rim_light(a, rim, width=3.0 * sc * k, dens=0.4, seed=seed % 89 + 1, diry=-0.8)
    yy_ = np.arange(H_, dtype=np.float32)[:, None]
    fade = smooth(H_ + 1, H_ * 0.86, yy_)                        # dip: zemine taneli geçiş
    a[..., 3] *= np.where(noise_raw(H_, W_, seed % 4, seed) < fade, 1.0, 0.0)
    return rgba_img(a).resize((max(2, W_ // 2), max(2, H_ // 2)), Image.LANCZOS)

def _fg_flower(kind, r, stem_h, seed, k=1.6, shade=0.18, n=1):
    """gölgedeki kır çiçeği öbeği (papatya / gelincik / yabani menekşe): kıvrık saplar, birkaç yaprak; ışığa bakan kenar altın"""
    sc = 2.0 * k
    rng = np.random.default_rng(seed)
    R = r * sc; Hs = stem_h * sc
    W_, H_ = int(R * 2.8 + n * R * 1.6 + 10), int(Hs + R * 2.6 + 8)
    s = Sheet(W_, H_)
    if kind == 'daisy': pc, ps, cc, cs = 'cream', 'sand', 'mustard', 'bread'
    elif kind == 'poppy': pc, ps, cc, cs = 'coral', cn('madder'), 'night', 'deep'
    elif kind == 'butter': pc, ps, cc, cs = 'mustard', 'bread', 'gold', 'bread'
    else: pc, ps, cc, cs = 'lav', 'plum', 'cream', 'sand'
    heads = []
    for q in range(n):
        bx = W_ / 2 + (q - (n - 1) / 2) * R * 1.5 + (rng.random() - 0.5) * R * 0.4
        hh = Hs * (0.75 + 0.25 * rng.random()) if n > 1 else Hs
        tx = bx + (rng.random() - 0.62) * R * 1.4; ty = H_ - 2 - hh
        st = bez((bx, H_ - 1), (bx, H_ - hh * 0.4), (tx + (bx - tx) * 0.3, ty + hh * 0.35), (tx, ty), 16)
        th = 1.3 * sc
        pts = [(x - th, y) for x, y in st] + [(x + th, y) for x, y in st[::-1]]
        s.shape(poly(pts), 'leaf2', tone=None, sh='petrol', sh_rng=(0, 1), seed=seed + q)
        lf = _leaf_pts(bx, H_ - hh * 0.32, hh * 0.32, hh * 0.08, 38 + rng.random() * 20)
        s.shape(poly(lf), 'leaf2', sh='petrol', seed=seed + 10 + q, tk=dict(r=hh * 0.04))
        heads.append((tx, ty))
    stems_a = s.a.copy(); s.a[:] = 0
    for q, (tx, ty) in enumerate(heads):
        if kind == 'poppy':           # yandan gelincik: kâse biçimli taç (üstü açık, iç yüz koyu), koyu tohum başı; yanında sarkık tomurcuk
            inner = path([((tx - R * 0.92, ty - R * 0.62), (tx - R * 0.4, ty - R * 0.86), (tx + R * 0.4, ty - R * 0.86), (tx + R * 0.92, ty - R * 0.62)),
                          ((tx + R * 0.92, ty - R * 0.62), (tx + R * 0.4, ty - R * 0.36), (tx - R * 0.4, ty - R * 0.36), (tx - R * 0.92, ty - R * 0.62))])
            s.shape(poly(inner), cn('madder'), tone=None, sh='plum', sh_rng=(-0.5, 1.0), seed=seed + 19 + q)
            s.shape(ellipse(tx, ty - R * 0.6, R * 0.2, R * 0.13), 'night', tone=None)
            cup = path([((tx - R, ty - R * 0.62), (tx - R * 1.02, ty + R * 0.1), (tx - R * 0.5, ty + R * 0.62), (tx, ty + R * 0.64)),
                        ((tx, ty + R * 0.64), (tx + R * 0.5, ty + R * 0.62), (tx + R * 1.02, ty + R * 0.1), (tx + R, ty - R * 0.62)),
                        ((tx + R, ty - R * 0.62), (tx + R * 0.62, ty - R * 0.48), (tx + R * 0.3, ty - R * 0.4), (tx, ty - R * 0.44)),
                        ((tx, ty - R * 0.44), (tx - R * 0.3, ty - R * 0.4), (tx - R * 0.62, ty - R * 0.48), (tx - R, ty - R * 0.62))])
            A_ = s.shape(poly(cup), pc, sh=ps, sh2='plum', hi='peach', sh_rng=(0.3, 0.9), hi_rng=(0.8, 1), hi_amt=0.5, seed=seed + 20 + q, tk=dict(r=R * 0.5))
            s.shape(poly([(tx - R * 0.06, ty - R * 0.44), (tx + R * 0.06, ty - R * 0.44), (tx + R * 0.04, ty + R * 0.6), (tx - R * 0.04, ty + R * 0.6)]),
                    ps, tone=None, sh='plum', sh_rng=(-0.5, 1.0), seed=seed + 21 + q, clip=A_)          # iki taç yaprağı arasındaki ince iz
            if q == 0:                     # sarkık tomurcuk (gelinciğin tanıdık işareti)
                bx2 = tx + R * 1.9; by2 = ty + R * 1.6
                st2 = bez((tx + R * 0.2, ty + R * 4.0), (tx + R * 1.2, ty + R * 1.4), (bx2 + R * 0.2, by2 - R * 1.6), (bx2, by2 - R * 0.6), 14)
                s.shape(poly([(x - 0.9 * sc, y) for x, y in st2] + [(x + 0.9 * sc, y) for x, y in st2[::-1]]), 'leaf2', tone=None, sh='petrol', sh_rng=(0, 1), seed=seed + 22)
                s.shape(ellipse(bx2, by2, R * 0.28, R * 0.42), 'leaf2', sh='petrol', hi=cn('olive'), hi_amt=0.6, seed=seed + 23, tk=dict(r=R * 0.2))
        else:
            npet = 9 if kind == 'daisy' else 5
            for i in range(npet):
                a = i / npet * 2 * math.pi + q
                L_ = R * (0.95 if kind == 'daisy' else 0.75)
                px, py = tx + math.cos(a) * L_ * 0.55, ty + math.sin(a) * L_ * 0.38
                pts = _leaf_pts(tx, ty, L_, R * (0.22 if kind == 'daisy' else 0.42), math.degrees(a) + 90, 8)
                pts = [(tx + (x - tx), ty + (y - ty) * 0.62) for x, y in pts]       # yandan bakış: basık
                s.shape(poly(pts), pc, sh=ps, sh_rng=(0.35, 1.0), seed=seed + 30 + i, tk=dict(r=R * 0.15))
            s.shape(ellipse(tx, ty, R * 0.3, R * 0.22), cc, sh=cs, sh_rng=(0.3, 0.9), seed=seed + 50 + q, tk=dict(r=R * 0.15))
    a = rim_light(_shade_mix(s.a, shade), 'gold', width=1.2 * sc, dens=0.7, seed=seed % 50 + 3)
    st_ = _shade_mix(stems_a, shade + 0.12)
    over(st_, a, 0, 0)
    im = rgba_img(st_)
    return im.resize((max(2, im.width // 2), max(2, im.height // 2)), Image.LANCZOS)

def _fg_rock(w, h, seed, k=1.6, moss=False, dark=False):
    """kayaç: köşeli, yassı tabanlı gövde; gökten ışık alan açık üst yüz, akşam ışığına bakan sağ yüzde şeftali kenar,
    gölgedeki ön/sol yüz çivit–gece (S-033: taşta şeftali→çivit). Kontur yok; yüzler yalnız ton/tane farkıyla ayrılır."""
    sc = 2.0 * k
    W_, H_ = int(w * sc * 1.2) + 12, int(h * sc * 1.35) + 12
    s = Sheet(W_, H_)
    gy = H_ - 6
    rng = np.random.default_rng(seed)
    yy_, xx_ = np.mgrid[0:H_, 0:W_].astype(np.float32)
    sh_ = np.clip(1 - (((xx_ - W_ / 2 + w * sc * 0.12) / (w * sc * 0.58)) ** 2 + ((yy_ - gy + 3) / (h * sc * 0.1)) ** 2), 0, 1) ** 0.7
    over(s.a, np.dstack([np.broadcast_to(C['deep'], (H_, W_, 3)), sh_ * 0.55]).astype(np.float32), 0, 0)
    W2, Hh = w * sc / 2, h * sc
    cx = W_ / 2
    j = lambda v: v * (0.9 + 0.2 * rng.random())
    # siluet: taban düz, omuzlar köşeli; tepe noktası biraz solda
    top_x = cx - W2 * (0.1 + 0.2 * rng.random())
    sil = [(cx - W2, gy), (cx - j(W2 * 0.96), gy - j(Hh * 0.42)), (cx - j(W2 * 0.62), gy - j(Hh * 0.82)), (top_x, gy - Hh),
           (cx + j(W2 * 0.42), gy - j(Hh * 0.9)), (cx + j(W2 * 0.9), gy - j(Hh * 0.52)), (cx + W2, gy - j(Hh * 0.12)), (cx + W2 * 0.96, gy)]
    A = mask_from(poly(sil), H_, W_)
    # yüzler: üst yüz (sırttan biraz aşağı inen kırık çizgiye kadar), sağ yüz, ön/sol yüz
    ridge = [(cx - W2 * 0.98, gy - Hh * 0.4), (cx - W2 * 0.3, gy - Hh * 0.62), (cx + W2 * 0.3, gy - Hh * 0.56), (cx + W2 * 0.92, gy - Hh * 0.46)]
    rx_ = np.array([p_[0] for p_ in ridge]); ry_ = np.array([p_[1] for p_ in ridge])
    ry_col = np.interp(xx_[0], rx_, ry_)[None, :]
    top_m = smooth(1.2, -1.2, yy_ - ry_col)
    split = cx + W2 * 0.38 + (yy_ - gy) * 0.18
    right_m = smooth(-1.2, 1.2, xx_ - split) * (1 - top_m)
    t = np.clip(0.30 + 0.5 * top_m + 0.22 * right_m - 0.18 * smooth(gy - Hh * 0.35, gy, yy_) * (1 - top_m), 0, 1)
    base = cn('stone'); hi = cn('stone2')
    lay = grain_paint(A, base, t=t, sh='indigo', sh2='night', hi=hi, sh_rng=(0.3, 0.8), sh2_rng=(0.62, 0.98), hi_rng=(0.62, 0.92), hi_amt=0.8, seed=seed, soft=0.0)
    over(s.a, lay, 0, 0)
    if moss:                      # dibinde ince ot: taş zemine otursun (dik çubuk değil, yatık kısa yapraklar)
        for q in range(4):
            mx = cx - W2 * 0.95 + q * W2 * 0.18 + rng.random() * 4
            bl = _blade_pts(mx, gy + 1, Hh * (0.2 + 0.12 * rng.random()), w * sc * 0.035, -Hh * (0.12 + 0.1 * rng.random()), 0, 8)
            s.shape(poly(bl), 'leaf2', tone=None, sh='petrol', sh_rng=(0, 1), seed=seed + 70 + q)
    if dark:
        a = _shade_mix(s.a, 0.45, 'petrol')
        a = rim_light(a, cn('olive'), width=1.4 * sc, dens=0.45, seed=seed % 40 + 5, diry=-0.7)
    else:
        a = rim_light(s.a, 'peach', width=2.0 * sc, dens=0.8, seed=seed % 40 + 5, diry=-0.7)
        a = rim_light(a, 'gold', width=0.9 * sc, dens=0.7, seed=seed % 40 + 6, diry=-0.7)
    a[..., :3] = cv2.GaussianBlur(a[..., :3], (0, 0), 0.5)
    im = rgba_img(a)
    return im.resize((max(2, im.width // 2), max(2, im.height // 2)), Image.LANCZOS)

def _soft_foot(img, frac=0.16, seed=5):
    """sprite dibini zemine taneli erit (düz kesik kenar kalmasın)"""
    a = to_arr(img).copy(); h, w = a.shape[:2]
    yy = np.arange(h, dtype=np.float32)[:, None]
    f = smooth(h + 1, h * (1 - frac), yy)
    a[..., 3] *= np.where(noise_raw(h, w, seed % 4, seed) < f, 1.0, 0.0)
    return rgba_img(a)

CK = 1.8                              # örtü sprite çözünürlüğü (dünya birimi başına piksel)
def cover_sprites():
    def T_(key, *a, **kw): return cached('f2_cv_' + key, lambda: _fg_tuft(*a, k=CK, **kw))
    G = {}
    for j in range(4):
        G[f'd{j}'] = T_(f'd{j}', 2400 + j, 56, 42, 'leaf2', 'petrol', 'emerald', cn('olive'), n=7, sh2='petrol')
        G[f'a{j}'] = T_(f'a{j}', 2410 + j, 96, 112, 'leaf2', cn('shade'), cn('olive'), 'mustard', n=11, tip=cn('olive'), sh2='petrol')
        G[f'b{j}'] = T_(f'b{j}', 2450 + j, 128, 160, 'leaf2', 'petrol', 'emerald', cn('olive'), n=13, tip='emerald', sh2='petrol')
        G[f'c{j}'] = T_(f'c{j}', 2460 + j, 80, 66, cn('shade'), 'petrol', 'emerald', cn('olive'), n=9, wide=1.15, sh2='petrol')
    for j, (kind, r, sh, n) in enumerate((('daisy', 11, 76, 4), ('butter', 9, 58, 4), ('daisy', 9, 54, 3))):
        G[f'f{j}'] = cached(f'f2_cv_f{j}', lambda kind=kind, r=r, sh=sh, n=n, j=j: _soft_foot(_fg_flower(kind, r, sh, 2430 + j, k=CK, n=n, shade=0.06), 0.14, j))
    G['r0'] = cached('f2_cv_r0', lambda: _fg_rock(84, 42, 2422, k=CK, moss=True))
    G['r1'] = cached('f2_cv_r1', lambda: _fg_rock(52, 27, 2423, k=CK))
    for n, (rx, ry) in {'s0': (46, 11), 's1': (70, 16)}.items():
        G[n] = cached('f2_cv_' + n, lambda rx=rx, ry=ry: rgba_img(_blob_shadow(rx * CK, ry * CK, dens=0.8, color=mix('petrol', 'deep', 0.35), seed=rx, alpha=0.6)))
    return G

def cover_layout():
    """örtü yerleşimi (düzlem-dünya tabanı): bandın hemen altında seyrek kısa tutamlar, aşağı doğru büyüyen ve sıklaşan öbekler; aralarda
    çayır görünür. Çiçekler tür tür küçük kümeler. [(y, x, ad, ölçek)]"""
    rng = np.random.default_rng(77)
    out = []
    def sz(y): return 0.42 + 0.78 * clamp((y - 1430) / 560) ** 1.15
    taken = []
    def free(x, y, d):
        return all(((x - a) ** 2 + ((y - b) * 1.5) ** 2) > (d * max(0.5, sz(y))) ** 2 for a, b in taken)
    # öbek merkezleri: aşağıda sık, yukarıda seyrek
    cents = []
    for _ in range(4000):
        x = -260 + rng.random() * 1560; y = 1455 + rng.random() ** 0.75 * 590
        if rng.random() > 0.35 + 0.65 * (y - 1455) / 590: continue
        if free(x, y, 118): taken.append((x, y)); cents.append((x, y))
        if len(cents) >= 74: break
    for (x, y) in cents:
        u = (y - 1455) / 590; s0 = sz(y); n = 2 + int(rng.random() * (2 + 2.6 * u))
        for q in range(n):
            xx = x + (rng.random() - 0.5) * 120 * s0; yy = y + (rng.random() - 0.5) * 46 * s0
            r = rng.random()
            nm = ('d' if r < 0.7 else 'c') if u < 0.22 else (('c' if r < 0.3 else 'a' if r < 0.8 else 'd') if u < 0.6 else ('b' if r < 0.38 else 'a' if r < 0.85 else 'c'))
            out.append((yy, xx, nm + str(int(rng.integers(0, 4))), s0 * (0.82 + 0.36 * rng.random())))
    for (x, y, nm, k) in [(118, 1690, 'f0', 1.0), (176, 1722, 'f2', 1.0), (92, 1760, 'f0', 1.0), (560, 1800, 'f1', 1.0), (618, 1836, 'f1', 0.9),
                          (505, 1850, 'f1', 0.95), (905, 1716, 'f0', 0.95), (962, 1752, 'f2', 1.0), (1010, 1700, 'f0', 0.9), (-120, 1800, 'f0', 1.0),
                          (330, 1920, 'f0', 0.9), (388, 1950, 'f2', 0.9), (860, 1935, 'f1', 0.9), (330, 1640, 'r1', 0.95), (742, 1716, 'r0', 0.8),
                          (30, 1880, 'r0', 0.9), (1100, 1850, 'r0', 0.95)]:
        out.append((y, x, nm, sz(y) * k * (1.15 if nm[0] == 'f' else 1.0)))
    out.sort()
    return out

# ------------------------------------------------------------------ çayırdaki ağaçlar (üstten 3/4)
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

def _bloom_crown(r, seed, pf=PF):
    """çiçekli çalı/ağaç: zeytin-zümrüt taç üstünde seyrek krem ve şeftali çiçek taneleri"""
    img = _big_crown(r, seed, base='leaf2', lit=cn('olive'), sh='petrol', sh2='petrol', hi='mustard', pf=pf)
    a = to_arr(img); h, w = a.shape[:2]
    rng = np.random.default_rng(seed + 9)
    m = a[..., 3] > 0.9
    ys, xs = np.nonzero(m)
    for j in rng.choice(len(xs), size=min(len(xs), int(r * 2.2)), replace=False):
        rr_ = (1.2 + rng.random() * 1.2) * pf
        c_ = 'cream' if rng.random() < 0.55 else 'peach'
        yy, xx = np.ogrid[0:h, 0:w]
        d = ((xx - xs[j]) ** 2 + (yy - ys[j]) ** 2) <= rr_ ** 2
        a[d & m, :3] = col(c_) * (0.92 + 0.08 * rng.random())
    return rgba_img(a)

MTREES = [  # çayırdaki ağaçlar (dünya tabanı), yarıçap, tohum, tür
    (-60.0, 190.0, 70.0, 1, 'round'), (40.0, 40.0, 40.0, 2, 'bloom'), (1010.0, 120.0, 64.0, 3, 'round'), (1110.0, 330.0, 58.0, 4, 'dark'),
    (930.0, -40.0, 48.0, 5, 'olive'), (-120.0, 520.0, 58.0, 6, 'dark'), (1150.0, 760.0, 62.0, 7, 'round'), (-150.0, 1000.0, 66.0, 8, 'olive'),
    (150.0, 230.0, 30.0, 9, 'olive'), (60.0, 400.0, 22.0, 10, 'bloom'), (-10.0, 700.0, 44.0, 11, 'round'), (1092.0, 556.0, 46.0, 12, 'bloom'),
    (1030.0, 930.0, 50.0, 13, 'moss'), (860.0, 170.0, 40.0, 14, 'olive'), (250.0, 70.0, 52.0, 15, 'dark'),
    # açılış karesinin sağ üst çeyreği: küçük bir koru (iki ağaç ve çiçekli bir çalı)
    (520.0, 120.0, 60.0, 16, 'round'), (602.0, 40.0, 42.0, 17, 'bloom'), (455.0, 10.0, 34.0, 18, 'olive'),
]
CROWN_BASE = 0.64                     # taç merkezinden zemin çizgisine (R birimi)
def _planted(img, r, seed, pf=PF, tip='emerald'):
    """çalıyı zemine oturt: alt kenar kavisli zemin çizgisinde biter, dip taneyle koyulaşır, önünde kısa ot saçağı.
    Zemin noktası: (w/2, h/2 + CROWN_BASE*R)"""
    a = to_arr(img).copy(); h, w = a.shape[:2]; R = r * pf
    rng = np.random.default_rng(seed + 300)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    q = (xx - w / 2) / R
    line = h / 2 + CROWN_BASE * R - 0.20 * R * q ** 2 + 0.025 * R * np.sin(q * 9 + seed)
    a[..., 3] *= smooth(1.2, -1.2, yy - line)
    d = smooth(-0.62 * R, -0.02 * R, yy - line) ** 1.3
    m = (noise_raw(h, w, seed % 4, seed + 40) < d * 0.95) & (a[..., 3] > 0.3)
    a[m, :3] = mix('petrol', 'deep', 0.35)
    s = Sheet(w, h); s.a[:] = a
    bot = [(x, float(line[0, min(w - 1, max(0, int(x)))])) for x in np.linspace(w / 2 - R * 1.0, w / 2 + R * 1.0, 30)]
    al = a[..., 3]
    for j in rng.permutation(len(bot)):
        x, y = bot[j]; x += (rng.random() - 0.5) * R * 0.05
        c_ = al[max(0, int(y - 0.16 * R)):int(y), min(w - 1, max(0, int(x)))]
        if len(c_) == 0 or c_.max() < 0.5: continue
        hh = R * (0.14 + 0.16 * rng.random())
        pts = _blade_pts(x, y + R * (0.01 + 0.07 * rng.random()), hh, R * 0.075, (rng.random() - 0.6) * hh * 0.8, 0, 8)
        s.shape(poly(pts), 'leaf2' if j % 3 else cn('shade'), sh='petrol', hi=tip, sh_rng=(0.2, 0.8), hi_rng=(0.72, 1), hi_amt=0.6, seed=seed + int(j),
                tk=dict(r=R * 0.03, vert=0.6))
    return rgba_img(s.a)

def _tree_shadow(r, seed, pf=PF):
    """zemin gölgesi: sola düşen yumuşak gölge + dibinde koyu, dar temas gölgesi. çapa (w/2, h/2) = zemin noktası"""
    R = r * pf
    w, h = int(R * 4.2), int(R * 1.9)
    out = np.zeros((h, w, 4), np.float32)
    dk = mix('deep', 'petrol', 0.35)
    over(out, _blob_shadow(R * 1.25, R * 0.58, dens=0.85, color=dk, seed=seed, alpha=0.72), int(w / 2 - R * 1.85), int(h / 2 - R * 0.50))
    over(out, _blob_shadow(R * 1.08, R * 0.34, dens=1.0, color=mix('deep', 'petrol', 0.45), seed=seed + 1, alpha=0.75), int(w / 2 - R * 1.16), int(h / 2 - R * 0.42))
    return rgba_img(out)

def mtree_img(r, sd, kind):
    return _planted(_mtree_raw(r, sd, kind), r, sd, tip=cn('olive') if kind in ('bloom', 'olive') else 'emerald')
def _mtree_raw(r, sd, kind):
    if kind == 'bloom': return _bloom_crown(r, sd)
    if kind == 'olive': return _big_crown(r, sd, base='leaf2', lit=cn('olive'), sh='petrol', sh2='petrol', hi='gold')
    if kind == 'moss': return _big_crown(r, sd, base=mix('leaf2', 'emerald', 0.5), lit=mix('emerald', 'mustard', 0.34), sh='petrol', sh2='petrol', hi='mustard')
    if kind == 'dark': return _big_crown(r, sd, base='petrol', lit='leaf2', sh='petrol', sh2=cn('shade'), hi='emerald')
    return _big_crown(r, sd)
# ------------------------------------------------------------------ döngüler: dünya-sabit taneli kaplamalar (her karede yeniden rastgele DEĞİL)
def wnoise(k, ox, oy, h, w):
    """dünyaya bağlı tane: sprite ızgarasının tam sayı kökü (ox, oy) üzerinden aynı gürültü"""
    n = lib._NOISE[k % 4]
    ys = (np.arange(h) + oy + 517 * k) % 2048; xs = (np.arange(w) + ox + 1031 * k) % 2048
    return n[np.ix_(ys, xs)]

class _Blend:
    def __init__(self, b): self.blend = b

class SlabFX:
    """dünya diski üstünde döngüler (tane eşiğiyle, flaşsız):
    - deniz: eğik, yavaş kayan ince ışık çizgileri (uzağa doğru)
    - ırmak: akış yönünde (dağdan denize) ilerleyen krem kesik çizgiler
    - buğday: rüzgâr kuşağında iki tonlu (açık kum / koyu ekmek) çizgisel tane dalgası, sağdan sola ve uzağa"""
    def __init__(self):
        box = SLAB_BOX
        self.box = box
        X, Y, U, V, w, h = grid(box)
        self.U, self.V = U, V
        self.water = np.load(os.path.join(lib.ASSET_DIR, 'f2_water.npy')).astype(np.float32)
        self.wheat = np.load(os.path.join(lib.ASSET_DIR, 'f2_wheat.npy')).astype(np.float32)
        # ırmak boyu yay uzunluğu (akış yönü): her ırmak pikseline en yakın merkez çizgisi noktasının yay uzunluğu
        self.riv = np.zeros((h, w), np.float32); self.rs = np.zeros((h, w), np.float32)
        for k_, (pts, w0, w1) in enumerate(((RIVER, 5.0, 9.0), (RIVER2, 3.0, 5.0))):
            RA, C_ = strip_mask_plane(pts, w0, w1, box, h, w)
            S = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(C_, axis=0).T))]).astype(np.float32)
            ys, xs = np.nonzero(RA > 0.05)
            uu, vv = U[ys, xs], V[ys, xs]
            j = ((uu[:, None] - C_[None, :, 0]) ** 2 + (vv[:, None] - C_[None, :, 1]) ** 2).argmin(1)
            m = RA[ys, xs] > self.riv[ys, xs]
            self.rs[ys[m], xs[m]] = S[j[m]] + 37.0 * k_
            self.riv[ys, xs] = np.maximum(self.riv[ys, xs], RA[ys, xs])
        self.riv *= (self.water > 0.05)
        self.sea = np.clip(self.water - self.riv, 0, 1)
        self.land = (to_arr(cached('f2_slab2', _slab, meta=True)[0])[..., 3] > 0.9).astype(np.float32)[:h, :w] * (1 - np.clip(self.water * 2, 0, 1))
        self.land *= 1 - (self.wheat > 0)
        self.land *= smooth(26.0, 40.0, np.hypot(U - TOWN_C[0], V - TOWN_C[1]))
        self.ox, self.oy = int(round(box[0] * PF)), int(round(box[1] * PF))
        self.n1 = wnoise(1, self.ox, self.oy, h, w); self.n2 = wnoise(2, self.ox, self.oy, h, w); self.n3 = wnoise(3, self.ox, self.oy, h, w)
        ys, xs = np.nonzero((self.water > 0.05) | (self.wheat > 0) | (self.land > 0))
        self.bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        x0, y0, x1, y1 = self.bb
        for nm in ('U', 'V', 'land', 'water', 'wheat', 'riv', 'rs', 'sea', 'n1', 'n2', 'n3'):
            setattr(self, nm, getattr(self, nm)[y0:y1, x0:x1].copy())
        # buğday çizgileri: hamle yönüne dik ince şeritler (yön sabit), cepheyle birlikte ilerler
        self.q = (CC[0] + self.U) * GUST_D[0] + (CC[1] + self.V * KP) * GUST_D[1]
        self.node = _Blend(None)
    def __call__(self, canvas, Mn, t, a):
        U, V = self.U, self.V
        tt = t - T0
        h, w = U.shape
        arr = np.zeros((h, w, 4), np.float32)
        # deniz: uzağa (ekranda yukarı-sola) kayan ince parıltı çizgileri
        ph = U * 0.21 + V * 0.09 + tt * 1.35
        lines = (0.5 + 0.5 * np.sin(ph + 0.8 * np.sin(U * 0.05 + 1.3))) ** 14
        dash = smooth(0.35, 0.9, 0.5 + 0.5 * np.sin(U * 0.13 - V * 0.04 - tt * 0.7))
        m = self.n1 < self.sea * lines * dash * 0.42; arr[m, :3] = C['ivory']; arr[m, 3] = 0.7
        # ırmak: akış yönünde ilerleyen kesik krem çizgiler (dağdan denize)
        fl = smooth(0.58, 0.9, 0.5 + 0.5 * np.sin(2 * math.pi * (self.rs - 15.0 * tt) / 13.0 + 1.6 * np.sin(self.rs / 29.0)))
        m = self.n3 < self.riv * fl * 0.85; arr[m, :3] = mix('ivory', 'sky', 0.25); arr[m, 3] = 0.85
        q = self.q - GUST_V * tt
        gp = (q + 50000.0) % GUST_L - GUST_L / 2
        # tarlalar, çayırlar, bahçeler: hamle geçerken otların açık yüzü döner (ince taneli açık kuşak), önünde dar bir gölge
        gb = gust_prof(gp) * self.land
        m = self.n1 < gb * 0.62; arr[m, :3] = mix('emerald', 'mustard', 0.42); arr[m, 3] = 0.8
        m = self.n3 < np.exp(-((gp - 60.0) / 26.0) ** 2) * self.land * 0.5; arr[m, :3] = C['petrol']; arr[m, 3] = 0.7
        # buğday: rüzgâr kuşağı içinde iki tonlu çizgisel dalga
        band = gust_prof(gp) * self.wheat
        st = np.sin(2 * math.pi * q / 9.0)
        lt = band * smooth(0.15, 0.75, st) * 0.95
        dk = band * smooth(-0.2, -0.8, st) * 0.75 + self.wheat * np.exp(-((gp - 34.0) / 12.0) ** 2) * 0.45
        m2 = self.n2 < lt; arr[m2, :3] = C['sand']; arr[m2, 3] = 0.92
        m3 = (self.n2 > 0.45) & ((self.n2 - 0.45) * 1.8 < dk); arr[m3, :3] = col('f2_wheat_dk'); arr[m3, 3] = 0.85
        img = rgba_img(arr)
        qblit(canvas, self.node, Mn @ mT(self.box[0], self.box[1]) @ mS(1 / PF) @ mT(self.bb[0], self.bb[1]), a, img=img)

# ------------------------------------------------------------------ sandallar: tek yönde, ağır ağır (dönüş, çevirme yok), uzun iz
def _boat(sc=4):
    u = PF * sc * 1.35
    w, h = int(22 * u), int(20 * u)
    s = Sheet(w, h); cx, by = w / 2, h - 3 * u
    hull = path([((cx - 8 * u, by - 3 * u), (cx - 4 * u, by), (cx + 4 * u, by), (cx + 9 * u, by - 3.5 * u)),
                 ((cx + 9 * u, by - 3.5 * u), (cx + 3 * u, by - 4.5 * u), (cx - 3 * u, by - 4.5 * u), (cx - 8 * u, by - 3 * u))])
    s.shape(poly(hull), 'wood', sh='wood2', hi='peach', seed=3, tk=dict(r=2 * u))
    s.shape(poly([(cx - 0.4 * u, by - 4 * u), (cx + 0.4 * u, by - 4 * u), (cx + 0.4 * u, by - 16 * u), (cx - 0.4 * u, by - 16 * u)]), 'wood2', tone=None)
    s.shape(poly([(cx + 0.6 * u, by - 15.5 * u), (cx + 7 * u, by - 5.5 * u), (cx + 0.6 * u, by - 5 * u)]), 'ivory',
            tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.7 + 0.3, sh='sand', seed=4)
    s.shape(poly([(cx - 0.6 * u, by - 14 * u), (cx - 5.5 * u, by - 5.5 * u), (cx - 0.6 * u, by - 5 * u)]), 'cream', tone=None, sh='sand', sh_rng=(0, 1), seed=5)
    im = s.img().resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return im

def _wake():
    """sandalın ardında uzun, incelen iz: iki ayrılan ince çizgi + ortada köpük; geriye doğru söner (sandal +x'e bakar)"""
    L, Wd = 46.0, 11.0
    w, h = int(L * PF), int(Wd * PF)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = 1 - xx / w                         # 0 sandalda (sağ uç), 1 izin sonunda
    yc = (yy - h / 2) / (h / 2)
    spread = 0.15 + 0.85 * u
    side = np.exp(-((np.abs(yc) - spread * 0.85) / 0.16) ** 2)
    mid = np.exp(-(yc / (0.1 + 0.2 * u)) ** 2) * (1 - u) ** 0.6
    d = (0.75 * side + 0.9 * mid) * (1 - u) ** 1.3
    m = noise_raw(h, w, 1, 7) < d * 0.85
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['ivory']; out[..., 3] = m * 0.8
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.5)
    return rgba_img(out)

BOATS = [  # düzlemde başlangıç ve bitiş (T0 -> T1 boyunca doğrusal), ölçek
    ((-222.0, -62.0), (-112.0, -100.0), 1.0),
    ((-96.0, -126.0), (-164.0, -150.0), 0.9),
    ((-178.0, -24.0), (-138.0, -36.0), 0.75),
]

# ------------------------------------------------------------------ kasaba bacalarından ince duman (yükselir, rüzgârla sola kayar, söner)
def _puff():
    r = 5.0 * PF
    n = int(r * 2.6 + 6)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, (yy - n / 2) * 1.15) / r
    dens = np.clip(1 - d, 0, 1) ** 0.8 * 0.8
    m = noise_raw(n, n, 2, 31) < dens
    sh = noise_raw(n, n, 3, 32) < smooth(-0.2, 0.9, (yy - n / 2) / r) * 0.45
    out = np.zeros((n, n, 4), np.float32); out[..., :3] = C['ivory']; out[sh, :3] = mix('sand', 'lav', 0.4)
    out[..., 3] = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.6) * 0.85
    return rgba_img(out)

# ------------------------------------------------------------------ ekran <-> dünya (ön plan yerleşimi için; düzlem yükselmesi hariç)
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

def pw2s(wx, wy, t):
    """düzlem noktası (dünya, yükselme öncesi) -> ekran"""
    return w2s(1.0, wx, MAN[1] + (wy - MAN[1]) * gplane(t), t)

# ------------------------------------------------------------------ ön plan (alt bölüm; mana bandının DIŞINDA)
def _bfly_wing():
    """tek (sol) kanat, kökü sağ kenarda; A'daki kelebeğin aynısı"""
    w, h = 36, 42
    s = Sheet(w, h)
    up = path([((w - 1, 19), (w - 11, 5), (9, 0), (4, 9)), ((4, 9), (1, 17), (15, 21), (w - 1, 21))])
    lo = path([((w - 1, 22), (23, 23), (9, 31), (13, 38)), ((13, 38), (19, 41), (29, 33), (w - 1, 25))])
    s.shape(poly(up), 'mustard', sh='coral', hi='cream', seed=880, tk=dict(r=6), hi_amt=0.4)
    s.shape(poly(lo), 'coral', sh=cn('madder'), seed=881, tk=dict(r=5))
    s.shape(ellipse(10, 10, 3.2, 3.2), 'cream', tone=None)
    return s.img()

def _bfly_body():
    s = Sheet(10, 28)
    s.shape(ellipse(5, 14, 2.6, 10), 'deep', tone=None)
    return s.img()

def _meta_cached(name, fn):
    return cached(name, lambda: (lambda r: (rgba_img(r[0]), dict(box=list(r[1]))))(fn()), meta=True)

def build():
    L = []
    mimg, mmeta = _meta_cached('f2_meadow3', _meadow)
    L.append(sprite_node(mimg, mmeta['box']))
    hiimg, _ = _meta_cached('f2_meadow4_hi', lambda: _meadow(lift=0.36))
    L.append(PNode(None, hook=MeadowWind(hiimg, MEADOW_BOX).hook))
    for (x, y, r, sd, kind) in MTREES:
        sh = cached(f'f2_mtsh4_{sd}_{int(r)}', lambda r=r, sd=sd: _tree_shadow(r, sd))
        L.append(PNode(sh, anchor=(sh.width / 2, sh.height / 2), pos=(x, y + r * 0.31), scale=1 / PF))
    # adamın gölgesi: çayırda, sol alta (bezin ALTINDA kalır; krem kenar üstüne gri leke düşmez)
    msh = cached('f2_mansh2', lambda: rgba_img(_blob_shadow(150 * 1.2, 30, dens=0.7, color=mix('deep', 'petrol', 0.35), seed=8, alpha=0.6)))
    L.append(PNode(msh, anchor=(msh.width / 2, msh.height / 2), pos=(MAN[0] - 30, MAN[1] + 2)))
    # sofra bezi: gölge, halkalar (radyal öteleme), iç zemin (katı öteleme + maske), kıvrım dalgası
    sh, smeta = _meta_cached('f2_cloth_sh', _cloth_shadow)
    L.append(PNode(None, hook=RingFX(sh, tuple(smeta['box']), RC * (1 + OPEN_AMT * 1.1) * 1.03 + 30).hook))
    rimg, rmeta = _meta_cached('f2_rings', _rings)
    L.append(PNode(None, hook=RingFX(rimg, tuple(rmeta['box']), RC * (1 + OPEN_AMT * 1.1) * 1.03 + 8).hook, name='cloth_rings'))
    fimg, fmeta = _meta_cached('f2_field', _field_full)
    L.append(PNode(None, hook=FieldFX(to_arr(fimg), tuple(fmeta['box'])).hook, name='cloth_field'))
    rdk = rgba_img(_shade_variant(to_arr(rimg))); fdk = _shade_variant(to_arr(fimg), seed=22)
    L.append(PNode(None, hook=ClothWind(RingFX(rdk, tuple(rmeta['box']), RC * (1 + OPEN_AMT * 1.1) * 1.03 + 8), FieldFX(fdk, tuple(fmeta['box']))).hook, name='cloth_wind'))
    rpimg, rpmeta = cached('f2_ripple3', _ripple, meta=True)
    box = rpmeta['box']
    L.append(PNode(rpimg, anchor=((CC[0] - box[0]) * PF, (CC[1] - box[1]) * PF), pos=ccen, scale=lambda t: ripple_r(t) / PF, alpha=ripple_a, blend='mul',
                   visible=lambda t: T_OPEN < t < T_OPEN + 0.95))
    # dizlerin kumaşa değdiği yerde ince temas gölgesi (kumaş tonunda, düşük alfa)
    ksh = cached('f2_kneesh', lambda: rgba_img(_blob_shadow(46 * PF, 7 * PF, dens=0.75, color='wood2', seed=12, alpha=0.4)))
    L.append(PNode(ksh, anchor=(ksh.width / 2, ksh.height / 2), pos=(MAN[0] + 108, MAN[1] - 14), scale=1 / PF))
    # dünya (bezle birlikte taşınır)
    ssh, ssm = cached('f2_slab_sh', _slab_shadow, meta=True)
    bx_ = ssm['box']
    L.append(PNode(ssh, anchor=(0, 0), pos=lambda t: (bx_[0] + wshift(t)[0], bx_[1] + wshift(t)[1]), scale=1 / PF))
    simg, sm = cached('f2_slab2', _slab, meta=True)
    bx2 = sm['box']
    L.append(PNode(simg, anchor=(0, 0), pos=lambda t: (bx2[0] + wshift(t)[0], bx2[1] + wshift(t)[1]), scale=1 / PF))
    L.append(PNode(None, pos=wshift, hook=SlabFX()))
    # sandallar ve izleri (tek yönde; yön değişmez)
    bimg = cached('f2_boat2', _boat); wimg = cached('f2_wake2', _wake)
    def boat_pos(j):
        (u0, v0), (u1, v1), _ = BOATS[j]
        def f(t):
            x = clamp((t - T0) / (T1 - T0))
            u = u0 + (u1 - u0) * x; v = v0 + (v1 - v0) * x + 1.2 * math.sin(2 * math.pi * t / 3.7 + j)
            px, py = P2W(u, v); dx, dy = wshift(t)
            return (px + dx, py + dy)
        return f
    upr = []
    for j, ((u0, v0), (u1, v1), bs) in enumerate(BOATS):
        dxw, dyw = (u1 - u0), (v1 - v0) * KP
        flip = -1 if dxw < 0 else 1
        ang = math.degrees(math.atan2(dyw, abs(dxw))) * (1 if flip > 0 else -1)
        f = boat_pos(j)
        L.append(PNode(wimg, anchor=(wimg.width, wimg.height / 2), pos=f, scale=bs / PF, sx=flip, rot=ang,
                       alpha=lambda t, j=j: 0.85 + 0.15 * math.sin(2 * math.pi * t / 2.3 + j)))
        upr.append((P2W(u0, v0)[1], Node(bimg, anchor=(bimg.width / 2, bimg.height - 3), pos=ppos(f), scale=bs / PF, sx=flip,
                                          rot=lambda t, j=j, ang=ang: ang * 0.5 + 1.5 * math.sin(2 * math.pi * t / (2.3 + j * 0.4) + j))))
    # dikey öğeler: tabana göre sıralı (dağlar, sandallar, duman, yığınlar, ağaçlar, adam)
    for (u, v, wd, ht, sd) in PEAKS:
        img = cached(f'f2_peak{sd}', lambda wd=wd, ht=ht, sd=sd: _peak(wd, ht, sd))
        x, y = P2W(u, v)
        upr.append((y, Node(img, anchor=(img.width / 2, img.height - 3), pos=ppos(lambda t, x=x, y=y: (x + wshift(t)[0], y + wshift(t)[1])), scale=1 / PF)))
    # baca dumanı (kasabanın üç evi)
    homes = sm.get('homes', [])
    puff = cached('f2_puff', _puff)
    chosen = sorted(homes, key=lambda p: (p[0] - TOWN_C[0] - 8) ** 2 + (p[1] - TOWN_C[1] + 6) ** 2)[:7][::3][:3]
    for ci, (hu, hv) in enumerate(chosen):
        hx_, hy_ = P2W(hu, hv)
        for k_ in range(5):
            def ppuff(t, hx_=hx_, hy_=hy_, k_=k_, ci=ci):
                ph = ((t - T0) / 3.4 + k_ / 5.0 + ci * 0.31) % 1.0
                bx, by = ppos((hx_ + wshift(t)[0], hy_ + wshift(t)[1]))(t)
                return (bx + 1.5 - 13.0 * ph ** 1.2, by - 9.0 - 24.0 * ph)
            def spuff(t, k_=k_, ci=ci):
                ph = ((t - T0) / 3.4 + k_ / 5.0 + ci * 0.31) % 1.0
                return (0.35 + 0.95 * ph) / PF
            def apuff(t, k_=k_, ci=ci):
                ph = ((t - T0) / 3.4 + k_ / 5.0 + ci * 0.31) % 1.0
                return 0.62 * math.sin(math.pi * ph) ** 1.3
            upr.append((hy_ - 0.5, Node(puff, anchor=(puff.width / 2, puff.height / 2), pos=ppuff, scale=spuff, alpha=apuff)))
    # yığınlar
    for i, (ad, fr, kind, t0) in enumerate(HEAPS):
        img = cached(f'f2_hp4_{i}_{kind}', lambda kind=kind, i=i: _heap2(kind, 30 + i))
        a_ = math.radians(ad)
        def hpos(t, a_=a_, fr=fr):
            rr = RC * fr + 0.55 * open_dr(t)
            cx, cy = ccen(t)
            return ppos((cx + rr * math.cos(a_), cy + rr * math.sin(a_) * KP))(t)
        upr.append((P2W(RC * fr * math.cos(a_), RC * fr * math.sin(a_))[1],
                    Node(img, anchor=(img.width / 2, img.height - 3), pos=hpos, scale=lambda t, t0=t0: HEAP_S * pop(t, t0, 0.15) / PF)))
    for (x, y, r, sd, kind) in MTREES:
        img = cached(f'f2_mt3_{sd}_{kind}_{int(r)}', lambda r=r, sd=sd, kind=kind: mtree_img(r, sd, kind))
        upr.append((y, Node(img, anchor=(img.width / 2, img.height / 2 + CROWN_BASE * r * PF), pos=ppos((x, y + r * 0.31)), scale=1 / PF,
                            rot=lambda t, x=x, y=y, sd=sd: 1.6 * math.sin(2 * math.pi * t / (3.1 + sd * 0.13) + sd) - 3.2 * gust(x, y, t),
                            sx=lambda t, x=x, y=y: 1.0 + 0.02 * gust(x, y, t))))
    upr.append((MAN[1], kneel_figure(pose, ppos(MAN))))
    upr.sort(key=lambda q: q[0])
    L += [n for _, n in upr]
    # çayır örtüsü: bütün öğeler zemin düzlemine dikili (ppos, d=1); çekilişte zeminle birlikte küçülür, yüzmez, dibi görünmez
    CV = cover_sprites()
    lay = cover_layout()
    for (y, x, nm, sc_) in lay:                      # önce bütün dip gölgeleri
        if nm[0] == 'r': continue
        sp = CV['s1' if nm[0] in 'ab' else 's0']
        L.append(PNode(sp, anchor=(sp.width / 2, sp.height / 2), pos=(x - 8 * sc_, y - 1), scale=sc_ / CK * (0.7 if nm[0] == 'f' else 1.0)))
    AMP = {'d': (2.6, 8.0), 'a': (3.2, 11.0), 'b': (2.8, 10.0), 'c': (2.8, 9.0), 'f': (3.4, 9.0), 'r': (0.0, 0.0)}
    for i, (y, x, nm, sc_) in enumerate(lay):
        im = CV[nm]; a0, a1 = AMP[nm[0]]
        def wv(t, x=x, y=y, i=i, a0=a0, a1=a1):
            return 0.0 if a0 == 0 else a0 * math.sin(2 * math.pi * t / (2.3 + (i % 5) * 0.3) + i * 1.7) - a1 * gust(x, y, t) - 1.0
        L.append(Node(im, anchor=(im.width / 2, im.height - (6 if nm[0] == 'r' else 2)), pos=ppos((x, y)), rot=wv, scale=sc_ / CK))
    L.append(PNode(None, hook=GrassWind().hook, name='grass_wind'))
    wing = cached('f2_bwing', _bfly_wing); bbody = cached('f2_bbody', _bfly_body); bw, bh = wing.size
    for k_, (x0, y0, per) in enumerate([(300.0, 1690.0, 7.4), (800.0, 1740.0, 8.6)]):
        def bpos(t, x0=x0, y0=y0, per=per, k_=k_):
            a_ = 2 * math.pi * (t - T0) / per + k_ * 2.0
            wx, wy = ppos((x0, y0))(t)
            return (wx + 100 * math.sin(a_) + 20 * math.sin(3.1 * a_), wy - 40 - 26 * math.sin(2 * a_ + 0.5) - 9 * math.sin(5.3 * a_))
        # kanat eni sürekli değişir, hiç %28'in altına inmez (yanıp sönme yok)
        flap = lambda t, k_=k_: 0.28 + 0.72 * abs(math.cos(math.pi * (t - T0) / 0.36 + k_))
        L.append(Node(None, pos=bpos, rot=lambda t, per=per, k_=k_: 14 * math.cos(2 * math.pi * (t - T0) / per + k_ * 2.0), scale=0.55, children=[
            Node(wing, anchor=(bw, bh / 2), sx=flap), Node(wing, anchor=(bw, bh / 2), sx=(lambda t, f=flap: -f(t))),
            Node(bbody, anchor=(bbody.width / 2, bbody.height / 2))]))
    return F2Shot(T0, T1, Camera(cam, ref=REF), L, bg=(24, 70, 60))
