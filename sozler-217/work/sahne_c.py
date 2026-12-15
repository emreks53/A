# Sahne C (13,60–19,10): "Dünya ise bütün şaşaasıyla âhirete nisbeten bir zindan hükmündedir."
# Akşam; görkemli, yaldızlı, ışıklı bir şehir (köşkler, külahlı kuleler, saray, köprü, kayıklar; cami silueti yok).
# 14,90 / 15,30 / 15,70 pencereler üç dalgada yanar (şaşaa). 16,40 kamera geri çekilir: şehrin yaldızlı, süslü ama dar
# bir kutunun içinde durduğu, dışında çok daha geniş, yumuşak ve aydınlık bir ufuk olduğu görünür ("âhirete nisbeten").
# 17,80 süslü, yaldızlı parmaklıklar kademeli iner ("zindan"): çirkin ya da karanlık değil; güzel ama dar.
import math, numpy as np, skia, cv2
import motor
from motor import *
from kagit import *

T0, T1 = 13.60, 19.10
IX0, IY0, IX1, IY1 = 242.0, 330.0, 838.0, 1002.0      # kutunun iç açıklığı (tasarım)
WATER = 884.0

def wave(t, i): return seg(t, (14.90, 15.30, 15.70)[i], (14.90, 15.30, 15.70)[i] + 0.38)
def pull(t): return ease_io((t - 16.40) / 3.1, 0.34) if t > 16.40 else 0.0
BAR_KEYS = ((17.80, 18.06, 0.0, 0.36), (18.22, 18.48, 0.36, 0.70), (18.64, 18.92, 0.70, 1.0))
def bars_f(t):
    f = 0.0
    for (a, b, f0, f1) in BAR_KEYS:
        if t >= a:
            u = seg(t, a, b)
            st = lerp(f0, f1, u)
            if f1 < 1.0 and t > b:                 # kısa yerine oturma (hafif)
                st = f1 + 0.012 * math.sin(math.pi * min(1.0, (t - b) / 0.12))
            f = st
    return min(1.0, f)

def kule(lay, x, w, ytop, ybase, roof_h, wall, roof, seed=0):
    """Külahlı kule: gövde + konik külah + alem gibi küçük top (simge değil, mimari bitiş)."""
    lay.paper(rect(x - w / 2, ytop, x + w / 2, ybase), wall)
    lay.paper(rect(x - w / 2 - 4, ytop - 6, x + w / 2 + 4, ytop + 2, 1.5), wall)
    cone = P([(x - w / 2 - 6, ytop - 4), (x - w * 0.22, ytop - roof_h * 0.55), (x, ytop - roof_h), (x + w * 0.22, ytop - roof_h * 0.55),
              (x + w / 2 + 6, ytop - 4)], tension=0.55)
    lay.paper(cone, roof)
    lay.paper(circle(x, ytop - roof_h - 3, 2.6), roof)
    return cone

