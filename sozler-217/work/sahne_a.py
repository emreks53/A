# Sahne A (0,00–8,55): "Dördüncüsü: İnsan-ı mü'mine nur-u iman ile gösterir ki mevt, idam değil; tebdil-i mekândır."
# Gece. Fenerli yolcu arkadan, uzaklaşarak yürür; yolun ucu karanlıkta (yokluk gibi). 4,6'da feneri kaldırır,
# ışık yol boyunca öne yayılır: yol kemerli bir kapıya varır; kapının ardında aydınlık bir başka mekân (yer değiştirme).
import math, numpy as np, skia
import motor
from motor import *
from kagit import *
from figur import YolcuArka

T0, T1 = 0.0, 8.55
GATE = (540.0, 760.0)            # kapı açıklığı merkezi (tasarım)
GD = 0.6                         # kapı/duvar derinliği

def kindle(t): return seg(t, 1.0, 1.55)
def raise_(t): return seg(t, 4.6, 5.15)
def wave(t): return seg(t, 4.72, 5.32)        # fenerden kapıya ilerleyen ışık
def gate_on(t): return seg(t, 5.05, 5.85)     # kapının ardındaki mekânın ışığı

def path_x(y):
    """Yolun orta çizgisi (hafif S) ve yarı genişliği."""
    u = max(0.0, (y - 905) / (1920 - 905))
    xc = 540 - 34 * math.sin(u * math.pi * 1.1) + 6 * u
    hw = 58 + 300 * u ** 1.15
    return xc, hw

def path_poly(y0, y1, n=24):
    ys = np.linspace(y0, y1, n)
    left = [(path_x(y)[0] - path_x(y)[1], y) for y in ys]
    right = [(path_x(y)[0] + path_x(y)[1], y) for y in ys[::-1]]
    return P(left + right, tension=0.8)

