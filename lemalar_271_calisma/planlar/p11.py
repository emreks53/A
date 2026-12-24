# Plan 11 (ses 89,8 – 98,3) · "Taşkınlıklarıyla, saadet-i ebediyesini ve hayat-ı uhreviyesini zedeler, belki hayat-ı dünyeviyesini de berbat eder."
# p09'daki bahçenin aynısı, fırtınada: nehir taş yolu aşar, bahçeyi basar; meyveler dökülür, çiçekler savrulur, çit yıkılır, kulübe suda kalır. İnsan yok.
import sys, os, copy, cv2; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_e import *; from parca import *; from sel import Su, gok_yansit, batik, seritler, v_izi
from planlar.p09 import meyve_ornek
from gedik import oyuk_uzak, kenar_uzak
import motor as _mt
G0, G1 = 332, 436      # p10'da açılan gedik (taş yolda)
from doga import _yer
T0, T1 = 89.8, 98.3
ANI = ((94.0, 1.1, 2.6), (97.0, .5, 2.4))
DUS = [94.10, 94.50, 94.90]
def cephe(X, t):
    """Sel cephesinin dünya y'si: önce taş yolun önünde bütün genişlikte birlikte yükselir, yolu örter; sonra bahçeye alçak parmaklarla ilerler."""
    X = np.asarray(X, float); a = ease_io((t - 90.1) / 1.0, 1.35); p = ease_io((t - 90.72) / 2.45, 1.4); m = ease(p * 5) * (1 - ease((p - .72) / .28)); b = lerp(DUVAR + 3, 1000, a) - 194 * p - 58 * ease((t - 93.0) / 5.2) + 1.0 * np.sin(X / 23 + t * 2.2) + .7 * np.sin(X / 11.5 - t * 3.1)
    pr = np.clip(.45 + .9 * gur(X, 0 * X + t * 3, 120, 5, 2), 0, 1); return b - m * (19 * pr + 10 * gur(X, 0 * X + t * 3, 260, 15, 2)) + ease((p - .6) / .4) * 7 * gur(X, 0 * X + 9, 80, 6, 2)
def parcala(k, boy, seed):
    """Boyalı kümeyi düzensiz sınırlı ~boy dünya birimi parçalara ayırır (yan yana dururken dikiş görünmez)."""
    im, o = k.seviyeler[0]; H, W = im.shape[:2]; r = np.random.default_rng(seed); nx, ny = max(1, round(W / o / boy)), max(1, round(H / o / boy)); C = np.array([((i + .5 + r.uniform(-.28, .28)) * W / nx, (j + .5 + r.uniform(-.28, .28)) * H / ny) for j in range(ny) for i in range(nx)]); y, x = np.mgrid[0:H, 0:W].astype(np.float32); al = im[..., 3:4].astype(np.float32); rgb = (im[..., :3] * 255.0 / np.maximum(al, 1)).clip(0, 255)
    xx, yy = x + 13 * gur(x, y, 26, seed, 2), y + 13 * gur(x, y, 26, seed + 1, 2); Dn = np.argmin(np.stack([(xx - a) ** 2 + (yy - b) ** 2 for a, b in C]), 0); out = []
    for i, (a, b) in enumerate(C):
        M = cv2.dilate((Dn == i).astype(np.uint8), np.ones((5, 5), np.uint8)); A = al[..., 0] * M
        if A.sum() < 255 * 60: continue
        out.append((Katman(f'{k.ad}_p{i}', np.dstack([rgb, A]).astype(np.uint8), k.ox, k.oy, o, par=k.par, warp=k.warp), k.ox + a / o, k.oy + b / o))
    return out
def yansi_boya(ad, ks, kutu, yb, boy, P, seed, koyu=.62):
    """Nesnenin sudaki aksi: taç/çatı dahil, yatay darbelerle parçalanmış ve aşağıya doğru seyrelen boya."""
    x0, y0, x1, y1 = kutu
    def ciz(tv):
        A = np.zeros((int(y1 - y0), int(x1 - x0), 4), np.float32)
        for k in ks:
            im, o = k.seviyeler[min(1, len(k.seviyeler) - 1)]; s_ = cv2.warpAffine(im, np.float64([[1 / o, 0, k.ox - x0], [0, 1 / o, k.oy - y0]]), (A.shape[1], A.shape[0]), flags=cv2.INTER_AREA).astype(np.float32) / 255; A = A * (1 - s_[..., 3:]) + s_
        A = cv2.GaussianBlur(A, (0, 0), 2.5); r = np.random.default_rng(seed); D = (yb - y0) * boy; n = int((x1 - x0) * D / 30); Y = np.sort(r.uniform(0, D, n)); X = r.uniform(x0, x1, n); q = Y / D; l = lerp(15, 40, q) * r.uniform(.7, 1.5, n); u = np.clip(X + r.normal(0, 1 + 7 * q, n) - x0, 0, A.shape[1] - 1).astype(int); v = np.clip(yb - Y / boy - y0, 0, A.shape[0] - 1).astype(int); c = A[v, u]; i = (c[:, 3] > .45) & (r.random(n) > .15 + .55 * q ** 1.4) & (gur(X / 6, Y, 9, seed + 1, 2) > -.55 + .5 * q)
        rgb = c[i, :3] / np.maximum(c[i, 3:], .01) * koyu + hx('#4A473B') * (1 - koyu) * .8; tv.dab('yassi', X[i], yb + Y[i], l[i], np.maximum(2.2, l[i] * .12), r.normal(0, .01, i.sum()), renk=rgb, kil=.05, al=.9 - .35 * q[i])
    return kat(ad, ciz, (x0 - 30, yb - 4, x1 + 30, yb + (yb - y0) * boy + 8), 1.6, seed, par=.80, kagit=0)
