# PLAN G (81.7–91.72): "Sonra imanın bir nuru olan muhabbeti sana vermekle, gayr-ı mütenahî bir sofra-i nimet ve saadet ve
# lezzet sana ihsan etmiştir."
# Fikir: akşam alacası. Adam (C'deki kilim, yuvarlak sofra bezi, alçak ahşap sini) sinisinin başında diz çökmüş; göğsünde
# iman ışığı. "muhabbet": ışık kremden sıcak güle döner, yumuşakça büyür. Sonra kamera adamın dizinden geçen doğru boyunca
# geriye ve yukarı çekilir (gerçek perspektif; ufuk ekranda SABİT ve üst üçte birde: kamera göğe dönmez). Adamın sofrası,
# ufka kadar uzanan sofra sıralarının ilki olur; iki yanda fenerli meyve ağaçlarının sıraları; uzaklık sisle kaybolur.
# Fenerler yakından uzağa sıra sıra yanar; sıralar boyunca meyve ve çiçek açar; bir kuş sürüsü uzaklara uçar.
# Edep: ışık yalnız göğüste (ışınsız, başa ulaşmaz) ve sıradan pirinç fenerlerde; yukarıdan inen ışık, hale, parıltı yok;
# "ihsan" (89.91–90.31) penceresinde [89.5, 90.7] yeni olay yok; son 1 sn sakin.
import math, os, json, numpy as np, cv2
from PIL import Image
from lib import *
import lib
from engine import Node, Camera, Shot, mT, mS, mR

T0, T1 = 81.7, 91.72

# ------------------------------------------------------------------ zaman çizelgesi
T_LOVE, T_LOVE_D = 82.5, 1.0          # muhabbet: krem -> sıcak gül, yumuşakça büyür
T_PULL, T_PULL_D = 83.6, 3.9          # uzun geri çekiliş (sonra yavaşlayarak sürer)
T_LAMP = (84.6, 84.9)                 # fenerler sıra sıra, uzaklaşarak yanar
T_BLOOM = (87.4, 87.75, 88.1, 88.45)  # sıralar boyunca meyve ve çiçek
T_BIRDS = 89.0                        # kuş sürüsü uzaklara uçar

EVENTS = [
    (81.7, 'cut', 'akşam alacası, yakın: adam sinisinin başında diz çökmüş, göğsünde krem ışık; arkada fenerleri sönük ağaç sıraları'),
    (82.5, 'main', '"muhabbet": göğüsteki ışık kremden sıcak güle döner ve yumuşakça büyür (82.5-83.5)'),
    (83.6, 'camera', 'uzun geri çekiliş (83.6-87.5), sonra yavaşlayarak sürer: ufka kadar uzanan sofra sıraları, fenerli ağaçlar, sis'),
    (84.6, 'group', 'fenerler sıra sıra, yakından uzağa yanar (84.6 yakın sıralar, 84.9 uzak sıralar; 85.05\'te biter)'),
    (87.4, 'group', 'sıralar boyunca meyve ve çiçek açar (87.4, 87.75, 88.1, 88.45; yakından uzağa)'),
    (89.0, 'main', 'kuş sürüsü sağdan sola, uzaklara uçar (ihsan penceresinde yalnız süren hareket)'),
]
SFX = [(81.7, 'wind', 0.2), (82.5, 'glow', 0.28), (83.6, 'whoosh_soft', 0.48), (84.6, 'glow', 0.24), (84.9, 'glow', 0.18),
       (87.4, 'pop_soft', 0.26), (87.75, 'pop_soft', 0.23), (88.1, 'pop_soft', 0.21), (88.45, 'pop_soft', 0.19), (89.0, 'wing', 0.32)]

# ------------------------------------------------------------------ renkler (yerel genişletme; hepsi g_ önekli)
def col(c): return C[c] if isinstance(c, str) else np.asarray(c, np.float32)
def mix(a, b, k): return col(a) * (1 - k) + col(b) * k
_LOC = dict(madder=hx('#A8473A'), honey=hx('#B9743F'), brass=hx('#D9A441'), soup=hx('#D9773E'), date=hx('#6A3A2A'),
            fig=hx('#7B4A6E'), rosel=hx('#E9A38F'))
_LOC['coral_s'] = C['coral'] * 0.62 + _LOC['madder'] * 0.38
_LOC['cream_s'] = C['cream'] * 0.7 + C['sand'] * 0.3
_LOC['madder_s'] = _LOC['madder'] * 0.8 + C['wood2'] * 0.2
_LOC['mustard_s'] = C['mustard'] * 0.8 + C['wood'] * 0.2
for _k, _v in _LOC.items(): C['g_' + _k] = _v
def _reg(name, v): C['g_' + name] = np.asarray(v, np.float32)
_reg('grass', mix('leaf2', 'night', 0.42))
_reg('grass_d', mix('petrol', 'deep', 0.5))
_reg('grass_dd', mix('deep', 'night', 0.3))
_reg('grass_l', mix('emerald', 'lav', 0.42) * 0.92)
_reg('path', mix(mix('leaf2', 'night', 0.42), mix('sand', 'lav', 0.55), 0.10))     # açık çimenden ~+4 gri seviye
_reg('path_d', mix('leaf2', 'night', 0.5))
_reg('crown', mix('emerald', 'indigo', 0.34) * 0.92)
_reg('crown_d', mix('petrol', 'indigo', 0.3))
_reg('crown_dd', mix('deep', 'petrol', 0.25))
_reg('rim', mix('rose', 'peach', 0.45))
_reg('trunk', mix('wood', 'plum', 0.3) * 0.85)
_reg('trunk_d', mix('wood2', 'deep', 0.4))
_reg('mist', mix(mix('lav', 'rose', 0.25), 'indigo', 0.34) * 0.84)    # serin, sönük lavanta sis (ufuk/kaçış noktası göğüs ışığından sönük)
_reg('warm', mix('gold', 'peach', 0.35))
_reg('ember', mix('gold', 'mustard', 0.35))
_reg('flame', mix('ivory', 'gold', 0.25))
_reg('brass_d', mix(_LOC['brass'], 'wood2', 0.55))
_reg('brass_dd', mix('wood2', 'deep', 0.35))
_reg('glass', mix('indigo', 'lav', 0.35) * 0.8)
_reg('sheen', mix(mix('leaf2', 'night', 0.42), mix('emerald', 'lav', 0.42) * 0.92, 0.6))
_reg('csheen', mix(mix('emerald', 'lav', 0.4), 'g_rim', 0.15))
FOG = C['g_mist']

AMB = np.array([0.80, 0.74, 0.97], np.float32)       # alaca ortam ışığı (serin, biraz kısık)
def dusk(a, k=1.0):
    """S-033 renklerini akşam alacasına çeker (taneler aynı kalır)"""
    out = a.copy(); out[..., :3] = a[..., :3] * (1 - k + k * AMB); return out
def to_arr(img): return np.asarray(img, np.float32) / 255.0

def K(f, k): return lambda d, s: f(d, s * k)

# ------------------------------------------------------------------ dünya (metre). Y yukarı, Z uzağa; adamın kökü (diz-kalça tabanı) = (0,0,0)
PXM = 557.0                     # C dünyası pikseli / metre (C'deki adam ve sofra ölçeği)
XA = 0.60                       # yol ekseni (ağaç sıraları buna göre simetrik)
XS = 0.768                      # orta sofra sırası (adamın sofrasının merkezi)
CLOTH_R = 0.548                 # sofra bezi yarıçapı
CLOTH_Z = 0.09
SINI_X, SINI_Z = 0.758, 0.09
TREE_DZ = 3.0
TREE_LINES = [XA + s * k for k in (2.6, 7.8, 13.0, 18.2) for s in (-1, 1)]
SOFRA_LINES = [XS, XA - 5.2, XA + 5.2, XA - 10.4, XA + 10.4]

# ------------------------------------------------------------------ kamera: adamın tabanından geçen doğru boyunca geri ve yukarı
F = 720.0
VPX, VPY = 540.0, 330.0         # kaçış noktası: ufuk ekranda SABİT (kamera dönmez), üst üçte birde
KH0, KH1 = 0.70, 0.855          # kamera yüksekliği / adama uzaklık: yakında ~35°, sonda ~42° (vinç yükselir)

# Profil (denetim sonrası): kesmede F2'nin sakin çekilişiyle çatışmaz: itme ~%0.6/sn'den yumuşakça %3'e çıkar, 83.45'te yumuşakça sıfır);
# yanal kayma 0'dan 0.6 sn'de hızlanır, çekilişin başında İŞARET DEĞİŞTİRMEDEN söner (adamın ekran x'i tek yönde akar, sonra sabit);
# çekiliş 83.6'da sıfırdan hızlanır, tepe ~%24/sn (84.8-85.0), 85.0'ten sonra yavaşlar ("sonsuz" 85.47'de yavaşlamakta),
# 87.5'te %7/sn, son saniyede %1.5/sn (kapanış geçişi 92.6'ya kadar aynı hızla sürer).
D0 = 1.86
XM0, XM_V = 384.0, -14.0                 # adamın ekran x'i ve yakın plandaki kayma hızı (px/sn)
def _sm(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
_CT = np.arange(81.0, 93.5, 0.002)
def _logv(t):
    push = -0.030 * (1 - _sm(82.55, 83.45, t)) + 0.024 * (1 - _sm(81.7, 82.35, t))
    up = _sm(83.6, 84.8, t)
    pull = up * (0.238 + (0.074 - 0.238) * _sm(84.98, 87.5, t) + (0.015 - 0.074) * _sm(87.9, 91.0, t))
    return push + pull
def _xmv(t):
    return XM_V * _sm(81.7, 82.3, t) * (1 - _sm(83.3, 84.8, t))
_LD = np.cumsum(_logv(_CT)) * 0.002; _LD -= np.interp(T0, _CT, _LD)
_XM = np.cumsum(_xmv(_CT)) * 0.002; _XM -= np.interp(T0, _CT, _XM)
def cam_D(t): return D0 * math.exp(float(np.interp(t, _CT, _LD)))
def man_x(t): return XM0 + float(np.interp(t, _CT, _XM))
def cam_X(t): return (540.0 - man_x(t)) * cam_D(t) / F
def cam_K(t):
    return lerp(KH0, KH1, cam_curve(t, T_PULL + 0.1, T_PULL_D + 0.5, 0.38))

_CC = {}
def cam3(t):
    c = _CC.get(t)
    if c is None:
        D = cam_D(t)
        c = (cam_X(t), cam_K(t) * D, -D)
        if len(_CC) > 64: _CC.clear()
        _CC[t] = c
    return c

def proj(X, Y, Z, c):
    Zr = Z - c[2]
    s = F / Zr
    return VPX + s * (X - c[0]), VPY + s * (c[1] - Y), s, Zr

ZF0, LF = 5.0, 30.0
def trans(Zr): return math.exp(-max(0.0, Zr - ZF0) / LF)
def trans_light(Zr): return math.exp(-max(0.0, Zr - ZF0) / 80.0)

def cam_report(t):
    """check_events için: ana düzlemin (adam) eşdeğer kamerası"""
    c = cam3(t); return (c[0] * 100.0, 960.0, 4.0 / -c[2])

# ------------------------------------------------------------------ yerel çizim yardımcıları
QO = 2 ** -0.25
_LUTS = {}
def _lut(a):
    k = int(round(a * 255))
    l = _LUTS.get(k)
    if l is None: l = _LUTS[k] = ((np.arange(256) * (k / 255.0)) + 0.5).astype(np.int32).tolist()
    return l

def _qmip(node, lvl):
    q = getattr(node, '_qm', None)
    if q is None: q = node._qm = [node.img]
    while len(q) <= lvl:
        f = QO ** len(q); b = q[0]
        q.append(b.resize((max(1, round(b.width * f)), max(1, round(b.height * f))), Image.LANCZOS))
    return q[lvl]

def qblit(canvas, img_node, Mn, a, blend=None):
    """engine.blit gibi; küçültmede çeyrek oktav mip (tane titremesin)"""
    sc = math.sqrt(abs(Mn[0, 0] * Mn[1, 1] - Mn[0, 1] * Mn[1, 0]))
    if sc < 1e-3: return
    lvl = 0
    if sc < 0.995: lvl = max(0, int(math.floor(math.log(sc) / math.log(QO) + 1e-6)))
    img = _qmip(img_node, lvl); base = img_node.img
    fx, fy = base.width / img.width, base.height / img.height
    M2 = Mn @ np.diag([fx, fy, 1.0])
    w, h = img.size
    xs = (M2[0, 0] * np.array([0, w, 0, w]) + M2[0, 1] * np.array([0, 0, h, h]) + M2[0, 2])
    ys = (M2[1, 0] * np.array([0, w, 0, w]) + M2[1, 1] * np.array([0, 0, h, h]) + M2[1, 2])
    X0, Y0 = max(0, int(math.floor(xs.min())) - 1), max(0, int(math.floor(ys.min())) - 1)
    X1, Y1 = min(W, int(math.ceil(xs.max())) + 1), min(H, int(math.ceil(ys.max())) + 1)
    if X1 <= X0 or Y1 <= Y0: return
    Mi = np.linalg.inv(mT(-X0, -Y0) @ M2)
    out = img.transform((X1 - X0, Y1 - Y0), Image.AFFINE, (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2]),
                        resample=Image.BICUBIC)
    if a < 0.999:
        r_, g_, b_, al = out.split()
        al = al.point(_lut(a))
        out = Image.merge('RGBA', (r_, g_, b_, al))
    if blend == 'add':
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
    if node.img is not None: qblit(canvas, node, Mn, a, node.blend)
    for c_ in node.children: qdraw(canvas, c_, Mn, t, a)

class Spr:
    """paylaşılan mip önbellekli görüntü"""
    def __init__(self, img, anchor=None):
        self.img = img; self.anchor = anchor if anchor is not None else (img.width / 2, img.height)
    def draw(self, canvas, M, a=1.0, blend=None):
        if a > 0.002: qblit(canvas, self, M @ mT(-self.anchor[0], -self.anchor[1]), a, blend)

def sil_img(img, color=None):
    """aynı biçimin sis rengindeki silueti"""
    a = to_arr(img); out = np.zeros_like(a); out[..., :3] = FOG if color is None else col(color); out[..., 3] = a[..., 3]
    return rgba_img(out)

def rim_light(arr, color, width=3.0, dens=0.75, seed=7, dirx=1.0, diry=-0.6):
    A = arr[..., 3]; h, w = A.shape
    Mx = np.float32([[1, 0, -dirx * width], [0, 1, -diry * width]])
    sh = cv2.warpAffine(A, Mx, (w, h), borderValue=0)
    band = cv2.GaussianBlur(np.clip(A - sh, 0, 1), (0, 0), 0.6)
    m = (noise_raw(h, w, seed % 4, seed) < band * dens) & (A > 0.5)
    out = arr.copy(); out[m, :3] = col(color)
    return out

def multi_cached(names, prefix, builder):
    """birden çok PNG + meta.json; hepsi varsa diskten"""
    pj = os.path.join(lib.ASSET_DIR, prefix + '_meta.json')
    ps = [os.path.join(lib.ASSET_DIR, f'{prefix}_{n}.png') for n in names]
    if os.path.exists(pj) and all(os.path.exists(p) for p in ps):
        meta = json.load(open(pj))
        return {n: Image.open(p).copy() for n, p in zip(names, ps)}, meta
    imgs, meta = builder()
    for n, p in zip(names, ps): imgs[n].save(p)
    json.dump(meta, open(pj, 'w'))
    return imgs, meta

