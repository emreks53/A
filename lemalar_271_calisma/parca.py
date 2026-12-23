# Parçacıklar: dökülen çiçek yaprağı / sonbahar yaprağı, yağmur, su halkaları, ışıltı, kelebek, kuş. Hepsi t'nin belirlenimci fonksiyonu.
import numpy as np, math, cv2
from numba import njit
from firca import atlas, hx, ramp, gur
from motor import FW, FH, ease, ease_out, ease_io, lerp

class Par:
    """Tek damgadan sprite (premultiplied, mip'li)."""
    _ad = {}
    def __new__(cls, tip, i, c0, c1, boy=64):
        k = (tip, i, tuple(np.round(hx(c0), 3)), tuple(np.round(hx(c1), 3)))
        if k in cls._ad: return cls._ad[k]
        s = object.__new__(cls); at = atlas(tip)[0]; T = at[i % len(at)]; a = T[..., :1]; h = T[..., 1:] * .5 + .5; c = hx(c0) * (1 - h) + hx(c1) * h; im = (np.dstack([c * a, a]) * 255 + .5).clip(0, 255).astype(np.uint8); s.sev = [(im, 1.0)]
        while s.sev[-1][0].shape[0] > 8: q, o = s.sev[-1]; s.sev.append((cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), o / 2))
        cls._ad[k] = s; return s

class Yer:
    """Bir sprite örneği: merkez (x,y) dünya, boy = dünya birimi (128 px damga)."""
    __slots__ = ('seviyeler', 'ox', 'oy', 'par', 'gorunur', 'ekran', 'ad', 'd', 'warp', 'ton', 'bant')
    def __init__(s, p, x, y, boy, rot=0, sx=1.0, sy=1.0, al=1.0, par=1.0, ekran=False):
        s.seviyeler = p.sev; s.ox = s.oy = -64.0; s.par = par; s.gorunur = None; s.ekran = ekran; s.ad = ''; s.warp = s.ton = None; s.bant = None; k = boy / 128.0; s.d = dict(dx=x, dy=y, rot=rot, sx=k * sx, sy=k * sy, alpha=al, px=0.0, py=0.0)
    def anim(s, t): return s.d

def _kume(tip, renkler, n=6): return [Par(tip, i, c * .74, np.clip(c * 1.14, 0, 1)) for c in map(hx, renkler) for i in range(n if len(renkler) < 3 else 3)]
PETAL_G = ['#FBD9E2', '#F3B6CB', '#FFF3EE']; PETAL_Y = ['#C9A9B8', '#B391A6', '#DCCACC']

