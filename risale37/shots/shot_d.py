# PLAN D (28.3–44.9): "Sonra sana hassasiyetli bir hayat verdiğinden o hayat dahi bir mide gibi rızık ister. Göz, kulak gibi
# bütün duyguların, eller gibidir ki rûy-i zemin kadar geniş bir sofra-i nimeti, o ellerin önüne koymuştur."
# Fikir: akşam altını. Adam bir tepenin başında ayakta, yanında küçük sofrası (C'deki sofra). Kamera geri çekildikçe önünde
# yeryüzü bir sofra gibi serilir: yamalı tarlalar, buğday, bağ, meyve bahçesi, kovanlar, koyunlar, kıvrılan nehir, köy, deniz, dağlar.
# İkinci yolculukta kamera yükselir: arazi açılır, ufkun kavsi belirir — bütün yeryüzü bir sofra. Sonunda köyde ışıklar, ilk yıldızlar.
# Edep: bu planda Allah'ın ismi okunmaz; yine de "koymuştur" anında yukarıdan ışık, hale, göğe dönen kamera yok. Adamın başının
# arkasında güneş diski yok (güneş sağda, ufkun altında; yalnız ufuk parıltısı). "Duygular eller gibidir": el çizilmez; adam bakar.
import math, os, json, numpy as np, cv2
from PIL import Image
from lib import *
import lib
from engine import Node, Camera, Shot, draw_node, blit, mT, mS, mR
from scenery import grass_img, flower_img

T0, T1 = 28.3, 44.9
MAN = (400.0, 1000.0)          # adamın kökü (ayak tabanı), dünya
REF = MAN
KF = 1.6                       # figür ve sofra çizim çözünürlüğü (yakın planda net tane)

EVENTS = [
    (28.3, 'cut', 'akşam altını: tepede ayakta adam ve yanında küçük sofrası (yakın)'),
    (28.4, 'camera', 'kamera geri çekilir: önünde serili arazi görünür (28.4-31.8)'),
    (32.8, 'group', 'kuş sürüsü vadiyi geçer (9 kuş, 32.8-35.6)'),
    (34.0, 'main', 'rüzgâr dalgası buğday tarlasında ilerler (34.0-35.6)'),
    (35.3, 'main', 'adam başını sofradan kaldırıp araziye çevirir (göz)'),
    (36.4, 'group', 'ayaklarının dibinde çiçekler açar (36.4, 36.75, 37.1)'),
    (37.6, 'camera', 'kamera yükselip daha da çekilir: arazi açılır, ufkun kavsi belirir (37.6-41.4)'),
    (41.5, 'group', 'köyde ışıklar yanar (41.5, 41.85, 42.2)'),
    (43.8, 'main', 'ilk soluk yıldızlar belirir'),
]
SFX = [(28.4, 'whoosh_soft', 0.5), (32.8, 'wing', 0.42), (34.0, 'wind', 0.38), (35.3, 'cloth', 0.22),
       (36.4, 'pop_soft', 0.3), (36.75, 'pop_soft', 0.27), (37.1, 'pop_soft', 0.27), (37.6, 'whoosh_soft', 0.5),
       (41.5, 'glow', 0.26), (41.85, 'glow', 0.22), (42.2, 'glow', 0.22), (43.8, 'glow', 0.16)]

T_BIRDS, T_WAVE, T_HEAD, T_FLOW, T_LIGHT, T_STAR = 32.8, 34.0, 35.3, (36.4, 36.75, 37.1), (41.5, 41.85, 42.2), 43.8

# ------------------------------------------------------------------ renkler (yerel genişletme; lib.C'ye eklenir)
def mix(a, b, k):
    a = C[a] if isinstance(a, str) else a; b = C[b] if isinstance(b, str) else b
    return a * (1 - k) + b * k
_LOC = {}
_LOC['olive'] = mix('emerald', 'mustard', 0.48)
_LOC['soil'] = mix('peach', 'wood', 0.42)
_LOC['soil2'] = mix('wood', 'wood2', 0.5)
_LOC['straw'] = mix('sand', 'mustard', 0.45)
_LOC['dusk'] = mix('lav', 'peach', 0.35)
_LOC['haze'] = mix('peach', 'lav', 0.45)
_LOC['seaD'] = mix('indigo', 'teal', 0.4)
_LOC['mtn1'] = mix('lav', 'indigo', 0.25)
_LOC['mtn2'] = mix('indigo', 'teal', 0.35)
_LOC['brass'] = hx('#D9A441')
_LOC['madder'] = hx('#A8473A')
_LOC['ember'] = hx('#FFD58A')
_LOC['shade'] = hx('#18594C')
for _k, _v in _LOC.items(): C['d_' + _k] = _v
def col(c): return C[c] if isinstance(c, str) else c
def cn(name): return 'd_' + name

# ------------------------------------------------------------------ kamera
# yol: adamın ayaklarının ekran konumu (sx, sy) ve log yakınlaşma; üç yol hız sürekliliğiyle harmanlanır
def _paths(t):
    p1 = (263 - 4.0 * (t - 28.3), 1010.0, math.log(1.50) + 0.02 * (t - 28.3))
    p2 = (240 + 4.0 * (t - 31.8), 1012.0 + 0.8 * (t - 31.8), math.log(0.80) + 0.03 * (t - 31.8))      # yavaş itme: duygular (göz)
    p3 = (196 - 3.0 * (t - 41.4), 1040.0, math.log(0.47) - 0.026 * (t - 41.4))                        # yavaş çekiliş sürer
    w1 = cam_curve(t, 28.4, 3.4); w2 = cam_curve(t, 37.6, 3.8)
    return [lerp(lerp(a, b, w1), c, w2) for a, b, c in zip(p1, p2, p3)], w2

def cam(t):
    (sx, sy, lz), _ = _paths(t)
    z = math.exp(lz)
    return (MAN[0] - (sx - 540) / z, MAN[1] - (sy - 960) / z, z)

def rise(t): return _paths(t)[1]

Z2 = 0.80; C2 = cam(31.8)            # K2 (geniş) kamera durumu: uzak katmanlar bu duruma göre çizilir (1 piksel = 1 ekran pikseli)
def ez2(d): return Z2 ** d
def e2(d): return (REF[0] + (C2[0] - REF[0]) * d, REF[1] + (C2[1] - REF[1]) * d)
def k2pos(d, ox, oy):
    e = e2(d); s = ez2(d)
    return (e[0] + (ox - 540) / s, e[1] + (oy - 960) / s)

HY = 545.0                            # ufuk (K2 ekranında)
D_SKY, D_CLOUD, D_HOR, D_PLAIN, D_MID, D_NEAR = 0.07, 0.13, 0.22, 0.30, 0.42, 0.58
RISE_A, RISE_B, CURVE = 0.34, 150.0, 58.0
MG = 140                              # uzak tuvalin üst payı (kavis bükmesi için)

def std_y(t, d, yk2):
    """K2 ekranında yk2'de duran d derinlikli noktanın t anındaki ekran y'si (yükselme hariç)"""
    cx, cy, z = cam(t)
    P = k2pos(d, 0, yk2)[1]
    ey = REF[1] + (cy - REF[1]) * d
    return 960 + z ** d * (P - ey)

def horizon_y(t):
    r = rise(t)
    return std_y(t, D_HOR, HY) - RISE_B * r

class DCam(Camera):
    """standart paralaks + uzak katmanlar için 'yükselme': ufuk yukarı çıkar, arazi ufuktan aşağı doğru açılır"""
    def mat(self, t, depth):
        M = super().mat(t, depth)
        if depth <= 0.0 or depth >= 0.99: return M
        r = rise(t)
        if r <= 0: return M
        yh = std_y(t, D_HOR, HY)
        g = 0.0 if depth <= D_HOR + 0.01 else 1.0
        S = mT(0, yh - RISE_B * r) @ mS(1.0, 1.0 + RISE_A * r * g) @ mT(0, -yh)
        return S @ M

def dusk(t): return ease((t - 39.6) / 5.3)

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
    """PIL RGBA ya da float dizi -> float RGBA tuvale (çapa oranlı)"""
    a = img if isinstance(img, np.ndarray) else np.asarray(img, np.float32) / 255.0
    h, w = a.shape[:2]
    over(dst, a, int(round(x - w * ax)), int(round(y - h * ay)))

def grain_mask(A, dens, seed, ox=0, oy=0):
    h, w = A.shape
    return A * (noise(h, w, seed, ox, oy) < dens)

def rim_light(arr, color, width=3.0, dens=0.75, seed=7, dirx=1.0, diry=-0.45, inner=None):
    """sağ üstten gelen alçak ışığın kenar parlaması: biçimin ışığa bakan kenarına taneli renk"""
    A = arr[..., 3]
    h, w = A.shape
    M = np.float32([[1, 0, -dirx * width], [0, 1, -diry * width]])
    sh = cv2.warpAffine(A, M, (w, h), borderValue=0)
    band = np.clip(A - sh, 0, 1)
    band = cv2.GaussianBlur(band, (0, 0), 0.6)
    m = (noise_raw(h, w, seed % 4, seed) < band * dens) & (A > 0.5)
    out = arr.copy()
    out[m, :3] = col(color)
    return out

def warm_grade(arr, k=0.12, tint=(1.06, 0.99, 0.86)):
    out = arr.copy()
    out[..., :3] = np.clip(out[..., :3] * (1 - k) + out[..., :3] * np.array(tint, np.float32) * k * 1.0 / 1.0, 0, 1)
    return out

# ------------------------------------------------------------------ figür (figure.py ile aynı biçim, KF çözünürlükte, akşam kenar ışığı)
def _fig_parts(k=KF):
    P_ = {}
    def sheet(w, h): return Sheet(int(w * k), int(h * k))
    def done(s, rim='gold', wd=2.2, dens=0.7, seed=3):
        a = rim_light(s.a, rim, width=wd * k, dens=dens, seed=seed)
        return rgba_img(a)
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
    P_['head'] = (done(s, 'gold', 2.0, 0.55, 21), (58 * k, 116 * k))
    s = sheet(180, 372)
    robe = path([((60, 18), (84, 10), (104, 12), (116, 24)), ((116, 24), (128, 60), (126, 110), (122, 160)),
                 ((122, 160), (124, 240), (136, 310), (142, 352)), ((142, 352), (110, 362), (60, 362), (34, 352)),
                 ((34, 352), (40, 290), (46, 200), (44, 120)), ((44, 120), (42, 70), (46, 34), (60, 18))])
    A = s.shape(K(poly(robe), k), 'robe', sh='robe2', sh2='deep', hi='lav', seed=7, tk=dict(r=26 * k), sh_rng=(0.3, 0.9))
    s.shape(K(poly(path([((112, 24), (118, 60), (116, 120), (114, 170)), ((114, 170), (111, 170), (113, 120), (109, 26))])), k), 'robe2', tone=None)
    s.shape(K(poly([(44, 176), (124, 172), (124, 184), (44, 188)]), k), 'teal',
            tone=lambda A, x, y: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='petrol', seed=8, clip=A)
    P_['body'] = (done(s, cn('dusk'), 2.6, 0.7, 22), (85 * k, 30 * k))
    for nm, base, sh in (('near', 'robe', 'robe2'), ('far', 'robe2', 'deep')):
        s = sheet(64, 128)
        s.shape(K(poly(path([((14, 14), (14, 2), (46, 2), (46, 14)), ((46, 14), (48, 60), (46, 100), (44, 116)),
                             ((44, 116), (36, 124), (24, 124), (16, 116)), ((16, 116), (12, 90), (12, 50), (14, 14))])), k),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=11, tk=dict(r=12 * k))
        P_['uarm_' + nm] = (done(s, cn('dusk'), 2.2, 0.55 if nm == 'near' else 0.25, 23), (30 * k, 14 * k))
        s = sheet(64, 140)
        s.shape(K(poly(path([((14, 12), (14, 2), (46, 2), (46, 12)), ((46, 12), (47, 50), (46, 86), (44, 96)),
                             ((44, 96), (30, 100), (20, 100), (16, 96)), ((16, 96), (13, 60), (13, 30), (14, 12))])), k),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=12, tk=dict(r=12 * k))
        s.shape(K(ellipse(31, 112, 13, 17), k), 'skin' if nm == 'near' else 'skin2', sh='skin2' if nm == 'near' else 'wood', seed=13, tk=dict(r=6 * k))
        P_['farm_' + nm] = (done(s, 'gold' if nm == 'near' else cn('dusk'), 2.0, 0.5 if nm == 'near' else 0.2, 24), (30 * k, 10 * k))
    s = sheet(72, 30)
    s.shape(K(poly(path([((6, 22), (4, 8), (20, 4), (34, 6)), ((34, 6), (52, 8), (66, 14), (66, 22)), ((66, 22), (40, 26), (20, 26), (6, 22))])), k),
            'hair', tone=None, sh='deep', sh_rng=(0.4, 1), seed=14)
    P_['foot'] = (done(s, 'wood', 1.6, 0.5, 25), (20 * k, 14 * k))
    # göz kapağı (kırpma)
    s = Sheet(int(16 * k), int(14 * k)); c = (8 * k, 7 * k)
    s.shape(ellipse(c[0], c[1], 4.6 * k, 5.2 * k), 'skin', tone=lambda A, xa, ya: np.full_like(A, 0.62), sh='skin2', hi='peach', seed=3)
    s.shape(poly([(c[0] - 3.2 * k, c[1] + 0.2 * k), (c[0] + 3.0 * k, c[1] - 0.2 * k), (c[0] + 3.0 * k, c[1] + 0.9 * k), (c[0] - 3.2 * k, c[1] + 1.1 * k)]),
            'deep', tone=None)
    P_['lid'] = (s.img(), (8 * k, 7 * k))
    return P_

