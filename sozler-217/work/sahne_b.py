# Sahne B (8,55–13,60): "Kabir ise zulümatlı bir kuyu ağzı değil, nuraniyetli âlemlerin kapısıdır."
# Alacakaranlık; serviler arasında sessiz bir kabristan. Yerde karanlık, yuvarlak bir kuyu ağzı (zulümat).
# 10,40 "değil": kuyu ağzının taş halkası ayağa kalkar, kemerli bir kapıya dönüşür; kanat aralıklarından ışık sızar.
# 12,30 kanatlar açılır: ardında katman katman, aydınlık, geniş bahçeler görünür (kademeli); kamera kapıya iter.
# Dayanak: "Kabir, cennet bahçelerinden bir bahçe ya da cehennem çukurlarından bir çukurdur." (Tirmizî, Kıyâme 26)
# — mü'min için kabrin açıldığı yer genel, uzak ve sade gösterilir: ışık, bahçe, ırmak; figür yok.
import math, numpy as np, skia, cv2
import motor
from motor import *
from kagit import *

T0, T1 = 8.55, 13.60
DOOR_C = (540.0, 805.0)                     # kapı açıklığı merkezi (tasarım)
BASE_Y = 1010.0                             # kapının ve kuyunun zemin çizgisi
WELL = (540.0, 992.0, 205.0, 50.0)          # kuyu ağzı: merkez, yarıçaplar
OPEN = (408.0, 672.0, 1010.0, 590.0, 730.0)  # açıklık: x0, x1, taban, tepe, kemer başlangıcı

def morph(t): return seg(t, 10.40, 11.08)          # kuyu → kapı
def seam(t): return seg(t, 10.70, 11.30)           # kanat aralıklarında ışık
def opening(t): return seg(t, 12.30, 13.05, lambda x: ease_io(x, 0.3))   # kanatlar açılır
STEPS = (12.42, 12.80, 13.18)                      # öte âlemin katmanları (kademeli)
def step(t, i): return seg(t, STEPS[i], STEPS[i] + 0.42)

def door_open_path(grow=0.0):
    x0, x1, yb, yt, sp = OPEN
    return arch(x0 - grow, x1 + grow, yb + grow, yt - grow, 'pointed', spring=sp)

