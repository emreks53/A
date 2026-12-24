# Plan 4 (ses 27,3 – 36,7) · "Nasıl ki öylelerden birisi ağlayarak demiş:" + Arapça beyit
# Yağmurlu, gri beri kıyıda kayaya oturmuş ihtiyar (yandan) elini yüzüne kapayıp ağlar; ardında nehir ve karşı kıyıda solgun gençlik ağacı.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_a import *; from parca import *
from figur_yan import figur, nefes
T0, T1 = 27.3, 36.7
ANI = ((31.2, .30, 2.8), (35.35, .30, 2.8))
P = IKLIM['yagmur']; KY_ = 110
def plan():
    U = uzak('yagmur', ANI); K = karsi('yagmur', ANI); N = irmak('yagmur', U + K); B = beri('yagmur', ANI, kaya_=False)
    for k in K + N:         # karşı kıyıyı kaydır: ağaç gövdesi takkeye değmesin
        if not isinstance(k, tuple): k.ox += KY_; k.warp = (lambda w0: (lambda t: (lambda f: (lambda X, Y: f(X - KY_, Y)))(w0(t))))(k.warp) if k.warp else None
    KY = kat('p04_kaya', lambda tv: kaya(tv, 326, 1222, 420, 124, P, 21), (60, 1060, 600, 1290), 1.9, 21, par=1.0); KY.oy -= 4.5      # kayanın üstü cübbenin altına girer (arada zemin görünmez)
    ON = kat('p04_ot', lambda tv: on_ot(tv, 1895, P, 15, (150, 300), yog=.8, v=(.08, .48)), (-420, 1540, 1600, 1950), 1.5, 15, par=1.25, warp=govde_warp((0, 1895), 300, 13, .7, 1.2, ANI))
    def ayak_ot(tv):     # ayağın bastığı yer: temas gölgesi + önünden çıkan kuru otlar ve yapraklar
        r = np.random.default_rng(4); tv.dab('leke', [668, 610, 716], [1222, 1226, 1224], [250, 170, 120], [26, 22, 15], 0, renk=ramp(np.array([.02]), P['guz']), al=.62)
    def ayak_ot2(tv):
        r = np.random.default_rng(5); n = 18; x = np.concatenate([r.uniform(520, 604, 9), r.uniform(724, 806, 9)]); y = 1222 + r.uniform(2, 24, n); b = r.uniform(28, 54, n); v = r.uniform(.22, .66, n); s = np.argsort(y); tv.dab('ot', x[s], y[s], b[s], b[s] * .8, r.normal(0, .08, n), c0=ramp(v[s] - .22, P['guz']), c1=ramp(v[s] + .2, P['guz']), piv=(.5, .97)); m = 15; yaprak_sac(tv, r.uniform(540, 800, m), np.sort(r.uniform(1216, 1246, m)), r.uniform(18, 28, m), P, r)
    AO = kat('p04_ayak0', ayak_ot, (480, 1190, 860, 1250), 1.9, 4, par=1.0); AO2 = kat('p04_ayak1', ayak_ot2, (480, 1130, 860, 1270), 1.9, 5, par=1.0, warp=govde_warp((0, 1240), 70, 4, .3, 1.1, ANI))
    F = figur('y04', 'yan_oturan', 330, 1102, 1.9, 'ihtiyar', yon=1, olcek=2.75, kaya=False, golge=False); PZ = F.POZ
    def poz(t):
        d = dict(F.anahtar(t, [(27.9, PZ['dizde']), (28.7, PZ['egik']), (30.2, PZ['yuzde'])]) if t < 32 else F.anahtar(t, [(33.25, PZ['yuzde']), (35.15, PZ['egik']), (36.5, PZ['bas_kalk'])]))
        h = max(0, math.sin((t - 29.9) * 5.2)) * ease((t - 29.9) / .5) * (1 - ease((t - 33.2) / .6))     # sessiz hıçkırık: omuzlarda küçük titreşim
        d['nefes'] = nefes(t, 3.2) + .8 * h; d['govde'] = d.get('govde', 0) + .7 * h; d['goz'] = ease((t - 28.2) / .35) * (1 - ease((t - 35.15) / .5)); return d
    su = lambda x, y: y > KIYI_KARSI(x - KY_) + 8
    L = U + K + N + [('parcacik', lambda t: halkalar(t, (-60, 832, 1300, 1000), 46, 3, .6, (8, 26), .5, 1.0, bolge=su)), ('parcacik', lambda t: isilti(t, (-60, 832, 1300, 1000), 24, 5, .6, renk='#C9D4D4', al=.5))] + B + [('parcacik', lambda t: halkalar(t, (-300, 1400, 1300, 1700), 90, 8, 1.0, (26, 70), .5, 1.0, bolge=birikinti))] + [KY, AO] + F.katmanlar(poz) + [AO2] + \
        [('parcacik', lambda t: dokulen('yapraktek', P['guzyaprak'], t, (790, 300, 1150, 380), lambda x: 1330 + 160 * (math.sin(x * 2.3) * .5 + .5), .8, demet=((31.35, 3, .9), (35.4, 3, .9)), seed=9, par=1.12, boy=26, ruz=-40, dus=112, salin=44, son=6)), ON, ('parcacik', lambda t: dokulen('yapraktek', P['guzyaprak'], t, (760, -160, 1700, 500), 1900, 1.6, seed=26, par=1.3, boy=44, ruz=-70, dus=165, salin=60, son=1)), ('cizim', yagmur(1.0, '#C9D5DA'))]
    kam = lambda t: (590 - 180 * (t - T0) / 9.4, 1050 - 24 * (t - T0) / 9.4, 1.19 * math.exp(.175 * (t - T0) / 9.4))
    return Plan('p04', T0, T1, L, Kamera(kam), son_islem=iklim(lambda t: (.97, .98, 1.0, .94, .35)))
OLAYLAR = [(27.3, 'kesme: yağmurda oturan ihtiyar'), (28.0, 'başı öne düşer'), (28.9, 'eli yüzüne gider, ağlar'), (33.35, 'elini indirir, karşı kıyıya bakar')]
SES_OLAYLARI = [(28.9, 'kumas', -14.3, 1.0), (31.35, 'yaprak_hisirti', -11.9, 1.2), (33.6, 'kumas', -14.8, 1.0)]
SES_ORTAM = [(27.3, 36.7, 'yagmur_ortam', -11, 0.55), (27.3, 36.7, 'su_ortam', -12.5, 0.5)]
