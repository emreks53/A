# PLAN C (14.4–28.3): "Çünkü ey nefis! Hayr-ı mahz olan vücudu sana giydiren Hâlık-ı Zülcelal, sana iştihalı bir mide
# verdiğinden Rezzak ismiyle bütün mat'umatı bir sofra-i nimet içinde senin önüne koymuştur."
# Fikir: tek ağacın gölgesinde bir kilim; boş yerde ince taneler süzülür, toplanır ve adam (vücut giydirilmiş) belirir.
# Önünde yuvarlak sofra bezi ve boş ahşap sini; kamera siniye kayar, yiyecekler sırayla konur; adam ekmeğe uzanır.
# Edep: 15.59–18.79 (Hâlık-ı Zülcelal) ve 21.75–25.29 (Rezzak) boyunca yeni olay yok, ışık/parıltı yok, kamera göğe dönmez.
import math, numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import lib
from engine import Node, Camera, Shot, draw_node, mT, mS, mR
from scenery import *

T0, T1 = 14.4, 28.3
REF = (880, 950)
KF = 1.5            # figür çizim çözünürlüğü (aynı oranlar, yakın planda net tane)

EVENTS = [
    (14.4, 'cut', 'ağacın gölgesinde kilim: boş yer, havada ince krem/şeftali taneler süzülür; önde boş sini'),
    (14.5, 'main', 'vücut giydirilir: taneler toplanır, adam tane eşiğiyle belirerek bedenlenir (14.5-15.5)'),
    (18.9, 'camera', 'kamera adamdan sağdaki siniye kayar ve hafifçe yaklaşır (18.9-21.6)'),
    (19.9, 'group', 'sinide yemekler belirir: ekmek 19.9, nar-üzüm kâsesi 20.25, ibrik 20.6, hurma-incir tabağı 20.95, çorba 21.3'),
    (25.4, 'main', 'adam öne eğilip yakın eliyle ekmeğe uzanır, ekmeği alır (25.4-27.2)'),
    (26.6, 'camera', 'kamera geri çekilir: ağacın altında adam ve önündeki dolu sofra (26.6-28.3)'),
    (27.6, 'main', 'bir serçe ağacın alçak dalına konar'),
]
SFX = [(14.4, 'wind', 0.25), (14.5, 'cloth', 0.4), (18.9, 'whoosh_soft', 0.5),
       (19.9, 'pop_soft', 0.38), (20.25, 'pop_soft', 0.34), (20.6, 'pop_soft', 0.34), (20.95, 'pop_soft', 0.32),
       (21.3, 'pop_soft', 0.32), (25.4, 'cloth', 0.35), (26.6, 'whoosh_soft', 0.42), (27.6, 'wing', 0.38)]

# ------------------------------------------------------------------ yardımcılar
def sway(amp, per, ph=0.0):
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph)

def K(f, k):
    """çizim fonksiyonunu k kat büyüt (biçim aynı, çözünürlük yüksek)"""
    return lambda d, s: f(d, s * k)

# ------------------------------------------------------------------ figür (figure.py ile aynı biçim, KF çözünürlükte)
def _parts_hi(k=KF):
    P_ = {}
    def sheet(w, h): return Sheet(int(w * k), int(h * k))
    # baş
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
    # diz çökmüş gövde (figure.py 'sitbody' ile aynı)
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
    full = np.asarray(s.img(), np.float32) / 255.0
    h, w = full.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    belt_top = 160 - 4 * (xx - 42) / 86            # kuşağın üst kenarı
    lap_m = smooth(-0.6, 0.6, yy - belt_top)
    ext = 6 + 26 * np.clip((xx - 42) / 90, 0, 1)    # gövde parçası kuşağın altına uzanır (arkada az, önde çok)
    tor_m = 1 - smooth(-0.6, 0.6, yy - belt_top - ext)
    lap = full.copy(); lap[..., 3] *= lap_m
    tor = full.copy(); tor[..., 3] *= tor_m
    P_['lap'] = (rgba_img(lap), (85 * k, 288 * k))
    P_['torso'] = (rgba_img(tor), (82 * k, 166 * k))
    # kollar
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
        s.shape(K(ellipse(31, 112, 13, 17), k), 'skin' if nm == 'near' else 'skin2', sh='skin2' if nm == 'near' else 'wood', seed=13, tk=dict(r=6 * k))
        P_['farm_' + nm] = (s.img(), (30 * k, 10 * k))
    return P_

_PH = None
def parts_hi():
    global _PH
    if _PH is None:
        names = ['head', 'lap', 'torso', 'uarm_near', 'farm_near', 'uarm_far', 'farm_far']
        import os, json
        p = os.path.join(lib.ASSET_DIR, 'c_fig_meta.json')
        if all(os.path.exists(os.path.join(lib.ASSET_DIR, f'c_fig_{n}.png')) for n in names) and os.path.exists(p):
            meta = json.load(open(p))
            _PH = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'c_fig_{n}.png')).copy(), tuple(meta[n])) for n in names}
        else:
            P_ = _parts_hi()
            for n in names: P_[n][0].save(os.path.join(lib.ASSET_DIR, f'c_fig_{n}.png'))
            json.dump({n: list(P_[n][1]) for n in names}, open(p, 'w'))
            _PH = P_
    return _PH

def kneel_figure(pose_fn, pos, scale=1.0, depth=1.0, k=KF):
    """diz çökmüş adam (profil, sağa bakar). kök = diz-kalça tabanı. Gövde kalçadan (kuşak) öne eğilir; dizler yerde kalır.
    pose: lean (gövde eğimi, + öne), sh_n/el_n/sh_f/el_f, fs_n/fs_f, head, breath (gövde nefes ölçeği)"""
    P_ = parts_hi()
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    hip = (82 * k - 85 * k, 166 * k - 288 * k)
    timg, tanc = P_['torso']
    def tnode(img=None, kids=None):
        return Node(img, anchor=tanc, pos=hip, rot=g('lean'), sy=lambda t: pose_fn(t).get('breath', 1.0), children=kids or [])
    shoulder = (84 * k, 52 * k)
    def arm(nm, ks, ke, kf):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]
        fa = Node(f_img, anchor=f_anc, pos=(30 * k, 112 * k), rot=g(ke), sy=lambda t: pose_fn(t).get(kf, 1.0))
        return Node(u_img, anchor=u_anc, pos=shoulder, rot=g(ks), children=[fa])
    himg, hanc = P_['head']
    lid = parts_lid()
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head',
                children=[Node(lid, anchor=(lid.width / 2, lid.height / 2), pos=(82 * k, 62 * k), visible=lambda t: blinking(t))])
    limg, lanc = P_['lap']
    lap = Node(limg, anchor=lanc, pos=(0, 0))
    far = tnode(None, [arm('far', 'sh_f', 'el_f', 'fs_f')])
    torso = tnode(timg, [head])
    near = tnode(None, [arm('near', 'sh_n', 'el_n', 'fs_n')])
    return Node(None, pos=pos, scale=scale, depth=depth, children=[far, torso, lap, near], name='man')