_FP = None
def fig_parts():
    global _FP
    if _FP is None:
        names = ['head', 'body', 'uarm_near', 'farm_near', 'uarm_far', 'farm_far', 'foot', 'lid']
        p = os.path.join(lib.ASSET_DIR, 'd_fig_meta.json')
        if os.path.exists(p) and all(os.path.exists(os.path.join(lib.ASSET_DIR, f'd_fig_{n}.png')) for n in names):
            meta = json.load(open(p))
            _FP = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'd_fig_{n}.png')).copy(), tuple(meta[n])) for n in names}
        else:
            P_ = _fig_parts()
            for n in names: P_[n][0].save(os.path.join(lib.ASSET_DIR, f'd_fig_{n}.png'))
            json.dump({n: list(P_[n][1]) for n in names}, open(p, 'w'))
            _FP = P_
    return _FP

BLINKS = [29.7, 33.1, 36.1, 39.4, 42.9]
def stand_figure(pose_fn, pos, scale=0.95, depth=1.0, k=KF):
    """figure.py'deki ayakta adamın aynısı (profil, sağa bakar), yüksek çözünürlüklü parçalarla. kök = ayak tabanı."""
    P_ = fig_parts()
    root = Node(None, pos=pos, scale=scale / k, depth=depth, name='man')
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    body_y = -332 * k
    bimg, banc = P_['body']
    def bpos(t):
        p = pose_fn(t); return (p.get('dx', 0) * k, body_y + p.get('bob', 0) * k)
    shoulder = (84 * k, 52 * k)
    def arm(nm, ks, ke, kf):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]
        fa = Node(f_img, anchor=f_anc, pos=(30 * k, 112 * k), rot=g(ke), sy=lambda t: pose_fn(t).get(kf, 1.0))
        return Node(u_img, anchor=u_anc, pos=shoulder, rot=g(ks), children=[fa])
    himg, hanc = P_['head']; limg, lanc = P_['lid']
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head',
                children=[Node(limg, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))])
    body = Node(bimg, anchor=banc, pos=bpos, rot=g('lean'), sy=lambda t: pose_fn(t).get('breath', 1.0), children=[head])
    bfar = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('far', 'sh_f', 'el_f', 'fs_f')])
    bnear = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('near', 'sh_n', 'el_n', 'fs_n')])
    fimg, fanc = P_['foot']
    feet = [Node(fimg, anchor=fanc, pos=(-2 * k, -10 * k)), Node(fimg, anchor=fanc, pos=(-10 * k, -10 * k))]
    root.children = [feet[0], bfar, body, feet[1], bnear]
    return root

def pose(t):
    """ayakta, kollar yanda; başta sofraya bakar (baş öne eğik), 35.3'te başını kaldırıp araziye bakar. Nefes ve hafif salınım."""
    br = math.sin(2 * math.pi * (t - 28.3) / 3.6)
    lift = ease((t - T_HEAD) / 0.9)
    head = lerp(9.0, -3.0, lift) + 0.6 * math.sin(2 * math.pi * t / 5.3)
    return dict(sh_n=-3.0 + 1.2 * br, el_n=-10.0, sh_f=4.0 + 0.8 * br, el_f=-9.0, head=head,
                lean=lerp(1.6, 0.4, lift) + 0.35 * math.sin(2 * math.pi * t / 7.1), bob=-0.9 * br, breath=1 + 0.004 * br)

# ------------------------------------------------------------------ sofra (C'deki sofranın aynısı; akşam ışığıyla)
C_SINI = (1022.0, 846.0)       # C dünyasındaki sini üst merkezi (C'nin çizimleri bu koordinatta)
C_SCALE = 0.95 / 1.5           # C'de adam 1.5 ölçekte; D'de 0.95
SOFRA = (640.0, 922.0)         # D dünyasında sini üst merkezi
def _c():
    import importlib
    return importlib.import_module('shots.shot_c')

def _warm_img(img, k=0.18, rim=True, seed=5, wd=2.6, rc='gold', dens=0.55):
    a = np.asarray(img, np.float32) / 255.0
    a = a.copy()
    a[..., :3] = np.clip(a[..., :3] * (1 - k) + a[..., :3] * np.array([1.10, 0.98, 0.80], np.float32) * k, 0, 1)
    if rim: a = rim_light(a, rc, width=wd, dens=dens, seed=seed)
    return rgba_img(a)

def sofra_nodes():
    c = _c
    def grab(nm, fn, rim=True, rc='gold'):
        def mk():
            img, o = fn()
            return _warm_img(img, rim=rim, rc=rc), dict(o=list(o))
        return cached('d_' + nm, mk, meta=True)
    cloth, co = grab('cloth', lambda: c()._cloth(), rc='ivory')
    sini, so = grab('sini', lambda: c()._sini(), rc='sand')
    kids = [Node(cloth, pos=tuple(co['o'])), Node(sini, pos=tuple(so['o']))]
    sp = lambda u, v: (C_SINI[0] + u * (206 - 18), C_SINI[1] + v * (42 - 5))
    foods = [('bowl', lambda: c()._bowl(), sp(-0.25, -0.5)), ('ibrik', lambda: c()._ibrik(), sp(0.5, -0.62)),
             ('bread', lambda: c()._bread(), sp(-0.55, 0.28)), ('plate', lambda: c()._plate(), sp(0.55, 0.3))]
    for nm, fn, (fx, fy) in sorted(foods, key=lambda f: f[2][1]):
        img, m = cached('d_' + nm, lambda fn=fn: (lambda r: (_warm_img(r[0], rc='gold' if nm != 'plate' else 'ivory'), dict(a=list(r[1]))))(fn()), meta=True)
        kids.append(Node(img, anchor=tuple(m['a']), pos=(fx, fy)))
    return Node(None, pos=SOFRA, anchor=C_SINI, scale=C_SCALE, children=kids, name='sofra')

# ------------------------------------------------------------------ gök
SKY_BOX = (-420, -560, 1520, 1380)      # K2 ekran koordinatı
def _sky():
    """sakin bölgeler, dar tane geçişleri: tepe gece-çivit, lavanta, alaca, şeftali; ufukta altın, sağda krem parıltı"""
    x0, y0, x1, y1 = SKY_BOX; w, h = x1 - x0, y1 - y0
    yy = (np.arange(h, dtype=np.float32)[:, None] + y0) * np.ones((1, w), np.float32)
    xx = (np.arange(w, dtype=np.float32)[None, :] + x0) * np.ones((h, 1), np.float32)
    xr = smooth(-300, 1300, xx)
    glow = np.exp(-(((xx - 1070) / 470) ** 2 + ((yy - HY) / 105) ** 2))
    core = np.exp(-(((xx - 1090) / 230) ** 2 + ((yy - HY + 6) / 42) ** 2))
    L = [
        (cn('dusk'), smooth(352, 300, yy), 20),
        ('lav', smooth(222, 168, yy), 21),
        ('indigo', smooth(104, 40, yy), 22),
        ('night', smooth(-90, -230, yy), 23),
        ('gold', smooth(468, 532, yy) * (0.22 + 0.78 * xr) * smooth(640, 552, yy), 24),
        ('cream', smooth(0.18, 0.75, glow) * smooth(300, 500, yy), 25),
        (cn('ember'), smooth(0.3, 0.9, core), 26),
    ]
    out = layers_paint(h, w, 'peach', L)
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

def _cloud(w, h, seed, lobes=6):
    """akşam bulutu: yassı, uzun; alt kenarı batan güneşle mercan/altın, üstü lavanta-çivit gölgede"""
    rng = np.random.default_rng(seed)
    fs = []
    xs = np.linspace(w * 0.12, w * 0.88, lobes)
    for i, x in enumerate(xs):
        rr = h * (0.2 + 0.22 * math.sin(math.pi * (i + 0.5) / lobes)) * (0.8 + 0.4 * rng.random())
        fs.append(ellipse(x, h * 0.64 - rr * 0.4, rr * 2.0, rr * 0.8))
    fs.append(ellipse(w * 0.5, h * 0.68, w * 0.48, h * 0.16))
    A = mask_from(many(*fs), h, w)
    A[int(h * 0.8):] *= np.linspace(1, 0, h - int(h * 0.8))[:, None]
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w))
    xx = np.arange(w, dtype=np.float32)[None, :] / w * np.ones((h, 1))
    lay = layers_paint(h, w, 'lav', [('indigo', smooth(0.42, 0.12, yy) * (0.9 - xx * 0.4), seed + 1),
                                     ('rose', smooth(0.52, 0.66, yy), seed + 2), ('coral', smooth(0.62, 0.74, yy) * (0.4 + 0.6 * xx), seed + 3),
                                     ('gold', smooth(0.7, 0.8, yy) * (0.2 + 0.8 * xx), seed + 4)])
    return rgba_img(np.dstack([lay, A]))

# ------------------------------------------------------------------ ufuk: dağlar ve deniz (D_HOR)
HOR_BOX = (-460, 330, 1560, 760)
def _horizon():
    x0, y0, x1, y1 = HOR_BOX; w, h = x1 - x0, y1 - y0
    s = Sheet(w, h)
    X = lambda x: x - x0; Y = lambda y: y - y0
    xsA = np.arange(w, dtype=np.float32) + x0
    ysA = np.arange(h, dtype=np.float32)[:, None] + y0
    def range_(peaks, base, colr, sh, hi, seed, haze, lit_c=None):
        """sıradağ: her tepe kendi çokgeni (uzaktaki/yüksek önce); omurga çizgisinin sağı ışıkta, solu gölgede, yamaçta yan sırtlar"""
        rng = np.random.default_rng(seed)
        for j, (px, py, wd) in enumerate(sorted(peaks, key=lambda p: p[1])):
            n = 40
            lx = np.linspace(px - wd, px, n); rx = np.linspace(px, px + wd * (0.85 + 0.3 * rng.random()), n)
            ly = base - (base - py) * np.clip((lx - (px - wd)) / wd, 0, 1) ** (0.9 + 0.4 * rng.random())
            ry = py + (base - py) * np.clip((rx - px) / (rx[-1] - px), 0, 1) ** (1.1 + 0.3 * rng.random())
            ly = ly + 3 * np.sin(lx / 13 + j) * np.sin(np.linspace(0, np.pi, n)); ry = ry + 3 * np.sin(rx / 11 + j) * np.sin(np.linspace(0, np.pi, n))
            pts = [(X(x), Y(y)) for x, y in zip(lx, ly)] + [(X(x), Y(y)) for x, y in zip(rx[1:], ry[1:])] + [(X(rx[-1]), Y(base + 40)), (X(lx[0]), Y(base + 40))]
            A = mask_from(poly(pts), h, w)
            yy = np.broadcast_to(ysA, (h, w)); xx = np.broadcast_to(xsA[None, :], (h, w))
            slant = 0.35 + 0.2 * rng.random()
            spine = px + (yy - py) * slant
            side = np.tanh((xx - spine) / 7.0)
            spur = np.zeros((h, w), np.float32)
            for q in range(3):           # yan sırtlar: tepeden aşağı inen ince çizgiler
                off = (q + 1) * wd * 0.26 * (1 if q % 2 else -1)
                sp_x = px + off * 0.4 + (yy - py) * (slant + 0.35 * np.sign(off))
                spur += np.exp(-((xx - sp_x) / 3.5) ** 2) * smooth(py + 8, py + 40, yy) * (0.6 if off > 0 else -0.5)
            depth = np.clip((yy - py) / max(30, base - py), 0, 1)
            t = 0.48 + 0.3 * side + 0.18 * spur - 0.15 * depth
            lay = grain_paint(A, colr, t=np.clip(t, 0, 1), sh=sh, hi=hi, sh_rng=(0.46, 0.7), hi_rng=(0.72, 0.9), hi_amt=0.9, seed=seed + j, soft=0.0)
            hz = haze * (0.55 + 0.45 * depth)
            lay[..., :3] = lay[..., :3] * (1 - hz[..., None]) + C[cn('haze')] * hz[..., None]
            over(s.a, lay, 0, 0)
    range_([(-300, 448, 250), (-40, 424, 300), (240, 460, 230), (470, 482, 190), (650, 506, 140)], HY + 4, cn('mtn1'), 'indigo', 'peach', 31, 0.42)
    range_([(-380, 488, 190), (-150, 470, 210), (100, 494, 180), (330, 514, 150)], HY + 6, cn('mtn2'), 'night', 'rose', 33, 0.22)
    # deniz: ince şerit; ufuk çizgisi keskin, parıltının altında altın ışıltı yolu
    yy = np.broadcast_to(ysA, (h, w)); xx = np.broadcast_to(xsA[None, :], (h, w))
    A = ((yy >= HY) & (xx > 300)).astype(np.float32) * smooth(300, 420, xx)
    dd = np.maximum(yy - HY, 0)
    pth = np.exp(-((xx - 1085 + dd * 0.5) / (55 + dd * 2.5)) ** 2)
    streak = (0.5 + 0.5 * np.sin(dd * 2.1 + np.sin(xx / 11) * 1.6)) ** 4
    L = [('lav', smooth(HY + 2, HY + 16, yy) * 0.9 * (1 - pth), 40), ('indigo', smooth(HY + 14, HY + 40, yy) * 0.5 * (1 - pth), 41),
         ('gold', smooth(0.25, 0.7, pth) * (0.55 + 0.45 * streak), 42), ('cream', smooth(0.45, 0.95, pth) * streak, 43)]
    sea = layers_paint(h, w, cn('dusk'), L, soft=0)
    over(s.a, np.dstack([sea, A]), 0, 0)
    return s.img()

