# Sahne D (19,10–29,75): "Elbette zindan-ı dünyadan bostan-ı cinana çıkmak ve müz'iç dağdağa-i hayat-ı cismaniyeden
# âlem-i rahata ve meydan-ı tayeran-ı ervaha geçmek"
# "Can kuşu": loş taş odada parmaklıklı pencere, önünde asılı kafes; beyaz kuş huzursuz çırpınır. 20,10'da kafes kapısı
# kalkar, kuş parmaklıkların arasından sabah bahçesine süzülür (kamera pencereden geçerek izler). 22,45'te kuş büyük
# ağaca döner (kamera sağa kayar); 24,85'te dala konup kanatlarını toplar; kamera geri çekilir, ağacın beyaz kuşların
# yatay yaylarla süzüldüğü geniş bir çayıra açıldığı görünür; 28,45'te kuş havalanıp sürüye katılır.
# Dayanak: "Mü'minin ruhu, cennet ağaçlarına tutunan bir kuştur" (Ka'b b. Mâlik; Nesâî, İbn Mâce, Muvatta) — kuş beyaz,
# yeşil değil (yeşil kuşlar şehitlere mahsus). Köşkler yüksekte, ırmak aşağıdaki bahçede akar ("tecrî min tahtihe'l-enhâr").
import math, numpy as np, skia
import motor
from motor import *
from kagit import *

T0, T1 = 19.10, 29.75
PIV = (550.0, 640.0)                       # hücre itişinin merkezi (pencere boşluğu, parmaklık arası)

# ------------------------------------------------------------------ zaman
def lin(t, t0, t1): return min(1.0, max(0.0, (t - t0) / (t1 - t0)))
def door(t): return seg(t, 20.10, 20.45)
def push(t): return ease_io((t - 20.10) / 2.30) if t > 20.10 else 0.0
def pan(t): return ease_io((t - 22.45) / 2.35) if t > 22.45 else 0.0
def pull(t): return ease_io((t - 24.90) / 3.50, a=0.42) if t > 24.90 else 0.0
T_LAND, T_OFF, T_JOIN = 24.85, 28.45, 29.55

S0 = 1.25
def cell_s(t):   # hücre katmanlarının kendi itişi: pencereye doğru sabit hızlı ilerleme hissi (hiperbolik)
    return S0 / (1 - 0.885 * seg(t, 20.12, 21.80))

def cam_fn(t):
    Z = 1.0 + 0.025 * lin(t, T0, 20.10)
    k = 0.5 * push(t)
    cx = 540 + 1080 * pan(t) + 700 * pull(t) + 150 * lin(t, 28.2, T1)
    Z *= (1 - 0.47 * pull(t)) * (1 - 0.035 * lin(t, 28.2, T1))
    return {'cx': cx, 'cy': 960.0, 'Z': Z, 'k': k}
CAM = Camera(cam_fn)

def M_cell(t):
    s = cell_s(t); px, py = PIV
    return np.array([[s, 0, px - s * px], [0, s, py - s * py], [0, 0, 1]], np.float64)

def cell_anim(t):
    return {'s': cell_s(t), 'pivot': PIV}

# ------------------------------------------------------------------ kuş (yandan, sağa bakar; yerel orijin gövde ortası)
BODY_PTS = [(56, -24), (52, -33), (42, -41), (28, -40), (14, -32), (-4, -24), (-30, -17), (-56, -10), (-84, -14),
            (-106, -16), (-112, -9), (-100, -3), (-108, 3), (-90, 4), (-64, 4), (-38, 12), (-10, 16), (16, 13),
            (34, 4), (48, -10)]
SHOULDER = (10.0, -24.0)
WRIST = (-38.0, -54.0)
INNER = [(14, -30), (0, -46), (-20, -58), (-40, -64), (-46, -56), (-40, -46), (-28, -38), (-12, -28), (2, -20)]
OUTER = [(-36, -64), (-62, -78), (-94, -92), (-126, -102), (-112, -88), (-118, -82), (-100, -74), (-104, -66),
         (-86, -60), (-88, -52), (-70, -50), (-66, -44), (-50, -46), (-40, -46)]

class Kus:
    """Kâğıt kuş: gövde (kök) + uzak kanat (iç+dış) + yakın kanat (iç+dış). Kanatlar omuz/bilekten döner."""
    def __init__(self, name, res=2.0, depth=1.0, zpar=0.0, z=60, edge=0.65, tone='#FFFFFF', far='#E4E8EF',
                 detail=True):
        self.name = name; self.parts = []
        mk = lambda n, box, zz, ed=edge: Layer(name + n, box, res=res, depth=depth, zpar=zpar, edge=ed, leak=0.0,
                                               tex_amp=0.05, fib_amp=0.03, z=z + zz)
        b = mk('_govde', (-126, -58, 86, 32), 0)
        b.paper(P(BODY_PTS, tension=0.95), tone)
        b.paper(P([(-64, 4), (-38, 12), (-10, 16), (16, 13), (34, 4), (20, -2), (-10, 2), (-40, 0)], tension=0.9),
                '#EEF1F6', mode='mul')                                         # karın gölgesi
        b.paper(P([(53, -32), (76, -26), (54, -19)], tension=0.4), '#E2B58E')   # gaga
        b.paper(circle(40, -30, 3.6), '#2A2530')                                  # göz
        if detail:
            b.hole(circle(41.2, -31.2, 1.0), strength=1.2, color='#FFFFFF')
            for pts in ([(-78, -9), (-100, -9)], [(-76, -4), (-98, 0)]):         # kuyruk tüy yarıkları
                b.hole(stroke_path(P(pts, closed=False), 1.1), strength=0.9, color='#FFF8EE')
        b.finalize(levels=3)
        self.body = b

        def wing(n, zz, col, dx, dy):
            wi = mk(n + 'i', (-60 + dx, -80 + dy, 26 + dx, -8 + dy), zz)
            wi.paper(P([(x + dx, y + dy) for x, y in INNER], tension=0.9), col)
            wo = mk(n + 'o', (-134 + dx, -112 + dy, -26 + dx, -34 + dy), zz)
            wo.paper(P([(x + dx, y + dy) for x, y in OUTER], tension=0.55), col)
            if detail:
                for pts in ([(-6, -34), (-22, -46), (-36, -52)], [(-14, -28), (-28, -38)]):
                    wi.hole(stroke_path(P([(x + dx, y + dy) for x, y in pts], closed=False), 1.0), strength=0.85, color='#FFF8EE')
                for pts in ([(-52, -56), (-94, -82)], [(-58, -52), (-100, -72)], [(-62, -50), (-84, -58)]):
                    wo.hole(stroke_path(P([(x + dx, y + dy) for x, y in pts], closed=False), 0.9), strength=0.85, color='#FFF8EE')
            wi.finalize(levels=3); wo.finalize(levels=3)
            wi.parent = b; wo.parent = wi
            wi.pivot = (SHOULDER[0] + dx, SHOULDER[1] + dy); wo.pivot = (WRIST[0] + dx, WRIST[1] + dy)
            return wi, wo
        self.fi, self.fo = wing('_uk', -2, far, 6, -3)
        self.ni, self.no = wing('_yk', 2, tone, 0, 0)
        self.parts = [b, self.fi, self.fo, self.ni, self.no]

    def layers(self): return self.parts

    def setup(self, place, wings):
        """place(t) -> anim sözlüğü (gövde); wings(t) -> (iç açı, dış açı) derece (+ kanadı kaldırır)."""
        self.body.anim = place
        def wa(off, which, layer):
            def f(t):
                a, o = wings(t)
                return {'rot': (a + off) if which == 0 else o, 'pivot': layer.pivot}
            return f
        self.ni.anim = wa(0, 0, self.ni); self.no.anim = wa(0, 1, self.no)
        self.fi.anim = wa(-7, 0, self.fi); self.fo.anim = wa(0, 1, self.fo)
        return self