def dokulen(tip, renkler, t, kaynak, zemin, oran=1.0, demet=(), seed=0, par=1.0, boy=10.0, ruz=26.0, dus=46.0, son=2.2, omur=14.0, salin=26.0, ani=(), suruk=None, sinir=None):
    """Süzülen yapraklar. kaynak=(x0,y0,x1,y1); zemin: y ya da fn(x)->y; oran: sn'de adet; demet: [(t0, adet, yayılma_sn)].
    suruk=(hiz) ise zeminde (su) akıntıyla sürüklenir. ani: esintiler [(t0,güç)] -> yatay itme."""
    K = _kume(tip, renkler); out = []; zf = zemin if callable(zemin) else (lambda x: zemin)
    def biri(i, tb):
        tau = t - tb
        if tau <= 0 or tau > omur: return
        r = np.random.default_rng((seed * 100003 + i) & 0x7fffffff); x0, y0 = r.uniform(kaynak[0], kaynak[2]), r.uniform(kaynak[1], kaynak[3]); vy = dus * r.uniform(.7, 1.35); vx = ruz * r.uniform(.6, 1.4); f, w = r.uniform(0, 6.28), r.uniform(1.6, 2.8); b = boy * r.uniform(.72, 1.28); dn = r.uniform(-140, 140); f2 = r.uniform(0, 6.28); w2 = r.uniform(2.4, 4.6)
        def yol(T):
            it = 0.0
            for a in ani:
                u = tb + T - a[0]
                if u > 0: it += a[1] * 150 * (1 - math.exp(-u / .7)) * r_it * (1 if tb < a[0] + 1.5 else 0) - (0 if tb < a[0] else a[1] * 150 * (1 - math.exp(-max(0, tb - a[0]) / .7)) * r_it * (1 if tb < a[0] + 1.5 else 0))
            return x0 + vx * T + salin * (math.sin(w * T + f) - math.sin(f)) + it, y0 + vy * T * (1 - .25 * math.exp(-T * 1.2)) + salin * .30 * math.cos(2 * (w * T + f))
        r_it = r.uniform(.6, 1.3); x, y = yol(tau); zy = zf(x); al = min(1, tau / .25)
        if y >= zy:
            lo, hi = 0.0, tau
            for _ in range(14):
                m = (lo + hi) / 2; q = yol(m); lo, hi = (lo, m) if q[1] >= zf(q[0]) else (m, hi)
            x, y = yol(hi); dt = tau - hi; al = 1 - ease(max(0, (dt - son * .5) / (son * .5)))
            if al <= 0.01: return
            if suruk is not None: x += suruk * r.uniform(.8, 1.2) * dt * min(1, dt / .8); y += 1.2 * math.sin(dt * 2 + f)
            sx, sy, ro = 1.0, .34, dn * .2
        else: sx, sy, ro = 1.0, .28 + .72 * abs(math.cos(w2 * tau + f2)), dn * tau * .9 + 57 * f
        if sinir and not (sinir[0] < x < sinir[2] and sinir[1] < y < sinir[3]): return
        o_ = Yer(K[int(r.integers(len(K)))], x, y, b, ro, sx, sy, al, par); o_.bant = .12; out.append((o_, t))
    if oran > 0:
        i1 = int(math.floor((t + 60) * oran)); i0 = int(math.floor((t + 60 - omur) * oran))
        for i in range(i0, i1 + 1): biri(i, i / oran - 60 + .37 * math.sin(i * 12.9898))
    for j, d in enumerate(demet):
        t0, n = d[0], d[1]; ya = d[2] if len(d) > 2 else .8
        if t < t0 or t > t0 + ya + omur: continue
        for i in range(n): biri(1000000 + 1000 * j + i, t0 + ya * ((i + .5) / n) ** 1.3)
    return out

@njit(cache=True, fastmath=True, nogil=True)
def _cizgiler(F, X, Y, DX, DY, W, AL, r, g, b):
    H, Wd = F.shape[0], F.shape[1]
    for k in range(X.size):
        l2 = DX[k] ** 2 + DY[k] ** 2; w = W[k]; x0 = max(0, int(min(X[k], X[k] + DX[k]) - w - 1)); x1 = min(Wd, int(max(X[k], X[k] + DX[k]) + w + 2)); y0 = max(0, int(min(Y[k], Y[k] + DY[k]) - w - 1)); y1 = min(H, int(max(Y[k], Y[k] + DY[k]) + w + 2))
        for y in range(y0, y1):
            for x in range(x0, x1):
                px = x + .5 - X[k]; py = y + .5 - Y[k]; s = (px * DX[k] + py * DY[k]) / l2
                if s < 0 or s > 1: continue
                d = abs(px * DY[k] - py * DX[k]) / math.sqrt(l2); a = (w * .5 + .5 - d)
                if a <= 0: continue
                a = min(1.0, a) * AL[k] * min(1.0, s * 2.2) * min(1.0, (1 - s) * 6); F[y, x, 0] += (r - F[y, x, 0]) * a; F[y, x, 1] += (g - F[y, x, 1]) * a; F[y, x, 2] += (b - F[y, x, 2]) * a

