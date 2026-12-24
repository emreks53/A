# Doğa ressamları: taç, dal, ağaç, gök, bulut, dağ, orman, çayır, nehir, sonbahar zemini, kaya, ot. Hepsi firca.Tv üstüne boyar.
import numpy as np, cv2, math
from firca import *

# ================================================================ PALETLER (iklim)
IKLIM = dict(
  gunes=dict(
    gok=[(0, '#2F80C8'), (.35, '#5AA6DE'), (.65, '#93C9EA'), (.88, '#CDE7EE'), (1, '#EAF3E6')],
    bulut=[(0, '#7E95B6'), (.28, '#93A9C6'), (.46, '#BACADE'), (.60, '#E2EAF1'), (.74, '#FBFBF6'), (1, '#FFFFFC')],
    dag1=['#7FA6C6', '#9BBDD3', '#C3DAE2'], dag2=['#5F8FA6', '#7FAFB4', '#A9CEC4'],
    orman=[(0, '#2F6A5A'), (.35, '#458768'), (.65, '#74AE78'), (1, '#B9D690')], pus='#BFDCE4',
    cayir=[(0, '#1F5B3F'), (.25, '#2F7A48'), (.5, '#54A04C'), (.72, '#8CC255'), (.88, '#BEDC6B'), (1, '#E2EC94')],
    cicek=[(0, '#6A3F6E'), (.2, '#8E5587'), (.40, '#BC7AA5'), (.58, '#E3A0BE'), (.74, '#F6C4D2'), (.88, '#FDE4E6'), (1, '#FFF9F2')],
    yaprak=[(0, '#17463A'), (.25, '#246247'), (.5, '#3F8B4C'), (.72, '#7AB84F'), (.88, '#B7D860'), (1, '#E9F09A')],
    kabuk=[(0, '#2B1A1D'), (.3, '#4A2D2A'), (.6, '#7A4F3B'), (.82, '#A9774F'), (1, '#D9A873')],
    su=[(0, '#164F78'), (.4, '#2C76A6'), (.75, '#5FA9CF'), (1, '#A9DBEA')], suisik='#F2FBF6',
    guz=[(0, '#3B2419'), (.25, '#5E3B22'), (.5, '#8A5A2C'), (.72, '#B67F39'), (.88, '#D9A64F'), (1, '#F0CB7B')],
    guzyaprak=['#8E2F1D', '#B9481F', '#D96A22', '#E8922F', '#F2B843', '#A8602A', '#6E3A20'],
    tas=[(0, '#4B4F5A'), (.4, '#747882'), (.7, '#A3A5A4'), (1, '#D8D5C6')]),
  yagmur=dict(
    gok=[(0, '#5E6E7D'), (.35, '#7F8E9A'), (.65, '#9FACB2'), (.88, '#BFC8C8'), (1, '#CDD2CC')],
    bulut=[(0, '#55636F'), (.28, '#667581'), (.46, '#808E98'), (.60, '#98A4AA'), (.74, '#AEB8BA'), (1, '#C3CAC8')],
    dag1=['#74869A', '#8898A6', '#A5B1B7'], dag2=['#586E7A', '#6F868C', '#8FA3A2'],
    orman=[(0, '#34524F'), (.35, '#486A60'), (.65, '#66877238'[:7]), (1, '#8FA68A')], pus='#A9B6BA',
    cayir=[(0, '#26463A'), (.25, '#385F46'), (.5, '#557B52'), (.72, '#789A60'), (.88, '#9BB375'), (1, '#B9C795')],
    cicek=[(0, '#54415C'), (.2, '#6D5470'), (.40, '#8D6F88'), (.58, '#AE8EA2'), (.74, '#C8ACB7'), (.88, '#DBC8CB'), (1, '#E8DDD9')],
    yaprak=[(0, '#1F3F38'), (.25, '#2F5745'), (.5, '#4A7350'), (.72, '#6E9159'), (.88, '#93AC6C'), (1, '#B8C68F')],
    kabuk=[(0, '#221A1D'), (.3, '#392A2A'), (.6, '#59443B'), (.82, '#7A6352'), (1, '#9C876F')],
    su=[(0, '#2C4350'), (.4, '#476270'), (.75, '#768D96'), (1, '#A6B4B6')], suisik='#CBD6D6',
    guz=[(0, '#2A1D19'), (.25, '#432E22'), (.5, '#644630'), (.72, '#866140'), (.88, '#A68056'), (1, '#C4A277')],
    guzyaprak=['#6E2F24', '#8A4326', '#A45B2C', '#B27A3A', '#B9924C', '#7F5230', '#553123'],
    tas=[(0, '#3E424B'), (.4, '#5D626A'), (.7, '#83878A'), (1, '#AEB0AB')]),
)
IKLIM['firtina'] = dict(IKLIM['yagmur'],
    gok=[(0, '#38434F'), (.35, '#4C5963'), (.65, '#6D7A80'), (.88, '#8E9A99'), (1, '#A3ABA3')],
    bulut=[(0, '#2F3944'), (.28, '#3D4853'), (.46, '#505C67'), (.60, '#65717A'), (.74, '#7C878C'), (1, '#97A09F')],
    su=[(0, '#3E3729'), (.4, '#5E5340'), (.75, '#85775C'), (1, '#AE9F80')], suisik='#D5C9AC')

# ================================================================ TAÇ (hacimli yaprak/çiçek kütlesi)
def tac_dab(K, boy, yog=1.0, seed=0, genel=.38, golge=.42, L=None, alt=.22, gn=.16):
    """K: [(cx,cy,rx,ry,z)...] arkadan öne. Dönen: her küme için dict(x,y,v,b,th,k) (v: ışık 0..1)."""
    rng = np.random.default_rng(seed); L = ISIK if L is None else L; K = np.asarray(K, float); sira = np.argsort(K[:, 4], kind='stable')
    gx = np.average(K[:, 0], weights=K[:, 2] * K[:, 3]); gy = np.average(K[:, 1], weights=K[:, 2] * K[:, 3])
    GX = np.max(np.abs(K[:, 0] - gx) + K[:, 2]) * 1.02; GY = np.max(np.abs(K[:, 1] - gy) + K[:, 3]) * 1.02; out = []
    for k in sira:
        cx, cy, rx, ry, z = K[k]; n = int(max(8, yog * 3.4 * math.pi * rx * ry / boy ** 2)); ro = np.sqrt(rng.uniform(0, 1, n)) * 1.0; f = rng.uniform(0, 6.2832, n)
        nx, ny = ro * np.cos(f), ro * np.sin(f); nz = np.sqrt(np.clip(1 - ro * ro, 0, 1)); x, y = cx + rx * nx * 1.02, cy + ry * ny * 1.02
        ax, ay = (x - gx) / GX, (y - gy) / GY; az = np.sqrt(np.clip(1 - ax * ax - ay * ay, .04, 1)); N = np.stack([(1 - genel) * nx + genel * ax, (1 - genel) * ny + genel * ay, (1 - genel) * nz + genel * az], 1)
        N /= np.linalg.norm(N, axis=1, keepdims=True); li = N @ L; sh = np.zeros(n)
        for j in range(len(K)):
            if j == k or K[j, 4] < z - .3: continue
            for d, w in ((.30, .6), (.65, .4)):
                q = ((x + L[0] * d * K[j, 2] - K[j, 0]) / K[j, 2]) ** 2 + ((y + L[1] * d * K[j, 3] - K[j, 1]) / K[j, 3]) ** 2; sh = np.maximum(sh, w * (1.4 if K[j, 4] > z else .7) * (1 - ss(q, .55, 1.0)))
        li = li - golge * sh * 1.5 - alt * np.clip(ny, 0, 1) + gn * gur(x, y, boy * 2.6, seed + 7, 2)
        v = np.clip(.46 + .52 * li, 0, 1); b = boy * rng.uniform(.72, 1.25, n); s = np.argsort(v + rng.uniform(-.07, .07, n))
        out.append(dict(x=x[s], y=y[s], v=v[s], b=b[s], th=rng.uniform(0, 6.2832, n), k=int(k), cx=cx, cy=cy, rx=rx, ry=ry, z=z, nx=nx[s], ny=ny[s]))
    return out

def tac(tv, K, renk, boy=24, tip='yaprak', yog=1.0, seed=0, isik=.75, tek=None, tekrenk=None, tek_n=0, kenar=1.0, taban='leke', koyu=.12, jit=.035, **kw):
    """Hacimli taç: koyu taban → orta → ışık → seyrek ışık damgaları (+ tek çiçekler)."""
    rng = np.random.default_rng(seed + 99); DB = tac_dab(K, boy, yog, seed, **kw)
    for d in DB:
        n = len(d['x']); m = max(6, int(n * .5)); i = rng.integers(0, n, m)   # opak taban
        ic = np.hypot(d['nx'][i], d['ny'][i]) < (.90 if tip == 'cicekkume' else .62)
        tv.dab(taban, d['x'][i][ic], d['y'][i][ic], boy * 1.15, boy * .95, rng.uniform(0, 6.28, ic.sum()), renk=ramp(d['v'][i][ic] * .55 + koyu * .4, renk), kil=.05)
        c = ramp(d['v'], renk); hv = rng.normal(0, jit, (n, 1)) + rng.normal(0, jit * .5, (n, 3)); c = np.clip(c + hv, 0, 1)
        tv.dab(tip, d['x'], d['y'], d['b'] * 1.35, None, d['th'], c0=ramp(d['v'] - .13, renk) + hv, c1=ramp(d['v'] + .10, renk) + hv)
        # kenarda taşan tekil yapraklar
        e = np.hypot(d['nx'], d['ny']) > .86; q = np.where(e)[0][:: max(1, int(2 / max(kenar, .01)))]
        if len(q): tv.dab('ince' if tip == 'yaprak' else tip, d['x'][q] + d['nx'][q] * boy * .30, d['y'][q] + d['ny'][q] * boy * .30, d['b'][q] * .85, None, rng.uniform(0, 6.28, len(q)), c0=ramp(d['v'][q] - .1, renk), c1=ramp(d['v'][q] + .1, renk))
        # ışık: küçük, sıcak, seyrek
        g = np.where(d['v'] > isik)[0]
        if len(g):
            g = rng.choice(g, max(1, int(len(g) * .75))); tv.dab('ince' if tip == 'yaprak' else tip, d['x'][g] + rng.normal(0, boy * .2, len(g)), d['y'][g] + rng.normal(0, boy * .2, len(g)), boy * rng.uniform(.5, .8, len(g)), None, rng.uniform(0, 6.28, len(g)), c0=ramp(d['v'][g] + .02, renk), c1=ramp(d['v'][g] + .22, renk), al=.95)
        if tek and tek_n:
            p = d['v'] ** 1.2 + .15; p = p / p.sum(); g = rng.choice(n, int(tek_n * n / 100) + 1, p=p); v = np.clip(d['v'][g] + .16, 0, 1)
            tv.dab(tek, d['x'][g], d['y'][g], boy * rng.uniform(.42, .62, len(g)), None, rng.uniform(0, 6.28, len(g)), c0=ramp(v - .30, renk) if tekrenk is None else tekrenk[0], c1=ramp(v + .08, renk) if tekrenk is None else tekrenk[1])
    return DB