# ------------------------------------------------------------------ arazi
FIELD = {   # tür: (taban, gölge, derin gölge, ışık)
    'wheat': ('mustard', 'bread', 'wood', 'gold'),
    'stubble': (cn('straw'), 'bread', 'wood', 'cream'),
    'green': ('emerald', 'leaf2', 'petrol', 'mustard'),
    'olive': (cn('olive'), 'leaf2', 'petrol', 'gold'),
    'plow': (cn('soil'), 'wood', 'wood2', 'peach'),
    'vine': (cn('olive'), 'leaf2', 'petrol', 'gold'),
    'orchard': ('emerald', 'leaf2', 'petrol', 'mustard'),
    'pasture': (cn('olive'), 'emerald', 'leaf2', 'gold'),
    'lav': ('lav', 'plum', 'indigo', 'rose'),
    'poppy': ('coral', cn('madder'), 'plum', 'peach'),
    'garden': (cn('soil'), 'leaf2', 'wood2', 'peach'),
    'bloom': (cn('olive'), 'leaf2', 'petrol', 'gold'),
}
POOL_FULL = [('wheat', 3), ('green', 2.6), ('olive', 2.6), ('plow', 1.6), ('stubble', 0.7), ('vine', 1.2), ('orchard', 1.8),
             ('pasture', 1.0), ('lav', 0.15), ('poppy', 0.15), ('garden', 0.5)]
POOL_FAR = [('wheat', 3), ('green', 3), ('olive', 3), ('stubble', 1.2), ('orchard', 1.2), ('lav', 0.3), ('plow', 0.6)]

