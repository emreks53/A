# PLAN D (28.3–44.9): "Sonra sana hassasiyetli bir hayat verdiğinden o hayat dahi bir mide gibi rızık ister. Göz, kulak gibi
# bütün duyguların, eller gibidir ki rûy-i zemin kadar geniş bir sofra-i nimeti, o ellerin önüne koymuştur."
# Fikir: akşam altını. Adam bir tepenin başında ayakta, yanında küçük sofrası (C'deki sofra). Önünde yeryüzü bir sofra gibi
# serilidir: yamalı tarlalar, buğday, bağ, meyve bahçesi, kovanlar, koyunlar, kıvrılan ırmak, köy, deniz, dağlar.
# Kamera önce geri çekilir (arazi açılır), "göz, kulak" boyunca adama yavaşça yaklaşır; "rûy-i zemin" ile yükselip çekilir:
# ufkun kavsi görünür — bütün yeryüzü bir sofra. Sonunda köyde ışıklar, ilk soluk yıldızlar (E'ye geçiş).
# Kompozisyon: arazi üst yarıyı doldurur (ufuk ~425, uzak katmanlar havalı ve düşük karşıtlıklı: adam değerce ayrışır), adamın ayak
# çizgisi ~990–1026. Tepe gerçek bir tepe başı: sırt adamın yerinde en yüksek, sofranın sağından vadiye kavisle iner. Mana bandı
# (1075–1345) yamacın gölgedeki sakin yüzü: ±8 gri içinde yumuşak kıvrımlar ve adamın ayağından aşağı kıvrılan patika. Alt bölüm:
# dalgalı sınırlı bir kır çayırı (ot öbekleri, tür tür kır çiçekleri, kayaç, geniş yapraklı bitki, çalı); yakına doğru derinliği
# artar (1.0→1.2) ve köşelerde yakın düzlem kütleleri (d=1.4) gerçek paralaksla girer/çıkar. Ön plan şeridi yok.
# Edep: bu planda Allah'ın ismi okunmaz; yine de "koymuştur" anında yukarıdan ışık, hale, göğe dönen kamera yok. Adamın başının
# arkasında güneş diski yok (güneş sağda, ufkun altında; yalnız ufuk parıltısı). "Duygular eller gibidir": el çizilmez; adam bakar.
import math, os, json, numpy as np, cv2
from PIL import Image
from lib import *
import lib
from engine import Node, Camera, Shot, draw_node, blit, mT, mS, mR
from scenery import grass_img, flower_img

# ------------------------------------------------------------------ yerel çizim: yumuşak mip geçişi
# engine.blit doku seviyesini sert eşikle seçer (sc ≤ 0.556 → yarım çözünürlük): yakınlaşma eşiği geçince tane tek karede
# keskinleşir/yumuşar. Burada iki seviye, kesirli log2 ölçeğe göre harmanlanır (trilinear); engine.py'ye dokunulmaz.
MIP_A, MIP_B = 0.66, 0.46
_MSPAN = math.log2(MIP_A / MIP_B)
def _xf(img, f, Mn, X0, Y0, X1, Y1):
    Mi = np.linalg.inv(mT(-X0, -Y0) @ Mn @ mS(f))
    return img.transform((X1 - X0, Y1 - Y0), Image.AFFINE, (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2]), resample=Image.BICUBIC)

def _pmul(u8):
    o = u8.copy()
    o[..., :3] = (u8[..., :3].astype(np.uint16) * u8[..., 3:4].astype(np.uint16) // 255).astype(np.uint8)
    return o

def _node_pm(node, lvl):
    c = node.__dict__.setdefault('_pmc', {})
    if lvl not in c:
        im = node.img if lvl == 0 else node.mip()[lvl]
        c[lvl] = _pmul(np.asarray(im.convert('RGBA')))
    return c[lvl]

def _xf_cv(src, f, Mn, X0, Y0, X1, Y1):
    M = (mT(-X0, -Y0) @ Mn @ mS(f))[:2].astype(np.float64)
    return cv2.warpAffine(src, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def _unpm(o, a=1.0):
    al = o[..., 3:4].astype(np.float32)
    rgb = o[..., :3].astype(np.float32) * (255.0 / np.maximum(al, 1.0))
    al = al * a if a < 0.999 else al
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 255)]).astype(np.uint8), 'RGBA')

FAST_PX = 60000            # bu alandan büyük çıktılar cv2 ile (önçarpımlı) dönüştürülür; PIL transform çok yavaş
def dblit(canvas, node, Mn, a):
    sc = math.sqrt(abs(np.linalg.det(Mn[:2, :2])))
    if sc < 1e-3: return
    w, h = node.img.size
    p = Mn @ np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64).T
    X0 = max(0, int(math.floor(p[0].min())) - 1); Y0 = max(0, int(math.floor(p[1].min())) - 1)
    X1 = min(canvas.width, int(math.ceil(p[0].max())) + 1); Y1 = min(canvas.height, int(math.ceil(p[1].max())) + 1)
    if X1 <= X0 or Y1 <= Y0: return
    u = math.log2(MIP_A / sc) if sc < MIP_A else -1.0
    if u < 0: lv = [(0, 1.0)]
    else:
        nm = len(node.mip()); n = min(int(u), nm - 1); n1 = min(n + 1, nm - 1)
        wg = float(smooth(0.0, 1.0, (u - int(u)) / _MSPAN))
        lv = [(n, 1.0)] if (n1 == n or wg < 0.004) else ([(n1, 1.0)] if wg > 0.996 else [(n, 1 - wg), (n1, wg)])
    fast = (X1 - X0) * (Y1 - Y0) > FAST_PX and node.blend != 'add'
    if fast:
        acc = None
        for lvl, wt in lv:
            o = _xf_cv(_node_pm(node, lvl), 2 ** lvl, Mn, X0, Y0, X1, Y1)
            acc = o.astype(np.float32) * wt if acc is None and len(lv) > 1 else (o if acc is None else acc + o.astype(np.float32) * wt)
        if acc.dtype != np.uint8: acc = np.clip(acc, 0, 255).astype(np.uint8)
        canvas.alpha_composite(_unpm(acc, a), (X0, Y0))
        return
    mips = None
    if len(lv) == 1:
        lvl = lv[0][0]
        out = _xf(node.img if lvl == 0 else node.mip()[lvl], 2 ** lvl, Mn, X0, Y0, X1, Y1)
    else:                                   # önçarpımlı harman
        (n, w0), (n1, wg) = lv; mips = node.mip()
        A_ = np.asarray(_xf(mips[n], 2 ** n, Mn, X0, Y0, X1, Y1), np.float32)
        B_ = np.asarray(_xf(mips[n1], 2 ** n1, Mn, X0, Y0, X1, Y1), np.float32)
        al = A_[..., 3:] * (1 - wg) + B_[..., 3:] * wg
        rgb = (A_[..., :3] * A_[..., 3:] * (1 - wg) + B_[..., :3] * B_[..., 3:] * wg) / np.maximum(al, 1e-3)
        out = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), 'RGBA')
    if a < 0.999:
        r_, g_, b_, al_ = out.split()
        out = Image.merge('RGBA', (r_, g_, b_, al_.point(lambda v: int(v * a + 0.5))))
    if node.blend == 'add':
        base = np.asarray(canvas.crop((X0, Y0, X1, Y1)), np.float32); o = np.asarray(out, np.float32)
        base[..., :3] = np.clip(base[..., :3] + o[..., :3] * (o[..., 3:4] / 255.0), 0, 255)
        canvas.paste(Image.fromarray(base.astype(np.uint8), 'RGBA'), (X0, Y0))
    else:
        canvas.alpha_composite(out, (X0, Y0))

def draw_d(canvas, node, M, t, alpha_mul=1.0):
    """engine.draw_node'un aynısı; yalnız dblit kullanır"""
    if node.visible is not None and not node.visible(t): return
    a = node.alpha(t) * alpha_mul
    if a <= 0.002: return
    Mn = M @ node.local(t)
    if abs(np.linalg.det(Mn[:2, :2])) < 1e-8: return
    if node.hook is not None: node.hook(canvas, Mn, t, a)
    if node.img is not None: dblit(canvas, node, Mn, a)
    for c in node.children: draw_d(canvas, c, Mn, t, a)

T0, T1 = 28.3, 44.9
MAN = (400.0, 1000.0)          # adamın kökü (ayak tabanı), dünya
REF = MAN
KF = 1.6                       # figür çizim çözünürlüğü (yakın planda net tane)

EVENTS = [
    (28.3, 'cut', 'akşam altını: tepede ayakta adam ve yanında küçük sofrası (yakın)'),
    (28.4, 'camera', 'kamera geri çekilir: önünde serili arazi görünür (28.4-31.8)'),
    (32.8, 'group', 'kuş sürüsü vadiyi geçer (9 kuş, 32.8-35.8)'),
    (34.0, 'main', 'rüzgâr dalgası buğday tarlasında ve öndeki otlarda ilerler (34.0-35.8)'),
    (35.3, 'main', 'adam başını sofradan kaldırıp araziye çevirir (göz)'),
    (36.4, 'group', 'ayaklarının dibinde, önünde (ayak ile sofra bezi arasında) çiçekler açar (36.4, 36.75, 37.1)'),
    (37.6, 'camera', 'kamera yükselip çekilir: arazi açılır, ufkun kavsi belirir (37.6-41.4)'),
    (41.3, 'group', 'köyde ışıklar yanar (41.3, 41.6, 41.9) — "koymuştur" (42.00) okunmadan biter'),
    (43.8, 'main', 'ilk soluk yıldızlar belirir'),
]
SFX = [(28.4, 'whoosh_soft', 0.5), (32.8, 'wing', 0.42), (34.0, 'wind', 0.4), (35.3, 'cloth', 0.22),
       (36.4, 'pop_soft', 0.3), (36.75, 'pop_soft', 0.27), (37.1, 'pop_soft', 0.27), (37.6, 'whoosh_soft', 0.5),
       (41.3, 'glow', 0.26), (41.6, 'glow', 0.22), (41.9, 'glow', 0.22), (43.8, 'glow', 0.16)]

T_BIRDS, T_WAVE, T_HEAD, T_FLOW, T_LIGHT, T_STAR = 32.8, 34.0, 35.3, (36.4, 36.75, 37.1), (41.3, 41.6, 41.9), 43.8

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
_LOC['stone'] = mix(mix('peach', 'lav', 0.55), 'night', 0.52)
_LOC['stone2'] = mix('peach', 'lav', 0.45)
_LOC['trail'] = mix('petrol', 'wood', 0.55)
_LOC['trailhi'] = mix('sand', 'peach', 0.5)
for _k, _v in _LOC.items(): C['d_' + _k] = _v
def col(c): return C[c] if isinstance(c, str) else c
def cn(name): return 'd_' + name

# ------------------------------------------------------------------ kamera
# yol: adamın ayaklarının ekran konumu (sx, sy) ve log yakınlaşma; üç yol hız sürekliliğiyle harmanlanır
Z2 = 0.80
# adamın ekran x'i tek yönde akar (yalnız yavaşlayıp durarak): monoton kübik Hermite (düğüm, hız px/sn)
SX_KN = [(28.3, 332.0, -0.6), (28.4, 331.9, -1.2), (31.8, 318.0, -7.0), (37.6, 252.0, -11.0), (41.4, 216.0, -6.5), (44.9, 199.0, -3.6)]
def sx_path(t):
    if t <= SX_KN[0][0]: return SX_KN[0][1] + SX_KN[0][2] * (t - SX_KN[0][0])
    for (ta, xa, va), (tb, xb, vb) in zip(SX_KN, SX_KN[1:]):
        if t <= tb:
            h = tb - ta; u = (t - ta) / h
            return ((2 * u ** 3 - 3 * u ** 2 + 1) * xa + (u ** 3 - 2 * u ** 2 + u) * h * va + (-2 * u ** 3 + 3 * u ** 2) * xb + (u ** 3 - u ** 2) * h * vb)
    return SX_KN[-1][1] + SX_KN[-1][2] * (t - SX_KN[-1][0])

def _paths(t):
    p1 = (990.0, math.log(1.50) - 0.02 * (t - 28.3))                      # sofra bezi bandın üstünde kalsın
    p2 = (1006.0 - 0.5 * (t - 31.8), math.log(Z2) + 0.068 * (t - 31.8))     # yavaş itme ("göz, kulak")
    p3 = (1026.0, math.log(0.66) - 0.065 * (t - 41.4))                      # yükselip çekilme sürer
    w1 = cam_curve(t, 28.4, 3.4); w2 = cam_curve(t, 37.6, 3.8)
    r = w2 * (1.0 + 0.05 * max(0.0, t - 41.4))                              # yükseliş çok yavaş sürer
    sy, lz = [lerp(lerp(a, b, w1), c, w2) for a, b, c in zip(p1, p2, p3)]
    return (sx_path(t), sy, lz), r

def cam(t):
    (sx, sy, lz), _ = _paths(t)
    z = math.exp(lz)
    return (MAN[0] - (sx - 540) / z, MAN[1] - (sy - 960) / z, z)

def rise(t): return _paths(t)[1]

C2 = cam(31.8)            # K2 (geniş) kamera durumu: uzak katmanlar bu duruma göre çizilir (1 piksel = 1 ekran pikseli)
def ez2(d): return Z2 ** d
def e2(d): return (REF[0] + (C2[0] - REF[0]) * d, REF[1] + (C2[1] - REF[1]) * d)
def k2pos(d, ox, oy):
    e = e2(d); s = ez2(d)
    return (e[0] + (ox - 540) / s, e[1] + (oy - 960) / s)

HY = 425.0                            # ufuk (K2 ekranında)
D_SKY, D_CLOUD, D_HOR, D_PLAIN, D_MID, D_NEAR = 0.07, 0.13, 0.22, 0.30, 0.42, 0.58
RISE_A, RISE_B, CURVE = 0.30, 120.0, 58.0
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

# rüzgâr: sağdan sola esen akşam yeli. Sürekli hafif dalgalar + 34.0'da güçlü bir rüzgâr cephesi (ekranda sağdan sola geçer)
def gust_front_x(t):
    """34.0 rüzgâr cephesinin ekran x'i (yaklaşık; ön plan otlarını eğdirmek için)"""
    u = (t - T_WAVE) / 1.8
    return 1400 - 1900 * ease_out(clamp(u)) if -0.2 < u < 1.3 else None

def man_screen_x(t, wx):
    """derinliği 1 olan dünya x'inin t anındaki ekran x'i"""
    (sx, sy, lz), _ = _paths(t)
    return sx + (wx - MAN[0]) * math.exp(lz)

def gust_amp(t, x):
    """ekran x'indeki ot için 34.0 cephesinin ek eğilmesi (0..1)"""
    fx = gust_front_x(t)
    if fx is None: return 0.0
    u = (t - T_WAVE) / 1.8
    env = math.sin(math.pi * clamp(u * 1.05)) ** 0.7
    return env * math.exp(-((x - fx) / 210.0) ** 2)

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


