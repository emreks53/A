# ogeler.py — Delâil dünyasının öğeleri (gök, bulut, selvi, çiçekler, Ravza, kapı, duvar, su, çimen…)
import math, numpy as np, skia
from stil import *

# ---------------------------------------------------------------- gök
def gok(k, x0, y0, x1, y1, renk='gok', vurus=17, aci=-0.21, ust_koyu=0.0):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, renk, mod='yatay', vurus_w=vurus, aci=aci, sapma=0.085, yogunluk=2.8, uzunluk=(9, 20),
           koyu='lapis', acik='gok_acik', seyrek=0.045, alfa=(0.45, 0.85))
    if ust_koyu > 0:
        sh = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y0 + (y1 - y0) * 0.5)],
                                            [col((40, 70, 130, int(255 * ust_koyu))), col((40, 70, 130, 0))])
        k.c.drawRect(skia.Rect(x0, y0, x1, y1), skia.Paint(Shader=sh))

# ---------------------------------------------------------------- bulut kurdelesi
def _spiral(E, yon_x, yukari, R0, tur=1.15, n=26):
    """E noktasından yon_x yönünde akıp yukarı kıvrılan sarmal (E dahil değil)"""
    cx, cy = E[0], E[1] - yukari * R0
    th0 = math.pi / 2 * yukari
    out = []
    for i in range(1, n + 1):
        u = i / n
        th = th0 - yon_x * yukari * u * tur * 2 * math.pi
        R = R0 * (1 - 0.55 * u)
        out.append((cx + R * math.cos(th), cy + R * math.sin(th) * 1.0))
    return out

def bulut(k, x, y, L, t=16, ayna=False, seed=0):
    """örnek görseldeki kurdele: soldan sağa yükselen dalga; sol uç aşağı, sağ uç yukarı kıvrılır. ayna=True: yatay aynası
    (örnekte iki biçim birlikte kullanılır). Altın kontur. (x,y) orta"""
    r = np.random.default_rng(seed)
    n = 48; body = []
    ph = r.uniform(-0.035, 0.035); A = t * r.uniform(0.95, 1.25)
    for i in range(n):
        u = i / (n - 1)
        body.append(((u - 0.5) * L, A * math.cos(2 * math.pi * (u - 0.36 - ph) / 0.70) * math.sin(math.pi * u) ** 0.8))
    R0 = t * r.uniform(0.88, 1.0)
    sag = _spiral(body[-1], +1, +1, R0, tur=0.92)
    sol = _spiral(body[0], -1, -1, R0 * 0.95, tur=0.92)
    cl = [((-px if ayna else px) + x, py + y) for px, py in sol[::-1] + body + sag]
    m = len(cl); ns = len(sol)
    def wfn(tt):
        idx = tt * (m - 1)
        a = np.clip(idx / ns, 0, 1); b = np.clip((m - 1 - idx) / len(sag), 0, 1)
        out = 0.25 + 0.75 * np.minimum(a, b) ** 0.6
        mid = np.sin(np.pi * np.clip((idx - ns) / n, 0, 1)) ** 2
        return out * (0.85 + 0.25 * mid)
    sp = serit(cl, t, w_fn=wfn)
    # (örnekteki küçük orta kıvrım bilerek yok: telefonda harf gibi okunabiliyordu)
    if sp is not None:
        k.beyaz_boya(sp, 'yatay', vurus_w=max(2, t * 0.3))
        k.altin(sp, w=max(0.9, t * 0.075))


# ---------------------------------------------------------------- selvi
SELVI_BICIM = ([0, .04, .09, .18, .355, .53, .71, .845, .93, 1.0],          # tepeden tabana
               [0, .10, .24, .47, .72, .89, .95, .86, .75, .64])             # genişlik (en geniş yere oran)