# ------------------------------------------------------------------ figür: KANONİK (figure.build_parts; BRIEF 3. tur A) + alaca renk notu
# Biçim, oran ve renk figure.py'nin aynısıdır (üst kol 62, ön kol 50, el yenin ARKASINDA, sakal/bıyık/ağız, yen ağzı, kuşak, arkada
# iki çıplak ayak tabanı). Burada yalnız sahnenin ışığı eklenir: sağ üstten gül tonlu kenar ışığı (build_parts rim) ve alaca tonu (dusk).
# Oturuş gövdesi kuşağın üst kenarından ikiye ayrılır: kucak (kuşak dahil, sabit) ve gövde (kuşak üstünde döner: eğilme, nefes).
import figure as FIG
KF = 1.5
FIG_U = PXM / 1.5                # figure.py birimi / metre (C'de figür 1.5x)
L_UP, L_FORE = FIG.UARM_L, FIG.FARM_L            # 62, 50
SIT_ANC = (85.0, 288.0)                           # sitbody yerelinde kök (diz-kalça tabanı)
TP = (86.0, 120.0)                                # gövdenin dönme merkezi (kuşak üst kenarının ortası)
HIP = np.array([TP[0] - SIT_ANC[0], TP[1] - SIT_ANC[1]])                   # (1, -168)
SH_LOC = np.array([FIG.SHOULDER[0] - TP[0], FIG.SHOULDER[1] - TP[1]])     # dönme merkezinden omuza
FIG_NAMES = ['head', 'lap', 'torso', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid']
_DF = 1 - 0.85 + 0.85 * np.array([0.80, 0.74, 0.97], np.float32)          # dusk(0.85) çarpanı (kenar ışığı alacada gül kalsın)

def _parts_canon(k=KF):
    rim_skin = np.clip(mix('peach', 'rose', 0.35) / _DF, 0, 1)
    rim_cloth = np.clip(mix('rose', 'peach', 0.45) / _DF, 0, 1)
    CP = FIG.build_parts(k=k, rim=(rim_skin, rim_cloth))
    P_ = {}
    for n in ('head', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'lid'):
        P_[n] = (to_arr(CP[n][0].convert('RGBA')), tuple(CP[n][1]))
    full = to_arr(CP['sitbody'][0].convert('RGBA'))
    h, w = full.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    belt_top = 122.0 - 4.0 * (xx - 40.0) / 92.0
    lap_m = smooth(-0.6, 0.6, yy - belt_top)                       # kucak: kuşak ve altı
    ext = 10.0 + 22.0 * np.clip((xx - 40.0) / 92.0, 0, 1)          # gövde kuşağın altına uzanır (dönünce dikişte boşluk kalmaz)
    tor_m = 1 - smooth(-0.6, 0.6, yy - belt_top - ext)
    lap = full.copy(); lap[..., 3] *= lap_m
    tor = full.copy(); tor[..., 3] *= tor_m
    P_['lap'] = (lap, (SIT_ANC[0] * k, SIT_ANC[1] * k))
    P_['torso'] = (tor, (TP[0] * k, TP[1] * k))
    for n_ in list(P_):
        a, anc = P_[n_]
        P_[n_] = (rgba_img(dusk(a, 0.85)), anc)
    return P_

_PH = None
def parts_hi():
    global _PH
    if _PH is None:
        def b():
            P_ = _parts_canon()
            return {n: P_[n][0] for n in FIG_NAMES}, {n: list(map(float, P_[n][1])) for n in FIG_NAMES}
        imgs, meta = multi_cached(FIG_NAMES, 'g_fig2', b)
        _PH = {n: (imgs[n], tuple(meta[n])) for n in FIG_NAMES}
    return _PH

# iskelet (figure.py birimi; kök = diz-kalça tabanı). Gövde TP etrafında döner.
def _rot(v, a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
def shoulder_pt(lean, breath=1.0):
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
def arm_angles(lean, br, wrist):
    """bilek hedefi (kök koordinatı) -> (omuz, dirsek) yerel açıları"""
    a1, a2 = ik2(shoulder_pt(lean, br), wrist)
    return a1 - lean, a2 - a1

# göğüsteki iman/muhabbet ışığı: F1, F2, G ORTAK tanım (shot_f2._heart_glow ile birebir): dolu, yumuşak krem çekirdek + seyrek, düşük
# kontrastlı krem/şeftali tane; ışınsız, parıltısız, başa ulaşmaz. "muhabbet"te aynı biçim ve desen sıcak güle döner (yalnız renk).
HEART = (111.0, 84.0)
HEART_FIG_H = 438.0
def _heart_glow(c0='cream', c1='peach', k=KF, body=False):
    """body: gül hâli büyürken tane kolun arkasına ve havaya serpilmesin (yalnız göğüste kalır; yumuşak çekirdek aynı)"""
    R = 0.11 * HEART_FIG_H * k
    n = int(R * 2.4 + 8)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2) / R
    dens = np.exp(-(d / 0.5) ** 2) * 0.45 * smooth(1.0, 0.72, d)
    if body: dens = dens * smooth(-0.55, -0.15, (xx - n / 2) / R) * smooth(0.62, 0.34, d)
    g = (noise_raw(n, n, 1, 2500) < dens).astype(np.float32)
    pe = noise_raw(n, n, 2, 2600) < 0.5
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = np.where(pe[..., None], mix(c0, c1, 0.55), mix(c0, c1, 0.15))
    out[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.8) * 0.7
    soft = np.zeros((n, n, 4), np.float32); soft[..., :3] = mix(c0, c1, 0.32)
    soft[..., 3] = (0.6 * np.exp(-(d / 0.36) ** 2) + 0.26 * np.exp(-(d / 0.68) ** 2)) * smooth(1.02, 0.7, d)
    if body: soft[..., 3] = np.minimum(0.92, soft[..., 3] * 1.12) * (0.35 + 0.65 * smooth(-0.62, -0.2, (xx - n / 2) / R))
    return rgba_img(out), rgba_img(soft)

BLINKS = [82.05, 85.35, 88.05, 90.95]
def love_w(t): return ease((t - T_LOVE) / T_LOVE_D)

def kneel_figure(pose_fn, k=KF):
    """diz çökmüş adam (profil, sağa bakar). kök = diz-kalça tabanı; figür birimi x KF piksel.
    Sıra: uzak kol, gövde(+baş), kucak, göğüs ışığı (gövde ile yakın kol arasında), yakın kol, kolun üstüne düşen hafif ışık."""
    P_ = parts_hi()
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    timg, tanc = P_['torso']
    br = lambda t: pose_fn(t).get('breath', 1.0)
    hipk = (HIP[0] * k, HIP[1] * k)
    def tnode(img=None, kids=None, **kw):
        return Node(img, anchor=tanc, pos=hipk, rot=g('lean'), sy=br, children=kids or [], **kw)
    def arm(nm, ks, ke, kw):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]; h_img, h_anc = P_['hand_' + nm]
        wrist = (FIG.WRIST[0] * k - f_anc[0], FIG.WRIST[1] * k - f_anc[1])           # dirsekten bileğe (ön kol yerelinde)
        hand = Node(h_img, anchor=h_anc, pos=wrist, rot=g(kw))
        sleeve = Node(f_img, anchor=f_anc, pos=(0, 0))
        fa = Node(None, pos=(FIG.ELBOW[0] * k, FIG.ELBOW[1] * k), rot=g(ke), children=[hand, sleeve])   # el yenin ARKASINDA
        return Node(u_img, anchor=u_anc, pos=(FIG.SHOULDER[0] * k, FIG.SHOULDER[1] * k), rot=g(ks), children=[fa])
    himg, hanc = P_['head']; lid, lanc = P_['lid']
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head',
                children=[Node(lid, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))])
    limg, lanc2 = P_['lap']
    lap = Node(limg, anchor=lanc2, pos=(0, 0))
    far = tnode(None, [arm('far', 'sh_f', 'el_f', 'wr_f')])
    torso = tnode(timg, [head])
    near = tnode(None, [arm('near', 'sh_n', 'el_n', 'wr_n')])
    gc = cached('g_glow3_c', lambda: _heart_glow()[0]); sc_ = cached('g_glowsoft3_c', lambda: _heart_glow()[1])
    ROSE = (mix('g_rosel', 'cream', 0.14), mix('g_rosel', 'rose', 0.35))
    gr = cached('g_glow3_r', lambda: _heart_glow(*ROSE, body=True)[0]); sr = cached('g_glowsoft3_r', lambda: _heart_glow(*ROSE, body=True)[1])
    def gscale(t):
        grow = 1.0 + 0.26 * love_w(t)
        return grow * (1.0 + 0.035 * math.sin(2 * math.pi * (t - T0) / 3.6))       # nefesle yavaş nabız (<=%5)
    hp = (HEART[0] * k, HEART[1] * k)
    def gn(img, alpha, blend=None):
        return Node(img, anchor=(img.width / 2, img.height / 2), pos=hp, scale=gscale, alpha=alpha, blend=blend)
    light = tnode(None, [gn(sc_, lambda t: 1 - 0.7 * love_w(t)), gn(gc, lambda t: 1 - love_w(t)), gn(sr, love_w), gn(gr, love_w)])
    # kolun üstüne düşen ışık: yalnız yumuşak, düşük (yen ışığı alır; tane yok)
    spill = tnode(None, [gn(sc_, lambda t: 0.2 * (1 - love_w(t))), gn(sr, lambda t: 0.2 * love_w(t))])
    return Node(None, children=[far, torso, lap, light, near, spill], name='man')

# dinlenme: eller uyluk üstünde (kanonik kısa kollarla uyluğun kalçaya yakın üçte birinde), gövde sofraya doğru çok hafif eğik
LEAN0 = 4.0
WRIST_N = np.array([34.0, -131.0])        # yakın bilek (kök koordinatı): kalçanın önünde uyluk üstü; el uyluğa yatar
WRIST_F = np.array([27.0, -133.0])        # uzak bilek: yakın uyluğun arkasında, biraz geride
WR_N, WR_F = -40.0, -38.0                 # el uyluk boyunca öne yatar (bilek bükük, avuç uylukta)
def pose(t):
    p = {}
    ph = 2 * math.pi * (t - T0) / 3.6
    br = 1 + 0.007 * math.sin(ph)
    lw = love_w(t)
    lean = LEAN0 + 0.7 * math.sin(2 * math.pi * (t - T0) / 7.1 + 0.4) - 1.2 * lw
    p['breath'] = br; p['lean'] = lean
    # muhabbet: başını hafifçe kaldırır; sonra sofraya, uzanan sıralara bakar gibi sakin
    p['head'] = 6.0 + 1.0 * math.sin(2 * math.pi * (t - T0) / 5.3 + 1.0) - 3.5 * lw - 0.2 * (lean - LEAN0)
    p['sh_n'], p['el_n'] = arm_angles(lean, br, WRIST_N)
    p['sh_f'], p['el_f'] = arm_angles(lean, br, WRIST_F)
    p['wr_n'], p['wr_f'] = WR_N, WR_F
    return p

# ------------------------------------------------------------------ C'nin sinisi ve yiyecekleri (C dünyası pikseli; biçim C ile aynı)
SINI_C = (1022.0, 846.0)
SINI_RX = 206.0
SINI_H = 150.0                         # tabla üstü ile yer arası (C dünyası px; düşey kısalmaz)
SINI_PAD = 240.0                       # tuvalin tabla arka kenarının üstündeki payı: ibriğin boynu/kapağı, narların tacı kesilmesin

def sini_pt(u, v, asp):
    ry = SINI_RX * asp
    return (SINI_C[0] + u * (SINI_RX - 18), SINI_C[1] + v * (ry - 5 * asp / 0.204))

def _sini(asp_top, asp_leg):
    """alçak, yuvarlak ahşap sini (C ile aynı biçim): kalın tabla, etek ve dört kısa torna ayak; asp: perspektif basıklığı"""
    cx, cyt = SINI_C; rx = SINI_RX; ry = rx * asp_top; q = asp_top / 0.204
    gy = cyt + SINI_H; lr = 146; lry = lr * asp_leg
    X0, Y0 = cx - rx - 10, cyt - ry - SINI_PAD
    w, h = int(2 * rx + 20), int(gy + lry + 24 - Y0)
    s = Sheet(w, h)
    def ell(c, a, b, n=96, lo=0, hi=2 * math.pi):
        return [(c[0] - X0 + a * math.cos(t), c[1] - Y0 + b * math.sin(t)) for t in np.linspace(lo, hi, n)]
    def xtone(c0, sp, lo=0.0, hi=1.0):
        def f(A, xa, ya):
            hh, ww = A.shape
            xx = np.arange(ww, dtype=np.float32)[None, :] + xa + X0
            return np.clip(lo + (hi - lo) * (0.5 + (xx - c0) / sp), 0, 1) * np.ones_like(A)
        return f
    apron_y = cyt + 20; apron_h = 19; arx, ary = rx - 26, ry - 5 * q
    def leg(th, back):
        lx = cx + lr * math.cos(th); fy = gy + lry * math.sin(th)
        top = apron_y + apron_h + ary * math.sin(th) - 6
        L = fy - top
        if L < 8: return
        prof = [(0.0, 16), (0.18, 16), (0.23, 12.5), (0.38, 19), (0.54, 19.5), (0.7, 13.5), (0.84, 11), (0.94, 12.5), (1.0, 10.5)]
        left = [(lx - wd, top + u * L) for u, wd in prof]; right = [(lx + wd, top + u * L) for u, wd in prof][::-1]
        pts = [(x - X0, y - Y0) for x, y in left + right]
        if back:
            s.shape(poly(pts), 'wood', tone=xtone(lx, 30, 0.1, 0.55), sh='wood2', sh2='deep', sh_rng=(0.2, 0.8), sh2_rng=(0.6, 1), seed=200)
        else:
            s.shape(poly(pts), 'g_honey', tone=xtone(lx, 30, 0.05, 1.0), sh='wood', sh2='wood2', hi='sand', sh_rng=(0.3, 0.9),
                    sh2_rng=(0.78, 1), hi_rng=(0.85, 1), hi_amt=0.6, seed=201)
            for u in (0.2, 0.9):
                yy_ = top + u * L
                s.shape(poly([(lx - 16 - X0, yy_ - 1.8 - Y0), (lx + 16 - X0, yy_ - 1.8 - Y0), (lx + 16 - X0, yy_ + 1.8 - Y0), (lx - 16 - X0, yy_ + 1.8 - Y0)]),
                        'wood2', tone=None, sh='deep', sh_rng=(0.4, 1), seed=202)
    for th in (math.radians(245), math.radians(335)): leg(th, True)
    apron = ell((cx, apron_y + apron_h), arx, ary, 70, 0, math.pi) + list(reversed(ell((cx, apron_y), arx, ary, 70, 0, math.pi)))
    s.shape(poly(apron), 'wood', tone=xtone(cx, 2 * arx, 0.1, 0.95), sh='wood2', sh2='deep', hi='g_honey', sh_rng=(0.3, 0.9),
            sh2_rng=(0.75, 1), hi_rng=(0.8, 1), hi_amt=0.5, seed=203)
    for th in (math.radians(155), math.radians(65)): leg(th, False)
    band = ell((cx, cyt + 20), rx, ry, 80, 0, math.pi) + list(reversed(ell((cx, cyt), rx, ry, 80, 0, math.pi)))
    s.shape(poly(band), 'wood', tone=xtone(cx, 2 * rx, 0.08, 1.0), sh='wood2', sh2='deep', hi='g_honey', sh_rng=(0.3, 0.92),
            sh2_rng=(0.8, 1), hi_rng=(0.8, 1), hi_amt=0.55, seed=204)
    lip = ell((cx, cyt + 20), rx, ry, 80, 0.15, math.pi - 0.15) + list(reversed(ell((cx, cyt + 17), rx, ry, 80, 0.15, math.pi - 0.15)))
    s.shape(poly(lip), 'wood2', tone=None, sh='deep', sh_rng=(0, 1), gamma=1.8, seed=205)
    def top_tone(A, xa, ya):
        hh, ww = A.shape
        xx = np.arange(ww, dtype=np.float32)[None, :] + xa + X0
        yy = np.arange(hh, dtype=np.float32)[:, None] + ya + Y0
        return np.clip(0.68 + 0.3 * (xx - cx) / rx - 0.15 * (yy - cyt) / ry, 0, 1) * np.ones_like(A)
    s.shape(poly(ell((cx, cyt), rx, ry)), 'g_honey', tone=top_tone, sh='wood', hi='sand', sh_rng=(0.4, 1.0), hi_rng=(0.85, 1), hi_amt=0.6, seed=206)
    s.shape(poly(ell((cx, cyt + 2 * q), rx - 15, ry - 4.5 * q)), 'wood', tone=top_tone, sh='wood2', sh_rng=(0.3, 1.0), seed=207)
    s.shape(poly(ell((cx, cyt + 4.5 * q), rx - 16, ry - 5 * q)), 'g_honey', tone=lambda A, xa, ya: top_tone(A, xa, ya) * 0.92, sh='wood', hi='sand',
            sh_rng=(0.35, 1.0), hi_rng=(0.88, 1), hi_amt=0.35, seed=208)
    for k_, sc in enumerate((0.72, 0.5, 0.3)):
        ring_o = ell((cx + 6, cyt + 5 * q), (rx - 16) * sc, (ry - 5 * q) * sc)
        ring_i = ell((cx + 6, cyt + 5 * q), (rx - 16) * sc - 2.2, (ry - 5 * q) * sc - 0.6 * q)
        A1 = mask_from(poly(ring_o), h, w) - mask_from(poly(ring_i), h, w)
        m = (noise_raw(h, w, k_) < 0.55).astype(np.float32)
        lay = np.zeros((h, w, 4), np.float32); lay[..., :3] = C['wood']; lay[..., 3] = np.clip(A1, 0, 1) * m * 0.5
        over(s.a, lay, 0, 0)
    return s.a, (cx - X0, gy - Y0)          # çapa: yer elipsinin merkezi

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

def _bread():
    w, h = 150, 74; s = Sheet(w, h); cx, by = 75, 62
    body = path([((14, by), (8, by - 18), (24, by - 40), (60, by - 44)), ((60, by - 44), (100, by - 48), (138, by - 34), (138, by - 12)),
                 ((138, by - 12), (138, by - 2), (128, by + 4), (110, by + 5)), ((110, by + 5), (80, by + 8), (40, by + 8), (14, by))])
    s.shape(poly(body), 'bread', sh='wood', sh2='wood2', hi='sand', sh_rng=(0.3, 0.9), sh2_rng=(0.75, 1), hi_rng=(0.8, 1), hi_amt=0.7,
            seed=111, tk=dict(r=18, vert=0.35))
    for i, x in enumerate((44, 72, 100)):
        s.shape(poly(path([((x - 10, by - 30 - i), (x - 2, by - 42 - i * 0.5), (x + 8, by - 44), (x + 14, by - 40)),
                           ((x + 14, by - 40), (x + 6, by - 36), (x - 2, by - 32), (x - 10, by - 30 - i))])),
                'sand', tone=None, sh='bread', sh_rng=(0.0, 1.0), gamma=1.8, seed=112)
    return s.a, (cx, by + 4)

