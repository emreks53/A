# PLAN C (14.4–28.3): "Çünkü ey nefis! Hayr-ı mahz olan vücudu sana giydiren Hâlık-ı Zülcelal, sana iştihalı bir mide
# verdiğinden Rezzak ismiyle bütün mat'umatı bir sofra-i nimet içinde senin önüne koymuştur."
# Fikir: B'deki elma ağacının gölgesinde bir kilim; boş yerde ince taneler süzülür, önce adamın taneli silueti toplanır, sonra içi
# dolar (vücut giydirilir). Önünde yuvarlak sofra bezi ve boş ahşap sini; kamera siniye kayar, yiyecekler sırayla konur; adam
# öne eğilip ekmeği alır, göğsünün önünde tutar; kamera ağacın altını gösterecek kadar geri çekilir.
# Edep: 15.59–18.91 (Hâlık-ı Zülcelal) ve 21.75–25.29 (Rezzak) boyunca yeni olay yok, ışık/parıltı yok, kamera göğe dönmez.
# 3. tur: figür KANONİK (figure.build_parts, üst kol 62 / ön kol 50, el yenin arkasında, iki çıplak taban); gövde sırt çizgisinde
# kuşağın alt kenarından döner (kuşak gövdede, kucak kuşağın üstüne taşar: eğilmede açıklık olmaz).
import math, os, json, numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import lib
from engine import Node, Camera, Shot, draw_node, mT, mS, mR
from scenery import *
import figure as FIG

T0, T1 = 14.4, 28.3
REF = (760, 960)
KF = 1.5            # figür çizim çözünürlüğü ve dünya ölçeği (kanonik birim x 1.5 = dünya pikseli)

EVENTS = [
    (14.4, 'cut', 'elma ağacının gölgesinde kilim: boş yer, havada ince krem/şeftali taneler süzülür; önde boş sini'),
    (14.5, 'main', 'vücut giydirilir: taneler toplanır, önce adamın taneli silueti, sonra içi dolar (14.5-15.5)'),
    (19.0, 'camera', 'kamera adamdan sağdaki siniye kayar, adam ve sofra birlikte kadrajda (19.0-21.6)'),
    (20.0, 'group', 'sinide yemekler belirir: ekmek 20.0, nar-üzüm kâsesi 20.35, ibrik 20.7, hurma-incir tabağı 21.05, çorba 21.4'),
    (25.4, 'main', 'adam öne eğilip yakın eliyle ekmeğe uzanır, ekmeği alır ve göğsünün önünde tutar (25.4-27.3)'),
    (26.6, 'camera', 'kamera geri çekilir: ağacın altında adam ve önündeki dolu sofra (26.6-28.3, kesmede yavaş)'),
    (27.6, 'main', 'B\'deki mavi kuş ağacın alçak dalına konar'),
]
SFX = [(14.4, 'wind', 0.25), (14.5, 'cloth', 0.4), (19.0, 'whoosh_soft', 0.5),
       (20.0, 'pop_soft', 0.38), (20.35, 'pop_soft', 0.34), (20.7, 'pop_soft', 0.34), (21.05, 'pop_soft', 0.32),
       (21.4, 'pop_soft', 0.32), (25.4, 'cloth', 0.35), (26.6, 'whoosh_soft', 0.42), (27.6, 'wing', 0.38)]

# ------------------------------------------------------------------ yardımcılar
def sway(amp, per, ph=0.0):
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph)

def K(f, k):
    """çizim fonksiyonunu k kat büyüt (biçim aynı, çözünürlük yüksek)"""
    return lambda d, s: f(d, s * k)

def col(c):
    return C[c] if isinstance(c, str) else np.asarray(c, np.float32)

def mix(a, b, k):
    return col(a) * (1 - k) + col(b) * k

def paint(A, base, t, ox=0, oy=0, seed=0, shades=(), lights=(), soft=0.45):
    """taneli boyama (B ile aynı el): shades=[(renk, a, b)] gölge s=1-t; lights=[(renk, a, b, oran)] ışık t"""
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

def bez_pt(p0, p1, p2, p3, u):
    P = [np.array(p, np.float64) for p in (p0, p1, p2, p3)]
    return tuple(((1 - u) ** 3) * P[0] + 3 * ((1 - u) ** 2) * u * P[1] + 3 * (1 - u) * u * u * P[2] + u ** 3 * P[3])

