# PLAN F1 (59.9–69.5): "Sonra nihayetsiz nimetleri isteyen ve hadsiz rahmetin meyveleriyle tagaddi eden ve
# insaniyet-i kübra olan İslâmiyet'i ve imanı sana verdiğinden,"
# Fikir: yumuşak şafak; A/B'nin tepe-çayır dünyası. Çok çeşit meyveyle yüklü, dalları yatay uzanan büyük bir ağaç; adam altında
# ayakta, sağa bakar. Meyveler kademeli dolar ("nihayetsiz nimetleri isteyen"); kamera yüklü dallar boyunca YATAY kayar
# ("hadsiz ... meyveleriyle"); iki kuş meyve ağırlığıyla sarkan alçak dala konup dik duran incirleri gagalar ("tagaddi eden");
# kamera adama döner, göğsünde iman ışığı yanar. Adam hiç kadrajdan çıkmaz (yolculukta solda, dala ve kuşlara bakar).
# Edep: 63.23–63.70 "rahmetin" okunurken yeni olay yok; kamera yalnız yatay kayar ve iter (göğe dönmez), ışık inmez, gök sabit;
# adamın başının arkasında parlak leke yok (arkası koyu taç). Göğüs ışığı ortak tanım: kalp hizası, yumuşak, taneli, ışınsız, başa ulaşmaz.
# Çizim: yerel trilinear blit (draw_f1/fblit) — mip seviyeleri kesirli ölçekle harmanlanır, doku sıçramaz.
import math, os, json, numpy as np, cv2
from PIL import Image
from lib import *
import lib
from engine import Node, Camera, Shot, mT, mS
import figure as FIG
from scenery import *

# ------------------------------------------------------------------ yerel çizim: yumuşak mip geçişi (trilinear)
# engine.blit doku seviyesini sert eşikle seçer (sc ≤ 0.556 → yarım çözünürlük): kamera iterken eşiği geçen sprite'ın
# tanesi tek karede keskinleşir. Burada iki seviye kesirli log2 ölçeğe göre harmanlanır; engine.py'ye dokunulmaz (D ile aynı yol).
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

def mip_levels(node, sc):
    """[(seviye, ağırlık)] — kesirli log2 ölçekle sürekli harman"""
    u = math.log2(MIP_A / sc) if sc < MIP_A else -1.0
    if u < 0: return [(0, 1.0)]
    nm = len(node.mip()); n = min(int(u), nm - 1); n1 = min(n + 1, nm - 1)
    wg = float(smooth(0.0, 1.0, (u - int(u)) / _MSPAN))
    return [(n, 1.0)] if (n1 == n or wg < 0.004) else ([(n1, 1.0)] if wg > 0.996 else [(n, 1 - wg), (n1, wg)])

FAST_SRC = 90000           # büyük kaynaklar cv2 ile (önçarpımlı) dönüştürülür; PIL transform yavaş
def fblit(canvas, node, Mn, a):
    sc = math.sqrt(abs(np.linalg.det(Mn[:2, :2])))
    if sc < 1e-3: return
    w, h = node.img.size
    p = Mn @ np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64).T
    X0 = max(0, int(math.floor(p[0].min())) - 1); Y0 = max(0, int(math.floor(p[1].min())) - 1)
    X1 = min(canvas.width, int(math.ceil(p[0].max())) + 1); Y1 = min(canvas.height, int(math.ceil(p[1].max())) + 1)
    if X1 <= X0 or Y1 <= Y0: return
    lv = mip_levels(node, sc)
    fast = node.__dict__.get('_fast')
    if fast is None:            # yol düğüm başına bir kez seçilir (kaynak boyuna göre): itme sırasında çekirdek değişip doku sıçramasın
        fast = node._fast = node.img.width * node.img.height > FAST_SRC and node.blend != 'add'
    if fast:
        acc = None
        for lvl, wt in lv:
            o = _xf_cv(_node_pm(node, lvl), 2 ** lvl, Mn, X0, Y0, X1, Y1)
            acc = o.astype(np.float32) * wt if (acc is None and len(lv) > 1) else (o if acc is None else acc + o.astype(np.float32) * wt)
        if acc.dtype != np.uint8: acc = np.clip(acc, 0, 255).astype(np.uint8)
        canvas.alpha_composite(_unpm(acc, a), (X0, Y0))
        return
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

def draw_f1(canvas, node, M, t, alpha_mul=1.0):
    """engine.draw_node'un aynısı; yalnız fblit (trilinear) kullanır"""
    if node.visible is not None and not node.visible(t): return
    a = node.alpha(t) * alpha_mul
    if a <= 0.002: return
    Mn = M @ node.local(t)
    if abs(np.linalg.det(Mn[:2, :2])) < 1e-8: return
    if node.hook is not None: node.hook(canvas, Mn, t, a)
    if node.img is not None: fblit(canvas, node, Mn, a)
    for c in node.children: draw_f1(canvas, c, Mn, t, a)

class F1Shot(Shot):
    def render(self, t):
        canvas = Image.new('RGBA', (W, H), self.bg + (255,))
        for L in self.layers:
            draw_f1(canvas, L, self.cam.mat(t, L.depth), t)
        return canvas

T0, T1 = 59.9, 69.5
REF = (640.0, 942.0)            # kameranın ilk merkezi (paralaks referansı)
G = 1012.0                      # yer çizgisi (adamın ayak tabanı, ağacın dibi)
MAN = (620.0, G)                # adamın kökü
S = 0.95                        # figür ölçeği (figure.py birimi)
KF = 1.6                        # figür çizim çözünürlüğü (yakın planda net tane)
TK = 1.3                        # ağaç çizim çözünürlüğü
FK = 2.0                        # meyve/kuş çizim çözünürlüğü
LK = 1.5                        # yakın arazi katmanları (zemin, çayır, çit, sis, rüzgâr izi): kamera z≈1.28'e iter
MK = 1.25                       # orta tepeler

T_FRUIT = (60.6, 60.95, 61.3, 61.65)
T_CAM1, T_CAM1E = 62.6, 65.2    # yatay yolculuk (yüklü dallar boyunca): ~300 dünya px
T_BIRD = 63.74                  # "rahmetin" (63.23–63.70) bittikten SONRA; "beslenen" penceresinden (63.976) ÖNCE
T_CAM2, T_CAM2E = 65.2, 67.9    # adama dönüş: "beslenen" penceresi 65.176'da biter, "en büyük insanlık" 65.537'de başlar
T_IMAN = 67.85                  # dönüş 67.9'da oturur: ışık yanarken kamera ~%2 W/sn (adam son kadrajında)

EVENTS = [
    (59.9, 'cut', 'yumuşak şafak, alçak geniş açı: büyük ağaç, altında ayakta adam (sağa bakar), dallarda az meyve'),
    (60.6, 'group', 'dallarda meyveler belirir: nar 60.6, kayısı 60.95, incir ve üzüm 61.3, kayısı ve incirin ikinci dalgası 61.65 (soldan sağa)'),
    (62.6, 'camera', 'kamera yüklü dallar boyunca YATAY kayar ve hafifçe yaklaşır (62.6-65.2); göğe dönmez, adam solda kalır'),
    (63.74, 'group', 'iki kuş kadraj dışından (sağ) süzülüp meyve yüklü sarkık dala konar (63.74, 63.82) ve meyveyi gagalar'),
    (65.2, 'camera', 'kamera adama döner ve yaklaşır (65.2-67.9), sonra yalnız yavaş itme'),
    (67.85, 'main', 'iman: adamın göğsünde yumuşak krem ışık yanar, 68.9a doğru hafifçe büyür; adam bakışını hafifçe indirir'),
]
SFX = [(59.9, 'wind', 0.22), (60.6, 'pop_soft', 0.3), (60.95, 'pop_soft', 0.27), (61.3, 'pop_soft', 0.27), (61.65, 'pop_soft', 0.25),
       (62.6, 'whoosh_soft', 0.4), (63.8, 'wing', 0.34), (65.2, 'whoosh_soft', 0.36), (67.85, 'glow', 0.26)]

# ============================ kamera ============================
# 2. vites: hiç durmayan yavaş itme (%3.2/sn) + başta yavaş sağa kayma (30 px/sn ≈ %2.6 W/sn); dönüşte sola 10 px/sn'ye döner.
# Yolculuk 1 (62.6–65.2): yüklü dallar boyunca YATAY ~200 px (+kayma); dönüş (65.2–67.9): adama, cam_curve a=0.36.
# Tepe kayma ~%31 W/sn (66.2), zoom ≤%7.6/sn; adam hiç kadrajdan çıkmaz (sol kenarda dallara bakar); sonda ortada, kuşlar kadraj dışında. Plan sonunda yalnız itme sürer.
CAM_OPEN = (640.0, 948.0, 0.92)
PUSH, DRIFT_V, DRIFT_E, DRIFT_F = 0.032, 30.0, -10.0, 1.1
D1, Z1, Z2 = 200.0, 0.03, 0.06
X_END = 552.0                   # plan sonunda adamın kökünün ekran x'i: iman anında kuşlar bütünüyle kadraj dışında

def _drift_x(t):
    """sürekli kayma: başta sağa DRIFT_V; dönüşte hız smoothstep ile DRIFT_E'ye (sola, dönüşle aynı yön) iner — plan sonunda yön değişmez"""
    if t <= T_CAM2: return DRIFT_V * (t - T0)
    u = clamp((t - T_CAM2) / DRIFT_F)
    x = DRIFT_V * (T_CAM2 - T0) + DRIFT_F * (DRIFT_V * u + (DRIFT_E - DRIFT_V) * (u ** 3 - u ** 4 / 2))
    return x + DRIFT_E * max(0.0, t - T_CAM2 - DRIFT_F)

def _zoom(t):
    return (CAM_OPEN[2] * math.exp(PUSH * (t - T0)) * (1 + Z1 * cam_curve(t, T_CAM1, T_CAM1E - T_CAM1))
            * (1 + Z2 * cam_curve(t, T_CAM2, T_CAM2E - T_CAM2)))

_ZEND = _zoom(T1)
D2 = CAM_OPEN[0] + _drift_x(T1) + D1 - (MAN[0] + (540.0 - X_END) / _ZEND)

def cam(t):
    z = _zoom(t)
    x = CAM_OPEN[0] + _drift_x(t) + D1 * cam_curve(t, T_CAM1, T_CAM1E - T_CAM1) - D2 * cam_curve(t, T_CAM2, T_CAM2E - T_CAM2)
    y = G - 64.0 / z            # yer çizgisi ekranda ~y 1024; kamera yalnız yatay ve itme (göğe dönmez)
    return (x, y, z)

# ============================ rüzgâr ============================
def gust(t, x, per=2.9, lam=1200.0):
    """soldan sağa ilerleyen yumuşak rüzgâr dalgası (0..1)"""
    return max(0.0, math.sin(2 * math.pi * (t / per - x / lam))) ** 1.6

GPER, GLAM = 2.9, 1200.0
def gust_band(t, x):
    """taç üstünde ilerleyen rüzgâr cephesi (dizi x, dünya): önde kısa yükseliş (~110 px), arkada uzun sönüş; gust() ile aynı hız ve dönem"""
    d = np.mod(t / GPER - x / GLAM, 1.0) * GLAM
    return smooth(0.0, 110.0, d) * (1.0 - smooth(220.0, 620.0, d))

class LitGust:
    """kütlenin rüzgârda dönen açık yaprak altları: sabit taneli doku, yalnız ilerleyen cephe bandında görünür (her karede yeni tane yok)"""
    def __init__(self, img, ox, k, amp=0.9):
        self.pm = _pmul(np.asarray(img.convert('RGBA')))
        self.xs = (ox + np.arange(img.width, dtype=np.float32) / k)
        self.amp = amp
    def __call__(self, canvas, M, t, a):
        b = gust_band(t, self.xs) * self.amp * a
        nz = np.nonzero(b > 0.01)[0]
        if len(nz) == 0: return
        j0, j1 = int(nz[0]), int(nz[-1]) + 1
        src = (self.pm[:, j0:j1].astype(np.float32) * b[None, j0:j1, None]).astype(np.uint8)
        Mn = M @ mT(j0, 0)
        h, w = src.shape[:2]
        p = Mn @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], np.float64)
        X0 = max(0, int(math.floor(p[0].min())) - 1); Y0 = max(0, int(math.floor(p[1].min())) - 1)
        X1 = min(canvas.width, int(math.ceil(p[0].max())) + 1); Y1 = min(canvas.height, int(math.ceil(p[1].max())) + 1)
        if X1 <= X0 or Y1 <= Y0: return
        canvas.alpha_composite(_unpm(_xf_cv(src, 1, Mn, X0, Y0, X1, Y1)), (X0, Y0))

def wind(amp, per, ph, x, base=0.0, g=0.8):
    return lambda t: base + amp * (0.55 * math.sin(2 * math.pi * t / per + ph) + g * gust(t, x) - g * 0.3)

def sway(amp, per, ph=0.0, base=0.0):
    return lambda t: base + amp * math.sin(2 * math.pi * t / per + ph)

# ============================ çizim yardımcıları ============================
def col(c):
    return C[c] if isinstance(c, str) else np.asarray(c, np.float32)

def mix(a, b, k):
    return col(a) * (1 - k) + col(b) * k

def paint(A, base, t, ox=0, oy=0, seed=0, shades=(), lights=(), soft=0.45):
    """taneli boyama: shades=[(renk, a, b)] gölge (s=1-t) yoğunluğu; lights=[(renk, a, b, oran)] ışık t için"""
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

def mask(pts, w, h, ox=0, oy=0, k=1.0):
    return mask_from(poly([((x - ox) * k, (y - oy) * k) for x, y in pts]), h, w)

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

def bez_pt(seg, u):
    p0, p1, p2, p3 = [np.array(p, np.float64) for p in seg]
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * p3

def rim_light(arr, color, width=3.0, dens=0.75, seed=7, dirx=1.0, diry=-0.6):
    """sağ üstten gelen ışığın kenar parlaması: biçimin ışığa bakan kenarına taneli renk"""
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

def asset_group(names, builder):
    ok = all(os.path.exists(os.path.join(ASSET_DIR, n + '.png')) and os.path.exists(os.path.join(ASSET_DIR, n + '.json')) for n in names)
    res = None if ok else builder()
    return {n: cached(n, (lambda n=n: res[n]), meta=True) for n in names}

def K(f, k):
    return lambda d, s: f(d, s * k)

# ============================ renkler (şafak) ============================
HAZE = mix('teal', 'lav', 0.45)
HAZE2 = mix('emerald', 'lav', 0.3)
DAWN = mix('peach', 'rose', 0.35)           # ufuk
LEAF = mix('emerald', 'teal', 0.28)          # şafakta yaprak (serin)
SUNLEAF = mix('emerald', 'gold', 0.36)      # ışık alan yaprak
RIMLEAF = mix('gold', 'peach', 0.45)        # şafak kenar ışığı

# ============================ GÖK ============================
SKY_BOX = (-160, -120, 1700, 1060)        # dünya (derinlik 0.12)