def selvi(k, x, by, h, w, seed=0):
    """örnek görseldeki selvi: sivri uçlu iğ, en geniş yeri alt üçte birde, düz kesilmiş taban, altında kısa kahverengi gövde;
    ince dik kıl vuruşları ve ince altın kontur"""
    r = np.random.default_rng(seed)
    gh = h * 0.034                                   # gövdenin görünen boyu
    gw = max(1.6, w * 0.15)
    gov = yol([(x - gw / 2, by - gh * 1.6), (x + gw / 2, by - gh * 1.6), (x + gw * 0.56, by), (x - gw * 0.56, by)])
    k.doldur(gov, '#7A5433')
    k.cizgi(yol([(x - gw * 0.2, by - gh), (x - gw * 0.22, by)], False), (98, 66, 40, 200), w=max(0.5, gw * 0.14))
    H_ = h - gh; n = 22; sag, sol = [], []
    for i in range(n + 1):
        v = i / n; yy = by - gh - (1 - v) * H_
        ww = 0.5 * w * float(np.interp(v, *SELVI_BICIM))
        sag.append((x + ww + (r.normal(0, w * 0.012) if 0 < i < n else 0), yy))
        sol.append((x - ww + (r.normal(0, w * 0.012) if 0 < i < n else 0), yy))
    path = yumusak_yol(sol[::-1] + sag[1:], True, 0.35)
    k.boya(path, 'selvi', mod='dikey', vurus_w=max(1.8, w * 0.07), sapma=0.09, yogunluk=2.4, uzunluk=(3, 7),
           koyu='selvi_koyu', acik='yaprak', seyrek=0.05)
    # ince dik kıl vuruşları (açık ve koyu yeşil)
    k.c.save(); k.c.clipPath(path, skia.ClipOp.kIntersect, True)
    kw = max(0.7, w * 0.020)
    for _ in range(int(h * w / 95) + 6):
        v = r.uniform(0.02, 0.99); yy = by - gh - (1 - v) * H_
        ww = 0.5 * w * float(np.interp(v, *SELVI_BICIM)); xx = x + r.uniform(-0.95, 0.95) * ww
        Lk = r.uniform(0.10, 0.26) * w + 2; e = r.normal(0, 0.05) * Lk
        c = ton(C('yaprak'), r.uniform(-0.05, 0.16)) if r.random() < 0.58 else ton(C('selvi_koyu'), r.uniform(-0.12, 0.06))
        k.c.drawPath(yol([(xx - e / 2, yy - Lk / 2), (xx + e / 2, yy + Lk / 2)], False),
                     skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=kw * r.uniform(0.7, 1.3),
                                StrokeCap=skia.Paint.kRound_Cap, Color=col(c[:3] + (int(r.uniform(90, 175)),))))
    k.c.restore()
    k.altin(path, w=max(0.7, w * 0.021))

def selvi_sprite(h=520, w=74, seed=0, res=2.0):
    k = Katman(w * 1.3, h + 10, res=res, seed=seed)
    selvi(k, w * 0.65, h + 6, h, w, seed=seed)
    return k.bitir(), (w * 0.65, h + 6)

# ---------------------------------------------------------------- çiçekler
def _yaprak(k, x, y, L, a, w, renk='yaprak'):
    pts = []
    for i in range(9):
        u = i / 8
        pts.append((x + math.cos(a) * L * u, y + math.sin(a) * L * u))
    sp = serit(pts, w, w_fn=lambda t: np.sin(np.pi * np.clip(t, 0, 1)) ** 0.8 + 0.05)
    k.boya(sp, renk, mod='yatay', aci=a, vurus_w=max(1.2, w * 0.3), sapma=0.1, yogunluk=1.5, uzunluk=(2, 4))
    # orta damar (açık)
    dm = skia.Path(); dm.moveTo(x, y); dm.lineTo(x + math.cos(a) * L * 0.85, y + math.sin(a) * L * 0.85)
    k.cizgi(dm, ton(C(renk), 0.25), w=max(0.5, w * 0.08))

def _sap(k, x, y, h, egim=0.0, w=2.2):
    pts = [(x + math.sin(egim) * h * u + 0.04 * h * math.sin(u * 3) * egim, y - math.cos(egim) * h * u) for u in np.linspace(0, 1, 10)]
    sp = serit(pts, w, w_fn=lambda t: 1.0 - 0.3 * t)
    k.doldur(sp, 'sap')
    return pts[-1]

