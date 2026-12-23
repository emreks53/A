# Yükselen su: boyalı su katmanını dünya koordinatında bir sınır eğrisinin altına yayar (köpük çizgisiyle). Aynı piksel aynı suyu verir;
# nesneler suya bu yüzden dikişsiz "batırılır": nesne çizilir, sonra taban çizgisinin h kadar üstünden aşağısı yeniden suyla örtülür.
import numpy as np, math, cv2
from numba import njit
from motor import FW, FH, GS
from firca import hx, gur, kar, ss

@njit(cache=True, fastmath=True, nogil=True)
def _sel(F, S, m, yb, kp, x0, x1, ymax, G, y00, r, g, b, kr, kg, kb, al, kal):
    H, W = S.shape[0], S.shape[1]
    for x in range(x0, x1):
        b0 = yb[x]; ya = max(0, int(b0 - 6))
        for y in range(ya, ymax):
            d = y + .5 - b0; a = min(1.0, max(0.0, (d + 1.1) / 2.2)) * al; kpk = 0.0
            if kp[x] > 0.05:
                e = abs(d - kp[x] * .35) / kp[x]
                if e < 1: kpk = (1 - e * e) * min(1.0, kp[x] * .55) * kal
            if a <= 0 and kpk <= 0: continue
            sx = x + .5; sy = y + .5; gx = x / GS; gy = (y - y00) / GS
            if gy < 0: gy = 0.0
            i = int(gx); j = int(gy); fx = gx - i; fy = gy - j; i = min(i, G.shape[1] - 2); j = min(j, G.shape[0] - 2)
            u = m[0, 0] * sx + m[0, 1] * sy + m[0, 2] - .5 - ((G[j, i, 0] * (1 - fx) + G[j, i + 1, 0] * fx) * (1 - fy) + (G[j + 1, i, 0] * (1 - fx) + G[j + 1, i + 1, 0] * fx) * fy)
            v = m[1, 0] * sx + m[1, 1] * sy + m[1, 2] - .5 - ((G[j, i, 1] * (1 - fx) + G[j, i + 1, 1] * fx) * (1 - fy) + (G[j + 1, i, 1] * (1 - fx) + G[j + 1, i + 1, 1] * fx) * fy)
            iu = int(math.floor(u)); iv = int(math.floor(v)); iu = min(max(iu, 0), W - 2); iv = min(max(iv, 0), H - 2); fu = min(1.0, max(0.0, u - iu)); fv = min(1.0, max(0.0, v - iv))
            for c in range(3):
                q = ((S[iv, iu, c] * (1 - fu) + S[iv, iu + 1, c] * fu) * (1 - fv) + (S[iv + 1, iu, c] * (1 - fu) + S[iv + 1, iu + 1, c] * fu) * fv) / 255.0 * (r if c == 0 else (g if c == 1 else b)); z = F[y, x, c] * (1 - a) + q * a
                F[y, x, c] = z + ((kr if c == 0 else (kg if c == 1 else kb)) - z) * kpk