def _sky():
    """taneli gradyan (geniş alanlar sakin, yoğunluk yalnız geçişlerde): tepede çivit, menekşe-lavanta, gül, şeftali;
    ufukta sağda geniş, yumuşak krem ışıma (güneş henüz doğmadı; adamın arkasında değil)"""
    x0, y0, x1, y1 = SKY_BOX; w, h = x1 - x0, y1 - y0
    yy = (np.arange(h, dtype=np.float32)[:, None] + y0) * np.ones((1, w), np.float32)
    xx = (np.arange(w, dtype=np.float32)[None, :] + x0) * np.ones((h, 1), np.float32)
    HZ = 680.0
    glow = np.exp(-(((xx - 1750) / 950) ** 2 + ((yy - HZ) / 260) ** 2))
    u = (HZ - yy) / 820.0                            # 0 ufuk, 1 tepe
    out = np.empty((h, w, 3), np.float32); out[:] = C['peach']
    def lay(c, d, seed):
        m = noise(h, w, seed, x0, y0) < np.clip(d, 0, 1)
        out[m] = col(c)
    lay(mix('rose', 'peach', 0.45), smooth(0.1, 0.24, u), 1601)
    lay(mix('lav', 'rose', 0.45), smooth(0.24, 0.42, u), 1602)
    lay('lav', smooth(0.4, 0.6, u), 1603)
    lay(mix('lav', 'indigo', 0.45), smooth(0.58, 0.82, u), 1604)
    lay('indigo', smooth(0.8, 1.1, u), 1605)
    lay(mix('cream', 'peach', 0.3), smooth(0.35, 0.95, glow) * smooth(0.3, 0.0, u) * 0.9, 1606)
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    return rgba_img(np.dstack([out, np.ones((h, w), np.float32)]))

def _mist(k=LK):
    """vadide şafak sisi: yatay, uçları incelen krem-lavanta tane kuşağı (yavaşça kayar). k çözünürlükte (tane aynı piksel boyunda)"""
    w, h = int(3400 * k), int(150 * k)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = xx / k, yy / k
    cy = 78 + 14 * np.sin(X / 310.0) + 6 * np.sin(X / 97.0)
    band = np.exp(-((Y - cy) / (26 + 10 * np.sin(X / 210.0 + 1.0))) ** 2)
    band *= 0.55 + 0.45 * np.sin(X / 420.0 + 0.6) ** 2
    m = noise_raw(h, w, 3, 2620) < band * 0.36
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = mix(mix('lav', 'cream', 0.4), 'teal', 0.22)
    hot = noise_raw(h, w, 1, 2621) < band * 0.3 * smooth(800, 3000, X)
    out[..., :3][hot] = mix('cream', 'peach', 0.3)
    out[..., 3] = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.5) * 0.85
    return rgba_img(out)

