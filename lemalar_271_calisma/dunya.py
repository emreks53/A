# Videonun tek dünyası: nehir vadisi. Karşı kıyı bahar (gençlik), beri kıyı sonbahar (ihtiyarlık), nehir zaman.
# Bütün planlar bu öğeleri ve hareket yardımcılarını kullanır.
import numpy as np, math, cv2
from boya import *
from ogeler import *
from motor import ease, ease_io, ease_out, overshoot, lerp

# ======================================================================= boyalı öğeler
def karsi_kiyi(tv):
    xx, yy = tv.XY()
    poly = np.array([(-300, 668), (0, 662), (300, 666), (700, 660), (1000, 664), (1400, 658), (1400, 860), (-300, 860)])
    t = np.clip((yy - 660) / 200, 0, 1)
    model = renk_rampa(t, ['#A9D47C', '#79B65C', '#5C9A50', '#4B8748'], [0, 0.15, 0.45, 1.0])
    # ağacın gölgesi (ışık sağ üstten → gölge sola-aşağı)
    g = np.exp(-(((xx - 585) / 120) ** 2 + ((yy - 722) / 14) ** 2))
    model = model * (1 - 0.32 * g)[..., None]
    tv.boya(tv.maske_poly(poly, titreme=1.0), model, aci=0.0, boylar=((12, 60, 1.0), (7, 32, 0.8)), jit=0.016, aci_jit=0.06, seed=7)
    # uzakta küçük çiçekli çalılar (hava perspektifiyle soluk)
    rng = np.random.default_rng(71)
    for x in (-180, 70, 180, 300, 880, 1010, 1150, 1290):
        y = 668 + rng.uniform(-2, 4); r = rng.uniform(16, 26)
        lob = lob_bulutu(x, y - r * 0.6, r * 1.3, r * 0.7, 9, r * 0.35, r * 0.6, seed=int(x) + 900)
        tac(tv, [(x, y - r * 0.55, r)], ['#6E9E77', '#8DBB86', '#C9DDB6', '#EEF2DF'] if x % 3 else ['#9C8FA9', '#D5A9BC', '#F1CFD9', '#FFF1F1'],
            seed=int(x) + 901, en=5, kuru=0.4)
    # çimen ve çiçek benekleri
    m = tv.maske_poly(poly, titreme=0)
    cicek_beneği(tv, m * (yy > 672) * (yy < 712), ['#FFF6EE', '#F7D3DD', '#F6E7A6'], yog=0.22, seed=72, boy=2.0)

TAC_KUME = dict(
    orta=[(620, 362, 116), (608, 300, 82), (676, 318, 62)],
    sol=[(505, 420, 94), (452, 478, 56), (560, 468, 82), (548, 372, 60)],
    sag=[(738, 420, 94), (690, 474, 80), (792, 480, 56), (705, 368, 60)])
TAC_KUTU = dict(orta=(470, 180, 770, 500), sol=(370, 290, 680, 580), sag=(570, 290, 880, 580))
GENCLIK_RENK = ['#A07AA0', '#DDA0B8', '#F4CCD8', '#FFF4F2']

def genclik_tac(tv, ad):
    m = tac(tv, TAC_KUME[ad], GENCLIK_RENK, seed={'orta': 40, 'sol': 41, 'sag': 42}[ad], en=7.5, kuru=1.2, delik=0.0)
    # taze yeşil yaprak lekeleri ve açık çiçek benekleri
    xx, yy = tv.XY()
    hb = yukseklik(tv, TAC_KUME[ad]); isik = normal_isik(tv, hb, ISIK, 6)
    cicek_beneği(tv, m, ['#7FB062', '#6A9E58'], yog=0.07, seed=91, boy=3.0, isik_maske=(1 - isik) ** 2)
    cicek_beneği(tv, m, ['#FFFFFF', '#FFF0F3', '#FBE1E8'], yog=0.32, seed=92, boy=2.4, isik_maske=isik ** 2.2)

