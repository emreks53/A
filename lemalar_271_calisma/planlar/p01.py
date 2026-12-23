# Plan 1 (ses −0,5 – 5,4) · "Sonra herkesi zevaliyle ağlatan ve bazılarını meftun ve hayran ve müştak eden"
# Karşı kıyıda, bütün ihtişamıyla çiçek açmış gençlik ağacı; ama yaprakları durmadan dökülüp nehre karışıyor (zeval).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_a import *; from parca import *
T0, T1 = -0.5, 5.4
ANI = ((0.1, .95, 2.6),)
def plan():
    U = uzak('gunes', ANI); K = karsi('gunes', ANI); N = irmak('gunes', U + K); B = beri('gunes', ANI, kaya_=False); KS = kuslar2()
    def tunek(tv):      # kuşların konduğu ince dallar (tacın içinden çıkar)
        R = [(p, kar(c, '#E3BFB4', .27)) for p, c in P['kabuk']]
        for j, (Q, C, w) in enumerate((([(684, 446), (708, 424), (742, 413.5), (764, 409), (778, 402)], [(742, 413), (756, 414), (768, 418)], 2.8), ([(884, 478), (862, 458), (838, 443), (812, 437), (793, 435.5), (776, 440)], [(830, 440), (815, 431), (804, 425)], 2.5))):
            dal(tv, Q, w, .7, R, 3 + j); dal(tv, C, 1.3, .6, R, 12 + j); r = np.random.default_rng(20 + j); q = egri(Q, 40); i = np.r_[r.integers(0, 15, 14), 17 + j, 38, 39, 39]; n = len(i); e = np.r_[np.full(14, 6.0), 1.5, 2.5, 2.5, 2.5]; X = q[i, 0] + r.normal(0, e); Y = q[i, 1] + r.normal(0, e); v = r.uniform(.60, .86, n)
            tv.dab('cicekkume', X, Y, np.r_[r.uniform(17, 26, 14), 11, 12, 13, 11], None, r.uniform(0, 6, n), c0=ramp(v - .13, P['cicek']), c1=ramp(v + .12, P['cicek'])); tv.dab('cicekkume', [C[-1][0]], [C[-1][1]], 10, None, 1, c0=ramp(np.array([.6]), P['cicek']), c1=ramp(np.array([.9]), P['cicek']))
        tac(tv, [(678, 449, 34, 23, 0), (890, 482, 34, 22, .1), (716, 431, 15, 10, .4), (846, 452, 16, 11, .4)], P['cicek'], 15, 'cicekkume', 1.15, 91, isik=.70, golge=.40, genel=.0, alt=.22, jit=.02)      # dallar bu kümelerin içinden çıkar
    P = IKLIM['gunes']; TN = kat('p01_tunek', tunek, (630, 380, 940, 520), 2.4, 3, par=.6, warp=agac_warp((650, 752), 430, 3.8, .8, .5, ANI))
    kiyi = lambda x: float(KIYI_KARSI(x)); su = lambda x, y: y > kiyi(x) + 6
    dok = lambda t: dokulen('petal', PETAL_G, t, (450, 380, 880, 600), lambda x: 772 + 45 * (math.sin(x * .7) * .5 + .5), .0, seed=2, par=.6) + \
        dokulen('petal', PETAL_G, t, (440, 360, 900, 610), lambda x: 836 + 120 * (math.sin(x * 1.7) * .5 + .5), 9.0, demet=((0.15, 60, 1.3),), seed=1, par=.6, boy=11, ruz=30, dus=44, ani=((0.1, .5),), suruk=16, son=4.5)
    L = U + K[:1] + K[1:] + N + [('parcacik', lambda t: isilti(t, (-60, 826, 1300, 1180), 70, 3, .6, bolge=su)), ('parcacik', dok),
        TN, ('parcacik', lambda t: kus_gelis(KS, t, [(2.35, (1230, 250), (742, 412), 1.15, -1), (2.7, (1260, 330), (812, 436), 1.15)], .6, .62))] + B + [('parcacik', lambda t: dokulen('petal', PETAL_G, t, (420, 200, 1500, 620), 1500, 6.5, demet=((0.15, 16, 1.2),), seed=77, par=1.15, boy=24, ruz=-46, dus=92, salin=46, son=1))]
    kam = lambda t: (916 - 226 * (t - T0) / 5.9, 566 - 10 * (t - T0) / 5.9, 1.60 * math.exp(.150 * (t - T0) / 5.9))
    return Plan('p01', T0, T1, L, Kamera(kam))
OLAYLAR = [(-0.5, 'plan açılış: gençlik ağacı'), (0.1, 'rüzgâr: çiçek yaprakları kopup nehre savrulur'), (2.35, 'iki kuş gelip taca konar')]
SES_OLAYLARI = [(0.1, 'ruzgar_esinti', -6.8, 2.4), (0.2, 'yaprak_hisirti', -10.6, 1.8), (2.6, 'kanat', -12.4, 0.7)]
SES_ORTAM = [(-0.5, 5.4, 'su_ortam', -12.5, 0.5)]