def _cloud(w, h, seed):
    """şafak bulutu: 2–3 ince, katmanlı tül; uçları incelerek sivrilir, alt kenar hafif dalgalı (düz taban yok).
    altı güle/şeftaliye boyanmış (güneş ufkun altında, sağda), üstü lavanta"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.zeros((h, w), np.float32); T = np.zeros((h, w), np.float32)
    n = 3 if w > 250 else 2
    for j in range(n):
        x0 = w * (0.02 + 0.18 * rng.random() + 0.1 * j); x1 = w * (0.62 + 0.36 * rng.random())
        if j == n - 1: x0, x1 = w * (0.3 + 0.1 * rng.random()), w * 0.98
        cy = h * (0.42 + 0.16 * j + 0.06 * rng.random())
        th = h * (0.2 - 0.04 * j) * (0.85 + 0.3 * rng.random())
        u = np.clip((xx - x0) / (x1 - x0), 0, 1)
        env = np.clip(np.sin(np.pi * u), 0, 1) ** 0.85 * (1 + 0.35 * np.sin(np.pi * u * 0.9 + 0.4)) * ((xx > x0) & (xx < x1))
        p1, p2, p3 = rng.random(3) * 6.28
        top = cy - th * env * (0.9 + 0.22 * np.sin(xx / (w * 0.06) + p1) + 0.1 * np.sin(xx / (w * 0.023) + p2))
        bot = cy + th * 0.42 * env * (1 + 0.28 * np.sin(xx / (w * 0.09) + p3))
        a = np.clip(np.minimum(yy - top, bot - yy) + 0.5, 0, 1) * (env > 0.02)
        tt = np.clip((yy - top) / np.maximum(bot - top, 1.0), 0, 1)
        T = np.where(a > A, tt * 0.85 + 0.15 * xx / w - 0.06 * j, T)
        A = np.maximum(A, a)
    lay = paint(A, mix('lav', 'sky', 0.3), np.clip(T, 0, 1), 0, 0, seed, [(mix('lav', 'indigo', 0.35), 0.6, 0.98)],
                [(mix('rose', 'peach', 0.4), 0.42, 0.85, 0.9), ('cream', 0.8, 1.0, 0.55)])
    return rgba_img(lay)

# ============================ UZAK ARAZİ ============================
def _land(w, h, top_pts, base, tone_fn, shades, lights, seed, soft=0.45, k=1.0):
    """arazi şeridi; k: çizim çözünürlüğü (ton fonksiyonu dünya biriminde, tane tuval pikselinde)"""
    W_, H_ = int(w * k), int(h * k)
    pts = [(x * k, y * k) for x, y in top_pts] + [(W_, H_), (0, H_)]
    A = mask(pts, W_, H_)
    xs = np.array([p[0] for p in top_pts]); ys = np.array([p[1] for p in top_pts])
    top = np.interp(np.arange(W_) / k, xs, ys)[None, :]
    yy = np.arange(H_, dtype=np.float32)[:, None] / k
    xx = np.arange(W_, dtype=np.float32)[None, :] / k
    t = np.clip(tone_fn(xx, yy, top), 0, 1) * np.ones_like(A)
    return rgba_img(paint(A, base, t, 0, 0, seed, shades, lights, soft))

def _far():
    w, h = 2000, 380
    top = ridge(w, 60, [(30, 820), (12, 260), (4, 90)], seed=1631)
    def tf(xx, yy, top):
        d = (yy - top) / 230.0
        return 0.72 - 0.25 * (1 - xx / w) + 0.6 * np.clip(d - 0.2, 0, 1)
    im = _land(w, h, top, mix('lav', 'teal', 0.45), tf, [(mix('teal', 'indigo', 0.35), 0.35, 0.95)],
               [(mix('lav', 'rose', 0.3), 0.55, 1.0, 0.8), (DAWN, 0.9, 1.0, 0.3)], 1632)
    return rgba_img(rim_light(np.asarray(im, np.float32) / 255.0, mix('peach', 'cream', 0.4), width=3.0, dens=0.6, seed=1633, dirx=0.2, diry=-1.0))

def _mid():
    w, h = 2300, 400
    top = ridge(w, 70, [(24, 700), (10, 210), (4, 70)], seed=1641)
    def tf(xx, yy, top):
        d = (yy - top) / 200.0
        return 0.78 - 0.42 * np.clip(d, 0, 1) + 0.15 * (xx / w) + 0.5 * np.clip(d - 0.6, 0, 1)
    im = _land(w, h, top, mix('teal', 'emerald', 0.35), tf, [(mix('teal', 'petrol', 0.4), 0.3, 0.8), ('petrol', 0.75, 1.0)],
               [(mix('lav', 'teal', 0.4), 0.7, 1.0, 0.5), (mix('peach', 'mustard', 0.3), 0.9, 1.0, 0.3)], 1642, k=MK)
    return rgba_img(rim_light(np.asarray(im, np.float32) / 255.0, mix('peach', 'gold', 0.3), width=2.6 * MK, dens=0.55, seed=1643, dirx=0.3, diry=-1.0))

def _meadow():
    w, h = 2900, 260
    top = [(x, 30 + 7 * math.sin(x / 260.0) + 3 * math.sin(x / 90.0)) for x in range(0, w + 1, 10)]
    def tf(xx, yy, top):
        d = (yy - top) / 180.0
        band = 0.05 * np.sin(yy / 7.0 + np.sin(xx / 160.0) * 1.2) * np.clip(1 - d, 0, 1)
        return 0.78 - 0.45 * np.clip(d, 0, 1) + 0.18 * (xx / w - 0.4) + band + 0.1 * np.clip(1 - d * 6, 0, 1)
    return _land(w, h, top, mix('emerald', 'teal', 0.2), tf,
                 [(mix('emerald', 'teal', 0.35), 0.15, 0.45), ('leaf2', 0.4, 0.75), ('petrol', 0.72, 1.0)],
                 [(mix('gold', 'peach', 0.5), 0.8, 1.0, 0.35), (mix(HAZE2, 'cream', 0.3), 0.92, 1.0, 0.4)], 1652, k=LK)

def _dtree(seed, w=70, h=96):
    s = Sheet(w, h)
    s.shape(poly(limb((w / 2, h), (w / 2, h - 20), (w / 2 + 1, h - 30), (w / 2 + 2, h - 40), 6, 3, 12)), mix('petrol', 'lav', 0.3), tone=None)
    s.shape(poly(scallop(w / 2, h * 0.42, w * 0.42, h * 0.36, bumps=9, depth=0.08, seed=seed)), mix('emerald', 'lav', 0.28),
            sh=mix('petrol', 'lav', 0.25), hi=mix('mustard', 'peach', 0.4), seed=seed, tk=dict(r=12), hi_amt=0.3)
    return s.img()

HEDGE_B = 90                    # çalı tabanının tuvaldeki nominal y'si (altında gölge ve erime payı)
def _hedge(w=2600, h=112, seed=1670, k=LK):
    """uzak çalı sırası: her çalının tabanı farklı yükseklikte, alt kenar taneyle çayıra erir; dipte dar, taneli temas gölgesi"""
    W_, H_ = int(w * k), int(h * k)
    s = Sheet(W_, H_)
    rng = np.random.default_rng(seed); rb = np.random.default_rng(seed + 5)
    sh = np.zeros((H_, W_), np.float32)
    yy = np.arange(H_, dtype=np.float32)[:, None] / k; xx = np.arange(W_, dtype=np.float32)[None, :] / k
    xs, bs = [], []
    x = -20
    while x < w:
        r = 16 + rng.random() * 18
        yb = HEDGE_B + (rb.random() * 2 - 1) * 5.5
        xs.append(x); bs.append(yb)
        s.shape(poly(scallop(x * k, (yb - r * 0.66) * k, r * 1.3 * k, r * k, bumps=7, depth=0.06, seed=seed + int(x))), mix('leaf2', 'lav', 0.15),
                sh=mix('petrol', 'lav', 0.1), hi=mix('mustard', 'peach', 0.4), seed=seed + int(x) % 97, tk=dict(r=r * 0.5 * k), hi_amt=0.25,
                bbox=((x - r * 1.5) * k, 0, (x + r * 1.5) * k, h * k))
        d = ((xx - (x - 5)) / (r * 1.42)) ** 2 + ((yy - (yb + 0.5)) / 8.5) ** 2          # ışık sağdan: gölge hafifçe sola yatık
        sh = np.maximum(sh, np.exp(-d * 1.25) * (d < 3.2))
        x += r * 1.6 + rng.random() * 40 + (160 if rng.random() < 0.25 else 0)
    base = np.interp(xx[0], xs, bs)[None, :] + 1.6 * np.sin(xx / 5.3) + 1.2 * np.sin(xx / 2.1 + 1.0)
    s.a[..., 3] *= noise_raw(H_, W_, 2, seed) < smooth(base + 4.0, base - 9.0, yy)
    out = np.zeros((H_, W_, 4), np.float32)
    out[..., :3] = mix('petrol', 'leaf2', 0.35)
    out[..., 3] = cv2.GaussianBlur((noise_raw(H_, W_, 1, seed + 3) < sh * 0.8).astype(np.float32), (0, 0), 0.5) * 0.9
    over(out, s.a)
    return rgba_img(out)

def _streak(i, k=LK):
    """rüzgâr izi: çayırda yatay, uçları incelen açık tane şeridi (ışık alan ot uçları)"""
    w0, h0 = 460 + 90 * i, 46
    w, h = int(w0 * k), int(h0 * k)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yy /= k; xx /= k
    env = np.sin(np.pi * xx / w0) ** 1.2
    cy = h0 / 2 + 5 * np.sin(xx / 70 + i)
    band = np.exp(-((yy - cy) / (6 + 5 * env)) ** 2) * env
    m = noise_raw(h, w, i % 4, 2640 + i) < band * 0.6
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = mix(SUNLEAF, 'peach', 0.3); out[..., 3] = m * 0.85
    return rgba_img(out)

def _meadow_wave():
    """çayırda ilerleyen rüzgâr dalgası için sabit taneli ışık kuşağı dokusu (yoğunluk zamanla kayar)"""
    w, h = 2900, 150
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    env = smooth(0, 30, yy) * smooth(150, 70, yy)
    return env, noise_raw(h, w, 2, 1688)

# ============================ AĞAÇ ============================
TB = (-460, 20, 2200, 1060)          # ağaç tuvalinin dünya kutusu
# ön taç kütleleri (cx, cy, rx, ry, tümsek, ton kayması) — arkadan öne
MASSES = [
    (90, 290, 240, 140, 11, 0.0), (360, 190, 270, 150, 12, 0.07), (640, 236, 250, 135, 11, 0.07), (880, 282, 200, 116, 10, 0.06),
    (1090, 300, 160, 98, 9, 0.05), (1320, 336, 150, 90, 9, 0.04), (1545, 382, 132, 80, 8, 0.03), (1745, 432, 112, 66, 8, 0.02),
    (-170, 420, 200, 125, 10, -0.08), (190, 420, 230, 118, 11, -0.06), (500, 392, 210, 100, 10, -0.04), (770, 428, 190, 90, 10, -0.08),
    (990, 452, 150, 78, 9, -0.1), (1215, 474, 140, 72, 9, -0.11), (1440, 500, 128, 68, 8, -0.12), (1655, 530, 110, 60, 8, -0.12),
    (1850, 566, 96, 52, 7, -0.12), (2020, 602, 74, 42, 7, -0.1),
]
# uzak yüz (taçın arka sarkan kısmı): adamın başının ve göğsünün arkası koyu, sakin
FARSIDE = [(140, 580, 260, 160), (450, 640, 280, 165), (760, 646, 240, 148), (-140, 590, 200, 150),
           (600, 548, 340, 118),      # arka kütle ile uzak yüz arasındaki gök aralığını kapatır (adamın başının üstü)
           (700, 742, 262, 150)]      # göğüs ışığının arkası: alt kenar ~890'a iner, ışık tamamen koyu yaprağın önünde
# arka taçın alt ve yan kenarındaki ışıklı yaprak öbekleri (cx, cy, rx, ry, tümsek, ton) ve onları ağaca bağlayan sönük dallar
SKIRT = [(560, 846, 74, 34, 8, -0.2), (900, 770, 100, 66, 10, -0.06), (806, 838, 88, 54, 9, -0.1), (958, 706, 74, 52, 8, 0.0),
         (462, 790, 108, 62, 10, -0.1), (366, 738, 84, 52, 8, -0.04)]
HANGS = [((752, 500), (764, 610), (822, 690), (900, 784), 16, 6), ((803, 645), (822, 700), (826, 760), (806, 830), 8, 4),
         ((856, 733), (890, 735), (925, 722), (955, 706), 7, 4), ((300, 640), (384, 650), (440, 716), (468, 792), 19, 6),
         ((404, 668), (396, 700), (384, 728), (374, 750), 8, 4), ((452, 744), (492, 786), (520, 820), (556, 846), 7, 3)]
LOBES = [(880, 590, 120, 70), (790, 700, 130, 74), (930, 690, 90, 56), (440, 600, 130, 72), (520, 720, 110, 62), (340, 660, 110, 64), (700, 806, 120, 56),
         (160, 620, 130, 70), (0, 590, 120, 66), (850, 780, 100, 50)]          # arka taçın içindeki düşük kontrastlı yaprak kütleleri
LIMBS = [  # (p0, p1, p2, p3, w0, w1) dünya
    ((262, 1004), (268, 880), (276, 740), (290, 616), 100, 66),         # gövde
    ((286, 650), (236, 540), (140, 440), (10, 370), 48, 18),            # sol dal
    ((294, 630), (310, 480), (338, 340), (380, 210), 52, 20),           # üst dal
    ((300, 644), (470, 566), (680, 522), (900, 516), 56, 38),           # ana yatay dal (R1)
    ((900, 516), (1120, 512), (1380, 530), (1620, 560), 38, 24),
    ((1620, 560), (1780, 578), (1930, 606), (2080, 650), 24, 9),
    ((316, 572), (560, 430), (860, 350), (1160, 338), 36, 18),          # üst yatay dal (R2)
    ((1160, 338), (1360, 336), (1530, 366), (1690, 412), 18, 8),
]
R1 = LIMBS[3:6]
# çizimde ana dal 900'den sonra hızla incelir ve ön taç kütlelerinin içinde kaybolur (R1 merkez çizgisi ve meyve yerleri aynı)
R1_DRAW = [LIMBS[3], ((900, 516), (958, 514), (1012, 513), (1070, 512), 38, 9), ((1070, 512), (1240, 512), (1440, 530), (1620, 556), 9, 9), LIMBS[5][:4] + (9, 5)]
# meyve ağırlığıyla sarkan alçak dal (R1'den çıkar; kuşlar yatay kısmına konar). Ekranda y≈650–700, adamın sağında.
# Ana dalın içinden teğet ayrılır, yumuşak bir S ile iner ve kuşların konduğu yatay kısma teğet bağlanır (dirsek yok).
BOUGH = [((768, 528), (884, 515), (918, 641), (1018, 668), 27, 16),
         ((1018, 668), (1100, 690), (1212, 692), (1306, 664), 16, 5)]
BOUGH_PIV = (790.0, 527.0)

def _curve_at(segs, x):
    for seg in segs:
        if seg[0][0] <= x <= seg[3][0]:
            us = np.linspace(0, 1, 60)
            pts = np.array([bez_pt(seg[:4], u) for u in us])
            u = float(np.interp(x, pts[:, 0], us))
            y = float(np.interp(x, pts[:, 0], pts[:, 1]))
            wd = seg[4] + (seg[5] - seg[4]) * u ** 0.85
            return y, wd
    return None

def r1_at(x):
    """ana yatay dalın merkez çizgisi ve kalınlığı (x'e göre)"""
    r = _curve_at(R1, x)
    return r if r is not None else (650.0, 8.0)

def bough_at(x):
    r = _curve_at(BOUGH, x)
    return r if r is not None else (668.0, 10.0)

def _bough():
    """sarkık dal: R1'den çıkan, meyve ağırlığıyla aşağı eğilmiş dal; iki kısa yan dalcık (asılı meyveler için). TK çözünürlükte."""
    k = TK; ox, oy = 740, 470
    w, h = int((1340 - ox) * k), int((740 - oy) * k)
    def M(pts): return mask(pts, w, h, ox, oy, k)
    segs = list(BOUGH)
    for x_, ln, dx_ in ((1132, 22, -4), (1252, 18, 5), (984, 20, -7)):
        y_, wd_ = bough_at(x_)
        segs.append(((x_, y_), (x_ + dx_ * 0.3, y_ + ln * 0.4), (x_ + dx_ * 0.8, y_ + ln * 0.8), (x_ + dx_, y_ + ln), max(4.5, wd_ * 0.5), 3))
    A = np.max(np.stack([M(limb(*sg)) for sg in segs]), 0)
    t = tone_auto(A, r=6 * k, k=1.4, vert=0.0, amb=0.16)
    xx = np.arange(w, dtype=np.float32)[None, :] / k; yy = np.arange(h, dtype=np.float32)[:, None] / k
    t = np.clip(t + 0.05 * np.sin(xx / 3.3 + np.sin(yy / 23.0) * 2.0) * (A > 0.5), 0, 1)
    lay = paint(A, 'wood', t, 0, 0, 2340, [('wood2', 0.28, 0.78), ('deep', 0.82, 1.0)], [('bread', 0.72, 1.0, 0.5), ('peach', 0.9, 1.0, 0.3)])
    lay = rim_light(lay, mix('peach', 'bread', 0.5), width=2.2 * k, dens=0.5, seed=2341, dirx=1.0, diry=-0.5)
    lay[..., 3] *= noise(h, w, 2342, 0, 0) < smooth(772, 838, xx + ox) * 1.05       # kökü ana dalın içinde taneyle erir (ek yeri görünmez)
    img, (cx0, cy0) = crop(lay)
    return img, dict(o=(cx0 / k + ox, cy0 / k + oy))

def _shift(A, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(A, M, (A.shape[1], A.shape[0]))

ROOTS = path([((166, 1021), (196, 1012), (214, 990), (221, 930)), ((221, 930), (250, 930), (290, 930), (311, 930)), ((311, 930), (314, 990), (336, 1012), (372, 1021)),
              ((372, 1021), (330, 1025), (210, 1025), (166, 1021))])
def _tree_build():
    """taç kütleleri (her biri ayrı katman, alt yüzünde düşen gölge), arka kütle, uzak yüz, gövde ve dallar. TK çözünürlükte."""
    k = TK
    ox, oy = TB[0], TB[1]
    w, h = int((TB[2] - TB[0]) * k), int((TB[3] - TB[1]) * k)
    res = {}
    def M(pts): return mask(pts, w, h, ox, oy, k)
    shapes = [scallop(cx, cy, rx, ry, bumps=b, depth=0.055, seed=1700 + i) for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES)]
    masks = [M(pts) for pts in shapes]
    union = np.max(np.stack(masks), 0)
    gt = tone_auto(union, r=220 * k, vert=0.4, amb=0.16)
    # ---- uzak yüz: taçın arkada sarkan kısmı (koyu, düz, sakin; adamın arkası) ----
    fs = np.max(np.stack([M(scallop(cx, cy, rx, ry, bumps=12, depth=0.06, seed=1740 + i)) for i, (cx, cy, rx, ry) in enumerate(FARSIDE)]), 0)
    yy_ = (np.arange(h, dtype=np.float32)[:, None] / k + oy) * np.ones((1, w), np.float32)
    tf = np.clip(0.42 - 0.3 * smooth(480, 800, yy_), 0.05, 1) * np.ones_like(fs)
    xx_ = (np.arange(w, dtype=np.float32)[None, :] / k + ox) * np.ones((h, 1), np.float32)
    calm = 1 - np.exp(-(((xx_ - 640) / 135.0) ** 2 + ((yy_ - 690) / 130.0) ** 2) ** 2)      # başın ve göğsün arkası düz koyu kalır
    for i, (cx, cy, rx, ry) in enumerate(LOBES):
        m_ = M(scallop(cx, cy, rx, ry, bumps=9, depth=0.07, seed=1748 + i))
        crest = cv2.GaussianBlur(np.clip(m_ - _shift(m_, -9 * k, 15 * k), 0, 1), (0, 0), 3 * k) * m_
        under = cv2.GaussianBlur(np.clip(_shift(m_, -6 * k, 12 * k) - m_, 0, 1), (0, 0), 5 * k)
        tf = np.clip(tf * (1 - 0.25 * m_ * calm) + (0.30 * crest - 0.16 * under) * calm, 0.03, 1)
    lay = paint(fs, mix('leaf2', 'petrol', 0.45), tf, 0, 0, 1745, [('petrol', 0.4, 0.8), (mix('deep', 'petrol', 0.3), 0.8, 1.0)],
                [(mix('leaf2', 'lav', 0.2), 0.5, 0.75, 0.35)])
    hb = np.max(np.stack([M(limb(*sg)) for sg in HANGS]), 0)
    over(lay, paint(hb, mix('wood2', 'petrol', 0.5), tone_auto(hb, r=4 * k, k=1.4, vert=0.0, amb=0.2), 0, 0, 1746, [(mix('deep', 'petrol', 0.3), 0.35, 0.9)],
                    [(mix('wood', 'wood2', 0.5), 0.6, 1.0, 0.4)]))
    img, (cx0, cy0) = crop(lay)
    res['f1_farside'] = (img, dict(o=(cx0 / k + ox, cy0 / k + oy)))
    # ---- arka taçın eteğindeki ışıklı öbekler (ön taçla aynı dil, bir kademe sönük)
    for i, (cx, cy, rx, ry, b, bias) in enumerate(SKIRT):
        m_ = np.max(np.stack([M(scallop(cx + ax * rx, cy + ay * ry, rx * q, ry * q, bumps=b, depth=0.09, seed=1760 + i * 3 + jj))      # düzensiz öbek
                              for jj, (ax, ay, q) in enumerate(((0, 0, 0.82), (-0.52, 0.34, 0.6), (0.5, 0.42, 0.55)))]), 0)
        t = np.clip(0.22 + 0.6 * tone_auto(m_, r=rx * 0.4 * k, vert=0.35, amb=0.1) + bias, 0.1, 0.9)
        l2 = paint(m_, mix(LEAF, 'leaf2', 0.35), t, 0, 0, 1770 + i, [('leaf2', 0.2, 0.55), ('petrol', 0.5, 0.92)], [(mix(SUNLEAF, 'leaf2', 0.25), 0.6, 1.0, 0.5)])
        l2 = rim_light(l2, mix(RIMLEAF, 'leaf2', 0.25), width=3.0 * k, dens=0.45 if bias > -0.15 else 0.2, seed=1780 + i, dirx=1.0, diry=-0.45)
        img, (cx0, cy0) = crop(l2)
        res[f'f1_skirt{i}'] = (img, dict(o=(cx0 / k + ox, cy0 / k + oy), c=(cx, cy)))
    # ---- arka kütle (taç hacmi): biraz aşağı kaymış, koyu ----
    back = np.max(np.stack([M(scallop(cx - 8, cy + 18, rx * 1.02, ry * 1.02, bumps=b + 2, depth=0.06, seed=1770 + i))
                            for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES)]), 0)
    back = np.maximum(back, union)
    lay = paint(back, 'leaf2', np.clip(gt * 0.62 + 0.1, 0.12, 1), 0, 0, 1780, [('petrol', 0.35, 0.8), ('deep', 0.93, 1.0)],
                [('emerald', 0.6, 0.92, 0.5)])
    img, (cx0, cy0) = crop(lay)
    res['f1_canback'] = (img, dict(o=(cx0 / k + ox, cy0 / k + oy)))
    # ---- gövde ve dallar ----
    tr = np.zeros((h, w, 4), np.float32)
    xx = np.arange(w, dtype=np.float32)[None, :] / k; yy = np.arange(h, dtype=np.float32)[:, None] / k
    groups = [[LIMBS[0]], [LIMBS[1]], [LIMBS[2]], R1_DRAW, LIMBS[6:8]]
    for i, grp in enumerate(groups):
        A = np.max(np.stack([M(limb(*sg)) for sg in grp] + ([M(ROOTS)] if i == 0 else [])), 0)      # kökler gövdeyle tek biçim (ek yeri yok)
        w0 = grp[0][4]
        t = tone_auto(A, r=max(5, w0 * 0.3) * k, k=1.4, vert=0.0, amb=0.16)
        fib = 0.07 * np.sin(xx / 3.7 + np.sin(yy / 41.0) * 2.4) + 0.04 * np.sin(xx / 9.0 + yy / 70.0)
        t = np.clip(t + fib * (i == 0), 0, 1)
        over(tr, paint(A, 'wood', t, 0, 0, 1800 + i, [('wood2', 0.28, 0.78), ('deep', 0.82, 1.0)],
                       [('bread', 0.72, 1.0, 0.5), ('peach', 0.9, 1.0, 0.3)]))
    # küçük yan dallar (yatay daldan kütlelere çıkan)
    rng = np.random.default_rng(1830)
    for j in range(18):
        x = 520 + j * 84 + rng.random() * 30
        y, wd = r1_at(x)
        up = 44 + rng.random() * 36
        A = M(limb((x, y - wd * 0.2), (x + 8, y - up * 0.4), (x + 18, y - up * 0.8), (x + 26 + rng.random() * 14, y - up), max(5, wd * 0.4), 3, 16))
        over(tr, paint(A, 'wood', np.full((h, w), 0.45, np.float32), 0, 0, 1840 + j, [('wood2', 0.3, 0.8)], [('bread', 0.6, 1.0, 0.3)]))
    # taç altındaki gövde kısmı gölgede
    Y = yy + oy
    shadeA = tr[..., 3] * np.clip((760 - Y) / 160.0, 0, 1) * (Y < 900) * smooth(760, 420, xx + ox)
    m = noise(h, w, 1860, 0, 0) < shadeA * 0.6
    tr[..., :3][m] = C['wood2']
    tr = rim_light(tr, mix('peach', 'bread', 0.5), width=2.6 * k, dens=0.45, seed=1861, dirx=1.0, diry=-0.4)
    img, (cx0, cy0) = crop(tr)
    res['f1_trunk'] = (img, dict(o=(cx0 / k + ox, cy0 / k + oy)))
    # ---- taç kütleleri ----
    prev = np.zeros((h, w), np.float32)
    for i, ((cx, cy, rx, ry, b, bias), m_) in enumerate(zip(MASSES, masks)):
        lt = tone_auto(m_, r=max(10, rx * 0.42) * k, vert=0.32, amb=0.12)
        t = np.clip(0.56 * gt + 0.44 * lt + bias, 0.16, 0.94)
        lay = paint(m_, LEAF, t, 0, 0, 1900 + i * 3, [('leaf2', 0.2, 0.55), ('petrol', 0.52, 0.9), (mix('deep', 'petrol', 0.4), 0.93, 1.0)],
                    [(SUNLEAF, 0.68, 1.0, 0.5), (RIMLEAF, 0.9, 1.0, 0.24)])
        # gök yansıması: kütlenin sol üstünde seyrek lavanta tane
        ys_, xs_ = np.nonzero(m_ > 0.5)
        if len(xs_):
            ux = (np.arange(w, dtype=np.float32)[None, :] - xs_.min()) / max(1, xs_.max() - xs_.min())
            uy = (np.arange(h, dtype=np.float32)[:, None] - ys_.min()) / max(1, ys_.max() - ys_.min())
            sk = np.clip(1 - ux * 1.3, 0, 1) * np.clip(1 - uy * 2.2, 0, 1) * (m_ > 0.5)
            mm = noise(h, w, 1990 + i, 0, 0) < sk * 0.32
            lay[..., :3][mm] = mix('lav', 'emerald', 0.45)
        lay = rim_light(lay, RIMLEAF, width=3.4 * k, dens=0.6, seed=1950 + i, dirx=1.0, diry=-0.45)
        cs = np.clip(cv2.GaussianBlur(_shift(m_, -16 * k, 24 * k), (0, 0), 7 * k) - m_, 0, 1) * prev
        dens = smooth(0.04, 0.55, cs) * 0.85
        g = (noise(h, w, 1960 + i, 0, 0) < dens).astype(np.float32)
        shl = np.zeros((h, w, 4), np.float32); shl[..., :3] = C['petrol']; shl[..., 3] = cv2.GaussianBlur(g, (0, 0), 0.45) * 0.95
        over(shl, lay)
        prev = np.maximum(prev, m_)
        img, (cx0, cy0) = crop(shl)
        res[f'f1_mass{i}'] = (img, dict(o=(cx0 / k + ox, cy0 / k + oy), c=(cx, cy)))
        # rüzgârda dönen yaprakların açık alt yüzü: yalnız tane (sabit), alfası rüzgâr dalgasıyla
        er = cv2.erode((m_ > 0.5).astype(np.uint8), np.ones((int(7 * k), int(7 * k)), np.uint8)).astype(np.float32)
        dl = smooth(0.25, 0.85, t) * 0.5 + 0.14
        gm = (noise(h, w, 2050 + i, 0, 0) < dl * er)
        lit = np.zeros((h, w, 4), np.float32)
        lit[..., :3] = mix(mix(SUNLEAF, 'lav', 0.22), 'cream', 0.12)      # rüzgârda dönen yaprakların açık (gümüşî) alt yüzü
        hot = noise(h, w, 2080 + i, 0, 0) < smooth(0.55, 0.95, t) * 0.5
        lit[..., :3][hot] = mix('gold', SUNLEAF, 0.45)
        lit[..., 3] = cv2.GaussianBlur(gm.astype(np.float32), (0, 0), 0.45)
        lit = lit[cy0:cy0 + img.height, cx0:cx0 + img.width]
        res[f'f1_massl{i}'] = (rgba_img(lit), dict(o=(cx0 / k + ox, cy0 / k + oy)))
    return res