def _bowl():
    w, h = 130, 118; s = Sheet(w, h); cx, rim = 62, 70
    s.shape(ellipse(cx + 4, rim + 34, 40, 7), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=120)
    def pomegranate(x, y, r, seed):
        s.shape(ellipse(x, y, r, r * 0.95), 'coral', sh='g_madder', sh2='plum', hi='cream', sh_rng=(0.3, 0.9), sh2_rng=(0.7, 1), hi_rng=(0.85, 1),
                hi_amt=0.75, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - 6, y - r + 3), (x - 7, y - r - 6), (x - 3, y - r - 3), (x, y - r - 8), (x + 3, y - r - 3), (x + 7, y - r - 6), (x + 6, y - r + 3)]),
                'g_madder', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=seed + 1)
    pomegranate(cx - 14, rim - 12, 20, 121)
    pomegranate(cx + 12, rim - 6, 22, 123)
    s.shape(ellipse(cx, rim, 44, 11), 'petrol', tone=None, sh='deep', sh_rng=(0, 1), gamma=1.5, seed=124)
    pomegranate(cx - 2, rim - 2, 16, 125)
    for i, (gx, gy) in enumerate([(cx + 36, rim - 2), (cx + 44, rim + 2), (cx + 30, rim + 6), (cx + 40, rim + 10), (cx + 48, rim + 10),
                                  (cx + 34, rim + 15), (cx + 44, rim + 18), (cx + 38, rim + 24), (cx + 46, rim + 27), (cx + 42, rim + 33)]):
        s.shape(ellipse(gx, gy, 6.2, 6.6), 'lav', sh='plum', sh2='indigo', hi='ivory', sh_rng=(0.2, 0.85), hi_rng=(0.9, 1), hi_amt=0.9,
                seed=126 + i % 3, tk=dict(r=4))
    s.shape(poly([(cx + 38, rim - 8), (cx + 46, rim - 14), (cx + 48, rim - 12), (cx + 41, rim - 5)]), 'leaf2', tone=None)
    body = [(cx + 44 * math.cos(a), rim + 30 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    body = [(cx + 44, rim)] + body + [(cx - 44, rim)]
    s.shape(poly(body), 'teal', sh='petrol', sh2='deep', hi='sky', sh_rng=(0.3, 0.9), hi_rng=(0.85, 1), hi_amt=0.6, seed=127, tk=dict(r=14))
    s.shape(poly([(cx - 16, rim + 28), (cx + 16, rim + 28), (cx + 14, rim + 34), (cx - 14, rim + 34)]), 'petrol', tone=None, sh='deep', seed=128)
    arc_o = [(cx + 44 * math.cos(a), rim + 11 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    arc_i = [(cx + 41 * math.cos(a), rim + 1 + 9 * math.sin(a)) for a in np.linspace(math.pi, 0, 40)]
    s.shape(poly(arc_o + arc_i), 'cream', tone=None, sh='sand', sh_rng=(0, 1), gamma=2, seed=129)
    for i, (gx, gy) in enumerate([(cx + 40, rim + 14), (cx + 47, rim + 20), (cx + 42, rim + 26), (cx + 48, rim + 31), (cx + 44, rim + 37)]):
        s.shape(ellipse(gx, gy, 6.2, 6.6), 'lav', sh='plum', sh2='indigo', hi='ivory', sh_rng=(0.2, 0.85), hi_rng=(0.9, 1), hi_amt=0.9,
                seed=130 + i % 3, tk=dict(r=4))
    return s.a, (cx, rim + 34)

def _ibrik():
    w, h = 150, 170; s = Sheet(w, h); cx, by = 64, 160
    s.shape(ellipse(cx + 6, by, 34, 6), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=140)
    s.shape(poly(path([((cx - 20, by - 112), (cx - 56, by - 118), (cx - 60, by - 70), (cx - 30, by - 52)),
                       ((cx - 30, by - 52), (cx - 34, by - 60), (cx - 50, by - 76), (cx - 46, by - 100)),
                       ((cx - 46, by - 100), (cx - 42, by - 110), (cx - 30, by - 106), (cx - 20, by - 104))])),
            'g_brass', tone=None, sh='wood', sh_rng=(0.0, 1.0), gamma=1.4, seed=141)
    s.shape(poly(path([((cx + 22, by - 40), (cx + 50, by - 54), (cx + 64, by - 96), (cx + 82, by - 118)),
                       ((cx + 82, by - 118), (cx + 86, by - 116), (cx + 88, by - 112), (cx + 86, by - 110)),
                       ((cx + 86, by - 110), (cx + 72, by - 90), (cx + 60, by - 52), (cx + 26, by - 28))])),
            'g_brass', tk=dict(r=5), sh='wood', hi='cream', sh_rng=(0.4, 1.0), hi_rng=(0.8, 1), hi_amt=0.6, seed=142)
    body = path([((cx - 6, by - 2), (cx - 34, by - 4), (cx - 40, by - 34), (cx - 34, by - 56)),
                 ((cx - 34, by - 56), (cx - 26, by - 76), (cx - 12, by - 86), (cx - 11, by - 108)),
                 ((cx - 11, by - 108), (cx - 4, by - 110), (cx + 4, by - 110), (cx + 11, by - 108)),
                 ((cx + 11, by - 108), (cx + 12, by - 86), (cx + 26, by - 76), (cx + 34, by - 56)),
                 ((cx + 34, by - 56), (cx + 40, by - 34), (cx + 34, by - 4), (cx + 6, by - 2))])
    s.shape(poly(body), 'g_brass', sh='wood', sh2='wood2', hi='cream', sh_rng=(0.35, 0.95), sh2_rng=(0.8, 1), hi_rng=(0.8, 1), hi_amt=0.8,
            seed=143, tk=dict(r=16))
    s.shape(poly([(cx - 13, by - 104), (cx + 13, by - 104), (cx + 14, by - 98), (cx - 14, by - 98)]), 'wood', tone=None, sh='wood2', seed=144)
    s.shape(poly([(cx - 22, by - 6), (cx + 22, by - 6), (cx + 26, by), (cx - 26, by)]), 'wood', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=145)
    s.shape(poly(path([((cx - 16, by - 108), (cx - 14, by - 126), (cx + 14, by - 126), (cx + 16, by - 108))])), 'g_brass', sh='wood', hi='cream',
            hi_amt=0.6, seed=146, tk=dict(r=8))
    s.shape(ellipse(cx, by - 130, 5, 6), 'g_brass', sh='wood', hi='cream', hi_amt=0.8, seed=147, tk=dict(r=3))
    s.shape(poly(path([((cx - 39, by - 40), (cx - 20, by - 44), (cx + 20, by - 44), (cx + 39, by - 40)),
                       ((cx + 39, by - 36), (cx + 20, by - 40), (cx - 20, by - 40), (cx - 39, by - 36))])), 'wood', tone=None, sh='wood2',
            sh_rng=(0, 1), gamma=1.6, seed=148)
    return s.a, (cx, by)

def _plate():
    w, h = 130, 70; s = Sheet(w, h); cx, by = 62, 54
    s.shape(ellipse(cx + 4, by + 2, 50, 9), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=150)
    s.shape(ellipse(cx, by - 4, 50, 12), 'cream', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.9 + 0.1,
            sh='sand', sh2='peach', sh_rng=(0.4, 1), sh2_rng=(0.85, 1), seed=151)
    s.shape(ellipse(cx, by - 5, 44, 9.5), 'indigo', tone=None, sh='deep', sh_rng=(0, 1), gamma=2, seed=152)
    s.shape(ellipse(cx, by - 4.5, 41.5, 8.5), 'ivory', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.8 + 0.2,
            sh='sand', sh_rng=(0.45, 1), seed=153)
    for i, (x, y, a) in enumerate([(cx - 22, by - 10, -18), (cx - 8, by - 6, 8), (cx - 28, by - 3, 4), (cx + 2, by - 13, -24)]):
        s.shape(poly(leaf_poly(x, y, 26, 12, a)), 'g_date', sh='wood2', sh2='deep', hi='bread', sh_rng=(0.3, 0.9), hi_rng=(0.82, 1), hi_amt=0.85,
                seed=154 + i % 3, tk=dict(r=5))
    def fig(x, y, r, seed):
        s.shape(poly(path([((x, y - r * 1.5), (x + r * 0.4, y - r * 1.1), (x + r * 1.1, y - r * 0.6), (x + r, y)),
                           ((x + r, y), (x + r * 0.9, y + r * 0.9), (x - r * 0.9, y + r * 0.9), (x - r, y)),
                           ((x - r, y), (x - r * 1.1, y - r * 0.6), (x - r * 0.4, y - r * 1.1), (x, y - r * 1.5))])),
                'g_fig', sh='plum', sh2='deep', hi='lav', sh_rng=(0.3, 0.9), hi_rng=(0.82, 1), hi_amt=0.8, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - 1.5, y - r * 1.5), (x + 1.5, y - r * 1.5), (x + 2.5, y - r * 1.9), (x + 0.5, y - r * 1.9)]), 'leaf2', tone=None)
    fig(cx + 22, by - 10, 12, 157)
    fig(cx + 36, by - 6, 11, 158)
    s.shape(ellipse(cx + 12, by - 2, 11, 7), 'g_fig', tone=None, sh='plum', seed=159)
    s.shape(ellipse(cx + 12, by - 3, 8.5, 5), 'rose', tone=None, sh='coral', sh_rng=(0.0, 1.0), gamma=0.8, seed=160)
    s.shape(ellipse(cx + 12, by - 3, 3.5, 2), 'cream', tone=None)
    return s.a, (cx, by + 4)

def _soup():
    w, h = 110, 70; s = Sheet(w, h); cx, rim = 50, 28
    s.shape(ellipse(cx + 4, rim + 34, 36, 6), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=170)
    body = [(cx + 40 * math.cos(a), rim + 30 * math.sin(a) ** 0.85) for a in np.linspace(0, math.pi, 40)]
    s.shape(poly([(cx + 40, rim)] + body + [(cx - 40, rim)]), 'ivory', sh='sand', sh2='peach', hi='ivory', sh_rng=(0.35, 0.95), seed=171, tk=dict(r=12))
    band = [(cx + 39 * math.cos(a), rim + 12 + 14 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 30)]
    band2 = [(cx + 37 * math.cos(a), rim + 18 + 14 * math.sin(a)) for a in np.linspace(math.pi - 0.2, 0.2, 30)]
    s.shape(poly(band + band2), 'coral', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='g_madder', seed=172)
    s.shape(poly([(cx - 14, rim + 28), (cx + 14, rim + 28), (cx + 12, rim + 34), (cx - 12, rim + 34)]), 'sand', tone=None, sh='peach', seed=173)
    s.shape(ellipse(cx, rim, 40, 10 * 1.6), 'ivory', tone=None, sh='sand', sh_rng=(0, 1), gamma=2.5, seed=174)
    s.shape(ellipse(cx, rim + 1, 36, 8 * 1.6), 'g_soup', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.7 + 0.3,
            sh='coral', hi='mustard', sh_rng=(0.4, 1), hi_rng=(0.7, 1), hi_amt=0.6, seed=175)
    s.shape(poly([(cx + 10, rim - 2), (cx + 46, rim - 20), (cx + 49, rim - 17), (cx + 13, rim + 1)]), 'g_honey', tone=None, sh='wood', sh_rng=(0.3, 1), seed=176)
    return s.a, (cx, rim + 34)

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
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = mix('ivory', 'lav', 0.25)
    out[..., 3] = A * (noise_raw(h, w, seed % 4, seed) < dens * 0.95) * 0.62
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.6)
    return rgba_img(out)

FOODS = [('bread', _bread, (-0.6, 0.25)), ('bowl', _bowl, (-0.2, -0.5)), ('ibrik', _ibrik, (0.56, -0.62)),
         ('plate', _plate, (0.62, 0.3)), ('soup', _soup, (0.16, 0.38))]
_FOOD = {}
def food_arr(nm):
    if nm not in _FOOD:
        fn = dict((n, f) for n, f, _ in FOODS)[nm]
        _FOOD[nm] = fn()
    return _FOOD[nm]

ASP_MAN = 0.62                      # adamın sinisi: tabla basıklığı (kamera adama ~38° yukarıdan bakar)
ASP_LEG_MAN = 0.76
def man_sini():
    """adamın sinisi (yiyecekler ayrı düğüm değil, aynı resimde): resim + çapa (yer merkezi)"""
    def b():
        a, anc = _sini(ASP_MAN, ASP_LEG_MAN)
        a = a.copy()
        X0 = SINI_C[0] - SINI_RX - 10; Y0 = SINI_C[1] - SINI_RX * ASP_MAN - SINI_PAD
        order = sorted(FOODS, key=lambda f: f[2][1])
        for nm, fn, (u, v) in order:
            fa, fanc = food_arr(nm)
            x, y = sini_pt(u, v, ASP_MAN)
            over(a, fa, int(round(x - X0 - fanc[0])), int(round(y - Y0 - fanc[1])))
        a = dusk(a, 0.85)
        return rgba_img(a), dict(anc=list(anc), soup=list(sini_pt(0.16, 0.38, ASP_MAN)), x0=X0, y0=Y0)
    return cached('g_sini_man', b, meta=True)

def avenue_sini(var):
    """sıralardaki sofraların sinisi (daha alçak bakış; yiyecek dizilişi değişir). 300 px/m'ye küçültülür"""
    def b():
        asp = 0.34
        a, anc = _sini(asp, 0.5)
        a = a.copy()
        X0 = SINI_C[0] - SINI_RX - 10; Y0 = SINI_C[1] - SINI_RX * asp - SINI_PAD
        perms = [[0, 1, 2, 3, 4], [3, 2, 0, 4, 1], [1, 4, 3, 0, 2]][var]
        spots = [f[2] for f in FOODS]
        items = [(FOODS[perms[i]][0], spots[i]) for i in range(5)]
        for nm, (u, v) in sorted(items, key=lambda f: f[1][1]):
            fa, fanc = food_arr(nm)
            x, y = sini_pt(u, v, asp)
            over(a, fa, int(round(x - X0 - fanc[0])), int(round(y - Y0 - fanc[1])))
        a = dusk(a, 0.85)
        im = rgba_img(a); f = 300.0 / PXM
        im2 = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)
        return im2, dict(anc=[anc[0] * f, anc[1] * f])
    return cached(f'g_sini_av{var}', b, meta=True)

# ------------------------------------------------------------------ zemin: dünyaya bağlı taneli dokular (Z şeritleri), perspektifle örneklenir
#   (xa, xb, za, zb, çözünürlük px/m)
STRIPS = [(-2.5, 3.5, -2.9, -1.55, 460), (-2.9, 3.8, -1.55, -0.75, 900), (-4.1, 5.0, -0.75, 0.85, 700), (-5.8, 6.6, 0.85, 3.0, 340),
          (-9.0, 9.8, 3.0, 7.2, 190), (-15.2, 16.0, 7.2, 15.5, 100), (-28.4, 29.2, 15.5, 33.0, 48),
          (-58.0, 58.8, 33.0, 72.0, 22), (-246.0, 247.0, 72.0, 320.0, 6)]
OVL = 0.06                       # şerit bindirme oranı (dikiş görünmesin)

def tree_positions():
    """(X, Z, tohum, fener tarafı -1 sol / +1 sağ / 0 yok)"""
    rng = np.random.default_rng(77)
    out = []
    for li, X in enumerate(TREE_LINES):
        side = -1 if X > XA else 1                      # fener yola (içe) doğru asılır
        ax = abs(X - XA)
        zs = [1.5 + TREE_DZ * k for k in range(0, 30)]
        if ax < 3 and X < XA: zs = [-1.5] + zs              # yalnız soldaki yakın ağaç (ışık alan yüzü içe bakar)
        if ax > 10: zs = [z for z in zs if z > 6]
        for z in zs:
            if z > 92: continue
            jx = (rng.random() - 0.5) * 0.16; jz = (rng.random() - 0.5) * 0.4
            lamp = 0 if z < 0 else side
            out.append((X + jx, z + jz, int(rng.integers(0, 3)), lamp, li))
    return out

def sofra_positions():
    rng = np.random.default_rng(78)
    out = []
    for li, X in enumerate(SOFRA_LINES):
        z0 = 3.0
        for k in range(0, 30):
            z = z0 + TREE_DZ * k
            if z > 90: break
            if abs(X - XA) > 8 and z < 6: continue
            out.append((X + (rng.random() - 0.5) * 0.1, z + (rng.random() - 0.5) * 0.25, int(rng.integers(0, 3)), li))
    return out

def _ground_strip(i):
    xa, xb, za, zb, r = STRIPS[i]
    dz = (zb - za) * OVL
    za2, zb2 = za - dz, zb + dz
    w, h = int(round((xb - xa) * r)), int(round((zb2 - za2) * r))
    X = xa + (np.arange(w, dtype=np.float32)[None, :] + 0.5) / r
    Z = zb2 - (np.arange(h, dtype=np.float32)[:, None] + 0.5) / r
    Xf = X * np.ones((h, 1), np.float32); Zf = Z * np.ones((1, w), np.float32)
    # ton (S-033: ton yalnız tane yoğunluğuyla; geniş alanlar sakin): açık çimen = seyrek açık tane; ağaç sıralarının gölgesi ve
    # kameraya yakın zemin = yoğun petrol; orta yoğunluk yalnız geçişlerde. Işık sağ üstten (sağ çok hafif açık).
    t = 0.84 + 0.025 * np.sin(Xf * 0.9 + Zf * 0.37) * np.sin(Zf * 0.61 - Xf * 0.3)
    t += 0.02 * np.clip((Xf - XA) / 6.0, -1, 1)
    for xt in TREE_LINES:
        t -= 0.40 * np.exp(-((Xf - xt) / 1.25) ** 2)
    for (x, z, sd, lamp, li) in tree_positions():
        if za2 - 2 < z < zb2 + 2 and xa - 2 < x < xb + 2:
            t -= 0.2 * np.exp(-(((Xf - x + 0.35) / 0.95) ** 2 + ((Zf - z + 0.25) / 0.7) ** 2))
    # adamın çevresi: sofra ve kilimin altı hafif koyu (temas); izleyiciye doğru zemin koyulaşır (ön plan sakin, koyu)
    t -= 0.10 * np.exp(-(((Xf - 0.35) / 1.3) ** 2 + ((Zf - 0.05) / 0.9) ** 2))
    t -= 0.50 * smooth(-0.35, -1.7, Zf)
    t = np.clip(t, 0, 1)
    lay = gpaint(t, 'g_grass', 'g_grass_d', 'g_grass_dd', 'g_grass_l', 40 + i, (0.2, 0.75), (0.62, 1.0), (0.65, 1.0), 0.32)
    s = Sheet(w, h); s.a = lay

    def px(Xw, Zw): return ((Xw - xa) * r, (zb2 - Zw) * r)
    def inside(x0, x1, z0, z1): return x1 > xa and x0 < xb and z1 > za2 and z0 < zb2
    # yollar: sofra sıralarının altında çiğnenmiş kısa çimen/toprak; yandaki çimenden en çok ~8 gri seviye açık, kenarları otlu
    # (kenara doğru yoğun koyu tane). Adamın sofrasının ardından başlar.
    for li, xs in enumerate(SOFRA_LINES):
        z_start = 0.75 if li == 0 else -10
        zz0, zz1 = max(za2, z_start), zb2
        if zz1 <= zz0 or not inside(xs - 1, xs + 1, zz0, zz1): continue
        hw = 0.66
        def ptone(A, xa_, ya_, xs=xs):
            hh, ww = A.shape
            Xl = xa + (np.arange(ww, dtype=np.float32)[None, :] + xa_ + 0.5) / r
            Zl = zb2 - (np.arange(hh, dtype=np.float32)[:, None] + ya_ + 0.5) / r
            e = np.abs(Xl - xs) / hw
            return np.clip(0.8 - 0.55 * e ** 3 + 0.04 * np.sin(Zl * 2.1 + Xl * 3.0) * np.ones_like(A), 0, 1)
        x0p, y0p = px(xs - hw * 1.15, zz1); x1p, y1p = px(xs + hw * 1.15, zz0 - (0.4 * hw if li == 0 else 0.0))
        pts = []
        for zz in np.linspace(zz0, zz1, 60):
            pts.append(px(xs - hw + 0.05 * math.sin(zz * 1.3 + li), zz))
        for zz in np.linspace(zz1, zz0, 60):
            pts.append(px(xs + hw + 0.05 * math.sin(zz * 1.1 + li + 2), zz))
        if li == 0:
            pts = [px(xs + hw * math.cos(a), z_start + 0.5 * hw * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)][::-1] + pts
        A_p = mask_from(poly([(x_ - (x0p - 4), y_ - (y0p - 4)) for x_, y_ in pts]), int(y1p - y0p + 8), int(x1p - x0p + 8))
        A_p = cv2.GaussianBlur(A_p, (0, 0), max(1.0, 0.06 * r))                       # yumuşak kenar: çimene karışır
        lay_p = gpaint(ptone(A_p, x0p - 4, y0p - 4), 'g_path', 'g_path_d', 'g_grass_d', 'g_grass_l', 60 + li, (0.25, 0.9), (0.75, 1.0), (0.85, 1.0), 0.15)
        lay_p[..., 3] = A_p
        over(s.a, lay_p, int(x0p - 4), int(y0p - 4))
    if za2 < 0.9 and r >= 400:
        _ground_detail(s, Xf, Zf, r, i)
    # kilim (C'deki desen, üstten): adamın altında
    if inside(-0.5, 0.65, -0.5, 0.5):
        _paint_kilim(s, px, r)
    # sofra bezleri (C'deki bez, yerde gerçek perspektif)
    cloths = [(XS, CLOTH_Z, 0)] + [(x, z, sd) for (x, z, sd, li) in sofra_positions()]
    for (cx_, cz_, sd) in cloths:
        if inside(cx_ - 0.7, cx_ + 0.7, cz_ - 0.7, cz_ + 0.7):
            _paint_cloth(s, px, r, cx_, cz_, sd)
    # adamın ve sininin gölgeleri (ışık sağ üstten: sola-öne)
    if inside(-0.6, 1.4, -0.5, 0.6):
        _shadow_blob(s, px, r, 0.10, -0.02, 0.42, 0.20, 0.6, 'g_grass_dd')
        _shadow_blob(s, px, r, SINI_X - 0.05, SINI_Z - 0.02, 0.34, 0.27, 0.55, 'g_madder_s')
    for (x, z, sd, li) in sofra_positions():
        if inside(x - 0.6, x + 0.6, z - 0.6, z + 0.6):
            _shadow_blob(s, px, r, x - 0.05, z - 0.03, 0.33, 0.26, 0.5, 'g_madder_s')
    a = s.a
    # bindirme bölgelerinde alfa rampası
    wz = np.clip((Z[:, 0] - za2) / (2 * dz), 0, 1) if i > 0 else np.ones(h, np.float32)
    wz2 = np.clip((zb2 - Z[:, 0]) / (2 * dz), 0, 1) if i < len(STRIPS) - 1 else np.ones(h, np.float32)
    a[..., 3] = np.minimum(wz, wz2)[:, None] * np.ones((1, w), np.float32)
    return rgba_img(a)

def gpaint(t, base, sh, sh2, hi, seed, sh_rng, sh2_rng, hi_rng, hi_amt, soft=0.45):
    """S-033 tane boyaması, büyük dokular için kendi (döşenmeyen) gürültüsüyle"""
    h, w = t.shape
    rng = np.random.default_rng(seed)
    out = np.empty((h, w, 4), np.float32); out[..., :3] = col(base); out[..., 3] = 1.0
    s_ = 1 - t
    m = rng.random((h, w), dtype=np.float32) < smooth(sh_rng[0], sh_rng[1], s_); out[m, :3] = col(sh)
    m = rng.random((h, w), dtype=np.float32) < smooth(sh2_rng[0], sh2_rng[1], s_); out[m, :3] = col(sh2)
    m = rng.random((h, w), dtype=np.float32) < smooth(hi_rng[0], hi_rng[1], t) * hi_amt; out[m, :3] = col(hi)
    out[..., :3] = cv2.GaussianBlur(out[..., :3], (0, 0), soft)
    return out

