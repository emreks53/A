# Plan 3 (ses 18,0 – 27,3) · "Eğer mahiyetini bilmeseydim birkaç sene beni sarhoş edip güldürmesine bedel, yüz sene dünyada kalsam beni ağlattıracaktı."
# Kısa, güneşli, çiçekli bir yol parçası (birkaç sene); hemen ardında aynı yol ufka kadar gri, çıplak, yağmurlu uzar (yüz sene).
# Gerçek yer düzlemi: kuşbakışı üç çözünürlükte boyanmış zemin (yola göre X', Z metre) + gerçek Z'de duran boyalı kartlar.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, cv2, math
from numba import njit
from motor import *; from doga import *; from kat import *; from parca import *; from parca import _halka
from functools import partial as _pt   # HAM KAZANC: bu plan kendi genliklerini kurar
import kat as _k
agac_warp, cayir_warp, su_warp, govde_warp = (_pt(getattr(_k, q), kz=1.25) for q in ('agac_warp', 'cayir_warp', 'su_warp', 'govde_warp'))
T0, T1 = 18.0, 27.3
ANI = ((19.3, .22, 2.6), (22.3, 1.0, 2.6), (25.6, .35, 2.2))
U0, HK, FO = 560.0, 4.0, 1000.0            # ufuk (y), göz yüksekliği (m), odak (px)
PG, PY, PF = IKLIM['gunes'], IKLIM['yagmur'], IKLIM['firtina']
BOZ = [(0, '#2A2F2C'), (.25, '#41463C'), (.5, '#626350'), (.72, '#827C63'), (.88, '#9E9477'), (1, '#BAAF90')]      # solgun ıslak bozkır
KURU = [(0, '#2E2720'), (.25, '#4C4031'), (.5, '#75654A'), (.72, '#9A8762'), (.88, '#B9A67E'), (1, '#D3C39D')]     # kuru ot
YOLG = [(0, '#5E4630'), (.25, '#84643F'), (.5, '#A98657'), (.75, '#C6A674'), (1, '#E2CA9C')]                       # güneşli toprak yol
YOLY = [(0, '#3A332E'), (.25, '#564B43'), (.5, '#766A5E'), (.75, '#978A7B'), (1, '#B9AD9D')]
KUSAK = dict(PF, bulut=[(0, '#414E5A'), (.10, '#4A5864'), (.20, '#566470'), (.32, '#5C6A76'), (.50, '#667480'), (.68, '#73818C'), (.84, '#8794A0'), (1, '#A3AFB6')])
FIRT = dict(PF, bulut=[(0, '#46535E'), (.10, '#515E69'), (.20, '#606D77'), (.32, '#687580'), (.50, '#74818B'), (.68, '#83909A'), (.84, '#98A4AA'), (1, '#B2BCBE')])
BULG = dict(PY, bulut=[(0, '#6A7883'), (.20, '#75838D'), (.30, '#85929B'), (.46, '#8F9CA4'), (.62, '#9EAAB0'), (.78, '#B0BBBE'), (1, '#C9D1D0')])
KABUKY = [(0, '#1E1A1E'), (.3, '#362E30'), (.6, '#574B49'), (.82, '#7C6F69'), (1, '#A3978D')]
SIS = hx('#B3BDBE')

# ---------------------------------------------------------------- arazi
def yukselti(Z): return 13.0 * ss(np.asarray(Z, float), 46, 262)
def yolx(Z):
    Z = np.asarray(Z, float); return 1.35 * np.sin(Z / 8.5 + .2) * ss(Z, 3, 24) * (1 - .75 * ss(Z, 36, 60)) + 3.4 * np.sin((Z - 40) / 13.5) * ss(Z, 38, 62) + 8.5 * np.sin((Z - 84) / 33) * ss(Z, 80, 150)
def kam_z(t): return .52 * (t - T0) + 21.4 * yolculuk((t - 23.5) / 3.1)
def kam_x(t): z = kam_z(t); return float(np.mean(yolx(z + np.linspace(2, 12, 11)))) + .11 * math.sin((t - T0) * .9)
def gri(X, Z): return ss(Z + 2.6 * gur(X * 1.0, Z, 4.5, 71, 3) + .8 * gur(X, Z, 1.0, 72, 2), 14.6, 19.4)    # 0 bahar .. 1 bozkır
def yaricap(X, Z): return 1.30 + .16 * gur(np.sign(X) * 40 + 0 * Z, Z, 2.4, 73, 3) + .07 * gur(np.sign(X) * 40 + 0 * Z, Z, .45, 74, 2)
IZ = .66
GOLET = [(18.7, -.34, .50, .27), (20.2, .40, .66, .38), (20.6, .02, .34, .22), (22.3, -.28, .80, .46), (22.7, .22, .46, .30), (24.4, .66, .30, .20), (26.0, .26, .58, .34), (27.3, -.56, .44, .27), (28.9, .10, .84, .44), (28.66, .16, .52, .30), (29.3, -.34, .46, .28), (31.0, .60, .34, .24), (32.5, -.40, .56, .36), (34.2, .30, .72, .46), (34.8, -.10, .42, .28), (36.8, -.46, .50, .36), (38.6, .34, .62, .44), (40.8, -.12, .88, .60), (43.2, .40, .56, .48), (45.6, -.36, .66, .60), (48.6, .16, .86, .80), (52.0, -.30, .74, .90), (56.0, .26, .84, 1.1), (61.0, -.10, .92, 1.3), (67.0, .20, .92, 1.6), (74.0, -.16, .95, 1.9)]
AKIS = [(21.7, 23.2, 23.9, -.48, 't1', .8, 1), (25.5, 26.5, 27.1, .42, 't3', .8, 1), (28.0, 29.8, 30.3, .40, 't1', .74, -1), (33.6, 35.2, 35.9, .52, 't3', 1.0, 1), (40.0, 41.6, 42.5, -.45, 't1', .85, 1), (47.6, 49.6, 50.8, .4, 't1', .8, -1)]      # (su z0, z1, akis dibi Z, x, kart, boy, yön)
def su_alan(X, Z):
    """Yağmur göletleri: elle yerleştirilmiş, kıyısı gürültüyle kırılan yassı biçimler. >0 su."""
    X = np.asarray(X, float); Z = np.asarray(Z, float); g = np.full(np.broadcast(X, Z).shape, -3.0); n1 = .30 * gur(X, Z * 1.25, .46, 81, 2) + .045 * gur(X, Z, .15, 82, 2)
    for z, x, rx, rz in GOLET:
        q = np.abs(Z - z) < rz * 2.6 + .4
        if q.any(): g = np.where(q, np.maximum(g, 1 - np.sqrt(((X - x) / rx) ** 2 + ((Z - z) / rz) ** 2) + n1), g)
    return g

SEV = [('0', 4.0, 46.0, 200.0, .20, .062), ('1', 14.0, 80.0, 100.0, .36, .11), ('2', 70.0, 282.0, 20.0, 1.7, .52)]      # ad, X yarı, Z son, px/m, damga boyu/eni (m)
def renkler(X, Z, rng, jit=.05):
    n = len(X); g = np.clip(gri(X, Z) + rng.normal(0, .10, n), 0, 1)[:, None]; r = yaricap(X, Z); a = np.abs(X); yol = a < r + rng.normal(0, .05, n)
    vc = .50 + .20 * gur(X, Z, 5.5, 61, 3) + .11 * gur(X, Z, 1.1, 62, 3) + rng.normal(0, jit, n) - .13 * (1 - ss(a - r, 0, .55)); c = ramp(vc + .04, PG['cayir']) * (1 - g) + ramp(vc - .03, BOZ) * g
    k = ss(gur(X * .8, Z, 2.6, 63, 3) + rng.normal(0, .16, n), .06, .30)[:, None] * g; c = c * (1 - k * .8) + ramp(vc + .02, KURU) * k * .8         # kuru ot ve toprak adaları
    iz = np.exp(-((a - IZ) / .20) ** 2); vy = .56 + .16 * gur(X, Z, 1.6, 64, 3) + .08 * gur(X * 2, Z * .5, .5, 65, 2) - .17 * iz - .16 * ss(a / r, .78, 1.0) + rng.normal(0, jit, n)
    cy = ramp(vy + .02, YOLG) * (1 - g) + ramp(vy, YOLY) * g
    s = ss(su_alan(X, Z), -.55, -.05)[:, None]; cy = cy * (1 - np.float32([.19, .20, .21]) * s)                                                          # suyun çevresi ıslak, koyu
    return np.where(yol[:, None], cy, c), yol, g[:, 0], vc
