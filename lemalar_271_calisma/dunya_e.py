# SET E — geniş bahçe, beri kıyıdan nehrin üstünden bakış (p09, p11). Taş yol y 1000–1044, rıhtım duvarı ~1064, nehir 1060–1560, beri kıyı 1545+.
import math
from doga import *
from kat import *
from dunya_a import uzak
from dunya_d import tas_yol, TOPRAK
E_UST = kenar_fn([(-500, 668), (-200, 690), (60, 672), (300, 690), (560, 664), (800, 682), (1040, 662), (1300, 684), (1700, 670)])
YOL0, YOL1, DUVAR = 1000, 1040, 1062
E_BERI = kenar_fn([(-500, 1566), (-150, 1552), (150, 1560), (460, 1540), (780, 1556), (1080, 1542), (1700, 1560)])
GENCLIK = (590, 742, .62); MEYVE = (214, 966, 1.02); KULUBE = (662, 885, 1.40); CIT = (632, 968, 900, .92)
AGACLAR = [(70, 728, .40), (330, 716, .30), (1004, 734, .42), (1122, 760, .50), (-120, 770, .52), (1300, 742, .44), (-330, 742, .42)]
PATIKA = [(470, 1016), (474, 990), (500, 952), (566, 922), (660, 908), (728, 902), (763, 893)]

def e_yol(P):
    ty = tas_yol(YOL0, YOL1, P)
    def ciz(tv, M, rng, v):
        f = ty(tv, M, rng, v); q = egri(PATIKA, 90); w = np.interp(np.arange(90), [0, 10, 18, 27, 40, 60, 89], [66, 50, 34, 25, 18, 12, 17]) * (1 + .13 * gur(np.arange(90) / 1.0, np.zeros(90), 7, 3, 2)); c, T, N = serit(q, w); x, y = tv.XY(); m = tv.poli(c, .6) * (1 - ss(y + 1.2 * np.sin(x / 5.) - YOL0, -.8, .8)).astype(np.float32)      # patika taşların üst kenarında biter
        R = TOPRAK if P is IKLIM['gunes'] else [(p, kar(k, '#5B5A55', .42)) for p, k in TOPRAK]; tv.doldur(m, ramp(np.array([.45]), R)[0]); n = 1400; i = rng.integers(0, 90, n); u = rng.uniform(-1, 1, n); X = q[i, 0] + N[i, 0] * u * w[i]; Y = q[i, 1] + N[i, 1] * u * w[i]
        tv.dab('yassi', X, Y, rng.uniform(8, 22, n), rng.uniform(2, 4.4, n), rng.normal(0, .1, n), renk=ramp(np.clip(.58 + .12 * gur(X / 3, Y, 10, 5, 2) - .3 * ss(np.abs(u), .7, 1) + rng.normal(0, .05, n), 0, 1), R), maske=m)
        r = np.random.default_rng(5); TS = P['tas']      # üç yassı basamak taşı + ağzı ve kenarları kıran otlar
        for X_, Y_, L_ in ((474, 988, 46), (494, 962, 38), (530, 938, 30)): tv.dab('leke', X_ - 2, Y_ + L_ * .10, L_ * 1.1, L_ * .34, 0, renk=ramp(np.array([.12]), R), al=.6); tv.dab('tas', X_, Y_, L_, L_ * .34, r.normal(0, .04), c0=ramp(np.array([.34]), TS), c1=ramp(np.array([.90]), TS))
        i = np.concatenate([r.integers(4, 86, 190), r.integers(3, 24, 70)]); n = len(i); sg = r.choice([-1, 1], n); u = np.abs(r.normal(1.02, .10, n)); X = q[i, 0] + N[i, 0] * sg * u * w[i]; Y = np.minimum(q[i, 1] + N[i, 1] * sg * u * w[i] + 3, YOL0 + 3); o = np.argsort(Y); vv = np.clip(v(X, Y) + r.normal(0, .07, n), 0, 1); B = r.uniform(9, 20, n) * np.clip((Y - 740) / 230, .45, 1.1); tv.dab('ot', X[o], Y[o], B[o], B[o] * .95, r.normal(0, .12, n), c0=ramp(vv[o] - .20, P['cayir']), c1=ramp(vv[o] + .17, P['cayir']), piv=(.5, .97))
        g = lambda a, b: np.min([(a - q[j, 0]) ** 2 / w[j] ** 2 + (b - q[j, 1]) ** 2 / (w[j] * .55) ** 2 for j in range(0, 90, 4)], axis=0) < 1
        return lambda a, b: f(a, b) | (g(np.asarray(a), np.asarray(b)) & (np.asarray(b) < YOL0 + 2)) | (((np.asarray(a) - 436) / 58) ** 2 + ((np.asarray(b) - 812) / 48) ** 2 < 1)      # sonuncusu: gencin takkesi çevresinde sade çimen
    return ciz

