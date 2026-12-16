# PLAN E (44.9–59.9): "Sonra manevî çok rızık ve nimetler isteyen insaniyeti sana verdiğinden âlem-i mülk ve melekût gibi
# geniş bir sofra-i nimet, o mide-i insaniyetin önüne ve aklın eli yetişecek nisbette sana açmıştır."
# Fikir: gece, aynı tepe. Adam diz çökmüş, dizlerinde kitap (kapak #D68661, sayfalarda yazı yok), yanında pirinç fener.
# Fener yanar, kitap açılır (insaniyetin manevî rızkı). Kamera adamdan yıldızlı âleme yükselir: samanyolu, ay, uzak dağlar,
# karanlık vadide minik köy ışıkları (âlem bir sofra). Sonra adama iner: fenerin sıcak ışık dairesi tepenin üstünde genişler ve
# bir sınırda durur (aklın eli yetişecek nisbette); dairenin içinde çiçek ve meyveler görünür; adam sayfa çevirir.
# Edep: gök âlem-i mülktür (Allah'a işaret değil): yukarıdan inen ışık, ışın, takımyıldız çizgisi, hale yok. Yıldızlar yuvarlak
# tane noktaları (artı/ışın biçimli parıltı yok), pırıltı yavaş ve flaşsız. Ay adamın başının arkasına hiçbir an gelmez.
# Fenerin ışığı yalnız fenerin çevresinde ve yerde; yukarı doğru ışın yok. Kitapta yazı yok. Hilal + yıldız birleşimi yok (ay şişkin).
import math, os, json, numpy as np, cv2
from PIL import Image
from lib import *
import lib
from engine import Node, Camera, Shot, draw_node, blit, mT, mS, mR
from scenery import grass_img, flower_img, fruit_img

T0, T1 = 44.9, 59.9
REF = (574.0, 964.0)          # kameranın ilk merkezi (paralaks referansı)
KF = 1.5                      # figür/kitap çizim çözünürlüğü
MAN = (460.0, 1000.0)         # adamın kökü (diz-kalça tabanı), dünya
FIG_S = 1.05                  # figür ölçeği (figure.py biriminde)
LAMP = (712.0, 1010.0)        # fener tabanı (dünya)
POOL_C = (712.0, 1012.0)      # ışık dairesinin merkezi (yerde)
POOL_RX, POOL_RY = 405.0, 74.0  # dairenin son sınırı (perspektifte elips)
POOL_R0 = 0.36                # fener yanınca ilk küçük daire (oran)

T_LAMP, T_BOOK, T_RISE, T_MW, T_DESC, T_POOL, T_PAGE = 45.7, 46.8, 47.9, 51.3, 54.6, 55.7, 58.9
T_BLOOM = (57.7, 58.05, 58.4)

EVENTS = [
    (44.9, 'cut', 'gece, aynı tepe: adam diz çökmüş, dizlerinde kapalı kitap, yanında sönük pirinç fener; üstte yıldızlar'),
    (45.7, 'main', 'fener yanar: sıcak ışıma yalnız fenerin çevresinde ve yerde küçük bir daire'),
    (46.8, 'main', 'adam kitabı açar (kapak elle çevrilir)'),
    (47.9, 'camera', 'kamera adamdan yıldızlı âleme yükselir: samanyolu, ay, dağlar, vadide köy ışıkları (47.9-50.9)'),
    (51.3, 'main', 'samanyolu hafifçe belirginleşir (51.3-52.6)'),
    (54.6, 'camera', 'kamera adama geri iner (54.6-57.5)'),
    (55.7, 'main', 'aklın eli yetişecek nisbette: fenerin ışık dairesi tepenin üstünde genişler ve bir sınırda durur (55.7-57.0)'),
    (57.7, 'group', 'dairenin içinde çiçek ve meyveler görünür (57.7 çiçekler, 58.05 nar, 58.4 üzüm ve çiçekler)'),
    (58.9, 'main', 'adam sayfa çevirir'),
]
SFX = [(45.7, 'glow', 0.32), (46.8, 'paper', 0.34), (47.9, 'whoosh_soft', 0.48), (51.3, 'chime_soft', 0.16),
       (54.6, 'whoosh_soft', 0.44), (55.7, 'glow', 0.3), (57.7, 'pop_soft', 0.3), (58.05, 'pop_soft', 0.27),
       (58.4, 'pop_soft', 0.27), (58.9, 'paper', 0.3)]

# ------------------------------------------------------------------ renkler (yerel genişletme; C'ye 'e_' önekiyle eklenir)
def mixc(a, b, k):
    a = C[a] if isinstance(a, str) else a; b = C[b] if isinstance(b, str) else b
    return (a * (1 - k) + b * k).astype(np.float32)
_LOC = dict(
    bookc=hx('#D68661'), brass=hx('#D9A441'), ember=hx('#FFD58A'), flame=hx('#FFF3D6'), madder=hx('#A8473A'),
)
_LOC['bookd'] = mixc(_LOC['bookc'], 'wood2', 0.5)
_LOC['brassd'] = mixc(_LOC['brass'], 'wood2', 0.55)
_LOC['brassdd'] = mixc('wood2', 'deep', 0.45)
_LOC['moon'] = mixc('lav', 'sky', 0.45)               # ay ışığı kenar tanesi (serin)
_LOC['moonhi'] = mixc('lav', 'ivory', 0.5)
_LOC['sky0'] = mixc('deep', 'night', 0.35)            # gök tepe
_LOC['sky1'] = mixc('night', 'indigo', 0.28)          # gök orta
_LOC['skyh'] = mixc('indigo', 'lav', 0.32)            # ufuk ışıması
_LOC['mtnf'] = mixc('night', 'indigo', 0.62)          # uzak dağ
_LOC['mtnn'] = mixc('deep', 'night', 0.55)            # yakın dağ
_LOC['land'] = mixc('deep', 'petrol', 0.3)
_LOC['land2'] = mixc('night', 'petrol', 0.45)
_LOC['fieldA'] = mixc('night', 'leaf2', 0.30)
_LOC['fieldB'] = mixc('deep', 'petrol', 0.45)
_LOC['fieldC'] = mixc('night', 'petrol', 0.30)
_LOC['fieldD'] = mixc('deep', 'leaf2', 0.40)
_LOC['grass'] = mixc('petrol', 'deep', 0.38)
_LOC['grassL'] = mixc('leaf2', 'night', 0.3)          # ay ışığında ot
_LOC['grassD'] = mixc('deep', 'petrol', 0.25)
_LOC['litg'] = mixc('emerald', 'mustard', 0.38)       # fener ışığında ot
_LOC['litg2'] = mixc('leaf2', 'mustard', 0.3)
_LOC['warm'] = mixc('mustard', 'gold', 0.5)
_LOC['window'] = hx('#FFCF6E')
_LOC['glass'] = mixc('night', 'indigo', 0.5)
for _k, _v in _LOC.items(): C['e_' + _k] = _v
def col(c): return C[c] if isinstance(c, str) else c
def cn(n): return 'e_' + n

# ------------------------------------------------------------------ küçük yardımcılar
def sway(amp, per, ph=0.0):
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph)

def K(f, k):
    return lambda d, s: f(d, s * k)

def layers_paint(h, w, base, layers, ox=0, oy=0, soft=0.45):
    """S-033: düz taban + yoğunluk alanlarına göre tane katmanları. layers: [(renk, yoğunluk, tohum)]"""
    out = np.empty((h, w, 3), np.float32); out[:] = col(base)
    for c, dens, sd in layers:
        m = noise(h, w, sd, ox, oy) < dens
        out[m] = col(c)
    if soft: out = cv2.GaussianBlur(out, (0, 0), soft)
    return out

def stamp(dst, img, x, y, ax=0.5, ay=1.0):
    a = img if isinstance(img, np.ndarray) else np.asarray(img, np.float32) / 255.0
    h, w = a.shape[:2]
    over(dst, a, int(round(x - w * ax)), int(round(y - h * ay)))

def to_arr(img): return np.asarray(img, np.float32) / 255.0

def fbm(h, w, scale, seed, octaves=3):
    """düşük frekanslı yumuşak gürültü (0..1)"""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = scale / (2 ** o)
        gh, gw = max(2, int(h / s) + 3), max(2, int(w / s) + 3)
        g = rng.random((gh, gw)).astype(np.float32)
        up = cv2.resize(g, (int(gw * s), int(gh * s)), interpolation=cv2.INTER_CUBIC)[:h, :w]
        out += up * amp; tot += amp; amp *= 0.5
    out /= tot
    return np.clip((out - out.mean()) / (out.std() * 3.2 + 1e-6) + 0.5, 0, 1)

def tone_dir(A, L, r):
    """biçimin siluetinden yüzey normali; L=(x sağ, y aşağı, z bakan) ışık yönü"""
    L = np.array(L, np.float32); L /= np.linalg.norm(L)
    ks = int(r * 2) | 1
    B = cv2.GaussianBlur(A, (ks, ks), r / 2.2)
    gy, gx = np.gradient(B)
    nx, ny = -gx * r * 2.2, -gy * r * 2.2
    nn = np.sqrt(nx * nx + ny * ny + 1)
    t = (nx * L[0] + ny * L[1] + L[2]) / nn
    return np.clip((t - 0.2) / 0.8, 0, 1)

def rim(arr, color, width, dens, seed, dirx=1.0, diry=-0.8, alpha_only=False):
    """ışığa bakan kenarda taneli renk bandı (dir: ışığın geldiği yön)"""
    A = arr[..., 3]; h, w = A.shape
    nrm = math.hypot(dirx, diry); dx, dy = dirx / nrm * width, diry / nrm * width
    sh = cv2.warpAffine(A, np.float32([[1, 0, -dx], [0, 1, -dy]]), (w, h), borderValue=0)
    band = cv2.GaussianBlur(np.clip(A - sh, 0, 1), (0, 0), 0.7)
    m = (noise_raw(h, w, seed % 4, seed) < band * dens) & (A > 0.5)
    out = arr.copy()
    out[m, :3] = col(color)
    return out

NIGHT_M = np.array([0.48, 0.53, 0.70], np.float32)
def night_grade(arr, k=1.0):
    out = arr.copy()
    rgb = arr[..., :3]
    lum = (rgb * np.array([0.3, 0.55, 0.15], np.float32)).sum(-1, keepdims=True)
    g = np.clip((rgb * 0.55 + lum * 0.45) * NIGHT_M + C['night'] * 0.16, 0, 1)
    out[..., :3] = arr[..., :3] * (1 - k) + g * k
    return out

WARM_M = np.array([1.20, 0.98, 0.70], np.float32)
def lit_overlay(day, L=(0.78, 0.42, 0.42), r=10, lo=0.32, hi=0.92, strength=1.0, seed=5, rim_w=2.4, rim_d=0.8, base=0.0, yfall=0.0):
    """fener ışığı kaplaması: gündüz renkleri sıcak tonla, ışığa bakan yüzlerde tane yoğunluğuyla; kenarda kor tanesi"""
    A = day[..., 3]; h, w = A.shape
    t = tone_dir(A, L, r)
    dens = np.clip(smooth(lo, hi, t) * strength + base, 0, 1)
    yf = np.ones((h, 1), np.float32)
    if yfall:
        ys = np.nonzero(A.max(1) > 0.5)[0]
        yy = (np.arange(h, dtype=np.float32)[:, None] - ys.min()) / max(1, ys.max() - ys.min())
        yf = smooth(yfall, 1.0, yy) ** 0.8
    dens = dens * yf
    m = (noise_raw(h, w, (seed + 1) % 4, seed * 3 + 11) < dens) & (A > 0.5)
    out = np.zeros_like(day)
    out[..., :3] = np.clip(day[..., :3] * WARM_M + C['e_ember'] * 0.12, 0, 1)
    out[..., 3] = m.astype(np.float32) * A
    # en kenarda kor/altın tane (sıcak ışığın imzası)
    Ln = np.array(L[:2], np.float32); Ln /= np.linalg.norm(Ln)
    sh = cv2.warpAffine(A, np.float32([[1, 0, -Ln[0] * rim_w], [0, 1, -Ln[1] * rim_w]]), (w, h), borderValue=0)
    band = cv2.GaussianBlur(np.clip(A - sh, 0, 1), (0, 0), 0.6)
    m2 = (noise_raw(h, w, (seed + 2) % 4, seed * 5 + 3) < band * rim_d * min(1.0, strength * 1.2) * yf) & (A > 0.5)
    out[m2, :3] = C['e_ember']; out[m2, 3] = A[m2]
    out[..., :3] = cv2.GaussianBlur(out[..., :3], (0, 0), 0.35)
    return out