BLINKS = [16.35, 19.45, 22.75, 24.6, 27.95]
def blinking(t):
    return any(b <= t < b + 0.13 for b in BLINKS)

def parts_lid(k=KF):
    def mk():
        s = Sheet(int(16 * k), int(14 * k)); c = (8 * k, 7 * k)
        s.shape(ellipse(c[0], c[1], 4.6 * k, 5.2 * k), 'skin', tone=lambda A, xa, ya: np.full_like(A, 0.62), sh='skin2', hi='peach', seed=3)
        s.shape(poly([(c[0] - 3.2 * k, c[1] + 0.2 * k), (c[0] + 3.0 * k, c[1] - 0.2 * k), (c[0] + 3.0 * k, c[1] + 0.9 * k), (c[0] - 3.2 * k, c[1] + 1.1 * k)]),
                'deep', tone=None)
        return s.img()
    return cached('c_fig_lid', mk)

def hand_world(pose, k=KF):
    """yakın elin merkezi (kök koordinatında) — uzanma hedefini ayarlamak için"""
    hip = np.array([82 * k - 85 * k, 166 * k - 288 * k])
    def rot(v, a):
        a = math.radians(a); c, s = math.cos(a), math.sin(a)
        return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
    sh = hip + rot(np.array([84 * k - 82 * k, 52 * k - 166 * k]) * np.array([1, pose.get('breath', 1.0)]), pose.get('lean', 0))
    a1 = pose.get('lean', 0) + pose.get('sh_n', 0)
    el = sh + rot(np.array([0, 98 * k]), a1)
    a2 = a1 + pose.get('el_n', 0)
    return el + rot(np.array([0, 102 * k * pose.get('fs_n', 1.0)]), a2)

def ik2(sh, target, L1=98 * KF, L2=102 * KF, elbow_down=True):
    """iki eklemli kol: omuzdan hedefe; dünya açıları (aşağıdan, + saat yönü) döner"""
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

def shoulder_world(lean, breath=1.0, k=KF):
    hip = np.array([82 * k - 85 * k, 166 * k - 288 * k])
    v = np.array([(84 - 82) * k, (52 - 166) * k * breath]); a = math.radians(lean); c, s = math.cos(a), math.sin(a)
    return hip + np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])

# ------------------------------------------------------------------ renkler (yerel genişletme)
C_LOC = dict(madder=hx('#A8473A'), honey=hx('#B9743F'), brass=hx('#D9A441'), soup=hx('#D9773E'),
             date=hx('#6A3A2A'), fig=hx('#7B4A6E'), shade=hx('#18594C'))
C_LOC['coral_s'] = C['coral'] * 0.62 + C_LOC['madder'] * 0.38
C_LOC['cream_s'] = C['cream'] * 0.7 + C['sand'] * 0.3
C_LOC['madder_s'] = C_LOC['madder'] * 0.8 + C['wood2'] * 0.2
C_LOC['mustard_s'] = C['mustard'] * 0.8 + C['wood'] * 0.2
for _k, _v in C_LOC.items(): C[_k] = _v

# ------------------------------------------------------------------ dünya yerleşimi
MAN = (600, 1000)                 # adamın kökü (diz-kalça tabanı)
SINI_C = (1022, 846)              # sini üst yüzeyi merkezi
SINI_RX, SINI_RY = 206, 42
SINI_GROUND = 992                 # sini ayağının yer elipsi merkezi
CLOTH_C, CLOTH_RX, CLOTH_RY = (1028, 990), 305, 60
KILIM = dict(x0=380, x1=905, yf=950, yn=1044)
BRANCH = [(300, 300), (560, 268), (860, 246), (1120, 236), (1330, 220), (1480, 198)]   # alçak dal (kuşun konacağı)
def _perch(x=1196):
    pts = np.array(bez((1130, 263), (1290, 254), (1420, 228), (1540, 196), n=200))
    i = int(np.argmin(np.abs(pts[:, 0] - x))); u = i / 199
    return (float(pts[i, 0]), float(pts[i, 1] - (15 + (4 - 15) * u ** 0.8) / 2 + 1))
PERCH = _perch()

def sini_pt(u, v):
    return (SINI_C[0] + u * (SINI_RX - 18), SINI_C[1] + v * (SINI_RY - 5))

# ------------------------------------------------------------------ gök ve arka plan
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

def _sky():
    w, h = 1500, 1150; x0, y0 = 150, -150
    yy = (np.arange(h, dtype=np.float32)[:, None] + y0) * np.ones((1, w), np.float32)
    xx = (np.arange(w, dtype=np.float32)[None, :] + x0) * np.ones((h, 1), np.float32)
    out = np.empty((h, w, 3), np.float32); out[:] = C['sky']
    d_top = smooth(0, 1, (160 - yy) / 380) ** 1.4
    out[noise(h, w, 20) < d_top] = C['indigo']
    hz = smooth(0, 1, 1 - np.abs(yy - 800) / 150) ** 1.5
    out[noise(h, w, 22) < hz * 0.85] = C['peach']
    glow = smooth(0, 1, 1 - np.hypot(xx - 1750, (yy - 790) * 2.0) / 650) ** 2.0
    out[noise(h, w, 23) < glow * 0.8] = C['cream']
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

def _haze_tree(i, f=0.42, col='sky'):
    im = Image.open(f'{lib.ASSET_DIR}/a_tree{i}.png').convert('RGBA')
    a = np.asarray(im, np.float32) / 255.0
    a[..., :3] = a[..., :3] * (1 - f) + C[col] * f
    return rgba_img(a)

def _ground():
    """yer: üst kenarı gölge sınırı (loblu, tane geçişli); altta sakin, orta-koyu gölge"""
    x0, y0, w, h = -500, 900, 2700, 1300
    xs = np.arange(w, dtype=np.float32) + x0
    ys = np.arange(h, dtype=np.float32)[:, None] + y0
    edge = 934 + 7 * np.sin(xs / 61) + 5 * np.sin(xs / 23 + 1.3) + 4 * np.sin(xs / 140 + 0.4)
    pen = np.clip((ys - edge[None, :]) / 16, 0, 1)                       # yarı gölge bandı
    A = (noise_raw(h, w, 3) < pen).astype(np.float32)
    A = np.maximum(A, (ys > edge[None, :] + 16).astype(np.float32))
    xx = xs[None, :] * np.ones((h, 1), np.float32)
    # ton: sağ (ışık tarafı) biraz açık, aşağı ve sola koyulaşır; mana bandı bölgesi düz
    t = 0.78 - 0.35 * smooth(1000, 1700, ys) - 0.16 * smooth(900, -200, xx) + 0.06 * smooth(900, 1700, xx)
    t = t - 0.12 * np.exp(-((xx - 260) ** 2 / (260 ** 2) + (ys - 960) ** 2 / (90 ** 2)))   # gövde dibi koyu
    lay = grain_paint(A, 'leaf2', t=np.clip(t, 0, 1), sh='petrol', sh2='deep', hi='emerald', sh_rng=(0.2, 0.7),
                      sh2_rng=(0.55, 0.95), hi_rng=(0.86, 1.0), hi_amt=0.35, seed=30)
    return rgba_img(lay)

