# Damga tabanlı guaj motoru: önceden çizilmiş fırça/yaprak/çiçek/ot damgalarını numba ile binlerce kez basar.
# Dünya koordinatı kullanır (Tv(x0,y0,x1,y1,olcek)). Her dab'ın iki rengi vardır: c0 (kılın koyu tarafı) ve c1 (açık tarafı).
import numpy as np, cv2, math, os
from numba import njit

ISIK = np.array([0.56, -0.62, 0.55]); ISIK = ISIK / np.linalg.norm(ISIK)

def hx(h):
    if isinstance(h, str): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    return np.asarray(h, np.float32)

def kar(a, b, t): return hx(a) * (1 - t) + hx(b) * t

def ss(x, a, b):
    x = np.clip((np.asarray(x, np.float64) - a) / (b - a + 1e-12), 0, 1); return x * x * (3 - 2 * x)

def ramp(v, renkler):
    """v 0..1 (dizi) -> (n,3). renkler: ['#..',...] eşit aralıklı ya da [(0,'#'),(0.3,'#')...]"""
    if isinstance(renkler[0], tuple): p = np.array([a for a, _ in renkler]); R = np.array([hx(b) for _, b in renkler])
    else: R = np.array([hx(b) for b in renkler]); p = np.linspace(0, 1, len(R))
    v = np.clip(v, 0, 1); return np.stack([np.interp(v, p, R[:, i]) for i in range(3)], -1).astype(np.float32)

# ---------------------------------------------------------------- gürültü
@njit(cache=True, fastmath=True)
def _vn(X, Y, seed, out):
    for i in range(X.size):
        x = X[i]; y = Y[i]; ix = math.floor(x); iy = math.floor(y); fx = x - ix; fy = y - iy
        fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10); fy = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
        s = 0.0
        for b in range(2):
            for a in range(2):
                h = (int(ix + a) * 374761393 + int(iy + b) * 668265263 + seed * 2147483647) & 0xFFFFFFFF
                h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF; h = h ^ (h >> 16)
                s += (h / 4294967295.0) * (fx if a else 1 - fx) * (fy if b else 1 - fy)
        out[i] = s * 2 - 1

def gur(x, y, olcek=60.0, seed=0, oktav=3, uz=1.0):
    """fbm değer gürültüsü -1..1. uz: x yönünde uzatma."""
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64); x, y = np.broadcast_arrays(x, y)
    X = (x / (olcek * uz)).ravel().copy(); Y = (y / olcek).ravel().copy(); T = np.zeros(X.size); a = 1.0; n = 0.0; b = np.zeros(X.size)
    for o in range(oktav):
        _vn(X * 2 ** o + 17.3 * o, Y * 2 ** o - 9.1 * o, seed + 31 * o, b); T += a * b; n += a; a *= 0.5
    return (T / n * 1.5).clip(-1, 1).reshape(x.shape)

# ---------------------------------------------------------------- damga atlası
D = 256
def _n1(rng, n, k):
    p = rng.uniform(-1, 1, k + 3); x = np.linspace(0, k, n); i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    return p[i] * (1 - f) + p[i + 1] * f
def _n2(rng, h, w, kh, kw):
    p = rng.uniform(-1, 1, (kh + 3, kw + 3)).astype(np.float32); return cv2.resize(p, (w, h), interpolation=cv2.INTER_CUBIC)
_V, _U = np.mgrid[0:D, 0:D].astype(np.float64); _U = (_U + .5) / D; _V = (_V + .5) / D

def _yassi(rng, kuru=False):
    e = np.abs(2 * _V - 1)
    x0 = 0.05 + 0.02 * _n1(rng, D, 9)[:, None] + 0.10 * e ** 5
    x1 = 0.93 + 0.05 * _n1(rng, D, 26)[:, None] - 0.10 * e ** 4 - 0.04 * np.abs(_n1(rng, D, 60))[:, None]
    y0 = 0.07 + 0.035 * _n1(rng, D, 5)[None, :]; y1 = 0.93 + 0.035 * _n1(rng, D, 5)[None, :]
    a = ss(_U, x0 - .012, x0 + .012) * (1 - ss(_U, x1 - .014, x1 + .014)) * ss(_V, y0 - .03, y0 + .03) * (1 - ss(_V, y1 - .03, y1 + .03))
    s = 0.6 * _n1(rng, D, 13)[:, None] + 0.5 * _n1(rng, D, 44)[:, None] + 0.25 * _n2(rng, D, D, 9, 4)
    if kuru:
        yuk = _n2(rng, D, D, 34, 3) * 0.8 + 0.5 * _n1(rng, D, 52)[:, None]
        a = a * ss(yuk - 1.15 * _U + 0.62, -0.10, 0.16)
    return a, s

