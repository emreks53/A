# Kompozitör: boyalı katmanları kamera ve animasyonla kareye basar.
import numpy as np, cv2, math
from numba import njit

FW, FH = 1080, 1920
FPS = 30

def ease(x):  # yumuşak giriş-çıkış
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def ease_io(x, a=2.2):
    x = min(1.0, max(0.0, x))
    return x ** a / (x ** a + (1 - x) ** a)

def ease_out(x, p=3):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** p

def ease_in(x, p=2):
    x = min(1.0, max(0.0, x)); return x ** p

_YT = None
def yolculuk(x, hiz=0.37):
    """Kamera yolculuğu: ~%37 hızlanma, kalan yavaşlayarak oturma."""
    global _YT
    if _YT is None:
        u = np.linspace(0, 1, 2001)
        v = np.where(u < hiz, np.sin(0.5 * np.pi * u / hiz) ** 2, 0.5 * (1 + np.cos(np.pi * (u - hiz) / (1 - hiz))) ** 1.15)
        c = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]); _YT = (u, c / c[-1])
    x = min(1.0, max(0.0, x)); return float(np.interp(x, *_YT))

def overshoot(x, s=1.4):
    """Küçük öğe girişleri: hafif taşıp oturma."""
    x = min(1.0, max(0.0, x)); x -= 1
    return x * x * ((s + 1) * x + s) + 1

def rampa(t, t0, tau=.9):
    """t0'dan sonra yumuşakça başlayan doğrusal ilerleme (hız kırılması yok)."""
    s = max(0.0, t - t0); return s * s / (2 * tau) if s < tau else s - tau / 2

def lerp(a, b, t): return a + (b - a) * t

class Katman:
    def __init__(self, ad, rgba, ox, oy, olcek, par=1.0, anim=None, gorunur=None, ekran=False, warp=None, kirp=True, ton=None):
        self.ad = ad; self.warp = warp   # warp(t) -> fn(X,Y dünya ızgarası) -> (dx,dy) dünya birimi
        self.ton = ton                   # ton(t) -> (r,g,b) çarpanı (loşluk/iklim geçişi)
        if kirp:                         # saydam kenarları at (bellek ve hız)
            A_ = rgba[..., 3]; yy = np.flatnonzero(A_.max(1) > 2); xx = np.flatnonzero(A_.max(0) > 2)
            if len(yy) and len(xx):
                a0, a1, b0, b1 = max(0, yy[0] - 2), yy[-1] + 3, max(0, xx[0] - 2), xx[-1] + 3; rgba = rgba[a0:a1, b0:b1]; ox = ox + b0 / olcek; oy = oy + a0 / olcek
        a = rgba[..., 3:4].astype(np.float32) / 255.0
        pm = np.dstack([(rgba[..., :3].astype(np.float32) * a), a[..., 0] * 255]).clip(0, 255).astype(np.uint8)
        self.seviyeler = [(pm, olcek)]
        while min(self.seviyeler[-1][0].shape[:2]) > 64 and len(self.seviyeler) < 5:
            im, o = self.seviyeler[-1]
            self.seviyeler.append((cv2.pyrDown(im), o / 2))
        self.ox, self.oy, self.par = ox, oy, par
        self.anim = anim          # t -> dict(dx,dy,rot,px,py,sx,sy,alpha)
        self.gorunur = gorunur    # (t0,t1) ya da None
        self.ekran = ekran        # True: kamera dışı (ekran koordinatı)

class Kamera:
    def __init__(self, fn, ref=(540, 960)):
        self.fn = fn; self.ref = ref
    def __call__(self, t): return self.fn(t)   # -> (cx, cy, z)

def afin(k, t, cam, ref):
    an = k.anim(t) if k.anim else {}
    if an is None: return None, 0
    alpha = an.get('alpha', 1.0)
    if alpha <= 0.002: return None, 0
    dx, dy = an.get('dx', 0.0), an.get('dy', 0.0)
    rot = math.radians(an.get('rot', 0.0)); sx, sy = an.get('sx', 1.0), an.get('sy', 1.0)
    px, py = an.get('px', 0.0), an.get('py', 0.0)
    if k.ekran:
        cx, cy, z = FW / 2, FH / 2, 1.0; ecx, ecy = cx, cy
    else:
        cx, cy, z = cam
        ecx = ref[0] + (cx - ref[0]) * k.par; ecy = ref[1] + (cy - ref[1]) * k.par
    # dünya -> ekran: S = z*(R*Sc*(w - p) + p + d - ec) + (FW/2, FH/2)
    c, s = math.cos(rot), math.sin(rot)
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]]) * z
    bvec = z * (np.array([px, py]) - (np.array([[c * sx, -s * sy], [s * sx, c * sy]]) @ np.array([px, py])) + np.array([dx, dy]) - np.array([ecx, ecy])) + np.array([FW / 2, FH / 2])
    return (A, bvec, alpha), max(abs(A[0, 0]) + abs(A[0, 1]), abs(A[1, 0]) + abs(A[1, 1]))