class LocalSheet:
    """büyük dokunun bir kutusunda çizim: px() kutuya göre kaydırılır, sonra dokuya bindirilir"""
    def __init__(self, s, px, X0, Z0, X1, Z1, pad=6):
        x0, y0 = px(X0, Z1); x1, y1 = px(X1, Z0)
        self.ox, self.oy = int(math.floor(min(x0, x1))) - pad, int(math.floor(min(y0, y1))) - pad
        self.w = int(math.ceil(max(x0, x1))) + pad - self.ox; self.h = int(math.ceil(max(y0, y1))) + pad - self.oy
        self.sh = Sheet(self.w, self.h); self.s = s; self.px0 = px
    def px(self, X, Z):
        a, b = self.px0(X, Z); return (a - self.ox, b - self.oy)
    def done(self, k=0.85):
        self.sh.a = dusk(self.sh.a, k)
        over(self.s.a, self.sh.a, self.ox, self.oy)

def _ground_detail(s, Xf, Zf, r, i):
    """yakın zemin: birkaç kontursuz, yere yatık düz ot öbeği (3-5 yaprak yelpaze, koyu petrol, uçta seyrek açık tane) ve sofranın
    çevresine dökülmüş taç yaprakları. Düşük kontrast; dünyaya bağlı (zemin dokusunun parçası)."""
    h, w = Xf.shape
    rng = np.random.default_rng(500 + i)
    X0, Z1 = float(Xf[0, 0]), float(Zf[0, 0]); Xm, Zm = float(Xf[0, -1]), float(Zf[-1, 0])
    n = 0                                                      # düz öbekler leke gibi okundu: ön plan çayırı (build_meadow) yeterli
    dark = col('g_grass_d'); lite = mix('g_grass', 'g_grass_l', 0.55)
    for k in range(n):
        x = X0 + rng.random() * (Xm - X0); z = Zm + rng.random() * (Z1 - Zm)
        if -0.55 < x < 1.45 and -0.5 < z < 0.72: continue          # kilim ve bez
        if z > 0.2: continue
        cx, cy = (x - X0) * r, (Z1 - z) * r
        L = (0.07 + 0.06 * rng.random()) * r
        if L < 6: continue
        nb = int(rng.integers(3, 6)); base_a = rng.random() * 360
        for j in range(nb):
            a = math.radians(base_a + (j - nb / 2) * (22 + 10 * rng.random()))
            ll = L * (0.7 + 0.5 * rng.random()); wd = ll * 0.16
            ex, ey = cx + math.cos(a) * ll, cy + math.sin(a) * ll
            mx_, my_ = cx + math.cos(a) * ll * 0.5, cy + math.sin(a) * ll * 0.5
            nx, ny = -math.sin(a) * wd, math.cos(a) * wd
            pts = [(cx, cy), (mx_ + nx, my_ + ny), (ex, ey), (mx_ - nx, my_ - ny)]
            x0, y0 = int(min(p_[0] for p_ in pts)) - 2, int(min(p_[1] for p_ in pts)) - 2
            x1, y1 = int(max(p_[0] for p_ in pts)) + 3, int(max(p_[1] for p_ in pts)) + 3
            if x0 < 0 or y0 < 0 or x1 > w or y1 > h: continue
            A = mask_from(poly([(px_ - x0, py_ - y0) for px_, py_ in pts]), y1 - y0, x1 - x0)
            uu = np.hypot(np.arange(x0, x1)[None, :] - cx, np.arange(y0, y1)[:, None] - cy) / max(ll, 1)
            g = noise_raw(y1 - y0, x1 - x0, 2, x0 + 3 * k, y0 + j) < smooth(0.6, 1.0, uu) * 0.45
            reg = s.a[y0:y1, x0:x1]
            c_ = np.where(g[..., None], lite[None, None, :], dark[None, None, :])
            reg[..., :3] = reg[..., :3] * (1 - A[..., None] * 0.85) + c_ * A[..., None] * 0.85
    # dökülmüş taç yaprakları (gül, krem) bezin çevresinde
    for k in range(40):
        a = rng.random() * 6.28; rad = CLOTH_R + 0.08 + rng.random() * 0.7
        x = XS + math.cos(a) * rad; z = CLOTH_Z + math.sin(a) * rad * 0.9
        if -0.5 < x < 0.6 and -0.45 < z < 0.48: continue
        if z < CLOTH_Z - 0.15: continue                            # bezin önüne (mana bandına) düşmez
        if not (X0 < x < Xm and Zm < z < Z1): continue
        cx, cy = (x - X0) * r, (Z1 - z) * r
        rr = 0.012 * r
        if rr < 1.5: continue
        c_ = 'g_fl' if k % 3 else 'g_fl2'
        x0, y0, x1, y1 = int(cx - rr * 2), int(cy - rr * 2), int(cx + rr * 2) + 1, int(cy + rr * 2) + 1
        if x0 < 0 or y0 < 0 or x1 > w or y1 > h: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        an = rng.random() * 3.14
        u = (xx - cx) * math.cos(an) + (yy - cy) * math.sin(an); v = -(xx - cx) * math.sin(an) + (yy - cy) * math.cos(an)
        m = ((u / (rr * 1.3)) ** 2 + (v / (rr * 0.75)) ** 2) < 1
        s.a[y0:y1, x0:x1][m, :3] = dusk(np.concatenate([col(c_), [1.0]])[None, None, :], 0.9)[0, 0, :3] * 0.8

def _shadow_blob(s, px, r, x, z, rx, rz, dens, color=None):
    """temas gölgesi: altındaki yüzeyin rengini koyulaştırır (çarpmalı, hafif serin), taneli kenar. Kilimde kilimin, bezde bezin
    kendi rengi koyulaşır; çimende çimenin."""
    x0, y0 = px(x - rx * 1.3, z + rz * 1.3); x1, y1 = px(x + rx * 1.3, z - rz * 1.3)
    x0, y0 = int(max(0, x0)), int(max(0, y0)); x1, y1 = int(min(s.w, x1 + 1)), int(min(s.h, y1 + 1))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    cxp, cyp = px(x, z)
    d = ((xx - cxp) / (rx * r)) ** 2 + ((yy - cyp) / (rz * r)) ** 2
    dd = np.clip(1 - d, 0, 1) ** 0.8 * dens
    m = noise_raw(y1 - y0, x1 - x0, 3, x0 + 11 * y0) < dd
    reg = s.a[y0:y1, x0:x1]
    reg[m, :3] = reg[m, :3] * np.array([0.62, 0.62, 0.70], np.float32)

def _paint_kilim(s, px, r):
    """C'nin kilimi, üstten görünüş (aynı renk ve desen)"""
    KX0, KX1, KZ0, KZ1 = -0.40, 0.56, -0.40, 0.44
    ls = LocalSheet(s, px, KX0 - 0.08, KZ0 - 0.04, KX1 + 0.08, KZ1 + 0.04)
    px = ls.px
    def M(u, v): return px(KX0 + u * (KX1 - KX0), KZ1 - v * (KZ1 - KZ0))
    def Q(u0, v0, u1, v1): return [M(u0, v0), M(u1, v0), M(u1, v1), M(u0, v1)]
    x0, y0 = M(-0.06, -0.02); x1, y1 = M(1.06, 1.02)
    bb = (x0 - 6, y0 - 6, x1 + 6, y1 + 6)
    def tone(A, xa_, ya_):
        hh, ww = A.shape
        u = (np.arange(ww, dtype=np.float32)[None, :] + xa_ - x0) / (x1 - x0)
        v = (np.arange(hh, dtype=np.float32)[:, None] + ya_ - y0) / (y1 - y0)
        return np.clip(0.5 + 0.3 * (u - 0.5) + 0.06 * (0.5 - v), 0, 1) * np.ones_like(A)
    sub = ls.sh
    kw = dict(tone=tone, sh_rng=(0.3, 0.95), sh2_rng=(0.75, 1.0), bbox=bb)
    ar = (KZ1 - KZ0) / (KX1 - KX0)
    for i in range(17):           # saçaklar (kısa uçlarda: sol ve sağ)
        v = 0.04 + i * 0.92 / 16
        for side in (0, 1):
            ux = 0.0 if side == 0 else 1.0
            p0 = M(ux, v); d = -1 if side == 0 else 1
            L = 0.035 * r; wv = 0.004 * r
            sub.shape(poly([(p0[0], p0[1] - wv), (p0[0] + d * L, p0[1] - wv * 0.6 + (i % 2)), (p0[0] + d * L * 0.95, p0[1] + wv * 1.2 + (i % 2)), (p0[0], p0[1] + wv)]),
                      'cream', bbox=bb, tone=None, sh='sand', sh_rng=(0, 1), gamma=2.2, seed=80 + side)
    sub.shape(poly(Q(0, 0, 1, 1)), 'g_madder_s', sh='wood2', sh2='deep', seed=81, **kw)
    for (a, b, c_, sh) in ((0.035, 0.065, 'g_cream_s', 'sand'), (0.09, 0.2, 'indigo', 'deep'), (0.225, 0.25, 'g_cream_s', 'sand')):
        au, bu = a * ar, b * ar
        for (u0, v0, u1, v1) in ((au, a, 1 - au, b), (au, 1 - b, 1 - au, 1 - a), (au, a, bu, 1 - a), (1 - bu, a, 1 - au, 1 - a)):
            sub.shape(poly(Q(u0, v0, u1, v1)), c_, sh=sh, seed=82, **kw)
    for i in range(22):
        u = 0.07 + i * 0.86 / 21
        for v in (0.145, 0.855):
            cx_, cy_ = M(u, v); d6 = 0.011 * r
            sub.shape(poly([(cx_ - d6, cy_), (cx_, cy_ - d6 * 0.6), (cx_ + d6, cy_), (cx_, cy_ + d6 * 0.6)]), 'mustard', bbox=bb, tone=None, sh='wood', sh_rng=(0.3, 1), seed=83)
    for j, u in enumerate((0.3, 0.5, 0.7)):
        for (rr, c_, sh) in ((0.16, 'g_mustard_s', 'wood'), (0.115, 'indigo', 'deep'), (0.07, 'g_cream_s', 'sand'), (0.03, 'g_madder', 'wood2')):
            pts = []
            for q in range(4):
                for st in range(3):
                    f = st / 3
                    if q == 0: a_, b_ = (0, -1), (1, 0)
                    elif q == 1: a_, b_ = (1, 0), (0, 1)
                    elif q == 2: a_, b_ = (0, 1), (-1, 0)
                    else: a_, b_ = (-1, 0), (0, -1)
                    x_ = a_[0] + (b_[0] - a_[0]) * f; y_ = a_[1] + (b_[1] - a_[1]) * f
                    x2 = a_[0] + (b_[0] - a_[0]) * (f + 1 / 3)
                    pts.append(M(u + x_ * rr * 0.62, 0.5 + y_ * rr * 0.62 / ar)); pts.append(M(u + x2 * rr * 0.62, 0.5 + y_ * rr * 0.62 / ar))
            sub.shape(poly(pts), c_, sh=sh, seed=84 + j, **kw)
    ls.done()

def _paint_cloth(s, px, r, cx, cz, sd):
    """C'nin yuvarlak sofra bezi, yerde (gerçek daire): krem kenar, testere dişi, mercan zemin, hardal halka"""
    R = CLOTH_R
    x0, y0 = px(cx - R - 0.05, cz + R + 0.05); x1, y1 = px(cx + R + 0.05, cz - R - 0.05)
    if x1 - x0 < 6: return
    ls = LocalSheet(s, px, cx - R - 0.06, cz - R - 0.06, cx + R + 0.06, cz + R + 0.06)
    px = ls.px
    x0, y0 = px(cx - R - 0.05, cz + R + 0.05); x1, y1 = px(cx + R + 0.05, cz - R - 0.05)
    bb = (x0, y0, x1, y1)
    ph = 0.7 + sd * 1.3
    def E(sc, dx=0.0, dz=0.0, wav=0.002, n=200):
        return [px(cx + dx + R * sc * (1 + wav * math.sin(11 * a + ph)) * math.cos(a), cz + dz + R * sc * (1 + wav * math.sin(11 * a + ph)) * math.sin(a))
                for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    def tone(A, xa_, ya_):
        hh, ww = A.shape
        Xl = (np.arange(ww, dtype=np.float32)[None, :] + xa_ - (x0 + x1) / 2) / ((x1 - x0) / 2)
        Zl = -(np.arange(hh, dtype=np.float32)[:, None] + ya_ - (y0 + y1) / 2) / ((y1 - y0) / 2)
        return np.clip(0.74 + 0.24 * Xl + 0.08 * Zl, 0, 1) * np.ones_like(A)
    sub = ls.sh
    kw = dict(tone=tone, sh_rng=(0.3, 0.95), sh2_rng=(0.78, 1.0), bbox=bb)
    sub.shape(poly(E(1.0, -0.012, -0.014)), 'wood2', bbox=bb, tone=None, sh='deep', sh_rng=(0, 1), gamma=2, seed=90)
    sub.shape(poly(E(1.0)), 'g_cream_s', sh='sand', sh2='peach', seed=91, **kw)
    sub.shape(poly(E(0.86, wav=0.0015)), 'g_coral_s', sh='g_madder', sh2='wood2', seed=92, **kw)
    sub.shape(poly(E(0.83, wav=0.0015)), 'g_mustard_s', sh='wood', seed=93, **kw)
    sub.shape(poly(E(0.80, wav=0.0015)), 'g_coral_s', sh='g_madder', sh2='wood2', seed=94, **kw)
    n = 44
    if (x1 - x0) > 60:
        for i in range(n):
            a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 0.5) / n; am = (a0 + a1) / 2
            p = lambda a, sc: px(cx + R * sc * math.cos(a), cz + R * sc * math.sin(a))
            sub.shape(poly([p(a0, 0.875), p(a1, 0.875), p(am, 0.955)]), 'g_coral_s', sh='g_madder', seed=95, **kw)
    ls.done()

_GROUND = None
def _gnoise(i):
    xa, xb, za, zb, r = STRIPS[i]
    dz = (zb - za) * OVL
    w, h = int(round((xb - xa) * r)), int(round((zb - za + 2 * dz) * r))
    a = (np.random.default_rng(900 + i).random((h, w)) * 254).astype(np.uint8)
    # rüzgâr parıltısı yalnız çimende: kilim, sofra bezleri ve yollar maskelenir (255 = hiç)
    X = xa + (np.arange(w, dtype=np.float32)[None, :] + 0.5) / r
    Z = (zb + dz) - (np.arange(h, dtype=np.float32)[:, None] + 0.5) / r
    m = np.zeros((h, w), bool)
    m |= (X > -0.445) & (X < 0.605) & (Z > -0.41) & (Z < 0.45)
    for (cx_, cz_) in [(XS, CLOTH_Z)] + [(x, z) for (x, z, sd, li) in sofra_positions()]:
        if za - dz - 1 < cz_ < zb + dz + 1:
            m |= ((X - cx_) ** 2 + (Z - cz_) ** 2) < (CLOTH_R + 0.012) ** 2
    a[m] = 255
    return Image.fromarray(a, 'L')

def ground_levels():
    global _GROUND
    if _GROUND is None:
        _GROUND = []
        for i, (xa, xb, za, zb, r) in enumerate(STRIPS):
            im = cached(f'g_ground{i}', lambda i=i: _ground_strip(i))
            a = np.asarray(im, np.uint8)
            nz = np.asarray(cached(f'g_gnoise{i}', lambda i=i: _gnoise(i)), np.uint8)
            a = np.dstack([a, nz[:a.shape[0], :a.shape[1]]])          # 5. kanal: rüzgâr tanesi gürültüsü (dünyaya bağlı)
            lv = [a]
            while min(lv[-1].shape[:2]) > 24 and len(lv) < 9:
                lv.append(cv2.pyrDown(lv[-1]))
            dz = (zb - za) * OVL
            _GROUND.append(dict(xa=xa, za=za - dz, zb=zb + dz, r=r, lv=lv))
    return _GROUND

_XS = np.arange(W, dtype=np.float32) + 0.5
def draw_ground(out, c, t):
    """out: HxWx3 float (gök çizili). Zemin satırları: Z(y) = Zc + F*Hc/(y - VPY)"""
    Xc, Hc, Zc = c
    y0 = int(VPY) + 1
    ys = np.arange(y0, H, dtype=np.float32) + 0.5
    Zr = F * Hc / (ys - VPY)
    Z = Zc + Zr
    acc = np.zeros((H - y0, W, 3), np.float32); wsum = np.zeros((H - y0, 1), np.float32)
    for g in ground_levels():
        rows = np.nonzero((Z >= g['za']) & (Z <= g['zb']))[0]
        if len(rows) == 0: continue
        r0, r1 = rows.min(), rows.max() + 1
        Zs = Z[r0:r1]; Zrs = Zr[r0:r1]
        Xg = Xc + (_XS[None, :] - VPX) * (Zrs[:, None] / F)
        u = (Xg - g['xa']) * g['r'] - 0.5
        v = ((g['zb'] - Zs) * g['r'] - 0.5)[:, None] * np.ones((1, W), np.float32)
        # LOD: yatay ve derinlik ayak izleri (doku pikseli / ekran pikseli)
        fx = g['r'] * Zrs / F
        fz = g['r'] * Zrs * Zrs / (F * Hc)
        lod = np.log2(np.maximum(1e-3, fx ** 0.4 * fz ** 0.6))
        lod = np.clip(lod, 0, len(g['lv']) - 1.001)
        L0 = np.floor(lod).astype(np.int32); fr = (lod - L0)[:, None, None]
        col_ = np.zeros((r1 - r0, W, 5), np.float32)
        for L in np.unique(L0):
            rr = np.nonzero(L0 == L)[0]
            a0, a1 = rr.min(), rr.max() + 1
            parts = []
            for LL in (L, min(L + 1, len(g['lv']) - 1)):
                sc = 0.5 ** LL
                mx = ((u[a0:a1] + 0.5) * sc - 0.5).astype(np.float32); my = ((v[a0:a1] + 0.5) * sc - 0.5).astype(np.float32)
                parts.append(cv2.remap(g['lv'][LL], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32))
            f_ = fr[a0:a1]
            col_[a0:a1] = parts[0] * (1 - f_) + parts[1] * f_
        al = col_[..., 3:4] / 255.0
        cc = col_[..., :3]
        # rüzgâr hamlesi: eğilen otlar ışığı alır (dünyaya bağlı taneler, cephe geçtikçe görünür); uzakta ve mana bandında zayıf
        near = Zrs < 40
        if near.any():
            n1 = int(np.nonzero(near)[0].max()) + 1
            gq = (Xg[:n1] * GUST_D[0] + Zs[:n1, None] * GUST_D[1] - GUST_V * (t - T0) + GUST_OFF) % GUST_L - GUST_L / 2
            kk = np.floor((Xg[:n1] * GUST_D[0] + Zs[:n1, None] * GUST_D[1] - GUST_V * (t - T0) + GUST_OFF) / GUST_L)
            Xp, Zp = Xg[:n1], Zs[:n1, None]
            dens = gust_prof_np(gq) * 0.55 * gust_amp(t)                  # dar kuşak (ot yönünde ilerleyen cephe), leke yok
            dens *= (0.25 + 0.75 * smooth(1.6, 4.5, Zrs[:n1]))[:, None]          # kameraya çok yakın çimende hafif
            ys_ = ys[r0:r0 + n1]
            dens *= smooth(1000, 940, ys_)[:, None]                               # bant ve alt bölümde yok
            dens *= smooth(40, 22, Zrs[:n1])[:, None]
            nzc = col_[:n1, :, 4] / 255.0
            soft_ = np.maximum(0.06, 0.22 * lod[:n1])[:, None]
            aa = np.clip((dens - nzc) / soft_ + 0.5, 0, 1) * (nzc < 0.995) * (dens > 0.01)
            sheen = np.asarray(C['g_sheen'], np.float32) * 255.0
            blk = cc[:n1]
            blk += (sheen[None, None, :] - blk) * (aa[..., None] * 0.45)
        acc[r0:r1] += cc * al
        wsum[r0:r1] += al[:, :1, 0]
    acc = acc / np.maximum(wsum[:, :, None], 1e-4)
    # sis: uzaklıkla sis rengine
    Tz = np.exp(-np.maximum(0, Zr - ZF0) / LF)[:, None, None]
    acc = acc * Tz + (FOG * 255.0)[None, None, :] * (1 - Tz)
    out[y0:] = acc

