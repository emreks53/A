# Sahne E (29,75–34,70): "ve mahlukatın sıkıntılı gürültüsünden sıyrılıp huzur-u Rahman'a gitmek;"
# Akşam çarşısı: sıkış tıkış erkek kalabalığı, yükler, el arabası. Fenerli yolcu 31,30'da kalabalıktan sıyrılır,
# kamera onu sağa doğru izler; çarşı geride kalır, ortam sessizleşip serin bir şafağa döner.
# "huzur-u Rahman'a" (33,19–34,07) okunurken görüntü yalnız sakin patikada yürüyen yolcudadır: odak ışığı,
# yukarı dönen kamera, yukarıdan ışık yok.
import math, numpy as np, skia
import motor
from motor import *
from kagit import *
from figur import Yolcu, MAN_T, SLEEVE_T

T0, T1 = 29.75, 34.70
XB = 820.0                        # çarşının bittiği yer (tasarım x, zeminde)
F_BACK, F_MID, F_FRONT = 935.0, 965.0, 995.0     # sıraların ayak hizası

def slip(t): return seg(t, 31.3, 31.9)            # yolcu kalabalıktan sıyrılır
def journey(t): return ease_io((t - 31.3) / 3.3)  # kamera yolculuğu 31,3–34,6
def dawn_t(t): return seg(t, 31.6, 34.2)          # ortamın serinleyip şafağa dönmesi

def stops_grad(stops):
    """Dikey çok duraklı arka ışık: stops = [(y_px, (r,g,b)), ...]"""
    ys = np.array([s[0] for s in stops], np.float32)
    cols = np.array([s[1] for s in stops], np.float32)
    y = motor._BYY[:, 0]
    out = np.stack([np.interp(y, ys, cols[:, c]) for c in range(3)], axis=1)   # (BH,3)
    return np.repeat(out[:, None, :], motor.BW, axis=1)

# ------------------------------------------------------------------ çarşı yapıları
def ev(lay, x0, x1, base, top, seed, lit=0.6):
    rng = np.random.default_rng(seed)
    w = x1 - x0
    lay.paper(rect(x0, top, x1, base), '#B9A690')
    # cumba: üst katta öne taşan kutu; altında payandalar
    cy0 = top + 30; cy1 = top + 150
    lay.paper(rect(x0 - 14, cy0, x1 + 14, cy1), '#AE9A84')
    lay.paper(rect(x0 - 14, cy1 - 7, x1 + 14, cy1), '#8F7864', mode='mul')
    lay.paper(rect(x0 - 14, cy0, x1 + 14, cy0 + 6), '#A08A76', mode='mul')
    for k in range(3):
        bx = x0 + 10 + k * (w - 20) / 2
        lay.paper(P([(bx - 9, cy1), (bx + 9, cy1), (bx + 2, cy1 + 30), (bx - 2, cy1 + 30)], smooth=False), '#6E5A4C')
    # çatı: alçak eğimli, geniş saçaklı
    roof = P([(x0 - 30, top + 4), (x0 + w * 0.5, top - 26 - w * 0.05), (x1 + 30, top + 4), (x1 + 30, top + 12), (x0 - 30, top + 12)], smooth=False)
    lay.paper(roof, '#94776A')
    lay.paper(rect(x0 - 30, top + 6, x1 + 30, top + 12), '#6E564C', mode='mul')
    if rng.uniform() < 0.6:   # baca
        bx = x0 + w * rng.uniform(0.2, 0.75)
        lay.paper(rect(bx, top - 50, bx + 15, top - 8), '#8A7064')
        lay.paper(rect(bx - 3, top - 54, bx + 18, top - 47), '#7A6258')
    # cumba pencereleri
    n = max(2, int(w / 52))
    for i in range(n):
        wx = x0 + (i + 0.5) * w / n
        r = rect(wx - 12, cy0 + 34, wx + 12, cy0 + 92, 3)
        if rng.uniform() < lit:
            lay.hole(r, strength=rng.uniform(0.9, 1.1), color='#FFCF8E')
            lay.paper(rect(wx - 1.2, cy0 + 34, wx + 1.2, cy0 + 92), '#4E4038')
            lay.paper(rect(wx - 12, cy0 + 62, wx + 12, cy0 + 64.5), '#4E4038')
        else:                                          # kafesli kapalı pencere
            lay.paper(r, '#6A584C', mode='mul')
            for q in range(4):
                lay.paper(rect(wx - 12, cy0 + 40 + q * 14, wx + 12, cy0 + 41.5 + q * 14), '#4E4038')
    # üst kat küçük pencere (çatı altı)
    if cy0 - top > 24 and rng.uniform() < 0.5:
        wx = x0 + w * rng.uniform(0.3, 0.7)
        lay.hole(circle(wx, top + 18, 6), strength=0.8, color='#FFCF8E')