def genis(ik='gunes', ani=(), meyveli=True, olcek=2.0, cicekli=True):
    """Dönen: dict(uzak=[...], zemin=katman, nesneler=[(taban_y, ad, [katmanlar], x0, x1)...]) — nesneler arkadan öne sıralı."""
    P = IKLIM[ik]; a = lambda s: f'e_{ik}_{s}'; U = uzak(ik, ani); Q = dict(P); mx = lambda R, k: [(p, kar(c, P['pus'], k)) for p, c in R]
    Z = kat(a('cayir'), lambda tv: cayir(tv, E_UST, lambda x: 0 * np.asarray(x) + YOL1 + 1, P, 560, .0056, 33, enaz=3.4, cicek=2.0 if cicekli else 1.2, yol=e_yol(P), golge=((GENCLIK[0] - 40, GENCLIK[1] + 6, 170, 20, .32), (MEYVE[0] - 60, MEYVE[1] + 4, 230, 34, .34), (KULUBE[0] + 88 * KULUBE[2], KULUBE[1] + 10, 185 * KULUBE[2], 22, .34), *[(x - 30 * s, y + 4 * s, 200 * s, 24 * s, .30) for x, y, s in AGACLAR]), petal=(GENCLIK[0], GENCLIK[1] + 10, 190, 26, 900)), (-500, 640, 1700, YOL1 + 6), olcek, 33, par=.80, warp=cayir_warp(590, .008, ani)); N = []
    def duvar(tv):
        r = np.random.default_rng(8); m = alan_maske(tv, lambda x: 0 * np.asarray(x) + YOL1 - 1, None); tv.doldur(m, ramp(np.array([.08]), P['tas'])[0])
        for j in range(3):
            y0 = YOL1 + 1 + 13 * j; x = -520 + 17 * j
            while x < 1720: w = r.uniform(30, 58); v = .34 - .07 * j + r.uniform(-.08, .08); tv.dab('tas', x + w / 2, y0 + 6.5, w * 1.12, 15, 0, c0=ramp(np.array([v - .22]), P['tas']), c1=ramp(np.array([v + .28]), P['tas'])); x += w
    DV = kat(a('duvar'), duvar, (-500, YOL1 - 4, 1700, YOL1 + 44), olcek, 8, par=.80)
    wa = lambda A, b, g, f: agac_warp(A, b, g, .7, f, ani)
    for i, (x, y, s) in enumerate(AGACLAR):
        Q['yaprak'] = mx(P['yaprak'], .12); Q['kabuk'] = mx(P['kabuk'], .12); N.append((y, f'agac{i}', [kat(a(f'agac{i}'), lambda tv, x=x, y=y, s=s, i=i, Q=dict(Q): meyve_agaci(tv, x, y, s, Q, 60 + i, boy=24, meyve=16 if meyveli else 0), (x - 260 * s - 10, y - 520 * s, x + 260 * s + 10, y + 30 * s + 6), olcek * 1.1, 60 + i, par=.80, warp=wa((x, y), 470 * s, 2.0, i))], x - 210 * s, x + 210 * s))
    X, Y, s = GENCLIK; bx = (X - 340 * s - 10, Y - 560 * s, X + 340 * s + 10, Y + 24)
    N.append((Y, 'genclik', [kat(a('g_arka'), lambda tv: genclik_taci(tv, X, Y, s, P, 'arka'), bx, olcek * 1.15, 40, par=.80, warp=wa((X, Y), 330, 2.6, 0)), kat(a('g_govde'), lambda tv: genclik_dallari(tv, X, Y, s, P), bx, olcek * 1.15, 8, par=.80, warp=wa((X, Y), 330, 2.2, 0)), kat(a('g_on'), lambda tv: genclik_taci(tv, X, Y, s, P, 'on', tek_n=10), bx, olcek * 1.15, 41, par=.80, warp=wa((X, Y), 330, 3.0, .5))], X - 60, X + 60))
    N.append((KULUBE[1], 'kulube', [kat(a('kulube'), lambda tv: kulube(tv, KULUBE[0], KULUBE[1], KULUBE[2], P, golge=False), (KULUBE[0] - 50 * KULUBE[2], KULUBE[1] - 180 * KULUBE[2], KULUBE[0] + 250 * KULUBE[2], KULUBE[1] + 24 * KULUBE[2]), olcek * 1.15, 70, par=.80)], KULUBE[0] - 4, KULUBE[0] + 216 * KULUBE[2]))
    X0, X1, Yc, sc = CIT; pc = [(X0, X0 + 96), (X0 + 100, X0 + 214), (X0 + 218, X1)]
    for j, (p, q) in enumerate(pc): N.append((Yc + j * .1, f'cit{j}', [kat(a(f'cit{j}'), lambda tv, p=p, q=q, j=j: cit(tv, p, q, Yc, sc, P, 80 + j), (p - 20, Yc - 60, q + 20, Yc + 10), olcek * 1.15, 80 + j, par=.80)], p, q))
    for i, (x, y, g, h, c) in enumerate([(334, 866, 96, 48, 14), (592, 972, 112, 54, 16), (972, 926, 130, 62, 0), (40, 852, 100, 52, 10), (900, 984, 104, 50, 16), (-160, 950, 150, 74, 12), (1140, 960, 150, 72, 14)]): N.append((y, f'cali{i}', [kat(a(f'cali{i}'), lambda tv, x=x, y=y, g=g, h=h, c=c, i=i: cali(tv, x, y, g, h, P, 90 + i, boy=12, cicek=c), (x - g * .8, y - h * 1.3, x + g * .8, y + 14), olcek * 1.1, 90 + i, par=.80, warp=wa((x, y), h, 1.6, i))], x - g * .5, x + g * .5))
    X, Y, s = MEYVE; bx = (X - 260 * s, Y - 520 * s, X + 260 * s, Y + 26); M_ = [kat(a('m_arka'), lambda tv: meyve_agaci(tv, X, Y, s, P, 60, parca='arka'), bx, olcek * 1.15, 60, par=.80, warp=wa((X, Y), 480, 3.0, 0)), kat(a('m_govde'), lambda tv: meyve_agaci(tv, X, Y, s, P, 60, parca='govde'), bx, olcek * 1.15, 61, par=.80, warp=wa((X, Y), 480, 2.6, 0)), kat(a('m_on'), lambda tv: meyve_agaci(tv, X, Y, s, P, 60, parca='on', meyve=0), bx, olcek * 1.15, 62, par=.80, warp=wa((X, Y), 480, 3.6, .5))]
    N.append((Y, 'meyve', M_, X - 60, X + 60)); N.sort(key=lambda q: q[0]); return dict(uzak=U, zemin=Z, duvar=DV, nesneler=N, P=P)