def lale(k, x, y, s, egim=0.0, seed=0, sapli=True):
    """(x,y) sap dibi; s ölçek (çiçek başı yüksekliği ~ s)"""
    r = np.random.default_rng(seed)
    if sapli:
        tx, ty = _sap(k, x, y, s * 2.4, egim, w=s * 0.11)
        _yaprak(k, x, y - s * 0.15, s * 1.5, -math.pi / 2 - 0.55 + r.normal(0, 0.1), s * 0.32)
        _yaprak(k, x, y - s * 0.1, s * 1.3, -math.pi / 2 + 0.6 + r.normal(0, 0.1), s * 0.3)
    else:
        tx, ty = x, y
    c = math.cos(egim); sn = math.sin(egim)
    def R(px, py):  # çiçek başı yerel → dünya (sap ucunda, eğimle döner)
        return (tx + px * c - py * sn, ty + px * sn + py * c)
    ana = [R(-0.42 * s, 0), R(-0.5 * s, -0.55 * s), R(-0.36 * s, -1.0 * s), R(-0.12 * s, -0.7 * s), R(0, -1.1 * s),
           R(0.12 * s, -0.7 * s), R(0.36 * s, -1.0 * s), R(0.5 * s, -0.55 * s), R(0.42 * s, 0), R(0, 0.12 * s)]
    p = yumusak_yol(ana, True, 0.45)
    k.boya(p, 'kirmizi', mod='dikey', vurus_w=max(1.2, s * 0.13), sapma=0.12, yogunluk=2.0, uzunluk=(2, 4),
           koyu='#9E2F2A', acik='#E0675A', seyrek=0.15)
    ic = yumusak_yol([R(-0.14 * s, -0.05 * s), R(-0.2 * s, -0.55 * s), R(0, -0.95 * s), R(0.2 * s, -0.55 * s), R(0.14 * s, -0.05 * s)], True, 0.5)
    k.doldur(ic, ton(C('kirmizi'), -0.16)[:3] + (150,))

def karanfil(k, x, y, s, egim=0.0, seed=0, sapli=True):
    r = np.random.default_rng(seed)
    if sapli:
        tx, ty = _sap(k, x, y, s * 2.3, egim, w=s * 0.1)
        _yaprak(k, x, y - s * 0.4, s * 1.1, -math.pi / 2 - 0.7, s * 0.22)
        _yaprak(k, x, y - s * 0.6, s * 1.0, -math.pi / 2 + 0.7, s * 0.2)
    else:
        tx, ty = x, y
    c = math.cos(egim); sn = math.sin(egim)
    def R(px, py): return (tx + px * c - py * sn, ty + px * sn + py * c)
    # kaliks
    kal = yumusak_yol([R(-0.14 * s, 0), R(-0.18 * s, -0.42 * s), R(0.18 * s, -0.42 * s), R(0.14 * s, 0)], True, 0.3)
    k.doldur(kal, 'sap')
    # yelpaze taç, tırtıklı kenar
    pts = [R(-0.2 * s, -0.4 * s)]
    N = 11
    for i in range(N + 1):
        a = math.pi + i / N * math.pi
        rr = s * (0.62 if i % 2 == 0 else 0.5) + r.normal(0, s * 0.02)
        pts.append(R(math.cos(a) * rr, -0.42 * s + math.sin(a) * rr * 0.85))
    pts.append(R(0.2 * s, -0.4 * s))
    p = yol(pts, True)
    k.boya(p, 'pembe', mod='dikey', vurus_w=max(1.0, s * 0.1), sapma=0.1, yogunluk=2.0, uzunluk=(2, 3),
           koyu='#D27D86', acik='#F6CDD1', seyrek=0.2)
    for i in range(5):
        a = math.pi + (i + 0.5) / 5 * math.pi
        l = skia.Path(); l.moveTo(*R(0, -0.42 * s)); l.lineTo(*R(math.cos(a) * s * 0.45, -0.42 * s + math.sin(a) * s * 0.38))
        k.cizgi(l, (200, 105, 115, 150), w=max(0.4, s * 0.025))

