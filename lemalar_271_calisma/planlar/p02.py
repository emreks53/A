# Plan 2 (ses 9,9 – 18,0) · "o güzel süslü çarşafı (elbisesi) içinde, gayet çirkin, sarhoş, sersem bir yüz gördüm."
# Gençlik ağacına yakın plan: çiçekten elbise soyulur; altından hasta, çürük, çarpık bir gövde çıkar ve yalpalar.
import sys, os, copy; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from doga import *; from kat import *; from parca import *; from parca import _kume
from doga import _yer; from numba import njit
from functools import partial as _pt   # HAM KAZANC: bu plan kendi genliklerini kurar
import kat as _k
agac_warp, cayir_warp, su_warp, govde_warp = (_pt(getattr(_k, q), kz=1.25) for q in ('agac_warp', 'cayir_warp', 'su_warp', 'govde_warp'))
T0, T1 = 9.9, 18.0
P = IKLIM['gunes']; X0, Y0, S = 540, 1330, 2.0; KOK = (X0, Y0)
ANI = ((11.1, .85, 2.1), (13.45, 1.25, 1.9))
TS = 13.5                                     # örtünün savrulmaya başladığı an
# ---------------------------------------------------------------- HASTA AĞAÇ paletleri
HK = [(0, '#150D18'), (.18, '#33222F'), (.36, '#54403F'), (.54, '#746349'), (.72, '#978B5C'), (.88, '#BDB581'), (1, '#DDD8AC')]
HM = [(0, '#1A0F1C'), (.25, '#452A40'), (.5, '#6D4A55'), (.75, '#957365'), (1, '#C6A98A')]         # mor-kahve ur
ODUN = [(0, '#2A1719'), (.3, '#5E3D2F'), (.6, '#9A7650'), (.85, '#C9AE7C'), (1, '#E6D6A8')]
OLU = [(0, '#22130F'), (.3, '#4E2F20'), (.6, '#80572F'), (.85, '#AA824C'), (1, '#CDAE78')]
MAN = [(0, '#37262B'), (.3, '#6E564B'), (.55, '#A08A68'), (.8, '#CFC29A'), (1, '#F0EACB')]
rp = lambda v, R: ramp(np.atleast_1d(np.asarray(v, float)), R)