GS = 24   # bükülme ızgarası adımı (ekran px)
@njit(cache=True, fastmath=True, nogil=True)
def _harman(F, S, m, al, x0, y0, x1, y1, G, useG, r, g, b):
    H, W = S.shape[0], S.shape[1]; k = al / 255.0
    for y in range(y0, y1):
        sy = y + .5
        for x in range(x0, x1):
            sx = x + .5; u = m[0, 0] * sx + m[0, 1] * sy + m[0, 2] - .5; v = m[1, 0] * sx + m[1, 1] * sy + m[1, 2] - .5
            if useG:
                gx = (x - x0) / GS; gy = (y - y0) / GS; i = int(gx); j = int(gy); fx = gx - i; fy = gy - j
                u -= (G[j, i, 0] * (1 - fx) + G[j, i + 1, 0] * fx) * (1 - fy) + (G[j + 1, i, 0] * (1 - fx) + G[j + 1, i + 1, 0] * fx) * fy
                v -= (G[j, i, 1] * (1 - fx) + G[j, i + 1, 1] * fx) * (1 - fy) + (G[j + 1, i, 1] * (1 - fx) + G[j + 1, i + 1, 1] * fx) * fy
            iu = int(math.floor(u)); iv = int(math.floor(v))
            if iu < -1 or iv < -1 or iu >= W or iv >= H: continue
            fu = u - iu; fv = v - iv; c0 = 0.0; c1 = 0.0; c2 = 0.0; a = 0.0
            for q in range(2):
                yy = iv + q
                if yy < 0 or yy >= H: continue
                wy = fv if q else 1 - fv
                for p in range(2):
                    xx = iu + p
                    if xx < 0 or xx >= W: continue
                    A = S[yy, xx, 3]
                    if A == 0: continue
                    w = wy * (fu if p else 1 - fu); a += w * A; c0 += w * S[yy, xx, 0]; c1 += w * S[yy, xx, 1]; c2 += w * S[yy, xx, 2]
            if a <= 0: continue
            q_ = 1 - a * k; F[y, x, 0] = F[y, x, 0] * q_ + c0 * k * r; F[y, x, 1] = F[y, x, 1] * q_ + c1 * k * g; F[y, x, 2] = F[y, x, 2] * q_ + c2 * k * b