def beyaz_gul(k, x, y, s, egim=0.0, seed=0, sapli=True, renk='beyaz'):
    """iki halka yuvarlak taç, dibi pembe, ortada kırmızı sarmallı pembe kadeh (Delâil gülü)"""
    r = np.random.default_rng(seed)
    if sapli:
        tx, ty = _sap(k, x, y, s * 2.0, egim, w=s * 0.1)
        _yaprak(k, x, y - s * 0.3, s * 1.0, -math.pi / 2 - 0.8, s * 0.26)
        _yaprak(k, x, y - s * 0.5, s * 0.95, -math.pi / 2 + 0.8, s * 0.24)
    else:
        tx, ty = x, y
    cx, cy = tx, ty - s * 0.45
    for ring, (rad, nb, sh) in enumerate([(0.62, 9, 0.0), (0.42, 7, 0.3)]):
        pts = []
        for i in range(nb * 6):
            a = i / (nb * 6) * 2 * math.pi
            bump = 1 + 0.1 * abs(math.sin(a * nb / 2))
            pts.append((cx + math.cos(a) * s * rad * bump, cy + math.sin(a) * s * rad * bump * 0.92))
        p = yumusak_yol(pts, True, 0.5)
        if renk == 'beyaz':
            k.beyaz_boya(p, 'yatay', vurus_w=max(1, s * 0.1))
            sh_ = skia.GradientShader.MakeRadial(skia.Point(cx, cy + s * 0.25), s * rad * 1.2,
                                                 [col((231, 160, 165, 150)), col((231, 160, 165, 0))])
            k.c.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh_))
        else:
            k.boya(p, renk, mod='yatay', vurus_w=max(1, s * 0.1), sapma=0.08, yogunluk=1.8, uzunluk=(2, 3))
        k.cizgi(p, (205, 150, 150, 120), w=max(0.4, s * 0.025))
    kd = yumusak_yol([(cx + math.cos(a) * s * 0.2, cy + math.sin(a) * s * 0.17) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], True)
    k.doldur(kd, 'pembe')
    sp = skia.Path(); first = True
    for i in range(40):
        a = i / 39 * 3.2 * math.pi; rr = s * 0.15 * (1 - i / 44)
        px, py = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8
        if first: sp.moveTo(px, py); first = False
        else: sp.lineTo(px, py)
    k.cizgi(sp, 'kirmizi', w=max(0.5, s * 0.035))

def gul(k, x, y, s, egim=0.0, seed=0, sapli=True, acilma=1.0, sap=2.0):
    """salavat gülü: pembe taçlı, koyu gül kırmızısı sarmallı (beyaz gülün kardeşi). sap: sap boyu (s katı)"""
    r = np.random.default_rng(seed)
    if sapli:
        o = sap / 2.0; yb = 0.45 + 0.55 * o          # kısa sapta yapraklar da kısalır ve dibe iner
        tx, ty = _sap(k, x, y, s * sap, egim, w=s * (0.1 if sap >= 2 else 0.13))
        _yaprak(k, x, y - s * 0.35 * o, s * 0.95 * yb, -math.pi / 2 - 0.85, s * 0.27 * yb, 'yaprak')
        _yaprak(k, x, y - s * 0.6 * o, s * 0.85 * yb, -math.pi / 2 + 0.8, s * 0.25 * yb, 'yaprak')
    else:
        tx, ty = x, y
    cx, cy = tx, ty - s * 0.45
    for rad, nb, rn, f in [(0.62, 9, 'gul', 0.0), (0.44, 7, 'gul', 0.1), (0.27, 5, 'gul_koyu', 0.0)]:
        pts = []
        for i in range(nb * 6):
            a = i / (nb * 6) * 2 * math.pi
            bump = 1 + 0.11 * abs(math.sin(a * nb / 2))
            pts.append((cx + math.cos(a) * s * rad * bump, cy + math.sin(a) * s * rad * bump * 0.9))
        p = yumusak_yol(pts, True, 0.5)
        k.boya(p, ton(C(rn), f), mod='yatay', vurus_w=max(1, s * 0.09), sapma=0.09, yogunluk=1.8, uzunluk=(2, 3),
               koyu='gul_koyu', acik='gul_acik', seyrek=0.15)
        k.cizgi(p, (160, 50, 70, 110), w=max(0.4, s * 0.022))
    sp = skia.Path(); first = True
    for i in range(44):
        a = i / 43 * 3.4 * math.pi; rr = s * 0.2 * (1 - i / 48)
        px, py = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8
        if first: sp.moveTo(px, py); first = False
        else: sp.lineTo(px, py)
    k.cizgi(sp, '#8E2238', w=max(0.5, s * 0.04))

def cimen_obegi(k, x, y, s, seed=0, renk='sap'):
    r = np.random.default_rng(seed)
    for i in range(r.integers(4, 7)):
        a = -math.pi / 2 + r.normal(0, 0.45)
        L = s * r.uniform(0.6, 1.0)
        pts = [(x + i * s * 0.08 - s * 0.2 + math.cos(a) * L * u + 0.1 * L * u * u * np.sign(math.cos(a)), y + math.sin(a) * L * u) for u in np.linspace(0, 1, 6)]
        sp = serit(pts, s * 0.12, w_fn=lambda t: (1 - t) ** 0.7 + 0.05)
        if sp is not None: k.doldur(sp, ton(C(renk), r.normal(0, 0.1)))