def _shift(A, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(A, M, (A.shape[1], A.shape[0]))

def group_cached(names, builder):
    """birden çok varlığı tek seferde üretir (ortak hesap), sonra önbellekten okur"""
    ok = all(os.path.exists(os.path.join(ASSET_DIR, n + '.png')) and os.path.exists(os.path.join(ASSET_DIR, n + '.json')) for n in names)
    res = None if ok else builder()
    return {n: cached(n, (lambda n=n: res[n]), meta=True) for n in names}

def gust(t, x, per=4.2, lam=1500.0):
    """soldan sağa ilerleyen yumuşak rüzgâr dalgası (0..1); B ile aynı yön"""
    return max(0.0, math.sin(2 * math.pi * (t / per - x / lam))) ** 1.6

# ------------------------------------------------------------------ figür: KANONİK (figure.build_parts) + C'nin bölmesi
# Biçim, oran ve renk figure.py'nin aynısıdır; yalnız sabah ışığına göre kenar parlaması (ten: şeftali, kumaş: lavanta).
# Oturuş gövdesi (sitbody) ikiye ayrılır: GÖVDE kuşağı bütünüyle kendisi çizer ve kuşağın altına uzanır (yumuşak kenarla);
# KUCAK kuşağın 12 birim üstüne taşar, kucaktaki kuşak bandı cübbe ile yeniden boyanır. Gövde, sırt çizgisinde kuşağın alt
# kenarındaki TP noktasından döner: eğilmede sırtta çentik, kuşakta kopma olmaz (bindirme olur).
RIM = ('peach', 'lav')
SIT_ANC = (85.0, 288.0)          # sitbody yerelinde kök (diz-kalça tabanı)
TP = (46.0, 135.0)               # gövdenin dönme merkezi: sırt çizgisi x kuşağın alt kenarı
BELT = [(40, 122), (132, 118), (132, 131.5), (40, 135.5)]
def belt_top(x): return 122.0 - 4.0 * (x - 40.0) / 92.0
def belt_bot(x): return 135.5 - 4.0 * (x - 40.0) / 92.0
SIT_PATH = path([((60, 18), (84, 10), (104, 12), (116, 24)),
                 ((116, 24), (127, 44), (132, 70), (129.5, 96)),
                 ((129.5, 96), (127, 120), (126, 140), (128, 160)),
                 ((128, 160), (150, 186), (200, 200), (232, 222)),
                 ((232, 222), (250, 236), (252, 262), (236, 272)),
                 ((236, 272), (180, 286), (90, 288), (40, 278)),
                 ((40, 278), (26, 262), (34, 220), (42, 180)),
                 ((42, 180), (46, 140), (44, 104), (44, 104)), ((44, 104), (40, 80), (44, 42), (60, 18))])   # figure.py sitbody
FIG_NAMES = ['head', 'lap', 'torso', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid']
FIG_TAG = 'c_fig2'

def _arr(im): return np.asarray(im.convert('RGBA'), np.float32) / 255.0

def _fig_build(k=KF):
    CP = FIG.build_parts(k=k, rim=RIM)
    P_ = {n: CP[n] for n in ('head', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid')}
    full = _arr(CP['sitbody'][0]); h, w = full.shape[:2]
    # kuşaksız cübbe (figure.py ile aynı tohumlar): kucaktaki kuşak bandı bununla doldurulur
    s = Sheet(w, h)
    s.shape(K(poly(SIT_PATH), k), 'robe', sh='robe2', sh2='deep', hi='lav', seed=9, tk=dict(r=30 * k), sh_rng=(0.3, 0.9))
    s.shape(K(poly(path([((111, 25), (118, 48), (121, 82), (119.5, 122)), ((119.5, 122), (116.8, 122)),
                         ((116.8, 122), (118, 84), (115, 50), (108.5, 27))])), k), 'robe2', tone=None)
    nob = FIG._rim(s.a, RIM[1], width=2.6 * k, dens=0.7, seed=27)
    bm = mask_from(K(poly([(38, 120.5), (134, 116.5), (134, 133), (38, 137)]), k), h, w)[..., None]
    lapsrc = full.copy(); lapsrc[..., :3] = full[..., :3] * (1 - bm) + nob[..., :3] * bm
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    # kucak: önde kuşağın 12 birim üstüne taşar (gövde geri salınınca açıklık olmaz), arkada taşmaz (eğilmede sırtta çıkıntı olmasın)
    over_ = 3.0 + 22.0 * smooth(56.0, 96.0, xx)
    lap_m = smooth(-0.6, 0.6, yy - (belt_bot(xx) - over_))
    ext = 3.0 + 21.0 * np.clip((xx - 40.0) / 92.0, 0, 1)
    tor_m = 1.0 - smooth(-3.0, 3.0, yy - (belt_bot(xx) + ext))
    lap = lapsrc.copy(); lap[..., 3] *= lap_m
    tor = full.copy(); tor[..., 3] *= tor_m
    P_['lap'] = (rgba_img(lap), (SIT_ANC[0] * k, SIT_ANC[1] * k))
    P_['torso'] = (rgba_img(tor), (TP[0] * k, TP[1] * k))
    return P_

_FP = None
def fig_parts():
    global _FP
    if _FP is not None: return _FP
    p = os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_meta.json')
    if os.path.exists(p) and all(os.path.exists(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}.png')) for n in FIG_NAMES):
        meta = json.load(open(p))
        _FP = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}.png')).copy(), tuple(meta[n])) for n in FIG_NAMES}
        return _FP
    P_ = _fig_build()
    for n in FIG_NAMES: P_[n][0].save(os.path.join(lib.ASSET_DIR, f'{FIG_TAG}_{n}.png'))
    json.dump({n: list(map(float, P_[n][1])) for n in FIG_NAMES}, open(p, 'w'))
    _FP = {n: P_[n] for n in FIG_NAMES}
    return _FP

# iskelet (kanonik birim; kök = diz-kalça tabanı; dünya = birim x KF)
HIP = np.array([TP[0] - SIT_ANC[0], TP[1] - SIT_ANC[1]])                    # (-39, -153)
SH_LOC = np.array([FIG.SHOULDER[0] - TP[0], FIG.SHOULDER[1] - TP[1]])      # dönme merkezinden omuza
UP_V = np.array([FIG.ELBOW[0] - 30.0, FIG.ELBOW[1] - 14.0])                # üst kol: pivot -> dirsek (0, 62)
HAND_G = 20.0                                                              # bilekten avucun görünen ortasına
FORE_V = np.array([FIG.WRIST[0] - 30.0, FIG.WRIST[1] - 10.0 + HAND_G])    # ön kol pivotu -> avuç (1, 70)
L1, L2 = float(np.linalg.norm(UP_V)), float(np.linalg.norm(FORE_V))
DELTA = math.degrees(math.atan2(-FORE_V[0], FORE_V[1]))                    # avuç yönünün ön kol eksenine farkı

def _rot(v, a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])

def shoulder(lean, breath=1.0):
    return HIP + _rot(SH_LOC * np.array([1.0, breath]), lean)

def arm_chain(p, side='n'):
    """(omuz, dirsek, avuç) kanonik birimde, kök koordinatında"""
    sh = shoulder(p.get('lean', 0), p.get('breath', 1.0))
    a1 = p.get('lean', 0) + p.get('sh_' + side, 0); a2 = a1 + p.get('el_' + side, 0)
    el = sh + _rot(UP_V, a1)
    return sh, el, el + _rot(FORE_V, a2)

def ik2(sh, target, elbow_down=True):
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
    """avuç hedefe otursun: (omuz, dirsek) göreli açıları"""
    a1, phi = ik2(shoulder(lean, br), target)
    a2 = phi - DELTA
    return a1 - lean, a2 - a1

BLINKS = [16.35, 19.45, 22.75, 24.6, 27.95]
def blinking(t):
    return any(b <= t < b + 0.13 for b in BLINKS)

BREAD_REF = {}
def kneel_figure(pose_fn, pos, depth=1.0, bread_proxy=None):
    """diz çökmüş adam (profil, sağa bakar). kök = diz-kalça tabanı. Gövde TP etrafında öne eğilir; dizler yerde kalır."""
    P_ = fig_parts(); k = KF
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    def part(n, kids=(), **kw):
        im, anc = P_[n]
        return Node(im, anchor=anc, children=list(kids), **kw)
    tanc = P_['torso'][1]
    hipk = tuple(HIP * k)
    br = lambda t: pose_fn(t).get('breath', 1.0)
    def tgroup(img_part=None, kids=()):
        if img_part is None:
            return Node(None, anchor=tanc, pos=hipk, rot=g('lean'), sy=br, children=list(kids))
        return part(img_part, kids, pos=hipk, rot=g('lean'), sy=br)
    def arm(nm, ks, ke, extra=()):
        hand = part('hand_' + nm, pos=(FIG.WRIST[0] * k, FIG.WRIST[1] * k))
        sleeve = part('farm_' + nm, pos=P_['farm_' + nm][1])
        # el yenin ARKASINDA; ekmek (tutulunca) elin önünde, yenin arkasında
        fa = Node(None, anchor=P_['farm_' + nm][1], pos=(FIG.ELBOW[0] * k, FIG.ELBOW[1] * k), rot=g(ke),
                  children=[hand] + list(extra) + [sleeve])
        return part('uarm_' + nm, [fa], pos=(FIG.SHOULDER[0] * k, FIG.SHOULDER[1] * k), rot=g(ks))
    lid = part('lid', pos=(82 * k, 62 * k), visible=blinking)
    head = part('head', [lid], pos=(86 * k, 22 * k), rot=g('head'), name='head')
    far = tgroup(None, [arm('far', 'sh_f', 'el_f')])
    lap = part('lap', pos=(0, 0))
    torso = tgroup('torso', [head])
    near = tgroup(None, [arm('near', 'sh_n', 'el_n', [bread_proxy] if bread_proxy is not None else [])])
    return Node(None, pos=pos, scale=1.0, depth=depth, children=[far, lap, torso, near], name='man')

# ------------------------------------------------------------------ renkler (yerel genişletme)
C_LOC = dict(madder=hx('#A8473A'), honey=hx('#B9743F'), brass=hx('#D9A441'), soup=hx('#D9773E'),
             date=hx('#6A3A2A'), fig=hx('#7B4A6E'), shade=hx('#18594C'))
C_LOC['coral_s'] = C['coral'] * 0.62 + C_LOC['madder'] * 0.38
C_LOC['cream_s'] = C['cream'] * 0.7 + C['sand'] * 0.3
C_LOC['madder_s'] = C_LOC['madder'] * 0.8 + C['wood2'] * 0.2
C_LOC['mustard_s'] = C['mustard'] * 0.8 + C['wood'] * 0.2
for _k, _v in C_LOC.items(): C[_k] = _v
HAZE = mix('teal', 'sky', 0.5)
HAZE2 = mix('emerald', 'sky', 0.35)
SUNLEAF = mix('emerald', 'gold', 0.45)
GSH = mix('leaf2', 'petrol', 0.45)          # gölgedeki çimen

# ------------------------------------------------------------------ dünya yerleşimi
# Sofranın çizimleri (bez, sini, yemekler) D'deki kopyayla birebir aynı kalsın diye ESKİ koordinatlarda üretilir (SINI_C, CLOTH_C);
# sahnede yalnız DXS kadar sola kaydırılır (biçim değişmez). Adam siniye yaklaştı: dizleri sininin eteğinin altına girer
# (önündeki sol ön ayak ve etek ayrıca adamın önüne çizilir), böylece kanonik kısa kolla ekmeğe uzanabilir.
MAN = (560, 1000)                 # adamın kökü (diz-kalça tabanı)
SC_X = 915                        # sininin sahnedeki merkezi (x)
SINI_C = (1022, 846)              # sini üst yüzeyi merkezi (çizim koordinatı)
DXS = SC_X - SINI_C[0]            # sofranın sahnedeki kayması
SINI_RX, SINI_RY = 206, 42
SINI_GROUND = 992                 # sini ayağının yer elipsi merkezi
CLOTH_C, CLOTH_RX, CLOTH_RY = (1028, 990), 305, 60
KILIM = dict(x0=380, x1=905, yf=950, yn=1044)       # çizim koordinatı (eski adam x=600'e göre)
DXK = MAN[0] - 600                                    # kilim adamla birlikte kayar

def sini_pt(u, v):
    """sahnede (kaydırılmış) sini üstü noktası"""
    return (SC_X + u * (SINI_RX - 18), SINI_C[1] + v * (SINI_RY - 5))

# ------------------------------------------------------------------ sini tablasındaki ışık lekeleri (eski çizim, değişmedi)
def _top_flecks():
    """sini tablasına düşen birkaç ışık lekesi (tabla elipsine kırpılı)"""
    rx, ry = SINI_RX - 30, SINI_RY - 8
    w, h = int(2 * rx + 40), int(2 * ry + 20)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    clipm = np.clip(1.0 - (((xx - w / 2) / rx) ** 2 + ((yy - h / 2) / ry) ** 2), 0, 1) ** 0.3
    dens = np.zeros((h, w), np.float32)
    for (fx, fy, r) in [(0.22, 0.42, 16), (0.3, 0.6, 9), (0.62, 0.35, 13), (0.8, 0.62, 18), (0.48, 0.72, 8)]:
        d = ((xx - fx * w) / r) ** 2 + ((yy - fy * h) / (r * 0.3)) ** 2
        dens = np.maximum(dens, np.clip(1.3 - d, 0, 1))
    dens *= clipm
    out = np.zeros((h, w, 4), np.float32)
    m = noise_raw(h, w, 2, 77) < smooth(0.0, 0.6, dens) * 0.85
    out[m, :3] = C['sand']; out[m, 3] = 0.45
    return rgba_img(out)


# ------------------------------------------------------------------ gök (S-033: çivitten göğe taneli gradyan; ufukta şeftali, sağda krem)
SKY_O = (120, -140); SKY_W, SKY_H = 1300, 1080
def _sky():
    w, h = SKY_W, SKY_H; x0, y0 = SKY_O
    yy = (np.arange(h, dtype=np.float32)[:, None] + y0) * np.ones((1, w), np.float32)
    xx = (np.arange(w, dtype=np.float32)[None, :] + x0) * np.ones((h, 1), np.float32)
    out = np.empty((h, w, 3), np.float32); out[:] = C['sky']
    d_mid = smooth(0, 1, (600 - yy) / 460) ** 1.5 * 0.55                         # ara ton (çivit-gök karışımı)
    out[noise(h, w, 21) < d_mid] = mix('indigo', 'sky', 0.45)
    d_top = smooth(0, 1, (440 - yy) / 560) ** 1.3                                # üstte çivit tanesi sıklaşır (~y 440'a kadar)
    out[noise(h, w, 20) < d_top] = C['indigo']
    d_top2 = smooth(0, 1, (60 - yy) / 260) ** 1.6 * 0.6
    out[noise(h, w, 24) < d_top2] = C['night']
    hz = smooth(0, 1, 1 - np.abs(yy - 790) / 170) ** 1.5                          # ufuk: şeftali
    out[noise(h, w, 22) < hz * 0.85] = C['peach']
    glow = smooth(0, 1, 1 - np.hypot(xx - 1480, (yy - 770) * 2.3) / 720) ** 2.0     # sağda, yalnız ufukta krem parıltı
    out[noise(h, w, 23) < glow * 0.8] = C['cream']
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

# ------------------------------------------------------------------ uzak tepeler (C'ye özgü taneli sürümler; sol yamaç gölge, sağ sırt ışık)
def _hills(w, h, top, base, shades, lights, seed, slope_k=7.0, fall=150.0, mist=0.0, tbase=0.62, tdepth=0.28):
    """top: her sütunun sırt y'si. Işık sağ üstten: sağa inen yamaçlar (eğim>0) aydınlık, sola inenler gölgede."""
    yy = np.arange(h, dtype=np.float32)[:, None]
    A = smooth(-0.7, 0.7, yy - top[None, :])
    sl = np.gradient(top)
    lit = np.zeros((h, w), np.float32)
    for sg, f, wgt in ((6, fall * 0.5, 0.55), (24, fall, 0.35), (70, fall * 2.4, 0.25)):
        s_ = cv2.GaussianBlur(np.tanh(sl * slope_k)[None, :].astype(np.float32), (0, 0), sigmaX=sg, sigmaY=0.01)[0]
        lit += wgt * s_[None, :] * np.exp(-np.clip(yy - top[None, :], 0, None) / f)
    d = np.clip((yy - top[None, :]) / 260.0, 0, 1)
    t = tbase + 0.42 * lit - tdepth * d + mist * smooth(0.25, 0.9, d)
    return rgba_img(paint(A, base, np.clip(t, 0, 1), 0, 0, seed, shades, lights))

def _ridge_top(w, y0, amps, seed):
    xs = np.arange(w, dtype=np.float32)
    rng = np.random.default_rng(seed)
    top = np.full(w, y0, np.float32)
    for amp, lam in amps:
        top += amp * np.sin(xs / lam * 2 * math.pi / 6.28 + rng.random() * 6.28)
    return top

def _far():
    w, h = 2000, 420
    top = _ridge_top(w, 70, [(30, 260), (16, 110), (6, 40)], 331)
    return _hills(w, h, top, HAZE, [(mix('teal', 'indigo', 0.35), 0.32, 0.85), (mix('petrol', 'sky', 0.3), 0.78, 1.0)],
                  [(mix('sky', 'cream', 0.3), 0.62, 1.0, 0.7), ('cream', 0.86, 1.0, 0.35)], 332, mist=0.25)

def _mid():
    w, h = 2000, 440
    top = _ridge_top(w, 80, [(34, 230), (14, 90), (5, 33)], 341)
    return _hills(w, h, top, mix('emerald', 'sky', 0.3), [(mix('teal', 'petrol', 0.4), 0.3, 0.8), ('petrol', 0.74, 1.0)],
                  [(mix('mustard', 'cream', 0.35), 0.72, 1.0, 0.5), (mix('sky', 'cream', 0.5), 0.88, 1.0, 0.3)], 342, slope_k=6.0,
                  mist=0.18, tbase=0.6, tdepth=0.3)

def _meadow():
    """güneşli çayır (gölgenin ötesi): kuzey yönünde hafif dalgalı, sarımsı yeşil; tarla şeritleri sezilir"""
    w, h = 2300, 520
    xs = np.arange(w, dtype=np.float32)
    top = 40 + 8 * np.sin(xs / 260.0) + 4 * np.sin(xs / 90.0)
    yy = np.arange(h, dtype=np.float32)[:, None]; xx = xs[None, :]
    A = smooth(-0.7, 0.7, yy - top[None, :])
    d = np.clip((yy - top[None, :]) / 320.0, 0, 1)
    band = 0.06 * np.sin(yy / 9.0 + np.sin(xx / 170.0) * 1.3) * np.clip(1 - d * 1.4, 0, 1)
    t = 0.78 - 0.32 * d + 0.18 * (xx / w - 0.4) + band + 0.1 * np.clip(1 - d * 6, 0, 1)
    return rgba_img(paint(A, mix('emerald', 'gold', 0.3), np.clip(t, 0, 1), 0, 0, 352,
                          [(mix('emerald', 'gold', 0.12), 0.15, 0.45), ('emerald', 0.4, 0.75), ('leaf2', 0.72, 1.0)],
                          [(mix('gold', 'cream', 0.4), 0.8, 1.0, 0.4), (mix(HAZE2, 'cream', 0.3), 0.92, 1.0, 0.45)]))

def _hedge(w=2100, h=100, seed=370):
    s = Sheet(w, h)
    rng = np.random.default_rng(seed)
    x = -20
    while x < w:
        r = 16 + rng.random() * 20
        s.shape(poly(scallop(x, h - r * 0.7, r * 1.3, r, bumps=7, depth=0.06, seed=seed + int(x))), mix('leaf2', 'sky', 0.15),
                sh=mix('petrol', 'sky', 0.1), hi='mustard', seed=seed + int(x) % 97, tk=dict(r=r * 0.5), hi_amt=0.3,
                bbox=(x - r * 1.5, 0, x + r * 1.5, h))
        x += r * 1.6 + rng.random() * 40 + (170 if rng.random() < 0.25 else 0)
    return s.img()

def _dtree(seed, w=90, h=124):
    """uzak, sisli küçük ağaç"""
    s = Sheet(w, h)
    s.shape(poly(limb((w / 2, h), (w / 2, h - 26), (w / 2 + 1, h - 38), (w / 2 + 2, h - 52), 7, 3, 12)), mix('petrol', 'sky', 0.3), tone=None)
    s.shape(poly(scallop(w / 2, h * 0.42, w * 0.42, h * 0.36, bumps=9, depth=0.08, seed=seed)), mix('emerald', 'sky', 0.25),
            sh=mix('petrol', 'sky', 0.25), hi='mustard', seed=seed, tk=dict(r=14), hi_amt=0.35)
    return s.img()

# ------------------------------------------------------------------ yer: ağacın gölgesi (bant bölgesi sakin, aşağı doğru petrole koyulaşır)
GR_O = (-400, 880); GR_W, GR_H = 2100, 1420
def _ground():
    x0, y0, w, h = GR_O[0], GR_O[1], GR_W, GR_H
    xs = np.arange(w, dtype=np.float32) + x0
    ys = np.arange(h, dtype=np.float32)[:, None] + y0
    edge = 936 + 7 * np.sin(xs / 61) + 5 * np.sin(xs / 23 + 1.3) + 4 * np.sin(xs / 140 + 0.4)
    pen = np.clip((ys - edge[None, :]) / 18, 0, 1)                        # yarı gölge (tane geçişi)
    A = (noise_raw(h, w, 3) < pen).astype(np.float32)
    A = np.maximum(A, (ys > edge[None, :] + 18).astype(np.float32))
    xx = xs[None, :] * np.ones((h, 1), np.float32)
    lo = cv2.resize(np.random.default_rng(31).random((h // 90 + 2, w // 90 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    calm = smooth(1030, 1060, ys) * smooth(1420, 1380, ys)                # bant bölgesi: düz ton
    t = 0.62 - 0.16 * smooth(950, 1060, ys) - 0.30 * smooth(1400, 2150, ys) + 0.07 * smooth(700, 1500, xx)
    t = t + (0.07 * (lo - 0.5)) * (1 - calm)
    t = t - 0.10 * np.exp(-((xx - 230) ** 2 / (240 ** 2) + (ys - 990) ** 2 / (80 ** 2)))   # gövde dibi koyu
    lay = paint(A, 'leaf2', np.clip(t, 0, 1), x0, y0, 30, [('petrol', 0.2, 0.62), (mix('petrol', 'deep', 0.35), 0.62, 0.98)],
                [('emerald', 0.62, 0.95, 0.35)])
    # alt bölüm: boyanmış ince ot dokusu (bant altı, aşağı doğru sıklaşır) — sabit, kontursuz yaprak çizgileri
    rng = np.random.default_rng(32)
    L = np.zeros((h, w), np.float32); D = np.zeros((h, w), np.float32)
    im_l = Image.new('L', (w, h), 0); im_d = Image.new('L', (w, h), 0)
    dl, dd = ImageDraw.Draw(im_l), ImageDraw.Draw(im_d)
    for i in range(5200):
        X = rng.uniform(x0, x0 + w); Y = rng.uniform(1440, y0 + h)
        if rng.random() > smooth(1440, 1700, Y): continue
        sz = 10 + 26 * float(smooth(1400, 2250, Y)) * (0.6 + 0.6 * rng.random())
        lean = (rng.random() - 0.45) * 0.7
        pts = [(X - x0 - 1.6, Y - y0), (X - x0 + lean * sz, Y - y0 - sz), (X - x0 + 1.6, Y - y0)]
        (dl if rng.random() < 0.38 else dd).polygon(pts, fill=255)
    L = np.asarray(im_l, np.float32) / 255.0; D = np.asarray(im_d, np.float32) / 255.0
    lay[..., :3] = lay[..., :3] * (1 - D[..., None] * 0.85) + col('petrol') * D[..., None] * 0.85
    lay[..., :3] = lay[..., :3] * (1 - L[..., None] * 0.6) + mix('leaf2', 'emerald', 0.55) * L[..., None] * 0.6
    return rgba_img(lay)

# ------------------------------------------------------------------ ağaç (B'deki elma ağacı: eğik gövde, iri yuvarlak kütleler, elmalar)
TRUNK = ((205, 1012), (214, 820), (240, 600), (305, 330), 132, 84)
BRANCHES = [  # (p0, p1, p2, p3, w0, w1)
    ((288, 372), (470, 262), (760, 222), (1180, 176), 60, 16),        # ana dal: sağa, kavisli ve incelen
    ((276, 392), (246, 240), (176, 116), (60, -60), 62, 26),          # sol yukarı
    ((520, 274), (556, 178), (600, 86), (650, -40), 28, 10),
    ((860, 214), (952, 156), (1040, 92), (1120, 0), 22, 8),
    ((1066, 190), (1186, 204), (1306, 196), (1440, 172), 16, 5),       # alçak dal (kuşun konduğu)
    ((380, 318), (404, 250), (420, 196), (446, 150), 18, 7),
]
PERCH_U = 0.42
def perch_pt():
    p = bez_pt(*BRANCHES[4][:4], PERCH_U)
    w = (BRANCHES[4][4] + (BRANCHES[4][5] - BRANCHES[4][4]) * PERCH_U ** 0.85) / 2
    return (p[0], p[1] - w + 1)

MASSES = [  # (cx, cy, rx, ry, tümsek, ton kayması) dünya — arkadan öne; alt kenarlar düzensiz
    (60, 90, 270, 170, 10, -0.05), (360, 40, 250, 160, 10, 0.02), (640, 0, 270, 160, 11, 0.06), (920, 20, 260, 150, 10, 0.04),
    (1200, -10, 270, 160, 11, 0.06), (1480, 40, 260, 160, 10, 0.0),
    (190, 300, 175, 112, 9, -0.12), (478, 232, 186, 104, 10, -0.06), (770, 186, 196, 100, 10, -0.04), (1040, 206, 176, 96, 9, -0.08),
    (1300, 236, 186, 104, 10, -0.1), (1580, 250, 200, 112, 10, -0.12),
]
CAN_O = (-420, -420); CAN_W, CAN_H = 2400, 900
APPLES = [(6, 0.30, 0.8), (7, -0.25, 0.55), (8, 0.42, 0.9), (9, -0.1, 0.62), (10, 0.3, 0.78), (11, -0.35, 0.85), (2, 0.5, 0.7), (4, -0.4, 0.72)]

def _apple(r, seed=0, leaf=True):
    """mercan elma (B ile aynı el): sapı ve yaprağıyla; çapa sap ucu (w/2, 3)"""
    w = int(r * 3.2 + 10); h = int(r * 2.9 + 12)
    s = Sheet(w, h); cx, cy = w / 2, h - r * 1.02 - 4
    body = path([((cx, cy - r * 0.72), (cx + r * 0.35, cy - r * 1.02), (cx + r * 1.02, cy - r * 0.92), (cx + r * 1.02, cy - r * 0.1)),
                 ((cx + r * 1.02, cy - r * 0.1), (cx + r * 1.02, cy + r * 0.62), (cx + r * 0.5, cy + r * 0.98), (cx, cy + r * 0.9)),
                 ((cx, cy + r * 0.9), (cx - r * 0.5, cy + r * 0.98), (cx - r * 1.02, cy + r * 0.62), (cx - r * 1.02, cy - r * 0.1)),
                 ((cx - r * 1.02, cy - r * 0.1), (cx - r * 1.02, cy - r * 0.92), (cx - r * 0.35, cy - r * 1.02), (cx, cy - r * 0.72))])
    s.shape(poly(body), 'coral', sh='plum', sh2='deep', hi='rose', seed=seed, tk=dict(r=r * 0.6),
            sh_rng=(0.3, 0.92), sh2_rng=(0.86, 1.0), hi_amt=0.75)
    s.shape(ellipse(cx + r * 0.42, cy - r * 0.38, r * 0.2, r * 0.13), 'peach', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.7, seed=seed + 1)
    s.shape(poly([(cx - 1.1, cy - r * 0.7), (cx + 1.1, cy - r * 0.7), (cx + 2.6, cy - r * 1.6), (cx + 0.6, cy - r * 1.6)]), 'wood2', tone=None)
    if leaf:
        s.shape(poly(path([((cx + 1.5, cy - r * 1.35), (cx + r * 0.55, cy - r * 1.95), (cx + r * 1.25, cy - r * 1.75), (cx + r * 1.45, cy - r * 1.45)),
                           ((cx + r * 1.45, cy - r * 1.45), (cx + r * 0.95, cy - r * 1.15), (cx + r * 0.45, cy - r * 1.2), (cx + 1.5, cy - r * 1.35))])),
                'emerald', sh='petrol', hi='mustard', seed=seed + 2, tk=dict(r=3), hi_amt=0.4)
    return s.img()

def _tree_build():
    """gövde+dallar, arka taç ve taç kütleleri (her biri kendi düşen gölgesiyle) + rüzgârda açılan 'ışıklı' eş kütleler"""
    w, h, ox, oy = CAN_W, CAN_H + 1500, CAN_O[0], CAN_O[1]
    res = {}
    shapes = [scallop(cx, cy, rx, ry, bumps=b, depth=0.06, seed=600 + i) for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES)]
    masks = [mask(pts, w, CAN_H, ox, oy) for pts in shapes]
    union = np.max(np.stack(masks), 0)
    gt = tone_auto(union, r=230, vert=0.5, amb=0.16)
    # arka taç (alt yüz; koyu): kütlelerin biraz aşağı-sola kaymış birleşimi + üst kenarı kapatan geniş alan
    back = np.max(np.stack([mask(scallop(cx - 8, cy + 18, rx * 1.02, ry, bumps=b + 2, depth=0.06, seed=670 + i), w, CAN_H, ox, oy)
                            for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES)]), 0)
    yy = np.arange(CAN_H, dtype=np.float32)[:, None] + oy; xx = np.arange(w, dtype=np.float32)[None, :] + ox
    back = np.maximum(back, smooth(-60, -140, yy) * np.ones_like(back))
    back = np.maximum(back, union)
    lay = paint(back, 'leaf2', np.clip(gt * 0.62 + 0.1, 0.12, 1), ox, oy, 680, [('petrol', 0.3, 0.78), (mix('petrol', 'deep', 0.5), 0.9, 1.0)],
                [('emerald', 0.55, 0.9, 0.5)])
    img, (cx0, cy0) = crop(lay)
    res['c_canback'] = (img, dict(o=(cx0 + ox, cy0 + oy)))
    # gövde ve dallar (tek katman; dalların uçları kütlelerin içinde kaybolur)
    H2 = CAN_H + 1500
    tr = np.zeros((H2, w, 4), np.float32)
    YY = np.arange(H2, dtype=np.float32)[:, None] + oy; XX = np.arange(w, dtype=np.float32)[None, :] + ox
    parts = [(limb(*TRUNK[:4], TRUNK[4], TRUNK[5]), 30, True)] + [(limb(*b[:4], b[4], b[5]), max(5, b[4] * 0.35), False) for b in BRANCHES]
    for i, (pts, r, is_tr) in enumerate(parts):
        A = mask(pts, w, H2, ox, oy)
        t = tone_auto(A, r=r, k=1.4, vert=0.0, amb=0.12)
        if is_tr:
            fib = 0.07 * np.sin(XX / 3.7 + np.sin(YY / 41.0) * 2.4) + 0.04 * np.sin(XX / 9.0 + YY / 70.0)
            t = np.clip(t + fib, 0, 1)
        else:
            t = np.clip(t * 0.85 + 0.05, 0, 1)
        over(tr, paint(A, 'wood', t, ox, oy, 700 + i, [('wood2', 0.28, 0.78), ('deep', 0.84, 1.0)], [('bread', 0.72, 1.0, 0.55), ('peach', 0.9, 1.0, 0.35)]))
    roots = [(70, 1018), (110, 1006), (136, 986), (150, 960), (262, 960), (280, 986), (318, 1004), (372, 1018), (300, 1022), (140, 1022)]
    Ar = mask(roots, w, H2, ox, oy)
    over(tr, paint(Ar, 'wood', np.clip(tone_auto(Ar, r=10) * 0.85, 0, 1), ox, oy, 720, [('wood2', 0.28, 0.78), ('deep', 0.82, 1.0)], [('bread', 0.8, 1.0, 0.4)]))
    # taç altındaki gövde ve dallar gölgede (taneyle koyulaşır)
    shadeA = tr[..., 3] * np.clip((560 - YY) / 260.0, 0, 1)
    m = noise(H2, w, 730, ox, oy) < shadeA * 0.7; tr[..., :3][m] = C['wood2']
    m = noise(H2, w, 731, ox, oy) < shadeA * 0.3; tr[..., :3][m] = C['deep']
    img, (cx0, cy0) = crop(tr)
    res['c_trunk'] = (img, dict(o=(cx0 + ox, cy0 + oy)))
    # taç kütleleri: her biri kendi düşen gölgesiyle ayrı katman; aynı biçimin rüzgârda açılan ışıklı eşi
    prev = np.zeros((CAN_H, w), np.float32)
    for i, ((cx, cy, rx, ry, b, bias), m_) in enumerate(zip(MASSES, masks)):
        lt = tone_auto(m_, r=max(10, rx * 0.42), vert=0.34, amb=0.12)
        t = np.clip(0.56 * gt + 0.44 * lt + bias, 0.16, 0.93)
        lay = paint(m_, 'emerald', t, ox, oy, 740 + i * 3, [('leaf2', 0.22, 0.58), ('petrol', 0.55, 0.92), (mix('petrol', 'deep', 0.4), 0.95, 1.0)],
                    [(SUNLEAF, 0.66, 1.0, 0.62), ('gold', 0.9, 1.0, 0.16)])
        cs = np.clip(cv2.GaussianBlur(_shift(m_, -16, 24), (0, 0), 7) - m_, 0, 1) * prev
        dens = smooth(0.04, 0.55, cs) * 0.85
        g = (noise(CAN_H, w, 760 + i, ox, oy) < dens).astype(np.float32)
        shl = np.zeros((CAN_H, w, 4), np.float32); shl[..., :3] = C['petrol']; shl[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.45) * 0.95
        over(shl, lay)
        prev = np.maximum(prev, m_)
        img, (cx0, cy0) = crop(shl, pad=24)
        res[f'c_mass{i}'] = (img, dict(o=(cx0 + ox, cy0 + oy), c=(cx, cy)))
        # ışıklı eş: yaprakların açık yüzü (rüzgâr geçerken); aynı kırpım
        t2 = np.clip(t + 0.38, 0, 1)
        lit = paint(m_, mix('emerald', 'gold', 0.32), t2, ox, oy, 790 + i * 3, [('emerald', 0.3, 0.75), ('leaf2', 0.7, 1.0)],
                    [(SUNLEAF, 0.35, 1.0, 0.8), (mix('gold', 'cream', 0.35), 0.75, 1.0, 0.45)])
        lit[..., 3] = m_
        y0_, x0_ = cy0, cx0
        li = lit[y0_:y0_ + img.height, x0_:x0_ + img.width]
        res[f'c_masslit{i}'] = (rgba_img(li), dict(o=(cx0 + ox, cy0 + oy)))
    return res

# ------------------------------------------------------------------ ön plan: ot öbekleri, çiçekler, taşlar, geniş yapraklar
def _blades(w, h, n=7, seed=0, base='emerald', sh='petrol', tip=None, spread=0.8, lean=0.0, wmul=1.0):
    """dipten çıkan kıvrık, incelen ot yaprakları; uçları açık tonla (tip). çapa (w/2, h)"""
    rng = np.random.default_rng(seed)
    s = Sheet(w, h)
    for i in range(n):
        bx = w / 2 + (rng.random() - 0.5) * w * 0.3
        bh = h * (0.5 + 0.5 * rng.random())
        dx = ((rng.random() - 0.5) * spread + lean) * w * 0.55
        bw = w * (0.035 + 0.03 * rng.random()) * wmul
        tipp = (bx + dx, h - bh)
        pts = path([((bx - bw, h), (bx - bw * 0.7, h - bh * 0.45), (tipp[0] - dx * 0.35, tipp[1] + bh * 0.22), tipp),
                    (tipp, (tipp[0] - dx * 0.25, tipp[1] + bh * 0.3), (bx + bw * 0.7, h - bh * 0.42), (bx + bw, h))])
        A = s.shape(poly(pts), base if i % 3 else mix(base, 'teal', 0.4),
                    tone=lambda A_, x0, y0: tone_lin(A_.shape[0], A_.shape[1], (0, 0), (0, A_.shape[0])) * 0.85,
                    sh=sh, sh_rng=(0.3, 0.95), seed=seed + i)
        if tip is not None:
            yy_ = np.arange(h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
            dens = smooth(h - bh * 0.62, h - bh, yy_) * A
            m = noise(h, w, seed + 40 + i) < dens * 0.8
            s.a[m, :3] = col(tip)
    return s.img()

def _broadleaf(L, W, seed, base='leaf2', sh='petrol', hi='emerald'):
    """geniş yaprak (sinirli); kök sol-alt (8, h/2), uç sağda"""
    w, h = int(L + 16), int(W + 16); cy = h / 2
    s = Sheet(w, h)
    pts = path([((8, cy), (L * 0.25, cy - W * 0.62), (L * 0.78, cy - W * 0.48), (L + 8, cy - W * 0.04)),
                ((L + 8, cy - W * 0.04), (L * 0.78, cy + W * 0.46), (L * 0.25, cy + W * 0.6), (8, cy))])
    A = s.shape(poly(pts), base, sh=sh, sh2=mix('petrol', 'deep', 0.4), hi=hi, seed=seed, tk=dict(r=W * 0.35), sh_rng=(0.3, 0.9),
                sh2_rng=(0.85, 1.0), hi_amt=0.45)
    s.shape(poly([(10, cy - 0.9), (L + 2, cy - 1.6), (L + 2, cy - 0.4), (10, cy + 1.3)]), sh, tone=None, clip=A)
    for j in range(5):
        u = 0.18 + j * 0.15
        x = 8 + L * u
        for sg in (-1, 1):
            s.shape(poly([(x, cy - 0.5), (x + L * 0.1, cy + sg * W * 0.32), (x + L * 0.1 + 1.5, cy + sg * W * 0.32), (x + 1.8, cy + 0.5)]),
                    sh, tone=None, clip=A)
    return s.img()

def _leafmass(seed, n=7, L=260, W=96, base='leaf2'):
    """köşe için geniş yaprak öbeği (yere yakın, kameraya en yakın düzlem); çapa alt orta"""
    rng = np.random.default_rng(seed)
    w, h = int(L * 2.2), int(L * 1.3)
    res = np.zeros((h, w, 4), np.float32)
    for i in range(n):
        ang = -160 + i * (140 / max(1, n - 1)) + (rng.random() - 0.5) * 16
        Li = L * (0.7 + 0.35 * rng.random()); Wi = W * (0.8 + 0.3 * rng.random())
        lf = _broadleaf(Li, Wi, seed * 10 + i, base=base if i % 2 else mix(base, 'emerald', 0.35))
        lf = lf.rotate(-ang, resample=Image.BICUBIC, expand=True)
        a = np.asarray(lf, np.float32) / 255.0
        # kökü alt ortaya getir (kök, döndürülmüş görüntüde merkez - (L/2)(cos, sin))
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        rx_, ry_ = lf.width / 2 - ca * (Li / 2 + 8), lf.height / 2 - sa * (Li / 2 + 8)
        over(res, a, int(w / 2 - rx_), int(h - 6 - ry_))
    return rgba_img(res)

def _stone(rx, ry, seed):
    """sıcak gri-lila taş (D'deki taşlarla aynı el): sağ üstü açık, altı koyu"""
    w, h = int(rx * 2 + 12), int(ry * 2 + 12)
    s = Sheet(w, h)
    pts = blob(w / 2, h / 2 + 2, rx, n=5, jit=0.1, seed=seed, sx=1.0, sy=ry / rx)
    s.shape(poly([(x, min(y, h / 2 + ry * 0.55)) for x, y in pts]), mix('lav', 'sand', 0.3), sh=mix('indigo', 'lav', 0.35),
            sh2=mix('indigo', 'deep', 0.4), hi=mix('cream', 'sand', 0.3), seed=seed, tk=dict(r=rx * 0.45), sh_rng=(0.32, 0.9),
            sh2_rng=(0.85, 1), hi_amt=0.6)
    return s.img()

def _clump(w, h, n, seed, base='emerald', sh='petrol', tip=None, dark=0.0, spread=0.5):
    """gür ot öbeği: arkada koyu, önde açık yapraklar; kıvrık, incelen; uçlar ışıklı. çapa (w/2, h)"""
    rng = np.random.default_rng(seed)
    s = Sheet(w, h)
    yy_ = np.arange(h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    bl = []
    for i in range(n):
        bx = w / 2 + (rng.random() - 0.5) * w * 0.42
        bh = h * (0.35 + 0.65 * rng.random() ** 0.8)
        dx = (rng.random() - 0.45) * w * spread * (bh / h)
        bw = w * (0.018 + 0.022 * rng.random()) * (0.6 + 0.6 * bh / h)
        bl.append((rng.random(), bx, bh, dx, bw))
    bl.sort()
    for i, (depth_, bx, bh, dx, bw) in enumerate(bl):
        tipp = (bx + dx, h - bh)
        cv = (rng.random() - 0.5) * bh * 0.25
        pts = path([((bx - bw, h), (bx - bw * 0.7 + cv * 0.2, h - bh * 0.45), (tipp[0] - dx * 0.35 + cv, tipp[1] + bh * 0.22), tipp),
                    (tipp, (tipp[0] - dx * 0.25 + cv, tipp[1] + bh * 0.3), (bx + bw * 0.7 + cv * 0.2, h - bh * 0.42), (bx + bw, h))])
        k = depth_ * (1 - dark)                    # arkadakiler koyu
        bcol = mix(mix(sh, base, 0.35), base, k)
        A = s.shape(poly(pts), bcol, tone=lambda A_, x0, y0: np.clip(tone_lin(A_.shape[0], A_.shape[1], (0, 0), (0, A_.shape[0])) * 1.1, 0, 1),
                    sh=sh, sh_rng=(0.45, 1.0), seed=seed + i)
        if tip is not None:
            dens = smooth(h - bh * 0.55, h - bh * 0.95, yy_) * A * (0.35 + 0.65 * k)
            m = noise(h, w, seed + 40 + i % 3) < dens * 0.85
            s.a[m, :3] = col(tip)
    return s.img()

def _daisy(r, seed, petal='cream', psh='sand', center='mustard', csh='wood', n=9, ratio=0.36):
    w = int(r * 2.6 + 6); s = Sheet(w, w); c = w / 2
    for i in range(n):
        a = 2 * math.pi * i / n + seed
        L = r; Wd = r * ratio
        ca, sa = math.cos(a), math.sin(a)
        el = [(c + ca * (L * 0.55 + L * 0.5 * math.cos(q)) - sa * (Wd * 0.5 * math.sin(q)),
               c + sa * (L * 0.55 + L * 0.5 * math.cos(q)) + ca * (Wd * 0.5 * math.sin(q))) for q in np.linspace(0, 2 * math.pi, 24)]
        s.shape(poly(el), petal, sh=psh, seed=seed * 3 + i, tk=dict(r=r * 0.3), sh_rng=(0.4, 1.0), hi='ivory', hi_amt=0.4)
    s.shape(ellipse(c, c, r * 0.32, r * 0.32), center, sh=csh, seed=seed + 9, tk=dict(r=r * 0.2), sh_rng=(0.2, 0.8))
    return np.asarray(s.img(), np.float32) / 255.0

def _flower_clump(seed, kind=0, w=150, h=170):
    """çiçek öbeği: dipte yapraklar, farklı boyda 3-5 çiçek (papatya, düğün çiçeği, gelincik, çan); çapa (w/2, h)"""
    rng = np.random.default_rng(seed)
    base = np.asarray(_clump(w, h, 9, seed, base=mix('leaf2', 'emerald', 0.5), sh='petrol', tip=None, spread=0.7), np.float32) / 255.0
    base[..., 3] *= smooth(h * 0.35, h * 0.6, np.arange(h, dtype=np.float32))[:, None]     # yapraklar alçak
    res = base.copy()
    nf = 3 + int(rng.integers(0, 3))
    for j in range(nf):
        fx = w / 2 + (rng.random() - 0.5) * w * 0.6; fy = h * (0.12 + 0.4 * rng.random())
        # sap
        st = path([((w / 2 + (fx - w / 2) * 0.3, h), (w / 2 + (fx - w / 2) * 0.5, h * 0.75), (fx, fy + (h - fy) * 0.3), (fx, fy))])
        sp = [(x - 1.4, y) for x, y in st] + [(x + 1.4, y) for x, y in st[::-1]]
        over(res, paint(mask_from(poly(sp), h, w), mix('emerald', 'leaf2', 0.4), np.full((h, w), 0.6, np.float32), 0, 0, seed + j, [('petrol', 0.5, 1.0)]))
        if kind == 0:
            f = _daisy(9 + 4 * rng.random(), seed + 20 + j)
        elif kind == 1:
            f = _daisy(7 + 3 * rng.random(), seed + 30 + j, petal='mustard', psh='wood', center='wood', csh='wood2', n=5, ratio=0.85)
        elif kind == 2:
            f = _daisy(11 + 4 * rng.random(), seed + 40 + j, petal='coral', psh='madder', center='deep', csh='plum', n=4, ratio=1.05)
        else:
            f = _daisy(7 + 3 * rng.random(), seed + 50 + j, petal='lav', psh='indigo', center='cream', csh='sand', n=5, ratio=0.8)
        over(res, f, int(fx - f.shape[1] / 2), int(fy - f.shape[0] / 2))
    return rgba_img(res)

def _leaf_on_ground(base, sh, hi, seed, L=40, W=17, ang=-12):
    s = Sheet(int(L + 14), int(L * 0.7 + 10))
    s.shape(poly(leaf_poly(s.w / 2, s.h / 2, L, W, ang)), base, sh=sh, hi=hi, seed=seed, tk=dict(r=5), hi_amt=0.5)
    return s.img()

# ------------------------------------------------------------------ sofra (D'deki kopyayla birebir; DEĞİŞTİRME)
def leaf_poly(cx, cy, L, wdt, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(14):
        u = i / 13; x = (u - 0.5) * L; y = math.sin(u * math.pi) * wdt * 0.5
        pts.append((x, y))
    for i in range(14):
        u = 1 - i / 13; x = (u - 0.5) * L; y = -math.sin(u * math.pi) * wdt * 0.5
        pts.append((x, y))
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]

# ------------------------------------------------------------------ kilim, sofra bezi, sini
def _kilim():
    k = KILIM; X0, Y0 = k['x0'] - 70, k['yf'] - 12
    w, h = (k['x1'] + 70) - X0, (k['yn'] + 16) - Y0
    s = Sheet(w, h)
    xc, Wd = (k['x0'] + k['x1']) / 2, k['x1'] - k['x0']
    def M(u, v):
        y = k['yf'] + v * (k['yn'] - k['yf']); sc = 1 + (y - 1000) * 0.0012
        return (xc + (u - 0.5) * Wd * sc - X0, y - Y0)
    def Q(u0, v0, u1, v1): return [M(u0, v0), M(u1, v0), M(u1, v1), M(u0, v1)]
    def tone(A, xa, ya):
        hh, ww = A.shape
        xx = np.arange(ww, dtype=np.float32)[None, :] + xa + X0
        yy = np.arange(hh, dtype=np.float32)[:, None] + ya + Y0
        t = 0.47 + 0.3 * (xx - xc) / Wd - 0.06 * (yy - 1000) / 50
        return np.clip(t, 0, 1) * np.ones_like(A)
    kw = dict(tone=tone, sh_rng=(0.3, 0.95), sh2_rng=(0.75, 1.0))
    # saçaklar (kısa uçlarda)
    for i in range(17):
        v = 0.04 + i * 0.92 / 16
        for side in (0, 1):
            ux = -0.0 if side == 0 else 1.0
            px, py = M(ux, v); d = -1 if side == 0 else 1
            s.shape(poly([(px, py - 1.4), (px + d * 20, py + 1.2 + (i % 2)), (px + d * 19, py + 3.2 + (i % 2)), (px, py + 1.4)]),
                    'cream', tone=None, sh='sand', sh_rng=(0, 1), gamma=2.2, seed=80 + side)
    s.shape(poly(Q(0, 0, 1, 1)), 'madder_s', sh='wood2', sh2='deep', seed=81, **kw)
    # kenar şeritleri
    for (a, b, col, sh) in ((0.035, 0.065, 'cream_s', 'sand'), (0.09, 0.2, 'indigo', 'deep'), (0.225, 0.25, 'cream_s', 'sand')):
        for (u0, v0, u1, v1) in ((a * 0.55, a, 1 - a * 0.55, b), (a * 0.55, 1 - b, 1 - a * 0.55, 1 - a),
                                 (a * 0.55, a, b * 0.55, 1 - a), (1 - b * 0.55, a, 1 - a * 0.55, 1 - a)):
            s.shape(poly(Q(u0, v0, u1, v1)), col, sh=sh, seed=82, **kw)
    # şeritte küçük hardal baklavalar
    for i in range(22):
        u = 0.07 + i * 0.86 / 21
        for v in (0.145, 0.855):
            cx_, cy_ = M(u, v)
            s.shape(poly([(cx_ - 6, cy_), (cx_, cy_ - 3), (cx_ + 6, cy_), (cx_, cy_ + 3)]), 'mustard', tone=None, sh='wood', sh_rng=(0.3, 1), seed=83)
    # orta alanda üç kademeli göl (baklava) motifi
    for j, u in enumerate((0.3, 0.5, 0.7)):
        for (rr, col, sh) in ((0.16, 'mustard_s', 'wood'), (0.115, 'indigo', 'deep'), (0.07, 'cream_s', 'sand'), (0.03, 'madder', 'wood2')):
            pts = []
            for q in range(4):
                for st in range(3):  # kademeli kenar
                    f = st / 3
                    if q == 0: a_, b_ = (0, -1), (1, 0)
                    elif q == 1: a_, b_ = (1, 0), (0, 1)
                    elif q == 2: a_, b_ = (0, 1), (-1, 0)
                    else: a_, b_ = (-1, 0), (0, -1)
                    x_ = a_[0] + (b_[0] - a_[0]) * f; y_ = a_[1] + (b_[1] - a_[1]) * f
                    x2 = a_[0] + (b_[0] - a_[0]) * (f + 1 / 3); y2 = a_[1] + (b_[1] - a_[1]) * (f + 1 / 3)
                    pts.append(M(u + x_ * rr * 0.62, 0.5 + y_ * rr * 2.2)); pts.append(M(u + x2 * rr * 0.62, 0.5 + y_ * rr * 2.2))
            s.shape(poly(pts), col, sh=sh, seed=84 + j, **kw)
    # gölgede: genel koyulaştırma (sol) — taneli
    return s.img(), (X0, Y0)

def _cloth():
    cx, cy = CLOTH_C; rx, ry = CLOTH_RX, CLOTH_RY
    X0, Y0 = cx - rx - 12, cy - ry - 10
    w, h = 2 * rx + 24, 2 * ry + 26
    s = Sheet(w, h)
    def E(sc, dy=0, wav=0.008, n=140):
        return [(cx - X0 + rx * sc * (1 + wav * math.sin(11 * a + 0.7)) * math.cos(a),
                 cy - Y0 + dy + ry * sc * (1 + wav * math.sin(11 * a + 0.7)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    def tone(A, xa, ya):
        hh, ww = A.shape
        xx = np.arange(ww, dtype=np.float32)[None, :] + xa + X0
        yy = np.arange(hh, dtype=np.float32)[:, None] + ya + Y0
        t = 0.76 + 0.26 * (xx - cx) / rx - 0.08 * (yy - cy) / ry
        return np.clip(t, 0, 1) * np.ones_like(A)
    kw = dict(tone=tone, sh_rng=(0.3, 0.95), sh2_rng=(0.78, 1.0))
    s.shape(poly(E(1.0, 4)), 'wood2', tone=None, sh='deep', sh_rng=(0, 1), gamma=2, seed=90)     # kalınlık / kenar gölgesi
    s.shape(poly(E(1.0)), 'cream_s', sh='sand', sh2='peach', seed=91, **kw)
    s.shape(poly(E(0.86, 0, 0.004)), 'coral_s', sh='madder', sh2='wood2', seed=92, **kw)
    s.shape(poly(E(0.83, 0, 0.003)), 'mustard_s', sh='wood', seed=93, **kw)
    s.shape(poly(E(0.80, 0, 0.002)), 'coral_s', sh='madder', sh2='wood2', seed=94, **kw)
    # krem şeritte testere dişi (sade, geometrik)
    n = 44
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 0.5) / n; am = (a0 + a1) / 2
        p = lambda a, sc: (cx - X0 + rx * sc * math.cos(a), cy - Y0 + ry * sc * math.sin(a))
        s.shape(poly([p(a0, 0.875), p(a1, 0.875), p(am, 0.955)]), 'coral_s', sh='madder', seed=95, **kw)
    return s.img(), (X0, Y0)

def _sini():
    """alçak, yuvarlak ahşap sofra (sini): kalın tabla, etek (kuşak) ve dört kısa torna ayak"""
    cx, cyt = SINI_C; rx, ry = SINI_RX, SINI_RY
    gy, lr, lry = SINI_GROUND, 146, 31          # ayakların yer elipsi
    X0, Y0 = cx - rx - 10, cyt - ry - 10
    w, h = 2 * rx + 20, gy + lry + 24 - Y0
    s = Sheet(w, h)
    def ell(c, a, b, n=96, lo=0, hi=2 * math.pi):
        return [(c[0] - X0 + a * math.cos(t), c[1] - Y0 + b * math.sin(t)) for t in np.linspace(lo, hi, n)]
    def xtone(c0, sp, lo=0.0, hi=1.0):
        def f(A, xa, ya):
            hh, ww = A.shape
            xx = np.arange(ww, dtype=np.float32)[None, :] + xa + X0
            return np.clip(lo + (hi - lo) * (0.5 + (xx - c0) / sp), 0, 1) * np.ones_like(A)
        return f
    apron_y = cyt + 20; apron_h = 19; arx, ary = rx - 26, ry - 5
    def leg(th, back):
        lx = cx + lr * math.cos(th); fy = gy + lry * math.sin(th)
        top = apron_y + apron_h + ary * math.sin(th) - 6
        L = fy - top
        prof = [(0.0, 16), (0.18, 16), (0.23, 12.5), (0.38, 19), (0.54, 19.5), (0.7, 13.5), (0.84, 11), (0.94, 12.5), (1.0, 10.5)]
        left = [(lx - wd, top + u * L) for u, wd in prof]; right = [(lx + wd, top + u * L) for u, wd in prof][::-1]
        pts = [(x - X0, y - Y0) for x, y in left + right]
        if back:
            s.shape(poly(pts), 'wood', tone=xtone(lx, 30, 0.1, 0.55), sh='wood2', sh2='deep', sh_rng=(0.2, 0.8), sh2_rng=(0.6, 1), seed=200)
        else:
            s.shape(poly(pts), 'honey', tone=xtone(lx, 30, 0.05, 1.0), sh='wood', sh2='wood2', hi='sand', sh_rng=(0.3, 0.9),
                    sh2_rng=(0.78, 1), hi_rng=(0.85, 1), hi_amt=0.6, seed=201)
            for u in (0.2, 0.9):  # torna halkaları
                yy_ = top + u * L
                s.shape(poly([(lx - 16 - X0, yy_ - 1.8 - Y0), (lx + 16 - X0, yy_ - 1.8 - Y0), (lx + 16 - X0, yy_ + 1.8 - Y0), (lx - 16 - X0, yy_ + 1.8 - Y0)]),
                        'wood2', tone=None, sh='deep', sh_rng=(0.4, 1), seed=202)
    for th in (math.radians(245), math.radians(335)): leg(th, True)
    # etek (kuşak) — tablanın altında dar halka
    apron = ell((cx, apron_y + apron_h), arx, ary, 70, 0, math.pi) + list(reversed(ell((cx, apron_y), arx, ary, 70, 0, math.pi)))
    s.shape(poly(apron), 'wood', tone=xtone(cx, 2 * arx, 0.1, 0.95), sh='wood2', sh2='deep', hi='honey', sh_rng=(0.3, 0.9),
            sh2_rng=(0.75, 1), hi_rng=(0.8, 1), hi_amt=0.5, seed=203)
    for th in (math.radians(155), math.radians(65)): leg(th, False)
    # tabla kalınlığı (yan bant) ve alt kenar gölgesi
    band = ell((cx, cyt + 20), rx, ry, 80, 0, math.pi) + list(reversed(ell((cx, cyt), rx, ry, 80, 0, math.pi)))
    s.shape(poly(band), 'wood', tone=xtone(cx, 2 * rx, 0.08, 1.0), sh='wood2', sh2='deep', hi='honey', sh_rng=(0.3, 0.92),
            sh2_rng=(0.8, 1), hi_rng=(0.8, 1), hi_amt=0.55, seed=204)
    lip = ell((cx, cyt + 20), rx, ry, 80, 0.15, math.pi - 0.15) + list(reversed(ell((cx, cyt + 17), rx, ry, 80, 0.15, math.pi - 0.15)))
    s.shape(poly(lip), 'wood2', tone=None, sh='deep', sh_rng=(0, 1), gamma=1.8, seed=205)
    # üst yüzey: kenar (pervaz) + çukur tabla
    def top_tone(A, xa, ya):
        hh, ww = A.shape
        xx = np.arange(ww, dtype=np.float32)[None, :] + xa + X0
        yy = np.arange(hh, dtype=np.float32)[:, None] + ya + Y0
        return np.clip(0.68 + 0.3 * (xx - cx) / rx - 0.15 * (yy - cyt) / ry, 0, 1) * np.ones_like(A)
    s.shape(poly(ell((cx, cyt), rx, ry)), 'honey', tone=top_tone, sh='wood', hi='sand', sh_rng=(0.4, 1.0), hi_rng=(0.85, 1), hi_amt=0.6, seed=206)
    s.shape(poly(ell((cx, cyt + 2), rx - 15, ry - 4.5)), 'wood', tone=top_tone, sh='wood2', sh_rng=(0.3, 1.0), seed=207)
    s.shape(poly(ell((cx, cyt + 4.5), rx - 16, ry - 5)), 'honey', tone=lambda A, xa, ya: top_tone(A, xa, ya) * 0.92, sh='wood', hi='sand',
            sh_rng=(0.35, 1.0), hi_rng=(0.88, 1), hi_amt=0.35, seed=208)
    for k_, sc in enumerate((0.72, 0.5, 0.3)):
        ring_o = ell((cx + 6, cyt + 5), (rx - 16) * sc, (ry - 5) * sc)
        ring_i = ell((cx + 6, cyt + 5), (rx - 16) * sc - 2.2, (ry - 5) * sc - 0.6)
        A1 = mask_from(poly(ring_o), h, w) - mask_from(poly(ring_i), h, w)
        m = (noise_raw(h, w, k_) < 0.55).astype(np.float32)
        lay = np.zeros((h, w, 4), np.float32); lay[..., :3] = C['wood']; lay[..., 3] = np.clip(A1, 0, 1) * m * 0.5
        over(s.a, lay, 0, 0)
    return s.img(), (X0, Y0)

# ------------------------------------------------------------------ yiyecekler (taban ortası çapa)
def _bread():
    w, h = 150, 74; s = Sheet(w, h); cx, by = 75, 62
    body = path([((14, by), (8, by - 18), (24, by - 40), (60, by - 44)), ((60, by - 44), (100, by - 48), (138, by - 34), (138, by - 12)),
                 ((138, by - 12), (138, by - 2), (128, by + 4), (110, by + 5)), ((110, by + 5), (80, by + 8), (40, by + 8), (14, by))])
    s.shape(poly(body), 'bread', sh='wood', sh2='wood2', hi='sand', sh_rng=(0.3, 0.9), sh2_rng=(0.75, 1), hi_rng=(0.8, 1), hi_amt=0.7,
            seed=111, tk=dict(r=18, vert=0.35))
    for i, x in enumerate((44, 72, 100)):   # çentikler
        s.shape(poly(path([((x - 10, by - 30 - i), (x - 2, by - 42 - i * 0.5), (x + 8, by - 44), (x + 14, by - 40)),
                           ((x + 14, by - 40), (x + 6, by - 36), (x - 2, by - 32), (x - 10, by - 30 - i))])),
                'sand', tone=None, sh='bread', sh_rng=(0.0, 1.0), gamma=1.8, seed=112)
    return s.img(), (cx, by + 4)

def _bowl():
    w, h = 130, 118; s = Sheet(w, h); cx, rim = 62, 70
    s.shape(ellipse(cx + 4, rim + 34, 40, 7), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=120)
    # nar (arkada) ve nar (önde), üzüm salkımı sağa sarkar
    def pomegranate(x, y, r, seed):
        s.shape(ellipse(x, y, r, r * 0.95), 'coral', sh='madder', sh2='plum', hi='cream', sh_rng=(0.3, 0.9), sh2_rng=(0.7, 1), hi_rng=(0.85, 1),
                hi_amt=0.75, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - 6, y - r + 3), (x - 7, y - r - 6), (x - 3, y - r - 3), (x, y - r - 8), (x + 3, y - r - 3), (x + 7, y - r - 6), (x + 6, y - r + 3)]),
                'madder', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=seed + 1)
    pomegranate(cx - 14, rim - 12, 20, 121)
    pomegranate(cx + 12, rim - 6, 22, 123)
    s.shape(ellipse(cx, rim, 44, 11), 'petrol', tone=None, sh='deep', sh_rng=(0, 1), gamma=1.5, seed=124)       # iç gölge
    pomegranate(cx - 2, rim - 2, 16, 125)
    for i, (gx, gy) in enumerate([(cx + 36, rim - 2), (cx + 44, rim + 2), (cx + 30, rim + 6), (cx + 40, rim + 10), (cx + 48, rim + 10),
                                  (cx + 34, rim + 15), (cx + 44, rim + 18), (cx + 38, rim + 24), (cx + 46, rim + 27), (cx + 42, rim + 33)]):
        s.shape(ellipse(gx, gy, 6.2, 6.6), 'lav', sh='plum', sh2='indigo', hi='ivory', sh_rng=(0.2, 0.85), hi_rng=(0.9, 1), hi_amt=0.9,
                seed=126 + i % 3, tk=dict(r=4))
    s.shape(poly([(cx + 38, rim - 8), (cx + 46, rim - 14), (cx + 48, rim - 12), (cx + 41, rim - 5)]), 'leaf2', tone=None)
    # kâse gövdesi (önde): firuze sır, krem ağız çizgisi
    body = [(cx - 44 + 88 * u, rim) for u in np.linspace(0, 1, 30)]
    body = [(cx + 44 * math.cos(a), rim + 30 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    body = [(cx + 44, rim)] + body + [(cx - 44, rim)]
    s.shape(poly(body), 'teal', sh='petrol', sh2='deep', hi='sky', sh_rng=(0.3, 0.9), hi_rng=(0.85, 1), hi_amt=0.6, seed=127, tk=dict(r=14))
    s.shape(poly([(cx - 16, rim + 28), (cx + 16, rim + 28), (cx + 14, rim + 34), (cx - 14, rim + 34)]), 'petrol', tone=None, sh='deep', seed=128)
    arc_o = [(cx + 44 * math.cos(a), rim + 11 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    arc_i = [(cx + 41 * math.cos(a), rim + 1 + 9 * math.sin(a)) for a in np.linspace(math.pi, 0, 40)]
    s.shape(poly(arc_o + arc_i), 'cream', tone=None, sh='sand', sh_rng=(0, 1), gamma=2, seed=129)
    # salkım kâsenin önüne sarkar
    for i, (gx, gy) in enumerate([(cx + 40, rim + 14), (cx + 47, rim + 20), (cx + 42, rim + 26), (cx + 48, rim + 31), (cx + 44, rim + 37)]):
        s.shape(ellipse(gx, gy, 6.2, 6.6), 'lav', sh='plum', sh2='indigo', hi='ivory', sh_rng=(0.2, 0.85), hi_rng=(0.9, 1), hi_amt=0.9,
                seed=130 + i % 3, tk=dict(r=4))
    return s.img(), (cx, rim + 34)

def _ibrik():
    w, h = 150, 170; s = Sheet(w, h); cx, by = 64, 160
    s.shape(ellipse(cx + 6, by, 34, 6), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=140)
    # kulp (arkada, solda)
    s.shape(poly(path([((cx - 20, by - 112), (cx - 56, by - 118), (cx - 60, by - 70), (cx - 30, by - 52)),
                       ((cx - 30, by - 52), (cx - 34, by - 60), (cx - 50, by - 76), (cx - 46, by - 100)),
                       ((cx - 46, by - 100), (cx - 42, by - 110), (cx - 30, by - 106), (cx - 20, by - 104))])),
            'brass', tone=None, sh='wood', sh_rng=(0.0, 1.0), gamma=1.4, seed=141)
    # emzik (lüle): gövdenin altından sağ yukarı kıvrılır
    s.shape(poly(path([((cx + 22, by - 40), (cx + 50, by - 54), (cx + 64, by - 96), (cx + 82, by - 118)),
                       ((cx + 82, by - 118), (cx + 86, by - 116), (cx + 88, by - 112), (cx + 86, by - 110)),
                       ((cx + 86, by - 110), (cx + 72, by - 90), (cx + 60, by - 52), (cx + 26, by - 28))])),
            'brass', tk=dict(r=5), sh='wood', hi='cream', sh_rng=(0.4, 1.0), hi_rng=(0.8, 1), hi_amt=0.6, seed=142)
    # gövde: armut biçimi
    body = path([((cx - 6, by - 2), (cx - 34, by - 4), (cx - 40, by - 34), (cx - 34, by - 56)),
                 ((cx - 34, by - 56), (cx - 26, by - 76), (cx - 12, by - 86), (cx - 11, by - 108)),
                 ((cx - 11, by - 108), (cx - 4, by - 110), (cx + 4, by - 110), (cx + 11, by - 108)),
                 ((cx + 11, by - 108), (cx + 12, by - 86), (cx + 26, by - 76), (cx + 34, by - 56)),
                 ((cx + 34, by - 56), (cx + 40, by - 34), (cx + 34, by - 4), (cx + 6, by - 2))])
    s.shape(poly(body), 'brass', sh='wood', sh2='wood2', hi='cream', sh_rng=(0.35, 0.95), sh2_rng=(0.8, 1), hi_rng=(0.8, 1), hi_amt=0.8,
            seed=143, tk=dict(r=16))
    # boyun bileziği, kaide, kapak ve topuz
    s.shape(poly([(cx - 13, by - 104), (cx + 13, by - 104), (cx + 14, by - 98), (cx - 14, by - 98)]), 'wood', tone=None, sh='wood2', seed=144)
    s.shape(poly([(cx - 22, by - 6), (cx + 22, by - 6), (cx + 26, by), (cx - 26, by)]), 'wood', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=145)
    s.shape(poly(path([((cx - 16, by - 108), (cx - 14, by - 126), (cx + 14, by - 126), (cx + 16, by - 108))])), 'brass', sh='wood', hi='cream',
            hi_amt=0.6, seed=146, tk=dict(r=8))
    s.shape(ellipse(cx, by - 130, 5, 6), 'brass', sh='wood', hi='cream', hi_amt=0.8, seed=147, tk=dict(r=3))
    # gövdede sade bir bant (yazı yok)
    s.shape(poly(path([((cx - 39, by - 40), (cx - 20, by - 44), (cx + 20, by - 44), (cx + 39, by - 40)),
                       ((cx + 39, by - 36), (cx + 20, by - 40), (cx - 20, by - 40), (cx - 39, by - 36))])), 'wood', tone=None, sh='wood2',
            sh_rng=(0, 1), gamma=1.6, seed=148)
    return s.img(), (cx, by)

def _plate():
    w, h = 130, 70; s = Sheet(w, h); cx, by = 62, 54
    s.shape(ellipse(cx + 4, by + 2, 50, 9), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=150)
    s.shape(ellipse(cx, by - 4, 50, 12), 'cream', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.9 + 0.1,
            sh='sand', sh2='peach', sh_rng=(0.4, 1), sh2_rng=(0.85, 1), seed=151)
    s.shape(ellipse(cx, by - 5, 44, 9.5), 'indigo', tone=None, sh='deep', sh_rng=(0, 1), gamma=2, seed=152)
    s.shape(ellipse(cx, by - 4.5, 41.5, 8.5), 'ivory', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.8 + 0.2,
            sh='sand', sh_rng=(0.45, 1), seed=153)
    # hurmalar
    for i, (x, y, a) in enumerate([(cx - 22, by - 10, -18), (cx - 8, by - 6, 8), (cx - 28, by - 3, 4), (cx + 2, by - 13, -24)]):
        s.shape(poly(leaf_poly(x, y, 26, 12, a)), 'date', sh='wood2', sh2='deep', hi='bread', sh_rng=(0.3, 0.9), hi_rng=(0.82, 1), hi_amt=0.85,
                seed=154 + i % 3, tk=dict(r=5))
    # incirler (biri yarım)
    def fig(x, y, r, seed):
        s.shape(poly(path([((x, y - r * 1.5), (x + r * 0.4, y - r * 1.1), (x + r * 1.1, y - r * 0.6), (x + r, y)),
                           ((x + r, y), (x + r * 0.9, y + r * 0.9), (x - r * 0.9, y + r * 0.9), (x - r, y)),
                           ((x - r, y), (x - r * 1.1, y - r * 0.6), (x - r * 0.4, y - r * 1.1), (x, y - r * 1.5))])),
                'fig', sh='plum', sh2='deep', hi='lav', sh_rng=(0.3, 0.9), hi_rng=(0.82, 1), hi_amt=0.8, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - 1.5, y - r * 1.5), (x + 1.5, y - r * 1.5), (x + 2.5, y - r * 1.9), (x + 0.5, y - r * 1.9)]), 'leaf2', tone=None)
    fig(cx + 22, by - 10, 12, 157)
    fig(cx + 36, by - 6, 11, 158)
    s.shape(ellipse(cx + 12, by - 2, 11, 7), 'fig', tone=None, sh='plum', seed=159)
    s.shape(ellipse(cx + 12, by - 3, 8.5, 5), 'rose', tone=None, sh='coral', sh_rng=(0.0, 1.0), gamma=0.8, seed=160)
    s.shape(ellipse(cx + 12, by - 3, 3.5, 2), 'cream', tone=None)
    return s.img(), (cx, by + 4)

def _soup():
    w, h = 110, 70; s = Sheet(w, h); cx, rim = 50, 28
    s.shape(ellipse(cx + 4, rim + 34, 36, 6), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=170)
    body = [(cx + 40 * math.cos(a), rim + 30 * math.sin(a) ** 0.85) for a in np.linspace(0, math.pi, 40)]
    s.shape(poly([(cx + 40, rim)] + body + [(cx - 40, rim)]), 'ivory', sh='sand', sh2='peach', hi='ivory', sh_rng=(0.35, 0.95), seed=171, tk=dict(r=12))
    band = [(cx + 39 * math.cos(a), rim + 12 + 14 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 30)]
    band2 = [(cx + 37 * math.cos(a), rim + 18 + 14 * math.sin(a)) for a in np.linspace(math.pi - 0.2, 0.2, 30)]
    s.shape(poly(band + band2), 'coral', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='madder', seed=172)
    s.shape(poly([(cx - 14, rim + 28), (cx + 14, rim + 28), (cx + 12, rim + 34), (cx - 12, rim + 34)]), 'sand', tone=None, sh='peach', seed=173)
    s.shape(ellipse(cx, rim, 40, 10), 'ivory', tone=None, sh='sand', sh_rng=(0, 1), gamma=2.5, seed=174)
    s.shape(ellipse(cx, rim + 1, 36, 8), 'soup', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.7 + 0.3,
            sh='coral', hi='mustard', sh_rng=(0.4, 1), hi_rng=(0.7, 1), hi_amt=0.6, seed=175)
    # tahta kaşık
    s.shape(poly([(cx + 10, rim - 2), (cx + 46, rim - 20), (cx + 49, rim - 17), (cx + 13, rim + 1)]), 'honey', tone=None, sh='wood', sh_rng=(0.3, 1), seed=176)
    return s.img(), (cx, rim + 34)

def _steam(seed):
    """yumuşak buhar kıvrımı: geniş, yarı saydam, taneli (çizgi film koku çizgisi değil)"""
    w, h = 90, 120; s = Sheet(w, h)
    rng = np.random.default_rng(seed)
    ph = rng.random() * 6.28
    pts_l, pts_r = [], []
    for i in range(48):
        u = i / 47; y = h - 6 - u * (h - 14)
        x = w / 2 + 12 * math.sin(u * 4.2 + ph) * u ** 0.6
        hw = 13.0 * (1 - u) ** 0.5 * (0.75 + 0.25 * math.sin(u * 7 + ph)) + 2.5
        pts_l.append((x - hw, y)); pts_r.append((x + hw, y))
    A = mask_from(poly(pts_l + pts_r[::-1]), h, w)
    A = cv2.GaussianBlur(A, (0, 0), 2.2)
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w))
    dens = np.clip(1 - yy, 0, 1) ** 0.4 * smooth(1.0, 0.82, yy) * smooth(0.0, 0.3, 1 - yy + 0.05)
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['ivory']
    out[..., 3] = (noise_raw(h, w, seed % 4, seed) < A * dens * 1.25).astype(np.float32) * 0.55
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.7)
    return rgba_img(out)

def _cbird(mode):
    """B'deki mavi ötücü kuş (çivit gövde, mercan göğüs, hardal gaga); sola bakar. mode: up | dn | perch"""
    w, h = 110, 90; s = Sheet(w, h); cx, cy = 55, 52
    if mode == 'up':
        s.shape(poly(path([((cx + 4, cy - 6), (cx + 16, cy - 28), (cx + 30, cy - 42), (cx + 46, cy - 48)),
                           ((cx + 46, cy - 48), (cx + 30, cy - 30), (cx + 20, cy - 14), (cx + 14, cy - 2))])), 'night', tone=None, sh='deep', sh_rng=(0, 1), seed=890)
    # kuyruk (sağda)
    s.shape(poly([(cx + 14, cy - 2), (cx + 38, cy - 10), (cx + 40, cy - 3), (cx + 16, cy + 6)]), 'night', tone=None, sh='deep', seed=891)
    A = s.shape(poly(path([((cx - 18, cy), (cx - 12, cy - 12), (cx + 6, cy - 14), (cx + 16, cy - 6)),
                           ((cx + 16, cy - 6), (cx + 22, cy + 2), (cx + 18, cy + 12), (cx + 6, cy + 14)),
                           ((cx + 6, cy + 14), (cx - 4, cy + 16), (cx - 14, cy + 12), (cx - 18, cy))])),
                'indigo', sh='night', sh2='deep', hi='lav', seed=892, tk=dict(r=8), hi_amt=0.35)
    s.shape(poly(path([((cx - 18, cy), (cx - 18, cy + 8), (cx - 10, cy + 15), (cx, cy + 15)),
                       ((cx, cy + 15), (cx - 6, cy + 8), (cx - 10, cy + 2), (cx - 14, cy - 4))])), 'coral', sh='wood', hi='peach',
            seed=893, tk=dict(r=5), clip=A)
    s.shape(ellipse(cx - 22, cy - 12, 11, 10.5), 'indigo', sh='night', hi='lav', seed=894, tk=dict(r=5), hi_amt=0.3)
    s.shape(poly([(cx - 31, cy - 14), (cx - 41, cy - 11.5), (cx - 31, cy - 9)]), 'mustard', tone=None, sh='wood', sh_rng=(0, 1), seed=895)
    s.shape(ellipse(cx - 26, cy - 14, 2.0, 2.0), 'deep', tone=None)
    s.shape(ellipse(cx - 26.6, cy - 14.6, 0.7, 0.7), 'cream', tone=None)
    if mode == 'perch':
        s.shape(poly(path([((cx - 6, cy - 6), (cx + 6, cy - 10), (cx + 20, cy - 6), (cx + 24, cy + 2)),
                           ((cx + 24, cy + 2), (cx + 12, cy + 4), (cx + 2, cy + 4), (cx - 6, cy - 6))])), 'night', tone=None, sh='deep',
                sh_rng=(0.2, 1), seed=896)
        for dx in (-4, 4):
            s.shape(poly([(cx + dx, cy + 13), (cx + dx + 2, cy + 13), (cx + dx + 2, cy + 22), (cx + dx, cy + 22)]), 'wood2', tone=None)
    if mode == 'dn':
        s.shape(poly(path([((cx + 2, cy + 2), (cx + 12, cy + 18), (cx + 22, cy + 30), (cx + 34, cy + 34)),
                           ((cx + 34, cy + 34), (cx + 22, cy + 22), (cx + 14, cy + 10), (cx + 12, cy))])), 'night', tone=None, sh='deep', sh_rng=(0, 1), seed=897)
    if mode == 'up':
        s.shape(poly(path([((cx - 2, cy - 6), (cx + 2, cy - 24), (cx + 12, cy - 38), (cx + 24, cy - 46)),
                           ((cx + 24, cy - 46), (cx + 14, cy - 28), (cx + 10, cy - 14), (cx + 10, cy - 4))])), 'indigo', tone=None, sh='night',
                sh_rng=(0.2, 1), seed=898)
    return s.img()

def _bfly_wing():
    """kelebeğin bir kanat çifti (yukarıdan, açık); gövde ortada. Çırpma sx ile yumuşak (kare kare sert geçiş yok)"""
    s = Sheet(76, 56); cx, cy = 38, 28
    for sg in (-1, 1):
        up = path([((cx, cy - 2), (cx + sg * 8, cy - 20), (cx + sg * 30, cy - 24), (cx + sg * 33, cy - 10)),
                   ((cx + sg * 33, cy - 10), (cx + sg * 34, cy - 2), (cx + sg * 18, cy + 1), (cx, cy + 1))])
        lo = path([((cx, cy + 1), (cx + sg * 16, cy + 2), (cx + sg * 26, cy + 10), (cx + sg * 22, cy + 20)),
                   ((cx + sg * 22, cy + 20), (cx + sg * 14, cy + 25), (cx + sg * 5, cy + 14), (cx, cy + 4))])
        s.shape(poly(up), 'mustard', sh='coral', hi='cream', seed=900 + (sg > 0), tk=dict(r=6), hi_amt=0.45)
        s.shape(poly(lo), 'coral', sh='madder', seed=902 + (sg > 0), tk=dict(r=5))
        s.shape(ellipse(cx + sg * 24, cy - 14, 3.4, 3.0), 'cream', tone=None)
    s.shape(ellipse(cx, cy + 2, 2.4, 11), 'deep', tone=None)
    return s.img()

def _fall_leaf(base, sh, hi, seed):
    s = Sheet(44, 30)
    s.shape(poly(leaf_poly(22, 15, 36, 15, -12)), base, sh=sh, hi=hi, seed=seed, tk=dict(r=5), hi_amt=0.5)
    s.shape(poly([(6, 18), (22, 15), (38, 11), (38, 12), (22, 16.2), (6, 19.2)]), sh, tone=None)
    return s.img()

def _spots(region, seed, n_cent=9, n=70, ry_k=0.24, rmin=9, rmax=35):
    """yaprak arasından düşen ışık lekelerinin yoğunluk alanı (yere yatık elipsler)"""
    x0, y0, x1, y1 = region; w, h = x1 - x0, y1 - y0
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dens = np.zeros((h, w), np.float32)
    centers = [(rng.random() * w, rng.random() * h) for _ in range(n_cent)]
    for _ in range(n):
        ccx, ccy = centers[rng.integers(0, len(centers))]
        cx, cy = ccx + rng.normal() * 70, ccy + rng.normal() * 18
        r = rmin + (rmax - rmin) * rng.random() ** 1.6
        ry = r * (ry_k + 0.05 * rng.random())
        d = ((xx - cx) / r) ** 2 + ((yy - cy) / ry) ** 2
        dens = np.maximum(dens, np.clip(1.35 - d, 0, 1))
    return dens

DAP_R = (300, 930, 1260, 1072)
def _dapple_warm(seed, clipm):
    """kilim/bez/sini üstünde sıcak ışık lekeleri (toplamalı): yüzey rengini açar; maskeye kırpılı"""
    dens = _spots(DAP_R, seed) * clipm
    h, w = dens.shape
    out = np.zeros((h, w, 4), np.float32)
    m1 = noise_raw(h, w, 1, seed) < smooth(0.0, 0.55, dens) * 0.85
    out[m1, :3] = col('sand') * 0.32; out[m1, 3] = 1.0
    m2 = noise_raw(h, w, 2, seed) < smooth(0.45, 1.0, dens) * 0.75
    out[m2, :3] = col('cream') * 0.42; out[m2, 3] = 1.0
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.4)
    return rgba_img(out)

FL_R = (-200, 1080, 1500, 2160)
def _flecks_grass(seed):
    """gölgeli çimende yaprak arası ışık lekeleri (zümrüt/çimen ışığı); bant bölgesinde yok"""
    x0, y0, x1, y1 = FL_R
    dens = _spots(FL_R, seed, n_cent=22, n=260, ry_k=0.3, rmin=8, rmax=30)
    h, w = dens.shape
    yy = np.arange(h, dtype=np.float32)[:, None] + y0
    dens = dens * smooth(1430, 1520, yy)
    out = np.zeros((h, w, 4), np.float32)
    m1 = noise_raw(h, w, 3, seed) < smooth(0.0, 0.7, dens) * 0.55
    out[m1, :3] = mix('leaf2', 'emerald', 0.75); out[m1, 3] = 1.0
    m2 = noise_raw(h, w, 0, seed + 5) < smooth(0.55, 1.0, dens) * 0.45
    out[m2, :3] = SUNLEAF; out[m2, 3] = 1.0
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.45)
    return rgba_img(out)

# ------------------------------------------------------------------ zaman çizelgesi
T_MAT0, T_MAT1 = 14.5, 15.5          # vücut giydirme
T_FOOD = [20.0, 20.35, 20.7, 21.05, 21.4]
T_REACH, T_GRAB, T_BACK, T_HOLD = 25.4, 26.25, 26.5, 27.3
T_BIRD, T_LAND = 27.6, 28.05
T_TRAV, D_TRAV = 19.0, 2.6
T_PULL, D_PULL = 26.6, 1.7

# ------------------------------------------------------------------ kamera: baştan sona %3/sn itme; 19.0'da siniye kayış;
# 26.6'da geri çekiliş (kesmede yalnız -%2/sn doğrusal bileşen kalır: D'nin açılışıyla eşleşir)
Z0, ZR = 0.84, 0.03
Z_END, CX_END = 0.96, 762.0
def cam(t):
    lz = math.log(Z0) + ZR * (t - T0)
    xa = 575.0 + 17.0 * (t - T0)
    xb = 787.5 + 70.0 / math.exp(lz)          # adam (sırt 454) ile sini (sağ 1121) güvenli alanda ortalı
    trav = cam_curve(t, T_TRAV, D_TRAV)
    x = lerp(xa, xb, trav)
    pull = cam_curve(t, T_PULL, D_PULL)
    l3 = math.log(Z_END) - 0.02 * (t - T1)
    x3 = CX_END - 6.0 * (t - T1)
    lz = lerp(lz, l3, pull); x = lerp(x, x3, pull)
    z = math.exp(lz)
    return (x, 1000.0 - 48.0 / z, z)

# ------------------------------------------------------------------ poz (kanonik birim, kök koordinatı)
REST_N = np.array([46.0, -122.0])      # yakın avuç: uyluğun üstü, kalça kıvrımının önü
REST_F = np.array([38.0, -121.0])      # uzak avuç (çoğu gövdenin arkasında)
HOLD = np.array([86.0, -190.0])        # tutuş: göğsün önü, dirsek ~90° bükük
LEAN_R, LEAN_H = 30.0, 9.0
BREAD_UV = (-0.66, 0.30)
BREAD_GRIP = (34.0, 30.0)              # ekmek görüntüsünde avucun oturduğu nokta (sol uç, üst)
BREAD_ANC = (75.0, 66.0)               # _bread çapası

def bread_world():
    return sini_pt(*BREAD_UV)

def grip_world():
    bx, by = bread_world()
    return (bx + BREAD_GRIP[0] - BREAD_ANC[0], by + BREAD_GRIP[1] - BREAD_ANC[1])

def make_pose():
    G = (np.array(grip_world()) - np.array(MAN)) / KF + np.array([0.0, -3.0])
    def pose(t):
        br = 1 + 0.011 * math.sin(2 * math.pi * (t - T0) / 3.4)
        r1 = ease((t - T_REACH) / (T_GRAB - T_REACH)); r2 = ease((t - T_BACK) / (T_HOLD - T_BACK))
        lean = LEAN_R * r1 - (LEAN_R - LEAN_H) * r2 + 1.2 * math.sin(2 * math.pi * (t - T0) / 6.8) * (1 - 0.7 * r1)
        turn = 5.0 * ease((t - 19.6) / 0.9) - 2.5 * ease((t - 26.7) / 0.8)
        p = dict(lean=lean, breath=br, head=turn - 0.45 * lean)
        tg = REST_N.copy()
        if t > T_REACH:
            tg = REST_N + (G - REST_N) * r1 + np.array([0.0, -20.0 * math.sin(math.pi * r1)])
            tg = tg + (HOLD - G) * r2 + np.array([0.0, -8.0 * math.sin(math.pi * r2)])
        p['sh_n'], p['el_n'] = arm_angles(lean, br, tg)
        p['sh_f'], p['el_f'] = arm_angles(lean, br, REST_F)
        return p
    return pose

def palm_world(p):
    return np.array(MAN) + arm_chain(p, 'n')[2] * KF

# ------------------------------------------------------------------ belirme: önce taneli siluet (kontur), sonra içi dolar
class Materialize:
    def __init__(self, fig, t0, t1, top, bot, dmax=46.0):
        self.fig, self.t0, self.t1, self.top, self.bot, self.dmax = fig, t0, t1, top, bot, dmax
    def prog(self, t): return clamp((t - self.t0 - 0.05) / (self.t1 - self.t0 - 0.05))
    def value(self, d_in, y):
        """eşik değeri: konturdan içe uzaklık (ağırlıklı) + alttan yukarı hafif yön"""
        dn = np.clip(d_in / self.dmax, 0, 1)
        up = np.clip((self.bot - y) / (self.bot - self.top), 0, 1)
        return 0.74 * dn + 0.26 * up
    SOFT = 0.5
    def __call__(self, canvas, M, t, a):
        p = float(self.prog(t))
        if p >= 0.999:
            draw_node(canvas, self.fig, M, t, a); return
        if p <= 0.001: return
        tmp = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        draw_node(tmp, self.fig, M, t, a)
        bb = tmp.getbbox()
        if bb is None: return
        bb = (max(0, bb[0] - 2), max(0, bb[1] - 2), min(canvas.width, bb[2] + 2), min(canvas.height, bb[3] + 2))
        arr = np.asarray(tmp.crop(bb), np.float32).copy()
        zz = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        inside = (arr[..., 3] > 60).astype(np.uint8)
        d_in = cv2.distanceTransform(inside, cv2.DIST_L2, 5) / zz          # dünya pikseli
        Mi = np.linalg.inv(M)
        ys, xs = np.mgrid[bb[1]:bb[3], bb[0]:bb[2]].astype(np.float32)
        u = Mi[0, 0] * xs + Mi[0, 1] * ys + Mi[0, 2]; v = Mi[1, 0] * xs + Mi[1, 1] * ys + Mi[1, 2]
        n = lib._NOISE[3][(v.astype(np.int32) + 4096) % 2048, (u.astype(np.int32) + 4096) % 2048]
        val = self.value(d_in, v)
        thr = np.clip((p * (1 + self.SOFT) - val) / self.SOFT, 0, 1)
        arr[..., 3] *= (n < thr)
        canvas.alpha_composite(Image.fromarray(arr.astype(np.uint8), 'RGBA'), (bb[0], bb[1]))
    def arrive(self, val):
        """bir noktanın taneleri yarıya dolduğu an"""
        p = (val + 0.5 * self.SOFT) / (1 + self.SOFT)
        return self.t0 + 0.05 + p * (self.t1 - self.t0 - 0.05)

class Grains:
    """havada süzülen ince taneler; 14.5'ten sonra cepheye akar, değdiği yerde söner (önce siluet, sonra içi)"""
    def __init__(self, targets, ta, seed=7, n=760):
        rng = np.random.default_rng(seed)
        idx = rng.choice(len(targets), n, replace=len(targets) < n)
        self.tg = targets[idx].astype(np.float32)
        self.ta = (ta[idx] + (rng.random(n) - 0.5) * 0.06).astype(np.float32)
        ang = rng.random(n) * 6.283; rad = 30 + rng.random(n) ** 1.2 * 170
        self.st = self.tg + np.stack([np.cos(ang) * rad, np.sin(ang) * rad * 0.8 - 50], 1).astype(np.float32)
        self.ph = rng.random((n, 2)).astype(np.float32) * 6.28
        self.d0 = np.maximum(self.ta - 0.42 - rng.random(n) * 0.22, T_MAT0 - 0.02).astype(np.float32)
        self.sw = ((rng.random(n) - 0.5) * 90).astype(np.float32)
        cols = np.array([C['cream'], C['peach'], C['sand'], C['peach'], C['lav']]) * 255
        self.col = cols[rng.integers(0, 5, n)].astype(np.uint8)
        self.sz = (1.8 + rng.random(n) * 1.6).astype(np.float32)
        self.al = (0.45 + rng.random(n) * 0.35).astype(np.float32)
    def __call__(self, canvas, M, t, a):
        if t > T_MAT1 + 0.15: return
        drift = np.stack([8 * np.sin(0.8 * t + self.ph[:, 0]), 7 * np.sin(1.1 * t + self.ph[:, 1])], 1)
        p0 = self.st + drift
        s = np.clip((t - self.d0) / np.maximum(self.ta - self.d0, 1e-3), 0, 1)
        e = s * s * (3 - 2 * s)
        d = self.tg - p0
        perp = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-3)
        pos = p0 + d * e[:, None] + perp * (self.sw * np.sin(np.pi * e))[:, None]
        al = np.clip((self.ta + 0.04 - t) / 0.08, 0, 1) * np.clip((t - 14.3) / 0.1, 0, 1) * self.al * a
        sp = (M @ np.vstack([pos.T, np.ones(len(pos))]))[:2].T
        zz = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        dr = ImageDraw.Draw(canvas, 'RGBA')
        for i in np.nonzero(al > 0.02)[0]:
            r = self.sz[i] * zz * 0.5
            c = self.col[i]
            dr.ellipse([sp[i, 0] - r, sp[i, 1] - r, sp[i, 0] + r, sp[i, 1] + r], fill=(int(c[0]), int(c[1]), int(c[2]), int(255 * al[i])))