def genclik_agaci_govde(tv):
    sol = bezier(np.array([(588, 716), (594, 650), (588, 580), (566, 510)]), 30)
    sag = bezier(np.array([(636, 716), (628, 650), (636, 580), (660, 510)]), 30)
    # kök genişlemesi
    govde(tv, np.vstack([[(578, 724)], sol]), np.vstack([[(648, 724)], sag]), '#7A5440', '#43302A', seed=8)
    for p, en in [([(588, 585), (540, 520), (498, 462), (470, 430)], 13), ([(632, 585), (690, 520), (735, 470), (760, 440)], 13),
                  ([(610, 560), (614, 470), (608, 400), (602, 330)], 14), ([(600, 500), (560, 430), (548, 380)], 8),
                  ([(625, 495), (670, 420), (700, 380)], 8)]:
        dal(tv, np.array(p, np.float32), en, '#4A332A', seed=int(p[0][0]) + en)
    # kökte yumuşak gölge ve otlar
    cimen_kumesi(tv, 612, 722, 90, 16, ['#5E9E50', '#4E8A45', '#79B260'], n=26, seed=81, egim=0.1)

def nehir_ciz(tv, yansima=True, renk_ust='#94C6E2', renk_alt='#3E7FA8'):
    poly = np.array([(-300, 735), (200, 730), (700, 733), (1400, 728), (1400, 1060), (-300, 1060)])
    xx, yy = tv.XY()
    t = np.clip((yy - 730) / 170, 0, 1)
    model = renk_rampa(t, [renk_ust, '#6FA6CB', renk_alt])
    if yansima:
        # karşı kıyı çayırının ve ağacın yansıması (yumuşak, yatay)
        g = np.exp(-((xx - 612) / 150) ** 2) * np.exp(-((yy - 765) / 34) ** 2)
        model = mix(model, hexrgb('#E7B9CB'), (0.55 * g)[..., None])
        band = np.exp(-((yy - 738) / 7) ** 2)
        model = mix(model, hexrgb('#7EB16A'), (0.45 * band)[..., None])
    tv.boya(tv.maske_poly(poly, titreme=0.6), model, aci=0.0, boylar=((9, 80, 1.0), (5, 44, 0.8)), jit=0.014, aci_jit=0.03, yay=0.04, seed=11)

def beri_kiyi(tv, renkler=('#B8915A', '#9C7444', '#86623B', '#6E5033', '#584129'), duraklar=(0, 0.12, 0.3, 0.62, 1.0)):
    xx, yy = tv.XY()
    ust = bezier(np.array([(-300, 896), (60, 884), (380, 874), (700, 880), (1000, 872), (1400, 884)]), 60)
    poly = np.vstack([ust, [(1400, 2300), (-300, 2300)]])
    t = np.clip((yy - 875) / 1100, 0, 1)
    model = renk_rampa(t, list(renkler), list(duraklar))
    n = vnoise(tv.H, tv.W, 160 * tv.olcek, 5, 2)
    model = model * (0.95 + 0.1 * n)[..., None]
    # kıyı dudağı: suya bakan koyu toprak kenar
    lip = np.exp(-((yy - (np.interp(xx, ust[:, 0], ust[:, 1]) + 6)) / 7) ** 2)
    model = mix(model, hexrgb('#5B4331'), (0.55 * lip)[..., None])
    m = tv.maske_poly(poly, titreme=0.8)
    tv.boya(m, model, aci=-0.03, boylar=((16, 110, 1.0), (9, 60, 0.85)), jit=0.016, aci_jit=0.05, yay=0.06, seed=12)
    # dökülmüş yapraklar ve kuru ot lekeleri (yoğunluk aşağı doğru artar)
    rng = np.random.default_rng(13)
    for i in range(380):
        x = rng.uniform(-280, 1380); y = 890 + (rng.uniform(0, 1) ** 0.75) * 1380
        if 1080 < y < 1340 and rng.random() < 0.7: continue   # mana bandı sakin kalsın
        c = hexrgb(['#C7853A', '#A8642C', '#D9A24E', '#8E5A2E', '#B9803F'][rng.integers(5)]) * rng.uniform(0.85, 1.05)
        s = 2.2 + (y - 880) / 260
        a = rng.uniform(0, 6.28)
        pts = np.array([(x - math.cos(a) * s * 2, y - math.sin(a) * s * 0.8), (x + math.cos(a) * s * 2, y + math.sin(a) * s * 0.8)])
        tv.cizgi(pts, s * 1.3, c, alfa=0.9, incel=True, seed=i + 500)

