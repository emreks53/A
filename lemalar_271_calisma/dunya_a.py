# SET A — beri (sonbahar) kıyıdan karşı (bahar) kıyıya bakış. iklim: gunes | yagmur
import math
from doga import *
from kat import *
UFUK = 610
AGAC = (650, 752, .80)                     # gençlik ağacı: kök x,y, ölçek
UST_KARSI = kenar_fn([(-420, 676), (-120, 700), (120, 712), (330, 700), (520, 676), (690, 668), (860, 684), (1080, 706), (1300, 690), (1600, 700)])
KIYI_KARSI = kenar_fn([(-420, 806), (-150, 792), (60, 804), (260, 822), (450, 818), (640, 806), (840, 816), (1010, 836), (1200, 824), (1600, 812)])
KIYI_BERI = kenar_fn([(-420, 1012), (-150, 1006), (60, 988), (260, 976), (420, 982), (600, 1004), (780, 1030), (960, 1044), (1150, 1036), (1600, 1020)])

BIRIKINTI = [(210, 1430, 170, 19), (800, 1500, 210, 23), (470, 1650, 250, 29), (1010, 1770, 230, 30), (40, 1790, 200, 28), (1330, 1440, 180, 20), (-190, 1560, 170, 22), (640, 1880, 260, 34)]
def birikinti(x, y): return any(((x - a) / c) ** 2 + ((y - b) / d) ** 2 < .62 for a, b, c, d in BIRIKINTI)

def uzak(ik, ani=(), bulut_hiz=None, tref=None):
    P = IKLIM[ik]; L = []; a = lambda s: f'a_{ik}_{s}'; bh = bulut_hiz or (2.4 if ik == 'gunes' else 3.6); tr = tref if tref is not None else (ani[0][0] if ani else 0)
    L.append(kat(a('gok'), lambda tv: gok(tv, -420, 640, P), (-460, -520, 1600, 760), 1.1, 1, par=.12))
    BL = [(130, 512, 640, 330, 31, 34), (985, 486, 560, 250, 32, 30), (600, 96, 330, 92, 33, 16)] if ik == 'gunes' else [(120, 430, 980, 300, 34, 34), (860, 372, 1080, 300, 35, 34), (430, 120, 1200, 280, 36, 34)]
    for i, (cx, tb, g, h, sd, n) in enumerate(BL):
        K = bulut_kume(cx, tb, g, h, sd, n); L.append(kat(a(f'bulut{i}'), lambda tv, K=K, tb=tb, sd=sd: bulut(tv, K, tb, P, sd), (cx - g * .75, tb - h * 1.35, cx + g * .75, tb + 14), 1.9, sd, par=.16 + .03 * i, anim=lambda t, i=i: dict(dx=(2.6 + 1.1 * i) * bh * (t - tr) + 14)))
    L.append(kat(a('dag1'), lambda tv: dag(tv, kenar_fn([(-420, 560), (-250, 500), (-90, 530), (60, 470), (190, 505), (330, 540), (480, 500), (640, 545), (820, 490), (960, 530), (1120, 480), (1300, 540), (1600, 510)]), 690, P['dag1'], P['pus'], 2, 90, 26), (-420, 440, 1600, 760), 1.6, 2, par=.26))
    L.append(kat(a('dag2'), lambda tv: dag(tv, kenar_fn([(-420, 610), (-200, 575), (0, 598), (180, 560), (330, 588), (560, 612), (760, 585), (930, 560), (1120, 592), (1300, 570), (1600, 600)]), 730, P['dag2'], P['pus'], 4, 70, 20, .6), (-420, 530, 1600, 780), 1.8, 4, par=.33))
    L.append(kat(a('orman1'), lambda tv: orman(tv, kenar_fn([(-420, 640), (-160, 628), (60, 646), (260, 622), (470, 640), (700, 632), (900, 612), (1100, 634), (1330, 618), (1600, 640)]), lambda x: 0 * x + 800, P, 12, 30, 5, pus=.5), (-420, 590, 1600, 800), 2.1, 5, par=.42, warp=cayir_warp(560, .004, ani)))
    return L