def _dapple(seed=0, region=(360, 948, 1360, 1052)):
    """yaprak arasından düşen ışık lekeleri: yere yatık elipsler, dolu çekirdek, taneli kenar"""
    x0, y0, x1, y1 = region; w, h = x1 - x0, y1 - y0
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dens = np.zeros((h, w), np.float32)
    centers = [(rng.random() * w, rng.random() * h * 0.8) for _ in range(9)]
    for _ in range(70):
        ccx, ccy = centers[rng.integers(0, len(centers))]
        cx, cy = ccx + rng.normal() * 70, ccy + rng.normal() * 18
        r = 9 + 26 * rng.random() ** 1.6
        ry = r * (0.22 + 0.05 * rng.random())
        d = ((xx - cx) / r) ** 2 + ((yy - cy) / ry) ** 2
        dens = np.maximum(dens, np.clip(1.35 - d, 0, 1))
    fade = smooth(0, 8, yy) * smooth(h, h - 30, yy)
    dens *= fade
    out = np.zeros((h, w, 4), np.float32)
    m1 = noise_raw(h, w, 1, seed) < smooth(0.0, 0.55, dens) * 0.9
    out[m1, :3] = C['mustard']; out[m1, 3] = 0.5
    m2 = noise_raw(h, w, 2, seed) < smooth(0.5, 1.0, dens) * 0.7
    out[m2, :3] = C['sand']; out[m2, 3] = 0.62
    return rgba_img(out)