# ------------------------------------------------------------------ figür (C'deki diz çökmüş adamın aynı biçimi; gece renkleri)
def _day_parts(k=KF):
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
    P_['head'] = (s.a.copy(), (58 * k, 116 * k))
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
    s.shape(K(poly(path([((22, 284), (18, 270), (30, 262), (46, 264)), ((46, 264), (60, 268), (62, 282), (54, 288)),
                         ((54, 288), (40, 290), (26, 290), (22, 284))])), k), 'hair', tone=None)
    full = s.a.copy()
    h, w = full.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    belt_top = 160 - 4 * (xx - 42) / 86
    lap_m = smooth(-0.6, 0.6, yy - belt_top)
    ext = 6 + 26 * np.clip((xx - 42) / 90, 0, 1)
    tor_m = 1 - smooth(-0.6, 0.6, yy - belt_top - ext)
    lap = full.copy(); lap[..., 3] *= lap_m
    tor = full.copy(); tor[..., 3] *= tor_m
    P_['lap'] = (lap, (85 * k, 288 * k))
    P_['torso'] = (tor, (82 * k, 166 * k))
    for nm, base, sh in (('near', 'robe', 'robe2'), ('far', 'robe2', 'deep')):
        s = sheet(64, 128)
        s.shape(K(poly(path([((14, 14), (14, 2), (46, 2), (46, 14)), ((46, 14), (48, 60), (46, 100), (44, 116)),
                             ((44, 116), (36, 124), (24, 124), (16, 116)), ((16, 116), (12, 90), (12, 50), (14, 14))])), k),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=11, tk=dict(r=12 * k))
        P_['uarm_' + nm] = (s.a.copy(), (30 * k, 14 * k))
        s = sheet(64, 140)
        s.shape(K(poly(path([((14, 12), (14, 2), (46, 2), (46, 12)), ((46, 12), (47, 50), (46, 86), (44, 96)),
                             ((44, 96), (30, 100), (20, 100), (16, 96)), ((16, 96), (13, 60), (13, 30), (14, 12))])), k),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=12, tk=dict(r=12 * k))
        s.shape(K(ellipse(31, 112, 13, 17), k), 'skin' if nm == 'near' else 'skin2', sh='skin2' if nm == 'near' else 'wood', seed=13, tk=dict(r=6 * k))
        P_['farm_' + nm] = (s.a.copy(), (30 * k, 10 * k))
    s = Sheet(int(16 * k), int(14 * k)); c = (8 * k, 7 * k)
    s.shape(ellipse(c[0], c[1], 4.6 * k, 5.2 * k), 'skin', tone=lambda A, xa, ya: np.full_like(A, 0.62), sh='skin2', hi='peach', seed=3)
    s.shape(poly([(c[0] - 3.2 * k, c[1] + 0.2 * k), (c[0] + 3.0 * k, c[1] - 0.2 * k), (c[0] + 3.0 * k, c[1] + 0.9 * k), (c[0] - 3.2 * k, c[1] + 1.1 * k)]),
            'deep', tone=None)
    P_['lid'] = (s.a.copy(), (8 * k, 7 * k))
    return P_

# fener ışığının her parçaya göre şiddeti ve yönü (x sağ, y aşağı, z bakan): fener adamın sağ önünde, aşağıda
LITCFG = {'head': dict(L=(0.80, 0.55, 0.30), r=9, strength=0.55, lo=0.42, rim_d=0.55),
          'torso': dict(L=(0.85, 0.40, 0.35), r=12, strength=0.7, lo=0.48, rim_d=0.75, yfall=0.3),
          'lap': dict(L=(0.82, 0.05, 0.4), r=9, strength=0.85, lo=0.55, rim_d=0.9),
          'uarm_near': dict(L=(0.75, 0.35, 0.45), r=9, strength=0.8, lo=0.3),
          'farm_near': dict(L=(0.65, 0.45, 0.55), r=8, strength=1.0, lo=0.26, base=0.08),
          'uarm_far': dict(L=(0.8, 0.3, 0.3), r=9, strength=0.35, lo=0.45, rim_d=0.4),
          'farm_far': dict(L=(0.7, 0.4, 0.4), r=8, strength=0.55, lo=0.38, rim_d=0.5),
          'lid': dict(L=(0.6, 0.5, 0.6), r=3, strength=0.5, lo=0.3)}
FIG_NAMES = ['head', 'lap', 'torso', 'uarm_near', 'farm_near', 'uarm_far', 'farm_far', 'lid']

_FP = None
def fig_parts():
    """(gece, fener kaplaması, çapa) — e_fig_*_n.png / e_fig_*_l.png olarak önbellekte"""
    global _FP
    if _FP is not None: return _FP
    p = os.path.join(lib.ASSET_DIR, 'e_fig_meta.json')
    have = os.path.exists(p) and all(os.path.exists(os.path.join(lib.ASSET_DIR, f'e_fig_{n}_{v}.png')) for n in FIG_NAMES for v in 'nl')
    if have:
        meta = json.load(open(p))
        _FP = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'e_fig_{n}_n.png')).copy(),
                   Image.open(os.path.join(lib.ASSET_DIR, f'e_fig_{n}_l.png')).copy(), tuple(meta[n])) for n in FIG_NAMES}
        return _FP
    D = _day_parts()
    _FP = {}; meta = {}
    for i, n in enumerate(FIG_NAMES):
        day, anc = D[n]
        nt = night_grade(day)
        far = n.endswith('far')
        nt = rim(nt, cn('moon'), width=2.4 * KF, dens=0.35 if far else 0.62, seed=40 + i, dirx=0.75, diry=-1.0)
        if n == 'head':  # takkenin üstünde ay ışığı biraz daha belirgin
            nt = rim(nt, cn('moonhi'), width=1.4 * KF, dens=0.45, seed=60, dirx=0.4, diry=-1.0)
        cfg = dict(LITCFG[n]); cfg['r'] = cfg['r'] * KF
        lt = lit_overlay(day, seed=70 + i, rim_w=2.2 * KF, **cfg)
        im_n, im_l = rgba_img(nt), rgba_img(lt)
        im_n.save(os.path.join(lib.ASSET_DIR, f'e_fig_{n}_n.png')); im_l.save(os.path.join(lib.ASSET_DIR, f'e_fig_{n}_l.png'))
        meta[n] = list(anc); _FP[n] = (im_n, im_l, tuple(anc))
    json.dump(meta, open(p, 'w'))
    return _FP

# iskelet (figure.py birimi; kök = diz-kalça tabanı)
HIP = np.array([-3.0, -122.0])
SH_LOC = np.array([2.0, -114.0])      # kalçadan omuza (gövde yerel)
L_UP, L_FORE = 98.0, 102.0
def _rot(v, a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
def shoulder(lean, breath=1.0):
    return HIP + _rot(SH_LOC * np.array([1, breath]), lean)
def ik2(sh, target, L1=L_UP, L2=L_FORE, elbow_down=True):
    dx, dy = target[0] - sh[0], target[1] - sh[1]
    d = max(1e-3, min(math.hypot(dx, dy), L1 + L2 - 0.5))
    av = math.degrees(math.atan2(-dx, dy))
    al = math.degrees(math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)))
    be = math.degrees(math.acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)))
    best = None
    for sgn in (1, -1):
        a1 = av + sgn * al
        a2 = a1 - sgn * (180 - be)
        ey = sh[1] + L1 * math.cos(math.radians(a1))
        if best is None or (ey > best[0]) == elbow_down: best = (ey, a1, a2)
    return best[1], best[2]
def arm_angles(lean, br, target):
    a1, a2 = ik2(shoulder(lean, br), target)
    return a1 - lean, a2 - a1

# ------------------------------------------------------------------ kitap (3/4 görünüş; kapak #D68661; sayfalarda yazı yok)
BK_O = np.array([58.0, -104.0])   # sırtın başı (kök koordinatı, figure.py birimi)
BK_ROT = -11.0                    # kitabın uzak ucu okuyucuya doğru kalkık
BL, BW, BTH = 62.0, 42.0, 6.5     # sırt uzunluğu, yarım genişlik, sayfa bloğu kalınlığı
EL_Y, EL_Z, SH_Z = 0.94, 0.40, 0.12
def bproj(x, y, z):
    """kitap yerel 3B (x sırt boyunca, y yukarı, z kameraya) -> kitap düzlemi 2B (sağ, aşağı)"""
    return (x + SH_Z * z, -y * EL_Y + z * EL_Z)
def bk_world(x, y, z):
    u, v = bproj(x, y, z)
    return BK_O + _rot(np.array([u, v]), BK_ROT)

BK_PAD = (24.0, 52.0)             # sprite içinde (0,0,0) noktasının yeri (figure birimi)
def _book_sheet():
    return Sheet(int((BL + 40) * KF), int((BW * 2 + 52) * KF))

def _bpoly(pts3):
    return [((bproj(*p)[0] + BK_PAD[0]) * KF, (bproj(*p)[1] + BK_PAD[1]) * KF) for p in pts3]

def _page_surface(zsign, y0, n=18, lift=3.2):
    """sayfa yüzeyi: sırttan dışa hafif kabarık; zsign +1 yakın yarı, -1 uzak yarı"""
    zs = np.linspace(0, BW, n)
    ys = y0 + lift * np.sin(np.pi * np.clip(zs / BW, 0, 1) ** 0.7) * (1 - 0.25 * zs / BW)
    return zs * zsign, ys

def book_img(state, ph=0.0, lit=True):
    """state: 'closed' | 'opening' (ph 0..1) | 'open' | 'turn' (ph 0..1). Gündüz renkleriyle çizilir, sonra gece/sıcak işlenir.
    Dönüş float RGBA (sprite), elin tutacağı kenar noktası (kitap 3B)"""
    s = _book_sheet()
    cov_t = lambda A, xa, ya: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.9 + 0.1, 0, 1)
    page_t = lambda A, xa, ya: np.clip(0.55 + 0.45 * tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])), 0, 1)
    def cover_flat(zsign, y=0.0, d=1.6):
        z1 = (BW + 1.5) * zsign
        q = _bpoly([(-1.5, y, 0), (BL + 1.5, y, 0), (BL + 1.5, y, z1), (-1.5, y, z1)])
        q2 = _bpoly([(-1.5, y - d, 0), (BL + 1.5, y - d, 0), (BL + 1.5, y - d, z1), (-1.5, y - d, z1)])
        s.shape(poly(q2), cn('bookd'), tone=None)
        s.shape(poly(q), cn('bookc'), tone=cov_t, sh=cn('bookd'), hi='peach', seed=301, sh_rng=(0.35, 1.0), hi_amt=0.4)
    def block(zsign, th):
        # yakın kenar yüzü (sayfa kenarları) ve üst sayfa
        zz = BW * zsign
        if zsign > 0:
            side = _bpoly([(0, 0.4, zz), (BL, 0.4, zz), (BL, th, zz), (0, th, zz)])
            s.shape(poly(side), 'sand', tone=lambda A, xa, ya: np.full_like(A, 0.6), sh='peach', hi='cream', seed=302, sh_rng=(0.3, 0.9), hi_amt=0.4)
            for j in range(1, int(th) + 1, 2):
                ln = _bpoly([(0.5, j * 0.9 + 0.3, zz + 0.01), (BL - 0.5, j * 0.9 + 0.3, zz + 0.01), (BL - 0.5, j * 0.9 + 0.75, zz + 0.01), (0.5, j * 0.9 + 0.75, zz + 0.01)])
                s.shape(poly(ln), 'peach', tone=None)
        end = _bpoly([(BL, 0.4, 0), (BL, 0.4, zz), (BL, th, zz), (BL, th, 0)])
        s.shape(poly(end), 'sand', tone=lambda A, xa, ya: np.full_like(A, 0.45), sh='peach', seed=303)
        zs, ys = _page_surface(zsign, th)
        top = [(0, ys[0], zs[0])] + [(BL, ys[i], zs[i]) for i in range(len(zs))] + [(0, ys[i], zs[i]) for i in range(len(zs) - 1, -1, -1)]
        s.shape(poly(_bpoly(top)), 'ivory', tone=page_t, sh='sand', sh2='peach', hi='ivory', seed=304 + (zsign > 0), sh_rng=(0.4, 1.0), sh2_rng=(0.75, 1.0))
        # sırta yakın gölge (oluk)
        gz = 7 * zsign
        g = _bpoly([(0, ys[0] + 0.3, 0), (BL, ys[0] + 0.3, 0), (BL, ys[3], gz), (0, ys[3], gz)])
        s.shape(poly(g), 'peach', tone=lambda A, xa, ya: np.full_like(A, 0.5), sh='sand', seed=306, sh_rng=(0.0, 1.0))
    def leaf(theta, y0, colr_front, colr_back, seed, curl=0.0, thick=0.0):
        """sırt ekseninde theta (0: yakına yatık, pi: uzağa yatık) açısında dönen yaprak/kapak; curl: uç geride kalır"""
        n = 16; pts_a, pts_b = [], []
        zc = yc = 0.0
        for i in range(n + 1):
            pts_a.append((-0.5 if thick else 0.0, y0 + yc, zc)); pts_b.append((BL + (0.5 if thick else 0.0), y0 + yc, zc))
            th_ = theta - curl * (i / n) * math.sin(theta) * 0.9
            zc += BW / n * math.cos(th_); yc += BW / n * math.sin(th_)
        outline = _bpoly(pts_a + pts_b[::-1])
        # hangi yüz görünür: dış yüz normali (0, cos, sin) ile bakış (0, EL_Y, EL_Z)
        mid = theta - curl * 0.5 * math.sin(theta) * 0.9
        facing = math.cos(mid) * EL_Y + math.sin(mid) * EL_Z
        if facing >= 0:
            s.shape(poly(outline), colr_front, tone=cov_t if colr_front == cn('bookc') else page_t,
                    sh=cn('bookd') if colr_front == cn('bookc') else 'sand', hi='peach' if colr_front == cn('bookc') else 'ivory', seed=seed, sh_rng=(0.35, 1.0))
        else:
            s.shape(poly(outline), colr_back, tone=page_t, sh='sand', sh2='peach', seed=seed + 1, sh_rng=(0.45, 1.0), sh2_rng=(0.8, 1.0))
        tip = (pts_a[-1][0] * 0 + BL * 0.62, pts_a[-1][1], pts_a[-1][2])
        return tip
    hold = (BL * 0.62, BTH, BW)
    if state == 'closed':
        cover_flat(+1, 0.0)
        block(+1, BTH)
        leaf(0.0, BTH + 0.8, cn('bookc'), 'cream', 310, thick=1)
        hold = (BL * 0.62, BTH + 1, BW + 1)
    elif state == 'opening':
        cover_flat(+1, 0.0)
        th = math.pi * ease(ph)
        if th > math.pi / 2:      # kapak uzağa geçti: uzak yarı arkada kalır, önce çizilir
            cover_flat(-1, 0.0)
            block(+1, BTH)
            hold = leaf(th, BTH + 0.4, cn('bookc'), 'cream', 310, thick=1)
        else:
            block(+1, BTH)
            hold = leaf(th, BTH + 0.8, cn('bookc'), 'cream', 310, thick=1)
    elif state == 'open':
        cover_flat(-1, 0.0); block(-1, 2.2)
        cover_flat(+1, 0.0); block(+1, BTH - 0.6)
        hold = (BL * 0.62, BTH, BW)
    elif state == 'turn':
        cover_flat(-1, 0.0); block(-1, 2.2 + 0.4 * ease(ph))
        cover_flat(+1, 0.0); block(+1, BTH - 0.6)
        th = math.pi * ease(ph)
        hold = leaf(th, BTH + 0.2 if th < 1.6 else 2.8, 'cream', 'cream', 320, curl=0.55)
    a = s.a.copy()
    if lit:
        a[..., :3] = np.clip(a[..., :3] * np.array([1.06, 0.98, 0.84], np.float32) + C['e_ember'] * 0.03, 0, 1)
        a = rim(a, cn('ember'), width=2.0 * KF, dens=0.6, seed=330, dirx=0.8, diry=0.5)
    else:
        a = night_grade(a)
        a = rim(a, cn('moon'), width=2.0 * KF, dens=0.55, seed=331, dirx=0.7, diry=-1.0)
    return a, hold