# ------------------------------------------------------------------ gök (ekranda sabit: kamera dönmez), uzak tepeler, ince bulutlar
def _sky():
    """akşam alacası: yukarıda çivit-gece, ufka doğru erik ve gül; sağda (güneşin battığı yan) şeftali; ufukta sis.
    S-033: her geçişte yalnız iki komşu renk tanesi (gürültü değil, sakin geçiş)"""
    h, w = int(VPY) + 40, W
    yy = np.arange(h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :] * np.ones((h, 1), np.float32)
    y0 = VPY
    warm = [(-1e3, 'deep'), (y0 - 250, 'deep'), (y0 - 175, 'night'), (y0 - 105, mix('indigo', 'night', 0.25)), (y0 - 58, mix('indigo', 'plum', 0.45)),
            (y0 - 26, mix('plum', 'rose', 0.55)), (y0 - 6, mix('rose', 'g_mist', 0.35)), (y0 + 1e3, 'g_mist')]
    cool = [(-1e3, 'deep'), (y0 - 250, 'deep'), (y0 - 175, 'night'), (y0 - 105, mix('indigo', 'night', 0.25)), (y0 - 58, mix('indigo', 'plum', 0.3)),
            (y0 - 26, mix('plum', 'lav', 0.5)), (y0 - 6, mix('lav', 'g_mist', 0.5)), (y0 + 1e3, 'g_mist')]
    nz = noise(h, w, 20)
    ys = yy[:, 0]
    def grad(stops):
        o = np.empty((h, w, 3), np.float32)
        for i in range(len(stops) - 1):
            a, ca = stops[i]; b, cb = stops[i + 1]
            rows = (ys >= a) & (ys < b)
            if not rows.any(): continue
            f = np.clip((yy[rows] - a) / (b - a), 0, 1)
            f = f * f * (3 - 2 * f)
            m = nz[rows] < f
            blk = np.empty(f.shape + (3,), np.float32); blk[:] = col(ca); blk[m] = col(cb)
            o[rows] = blk
        return o
    gw, gc = grad(warm), grad(cool)
    wx = smooth(380, 1000, xx)                      # batı (sağ): sıcak; yolun ucu (orta): serin lavanta
    out = np.where((noise(h, w, 21) < wx)[..., None], gw, gc)
    # batı yanı (sağ): ufka yakın şeftali tanesi, gül zeminin üstünde
    glow = np.exp(-(((xx - 1080) / 270) ** 2 + ((yy - y0) / 42) ** 2)) * smooth(y0 - 70, y0 - 20, yy)
    m = noise(h, w, 24) < glow * 0.24; out[m] = mix('peach', 'rose', 0.45)
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

def _far_hills():
    w, h = W, 70
    xs = np.arange(w, dtype=np.float32)
    top = 44 - 14 * np.sin(xs / 170 + 0.8) - 9 * np.sin(xs / 61 + 2.1) - 6 * np.sin(xs / 23)
    yy = np.arange(h, dtype=np.float32)[:, None]
    A = smooth(-0.8, 0.8, yy - top[None, :]).astype(np.float32)
    t = np.clip(0.75 - (yy - top[None, :]) / 40, 0, 1) * np.ones((1, w))
    lay = grain_paint(A, mix('g_mist', 'indigo', 0.18), t=t, sh=mix('g_mist', 'indigo', 0.3), hi=None,
                      sh_rng=(0.4, 1.0), seed=27)
    # alt kenar sise karışır
    lay[..., 3] *= smooth(h, h - 22, yy) * np.ones((1, w))
    return rgba_img(lay)