def tente(lay, x0, x1, y, h, col='#D8B48C', stripe='#B48660', seed=0):
    """Çarşı tentesi: öne eğik bez, alt kenarı fistolu, çizgili."""
    w = x1 - x0
    body = P([(x0 + 10, y - h), (x1 - 10, y - h), (x1 + 8, y), (x0 - 8, y)], smooth=False)
    sc = skia.Path(); n = max(3, int(w / 34))
    for i in range(n):
        cx = x0 - 8 + (w + 16) * (i + 0.5) / n
        sc = op(sc, circle(cx, y - 2, (w + 16) / n * 0.52), 'union')
    sc = op(sc, rect(x0 - 30, y - 2, x1 + 30, y + 40), 'inter')
    shape = union(body, sc)
    lay.paper(shape, col)
    for i in range(0, n, 2):
        a = x0 - 8 + (w + 16) * i / n; b = x0 - 8 + (w + 16) * (i + 1) / n
        st = P([(a + (b - a) * 0.1 + 18 * (1 - i / n) * 0, y - h), (b, y - h), (b, y + 30), (a, y + 30)], smooth=False)
        lay.paper(op(st, shape, 'inter'), stripe, mode='mul', alpha=0.55)
    lay.paper(rect(x0 + 10, y - h - 4, x1 - 10, y - h + 3), '#7A5E4C')     # tente çubuğu
    return shape

def tezgah(lay, x0, x1, y_top, y_bot, seed):
    rng = np.random.default_rng(seed)
    # dükkân içi (arkadan ışıkla aydınlık), dikmeler, tezgâh
    lay.paper(rect(x0, y_top, x1, y_bot), '#8C6E5A')
    lay.paper(rect(x0 + 8, y_top + 8, x1 - 8, y_bot - 70), '#C9A27C', mode='over')   # içerisi (ışıklı)
    for k in range(3):    # raflar
        yy = y_top + 40 + k * 46
        if yy < y_bot - 90:
            lay.paper(rect(x0 + 8, yy, x1 - 8, yy + 5), '#6E5444')
            for j in range(int((x1 - x0 - 30) / 22)):
                gx = x0 + 22 + j * 22 + rng.uniform(-3, 3)
                kind = rng.integers(0, 3)
                if kind == 0: lay.paper(oval(gx, yy - 11, 8, 11), '#7C5A46')          # testi
                elif kind == 1: lay.paper(rect(gx - 7, yy - 16, gx + 7, yy, 2), '#86644E')  # kutu
                else: lay.paper(circle(gx, yy - 8, 8), '#8E6A50')                    # meyve/top
    lay.paper(rect(x0 - 6, y_bot - 72, x1 + 6, y_bot - 60), '#6A5040')                # tezgâh üstü
    lay.paper(rect(x0, y_bot - 60, x1, y_bot), '#7E604C')
    for k in range(int((x1 - x0) / 40) + 1):                                           # tezgâhta sepetler
        bx = x0 + 18 + k * 40 + rng.uniform(-4, 4)
        lay.paper(P([(bx - 16, y_bot - 72), (bx + 16, y_bot - 72), (bx + 12, y_bot - 92), (bx - 12, y_bot - 92)], smooth=False), '#9A7656')
        lay.paper(oval(bx, y_bot - 94, 14, 7), '#B08A5E')
    lay.paper(rect(x0 - 4, y_top - 6, x0 + 8, y_bot), '#5E4838')                       # dikmeler
    lay.paper(rect(x1 - 8, y_top - 6, x1 + 4, y_bot), '#5E4838')

def fenerci(name, x, y, s, depth, z, per, ph):
    """Tezgâh önünde asılı sıradan bir fener (sarkaç döngüsü)."""
    f = Layer(name, (x - 20 * s, y - 4, x + 20 * s, y + 92 * s), res=1.6, depth=depth, z=z, edge=0.35,
              leak=0.5, leak_r=8, leak_col='#FFC47A', tex_amp=0.04, fib_amp=0.02)
    f.paper(stroke_path(P([(x, y - 4), (x, y + 18 * s)], closed=False), 1.6), '#2A2224')
    f.paper(P([(x - 12 * s, y + 26 * s), (x, y + 16 * s), (x + 12 * s, y + 26 * s)]), '#2A2224')
    f.paper(rect(x - 13 * s, y + 25 * s, x + 13 * s, y + 70 * s, 2 * s), '#2A2224')
    for a, b in ((-10, -2), (2, 10)):
        f.hole(rect(x + a * s, y + 30 * s, x + b * s, y + 65 * s, 1), strength=1.25, color='#FFCF86')
    f.paper(P([(x - 14 * s, y + 70 * s), (x + 14 * s, y + 70 * s), (x + 8 * s, y + 78 * s), (x - 8 * s, y + 78 * s)], smooth=False), '#2A2224')
    f.pivot = (x, y - 4)
    f.anim = (lambda per, ph, pv: (lambda t: {'rot': 2.2 * math.sin(2 * math.pi * t / per + ph), 'pivot': pv}))(per, ph, (x, y - 4))
    return f