# ------------------------------------------------------------------ figür (figure.py'deki adam: aynı takke, sakal, cübbe, kuşak, ten; KF çözünürlükte)
# figure.py 2. tur değişiklikleri burada da var: çıplak ayak (ten), ayrı el parçası, duruşta ayrık ayaklar (uzak ayak skin2, görünür).
# 2. tur denetim düzeltmeleri (ana oturum öbür kopyalara yaysın):
#  - ORAN: üst kol 62 birim (eski 98), ön kol bileğe 50 (eski 102); el yarıya kadar yenin içinde. Parmak ucu yerden boyun ~%38'i
#    (uyluk ortası), dirsek ~%56, kuşak gövdede y 120–134 (eski 172–188; boyun ~%54'ü).
#  - SAKAL: elmacık altından başlar (yanak açık), favori kulağın önünde; renk 'hair'den açık, yanağa bakan kenarı taneyle geçer;
#    ince bıyık ve dudak boşluğu.
#  - YEN: bileğe doğru hafifçe açılan kumaş, dirsekte küçük kıvrım, ağız kenarında koyu kıvrım; boru değil.
#  - DURUŞ: göğüs hafif önde, bel içeride, etek hafif açılır (çok hafif S). Uzak ayak skin2 tonunda, 10 birim önde ve 2 geride.
UARM_L, FARM_L = 62.0, 50.0
def _fig_parts(k=KF):
    P_ = {}
    def sheet(w, h): return Sheet(int(w * k), int(h * k))
    def done(s, rim='gold', wd=2.2, dens=0.7, seed=3):
        a = rim_light(s.a, rim, width=wd * k, dens=dens, seed=seed)
        return rgba_img(a)
    # --- baş
    s = sheet(120, 132)
    s.shape(K(ellipse(60, 66, 34, 38), k), 'skin', sh='skin2', hi='peach', seed=3, tk=dict(r=14 * k))
    s.shape(K(poly([(90, 60), (99, 74), (91, 78)]), k), 'skin', tone=None, sh='skin2', seed=4)
    bp = path([((56, 49), (59, 48), (62, 48), (64.5, 49)), ((64.5, 49), (64, 58), (64.5, 66), (66.5, 73)),
               ((66.5, 73), (70, 80), (76, 85), (82, 87.5)), ((82, 87.5), (86, 89.5), (91, 89.5), (94.5, 91)),
               ((94.5, 91), (97.5, 97), (96.5, 105), (89.5, 111)), ((89.5, 111), (81, 116.5), (68, 116.5), (58, 111.5)),
               ((58, 111.5), (50, 105), (46, 93), (47, 82)), ((47, 82), (49, 74), (53, 62), (56, 49))])
    hh_, ww_ = s.h, s.w
    BA = mask_from(K(poly(bp), k), hh_, ww_)
    face_in = cv2.erode((mask_from(K(ellipse(60, 66, 34, 38), k), hh_, ww_) > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8))
    d_in = cv2.distanceTransform((BA > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    keep = np.where(face_in > 0, (noise_raw(hh_, ww_, 1, 55) < smooth(0.2, 3.4 * k, d_in)).astype(np.float32), 1.0).astype(np.float32)
    bcol = mix('hair', 'wood', 0.3)
    lay = grain_paint(BA * keep, bcol, t=tone_auto(BA, r=9 * k), sh='hair', sh2='deep', hi=mix('wood', 'peach', 0.3),
                      sh_rng=(0.35, 0.95), sh2_rng=(0.82, 1.0), hi_rng=(0.7, 1.0), hi_amt=0.55, seed=5)
    over(s.a, lay, 0, 0)
    s.shape(K(poly(path([((79, 83.2), (84, 80.2), (90, 79.2), (94.2, 81)), ((94.2, 81), (95, 83), (92, 85), (88, 85.2)),
                         ((88, 85.2), (84, 85.6), (80.5, 85.2), (79, 83.2))])), k), bcol, tone=None, sh='hair', sh_rng=(-1, 1), seed=6)
    s.shape(K(poly([(85.2, 87.3), (92.6, 86.9), (92.6, 88.1), (85.2, 88.6)]), k), mix('skin2', 'wood', 0.5), tone=None)     # ağız
    s.shape(K(ellipse(52, 64, 6, 9), k), 'skin2', tone=None)
    s.shape(K(poly(path([((24, 52), (24, 24), (50, 18), (64, 19)), ((64, 19), (84, 20), (98, 30), (97, 54)),
                         ((97, 54), (72, 47), (46, 47), (24, 52))])), k), 'cream', sh='peach', hi='ivory', seed=6, tk=dict(r=10 * k))
    s.shape(K(ellipse(82, 62, 2.6, 3.0), k), 'deep', tone=None)
    P_['head'] = (done(s, 'gold', 2.0, 0.55, 21), (58 * k, 116 * k))
    # --- gövde: çok hafif S (göğüs önde, bel içeride, etek açılır); kuşak yukarıda
    s = sheet(180, 372)
    robe = path([((60, 18), (84, 10), (104, 12), (116, 24)), ((116, 24), (127, 44), (132, 70), (129.5, 96)),
                 ((129.5, 96), (126.5, 112), (121.5, 124), (121.5, 146)), ((121.5, 146), (123, 228), (134, 300), (142, 352)),
                 ((142, 352), (110, 362), (60, 362), (34, 352)), ((34, 352), (39, 290), (45, 222), (47, 168)),
                 ((47, 168), (48, 146), (47, 124), (44, 104)), ((44, 104), (40, 80), (44, 42), (60, 18))])
    A = s.shape(K(poly(robe), k), 'robe', sh='robe2', sh2='deep', hi='lav', seed=7, tk=dict(r=26 * k), sh_rng=(0.3, 0.9))
    s.shape(K(poly(path([((111, 25), (118, 48), (121, 82), (119.5, 122)), ((119.5, 122), (116.8, 122)),
                         ((116.8, 122), (118, 84), (115, 50), (108.5, 27))])), k), 'robe2', tone=None)
    for (x0_, x1_, wv) in ((92, 106, 3.2), (66, 60, 2.4)):          # etekte iki yumuşak kıvrım (taneli, kontursuz)
        fold = path([((x0_, 138), (x0_ + 2, 200), ((x0_ + x1_) / 2 + 6, 280), (x1_ + 4, 350)), ((x1_ + 4, 350), (x1_ + 4 - wv * 2, 350)),
                     ((x1_ + 4 - wv * 2, 350), ((x0_ + x1_) / 2 + 6 - wv * 2, 280), (x0_ + 2 - wv, 200), (x0_ - wv, 138))])
        s.shape(K(poly(fold), k), 'robe', tone=lambda A_, xa, ya: np.full_like(A_, 0.42), sh='robe2', sh2='deep', sh_rng=(0.3, 0.9),
                sh2_rng=(0.9, 1.0), seed=17, clip=A)
    s.shape(K(poly([(38, 122), (132, 118), (132, 131.5), (38, 135.5)]), k), 'teal',
            tone=lambda A_, x, y: tone_lin(A_.shape[0], A_.shape[1], (A_.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='petrol', seed=8, clip=A)
    P_['body'] = (done(s, cn('dusk'), 2.6, 0.7, 22), (85 * k, 30 * k))
    for nm, base, sh in (('near', 'robe', 'robe2'), ('far', 'robe2', 'deep')):
        hi = 'lav' if nm == 'near' else None
        # üst kol (yen): omuzdan dirseğe hafifçe genişler; dirsekte iç yanda küçük kıvrım
        s = sheet(66, 96)
        up = path([((16, 14), (16, 3), (44, 3), (45, 14)), ((45, 14), (47.5, 36), (49.5, 58), (48.5, 72)),
                   ((48.5, 72), (47, 86), (20, 88), (14.5, 79)), ((14.5, 79), (12, 58), (13, 34), (16, 14))])
        s.shape(K(poly(up), k), base, sh=sh, sh2='deep', hi=hi, seed=11, tk=dict(r=12 * k), sh_rng=(0.32, 0.95), sh2_rng=(0.8, 1.0))
        s.shape(K(poly(path([((46, 58), (41.5, 64), (40, 71), (42.5, 78)), ((42.5, 78), (46, 72), (47.5, 66), (47, 59))])), k), sh, tone=None,
                sh='deep', sh_rng=(0.0, 1.5), seed=14)
        P_['uarm_' + nm] = (done(s, cn('dusk'), 2.2, 0.55 if nm == 'near' else 0.25, 23), (30 * k, 14 * k))
        # ön kol (yen): bileğe doğru açılan kol ağzı; ağızda ince koyu kıvrım; içte bir kumaş kıvrımı
        s = sheet(70, 92)
        fo = path([((16, 12), (16, 2), (44, 2), (44, 12)), ((44, 12), (45.5, 32), (49.5, 52), (54.5, 68)),
                   ((54.5, 68), (46.5, 75.5), (18.5, 77.5), (8.5, 70.5)), ((8.5, 70.5), (11, 52), (14, 32), (16, 12))])
        A_ = s.shape(K(poly(fo), k), base, sh=sh, sh2='deep', hi=hi, seed=12, tk=dict(r=12 * k), sh_rng=(0.32, 0.95), sh2_rng=(0.8, 1.0))
        hem = path([((8.5, 70.5), (18.5, 77.5), (46.5, 75.5), (54.5, 68)), ((54.5, 68), (53.5, 63.5)),
                    ((53.5, 63.5), (45, 70.5), (19.5, 72.5), (9.5, 65.5)), ((9.5, 65.5), (8.5, 70.5))])
        s.shape(K(poly(hem), k), sh, tone=None, sh='deep', sh_rng=(0.0, 1.8), seed=15, clip=A_)
        s.shape(K(poly(path([((17, 30), (20.5, 40), (22, 50), (20.5, 58)), ((20.5, 58), (24, 50), (24, 39), (19, 30))])), k), sh, tone=None)
        P_['farm_' + nm] = (done(s, cn('dusk'), 2.0, 0.45 if nm == 'near' else 0.2, 24), (30 * k, 10 * k))
        # el (parmaksız sade biçim): üstü (bilek) yenin içinde kalır
        s = sheet(40, 46)
        sk, sk2 = ('skin', 'skin2') if nm == 'near' else ('skin2', 'wood')
        s.shape(K(poly(path([((9, 12), (10, 4), (30, 4), (31, 12)), ((31, 12), (33, 24), (31, 36), (24, 40)),
                             ((24, 40), (17, 42), (9, 38), (8, 28)), ((8, 28), (7, 20), (8, 16), (9, 12))])), k),
                sk, sh=sk2, hi='peach' if nm == 'near' else None, seed=13, tk=dict(r=6 * k), sh_rng=(0.35, 1.0))
        P_['hand_' + nm] = (done(s, 'gold' if nm == 'near' else cn('dusk'), 1.6, 0.5 if nm == 'near' else 0.2, 26), (20 * k, 12 * k))
    for nm, sk, sk2 in (('foot', 'skin', 'skin2'), ('foot_far', 'skin2', 'wood')):     # çıplak ayak (ten rengi)
        s = sheet(72, 30)
        s.shape(K(poly(path([((6, 22), (4, 8), (20, 4), (34, 6)), ((34, 6), (52, 8), (66, 14), (66, 22)), ((66, 22), (40, 26), (20, 26), (6, 22))])), k),
                sk, sh=sk2, sh_rng=(0.4, 1), seed=14, tk=dict(r=6 * k))
        P_[nm] = (done(s, 'gold' if nm == 'foot' else cn('dusk'), 1.4, 0.45 if nm == 'foot' else 0.25, 25), (20 * k, 14 * k))
    # göz kapağı (kırpma)
    s = Sheet(int(16 * k), int(14 * k)); c = (8 * k, 7 * k)
    s.shape(ellipse(c[0], c[1], 4.6 * k, 5.2 * k), 'skin', tone=lambda A, xa, ya: np.full_like(A, 0.62), sh='skin2', hi='peach', seed=3)
    s.shape(poly([(c[0] - 3.2 * k, c[1] + 0.2 * k), (c[0] + 3.0 * k, c[1] - 0.2 * k), (c[0] + 3.0 * k, c[1] + 0.9 * k), (c[0] - 3.2 * k, c[1] + 1.1 * k)]),
            'deep', tone=None)
    P_['lid'] = (s.img(), (8 * k, 7 * k))
    return P_

FIG_NAMES = ['head', 'body', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'foot', 'foot_far', 'lid']
_FP = None
def fig_parts():
    global _FP
    if _FP is None:
        p = os.path.join(lib.ASSET_DIR, 'd_fig_meta.json')
        ok = os.path.exists(p) and all(os.path.exists(os.path.join(lib.ASSET_DIR, f'd_fig_{n}.png')) for n in FIG_NAMES)
        if ok:
            meta = json.load(open(p)); ok = all(n in meta for n in FIG_NAMES)
        if ok:
            _FP = {n: (Image.open(os.path.join(lib.ASSET_DIR, f'd_fig_{n}.png')).copy(), tuple(meta[n])) for n in FIG_NAMES}
        else:
            P_ = _fig_parts()
            for n in FIG_NAMES: P_[n][0].save(os.path.join(lib.ASSET_DIR, f'd_fig_{n}.png'))
            json.dump({n: list(P_[n][1]) for n in FIG_NAMES}, open(p, 'w'))
            _FP = P_
    return _FP

BLINKS = [29.7, 33.1, 36.2, 39.4, 42.9]
def stand_figure(pose_fn, pos, scale=0.95, depth=1.0, k=KF):
    """figure.py'deki ayakta adam (profil, sağa bakar), yüksek çözünürlüklü parçalarla. kök = ayak tabanı.
    El, yenin ARKASINDA çizilir (yarıya kadar yenin içinde). Etek akşam yeliyle çok hafif salınır."""
    P_ = fig_parts()
    root = Node(None, pos=pos, scale=scale / k, depth=depth, name='man')
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    body_y = -332 * k
    bimg, banc = P_['body']
    def bpos(t):
        p = pose_fn(t); return (p.get('dx', 0) * k, body_y + p.get('bob', 0) * k)
    shoulder = (84 * k, 52 * k)
    def arm(nm, ks, ke, kf):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]; h_img, h_anc = P_['hand_' + nm]
        hand = Node(h_img, anchor=h_anc, pos=(31 * k, (10 + FARM_L) * k), sy=lambda t: 1.0 / max(0.2, pose_fn(t).get(kf, 1.0)), name='hand_' + nm)
        sleeve = Node(f_img, pos=(0, 0))
        fa = Node(None, anchor=f_anc, pos=(30 * k, (14 + UARM_L) * k), rot=g(ke), sy=lambda t: pose_fn(t).get(kf, 1.0), children=[hand, sleeve])
        return Node(u_img, anchor=u_anc, pos=shoulder, rot=g(ks), children=[fa])
    himg, hanc = P_['head']; limg, lanc = P_['lid']
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head',
                children=[Node(limg, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))])
    body = Node(bimg, anchor=banc, pos=bpos, rot=g('lean'), sy=lambda t: pose_fn(t).get('breath', 1.0), shear=g('hem'), children=[head])
    bfar = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('far', 'sh_f', 'el_f', 'fs_f')])
    bnear = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('near', 'sh_n', 'el_n', 'fs_n')])
    fimg, fanc = P_['foot']; ffimg, ffanc = P_['foot_far']
    foot_far = Node(ffimg, anchor=ffanc, pos=(12 * k, -12 * k))       # duruş: ayaklar hafif ayrık; uzak ayak koyu tonda, ucu görünür
    foot_near = Node(fimg, anchor=fanc, pos=(1 * k, -10 * k))
    root.children = [bfar, body, foot_far, foot_near, bnear]
    return root