def _leaf(L=30, wd=12, seed=0, c='emerald', sh='petrol', k=1.0):
    w, h = int((L + 8) * k), int((wd + 8) * k)
    s = Sheet(w, h); cy = h / 2
    pts = path([((4 * k, cy), (L * 0.3 * k, cy - wd * 0.62 * k), (L * 0.75 * k, cy - wd * 0.5 * k), ((L + 4) * k, cy)),
                (((L + 4) * k, cy), (L * 0.75 * k, cy + wd * 0.5 * k), (L * 0.3 * k, cy + wd * 0.62 * k), (4 * k, cy))])
    s.shape(poly(pts), c, sh=sh, hi='mustard', seed=seed, tk=dict(r=4 * k), hi_amt=0.4)
    s.shape(poly([(6 * k, cy - 0.6 * k), (L * k, cy - 0.3 * k), (L * k, cy + 0.3 * k), (6 * k, cy + 0.8 * k)]), sh, tone=None)
    return s.img()

def _sprig(seed=0, n=5, k=1.3, stem_c='wood'):
    """taç kenarından sarkan yaprak demeti; kök (6k, 8k)"""
    w, h = int(96 * k), int(84 * k)
    res = np.zeros((h, w, 4), np.float32)
    rng = np.random.default_rng(seed)
    stem = limb((6 * k, 8 * k), (20 * k, 16 * k), (34 * k, 30 * k), (44 * k, 46 * k), 4.5 * k, 2 * k)
    over(res, paint(mask_from(poly(stem), h, w), stem_c, np.full((h, w), 0.5, np.float32), 0, 0, seed, [('wood2' if isinstance(stem_c, str) else 'petrol', 0.3, 0.9)]))
    for i in range(n):
        u = (i + 0.6) / n
        bx, by = (6 + 38 * u) * k, (8 + 38 * u) * k
        ang = (35 + 70 * rng.random()) * (1 if i % 2 else -1) + 55
        lf = _leaf(24 + rng.random() * 10, 10 + rng.random() * 3, seed + 3 + i, 'emerald' if i % 2 else 'leaf2', 'petrol', k=k)
        lf = lf.rotate(-ang, resample=Image.BICUBIC, expand=True)
        arr = np.asarray(lf, np.float32) / 255.0
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        over(res, arr, int(bx + ca * 12 * k - lf.size[0] / 2), int(by + sa * 12 * k - lf.size[1] / 2))
    return rgba_img(res)

# ============================ MEYVELER (FK çözünürlükte) ============================
def _stem(s, cx, y0, y1, k, curve=0.0):
    pts = limb((cx, y0), (cx + curve * k, y0 + (y1 - y0) * 0.35), (cx + curve * 0.6 * k, y0 + (y1 - y0) * 0.7), (cx, y1), 2.6 * k, 2.0 * k, 12)
    s.shape(poly(pts), 'wood2', tone=None)

def fruit_pom(seed=0, stem=26):
    """nar: hafif köşeli küre, taç ucu aşağıda (asılı), mercan; sap tepeden"""
    k = FK; r = 19.0
    w = int((r * 2.6 + 10) * k); h = int((r * 2.5 + stem + 14) * k)
    s = Sheet(w, h); cx = w / 2; cy = (stem + 4 + r) * k
    _stem(s, cx, 0, cy - r * 0.8 * k, k, 3)
    s.shape(poly(blob(cx, cy, r * k, n=6, jit=0.05, seed=seed)), 'coral', sh='plum', sh2='deep', hi='peach', seed=seed,
            tk=dict(r=r * 0.6 * k), sh_rng=(0.3, 0.95), sh2_rng=(0.86, 1.0), hi_amt=0.7)
    s.shape(ellipse(cx + r * 0.36 * k, cy - r * 0.38 * k, r * 0.16 * k, r * 0.11 * k), 'rose', tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.6, seed=seed + 1)
    by = cy + r * 0.9 * k
    crown = [(cx - r * 0.28 * k, by - 2 * k), (cx - r * 0.34 * k, by + r * 0.32 * k), (cx - r * 0.13 * k, by + r * 0.17 * k), (cx, by + r * 0.38 * k),
             (cx + r * 0.13 * k, by + r * 0.17 * k), (cx + r * 0.34 * k, by + r * 0.32 * k), (cx + r * 0.28 * k, by - 2 * k)]
    s.shape(poly(crown), 'coral', tone=None, sh='plum', sh_rng=(0, 1), seed=seed + 2)
    a = rim_light(s.a, 'peach', width=1.6 * k, dens=0.5, seed=seed + 3)
    return rgba_img(a)

def fruit_apricot(seed=0, stem=16):
    k = FK; r = 13.0
    w = int((r * 2.5 + 10) * k); h = int((r * 2.3 + stem + 10) * k)
    s = Sheet(w, h); cx = w / 2; cy = (stem + 3 + r) * k
    _stem(s, cx, 0, cy - r * 0.8 * k, k, -2)
    s.shape(ellipse(cx, cy, r * k, r * 0.94 * k), 'mustard', sh='coral', sh2='wood', hi='cream', seed=seed, tk=dict(r=r * 0.6 * k),
            sh_rng=(0.3, 0.9), sh2_rng=(0.86, 1.0), hi_amt=0.55)
    s.shape(poly(path([((cx - r * 0.1 * k, cy - r * 0.9 * k), (cx - r * 0.35 * k, cy - r * 0.3 * k), (cx - r * 0.3 * k, cy + r * 0.3 * k), (cx - r * 0.05 * k, cy + r * 0.85 * k)),
                       ((cx - r * 0.05 * k, cy + r * 0.85 * k), (cx - r * 0.22 * k, cy + r * 0.3 * k), (cx - r * 0.26 * k, cy - r * 0.3 * k), (cx - r * 0.1 * k, cy - r * 0.9 * k))])),
            'coral', tone=None, sh='wood', sh_rng=(0, 1), seed=seed + 1)
    # küçük yaprak
    s.shape(poly(path([((cx + 1 * k, cy - r * 0.95 * k), (cx + r * 0.5 * k, cy - r * 1.5 * k), (cx + r * 1.1 * k, cy - r * 1.35 * k), (cx + r * 1.2 * k, cy - r * 1.15 * k)),
                       ((cx + r * 1.2 * k, cy - r * 1.15 * k), (cx + r * 0.8 * k, cy - r * 0.85 * k), (cx + r * 0.3 * k, cy - r * 0.9 * k), (cx + 1 * k, cy - r * 0.95 * k))])),
            'emerald', sh='petrol', hi='mustard', seed=seed + 2, tk=dict(r=3 * k), hi_amt=0.4)
    a = rim_light(s.a, 'cream', width=1.4 * k, dens=0.45, seed=seed + 3)
    return rgba_img(a)

def fruit_fig(seed=0, stem=14):
    k = FK; r = 13.0
    w = int((r * 2.4 + 10) * k); h = int((r * 2.6 + stem + 10) * k)
    s = Sheet(w, h); cx = w / 2; top = (stem + 2) * k
    _stem(s, cx, 0, top + 4 * k, k, 2)
    cy = top + r * 1.35 * k
    pts = path([((cx, cy - r * 1.35 * k), (cx + r * 0.35 * k, cy - r * 1.2 * k), (cx + r * k, cy - r * 0.6 * k), (cx + r * k, cy + r * 0.1 * k)),
                ((cx + r * k, cy + r * 0.1 * k), (cx + r * k, cy + r * 0.8 * k), (cx + r * 0.4 * k, cy + r * k), (cx, cy + r * k)),
                ((cx, cy + r * k), (cx - r * 0.4 * k, cy + r * k), (cx - r * k, cy + r * 0.8 * k), (cx - r * k, cy + r * 0.1 * k)),
                ((cx - r * k, cy + r * 0.1 * k), (cx - r * k, cy - r * 0.6 * k), (cx - r * 0.35 * k, cy - r * 1.2 * k), (cx, cy - r * 1.35 * k))])
    s.shape(poly(pts), 'plum', sh='deep', hi='lav', seed=seed, tk=dict(r=r * 0.55 * k), sh_rng=(0.4, 1.0), hi_amt=0.6)
    s.shape(ellipse(cx + r * 0.38 * k, cy - r * 0.15 * k, r * 0.14 * k, r * 0.22 * k), mix('lav', 'rose', 0.4), tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.45, seed=seed + 1)
    a = rim_light(s.a, mix('rose', 'lav', 0.4), width=1.6 * k, dens=0.55, seed=seed + 3)
    return rgba_img(a)

def fruit_fig_up(seed=0, stem=4.0, r=13.0, bite=None):
    """dalın üstünde dik duran incir (boyun aşağıda, dala kısa sapla bağlı): kuşun gagaladığı meyve.
    çapa: sapın dibi (w/2, h-2k). Döner: (img, merkez ofseti çapaya göre (K birimi), r)"""
    k = FK
    w = int((r * 2.4 + 10) * k); h = int((r * 2.5 + stem + 8) * k)
    s = Sheet(w, h); cx = w / 2; bot = h - 2 * k
    neck = bot - stem * k
    cy = neck - r * 1.35 * k
    R = r * k
    s.shape(poly(limb((cx, bot + 1 * k), (cx - 0.5 * k, bot - stem * 0.4 * k), (cx + 0.3 * k, neck + 1.5 * k), (cx, neck - 1.5 * k), 3.0 * k, 2.4 * k, 10)),
            'wood2', tone=None)
    pts = path([((cx, cy + 1.35 * R), (cx + 0.35 * R, cy + 1.2 * R), (cx + R, cy + 0.6 * R), (cx + R, cy - 0.1 * R)),
                ((cx + R, cy - 0.1 * R), (cx + R, cy - 0.8 * R), (cx + 0.4 * R, cy - R), (cx, cy - R)),
                ((cx, cy - R), (cx - 0.4 * R, cy - R), (cx - R, cy - 0.8 * R), (cx - R, cy - 0.1 * R)),
                ((cx - R, cy - 0.1 * R), (cx - R, cy + 0.6 * R), (cx - 0.35 * R, cy + 1.2 * R), (cx, cy + 1.35 * R))])
    s.shape(poly(pts), 'plum', sh='deep', hi='lav', seed=seed, tk=dict(r=r * 0.55 * k), sh_rng=(0.4, 1.0), hi_amt=0.6)
    s.shape(ellipse(cx + 0.36 * R, cy - 0.42 * R, 0.15 * R, 0.24 * R), mix('lav', 'rose', 0.4), tone=None, hi='cream', hi_rng=(0, 1), hi_amt=0.45, seed=seed + 1)
    a = rim_light(s.a, mix('rose', 'lav', 0.4), width=1.6 * k, dens=0.55, seed=seed + 3)
    if bite is not None:
        # ısırık: temas noktasında siluetten yarım ay biçimli bir parça kopar; kesik kenarda pembe-krem iç ve hardal çekirdek taneleri
        ba = math.radians(bite)
        bx, by = cx + 1.0 * R * math.cos(ba), cy + 1.0 * R * math.sin(ba)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot(xx - bx, yy - by)
        rb = 0.42 * R
        cut = np.clip((rb + 0.6 * k - d) / (1.2 * k), 0, 1)
        flesh = np.clip((rb + 0.3 * R - d) / (1.0 * k), 0, 1) * (1 - cut) * (a[..., 3] > 0.5)
        fl = np.zeros((h, w, 3), np.float32); fl[:] = mix('rose', 'cream', 0.42)
        dk = noise_raw(h, w, 1, seed + 7) < smooth(rb + 0.3 * R - 1.5 * k, rb + 0.3 * R, d) * 0.9
        fl[dk] = col('coral')
        sd = (noise_raw(h, w, 3, seed + 8) < 0.08) & (d < rb + 0.22 * R)
        fl[sd] = col('mustard')
        a[..., :3] = a[..., :3] * (1 - flesh[..., None]) + fl * flesh[..., None]
        a[..., 3] = a[..., 3] * (1 - cut)
    return rgba_img(a), (0.0, -(stem + 1.35 * r) - 2.0), r

def fruit_grapes(seed=0, stem=18):
    k = FK
    rng = np.random.default_rng(seed)
    w = int(66 * k); h = int((82 + stem) * k)
    s = Sheet(w, h)
    _stem(s, w / 2, 0, (stem + 10) * k, k, 3)
    pts = []
    for row in range(7):
        n = max(1, 5 - row) if row > 0 else 4
        for kk in range(n):
            x = 33 + (kk - (n - 1) / 2) * 9.8 + (rng.random() - 0.5) * 2.4
            y = stem + 12 + row * 9.2 + rng.random() * 2
            pts.append((x, y))
    # salkım yaprağı (arkada)
    s.shape(K(poly(path([((33, stem + 4), (14, stem - 4), (2, stem + 8), (6, stem + 20)), ((6, stem + 20), (16, stem + 22), (26, stem + 14), (33, stem + 4))])), k),
            'emerald', sh='petrol', hi='mustard', seed=seed + 50, tk=dict(r=5 * k), hi_amt=0.35)
    for i, (x, y) in enumerate(sorted(pts, key=lambda p: p[1])):
        s.shape(K(ellipse(x, y, 6.3, 6.8), k), 'lav', sh='plum', sh2='indigo', hi='cream', seed=seed + i, tk=dict(r=3.5 * k),
                sh_rng=(0.25, 0.85), sh2_rng=(0.8, 1.0), hi_amt=0.7, bbox=((x - 9) * k, (y - 9) * k, (x + 9) * k, (y + 9) * k))
    a = rim_light(s.a, 'cream', width=1.2 * k, dens=0.35, seed=seed + 3)
    return rgba_img(a)

FRUIT_KINDS = ['pom', 'apricot', 'fig', 'grapes']
STEMS = dict(pom=(5, 9, 14), apricot=(4, 7, 11), fig=(3, 6, 9), grapes=(4, 8, 12))
STEMS_B = dict(pom=(17, 22), apricot=(15, 20), fig=(13, 18), grapes=(14, 19))         # ana daldan sarkanlar: sapı görünür, uzun
def fruit_assets():
    fns = dict(pom=fruit_pom, apricot=fruit_apricot, fig=fruit_fig, grapes=fruit_grapes)
    out = {}
    for kind in FRUIT_KINDS:
        sd = 2000 + FRUIT_KINDS.index(kind) * 40
        for v in range(3):
            out[(kind, v)] = cached(f'f1_fr_{kind}{v}', lambda kind=kind, v=v: fns[kind](seed=sd + v * 7, stem=STEMS[kind][v]))
        for v in range(2):
            out[(kind, 'b%d' % v)] = cached(f'f1_frb_{kind}{v}', lambda kind=kind, v=v: fns[kind](seed=sd + 21 + v * 7, stem=STEMS_B[kind][v]))
    return out

def _in_mass(x, y, i, r=1.0):
    cx, cy, rx, ry = MASSES[i][:4]
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < r * r

HEAD_ZONE = (520, 800, 480)    # adamın başının üstü (x0, x1, y>): meyve yok