# ------------------------------------------------------------------ ağaç (yakın: gövde, dallar, taç kümeleri)
def _trunk():
    x0, y0 = -200, -420; w, h = 1900, 1400
    s = Sheet(w, h)
    def P(pts): return [(x - x0, y - y0) for x, y in pts]
    # alçak dal: gövdeden sağa uzanan, incelen ve hafif kıvrılan dal
    def limb(ctrl, w0, w1, seed, n=60):
        P_ = np.array(ctrl, np.float32)
        pts = np.array(bez(*ctrl, n=n), np.float32)
        tg = np.gradient(pts, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
        nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
        u = np.linspace(0, 1, n)[:, None]
        wd = (w0 + (w1 - w0) * u ** 0.8) / 2
        up = pts + nr * wd; dn = pts - nr * wd
        poly_pts = [tuple(p) for p in up] + [tuple(p) for p in dn[::-1]]
        def ltone(A, xa, ya):
            hh, ww = A.shape
            return np.clip(tone_lin(hh, ww, (0, 0), (0, hh)) * 0.85 + 0.1, 0, 1)
        s.shape(poly(P(poly_pts)), 'wood', tone='auto', tk=dict(r=max(4, w0 * 0.35), vert=0.3), sh='wood2', sh2='deep', hi='peach',
                sh_rng=(0.3, 0.9), sh2_rng=(0.8, 1.0), hi_rng=(0.85, 1), hi_amt=0.4, seed=seed)
        return pts
    limb([(280, 352), (520, 292), (820, 282), (1140, 262)], 46, 15, 41)
    limb([(1130, 263), (1290, 254), (1420, 228), (1540, 196)], 15, 4, 46)
    limb([(700, 286), (740, 240), (760, 200), (800, 150)], 12, 4, 47)
    limb([(980, 272), (1010, 230), (1050, 200), (1090, 150)], 10, 3, 48)
    limb([(1320, 246), (1360, 260), (1390, 290), (1400, 318)], 7, 3, 49)
    # sol üst dal
    limb([(260, 190), (160, 110), (40, 30), (-120, -40)], 40, 14, 43)
    # gövde: kökte genişler, yukarı daralıp ikiye ayrılır
    trunk = path([((168, 952), (198, 930), (214, 880), (216, 800)),
                  ((216, 800), (220, 600), (214, 420), (226, 260)),
                  ((226, 260), (232, 150), (250, 40), (300, -120)),
                  ((300, -120), (330, -200), (360, -300), (380, -420)),
                  ((380, -420), (420, -420), (440, -420), (470, -420)),
                  ((470, -420), (430, -300), (390, -160), (352, 60)),
                  ((352, 60), (340, 200), (330, 420), (328, 600)),
                  ((328, 600), (326, 800), (330, 890), (352, 934)),
                  ((352, 934), (372, 952), (390, 958), (404, 962)),
                  ((404, 962), (300, 968), (220, 966), (140, 962)),
                  ((140, 962), (150, 958), (160, 956), (168, 952))])
    def ttone(A, xa, ya):
        hh, ww = A.shape
        xx = np.arange(ww, dtype=np.float32)[None, :] + xa + x0
        yy = np.arange(hh, dtype=np.float32)[:, None] + ya + y0
        cen = 272 + 0.05 * (yy - 600)
        t = 0.55 + (xx - cen) / 150
        return np.clip(t - 0.25 * smooth(700, 960, yy) * 0, 0, 1) * np.ones_like(A)
    s.shape(poly(P(trunk)), 'wood', tone=ttone, sh='wood2', sh2='deep', hi='peach', sh_rng=(0.3, 0.85), sh2_rng=(0.78, 1.0),
            hi_rng=(0.82, 1), hi_amt=0.4, seed=44)
    # kabuk: ince dikey koyu çizgiler (taneli)
    rng = np.random.default_rng(5)
    for i in range(16):
        bx = 228 + rng.random() * 88; by = 330 + rng.random() * 560; L = 40 + rng.random() * 120
        s.shape(poly(P([(bx, by), (bx + 3, by), (bx + 4 + L * 0.03, by + L), (bx + 1 + L * 0.03, by + L)])), 'wood2', tone=None,
                sh='deep', sh_rng=(0, 1), seed=45 + i % 3)
    # kökler
    for pts in ([(176, 952), (140, 962), (96, 968), (60, 968), (120, 958), (170, 940)],
                [(330, 940), (380, 960), (440, 970), (470, 970), (410, 956), (350, 930)]):
        s.shape(poly(P(pts)), 'wood2', tone=None, sh='deep', sh_rng=(0.2, 0.9), seed=48)
    return s.img(), (x0, y0)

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

def _cluster(r, seed, under=0.4, fringe=True, lit=1.0):
    """yaprak kümesi: üst üste kabarık loblar; alt kenarda sarkan yaprak saçağı; ışık sağ üstten"""
    rng = np.random.default_rng(seed)
    pad = int(r * 0.35)
    w, h = int(2 * r + 2 * pad), int(1.6 * r + 2 * pad)
    cx, cy = w / 2, h / 2
    s = Sheet(w, h)
    lobes = [(cx, cy, r * 0.82, r * 0.62)]
    for i in range(9):
        a = rng.random() * 2 * math.pi
        rr = r * (0.3 + 0.22 * rng.random())
        lobes.append((cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.36, rr, rr * 0.86))
    whole = mask_from(many(*[ellipse(*l) for l in lobes]), h, w)
    tw = tone_auto(whole, r=r * 0.5, vert=under)
    lobes.sort(key=lambda l: -l[1])            # alttakiler önce (arkada)
    for j, (bx, by, rx, ry) in enumerate(lobes):
        f = ellipse(bx, by, rx, ry)
        loc = tone_auto(mask_from(f, h, w), r=rx * 0.45)
        s.shape(f, 'emerald', tone=(lambda A, xa, ya, loc=loc: np.clip((0.45 * tw + 0.55 * loc) * lit, 0, 1)),
                sh='leaf2', sh2='petrol', hi='mustard', sh_rng=(0.25, 0.75), sh2_rng=(0.62, 0.98), hi_rng=(0.84, 1.0),
                hi_amt=0.55, seed=seed * 7 + j)
    if fringe:
        # alt kenar boyunca sarkan yapraklar (gölgede) ve sağ üst kenarda ışıklı yapraklar
        ys, xs = np.nonzero(whole > 0.5)
        for i in range(int(r / 5)):
            px = cx + (rng.random() * 2 - 1) * r * 0.95
            col = np.nonzero(whole[:, min(w - 1, max(0, int(px)))] > 0.5)[0]
            if len(col) == 0: continue
            py = col.max() - 4
            L = r * (0.12 + 0.08 * rng.random())
            ang = 75 + (rng.random() - 0.5) * 70
            base = 'leaf2' if rng.random() < 0.6 else 'petrol'
            s.shape(poly(leaf_poly(px + math.cos(math.radians(ang)) * L * 0.4, py + math.sin(math.radians(ang)) * L * 0.4, L, L * 0.42, ang)),
                    base, tone=None, sh='petrol' if base == 'leaf2' else 'deep', sh_rng=(0.0, 1.0), sh2=None, seed=seed + i % 4, gamma=1.6)
        for i in range(int(r / 9)):
            a = math.radians(-80 + rng.random() * 85)
            px, py = cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.62
            if not (0 < px < w and 0 < py < h) or whole[int(py), int(px)] < 0.5: continue
            L = r * (0.1 + 0.07 * rng.random()); ang = math.degrees(a) + (rng.random() - 0.5) * 50
            s.shape(poly(leaf_poly(px + math.cos(math.radians(ang)) * L * 0.35, py + math.sin(math.radians(ang)) * L * 0.35, L, L * 0.42, ang)),
                    'emerald', tone=lambda A, xa, ya: np.full_like(A, 0.9), sh='leaf2', hi='mustard', hi_rng=(0.5, 1), hi_amt=0.6,
                    seed=seed + 5 + i % 4)
    return s.img()

def _canopy_back():
    x0, y0, w, h = -500, -700, 2700, 900
    xs = np.arange(w, dtype=np.float32) + x0
    ys = np.arange(h, dtype=np.float32)[:, None] + y0
    edge = 40 + 40 * np.sin(xs / 170 + 0.3) + 25 * np.sin(xs / 73 + 2.0) + 18 * np.sin(xs / 31)
    A = smooth(-1, 1, edge[None, :] - ys)
    t = np.clip(0.45 - 0.3 * smooth(-300, 100, ys) + 0.15 * smooth(800, 2000, xs[None, :]), 0, 1)
    lay = grain_paint(A, 'leaf2', t=t, sh='petrol', sh2='deep', hi='emerald', sh_rng=(0.2, 0.8), sh2_rng=(0.6, 1.0), hi_amt=0.4, seed=50)
    return rgba_img(lay)

CLUSTERS = [  # (cx, cy, r, seed, salınım genliği, periyot, derinlik)
    (-140, 40, 250, 61, 1.1, 3.7, 1.0), (1620, -40, 280, 66, 1.0, 3.9, 1.0),
    (250, -90, 300, 62, 0.9, 4.1, 1.0), (1330, 30, 260, 65, 1.1, 3.3, 1.0),
    (640, 10, 290, 63, 1.0, 3.6, 1.0), (990, -30, 300, 64, 0.9, 4.3, 1.0),
    (800, 190, 120, 67, 2.6, 2.7, 1.0), (1000, 172, 105, 68, 2.8, 2.4, 1.0), (1330, 160, 110, 69, 2.5, 2.9, 1.0),
    (430, 180, 115, 70, 2.4, 3.1, 1.0),
]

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
    w, h = 60, 170; s = Sheet(w, h)
    rng = np.random.default_rng(seed)
    ph = rng.random() * 6.28
    pts_l, pts_r = [], []
    for i in range(40):
        u = i / 39; y = h - 6 - u * (h - 14)
        x = w / 2 + 11 * math.sin(u * 5.5 + ph) * u ** 0.7
        hw = 6.0 * (1 - u) ** 0.6 + 0.8
        pts_l.append((x - hw, y)); pts_r.append((x + hw, y))
    A = mask_from(poly(pts_l + pts_r[::-1]), h, w)
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w))
    dens = np.clip(1 - yy, 0, 1) ** 0.5 * smooth(1.0, 0.86, yy)
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C['ivory']
    out[..., 3] = A * (noise_raw(h, w, seed % 4, seed) < dens * 0.95) * 0.72
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.6)
    return rgba_img(out)