_G0 = np.zeros((2, 2, 2), np.float64)
def bas(frame, k, t, cam, ref):
    """frame: float32 (FH,FW,3) 0..1 birikim."""
    if k.gorunur and not (k.gorunur[0] <= t < k.gorunur[1]): return
    r, olc = afin(k, t, cam, ref)
    if r is None: return
    A, bvec, alpha = r; best = k.seviyeler[-1]
    for im, o in k.seviyeler:          # en ince seviyeden başla; aşırı küçültme olmayan ilk seviye
        if olc / o >= 0.62: best = (im, o); break
    im, o = best; M = np.zeros((2, 3)); M[:, :2] = A / o; M[:, 2] = A @ np.array([k.ox, k.oy]) + bvec
    h, w = im.shape[:2]; cr = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64) @ M.T; pay = 2
    w_ = getattr(k, 'warp', None); wf = w_(t) if w_ else None
    if wf is not None: pay = 2 + int(14 * olc)
    x0, y0 = max(0, int(math.floor(cr[:, 0].min())) - pay), max(0, int(math.floor(cr[:, 1].min())) - pay)
    x1, y1 = min(frame.shape[1], int(math.ceil(cr[:, 0].max())) + pay), min(frame.shape[0], int(math.ceil(cr[:, 1].max())) + pay)
    if x1 <= x0 or y1 <= y0: return
    try: Mi = np.linalg.inv(np.vstack([M, [0, 0, 1]]))[:2]
    except np.linalg.LinAlgError: return
    G = _G0
    if wf is not None:
        gx = np.arange(0, (x1 - x0) // GS + 3) * GS + x0; gy = np.arange(0, (y1 - y0) // GS + 3) * GS + y0; X, Y = np.meshgrid(gx + .5, gy + .5)
        U = (Mi[0, 0] * X + Mi[0, 1] * Y + Mi[0, 2]) / o + k.ox; V = (Mi[1, 0] * X + Mi[1, 1] * Y + Mi[1, 2]) / o + k.oy; dx, dy = wf(U, V)
        G = np.stack([np.broadcast_to(dx, U.shape), np.broadcast_to(dy, U.shape)], -1).astype(np.float64) * o
    t_ = getattr(k, 'ton', None); c = t_(t) if t_ else (1.0, 1.0, 1.0)
    _harman(frame, im, Mi, float(alpha), x0, y0, x1, y1, G, wf is not None, float(c[0]), float(c[1]), float(c[2]))

_MZ = None
def mana_var(t):
    """Mana ekrandayken 1 (0,35 sn yumuşak giriş/çıkış)."""
    global _MZ
    if _MZ is None:
        import json, os
        z = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'manalar_zaman.json'))); z = z if isinstance(z, list) else z.get('manalar', z.get('zaman', [])); _MZ = [(q['a0'], q['b1']) for q in z]
    r = 0.0
    for a, b in _MZ: r = max(r, ease((t - a + .40) / .35) * (1 - ease((t - b) / .35)))
    return r
def _bant_kis(kk, t, cam, ref, mv):
    """Mana ekrandayken yazı bölgesinden geçen parlak parçacığı silikleştirir."""
    d = kk.d; cx, cy, z = cam; y = (d['dy'] - ref[1] - (cy - ref[1]) * kk.par) * z + FH / 2; x = (d['dx'] - ref[0] - (cx - ref[0]) * kk.par) * z + FW / 2
    w = min(1, max(0, min((y - 1060) / 70, (1300 - y) / 70))) * min(1, max(0, min((x - 90) / 90, (990 - x) / 90)))
    if w > 0 and mv > 0: d['alpha'] = d.get('alpha', 1.0) * (1 - (1 - kk.bant) * w * mv)

class Plan:
    """Bir plan (kesmeden kesmeye)."""
    def __init__(self, ad, t0, t1, katmanlar, kamera, ref=(540, 960), parcacik=None, son_islem=None, arka=(0, 0, 0)):
        self.ad, self.t0, self.t1 = ad, t0, t1
        self.katmanlar = katmanlar; self.kamera = kamera; self.ref = ref
        self.parcacik = parcacik or []   # fn(t, cam) -> list of (Katman, t)
        self.son_islem = son_islem; self.arka = arka

    def ciz(self, t):
        frame = np.zeros((FH, FW, 3), np.float32); frame[:] = self.arka
        cam = self.kamera(t); mv = mana_var(t)
        for k in self.katmanlar:
            if isinstance(k, tuple):   # ('parcacik', fn) | ('cizim', fn(frame,t,cam))
                if k[0] == 'cizim': k[1](frame, t, cam); continue
                for (kk, tt) in k[1](t):
                    if getattr(kk, 'bant', None) is not None: _bant_kis(kk, t, cam, self.ref, mv)
                    bas(frame, kk, tt, cam, self.ref)
            else:
                bas(frame, k, t, cam, self.ref)
        if self.son_islem: frame = self.son_islem(frame, t, cam)
        return frame

@njit(cache=True, fastmath=True, nogil=True)
def _iklim(F, r, g, b, sat, kos):
    H, W = F.shape[0], F.shape[1]
    for y in range(H):
        ky = 1 - kos * max(0.0, (y / H - .62)) ** 1.5 * 1.6
        for x in range(W):
            l = F[y, x, 0] * .30 + F[y, x, 1] * .55 + F[y, x, 2] * .15
            F[y, x, 0] = (l + (F[y, x, 0] - l) * sat) * r * ky; F[y, x, 1] = (l + (F[y, x, 1] - l) * sat) * g * ky; F[y, x, 2] = (l + (F[y, x, 2] - l) * sat) * b * ky
def iklim(fn):
    """son_islem: fn(t) -> (r,g,b,doygunluk,alt_koyuluk)."""
    def f(F, t, cam): _iklim(F, *map(float, fn(t))); return F
    return f