def _limb_visible():
    """yaprağın önünde görünen dalların merkez noktaları: [(x, y, yarı kalınlık)]"""
    out = []
    for sg in LIMBS[1:3] + R1_DRAW + LIMBS[6:8]:
        for u in np.linspace(0, 1, 40):
            x, y = bez_pt(sg[:4], u); r = (sg[4] + (sg[5] - sg[4]) * u ** 0.85) / 2
            if not any(_in_mass(x, y, i, 0.88) for i in range(len(MASSES))): out.append((float(x), float(y), float(r)))
    return out

LIMB_X1 = 900.0                 # ana dal buradan sonra taçın içinde kaybolur
# görünen dalların ALT kenarından sarkan meyveler: (dal, x, tür, varyant, açılış dalgası|None, ölçek). Dalın arkasında çizilir:
# sap dalın altından çıkar. Adamın başının üstü (HEAD_ZONE) boş.
LIMB_FRUITS = [('r1', 352, 'fig', 0, 2, 1.0), ('r1', 372, 'fig', 1, 2, 0.95), ('r1', 416, 'grapes', 1, 2, 0.98), ('r1', 462, 'apricot', 0, 3, 1.0), ('r1', 482, 'apricot', 1, 3, 1.05),
               ('r1', 510, 'pom', 0, None, 1.0), ('r1', 806, 'pom', 1, 0, 0.95), ('bough', 836, 'apricot', 0, 1, 1.0), ('bough', 874, 'grapes', 0, 2, 0.95),
               ('r2', 402, 'apricot', 0, 1, 0.9), ('r2', 470, 'fig', 0, 3, 0.9)]
def limb_fruit_at(limb_, x):
    """dalın alt kenarındaki sap başlangıcı (2 px dalın arkasında)"""
    y, wd = _curve_at({'r1': R1, 'r2': LIMBS[6:8], 'bough': BOUGH}[limb_], x)
    return y + wd * 0.46 - 2.0

def fruit_spots():
    """meyve öbekleri: [(x, y, tür, varyant, açılış anı|None, faz, kütle, yaprak açıları)] — y: sap ucu.
    öbekler: ana dalın altında kısa saplı; kütlelerin yüzünde (yaprak arasından); kütlelerin alt kenarında."""
    rng = np.random.default_rng(2101)
    clusters = []
    def ok(x, y):
        if HEAD_ZONE[0] < x < HEAD_ZONE[1] and y > HEAD_ZONE[2]: return False
        if 880 < x < 1340 and y > 500: return False             # sarkık dal ve kuşların çevresi sade kalsın (tek odak)
        return all((x - c[0]) ** 2 + (y - c[1]) ** 2 > 62 ** 2 for c in clusters)
    # ana dalın altı
    x = 430
    while x < 2040:
        y, wd = r1_at(x)
        if ok(x, y) and x > LIMB_X1: clusters.append((x, y + wd * 0.32, 'bough'))          # görünen dalın altı: LIMB_FRUITS
        x += 62 + rng.random() * 40
    # kütlelerin alt kenarı ve yüzü
    for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES):
        for j in range(int(rx / 48)):
            a = math.pi * (0.12 + 0.76 * rng.random())
            fx = cx + math.cos(a) * rx * 0.86; fy = cy + math.sin(a) * ry * 0.8
            if ok(fx, fy): clusters.append((fx, fy, 'edge'))
        for j in range(int(rx / 42)):
            fx = cx + (rng.random() * 1.6 - 0.8) * rx * 0.78; fy = cy + (rng.random() * 1.1 - 0.25) * ry * 0.72
            if _in_mass(fx, fy, i, 0.82) and ok(fx, fy): clusters.append((fx, fy, 'face'))
    def mass_of(x, y):
        """meyveyi örten en öndeki kütle (kütlenin sol-alta düşen gölge payı dahil); yoksa en yakını"""
        cand = [i for i, (cx, cy, rx, ry, b, _) in enumerate(MASSES)
                if ((x - cx + 8) / (rx + 22)) ** 2 + ((y - cy - 12) / (ry + 30)) ** 2 < 1.0]
        if cand: return max(cand)
        return min(range(len(MASSES)), key=lambda i: ((x - MASSES[i][0]) / MASSES[i][2]) ** 2 + ((y - MASSES[i][1]) / MASSES[i][3]) ** 2)
    limb_pts = _limb_visible()
    FH = dict(pom=(62, 19), apricot=(46, 14), fig=(52, 14), grapes=(98, 29))          # tür: (sapla boy, yarı en)
    def on_limb(x, y, kind, n):
        """meyve öbeği (saplar ve yapraklar dahil) görünen bir dalın önüne düşüyor mu"""
        fh, hw = FH[kind]; hw += (n - 1) * 9.5 + 6
        for (lx, ly, r) in limb_pts:
            if abs(lx - x) < hw + r * 0.6 and y - 24 - r < ly < y + fh + 12 + r: return True
        return False
    def covered(x, y, kind, mi):
        """gövdesinin öndeki kütlelerce örtülen payı"""
        fh, hw = FH[kind]
        pts = [(x + a * hw * 0.8, y + b * fh) for a in (-1, 0, 1) for b in (0.35, 0.55, 0.75, 0.95)]
        return sum(any(_in_mass(px, py, i, 1.02) for i in range(mi + 1, len(MASSES))) for px, py in pts) / len(pts)
    rm = np.random.default_rng(2177); done = []
    pos_now = [(c[0], c[1]) for c in clusters]
    def settle(ci, x, y, kind, n, mi):
        """dala yapışan ya da öndeki kütlenin kestiği öbek yaprak kütlesinin yüzünde en yakın boş yere taşınır"""
        lim = 0.0 if kind == 'grapes' else 0.4
        def under(x, y):
            """üzüm salkımının altına başka öbek girmesin (yalnız yerleşmiş olanlara bakılır)"""
            return any(abs(x - a) < 46 and ((kind == 'grapes' and 0 < b - y < 112) or (kd == 'grapes' and 0 < y - b < 112)) for a, b, kd in done)
        def bad(x, y, mi): return on_limb(x, y, kind, n) or covered(x, y, kind, mi) > lim or under(x, y)
        if not bad(x, y, mi): return x, y, mi
        for q in range(400):
            R_ = 30 + 0.55 * q
            nx, ny = x + (rm.random() * 2 - 1) * R_ * 1.3, y - rm.random() * R_ + 12
            if HEAD_ZONE[0] < nx < HEAD_ZONE[1] and ny > HEAD_ZONE[2] or 880 < nx < 1340 and ny > 500: continue
            if any((nx - a) ** 2 + (ny - b) ** 2 < 74 ** 2 for j, (a, b) in enumerate(pos_now) if j != ci): continue
            m2 = mass_of(nx, ny)
            if not _in_mass(nx, ny, m2, 0.9) or bad(nx, ny, m2): continue
            pos_now[ci] = (nx, ny)
            return nx, ny, m2
        return None
    out = []
    for ci, (cx_, cy_, where) in enumerate(clusters):
        r_ = rng.random()
        kind = 'pom' if r_ < 0.25 else 'apricot' if r_ < 0.5 else 'fig' if r_ < 0.72 else 'grapes' if r_ < 0.89 else 'late'
        if where == 'face' and kind in ('grapes', 'late') and rng.random() < 0.6: kind = ('fig', 'apricot', 'pom')[int(rng.random() * 3)]
        n = 1 if kind == 'grapes' else 2 if kind == 'late' else (1 + int(rng.random() * 2.2))
        present = rng.random() < 0.3
        step = {'pom': 0, 'apricot': 1, 'fig': 2, 'grapes': 2, 'late': 3}[kind]
        if kind == 'late': kind = 'apricot' if ci % 2 else 'fig'            # dördüncü dalga (61.65): kayısı ve incirin ikinci dalgası
        mi = mass_of(cx_, cy_)
        st = settle(ci, cx_, cy_, kind, n, mi)
        leaves = [(-50 + rng.random() * 30) * (1 if rng.random() < 0.5 else -1) + (180 if rng.random() < 0.5 else 0) for _ in range(1 + int(rng.random() * 2))]
        if st is not None: cx_, cy_, mi = st; done.append((cx_, cy_, kind))
        for j in range(n):
            fx = cx_ + (j - (n - 1) / 2) * 19 + (rng.random() - 0.5) * 8
            fy = cy_ + (rng.random() - 0.5) * 6 + (9 if j % 2 else 0)
            v = int(rng.random() * 3)
            sc = 0.86 + 0.26 * rng.random()
            t0 = None if present else T_FRUIT[step] + 0.13 * clamp((fx - 140) / 1080) + 0.025 * j
            if st is None: continue                     # sığmadı (rastgele dizi bozulmasın diye çekiliş yine yapılır)
            out.append((float(fx), float(fy), kind, v, t0, rng.random() * 6.28, mi, leaves if j == 0 else [], sc))
    return out

# ============================ KUŞ ============================
def _bird_parts():
    """dala konan küçük ötücü (B'deki serçe), sola bakar. FK çözünürlükte. parts: body, head, tail, wing_up, wing_mid, wing_dn"""
    k = FK
    P_ = {}
    s = Sheet(int(56 * k), int(44 * k))
    pts = path([((10, 20), (16, 8), (34, 6), (44, 14)), ((44, 14), (50, 22), (46, 34), (34, 36)), ((34, 36), (24, 38), (14, 34), (10, 20))])
    A = s.shape(K(poly(pts), k), 'indigo', sh='night', sh2='deep', hi='lav', seed=800, tk=dict(r=9 * k), hi_amt=0.35)
    s.shape(K(poly(path([((10, 20), (10, 30), (18, 37), (28, 37)), ((28, 37), (22, 30), (18, 22), (14, 16))])), k), 'coral',
            sh='wood', hi='peach', seed=801, tk=dict(r=6 * k), clip=A)
    s.shape(K(poly([(24, 36), (26, 36), (26, 43), (24, 43)]), k), 'wood2', tone=None)
    s.shape(K(poly([(30, 36), (32, 36), (32, 43), (30, 43)]), k), 'wood2', tone=None)
    P_['body'] = rgba_img(rim_light(s.a, 'peach', 1.4 * k, 0.5, 9))
    s = Sheet(int(56 * k), int(44 * k))
    s.shape(K(poly(path([((22, 16), (32, 12), (44, 16), (48, 24)), ((48, 24), (40, 28), (30, 28), (22, 16))])), k), 'night',
            tone=None, sh='deep', sh_rng=(0, 1), seed=802)
    P_['wing_fold'] = s.img()
    s = Sheet(int(34 * k), int(30 * k))
    s.shape(K(ellipse(18, 15, 10, 9.5), k), 'indigo', sh='night', hi='lav', seed=810, tk=dict(r=5 * k), hi_amt=0.3)
    s.shape(K(poly(path([((9, 15), (10, 20), (14, 24), (20, 24)), ((20, 24), (16, 20), (12, 17), (9, 15))])), k), 'coral', tone=None)
    s.shape(K(poly([(9, 13), (1, 15.5), (9, 17)]), k), 'mustard', tone=None, sh='wood', sh_rng=(0, 1), seed=811)
    s.shape(K(ellipse(14, 12.5, 1.8, 1.8), k), 'deep', tone=None)
    s.shape(K(ellipse(13.4, 11.9, 0.6, 0.6), k), 'cream', tone=None)
    P_['head'] = rgba_img(rim_light(s.a, 'peach', 1.2 * k, 0.45, 10))
    s = Sheet(int(34 * k), int(18 * k))
    s.shape(K(poly(path([((1, 5), (10, 3.6), (20, 1.4), (31, 1.0)), ((31, 1.0), (33, 5.5), (33, 9.5), (31, 13.0)),
                         ((31, 13.0), (20, 11.6), (10, 9.6), (1, 8.4))])), k), 'night', sh='deep', hi='indigo', seed=820,
            tk=dict(r=4 * k), sh_rng=(0.3, 1.0), hi_amt=0.4)
    s.shape(K(poly([(22, 6.2), (32.5, 6.6), (32.5, 7.4), (22, 7.6)]), k), 'deep', tone=None)
    P_['tail'] = rgba_img(rim_light(s.a, 'lav', 1.0 * k, 0.35, 11))
    # uçuş kanatları: omuz sprite içinde (40, 36); kuş sola uçar, kanat ucu yukarı/aşağı ve hafif geride (sağda)
    for nm, (tx, ty), chord in (('up', (10, -34), 16), ('mid', (16, -6), 20), ('dn', (6, 28), 15)):
        s = Sheet(int(64 * k), int(72 * k))
        ox_, oy_ = 40, 36
        f0, b0 = (ox_ - 7, oy_ + 1), (ox_ + 11, oy_ + 3)
        tip = (ox_ + tx, oy_ + ty)
        lead = ((f0[0] - 3, f0[1] + ty * 0.35), (tip[0] - chord * 0.55, tip[1] - math.copysign(3, ty) * (abs(ty) > 10)))
        trail = ((tip[0] + chord * 0.2, tip[1] + ty * -0.25), (b0[0] + 4, b0[1] + ty * 0.3))
        pts = path([(f0, lead[0], lead[1], tip), (tip, trail[0], trail[1], b0)])
        s.shape(K(poly(pts), k), 'night', tone=None, sh='deep', sh_rng=(0.3, 1), seed=830)
        cov = path([(f0, (f0[0] - 1, f0[1] + ty * 0.2), (f0[0] + (tip[0] - f0[0]) * 0.35, f0[1] + ty * 0.38), (f0[0] + (tip[0] - f0[0]) * 0.45, f0[1] + ty * 0.45)),
                    ((f0[0] + (tip[0] - f0[0]) * 0.45, f0[1] + ty * 0.45), (b0[0] - 2, b0[1] + ty * 0.3), (b0[0] - 2, b0[1] + ty * 0.1), b0)])
        s.shape(K(poly(cov), k), 'indigo', tone=None, hi='lav', hi_rng=(0, 1), hi_amt=0.25, seed=831)
        P_['wing_' + nm] = s.img()
    return P_

# ============================ FİGÜR: KANONİK (figure.build_parts; BRIEF 3. tur A) + şafak kenar ışığı ============================
FIG_NAMES = ['head', 'body', 'uarm_near', 'farm_near', 'hand_near', 'uarm_far', 'farm_far', 'hand_far', 'foot', 'foot_far', 'lid']
_FP = None
def fig_parts():
    global _FP
    if _FP is None:
        def pth(n): return os.path.join(lib.ASSET_DIR, f'f1_cfig_{n}')
        p = pth('meta.json')
        ok = os.path.exists(p) and all(os.path.exists(pth(n + '.png')) for n in FIG_NAMES)
        if ok:
            meta = json.load(open(p)); ok = all(n in meta for n in FIG_NAMES)
        if ok:
            _FP = {n: (Image.open(pth(n + '.png')).copy(), tuple(meta[n])) for n in FIG_NAMES}
        else:
            P_ = FIG.build_parts(k=KF, rim=(col('peach'), mix('lav', 'peach', 0.5)))
            for n in FIG_NAMES: P_[n][0].save(pth(n + '.png'))
            json.dump({n: list(P_[n][1]) for n in FIG_NAMES}, open(p, 'w'))
            _FP = {n: P_[n] for n in FIG_NAMES}
    return _FP

BLINKS = [61.0, 64.2, 66.3, 68.55]
# göğüs ışığı: ORTAK KANONİK TANIM (shot_f2._heart_glow'un birebir kopyası; BRIEF 4. tur C)
HEART = (111.0, 84.0)                 # gövde birimi: kalp hizası, göğsün önü (yakın omzun hemen önü)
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