def _crown_sprite(kind, r, seed, sc=3):
    """uzak ağaçlar (sc kat çizilip küçültülür). kind: 'round' meyve ağacı, 'cypress' servi, 'poplar' kavak"""
    R = r * sc
    rng = np.random.default_rng(seed)
    if kind == 'round':
        w, h = int(R * 2.6 + 6), int(R * 2.9 + 6)
        s = Sheet(w, h); cx, cy = w / 2, R * 1.12 + 3
        s.shape(poly([(cx - R * 0.13, cy + R * 0.45), (cx + R * 0.1, cy + R * 0.45), (cx + R * 0.08, h - 2), (cx - R * 0.16, h - 2)]), 'wood2', tone=None)
        fs = [ellipse(cx, cy, R, R * 0.9)]
        for i in range(5):
            a = rng.random() * 6.28
            fs.append(ellipse(cx + math.cos(a) * R * 0.42, cy + math.sin(a) * R * 0.32, R * 0.6, R * 0.55))
        s.shape(many(*fs), 'emerald', sh='leaf2', sh2='petrol', hi='mustard', sh_rng=(0.32, 0.8), sh2_rng=(0.66, 1.0), hi_rng=(0.74, 1),
                hi_amt=0.8, seed=seed, tk=dict(r=R * 0.5, vert=0.3))
    elif kind == 'cypress':
        w, h = int(R * 1.3 + 6), int(R * 4.2 + 6)
        s = Sheet(w, h); cx = w / 2
        pts = path([((cx, 3), (cx + R * 0.3, R * 0.9), (cx + R * 0.58, R * 2.4), (cx + R * 0.42, h - R * 0.35)),
                    ((cx + R * 0.42, h - R * 0.35), (cx + R * 0.2, h - 2), (cx - R * 0.2, h - 2), (cx - R * 0.42, h - R * 0.35)),
                    ((cx - R * 0.42, h - R * 0.35), (cx - R * 0.58, R * 2.4), (cx - R * 0.3, R * 0.9), (cx, 3))])
        s.shape(poly(pts), cn('shade'), sh='petrol', sh2='deep', hi=cn('olive'), sh_rng=(0.3, 0.8), sh2_rng=(0.7, 1.0), hi_rng=(0.72, 1),
                hi_amt=0.85, seed=seed, tk=dict(r=R * 0.35, vert=0.2))
    else:
        w, h = int(R * 1.6 + 6), int(R * 3.6 + 6)
        s = Sheet(w, h); cx = w / 2
        s.shape(poly([(cx - R * 0.07, h - R * 0.6), (cx + R * 0.07, h - R * 0.6), (cx + R * 0.06, h - 2), (cx - R * 0.08, h - 2)]), 'wood2', tone=None)
        pts = path([((cx, 3), (cx + R * 0.45, R * 0.7), (cx + R * 0.7, R * 1.9), (cx + R * 0.38, h - R * 0.55)),
                    ((cx + R * 0.38, h - R * 0.55), (cx + R * 0.1, h - R * 0.4), (cx - R * 0.1, h - R * 0.4), (cx - R * 0.38, h - R * 0.55)),
                    ((cx - R * 0.38, h - R * 0.55), (cx - R * 0.7, R * 1.9), (cx - R * 0.45, R * 0.7), (cx, 3))])
        s.shape(poly(pts), cn('olive'), sh='leaf2', sh2='petrol', hi='gold', sh_rng=(0.3, 0.8), sh2_rng=(0.7, 1.0), hi_rng=(0.7, 1),
                hi_amt=0.8, seed=seed, tk=dict(r=R * 0.4, vert=0.25))
    a = rim_light(s.a, 'gold', width=max(2.0, R * 0.14), dens=0.75, seed=seed)
    im = rgba_img(a).resize((max(1, round(w / sc)), max(1, round(h / sc))), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0

_SPR = {}
def crown(kind, r, seed):
    key = (kind, round(r * 2) / 2, seed % 3)
    if key not in _SPR: _SPR[key] = _crown_sprite(kind, key[1], 300 + seed % 3 + {'round': 0, 'cypress': 10, 'poplar': 20}[kind])
    return _SPR[key]

def _shadow_blob(rx, ry, dens=0.6, color='petrol', seed=60, alpha=0.75):
    w, h = int(rx * 2 + 6), int(ry * 2 + 6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.clip(1 - (((xx - w / 2) / rx) ** 2 + ((yy - h / 2) / ry) ** 2), 0, 1) ** 0.5
    m = noise_raw(h, w, seed % 4, seed) < A * dens
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = col(color); out[..., 3] = m * alpha
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.5)
    return out

def put_tree(arr, kind, x, y, r, seed, shade_len=2.6):
    """ağacı tabanı (x,y) olacak biçimde koy; uzun akşam gölgesi sola düşer"""
    L_ = r * shade_len * (1.6 if kind != 'round' else 1.0)
    stamp(arr, _shadow_blob(L_, max(1.2, r * 0.32), dens=0.8, color='petrol', seed=seed, alpha=0.85), x - L_ * 0.92, y + 0.5, 0.5, 0.5)
    stamp(arr, crown(kind, r, seed), x, y + 1, 0.5, 1.0)

def _house(wd, ht, seed, roof='coral'):
    """köy evi (3/4): ışıkta sağ yan duvar (krem), gölgede ön duvar, kiremit kırma çatı. sc=3 çözünürlük."""
    sc = 3; W_, H_ = wd * sc, ht * sc
    w, h = int(W_ * 1.5 + 8), int(H_ * 2.2 + 8)
    s = Sheet(w, h)
    bx, by = 4, h - 4
    fw, sw = W_ * 0.62, W_ * 0.38
    rh = H_ * 0.55
    front = [(bx, by), (bx + fw, by), (bx + fw, by - H_), (bx, by - H_)]
    side = [(bx + fw, by), (bx + fw + sw, by - sw * 0.35), (bx + fw + sw, by - H_ - sw * 0.35), (bx + fw, by - H_)]
    s.shape(poly(front), 'peach', tone=lambda A, xa, ya: np.full_like(A, 0.42), sh=cn('dusk'), sh2='lav', sh_rng=(0.2, 0.9), seed=seed)
    s.shape(poly(side), 'cream', tone=lambda A, xa, ya: np.full_like(A, 0.85), sh='sand', hi='ivory', hi_rng=(0.5, 1), hi_amt=0.5, seed=seed + 1)
    ridge_y = by - H_ - rh
    roof_front = [(bx - 2, by - H_ + 1), (bx + fw + 2, by - H_ + 1), (bx + fw * 0.5 + sw * 0.5, ridge_y), (bx + fw * 0.5, ridge_y + rh * 0.05)]
    roof_side = [(bx + fw + 2, by - H_ + 1), (bx + fw + sw + 2, by - H_ - sw * 0.35 + 1), (bx + fw * 0.5 + sw * 1.0, ridge_y - sw * 0.2), (bx + fw * 0.5 + sw * 0.5, ridge_y)]
    s.shape(poly(roof_front), cn('madder'), tone=lambda A, xa, ya: np.full_like(A, 0.4), sh='wood2', sh_rng=(0.3, 1), seed=seed + 2)
    s.shape(poly(roof_side), roof, tone=lambda A, xa, ya: np.full_like(A, 0.8), sh=cn('madder'), hi='peach', hi_rng=(0.6, 1), hi_amt=0.6, seed=seed + 3)
    s.shape(poly([(bx + fw * 0.4, by), (bx + fw * 0.62, by), (bx + fw * 0.62, by - H_ * 0.55), (bx + fw * 0.4, by - H_ * 0.55)]), 'wood2', tone=None)
    s.shape(poly([(bx + fw + sw * 0.35, by - H_ * 0.5 - sw * 0.12), (bx + fw + sw * 0.65, by - H_ * 0.5 - sw * 0.23),
                  (bx + fw + sw * 0.65, by - H_ * 0.78 - sw * 0.23), (bx + fw + sw * 0.35, by - H_ * 0.78 - sw * 0.12)]), 'wood2', tone=None)
    s.shape(poly([(bx + fw * 0.12, by - H_ * 0.45), (bx + fw * 0.3, by - H_ * 0.45), (bx + fw * 0.3, by - H_ * 0.75), (bx + fw * 0.12, by - H_ * 0.75)]), 'wood2', tone=None)
    win = (bx + fw * 0.21, by - H_ * 0.6)
    im = s.img().resize((max(1, w // sc), max(1, h // sc)), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0, (win[0] / sc, win[1] / sc), (bx / sc, by / sc)

def _mosque(sc=3):
    """sade köy camii: küp gövde, kubbe, ince minare (yazı/süs yok)"""
    w, h = 60 * sc, 96 * sc
    s = Sheet(w, h)
    bx, by = 6 * sc, h - 3 * sc
    mx = bx + 8 * sc
    s.shape(poly([(mx - 2.6 * sc, by), (mx + 2.6 * sc, by), (mx + 2.4 * sc, by - 64 * sc), (mx - 2.4 * sc, by - 64 * sc)]), 'cream',
            tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='sand', sh2=cn('dusk'), seed=71)
    s.shape(poly([(mx - 3.6 * sc, by - 50 * sc), (mx + 3.6 * sc, by - 50 * sc), (mx + 3.6 * sc, by - 52 * sc), (mx - 3.6 * sc, by - 52 * sc)]), 'sand', tone=None)
    s.shape(poly([(mx - 2.6 * sc, by - 64 * sc), (mx + 2.6 * sc, by - 64 * sc), (mx, by - 76 * sc)]), 'coral', tone=None, sh=cn('madder'), seed=72)
    gw, gh = 40 * sc, 20 * sc
    s.shape(poly([(bx + 10 * sc, by), (bx + 10 * sc + gw * 0.6, by), (bx + 10 * sc + gw * 0.6, by - gh), (bx + 10 * sc, by - gh)]), 'peach',
            tone=lambda A, xa, ya: np.full_like(A, 0.45), sh=cn('dusk'), sh2='lav', seed=73)
    s.shape(poly([(bx + 10 * sc + gw * 0.6, by), (bx + 10 * sc + gw, by - 5 * sc), (bx + 10 * sc + gw, by - gh - 5 * sc), (bx + 10 * sc + gw * 0.6, by - gh)]), 'cream',
            tone=lambda A, xa, ya: np.full_like(A, 0.85), sh='sand', hi='ivory', hi_amt=0.5, seed=74)
    dcx, dcy, dr = bx + 10 * sc + gw * 0.55, by - gh - 1 * sc, 12 * sc
    s.shape(poly([(dcx + dr * math.cos(a), dcy - dr * 0.95 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]), 'sand',
            sh='peach', sh2=cn('dusk'), hi='cream', seed=75, tk=dict(r=dr * 0.6), hi_amt=0.7)
    s.shape(poly([(dcx - 0.8 * sc, dcy - dr * 0.95), (dcx + 0.8 * sc, dcy - dr * 0.95), (dcx + 0.5 * sc, dcy - dr * 0.95 - 5 * sc), (dcx - 0.5 * sc, dcy - dr * 0.95 - 5 * sc)]), cn('brass'), tone=None)
    for i in range(3):
        xw = bx + 10 * sc + gw * 0.6 + (i + 0.5) * gw * 0.4 / 3
        s.shape(poly([(xw - 1.2 * sc, by - 6 * sc - i * 1.6 * sc), (xw + 1.2 * sc, by - 6 * sc - i * 1.6 * sc), (xw + 1.2 * sc, by - 13 * sc - i * 1.6 * sc), (xw - 1.2 * sc, by - 13 * sc - i * 1.6 * sc)]), 'wood2', tone=None)
    im = s.img().resize((w // sc, h // sc), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0

def _skep(sc=4, r=9):
    """saman kovan: çan biçimli kubbe, yatay örgü bantları, altta karanlık giriş"""
    w, h = int(2.4 * r * sc), int(2.4 * r * sc)
    s = Sheet(w, h); cx, by = w / 2, h - 1.5 * sc
    pts = [(cx + r * sc * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)), by - 1.7 * r * sc * math.sin(a) ** 0.85) for a in np.linspace(0, math.pi, 60)]
    A = s.shape(poly(pts), 'mustard', sh='bread', sh2='wood', hi='cream', sh_rng=(0.3, 0.85), sh2_rng=(0.72, 1), hi_rng=(0.72, 1), hi_amt=0.7,
                seed=81, tk=dict(r=r * 0.5 * sc))
    for i in range(1, 6):
        y = by - i * 0.3 * r * sc
        s.shape(poly([(0, y - 0.32 * sc), (w, y - 0.32 * sc), (w, y + 0.32 * sc), (0, y + 0.32 * sc)]), 'wood', tone=None, clip=A)
    s.shape(ellipse(cx - 0.1 * r * sc, by - 0.22 * r * sc, 0.2 * r * sc, 0.16 * r * sc), 'wood2', tone=None)
    a = rim_light(s.a, 'cream', width=1.3 * sc, dens=0.7, seed=4)
    im = rgba_img(a).resize((w // sc, h // sc), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0

def _haystack(r, sc=4):
    w, h = int(2.6 * r * sc), int(2.2 * r * sc)
    s = Sheet(w, h); cx, by = w / 2, h - 1.5 * sc
    pts = [(cx + r * sc * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), by - 1.3 * r * sc * math.sin(a) ** 0.7) for a in np.linspace(0, math.pi, 50)]
    s.shape(poly(pts), 'gold', sh='mustard', sh2='bread', hi='cream', sh_rng=(0.35, 0.8), sh2_rng=(0.7, 1), hi_rng=(0.7, 1), hi_amt=0.8,
            seed=83, tk=dict(r=r * 0.55 * sc))
    a = rim_light(s.a, 'cream', width=1.2 * sc, dens=0.8, seed=5)
    im = rgba_img(a).resize((w // sc, h // sc), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0

def catmull(pts, n=12):
    P = np.array(pts, np.float32)
    P = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for u in np.linspace(0, 1, n, endpoint=False):
            u2, u3 = u * u, u * u * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(P[-2])
    return np.array(out, np.float32)

def strip_mask(curve, w0, w1, x0, y0, w, h, ss=3):
    """kalınlığı w0'dan w1'e değişen eğri şerit maskesi (perspektif: uzakta ince)"""
    C_ = catmull(curve, 16)
    tg = np.gradient(C_, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    u = np.linspace(0, 1, len(C_))[:, None]
    wd = (w0 + (w1 - w0) * u ** 1.3) / 2
    up = C_ + nr * wd; dn = C_ - nr * wd
    pts = [((p[0] - x0) * ss, (p[1] - y0) * ss) for p in up] + [((p[0] - x0) * ss, (p[1] - y0) * ss) for p in dn[::-1]]
    im = Image.new('L', (w * ss, h * ss), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255.0, C_

def paint_land(box, ridge_fn, rows, vp, seed, haze=0.0, haze_top=0.0, force=(), rivers=(), extra=None, pool=POOL_FULL,
               bumps=(), lit_k=1.0, rim=1.0, grade=0.3, uref=700.0, crop_name=None):
    """yamalı tarla bandı. box: K2 ekran kutusu; ridge_fn(x)->y üst kenar; rows: [(dv_bitiş, (en dar, en geniş), çit kalınlığı)].
    bumps: arazi tümsekleri (x, dv, rx, rv, yükseklik) -> tarlalar üstlerine örtülür, sağa bakan yamaçlar aydınlık."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    rng = np.random.default_rng(seed)
    xs = np.arange(w, dtype=np.float32) + x0
    ys = np.arange(h, dtype=np.float32)[:, None] + y0
    XX = np.broadcast_to(xs[None, :], (h, w)); YY = np.broadcast_to(ys, (h, w))
    ridge = ridge_fn(xs)
    A = smooth(-0.7, 0.7, ys - ridge[None, :])
    dv = (ys - ridge[None, :])
    Hm = np.zeros((h, w), np.float32)
    for (bx, bv, rx, rv, amp) in bumps:
        Hm += amp * np.exp(-((XX - bx) / rx) ** 2 - ((dv - bv) / rv) ** 2)
    wob = np.zeros((h, w), np.float32)
    for k_ in range(3):
        lam = 60 + rng.random() * 120; mu = 25 + rng.random() * 50
        wob += (2.5 + 2.5 * rng.random()) * np.sin(XX / lam + dv / mu + rng.random() * 6.28)
    dvw = dv - Hm * 0.7 + wob * np.clip(dv / 50, 0, 1.6)
    bounds = np.array([r[0] for r in rows], np.float32)
    row = np.clip(np.searchsorted(bounds, dvw), 0, len(rows) - 1)
    vx, vy = vp
    cell = np.zeros((h, w), np.int32)
    for i, (dvb, (wa, wb), _th) in enumerate(rows):
        u_b = [-4000.0]
        u = -4000.0 + rng.random() * wb
        while u < 6000:
            u_b.append(u); u += wa + rng.random() * (wb - wa)
        u_b = np.array(u_b, np.float32)
        m = row == i
        yy = YY[m]; xx = XX[m]
        uu = vx + (xx - vx) * (uref - vy) / np.maximum(yy - vy, 1.0)
        uu = uu + 5 * np.sin(yy / 9.0 + i * 1.7) + 0.06 * (yy - uref) * (1 if i % 2 else -1)
        cell[m] = i * 1000 + np.searchsorted(u_b, uu)
    uk, inv = np.unique(cell, return_inverse=True)
    inv = inv.reshape(cell.shape)
    names = [p[0] for p in pool]; wts = np.array([p[1] for p in pool], np.float64); wts /= wts.sum()
    tnames = np.array([names[rng.choice(len(names), p=wts)] for _ in uk], dtype=object)
    idx = {int(c_): i for i, c_ in enumerate(uk)}
    for (fx, fy, ty) in force:
        xi, yi = int(fx - x0), int(fy - y0)
        if 0 <= xi < w and 0 <= yi < h: tnames[idx[int(cell[yi, xi])]] = ty
    tmap = tnames[inv]
    # ton: sırtta altın kenar ışığı, sağa bakan yamaç aydınlık, hücre başına küçük fark
    gx = np.gradient(Hm, axis=1)
    slope = np.gradient(ridge)
    slope = cv2.GaussianBlur(slope[None, :].astype(np.float32), (0, 0), 25)[0]
    near_r = np.exp(-np.clip(dv, 0, None) / 40)
    jit = np.array([(rng.random() - 0.5) * 0.18 for _ in uk], np.float32)[inv]
    T = 0.57 + 0.1 * near_r + lit_k * np.clip(slope[None, :] * 1.5, -0.25, 0.25) * (0.4 + 0.6 * near_r) - np.clip(gx * 9.0, -0.3, 0.3) + jit
    T = np.clip(T, 0, 1).astype(np.float32)
    out = np.zeros((h, w, 3), np.float32)
    for ti, (ty, (b, s1, s2, hi)) in enumerate(FIELD.items()):
        m = (tmap == ty)
        if not m.any(): continue
        t2 = T
        if ty in ('wheat', 'stubble'):
            t2 = T + 0.06 * np.sin(YY / 2.2 + np.sin(XX / 31) * 2)
        if ty in ('plow', 'vine', 'garden', 'stubble'):
            uu = vx + (XX - vx) * (uref - vy) / np.maximum(YY - vy, 1.0)
            per = {'plow': 6.5, 'vine': 9.0, 'garden': 11.0, 'stubble': 8.0}[ty]
            st = 0.5 + 0.5 * np.sin(uu / per * 2 * math.pi)
            t2 = T - {'plow': 0.22, 'vine': 0.36, 'garden': 0.3, 'stubble': 0.12}[ty] * (st > 0.55)
        lay = grain_paint(m.astype(np.float32), b, t=np.clip(t2, 0, 1), sh=s1, sh2=s2, hi=hi, sh_rng=(0.42, 0.92), sh2_rng=(0.78, 1.0),
                          hi_rng=(0.8, 1.0), hi_amt=0.7, seed=seed + ti * 3, ox=x0, oy=y0, soft=0.0)
        if ty == 'bloom':     # çiçekli tarla: iri renkli noktalar (mercan, gül, krem)
            for ci, (cc, dd) in enumerate((('coral', 0.16), ('rose', 0.12), ('cream', 0.07))):
                nz = cv2.resize(noise_raw(h // 2 + 2, w // 2 + 2, ci, seed + 50), (w // 2 * 2 + 4, h // 2 * 2 + 4), interpolation=cv2.INTER_NEAREST)[:h, :w]
                mm = m & (nz < dd)
                lay[mm, :3] = C[cc]
        out[m] = lay[..., :3][m]
    arr = np.dstack([out, A]).astype(np.float32)
    # çitler
    edge = np.zeros((h, w), np.float32)
    edge[:, 1:] = np.maximum(edge[:, 1:], (cell[:, 1:] != cell[:, :-1]))
    edge[1:, :] = np.maximum(edge[1:, :], (cell[1:, :] != cell[:-1, :]))
    thick = np.array([r[2] for r in rows], np.float32)[row]
    e2_ = cv2.dilate(edge, np.ones((2, 2), np.uint8))
    edge = np.where(thick > 1.5, e2_, edge) * (A > 0.5)
    em = noise(h, w, seed + 3, x0, y0) < 0.85 * edge
    arr[em, :3] = C['leaf2']
    em2 = noise(h, w, seed + 4, x0, y0) < 0.5 * edge
    arr[em2, :3] = C['petrol']
    meta = dict(types={str(int(k_)): str(v) for k_, v in zip(uk, tnames)})
    # ırmaklar
    meta['rivers'] = []
    for (pts, wd0, wd1) in rivers:
        RA, curve = strip_mask(pts, wd0, wd1, x0, y0, w, h)
        RA = RA * A
        bank_far = np.clip(np.roll(RA, 2, axis=0) - RA, 0, 1)     # üst (uzak) kıyı: kumlu, ışıklı
        bank_near = np.clip(np.roll(RA, -2, axis=0) - RA, 0, 1)   # alt (yakın) kıyı: koyu
        glow = np.exp(-((XX - 1080) / 650) ** 2)
        streak = (0.5 + 0.5 * np.sin(YY * 1.9 + np.sin(XX / 8) * 2.2)) ** 3
        RAb = cv2.GaussianBlur(RA, (0, 0), 1.5)
        rv = layers_paint(h, w, 'sky', [('lav', 0.55 * smooth(0.95, 0.5, RAb) + 0.25, seed + 7), ('indigo', 0.3 * smooth(0.8, 0.4, RAb) * (1 - glow), seed + 8),
                                        ('gold', smooth(0.5, 0.9, streak) * (0.25 + 0.6 * glow), seed + 9), ('cream', smooth(0.75, 1.0, streak) * (0.4 + 0.5 * glow), seed + 10)],
                         ox=x0, oy=y0, soft=0)
        over(arr, np.dstack([rv, RA]), 0, 0)
        arr[(noise(h, w, seed + 11, x0, y0) < bank_near * 0.95) & (A > 0.5), :3] = C['petrol']
        arr[(noise(h, w, seed + 12, x0, y0) < bank_far * 0.8) & (A > 0.5), :3] = C['sand']
        meta['rivers'].append([[float(p[0]), float(p[1])] for p in curve[::6]])
    if crop_name is not None:     # rüzgâr parıltısı için ekin maskesi: 1 buğday/anız, 2 yeşil ekin/mera
        cm = np.zeros((h, w), np.uint8)
        cm[np.isin(tmap, ['wheat', 'stubble'])] = 1
        cm[np.isin(tmap, ['green', 'olive', 'pasture'])] = 2
        cm[A < 0.9] = 0
        np.save(os.path.join(lib.ASSET_DIR, crop_name + '.npy'), cm)
    if extra is not None:
        extra(arr, x0, y0, cell, tmap, rng, meta)
    # sırt: altın kenar (son ışık) ve hemen altında hafif gölge bandı (katmanlar ayrışsın)
    if rim:
        rm = np.exp(-np.clip(dv, 0, None) / 2.2) * (A > 0.3)
        arr[(noise(h, w, seed + 20, x0, y0) < rm * 0.9 * rim), :3] = C['gold']
        sb = np.exp(-((dv - 14) / 10) ** 2) * 0.35 * rim
        arr[(noise(h, w, seed + 21, x0, y0) < sb) & (A > 0.5), :3] = C['petrol']
    # akşam renk ayarı: sıcak ışık, serin gölge; hava perspektifi (sırta doğru artar)
    rgb = arr[..., :3]
    lum = rgb.mean(-1, keepdims=True)
    warm = rgb * np.array([1.08, 0.97, 0.78], np.float32)
    rgb = rgb * (1 - grade) + warm * grade
    rgb = rgb * 0.88 + lum * 0.12
    hz = haze + haze_top * np.exp(-np.clip(dv, 0, None) / 28)
    hzc = C[cn('haze')] * (1 - smooth(200, 1300, XX))[..., None] + mix('gold', 'peach', 0.5) * smooth(200, 1300, XX)[..., None]
    rgb = rgb * (1 - hz[..., None]) + hzc * hz[..., None]
    arr[..., :3] = np.clip(cv2.GaussianBlur(rgb, (0, 0), 0.42), 0, 1)
    return arr, meta

def scatter_trees(arr, x0, y0, cell, tmap, rng, size_fn, hedge_n=0, sp=(17, 9), fruit=None, kinds=(('round', 1.0),)):
    """meyve bahçelerine sıra ağaç; çitlere tek tük (servi, kavak, yuvarlak). Arkadan öne çizilir."""
    h, w = cell.shape
    placed = []
    for c_ in np.unique(cell[tmap == 'orchard']):
        ys2, xs2 = np.nonzero((cell == c_) & (arr[..., 3] > 0.95))
        if len(xs2) == 0: continue
        xa, xb, ya, yb = xs2.min(), xs2.max(), ys2.min(), ys2.max()
        y = ya + 2.5
        k = 0
        while y < yb:
            sc = size_fn(y + y0)
            x = xa + 2 + ((k % 2) * 0.5 + 0.25 * rng.random()) * sp[0] * sc
            while x < xb:
                xi, yi = int(x), int(y)
                if 0 <= xi < w and 0 <= yi < h and cell[yi, xi] == c_ and cell[min(h - 1, yi + 2), xi] == c_ and arr[max(0, yi - 4), xi, 3] > 0.95:
                    placed.append((x, y, sc * (0.85 + 0.3 * rng.random()), 'round', True))
                x += sp[0] * sc
            y += sp[1] * sc; k += 1
    edge = np.zeros_like(cell, bool)
    edge[:, 1:] |= cell[:, 1:] != cell[:, :-1]
    edge[1:, :] |= cell[1:, :] != cell[:-1, :]
    eys, exs = np.nonzero(edge & (arr[..., 3] > 0.9))
    kn = [k[0] for k in kinds]; kw = np.array([k[1] for k in kinds], np.float64); kw /= kw.sum()
    if len(exs) and hedge_n:
        idx = rng.choice(len(exs), size=min(hedge_n, len(exs)), replace=False)
        for i in idx:
            sc = size_fn(eys[i] + y0)
            placed.append((float(exs[i]), float(eys[i]), sc * (1.0 + 0.5 * rng.random()), kn[rng.choice(len(kn), p=kw)], False))
    placed.sort(key=lambda p: p[1])
    for (x, y, sc, kind, orch) in placed:
        r = (4.0 if orch else 5.0) * sc * (0.75 if kind != 'round' else 1.0)
        sd = int(x * 7 + y * 13)
        put_tree(arr, kind, x, y, r, sd)
        if orch and fruit is not None and r > 3.2:
            for j in range(3 if r > 5 else 2):
                fx = x + (rng.random() - 0.35) * r * 1.3; fy = y - r * (1.25 + rng.random() * 0.8)
                xi, yi = int(fx), int(fy)
                rr = max(1, int(round(r * 0.16)))
                if 1 <= xi < w - rr and 1 <= yi < h - rr:
                    arr[yi - rr + 1:yi + 1, xi:xi + rr, :3] = C[fruit[j % len(fruit)]]
    return placed

# ---- uzak ova (D_PLAIN)
PLAIN_BOX = (-420, 520, 1560, 900)
def _plain_ridge(xs):
    coast = 548 + 2 * np.sin(xs / 90) + 1.5 * np.sin(xs / 31)
    sea = 549 + 13 * smooth(300, 520, xs) + 4 * np.sin(xs / 140) * smooth(300, 520, xs)
    return np.where(xs < 300, coast, sea).astype(np.float32)
def _plain():
    def extra(arr, x0, y0, cell, tmap, rng, meta):
        for i in range(30):      # uzak kasaba (kıyıda)
            x = 840 + rng.normal() * 34 - x0; y = 572 + abs(rng.normal()) * 6 - y0
            xi, yi = int(x), int(y)
            if 0 <= xi < arr.shape[1] - 2 and 0 <= yi < arr.shape[0] - 2:
                arr[yi:yi + 2, xi:xi + 2, :3] = C['cream'] if i % 3 else C['coral']
        scatter_trees(arr, x0, y0, cell, tmap, rng, lambda y: 0.32 + (y - 548) / 330, hedge_n=160, sp=(14, 7),
                      kinds=(('round', 2), ('cypress', 1), ('poplar', 0.6)))
    rows = [(5, (40, 110), 1), (12, (50, 140), 1), (22, (60, 160), 1), (38, (70, 190), 1), (60, (90, 230), 1), (95, (100, 260), 1.6), (400, (120, 300), 1.6)]
    rivers = [([(1010, 563), (960, 570), (905, 578), (930, 590), (880, 606), (800, 622), (760, 640), (700, 660), (640, 690)], 3, 9)]
    arr, meta = paint_land(PLAIN_BOX, _plain_ridge, rows, (560, 300), seed=110, haze=0.36, haze_top=0.22, rivers=rivers, extra=extra,
                           pool=POOL_FAR, rim=0.0, grade=0.35)
    return rgba_img(arr), meta

# ---- orta tepeler (D_MID): köy burada
MID_BOX = (-420, 560, 1560, 1060)
def _mid_ridge(xs):
    return (640 - 24 * np.exp(-((xs - 660) / 250) ** 2) + 14 * np.sin(xs / 210 + 0.8) + 6 * np.sin(xs / 77 + 1.9)
            + 16 * smooth(900, 1300, xs) - 10 * smooth(-100, -400, xs)).astype(np.float32)
VILLAGE = [(600, 630, 'coral'), (622, 626, 'coral'), (646, 629, 'd_madder'), (575, 640, 'coral'), (612, 645, 'coral'), (640, 648, 'coral'),
           (668, 641, 'coral'), (692, 636, 'd_madder'), (590, 660, 'coral'), (628, 664, 'coral'), (660, 661, 'd_madder'), (700, 655, 'coral'),
           (720, 648, 'coral'), (552, 655, 'coral')]
def _mid():
    def extra(arr, x0, y0, cell, tmap, rng, meta):
        scatter_trees(arr, x0, y0, cell, tmap, rng, lambda y: 0.6 + (y - 620) / 250, hedge_n=110, sp=(15, 8), fruit=['coral', 'mustard'],
                      kinds=(('round', 2), ('cypress', 1.2), ('poplar', 0.8)))
        wins = []
        mq = _mosque()
        stamp(arr, _shadow_blob(30, 3.5, 0.75, 'petrol', 5, 0.75), 650 - x0 - 22, 623 - y0, 0.5, 0.5)
        stamp(arr, mq, 650 - x0, 623 - y0, 0.3, 1.0)
        for i, (hx_, hy_, rf) in enumerate(sorted(VILLAGE, key=lambda v: v[1])):
            wd = 13 + (i * 7) % 5; ht = 9 + (i * 5) % 4
            img, win, base = _house(wd, ht, 500 + i, roof=rf)
            stamp(arr, _shadow_blob(wd * 1.3, 3, 0.75, 'petrol', 600 + i, 0.75), hx_ - x0 - wd * 0.9, hy_ - y0 + 1, 0.5, 0.5)
            ox_, oy_ = hx_ - x0 - base[0], hy_ - y0 - base[1]
            stamp(arr, img, ox_, oy_, 0.0, 0.0)
            wins.append([float(ox_ + win[0] + x0), float(oy_ + win[1] + y0)])
        meta['windows'] = wins
        for j in range(18):       # köy çevresi: servi ve meyve ağaçları
            a = rng.random() * 6.28
            x = 640 + math.cos(a) * (95 + rng.random() * 40) - x0; y = 648 + math.sin(a) * 24 - y0
            put_tree(arr, 'cypress' if j % 3 == 0 else 'round', x, y, 5 + rng.random() * 2, 700 + j)
    rows = [(9, (60, 150), 1), (21, (80, 190), 1), (38, (90, 220), 1.6), (62, (110, 260), 1.6), (96, (130, 300), 2), (150, (150, 340), 2), (900, (170, 380), 2)]
    rivers = [([(1300, 645), (1180, 664), (1060, 684), (990, 706), (1040, 734), (980, 770), (860, 800), (740, 834), (640, 900)], 5, 15)]
    force = [(640, 640, 'green'), (690, 690, 'wheat'), (520, 700, 'olive'), (470, 660, 'orchard'), (820, 700, 'vine'), (300, 680, 'wheat'),
             (150, 700, 'orchard'), (380, 760, 'green'), (560, 760, 'stubble'), (880, 650, 'olive'), (240, 640, 'green')]
    bumps = [(680, 30, 260, 60, 18), (180, 70, 200, 70, 14), (1050, 60, 220, 60, 12), (420, 140, 260, 90, 14)]
    arr, meta = paint_land(MID_BOX, _mid_ridge, rows, (560, 380), seed=220, haze=0.13, haze_top=0.2, rivers=rivers, force=force, extra=extra, crop_name='d_midcrop',
                           bumps=bumps, grade=0.32)
    return rgba_img(arr), meta

# ---- yakın vadi (D_NEAR): buğday ve ekin yığınları, bağ, bahçe ve kovanlar, mera, ırmak
NEAR_BOX = (-420, 700, 1560, 1440)
def _near_ridge(xs):
    return (772 + 14 * np.sin(xs / 260 + 2.2) + 7 * np.sin(xs / 95 + 0.3) - 24 * np.exp(-((xs - 120) / 220) ** 2)
            + 20 * smooth(1000, 1450, xs)).astype(np.float32)
WHEAT_PT = (690, 840)
PASTURE = (800, 925)
HIVES = (1020, 866)
def _near():
    def extra(arr, x0, y0, cell, tmap, rng, meta):
        # ekin yığınları: biçilmiş tarlada
        hs = _haystack(7.5)
        for c_ in np.unique(cell[tmap == 'stubble'])[:6]:
            ys2, xs2 = np.nonzero(cell == c_)
            for q in range(7):
                j = rng.integers(0, len(xs2))
                x, y = xs2[j], ys2[j]
                if cell[min(cell.shape[0] - 1, y + 3), x] != c_: continue
                sc = 0.8 + (y + y0 - 770) / 260
                stamp(arr, _shadow_blob(9 * sc, 1.6 * sc, 0.8, 'petrol', 40 + q, 0.85), x - 8 * sc, y + 0.5, 0.5, 0.5)
                stamp(arr, hs if sc > 0.95 else np.asarray(rgba_img(hs).resize((max(2, int(hs.shape[1] * sc)), max(2, int(hs.shape[0] * sc))), Image.LANCZOS), np.float32) / 255.0,
                      x, y + 1, 0.5, 1.0)
        scatter_trees(arr, x0, y0, cell, tmap, rng, lambda y: 1.0 + (y - 770) / 220, hedge_n=170, sp=(17, 9), fruit=['coral', 'mustard', 'coral'],
                      kinds=(('round', 2), ('cypress', 0.8), ('poplar', 1.0)))
        # kovanlar: bahçenin kenarında, çiçekli tarlanın yanında, iki sıra saman kovan
        sk = _skep(r=4.2)
        bx_, by_ = HIVES[0] - x0, HIVES[1] - y0
        for row_ in range(2):
            yb = by_ + row_ * 7
            stamp(arr, _shadow_blob(34, 2.4, 0.85, 'petrol', 31 + row_, 0.85), bx_ - 18, yb + 1, 0.5, 0.5)
            arr[int(yb):int(yb) + 2, int(bx_ - 22):int(bx_ + 26), :3] = C['wood2']
            for i in range(5):
                stamp(arr, sk, bx_ - 18 + i * 9.5 + row_ * 4, yb, 0.5, 1.0)
        # ırmak boyu kavaklar
        rv = np.array(meta['rivers'][0], np.float32)
        for i in range(2, len(rv) - 1, 2):
            p = rv[i]
            if p[1] < 800 or p[1] > 1060: continue
            put_tree(arr, 'poplar', p[0] - x0 + 22, p[1] - y0 - 2, 6.5 * (1.0 + (p[1] - 770) / 220), 900 + i)
        # buğday tarlası maskesi (rüzgâr dalgası için)
        c_ = int(cell[int(WHEAT_PT[1] - y0), int(WHEAT_PT[0] - x0)])
        m = (cell == c_).astype(np.float32) * (arr[..., 3] > 0.5)
        ys2, xs2 = np.nonzero(m)
        meta['wheat'] = [int(xs2.min()), int(ys2.min()), int(xs2.max()) + 1, int(ys2.max()) + 1]
        np.save(os.path.join(lib.ASSET_DIR, 'd_wheatmask.npy'), m[ys2.min():ys2.max() + 1, xs2.min():xs2.max() + 1].astype(np.uint8))
    rows = [(12, (60, 130), 1.6), (30, (70, 150), 1.6), (56, (80, 170), 2), (92, (90, 190), 2), (140, (100, 210), 2), (200, (110, 230), 2),
            (270, (120, 250), 2), (900, (130, 260), 2)]
    rivers = [([(1560, 800), (1440, 812), (1330, 836), (1250, 880), (1290, 930), (1200, 990), (1120, 1060), (1060, 1160), (1000, 1300)], 8, 34)]
    force = [(WHEAT_PT[0], WHEAT_PT[1], 'wheat'), (150, 800, 'orchard'), (380, 790, 'vine'), (PASTURE[0], PASTURE[1], 'pasture'),
             (1000, 815, 'orchard'), (560, 785, 'olive'), (880, 785, 'plow'), (40, 790, 'green'), (560, 900, 'stubble'), (420, 860, 'green'),
             (1180, 800, 'green'), (290, 840, 'garden'), (1060, 880, 'bloom'), (200, 900, 'olive'), (980, 960, 'vine'), (700, 1000, 'orchard'),
             (420, 980, 'wheat'), (1150, 940, 'stubble'), (820, 800, 'green'), (1000, 1060, 'green'), (300, 1060, 'orchard')]
    bumps = [(300, 80, 260, 70, 18), (900, 60, 240, 60, 16), (620, 200, 300, 110, 22), (1250, 140, 260, 90, 18)]
    arr, meta = paint_land(NEAR_BOX, _near_ridge, rows, (560, 420), seed=330, haze=0.04, haze_top=0.14, rivers=rivers, force=force, extra=extra, crop_name='d_nearcrop',
                           bumps=bumps, grade=0.3)
    return rgba_img(arr), meta

# ------------------------------------------------------------------ tepe (adamın durduğu yer) — dünya koordinatı (d=1)
def crest_y(x):
    """yuvarlak tepe başı: adamın çevresi en yüksek, sağa doğru vadiye hafifçe iner"""
    x = np.asarray(x, np.float32)
    return (996 + 2.5 * np.sin(x / 47 + 0.4) + 1.5 * np.sin(x / 17) + 36 * smooth(950, 2400, x) ** 1.3 + 14 * smooth(250, -300, x)).astype(np.float32)

def plateau_tone(xs, ys):
    d = ys - crest_y(xs)[None, :]
    t = 0.86 - 0.36 * smooth(6, 80, d) - 0.1 * smooth(80, 420, d) - 0.1 * smooth(640, 900, d)
    roll = 0.05 * np.sin(ys / 95 + np.sin(xs[None, :] / 260) * 1.4) * smooth(500, 760, d)     # bandın altında hafif yamaç dalgası
    return np.clip(t + 0.03 * np.sin(xs[None, :] / 140 + ys / 300) + roll, 0, 1), d

def grass_streaks(lay, xs, ys, d, seed, k=1.0):
    """bandın altında seyrek, dikey ot çizgileri (düşük karşıtlık); aşağı doğru iri"""
    h, w = lay.shape[:2]
    n = noise_raw(h, w, seed % 4, seed)
    L = max(3, int(7 * k))
    nv = cv2.blur(n, (1, L))
    dens = smooth(560, 900, d) * 0.035
    m = nv > np.quantile(nv, 0.985)
    m &= (noise_raw(h, w, (seed + 1) % 4, seed) < dens * 30)
    lay[m, :3] = lay[m, :3] * 0.55 + C['emerald'] * 0.45
    return lay

CREST_BOX = (-300, 930, 2640, 1700)
def _crest(box=CREST_BOX, k=1.25):
    """tepe başı: sırtta altın kenar, kamera tarafı gölgede (mana bandı sakin, orta-koyu); alt kenarı alttaki katmana yumuşak geçer"""
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    xs = np.arange(w, dtype=np.float32) / k + x0
    ys = np.arange(h, dtype=np.float32)[:, None] / k + y0
    top = crest_y(xs)
    blades = (2.0 * np.abs(np.sin(xs * 0.9)) ** 6 + 1.5 * np.abs(np.sin(xs * 0.37 + 1)) ** 8)
    A = smooth(-0.5 / k, 0.5 / k, ys - (top - blades)[None, :]) * smooth(y1, y1 - 120, ys)
    t, d = plateau_tone(xs, ys)
    lay = grain_paint(A, 'leaf2', t=t, sh='petrol', sh2='deep', hi=cn('olive'), sh_rng=(0.2, 0.66), sh2_rng=(0.74, 1.0),
                      hi_rng=(0.66, 1.0), hi_amt=0.9, seed=401, soft=0.0)
    lay = grass_streaks(lay, xs, ys, d, 405, k)
    rimd = np.exp(-np.clip(d, 0, None) / 6.0) * (A > 0.3)
    lay[noise(h, w, 402) < rimd * 0.85, :3] = C['mustard']
    lay[noise(h, w, 403) < rimd ** 2 * 0.65, :3] = C['gold']
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.42)
    return rgba_img(lay)

def _crest_low(box=(-1000, 1560, 3300, 3500), k=0.8):
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    xs = np.arange(w, dtype=np.float32) / k + x0
    ys = np.arange(h, dtype=np.float32)[:, None] / k + y0
    t, d = plateau_tone(xs, ys)
    lay = grain_paint(np.ones((h, w), np.float32), 'leaf2', t=t, sh='petrol', sh2='deep', hi=cn('olive'), sh_rng=(0.2, 0.66), sh2_rng=(0.74, 1.0),
                      hi_rng=(0.66, 1.0), hi_amt=0.9, seed=404, soft=0.0)
    lay = grass_streaks(lay, xs, ys, d, 406, k)
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.42)
    return rgba_img(lay)


# ------------------------------------------------------------------ ön plan: öndeki koyu sırt
MOUND_BOX = (-1100, 1740, 3400, 3560)
def mound_y(x):
    x = np.asarray(x, np.float32)
    return (1850 + 26 * np.sin(x / 380 + 1.0) + 10 * np.sin(x / 130 + 0.3)).astype(np.float32)

def _mound(box=MOUND_BOX, k=0.7):
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    xs = np.arange(w, dtype=np.float32) / k + x0
    ys = np.arange(h, dtype=np.float32)[:, None] / k + y0
    top = mound_y(xs)
    A = smooth(-0.6 / k, 0.6 / k, ys - top[None, :])
    d = ys - top[None, :]
    t = np.clip(0.42 - 0.2 * smooth(10, 160, d) - 0.12 * smooth(300, 1200, d) + 0.04 * np.sin(xs[None, :] / 170), 0, 1)
    lay = grain_paint(A, 'petrol', t=t, sh=cn('shade'), sh2='deep', hi='leaf2', sh_rng=(0.4, 0.75), sh2_rng=(0.62, 0.95), hi_rng=(0.4, 0.6),
                      hi_amt=0.7, seed=420, soft=0.0)
    rimd = np.exp(-np.clip(d, 0, None) / (3.0 / k)) * (A > 0.3)
    lay[noise(h, w, 421) < rimd * 0.8, :3] = C[cn('olive')]
    lay[noise(h, w, 422) < rimd ** 2 * 0.55, :3] = C['gold']
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.42)
    return rgba_img(lay)

def _fg_tuft(i):
    """öndeki sırtın üstünde ters ışıkta ot: koyu yaprak, ışığa bakan kenarı altın"""
    rng = np.random.default_rng(940 + i)
    w, h = 90, 150
    sc = 2
    s = Sheet(w * sc, h * sc)
    for j in range(7):
        bx = w * sc / 2 + (rng.random() - 0.5) * w * sc * 0.4
        lean = (rng.random() - 0.45) * w * sc * 0.9
        bh = h * sc * (0.45 + 0.55 * rng.random()); bw = (2.6 + rng.random() * 2.2) * sc
        tip = (bx + lean, h * sc - bh)
        pts = path([((bx - bw, h * sc), (bx - bw * 0.5, h * sc - bh * 0.5), (tip[0] - lean * 0.25, tip[1] + bh * 0.25), tip),
                    (tip, (tip[0] - lean * 0.1, tip[1] + bh * 0.3), (bx + bw * 0.5, h * sc - bh * 0.45), (bx + bw, h * sc))])
        s.shape(poly(pts), 'petrol' if j % 3 else cn('shade'), tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.6,
                sh='deep', sh_rng=(0.5, 1.0), seed=950 + j)
    a = rim_light(s.a, 'gold', width=2.2 * sc, dens=0.75, seed=13, diry=-0.8)
    a = rim_light(a, cn('olive'), width=4.0 * sc, dens=0.35, seed=14, diry=-0.8)
    return rgba_img(a).resize((w, h), Image.LANCZOS)

def _shade_flower(i):
    im = flower_img(20, petals=5 + i % 2, base=['sand', 'rose', 'cream'][i], sh=['peach', 'coral', 'peach'][i], center='mustard', csh='wood',
                    seed=660 + i, stem_h=100)
    a = np.asarray(im, np.float32) / 255.0
    a = a.copy(); a[..., :3] = a[..., :3] * 0.72 + C['petrol'] * 0.1
    a = rim_light(a, 'gold', width=2.0, dens=0.6, seed=15 + i)
    return rgba_img(a)

def crop_wind(name, box, hz):
    """ekin tarlalarında akşam rüzgârı: sağdan sola ilerleyen yumuşak dalgalarda ışık taneleri (sabit tane, kayan yoğunluk)"""
    cm = np.load(os.path.join(lib.ASSET_DIR, name + '.npy'))
    ys_, xs_ = np.nonzero(cm)
    x0_, x1_, y0_, y1_ = xs_.min(), xs_.max() + 1, ys_.min(), ys_.max() + 1
    cm = cm[y0_:y1_, x0_:x1_]
    hh, ww = cm.shape
    n = noise_raw(hh, ww, 3, 771)
    xx = np.arange(ww, dtype=np.float32)[None, :] + x0_ + box[0]
    yy = np.arange(hh, dtype=np.float32)[:, None] + y0_ + box[1]
    ph0 = (xx + (yy - 800) * 1.6) / 120.0
    c1 = C['gold'] * (1 - hz) + C[cn('haze')] * hz
    c2 = mix(cn('olive'), 'gold', 0.35) * (1 - hz) + C[cn('haze')] * hz
    m1 = cm == 1; m2 = cm == 2
    out = np.zeros((hh, ww, 4), np.float32)
    def fn(t):
        w_ = np.clip(np.sin(ph0 + t * 1.9), 0, 1) ** 3 * (0.5 + 0.5 * np.sin(xx / 410 - t * 0.6))
        d1 = w_ * 0.34; d2 = w_ * 0.22
        out[..., 3] = 0
        a = m1 & (n < d1); b = m2 & (n < d2)
        out[a, :3] = c1; out[a, 3] = 1
        out[b, :3] = c2; out[b, 3] = 1
        return out, x0_, y0_
    return fn

def _gust(i):
    """rüzgâr izi: yatay, uçları incelen açık yeşil tane şeridi"""
    rng = np.random.default_rng(970 + i)
    w, h = 420 + 80 * i, 46
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    env = np.sin(np.pi * xx / w) ** 1.2
    cy = h / 2 + 6 * np.sin(xx / 70 + i)
    band = np.exp(-((yy - cy) / (7 + 5 * env)) ** 2) * env
    m = noise_raw(h, w, i % 4, 980 + i) < band * 0.55
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = mix('leaf2', 'emerald', 0.55); out[..., 3] = m * 0.9
    return rgba_img(out)

# ------------------------------------------------------------------ hareketli öğeler
def _bird(phase, span=34, sc=4):
    """uzak kuş: gövde küçük, iki kavisli kanat ("M" silueti). phase 0 yukarı, 1 düz, 2 aşağı"""
    S = span * sc
    w, h = int(S * 1.15), int(S * 0.8)
    s = Sheet(w, h); cx, cy = w / 2, h * 0.5
    lift = [-0.3, -0.05, 0.2][phase]
    bend = [0.12, 0.06, -0.02][phase]
    for sgn in (-1, 1):
        tip = (cx + sgn * S * 0.5, cy + S * lift)
        elb = (cx + sgn * S * 0.22, cy - S * bend + S * lift * 0.35)
        up = path([((cx + sgn * S * 0.03, cy - S * 0.02), (cx + sgn * S * 0.1, cy - S * bend * 1.2), elb, elb),
                   (elb, (elb[0] + sgn * S * 0.1, elb[1] + S * (lift - 0) * 0.2), (tip[0] - sgn * S * 0.08, tip[1] - S * 0.01), tip)])
        dn = path([(tip, (tip[0] - sgn * S * 0.1, tip[1] + S * 0.04), (elb[0] + sgn * S * 0.04, elb[1] + S * 0.07), (elb[0], elb[1] + S * 0.06)),
                   ((elb[0], elb[1] + S * 0.06), (cx + sgn * S * 0.1, cy + S * 0.05), (cx + sgn * S * 0.04, cy + S * 0.05), (cx, cy + S * 0.05))])
        s.shape(poly(up + dn), 'night', tone=None)
    s.shape(ellipse(cx, cy + S * 0.02, S * 0.045, S * 0.06), 'night', tone=None)
    s.shape(poly([(cx - S * 0.03, cy + S * 0.06), (cx + S * 0.03, cy + S * 0.06), (cx, cy + S * 0.13)]), 'night', tone=None)
    a = rim_light(s.a, 'peach', width=sc * 1.0, dens=0.5, seed=9, diry=-0.9)
    return rgba_img(a).resize((w // sc, h // sc), Image.LANCZOS)

def _sheep(face=1, sc=4):
    w, h = 24 * sc, 16 * sc
    s = Sheet(w, h); cx, by = w / 2, h - 1 * sc
    for dx in (-5, -2, 3, 6):
        s.shape(poly([(cx + dx * sc - 0.7 * sc, by - 5 * sc), (cx + dx * sc + 0.7 * sc, by - 5 * sc), (cx + dx * sc + 0.6 * sc, by), (cx + dx * sc - 0.6 * sc, by)]), 'wood2', tone=None)
    body = many(*[ellipse(cx + ox * sc, by - 7.5 * sc + oy * sc, 3.6 * sc, 3.3 * sc) for ox, oy in ((-4, 0.3), (-1.5, -0.8), (1.5, -0.6), (4, 0.2), (0, 0.6))])
    s.shape(body, 'ivory', sh='sand', sh2='peach', hi='cream', sh_rng=(0.4, 0.9), sh2_rng=(0.75, 1), seed=91, tk=dict(r=3 * sc))
    hx_ = cx + face * 8 * sc
    s.shape(ellipse(hx_, by - 8.6 * sc, 2.4 * sc, 1.9 * sc), 'wood2', tone=None)
    s.shape(ellipse(hx_ - face * 1.6 * sc, by - 9.6 * sc, 1.1 * sc, 0.7 * sc), 'wood2', tone=None)
    a = rim_light(s.a, 'gold', width=1.2 * sc, dens=0.7, seed=19)
    return rgba_img(a).resize((w // sc, h // sc), Image.LANCZOS)

def _glow(r, color='d_ember', core=2.0):
    w = int(r * 2 + 4)
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2, yy - w / 2) / r
    a = np.clip(1 - d, 0, 1) ** 1.7 * 0.62 + smooth(core / r + 0.08, core / r - 0.04, d) * 0.6
    out = np.zeros((w, w, 4), np.float32); out[..., :3] = col(color); out[..., 3] = np.clip(a, 0, 1)
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.6)
    return rgba_img(out)

def _star(r=2.2):
    w = 12
    yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2 + 0.5, yy - w / 2 + 0.5)
    a = np.clip(1 - d / r, 0, 1) ** 1.2 + 0.25 * np.clip(1 - d / (r * 2.5), 0, 1)
    out = np.zeros((w, w, 4), np.float32); out[..., :3] = C['ivory']; out[..., 3] = np.clip(a, 0, 1)
    return rgba_img(out)

def _smoke(seed):
    w, h = 16, 70
    rng = np.random.default_rng(seed); ph = rng.random() * 6
    pts_l, pts_r = [], []
    for i in range(30):
        u = i / 29; y = h - 2 - u * (h - 6)
        x = w / 2 + 3.5 * math.sin(u * 4.5 + ph) * u
        hw = 1.2 + 2.6 * u
        pts_l.append((x - hw, y)); pts_r.append((x + hw, y))
    A = mask_from(poly(pts_l + pts_r[::-1]), h, w)
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w))
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['lav']
    out[..., 3] = A * (noise_raw(h, w, seed % 4, seed) < (yy ** 0.6) * 0.8) * 0.55
    return rgba_img(out)

class OverlayHook:
    """yerel koordinatta, her karede hesaplanan RGBA kaplamayı (ör. buğday dalgası) M ile çizer"""
    def __init__(self, fn): self.fn = fn
    def __call__(self, canvas, M, t, a):
        r = self.fn(t)
        if r is None: return
        arr, ox, oy = r
        n = Node(rgba_img(arr))
        blit(canvas, n, M @ mT(ox, oy), a)

# ------------------------------------------------------------------ özel çekim: uzak katmanlar → alacakaranlık → kavis bükmesi → yakın katmanlar
class DShot(Shot):
    def render(self, t):
        canvas = Image.new('RGBA', (W, H + MG), self.bg + (255,))
        Mo = mT(0, MG)
        far = [L for L in self.layers if L.depth < 0.99]
        near = [L for L in self.layers if L.depth >= 0.99]
        for L in far:
            if L.name.startswith('emis'): continue
            draw_node(canvas, L, Mo @ self.cam.mat(t, L.depth), t)
        dk = dusk(t)
        r = rise(t)
        yh = horizon_y(t) + MG
        if dk > 0.001:
            a = np.asarray(canvas, np.float32)
            yy = np.arange(H + MG, dtype=np.float32)[:, None]
            xx = np.arange(W, dtype=np.float32)[None, :]
            glow = np.exp(-(((xx - 1000) / 420) ** 2 + ((yy - yh) / 120) ** 2))
            prof = (0.55 * smooth(yh, yh - 600, yy) + 0.40 * smooth(yh - 30, yh + 120, yy)) * (1 - 0.75 * glow)
            k = (dk * prof)[..., None]
            a[..., :3] = a[..., :3] * (1 - k) + np.array([20, 28, 60], np.float32) * k
            canvas = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
        for L in far:
            if not L.name.startswith('emis'): continue
            draw_node(canvas, L, Mo @ self.cam.mat(t, L.depth), t)
        if r > 0.001:
            a = np.asarray(canvas)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            crest = 1030.0
            wy = smooth(crest - 30, yh - MG + 40, yy) * smooth(-MG, 160, yy)
            dy = CURVE * r * ((xx - 520) / 540) ** 2 * wy
            out = cv2.remap(a, xx, yy + MG - dy, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            canvas = Image.fromarray(out, 'RGBA')
        else:
            canvas = canvas.crop((0, MG, W, H + MG))
        for L in near:
            draw_node(canvas, L, self.cam.mat(t, L.depth), t)
        return canvas

# ------------------------------------------------------------------ kur
def k2node(img, d, ox, oy, **kw):
    return Node(img, pos=k2pos(d, ox, oy), scale=1.0 / ez2(d), depth=d, **kw)

def build():
    L = []
    # gök
    L.append(k2node(cached('d_sky', _sky), D_SKY, SKY_BOX[0], SKY_BOX[1], name='sky'))
    # yıldızlar (43.8'de soluk belirir; yavaş pırıltı)
    st = cached('d_star', _star)
    rng = np.random.default_rng(44)
    stars = Node(None, pos=k2pos(D_SKY, 0, 0), scale=1.0 / ez2(D_SKY), depth=D_SKY, name='emis_stars')
    for i, (sx, sy) in enumerate([(130, 120), (330, 60), (520, 170), (700, 90), (880, 200), (250, 250), (980, 70), (610, 300), (60, 330),
                                  (430, 340), (800, 330), (160, 30)]):
        t0 = T_STAR + (i % 4) * 0.12
        per = 2.6 + (i % 5) * 0.45
        L_ = 0.75 + 0.25 * ((i * 7) % 5) / 4
        stars.children.append(Node(st, anchor=(6, 6), pos=(sx, sy), scale=0.95 + 0.55 * ((i * 3) % 4) / 3,
                                   alpha=(lambda t, t0=t0, per=per, L_=L_, i=i: L_ * smooth(t0, t0 + 0.9, t) * (0.75 + 0.25 * math.sin(2 * math.pi * t / per + i)))))
    L.append(stars)
    # bulutlar (yavaş kayar)
    for i, (x, y, w, h, sp) in enumerate([(-260, 300, 520, 70, -9.0), (380, 200, 420, 56, -7.0), (860, 330, 460, 62, -11.0), (120, 430, 360, 44, -8.0), (1200, 250, 380, 50, -10.0), (1700, 380, 400, 52, -9.5)]):
        c = cached(f'd_cloud{i}', lambda w=w, h=h, i=i: _cloud(w, h, seed=50 + i))
        L.append(Node(c, pos=(lambda t, x=x, y=y, sp=sp: (k2pos(D_CLOUD, x, y)[0] + sp * (t - T0) / ez2(D_CLOUD), k2pos(D_CLOUD, x, y)[1])),
                      scale=1.0 / ez2(D_CLOUD), depth=D_CLOUD))
    # ufuk: dağlar ve deniz
    L.append(k2node(cached('d_horizon', _horizon), D_HOR, HOR_BOX[0], HOR_BOX[1]))
    # deniz ışıltısı (döngü): parıltı yolunda yavaşça yanıp sönen kısa çizgiler
    gl = Node(None, pos=k2pos(D_HOR, 0, 0), scale=1.0 / ez2(D_HOR), depth=D_HOR)
    dash = cached('d_dash', lambda: _dash(10, 2))
    rng = np.random.default_rng(3)
    for i in range(16):
        gx = 1030 + rng.normal() * 40 + (i % 4) * 8; gy = HY + 4 + rng.random() * 34
        per = 1.6 + rng.random() * 1.6; ph = rng.random() * 6
        gl.children.append(Node(dash, anchor=(7, 2), pos=(gx + (gy - HY) * 0.6, gy), scale=0.6 + (gy - HY) / 50,
                                alpha=(lambda t, per=per, ph=ph: max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 2 * 0.9)))
    L.append(gl)
    # uzak ova
    pimg, pm = cached('d_plain', _plain, meta=True)
    L.append(k2node(pimg, D_PLAIN, PLAIN_BOX[0], PLAIN_BOX[1]))
    # orta tepeler ve köy
    mimg, mm = cached('d_mid', _mid, meta=True)
    mid = k2node(mimg, D_MID, MID_BOX[0], MID_BOX[1])
    L.append(mid)
    ox, oy = MID_BOX[0], MID_BOX[1]
    sm = [cached(f'd_smoke{j}', lambda j=j: _smoke(30 + j)) for j in range(2)]
    for j, (wx, wy) in enumerate([mm['windows'][2], mm['windows'][9], mm['windows'][5]]):
        per = 4.2 + j * 0.7
        for q in range(2):
            off = q * per / 2
            def spos(t, wx=wx, wy=wy, off=off, per=per):
                u = ((t + off) % per) / per
                return (wx - ox + 2 + 3 * u, wy - oy - 12 - 12 * u)
            def sal(t, off=off, per=per):
                u = ((t + off) % per) / per
                return math.sin(math.pi * u) ** 1.4 * 0.75
            mid.children.append(Node(sm[(j + q) % 2], anchor=(8, 70), pos=spos, alpha=sal, scale=0.45,
                                     shear=lambda t, j=j: 0.25 * math.sin(2 * math.pi * t / 3.3 + j)))
    # köy ışıkları (41.5'ten itibaren üç kademe)
    lights = Node(None, pos=k2pos(D_MID, ox, oy), scale=1.0 / ez2(D_MID), depth=D_MID, name='emis_lights')
    gimg = cached('d_glow', lambda: _glow(14))
    wins = mm['windows']
    order = [3, 7, 1, 10, 5, 12, 0, 8, 13, 2, 6, 11, 4, 9]
    for i, wi in enumerate(order):
        if wi >= len(wins): continue
        t0 = T_LIGHT[i % 3] + (i // 3) * 0.04
        wx, wy = wins[wi]
        lights.children.append(Node(gimg, anchor=(gimg.width / 2, gimg.height / 2), pos=(wx - ox, wy - oy), blend='add',
                                    scale=lambda t, t0=t0: 0.6 * pop(t, t0, 0.16) * (1 + 0.05 * math.sin(t * 2.3 + t0 * 9)),
                                    alpha=lambda t, t0=t0: smooth(t0, t0 + 0.25, t)))
    L.append(lights)
    # yakın vadi
    nimg, nm = cached('d_near', _near, meta=True)
    near = k2node(nimg, D_NEAR, NEAR_BOX[0], NEAR_BOX[1])
    L.append(near)
    nx, ny = NEAR_BOX[0], NEAR_BOX[1]
    # buğday dalgası (döngü + 34.0 olayı) — yerel kaplama
    wx0, wy0, wx1, wy1 = nm['wheat']
    wm = np.load(os.path.join(lib.ASSET_DIR, 'd_wheatmask.npy')).astype(np.float32)
    hh, ww = wm.shape
    wxs = np.arange(ww, dtype=np.float32)[None, :]; wys = np.arange(hh, dtype=np.float32)[:, None]
    n_hi = noise_raw(hh, ww, 1, 909) ; n_lo = noise_raw(hh, ww, 2, 910)
    def wheat_fn(t):
        # sürekli hafif dalga + 34.0'da güçlü rüzgâr dalgası (sağdan sola)
        base = 0.3 * np.clip(np.sin((wxs + wys * 0.8) / 52.0 + t * 2.2), 0, 1) ** 2
        u = (t - T_WAVE) / 1.7
        strong = np.zeros_like(base)
        if -0.1 < u < 1.2:
            xc = ww * (1.1 - 1.25 * ease_out(clamp(u)))
            dd = (wxs + (wys - hh / 2) * 0.9 - xc)
            amp = math.sin(math.pi * clamp(u * 1.1)) ** 0.6
            strong = amp * (0.85 * np.exp(-(dd / 34.0) ** 2) - 0.0)
            dark = amp * 0.55 * np.exp(-((dd - 46) / 26.0) ** 2)
        else:
            dark = np.zeros_like(base)
        dens = np.clip(base + strong, 0, 1)
        out = np.zeros((hh, ww, 4), np.float32)
        m1 = (n_hi < dens) & (wm > 0.5)
        out[m1, :3] = C['gold']; out[m1, 3] = 1
        m2 = (n_hi < dens * 0.45) & (wm > 0.5)
        out[m2, :3] = C['cream']
        m3 = (n_lo < dark) & (wm > 0.5) & ~m1
        out[m3, :3] = C['bread']; out[m3, 3] = 1
        return out, wx0, wy0
    near.children.append(Node(None, hook=OverlayHook(wheat_fn)))
    for band, nm_, box_, hz_ in ((near, 'd_nearcrop', NEAR_BOX, 0.04), (mid, 'd_midcrop', MID_BOX, 0.2)):
        band.children.insert(0, Node(None, hook=OverlayHook(crop_wind(nm_, box_, hz_))))
    # koyunlar: merada yavaşça otlayarak ilerler (döngü)
    shp = [cached('d_sheep_r', lambda: _sheep(1)), cached('d_sheep_l', lambda: _sheep(-1))]
    rng = np.random.default_rng(12)
    for i in range(9):
        bx = PASTURE[0] - 40 + (i % 5) * 15 + rng.random() * 9; by = PASTURE[1] - 5 + (i // 5) * 9 + rng.random() * 5
        face = 0 if rng.random() < 0.6 else 1
        sp = (2.2 + rng.random() * 1.6) * (1 if face == 0 else -1)
        ph = rng.random() * 6
        sc_ = 0.46 + 0.12 * (by - PASTURE[1] + 10) / 30
        near.children.append(Node(shp[face], anchor=(12, 15), pos=(lambda t, bx=bx, by=by, sp=sp, ph=ph: (bx - nx + 0.4 * sp * (t - T0) + 1.0 * math.sin(t * 0.9 + ph), by - ny)),
                                  scale=sc_, rot=lambda t, ph=ph: 2.0 * math.sin(t * 1.7 + ph)))
    # ırmak ışıltısı (döngü)
    dash2 = cached('d_dash2', lambda: _dash(8, 1.6))
    rp = np.array(nm['rivers'][0], np.float32)
    rng = np.random.default_rng(8)
    for i in range(14):
        u = rng.random() * (len(rp) - 1.01); j = int(u); f = u - j
        p = rp[j] * (1 - f) + rp[j + 1] * f
        per = 1.8 + rng.random() * 1.8; ph = rng.random() * 6
        near.children.append(Node(dash2, anchor=(6, 2), pos=(float(p[0] - nx + rng.normal() * 3), float(p[1] - ny)), scale=0.7 + 0.5 * (p[1] - 800) / 300,
                                  alpha=(lambda t, per=per, ph=ph: max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 2 * 0.85)))
    # kuş sürüsü: vadinin üstünden sağdan sola geçer (32.8–35.8)
    bimgs = [cached(f'd_bird{p}', lambda p=p: _bird(p)) for p in range(3)]
    flock = Node(None, pos=k2pos(0.5, 0, 0), scale=1.0 / ez2(0.5), depth=0.5)
    rng = np.random.default_rng(77)
    form = [(0, 0), (-34, -14), (-30, 16), (-66, -26), (-62, 28), (-98, -8), (-104, 34), (-130, -30), (-140, 12)]
    for i, (fx, fy) in enumerate(form):
        t0 = T_BIRDS + i * 0.06
        fl = 0.3 + 0.05 * (i % 3)
        ph = rng.random()
        sc_ = 1.0 + 0.35 * rng.random()
        def bpos(t, fx=fx, fy=fy, t0=t0, i=i):
            u = (t - t0) / 3.0
            x = lerp(-180, 1260, u) + fx
            y = 610 - 90 * u + fy + 10 * math.sin(t * 2.1 + i) - 30 * math.sin(math.pi * clamp(u))
            return (x, y)
        for p in range(4):
            fr = [0, 1, 2, 1][p]
            flock.children.append(Node(bimgs[fr], anchor=(bimgs[fr].width / 2, bimgs[fr].height / 2), pos=bpos, scale=sc_,
                                       rot=lambda t, i=i: -4 + 3 * math.sin(t * 2 + i),
                                       visible=(lambda t, t0=t0, fl=fl, ph=ph, p=p: t0 <= t <= t0 + 3.2 and int(((t - t0) / fl + ph) * 4) % 4 == p)))
    L.append(flock)
    # ---------------- yakın: tepe, adam, sofra, ön plan
    L.append(Node(cached('d_crestlow', _crest_low), pos=(-1000, 1560), scale=1 / 0.8, depth=1.0))
    L.append(Node(cached('d_crest', _crest), pos=(CREST_BOX[0], CREST_BOX[1]), scale=1 / 1.25, depth=1.0))
    # sırttaki otlar (son ışıkta) — sofra bezinin ve adamın ayaklarının altına girmez
    rng = np.random.default_rng(31)
    lit = [cached(f'd_littuft{i}', lambda i=i: _lit_tuft(i)) for i in range(3)]
    for i in range(52):
        gx = -260 + i * 56 + rng.random() * 30
        if 340 < gx < 870: continue
        gy = float(crest_y(gx)) + 2 + rng.random() * 7
        L.append(Node(lit[i % 3], anchor=(lit[i % 3].width / 2, lit[i % 3].height), pos=(gx, gy), rot=sway(5.0, 2.2 + (i % 3) * 0.4, i * 1.3),
                      scale=0.7 + 0.5 * rng.random(), depth=1.0))
    # uzun akşam gölgeleri (sola): adam ve sofra
    msh = cached('d_mansh', lambda: rgba_img(_shadow_blob(150, 7, 0.7, 'petrol', 13, 0.85)))
    L.append(Node(msh, anchor=(msh.width / 2, msh.height / 2), pos=(MAN[0] - 120, MAN[1] + 2), depth=1.0))
    ssh = cached('d_sofrash', lambda: rgba_img(_shadow_blob(240, 16, 0.6, 'petrol', 14, 0.8)))
    L.append(Node(ssh, anchor=(ssh.width / 2, ssh.height / 2), pos=(SOFRA[0] - 60, SOFRA[1] + 92), depth=1.0))
    L.append(sofra_nodes())
    L[-1].depth = 1.0
    L.append(stand_figure(pose, MAN))
    # ayaklarının dibinde açan çiçekler (36.4, 36.75, 37.1)
    fls = [cached(f'd_flower{i}', lambda i=i: flower_img(15, petals=5 + (i % 2), base=['cream', 'rose', 'sand'][i], sh=['peach', 'coral', 'peach'][i],
                                                       center='mustard', csh='coral', seed=600 + i, stem_h=34)) for i in range(3)]
    for i, (fx, t0, sc_) in enumerate([(MAN[0] - 40, T_FLOW[0], 1.0), (MAN[0] - 82, T_FLOW[1], 0.85), (MAN[0] - 118, T_FLOW[2], 0.95),
                                       (MAN[0] - 62, T_FLOW[1] + 0.08, 0.7), (MAN[0] - 150, T_FLOW[2] + 0.08, 0.75)]):
        fy = float(crest_y(fx)) + 6 + (i % 2) * 6
        img = fls[i % 3]
        L.append(Node(img, anchor=(img.width / 2, img.height), pos=(fx, fy), depth=1.0,
                      scale=lambda t, t0=t0, sc_=sc_: sc_ * pop(t, t0, 0.17), rot=sway(3.0, 2.3 + i * 0.3, i)))
    # ön plan: düzlükte birkaç koyu ot öbeği (bantta sakin), altta öndeki koyu sırt ve üstünde kenar ışıklı otlar, çiçek, çalı
    rng = np.random.default_rng(31)
    def wave(amp, per, gx, i, k=260.0):
        return lambda t: amp * math.sin(2 * math.pi * t / per - gx / k) + 0.3 * amp * math.sin(2 * math.pi * t / (per * 0.43) + i)
    tufts = [cached(f'd_tuft{i}', lambda i=i: grass_img(90, 110, n=6, seed=800 + i, base='leaf2', sh='petrol', hi='emerald')) for i in range(3)]
    for i in range(26):
        gx = -400 + i * 118 + rng.random() * 60; gy = 1120 + rng.random() * 560
        L.append(Node(tufts[i % 3], anchor=(45, 110), pos=(gx, gy), rot=wave(5.5, 2.4 + (i % 4) * 0.4, gx, i), scale=0.7 + 0.4 * (gy - 1120) / 560,
                      alpha=0.85, depth=1.0))
    for i in range(22):
        gx = -500 + i * 150 + rng.random() * 90; gy = 1700 + rng.random() * 140
        L.append(Node(tufts[i % 3], anchor=(45, 110), pos=(gx, gy), rot=wave(5.5, 2.3 + (i % 4) * 0.4, gx, i), scale=1.1 + 0.4 * rng.random(), depth=1.0))
    streak = [cached(f'd_gust{i}', lambda i=i: _gust(i)) for i in range(3)]
    for i in range(9):          # düzlükte rüzgâr izleri: otların açık tonlu yüzü, sağdan sola yavaşça geçer (bantta çok soluk)
        per = 6.5 + (i % 3) * 1.1; ph = i * 0.37
        gy = 1180 + (i * 97) % 640
        def gpos(t, per=per, ph=ph, gy=gy, i=i):
            u = ((t - T0) / per + ph) % 1.0
            return (2600 - 3400 * u, gy + 18 * math.sin(u * 6.28 + i))
        def gal(t, per=per, ph=ph, gy=gy):
            u = ((t - T0) / per + ph) % 1.0
            return math.sin(math.pi * u) ** 1.5 * (0.35 + 0.65 * smooth(1350, 1620, gy))
        L.append(Node(streak[i % 3], anchor=(streak[i % 3].width / 2, streak[i % 3].height / 2), pos=gpos, alpha=gal,
                      scale=0.8 + 0.6 * smooth(1150, 1800, gy), depth=1.0))
    L.append(Node(cached('d_mound', _mound), pos=(MOUND_BOX[0], MOUND_BOX[1]), scale=1 / 0.7, depth=1.0))
    fg = [cached(f'd_fgtuft{i}', lambda i=i: _fg_tuft(i)) for i in range(4)]
    bush = cached('d_bush', _bush)
    for c_, (cx_, n_) in enumerate([(-900, 3), (-420, 5), (-80, 2), (330, 6), (760, 3), (1180, 5), (1880, 4), (2250, 6), (2950, 4)]):
        for j in range(n_):
            gx = cx_ + (j - n_ / 2) * 34 + rng.random() * 20
            gy = float(mound_y(gx)) + 8 + rng.random() * 12
            im_ = fg[(c_ + j) % 4]
            L.append(Node(im_, anchor=(im_.width / 2, im_.height), pos=(gx, gy), rot=wave(4.5, 2.5 + (j % 4) * 0.35, gx, j, 300.0),
                          scale=(0.6 + 0.7 * math.sin(math.pi * (j + 0.5) / n_)) * (0.85 + 0.3 * rng.random()), depth=1.0))
    fls = [cached(f'd_wflower{i}', lambda i=i: _shade_flower(i)) for i in range(3)]
    for c_, (cx_, cy_, n_) in enumerate([(-560, 260, 3), (420, 420, 4), (1350, 300, 2), (2150, 520, 4), (2900, 280, 3)]):
        for j in range(n_):
            fx = cx_ + (rng.random() - 0.5) * 170; fy = float(mound_y(fx)) + cy_ + (rng.random() - 0.5) * 120
            fl = fls[(c_ + j) % 3]
            L.append(Node(fl, anchor=(fl.width / 2, fl.height), pos=(fx, fy), rot=wave(4.0, 2.1 + (j % 3) * 0.35, fx, j),
                          scale=1.0 + 0.5 * rng.random(), depth=1.0))
    for i in range(11):
        gx = -800 + i * 390 + rng.random() * 160; gy = float(mound_y(gx)) + 260 + rng.random() * 800
        L.append(Node(fg[(i + 1) % 4], anchor=(fg[0].width / 2, fg[0].height), pos=(gx, gy), rot=wave(3.0, 2.8 + (i % 3) * 0.3, gx, i),
                      scale=1.5 + 0.5 * rng.random(), depth=1.0))
    for i, (bx, by) in enumerate([(-520, 3260), (1150, 3330), (2550, 3280)]):
        L.append(Node(bush, anchor=(bush.width / 2, bush.height), pos=(bx, by), rot=sway(0.6, 3.6, i), depth=1.0))
    return DShot(T0, T1, DCam(cam, ref=REF), L)

def _dash(w, h):
    s = np.zeros((int(h * 2 + 2), int(w + 4), 4), np.float32)
    hh, ww = s.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    a = np.clip(1 - np.abs(xx - ww / 2) / (w / 2), 0, 1) ** 0.7 * np.clip(1 - np.abs(yy - hh / 2) / (h / 2 + 0.3), 0, 1)
    s[..., :3] = C['cream']; s[..., 3] = a
    return rgba_img(s)

def _lit_tuft(i):
    rng = np.random.default_rng(900 + i)
    w, h = 40, 34
    s = Sheet(w * 3, h * 3)
    for j in range(5):
        bx = w * 1.5 + (rng.random() - 0.5) * w * 0.9
        lean = (rng.random() - 0.4) * w * 1.2
        bh = h * 3 * (0.5 + 0.5 * rng.random()); bw = 3.6 + rng.random() * 2
        tip = (bx + lean, h * 3 - bh)
        pts = path([((bx - bw, h * 3), (bx - bw * 0.5, h * 3 - bh * 0.5), (tip[0] - lean * 0.2, tip[1] + bh * 0.2), tip),
                    (tip, (tip[0] - lean * 0.1, tip[1] + bh * 0.3), (bx + bw * 0.5, h * 3 - bh * 0.45), (bx + bw, h * 3))])
        s.shape(poly(pts), cn('olive') if j % 2 else 'emerald', tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])),
                sh='leaf2', hi='gold', sh_rng=(0.4, 0.95), hi_rng=(0.7, 1.0), hi_amt=0.8, seed=910 + j)
    a = rim_light(s.a, 'gold', width=2.5, dens=0.8, seed=11)
    return rgba_img(a).resize((w, h), Image.LANCZOS)

def _bush():
    w, h = 900, 420
    s = Sheet(w, h)
    rng = np.random.default_rng(23)
    for j in range(10):
        bx = w * (0.1 + 0.8 * rng.random()); by = h * (0.45 + 0.4 * rng.random()); r = h * (0.22 + 0.2 * rng.random())
        s.shape(ellipse(bx, by, r * 1.2, r), 'leaf2' if j % 2 else cn('shade'), sh='petrol', sh2='deep', hi='emerald', seed=420 + j,
                tk=dict(r=r * 0.5), hi_amt=0.3, sh_rng=(0.2, 0.8))
    return s.img()