N_OPEN, N_TURN = 18, 20
_BK = {}
def book_sprites():
    if _BK: return _BK
    def mk(name, state, ph, lit):
        def f():
            a, hold = book_img(state, ph, lit)
            return rgba_img(a), dict(hold=list(map(float, hold)))
        return cached(name, f, meta=True)
    _BK['closed_n'] = mk('e_book_closed_n', 'closed', 0, False)
    _BK['closed_l'] = mk('e_book_closed_l', 'closed', 0, True)
    _BK['open'] = mk('e_book_open', 'open', 0, True)
    _BK['opening'] = [mk(f'e_book_op{i:02d}', 'opening', (i + 0.5) / N_OPEN, True) for i in range(N_OPEN)]
    _BK['turn'] = [mk(f'e_book_tu{i:02d}', 'turn', (i + 0.5) / N_TURN, True) for i in range(N_TURN)]
    return _BK

T_OPEN_D, T_TURN_D = 0.62, 0.66
def book_state(t):
    """(anahtar, kare) ve elin hedefi için kenar noktası"""
    if t < T_BOOK: return 'closed', None
    if t < T_BOOK + T_OPEN_D:
        i = min(N_OPEN - 1, int((t - T_BOOK) / T_OPEN_D * N_OPEN)); return 'opening', i
    if T_PAGE <= t < T_PAGE + T_TURN_D:
        i = min(N_TURN - 1, int((t - T_PAGE) / T_TURN_D * N_TURN)); return 'turn', i
    return 'open', None

def book_node():
    B = book_sprites()
    anc = (BK_PAD[0] * KF, BK_PAD[1] * KF)
    def pick(t, lit):
        st, i = book_state(t)
        if st == 'closed': return B['closed_l' if lit else 'closed_n'][0]
        if st == 'opening': return B['opening'][i][0]
        if st == 'turn': return B['turn'][i][0]
        return B['open'][0]
    imgs = {}
    class Dyn:
        pass
    def hook_for(lit):
        def h(canvas, M, t, a):
            img = pick(t, lit)
            aa = a * (lamp(t) if lit else 1.0)
            if not lit and book_state(t)[0] != 'closed': return
            if lit and book_state(t)[0] == 'closed' and lamp(t) <= 0.002: return
            if aa <= 0.002: return
            nd = imgs.get(id(img))
            if nd is None:
                nd = Node(img); imgs[id(img)] = nd
            blit(canvas, nd, M @ mT(-anc[0], -anc[1]), aa)
        return h
    pos = tuple(BK_O * KF)
    return Node(None, pos=pos, rot=BK_ROT, children=[Node(None, hook=hook_for(False)), Node(None, hook=hook_for(True))], name='book')

# ------------------------------------------------------------------ fener (pirinç, camlı; içinde mum)
LW = 64.0                      # fener genişliği (dünya)
def lamp(t):
    """fenerin yanma şiddeti 0..1 (+ yumuşak titreşim)"""
    if t < T_LAMP: return 0.0
    u = ease_out((t - T_LAMP) / 0.38)
    return u * flick(t)

def flick(t):
    return 1.0 + 0.035 * math.sin(t * 7.3) + 0.025 * math.sin(t * 11.9 + 1.3) + 0.02 * math.sin(t * 17.3 + 0.4)

def _lantern(lit, k=2.5):
    """pirinç fener: taban, altıgen cam gövde (3 yüz görünür), kubbe, halka. lit: cam ışıklı."""
    w, h = int(90 * k), int(150 * k)
    s = Sheet(w, h)
    cx, by = 45 * k, 146 * k
    def P(pts): return [(cx + x * k, by - y * k) for x, y in pts]
    brass_t = lambda A, xa, ya: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1] * 0.85, 0), (A.shape[1] * 0.1, A.shape[0])) * 1.1, 0, 1)
    # taban: basamaklı ayak
    s.shape(poly(P([(-24, 0), (24, 0), (21, 6), (-21, 6)])), cn('brassd'), tone=brass_t, sh=cn('brassdd'), hi=cn('brass'), seed=401, sh_rng=(0.3, 0.9))
    s.shape(poly(P([(-20, 6), (20, 6), (18, 11), (-18, 11)])), cn('brass'), tone=brass_t, sh=cn('brassd'), hi='cream', seed=402, sh_rng=(0.4, 1.0), hi_amt=0.4)
    # cam gövde (altıgen prizma: ön orta yüz + iki yan yüz, yan yüzler daralmış)
    gy0, gy1 = 12, 72
    faces = [(-21, -9), (-9, 9), (9, 21)]
    glow = C['e_ember'] if lit else C['e_glass']
    for i, (xa, xb) in enumerate(faces):
        q = P([(xa + 1.2, gy0), (xb - 1.2, gy0), (xb - 1.2, gy1), (xa + 1.2, gy1)])
        if lit:
            # cam: kenarlarda kehribar, ortada (mumun çevresinde) açık; yan yüzler daha koyu
            cxp = (cx + (xa + xb) / 2 * k)
            def tf(A, xa_, ya_, cxp=cxp, i=i):
                hh, ww = A.shape
                yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
                d = np.hypot((xx + xa_ - cx) / (16 * k), (yy + ya_ - (by - 26 * k)) / (30 * k))
                return np.clip(1.05 - d * 0.75 - (0.28 if i != 1 else 0.0), 0, 1)
            s.shape(poly(q), cn('warm'), tone=tf, sh='mustard', sh2=cn('brassd'), hi=cn('ember'), seed=410 + i, sh_rng=(0.35, 0.95), sh2_rng=(0.72, 1.0),
                    hi_rng=(0.35, 0.9), hi_amt=0.95)
        else:
            tf = lambda A, xa_, ya_: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])), 0, 1)
            s.shape(poly(q), cn('glass'), tone=tf, sh='deep', hi='lav', seed=410 + i, sh_rng=(0.4, 1.0), hi_rng=(0.75, 1.0), hi_amt=0.35)
    if not lit:
        # mum (sönük): cama yansıma şeridi
        s.shape(poly(P([(-3.5, 13), (3.5, 13), (3.5, 34), (-3.5, 34)])), 'sand', tone=None, sh='lav', seed=420, sh_rng=(0.0, 1.0))
        s.shape(poly(P([(4, 24), (6.5, 24), (12, 66), (9.5, 66)])), 'lav', tone=None)
    else:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((xx - cx) / (11 * k), (yy - (by - 40 * k)) / (19 * k))
        inside = (np.abs(xx - cx) < 20 * k) & (yy > by - gy1 * k) & (yy < by - gy0 * k)
        for c_, dens, sd in ((cn('ember'), np.clip(1.15 - d, 0, 1) ** 1.2, 421), (cn('flame'), np.clip(1 - d * 1.35, 0, 1) ** 1.1, 422)):
            m = (noise_raw(h, w, sd % 4, sd) < dens) & inside
            s.a[m, :3] = col(c_)
        s.shape(poly(P([(-3.5, 13), (3.5, 13), (3.5, 33), (-3.5, 33)])), 'ivory', tone=None, sh='cream', seed=420, sh_rng=(0.0, 1.0))
    # çerçeve çubukları (köşeler) ve yatay bantlar
    for x in (-21, -9, 9, 21):
        q = P([(x - 1.4, gy0), (x + 1.4, gy0), (x + 1.4, gy1), (x - 1.4, gy1)])
        s.shape(poly(q), cn('brassdd'), tone=None, sh='deep', seed=430, sh_rng=(0.0, 1.0))
    for y0_, y1_ in ((gy0 - 1.5, gy0 + 1.5), (gy1 - 1.5, gy1 + 2.0)):
        q = P([(-22.5, y0_), (22.5, y0_), (22.5, y1_), (-22.5, y1_)])
        s.shape(poly(q), cn('brass'), tone=brass_t, sh=cn('brassd'), hi='cream', seed=431, sh_rng=(0.2, 0.9), hi_amt=0.3)
    # kubbe çatı (delikli), tepe ve halka
    dome = P([(-23, gy1 + 2)] + [(23 * math.cos(a), gy1 + 2 + 20 * math.sin(a) ** 0.85) for a in np.linspace(0, math.pi, 30)] + [(23, gy1 + 2)])
    dome = P([(23 * math.cos(a), gy1 + 2 + 21 * math.sin(a) ** 0.9) for a in np.linspace(0, math.pi, 36)])
    s.shape(poly(dome), cn('brass'), tk=dict(r=9 * k), sh=cn('brassd'), sh2=cn('brassdd'), hi='cream', seed=440, sh_rng=(0.3, 0.95), hi_amt=0.6)
    for j, (dx_, dy_) in enumerate([(-11, 8), (0, 10), (11, 8), (-5.5, 15), (5.5, 15)]):
        q = P([(dx_ - 1.5, gy1 + 2 + dy_ - 1.7), (dx_ + 1.5, gy1 + 2 + dy_ - 1.7), (dx_ + 1.5, gy1 + 2 + dy_ + 1.7), (dx_ - 1.5, gy1 + 2 + dy_ + 1.7)])
        s.shape(poly(q), cn('ember') if lit else cn('brassdd'), tone=None)
    s.shape(poly(P([(-3, gy1 + 22), (3, gy1 + 22), (2, gy1 + 30), (-2, gy1 + 30)])), cn('brass'), tone=brass_t, sh=cn('brassd'), seed=445)
    ring = P([(9 * math.cos(a), gy1 + 38 + 8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)])
    inner = P([(6 * math.cos(a), gy1 + 38 + 5.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)])
    A_r = mask_from(poly(ring), h, w) - mask_from(poly(inner), h, w)
    over(s.a, grain_paint(np.clip(A_r, 0, 1), cn('brass'), t=tone_auto(np.clip(A_r, 0, 1), r=3 * k), sh=cn('brassd'), hi='cream', seed=446), 0, 0)
    a = s.a.copy()
    if lit:
        a = rim(a, cn('flame'), width=1.2 * k, dens=0.35, seed=450, dirx=0.0, diry=1.0)
    else:
        a = night_grade(a, 0.65)
        a = rim(a, cn('moon'), width=2.2 * k, dens=0.7, seed=451, dirx=0.8, diry=-1.0)
    return rgba_img(a)

def _flame(k=3):
    w, h = int(16 * k), int(30 * k)
    s = Sheet(w, h); cx, by = w / 2, h - 2 * k
    fl = path([((cx, by), (cx - 7 * k, by - 4 * k), (cx - 5 * k, by - 15 * k), (cx, by - 26 * k)),
               ((cx, by - 26 * k), (cx + 5 * k, by - 15 * k), (cx + 7 * k, by - 4 * k), (cx, by))])
    s.shape(poly(fl), cn('ember'), tone=lambda A, xa, ya: tone_rad(A.shape[0], A.shape[1], (A.shape[1] / 2, A.shape[0] * 0.72), 0, A.shape[0] * 0.75),
            sh='mustard', hi=cn('flame'), seed=460, sh_rng=(0.45, 1.0), hi_rng=(0.4, 1.0), hi_amt=1.0)
    s.shape(ellipse(cx, by - 5 * k, 2.4 * k, 4.2 * k), cn('flame'), tone=None)
    return s.img()