def yagmur(siddet, renk='#DCE6EA', egim=.13, seed=1, bant=.55):
    """('cizim', yagmur(fn_siddet)): üç derinlikte yumuşak yağmur çizgisi; mana bandında silikleşir."""
    r = np.random.default_rng(seed); K = [(900, 38, 1.7, .30, 460), (1450, 68, 2.9, .42, 270), (2050, 112, 4.3, .50, 120)]; S = [(r.uniform(0, 1, n), r.uniform(0, 1, n), r.uniform(.85, 1.15, n), r.uniform(0, 1, n)) for _, _, _, _, n in K]; c = hx(renk)
    def f(F, t, cam):
        s = siddet(t) if callable(siddet) else siddet
        if s <= 0.01: return
        for (v, l, w, a, n), (u0, v0, q, e) in zip(K, S):
            per = (FH + 300) / v; ph = (v0 + (t + 40) / (per / q)); tur = np.floor(ph); y = (ph - tur) * (FH + 300) - 150; x = ((u0 + tur * .61803) % 1.0) * (FW + 500) - 100 - egim * y * 1.0; g = e < s; yb = y / FH
            al = a * np.minimum(1, s * 1.2) * (1 - (1 - bant) * np.clip(np.minimum((yb - .50) / .06, (.74 - yb) / .06), 0, 1)); _cizgiler(F, x[g], y[g], np.full(g.sum(), -egim * l), np.full(g.sum(), float(l)), np.full(g.sum(), w), al[g], *map(float, c))
    return f

_H = {}
def _halka():
    if 'h' not in _H:
        s = object.__new__(Par); v, u = np.mgrid[0:128, 0:128]; q = np.hypot(u - 63.5, v - 63.5) / 60; a = np.clip(1 - np.abs(q - .86) / .085, 0, 1) * (.65 + .35 * np.sin(np.arctan2(v - 63.5, u - 63.5) * 2 + .6)); im = (np.dstack([a * .93, a * .97, a, a]) * 255).astype(np.uint8); s.sev = [(im, 1.0)]
        while s.sev[-1][0].shape[0] > 16: i, o = s.sev[-1]; s.sev.append((cv2.resize(i, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), o / 2))
        _H['h'] = s
    return _H['h']
def halkalar(t, kutu, n=26, seed=3, par=.6, boy=(10, 34), al=.5, siddet=1.0, ezik=.26, bolge=None):
    """Yağmur damlası halkaları: su üstünde açılıp sönen yassı halkalar."""
    out = []; h = _halka(); s = siddet(t) if callable(siddet) else siddet
    for i in range(int(n * min(1, s * 1.05))):
        r = np.random.default_rng(seed * 9973 + i); per = r.uniform(.9, 1.5); u = (t + 50) / per + r.random(); k = math.floor(u); u -= k; q = np.random.default_rng((seed * 9973 + i) * 131 + int(k)); x = q.uniform(kutu[0], kutu[2]); d = q.random() ** .8; y = kutu[1] + (kutu[3] - kutu[1]) * d
        if bolge and not bolge(x, y): continue
        b = lerp(boy[0], boy[1], d) * (.25 + .95 * ease_out(u, 2)); out.append((Yer(h, x, y, b, 0, 1, ezik, al * (1 - u) ** 1.3 * min(1, u * 8), par), t))
    return out

def isilti(t, kutu, n=40, seed=3, par=.6, renk='#F6FCF8', boy=(10, 46), al=.85, hiz=7, bolge=None):
    """Su üstünde yatay ışık darbeleri: yavaşça belirip söner, akıntıyla kayar."""
    out = []; K = [Par('kuru', i, hx(renk) * .96, hx(renk)) for i in range(8)]
    for i in range(n):
        r = np.random.default_rng(seed * 7919 + i); per = r.uniform(2.2, 4.2); u = (t + 50) / per + r.random(); k = math.floor(u); u -= k; q = np.random.default_rng((seed * 7919 + i) * 131 + int(k)); d = q.random(); x = q.uniform(kutu[0], kutu[2]) + hiz * u * per; y = kutu[1] + (kutu[3] - kutu[1]) * d
        if bolge and not bolge(x, y): continue
        b = lerp(boy[0], boy[1], d) * q.uniform(.7, 1.3); out.append((Yer(K[i % 8], x, y, b, 0, 1, .085, al * math.sin(math.pi * u) ** 1.5, par), t))
    return out