def stand_figure(pose_fn, pos, scale=S, depth=1.0, k=KF):
    """kanonik adam, ayakta (profil, sağa bakar), yüksek çözünürlüklü parçalarla. kök = ayak tabanı.
    El yenin ARKASINDA (yarıya kadar yenin içinde). Çizim sırası: uzak kol, gövde, ayaklar, göğüs ışığı, yakın kol."""
    P_ = fig_parts()
    root = Node(None, pos=pos, scale=scale / k, depth=depth, name='man')
    def g(key, d=0.0): return lambda t: pose_fn(t).get(key, d)
    body_y = -332 * k
    bimg, banc = P_['body']
    def bpos(t):
        p = pose_fn(t); return (p.get('dx', 0) * k, body_y + p.get('bob', 0) * k)
    shoulder = (FIG.SHOULDER[0] * k, FIG.SHOULDER[1] * k)
    def arm(nm, ks, ke):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]; h_img, h_anc = P_['hand_' + nm]
        hand = Node(h_img, anchor=h_anc, pos=(FIG.WRIST[0] * k, FIG.WRIST[1] * k), name='hand_' + nm)
        sleeve = Node(f_img, pos=(0, 0))
        fa = Node(None, anchor=f_anc, pos=(FIG.ELBOW[0] * k, FIG.ELBOW[1] * k), rot=g(ke), children=[hand, sleeve])
        return Node(u_img, anchor=u_anc, pos=shoulder, rot=g(ks), children=[fa])
    himg, hanc = P_['head']; limg, lanc = P_['lid']
    head = Node(himg, anchor=hanc, pos=(86 * k, 22 * k), rot=g('head'), name='head',
                children=[Node(limg, anchor=lanc, pos=(82 * k, 62 * k), visible=lambda t: any(b <= t < b + 0.13 for b in BLINKS))])
    body = Node(bimg, anchor=banc, pos=bpos, rot=g('lean'), sy=lambda t: pose_fn(t).get('breath', 1.0), shear=g('hem'), children=[head])
    bfar = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('far', 'sh_f', 'el_f')])
    bnear = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[arm('near', 'sh_n', 'el_n')])
    fimg, fanc = P_['foot']; ffimg, ffanc = P_['foot_far']
    foot_far = Node(ffimg, anchor=ffanc, pos=(12 * k, -12 * k))       # duruş: ayaklar hafif ayrık; uzak ayak koyu tonda
    foot_near = Node(fimg, anchor=fanc, pos=(1 * k, -10 * k))
    # göğüs ışığı: gövdeyle birlikte (nefes, eğilme); plan sonunda F2'nin ilk karesiyle aynı boy ve alfa
    gimg, simg = _GLOW
    def gscale(t):
        if t < T_IMAN: return 0.0
        a = ease_out((t - T_IMAN) / 0.55)
        grow = 0.84 + 0.16 * ease((t - T_IMAN - 0.3) / 0.75)                 # 68.9'a doğru hafifçe büyür
        pulse = 1.0 + 0.035 * math.sin(2 * math.pi * (t - T1) / 3.6)         # nefesle yavaş nabız (≤%5); T1'de 1.0
        return (0.55 + 0.45 * a) * grow * pulse
    def galpha(t): return smooth(T_IMAN, T_IMAN + 0.6, t)
    hp = (HEART[0] * k, HEART[1] * k)
    glow = Node(None, anchor=banc, pos=bpos, rot=g('lean'), children=[
        Node(simg, anchor=(simg.width / 2, simg.height / 2), pos=hp, scale=gscale, alpha=galpha),
        Node(gimg, anchor=(gimg.width / 2, gimg.height / 2), pos=hp, scale=gscale, alpha=galpha)])
    root.children = [bfar, body, foot_far, foot_near, glow, bnear]
    return root

def pose(t):
    """ayakta, kollar gevşek, dirsekler hafif bükük; başı hafifçe kalkık dallara bakar. İman anında bakışını yumuşakça indirir ve
    yakın eli göğsünün altına doğru hafifçe kalkar (ışığın altında kalır, onu örtmez). Nefes, hafif ağırlık ve etek salınımı."""
    br = math.sin(2 * math.pi * (t - T0) / 3.6)
    down = ease((t - T_IMAN) / 0.9)
    lift = ease((t - T_IMAN - 0.1) / 1.2)
    head = lerp(-5.0, 4.0, down) + 0.6 * math.sin(2 * math.pi * t / 5.3)
    return dict(sh_n=lerp(-1.0, EL_UP[0], lift) + 1.2 * br, el_n=lerp(-15.0, EL_UP[1], lift) + 1.0 * br, sh_f=5.0 + 0.8 * br, el_f=-13.0, head=head,
                lean=0.9 + 0.35 * math.sin(2 * math.pi * t / 7.1), bob=-0.9 * br, breath=1 + 0.004 * br,
                hem=-0.006 * (0.5 * math.sin(2 * math.pi * t / 3.1) + gust(t, MAN[0])))
EL_UP = (3.0, -44.0)

_GLOW = None