def karsi(ik, ani=(), agac='cicek', tac_ton=None):
    P = IKLIM[ik]; L = []; a = lambda s: f'a_{ik}_{s}'; X, Y, s = AGAC
    def orm(tv):    # çayırın gerisinde ağaç sırası
        r = np.random.default_rng(6); xs = np.sort(r.uniform(-420, 1600, 64)); xs = xs[np.abs(xs - 640) > 40]; ys = UST_KARSI(xs) + r.uniform(0, 12, len(xs)); o = np.argsort(ys)
        for i in o: cali(tv, xs[i], ys[i], r.uniform(46, 110), r.uniform(34, 74), dict(P, yaprak=[(p, kar(c, P['pus'], .10)) for p, c in P['orman']]), int(i), boy=8, tip='cicekkume')
        tv.dab('yassi', r.uniform(-420, 1600, 2600), r.uniform(715, 790, 2600), 40, 9, 0, renk=ramp(r.uniform(.25, .5, 2600), P['cayir']))
    L.append(kat(a('sira'), orm, (-420, 590, 1600, 790), 2.1, 6, par=.55, warp=cayir_warp(560, .010, ani)))
    L.append(kat(a('cayir'), lambda tv: cayir(tv, UST_KARSI, lambda x: KIYI_KARSI(x) + 30, P, 560, .0060, 7, golge=((X - 60, Y + 8, 225 * s / .8, 30, .34),), petal=(X, Y + 14, 250, 38, 1500), enaz=3.2, cicek=1.5), (-420, 655, 1600, 880), 2.4, 7, par=.60, warp=cayir_warp(600, .010, ani)))
    if agac == 'cicek':
        A = (X, Y); wa = lambda f, g=3.4: agac_warp(A, 430, g, .8, f, ani)
        L.append(kat(a('tac_arka'), lambda tv: genclik_taci(tv, X, Y, s, P, 'arka'), (330, 280, 970, 640), 2.4, 40, par=.60, warp=wa(0), ton=tac_ton))
        L.append(kat(a('govde'), lambda tv: genclik_dallari(tv, X, Y, s, P), (400, 340, 900, 780), 2.4, 8, par=.60, warp=wa(0, 2.6)))
        L.append(kat(a('tac_on'), lambda tv: genclik_taci(tv, X, Y, s, P, 'on'), (330, 280, 970, 640), 2.4, 41, par=.60, warp=wa(.5, 3.8), ton=tac_ton))
    if agac == 'ciplak':
        L.append(kat(a('ciplak'), lambda tv: genclik_ciplak(tv, X, Y, s, P), (300, 230, 1000, 790), 2.4, 88, par=.60, warp=agac_warp((X, Y), 430, 3.0, .5, .3, ani)))
    def on(tv):     # kök otları ve su kıyısı çalıları/sazları
        r = np.random.default_rng(9); n = 70; xx = X + r.normal(0, 26, n); yy = Y + 6 + np.abs(r.normal(0, 5, n)); o = np.argsort(yy); v = r.uniform(.35, .75, n); tv.dab('ot', xx[o], yy[o], r.uniform(12, 22, n), r.uniform(12, 20, n), 0, c0=ramp(v - .2, P['cayir']), c1=ramp(v + .2, P['cayir']), piv=(.5, .97))
        n = 420; xx = r.uniform(-420, 1600, n); g = gur(xx, 0 * xx, 60, 5, 2) > .0; xx = xx[g]; n = len(xx); yy = KIYI_KARSI(xx) + r.uniform(-4, 4, n); v = r.uniform(.15, .60, n); tv.dab('ot', xx, yy, r.uniform(12, 26, n), r.uniform(12, 24, n), 0, c0=ramp(v - .15, P['cayir']), c1=ramp(v + .2, P['cayir']), piv=(.5, .97))
        for i, (cx, g, h, c) in enumerate([(236, 92, 46, 12), (330, 58, 30, 0), (905, 78, 40, 12), (1010, 110, 54, 0), (60, 120, 58, 0), (1240, 130, 60, 10), (-160, 120, 60, 8)]): cali(tv, cx, KIYI_KARSI(cx) - 8, g, h, P, 60 + i, boy=11, cicek=c)
    L.append(kat(a('kiyi_on'), on, (-420, 720, 1600, 860), 2.4, 9, par=.60, warp=cayir_warp(690, .018, ani)))
    return L