def _bird(mode):
    w, h = 90, 70; s = Sheet(w, h); cx, cy = 45, 40
    if mode == 'up':
        s.shape(poly(path([((cx - 4, cy - 2), (cx - 14, cy - 22), (cx - 22, cy - 34), (cx - 34, cy - 40)), ((cx - 34, cy - 40), (cx - 10, cy - 36), (cx + 4, cy - 20), (cx + 8, cy - 4))])),
                'wood2', tone=None, sh='deep', sh_rng=(0, 1), seed=180)
    s.shape(poly([(cx - 14, cy + 2), (cx - 32, cy - 4), (cx - 33, cy + 2), (cx - 14, cy + 7)]), 'wood2', tone=None, sh='deep', seed=181)    # kuyruk
    s.shape(ellipse(cx, cy + 2, 17, 11), 'wood', sh='wood2', hi='sand', seed=182, tk=dict(r=6))
    s.shape(ellipse(cx + 4, cy + 6, 11, 7), 'peach', tone=None, sh='sand', sh_rng=(0, 1), seed=183)
    s.shape(ellipse(cx + 15, cy - 6, 8.5, 8), 'wood', sh='wood2', seed=184, tk=dict(r=4))
    s.shape(ellipse(cx + 17, cy - 3, 4.5, 3.2), 'cream', tone=None)
    s.shape(poly([(cx + 22, cy - 7), (cx + 30, cy - 5), (cx + 22, cy - 3)]), 'mustard', tone=None)
    s.shape(ellipse(cx + 18, cy - 8, 1.6, 1.8), 'deep', tone=None)
    if mode == 'perch':
        s.shape(poly(path([((cx - 12, cy - 4), (cx - 2, cy - 9), (cx + 8, cy - 4), (cx + 6, cy + 4)), ((cx + 6, cy + 4), (cx - 2, cy + 6), (cx - 14, cy + 4), (cx - 22, cy))])),
                'wood', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=185)
        s.shape(poly([(cx - 8, cy - 2), (cx + 2, cy - 4), (cx + 2, cy - 2), (cx - 8, cy)]), 'cream', tone=None)
        for dx in (-2, 4):
            s.shape(poly([(cx + dx, cy + 11), (cx + dx + 1.5, cy + 11), (cx + dx + 1.5, cy + 18), (cx + dx, cy + 18)]), 'wood2', tone=None)
    if mode == 'dn':
        s.shape(poly(path([((cx - 4, cy), (cx - 14, cy + 14), (cx - 24, cy + 24), (cx - 32, cy + 28)), ((cx - 32, cy + 28), (cx - 12, cy + 22), (cx + 2, cy + 10), (cx + 8, cy + 2))])),
                'wood2', tone=None, sh='deep', sh_rng=(0, 1), seed=186)
    if mode == 'up':
        s.shape(poly(path([((cx + 2, cy - 2), (cx - 4, cy - 18), (cx - 12, cy - 30), (cx - 20, cy - 38)), ((cx - 20, cy - 38), (cx + 2, cy - 30), (cx + 10, cy - 16), (cx + 10, cy - 2))])),
                'wood', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=187)
    return s.img()

# ------------------------------------------------------------------ zaman çizelgesi
T_MAT0, T_MAT1 = 14.5, 15.5          # vücut giydirme
T_FOOD = [19.9, 20.25, 20.6, 20.95, 21.3]
T_REACH, T_GRAB, T_BACK, T_HOLD = 25.4, 26.25, 26.5, 27.3
T_BIRD, T_LAND = 27.6, 28.02

def cam(t):
    """üç yol, kesintisiz hızla harmanlanır: (1) adam+boş sini, yavaş itme; (2) siniye kayış, adamın yüzü solda kalır;
    (3) geri çekiliş: ağacın altında adam ve dolu sofra"""
    trav = cam_curve(t, 18.9, 2.7); pull = cam_curve(t, 26.6, 2.6)
    x1, l1 = 700 + 10.0 * (t - 14.4), math.log(1.12) + 0.014 * (t - 14.4)
    x2, l2 = 962 - 6.0 * (t - 21.6), math.log(1.155) + 0.0142 * (t - 21.6)
    x3, l3 = 828 - 8 * (t - 26.6), math.log(0.84) - 0.02 * (t - 26.6)
    x = lerp(lerp(x1, x2, trav), x3, pull)
    z = math.exp(lerp(lerp(l1, l2, trav), l3, pull))
    y = 1000 - 48 / z - 10 * pull
    return (x, y, z)

REST = dict(lean=0.0, sh_n=-12.0, el_n=-20.0, sh_f=-8.0, el_f=-20.0, head=0.0, breath=1.0)

def _far_hand(p, k=KF):
    q = dict(p); q['sh_n'], q['el_n'] = p['sh_f'], p['el_f']; return hand_world(q, k)

def make_pose(bread_at):
    hn0 = hand_world(REST); hf0 = _far_hand(REST)
    grab = np.array(bread_at) + np.array([-24, -34]) - np.array(MAN)
    hold = np.array([205.0, -238.0])
    def arm_angles(lean, br, target):
        sh = shoulder_world(lean, br)
        a1, a2 = ik2(sh, target)
        return a1 - lean, a2 - a1
    def pose(t):
        br = 1 + 0.007 * math.sin(2 * math.pi * (t - 14.4) / 3.4)
        head = 4.5 * ease((t - 19.7) / 0.9) - 2.0 * ease((t - 26.6) / 0.8)
        r1 = ease((t - T_REACH) / (T_GRAB - T_REACH)); r2 = ease((t - T_BACK) / (T_HOLD - T_BACK))
        lean = 21 * r1 - 11 * r2 + 1.2 * math.sin(2 * math.pi * (t - 14.4) / 6.8) * (1 - r1 * 0.6)
        p = dict(REST); p['breath'] = br; p['lean'] = lean; p['head'] = head - 0.18 * lean
        if t > T_REACH:
            tg = hn0 + (grab - hn0) * r1 + np.array([0, -34 * math.sin(math.pi * r1)])
            tg = tg + (hold - grab) * r2 + np.array([0, -10 * math.sin(math.pi * r2)])
            p['sh_n'], p['el_n'] = arm_angles(lean, br, tg)
            p['sh_f'], p['el_f'] = arm_angles(lean, br, hf0)
        return p
    return pose, grab

# ------------------------------------------------------------------ belirme (tane eşiği) ve süzülen taneler
class Materialize:
    def __init__(self, fig, t0, t1, top, bot):
        self.fig, self.t0, self.t1, self.top, self.bot = fig, t0, t1, top, bot
    def prog(self, t): return clamp((t - self.t0 - 0.1) / (self.t1 - self.t0 - 0.1)) ** 0.92
    def __call__(self, canvas, M, t, a):
        p = float(self.prog(t))
        if p >= 0.999:
            draw_node(canvas, self.fig, M, t, a); return
        if p <= 0.001: return
        tmp = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        draw_node(tmp, self.fig, M, t, a)
        bb = tmp.getbbox()
        if bb is None: return
        arr = np.asarray(tmp.crop(bb), np.float32)
        Mi = np.linalg.inv(M)
        ys, xs = np.mgrid[bb[1]:bb[3], bb[0]:bb[2]].astype(np.float32)
        u = Mi[0, 0] * xs + Mi[0, 1] * ys + Mi[0, 2]; v = Mi[1, 0] * xs + Mi[1, 1] * ys + Mi[1, 2]
        n = lib._NOISE[3][(v.astype(np.int32) + 4096) % 2048, (u.astype(np.int32) + 4096) % 2048]
        up = np.clip((self.bot - v) / (self.bot - self.top), 0, 1)        # 0 taban, 1 baş
        up = up + 0.035 * np.sin(u / 19.0 + 1.3) + 0.025 * np.sin(u / 7.3 + v / 31.0)
        thr = np.clip((p * 1.3 - up) / 0.3, 0, 1)
        arr[..., 3] *= (n < thr)
        canvas.alpha_composite(Image.fromarray(arr.astype(np.uint8), 'RGBA'), (bb[0], bb[1]))