# ============================ ZEMİN ve ÖN PLAN ============================
def _ground():
    """ağaç altı ve öndeki zemin (dünya x -700..2600, y 960..2240); ağacın altı gölgede; aşağı doğru koyulaşır;
    mana bandı (ekran 1075–1345) sakin, orta-koyu, tek ton"""
    k = LK
    ox, oy, w0, h0 = -300, 960, 2200, 1280
    w, h = int(w0 * k), int(h0 * k)
    top = [(x * k, (40 + 5 * math.sin(x / 140.0) + 3 * math.sin(x / 47.0)) * k) for x in range(0, w0 + 1, 10)]
    A = mask(top + [(w, h), (0, h)], w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yy /= k; xx /= k
    X = xx + ox; Y = yy + oy
    edge = np.clip((yy - 40) / 26.0, 0, 1)
    A = A * (noise(h, w, 2600, 0, 0) < edge * 1.25)
    A = cv2.GaussianBlur(A.astype(np.float32), (0, 0), 0.4)
    sh = np.clip(1 - (((X - 900) / 1250.0) ** 2 + ((Y - 1012) / np.where(Y > 1012, 150.0, 60.0)) ** 2), 0, 1) ** 0.45
    lit = np.clip(0.64 - 0.38 * sh + 0.08 * np.clip((X - 300) / 2000.0, 0, 1), 0, 1)
    roll = 0.5 + 0.5 * np.sin(X / 230.0 + np.sin(X / 610.0) * 2.0 - Y / 38.0)        # bandın altında yumuşak çim dalgaları
    band = np.clip(0.2 + 0.015 * np.sin(X / 110.0 + Y / 70.0) - 0.12 * np.clip((Y - 1420) / 600.0, 0, 1)
                   + 0.09 * smooth(1350, 1470, Y) * roll ** 3, 0, 1)
    kk = smooth(1030, 1140, Y)
    t = lit * (1 - kk) + band * kk
    lay = paint(A, 'emerald', t, 0, 0, 2601, [('leaf2', 0.22, 0.58), ('petrol', 0.58, 0.95), ('deep', 0.9, 1.0)],
                [(SUNLEAF, 0.74, 1.0, 0.45), (RIMLEAF, 0.94, 1.0, 0.12)])
    img, (cx0, cy0) = crop(lay)
    return img, dict(o=(ox + cx0 / k, oy + cy0 / k))

def _blades(w, h, n=7, seed=0, base='emerald', sh='petrol', hi=None, spread=0.8, lean=0.0, k=1.0):
    """ince sivri ot öbeği: tabanı tane ile toprağa karışır. anchor (w/2, h) (k ile ölçekli)"""
    rng = np.random.default_rng(seed)
    W_, H_ = int(w * k), int(h * k)
    res = np.zeros((H_, W_, 4), np.float32)
    for i in range(n):
        bx = w / 2 + (rng.random() - 0.5) * w * 0.36
        lx = (rng.random() - 0.5 + lean) * w * spread
        bh = h * (0.45 + 0.55 * rng.random()); bw = w * (0.022 + 0.022 * rng.random())
        tip = (bx + lx, h - bh)
        pts = path([((bx - bw * 0.3, h + 2), (bx - bw * 0.7, h - bh * 0.45), (tip[0] - lx * 0.25, tip[1] + bh * 0.18), tip),
                    (tip, (tip[0] - lx * 0.12, tip[1] + bh * 0.3), (bx + bw * 0.6, h - bh * 0.42), (bx + bw * 0.3, h + 2))])
        A = mask_from(poly([(x * k, y * k) for x, y in pts]), H_, W_)
        t = tone_lin(H_, W_, (0, (h - bh) * k), (0, H_)) * 0.9 + 0.1 * (i % 2)
        lay = paint(A, base, t, 0, 0, seed + i, [(sh, 0.35, 0.95)], [(hi, 0.8, 1.0, 0.5)] if hi is not None else ())
        over(res, lay)
    yy = np.arange(H_, dtype=np.float32)[:, None]
    fade = np.clip((H_ - yy) / (H_ * 0.34), 0, 1)      # taban taneyle zemine erir (kesik kenar yok)
    keep = noise(H_, W_, seed + 40) < fade * 1.1
    res[..., 3] *= keep
    return rgba_img(res)

def _mounds(w, h, seed, lights=True):
    """ön plan tümsekleri (tek geniş parça): yuvarlak öbekler, altı dolu"""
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
    fill = mask([(0, 285), (w, 285), (w, h), (0, h)], w, h)
    over(res, paint(fill, mix('leaf2', 'petrol', 0.3), np.full((h, w), 0.18, np.float32) - 0.1 * smooth(420, 640, yy), 0, 0, seed,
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
        lay = rim_light(lay, RIMLEAF, width=3.0, dens=0.35, seed=seed + 30 + j)
        over(res, lay, x0, y0)
    return rgba_img(res)

FLK = 1.4                                   # ön plan çiçek çizim çözünürlüğü
def _shade_flower(i, stem_h=130, r=26, dark=0.0, k=FLK):
    im = flower_img(r * k, petals=5 + i % 2, base=['cream', 'rose', 'sand'][i], sh=['peach', 'coral', 'peach'][i], center='mustard', csh='wood',
                    seed=2660 + i + stem_h, stem_h=int(stem_h * k))
    a = np.asarray(im, np.float32) / 255.0
    a = a.copy(); a[..., :3] = a[..., :3] * (0.86 - dark) + C['lav'] * 0.06 + C['petrol'] * dark * 0.6
    a = rim_light(a, 'peach', width=2.0 * k * r / 26, dens=0.5 - dark, seed=15 + i)
    hh, ww = a.shape[:2]
    a[..., 3] *= noise_raw(hh, ww, 1, 2670 + i) < np.clip((hh - np.arange(hh, dtype=np.float32)[:, None]) / (0.24 * hh), 0, 1) * 1.05    # sap otun içinde erir
    return rgba_img(a)

BFK = 1.5
def _bfly_wing(k=BFK):
    w, h = 34, 40
    s = Sheet(int(w * k), int(h * k))
    up = path([((w, 18), (w - 10, 4), (8, -2), (3, 8)), ((3, 8), (0, 16), (14, 20), (w, 20))])
    lo = path([((w, 21), (22, 22), (8, 30), (12, 37)), ((12, 37), (18, 41), (28, 32), (w, 24))])
    s.shape(K(poly(up), k), 'mustard', sh='coral', hi='cream', seed=880, tk=dict(r=6 * k), hi_amt=0.4)
    s.shape(K(poly(lo), k), 'coral', sh='plum', seed=881, tk=dict(r=5 * k))
    s.shape(K(ellipse(9, 9, 3.2, 3.2), k), 'cream', tone=None)
    return s.img()

def _bfly_body(k=BFK):
    s = Sheet(int(10 * k), int(26 * k))
    s.shape(K(ellipse(5, 13, 2.6, 10), k), 'deep', tone=None)
    return s.img()

def _fall_leaf(seed):
    return _leaf(26, 11, seed, 'mustard' if seed % 2 else 'emerald', 'wood' if seed % 2 else 'petrol')

def _shadow(rx, ry, dens=0.55, seed=60, color='deep'):
    return shadow_img(rx, ry, color=color, dens=dens, seed=seed)

class Overlay:
    """her karede hesaplanan küçük RGBA kaplamayı yerel koordinatta çizer (çayır rüzgâr dalgası)"""
    def __init__(self, fn): self.fn = fn
    def __call__(self, canvas, M, t, a):
        from engine import blit, mT
        r = self.fn(t)
        if r is None: return
        arr, ox, oy = r
        n = Node(rgba_img(arr))
        blit(canvas, n, M @ mT(ox, oy), a)

# ============================ KURULUM ============================
def fg_scale(d, base=1.0, d_eff=1.0):
    """ön plan büyümesini paralaks derinliğinden ayır: net büyüme z^d_eff"""
    return lambda t: base * cam(t)[2] ** (d_eff - d)

def fg_y(Ys, d):
    """ön plan öğesinin tabanı ekranda Ys'de kalsın (yatay paralaks ve büyüme sürer; dikeyde kadrajdan çıkmaz)"""
    def f(t):
        cx, cy, z = cam(t)
        return REF[1] + (cy - REF[1]) * d + (Ys - 960.0) / (z ** d)
    return f

def build():
    global _GLOW
    _GLOW = (cached('f1_cglow', lambda: _heart_glow()[0]), cached('f1_cglowsoft', lambda: _heart_glow()[1]))
    L = []
    # --- gök ve şafak bulutları
    L.append(Node(cached('f1_sky', _sky), pos=(SKY_BOX[0], SKY_BOX[1]), depth=0.12))
    for i, (x, y, w, h, sp) in enumerate([(900, 300, 330, 92, 7.0), (1240, 150, 280, 80, 6.0), (420, 40, 300, 84, 5.5), (1480, 420, 220, 64, 8.0)]):
        c = cached(f'f1_cloud{i}', lambda w=w, h=h, i=i: _cloud(w, h, 2700 + i))
        L.append(Node(c, pos=(lambda t, x=x, y=y, sp=sp: (x + sp * (t - T0), y)), depth=0.2))
    # --- uzak, orta tepeler; uzak ağaçlar; çit; çayır
    L.append(Node(cached('f1_far', _far), pos=(-300, 590), depth=0.32))
    L.append(Node(cached('f1_mid', _mid), pos=(-400, 670), scale=1.0 / MK, depth=0.55))
    rp = ridge(2300, 70, [(24, 700), (10, 210), (4, 70)], seed=1641)
    def ridge_y(x): return 670 + float(np.interp(x + 400, [p[0] for p in rp], [p[1] for p in rp]))
    for i, (x, sc) in enumerate([(-120, 0.9), (60, 0.7), (980, 0.85), (1060, 0.65), (1500, 1.0), (1580, 0.75), (1900, 0.8)]):
        dt = cached(f'f1_dtree{i % 3}', lambda i=i: _dtree(2760 + i))
        L.append(Node(dt, anchor=(dt.size[0] / 2, dt.size[1]), pos=(x, ridge_y(x) + 9), scale=sc, rot=sway(0.8, 3.1 + i * 0.4, i), depth=0.55))
    mist = cached('f1_mist', _mist)
    L.append(Node(mist, pos=(lambda t: (-900 + 7.0 * (t - T0), 770)), scale=1.0 / LK, alpha=(lambda t: 0.85 + 0.15 * math.sin(2 * math.pi * t / 6.1)), depth=0.66))
    L.append(Node(cached('f1_meadow', _meadow), pos=(-700, 870), scale=1.0 / LK, depth=0.8))
    L.append(Node(cached('f1_hedge2', _hedge), anchor=(0, HEDGE_B * LK), pos=(-640, 948), scale=1.0 / LK, depth=0.78))
    streaks = [cached(f'f1_streak{i}', lambda i=i: _streak(i)) for i in range(3)]
    for j in range(7):
        per = 4.2 + 0.5 * (j % 3); off = j * 1.37
        y_ = 905 + 16 * (j % 4) + 6 * (j % 2)
        def spos(t, per=per, off=off, y_=y_, j=j):
            u = ((t - T0 + off) % per) / per
            return (-500 + (j % 4) * 520 + 900 * u, y_)
        def salpha(t, per=per, off=off):
            u = ((t - T0 + off) % per) / per
            return math.sin(math.pi * u) ** 1.5 * 0.9
        L.append(Node(streaks[j % 3], anchor=(0, 23 * LK), pos=spos, alpha=salpha, scale=1.0 / LK, depth=0.8))
    # --- ağaç
    sprig_imgs = [cached(f'f1_sprig{j}', lambda j=j: _sprig(2200 + j * 11)) for j in range(4)]
    sprig_g = [cached(f'f1_sprigg{j}', lambda j=j: _sprig(2200 + j * 11, stem_c=mix('leaf2', 'wood2', 0.3))) for j in range(4)]     # arka taç: sönük sap
    names = ['f1_farside', 'f1_canback', 'f1_trunk'] + [f'f1_skirt{i}' for i in range(len(SKIRT))] + [f'f1_mass{i}' for i in range(len(MASSES))] + [f'f1_massl{i}' for i in range(len(MASSES))]
    TA = asset_group(names, _tree_build)
    def put(nm, **kw):
        img, m = TA[nm]
        return Node(img, pos=tuple(m['o']), scale=1.0 / TK, **kw)
    # uzak yüz (adamın arkası): ayrı derinlik, çok yavaş nefes
    fimg, fm = TA['f1_farside']
    L.append(Node(fimg, pos=tuple(fm['o']), scale=1.0 / TK, depth=0.965))
    # eteğindeki ışıklı yaprak öbekleri: kendi dalının ucundan hafifçe salınır, kenarlarında birkaç sarkan yaprak
    for i, (cx, cy, rx, ry, b, bias) in enumerate(SKIRT):
        img, m = TA[f'f1_skirt{i}']; o_ = m['o']
        sk = Node(img, anchor=((cx - o_[0]) * TK, (cy - ry - o_[1]) * TK), pos=(cx, cy - ry), scale=1.0 / TK, rot=wind(1.8, 2.6 + 0.37 * (i % 4), i * 1.4, cx, g=1.0), depth=0.965)
        for q, (dx_, dy_, a_) in enumerate(((-0.55, 0.62, 60), (0.42, 0.7, 25), (0.86, 0.12, -10))):
            if bias < -0.15 and q != 1: continue
            sk.children.append(Node(sprig_g[(i + q) % 4], anchor=(6 * 1.3, 8 * 1.3), pos=((cx + dx_ * rx - o_[0]) * TK, (cy + dy_ * ry - o_[1]) * TK),
                                    scale=0.62 * TK / 1.3, rot=sway(4.5, 1.8 + 0.29 * q, i + q * 2.0, base=a_)))
        L.append(sk)
    PIV = (300.0, 900.0)
    tree = Node(None, anchor=PIV, pos=PIV, rot=sway(0.1, 5.3, 0.4), depth=1.0)
    tree.children.append(put('f1_canback'))
    fa = fruit_assets()
    spots = fruit_spots()
    leafs = [cached(f'f1_fleaf{j}', lambda j=j: _leaf(34, 14, 2300 + j, ('emerald', 'leaf2', SUNLEAF)[j % 3], 'petrol', k=TK)) for j in range(3)]
    for j, (lb, fx, kind, v, step, sc) in enumerate(LIMB_FRUITS):            # görünen dalın altından sarkanlar: dalın ARKASINDA
        fy = limb_fruit_at(lb, fx); img = fa[(kind, 'b%d' % v)]
        t0 = None if step is None else T_FRUIT[step] + 0.13 * clamp((fx - 140) / 1080) + 0.02 * (j % 2)
        lf = leafs[j % 3]; la = (28, 148, 40, 160)[j % 4]
        tree.children.append(Node(lf, anchor=(4 * TK, lf.height / 2), pos=(fx, fy + 1), rot=wind(5.0, 2.3 + (j % 3) * 0.3, j * 1.9, fx, base=la, g=1.0),
                                  scale=(lambda t, t0=t0: (1.0 if t0 is None else pop(t, t0 - 0.04, 0.17)) * 0.85 / TK)))
        tree.children.append(Node(img, anchor=(img.width / 2, 2), pos=(fx, fy), rot=wind(2.6, 2.1 + (j * 0.37) % 1.0, j * 1.3, fx, g=1.1),
                                  scale=(lambda t, t0=t0, sc=sc: sc / FK * (1.0 if t0 is None else pop(t, t0, 0.15)))))
    tree.children.append(put('f1_trunk'))
    mass_nodes = []
    for i in range(len(MASSES)):
        img, m = TA[f'f1_mass{i}']
        ox_, oy_ = m['o']; ccx, ccy = m['c']
        an = ((ccx - ox_) * TK, (ccy - oy_ + MASSES[i][3] * 0.6) * TK)
        amp = 1.35 + 0.6 * ((i * 7) % 5) / 4
        mn = Node(img, anchor=an, pos=(ccx, ccy + MASSES[i][3] * 0.6), scale=1.0 / TK,
                  rot=wind(amp, 2.7 + (i % 5) * 0.41, i * 1.3, ccx, g=1.0))
        limg, lm = TA[f'f1_massl{i}']
        mn.children.append(Node(None, hook=LitGust(limg, lm['o'][0], TK)))
        mass_nodes.append(mn)
        tree.children.append(mn)
    # sarkan yaprak demetleri (kütle kenarları)
    for j, (mi, sx_, sy_, a_) in enumerate([(8, -350, 480, 70), (9, 0, 500, 50), (16, 1960, 600, -20), (17, 2090, 630, -40),
                                           (15, 1800, 560, 10), (14, 1610, 540, 20), (13, 1420, 515, 30), (12, 1180, 500, 25),
                                           (8, 916, 508, 48), (8, 958, 516, 30), (8, 1010, 520, 62), (7, 846, 500, 72), (12, 1080, 508, 62), (13, 1112, 506, 30), (14, 1303, 519, 40)]):
        img, m = TA[f'f1_mass{mi}']
        mn = mass_nodes[mi]; ox_, oy_ = m['o']
        mn.children.append(Node(sprig_imgs[j % 4], anchor=(6 * 1.3, 8 * 1.3), pos=((sx_ - ox_) * TK, (sy_ - oy_) * TK), scale=TK / 1.3,
                                rot=sway(4.0, 1.7 + (j % 4) * 0.33, j * 2.1, base=a_)))
    # meyve öbekleri: kütlenin çocuğu (salınımla birlikte); önce yaprak, sonra meyve (sapından sarkar)
    for (fx, fy, kind, v, t0, ph, mi, leaves, sc) in spots:
        img_m, m = TA[f'f1_mass{mi}']
        ox_, oy_ = m['o']
        px, py = (fx - ox_) * TK, (fy - oy_) * TK
        for q, la in enumerate(leaves):
            lf = leafs[(int(fx) + q) % 3]
            sc_l = (lambda t, t0=t0: 1.0 if t0 is None else pop(t, t0 - 0.04, 0.17))
            mass_nodes[mi].children.append(Node(lf, anchor=(4 * TK, lf.height / 2), pos=(px, py - 2), scale=sc_l,
                                                rot=wind(5.0, 2.3 + q * 0.4, ph + q, fx, base=la, g=1.0)))
    for (fx, fy, kind, v, t0, ph, mi, leaves, sc) in spots:
        img = fa[(kind, v)]
        img_m, m = TA[f'f1_mass{mi}']
        ox_, oy_ = m['o']
        per = 2.0 + (ph % 1.0) * 1.2
        node = Node(img, anchor=(img.width / 2, 2), pos=((fx - ox_) * TK, (fy - oy_) * TK),
                    scale=(lambda t, t0=t0, sc=sc: (TK / FK) * sc * (1.0 if t0 is None else pop(t, t0, 0.15))),
                    rot=wind(2.6, per, ph, fx, g=1.1))
        mass_nodes[mi].children.append(node)
    # --- sarkık yüklü dal: meyveler, yapraklar, dik incirler ve kuşlar (dalın çocuğu: dal kuş konunca hafifçe esner)
    bimg_, bm_ = cached('f1_bough2', _bough, meta=True)
    def bough_rot(t):
        r = 0.32 * math.sin(2 * math.pi * t / 3.3 + 0.7) + 0.26 * gust(t, 1100.0)
        for tl, amp in ((BIRDS[0][2], 0.4), (BIRDS[1][2], 0.33)):
            if t > tl: r += amp * math.exp(-(t - tl) / 0.38) * math.sin(2 * math.pi * (t - tl) / 0.55)
        return r
    bough = Node(None, anchor=BOUGH_PIV, pos=BOUGH_PIV, rot=bough_rot, name='bough')
    bough.children.append(Node(bimg_, pos=tuple(bm_['o']), scale=1.0 / TK))
    for j, (x_, a_, sc_) in enumerate(((868, 62, 0.8), (930, 78, 0.72), (962, 20, 0.6), (1304, -20, 0.62))):         # yaprak demetleri
        y_, wd_ = bough_at(x_)
        bough.children.append(Node(sprig_imgs[(j + 1) % 4], anchor=(6 * 1.3, 8 * 1.3), pos=(x_, y_), scale=sc_ / 1.3, rot=wind(3.5, 1.9 + 0.31 * j, j * 2.0, x_, base=a_)))
    for j, (x_, la) in enumerate(((884, -55), (905, 150), (948, -48), (975, 172), (1010, 160), (1070, 30), (1100, 205), (1170, 150), (1232, 20), (1288, 190), (1300, -10))):
        y_, wd_ = bough_at(x_)
        lf = leafs[j % 3]
        bough.children.append(Node(lf, anchor=(4 * TK, lf.height / 2), pos=(x_, y_ - wd_ * 0.2), scale=0.95 / TK,
                                   rot=wind(4.0, 2.2 + 0.3 * (j % 3), j * 1.7, x_, base=la, g=1.0)))
    hang = [(988, 'pom', 0, 20, 1.0), (1012, 'apricot', 1, 12, 0.95), (1131, 'grapes', 2, 22, 0.9), (1251, 'fig', 0, 18, 1.0), (1282, 'apricot', 2, 6, 0.9)]
    for (x_, kind, v, ln, sc_) in hang:
        y_, wd_ = bough_at(x_)
        img = fa[(kind, v)]
        if x_ in (1131, 1251, 988): y_ += {1131: 22, 1251: 18, 988: 20}[x_]; wd_ = 0      # yan dalcığın ucundan sarkar
        bough.children.append(Node(img, anchor=(img.width / 2, 2), pos=(x_ + {1131: -4, 1251: 5, 988: -7}.get(x_, 0), y_ + wd_ * 0.3),
                                   scale=sc_ / FK, rot=wind(2.4, 2.3 + (x_ % 7) * 0.1, x_ * 0.01, x_, g=1.0)))
    BPN = ['body', 'wing_fold', 'head', 'tail', 'wing_up', 'wing_mid', 'wing_dn']
    _bp = {}
    def bpart(nm):
        if not _bp: _bp.update(_bird_parts())
        return _bp[nm]
    birdimgs = {nm: cached(f'f1_bird_{nm}', lambda nm=nm: bpart(nm)) for nm in BPN}
    figup = cached('f1_figup', lambda: fruit_fig_up(2390, FIG_STEM, FIG_R)[0])
    for bi, (px, t_in, t_land, t_peck) in enumerate(BIRDS):
        base, fsc, adeg = fig_place(px)
        th = fig_swing(t_peck)
        cxy = (figup.width / 2, figup.height - 2 * FK)
        ang = math.radians(adeg)
        bitten = cached(f'f1_figbite{bi}', lambda adeg=adeg: fruit_fig_up(2390, FIG_STEM, FIG_R, bite=adeg)[0])
        # altta ısırılmış incir, üstte bütün incir: ilk vuruştan sonra bütün olan yumuşakça çekilir (pat diye değil)
        fnode = Node(None, anchor=cxy, pos=base, scale=fsc / FK, rot=(lambda t, th=th, bi=bi: th(t) + 1.0 * math.sin(2 * math.pi * t / 2.6 + bi)),
                     children=[Node(bitten), Node(figup, alpha=(lambda t, tp=t_peck: 1.0 - float(smooth(tp + PECK_PK - 0.04, tp + PECK_PK + 0.32, t))))])
        bough.children.append(fnode)
    for bi, (px, t_in, t_land, t_peck) in enumerate(BIRDS):
        perch = perch_of(px)
        cx_, cy_, z_ = cam(t_in)
        sy_p = 960 + (perch[1] - cy_) * z_                              # konma noktasının o anki ekran y'si
        start = (cx_ + (BIRD_ARC[bi][2] - 540.0) / z_, cy_ + (sy_p - BIRD_ARC[bi][0] - 960.0) / z_)   # kadraj dışı (sağ), yukarıda
        bough.children.append(_bird_node(birdimgs, bi, perch, t_in, t_land, start, t_peck))
    tree.children.append(bough)
    L.append(tree)
    # --- zemin
    gimg, gm = cached('f1_ground', _ground, meta=True)
    L.append(Node(gimg, pos=tuple(gm['o']), scale=1.0 / LK, depth=1.0))
    for i, gx in enumerate([-120, 40, 150, 380, 860, 1000, 1140, 1290, 1430, 1570, 1720, 1860, 2010, 2160, 2300]):
        g_ = cached(f'f1_gtuft{i % 3}', lambda i=i: _blades(70, 58, n=8, seed=2380 + i, base='emerald', sh='petrol', hi=SUNLEAF, k=1.4))
        L.append(Node(g_, anchor=(35 * 1.4, 58 * 1.4), pos=(gx, G + 6 + (i % 3) * 4), scale=1 / 1.4, rot=wind(3.5, 2.3 + (i % 4) * 0.35, i * 1.9, gx), depth=1.0))
    # --- adam ve gölgesi
    L.append(Node(cached('f1_mansh', lambda: _shadow(105, 12, dens=0.5, seed=63)), anchor=(115, 16), pos=(MAN[0] + 6, G + 1), scale=1 / 1.5, depth=1.0))
    L.append(stand_figure(pose, MAN))
    # --- ön plan (alt bölüm, bandın dışında): tabanı ekrana bağlı, yatay paralaks güçlü
    rng = np.random.default_rng(14)
    D_T, D_FG, D_FR = 1.2, 1.45, 1.6        # ön plan paralaks derinlikleri (dönüşte ön plan ≤ ~12 px/kare)
    for i in range(18):
        gx = -200 + i * 145 + rng.random() * 70; ys = 1430 + rng.random() * 150
        g_ = cached(f'f1_tuft{i % 3}', lambda i=i: _blades(60, 46, n=6, seed=2470 + i, base='leaf2', sh='petrol', hi=None, k=1.5))
        L.append(Node(g_, anchor=(30 * 1.5, 46 * 1.5), pos=(lambda t, gx=gx, ys=ys: (gx, fg_y(ys, D_T)(t))), scale=fg_scale(D_T, (0.9 + 0.5 * rng.random()) / 1.5),
                      rot=wind(4.0, 2.6 + (i % 4) * 0.4, i * 1.7, gx), depth=D_T))
    # bandın hemen altı (1345–1500): gölgede küçük çiçek çiftleri (bir kısmı otun arkasında) ve alçak, düşük kontrastlı ot öbekleri — sakin
    rng_s = np.random.default_rng(57)
    lowf = [cached(f'f1_lowflw{j}', lambda j=j: _shade_flower(j, 24, 10, 0.12)) for j in range(3)]
    for i, (fx, ys) in enumerate(((60, 1452), (92, 1476), (520, 1430), (548, 1462), (590, 1440), (1130, 1468), (1166, 1446), (1640, 1458), (1668, 1484))):
        fl = lowf[(i * 2) % 3]
        L.append(Node(fl, anchor=(fl.size[0] / 2, fl.size[1]), pos=(lambda t, fx=fx, ys=ys: (fx, fg_y(ys, 1.1)(t))),
                      scale=fg_scale(1.1, (0.75 + 0.45 * rng_s.random()) / FLK), rot=wind(5.0, 2.2 + i * 0.17, i, fx, base=(rng_s.random() - 0.5) * 20), depth=1.1))
    lowt = [cached(f'f1_lowtuft{j}', lambda j=j: _blades(54, 34, n=6, seed=2700 + j, base=mix('leaf2', 'emerald', 0.35), sh='petrol',
                                                          hi=mix(SUNLEAF, 'leaf2', 0.45), k=1.5)) for j in range(3)]
    for i in range(26):
        gx = -300 + i * 105 + rng_s.random() * 60; ys = 1405 + rng_s.random() * 85
        L.append(Node(lowt[i % 3], anchor=(27 * 1.5, 34 * 1.5), pos=(lambda t, gx=gx, ys=ys: (gx, fg_y(ys, 1.1)(t))),
                      scale=fg_scale(1.1, (0.8 + 0.5 * rng_s.random()) / 1.5), rot=wind(4.0, 2.4 + (i % 4) * 0.3, i * 1.1, gx), depth=1.1))
    mo = cached('f1_mounds4', lambda: _mounds(3600, 660, 2500))
    for mx_, sy_ in ((1000.0, 1992), (3350.0, 2002)):                   # iki parça: yatay paralakste kenar hiç açılmaz
        L.append(Node(mo, anchor=(mo.size[0] / 2, mo.size[1]), pos=(lambda t, mx_=mx_, sy_=sy_: (mx_, fg_y(sy_, D_FG)(t))),
                      scale=fg_scale(D_FG, 0.8, 0.6), depth=D_FG))         # itmede az büyür: tepeleri mana bandına çıkmaz
    # çiçekler: 2–3'lü öbekler; sap boyu, eğim (5–12°) ve boy (0.7–1.2) değişken; bir kısmı uzun otların arkasında yarı gizli
    rngf = np.random.default_rng(31)
    behind, front = [], []
    cx0, ci = -480.0, 0
    while cx0 < 3000:
        n = 2 + int(rngf.random() * 1.7)
        for q in range(n):
            fx = cx0 + (q - (n - 1) / 2) * (38 + rngf.random() * 34) + (rngf.random() - 0.5) * 20
            ys = 1765 + (rngf.random() - 0.5) * 90
            stem = (90, 130, 175)[int(rngf.random() * 3)]
            tilt = (5 + 7 * rngf.random()) * (1 if rngf.random() < 0.5 else -1)
            item = (fx, ys, stem, (ci + q) % 3, 0.7 + 0.5 * rngf.random(), tilt, ci * 3 + q)
            (behind if rngf.random() < 0.4 else front).append(item)
        cx0 += 300 + rngf.random() * 230; ci += 1
    def add_flowers(items):
        for (fx, ys, stem, j, sc_, tilt, i) in items:
            fl = cached(f'f1_flw{j}_{stem}', lambda j=j, stem=stem: _shade_flower(j, stem))
            L.append(Node(fl, anchor=(fl.size[0] / 2, fl.size[1]), pos=(lambda t, fx=fx, ys=ys: (fx, fg_y(ys, D_FG)(t))),
                          scale=fg_scale(D_FG, sc_ / FLK), rot=wind(6.5, 2.1 + (i % 9) * 0.13, i, fx, base=tilt), depth=D_FG))
    add_flowers(behind)
    fgr = [cached(f'f1_fgrass{j}', lambda j=j: _blades(170, 250, n=12, seed=2490 + j, base='emerald', sh='leaf2', hi=SUNLEAF, k=1.4)) for j in range(4)]
    for i in range(30):
        gx = -500 + i * 125 + rng.random() * 70; ys = 1840 + rng.random() * 60
        L.append(Node(fgr[i % 4], anchor=(fgr[0].width / 2, fgr[0].height), pos=(lambda t, gx=gx, ys=ys: (gx, fg_y(ys, D_FG)(t))),
                      scale=fg_scale(D_FG, (0.85 + 0.3 * rng.random()) / 1.4), rot=wind(7.5, 2.4 + (i % 3) * 0.5, i, gx, g=1.15), depth=D_FG))
    add_flowers(front)
    fr_ = [cached(f'f1_fringe{j}', lambda j=j: _blades(240, 470, n=9, seed=2560 + j, base='petrol', sh='deep', hi='leaf2', k=1.4)) for j in range(4)]
    for i in range(44):
        gx = -900 + i * 95 + rng.random() * 40; ys = 2010 + rng.random() * 50
        L.append(Node(fr_[i % 4], anchor=(120 * 1.4, 470 * 1.4), pos=(lambda t, gx=gx, ys=ys: (gx, fg_y(ys, D_FR)(t))),
                      scale=fg_scale(D_FR, (0.52 + 0.25 * ((i * 7) % 5) / 4) / 1.4), rot=wind(6.0, 2.7 + (i % 3) * 0.4, i * 1.3, gx, g=1.15), depth=D_FR))
    # kelebek (alt bölümde, çiçeklerin üstünde)
    wing = cached('f1_bwing', _bfly_wing); bbody = cached('f1_bbody', _bfly_body)
    def bfpos(t):
        cx, cy, z = cam(t)
        return (cx * 0.9 + 80 + 260 * math.sin(2 * math.pi * t / 8.3 + 0.6) + 50 * math.sin(2 * math.pi * t / 2.3),
                fg_y(1690 + 50 * math.sin(2 * math.pi * t / 5.1 + 1.0) + 20 * math.sin(2 * math.pi * t / 1.4), D_T)(t))
    def bflap(t): return 0.22 + 0.78 * abs(math.cos(2 * math.pi * t / 0.36))
    def btilt(t):
        x0 = bfpos(t - 0.05)[0]; x1 = bfpos(t + 0.05)[0]
        return clamp((x1 - x0) * 0.6, -18, 18)
    ww, wh = wing.size
    L.append(Node(None, pos=bfpos, rot=btilt, depth=D_T, children=[
        Node(wing, anchor=(ww, wh / 2), pos=(0, 0), sx=bflap, scale=1 / BFK),
        Node(wing, anchor=(ww, wh / 2), pos=(0, 0), sx=(lambda t: -bflap(t)), scale=1 / BFK),
        Node(bbody, anchor=(bbody.size[0] / 2, bbody.size[1] / 2), pos=(0, 0), scale=1 / BFK)]))
    return F1Shot(T0, T1, Camera(cam, ref=REF), L, bg=(40, 60, 70))

# ---- kuşlar: (konma x'i, giriş, konma, ilk gagalama) — ikisi de 63.70'ten sonra sağdan girer, süzülüp yavaşlayarak konar
BIRDS = [(1084.0, 63.72, 64.62, 65.05), (1212.0, 63.80, 64.56, 64.88)]
BIRD_ARC = [(130.0, 18.0, 1150.0), (66.0, 2.0, 1185.0)]    # (girişte konma noktasından yükseklik, yayın karnı, giriş x'i): ekran px / dünya px / ekran px
FLY_B, FLY_VE = 0.42, 0.16                  # yolun ilk %42'si eşit hız, sonra yavaşlama; konma anındaki hız payı
def fly_e(u):
    """uçuş yolu payı: eşit hız, ardından doğrusal yavaşlama (konarken hız ~%16)"""
    f = lambda u: u if u <= FLY_B else u - (1 - FLY_VE) * (u - FLY_B) ** 2 / (2 * (1 - FLY_B))
    return f(clamp(u)) / f(1.0)
FOLD = 0.14
def flap(t, t_in, t_land):
    """kanat açıklığı (+1 yukarı, −1 aşağı): kanat çırpışı, süzülüş, konarken yukarı açılıp fren"""
    u = (t - t_in) / (t_land - t_in)
    beat = math.cos(2 * math.pi * (t - t_in) / 0.27)
    glide = 0.62 + 0.10 * math.sin(2 * math.pi * (t - t_in) / 0.5)
    a = beat * (1 - float(smooth(0.42, 0.56, u))) + glide * float(smooth(0.42, 0.56, u))
    a = lerp(a, 1.0, float(smooth(0.74, 0.88, u)))
    return lerp(a, 0.1, float(smooth(t_land, t_land + FOLD, t)))          # konunca kanat iner ve katlanır
BS = 1.25                                   # kuş boyu (dünya birimi / sprite K birimi)
PECK_PER, PECK_W, PECK_A = 1.05, 0.36, 30.0
PECK_PK = PECK_PER * PECK_W / 2             # vuruşun tepesine kadar geçen süre
PECK_BODY, PECK_HEAD = 0.55, 1.15         # vuruşta gövde öne eğilir (−16.5°), baş iner (−34.5°)
FIG_R, FIG_STEM = 13.0, 4.0
FIG_S = 1.08                                # dik incirin boyu
FIG_C = (0.0, -(FIG_STEM + 1.35 * FIG_R) - 2.0)

def _rot(d, v):
    a = math.radians(d); c, s_ = math.cos(a), math.sin(a)
    return (c * v[0] - s_ * v[1], s_ * v[0] + c * v[1])

def beak_off(body_deg, head_deg):
    """gaga ucunun konma noktasına göre dünya ofseti (kuş gövdesi body_deg, başı head_deg döndüğünde)"""
    hx, hy = _rot(head_deg, (1 - 20, 15.5 - 24))
    bx, by = _rot(body_deg, (16 - 28 + hx, 14 - 43 + hy))
    return (BS * bx, BS * by)

PECK_N = 3                                  # üç vuruş; sonra kuş yalnız yavaşça etrafa bakar (iman anında kenarda kıpırtı yok)
def peck_amt(t, t0):
    if t < t0 or t >= t0 + PECK_N * PECK_PER: return 0.0
    u = ((t - t0) % PECK_PER) / PECK_PER
    return PECK_A * math.sin(math.pi * u / PECK_W) ** 2 if u < PECK_W else 0.0

def idle_w(t, t0):
    """gagalamalar arasında başın etrafa bakması (vuruş öncesi ve sırasında yumuşakça 0)"""
    if t < t0 - 0.2: return 1.0
    n = math.floor((t - t0) / PECK_PER)
    w = 0.0
    for m in (n, n + 1):
        if m < 0 or m >= PECK_N: continue
        ts = t0 + m * PECK_PER; te = ts + PECK_W * PECK_PER
        w = max(w, float(smooth(ts - 0.18, ts, t)) * float(smooth(te + 0.2, te, t)))
    return 1.0 - w

def fig_swing(t0, dur=6.0):
    """incirin gagayla sallanması: sönümlü yay (her vuruşta ~2–3°), önceden tümlenmiş tablo"""
    dt = 1 / 240.0; n = int(dur / dt)
    th = np.zeros(n); v = 0.0; x = 0.0
    w0 = 2 * math.pi / 0.5; z = 0.22
    for i in range(n):
        t = T_BIRD + i * dt
        p = peck_amt(t, t0)
        f = max(0.0, (p - 0.8 * PECK_A) / (0.2 * PECK_A))
        acc = -w0 * w0 * x - 2 * z * w0 * v - 600.0 * f
        v += acc * dt; x += v * dt; th[i] = x
    def fn(t):
        i = (t - T_BIRD) / dt
        if i <= 0: return 0.0
        if i >= n - 1: return float(th[-1])
        j = int(i); f = i - j
        return float(th[j] * (1 - f) + th[j + 1] * f)
    return fn

def perch_of(px):
    yb, wd = bough_at(px)
    return (px, yb - wd * 0.5 + 1.0)

def fig_place(px, a_deg=22.0):
    """dik incirin yeri: gaganın vuruş tepesindeki ucu incirin sağ-alt omzuna (a_deg, r−2 px içeri) değsin; incirin sapı dala otursun
    (üst yüzden yana doğru en çok 0.3 kalınlık). Döner: (sap dibi, ölçek, temas açısı derece)"""
    perch = perch_of(px)
    bk = beak_off(-PECK_BODY * PECK_A, -PECK_HEAD * PECK_A)
    beak = (perch[0] + bk[0], perch[1] + bk[1])
    rr = FIG_R * FIG_S - 2.0
    hc = -FIG_C[1] * FIG_S                       # sap dibinden merkeze yükseklik
    a = math.radians(a_deg)
    cx_, cy_ = beak[0] - rr * math.cos(a), beak[1] - rr * math.sin(a)
    fyb, fwd = bough_at(cx_)
    base_y = clamp(cy_ + hc, fyb - fwd * 0.5 + 1.5, fyb + fwd * 0.3)
    fsc = FIG_S * (base_y - cy_) / hc
    return (cx_, base_y), fsc, a_deg

def _bird_node(im, bi, perch, t_in, t_land, start, t_peck):
    """kadraj dışından (sağdan) süzülüp sarkık dala konan kuş (sola bakar, adama doğru); konunca kanat katlanır,
    önündeki dik incire eğilip gagalar (gaga incirin omzuna değer)"""
    k = FK
    def pos(t):
        if t >= t_land:
            hop = 5 * math.sin(math.pi * clamp((t - t_land) / 0.18)) * (t < t_land + 0.18)
            return (perch[0], perch[1] - hop)
        e = fly_e((t - t_in) / (t_land - t_in))
        return (lerp(start[0], perch[0], e), lerp(start[1], perch[1], e) + BIRD_ARC[bi][1] * math.sin(math.pi * e ** 1.3))
    def flying(t): return t_in <= t < t_land + FOLD
    def perched(t): return t >= t_land + FOLD
    def wing_vis(ph):
        def v(t):
            if not flying(t): return False
            a = flap(t, t_in, t_land)
            return ph == (0 if a > 0.3 else 2 if a < -0.3 else 1)
        return v
    def wing_sy(ph):
        return (lambda t: 1.0) if ph == 1 else (lambda t: 0.35 + 0.65 * abs(flap(t, t_in, t_land)))
    def body_rot(t):
        tilt = -15.0 + 31.0 * float(smooth(t_land - 0.34, t_land - 0.04, t)) - 16.0 * float(smooth(t_land - 0.02, t_land + 0.3, t))
        return tilt - PECK_BODY * peck_amt(t, t_peck)
    def head_rot(t):
        return -PECK_HEAD * peck_amt(t, t_peck) - 7 * math.sin(2 * math.pi * (t + bi * 0.9) / 2.3) * idle_w(t, t_peck)
    kids = [Node(im['tail'], anchor=(2 * k, 7 * k), pos=(44 * k, 24 * k),
                 rot=lambda t: -22 + 14 * max(0, math.sin(2 * math.pi * (t - t_land) / 1.9)) ** 8),
            Node(im['body'], anchor=(0, 0), pos=(0, 0)),
            Node(im['wing_fold'], anchor=(0, 0), pos=(0, 0), visible=perched),
            Node(im['head'], anchor=(20 * k, 24 * k), pos=(16 * k, 14 * k), rot=head_rot)]
    for ph, nm in enumerate(('up', 'mid', 'dn')):
        kids.append(Node(im['wing_' + nm], anchor=(40 * k, 36 * k), pos=(34 * k, 18 * k), visible=wing_vis(ph), sy=wing_sy(ph)))
        kids.insert(ph, Node(im['wing_' + nm], anchor=(40 * k, 36 * k), pos=(27 * k, 16 * k), scale=0.88, rot=-9, visible=wing_vis(ph), sy=wing_sy(ph)))      # uzak kanat (gövdenin arkasında)
    return Node(None, anchor=(28 * k, 43 * k), pos=pos, rot=body_rot, scale=BS / k,
                visible=lambda t: t >= t_in, children=kids, name=f'bird{bi}')