def irmak(ik, ust_katmanlar, ad='nehir'):
    P = IKLIM[ik]; F, orn = duzle(ust_katmanlar, (-420, 300, 1600, 860), 1.0)
    L = [kat(f'a_{ik}_{ad}', lambda tv: nehir(tv, KIYI_KARSI, lambda x: KIYI_BERI(x) + 220, orn, P, 11, sik=2.1), (-420, 780, 1600, 1270), 2.0, 11, par=.60, warp=su_warp(800, .014)), irmak_ak(ik)]
    return L

def irmak_ak(ik, al=.55, hiz=1.0):
    from parca import akinti
    return ('parcacik', akinti(f'a_{ik}', ik, [(840, 884, 13 * hiz, 24), (882, 956, 21 * hiz, 40), (954, 1064, 32 * hiz, 66), (1062, 1236, 44 * hiz, 96)], -420, 1600, .60, al))

def beri(ik, ani=(), agac=True, yaprak=.8, kaya_=True):
    P = IKLIM[ik]; L = []; a = lambda s: f'a_{ik}_{s}'
    L.append(kat(a('beri'), lambda tv: guz_kir(tv, KIYI_BERI, P, 700, .0085, 12, golge=((330, 1078, 240, 34, .30), (1010, 1560, 420, 80, .26)), v_fn=lambda x, y: -.10 * ss(y, 1500, 1950), kume=((980, 1500, 330, 90, 260), (120, 1420, 260, 60, 90))), (-420, 960, 1600, 2300), 1.5, 12, par=1.0, warp=cayir_warp(760, .0055, ani)))
    if ik == 'yagmur': L.append(kat(a('birikinti'), lambda tv: birikinti_ciz(tv, BIRIKINTI, P), (-420, 1380, 1600, 1960), 1.5, 3, par=1.0))
    SIRA = ot_siralari(ik, ani)
    if kaya_: L.append(kat(a('kaya'), lambda tv: kaya(tv, 400, 1066, 270, 74, P, 13), (200, 950, 600, 1100), 2.4, 13, par=1.0))
    return L + SIRA

def ot_siralari(ik, ani=(), ys=((1392, (46, 84)), (1500, (62, 112)), (1632, (80, 146)), (1786, (104, 190))), x=(-420, 1600), renk='guz', yog=.55, v=(.18, .72), par=1.0, ad='sira'):
    """Zeminde derinliğe göre büyüyen, kökünden sallanan ot tutamı sıraları."""
    P = IKLIM[ik]; L = []
    for i, (y, B) in enumerate(ys): L.append(kat(f'a_{ik}_{ad}{i}', lambda tv, y=y, B=B, i=i: on_ot(tv, y, P, 70 + i, B, renk, yog * 60 / B[1], v, None, 26 + 7 * i), (x[0], y - B[1] * 1.3 - 40, x[1], y + 80), 1.5, 70 + i, par=par + .03 * i, warp=govde_warp((0, y), B[1], B[1] * .085, i * 1.1, 1.25 - .06 * i, ani)))
    return L