def zemin_ayrinti(tv, seed=14, y0=1380, y1=1760):
    rng = np.random.default_rng(seed)
    for i in range(9):
        x = rng.uniform(-200, 1250); y = rng.uniform(y0, y1)
        cimen_kumesi(tv, x, y, rng.uniform(50, 110), rng.uniform(40, 80), ['#B08A4E', '#94713E', '#7C5E34', '#C49A5A'], n=int(rng.integers(14, 26)), seed=700 + i, egim=rng.normal(0, 0.2))
    for i in range(6):
        x = rng.uniform(-150, 1200); y = rng.uniform(y0, y1 + 100); w = rng.uniform(26, 60)
        kaya(tv, x, y, w, w * 0.45, seed=750 + i, renk='#8C877A', renk_k='#5D5A52')

def kuru_ot(tv, x, y, i):
    cimen_kumesi(tv, x, y, 300, 260, ['#C9A162', '#A9823F', '#8C6A36', '#D8B676', '#7A5A30'], n=70, seed=600 + i, egim=0.15 * (1 if i % 2 else -1))

def dallanma(tv, p, aci, boy, en, derin, rng, renk, out):
    """Özyinelemeli çıplak dal: uçlara doğru incelen, hafif kıvrık."""
    n = 4; pts = [p]; a = aci
    for i in range(n):
        a += rng.normal(0, 0.16)
        q = (pts[-1][0] + math.cos(a) * boy / n, pts[-1][1] + math.sin(a) * boy / n); pts.append(q)
    tv.cizgi(bezier(np.array(pts), 16), en, renk * rng.uniform(0.92, 1.06), incel=True, seed=int(rng.integers(1 << 30)))
    out.append(pts[-1])
    if derin <= 0: return
    k = 2 if derin > 1 else int(rng.integers(2, 4))
    for j in range(k):
        t = rng.uniform(0.45, 0.95); i = int(t * n)
        dal_a = a + rng.choice([-1, 1]) * rng.uniform(0.35, 0.75) - 0.12
        dallanma(tv, pts[i], dal_a, boy * rng.uniform(0.5, 0.72), en * 0.62, derin - 1, rng, renk, out)