def _cloud(w, h, seed):
    """akşam bulutu: üst üste binen 3–4 yassı, yatık tül; boyları ve tepeleri düzensiz, iki ucu incelerek sivrilir.
    Üstü çivit-lavanta (gece), altı ufuktan gelen gül/şeftali ışıkta; tabanı ve uçları taneyle göğe erir (düz kesik yok)"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.zeros((h, w), np.float32); T = np.zeros((h, w), np.float32)
    n = 4 if w > 420 else 3
    for j in range(n):
        if j == 0: x0, x1 = 0.02 * w, w * (0.80 + 0.12 * rng.random())            # ana gövde
        else:
            L_ = w * (0.34 + 0.30 * rng.random()); x0 = (w - L_) * min(1.0, (j - 0.7 + 0.5 * rng.random()) / (n - 1)); x1 = min(w * 0.985, x0 + L_)
        cy = h * (0.60 + (0.0 if j == 0 else (-0.17, 0.15, -0.05)[(j - 1) % 3] + 0.05 * (rng.random() - 0.5)))
        th = h * (0.30 if j == 0 else 0.17 + 0.07 * rng.random())
        u = np.clip((xx - x0) / (x1 - x0), 0, 1)
        pk = 0.36 + 0.3 * rng.random()                                         # tepe merkezden kaçık
        p, q = 1.5 * pk / 0.5, 1.5 * (1 - pk) / 0.5
        env = (np.maximum(u, 1e-6) / pk) ** p * (np.maximum(1 - u, 1e-6) / (1 - pk)) ** q
        hump = np.zeros_like(u)                                                # yumuşak, birbirine binen kabarmalar
        for _ in range(6):
            c_, s_ = rng.random(), 0.05 + 0.10 * rng.random()
            hump = np.maximum(hump, (0.55 + 0.45 * rng.random()) * np.exp(-((u - c_) / s_) ** 2))
        ph = rng.random(2) * 6.28
        top = cy - th * env * (0.62 + 0.52 * hump + 0.05 * np.sin(xx / 13.0 + ph[0]))
        bot = cy + th * 0.42 * env * (1 + 0.25 * np.sin(xx / (w * 0.07) + ph[1])) + 0.8 * env
        thick = np.maximum(bot - top, 1e-3)
        v = np.clip((yy - top) / thick, 0, 1)
        a = np.clip(np.minimum(yy - top, bot - yy) + 0.5, 0, 1) * smooth(0.8, 3.2, thick)
        dis = smooth(0.60, 1.0, v) * 0.85 + smooth(9.0, 2.0, thick) * 0.55      # taban ve uçlar taneyle erir
        a = a * (noise_raw(h, w, (seed + j) % 4, seed * 3 + j) >= dis)
        T = np.where(a > 0.5, v, T); A = np.maximum(A, a)
    warm = 0.45 + 0.55 * xx / w
    out = np.empty((h, w, 3), np.float32); out[:] = mix('indigo', 'lav', 0.36)
    out[noise_raw(h, w, 0, seed + 11) < smooth(0.50, 0.0, T) * 0.75] = mix('night', 'indigo', 0.75)
    out[noise_raw(h, w, 1, seed + 12) < smooth(0.34, 0.80, T) * 0.85 * warm] = mix('plum', 'rose', 0.55)
    out[noise_raw(h, w, 2, seed + 13) < smooth(0.62, 1.0, T) * 0.55 * warm] = mix('rose', 'peach', 0.45)
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    return rgba_img(np.dstack([out, cv2.GaussianBlur(A, (0, 0), 0.5)]))

CLOUDS = [(40, 142, 560, 78, 11, 14.0), (690, 200, 430, 60, 12, 18.0), (-110, 236, 360, 46, 13, 16.0), (-520, 200, 380, 54, 14, 15.0),
          (715, 104, 460, 66, 15, 12.0)]           # kaçış noktasının hemen üstünde bulut yok (göz ufka çekilmesin)

# ------------------------------------------------------------------ meyve ağacı (taç kümeleri, gövde), fener ışığı katmanı, meyveler
TREE_RES = 220.0                       # px / metre
TR_W, TR_H = 3.0, 3.85
def _tree(seed):
    rng = np.random.default_rng(seed)
    RT = TREE_RES
    w, h = int(TR_W * RT), int(TR_H * RT)
    cx = w / 2; gy = h - 4
    def P(x, y): return (cx + x * RT, gy - y * RT)
    s = Sheet(w, h)
    lean = (rng.random() - 0.5) * 0.16
    tw = 0.085 * (0.9 + 0.2 * rng.random())
    fy = 1.55 + 0.15 * rng.random()
    def ttone(A, xa_, ya_):
        hh, ww = A.shape
        xx = (np.arange(ww, dtype=np.float32)[None, :] + xa_ - cx) / RT
        return np.clip(0.45 + (xx - lean * 0.5) / 0.16, 0, 1) * np.ones_like(A)
    trunk = path([(P(-tw * 1.5, 0), P(-tw * 0.9, 0.25), P(-tw * 0.85 + lean * 0.4, 1.0), P(-tw * 0.7 + lean, fy)),
                  (P(-tw * 0.7 + lean, fy), P(lean - 0.02, fy + 0.08), P(lean + 0.02, fy + 0.08), P(tw * 0.7 + lean, fy)),
                  (P(tw * 0.7 + lean, fy), P(tw * 0.85 + lean * 0.4, 1.0), P(tw * 0.9, 0.25), P(tw * 1.6, 0))])
    A_tr = s.shape(poly(trunk), 'g_trunk', tone=ttone, sh='g_trunk_d', sh2='deep', hi='g_rim', sh_rng=(0.3, 0.85),
                   sh2_rng=(0.75, 1.0), hi_rng=(0.85, 1), hi_amt=0.35, seed=seed + 1)
    # dallar: çataldan taca
    limbs = []
    for k_, (dx, dy, wd) in enumerate([(-0.62, 0.62, 0.05), (0.05, 0.85, 0.05), (0.66, 0.55, 0.045)]):
        x0_, y0_ = lean, fy
        x3, y3 = lean + dx + (rng.random() - 0.5) * 0.15, fy + dy
        c1 = (x0_ + dx * 0.2, y0_ + dy * 0.45); c2 = (x0_ + dx * 0.7, y0_ + dy * 0.7)
        pts = np.array(bez(P(x0_, y0_), P(*c1), P(*c2), P(x3, y3), n=30), np.float32)
        tg = np.gradient(pts, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
        nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
        uu = np.linspace(0, 1, 30)[:, None]
        wdd = (wd * (1 - 0.6 * uu)) * RT / 2
        up_ = pts + nr * wdd; dn_ = pts - nr * wdd
        s.shape(poly([tuple(p) for p in up_] + [tuple(p) for p in dn_[::-1]]), 'g_trunk', tone=ttone, sh='g_trunk_d', sh2='deep',
                sh_rng=(0.3, 0.85), sh2_rng=(0.75, 1), seed=seed + 2 + k_)
    # taç: loblar (alttakiler önce), C'deki küme biçimi
    ccx, ccy = lean * 1.2, 2.62 + 0.08 * rng.random()
    Rx, Ry = 1.22 + 0.12 * rng.random(), 0.95 + 0.08 * rng.random()
    lobes = [(ccx, ccy, Rx * 0.82, Ry * 0.78)]
    for i in range(12):
        a = rng.random() * 2 * math.pi
        rr = (0.34 + 0.2 * rng.random())
        lobes.append((ccx + math.cos(a) * Rx * 0.55, ccy + math.sin(a) * Ry * 0.5, rr * 1.05, rr * 0.88))
    lobe_px = [(P(x, y)[0], P(x, y)[1], rx_ * RT, ry_ * RT) for (x, y, rx_, ry_) in lobes]
    whole = mask_from(many(*[ellipse(*l) for l in lobe_px]), h, w)
    tw_ = tone_auto(whole, r=Rx * RT * 0.42, vert=0.42)
    lobe_px.sort(key=lambda l: -l[1])
    for j, (bx, by, rx_, ry_) in enumerate(lobe_px):
        f = ellipse(bx, by, rx_, ry_)
        loc = tone_auto(mask_from(f, h, w), r=rx_ * 0.45)
        s.shape(f, 'g_crown', tone=(lambda A, xa_, ya_, loc=loc: np.clip(0.5 * tw_ + 0.5 * loc, 0, 1)),
                sh='g_crown_d', sh2='g_crown_dd', hi='g_rim', sh_rng=(0.22, 0.75), sh2_rng=(0.6, 0.98), hi_rng=(0.86, 1.0),
                hi_amt=0.5, seed=seed * 7 + j)
    # alt kenarda sarkan yapraklar (gölgede), sağ üst kenarda ışık alan yapraklar
    for i in range(int(Rx * 40)):
        pxx = P(ccx + (rng.random() * 2 - 1) * Rx * 0.92, 0)[0]
        colm = np.nonzero(whole[:, min(w - 1, max(0, int(pxx)))] > 0.5)[0]
        if len(colm) == 0: continue
        py = colm.max() - 3
        L = (0.09 + 0.06 * rng.random()) * RT
        ang = 75 + (rng.random() - 0.5) * 70
        base = 'g_crown_d' if rng.random() < 0.6 else 'g_crown_dd'
        s.shape(poly(leaf_poly(pxx + math.cos(math.radians(ang)) * L * 0.4, py + math.sin(math.radians(ang)) * L * 0.4, L, L * 0.42, ang)),
                base, tone=None, sh='g_crown_dd', sh_rng=(0.0, 1.0), seed=seed + i % 4, gamma=1.6)
    for i in range(int(Rx * 22)):
        a = math.radians(-85 + rng.random() * 90)
        pxx, pyy = P(ccx + math.cos(a) * Rx * 0.88, ccy - math.sin(a) * Ry * 0.86)
        if not (0 < pxx < w and 0 < pyy < h) or whole[int(pyy), int(pxx)] < 0.5: continue
        L = (0.08 + 0.05 * rng.random()) * RT; ang = math.degrees(a) + (rng.random() - 0.5) * 50
        s.shape(poly(leaf_poly(pxx, pyy, L, L * 0.42, ang)), 'g_crown', tone=lambda A, xa_, ya_: np.full_like(A, 0.9), sh='g_crown_d',
                hi='g_rim', hi_rng=(0.5, 1), hi_amt=0.55, seed=seed + 5 + i % 4)
    base = s.a.copy()
    A_all = base[..., 3]
    crown_m = np.clip(A_all - A_tr * (1 - whole), 0, 1)
    # meyve yerleri: tacın alt ve ön yarısında
    fruits = []
    tries = 0
    while len(fruits) < 9 and tries < 3000:
        tries += 1
        fx_ = ccx + (rng.random() * 2 - 1) * Rx * 0.85; fy_ = ccy + (rng.random() * 1.6 - 1.0) * Ry * 0.75
        px_, py_ = P(fx_, fy_)
        if 0 <= int(px_) < w and 0 <= int(py_) < h and whole[int(py_), int(px_)] > 0.95 and \
                all((px_ - a) ** 2 + (py_ - b) ** 2 > (0.26 * RT) ** 2 for a, b in fruits):
            fruits.append((float(px_), float(py_)))
    # fener ışığı katmanları (sol / sağ): tacın alt yüzünde ve gövdede sıcak taneler
    tone_c = tone_auto(whole, r=Rx * RT * 0.42, vert=0.42)
    lits = {}
    for side in (-1, 1):
        lx, ly = P(lean + side * 1.12, 1.82)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((xx - lx) / (0.5 * RT), (yy - ly) / (0.4 * RT))
        under = np.clip(1.0 - tone_c * 1.25, 0, 1) * 0.8 + 0.2
        dens = np.exp(-d ** 2 * 1.4) * under * (A_all > 0.5) * smooth(ly - 0.35 * RT, ly - 0.05 * RT, yy)   # yalnız fenerin hemen üstündeki alt yüz
        lay = np.zeros((h, w, 4), np.float32)
        lay[..., :3] = mix('g_ember', 'g_crown', 0.55); lay[..., 3] = np.clip(dens * 0.5, 0, 1)          # yumuşak ısınma
        m1 = noise_raw(h, w, 1, seed + 300 + side) < dens * 0.6
        lay[m1, :3] = mix('g_ember', 'g_crown', 0.35); lay[m1, 3] = np.maximum(lay[m1, 3], 0.75)
        lay[..., 3] = cv2.GaussianBlur(lay[..., 3], (0, 0), 0.6) * A_all
        lits[side] = lay
    # rüzgâr parıltısı: hamle geçerken yaprakların açık yüzü (dünyaya bağlı sabit taneler; yalnız alfası değişir)
    gsh = np.zeros((h, w, 4), np.float32)
    dens = smooth(0.2, 0.8, tone_c) * (whole > 0.5) * 0.75
    m = noise_raw(h, w, 3, seed + 400) < dens
    gsh[m, :3] = col('g_csheen'); gsh[m, 3] = 1.0
    gsh[..., 3] = cv2.GaussianBlur(gsh[..., 3], (0, 0), 0.4) * A_all
    root = (cx, gy)
    return base, lits, fruits, dict(root=[cx, gy], crown=[P(ccx, ccy)[0], P(ccx, ccy)[1], Rx * RT, Ry * RT], lean=lean), gsh

TREE_NAMES = ['base', 'litL', 'litR', 'sil', 'fruit', 'onL', 'onR', 'onLf', 'onRf', 'basef', 'gsh']
FRUIT_COLS = [('coral', 'g_madder', 'cream'), ('mustard', 'coral', 'cream'), ('rose', 'plum', 'ivory')]
def tree_assets(i):
    def b():
        base, lits, fruits, meta, gsh = _tree(101 + i * 17)
        fr = fruit_sprite(i)
        fa = to_arr(fr)
        fov = np.zeros_like(base)
        for (x, y) in fruits:
            over(fov, fa, int(round(x - fa.shape[1] / 2)), int(round(y - fa.shape[0] + 0.07 * TREE_RES)))
        meta['fruits'] = fruits
        def comp(*ls):
            a = ls[0].copy()
            for l in ls[1:]: over(a, l, 0, 0)
            return rgba_img(a)
        return dict(base=rgba_img(base), litL=rgba_img(lits[-1]), litR=rgba_img(lits[1]), sil=sil_img(rgba_img(base)),
                    fruit=rgba_img(fov), onL=comp(base, lits[-1]), onR=comp(base, lits[1]), onLf=comp(base, lits[-1], fov),
                    onRf=comp(base, lits[1], fov), basef=comp(base, fov), gsh=rgba_img(gsh)), meta
    return multi_cached(TREE_NAMES, f'g_tree{i}', b)

def fruit_sprite(i):
    def b():
        base, sh, hi = FRUIT_COLS[i]
        r = 0.068 * TREE_RES
        w_ = int(r * 2.6 + 8); h_ = int(r * 2.8 + 8)
        s = Sheet(w_, h_); cx, cy = w_ / 2, h_ - r - 4
        s.shape(ellipse(cx, cy, r, r * 0.95), base, sh=sh, hi=hi, seed=40 + i, tk=dict(r=r * 0.55), sh_rng=(0.35, 1.0), hi_amt=0.8)
        s.shape(poly([(cx - 1.2, cy - r * 0.8), (cx + 1.2, cy - r * 0.8), (cx + 2, cy - r * 1.35), (cx - 0.2, cy - r * 1.35)]), 'wood2', tone=None)
        s.shape(poly(path([((cx + 1, cy - r * 1.2), (cx + r * 0.5, cy - r * 1.7), (cx + r * 1.1, cy - r * 1.5), (cx + r * 1.2, cy - r * 1.3)),
                           ((cx + r * 1.2, cy - r * 1.3), (cx + r * 0.8, cy - r * 1.0), (cx + r * 0.3, cy - r * 1.05), (cx + 1, cy - r * 1.2))])),
                'g_crown', sh='g_crown_d', seed=41 + i, tk=dict(r=3))
        return rgba_img(dusk(s.a, 0.7))
    return cached(f'g_fruit{i}', b)

# ------------------------------------------------------------------ fener (sıradan pirinç, camlı, içinde mum; sihirli lamba değil)
LRES = 330.0                           # px / metre
def _lantern(lit):
    k = LRES / 100.0                   # 1 birim = 1 cm
    w, h = int(30 * k), int(95 * k)
    s = Sheet(w, h)
    cx, by = w / 2, h - 2 * k          # taban alt kenarı
    def P(pts): return [(cx + x * k, by - y * k) for x, y in pts]
    brass_t = lambda A, xa, ya: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1] * 0.85, 0), (A.shape[1] * 0.1, A.shape[0])) * 1.1, 0, 1)
    s.shape(poly(P([(-8, 0), (8, 0), (7, 2.2), (-7, 2.2)])), 'g_brass_d', tone=brass_t, sh='g_brass_dd', hi='g_brass', seed=401, sh_rng=(0.3, 0.9))
    gy0, gy1 = 2.2, 21.0
    faces = [(-7, -3), (-3, 3), (3, 7)]
    for i, (xa_, xb_) in enumerate(faces):
        q = P([(xa_ + 0.4, gy0), (xb_ - 0.4, gy0), (xb_ - 0.4, gy1), (xa_ + 0.4, gy1)])
        if lit:
            def tf(A, xa2, ya2, i=i):
                hh, ww = A.shape
                yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
                d = np.hypot((xx + xa2 - cx) / (6 * k), (yy + ya2 - (by - 9 * k)) / (10 * k))
                return np.clip(1.05 - d * 0.7 - (0.25 if i != 1 else 0.0), 0, 1)
            s.shape(poly(q), 'g_warm', tone=tf, sh='mustard', sh2='g_brass_d', hi='g_flame', seed=410 + i, sh_rng=(0.35, 0.95),
                    sh2_rng=(0.75, 1.0), hi_rng=(0.35, 0.9), hi_amt=0.95)
        else:
            tf = lambda A, xa2, ya2: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])), 0, 1)
            s.shape(poly(q), 'g_glass', tone=tf, sh='deep', hi='g_rim', seed=410 + i, sh_rng=(0.4, 1.0), hi_rng=(0.8, 1.0), hi_amt=0.4)
    if lit:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((xx - cx) / (3.6 * k), (yy - (by - 12 * k)) / (6.2 * k))
        inside = (np.abs(xx - cx) < 6.6 * k) & (yy > by - gy1 * k) & (yy < by - gy0 * k)
        for c_, dens, sd in (('g_ember', np.clip(1.15 - d, 0, 1) ** 1.2, 421), ('g_flame', np.clip(1 - d * 1.35, 0, 1) ** 1.1, 422)):
            m = (noise_raw(h, w, sd % 4, sd) < dens) & inside
            s.a[m, :3] = col(c_)
        s.shape(poly(P([(-1.2, 2.6), (1.2, 2.6), (1.2, 8.5), (-1.2, 8.5)])), 'ivory', tone=None, sh='cream', seed=420, sh_rng=(0.0, 1.0))
    else:
        s.shape(poly(P([(-1.2, 2.6), (1.2, 2.6), (1.2, 8.5), (-1.2, 8.5)])), 'sand', tone=None, sh='lav', seed=420, sh_rng=(0.0, 1.0))
    for x in (-7, -3, 3, 7):
        s.shape(poly(P([(x - 0.45, gy0), (x + 0.45, gy0), (x + 0.45, gy1), (x - 0.45, gy1)])), 'g_brass_dd', tone=None, sh='deep', seed=430, sh_rng=(0.0, 1.0))
    for y0_, y1_ in ((gy0 - 0.5, gy0 + 0.5), (gy1 - 0.5, gy1 + 0.7)):
        s.shape(poly(P([(-7.5, y0_), (7.5, y0_), (7.5, y1_), (-7.5, y1_)])), 'g_brass', tone=brass_t, sh='g_brass_d', hi='cream', seed=431, sh_rng=(0.2, 0.9), hi_amt=0.3)
    dome = P([(7.6 * math.cos(a), gy1 + 0.6 + 6.8 * math.sin(a) ** 0.9) for a in np.linspace(0, math.pi, 36)])
    s.shape(poly(dome), 'g_brass', tk=dict(r=3 * k), sh='g_brass_d', sh2='g_brass_dd', hi='cream', seed=440, sh_rng=(0.3, 0.95), hi_amt=0.6)
    s.shape(poly(P([(-1, gy1 + 7), (1, gy1 + 7), (0.7, gy1 + 9.5), (-0.7, gy1 + 9.5)])), 'g_brass', tone=brass_t, sh='g_brass_d', seed=445)
    ring = P([(3 * math.cos(a), gy1 + 12.2 + 2.6 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)])
    inner = P([(2 * math.cos(a), gy1 + 12.2 + 1.7 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)])
    A_r = mask_from(poly(ring), h, w) - mask_from(poly(inner), h, w)
    over(s.a, grain_paint(np.clip(A_r, 0, 1), 'g_brass', t=tone_auto(np.clip(A_r, 0, 1), r=1 * k), sh='g_brass_d', hi='cream', seed=446), 0, 0)
    # askı zinciri (taca girer)
    for j in range(19):
        yc = gy1 + 15.5 + j * 2.6
        s.shape(ellipse(cx, by - yc * k, 0.55 * k, 1.25 * k), 'g_brass_dd', tone=None)
    a = s.a
    if not lit:
        a = dusk(a, 0.9)
        a = rim_light(a, 'g_rim', width=0.8 * k, dens=0.6, seed=451, dirx=0.8, diry=-1.0)
    return rgba_img(a), (cx, by - (gy1 + 15.5 + 18 * 2.6 + 1.2) * k)   # çapa: zincirin üst ucu

def lantern_assets():
    def b():
        u, anc = _lantern(False); l, _ = _lantern(True)
        return dict(off=u, on=l, sil=sil_img(u)), dict(anc=list(anc))
    imgs, meta = multi_cached(['off', 'on', 'sil'], 'g_lamp', b)
    return imgs, meta

LAMP_BODY_Y = 1.56          # fener gövdesinin ortası (m): uzun zincirle taca asılı (ilk yanışlar güvenli alanda)

def _halo(r_px, seed=470):
    """fenerin çevresinde sıcak ışıma: sürekli, yumuşak yoğunluk düşüşü (tane yalnız dokuyu verir, dışarıda tek başına nokta kalmaz).
    Toplamalı karışımla kullanılır; doygunluk düşük. r_px = 0.33 m"""
    w = int(r_px * 2 + 6); h = w
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w / 2) / r_px, (yy - h / 2) / (r_px * 0.95))
    soft = np.exp(-(d / 0.45) ** 2) * smooth(1.0, 0.7, d)
    gr = (noise_raw(h, w, seed % 4, seed) < np.exp(-(d / 0.32) ** 2) * 0.85).astype(np.float32)
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = mix('g_warm', 'g_mist', 0.25) * 0.55
    out[..., 3] = cv2.GaussianBlur(soft * (0.55 + 0.45 * gr), (0, 0), 0.6)
    return rgba_img(out)

def _dot(r_px):
    """uzak fener: küçük, sönük sıcak nokta (çekirdek beyazı yok; sisle birlikte söner)"""
    w = int(r_px * 2 + 4); h = w
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot(xx - w / 2, yy - h / 2) / r_px
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = mix('g_warm', 'g_mist', 0.35)
    out[..., 3] = np.clip(1 - d, 0, 1) ** 1.6
    return rgba_img(out)

def _pool(seed=480):
    """yerde fener ışığı (üstten, daire): çimen tonunun ısınması. Sürekli yumuşak düşüş, S-033 dokusu için yalnız çok hafif tane;
    tek başına sarı nokta yok (toz/parıltı gibi okunmaz)."""
    R = 1.25; r = 110.0
    n = int(2 * R * r + 6)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2) / (R * r)
    out = np.zeros((n, n, 4), np.float32)
    soft = (0.62 * np.exp(-(d / 0.28) ** 2) + 0.38 * np.exp(-(d / 0.58) ** 2)) * smooth(1.0, 0.7, d)
    k = np.exp(-(d / 0.3) ** 2)[..., None]
    out[..., :3] = mix('g_grass_l', 'g_ember', 0.22) * (1 - k) + mix('g_grass_l', 'g_ember', 0.36) * k
    gr = cv2.GaussianBlur((noise_raw(n, n, seed % 4, seed) < soft).astype(np.float32), (0, 0), 0.6)
    out[..., 3] = soft * (0.40 + 0.10 * gr)
    return rgba_img(out), r

# ------------------------------------------------------------------ ön plan: gece çayırı (alaca). Tabanlar kesik değildir: her yaprak farklı
# yükseklikte, incelen bir uçla başlar ve alt ucu taneli geçişle zemine erir.
MW, MH = 300, 260
def _blade(bx, by, bh, wd, lean, curl, n=20):
    """kavisli, iki ucu incelen yaprak: (bx, by) dip, bh boy, wd en geniş yer, lean uç kayması, curl kıvrım"""
    u = np.linspace(0, 1, n)
    cx = bx + lean * (0.35 * u + 0.65 * u ** 2) + curl * np.sin(np.pi * u) * 0.5
    cy = by - bh * u * (1 - 0.10 * abs(lean) / max(bh, 1) * u)
    hw = wd * 0.5 * (0.30 + 0.70 * np.sin(np.pi * np.clip(u * 0.62 + 0.16, 0, 1))) * (1 - u ** 3.2)
    return [(float(x - h_), float(y)) for x, y, h_ in zip(cx, cy, hw)] + [(float(x + h_), float(y)) for x, y, h_ in zip(cx[::-1], cy[::-1], hw[::-1])]

def _blade_on(a, pts, by, bh, base, sh, hi, hi_amt, seed, melt=0.26):
    h, w = a.shape[:2]
    s = Sheet(w, h)
    def tf(A, x0, y0):
        yy = np.arange(A.shape[0], dtype=np.float32)[:, None] + y0
        return np.clip(0.12 + 0.88 * (by - yy) / bh, 0, 1) * np.ones_like(A)
    s.shape(poly(pts), base, tone=tf, sh=sh, sh2='g_grass_dd', hi=hi, seed=seed, sh_rng=(0.25, 0.85), sh2_rng=(0.62, 0.98), hi_rng=(0.72, 1.0), hi_amt=hi_amt)
    yy = np.arange(h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    v = (by - yy) / bh
    keep = (noise_raw(h, w, seed % 4, seed * 7 + 3) < smooth(0.0, melt, v)).astype(np.float32)
    s.a[..., 3] *= np.where(v < melt, cv2.GaussianBlur(keep, (0, 0), 0.6), 1.0)
    over(a, s.a, 0, 0)

def _ground_dark(a, cx, by, rx, ry, dens, seed):
    """öbeğin dibinde yumuşak, taneli koyuluk (zemine oturma)"""
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - by) / ry) ** 2
    m = (noise_raw(h, w, seed % 4, seed) < np.clip(1 - d, 0, 1) * dens).astype(np.float32)
    l = np.zeros((h, w, 4), np.float32); l[..., :3] = col('g_grass_dd'); l[..., 3] = cv2.GaussianBlur(m, (0, 0), 0.7) * 0.8
    over(a, l, 0, 0)

def _mtuft(seed, n=13, wide=1.0):
    """çayır ot öbeği: arkada koyu petrol, önde çimen yeşili yapraklar; uçta seyrek açık tane"""
    rng = np.random.default_rng(seed)
    w, h = MW, MH; a = np.zeros((h, w, 4), np.float32)
    _ground_dark(a, w / 2, h * 0.86, w * 0.36 * wide, h * 0.11, 0.7, seed)
    bl = []
    for i in range(n):
        f = (i + 0.5) / n * 2 - 1 + (rng.random() - 0.5) * 0.25            # -1..1 yelpaze
        back = rng.random() < 0.42
        by = h * (0.80 + 0.17 * rng.random()) - (h * 0.05 if back else 0)
        bh = h * (0.36 + 0.42 * rng.random()) * (1 - 0.35 * abs(f))
        bl.append((not back, by, w / 2 + f * w * 0.27 * wide, bh, w * (0.030 + 0.020 * rng.random()), f * w * 0.13 + (rng.random() - 0.5) * w * 0.12,
                   (rng.random() - 0.5) * w * 0.08))
    bl.sort(key=lambda b_: (b_[0], b_[1]))
    for j, (front, by, bx, bh, wd, ln, cu) in enumerate(bl):
        _blade_on(a, _blade(bx, by, bh, wd, ln, cu), by, bh, 'g_mgrass' if front else 'g_grass_d', 'g_grass_d' if front else 'g_grass_dd',
                  'g_mtip' if front else 'g_grass', 0.55 if front else 0.35, seed * 10 + j)
    return rgba_img(a)

def _mleaf(seed, n=7):
    """geniş yapraklı bitki (ref s33'teki yapraklar gibi): ortası damarlı, bir yanı ışıklı"""
    rng = np.random.default_rng(seed)
    w, h = MW, MH; a = np.zeros((h, w, 4), np.float32)
    _ground_dark(a, w / 2, h * 0.88, w * 0.33, h * 0.1, 0.8, seed)
    order = np.argsort([-abs((i + 0.5) / n * 2 - 1) for i in range(n)])
    for j, i in enumerate(order):
        f = (i + 0.5) / n * 2 - 1
        by = h * (0.86 + 0.09 * rng.random()); bh = h * (0.50 + 0.24 * rng.random()) * (1 - 0.32 * abs(f))
        wd = w * (0.085 + 0.025 * rng.random()); bx = w / 2 + f * w * 0.10; ln = f * w * 0.30; cu = f * w * 0.05
        pts = _blade(bx, by, bh, wd, ln, cu)
        _blade_on(a, pts, by, bh, 'g_grass', 'g_grass_d', 'g_mgrass', 0.35, seed * 10 + j, 0.2)
        nn = len(pts) // 2                                          # ışık alan sağ yarı + damar
        mid = [((pts[q][0] + pts[-1 - q][0]) / 2, pts[q][1]) for q in range(nn)]
        right = pts[nn:]
        _blade_on(a, mid + right, by, bh, 'g_mgrass', 'g_grass_d', 'g_mtip', 0.4, seed * 10 + j + 50, 0.24)
    return rgba_img(a)

def _lit(img, seed):
    """rüzgâr dalgasında yatan yaprağın alaca ışığını alan hâli: aynı biçim, uçlara doğru sıklaşan açık tane (yalnız çimen tonunda)"""
    a = to_arr(img); h, w = a.shape[:2]
    v = np.clip((MH * 0.88 - np.arange(h, dtype=np.float32)[:, None]) / (MH * 0.42), 0, 1) * np.ones((1, w), np.float32)
    lum = a[..., :3].mean(2); lu = smooth(0.18, 0.36, lum)                         # öndeki yapraklar; arkadaki koyular az
    m = cv2.GaussianBlur((noise_raw(h, w, seed % 4, seed) < v * (0.35 + 0.6 * lu)).astype(np.float32), (0, 0), 0.5)
    out = np.zeros_like(a); out[..., :3] = col('g_mlit'); out[..., 3] = a[..., 3] * m * 0.85
    return rgba_img(out)

def _msprig(seed, kind):
    """çiçekli bitki: 3-5 ince sap, küçük yapraklar, boy boy çiçekler (0: krem-gül beş yaprak, 1: gül lale başı, 2: küçük papatyalar)"""
    rng = np.random.default_rng(seed)
    w, h = MW, MH; a = np.zeros((h, w, 4), np.float32)
    _ground_dark(a, w / 2, h * 0.9, w * 0.24, h * 0.08, 0.7, seed)
    n = 3 if kind != 2 else 5
    for j in range(8):                                                  # dipte kısa otlar: bitki çayırın içinden çıkar
        f = (j + 0.5) / 8 * 2 - 1; by = h * (0.88 + 0.08 * rng.random()); bh = h * (0.18 + 0.14 * rng.random())
        _blade_on(a, _blade(w / 2 + f * w * 0.15, by, bh, w * 0.034, f * w * 0.10, 0), by, bh, 'g_mgrass' if j % 2 else 'g_grass_d', 'g_grass_d', 'g_mtip', 0.3, seed * 10 + 70 + j)
    for i in range(n):
        f = (i + 0.5) / n * 2 - 1 + (rng.random() - 0.5) * 0.2
        by = h * (0.90 + 0.06 * rng.random()); bh = h * (0.42 + 0.34 * ((i * 0.618 + 0.37 * (seed % 5)) % 1.0)) * (1 - 0.12 * abs(f))
        bx = w / 2 + f * w * 0.08; ln = f * w * 0.24
        pts = _blade(bx, by, bh, w * 0.017, ln, 0)
        tip = (bx + ln, by - bh * (1 - 0.10 * abs(ln) / bh))
        pts = [(x if y > tip[1] + 6 else tip[0] + (x - tip[0]), y) for x, y in pts]
        _blade_on(a, pts, by, bh, 'g_mgrass', 'g_grass', None, 0, seed * 10 + i, 0.18)
        for sd in (-1, 1):                                              # sap yaprakları
            u = 0.30 + 0.22 * rng.random(); lx = bx + ln * (0.35 * u + 0.65 * u * u); ly = by - bh * u
            _blade_on(a, _blade(lx, ly, h * 0.13, w * 0.032, sd * w * 0.10, 0), ly, h * 0.13, 'g_mgrass', 'g_grass_d', 'g_mtip', 0.3, seed * 10 + i * 3 + sd + 20, 0.05)
        ss = Sheet(w, h); cx, cy = tip
        if kind == 0:
            r = w * 0.062 * (0.85 + 0.3 * rng.random()); a0 = rng.random() * 6.28
            for q in range(5):
                an = a0 + q / 5 * 2 * math.pi
                ss.shape(ellipse(cx + math.cos(an) * r * 0.58, cy + math.sin(an) * r * 0.5, r * 0.50, r * 0.44), 'g_fl', sh='plum', seed=seed + q, tk=dict(r=r * 0.35), sh_rng=(0.35, 1.0))
            ss.shape(ellipse(cx, cy, r * 0.26, r * 0.23), 'mustard', sh='wood', seed=seed + 9, tk=dict(r=r * 0.2), sh_rng=(0.2, 0.8))
        elif kind == 1:
            r = w * 0.050 * (0.9 + 0.25 * rng.random())
            for (dx, sc_, c_) in ((-0.42, 0.9, 'g_fl2s'), (0.42, 0.9, 'g_fl2s'), (0.0, 1.0, 'g_fl2')):
                p_ = path([((cx + dx * r, cy + r * 0.95), (cx + dx * r - r * 0.85 * sc_, cy + r * 0.4), (cx + dx * r - r * 0.55, cy - r * 0.7), (cx + dx * r * 1.25, cy - r * 1.25 * sc_)),
                           ((cx + dx * r * 1.25, cy - r * 1.25 * sc_), (cx + dx * r + r * 0.55, cy - r * 0.7), (cx + dx * r + r * 0.85 * sc_, cy + r * 0.4), (cx + dx * r, cy + r * 0.95))])
                ss.shape(poly(p_), c_, sh='g_madder', sh2='plum', seed=seed + 30, tk=dict(r=r * 0.5), sh_rng=(0.3, 0.95))
        else:
            r = w * 0.030 * (0.9 + 0.3 * rng.random())
            for q in range(8):
                an = q / 8 * 2 * math.pi + rng.random() * 0.2
                ss.shape(ellipse(cx + math.cos(an) * r * 0.75, cy + math.sin(an) * r * 0.62, r * 0.36, r * 0.32), 'g_fl', sh='lav', seed=seed + q, tk=dict(r=r * 0.3), sh_rng=(0.4, 1.0))
            ss.shape(ellipse(cx, cy, r * 0.38, r * 0.33), 'mustard', tone=None)
        over(a, dusk(ss.a, 1.0) * np.array([0.86, 0.86, 0.86, 1.0], np.float32), 0, 0)
    return rgba_img(a)
_reg('mgrass', mix('g_grass', 'emerald', 0.34) * 0.98)
_reg('mtip', mix(mix('emerald', 'leaf2', 0.4), 'lav', 0.28))
_reg('mlit', mix(mix("emerald", "cream", 0.5), "lav", 0.2) * 0.96)
_reg('fl2s', mix(mix('rose', 'peach', 0.3), 'g_madder', 0.35))

def _flower(r, seed, base='g_fl', sh='plum', center='mustard', stem_h=0.0):
    w = int(r * 2.6 + 8); h = int(r * 2.6 + 8 + stem_h)
    s = Sheet(w, h); cx, cy = w / 2, r * 1.3 + 4
    if stem_h:
        s.shape(poly([(cx - 1.5, cy), (cx + 1.5, cy), (cx + 2.2, h), (cx - 2.2, h)]), 'g_grass', tone=None, sh='g_grass_dd', seed=seed + 5)
    for i in range(5):
        a = i / 5 * 2 * math.pi - math.pi / 2
        s.shape(ellipse(cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55, r * 0.52, r * 0.52), base, sh=sh, seed=seed + i,
                tk=dict(r=r * 0.3), sh_rng=(0.4, 1.0))
    s.shape(ellipse(cx, cy, r * 0.3, r * 0.3), center, sh='coral', seed=seed + 9, tk=dict(r=r * 0.2), sh_rng=(0.2, 0.8))
    return rgba_img(dusk(s.a, 1.0))
_reg('fl', mix('cream', 'rose', 0.25))
_reg('fl2', mix('rose', 'peach', 0.3))

# ------------------------------------------------------------------ bahçe çalıları (ağaçların arasında); çiçek katmanı (87.4'ten sonra açar)
BRES = 300.0
def _bush(seed):
    rng = np.random.default_rng(seed)
    Wm, Hm = 0.95, 0.62
    w, h = int(Wm * BRES), int(Hm * BRES)
    cx, gy = w / 2, h - 3
    s = Sheet(w, h)
    lobes = []
    for i in range(7):
        bx = cx + (rng.random() - 0.5) * w * 0.55; by = gy - h * (0.28 + 0.25 * rng.random()); r = h * (0.22 + 0.14 * rng.random())
        lobes.append((bx, by, r * 1.2, r))
    lobes.append((cx, gy - h * 0.3, w * 0.38, h * 0.3))
    whole = mask_from(many(*[ellipse(*l) for l in lobes]), h, w)
    whole[int(gy):] = 0
    tw_ = tone_auto(whole, r=h * 0.25, vert=0.45)
    for j, (bx, by, rx_, ry_) in enumerate(sorted(lobes, key=lambda l: -l[1])):
        f = ellipse(bx, by, rx_, ry_)
        loc = tone_auto(mask_from(f, h, w), r=rx_ * 0.45)
        s.shape(f, 'g_crown', tone=(lambda A, xa_, ya_, loc=loc: np.clip(0.5 * tw_ + 0.5 * loc, 0, 1) * (np.arange(A.shape[0])[:, None] + ya_ < gy)),
                sh='g_crown_d', sh2='g_crown_dd', hi='g_rim', sh_rng=(0.2, 0.75), sh2_rng=(0.6, 1.0), hi_rng=(0.86, 1.0), hi_amt=0.45, seed=seed + j)
    s.a[int(gy):, 3] = 0
    base = s.a.copy()
    # çiçekler: tacın üst ve ön yüzünde küçük beş yapraklı çiçekler (krem, gül, mercan)
    fl = np.zeros_like(base)
    cols = [('g_fl', 'plum'), ('g_fl2', 'g_madder'), ('coral', 'g_madder'), ('g_fl', 'plum')]
    n = 0; tries = 0; pts = []
    while n < 16 and tries < 2000:
        tries += 1
        x = rng.random() * w; y = rng.random() * gy
        if whole[int(y), int(x)] < 0.9 or tw_[int(y), int(x)] < 0.35: continue
        if any((x - a) ** 2 + (y - b) ** 2 < (0.07 * BRES) ** 2 for a, b in pts): continue
        pts.append((x, y)); n += 1
        c_, sh_ = cols[n % 4]; r = 0.026 * BRES * (0.85 + 0.3 * rng.random())
        ss = Sheet(int(r * 3), int(r * 3)); cc = r * 1.5
        for i in range(5):
            a = i / 5 * 2 * math.pi + rng.random()
            ss.shape(ellipse(cc + math.cos(a) * r * 0.55, cc + math.sin(a) * r * 0.55, r * 0.5, r * 0.5), c_, sh=sh_, tk=dict(r=r * 0.3), sh_rng=(0.45, 1.0), seed=seed + 50 + i)
        ss.shape(ellipse(cc, cc, r * 0.28, r * 0.28), 'mustard', tone=None)
        over(fl, dusk(ss.a, 0.75), int(x - cc), int(y - cc))
    return rgba_img(base), rgba_img(fl), sil_img(rgba_img(base))

def bush_assets(i):
    def b():
        a, f, sl = _bush(700 + i * 13)
        return dict(base=a, flw=f, sil=sl), dict(anc=[a.width / 2, a.height - 3])
    return multi_cached(['base', 'flw', 'sil'], f'g_bush{i}', b)

def bush_positions():
    rng = np.random.default_rng(91)
    out = []
    for X in TREE_LINES:
        if abs(X - XA) > 9: continue
        for k in range(0, 16):
            z = TREE_DZ * k + (rng.random() - 0.5) * 0.5
            if z < 1.0: continue
            out.append((X + (rng.random() - 0.5) * 0.3, z, int(rng.integers(0, 3)), 0.85 + 0.35 * rng.random(), rng.random()))
    return out

def _wisp(seed):
    """yere yakın sis şeridi: uzun, yumuşak, lavanta-gül taneli (alt kenarı yere değer)"""
    rng = np.random.default_rng(seed)
    w, h = 900, 110
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    top = 0.25 + 0.18 * np.sin(u * 7 + seed) + 0.1 * np.sin(u * 17 + seed * 2)
    v = yy / h
    d = smooth(top, top + 0.35, v) * smooth(1.0, 0.82, v) * smooth(0.0, 0.18, u) * smooth(1.0, 0.82, u)
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = mix('g_mist', 'lav', 0.3)
    m = noise_raw(h, w, seed % 4, seed) < d * 0.85
    out[..., 3] = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.6) * 0.8
    return rgba_img(out)