def plan():
    G = genis('firtina', ANI); P = G['P']; N = e_nehir('firtina', G); B = e_beri('firtina', ANI)
    sakin = lambda y: 1 - .80 * ss(y, 975, 1025) * (1 - ss(y, 1165, 1240))
    SK = kat('e_sel_su', lambda tv: (nehir(tv, lambda x: 0 * np.asarray(x) + 660, lambda x: 0 * np.asarray(x) + 2030, lambda x, y: np.repeat(ramp(np.clip(.55 - (np.asarray(y) - 300) / 900, 0, 1), [(0, '#56503F'), (.5, '#776E59'), (1, '#9A9684')])[:, :], 1, 0), P, 19, sik=1.0, yans=.45, golge_kiyi=0, b0=20, b1=170), gok_yansit(tv, 700, 1995, 30, 165, '#8B9395', '#403C31', 29, .80, sakin, ufuk=.70, dilim=((1330, 9, .42), (1475, 13, .46), (1640, 17, .46), (1820, 22, .42)))), (-500, 660, 1700, 2000), 1.5, 19, par=.80)
    ak = su_warp(700, .011); akis = lambda t: (lambda f: (lambda X, Y: (lambda d: (d[0] + 7 * np.sin(Y / 21. + X / 260. - t * 1.5), d[1]))(f(X, Y))))(ak(t)); S = Su(SK, akis, .80, kopuk='#BDB49A')
    MS = meyve_sprite(P, 'gunes'); X, Y, s = MEYVE; my = meyve_yerleri(34, 7); rg = np.random.default_rng(4); D_ = {}
    sec = sorted(rg.permutation(34)[:13], key=lambda i: my[i][0])      # 13 meyve: 500–600 px'lik akış çizgisine yayılır, yazının soluna ve üstüne
    for n_, i in enumerate(sec): f_ = (n_ + rg.uniform(.15, .85)) / 13; hx_ = lerp(222, 640, f_ ** .92); x0_ = X + my[i][0] * s; dx_ = rg.uniform(-14, 40); D_[int(i)] = (DUS[n_ * 5 % 3] + rg.uniform(0, .34), dx_, lerp(1046, 990, f_ ** .7) + rg.uniform(-13, 13) - Y - 6, float(np.clip((hx_ - x0_ - dx_) / 3.0, 9, 105)), rg.uniform(.30, .60), rg.uniform(-26, 26))
    mt = lambda t: (.80, .76, .78); KI = [Par('leke', i, '#6E2A1C', '#A2452C') for i in range(4)]; IZ = [Par('kuru', i, '#8F938C', '#B9BCB2') for i in range(6)]
    def meyve_su(Fr, t, cam):
        """Düşen ve yüzen meyveler: arkadan öne; her meyve kendi su çizgisine kadar batık (komşusunu kesmez)."""
        Q = []
        for i, (t0, dx, dy, v, bt, ro) in D_.items():
            if t < t0: continue
            a, b = my[i]; k_, bm, tm = meyve_sec(MS, i, a, b); x0, y0 = X + a * s, Y + b * s; yz = Y + 6 + dy; u = t - t0; T = math.sqrt(2 * (yz - y0) / 1150); sc = .52 * s * float(np.clip(bm, .62, 1.10)); ton = (lambda c: lambda t: (.80 * c, .76 * c, .78 * c))
            if u < T: o = spr(k_, x0 + dx * u / T, y0 + 575 * u * u, ro * u / T, sc, 1, .80, py=-6.0); o.ton = ton(tm); Q.append((yz + 400, o, None)); continue
            w = u - T; g = ease(w / .7); x = x0 + dx + v * rampa(w, 0, .5); y = yz + 1.7 * math.sin(w * 2.6 + i) + 7 * math.exp(-w * 5) * math.sin(w * 16); o = spr(k_, x, y, ro + 6 * math.sin(w * 1.3 + i), sc, 1, .80, py=0.0); o.ton = ton(tm * .86); Q.append((y, o, (x, y, i, 20 * sc, bt * g, g, v)))
            if w < .75: Q.append((yz - 400, Yer(_halka_(), x0 + dx, yz + 5, 14 + 62 * ease_out(w / .75, 2), 0, 1, .26, .55 * (1 - w / .75), .80), None))
        for _, o, k in sorted(Q, key=lambda q: q[0]):
            if not k: _mt.bas(Fr, o, t, cam, (540, 960)); continue
            x, y, i, r_, bt, g, v = k; yl = y + r_ * (1 - 2 * bt)
            for p in (Yer(KI[i % 4], x + 1.5, yl + r_ * .75, r_ * 2.3, 0, 1, .62, .42 * g, .80), Yer(IZ[i % 6], x - r_ * (1.1 + v / 60), yl + 1.5, r_ * (2.2 + v / 24), 0, 1, .10, .42 * g, .80), Yer(IZ[(i + 2) % 6], x + r_ * .3, yl + r_ * 1.45, r_ * 2.0, 0, 1, .09, .34 * g, .80)): _mt.bas(Fr, p, t, cam, (540, 960))
            batik(Fr, cam, .80, (x - 2 * r_, y - 2 * r_, x + 2 * r_, y + 2 * r_), lambda: _mt.bas(Fr, o, t, cam, (540, 960)), lambda X: yl + .5 * np.sin(X / 3.1 + t * 4 + i)); q = np.linspace(-1, 1, 9); seritler(Fr, cam, .80, [(x + q * r_ * .98, yl + .5 + 1.0 * (1 - q * q), .55 * np.sqrt(1 - q * q) + .05, .5 * g)], '#C6C6B8', .4)
    kal = lambda i, t: 0.0 if i in D_ and t >= D_[i][0] else 1.0
    def suda(ks, yb, x0, x1, kal_=1.1, kt=.165):
        """Nesneyi çizer; su çizgisinin altında kalan bölümü arkasındaki suya (yansımalarıyla) geri döndürür."""
        def f(Fr, t, cam):
            yw = float(np.mean(cephe(np.linspace(x0, x1, 9), t))); h = min(34, (yb - yw) * kt); ciz = lambda: [_mt.bas(Fr, k, t, cam, (540, 960)) for k in ks]
            if h <= .8: ciz(); return
            yl = lambda X: yb - h + .9 * np.sin(X / 7 + t * 2.6) + .7 * np.sin(X / 3.7 - t * 3.3); batik(Fr, cam, .80, (x0, yb - h - 6, x1, yb + 30), ciz, yl)
            S.ciz(Fr, t, cam, yl, kopuk=lambda X: kal_ * (.5 + .5 * np.sin(X / 5.1 + t * 1.3)) * np.clip(np.minimum(X - x0, x1 - X) / 14, 0, 1), xa=x0, xb=x1, ya=yb + 26, al=0.0, kal=.6)
        return f
    def yansi(k, yb, x0, x1, al):
        q = copy.copy(k); q.warp = su_warp(yb - 60, .012)
        def an(t):
            h = min(34, (yb - float(np.mean(cephe(np.linspace(x0, x1, 5), t)))) * .165); return None if h < 1.2 else dict(dy=-h, alpha=al * min(1, h / 9), dx=1.6 * math.sin(t * 1.9))
        q.anim = an; return q
    def izler(yb, x0, x1, guc, boy, sd, kt):
        def f(Fr, t, cam):
            h = min(34, (yb - float(np.mean(cephe(np.linspace(x0, x1, 5), t)))) * kt)
            if h > 2: g = min(1, (h - 2) / 8); L_ = v_izi(t, yb - h + 2, x0, x1, guc * g, boy, sd); seritler(Fr, cam, .80, [q for i, q in enumerate(L_) if i % 5 < 3], '#B6B9AF', .6); seritler(Fr, cam, .80, [(a, b + 2.2, c * 1.3, d * .9) for i, (a, b, c, d) in enumerate(L_) if i % 5 != 1], '#3C392E', .8)
        return f
    GD = kat('p11_gedik', lambda tv: oyuk_uzak(tv, G0, G1, P), (G0 - 20, 984, G1 + 20, 1074), 2.2, 5, par=.80); GK = kat('p11_kenar', lambda tv: kenar_uzak(tv, G0, G1, P), (G0 - 50, 994, G1 + 60, 1084), 2.2, 6, par=.80); gm = (G0 + G1) / 2
    dw = lambda t: 175 + 330 * ease_io((t - 89.6) / 1.9, 1.3); dh = lambda t: 27 + 26 * ease_io((t - 89.6) / 1.9, 1.3)
    def gedik_su(Fr, t, cam):      # taşkın gedikten başlar: boğazı doldurur, çayıra yayvan bir dil gibi yayılır
        if t > 93.5: return
        def dil(X): q = np.clip(1 - ((X - gm) / dw(t)) ** 2, 0, 1) ** .8; return 1001 - .52 * dh(t) * q * (.42 + .80 * np.clip(.5 + .8 * gur(X, 0 * X + t * 3, 120, 5, 2), 0, 1)) - .7 * np.sin(X / 7 + t * 4) * (q > 0)
        S.ciz(Fr, t, cam, lambda X: 1000 + 0 * X, kopuk=0.0, xa=G0 - 9, xb=G1 + 9, ya=1072); S.ciz(Fr, t, cam, dil, kopuk=lambda X: 1.8 * np.clip(-.15 + 2.0 * gur(X, 0 * X + t * 5, 20, 8, 2), 0, 1), xa=gm - dw(t), xb=gm + dw(t), ya=1001.5, kal=.5)
    L = G['uzak'] + [('cizim', yagmur(lambda t: .35, '#9FAEB4', seed=21)), G['zemin'], G['duvar'], GD, ('cizim', gedik_su), GK, ('cizim', lambda F, t, cam: S.ciz(F, t, cam, lambda X: np.minimum(cephe(X, t), 1090), kopuk=lambda X: 2.3 * np.clip(-.22 + 2.2 * gur(X - 30 * t, 0 * X + t * 6, 19, 8, 2), 0, 1), ya=1990, kal=.55))]
    SEL_AK = [(812, 870, 30, 26), (868, 960, 44, 42), (958, 1078, 60, 62)]; AKS = akinti('e_sel', 'firtina', SEL_AK, -500, 1700, .80, .6, al_fn=lambda t: ease((t - 92.9) / 1.2)); sira_ = [(852, 700, 862), (880, 862, 950), (962, 950, 1200)]      # (nesne eşiği, bandın üst y'si arası)
    for (yb, ad, ks, x0, x1) in G['nesneler']:
        while sira_ and yb >= sira_[0][0]: _, lo_, hi_ = sira_.pop(0); L.append(('parcacik', lambda t, lo_=lo_, hi_=hi_: [q for q in AKS(t) if lo_ <= q[0].oy < hi_]))
        if ad == 'cit1':
            def an(t):      # dayanağı kopar: hafifçe yan yatıp suya iner, yarı batık hâlde akıntıyla sürüklenip yalpalar
                u = max(0.0, t - 96.66); e = ease_in(min(1, u / .62), 2.0); w = max(0.0, u - .62); return dict(rot=13 * e + 4.0 * math.exp(-w * 1.6) * math.sin(w * 6.5) + 1.8 * math.sin(w * 2.3) * min(1, w), px=lerp(x0, x1, .40), py=yb - 7, dx=62 * rampa(u, .30, .55), dy=12 * e + 11 * ease(u / 1.5) + 1.8 * math.sin(w * 2.7) * min(1, w))
            def yik(Fr, t, cam, k=None, x0=x0, x1=x1, yb=yb):
                k = CIT1[0]; d = an(t); u = t - 96.66; h = min(34, (yb - float(np.mean(cephe(np.linspace(x0, x1, 9), t)))) * .10); c_ = lerp(x0, x1, .40) + d['dx']; yl = yb - max(h, .5) + 8 * ease(u / 1.5)
                if h > 2 and u > .2: q = np.linspace(-1, 1, 15); g = ease((u - .2) / .5); seritler(Fr, cam, .80, [(c_ - 26 + 46 * q, yl + 9 + 2 * np.sin(q * 5 + t * 3), 5.5 * (1 - q * q) + .05, .42 * g)], '#2F2C24', 1.6)
                batik(Fr, cam, .80, (c_ - 170, yb - 140, c_ + 200, yb + 200), lambda: _mt.bas(Fr, k, t, cam, (540, 960)), lambda X: np.where(h > .8, yl, 1e4) + .9 * np.sin(X / 7 + t * 2.6) + .7 * np.sin(X / 3.7 - t * 3.3))
                if u > .12:      # devrildiği yerde ve gövdesinin suya girdiği çizgide kesik köpük
                    r = np.random.default_rng(66); L_ = []; g = min(1, (u - .12) / .25)
                    for j in range(12): xj = c_ - 44 + r.uniform(-14, 74); b = r.uniform(7, 17); q = np.linspace(-1, 1, 9); L_.append((xj + b * q, yl + r.uniform(-1, 9) + .8 * np.sin(q * 3 + t * 4), r.uniform(.8, 1.7) * (1 - q * q) + .05, g * (.60 * math.exp(-max(0, u - .7) * .9) + .22) * (.6 + .4 * math.sin(t * 3 + j))))
                    for j in range(14):
                        w_ = u - .25; v = r.uniform(50, 130); q = r.uniform(-60, 60); y = yl - v * w_ + 260 * w_ * w_
                        if 0 < w_ and y < yl: X_ = c_ + 24 + q * w_ + np.array([0, .5, 1.]) * q * .03; L_.append((X_ + np.array([-.8, 0, .8]), y + np.array([0, .5, 1.]) * (520 * w_ - v) * .03, np.array([.2, 1.0, .2]), .6))
                    seritler(Fr, cam, .80, L_, '#C3C5BA', .5)
            CIT1 = [copy.copy(ks[0])]; CIT1[0].anim = an; CIT1[0].ton = lambda t: (lambda e: (1.20 + .16 * e, 1.18 + .15 * e, 1.15 + .14 * e))(ease((t - 96.7) / .6)); L.append(('cizim', yik)); continue
        if ad in ('cit0', 'cit2'): ks = [copy.copy(ks[0])]; ks[0].ton = lambda t: (1.20, 1.18, 1.15)
        if ad.startswith('cali'):      # suya gömüldükçe ıslanıp koyulaşır
            ks = [copy.copy(ks[0])]; ks[0].ton = (lambda yb, x0, x1: lambda t: (lambda q: (lerp(1, .70, q), lerp(1, .72, q), lerp(1, .76, q)))(ease((yb - float(np.mean(cephe(np.linspace(x0, x1, 5), t)))) / 90)))(yb, x0, x1)
        if ad == 'cit2':
            k2 = copy.copy(ks[0]); xb_, yb2 = x0, yb; k2.anim = lambda t: (lambda u: dict(rot=4.5 * ease(u) + .8 * math.sin(t * 2) * min(1, max(0, u)), px=xb_, py=yb2))((t - 96.9) / .8); ks = [k2]
        if ad.startswith('agac') or ad in ('genclik',): ks = [copy.copy(k) for k in ks]
        if ad == 'genclik':      # çiçek kümeleri rüzgârla tek tek kopar; altında hırpalanmış, seyrek dallar kalır
            gx, gy, gs = GENCLIK; bx = (gx - 340 * gs - 10, gy - 560 * gs, gx + 340 * gs + 10, gy + 24); wg = agac_warp((gx, gy), 330, 3.4, .8, .5, ANI); rk = np.random.default_rng(9)
            CP = kat('e_firtina_g_ciplak', lambda tv: genclik_ciplak(tv, gx, gy, gs, P, yaprak=0, uz=.52), (bx[0] - 40, bx[1] - 80, bx[2] + 40, bx[3]), 2.3, 88, par=.80, warp=wg); SY = kat('e_firtina_g_seyrek', lambda tv: tac(tv, [(a, b, rx * .46, ry * .48, z) for a, b, rx, ry, z in _yer(KUME_ORTA + KUME_ON, gx, gy, gs)], [(p, kar(c, '#6C6470', .30)) for p, c in P['cicek']], 17 * gs, 'cicekkume', .5, 44, genel=.4), bx, 2.3, 44, par=.80, warp=wg); TC = []
            for i_, ((cx, cy, rx, ry, z), on) in enumerate([(q, 0) for q in _yer(KUME_ARKA, gx, gy, gs)] + [(q, 1) for q in _yer(KUME_ORTA + KUME_ON, gx, gy, gs)]):
                w_ = max(rx, 20); R = P['cicek'] if on else [(p, ramp(np.array([p * .74]), P['cicek'])[0]) for p, _ in P['cicek']]; t0 = 94.15 + 1.5 * (.75 * (cx - gx + 200) / 400 + .25 * rk.random()); sg = rk.uniform(-1, 1); vy = rk.uniform(30, 120)
                k = kat(f'e_firtina_gk{i_}', lambda tv, cx=cx, cy=cy, ry=ry, R=R, i_=i_, on=on, w_=w_: tac(tv, [(cx, cy, w_, max(ry, 14), 0)], R, 25 * gs, 'cicekkume', 1.0, 600 + i_, isik=.70, golge=.46, genel=.0, alt=.26, jit=.02), (cx - w_ * 1.5 - 12, cy - ry * 1.7 - 16, cx + w_ * 1.5 + 12, cy + ry * 1.7 + 16), 2.3, 600 + i_, par=.80, warp=wg)
                T_ = []      # küme 40–50 px'lik parçalara bölünür; her parça kendi zamanında kopar, uzaklaştıkça ufalıp tek yapraklara çözülür
                for q_, px_, py_ in parcala(k, 34, 640 + i_):
                    tb = 94.02 + 1.46 * (.38 * np.clip((px_ - gx + 200) / 400, 0, 1) + .62 * rk.random() ** .9); T_.append(tb)
                    q_.anim = (lambda tb, vx, vy, w, px_, py_, om, f_: lambda t: (lambda u: {} if u <= 0 else (None if u > om else (lambda e: dict(dx=vx * u * u * (1 - .22 * u) + 26 * u, dy=vy * u * u - 16 * u * max(0, 1 - 2 * u) + 7 * math.sin(5 * u + f_) * u, rot=w * u, sx=1 - .62 * e, sy=(1 - .62 * e) * (.72 + .28 * math.cos(6 * u)), alpha=(1 - ease((u - .25 * om) / (.75 * om))), px=px_, py=py_))(ease(u / om))))(t - tb))(tb, rk.uniform(190, 420), rk.uniform(10, 150), rk.uniform(-120, 120), px_, py_, rk.uniform(.65, 1.05), rk.uniform(0, 6.28)); TC.append((on, q_))
                if T_: k.gorunur = (0, min(T_)); TC.append((on, k))
                for q_ in TC[-len(T_) - 1:-1]: q_[1].gorunur = (min(T_), 999)
            gv = [k for k in ks if '_g_govde' in k.ad]; ks = [CP] + [k for o, k in TC if not o] + gv + [SY] + [k for o, k in TC if o]
        if ad in ('agac2', 'agac3'):     # uzak meyve ağaçları da hırpalanır
            n_ = int(ad[-1]); ax, ay, as_ = AGACLAR[n_]; QY = [(p, kar(kar(c, P['pus'], .12), '#6A6550', .25)) for p, c in P['yaprak']]; sy = kat(f'e_firtina_sy{n_}', lambda tv: meyve_agaci(tv, ax, ay, as_, dict(P, yaprak=QY), 60 + n_, boy=22, meyve=0, yog=.42), (ax - 260 * as_ - 10, ay - 520 * as_, ax + 260 * as_ + 10, ay + 30 * as_ + 6), 2.2, 60 + n_, par=.80, warp=ks[0].warp); q_ = ks[0]; q_.anim = (lambda n_: lambda t: dict(alpha=1 - ease((t - 94.4 - .3 * (n_ - 2)) / 1.6)))(n_); ks = [q_]; TN = kat(f'e_firtina_sm{n_}', lambda tv: meyve_agaci(tv, ax, ay, as_, dict(P, yaprak=[(p, kar(c, P['pus'], .12)) for p, c in P['yaprak']], kabuk=[(p, kar(c, P['pus'], .12)) for p, c in P['kabuk']]), 60 + n_, boy=24, meyve=0), (ax - 260 * as_ - 10, ay - 520 * as_, ax + 260 * as_ + 10, ay + 30 * as_ + 6), 2.2, 60 + n_, par=.80, warp=q_.warp); TN.anim = q_.anim; ks = [sy, TN]; um = meyve_yerleri(16, 4 + (60 + n_) % 13)
            def uzak_meyve(t, ax=ax, ay=ay, as_=as_, um=um, wf=q_.warp, n_=n_):      # meyveler solmaz: teker teker kopup suya düşer
                out = []; D = wf(t)(ax + um[:, 0] * as_, ay + um[:, 1] * as_)
                for i, (a, b) in enumerate(um):
                    r = np.random.default_rng(810 + 40 * n_ + i); tb = 94.12 + 1.15 * r.random() if r.random() < .8 else 1e9; k_, bm, tm = meyve_sec(MS, i, a, b); u = max(0.0, t - tb); y = ay + b * as_ + 420 * u * u; yz = ay + 6 + r.uniform(0, 16)
                    if y > yz:
                        w = u - math.sqrt((yz - ay - b * as_) / 420)
                        if w < .6: out.append((Yer(_halka_(), ax + a * as_ + 14 * u, yz, 6 + 22 * ease_out(w / .6, 2), 0, 1, .26, .5 * (1 - w / .6), .80), t))
                        continue
                    o = spr(k_, ax + a * as_ + float(D[0][i]) * (u == 0) + 14 * u, y + float(D[1][i]) * (u == 0), 60 * u, 21 / 40 * as_ * bm, 1, .80, py=0.0); o.ton = lambda t, c=tm: (.86 * c, .84 * c, .88 * c); out.append((o, t))
                return out
        if ad == 'kulube': ks = [copy.copy(ks[0])]; ks[0].anim = lambda t: dict(rot=-2.6 * ease((t - 96.75) / 1.2), dy=7 * ease((t - 96.75) / 1.4), px=KULUBE[0] + 10, py=KULUBE[1])
        pay = dict(kulube=60, meyve=34).get(ad, 64 if ad.startswith('cali') else 10); L.append(('cizim', suda(ks, yb, x0 - pay, x1 + pay, 1.1, .10 if ad.startswith('cit') else .165)))
        if ad in ('agac2', 'agac3'): L.append(('parcacik', uzak_meyve))
        if ad in ('kulube', 'cit0', 'cit2', 'meyve'):
            ob, oa = dict(kulube=(.62, .50), meyve=(.80, .42)).get(ad, (.7, .45)); sv = [k.seviyeler[0] for k in ks]; ox0 = min(k.ox for k in ks) - 4; ox1 = max(k.ox + im.shape[1] / o for k, (im, o) in zip(ks, sv)) + 4; oh = yb - min(k.oy for k in ks) + 4; L.append(yansi(yansi_boya(f'p11_yans_{ad}', ks, (ox0, yb - oh, ox1, yb + 6), yb, ob, P, 31 + len(L)), yb, x0, x1, oa))
        if ad in ('kulube', 'cit0', 'cit2', 'meyve', 'cali1', 'cali2', 'cali4'): L.append(('cizim', izler(yb, *((MEYVE[0] - 15, MEYVE[0] + 17, .95, 1.5) if ad == 'meyve' else (x0, x1, .8, .8 if ad == 'kulube' else .7)), 7 * len(L), .10 if ad.startswith('cit') else .165)))
        if ad == 'meyve': L.append(('parcacik', lambda t: meyve_ornek(P, 'gunes', t, ANI, ton=mt, gizle=kal)))
    DK = kat('e_dokuntu', lambda tv: (dal(tv, [(-62, 4), (-20, -3), (24, 2), (60, -7)], 4.2, 1.6, P['kabuk'], 3), dal(tv, [(-6, -1), (8, -14), (26, -22)], 2.4, 1, P['kabuk'], 4), tac(tv, [(30, -18, 24, 12, 0), (52, -8, 22, 10, .5), (4, -10, 16, 8, .2)], P['yaprak'], 9, 'yaprak', .8, 5)), (-80, -50, 90, 20), 2.2, 5, kagit=0); TH_ = kat('e_tahta', lambda tv: [tv.dab('yassi', 0, y, 86, 9, .04, renk=ramp(np.array([v]), [(0, '#30251E'), (.5, '#6B5748'), (1, '#A39079')]), kil=.16) for y, v in ((0, .55), (-3, .8))], (-60, -20, 60, 20), 2.2, 5, kagit=0)
    def yuzen(t):
        out = []
        for i, (x0, y0, v, t0, b, k) in enumerate([(-220, 1010, 46, 90.6, .55, DK), (120, 1240, 60, 91.0, .85, DK), (-420, 1380, 70, 89.0, 1.0, DK), (380, 1430, 74, 89.0, 1.15, DK), (720, 936, 30, 96.9, .55, TH_), (300, 1392, 66, 89.0, .9, TH_), (760, 1000, 40, 92.0, .52, DK)]):
            if t < t0: continue
            w = t - t0; x = x0 + v * w; y = y0 + 2.4 * math.sin(w * 1.7 + i); out.append((x, y, b, i, w, k, v))
        return out
    def yuzen_ciz(Fr, t, cam):      # dalların alt yarısı suyun içinde; arkasında kısa iz, altında koyu akis
        for x, y, b, i, w, k, v in yuzen(t):
            g = min(1, w * 1.4); q = np.linspace(-1, 1, 13); yl = y + 1.5 * b; seritler(Fr, cam, .80, [(x + 58 * b * q, yl + 7 * b, 6.0 * b * (1 - q * q) + .05, .42 * g)], '#34322A', 2.0 * b); o = spr(k, x, y, 5 * math.sin(w * 1.1 + i), b, g, .80, sy=b * .82); o.ton = lambda t: (.76, .76, .80)
            batik(Fr, cam, .80, (x - 100 * b, y - 70 * b, x + 100 * b, y + 40 * b), lambda: _mt.bas(Fr, o, t, cam, (540, 960)), lambda X: yl + 1.6 * b * np.sin(X / (9 * b) + t * 2.4) + .8 * b * np.sin(X / (4.3 * b) - t * 3), yum=2.0)
            r = np.random.default_rng(50 + i); seritler(Fr, cam, .80, [(x - (62 + 34 * j) * b + 17 * b * r.uniform(.7, 1.2) * q, yl + (r.uniform(-3, 5)) * b + .7 * np.sin(q * 3 + t * 3), 1.2 * b * (1 - q * q) + .05, (.50 - .13 * j) * g) for j in range(3)], '#B6B9AF', .5)
    dok = lambda t: dokulen('petal', PETAL_Y, t, (420, 480, 760, 660), lambda x: 770 + 150 * (math.sin(x * 1.7) * .5 + .5), 1.5, demet=((94.05, 190, 1.9),), seed=5, par=.8, boy=10, ruz=60, dus=42, salin=18, ani=((94.05, .9),), suruk=22, son=5)
    KY = [copy.copy(k) for k in B]      # yakın kıyı yerinde kalır; yükselen su üstünü örter, otlar suyun içinde kaybolur
    KY[0].anim = lambda t: dict(dy=20 * ease_io((t - 90.6) / 4.0, 1.3)); KY[1].anim = lambda t: dict(dy=40 * ease_io((t - 90.6) / 3.4, 1.3), alpha=1 - ease((t - 92.7) / 1.1))
    def su_ust(X, t, cam):      # kıyıya çıkan suyun ön çizgisi (par=1 dünya y'si)
        p = ease_io((t - 90.35) / 3.5, 1.35); a = 1548; b = cam[1] + (FH / 2 + 40) / cam[2]; return lerp(a, b, p) + 11 * np.sin(X / 118 - t * 1.25) * ease(p * 6) + 13 * gur(X - 20 * t, 0 * X + t * 9, 90, 44, 3) * ease(p * 6) + 1.6 * np.sin(X / 17 + t * 2.6)
    def kiyi(Fr, t, cam):
        if t > 94.6: return
        ciz = lambda: _mt.bas(Fr, KY[0], t, cam, (540, 960)); kx = (cam[0] - 700, 1400, cam[0] + 700, 2200)
        if t < 90.35: ciz(); _mt.bas(Fr, KY[1], t, cam, (540, 960)); return
        g = ease((t - 90.35) / .8)
        batik(Fr, cam, 1.0, kx, ciz, lambda X: su_ust(X, t, cam) + lerp(-90, -9, g), yum=lerp(2, 30, g) * cam[2], ust=True)
        X = np.arange(cam[0] - 480, cam[0] + 480, 6.0); Y = su_ust(X, t, cam); n = gur(X - 26 * t, 0 * X + t * 6, 26, 47, 2); W_ = np.clip(-.05 + 2.0 * n, 0, 1); seritler(Fr, cam, 1.0, [(X, Y + 1, 2.0 * W_ + .02, .50 * g)], '#C6C3B4', .6); seritler(Fr, cam, 1.0, [(X, Y - 17 + 5 * np.sin(X / 60 + t), 1.4 * np.clip(-.1 + 2 * gur(X - 18 * t, 0 * X + t * 5, 34, 48, 2), 0, 1) + .02, .34 * g)], '#B6B6AA', .7); _mt.bas(Fr, KY[1], t, cam, (540, 960))
    yap = lambda t: dokulen('yapraktek', ['#4A7350', '#6E9159', '#93AC6C'], t, (60, 520, 400, 760), lambda x: 900 + 130 * (math.sin(x * 2.1) * .5 + .5), .5, demet=((94.1, 26, 1.4), (97.4, 14, 1.0)), seed=8, par=.8, boy=15, ruz=66, dus=60, salin=22, ani=((94.05, .8),), suruk=22, son=5)
    su = lambda x, y: y > float(cephe(np.array([x]), 98.0)[0]) + 20 and not 1110 < y < 1330
    acik_su = lambda x, y: not ((KULUBE[0] - 14 < x < KULUBE[0] + 232 * KULUBE[2] and y < 889) or (abs(x - MEYVE[0]) < 46 and y < 962) or (CIT[0] - 14 < x < CIT[1] + 14 and CIT[2] - 50 < y < CIT[2] - 2))      # nesnelerin önüne halka düşmez
    L += [('parcacik', akinti('e_firtina', 'firtina', [(1076, 1132, 62, 60), (1130, 1330, 78, 84, .62), (1328, 1580, 100, 130), (1578, 1960, 120, 170)], -500, 1700, .80, .62)), ('cizim', yuzen_ciz), ('cizim', meyve_su), ('parcacik', dok), ('parcacik', yap), ('parcacik', lambda t: halkalar(t, (-300, 820, 1400, 1880), 190, 3, .80, (18, 68), .8, lambda t: .4 + .6 * ease((t - 92.5) / 2), bolge=lambda x, y: y > float(cephe(np.array([x]), t)[0]) + 12 and acik_su(x, y))), ('parcacik', lambda t: isilti(t, (-300, 1340, 1400, 1900), 70, 5, .80, renk='#CFC8B2', boy=(20, 60), al=.5, hiz=30)), ('cizim', kiyi)] + \
        [('cizim', yagmur(lambda t: lerp(.88, 1.0, ease((t - 95.6) / 2.6)), '#CBD6DA', egim=.24, seed=11))]
    def kam(t):
        a = ease_io((t - T0) / 4.6, 1.3); b = ease_io((t - 93.6) / 4.2, 1.5); c = ease_io((t - 96.4) / 2.6, 1.4); z = 1.16 * math.exp(.095 * a + .045 * b - .085 * c); return (456 + 13 * (t - T0) + 78 * b, lerp(884, 872, a) + 10 * c, z)
    return Plan('p11', T0, T1, L, Kamera(kam), son_islem=iklim(lambda t: (.93, .96, 1.0, .93, .35)))
def _halka_():
    from parca import _halka
    return _halka()
OLAYLAR = [(89.8, 'kesme: fırtınada bahçe'), (90.1, 'nehir taş yolu aşar, bahçeyi basar'), (94.10, 'meyveler dökülür, çiçekler savrulur'), (94.50, 'dökülme 2'), (94.90, 'dökülme 3'), (96.66, 'çit yıkılır, kulübe suda kalır')]
SES_OLAYLARI = [(90.1, 'tasma', -7.2, 2.6), (94.05, 'ruzgar_esinti', -7.7, 2.4), (94.15, 'suya_dusme', -12.2, 1.5), (96.7, 'tasma', -8.1, 1.8)]
SES_ORTAM = [(89.8, 98.3, 'su_ortam', -11.0, 0.9), (89.8, 98.3, 'yagmur_ortam', -9.5, 0.75)]