# ------------------------------------------------------------------ kalabalık
def kisi(name, x0, v, feet, s, depth, z, period, phase0, yuk=False, flip=False, alpha=1.0, seed=0, arm_down=True):
    m = Yolcu(name, s=s, res=1.7, depth=depth, z=z, leak=0.0, fener=False, yuk=False)
    if yuk:
        y = Layer(name + '_yuk', (-110 * s, -480 * s, 40 * s, -250 * s), res=1.7, depth=depth, z=z + 2.5, edge=0.35,
                  leak=0.0, tex_amp=0.05, fib_amp=0.03)
        if yuk == 'sepet':     # başta sepet
            y.paper(P([(-20 * s, -424 * s), (28 * s, -424 * s), (44 * s, -452 * s), (-36 * s, -452 * s)], smooth=False), '#2C2428')
            for k, (fx, fr) in enumerate(((-24, 10), (-8, 12), (10, 11), (28, 10), (2, 9))):
                y.paper(circle(fx * s, (-456 - (6 if k == 4 else 0)) * s, fr * s), '#2C2428')
            y.paper(rect(-30 * s, -440 * s, 38 * s, -437.5 * s), '#4A3C3A', mode='mul')
        else:                  # sırtta çuval, ağzı bağlı
            sack = P([(-28 * s, -392 * s), (-14 * s, -404 * s), (-30 * s, -414 * s), (-44 * s, -404 * s), (-70 * s, -380 * s),
                      (-86 * s, -330 * s), (-80 * s, -284 * s), (-48 * s, -272 * s), (-24 * s, -296 * s), (-20 * s, -350 * s)], tension=0.9)
            y.paper(sack, '#2A2228')
            y.paper(stroke_path(P([(-40 * s, -396 * s), (-26 * s, -402 * s)], closed=False), 3 * s), '#4A3C3A', mode='mul')
        y.parent = None
        m._yuk = y
    step = abs(v) * period / (2 * s) if v else 0.0
    m.setup(lambda t: (x0 + v * (t - T0), feet), period=period, step=step, phase0=phase0)
    rng = np.random.default_rng(seed)
    jp, jf = rng.uniform(0, 6.28), rng.uniform(1.3, 2.1)
    base = m.root.anim
    sx = -1.0 if flip else 1.0
    m.root.anim = lambda t: dict(base(t), sx=sx, sy=1.0, rot=1.1 * math.sin(t * jf + jp) * sx, pivot=(0.0, 0.0))
    if arm_down:   # fenersiz kol: aşağı sarkar, yürüyüşle salınır
        kol = m.on_kol.anim; ph = lambda t: (t / period + phase0) % 1.0
        m.on_kol.anim = lambda t: dict(kol(t), rot=20 - 11 * math.sin(2 * math.pi * ph(t)))
    if getattr(m, '_yuk', None) is not None:
        m._yuk.parent = m.govde; m.parts.append(m._yuk)
    if alpha < 1.0:
        for p in m.parts: p.alpha_fn = (lambda a: (lambda t: a))(alpha)
    m.finalize()
    return m

def araba(name, x0, v, feet, depth, z, s=1.0):
    """El arabası: kasa + çuvallar (gövde) ve dönen tekerlek."""
    R = 40 * s
    body = Layer(name, (-120 * s, -170 * s, 150 * s, 8), res=1.5, depth=depth, z=z, edge=0.4, leak=0.0, tex_amp=0.06)
    box = P([(-100 * s, -112 * s), (96 * s, -112 * s), (88 * s, -58 * s), (-92 * s, -58 * s)], smooth=False)
    body.paper(box, '#4A3C34')
    for k in range(4):
        body.paper(rect(-96 * s, (-104 + k * 12) * s, 92 * s, (-102 + k * 12) * s), '#33292A', mode='mul')
    for k, (cx, rx, ry) in enumerate(((-58, 34, 30), (-6, 36, 34), (46, 32, 28), (84, 22, 20))):    # çuvallar
        body.paper(oval(cx * s, (-112 - ry * 0.7) * s, rx * s, ry * s, (k - 1.5) * 8), '#5A4A40')
        body.paper(stroke_path(P([((cx - 8) * s, (-112 - ry * 1.55) * s), (cx * s, (-112 - ry * 1.3) * s), ((cx + 8) * s, (-112 - ry * 1.55) * s)], closed=False), 2.2 * s), '#3A302C')
    body.paper(stroke_path(P([(92 * s, -100 * s), (142 * s, -132 * s)], closed=False), 7 * s), '#3A2E28')       # sap
    body.paper(stroke_path(P([(80 * s, -58 * s), (96 * s, -6 * s)], closed=False), 7 * s), '#3A2E28')          # ayak
    body.paper(stroke_path(P([(-30 * s, -58 * s), (-30 * s, -R)], closed=False), 8 * s), '#3A2E28')            # dingil
    wheel = Layer(name + '_teker', (-30 * s - R - 4, -R * 2 - 4, -30 * s + R + 4, 4), res=1.8, depth=depth, z=z + 1, edge=0.45, leak=0.0, tex_amp=0.05)
    cx, cy = -30 * s, -R
    ring = op(circle(cx, cy, R), circle(cx, cy, R - 7 * s), 'diff')
    spokes = skia.Path()
    for k in range(8):
        a = k * math.pi / 4
        spokes = op(spokes, stroke_path(P([(cx, cy), (cx + math.cos(a) * (R - 5 * s), cy + math.sin(a) * (R - 5 * s))], closed=False), 4.5 * s), 'union')
    wheel.paper(union(ring, spokes, circle(cx, cy, 8 * s)), '#2E2624')
    wheel.parent = body
    wheel.pivot = (cx, cy)
    body.anim = lambda t: {'tx': x0 + v * (t - T0), 'ty': feet + 1.2 * abs(math.sin((t - T0) * 5.1)), 'sx': -1.0 if v < 0 else 1.0, 'sy': 1.0, 'pivot': (0, 0)}
    wheel.anim = lambda t: {'rot': math.degrees(abs(v) * (t - T0) / R), 'pivot': (cx, cy)}
    body.finalize(levels=2); wheel.finalize(levels=2)
    return [body, wheel]