def _halo(r, seed=470):
    """fenerin çevresinde sıcak tane halesi (ışınsız, yumuşak, yalnız fenerin çevresi)"""
    w = int(r * 2 + 6); h = int(r * 2 + 6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w / 2) / r, (yy - h / 2) / (r * 0.92))
    out = np.zeros((h, w, 4), np.float32)
    for c_, dens, sd in ((cn('warm'), np.clip(1 - d, 0, 1) ** 2.2 * 0.42, seed), (cn('ember'), np.clip(1 - d * 1.5, 0, 1) ** 2.0 * 0.5, seed + 1),
                         (cn('flame'), np.clip(1 - d * 2.6, 0, 1) ** 1.6 * 0.5, seed + 2)):
        m = noise_raw(h, w, sd % 4, sd) < dens
        out[m, :3] = col(c_); out[m, 3] = 1.0
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.35)
    return rgba_img(out)

# ------------------------------------------------------------------ figür kurulumu ve poz
BLINKS = [45.25, 49.2, 53.0, 56.25, 59.45]
def kneel_figure(pose_fn, pos, depth=1.0):
    """diz çökmüş adam (profil, sağa bakar), dizlerinde kitap. kök = diz-kalça tabanı. Her parçanın üstünde fener kaplaması."""
    P_ = fig_parts(); k = KF
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    lit_a = lambda t: lamp(t)
    def part(pname, kids=(), **kw):
        n_, l_, anc = P_[pname]
        return Node(n_, anchor=anc, children=[Node(l_, alpha=lit_a)] + list(kids), **kw)
    tanc = P_['torso'][2]
    hipk = tuple(HIP * k)
    br = lambda t: pose_fn(t).get('breath', 1.0)
    def tgroup(img_part=None, kids=()):
        if img_part is None:
            return Node(None, anchor=tanc, pos=hipk, rot=g('lean'), sy=br, children=list(kids))
        return part(img_part, kids, pos=hipk, rot=g('lean'), sy=br)
    shoulder_px = (84 * k, 52 * k)
    def arm(nm, ks, ke):
        fa = part('farm_' + nm, pos=(30 * k, 112 * k), rot=g(ke))
        return part('uarm_' + nm, [fa], pos=shoulder_px, rot=g(ks))
    lid = part('lid', pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))
    head = part('head', [lid], pos=(86 * k, 22 * k), rot=g('head'), name='head')
    far = tgroup(None, [arm('far', 'sh_f', 'el_f')])
    torso = tgroup('torso', [head])
    lap = part('lap', pos=(0, 0))
    near = tgroup(None, [arm('near', 'sh_n', 'el_n')])
    return Node(None, pos=pos, scale=FIG_S / KF, depth=depth, children=[far, torso, lap, book_node(), near], name='man')

def _edge_pt(theta, y0, u=0.62, curl=0.0):
    zc = yc = 0.0; n = 16
    for i in range(n):
        th_ = theta - curl * (i / n) * math.sin(theta) * 0.9
        zc += BW / n * math.cos(th_); yc += BW / n * math.sin(th_)
    return bk_world(BL * u, y0 + yc, zc)

HOLD_N = bk_world(BL * 0.84, BTH * 0.5, BW + 1.0) + np.array([0.0, 7.0])     # yakın el: yakın kenarın altında
HOLD_F_CLOSED = bk_world(BL * 0.3, BTH, 0.0) + np.array([0.0, -3.0])          # uzak el: sırtta
HOLD_F_OPEN = bk_world(BL * 0.3, 2.0, -BW) + np.array([0.0, -2.0])            # uzak el: uzak kenarda

def pose(t):
    br = 1 + 0.006 * math.sin(2 * math.pi * (t - T0) / 3.6)
    lean = 7.0 + 0.9 * math.sin(2 * math.pi * (t - T0) / 6.4)
    # baş: kitaba eğik; fener yanınca hafifçe kalkıp fenere bakar, kitap açılırken yeniden eğilir; okurken çok hafif salınım
    look = ease((t - T_LAMP - 0.05) / 0.5) * (1 - ease((t - T_BOOK + 0.55) / 0.5))
    head = 15.0 - 9.0 * look + 0.8 * math.sin(2 * math.pi * (t - T0) / 2.9) * (1 - look) - 0.12 * (lean - 7)
    p = dict(breath=br, lean=lean, head=head)
    # yakın el: kapak/sayfa kenarını tutup çevirir
    tn = HOLD_N.copy()
    for (ts, dur, y0, curl, rel) in ((T_BOOK, T_OPEN_D, BTH + 0.8, 0.0, 0.62), (T_PAGE, T_TURN_D, BTH + 0.2, 0.55, 0.6)):
        a0 = ts - 0.32
        if a0 <= t < ts + dur + 0.5:
            grab = _edge_pt(0.0, y0, curl=curl) + np.array([2.0, 6.0])
            if t < ts:
                w = ease((t - a0) / 0.32); tn = HOLD_N + (grab - HOLD_N) * w
            else:
                ph = clamp((t - ts) / dur)
                th = math.pi * ease(min(ph, rel))
                follow = _edge_pt(th, y0, curl=curl) + np.array([2.0, 6.0])
                back = ease((t - ts - dur * rel) / 0.45)
                tn = follow + (HOLD_N - follow) * back
    tf = HOLD_F_CLOSED + (HOLD_F_OPEN - HOLD_F_CLOSED) * ease((t - T_BOOK - 0.25) / 0.4)
    p['sh_n'], p['el_n'] = arm_angles(lean, br, tn)
    p['sh_f'], p['el_f'] = arm_angles(lean, br, tf)
    return p

# ------------------------------------------------------------------ kamera
# Üç doğrusal yol (yavaş itme/kayma) kamera yolculuklarıyla, hız sürekliliği korunarak harmanlanır:
# A: adam + kitap + fener (yakın, yavaş itme) -> B: yıldızlı âlem (geniş, yavaş kayma) -> C: adam + ışık dairesi (orta, yavaş itme)
TS = 52.6                      # gök kompozisyonunun referans anı
def _paths(t):
    pA = (574 + 11.0 * (t - T0), 964 - 5.0 * (t - T0), math.log(1.40) + 0.034 * (t - T0))
    pB = (640 + 26.0 * (t - 50.9), -380 - 14.0 * (t - 50.9), math.log(0.96) + 0.03 * (t - 50.9))
    pC = (736 + 11.0 * (t - 57.5), 1000 + 2.0 * (t - 57.5), math.log(1.05) + 0.034 * (t - 57.5))
    w1 = cam_curve(t, T_RISE, 3.0)
    w2 = cam_curve(t, T_DESC, 2.9, 0.42)
    w2y = cam_curve(t, T_DESC, 2.9, 0.6)       # dikey iniş gecikmeli: tepe mana bandına mana çekildikten sonra girer
    ws = (w2, w2y, w2)
    return [lerp(lerp(a, b, w1), c, w) for a, b, c, w in zip(pA, pB, pC, ws)]

def cam(t):
    x, y, lz = _paths(t)
    return (x, y, math.exp(lz))

def s2w(d, sx, sy, t):
    """t anındaki kamerada ekran (sx,sy) noktasında görünen d derinlikli katmanın dünya noktası"""
    cx, cy, z = cam(t)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d
    zd = z ** d
    return (ex + (sx - 540) / zd, ey + (sy - 960) / zd)

def w2s(d, wx, wy, t):
    cx, cy, z = cam(t)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d
    zd = z ** d
    return (540 + zd * (wx - ex), 960 + zd * (wy - ey))

def vis_box(d, pad=60):
    xs, ys = [], []
    for i in range(0, int((T1 - T0) * 10) + 1):
        t = T0 + i / 10
        for sx, sy in ((0, 0), (1080, 0), (0, 1920), (1080, 1920)):
            x, y = s2w(d, sx, sy, t); xs.append(x); ys.append(y)
    return (int(min(xs) - pad), int(min(ys) - pad), int(max(xs) + pad), int(max(ys) + pad))

def ref_map(d, tref, x0, y0, k, w, h):
    """katman tuvalinin piksel ızgarası -> tref anındaki ekran koordinatı (sx, sy dizileri)"""
    cx, cy, z = cam(tref)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d; zd = z ** d
    wx = x0 + np.arange(w, dtype=np.float32) / k; wy = y0 + np.arange(h, dtype=np.float32) / k
    return 540 + zd * (wx - ex), 960 + zd * (wy - ey), zd

# ------------------------------------------------------------------ gök (d=D_SKY): gradyan, samanyolu, sönük yıldızlar
D_SKY, D_CLOUD, D_MOON, D_MF, D_MN, D_VAL = 0.25, 0.28, 0.33, 0.35, 0.40, 0.58
SKY_BOX = (-30, -420, 1225, 690)
MTN_BOX = {D_MF: (-25, 370, 1240, 600), D_MN: (-25, 435, 1245, 835)}
VAL_BOX = (-15, 555, 1270, 1360)
MW_A, MW_B = np.array([110.0, 1000.0]), np.array([780.0, -160.0])    # samanyolu ekseni (TS ekranında)
MOON_S = (812.0, 372.0)                                              # ay (TS ekranında)

def _mw_fields(SX, SY):
    u = (MW_B - MW_A) / np.linalg.norm(MW_B - MW_A); nrm = np.array([-u[1], u[0]])
    px, py = SX - MW_A[0], SY - MW_A[1]
    along = px * u[0] + py * u[1]; across = px * nrm[0] + py * nrm[1]
    core = np.exp(-((along - 330) / 360) ** 2)
    wd = 78 + 58 * core
    h, w = SX.shape
    f1 = fbm(h, w, 90, 11); f2 = fbm(h, w, 45, 12); f3 = fbm(h, w, 30, 13)
    wav = 18 * (f1 - 0.5)
    band = np.exp(-((across + wav) / wd) ** 2 * 1.25)
    D = band * (0.4 + 0.75 * f1) * smooth(-60, 160, along) * smooth(1450, 1100, along)
    lane = np.exp(-((across - 0.16 * wd + 22 * (f2 - 0.5)) / (0.2 * wd)) ** 2) * (0.35 + 0.65 * f2) * (0.25 + 0.75 * core) * smooth(60, 240, along)
    return D, core, lane, f3

def _sky():
    x0, y0, x1, y1 = SKY_BOX; w, h = x1 - x0, y1 - y0
    sx, sy, zd = ref_map(D_SKY, TS, x0, y0, 1.0, w, h)
    SX = np.broadcast_to(sx[None, :], (h, w)).astype(np.float32); SY = np.broadcast_to(sy[:, None], (h, w)).astype(np.float32)
    moon_d = np.hypot(SX - MOON_S[0], SY - MOON_S[1])
    L = [(cn('sky0'), smooth(170, -330, SY), 20),
         ('deep', smooth(-150, -430, SY) * 0.85, 21),
         ('indigo', smooth(760, 1010, SY) * 0.5, 22),
         (cn('skyh'), smooth(880, 1050, SY) * 0.62, 23),
         (cn('skyh'), smooth(300, 60, moon_d) ** 1.4 * 0.5, 25),
         ('lav', smooth(170, 50, moon_d) ** 1.3 * 0.35, 26)]
    out = layers_paint(h, w, cn('sky1'), L, ox=x0, oy=y0)
    D, core, lane, f3 = _mw_fields(SX, SY)
    for c_, dens, sd in ((cn('skyh'), np.clip(D * 0.78, 0, 1), 30), ('lav', np.clip(D ** 1.4 * 0.48, 0, 1), 31),
                         ('cream', np.clip(D ** 2.3 * 0.26 * (0.5 + 0.5 * core) * (0.35 + 1.1 * f3), 0, 1), 32),
                         ('peach', np.clip(D ** 2.5 * 0.12 * core, 0, 1), 33), ('rose', np.clip(D ** 2.7 * 0.06 * core, 0, 1), 34),
                         (cn('sky1'), np.clip(lane * 0.66, 0, 1), 35), ('night', np.clip(lane ** 1.6 * 0.4, 0, 1), 36)):
        m = noise(h, w, sd, x0, y0) < dens
        out[m] = col(c_)
    out = cv2.GaussianBlur(out, (0, 0), 0.4)
    # sönük yıldızlar: samanyolunda yoğun; ufka doğru seyrek
    rng = np.random.default_rng(91)
    n = int(w * h / 900)
    xs = rng.random(n) * w; ys = rng.random(n) * h
    xi, yi = xs.astype(int), ys.astype(int)
    keep = rng.random(n) < (0.28 + 1.4 * D[yi, xi]) * smooth(1040, 860, SY[yi, xi]) * (1 - smooth(110, 60, moon_d[yi, xi]))
    cols = [C['cream'], C['ivory'], C['lav'], C['sky'], C['peach']]
    for x, y, kk in zip(xi[keep], yi[keep], rng.random(int(keep.sum()))):
        c_ = cols[int(kk * 7) % 5]; b = 0.35 + 0.6 * (kk ** 2)
        out[y, x] = out[y, x] * (1 - b) + c_ * b
        if kk > 0.8 and x + 1 < w and y + 1 < h:
            for dy, dx in ((0, 1), (1, 0), (1, 1)):
                out[y + dy, x + dx] = out[y + dy, x + dx] * (1 - b * 0.5) + c_ * b * 0.5
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