class Grains:
    """havada süzülen ince taneler; 14.5'ten sonra adamın siluetine (alttan yukarı) toplanıp kaybolur"""
    def __init__(self, targets, top, bot, seed=7, n=520):
        rng = np.random.default_rng(seed)
        idx = rng.choice(len(targets), n, replace=len(targets) < n)
        self.tg = targets[idx].astype(np.float32)
        ang = rng.random(n) * 6.283; rad = 25 + rng.random(n) ** 1.3 * 150
        self.st = self.tg + np.stack([np.cos(ang) * rad, np.sin(ang) * rad * 0.8 - 40], 1).astype(np.float32)
        self.ph = rng.random((n, 2)).astype(np.float32) * 6.28
        up = np.clip((bot - self.tg[:, 1]) / (bot - top), 0, 1)
        self.ta = (T_MAT0 + 0.1 + (T_MAT1 - T_MAT0 - 0.1) * (up + 0.18) / 1.3 + (rng.random(n) - 0.5) * 0.08).astype(np.float32)
        self.d0 = (self.ta - 0.38 - rng.random(n) * 0.2).astype(np.float32)
        self.d0 = np.maximum(self.d0, T_MAT0)
        self.sw = ((rng.random(n) - 0.5) * 120).astype(np.float32)
        cols = np.array([C['cream'], C['peach'], C['sand'], C['peach'], C['lav']]) * 255
        self.col = cols[rng.integers(0, 5, n)].astype(np.uint8)
        self.sz = (1.8 + rng.random(n) * 1.6).astype(np.float32)
        self.al = (0.45 + rng.random(n) * 0.35).astype(np.float32)
    def __call__(self, canvas, M, t, a):
        if t > T_MAT1 + 0.15: return
        drift = np.stack([8 * np.sin(0.8 * t + self.ph[:, 0]), 7 * np.sin(1.1 * t + self.ph[:, 1])], 1)
        p0 = self.st + drift
        s = np.clip((t - self.d0) / (self.ta - self.d0), 0, 1)
        e = s * s * (3 - 2 * s)
        d = self.tg - p0
        perp = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-3)
        pos = p0 + d * e[:, None] + perp * (self.sw * np.sin(np.pi * e))[:, None]
        al = np.clip((self.ta + 0.1 - t) / 0.1, 0, 1) * np.clip((t - 14.3) / 0.1, 0, 1) * self.al * a
        sp = (M @ np.vstack([pos.T, np.ones(len(pos))]))[:2].T
        zz = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        dr = ImageDraw.Draw(canvas, 'RGBA')
        for i in np.nonzero(al > 0.02)[0]:
            r = self.sz[i] * zz * 0.5
            c = self.col[i]
            dr.ellipse([sp[i, 0] - r, sp[i, 1] - r, sp[i, 0] + r, sp[i, 1] + r], fill=(int(c[0]), int(c[1]), int(c[2]), int(255 * al[i])))

def fig_targets(fig):
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    M = mT(540 - MAN[0], 1500 - MAN[1])
    draw_node(tmp, fig, M, T_MAT1 + 1)
    A = np.asarray(tmp, np.float32)[..., 3]
    ys, xs = np.nonzero(A > 200)
    return np.stack([xs - 540 + MAN[0], ys - 1500 + MAN[1]], 1)

# ------------------------------------------------------------------ kurgu
def _shadow(rx, ry, dens=0.55, seed=60, color='deep'):
    return shadow_img(rx, ry, color=color, dens=dens, seed=seed)

