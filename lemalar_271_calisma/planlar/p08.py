# Plan 8 (ses 63,5 – 74,4) · "ibadete ve hayrata ve ticaret-i uhreviyeye sarf edilse; en kuvvetli bir vesile-i ticaret ve güzel ve şirin bir vasıta-i hayrattır."
# Genç, bahçede seccadesinde diz çökmüş; toprağa bir tohum bırakır. Tohum filizlenir, büyük bir meyve ağacı olur; kuşlar gelir (dünya, âhiretin mezraası).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_d import *; from parca import *
from figur_yan import figur, nefes
T0, T1 = 63.5, 74.4
ANI = ((71.4, .45, 2.4),)
P = IKLIM['gunes']; GX, GY, GS = 330, 1046, 1.36; AX, AY, AS = 800, 1042, 1.72     # genç; ağaç
TK = 52          # toprak tarhın sağa kayması
SX0, SX1 = GX - 176, GX + 348          # seccade: arka uç (ayak ucu), ön uç (secde yeri + mihrap)
def seccade(tv):
    """Çimene düzgün serilmiş seccade (yandan-üstten bakış): bordo zemin, krem bordür, sade geometrik desen; saçaklar iki uçta."""
    x0, x1, y0, y1 = SX0, SX1, 1016, 1072; e = 26; C = lambda a, b: (x0 + (x1 - x0) * a + e * (1 - b) * (1 - 2 * a), y0 + (y1 - y0) * b); q = lambda *A: np.array([C(*p) for p in A]); r = np.random.default_rng(3); D_ = lambda a0, a1, b0, b1: np.array([C(a, b0) for a in np.linspace(a0, a1, 12)] + [C(a, b1) for a in np.linspace(a1, a0, 12)])
    tv.doldur(tv.poli(np.array([C(0, .55) + np.array([-9, 0]), C(0, 1) + np.array([-7, 5.5]), C(1, 1) + np.array([12, 5.5]), C(1, .2) + np.array([13, 3]), C(1, .2), C(0, .55)]), 1.3), ramp(np.array([.02]), P['cayir'])[0], .62)          # kenara paralel temas gölgesi
    for u in (0, 1):
        n = 30; b = r.uniform(0, 1, n); p = np.array([C(u, k) for k in b]); tv.dab('yassi', p[:, 0] + (9 if u else -9), p[:, 1], 20, 2.4, r.normal(0, .12, n), renk=ramp(r.uniform(.6, 1, n), ['#8F7B5C', '#EFE2C4']))
    for a0, a1, b0, b1, R in ((0, 1, 0, 1, ['#4A1420', '#7C2632']), (.025, .975, .07, .93, ['#B79A68', '#EBD9AE']), (.045, .955, .13, .87, ['#5B1826', '#8E2E3A']), (.10, .90, .24, .76, ['#CDB07A', '#F1E2BC']), (.112, .888, .28, .72, ['#1F4A50', '#34727A'])):
        M = tv.poli(D_(a0, a1, b0, b1)); tv.doldur(M, ramp(np.array([.4]), R)[0]); n = 84; a, b = r.uniform(a0, a1, n), r.uniform(b0, b1, n); p = np.array([C(i, j) for i, j in zip(a, b)]); tv.dab('yassi', p[:, 0], p[:, 1], 40, 5, 0, renk=ramp(np.clip(.35 + .4 * a + r.normal(0, .12, n), 0, 1), R), kil=.12, maske=M)
    for a in np.linspace(.15, .645, 9): p = C(a, .5); tv.dab('yapraktek', p[0] - 9, p[1], 18, 11, 0, renk='#EBD9AE'); tv.dab('yapraktek', p[0] + 9, p[1], 18, 11, math.pi, renk='#D9BE8A'); tv.dab('leke', p[0], p[1], 5, 3.5, 0, renk='#8E2E3A')
    # mihrap: ön uca bakan sade sivri kemer
    def kemer(a0, a1, a2, h): u = np.linspace(0, 1, 14); ust = [C(a1 + (a2 - a1) * k, .5 - h * (1 - k ** 1.7) * (1 - .10 * k)) for k in u]; return np.array([C(a0, .5 - h)] + ust + [C(a1 + (a2 - a1) * k, .5 + h * (1 - k ** 1.7) * (1 - .10 * k)) for k in u[::-1]] + [C(a0, .5 + h)])
    def yuz(Q, R, v=.4, n=26, l=26): M = tv.poli(Q); tv.doldur(M, ramp(np.array([v]), R)[0]); X = r.uniform(Q[:, 0].min(), Q[:, 0].max(), n); Y = r.uniform(Q[:, 1].min(), Q[:, 1].max(), n); tv.dab('yassi', X, Y, l, 5, 0, renk=ramp(np.clip(v + r.normal(0, .12, n), 0, 1), R), kil=.12, maske=M)
    KR = ['#CDB07A', '#F1E2BC']; BR = ['#5B1826', '#8E2E3A']; yuz(D_(.690, .888, .28, .72), BR); yuz(D_(.690, .697, .28, .72), KR); yuz(kemer(.697, .775, .884, .215), KR); yuz(kemer(.697, .772, .868, .165), ['#1F4A50', '#34727A']); p = C(.755, .5); tv.dab('yapraktek', p[0] + 9, p[1], 30, 13, 0, renk='#EBD9AE'); tv.dab('yapraktek', p[0] - 7, p[1], 14, 9, math.pi, renk='#D9BE8A')
    for a in np.linspace(.045, .955, 34):
        for b in (.185, .815): p = C(a, b); tv.dab('leke', p[0], p[1], 6, 3.2, 0, renk='#E4CD9B')
    X = np.array([.03, .05, .17, .31, .33, .47, .60, .62, .64, .79, .93, .95, .985]); X = SX0 + (SX1 - SX0) * X; n = len(X); v = r.uniform(.35, .6, n); b = r.uniform(11, 19, n); tv.dab('ot', X, y1 + r.uniform(4, 8, n), b, b * .95, r.normal(0, .1, n), c0=ramp(v - .22, P['cayir']), c1=ramp(v + .18, P['cayir']), piv=(.5, .97))          # kenara binen otlar
