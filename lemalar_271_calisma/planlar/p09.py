# Plan 9 (ses 74,4 – 83,0) · "Ve o gençlik, vazife-i diniyesini bilip sû-i istimal etmeyenlere kıymettar, zevkli bir nimet-i İlahiyedir."
# Meyve yüklü ağacın altında, elinde dolu sepetiyle genç; kamera geri çekilip bütün bahçeyi gösterir: gençlik kıymetli bir nimet. (Görsel nimette kalır.)
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_e import *; from parca import *
from figur_yan import figur, nefes
T0, T1 = 74.4, 83.0
ANI = ((78.6, .4, 2.2),)
CICEK_T = [78.70, 79.06, 79.42]
def meyve_ornek(P, ad, t, ruz, ton=None, n=34, gizle=lambda i, t: 1.0):
    MS = meyve_sprite(P, ad); X, Y, s = MEYVE; my = meyve_yerleri(n, 7); w = agac_warp((X, Y), 480, 3.6, .7, .5, ruz)(t)(X + my[:, 0] * s, Y + my[:, 1] * s); out = []
    for i, (a, b) in enumerate(my):
        g = gizle(i, t)
        if g <= 0: continue
        k, bm, tm = meyve_sec(MS, i, a, b); o = spr(k, X + a * s + w[0][i], Y + b * s + w[1][i], 3 * math.sin(t * 1.3 + i), .52 * s * bm, g, .80, py=-18.0); o.ton = (lambda tm: lambda t: tuple(q * tm for q in (ton(t) if ton else (1, 1, 1))))(tm); out.append((o, t))
    return out