def _mw_boost():
    """samanyolunun belirginleşmesi (51.3): çekirdekte ek krem/lavanta tane ve yıldız tozu"""
    x0, y0, x1, y1 = SKY_BOX; w, h = x1 - x0, y1 - y0
    sx, sy, zd = ref_map(D_SKY, TS, x0, y0, 1.0, w, h)
    SX = np.broadcast_to(sx[None, :], (h, w)).astype(np.float32); SY = np.broadcast_to(sy[:, None], (h, w)).astype(np.float32)
    D, core, lane, f3 = _mw_fields(SX, SY)
    out = np.zeros((h, w, 4), np.float32)
    dl = np.clip(1 - lane * 1.2, 0, 1)
    for c_, dens, sd in (('lav', np.clip(D ** 1.3 * 0.22 * dl, 0, 1), 40), ('cream', np.clip(D ** 2.0 * 0.2 * (0.5 + 0.5 * core) * dl * (0.35 + 1.1 * f3), 0, 1), 41),
                         ('ivory', np.clip(D ** 2.8 * 0.16 * core * dl, 0, 1), 42), ('peach', np.clip(D ** 2.5 * 0.1 * core * dl, 0, 1), 43)):
        m = noise(h, w, sd, x0 + 7, y0 + 3) < dens
        out[m, :3] = col(c_); out[m, 3] = 1
    out[..., 3] *= smooth(1060, 900, SY)
    return rgba_img(out)

def _star(r, seed):
    w = int(r * 7 + 6)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2 + 0.5, yy - w / 2 + 0.5)
    out = np.zeros((w, w, 4), np.float32)
    halo = np.clip(1 - d / (r * 3.2), 0, 1) ** 2 * 0.35
    m = noise_raw(w, w, seed % 4, seed) < halo
    out[m, :3] = C['lav']; out[m, 3] = 0.8
    core = np.clip(1.25 - d / r, 0, 1)
    out[..., :3] = np.where(core[..., None] > 0, C['ivory'] * core[..., None] + C['cream'] * (1 - core[..., None]), out[..., :3])
    out[..., 3] = np.maximum(out[..., 3], np.clip(core * 1.6, 0, 1))
    return rgba_img(out)

def _moon(r=44, seed=520, frac=0.8):
    """şişkin ay (hilal değil, ~%80 aydınlık): sağdan aydınlık; karanlık kısım göğe karışır; denizler taneli"""
    w = int(r * 2 + 8); c = w / 2
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    A = mask_from(ellipse(c, c, r, r), w, w)
    a_ = r * (2 * frac - 1)
    dark = (xx < c) & (((xx - c) / a_) ** 2 + ((yy - c) / r) ** 2 > 1.0)
    litm = cv2.GaussianBlur((~dark).astype(np.float32), (0, 0), 1.0)
    t = np.clip(0.55 + 0.45 * (xx - c + r * 0.3) / r, 0, 1) * litm
    lay = grain_paint(A, 'ivory', t=t, sh='cream', sh2='lav', hi='ivory', sh_rng=(0.25, 0.7), sh2_rng=(0.55, 0.9), seed=seed)
    f = cv2.GaussianBlur(fbm(w, w, 24, seed), (0, 0), 3.0)
    mare = smooth(0.52, 0.66, f) * A * (litm > 0.6) * smooth(r * 0.95, r * 0.6, np.hypot(xx - c, yy - c))
    lay[noise_raw(w, w, 1, seed) < mare * 0.42, :3] = C['cream']
    lay[noise_raw(w, w, 2, seed) < mare * 0.22, :3] = C['lav']
    # karanlık kısım: gökle neredeyse aynı (çok seyrek lavanta)
    dk = (1 - litm)
    lay[..., :3] = lay[..., :3] * (1 - dk[..., None]) + C['e_sky1'] * dk[..., None]
    lay[(noise_raw(w, w, 3, seed) < dk * 0.12) & (A > 0.5), :3] = C['indigo']
    lay[..., 3] = A * (0.18 + 0.82 * litm)
    return rgba_img(lay)

def _moon_glow(r=44):
    R = r * 3.4; w = int(R * 2 + 6)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2, yy - w / 2)
    out = np.zeros((w, w, 4), np.float32)
    for c_, dens, sd in ((cn('skyh'), np.clip(1 - (d - r) / (R - r), 0, 1) ** 1.6 * 0.55, 530), ('lav', np.clip(1 - (d - r) / (R * 0.55 - r), 0, 1) ** 1.4 * 0.45, 531),
                         ('cream', np.clip(1 - (d - r) / (r * 0.7), 0, 1) ** 1.3 * 0.35, 532)):
        m = (noise_raw(w, w, sd % 4, sd) < dens) & (d > r - 1)
        out[m, :3] = col(c_); out[m, 3] = 1
    return rgba_img(out)

def _wisp(w, h, seed):
    """gece bulut tülü: uzun, ince, kenarları düzensiz; üstü ay ışığında lavanta, altı koyu; yarı saydam"""
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :] / w * np.ones((h, 1), np.float32)
    rng = np.random.default_rng(seed)
    g = rng.random((8, 40)).astype(np.float32)
    f = cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
    f2 = fbm(h, w, 18, seed + 1)
    env = np.clip(1 - ((xx - 0.5) / 0.5) ** 2, 0, 1) ** 0.6 * np.exp(-((yy - 0.55 - 0.12 * np.sin(xx * 6 + seed)) / 0.2) ** 2)
    A = smooth(0.42, 0.62, env * (0.55 + 0.6 * f) + 0.18 * (f2 - 0.5))
    lay = layers_paint(h, w, mixc('night', 'indigo', 0.62), [(cn('skyh'), smooth(0.6, 0.35, yy) * 0.55 * (0.4 + 0.6 * xx), seed),
                                                          ('lav', smooth(0.5, 0.3, yy) * 0.35 * xx, seed + 1), ('night', smooth(0.5, 0.75, yy) * 0.6, seed + 2)])
    return rgba_img(np.dstack([lay, A * 0.78]))

def _mist(w, h, seed):
    """vadide alçak gece pusu: yatay, çok yumuşak, seyrek lavanta tane"""
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :] / w * np.ones((h, 1), np.float32)
    f = fbm(h, w, 40, seed)
    dens = np.clip(np.exp(-((yy - 0.5) / 0.28) ** 2) * np.clip(1 - ((xx - 0.5) / 0.5) ** 2, 0, 1) * (0.3 + 0.9 * f), 0, 1) * 0.36
    out = np.zeros((h, w, 4), np.float32)
    m = noise_raw(h, w, seed % 4, seed) < dens
    out[m, :3] = col(cn('skyh')); out[m, 3] = 0.9
    m = noise_raw(h, w, (seed + 1) % 4, seed + 3) < dens * 0.35
    out[m, :3] = C['lav']; out[m, 3] = 0.9
    return rgba_img(out)

# ------------------------------------------------------------------ dağlar (TS ekranında tasarlanır)
def _mtn(d, ridge_fn, colr, sh, lit, seed, haze=None):
    x0, y0, x1, y1 = MTN_BOX[d]; w, h = x1 - x0, y1 - y0
    sx, sy, zd = ref_map(d, TS, x0, y0, 1.0, w, h)
    ridge = ridge_fn(sx)
    SY = sy[:, None] * np.ones((1, w), np.float32)
    A = smooth(-0.6 / zd, 0.6 / zd, SY - ridge[None, :])
    slope = np.gradient(ridge) / max(1e-3, (sx[1] - sx[0]))
    lit_side = np.clip(-slope * 1.4, -1, 1)          # sağa doğru inen (ışığa bakan) yamaç
    depth = np.clip((SY - ridge[None, :]) / 90, 0, 1)
    t = np.clip(0.42 + 0.45 * lit_side[None, :] * (1 - depth) + 0.18 * (1 - depth) - 0.25 * smooth(0, 300, SY - ridge[None, :]), 0, 1)
    lay = grain_paint(A, colr, t=t, sh=sh, hi=lit, sh_rng=(0.4, 0.95), hi_rng=(0.62, 1.0), hi_amt=0.75, seed=seed, ox=x0, oy=y0)
    if haze is not None:
        m = noise(h, w, seed + 5, x0, y0) < smooth(120, 360, SY - ridge[None, :]) * haze * A
        lay[m, :3] = C['deep']
        f = fbm(h, w, 70, seed + 9)
        m = noise(h, w, seed + 7, x0, y0) < smooth(0.55, 0.85, f) * 0.3 * A * smooth(20, 90, SY - ridge[None, :])
        lay[m, :3] = mixc(colr, 'indigo', 0.35)
    # sırtta ince ay ışığı
    rimd = np.exp(-np.clip(SY - ridge[None, :], 0, None) / 3.0) * (A > 0.3) * np.clip(0.3 + lit_side[None, :], 0, 1)
    m = noise(h, w, seed + 6, x0, y0) < rimd * 0.8
    lay[m, :3] = C['lav']
    return rgba_img(lay)

def _ridge_far(sx):
    y = np.full_like(sx, 1000.0)
    for px, py, wd in ((80, 930, 260), (330, 885, 230), (610, 952, 200), (860, 905, 240), (1120, 940, 230), (-200, 950, 200)):
        y = np.minimum(y, py + (1000 - py) * np.clip(np.abs(sx - px) / wd, 0, 1) ** 1.3)
    return (y + 3 * np.sin(sx / 21) + 2 * np.sin(sx / 8.3)).astype(np.float32)

def _ridge_near(sx):
    return (1036 + 14 * np.sin(sx / 160 + 0.7) + 9 * np.sin(sx / 61 + 2.0) + 3 * np.sin(sx / 19) - 30 * np.exp(-((sx - 640) / 180) ** 2)).astype(np.float32)

# ------------------------------------------------------------------ vadi (S0 ekranında tasarlanır; d=D_VAL)
VAL_K = 1.2
def _val_edge(sx):
    return (472 + 9 * np.sin(sx / 150 + 1) + 5 * np.sin(sx / 61) + 2.5 * np.sin(sx / 23)).astype(np.float32)
RIVER_S0 = [(1180, 478), (1060, 492), (930, 512), (980, 540), (880, 572), (760, 600), (820, 650), (700, 700), (560, 760), (430, 840), (300, 950)]
VILLAGE_S0 = (850.0, 560.0)

def _house(sc, wd, ht, seed):
    W_, H_ = wd * sc, ht * sc
    w, h = int(W_ * 1.5 + 8), int(H_ * 2.2 + 8)
    s = Sheet(w, h); bx, by = 4, h - 4
    fw, sw = W_ * 0.62, W_ * 0.38; rh = H_ * 0.55
    s.shape(poly([(bx, by), (bx + fw, by), (bx + fw, by - H_), (bx, by - H_)]), mixc('night', 'indigo', 0.25), tone=None, sh='deep', sh_rng=(0, 1), seed=seed)
    s.shape(poly([(bx + fw, by), (bx + fw + sw, by - sw * 0.35), (bx + fw + sw, by - H_ - sw * 0.35), (bx + fw, by - H_)]), mixc('indigo', 'lav', 0.35), tone=None,
            sh='indigo', seed=seed + 1)
    ridge_y = by - H_ - rh
    s.shape(poly([(bx - 2, by - H_ + 1), (bx + fw + 2, by - H_ + 1), (bx + fw * 0.5 + sw * 0.5, ridge_y), (bx + fw * 0.5, ridge_y + rh * 0.05)]),
            mixc(cn('madder'), 'deep', 0.72), tone=None, seed=seed + 2)
    s.shape(poly([(bx + fw + 2, by - H_ + 1), (bx + fw + sw + 2, by - H_ - sw * 0.35 + 1), (bx + fw * 0.5 + sw, ridge_y - sw * 0.2), (bx + fw * 0.5 + sw * 0.5, ridge_y)]),
            mixc(cn('madder'), 'night', 0.62), tone=None, sh='plum', seed=seed + 3)
    wins = []
    rng = np.random.default_rng(seed)
    if rng.random() < 0.75:
        q = [(bx + fw * 0.3, by - H_ * 0.4), (bx + fw * 0.52, by - H_ * 0.4), (bx + fw * 0.52, by - H_ * 0.72), (bx + fw * 0.3, by - H_ * 0.72)]
        s.shape(poly(q), cn('window'), tone=None); wins.append(((bx + fw * 0.41) / sc, (by - H_ * 0.56) / sc))
    if rng.random() < 0.5:
        q = [(bx + fw + sw * 0.35, by - H_ * 0.5 - sw * 0.12), (bx + fw + sw * 0.65, by - H_ * 0.5 - sw * 0.23),
             (bx + fw + sw * 0.65, by - H_ * 0.8 - sw * 0.23), (bx + fw + sw * 0.35, by - H_ * 0.8 - sw * 0.12)]
        s.shape(poly(q), cn('window'), tone=None); wins.append(((bx + fw + sw * 0.5) / sc, (by - H_ * 0.65 - sw * 0.17) / sc))
    im = s.img().resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return to_arr(im), wins, (bx / sc, by / sc)