def sonbahar_agaci(tv):
    """Sağ kenarda çıplak, yaşlı sonbahar ağacı: gövde kadrajın dışına uzanır, ince dallar, seyrek kuru yapraklar."""
    sol = bezier(np.array([(1004, 2000), (996, 1600), (976, 1200), (962, 900), (948, 640), (930, 300), (918, -120)]), 60)
    sag = bezier(np.array([(1086, 2000), (1068, 1600), (1040, 1200), (1020, 900), (1000, 640), (978, 300), (962, -120)]), 60)
    rng = np.random.default_rng(57); uclar = []
    renk = hexrgb('#433530')
    for (p, a, L, e, dr) in [((958, 700), math.radians(-115), 190, 12, 3), ((968, 560), math.radians(-80), 200, 11, 3),
                             ((952, 440), math.radians(-105), 170, 10, 2), ((990, 520), math.radians(-45), 160, 9, 2), ((940, 200), math.radians(-140), 200, 10, 3),
                             ((975, 880), math.radians(-150), 120, 8, 2), ((945, 90), math.radians(-120), 160, 9, 2)]:
        dallanma(tv, p, a, L, e, dr, rng, renk, uclar)
    govde(tv, sol, sag, '#6E5545', '#3A2C26', seed=50, isik_sag=True)
    # yaşlı kabuk çizgileri
    for i in range(14):
        y0 = rng.uniform(500, 1950); x0 = np.interp(y0, sol[::-1, 1], sol[::-1, 0]) + rng.uniform(12, 60)
        tv.cizgi(np.array([(x0, y0), (x0 - 3, y0 + rng.uniform(40, 110))]), 1.6, hexrgb('#2F2420'), alfa=0.5, seed=900 + i)
    # dal uçlarında tek tük kuru yaprak
    for i, (x, y) in enumerate(uclar):
        if rng.random() < 0.45:
            c = hexrgb(['#C7853A', '#A8642C', '#D9A24E'][int(rng.integers(3))])
            a = rng.uniform(0, 6.28)
            tv.cizgi(np.array([(x, y), (x + math.cos(a) * 9, y + 6 + math.sin(a) * 4)]), 5.5, c, alfa=0.95, seed=950 + i)

# ======================================================================= hareket yardımcıları
class Ornek:
    """Bir sprite katmanının tek bir parçacık örneği."""
    def __init__(self, k, anim, par=1.0):
        self.seviyeler, self.ox, self.oy = k.seviyeler, k.ox, k.oy
        self.par, self.anim, self.gorunur, self.ekran, self.ad = par, anim, None, False, k.ad

def sprite_yer(k, x, y, rot=0.0, s=1.0, alpha=1.0, par=1.0):
    im, o = k.seviyeler[0]
    cx = k.ox + im.shape[1] / o / 2; cy = k.oy + im.shape[0] / o / 2
    d = dict(dx=x - cx, dy=y - cy, rot=rot, px=cx, py=cy, sx=s, sy=s, alpha=alpha)
    return Ornek(k, lambda t, d=d: d, par)

def ruzgar(t, ani=((0.1, 1.0),)):
    """0..1 rüzgâr şiddeti: hafif taban + ani esintiler (kısa yükseliş, uzun sönüm)."""
    g = 0.25 + 0.08 * math.sin(t * 0.7)
    for (t0, a) in ani:
        if t >= t0: g += a * (1 - math.exp(-(t - t0) / 0.25)) * math.exp(-max(0, t - t0 - 0.3) / 1.6)
    return g

def tac_salinim(t, i, ruzgar=0.3, pivot=(612, 600)):
    a = (0.35 + 1.1 * ruzgar) * math.sin(t * 1.15 + i * 1.9) + 0.6 * ruzgar
    return dict(rot=a, px=pivot[0], py=pivot[1], dx=1.5 * ruzgar * math.sin(t * 0.9 + i))

def nefes(t, pivot, per=3.8, a=0.006):
    return dict(sy=1 + a * math.sin(2 * math.pi * t / per), px=pivot[0], py=pivot[1])

def bas_kalkar(t, t_ev, pivot, govde_an, sure=0.75, egik=8.0):
    """Arkadan bakışta: baş önce hafif eğik (aşağıda), t_ev'de yavaşça kalkar. Gövde nefesine eşlik eder."""
    u = ease_io((t - t_ev) / sure)
    sy = govde_an.get('sy', 1.0)
    dy = (pivot[1] - govde_an['py']) * (sy - 1) + egik * (1 - u)
    return dict(dy=dy, sy=1 - 0.03 * (1 - u), px=pivot[0], py=pivot[1])