CICEKLER = {'lale': lale, 'karanfil': karanfil, 'beyaz_gul': beyaz_gul, 'gul': gul}

def cicek_sprite(tur, s, seed=0, res=2.0, egim=0.0):
    """tek çiçek; pivot sap dibi. döndürülerek salındırılır."""
    w = s * 3.2; h = s * 3.4
    k = Katman(w, h, res=res, seed=seed)
    CICEKLER[tur](k, w / 2, h - 2, s, egim=egim, seed=seed)
    return k.bitir(), (w / 2, h - 2)

def cimen_sprite(s, seed=0, res=2.0):
    k = Katman(s * 1.4, s * 1.2, res=res, seed=seed)
    cimen_obegi(k, s * 0.7, s * 1.15, s, seed=seed)
    return k.bitir(), (s * 0.7, s * 1.15)

# ---------------------------------------------------------------- alem (hilal)
def alem(k, x, y, s, hilal=1.0):
    """(x,y) dip; s yükseklik. hilal > 1: çok küçük çizimlerde kısa saplı, iri hilal (uçları kaybolup çubuk gibi okunmasın)"""
    if hilal > 1.0:
        R = s * 0.17 * hilal; cy = y - s * 0.36 - R
        k.altin(yol([(x - s * 0.04, y), (x + s * 0.04, y), (x + s * 0.035, y - s * 0.42), (x - s * 0.035, y - s * 0.42)]), dolgu=True)
        k.altin(yumusak_yol([(x + math.cos(a) * s * 0.09, y - s * 0.17 + math.sin(a) * s * 0.10) for a in np.linspace(0, 6.28, 10, endpoint=False)]), dolgu=True)
        o = skia.Path(); o.addCircle(x, cy, R)
        i_ = skia.Path(); i_.addCircle(x, cy - R * 0.40, R * 0.80)
        k.altin(skia.Op(o, i_, skia.PathOp.kDifference_PathOp), dolgu=True)
        k.altin(yol([(x - s * 0.09, y + s * 0.02), (x + s * 0.09, y + s * 0.02), (x + s * 0.06, y - s * 0.05), (x - s * 0.06, y - s * 0.05)]), dolgu=True)
        return
    k.altin(yol([(x - s * 0.03, y), (x + s * 0.03, y), (x + s * 0.025, y - s * 0.62), (x - s * 0.025, y - s * 0.62)]), dolgu=True)
    for yy, rr in [(y - s * 0.2, 0.085), (y - s * 0.4, 0.07)]:
        k.altin(yumusak_yol([(x + math.cos(a) * s * rr, yy + math.sin(a) * s * rr * 1.1) for a in np.linspace(0, 6.28, 10, endpoint=False)]), dolgu=True)
    # hilal
    o = skia.Path(); o.addCircle(x, y - s * 0.78, s * 0.17)
    i_ = skia.Path(); i_.addCircle(x, y - s * 0.86, s * 0.14)
    hil = skia.Op(o, i_, skia.PathOp.kDifference_PathOp)
    if hil is not None: k.altin(hil, dolgu=True)
    k.altin(yol([(x - s * 0.09, y + s * 0.02), (x + s * 0.09, y + s * 0.02), (x + s * 0.06, y - s * 0.05), (x - s * 0.06, y - s * 0.05)]), dolgu=True)

# ---------------------------------------------------------------- bant süsleri
def kirmizi_bant(k, x0, x1, y, h, baklava=True):
    p = yol([(x0, y), (x1, y), (x1, y + h), (x0, y + h)])
    k.boya(p, 'kirmizi', mod='yatay', vurus_w=max(1.2, h * 0.3), sapma=0.08, yogunluk=1.6, uzunluk=(3, 6))
    if baklava:
        n = max(2, int((x1 - x0) / (h * 1.6)))
        for i in range(n):
            cx = x0 + (i + 0.5) * (x1 - x0) / n; cy = y + h / 2
            k.altin(yol([(cx - h * 0.32, cy), (cx, cy - h * 0.32), (cx + h * 0.32, cy), (cx, cy + h * 0.32)]), dolgu=True)
    k.altin(yol([(x0, y), (x1, y)], False), w=max(0.6, h * 0.08))
    k.altin(yol([(x0, y + h), (x1, y + h)], False), w=max(0.6, h * 0.08))

