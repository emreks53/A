# SET D — baharın iç bahçesi, yandan bakış (p07, p08, p10). Figür ölçeği ~1,3 (boy ~600 px). Zemin çizgisi y≈1040.
import math
from doga import *
from kat import *
from dunya_a import uzak
YER = 1040
D_UST = kenar_fn([(-900, 742), (-500, 716), (-150, 738), (150, 706), (480, 724), (760, 700), (1050, 722), (1400, 704), (1800, 728), (2400, 716)])
D_ON = kenar_fn([(-900, 872), (-450, 850), (0, 874), (420, 846), (820, 866), (1250, 842), (1700, 868), (2400, 850)])
TOPRAK = [(0, '#5F452F'), (.3, '#8D6843'), (.6, '#C09661'), (.85, '#E3C48D'), (1, '#F6E3B8')]

def toprak_yol(y0, y1, golge=()):
    """cayir(yol=...) için: hafif kıvrımlı toprak patika."""
    a = lambda x: y0 + 7 * np.sin(np.asarray(x) / 170.) + 4 * np.sin(np.asarray(x) / 61.); b = lambda x: y1 + 8 * np.sin(np.asarray(x) / 210. + 1) + 5 * np.sin(np.asarray(x) / 73.)
    def ciz(tv, M, rng, v):
        m = alan_maske(tv, a, b, 7.0, 77, 1.2) * M; tv.doldur(m, hx(TOPRAK[2][1])); n = int((tv.x1 - tv.x0) * (y1 - y0) / 34); X = rng.uniform(tv.x0, tv.x1, n); Y = rng.uniform(y0 - 12, y1 + 12, n); u = (Y - a(X)) / (b(X) - a(X)); w = .62 + (v(X, Y) - .53) * 1.1 - .30 * ss(np.abs(u - .5), .36, .52) + .10 * gur(X / 3, Y, 14, 79, 2); s = np.argsort(rng.random(n))
        tv.dab('yassi', X[s], Y[s], rng.uniform(16, 54, n), rng.uniform(4, 9, n), rng.normal(0, .06, n), renk=ramp(np.clip(w[s] + rng.normal(0, .04, n), 0, 1), TOPRAK), kil=.07, maske=m); n = int((tv.x1 - tv.x0) / 9); X = rng.uniform(tv.x0, tv.x1, n); Y = rng.uniform(y0 + 4, y1 - 2, n); B = 4 + 9 * rng.beta(1.2, 3, n); vv = rng.uniform(.3, .6, n); tv.dab('tas', X, Y, B, B * .62, 0, c0=ramp(vv - .2, TOPRAK) * .9, c1=ramp(vv + .4, TOPRAK))
        n = int((tv.x1 - tv.x0) / 2.6); X = rng.uniform(tv.x0, tv.x1, n); ust = rng.random(n) < .5; Y = np.where(ust, a(X) + rng.uniform(-3, 7, n), b(X) + rng.uniform(-6, 5, n)); s = np.argsort(Y); q = np.clip(v(X, Y) + rng.normal(0, .06, n), 0, 1); B = rng.uniform(16, 34, n); tv.dab('ot', X[s], Y[s], B[s], B[s] * .9, rng.normal(0, .1, n), c0=ramp(q[s] - .2, IKLIM['gunes']['cayir']), c1=ramp(q[s] + .17, IKLIM['gunes']['cayir']), piv=(.5, .97))
        return lambda x, y: (y > a(x) + 3) & (y < b(x) + 1)
    return ciz