# ================================================================ DAL ve GÖVDE
def dal(tv, P, w0, w1, renk, seed=0, n=None, kok=0.0, yar=1.0, us=.8, purtuk=.06, maske=None, karart=None, bas=1.0, erit=0.0):
    """Tek dal/gövde: silindir ışığıyla kabuk darbeleri. P: denetim noktaları, w: yarı genişlik (dünya)."""
    rng = np.random.default_rng(seed); P = np.asarray(P, float); bo = np.sum(np.hypot(*np.diff(P, axis=0).T)); n = n or int(max(12, bo / 2.2)); Q = egri(P, n); t = np.linspace(0, 1, n)
    w = (w0 + (w1 - w0) * t ** us) * (1 + kok * np.exp(-t * 11)) * (1 + purtuk * min(1, 26 / max(w0, 1)) * np.interp(t * bo, np.arange(0, bo + 2 * max(12, w0 * .8), max(12, w0 * .8)), rng.uniform(-1, 1, len(np.arange(0, bo + 2 * max(12, w0 * .8), max(12, w0 * .8)))))) * (bas + (1 - bas) * ss(t, 0, .20))
    cok, T, N = serit(Q, w); tv0 = tv; tv = tv.pencere(cok[:, 0].min() - 2, cok[:, 1].min() - 2, cok[:, 0].max() + 2, cok[:, 1].max() + 2)
    if tv is None: return Q, w
    M = tv.poli(cok); M = M if maske is None else M * maske[tv.kes[0]:tv.kes[1], tv.kes[2]:tv.kes[3]]
    if erit: x__, y__ = tv.XY(); M = (M * ss(np.hypot(x__ - P[0, 0], y__ - P[0, 1]), .25 * erit * bo, erit * bo)).astype(np.float32)
    tv.doldur(M, ramp(np.array([.22]), renk)[0])
    if w0 * tv.o < 1.6: return Q, w
    alan = bo * (w0 + w1); en = max(1.1, min(w0, 9) * .42); say = int(5.0 * alan / (en * en * 5) + 10); i = rng.integers(0, n, say); q = rng.uniform(-1.02, 1.02, say)
    # N yönü: teğete dik; ekranda normal (N*q, sqrt(1-q^2))
    nz = np.sqrt(np.clip(1 - q * q, 0, 1)); li = N[i, 0] * q * ISIK[0] + N[i, 1] * q * ISIK[1] + nz * ISIK[2]
    x = Q[i, 0] + N[i, 0] * q * w[i]; y = Q[i, 1] + N[i, 1] * q * w[i]; v = np.clip(.30 + .62 * li + .16 * gur(x, y, max(5, w0 * .9), seed + 3, 2), .02, 1); v = v * karart(x, y) if karart else v; s = np.argsort(v + rng.uniform(-.25, .25, say))
    e = en * (w[i] / w0) ** .5; th = np.arctan2(T[i, 1], T[i, 0]) + rng.normal(0, .10, say)
    tv.dab('yassi', x[s], y[s], (e * rng.uniform(3.2, 7.5, say))[s], e[s], th[s], renk=ramp(v[s], renk) + rng.normal(0, .018, (say, 3)), kil=.12, maske=M)
    # çatlaklar ve sağ kenar ışığı
    m = int(say * .16 * yar)
    if m and w0 > 5:
        i = rng.integers(0, n, m); q = rng.uniform(-.8, .75, m); tv.dab('yassi', Q[i, 0] + N[i, 0] * q * w[i], Q[i, 1] + N[i, 1] * q * w[i], en * rng.uniform(4, 10, m), en * .30, np.arctan2(T[i, 1], T[i, 0]) + rng.normal(0, .12, m), renk=ramp(np.full(m, .06), renk), al=.75, maske=M)
        i = rng.integers(0, n, m); sg = np.sign(N[i] @ ISIK[:2]); q = sg * rng.uniform(.62, .95, m); xx = Q[i, 0] + N[i, 0] * q * w[i]; yy = Q[i, 1] + N[i, 1] * q * w[i]; vv = np.full(m, .97) * (karart(xx, yy) if karart else 1); tv.dab('kuru', xx, yy, en * rng.uniform(5, 11, m), en * .7, np.arctan2(T[i, 1], T[i, 0]), renk=ramp(vv, renk), al=.8, maske=M)
    return Q, w