def genis_fener(man, s, res, depth, z):
    """figur.Yolcu feneriyle birebir aynı çizim; tuval geniş (sızma ışığı kutu gibi kesilmesin)."""
    from figur import LANTERN_FRAME
    f = Layer(man.name + '_fener', (40 * s - 34, -232 * s - 34, 112 * s + 34, -110 * s + 34), res=res * 1.3, depth=depth, z=z + 7,
              edge=0.4, leak=0.9, leak_r=10, leak_col='#FFC47A', tex_amp=0.04, fib_amp=0.02)
    cx = 74 * s
    f.paper(stroke_path(P([(cx - 7 * s, -214 * s), (cx, -230 * s), (cx + 7 * s, -214 * s)], closed=False, smooth=True), 2.4 * s), LANTERN_FRAME)
    f.paper(P([(cx - 22 * s, -196 * s), (cx - 16 * s, -206 * s), (cx, -214 * s), (cx + 16 * s, -206 * s), (cx + 22 * s, -196 * s)]), LANTERN_FRAME)
    f.paper(rect(cx - 25 * s, -198 * s, cx + 25 * s, -191 * s, 2 * s), LANTERN_FRAME)
    f.paper(rect(cx - 21 * s, -191 * s, cx + 21 * s, -134 * s, 3 * s), LANTERN_FRAME)
    for i, (a, b) in enumerate(((-18, -8), (-5, 5), (8, 18))):
        f.hole(rect(cx + a * s, -186 * s, cx + b * s, -140 * s, 1.2 * s), strength=1.55 if i == 1 else 1.3, color='#FFD58A')
    f.paper(P([(cx - 25 * s, -134 * s), (cx + 25 * s, -134 * s), (cx + 18 * s, -124 * s), (cx - 18 * s, -124 * s)], smooth=False), LANTERN_FRAME)
    f.pivot = (cx, -214 * s)
    f.parent = man.root
    man.parts[man.parts.index(man.fener)] = f
    man.fener = f