def _mosque(sc=4):
    w, h = 60 * sc, 96 * sc
    s = Sheet(w, h); bx, by = 6 * sc, h - 3 * sc
    mx = bx + 8 * sc
    dark, lit = mixc('night', 'indigo', 0.3), mixc('indigo', 'lav', 0.4)
    s.shape(poly([(mx - 2.6 * sc, by), (mx + 2.6 * sc, by), (mx + 2.4 * sc, by - 64 * sc), (mx - 2.4 * sc, by - 64 * sc)]), dark,
            tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)), sh='deep', hi=lit, hi_rng=(0.6, 1), hi_amt=0.8, seed=71)
    s.shape(poly([(mx - 3.6 * sc, by - 50 * sc), (mx + 3.6 * sc, by - 50 * sc), (mx + 3.6 * sc, by - 52 * sc), (mx - 3.6 * sc, by - 52 * sc)]), lit, tone=None)
    s.shape(poly([(mx - 2.6 * sc, by - 64 * sc), (mx + 2.6 * sc, by - 64 * sc), (mx, by - 76 * sc)]), mixc(cn('madder'), 'night', 0.5), tone=None)
    gw, gh = 40 * sc, 20 * sc
    s.shape(poly([(bx + 10 * sc, by), (bx + 10 * sc + gw * 0.6, by), (bx + 10 * sc + gw * 0.6, by - gh), (bx + 10 * sc, by - gh)]), dark, tone=None, sh='deep', seed=73)
    s.shape(poly([(bx + 10 * sc + gw * 0.6, by), (bx + 10 * sc + gw, by - 5 * sc), (bx + 10 * sc + gw, by - gh - 5 * sc), (bx + 10 * sc + gw * 0.6, by - gh)]), lit,
            tone=None, sh='indigo', seed=74)
    dcx, dcy, dr = bx + 10 * sc + gw * 0.55, by - gh - 1 * sc, 12 * sc
    s.shape(poly([(dcx + dr * math.cos(a), dcy - dr * 0.95 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]), dark,
            tk=dict(r=dr * 0.6), sh='deep', hi=lit, hi_amt=0.9, seed=75)
    wins = []
    for i in range(2):
        xw = bx + 10 * sc + gw * 0.6 + (i + 0.7) * gw * 0.4 / 3
        q = [(xw - 1.3 * sc, by - 6 * sc - i * 1.6 * sc), (xw + 1.3 * sc, by - 6 * sc - i * 1.6 * sc), (xw + 1.3 * sc, by - 13 * sc - i * 1.6 * sc), (xw - 1.3 * sc, by - 13 * sc - i * 1.6 * sc)]
        s.shape(poly(q), cn('window'), tone=None); wins.append((xw / sc, (by - 9.5 * sc - i * 1.6 * sc) / sc))
    im = s.img().resize((w // sc, h // sc), Image.LANCZOS)
    return to_arr(im), wins

def _ntree(r, seed, sc=3):
    R = r * sc; w, h = int(R * 2.6 + 6), int(R * 3.0 + 6)
    s = Sheet(w, h); cx, cy = w / 2, R * 1.15 + 3
    s.shape(poly([(cx - R * 0.12, cy + R * 0.5), (cx + R * 0.12, cy + R * 0.5), (cx + R * 0.1, h - 2), (cx - R * 0.14, h - 2)]), 'deep', tone=None)
    rng = np.random.default_rng(seed)
    fs = [ellipse(cx, cy, R, R * 0.92)] + [ellipse(cx + math.cos(a) * R * 0.45, cy + math.sin(a) * R * 0.35, R * 0.62, R * 0.58) for a in rng.random(4) * 6.28]
    s.shape(many(*fs), mixc('deep', 'petrol', 0.45), sh='deep', hi=cn('grassL'), sh_rng=(0.3, 0.9), hi_rng=(0.7, 1), hi_amt=0.7, seed=seed, tk=dict(r=R * 0.55, vert=0.25))
    a = rim(s.a, cn('moon'), width=max(1.2, R * 0.12), dens=0.55, seed=seed)
    im = rgba_img(a).resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return to_arr(im)

def _valley():
    x0, y0, x1, y1 = VAL_BOX; w, h = int((x1 - x0) * VAL_K), int((y1 - y0) * VAL_K)
    sx, sy, zd = ref_map(D_VAL, T0, x0, y0, VAL_K, w, h)
    SX = np.broadcast_to(sx[None, :], (h, w)).astype(np.float32); SY = np.broadcast_to(sy[:, None], (h, w)).astype(np.float32)
    edge = _val_edge(sx)
    dv = SY - edge[None, :]
    A = smooth(-0.6, 0.6, dv)
    rng = np.random.default_rng(5)
    # tarlalar: perspektifte satırlar ve kaçış noktasına yakınsayan sütunlar
    vx, vy = 620.0, 300.0
    rows = np.cumsum([6, 9, 13, 18, 25, 34, 46, 60, 80, 110, 150, 220, 400])
    ri = np.searchsorted(rows, dv + 3 * np.sin(SX / 47))
    uu = vx + (SX - vx) * (180.0 / np.maximum(SY - vy, 1.0))
    ci = np.floor((uu + ri * 37.0) / (55 + 25 * np.sin(ri * 1.7))).astype(np.int32)
    cell = ri * 1000 + ci
    uk, inv = np.unique(cell, return_inverse=True); inv = inv.reshape(cell.shape)
    pal = [cn('fieldA'), cn('fieldB'), cn('fieldC'), cn('fieldD'), cn('land'), cn('fieldA'), cn('land2')]
    choice = rng.integers(0, len(pal), len(uk))
    jit = (rng.random(len(uk)) - 0.5) * 0.16
    near = smooth(0, 380, dv)
    t = np.clip(0.62 - 0.35 * near + jit[inv] + 0.06 * np.sin(SX / 130), 0, 1)
    out = np.zeros((h, w, 3), np.float32)
    for pi, pc in enumerate(pal):
        m = choice[inv] == pi
        if not m.any(): continue
        lay = grain_paint(m.astype(np.float32), pc, t=t, sh='deep', sh2='deep', hi=cn('grassL'), sh_rng=(0.45, 1.0), sh2_rng=(0.85, 1.0),
                          hi_rng=(0.72, 1.0), hi_amt=0.3, seed=600 + pi, ox=x0, oy=y0, soft=0)
        out[m] = lay[..., :3][m]
    arr = np.dstack([out, A]).astype(np.float32)
    # çitler
    ed = np.zeros((h, w), np.float32)
    ed[:, 1:] = np.maximum(ed[:, 1:], cell[:, 1:] != cell[:, :-1]); ed[1:, :] = np.maximum(ed[1:, :], cell[1:, :] != cell[:-1, :])
    ed = np.where(near[..., None][..., 0] > 0.3, cv2.dilate(ed, np.ones((2, 2), np.uint8)), ed) * A
    m = noise(h, w, 610, x0, y0) < ed * 0.6
    arr[m, :3] = C['deep']
    # hava perspektifi: uzak kenarda lavanta pus
    hz = np.exp(-np.clip(dv, 0, None) / 40.0) * 0.38
    m = noise(h, w, 611, x0, y0) < hz
    arr[m & (A > 0.5), :3] = col(cn('skyh'))
    # ırmak (ay ışığını yansıtır)
    from PIL import ImageDraw
    im = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(im)
    def s2p(px, py):  # S0 ekranından tuval pikseline
        return ((px - sx[0]) / (sx[1] - sx[0]), (py - sy[0]) / (sy[1] - sy[0]))
    P = [s2p(*p) for p in RIVER_S0]
    pts = []
    for i in range(len(P) - 1):
        a_, b_ = np.array(P[i]), np.array(P[i + 1])
        for u in np.linspace(0, 1, 12, endpoint=False):
            pts.append(a_ + (b_ - a_) * u)
    pts.append(np.array(P[-1]))
    pts = np.array(pts)
    sm = cv2.GaussianBlur(pts.astype(np.float32).reshape(-1, 1, 2), (1, 9), 3).reshape(-1, 2)
    for i in range(len(sm) - 1):
        u = i / (len(sm) - 1); wd = (1.6 + 12 * u ** 1.6) * VAL_K
        dr.line([tuple(sm[i]), tuple(sm[i + 1])], fill=255, width=max(2, int(wd)))
        dr.ellipse([sm[i][0] - wd / 2, sm[i][1] - wd / 2, sm[i][0] + wd / 2, sm[i][1] + wd / 2], fill=255)
    RA = cv2.GaussianBlur(np.asarray(im, np.float32) / 255.0, (0, 0), 0.6) * A
    streak = (0.5 + 0.5 * np.sin(SY * 1.4 + np.sin(SX / 9) * 2.5)) ** 3
    rv = layers_paint(h, w, mixc('night', 'indigo', 0.45), [('indigo', 0.45, 620), (cn('skyh'), 0.22 + 0.22 * smooth(700, 480, SY), 621),
                                                             ('lav', streak * 0.32 * smooth(900, 480, SY), 622), ('cream', streak ** 2 * 0.1, 623)], ox=x0, oy=y0, soft=0)
    over(arr, np.dstack([rv, RA]), 0, 0)
    bank = np.clip(cv2.dilate(RA, np.ones((3, 3), np.uint8)) - RA, 0, 1)
    arr[(noise(h, w, 624, x0, y0) < bank) & (A > 0.5), :3] = C['deep']
    meta = dict(river=[list(map(float, p)) for p in sm[::3]])
    # ağaçlar: çit boylarında ve kümeler hâlinde (ay ışığı sağ üstte)
    spr = {}
    placed = []
    eys, exs = np.nonzero((ed > 0.5) & (A > 0.9) & (RA < 0.1))
    idx = rng.choice(len(exs), size=min(60, len(exs)), replace=False)
    for i in idx:
        placed.append((exs[i], eys[i]))
    for cxs, cys, n_ in ((300, 560, 7), (560, 640, 6), (1050, 600, 6), (150, 700, 6), (980, 760, 5)):
        px, py = s2p(cxs, cys)
        for j in range(n_):
            placed.append((px + rng.normal() * 40 * VAL_K, py + rng.normal() * 10 * VAL_K))
    for x_s in np.arange(-40, 1300, 9.0):
        if rng.random() < 0.55:
            px, py = s2p(x_s + rng.random() * 6, float(_val_edge(np.array([x_s], np.float32))[0]) + 2 + rng.random() * 5)
            placed.append((px, py))
    placed.sort(key=lambda p: p[1])
    for (x, y) in placed:
        xi, yi = int(x), int(y)
        if not (0 <= xi < w and 0 <= yi < h) or RA[yi, xi] > 0.1: continue
        r = (1.6 + 6.0 * near[yi, xi] ** 1.2) * VAL_K * (0.8 + 0.4 * rng.random())
        key = (round(r * 2) / 2, int(x * 7 + y) % 3)
        if key not in spr: spr[key] = _ntree(key[0], 700 + key[1])
        sh_ = np.zeros((int(r * 1.2) + 4, int(r * 4) + 4, 4), np.float32)
        stamp(arr, spr[key], x, y + 1, 0.5, 1.0)
    # köy (yamaçta): evler ve cami; pencereler ayrı ışık düğümü olarak döner
    wins = []
    vxp, vyp = s2p(*VILLAGE_S0)
    mq, mw = _mosque()
    stamp(arr, mq, vxp - 8 * VAL_K, vyp - 6 * VAL_K, 0.3, 1.0)
    mqx, mqy = vxp - 8 * VAL_K - mq.shape[1] * 0.3, vyp - 6 * VAL_K - mq.shape[0]
    wins += [(mqx + a_, mqy + b_) for a_, b_ in mw]
    hrng = np.random.default_rng(31)
    spots = [(-70, -8), (-48, -12), (-26, -4), (6, -2), (30, -9), (54, -3), (78, -10), (-60, 10), (-34, 14), (-8, 12), (20, 16), (46, 12), (72, 18),
             (-90, 4), (96, 6), (-16, 30), (12, 34), (40, 30)]
    for i, (dx_, dy_) in enumerate(sorted(spots, key=lambda p: p[1])):
        hx_, hy_ = vxp + dx_ * VAL_K, vyp + dy_ * VAL_K
        img, hw, base = _house(3, int(11 + (i * 7) % 5), int(8 + (i * 5) % 4), 800 + i)
        img_k = cv2.resize(img, (int(img.shape[1] * VAL_K), int(img.shape[0] * VAL_K)), interpolation=cv2.INTER_LINEAR)
        ox_, oy_ = hx_ - base[0] * VAL_K, hy_ - base[1] * VAL_K
        stamp(arr, img_k, ox_, oy_, 0.0, 0.0)
        wins += [(ox_ + a_ * VAL_K, oy_ + b_ * VAL_K) for a_, b_ in hw]
    meta['windows'] = [[float(x0 + a_ / VAL_K), float(y0 + b_ / VAL_K)] for a_, b_ in wins]
    arr[..., :3] = cv2.GaussianBlur(arr[..., :3], (0, 0), 0.4)
    return rgba_img(arr), meta

def _wglow(r=7.0):
    w = int(r * 2 + 4)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2, yy - w / 2) / r
    out = np.zeros((w, w, 4), np.float32)
    m = noise_raw(w, w, 2, 77) < np.clip(1 - d, 0, 1) ** 1.8 * 0.6
    out[m, :3] = C['e_ember']; out[m, 3] = 0.9
    core = d < 0.22
    out[core, :3] = C['e_flame']; out[core, 3] = 1
    return rgba_img(out)

def _dash(w, h):
    s = Sheet(int(w + 4), int(h + 4))
    s.shape(ellipse(w / 2 + 2, h / 2 + 2, w / 2, h / 2), 'lav', tone=None, hi='cream', seed=5)
    return s.img()

# ------------------------------------------------------------------ tepe düzlüğü (d=1, dünya koordinatı)
def plateau_edge(x):
    x = np.asarray(x, np.float32)
    return (902 + 2.5 * np.sin(x / 41 + 0.4) + 1.5 * np.sin(x / 15) + 34 * smooth(1000, 1800, x) ** 1.3 + 26 * smooth(150, -450, x) ** 1.2).astype(np.float32)

PLT_BOX = (-120, 860, 1440, 2010)
PLT_K = 1.25
def _plateau():
    x0, y0, x1, y1 = PLT_BOX; k = PLT_K
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    xs = np.arange(w, dtype=np.float32) / k + x0
    ys = np.arange(h, dtype=np.float32)[:, None] / k + y0
    top = plateau_edge(xs)
    blades = 2.4 * np.abs(np.sin(xs * 0.83)) ** 6 + 1.8 * np.abs(np.sin(xs * 0.31 + 1)) ** 8 + 1.2 * np.abs(np.sin(xs * 1.7 + 2)) ** 10
    A = smooth(-0.5 / k, 0.5 / k, ys - (top - blades)[None, :])
    d = ys - top[None, :]
    # düzlük ay ışığında (uzak kenar açık), yakına ve yamaca doğru koyulaşır
    t = 0.74 - 0.22 * smooth(4, 150, d) - 0.32 * smooth(150, 260, d) - 0.14 * smooth(300, 900, d)
    t = np.clip(t + 0.04 * np.sin(xs[None, :] / 120 + ys / 260), 0, 1)
    lay = grain_paint(A, cn('grass'), t=t, sh=cn('grassD'), sh2='deep', hi=cn('grassL'), sh_rng=(0.32, 0.72), sh2_rng=(0.7, 1.0),
                      hi_rng=(0.55, 1.0), hi_amt=0.75, seed=901, ox=x0, oy=y0, soft=0.0)
    # sırt kenarında ay ışığı
    rimd = np.exp(-np.clip(d + blades[None, :], 0, None) / 3.5) * (A > 0.3)
    lay[noise(h, w, 902, x0, y0) < rimd * 0.75, :3] = C['e_moon']
    lay[noise(h, w, 903, x0, y0) < rimd ** 2 * 0.4, :3] = C['lav']
    # yer dokusu: seyrek ot lekeleri (düzlükte)
    f = fbm(h, w, 60, 904)
    m = (noise(h, w, 905, x0, y0) < smooth(0.55, 0.8, f) * 0.35 * smooth(240, 40, d)) & (A > 0.5)
    lay[m, :3] = C['e_grassD']
    # yamaç: geniş, sakin ot lekeleri (düşük karşıtlık)
    f2 = fbm(h, w, 140, 906)
    sl = smooth(200, 420, d)
    m = (noise(h, w, 907, x0, y0) < smooth(0.58, 0.85, f2) * 0.4 * sl) & (A > 0.5)
    lay[m, :3] = C['e_grass']
    m = (noise(h, w, 908, x0, y0) < smooth(0.45, 0.2, f2) * 0.35 * sl) & (A > 0.5)
    lay[m, :3] = C['deep']
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.42)
    return rgba_img(lay)

# ------------------------------------------------------------------ ışık dairesi (yerde, fenerin çevresi) — tane eşiğiyle her karede
def pool_r(t):
    """dairenin oranı (POOL_RX'e göre)"""
    if t < T_LAMP: return 0.0
    r = POOL_R0 * ease_out((t - T_LAMP) / 0.5)
    if t >= T_POOL:
        u = clamp((t - T_POOL) / 1.3)
        r = POOL_R0 + (1 - POOL_R0) * (1 - (1 - u) ** 3)
    return r

def pool_flick(t):
    return 1.0 + 0.018 * math.sin(t * 5.1) + 0.01 * math.sin(t * 8.3 + 1.1)

class PoolHook:
    def __init__(self):
        self.k = 1.2
        self.x0, self.y0 = POOL_C[0] - POOL_RX * 1.06, POOL_C[1] - POOL_RY * 1.12
        self.w, self.h = int(2 * POOL_RX * 1.06 * self.k), int(2 * POOL_RY * 1.12 * self.k)
        xs = self.x0 + np.arange(self.w, dtype=np.float32) / self.k; ys = self.y0 + np.arange(self.h, dtype=np.float32)[:, None] / self.k
        self.rn = np.sqrt(((xs[None, :] - POOL_C[0]) / POOL_RX) ** 2 + ((ys - POOL_C[1]) / POOL_RY) ** 2)
        self.n = [noise(self.h, self.w, s_, int(self.x0 * self.k), int(self.y0 * self.k)) for s_ in (1, 2, 3)]
        self.n4 = noise_raw(self.h, self.w, 0, 517)
        edge = plateau_edge(xs)
        self.ground = smooth(-1, 2, ys - edge[None, :])
        # adamın ve fenerin gölgesi (ışıktan uzağa, sola doğru uzar)
        sh1 = np.exp(-(((xs[None, :] - (MAN[0] - 40)) / 150) ** 2 + ((ys - (MAN[1] + 2)) / 13) ** 2) ** 1.4)
        sh1 *= smooth(MAN[0] + 120, MAN[0] + 40, xs[None, :])
        sh2 = np.exp(-(((xs[None, :] - (LAMP[0] - 4)) / 30) ** 2 + ((ys - (LAMP[1] + 1)) / 6) ** 2))
        self.shadow = np.clip(sh1 * 0.85 + sh2 * 0.7, 0, 1)
        self.node = Node(None)
        self.cols = [mixc('leaf2', 'mustard', 0.42), mixc('emerald', 'gold', 0.58), C['mustard'], C['e_warm'], C['e_ember']]
    def __call__(self, canvas, M, t, a):
        I = lamp(t) / max(1e-3, flick(t)) * pool_flick(t)
        R = pool_r(t)
        if I <= 0.002 or R <= 0.01: return
        q = self.rn / R
        inside = smooth(1.0, 0.95, q) * self.ground * (1 - self.shadow)
        fq = np.clip(1 - q, 0, 1)
        settled = smooth(T_POOL + 1.0, T_POOL + 1.5, t)
        ring = np.exp(-((q - 0.975) / 0.022) ** 2) * (0.1 + 0.18 * settled) * (R > 0.9)
        dens = [np.clip((0.2 + 0.3 * fq) * inside + ring, 0, 1) * I,              # ışıklı ot (dış hale)
                np.clip(0.48 * fq ** 0.9 * inside, 0, 1) * I,
                np.clip(0.5 * fq ** 1.7 * inside, 0, 1) * I,
                np.clip(0.55 * fq ** 2.8 * inside, 0, 1) * I,
                np.clip(0.6 * fq ** 4.8 * inside, 0, 1) * I]
        img = np.zeros((self.h, self.w, 4), np.float32)
        noises = [self.n[0], self.n[1], self.n[2], self.n4, self.n[0][::-1]]
        for c_, d_, n_ in zip(self.cols, dens, noises):
            m = n_ < d_
            img[m, :3] = c_; img[m, 3] = 1.0
        im = rgba_img(img)
        self.node.img = im; self.node._mip = None
        blit(canvas, self.node, M @ mT(self.x0, self.y0) @ mS(1 / self.k), a)

def reach(t, x, y):
    """ışık dairesinin (x,y) noktasına ulaşma oranı 0..1"""
    q = math.hypot((x - POOL_C[0]) / POOL_RX, (y - POOL_C[1]) / POOL_RY)
    return smooth(q - 0.02, q + 0.08, pool_r(t))

# ------------------------------------------------------------------ bitkiler (gece + fener kaplaması)
def _tuft(seed, w=70, h=86, n=6):
    a = to_arr(grass_img(w, h, n=n, seed=seed, base=mixc(cn('grass'), 'deep', 0.25), sh='deep', hi=cn('grass')))
    a = rim(a, cn('grassL'), width=1.6, dens=0.4, seed=seed, dirx=0.6, diry=-1.0)
    day = to_arr(grass_img(w, h, n=n, seed=seed, base='emerald', sh='leaf2', hi='mustard'))
    lt = lit_overlay(day, L=(0.6, 0.2, 0.6), r=4, lo=0.15, strength=1.0, seed=seed, rim_w=1.6, base=0.25)
    return rgba_img(a), rgba_img(lt)

def _shrub(seed, w=150, h=110):
    """alçak meyve fidanı (nar/kayısı): yaprak öbekleri"""
    def draw(day):
        s = Sheet(w, h); rng = np.random.default_rng(seed)
        s.shape(poly([(w * 0.48, h), (w * 0.52, h), (w * 0.53, h * 0.5), (w * 0.47, h * 0.5)]), 'wood' if day else 'deep', tone=None, sh='wood2' if day else 'deep', seed=seed)
        for j in range(9):
            bx = w * (0.18 + 0.64 * rng.random()); by = h * (0.25 + 0.45 * rng.random()); r = h * (0.16 + 0.12 * rng.random())
            if day:
                s.shape(ellipse(bx, by, r * 1.25, r), 'emerald' if j % 2 else 'leaf2', sh='leaf2', sh2='petrol', hi='mustard', seed=seed + j, tk=dict(r=r * 0.5), hi_amt=0.5)
            else:
                s.shape(ellipse(bx, by, r * 1.25, r), cn('grass') if j % 2 else cn('grassD'), sh='deep', hi=cn('grassL'), seed=seed + j, tk=dict(r=r * 0.5), hi_amt=0.4)
        return s.a.copy()
    nt = rim(draw(False), cn('moon'), width=2.0, dens=0.55, seed=seed, dirx=0.6, diry=-1.0)
    day = draw(True)
    day[..., :3] = day[..., :3] * 0.8 + C['e_warm'] * 0.12 + C['night'] * 0.08
    lt = lit_overlay(day, L=(-0.75, 0.25, 0.55), r=10, lo=0.3, strength=1.0, seed=seed, base=0.12, rim_w=2.0)
    return rgba_img(nt), rgba_img(lt)

def _bloom(seed, base='cream', sh='peach', center='mustard', r=13, stem=34):
    a = to_arr(flower_img(r, petals=5, base=base, sh=sh, center=center, csh='coral', seed=seed, stem_h=stem))
    a[..., :3] = np.clip(a[..., :3] * np.array([1.08, 0.98, 0.82], np.float32), 0, 1)
    return rgba_img(rim(a, cn('ember'), width=1.6, dens=0.5, seed=seed, dirx=0.8, diry=0.3))

def _fruit(base, sh, hi, r=8, seed=0, leaf=True):
    a = to_arr(fruit_img(r, base=base, sh=sh, hi=hi, seed=seed, leaf=leaf))
    a[..., :3] = np.clip(a[..., :3] * np.array([1.06, 0.98, 0.85], np.float32), 0, 1)
    return rgba_img(rim(a, cn('ember'), width=1.4, dens=0.5, seed=seed, dirx=0.8, diry=0.3))

def _shadow_blob(rx, ry, dens=0.6, seed=61):
    w, h = int(rx * 2 + 12), int(ry * 2 + 12)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.clip(1 - (((xx - w / 2) / rx) ** 2 + ((yy - h / 2) / ry) ** 2), 0, 1) ** 0.7
    m = noise_raw(h, w, seed % 4, seed) < A * dens
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['deep']; out[..., 3] = m * 0.85
    return rgba_img(out)

def _bush_fg(w, h, seed):
    s = Sheet(w, h); rng = np.random.default_rng(seed)
    for j in range(10):
        bx = w * (0.1 + 0.8 * rng.random()); by = h * (0.45 + 0.4 * rng.random()); r = h * (0.22 + 0.2 * rng.random())
        s.shape(ellipse(bx, by, r * 1.2, r), cn('grassD') if j % 2 else 'deep', sh='deep', hi=cn('grass'), seed=seed + j, tk=dict(r=r * 0.5), hi_amt=0.5, sh_rng=(0.2, 0.8))
    return rgba_img(rim(s.a, cn('moon'), width=3.0, dens=0.4, seed=seed, dirx=0.6, diry=-1.0))

# ------------------------------------------------------------------ kurulum
def k_node(img, d, box, k=1.0, **kw):
    return Node(img, pos=(box[0], box[1]), scale=1.0 / k, depth=d, **kw)

def ts_node(img, d, sx, sy, ax=0.5, ay=0.5, tref=None, **kw):
    """TS (ya da tref) ekranında (sx,sy)'de görünen sprite; ekran pikseliyle aynı boyda"""
    tref = TS if tref is None else tref
    wx, wy = s2w(d, sx, sy, tref)
    z = cam(tref)[2] ** d
    return Node(img, anchor=(img.width * ax, img.height * ay), pos=(wx, wy), scale=1.0 / z, depth=d, **kw)

def build():
    L = []
    # gök + samanyolu + belirginleşme katmanı
    L.append(k_node(cached('e_sky', _sky), D_SKY, SKY_BOX))
    L.append(k_node(cached('e_mwboost', _mw_boost), D_SKY, SKY_BOX, alpha=lambda t: ease((t - T_MW) / 1.3)))
    # parlak yıldızlar (farklı derinlikte; yavaş, flaşsız pırıltı)
    rng = np.random.default_rng(404)
    sizes = [1.3, 1.6, 1.9, 2.3, 2.8]
    simgs = [cached(f'e_star{i}', lambda r=r, i=i: _star(r, 480 + i)) for i, r in enumerate(sizes)]
    placed = []
    while len(placed) < 64:
        sx, sy = rng.random() * 1240 - 80, rng.random() * 1500 - 520
        if math.hypot(sx - MOON_S[0], sy - MOON_S[1]) < 120: continue
        if sy > 900: continue
        if any(math.hypot(sx - a, sy - b) < 70 for a, b, _ in placed): continue
        placed.append((sx, sy, rng.random()))
    for i, (sx, sy, r_) in enumerate(placed):
        si = min(4, int(r_ ** 2.2 * 5))
        d = 0.26 + 0.12 * rng.random()
        per = 2.2 + 2.6 * rng.random(); ph = rng.random() * 6.28
        L.append(ts_node(simgs[si], d, sx, sy, alpha=(lambda t, per=per, ph=ph: 0.62 + 0.38 * (0.5 + 0.5 * math.sin(2 * math.pi * t / per + ph)) ** 1.5)))
    # ay ve hafif ışıması (adamın başının arkasına hiçbir an gelmez: gök görünümünde sağ üstte)
    L.append(ts_node(cached('e_moonglow', _moon_glow), D_MOON, *MOON_S))
    L.append(ts_node(cached('e_moon', _moon), D_MOON, *MOON_S))
    # gece bulut tülleri (ay ışığında; yavaşça kayar)
    for i, (sx, sy, w, h, sp) in enumerate([(300, 330, 620, 70, 16.0), (900, 560, 520, 60, 13.0), (-150, 760, 560, 64, 18.0), (620, 40, 480, 54, 15.0)]):
        c = cached(f'e_wisp{i}', lambda w=w, h=h, i=i: _wisp(w, h, 540 + i * 7))
        nd = ts_node(c, D_CLOUD, sx, sy)
        nd.pos = (lambda t, b=nd.pos(0), sp=sp: (b[0] + sp * (t - TS), b[1]))
        L.append(nd)
    # dağlar
    L.append(k_node(cached('e_mtnf', lambda: _mtn(D_MF, _ridge_far, cn('mtnf'), 'night', cn('moon'), 560)), D_MF, MTN_BOX[D_MF]))
    L.append(k_node(cached('e_mtnn', lambda: _mtn(D_MN, _ridge_near, cn('mtnn'), 'deep', mixc('indigo', 'lav', 0.3), 570, haze=0.5)), D_MN, MTN_BOX[D_MN]))
    # vadi: tarlalar, ırmak, ağaçlar, köy; pencere ışıkları ve ırmak parıltısı (döngü)
    vimg, vm = cached('e_valley', _valley, meta=True)
    val = k_node(vimg, D_VAL, VAL_BOX, VAL_K)
    gl = cached('e_wglow', _wglow)
    rng = np.random.default_rng(17)
    for i, (wx, wy) in enumerate(vm['windows']):
        per = 2.5 + 2.0 * rng.random(); ph = rng.random() * 6.28
        val.children.append(Node(gl, anchor=(gl.width / 2, gl.height / 2), pos=((wx - VAL_BOX[0]) * VAL_K, (wy - VAL_BOX[1]) * VAL_K),
                                 scale=0.55 * VAL_K, alpha=(lambda t, per=per, ph=ph: 0.82 + 0.18 * math.sin(2 * math.pi * t / per + ph))))
    dash = cached('e_dash', lambda: _dash(10, 2.0))
    rp = np.array(vm['river'], np.float32)
    for i in range(22):
        u = rng.random() * (len(rp) - 1.01); j = int(u); f = u - j
        p = rp[j] * (1 - f) + rp[j + 1] * f
        per = 1.8 + rng.random() * 1.8; ph = rng.random() * 6.28
        sc_ = 0.6 + 0.9 * (j / len(rp))
        val.children.append(Node(dash, anchor=(dash.width / 2, dash.height / 2), pos=(float(p[0] + rng.normal() * 2), float(p[1])), scale=sc_,
                                 alpha=(lambda t, per=per, ph=ph: max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 2 * 0.8)))
    # vadide alçak pus (yavaşça akar)
    for i, (sx, sy, w, h, sp) in enumerate([(380, 600, 700, 90, 9.0), (900, 700, 640, 80, -7.0), (150, 790, 760, 110, 8.0)]):
        mi = cached(f'e_mist{i}', lambda w=w, h=h, i=i: _mist(w, h, 560 + i * 5))
        wx, wy = s2w(D_VAL, sx, sy, T0); z = cam(T0)[2] ** D_VAL
        val.children.append(Node(mi, anchor=(mi.width / 2, mi.height / 2), pos=(lambda t, wx=wx, wy=wy, sp=sp: ((wx - VAL_BOX[0] + sp * (t - T0)) * VAL_K, (wy - VAL_BOX[1]) * VAL_K)),
                                 scale=VAL_K / z, alpha=0.8))
    L.append(val)
    # tepe düzlüğü ve ışık dairesi
    L.append(k_node(cached('e_plateau', _plateau), 1.0, PLT_BOX, PLT_K))
    L.append(Node(None, hook=PoolHook(), depth=1.0))
    # düzlükteki ot öbekleri (fener ışığı onlara ulaştıkça ısınır)
    tufts = [cached(f'e_tuft{i}_n', lambda i=i: _tuft(900 + i)[0]) for i in range(4)]
    tlit = [cached(f'e_tuft{i}_l', lambda i=i: _tuft(900 + i)[1]) for i in range(4)]
    spots = [(150, 912), (236, 906), (318, 914), (560, 905), (655, 909), (800, 907), (905, 912), (1010, 917), (1110, 925), (1230, 940),
             (60, 940), (395, 1040), (585, 1072), (830, 1062), (960, 1046), (1130, 1068), (250, 1060), (1290, 1010)]
    for i, (gx, gy) in enumerate(sorted(spots, key=lambda p: p[1])):
        sc_ = 0.75 + 0.3 * ((i * 7) % 5) / 4 + 0.25 * smooth(950, 1080, gy)
        rot = sway(4.0, 2.3 + (i % 4) * 0.45, i * 1.3)
        L.append(Node(tufts[i % 4], anchor=(35, 86), pos=(gx, gy), scale=sc_, rot=rot, depth=1.0,
                      children=[Node(tlit[i % 4], alpha=(lambda t, gx=gx, gy=gy: lamp(t) * reach(t, gx, gy)))]))
    # meyve fidanları (karanlıkta durur; ışık ulaşınca ısınır, meyveleri belirir)
    SHRUBS = [(880.0, 1002.0, 1.0, 950), (1040.0, 1026.0, 0.85, 960)]
    fr_n = [cached('e_pom', lambda: _fruit('coral', 'e_madder', 'peach', 8, 951)), cached('e_apr', lambda: _fruit('mustard', 'coral', 'cream', 7, 952))]
    fr_spots = [[(42, 40), (78, 30), (108, 48), (60, 62)], [(38, 44), (70, 32), (98, 52), (62, 60), (114, 34)]]
    for si, (sx_, sy_, sc_, sd) in enumerate(SHRUBS):
        n_, l_ = cached(f'e_shrub{si}_n', lambda sd=sd: _shrub(sd)[0]), cached(f'e_shrub{si}_l', lambda sd=sd: _shrub(sd)[1])
        kids = [Node(l_, alpha=(lambda t, x=sx_, y=sy_: lamp(t) * reach(t, x, y)))]
        t0s = T_BLOOM[1] if si == 0 else T_BLOOM[2]
        for j, (fx, fy) in enumerate(fr_spots[si]):
            fi = fr_n[si]
            kids.append(Node(fi, anchor=(fi.width / 2, fi.height * 0.62), pos=(fx, fy), rot=sway(3, 2.4 + j * 0.3, j),
                             scale=(lambda t, t0=t0s + 0.06 * j: pop(t, t0, 0.15))))
        L.append(Node(n_, anchor=(75, 108), pos=(sx_, sy_), scale=sc_, rot=sway(1.2, 3.3, si), depth=1.0, children=kids))
    # çiçekler (açar): sol önde ve sağ önde
    blooms = [cached('e_bloom0', lambda: _bloom(961)), cached('e_bloom1', lambda: _bloom(962, base='rose', sh='coral', center='cream')),
              cached('e_bloom2', lambda: _bloom(963, base='cream', sh='lav', center='mustard', r=11, stem=28))]
    FLOWERS = [(T_BLOOM[0], 512, 1058, 0), (T_BLOOM[0] + 0.07, 548, 1068, 1), (T_BLOOM[0] + 0.14, 470, 1050, 2), (T_BLOOM[0] + 0.1, 352, 1012, 1),
               (T_BLOOM[2], 760, 1070, 0), (T_BLOOM[2] + 0.08, 800, 1062, 2), (T_BLOOM[2] + 0.12, 1120, 1020, 1)]
    for i, (t0, fx, fy, bi) in enumerate(FLOWERS):
        b = blooms[bi]
        L.append(Node(b, anchor=(b.width / 2, b.height), pos=(fx, fy), depth=1.0, rot=sway(3.5, 2.2 + i * 0.27, i),
                      scale=(lambda t, t0=t0: pop(t, t0, 0.16))))
    # fener: gölge, sönük/yanık gövde, alev, hale
    LS = 0.95; lk = 2.5
    lam_n = cached('e_lantern_n', lambda: _lantern(False)); lam_l = cached('e_lantern_l', lambda: _lantern(True))
    lanc = (lam_n.width / 2, lam_n.height - 4 * lk)
    L.append(Node(cached('e_lampsh', lambda: _shadow_blob(34, 6, 0.65)), anchor=(40, 12), pos=(LAMP[0] - 6, LAMP[1] + 1), depth=1.0))
    L.append(Node(lam_n, anchor=lanc, pos=LAMP, scale=LS / lk, depth=1.0))
    L.append(Node(lam_l, anchor=lanc, pos=LAMP, scale=LS / lk, depth=1.0, alpha=lambda t: min(1.0, lamp(t))))
    fl = cached('e_flame', _flame)
    L.append(Node(fl, anchor=(fl.width / 2, fl.height - 2 * 3), pos=(LAMP[0], LAMP[1] - 33 * LS), depth=1.0,
                  scale=lambda t: LS / 3 * 0.75 * pop(t, T_LAMP, 0.18), sy=lambda t: 1 + 0.07 * math.sin(t * 13.1) + 0.05 * math.sin(t * 7.7 + 1),
                  rot=lambda t: 3.0 * math.sin(t * 5.3) + 2.0 * math.sin(t * 9.1 + 0.5)))
    hl = cached('e_halo', lambda: _halo(120))
    L.append(Node(hl, anchor=(hl.width / 2, hl.height / 2), pos=(LAMP[0], LAMP[1] - 40 * LS), depth=1.0,
                  alpha=lambda t: 0.85 * min(1.0, lamp(t)), scale=lambda t: 0.9 + 0.1 * ease_out((t - T_LAMP) / 0.6)))
    # adam (ay ışığında hafif temas gölgesi)
    L.append(Node(cached('e_mansh', lambda: _shadow_blob(150, 12, 0.6)), anchor=(156, 18), pos=(MAN[0] + 30, MAN[1] + 2), depth=1.0))
    L.append(kneel_figure(pose, MAN))
    # ön plan: koyu otlar ve çalılar (ay ışığı kenarı; dalga hâlinde salınır)
    def wave(amp, per, gx, i, k=260.0):
        return lambda t: amp * math.sin(2 * math.pi * t / per - gx / k) + 0.3 * amp * math.sin(2 * math.pi * t / (per * 0.43) + i)
    fg = [cached(f'e_fg{i}', lambda i=i: rgba_img(rim(to_arr(grass_img(120, 170, n=7, seed=930 + i, base=mixc('deep', 'petrol', 0.22), sh='deep', hi=cn('grassD'))),
                                                     cn('grassL'), 2.4, 0.55, 930 + i, 0.6, -1.0))) for i in range(4)]
    rng = np.random.default_rng(23)
    fgl = []
    for i in range(34):
        gx = -40 + i * 42 + rng.random() * 30; gy = 1490 + rng.random() * 460
        fgl.append((gy, gx, i))
    flw = [cached(f'e_nfl{i}', lambda i=i: rgba_img(rim(night_grade(to_arr(flower_img(18, base=['cream', 'rose', 'lav'][i], sh='peach', center='mustard', csh='coral',
                                                                                        seed=970 + i, stem_h=110)), 1.0), cn('moon'), 1.6, 0.5, 970 + i, 0.6, -1.0)))
           for i in range(3)]
    for i, (fx, fy) in enumerate([(60, 1600), (230, 1700), (470, 1560), (690, 1760), (900, 1620), (1120, 1720), (1260, 1580), (380, 1880), (820, 1900)]):
        fgl.append((fy, fx, 100 + i))
    for gy, gx, i in sorted(fgl):
        if i < 100:
            sc_ = 0.75 + 0.65 * (gy - 1490) / 460
            L.append(Node(fg[i % 4], anchor=(60, 170), pos=(gx, gy), scale=sc_, rot=wave(5.0, 2.5 + (i % 4) * 0.4, gx, i), depth=1.18))
        else:
            f_ = flw[i % 3]
            L.append(Node(f_, anchor=(f_.width / 2, f_.height), pos=(gx, gy), scale=0.9 + 0.4 * (gy - 1500) / 400, rot=wave(4.5, 2.2 + (i % 3) * 0.35, gx, i),
                          depth=1.2))
    bush = [cached(f'e_bush{i}', lambda i=i: _bush_fg(620, 300, 940 + i * 11)) for i in range(2)]
    for i, (bx, by) in enumerate([(-120, 1740), (520, 1990), (1180, 1760), (1500, 2000)]):
        L.append(Node(bush[i % 2], anchor=(310, 300), pos=(bx, by), rot=sway(0.8, 3.6, i), depth=1.3))
    return Shot(T0, T1, Camera(cam, ref=REF), L, bg=(18, 24, 48))