class Su:
    """kat: tamamen dolu (opak) su katmanı. warp: su_warp benzeri alan (kayma dahil)."""
    def __init__(s, k, warp=None, par=1.0, ref=(540, 960), kopuk='#D9D3BE', ton=None): s.k, s.warp, s.par, s.ref, s.kop, s.ton = k, warp, par, ref, [float(q) for q in hx(kopuk)], ton
    def ciz(s, F, t, cam, sinir, kopuk=0.0, xa=None, xb=None, ya=None, al=1.0, kal=1.0):
        """sinir(X dünya dizisi)->Y dünya. kopuk: kalınlık (dünya) sayı ya da fn(X); kal: köpüğün saydamlığı. xa..xb, ya: dünya aralığı."""
        cx, cy, z = cam; ex = s.ref[0] + (cx - s.ref[0]) * s.par; ey = s.ref[1] + (cy - s.ref[1]) * s.par; X = (np.arange(FW) + .5 - FW / 2) / z + ex; yb = (np.broadcast_to(np.asarray(sinir(X), float), X.shape) - ey) * z + FH / 2
        kp = np.broadcast_to(np.asarray(kopuk(X) if callable(kopuk) else kopuk, float), X.shape) * z; x0 = 0 if xa is None else max(0, int((xa - ex) * z + FW / 2)); x1 = FW if xb is None else min(FW, int((xb - ex) * z + FW / 2)); ym = FH if ya is None else min(FH, int((ya - ey) * z + FH / 2))
        if x1 <= x0 or yb[x0:x1].min() > ym: return
        best = s.k.seviyeler[-1]
        for im, o in s.k.seviyeler:
            if z / o >= .62: best = (im, o); break
        im, o = best; m = np.array([[o / z, 0, (ex - FW / 2 / z - s.k.ox) * o], [0, o / z, (ey - FH / 2 / z - s.k.oy) * o]]); y00 = 0; gx = np.arange(0, FW // GS + 3) * GS; gy = np.arange(0, FH // GS + 3) * GS; A, B = np.meshgrid(gx, gy); U = (A + .5 - FW / 2) / z + ex; V = (B + .5 - FH / 2) / z + ey
        dx, dy = s.warp(t)(U, V) if s.warp else (0 * U, 0 * V); G = np.stack([np.broadcast_to(dx, U.shape), np.broadcast_to(dy, U.shape)], -1) * o; c = s.ton(t) if s.ton else (1, 1, 1)
        _sel(F, im, m, yb.copy(), kp.copy(), x0, x1, ym, G.astype(np.float64), y00, float(c[0]), float(c[1]), float(c[2]), *s.kop, float(al), float(kal))

def gok_yansit(tv, y0, y1, b0, b1, acik, koyu, seed=5, guc=1.0, sakin=None, ufuk=.55, maske=None, dilim=()):
    """Bulanık suya gök yansıması: gürültü sırtlarında yatay açık darbeler (ufka doğru sıklaşır), çukurlarda koyu darbeler.
    b0..b1: darbe boyu (ufuk → yakın). sakin(y)->0..1: yazı bölgesinde açık darbeyi kısar."""
    r = np.random.default_rng(seed); X, Y, B = [], [], []; ys = np.linspace(y0, y1, 44)
    for a, b in zip(ys[:-1], ys[1:]):
        t = ((a + b) / 2 - y0) / (y1 - y0); l = b0 + (b1 - b0) * t; n = int(2.6 * (tv.x1 - tv.x0) * (b - a) / (l * l * .075)) + 1; X.append(r.uniform(tv.x0 - 40, tv.x1 + 40, n)); Y.append(r.uniform(a, b, n)); B.append(np.full(n, l))
    X, Y, B = map(np.concatenate, (X, Y, B)); t = (Y - y0) / (y1 - y0); v = 520 * np.log1p(3.2 * t); g = .62 * gur(X / 19.0, v, 13, seed + 3, 2) * 1.5 + .38 * gur(X / 7.5, v, 7, seed + 9, 2) * 1.5; s_ = sakin(Y) if sakin else np.ones_like(Y); n = len(X); e = r.random(n); e2 = r.random(n)
    A = e < np.clip(.20 + .62 * g + .46 * (1 - t) ** 1.5 * ufuk, .02, .80); K = (e2 < np.clip(.20 - .52 * g + .10 * t, .03, .62)) & ~A       # açık ve koyu darbeler iç içe: yoğunluğu gürültü belirler, iri leke olmaz
    for m, c, al, k_ in ((K, koyu, .52, .35 + .65 * s_), (A, acik, .60, s_)):
        i = np.flatnonzero(m); i = i[np.argsort(Y[i] + r.uniform(-5, 5, len(i)))]; d = r.uniform(.55, 1, len(i)); tv.dab('yassi', X[i], Y[i], B[i] * r.uniform(.8, 2.1, len(i)), np.maximum(1.4, B[i] * r.uniform(.034, .066, len(i))), r.normal(0, .008, len(i)), renk=np.clip(hx(c)[None] + r.normal(0, .016, (len(i), 1)), 0, 1), kil=.06, al=al * guc * d * k_[i], atop=True, maske=maske)
    for yb, kal_, g_ in dilim:      # geniş, uçları kırık açık yansıma dilimleri (yakın su)
        n = int((tv.x1 - tv.x0) / 9); X = r.uniform(tv.x0 - 60, tv.x1 + 60, n); m_ = np.clip(.5 + 1.3 * gur(X, 0 * X + yb, 210, seed + 40, 2), 0, 1); Y = yb + r.normal(0, kal_ * .5, n) + 12 * gur(X, 0 * X + yb, 300, seed + 41, 1); q = m_ > .35; tv.dab('yassi', X[q], Y[q], r.uniform(120, 300, q.sum()), r.uniform(5, 12, q.sum()), 0, renk=np.clip(hx(acik)[None] * 1.04 + r.normal(0, .014, (q.sum(), 1)), 0, 1), kil=.05, al=(g_ * m_[q] * r.uniform(.6, 1, q.sum())), atop=True, maske=maske)

def _ekran(cam, par): cx, cy, z = cam; ex = 540 + (cx - 540) * par; ey = 960 + (cy - 960) * par; return (lambda x: (np.asarray(x, float) - ex) * z + FW / 2), (lambda y: (np.asarray(y, float) - ey) * z + FH / 2), (lambda u: (np.asarray(u) + .5 - FW / 2) / z + ex), z
def batik(F, cam, par, kutu, ciz, cizgi, yum=1.4, ust=False):
    """ciz() ile çizileni su çizgisinin altında (ust=True: üstünde) eski zemine döndürür: nesne dikişsizce suya batar. kutu, cizgi(X): dünya."""
    sx, sy, dx, z = _ekran(cam, par); x0, x1 = max(0, int(sx(kutu[0]))), min(FW, int(sx(kutu[2])) + 1); y0, y1 = max(0, int(sy(kutu[1]))), min(FH, int(sy(kutu[3])) + 1)
    if x1 <= x0 or y1 <= y0: ciz(); return
    P = F[y0:y1, x0:x1].copy(); ciz(); L = sy(np.broadcast_to(cizgi(dx(np.arange(x0, x1))), (x1 - x0,))); a = np.clip((np.arange(y0, y1)[:, None] + .5 - L[None]) * (-1 if ust else 1) / yum + .5, 0, 1)[..., None].astype(np.float32); F[y0:y1, x0:x1] += (P - F[y0:y1, x0:x1]) * a
def seritler(F, cam, par, L, renk, bul=.7):
    """Suyun üstüne uçları sivrilen yumuşak çizgiler. L: [(X, Y, yarı genişlik dizisi, saydamlık)] dünya biriminde."""
    from firca import serit
    if not L: return
    sx, sy, dx, z = _ekran(cam, par); Q = []
    for X, Y, W, a in L:
        W = np.asarray(W, float)
        if len(W) > 40:      # uzun kesik köpük: ince yerlerde gerçekten kopsun
            d = np.flatnonzero(np.diff(np.r_[0, (W > .22).astype(int), 0]))
            for i, j in zip(d[::2], d[1::2]):
                if j - i > 2: w_ = W[i:j].copy(); w_[0] = w_[-1] = .05; Q.append((serit(np.stack([sx(X[i:j]), sy(Y[i:j])], 1), w_ * z)[0], a))
            continue
        A = np.stack([sx(X), np.broadcast_to(sy(Y), np.shape(X))], 1)
        if a > .01 and A[:, 0].max() > 0 and A[:, 0].min() < FW and A[:, 1].max() > 0 and A[:, 1].min() < FH: Q.append((serit(A, np.asarray(W) * z)[0], a))
    if not Q: return
    B = np.concatenate([q[0] for q in Q]); x0, y0 = np.maximum(0, np.floor(B.min(0)).astype(int) - 4); x1 = min(FW, int(B[:, 0].max()) + 5); y1 = min(FH, int(B[:, 1].max()) + 5)
    if x1 <= x0 or y1 <= y0: return
    M = np.zeros((y1 - y0, x1 - x0), np.uint8)
    for c, a in Q: cv2.fillPoly(M, [np.round((c - (x0, y0)) * 16).astype(np.int32)], int(255 * min(1, a)), cv2.LINE_AA, 4)
    M = cv2.GaussianBlur(M, (0, 0), bul * z); a = (M / np.float32(255))[..., None]; R = F[y0:y1, x0:x1]; R += (hx(renk).astype(np.float32) - R) * a
def v_izi(t, yb, x0, x1, guc=1.0, boy=1.0, seed=0):
    """Suda duran engelin iki yanından akış yönüne (sağa) açılan V izi: kesik kesik akan ince çizgiler."""
    L = []; r = np.random.default_rng(seed + 900); g = x1 - x0; U = (90 + .9 * g) * boy
    for yan, ay in ((-1, .10), (1, .20)):
        for k in range(3):
            for j in range(5):
                u = (j / 5 + t * (.30 + .05 * k) + r.random() * .12) % 1.0; q = np.linspace(u, min(1.15, u + .17), 9); X = (x0 - 3 + g * .12 * k if yan > 0 else x1 - 2) + U * (1 if yan > 0 else .62) * q * (1 - .12 * k); Y = yb + yan * (2.0 + 3.4 * k) + yan * ay * U * q ** .85 * (1 - .22 * k) + .9 * np.sin(X / 9 + t * 3); L.append((X, Y, (1.25 - .25 * k) * np.sin(np.pi * np.linspace(0, 1, 9)) ** .7 + .05, guc * (.62 - .13 * k) * math.sin(math.pi * u) ** .6 * (1 - .5 * u)))
    return L