def build():
    L = []
    # ---- gök: alacakaranlık, ince bulut bantları, birkaç iğne deliği yıldız
    sky = Layer('b_gok', (-300, -300, 1400, 1150), res=0.7, depth=0.10, edge=0.35, leak=0.0, tex_amp=0.07, fib_amp=0.05, z=0)
    sky.paper(rect(-300, -300, 1400, 1150), '#D9E2F2')
    bulut_bandi(sky, -300, 1400, 250, 26, '#C8D4EC', scallop=84, top=-300, seed=21)
    bulut_bandi(sky, -300, 1400, 90, 22, '#BECDE9', scallop=66, top=-300, seed=22)
    rng = np.random.default_rng(5)
    for k in range(16):
        x = rng.uniform(-200, 1300); y = rng.uniform(-200, 380)
        sky.hole(circle(x, y, rng.uniform(1.3, 2.2)), strength=rng.uniform(0.55, 0.9), color='#E8EEFF')
    L.append(sky)
    cl = Layer('b_bulut', (-700, 300, 1700, 760), res=0.75, depth=0.14, edge=0.7, leak=0.3, leak_r=8, leak_col='#C9D3EA', z=1)
    for (x, y, w, h, sd) in ((170, 560, 380, 92, 31), (905, 470, 350, 84, 32), (1400, 620, 320, 78, 33), (-330, 430, 300, 72, 34),
                             (-560, 610, 260, 66, 35), (560, 380, 240, 60, 36), (1250, 330, 280, 64, 37)):
        bulut(cl, x, y, w, h, '#7D89A9', seed=sd)
    cl.anim = lambda t: {'tx': -21.0 * (t - T0)}
    L.append(cl)
    cl2 = Layer('b_bulut2', (-700, 600, 1700, 800), res=0.75, depth=0.2, edge=0.6, leak=0.25, leak_r=8, leak_col='#C9D3EA', z=1.5)
    for (x, y, w, h, sd) in ((-260, 716, 520, 30, 41), (420, 690, 460, 26, 42), (1040, 724, 560, 32, 43), (1560, 700, 400, 26, 44)):
        bulut(cl2, x, y, w, h, '#A3AECA', seed=sd)
    cl2.anim = lambda t: {'tx': -9.0 * (t - T0)}
    L.append(cl2)
    # ---- uzak tepeler
    h1 = Layer('b_tepe', (-400, 640, 1500, 1150), res=0.75, depth=0.30, edge=0.4, leak=0.25, leak_r=10, z=2)
    h1.paper(ridge(-400, 1500, 786, (22, 9, 4), (0.004, 0.013, 0.03), (2.2, 0.4, 1.7), 1150), '#B4C6D6')
    h1.paper(ridge(-400, 1500, 818, (14, 6), (0.006, 0.02), (0.6, 2.4), 1150), '#A6BACB', mode='mul')
    L.append(h1)
    # ---- arka servi sırası (uzak, tek katman)
    sr = Layer('b_servi_arka', (-400, 830, 1500, 900), res=0.85, depth=0.5, edge=0.5, leak=0.45, leak_r=10, z=3.2)
    sr.paper(ridge(-400, 1500, 868, (5, 3), (0.012, 0.04), (0.3, 1.1), 900), '#8CA3A4')
    L.append(sr)
    for i, (x, h, w, sd) in enumerate(((-150, 380, 80, 1), (-40, 300, 66, 2), (150, 330, 72, 3), (300, 250, 58, 4), (420, 280, 60, 5),
                                       (660, 270, 60, 6), (770, 300, 66, 7), (930, 360, 78, 8), (1060, 290, 64, 9), (1220, 350, 74, 10))):
        sa = Layer(f'b_servi_arka{i}', (x - w * 0.75, 880 - h - 24, x + w * 0.75, 892), res=0.85, depth=0.5, edge=0.5, leak=0.45, leak_r=10, z=3.1)
        servi(sa, x, 884, h + 4, w, '#819A9C', '#768F92', seed=sd, slits=0.0)
        ph = 0.9 * i + 0.4; per = 3.0 + 0.37 * (i % 4)
        sa.anim = (lambda ph, per, pv: (lambda t: {'rot': 2.1 * math.sin(2 * math.pi * t / per + ph), 'pivot': pv}))(ph, per, (x, 884))
        L.append(sa)
    # alçak sis şeridi: arka servilerin diplerinde, yavaşça sürüklenir (soluk, ince; korku sisi değil, akşam buğusu)
    ms = Layer('b_sis', (-700, 830, 1700, 912), res=0.75, depth=0.7, edge=0.4, leak=0.0, tex_amp=0.04, z=4.5)
    rng = np.random.default_rng(17)
    for (x0m, x1m, ym, sd) in ((-700, 300, 878, 1), (380, 1100, 872, 2), (1180, 1700, 880, 3)):
        p = rect(x0m, ym, x1m, 910, 8)
        x = x0m + 20
        while x < x1m - 20:
            p = op(p, circle(x, ym + rng.uniform(-2, 4), rng.uniform(10, 17)), 'union'); x += rng.uniform(20, 32)
        ms.paper(p, '#B7C1D6', alpha=0.5)
    ms.anim = lambda t: {'tx': -15.0 * (t - T0)}
    L.append(ms)
    # ---- arka zemin: kabristan (sade şahideler)
    z1 = Layer('b_z1', (-400, 820, 1500, 1200), res=1.0, depth=0.62, edge=0.55, leak=0.35, leak_r=10, z=4)
    rg1 = ridge(-400, 1500, 872, (6, 3), (0.008, 0.03), (1.1, 0.2), 1200)
    z1.paper(rg1, '#8AA493')
    stones = ((92, 872, 26, 64, -3), (148, 876, 22, 50, 4), (236, 870, 24, 58, -2), (318, 875, 20, 44, 6),
              (770, 874, 22, 52, -4), (846, 870, 26, 62, 2), (930, 876, 20, 46, -6), (1000, 871, 24, 56, 3))
    for (x, yb, w, h, rot) in stones:
        st = P([(x - w / 2, yb + 4), (x - w / 2, yb - h + w * 0.45), (x - w * 0.3, yb - h + w * 0.12), (x, yb - h),
                (x + w * 0.3, yb - h + w * 0.12), (x + w / 2, yb - h + w * 0.45), (x + w / 2, yb + 4)], tension=0.7)
        st = xform(st, skia.Matrix.RotateDeg(rot, (x, yb)))
        z1.paper(st, '#C9C4BC')
        z1.paper(rect(x - w * 0.62, yb - 4, x + w * 0.62, yb + 6, 2), '#A9A39A')
    rng = np.random.default_rng(12)
    for k in range(16):
        x = rng.uniform(-380, 1480); ot(z1, x, 874 + 4 * math.sin(x * 0.01), 20 * rng.uniform(0.7, 1.2), 4, '#8AA493', seed=k + 70)
    L.append(z1)
    # ---- ön servi ağaçları: ayrı katmanlar, kökten salınır
    for k, (x, h, w, d, sd, c1, c2) in enumerate(((60, 640, 132, 1.15, 11, '#6F887C', '#637C70'),
                                                   (1010, 680, 140, 1.15, 12, '#6F887C', '#637C70'),
                                                   (222, 470, 98, 1.0, 13, '#7D958A', '#71897E'),
                                                   (862, 500, 104, 1.0, 14, '#7D958A', '#71897E'))):
        by = 1000 if k < 2 else 920
        sv = Layer(f'b_servi{k}', (x - w * 0.7, by - h - 20, x + w * 0.7, by + 10), res=1.05, depth=d, edge=0.55, leak=0.5,
                   leak_r=11, z=5 + (0 if k >= 2 else 2))
        servi(sv, x, by, h, w, c1, c2, seed=sd, slits=0.36, slit_col='#DCE6EE')
        ph = k * 1.7; per = 3.4 + 0.25 * k
        sv.anim = (lambda ph, per, pv: (lambda t: {'rot': 2.4 * math.sin(2 * math.pi * t / per + ph), 'pivot': pv}))(ph, per, (x, by))
        L.append(sv)
    # ---- orta zemin: kuyunun bulunduğu düzlem
    z2 = Layer('b_z2', (-500, 880, 1600, 2150), res=1.0, depth=0.95, edge=0.6, leak=0.35, leak_r=10, z=6)
    rg2 = ridge(-500, 1600, 902, (7, 3, 1.5), (0.006, 0.019, 0.05), (0.9, 2.2, 0.4), 2150)
    z2.paper(rg2, '#6E8C7B')
    z2.paper(ridge(-500, 1600, 1060, (10, 4), (0.005, 0.017), (2.0, 0.6), 2150), '#E8E4E0', mode='mul', alpha=0.55)
    rng = np.random.default_rng(14)
    for k in range(22):
        x = rng.uniform(-480, 1580)
        if abs(x - 540) < 230: continue
        ot(z2, x, 904 + 6 * math.sin(x * 0.006), 26 * rng.uniform(0.7, 1.25), 5, '#6E8C7B', seed=k * 7 + 3)
    for (x, yb, w, h, rot) in ((150, 950, 30, 86, -3), (240, 941, 24, 62, 5), (322, 934, 19, 46, -2),
                               (760, 936, 20, 50, 6), (850, 944, 28, 76, 3), (944, 953, 32, 90, -4)):
        st = P([(x - w / 2, yb + 5), (x - w / 2, yb - h + w * 0.45), (x - w * 0.3, yb - h + w * 0.12), (x, yb - h),
                (x + w * 0.3, yb - h + w * 0.12), (x + w / 2, yb - h + w * 0.45), (x + w / 2, yb + 5)], tension=0.7)
        z2.paper(xform(st, skia.Matrix.RotateDeg(rot, (x, yb))), '#DAD5CC')
        z2.paper(rect(x - w * 0.64, yb - 3, x + w * 0.64, yb + 7, 2), '#B3ADA3')
    L.append(z2)

    # ---- kuyu ağzı (yerde, yassı): taş halka + karanlık iç
    cx, cy, rx, ry = WELL
    wl = Layer('b_kuyu', (cx - rx - 30, cy - ry - 30, cx + rx + 30, cy + ry + 50), res=1.7, depth=0.97, edge=0.6, leak=0.3,
               leak_r=8, leak_col='#CBD6E6', z=8)
    outer = union(oval(cx, cy, rx, ry), rect(cx - rx, cy, cx + rx, cy + 16), oval(cx, cy + 16, rx, ry))
    wl.paper(outer, '#A79F96')                                                     # halkanın ön yüzü (kalınlık)
    wl.paper(op(rect(cx - rx - 2, cy, cx + rx + 2, cy + ry + 20), oval(cx, cy, rx, ry), 'diff'), '#8A8279', mode='mul')
    wl.paper(oval(cx, cy, rx, ry), '#BDB4AA')                                       # halkanın üstü
    for k in range(18):                                                             # taş derzleri (ince ışık)
        a = 2 * math.pi * k / 18 + 0.1
        x0, y0 = cx + math.cos(a) * (rx - 30) , cy + math.sin(a) * (ry - 8)
        x1, y1 = cx + math.cos(a) * (rx - 2), cy + math.sin(a) * (ry - 1)
        wl.hole(stroke_path(P([(x0, y0), (x1, y1)], closed=False), 1.1), strength=0.28, color='#DDE4F0')
    for k in range(9):                                                              # ön yüz derzleri
        x = cx - rx + 18 + k * (2 * rx - 36) / 8
        yb = cy + ry * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2))
        wl.hole(rect(x - 0.6, yb + 3, x + 0.6, yb + 14), strength=0.25, color='#DDE4F0')
    inner = oval(cx, cy + 1, rx - 30, ry - 9)
    wl.paper(inner, '#0D0B11')                                                       # zulümat
    wl.paper(op(inner, oval(cx, cy + 9, rx - 34, ry - 13), 'diff'), '#3B3640', alpha=0.9)   # karşı iç duvar
    wl.paper(op(oval(cx, cy + 10, rx - 34, ry - 13), oval(cx, cy + 16, rx - 40, ry - 15), 'diff'), '#1E1B22', alpha=0.8)
    wl.pivot = (cx, cy + ry + 16)
    def well_anim(t):
        m = morph(t)
        return {'sy': 1 + 2.2 * m, 'sx': 1 - 0.18 * m, 'pivot': (cx, cy + ry + 16)}
    wl.anim = well_anim
    wl.alpha_fn = lambda t: 1 - seg(t, 10.48, 10.86)
    L.append(wl)

    # ---- kapı grubu: görünmez kök, ayağa kalkar (yassı halkadan dik kemere)
    root = Layer('b_kapi_kok', (0, 0, 2, 2), res=1.0, depth=0.97, z=9)
    root.finalize(levels=1); root.alpha_fn = lambda t: 0.0
    def root_anim(t):
        m = morph(t)
        sy = lerp(0.1, 1.0, m) + 0.035 * math.sin(math.pi * seg(t, 10.9, 11.3, lambda x: x)) * (m >= 1)
        return {'sy': sy, 'sx': lerp(1.1, 1.0, m), 'pivot': (540.0, BASE_Y)}
    root.anim = root_anim
    L.append(root)
    door_alpha = lambda t: seg(t, 10.42, 10.66)
    x0, x1, yb, yt, sp = OPEN
    # öte âlem: temel ışık + üç katman (aynı düzlemde, açıklığa kırpılmış; kenar payı çerçevenin altında kalır)
    clip = door_open_path(10)
    def otesi(name, zz, res=2.2):
        o = Layer(name, (x0 - 14, yt - 14, x1 + 14, yb + 14), res=res, depth=0.97, edge=0.35, leak=0.0, tex_amp=0.03, fib_amp=0.02, z=zz)
        o.parent = root; return o
    o0 = otesi('b_o0', 10)
    o0.tex_amp = 0.012; o0.fib_amp = 0.012
    def g0(yy, xx):
        u = np.clip((yy - 560) / 270, 0, 1)[..., None]
        return mix(hexc('#F4D9AA'), hexc('#FBEFD6'), u)
    o0.paper(clip, '#FFF6E6', grad=g0)
    o0.alpha_fn = lambda t: door_alpha(t)
    L.append(o0)
    o1 = otesi('b_o1', 11)          # uzak: katman katman solgun tepeler
    o1.paper(op(ridge(x0 - 14, x1 + 14, 748, (12, 5), (0.022, 0.06), (0.5, 1.6), yb + 14, step=3), clip, 'inter'), '#EBD8C0')
    o1.paper(op(ridge(x0 - 14, x1 + 14, 778, (8, 3), (0.03, 0.08), (2.2, 0.3), yb + 14, step=3), clip, 'inter'), '#F3EBCD')
    o1.paper(op(ridge(x0 - 14, x1 + 14, 798, (5, 2), (0.04, 0.1), (1.0, 2.0), yb + 14, step=3), clip, 'inter'), '#EEE8C6', mode='mul')
    o1.alpha_fn = lambda t: door_alpha(t) * step(t, 0)
    o1.anim = lambda t: {'ty': 8 * (1 - step(t, 0)), 's': 1 + 0.012 * seg(t, 12.3, 14.2), 'pivot': (540.0, 900.0)}
    L.append(o1)
    o2 = otesi('b_o2', 12)          # orta-uzak: bahçe ağaçları (küçük, uzakta)
    o2.paper(op(ridge(x0 - 14, x1 + 14, 822, (3, 1.5), (0.04, 0.1), (1.4, 0.2), yb + 14, step=3), clip, 'inter'), '#DFE8B2')
    for (x, h, w, sd) in ((420, 58, 42, 51), (462, 72, 52, 52), (506, 62, 46, 53), (580, 84, 60, 54), (626, 64, 46, 55),
                          (664, 74, 54, 56), (542, 52, 38, 57)):
        agac(o2, x, 826, h, w, '#D2E4A6', '#C6DA98', seed=sd, trunk='#C9B990', slits=1.05, slit_col='#FFFBEA', lobes=5, leafcuts=False)
    o2.cut(op(rect(x0 - 40, yt - 40, x1 + 40, yb + 40), clip, 'diff'))
    o2.alpha_fn = lambda t: door_alpha(t) * step(t, 1)
    o2.anim = lambda t: {'ty': 8 * (1 - step(t, 1)), 's': 1 + 0.025 * seg(t, 12.3, 14.2), 'pivot': (540.0, 940.0)}
    L.append(o2)
    o3 = otesi('b_o3', 13)          # yakın: çayır; uzaktan gelip genişleyen ırmak (ışık), birkaç çiçek
    o3.paper(op(ridge(x0 - 14, x1 + 14, 838, (2.5, 1.2), (0.04, 0.1), (0.3, 1.9), yb + 14, step=3), clip, 'inter'), '#CADDA0')
    # ırmak: uzaktan ince gelip kıvrılarak genişler
    cl_ = [(552, 838), (560, 852), (556, 868), (536, 886), (518, 906), (514, 930), (530, 954), (560, 978), (572, 1000), (566, 1022)]
    wd_ = [1.5, 3, 5, 8, 11, 14, 18, 23, 28, 32]
    left_ = [(x - w, y) for (x, y), w in zip(cl_, wd_)]; right_ = [(x + w, y) for (x, y), w in zip(cl_, wd_)]
    river = P(left_ + right_[::-1], tension=0.8)
    o3.paper(op(stroke_path(P(left_, closed=False), 3.2), clip, 'inter'), '#B9C98A')          # kıyı
    o3.paper(op(stroke_path(P(right_, closed=False), 3.2), clip, 'inter'), '#B9C98A')
    o3.hole(op(river, clip, 'inter'), strength=0.96, color='#D6EEF4')
    for (xa_, ya_, xb_, yb_) in ((516, 924, 530, 918), (528, 958, 548, 952), (556, 990, 578, 984), (544, 882, 552, 878)):
        o3.paper(op(stroke_path(P([(xa_, ya_), (xb_, yb_)], closed=False), 1.3), river, 'inter'), '#BCD6DA', mode='mul')
    for (x, y, r_) in ((430, 950, 6.5), (448, 986, 7.5), (650, 944, 6.5), (636, 990, 7.5), (466, 902, 4.5), (622, 900, 4.5)):
        cicek(o3, x, y, r_, petal='#FFFDF6', center='#F2C6B8', core='#F3CF6A', glow=0.0)
    o3.cut(op(rect(x0 - 40, yt - 40, x1 + 40, yb + 40), clip, 'diff'))
    o3.alpha_fn = lambda t: door_alpha(t) * step(t, 2)
    o3.anim = lambda t: {'ty': 8 * (1 - step(t, 2)), 's': 1 + 0.045 * seg(t, 12.3, 14.2), 'pivot': (540.0, 1000.0)}
    L.append(o3)
    # kanatlar: koyu ahşap, oyma panellerde ince ışık aralıkları; menteşeden içeri açılır
    mid_x = (x0 + x1) / 2
    def kanat(name, xa, xb, hinge, sgn, zz):
        k = Layer(name, (xa - 6, yt - 8, xb + 6, yb + 4), res=2.0, depth=0.97, edge=0.5, leak=0.0, tex_amp=0.06, fib_amp=0.04, z=zz)
        half = op(door_open_path(0), rect(xa, yt - 20, xb, yb + 10), 'inter')
        k.paper(half, '#5C4536')
        inset = op(arch(x0 + 16, x1 - 16, yb - 22, yt + 22, 'pointed', spring=sp + 6), rect(xa + 10, yt, xb - 10, yb), 'inter')
        k.paper(inset, '#4A3A30', mode='mul')
        k.hole(op(stroke_path(inset, 1.4), half, 'inter'), strength=0.42, color='#FFD8A0')
        # kafes (meşebek) delikleri: üst bölümde küçük baklavalar
        cxp = (xa + xb) / 2
        for r_ in range(5):
            for c_ in range(-2, 3):
                x_ = cxp + c_ * 15 + (7.5 if r_ % 2 else 0); y_ = 672 + r_ * 15
                d = op(P([(x_, y_ - 4.6), (x_ + 4.6, y_), (x_, y_ + 4.6), (x_ - 4.6, y_)], smooth=False), inset, 'inter')
                k.hole(d, strength=0.7, color='#FFD8A0')
        knock = stroke_path(circle(xb - 14 if sgn < 0 else xa + 14, 860, 7), 1.8)
        k.paper(knock, '#7B6347')
        # ortadaki birleşme aralığı
        edge_x = xb if sgn < 0 else xa
        k.hole(op(rect(edge_x - 1.2, yt, edge_x + 1.2, yb), half, 'inter'), strength=0.9, color='#FFE2B0')
        k.parent = root
        def an(t, hinge=hinge):
            o = opening(t)
            return {'sx': 1 - 0.9 * o, 'pivot': (hinge, BASE_Y)}
        k.anim = an
        k.alpha_fn = lambda t: door_alpha(t)
        return k
    L.append(kanat('b_kanat_l', x0, mid_x, x0, -1, 14))
    L.append(kanat('b_kanat_r', mid_x, x1, x1, 1, 14))
    # taş çerçeve (taç kapı), yassıyken kuyunun taş halkasıyla aynı tonda
    fr = Layer('b_cerceve', (330, 470, 750, 1034), res=2.0, depth=0.97, edge=0.7, leak=0.55, leak_r=11, leak_col='#FFD9A6', z=16)
    body = rect(354, 512, 726, 1008)
    fr.paper(body, '#E2D6C2')
    fr.paper(rect(344, 494, 736, 516, 3), '#D3C2A4')                                 # saçak
    fr.paper(rect(350, 486, 730, 498, 2), '#DCCCAE')
    fr.paper(rect(370, 528, 710, 1008), '#DACBB0', mode='mul')                       # iç çerçeve paneli
    fr.paper(rect(346, 1000, 734, 1026, 3), '#CDBDA0')                               # eşik taşı
    fr.paper(P([(526, yt - 30), (554, yt - 30), (548, yt - 4), (532, yt - 4)], smooth=False), '#CDBB9E', mode='mul')   # kilit taşı
    fr.cut(door_open_path(0))
    band = op(arch(x0 - 18, x1 + 18, yb, yt - 22, 'pointed', spring=sp), arch(x0 - 10, x1 + 10, yb, yt - 12, 'pointed', spring=sp), 'diff')
    fr.hole(band, strength=0.8, color='#FFE0AA')
    for k in range(15):                                                               # kemer üstü iğne delikleri
        if 6 <= k <= 8: continue
        a = math.pi * (0.06 + 0.88 * k / 14)
        fr.hole(circle(540 - math.cos(a) * 158, sp - math.sin(a) * 164 + 4, 2.3), strength=0.85, color='#FFE0AA')
    for x in range(352, 730, 16):                                                     # saçak altı dişler
        fr.hole(rect(x, 518, x + 8, 525), strength=0.5, color='#FFD9A6')
    for (cx_, cy_) in ((392, 556), (688, 556)):                                       # köşe rozetleri (geometrik)
        for j in range(8):
            fr.hole(xform(rect(cx_ - 1.6, cy_ - 8, cx_ + 1.6, cy_ + 8), skia.Matrix.RotateDeg(22.5 * j, (cx_, cy_))), strength=0.6, color='#FFE0AA')
    fr.parent = root
    fr.alpha_fn = lambda t: door_alpha(t)
    L.append(fr)

    # ---- ön plan: koyu otlar (salınır)
    rng = np.random.default_rng(9)
    for k, (x0g, yg, n, h) in enumerate(((40, 1960, 12, 400), (1040, 1960, 11, 420), (300, 2000, 6, 230), (800, 2000, 7, 250))):
        o = Layer(f'b_ot{k}', (x0g - 210, yg - 480, x0g + 210, yg + 30), res=0.9, depth=1.5, edge=0.45, leak=0.4, leak_r=8, z=30 + k)
        ot(o, x0g, yg, h, n, '#1B2622', seed=k + 90, spread=130)
        ph = rng.uniform(0, 6.28); per = rng.uniform(2.6, 3.3)
        o.anim = (lambda ph, per, pv: (lambda t: {'rot': 3.0 * math.sin(2 * math.pi * t / per + ph), 'pivot': pv}))(ph, per, (x0g, yg))
        L.append(o)
    import zlib
    for l in L: l.seed = zlib.crc32(l.name.encode()) % 100000       # süreçten bağımsız, sabit doku
    for l in L:
        if l.levels is None: l.finalize(levels=3)
    for ly, sg0 in ((o0, 22.0), (o1, 22.0)):              # yakın planda benek görünmesin: kaplamaya göre normalize yumuşatma
        for lv_i, lv in enumerate(ly.levels):
            sg = max(0.8, sg0 / 2 ** lv_i)
            a_ = lv[..., 3].astype(np.float32) / 255.0
            rgb = lv[..., :3].astype(np.float32)
            num = cv2.GaussianBlur(rgb, (0, 0), sg); den = cv2.GaussianBlur(a_, (0, 0), sg)[..., None]
            rgb = np.where(den > 1e-3, num / np.maximum(den, 1e-3), 0) * a_[..., None]
            lv[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)

    def cam(t):
        a = seg(t, T0, 12.30, lambda x: x)
        u = seg(t, T0, T1, lambda x: x)
        Z = 1.0 + 0.04 * a; cx = 690 - 170 * u; cy = 945 + 60 * u      # yanal kayış + hafif iniş (yukarı değil)
        j = ease_io((t - 12.30) / 1.85) if t > 12.30 else 0.0
        Z *= 1 + 0.6 * j
        return {'cx': cx, 'cy': cy, 'Z': Z, 'k': 0.06 * a + 0.24 * j}      # derinlik farkı: itmede katmanlar ayrışır (paralaks)
    camera = Camera(cam)

    def backlight(t, cs):
        # alacakaranlık: ufukta aydınlık bir şerit (siluetler ona karşı okunur), zemin hızla kararır; ufuk çizgisine bağlı
        cx_, cy_, Z_, k_ = cs
        So = Z_ * (1 + k_ * 0.5)
        Yd = (H / 2 + (cy_ - H / 2) * 0.5) + (motor._BYY - H / 2) / So
        pts = [(-400, (0.21, 0.26, 0.50)), (300, (0.26, 0.30, 0.55)), (560, (0.36, 0.36, 0.57)), (800, (0.52, 0.45, 0.58)),
               (870, (0.48, 0.41, 0.52)), (930, (0.23, 0.23, 0.30)), (1040, (0.13, 0.14, 0.19)), (1400, (0.095, 0.105, 0.145)),
               (2400, (0.08, 0.09, 0.12))]
        BL = np.zeros(Yd.shape + (3,), np.float32)
        for c_ in range(3):
            BL[..., c_] = np.interp(Yd, [p[0] for p in pts], [p[1][c_] for p in pts])
        # batı ufkunda solgun sıcaklık (sol alçak; yukarıdan değil)
        hx, hy = screen_pt(cs, 0.30, 0.30, -40, 800)
        BL = bl_ellipse(BL, hx, hy, 760, 300, (0.34, 0.22, 0.20), k=1.0, power=1.4)
        # kuyunun çevresi: soğuk, hafif loş
        wx, wy = screen_pt(cs, 0.97, 0.97, 540, 992)
        m = morph(t)
        S = cs[2] * (1 + cs[3] * 0.97)
        d = np.sqrt(((motor._BXX - wx) / (300 * S)) ** 2 + ((motor._BYY - wy) / (170 * S)) ** 2)
        BL = BL * (1 - (np.clip(1 - d, 0, 1) ** 1.2 * 0.35 * (1 - m))[..., None])
        # kapının ardındaki ışık
        dx, dy = screen_pt(cs, 0.97, 0.97, *DOOR_C)
        s = seam(t); o = opening(t)
        br = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
        if s > 0:
            BL = bl_ellipse(BL, dx, dy + 40 * S, 300 * S, 330 * S, (1.0, 0.76, 0.48), k=0.55 * s * br * (1 - 0.75 * o), power=1.5)
            BL = bl_ellipse(BL, dx, wy + 30 * S, 380 * S, 90 * S, (1.0, 0.72, 0.45), k=0.16 * s * br, power=1.3)  # eşik önüne sızan
        if o > 0:
            # açıklığın kendisi: ekrana izdüşen kemer biçimli ışık (yumuşak kenarlı), çevreye yalnız hafif taşma
            M = motor.M_view(cs, 0.97, 0.97) @ M_world(root, t)
            m4 = np.diag([0.25, 0.25, 1.0]) @ M
            sk = skia.Matrix.MakeAll(m4[0, 0], m4[0, 1], m4[0, 2], m4[1, 0], m4[1, 1], m4[1, 2], 0, 0, 1)
            surf = skia.Surface(motor.BW, motor.BH); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
            c.concat(sk); c.drawPath(door_open_path(-4), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
            mk = surf.toarray()[..., 3].astype(np.float32) / 255.0
            mk = cv2.GaussianBlur(mk, (0, 0), 2.2 * S)
            yy = np.clip((motor._BYY - (dy - 200 * S)) / (420 * S), 0, 1)
            col = mix((1.0, 0.86, 0.66), (1.0, 0.80, 0.56), yy[..., None])
            BL = BL * (1 - (mk * o * 0.6)[..., None]) + (mk * 0.74 * o * br)[..., None] * col   # açıklıkta gök ışığı değil, öte âlemin ışığı
            BL = bl_ellipse(BL, dx, dy + 30 * S, 230 * S, 330 * S, (1.0, 0.80, 0.55), k=0.10 * o, power=1.6)
            g_ = seg(t, 12.35, 13.9)
            BL = bl_ellipse(BL, dx, wy + 30 * S, lerp(220, 560, g_) * S, lerp(50, 130, g_) * S, (1.0, 0.80, 0.56), k=0.2 * o, power=1.5)
        return BL.astype(np.float32)
    sc = Scene('B', T0, T1, camera, backlight, L)
    sc.bloom = (0.86, 0.32)
    return sc