def wind_base(t, x=500.0):
    """sürekli akşam yeli (ekran x'inde, 0..1 civarı): sağdan sola ilerleyen yumuşak dalga"""
    return 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.1 + x / 260.0)

def pose(t):
    """ayakta; başta sofraya bakar (baş öne eğik), 35.3'te başını kaldırıp araziye bakar. Kollar gevşek, dirsekler hafif bükük
    (yakın el uyluğun önünde), nefes, ağırlık hafifçe öne. Etek akşam yeliyle çok hafif salınır."""
    br = math.sin(2 * math.pi * (t - 28.3) / 3.6)
    lift = ease((t - T_HEAD) / 0.9)
    head = lerp(11.0, -4.0, lift) + 0.6 * math.sin(2 * math.pi * t / 5.3)
    w = wind_base(t, 300) + 0.8 * gust_amp(t, 300)
    return dict(sh_n=lerp(-2.0, 0.5, lift) + 1.2 * br, el_n=-13.0 + 1.0 * br, sh_f=5.0 + 0.8 * br, el_f=-12.0,
                head=head, lean=lerp(2.6, 1.0, lift) + 0.35 * math.sin(2 * math.pi * t / 7.1), bob=-0.9 * br,
                breath=1 + 0.004 * br, hem=-0.010 * w)

# ------------------------------------------------------------------ sofra (C'deki sofranın aynısı; akşam ışığıyla)
C_SINI = (1022.0, 846.0)       # C dünyasındaki sini üst merkezi (C'nin çizimleri bu koordinatta)
C_SCALE = 0.95 / 1.5           # C'de adam 1.5 ölçekte; D'de 0.95
SOFRA = (680.0, 922.0)         # D dünyasında sini üst merkezi (ayak ile bez arasında çiçeklere yer kalsın)

# ---- C'deki sofranın yerel kopyası (shots/shot_c.py'den birebir; adlar _cs_/CS_/dc_ önekli). C değişse de D'nin sofrası değişmez.
CS_SINI_C = (1022, 846)
CS_SINI_RX, CS_SINI_RY = 206, 42
CS_SINI_GROUND = 992
CS_CLOTH_C, CS_CLOTH_RX, CS_CLOTH_RY = (1028, 990), 305, 60
_CSL = dict(madder=hx('#A8473A'), honey=hx('#B9743F'), brass=hx('#D9A441'), soup=hx('#D9773E'), date=hx('#6A3A2A'), fig=hx('#7B4A6E'), shade=hx('#18594C'))
_CSL['coral_s'] = C['coral'] * 0.62 + _CSL['madder'] * 0.38
_CSL['cream_s'] = C['cream'] * 0.7 + C['sand'] * 0.3
_CSL['madder_s'] = _CSL['madder'] * 0.8 + C['wood2'] * 0.2
_CSL['mustard_s'] = C['mustard'] * 0.8 + C['wood'] * 0.2
for _k, _v in _CSL.items(): C['dc_' + _k] = _v

def _cs_leaf_poly(cx, cy, L, wdt, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(14):
        u = i / 13; x = (u - 0.5) * L; y = math.sin(u * math.pi) * wdt * 0.5
        pts.append((x, y))
    for i in range(14):
        u = 1 - i / 13; x = (u - 0.5) * L; y = -math.sin(u * math.pi) * wdt * 0.5
        pts.append((x, y))
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]

def _cscloth():
    cx, cy = CS_CLOTH_C; rx, ry = CS_CLOTH_RX, CS_CLOTH_RY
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
    s.shape(poly(E(1.0)), 'dc_cream_s', sh='sand', sh2='peach', seed=91, **kw)
    s.shape(poly(E(0.86, 0, 0.004)), 'dc_coral_s', sh='dc_madder', sh2='wood2', seed=92, **kw)
    s.shape(poly(E(0.83, 0, 0.003)), 'dc_mustard_s', sh='wood', seed=93, **kw)
    s.shape(poly(E(0.80, 0, 0.002)), 'dc_coral_s', sh='dc_madder', sh2='wood2', seed=94, **kw)
    # krem şeritte testere dişi (sade, geometrik)
    n = 44
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 0.5) / n; am = (a0 + a1) / 2
        p = lambda a, sc: (cx - X0 + rx * sc * math.cos(a), cy - Y0 + ry * sc * math.sin(a))
        s.shape(poly([p(a0, 0.875), p(a1, 0.875), p(am, 0.955)]), 'dc_coral_s', sh='dc_madder', seed=95, **kw)
    return s.img(), (X0, Y0)

def _cssini():
    """alçak, yuvarlak ahşap sofra (sini): kalın tabla, etek (kuşak) ve dört kısa torna ayak"""
    cx, cyt = CS_SINI_C; rx, ry = CS_SINI_RX, CS_SINI_RY
    gy, lr, lry = CS_SINI_GROUND, 146, 31          # ayakların yer elipsi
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
            s.shape(poly(pts), 'dc_honey', tone=xtone(lx, 30, 0.05, 1.0), sh='wood', sh2='wood2', hi='sand', sh_rng=(0.3, 0.9),
                    sh2_rng=(0.78, 1), hi_rng=(0.85, 1), hi_amt=0.6, seed=201)
            for u in (0.2, 0.9):  # torna halkaları
                yy_ = top + u * L
                s.shape(poly([(lx - 16 - X0, yy_ - 1.8 - Y0), (lx + 16 - X0, yy_ - 1.8 - Y0), (lx + 16 - X0, yy_ + 1.8 - Y0), (lx - 16 - X0, yy_ + 1.8 - Y0)]),
                        'wood2', tone=None, sh='deep', sh_rng=(0.4, 1), seed=202)
    for th in (math.radians(245), math.radians(335)): leg(th, True)
    # etek (kuşak) — tablanın altında dar halka
    apron = ell((cx, apron_y + apron_h), arx, ary, 70, 0, math.pi) + list(reversed(ell((cx, apron_y), arx, ary, 70, 0, math.pi)))
    s.shape(poly(apron), 'wood', tone=xtone(cx, 2 * arx, 0.1, 0.95), sh='wood2', sh2='deep', hi='dc_honey', sh_rng=(0.3, 0.9),
            sh2_rng=(0.75, 1), hi_rng=(0.8, 1), hi_amt=0.5, seed=203)
    for th in (math.radians(155), math.radians(65)): leg(th, False)
    # tabla kalınlığı (yan bant) ve alt kenar gölgesi
    band = ell((cx, cyt + 20), rx, ry, 80, 0, math.pi) + list(reversed(ell((cx, cyt), rx, ry, 80, 0, math.pi)))
    s.shape(poly(band), 'wood', tone=xtone(cx, 2 * rx, 0.08, 1.0), sh='wood2', sh2='deep', hi='dc_honey', sh_rng=(0.3, 0.92),
            sh2_rng=(0.8, 1), hi_rng=(0.8, 1), hi_amt=0.55, seed=204)
    lip = ell((cx, cyt + 20), rx, ry, 80, 0.15, math.pi - 0.15) + list(reversed(ell((cx, cyt + 17), rx, ry, 80, 0.15, math.pi - 0.15)))
    s.shape(poly(lip), 'wood2', tone=None, sh='deep', sh_rng=(0, 1), gamma=1.8, seed=205)
    # üst yüzey: kenar (pervaz) + çukur tabla
    def top_tone(A, xa, ya):
        hh, ww = A.shape
        xx = np.arange(ww, dtype=np.float32)[None, :] + xa + X0
        yy = np.arange(hh, dtype=np.float32)[:, None] + ya + Y0
        return np.clip(0.68 + 0.3 * (xx - cx) / rx - 0.15 * (yy - cyt) / ry, 0, 1) * np.ones_like(A)
    s.shape(poly(ell((cx, cyt), rx, ry)), 'dc_honey', tone=top_tone, sh='wood', hi='sand', sh_rng=(0.4, 1.0), hi_rng=(0.85, 1), hi_amt=0.6, seed=206)
    s.shape(poly(ell((cx, cyt + 2), rx - 15, ry - 4.5)), 'wood', tone=top_tone, sh='wood2', sh_rng=(0.3, 1.0), seed=207)
    s.shape(poly(ell((cx, cyt + 4.5), rx - 16, ry - 5)), 'dc_honey', tone=lambda A, xa, ya: top_tone(A, xa, ya) * 0.92, sh='wood', hi='sand',
            sh_rng=(0.35, 1.0), hi_rng=(0.88, 1), hi_amt=0.35, seed=208)
    for k_, sc in enumerate((0.72, 0.5, 0.3)):
        ring_o = ell((cx + 6, cyt + 5), (rx - 16) * sc, (ry - 5) * sc)
        ring_i = ell((cx + 6, cyt + 5), (rx - 16) * sc - 2.2, (ry - 5) * sc - 0.6)
        A1 = mask_from(poly(ring_o), h, w) - mask_from(poly(ring_i), h, w)
        m = (noise_raw(h, w, k_) < 0.55).astype(np.float32)
        lay = np.zeros((h, w, 4), np.float32); lay[..., :3] = C['wood']; lay[..., 3] = np.clip(A1, 0, 1) * m * 0.5
        over(s.a, lay, 0, 0)
    return s.img(), (X0, Y0)

def _csbread():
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

def _csbowl():
    w, h = 130, 118; s = Sheet(w, h); cx, rim = 62, 70
    s.shape(ellipse(cx + 4, rim + 34, 40, 7), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=120)
    # nar (arkada) ve nar (önde), üzüm salkımı sağa sarkar
    def pomegranate(x, y, r, seed):
        s.shape(ellipse(x, y, r, r * 0.95), 'coral', sh='dc_madder', sh2='plum', hi='cream', sh_rng=(0.3, 0.9), sh2_rng=(0.7, 1), hi_rng=(0.85, 1),
                hi_amt=0.75, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - 6, y - r + 3), (x - 7, y - r - 6), (x - 3, y - r - 3), (x, y - r - 8), (x + 3, y - r - 3), (x + 7, y - r - 6), (x + 6, y - r + 3)]),
                'dc_madder', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=seed + 1)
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

def _csibrik():
    w, h = 150, 170; s = Sheet(w, h); cx, by = 64, 160
    s.shape(ellipse(cx + 6, by, 34, 6), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=140)
    # kulp (arkada, solda)
    s.shape(poly(path([((cx - 20, by - 112), (cx - 56, by - 118), (cx - 60, by - 70), (cx - 30, by - 52)),
                       ((cx - 30, by - 52), (cx - 34, by - 60), (cx - 50, by - 76), (cx - 46, by - 100)),
                       ((cx - 46, by - 100), (cx - 42, by - 110), (cx - 30, by - 106), (cx - 20, by - 104))])),
            'dc_brass', tone=None, sh='wood', sh_rng=(0.0, 1.0), gamma=1.4, seed=141)
    # emzik (lüle): gövdenin altından sağ yukarı kıvrılır
    s.shape(poly(path([((cx + 22, by - 40), (cx + 50, by - 54), (cx + 64, by - 96), (cx + 82, by - 118)),
                       ((cx + 82, by - 118), (cx + 86, by - 116), (cx + 88, by - 112), (cx + 86, by - 110)),
                       ((cx + 86, by - 110), (cx + 72, by - 90), (cx + 60, by - 52), (cx + 26, by - 28))])),
            'dc_brass', tk=dict(r=5), sh='wood', hi='cream', sh_rng=(0.4, 1.0), hi_rng=(0.8, 1), hi_amt=0.6, seed=142)
    # gövde: armut biçimi
    body = path([((cx - 6, by - 2), (cx - 34, by - 4), (cx - 40, by - 34), (cx - 34, by - 56)),
                 ((cx - 34, by - 56), (cx - 26, by - 76), (cx - 12, by - 86), (cx - 11, by - 108)),
                 ((cx - 11, by - 108), (cx - 4, by - 110), (cx + 4, by - 110), (cx + 11, by - 108)),
                 ((cx + 11, by - 108), (cx + 12, by - 86), (cx + 26, by - 76), (cx + 34, by - 56)),
                 ((cx + 34, by - 56), (cx + 40, by - 34), (cx + 34, by - 4), (cx + 6, by - 2))])
    s.shape(poly(body), 'dc_brass', sh='wood', sh2='wood2', hi='cream', sh_rng=(0.35, 0.95), sh2_rng=(0.8, 1), hi_rng=(0.8, 1), hi_amt=0.8,
            seed=143, tk=dict(r=16))
    # boyun bileziği, kaide, kapak ve topuz
    s.shape(poly([(cx - 13, by - 104), (cx + 13, by - 104), (cx + 14, by - 98), (cx - 14, by - 98)]), 'wood', tone=None, sh='wood2', seed=144)
    s.shape(poly([(cx - 22, by - 6), (cx + 22, by - 6), (cx + 26, by), (cx - 26, by)]), 'wood', tone=None, sh='wood2', sh_rng=(0.2, 1), seed=145)
    s.shape(poly(path([((cx - 16, by - 108), (cx - 14, by - 126), (cx + 14, by - 126), (cx + 16, by - 108))])), 'dc_brass', sh='wood', hi='cream',
            hi_amt=0.6, seed=146, tk=dict(r=8))
    s.shape(ellipse(cx, by - 130, 5, 6), 'dc_brass', sh='wood', hi='cream', hi_amt=0.8, seed=147, tk=dict(r=3))
    # gövdede sade bir bant (yazı yok)
    s.shape(poly(path([((cx - 39, by - 40), (cx - 20, by - 44), (cx + 20, by - 44), (cx + 39, by - 40)),
                       ((cx + 39, by - 36), (cx + 20, by - 40), (cx - 20, by - 40), (cx - 39, by - 36))])), 'wood', tone=None, sh='wood2',
            sh_rng=(0, 1), gamma=1.6, seed=148)
    return s.img(), (cx, by)

