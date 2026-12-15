# Sahne F (34,70–40,20; kapanış geçişi için 41,0'a kadar çizilir): "bin can ile arzu edilir bir seyahattir, belki bir saadettir."
# Geniş sabah manzarası: yumuşak tepeler arasından uzaktaki bahçeye kıvrılan yol; yolcu küçük, istekli adımlarla yürür.
# 35,8 / 36,2 / 36,6 yol kenarında çiçekler kademeli açar · 37,0 kamera yol boyunca ileri süzülür ·
# 38,0 tepelerin ardından sıcak sabah ışığı kabarır ve vadiye yatay yayılır (güneş kursu görünmez, ışın yok, yukarıdan bir şey yok).
# Uzak bahçe küçük, puslu, genel; yolcu hep yolda ve ondan uzak kalır.
import math, numpy as np, skia
import motor
from motor import *
from kagit import *
from figur import YolcuArka, LANTERN_FRAME

T0, T1 = 34.70, 40.20
TEND = 41.0
WIND_A = 0.25                          # kapanışla çapraz geçiş bitene kadar

def glide(t): return ease_io((t - 37.0) / (41.8 - 37.0), 0.26)     # 41,0'da hâlâ süzülüyor (kapanış geçişinde durmaz)     # 37,0'dan sonra yol boyunca ileri
def dawn(t): return seg(t, 38.0, 39.7)                             # sıcak ışığın kabarması
def spread(t): return seg(t, 38.0, 40.4)                           # vadiye yatay yayılma

def stops_grad(stops):
    ys = np.array([s[0] for s in stops], np.float32)
    cols = np.array([s[1] for s in stops], np.float32)
    y = motor._BYY[:, 0]
    out = np.stack([np.interp(y, ys, cols[:, c]) for c in range(3)], axis=1)
    return np.repeat(out[:, None, :], motor.BW, axis=1)

# ------------------------------------------------------------------ yol
_PY = np.array([780, 820, 870, 930, 1000, 1080, 1250, 1500, 1800, 2100], np.float64)
_PX = np.array([392, 418, 470, 512, 488, 452, 470, 560, 690, 800], np.float64)
def path_x(y):
    xc = float(np.interp(y, _PY, _PX))
    u = max(0.0, (y - 780) / (2100 - 780))
    hw = 3 + 330 * u ** 1.3
    return xc, hw

def path_poly(y0, y1, n=40):
    ys = np.linspace(y0, y1, n)
    left = [(path_x(y)[0] - path_x(y)[1], y) for y in ys]
    right = [(path_x(y)[0] + path_x(y)[1], y) for y in ys[::-1]]
    return P(left + right, smooth=False)

def genis_fener_arka(man, s, res, depth, z):
    """figur.YolcuArka feneriyle aynı çizim; tuval geniş (sızma ışığı kutu gibi kesilmesin)."""
    cx = 70 * s; top = man.fener_top
    f = Layer(man.name + '_fener', (36 * s - 30, -226 * s - 30, 104 * s + 30, -110 * s + 30), res=res * 1.3, depth=depth, z=z + 6,
              edge=0.4, leak=0.9, leak_r=10, leak_col='#FFC47A', tex_amp=0.04, fib_amp=0.02)
    f.paper(stroke_path(P([(cx - 7 * s, (top + 6) * s), (cx, (top - 10) * s), (cx + 7 * s, (top + 6) * s)], closed=False), 2.4 * s), LANTERN_FRAME)
    f.paper(P([(cx - 22 * s, (top + 18) * s), (cx - 16 * s, (top + 8) * s), (cx, top * s), (cx + 16 * s, (top + 8) * s), (cx + 22 * s, (top + 18) * s)]), LANTERN_FRAME)
    f.paper(rect(cx - 25 * s, (top + 16) * s, cx + 25 * s, (top + 23) * s, 2 * s), LANTERN_FRAME)
    f.paper(rect(cx - 21 * s, (top + 23) * s, cx + 21 * s, (top + 80) * s, 3 * s), LANTERN_FRAME)
    for i, (a, b) in enumerate(((-18, -8), (-5, 5), (8, 18))):
        f.hole(rect(cx + a * s, (top + 28) * s, cx + b * s, (top + 74) * s, 1.2 * s), strength=1.55 if i == 1 else 1.3, color='#FFD58A')
    f.paper(P([(cx - 25 * s, (top + 80) * s), (cx + 25 * s, (top + 80) * s), (cx + 18 * s, (top + 90) * s), (cx - 18 * s, (top + 90) * s)], smooth=False), LANTERN_FRAME)
    f.pivot = (cx, top * s)
    f.parent = man.root
    man.parts[man.parts.index(man.fener)] = f
    man.fener = f