FOLD = (-33.0, -16.0)          # toplanmış kanat (iç, dış)
GLIDE = (6.0, -4.0)

def flap(t, per=0.3, amp=1.0, ph=0.0):
    x = 2 * math.pi * (t / per + ph)
    return (12 + 40 * amp * math.sin(x), 16 * amp * math.sin(x - 1.0))

def blendw(a, b, w): return (lerp(a[0], b[0], w), lerp(a[1], b[1], w))

# ------------------------------------------------------------------ taş derzi, köşk, kafes
def derz(lay, x0, x1, y0, y1, bw, bh, strength, col='#E9CDA6', skip=None, w=1.1):
    """Taş sıraları: yatay ve dikey ince ışık derzleri; skip(xa, xb, y) bölgesini atlar."""
    row = 0; y = y0 + bh
    while y < y1:
        xs = np.arange(x0, x1 + 1, 8.0)
        seg_ = [(a, a + 8) for a in xs if not (skip and skip(a, a + 8, y))]
        # ardışık parçaları birleştir
        runs = []
        for a, b in seg_:
            if runs and abs(runs[-1][1] - a) < 1e-6: runs[-1][1] = b
            else: runs.append([a, b])
        for a, b in runs:
            lay.hole(rect(a, y - w, b, y + w), strength=strength, color=col)
        off = 0 if row % 2 == 0 else bw / 2
        x = x0 + off
        while x < x1:
            if not (skip and skip(x - 2, x + 2, y - bh / 2)):
                lay.hole(rect(x - w, y - bh + 2, x + w, y - 2), strength=strength, color=col)
            x += bw
        y += bh; row += 1


def kosk(lay, cx, by, w, col='#F7EFDE', roof='#E3D3B8', seed=0):
    """Uzak, yüksek köşk (kasır): set üstünde iki katlı konak, geniş saçak, kemerli pencereler (içeriden ışık)."""
    sety = by - w * 0.12
    lay.paper(rect(cx - w * 0.78, sety, cx + w * 0.78, by), '#E6DAC0')                       # set (teras) duvarı
    h1, h2 = w * 0.42, w * 0.36
    lay.paper(rect(cx - w * 0.5, sety - h1, cx + w * 0.5, sety), col)                          # alt kat
    lay.paper(rect(cx - w * 0.58, sety - h1 - w * 0.05, cx + w * 0.58, sety - h1 + w * 0.01), roof)  # kat saçağı
    lay.paper(rect(cx - w * 0.46, sety - h1 - h2, cx + w * 0.46, sety - h1), col)              # üst kat (cumbalı)
    ry = sety - h1 - h2
    lay.paper(P([(cx - w * 0.64, ry), (cx + w * 0.64, ry), (cx + w * 0.34, ry - w * 0.26), (cx - w * 0.34, ry - w * 0.26)],
                smooth=False), roof)
    lay.paper(rect(cx - w * 0.66, ry - 2, cx + w * 0.66, ry + w * 0.04), roof, mode='mul')
    for i in range(4):                                                                         # alt kat pencereleri
        x0 = cx - w * 0.4 + i * w * 0.21; x1 = x0 + w * 0.1
        lay.hole(arch(x0, x1, sety - w * 0.08, sety - h1 + w * 0.1, 'round'), strength=0.95, color='#FFF2D6')
    for i in range(5):                                                                         # üst kat pencereleri
        x0 = cx - w * 0.38 + i * w * 0.165; x1 = x0 + w * 0.08
        lay.hole(arch(x0, x1, ry + h2 - w * 0.08, ry + w * 0.08, 'pointed'), strength=0.95, color='#FFF2D6')
    for i in range(int(w * 1.5 / 9)):                                                          # teras korkuluğu
        x = cx - w * 0.76 + 4 + i * 9
        lay.hole(rect(x, by - w * 0.1, x + 3.5, by - w * 0.04), strength=0.5, color='#FFF2D6')