def tas_yol(y0, y1, P, seed=21):
    """Dümdüz döşeme taş yol (istikamet): üç sıra düzgün taş + bordür."""
    def ciz(tv, M, rng, v):
        m = alan_maske(tv, lambda x: 0 * np.asarray(x) + y0, lambda x: 0 * np.asarray(x) + y1, 1.0, seed); tv.doldur(m, ramp(np.array([.05]), P['tas'])[0]); r = np.random.default_rng(seed); sira = [(0, .27, 58), (.27, .60, 76), (.60, 1.0, 98)]
        for j, (a, b, g) in enumerate(sira):
            ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b; x = tv.x0 - 60 + 23 * j
            while x < tv.x1 + 60:
                w = g * r.uniform(.8, 1.25); h = yb - ya; C = np.array([(x + 2, ya + 3), (x + w * .5, ya + 1.6), (x + w - 2, ya + 3), (x + w - 1, yb - 2.5), (x + w * .5, yb - 1.4), (x + 1, yb - 2.5)]); t = tv.pencere(x - 4, ya - 4, x + w + 4, yb + 4)
                if t is not None:
                    N = t.poli(C); k = .50 + .10 * j + r.uniform(-.09, .09); t.doldur(N, ramp(np.array([k]), P['tas'])[0]); n = 14; X = r.uniform(x, x + w, n); Y = r.uniform(ya, yb, n); t.dab('yassi', X, Y, r.uniform(18, 46, n), r.uniform(4, 9, n), r.normal(0, .06, n), renk=ramp(np.clip(k + .16 * (.5 - (Y - ya) / h) + r.normal(0, .05, n), 0, 1), P['tas']), kil=.07, maske=N); t.dab('kuru', x + w * .5, ya + 3.4, w * .9, 3.2, 0, renk=ramp(np.array([.97]), P['tas']), al=.75, maske=N); t.dab('yassi', x + w * .5, yb - 2.6, w * .95, 3, 0, renk=ramp(np.array([.12]), P['tas']), al=.6, maske=N)
                x += w
        n = int((tv.x1 - tv.x0) / 4.5); X = r.uniform(tv.x0, tv.x1, n); Y = np.full(n, float(y0)) + r.uniform(-4, 4, n); q = np.clip(v(X, Y) + r.normal(0, .06, n), 0, 1); B = r.uniform(14, 30, n); tv.dab('ot', X, Y, B, B * .9, 0, c0=ramp(q - .2, P['cayir']), c1=ramp(q + .17, P['cayir']), piv=(.5, .97)); return lambda x, y: (y > y0 - 1) & (y < y1 + 2)
    return ciz

def bahce_orta(ik='gunes', ani=(), onek='d'):
    """Orta mesafe: çayır tepeleri, çiçekli ve yeşil ağaçlar, çalılar (par .55–.72)."""
    P = IKLIM[ik]; L = []; a = lambda s: f'd_{ik}_{s}'
    L.append(kat(a('orta'), lambda tv: cayir(tv, D_UST, None, P, 600, .0062, 17, enaz=3.2, cicek=1.2, golge=((180, 800, 200, 20, .25), (1180, 806, 230, 22, .25))), (-900, 680, 2400, 960), 1.7, 17, par=.62, warp=cayir_warp(610, .010, ani)))
    def ag(tv):
        r = np.random.default_rng(23)
        for i, (x, y, s, t) in enumerate([(-640, 760, .34, 'm'), (-380, 742, .30, 'c'), (-180, 770, .40, 'm'), (70, 748, .36, 'c'), (250, 778, .44, 'm'), (520, 752, .33, 'c'), (700, 770, .30, 'm'), (905, 758, .42, 'c'), (1190, 780, .46, 'm'), (1420, 752, .34, 'c'), (1640, 772, .40, 'm'), (1930, 756, .38, 'c'), (2180, 770, .40, 'm')]):
            Q = dict(P); mx = lambda R, k: [(p, kar(c, P['pus'], k)) for p, c in R]; Q['cicek'] = mx(P['cicek'], .16); Q['yaprak'] = mx(P['yaprak'], .16); Q['kabuk'] = mx(P['kabuk'], .16)
            t_ = tv.pencere(x - 330 * s - 20, y - 560 * s - 20, x + 330 * s + 20, y + 30)
            if t == 'c': genclik_taci(t_, x, y, s, Q, 'arka', 40 + i, tek_n=0); genclik_dallari(t_, x, y, s, Q); genclik_taci(t_, x, y, s, Q, 'on', 41 + i, tek_n=6)
            else: meyve_agaci(t_, x, y, s * 1.15, Q, 60 + i, boy=26, meyve=0)
        for i, x in enumerate(np.arange(-860, 2380, 118)): x = x + r.uniform(-40, 40); cali(tv, x, 800 + r.uniform(-8, 40), r.uniform(80, 170), r.uniform(44, 86), P, 200 + i, boy=14, cicek=10 if i % 3 == 0 else 0)
    L.append(kat(a('orta_agac'), ag, (-900, 480, 2400, 880), 1.7, 18, par=.66, warp=agac_warp((0, 800), 260, 2.2, .7, .4, ani)))
    return L