def build():
    L = []
    # ================= DIŞ: geniş, yumuşak, aydınlık ufuk (uzak katmanlar) =================
    og = Layer('c_dis_gok', (-900, -1100, 2000, 1250), res=0.5, depth=0.35, zpar=0.25, edge=0.3, leak=0.0, tex_amp=0.02, fib_amp=0.03, z=0)
    og.paper(rect(-900, -1100, 2000, 1250), '#FBF4E6', grad=lambda yy, xx: mix(hexc('#E3ECF6'), hexc('#FFF6E4'), np.clip((yy + 400) / 1400, 0, 1)[..., None]))
    L.append(og)
    ob = Layer('c_dis_bulut', (-900, -200, 2000, 1000), res=0.6, depth=0.4, zpar=0.3, edge=0.4, leak=0.25, leak_r=10, leak_col='#FFF6E4', z=1)
    for (x, y, w, h, sd) in ((-380, 760, 620, 30, 1), (1380, 700, 680, 32, 3), (1120, 860, 420, 24, 4), (-120, 900, 460, 24, 5)):
        bulut(ob, x, y, w, h, '#FFF9F0', seed=sd)
    ob.anim = lambda t: {'tx': 12.0 * (t - T0)}
    L.append(ob)
    o1 = Layer('c_dis_ufuk1', (-900, 900, 2000, 1400), res=0.8, depth=0.5, zpar=0.4, edge=0.45, leak=0.3, leak_r=10, leak_col='#FFF4DE', tex_amp=0.02, fib_amp=0.02, z=2)
    o1.paper(ridge(-900, 2000, 1000, (16, 7, 3), (0.003, 0.011, 0.03), (0.4, 1.9, 0.8), 1400), '#DCE3EE')
    o1.paper(ridge(-900, 2000, 1026, (10, 4), (0.005, 0.017), (2.5, 0.1), 1400), '#E6E8E6', mode='mul')
    L.append(o1)
    o2 = Layer('c_dis_ufuk2', (-900, 980, 2000, 1500), res=0.8, depth=0.6, zpar=0.5, edge=0.45, leak=0.3, leak_r=10, leak_col='#FFF4DE', tex_amp=0.02, fib_amp=0.02, z=3)
    o2.paper(ridge(-900, 2000, 1050, (9, 4), (0.004, 0.015), (1.2, 0.3), 1500), '#E9ECCB')
    L.append(o2)
    gz = Layer('c_dis_zemin', (-1000, 1060, 2100, 2500), res=0.8, depth=0.8, zpar=0.7, edge=0.5, leak=0.3, leak_r=10, leak_col='#FFF4DE', tex_amp=0.02, fib_amp=0.02, z=4)
    rgz = ridge(-1000, 2100, 1082, (6, 3), (0.004, 0.013), (0.7, 2.0), 2500)
    gz.paper(rgz, '#D3DEB0')
    cl_ = [(640, 1086), (700, 1110), (760, 1150), (740, 1210), (600, 1290), (430, 1380), (330, 1490), (360, 1640), (520, 1800), (700, 1990),
           (820, 2200), (880, 2500)]
    wd_ = [3, 6, 10, 15, 22, 30, 40, 52, 66, 82, 100, 120]
    lf_ = [(x - w, y) for (x, y), w in zip(cl_, wd_)]; rt_ = [(x + w, y) for (x, y), w in zip(cl_, wd_)]
    gz.hole(P(lf_ + rt_[::-1], tension=0.8), strength=0.98, color='#F2F6F2')
    gz.paper(oval(540, 1094, 400, 18), '#BFC4A4', mode='mul', blur=6)        # kutunun yere değdiği yumuşak gölge
    rng = np.random.default_rng(4)
    for k in range(26):
        x = rng.uniform(-950, 2050)
        if 120 < x < 960: continue
        ot(gz, x, 1084 + 4 * math.sin(x * 0.01), 30 * rng.uniform(0.6, 1.3), 5, '#D3DEB0', seed=k + 20)
    L.append(gz)

    # ================= İÇ: şehir (kutunun içindeki diorama) =================
    def inner(name, z, res=3.2, edge=0.55, leak=0.35, leak_col='#FFD9A6', tex=0.035, d=1.0, x0=IX0 - 14, x1=IX1 + 14, y0=IY0 - 14, y1=IY1 + 14):
        # x0..y1: içeriğin bulunduğu kesit (ekranda daha az alan = daha hızlı kare)
        return Layer(name, (x0, y0, x1, y1), res=res, depth=d, zpar=d, edge=edge, leak=leak, leak_r=6,
                     leak_col=leak_col, tex_amp=tex, fib_amp=0.035, z=z)
    sk = inner('c_gok', 10, res=1.8, leak=0.0, tex=0.04, d=0.86)
    sk.paper(rect(IX0 - 14, IY0 - 14, IX1 + 14, IY1 + 14), '#F2E8EC')
    bulut_bandi(sk, IX0 - 14, IX1 + 14, 520, 10, '#E7DBE6', scallop=40, top=IY0 - 14, seed=7)
    for (x, y, w, h, sd) in ((330, 610, 120, 18, 11), (700, 570, 150, 20, 12), (520, 660, 100, 14, 13)):
        bulut(sk, x, y, w, h, '#F8EAE2', mode='mul', seed=sd)
    rng = np.random.default_rng(3)
    for k in range(14):
        sk.hole(circle(rng.uniform(IX0, IX1), rng.uniform(IY0 + 6, 520), rng.uniform(0.9, 1.5)), strength=0.7, color='#FFF2E0')
    L.append(sk)
    icb = inner('c_ic_bulut', 10.5, res=1.8, edge=0.7, leak=0.3, leak_col='#F6E2D8', tex=0.03, d=0.9, y0=380, y1=600)
    for (x, y, w, h, sd) in ((330, 458, 150, 30, 61), (585, 440, 180, 34, 62), (750, 480, 110, 26, 63), (455, 532, 140, 26, 64),
                             (660, 552, 120, 22, 65)):
        bulut(icb, x, y, w, h, '#8E7DA6', seed=sd)
    icb.anim = lambda t: {'tx': 11.0 * (t - T0) - 30.0}
    L.append(icb)
    # uzak siluet: külahlı kuleler, saat kulesi, saray blokları, serviler (lavanta)
    fa = inner('c_uzak', 11, res=3.0, leak=0.3, d=0.93)
    FAR = '#9D91B5'; FROOF = '#9184AC'
    fa.paper(ridge(IX0 - 14, IX1 + 14, 812, (3, 1.5), (0.02, 0.06), (0.4, 1.1), IY1 + 14, step=3), FAR)
    far_windows = []
    for (x, w, top, rh) in ((268, 26, 690, 40), (318, 40, 646, 0), (356, 22, 712, 34), (452, 30, 676, 44), (620, 28, 668, 46),
                            (730, 44, 700, 0), (782, 24, 650, 52), (822, 30, 716, 36)):
        if rh > 0: kule(fa, x, w, top, 830, rh, FAR, FROOF)
        else:
            fa.paper(rect(x - w / 2, top, x + w / 2, 830), FAR)
            fa.paper(rect(x - w / 2 - 3, top - 5, x + w / 2 + 3, top + 1), FAR)
        for r_ in range(int((815 - top) / 26)):
            yy_ = top + 16 + r_ * 26
            for c_ in range(max(1, int(w / 14))):
                xx_ = x - w / 2 + 7 + c_ * 14 + (w - 14 * max(1, int(w / 14))) / 2
                far_windows.append(rect(xx_ - 2.2, yy_, xx_ + 2.2, yy_ + 7, 1))
    # saat kulesi (sade kadransız: yuvarlak pencere)
    fa.paper(rect(560, 610, 590, 830), FAR); fa.paper(P([(556, 612), (575, 574), (594, 612)], smooth=False), FROOF)
    far_windows.append(circle(575, 634, 7))
    for (x, h) in ((250, 90), (402, 76), (506, 84), (680, 92), (760, 70)):
        servi(fa, x, 832, h, 18, '#968CB0', seed=int(x), slits=0.0)
    for w_ in far_windows: fa.paper(w_, '#7E7398', mode='mul')
    L.append(fa)
    # orta: saray (ortada köşk ve iki külahlı kule), yan köşkler
    pa = inner('c_saray', 12, res=3.3, leak=0.4)
    WALL = '#CDB4BA'; WALL2 = '#C3AAB3'; GOLD = '#D9B262'; TEAL = '#86A6A6'
    pal_windows = []
    # yan köşkler
    for (x0_, x1_, top, sd) in ((252, 372, 772, 1), (708, 830, 778, 2)):
        pa.paper(rect(x0_, top, x1_, 866), WALL2)
        pa.paper(P([(x0_ - 10, top + 2), ((x0_ + x1_) / 2, top - 40), (x1_ + 10, top + 2)], smooth=False), TEAL)
        pa.paper(rect(x0_ - 12, top - 2, x1_ + 12, top + 6, 2), '#C9B08A')
        for i in range(4):
            xx = x0_ + 16 + i * (x1_ - x0_ - 32) / 3
            pal_windows.append(arch(xx - 7, xx + 7, 850, 808, 'pointed', spring=818))
    # külahlı kuleler
    for x in (392, 688):
        kule(pa, x, 40, 604, 866, 74, WALL, GOLD)
        for yy_ in (636, 690, 744):
            pal_windows.append(arch(x - 5, x + 5, yy_ + 24, yy_, 'pointed', spring=yy_ + 7))
        pa.paper(rect(x - 24, 660, x + 24, 666, 1), '#C9B08A')               # şerefe değil: kat silmesi
    # ana gövde
    pa.paper(rect(412, 700, 668, 866), WALL)
    pa.paper(rect(404, 692, 676, 704, 2), '#CDB48C')
    pa.paper(rect(404, 772, 676, 780, 1), '#D5BE98')
    for i in range(7):
        xx = 430 + i * 36.7
        pal_windows.append(arch(xx - 11, xx + 11, 856, 796, 'pointed', spring=814))        # alt revak
    for i in range(9):
        xx = 428 + i * 28
        pal_windows.append(rect(xx - 6, 722, xx + 6, 756, 2))                                # üst kat
    # orta köşk: geniş piramit çatı, saçaklı
    pa.paper(rect(470, 640, 610, 700), WALL)
    pa.paper(P([(448, 644), (540, 586), (632, 644)], smooth=False), GOLD)
    pa.paper(rect(446, 640, 634, 648, 2), '#C9A65C')
    pa.paper(stroke_path(P([(540, 586), (540, 570)], closed=False), 2.0), GOLD); pa.paper(circle(540, 568, 3.2), GOLD)
    for i in range(3):
        xx = 498 + i * 42
        pal_windows.append(arch(xx - 9, xx + 9, 692, 652, 'pointed', spring=664))
    # rıhtım
    pa.paper(rect(IX0 - 14, 864, IX1 + 14, WATER + 2), '#D8C6B6')
    pa.paper(rect(IX0 - 14, 864, IX1 + 14, 868), '#C8B49F', mode='mul')
    for x in np.arange(IX0, IX1, 46):
        pa.hole(rect(x, 868, x + 1.2, WATER), strength=0.3, color='#FFD9A6')
    for w_ in pal_windows: pa.paper(w_, '#6E5C6A', mode='mul')
    for w_ in pal_windows[8:]: pa.paper(op(stroke_path(w_, 1.5), rect(0, 0, 2000, 857), 'inter'), GOLD)   # yaldızlı pervazlar
    for x in np.arange(414, 668, 13):                                                  # ana gövde üstünde mazgal dizisi
        pa.paper(P([(x, 692), (x, 685), (x + 4, 680), (x + 8, 685), (x + 8, 692)], smooth=False), WALL)
    pal_sil = union(rect(252, 730, 372, 870), rect(708, 736, 830, 870), rect(368, 520, 416, 870), rect(664, 520, 712, 870),
                    rect(404, 640, 676, 870), P([(440, 646), (540, 580), (640, 646)], smooth=False))
    L.append(pa)
    # su: koyu lacivert-mor, yansımalar ayrı katmanda
    wa = inner('c_su', 13, res=2.4, leak=0.0, tex=0.05, y0=WATER - 4)
    wa.paper(rect(IX0 - 14, WATER, IX1 + 14, IY1 + 14), '#8E96B8', grad=lambda yy, xx: mix(hexc('#A19FC0'), hexc('#7E88AD'), np.clip((yy - WATER) / 120, 0, 1)[..., None]))
    for k in range(9):
        y = WATER + 14 + k * 12
        x = IX0 + (k * 97) % 520
        wa.paper(stroke_path(P([(x, y), (x + 60, y)], closed=False), 1.2), '#C8CBE0', mode='mul')
    L.append(wa)
    rng = np.random.default_rng(29)
    dl = [inner(f'c_parilti{k}', 13.2 + 0.2 * k, res=2.4, edge=0.0, leak=0.0, tex=0.02, y0=WATER - 6) for k in range(3)]
    r = 0; y = WATER + 4.0
    while y < IY1 + 10:
        u = (y - WATER) / (IY1 - WATER)
        col = mix(hexc('#FFEBDA'), hexc('#ECE6FF'), min(1.0, u * 1.3))
        x = IX0 - 12 + rng.uniform(0, 30)
        while x < IX1 + 12:
            ln = rng.uniform(6, 24) * (1 + 0.8 * u)
            hh = 1.5 + 1.1 * u
            dl[r % 3].hole(rect(x, y - hh / 2, min(x + ln, IX1 + 14), y + hh / 2, hh / 2), strength=rng.uniform(1.15, 1.35), color=col)
            x += ln + rng.uniform(9, 30) * (1 + 0.5 * u)
        r += 1; y += 4.6 + 2.6 * u + rng.uniform(-0.6, 0.6)
    gl = [inner(f'c_altin_yans{k}', 13.3 + 0.2 * k, res=2.4, edge=0.0, leak=0.0, tex=0.02, x0=400, x1=680, y0=WATER - 6, y1=970) for k in range(3)]
    for i in range(7):                     # revak pencerelerinin altın yansıması: aşağı doğru kırılan, daralan sütun
        xx = 430 + i * 36.7
        r = 0; y = WATER + 6.0
        while y < 955:
            u = (y - WATER) / 70.0
            wd = 9.0 * (1 - 0.55 * u) * rng.uniform(0.7, 1.15)
            dx = rng.uniform(-3, 3)
            hh = 1.6 + 0.8 * u
            gl[r % 3].hole(rect(xx + dx - wd, y - hh / 2, xx + dx + wd, y + hh / 2, hh / 2), strength=1.05 - 0.35 * u, color='#FFCB86')
            r += 1; y += 4.8 + 2.4 * u
    for k, d_ in enumerate(dl + gl):
        d_.anim = (lambda k: (lambda t: {'ty': 2.4 * math.sin(2 * math.pi * t / 1.6 + 2.1 * k), 'tx': 2.6 * math.sin(2 * math.pi * t / 2.3 + 1.3 * k)}))(k % 3)
        L.append(d_)
    for g_ in gl: g_.alpha_fn = lambda t: wave(t, 0)
    # yansımalar (dalgalar yanınca belirir) — dalga 1 ile
    rf = inner('c_yansima', 14, res=2.4, leak=0.0, tex=0.02, x0=400, x1=680, y0=WATER - 6, y1=960)
    for i in range(7):                     # revak pencerelerinin sudaki titrek yansıması: azalan kısa çizgiler
        xx = 430 + i * 36.7
        for j, (wd, dx) in enumerate(((7, 0), (5, 2.5), (3.2, -1.5))):
            rf.hole(rect(xx - wd + dx, WATER + 10 + j * 13, xx + wd + dx, WATER + 12.2 + j * 13, 1.1), strength=1.0, color='#FFC98A')
    rf.alpha_fn = lambda t: wave(t, 0) * (0.85 + 0.15 * math.sin(2 * math.pi * t / 1.7))
    rf.anim = lambda t: {'tx': 3.5 * math.sin(2 * math.pi * t / 1.6)}
    L.append(rf)
    # köprü (sağ önde) ve kayıklar
    br = inner('c_kopru', 15, res=3.2, leak=0.4)
    deck = rect(606, 896, IX1 + 14, 910)
    body = op(rect(620, 896, IX1 + 14, 960), union(arch(640, 712, 968, 916, 'round'), arch(740, 812, 968, 916, 'round')), 'diff')
    br.paper(union(deck, body), '#D3C0AE')
    br.paper(rect(600, 888, IX1 + 14, 897, 2), '#C2AC94')
    for x in (618, 676, 726, 778, 830):
        br.paper(rect(x - 2, 862, x + 2, 890), '#5E5058'); br.paper(rect(x - 6, 852, x + 6, 864, 2), '#5E5058')
    br.paper(rect(606, 960, IX1 + 14, IY1 + 14), '#7E88AD')               # köprünün altındaki su (ön)
    L.append(br)
    boats = []
    BOATS = ((420, 940, 0.95, 1, 8.0), (612, 968, 1.2, 2, -6.0), (700, 920, 0.75, 3, -5.0))
    for (bx, by, sc_, sd, vx) in BOATS:
        b = Layer(f'c_kayik{sd}', (bx - 70 * sc_, by - 70 * sc_, bx + 70 * sc_, by + 16 * sc_), res=3.2, depth=1.0, zpar=1.0, edge=0.6, leak=0.35,
                  leak_r=6, leak_col='#FFD9A6', tex_amp=0.05, fib_amp=0.03, z=16 + sd)
        hull = P([(bx - 60 * sc_, by - 10 * sc_), (bx - 30 * sc_, by + 4 * sc_), (bx + 30 * sc_, by + 4 * sc_), (bx + 62 * sc_, by - 14 * sc_),
                  (bx + 40 * sc_, by - 6 * sc_), (bx - 40 * sc_, by - 6 * sc_)], tension=0.7)
        b.paper(hull, '#5A4650')
        b.paper(rect(bx - 26 * sc_, by - 34 * sc_, bx + 22 * sc_, by - 30 * sc_, 1.5), '#C9A65C')          # gölgelik
        b.paper(rect(bx - 24 * sc_, by - 31 * sc_, bx - 21 * sc_, by - 6 * sc_), '#5A4650')
        b.paper(rect(bx + 17 * sc_, by - 31 * sc_, bx + 20 * sc_, by - 6 * sc_), '#5A4650')
        b.paper(stroke_path(P([(bx + 44 * sc_, by - 10 * sc_), (bx + 50 * sc_, by - 40 * sc_)], closed=False), 1.6 * sc_), '#5A4650')
        b.paper(rect(bx + 45 * sc_, by - 50 * sc_, bx + 55 * sc_, by - 40 * sc_, 2), '#3E3238')
        ph = sd * 1.9; per = 2.8 + 0.5 * sd
        b.anim = (lambda ph, per, bx, by, vx: (lambda t: {'ty': 3.6 * math.sin(2 * math.pi * t / per + ph), 'tx': vx * (t - T0),
                                                          'rot': 2.0 * math.sin(2 * math.pi * t / per + ph + 0.9), 'pivot': (bx, by)}))(ph, per, bx, by, vx)
        boats.append(b); L.append(b)
    # pencere dalgaları: ayrı ışık katmanları
    w1 = inner('c_isik1', 20, res=3.2, leak=0.0, tex=0.02, x0=370, x1=710, y0=630, y1=872)
    for w_ in pal_windows[8:]: w1.hole(w_, strength=1.08, color='#FFD48E')        # saray (yan köşkler hariç)
    w1.alpha_fn = lambda t: wave(t, 0)
    w2 = inner('c_isik2', 21, res=3.0, leak=0.0, tex=0.02, d=0.93, y0=560, y1=845)
    for w_ in far_windows: w2.hole(op(w_, pal_sil, 'diff'), strength=0.95, color='#FFCF8A')
    w2.alpha_fn = lambda t: wave(t, 1)
    w2b = inner('c_isik2b', 21, res=3.2, leak=0.0, tex=0.02, y0=796, y1=860)
    for w_ in pal_windows[:8]: w2b.hole(w_, strength=1.05, color='#FFD48E')       # yan köşkler (saray düzleminde)
    w2b.alpha_fn = lambda t: wave(t, 1)
    w3 = inner('c_isik3', 22, res=3.2, leak=0.0, tex=0.02, x0=600, y0=844, y1=872)
    # kuleler arası fener dizisi (sarkan ip), köprü fenerleri
    rope = [(410, 624)]
    for i in range(1, 12):
        u = i / 11; x = lerp(410, 670, u); y = 624 + 30 * math.sin(math.pi * u)
        rope.append((x, y))
    ip = inner('c_ip', 19, res=3.2, edge=0.3, leak=0.0, tex=0.02, x0=400, x1=680, y0=610, y1=680)
    ip.paper(stroke_path(P(rope, closed=False), 1.0), '#5E5058')
    for (x, y) in rope[1:-1]:
        ip.paper(stroke_path(P([(x, y), (x, y + 2)], closed=False), 0.8), '#5E5058')
        ip.paper(oval(x, y + 6, 3.4, 4.4), '#8C6E5E')
    ip.anim = lambda t: {'sy': 1.0 + 0.16 * math.sin(2 * math.pi * t / 2.6), 'pivot': (540.0, 624.0)}
    ipi = inner('c_ip_isik', 22.5, res=3.2, leak=0.0, tex=0.02, x0=400, x1=680, y0=610, y1=680)
    for (x, y) in rope[1:-1]:
        ipi.hole(oval(x, y + 6, 3.2, 4.2), strength=1.3, color='#FFD58E')
    ipi.parent = ip; ipi.alpha_fn = lambda t: wave(t, 2)
    L += [ip, ipi]
    for x in (618, 676, 726, 778, 830):
        w3.hole(rect(x - 4, 854, x + 4, 862, 1.5), strength=1.4, color='#FFDFA0')
    w3.alpha_fn = lambda t: wave(t, 2)
    L += [w1, w2, w2b, w3]
    # kayık fenerleri (kayıkla birlikte sallanır)
    for b, (bx, by, sc_, sd, vx) in zip(boats, BOATS):
        lf = Layer(f'c_kfener{sd}', (bx + 40 * sc_, by - 56 * sc_, bx + 60 * sc_, by - 34 * sc_), res=3.2, depth=1.0, zpar=1.0, edge=0.3,
                   leak=0.0, tex_amp=0.02, z=24 + sd)
        lf.hole(rect(bx + 46.5 * sc_, by - 48.5 * sc_, bx + 53.5 * sc_, by - 41.5 * sc_, 1.5), strength=1.45, color='#FFD58E')
        lf.parent = b; lf.alpha_fn = lambda t: wave(t, 2)
        L.append(lf)
    # alacakaranlıkta süzülen birkaç kuş (yavaş)
    for k, (x0b, y0b, sp_, sc_) in enumerate(((410, 470, 9.0, 1.0), (450, 500, 8.0, 0.9), (650, 446, -7.0, 1.1), (520, 424, 6.5, 1.15),
                                              (690, 505, -8.0, 0.95), (560, 482, 7.5, 1.05), (300, 452, 8.5, 0.9), (760, 430, -7.5, 1.0))):
        bd = Layer(f'c_kus{k}', (x0b - 14 * sc_, y0b - 9 * sc_, x0b + 14 * sc_, y0b + 9 * sc_), res=3.6, depth=1.0, zpar=1.0, edge=0.3, leak=0.0, tex_amp=0.02, z=26 + k)
        bd.paper(stroke_path(P([(x0b - 10 * sc_, y0b - 2 * sc_), (x0b - 4.5 * sc_, y0b - 4.5 * sc_), (x0b, y0b + sc_), (x0b + 4.5 * sc_, y0b - 4.5 * sc_),
                                (x0b + 10 * sc_, y0b - 2 * sc_)], closed=False, tension=0.8), 1.6 * sc_), '#4E4658')
        bd.anim = (lambda sp_, ph, x0b, y0b, per: (lambda t: {'tx': sp_ * (t - T0), 'ty': 2.0 * math.sin(2 * math.pi * t / 1.3 + ph),
                                               'sy': 1.0 + 0.3 * math.sin(2 * math.pi * t / per + ph), 'pivot': (x0b, y0b)}))(sp_, k * 1.3, x0b, y0b, 0.5 + 0.06 * k)
        L.append(bd)

    # ================= YALDIZLI KUTU (çerçeve) =================
    fr = Layer('c_cerceve', (150, 170, 930, 1110), res=1.7, depth=1.0, zpar=1.0, edge=0.85, leak=0.5, leak_r=12, leak_col='#FFF0CC',
               tex_amp=0.05, fib_amp=0.03, z=40)
    G1 = '#DDBA6C'; G2 = '#C99E52'
    outer = union(rect(196, 266, 884, 1060), rect(184, 248, 896, 276, 3), rect(176, 1056, 904, 1092, 3))
    # taç: ortada kemerli kartuş, iki yanda küçük topuzlu dikmeler
    crest = P([(380, 252), (420, 236), (470, 226), (510, 208), (540, 194), (570, 208), (610, 226), (660, 236), (700, 252)], closed=False)
    crest = union(P([(372, 254)] + [(x, y) for x, y in [(420, 236), (470, 226), (510, 208), (540, 192), (570, 208), (610, 226), (660, 236)]] + [(708, 254)],
                    tension=0.7), rect(372, 248, 708, 256))
    posts = union(rect(196, 222, 212, 250, 2), circle(204, 216, 9), rect(868, 222, 884, 250, 2), circle(876, 216, 9))
    fr.paper(union(outer, crest, posts), G1)
    fr.paper(op(rect(208, 280, 872, 1048), rect(IX0, IY0, IX1, IY1), 'diff'), G2, mode='mul')        # iç pervaz
    fr.paper(rect(184, 248, 896, 276, 3), '#E6C77E')
    fr.paper(rect(176, 1056, 904, 1092, 3), '#D2AE62')
    fr.cut(rect(IX0, IY0, IX1, IY1))
    # süs delikleri: köşe rozetleri, kenar boyu inci dizisi, saçak dişleri, kartuşta sekiz kollu yıldız
    def rozet(cx_, cy_, r_):
        for j in range(8):
            fr.hole(xform(oval(cx_, cy_ - r_ * 0.55, r_ * 0.16, r_ * 0.42), skia.Matrix.RotateDeg(45 * j, (cx_, cy_))), strength=0.95, color='#FFF0CE')
        fr.hole(circle(cx_, cy_, r_ * 0.14), strength=1.0, color='#FFF0CE')
    for (cx_, cy_) in ((219, 303), (861, 303), (219, 1027), (861, 1027)): rozet(cx_, cy_, 17)
    for y in np.arange(336, 1000, 22):
        fr.hole(circle(219, y, 2.1), strength=0.8, color='#FFF0CE'); fr.hole(circle(861, y, 2.1), strength=0.8, color='#FFF0CE')
    for x in np.arange(262, 830, 22):
        fr.hole(circle(x, 303, 2.1), strength=0.8, color='#FFF0CE'); fr.hole(circle(x, 1027, 2.1), strength=0.8, color='#FFF0CE')
    for x in np.arange(190, 892, 14):
        fr.hole(rect(x, 278, x + 7, 284), strength=0.6, color='#FFE9BA')
    for x in np.arange(186, 896, 26):
        fr.hole(rect(x, 1070, x + 14, 1074, 1.5), strength=0.55, color='#FFE9BA')
    rozet(540, 226, 22)
    fr.hole(op(stroke_path(crest, 1.4), rect(380, 0, 700, 246), 'inter'), strength=0.6, color='#FFF0CE')
    L.append(fr)

    # ================= SÜSLÜ YALDIZLI PARMAKLIKLAR (kademeli iner; lento altından çıkar) =================
    BX0, BY0, BX1, BY1, BRES = IX0, IY0, IX1, IY1 + 4, 1.8
    bl = Layer('c_parmaklik', (BX0, BY0, BX1, BY1), res=BRES, depth=1.0, zpar=1.0, edge=0.9, leak=0.25, leak_r=5, leak_col='#FFE2B0',
               tex_amp=0.04, fib_amp=0.02, z=38)
    BAR = '#C49C52'
    n = 11; xs = [IX0 + (IX1 - IX0) * (i + 1) / (n + 1) for i in range(n)]
    shapes = skia.Path()
    for x in xs:
        shapes = op(shapes, rect(x - 3.2, BY0 - 2, x + 3.2, BY1 - 34), 'union')
        for y in (470, 640, 800, 930):                                         # halka düğümler
            shapes = op(shapes, oval(x, y, 6.5, 9), 'union')
        tip = P([(x - 7, BY1 - 36), (x, BY1 - 48), (x + 7, BY1 - 36), (x + 4, BY1 - 20), (x, BY1 - 6), (x - 4, BY1 - 20)], tension=0.8)
        shapes = op(shapes, tip, 'union')                                      # lale tomurcuğu uç
    for y in (556, 716):                                                       # yatay kuşaklar
        shapes = op(shapes, rect(IX0, y - 3, IX1, y + 3), 'union')
        for i in range(n + 1):                                                 # aralarda C-kıvrımlar (simetrik çift)
            xa = IX0 + (IX1 - IX0) * i / (n + 1); xb = IX0 + (IX1 - IX0) * (i + 1) / (n + 1); xm = (xa + xb) / 2
            for sgn in (-1, 1):
                sc_p = P([(xm, y + sgn * 3), (xm - 9, y + sgn * 9), (xm - 14, y + sgn * 20), (xm - 6, y + sgn * 26), (xm, y + sgn * 20),
                          (xm + 6, y + sgn * 26), (xm + 14, y + sgn * 20), (xm + 9, y + sgn * 9), (xm, y + sgn * 3)], closed=False, tension=0.8)
                shapes = op(shapes, stroke_path(sc_p, 2.2), 'union')
    bl.paper(shapes, BAR)
    for x in xs:                                                               # ışık çizgisi (yaldız parıltısı değil, kâğıt kenarı)
        bl.hole(rect(x + 1.0, BY0, x + 1.8, BY1 - 40), strength=0.45, color='#FFE4B0')
    bl.seed = 4242; bl.finalize(levels=1)
    full = bl.levels[0].copy(); Hpx = full.shape[0]
    cache = {}
    def bars_anim(t, bl=bl):
        f = bars_f(t)
        key = int(round(f * 400))
        if key not in cache:
            off = int(round((1 - key / 400) * Hpx))
            sh = np.zeros_like(full)
            if off < Hpx: sh[:Hpx - off] = full[off:]
            half = cv2.resize(sh, (sh.shape[1] // 2, sh.shape[0] // 2), interpolation=cv2.INTER_AREA)
            if len(cache) > 6: cache.clear()
            cache[key] = [sh, half]
        bl.levels = cache[key]
        return {}
    bl.anim = bars_anim
    bl.visible = lambda t: t >= 17.78
    L.append(bl)

    import zlib
    for l in L: l.seed = zlib.crc32(l.name.encode()) % 100000       # süreçten bağımsız, sabit doku
    orig_tc = motor.tex_crop
    def soft_tc(h, w, seed, scale=1.0):
        cl, fi, fb = orig_tc(h, w, seed, scale)
        return cl * 0.6, fi * 0.3, fb
    for l in L:
        if l.levels is None:
            if l.name.startswith('c_'):
                motor.tex_crop = soft_tc
                try: l.finalize(levels=3)
                finally: motor.tex_crop = orig_tc
            else:
                l.finalize(levels=3)
    for ly in (og, o1, o2, gz):      # geniş dış katmanlarda benek görünmesin: kaplamaya göre normalize yumuşatma
        for lv_i, lv in enumerate(ly.levels):
            sg = max(0.8, 14.0 / 2 ** lv_i)
            a_ = lv[..., 3].astype(np.float32) / 255.0
            num = cv2.GaussianBlur(lv[..., :3].astype(np.float32), (0, 0), sg); den = cv2.GaussianBlur(a_, (0, 0), sg)[..., None]
            lv[..., :3] = np.clip(np.where(den > 1e-3, num / np.maximum(den, 1e-3), 0) * a_[..., None], 0, 255).astype(np.uint8)

    Z0, Z1, ZE = 3.0, 3.1, 0.78
    def cam(t):
        a = seg(t, T0, 16.4, lambda x: x)
        Z = lerp(Z0, Z1, a); cx = lerp(560, 532, a); cy = 694
        j = pull(t)
        Z = math.exp(lerp(math.log(Z), math.log(ZE), j))
        cx = lerp(cx, 540, min(1.0, j * 1.6)); cy = lerp(cy, 896, j)
        return {'cx': cx, 'cy': cy, 'Z': Z, 'k': 0.12 * (1 - j)}
    camera = Camera(cam)

    def backlight(t, cs):
        cx, cy, Z, k = cs
        S1 = Z * (1 + k)                                                       # iç ve çerçeve ölçeği (zpar=1)
        Yd = cy + (motor._BYY - H / 2) / S1                                    # ekran → tasarım (iç düzlem)
        Xd = cx + (motor._BXX - W / 2) / S1
        # dış: yumuşak, geniş aydınlık (ışık ufuktan; yukarıdan inen yok)
        So = Z * (1 + k * 0.4)
        Yo = H / 2 + (cy - H / 2) * 0.5 + (motor._BYY - H / 2) / So          # dış katmanların (d≈0,5) tasarım y'si
        def ramp(y, pts):
            out = np.zeros(y.shape + (3,), np.float32)
            ys = [p[0] for p in pts]
            for c in range(3):
                out[..., c] = np.interp(y, ys, [p[1][c] for p in pts])
            return out
        OUT = ramp(Yo, [(-900, (0.66, 0.74, 0.90)), (300, (0.82, 0.85, 0.93)), (1000, (1.02, 0.97, 0.88)), (1250, (0.90, 0.88, 0.80)),
                        (2200, (0.76, 0.76, 0.70))])
        IN = ramp(Yd, [(IY0, (0.30, 0.30, 0.54)), (600, (0.50, 0.42, 0.58)), (780, (0.86, 0.58, 0.44)), (850, (0.92, 0.62, 0.42)),
                       (WATER, (0.64, 0.50, 0.50)), (IY1, (0.48, 0.41, 0.50))])
        # pencere dalgalarının çevreye yaydığı ılık ışık
        for i, (x_, y_, rx_, ry_) in enumerate(((540, 760, 190, 150), (560, 740, 330, 130), (560, 820, 300, 160))):
            w_ = wave(t, i)
            if w_ > 0:
                d = np.sqrt(((Xd - x_) / rx_) ** 2 + ((Yd - y_) / ry_) ** 2)
                IN += (np.clip(1 - d, 0, 1) ** 1.6 * 0.10 * w_)[..., None] * np.array((1.0, 0.75, 0.45), np.float32)
        IN *= 1 + 0.025 * math.sin(2 * math.pi * t / 2.1)
        m = ((Xd > IX0 - 6) & (Xd < IX1 + 6) & (Yd > IY0 - 6) & (Yd < IY1 + 6)).astype(np.float32)
        m = cv2.GaussianBlur(m, (0, 0), 1.2)
        BL = OUT * (1 - m[..., None]) + IN * m[..., None]
        return BL.astype(np.float32)
    sc = Scene('C', T0, T1, camera, backlight, L)
    sc.bloom = (0.88, 0.3)
    return sc
