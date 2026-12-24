# Plan 1b (ses 5,4 – 9,9) · "ve günah ve gaflet ile geçen ve geçmiş gençliğime baktım"
# Beri kıyıda, sonbaharda, arkası dönük oturan ihtiyar; nehrin öte yanında gençlik ağacı.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_a import *; from parca import *
from figur_arka import figur, nefes
T0, T1 = 5.4, 9.9
ANI = ((7.55, .8, 2.2),)
GUZ_Y = IKLIM['gunes']['guzyaprak']
def plan():
    U = uzak('gunes', ANI); K = karsi('gunes', ANI); N = irmak('gunes', U + K); B = beri('gunes', ANI); C = cerceve('gunes', ANI, ot=1835, dx=95)
    F = figur('y01b', 'arka_oturan', 400, 1000, 1.22, 'ihtiyar', olcek=2.2, kaya=False, golge=False)
    poz = lambda t: dict(nefes=nefes(t), bas=lerp(35, -6, ease_io((t - 8.85) / 1.0)), bas_yan=2.5 * math.sin(t * .5), govde=lerp(11, 0, ease_io((t - 8.85) / 1.15)))
    dok = lambda t: dokulen('petal', PETAL_G, t, (450, 380, 880, 600), lambda x: 836 + 90 * (math.sin(x * 1.7) * .5 + .5), 3.0, seed=1, par=.6, boy=10, ruz=30, dus=44, suruk=16, son=4.5)
    guz = lambda t: dokulen('yapraktek', GUZ_Y, t, (420, -120, 1000, 90), lambda x: 1180 + 420 * (math.sin(x * 2.3) * .5 + .5), 2.2, demet=((7.6, 20, 1.0),), seed=43, par=1.08, boy=24, ruz=-34, dus=105, salin=38, ani=((7.55, -.6),), son=6)
    KU = kusluk('gunes', ANI, kuslar2())      # ağaca konan kuşlar burada da yerinde
    L = U + K + KU + N + [('parcacik', lambda t: isilti(t, (-60, 826, 1300, 1010), 46, 3, .6)), ('parcacik', dok)] + B + F.katmanlar(poz) + C[:2] + [('parcacik', guz)] + C[2:] + [('parcacik', lambda t: dokulen('yapraktek', GUZ_Y, t, (380, -160, 1400, 500), 1900, 3.0, demet=((7.6, 7, .9),), seed=2, par=1.3, boy=44, ruz=-86, dus=170, salin=60, ani=((7.55, -.5),), son=1))]
    kam = lambda t: (668 - 236 * (t - T0) / 4.5, 1004 - 16 * (t - T0) / 4.5, 1.31 * math.exp(-.105 * (t - T0) / 4.5))
    return Plan('p01b', T0, T1, L, Kamera(kam))
OLAYLAR = [(5.4, 'kesme: arkası dönük ihtiyar'), (7.55, 'esinti: sonbahar yaprakları savrulur'), (8.85, 'ihtiyar başını kaldırıp karşıya bakar')]
SES_OLAYLARI = [(7.55, 'ruzgar_esinti', -7.7, 2.0), (7.65, 'yaprak_hisirti', -10.6, 1.6), (8.85, 'kumas', -14.3, 0.8)]
SES_ORTAM = [(5.4, 9.9, 'su_ortam', -12.5, 0.6)]
