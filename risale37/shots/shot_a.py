# PLAN A (0.0–8.0): "Ey nefis! Ubudiyet, mukaddime-i mükâfat-ı lâhika değil belki netice-i nimet-i sâbıkadır."
# Fikir: Şafak. Adam önündeki seccadeye (hizmete) yürür; arkasında meyveleri çoktan verilmiş bahçe (önceki nimet).
# Kamera önce adamla önündeki seccadeyi gösterir, sonra geri çekilip sola kayarak arkadaki meyveli bahçeyi açar.
import math, numpy as np
from lib import *
from engine import Node, Camera, Shot
from scenery import *
from figure import figure

T0, T1 = 0.0, 8.0
REF = (960, 1010)
# olaylar: (t, tür, açıklama)  tür: main | group | camera
EVENTS = [
    (0.0, 'cut', 'açılış: şafak, adam yürüyor, önde seccade'),
    (1.0, 'group', 'üç kuş bahçeden kalkar (1.0, 1.15, 1.3)'),
    (3.4, 'camera', 'kamera geri çekilip sola kayar: arkadaki meyveli bahçe görünür (3.4-6.6)'),
    (4.4, 'group', 'bahçede meyveler belirir (4.4, 4.7, 5.0)'),
    (6.4, 'main', 'adam başını hafifçe arkaya, bahçeye çevirir'),
]
SFX = [(1.0, 'wing', 0.5), (3.4, 'whoosh_soft', 0.6), (4.4, 'pop_soft', 0.4), (4.7, 'pop_soft', 0.35), (5.0, 'pop_soft', 0.35)]

def cam(t):
    if t < 3.4:
        x = (t - 0) / 3.4
        return (lerp(960, 985, x), 1015, lerp(1.10, 1.15, x))
    if t < 6.6:
        k = cam_curve(t, 3.4, 3.2)
        return (lerp(985, 700, k), lerp(1015, 1045, k), lerp(1.15, 0.93, k))
    x = (t - 6.6) / 1.4
    return (lerp(700, 680, x), 1045, lerp(0.93, 0.945, x))

def sway(amp, per, ph=0.0):
    return lambda t: amp * math.sin(2 * math.pi * t / per + ph)