def plan():
    G = genis('gunes', ANI); P = G['P']; N = e_nehir('gunes', G); B = e_beri('gunes', ANI)
    F = figur('y09', 'yan_ayakta', 432, 994, .42, 'genc', yon=-1, par=.80, olcek=2.6, sepet=True, sepet_dolu=True); PZ = F.POZ
    def poz(t):
        d = dict(F.anahtar(t, [(74.75, PZ['tut']), (75.75, PZ['kaldir'])]) if t < 80 else F.anahtar(t, [(82.0, PZ['kaldir']), (83.4, PZ['tut'])])); d['nefes'] = nefes(t); d['bas'] = d.get('bas', 0) + 2 * math.sin(t * .8) - 5 * ease((t - 76.0) / 1.0); return d
    r = np.random.default_rng(12); CK = []
    for j, (xa, xb) in enumerate([(300, 440), (520, 640), (700, 900)]):
        for i in range(9): CK.append((r.uniform(xa, xb), r.uniform(974, 996), r.uniform(22, 34), CICEK_T[j] + .035 * i, ['#FFFDF6', '#F9C9DA', '#FFE9A8', '#DCCBF5'][r.integers(4)], int(r.integers(99))))      # y: sapın çimene girdiği yer
    CK.sort(key=lambda c: c[1])
    def cicekler(t):
        out = []
        for x, y, b, t0, c, i in CK:          # sap dipten uzar, baş sapın ucunda açar
            u = (t - t0) / .26
            if u <= 0: continue
            h = b * (.86 + .30 * ((i * 37) % 10) / 10); us = ease_out(min(1, u / .8), 2); e_ = (((i * 53) % 21) - 10) * .55 + 2.2 * math.sin(t * 2.1 + x * .05); s = max(.02, overshoot(max(0, u - .25) / .75, 1.6)) if u > .25 else 0; a_ = math.radians(e_); L_ = h * us; hx_, hy_ = x + math.sin(a_) * L_, y - math.cos(a_) * L_
            out += [(Yer(Par('leke', i % 4, '#1F4F2A', '#3E7D38'), x, y + 1, b * .62, 0, 1, .22, .40 * us, .80), t), (Yer(Par('yassi', i % 6, '#2F6B35', '#6FAE4C'), (x + hx_) / 2, (y + hy_) / 2, L_ * 1.12, e_ - 90, 1, .115, 1, .80), t)]
            for yn in (-1, 1): out.append((Yer(Par('yapraktek', i % 7, '#2E6E3A', '#86C35A'), x + yn * b * .17, y - b * .15 * us, b * .52 * us, -90 + yn * 48, 1, .42, 1, .80), t))
            if s > 0: out += [(Yer(Par('cicek', i, hx(c) * .74, c), hx_, hy_, b * s, e_, 1, .86, 1, .80), t), (Yer(Par('leke', i, '#B5781E', '#F3C24B'), hx_, hy_, b * .24 * s, 0, 1, .8, 1, .80), t)]
        return out
    par_ = lambda t: 1.0
    ms = lambda t: meyve_ornek(P, 'gunes', t, ANI, ton=lambda t: (par_(t), par_(t), par_(t)))
    KS = kuslar2(); mx_, my_, ms_ = MEYVE; KU = lambda t: kus_gelis(KS, t, [(79.72 + .16 * i, (-420 - 40 * i, 420 + 46 * i), (mx_ + a * ms_, my_ + b * ms_), 1.5 + .08 * i) for i, (a, b) in enumerate([(-60, -424), (44, -452), (128, -352), (-128, -300)])], .80, .80)
    KB = lambda t: kelebek(t, lambda u: (560 + 70 * u + 34 * math.sin(u * 2.1), 960 - 46 * u * .6 - 26 * math.sin(u * 1.6), 24 * math.sin(u * 1.9)), 82.0, '#FFF3D6', boy=26, par=.8) + kelebek(t, lambda u: (650 - 40 * u + 30 * math.sin(u * 1.7 + 1), 948 - 38 * u * .7 - 22 * math.sin(u * 1.9), -18 * math.sin(u * 2.2)), 82.12, '#F9D3E0', boy=22, par=.8, faz=1.0)
    dok = lambda t: dokulen('petal', PETAL_G, t, (440, 520, 740, 640), lambda x: 752 + 40 * (math.sin(x * 1.7) * .5 + .5), 3.6, seed=5, par=.8, boy=10, ruz=16, dus=30, salin=14, son=4)
    def saz(tv):      # sol alt köşede koyu saz öbeği: yakın kıyıyı çerçeveler
        r = np.random.default_rng(21); K = [(0, '#1D150F'), (.4, '#3E2E1A'), (.75, '#6B5228'), (1, '#A98546')]; n = 120; X = 120 + 250 * r.beta(1.0, 2.0, n); H = (560 - .9 * (X - 120)) * r.uniform(.55, 1.0, n); v = r.uniform(.12, .55, n); o = np.argsort(v); tv.dab('otseyrek', X[o], np.full(n, 1990.), H[o] * .62, H[o] * .92, r.normal(.05, .07, n), c0=ramp(v[o] - .14, K), c1=ramp(v[o] + .18, K), piv=(.5, .98))
        for x, h, e in ((168, 560, 26), (214, 520, 44), (262, 440, 34), (142, 470, 6), (306, 356, 46)):
            dal(tv, [(x, 1990), (x + e * .25, 1990 - h * .5), (x + e, 1990 - h)], 4.2, 2.0, K, x); a = math.atan2(-h * .5, e * .75); c, s = math.cos(a), math.sin(a); X = x + e - c * 46; Y = 1990 - h - s * 46; tv.dab('leke', X, Y, 78, 21, a, renk='#3A2115'); tv.dab('kuru', X + 4, Y, 62, 8, a, renk='#7A4A28', al=.8); tv.dab('yassi', X - c * 48, Y - s * 48, 22, 4, a, renk='#6B5228')
    SZ = kat('p09_saz', saz, (0, 1380, 620, 2000), 1.6, 21, par=1.3, warp=govde_warp((0, 1990), 560, 12, .6, 1.0, ANI))
    L = G['uzak'] + [G['zemin'], G['duvar']] + [k for n in G['nesneler'] for k in n[2]] + [('parcacik', dok), ('parcacik', ms), ('parcacik', cicekler)] + F.katmanlar(poz) + [N, ('parcacik', akinti('e_gunes', 'gunes', [(1084, 1132, 28, 34), (1130, 1330, 46, 62, .62), (1328, 1580, 74, 100)], -500, 1700, .80, .68)), ('parcacik', lambda t: isilti(t, (-200, 1090, 1300, 1540), 140, 5, .80, boy=(16, 60), bolge=lambda x, y: not 1130 < y < 1330))] + B + [('parcacik', lambda t: dokulen('petal', PETAL_G, t, (-500, 200, 1000, 1300), 2200, 2.2, seed=37, par=1.15, boy=26, ruz=90, dus=80, son=1, omur=14, salin=42, ani=((78.6, .5),))), SZ]
    def kam(t):
        u = yolculuk((t - 74.95) / 3.7); v = rampa(t, 77.9, 1.4) / 4.1; z = lerp(2.12 * math.exp(.045 * (t - T0)), 1.10, u) * math.exp(-.085 * v); return (lerp(300 + 44 * (t - T0), 440, u) + 190 * v, lerp(962, 948, u) + 4 * v, z)
    return Plan('p09', T0, T1, L, Kamera(kam))
OLAYLAR = [(74.4, 'kesme: genç meyve ağacının altında, sepetini kaldırır'), (74.95, 'kamera vinç gibi geri çekilir, bahçe açılır'), (78.70, 'çiçekler 1'), (79.06, 'çiçekler 2'), (79.42, 'çiçekler 3')]
SES_OLAYLARI = [(74.7, 'kumas', -14.8, 0.9), (75.0, 'gecis', -12.4, 3.2), (78.7, 'filiz', -11.9, 1.0)]
SES_ORTAM = [(74.4, 83.0, 'su_ortam', -12.5, 0.45)]
