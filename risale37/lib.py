# Taneli Gradyan (S-033) çizim çekirdeği: düz biçim + tane yoğunluğuyla tonlama
import numpy as np, cv2, math
from PIL import Image, ImageDraw

W, H = 1080, 1920

def hx(c):
    c = c.lstrip('#'); return np.array([int(c[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255.0

P = dict(
    cream='#F5EAD6', peach='#EFB489', coral='#DE6A52', mustard='#E8A63A', emerald='#2F9468',
    petrol='#154C49', sky='#8BBBDB', indigo='#3A4D8C',
    # manaya göre genişletme
    night='#1E2A4E', deep='#141C36', wood='#8E4F34', wood2='#5E3324', rose='#E8888A', ivory='#FBF3E4',
    leaf2='#1F6E55', sand='#E9C79A', plum='#6B3B5E', gold='#F2C35B', bread='#D99A4E', hair='#3A2A24',
    skin='#E9A982', skin2='#C77A5A', robe='#3A4D8C', robe2='#25325E', lav='#9FA6CF', teal='#2F7F86')
C = {k: hx(v) for k, v in P.items()}

# ---------- sabit tane gürültüsü (dünyaya bağlı; her karede yeniden üretilmez) ----------
_RNG = np.random.default_rng(1453)
_NOISE = [_RNG.random((2048, 2048), dtype=np.float32) for _ in range(4)]

GS = [1.0]   # tane boyu (dünya pikseli); büyük ölçekli tuvallerde >1
def noise(h, w, k=0, ox=0, oy=0):
    g = GS[0]
    if g > 1.001:
        hh, ww = int(h / g) + 3, int(w / g) + 3
        sm = noise_raw(hh, ww, k, int(ox / g), int(oy / g))
        up = cv2.resize(sm, (int(ww * g), int(hh * g)), interpolation=cv2.INTER_LINEAR)
        fx, fy = int((ox / g - int(ox / g)) * g), int((oy / g - int(oy / g)) * g)
        return up[fy:fy + h, fx:fx + w]
    return noise_raw(h, w, k, ox, oy)

def noise_raw(h, w, k=0, ox=0, oy=0):
    n = _NOISE[k % 4]
    ys = (np.arange(h) + oy * 7 + k * 131) % 2048
    xs = (np.arange(w) + ox * 13 + k * 977) % 2048
    return n[np.ix_(ys, xs)]

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)

# ---------- maskeler ----------
SS = 4
def mask_from(draw_fn, h, w):
    """draw_fn(d, s) -> ImageDraw üzerinde s ölçekli çizim; 4x süper örnekleme ile kenar yumuşatma"""
    im = Image.new('L', (w * SS, h * SS), 0)
    d = ImageDraw.Draw(im)
    draw_fn(d, SS)
    im = im.resize((w, h), Image.BOX)
    return np.asarray(im, np.float32) / 255.0

def poly(pts):
    def f(d, s): d.polygon([(x * s, y * s) for x, y in pts], fill=255)
    return f

def ellipse(cx, cy, rx, ry):
    def f(d, s): d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255)
    return f

def many(*fs):
    def f(d, s):
        for g in fs: g(d, s)
    return f

def bez(p0, p1, p2, p3, n=24):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return list(map(tuple, ((1-t)**3)*p0 + 3*((1-t)**2)*t*p1 + 3*(1-t)*t*t*p2 + t**3*p3))

def path(segs):
    """segs: [(p0,p1,p2,p3) bezier | (p0,p1) çizgi] -> nokta listesi"""
    pts = []
    for s in segs:
        if len(s) == 4: pts += bez(*s)
        else: pts += [tuple(s[0]), tuple(s[1])]
    return pts

def blob(cx, cy, r, n=9, jit=0.18, seed=0, sx=1.0, sy=1.0, k=64):
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    rr = np.ones(k)
    for i in range(1, 4):
        rr += jit / i * np.sin(i * n / 3 * a + rng.random() * 6.28)
    return [(cx + r * sx * rr[j] * math.cos(a[j]), cy + r * sy * rr[j] * math.sin(a[j])) for j in range(k)]

# ---------- ton alanları ----------
L3 = np.array([0.55, -0.62, 0.56]); L3 /= np.linalg.norm(L3)

def tone_auto(A, r=None, k=1.0, amb=0.25, vert=0.15):
    """biçimin kendi siluetinden kabarık yüzey normali; ışık sağ üstten"""
    if r is None:
        ys, xs = np.nonzero(A > 0.5)
        if len(xs) == 0: return np.ones_like(A)
        r = max(3, 0.22 * min(xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
    ks = int(r * 2) | 1
    B = cv2.GaussianBlur(A, (ks, ks), r / 2.2)
    gy, gx = np.gradient(B)
    nx, ny = -gx * r * 2.2 * k, -gy * r * 2.2 * k
    nz = np.ones_like(nx)
    nn = np.sqrt(nx * nx + ny * ny + nz * nz)
    t = (nx * L3[0] + ny * L3[1] + nz * L3[2]) / nn
    t = (t - 0.2) / 0.8
    ys = np.nonzero(A.max(1) > 0.5)[0]
    if len(ys) and vert:
        yy = np.arange(A.shape[0], dtype=np.float32)[:, None]
        t = t - vert * np.clip((yy - ys.min()) / max(1, ys.max() - ys.min()), 0, 1)
    return np.clip(t * (1 - amb) + amb, 0, 1)

def tone_lin(h, w, p0, p1):
    """p0'da 1 (aydınlık), p1'de 0"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = dx * dx + dy * dy
    return np.clip(1 - ((xx - p0[0]) * dx + (yy - p0[1]) * dy) / L, 0, 1)

def tone_rad(h, w, c, r0, r1):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - c[0]) ** 2 + (yy - c[1]) ** 2)
    return np.clip(1 - (d - r0) / (r1 - r0), 0, 1)

# ---------- taneli boyama ----------
def grain_paint(A, base, t=None, sh=None, sh2=None, hi=None, sh_rng=(0.25, 0.85), sh2_rng=(0.62, 1.0),
                hi_rng=(0.82, 1.0), hi_amt=0.55, seed=0, ox=0, oy=0, soft=0.45, gamma=1.0):
    """A: alfa maskesi; t: ton (1 ışık). sh: gölge tanesi rengi, sh2: derin gölge tanesi, hi: ışık tanesi"""
    h, w = A.shape
    if t is None: t = tone_auto(A)
    s = 1 - t
    out = np.empty((h, w, 3), np.float32); out[:] = C[base] if isinstance(base, str) else base
    if sh is not None:
        d = smooth(sh_rng[0], sh_rng[1], s) ** gamma
        m = noise(h, w, seed, ox, oy) < d
        out[m] = C[sh] if isinstance(sh, str) else sh
    if sh2 is not None:
        d = smooth(sh2_rng[0], sh2_rng[1], s)
        m = noise(h, w, seed + 1, ox, oy) < d
        out[m] = C[sh2] if isinstance(sh2, str) else sh2
    if hi is not None:
        d = smooth(hi_rng[0], hi_rng[1], t) * hi_amt
        m = noise(h, w, seed + 2, ox, oy) < d
        out[m] = C[hi] if isinstance(hi, str) else hi
    if soft:
        out = cv2.GaussianBlur(out, (0, 0), soft)
    return np.dstack([out, A])

def over(dst, src, x=0, y=0):
    """dst, src: float RGBA (düz alfa); src'yi dst üstüne (x,y) konumunda koy"""
    h, w = src.shape[:2]
    H0, W0 = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W0, x + w), min(H0, y + h)
    if x1 <= x0 or y1 <= y0: return dst
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    d = dst[y0:y1, x0:x1]
    sa = s[..., 3:4]; da = d[..., 3:4]
    oa = sa + da * (1 - sa)
    oc = (s[..., :3] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    d[..., :3] = oc; d[..., 3:4] = oa
    return dst

class Sheet:
    """Bir katmanın çizildiği tuval (float RGBA). Biçimler sırayla boyanır."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.float32)
    def shape(self, fn, base, bbox=None, tone='auto', clip=None, **kw):
        if bbox is None: bbox = (0, 0, self.w, self.h)
        x0, y0, x1, y1 = [int(round(v)) for v in bbox]
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(self.w, x1), min(self.h, y1)
        bw, bh = x1 - x0, y1 - y0
        def shifted(d, s):
            class D:
                def polygon(_, pts, fill=255): d.polygon([(px - x0 * s, py - y0 * s) for px, py in pts], fill=fill)
                def ellipse(_, b, fill=255): d.ellipse([b[0] - x0 * s, b[1] - y0 * s, b[2] - x0 * s, b[3] - y0 * s], fill=fill)
                def line(_, pts, fill=255, width=1): d.line([(px - x0 * s, py - y0 * s) for px, py in pts], fill=fill, width=width)
            fn(D(), s)
        A = mask_from(shifted, bh, bw)
        if clip is not None: A = A * clip[y0:y1, x0:x1]
        if callable(tone): t = tone(A, x0, y0)
        elif tone == 'auto': t = tone_auto(A, **kw.pop('tk', {}))
        elif tone is None: t = np.ones_like(A)
        else: t = tone
        lay = grain_paint(A, base, t=t, ox=x0, oy=y0, **kw)
        over(self.a, lay, x0, y0)
        return A
    def img(self):
        a = np.clip(self.a, 0, 1)
        return Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGBA')

def rgba_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')

def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):  # yumuşak hızlanma-yavaşlama
    x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10)
def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x):
    x = clamp(x); return x ** 3
def back_out(x, s=1.4):
    x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def pop(t, t0, d=0.16):
    """küçük öğe: sıfırdan ölçeklenip hafif taşıp oturur"""
    if t <= t0: return 0.0
    x = (t - t0) / d
    if x >= 1:
        y = (t - t0 - d) / 0.22
        return 1.0 + 0.06 * math.sin(clamp(y) * math.pi) * (1 - clamp(y))
    return back_out(x, 1.9)
def cam_curve(t, t0, d, a=0.36):
    """hızlanma a oranında, sonra uzun yavaşlama; sürekli türevli"""
    x = clamp((t - t0) / d)
    # parçalı: [0,a] t^2 benzeri, [a,1] 1-(1-x)^2 benzeri ölçekli; hız sürekliliği
    # v_max = 2/(1)  -> alanı 1 yapacak şekilde: a*v/2 + (1-a)*v/2 = 1 -> v=2
    v = 2.0
    if x < a:
        return 0.5 * v * x * x / a
    y = x - a
    return 0.5 * v * a + v * y - 0.5 * v * y * y / (1 - a)

# ---------- varlık önbelleği: katmanlar bir kez boyanır, PNG olarak saklanır ----------
import os, json as _json
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
os.makedirs(ASSET_DIR, exist_ok=True)
def cached(name, fn, meta=False):
    """fn() -> PIL RGBA (ya da (PIL, dict)). Aynı ad ikinci kez çağrılırsa diskten yüklenir."""
    p = os.path.join(ASSET_DIR, name + '.png'); pj = os.path.join(ASSET_DIR, name + '.json')
    if os.path.exists(p) and (not meta or os.path.exists(pj)):
        im = Image.open(p); im.load()
        return (im, _json.load(open(pj))) if meta else im
    r = fn()
    if meta:
        im, m = r; im.save(p); _json.dump(m, open(pj, 'w')); return im, m
    r.save(p); return r