def cerceve(ik, ani=(), yaprak=.8, ot=True, dx=0):
    """Sağda yaşlı sonbahar ağacı ve ön plan otları (figürlerden sonra konur)."""
    P = IKLIM[ik]; L = []; a = lambda s: f'a_{ik}_{s}'; k = (1128, 1640)
    L.append(kat(a('gagac_dal'), lambda tv: guz_agaci(tv, 1118, 1600, 1.45, P, parca='dal'), (120, -420, 1500, 1660), 1.5, 50, par=1.10, warp=govde_warp(k, 1700, 7, 0, 1, ani)))
    if yaprak: L.append(kat(a(f'gagac_yap{int(yaprak*100)}'), lambda tv: guz_agaci(tv, 1118, 1600, 1.45, P, parca='yaprak', yaprak=yaprak), (120, -420, 1500, 1200), 1.5, 50, par=1.10, warp=agac_warp(k, 1700, 7, 1.6, 0, ani)))
    for k_ in L: k_.ox += dx
    if ot:      # ot: ön planın dünya y'si (kadraja göre); katman bir kez boyanır, yerine kaydırılır
        y = 1965 if ot is True else ot
        for ad, y0, par, B, yg, v, sd, g, f, h in (('on_ot1', 1965, 1.2, (110, 230), .8, (.12, .55), 5, 11, .4, 1.3), ('on_ot2', 2050, 1.32, (150, 300), .6, (.05, .38), 8, 14, 1.9, 1.15)):
            k = kat(a(ad), lambda tv, y0=y0, sd=sd, B=B, yg=yg, v=v: on_ot(tv, y0, P, sd, B, yog=yg, v=v), (-420, 1640, 1600, y0 + 45), 1.4, sd, par=par); k.oy += y - 1965; k.warp = govde_warp((0, y0 + y - 1965), B[1], g, f, h, ani); L.append(k)
    return L

KUS_GELIS = [(2.35, (1230, 250), (742, 408), 1.15, -1), (2.7, (1260, 330), (812, 433), 1.15)]      # (an, başlangıç, konduğu yer, süre, bakış) — SES saniyesi; p01 ve p01b aynı listeyi kullanır (süreklilik)
def kusluk(ik, ani, KS):
    """Gençlik ağacının tacına konan iki kızılgerdan: ayakları önlerindeki çiçeklerin içinde kalır, taçla birlikte salınırlar."""
    from parca import kus_gelis
    P = IKLIM[ik]; w = agac_warp((AGAC[0], AGAC[1]), 430, 3.8, .8, .5, ani); G = KUS_GELIS
    def cicek(tv):      # kuşların önündeki çiçek kümeleri
        tac(tv, [(G[0][2][0] - 3, G[0][2][1] + 13, 27, 12, .3), (G[1][2][0] + 2, G[1][2][1] + 13, 27, 12, .3)], P['cicek'], 14, 'cicekkume', 1.25, 93, isik=.74, golge=.42, genel=.0, alt=.20, jit=.02)
        r = np.random.default_rng(5)
        for _, _, (x, y), *_ in G: n = 9; X = x + np.linspace(-20, 20, n) + r.normal(0, 1.5, n); Y = y + 4.5 + r.uniform(-1.5, 3, n); v = r.uniform(.70, .92, n); tv.dab('cicekkume', X, Y, r.uniform(10, 14, n), None, r.uniform(0, 6, n), c0=ramp(v - .14, P['cicek']), c1=ramp(v + .12, P['cicek']))
    CK = kat(f'a_{ik}_kusluk', cicek, (690, 385, 865, 470), 2.4, 3, par=.60, warp=w)
    def kuslar(t):
        out = kus_gelis(KS, t, G, .60, .62); f = w(t)
        for (o, _), (t0, _, (x, y), d, *_) in zip(out, G): e = ease((t - t0) / d); dx, dy = f(np.array([float(x)]), np.array([float(y)])); o.d['dx'] += float(np.ravel(dx)[0]) * e; o.d['dy'] += float(np.ravel(dy)[0]) * e
        return out
    return [('parcacik', kuslar), CK]
