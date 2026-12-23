# Plan 10 (ses 83,0 – 89,8) · "Eğer istikamet, iffet, takva beraber olmazsa çok tehlikeleri var."
# Genç, bahçe ile nehir arasındaki dümdüz taş yolda yürür (istikamet). "Beraber olmazsa"da yolun önünden taşlar suya kayar, gedik açılır;
# gök kararır, kabaran nehir o gedikten bahçeye girer (p11'deki taşkın buradan başlar).
import sys, os, copy, cv2; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_d import *; from parca import *; from sel import Su, gok_yansit
from figur_yan import figur, nefes
from parca import _halka
from gedik import Gedik, tas_duvar
T0, T1 = 83.0, 89.8
ANI = ((86.55, 1.1, 2.6), (88.6, .8, 2.4))
GX0, GX1 = 1388, 1662; X0, HIZ, DUR = 150, 150, 87.55; Y0, Y1 = 1000, 1062
kara = lambda t: ease_io((t - 86.55) / 1.7, 1.5)      # göğün kararması
def solan(L, f):
    """Katman grubunu f(t) saydamlığıyla üstte karıştırır."""
    out = []
    for k in L:
        a0 = k.anim; k.anim = (lambda a0: lambda t: (lambda q: None if q <= .003 else dict(a0(t) if a0 else {}, alpha=(a0(t).get('alpha', 1) if a0 else 1) * q))(f(t)))(a0); out.append(k)
    return out
def bas_yolu(x, y):
    """Gencin başının (84–89,8) geçtiği ve durduğu bölge (dünya): burada dalda meyve olmaz."""
    return (640 < x < 1040 and 394 < y < 564) or (1000 < x < 1232 and 380 < y < 584)
def ince_ot(tv, y, P, seed=5, n=300):
    """Ön kenarın kuru otları: her yaprak ayrı, sivrilen kıvrık şerit; gölge yüzü, asıl renk ve ışık damarı."""
    r = np.random.default_rng(seed); X = np.sort(r.uniform(tv.x0, tv.x1, n)); X = X + 16 * gur(X, 0 * X, 46, seed + 4, 2); r.shuffle(X); g = gur(X, 0 * X, 130, seed + 2, 2) * .5 + .5; V = r.uniform(.10, .66, n); o = np.argsort(V + r.uniform(-.12, .12, n))
    for i in o:
        h = lerp(95, 215, g[i]) * r.uniform(.55, 1.15); e = r.normal(.10, .24); w = r.uniform(2.0, 4.2) * (.7 + h / 400); q = np.linspace(0, 1, 16); kiv = r.uniform(.2, .75) * h * e; A = np.stack([X[i] + e * h * .55 * q + kiv * q ** 2.6, y + 14 - h * q + abs(kiv) * .42 * q ** 3], 1); t = tv.pencere(A[:, 0].min() - 9, A[:, 1].min() - 6, A[:, 0].max() + 9, y + 20)
        if t is None: continue
        W_ = w * np.clip(1 - q, 0, 1) ** .72 * (.55 + .9 * np.minimum(1, q * 3)) + .15; v = V[i]; R = P['guz']; c, T, N = serit(A, W_); t.doldur(t.poli(c), ramp(np.array([v]), R)[0]); s_ = 1 if N[8, 0] > 0 else -1
        t.doldur(t.poli(np.concatenate([A - N * (W_ * s_)[:, None], (A - N * (W_ * .15 * s_)[:, None])[::-1]])), ramp(np.array([max(0, v - .20)]), R)[0], .9); t.doldur(t.poli(np.concatenate([A + N * (W_ * .88 * s_)[:, None], (A + N * (W_ * .42 * s_)[:, None])[::-1]])[2:-2]), ramp(np.array([min(1, v + .26)]), R)[0], .8)
UZ = {}      # giren bulutların kadraj dışı başlangıç kayması (kameradan hesaplanır)
def bulut_kay(L, giren):
    """Fırtına bulutları kadraj dışından opak olarak girer; güneşli bulutlar aynı yöne itilir."""
    n = 0
    for k in L:
        if 'bulut' not in k.ad: continue
        a0 = k.anim; n += 1
        if giren: k.anim = (lambda a0, n: lambda t: None if t < 86.20 else (lambda e: dict(a0(t), dx=a0(t)['dx'] + UZ[n] * (1 - e), dy=a0(t).get('dy', 0) - 90 * (1 - e)))(ease_io((t - 86.20) / (2.35 + .18 * n), 1.45)))(a0, n); UZ[n] = lambda cam, k=k, a0=a0: max(300., 540 + (cam[0] - 540) * k.par + 575 / cam[2] - k.ox - a0(86.2)['dx'])
        else: k.anim = (lambda a0: lambda t: (lambda e: dict(a0(t), dx=a0(t)['dx'] - 1300 * e))(ease_io((t - 86.30) / 2.9, 1.5)))(a0)
    return L