def zikzak(k, x0, x1, y, h, renkler=('kirmizi', 'yesil')):
    for j, rn in enumerate(renkler):
        pts = []
        n = max(3, int((x1 - x0) / (h * 0.9)))
        for i in range(n * 2 + 1):
            pts.append((x0 + i * (x1 - x0) / (2 * n), y + j * h * 0.55 + (0 if i % 2 == 0 else h * 0.4)))
        k.cizgi(yol(pts, False), rn, w=max(0.8, h * 0.17))

def kemer_pencere(k, cx, by, w, h, cerceve='kirmizi', koyu='pencere'):
    """sivri kemerli pencere; by alt kenar"""
    def kem(ww, hh, yy):
        p = skia.Path(); p.moveTo(cx - ww / 2, yy); p.lineTo(cx - ww / 2, yy - hh * 0.62)
        p.cubicTo(cx - ww / 2, yy - hh * 0.9, cx - ww * 0.08, yy - hh * 0.95, cx, yy - hh)
        p.cubicTo(cx + ww * 0.08, yy - hh * 0.95, cx + ww / 2, yy - hh * 0.9, cx + ww / 2, yy - hh * 0.62)
        p.lineTo(cx + ww / 2, yy); p.close(); return p
    if cerceve:
        k.doldur(kem(w * 1.3, h * 1.12, by), cerceve)
    p = kem(w, h, by)
    k.boya(p, koyu, mod='dikey', vurus_w=max(1, w * 0.15), sapma=0.15, yogunluk=1.5, uzunluk=(2, 4))
    k.altin(p, w=max(0.6, w * 0.05))

# ---------------------------------------------------------------- Ravza (Yeşil Kubbe, kasnak, kaide, minare)
def kubbe(k, cx, by, r, h, seed=0):
    p = skia.Path(); p.moveTo(cx - r, by)
    p.cubicTo(cx - r * 1.02, by - h * 0.62, cx - r * 0.5, by - h * 0.98, cx, by - h)
    p.cubicTo(cx + r * 0.5, by - h * 0.98, cx + r * 1.02, by - h * 0.62, cx + r, by)
    p.close()
    k.boya(p, 'yesil', mod='meridyen', vurus_w=max(2, r * 0.055), sapma=0.12, yogunluk=3.0, uzunluk=(3, 7),
           isik=(cx - r * 0.85, cx + r * 0.9), koyu='yesil_koyu', acik='yesil_acik', seyrek=0.08)
    # kaburgalar
    N = 13
    for i in range(1, N):
        u = -1 + 2 * i / N
        th = math.asin(max(-1, min(1, u)))
        q = skia.Path(); first = True
        for j in range(30):
            v = j / 29
            yy = by - h * v
            # profil: yükseklik v'de yarıçap
            prof = math.sqrt(max(0, 1 - v ** 2.2))
            xx = cx + r * math.sin(th) * prof
            if first: q.moveTo(xx, yy); first = False
            else: q.lineTo(xx, yy)
        k.altin(q, w=max(0.5, r * 0.009))
    k.altin(p, w=max(0.8, r * 0.014))
    alem(k, cx, by - h + r * 0.02, r * 0.55)

def kasnak(k, cx, by, w, h, pencere_n=13, seed=0):
    p = yol([(cx - w / 2, by), (cx + w / 2, by), (cx + w / 2, by - h), (cx - w / 2, by - h)])
    k.boya(p, 'yesil', mod='dikey', vurus_w=max(2, h * 0.09), sapma=0.1, yogunluk=2.2, uzunluk=(2, 4),
           isik=(cx - w * 0.5, cx + w * 0.5), koyu='yesil_koyu', acik='yesil_acik', seyrek=0.05)
    for i in range(pencere_n):
        x = cx - w / 2 + (i + 0.5) * w / pencere_n
        kemer_pencere(k, x, by - h * 0.18, w / pencere_n * 0.42, h * 0.58, cerceve=None)
    k.altin(p, w=max(0.6, h * 0.02))
    # küçük altın noktalar kornişte
    for i in range(int(w / (h * 0.12))):
        x = cx - w / 2 + (i + 0.5) * h * 0.12
        k.altin(yumusak_yol([(x + math.cos(a) * h * 0.018, by - h + h * 0.05 + math.sin(a) * h * 0.018) for a in np.linspace(0, 6.28, 6, endpoint=False)]), dolgu=True)