def kus_ucusu(K, t, kuslar_, par=0.6, s=0.6):
    """kuslar_: [(t0, (x0,y0), (x1,y1))]: t0'da başlayıp 0,65 sn'de yay çizerek gelir, konar."""
    out = []
    for j, (t0, p0, p1) in enumerate(kuslar_):
        if t < t0: continue
        d = 0.65
        u = (t - t0) / d
        if u < 1:
            e = ease_out(u, 2.2)
            x = lerp(p0[0], p1[0], e); y = lerp(p0[1], p1[1], e) - 60 * math.sin(math.pi * e) * (1 - e)
            kan = 'yukari' if int((t - t0) / 0.06) % 2 == 0 else 'asagi'
            out.append((sprite_yer(K[kan], x, y, rot=-8 if p1[0] < p0[0] else 8, s=s, par=par), t))
        else:
            # konmuş: küçük sekmeler, ara sıra baş hareketi
            bob = 1.2 * max(0, math.sin((t - t0) * 2.3 + j)) ** 6
            out.append((sprite_yer(K['kon'], p1[0], p1[1] - bob, s=s, par=par), t))
    return out

def yaprak_dokulmesi(SP, t, kaynak, zemin, sabit=0.8, demet=(), seed=0, par=1.0, boy=1.0, ruz=None, t_min=-3, t_max=120):
    """Deterministik yaprak düşüşü. kaynak: (x0,y0,x1,y1) doğuş kutusu."""
    key = (id(SP), kaynak, zemin, sabit, tuple(demet), seed)
    if key not in _YD:
        rng = np.random.default_rng(seed); L = []
        tt = t_min
        while tt < t_max:
            tt += rng.exponential(1 / max(sabit, 1e-3)); L.append(tt)
        for (td, n) in demet:
            L += list(td + rng.uniform(0, 0.6, n))
        P = []
        for ts in sorted(L):
            P.append(dict(ts=ts, x=rng.uniform(kaynak[0], kaynak[2]), y=rng.uniform(kaynak[1] + (kaynak[3] - kaynak[1]) * 0.3, kaynak[3]),
                          vy=rng.uniform(26, 46), vx=rng.uniform(18, 46), f=rng.uniform(1.2, 2.4), ph=rng.uniform(0, 6.28),
                          k=int(rng.integers(len(SP))), r0=rng.uniform(0, 360), vr=rng.uniform(-90, 90), s=rng.uniform(0.75, 1.15) * boy))
        _YD[key] = P
    out = []
    for p in _YD[key]:
        a = t - p['ts']
        if a < 0 or a > 14: continue
        x = p['x'] + p['vx'] * a + 14 * math.sin(a * p['f'] + p['ph'])
        y = p['y'] + p['vy'] * a + 4 * math.sin(a * p['f'] * 2 + p['ph'])
        if y > zemin: continue
        al = min(1, a / 0.25) * min(1, (zemin - y) / 30)
        out.append((sprite_yer(SP[p['k']], x, y, rot=p['r0'] + p['vr'] * a, s=p['s'] * (0.85 + 0.15 * math.sin(a * p['f'] * 1.7 + p['ph'])),
                               alpha=al, par=par), t))
    return out
_YD = {}

def su_isiltisi(SP, t, kutu, n=40, seed=0, par=0.75, hiz=9.0):
    rng = np.random.default_rng(seed)
    xs = rng.uniform(kutu[0], kutu[2], n); ys = rng.uniform(kutu[1], kutu[3], n)
    per = rng.uniform(2.0, 4.0, n); ph = rng.uniform(0, 1, n); sc = rng.uniform(0.7, 1.5, n)
    out = []
    for i in range(n):
        u = (t / per[i] + ph[i]) % 1.0
        al = math.sin(math.pi * u) ** 2 * 0.85
        if al < 0.03: continue
        dep = (ys[i] - kutu[1]) / (kutu[3] - kutu[1])
        out.append((sprite_yer(SP, xs[i] + hiz * t * (0.6 + dep), ys[i], s=sc[i] * (0.7 + 0.6 * dep), alpha=al, par=par), t))
    return out