class Capa:
    """Ekrana bağlı çapa (görünmez ebeveyn): pivot dünyada (x0,yb); ekranda fn(t, cam) -> (Xs, Ys, net ölçek)."""
    def __init__(self, x0, yb, depth, fn, camfn):
        self.pivot = (x0, yb); self.parent = None
        def anim(t):
            c = camfn(t); S = c['Z'] * (1 + c['k'] * depth)
            ecx = motor.W / 2 + (c['cx'] - motor.W / 2) * depth; ecy = motor.H / 2 + (c['cy'] - motor.H / 2) * depth
            Xs, Ys, sig = fn(t, c)
            return {'tx': (Xs - motor.W / 2) / S + ecx - x0, 'ty': (Ys - motor.H / 2) / S + ecy - yb, 's': sig / S, 'pivot': (x0, yb)}
        self.anim = anim

def kus(name, x0, y0, v, sz, depth, z, per, ph):
    """Uzakta süzülen küçük kuş (yatay; kanat çırpma döngüsü)."""
    b = Layer(name, (-sz * 1.3, -sz * 0.8, sz * 1.3, sz * 0.6), res=2.0, depth=depth, z=z, edge=0.3, leak=0.0, tex_amp=0.03, fib_amp=0.0)
    b.paper(P([(-sz * 1.2, -sz * 0.35), (-sz * 0.5, -sz * 0.45), (0, sz * 0.12), (sz * 0.5, -sz * 0.45), (sz * 1.2, -sz * 0.35),
               (sz * 0.5, -sz * 0.18), (0, sz * 0.35), (-sz * 0.5, -sz * 0.18)], tension=0.7), '#4E5664')
    b.finalize(levels=2)
    b.anim = lambda t: {'tx': x0 + v * (t - T0), 'ty': y0 + 4 * math.sin(t * 1.3 + ph), 'sy': 0.55 + 0.45 * abs(math.cos(math.pi * t / per + ph)),
                        'sx': 1.0, 'pivot': (0.0, 0.0)}
    return b