def kelebek(t, yol, t0, renk='#FFF6E8', kenar='#5B4A3C', boy=34, par=1.0, faz=0.0, hiz=9.0):
    """yol(u saniye)->(x,y,rot). İki kanat çırpan sade kelebek (taç yaprağı damgalarından)."""
    if t < t0: return []
    K = Par('petal', 1, hx(renk) * .80, hx(renk)); D = Par('petal', 2, hx(renk) * .62, hx(renk) * .84); G = Par('leke', 1, hx(kenar) * .8, hx(kenar)); x, y, ro = yol(t - t0); c = .30 + .70 * abs(math.cos(hiz * (t - t0) + faz)); out = []; a = min(1, (t - t0) / .15)
    for sg in (-1, 1):
        for p, b, an in ((D, .72, 62), (K, 1.0, 18)):
            th = ro + (an if sg > 0 else 180 - an) * 1.0; L = boy * b; r = math.radians(th); out.append((Yer(p, x + math.cos(r) * L * .46 * c, y - math.sin(math.radians(an)) * -L * .30 * (1 if an > 40 else -.9), L, th if sg > 0 else th, c, .92, a, par), t))
    out.append((Yer(G, x, y, boy * .62, ro + 78, 1, .17, a, par), t)); return out

_IS = {}
def ilik_isik(x, y, boy, al, renk='#FFC56B', par=1.0):
    """Göğüste ılık leke (yalnız insanın hâli): düzensiz kenarlı, üç kademeli guaj; hale/ışın yok. Tek Yer örneği."""
    if renk not in _IS:
        from firca import Tv, kar
        s = object.__new__(Par); tv = Tv(-64, -64, 64, 64, 2.0, 7); r = np.random.default_rng(11); aci = np.linspace(0, 6.2832, 72, endpoint=False)
        for k, (R, c, al_, n) in enumerate(((52, kar(renk, '#D08F4C', .55), .26, 60), (36, kar(renk, '#F0B060', .35), .38, 40), (19, kar(renk, '#FFE9BC', .55), .58, 18))):      # dıştan içe
            f = R * (1 + .30 * gur(3 * np.cos(aci) + 9 * k, 3 * np.sin(aci), 1.9, 5 + k, 2)); m = tv.poli(np.stack([(f * (.78, .66, .62)[k]) * np.cos(aci) + (2, -3, 1)[k], f * np.sin(aci) + (3, 3, -4)[k]], 1), (5.0, 3.6, 3.0)[k]); tv.doldur(m, c, al_)
            q = np.sqrt(r.random(n)) * R; a = r.uniform(0, 6.28, n); tv.dab('kuru', q * .80 * np.cos(a), q * np.sin(a), r.uniform(.5, .9, n) * R * .8, R * .16, 1.45 + r.normal(0, .16, n), renk=np.asarray(c) + r.normal(0, .035, (n, 1)), al=.24, maske=m)
        c = tv.rgba().astype(np.float32); im = np.dstack([c[..., :3] * c[..., 3:] / 255, c[..., 3]]).clip(0, 255).astype(np.uint8); s.sev = [(im, 2.0)]
        while s.sev[-1][0].shape[0] > 32: i, o = s.sev[-1]; s.sev.append((cv2.resize(i, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), o / 2))
        _IS[renk] = s
    return Yer(_IS[renk], x, y, boy, 0, 1, 1, al, par)

def kuslar2():
    from kat import kat; from doga import kus_ciz
    return {q: kat(f'spr_kus2_{q}', lambda tv, q=q: kus_ciz(tv, q), (-38, -58, 42, 14), 5.0, 1, kagit=0) for q in ('kon', 'yukari', 'yarim', 'yatay', 'egik', 'asagi')}