def dallan(p, aci, boy, en, derin, rng, sapma=.42, kis=.74, yukari=.12, cat=2, egim=.16):
    """Çıplak ağaç iskeleti: [(P(4,2), w0, w1)], uç noktalar. aci radyan (−pi/2 yukarı)."""
    yol = []; uc = []
    def git(p, a, l, w, d):
        a1 = a + rng.normal(0, egim); a2 = a1 + rng.normal(0, egim); q1 = p + l * .5 * np.array([math.cos(a1), math.sin(a1)]); q2 = q1 + l * .5 * np.array([math.cos(a2), math.sin(a2)])
        we = w * (.66 if d > 0 else .18); yol.append((np.array([p, q1, q2]), w, we))
        if d == 0: uc.append((q2, a2)); return
        k = cat + (rng.random() < .30); ac = np.linspace(-1, 1, k) * sapma * rng.uniform(.8, 1.25) + rng.normal(0, .10, k)
        for j in range(k):
            aa = a2 + ac[j]; aa += yukari * math.sin(-math.pi / 2 - aa) * (1 if abs(((aa + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi) > .2 else 0) * -1 * 0 + yukari * (-(math.pi / 2) - aa) * .5
            git(q2, aa, l * kis * rng.uniform(.72, 1.18), we * rng.uniform(.62, .95), d - 1)
        if d >= 2 and rng.random() < .65: git(q1, a1 + rng.choice([-1, 1]) * rng.uniform(.6, 1.0), l * kis * .8, w * .42, d - 2)
    git(np.asarray(p, float), aci, boy, en, derin); return yol, uc

# ================================================================ GENÇLİK AĞACI (yerel: kök (0,0), boy ~530, taç eni ~620)
GOVDE = [(2, 10), (-8, -50), (4, -108), (-3, -160), (14, -230), (22, -310), (28, -372), (30, -424)]
DIS = [([(-6, -84), (-18, -146), (-74, -198), (-140, -226), (-196, -250), (-244, -276)], 20, 2.0), ([(10, -82), (26, -138), (92, -184), (170, -210), (222, -232), (268, -254)], 19, 2.0)]
IC = [([(-10, -112), (-20, -176), (-50, -250), (-74, -312), (-90, -352), (-98, -400)], 18, 2.0), ([(8, -112), (30, -170), (76, -226), (122, -290), (146, -332), (160, -376)], 17, 2.0)]
INCE = [([(-52, -258), (-100, -300), (-150, -340)], 8, 2), ([(20, -290), (58, -350), (92, -420)], 9, 2), ([(96, -254), (160, -292), (214, -322)], 8, 2), ([(-96, -208), (-122, -262), (-152, -298)], 7, 2), ([(-70, -300), (-60, -360), (-40, -420)], 6, 2)]
KUME_ARKA = [(-150, -332, 88, 62, -2), (-20, -372, 120, 82, -2), (105, -372, 104, 74, -2), (196, -316, 82, 56, -2), (-8, -290, 96, 54, -1.9)]
KUME_ORTA = [(-228, -272, 78, 50, 0), (-128, -404, 96, 66, 0), (30, -474, 112, 68, 0), (162, -410, 98, 64, 0), (258, -268, 80, 50, 0), (-52, -448, 74, 48, .2)]
KUME_ON = [(-162, -232, 76, 40, 1), (-74, -318, 92, 56, 1), (74, -334, 96, 56, 1.1), (188, -238, 78, 42, 1), (-236, -238, 44, 26, 1.3), (138, -292, 54, 32, 1.4), (20, -396, 66, 40, 1.2), (-108, -214, 32, 20, 1.5), (116, -204, 32, 20, 1.5), (-56, -266, 34, 24, 1.5), (84, -238, 34, 24, 1.5), (24, -296, 38, 26, 1.5), (-150, -238, 42, 24, 1.6), (-206, -262, 40, 24, 1.6), (156, -216, 40, 24, 1.6), (212, -240, 40, 24, 1.6)]
# yapraklı/çiçekli hâl (tac varken): kalın dallar taca girerken incelmiş olur, ikişer ince dala ayrılır, uçlar tacın içinde biter
GOVDE_C = [(2, 10), (-8, -50), (4, -108), (-3, -160), (12, -222), (20, -268), (25, -306)]
DAL_C = [([(-4, -88), (-15, -140), (-35, -184), (-49, -216), (-57, -242), (-60, -264)], 18, 1.7), ([(8, -86), (25, -140), (76, -182), (118, -199), (142, -208), (160, -216)], 18, 1.7),
         ([(-9, -112), (-13, -172), (-18, -222), (-26, -254), (-31, -276), (-32, -292)], 16, 1.7), ([(8, -112), (29, -168), (62, -214), (80, -236), (90, -248), (97, -256)], 16, 1.7)]
CATAL_C = [([(-40, -194), (-52, -207), (-62, -214), (-70, -222)], 4.6), ([(-15, -196), (-8, -222), (-6, -246), (-9, -266)], 4.4), ([(-47, -212), (-46, -234), (-39, -256)], 4.2), ([(8, -205), (2, -236), (-4, -262), (0, -284)], 4.6), ([(14, -226), (34, -246), (45, -268), (50, -284)], 4.8),
           ([(45, -192), (52, -220), (50, -246), (56, -262)], 4.8), ([(66, -219), (92, -230), (114, -240)], 4.2), ([(86, -187), (116, -188), (146, -194), (170, -205)], 5.0), ([(98, -192), (112, -208), (122, -224)], 3.8)]
def _yer(K, X, Y, s): return [(X + a * s, Y + b * s, rx * s, ry * s, z) for a, b, rx, ry, z in K]
def genclik_dallari(tv, X, Y, s, P, seed=8, gece=.55, ince=False):
    r = P['kabuk']; f = lambda Q: [(X + a * s, Y + b * s) for a, b in Q]
    kar_ = lambda x, y: 1 - gece * ss(-(y - Y) / s, 120, 235)      # tacın altına doğru gölge
    x_, y_ = tv.XY(); M = np.broadcast_to(1 - ss(y_ + 3 * np.sin(x_ / 7.) - (Y + 7 * s), -1.5, 1.5), (tv.H, tv.W)).astype(np.float32)
    if ince:
        for i, (Q, w0, w1) in enumerate(INCE): dal(tv, f(Q), w0 * s, w1 * s, r, seed + i, karart=kar_)
    if not ince:
        for i, (Q, w0, w1) in enumerate(DAL_C[:2]): dal(tv, f(Q), w0 * 1.06 * s, w1 * s, r, seed + 10 + i, us=.60, karart=kar_, bas=.42)
        for i, (Q, w0) in enumerate(CATAL_C): dal(tv, f(Q), w0 * s, 1.0 * s, r, seed + 30 + i, us=.7, karart=kar_)
        dal(tv, f(GOVDE_C), 34 * s, 1.9 * s, r, seed + 50, kok=.75, purtuk=.05, us=.70, maske=M, karart=kar_)
        for i, (Q, w0, w1) in enumerate(DAL_C[2:]): dal(tv, f(Q), w0 * 1.06 * s, w1 * s, r, seed + 20 + i, us=.60, karart=kar_, bas=.35, erit=.22)
        for k, (a, b, c) in enumerate([(-1, 60, 11), (1, 62, 11), (-1, 30, 10), (1, 34, 9)]):
            dal(tv, f([(a * 5, -84), (a * (5 + (b - 5) * .20), -44), (a * (5 + (b - 5) * .54), -14), (a * b, 9)]), c * s, 4 * s, r, seed + 70 + k, maske=M, erit=.62, karart=lambda x, y: .86 + 0 * x)
        rg = np.random.default_rng(seed + 90); U = np.array([Q[-1] for Q, _ in CATAL_C] + [Q[-1] for Q, _, _ in DAL_C] + [GOVDE_C[-1]]); q = np.repeat(np.arange(len(U)), 5); n = len(q); a = U[q, 0] + rg.normal(0, 6, n); b = U[q, 1] - 5 + rg.normal(0, 6.5, n); v = np.clip(.40 - (b - U[q, 1]) * .022 + (a - U[q, 0]) * .010 + rg.normal(0, .06, n), .22, .84); o = np.argsort(v)      # uçlara oturan çiçek kümeleri
        tv.dab('cicekkume', X + a[o] * s, Y + b[o] * s, rg.uniform(13, 20, n) * s, None, rg.uniform(0, 6.28, n), c0=ramp(v[o] - .13, P['cicek']), c1=ramp(v[o] + .10, P['cicek'])); return
    for i, (Q, w0, w1) in enumerate(DIS): dal(tv, f(Q), w0 * s, w1 * s, r, seed + 10 + i, us=.72, karart=kar_)
    dal(tv, f(GOVDE), 33 * s, 2.4 * s, r, seed + 50, kok=.8, purtuk=.05, us=.62, maske=M, karart=kar_)
    for i, (Q, w0, w1) in enumerate(IC): dal(tv, f(Q), w0 * s, w1 * s, r, seed + 20 + i, us=.72, karart=kar_, bas=.35, erit=.22)
    for k, (a, b, c) in enumerate([(-1, 60, 11), (1, 64, 11), (-1, 30, 10), (1, 34, 9)]):   # kök kabartıları: gövdeden eriyerek çıkar, tabana içbükey yayılır
        dal(tv, f([(a * 9, -86), (a * (9 + (b - 9) * .22), -44), (a * (9 + (b - 9) * .55), -14), (a * b, 9)]), c * s, 4 * s, r, seed + 70 + k, maske=M, erit=.62, karart=lambda x, y: .86 + 0 * x)
def genclik_taci(tv, X, Y, s, P, hangi, seed=40, boy=25, tek_n=16, yog=1.0):
    K = dict(arka=KUME_ARKA, on=KUME_ORTA + KUME_ON)[hangi]; R = P['cicek']
    if hangi == 'arka': R = [(p, ramp(np.array([p * .74]), P['cicek'])[0]) for p, c in R]
    tac(tv, _yer(K, X, Y, s), R, boy * s, 'cicekkume', yog, seed, isik=.70, tek='cicek' if hangi == 'on' else None, tek_n=tek_n, golge=.46, genel=.40, alt=.26, jit=.02)
    if hangi == 'on':     # aralarda taze yeşil yapraklar
        rng = np.random.default_rng(seed + 5); K2 = _yer(K, X, Y, s); n = 90; k = rng.integers(0, len(K2), n); f = rng.uniform(0, 6.28, n); ro = np.sqrt(rng.uniform(.1, 1, n))
        x = np.array([K2[i][0] for i in k]) + ro * np.cos(f) * np.array([K2[i][2] for i in k]); y = np.array([K2[i][1] for i in k]) + ro * np.sin(f) * np.array([K2[i][3] for i in k])
        v = np.clip(.45 + .4 * (np.cos(f) * .56 - np.sin(f) * .62) * ro, 0, 1); tv.dab('ince', x, y, 13 * s, None, rng.uniform(0, 6.28, n), c0=ramp(v - .1, P['yaprak']), c1=ramp(v + .2, P['yaprak']), al=.9)

# ================================================================ YARDIMCI: eğri kenar fonksiyonu
def kenar_fn(P):
    P = np.asarray(P, float); Q = egri(P, 60 * len(P)); o = np.argsort(Q[:, 0]); return lambda x: np.interp(x, Q[o, 0], Q[o, 1])
def alan_maske(tv, ust=None, alt=None, dalga=0.0, seed=0, yum=.9):
    """ust(x)..alt(x) arası maske (elle kesilmiş hafif dalgalı kenar)."""
    x, y = tv.XY(); M = np.ones((tv.H, tv.W), np.float32); xx = x[0]
    if ust is not None: e = ust(xx) + dalga * gur(xx, 0 * xx, 14, seed, 2); M *= ss((y - e[None, :]) * tv.o, -yum, yum).astype(np.float32)
    if alt is not None: e = alt(xx) + dalga * gur(xx, 0 * xx + 50, 14, seed + 1, 2); M *= (1 - ss((y - e[None, :]) * tv.o, -yum, yum)).astype(np.float32)
    return M

# ================================================================ GÖK
def gok(tv, y0, y1, P, seed=1):
    x, y = tv.XY(); t = np.clip((y - y0) / (y1 - y0), 0, 1); tv.C[:] = ramp(t[:, 0], P['gok'])[:, None, :]; tv.A[:] = 1; rng = np.random.default_rng(seed)
    for l0, l1, w0, w1, yog, al, js in ((150, 330, 26, 46, 2.2, .85, .030), (70, 200, 13, 27, 1.5, .8, .024)):
        n = int(yog * (tv.x1 - tv.x0) * (tv.y1 - tv.y0) / ((l0 + l1) / 2 * (w0 + w1) / 2)); X = rng.uniform(tv.x0 - 60, tv.x1 + 60, n); Y = rng.uniform(tv.y0 - 10, tv.y1 + 10, n)
        tt = (Y - y0) / (y1 - y0); c = ramp(np.clip(tt + .045 * gur(X, Y * 2.2, 160, seed, 3), 0, 1), P['gok']) + rng.normal(0, js * .55, (n, 1)); th = .05 * gur(X, Y, 260, seed + 4, 2)
        tv.dab('yassi', X, Y, rng.uniform(l0, l1, n), rng.uniform(w0, w1, n), th, renk=c, kil=.035, al=al)

# ================================================================ KÜMÜLÜS
def bulut(tv, K, taban, P, seed=3, fircа=.21, isik=.0, tabdal=5):
    """K: [(cx,cy,rx,ry,z)] kule kümeleri; taban: düz alt kenar y'si."""
    rng = np.random.default_rng(seed); K = np.asarray(K, float); yt = np.min(K[:, 1] - K[:, 3]); R = P['bulut']; x, y = tv.XY()
    tabf = lambda xx: taban + tabdal * gur(xx, 0 * np.asarray(xx), 60, seed, 2); M = alan_maske(tv, None, tabf, 1.2, seed); U = np.zeros((tv.H, tv.W), np.float32)
    for cx, cy, rx, ry, z in K:
        th = np.linspace(0, 6.2832, 60); q = 1 + .035 * gur(np.cos(th) * 3 + cx, np.sin(th) * 3 + cy, 1.0, seed, 2); U = np.maximum(U, tv.poli(np.stack([cx + rx * q * np.cos(th), cy + ry * q * np.sin(th)], 1)))
    M = M * U; tv.doldur(M, ramp(np.array([.26]), R)[0]); acik = R is IKLIM['gunes']['bulut'] or R[-1] == IKLIM['gunes']['bulut'][-1]
    if acik: tv.doldur(M * (1 - ss((y - yt) / (taban - yt), .50, .82)).astype(np.float32), ramp(np.array([.555]), R)[0])      # üst gövdenin boşlukları açık ara tonda kalır
    gx = K[:, 0].mean(); gy = K[:, 1].mean(); GX = np.max(np.abs(K[:, 0] - gx) + K[:, 2]); GY = np.max(np.abs(K[:, 1] - gy) + K[:, 3])
    for k in np.argsort(K[:, 4], kind='stable'):
        cx, cy, rx, ry, z = K[k]; b = max(fircа * (rx * ry) ** .5, 7.0); n = int(5.2 * math.pi * rx * ry / (b * b * 2.3)); ro = np.sqrt(rng.uniform(0, 1, n)); f = rng.uniform(0, 6.2832, n)
        nx, ny = ro * np.cos(f), ro * np.sin(f); nz = np.sqrt(1 - ro * ro); X, Y = cx + rx * nx, cy + ry * ny; li = (.8 * nx + .2 * (X - gx) / GX) * ISIK[0] + (.8 * ny + .2 * (Y - gy) / GY) * ISIK[1] + nz * ISIK[2]
        sh = np.zeros(n)
        for j in range(len(K)):
            if j == k or K[j, 4] < z: continue
            q = ((X + .4 * K[j, 2] * ISIK[0] - K[j, 0]) / K[j, 2]) ** 2 + ((Y + .4 * K[j, 3] * ISIK[1] - K[j, 1]) / K[j, 3]) ** 2; sh = np.maximum(sh, 1 - ss(q, .6, 1.0))
        tb = (Y - yt) / (taban - yt); v = .50 + .46 * li - .30 * sh - .50 * ss(tb, .52, .98) + .07 * gur(X, Y, b * 3, seed + 5, 2) + isik; v = np.where((v < .60) & acik, v + (.60 - v) * .62 * (1 - ss(tb, .42, .72)), v); s = np.argsort(v + rng.uniform(-.08, .08, n))
        th = np.arctan2(nx * ry, -ny * rx) + rng.normal(0, .22, n); th = np.where(tb > .8, rng.normal(0, .08, n), th); l = b * rng.uniform(1.5, 2.6, n) * (.55 + .45 * (1 - ro)); w = b * rng.uniform(.75, 1.1, n)
        tip_ = rng.random(n) < (2 if acik else .5)      # güneşli kümülüste kıllı düz fırça yok (tarak izi bırakıyordu)
        for tp, qq in (('leke', tip_), ('yassi', ~tip_)):
            ss_ = s[qq[s]]; tv.dab(tp, X[ss_], Y[ss_], l[ss_], w[ss_] * (1.15 if tp == 'leke' else 1), th[ss_], renk=ramp(v[ss_], R) + rng.normal(0, .008, (len(ss_), 1)), kil=.03, maske=M)
        e = np.where((ro > .80) & (nx * ISIK[0] + ny * ISIK[1] > .28) & (tb < .62) & (sh < .3))[0]     # üst kenarı beyazla kes
        if len(e): tv.dab('leke', X[e], Y[e], b * rng.uniform(.9, 1.35, len(e)), None, 0, renk=ramp(np.full(len(e), .93 + isik), R), kil=.02, maske=M)
    if acik:      # ışığı siluetin sınırına götür: birleşik dış kenarın güneşe bakan yayları
        for j, (cx, cy, rx, ry, z) in enumerate(K):
            n = int(max(10, 6.28 * (rx * ry) ** .5 / 3.2)); f = np.linspace(0, 6.2832, n, endpoint=False) + rng.uniform(0, .2); nx, ny = np.cos(f), np.sin(f); X, Y = cx + rx * nx, cy + ry * ny; dis = np.ones(n, bool)
            for i in range(len(K)):
                if i != j: dis &= ((X - K[i, 0]) / K[i, 2]) ** 2 + ((Y - K[i, 1]) / K[i, 3]) ** 2 > .93
            li = nx * ISIK[0] + ny * ISIK[1]; tb = (Y - yt) / (taban - yt); q = np.where(dis & (tb < .66) & (li > .10))[0]
            if len(q): b = max(fircа * (rx * ry) ** .5, 7.0); v = np.clip(.70 + .34 * li[q] - .30 * ss(tb[q], .45, .85) + rng.normal(0, .02, len(q)), .5, .97); tv.dab('leke', X[q] - nx[q] * b * .22, Y[q] - ny[q] * b * .22, b * rng.uniform(.9, 1.4, len(q)), b * rng.uniform(.7, 1.0, len(q)), np.arctan2(nx[q] * ry, -ny[q] * rx), renk=ramp(v, R), kil=.015, maske=M)
        n = int((np.max(K[:, 0] + K[:, 2]) - np.min(K[:, 0] - K[:, 2])) / 7); X = rng.uniform(np.min(K[:, 0] - K[:, 2]), np.max(K[:, 0] + K[:, 2]), n); Y = taban - np.abs(rng.normal(0, (taban - yt) * .07, n)); tv.dab('leke', X, Y, rng.uniform(30, 80, n), rng.uniform(7, 15, n), rng.normal(0, .04, n), renk=ramp(rng.uniform(.10, .36, n), R), kil=.02, al=.55, maske=M); return
    n = int((np.max(K[:, 0] + K[:, 2]) - np.min(K[:, 0] - K[:, 2])) / 9); X = rng.uniform(np.min(K[:, 0] - K[:, 2]), np.max(K[:, 0] + K[:, 2]), n); Y = taban - np.abs(rng.normal(0, (taban - yt) * .10, n))
    tv.dab('kuru', X, Y, rng.uniform(40, 120, n), rng.uniform(4, 9, n), 0, renk=ramp(rng.uniform(.06, .34, n), R), kil=.03, al=.7, maske=M)

def bulut_kume(cx, taban, g, h, seed, n=30):
    """Karnabahar lobları olan kümülüs iskeleti (zarf + küçük loblar)."""
    r = np.random.default_rng(seed); u0 = r.uniform(-.25, .25); K = [(cx + g * q, taban - h * .20, g * .19, h * .20, -2) for q in (-.17, 0, .17)] + [(cx + u0 * g * .5 + g * q, taban - h * .40, g * .15, h * .24, -2) for q in (-.09, .09)]
    zarf = lambda u: (1 - abs(u) ** 2.4) * (.38 + .62 * math.exp(-((u - u0) * 1.7) ** 2)) * (1 + .22 * float(gur(np.array([u * 3 + seed]), np.array([0.0]), 1.0, seed, 2)[0]))
    for i in range(n):
        u = (i + .5) / n * 1.88 - .94 + r.uniform(-.05, .05); e = zarf(u); yk = h * e * (1 if i % 2 else r.uniform(.35, .85)); ry = h * r.uniform(.105, .165) * (.65 + .55 * e); rx = ry * r.uniform(1.15, 1.5)
        K.append((cx + u * g * .5, taban - max(ry * .30, yk - ry), rx, ry, -yk / h + r.uniform(-.1, .1)))
    for u in np.linspace(-.80, .80, max(8, n // 2)): e = zarf(u); ry = h * r.uniform(.055, .095); K.append((cx + u * g * .5 + r.normal(0, g * .012), taban - ry * r.uniform(.45, 1.1), ry * r.uniform(1.3, 1.9), ry, r.uniform(.05, .3)))
    for i in range(int(n * .7)):
        u = r.uniform(-.8, .8); e = zarf(u); yk = h * e * r.uniform(.15, .75); ry = h * r.uniform(.09, .15) * (.6 + .5 * e); K.append((cx + u * g * .5, taban - max(ry * .3, yk - ry * .6), ry * r.uniform(1.2, 1.6), ry, -yk / h + .1 + r.uniform(-.1, .1)))
    return K

# ================================================================ DAĞ, ORMANLI TEPE
def dag(tv, ust, alt_y, renk, pus, seed=2, olcek=80, boy=44, pusgu=.75):
    x, y = tv.XY(); rng = np.random.default_rng(seed); M = alan_maske(tv, ust, None, 1.6, seed); tv.doldur(M, hx(renk[1]))
    n = int(5.5 * (tv.x1 - tv.x0) * (tv.y1 - tv.y0) / (boy * boy * .24)); X = rng.uniform(tv.x0, tv.x1, n); Y = rng.uniform(tv.y0, tv.y1, n); u = ust(X); i = Y > u - 6; X, Y, u = X[i], Y[i], u[i]; n = len(X)
    q = lambda a, b: 1 - np.abs(gur(a + .5 * (b - u), b * .55, olcek, seed + 2, 3)); d = (q(X + 4, Y) - q(X - 4, Y)) / 8 * olcek; yz = np.tanh(d * 1.5); v = .5 + .42 * yz + .06 * gur(X, Y, 30, seed + 9, 2)
    th = np.where(yz > 0, math.radians(58), math.radians(118)) + rng.normal(0, .2, n); t = ss((Y - u) / (alt_y - u + 1e-6), .05, .95) * pusgu; c = ramp(v, renk); c = c * (1 - t[:, None]) + hx(pus) * t[:, None]; s = np.argsort(Y)
    tv.dab('yassi', X[s], Y[s], (boy * rng.uniform(.5, 1.2, n))[s], (boy * rng.uniform(.16, .28, n))[s], th[s], renk=c[s], kil=.035, maske=M)

def orman(tv, ust, alt, P, b0=16, b1=34, seed=5, tip='agacik', yog=1.0, pus=.35, cam=.25, vg=0.0, renk=None):
    """Ağaç topaklarıyla örtülü tepe: uzakta küçük, yakında büyük."""
    rng = np.random.default_rng(seed); R = renk or P['orman']; M = alan_maske(tv, ust, None, 1, seed); tv.doldur(M, ramp(np.array([.25]), R)[0]); H = tv.y1 - tv.y0; bo = (b0 + b1) / 2; n = int(yog * 3.6 * (tv.x1 - tv.x0) * H / (bo * bo * .8))
    X = rng.uniform(tv.x0, tv.x1, n); Y = rng.uniform(tv.y0, tv.y1, n); u = ust(X); a = alt(X); i = (Y > u - 1) & (Y < a); X, Y, u, a = X[i], Y[i], u[i], a[i]; t = np.clip((Y - u) / (a - u + 1e-6), 0, 1); b = (b0 + (b1 - b0) * t) * rng.uniform(.75, 1.25, len(X)); s = np.argsort(Y); X, Y, t, b = X[s], Y[s], t[s], b[s]
    v = np.clip(.52 + .20 * gur(X, Y, 90, seed + 1, 3) + .10 * rng.uniform(-1, 1, len(X)) + vg, 0, 1); p = (pus * (1 - t) ** 1.3)[:, None]; k0 = ramp(v - .30, R) * (1 - p) + hx(P['pus']) * p; k1 = ramp(v + .26, R) * (1 - p) + hx(P['pus']) * p; c = rng.random(len(X)) < cam
    for tp, q in ((tip, ~c), ('cam', c)):
        pass
    ad = np.where(c, 1, 0)      # sıra korunarak bas (iki tip art arda küçük gruplarla)
    kes = np.flatnonzero(np.diff(ad)) + 1; par = np.split(np.arange(len(X)), kes) if len(kes) < 4000 else None
    if par is None or len(X) == 0: tv.dab(tip, X, Y, b, None, 0, c0=k0, c1=k1); return
    for g in par:
        if len(g) == 0: continue
        if ad[g[0]]: tv.dab('cam', X[g], Y[g], b[g] * 1.5, b[g] * .95, -math.pi / 2 * 0, c0=k0[g] * .92, c1=k1[g] * .94, piv=(.5, .9))
        else: tv.dab(tip, X[g], Y[g], b[g], None, 0, c0=k0[g], c1=k1[g], piv=(.5, .7))

# ================================================================ ÇAYIR
def cayir(tv, ust, alt, P, y_ufuk, k=.030, seed=7, golge=(), yol=None, isik=0.0, ot=1.0, cicek=1.0, cicek_renk=('#FFFDF6', '#FBE58A', '#F6C1D3', '#D9C7F2'), petal=None, v_fn=None, R=None, duz=1.0, enaz=5.0, gurol=150, kars=1.0, yerlik=1.0):
    """Derinlikli çayır: uzakta yatay darbeler, yakında ot tutamları. boy(y)=k*(y-y_ufuk) ile büyür."""
    rng = np.random.default_rng(seed); R = R or P['cayir']; M = alan_maske(tv, ust, alt, 1.4, seed); tv.doldur(M, ramp(np.array([.45]), R)[0]); boy = lambda y: np.maximum(enaz * .35, k * (y - y_ufuk) * 10)
    def v(x, y):
        o = np.maximum(.25, (y - y_ufuk) / 400); r = .53 + isik + kars * (.20 * gur(x / o, y * 3.2 / o, gurol, seed, 3) + .08 * gur(x / o, y * 3 / o, 32, seed + 3, 2))
        for cx, cy, rx, ry, g in golge:
            q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + .35 * gur(x, y * 2.5, 16, seed + 11, 2); r = r - g * (1 - ss(q, .45, 1.15))
        return r + (v_fn(x, y) if v_fn else 0)
    # 1) zemin darbeleri: y'ye göre yoğunluk
    ys = np.linspace(tv.y0, tv.y1, 60); parca = []
    for a, b in zip(ys[:-1], ys[1:]):
        q = boy((a + b) / 2); l = max(enaz * 2.2, q * 1.25); w = max(enaz * .42, q * .24); n = int(3.0 * duz * (tv.x1 - tv.x0) * (b - a) / (l * w)) + 1; parca.append((rng.uniform(tv.x0 - 20, tv.x1 + 20, n), rng.uniform(a, b, n), np.full(n, l), np.full(n, w)))
    X, Y, Lb, Wb = [np.concatenate(q) for q in zip(*parca)]; s = np.argsort(Y); X, Y, Lb, Wb = X[s], Y[s], Lb[s], Wb[s]; n = len(X); c = ramp(np.clip(v(X, Y) + rng.normal(0, .035, n), 0, 1), R)
    tv.dab('yassi', X, Y, Lb * rng.uniform(.6, 1.4, n), Wb * rng.uniform(.7, 1.3, n), rng.normal(0, .05, n), renk=c, kil=.07, maske=M)
    YM = None
    if yol is not None: YM = yol(tv, M, rng, v)
    # 2) ot tutamları (yakınlaştıkça büyür) + çiçekler: birlikte y sırasında
    if ot:
        parca = []
        for a, b in zip(ys[:-1], ys[1:]):
            q = boy((a + b) / 2) * 1.0
            if q < enaz: continue
            n = int(1.25 * ot * (tv.x1 - tv.x0) * (b - a) / (q * q * .42)) + 1; parca.append((rng.uniform(tv.x0 - 10, tv.x1 + 10, n), rng.uniform(a, b, n), np.full(n, q)))
        if parca:
            X, Y, B = [np.concatenate(q) for q in zip(*parca)]; tut = gur(X / 1.4, Y * 2.2, 70, seed + 21, 3) + rng.uniform(-.5, .5, len(X)) > -.30; u = ust(X) if ust else -1e9; tut &= (Y - B * .30 > u)
            if YM is not None: tut &= ~YM(X, Y)
            X, Y, B = X[tut], Y[tut], B[tut]; s = np.argsort(Y); X, Y, B = X[s], Y[s], B[s]; vv = v(X, Y) + rng.normal(0, .05, len(X))
            tv.dab('ot', X, Y, B * rng.uniform(.8, 1.35, len(X)), B * rng.uniform(.75, 1.15, len(X)), rng.normal(0, .06, len(X)), c0=ramp(vv - .20, R), c1=ramp(vv + .17, R), piv=(.5, .97), al=.96)
    if cicek:
        n = int(700 * cicek); X = rng.uniform(tv.x0, tv.x1, n * 6); yy = rng.uniform(0, 1, n * 6) ** 1.0; Y = tv.y0 + (tv.y1 - tv.y0) * yy; oz = np.maximum(.3, (Y - y_ufuk) / 400); kk = rng.random(len(X)) < .018 + .95 * ss(gur(X / oz, Y * 2.2 / oz, 58, seed + 31, 2), .22, .62); kk &= (rng.random(len(X)) < np.clip(60 / (boy(Y) ** 1.2 + 6), .02, 1)); u = ust(X) if ust else -1e9; kk &= (Y > u + 3)
        if alt is not None: kk &= Y < alt(X) - 2
        if YM is not None: kk &= ~YM(X, Y)
        X, Y = X[kk], Y[kk]; B = boy(Y); dr = rng.uniform(.50, 1.15, len(X)); tut = []      # en küçük aralık (perspektif: y'de sıkışık), karışık sırayla
        for i in range(len(X)):
            if not tut or np.min(((X[tut] - X[i]) / B[i]) ** 2 + ((Y[tut] - Y[i]) * 1.9 / B[i]) ** 2) > dr[i] ** 2: tut.append(i)
        X, Y = X[tut], Y[tut]; s = np.argsort(Y); X, Y = X[s], Y[s]; B = boy(Y); vv = np.clip(v(X, Y), .2, 1); ci = np.array([hx(q) if P is IKLIM['gunes'] else kar(kar(q, P['pus'], .42), P['cayir'][1][1], .18) for q in cicek_renk])[(np.floor((gur(X, Y * 2, 130, seed + 41, 2) * .5 + .5) * len(cicek_renk) * .999 + rng.normal(0, .8, len(X)))).clip(0, len(cicek_renk) - 1).astype(int)]
        kc = (.62 + .42 * vv)[:, None]; yak = B > 11
        for q, tp, k_, e in ((~yak, 'leke', .30, .8), (yak, 'cicek', .62, .82)):
            if q.any(): tv.dab(tp, X[q], Y[q] - B[q] * .45, np.maximum(1.6, B[q] * k_ * rng.uniform(.7, 1.25, q.sum())), np.maximum(1.2, B[q] * k_ * e * rng.uniform(.7, 1.1, q.sum())), 0 if tp == 'leke' else rng.normal(0, .12, q.sum()), c0=(ci[q] * kc[q] * (.80 if tp == 'leke' else .74)), c1=(ci[q] * np.minimum(1, kc[q] * 1.12)), maske=None)
        if yak.any(): tv.dab('leke', X[yak], Y[yak] - B[yak] * .45, B[yak] * .13, B[yak] * .10, 0, renk='#E9B23C')
    if petal:       # ağacın altındaki dökülmüş çiçek yaprakları
        cx, cy, rx, ry, n = petal; f = rng.uniform(0, 6.28, n); r = np.abs(rng.normal(0, .5, n)); X, Y = cx + rx * r * np.cos(f), cy + ry * r * np.sin(f); q = np.ones(n, bool)
        if ust: q &= Y > ust(X) + 2
        if alt: q &= Y < alt(X) - 2
        X, Y = X[q], Y[q]; vv = np.clip(v(X, Y) + .25 + rng.normal(0, .12, len(X)), .2, 1); tv.dab('leke', X, Y, np.maximum(2.0, boy(Y) * .36) * rng.uniform(.7, 1.3, len(X)), np.maximum(1.2, boy(Y) * .18), rng.normal(0, .3, len(X)), renk=ramp(vv, P['cicek']), al=.95)
    tv.kirp(np.maximum(M, (tv.XY()[1] < 1e9) * M)) if ot == 0 else None

# ================================================================ NEHİR (yukarının aynasından örneklenir)
def nehir(tv, ust, alt, kaynak, P, seed=11, sik=1.12, yans=.72, derin=1.0, b0=26, b1=150, isilti=1.0, golge_kiyi=.35):
    """kaynak(x,y)->rgb: kıyının üstündeki sahne. Darbeler aynadan renk alır; yaklaştıkça suyun kendi rengi baskınlaşır."""
    rng = np.random.default_rng(seed); M = alan_maske(tv, ust, alt, 1.2, seed); x, y = tv.XY(); tv.doldur(M, hx(P['su'][1][1])); X, Y, T = [], [], []
    ys = np.linspace(tv.y0, tv.y1, 50)
    for a, b in zip(ys[:-1], ys[1:]):
        m = (a + b) / 2; xx = np.linspace(tv.x0, tv.x1, 200); t = np.clip((m - ust(xx)) / (alt(xx) - ust(xx)), 0, 1).mean(); l = b0 + (b1 - b0) * t; w = max(1.6, l * .085); n = int(4.6 * (tv.x1 - tv.x0) * (b - a) / (l * w)) + 1; X.append(rng.uniform(tv.x0 - 30, tv.x1 + 30, n)); Y.append(rng.uniform(a, b, n)); T.append(np.full(n, l))
    X, Y, Lb = map(np.concatenate, (X, Y, T)); u, a = ust(X), alt(X); i = (Y > u - 3) & (Y < a + 3); X, Y, Lb, u, a = X[i], Y[i], Lb[i], u[i], a[i]; n = len(X); t = np.clip((Y - u) / (a - u), 0, 1); s = np.argsort(Y + rng.uniform(-6, 6, n)); X, Y, Lb, u, t = X[s], Y[s], Lb[s], u[s], t[s]
    ys_ = u - (Y - u) * sik + rng.normal(0, 3 + 26 * t, n); xs_ = X + rng.normal(0, 2 + 15 * t, n); r = kaynak(xs_, ys_); su = ramp(np.clip(.86 - .78 * t + .16 * gur(X / 3, Y, 26, seed + 2, 2), 0, 1), P['su']); k = (yans * (1 - .55 * t ** .8) * derin)[:, None]; c = r * .90 * k + su * (1 - k)
    dk = golge_kiyi * (1 - ss((Y - u), 1, 13)); c = c * (1 - dk[:, None]) + hx(P['su'][0][1]) * dk[:, None]; c = c + rng.normal(0, .014, (n, 1)); tv.dab('yassi', X, Y, Lb * rng.uniform(.6, 1.5, n), np.maximum(1.5, Lb * .085 * rng.uniform(.7, 1.5, n)), rng.normal(0, .012, n), renk=c, kil=.05, maske=M)
    # açık kırışıklar
    m = int(isilti * (tv.x1 - tv.x0) * .30); X = rng.uniform(tv.x0, tv.x1, m); t = rng.beta(1.2, 1.6, m); u, a = ust(X), alt(X); Y = u + (a - u) * t; g = gur(X / 2.5, Y, 40, seed + 8, 2) > -.05; X, Y, t = X[g], Y[g], t[g]
    tv.dab('kuru', X, Y, (18 + 90 * t) * rng.uniform(.6, 1.4, len(X)), 1.4 + 3.2 * t, 0, renk=ramp(np.clip(.92 - .25 * t, 0, 1), P['su']), al=.55, maske=M)
    return M

# ================================================================ SONBAHAR ZEMİNİ
def yaprak_sac(tv, X, Y, B, P, rng, bas=.42, al=1.0, isik=0.0):
    R = np.array([hx(c) for c in P['guzyaprak']]); c = R[rng.integers(0, len(R), len(X))] * rng.uniform(.80, 1.12, (len(X), 1)) + isik; th = rng.uniform(0, 6.28, len(X)); k = np.abs(np.sin(th)); L = B * (1 - k * (1 - bas)); W = B * .5 * (bas + (1 - bas) * k)
    tv.dab('yassi', X - B * .05, Y + B * .12, L * 1.0, W * .8, th * 0, renk=ramp(np.full(len(X), .06), P['guz']), al=.35 * al); tv.dab('yapraktek', X, Y, L, W, np.arctan2(np.sin(th) * bas, np.cos(th)), c0=c * .74, c1=np.clip(c * 1.16, 0, 1), al=al)

def guz_zemin(tv, ust, P, y_ufuk, k=.030, seed=12, yaprak=1.0, golge=(), v_fn=None, ot=1.0, kiyi=26, tas=1.0, koyul=.0):
    rng = np.random.default_rng(seed); R = P['guz']; M = alan_maske(tv, ust, None, 2.2, seed); tv.doldur(M, ramp(np.array([.4]), R)[0]); boy = lambda y: np.maximum(3.0, k * (y - y_ufuk) * 10)
    def v(x, y):
        o = np.maximum(.3, (y - y_ufuk) / 500); r = .50 + .19 * gur(x / o, y * 3 / o, 170, seed, 3) + .08 * gur(x / o, y * 3 / o, 30, seed + 3, 2) - koyul * ss(y, tv.y0 + 150, tv.y1)
        for cx, cy, rx, ry, g in golge: r = r - g * (1 - ss(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + .3 * gur(x, y * 2.5, 18, seed + 11, 2), .4, 1.15))
        return r + (v_fn(x, y) if v_fn else 0)
    ys = np.linspace(tv.y0, tv.y1, 60); q_ = []
    for a, b in zip(ys[:-1], ys[1:]):
        q = float(boy((a + b) / 2)); l, w = q * 1.8, q * .30; n = int(3.4 * (tv.x1 - tv.x0) * (b - a) / (l * w)) + 1; q_.append((rng.uniform(tv.x0 - 30, tv.x1 + 30, n), rng.uniform(a, b, n), np.full(n, l), np.full(n, w)))
    X, Y, Lb, Wb = [np.concatenate(q) for q in zip(*q_)]; s = np.argsort(Y); X, Y, Lb, Wb = X[s], Y[s], Lb[s], Wb[s]; n = len(X); tv.dab('yassi', X, Y, Lb * rng.uniform(.5, 1.4, n), Wb * rng.uniform(.7, 1.4, n), rng.normal(0, .06, n), renk=ramp(np.clip(v(X, Y) + rng.normal(0, .045, n), 0, 1), R), kil=.09, maske=M)
    # kıyı kesiti: koyu ıslak toprak + taşlar
    n = int((tv.x1 - tv.x0) / 3.2); X = rng.uniform(tv.x0, tv.x1, n); u = ust(X); Y = u + rng.uniform(1, kiyi, n) ** 1.0; tv.dab('yassi', X, Y, rng.uniform(16, 46, n), rng.uniform(4, 9, n), rng.normal(0, .08, n), renk=ramp(np.clip(.05 + .30 * (Y - u) / kiyi + rng.normal(0, .04, n), 0, 1), R), kil=.08, maske=M, al=.9)
    n = int((tv.x1 - tv.x0) / 6); X = rng.uniform(tv.x0, tv.x1, n); tv.dab('kuru', X, ust(X) + kiyi * .95 + rng.normal(0, 2, n), rng.uniform(20, 60, n), rng.uniform(3, 6, n), rng.normal(0, .05, n), renk=ramp(rng.uniform(.7, .92, n), R), maske=M, al=.8)
    if tas:
        n = int((tv.x1 - tv.x0) / 30 * tas); X = rng.uniform(tv.x0, tv.x1, n); Y = ust(X) + rng.uniform(-2, kiyi * 1.4, n); B = rng.uniform(8, 26, n); s = np.argsort(Y); X, Y, B = X[s], Y[s], B[s]; vv = rng.uniform(.25, .55, n)
        tv.dab('yassi', X - B * .1, Y + B * .28, B * 1.3, B * .34, 0, renk=ramp(np.full(n, .03), R), al=.6); tv.dab('tas', X, Y, B, B * rng.uniform(.5, .72, n), rng.normal(0, .15, n), c0=ramp(vv - .25, P['tas']), c1=ramp(vv + .35, P['tas']))
    # yaprak örtüsü
    if yaprak:
        q_ = []
        for a, b in zip(ys[:-1], ys[1:]):
            q = float(boy((a + b) / 2)) * .50; n = int(.62 * yaprak * (tv.x1 - tv.x0) * (b - a) / (q * q)) + 1; q_.append((rng.uniform(tv.x0, tv.x1, n), rng.uniform(a, b, n), np.full(n, q)))
        X, Y, B = [np.concatenate(q) for q in zip(*q_)]; o = np.maximum(.3, (Y - y_ufuk) / 500); g = (gur(X / o, Y * 2.6 / o, 120, seed + 31, 3) + rng.uniform(-.55, .55, len(X)) > .18) & (Y > ust(X) + kiyi * .8); X, Y, B = X[g], Y[g], B[g]; s = np.argsort(Y); vv = v(X, Y)
        yaprak_sac(tv, X[s], Y[s], (B * rng.uniform(.75, 1.3, len(X)))[s], P, rng, isik=((vv - .5) * .45)[s, None])
    if ot:
        q_ = []
        for a, b in zip(ys[:-1], ys[1:]):
            q = float(boy((a + b) / 2)) * 1.5; n = max(0, int(.16 * ot * (tv.x1 - tv.x0) * (b - a) / (q * q) + rng.random())); q_.append((rng.uniform(tv.x0, tv.x1, n), rng.uniform(a, b, n), np.full(n, q)))
        X, Y, B = [np.concatenate(q) for q in zip(*q_)]; g = (gur(X, Y * 2, 90, seed + 51, 2) > .05) & (Y > ust(X) + kiyi * .9); X, Y, B = X[g], Y[g], B[g]; s = np.argsort(Y); X, Y, B = X[s], Y[s], B[s]; vv = np.clip(v(X, Y) + .18, 0, 1); tv.dab('ot', X, Y, B * rng.uniform(.8, 1.3, len(X)), B * .8, rng.normal(0, .1, len(X)), c0=ramp(vv - .28, R), c1=ramp(vv + .22, R), piv=(.5, .97))

# ================================================================ ÇALI, KAYA, ÖN PLAN OTU
def cali(tv, x, y, g, h, P, seed=0, renk='yaprak', boy=None, cicek=0, tip='yaprak'):
    r = np.random.default_rng(seed); n = 7; K = [(x + (i / (n - 1) - .5) * g * .78 + r.normal(0, g * .03), y - h * (.30 + .34 * math.sin(math.pi * (i + .5) / n) * r.uniform(.7, 1.1)), g * r.uniform(.15, .21), h * r.uniform(.28, .38), r.uniform(-1, 1)) for i in range(n)]
    b = boy or h * .26; q = np.random.default_rng(seed + 500); tv.dab('leke', x - g * .08, y - h * .03, g * 1.02, h * .24, 0, renk=ramp(np.array([.06]), P['cayir']), al=.60)
    A = [(x + (i / 5 - .5) * g * .76 + q.normal(0, g * .02), y - h * q.uniform(.15, .21), g * q.uniform(.12, .16), h * q.uniform(.17, .22), -2) for i in range(6)]; tac(tv, A, [(p, c) for p, c in zip((0, .45, .70, .90, 1), [ramp(np.array([p]), P[renk])[0] for p in (0, .18, .34, .50, .62)])], b * .95, tip, 1.5, seed + 501)      # etek: tabana oturan koyu öbekler
    D = tac(tv, K, P[renk], b, tip, 1.0, seed, tek='cicek' if cicek else None, tek_n=cicek)
    n = int(max(8, g / max(2.2, h * .055))); X = x + g * np.clip(q.normal(0, .27, n), -.52, .52); B = np.clip(h * .26, 4, 20) * q.uniform(.6, 1.25, n); v = q.uniform(.22, .52, n); tv.dab('ot', X, y + q.uniform(-.02, .05, n) * h, B, B * .95, q.normal(0, .12, n), c0=ramp(v - .18, P['cayir']), c1=ramp(v + .17, P['cayir']), piv=(.5, .97)); return D

def kaya(tv, x, y, g, h, P, seed=0, yosun=.4, zemin='guz'):
    """Düzlemli kaya: üst yüz aydınlık, sol alt gölge."""
    r = np.random.default_rng(seed); th = np.linspace(math.pi, 2 * math.pi, 9); U = [(x + g * .5 * math.cos(a) * r.uniform(.94, 1.04), y - h * (.12 + .88 * max(0, -math.sin(a)) ** .55) * r.uniform(.93, 1.05)) for a in th]; A = [(x + g * .47, y + h * .06), (x + g * .16, y + h * .12), (x - g * .22, y + h * .11), (x - g * .48, y + h * .03)]; M = tv.poli(np.array(U + A))
    tv.dab('leke', x - g * .12, y + h * .06, g * 1.25, h * .42, 0, renk=ramp(np.array([.03]), P[zemin]), al=.6); tv.doldur(M, ramp(np.array([.3]), P['tas'])[0]); n = int(220 + g * h * .05); X = r.uniform(x - g * .55, x + g * .55, n); Y = r.uniform(y - h * 1.05, y + h * .14, n); b = (g * h) ** .5 * .13
    t = (y - Y) / h; ust = ss(t, .60, .80); yan = (X - x) / g; v = .30 + .44 * ust + .30 * yan * (1 - ust) + .14 * gur(X, Y * 1.5, b * 2.4, seed, 2) - .22 * ss(-t, -.18, .1); s = np.argsort(v + r.uniform(-.2, .2, n)); tv.dab('yassi', X[s], Y[s], (b * r.uniform(1.2, 2.6, n))[s], (b * r.uniform(.45, .8, n))[s], np.where(ust > .5, r.normal(0, .12, n), r.normal(1.2, .3, n))[s], renk=ramp(v[s], P['tas']), kil=.08, maske=M)
    for i in range(3): a = x + g * r.uniform(-.3, .3); tv.dab('yassi', a, y - h * r.uniform(.2, .5), h * r.uniform(.3, .6), max(1.2, h * .025), r.normal(1.3, .3), renk=ramp(np.array([.02]), P['tas']), maske=M, al=.8)
    if yosun: n = int(40 * yosun); X = x + g * r.normal(-.15, .22, n); tv.dab('ince', X, y - h * r.uniform(.72, .98, n), b * .7, None, r.uniform(0, 6, n), c0=ramp(np.full(n, .3), P['cayir']), c1=ramp(np.full(n, .7), P['cayir']), maske=M, al=.8)
    return M

def on_ot(tv, y, P, seed=0, boy=(150, 280), renk='guz', yog=1.0, v=(.15, .7), aralik=None, sac=0):
    """Ön plan uzun otları (tek tek geniş kıvrımlı yapraklar)."""
    r = np.random.default_rng(seed); x0, x1 = aralik or (tv.x0, tv.x1); n = int((x1 - x0) / 9 * yog); X = np.sort(r.uniform(x0, x1, n)); r.shuffle(X); g = gur(X, 0 * X, 130, seed + 2, 2) * .5 + .5; B = (boy[0] + (boy[1] - boy[0]) * g) * r.uniform(.7, 1.15, n); vv = r.uniform(*v, n); yy = y + r.uniform(-4, 22, n) + (r.uniform(-sac, sac, n) if sac else 0); s = np.argsort(yy) if sac else np.argsort(vv * .6 + r.uniform(0, .4, n))
    tv.dab('otseyrek', X[s], yy[s], B[s], B[s] * r.uniform(.55, .85, n), r.normal(0, .08, n), c0=ramp(vv[s] - .20, P[renk]), c1=ramp(vv[s] + .18, P[renk]), piv=(.5, .98))

def guz_kir(tv, ust, P, y_ufuk, k=.0085, seed=12, yaprak=1.0, golge=(), v_fn=None, kiyi=24, tas=1.0, isik=-.06, kars=.8, ot=1.0, kume=()):
    """Sonbahar kırı: altın-kahve kuru ot, ıslak toprak kıyı, dökülmüş yapraklar. kume: [(x,y,rx,ry,n)] yaprak birikintileri."""
    rng = np.random.default_rng(seed + 1); R = P['guz']; cayir(tv, ust, None, P, y_ufuk, k, seed, golge=golge, R=R, cicek=0, kars=kars, isik=isik, enaz=4.0, ot=ot, v_fn=v_fn); M = alan_maske(tv, ust, None, 1.4, seed); boy = lambda y: np.maximum(3.0, k * (y - y_ufuk) * 10)
    n = int((tv.x1 - tv.x0) / 1.7); X = rng.uniform(tv.x0, tv.x1, n); u = ust(X); g = np.abs(rng.normal(0, .5, n)); Y = u + 2 + g * kiyi; tv.dab('yassi', X, Y, rng.uniform(12, 34, n), rng.uniform(3.5, 7, n), rng.normal(0, .08, n), renk=ramp(np.clip(.03 + .28 * g + rng.normal(0, .03, n), 0, 1), R), kil=.08, maske=M, al=.95)
    if tas:
        n = int((tv.x1 - tv.x0) / 22 * tas); X = rng.uniform(tv.x0, tv.x1, n); g = gur(X, 0 * X, 70, seed + 4, 2) > -.1; X = X[g]; n = len(X); Y = ust(X) + rng.uniform(0, kiyi * 1.1, n); B = 6 + 20 * rng.beta(1.2, 3, n); s = np.argsort(Y); X, Y, B = X[s], Y[s], B[s]; vv = rng.uniform(.25, .5, n)
        tv.dab('leke', X - B * .12, Y + B * .24, B * 1.35, B * .5, 0, renk=ramp(np.full(n, .02), R), al=.6); tv.dab('tas', X, Y, B, B * rng.uniform(.5, .72, n), rng.normal(0, .15, n), c0=ramp(vv - .25, P['tas']), c1=ramp(vv + .35, P['tas']))
    n = int((tv.x1 - tv.x0) / 7); X = rng.uniform(tv.x0, tv.x1, n); g = gur(X, 0 * X, 50, seed + 6, 2) > 0; X = X[g]; n = len(X); Y = ust(X) + kiyi * rng.uniform(.5, 1.3, n); v = rng.uniform(.35, .7, n); b = boy(Y) * rng.uniform(1.0, 1.8, n); s = np.argsort(Y); tv.dab('ot', X[s], Y[s], b[s], b[s] * .8, 0, c0=ramp(v - .25, R), c1=ramp(v + .22, R), piv=(.5, .97))
    ys = np.linspace(tv.y0, tv.y1, 60); q_ = []
    for a, b in zip(ys[:-1], ys[1:]):
        q = float(boy((a + b) / 2)) * .52; n = int(1.5 * yaprak * (tv.x1 - tv.x0) * (b - a) / (q * q)) + 1; q_.append((rng.uniform(tv.x0, tv.x1, n), rng.uniform(a, b, n), np.full(n, q)))
    X, Y, B = [np.concatenate(q) for q in zip(*q_)]; o = np.maximum(.3, (Y - y_ufuk) / 500); g = (gur(X / o, Y * 2.6 / o, 150, seed + 31, 3) + rng.uniform(-.4, .4, len(X)) > .38) & (Y > ust(X) + kiyi * .8); X, Y, B = X[g], Y[g], B[g]
    for cx, cy, rx, ry, n in kume:
        f = rng.uniform(0, 6.28, n); r = np.abs(rng.normal(0, .5, n)); x, y = cx + rx * r * np.cos(f), cy + ry * r * np.sin(f); X, Y, B = np.append(X, x), np.append(Y, y), np.append(B, boy(y) * .52)
    s = np.argsort(Y); vv = np.interp(Y, [tv.y0, tv.y1], [.5, .42]); yaprak_sac(tv, X[s], Y[s], (B * rng.uniform(.75, 1.3, len(X)))[s], P, rng, isik=((vv - .5) * .45)[s, None])

# ================================================================ SONBAHAR AĞACI (yerel: kök (0,0))
def guz_agaci(tv, X, Y, s, P, seed=50, yaprak=1.0, yon=-1, parca='hepsi'):
    """Kalın gövdeli yaşlı ağaç; dalları yon tarafına uzanır; seyrek pas-turuncu yaprak kümeleri."""
    rng = np.random.default_rng(seed); r = P['kabuk']; f = lambda Q: [(X + yon * a * s, Y + b * s) for a, b in Q]
    ana = [([(10, 30), (4, -160), (16, -400), (-4, -660), (18, -900), (6, -1130), (40, -1420)], 58, 26), ([(4, -905), (48, -1000), (140, -1075), (250, -1112), (410, -1120)], 25, 5), ([(4, -1040), (70, -1130), (190, -1180), (330, -1190)], 20, 5), ([(2, -760), (18, -830), (40, -880), (66, -905)], 12, 4), ([(4, -640), (-50, -760), (-120, -840)], 18, 6)]
    uc = []
    if parca != 'yaprak':
        x_, y_ = tv.XY(); M = np.broadcast_to(1 - ss(y_ + 5 * np.sin(x_ / 19.) - (Y + 12 * s), -2, 2), (tv.H, tv.W)).astype(np.float32)
        for i, (Q, a, b) in enumerate(ana): dal(tv, f(Q), a * s, b * s, r, seed + i, kok=.7 if i == 0 else 0, bas=1 if i == 0 else .15, us=.8, maske=M if i == 0 else None)
        for k_, (a, b, c) in enumerate([(-1, 124, 22), (1, 130, 24), (-1, 66, 20), (1, 70, 18)]): dal(tv, f([(a * 24, -190), (a * (24 + (b - 24) * .20), -96), (a * (24 + (b - 24) * .55), -30), (a * b, 14)]), c * s, 7 * s, r, seed + 90 + k_, maske=M, erit=.6, karart=lambda x, y: .84 + 0 * x)
        n = 90; xx = X + rng.normal(0, 95 * s, n); yy = Y + 10 * s + np.abs(rng.normal(0, 9, n)); o = np.argsort(yy); v = rng.uniform(.2, .6, n); b = rng.uniform(26, 60, n); tv.dab('ot', xx[o], yy[o], b, b * .8, 0, c0=ramp(v - .2, P['guz']), c1=ramp(v + .2, P['guz']), piv=(.5, .97))     # kök dibi
    for i, (Q, a, b) in enumerate(ana[1:]):
        q = egri(Q, 40)
        for j in (14, 20, 26, 31, 36, 39):
            p = q[j]; ac = math.atan2(*(q[min(39, j + 1)] - q[j - 1])[::-1]); yo, u = dallan(p, ac + rng.choice([-1, 1]) * rng.uniform(.3, .9), 74 * rng.uniform(.7, 1.2), 5.5, 2, rng, .5, .72, .05)
            uc += [e[0] for e in u]
            if parca != 'yaprak':
                for k, (pp, w0, w1) in enumerate(yo): dal(tv, f(pp), max(1.0, w0 * s), max(.6, w1 * s), r, seed + 100 * i + 10 * j + k)
    if parca != 'dal' and yaprak > 0:
        U = np.array(uc); U = U[rng.random(len(U)) < yaprak]; K = [(X + yon * a * s, Y + b * s, rng.uniform(30, 58) * s, rng.uniform(20, 34) * s, rng.uniform(-1, 1)) for a, b in U]
        R = [(0, '#5A2417'), (.25, '#8E3419'), (.5, '#C6561F'), (.72, '#E88A2E'), (.88, '#F6BC52'), (1, '#FCE08C')] if P is IKLIM['gunes'] else [(0, '#3F211B'), (.3, '#6A3524'), (.55, '#8F5530'), (.8, '#AE7A42'), (1, '#C79F64')]
        if K: tac(tv, K, R, 27 * s, 'yaprak', .62, seed + 3, golge=.3, genel=.3)

def genclik_ciplak(tv, X, Y, s, P, seed=88, yaprak=26, uz=1.0):
    """Gençlik ağacının çıplak, solmuş hâli: aynı iskelet, uçlarda ince dallar, birkaç kuru yaprak."""
    rng = np.random.default_rng(seed); r = P['kabuk']; genclik_dallari(tv, X, Y, s, P, gece=.12, ince=True); uc = []
    yol = [(GOVDE, .55, (.62, .74, .86, 1)), *[(q, .5, (.45, .62, .78, .9, 1)) for q, _, _ in DIS + IC], *[(q, .4, (.5, .8, 1)) for q, _, _ in INCE]]
    for i, (Q, _, ts) in enumerate(yol):
        q = egri(Q, 60)
        for j, t in enumerate(ts):
            k = min(59, int(t * 59)); a = math.atan2(*(q[min(59, k + 1)] - q[max(0, k - 1)])[::-1]); a = a if t == 1 else a + (1 if j % 2 else -1) * rng.uniform(.45, .8); a = a * .8 + (-math.pi / 2) * .2
            yo, u = dallan(q[k], a, (74 if t == 1 else 58) * uz * rng.uniform(.8, 1.15), 4.4 if t < 1 else 5.2, 3, rng, .46, .74, .10); uc += [e[0] for e in u]
            for m, (pp, w0, w1) in enumerate(yo): dal(tv, [(X + a_ * s, Y + b_ * s) for a_, b_ in pp], max(.8, w0 * s), max(.45, w1 * s), r, seed + 100 * i + 10 * j + m)
    U = np.array(uc)[rng.permutation(len(uc))[:yaprak]]; c = np.array([hx(q) for q in P['guzyaprak']])[rng.integers(0, 5, len(U))]; tv.dab('yapraktek', X + U[:, 0] * s, Y + U[:, 1] * s + 4 * s, 15 * s, 8 * s, rng.uniform(.8, 2.3, len(U)), c0=c * .7, c1=c)

def birikinti_ciz(tv, L, P, seed=3):
    """Yağmur birikintileri: koyu bulutları yansıtan yassı, düzensiz, yumuşak kenarlı su. L: [(x,y,rx,ry)]"""
    rng = np.random.default_rng(seed); G = [(p, kar(kar(c, P['bulut'][1][1], .45), P['guz'][1][1], .30)) for p, c in P['gok']]
    for cx, cy, rx, ry in L:
        t = tv.pencere(cx - rx * 1.5, cy - ry * 2.1, cx + rx * 1.5, cy + ry * 2.1); x, y = t.XY(); q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + .75 * gur(x / 4.0 + cx, y * .8 + cy, 24, seed, 3); M = (1 - ss(q, .80, 1.0)).astype(np.float32); H = (1 - ss(q, .85, 1.55)).astype(np.float32)
        t.doldur(H, ramp(np.array([.05]), P['guz'])[0], .55); t.doldur(M, ramp(np.array([.3]), G)[0], .92); n = int(rx * ry / 7); X = cx + rx * rng.uniform(-1.2, 1.2, n); Y = cy + ry * rng.uniform(-1.2, 1.2, n); v = np.clip(.34 + .30 * (Y - cy) / ry + .26 * gur(X / 5, Y, 12, seed + 1, 2), 0, 1)
        t.dab('yassi', X, Y, rng.uniform(26, 100, n), rng.uniform(3, 7, n), 0, renk=ramp(v, G), kil=.05, maske=M, al=.9)
        n = int(rx / 14); X = cx + rx * rng.uniform(-.7, .8, n); Y = cy + ry * rng.uniform(-.1, .7, n); t.dab('kuru', X, Y, rng.uniform(24, 70, n), 2.6, 0, renk=ramp(np.full(n, .95), P['gok']), maske=M, al=.55)
        n = 34; f = rng.uniform(0, 6.28, n); X = cx + rx * rng.uniform(.88, 1.12, n) * np.cos(f); Y = cy + ry * rng.uniform(.9, 1.15, n) * np.sin(f); s = np.argsort(Y); v = rng.uniform(.18, .5, n); b = rng.uniform(.7, 1.4, n) * (13 + (cy - 1000) * .035); t.dab('ot', X[s], Y[s], b, b * .8, 0, c0=ramp(v - .2, P['guz']), c1=ramp(v + .2, P['guz']), piv=(.5, .97))

# ================================================================ MEYVE AĞACI (yerel: kök (0,0), boy ~470, taç eni ~420)
M_GOVDE = [(0, 8), (-5, -50), (4, -100), (0, -150), (8, -220), (4, -290)]
M_DAL = [([(3, -56), (0, -90), (-15, -126), (-44, -168), (-82, -206), (-120, -240)], 10.5, 3), ([(0, -58), (3, -90), (20, -130), (52, -172), (89, -212), (126, -248)], 10.2, 3), ([(2, -106), (-2, -142), (-13, -182), (-27, -226), (-41, -264), (-49, -292)], 8.6, 3), ([(1, -106), (4, -142), (18, -185), (34, -230), (49, -272), (57, -302)], 8.4, 3)]
M_KUME = [(-96, -268, 78, 60, -1), (98, -276, 80, 60, -1), (0, -330, 110, 80, -1), (-128, -222, 62, 44, 0), (134, -230, 62, 44, 0), (-62, -372, 78, 58, 0), (66, -376, 80, 58, .1), (2, -420, 74, 50, .1), (-52, -252, 76, 50, 1), (56, -262, 78, 50, 1.1), (0, -318, 80, 54, 1.2), (-104, -316, 58, 42, .8), (112, -322, 58, 42, .8)]
MEYVE_R = [(0, '#7E1F16'), (.35, '#B9331C'), (.62, '#E0562A'), (.85, '#F58A3E'), (1, '#FFD08A')]
def meyve_yerleri(n=30, seed=4):
    """Taçta meyve konumları (yerel): tekli, ikili ve üçlü salkımlar; aralarda boşluk."""
    r = np.random.default_rng(seed); Q = []; M = []; K = [k for k in M_KUME if k[4] >= 0 and abs(k[0]) < 120]; ara = 58.0; den = 0
    ic = lambda x, y: any(((x - k[0]) / k[2]) ** 2 + ((y - k[1]) / k[3]) ** 2 < .62 for k in K)
    while len(Q) < n:
        den += 1; ara = 58.0 if den < 400 else max(30.0, 58.0 - (den - 400) * .05); k = K[r.integers(len(K))]; f = r.uniform(0, 6.28); q = math.sqrt(r.random()) * .76; x, y = k[0] + k[2] * q * math.cos(f), k[1] + k[3] * q * math.sin(f)
        if not all((x - a) ** 2 + (y - b) ** 2 > ara ** 2 for a, b in M): continue
        M.append((x, y)); m = int(r.choice([1, 2, 3], p=[.42, .38, .20])); f = r.uniform(0, 6.28)
        for j in range(m):
            d = 0 if j == 0 else r.uniform(17, 23); a_ = f + (j - 1) * r.uniform(1.0, 2.2); u, v = x + d * math.cos(a_), y + abs(d * math.sin(a_)) * (.9 if j else 1)
            if len(Q) < n and (j == 0 or ic(u, v)) and all((u - a) ** 2 + (v - b) ** 2 > 15.5 ** 2 for a, b in Q): Q.append((u, v))
    return np.array(Q)
def meyve_ozellik(i, a, b):
    """i. meyvenin (yerel a,b) görünüşü: (boy çarpanı, parlaklık çarpanı, yaprak altında mı). Sağ üst ışıkta, sol alt gölgede."""
    r = np.random.default_rng(9100 + int(i)); isik = float(np.clip(.52 + a / 330 - (b + 318) / 300 + r.uniform(-.10, .10), 0, 1)); return float(r.uniform(.70, 1.14)), .64 + .38 * isik, bool(r.random() < .36)
def meyve_yaprak(tv, x, y, b, P, seed=0):
    """Meyvenin önünü kısmen örten birkaç yaprak (yaprak arasından görünsün)."""
    r = np.random.default_rng(seed); n = int(r.integers(3, 6)); f0 = r.choice([2.5, 3.6, 5.6, .6]); f = f0 + r.uniform(-.8, .8, n); v = r.uniform(.30, .78, n); tv.dab('yaprak', x + b * .46 * np.cos(f), y + b * .46 * np.sin(f), b * r.uniform(.62, .95, n), None, r.uniform(0, 6.28, n), c0=ramp(v - .24, P['yaprak']), c1=ramp(v + .16, P['yaprak']))
def meyve_ciz(tv, x, y, b, P, v=.6, yaprak=True):
    """Tek meyve: temiz, hafif basık yuvarlak; hacimli ve sağ üstten ışıklı; sapında yaprak. b: çap."""
    rng = np.random.default_rng(int(abs(x * 13 + y * 7)) % 99991); r = b * .5; th = np.linspace(0, 6.2832, 48); q = 1 - .10 * np.exp(-((th - 4.712) / .30) ** 2) - .04 * np.exp(-((th - 1.571) / .35) ** 2); M = tv.poli(np.stack([x + r * 1.03 * q * np.cos(th), y + r * .97 * q * np.sin(th)], 1)); n = int(np.clip((b * tv.o) ** 1.35 * .9, 24, 260))
    f = rng.uniform(0, 6.28, n); q = np.sqrt(rng.random(n)); nx, ny = q * np.cos(f), q * np.sin(f); li = nx * ISIK[0] + ny * ISIK[1] + np.sqrt(1 - q * q) * ISIK[2]; vv = np.clip(v * .30 + .58 * li + .10 * np.exp(-((q - .95) / .10) ** 2) * (li < .1) + rng.normal(0, .02, n), .05, .90); s = np.argsort(vv); tv.doldur(M, ramp(np.array([.16 + v * .12]), MEYVE_R)[0])
    tv.dab('yassi', (x + nx * r)[s], (y + ny * r)[s], b * .30, b * .13, np.arctan2(nx, -ny)[s], renk=ramp(vv[s], MEYVE_R), kil=.05, maske=M)
    tv.dab('yassi', x + b * .15, y - b * .21, b * .20, b * .10, -.75, renk='#FFE9C2', al=.85, maske=M); tv.dab('leke', x, y - b * .44, b * .20, b * .09, 0, renk=ramp(np.array([.08]), MEYVE_R), al=.7, maske=M); tv.dab('yassi', x + b * .01, y - b * .55, b * .28, max(1.2 / tv.o, b * .06), -1.4, renk=ramp(np.array([.25]), P['kabuk']))
    if yaprak: tv.dab('yapraktek', x + b * .20, y - b * .60, b * .60, b * .32, -.42, c0=ramp(np.array([.35]), P['yaprak']), c1=ramp(np.array([.85]), P['yaprak']))
def meyve_agaci(tv, X, Y, s, P, seed=60, boy=22, meyve=30, parca='hepsi', yog=1.0, mb=21, haric=None, mseed=None):
    f = lambda Q: [(X + a * s, Y + b * s) for a, b in Q]; r = P['kabuk']; kg = lambda x, y: 1 - .5 * ss(-(y - Y) / s, 90, 190); K = _yer(M_KUME, X, Y, s)
    if parca in ('hepsi', 'arka'): tac(tv, [k for k in K if k[4] < 0], [(p, ramp(np.array([p * .72]), P['yaprak'])[0]) for p, _ in P['yaprak']], boy * s, 'yaprak', yog, seed)
    if parca in ('hepsi', 'govde'):
        x_, y_ = tv.XY(); M = np.broadcast_to(1 - ss(y_ + 2 * np.sin(x_ / 6.) - (Y + 5 * s), -1.5, 1.5), (tv.H, tv.W)).astype(np.float32)
        dal(tv, f(M_GOVDE), 17 * s, 4 * s, r, seed + 9, kok=.7, us=.7, maske=M, karart=kg)
        for i, (Q, a, b) in enumerate(M_DAL): dal(tv, f(Q), a * s, b * s * .7, r, seed + i, us=.7, bas=.82, karart=kg, erit=.135)
        for k, (a, b, c) in enumerate([(-1, 31, 6.5), (1, 33, 6.5)]): dal(tv, f([(a * 5, -52), (a * (5 + (b - 5) * .22), -26), (a * (5 + (b - 5) * .55), -8), (a * b, 7)]), c * s, 2.4 * s, r, seed + 20 + k, maske=M, erit=.6, karart=lambda x, y: .86 + 0 * x)
    if parca in ('hepsi', 'on'): tac(tv, [k for k in K if k[4] >= 0], P['yaprak'], boy * s, 'yaprak', yog, seed + 1)
    if parca in ('hepsi', 'on') and meyve:
        for i, (a, b) in enumerate(meyve_yerleri(meyve, 4 + seed % 13 if mseed is None else mseed)):
            if haric is not None and haric(X + a * s, Y + b * s): continue
            bm, tm, yp = meyve_ozellik(i, a, b); meyve_ciz(tv, X + a * s, Y + b * s, mb * s * bm, dict(P), float(np.clip(1.25 * tm - .50, .10, .85)), mb * s * bm * tv.o > 14)
            if yp: meyve_yaprak(tv, X + a * s, Y + b * s, mb * s * bm, P, seed * 100 + i)

# ================================================================ KULÜBE ve ÇİT (yerel: ön duvarın sol alt köşesi (0,0))
def kulube(tv, X, Y, s, P, seed=70, golge=True):
    """Ahşap bahçe kulübesi: taş temel, tahta duvarlar, kiremit çatı; sağ yan yüz ışıkta."""
    rng = np.random.default_rng(seed); q = lambda *A: np.array([(X + a * s, Y + b * s) for a, b in A]); AH = [(0, '#3E2618'), (.3, '#6E452A'), (.6, '#A06B3F'), (.85, '#CF9A5F'), (1, '#EBC48C')] if P is IKLIM['gunes'] else [(0, '#2C1F19'), (.3, '#4C372B'), (.6, '#705341'), (.85, '#927258'), (1, '#AC8F72')]; KR = [(0, '#5B2219'), (.35, '#8E3A26'), (.65, '#BF5B38'), (.88, '#DF8656'), (1, '#F2B07F')] if P is IKLIM['gunes'] else [(0, '#3A1F1C'), (.35, '#5A332B'), (.65, '#7C4C3E'), (.88, '#9A6A56'), (1, '#B48A74')]
    def duvar(C, v, dik=True, seed_=0):
        M = tv.poli(C); tv.doldur(M, ramp(np.array([v * .6]), AH)[0]); x0, x1 = C[:, 0].min(), C[:, 0].max(); y0, y1 = C[:, 1].min(), C[:, 1].max(); w = 9 * s; k = int((x1 - x0) / w) + 1
        for i in range(k):
            xx = x0 + (i + .5) * w; vv = v + rng.uniform(-.10, .10); n = 12; tv.dab('yassi', xx + rng.normal(0, w * .12, n), rng.uniform(y0, y1, n), 46 * s, w * .80, math.pi / 2 + rng.normal(0, .01, n), renk=ramp(np.clip(vv + rng.normal(0, .04, n), 0, 1), AH), kil=.14, maske=M); tv.dab('yassi', xx + w / 2, (y0 + y1) / 2, (y1 - y0) * 1.1, 1.3 * s, math.pi / 2, renk=ramp(np.array([.05]), AH), al=.7, maske=M)
        n = 26; tv.dab('yassi', rng.uniform(x0, x1, n), y0 + (y1 - y0) * rng.uniform(0, .20, n), 40 * s, 9 * s, 0, renk=ramp(np.array([.04]), AH), al=.30, maske=M)
    if golge: tv.dab('leke', X + 40 * s, Y + 10 * s, 330 * s, 34 * s, 0, renk=ramp(np.array([.05]), P['cayir']), al=.55)
    duvar(q((0, 4), (0, -97), (66, -160), (146, -98), (140, 4)), .50); duvar(q((140, 4), (140, -106), (214, -100), (214, -2)), .80)
    for i in range(24): xx = X + (i * 9.2 + rng.uniform(-2, 2)) * s; b = rng.uniform(10, 15) * s; v = (.35 if xx < X + 140 * s else .6) + rng.uniform(-.1, .1); tv.dab('tas', xx, Y + (4 - (3 if xx > X + 140 * s else 0)) * s, b, b * .8, 0, c0=ramp(np.array([v - .25]), P['tas']), c1=ramp(np.array([v + .3]), P['tas']))
    C = q((62, -158), (146, -98), (226, -92), (150, -158)); C2 = q((62, -164), (70, -150), (-14, -84), (-22, -92)); M = tv.poli(C); tv.doldur(M, ramp(np.array([.3]), KR)[0])
    for r_ in range(7):
        t = (r_ + .5) / 7; a = C[0] * (1 - t) + C[1] * t; b = C[3] * (1 - t) + C[2] * t; n = 15; u = (np.arange(n) + .5 + .5 * (r_ % 2)) / n; xx = a[0] + (b[0] - a[0]) * u; yy = a[1] + (b[1] - a[1]) * u; v = np.clip(.60 + .12 * u + rng.uniform(-.12, .12, n), 0, 1); tv.dab('yassi', xx, yy + 2 * s, 12 * s, 13 * s, .62, c0=ramp(v - .28, KR), c1=ramp(v + .16, KR), maske=M)
    tv.doldur(tv.poli(C2), ramp(np.array([.55]), AH)[0]); tv.doldur(tv.poli(q((62, -164), (70, -150), (146, -98), (150, -106))), ramp(np.array([.30]), AH)[0]); tv.dab('kuru', X + 104 * s, Y - 160 * s, 90 * s, 5 * s, .02, renk=ramp(np.array([.95]), KR))
    tv.doldur(tv.poli(q((48, 3), (48, -88), (98, -88), (98, 3))), ramp(np.array([.78]), AH)[0]); M = tv.poli(q((52, 3), (52, -83), (94, -83), (94, 3))); tv.doldur(M, ramp(np.array([.10]), AH)[0]); n = 40; tv.dab('yassi', X + rng.uniform(56, 90, n) * s, Y - rng.uniform(0, 82, n) * s, 44 * s, 8 * s, math.pi / 2, renk=ramp(rng.uniform(.12, .30, n), AH), kil=.12, maske=M); [tv.dab('yassi', X + 73 * s, Y - h_ * s, 42 * s, 5 * s, 0, renk=ramp(np.array([.42]), AH), maske=M) for h_ in (18, 66)]; tv.dab('tas', X + 72 * s, Y + 7 * s, 58 * s, 13 * s, 0, c0=ramp(np.array([.30]), P['tas']), c1=ramp(np.array([.86]), P['tas'])); tv.dab('leke', X + 87 * s, Y - 40 * s, 4.4 * s, None, 0, renk='#D8B26A')
    for a, b, c, e, v in ((10, -68, 38, -40, .16), (160, -70, 194, -42, .22)):      # iki kanatlı pencere: yalnız tek dikey kayıt (yatay kayıt yok), altında denizlik
        KT = lambda x0, y0, x1, y1, t_: tv.doldur(tv.poli(q((x0, y0), (x1, y0), (x1, y1), (x0, y1))), ramp(np.array([t_]), AH)[0]); m_ = (a + c) / 2
        KT(a - 4, b - 4, c + 4, e + 4, .82); W_ = tv.poli(q((a, b), (c, b), (c, e), (a, e))); tv.doldur(W_, hx('#33424E'))
        for x0_, x1_ in ((a, m_), (m_, c)): Wk = tv.poli(q((x0_, b), (x1_, b), (x1_, e), (x0_, e))); tv.dab('yassi', X + (x0_ * .45 + x1_ * .55) * s, Y + (b * .62 + e * .38) * s, 17 * s, 5.5 * s, -.95, renk='#8FB3C6', al=.42, maske=Wk); tv.dab('yassi', X + (x0_ + x1_) / 2 * s, Y + (e - 2) * s, 15 * s, 4 * s, 0, renk='#1E2A34', al=.5, maske=Wk)
        KT(a, b, c, b + 1.6, .30); KT(m_ - 1.5, b, m_ + 1.5, e, .80); KT(m_ + .8, b, m_ + 1.5, e, .55); KT(a - 6.5, e + 3.6, c + 6.5, e + 7.4, .92); KT(a - 6.5, e + 7.4, c + 6.5, e + 9.0, .22)

def cit(tv, X0, X1, Y, s, P, seed=80):
    """Ahşap bahçe çiti: kazıklar + iki yatay lata."""
    rng = np.random.default_rng(seed); AH = [(0, '#4A3222'), (.35, '#7D5A3C'), (.7, '#B98F62'), (1, '#E6C795')] if P is IKLIM['gunes'] else [(0, '#30251E'), (.35, '#54443A'), (.7, '#7F6B5A'), (1, '#A39079')]; L = X1 - X0
    for dy, v in ((-34, .45), (-16, .40)): n = int(L / (26 * s)) + 2; xx = np.linspace(X0, X1, n); tv.dab('yassi', xx, Y + dy * s + rng.normal(0, .6 * s, n), 40 * s, 6.5 * s, rng.normal(0, .01, n), renk=ramp(np.clip(v + rng.normal(0, .05, n), 0, 1), AH), kil=.14)
    n = int(L / (15 * s)); xx = np.linspace(X0, X1, n) + rng.normal(0, 1 * s, n)
    for x in xx:
        h = rng.uniform(46, 54) * s; w = 8.2 * s; C = np.array([(x - w / 2, Y + 3 * s), (x - w / 2, Y - h + 6 * s), (x, Y - h), (x + w / 2, Y - h + 6 * s), (x + w / 2, Y + 3 * s)]); M = tv.poli(C); tv.doldur(M, ramp(np.array([.25]), AH)[0]); m = 7; tv.dab('yassi', x + rng.uniform(-.3, .45, m) * w, Y - rng.uniform(0, 1, m) * h, 30 * s, w * .5, math.pi / 2, renk=ramp(np.clip(.52 + rng.normal(0, .10, m), 0, 1), AH), kil=.15, maske=M); tv.dab('kuru', x + w * .30, Y - h * .5, h * .9, w * .3, math.pi / 2, renk=ramp(np.array([.95]), AH), maske=M, al=.7)

# ================================================================ KIZILGERDAN (yerel 0,0 = ayak; sola bakar)
def kus_ciz(tv, poz, P=None):
    r = np.random.default_rng(5); S = [(0, '#3B2A20'), (.4, '#6B4E38'), (.75, '#9A7552'), (1, '#C9A47A')]; G = [(0, '#A8431C'), (.5, '#DD6B2C'), (1, '#F6A25C')]; K = [(0, '#B9A58C'), (.6, '#E9DCC4'), (1, '#FBF5E6')]
    def el(cx, cy, a, b, th, R, v=.5, n=70):
        t = np.linspace(0, 6.2832, 40); c, s = math.cos(th), math.sin(th); M = tv.poli(np.stack([cx + a * np.cos(t) * c - b * np.sin(t) * s, cy + a * np.cos(t) * s + b * np.sin(t) * c], 1)); tv.doldur(M, ramp(np.array([v * .6]), R)[0]); f = r.uniform(0, 6.28, n); q = np.sqrt(r.random(n)); X, Y = q * np.cos(f), q * np.sin(f); li = X * ISIK[0] * .6 + Y * ISIK[1] + np.sqrt(1 - q * q) * ISIK[2]; vv = np.clip(v * .4 + .5 * li, 0, 1); o = np.argsort(vv)
        tv.dab('yassi', (cx + a * X * c - b * Y * s)[o], (cy + a * X * s + b * Y * c)[o], a * .5, b * .22, th + r.normal(0, .25, n), renk=ramp(vv[o], R), kil=.12, maske=M)
    if poz == 'yukari': el(3, -31, 15, 6.0, -1.15, S, .42)
    if poz == 'yarim': el(8, -29, 14, 5.2, -.95, S, .40)
    if poz == 'yatay': el(11, -23, 14, 3.2, -.22, S, .38)
    el(20, -13, 13, 3.0, .30, S, .35)                                   # kuyruk
    el(0, -15, 16, 10.0, .26, K, .62); el(5, -18, 14, 7.6, .32, S, .55)      # karın, sırt
    el(-12, -22, 8.4, 7.8, 0, S, .55); el(-13.5, -17.5, 7.6, 7.4, .5, G, .62)       # baş, göğüs-yüz turuncu
    if poz == 'kon': el(7, -16, 11, 5.0, .34, S, .40)
    elif poz == 'asagi': el(6, -4, 5.5, 13, .30, S, .38)
    elif poz == 'yarim': el(13, -29, 16, 6.0, -.72, S, .60)
    elif poz == 'yatay': el(15, -20.5, 16, 4.0, -.06, S, .52)
    elif poz == 'egik': el(12, -10.5, 14, 5.2, .72, S, .44)
    elif poz == 'yukari': el(7, -33, 16, 6.6, -1.35, S, .62)
    tv.dab('yapraktek', -22.5, -21.5, 8.5, 4.2, math.pi + .12, renk='#3A322C'); tv.dab('leke', -15, -23.6, 3.0, None, 0, renk='#17110D'); tv.dab('leke', -15.5, -24.3, .95, None, 0, renk='#FFFFFF')
    if poz == 'kon':
        for x in (-3, 2): tv.dab('yassi', x, -3, 8, 1.2, 1.45, renk='#5A4032')