def build():
    L = []
    # ---- gök
    sky = Layer('a_gok', (-300, -250, 1400, 1100), res=0.7, depth=0.10, edge=0.35, leak=0.0, tex_amp=0.07, fib_amp=0.05, z=0)
    sky.paper(rect(-300, -250, 1400, 1100), '#D6E3F3')
    bulut_bandi(sky, -300, 1400, 360, 30, '#CAD8EE', scallop=90, top=-250, seed=1)
    bulut_bandi(sky, -300, 1400, 150, 26, '#C3D2EC', scallop=70, top=-250, seed=2)
    L.append(sky)
    bl = Layer('a_bulut', (-300, 200, 1500, 640), res=0.7, depth=0.12, edge=0.35, leak=0.0, tex_amp=0.06, fib_amp=0.04, z=0)
    bulut(bl, 190, 560, 330, 74, '#F6F8FC', seed=3)
    bulut(bl, 880, 470, 300, 66, '#F6F8FC', seed=4)
    bulut(bl, 620, 300, 220, 52, '#E8EEF8', seed=5)
    bl.anim = lambda t: {'tx': 15.0 * t, 'pivot': (540, 400)}
    L.append(bl)
    # ---- uzak tepeler
    h1 = Layer('a_tepe1', (-300, 640, 1400, 1150), res=0.75, depth=0.2, edge=0.4, leak=0.25, leak_r=10, z=1)
    h1.paper(ridge(-300, 1400, 812, (20, 9, 4), (0.004, 0.012, 0.031), (0.5, 2.0, 1.1), 1150), '#AEC6D2')
    h1.paper(ridge(-300, 1400, 842, (14, 7), (0.006, 0.019), (2.6, 0.2), 1150), '#9FBBC4', mode='mul')
    L.append(h1)
    # ---- kapının ardı: aydınlık bahçe (yalnız kemerden görünür)
    by = Layer('a_otesi', (410, 505, 670, 930), res=2.4, depth=0.32, edge=0.4, leak=0.0, tex_amp=0.045, fib_amp=0.02, z=2)
    by.paper(rect(410, 505, 670, 930), '#FFF5E2')
    by.paper(ridge(410, 670, 790, (7, 4), (0.035, 0.08), (0.4, 1.3), 930, step=3), '#F1E0B0')
    by.paper(ridge(410, 670, 818, (6, 3), (0.05, 0.1), (2.0, 0.2), 930, step=3), '#E4D59E', mode='mul')
    agac(by, 548, 846, 150, 108, '#D3E5A6', '#C4DA94', seed=5, trunk='#B8A57C', slits=1.15, slit_col='#FFFBEA', lobes=6, leafcuts=False)
    agac(by, 452, 842, 80, 60, '#DCEAB0', '#CDE09E', seed=6, trunk='#BFAE84', slits=1.0, slit_col='#FFFBEA', lobes=5, leafcuts=False)
    agac(by, 636, 840, 86, 62, '#DCEAB0', '#CDE09E', seed=7, trunk='#BFAE84', slits=1.0, slit_col='#FFFBEA', lobes=5, leafcuts=False)
    by.paper(ridge(410, 670, 858, (3, 2), (0.06, 0.13), (1.0, 0.7), 930, step=3), '#D7C78C', mode='mul')
    by.hole(stroke_path(P([(420, 872), (480, 866), (560, 871), (660, 865)], closed=False), 2.0), strength=1.25, color='#FFF6D8')
    for k in range(9):
        cicek(by, 430 + k * 28 + (k % 2) * 7, 892 + (k % 3) * 8, 6.5, petal='#FFFDF6', center='#F2C6B8', core='#F3CF6A', glow=0.0)
    L.append(by)
    # ---- duvarın ardındaki ağaçlar
    for k, (x, h, w, sd, per) in enumerate(((268, 470, 96, 1, 3.4), (818, 500, 102, 2, 3.9))):
        sv = Layer(f'a_servi{k}', (x - 90, 905 - h - 40, x + 90, 960), res=0.95, depth=0.46, edge=0.5, leak=0.55, leak_r=11, z=3)
        servi(sv, x, 905, h, w, '#738F7C', '#67836F', seed=sd, slits=0.5)
        sv.anim = (lambda x, per, ph: (lambda t: {'rot': 0.9 * math.sin(2 * math.pi * t / per + ph), 'pivot': (x, 905)}))(x, per, k * 2.1)
        L.append(sv)
    tr = Layer('a_agac', (-200, 360, 1300, 960), res=0.95, depth=0.46, edge=0.5, leak=0.55, leak_r=11, z=3)
    for (x, h, w, sd, c1, c2) in ((120, 330, 250, 3, '#88A68C', '#7A987F'), (975, 350, 262, 4, '#88A68C', '#7A987F'),
                                  (372, 230, 170, 8, '#93B094', '#86A388'), (705, 240, 176, 9, '#93B094', '#86A388')):
        agac(tr, x, 905, h, w, c1, c2, seed=sd, slits=0.42, slit_col='#DCE8E0', leafcuts=False)
    L.append(tr)
    # ---- duvar ve taç kapı
    wl = Layer('a_duvar', (-300, 400, 1400, 960), res=1.35, depth=GD, edge=0.7, leak=0.75, leak_r=12, z=4)
    wall = rect(-300, 800, 1400, 918)
    portal = P([(398, 918), (398, 538), (386, 530), (386, 512), (540, 492), (694, 512), (694, 530), (682, 538), (682, 918)], smooth=False)
    wl.paper(union(wall, portal), '#E8D9BF')
    for (hx0, hx1) in ((-300, 398), (682, 1400)):                                   # duvar harpuştası (kapı sütunlarında kesilir)
        wl.paper(rect(hx0, 792, hx1, 812, 4), '#D7C4A2', mode='mul')
    wl.paper(P([(386, 512), (540, 492), (694, 512), (694, 530), (386, 530)], smooth=False), '#D0BA96', mode='mul')
    wl.paper(rect(408, 548, 672, 918), '#DFCCAB', mode='mul')                        # kapı alınlığı paneli
    tas_derz(wl, -300, 1400, 812, 918, 74, 27, strength=0.32, skip=lambda x, y: 392 < x < 688)
    opening = arch(455, 625, 920, 598, 'pointed', spring=690)
    wl.cut(opening)
    band = op(arch(440, 640, 920, 574, 'pointed', spring=690), arch(447, 633, 920, 585, 'pointed', spring=690), 'diff')
    wl.hole(band, strength=0.95, color='#FFE2AA')
    for k in range(13):                        # kemer üstünde iğne deliği dizisi
        a = math.pi * (0.06 + 0.88 * k / 12)
        wl.hole(circle(540 - math.cos(a) * 104, 690 - math.sin(a) * 100 - 8, 2.3), strength=0.9, color='#FFE2AA')
    for x in range(404, 680, 16):              # saçak altı dişler
        wl.hole(rect(x, 534, x + 8, 541), strength=0.55, color='#FFD9A6')
    L.append(wl)
    # ---- zeminler ve yol
    grounds = [('a_z1', 0.68, 912, '#8FAF93', '#CFC3A0', 1.2), ('a_z2', 0.80, 986, '#7FA287', '#B7A985', 1.2),
               ('a_z3', 0.92, 1086, '#6C8F78', '#98896A', 1.25), ('a_z4', 1.05, 1222, '#567A64', '#786C55', 1.3)]
    for i, (nm, d, top, col, pcol, res) in enumerate(grounds):
        g = Layer(nm, (-340, top - 60, 1420, 2000), res=res, depth=d, edge=0.6, leak=0.4, leak_r=10, z=5 + i)
        rg = ridge(-340, 1420, top, (8, 4, 2), (0.007, 0.021, 0.055), (i * 1.3, i * 0.7 + 1, i * 2.1), 2000)
        g.paper(rg, col)
        g.paper(op(path_poly(top - 40, 2000), rg, 'inter'), pcol)
        # yol taşları: yassı, hafif koyu lekeler (mul)
        rng = np.random.default_rng(40 + i)
        pp = path_poly(top - 40, 2000)
        for k in range(7):
            y = rng.uniform(top + 12, top + 140)
            xc, hw = path_x(y)
            x = xc + rng.uniform(-0.5, 0.5) * hw
            sw = (16 + (y - 905) * 0.08) * rng.uniform(0.85, 1.15)
            st = op(op(blob(x, y, sw, sw * 0.38, n=7, irr=0.12, seed=k + i * 10), pp, 'inter'), rg, 'inter')
            g.paper(st, '#E4DCCB', mode='mul', alpha=0.55)
        rng = np.random.default_rng(31 + i)
        for k in range(14):
            x = rng.uniform(-300, 1380)
            xc, hw = path_x(top)
            if abs(x - xc) < hw + 30: continue
            ot(g, x, top + 4 + 6 * math.sin(x * 0.007 + i * 1.3), (18 + 14 * i) * rng.uniform(0.7, 1.2), 5, col, seed=k * 13 + i)
        L.append(g)
    g5 = Layer('a_z5', (-420, 1400, 1520, 2100), res=1.1, depth=1.25, edge=0.55, leak=0.3, z=10)
    rg5 = ridge(-420, 1520, 1500, (18, 7), (0.006, 0.02), (0.4, 1.7), 2100)
    g5.paper(rg5, '#3D5748')
    g5.paper(op(path_poly(1440, 2100), rg5, 'inter'), '#5F5B48')
    L.append(g5)
    # ---- ışık alan orta plan ot öbekleri (salınır; mana bandının üstünde)
    for k, (x, yb, h, n, d) in enumerate(((330, 935, 46, 6, 0.70), (760, 932, 50, 6, 0.70), (420, 1012, 60, 7, 0.84),
                                         (690, 1008, 64, 7, 0.84), (250, 1060, 74, 8, 0.95), (850, 1056, 78, 8, 0.95))):
        o = Layer(f'a_otm{k}', (x - 90, yb - h - 30, x + 90, yb + 12), res=1.2, depth=d, edge=0.5, leak=0.35, leak_r=7, z=8 + (k // 2) * 0.5)
        ot(o, x, yb, h, n, '#2E4236', seed=70 + k, spread=60)
        ph = k * 1.7; per = 2.2 + 0.35 * k
        o.anim = (lambda x, yb, ph, per: (lambda t: {'rot': 3.2 * math.sin(2 * math.pi * t / per + ph), 'pivot': (x, yb)}))(x, yb, ph, per)
        L.append(o)
    # ---- yolcu
    man = YolcuArka('a_yolcu', s=0.62, res=2.2, depth=1.0, z=20, leak=0.0)
    def pos(t):
        u = seg(t, 0, 8.55, lambda x: x)
        y = lerp(1052, 936, u); sc = lerp(1.0, 0.66, u)
        xc, _ = path_x(y)
        return xc - 6, y, sc
    man.setup(pos, period=0.7, raise_fn=raise_)
    man.finalize()
    L += man.layers()
    # ---- ön plan: otlar ve çiçekler (salınır)
    rng = np.random.default_rng(7)
    for k, (x0, yb, n, h) in enumerate(((60, 1950, 11, 420), (1010, 1950, 10, 440), (250, 1990, 6, 260), (840, 1990, 7, 280))):
        o = Layer(f'a_ot{k}', (x0 - 200, yb - 500, x0 + 200, yb + 30), res=0.9, depth=1.55, edge=0.45, leak=0.45, leak_r=8, z=30 + k)
        ot(o, x0, yb, h, n, '#1C2822', seed=k + 50, spread=120)
        for j in range(2):
            cx = x0 + rng.uniform(-90, 90); cy = yb - h * rng.uniform(0.55, 0.85)
            o.paper(stroke_path(P([(cx, cy), (cx + rng.uniform(-10, 10), yb)], closed=False), 3), '#1C2822')
            cicek(o, cx, cy, 20, petal='#E9E4DA', center='#C99A90', core='#C9A24A', rot=rng.uniform(0, 1), glow=0.0)
        o.pivot = (x0, yb)
        ph = rng.uniform(0, 6.28); per = rng.uniform(2.6, 3.4)
        o.anim = (lambda ph, per, pv: (lambda t: {'rot': 2.6 * math.sin(2 * math.pi * t / per + ph), 'pivot': pv}))(ph, per, (x0, yb))
        L.append(o)
    for l in L:
        if l.levels is None: l.finalize(levels=3)

    def cam(t):
        pre = max(t, 0.0) / 4.6                      # bilinçli olarak sınırsız: sahne boyunca sabit hızlı süzülme
        Z = 1.0 + 0.11 * pre; cy = 960 - 22 * pre; cx = 500 + 30 * pre
        u = min(max((t - 4.6) / 3.95, 0.0), 1.0); a = 0.3     # hızlanır, sonra kesmeye kadar sabit hızla sürer
        j = (u * u / (2 * a) if u < a else u - a / 2) / (1 - a / 2)
        Z *= (1 + 0.2 * j); cy -= 30 * j; cx -= 12 * j
        return {'cx': cx, 'cy': cy, 'Z': Z, 'k': 0.09 * pre + 0.22 * j}
    camera = Camera(cam)

    def backlight(t, cs):
        BL = bl_grad((0.20, 0.24, 0.42), (0.135, 0.155, 0.215), mid=(0.11, 0.12, 0.19), midy=0.45)
        hx, hy = screen_pt(cs, 0.3, 0.3, 540, 820)          # ufukta serin gece aydınlığı (silüetler okunsun)
        BL = bl_ellipse(BL, hx, hy, 900, 300, (0.21, 0.26, 0.44), k=1.0, power=1.4)
        g = gate_on(t); w = wave(t)
        gx, gy = screen_pt(cs, GD, GD, *GATE)
        d = np.sqrt(((motor._BXX - gx) / 600) ** 2 + ((motor._BYY - gy) / 430) ** 2)
        m = np.clip(1.15 - d, 0, 1) ** 0.7 * 0.94 * (1 - g)
        BL = BL * (1 - m[..., None])
        lx, ly = man.lantern_world(t)
        sx, sy = screen_pt(cs, 1.0, 1.0, lx, ly)
        kd = kindle(t); ra = raise_(t)
        rr = lerp(130, 290, seg(t, 1.15, 1.6)) * (1 + 0.45 * ra)
        BL = bl_ellipse(BL, sx, sy + 30, rr * 1.15, rr * 0.95, (1.0, 0.64, 0.30), k=lerp(0.5, 1.05, kd), power=1.8)
        BL = bl_radial(BL, sx, sy, 80, (1.0, 0.82, 0.55), k=lerp(0.3, 0.85, seg(t, 1.0, 1.25)) * (1 + 0.07 * math.sin(2 * math.pi * t / 2.3)), power=2.0)
        if 0 < w < 1:     # ışık dalgası yol boyunca kapıya
            wx = lerp(sx, gx, w); wy = lerp(sy, gy + 60, w)
            BL = bl_ellipse(BL, wx, wy, 260, 200, (1.0, 0.72, 0.40), k=0.75 * math.sin(math.pi * w), power=1.6)
        if w > 0:         # yol üstünde kalıcı ılık iz
            BL = bl_ellipse(BL, (sx + gx) / 2, (sy + gy) / 2 + 20, 300, 230, (1.0, 0.70, 0.40), k=0.22 * w, power=1.5)
        if g > 0:
            BL = bl_ellipse(BL, gx, gy + 20, 420 * cs[2], 330 * cs[2], (1.0, 0.80, 0.52), k=0.62 * g * (1 + 0.05 * math.sin(2 * math.pi * t / 3.1)), power=1.6)
            BL = bl_radial(BL, gx, gy - 10, 150 * cs[2], (1.0, 0.92, 0.74), k=0.2 * g, power=1.2)
        return BL.astype(np.float32)
    sc = Scene('A', T0, T1, camera, backlight, L)
    sc.bloom = (0.86, 0.32)
    sc.man = man
    return sc