def zemin_boya(ad, X1, Z1, o, l, w):
    yol_ = os.path.join(CACHE, f'p03_zemin{ad}.png')
    if os.path.exists(yol_): return cv2.imread(yol_, cv2.IMREAD_UNCHANGED)
    tv = Tv(-X1, 0, X1, Z1, o, 3); rng = np.random.default_rng(31 + int(ad)); tv.A[:] = 1; A = 2 * X1 * Z1
    gx = np.linspace(-X1, X1, min(tv.W, 700)); gz = np.linspace(0, Z1, min(tv.H, 1500)); GX_, GZ_ = np.meshgrid(gx, gz); tv.C[:] = cv2.resize(renkler(GX_.ravel(), GZ_.ravel(), np.random.default_rng(5), .02)[0].reshape(GX_.shape + (3,)).astype(np.float32), (tv.W, tv.H), interpolation=cv2.INTER_LINEAR) * .96       # darbe aralarından yabancı renk görünmesin
    for kat_, (kl, kw, yog) in enumerate(((1.7, 1.9, 1.7), (1.0, 1.0, 2.6), (.62, .55, 1.0))):
        n = int(yog * A / (l * kl * w * kw)); X = rng.uniform(-X1 - l, X1 + l, n); Z = rng.uniform(-l, Z1 + l, n); c, yol, g, v = renkler(X, Z, rng, .045 + .02 * kat_); s = rng.permutation(n) if kat_ else np.arange(n)
        th = np.where(yol, rng.normal(0, .28, n), rng.normal(0, .42, n)); al = .95 if kat_ < 2 else .8
        tv.dab('yassi', X[s], Z[s], (l * kl * rng.uniform(.6, 1.4, n))[s], (w * kw * rng.uniform(.7, 1.35, n))[s], th[s], renk=c[s], kil=.09, al=al)
    if ad != '2':       # çakıl, kır çiçeği ve ot lekeleri
        n = int(A * (4 if ad == '0' else 2)); X = rng.normal(0, .8, n); Z = rng.uniform(0, Z1, n); q = np.abs(X) < yaricap(X, Z) + .1; X, Z = X[q], Z[q]; n = len(X); B = .025 + .10 * rng.beta(1.1, 6, n); g = gri(X, Z)[:, None]; v = rng.uniform(.35, .7, n)
        ct = lambda d: ramp(v + d, YOLG) * (1 - g) * .97 + ramp(v + d, PY['tas']) * g * .85; tv.dab('leke', X - B * .15, Z + B * .28, B * 1.35, B * .8, 0, renk=ramp(v * 0 + .05, YOLG) * (1 - g) + ramp(v * 0 + .05, YOLY) * g, al=.55); tv.dab('tas', X, Z, B, B * .7, rng.uniform(-.3, .3, n), c0=ct(-.25), c1=ct(.3))
        n = int(A * 17); X = rng.uniform(-X1, X1, n); Z = rng.uniform(0, 21, n); q = (np.abs(X) > yaricap(X, Z) + .10) & (gur(X, Z, 1.7, 91, 2) + rng.uniform(-.4, .4, n) > .30) & (gri(X, Z) < .4 * rng.random(n) + .1); X, Z = X[q], Z[q]; n = len(X)
        R = np.array([hx(c) for c in ('#FFFDF6', '#FBE58A', '#F6B9CF', '#D9C7F2', '#FFFDF6')]); ci = R[np.clip((gur(X, Z, 2.6, 92, 2) * .5 + .5) * 5 + rng.normal(0, .6, n), 0, 4.9).astype(int)]; k = rng.uniform(.78, 1.0, (n, 1)); B = rng.uniform(.035, .075, n); tv.dab('cicek' if ad == '0' else 'leke', X, Z, B, B * .9, rng.uniform(0, 6.28, n), c0=ci * k * .80, c1=ci * k)
    x, z = tv.XY(); W = np.zeros((tv.H, tv.W), np.float32); i = np.abs(x[0]) < 1.7; XX, ZZ = np.meshgrid(x[0, i], z[:, 0]); yum = max(.024, .9 / o)
    f = su_alan(XX.ravel(), ZZ.ravel()).reshape(XX.shape); W[:, i] = ss(f, -yum, yum) * (np.abs(XX) < 1.45)
    if o >= 60:       # kıyı: suya bitişik koyu ıslak halka (yumuşayarak kurur) + uzak kıyıda ince ışık çizgisi
        ks = .5; wk = cv2.resize(W[:, i], None, fx=1, fy=ks, interpolation=cv2.INTER_AREA); u = cv2.distanceTransform((wk < .5).astype(np.uint8), cv2.DIST_L2, 5) / o; u = cv2.resize(u, (XX.shape[1], XX.shape[0]), interpolation=cv2.INTER_LINEAR); u = u * (1 + .35 * gur(XX.ravel(), ZZ.ravel(), .22, 83, 2).reshape(XX.shape)); hal = .24 * (1 - ss(u, .012, .060)) + .20 * np.exp(-(u / .15) ** 2)
        tv.C[:, i] *= 1 - hal[..., None] * np.float32([.92, .96, 1.0]); d = max(2, int(round(.026 * o))); uz = np.zeros_like(wk, shape=XX.shape); uz[d:] = W[:-d, i]; uz = np.clip(uz - W[:, i], 0, 1) * ss(gur(XX.ravel(), ZZ.ravel(), .30, 84, 2).reshape(XX.shape), -.55, .10); tv.C[:, i] += (hx('#C9D2D2') - tv.C[:, i]) * (cv2.GaussianBlur(uz, (0, 0), .7) * .50)[..., None]
    XR = XX.ravel(); ZR = ZZ.ravel(); isl = .82 * ss(yaricap(XR, ZR) - np.abs(XR), -.02, .16) * gri(XR, ZR) * np.clip(.30 + .16 * gur(XR, ZR, .7, 87, 2), 0, 1); W[:, i] = np.maximum(W[:, i], isl.reshape(XX.shape))       # ıslak çamurun donuk parlaklığı (<.45: yalnız gök tonu; ağaç aksi >.5 gerçek suda)
    im = np.dstack([tv.C[..., ::-1].clip(0, 1) * 255 + .5, W * 255]).astype(np.uint8); cv2.imwrite(yol_, im, [cv2.IMWRITE_PNG_COMPRESSION, 2]); return im

@njit(cache=True, fastmath=True, nogil=True, error_model='numpy', inline='always')
def _ornek(S, yo, H, W, u, v, c, k):
    u -= .5; v -= .5; i = int(math.floor(u)); j = int(math.floor(v)); fx = u - i; fy = v - j; i0 = min(max(i, 0), W - 1); i1 = min(max(i + 1, 0), W - 1); j0 = min(max(j, 0), H - 1); j1 = min(max(j + 1, 0), H - 1) + yo; j0 += yo
    a = (1 - fx) * (1 - fy) * k; b = fx * (1 - fy) * k; d = (1 - fx) * fy * k; e = fx * fy * k
    for q in range(4): c[q] += S[j0, i0, q] * a + S[j0, i1, q] * b + S[j1, i0, q] * d + S[j1, i1, q] * e
@njit(cache=True, fastmath=True, nogil=True, error_model='numpy', inline='always')
def _yuz(S, lev, res, xy, X, Z, dz, p, c, k):
    """Bir doku yüzünden örnek: yanda mip (iki seviye karışık), derinlikte pikselin gördüğü şerit boyunca çok örnek."""
    m = math.log2(max(1.0, res / p)); m = min(m, len(lev) - 1.001); a = int(m); f = min(1.0, max(0.0, (m - a - .5) * 2.0 + .5))
    for q in range(2):
        w = f if q else 1 - f
        if w < .02: continue
        r = res / (1 << (a + q)); n = int(min(9, max(1, math.ceil(dz * r * .75)))); yo = lev[a + q, 0]; H = lev[a + q, 1]; Wd = lev[a + q, 2]
        for s in range(n): _ornek(S, yo, H, Wd, (X + xy) * r, (Z + ((s + .5) / n - .5) * dz) * r, c, k * w / n)