def kaide(k, x0, x1, by, h, pencere=3, seed=0):
    p = yol([(x0, by), (x1, by), (x1, by - h), (x0, by - h)])
    k.beyaz_boya(p, 'yatay', vurus_w=max(2, h * 0.06), golge=(x0, x1))
    for xx in (x0, x1):                              # yan kenarlarda ince altın: beyaz kaide, arkasındaki beyaz minareden ayrılır
        k.altin(yol([(xx, by), (xx, by - h)], False), w=max(0.7, h * 0.013))
    kirmizi_bant(k, x0 - h * 0.03, x1 + h * 0.03, by - h - h * 0.07, h * 0.09)
    kirmizi_bant(k, x0, x1, by - h * 0.06, h * 0.06, baklava=False)
    # dalgalı kırmızı çizgi kornişin altında
    pts = [(x, by - h + h * 0.08 + math.sin((x - x0) / (h * 0.09)) * h * 0.015) for x in np.linspace(x0 + 2, x1 - 2, 90)]
    k.cizgi(yol(pts, False), 'kirmizi', w=max(0.6, h * 0.012))
    for i in range(pencere):
        x = x0 + (i + 0.5) * (x1 - x0) / pencere
        kemer_pencere(k, x, by - h * 0.17, (x1 - x0) * 0.07, h * 0.52, cerceve='kirmizi')

def minare(k, x, by, h, w, seed=0, hilal=1.0):
    """örnek görseldeki gibi üç kademeli minare: gövde her şerefede biraz daralır; şerefe gövdenin önündedir (gövdenin altın çizgisi
    şerefenin içinden geçmez), altındaki altın konturlu konsol gövdeye doğru daralarak iner. by: taban; h, w: boy ve alt gövde eni"""
    y1, y2, ky = by - h * 0.46, by - h * 0.70, by - h * 0.835        # iki şerefenin tabanı (konsolun üstü) ve külahın tabanı
    w2, w3 = w * 0.84, w * 0.66
    ince = max(0.7, w * 0.018)
    # gövde: üç kademe, yan kenarları altın
    for ww, ya, yb in ((w3, y2, ky), (w2, y1, y2), (w, by, y1)):
        g = yol([(x - ww / 2, ya), (x + ww / 2, ya), (x + ww / 2, yb), (x - ww / 2, yb)])
        k.beyaz_boya(g, 'dikey', vurus_w=max(1.5, w * 0.12), golge=(x - ww / 2, x + ww / 2))
        for sg in (-1, 1):
            k.altin(yol([(x + sg * ww / 2, ya), (x + sg * ww / 2, yb)], False), w=ince)
    # zikzaklar
    for yy in (by - h * 0.3, by - h * 0.34):
        zikzak(k, x - w / 2 + 1, x + w / 2 - 1, yy, w * 0.16)
    # pencereler (alttaki, kaidenin bandının üstünde kalır)
    for yy, f in ((by - h * 0.23, 1.0), (by - h * 0.575, 0.92), (by - h * 0.752, 0.74)):
        kemer_pencere(k, x, yy, w * 0.28 * f, w * 0.55 * f, cerceve=None)
    # şerefeler: konsol, kırmızı bant, korkuluk
    for yy, alt_w in ((y1, w), (y2, w2)):
        sw = alt_w * 1.52; bh = w * 0.21; kh = w * 0.29; ko = w * 0.30
        kon = yol([(x - sw * 0.47, yy), (x + sw * 0.47, yy), (x + alt_w / 2 + ince, yy + kh), (x - alt_w / 2 - ince, yy + kh)])
        k.beyaz_boya(kon, 'dikey', vurus_w=max(1.4, w * 0.09), golge=(x - sw / 2, x + sw / 2))
        k.altin(kon, w=ince)
        kor = yol([(x - sw * 0.45, yy - bh), (x + sw * 0.45, yy - bh), (x + sw * 0.45, yy - bh - ko), (x - sw * 0.45, yy - bh - ko)])
        k.beyaz_boya(kor, 'yatay', vurus_w=max(1.4, w * 0.05))
        n = 9; kw = sw * 0.90 / n
        for i in range(n):                          # korkuluğun kemerli kırmızı gözleri
            xx = x - sw * 0.45 + (i + 0.5) * kw; gw = kw * 0.52
            gz = skia.Path(); gz.addRect(skia.Rect(xx - gw / 2, yy - bh - ko * 0.70, xx + gw / 2, yy - bh - ko * 0.10))
            gz.addOval(skia.Rect(xx - gw / 2, yy - bh - ko * 0.86, xx + gw / 2, yy - bh - ko * 0.54))
            gz.setFillType(skia.PathFillType.kWinding)
            k.doldur(gz, 'kirmizi')
        k.altin(kor, w=ince)
        kirmizi_bant(k, x - sw / 2, x + sw / 2, yy - bh, bh)
        for sg in (-1, 1):
            k.altin(yol([(x + sg * sw / 2, yy), (x + sg * sw / 2, yy - bh)], False), w=ince)
    # külah: bilezik ve soğanımsı beyaz tepe
    cw = w3 * 1.22; bl = w * 0.12
    kp = skia.Path(); kp.moveTo(x - cw * 0.44, ky - bl)
    kp.cubicTo(x - cw * 0.66, ky - bl - cw * 0.46, x - cw * 0.16, ky - bl - cw * 0.80, x, ky - bl - cw * 1.02)
    kp.cubicTo(x + cw * 0.16, ky - bl - cw * 0.80, x + cw * 0.66, ky - bl - cw * 0.46, x + cw * 0.44, ky - bl); kp.close()
    k.beyaz_boya(kp, 'dikey', vurus_w=max(1.4, w * 0.05), golge=(x - cw * 0.6, x + cw * 0.6))
    k.altin(kp, w=ince * 1.1)
    bz = yol([(x - cw * 0.52, ky), (x + cw * 0.52, ky), (x + cw * 0.52, ky - bl), (x - cw * 0.52, ky - bl)])
    k.beyaz_boya(bz, 'yatay', vurus_w=max(1.2, w * 0.05)); k.altin(bz, w=ince)
    alem(k, x, ky - bl - cw * 0.99, w * 1.36, hilal)