def tarh(tv):
    """Seccadenin önünde yumuşak, sürülmüş toprak."""
    r = np.random.default_rng(6); f = lambda x: 1022 + 5 * np.sin(np.asarray(x) / 47.); g = lambda x: 1080 + 6 * np.sin(np.asarray(x) / 63. + 1); R = [(0, '#2B1A12'), (.35, '#4A2F20'), (.7, '#7A5236'), (1, '#A97C54')]; x, y = tv.XY(); M = alan_maske(tv, f, g, 3, 5, 1.2) * ss(x + 6 * np.sin(y / 7.), 640 + TK, 660 + TK) * (1 - ss(x + 8 * np.sin(y / 9.), 936 + TK, 960 + TK)); M = M.astype(np.float32); tv.doldur(M, ramp(np.array([.3]), R)[0]); n = 1500; X = r.uniform(630, 970, n) + TK; Y = r.uniform(1012, 1092, n); v = np.clip(.42 + .30 * np.sin((X + Y * 1.2) / 8.2) * .8 + r.normal(0, .08, n) - .18 * ss(np.abs(Y - 1050), 18, 34), 0, 1)
    tv.dab('yassi', X, Y, r.uniform(10, 26, n), r.uniform(4, 7, n), r.normal(.9, .2, n), renk=ramp(v, R), kil=.12, maske=M); n = 60; X = r.uniform(660, 940, n) + TK; Y = r.uniform(1026, 1080, n); B = r.uniform(4, 11, n); tv.dab('tas', X, Y, B, B * .75, 0, c0=ramp(np.full(n, .25), R), c1=ramp(np.full(n, .85), R))
    n = 170; f_ = r.uniform(0, 6.28, n); X = 800 + TK + 160 * np.cos(f_) + r.normal(0, 5, n); Y = 1051 + 31 * np.sin(f_) + r.normal(0, 3, n); s = np.argsort(Y); v = r.uniform(.3, .7, n); b = r.uniform(14, 30, n); tv.dab('ot', X[s], Y[s], b[s], b[s] * .85, 0, c0=ramp(v - .2, P['cayir']), c1=ramp(v + .2, P['cayir']), piv=(.5, .97))
SAP = [(0, '#3E6B33'), (.6, '#7DB050'), (1, '#CDE48A')]
def filiz_sap(tv): dal(tv, [(0, 1), (-.8, -10), (-.4, -24), (3, -39)], 3.3, 1.0, SAP, 1)
def filiz_yaprak(tv):
    for th, l in ((-.55, 34), (-2.55, 32)): tv.dab('yapraktek', 3 + 15 * math.cos(th), -38 + 15 * math.sin(th), l, 17, th, c0='#4F9142', c1='#C6E56F')
    tv.dab('yapraktek', 4, -48, 20, 9, -1.35, c0='#7DB84C', c1='#E3F29A')
