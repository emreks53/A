# Plan 7 (ses 55,2 – 63,5) · "Halbuki gençlik, eğer ehl-i kalp, ehl-i huzur ve aklı başında ve kalbi yerinde bulunan mü'minlerde olsa,"
# Parlak bahar sabahı: aynı adamın gençliği, çiçekli bahçede patikada huzurla yürür; gençlik ağacının altında durur. Göğsünde ılık bir ışık (insanın hâli).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_d import *; from parca import *
from figur_yan import figur, nefes
T0, T1 = 55.2, 63.5
ANI = ((55.3, .5, 2.6), (62.0, .4, 2.2))
P = IKLIM['gunes']; X0, HIZ, DUR = 236, 152, 59.75; AX, AY, AS = 1232, 1016, 2.05
def plan():
    U = uzak('gunes', ANI); O = bahce_orta('gunes', ANI); Z = bahce_on('gunes', ANI, yol=toprak_yol(1000, 1078), ad='yol', golge=((AX - 130, 1040, 640, 96, .30), (AX - 60, 1200, 520, 70, .16)), petal=(AX - 40, 1050, 620, 90, 2600), cicek=2.2)
    A = (AX, AY); wa = lambda f, g: agac_warp(A, 1080, g, 1.6, f, ANI); bx = (AX - 700, -160, AX + 700, 720)
    G = [kat('d_agac_arka', lambda tv: genclik_taci(tv, AX, AY, AS, P, 'arka', 40, boy=17, tek_n=0), bx, 1.35, 40, par=1.0, warp=wa(0, 7)), kat('d_agac_govde', lambda tv: genclik_dallari(tv, AX, AY, AS, P), (AX - 520, 160, AX + 520, 1060), 1.45, 8, par=1.0, warp=wa(0, 5)), kat('d_agac_on', lambda tv: genclik_taci(tv, AX, AY, AS, P, 'on', 41, boy=17, tek_n=26), bx, 1.35, 41, par=1.0, warp=wa(.5, 8))]
    UC = [(1268, 438, 76, 52, 0), (1340, 428, 58, 42, .1), (1380, 546, 74, 48, .2), (1464, 606, 78, 48, .3), (1448, 528, 54, 38, .2), (1122, 512, 60, 40, .2), (1181, 456, 56, 40, .1), (1322, 520, 40, 30, .4), (1118, 548, 50, 33, .6), (1190, 506, 46, 34, .7), (1232, 484, 34, 26, .5), (1276, 470, 50, 36, .8), (1354, 572, 52, 35, .8), (1424, 626, 54, 34, .9)]      # dal uçları bu kümelerin içinde biter
    G.append(kat('p07_ortu', lambda tv: tac(tv, UC, P['cicek'], 17 * AS, 'cicekkume', 1.1, 77, isik=.70, tek='cicek', tek_n=5, golge=.46, genel=.20, alt=.26, jit=.02), (1000, 330, 1600, 720), 1.35, 77, par=1.0, warp=wa(.5, 8)))
    KO = kat('d_agac_kok', lambda tv: [tv.dab('ot', (xx := AX + np.random.default_rng(3).normal(0, 74, 150)), (yy := np.sort(AY + 10 + np.abs(np.random.default_rng(4).normal(0, 13, 150)))), np.random.default_rng(5).uniform(24, 52, 150), np.random.default_rng(6).uniform(20, 42, 150), 0, c0=ramp(np.random.default_rng(7).uniform(.2, .5, 150), P['cayir']), c1=ramp(np.random.default_rng(8).uniform(.6, .95, 150), P['cayir']), piv=(.5, .97))], (AX - 320, 940, AX + 320, 1080), 1.45, 3, par=1.0, warp=cayir_warp(860, .03, ANI))
    ON = kat('d_on_cicek', lambda tv: on_cicek(tv, 1935, P, 31), (-700, 1540, 2300, 1990), 1.35, 31, par=1.28, warp=govde_warp((0, 1935), 300, 13, .4, 1.1, ANI))
    F = figur('y07', 'yan_yuruyen', X0, 1046, 1.3, 'genc', olcek=1.9)
    def poz(t):
        d = F.yuruyus(t, HIZ, t0=54.0, t_dur=DUR); u = ease_io((t - 59.9) / .9); v = ease_io((t - 62.25) / .7); d['nefes'] = nefes(t) * (.4 + .6 * u); d['bas'] = d.get('bas', 0) * (1 - u) - 5 * u + 8 * v; d['govde'] = d.get('govde', 0) + .8 * v; return d
    def isik(t):
        a = ease((t - 60.8) / .9)
        if a <= 0: return []
        x = X0 + poz(t)['kok'][0]; n = nefes(t); return [(ilik_isik(x + 13, 1046 - 336 * 1.3, 86 + 5 * n, a * (.74 + .12 * n)), t), (ilik_isik(x + 17, 1046 - 336 * 1.3 - 62, 30, a * (.26 + .06 * n)), t)]
    dok = lambda t: dokulen('petal', PETAL_G, t, (AX - 640, 300, AX + 480, 640), lambda x: 1030 + 130 * (math.sin(x * 1.7) * .5 + .5), 8.0, demet=((62.0, 16, 1.0),), seed=5, par=1.0, boy=17, ruz=-30, dus=74, salin=34, son=5)
    KB = lambda t: kelebek(t, lambda u: (760 + 120 * u + 46 * math.sin(u * 1.9), 880 - 60 * math.sin(u * 1.1) + 18 * math.sin(u * 4.3), 20 * math.sin(u * 1.7)), 54.6, '#FFF3D6', boy=30, par=.9)
    L = U + O + [('parcacik', KB), Z] + G + [KO] + F.katmanlar(poz) + [('parcacik', isik), ('parcacik', dok)] + cicek_siralari(ANI) + [ON]
    def kam(t):
        x = X0 + _yol(F, t); u = ease_io((t - 59.2) / 4.0, 1.3); return (lerp(x + 74, x + 96, u), lerp(948, 934, u), 1.02 * math.exp(.150 * ease_io((t - 58.6) / 4.9, 1.2)))
    return Plan('p07', T0, T1, L, Kamera(kam))
_Y = {}
def _yol(F, t):
    """kameranın izlediği yumuşatılmış figür yolu"""
    k = round(t, 3)
    if k not in _Y: _Y[k] = float(np.mean([F.yuruyus(t + d, HIZ, t0=54.0, t_dur=DUR)['kok'][0] for d in np.linspace(-.45, .45, 9)]))
    return _Y[k]
OLAYLAR = [(55.2, 'kesme: genç bahçede yürür'), (59.75, 'ağacın altında durur, başı dik'), (60.8, 'göğsünde ılık ışık')]
SES_OLAYLARI = [(55.3, 'ruzgar_esinti', -9.4, 2.2), (60.8, 'filiz', -11.9, 1.0)]
SES_ORTAM = [(55.2, 63.5, 'su_ortam', -15.5, 0.3)]