def kafes(back, front, dr, cx, top, base, w):
    """Asılı kuş kafesi: kubbeli, dikey teller. Kapı sağ önde (dr katmanı, yukarı kayar)."""
    x0, x1 = cx - w / 2, cx + w / 2
    ring = top + 44                                       # kubbe tabanı
    dome = P([(x0, ring), (x0 + w * 0.08, ring - 30), (cx - w * 0.2, top + 4), (cx, top), (cx + w * 0.2, top + 4),
              (x1 - w * 0.08, ring - 30), (x1, ring)], closed=False, tension=0.9)
    # arka teller (ince, biraz açık)
    for i in range(10):
        x = x0 + 8 + i * (w - 16) / 9
        back.paper(stroke_path(P([(x, ring), (x, base - 4)], closed=False), 1.8), '#3E362F')
    back.paper(stroke_path(dome, 1.8), '#3E362F')
    back.paper(stroke_path(P([(x0 + 6, base - 58), (x1 - 6, base - 58)], closed=False), 4.0), '#4A3C2E')   # tünek
    # ön teller
    door_x0, door_x1, door_y0 = x1 - 62, x1 - 6, base - 118
    for i in range(9):
        x = x0 + i * w / 8
        if door_x0 - 2 < x < door_x1 + 2:
            front.paper(stroke_path(P([(x, ring), (x, door_y0)], closed=False), 2.6), '#221C18')
        else:
            front.paper(stroke_path(P([(x, ring), (x, base)], closed=False), 2.6), '#221C18')
    for xx in (cx - w * 0.25, cx, cx + w * 0.25):
        front.paper(stroke_path(P([(x0 + 4, ring), (xx - (cx - xx) * 0.1, top + 10), (cx, top)], closed=False, tension=0.9), 2.4), '#221C18')
    front.paper(stroke_path(dome, 3.0), '#221C18')
    front.paper(rect(x0 - 4, ring - 3, x1 + 4, ring + 4, 2), '#221C18')
    front.paper(rect(x0 - 6, base - 2, x1 + 6, base + 12, 3), '#2A221C')                # taban tepsisi
    front.paper(rect(x0 + 10, base + 12, x1 - 10, base + 20, 3), '#2A221C')
    front.paper(stroke_path(circle(cx, top - 10, 9), 3.0), '#221C18')                    # tepe halkası
    front.paper(stroke_path(P([(x0 - 2, (ring + base) / 2), (x1 + 2, (ring + base) / 2)], closed=False), 2.2), '#221C18')
    # kapı (kafes teli ızgarası)
    dr.paper(stroke_path(rect(door_x0, door_y0, door_x1, base - 2), 3.0), '#221C18')
    for i in range(1, 4):
        x = door_x0 + i * (door_x1 - door_x0) / 4
        dr.paper(stroke_path(P([(x, door_y0), (x, base - 2)], closed=False), 2.2), '#221C18')
    return (door_x0, door_x1, door_y0)