def _csplate():
    w, h = 130, 70; s = Sheet(w, h); cx, by = 62, 54
    s.shape(ellipse(cx + 4, by + 2, 50, 9), 'wood', tone=lambda A, xa, ya: np.full_like(A, 0.25), sh='wood2', sh_rng=(0.2, 0.9), seed=150)
    s.shape(ellipse(cx, by - 4, 50, 12), 'cream', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.9 + 0.1,
            sh='sand', sh2='peach', sh_rng=(0.4, 1), sh2_rng=(0.85, 1), seed=151)
    s.shape(ellipse(cx, by - 5, 44, 9.5), 'indigo', tone=None, sh='deep', sh_rng=(0, 1), gamma=2, seed=152)
    s.shape(ellipse(cx, by - 4.5, 41.5, 8.5), 'ivory', tone=lambda A, xa, ya: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])) * 0.8 + 0.2,
            sh='sand', sh_rng=(0.45, 1), seed=153)
    # hurmalar
    for i, (x, y, a) in enumerate([(cx - 22, by - 10, -18), (cx - 8, by - 6, 8), (cx - 28, by - 3, 4), (cx + 2, by - 13, -24)]):
        s.shape(poly(_cs_leaf_poly(x, y, 26, 12, a)), 'dc_date', sh='wood2', sh2='deep', hi='bread', sh_rng=(0.3, 0.9), hi_rng=(0.82, 1), hi_amt=0.85,
                seed=154 + i % 3, tk=dict(r=5))
    # incirler (biri yarım)
    def fig(x, y, r, seed):
        s.shape(poly(path([((x, y - r * 1.5), (x + r * 0.4, y - r * 1.1), (x + r * 1.1, y - r * 0.6), (x + r, y)),
                           ((x + r, y), (x + r * 0.9, y + r * 0.9), (x - r * 0.9, y + r * 0.9), (x - r, y)),
                           ((x - r, y), (x - r * 1.1, y - r * 0.6), (x - r * 0.4, y - r * 1.1), (x, y - r * 1.5))])),
                'dc_fig', sh='plum', sh2='deep', hi='lav', sh_rng=(0.3, 0.9), hi_rng=(0.82, 1), hi_amt=0.8, seed=seed, tk=dict(r=r * 0.6))
        s.shape(poly([(x - 1.5, y - r * 1.5), (x + 1.5, y - r * 1.5), (x + 2.5, y - r * 1.9), (x + 0.5, y - r * 1.9)]), 'leaf2', tone=None)
    fig(cx + 22, by - 10, 12, 157)
    fig(cx + 36, by - 6, 11, 158)
    s.shape(ellipse(cx + 12, by - 2, 11, 7), 'dc_fig', tone=None, sh='plum', seed=159)
    s.shape(ellipse(cx + 12, by - 3, 8.5, 5), 'rose', tone=None, sh='coral', sh_rng=(0.0, 1.0), gamma=0.8, seed=160)
    s.shape(ellipse(cx + 12, by - 3, 3.5, 2), 'cream', tone=None)
    return s.img(), (cx, by + 4)


def _warm_img(img, k=0.18, rim=True, seed=5, wd=2.6, rc='gold', dens=0.55):
    a = np.asarray(img, np.float32) / 255.0
    a = a.copy()
    a[..., :3] = np.clip(a[..., :3] * (1 - k) + a[..., :3] * np.array([1.10, 0.98, 0.80], np.float32) * k, 0, 1)
    if rim: a = rim_light(a, rc, width=wd, dens=dens, seed=seed)
    return rgba_img(a)

def sofra_nodes():
    def grab(nm, fn, rim=True, rc='gold'):
        def mk():
            img, o = fn()
            return _warm_img(img, rim=rim, rc=rc), dict(o=list(o))
        return cached('d_' + nm, mk, meta=True)
    cloth, co = grab('cloth', _cscloth, rc='ivory')
    sini, so = grab('sini', _cssini, rc='sand')
    kids = [Node(cloth, pos=tuple(co['o'])), Node(sini, pos=tuple(so['o']))]
    sp = lambda u, v: (C_SINI[0] + u * (206 - 18), C_SINI[1] + v * (42 - 5))
    foods = [('bowl', _csbowl, sp(-0.25, -0.5)), ('ibrik', _csibrik, sp(0.5, -0.62)),
             ('bread', _csbread, sp(-0.55, 0.28)), ('plate', _csplate, sp(0.55, 0.3))]
    for nm, fn, (fx, fy) in sorted(foods, key=lambda f: f[2][1]):
        img, m = cached('d_' + nm, lambda fn=fn: (lambda r: (_warm_img(r[0], rc='gold' if nm != 'plate' else 'ivory'), dict(a=list(r[1]))))(fn()), meta=True)
        kids.append(Node(img, anchor=tuple(m['a']), pos=(fx, fy)))
    return Node(None, pos=SOFRA, anchor=C_SINI, scale=C_SCALE, children=kids, name='sofra')