def bahce_on(ik='gunes', ani=(), yol=None, ad='on', golge=(), petal=None, cicek=1.6, kars=.85, isik=0.0):
    """Yakın çayır (par 1)."""
    P = IKLIM[ik]
    return kat(f'd_{ik}_{ad}', lambda tv: cayir(tv, D_ON, None, P, 640, .0064, 27, golge=golge, yol=yol, cicek=cicek, petal=petal, kars=kars, isik=isik, enaz=5), (-900, 820, 2400, 2100), 1.45, 27, par=1.0, warp=cayir_warp(700, .0065, ani))

def on_cicek(tv, y, P, seed=0, aralik=None, yog=1.0, olc=1.0, sac=0, v=(.05, .42)):
    """Ön plan: iri kır çiçekleri ve uzun otlar (köşeleri çerçeveler)."""
    r = np.random.default_rng(seed); x0, x1 = aralik or (tv.x0, tv.x1); on_ot(tv, y, P, seed, (150 * olc, 290 * olc), 'cayir', .9 * yog, v, (x0, x1), sac); n = int((x1 - x0) / 62 * yog); R = ['#FFFDF6', '#F9D9E4', '#FFF3C4', '#E9DDF6']; SAP = [(0, '#1F4B33'), (.5, '#3C7A41'), (1, '#8FBE57')]
    m = max(3, int(n / 3.2)); OX = np.sort(r.uniform(x0, x1, m)); OR = r.integers(4, size=m); F = []      # düzensiz öbekler: her öbekte bir renk ağır basar
    for _ in range(n * 14):
        if len(F) >= n: break
        j = int(r.integers(m)); x = OX[j] + r.normal(0, 74 * olc) if r.random() < .72 else r.uniform(x0, x1); h = r.uniform(120, 300) * olc; yy = y + (r.uniform(-sac, sac) if sac else 0)
        if x0 < x < x1 and all(abs(x - q[0]) > 26 * olc and ((x - q[0]) ** 2 + ((yy - h) - (q[2] - q[1])) ** 2) ** .5 > r.uniform(74, 104) * olc for q in F): F.append((x, h, yy, int(OR[j]) if r.random() < .66 else int(r.integers(4)), r.choice(3, p=(.50, .30, .20))))
    yes = lambda a: ramp(np.array([a]), P['cayir'])
    for x, h, y, ci, tip in sorted(F, key=lambda q: q[2]):
        h = h * (.82 if tip == 2 else 1); e = r.uniform(-46, 46) * olc; bk = r.uniform(-20, 20) * olc; Q = [(x, y + 20), (x - e * .14 + bk, y - h * .36), (x + e * .30 + bk * .7, y - h * .72), (x + e, y - h)]; dal(tv, Q, 2.6 * olc ** .5, 1.6 * olc ** .5, SAP, int(x) % 997); S = egri(Q, 40)
        rd = np.random.default_rng(seed * 7919 + int(x)); nd = 7; vd = rd.uniform(.26, .70, nd); xd = x + rd.normal(0, 9 * olc, nd); od = np.argsort(vd); tv.dab('ot', xd[od], y + 21 + rd.uniform(0, 9, nd) * olc, rd.uniform(54, 100, nd) * olc, rd.uniform(38, 66, nd) * olc, rd.normal(0, .10, nd), c0=ramp(vd[od] - .20, P['cayir']), c1=ramp(vd[od] + .19, P['cayir']), piv=(.5, .97))      # sapın dibi ot tutamının içinde
        for k in range(int(r.integers(1, 3))):      # sapa bağlı bir-iki yaprak
            i = int(r.uniform(.22, .70) * 39); sg = 1 if (k + int(x)) % 2 else -1; l = r.uniform(44, 78) * olc; tv.dab('yapraktek', S[i, 0], S[i, 1], l, r.uniform(13, 20) * olc, (-.72 if sg > 0 else -2.42) + r.normal(0, .16), c0=yes(.18), c1=yes(.62), piv=(.07, .5))
        c = hx(R[ci]); b = r.uniform(58, 100) * olc; ex, ey = S[-1]; T = S[-1] - S[-6]; te = math.atan2(T[1], T[0]) + r.normal(0, .22)
        if tip == 0:
            w = b * r.uniform(.56, .97); th = r.normal(0, .30); tv.dab('cicek', ex, ey, b, w, th, c0=c * .70, c1=c, id=int(r.integers(1000))); d = (1 - w / b) * b * .06; tv.dab('leke', ex, ey - d, b * .20, w * .19, th, c0='#B5781E', c1='#F3C24B')
        elif tip == 1:      # yandan: taç yaprakları yelpaze, altta yeşil çanak
            g = b * .56; A = np.array([-1.22, 1.18, -.72, .70, -.24, .26]) + r.normal(0, .07, 6); G = np.array([.80, .80, .94, .94, 1.0, 1.0]) * g; K = np.array([.80, .84, .90, .95, .99, 1.0])[:, None]
            tv.dab('petal', np.full(6, ex), np.full(6, ey), G, g * .62, te + A, c0=c * .70 * K, c1=c * K, piv=(.10, .5)); tv.dab('leke', ex, ey, b * .20, b * .17, te, c0=yes(.24), c1=yes(.58)); tv.dab('yapraktek', [ex, ex], [ey, ey], b * .24, b * .09, [te - .62, te + .62], c0=yes(.26), c1=yes(.64), piv=(.1, .5))
        else:               # tomurcuk
            g = b * .42; tv.dab('petal', [ex, ex, ex], [ey, ey, ey], [g * .92, g * .92, g], g * .50, [te - .26, te + .24, te], c0=c * np.array([.62, .68, .74])[:, None], c1=c * np.array([.86, .92, 1.0])[:, None], piv=(.08, .5)); tv.dab('yapraktek', [ex, ex, ex], [ey, ey, ey], [g * .62, g * .62, g * .50], g * .24, [te - .50, te + .48, te], c0=yes(.22), c1=yes(.62), piv=(.08, .5))

def cicek_siralari(ani=(), ys=((1436, .42), (1580, .58), (1748, .78)), x=(-700, 2300), yog=.62):
    """Çayırda derinliğe göre büyüyen, kökünden sallanan çiçek ve ot sıraları."""
    P = IKLIM['gunes']; return [kat(f'd_cicek_sira{i}', lambda tv, y=y, o=o, i=i: on_cicek(tv, y, P, 50 + i, None, yog * .85 / o ** .5, o, 46 * o ** .5, (.30, .74)), (x[0], y - 330 * o - 50, x[1], y + 80), 1.4, 50 + i, par=1.0 + .05 * i, warp=govde_warp((0, y), 300 * o, 17 * o, i * 1.2, 1.2 - .05 * i, ani)) for i, (y, o) in enumerate(ys)]