CIRPIS = ('yukari', 'yarim', 'yatay', 'asagi', 'egik', 'yatay')      # 6 karelik çırpış (30 fps'de saniyede 5)
def kus_gelis(K, t, liste, par=1.0, s=1.0):
    """liste: [(t0, (x0,y0), (x1,y1), sure[, bakis])]: kuş kanat çırparak yay çizip gelir, konar; kanadı kapalı, sakin durur. bakis: konduktan sonra döneceği yön (1 sol, -1 sağ)."""
    out = []
    for j, (t0, a, b, d, *bk) in enumerate(liste):
        if t < t0: continue
        dn = 1.0
        u = (t - t0) / d; yon = 1 if b[0] < a[0] else -1
        if u < 1:
            e = ease_out(u, 1.5); x = lerp(a[0], b[0], e); y = lerp(a[1], b[1], e ** 1.15) - 70 * math.sin(math.pi * e) * (1 - .4 * e); k_ = int(math.floor((t - t0) * 30 + .01)) + 2 * j; q = CIRPIS[k_ % 6]; y += (0, -1.5, -2.5, -1, 1, 1.2)[k_ % 6] * s; ro = yon * (-12 + 24 * u); g = 0
        else:
            w = t - t0 - d; q = 'kon'; x, y = b[0], b[1] - 2.5 * s * max(0, math.sin(min(math.pi, w * 9))) * (w < .35); ro = yon * 2.2 * math.sin(w * 1.3 + j) * ease(w / .8)
            if bk and bk[0] != yon:      # küçük bir sıçrayışla döner: yön tepe noktasında değişir, gövde incelmez
                h_ = (w - .46) / .24; dn = -1.0 if h_ >= .5 else 1.0
                if 0 < h_ < 1: y -= 13 * s * math.sin(math.pi * h_); ro += yon * 5 * math.sin(math.pi * h_)
        k = K[q]; o = Yer.__new__(Yer); o.seviyeler = k.seviyeler; o.ox, o.oy = k.ox, k.oy; o.par = par; o.gorunur = None; o.ekran = False; o.ad = 'kus'; o.warp = o.ton = None; o.d = dict(dx=x, dy=y, rot=ro * dn, sx=s * yon * (dn if abs(dn) > .12 else .12), sy=s, alpha=1.0, px=0.0, py=0.0); out.append((o, t))
    return out

AKINTI_RENK = dict(gunes=('#C9ECF2', '#1D5C8A'), yagmur=('#B4C2C7', '#334E5C'), firtina=('#B9AF96', '#463F2F'))
def akinti(ad, renk, bantlar, xa, xb, par=.6, al=.5, L=1300, al_fn=None, olcek=1.5):
    """Akan su: derinliğe göre bantlar hâlinde, kesintisiz döşenen fırça darbeleri akıntıyla kayar (nehir = geçen zaman).
    bantlar: [(y0, y1, hız px/sn, darbe boyu[, saydamlık çarpanı])]. ('parcacik', ...) listesi döndürür."""
    from kat import kat; K = []; ac, ko = AKINTI_RENK[renk]
    for i, b in enumerate(bantlar):
        y0, y1, v, boy = b[:4]
        def ciz(tv, y0=y0, y1=y1, boy=boy, i=i):
            r = np.random.default_rng(90 + i); n = int(L * (y1 - y0) / (boy * boy * .30)); X = r.uniform(0, L, n); Y = r.uniform(y0 + 3, y1 - 3, n); l = boy * r.uniform(.5, 1.5, n); w = np.maximum(2.0, l * r.uniform(.045, .085, n)); a = r.random(n) < .55; c = np.where(a[:, None], hx(ac), hx(ko)); q = np.where(a, .62, .55) * r.uniform(.5, 1, n)
            for dx in (-L, 0, L): g = (X + dx > -boy * 1.2) & (X + dx < L + boy * 1.2); tv.dab('kuru', (X + dx)[g], Y[g], l[g], w[g], 0, renk=c[g], kil=.05, al=q[g], id=np.arange(n)[g])
        k = kat(f'{ad}_ak{i}', ciz, (0, y0, L, y1), olcek, 90 + i, kagit=0); K.append((k, v, b[4] if len(b) > 4 else 1.0))
    def f(t):
        out = []; ca = (al_fn(t) if al_fn else 1.0) * al
        if ca <= .01: return out
        for k, v, m in K:
            d = (v * t) % L; j = math.floor((xa - d) / L); x = d + j * L
            while x < xb: o = Yer.__new__(Yer); o.seviyeler, o.ox, o.oy, o.par, o.gorunur, o.ekran, o.ad, o.warp, o.ton = k.seviyeler, k.ox, k.oy, par, None, False, 'ak', None, None; o.d = dict(dx=x, dy=.8 * math.sin(t * 1.7 + v), alpha=ca * m); out.append((o, t)); x += L
        return out
    return f
