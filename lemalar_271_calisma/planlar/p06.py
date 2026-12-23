# Plan 6 (ses 46,4 – 55,2) · "Evet, bu zat gibi gençliğin mahiyetini bilmeyen ihtiyarlar, gençliklerini düşünüp teessüf ve tahassürle ağlıyorlar."
# Kıyı boyunca kayalara oturmuş üç ihtiyar, hepsi karşı kıyıya bakar; kamera yanlarından geçer, sonra geri çekilip üçünü birden gösterir.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_a import *; from parca import *
from figur_arka import figur, nefes
from figur_yan import figur as figur_yan
T0, T1 = 46.4, 55.2
ANI = ((53.9, .35, 2.6),)
P = IKLIM['yagmur']
KY_ = 48
KISI = [(196, 1012, 1.22, 47.45, 0.0, (1.0, 1.0, 1.0)), (690, 1028, 1.30, 49.2, 1.3, (.80, .92, 1.10)), (952, 1040, 1.20, 50.45, 2.4, (1.10, .95, .78))]
def plan():
    U = uzak('yagmur', ANI); K = karsi('yagmur', ANI); N = irmak('yagmur', U + K); B = beri('yagmur', ANI, kaya_=False); FG = []
    for i, (x, y, s, te, fz, ton) in enumerate(KISI):
        FG.append(kat(f'p06_kaya{i}', lambda tv, x=x, y=y, i=i: kaya(tv, x + [30, -17, -30][i], y + 66, [256, 222, 238][i], 74, P, 31 + i), (x - 200, y - 40, x + 200, y + 110), 1.9, 31 + i, par=1.0))
        if i == 1:      # ortadaki yandan, birinciye dönük (kadraja önce başı girer): eli yüzünde ağlar
            F = figur_yan('y06y', 'yan_oturan', x, y, s, 'ihtiyar', yon=-1, olcek=2.1, kaya=False, golge=False); PZ = F.POZ
            def poz(t, F=F, PZ=PZ):
                q = dict(F.anahtar(t, [(48.55, PZ['dizde']), (49.15, PZ['egik']), (50.45, PZ['yuzde'])])); h = max(0, math.sin((t - 50.3) * 5.0)) * ease((t - 50.4) / .5); q['nefes'] = nefes(t, 3.2) + .8 * h; q['govde'] = q.get('govde', 0) + .7 * h; q['goz'] = ease((t - 48.9) / .35); return q
            g = F.katmanlar(poz); dis = ('bas', 'goz', '_el', 'ayak')
        else:
            F = figur(f'y06{i}', 'arka_oturan', x, y, s, 'ihtiyar', olcek=2.0, kaya=False, golge=False)
            g = F.katmanlar(lambda t, te=te, fz=fz, i=i: (lambda u: dict(nefes=nefes(t, 3.6 + .3 * i, fz), bas=lerp([2, 0, -2][i], [39, 0, 36][i], u) + 1.0 * math.sin(t * .9 + fz), bas_yan=[3, 0, -5][i], govde=lerp(-1, 15, u), kok=(0, 7 * u)))(ease_io((t - te) / 1.15, 1.9))); dis = ('takke', 'sac', 'ense', 'kulak', 'sakal')
        for k in g:
            if not any(q in k.ad.split('ihtiyar')[-1] for q in dis): k.ton = (lambda c: (lambda t: c))(ton)
        FG += g
    for k in K + N:         # karşı kıyıyı kaydır: ağaç ikinci ile üçüncü ihtiyarın başları arasındaki boşlukta kalır
        if not isinstance(k, tuple): k.ox += KY_; k.warp = (lambda w0: (lambda t: (lambda f: (lambda X, Y: f(X - KY_, Y)))(w0(t))))(k.warp) if k.warp else None
    su = lambda x, y: y > KIYI_KARSI(x - KY_) + 8
    ON = kat('p06_ot', lambda tv: on_ot(tv, 1985, P, 17, (130, 270), yog=.8, v=(.08, .48)), (-420, 1660, 1900, 2030), 1.5, 17, par=1.25, warp=govde_warp((0, 1985), 290, 13, .7, 1.2, ANI))
    L = U + K + N + [('parcacik', lambda t: halkalar(t, (-100, 832, 1400, 1000), 60, 3, .6, (8, 26), .5, 1.0, bolge=su)), ('parcacik', lambda t: isilti(t, (-100, 832, 1400, 1000), 26, 5, .6, renk='#B9C6CC', al=.5))] + B + [('parcacik', lambda t: halkalar(t, (-300, 1400, 1500, 1900), 110, 8, 1.0, (26, 74), .5, 1.0, bolge=birikinti))] + [('parcacik', lambda t: dokulen('yapraktek', P['guzyaprak'], t, (200, 500, 1300, 800), lambda x: 1330 + 260 * (math.sin(x * 2.3) * .5 + .5), .3, demet=((54.05, 4, 1.0),), seed=9, par=1.08, boy=24, ruz=-46, dus=100, salin=44, son=6))] + FG + \
        [ON, ('cizim', yagmur(.8, '#BECBD4', seed=7))]
    def kam(t):     # iki yolculuk da sıfır hız ve sıfır ivmeyle başlar ve biter: yön değişimi ve son durak yumuşak
        mj = lambda x: (lambda q: q ** 3 * (10 - 15 * q + 6 * q * q))(min(1.0, max(0.0, x)))
        u = mj((t - 46.95) / 4.05); v = mj((t - 50.4) / 2.45); w = rampa(t, 52.6, 1.2)
        return (lerp(lerp(125 + 6 * (t - T0), 790, u), 653, v), lerp(998, 968, v), lerp(lerp(1.72, 1.45, u), .875, v) * math.exp(-.007 * w))
    return Plan('p06', T0, T1, L, Kamera(kam), son_islem=iklim(lambda t: (.82, .88, 1.0, .88, .35)))
OLAYLAR = [(46.4, 'kesme ve kıyı boyunca kamera yolculuğu'), (47.45, 'birinci ihtiyarın başı öne düşer'), (49.15, 'ikinci ihtiyar elini yüzüne kapar, ağlar'), (50.45, 'üçüncü ihtiyarın başı düşer; kamera geri çekilip üçünü gösterir')]
SES_OLAYLARI = [(46.55, 'gecis', -12.4, 3.0), (47.5, 'kumas', -15, 0.8), (49.2, 'kumas', -15, 0.8), (50.5, 'kumas', -15, 0.8)]
SES_ORTAM = [(46.4, 55.2, 'yagmur_ortam', -11, 0.65), (46.4, 55.2, 'su_ortam', -12.5, 0.5)]