@njit(cache=True, fastmath=True, nogil=True, error_model='numpy')
def _zemin(F, YS, WB, ys, ZR, DZ, KA, zc, xo, S0, L0, S1, L1, S2, L2, sis, SISK, ton, tt, ruz):
    Wd = F.shape[1]; c = np.zeros(4)
    for r in range(ys.size):
        y = ys[r]; zr = ZR[r]; dz = DZ[r]; p = 1000.0 / zr; Z = zr + zc; fg = SISK[r]; k0 = min(1.0, max(0.0, (p - 45) / 40.0)); fr = .30 + .55 * math.exp(-12.0 / zr * .35)
        ym = 560.0 - 535.0 * (1 - math.exp(-(y - 560.0) / 515.0)); ka = KA[r]
        for x in range(Wd):
            X = (x + .5 - 540.0) / p - xo[r]; ax = abs(X); w0 = k0 * min(1.0, max(0.0, (4.0 - ax) / .7)) * (1.0 if Z < 45.5 else 0.0); w1 = (1 - w0) * min(1.0, max(0.0, (14.0 - ax) / 2.0)) * min(1.0, max(0.0, (79.5 - Z) / 9.0)); w2 = 1 - w0 - w1; c[:] = 0
            if w0 > .01: _yuz(S0, L0, 200.0, 4.0, X, Z, dz, p, c, w0)
            if w1 > .01: _yuz(S1, L1, 100.0, 14.0, X, Z, dz, p, c, w1)
            if w2 > .01: _yuz(S2, L2, 20.0, 70.0, X, Z, dz, p, c, w2)
            W = c[3] / 255.0; R = c[2] / 255.0; G = c[1] / 255.0; B = c[0] / 255.0
            if ax > 1.3 and ruz > 0: q = 1 + ruz * .10 * math.sin(X * .9 - tt * 2.6 + Z * .35) * math.sin(X * .23 - tt * 1.2 + Z * .6); R *= q; G *= q; B *= q
            if W > .01:
                xm = x + 2.5 * math.sin(y * .21 + X * 2.0 + tt * 1.1); xi = min(max(int(xm), 0), Wd - 1); yi = min(max(int(ym + 1.6 * math.sin(X * 5 + tt * .9)), 0), YS.shape[0] - 1); a = W * min(.95, fr + .34)
                f0 = YS[yi, xi, 0]; f1 = YS[yi, xi, 1]; f2 = YS[yi, xi, 2]
                pz = p * 4.0 / zr * .30; g_ = min(1.0, max(0.0, (pz - 4) / 8)) * min(1.0, max(0.0, (W - .6) * 4))       # ince yatay ışık dilimleri
                if g_ > 0:
                    q = math.sin(Z * 21.0 + .9 * math.sin(X * 1.7 + tt * .35) + tt * .22) * (.62 + .38 * math.sin(Z * 6.3 - X * 2.3 + tt * .30)); q = min(1.0, max(0.0, (q - .74) / .16)); f0 += (.80 - f0) * q * g_ * .20; f1 += (.85 - f1) * q * g_ * .20; f2 += (.88 - f2) * q * g_ * .20
                R += (f0 - R) * a; G += (f1 - G) * a; B += (f2 - B) * a
            WB[y, x] = min(1.0, max(0.0, (W - .52) * 2.6)) * ka
            R = R * ton[0]; G = G * ton[1]; B = B * ton[2]; R += (sis[0] - R) * fg; G += (sis[1] - G) * fg; B += (sis[2] - B) * fg
            F[y, x, 0] += (R - F[y, x, 0]) * ka; F[y, x, 1] += (G - F[y, x, 1]) * ka; F[y, x, 2] += (B - F[y, x, 2]) * ka