def e_nehir(ik, G, ad='nehir', olcek=1.6):
    P = IKLIM[ik]; F, orn = duzle(G['uzak'] + [G['zemin'], G['duvar']] + [k for n in G['nesneler'] for k in n[2]], (-500, 380, 1700, 1080), 1.0)
    return kat(f'e_{ik}_{ad}', lambda tv: nehir(tv, lambda x: 0 * np.asarray(x) + DUVAR - 2, lambda x: 0 * np.asarray(x) + 1700, orn, P, 11, sik=1.45, yans=.62, golge_kiyi=.45, b0=30, b1=170), (-500, DUVAR - 6, 1700, 1700), olcek, 11, par=.80, warp=su_warp(1050, .010))

def e_beri(ik, ani=()):
    P = IKLIM[ik]; return [kat(f'e_{ik}_beri', lambda tv: guz_kir(tv, E_BERI, P, 1180, .0085, 12, koyul=0) if False else guz_kir(tv, E_BERI, P, 1100, .0085, 12), (-500, 1520, 1700, 2150), 1.35, 12, par=1.0, warp=cayir_warp(1180, .006, ani)),
        kat(f'e_{ik}_ot', lambda tv: on_ot(tv, 1965, P, 5, (120, 260), yog=.8, v=(.10, .55)), (-500, 1640, 1700, 2010), 1.35, 5, par=1.18, warp=govde_warp((0, 1965), 260, 11, .4, 1.3, ani))]

_MS = {}
def meyve_sprite(P, ad):
    """0–2: üç tonda meyve; 3–5: aynıları, önünü birkaç yaprak örter."""
    from doga import meyve_yaprak
    if ad not in _MS:
        def ciz(tv, j):
            meyve_ciz(tv, 0, 0, 40, P, [.5, .7, .85][j % 3])
            if j > 2: meyve_yaprak(tv, 0, 0, 40, P, 70 + j)
        _MS[ad] = [kat(f'spr_meyve_{ad}{j}', lambda tv, j=j: ciz(tv, j), (-44, -54, 54, 44), 1.6, 9 + j, kagit=0) for j in range(6)]
    return _MS[ad]
def meyve_sec(MS, i, a, b):
    """(sprite, boy çarpanı, parlaklık çarpanı)"""
    from doga import meyve_ozellik
    bm, tm, yp = meyve_ozellik(i, a, b); return MS[(i % 3) + (3 if yp else 0)], bm, tm
def spr(k, x, y, rot, s, al, par, sy=None, py=0.0):
    from parca import Yer
    o = Yer.__new__(Yer); o.seviyeler, o.ox, o.oy, o.par, o.gorunur, o.ekran, o.ad, o.warp, o.ton = k.seviyeler, k.ox, k.oy, par, None, False, 's', None, None; o.d = dict(dx=float(x), dy=float(y), rot=rot, sx=s, sy=s if sy is None else sy, alpha=al, px=0.0, py=py); return o