# ------------------------------------------------------------------ sahne
def build():
    L = []
    # ---- gök (S-134 örneğindeki gibi: açık mavi, tümsekli bantlar, beyaz kâğıt bulutlar)
    sky = Layer('f_gok', (-300, -250, 1400, 1000), res=0.6, depth=0.1, edge=0.3, leak=0.0, tex_amp=0.035, fib_amp=0.04, z=0)
    sky.paper(rect(-300, -250, 1400, 1000), '#F6F4EE')
    bulut_bandi(sky, -300, 1400, 330, 26, '#E2E8F0', scallop=96, top=-250, seed=31)
    bulut_bandi(sky, -300, 1400, 170, 22, '#D9E1EC', scallop=78, top=-250, seed=32)
    sky.finalize(levels=3)
    L.append(sky)
    for i, (cx, cy, w, h, v, d) in enumerate(((150, 430, 300, 66, 42, 0.13), (830, 360, 250, 58, 34, 0.13), (600, 565, 200, 46, 50, 0.15),
                                              (-150, 235, 260, 56, 39, 0.12), (430, 250, 200, 46, 35, 0.12), (1000, 600, 170, 40, 56, 0.16))):
        c = Layer(f'f_bulut{i}', (cx - w, cy - h * 1.4, cx + w, cy + h), res=0.8, depth=d, edge=0.5, leak=0.45, leak_r=12, leak_col='#FFF6E8', z=0.5 + i * 0.1)
        bulut(c, cx, cy, w, h, '#FFFDF8', seed=40 + i)
        c.finalize(levels=3)
        c.anim = (lambda v: (lambda t: {'tx': v * (t - T0)}))(v)
        L.append(c)
    # ---- uzak tepeler (arkasında doğan ışık: kenarları sıcak parlar)
    h0 = Layer('f_tepe0', (-300, 600, 1400, 1100), res=0.75, depth=0.18, edge=0.55, leak=0.32, leak_r=14, leak_col='#FFE6BE', z=1)
    h0.paper(ridge(-300, 1400, 728, (18, 9, 4), (0.004, 0.011, 0.03), (2.1, 0.6, 1.4), 1100), '#A9BAD2')
    h0.paper(ridge(-300, 1400, 752, (12, 5), (0.006, 0.02), (0.4, 2.2), 1100), '#DCE2EC', mode='mul')
    h0.finalize(levels=3)
    L.append(h0)
    # ---- orta uzak tepe ve uzaktaki bahçe (küçük, puslu, genel)
    h1 = Layer('f_tepe1', (-300, 680, 1400, 1100), res=0.8, depth=0.28, edge=0.5, leak=0.35, leak_r=11, leak_col='#FFEBCB', z=2)
    h1.paper(ridge(-300, 1400, 786, (10, 6, 3), (0.005, 0.014, 0.04), (1.0, 2.4, 0.3), 1100,
                   extra=lambda xs: -18 * np.exp(-((xs - 395) / 160) ** 2)), '#A6C0AE')
    gx, gy = 395, 772
    for (x, h, w, sd) in ((gx - 58, 46, 38, 1), (gx - 18, 56, 44, 2), (gx + 26, 50, 40, 3), (gx + 62, 40, 32, 4)):
        agac(h1, x, gy + 6, h, w, '#A9C2A9', '#E8EEE6', seed=50 + sd, slits=0.0, leafcuts=False, trunk='#9AAE9C', lobes=5)
    for x, hh in ((gx - 36, 66), (gx + 46, 60)):
        servi(h1, x, gy + 6, hh, 13, '#9DB8A1', None, seed=int(x), slits=0.0)
    h1.paper(rect(gx - 86, gy, gx + 86, gy + 7, 2), '#C9D3C6')               # alçak bahçe duvarı
    h1.finalize(levels=3)
    L.append(h1)
    # ---- tepeler ve zemin şeritleri (yol hepsinde sürer)
    strips = [('f_tepe2', 0.42, 838, '#A3C39A', '#E9E0C2', 0.9, (8, 4), 3),
              ('f_tepe3', 0.6, 900, '#8FB585', '#DDD2AE', 1.0, (10, 5), 4),
              ('f_z1', 0.8, 948, '#7EA676', '#CBBF98', 1.15, (6, 3), 5),
              ('f_z2', 1.0, 1062, '#5C7C55', '#6C7656', 1.2, (5, 2), 8)]
    grounds = {}
    for i, (nm, d, top, col, pcol, res, amps, z) in enumerate(strips):
        g = Layer(nm, (-400, top - 50, 1500, 2150), res=res, depth=d, edge=0.55, leak=0.22, leak_r=10, leak_col='#FFEBCB', z=z)
        rg = ridge(-400, 1500, top, amps, (0.006, 0.019), (i * 1.7, i * 0.9 + 0.5), 2150)
        g.paper(rg, col)
        g.paper(op(path_poly(top - 30, 2150), rg, 'inter'), pcol)
        rng = np.random.default_rng(60 + i)
        nt = (6, 10, 16, 22)[i]
        for k in range(nt):
            x = rng.uniform(-350, 1450)
            xc, hw = path_x(top)
            if abs(x - xc) < hw + 20: continue
            ot(g, x, top + 3 + amps[0] * 0.5 * math.sin(x * 0.006 + i * 1.7), (8, 12, 18, 30)[i] * rng.uniform(0.7, 1.2), 5, col, seed=700 + i * 40 + k)
        if nm == 'f_z2':      # yakın çayır: mana bandının altında seyrek ot öbekleri ve küçük çiçekler (düşük kontrast)
            for k in range(46):
                x = rng.uniform(-380, 1480); y = rng.uniform(1390, 2120)
                xc, hw = path_x(y)
                if abs(x - xc) < hw + 30: continue
                ot(g, x, y, rng.uniform(26, 60), 5, '#C9D6C2', seed=1200 + k, mode='mul')
                if k % 4 == 0:
                    cicek(g, x + rng.uniform(-20, 20), y - rng.uniform(20, 40), rng.uniform(9, 13), petal='#E9ECE2', center='#C8A8A2', core='#C9AE5E', rot=k * 0.4)
        grounds[nm] = (g, rg)
        L.append(g)
    # f_tepe3 üstünde birkaç yuvarlak ağaç ve servi (orta mesafe derinliği)
    trees = [('a', -40, 190, 160, 1), ('a', 130, 150, 120, 2), ('a', 860, 200, 170, 3), ('a', 1060, 170, 140, 4),
             ('s', 40, 250, 50, 0), ('s', 960, 270, 50, 0), ('s', 735, 210, 50, 0)]
    for i, (kind, x, h, w, sd) in enumerate(trees):
        tr = Layer(f'f_agac{i}', (x - w * 0.9 - 45, 905 - h * 1.15 - 45, x + w * 0.9 + 45, 925), res=0.95, depth=0.5, edge=0.55,
                   leak=0.3, leak_r=11, leak_col='#FFEBCB', z=3.5 + 0.01 * i)
        if kind == 'a':
            agac(tr, x, 905, h, w, '#93B88A', '#E2EADC', seed=80 + sd, slits=0.95, slit_col='#FBF8EC', leafcuts=False, trunk='#8A9A78', lobes=6)
        else:
            servi(tr, x, 905, h, w, '#82A67C', '#E6ECE0', seed=int(x) + 3, slits=0.95, slit_col='#FBF8EC')
        tr.finalize(levels=3)
        per = 3.1 + 0.37 * i; ph = 1.3 * i; amp = 1.0 if kind == 'a' else 1.2
        tr.anim = (lambda per, ph, amp, pv: (lambda t: {'rot': amp * math.sin(2 * math.pi * t / per + ph) + 0.3 * amp * math.sin(2 * math.pi * t / (per * 0.47) + 2 * ph),
                                                        'pivot': pv}))(per, ph, amp, (x, 905))
        L.append(tr)

    # ---- yol kenarında açan çiçekler (35,8 / 36,2 / 36,6), f_z1 derinliğinde
    flowers = []
    groups = [(35.8, 1046, 15.0), (36.2, 1003, 12.5), (36.6, 966, 10.5)]
    petals = ('#FFFCF6', '#FBEFF2', '#FFF8E8')
    for gi, (tg, yy, r) in enumerate(groups):
        xc, hw = path_x(yy)
        spots = [(xc - hw - r * 1.6, yy + 2, 1.0), (xc - hw - r * 3.4, yy - r * 0.6, 0.8), (xc + hw + r * 1.7, yy, 1.0)]
        for k, (fx, fy, sc) in enumerate(spots):
            rr = r * sc
            stem = Layer(f'f_sap{gi}{k}', (fx - rr * 2, fy - rr * 3.6, fx + rr * 2, fy + rr * 0.6), res=2.2, depth=0.8, edge=0.35, leak=0.0, z=6.2)
            stem.paper(stroke_path(P([(fx, fy + rr * 0.4), (fx + rr * 0.15, fy - rr * 1.2), (fx, fy - rr * 2.2)], closed=False), max(1.6, rr * 0.16)), '#6F9A63')
            stem.paper(leaf(fx - rr * 0.55, fy - rr * 0.7, rr * 1.2, rr * 0.45, -35), '#77A06A')
            stem.paper(oval(fx, fy - rr * 2.35, rr * 0.28, rr * 0.4), '#8DB07A')            # tomurcuk
            stem.finalize(levels=2)
            hd = Layer(f'f_cicek{gi}{k}', (fx - rr * 1.6 - 22, fy - rr * 3.9 - 22, fx + rr * 1.6 + 22, fy - rr * 0.7 + 22), res=2.4, depth=0.8, edge=0.4,
                       leak=0.35, leak_r=6, leak_col='#FFF4DC', z=6.3)
            cicek(hd, fx, fy - rr * 2.3, rr, petal=petals[k % 3], center='#F0BCB0', core='#EDC25A', rot=0.3 * k + gi, glow=0.9)
            hd.finalize(levels=2)
            t0 = tg + 0.06 * k
            pv = (fx, fy - rr * 2.3)
            hd.anim = (lambda t0, pv, ph: (lambda t: {'s': max(1e-3, pop(t, t0, 0.16, 0.14)), 'rot': 2.0 * math.sin(t * 2.2 + ph), 'pivot': pv}))(t0, pv, gi + k)
            hd.visible = (lambda t0: (lambda t: t > t0))(t0)
            stem.anim = (lambda ph, pv: (lambda t: {'rot': 1.2 * math.sin(t * 2.2 + ph), 'pivot': pv}))(gi + k, (fx, fy + rr * 0.4))
            hd.parent = None
            flowers += [stem, hd]
    L += flowers

    # ---- yolcu (A'daki adam; arkadan, yolda uzaklaşarak; bahçeye yaklaşmaz)
    S = 0.36
    man = YolcuArka('f_yolcu', s=S, res=2.6, depth=0.8, z=7, leak=0.0)
    genis_fener_arka(man, S, 2.6, 0.8, 7)
    def pos(t):
        u = (t - T0) / (TEND - T0)
        y = lerp(1016, 958, u); sc = lerp(1.0, 0.86, u)
        xc, _ = path_x(y)
        return xc - 4, y, sc
    man.setup(pos, period=0.56)
    man.finalize()
    L += man.layers()

    # ---- uzak kuşlar (yatay süzülüş)
    for i, (x, y, v, sz, per, ph) in enumerate(((-40, 500, 62, 13, 0.62, 0.0), (-110, 530, 58, 11, 0.58, 1.2), (-170, 486, 60, 10, 0.66, 2.0),
                                                 (1120, 440, -52, 12, 0.6, 2.1), (1190, 468, -50, 10, 0.55, 0.7))):
        L.append(kus(f'f_kus{i}', x, y, v, sz, 0.2, 1.5 + 0.01 * i, per, ph))

    # ---- ön plan: alt köşelerde iri ot ve çiçek öbekleri (ekrana bağlı çapa; kamera itişinde kadrajdan kaçmaz, yanal paralaks verir)
    rng = np.random.default_rng(91)
    CX0 = 532.0                       # yanal kaymanın ortası: öbekler köşelerde kalır, iki yana eşit kayar
    def capa_fn(Xs0, Ys0):
        def fn(t, c):
            g = glide(t); dx = c['cx'] - CX0
            u = t - T0                  # kamera hep ilerlediği için yakın otlar yavaşça dışa ve aşağı kayar (ekranda durağan kalmaz)
            return Xs0 + math.copysign(17.0, Xs0 - 540) * u + (Xs0 - 540) * 0.06 * g - 1.45 * dx, Ys0 + 19.0 * u + 24 * g, 1.0 + 0.12 * g
        return fn
    clumps = ((125, 1915, 15, 470, 2.6), (955, 1915, 15, 480, 2.9), (300, 1945, 9, 300, 2.3), (780, 1945, 9, 320, 2.5))
    for k, (x0, yb, n, h, amp) in enumerate(clumps):
        cap = Capa(x0, yb, 1.35, capa_fn(x0, yb), lambda t: cam(t))
        for q, (col, hh, nn, sp, dz) in enumerate((('#35553A', h, n, 170, 0.0), ('#243D29', h * 0.78, n, 140, 0.3))):
            o = Layer(f'f_on{k}{q}', (x0 - 260, yb - hh - 90, x0 + 260, yb + 40), res=0.9, depth=1.35, edge=0.5, leak=0.55, leak_r=9, leak_col='#FFE2B0', z=20 + k + dz)
            ot(o, x0 + (q * 30 - 15), yb, hh, nn, col, seed=900 + 10 * k + q, spread=sp)
            o.finalize(levels=3)
            ph = rng.uniform(0, 6.28); per = rng.uniform(2.0, 3.4); am = amp * (1.0 if q == 0 else 0.85)
            o.anim = (lambda ph, per, amp, pv: (lambda t: {'rot': amp * math.sin(2 * math.pi * t / per + ph) + 0.35 * amp * math.sin(2 * math.pi * t / (per * 0.53) + 2 * ph),
                                                           'pivot': pv}))(ph, per, am, (x0, yb))
            o.parent = cap
            L.append(o)
        for j in range(2 if k < 2 else 1):
            fx = x0 + rng.uniform(-110, 110); fy = yb - h * rng.uniform(0.62, 0.88); r = 30 if k < 2 else 24
            fl = Layer(f'f_onc{k}{j}', (fx - r * 2 - 40, fy - r * 2 - 40, fx + r * 2 + 40, yb + 40), res=1.0, depth=1.35, edge=0.45,
                       leak=0.35, leak_r=8, leak_col='#FFF0D4', z=20.5 + k + 0.1 * j)
            fl.paper(stroke_path(P([(fx, fy), (fx + rng.uniform(-14, 14), (fy + yb) / 2), (fx + rng.uniform(-10, 10), yb)], closed=False), 4.5), '#4F7D4C')
            fl.paper(leaf(fx - 28, fy + 80, 64, 22, -30), '#5E8C58')
            cicek(fl, fx, fy, r, petal='#FFFCF6', center='#F0BCB0', core='#EDC25A', rot=rng.uniform(0, 1), glow=0.9)
            fl.finalize(levels=3)
            ph2 = rng.uniform(0, 6.28); per2 = rng.uniform(1.8, 3.0); amp2 = rng.uniform(2.6, 3.5)
            fl.anim = (lambda ph, per, amp, pv: (lambda t: {'rot': amp * math.sin(2 * math.pi * t / per + ph), 'pivot': pv}))(ph2, per2, amp2, (fx, yb))
            fl.parent = cap
            L.append(fl)

    for l in L:
        if l.levels is None: l.finalize(levels=3)

    # ---- kamera: önce yatay kayma, 37,0'dan sonra yol boyunca ileri itme (yukarı dönüş yok)
    def cam(t):
        a = seg(t, T0, 37.8, lambda x: min(1.0, max(0.0, x)))
        g = glide(t)
        cx = lerp(480, 585, 1 - (1 - a) ** 2) + (525 - 585) * g          # kesmeden hareketle girer, 37,8'e doğru yumuşakça durur
        Z = (1.0 + 0.018 * (t - T0)) * (1 + 0.32 * g)                  # sahne boyu çok yavaş sürekli yaklaşma + 37,0'dan itiş
        k = 0.08 * a + 0.12 * g
        # yakın çayırın sırtı (f_z2, dünya y 1062) ekranda ~1082'de kalsın: mana bandı (1075–1344) hep sakin, tek tonlu çayır
        cy = max(940.0, 1062.0 - 122.0 / (Z * (1 + k)))
        return {'cx': cx, 'cy': cy, 'Z': Z, 'k': k}
    camera = Camera(cam)

    def backlight(t, cs):
        BL = stops_grad([(0, (0.56, 0.70, 0.92)), (420, (0.76, 0.84, 0.94)), (690, (0.84, 0.80, 0.72)), (790, (0.84, 0.78, 0.69)),
                         (950, (0.80, 0.78, 0.70)), (1075, (0.50, 0.52, 0.55)), (1500, (0.44, 0.46, 0.49)), (1920, (0.40, 0.42, 0.45))])
        d = dawn(t); sp = spread(t)
        hx, hy = screen_pt(cs, 0.18, 0.18, 760, 742)
        # tepelerin ardından kabaran sıcak ışık: kaynak gizli, yatay ve alçak
        BL = bl_ellipse(BL, hx, hy, 720 * cs[2], 105 * cs[2], (1.0, 0.58, 0.28), k=0.07 + 0.21 * d, power=1.3)
        # vadiye yatay yayılan ılık ışık
        vx, vy = screen_pt(cs, 0.5, 0.5, lerp(300, 780, sp), 880)
        BL = bl_ellipse(BL, vx, vy, (260 + 760 * sp) * cs[2], 140 * cs[2], (1.0, 0.80, 0.55), k=0.3 * d, power=1.2)
        # gölgedeki yakın çayıra çok hafif ılıklık (mana bandı orta-koyu kalır)
        BL = BL + (np.clip((motor._BYY - 1000) / 300, 0, 1) * np.clip((1500 - motor._BYY) / 300, 0, 1))[..., None] * np.array([0.05, 0.035, 0.0], np.float32) * sp
        # tepe çayırlarında rüzgâr dalgaları: soldan sağa yürüyen yumuşak aydınlık şeritler (mana bandına girmez)
        xx = motor._BXX; yy = motor._BYY
        hy = screen_pt(cs, 0.42, 0.42, 540, 838)[1]
        m = np.clip((yy - hy - 8) / 50, 0, 1) * np.clip((1066 - yy) / 40, 0, 1)
        ph = 2 * np.pi * (xx * 0.94 + (yy - 900) * 0.9) / 400 - 4.0 * t
        w = (0.5 + 0.5 * np.sin(ph)) ** 2
        env = 0.65 + 0.35 * np.sin(xx / 520 - 0.5 * t)
        BL = BL * (1 + WIND_A * (w - 0.375) * m * env)[..., None]
        # yolcunun feneri: sıcak ve sabit
        lx, ly = man.lantern_world(t)
        sx, sy = screen_pt(cs, 0.8, 0.8, lx, ly)
        BL = bl_radial(BL, sx, sy, 46 * cs[2], (1.0, 0.78, 0.48), k=0.45, power=2.0)
        return BL.astype(np.float32)
    sc = Scene('F', T0, TEND, camera, backlight, L)
    sc.bloom = (0.88, 0.28)
    sc.man = man
    return sc