# ------------------------------------------------------------------ sahne
def build():
    L = []
    # ---- gök
    sky = Layer('e_gok', (-400, -300, 1900, 1150), res=0.6, depth=0.12, edge=0.3, leak=0.0, tex_amp=0.07, fib_amp=0.05, z=0)
    sky.paper(rect(-400, -300, 1900, 1150), '#F1ECF0')
    bulut_bandi(sky, -400, 1900, 300, 28, '#DCD6E6', scallop=84, top=-300, seed=21)
    bulut_bandi(sky, -400, 1900, 120, 24, '#D0CADE', scallop=66, top=-300, seed=22)
    bulut(sky, 330, 470, 280, 60, '#FBF6F2', seed=23)
    bulut(sky, 980, 410, 260, 56, '#FBF6F2', seed=24)
    bulut(sky, 1500, 520, 300, 62, '#FBF6F2', seed=25)
    L.append(sky)
    # ---- şafak tarafı: uzak tepeler ve ağaçlar (çarşının ötesinde)
    far = Layer('e_tepe', (-300, 560, 2300, 1150), res=0.75, depth=0.3, edge=0.4, leak=0.2, leak_r=10, z=1)
    far.paper(ridge(-300, 2300, 690, (22, 10, 4), (0.0035, 0.011, 0.03), (1.2, 0.4, 2.2), 1150), '#B8C3CE')
    far.paper(ridge(-300, 2300, 728, (16, 7), (0.005, 0.017), (2.9, 0.8), 1150), '#A9B8C2', mode='mul')
    L.append(far)
    tr = Layer('e_agac', (-300, 420, 1800, 1000), res=0.95, depth=0.46, edge=0.5, leak=0.35, leak_r=10, z=2)
    tr.paper(ridge(-300, 1800, 820, (8, 4), (0.008, 0.023), (0.6, 1.9), 1000), '#94A79E')
    for (x, h, w, sd) in ((60, 280, 60, 11), (420, 330, 66, 12)):
        servi(tr, x, 826, h, w, '#7D9488', '#71887C', seed=sd, slits=0.9, slit_col='#F2F1EA')
    for (x, h, w, sd) in ((220, 230, 196, 13), (560, 210, 180, 14)):
        agac(tr, x, 826, h, w, '#8CA296', '#DCE4DE', seed=sd, slits=0.9, slit_col='#F2F1EA', leafcuts=False, trunk='#6E7A70')
    for (x, h, w, sd) in ((800, 300, 64, 1), (868, 360, 72, 2), (1270, 330, 68, 3), (1500, 280, 60, 4)):
        servi(tr, x, 826, h, w, '#7D9488', '#71887C', seed=sd, slits=0.9, slit_col='#F2F1EA')
    for (x, h, w, sd) in ((1020, 220, 190, 5), (1160, 250, 210, 6), (1400, 200, 170, 7)):
        agac(tr, x, 826, h, w, '#8CA296', '#DCE4DE', seed=sd, slits=0.9, slit_col='#F2F1EA', leafcuts=False, trunk='#6E7A70')
    L.append(tr)
    md = Layer('e_cayir', (-300, 780, 2400, 1060), res=0.9, depth=0.66, edge=0.45, leak=0.25, leak_r=9, z=2.5)
    md.paper(ridge(-300, 2400, 872, (7, 3), (0.006, 0.02), (2.2, 0.5), 1060), '#7E9488')
    md.paper(ridge(-300, 2400, 900, (5, 2), (0.009, 0.03), (0.9, 2.4), 1060), '#DDE4DE', mode='mul')
    rng0 = np.random.default_rng(77)
    for k in range(22):
        x = rng0.uniform(-250, 2350)
        blobp = blob(x, 878 + 6 * math.sin(x * 0.006 + 2.2), rng0.uniform(26, 48), rng0.uniform(12, 20), n=8, irr=0.12, seed=500 + k)
        md.paper(blobp, '#748B7F')
    L.append(md)
    # ---- çarşı evleri
    hs = Layer('e_ev', (-600, 260, 820, 1000), res=0.95, depth=0.85, edge=0.6, leak=0.15, leak_r=10, leak_col='#FFD2A0', z=3)
    for i, (x0, x1, top) in enumerate(((-560, -400, 380), (-390, -200, 360), (-190, 10, 420), (20, 200, 340), (210, 400, 400), (410, 590, 350), (600, 760, 410))):
        ev(hs, x0, x1, 990, top, seed=60 + i, lit=0.65)
    L.append(hs)
    # ---- tezgâhlar ve tenteler
    st = Layer('e_tezgah', (-600, 560, 820, 1000), res=1.05, depth=0.85, edge=0.6, leak=0.5, leak_r=10, leak_col='#FFCF96', z=4)
    for i, (x0, x1) in enumerate(((-570, -400), (-390, -200), (-190, 0), (20, 210), (230, 420), (440, 620), (640, 770))):
        tezgah(st, x0 + 12, x1 - 12, 700, 960, seed=80 + i)
        tente(st, x0, x1, 700, 70, col=('#D8B48C', '#CFAE90', '#D6BA94')[i % 3], stripe=('#B48660', '#A87E66', '#B08A62')[i % 3], seed=i)
    L.append(st)
    fen = []
    for i, x in enumerate((-485, -295, -95, 115, 325, 530, 705)):
        fen.append(fenerci(f'e_fener{i}', x, 702, 0.9, 0.85, 5 + i * 0.01, per=2.6 + 0.3 * (i % 3), ph=i * 1.7))
    for f in fen: f.finalize(levels=2)
    L += fen
    # ---- zemin şeritleri
    def zemin(name, d, z, top, x0=-400, x1=2700, col='#6F6459', mead='#5F7066', bottom=2050, seed=0):
        g = Layer(name, (x0, top - 40, x1, bottom), res=1.0, depth=d, edge=0.5, leak=0.3, leak_r=8, z=z)
        rg = ridge(x0, x1, top, (3, 1.5), (0.013, 0.05), (seed, seed * 1.7), bottom,
                   extra=lambda xs: np.clip((xs - XB) / 260, 0, 1) * 16)
        c0, c1 = hexc(col), hexc(mead)
        def gr(yy, xx):
            u = np.clip((xx - (XB - 160)) / 360.0, 0, 1); u = u * u * (3 - 2 * u)
            return c0[None, None, :] * (1 - u[..., None]) + c1[None, None, :] * u[..., None]
        g.paper(rg, None, grad=gr)                 # sokaktan çayıra yumuşak geçiş (mana bandında dikiş yok)
        return g, rg
    z1, _ = zemin('e_zemin1', 0.9, 6, 924, seed=1)
    L.append(z1)
    z2, rg2 = zemin('e_zemin2', 1.0, 28, 954, seed=2, col='#685D53')
    # şafak tarafında patika (yolcunun yürüdüğü)
    path = P([(XB - 120, 978), (XB + 200, 984), (XB + 600, 979), (XB + 1000, 986), (XB + 1400, 980),
              (XB + 1400, 1004), (XB + 1000, 1010), (XB + 600, 1004), (XB + 200, 1008), (XB - 120, 1004)], tension=0.7)
    z2.paper(op(path, rg2, 'inter'), '#7F7B6C', mode='over')
    rng = np.random.default_rng(5)
    for k in range(26):
        x = rng.uniform(XB + 40, 2650)
        ot(z2, x, 962 + 3 * math.sin(x * 0.01), rng.uniform(16, 30), 5, '#56685C', seed=200 + k)
    L.append(z2)
    z3, rg3 = zemin('e_zemin3', 1.1, 58, 1010, seed=3, col='#5E544B', mead='#4E5E55')
    for y in (1060, 1120, 1190, 1270, 1360):    # kaldırım taşı derzleri (çok hafif)
        z3.paper(op(rect(-400, y, XB, y + 2.5), rg3, 'inter'), '#BBB2A8', mode='mul', alpha=0.25)
    for k in range(30):
        x = rng.uniform(XB + 80, 2700)
        ot(z3, x, 1024 + 4 * math.sin(x * 0.008), rng.uniform(24, 44), 6, '#45544B', seed=300 + k)
    L.append(z3)

    # ---- kalabalık (hepsi erkek; sade koyu siluetler)
    crowd = []
    back = [(-330, 52, False), (-160, 55, False), (40, -60, 'cuval'), (240, 48, False), (430, -52, 'sepet'), (600, -58, 'cuval'), (760, -56, False)]
    for i, (x, v, yk) in enumerate(back):
        crowd.append(kisi(f'e_k{i}', x, v, F_BACK, 0.5, 0.9, 10 + i, 0.78, i * 0.37, yuk=yk, flip=v < 0, alpha=0.9, seed=i))
    mid = [(-260, 66, False), (-60, -70, 'cuval'), (170, 78, False), (330, -64, 'sepet'), (720, -66, 'cuval')]
    for i, (x, v, yk) in enumerate(mid):
        crowd.append(kisi(f'e_o{i}', x, v, F_MID, 0.58 * (1 + 0.04 * ((i % 3) - 1)), 1.0, 30 + i, 0.72, 0.2 + i * 0.29, yuk=yk, flip=v < 0, seed=10 + i))
    front = [(-150, 62, False), (120, -76, 'cuval'), (430, 58, False), (800, -70, 'sepet')]
    for i, (x, v, yk) in enumerate(front):
        crowd.append(kisi(f'e_n{i}', x, v, F_FRONT, 0.66, 1.1, 60 + i, 0.7, 0.55 + i * 0.31, yuk=yk, flip=v < 0, seed=20 + i))
    # el arabası ve iten adam
    push = kisi('e_iten', 790, -44, F_BACK + 14, 0.55, 0.95, 21, 0.82, 0.1, flip=True, seed=40, arm_down=False)
    crowd.append(push)
    cart = araba('e_araba', 790 - 112, -44, F_BACK + 14, 0.95, 20, s=0.82)
    for m in crowd: L += m.layers()
    L += cart

    # ---- yolcu (A'daki adam; yandan, sağa yürür, fenerli)
    man = Yolcu('e_yolcu', s=0.58, res=2.0, depth=1.0, z=52, leak=0.0, fener=True)
    genis_fener(man, 0.58, 2.0, 1.0, 52)
    X0 = 560.0; V0, V1 = 68.0, 225.0
    def vel(t): return V0 + (V1 - V0) * slip(t)
    _tt = np.linspace(T0, T1 + 1.0, 1200); _xx = X0 + np.concatenate([[0], np.cumsum((vel_vec := np.array([vel(q) for q in _tt]))[1:] * np.diff(_tt))])
    def pos(t):
        x = float(np.interp(t, _tt, _xx))
        y = lerp(F_MID, F_FRONT - 6, slip(t))
        return x, y
    PER = 0.8
    man.setup(pos, period=PER, step=V1 * PER / (2 * 0.58), walking_fn=lambda t: vel(t) / V1)
    man.finalize()
    L += man.layers()

    # ---- ön plan (alt): çarşı sandıkları / şafak otları
    fg = Layer('e_on', (-700, 1380, 1000, 2100), res=0.8, depth=1.35, edge=0.45, leak=0.3, leak_r=10, z=90)
    D = '#1E1A1E'
    def sandik(x, y, w, h):
        fg.paper(rect(x - w / 2, y - h, x + w / 2, y, 4), D)
        for q in range(1, 3):
            fg.cut(rect(x - w / 2 + 6, y - h + q * h / 3 - 1.5, x + w / 2 - 6, y - h + q * h / 3 + 1.5))
    def cuv(x, y, w, h, sd):
        fg.paper(P([(x - w * 0.45, y), (x - w * 0.5, y - h * 0.55), (x - w * 0.2, y - h * 0.95), (x - w * 0.05, y - h * 1.12),
                    (x + w * 0.08, y - h * 0.98), (x + w * 0.42, y - h * 0.62), (x + w * 0.46, y)], tension=0.9), D)
    def kup(x, y, r):
        fg.paper(P([(x - r * 0.35, y - r * 2.1), (x + r * 0.35, y - r * 2.1), (x + r * 0.4, y - r * 1.9), (x + r, y - r * 1.2),
                    (x + r * 0.8, y - r * 0.2), (x + r * 0.5, y), (x - r * 0.5, y), (x - r * 0.8, y - r * 0.2), (x - r, y - r * 1.2),
                    (x - r * 0.4, y - r * 1.9)], tension=0.8), D)
    sandik(-360, 1700, 200, 150); sandik(-350, 1560, 150, 110); cuv(-140, 1700, 170, 170, 1); sandik(90, 1700, 220, 130)
    kup(300, 1700, 80); cuv(490, 1700, 150, 150, 2); sandik(680, 1700, 190, 160); sandik(705, 1548, 140, 100); kup(860, 1700, 66)
    fg.paper(rect(-700, 1690, 980, 2100), D)
    fg.finalize(levels=3); L.append(fg)
    fg = Layer('e_on2', (1000, 1380, 3100, 2100), res=0.8, depth=1.35, edge=0.45, leak=0.3, leak_r=10, z=91)
    ot(fg, 1700, 1720, 360, 12, '#1D2420', seed=401, spread=160)
    ot(fg, 2150, 1700, 420, 13, '#1D2420', seed=402, spread=170)
    ot(fg, 2550, 1720, 380, 12, '#1D2420', seed=403, spread=160)
    fg.paper(ridge(1300, 3100, 1700, (20, 8), (0.006, 0.02), (0.3, 1.1), 2100), '#1D2420')
    for (cx, cy) in ((1640, 1500), (2080, 1440), (2480, 1490)):
        fg.paper(stroke_path(P([(cx, cy), (cx + 6, 1720)], closed=False), 3.5), '#1D2420')
        cicek(fg, cx, cy, 22, petal='#E7E2E6', center='#BFA0A8', core='#C9A84E', rot=cx * 0.01, glow=0.0)
    L.append(fg)

    for l in L:
        if l.levels is None: l.finalize(levels=3)
    # ---- sabah sisi: kâğıt sis bantları soldan süzülüp çarşının üstüne kat kat iner; yolcunun ardında kalır
    def sis_bandi(name, yc, h, xr, col, z, sd):
        rng = np.random.default_rng(sd)
        lay = Layer(name, (-1900, yc - h * 0.75, 140, yc + h * 0.62), res=0.7, depth=0.85, edge=0.4, leak=0.0,
                    tex_amp=0.06, fib_amp=0.03, z=z)
        p = rect(-1900, yc - h * 0.4, -h * 0.4, yc + h * 0.5)
        x = -1900
        while x < -h * 0.3:                    # üst kenar kabarıkları
            r = h * rng.uniform(0.22, 0.34)
            p = op(p, circle(x, yc - h * 0.38 + rng.uniform(-6, 6), r), 'union')
            x += r * 1.2
        p = op(p, circle(-h * 0.42, yc + h * 0.06, h * 0.44), 'union')    # yuvarlak uç ve küçük kabarıklar
        p = op(p, circle(-h * 0.2, yc - h * 0.22, h * 0.2), 'union')
        p = op(p, circle(-h * 0.3, yc + h * 0.38, h * 0.16), 'union')
        p = op(p, rect(-2000, yc + h * 0.5, 300, yc + h), 'diff')
        lay.paper(p, col)
        lay.paper(op(p, rect(-2000, yc + h * 0.18, 300, yc + h), 'inter'), '#E6EAF0', mode='mul')
        lay.finalize(levels=3)
        return lay
    bands = [sis_bandi('e_sis0', 430, 330, 0, '#C9D1DC', 49, 1), sis_bandi('e_sis1', 680, 310, 0, '#C1CAD6', 50, 2),
             sis_bandi('e_sis2', 915, 290, 0, '#B8C2CF', 51, 3)]
    back_m = Layer('e_sis_arka', (-1900, 250, 60, 1070), res=0.5, depth=0.85, edge=0.3, leak=0.0, tex_amp=0.05, fib_amp=0.02, z=48)
    bp = rect(-1900, 280, -150, 1055)
    rngb = np.random.default_rng(9); yb = 300.0
    while yb < 1050:
        rb = rngb.uniform(55, 85)
        bp = op(bp, circle(-150 - rb * 0.2 + rngb.uniform(-10, 10), yb, rb), 'union'); yb += rb * 1.15
    back_m.paper(op(bp, rect(-2000, 1056, 200, 1200), 'diff'), '#BDC6D2')
    back_m.finalize(levels=3)
    back_m.anim = lambda t: {'tx': lerp(840 - 1500, 840, seg(t, 31.85, 32.95)) + 14.0 * max(0.0, t - 32.95)}
    back_m.alpha_fn = lambda t: min(1.0, max(0.0, (t - 31.8) / 0.25))
    L.append(back_m)
    for k, (b, xe) in enumerate(zip(bands, (800, 880, 840))):
        t0k = 31.75 + 0.12 * k
        def an(t, xe=xe, t0k=t0k):
            u = seg(t, t0k, t0k + 1.05)
            return {'tx': lerp(xe - 1500, xe, u) + 14.0 * max(0.0, t - t0k - 1.05)}
        b.anim = an
        b.alpha_fn = (lambda t0k: (lambda t: min(1.0, max(0.0, (t - t0k) / 0.25))))(t0k)
    L += bands

    # ---- kamera: kalabalığa hafif itme, 31,3'ten sonra yolcuyla sağa yolculuk (yukarı bakış yok)
    def cam(t):
        pre = seg(t, T0, 31.3, lambda x: min(1.0, max(0.0, x)))
        j = ease_io((t - 31.3) / 1.7, 0.5)                    # izlemeye yumuşak geçiş
        track = float(np.interp(t, _tt, _xx)) + 175.0          # yolcunun önünde boşluk bırakarak izle
        cx = lerp(lerp(515, 560, pre), track, j)
        Z = lerp(1.0, 1.05, pre) * (1 - 0.04 * j)
        return {'cx': cx, 'cy': 925, 'Z': Z, 'k': 0.06 * pre * (1 - 0.5 * j)}
    camera = Camera(cam)

    STALLS = [(-485, 840), (-295, 840), (-95, 840), (115, 840), (325, 840), (530, 840), (705, 840)]
    def backlight(t, cs):
        dusk = stops_grad([(0, (0.17, 0.13, 0.27)), (360, (0.36, 0.22, 0.32)), (640, (0.95, 0.55, 0.34)),
                           (900, (0.55, 0.32, 0.22)), (1080, (0.21, 0.16, 0.16)), (1500, (0.13, 0.10, 0.11)), (1920, (0.08, 0.07, 0.09))])
        dawn = stops_grad([(0, (0.48, 0.55, 0.74)), (420, (0.68, 0.70, 0.84)), (700, (0.98, 0.88, 0.84)),
                           (900, (0.78, 0.76, 0.78)), (1080, (0.32, 0.34, 0.39)), (1500, (0.22, 0.23, 0.28)), (1920, (0.15, 0.16, 0.2))])
        bx, _ = screen_pt(cs, 0.85, 0.85, 780, 0)
        u = np.clip((motor._BXX - bx) / 760 + 0.45, 0, 1)
        u = u * u * (3 - 2 * u)
        u = np.maximum(u * (0.25 + 0.75 * dawn_t(t)), 0.95 * dawn_t(t))[..., None]
        BL = dusk * (1 - u) + dawn * u
        # dükkân ışıkları (sıcak, alçak) — dünya tarafında
        for (x, y) in STALLS:
            sx, sy = screen_pt(cs, 0.85, 0.85, x, y)
            if -300 < sx < 1380:
                BL = bl_ellipse(BL, sx, sy, 150 * cs[2], 120 * cs[2], (1.0, 0.62, 0.32), k=0.55 * (1 - 0.6 * dawn_t(t)), power=1.5)
        # yolcunun feneri
        lx, ly = man.lantern_world(t)
        sx, sy = screen_pt(cs, 1.0, 1.0, lx, ly)
        BL = bl_ellipse(BL, sx, sy + 20, 160, 130, (1.0, 0.66, 0.34), k=0.5, power=1.8)     # iman nuru: sıcak, sabit
        BL = bl_radial(BL, sx, sy, 58, (1.0, 0.84, 0.58), k=0.6, power=2.0)
        return BL.astype(np.float32)
    sc = Scene('E', T0, T1, camera, backlight, L)
    sc.bloom = (0.86, 0.3)
    sc.man = man
    return sc
