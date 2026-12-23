# Plan 5 (ses 36,7 – 46,4) · "Yani keşke gençliğim bir gün dönseydi, ihtiyarlık benim başıma ne kadar hazîn haller getirdiğini ona şekva edip söyleyecektim."
# Asasına dayanmış ihtiyar kıyıda, sırtı bize dönük; elini karşıdaki gençliğine uzatır. Oradan gelen çiçek yaprakları ona ulaşmaz, nehre düşüp gider.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_a import *; from parca import *
from figur_arka import figur, nefes, etek_dalga
T0, T1 = 36.7, 46.4
ANI = ((40.1, .7, 2.4), (42.0, 1.0, 2.6))
P = IKLIM['yagmur']
def plan():
    U = uzak('yagmur', ANI); K = karsi('yagmur', ANI); N = irmak('yagmur', U + K); B = beri('yagmur', ANI, kaya_=False); C = cerceve('yagmur', ANI, yaprak=.35, ot=1940, dx=50)
    B[0].warp = cayir_warp(760, .0090, ANI)
    GL = kat('p05_golge', lambda tv: tv.dab('leke', np.linspace(306, 334, 7), [1292] * 7, np.linspace(400, 170, 7), np.linspace(58, 24, 7), 0, renk=ramp(np.array([.04]), P['guz']), al=.10), (60, 1230, 600, 1350), 1.5, 3, par=1.0)
    TS = kat('p05_tas', lambda tv: kaya(tv, 196, 1236, 340, 100, P, 21), (0, 1100, 400, 1290), 1.7, 21, par=1.0)
    F = figur('y05', 'arka_ayakta', 352, 1290, 1.42, 'ihtiyar', olcek=2.2, golge=False)
    def poz(t):
        u = .80 * ease_io((t - 37.4) / 1.45, 1.9) * (1 - ease_io((t - 45.08) / 1.1, 1.9)); u += .012 * math.sin(t * 2.1) * (u > .3)
        r = max(0, esinti(t, ANI) - .3); return dict(nefes=nefes(t), bas=lerp(4, 32, ease_io((t - 45.28) / 1.05)) - 6 * ease_io((t - 37.4) / 1.2) * (1 - ease((t - 45.28) / .9)), govde=5 * ease((t - 45.2) / 1.1), **F.uzanma(u), **etek_dalga(t, .5 + 2.2 * r))
    dok = lambda t: dokulen('petal', PETAL_Y, t, (460, 380, 860, 600), lambda x: 846 + 120 * (math.sin(x * 1.7) * .5 + .5), 1.3, demet=((40.15, 54, 1.2),), seed=1, par=.6, boy=12, ruz=-26, dus=50, ani=((40.1, -.75),), suruk=26, son=7.0, omur=18)
    guz = lambda t, k=(440, 480, 1200, 900), n=18, sd=6: dokulen('yapraktek', P['guzyaprak'], t, k, lambda x: 1340 + 300 * (math.sin(x * 2.3) * .5 + .5), 1.5 if n > 9 else 0, demet=((42.0, n, 1.5),), seed=sd, par=1.08, boy=25, ruz=-60, dus=88, salin=60, ani=((42.0, -.9),), son=6)
    su = lambda x, y: y > KIYI_KARSI(x) + 8
    L = U + K + N + [('parcacik', lambda t: halkalar(t, (-60, 832, 1300, 1000), 26, 3, .6, (8, 24), .4, .7, bolge=su)), ('parcacik', lambda t: isilti(t, (-60, 832, 1300, 1000), 34, 5, .6, renk='#C9D4D4', al=.55)), ('parcacik', dok)] + B + [('parcacik', lambda t: halkalar(t, (-300, 1400, 1300, 1900), 100, 8, 1.0, (26, 78), .55, .9, bolge=birikinti)), TS, GL, ('parcacik', guz)] + F.katmanlar(poz) + C[:2] + [('parcacik', lambda t: guz(t, (560, 1020, 1200, 1200), 8, 7))] + C[2:] + [('parcacik', lambda t: dokulen('yapraktek', P['guzyaprak'], t, (900, -160, 2000, 500), 1900, 2.6, demet=((42.0, 12, 1.4),), seed=28, par=1.3, boy=46, ruz=-90, dus=165, salin=64, ani=((42.0, -.7),), son=1)), ('cizim', yagmur(.78, '#CDD8DB', seed=4))]
    kam = lambda t: (438 + 160 * (1 - (1 - min(1, (t - T0) / 9.7)) ** 1.35), 1050 - 24 * (t - T0) / 9.7, 1.12 * math.exp(.155 * (t - T0) / 9.7))
    return Plan('p05', T0, T1, L, Kamera(kam), son_islem=iklim(lambda t: (1.05, 1.01, .95, 1.03, .30)))
OLAYLAR = [(36.7, 'kesme: kıyıda ayakta ihtiyar'), (37.4, 'elini karşı kıyıya uzatır'), (40.1, 'karşı ağaçtan çiçek yaprakları savrulur, nehre düşüp akar'), (42.0, 'sonbahar rüzgârı: çevresinde kuru yapraklar'), (45.08, 'eli iner, başı düşer')]
SES_OLAYLARI = [(37.4, 'kumas', -13.9, 1.2), (40.1, 'ruzgar_esinti', -8.1, 2.2), (42.0, 'ruzgar_esinti', -7.2, 2.6), (42.1, 'yaprak_hisirti', -10.1, 2.0), (45.08, 'kumas', -14.3, 1.0)]
SES_ORTAM = [(36.7, 46.4, 'su_ortam', -12.5, 0.6), (36.7, 46.4, 'yagmur_ortam', -11, 0.3)]