def fig_targets(fig, mat):
    """figürün son halindeki pikseller (dünya) ve her birinin varış anı"""
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    M = mT(540 - MAN[0], 1500 - MAN[1])
    draw_node(tmp, fig, M, T_MAT1 + 0.6)
    A = np.asarray(tmp, np.float32)[..., 3]
    inside = (A > 60).astype(np.uint8)
    d_in = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
    ys, xs = np.nonzero(A > 200)
    wx, wy = xs - 540 + MAN[0], ys - 1500 + MAN[1]
    # siluete (kontura yakın) ağırlık ver: taneler önce kenarda toplanır
    dv = d_in[ys, xs]
    keep = (dv < 10) | (np.random.default_rng(3).random(len(xs)) < 0.25)
    wx, wy, dv = wx[keep], wy[keep], dv[keep]
    ta = np.array([mat.arrive(v) for v in mat.value(dv, wy)], np.float32)
    return np.stack([wx, wy], 1), ta

# ------------------------------------------------------------------ çayırda rüzgâr: soldan sağa kayan ışık öbekleri (sabit tane, kayan yoğunluk)
WF_R = (-320, 1400, 1720, 2260)
class FieldWind:
    SPEED = 230.0
    def __init__(self, seed=41):
        x0, y0, x1, y1 = WF_R; self.w, self.h = x1 - x0, y1 - y0
        self.n = (noise_raw(self.h, self.w, 1, seed) * 255).astype(np.uint8)
        yy = np.arange(self.h, dtype=np.float32)[:, None] + y0
        self.fade = (smooth(1450, 1560, yy) * (0.75 + 0.25 * smooth(1560, 2100, yy))).astype(np.float32)
        c1 = (mix('emerald', 'gold', 0.38) * 255).astype(np.uint8); c2 = (mix('leaf2', 'emerald', 0.7) * 255).astype(np.uint8)
        pick = noise_raw(self.h, self.w, 2, seed) < 0.55
        self.rgb = np.where(pick[..., None], c1[None, None, :], c2[None, None, :]).astype(np.uint8)
        self.ds = 4
        span = int(self.SPEED * (T1 - T0 + 2) / self.ds) + 8
        self.G = gust_field(self.h // self.ds + 2, self.w // self.ds + 2 + span, 170 / self.ds, 55 / self.ds, seed)
        self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        x0, y0 = WF_R[0], WF_R[1]
        Mi = np.linalg.inv(M)
        cs = np.array([[0, 0, 1], [canvas.width, 0, 1], [0, canvas.height, 1], [canvas.width, canvas.height, 1]], np.float64).T
        wc = Mi @ cs
        X0 = int(max(0, math.floor(wc[0].min() - x0) - 2)); X1 = int(min(self.w, math.ceil(wc[0].max() - x0) + 2))
        Y0 = int(max(0, math.floor(wc[1].min() - y0) - 2)); Y1 = int(min(self.h, math.ceil(wc[1].max() - y0) + 2))
        if X1 <= X0 or Y1 <= Y0: return
        ds = self.ds
        off = int((T1 + 1 - t) * self.SPEED / ds)
        gx0, gx1 = X0 // ds, X1 // ds + 2; gy0, gy1 = Y0 // ds, Y1 // ds + 2
        g = self.G[gy0:gy1, gx0 + off:gx1 + off]
        d = smooth(0.52, 0.8, g) * 0.62
        d = cv2.resize(d.astype(np.float32), ((gx1 - gx0) * ds, (gy1 - gy0) * ds), interpolation=cv2.INTER_LINEAR)
        d = d[Y0 - gy0 * ds:Y0 - gy0 * ds + (Y1 - Y0), X0 - gx0 * ds:X0 - gx0 * ds + (X1 - X0)] * self.fade[Y0:Y1]
        m = self.n[Y0:Y1, X0:X1] < (d * 255).astype(np.uint8)
        out = np.zeros((Y1 - Y0, X1 - X0, 4), np.uint8)
        out[..., :3] = self.rgb[Y0:Y1, X0:X1]; out[..., 3] = m * 255
        nd = self.node; nd.img = Image.fromarray(out, 'RGBA'); nd._mip = None; nd.__dict__.pop('_pmc', None)
        from engine import blit
        blit(canvas, nd, M @ mT(x0 + X0, y0 + Y0), a)

# ------------------------------------------------------------------ rüzgâr: kütlelerin ışıklı eşi geçen rüzgârla açılır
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

class LitWave:
    """bir taç kütlesinin üstünde soldan sağa geçen ışık öbekleri (yaprakların açık yüzü): sabit tane, kayan yoğunluk"""
    SPEED = 210.0
    def __init__(self, lit_img, wx0, seed):
        a = np.asarray(lit_img.convert('RGBA'))
        self.h, self.w = a.shape[:2]; self.ds = 3
        self.rgb = a[..., :3]; self.al = a[..., 3].astype(np.float32) / 255.0
        hs, ws = self.h // self.ds + 1, self.w // self.ds + 1
        span = int(self.SPEED * (T1 - T0 + 2) / self.ds) + 8
        self.G = gust_field(hs, ws + span, 150 / self.ds, 90 / self.ds, seed)
        self.hs, self.ws = hs, ws
        self.n = noise_raw(self.h, self.w, 2, seed)
        self.wx0 = wx0; self.node = Node(None)
    def __call__(self, canvas, M, t, a):
        off = int((T1 + 1 - t) * self.SPEED / self.ds)
        g = self.G[:, off:off + self.ws]
        env = 0.7 + 0.3 * gust(t, self.wx0 + self.w / 2)
        dens = smooth(0.44, 0.72, g) * env
        d = cv2.resize(dens, (self.ws * self.ds, self.hs * self.ds), interpolation=cv2.INTER_LINEAR)[:self.h, :self.w]
        m = (self.n < d * 0.95) & (self.al > 0.5)
        out = np.zeros((self.h, self.w, 4), np.uint8)
        out[..., :3] = self.rgb; out[..., 3] = (m * self.al * 255).astype(np.uint8)
        nd = self.node; nd.img = Image.fromarray(out, 'RGBA'); nd._mip = None; nd.__dict__.pop('_pmc', None)
        from engine import blit
        blit(canvas, nd, M, a)

# ------------------------------------------------------------------ kurgu
def _shadow(rx, ry, dens=0.55, seed=60, color='deep'):
    return shadow_img(rx, ry, color=color, dens=dens, seed=seed)

def wp(sx, sy, d, t=T0):
    """ekranda (sx, sy)'ye t anında düşen, d derinlikli dünya noktası"""
    cx, cy, z = cam(t)
    ex = REF[0] + (cx - REF[0]) * d; ey = REF[1] + (cy - REF[1]) * d; ez = z ** d
    return (ex + (sx - 540) / ez, ey + (sy - 960) / ez)

def _occluder(simg, so):
    """sininin sol ön ayağı ve eteğinin ön-sol parçası (adamın dizleri bunların arkasında kalır)"""
    a = np.asarray(simg, np.float32) / 255.0
    h, w = a.shape[:2]
    xw = np.arange(w, dtype=np.float32)[None, :] + so[0]; yw = np.arange(h, dtype=np.float32)[:, None] + so[1]
    dx = xw - SINI_C[0]
    ybb = SINI_C[1] + 20 + SINI_RY * np.sqrt(np.clip(1 - (dx / SINI_RX) ** 2, 0, 1))
    m = ((dx > -178) & (dx < -94)).astype(np.float32) * smooth(0.0, 1.5, yw - ybb)
    a = a.copy(); a[..., 3] *= m
    return rgba_img(a)

def _surface_mask(nodes, region):
    """verilen katmanların (img, (x, y)) birleşik alfası, bölge koordinatında"""
    x0, y0, x1, y1 = region
    acc = Image.new('L', (x1 - x0, y1 - y0), 0)
    for img, (x, y) in nodes:
        al = img.split()[3]
        tmp = Image.new('L', acc.size, 0); tmp.paste(al, (int(round(x - x0)), int(round(y - y0))))
        acc = Image.fromarray(np.maximum(np.asarray(acc), np.asarray(tmp)))
    return np.asarray(acc, np.float32) / 255.0

BREAD_NODE = {}
CAMERA = {}

def build():
    L = []
    camera = Camera(cam, ref=REF); CAMERA['c'] = camera
    # ---- gök, bulutlar, uzak tepeler (C'nin taneli sürümleri), çayır
    L.append(Node(cached('c_sky2', _sky), pos=SKY_O, depth=0.15))
    # bulutlar adamın başının arkasına hiç gelmez (baş ekranda x 260-600 arasında gezer): yalnız sağda
    for i, (x, y, sp, sc) in enumerate([(1030, 480, 9, 0.8), (1470, 360, 7, 0.7)]):
        c = cached(f'c_cloud{i}', lambda i=i: cloud_img(360, 140, seed=10 + i))
        L.append(Node(c, pos=(lambda t, x=x, y=y, sp=sp: (x + sp * (t - T0), y)), scale=sc, depth=0.2))
    L.append(Node(cached('c_far', _far), pos=(-160, 612), depth=0.32))
    for i, (x, sc, sd) in enumerate([(120, 0.9, 371), (330, 0.7, 372), (1180, 0.8, 373), (1390, 0.95, 374), (1520, 0.7, 375)]):
        img = cached(f'c_dtree{i}', lambda sd=sd: _dtree(sd))
        L.append(Node(img, anchor=(img.width / 2, img.height - 4), pos=(x, 712 + (i % 2) * 6), scale=sc,
                      rot=sway(0.6, 4.4 + i * 0.5, i), depth=0.55))
    L.append(Node(cached('c_mid', _mid), pos=(-200, 670), depth=0.52))
    L.append(Node(cached('c_hedge', _hedge), pos=(-300, 742), depth=0.72))
    L.append(Node(cached('c_meadow2', _meadow), pos=(-500, 790), depth=0.85))
    for i, (x, sc, sd) in enumerate([(960, 1.25, 381), (1290, 1.45, 382), (-60, 1.3, 383)]):
        img = cached(f'c_mtree{i}', lambda sd=sd: _dtree(sd, 110, 150))
        L.append(Node(img, anchor=(img.width / 2, img.height - 4), pos=(x, 846), scale=sc, rot=sway(0.8, 3.9 + i * 0.6, i), depth=0.85))
    # ---- ağaç: arka taç, yer, gövde+dallar
    T = group_cached(['c_canback', 'c_trunk'] + [f'c_mass{i}' for i in range(len(MASSES))] + [f'c_masslit{i}' for i in range(len(MASSES))],
                     _tree_build)
    cb, cbm = T['c_canback']
    L.append(Node(cb, pos=tuple(cbm['o']), depth=1.0))
    L.append(Node(cached('c_ground2', _ground), pos=GR_O, depth=1.0))
    tr, trm = T['c_trunk']
    L.append(Node(tr, pos=tuple(trm['o']), depth=1.0))
    # taç kütleleri: üstten asılı, soldan sağa geçen rüzgârla salınır; ışıklı eş öbek öbek açılır; elmalar alt kenarda
    apples = [cached(f'c_apple{j}', lambda j=j: _apple(13 + 2 * (j % 3), seed=640 + j)) for j in range(3)]
    for i, (cx, cy, rx, ry, b, bias) in enumerate(MASSES):
        img, m = T[f'c_mass{i}']; lit, lm = T[f'c_masslit{i}']
        ox, oy = m['o']
        anc = (cx - ox, cy - ry * 0.6 - oy)
        kids = [Node(None, hook=LitWave(lit, ox, 900 + i))]
        for j, (mi, u, dv) in enumerate(APPLES):
            if mi != i: continue
            ax = cx + u * rx * 0.8
            ay = cy + ry * math.sqrt(max(0.0, 1 - (u * 0.8) ** 2)) * dv
            ap = apples[j % 3]
            kids.append(Node(ap, anchor=(ap.width / 2, 3), pos=(ax - ox, ay - oy), rot=sway(4.0, 2.3 + 0.3 * j, j)))
        def mrot(t, cx=cx, i=i):
            return 1.9 * math.sin(2 * math.pi * (t / 3.8 - cx / 1400.0)) + 0.6 * math.sin(2 * math.pi * t / 1.9 + i) + 1.8 * gust(t, cx) - 0.9
        L.append(Node(img, anchor=anc, pos=(cx, cy - ry * 0.6), rot=mrot, depth=1.0, children=kids))
    # ---- kilim, sofra bezi, ışık lekeleri, gölgeler
    kimg, ko = cached('c_kilim', lambda: (lambda r: (r[0], dict(o=r[1])))(_kilim()), meta=True)
    kpos = (ko['o'][0] + DXK, ko['o'][1])
    L.append(Node(kimg, pos=kpos, depth=1.0))
    cimg, co = cached('c_cloth', lambda: (lambda r: (r[0], dict(o=r[1])))(_cloth()), meta=True)
    cpos = (co['o'][0] + DXS, co['o'][1])
    L.append(Node(cimg, pos=cpos, depth=1.0))
    simg, so = cached('c_sini', lambda: (lambda r: (r[0], dict(o=r[1])))(_sini()), meta=True)
    spos = (so['o'][0] + DXS, so['o'][1])
    clipm = None
    for i in range(2):
        def mk(i=i):
            cm = _surface_mask([(kimg, kpos), (cimg, cpos)], DAP_R)
            return _dapple_warm(11 + i, cm)
        d = cached(f'c_dapw{i}', mk)
        def dpos(t, i=i):
            return (DAP_R[0] + 7 * math.sin(2 * math.pi * t / (2.6 + i * 0.8) + i * 2) + 3 * math.sin(t * 2.9 + i),
                    DAP_R[1] + 1.0 * math.sin(2 * math.pi * t / (2.6 + i * 0.7) + i))
        # lekeler bez/kilim üstünde kalsın: salınım küçük, maske dünya sabit (kenardan taşma ±7 px)
        L.append(Node(d, pos=dpos, alpha=(lambda t, i=i: 0.85 + 0.15 * math.sin(2 * math.pi * t / (2.2 + i * 0.8) + i * 1.7)),
                      depth=1.0, blend='add'))
    for i in range(2):
        f = cached(f'c_flk{i}', lambda i=i: _flecks_grass(21 + i))
        def fpos(t, i=i):
            return (FL_R[0] + 26 * math.sin(2 * math.pi * t / (4.4 + i * 1.1) + i * 2.3) + 9 * math.sin(2 * math.pi * t / 1.7 + i),
                    FL_R[1] + 6 * math.sin(2 * math.pi * t / (3.1 + i * 0.9) + i))
        L.append(Node(f, pos=fpos, alpha=(lambda t, i=i: 0.85 + 0.15 * math.sin(2 * math.pi * t / (3.3 + i) + i)), depth=1.0))
    L.append(Node(None, hook=FieldWind(), depth=1.0))
    sh = cached('c_mansh', lambda: _shadow(175, 17, dens=0.5, color='wood2'))
    L.append(Node(sh, anchor=(sh.width / 2, sh.height / 2), pos=(MAN[0] + 30, MAN[1] - 2),
                  alpha=lambda t: smooth(T_MAT0 + 0.3, T_MAT1, t), depth=1.0))
    ssh = cached('c_sinish', lambda: _shadow(165, 32, dens=0.42, color='plum'))
    L.append(Node(ssh, anchor=(ssh.width / 2, ssh.height / 2), pos=(SC_X - 16, SINI_GROUND + 2), depth=1.0))
    # ---- sini ve yiyecekler
    L.append(Node(simg, pos=spos, depth=1.0))
    tf = cached('c_topfleck', _top_flecks)
    L.append(Node(tf, anchor=(tf.width / 2, tf.height / 2),
                  pos=lambda t: (SC_X + 10 + 9 * math.sin(2 * math.pi * t / 3.3), SINI_C[1] + 2 + 1.5 * math.sin(2 * math.pi * t / 2.7)),
                  alpha=lambda t: 0.85 + 0.15 * math.sin(2 * math.pi * t / 2.3), depth=1.0))
    foods = [('c_bread', _bread, sini_pt(*BREAD_UV)), ('c_bowl', _bowl, sini_pt(-0.2, -0.5)), ('c_ibrik', _ibrik, sini_pt(0.56, -0.62)),
             ('c_plate', _plate, sini_pt(0.62, 0.3)), ('c_soup', _soup, sini_pt(0.16, 0.38))]
    pose = make_pose()
    order = sorted(range(5), key=lambda i: foods[i][2][1])
    for i in order:
        nm, fn, (fx, fy) = foods[i]
        img, m = cached(nm, lambda fn=fn: (lambda r: (r[0], dict(a=r[1])))(fn()), meta=True)
        t0 = T_FOOD[i]
        if nm == 'c_bread':
            bsh = cached('c_breadsh', lambda: _shadow(64, 8, dens=0.75, seed=61, color='wood2'))
            L.append(Node(bsh, anchor=(bsh.width / 2, bsh.height / 2), pos=(fx + 4, fy + 2),
                          scale=lambda t, t0=t0: pop(t, t0, 0.15),
                          alpha=lambda t: 1 - smooth(T_GRAB, T_GRAB + 0.35, t), depth=1.0))
            gx, gy = grip_world()
            def bpos(t, gx=gx, gy=gy):
                if t <= T_GRAB: return (gx, gy)
                pw = palm_world(pose(t)); p0 = palm_world(pose(T_GRAB))
                return (gx + pw[0] - p0[0], gy + pw[1] - p0[1])
            BREAD_NODE['n'] = Node(img, anchor=(BREAD_GRIP[0], BREAD_GRIP[1]), pos=bpos, scale=lambda t, t0=t0: pop(t, t0, 0.15),
                                   rot=lambda t: -7 * smooth(T_BACK, T_HOLD, t))
            continue
        n = Node(img, anchor=tuple(m['a']), pos=(fx, fy), scale=lambda t, t0=t0: pop(t, t0, 0.15), depth=1.0)
        L.append(n)
        if nm == 'c_soup':
            for j in range(2):
                st = cached(f'c_steamw{j}', lambda j=j: _steam(5 + j))
                per = 2.8; off = j * per / 2
                def spos(t, j=j, off=off, fx=fx, fy=fy):
                    ph = ((t - T_FOOD[4] + off) % per) / per
                    return (fx - 6 + j * 12 + 4 * math.sin(t * 1.3 + j * 2), fy - 44 - 44 * ph)
                def salpha(t, off=off):
                    ph = ((t - T_FOOD[4] + off) % per) / per
                    return smooth(T_FOOD[4] + 0.15, T_FOOD[4] + 0.9, t) * math.sin(math.pi * ph) ** 1.3 * 0.85
                L.append(Node(st, anchor=(st.width / 2, st.height), pos=spos, alpha=salpha,
                              shear=lambda t, j=j: 0.16 * math.sin(2 * math.pi * t / 2.3 + j * 2.4),
                              sx=lambda t, j=j: 0.92 + 0.16 * math.sin(2 * math.pi * t / 3.1 + j), scale=0.8, depth=1.0))
    # ---- düşen yapraklar (döngü)
    lv = [cached('c_fleaf0', lambda: _fall_leaf('emerald', 'leaf2', 'mustard', 31)), cached('c_fleaf1', lambda: _fall_leaf('mustard', 'wood', 'cream', 32)),
          cached('c_fleaf2', lambda: _fall_leaf('leaf2', 'petrol', 'emerald', 33))]
    for j, (lx, ph, per, img, ytop) in enumerate([(1250, 0.0, 9.0, lv[0], 300), (1420, 4.6, 9.8, lv[1], 320), (380, 2.2, 8.4, lv[2], 420)]):
        def lpos(t, lx=lx, ph=ph, per=per, ytop=ytop):
            u = ((t - T0 + ph) % per) / per
            return (lx + 50 * math.sin(2 * math.pi * u * 2.2) - 60 * u, ytop + 700 * u)
        def lrot(t, ph=ph, per=per):
            u = ((t - T0 + ph) % per) / per
            return 38 * math.cos(2 * math.pi * u * 2.2)
        def lal(t, ph=ph, per=per):
            u = ((t - T0 + ph) % per) / per
            return smooth(0.0, 0.06, u) * smooth(1.0, 0.9, u)
        L.append(Node(img, anchor=(img.width / 2, img.height / 2), pos=lpos, rot=lrot, alpha=lal, scale=1.15, depth=1.06))
    # ---- adam (taneli siluet, sonra içi dolar) ve süzülen taneler; ekmek (tutulunca) elin önünde, yenin arkasında
    def bread_hook(canvas, M, t, a):
        draw_node(canvas, BREAD_NODE['n'], CAMERA['c'].mat(t, 1.0), t)
    fig = kneel_figure(pose, MAN, bread_proxy=Node(None, hook=bread_hook))
    mat = Materialize(fig, T_MAT0, T_MAT1, MAN[1] - 570, MAN[1])
    targets, ta = fig_targets(fig, mat)
    L.append(Node(None, hook=mat, depth=1.0))
    L.append(Node(None, hook=Grains(targets, ta), depth=1.0, visible=lambda t: t < T_MAT1 + 0.16))
    occ = cached('c_sinocc', lambda: _occluder(simg, so['o']))
    L.append(Node(occ, pos=spos, depth=1.0))
    # ---- kuş: sağdan gelip alçak dala konar (B'deki mavi kuş)
    bu, bd, bp = cached('c_cbird_up', lambda: _cbird('up')), cached('c_cbird_dn', lambda: _cbird('dn')), cached('c_cbird_perch', lambda: _cbird('perch'))
    PER = perch_pt()
    def bird_pos(t):
        if t >= T_LAND:
            hop = 5 * math.sin(math.pi * clamp((t - T_LAND) / 0.18)) * (t < T_LAND + 0.18)
            return (PER[0], PER[1] - hop)
        s = clamp((t - T_BIRD) / (T_LAND - T_BIRD)); e = 1 - (1 - s) ** 2
        return (lerp(PER[0] + 560, PER[0], e), lerp(PER[1] - 230, PER[1] - 8, e) - 40 * math.sin(math.pi * e))
    for img, mode in ((bu, 0), (bd, 1), (bp, 2)):
        def vis(t, mode=mode):
            if t < T_BIRD: return False
            if mode == 2: return t >= T_LAND
            return t < T_LAND and int((t - T_BIRD) / 0.065) % 2 == mode
        L.append(Node(img, anchor=(55, 74), pos=bird_pos, scale=1.2, visible=vis,
                      rot=lambda t: -8 * (1 - clamp((t - T_BIRD) / (T_LAND - T_BIRD))), depth=1.0))
    # ---- ön plan: kameraya doğru yükselen çayır (gür ot öbekleri, çiçek öbekleri, taşlar, düşmüş yaprak; köşelerde geniş yapraklar)
    # Yerleşim t=14.4'teki (en geniş) kadraja göre yapılır: o an bandın (1075-1345) altında kalan öğe, kamera ittikçe aşağı-dışa kayar.
    rng = np.random.default_rng(9)
    def wrot(amp, per, wx, i, lean=1.5):
        return lambda t: -(lean + amp * (0.5 + 0.5 * math.sin(2 * math.pi * t / per + wx / 260.0 + i))) - 1.4 * amp * gust(t, wx)
    items = []
    TIP = mix('emerald', 'gold', 0.4)
    for i in range(26):                                     # orta öbekler (zemin düzlemi ve biraz önü)
        d = 1.0 + 0.45 * rng.random()
        sx = -240 + rng.random() * 1640; sy = 1500 + rng.random() * 300
        wx, wy = wp(sx, sy, d)
        hh = 110 + 90 * (sy - 1500) / 300 + 40 * rng.random()
        g = cached(f'c_clump{i % 6}', lambda i=i: _clump(200, 220, 16 + (i % 3) * 3, 300 + i, base=['emerald', mix('emerald', 'leaf2', 0.5), 'leaf2'][i % 3],
                                                         sh='petrol', tip=TIP, dark=0.1))
        items.append((d, wy, Node(g, anchor=(100, 220), pos=(wx, wy), scale=hh / 220, rot=wrot(3.4, 2.3 + (i % 4) * 0.35, wx, i), depth=d)))
    for i in range(13):                                     # çiçek öbekleri
        d = 1.04 + 0.3 * rng.random()
        sx = -160 + rng.random() * 1560; sy = 1530 + rng.random() * 280
        wx, wy = wp(sx, sy, d)
        kind = [0, 0, 1, 2, 0, 3, 1][i % 7]
        fl = cached(f'c_fclump{i % 8}', lambda i=i, kind=kind: _flower_clump(700 + i, kind))
        items.append((d, wy, Node(fl, anchor=(fl.width / 2, fl.height), pos=(wx, wy), scale=0.9 + 0.35 * rng.random(),
                                  rot=wrot(3.6, 2.0 + (i % 3) * 0.35, wx, i, lean=0.5), depth=d)))
    for i, (sx, sy, d, rx) in enumerate([(150, 1600, 1.12, 50), (960, 1640, 1.2, 40), (1290, 1720, 1.3, 58)]):
        wx, wy = wp(sx, sy, d)
        st = cached(f'c_stone{i}', lambda i=i, rx=rx: _stone(rx, rx * 0.55, 950 + i))
        items.append((d, wy, Node(st, anchor=(st.width / 2, st.height * 0.8), pos=(wx, wy), depth=d)))
    for i, (sx, sy, d, ang) in enumerate([(420, 1530, 1.05, -20), (690, 1660, 1.15, 30), (1010, 1550, 1.1, 160), (250, 1720, 1.2, 60)]):
        wx, wy = wp(sx, sy, d)
        lfi = cached(f'c_gleaf{i}', lambda i=i, ang=ang: _leaf_on_ground(['mustard', 'emerald', 'coral', 'leaf2'][i], ['wood', 'petrol', 'madder', 'petrol'][i],
                                                                          'cream', 960 + i, ang=ang * 0.2))
        items.append((d, wy - 30, Node(lfi, anchor=(lfi.width / 2, lfi.height / 2), pos=(wx, wy), rot=ang * 0.3, depth=d)))
    for i in range(12):                                     # en önde: gür, koyuca çayır kuşağı (kameraya en yakın ot)
        d = 1.6
        sx = -420 + i * 175 + rng.random() * 60; sy = 1975 + rng.random() * 40
        wx, wy = wp(sx, sy, d)
        g = cached(f'c_strip{i % 4}', lambda i=i: _clump(380, 320, 30, 520 + i, base=mix('leaf2', 'emerald', 0.35), sh='petrol', tip=TIP, dark=0.35,
                                                         spread=0.6))
        items.append((d, wy, Node(g, anchor=(190, 320), pos=(wx, wy), scale=0.95 + 0.25 * rng.random(), rot=wrot(3.0, 2.6, wx, i, lean=1.0), depth=d)))
    items.sort(key=lambda p: (p[0] > 1.4, p[1]))
    L += [n for _, _, n in items]
    # kelebekler: çiçeklerin üstünde, yumuşak çırpma (iki görüntü arası sert geçiş yok)
    bw = cached('c_bflyw', _bfly_wing)
    for k_, (sx, sy, per) in enumerate([(300, 1580, 7.0), (860, 1630, 8.3)]):
        bx, by = wp(sx, sy, 1.2)
        def bpos_(t, bx=bx, by=by, per=per, k_=k_):
            a_ = 2 * math.pi * t / per + k_ * 2.0
            return (bx + 120 * math.sin(a_) + 25 * math.sin(3.1 * a_), by - 40 * math.sin(2 * a_ + 0.5) - 12 * math.sin(5.3 * a_))
        L.append(Node(bw, anchor=(bw.width / 2, bw.height / 2), pos=bpos_, scale=0.62,
                      sx=lambda t, k_=k_: 0.2 + 0.8 * abs(math.cos(math.pi * t / 0.34 + k_)),
                      rot=lambda t, per=per, k_=k_: 10 * math.cos(2 * math.pi * t / per + k_ * 2.0), depth=1.2))
    # köşelerde kameraya en yakın geniş yaprak öbekleri (derin paralaks)
    for i, (sx, sy, d, sc) in enumerate([(30, 1975, 1.85, 1.35), (1080, 2000, 2.0, 1.45), (1700, 1990, 1.8, 1.3), (-600, 1990, 1.9, 1.3)]):
        wx, wy = wp(sx, sy, d)
        lm = cached(f'c_lmass{i}', lambda i=i: _leafmass(970 + i, n=7, L=250, W=92, base=['leaf2', mix('leaf2', 'petrol', 0.4), 'leaf2', 'petrol'][i]))
        L.append(Node(lm, anchor=(lm.width / 2, lm.height - 6), pos=(wx, wy), scale=sc,
                      rot=(lambda t, wx=wx, i=i: -1.2 * math.sin(2 * math.pi * t / 3.6 + i) - 2.4 * gust(t, wx)), depth=d))
    return Shot(T0, T1, camera, L)