# ------------------------------------------------------------------ gök
SKY_BOX = (-420, -680, 1520, 1260)      # K2 ekran koordinatı
def _sky():
    """sakin bölgeler, dar tane geçişleri: tepe gece-çivit, lavanta, alaca, şeftali; ufukta altın, sağda krem parıltı"""
    x0, y0, x1, y1 = SKY_BOX; w, h = x1 - x0, y1 - y0
    yy = (np.arange(h, dtype=np.float32)[:, None] + y0) * np.ones((1, w), np.float32)
    xx = (np.arange(w, dtype=np.float32)[None, :] + x0) * np.ones((h, 1), np.float32)
    xr = smooth(-300, 1300, xx)
    glow = np.exp(-(((xx - 1070) / 470) ** 2 + ((yy - HY) / 100) ** 2))
    core = np.exp(-(((xx - 1090) / 230) ** 2 + ((yy - HY + 6) / 40) ** 2))
    L = [
        (cn('dusk'), smooth(HY - 170, HY - 222, yy), 20),
        ('lav', smooth(HY - 292, HY - 344, yy), 21),
        ('indigo', smooth(HY - 395, HY - 458, yy), 22),
        ('night', smooth(HY - 560, HY - 700, yy), 23),
        ('gold', smooth(HY - 74, HY - 12, yy) * (0.22 + 0.78 * xr) * smooth(HY + 95, HY + 7, yy), 24),
        ('cream', smooth(0.18, 0.75, glow) * smooth(HY - 230, HY - 40, yy), 25),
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
HOR_BOX = (-460, 200, 1560, 640)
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
    range_([(-300, HY - 97, 250), (-40, HY - 121, 300), (240, HY - 85, 230), (470, HY - 63, 190), (650, HY - 39, 140)], HY + 4, cn('mtn1'), 'indigo', 'peach', 31, 0.42)
    range_([(-380, HY - 57, 190), (-150, HY - 75, 210), (100, HY - 51, 180), (330, HY - 31, 150)], HY + 6, cn('mtn2'), 'night', 'rose', 33, 0.22)
    # deniz: ince şerit; ufuk çizgisi keskin, parıltının altında altın ışıltı yolu
    yy = np.broadcast_to(ysA, (h, w)); xx = np.broadcast_to(xsA[None, :], (h, w))
    A = ((yy >= HY) & (xx > 300)).astype(np.float32) * smooth(300, 420, xx)
    dd = np.maximum(yy - HY, 0)
    pth = np.exp(-((xx - 1085 + dd * 0.5) / (55 + dd * 2.5)) ** 2)
    streak = (0.5 + 0.5 * np.sin(dd * 2.1 + np.sin(xx / 11) * 1.6)) ** 4
    L = [('lav', smooth(HY + 2, HY + 18, yy) * 0.6 * (1 - pth), 40), ('indigo', smooth(HY + 22, HY + 60, yy) * 0.28 * (1 - pth), 41),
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
POOL_FAR = [('wheat', 3), ('green', 3), ('olive', 3), ('stubble', 1.2), ('orchard', 1.2), ('lav', 0.3)]     # uzakta sürülmüş tarla yok (ince çizgi titreşimi)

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
               bumps=(), lit_k=1.0, rim=1.0, grade=0.3, uref=700.0, crop_name=None, soften=None):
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
        cm[np.isin(tmap, ['green', 'olive', 'pasture', 'vine', 'bloom'])] = 2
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
    if soften is not None:       # hava perspektifi: tane karşıtlığı uzakta/üstte azalır (adam değerce ayrışsın)
        sf = soften(dv) if callable(soften) else soften
        bl = cv2.GaussianBlur(rgb, (0, 0), 2.0)
        rgb = bl + (rgb - bl) * (np.asarray(sf, np.float32)[..., None] if np.ndim(sf) else sf)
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
PLAIN_BOX = (-420, int(HY - 25), 1560, int(HY + 355))
def _plain_ridge(xs):
    coast = HY + 3 + 2 * np.sin(xs / 90) + 1.5 * np.sin(xs / 31)
    sea = HY + 4 + 13 * smooth(300, 520, xs) + 4 * np.sin(xs / 140) * smooth(300, 520, xs)
    return np.where(xs < 300, coast, sea).astype(np.float32)
def _plain():
    def extra(arr, x0, y0, cell, tmap, rng, meta):
        for i in range(30):      # uzak kasaba (kıyıda)
            x = 840 + rng.normal() * 34 - x0; y = HY + 27 + abs(rng.normal()) * 6 - y0
            xi, yi = int(x), int(y)
            if 0 <= xi < arr.shape[1] - 2 and 0 <= yi < arr.shape[0] - 2:
                arr[yi:yi + 2, xi:xi + 2, :3] = C['cream'] if i % 3 else C['coral']
        scatter_trees(arr, x0, y0, cell, tmap, rng, lambda y: 0.32 + (y - HY) / 330, hedge_n=160, sp=(14, 7),
                      kinds=(('round', 2), ('cypress', 1), ('poplar', 0.6)))
    rows = [(5, (40, 110), 1), (12, (50, 140), 1), (22, (60, 160), 1), (38, (70, 190), 1), (60, (90, 230), 1), (95, (100, 260), 1.6), (400, (120, 300), 1.6)]
    rivers = [([(1010, HY + 18), (960, HY + 25), (905, HY + 33), (930, HY + 45), (880, HY + 61), (800, HY + 77), (760, HY + 95), (700, HY + 115), (640, HY + 145)], 3, 9)]
    arr, meta = paint_land(PLAIN_BOX, _plain_ridge, rows, (560, HY - 245), seed=110, haze=0.44, haze_top=0.24, rivers=rivers, extra=extra,
                           pool=POOL_FAR, rim=0.0, grade=0.35, uref=HY + 155, crop_name='d_plaincrop', soften=0.68)
    return rgba_img(arr), meta

# ---- orta tepeler (D_MID): köy burada
MID_BOX = (-420, int(HY + 15), 1560, int(HY + 515))
def _mid_ridge(xs):
    return (HY + 95 - 24 * np.exp(-((xs - 660) / 250) ** 2) + 14 * np.sin(xs / 210 + 0.8) + 6 * np.sin(xs / 77 + 1.9)
            + 16 * smooth(900, 1300, xs) - 10 * smooth(-100, -400, xs)).astype(np.float32)
VILLAGE = [(600, 510, 'coral'), (622, 506, 'coral'), (646, 509, 'd_madder'), (575, 520, 'coral'), (612, 525, 'coral'), (640, 528, 'coral'),
           (668, 521, 'coral'), (692, 516, 'd_madder'), (590, 540, 'coral'), (628, 544, 'coral'), (660, 541, 'd_madder'), (700, 535, 'coral'),
           (720, 528, 'coral'), (552, 535, 'coral')]
def _mid():
    def extra(arr, x0, y0, cell, tmap, rng, meta):
        scatter_trees(arr, x0, y0, cell, tmap, rng, lambda y: 0.6 + (y - 500) / 250, hedge_n=110, sp=(15, 8), fruit=['coral', 'mustard'],
                      kinds=(('round', 2), ('cypress', 1.2), ('poplar', 0.8)))
        wins = []
        mq = _mosque()
        stamp(arr, _shadow_blob(30, 3.5, 0.75, 'petrol', 5, 0.75), 650 - x0 - 22, 503 - y0, 0.5, 0.5)
        stamp(arr, mq, 650 - x0, 503 - y0, 0.3, 1.0)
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
            x = 640 + math.cos(a) * (95 + rng.random() * 40) - x0; y = 528 + math.sin(a) * 24 - y0
            put_tree(arr, 'cypress' if j % 3 == 0 else 'round', x, y, 5 + rng.random() * 2, 700 + j)
    rows = [(9, (60, 150), 1), (21, (80, 190), 1), (38, (90, 220), 1.6), (62, (110, 260), 1.6), (96, (130, 300), 2), (150, (150, 340), 2), (900, (170, 380), 2)]
    rivers = [([(1300, 525), (1180, 544), (1060, 564), (990, 586), (1030, 612), (960, 640), (900, 680), (860, 740)], 5, 13)]
    force = [(640, 520, 'green'), (690, 570, 'wheat'), (520, 580, 'olive'), (470, 540, 'orchard'), (820, 580, 'vine'), (300, 560, 'wheat'),
             (150, 580, 'orchard'), (380, 640, 'green'), (560, 640, 'stubble'), (880, 530, 'olive'), (240, 520, 'green')]
    bumps = [(680, 30, 260, 60, 18), (180, 70, 200, 70, 14), (1050, 60, 220, 60, 12), (420, 140, 260, 90, 14)]
    arr, meta = paint_land(MID_BOX, _mid_ridge, rows, (560, HY - 165), seed=220, haze=0.2, haze_top=0.26, rivers=rivers, force=force, extra=extra,
                           crop_name='d_midcrop', bumps=bumps, grade=0.32, uref=HY + 155, soften=0.74)
    return rgba_img(arr), meta

# ---- yakın vadi (D_NEAR): buğday ve ekin yığınları, bağ, bahçe ve kovanlar, mera, ırmak
NEAR_BOX = (-420, int(HY + 155), 1560, int(HY + 895))
def _near_ridge(xs):
    return (HY + 227 + 14 * np.sin(xs / 260 + 2.2) + 7 * np.sin(xs / 95 + 0.3) - 24 * np.exp(-((xs - 120) / 220) ** 2)
            + 20 * smooth(1000, 1450, xs)).astype(np.float32)
WHEAT_PT = (800, 930)
PASTURE = (820, 776)          # K1 kadrajında sofranın (ibrik, kâse) üstüne binmesin
HIVES = (196, 968)
def _near():
    def extra(arr, x0, y0, cell, tmap, rng, meta):
        # ekin yığınları: biçilmiş tarlada
        hs = _haystack(7.5)
        for c_ in np.unique(cell[tmap == 'stubble'])[:7]:
            ys2, xs2 = np.nonzero(cell == c_)
            for q in range(7):
                j = rng.integers(0, len(xs2))
                x, y = xs2[j], ys2[j]
                if cell[min(cell.shape[0] - 1, y + 3), x] != c_: continue
                sc = 0.75 + (y + y0 - 650) / 300
                stamp(arr, _shadow_blob(9 * sc, 1.6 * sc, 0.8, 'petrol', 40 + q, 0.85), x - 8 * sc, y + 0.5, 0.5, 0.5)
                stamp(arr, hs if sc > 0.95 else np.asarray(rgba_img(hs).resize((max(2, int(hs.shape[1] * sc)), max(2, int(hs.shape[0] * sc))), Image.LANCZOS), np.float32) / 255.0,
                      x, y + 1, 0.5, 1.0)
        scatter_trees(arr, x0, y0, cell, tmap, rng, lambda y: 0.85 + (y - 650) / 260, hedge_n=190, sp=(17, 9), fruit=['coral', 'mustard', 'coral'],
                      kinds=(('round', 2), ('cypress', 0.8), ('poplar', 1.0)))
        # kovanlar: meyve bahçesinin önünde, iki sıra saman kovan
        sk = _skep(r=5.0)
        bx_, by_ = HIVES[0] - x0, HIVES[1] - y0
        for row_ in range(2):
            yb = by_ + row_ * 9
            stamp(arr, _shadow_blob(40, 2.8, 0.85, 'petrol', 31 + row_, 0.85), bx_ - 22, yb + 1, 0.5, 0.5)
            arr[int(yb):int(yb) + 2, int(bx_ - 26):int(bx_ + 30), :3] = C['wood2']
            for i in range(5):
                stamp(arr, sk, bx_ - 21 + i * 11.5 + row_ * 5, yb, 0.5, 1.0)
        # ırmak boyu kavaklar
        rv = np.array(meta['rivers'][0], np.float32)
        for i in range(1, len(rv) - 1, 2):
            p = rv[i]
            if p[1] < 680 or p[1] > 1000: continue
            put_tree(arr, 'poplar', p[0] - x0 + 26, p[1] - y0 - 2, 6.0 * (0.85 + (p[1] - 650) / 260), 900 + i)
        # buğday tarlası maskesi (34.0 rüzgâr dalgası için)
        c_ = int(cell[int(WHEAT_PT[1] - y0), int(WHEAT_PT[0] - x0)])
        m = (cell == c_).astype(np.float32) * (arr[..., 3] > 0.5)
        ys2, xs2 = np.nonzero(m)
        meta['wheat'] = [int(xs2.min()), int(ys2.min()), int(xs2.max()) + 1, int(ys2.max()) + 1]
        np.save(os.path.join(lib.ASSET_DIR, 'd_wheatmask.npy'), m[ys2.min():ys2.max() + 1, xs2.min():xs2.max() + 1].astype(np.uint8))
    rows = [(12, (60, 130), 1.6), (28, (70, 150), 1.6), (50, (80, 170), 2), (80, (90, 190), 2), (118, (100, 210), 2), (164, (110, 225), 2),
            (218, (115, 235), 2.2), (282, (120, 240), 2.2), (356, (130, 250), 2.4), (900, (140, 260), 2.4)]
    rivers = [([(905, 650), (870, 690), (935, 732), (1010, 770), (985, 822), (1060, 880), (1125, 950), (1180, 1040), (1220, 1160)], 6, 30)]
    force = [(WHEAT_PT[0], WHEAT_PT[1], 'wheat'), (PASTURE[0], PASTURE[1], 'pasture'), (130, 930, 'orchard'), (950, 800, 'stubble'),
             (420, 760, 'vine'), (300, 700, 'green'), (700, 700, 'green'), (540, 700, 'bloom'), (130, 770, 'olive'), (860, 690, 'plow'),
             (240, 850, 'olive'), (1040, 920, 'green'), (200, 790, 'green'), (60, 830, 'olive'), (380, 900, 'green'), (100, 890, 'green'), (250, 905, 'olive'), (40, 994, 'green'), (190, 994, 'pasture'), (330, 996, 'green'), (470, 996, 'olive'), (640, 996, 'green'), (820, 996, 'pasture'), (1000, 994, 'green'), (1160, 994, 'olive'), (40, 690, 'wheat'), (760, 760, 'olive'), (480, 830, 'wheat'), (1050, 700, 'orchard'),
             (200, 665, 'stubble'), (620, 665, 'wheat'), (960, 660, 'vine'), (330, 790, 'green'), (-200, 900, 'vine'), (1300, 900, 'orchard'),
             (1250, 760, 'wheat'), (-150, 760, 'green')]
    bumps = [(300, 80, 260, 70, 18), (900, 60, 240, 60, 16), (620, 200, 300, 110, 22), (1250, 140, 260, 90, 18)]
    arr, meta = paint_land(NEAR_BOX, _near_ridge, rows, (560, HY - 125), seed=330, haze=0.07, haze_top=0.2, rivers=rivers, force=force, extra=extra,
                           crop_name='d_nearcrop', bumps=bumps, grade=0.3, uref=HY + 155,
                           soften=lambda dv: 0.76 + 0.2 * smooth(0, 420, dv))
    return rgba_img(arr), meta

# ------------------------------------------------------------------ tepe başı ve yamaç (dünya koordinatı, d=1)
# Tepe gerçek bir tepe: sırt adamın durduğu yerde en yüksek; sofranın sağından vadiye doğru (ve solda hafifçe) kavisle iner.
# Kamera tarafı (mana bandı) yamacın gölgedeki yüzü: düşük karşıtlıklı büyük yumuşak değer biçimleri (adamın ayağından aşağı
# kıvrılan patika, petrol çukurlar, zeytin omuzlar). Yamaç aşağı doğru zenginleşir (ot çizgileri, öbekler); üstündeki nesneler
# yamaçla aynı düzlemde (d=1) durur, köşelerde yakın düzlem kütleleri (d=1.4) gerçek paralaksla kayar. Ön plan şeridi yok.
def crest_y(x):
    x = np.asarray(x, np.float32)
    u = np.maximum(0.0, x - 880.0); v = np.maximum(0.0, 250.0 - x)
    dr = 82.0 * (1 - np.exp(-(u * u) / (u + 300.0) / 600.0))
    dl = 34.0 * (1 - np.exp(-(v * v) / (v + 200.0) / 420.0))
    return (996 + 2.2 * np.sin(x / 47 + 0.4) + 1.3 * np.sin(x / 17) + dr + dl).astype(np.float32)

PATH_PTS = [(398, 1000), (388, 1032), (356, 1084), (338, 1152), (356, 1232), (340, 1330), (286, 1450), (226, 1580), (152, 1742),
            (62, 1950), (-60, 2250), (-190, 2620), (-260, 2840)]
def path_w(y): return 24.0 + 0.075 * np.clip(np.asarray(y, np.float32) - 1000.0, 0, None)
_PATHC = None
def path_cx(y):
    global _PATHC
    if _PATHC is None: _PATHC = catmull(PATH_PTS, 24)
    return np.interp(y, _PATHC[:, 1], _PATHC[:, 0])

BLOBS = [  # (x, y, rx, ry, genlik): bant bölgesinde (y<1610) küçük, aşağıda büyük
    (640, 1170, 300, 100, 0.09), (120, 1250, 250, 110, -0.08), (940, 1400, 380, 140, -0.09), (560, 1545, 300, 110, 0.08),
    (1350, 1180, 420, 150, 0.08), (1620, 1520, 450, 190, -0.08), (-120, 1450, 300, 150, 0.06),
    (760, 1900, 420, 190, 0.12), (1250, 2150, 500, 240, -0.12), (330, 2280, 400, 220, 0.10), (1750, 2000, 520, 260, 0.10),
    (950, 2560, 600, 260, -0.11), (-150, 2050, 380, 220, -0.08), (1900, 2500, 500, 250, 0.09)]
FOLDS = [(118, 34, 0.09, 820, 380), (250, 52, 0.14, 160, 430), (300, 60, 0.13, 1420, 560), (470, 66, 0.13, 900, 620),
         (640, 74, 0.12, 260, 520), (800, 90, 0.12, 1500, 700)]
def slope_tone(xs, ys):
    d = ys - crest_y(xs)[None, :]
    t = (0.80 - 0.30 * smooth(3, 40, d) - 0.08 * smooth(40, 220, d) - 0.04 * smooth(220, 600, d)
         + 0.05 * smooth(700, 1500, d) + 0.03 * smooth(1500, 2200, d))
    X = xs[None, :]
    for (bx, by, rx, ry, a) in BLOBS:
        t = t + a * np.exp(-((X - bx) / rx) ** 2 - ((ys - by) / ry) ** 2)
    for (dc, wd, a, xc, xw) in FOLDS:       # tepenin yumuşak kıvrımları: üstte açık rulo, altında koyu kırışık (sırta paralel yaylar)
        f = np.exp(-((d - dc + wd * 0.55) / wd) ** 2) - 0.85 * np.exp(-((d - dc - wd * 0.55) / (wd * 0.75)) ** 2)
        t = t + a * f * np.exp(-((X - xc) / xw) ** 2)
    return t.astype(np.float32), d

def _streaks(lay, ys, k, seed, specs):
    """kısa dikey ot çizgileri (aşağı doğru uzun ve sık): specs [(renk, yoğunluk alanı, boy)]"""
    h, w = lay.shape[:2]
    for j, (cc, dens, L) in enumerate(specs):
        Lp = max(3, int(L * k))
        nv = cv2.blur(noise_raw(h, w, (seed + j) % 4, seed + 11 * j), (1, Lp))
        thr = 0.5 + 2.1 * 0.2887 / math.sqrt(Lp)
        m = (nv > thr) & (noise_raw(h, w, (seed + j + 1) % 4, seed + 7 * j) < np.broadcast_to(dens, (h, w)) * 40)
        lay[m, :3] = col(cc)
    return lay

_TUFTSPR = None
def _tuft_sprites():
    global _TUFTSPR
    if _TUFTSPR is None:
        out = []
        for j in range(6):
            a = np.asarray(_fg_tuft(1300 + j, 26 + 6 * (j % 3), 20 + 5 * (j % 2), 'petrol' if j % 2 else cn('shade'), 'deep', 'leaf2', cn('olive'), k=1.0, n=5),
                           np.float32) / 255.0
            out.append(a)
        _TUFTSPR = out
    return _TUFTSPR

def paint_slope(box, k, seed, top=False):
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    xs = (np.arange(w, dtype=np.float32) / k + x0)
    ys = (np.arange(h, dtype=np.float32)[:, None] / k + y0)
    t, d = slope_tone(xs, ys)
    if top:
        cr = crest_y(xs)
        blades = (2.0 * np.abs(np.sin(xs * 0.9)) ** 6 + 1.5 * np.abs(np.sin(xs * 0.37 + 1)) ** 8)
        A = smooth(-0.5 / k, 0.5 / k, ys - (cr - blades)[None, :])
        A = A * np.where(noise_raw(h, w, 3, seed + 5) < smooth(y1, y1 - 30, ys), 1.0, 0.0)       # alt kenar: alttaki parçaya taneli geçiş
    else:
        A = np.ones((h, w), np.float32)
    A = A.astype(np.float32)
    lay = grain_paint(A, 'leaf2', t=np.clip(t, 0, 1), sh='petrol', sh2='deep', hi=cn('olive'), sh_rng=(0.2, 0.66), sh2_rng=(0.74, 1.0),
                      hi_rng=(0.66, 1.0), hi_amt=0.9, seed=seed, soft=0.0)
    # patika: adamın ayağından aşağı kıvrılır; bantta düşük karşıtlık, aşağıda belirgin
    cxp = path_cx(ys[:, 0])[:, None]
    hw = path_w(ys) / 2 + (3.0 * np.sin(ys / 37 + 1.3) + 2.0 * np.sin(ys / 13)) * smooth(1080, 1500, ys)
    soft_ = smooth(hw + 5.5, hw - 5.5, np.abs(xs[None, :] - cxp)) * smooth(1001, 1016, ys)
    PA = (noise(h, w, seed + 30) < soft_).astype(np.float32) * (A > 0.5)
    rel = np.abs(xs[None, :] - cxp) / np.maximum(hw, 1.0)
    tp = np.clip(0.33 + 0.5 * smooth(1560, 2200, ys) + 0.45 * (1 - smooth(0, 45, d)) + 0.08 * (1 - smooth(0.0, 0.55, rel))
                 - 0.10 * smooth(0.55, 1.0, rel), 0, 1)
    play = grain_paint(PA, cn('trail'), t=tp, sh='petrol', sh2='deep', hi=cn('trailhi'), sh_rng=(0.45, 0.95), sh2_rng=(0.85, 1.0),
                       hi_rng=(0.55, 1.0), hi_amt=0.75, seed=seed + 31, soft=0.0)
    m = PA > 0.5
    lay[m, :3] = play[m, :3]
    # ot çizgileri: bantta çok seyrek ve koyu; aşağıda sık, zeytin uçlu
    lay = _streaks(lay, ys, k, seed + 40, [('deep', 0.012 + 0.05 * smooth(1450, 2400, ys), 6 + 8 * float(top is False)),
                                           ('petrol', 0.010 + 0.04 * smooth(1350, 2300, ys), 5),
                                           ('leaf2', 0.010 * smooth(40, 120, d), 6),
                                           (cn('olive'), 0.045 * smooth(1650, 2500, ys), 5 + 5 * float(top is False))])
    # alt yamaçta küçük, koyu ot öbekleri (salınmaz; zemin dokusu)
    if not top:
        rng = np.random.default_rng(seed + 50)
        spr = _tuft_sprites()
        for _ in range(int(w * h / k / k / 5200)):
            X = rng.uniform(x0, x1); Y = rng.uniform(max(y0, 1560), y1)
            if abs(X - float(path_cx(Y))) < float(path_w(Y)) / 2 + 6: continue
            sc = 0.7 + 1.1 * float(smooth(1560, 2800, Y)) * (0.8 + 0.4 * rng.random())
            a_ = spr[int(rng.integers(0, len(spr)))]
            sz = (max(2, int(a_.shape[1] * sc * k)), max(2, int(a_.shape[0] * sc * k)))
            a2 = cv2.resize(a_, sz, interpolation=cv2.INTER_AREA)
            stamp(lay, a2, (X - x0) * k, (Y - y0) * k, 0.5, 1.0)
    if top:     # sırtta son ışık: altın/hardal tane (kontursuz)
        rimd = np.exp(-np.clip(d, 0, None) / 6.0) * (A > 0.3)
        lay[noise(h, w, seed + 60) < rimd * 0.85, :3] = C['mustard']
        lay[noise(h, w, seed + 61) < rimd ** 2 * 0.65, :3] = C['gold']
    lay[..., :3] = cv2.GaussianBlur(lay[..., :3], (0, 0), 0.42)
    lay[..., 3] = A
    return rgba_img(lay)

SLOPE_TOP = (-200, 930, 2300, 1730)
SLOPE_LOW = (-360, 1690, 2460, 2830)
KS_TOP, KS_LOW = 1.5, 1.2

FGK = 1.15                       # yardımcı sprite çözünürlüğü (varsayılan)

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

def _fg_tuft(seed, w, h, base, sh, rim, rim2, k=FGK, n=None, wide=1.0, sh2='deep', tip=None):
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

def _fg_plant(seed, w, h, k=FGK):
    """en öndeki geniş yapraklı bitki (kuzukulağı/sinirotu benzeri): koyu, sinirli, sağ üst kenarı altın; arada kalın otlar"""
    sc = 2.0
    W_, H_ = int(w * k * sc), int(h * k * sc)
    s = Sheet(W_, H_)
    rng = np.random.default_rng(seed)
    bx, by = W_ / 2, H_ - 2
    for j in range(4):           # arkada kalın otlar
        pts = _blade_pts(bx + (rng.random() - 0.5) * W_ * 0.3, by, H_ * (0.75 + 0.25 * rng.random()), W_ * 0.05, (rng.random() - 0.6) * W_ * 0.5,
                         (rng.random() - 0.5) * W_ * 0.08)
        s.shape(poly(pts), 'petrol', sh='deep', sh_rng=(0.3, 0.9), seed=seed + 40 + j, tk=dict(r=W_ * 0.02, vert=0.5))
    angs = sorted([-82, -60, -36, -12, 12, 36, 60, 82], key=lambda a: abs(a), reverse=True)
    for j, ang in enumerate(angs):
        L = H_ * (0.62 + 0.25 * rng.random()) * (1 - 0.28 * abs(ang) / 82)
        wd = L * (0.27 + 0.05 * rng.random())
        pts = _leaf_pts(bx + ang * W_ * 0.0025, by, L, wd, ang + (rng.random() - 0.5) * 8, 20, rnd=True)
        A = s.shape(poly(pts), cn('shade'), sh='petrol', sh2='deep', hi='leaf2', sh_rng=(0.3, 0.85), sh2_rng=(0.66, 1.0), hi_rng=(0.75, 1.0),
                    hi_amt=0.6, seed=seed + j, tk=dict(r=wd * 0.5, vert=0.4))
        a_ = math.radians(ang); ux, uy = math.sin(a_), -math.cos(a_); vx, vy = -uy, ux
        bx2 = bx + ang * W_ * 0.0025
        for off in (-0.42, 0.0, 0.42):        # sinirotu: paralel damarlar
            rib = [(bx2 + ux * L * u + vx * wd * off * math.sin(math.pi * min(1, u * 1.1)), by + uy * L * u + vy * wd * off * math.sin(math.pi * min(1, u * 1.1)))
                   for u in np.linspace(0.04, 0.9, 14)]
            th = 1.4 if off == 0 else 0.8
            s.shape(poly([(x - vx * th, y - vy * th) for x, y in rib] + [(x + vx * th, y + vy * th) for x, y in rib[::-1]]), 'deep', tone=None, clip=A)
    a = rim_light(s.a, 'gold', width=1.4 * sc * k, dens=0.85, seed=seed % 60 + 7, diry=-0.8)
    a = rim_light(a, cn('olive'), width=3.4 * sc * k, dens=0.4, seed=seed % 60 + 8, diry=-0.8)
    yy_ = np.arange(H_, dtype=np.float32)[:, None]
    fade = smooth(H_ + 1, H_ * 0.8, yy_)
    a[..., 3] *= np.where(noise_raw(H_, W_, seed % 4, seed) < fade, 1.0, 0.0)
    return rgba_img(a).resize((max(2, W_ // 2), max(2, H_ // 2)), Image.LANCZOS)

def _fg_flower(kind, r, stem_h, seed, k=FGK, shade=0.18, n=1):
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

def _fg_rock(w, h, seed, k=FGK, moss=False, dark=False):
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

def _fg_bush(w, h, seed, base='leaf2', k=FGK):
    """yuvarlak çalı: kümelenmiş yaprak öbekleri, kenarda tek tek yapraklar; ters ışıkta altın kenar"""
    sc = 2.0 * k
    W_, H_ = int(w * sc), int(h * sc)
    s = Sheet(W_, H_)
    rng = np.random.default_rng(seed)
    blobs = []
    for j in range(7):
        bx = W_ * (0.18 + 0.64 * rng.random()); by = H_ * (0.5 + 0.28 * rng.random()); r = H_ * (0.2 + 0.14 * rng.random())
        blobs.append((by, bx, r))
    blobs.append((H_ * 0.76, W_ * 0.5, H_ * 0.26))
    blobs.sort()
    for j, (by, bx, r) in enumerate(blobs):
        fs = [ellipse(bx, by, r * 1.15, r * 0.95)]
        for q in range(8):
            a = -math.pi * (0.04 + 0.92 * q / 7) + (rng.random() - 0.5) * 0.2
            rr = r * (0.3 + 0.12 * rng.random())
            fs.append(ellipse(bx + math.cos(a) * r * 1.0, by + math.sin(a) * r * 0.82, rr, rr * 0.9))
        s.shape(many(*fs), base if j % 2 else cn('shade'), sh='petrol', sh2='deep', hi=cn('olive'), sh_rng=(0.25, 0.8), sh2_rng=(0.62, 1.0),
                hi_rng=(0.78, 1), hi_amt=0.6, seed=seed + j, tk=dict(r=r * 0.55, vert=0.3))
    a = rim_light(s.a, 'gold', width=1.4 * sc, dens=0.8, seed=seed % 30 + 2, diry=-0.75)
    a = rim_light(a, cn('olive'), width=3.4 * sc, dens=0.4, seed=seed % 30 + 3, diry=-0.75)
    im = rgba_img(a)
    return im.resize((max(2, im.width // 2), max(2, im.height // 2)), Image.LANCZOS)



# ------------------------------------------------------------------ yamaçtaki nesneler (d=1) ve köşe kütleleri (d=1.4)
OBJ_K = 1.6                     # yamaç nesnesi çözünürlüğü (dünya birimi başına piksel)
MASS_D, MASS_K, RISE_FG, MASS_SC = 1.4, 1.4, 420.0, 1.45

def scr_x(t, d, X):
    cx, cy, z = cam(t)
    return 540 + z ** d * (X - (REF[0] + (cx - REF[0]) * d))

def wind_rot(d, X, amp, per, ph, lean=1.6):
    """yel sağdan: uçlar sola yatar; sürekli dalga + 34.0 rüzgâr cephesi (ekran x'ine göre)"""
    def f(t):
        x = scr_x(t, d, X)
        w = math.sin(2 * math.pi * t / per + x / 230.0 + ph)
        return -(lean + amp * (0.5 + 0.5 * w)) - 2.2 * amp * gust_amp(t, x) + 0.25 * amp * math.sin(2 * math.pi * t / (per * 0.47) + ph * 1.7)
    return f

def _spr(name, fn):
    return cached('d_' + name, fn)

def cover_depth(Y):
    """yamaçtaki örtünün derinliği: adamın düzleminden (1.0) izleyiciye doğru artar (yakın olan daha çok ölçeklenir/kayar)"""
    return 1.0 + 0.32 * float(smooth(1660, 2750, Y))

def cover_sprites():
    k = OBJ_K
    S = {}
    for j in range(3):
        S[f'dt{j}'] = _spr(f'gc_dtuft{j}', lambda j=j: _fg_tuft(1400 + j, 54, 42, 'petrol', cn('shade'), 'leaf2', cn('olive'), k=k, n=7))
        S[f'gA{j}'] = _spr(f'gc_grassA{j}', lambda j=j: _fg_tuft(1410 + j, 92, 112, 'leaf2', cn('shade'), cn('olive'), 'gold', k=k, n=10, tip='mustard'))
        S[f'gB{j}'] = _spr(f'gc_grassB{j}', lambda j=j: _fg_tuft(1450 + j, 130, 175, cn('shade'), 'petrol', 'leaf2', cn('olive'), k=k, n=12, tip=cn('olive')))
        S[f'gC{j}'] = _spr(f'gc_grassC{j}', lambda j=j: _fg_tuft(1460 + j, 76, 62, 'petrol', 'deep', 'leaf2', cn('olive'), k=k, n=8, wide=1.2))
    S['ds0'] = _spr('gc_dstone0', lambda: _fg_rock(40, 22, 1420, k=k, dark=True))
    S['ds1'] = _spr('gc_dstone1', lambda: _fg_rock(30, 17, 1421, k=k, dark=True))
    S['r0'] = _spr('gc_rock0', lambda: _fg_rock(110, 58, 1422, k=k, moss=True))
    S['r1'] = _spr('gc_rock1', lambda: _fg_rock(74, 40, 1423, k=k))
    for j, (kind, r, sh, n) in enumerate((('daisy', 12, 78, 4), ('butter', 10, 66, 4), ('violet', 9, 48, 3), ('poppy', 13, 92, 3), ('daisy', 10, 58, 3))):
        S[f'f{j}'] = _spr(f'gc2_fl{j}', lambda kind=kind, r=r, sh=sh, n=n, j=j: _fg_flower(kind, r, sh, 1430 + j, k=k, n=n))
    S['p0'] = _spr('gc_plant0', lambda: _fg_plant(1440, 180, 140, k=k))
    S['p1'] = _spr('gc_plant1', lambda: _fg_plant(1442, 140, 104, k=k))
    S['b0'] = _spr('gc_bush0', lambda: _fg_bush(250, 132, 1441, k=k))
    return S

AMP = {'dt': 3.6, 'gA': 6.4, 'gB': 5.6, 'gC': 5.0, 'f': 4.6, 'p': 2.4, 'b': 0.9}       # otlar dalga geçerken 4–8°
def cover_groups():
    """yamaç örtüsü: bant bölgesine girebilecek olanlar (y<1650) seyrek, koyu ve düşük karşıtlıklı tutamlar; aşağıda öbek öbek
    zengin örtü. Kır çiçekleri doğadaki gibi tür tür kümeler (sürüklenti) hâlinde; aralarda ot öbekleri, birkaç taş, geniş
    yapraklı bitki ve çalı. Aşağı doğru büyür ve sıklaşır; boşluklardan yamaç görünür."""
    S = cover_sprites(); k = OBJ_K
    rng = np.random.default_rng(2024)
    items = []
    groups = []
    def flush():
        if items: groups.append(list(items)); items.clear()
    def free(X, Y, m=8): return abs(X - float(path_cx(Y))) > float(path_w(Y)) / 2 + m
    # 1) bant bölgesine yakın: koyu tutam öbekleri (K1'de alt bölümü doldurur, sonda bandın altında küçük ve sakin kalır)
    for c in range(22):
        cx_ = float(rng.uniform(-150, 2200)) if c >= 6 else float(rng.uniform(120, 900)); cy_ = float(rng.uniform(1500, 1635))
        for j in range(int(rng.integers(2, 6))):
            X = cx_ + rng.normal() * 46; Y = min(1645.0, cy_ + rng.normal() * 14)
            if Y < 1470 or not free(X, Y): continue
            items.append((X, Y, f'dt{int(rng.integers(0, 3))}' if rng.random() < 0.82 else f'ds{int(rng.integers(0, 2))}', 0.9 + 0.7 * rng.random()))
        flush()
    # 1b) patika kenarında alçak, koyu ot (K1'de patikayı çerçeveler; sonda bantta yazının solunda küçük ve sakin)
    for q in range(16):
        Y = float(1090 + q * 24 + rng.uniform(-8, 8)); hw_ = float(path_w(Y)) / 2
        X = float(path_cx(Y)) + (hw_ + 4 + rng.uniform(0, 10)) * (1 if q % 2 else -1)
        items.append((X, Y, f'dt{int(rng.integers(0, 3))}', 0.42 + 0.25 * float(smooth(1090, 1470, Y)) + 0.1 * rng.random()))
        if q % 3 == 2: flush()
    flush()
    # 2) çiçek kümeleri (tür tür)
    species = ['f0', 'f1', 'f3', 'f2', 'f0', 'f4', 'f1', 'f3']
    drifts = []
    for q in range(18):
        Y = float(rng.uniform(1700, 2780)); X = float(rng.uniform(-250, 2350))
        if not free(X, Y, 60): continue
        drifts.append((X, Y, 90 + 120 * float(smooth(1700, 2700, Y)), species[q % len(species)]))
    for (dx_, dy_, rr, sp) in drifts:
        sc0 = 0.55 + 0.95 * float(smooth(1660, 2800, dy_))
        for j in range(int(rng.integers(4, 9))):
            X = dx_ + rng.normal() * rr * 0.6; Y = dy_ + rng.normal() * rr * 0.22
            if Y < 1680 or not free(X, Y, 14): continue
            items.append((X, Y, sp, sc0 * (0.8 + 0.45 * rng.random())))
        flush()
    # 3) ot öbekleri ve çapa öğeler
    def edge(X):      # çayırın üst sınırı düz bir çizgi olmasın: dalgalı, yer yer boşluklu
        return 1565 + 120 * (0.5 + 0.5 * math.sin(X / 233 + 0.7)) * (0.5 + 0.5 * math.sin(X / 611 + 2.1)) + 22 * math.sin(X / 71)
    cents = []
    tries = 0
    while tries < 12000:
        tries += 1
        Y = float(rng.uniform(1545, 2800)); X = float(rng.uniform(-300, 2400))
        if Y < edge(X) or (Y < edge(X) + 60 and rng.random() < 0.5): continue
        sc = 0.55 + 0.95 * float(smooth(1565, 2800, Y))
        gap = 122 * sc * (1.3 - 0.45 * float(smooth(1650, 2400, Y)))
        if any(abs(X - q[0]) < gap and abs(Y - q[1]) < gap * 0.55 for q in cents): continue
        cents.append((X, Y, sc))
    for (cx_, cy_, sc) in cents:
        n_ = int(rng.integers(2, 6))
        roll = rng.random()
        for j in range(n_):
            X = cx_ + rng.normal() * 55 * sc; Y = cy_ + rng.normal() * 20 * sc
            if Y < max(1548.0, edge(X) - 10): continue
            r_ = rng.random()
            if not free(X, Y, 6):
                if r_ < 0.6: items.append((X, Y, f'gC{int(rng.integers(0, 3))}', sc * (0.6 + 0.3 * rng.random())))
                continue
            if Y < max(1685.0, edge(X) + 100):            # bandın hemen altı: yalnız koyu otlar (sonda banda değebilir; sakin kalsın)
                items.append((X, Y, (f'gC{int(rng.integers(0, 3))}' if r_ < 0.6 else f'gB{int(rng.integers(0, 3))}'), sc * (0.75 + 0.4 * rng.random())))
                continue
            if j == 0 and roll < 0.08 and cy_ > 1850: key = 'b0'
            elif j == 0 and roll < 0.20: key = f'p{int(rng.integers(0, 2))}'
            elif j == 0 and roll < 0.30: key = f'r{int(rng.integers(0, 2))}'
            elif r_ < 0.36: key = f'gA{int(rng.integers(0, 3))}'
            elif r_ < 0.66: key = f'gB{int(rng.integers(0, 3))}'
            elif r_ < 0.92: key = f'gC{int(rng.integers(0, 3))}'
            else: key = f'f{int(rng.integers(0, 5))}'
            items.append((X, Y, key, sc * (0.75 + 0.5 * rng.random())))
        flush()
    return groups

def _clamp_cluster(g):
    """öbek çok genişse ikiye böl (salınım birlikte, ama dev bir levha gibi dönmesin)"""
    g = sorted(g, key=lambda q: q[0])
    if len(g) > 2 and (g[-1][0] - g[0][0]) > 260:
        h = len(g) // 2
        return [g[:h], g[h:]]
    return [g]

_SARR = {}
def cover_nodes():
    """öbekler yapım sırasında tek görüntüde birleştirilir (düğüm sayısı ~4 kat azalır; her öbek tabanı etrafında birlikte salınır)"""
    S = cover_sprites(); k = OBJ_K
    groups = []
    for g in cover_groups(): groups += _clamp_cluster(g)
    for key, im in S.items():
        if key not in _SARR: _SARR[key] = np.asarray(im, np.float32) / 255.0
    nodes = []
    for gi, g in enumerate(groups):
        g = sorted(g, key=lambda q: q[1])
        parts = []
        for j, (X, Y, key, sc) in enumerate(g):
            a_ = _SARR[key]
            if (gi + j) % 3 == 1 and key[0] in 'gpb': a_ = a_[:, ::-1]
            w_, h_ = max(2, int(round(a_.shape[1] * sc))), max(2, int(round(a_.shape[0] * sc)))
            a2 = cv2.resize(a_, (w_, h_), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
            parts.append((X * k - w_ / 2, Y * k - h_ + 2 * sc, a2))
        x0 = int(math.floor(min(p_[0] for p_ in parts))) - 2; y0 = int(math.floor(min(p_[1] for p_ in parts))) - 2
        x1 = int(math.ceil(max(p_[0] + p_[2].shape[1] for p_ in parts))) + 2; y1 = int(math.ceil(max(p_[1] + p_[2].shape[0] for p_ in parts))) + 2
        cv_ = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
        for (px, py, a2) in parts: over(cv_, a2, int(round(px - x0)), int(round(py - y0)))
        img = rgba_img(cv_)
        bx = float(np.mean([q[0] for q in g])); by = float(max(q[1] for q in g))
        kinds = [q[2] for q in g]
        kind = 'f' if all(q[0] == 'f' for q in kinds) else ('dt' if all(q[:1] == 'd' for q in kinds) else ('p' if any(q[0] in 'pb' for q in kinds) else 'gB'))
        amp = AMP.get(kind, 5.0) * (0.85 if len(g) > 2 else 1.0)
        d = cover_depth(by)
        per = 2.3 + (gi % 7) * 0.24; ph = gi * 1.37
        rot = wind_rot(d, bx, amp, per, ph, lean=1.0 if kind == 'f' else (0.4 if kind == 'p' else 1.4))
        if d > 1.001:
            def pos(t, X=bx, Y=by, d=d):
                return (X, Y + RISE_FG * rise(t) * (d - 1) / cam(t)[2] ** d)
        else:
            pos = (bx, by)
        base_node = Node(img, anchor=(bx * k - x0, by * k - y0), pos=pos, rot=rot, scale=1.0 / k, depth=d)
        if by > 1720 and kind != 'dt':
            # rüzgâr ışığı: yel geçerken otların uçları altın taneyle parlar (sağdan sola ilerleyen yumuşak kuşak; döngü, olay değil)
            hh_, ww_ = cv_.shape[:2]
            yy_ = np.arange(hh_, dtype=np.float32)[:, None] / hh_
            m_ = (cv_[..., 3] > 0.5) & (noise_raw(hh_, ww_, gi % 4, 300 + gi) < 0.55 * smooth(0.85, 0.15, yy_))
            lit_ = np.zeros_like(cv_)
            lit_[m_, :3] = np.where(noise_raw(hh_, ww_, (gi + 1) % 4, 400 + gi)[m_][:, None] < 0.5, C['gold'], C[cn('olive')])
            lit_[m_, 3] = 1.0
            def walpha(t, X=bx, d=d, ph=gi * 0.37):
                x = scr_x(t, d, X)
                w = (0.5 + 0.5 * math.sin(2 * math.pi * t / 5.2 + x / 290.0 + ph * 0.2)) ** 6
                return min(0.85, 0.6 * w + 0.9 * gust_amp(t, x))
            base_node.children.append(Node(rgba_img(lit_), alpha=walpha))
        nodes.append(base_node)
    nodes.sort(key=lambda n: n.pos(T0)[1])
    return nodes

def k_at(t, d, sx, sy):
    """t anında ekranda (sx, sy)'de duran d derinlikli noktanın dünya konumu (yükselme kayması dahil)"""
    cx, cy, z = cam(t); zz = z ** d
    sy = sy - RISE_FG * rise(t) * (d - 1)
    return (REF[0] + (cx - REF[0]) * d + (sx - 540) / zz, REF[1] + (cy - REF[1]) * d + (sy - 960) / zz)

# köşe kütleleri: (anahtar an, ekran x, ekran taban y, öğeler [(tür, yerel x, yerel y, ölçek, ayna)]) — yerel birim: dünya (d=1.4)
MASSES = [
    (31.8, 70, 1915, [('bush', -40, 0, 1.0, 0), ('rock', 170, 18, 1.0, 0), ('grass', -190, 10, 0.9, 0), ('daisy', 110, 6, 1.0, 0),
                      ('grass2', 250, 30, 0.8, 1)]),
    (31.8, 1010, 1900, [('grass', 30, 0, 1.15, 1), ('poppy', -120, 14, 1.0, 0), ('plant', 160, 26, 1.0, 0), ('butter', -40, 30, 1.0, 1),
                        ('grass2', -230, 26, 0.9, 0)]),
    (44.9, 960, 1870, [('grass', 0, 0, 1.0, 1), ('daisy', -120, 12, 1.1, 0), ('rock', 130, 20, 0.8, 1), ('grass2', 210, 6, 0.9, 0)]),
    (44.9, 90, 1890, [('bush', 0, 0, 0.9, 1), ('plant', -170, 18, 0.9, 1), ('butter', 150, 22, 1.0, 0), ('grass2', 250, 14, 0.8, 1)]),
    (40.4, 1060, 1985, [('grass', 0, 0, 1.2, 0), ('poppy', -150, 10, 1.1, 1), ('grass2', -260, 20, 0.9, 1)]),
    (40.4, 40, 1990, [('plant', 0, 0, 1.1, 0), ('grass2', 170, 14, 0.9, 0), ('daisy', 260, 20, 1.0, 1)]),
]
def mass_sprites():
    k = MASS_K
    return {
        'bush': _spr('m_bush', lambda: _fg_bush(400, 210, 1500, k=k)),
        'rock': _spr('m_rock', lambda: _fg_rock(190, 104, 1501, k=k, moss=True)),
        'grass': _spr('m_grass', lambda: _fg_tuft(1502, 230, 300, 'leaf2', cn('shade'), cn('olive'), 'gold', k=k, n=12, tip='mustard')),
        'grass2': _spr('m_grass2', lambda: _fg_tuft(1503, 170, 220, cn('shade'), 'petrol', 'leaf2', cn('olive'), k=k, n=9, tip=cn('olive'))),
        'daisy': _spr('m_daisy', lambda: _fg_flower('daisy', 15, 120, 1504, k=k, n=4)),
        'poppy': _spr('m_poppy', lambda: _fg_flower('poppy', 17, 150, 1505, k=k, n=3)),
        'butter': _spr('m_butter', lambda: _fg_flower('butter', 13, 110, 1506, k=k, n=4)),
        'plant': _spr('m_plant', lambda: _fg_plant(1507, 300, 220, k=k)),
    }

def mass_nodes():
    S = mass_sprites(); d = MASS_D; k = MASS_K
    out = []
    for gi, (tk, sx, sy, items) in enumerate(MASSES):
        X, Y = k_at(tk, d, sx, sy)
        def gpos(t, X=X, Y=Y):
            cx, cy, z = cam(t)
            return (X, Y + RISE_FG * rise(t) * (d - 1) / z ** d)
        kids = []
        for j, (kind, lx, ly, sc, mir) in enumerate(sorted(items, key=lambda q: q[2])):
            img = S[kind]
            if mir: img = img.transpose(Image.FLIP_LEFT_RIGHT)
            amp = {'grass': 3.2, 'grass2': 3.8, 'daisy': 2.6, 'poppy': 2.6, 'butter': 2.6, 'plant': 1.6, 'bush': 0.7}.get(kind, 0.0)
            rot = wind_rot(d, X + lx, amp, 2.6 + 0.37 * ((gi + j) % 5), gi * 1.9 + j * 1.1, lean=0.4 if kind in ('bush', 'plant') else 1.2) if amp else 0.0
            kids.append(Node(img, anchor=(img.width / 2, img.height - 2), pos=(lx * k * MASS_SC, ly * k * MASS_SC), rot=rot, scale=sc * MASS_SC))
        out.append(Node(None, pos=gpos, scale=1.0 / k, depth=d, children=kids, name=f'mass{gi}'))
    out.sort(key=lambda n: n.pos(T0)[1])
    return out

# ------------------------------------------------------------------ ekinlerde akşam rüzgârı (sürekli döngü)
_GF = {}
def gust_field(key, h, w, sx, sy, seed):
    """düzgün (bulanık) gürültü alanı 0..1: rüzgâr öbekleri için, yatayda uzun, düzensiz"""
    if key in _GF: return _GF[key]
    rng = np.random.default_rng(seed)
    g = rng.random((h // 4 + 8, w // 4 + 8)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), sx / 4, sigmaY=sy / 4)
    g = cv2.resize(g, (w // 4 * 4 + 32, h // 4 * 4 + 32), interpolation=cv2.INTER_CUBIC)[:h, :w]
    g = (g - g.mean()) / (g.std() + 1e-6)
    g = 0.5 + 0.5 * np.tanh(g * 0.9)
    _GF[key] = g.astype(np.float32)
    return _GF[key]

def crop_wind(name, box, hz, scale=1.0, speed=230.0, dens=1.0):
    """ekin tarlalarında akşam yeli: sağdan sola sürüklenen düzensiz, yumuşak ışık–gölge öbekleri (sabit tane, kayan yoğunluk);
    uzun düz kuşak yok (ışık huzmesi gibi okunmasın). 34.0'da güçlü, kırık kenarlı bir rüzgâr cephesi geçer.
    Yalnız ekin piksellerinde hesaplanır (hız için düz dizinler)."""
    cm = np.load(os.path.join(lib.ASSET_DIR, name + '.npy'))
    ys_, xs_ = np.nonzero(cm)
    x0_, x1_, y0_, y1_ = xs_.min(), xs_.max() + 1, ys_.min(), ys_.max() + 1
    cm = cm[y0_:y1_, x0_:x1_]
    hh, ww = cm.shape
    n1 = noise_raw(hh, ww, 3, 771); n2 = noise_raw(hh, ww, 1, 772)
    py, px = np.nonzero(cm)
    kind1 = cm[py, px] == 1
    flat = (py * ww + px).astype(np.int64)
    xcol = np.arange(ww, dtype=np.float32) + x0_ + box[0]
    n1v = n1[py, px]; n2v = n2[py, px]
    span = int(speed * scale * (T1 - T0 + 1.0)) + 64
    G1 = gust_field(name + '1', hh, ww + span, 120 * scale, 62 * scale, 61)       # büyük öbekler (yuvarlakça)
    G2 = gust_field(name + '2', hh, ww + 2 * span, 36 * scale, 20 * scale, 62)    # ince dalgacıklar (daha hızlı)
    thr_l = np.where(kind1, 0.72, 0.62).astype(np.float32); thr_d = np.where(kind1, 0.55, 0.52).astype(np.float32)
    hzc = C[cn('haze')]
    def hzm(c): return np.clip((col(c) * (1 - hz) + hzc * hz) * 255 + 0.5, 0, 255).astype(np.uint8)
    c1, c2 = hzm(mix('gold', 'cream', 0.55)), hzm(mix(cn('olive'), 'gold', 0.6))
    d1, d2 = hzm(mix('bread', 'wood', 0.35)), hzm('leaf2')
    col_l = np.where(kind1[:, None], c1[None, :], c2[None, :]); col_d = np.where(kind1[:, None], d1[None, :], d2[None, :])
    out = np.zeros((hh, ww, 4), np.uint8); buf = out.reshape(-1, 4)
    def fn(t):
        o1 = int((t - T0 + 0.5) * speed * scale); o2 = int((t - T0 + 0.5) * speed * scale * 1.7)
        g1 = G1[py, px + o1]; g2 = G2[py, px + o2]
        ripple = 0.55 + 0.45 * smooth(0.35, 0.7, g2)
        lit = smooth(0.54, 0.78, g1) * ripple
        dk = smooth(0.42, 0.22, g1) * (1.0 - 0.4 * smooth(0.35, 0.7, g2))
        fx = gust_front_x(t)
        if fx is not None:          # 34.0 cephesi: K2 ekranında sağdan sola, kenarı ince dalgacıklarla kırık
            u = (t - T_WAVE) / 1.8
            fr = 0.9 * math.sin(math.pi * clamp(u * 1.05)) ** 0.7 * np.exp(-((xcol - fx) / 140.0) ** 2)
            lit = lit + fr.astype(np.float32)[px] * smooth(0.3, 0.6, g2)
        rr = rise(t)
        lit = lit * dens * (1 - 0.45 * min(1.0, rr)); dk = dk * dens * (1 - 0.25 * min(1.0, rr))
        a = n1v < lit * thr_l
        c = (n2v < dk * thr_d) & ~a
        buf[flat, 3] = 0
        fa = flat[a]; buf[fa, :3] = col_l[a]; buf[fa, 3] = 255
        fc = flat[c]; buf[fc, :3] = col_d[c]; buf[fc, 3] = 255
        return out, x0_, y0_
    return fn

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
        n = Node(Image.fromarray(arr, 'RGBA') if arr.dtype == np.uint8 else rgba_img(arr))
        dblit(canvas, n, M @ mT(ox, oy), a)


# ------------------------------------------------------------------ özel çekim: uzak katmanlar → alacakaranlık → kavis bükmesi → yakın katmanlar → ön plan
NAVY = np.array([20, 28, 60], np.float32)
_YC = np.arange(H + MG, dtype=np.float32)[:, None]                 # karelerde yeniden kullanılan ızgaralar
_XR = np.arange(W, dtype=np.float32)[None, :]
_YG, _XG = [g.astype(np.float32) for g in np.mgrid[0:H, 0:W]]
VIG_Y0 = 1540
_VIG = (1.0 - 0.30 * smooth(VIG_Y0, 1920, np.arange(VIG_Y0, H, dtype=np.float32)) ** 1.3)[:, None, None]
class DShot(Shot):
    def render(self, t):
        canvas = Image.new('RGBA', (W, H + MG), self.bg + (255,))
        Mo = mT(0, MG)
        far = [L for L in self.layers if L.depth < 0.99]
        near = [L for L in self.layers if L.depth >= 0.99]
        for L in far:
            if L.name.startswith('emis'): continue
            draw_d(canvas, L, Mo @ self.cam.mat(t, L.depth), t)
        dk = dusk(t)
        r = rise(t)
        yh = horizon_y(t) + MG
        if dk > 0.001:
            a = np.asarray(canvas)[..., :3].astype(np.float32)
            yy = _YC[:H + MG]
            gx = np.exp(-((_XR - 1000) / 420) ** 2); gy = np.exp(-((yy - yh) / 120) ** 2)
            prof = (0.66 * smooth(yh + 20, yh - 420, yy) + 0.42 * smooth(yh - 30, yh + 120, yy))
            late = float(smooth(42.9, 44.9, t))
            k = (dk * prof * (1 + 0.18 * late) * (1 - 0.66 * (1 - 0.6 * late) * (gy * gx)))[..., None]
            a += (NAVY - a) * k
            out = np.asarray(canvas).copy(); out[..., :3] = a.astype(np.uint8)
            canvas = Image.fromarray(out, 'RGBA')
        for L in far:
            if not L.name.startswith('emis'): continue
            if L.name == 'emis_stars':
                if t < T_STAR: continue
                lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
                draw_d(lay, L, Mo @ self.cam.mat(t, L.depth), t)
                bb = lay.getchannel('A').getbbox()
                if not bb: continue
                cl = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
                for C_ in far:
                    if C_.name == 'cloud': draw_d(cl, C_, Mo @ self.cam.mat(t, C_.depth), t)
                la = np.asarray(lay).copy(); ca = np.asarray(cl)[..., 3].astype(np.float32) / 255.0
                la[..., 3] = (la[..., 3] * (1 - ca) ** 2).astype(np.uint8)
                canvas.alpha_composite(Image.fromarray(la, 'RGBA'))
                continue
            draw_d(canvas, L, Mo @ self.cam.mat(t, L.depth), t)
        if r > 0.001:
            a = np.asarray(canvas)
            yy = _YC[:H]
            crest = 1030.0
            wy = smooth(crest - 30, yh - MG + 40, yy) * smooth(-MG, 160, yy)            # (H,1)
            dy = (CURVE * r) * wy * (((_XR - 520) / 540) ** 2)                           # (H,W)
            out = cv2.remap(a, _XG, _YG + MG - dy, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            canvas = Image.fromarray(out, 'RGBA')
        else:
            canvas = canvas.crop((0, MG, W, H + MG))
        dkn = (0.3 + 0.22 * float(smooth(42.9, 44.9, t))) * dk
        tgt = canvas if dkn <= 0.002 else Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for L in near:
            draw_d(tgt, L, self.cam.mat(t, L.depth), t)
        if tgt is not canvas:           # yakın katmanlar da alacakaranlıkta koyulaşır (yalnız dolu bölgede, C hızında)
            bb = tgt.getchannel('A').getbbox()
            if bb:
                sub = tgt.crop(bb)
                al = sub.getchannel('A')
                ov = Image.new('RGBA', sub.size, tuple(int(v) for v in NAVY) + (int(255 * dkn + 0.5),))
                sub = Image.alpha_composite(sub, ov); sub.putalpha(al)
                canvas.alpha_composite(sub, (bb[0], bb[1]))
        # alt kenar: yakın ön plan hafifçe koyulaşır (göz yukarıda, adamda kalsın)
        a = np.asarray(canvas)
        a = a.copy() if not a.flags.writeable else a
        sub = a[VIG_Y0:, :, :3].astype(np.float32)
        sub *= _VIG
        a[VIG_Y0:, :, :3] = sub.astype(np.uint8)
        return Image.fromarray(a, 'RGBA')

# ------------------------------------------------------------------ kur
def k2node(img, d, ox, oy, **kw):
    return Node(img, pos=k2pos(d, ox, oy), scale=1.0 / ez2(d), depth=d, **kw)

def build():
    L = []
    # gök
    L.append(k2node(cached('d_sky', _sky), D_SKY, SKY_BOX[0], SKY_BOX[1], name='sky'))
    # yıldızlar (43.8'de soluk belirir; yavaş pırıltı). K3'te gök RISE_B kadar yukarı kaydığı için K2 konumları ufka yakın seçildi.
    st = cached('d_star', _star)
    stars = Node(None, pos=k2pos(D_SKY, 0, 0), scale=1.0 / ez2(D_SKY), depth=D_SKY, name='emis_stars')
    for i, (sx, sy) in enumerate([(130, 230), (330, 160), (520, 260), (700, 190), (880, 290), (250, 330), (980, 170), (610, 350), (60, 300),
                                  (430, 210), (800, 240), (160, 150), (930, 360), (380, 290)]):
        t0 = T_STAR + (i % 4) * 0.12
        per = 2.6 + (i % 5) * 0.45
        L_ = 0.7 + 0.3 * ((i * 7) % 5) / 4
        stars.children.append(Node(st, anchor=(6, 6), pos=(sx, sy), scale=0.9 + 0.5 * ((i * 3) % 4) / 3,
                                   alpha=(lambda t, t0=t0, per=per, L_=L_, i=i: L_ * smooth(t0, t0 + 0.9, t) * (0.78 + 0.22 * math.sin(2 * math.pi * t / per + i)))))
    L.append(stars)
    # bulutlar (yavaş kayar)
    for i, (x, y, w, h, sp) in enumerate([(-260, 150, 520, 70, -9.0), (380, 60, 420, 56, -7.0), (860, 185, 460, 62, -11.0), (120, 262, 360, 44, -8.0),
                                          (1200, 110, 380, 50, -10.0), (1700, 235, 400, 52, -9.5)]):
        c = cached(f'd_cloud{i}', lambda w=w, h=h, i=i: _cloud(w, h, seed=50 + i))
        L.append(Node(c, pos=(lambda t, x=x, y=y, sp=sp: (k2pos(D_CLOUD, x, y)[0] + sp * (t - T0) / ez2(D_CLOUD), k2pos(D_CLOUD, x, y)[1])),
                      scale=1.0 / ez2(D_CLOUD), depth=D_CLOUD, name='cloud'))
    # ufuk: dağlar ve deniz
    L.append(k2node(cached('d_horizon', _horizon), D_HOR, HOR_BOX[0], HOR_BOX[1]))
    # deniz ışıltısı (döngü): parıltı yolunda yavaşça beliren/sönen kısa çizgiler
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
    plain = k2node(pimg, D_PLAIN, PLAIN_BOX[0], PLAIN_BOX[1])
    L.append(plain)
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
                return (wx - ox + 2 - 4 * u, wy - oy - 12 - 12 * u)
            def sal(t, off=off, per=per):
                u = ((t + off) % per) / per
                return math.sin(math.pi * u) ** 1.4 * 0.75
            mid.children.append(Node(sm[(j + q) % 2], anchor=(8, 70), pos=spos, alpha=sal, scale=0.45,
                                     shear=lambda t, j=j: -0.18 - 0.2 * math.sin(2 * math.pi * t / 3.3 + j)))
    # köy ışıkları (41.5'ten itibaren üç kademe)
    lights = Node(None, pos=k2pos(D_MID, ox, oy), scale=1.0 / ez2(D_MID), depth=D_MID, name='emis_lights')
    gimg = cached('d_glow', lambda: _glow(14))
    wins = mm['windows']
    order = [3, 7, 1, 10, 5, 12, 0, 8, 13, 2, 6, 11, 4, 9]
    for i, wi in enumerate(order):
        if wi >= len(wins): continue
        t0 = T_LIGHT[i % 3] + (i // 3) * 0.02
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
    for band, nm_, box_, hz_, sc_, dn_ in ((plain, 'd_plaincrop', PLAIN_BOX, 0.44, 0.45, 0.6), (mid, 'd_midcrop', MID_BOX, 0.26, 0.65, 0.8),
                                           (near, 'd_nearcrop', NEAR_BOX, 0.07, 1.0, 1.0)):
        band.children.insert(0, Node(None, hook=OverlayHook(crop_wind(nm_, box_, hz_, sc_, dens=dn_))))
    # 34.0: ana buğday tarlasında güçlü rüzgâr dalgası (parlak cephe + ardında koyu oluk), sağdan sola
    wx0, wy0, wx1, wy1 = nm['wheat']
    wm = np.load(os.path.join(lib.ASSET_DIR, 'd_wheatmask.npy')).astype(np.float32)
    hh, ww = wm.shape
    wxs = np.arange(ww, dtype=np.float32)[None, :]; wys = np.arange(hh, dtype=np.float32)[:, None]
    n_hi = noise_raw(hh, ww, 1, 909); n_lo = noise_raw(hh, ww, 2, 910)
    wout = np.zeros((hh, ww, 4), np.float32)
    def wheat_fn(t):
        u = (t - T_WAVE) / 1.8
        if not (-0.1 < u < 1.2): return None
        xc = ww * (1.15 - 1.35 * ease_out(clamp(u)))
        dd = (wxs + (wys - hh / 2) * 0.7 - xc)
        amp = math.sin(math.pi * clamp(u * 1.05)) ** 0.6
        strong = amp * 0.85 * np.exp(-(dd / 30.0) ** 2)
        dark = amp * 0.5 * np.exp(-((dd - 44) / 24.0) ** 2)
        wout[..., 3] = 0
        m1 = (n_hi < strong) & (wm > 0.5)
        wout[m1, :3] = C['gold']; wout[m1, 3] = 1
        m2 = (n_hi < strong * 0.5) & (wm > 0.5)
        wout[m2, :3] = C['cream']
        m3 = (n_lo < dark) & (wm > 0.5) & ~m1
        wout[m3, :3] = C['bread']; wout[m3, 3] = 1
        return wout, wx0, wy0
    near.children.append(Node(None, hook=OverlayHook(wheat_fn)))
    # koyunlar: merada yavaşça otlayarak ilerler (döngü)
    shp = [cached('d_sheep_r', lambda: _sheep(1)), cached('d_sheep_l', lambda: _sheep(-1))]
    rng = np.random.default_rng(12)
    for i in range(10):
        bx = PASTURE[0] - 46 + (i % 5) * 17 + rng.random() * 9; by = PASTURE[1] - 6 + (i // 5) * 10 + rng.random() * 5
        face = 0 if rng.random() < 0.6 else 1
        sp = (2.0 + rng.random() * 1.6) * (1 if face == 0 else -1)
        ph = rng.random() * 6
        sc_ = 0.62 + 0.12 * (by - PASTURE[1] + 10) / 30
        near.children.append(Node(shp[face], anchor=(12, 15), pos=(lambda t, bx=bx, by=by, sp=sp, ph=ph: (bx - nx + 0.4 * sp * (t - T0) + 1.0 * math.sin(t * 0.9 + ph), by - ny)),
                                  scale=sc_, rot=lambda t, ph=ph: 2.0 * math.sin(t * 1.7 + ph)))
    # ırmak ışıltısı (döngü)
    dash2 = cached('d_dash2', lambda: _dash(8, 1.6))
    rp = np.array(nm['rivers'][0], np.float32)
    rng = np.random.default_rng(8)
    for i in range(18):
        u = rng.random() * (len(rp) - 1.01); j = int(u); f = u - j
        p = rp[j] * (1 - f) + rp[j + 1] * f
        if p[1] > 1000: continue
        per = 1.8 + rng.random() * 1.8; ph = rng.random() * 6
        near.children.append(Node(dash2, anchor=(6, 2), pos=(float(p[0] - nx + rng.normal() * 3), float(p[1] - ny)), scale=0.7 + 0.6 * (p[1] - 650) / 350,
                                  alpha=(lambda t, per=per, ph=ph: max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 2 * 0.85)))
    # kuş sürüsü: vadinin üstünden soldan sağa geçer (32.8–35.8)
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
            y = 560 - 90 * u + fy + 10 * math.sin(t * 2.1 + i) - 30 * math.sin(math.pi * clamp(u))
            return (x, y)
        for p in range(4):
            fr = [0, 1, 2, 1][p]
            flock.children.append(Node(bimgs[fr], anchor=(bimgs[fr].width / 2, bimgs[fr].height / 2), pos=bpos, scale=sc_,
                                       rot=lambda t, i=i: -4 + 3 * math.sin(t * 2 + i),
                                       visible=(lambda t, t0=t0, fl=fl, ph=ph, p=p: t0 <= t <= t0 + 3.2 and int(((t - t0) / fl + ph) * 4) % 4 == p)))
    L.append(flock)
    # ---------------- yakın: tepe başı ve yamaç, adam, sofra
    L.append(Node(cached('d_slopelow', lambda: paint_slope(SLOPE_LOW, KS_LOW, 470)), pos=SLOPE_LOW[:2], scale=1 / KS_LOW, depth=1.0))
    L.append(Node(cached('d_slopetop', lambda: paint_slope(SLOPE_TOP, KS_TOP, 450, top=True)), pos=SLOPE_TOP[:2], scale=1 / KS_TOP, depth=1.0))
    # sırttaki otlar (son ışıkta) — sofra bezinin, patikanın ve adamın ayaklarının altına girmez
    rng = np.random.default_rng(31)
    lit = [cached(f'd_littuft{i}', lambda i=i: _lit_tuft(i)) for i in range(3)]
    for i in range(60):
        gx = -260 + i * 46 + rng.random() * 30
        if 330 < gx < 905: continue
        gy = float(crest_y(gx)) + 2 + rng.random() * 7
        L.append(Node(lit[i % 3], anchor=(lit[i % 3].width / 2, lit[i % 3].height), pos=(gx, gy),
                      rot=(lambda t, gx=gx, i=i: -1.5 - 4.0 * (0.5 + 0.5 * math.sin(2 * math.pi * t / (2.2 + (i % 3) * 0.4) + gx / 260.0 + i)) - 6.0 * gust_amp(t, man_screen_x(t, gx))),
                      scale=0.7 + 0.5 * rng.random(), depth=1.0))
    # uzun akşam gölgeleri (sola): adam ve sofra
    msh = cached('d_mansh', lambda: rgba_img(_shadow_blob(150, 7, 0.7, 'petrol', 13, 0.85)))
    L.append(Node(msh, anchor=(msh.width / 2, msh.height / 2), pos=(MAN[0] - 120, MAN[1] + 2), depth=1.0))
    ssh = cached('d_sofrash', lambda: rgba_img(_shadow_blob(240, 16, 0.6, 'petrol', 14, 0.8)))
    L.append(Node(ssh, anchor=(ssh.width / 2, ssh.height / 2), pos=(SOFRA[0] - 60, SOFRA[1] + 92), depth=1.0))
    L.append(sofra_nodes())
    L[-1].depth = 1.0
    L.append(stand_figure(pose, MAN))
    # ayaklarının dibinde (önünde: ayak ile sofra bezi arasında ve bezin sol ön kenarında) açan çiçekler: 36.4, 36.75, 37.1
    fls = [cached(f'd_flower{i}', lambda i=i: flower_img(15, petals=5 + (i % 2), base=['cream', 'rose', 'sand'][i], sh=['peach', 'coral', 'peach'][i],
                                                       center='mustard', csh='coral', seed=600 + i, stem_h=34)) for i in range(3)]
    for i, (fx, fy, t0, sc_) in enumerate(sorted([(466, 1010, T_FLOW[0], 0.95), (482, 1024, T_FLOW[1], 0.8), (503, 1046, T_FLOW[2], 0.9),
                                                  (474, 1036, T_FLOW[1] + 0.08, 0.7), (528, 1054, T_FLOW[2] + 0.08, 0.75)], key=lambda q: q[1])):
        img = fls[i % 3]
        L.append(Node(img, anchor=(img.width / 2, img.height), pos=(fx, fy), depth=1.0,
                      scale=lambda t, t0=t0, sc_=sc_: sc_ * pop(t, t0, 0.17), rot=wind_rot(1.0, fx, 2.2, 2.3 + i * 0.3, i, lean=0.8)))
    # ---------------- yamaçtaki nesneler (d=1) ve köşe kütleleri (yakın düzlem, d=1.4)
    L += cover_nodes()
    L += mass_nodes()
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