def build():
    L = []
    # gök, bulutlar, uzak tepeler
    L.append(Node(cached('c_sky', _sky), pos=(150, -150), depth=0.15))
    for i, (x, y, sp) in enumerate([(1060, 470, 11), (1480, 360, 9)]):
        c = cached(f'a_cloud{i}', lambda i=i: cloud_img(360, 140, seed=10 + i))
        L.append(Node(c, pos=(lambda t, x=x, y=y, sp=sp: (x + sp * (t - 14.4), y)), scale=0.8, depth=0.2))
    L.append(Node(cached('a_far', lambda: None), pos=(-700, 648), depth=0.35))
    for i, (x, sc) in enumerate([(-80, 0.5), (1560, 0.46), (1830, 0.42)]):
        img = cached(f'c_htree{i}', lambda i=i: _haze_tree(i % 3))
        L.append(Node(img, anchor=(img.width / 2, img.height - 6), pos=(x, 852), scale=sc, rot=sway(0.4, 4.4 + i * 0.5, i), depth=0.6))
    L.append(Node(cached('a_mid', lambda: None), pos=(-700, 762), depth=0.6))
    L.append(Node(cached('a_meadow', lambda: None), pos=(-900, 838), depth=0.85))
    # arka taç (en üst, koyu) — hafif nefes gibi salınır
    L.append(Node(cached('c_canopyback', _canopy_back), pos=(-500, -700), rot=sway(0.15, 5.1), anchor=(1350, 900), depth=1.0))
    L[-1].pos = (lambda t: (-500 + 1350, -700 + 900))
    # yer
    L.append(Node(cached('c_ground', _ground), pos=(-500, 900), depth=1.0))
    # gövde ve dallar
    timg, to = cached('c_trunk', lambda: (lambda r: (r[0], dict(o=r[1])))(_trunk()), meta=True)
    L.append(Node(timg, pos=tuple(to['o']), depth=1.0))
    # yaprak kümeleri
    for (cx, cy, r, sd, amp, per, dp) in CLUSTERS:
        img = cached(f'c_leaf{sd}', lambda r=r, sd=sd: _cluster(r, sd))
        L.append(Node(img, anchor=(img.width / 2, img.height * 0.35), pos=(cx, cy - img.height * 0.15),
                      rot=sway(amp, per, sd), depth=dp))
    for j, (sx_, r_, sd) in enumerate([(640, 80, 81), (820, 92, 82), (1010, 74, 83), (1180, 86, 84), (1400, 78, 85), (470, 70, 86)]):
        img = cached(f'c_sprig{sd}', lambda r_=r_, sd=sd: _cluster(r_, sd, under=0.5))
        by_ = float(np.interp(sx_, [280, 560, 820, 1140, 1290, 1420, 1540], [352, 300, 285, 263, 254, 228, 196]))
        L.append(Node(img, anchor=(img.width / 2, img.height * 0.22), pos=(sx_, by_ + 8),
                      rot=(lambda t, j=j, sx_=sx_: 4.4 * math.sin(2 * math.pi * t / (2.3 + 0.3 * (j % 3)) - sx_ / 300.0) + 1.3 * math.sin(t * 3.7 + j)),
                      depth=1.0))
    # kilim, sofra bezi, ışık lekeleri, gölgeler
    kimg, ko = cached('c_kilim', lambda: (lambda r: (r[0], dict(o=r[1])))(_kilim()), meta=True)
    L.append(Node(kimg, pos=tuple(ko['o']), depth=1.0))
    cimg, co = cached('c_cloth', lambda: (lambda r: (r[0], dict(o=r[1])))(_cloth()), meta=True)
    L.append(Node(cimg, pos=tuple(co['o']), depth=1.0))
    for i in range(2):
        d = cached(f'c_dapple{i}', lambda i=i: _dapple(seed=11 + i))
        L.append(Node(d, pos=(lambda t, i=i: (360 + 16 * math.sin(2 * math.pi * t / (2.6 + i * 0.8) + i * 2) + 6 * math.sin(t * 2.9 + i),
                                              948 + 1.5 * math.sin(2 * math.pi * t / (2.6 + i * 0.7) + i))),
                      alpha=(lambda t, i=i: 0.75 + 0.25 * math.sin(2 * math.pi * t / (2.2 + i * 0.8) + i * 1.7)), depth=1.0))
    sh = cached('c_mansh', lambda: _shadow(175, 17, dens=0.5, color='wood2'))
    L.append(Node(sh, anchor=(sh.width / 2, sh.height / 2), pos=(MAN[0] + 18, MAN[1] - 2),
                  alpha=lambda t: smooth(T_MAT0 + 0.3, T_MAT1, t), depth=1.0))
    ssh = cached('c_sinish', lambda: _shadow(165, 32, dens=0.42, color='plum'))
    L.append(Node(ssh, anchor=(ssh.width / 2, ssh.height / 2), pos=(SINI_C[0] - 16, SINI_GROUND + 2), depth=1.0))
    # sini ve yiyecekler
    simg, so = cached('c_sini', lambda: (lambda r: (r[0], dict(o=r[1])))(_sini()), meta=True)
    L.append(Node(simg, pos=tuple(so['o']), depth=1.0))
    tf = cached('c_topfleck', _top_flecks)
    L.append(Node(tf, anchor=(tf.width / 2, tf.height / 2),
                  pos=lambda t: (SINI_C[0] + 10 + 9 * math.sin(2 * math.pi * t / 3.3), SINI_C[1] + 2 + 1.5 * math.sin(2 * math.pi * t / 2.7)),
                  alpha=lambda t: 0.8 + 0.2 * math.sin(2 * math.pi * t / 2.3), depth=1.0))
    foods = [('c_bread', _bread, sini_pt(-0.6, 0.25)), ('c_bowl', _bowl, sini_pt(-0.2, -0.5)), ('c_ibrik', _ibrik, sini_pt(0.56, -0.62)),
             ('c_plate', _plate, sini_pt(0.62, 0.3)), ('c_soup', _soup, sini_pt(0.16, 0.38))]
    bread_at = foods[0][2]
    pose, grab = make_pose(bread_at)
    order = sorted(range(5), key=lambda i: foods[i][2][1])
    fnodes = {}
    for i in order:
        nm, fn, (fx, fy) = foods[i]
        img, m = cached(nm, lambda fn=fn: (lambda r: (r[0], dict(a=r[1])))(fn()), meta=True)
        t0 = T_FOOD[i]
        if nm == 'c_bread':
            bsh = cached('c_breadsh', lambda: _shadow(64, 8, dens=0.75, seed=61, color='wood2'))
            L.append(Node(bsh, anchor=(bsh.width / 2, bsh.height / 2), pos=(fx + 4, fy + 2),
                          scale=lambda t, t0=t0: pop(t, t0, 0.15),
                          alpha=lambda t: 1 - smooth(T_GRAB, T_GRAB + 0.35, t), depth=1.0))
            def bpos(t, fx=fx, fy=fy):
                if t <= T_GRAB: return (fx, fy)
                hw = MAN + hand_world(pose(t)); h0 = MAN + hand_world(pose(T_GRAB))
                return (fx + hw[0] - h0[0], fy + hw[1] - h0[1])
            n = Node(img, anchor=tuple(m['a']), pos=bpos, scale=lambda t, t0=t0: pop(t, t0, 0.15),
                     rot=lambda t: -6 * smooth(T_BACK, T_HOLD, t), depth=1.0)
        else:
            n = Node(img, anchor=tuple(m['a']), pos=(fx, fy), scale=lambda t, t0=t0: pop(t, t0, 0.15), depth=1.0)
        fnodes[nm] = n
        L.append(n)
        if nm == 'c_soup':
            for j in range(4):
                st = cached(f'c_steam{j % 3}', lambda j=j: _steam(5 + j))
                per = 2.9; off = j * per / 4
                def spos(t, j=j, off=off, fx=fx, fy=fy):
                    ph = ((t - T_FOOD[4] + off) % per) / per
                    return (fx - 14 + j * 9 + 5 * math.sin(t * 1.7 + j), fy - 52 - 70 * ph)
                def salpha(t, off=off):
                    ph = ((t - T_FOOD[4] + off) % per) / per
                    return smooth(T_FOOD[4] + 0.15, T_FOOD[4] + 0.9, t) * math.sin(math.pi * ph) ** 1.5 * 0.9
                L.append(Node(st, anchor=(st.width / 2, st.height), pos=spos, alpha=salpha,
                              shear=lambda t, j=j: 0.18 * math.sin(2 * math.pi * t / 2.1 + j * 2.1),
                              sx=lambda t, j=j: 0.9 + 0.2 * math.sin(2 * math.pi * t / 3.0 + j), depth=1.0))
    lv = [cached('c_fleaf0', lambda: _fall_leaf('emerald', 'leaf2', 'mustard', 31)), cached('c_fleaf1', lambda: _fall_leaf('mustard', 'wood', 'cream', 32))]
    for j, (lx, ph, per, img) in enumerate([(1290, 0.0, 9.0, lv[0]), (1420, 4.6, 9.8, lv[1])]):
        def lpos(t, lx=lx, ph=ph, per=per):
            u = ((t - 14.4 + ph) % per) / per
            return (lx + 50 * math.sin(2 * math.pi * u * 2.2) - 60 * u, 260 + 760 * u)
        def lrot(t, ph=ph, per=per):
            u = ((t - 14.4 + ph) % per) / per
            return 38 * math.cos(2 * math.pi * u * 2.2)
        def lal(t, ph=ph, per=per):
            u = ((t - 14.4 + ph) % per) / per
            return smooth(0.0, 0.06, u) * smooth(1.0, 0.9, u)
        L.append(Node(img, anchor=(img.width / 2, img.height / 2), pos=lpos, rot=lrot, alpha=lal, depth=1.06))
    # adam (tane eşiğiyle belirir) ve süzülen taneler
    fig = kneel_figure(pose, MAN)
    targets = fig_targets(fig)
    L.append(Node(None, hook=Materialize(fig, T_MAT0, T_MAT1, MAN[1] - 560, MAN[1]), depth=1.0))
    L.append(Node(None, hook=Grains(targets, MAN[1] - 560, MAN[1]), depth=1.0, visible=lambda t: t < T_MAT1 + 0.16))
    # serçe: sağdan gelip alçak dala konar
    bu, bd, bp = cached('c_bird_up', lambda: _bird('up')), cached('c_bird_dn', lambda: _bird('dn')), cached('c_bird_perch', lambda: _bird('perch'))
    def bird_pos(t):
        if t >= T_LAND:
            hop = 5 * math.sin(math.pi * clamp((t - T_LAND) / 0.18)) * (t < T_LAND + 0.18)
            return (PERCH[0], PERCH[1] - hop)
        s = clamp((t - T_BIRD) / (T_LAND - T_BIRD)); e = 1 - (1 - s) ** 2
        return (lerp(PERCH[0] + 560, PERCH[0], e), lerp(PERCH[1] - 220, PERCH[1] - 18, e) - 40 * math.sin(math.pi * e))
    for img, mode in ((bu, 0), (bd, 1), (bp, 2)):
        def vis(t, mode=mode):
            if t < T_BIRD: return False
            if mode == 2: return t >= T_LAND
            return t < T_LAND and int((t - T_BIRD) / 0.07) % 2 == mode
        L.append(Node(img, anchor=(45, 58 if mode == 2 else 40), pos=bird_pos, scale=0.82, visible=vis,
                      rot=lambda t: -8 * (1 - clamp((t - T_BIRD) / (T_LAND - T_BIRD))), depth=1.0))
    # ön plan: gölgede ot ve çiçek (rüzgâr dalgası x boyunca ilerler)
    rng = np.random.default_rng(9)
    def wave(amp, per, gx, i, k=300.0):
        return lambda t: amp * math.sin(2 * math.pi * t / per - gx / k) + 0.3 * amp * math.sin(2 * math.pi * t / (per * 0.43) + i)
    for i in range(14):
        gx = 120 + i * 125 + rng.random() * 70; gy = 1430 + rng.random() * 160
        g = cached(f'c_tuft{i % 3}', lambda i=i: grass_img(110, 140, n=6, seed=300 + i, base='leaf2', sh='petrol', hi='emerald'))
        L.append(Node(g, anchor=(55, 140), pos=(gx, gy), rot=wave(4.6, 2.4 + (i % 4) * 0.4, gx, i), depth=1.2))
    for i, (fx, fy, sc) in enumerate([(130, 1650, 1.0), (205, 1700, 0.8), (262, 1630, 0.9), (720, 1690, 1.05), (785, 1640, 0.85),
                                      (1240, 1670, 1.0), (1305, 1720, 0.82), (1370, 1645, 0.92), (1610, 1700, 1.0)]):
        fl = cached(f'c_flower{i % 3}', lambda i=i: flower_img(28, seed=80 + i, stem_h=140, base='sand', sh='peach', center='mustard', csh='wood'))
        L.append(Node(fl, anchor=(fl.width / 2, fl.height), pos=(fx, fy), scale=sc, rot=wave(6.0, 2.1 + (i % 3) * 0.35, fx, i), depth=1.28))
    # kelebekler: alt bölümde, çiçeklerin üstünde ağır ağır
    bf = [cached('c_bfly_o', lambda: _butterfly(True)), cached('c_bfly_c', lambda: _butterfly(False))]
    for k_, (bx, by, per) in enumerate([(420, 1560, 7.0), (1180, 1600, 8.3)]):
        def bpos(t, bx=bx, by=by, per=per, k_=k_):
            a_ = 2 * math.pi * t / per + k_ * 2.0
            return (bx + 120 * math.sin(a_) + 25 * math.sin(3.1 * a_), by - 40 * math.sin(2 * a_ + 0.5) - 12 * math.sin(5.3 * a_))
        for m_, img in enumerate(bf):
            L.append(Node(img, anchor=(img.width / 2, img.height / 2), pos=bpos, scale=0.85,
                          rot=lambda t, per=per, k_=k_: 12 * math.cos(2 * math.pi * t / per + k_ * 2.0),
                          visible=lambda t, m_=m_, k_=k_: int(t * 9 + k_ * 0.5) % 2 == m_, depth=1.28))
    # en önde: koyu siluet ot saçağı (derinlik), dalga hâlinde salınır
    rng2 = np.random.default_rng(21)
    for i in range(36):
        gx = -240 + i * 60 + rng2.random() * 36; gy = 2110 + rng2.random() * 60
        g = cached(f'c_fringe{i % 4}', lambda i=i: grass_img(240, 540, n=8, seed=500 + i, base='petrol', sh='deep', hi='leaf2'))
        L.append(Node(g, anchor=(120, 540), pos=(gx, gy), rot=wave(3.4, 2.7, gx, i, 240.0), sx=1.0 + 0.2 * (i % 3),
                      sy=0.8 + 0.25 * ((i * 7) % 5) / 4, depth=1.36))
    return Shot(T0, T1, Camera(cam, ref=REF), L)