def _leke(rng):
    th = np.arctan2(_V - .5, _U - .5); r = np.hypot(_V - .5, _U - .5)
    q = sum(rng.uniform(-1, 1) / k * np.cos(k * th + rng.uniform(0, 6.28)) for k in range(2, 9))
    R = 0.425 * (1 + 0.075 * q); a = 1 - ss(r, R - .012, R + .012)
    s = 0.7 * _n2(rng, D, D, 16, 3) + 0.4 * _n2(rng, D, D, 40, 5); return a, s

def _yaprak_poli(cx, cy, l, w, th, bukum=0.0, n=14):
    u = np.linspace(0, 1, n); g = np.sin(np.pi * u ** 0.85) * w / 2
    ust = np.stack([u * l, -g + bukum * l * u * u], 1); alt = np.stack([u * l, g + bukum * l * u * u], 1)[::-1]
    P = np.concatenate([ust, alt]); c, s = math.cos(th), math.sin(th)
    return np.stack([cx + P[:, 0] * c - P[:, 1] * s, cy + P[:, 0] * s + P[:, 1] * c], 1)

def _poli_bas(A, S, P, sh, seritli=None):
    m = np.zeros((D, D), np.uint8); cv2.fillPoly(m, [np.round(P * D * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    m = m.astype(np.float64) / 255; S[:] = S * (1 - m) + sh * m; A[:] = A + m - A * m

def _yaprak(rng):
    A = np.zeros((D, D)); S = np.zeros((D, D)); k = rng.integers(8, 13)
    for i in range(k):
        f = i / k * 6.283 + rng.uniform(-.5, .5); r = rng.uniform(0.02, 0.24); l = rng.uniform(.20, .30)
        cx, cy = .5 + r * math.cos(f), .5 + r * math.sin(f); th = f + rng.uniform(-.7, .7)
        P = _yaprak_poli(cx, cy, l, l * rng.uniform(.38, .52), th, rng.uniform(-.15, .15)); sh = rng.uniform(-.8, .7)
        _poli_bas(A, S, P, sh)
        P2 = _yaprak_poli(cx, cy, l * .96, l * .12, th, 0); _poli_bas(A, S, P2, min(1, sh + .3))
    return A, S

def _ince(rng):     # küçük seyrek yapraklar (kenar ve ışık için)
    A = np.zeros((D, D)); S = np.zeros((D, D))
    for i in range(rng.integers(4, 7)):
        cx, cy = rng.uniform(.2, .7, 2); l = rng.uniform(.18, .28)
        _poli_bas(A, S, _yaprak_poli(cx, cy, l, l * .46, rng.uniform(0, 6.28), rng.uniform(-.2, .2)), rng.uniform(-.6, .9))
    return A, S

def _yapraktek(rng):
    A = np.zeros((D, D)); S = np.zeros((D, D)); b = rng.uniform(-.12, .12)
    P = _yaprak_poli(.06, .5 - b * .3, .88, .42 + rng.uniform(-.06, .06), 0, b); _poli_bas(A, S, P, -.25)
    n = len(P) // 2; ust = np.concatenate([P[:n], np.stack([np.linspace(P[n - 1, 0], .06, 8), .5 - b * .3 + b * .88 * ((np.linspace(P[n - 1, 0], .06, 8) - .06) / .88) ** 2], 1)])
    _poli_bas(A, S, ust, .55); return A, S

def _petal(rng):    # tek çiçek yaprağı: ucu hafif çentikli yürek
    A = np.zeros((D, D)); S = np.zeros((D, D)); t = np.linspace(0, 1, 24); w = .30 * np.sin(np.pi * t ** .72) ** .8
    P = np.concatenate([np.stack([.08 + .82 * t, .5 - w], 1), np.stack([.08 + .82 * t, .5 + w], 1)[::-1]])
    P[np.abs(P[:, 0] - .9) < .02, 0] -= .05; _poli_bas(A, S, P, .2)
    S += .5 * (_V - .5) * -2 + .25 * _n1(rng, D, 18)[:, None]; return A, S

def _cicek(rng):    # 5 taç yapraklı tek çiçek, önden
    A = np.zeros((D, D)); S = np.zeros((D, D)); f0 = rng.uniform(0, 6.28); ez = rng.uniform(.72, 1)
    for i in range(5):
        f = f0 + i * 1.2566 + rng.uniform(-.1, .1); l = .40 * rng.uniform(.9, 1.05)
        th = np.linspace(0, 6.2832, 30); g = .205 * rng.uniform(.92, 1.06); q = np.stack([.57 * l + .43 * l * np.cos(th), g * np.sin(th) * (1 - .16 * np.cos(th))], 1); q[np.abs(th) < .12, 0] -= .03; q[np.abs(th - 6.2832) < .12, 0] -= .03
        P = q; c, s = math.cos(f), math.sin(f)
        P = np.stack([.5 + P[:, 0] * c - P[:, 1] * s, .5 + (P[:, 0] * s + P[:, 1] * c) * ez], 1)
        _poli_bas(A, S, P, .15 + .5 * math.cos(f + .8) + rng.uniform(-.1, .1))
    r = np.hypot(_U - .5, (_V - .5) / ez); S = np.where(r < .10, -1.0, S) ; return A, S

def _cicekkume(rng):    # sık çiçek kütlesi (uzaktan)
    A = np.zeros((D, D)); S = np.zeros((D, D))
    for i in range(rng.integers(15, 22)):
        f = rng.uniform(0, 6.28); r = .34 * math.sqrt(rng.uniform(0, 1)); cx, cy = .5 + r * math.cos(f), .5 + r * math.sin(f)
        q = rng.uniform(.075, .125); th = np.linspace(0, 6.28, 26); R = q * (1 + .16 * np.cos(5 * th + rng.uniform(0, 6)))
        _poli_bas(A, S, np.stack([cx + R * np.cos(th), cy + R * np.sin(th)], 1), rng.uniform(-.75, .8))
    return A, S

def _ot(rng, k0=8, k1=13, ac=30, ince=.030):
    A = np.zeros((D, D)); S = np.zeros((D, D))
    for i in range(rng.integers(k0, k1)):
        f = math.radians(-90 + rng.normal(0, ac * .62)); l = rng.uniform(.48, .96); bx = .5 + rng.uniform(-.10, .10); w = ince * rng.uniform(.7, 1.35)
        t = np.linspace(0, 1, 14); kiv = (f + 1.5708) * .75 + rng.uniform(-.18, .18)
        ang = f + kiv * t * .9; px = bx + np.concatenate([[0], np.cumsum(np.cos(ang[1:]) * l / 13)]); py = .985 + np.concatenate([[0], np.cumsum(np.sin(ang[1:]) * l / 13)])
        ww = w * (1 - t ** 1.6) * (.6 + .4 * np.sin(np.pi * np.minimum(1, t * 2 + .1)))
        nx, ny = -np.sin(ang), np.cos(ang); P = np.concatenate([np.stack([px - nx * ww, py - ny * ww], 1), np.stack([px + nx * ww, py + ny * ww], 1)[::-1]])
        _poli_bas(A, S, P, rng.uniform(-.8, .9))
    S = S + .5 * (.55 - _V); return A, S

def _agacik(rng):   # uzak ağaç topağı (ışık damgada: sağ üst açık)
    A = np.zeros((D, D)); S = np.full((D, D), -.8)
    kk = [(rng.uniform(.26, .74), rng.uniform(.30, .72), rng.uniform(.13, .22)) for _ in range(11)] + [(.5, .5, .27)]
    for cx, cy, r in sorted(kk, key=lambda q: -q[1] - q[2] * 0):
        th = np.linspace(0, 6.28, 30); R = r * (1 + .07 * np.cos(6 * th + rng.uniform(0, 6)) + .05 * np.cos(11 * th))
        m = np.zeros((D, D), np.uint8); P = np.stack([cx + R * np.cos(th), cy + R * np.sin(th)], 1); cv2.fillPoly(m, [np.round(P * D * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m / 255.
        nx, ny = (_U - cx) / r, (_V - cy) / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); sh = (nx * ISIK[0] + ny * ISIK[1] + nz * ISIK[2]) * 1.15 - .25 + .25 * _n2(rng, D, D, 14, 14)
        S = S * (1 - m) + sh * m; A = A + m - A * m
    return A, np.clip(S, -1, 1)

def _cam(rng):      # iğne yapraklı uzak ağaç
    A = np.zeros((D, D)); S = np.full((D, D), -.5); n = 7
    for i in range(n):
        t = i / (n - 1); y0 = .04 + .80 * t; w = .06 + .30 * t ** .9; h = .20
        k = 9; xs = np.linspace(-1, 1, k); alt = y0 + h * (.75 + .25 * np.abs(np.cos(xs * 9 + rng.uniform(0, 6))))
        P = np.concatenate([[[.5, y0 - .03]], np.stack([.5 + xs * w, alt - .10 * (1 - np.abs(xs))], 1)[::-1]])
        m = np.zeros((D, D), np.uint8); cv2.fillPoly(m, [np.round(P * D * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m / 255.
        sh = np.clip((_U - .5) / (w + .02) * 1.0 - (_V - y0 - h * .5) * 2.2 + .2 * _n2(rng, D, D, 18, 18), -1, 1); S = S * (1 - m) + sh * m; A = A + m - A * m
    return A, S

def _tas(rng):
    k = rng.integers(7, 10); th = np.sort(rng.uniform(0, 6.28, k) * .4 + np.linspace(0, 6.28, k, endpoint=False)); R = .44 * rng.uniform(.82, 1, k)
    P = np.stack([.5 + R * np.cos(th), .5 + R * np.sin(th) * .98], 1); m = np.zeros((D, D), np.uint8); cv2.fillPoly(m, [np.round(P * D * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    A = cv2.GaussianBlur(m / 255., (0, 0), 2.5); A = ss(A, .35, .65); S = np.clip((_U - .5) * 1.2 - (_V - .46) * 2.4 + .35 * _n2(rng, D, D, 7, 7), -1, 1); return A, S

TIP = dict(yassi=(_yassi, 14), kuru=(lambda r: _yassi(r, True), 14), leke=(_leke, 12), yaprak=(_yaprak, 16), ince=(_ince, 12), yapraktek=(_yapraktek, 8),
           petal=(_petal, 6), cicek=(_cicek, 10), cicekkume=(_cicekkume, 14), ot=(_ot, 16), otseyrek=(lambda r: _ot(r, 3, 6, 34, .034), 12), agacik=(_agacik, 14), cam=(_cam, 8), tas=(_tas, 12))
_AT = {}
def atlas(tip):
    if tip in _AT: return _AT[tip]
    fn, n = TIP[tip]; T = []
    for i in range(n):
        a, s = fn(np.random.default_rng(1000 + 37 * i + sum(map(ord, tip)))); T.append(np.dstack([a, np.clip(s, -1, 1)]).astype(np.float32))
    sev = []
    for S in (128, 64, 32, 16): sev.append(np.stack([cv2.resize(x, (S, S), interpolation=cv2.INTER_AREA) for x in T]).astype(np.float32))
    _AT[tip] = sev; return sev

@njit(cache=True, fastmath=True, nogil=True)
def _bas(C, A, M, useM, atop, a0, a1, a2, a3, X, Y, L, W, TH, ID, C0, C1, AL, PU, PV, IC):
    H, Wd = A.shape
    for k in range(X.size):
        l = L[k]; w = W[k]
        if l < 0.35 or w < 0.2: continue
        m = min(max(l, w), min(l, w) * 3.0)
        at = a0 if m > 80 else (a1 if m > 38 else (a2 if m > 17 else a3)); S = at.shape[1]
        i = ID[k] % at.shape[0]; c = math.cos(TH[k]); s = math.sin(TH[k]); pu = PU[k]; pv = PV[k]
        x0 = 1e9; x1 = -1e9; y0 = 1e9; y1 = -1e9
        for q in range(4):
            uu = ((q & 1) - pu) * l; vv = ((q >> 1) - pv) * w; xx = X[k] + uu * c - vv * s; yy = Y[k] + uu * s + vv * c
            x0 = min(x0, xx); x1 = max(x1, xx); y0 = min(y0, yy); y1 = max(y1, yy)
        ix0 = max(0, int(x0)); ix1 = min(Wd, int(x1) + 2); iy0 = max(0, int(y0)); iy1 = min(H, int(y1) + 2)
        for py in range(iy0, iy1):
            for px in range(ix0, ix1):
                dx = px + .5 - X[k]; dy = py + .5 - Y[k]
                u = (dx * c + dy * s) / l + pu; v = (-dx * s + dy * c) / w + pv
                if u <= 0 or v <= 0 or u >= 1 or v >= 1: continue
                fx = u * S - .5; fy = v * S - .5; jx = int(math.floor(fx)); jy = int(math.floor(fy)); fx -= jx; fy -= jy
                j0 = max(jx, 0); j1 = min(jx + 1, S - 1); k0 = max(jy, 0); k1 = min(jy + 1, S - 1); j0 = min(j0, S - 1); k0 = min(k0, S - 1)
                g00 = (1 - fx) * (1 - fy); g10 = fx * (1 - fy); g01 = (1 - fx) * fy; g11 = fx * fy
                a = at[i, k0, j0, 0] * g00 + at[i, k0, j1, 0] * g10 + at[i, k1, j0, 0] * g01 + at[i, k1, j1, 0] * g11
                a *= AL[k]
                if useM: a *= M[py, px]
                if a < .004: continue
                sh = (at[i, k0, j0, 1] * g00 + at[i, k0, j1, 1] * g10 + at[i, k1, j0, 1] * g01 + at[i, k1, j1, 1] * g11) * .5 + .5
                if atop: a2_ = a * A[py, px]
                else: a2_ = a; A[py, px] = A[py, px] * (1 - a) + a
                for z in range(3):
                    col = C0[k, z] * (1 - sh) + C1[k, z] * sh
                    C[py, px, z] = C[py, px, z] * (1 - a) + col * a2_

class Tv:
    """Dünya koordinatlı saydam guaj tuvali (premultiplied float32)."""
    def __init__(s, x0, y0, x1, y1, olcek=1.0, seed=0):
        s.x0, s.y0, s.x1, s.y1, s.o = x0, y0, x1, y1, olcek; s.H = int(round((y1 - y0) * olcek)); s.W = int(round((x1 - x0) * olcek))
        s.C = np.zeros((s.H, s.W, 3), np.float32); s.A = np.zeros((s.H, s.W), np.float32); s.rng = np.random.default_rng(seed); s._yok = np.zeros((1, 1), np.float32)
    def pencere(s, x0, y0, x1, y1):
        """Aynı belleği paylaşan küçük pencere (yerel maske için hızlı)."""
        a = max(0, int((x0 - s.x0) * s.o) - 2); b = max(0, int((y0 - s.y0) * s.o) - 2); c = min(s.W, int((x1 - s.x0) * s.o) + 3); d = min(s.H, int((y1 - s.y0) * s.o) + 3)
        if c <= a or d <= b: return None
        t = object.__new__(Tv); t.o = s.o; t.x0 = s.x0 + a / s.o; t.y0 = s.y0 + b / s.o; t.x1 = s.x0 + c / s.o; t.y1 = s.y0 + d / s.o; t.C = s.C[b:d, a:c]; t.A = s.A[b:d, a:c]; t.H, t.W = t.A.shape; t.rng = s.rng; t._yok = s._yok; t.kes = (b, d, a, c); return t
    def XY(s):
        return ((np.arange(s.W) + .5) / s.o + s.x0)[None, :], ((np.arange(s.H) + .5) / s.o + s.y0)[:, None]
    def dab(s, tip, x, y, l, w=None, th=0.0, renk=None, c0=None, c1=None, kil=.10, al=1.0, piv=(.5, .5), maske=None, atop=False, id=None):
        x = np.atleast_1d(np.asarray(x, np.float64)); n = x.size
        if n == 0: return
        f = lambda v: np.ascontiguousarray(np.broadcast_to(np.asarray(v, np.float64), (n,)))
        if w is None: w = l
        if c0 is None:
            r = np.asarray(hx(renk) if isinstance(renk, str) else renk, np.float32); r = np.broadcast_to(r, (n, 3))
            k = np.broadcast_to(np.asarray(kil, np.float32), (n,))[:, None]; c0 = r * (1 - k); c1 = r + (1 - r) * k * .75
        c0 = np.ascontiguousarray(np.broadcast_to(np.asarray(hx(c0) if isinstance(c0, str) else c0, np.float32), (n, 3))).clip(0, 1); c1 = np.ascontiguousarray(np.broadcast_to(np.asarray(hx(c1) if isinstance(c1, str) else c1, np.float32), (n, 3))).clip(0, 1)
        ID = s.rng.integers(0, 1 << 30, n) if id is None else np.broadcast_to(id, (n,)).astype(np.int64)
        a = atlas(tip); M = s._yok if maske is None else maske.astype(np.float32)
        _bas(s.C, s.A, M, maske is not None, atop, *a, (f(x) - s.x0) * s.o, (f(y) - s.y0) * s.o, f(l) * s.o, f(w) * s.o, f(th), np.ascontiguousarray(ID), c0, c1, f(al), f(piv[0]), f(piv[1]), 0)
    def poli(s, P, yumusak=0.0):
        """Çokgen maskesi (kenar yumuşatmalı)."""
        m = np.zeros((s.H, s.W), np.uint8); Q = [np.round((np.asarray(p, float) - (s.x0, s.y0)) * s.o * 16).astype(np.int32) for p in (P if isinstance(P, list) and not np.isscalar(P[0][0]) else [P])]
        cv2.fillPoly(m, Q, 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), yumusak * s.o) if yumusak else m
    def doldur(s, maske, renk, al=1.0):
        a = (maske * al)[..., None]; r = hx(renk) if isinstance(renk, str) else renk
        s.C[:] = s.C * (1 - a) + np.asarray(r, np.float32) * a; s.A[:] = s.A * (1 - a[..., 0]) + a[..., 0]
    def kirp(s, maske): s.C *= maske[..., None]; s.A *= maske
    def rgba(s):
        a = np.maximum(s.A, 1e-4)[..., None]; c = (s.C / a).clip(0, 1)
        return np.dstack([c * 255 + .5, s.A * 255 + .5]).clip(0, 255).astype(np.uint8)
    def kagit(s, g=.022, seed=5):
        """ince karton dokusu (katmanda kalıcı)."""
        r = np.random.default_rng(seed); n = r.normal(0, 1, (s.H // 2 + 2, s.W // 2 + 2)).astype(np.float32); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), .8), (s.W, s.H), interpolation=cv2.INTER_LINEAR)
        s.C *= (1 + g * n * 1.6)[..., None]; np.clip(s.C, 0, s.A[..., None], out=s.C)
    def goster(s, zemin='#8FB4CC'):
        z = hx(zemin); return ((s.C + z * (1 - s.A[..., None])).clip(0, 1) * 255).astype(np.uint8)[..., ::-1]

# ---------------------------------------------------------------- yol yardımcıları
def egri(P, n=60):
    """Catmull-Rom eğrisi: (n,2)."""
    P = np.asarray(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); m = len(P) - 3; t = np.linspace(0, m - 1e-9, n); i = t.astype(int); f = (t - i)[:, None]
    a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)

def serit(P, w):
    """Yol + yarı genişlik dizisi -> çokgen, teğet, normal."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); w = np.broadcast_to(w, (len(P),))[:, None]
    return np.concatenate([P + N * w, (P - N * w)[::-1]]), T, N