# ------------------------------------------------------------------ sahne
def build():
    L = []
    # ================= bahçe dünyası (pencerenin ardında; sonra kameranın dünyası)
    sky = Layer('d_gok', (-1700, -1000, 4300, 1250), res=0.5, depth=0.10, zpar=0.05, edge=0.35, tex_amp=0.018, fib_amp=0.025, z=0)
    sky.paper(rect(-1700, -1000, 4300, 1250), '#E3EEF4',
              grad=lambda yy, xx: mix(hexc('#C6DEF2'), hexc('#F8F0DE'), np.clip((yy[..., None] + 300) / 900, 0, 1)))
    bulut_bandi(sky, -1700, 4300, -120, 30, '#E4EEF6', scallop=110, top=-1000, seed=1)
    for i, (x, y, w_, h_) in enumerate(((-300, 250, 300, 64), (260, 180, 240, 54), (880, 270, 280, 60), (1500, 150, 330, 70),
                                        (2200, 260, 300, 62), (2900, 170, 340, 70), (3500, 250, 260, 56))):
        bulut(sky, x, y, w_, h_, '#FBF8F0', seed=10 + i)
    sky.anim = lambda t: {'tx': 11 * (t - T0)}
    L.append(sky)

    # uzak tepeler ve köşkler (yüksekte)
    hl = Layer('d_tepe', (-1700, 250, 4300, 1000), res=0.85, depth=0.18, zpar=0.08, edge=0.45, leak=0.2, leak_r=10, z=1)
    hl.paper(ridge(-1700, 4300, 520, (70, 26, 9), (0.0021, 0.0071, 0.023), (1.3, 0.4, 2.2), 1000), '#BFD5C6')
    KOSKS = ((140, 470, 96), (430, 420, 120), (760, 455, 104), (-360, 500, 90), (1180, 500, 92), (1720, 480, 100),
             (2500, 520, 86), (3200, 470, 98))
    for (x, by, w_) in KOSKS:                       # her köşk kendi yüksek tepesinin üstünde, setler halinde
        xs_ = np.arange(x - 3.4 * w_, x + 3.4 * w_ + 1, 5.0)
        def my(xx):
            u = np.clip((abs(xx - x) - 0.9 * w_) / (2.5 * w_), 0, 1); u = u * u * (3 - 2 * u)
            return by + 2 + (760 - by) * u
        mound = P([(xx, my(xx)) for xx in xs_] + [(x + 3.4 * w_, 1000), (x - 3.4 * w_, 1000)], smooth=False)
        hl.paper(mound, '#BFD5C6')
        for k, dy in enumerate((0.2, 0.42)):        # set duvarları (ince açık çizgiler)
            yy = by + dy * w_; hw = w_ * (1.05 + 0.75 * k)
            inside = [xx for xx in np.arange(x - 3.4 * w_, x + 3.4 * w_ + 1, 3.0) if my(xx) < yy - 5]
            if inside:
                hl.hole(rect(inside[0] + 4, yy - 0.7, inside[-1] - 4, yy + 0.7), strength=1.02, color='#FBF8EC')
    # alt yamaç gölgesi tepelerden SONRA: iki tepe arasındaki çentikte tek başına kalıp üçgen leke yapmasın
    hl.paper(ridge(-1700, 4300, 590, (40, 16, 6), (0.0033, 0.011, 0.03), (2.4, 1.2, 0.1), 1000), '#E6EFE6', mode='mul')
    for (x, by, w_) in KOSKS:
        kosk(hl, x, by, w_, seed=abs(int(x)))
        servi(hl, x - w_ * 0.95, by + 6, w_ * 1.05, w_ * 0.26, '#A9C6B0', '#EAF2EA', seed=abs(int(x)) + 1, slits=0.0)
        servi(hl, x + w_ * 0.95, by + 6, w_ * 0.95, w_ * 0.24, '#A9C6B0', '#EAF2EA', seed=abs(int(x)) + 2, slits=0.0)
    L.append(hl)

    # geniş çayır (ufuk)
    md = Layer('d_cayir', (-1700, 560, 4300, 1250), res=0.7, depth=0.25, zpar=0.1, edge=0.45, leak=0.15, leak_r=10, z=2)
    md.paper(ridge(-1700, 4300, 640, (10, 5), (0.004, 0.013), (0.3, 1.9), 1250), '#C6DFAE')
    md.paper(ridge(-1700, 4300, 700, (14, 6), (0.003, 0.011), (1.7, 0.6), 1250), '#EEF5E6', mode='mul')
    md.paper(ridge(-1700, 4300, 780, (12, 6), (0.0042, 0.016), (2.9, 1.1), 1250), '#ECF4E3', mode='mul')
    rng = np.random.default_rng(5)
    for k in range(60):                                      # uzak çiçek benekleri (ışık)
        x = rng.uniform(-1600, 4200); y = rng.uniform(700, 900)
        md.hole(circle(x, y, rng.uniform(1.6, 2.6)), strength=0.75, color='#FFF6E8')
    L.append(md)

    # ırmak (köşklerin aşağısında, bahçede)
    def river_y(x): return 812 + 22 * math.sin(x * 0.0026 + 0.8) + 9 * math.sin(x * 0.009 + 2.0)
    xs = np.arange(-1700, 4301, 20)
    top_pts = [(x, river_y(x) - 15 - 4 * math.sin(x * 0.004)) for x in xs]
    bot_pts = [(x, river_y(x) + 17 + 5 * math.sin(x * 0.005 + 1)) for x in xs[::-1]]
    riv = P(top_pts + bot_pts, smooth=False)
    rv = Layer('d_irmak', (-1700, 740, 4300, 890), res=1.0, depth=0.3, zpar=0.12, edge=0.5, leak=0.25, leak_r=8,
               leak_col='#F2FAF8', tex_amp=0.05, z=3)
    rv.paper(riv, '#CDE8EE')
    rv.paper(P([(x, y + 5) for x, y in top_pts] + [(x, y - 20) for x, y in bot_pts], smooth=False), '#E4F1F4', mode='mul')
    L.append(rv)
    glints = []
    for g in range(3):                                         # akış parıltıları (sırayla, düşük kontrast)
        gl = Layer(f'd_parilti{g}', (-1700, 760, 4300, 870), res=1.0, depth=0.3, zpar=0.12, edge=0.0, z=4 + g * 0.01)
        rng = np.random.default_rng(70 + g)
        for k in range(120):
            x = rng.uniform(-1650, 4250); y = river_y(x) + rng.uniform(-6, 8); ln = rng.uniform(10, 26)
            gl.hole(stroke_path(P([(x, y), (x + ln, y + 0.6)], closed=False), 1.5), strength=0.55, color='#FFFFFF')
        gl.finalize(levels=3)
        gl.anim = (lambda g: lambda t: {'tx': 14 * ((t * 0.8 + g * 0.33) % 1.0)})(g)
        gl.alpha_fn = (lambda g: lambda t: 0.5 + 0.5 * math.sin(2 * math.pi * (t / 1.8 + g / 3)))(g)
        glints.append(gl)
    L += glints

    # orta bahçe: ağaçlar, serviler, çiçekli çalılar
    gd = Layer('d_bahce', (-1500, 380, 4300, 1300), res=0.9, depth=0.42, zpar=0.2, edge=0.55, leak=0.25, leak_r=10, z=6)
    gd.paper(ridge(-1500, 4300, 902, (8, 4), (0.006, 0.019), (0.7, 2.3), 1300), '#9FCB90')
    gd.paper(ridge(-1500, 4300, 930, (6, 3), (0.008, 0.024), (1.9, 0.4), 1300), '#E8F1E2', mode='mul')
    trees = ((-640, 300, 220), (-250, 340, 250), (90, 260, 190), (330, 300, 230), (790, 330, 240), (1040, 250, 180),
             (2050, 280, 200), (2700, 320, 230), (3300, 280, 200), (3800, 300, 220))
    for i, (x, h_, w_) in enumerate(trees):
        agac(gd, x, 910, h_, w_, '#A8D196', '#E2EEDA', seed=20 + i, trunk='#8E8A6C', slits=0.9, slit_col='#FFF7DE',
             lobes=7, leafcuts=False)
        rng = np.random.default_rng(90 + i)
        for k in range(6):                                     # çiçekler (taç üstünde açık benekler)
            a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0.1, 0.32) * w_
            cicek(gd, x + math.cos(a) * rr, 910 - h_ + w_ * 0.5 + math.sin(a) * rr * 0.8, w_ * 0.035,
                  petal='#FFF8F2', center='#F0C2BA', core='#F2CF72', rot=a)
    for x in (-430, 560, 1250, 2350, 3050):
        servi(gd, x, 912, 330, 70, '#86B387', '#E3EEDD', seed=int(x) % 97, slits=0.6, slit_col='#FFF6DC')
    rng = np.random.default_rng(11)
    for k in range(40):                                        # çim kenarında çiçek kümeleri
        x = rng.uniform(-1400, 4200); y = 920 + rng.uniform(0, 40)
        cicek(gd, x, y, rng.uniform(6, 9), petal='#FFFDF8', center='#F2C9BE', core='#EFC662', rot=rng.uniform(0, 1))
    gd.pivot = (1400, 1300)
    gd.anim = lambda t: {'rot': 0.12 * math.sin(2 * math.pi * t / 4.1), 'pivot': (1400, 1300)}
    L.append(gd)

    # büyük ağaç (kuşun konduğu) — gövde katmanı + dal (alt katman, konuşta esner)
    TX, TB = 1430.0, 1010.0
    tr = Layer('d_agac', (1000, 60, 1900, 1100), res=1.1, depth=0.62, zpar=0.3, edge=0.6, leak=0.3, leak_r=11, z=8)
    trunk = P([(TX - 44, TB), (TX - 30, TB - 120), (TX - 26, TB - 260), (TX - 24, TB - 420), (TX - 14, TB - 540),
               (TX + 8, TB - 545), (TX + 20, TB - 420), (TX + 26, TB - 260), (TX + 30, TB - 120), (TX + 54, TB)], tension=0.7)
    br2 = union(stroke_path(P([(TX + 4, TB - 330), (TX + 120, TB - 470), (TX + 190, TB - 520)], closed=False), 18),
                stroke_path(P([(TX - 10, TB - 360), (TX - 70, TB - 520)], closed=False), 16))
    tr.paper(union(trunk, br2), '#6E6A52')
    tr.paper(P([(TX + 4, TB - 10), (TX + 10, TB - 200), (TX + 8, TB - 400), (TX + 18, TB - 400), (TX + 26, TB - 200), (TX + 40, TB - 10)],
               tension=0.8), '#E2DCCB', mode='mul')
    crown = []
    rng = np.random.default_rng(3)
    cc = [(TX - 120, 430, 170), (TX + 60, 380, 200), (TX + 230, 460, 160), (TX - 20, 260, 170), (TX + 170, 270, 150),
          (TX - 220, 320, 130), (TX + 300, 340, 120), (TX + 70, 170, 130), (TX - 140, 190, 110)]
    for i, (x, y, r) in enumerate(cc):
        crown.append(blob(x, y, r * 1.05, r * 0.88, n=9, irr=0.08, seed=40 + i))
    cr = union(*crown)
    tr.paper(cr, '#8FC38A')
    for i in range(5):
        x = TX + rng.uniform(-200, 250); y = rng.uniform(220, 470)
        tr.paper(op(blob(x, y, 120, 90, n=8, irr=0.1, seed=60 + i), cr, 'inter'), '#E0EDD8', mode='mul')
    for i in range(70):                                        # yaprak yarıkları
        a = rng.uniform(0, 2 * math.pi); rd = rng.uniform(0.2, 0.95)
        x = TX + 40 + math.cos(a) * 330 * rd; y = 330 + math.sin(a) * 230 * rd
        tr.hole(leaf(x, y, 22, 8, math.degrees(a) + rng.uniform(-30, 30)), strength=0.95, color='#FFF7DE')
    for i in range(16):                                        # çiçekler
        a = rng.uniform(0, 2 * math.pi); rd = rng.uniform(0.3, 0.95)
        cicek(tr, TX + 40 + math.cos(a) * 320 * rd, 330 + math.sin(a) * 220 * rd, rng.uniform(9, 13), petal='#FFF8F2',
              center='#F0C2BA', core='#F2CF72', rot=a)
    tr.pivot = (TX, TB)
    tr.anim = lambda t: {'rot': 0.6 * math.sin(2 * math.pi * t / 3.6), 'pivot': (TX, TB)}
    L.append(tr)
    # konulacak dal (soldan uzanır)
    BJ = (TX - 22, TB - 250)                                   # dalın gövdeye bağlandığı yer
    BP = (1200.0, 742.0)                                       # konma noktası (dal üstü)
    bl = Layer('d_dal', (980, 600, 1460, 830), res=1.6, depth=0.62, zpar=0.3, edge=0.6, leak=0.45, leak_r=9, z=7.5)
    brp = P([(BJ[0], BJ[1] - 14), (1320, 742), (1200, 736), (1110, 722), (1052, 700), (1046, 708), (1108, 734),
             (1200, 752), (1320, 760), (BJ[0], BJ[1] + 16)], tension=0.8)
    bl.paper(brp, '#6E6A52')
    bl.paper(stroke_path(P([(1110, 728), (1088, 700), (1080, 684)], closed=False), 5), '#6E6A52')
    for (x, y, a) in ((1072, 690, -40), (1094, 676, -70), (1060, 706, 200), (1150, 736, 240), (1260, 744, 120), (1135, 722, -50)):
        bl.paper(leaf(x, y, 34, 13, a), '#8FC38A')
        bl.hole(stroke_path(P([(x - 10 * math.cos(math.radians(a)), y - 10 * math.sin(math.radians(a))),
                               (x + 10 * math.cos(math.radians(a)), y + 10 * math.sin(math.radians(a)))], closed=False), 1.0),
                strength=0.8, color='#FFF7DE')
    bl.parent = tr
    def dal_anim(t):
        d = 0.0
        if t > T_LAND:
            u = t - T_LAND; d += 2.2 * math.exp(-u * 3.2) * math.sin(u * 13.0)
        if t > T_OFF:
            u = t - T_OFF; d -= 1.6 * math.exp(-u * 3.0) * math.sin(u * 12.0)
        return {'rot': -d + 0.4 * math.sin(2 * math.pi * t / 2.9), 'pivot': BJ}
    bl.anim = dal_anim
    L.append(bl)

    # süzülen çiçek yaprakları (seyrek, yavaş; bant üstünde kalır)
    rng = np.random.default_rng(404)
    for i in range(26):
        pl = Layer(f'd_yaprak{i}', (-14, -14, 14, 14), res=2.0, depth=0.62, zpar=0.3, edge=0.5, leak=0.0, tex_amp=0.03, z=8.6)
        pl.paper(leaf(0, 0, 13, 7, 0), '#FFF4F0')
        pl.paper(leaf(2, 0, 6, 3, 0), '#F2D2CC', mode='mul')
        pl.finalize(levels=2)
        x0 = rng.uniform(100, 2400); y0 = rng.uniform(0, 1); per = rng.uniform(15, 22); ph = rng.uniform(0, 6.28)
        vx = rng.uniform(10, 22); spn = rng.uniform(2.2, 3.4)
        def pa(t, x0=x0, y0=y0, per=per, ph=ph, vx=vx, spn=spn):
            u = (y0 + (t - T0) / per) % 1.0
            return {'tx': x0 + vx * (t - T0) + 26 * math.sin(2 * math.pi * t / spn + ph), 'ty': 160 + 720 * u,
                    'rot': 50 * math.sin(2 * math.pi * t / (spn * 0.8) + ph), 'sy': 0.55 + 0.45 * math.cos(2 * math.pi * t / spn + ph),
                    'pivot': (0, 0)}
        def pal(t, y0=y0, per=per):
            u = (y0 + (t - T0) / per) % 1.0
            return min(1.0, u / 0.12, (1 - u) / 0.12) * 0.9
        pl.anim = pa; pl.alpha_fn = pal
        L.append(pl)

    # ön plan: koyu yeşil zemin (mana bandı sakin)
    fg = Layer('d_on', (-500, 900, 3200, 2700), res=0.7, depth=0.85, zpar=0.42, edge=0.55, leak=0.3, leak_r=10, z=12)
    rgf = ridge(-500, 3200, 1004, (10, 5, 2), (0.004, 0.013, 0.04), (0.4, 1.8, 0.9), 2700)
    fg.paper(rgf, '#4B6A51')
    fg.paper(ridge(-500, 3200, 1090, (12, 5), (0.003, 0.012), (2.2, 0.3), 2700), '#43604A', mode='mul')
    fg.paper(ridge(-500, 3200, 1420, (16, 6), (0.003, 0.01), (0.6, 2.2), 2700), '#3C5643', mode='mul')
    rng = np.random.default_rng(21)
    for k in range(34):
        x = rng.uniform(-450, 3150)
        ot(fg, x, 1006 + 5 * math.sin(x * 0.004 + 0.4), rng.uniform(26, 48), 5, '#4B6A51', seed=k + 300)
    for k in range(10):
        x = rng.uniform(-400, 3100)
        cicek(fg, x, 990 + rng.uniform(-4, 6), rng.uniform(7, 10), petal='#EDE7DC', center='#C9A49C', core='#D6B460', rot=rng.uniform(0, 1))
    L.append(fg)

    # sürü: beyaz kuşlar, uzakta yatay yaylarla süzülür
    FD, FZ = 0.5, 0.25
    flock = []
    slots = [(0, 0), (-95, 52), (-160, -40), (-245, 64), (-290, -18), (-330, 34), (-70, -66)]
    FX0, FY0, FV = 1860.0, 745.0, 14.0
    def flock_pt(i, t):
        ox, oy = slots[i]
        x = FX0 + ox + FV * (t - T0) + 10 * math.sin(t * 0.7 + i)
        y = FY0 + oy + 26 * math.sin(2 * math.pi * (t - T0) / 7.5 + i * 0.6) + 6 * math.sin(t * 1.3 + i * 2)
        return x, y
    for i in range(len(slots)):
        fb = Kus(f'd_suru{i}', res=1.0, depth=FD, zpar=FZ, z=7.0 + i * 0.01, edge=0.5, tone='#FFFFFF', far='#EEF1F5',
                 detail=False)
        sc = 0.58 + 0.05 * ((i * 3) % 4)
        def place(t, i=i, sc=sc):
            x, y = flock_pt(i, t); x2, y2 = flock_pt(i, t + 0.1)
            r = max(-12, min(12, math.degrees(math.atan2(y2 - y, x2 - x)) * 0.6))
            return {'tx': x, 'ty': y, 's': sc, 'rot': r, 'pivot': (0, 0)}
        def wfn(t, i=i):
            c = (t / 3.2 + i * 0.37) % 1.0                    # süzülme + ara ara kanat çırpma
            w = 0.5 - 0.5 * math.cos(2 * math.pi * min(1.0, c / 0.35)) if c < 0.35 else 0.0
            return blendw(GLIDE, flap(t, 0.42, 0.7, i * 0.2), w)
        fb.setup(place, wfn)
        flock.append(fb)
        L += fb.layers()

    # ================= hücre (yakın; kendi itişiyle pencereden geçilir)
    cell_vis = lambda t: t < 21.85
    wl = Layer('d_duvar', (-40, -40, 1120, 1960), res=1.45, depth=1.0, zpar=0.0, edge=0.7, leak=0.0, tex_amp=0.12, z=20)
    WIN = arch(330, 750, 1000, 330, 'round')
    OUT = arch(300, 780, 1030, 300, 'round')
    wl.paper(rect(-40, -40, 1120, 1960), '#57504A', grad=lambda yy, xx: mix(hexc('#3E3732'), hexc('#7C7064'),
             np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 640) / 600) ** 2))[..., None] * 0.9))
    derz(wl, -40, 1120, -40, 1040, 104, 52, 0.17, skip=lambda x0, x1, y: x1 > 286 and x0 < 794 and y > 284)
    derz(wl, -40, 1120, 1404, 1960, 104, 52, 0.12)
    wl.cut(OUT)
    wl.paper(op(OUT, WIN, 'diff'), '#8C8173')                                   # pencere iç yüzü (duvar kalınlığı)
    wl.paper(op(OUT, arch(312, 768, 1030, 312, 'round'), 'diff'), '#776D61', mode='mul')
    wl.paper(rect(270, 1000, 810, 1040, 4), '#5E554C')                          # eşik taşı (bantta sakin)
    wl.paper(rect(270, 1034, 810, 1046, 3), '#9A9088', mode='mul')
    for x in (470.0, 618.0):                                                     # demir parmaklıklar
        wl.paper(rect(x - 7, 300, x + 7, 1004, 3), '#211C1C')
    wl.paper(rect(330, 556, 750, 568, 3), '#211C1C')
    for x in (470.0, 618.0):
        wl.paper(rect(x - 10, 553, x + 10, 571, 3), '#2A2424')
    # kafes askısı (duvardan çıkan demir kol)
    wl.paper(stroke_path(P([(230, 400), (300, 400), (405, 400)], closed=False), 7), '#211C1C')
    wl.paper(stroke_path(P([(240, 400), (262, 446), (300, 404)], closed=False), 5), '#211C1C')
    wl.paper(rect(222, 384, 240, 416, 3), '#211C1C')
    wl.paper(stroke_path(P([(405, 400), (405, 432)], closed=False), 3), '#211C1C')
    wl.finalize(levels=3)
    wl.anim = cell_anim; wl.visible = cell_vis
    L.append(wl)
    CAGE_CX, CAGE_TOP, CAGE_BASE, CAGE_W = 405.0, 446.0, 770.0, 168.0
    kb = Layer('d_kafes_arka', (300, 420, 510, 800), res=2.2, depth=1.0, zpar=0.0, edge=0.5, leak=0.0, z=21)
    kf = Layer('d_kafes_on', (300, 420, 510, 800), res=2.2, depth=1.0, zpar=0.0, edge=0.5, leak=0.0, z=26)
    kd = Layer('d_kafes_kapi', (380, 630, 510, 790), res=2.2, depth=1.0, zpar=0.0, edge=0.5, leak=0.0, z=27)
    dx0, dx1, dy0 = kafes(kb, kf, kd, CAGE_CX, CAGE_TOP, CAGE_BASE, CAGE_W)
    for l in (kb, kf, kd):
        l.finalize(levels=3); l.anim = cell_anim; l.visible = cell_vis
    kd.anim = lambda t: {'s': cell_s(t), 'pivot': PIV, 'ty': -98 * door(t)}
    L += [kb, kf, kd]

    # ================= ana kuş (ekran uzayında yol; hücre/dal ile bağlı)
    bird = Kus('d_kus', res=2.2, depth=1.0, zpar=0.0, z=23.5)   # arka teller (21) ile ön teller (26) arasında
    PERCH = (CAGE_CX + 10, CAGE_BASE - 58 - 15)                # tünekte gövde ortası (hücre koord.)
    SILL = (dx0 + 30, CAGE_BASE - 14)

    def to_screen_cell(t, x, y):
        cs = CAM.state(t)
        M = M_view(cs, 1.0, 0.0) @ M_cell(t)
        v = M @ np.array([x, y, 1.0]); return v[0], v[1], M[0, 0]

    def branch_screen(t):
        cs = CAM.state(t)
        M = M_view(cs, 0.62, 0.3) @ M_world(bl, t)
        v = M @ np.array([BP[0], BP[1], 1.0])
        return v[0], v[1], math.sqrt(abs(np.linalg.det(M[:2, :2])))

    def flock_slot_screen(t):
        cs = CAM.state(t)
        x, y = flock_pt(0, t); x -= 175; y += 78
        M = M_view(cs, FD, FZ)
        v = M @ np.array([x, y, 1.0]); return v[0], v[1], M[0, 0]

    SIG_CAGE = 0.56
    def cage_pos(t):
        """kafes içi: tünekte, 19,35–19,95 huzursuz çırpınma, 20,28–20,45 kapı eşiğine sıçrama."""
        x, y = PERCH
        if 19.35 < t < 19.95:
            u = (t - 19.35) / 0.6
            x += 9 * math.sin(u * math.pi * 3.0) * math.sin(u * math.pi)
            y -= 70 * math.sin(u * math.pi) ** 0.8 + 10 * math.sin(u * math.pi * 6) * math.sin(u * math.pi)
        hop = seg(t, 20.26, 20.44)
        x = lerp(x, SILL[0], hop); y = lerp(y, SILL[1], hop) - 34 * math.sin(math.pi * hop)
        return x, y

    # serbest uçuş yolu (ekran): anahtar noktalar
    FREE = [(20.62, 500, 720, 0.74), (21.0, 548, 640, 0.76), (21.5, 584, 590, 0.78), (22.0, 604, 584, 0.8),
            (22.45, 604, 600, 0.8), (23.1, 676, 560, 0.84), (23.8, 690, 590, 0.86), (24.4, 610, 650, 0.88)]
    FT = np.array([k[0] for k in FREE])
    def free_pos(t):
        xs_ = np.array([k[1] for k in FREE]); ys_ = np.array([k[2] for k in FREE]); ss_ = np.array([k[3] for k in FREE])
        # Catmull-Rom benzeri yumuşak: kübik Hermite (np.interp + düzeltme yerine basit spline)
        return _spline(FT, xs_, t), _spline(FT, ys_, t), float(np.interp(t, FT, ss_))

    SIG_LAND = 0.84
    def bird_xyz(t):
        if t < 20.62:
            x, y = cage_pos(t)
            X, Y, sc = to_screen_cell(t, x, y)
            S = SIG_CAGE * sc
            if t > 20.44:                                         # eşikten çıkış: serbest yola bağlan
                w = seg(t, 20.44, 20.62)
                X2, Y2 = lerp(X, 500, w), lerp(Y, 720, w) - 10 * math.sin(math.pi * w)
                return X2, Y2, lerp(S, 0.74, w)
            return X, Y, S
        if t < T_LAND:
            X, Y, S = free_pos(min(t, 24.4))
            bx, by, bs = branch_screen(t)
            w = seg(t, 24.15, T_LAND)
            Yb = by - 16 * SIG_LAND
            return lerp(X, bx, w), lerp(Y, Yb, w) - 26 * math.sin(math.pi * w) * (1 - w), lerp(S, SIG_LAND, w)
        bx, by, bs = branch_screen(t)
        bs0 = branch_screen(T_LAND)[2]
        S = SIG_LAND * bs / bs0
        X, Y = bx, by - 16 * S
        if t > T_OFF:
            fx, fy, fs = flock_slot_screen(t)
            w = seg(t, T_OFF, T_JOIN, lambda x: ease_io(x, 0.3))
            arc = -110 * math.sin(math.pi * min(1, w)) * (1 - w * 0.5)
            return lerp(X, fx, w), lerp(Y, fy, w) + arc, lerp(S, 0.64 * fs, w)
        return X, Y, S

    def bird_rot(t):
        if T_LAND + 0.5 < t < T_OFF:
            return 0.0
        X0, Y0, _ = bird_xyz(t - 0.04); X1, Y1, _ = bird_xyz(t + 0.04)
        d = math.degrees(math.atan2(Y1 - Y0, max(1e-3, X1 - X0))) if abs(X1 - X0) + abs(Y1 - Y0) > 0.4 else 0.0
        r = max(-24, min(24, d * 0.55))
        if T_LAND - 0.1 < t < T_LAND + 0.5:                       # konuşta gövde hafif kalkar, sonra oturur
            u = (t - (T_LAND - 0.1)) / 0.6
            r = lerp(r, -14 * math.sin(math.pi * u), min(1, u * 3)) * (1 - seg(t, T_LAND + 0.3, T_LAND + 0.5))
        return r

    def place(t):
        X, Y, sg = bird_xyz(t)
        cx, cy, Z, k = CAM.state(t)
        bob = 0.0
        if T_LAND + 0.5 < t < T_OFF:
            bob = 0.6 * math.sin(2 * math.pi * t / 2.6)
        return {'tx': (X - 540) / Z + cx, 'ty': (Y - 960) / Z + cy + bob, 's': sg / Z, 'rot': bird_rot(t), 'pivot': (0, 0)}

    def wings(t):
        if t < 19.35:
            return FOLD
        if t < 19.95:                                             # kafeste çırpınma
            w = seg(t, 19.35, 19.45) * (1 - seg(t, 19.85, 19.95))
            return blendw(FOLD, flap(t, 0.16, 1.0), w)
        if t < 20.26:
            return FOLD
        if t < T_LAND - 0.45:
            w = seg(t, 20.26, 20.4)
            g = seg(t, 23.0, 23.5) * (1 - seg(t, 23.9, 24.2))        # ağaca dönerken kısa süzülme
            f = blendw(flap(t, 0.24, 1.0), GLIDE, g)
            return blendw(FOLD, f, w)
        if t < T_LAND + 0.5:                                      # konuş: kanatlar açılıp frenler, sonra toplanır
            u = (t - (T_LAND - 0.45)) / 0.95
            up = (40.0 + 6 * math.sin(t * 30), 10.0)
            if u < 0.55:
                return blendw(flap(t, 0.24, 1.0), up, seg(u, 0.0, 0.3))
            return blendw(up, FOLD, seg(u, 0.55, 1.0))
        if t < T_OFF:
            return (FOLD[0] + 1.2 * math.sin(2 * math.pi * t / 2.6), FOLD[1])
        w = seg(t, T_OFF, T_OFF + 0.12)
        g = seg(t, 29.1, 29.5)
        return blendw(FOLD, blendw(flap(t, 0.24, 1.0), flap(t, 0.42, 0.7), g), w)

    bird.setup(place, wings)
    L += bird.layers()

    # ön plan otları (salınır; en önde)
    rng = np.random.default_rng(8)
    for k, (x0, yb, n, h) in enumerate(((60, 1960, 10, 380), (1020, 1960, 9, 400), (300, 1990, 5, 230), (820, 1990, 6, 250))):
        o = Layer(f'd_ot{k}', (x0 - 220, yb - 460, x0 + 220, yb + 40), res=0.9, depth=1.0, zpar=0.0, edge=0.45, leak=0.25,
                  leak_r=8, z=40 + k)
        ot(o, x0, yb, h, n, '#26382C', seed=k + 70, spread=120)
        for j in range(2):
            cx_ = x0 + rng.uniform(-90, 90); cy_ = yb - h * rng.uniform(0.55, 0.85)
            o.paper(stroke_path(P([(cx_, cy_), (cx_ + rng.uniform(-10, 10), yb)], closed=False), 3), '#26382C')
            cicek(o, cx_, cy_, 18, petal='#DCD8CE', center='#B9958D', core='#BE9B4E', rot=rng.uniform(0, 1), glow=0.0)
        ph = rng.uniform(0, 6.28); per = rng.uniform(2.6, 3.4)
        o.anim = (lambda ph, per, pv: (lambda t: {'rot': 1.6 * math.sin(2 * math.pi * t / per + ph), 'pivot': pv}))(ph, per, (x0, yb))
        o.visible = lambda t: t > 21.2                     # bahçeye geçildikten sonra
        o.alpha_fn = lambda t: seg(t, 21.2, 21.9)
        L.append(o)

    for l in L:
        if l.levels is None: l.finalize(levels=3)

    def backlight(t, cs):
        # sabah: ufukta (orta-üst) en aydınlık; üst ve alt daha sakin; yukarıdan inen ışık yok
        BL = bl_grad((0.86, 0.89, 0.95), (0.42, 0.43, 0.41), mid=(0.97, 0.93, 0.84), midy=0.36)
        # mana bandı: 1040–1380 arası biraz daha sakin
        yb = motor._BYY
        band = np.clip(1 - np.abs(yb - 1210) / 260, 0, 1) ** 1.2
        BL = BL * (1 - 0.18 * band)[..., None]
        return BL.astype(np.float32)

    sc = Scene('D', T0, T1, CAM, backlight, L)
    sc.bloom = (0.9, 0.28)
    sc.bird = bird; sc.bird_xyz = bird_xyz
    return sc

def _spline(T, V, t):
    """Kübik Hermite (Catmull-Rom teğetleri) ile yumuşak ara değer."""
    if t <= T[0]: return float(V[0])
    if t >= T[-1]: return float(V[-1])
    i = int(np.searchsorted(T, t) - 1)
    def m(j):
        if j <= 0: return (V[1] - V[0]) / (T[1] - T[0])
        if j >= len(T) - 1: return (V[-1] - V[-2]) / (T[-1] - T[-2])
        return (V[j + 1] - V[j - 1]) / (T[j + 1] - T[j - 1])
    h = T[i + 1] - T[i]; u = (t - T[i]) / h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return float(h00 * V[i] + h10 * h * m(i) + h01 * V[i + 1] + h11 * h * m(i + 1))
