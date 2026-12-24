# Plan 1 (ses −0,5 – 5,4) · "Sonra herkesi zevaliyle ağlatan ve bazılarını meftun ve hayran ve müştak eden"
# Karşı kıyıda, bütün ihtişamıyla çiçek açmış gençlik ağacı; ama yaprakları durmadan dökülüp nehre karışıyor (zeval).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_a import *; from parca import *
T0, T1 = -0.5, 5.4
ANI = ((0.1, .95, 2.6),)
def plan():
    U = uzak('gunes', ANI); K = karsi('gunes', ANI); N = irmak('gunes', U + K); B = beri('gunes', ANI, kaya_=False); KS = kuslar2()
    KU = kusluk('gunes', ANI, KS)
    kiyi = lambda x: float(KIYI_KARSI(x)); su = lambda x, y: y > kiyi(x) + 6
    dok = lambda t: dokulen('petal', PETAL_G, t, (450, 380, 880, 600), lambda x: 772 + 45 * (math.sin(x * .7) * .5 + .5), .0, seed=2, par=.6) + \
        dokulen('petal', PETAL_G, t, (440, 360, 900, 610), lambda x: 836 + 120 * (math.sin(x * 1.7) * .5 + .5), 9.0, demet=((0.15, 60, 1.3),), seed=1, par=.6, boy=11, ruz=30, dus=44, ani=((0.1, .5),), suruk=16, son=4.5)
    L = U + K[:1] + K[1:] + N + [('parcacik', lambda t: isilti(t, (-60, 826, 1300, 1180), 70, 3, .6, bolge=su)), ('parcacik', dok),
        ] + KU + B + [('parcacik', lambda t: dokulen('petal', PETAL_G, t, (420, 200, 1500, 620), 1500, 6.5, demet=((0.15, 16, 1.2),), seed=77, par=1.15, boy=24, ruz=-46, dus=92, salin=46, son=1))]
    kam = lambda t: (916 - 226 * (t - T0) / 5.9, 566 - 10 * (t - T0) / 5.9, 1.60 * math.exp(.150 * (t - T0) / 5.9))
    return Plan('p01', T0, T1, L, Kamera(kam))
OLAYLAR = [(-0.5, 'plan açılış: gençlik ağacı'), (0.1, 'rüzgâr: çiçek yaprakları kopup nehre savrulur'), (2.35, 'iki kuş gelip taca konar')]
SES_OLAYLARI = [(0.1, 'ruzgar_esinti', -6.8, 2.4), (0.2, 'yaprak_hisirti', -10.6, 1.8), (2.6, 'kanat', -12.4, 0.7)]
SES_ORTAM = [(-0.5, 5.4, 'su_ortam', -12.5, 0.5)]