def build():
    L = []
    # gök
    sky = cached('a_sky4', lambda: sky_img(2900, 1600, sun=(2350, 1080), hy=0.68, halo=560, horizon_frac=0.22, top_frac=0.42))
    L.append(Node(sky, pos=(-700, -300), depth=0.15))
    # güneş henüz doğmadı: yalnız sağda ufuk parıltısı (adamın başının arkasında ışık diski olmasın)
    for i, (x, y, w, h, sp) in enumerate([(-260, 170, 360, 140, 7), (700, 60, 260, 105, 5), (1450, 260, 300, 120, 6), (2000, 120, 240, 95, 5)]):
        c = cached(f'a_cloud{i}', lambda w=w, h=h, i=i: cloud_img(w, h, seed=10 + i))
        L.append(Node(c, pos=(lambda t, x=x, y=y, sp=sp: (x + sp * t, y)), depth=0.22))
    # uzak tepeler (üç kat, hava perspektifi)
    far = cached('a_far', lambda: hill_img(3200, 700, ridge(3200, 110, [(50, 1000), (16, 300)], seed=3), 'teal', 'petrol', seed=4))
    L.append(Node(far, pos=(-900, 640), depth=0.35))
    mid = cached('a_mid', lambda: hill_img(3200, 800, ridge(3200, 90, [(44, 1200), (12, 360)], seed=5), 'emerald', 'petrol', 'leaf2', hi='mustard', seed=6, hi_amt=0.22))
    L.append(Node(mid, pos=(-900, 760), depth=0.6))
    # çayır (yolun arkası)
    meadow = cached('a_meadow', lambda: hill_img(3400, 600, [(x, 60 + 14 * math.sin(x / 300)) for x in range(0, 3401, 20)],
                                                 'emerald', 'leaf2', None, hi='mustard', seed=8, shade_depth=300, hi_amt=0.18))
    L.append(Node(meadow, pos=(-1000, 830), depth=0.85))
    # bahçe ağaçları (arkada, solda) + meyveler
    pops = [4.4, 4.7, 5.0]
    for i, (x, w, h, d) in enumerate([(-640, 470, 640, 0.9), (-170, 520, 700, 0.92), (330, 430, 600, 0.92)]):
        img, m = cached(f'a_tree{i}', lambda w=w, h=h, i=i: tree_img(w, h, seed=30 + i, n_fruit=10 + i), meta=True)
        base_y = 1010
        tr = Node(img, anchor=(w / 2, h - 6), pos=(x + w / 2, base_y), rot=sway(0.6, 3.6 + i * 0.4, i), depth=d)
        fr = cached(f'a_fruit{i % 2}', lambda i=i: fruit_img(16, base='coral' if i % 2 == 0 else 'mustard', sh='plum' if i % 2 == 0 else 'coral', seed=41 + i))
        fw, fh = fr.size
        for j, (fx, fy) in enumerate(m['fruits']):
            present = (j % 3 == 0)
            t0 = None if present else pops[(j + i) % 3]
            tr.children.append(Node(fr, anchor=(fw / 2, fh - 18), pos=(fx, fy + 12),
                                    scale=(lambda t, t0=t0: 1.0 if t0 is None else pop(t, t0, 0.15)),
                                    rot=sway(4, 2.2, j)))
        L.append(tr)
    # tek ağaç (ileride, sağda) — seccade altında
    img, m = cached('a_lonetree', lambda: tree_img(560, 800, seed=36, n_fruit=0), meta=True)
    L.append(Node(img, anchor=(280, 794), pos=(1480, 1012), rot=sway(0.5, 4.1), depth=0.95))
    # yol (perspektifli) ve öndeki koyu yamaç: mana bandı sakin
    path_img = cached('a_path', lambda: _path_img())
    L.append(Node(path_img, pos=(-1000, 1000), depth=1.0))
    slope = cached('a_slope', lambda: hill_img(3600, 1300, [(x, 92 + 6 * math.sin(x / 210)) for x in range(0, 3601, 20)], 'leaf2', 'petrol', 'deep', seed=10, shade_depth=600))
    L.append(Node(slope, pos=(-1100, 1000), depth=1.0))
    sec = cached('a_seccade', lambda: seccade_img(300, 44))
    L.append(Node(cached('a_secsh', lambda: shadow_img(150, 12)), anchor=(154, 16), pos=(1270, 1052), depth=1.0))
    L.append(Node(sec, anchor=(160, 26), pos=(1270, 1040), depth=1.0))
    # adam: yürür (soldan sağa), 6.4'te başını arkaya çevirir
    def pose(t):
        st = (t / 1.15) % 1.0
        ph = st * 2 * math.pi
        hd = 0.0
        if t > 6.4: hd = -9 * ease((t - 6.4) / 0.6) * (1 - ease((t - 7.6) / 0.5))
        return dict(step=st, sh_n=-16 * math.sin(ph), el_n=-14, sh_f=16 * math.sin(ph), el_f=-12,
                    bob=-3 * abs(math.cos(ph)), head=hd, lean=1.5)
    def manpos(t): return (780 + 34 * t, 1046)
    L.append(Node(cached('a_mansh', lambda: shadow_img(80, 10, dens=0.5)), anchor=(84, 14), pos=lambda t: (manpos(t)[0] + 6, 1048), depth=1.0))
    L.append(figure(pose, manpos, scale=0.95, depth=1.0))
    # ön plan otları ve çiçekleri (paralaks 1.25)
    rng = np.random.default_rng(5)
    for i in range(16):
        gx = -900 + i * 190 + rng.random() * 120; gy = 1180 + rng.random() * 330
        g = cached(f'a_tuft{i % 3}', lambda i=i: grass_img(70, 80, n=5, seed=170 + i, base='emerald', sh='petrol', hi='mustard'))
        L.append(Node(g, anchor=(35, 80), pos=(gx, gy), rot=sway(2.0, 2.6 + (i % 4) * 0.4, i * 1.7), depth=1.05))
    bush = cached('a_bush', lambda: _bush(900, 420))
    for i, (bx, by) in enumerate([(-700, 1830), (380, 1880), (1300, 1840)]):
        L.append(Node(bush, anchor=(450, 420), pos=(bx, by + 160), rot=sway(0.8, 3.3, i), depth=1.3))
    for i in range(14):
        gx = -800 + i * 200 + rng.random() * 80; gy = 1640 + rng.random() * 260
        g = cached(f'a_grass{i % 4}', lambda i=i: grass_img(150, 210, seed=70 + i))
        L.append(Node(g, anchor=(75, 210), pos=(gx, gy), rot=sway(2.5, 2.4 + (i % 3) * 0.5, i), depth=1.3))
    for i in range(8):
        fx = -700 + i * 330 + rng.random() * 90; fy = 1700 + rng.random() * 200
        fl = cached(f'a_flower{i % 3}', lambda i=i: flower_img(30, seed=80 + i, stem_h=140))
        L.append(Node(fl, anchor=(fl.size[0] / 2, fl.size[1]), pos=(fx, fy), rot=sway(3, 2.0 + i * 0.3, i), depth=1.35))
    # kuşlar: bahçeden kalkış
    bu = cached('a_bird_up', lambda: bird_img(70, up=True)); bd = cached('a_bird_dn', lambda: bird_img(70, up=False))
    for k, t0 in enumerate([1.0, 1.15, 1.3]):
        def bpos(t, t0=t0, k=k):
            x = max(0.0, t - t0)
            return (60 + k * 80 + 150 * x + 10 * x * x, 560 - k * 30 - 110 * x + 4 * x * x)
        def bvis(t, t0=t0): return t >= t0
        for img, ph in ((bu, 0), (bd, 1)):
            L.append(Node(img, anchor=(img.size[0] / 2, img.size[1] / 2), pos=bpos, depth=0.85,
                          scale=(lambda t, t0=t0: 0.9 * ease_out((t - t0) / 0.3)),
                          visible=(lambda t, t0=t0, ph=ph: t >= t0 and int((t - t0) / 0.12 + ph) % 2 == 0)))
    return Shot(T0, T1, Camera(cam, ref=REF), L)