def kabarti(tv):
    """Filizin dibinde kabaran küçük toprak öbeği (yerel, tepe ~(0,0))."""
    r = np.random.default_rng(12); R = [(0, '#2B1A12'), (.35, '#4A2F20'), (.7, '#7A5236'), (1, '#A97C54')]; ust = lambda x: 9 - 17 * np.maximum(0, 1 - (np.asarray(x) / 34) ** 2) ** 1.4; x = np.linspace(-34, 34, 40); tv.dab('leke', 2, 10, 76, 11, 0, renk=ramp(np.array([.08]), R), al=.45); al_ = 9 + 3.5 * np.sqrt(np.maximum(0, 1 - (x / 34) ** 2)); M = tv.poli(np.concatenate([np.stack([x, ust(x) + .7 * np.sin(x * 1.1)], 1), np.stack([x, al_], 1)[::-1]]), .25); tv.doldur(M, ramp(np.array([.5]), R)[0])
    n = 230; X = r.uniform(-34, 34, n); k = r.random(n); Y = ust(X) + (9 + 3 - ust(X)) * k; v = np.clip(.80 - .52 * k + .004 * X + r.normal(0, .07, n), .1, 1); tv.dab('yassi', X, Y, r.uniform(5, 11, n), r.uniform(2.2, 3.6, n), np.sign(X) * .45 * np.abs(X) / 34 + r.normal(0, .25, n), renk=ramp(v, R), kil=.10, maske=M); n = 10; X = r.uniform(-26, 26, n); Y = ust(X) + r.uniform(1, 9, n); B = r.uniform(3, 6, n); tv.dab('tas', X, Y, B, B * .75, 0, c0=ramp(np.full(n, .28), R), c1=ramp(np.full(n, .92), R))
def koyu_cim(tv):
    """Mana yazısının ardındaki çimen: çiçeklerin üstüne binen, biraz daha koyu ot tutamları; kenarları seyrelir."""
    r = np.random.default_rng(77); g = lambda x, y: np.sqrt(((x - 690) / 470) ** 2 + ((y - 1206) / 128) ** 2) + .16 * gur(x, y * 2, 90, 8, 2); X_, Y_ = tv.XY(); M = (1 - ss(g(np.broadcast_to(X_, (tv.H, tv.W)).ravel(), np.broadcast_to(Y_, (tv.H, tv.W)).ravel()).reshape(tv.H, tv.W), .25, 1.10)).astype(np.float32); tv.doldur(M, ramp(np.array([.20]), P['cayir'])[0], .26)
    n = 5200; X = r.uniform(150, 1250, n); Y = r.uniform(1086, 1350, n); q = r.random(n) < 1 - ss(g(X, Y), .30, 1.10); X, Y = X[q], Y[q]; i = np.argsort(Y); X, Y = X[i], Y[i]; n = len(X); B = .062 * (Y - 640) * r.uniform(.8, 1.35, n); o = np.maximum(.25, (Y - 640) / 400); v = .53 - .075 + .85 * (.20 * gur(X / o, Y * 3.2 / o, 150, 27, 3) + .08 * gur(X / o, Y * 3 / o, 32, 30, 2)) + r.normal(0, .05, n)
    tv.dab('ot', X, Y, B, B * r.uniform(.8, 1.15, n), r.normal(0, .06, n), c0=ramp(v - .18, P['cayir']), c1=ramp(v + .14, P['cayir']), piv=(.5, .97), al=.94)
def buyu(t):   # 0..1 ağaç büyümesi (68,6 → 71,1)
    return ease_io((t - 68.6) / 2.55, 1.7)