def takim(ik):
    P = IKLIM[ik]; U = uzak(ik, ANI); O = bahce_orta(ik, ANI); Z = bahce_on(ik, ANI, yol=tas_yol(Y0, Y1, P), ad='tas', cicek=1.5)
    def ag(tv):
        for x, s, i in ((330, 1.30, 0), (1010, 1.42, 1), (1700, 1.28, 2)):
            tv.dab('leke', [x - 90, x - 20], [992, 990], [460 * s / 1.3, 300], [44, 34], 0, renk=ramp(np.array([.05]), P['cayir']), al=.45); t = tv.pencere(x - 290 * s, 984 - 520 * s, x + 290 * s, 1010)
            if i == 1: tac(t, [(1212, 556, 62, 46, -1), (1258, 612, 62, 50, -1), (1216, 640, 54, 40, -1), (1284, 650, 40, 32, -1)], [(q, ramp(np.array([q * .74]), P['yaprak'])[0]) for q, _ in P['yaprak']], 19 * s, 'yaprak', 1.3, 555, genel=.0)      # tacın deliklerinden arkadaki pembe ağaç görünmesin
            meyve_agaci(t, x, 984, s, P, 160 + i, boy=19, meyve=40, mb=24, haric=bas_yolu, mseed=(None, 105, None)[i])
        for i, (x, g, h) in enumerate([(60, 170, 78), (640, 190, 84), (1330, 180, 80), (2000, 190, 84), (-240, 180, 80)]): cali(tv, x, 990, g, h, P, 180 + i, boy=15, cicek=14)
    A = kat(f'p10_{ik}_agac', ag, (-420, 240, 2200, 1012), 1.5, 160, par=1.0, warp=agac_warp((0, 990), 640, 6, 1.2, .2, ANI))
    def duvar(tv):
        r = np.random.default_rng(8); m = alan_maske(tv, lambda x: 0 * np.asarray(x) + Y1 - 1, None); tv.doldur(m, ramp(np.array([.05]), P['tas'])[0])
        for j, y0 in enumerate((1064, 1090, 1116)):
            x = -930 + 33 * j
            while x < 2420:
                w = r.uniform(60, 108); t = tv.pencere(x - 4, y0 - 4, x + w + 4, y0 + 30)
                if t is not None: tas_duvar(t, x, x + w, y0, y0 + 26, P, (.36, .29, .22)[j] + r.uniform(-.07, .07), r)
                x += w
        n = 260; X = r.uniform(-900, 2400, n); Y = r.choice([1064, 1090], n) + r.uniform(-2, 4, n); B = r.uniform(8, 17, n); v = r.uniform(.12, .42, n); tv.dab('ot', X, Y + 3, B, B * .8, r.normal(0, .3, n), c0=ramp(v - .12, P['cayir']), c1=ramp(v + .12, P['cayir']), piv=(.5, .97), al=.9)
    return U + O, Z, A, kat(f'p10_{ik}_duvar', duvar, (-900, Y1 - 3, 2400, Y1 + 82), 1.7, 8, par=1.0)