def _petal(i):
    s = Sheet(44, 30)
    c_ = 'g_fl' if i == 0 else 'g_fl2'
    s.shape(ellipse(22, 15, 19, 12), c_, sh='plum' if i == 0 else 'g_madder', tk=dict(r=6), sh_rng=(0.4, 1.0), seed=150 + i)
    return rgba_img(dusk(s.a, 0.9))

# ------------------------------------------------------------------ kuşlar (siluet)
def _bird(span, up):
    w, h = int(span * 1.2), int(span * 0.9)
    s = Sheet(w, h); cx, cy = w / 2, h / 2; base = 'g_crown_dd'
    s.shape(ellipse(cx, cy + 2, span * 0.18, span * 0.075), base, tone=None)
    s.shape(ellipse(cx + span * 0.17, cy, span * 0.065, span * 0.055), base, tone=None)
    s.shape(poly([(cx - span * 0.16, cy + 2), (cx - span * 0.33, cy - 3), (cx - span * 0.31, cy + 7)]), base, tone=None)
    if up:
        wing = path([((cx - span * 0.05, cy), (cx - span * 0.18, cy - span * 0.2), (cx - span * 0.28, cy - span * 0.36), (cx - span * 0.36, cy - span * 0.42)),
                     ((cx - span * 0.36, cy - span * 0.42), (cx - span * 0.08, cy - span * 0.3), (cx + span * 0.05, cy - span * 0.1), (cx + span * 0.08, cy))])
    else:
        wing = path([((cx - span * 0.05, cy), (cx - span * 0.2, cy + span * 0.12), (cx - span * 0.3, cy + span * 0.3), (cx - span * 0.36, cy + span * 0.36)),
                     ((cx - span * 0.36, cy + span * 0.36), (cx - span * 0.08, cy + span * 0.24), (cx + span * 0.05, cy + span * 0.08), (cx + span * 0.08, cy))])
    s.shape(poly(wing), base, tone=None)
    return s.img()

# ------------------------------------------------------------------ sahne nesneleri
GUST_V, GUST_L = 1.7, 5.4                  # rüzgâr hamlesi: m/sn, aralık (m) -> ~3.2 sn'de bir
GUST_D = (-0.82, -0.57)                    # sağdan sola ve uzaktan yakına
def gust_q(X, Z, t):
    return (X * GUST_D[0] + Z * GUST_D[1] - GUST_V * (t - T0) + GUST_OFF) % GUST_L - GUST_L / 2
GUST_OFF = 5403.164                      # bir cephe ~82.0'de yakın çimenden geçer
def gust_prof_np(d):
    return np.where(d > 0, np.exp(-(d / 0.5) ** 2), np.exp(-(d / 1.0) ** 2))
def gust_amp(t):
    """son saniyede rüzgâr diner (son 1 sn sakin)"""
    return 1.0 - 0.7 * smooth(90.4, 91.3, t)
def gust(X, Z, t):
    d = gust_q(X, Z, t)
    return (math.exp(-(d / 0.6) ** 2) if d > 0 else math.exp(-(d / 1.4) ** 2)) * gust_amp(t)

def tgust(X, Z, t):
    """taçlar: ana hamle + iki hamlenin ortasında daha hafif esinti"""
    d = (gust_q(X, Z, t) + GUST_L) % GUST_L - GUST_L / 2
    w = math.exp(-(d / 0.5) ** 2) if d > 0 else math.exp(-(d / 1.0) ** 2)
    return max(gust(X, Z, t), 0.72 * w * gust_amp(t))

def meadow_wind(X, Z, t):
    """ön plan çayırında rüzgâr dalgası: ana hamle + arasını dolduran daha küçük esinti (sağdan sola ilerler; çekilişle ölçeklenir)"""
    q = max(0.4, -Z / 1.2)
    u = ((X / q) * 0.85 + 0.35 * math.sin(Z * 2.1) + 0.92 * (t - T0) + 0.55) % 1.75 - 0.875
    w = math.exp(-(u / 0.30) ** 2) if u < 0 else math.exp(-(u / 0.22) ** 2)
    return min(1.0, max(0.45 * gust(X, Z, t), w * gust_amp(t)))

def sway_tree(t, X, Z):
    """rüzgâr hamlesi: sağdan sola ve uzağa doğru ilerler (sıralar boyunca dalga)"""
    return 1.25 * math.sin(2 * math.pi * (t / 3.7) + X * 0.42 + Z * 0.16) + 0.35 * math.sin(2 * math.pi * t / 1.9 + X * 1.3 + Z * 0.7) \
        - 2.4 * tgust(X, Z, t)

def lamp_t(Z, X):
    """fenerin yanma anı: yakından uzağa iki vuruşta (84.6 yakın sıralar, 84.9 uzak sıralar); 85.05'te biter"""
    z = max(0.0, Z)
    if z < 14: return T_LAMP[0] + 0.24 * (z / 14.0) ** 0.8 + (0.03 if abs(X - XA) > 4 else 0.0)
    return T_LAMP[1] + 0.13 * min(1.0, (z - 14) / 70.0) ** 0.7 + (0.02 if abs(X - XA) > 4 else 0.0)

def lamp_on(t, t0):
    return clamp((t - t0) / 0.32)

def flick(t, ph):
    return 1.0 + 0.03 * math.sin(t * 5.1 + ph) + 0.018 * math.sin(t * 8.3 + ph * 1.7)

def bloom_t(Z, rnd):
    z = max(0.0, Z)
    k = 0 if z < 7 else (1 if z < 16 else (2 if z < 31 else 3))
    return T_BLOOM[k] + rnd * 0.12