def burgu(tv, Q, w, tur, kol, seed, R=HK, kal=.25, faz=0.0):
    """Gövdeye sarılan burulmuş kabuk kirişleri (yalnız öne gelen kısımlar)."""
    n = len(Q); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(0, 1, n); rng = np.random.default_rng(seed); J = []
    for j in range(kol):
        ph = 6.2832 * j / kol + tur * 6.2832 * t + faz + .35 * gur(t * 8, 0 * t + j * 5, 1.0, seed, 2); on = np.cos(ph) > -.05
        for g in np.split(np.arange(n), np.flatnonzero(np.diff(on.astype(int))) + 1):
            if on[g[0]] and len(g) > n * .05: J.append((np.cos(ph[g]).max() + rng.uniform(0, .5), g, ph))
    for i, (_, g, ph) in enumerate(sorted(J, key=lambda a: a[0])):
        q = np.sin(ph[g]) * .90; C = Q[g] + N[g] * (q * w[g])[:, None]; m = max(3, len(g) // 14); k = np.linspace(0, len(g) - 1, m).astype(int); w_ = float(w[g].mean()) * kal * rng.uniform(.7, 1.35)
        dal(tv, C[k], w_, w_ * rng.uniform(.06, .16), R, seed + 200 + i, purtuk=.12, bas=.12, us=2.4)

def ur(tv, cx, cy, rx, ry, seed=0, R=HK, yumru=4, golge=True, egik=0.0):
    """Ur: üstü boğum boğum, kıvrım kabuklu hacimli şişlik."""
    rng = np.random.default_rng(seed); th = np.linspace(0, 6.2832, 90); q = 1 + .24 * gur(np.cos(th) * 1.9 + seed, np.sin(th) * 1.9, 1.0, seed, 2); c, s = math.cos(egik), math.sin(egik)
    if golge: tv.dab('leke', [cx - rx * .16, cx - rx * .10], [cy + ry * .30, cy + ry * .16], [rx * 2.7, rx * 2.35], [ry * 2.35, ry * 2.2], egik, renk=rp(.02, HK), al=[.45, .6], atop=True)
    f = lambda a, b: (cx + a * c - b * s, cy + a * s + b * c); M = tv.poli(np.stack(f(rx * q * np.cos(th), ry * q * np.sin(th)), 1)); tv.doldur(M, rp(.16, R)[0])
    e = max(2.2, .085 * (rx * ry) ** .5); n = int(6.0 * math.pi * rx * ry / (e * e * 4.2)); ro = np.sqrt(rng.uniform(0, 1.05, n)); a = rng.uniform(0, 6.2832, n); nx, ny = ro * np.cos(a), ro * np.sin(a); nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); x, y = f(rx * nx, ry * ny)
    nn = gur(x, y, (rx * ry) ** .5 * .42, seed + 4, 2); li = nx * ISIK[0] + ny * ISIK[1] + nz * ISIK[2]; v = np.clip(.18 + .56 * li + .36 * nn, .01, .98); o = np.argsort(v + rng.uniform(-.16, .16, n)); th_ = a + 1.57 + 1.3 * nn + egik + rng.normal(0, .22, n)
    tv.dab('yassi', x[o], y[o], (e * rng.uniform(2.6, 5.2, n))[o], e * rng.uniform(.8, 1.25, n), th_[o], renk=rp(v[o], R) + rng.normal(0, .016, (n, 3)), kil=.13, maske=M)
    m = int(n * .07); i = rng.integers(0, n, m); tv.dab('yassi', x[i], y[i], e * rng.uniform(3, 7, m), e * .32, th_[i], renk=rp(np.full(m, .03), R), al=.8, maske=M)       # çatlak
    for j in range(yumru):
        a_ = rng.uniform(0, 6.28); r_ = rng.uniform(.25, .72); g_ = rng.uniform(.20, .36); ur(tv, *f(rx * r_ * math.cos(a_), ry * r_ * math.sin(a_)), rx * g_, ry * g_ * rng.uniform(.8, 1.15), seed * 7 + j + 1, R, 0, True, rng.uniform(-.6, .6))
    i = np.where((li > .80) & (ro < .97))[0]
    if len(i): i = rng.choice(i, max(1, len(i) // 5)); tv.dab('kuru', x[i], y[i], e * rng.uniform(2.5, 5, len(i)), e * .7, th_[i], renk=rp(rng.uniform(.85, .98, len(i)), R), al=.75, maske=M)

def yirtik(C, genlik=7, seed=0, n=220):
    """Yırtık, köşeli kenar: çokgen + pürüz (yumuşak halka değil)."""
    C = np.asarray(C, float); C = np.vstack([C, C[:1]]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; t = np.linspace(0, L[-1], n, endpoint=False); K = np.stack([np.interp(t, L, C[:, 0]), np.interp(t, L, C[:, 1])], 1); K[:, 0] += genlik * gur(t, 0 * t, 13, seed, 2); K[:, 1] += genlik * 1.7 * gur(t, 0 * t + 40, 10, seed + 3, 2); return K
def _kenar_bilgi(K):
    T = np.roll(K, -2, 0) - np.roll(K, 2, 0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([T[:, 1], -T[:, 0]], 1); N *= np.sign(((K - K.mean(0)) * N).sum(1).mean()); return T, N
def sizinti(tv, K, n, g, rng, ust=False):
    dip = K[np.argsort(-K[:, 1])[:len(K) // 3]]
    for j in range(n):
        p = dip[rng.integers(0, len(dip))]; L = g * rng.uniform(.4, 1.2); m = 10; q = np.linspace(0, 1, m); yy = p[1] - 6 + q * L; xx = p[0] + 5 * np.sin(q * 4 + rng.uniform(0, 6)) + rng.uniform(-5, 5); ww = rng.uniform(8, 17) * (1 - .75 * q)
        tv.dab('yassi', xx, yy, L / m * 2.8, ww, 1.57 + rng.normal(0, .06, m), renk='#160C15', al=.62, atop=True); tv.dab('yassi', xx[1:6] + ww[1:6] * .20, yy[1:6], L / m * 1.6, 1.8, 1.57, renk='#A79C78', al=.40, atop=True)
def ic_isik(tv, M, dx, dy, yum):      # girintide ışık alan (sol alt) duvar
    L_ = np.roll(np.roll(M, int(dx * tv.o), 1), -int(dy * tv.o), 0); return cv2.GaussianBlur(np.clip(M - L_, 0, 1), (0, 0), yum * tv.o) * M
def oku(tv, G, X, Y): return G[np.clip(((Y - tv.y0) * tv.o).astype(int), 0, tv.H - 1), np.clip(((X - tv.x0) * tv.o).astype(int), 0, tv.W - 1)]
def oyuk(tv, C, seed=0, damla=5, kopru=()):
    """Çürüyüp göçmüş oyuk: kırık kabuk kenarı, kapkara iç, çürük lifler, içeri sarkan kıymıklar."""
    rng = np.random.default_rng(seed); K = yirtik(C, 7, seed); T, N = _kenar_bilgi(K); g = np.ptp(K, axis=0); sizinti(tv, K, damla, g[1] * .8, rng)
    n = 520; i = rng.integers(0, len(K), n); d = np.abs(rng.normal(0, 15, n)); li = -(N[i] @ ISIK[:2]); v = np.clip(.30 + .30 * li - .010 * d + rng.normal(0, .13, n), .03, .92); o = np.argsort(d)[::-1]      # kabuk levhalarının kırık uçları
    tv.dab('yassi', (K[i, 0] + N[i, 0] * d)[o], (K[i, 1] + N[i, 1] * d)[o], rng.uniform(16, 40, n), rng.uniform(4, 9, n), 1.45 + rng.normal(0, .28, n), renk=rp(v[o], HK), kil=.15, al=.95)
    M = tv.poli(K); tv.doldur(M, hx('#0B060D')); sol = ic_isik(tv, M, 15, 11, 3.0); tv.doldur(np.clip(sol, 0, 1) * .7, hx('#4A2A28'))
    n = int(g[0] * g[1] / 22); X = rng.uniform(K[:, 0].min(), K[:, 0].max(), n); Y = rng.uniform(K[:, 1].min(), K[:, 1].max(), n); v = np.clip(-.03 + .50 * oku(tv, sol, X, Y) + rng.normal(0, .035, n), 0, 1); tv.dab('yassi', X, Y, rng.uniform(14, 40, n), rng.uniform(2, 5.5, n), 1.5 + rng.normal(0, .2, n), renk=rp(v, [(0, '#0B060D')] + ODUN[1:]), al=.8, maske=M, kil=.15)
    for q in rng.choice(len(K), 20, replace=False):      # içeri uzanan kıymıklar
        if abs(N[q, 1]) < .35: continue
        L = rng.uniform(14, 52); w = rng.uniform(2.5, 6); u = K[q] - N[q] * -3; uc = u + np.array([rng.normal(0, 7), -np.sign(N[q, 1]) * L]); m = tv.poli(np.array([u + (-w, 0), uc, u + (w, 0)])); v = rng.uniform(.16, .50); tv.doldur(m, rp(v, ODUN)[0]); tv.dab('kuru', *((u + uc) / 2 + (w * .25, 0)), L, w * .4, 1.57, renk=rp(v + .25, ODUN), maske=m, al=.8)
    i = np.flatnonzero((N @ ISIK[:2] < -.25) & (gur(np.arange(len(K)), 0 * T[:, 0], 9, seed + 8, 2) > -.1)); tv.dab('kuru', K[i, 0] + N[i, 0] * 3, K[i, 1] + N[i, 1] * 3, rng.uniform(12, 24, len(i)), 4, np.arctan2(T[i, 1], T[i, 0]), renk=rp(rng.uniform(.72, .95, len(i)), HK), al=.85)
    for C2, w in kopru: tv.dab('leke', C2[1][0] - 6, C2[1][1] + 14, 70, 26, .2, renk='#0B060D', al=.6); dal(tv, C2, w, w * .7, HK, seed + 5, purtuk=.2)
def curuk(tv, C, seed=0, damla=3, nk=260, tav=.95):
    """Kabuğu dökülmüş, küp küp çatlayan çürük odun yarası."""
    rng = np.random.default_rng(seed); K = yirtik(C, 8, seed); T, N = _kenar_bilgi(K); g = np.ptp(K, axis=0); mn = K.min(0); sizinti(tv, K, damla, g[1] * .7, rng); R = [(0, '#1C0F17'), (.3, '#4A2A2E'), (.55, '#75493F'), (.8, '#9E7759'), (1, '#CDB088')]; M = tv.poli(K); tv.doldur(M, rp(.25, R)[0]); go = np.clip(M - np.roll(np.roll(M, -int(13 * tv.o), 1), int(12 * tv.o), 0), 0, 1); go = cv2.GaussianBlur(go, (0, 0), 2.5 * tv.o) * M
    n = int(g[0] * g[1] / 10); X = mn[0] + rng.uniform(0, g[0], n); Y = mn[1] + rng.uniform(0, g[1], n); hx_ = np.floor((X + 20 * gur(X, Y, 60, seed, 3)) / 15); hy = np.floor((Y + 34 * gur(X, Y, 46, seed + 2, 2) + 29 * np.sin(hx_ * 2.4)) / 54); bl = gur(hx_ * 3.7, hy * 5.1, 1.0, seed + 4, 1); v = np.clip(.44 + .11 * bl + .20 * gur(X, Y / 3, 9, seed + 6, 2) - .50 * oku(tv, go, X, Y) + rng.normal(0, .05, n), .02, .95)
    tv.dab('yassi', X, Y, rng.uniform(9, 20, n), rng.uniform(3, 5.5, n), 1.53 + rng.normal(0, .10, n), renk=rp(v, R), maske=M, kil=.12)
    fx = (X + 20 * gur(X, Y, 60, seed, 3)) / 15 % 1; fy = (Y + 34 * gur(X, Y, 46, seed + 2, 2) + 29 * np.sin(hx_ * 2.4)) / 54 % 1; c = gur(X, Y, 30, seed + 9, 2) > .0; a = (fx < .10) & c; b = (fy < .045) & (gur(X, Y, 24, seed + 12, 2) > .05); tv.dab('yassi', X[a], Y[a], 13, 2.6, 1.55, renk='#170B12', maske=M, al=.85); tv.dab('yassi', X[b], Y[b], 11, 2.6, rng.normal(0, .15, b.sum()), renk='#170B12', maske=M, al=.85)
    n = nk; i = rng.integers(0, len(K), n); li = -(N[i] @ ISIK[:2]); d = np.abs(rng.normal(0, 7, n)); v = np.clip(.40 + .34 * li + rng.normal(0, .12, n), .03, tav); tv.dab('yassi', K[i, 0] + N[i, 0] * d, K[i, 1] + N[i, 1] * d, rng.uniform(12, 28, n), rng.uniform(4, 8, n), 1.5 + rng.normal(0, .3, n), renk=rp(v, HK), kil=.14)

def kirik(tv, p, aci, w, seed=0, boy=1.5):
    """Kopmuş dal ucu: çürük öz ve kıymık kıymık odun."""
    rng = np.random.default_rng(seed); d = np.array([math.cos(aci), math.sin(aci)]); n_ = np.array([-d[1], d[0]]); m = 13; egim = rng.choice([-1, 1]); J = []
    for i in range(m): u = (i + .5) / m * 2 - 1; J.append((u, w * boy * (.45 + .55 * (.5 + .5 * egim * u)) * rng.uniform(.35, 1.1)))
    for tur in (0, 1):
        for i in rng.permutation(m):
            u, L = J[i]; L = L * (1 if tur == 0 else .62); a = np.asarray(p) + n_ * u * w * .92 - d * w * .55; g = w * rng.uniform(.12, .22); uc = a + d * (L + w * .5) + n_ * rng.normal(0, w * .10); v = np.clip(.40 + .34 * float(n_ @ ISIK[:2]) * u + rng.normal(0, .12) + .12 * tur, .1, .95)
            M = tv.poli(np.array([a - n_ * g, a + d * L * .5 - n_ * g * .8, uc, a + d * L * .45 + n_ * g * .9, a + n_ * g])); tv.doldur(M, rp(v, ODUN)[0]); tv.dab('yassi', *(a + d * L * .4 + n_ * g * .3), L, g * .5, aci, renk=rp(v - .3, ODUN), maske=M, al=.8); tv.dab('kuru', *(a + d * L * .5 - n_ * g * .3), L * .9, g * .4, aci, renk=rp(v + .22, ODUN), maske=M, al=.8)

def sarkik_serit(tv, C, w, seed=0, kiv=1, alfa=None):
    """Soyulup sarkan kabuk şeridi: iç yüzü solgun, ucu kıvrık. alfa: gölgenin düşebileceği yüzey (gövde boyası)."""
    rng = np.random.default_rng(seed); Q = egri(C, 70); t = np.linspace(0, 1, 70); W = w * (.55 + .55 * np.sin(np.pi * np.clip(t * 1.05, 0, 1)) ** .7) * (1 - .45 * t) * (1 + .45 * gur(t * 16, 0 * t, 1.0, seed, 3)); W[-6:] *= np.linspace(1, .25, 6); cok, T, N = serit(Q, W)
    M = tv.poli(cok); G = cv2.GaussianBlur(tv.poli(cok + (-11, 9)), (0, 0), 3 * tv.o); tv.doldur(G * (1 - M) * (tv.A if alfa is None else alfa(tv)), hx('#140B14'), .45); tv.doldur(M, rp(.35, ODUN)[0]); n = 260; i = rng.integers(0, 70, n); q = rng.uniform(-1, 1, n)
    donus = np.sin(t[i] * 4.2 * kiv + seed); v = np.clip(.52 + .26 * donus + .22 * q * np.sign(N[i, 0] + 1e-6) + rng.normal(0, .07, n), .05, .97); o = np.argsort(v + rng.uniform(-.2, .2, n)); tv.dab('yassi', (Q[i, 0] + N[i, 0] * q * W[i])[o], (Q[i, 1] + N[i, 1] * q * W[i])[o], w * rng.uniform(.9, 2.2, n), w * .24, np.arctan2(T[i, 1], T[i, 0])[o] + rng.normal(0, .06, n), renk=rp(v[o], ODUN), kil=.12, maske=M)
    sg = np.where(N[:, 0] < 0, 1, -1); tv.dab('yassi', Q[::3, 0] + N[::3, 0] * W[::3] * .92 * sg[::3], Q[::3, 1] + N[::3, 1] * W[::3] * .92 * sg[::3], w * 1.3, w * .30, np.arctan2(T[::3, 1], T[::3, 0]), renk=rp(np.full(24, .10), HK), maske=M)

def mantar(tv, x, y, g, h, yon=1, seed=0):
    """Raf mantarı: solgun, kuşaklı; altı gölgeli."""
    rng = np.random.default_rng(seed); u = np.linspace(0, math.pi, 40); ust = np.stack([x + yon * g * (.42 - .62 * np.cos(u)), y - h * np.sin(u) ** .8 * (1 + .06 * gur(u * 2, 0 * u, 1, seed, 2))], 1); alt = np.stack([x + yon * g * (.42 - .62 * np.cos(u)), y + h * .34 * np.sin(u) ** .7], 1)[::-1]; tv.dab('leke', x + yon * g * .30, y + h * .55, g * 1.25, h * 1.0, 0, renk='#120A12', al=.55, atop=True)
    M = tv.poli(np.vstack([ust, alt])); tv.doldur(M, rp(.3, MAN)[0]); n = 170; r = rng.uniform(.02, 1, n); a = rng.uniform(0, math.pi, n); X = x + yon * g * (.10 + (.32 - .62 * np.cos(a)) * r); Y = y - h * np.sin(a) ** .8 * r; v = np.clip(.18 + .62 * r ** 1.5 + .10 * np.sin(r * 21) + .10 * (-np.cos(a) * yon) + rng.normal(0, .05, n), 0, 1); o = np.argsort(r)
    tv.dab('yassi', X[o], Y[o], g * rng.uniform(.18, .34, n), h * .16, (yon * (a - 1.57) * .75)[o], renk=rp(v[o], MAN), kil=.09, maske=M); X = rng.uniform(x - g * .2, x + g * 1.1, 50) if yon > 0 else rng.uniform(x - g * 1.1, x + g * .2, 50); tv.dab('yassi', X, y + h * rng.uniform(.08, .36, 50), g * .22, h * .13, 0, renk=rp(rng.uniform(.10, .34, 50), MAN), kil=.08, maske=M)

def yarik(tv, C, w, seed=0, al=.95):
    """İnce, eğri kabuk yarığı: koyu iç, ışık alan sağ dudak."""
    Q = egri(C, 90); t = np.linspace(0, 1, 90); W = w * np.sin(np.pi * t) ** .6 * (1 + .55 * gur(t * 13, 0 * t, 1.0, seed, 3)) + .4; Q = Q + np.stack([w * .9 * gur(t * 9, 0 * t + 7, 1.0, seed + 1, 3), 0 * t], 1); cok, T, N = serit(Q, W); sg = np.where(N[:, 0] > 0, 1, -1)[:, None]; th = np.arctan2(T[:, 1], T[:, 0])
    K = Q + N * sg * (W[:, None] + 1.8); i = np.arange(4, 86, 3); tv.dab('kuru', K[i, 0], K[i, 1], 15, 4.0, th[i], renk=rp(np.random.default_rng(seed).uniform(.66, .92, len(i)), HK), al=.85, atop=True); M = tv.poli(cok); tv.doldur(M * np.minimum(1, tv.A), hx('#140B12'), al)
def catlak(tv, C, w, seed=0):
    """Gövde boyunca açılmış eğri çürük çatlağı: içi çürük odun, yalnız dar bir derinlik karanlık."""
    n = 26; Q = egri(C, n); t = np.linspace(0, 1, n); W = w * (.16 + .84 * np.sin(np.pi * np.clip(t, .02, .98)) ** .8) * (1 + .30 * gur(t * 7, 0 * t, 1.0, seed, 2)); cok, _, _ = serit(Q, W); curuk(tv, cok, seed, 0, 170, .56)
    yarik(tv, [q + np.array([-.30 * w, 0]) for q in egri(C, 9)[1:8]], w * .24, seed + 4)
def raf(tv, x, y, g, h, yon=1, seed=0):
    """Gövde kenarına yandan tutunmuş raf mantarı: kambur üst, kuşaklı, açık dudak, koyu alt yüz."""
    r = np.random.default_rng(seed); u = np.linspace(0, 1, 40); b = 1 + .07 * gur(u * 5, 0 * u, 1.0, seed, 2); eg = .10 * h * u; us = y - h * (1 - u ** 2.1) ** .62 * b + eg; du = y + .16 * h * np.sqrt(np.clip(1 - u * u, 0, 1)) + eg; al_ = du + .44 * h * (1 - u) ** .75 * (u > .0); X = x + yon * g * u; ic = x - yon * g * .22
    tv.dab('yassi', x - yon * g * r.uniform(-.1, .45, 14), y + h * r.uniform(.25, .75, 14), g * .5, h * .2, -yon * .3, renk='#1A1016', al=.55, atop=True)
    A = tv.poli(np.vstack([[(ic, y - h * .1)], np.stack([X, du], 1), np.stack([X, al_], 1)[::-1], [(ic, y + h * .55)]])); tv.doldur(A, rp(.05, MAN)[0]); n = 60; q = r.uniform(0, .95, n); tv.dab('yassi', x + yon * g * q, y + h * (.18 + .5 * r.uniform(0, 1, n) * (1 - q)), g * .20, h * .10, -yon * .35, renk=rp(r.uniform(.02, .24, n), MAN), maske=A, kil=.1)
    M = tv.poli(np.vstack([[(ic, y - h * .72)], np.stack([X, us], 1), np.stack([X, du], 1)[::-1], [(ic, y + h * .1)]])); tv.doldur(M, rp(.32, MAN)[0]); n = 240; q = r.uniform(-.2, 1, n); k = r.uniform(0, 1, n); ku = np.clip(q, 0, 1); ut = y - h * (1 - ku ** 2.1) ** .62; Y = ut + (y + .16 * h - ut) * k; ro = np.hypot(ku, .55 * k); v = np.clip(.26 + .42 * ro + .09 * np.sin(ro * 17 + seed) - .26 * k ** 2 + .10 * yon * (ku - .5) - .30 * np.clip(.12 - q, 0, .3) / .3 + r.normal(0, .028, n), .04, .95); o = np.argsort(ro)
    tv.dab('yassi', (x + yon * g * q)[o], Y[o], (g * r.uniform(.16, .34, n))[o], h * .15, (yon * (.15 + .9 * ku * (1 - k)))[o], renk=rp(v[o], MAN), kil=.10, maske=M); i = np.arange(6, 39, 3); tv.dab('kuru', X[i], du[i] - 1.5, g * .16, h * .13, 0, renk=rp(r.uniform(.78, .97, len(i)), MAN), al=.8, maske=M)
    tv.dab('yassi', x - yon * g * r.uniform(.16, .26, 8), y - h * r.uniform(-.2, .8, 8), h * .34, g * .09, 1.57 + r.normal(0, .35, 8), renk=rp(r.uniform(.03, .3, 8), HK), al=.9)      # kabukla birleştiği koyu dip

def olu(tv, K, seed=0):
    """Dala yapışıp kalmış, büzüşmüş ölü çiçekler. K: [(x,y,r)]"""
    rng = np.random.default_rng(seed)
    for x, y, r in K:
        n = int(rng.integers(5, 12)); a = rng.uniform(0, 6.28, n); q = r * np.sqrt(rng.uniform(0, 1, n)); X, Y = x + q * np.cos(a) * 1.1, y + q * np.sin(a) * .8 + r * .25; v = np.clip(.42 + .36 * (np.cos(a) * .56 - np.sin(a) * .62) * q / r + rng.normal(0, .09, n), .06, .9); o = np.argsort(v); b = r * rng.uniform(.65, 1.15, n)
        tv.dab('petal', X, Y + b * .3, b * .95, b * .5, 1.57 + rng.normal(0, .45, n), c0=rp(v - .28, OLU), c1=rp(v, OLU)); tv.dab('cicek', X[o], Y[o], b[o], b[o] * rng.uniform(.45, .8, n), rng.uniform(0, 6.28, n), c0=rp(v[o] - .26, OLU), c1=rp(v[o] + .14, OLU))

def surgun(tv, p, aci, boy, en, der, seed, R=HK, cic=.55, dus=.30):
    """Çarpık ince dal dizisi: her boğumda yön değiştirir, ucu çoğu yerde sarkar; ölü çiçekler tutunur."""
    rng = np.random.default_rng(seed); p = np.asarray(p, float); C = [p]; a = aci; yan = []
    for i in range(4):
        a += rng.uniform(-.40, .40) + dus * math.cos(a) * (i > 0) * .6; q = C[-1] + boy * rng.uniform(.18, .34) * np.array([math.cos(a), math.sin(a)]); C.append(q)
        if der and i in (1, 2) and rng.random() < .8: yan.append((q, a + rng.choice([-1, 1]) * rng.uniform(.6, 1.25)))
    for j, (q, b) in enumerate(yan): surgun(tv, q, b, boy * rng.uniform(.45, .75), en * .55, der - 1, seed * 3 + j + 1, R, cic, dus)
    dal(tv, C, en, en * rng.uniform(.12, .4), R, seed, purtuk=.16, us=.9)
    olu(tv, [(*(np.array(q) + rng.normal(0, en, 2)), rng.uniform(9, 19)) for q in C[2:] if rng.random() < cic], seed)

GOV = [(540, 1352), (508, 1232), (560, 1112), (528, 985), (474, 868), (502, 752), (592, 668), (640, 566), (612, 462)]
KOLA = [(560, 700), (664, 640), (756, 622), (846, 648), (918, 712), (962, 800)]
KOLB = [(504, 806), (440, 768), (376, 768), (326, 808)]            # kırık, aşağı sarkmış
KOLC = [(512, 742), (462, 664), (438, 574), (384, 498), (352, 420)]
KOLD = [(630, 590), (680, 506), (704, 424), (752, 350)]
def hasta(tv):
    """Bütün hasta ağaç (sarkan parçalar hariç): çürük, kuru, eğri; ur ve oyuklar bir yüz düzeni kurmaz."""
    x_, y_ = tv.XY(); M = np.broadcast_to(1 - ss(y_ + 4 * np.sin(x_ / 11.) - (Y0 + 16), -2, 2), (tv.H, tv.W)).astype(np.float32)
    ark = lambda x, y: np.full(np.shape(x), .82)
    # arkadaki kuru dallar
    dal(tv, KOLC, 30, 5, HK, 3, purtuk=.16, us=.75, karart=ark); burgu(tv, egri(KOLC, 120), np.linspace(27, 8, 120), .9, 3, 31); surgun(tv, (400, 520), 3.5, 170, 9, 1, 5); surgun(tv, (442, 590), -1.0, 150, 9, 1, 6); surgun(tv, (354, 424), -1.9, 80, 5, 0, 7)
    dal(tv, KOLD, 26, 5, HK, 4, purtuk=.16, us=.75, karart=ark); surgun(tv, (694, 456), -.4, 150, 8, 1, 8); surgun(tv, (750, 354), -1.0, 90, 5, 0, 9)
    # sağ ağır kol (sarkık)
    Q, w = dal(tv, KOLA, 50, 8, HK, 5, purtuk=.15, us=.8); burgu(tv, Q, w, 1.2, 3, 32); surgun(tv, (838, 646), -.7, 190, 10, 1, 10); surgun(tv, (914, 708), .1, 150, 8, 1, 11); surgun(tv, (742, 626), -1.2, 150, 9, 1, 12, dus=.1); surgun(tv, (960, 792), 1.3, 110, 6, 1, 13, dus=.1)
    ur(tv, 776, 634, 38, 31, 61, HK, 3)
    # sol kırık kol (sarkık)
    kirik(tv, (328, 806), math.atan2(40, -50), 29, 71, 1.35); Q, w = dal(tv, KOLB, 50, 31, HK, 6, purtuk=.13, us=.8); burgu(tv, Q, w, .9, 3, 33); surgun(tv, (398, 752), -2.2, 130, 8, 1, 14)
    # tepe: kopmuş gövde ucu
    kirik(tv, (612, 470), -1.80, 37, 72, 1.25)
    # kökler ve gövde
    for i, (a, b, c) in enumerate([(-1, 176, 34), (1, 150, 30), (-1, 108, 26), (1, 214, 24), (1, 92, 24), (-1, 60, 22)]): dal(tv, [(540 + a * 34, 1232 - 8 * i), (530 + a * b * .5, 1296), (530 + a * b * .78, 1330 - (i % 2) * 8), (530 + a * b, 1362)], c, 7, HK, 80 + i, purtuk=.14, maske=M, us=.8)
    Q, w = dal(tv, GOV, 98, 42, HK, 7, purtuk=.10, us=.75, kok=.35, maske=M, karart=lambda x, y: 1 - .22 * ss(y, 1210, 1330)); burgu(tv, Q[int(len(Q) * .06):], w[int(len(Q) * .06):], 1.45, 5, 34, kal=.27, faz=.8)
    def kenar(y, yon):      # gövdenin y hizasındaki sol/sağ kenarı
        i = np.arange(len(Q)); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); K = Q + np.stack([np.abs(T[:, 1]), -np.sign(T[:, 1]) * T[:, 0]], 1) * (yon * w)[:, None]; return float(K[np.argmin(np.abs(K[:, 1] - y)), 0])
    # kırık güdük (sağ alt) ve küçük kırık (sağ üst)
    dal(tv, [(586, 1052), (634, 1030), (676, 1006)], 30, 22, HK, 15, purtuk=.12, bas=.5); kirik(tv, (677, 1005), math.atan2(-24, 42), 21, 73, 1.1)
    # yaralar: gövdeyi boydan boya izleyen tek çürük çatlağı, aşağıda genişler
    dal(tv, [(590, 1168), (594, 1222), (612, 1274), (652, 1318), (704, 1356)], 36, 10, HK, 91, purtuk=.14, maske=M, us=.8, bas=.35)      # sağ dip payandası
    catlak(tv, [(528, 742), (500, 800), (486, 866), (506, 936), (540, 1000), (556, 1066)], 27, 51)
    curuk(tv, [(546, 1050), (578, 1066), (604, 1112), (596, 1160), (606, 1196), (574, 1222), (552, 1192), (530, 1200), (532, 1140), (520, 1094)], 52, 0, 220, .66)
    for i, (y, g, h, yo) in enumerate([(1176, 40, 24, -1), (1102, 64, 38, -1), (1062, 30, 18, -1), (1150, 44, 27, 1)]): raf(tv, kenar(y, yo) - yo * (7 + 3 * (i % 2)), y, g, h, yo, 90 + i)
    olu(tv, [(640, 612, 15), (806, 632, 18), (880, 676, 13), (392, 748, 15), (448, 600, 14), (392, 512, 17), (356, 430, 11), (700, 440, 15), (944, 756, 16), (962, 800, 13)], 17)

ASKI = (344, 806)
def kopuk(tv):      # kırık kolun altından bir lifle sarkan ince kuru dal (menteşe ASKI)
    C = [(344, 804), (330, 868), (340, 938), (322, 1012), (326, 1078)]; dal(tv, C, 9, 2.5, HK, 18, purtuk=.16, us=.8); surgun(tv, (333, 880), 2.45, 120, 5.5, 0, 19, dus=.0); surgun(tv, (339, 942), .75, 100, 5, 0, 20, dus=0); olu(tv, [(326, 1076, 12), (333, 900, 11)], 22)

# ---------------------------------------------------------------- YALPALAMA ("sarhoş, sersem")
_yt = np.array([9, 15.15, 15.72, 16.05, 16.30, 16.95, 17.22, 17.62, 18.1, 19]); _ya = np.array([0, 0, 3.5, 1.9, 2.5, -3.2, -2.1, -2.6, -.6, 1.0]); _tt = np.linspace(9, 19, 2001)
_i = np.clip(np.searchsorted(_yt, _tt, 'right') - 1, 0, len(_yt) - 2); _u = (_tt - _yt[_i]) / (_yt[_i + 1] - _yt[_i]); _TA = np.radians(_ya[_i] + (_ya[_i + 1] - _ya[_i]) * _u * _u * (3 - 2 * _u))
def sarhos_warp(t):
    r = esinti(t, ANI); sis = lerp(.90, 1, ease_io((t - 13.66) / .9, 1.7))      # sis: hasta gövde, düşen kabuğun ardından hafifçe açılır
    def f(X, Y):
        ek = (X - 540) * (1 - 1 / sis); X = X - ek; h = np.clip((Y0 - Y) / 1000., 0, 1.3); ux = np.abs(X - 540) / 540; a = np.interp(t - .16 * h - .30 * ux * ss(h, .3, .8), _tt, _TA) + .0035 * math.sin(t * 1.5) + .004 * (r - .3)
        return ek + 1000 * a * h ** 1.35 + 2.2 * ux * np.sin(t * 2.3 + X * .012 + Y * .009), a * (X - 540) * .95 * ss(h, .15, .75) + 1.6 * ux * np.sin(t * 2.0 + X * .017)
    return f
def paylik(k, p=110):
    """Büyük bükülmede kenarı kesilmesin diye katmana saydam pay ekler."""
    pm, o = k.seviyeler[0]; q = int(p * o); pm = np.pad(pm, ((q, q), (q, q), (0, 0))); k.ox -= q / o; k.oy -= q / o; k.seviyeler = _sev(pm, o); return k
def _sev(pm, o):
    S = [(pm, o)]
    while min(S[-1][0].shape[:2]) > 64 and len(S) < 5: S.append((cv2.pyrDown(S[-1][0]), S[-1][1] / 2))
    return S

# ---------------------------------------------------------------- ÇİÇEKTEN ELBİSE: küme küme, her küme 4 öbek
KU = _yer(KUME_ARKA + KUME_ORTA + KUME_ON + [(24, -346, 56, 36, .9)], X0, Y0, S); BOY = 33
def kume_hazirla():
    D = tac_dab(KU, BOY, 1.0, 40, golge=.56, genel=.40, alt=.34); out = []
    for d in D:
        r = np.random.default_rng(700 + d['k']); m = 4; a = r.uniform(0, 1.57) + np.arange(m) * 1.5708; sx, sy = .52 * np.cos(a), .52 * np.sin(a); et = np.argmin((d['nx'][:, None] - sx) ** 2 + (d['ny'][:, None] - sy) ** 2 + r.uniform(-.06, .06, (len(d['x']), m)), 1); sr = np.argsort(sx * .56 - sy * .62); d['ob'] = [np.flatnonzero(et == j) for j in sr]; d['om'] = [(sx[j], sy[j]) for j in sr]; out.append(d)
    return out
def obek_boya(tv, d, j):
    i = d['ob'][j]; r = np.random.default_rng(9000 + d['k'] * 10 + j); tv.rng = np.random.default_rng(100 + d['k'] * 10 + j); ark = d['z'] < -.5; R = [(p, rp(p * .74, P['cicek'])[0]) for p, _ in P['cicek']] if ark else P['cicek']
    x, y, v, b, th, nx, ny = (d[q][i] for q in ('x', 'y', 'v', 'b', 'th', 'nx', 'ny')); n = len(i)
    if n == 0: return
    q = r.random(n) < .7; q &= np.hypot(nx, ny) < .90; tv.dab('leke', x[q], y[q], BOY * 1.25, BOY * 1.05, r.uniform(0, 6.28, q.sum()), renk=ramp(v[q] * .55 + .05, R), kil=.05)
    hv = r.normal(0, .016, (n, 1)) + r.normal(0, .010, (n, 3)); tv.dab('cicekkume', x, y, b * 1.42, None, th, c0=ramp(v - .14, R) + hv, c1=ramp(v + .09, R) + hv)
    g = np.flatnonzero(v > .62)
    if len(g): g = r.choice(g, int(len(g) * .8) + 1); tv.dab('cicekkume', x[g] + r.normal(0, 7, len(g)), y[g] + r.normal(0, 7, len(g)), BOY * r.uniform(.7, 1.0, len(g)), None, r.uniform(0, 6.28, len(g)), c0=ramp(v[g] + .02, R), c1=ramp(v[g] + .20, R), al=.95)
    # taze yapraklar ve tek tek seçilen çiçekler
    m = int(n * .10) + 1; g = r.integers(0, n, m); tv.dab('ince', x[g] + r.normal(0, 9, m), y[g] + r.normal(0, 9, m), r.uniform(20, 30, m), None, r.uniform(0, 6.28, m), c0=ramp(v[g] * .7, P['yaprak']), c1=ramp(v[g] * .7 + .3, P['yaprak']), al=.95)
    m = int(n * (.7 if ark else 1.2)); p = v ** 1.5 + .06; g = r.choice(n, m, p=p / p.sum()); xx, yy = x[g] + r.normal(0, 10, m), y[g] + r.normal(0, 10, m); vv = np.clip(v[g] + .10 + r.normal(0, .05, m), 0, 1); o = np.argsort(vv); xx, yy, vv = xx[o], yy[o], vv[o]; B = r.uniform(17, 29, m) * (1 if not ark else .85); a = r.uniform(0, 6.28, m)
    tv.dab('leke', xx - 2.5, yy + 4, B * .92, B * .8, a, renk=ramp(vv - .40, R), al=.55); tv.dab('cicek', xx, yy, B, B * r.uniform(.72, 1, m), a, c0=ramp(vv - .28, R), c1=ramp(vv + .10, R)); q = vv > r.uniform(.45, .95, m); tv.dab('leke', xx[q], yy[q], B[q] * .16, None, 0, renk=ramp(np.clip(vv[q] * .9, 0, 1), [(0, '#7A3B5E'), (.6, '#C8617F'), (1, '#F1C766')]))

def kume_zaman(d):
    r = np.random.default_rng(300 + d['k']); u = float(np.clip((d['cx'] + 0) / 1080, 0, 1)); return TS + .42 * u + r.uniform(0, .07), 1.02 - .24 * u
def ucus(d, j, t):
    """Öbek uçuşu: önce kabarıp ayrılır, sonra sağa aşağı yuvarlanır, küçülür, dağılır."""
    ti, sr = kume_zaman(d); u = (t - ti) / sr
    if u <= 0: return kabar(d, t)
    if u >= 1: return None
    r = np.random.default_rng(5000 + d['k'] * 10 + j); ox, oy = d['om'][j]; px, py = d['cx'] + ox * d['rx'], d['cy'] + oy * d['ry']; g = r.uniform(.85, 1.2); k0 = kabar(d, t)['sx']; c = 1 - .86 * u ** 1.35
    return dict(px=px, py=py, dx=g * 560 * u ** 1.75 + ox * 70 * u, dy=g * r.uniform(330, 520) * u ** 2.1 + oy * 46 * u - 16 * math.sin(math.pi * min(1, u * 2.2)), rot=r.uniform(45, 150) * u ** 1.5, sx=k0 * c, sy=k0 * c * (1 - .25 * math.sin(math.pi * u) * r.random()), alpha=1 - ease((u - .84) / .16))
def kabar(d, t):      # "süslü": esintide tacın kabarması
    q = t - 11.1 - .35 * d['cx'] / 1080; s = 1 + .035 * ease(q / .45) * (1 - ease((q - .5) / 1.3)) if q > 0 else 1.0; return dict(px=d['cx'], py=d['cy'] + d['ry'], sx=s, sy=s)

def savrulan(D):
    """Kümelerin dağıldığı çiçek yaprakları: kümenin yolundan kopar, yere iner."""
    K = _kume('petal', PETAL_G); C = [Par('cicek', i, hx('#E3A0BE'), hx('#FFF1F0')) for i in range(4)]; L = []
    for d in D:
        ti, sr = kume_zaman(d); r = np.random.default_rng(8000 + d['k'])
        for i in range(8 if d['z'] > -.5 else 4):
            u = r.uniform(.12, .85); q = dict(t=ti + u * sr, x=d['cx'] + 560 * u ** 1.75 + r.normal(0, d['rx'] * .45 * (1 - .4 * u)), y=d['cy'] + 420 * u ** 2.1 + r.normal(0, d['ry'] * .45), vx=r.uniform(170, 420) * (.4 + u), vy=r.uniform(150, 300) * (.3 + u), b=r.uniform(15, 25), f=r.uniform(0, 6.28), w=r.uniform(3, 5.5), dn=r.uniform(-220, 220), z=r.uniform(1372, 1660), p=C[i % 4] if r.random() < .28 else K[int(r.integers(len(K)))]); L.append(q)
    def fn(t):
        out = []
        for q in L:
            a = t - q['t']
            if a <= 0: continue
            e = 1 - math.exp(-a / .8); vy = 110; y = q['y'] + vy * a + (q['vy']) * .8 * e; x = q['x'] + 38 * a + q['vx'] * .8 * e + 13 * math.sin(q['w'] * .6 * a + q['f'])
            if y >= q['z']:
                lo, hi = 0., a
                for _ in range(12): m = (lo + hi) / 2; lo, hi = (lo, m) if q['y'] + vy * m + q['vy'] * .8 * (1 - math.exp(-m / .8)) > q['z'] else (m, hi)
                m = hi; x = q['x'] + 38 * m + q['vx'] * .8 * (1 - math.exp(-m / .8)) + 13 * math.sin(q['w'] * .6 * m + q['f']); out.append((Yer(q['p'], x, q['z'], q['b'], q['dn'] * .15, 1, .36, 1 - .0 * a), t)); continue
            if x < 1200: out.append((Yer(q['p'], x, y, q['b'], 57 * q['f'] + q['dn'] * a, 1, .30 + .70 * abs(math.cos(q['w'] * a + q['f'])), min(1, a / .12)), t))
        return out
    return fn

# ---------------------------------------------------------------- SAĞLAM GÖVDE KABUĞU: örtünün son parçaları (levha levha düşer)
def plakalar(k):
    """Kabuk, dal boyunca uzun şeritlere (en:boy ≈ 1:5) ayrılır; üstten alta 0,05 sn arayla soyulup düşer."""
    from doga import GOVDE, DIS, IC
    pm, o = k.seviyeler[0]; h, w = pm.shape[:2]; ad = 2; x = (np.arange(0, w, ad) + ad / 2) / o + k.ox; y = (np.arange(0, h, ad) + ad / 2) / o + k.oy; X, Y = np.meshgrid(x, y); hh, ww = X.shape; en = np.full((hh, ww), 1e9); E = np.zeros((hh, ww), np.int32); sec = pm[::ad, ::ad, 3] > 0; sec = cv2.dilate(sec.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; xs, ys = X[sec], Y[sec]; en = np.full(len(xs), 1e9); et = np.zeros(len(xs), np.int64)
    for j, (P_, w0, w1, us, nq) in enumerate([(GOVDE, 33, 2.4, .62, 5)] + [(q[0], q[1], q[2], .72, 3) for q in list(DIS) + list(IC)]):
        Q = egri([(X0 + a * S, Y0 + b * S) for a, b in P_], 160); tq = np.linspace(0, 1, 160); W = (w0 + (w1 - w0) * tq ** us) * S; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); bo = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        i = np.argmin((xs[:, None] - Q[None, :, 0]) ** 2 + (ys[:, None] - Q[None, :, 1]) ** 2, 1); dx, dy = xs - Q[i, 0], ys - Q[i, 1]; q = (dx * N[i, 0] + dy * N[i, 1]) / np.maximum(W[i], 7); d = np.hypot(dx, dy) / np.maximum(W[i], 7) + (.12 if j == 0 else 0); a = bo[i]
        sut = np.clip(np.floor((np.clip(q, -.99, .99) + .20 * gur(a, 0 * a + 40 * j, 34, 5, 2) + 1) / 2 * nq), 0, nq - 1).astype(int); L_ = max(95, 5 * 2 * w0 * S * .62 / nq); kay = np.random.default_rng(40 + j).uniform(0, 1, nq); sira = np.floor((a + 14 * gur(xs, ys, 9, 6, 2)) / L_ + kay[sut]).astype(int); m = d < en; en[m] = d[m]; et[m] = (j * 1000 + sut * 40 + sira)[m]
    E[sec] = et + 1; L = []
    for i, e in enumerate(np.unique(et + 1)):
        m = (E == e).astype(np.float32)
        yy = np.flatnonzero(m.max(1)); xx = np.flatnonzero(m.max(0)); y0, y1, x0, x1 = max(0, yy[0] - 3), min(hh, yy[-1] + 4), max(0, xx[0] - 3), min(ww, xx[-1] + 4); m = cv2.GaussianBlur(m[y0:y1, x0:x1], (0, 0), .8); b0, a0 = y0 * ad, x0 * ad; q = pm[b0:y1 * ad, a0:x1 * ad]; m = np.clip(cv2.resize(m, None, fx=ad, fy=ad, interpolation=cv2.INTER_LINEAR)[:q.shape[0], :q.shape[1]] * 2.1, 0, 1); q = (q * m[..., None] + .5).astype(np.uint8)
        if q[..., 3].max() < 8: continue
        c = copy.copy(k); c.seviyeler = _sev(q, o); c.ox = k.ox + a0 / o; c.oy = k.oy + b0 / o; r = np.random.default_rng(600 + i); ust = k.oy + yy[0] * ad / o; ti = 13.70 + .05 * math.floor(np.clip((ust - 600) / 85, 0, 9)) + r.uniform(0, .035); sr = r.uniform(.62, .86); mx, my = (x0 + x1) / 2 * ad / o + k.ox, (y0 + y1) / 2 * ad / o + k.oy; R = (r.uniform(20, 170), r.uniform(300, 420), r.choice([-1, 1]) * r.uniform(14, 62))
        def an(t, ti=ti, sr=sr, R=R, mx=mx, my=my):
            u = (t - ti) / sr
            if u <= 0: return {}
            if u >= 1: return None
            return dict(px=mx, py=my, dx=R[0] * u ** 1.6, dy=min(R[1], 1400 - my) * u ** 2, rot=R[2] * u ** 1.3, sx=(1 - .45 * u ** 1.3) * (1 - .45 * math.sin(3.1 * u)), sy=1 - .45 * u ** 1.3, alpha=1 - ease((u - .82) / .18))
        c.anim = an; c.ti = ti; L.append(c)
    return L

# ---------------------------------------------------------------- ÖRTÜ HARİTASI: hasta ağaç ancak örtünün çekildiği yerden görünür
def ortu(G, TK):
    """(kaydet, uygula) çizimleri. Kapalı yerde hasta gövde örtünün ardındadır; açık gökte, örtü çözülürken kenarından başlayarak görünür."""
    a, x0, y0 = .5, -120, 100; W, H = 660, 720; ko = np.zeros((H, W), np.float32)
    def al(k): im, o = k.seviyeler[0]; return cv2.warpAffine(im[..., 3], np.float64([[a / o, 0, (k.ox - x0) * a], [0, a / o, (k.oy - y0) * a]]), (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
    e = lambda M, r: cv2.erode((M > .9).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))); K = e(al(G), 4); TT = np.zeros((H, W), np.float32)
    for k in TK: TT = np.maximum(TT, al(k))
    K = np.maximum(K, e(TT, 9)); d = cv2.distanceTransform(1 - K, cv2.DIST_L2, 5) / a; X, Y = np.meshgrid(np.arange(W) / a + x0, np.arange(H) / a + y0); R = np.where(K > 0, 0, 13.80 + .10 * np.clip(X / 1080, 0, 1) + .48 * np.clip((Y - 720) / 560, 0, 1) + d / 330 + .07 * gur(X, Y, 16, 77, 3)).astype(np.float32); son = 15.0; bg = [None]
    def kaydet(F, t, cam): bg[0] = F.copy() if t < son else None
    def uygula(F, t, cam):
        if bg[0] is None: return
        z = cam[2]; m = np.clip((t - R) / .014, 0, 1) if t < son - .12 else np.maximum(np.clip((t - R) / .014, 0, 1), (t - son + .12) / .12); m = cv2.warpAffine(m.astype(np.float32), np.float64([[z / a, 0, (x0 - cam[0]) * z + 540], [0, z / a, (y0 - cam[1]) * z + 960]]), (F.shape[1], F.shape[0]), flags=cv2.INTER_LINEAR)[..., None]; F *= m; F += bg[0] * (1 - m); bg[0] = None
    return ('cizim', kaydet), ('cizim', uygula)

# ---------------------------------------------------------------- IŞIK: hastalıklı loşluk (bütün kareye aynı oranda)
P_ = (.63, .60, .47)
@njit(cache=True, fastmath=True, nogil=True)
def _los(F, k, A, B, C, mx, uf, gu):
    for y in range(F.shape[0]):
        e = gu * math.exp(-((y - uf) / 330.0) ** 2)
        for x in range(F.shape[1]):
            r = F[y, x, 0]; g = F[y, x, 1]; b = F[y, x, 2]; l = min(1.0, .30 * r + .59 * g + .11 * b)
            for z in range(3):
                T = A[z] + (B[z] - A[z]) * l * 2 if l < .5 else B[z] + (C[z] - B[z]) * (l * 2 - 1)
                q = T * mx + F[y, x, z] * .74 * (1 - mx); q += (P_[z] - q) * e; F[y, x, z] += (q - F[y, x, z]) * k

LOS = lambda t: ease((t - 13.7) / 1.3)
_A = lambda *c: np.array([hx(q) for q in c], np.float64)
TON = lambda a, b, c: (lambda t: tuple(1 + (q - 1) * LOS(t) for q in (a, b, c)))
T_PAR = TON(.60, .56, .62); T_OT = TON(.58, .50, .58)
def losla(L):
    for y, _ in L: y.ton = T_PAR
    return L
def los_fon(F, t, cam):     # yalnız fon: puslu, bulanık (ağaç önde okunur)
    k = LOS(t)
    if k > .002: _los(F, k, *_A('#453A54', '#7F7486', '#B4AC9C'), .62, 960 + (930 - cam[1]) * cam[2], .20)
def los_son(F, t, cam):
    k = LOS(t)
    if k > .002: _los(F, k, *_A('#120B16', '#6A605C', '#C4BD9E'), .30, 0.0, 0.0)
    return F

# ---------------------------------------------------------------- PLAN
def fon():
    L = []; B = (-90, 1170)
    L.append(kat('p02_gok', lambda tv: gok(tv, -560, 1060, P), (-90, -120, 1170, 1240), 1.2, 1, par=.15))
    for i, (cx, tb, g, h, sd, n) in enumerate([(70, 590, 800, 500, 31, 34), (1060, 640, 720, 430, 32, 30)]): L.append(kat(f'p02_bulut{i}', lambda tv, a=(cx, tb, g, h, sd, n): bulut(tv, bulut_kume(*a), a[1], P, a[4]), (cx - g * .75, tb - h * 1.35, cx + g * .75, tb + 14), 1.45, sd, par=.2, anim=lambda t, i=i: dict(dx=(4 + 2 * i) * (t - 14))))
    L.append(kat('p02_dag1', lambda tv: dag(tv, kenar_fn([(-90, 830), (90, 740), (240, 800), (420, 720), (600, 790), (790, 700), (960, 770), (1170, 690)]), 1120, P['dag1'], P['pus'], 2, 150, 52), (-90, 660, 1170, 1240), 1.45, 2, par=.35))
    L.append(kat('p02_dag2', lambda tv: dag(tv, kenar_fn([(-90, 930), (150, 880), (380, 940), (640, 890), (900, 945), (1170, 870)]), 1160, P['dag2'], P['pus'], 4, 120, 40, .6), (-90, 850, 1170, 1260), 1.45, 4, par=.5))
    L.append(kat('p02_orman', lambda tv: orman(tv, kenar_fn([(-90, 1010), (120, 1036), (380, 1010), (650, 1040), (900, 1006), (1170, 1030)]), lambda x: 0 * x + 1260, P, 40, 62, 5, pus=.45, cam=.12), (-90, 950, 1170, 1270), 1.45, 5, par=.7, warp=cayir_warp(900, .005, ANI)))
    def sira(tv):
        r = np.random.default_rng(6); xs = np.concatenate([np.linspace(-80, 1160, 13) + r.uniform(-30, 30, 13), r.uniform(-90, 1170, 12)]); ys = 1160 + r.uniform(-12, 16, len(xs))
        for i in np.argsort(ys): cali(tv, xs[i], ys[i], r.uniform(130, 230), r.uniform(72, 118), dict(P, yaprak=[(p, kar(c, P['pus'], .14)) for p, c in P['orman']]), int(i), boy=20, tip='yaprak')
        n = 500; tv.dab('yassi', r.uniform(-90, 1170, n), r.uniform(1150, 1230, n), 80, 18, 0, renk=ramp(r.uniform(.28, .45, n), P['cayir']))
    L.append(kat('p02_sira', sira, (-90, 1000, 1170, 1240), 1.45, 6, par=.9, warp=cayir_warp(1000, .012, ANI)))
    def yer(tv):
        cayir(tv, UST, None, P, 1050, .0088, 7, golge=((500, 1362, 470, 62, .30), (560, 1420, 640, 110, .12)), cicek=.8, enaz=6, v_fn=lambda x, y: -.14 * ss(y, 1560, 1950))
        r = np.random.default_rng(12); n = 760; f = r.uniform(0, 6.28, n); q = np.abs(r.normal(0, .55, n)); x, y = 560 + 470 * q * np.cos(f), 1392 + 105 * q * np.sin(f); g = y > UST(x) + 20; x, y = x[g], y[g]; o = np.argsort(y); x, y = x[o], y[o]; n = len(x); b = .062 * (y - 1050) * r.uniform(.7, 1.3, n); th = r.uniform(-.7, .7, n) + np.pi * r.integers(0, 2, n); v = np.clip(.58 + .20 * gur(x, y * 2, 90, 5, 2) + r.normal(0, .10, n), .25, .97)
        tv.dab('leke', x - 1, y + b * .2, b, b * .42, 0, renk=ramp(np.full(n, .08), P['cayir']), al=.5); tv.dab('petal', x, y, b, b * r.uniform(.42, .7, n), th, c0=ramp(v - .16, P['cicek']), c1=ramp(v + .12, P['cicek']))
    L.append(kat('p02_yer', yer, (-90, 1130, 1170, 2010), 1.45, 7, warp=cayir_warp(1080, .0100, ANI)))
    return L
UST = kenar_fn([(-90, 1196), (160, 1180), (420, 1192), (700, 1178), (940, 1194), (1170, 1184)])
def on_kat():
    def kokot(tv):
        r = np.random.default_rng(9); n = 150; x = 540 + r.normal(0, 105, n); y = 1346 + np.abs(r.normal(0, 13, n)); o = np.argsort(y); v = r.uniform(.28, .62, n); tv.dab('ot', x[o], y[o], r.uniform(26, 50, n), r.uniform(24, 42, n), 0, c0=ramp(v - .2, P['cayir']), c1=ramp(v + .2, P['cayir']), piv=(.5, .97))
    def koky(tv):
        r = np.random.default_rng(19); n = 60; x = 540 + r.normal(0, 120, n); y = 1352 + np.abs(r.normal(0, 12, n)); v = r.uniform(.5, .9, n); tv.dab('petal', x, y, 19, 9, r.uniform(-.6, .6, n), c0=ramp(v - .15, P['cicek']), c1=ramp(v + .1, P['cicek']))
    def cic(tv):       # ön plan otu + iri kır çiçekleri
        on_ot(tv, 1990, P, 5, (120, 235), renk='cayir', yog=1.0, v=(.10, .50)); r = np.random.default_rng(14); n = 34; x = np.linspace(-80, 1160, n) + r.uniform(-24, 24, n); y = r.uniform(1800, 1930, n); c = np.array([hx(q) for q in ('#FFFDF6', '#FBE58A', '#F6C1D3', '#D9C7F2')])[r.integers(0, 4, n)] * r.uniform(.72, .92, (n, 1)); b = r.uniform(26, 44, n); o = np.argsort(y); tv.dab('cicek', x[o], y[o], b[o], b[o] * .8, r.uniform(0, 6.28, n), c0=c[o] * .70, c1=c[o]); tv.dab('leke', x[o], y[o], b[o] * .2, None, 0, renk='#D9A23C')
    return [kat('p02_kokot', kokot, (180, 1270, 900, 1420), 1.45, 9, warp=cayir_warp(1200, .016, ANI), ton=TON(1.12, .56, .92)), kat('p02_koky', koky, (180, 1330, 900, 1420), 1.45, 9, ton=T_PAR)], [kat('p02_on', cic, (-90, 1700, 1170, 2030), 1.35, 10, warp=govde_warp((0, 1990), 250, 15, .6, 1.2, ANI), ton=T_OT)]
def plan():
    U = fon(); KO, ON = on_kat(); D = kume_hazirla(); w = lambda f, g=5.4: agac_warp(KOK, 1080, g * 2.4, 2.4, f, ANI)
    H = [paylik(kat('p02_hasta', hasta, (120, 180, 1180, 1400), 1.55, 60, gorunur=(13.6, 99), warp=sarhos_warp))]; _hp, _ho = H[0].seviyeler[0]
    alfa = lambda tv: cv2.warpAffine(_hp[..., 3], np.float64([[tv.o / _ho, 0, (H[0].ox - tv.x0) * tv.o], [0, tv.o / _ho, (H[0].oy - tv.y0) * tv.o]]), (tv.W, tv.H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255      # şerit gölgesi yalnız gövde boyasına düşer
    sal = lambda t, a, w_, f, ge: a * math.sin(t * w_ + f) + 300 * float(np.interp(t - ge, _tt, _TA) - np.interp(t, _tt, _TA)) * .5
    KP = paylik(kat('p02_kopuk', kopuk, (160, 780, 500, 1200), 1.55, 61, anim=lambda t: dict(px=ASKI[0], py=ASKI[1], rot=sal(t, 1.6, 1.9, .4, .35) - (104 * math.exp(-2.9 * max(0, t - 13.92)) * math.cos(4.4 * max(0, t - 13.92)))), gorunur=(13.62, 99), warp=sarhos_warp))      # çiçekler dağılınca desteksiz kalır, sallanıp sarkar
    for i, (C, wd, sd) in enumerate([([(606, 1050), (622, 1090), (620, 1132), (634, 1176)], 11, 23), ([(452, 975), (440, 1008), (442, 1040), (434, 1066)], 10, 24), ([(616, 664), (630, 706), (628, 748), (640, 782)], 9, 25), ([(486, 1196), (478, 1232), (482, 1268), (476, 1296)], 9, 26), ([(864, 664), (872, 706), (866, 746), (874, 776)], 8, 27)]):
        H.append(paylik(kat(f'p02_serit{i}', lambda tv, C=C, wd=wd, sd=sd: sarkik_serit(tv, C, wd, sd, alfa=alfa), (C[0][0] - 130, C[0][1] - 40, C[0][0] + 130, C[-1][1] + 60), 1.55, sd, anim=lambda t, C=C, i=i: dict(px=C[0][0], py=C[0][1], rot=sal(t, 2.6, 2.2 + .3 * i, i * 1.7, .3)), gorunur=(13.6, 99), warp=sarhos_warp)))
    G = kat('p02_saglam', lambda tv: genclik_dallari(tv, X0, Y0, S, P), (-20, 560, 1100, 1400), 1.45, 8, warp=w(0, 1.6)); PL = plakalar(G); G.gorunur = (0, 13.70)
    for q in PL: q.gorunur = (13.70, 99); q.ton = T_PAR
    T, A = [], []
    for d in D:
        k = d['k']; kt = (d['cx'] - d['rx'] - 60, d['cy'] - d['ry'] - 60, d['cx'] + d['rx'] + 60, d['cy'] + d['ry'] + 60); ti = kume_zaman(d)[0]; wa = w(0 if d['z'] < 0 else .5, 2.9 if d['z'] < 0 else 3.8)
        q = [kat(f'p02_kume{k}', lambda tv, d=d: [obek_boya(tv, d, j) for j in range(4)], kt, 1.45, 40, warp=wa, anim=lambda t, d=d: kabar(d, t), gorunur=(0, ti), kagit=0)] + [kat(f'p02_kume{k}_{j}', lambda tv, d=d, j=j: obek_boya(tv, d, j), kt, 1.45, 40, warp=wa, anim=lambda t, d=d, j=j: ucus(d, j, t), gorunur=(ti, 99), kagit=0, ton=T_PAR) for j in range(4)]
        (A if d['z'] < -.5 else T).extend(q)
    zem = lambda x: 1372 + 290 * (math.sin(x * 2.3) * .5 + .5); oncu = tuple((5.6 + i * .19, 1, .2) for i in range(42)) + ((11.2, 14, .9),); kuru_ = tuple((14.3 + i * .21, 1, .2) for i in range(17)); on_y = tuple((7.0 + i * .38, 1, .3) for i in range(17)) + ((11.2, 5, .8),)
    dok = lambda t: dokulen('petal', PETAL_G, t, (60, 560, 960, 930), zem, 0, demet=oncu, seed=1, boy=20, ruz=34, dus=88, son=6, salin=30, ani=((11.1, .6),))
    dok2 = lambda t: dokulen('petal', ['#6B4A34', '#8A6844', '#4E3428'], t, (330, 420, 960, 760), zem, 0, demet=kuru_, seed=3, boy=17, ruz=16, dus=105, son=5, salin=24) if t > 14.6 else []
    dok3 = lambda t: dokulen('petal', PETAL_G, t, (-420, 60, 760, 900), 2100, 0, demet=on_y, seed=9, par=1.3, boy=40, ruz=120, dus=150, son=1, salin=44, ani=((11.1, .7), (13.45, 1.6)))      # kameraya yakın yapraklar
    ilk = tuple((6.9 + i * .52, 1, .2) for i in range(11)); dok4 = lambda t: dokulen('petal', ['#FBDCE5', '#F6C6D6'], t, (40, 470, 980, 900), zem, 0, demet=ilk, seed=21, boy=31, ruz=40, dus=92, son=5, salin=40, ani=((11.1, .6), (13.45, 1.2))) if t < 20 else []      # açılıştan beri süzülen iri yapraklar
    ON_, UY = ortu(G, [k for k in A + T if k.gorunur[0] == 0])
    L = U + [('cizim', los_fon), ON_] + H + [UY, KP] + A + PL + [G] + KO + T + [('parcacik', lambda t: losla(dok(t))), ('parcacik', lambda t: losla(dok4(t))), ('parcacik', lambda t, f=savrulan(D): losla(f(t))), ('parcacik', lambda t: losla(dok2(t)))] + ON + [('parcacik', lambda t: losla(dok3(t)))]
    zt = np.array([9.9, 13.5, 15.2, 16.7, 18.0]); zs = np.linspace(9.9, 18, 400); zz = egri(np.stack([zt, np.log([1.0, 1.075, 1.105, 1.165, 1.31])], 1), 600); Z = lambda t: math.exp(float(np.interp(t, zz[:, 0], zz[:, 1])))
    def kam(t): u = ease_io((t - 13.4) / 4.6, 1.7); return (lerp(546, 503, u), lerp(938, 1000, u) + 0, Z(t))
    return Plan('p02', T0, T1, L, Kamera(kam), son_islem=los_son)
OLAYLAR = [(9.9, 'kesme: çiçekten elbisesi içinde gençlik ağacı, yakın'), (11.1, 'ılık esinti tacı kabartır, birkaç yaprak kopar'), (13.5, 'sert esinti: çiçek kümeleri soldan sağa savrulup dağılır; altından hasta gövde çıkar, ışık loşlaşır'), (15.2, 'hasta ağaç sarhoş gibi yalpalar'), (16.8, 'çürük yara kümesine yavaş itme')]
SES_OLAYLARI = [(11.1, 'ruzgar_esinti', -9.4, 1.8), (11.2, 'yaprak_hisirti', -11.4, 1.6), (13.45, 'ruzgar_esinti', -6.8, 1.9), (13.55, 'yaprak_hisirti', -9.2, 1.4), (15.25, 'kumas', -15, 1.0), (16.3, 'kumas', -15, 0.9)]
SES_ORTAM = [(9.9, 18.0, 'su_ortam', -15.5, 0.6)]