def _bush(w, h):
    s = Sheet(w, h)
    rng = np.random.default_rng(3)
    for j in range(9):
        bx = w * (0.12 + 0.76 * rng.random()); by = h * (0.45 + 0.4 * rng.random()); r = h * (0.25 + 0.2 * rng.random())
        s.shape(ellipse(bx, by, r * 1.2, r), 'leaf2' if j % 2 else 'emerald', sh='petrol', sh2='deep', hi='mustard', seed=200 + j, tk=dict(r=r * 0.5), hi_amt=0.3)
    return s.img()

def _path_img():
    s = Sheet(3400, 130)
    pts = [(0, 34), (3400, 34), (3400, 74), (0, 74)]
    s.shape(poly(pts), 'sand', tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (0, 0), (0, A.shape[0])) * 0.6 + 0.4,
            sh='peach', hi='cream', seed=12, sh_rng=(0.3, 0.8))
    return s.img()

def _butterfly():
    s = Sheet(60, 50)
    s.shape(ellipse(18, 20, 14, 12), 'mustard', sh='coral', seed=90, tk=dict(r=5))
    s.shape(ellipse(42, 20, 14, 12), 'mustard', sh='coral', seed=91, tk=dict(r=5))
    s.shape(ellipse(20, 34, 9, 8), 'coral', tone=None)
    s.shape(ellipse(40, 34, 9, 8), 'coral', tone=None)
    s.shape(ellipse(30, 26, 3, 12), 'deep', tone=None)
    return s.img()