class GShot(Shot):
    def __init__(self):
        super().__init__(T0, T1, Camera(cam_report, ref=(0.0, 960.0)), [])
        self.sky = np.asarray(cached('g_sky', _sky).convert('RGB'), np.float32)
        self.hills = Spr(cached('g_hills', _far_hills), anchor=(0, 0))
        self.clouds = [(Spr(cached(f'g_cloudv2_{i}', lambda w=w, h=h, i=i: _cloud(w, h, 60 + i))), x, y, sp)
                       for i, (x, y, w, h, sd, sp) in enumerate(CLOUDS)]
        self.trees = [tree_assets(i) for i in range(3)]
        self.tspr = []
        for imgs, meta in self.trees:
            r_ = tuple(meta['root'])
            self.tspr.append({n: Spr(imgs[n], anchor=r_) for n in TREE_NAMES})
        limgs, lmeta = lantern_assets()
        la = tuple(lmeta['anc'])
        self.lamp = {n: Spr(limgs[n], anchor=la) for n in ('off', 'on', 'sil')}
        self.lamp_h = (limgs['off'].height - 2 * LRES / 100.0 - la[1]) / LRES      # çapadan gövde altına (m)
        self.lamp_dy = self.lamp_h - 0.116                                          # çapadan gövde ortasına (m)
        self.halo = Spr(cached('g_halo', lambda: _halo(130)), anchor=None); self.halo.anchor = (self.halo.img.width / 2, self.halo.img.height / 2)
        self.dot = Spr(cached('g_dot', lambda: _dot(10)), anchor=None); self.dot.anchor = (self.dot.img.width / 2, self.dot.img.height / 2)
        pimg = cached('g_pool', lambda: _pool()[0])
        self.pool = Spr(pimg, anchor=(pimg.width / 2, pimg.height / 2)); self.pool_r = 110.0
        self.fruits = [Spr(fruit_sprite(i)) for i in range(3)]
        self.sinis = []
        for v in range(3):
            im, m = avenue_sini(v)
            self.sinis.append((Spr(im, anchor=tuple(m['anc'])), Spr(sil_img(im), anchor=tuple(m['anc']))))
        simg, smeta = man_sini()
        self.msini = Spr(simg, anchor=tuple(smeta['anc'])); self.msini_meta = smeta
        self.steam = [Spr(cached(f'g_steam{j}', lambda j=j: _steam(5 + j))) for j in range(3)]
        self.man = kneel_figure(pose)
        # nesne listesi (Z'ye göre uzaktan yakına)
        rng = np.random.default_rng(5)
        objs = []
        for (x, z, sd, lamp, li) in tree_positions():
            objs.append(('tree', z, dict(x=x, z=z, sd=sd, lamp=lamp, ph=rng.random() * 6.28, rf=rng.random(), sc=0.92 + 0.16 * rng.random(),
                                         tl=lamp_t(z, x))))
            if lamp:
                objs.append(('pool', z + 1.1, dict(x=x + lamp * 1.12, z=z, tl=lamp_t(z, x))))
        for (x, z, sd, li) in sofra_positions():
            objs.append(('sini', z, dict(x=x, z=z, v=sd)))
        for (x, z, v, sc, rf) in bush_positions():
            objs.append(('bush', z, dict(x=x, z=z, v=v, sc=sc, tb=bloom_t(z, rf), ph=rng.random() * 6.28)))
        objs.append(('msini', SINI_Z, {}))
        objs.append(('man', 0.0, {}))
        # uzak fener noktaları (sis içinde, ufka kadar)
        for X in TREE_LINES[:4]:
            side = -1 if X > XA else 1
            for k in range(31, 52):
                z = 1.5 + TREE_DZ * k
                objs.append(('dot', z, dict(x=X + side * 1.12, z=z, tl=lamp_t(z, X))))
        # yol kenarı çiçekleri (orta yol)
        for k in range(26):
            for sgn in (-1, 1):
                z = 1.3 + k * 1.5 + rng.random() * 0.6
                if sgn < 0 and z < 4.2: continue          # ekranda adamın başının üstüne binerdi
                objs.append(('flower', z, dict(x=XS + sgn * (0.86 + 0.12 * rng.random()), z=z, v=int(rng.integers(0, 2)), tb=bloom_t(z, rng.random()),
                                                ph=rng.random() * 6.28)))
        # yere yakın sis şeritleri: sıraların arasında ağır ağır kayar
        for i in range(10):
            z = 5.0 + i * 3.6 + rng.random() * 2.0
            objs.append(('wisp', z, dict(x0=XA - 10 + rng.random() * 20, z=z, v=i % 3, sp=(0.32 + 0.2 * rng.random()) * (1 if i % 2 else -1),
                                         wd=6.0 + 4.0 * rng.random())))
        # dökülen taç yaprakları: yakın ağaçlardan ağır ağır süzülür (döngü)
        for i in range(14):
            z = 0.6 + rng.random() * 6.0
            objs.append(('petal', z, dict(x0=-1.6 + rng.random() * 4.6, z=z, per=5.5 + rng.random() * 3.0, ph=rng.random(), v=i % 2,
                                          sw=0.18 + 0.2 * rng.random(), fl=1.6 + rng.random() * 1.5)))
        objs.sort(key=lambda o: -o[1])
        self.objs = objs
        self.build_meadow()
        self.bush = []
        for i in range(3):
            bi, bm = bush_assets(i); anc = tuple(bm['anc'])
            self.bush.append({n: Spr(bi[n], anchor=anc) for n in ('base', 'flw', 'sil')})
        self.flw = [Spr(cached(f'g_flw{i}', lambda i=i: _flower(11, 90 + i, base='g_fl' if i == 0 else 'g_fl2', stem_h=58))) for i in range(2)]
        self.wisps = [Spr(cached(f'g_wisp{i}', lambda i=i: _wisp(31 + i * 7))) for i in range(3)]
        self.petal = [Spr(cached(f'g_petal{i}', lambda i=i: _petal(i)), anchor=None) for i in range(2)]
        for p_ in self.petal: p_.anchor = (p_.img.width / 2, p_.img.height / 2)
        self.birds = [Spr(cached('g_bird_up', lambda: _bird(110, True)), anchor=None), Spr(cached('g_bird_dn', lambda: _bird(110, False)), anchor=None)]
        for b_ in self.birds: b_.anchor = (b_.img.width / 2, b_.img.height / 2)
        rb = np.random.default_rng(12)
        self.flock = [(rb.random() * 2.2 - 1.1, rb.random() * 0.9, rb.random() * 1.6, rb.random() * 6.28, 0.9 + 0.2 * rb.random()) for _ in range(7)]

    # -------------------------------------------------------------- çizim
    def render(self, t):
        c = cam3(t)
        Xc, Hc, Zc = c
        out = np.empty((H, W, 3), np.float32)
        out[:self.sky.shape[0]] = self.sky
        draw_ground(out, c, t)
        canvas = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
        # bulutlar (yavaş kayar) ve uzak tepeler (ufukta, sabit)
        for spr, x, y, sp in self.clouds:
            xx = x + sp * (t - T0)
            spr.draw(canvas, mT(xx + spr.img.width / 2, y), 0.9)
        qblit(canvas, self.hills, mT(0, VPY - self.hills.img.height + 6), 1.0)
        # adamın başının ekran konumu: başın arkasına ışık lekesi düşmesin (hale gibi okunur)
        msx, msy, ms, _ = proj(0.0, 0.0, 0.0, c)
        u_ = ms / FIG_U
        self.head_xy = (msx + 8 * u_, msy - 316 * u_); self.head_r = 44 * u_
        birds = self.bird_list(t, c)          # kuşlar derinlik sırasına göre (önlerindeki taçlar örter)
        bi = 0
        for kind, zsort, d in self.objs:
            while bi < len(birds) and birds[bi][0] > zsort:
                self.draw_bird(canvas, birds[bi]); bi += 1
            getattr(self, 'd_' + kind)(canvas, t, c, d)
        for b_ in birds[bi:]: self.draw_bird(canvas, b_)
        self.d_meadow(canvas, t, c)
        return canvas

    def d_tree(self, canvas, t, c, d):
        Zr = d['z'] - c[2]
        if Zr < 0.35: return
        sx, sy, s, _ = proj(d['x'], 0.0, d['z'], c)
        sc = s / TREE_RES * d['sc']
        if sx + 1.6 * s < -10 or sx - 1.6 * s > W + 10 or sy - 3.9 * s * d['sc'] > H: return
        T = trans(Zr)
        if T < 0.02: return
        sp = self.tspr[d['sd']]
        rot = sway_tree(t, d['x'], d['z']) * (1.0 if Zr < 40 else 0.5)
        M = mT(sx, sy) @ mR(rot) @ mS(sc)
        on = lamp_on(t, d['tl']) if d['lamp'] else 0.0
        side = 'L' if d['lamp'] < 0 else 'R'
        tb = bloom_t(d['z'], d['rf'])
        near = Zr < 9.5
        fr_done = t > tb + (0.15 + 0.045 * 9 + 0.25 if near else 0.15)
        # tek parça (önceden birleştirilmiş) görüntü: taban [+ fener ışığı] [+ meyve]
        if on >= 1.0: key = ('on' + side) + ('f' if fr_done else '')
        else: key = 'basef' if fr_done else 'base'
        sp[key].draw(canvas, M)
        if 0 < on < 1.0: sp['lit' + side].draw(canvas, M, on)
        gu = tgust(d['x'], d['z'], t)
        if gu > 0.04 and Zr < 45: sp['gsh'].draw(canvas, M, min(1.0, gu * 1.05))
        if t > tb and not fr_done:
            if near:
                meta = self.trees[d['sd']][1]; rx, ry = meta['root']
                for j, (fx, fy) in enumerate(meta['fruits']):
                    p = pop(t, tb + 0.045 * j, 0.15)
                    if p <= 0: continue
                    self.fruits[d['sd']].draw(canvas, M @ mT(fx - rx, fy - ry + 0.07 * TREE_RES) @ mS(p), 1.0)
            else:
                sp['fruit'].draw(canvas, M, clamp((t - tb) / 0.15))
        if Zr < 13:                                    # gövdenin dibinde ot: taban zemine karışır
            for j_, (ox_, hh_) in enumerate(((-0.15, 0.20), (0.15, 0.24), (-0.03, 0.17), (0.07, 0.14))):
                mt_ = self.mt[(d['sd'] + j_ * 2) % len(self.mt)]
                mt_.draw(canvas, mT(sx + ox_ * s, sy + 0.05 * s) @ mR(-5 * gust(d['x'], d['z'], t)) @ mS(s * hh_ / mt_.img.height), 1.0)
        if T < 0.985: sp['sil'].draw(canvas, M, 1 - T)
        if d['lamp']:
            lx = d['x'] + d['lamp'] * 1.12 * d['sc']
            ly = (LAMP_BODY_Y + 0.0) * d['sc']
            # fenerin gövdesi ağaçla birlikte hafif salınır
            lsx, lsy, ls, _ = proj(lx, ly + self.lamp_dy, d['z'] - 0.02, c)
            M2 = mT(lsx, lsy) @ mR(rot * 1.4 + 2.2 * math.sin(t * 2.1 + d['ph']) - 3.0 * gust(lx, d['z'], t)) @ mS(ls / LRES)
            if Zr > 60: return
            if on < 1: self.lamp['off'].draw(canvas, M2)
            if on > 0: self.lamp['on'].draw(canvas, M2, on)
            if T < 0.97 and on < 1: self.lamp['sil'].draw(canvas, M2, (1 - T) * (1 - on))
            if on > 0 and Zr < 45:
                TL = trans_light(Zr)
                hx_, hy_ = lsx, lsy + ls * self.lamp_dy
                hs = ls * 0.33 / 130.0 * flick(t, d['ph'] + 1.0)
                hk = self.head_clear(hx_, hy_, ls * 0.33)
                if hk > 0.01: self.halo.draw(canvas, mT(hx_, hy_) @ mS(max(hs, 0.02)), on * TL * 0.75 * hk, 'add')

    def head_clear(self, x, y, R):
        """başın çevresinde ışık lekesi olmasın: merkezi başa 1.5(R+r_baş)'tan yakın lekenin alfası sıfır, 2.1'de tam"""
        hx_, hy_ = self.head_xy; rr = R + self.head_r
        return float(smooth(1.5 * rr, 2.1 * rr, math.hypot(x - hx_, y - hy_)))

    def d_pool(self, canvas, t, c, d):
        on = clamp((t - d['tl']) / 0.45)            # fenerle aynı anda başlar, biraz daha yavaş yayılır
        if on <= 0: return
        Zr = d['z'] - c[2]
        if Zr < 0.5: return
        sx, sy, s, _ = proj(d['x'], 0.0, d['z'], c)
        if sx < -2 * s or sx > W + 2 * s: return
        TL = trans_light(Zr) * trans(Zr) ** 0.5
        fol = c[1] / Zr
        hk = self.head_clear(sx, sy, 0.6 * s)
        if hk < 0.01: return
        self.pool.draw(canvas, mT(sx, sy) @ mS(s / self.pool_r, s * fol / self.pool_r), on * TL * 0.9 * hk)

    def d_dot(self, canvas, t, c, d):
        on = lamp_on(t, d['tl'])
        if on <= 0: return
        Zr = d['z'] - c[2]
        sx, sy, s, _ = proj(d['x'], LAMP_BODY_Y, d['z'], c)
        if sx < -20 or sx > W + 20: return
        r = max(1.1, s * 0.12)
        self.dot.draw(canvas, mT(sx, sy) @ mS(r / 10.0), on * math.exp(-max(0.0, Zr - 60.0) / 30.0) * 0.55)

    def d_sini(self, canvas, t, c, d):
        Zr = d['z'] - c[2]
        if Zr < 0.5: return
        sx, sy, s, _ = proj(d['x'], 0.0, d['z'], c)
        if sx < -0.8 * s or sx > W + 0.8 * s: return
        T = trans(Zr)
        if T < 0.02: return
        sp, sil = self.sinis[d['v']]
        M = mT(sx, sy) @ mS(s / 300.0)
        sp.draw(canvas, M)
        if T < 0.995: sil.draw(canvas, M, 1 - T)

    def d_msini(self, canvas, t, c, d):
        sx, sy, s, Zr = proj(SINI_X, 0.0, SINI_Z, c)
        M = mT(sx, sy) @ mS(s / PXM)
        self.msini.draw(canvas, M)
        # çorbanın buharı
        sp = self.msini_meta['soup']; anc = self.msini_meta['anc']
        X0, Y0 = self.msini_meta['x0'], self.msini_meta['y0']
        bx, by = sp[0] - X0 - anc[0], sp[1] - Y0 - anc[1]
        for j in range(4):
            st = self.steam[j % 3]
            per = 2.9; off = j * per / 4
            ph = ((t - T0 + off) % per) / per
            a = math.sin(math.pi * ph) ** 1.5 * 0.85
            Ms = M @ mT(bx - 14 + j * 9 + 5 * math.sin(t * 1.7 + j), by - 52 - 70 * ph) @ \
                np.array([[0.9 + 0.2 * math.sin(2 * math.pi * t / 3.0 + j), 0.18 * math.sin(2 * math.pi * t / 2.1 + j * 2.1), 0], [0, 1, 0], [0, 0, 1]])
            st.draw(canvas, Ms, a)

    def d_man(self, canvas, t, c, d):
        sx, sy, s, Zr = proj(0.0, 0.0, 0.0, c)
        M = mT(sx, sy) @ mS(s / (FIG_U * KF))
        qdraw(canvas, self.man, M, t)

    def d_flower(self, canvas, t, c, d):
        if t < d['tb']: return
        Zr = d['z'] - c[2]
        if Zr < 0.5: return
        sx, sy, s, _ = proj(d['x'], 0.0, d['z'], c)
        if sx < -30 or sx > W + 30: return
        T = trans(Zr)
        p = pop(t, d['tb'], 0.15)
        rot = 4 * math.sin(2 * math.pi * t / 2.3 + d['ph'])
        sc = s * 0.2 / self.flw[d['v']].img.height * p
        self.flw[d['v']].draw(canvas, mT(sx, sy) @ mR(rot) @ mS(sc), T)

    def d_bush(self, canvas, t, c, d):
        Zr = d['z'] - c[2]
        if Zr < 0.5: return
        sx, sy, s, _ = proj(d['x'], 0.0, d['z'], c)
        if sx < -0.7 * s or sx > W + 0.7 * s: return
        T = trans(Zr)
        if T < 0.04: return
        sp = self.bush[d['v']]
        M = mT(sx, sy) @ mR(1.2 * math.sin(2 * math.pi * t / 2.9 + d['x'] * 0.4 + d['z'] * 0.16) - 3.5 * gust(d['x'], d['z'], t)) @ mS(s / BRES * d['sc'])
        sp['base'].draw(canvas, M)
        if Zr < 11:                                    # dipte ot: çalının tabanı çayıra karışır
            for j_, (ox_, hh_) in enumerate(((-0.25, 0.16), (-0.02, 0.12), (0.24, 0.17))):
                mt_ = self.mt[(d['v'] + j_ * 3) % len(self.mt)]
                mt_.draw(canvas, mT(sx + ox_ * s * d['sc'], sy - 0.015 * s) @ mR(-5 * gust(d['x'], d['z'], t)) @ mS(s * hh_ / mt_.img.height), 1.0)
        if t > d['tb']:
            sp['flw'].draw(canvas, M @ mT(sp['flw'].anchor[0], sp['flw'].anchor[1]) @ mS(1.0) @ mT(-sp['flw'].anchor[0], -sp['flw'].anchor[1]),
                           clamp((t - d['tb']) / 0.15))
        if T < 0.99: sp['sil'].draw(canvas, M, 1 - T)

    def d_wisp(self, canvas, t, c, d):
        Zr = d['z'] - c[2]
        if Zr < 1.0: return
        T = trans(Zr)
        if T < 0.08: return
        span = 34.0
        X = (d['x0'] + d['sp'] * (t - T0) - (XA - span / 2)) % span + (XA - span / 2)
        sx, sy, s, _ = proj(X, 0.0, d['z'], c)
        sp_ = self.wisps[d['v']]
        wpx = s * d['wd']
        if sx + wpx < 0 or sx - wpx > W: return
        sp_.draw(canvas, mT(sx, sy + s * 0.05) @ mS(wpx / sp_.img.width, s * 0.9 / sp_.img.height), 0.55 * (0.4 + 0.6 * T))

    def d_petal(self, canvas, t, c, d):
        u = ((t - T0) / d['per'] + d['ph']) % 1.0
        Y = 2.55 - 2.6 * u
        if Y < 0.02: return
        X = d['x0'] + d['sw'] * math.sin(2 * math.pi * (t / d['fl']) + d['ph'] * 6) - 0.5 * u
        Zr = d['z'] - c[2]
        if Zr < 0.5: return
        sx, sy, s, _ = proj(X, Y, d['z'], c)
        if sx < -20 or sx > W + 20 or sy < -20 or sy > H + 20: return
        a = smooth(0.0, 0.08, u) * smooth(1.0, 0.9, u) * trans(Zr) * 0.9
        a *= smooth(1.25, 2.0, math.hypot(sx - self.head_xy[0], sy - self.head_xy[1]) / self.head_r)     # başın çevresinde yaprak yok
        ang = 360 * (t / d['fl'] * 0.7 + d['ph'])
        flip = 0.35 + 0.65 * abs(math.cos(2 * math.pi * (t / (d['fl'] * 0.8)) + d['ph'] * 3))
        self.petal[d['v']].draw(canvas, mT(sx, sy) @ mR(ang) @ mS(s * 0.03 / 20.0 * flip, s * 0.03 / 20.0), a)

    def bird_list(self, t, c):
        """kuş sürüsü: sağ yakın tacın ARKASINDAN havalanır (havada belirmez), taçların hemen üstünden ufka paralel
        uzaklara uçar; ekranda ufka doğru küçülerek iner (göğe yükselmez)"""
        if t < T_BIRDS: return []
        u = t - T_BIRDS
        out = []
        for i, (ox, oy, oz, ph, sp) in enumerate(self.flock):
            v_ = u * (0.92 + 0.08 * sp)
            X = 3.72 + ox * (0.35 + 0.45 * (1 - math.exp(-v_ / 0.6))) - 2.02 * (1 - math.exp(-v_ / 1.6))
            Y = 3.05 + (oy - 0.45) * 0.62 + 0.98 * (1 - math.exp(-v_ / 0.45)) + 0.03 * math.sin(v_ * 3.0 + ph)
            Z = 2.5 + oz * 1.7 + 4.6 * v_
            Zr = Z - c[2]
            if Zr < 0.5: continue
            sx, sy, s, _ = proj(X, Y, Z, c)
            a = smooth(0.0, 0.25, u) * trans(Zr) ** 0.6
            if a < 0.02 or sx < -40 or sx > W + 40: continue
            flap = int((u * 6.5 + ph) % 2)
            out.append((Z, sx, sy, s, a, flap))
        out.sort(key=lambda b_: -b_[0])
        return out

    def draw_bird(self, canvas, b_):
        Z, sx, sy, s, a, flap = b_
        self.birds[flap].draw(canvas, mT(sx, sy) @ mS(s * 0.42 / 110.0), a)

    def build_meadow(self):
        """alt bölümün gece çayırı: dünyaya bağlı öbekler (kamera çekilirken gerçek paralaksla yukarı akar). Yukarı doğru seyrek ve alçak,
        aşağı doğru sık; kenarlarda geniş yaprak ve birkaç çiçek. Ucu mana bandına (y<1372) yaklaşan öbek karanlığa karışır."""
        self.mt = [Spr(cached(f'g_mt{i}', lambda i=i: _mtuft(810 + i, 11 + i % 3 * 2, 0.8 + 0.12 * (i % 3))), anchor=(MW / 2, MH * 0.93)) for i in range(7)]
        self.ml = [Spr(cached(f'g_ml{i}', lambda i=i: _mleaf(840 + i, 5 + 2 * i)), anchor=(MW / 2, MH * 0.93)) for i in range(2)]
        self.mt_l = [Spr(cached(f'g_mtl{i}', lambda i=i: _lit(self.mt[i].img, 900 + i)), anchor=(MW / 2, MH * 0.93)) for i in range(7)]
        self.ml_l = [Spr(cached(f'g_mll{i}', lambda i=i: _lit(self.ml[i].img, 910 + i)), anchor=(MW / 2, MH * 0.93)) for i in range(2)]
        self.ms = [Spr(cached(f'g_ms{i}', lambda i=i: _msprig(860 + i, i % 3)), anchor=(MW / 2, MH * 0.95)) for i in range(4)]
        rng = np.random.default_rng(23)
        X0, X1, Z0, Z1 = -1.75, 3.05, -2.75, -0.50
        obs = []
        def far_enough(x, z, L, r): return all((x - o[0]) ** 2 + ((z - o[1]) * 1.2) ** 2 > r * r for o in L)
        def edge(x, z):                                    # görünen yarı genişliğe göre yan uzaklık (0 orta, 1 kenar): kaba, dünyaya bağlı
            d_ = -z / 0.62; zr = d_ + z; cx_ = (540 - 372) * d_ / F
            return abs(x - cx_) / (0.75 * max(zr, 0.4))
        pl = []; fl = []
        for i in range(700):                               # geniş yapraklı bitki: yalnız yanlarda, seyrek
            x = X0 + rng.random() * (X1 - X0); z = Z0 + rng.random() * (Z1 - Z0)
            if 0.62 < edge(x, z) < 1.3 and far_enough(x, z, pl, 0.46 * -z / 1.2): pl.append((x, z)); obs.append(('l', x, z, -z / 1.2 * (0.24 + 0.07 * rng.random()), int(rng.integers(0, 2))))
        for i in range(900):                               # çiçek: seyrek, çoğu yanlarda
            x = X0 + rng.random() * (X1 - X0); z = Z0 + rng.random() * (Z1 - Z0)
            if 0.34 < edge(x, z) < 1.3 and far_enough(x, z, fl, 0.36 * -z / 1.2) and far_enough(x, z, pl, 0.12 * -z / 1.2):
                fl.append((x, z)); obs.append(('s', x, z, -z / 1.2 * (0.21 + 0.06 * rng.random()), int(rng.integers(0, 4))))
        gr = []
        for i in range(5200):                              # ot öbekleri: kümeli dağılım (sakin açıklıklar kalır)
            x = X0 + rng.random() * (X1 - X0); z = Z0 + rng.random() * (Z1 - Z0)
            clus = 0.5 + 0.5 * math.sin(x * 3.1 + 1.3 * math.sin(z * 2.7)) * math.sin(z * 4.3 + x * 1.1 + 0.6)
            q_ = -z / 1.2                                  # kameranın geri çekilişine göre ölçek: ön plan her uzaklıkta aynı dolgunlukta
            sp_ = q_ * (0.052 + 0.125 * (1 - clus) ** 1.4)
            if not far_enough(x, z, gr[-900:], sp_): continue
            gr.append((x, z)); obs.append(('t', x, z, q_ * (0.12 + 0.10 * rng.random()) * (0.75 + 0.55 * min(1.15, edge(x, z)) ** 2) * (0.75 + 0.4 * clus), int(rng.integers(0, 7))))
        obs.sort(key=lambda o: -o[2]); self.n_meadow = len(obs)
        self.meadow = [(k, x, z, h, v, rng.random() * 6.28, 1 if rng.random() < 0.5 else -1) for (k, x, z, h, v) in obs]

    def d_meadow(self, canvas, t, c):
        for k, x, z, h, v, ph, fl in self.meadow:
            Zr = z - c[2]
            if Zr < 0.42: break
            sx, sy, s, _ = proj(x, 0.0, z, c)
            if sy < 1378 or sx < -0.6 * h * s - 20 or sx > W + 0.6 * h * s + 20: continue
            hp = s * h * (0.42 + 0.68 * float(_sm(1390, 1840, sy)))
            top = sy - hp * 0.80
            if top > H: continue
            a = float(_sm(1368, 1440, top)) if k == 't' else float(_sm(1372, 1470, top))
            if a < 0.02: continue
            sp = (self.mt if k == 't' else self.ml if k == 'l' else self.ms)[v]
            gu = meadow_wind(x, z, t)
            rot = 2.6 * math.sin(2 * math.pi * t / 2.7 - x * 1.1 + ph * 0.35) + 0.9 * math.sin(2 * math.pi * t / 1.4 + ph) - (8.0 if k != 'l' else 4.5) * gu
            sc = hp / sp.img.height
            M = mT(sx, sy) @ mR(rot) @ np.diag([sc * fl, sc, 1.0])
            sp.draw(canvas, M, a)
            if k != 's' and gu > 0.05: (self.mt_l if k == 't' else self.ml_l)[v].draw(canvas, M, a * min(1.0, gu * 1.1))

def build():
    return GShot()