def plan():
    U = uzak('gunes', ANI); O = bahce_orta('gunes', ANI); Z = bahce_on('gunes', ANI, ad='sade', golge=((AX - 150, 1062, 420, 60, .0),), cicek=2.0)
    S = kat('p08_seccade', seccade, (SX0 - 60, 980, SX1 + 60, 1110), 2.3, 3, par=1.0); T = kat('p08_tarh', tarh, (610 + TK, 990, 990 + TK, 1110), 2.3, 6, par=1.0); F_ = [kat('p08_filizsap', filiz_sap, (-14, -50, 18, 12), 5.0, 7, kagit=0), kat('p08_filizyaprak', filiz_yaprak, (-40, -80, 50, -10), 4.0, 7, kagit=0)]; KBR = kat('p08_kabarti', kabarti, (-46, -16, 46, 26), 3.4, 12, kagit=0); KC = kat('p08_koyucim', koyu_cim, (90, 1040, 1300, 1370), 1.45, 77, par=1.0)
    GL = kat('p08_golge', lambda tv: tv.dab('leke', [AX - 140, AX - 60, AX - 230], [1066, 1058, 1074], [560, 420, 330], [62, 46, 40], 0, renk=ramp(np.array([.05]), P['cayir']), al=.34), (AX - 480, 1000, AX + 260, 1130), 1.0, 5, par=1.0, anim=lambda t: (lambda g: dict(sx=.08 + .92 * g, sy=.3 + .7 * g, px=AX, py=1050, alpha=ease(g * 2)))(buyu(t)))
    A = (AX, AY); w = lambda f, g: agac_warp(A, 820, g, 1.3, f, ANI); bx = (AX - 400, 180, AX + 400, 1070); K = _kume = [(AX + a * AS, AY + b * AS, rx * AS, ry * AS, z) for a, b, rx, ry, z in M_KUME]; TA = []
    OE = lambda g: .15 + .85 * g ** 1.12; OB = lambda g: .19 + .81 * g          # ağacın eni ve boyu (başlangıçta filiz kadar)
    def olc(t, gec=0.0, tepe=1.0): g = ease_io((t - 68.6 - gec) / (2.55 - gec), 1.7); return g
    GV = kat('p08_govde', lambda tv: meyve_agaci(tv, AX, AY, AS, P, parca='govde'), bx, 1.75, 60, par=1.0, warp=w(0, 6), anim=lambda t: None if t < 68.6 else dict(sx=OE(buyu(t)), sy=OB(buyu(t)), px=AX, py=AY, alpha=ease((t - 68.78) / .36)))          # gövde filizin sapı üstünde, yapraklar açıldıktan sonra belirir
    sira = np.argsort([k[4] for k in K], kind='stable'); R2 = [(p, ramp(np.array([p * .72]), P['yaprak'])[0]) for p, _ in P['yaprak']]
    for n, i in enumerate(sira):
        k = K[i]; arka = k[4] < 0; uzk = abs(k[0] - AX) / AS / 160 + (AY - k[1]) / AS / 460
        def an(t, k=k, gc=.18 * uzk):      # yaprak öbeği: gövdeyle birlikte büyür, dalları baştan örter
            g = buyu(t); h = ease_io((t - 68.6 - gc) / .62, 1.6) * (.40 + .60 * g ** .9)
            if t < 68.6 or h <= .01: return None
            cx, cy = AX + (k[0] - AX) * OE(g), AY + (k[1] - AY) * OB(g); return dict(dx=cx - k[0], dy=cy - k[1], sx=h, sy=h, px=k[0], py=k[1])
        TA.append((arka, kat(f'p08_kume{i}', lambda tv, k=k, arka=arka, i=i: tac(tv, [k], R2 if arka else P['yaprak'], 23 * AS, 'yaprak', 1.05, 300 + i, genel=.0), (k[0] - k[2] * 1.4 - 20, k[1] - k[3] * 1.5 - 20, k[0] + k[2] * 1.4 + 20, k[1] + k[3] * 1.5 + 20), 1.75, 300 + i, par=1.0, warp=w(.3 * n, 8), anim=an)))
    def meyve_boya(tv, j):
        meyve_ciz(tv, 0, 0, 40, P, [.5, .7, .85][j % 3])
        if j > 2: meyve_yaprak(tv, 0, 0, 40, P, 70 + j)
    MS = [kat(f'p08_meyve{j}', lambda tv, j=j: meyve_boya(tv, j), (-44, -54, 54, 44), 2.4, 9 + j, kagit=0) for j in range(6)]; MY = meyve_yerleri(33, 6); GR = np.argsort(MY[:, 0] * .3 + MY[:, 1]); TG = [70.56, 70.94, 71.32]
    def meyveler(t):
        out = []; wf = w(.4, 8)(t); g_ = buyu(t); X = AX + MY[:, 0] * AS * OE(g_); Y = AY + MY[:, 1] * AS * OB(g_); dx, dy = wf(X, Y)          # taç büyürken meyve de onunla taşınır
        for n, i in enumerate(GR):
            t0 = TG[n % 3] + .012 * (n // 3) * 2; u = (t - t0) / .30
            if u <= 0: continue
            bm, tm, yp = meyve_ozellik(int(i), MY[i, 0], MY[i, 1]); k = MS[(int(i) * 7) % 3 + (3 if yp else 0)]; s = overshoot(u, 1.5) * .92 * bm; o = Yer.__new__(Yer); o.seviyeler, o.ox, o.oy, o.par, o.gorunur, o.ekran, o.ad, o.warp, o.ton = k.seviyeler, k.ox, k.oy, 1.0, None, False, 'm', None, (lambda t, q=float(tm): (q, q, q)); o.d = dict(dx=float(X[i] + dx[i]), dy=float(Y[i] + dy[i]), rot=4 * math.sin(t * 1.3 + i), sx=max(.01, s), sy=max(.01, s), alpha=1.0, px=0.0, py=-18.0); out.append((o, t))
        return out
    def ornek(k, x, y, sx, sy, rot=0.0, al=1.0, ton=None): o = Yer.__new__(Yer); o.seviyeler, o.ox, o.oy, o.par, o.gorunur, o.ekran, o.ad, o.warp, o.ton = k.seviyeler, k.ox, k.oy, 1.0, None, False, 'f', None, ton; o.d = dict(dx=float(x), dy=float(y), rot=rot, sx=max(.01, sx), sy=max(.01, sy), alpha=al, px=0.0, py=0.0); return o
    def filizler(t):          # filiz hiç küçülmez: sapı kalınlaşıp kahverengileşir ve gövdeye karışır, yaprakları açılan taca katılır
        u = (t - 67.4) / .42
        if u <= 0: return []
        e = ease((t - 68.6) / .55); s = overshoot(u, 1.7) * 2.5 * (.65 + .35 * ease((t - 67.75) / .8)) * (1 + .34 * ease_io((t - 68.6) / 1.1, 1.6)); ro = 3 * math.sin(t * 2.1) * (1 - e); r_ = AY + 3; out = []; a1 = 1 - ease((t - 69.02) / .34); a2 = 1 - ease((t - 69.2) / .55)
        if a1 > 0: out.append((ornek(F_[0], AX, r_, s * (1 + .18 * e), s, ro, a1, lambda t: (1 + .06 * e, 1 - .46 * e, 1 - .34 * e)), t))
        if a2 > 0: out.append((ornek(F_[1], AX, r_, s, s, ro, a2), t))
        kb = ease_out(min(1, max(0, (t - 67.4) / .5)), 2) * (1 + .75 * buyu(t)); out.append((ornek(KBR, AX, AY + 3 * buyu(t), kb, kb * (.95 - .25 * buyu(t))), t)); return out
    G = figur('y08', 'yan_diz', GX, GY, GS, 'genc', olcek=2.6, golge=False); PZ = G.POZ
    def poz(t):
        d = dict(PZ['dinlen']); d['nefes'] = nefes(t, 4.2); a = ease_io((t - 63.7) / 1.1); b = ease_io((t - 66.95) / .9); c = ease_io((t - 68.8) / 1.7)      # ibadette huzurla başı öne eğik; filize, sonra ağaca bakar
        d['bas'] = d.get('bas', 0) + 13 * a * (1 - b) + 9 * b * (1 - c) - 11 * c + 1.0 * math.sin(t * .8); d['govde'] = d.get('govde', 0) + 2.2 * a * (1 - b); return d
    TNK = (AX - 216, AY - 244); KS = kuslar2(); DAL = [(AX - 214, AY - 418), (AX + 150, AY - 470)]
    KU = lambda t: kus_gelis(KS, t, [(71.62, (AX - 1000, -60), TNK, 1.25), (71.9, (AX + 760, 380), (AX + 190, AY + 26), 1.35)], 1.0, 1.7)
    ON = kat('d_on_cicek', lambda tv: on_cicek(tv, 1935, P, 31), (-700, 1540, 2300, 1990), 1.35, 31, par=1.28); ON.oy += 95; ON.warp = govde_warp((0, 2030), 300, 20, .4, 1.15, ANI); Z.warp = KC.warp = cayir_warp(600, .0120, ANI)
    def tunek(tv):          # gövdenin sol ana dalından ayrılıp tacın altından dışarı uzanan görünür dal; kuş buna konar
        x, y = TNK; dal(tv, [(AX - 8, AY - 178), (AX - 44, AY - 212), (AX - 104, AY - 228), (AX - 164, AY - 238), (x, y + 3), (x - 44, y - 14)], 11, 2.2, P['kabuk'], 3, erit=.25); dal(tv, [(x + 34, y + 4), (x + 12, y - 12), (x - 6, y - 34)], 3.0, 1, P['kabuk'], 4); dal(tv, [(x - 8, y + 2), (x - 30, y + 14), (x - 52, y + 18)], 2.8, 1, P['kabuk'], 5)
        tv.dab('yaprak', [x - 50, x - 56, x - 8], [y - 18, y + 18, y - 40], [44, 38, 40], None, [.3, 1.2, 2], c0=ramp(np.array([.35, .3, .4]), P['yaprak']), c1=ramp(np.array([.8, .7, .85]), P['yaprak']))
    TN = kat('p08_tunek', tunek, (AX - 330, AY - 330, AX + 20, AY - 150), 1.75, 3, par=1.0, warp=w(0, 6), anim=lambda t: (lambda d: d and dict(d, alpha=ease((t - 69.25) / .6)))(GV.anim(t)))
    KB = lambda t: kelebek(t, lambda u: (120 + 60 * u + 40 * math.sin(u * 1.9), 860 - 50 * math.sin(u * 1.1) + 16 * math.sin(u * 4.3), 20 * math.sin(u * 1.7)), 62.0, '#FFF3D6', boy=26, par=.9)
    ucus = lambda t: dokulen('petal', PETAL_G, t, (-700, 380, 1100, 1150), lambda x: 1330 + 380 * (math.sin(x * 2.1) * .5 + .5), 5.0, seed=17, par=1.0, boy=15, ruz=46, dus=42, son=3, omur=16, salin=30, ani=((71.4, .5),)); yakin = lambda t: dokulen('petal', PETAL_G, t, (-700, 500, 700, 1500), 2200, 1.3, seed=27, par=1.3, boy=36, ruz=110, dus=70, son=1, omur=14, salin=46)      # bahçede süzülen yapraklar
    def yuzden_uzak(fn):          # başın çevresinden geçen yaprak yumuşakça görünmez olur
        def f(t):
            out = []; cx, cy, z = kam(t); hx_, hy_ = 540 + (GX + 15 - cx) * z, 960 + (721 - cy) * z
            for o, q in fn(t):
                ex, ey = 540 + (cx - 540) * o.par, 960 + (cy - 960) * o.par; m = math.hypot(540 + (o.d['dx'] - ex) * z - hx_, 960 + (o.d['dy'] - ey) * z - hy_); a = float(ss(m, 95, 165))
                if a > .01: o.d['alpha'] = o.d.get('alpha', 1.0) * a; out.append((o, q))
            return out
        return f
    L = U + O + [('parcacik', KB), Z, KC, GL, T, S, GV] + [k for a, k in TA if a] + [] + G.katmanlar(poz) + [('parcacik', filizler)] + [k for a, k in TA if not a] + [('parcacik', meyveler), ('parcacik', KU)] + [('parcacik', yuzden_uzak(ucus))] + cicek_siralari(ANI) + [ON, ('parcacik', yuzden_uzak(yakin))]
    L.remove(GV); i = L.index([k for a, k in TA if a][-1]); L.insert(i + 1, GV); L.insert(i + 1, TN)
    def kam(t):
        a = 1.17 * math.exp(.062 * ease((t - T0) / 5.2)); u = yolculuk((t - 68.55) / 3.4); v = rampa(t, 71.4, 1.2); return (lerp(528 + 5.6 * (t - T0), 722, u) + 5 * v, lerp(946, 920, u) - 3 * v, lerp(a, .868, u) * math.exp(-.010 * v))
    return Plan('p08', T0, T1, L, Kamera(kam))
OLAYLAR = [(63.5, 'kesme: genç seccadede, huzurla ibadette'), (67.4, 'önündeki toprakta filiz çıkar'), (68.6, 'filiz büyüyüp ağaç olur; kamera geri çekilir'), (70.56, 'meyveler 1'), (70.94, 'meyveler 2'), (71.32, 'meyveler 3'), (71.62, 'kuşlar gelip konar')]
SES_OLAYLARI = [(63.8, 'kumas', -14.5, 1.0), (67.4, 'filiz', -10.6, 0.6), (68.6, 'filiz', -9.7, 2.4), (68.65, 'gecis', -13.3, 3.0), (71.9, 'kanat', -12.0, 0.9)]
SES_ORTAM = [(63.5, 74.4, 'su_ortam', -15.5, 0.3)]