def mipler(im, n=6):
    """Mip zincirini tek dizide alt alta sakla: (dizi, [(satır, boy, en)])."""
    sv = [im]
    for _ in range(n - 1): sv.append(cv2.resize(sv[-1], (max(1, sv[-1].shape[1] // 2), max(1, sv[-1].shape[0] // 2)), interpolation=cv2.INTER_AREA))
    T = np.zeros((sum(s.shape[0] for s in sv), im.shape[1], 4), np.uint8); L = []; y = 0
    for s in sv: T[y:y + s.shape[0], :s.shape[1]] = s; L.append((y, s.shape[0], s.shape[1])); y += s.shape[0]
    return T, np.array(L, np.int64)

_ZG = 2.2 * (420 / 2.2) ** np.linspace(0, 1, 2600)
def satirlar(zc):
    """Ekran satırı -> uzaklık (yükselti dahil), sırt satırı yumuşak kenarlı."""
    y = U0 + (HK - yukselti(_ZG + zc)) * FO / _ZG; en = np.minimum.accumulate(y); i = np.concatenate([[True], en[1:] < en[:-1] - 1e-6]) & (_ZG + zc < 279); yy, zz = y[i][::-1], _ZG[i][::-1]; tepe = yy[0]; ys = np.arange(max(0, int(math.floor(tepe))), FH)
    f = lambda q: np.interp(q, yy, zz); zr = f(np.maximum(ys + .5, tepe)); dz = np.abs(f(np.maximum(ys + 1.0, tepe)) - f(np.maximum(ys * 1.0, tepe))); return ys.astype(np.int64), zr, dz, np.clip(ys + 1 - tepe, 0, 1), tepe
def sis_k(zr): return .90 * (1 - np.exp(-(np.maximum(0, np.asarray(zr) - 7) / 82.0) ** 1.15))

# ---------------------------------------------------------------- kartlar (yerel birim: cm; kök (0,0))
@njit(cache=True, fastmath=True, nogil=True, error_model='numpy')
def _kart(F, WB, S0, S1, OC, od, fr, o, ox, oy, m, yon, sx, sy, x0, y0, x1, y1, al, fg, f0, f1, f2, t0, t1, t2, sal, his, boy, tt, faz, ayna):
    H, W = S0.shape[0], S0.shape[1]
    for y in range(y0, y1):
        Y = (y + .5 - sy) * m
        if ayna: Y = -Y
        h = min(1.3, max(0.0, -Y / boy)); hh = h ** 1.6; dx0 = sal * hh; q3 = his * min(1.0, h * 4)
        if ayna: dx0 += (1.3 * math.sin(y * .16 + tt * 1.6) + 1.2 * math.sin(y * .071 - tt * 1.1)) * m
        for x in range(x0, x1):
            w_ = 1.0
            if ayna:
                w_ = WB[y, x]
                if w_ < .02: continue
            X = (x + .5 - sx) * m * yon; X -= dx0 * yon; Yy = Y
            oi = min(max(int((X - ox) * o * od), 0), OC.shape[1] - 1); oj = min(max(int((Yy - oy) * o * od), 0), OC.shape[0] - 1)
            if not OC[oj, oi]: continue
            if q3 > 0: X -= q3 * math.sin(X * .11 + Y * .06 + tt * 4.7 + faz) * math.sin(Y * .09 - X * .04 + tt * 2.9); Yy = Y - q3 * .6 * math.sin(X * .09 - Y * .1 - tt * 3.9)
            u = (X - ox) * o; v = (Yy - oy) * o; a = 0.0; c0 = 0.0; c1 = 0.0; c2 = 0.0
            if u < -1 or v < -1 or u > W + 1 or v > H + 1: continue
            for s in range(2):
                S = S1 if s else S0; k = fr if s else 1 - fr
                if k < .01: continue
                uu = (u * .5 if s else u) - .5; vv = (v * .5 if s else v) - .5; h_, wd = S.shape[0], S.shape[1]; i = int(math.floor(uu)); j = int(math.floor(vv)); fu = uu - i; fv = vv - j
                for b in range(2):
                    jj = j + b
                    if jj < 0 or jj >= h_: continue
                    wy = (fv if b else 1 - fv) * k
                    for d in range(2):
                        ii = i + d
                        if ii < 0 or ii >= wd: continue
                        A = S[jj, ii, 3]
                        if A == 0: continue
                        w = wy * (fu if d else 1 - fu); a += w * A; c0 += w * S[jj, ii, 0]; c1 += w * S[jj, ii, 1]; c2 += w * S[jj, ii, 2]
            if a <= .4: continue
            k = al * w_ / 255.0; q = 1 - a * k; g = 1 - fg; F[y, x, 0] = F[y, x, 0] * q + (c0 * t0 * g + a * f0 * fg) * k; F[y, x, 1] = F[y, x, 1] * q + (c1 * t1 * g + a * f1 * fg) * k; F[y, x, 2] = F[y, x, 2] * q + (c2 * t2 * g + a * f2 * fg) * k

_OC = {}
def dolu(k):
    """16 px'lik karelerde doluluk (bir kare genişletilmiş): boş yerler hızla atlanır."""
    q = _OC.get(id(k))
    if q is None:
        A = k.seviyeler[0][0][..., 3]; h, w = A.shape; B = np.zeros(((h + 15) // 16, (w + 15) // 16), np.uint8); jj, ii = np.nonzero(A > 1); B[jj // 16, ii // 16] = 1; q = cv2.dilate(B, np.ones((3, 3), np.uint8)) if max(h, w) < 900 else cv2.dilate(B, np.ones((5, 5), np.uint8)); _OC[id(k)] = q
    return q
def kart_bas(F, k, sx, sy, p, t, r, yon=1, al=1.0, fg=0.0, sis=SIS, ton=(1, 1, 1), sal=0.0, his=0.0, boy=100.0, faz=0.0, WB=None, bula=0.0, ys=None):
    """k: Katman (yerel cm), p: px/m."""
    o = k.seviyeler[0][1]; m = 100.0 / p; h, w = k.seviyeler[0][0].shape[:2]; xa, xb = k.ox / m, (k.ox + w / o) / m; ya, yb = k.oy / m, (k.oy + h / o) / m; pay = 3 + (abs(sal) * 1.6 + his * 1.5) / m
    if yon < 0: xa, xb = -xb, -xa
    if WB is not None: ya, yb = -yb, -ya; pay += 5
    x0, x1 = max(0, int(sx + xa - pay)), min(FW, int(sx + xb + pay) + 1); y0, y1 = max(0, int(sy + ya - pay)), min(FH, int(sy + yb + pay) + 1)
    if ys is not None: y0, y1 = max(y0, int(ys[0])), min(y1, int(ys[1]) + 1)
    if x1 <= x0 or y1 <= y0: return
    lv = min(max(0.0, math.log2(max(1e-6, m * o * .92)) + bula), len(k.seviyeler) - 1.0); a = min(int(lv), len(k.seviyeler) - 1); b = min(a + 1, len(k.seviyeler) - 1); S0, oo = k.seviyeler[a]
    _kart(F, F[:, :, 0] if WB is None else WB, S0, k.seviyeler[b][0], dolu(k), 2.0 ** a / 16, float(min(1, max(0, (lv - a - .5) * 2 + .5))) if b > a else 0.0, oo, k.ox, k.oy, m, float(yon), float(sx), float(sy), x0, y0, x1, y1, float(al), float(fg), *map(float, sis), *map(float, ton), float(sal), float(his), float(boy), float(t % 1000), float(faz), WB is not None)

def ciplak(tv, seed, l0, w0, derin, sapma=.46, kis=.76, aci=0.0, yukari=.14, cat=2, x=0, y=0, R=KABUKY, dip=True, yan=()):
    """Çıplak ağaç: kabuklu gövde, çatallı dallar, zengin ince uç dallar."""
    rng = np.random.default_rng(seed)
    if dip: tv.dab('leke', x - w0 * 2, y - 1, w0 * 12, w0 * 2.4, 0, renk=ramp(np.array([.03]), BOZ), al=.55)
    Y, uc = dallan((x, y + 3), -math.pi / 2 + aci, l0, w0, derin, rng, sapma, kis, yukari, cat)
    for q, a, l, w, d in yan: yy, u = dallan((x + q[0], y + q[1]), a, l, w, d, rng, sapma, kis, yukari, cat); Y = Y + yy; uc = uc + u
    for p, a in uc:        # uç dallar: ikişer üçer ince filiz
        for j in range(int(rng.integers(3, 6))): b = a + rng.normal(0, .55); l = l0 * rng.uniform(.08, .20); Y.append((np.array([p, p + l * .5 * np.array([math.cos(b), math.sin(b)]), p + l * np.array([math.cos(b + rng.normal(0, .25)), math.sin(b) - .15])]), .50, .16))
    Y = sorted(Y, key=lambda q: q[1])
    for i, (P, a, b) in enumerate(Y): dal(tv, P, max(a, .46), max(b, .15), R, seed * 7 + i, kok=.75 if a >= w0 * .99 else 0, bas=1 if a >= w0 * .99 else .9, us=.9)
    if dip:
        n = 34; X = x + rng.normal(0, w0 * 2.2, n); yy = y + np.abs(rng.normal(0, 4, n)); s = np.argsort(yy); v = rng.uniform(.3, .75, n); B = rng.uniform(18, 42, n); tv.dab('ot', X[s], yy[s], B, B * .8, 0, c0=ramp(v - .22, BOZ), c1=ramp(v + .15, KURU), piv=(.5, .97))

def ot_oy(tv, seed, g, boy, R0, R1, n=46, cicek=0, renk=('#FFFDF6', '#FBE58A', '#F6B9CF'), v=(.30, .74), iri=9, uzun=.35):
    """Ot öbeği kartı: köklere doğru koyu, kenarlara doğru seyrelen tutamlar + saplı kır çiçekleri."""
    r = np.random.default_rng(seed); X = np.clip(r.normal(0, g * .22, n), -g * .5, g * .5); k = 1 - (np.abs(X) / (g * .5)) ** 2 * .55; Y = r.uniform(-boy * .40, boy * .22, n) * k; s = np.argsort(Y); X, Y, k = X[s], Y[s], k[s]; B = boy * k ** 1.5 * r.uniform(.45, 1.0, n); vv = r.uniform(*v, n) + .10 * (Y / boy)
    tv.dab('leke', X, Y + 1, B * .9, B * .22, 0, renk=ramp(vv * 0 + .12, R0), al=.28); uz = r.random(n) < uzun
    for i in range(n): tv.dab('otseyrek' if uz[i] else 'ot', X[i], Y[i], B[i] * (1.12 if uz[i] else .8), B[i] * (.62 if uz[i] else .72), r.normal(0, .09), c0=ramp(np.array([vv[i] - .24]), R0), c1=ramp(np.array([vv[i] + .20]), R1), piv=(.5, .97))
    if cicek:
        m = cicek; X = np.clip(r.normal(0, g * .21, m), -g * .45, g * .45); Y0 = r.uniform(-boy * .15, boy * .08, m); h = boy * r.uniform(.55, 1.12, m) * (1 - (np.abs(X) / (g * .5)) ** 2 * .5); s = np.argsort(Y0); C = np.array([hx(c) for c in renk]); j0 = r.integers(0, len(C), m)
        for i in s:
            eg = r.normal(0, .10) * h[i]; P = egri([(X[i], Y0[i]), (X[i] + eg * .3, Y0[i] - h[i] * .55), (X[i] + eg, Y0[i] - h[i])], 9); vv_ = r.uniform(.4, .62)
            for a, b in zip(P[:-1], P[1:]): tv.dab('yassi', *(a + b) / 2, np.hypot(*(b - a)) * 1.5, 1.5, math.atan2(*(b - a)[::-1]), renk=ramp(np.array([vv_]), R0))
            c = C[j0[i]]; b = iri * r.uniform(.75, 1.25); isk = r.uniform(.86, 1.0); tv.dab('cicek', P[-1, 0], P[-1, 1], b, b * r.uniform(.62, .95), r.uniform(0, 6.28), c0=c * .74 * isk, c1=np.clip(c * isk * 1.04, 0, 1)); tv.dab('leke', P[-1, 0], P[-1, 1] - b * .02, b * .26, b * .2, 0, renk='#E9B23C' if c[2] > .6 else '#7A4A22')

def cali_kume(seed, g, h):
    r = np.random.default_rng(seed); n = 8; return [((i / (n - 1) - .5) * g * .78 + r.normal(0, g * .03), -h * (.30 + .36 * math.sin(math.pi * (i + .5) / n) * r.uniform(.7, 1.1)), g * r.uniform(.14, .20), h * r.uniform(.27, .36), r.uniform(-1, 1)) for i in range(n)]
CALI = [(21, 210, 150, '#FFF7F2', '#F3C3D3'), (22, 170, 120, '#FCE9A2', '#EFC453'), (23, 240, 135, '#F9CEDC', '#E08FB0')]
def cali_yesil(tv, sd, g, h):
    r = np.random.default_rng(sd); q = np.random.default_rng(sd + 900); tv.dab('leke', -g * .06, -h * .02, g * 1.06, h * .22, 0, renk=ramp(np.array([.04]), PG['cayir']), al=.62)
    E = [((i / 7 - .5) * g * .84 + q.normal(0, g * .015), -h * q.uniform(.19, .24), g * q.uniform(.10, .13), h * q.uniform(.15, .19), -2) for i in range(8)]; tac(tv, E, [(k, c) for k, c in zip((0, .45, .70, .90, 1), [ramp(np.array([k]), PG['yaprak'])[0] for k in (0, .16, .32, .48, .60)])], h * .15, 'yaprak', 1.5, sd + 901)      # etek: bütün taban boyunca yere oturan koyu öbekler
    tac(tv, cali_kume(sd, g, h), PG['yaprak'], h * .17, 'yaprak', 1.0, sd)
    n = 74; X = np.concatenate([r.uniform(-g * .50, g * .50, 46), r.normal(0, g * .26, n - 46)]); Y = np.abs(r.normal(0, 3, n)) + 1; s = np.argsort(Y); v = r.uniform(.3, .7, n); B = r.uniform(16, 34, n); tv.dab('ot', X[s], Y[s], B, B * .8, 0, c0=ramp(v - .2, PG['cayir']), c1=ramp(v + .2, PG['cayir']), piv=(.5, .97))
def cali_cicek(tv, sd, g, h, acik, koyu, par):
    """Çalının üstüne açan çiçekler (aynı yüzey noktaları); par: 0/1 iki dalga."""
    r = np.random.default_rng(sd + 500 + par); K = cali_kume(sd, g, h); D = tac_dab(K, h * .17, 1.0, sd); x, y, v = (np.concatenate([d[k] for d in D[-6:]]) for k in 'xyv'); q = (v > .34) & (y < -h * .10); x, y, v = x[q], y[q], v[q]; m = min(len(x), 95); i = r.permutation(len(x))[:m]; i = i[np.argsort(v[i])]; x, y, v = x[i], y[i], v[i]
    B = h * r.uniform(.085, .145, m); k = np.clip(.60 + .55 * v, 0, 1.05)[:, None]; tv.dab('leke', x - B * .1, y + B * .2, B * 1.05, B * .8, 0, renk=ramp(v * 0 + .12, PG['yaprak']), al=.5); tv.dab('cicek', x, y, B, B * r.uniform(.75, 1, m), r.uniform(0, 6.28, m), c0=np.clip(hx(koyu) * k * .92, 0, 1), c1=np.clip(hx(acik) * k, 0, 1)); tv.dab('leke', x, y, B * .22, B * .2, 0, renk='#E7AE3E')
def yesil_agac(tv, X, Y, s, seed=5):
    r = PG['kabuk']; f = lambda Q: [(X + a * s, Y + b * s) for a, b in Q]; tv.dab('leke', X - 40 * s, Y, 420 * s, 60 * s, 0, renk=ramp(np.array([.03]), PG['cayir']), al=.5)
    A = [(-150, -330, 96, 66, -2), (0, -400, 130, 92, -2), (140, -340, 104, 72, -2), (20, -300, 110, 60, -1.9)]; O = [(-190, -290, 78, 50, 0), (-96, -410, 90, 62, 0), (20, -480, 100, 62, 0), (130, -420, 88, 60, 0), (206, -296, 78, 48, 0), (-110, -270, 80, 44, 1), (-30, -350, 92, 56, 1), (90, -330, 90, 52, 1.1), (160, -250, 66, 36, 1.2)]
    y_ = lambda K: [(X + a * s, Y + b * s, c * s, d * s, z) for a, b, c, d, z in K]; tac(tv, y_(A), [(p, ramp(np.array([p * .7]), PG['yaprak'])[0]) for p, c in PG['yaprak']], 27 * s, 'yaprak', 1, seed)
    kr = lambda x, y: 1 - .55 * ss(-(y - Y) / s, 110, 230); dal(tv, f([(0, 8), (-6, -60), (6, -150), (0, -260), (12, -360)]), 25 * s, 5 * s, r, seed, kok=.8, karart=kr)
    for i, (Q, w) in enumerate([([(-3, -110), (-40, -190), (-110, -260)], 13), ([(5, -130), (50, -210), (120, -280)], 12)]): dal(tv, f(Q), w * s, 4 * s, r, seed + 3 + i, karart=kr, bas=.2)
    tac(tv, y_(O), PG['yaprak'], 25 * s, 'yaprak', 1, seed + 9)
    q = np.random.default_rng(seed); n = 40; xx = X + q.normal(0, 40 * s, n); B = q.uniform(20, 40, n); v = q.uniform(.3, .7, n); tv.dab('ot', xx, Y + np.abs(q.normal(0, 5, n)), B, B * .8, 0, c0=ramp(v - .2, PG['cayir']), c1=ramp(v + .2, PG['cayir']), piv=(.5, .97))

def taslar(tv, sd, P):
    r = np.random.default_rng(sd); tv.dab('leke', -6, 2, 104, 24, 0, renk=ramp(np.array([.05]), P['cayir']), al=.55)
    for x, y, b in ((-6, -9, 58), (27, -3, 34), (-34, 0, 26), (8, 4, 17), (44, 4, 13)): v = r.uniform(.24, .38); tv.dab('leke', x - 3, y + b * .26, b * 1.1, b * .3, 0, renk=ramp(np.array([.04]), P['cayir']), al=.5); tv.dab('tas', x, y, b, b * r.uniform(.60, .72), r.normal(0, .12), c0=ramp(np.array([v - .30]), P['tas']), c1=ramp(np.array([v + .34]), P['tas'])); n = 9; tv.dab('yassi', x + r.normal(0, b * .16, n), y - b * r.uniform(-.05, .22, n), b * .34, b * .08, r.normal(0, .3, n), renk=ramp(v + r.uniform(-.12, .32, n), P['tas']), al=.55)
    n = 16; X = r.normal(0, 34, n); v = r.uniform(.3, .7, n); R = P['cayir'] if P is PG else KURU; tv.dab('ot', X, 6 + np.abs(r.normal(0, 4, n)), 20, 16, 0, c0=ramp(v - .2, R), c1=ramp(v + .2, R), piv=(.5, .97))
def yagmur_bulutu(tv, K, tb, P, sd, g, etek=22):
    """Yağmur bulutu: dalgalı alt kenar + altından sarkan yırtık etekler."""
    bulut(tv, K, tb, P, sd, fircа=.27, tabdal=etek); r = np.random.default_rng(sd); x0, x1 = min(k[0] - k[2] for k in K), max(k[0] + k[2] for k in K); n = int((x1 - x0) / 9); X = r.uniform(x0 + 60, x1 - 60, n); q = gur(X, 0 * X, 120, sd + 8, 2); Y = tb + etek * gur(X, 0 * X, 60, sd, 2) + r.normal(-2, 7, n) + 6 * q; tv.dab('leke', X, Y, r.uniform(26, 70, n), r.uniform(9, 20, n), r.normal(0, .12, n), renk=ramp(r.uniform(.06, .30, n), P['bulut']), kil=.03, al=.55); n = n // 2; X = r.uniform(x0 + 60, x1 - 60, n); tv.dab('kuru', X, tb + etek * gur(X, 0 * X, 60, sd, 2) + r.uniform(0, 16, n), r.uniform(60, 150, n), r.uniform(8, 16, n), r.normal(0, .06, n), renk=ramp(r.uniform(.15, .4, n), P['bulut']), al=.4)
def kutle(cx, tb, g, h, seed):
    """Yayvan yağmur bulutu iskeleti: birbirine binen lob sıraları (boşluksuz kütle)."""
    r = np.random.default_rng(seed); K = []; zf = lambda u: (1 - abs(u) ** 2.6) * (.60 + .46 * float(gur(np.array([u * 3.4 + seed]), np.array([0.0]), 1.0, seed, 2)[0]))
    for s, (kt, ro, z) in enumerate(((1.0, .24, 0), (.70, .25, 1), (.36, .28, 2))):
        n = int(math.ceil(g / (h * ro * .95)))
        for i in range(n):
            u = ((i + r.uniform(.2, .8)) / n) * 1.9 - .95; e = zf(u); ry = h * ro * r.uniform(.75, 1.15) * (.45 + .6 * e); rx = ry * r.uniform(1.2, 1.55); K.append((cx + u * g * .5, tb - max(ry * .35, h * e * kt * r.uniform(.88, 1.06) - ry), rx, ry, z + r.uniform(-.3, .3)))
    return K
def kartlar():
    k = lambda ad, fn, kutu, o, sd=0: kat('p03_' + ad, fn, kutu, o, sd); D = {}
    D['t0'] = (k('ciplak0', lambda tv: ciplak(tv, 5, 200, 21, 6, .50, .77), (-620, -1010, 620, 40), 2.0), 850)          # geniş taçlı yaşlı ağaç
    D['t1'] = (k('ciplak1', lambda tv: ciplak(tv, 12, 215, 13, 6, .30, .78, 0, .42), (-430, -1150, 430, 40), 2.0), 950)    # dar, uzun
    D['t2'] = (k('ciplak2', lambda tv: ciplak(tv, 23, 170, 17, 6, .52, .77, .26, .05), (-560, -900, 760, 40), 2.0), 740)   # rüzgârdan eğilmiş
    D['t3'] = (k('ciplak3', lambda tv: ciplak(tv, 31, 120, 9, 5, .44, .78, -.06, .16), (-380, -640, 380, 40), 1.9), 500)   # genç, ince
    D['t4'] = (k('ciplak4', lambda tv: ciplak(tv, 47, 150, 15, 5, .56, .78, -.12, .10, yan=[((4, 0), -1.15, 140, 11, 5)]), (-640, -860, 640, 40), 2.0), 650)   # çift gövdeli
    def koru(tv):
        r = np.random.default_rng(8)
        for i in range(17): x = -900 + 1800 * (i + r.uniform(.1, .9)) / 17; ciplak(tv, 80 + i, r.uniform(95, 165), r.uniform(6, 10), 4, r.uniform(.3, .5), .78, r.normal(0, .08), .2, x=x, y=r.uniform(-14, 6), dip=False)
        n = 260; X = r.uniform(-1000, 1000, n); X = X[np.abs(X) < 1000 - 160 * r.random(n)]; n = len(X); v = r.uniform(.2, .55, n); B = r.uniform(40, 105, n); tv.dab('ot', X, r.uniform(-6, 14, n), B * 1.2, B, 0, c0=ramp(v - .15, BOZ), c1=ramp(v + .1, KURU), piv=(.5, .97))
    D['koru'] = (k('koru', koru, (-1150, -800, 1150, 40), .55), 640)
    def kcali(tv, sd):
        r = np.random.default_rng(sd); tv.dab('leke', -10, 0, 200, 34, 0, renk=ramp(np.array([.03]), BOZ), al=.5)
        for i in range(11): ciplak(tv, sd * 20 + i, r.uniform(30, 46), r.uniform(2.0, 3.4), 3, .5, .78, r.uniform(-.9, .9), .06, x=r.normal(0, 16), y=r.uniform(-3, 4), dip=False)
        n = 34; X = r.normal(0, 42, n); v = r.uniform(.3, .7, n); B = r.uniform(18, 40, n); tv.dab('ot', X, np.abs(r.normal(0, 4, n)) + 2, B, B * .8, 0, c0=ramp(v - .22, BOZ), c1=ramp(v + .16, KURU), piv=(.5, .97))
    for i in range(2): D[f'kc{i}'] = (k(f'kcali{i}', lambda tv, i=i: kcali(tv, 60 + i), (-190, -190, 190, 40), 2.6), 130)
    for i, (sd, g, h, a, c) in enumerate(CALI):
        D[f'c{i}'] = (k(f'cali{i}', lambda tv: cali_yesil(tv, sd, g, h), (-g * .8, -h * 1.25, g * .8, 30), 2.4), h)
        for q in range(2): D[f'c{i}f{q}'] = (k(f'cali{i}f{q}', lambda tv: cali_cicek(tv, sd, g, h, a, c, q), (-g * .8, -h * 1.25, g * .8, 30), 2.4), h)
    REN = [('#FFFDF6', '#FBE58A', '#FFFDF6'), ('#F6B9CF', '#FFFDF6', '#F19DBB'), ('#D9C7F2', '#FFFDF6', '#B99BE0'), ('#FBE58A', '#F7CE4E', '#FFFDF6')]
    for i in range(4): D[f'o{i}'] = (k(f'ot{i}', lambda tv: ot_oy(tv, 100 + i, (100, 130, 84, 116)[i], (44, 52, 40, 36)[i], PG['cayir'], PG['cayir'], (36, 44, 30, 40)[i], 7 + 2 * i, REN[i]), (-130, -80, 130, 24), 3.2), 46)
    for i in range(2): D[f'u{i}'] = (k(f'uzun{i}', lambda tv: ot_oy(tv, 120 + i, 120, 92, PG['cayir'], PG['cayir'], 44, 15, REN[1 + i], iri=15, uzun=.6), (-90, -135, 90, 26), 3.2), 92)
    for i in range(3): D[f'k{i}'] = (k(f'kuru{i}', lambda tv: ot_oy(tv, 140 + i, (84, 104, 90)[i], (40, 54, 80)[i], BOZ, KURU, (30, 34, 28)[i], 0, v=(.26, .66), uzun=.45), (-130, -120, 130, 24), 2.8), 60)
    for i in range(2): D[f's{i}'] = (k(f'tas{i}', lambda tv: taslar(tv, 5 + i, PY if i else PG), (-110, -80, 110, 30), 3.0), 60)
    D['gen'] = (k('genclik', lambda tv: (tv.dab('leke', -40, 4, 520, 70, 0, renk=ramp(np.array([.03]), PG['cayir']), al=.5), genclik_taci(tv, 0, 0, 1.12, PG, 'arka'), genclik_dallari(tv, 0, 0, 1.12, PG), genclik_taci(tv, 0, 0, 1.12, PG, 'on')), (-430, -680, 430, 50), 1.9), 600)
    D['yes'] = (k('yesil', lambda tv: yesil_agac(tv, 0, 0, 1.15), (-420, -680, 420, 50), 1.9), 600); return D

def yerlesim():
    """(Z, yola uzaklık, kart, boy çarpanı, yön, faz, olay)"""
    r = np.random.default_rng(17); L = []; e = lambda Z, x, ad, s=1.0, y=None, ol=None: L.append((Z, x, ad, s, int(y or r.choice([-1, 1])), r.uniform(0, 6.28), ol))
    e(11.6, -5.9, 'gen', 1.0, 1); e(10.4, 5.7, 'yes', 1.0, 1); e(15.6, -9.2, 'yes', .8, -1)
    # çiçeklenecek çalılar (üç adım)
    for Z, x, c, s, ol in ((7.2, -2.45, 0, .82, 20.7), (9.6, 2.75, 2, .86, 20.7), (6.0, 2.35, 1, .70, 21.1), (10.6, -2.7, 2, .95, 21.1), (12.6, 3.1, 0, 1.0, 21.5), (13.6, -3.0, 1, 1.0, 21.5), (8.4, -4.6, 1, 1.0, 21.5), (11.4, 5.0, 1, .9, 21.1)): e(Z, x, f'c{c}', s, None, ol)
    for Z in np.arange(2.6, 18.5, .072):      # bahar otları: yol kıyısı + kır
        yan = r.choice([-1, 1]); x = yan * (1.55 + abs(r.normal(0, .22)) if r.random() < .48 else r.uniform(1.8, 2.4 + Z * .42)); g = float(gri(np.array([x]), np.array([Z]))[0])
        if r.random() < g: continue
        e(Z, x, ('u%d' % r.integers(2)) if r.random() < .16 and abs(x) > 1.9 else 'o%d' % r.integers(4), r.uniform(.75, 1.25))
    for Z in np.concatenate([np.arange(14.5, 50, .062), 50 * (120 / 50) ** np.linspace(0, 1, 230)]):  # kuru ot
        yan = r.choice([-1, 1]); x = yan * (1.62 + abs(r.normal(0, .25)) + .012 * Z if r.random() < .34 else r.uniform(1.9 + .02 * Z, 4.0 + (min(Z, 60) - 10) * .30)); g = float(gri(np.array([x]), np.array([Z]))[0])
        if r.random() > g: continue
        e(Z, x, 'k%d' % r.integers(3), r.uniform(.75, 1.3))
    for Z, x, i, s in ((5.2, -1.9, 0, .8), (8.9, 1.75, 0, .6), (12.0, -1.8, 0, .9), (18.4, 2.1, 1, .8), (24.5, -2.0, 1, .7), (31.0, 1.95, 1, 1.0), (33.6, -2.3, 1, .8), (38, 2.3, 1, 1), (45, -2.2, 1, 1)): e(Z, x, f's{i}', s)
    for Z, x, i, s in ((19.6, -3.3, 0, 1.0), (22.2, 3.6, 1, .9), (27.5, 3.9, 0, 1.0), (30.8, -2.9, 1, 1.05), (34.8, 2.9, 1, 1.15), (37.5, -5.2, 0, 1.2), (41, 5.5, 0, 1.2), (46, -3.4, 1, 1.2), (52, 3.6, 0, 1.3), (60, -4, 1, 1.4)): e(Z, x, f'kc{i}', s)
    # çıplak ağaçlar: düzensiz, çeşitli boy
    for Z, x, i, s in ((18.6, -7.0, 3, .95), (20.8, 5.2, 2, .86), (23.6, -5.0, 1, .84), (25.0, 9.5, 0, 1.0), (28.4, -10.0, 4, 1.0), (32.0, 4.3, 3, 1.0), (34.4, -3.35, 0, 1.0), (36.6, 4.0, 1, .95), (41.0, 5.4, 4, 1.02), (40.6, -8.6, 2, 1.1), (44.6, -4.0, 3, 1.25), (47.5, 11.6, 2, 1.1), (50.5, 6.6, 1, 1.0), (54, -9.4, 4, 1.1), (58, -15, 0, 1.15), (62, 10.8, 0, 1.0), (68, -7.0, 1, 1.0), (76, 15, 4, 1.2), (80, -12, 2, 1.1), (88, 9.0, 0, .95), (98, -10, 3, 1.5), (106, -17, 0, 1.1), (112, 10.4, 4, 1), (133, -12, 2, 1.1), (150, 11, 1, 1.0), (166, -13, 4, 1.1), (190, 14, 0, 1)): e(Z, x, f't{i}', s)
    for Z in (74, 88, 104, 122, 140, 160, 184, 208, 226):
        for q in (-1, 1):
            for j in range(int(1 + Z / 60)): e(Z + r.uniform(-6, 6), q * (20 + 17 * j + r.uniform(-2, 7) + Z * .03), 'koru', r.uniform(.8, 1.25))
    r = np.random.default_rng(44)          # yolun orta sırtı: dibinden çıkan küçük ot öbekleri
    for z0, n in ((5.1, 4), (6.5, 7), (7.9, 6), (9.7, 7), (11.6, 6), (13.6, 5)):
        for _ in range(n): u = r.normal(0, 1); e(z0 + .26 * u, r.normal(0, .075), 'o%d' % r.integers(4), .46 * r.uniform(.6, 1.15) * math.exp(-.22 * u * u))
    return sorted(L, key=lambda q: -q[0])

# ---------------------------------------------------------------- süzülen çiçek yaprakları (dünyada, metre)
_PK = None
def yapraklar(t):
    global _PK
    if _PK is None: _PK = [Par('petal', i, hx(c) * .76, np.clip(hx(c) * 1.05, 0, 1)) for c in PETAL_G for i in range(3)]
    if t > 26.4: return []
    out = []; zc, xc = kam_z(t), kam_x(t); it = lambda T: sum(g * 1.9 * (T - a - .8 * (1 - math.exp(-(T - a) / .8))) if a < T < a + s else (g * 1.9 * (s - .8) + g * .25 * (T - a - s) if T >= a + s else 0) for a, g, s in ANI)
    def biri(i, tb):
        T = t - tb
        if T <= 0 or T > 9: return
        r = np.random.default_rng(9100 + i); z0 = r.uniform(4.5, 15); x0 = r.uniform(-6.5, 4.5); y0 = r.uniform(1.6, 5.2); vy = r.uniform(.38, .72); f, w, w2 = r.uniform(0, 6.28), r.uniform(1.5, 2.6), r.uniform(2.6, 5); T_ = min(T, y0 / vy); s = .16 * math.sin(w * T_ + f)
        X = x0 + .42 * T_ + (it(tb + T_) - it(tb)) * r.uniform(.6, 1.2) + s; Y = max(0.0, y0 - vy * T_ + .05 * math.cos(2 * (w * T_ + f)) * min(1, (y0 - vy * T_) / .3 + .02)); Z = z0 - .10 * T_ - zc
        if Z < 1.6: return
        yer = T >= y0 / vy; al = min(1, T / .3) * (1 - ease((T - y0 / vy - 1.6) / 1.2)) * min(1, (Z - 1.6) / .8)
        if al <= .01: return
        p = FO / Z; b = .115 * r.uniform(.75, 1.25) * p; sx = 540 + (X + float(yolx(z0)) - xc) * p; sy = U0 + (HK - Y) * p
        if not (-40 < sx < 1120 and 100 < sy < 1960): return
        out.append((Yer(_PK[int(r.integers(9))], sx, sy, b, (r.uniform(-130, 130) * T_ + 57 * f) if not yer else 57 * f * .1, 1, .42 if yer else .30 + .70 * abs(math.cos(w2 * T_ + f)), al, 1, True), t))
    for i in range(0, 60): biri(i, 11.0 + i * .23)
    for a, n, b in ((19.3, 10, 1000), (22.35, 62, 2000)):
        for i in range(n): biri(b + i, a + 1.1 * ((i + .5) / n) ** 1.2)
    return out

def yagis(t): return ease((t - 25.8) / 1.0)
_HP = None
def halka_noktalari():
    r = np.random.default_rng(4); n = 9000; X = r.uniform(-1.3, 1.3, n); Z = r.uniform(26, 46, n); q = su_alan(X, Z) > .10; return X[q][:900], Z[q][:900], r.random(900), r.uniform(.8, 1.3, 900)
def halka_ciz(t):
    global _HP
    s = yagis(t)
    if s < .02: return []
    if _HP is None: _HP = halka_noktalari()
    out = []; zc, xc = kam_z(t), kam_x(t); h = _halka()
    for i, (X, Z, f, pr) in enumerate(zip(*_HP)):
        zr = Z - zc
        if not (2.9 < zr < 17) or f * 7919 % 1 > s * .55: continue
        u = (t / pr + f * 5) % 1.0
        if t - u * pr < 25.75: continue
        p = FO / zr; b = (.05 + .24 * ease_out(u, 2)) * p; out.append((Yer(h, 540 + (X + float(yolx(Z)) - xc) * p, U0 + HK * p, b, 0, 1, min(.62, HK / zr * .75), .46 * (1 - u) ** 1.3 * min(1, u * 8) * s, 1, True), t))
    return out

def goksel():
    """Gök: mavi + kümülüs; ufukta koyu kuşak; yolculukla başımızı kaplayan gri gök."""
    L = []; a = lambda s: 'p03_' + s; sab = (540, 560); buyu = lambda t: 1 + .0032 * (t - T0) + .05 * ease((t - 23.5) / 3.1)
    def an(dx=0.0, al=None, y0=0.0, s0=0.0, t0=0, t1=1):
        def f(t):
            e = ease((t - t0) / (t1 - t0)); z = buyu(t) * (1 - s0 * (1 - e)); return dict(dx=dx * (t - T0), dy=y0 * (1 - e), sx=z, sy=z, px=sab[0], py=sab[1], alpha=1 if al is None else e)
        return f
    L.append(kat(a('gok'), lambda tv: gok(tv, -60, 600, PG), (-60, -60, 1140, 700), 1.2, 1, anim=an(-1.0)))
    L.append(kat(a('gokgri'), lambda tv: gok(tv, -60, 600, PY), (-60, -60, 1140, 700), 1.2, 1, anim=an(0, 1, t0=23.7, t1=25.4)))
    def gecen(dx, yon):      # güneşli kümülüsler: yolculukla yaklaşıp başımızın üstünden/yandan çıkar, griye döner (hep opak)
        def f(t):
            e = ease((t - 23.5) / 2.0); z = buyu(t) * (1 + .55 * e); return None if e >= 1 else dict(dx=dx * (t - T0) + yon * 420 * e, dy=-330 * e, sx=z, sy=z, px=sab[0], py=sab[1], alpha=1)
        return f
    def yukselen(dx, s0, y0, t0, t1, x0=0):      # yağmur bulutları: ufuktaki kuşağın ardından büyüyerek yükselir (hep opak)
        def f(t):
            if t <= t0: return None
            u = min(1, (t - t0) / (t1 - t0)); e = ease_io(u, 1.7); z = buyu(t) * (1 - s0 * (1 - e)); return dict(dx=x0 + dx * (t - T0), dy=y0 * (1 - e), sx=z, sy=z, px=sab[0], py=sab[1], alpha=1)
        return f
    kararan = lambda t: (lambda e: (1 - .34 * e, 1 - .27 * e, 1 - .21 * e))(ease((t - 23.6) / 1.5))
    for i, (cx, tb, g, h, sd, n) in enumerate([(120, 300, 620, 300, 131, 34), (965, 236, 540, 250, 132, 30), (560, 60, 420, 110, 133, 18)]): K = bulut_kume(cx, tb, g, h, sd, n); L.append(kat(a(f'bulut{i}'), lambda tv, K=K, tb=tb, sd=sd: bulut(tv, K, tb, PG, sd), (cx - g * .75, tb - h * 1.35, cx + g * .75, tb + 14), 1.6, sd, anim=gecen(3.5 + i, (-1, 1, .15)[i]), ton=kararan))
    for i, (cx, tb, g, h, sd, n, P, t0) in enumerate([(700, 388, 1500, 190, 141, 36, BULG, 23.7), (250, 262, 1500, 270, 142, 36, FIRT, 24.0), (900, 92, 1500, 300, 143, 36, KUSAK, 24.4)]):
        K = kutle(cx, tb, g, h, sd); L.append(kat(a(f'firtina{i}'), lambda tv, K=K, tb=tb, sd=sd, P=P: yagmur_bulutu(tv, K, tb, P, sd, g), (cx - g * .75, tb - h * 1.35, cx + g * .75, tb + 70), 1.4, sd, anim=yukselen(-3 - i, (.45, .55, .6)[i], (190, 230, 260)[i], (23.6, 23.7, 23.85)[i], (25.3, 25.5, 25.7)[i], (0, 0, -260)[i])))
    def dolgu(tv): x, y = tv.XY(); M = ss(y + 14 * gur(x, 0 * x, 120, 21, 3), 345, 385); tv.doldur(np.broadcast_to(M, (tv.H, tv.W)).astype(np.float32), ramp(np.array([.16]), KUSAK['bulut'])[0])
    L.append(kat(a('kusakdolgu'), dolgu, (-60, 300, 1140, 700), 1.0, 8, anim=an()))
    for i, (cx, tb, g, h, sd, n, P) in enumerate([(240, 424, 1250, 215, 151, 38, FIRT), (900, 440, 1250, 235, 152, 36, KUSAK), (420, 456, 1500, 105, 154, 30, KUSAK)]): K = kutle(cx, tb, g, h, sd); L.append(kat(a(f'kusak{i}'), lambda tv, K=K, tb=tb, sd=sd, P=P: yagmur_bulutu(tv, K, tb, P, sd, g), (cx - g * .75, tb - h * 1.35, cx + g * .75, tb + 70), 1.6, sd, anim=an(-1.5 + i)))
    def pus(tv):
        x, y = tv.XY(); M = np.broadcast_to(ss(y + 10 * gur(x, 0 * x, 160, 3, 2), 392, 505), (tv.H, tv.W)).astype(np.float32); tv.doldur(M * .94, SIS)
        a = ss(gur(x + (y - 400) * .16, 0 * x + 0 * y, 62, 9, 3), -.05, .75) * ss(y, 400, 440) * (1 - ss(y, 470, 535)); tv.doldur(np.broadcast_to(a * .42, (tv.H, tv.W)).astype(np.float32), hx('#8494A0'))          # uzak yağmur perdesi (yumuşak)
    L.append(kat(a('pus'), pus, (-60, 380, 1140, 700), 1.2, 6))
    def pus2(tv): x, y = tv.XY(); M = ss(y + 26 * gur(x, y * 2.2, 200, 13, 3), 210, 505); tv.doldur(np.broadcast_to(M * .62, (tv.H, tv.W)).astype(np.float32), hx('#C3CBCA'))
    L.append(kat(a('pus2'), pus2, (-60, 150, 1140, 700), 1.0, 7, anim=an(0, 1, t0=24.2, t1=26.4)))
    L.append(kat(a('tepe1'), lambda tv: dag(tv, kenar_fn([(-120, 505), (60, 474), (230, 498), (420, 470), (600, 500), (800, 462), (980, 490), (1200, 470)]), 640, ['#8B9BA5', '#9AA8B0', '#AEB9BD'], '#B3BDBE', 2, 70, 22, .7), (-90, 440, 1170, 700), 1.5, 2, anim=an()))
    L.append(kat(a('tepe2'), lambda tv: orman(tv, kenar_fn([(-120, 520), (100, 510), (300, 524), (520, 508), (700, 522), (900, 504), (1200, 520)]), lambda x: 0 * x + 640, dict(PY, orman=[(0, '#6B7C7F'), (.4, '#7B8B8C'), (.7, '#909D9A'), (1, '#A6B0A9')], pus='#B3BDBE'), 7, 14, 5, pus=.5, cam=.5), (-90, 490, 1170, 700), 1.7, 5, anim=an())); return L

def plan():
    TX = [mipler(zemin_boya(*s)) for s in SEV]; D = kartlar(); Y = yerlesim(); WB = np.zeros((FH, FW), np.float32)
    YX = np.array([float(yolx(q[0])) for q in Y]); YH = np.array([float(yukselti(q[0])) for q in Y])
    def ruzgar(t, f): r = esinti(t, ANI); return .55 * math.sin(t * 1.5 + f) + .25 * math.sin(t * 2.6 + f * 1.7) + 1.5 * (r - .3), r
    def zemin(F, t, cam):
        zc, xc = kam_z(t), kam_x(t); ys, zr, dz, ka, _ = satirlar(zc); v = (kam_z(t + .02) - kam_z(t - .02)) / .04; dz = dz + max(0, v - 1) / 30 * .32; WB[:] = 0        # hızlanınca derinlikte yumuşar (hareket izi)
        k_ = cv2.GaussianBlur(cv2.resize(F[:600], (54, 60), interpolation=cv2.INTER_AREA), (0, 0), sigmaX=2.6, sigmaY=1.3); mu = k_[4:50].mean((0, 1)); YS = cv2.resize(((mu + (k_ - mu) * 1.05) * np.float32([.86, .91, .94])).astype(np.float32), (FW, 600), interpolation=cv2.INTER_CUBIC)      # suda göğün sakin, iki yakın tonlu aksi
        _zemin(F, YS, WB, ys, zr, dz, ka, zc, yolx(zr + zc) - xc, TX[0][0], TX[0][1], TX[1][0], TX[1][1], TX[2][0], TX[2][1], SIS.astype(np.float64), sis_k(zr), np.ones(3), t, .35 + .9 * esinti(t, ANI))
    def kart(F, t, cam):
        zc, xc = kam_z(t), kam_x(t); G = []; tepe = satirlar(zc)[4]
        for i, q in enumerate(Y):
            zr = q[0] - zc
            if zr < 1.35 or zr > 245: continue
            p = FO / zr; sx = 540 + (YX[i] + q[1] - xc) * p; sy = U0 + (HK - YH[i]) * p + .02 * p
            if sx < -700 * max(1, p / 100) or sx > 1080 + 700 * max(1, p / 100): continue
            G.append((q, zr, p, sx, sy, i))
        for z0, z1, Z, x, ad, b_, yon in AKIS:          # sudaki akisler: her su kendi ağacının gövdesini ve ana dallarını gösterir
            zr = Z - zc
            if zr < 3.2 or z0 - zc < 1.8 or zr > 30: continue
            p = FO / zr; k, b = D[ad]; kart_bas(F, k, 540 + (float(yolx(z0)) + x - xc) * p, U0 + HK * p + .02 * p, p * b_, t, 0, yon, .24 * float(ss(30 - zr, 0, 6)), .34 + float(sis_k(zr)) * .5, sis=np.float32([.42, .48, .53]), boy=b, WB=WB, ton=(.92, .95, .97), bula=2.7, ys=(U0 + HK * FO / (z1 - zc), U0 + HK * FO / max(1.5, z0 - zc)))
        for q, zr, p, sx, sy, _ in G:
            k, b = D[q[2]]; s, r = ruzgar(t, q[5] * .25 + sx * .002); ad = q[2]; g = float(sis_k(zr)); al = float(ss(zr, 1.35, 2.3)); T = ad[0]
            if T == 't': sal, his = 5.5 * s, .35 + .5 * r
            elif ad == 'koru': sal, his = 4 * s, 0
            elif T == 's': sal = his = 0
            elif T in 'gy': sal, his = 6 * s, .5 + 1.1 * r
            elif T == 'c': sal, his = 3.0 * s, .4 + .7 * r
            else: sal, his = b * .13 * s, .25 + .5 * r
            kart_bas(F, k, sx, sy, p * q[3], t, r, q[4], al, g, sal=sal, his=his if p > 20 else 0, boy=b, faz=q[5])
            if T == 'c' and q[6] is not None:
                for j in range(2):
                    u = (t - q[6] - .13 * j) / .35
                    if u <= 0: continue
                    kart_bas(F, D[f'{ad}f{j}'][0], sx, sy + (-b / 100 * .42) * p * q[3] * (1 - (.55 + .45 * overshoot(u))), p * q[3] * (.55 + .45 * overshoot(u)), t, r, q[4], al * ease(u * 1.6), g, sal=sal, his=his, boy=b, faz=q[5])
    L = goksel() + [('cizim', zemin), ('parcacik', halka_ciz), ('cizim', kart), ('parcacik', yapraklar), ('cizim', yagmur(yagis, '#E6EDEF', .10, 3)), ('cizim', yagmur(lambda t: .8 * yagis(t), '#E6EDEF', .10, 9))]
    return Plan('p03', T0, T1, L, Kamera(lambda t: (540, 960, 1.0)))

OLAYLAR = [(18.0, 'kesme: güneşli, çiçekli kısa yol'), (20.7, 'çalılar üç adımda çiçeklenir (20.7/21.1/21.5)'), (22.3, 'ılık esinti: otlar dalgalanır, yapraklar kıvrılır'), (23.5, 'yolculuk: çiçekli bölümden gri yola'), (25.8, 'yağmur ve birikintilerde halkalar')]
SES_OLAYLARI = [(20.7, 'filiz', -11.9, 0.5), (22.3, 'ruzgar_esinti', -8.1, 2.4), (22.4, 'yaprak_hisirti', -11.4, 1.8), (23.5, 'gecis', -11.6, 2.8)]
SES_ORTAM = [(17.9, 26.6, 'ruzgar_esinti', -13.0, 0.35, {'gir': 0.25, 'cik': 1.2}), (17.9, 26.0, 'yaprak_hisirti', -15.5, 0.3, {'gir': 0.35, 'cik': 1.2}), (25.8, 27.3, 'yagmur_ortam', -9.5, 1.0)]