def ravza(k, cx, by, olcek=1.0, minare_sol=True, seed=0, hilal=1.0):
    """Ravza-i Mutahhara: kaide + iki kat kasnak + Yeşil Kubbe (+ minare). by: kaide alt kenarı; olcek=1 → kaide genişliği 520"""
    s = olcek
    W = 520 * s
    if minare_sol:
        minare(k, cx - W * 0.5 - 4 * s, by, 640 * s, 46 * s, seed=seed + 7, hilal=hilal)
    kaide(k, cx - W / 2, cx + W / 2, by, 105 * s, pencere=3, seed=seed)
    kasnak(k, cx, by - 105 * s - 9 * s, W * 0.86, 84 * s, pencere_n=13, seed=seed + 1)
    kasnak(k, cx, by - 105 * s - 9 * s - 84 * s, W * 0.76, 56 * s, pencere_n=13, seed=seed + 2)
    kubbe(k, cx, by - 105 * s - 9 * s - 84 * s - 56 * s, W * 0.37, 250 * s, seed=seed + 3)

# ---------------------------------------------------------------- zeminler
def cimen_zemin(k, x0, y0, x1, y1, renk='cimen', seed=0):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, renk, mod='yatay', vurus_w=12, aci=0.0, sapma=0.07, yogunluk=2.2, uzunluk=(4, 9),
           koyu='cimen_koyu', acik='#6A9F63', seyrek=0.05)

def acik_zemin(k, x0, y0, x1, y1, renk='yer'):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, renk, mod='yatay', vurus_w=14, sapma=0.04, yogunluk=2.0, uzunluk=(4, 9), acik='#EEF0DA', koyu='#D3D9B3', seyrek=0.1)

def havuz(k, x0, y0, x1, y1, seed=0):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, 'su', mod='yatay', vurus_w=10, sapma=0.08, yogunluk=2.2, uzunluk=(5, 10), koyu='su_koyu', acik='#5A97AA', seyrek=0.08)
    k.doldur(yol([(x0 - 6, y0 - 8), (x1 + 6, y0 - 8), (x1 + 6, y0), (x0 - 6, y0)]), 'tas')
    k.altin(yol([(x0 - 6, y0 - 8), (x1 + 6, y0 - 8)], False), w=1.0)
    k.altin(yol([(x0 - 6, y0), (x1 + 6, y0)], False), w=0.8)