def plan():
    a1, z1, g1, d1 = takim('gunes'); a2, z2, g2, d2 = takim('firtina'); PG, PF = IKLIM['gunes'], IKLIM['firtina']
    def su_kat(ik, P, seed):
        def yns(x, y):   # yukarının aynası: ağaçlar, duvar, gök (kaba)
            y = np.asarray(y); v = ss(y, 1010, 1062)[..., None]; w = ss(y, 560, 900)[..., None]; s_ = ramp(np.clip((y + 250) / 900, 0, 1), P['gok']); g = ramp(np.clip(.42 + .16 * gur(x, y, 120, 5, 2), 0, 1), P['cayir']); return ((s_ * (1 - w) + g * w) * (1 - v) + ramp(np.full(y.shape, .30), P['tas']) * v)
        def ciz(tv):
            nehir(tv, lambda x: 0 * np.asarray(x) + 880, lambda x: 0 * np.asarray(x) + 2120, yns, P, seed, sik=1.0, yans=.60, golge_kiyi=0, b0=46, b1=230); x, y = tv.XY()
            if ik == 'gunes':      # duvarın ve ağaçların koyu yansıması: dipte koyu, aşağıya açılır (yazı bu bölgeye gelir)
                d = (1 - ss(y + 26 * gur(x / 4.0 + 0 * y, y + 0 * x, 34, 61, 3), 1225, 1420)) * (.92 + .16 * gur(x / 5.0 + 0 * y, y + 0 * x, 22, 62, 2)); tv.C *= 1 - np.clip(d, 0, 1)[..., None] * (1 - np.array([.45, .635, .735], np.float32))
            else: gok_yansit(tv, 890, 2110, 40, 190, '#868E8E', '#4C493E', 23, .60, ufuk=.62, dilim=((1405, 13, .40), (1575, 17, .42), (1760, 22, .40)))
        return kat(f'p10_{ik}_su', ciz, (-900, 880, 2400, 2100), 1.35, seed, par=1.0)
    S1 = Su(su_kat('gunes', PG, 11), su_warp(1000, .011), 1.0, kopuk='#CFE6EA'); S2 = Su(su_kat('firtina', PF, 11), su_warp(1000, .017, 1.25), 1.0, kopuk='#C9C2AC')
    def yuz(X, t):   # su yüzü: sakin → kabaran, duvarı döven yayvan dalgalar
        k = ease_io((t - 87.55) / 1.7, 1.4); dl = np.zeros_like(X)
        for i, (v, L_, a) in enumerate(((96, 380, 1.0), (66, 250, .55), (132, 560, .8))): ph = ((X - v * t + 97 * i) / L_) % 1.0; dl = dl + a * np.exp(-((ph - .5) / .17) ** 2) * (1 + .25 * gur(X, 0 * X + t * 9, 60, 21 + i, 2))
        return 1112 - 4 * np.sin(X / 90 + t * 1.6) * (1 - .6 * k) - 13 * k - 23 * ease_io((t - 87.9) / 1.7, 1.3) - 7.5 * k * dl - (1 - k) * 4 * dl + 1.8 * np.sin(X / 19 + t * 3.1) + 1.1 * np.sin(X / 7.3 - t * 4.4)
    def su(F, t, cam):
        k = ease((t - 87.6) / 1.2); g = kara(t); kp = lambda X: (1.5 + .9 * k) * np.clip(-.12 + 1.7 * gur(X - 60 * t, 0 * X + t * 14, 34, 8, 3), 0, 1) * (1 - ease((t - 87.75) / .4) * ss(X, 1392, 1430) * (1 - ss(X, 1612, 1650))); S1.ciz(F, t, cam, lambda X: yuz(X, t), kopuk=lambda X: kp(X) * (1 - g), kal=.55)
        if g > .01: S2.ciz(F, t, cam, lambda X: yuz(X, t), kopuk=kp, al=g, kal=.55)
    F = figur('y10', 'yan_yuruyen', X0, 1034, 1.3, 'genc', olcek=1.9)
    def poz(t):
        d = F.yuruyus(t, HIZ, t0=80.0, t_dur=DUR); u = ease_io((t - 87.6) / .8); d['nefes'] = nefes(t) * (.4 + .6 * u); d['bas'] = d.get('bas', 0) * (1 - u) + 13 * u; d['govde'] = d.get('govde', 0) - 2.5 * u; return d
    FK = F.katmanlar(poz)
    for k in FK: k.ton = lambda t: tuple(lerp(1, q, kara(t)) for q in (.80, .82, .88))
    ON = [kat(f'p10_ot_{ik}', lambda tv, P=P: ince_ot(tv, 1850, P, 5, 420), (-900, 1600, 2400, 1880), 2.0, 5, par=1.22, warp=govde_warp((0, 1856), 300, 14, .4, 1.2, ANI)) for ik, P in (('gunes', PG), ('firtina', PF))]
    yap = lambda t: dokulen('yapraktek', ['#5C8A4A', '#8FBF5A', '#C9D98A'], t, (200, 420, 2100, 700), lambda x: 1040 + 60 * (math.sin(x * 2.1) * .5 + .5), .4, demet=((86.6, 34, 1.8), (88.6, 18, 1.0)), seed=8, par=1.0, boy=19, ruz=70, dus=80, salin=30, ani=((86.55, .9),), son=3)
    GED = Gedik(PG, PF, kara); gx = 1518.0
    dil_w = lambda t: 118 + 400 * ease_io((t - 88.24) / 1.8, 1.3); dil_h = lambda t: 46 * ease_io((t - 88.22) / 1.55, 1.25)
    def dil(X, t):      # çayıra yayılan suyun arka kıyısı
        q = np.clip(1 - np.abs((X - gx) / dil_w(t)) ** 4, 0, 1) ** .5; return 1004 - dil_h(t) * q * np.clip(.74 + .30 * gur(X, 0 * X + t * 2.5, 190, 5, 2) + .10 * gur(X, 0 * X + t * 4, 46, 7, 2), .3, 1.1) - 1.0 * np.sin(X / 13 + t * 4) * (q > 0)      # çimen arasına giren alçak parmaklar
    def gedik_su(Fr, t, cam):      # su kırığın yamacına dil gibi tırmanır, sonra çayıra yayılır
        k2 = ease_io((t - 87.62) / .85, 1.5); g = max(.02, kara(t)); xv = lambda X: (X - gx) / 142
        if k2 > .01: S2.ciz(Fr, t, cam, lambda X: 1118 - 115 * np.clip(k2 * 1.22 - .30 * (1 - k2 * .8) * xv(X) ** 2, 0, 1) + 1.6 * np.sin(X / 8 + t * 5) + 1.0 * np.sin(X / 3.6 - t * 6) + 5 * (1 - k2) * gur(X, 0 * X + t * 9, 26, 4, 2), kopuk=lambda X: 2.0 * np.clip(-.05 + 1.8 * gur(X, 0 * X + t * 20, 15, 9, 2), 0, 1) * (1 - ease((t - 88.02) / .16)), xa=1356, xb=1692, ya=1132, al=g, kal=.5)
        if dil_h(t) > .8: S2.ciz(Fr, t, cam, lambda X: dil(X, t), kopuk=lambda X: 1.9 * np.clip(-.12 + 1.9 * gur(X, 0 * X + t * 6, 26, 8, 3), 0, 1) * ease((dil_h(t) - 8) / 14), xa=gx - dil_w(t), xb=gx + dil_w(t), ya=1004.5, al=g, kal=.5)
    AKIM = [(lambda r: (r.uniform(-1, 1) * .96, r.uniform(1.7, 2.6), r.random(), r.uniform(.16, .30), r.uniform(1.6, 4.6), i % 5 < 3))(np.random.default_rng(700 + i)) for i in range(38)]
    SOL = [(1404, 998), (1404, 1016), (1388, 1016), (1388, 1037), (1420, 1037), (1420, 1063), (1396, 1063), (1396, 1090), (1432, 1090), (1432, 1120)]; SAG = [(1640, 998), (1640, 1016), (1662, 1016), (1662, 1037), (1628, 1037), (1628, 1063), (1650, 1063), (1650, 1090), (1610, 1090), (1610, 1120)]
    def akis(Fr, t, cam):      # boğazda daralan, çayırda yelpaze gibi açılan yumuşak akış darbeleri; duvar uçlarının suya düşen gölgesi
        k = ease((t - 87.92) / .55)
        if k <= .01: return
        cx, cy, z = cam; ek = lambda x, y: ((np.asarray(x) - cx) * z + FW / 2, (np.asarray(y) - cy) * z + FH / 2); h, w = dil_h(t), dil_w(t); x0, y0 = ek(gx - 560, 930); x1, y1 = ek(gx + 560, 1126); x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(FW, int(x1)), min(FH, int(y1))
        if x1 - x0 < 8 or y1 - y0 < 8: return
        AC, KO, GO = (np.zeros((y1 - y0, x1 - x0), np.uint8) for _ in range(3)); pol = lambda M, X, Y, a: cv2.fillPoly(M, [np.round((np.stack(ek(X, Y), 1) - (x0, y0)) * 16).astype(np.int32)], int(a), cv2.LINE_AA, 4)
        ust = min(1.0, .55 + .45 * min(1.0, h / 20))
        for s_, per, f0, ln, en, ac in ():      # (dikey akış çizgileri kaldırıldı: akışı içeri süzülen köpükler gösterir)
            u = ((t + 9) / per + f0) % 1.0; bs = u * (1 + ln); q = np.linspace(max(0, bs - ln), min(1, bs), 15) * ust; co = math.sqrt(1 - .80 * s_ * s_); ac_ = max(0, w * .90 - 104)
            if q[-1] - q[0] < .02: continue
            Q = np.array([(s_ * 122 - 215, 1128), (s_ * 112 - 112, 1108), (s_ * 105 - 40, 1072), (s_ * 104 - 4, 1032), (s_ * (106 + .10 * ac_), 1000 - h * .28 * co), (s_ * (110 + .36 * ac_), 1000 - h * .60 * co), (s_ * (112 + .70 * ac_), 1000 - h * .78 * co), (s_ * (112 + ac_), 1000 - h * .84 * co)]); yl = egri(Q, 60); X = gx + np.interp(q, np.linspace(0, 1, 60), yl[:, 0]); Y = np.interp(q, np.linspace(0, 1, 60), yl[:, 1]); A = np.stack([X, Y], 1); g_ = np.linspace(0, 1, 15); W_ = en * np.sin(np.pi * g_) ** .8 * 1.1 + .05; c, _, _ = serit(A, W_); pol(AC if ac else KO, c[:, 0], c[:, 1], 255 * (.36 if ac else .42) * k * math.sin(math.pi * u) ** .6)
        for S_, d in ((SOL, 9), (SAG, -9)): S_ = np.array(S_, float); pol(GO, np.concatenate([S_[:, 0] - d, S_[::-1, 0] + d]), np.concatenate([S_[:, 1], S_[::-1, 1]]), 150 * k)
        AC, KO = (cv2.GaussianBlur(M, (0, 0), 1.7 * z) for M in (AC, KO)); KP = np.zeros_like(AC); y_e = float(np.mean(yuz(np.linspace(1410, 1630, 9), t))) + 1; GO = cv2.GaussianBlur(GO, (0, 0), 2.6 * z); R = Fr[y0:y1, x0:x1]; g = kara(t)
        for i in range(26):      # eşikten içeri, çayıra doğru süzülen ince kesik köpükler
            rr = np.random.default_rng(900 + i); per = rr.uniform(1.5, 2.6); u = ((t + 5) / per + rr.random()) % 1.0; s_ = rr.uniform(-1, 1); y = lerp(y_e - 4, 1003 - h * .72, u ** .9); d = max(0.0, (1004 - y) / max(8.0, h)) if h > 6 else 0.0; x = gx + s_ * (112 + d * max(0, w * .74 - 112)) + 5 * math.sin(t * 2 + i); L_ = rr.uniform(16, 40) * (1 - .40 * u + .5 * d) * (1 - .35 * abs(s_) * (d == 0))
            q_ = egri([(x - L_, y + 1.0 * math.sin(t * 4 + i)), (x - L_ * .3, y - .7), (x + L_ * .4, y + .6), (x + L_, y - .4)], 16); c, _, _ = serit(q_, (1.15 - .35 * u) * np.sin(np.linspace(0, math.pi, 16)) ** .7 * (1 + .5 * np.sin(np.linspace(0, 9, 16) + i)) + .05); pol(KP, c[:, 0], c[:, 1], 255 * .50 * k * math.sin(math.pi * u) ** .8)
        KP = cv2.GaussianBlur(KP, (0, 0), .7 * z)
        ys = (np.arange(y0, y1) + .5 - FH / 2) / z + cy; k2 = ease_io((t - 87.62) / .85, 1.5); XX = (np.arange(x0, x1) + .5 - FW / 2) / z + cx; on = 1118 - 115 * np.clip(k2 * 1.22 - .30 * (1 - k2 * .8) * ((XX - gx) / 142) ** 2, 0, 1); on = np.where(h > .8, np.minimum(on, dil(XX, t)), on); on = np.where((np.abs(XX - gx) > 150) & (h <= .8), 1e4, on); ic = np.clip((ys[:, None] - on[None] - 2) / 5, 0, 1)
        for M, c in ((GO, '#35322A'), (KO, '#57544A'), (AC, '#A3ABAA'), (KP, '#D9DAD0')): a = (M / 255.0 * ic * g)[..., None].astype(np.float32); R += (hx(c).astype(np.float32) - R) * a
    sicra = GED.sicrama(yuz)
    a1 = bulut_kay(a1, False); fb = [k for k in a2 if 'bulut' in k.ad];
    for k in fb:      # arkadaki bulutun ucu öndekinin düz tabanının altına kopuk bir topak gibi sarkmasın
        if k.ad.endswith('bulut0'): k.anim = (lambda a0: lambda t: dict(a0(t), dy=-84))(k.anim)
    fg = [k for k in a2 if 'bulut' not in k.ad]; ig = next(i for i, k in enumerate(fg) if 'gok' in k.ad); ilk = [i for i, k in enumerate(a1) if 'dag1' in k.ad][0]
    sg_ = solan(fg, kara); gok2 = [k for k in sg_ if 'gok' in k.ad]; bul1 = [k for k in a1 if 'bulut' in k.ad]; gok1 = [k for k in a1 if 'gok' in k.ad]; yer1 = [k for k in a1 if 'gok' not in k.ad and 'bulut' not in k.ad]; yer2 = [k for k in sg_ if 'gok' not in k.ad]
    L = gok1 + gok2 + bul1 + bulut_kay(fb, True) + [q for p in zip(yer1, yer2) for q in p] + [z1] + solan([z2], kara) + [g1] + solan([g2], kara) + [d1] + solan([d2], kara) + GED.OYUK + [('cizim', gedik_su), ('cizim', akis)] + GED.katmanlar() + FK + [('parcacik', yap), ('cizim', su), ('parcacik', sicra), ('parcacik', akinti('p10_g', 'gunes', [(1136, 1200, 26, 44, .34), (1198, 1330, 38, 70, .34), (1328, 1520, 52, 104), (1518, 1860, 66, 150)], -900, 2400, 1.0, .5, al_fn=lambda t: 1 - kara(t))), ('parcacik', akinti('p10_f', 'firtina', [(1136, 1200, 60, 44), (1198, 1330, 82, 70, .7), (1328, 1520, 110, 104), (1518, 1860, 140, 150)], -900, 2400, 1.0, .6, al_fn=kara)), ('parcacik', lambda t: isilti(t, (-300, 1360, 2100, 1800), 60, 5, 1.0, boy=(40, 110), al=.8 * (1 - .7 * kara(t)), hiz=16)), ('parcacik', lambda t: halkalar(t, (-100, 1130, 2100, 1800), 150, 3, 1.0, (18, 74), .5, lambda t: ease((t - 88.95) / .8)))] + ON[:1] + solan(ON[1:], kara) + [('cizim', yagmur(lambda t: .85 * ease((t - 88.95) / .85), '#CBD6DA', egim=.22, seed=13))]
    def kam(t):
        x = X0 + _yol(F, t); u = ease_io((t - 83.2) / 4.0, 1.3); v = ease_io((t - 86.5) / 3.3, 1.2); return (x + lerp(96, 128, u) + 24 * v, lerp(944, 966, v), lerp(1.16, 1.05, u) * math.exp(.02 * (t - T0)) * lerp(1, 1.05, v))
    for n in list(UZ):
        if callable(UZ[n]): UZ[n] = UZ[n](kam(86.2))
    return Plan('p10', T0, T1, L, Kamera(kam), son_islem=iklim(lambda t: (lerp(1, .94, kara(t)), lerp(1, .96, kara(t)), 1.0, lerp(1, .93, kara(t)), .30 * kara(t))))
_Y = {}
def _yol(F, t):
    k = round(t, 3)
    if k not in _Y: _Y[k] = float(np.mean([F.yuruyus(t + d, HIZ, t0=80.0, t_dur=DUR)['kok'][0] for d in np.linspace(-.45, .45, 9)]))
    return _Y[k]
OLAYLAR = [(83.0, 'kesme: genç dümdüz taş yolda yürür'), (86.55, 'yolun önünden taşlar suya kayar, gedik açılır; gök kararır'), (87.65, 'nehir kabarır, su gedikten bahçeye girer; genç durur'), (88.95, 'ilk yağmur')]
SES_OLAYLARI = [(86.55, 'ruzgar_esinti', -7.6, 2.6), (86.70, 'tas_dusme', -9.6, 1.6), (87.65, 'tasma', -8.6, 2.1)]
SES_ORTAM = [(83.0, 86.6, 'su_ortam', -12.5, 0.5), (86.6, 89.8, 'su_ortam', -11.0, 0.8), (88.95, 89.8, 'yagmur_ortam', -11, 0.6)]