def _butterfly(open_):
    s = Sheet(70, 56); cx, cy = 35, 28
    if open_:
        s.shape(ellipse(cx - 14, cy - 6, 14, 12), 'mustard', sh='coral', hi='cream', seed=90, tk=dict(r=5), hi_amt=0.5)
        s.shape(ellipse(cx + 14, cy - 6, 14, 12), 'mustard', sh='coral', hi='cream', seed=91, tk=dict(r=5), hi_amt=0.5)
        s.shape(ellipse(cx - 10, cy + 8, 9, 8), 'coral', tone=None, sh='madder', seed=92)
        s.shape(ellipse(cx + 10, cy + 8, 9, 8), 'coral', tone=None, sh='madder', seed=93)
    else:
        s.shape(poly([(cx, cy), (cx - 6, cy - 20), (cx + 2, cy - 22), (cx + 4, cy)]), 'mustard', tone=None, sh='coral', seed=94)
        s.shape(poly([(cx, cy + 2), (cx - 4, cy + 12), (cx + 3, cy + 12)]), 'coral', tone=None)
    s.shape(ellipse(cx, cy, 2.6, 10), 'deep', tone=None)
    return s.img()

def _fall_leaf(base, sh, hi, seed):
    s = Sheet(44, 30)
    s.shape(poly(leaf_poly(22, 15, 36, 15, -12)), base, sh=sh, hi=hi, seed=seed, tk=dict(r=5), hi_amt=0.5)
    s.shape(poly([(6, 18), (22, 15), (38, 11), (38, 12), (22, 16.2), (6, 19.2)]), sh, tone=None)
    return s.img()

def _bush(w, h):
    s = Sheet(w, h)
    rng = np.random.default_rng(13)
    for j in range(10):
        bx = w * (0.1 + 0.8 * rng.random()); by = h * (0.45 + 0.4 * rng.random()); r = h * (0.22 + 0.2 * rng.random())
        s.shape(ellipse(bx, by, r * 1.2, r), 'leaf2' if j % 2 else 'shade', sh='petrol', sh2='deep', hi='emerald', seed=400 + j,
                tk=dict(r=r * 0.5), hi_amt=0.3, sh_rng=(0.2, 0.8))
    return s.img()
