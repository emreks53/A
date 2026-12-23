# ogeler2.py — hazine kapısı, duvar, kapı kanatları, anahtar, güvercin, kürsü ve Mushaf, pencere, çini, halı,
# kasabalar, hurma, çit, gül çalısı, göl
import math, numpy as np, skia
from stil import *
from ogeler import *

def dikey_bant(k, x, y0, y1, w, renk='kirmizi'):
    p = yol([(x, y0), (x + w, y0), (x + w, y1), (x, y1)])
    k.boya(p, renk, mod='dikey', vurus_w=max(1.2, w * 0.3), sapma=0.08, yogunluk=1.6, uzunluk=(3, 6))
    n = max(2, int((y1 - y0) / (w * 1.6)))
    for i in range(n):
        cy = y0 + (i + 0.5) * (y1 - y0) / n; cx = x + w / 2
        k.altin(yol([(cx - w * 0.32, cy), (cx, cy - w * 0.32), (cx + w * 0.32, cy), (cx, cy + w * 0.32)]), dolgu=True)
    k.altin(yol([(x, y0), (x, y1)], False), w=max(0.6, w * 0.08))
    k.altin(yol([(x + w, y0), (x + w, y1)], False), w=max(0.6, w * 0.08))

def sivri_kemer(cx, by, ww, hh, omuz=0.62):
    p = skia.Path(); p.moveTo(cx - ww / 2, by); p.lineTo(cx - ww / 2, by - hh * omuz)
    p.cubicTo(cx - ww / 2, by - hh * 0.9, cx - ww * 0.08, by - hh * 0.95, cx, by - hh)
    p.cubicTo(cx + ww * 0.08, by - hh * 0.95, cx + ww / 2, by - hh * 0.9, cx + ww / 2, by - hh * omuz)
    p.lineTo(cx + ww / 2, by); p.close(); return p

def rozet(k, cx, cy, r, n=8):
    pts = []
    for i in range(n * 2):
        a = i / (n * 2) * 2 * math.pi
        rr = r if i % 2 == 0 else r * 0.62
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    k.altin(yumusak_yol(pts, True, 0.3), w=max(0.6, r * 0.08))
    c = skia.Path(); c.addCircle(cx, cy, r * 0.28); k.altin(c, dolgu=True)

def mazgal_dizisi(k, x0, x1, y, h, n=None):
    """üstte sivri yapraklı taç dizisi (beyaz, altın kontur); y taban"""
    if n is None: n = max(3, int((x1 - x0) / (h * 0.9)))
    w = (x1 - x0) / n
    for i in range(n):
        cx = x0 + (i + 0.5) * w
        p = skia.Path(); p.moveTo(cx - w * 0.42, y); p.lineTo(cx - w * 0.42, y - h * 0.45)
        p.cubicTo(cx - w * 0.42, y - h * 0.8, cx - w * 0.05, y - h * 0.85, cx, y - h)
        p.cubicTo(cx + w * 0.05, y - h * 0.85, cx + w * 0.42, y - h * 0.8, cx + w * 0.42, y - h * 0.45)
        p.lineTo(cx + w * 0.42, y); p.close()
        k.beyaz_boya(p, 'dikey', vurus_w=max(1.2, w * 0.12))
        k.altin(p, w=max(0.6, h * 0.04))

# ---------------------------------------------------------------- hazine kapısı (taç kapı) ve duvar
KAPI_W, KAPI_H = 236, 400   # kapı açıklığı

def kapi_acikligi(cx, G):
    return sivri_kemer(cx, G, KAPI_W, KAPI_H, 0.7)

def tac_kapi(k, cx, G, seed=0):
    PW, PH = 440, 640
    x0, x1, y0 = cx - PW / 2, cx + PW / 2, G - PH
    govde = yol([(x0, y0), (x1, y0), (x1, G), (x0, G)])
    k.beyaz_boya(govde, 'dikey', vurus_w=5, golge=(x0, x1))
    for xx in (x0, x1):                              # beyaz gövde gökten, duvardan ve ardındaki beyaz kaideden ince altınla ayrılır
        k.altin(yol([(xx, y0), (xx, G)], False), w=1.4)
    # taç
    mazgal_dizisi(k, x0 + 6, x1 - 6, y0, 44, n=9)
    kirmizi_bant(k, x0 - 6, x1 + 6, y0, 16)
    # çerçeve bantları
    dikey_bant(k, x0 + 14, y0 + 30, G, 16)
    dikey_bant(k, x1 - 30, y0 + 30, G, 16)
    kirmizi_bant(k, x0 + 14, x1 - 14, y0 + 30, 16)
    # iç yeşil pano + sivri kemerli niş
    ix0, ix1, iy0 = x0 + 44, x1 - 44, y0 + 60
    pano = yol([(ix0, iy0), (ix1, iy0), (ix1, G), (ix0, G)])
    k.boya(pano, 'yesil', mod='dikey', vurus_w=4, sapma=0.09, yogunluk=2.2, uzunluk=(2, 5), isik=(ix0, ix1),
           koyu='yesil_koyu', acik='yesil_acik', seyrek=0.05)
    k.altin(pano, w=1.4)
    zikzak(k, ix0 + 4, ix1 - 4, iy0 + 8, 9)
    nis = sivri_kemer(cx, G, 300, 520, 0.66)
    k.boya(nis, 'lapis', mod='dikey', vurus_w=4, sapma=0.10, yogunluk=2.4, uzunluk=(3, 7), isik=(cx - 150, cx + 150),
           koyu='#2C4F8C', acik='gok_koyu', seyrek=0.06)
    k.altin(nis, w=2.0)
    nis2 = sivri_kemer(cx, G, 316, 536, 0.66)
    k.altin(nis2, w=1.0)
    # köşe rozetleri (kemer köşelikleri)
    rozet(k, ix0 + 34, iy0 + 62, 17); rozet(k, ix1 - 34, iy0 + 62, 17)
    # nişin içinde rumi kıvrımlar (simetrik altın kıvrım çifti)
    for sgn in (-1, 1):
        q = skia.Path(); q.moveTo(cx, G - 470)
        q.cubicTo(cx + sgn * 40, G - 480, cx + sgn * 70, G - 455, cx + sgn * 60, G - 430)
        q.cubicTo(cx + sgn * 52, G - 412, cx + sgn * 30, G - 418, cx + sgn * 36, G - 434)
        k.altin(q, w=1.6)
    c = skia.Path(); c.addCircle(cx, G - 470, 7); k.altin(c, dolgu=True)
    # kapı çerçevesi (açıklık etrafı)
    ac = kapi_acikligi(cx, G)
    k.altin(sivri_kemer(cx, G, KAPI_W + 14, KAPI_H + 10, 0.7), w=2.4)
    k.doldur(ac, '#1E2A1E')   # açıklık (kanatlar örter)
    # basamak / eşik
    k.doldur(yol([(cx - 170, G - 10), (cx + 170, G - 10), (cx + 176, G), (cx - 176, G)]), 'tas')
    k.altin(yol([(cx - 170, G - 10), (cx + 170, G - 10)], False), w=1.0)

def duvar(k, x0, x1, G, h=330, seed=0):
    p = yol([(x0, G - h), (x1, G - h), (x1, G), (x0, G)])
    k.beyaz_boya(p, 'yatay', vurus_w=6, golge=None)
    # taş derz çizgileri (çok hafif)
    r = np.random.default_rng(seed)
    for j, yy in enumerate(np.arange(G - h + 60, G - 10, 46)):
        k.cizgi(yol([(x0, yy), (x1, yy)], False), (200, 196, 184, 90), w=1.2)
        off = 0 if j % 2 == 0 else 45
        for xx in np.arange(x0 + off, x1, 90):
            k.cizgi(yol([(xx, yy), (xx, yy + 46)], False), (200, 196, 184, 70), w=1.0)
    kirmizi_bant(k, x0, x1, G - h, 16)
    mazgal_dizisi(k, x0, x1, G - h, 30)
    kirmizi_bant(k, x0, x1, G - 14, 10, baklava=False)

def kapi_kanadi(k, cx, G, sol=True, seed=0):
    """sol/sağ kanat; ahşap, altın çivi, çerçeve; sağ kanatta kilit"""
    ac = kapi_acikligi(cx, G)
    k.c.save(); k.g.save()
    yarim = yol([(cx - KAPI_W, G - KAPI_H - 5), (cx, G - KAPI_H - 5), (cx, G), (cx - KAPI_W, G)]) if sol else \
        yol([(cx, G - KAPI_H - 5), (cx + KAPI_W, G - KAPI_H - 5), (cx + KAPI_W, G), (cx, G)])
    k.c.clipPath(ac, skia.ClipOp.kIntersect, True); k.g.clipPath(ac, skia.ClipOp.kIntersect, True)
    k.c.clipPath(yarim, skia.ClipOp.kIntersect, True); k.g.clipPath(yarim, skia.ClipOp.kIntersect, True)
    bx0, bx1 = (cx - KAPI_W / 2, cx) if sol else (cx, cx + KAPI_W / 2)
    kutu = yol([(bx0 - 2, G - KAPI_H - 4), (bx1 + 2, G - KAPI_H - 4), (bx1 + 2, G), (bx0 - 2, G)])
    k.boya(kutu, 'ahsap', mod='dikey', vurus_w=3.2, sapma=0.09, yogunluk=2.4, uzunluk=(5, 12),
           koyu='ahsap_koyu', acik='#A06C44', seyrek=0.08, isik=(cx - KAPI_W / 2, cx + KAPI_W / 2))
    # panolar
    for (py0, py1) in [(G - 250, G - 140), (G - 125, G - 20)]:
        pr = yol([(bx0 + 14, py0), (bx1 - 14, py0), (bx1 - 14, py1), (bx0 + 14, py1)])
        k.altin(pr, w=1.4)
        for yy in np.linspace(py0 + 12, py1 - 12, 4):
            for xx in np.linspace(bx0 + 26, bx1 - 26, 3):
                c = skia.Path(); c.addCircle(xx, yy, 2.6); k.altin(c, dolgu=True)
    k.c.restore(); k.g.restore()
    # kanat kenar çizgisi (orta derz)
    k.cizgi(yol([(cx, G - KAPI_H + 2), (cx, G)], False), (60, 36, 20, 200), w=2.0)
    if sol:
        # halka tokmak
        hx_, hy_ = cx - 26, G - 200
        c = skia.Path(); c.addCircle(hx_, hy_ - 14, 5); k.altin(c, dolgu=True)
        h = skia.Path(); h.addCircle(hx_, hy_, 13); k.altin(h, w=3.2)
    else:
        hx_, hy_ = cx + 26, G - 200
        c = skia.Path(); c.addCircle(hx_, hy_ - 14, 5); k.altin(c, dolgu=True)
        h = skia.Path(); h.addCircle(hx_, hy_, 13); k.altin(h, w=3.2)
        # kilit aynası
        lx, ly = cx + 22, G - 150
        ayn = yumusak_yol([(lx - 13, ly - 18), (lx, ly - 30), (lx + 13, ly - 18), (lx + 13, ly + 14), (lx, ly + 24), (lx - 13, ly + 14)], True, 0.3)
        k.altin(ayn, dolgu=True)
        delik = skia.Path(); delik.addCircle(lx, ly - 6, 3.6)
        delik.addRect(skia.Rect(lx - 1.8, ly - 5, lx + 1.8, ly + 8))
        k.doldur(delik, '#2A1A10')

KILIT = lambda cx, G: (cx + 22, G - 156)

def anahtar(k):
    """altın anahtar; pivot halka merkezi (0,0); uzunluk ~ 64 sağa"""
    halka = skia.Path(); halka.addCircle(0, 0, 11)
    ic = skia.Path(); ic.addCircle(0, 0, 5.5)
    hl = skia.Op(halka, ic, skia.PathOp.kDifference_PathOp)
    for a in (math.pi * 0.75, math.pi, math.pi * 1.25):
        yp = skia.Path(); yp.addCircle(math.cos(a) * 12, math.sin(a) * 12, 4.5)
        hl = skia.Op(hl, yp, skia.PathOp.kUnion_PathOp)
    sap = yol([(9, -2.4), (60, -2.4), (60, 2.4), (9, 2.4)])
    dis = yol([(46, 2), (52, 2), (52, 12), (46, 12)])
    dis2 = yol([(54, 2), (60, 2), (60, 9), (54, 9)])
    bil = yol([(13, -4), (17, -4), (17, 4), (13, 4)])
    for p in (hl, sap, dis, dis2, bil):
        k.altin(p, dolgu=True)
        k.cizgi(p, (120, 90, 30, 170), w=0.6)

# ---------------------------------------------------------------- güvercin (pivot gövde merkezi; sağa uçar)
def guvercin_govde(k):
    kuyruk = yumusak_yol([(-22, -2), (-44, -10), (-48, 0), (-44, 9), (-22, 4)], True, 0.3)
    k.beyaz_boya(kuyruk, 'yatay', vurus_w=1.6)
    k.altin(kuyruk, w=0.8)
    g = yumusak_yol([(-26, 0), (-12, -9), (8, -10), (22, -12), (28, -19), (36, -18), (41, -14), (36, -10),
                     (30, -6), (20, 6), (0, 9), (-18, 6)], True, 0.42)
    k.beyaz_boya(g, 'yatay', vurus_w=1.8, golge=(-26, 40))
    k.altin(g, w=0.9)
    gaga = yol([(40.5, -15.5), (47, -13.5), (40.5, -12)])
    k.doldur(gaga, '#D98C7A')
    goz = skia.Path(); goz.addCircle(34.5, -15.5, 1.6); k.doldur(goz, '#2A1E16')
    ayak = yol([(2, 8), (5, 8), (3, 13)]); k.doldur(ayak, '#D98C7A')

def guvercin_kanat(k, koyu=False):
    p = yumusak_yol([(-4, -2), (10, -6), (6, -22), (-6, -38), (-26, -50), (-36, -52), (-30, -40), (-34, -36),
                     (-24, -26), (-26, -20), (-16, -10)], True, 0.35)
    if koyu:
        k.doldur(p, '#D9D6CC')
    else:
        k.beyaz_boya(p, 'yatay', vurus_w=1.6, golge=(-36, 10))
    k.altin(p, w=0.8)
    for a, b in [((-8, -12), (-22, -40)), ((-2, -10), (-10, -32))]:
        q = skia.Path(); q.moveTo(*a); q.lineTo(*b)
        k.cizgi(q, (200, 190, 170, 140), w=0.9)

# ---------------------------------------------------------------- kürsü ve Mushaf (kapalı)
def kursu_mushaf(k, cx, by):
    W_, H_ = 300, 190
    x0, x1, y0 = cx - W_ / 2, cx + W_ / 2, by - H_
    # kürsü gövdesi
    gv = yol([(x0 + 10, y0 + 14), (x1 - 10, y0 + 14), (x1 - 4, by), (x0 + 4, by)])
    k.boya(gv, 'ahsap', mod='dikey', vurus_w=3.4, sapma=0.09, yogunluk=2.2, uzunluk=(4, 9),
           koyu='ahsap_koyu', acik='#A06C44', seyrek=0.07, isik=(x0, x1))
    for i, ox in enumerate((-70, 70)):
        ak = sivri_kemer(cx + ox, by - 6, 92, 120, 0.6)
        k.doldur(ak, '#3A2416')
        k.altin(ak, w=1.4)
        # sedef noktalar kemer çevresinde
        m = skia.PathMeasure(sivri_kemer(cx + ox, by - 6, 108, 136, 0.6), False, 1)
        L = m.getLength() - 108                  # alt kenar hariç: sol dipten tepeye, tepeden sağ dibe
        for j in range(19):                      # tek sayı: biri tam tepede, iki yan aynalı ve aynı yükseklikte biter
            pos, _ = m.getPosTan(L * (j + 0.5) / 19)
            c = skia.Path(); c.addCircle(pos.fX, pos.fY, 2.2); k.doldur(c, '#F3EFE4')
    k.altin(gv, w=1.4)
    ust = yol([(x0, y0), (x1, y0), (x1, y0 + 16), (x0, y0 + 16)])
    k.boya(ust, 'ahsap_koyu', mod='yatay', vurus_w=3, sapma=0.08, yogunluk=1.8, uzunluk=(4, 9))
    k.altin(ust, w=1.2)
    # Mushaf: sayfa bloğu + kapaklar (üstten hafif görünüş)
    bw, d, th = 226, 46, 24
    fx0, fx1, fy = cx - bw / 2, cx + bw / 2, y0  # ön alt kenar
    alt_k = yol([(fx0 - 2, fy), (fx1 + 2, fy), (fx1 + 2, fy - 5), (fx0 - 2, fy - 5)])
    k.doldur(alt_k, '#17442D')
    sayfa = yol([(fx0 + 4, fy - 5), (fx1 - 4, fy - 5), (fx1 - 4, fy - th + 4), (fx0 + 4, fy - th + 4)])
    k.beyaz_boya(sayfa, 'yatay', vurus_w=1.4)
    for yy in np.linspace(fy - th + 6, fy - 7, 6):
        k.cizgi(yol([(fx0 + 6, yy), (fx1 - 6, yy)], False), (214, 200, 170, 130), w=0.6)
    k.altin(yol([(fx0 + 4, fy - th + 4), (fx1 - 4, fy - th + 4)], False), w=1.0)
    # üst kapak (paralelkenar)
    ic_k = 12   # arka kenar her yandan bu kadar içeride (merkezden, hafif yukarıdan bakış)
    top = yol([(fx0 - 2, fy - th + 4), (fx1 + 2, fy - th + 4), (fx1 + 2 - ic_k, fy - th - d), (fx0 - 2 + ic_k, fy - th - d)])
    k.boya(top, '#1F5A3A', mod='yatay', vurus_w=2.4, sapma=0.07, yogunluk=2.0, uzunluk=(4, 8), isik=(fx0, fx1))
    k.altin(top, w=1.4)
    # iç çerçeve
    def pk(u, v):  # kapak yüzeyinde (u: 0..1 en, v: 0..1 derinlik) → nokta
        sol = fx0 - 2 + v * ic_k; sag = fx1 + 2 - v * ic_k
        return (sol + u * (sag - sol), fy - th + 4 - v * (d + 4))
    ic = yol([pk(0.06, 0.12), pk(0.94, 0.12), pk(0.94, 0.88), pk(0.06, 0.88)])
    k.altin(ic, w=1.0)
    # şemse (ortada sivri uçlu oval madalyon)
    cxm, cym = pk(0.5, 0.5)
    sem = []
    for i in range(40):
        a = i / 40 * 2 * math.pi
        rx = 34 * (1 + 0.25 * max(0, math.cos(a)) ** 8 + 0.25 * max(0, -math.cos(a)) ** 8)
        sem.append((cxm + math.cos(a) * rx + math.sin(a) * 0.0, cym + math.sin(a) * 12))
    sp = yumusak_yol(sem, True, 0.4)
    k.altin(sp, dolgu=True)
    # salbekler (şemsenin iki ucunda küçük damla)
    for sg in (-1, 1):
        dp = yumusak_yol([(cxm + sg * 40, cym), (cxm + sg * 47, cym - 4), (cxm + sg * 53, cym), (cxm + sg * 47, cym + 4)], True, 0.4)
        k.altin(dp, dolgu=True)
    # şemse içinde koyu ince rumi çizgisi (göz gibi okunmasın: içi dolu altın kalır)
    q = skia.Path(); q.moveTo(cxm - 20, cym); q.cubicTo(cxm - 8, cym - 8, cxm + 8, cym + 8, cxm + 20, cym)
    k.cizgi(q, (120, 92, 30, 150), w=1.0)
    for u, v in [(0.06, 0.12), (0.94, 0.12), (0.94, 0.88), (0.06, 0.88)]:
        x, y = pk(u, v)
        su = 1 if u < 0.5 else -1; sv = 1 if v < 0.5 else -1
        k.altin(yol([(x, y), (x + su * 20, y), (x, y - sv * 9)]), dolgu=True)

# ---------------------------------------------------------------- iç mekân: duvar, çini, pencere, halı
def ic_duvar(k, x0, x1, y0, y1, cini_y):
    p = yol([(x0, y0), (x1, y0), (x1, cini_y), (x0, cini_y)])
    k.beyaz_boya(p, 'dikey', vurus_w=6)
    # çini kuşağı (sakin, düşük karşıtlık)
    c = yol([(x0, cini_y), (x1, y1), (x1, y1), (x0, y1)])
    cc = yol([(x0, cini_y), (x1, cini_y), (x1, y1), (x0, y1)])
    k.boya(cc, '#E9EEF0', mod='yatay', vurus_w=5, sapma=0.03, yogunluk=1.6, uzunluk=(3, 6))
    # elle boyanmış İznik çinileri: sekiz dilimli lapis penç (fırça dokulu, altın konturlu), turkuaz göbek, dilim aralarında mercan
    # tomurcuk; çini köşelerinde küçük turkuaz rozet. Her çini hafifçe farklı döner ve büyür (damga gibi okunmasın).
    s_ = 60
    r = k.rng
    def dilimli(cx, cy, R, n, faz, derin=0.30, us=0.6):
        pts = []
        for i in range(n * 8):
            a = i / (n * 8) * 2 * math.pi
            pts.append((cx + math.cos(a + faz) * R * (1 - derin + derin * abs(math.cos(a * n / 2)) ** us),
                        cy + math.sin(a + faz) * R * (1 - derin + derin * abs(math.cos(a * n / 2)) ** us)))
        return yumusak_yol(pts, True, 0.45)
    xs = np.arange(x0 + s_ / 2, x1, s_); ys = np.arange(cini_y + 36, y1 - 10, s_)
    for yy in ys[:-1] + s_ / 2:                       # derzler: çok hafif
        k.cizgi(yol([(x0, yy), (x1, yy)], False), (176, 190, 200, 80), w=1.0)
    for xx in xs[:-1] + s_ / 2:
        k.cizgi(yol([(xx, cini_y), (xx, y1)], False), (176, 190, 200, 70), w=1.0)
    for yy in ys:
        for xx in xs:
            cx_, cy_ = xx + r.normal(0, 0.6), yy + r.normal(0, 0.6)
            R = 18.5 * r.uniform(0.95, 1.05); faz = math.pi / 8 + r.normal(0, 0.05)
            for a in range(8):                        # dilim aralarında mercan tomurcuk
                ang = faz + (a + 0.5) * math.pi / 4 + r.normal(0, 0.03); d = R + 3.6
                t_ = yumusak_yol([(-2.6, 0), (0, -2.1 * r.uniform(0.85, 1.15)), (3.8, 0), (0, 2.1 * r.uniform(0.85, 1.15))], True, 0.5)
                m = skia.Matrix(); m.setRotate(math.degrees(ang)); m.postTranslate(cx_ + math.cos(ang) * d, cy_ + math.sin(ang) * d); t_.transform(m)
                k.doldur(t_, ton((205, 104, 92, 225), r.normal(0, 0.05)))
            pn = dilimli(cx_, cy_, R, 8, faz)
            k.boya(pn, ton((122, 158, 208, 255), r.normal(0, 0.03)), mod='yatay', aci=r.uniform(-0.5, 0.5), vurus_w=2.6, sapma=0.10, yogunluk=2.4,
                   uzunluk=(2, 5), koyu='#4E7CC0', acik='#A9C6EA', seyrek=0.16)
            for a in range(8):                        # taç yapraklarının ortasında ince koyu çizgi
                ang = faz + a * math.pi / 4
                k.cizgi(yol([(cx_ + math.cos(ang) * 8.5, cy_ + math.sin(ang) * 8.5), (cx_ + math.cos(ang) * 14.5, cy_ + math.sin(ang) * 14.5)], False), (58, 98, 170, 150), w=1.1)
            k.altin(pn, w=0.95)
            gb = dilimli(cx_, cy_, 6.4, 6, faz, 0.18, 0.8)
            k.boya(gb, '#5BA9AE', mod='yatay', vurus_w=1.6, sapma=0.08, yogunluk=1.8, uzunluk=(2, 4))
            k.altin(gb, w=0.75)
            o_ = skia.Path(); o_.addCircle(cx_, cy_, 1.9); k.doldur(o_, (200, 82, 70, 235))
    for yy in ys[:-1] + s_ / 2:                       # köşe rozetleri
        for xx in xs[:-1] + s_ / 2:
            kr = dilimli(xx + r.normal(0, 0.5), yy + r.normal(0, 0.5), 6.6 * r.uniform(0.92, 1.08), 8, r.uniform(0, 0.4), 0.26, 0.7)
            k.boya(kr, ton((106, 176, 180, 255), r.normal(0, 0.04)), mod='yatay', vurus_w=1.6, sapma=0.09, yogunluk=1.8, uzunluk=(2, 4))
            k.altin(kr, w=0.7)
            o_ = skia.Path(); o_.addCircle(xx, yy, 1.5); k.altin(o_, dolgu=True)
    kirmizi_bant(k, x0, x1, cini_y - 8, 14)
    kirmizi_bant(k, x0, x1, y1 - 12, 12, baklava=False)

def pencere_cerceve(k, cx, by, w, h):
    dis = sivri_kemer(cx, by, w + 60, h + 46, 0.66)
    ic = sivri_kemer(cx, by, w, h, 0.66)
    hal = skia.Op(dis, ic, skia.PathOp.kDifference_PathOp)
    k.beyaz_boya(hal, 'dikey', vurus_w=3, golge=(cx - w, cx + w))
    orta = sivri_kemer(cx, by, w + 26, h + 20, 0.66)
    orta_h = skia.Op(orta, ic, skia.PathOp.kDifference_PathOp)
    k.boya(orta_h, 'kirmizi', mod='dikey', vurus_w=2, sapma=0.07, yogunluk=1.6, uzunluk=(3, 5))
    k.altin(orta, w=1.4); k.altin(ic, w=2.0); k.altin(dis, w=1.2)
    # parmaklık (ince altın şebeke)
    k.c.save(); k.g.save(); k.c.clipPath(ic, skia.ClipOp.kIntersect, True); k.g.clipPath(ic, skia.ClipOp.kIntersect, True)
    for xx in np.linspace(cx - w / 2, cx + w / 2, 4)[1:-1]:
        k.altin(yol([(xx, by - h), (xx, by)], False), w=2.0)
    for yy in np.linspace(by - h * 0.62, by, 4)[1:-1]:
        k.altin(yol([(cx - w / 2, yy), (cx + w / 2, yy)], False), w=2.0)
    k.c.restore(); k.g.restore()
    # pervaz
    k.beyaz_boya(yol([(cx - w / 2 - 40, by), (cx + w / 2 + 40, by), (cx + w / 2 + 34, by + 14), (cx - w / 2 - 34, by + 14)]), 'yatay', vurus_w=2)
    k.altin(yol([(cx - w / 2 - 40, by), (cx + w / 2 + 40, by)], False), w=1.2)

def hali(k, x0, x1, y0, y1, kenar_y):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, '#8A2E2A', mod='yatay', vurus_w=6, sapma=0.05, yogunluk=2.0, uzunluk=(4, 9), koyu='#742522', seyrek=0.05)
    # alt kenar şeridi (bandın altında)
    b = yol([(x0, kenar_y), (x1, kenar_y), (x1, kenar_y + 70), (x0, kenar_y + 70)])
    k.boya(b, '#22396A', mod='yatay', vurus_w=4, sapma=0.06, yogunluk=1.8, uzunluk=(3, 6))
    for i, xx in enumerate(np.arange(x0 + 20, x1, 44)):
        k.altin(yol([(xx - 14, kenar_y + 35), (xx, kenar_y + 21), (xx + 14, kenar_y + 35), (xx, kenar_y + 49)]), dolgu=True)
        if i % 2 == 0:
            cp = skia.Path(); cp.addCircle(xx + 22, kenar_y + 35, 4); k.doldur(cp, '#C8463B')
    k.altin(yol([(x0, kenar_y), (x1, kenar_y)], False), w=1.6)
    k.altin(yol([(x0, kenar_y + 70), (x1, kenar_y + 70)], False), w=1.6)

# ---------------------------------------------------------------- kasabalar
def ev(k, x, by, w, h, cati='#B5553C', r=None):
    p = yol([(x, by), (x + w, by), (x + w, by - h), (x, by - h)])
    k.beyaz_boya(p, 'dikey', vurus_w=max(1.2, w * 0.08), golge=(x, x + w))
    ct = yol([(x - w * 0.08, by - h), (x + w * 1.08, by - h), (x + w / 2, by - h - w * 0.38)])
    k.boya(ct, cati, mod='yatay', vurus_w=max(1, w * 0.06), sapma=0.08, yogunluk=1.5, uzunluk=(2, 4))
    k.cizgi(p, (190, 180, 160, 160), w=0.7)
    for i in range(max(1, int(w / 22))):
        wx = x + (i + 0.5) * w / max(1, int(w / 22))
        kemer_pencere(k, wx, by - h * 0.3, max(3, w * 0.1), h * 0.32, cerceve=None)

def kucuk_cami(k, cx, by, s, seed=0, kursun=('kursun', 'kursun_koyu')):
    w = 70 * s; h = 50 * s
    p = yol([(cx - w / 2, by), (cx + w / 2, by), (cx + w / 2, by - h), (cx - w / 2, by - h)])
    k.beyaz_boya(p, 'dikey', vurus_w=max(1.2, w * 0.06), golge=(cx - w / 2, cx + w / 2))
    k.altin(p, w=max(0.5, 0.8 * s))                  # beyaz gövde, yanındaki beyaz evlerden ince altınla ayrılır
    kirmizi_bant(k, cx - w / 2 - 2, cx + w / 2 + 2, by - h - 5 * s, 5 * s)
    r = w * 0.36
    d = skia.Path(); d.moveTo(cx - r, by - h - 5 * s)
    d.cubicTo(cx - r * 1.02, by - h - 5 * s - r * 0.8, cx - r * 0.5, by - h - 5 * s - r * 1.1, cx, by - h - 5 * s - r * 1.12)
    d.cubicTo(cx + r * 0.5, by - h - 5 * s - r * 1.1, cx + r * 1.02, by - h - 5 * s - r * 0.8, cx + r, by - h - 5 * s); d.close()
    k.boya(d, kursun[0], mod='meridyen', vurus_w=max(1.2, r * 0.1), sapma=0.08, yogunluk=2.2, uzunluk=(2, 5),
           isik=(cx - r, cx + r), koyu=kursun[1])
    k.altin(d, w=max(0.5, s * 0.9))
    alem(k, cx, by - h - 5 * s - r * 1.1, r * 0.55)
    kemer_pencere(k, cx, by - h * 0.15, w * 0.18, h * 0.55, cerceve='kirmizi')
    # minare
    mx = cx + w / 2 + 9 * s; mw = 9 * s; mh = 120 * s
    g = yol([(mx - mw / 2, by), (mx + mw / 2, by), (mx + mw / 2, by - mh * 0.85), (mx - mw / 2, by - mh * 0.85)])
    k.beyaz_boya(g, 'dikey', vurus_w=max(1, mw * 0.2))
    k.altin(g, w=0.6)                                # gövdenin altını önce: şerefenin içinden geçmez
    k.doldur(yol([(mx - mw * 0.8, by - mh * 0.62), (mx + mw * 0.8, by - mh * 0.62), (mx + mw * 0.7, by - mh * 0.58), (mx - mw * 0.7, by - mh * 0.58)]), 'kirmizi')
    kl = yol([(mx - mw * 0.6, by - mh * 0.85), (mx + mw * 0.6, by - mh * 0.85), (mx, by - mh)])
    k.boya(kl, kursun[0], mod='dikey', vurus_w=1, sapma=0.05, yogunluk=1.2, uzunluk=(2, 3))
    k.altin(kl, w=0.6)

def tepe(k, x0, x1, by, h, renk='cimen', seed=0):
    r = np.random.default_rng(seed)
    pts = [(x0, by)]
    for i in range(9):
        u = i / 8
        pts.append((x0 + (x1 - x0) * u, by - h * (0.55 + 0.45 * math.sin(math.pi * u)) + r.normal(0, h * 0.03)))
    pts.append((x1, by))
    p = yumusak_yol(pts, True, 0.4)
    k.boya(p, renk, mod='yatay', vurus_w=8, sapma=0.07, yogunluk=2.0, uzunluk=(4, 9), koyu='cimen_koyu', seyrek=0.05)

def kasaba(k, x0, x1, by, s=1.0, seed=0, cami=True, cami_x=0.5, tepe_h=40, kursun=('kursun', 'kursun_koyu')):
    r = np.random.default_rng(seed)
    tepe(k, x0 - 30 * s, x1 + 30 * s, by + tepe_h * 0.6, tepe_h * s, seed=seed)
    # arkada selviler
    yer = []
    for i in range(int((x1 - x0) / (90 * s))):
        x = x0 + r.uniform(0, x1 - x0)
        cx = x0 + (x1 - x0) * cami_x
        if cami and -48 * s < x - cx < 60 * s: x = cx - 54 * s      # caminin kubbesinden ya da minaresinden çıkıyormuş gibi durmasın
        for _ in range(8):                                          # iki selvi iç içe geçip tek, çift konturlu ağaç gibi okunmasın
            yk = [q for q in yer if abs(q - x) < 23 * s]
            if not yk: break
            x = yk[0] - 25 * s if (cami and x < cx) or x > x1 - 30 * s else yk[0] + 25 * s
        yer.append(x)
        selvi(k, x, by - 2, r.uniform(90, 130) * s, r.uniform(16, 20) * s, seed=int(r.integers(1e6)))
    xs = np.sort(r.uniform(x0, x1 - 60 * s, int((x1 - x0) / (48 * s))))
    for x in xs:
        if cami and abs((x - x0) / (x1 - x0) - cami_x) < 0.12: continue
        w = r.uniform(34, 56) * s; h = r.uniform(26, 46) * s
        ev(k, x, by - abs(r.uniform(-4, 4)) * s, w, h, cati=['#B5553C', '#A94B35', '#C06A45'][int(r.integers(3))], r=r)
    if cami:
        kucuk_cami(k, x0 + (x1 - x0) * cami_x, by, s, seed=seed, kursun=kursun)

# ---------------------------------------------------------------- hurma, çit, gül çalısı, göl
def hurma(k, x, by, h, seed=0):
    r = np.random.default_rng(seed)
    gv = []
    for i in range(14):
        u = i / 13
        gv.append((x + math.sin(u * 1.4) * h * 0.06, by - u * h))
    tp = gv[-1]
    sp = serit(gv, h * 0.05, w_fn=lambda t: 1.0 - 0.3 * t)
    k.boya(sp, '#8A6A45', mod='yatay', vurus_w=2, sapma=0.08, yogunluk=2.0, uzunluk=(1, 2), koyu='#6E5236', seyrek=0.3)
    for i in range(1, 13):
        a, b = gv[i - 1], gv[i]
        k.cizgi(yol([(a[0] - h * 0.026, a[1]), (a[0] + h * 0.026, a[1] - h * 0.01)], False), (100, 76, 50, 160), w=1.0)
    # yapraklar
    for j in range(11):
        a = -math.pi / 2 + (j - 5) * 0.33 + r.normal(0, 0.05)
        L = h * r.uniform(0.36, 0.46)
        pts = []
        for i in range(12):
            u = i / 11
            pts.append((tp[0] + math.cos(a) * L * u, tp[1] + math.sin(a) * L * u + (L * 0.5 * u * u if abs(a + math.pi / 2) > 0.6 else L * 0.25 * u * u)))
        sp = serit(pts, h * 0.07, w_fn=lambda t: np.sin(np.pi * np.clip(t * 0.95 + 0.03, 0, 1)) ** 0.6)
        k.boya(sp, ton(C('yaprak'), r.normal(-0.05, 0.06)), mod='yatay', aci=a, vurus_w=h * 0.012, sapma=0.1, yogunluk=1.6, uzunluk=(2, 4))
        k.cizgi(yumusak_yol(pts, False, 0.5), ton(C('yaprak'), -0.35)[:3] + (180,), w=max(0.6, h * 0.004))
    # hurma salkımları: tacın altından ince altın sapla sarkan, damla biçimli, üç tonda küçük hurmalar
    ton3 = ('#C8743A', '#A8552A', '#DC9650')
    for sgn, boy in ((-1, 1.0), (1, 0.88)):
        bx, by_ = tp[0] + sgn * 0.012 * h, tp[1] + 0.006 * h
        ux, uy = tp[0] + sgn * 0.058 * h, tp[1] + 0.046 * h                  # salkımın başladığı yer
        sq = skia.Path(); sq.moveTo(bx, by_); sq.quadTo(tp[0] + sgn * 0.052 * h, tp[1] + 0.004 * h, ux, uy + 0.05 * h * boy)
        k.altin(sq, w=max(0.9, h * 0.0052))
        n = 30
        for i in range(n):
            v = (i + 0.5) / n                                                # yukarıdan aşağı; altta kalanlar öne biner
            gen = 0.027 * h * math.sin(math.pi * (0.16 + 0.76 * v)) ** 0.8
            px = ux + r.uniform(-1, 1) * gen + sgn * 0.010 * h * v; py = uy + v * 0.112 * h * boy + r.normal(0, 0.003 * h)
            rx, ry = 0.0082 * h * r.uniform(0.85, 1.12), 0.0118 * h * r.uniform(0.88, 1.12)
            o = skia.Path(); o.addOval(skia.Rect(-rx, -ry, rx, ry))
            m = skia.Matrix(); m.setRotate(float(r.normal(sgn * -8, 14))); m.postTranslate(float(px), float(py)); o.transform(m)
            k.doldur(o, ton(C(ton3[int(r.integers(3))]), r.normal(0, 0.05)))
            k.cizgi(o, (112, 62, 30, 120), w=max(0.5, h * 0.0016))
            pr = skia.Path(); pr.addOval(skia.Rect(-rx * 0.45, -ry * 0.62, rx * 0.05, ry * 0.05)); pr.transform(m)
            k.doldur(pr, (246, 208, 150, 95))

def cit(k, x0, x1, by, h, seed=0):
    """budanmış çit bloğu: üst kenarı küçük yaprak öbekleriyle hafif dalgalı, köşeleri yumuşak (düz dikdörtgen değil)"""
    r = np.random.default_rng(seed + 700)
    L = x1 - x0; ks = h * 0.34
    pts = [(x0 + 2, by), (x0 + r.uniform(0.5, 3), by - h * 0.34), (x0 + r.uniform(0.5, 3), by - h * 0.64), (x0 + ks * 0.30, by - h * 0.86)]
    n = max(5, int(round((L - 2 * ks) / (h * 0.25))))
    for i in range(n + 1):
        xx = x0 + ks + (L - 2 * ks) * i / n + (r.normal(0, h * 0.03) if 0 < i < n else 0)
        pts.append((xx, by - h * (0.965 + (0.045 if i % 2 else -0.035) + r.normal(0, 0.016))))
    pts += [(x1 - ks * 0.30, by - h * 0.86), (x1 - r.uniform(0.5, 3), by - h * 0.64), (x1 - r.uniform(0.5, 3), by - h * 0.34), (x1 - 2, by)]
    p = yumusak_yol(pts, False, 0.55); p.close()      # taban düz kapanır (kapalı eğri alt köşeleri yana şişiriyordu)
    k.boya(p, 'selvi', mod='aci', vurus_w=max(2, h * 0.075), sapma=0.11, yogunluk=2.8, uzunluk=(1.3, 2.4), koyu='selvi_koyu', acik='yaprak', seyrek=0.13)
    # üst kenarda ışık alan yapraklar
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    for _ in range(int(L / 5)):
        xx = x0 + r.uniform(0.02, 0.98) * L; yy = by - h * r.uniform(0.72, 0.97); a = r.uniform(-0.9, 0.9); Ly = h * r.uniform(0.09, 0.15)
        sp = serit([(xx + math.cos(a) * Ly * (q / 4 - 0.5), yy + math.sin(a) * Ly * (q / 4 - 0.5)) for q in range(5)], h * 0.07, uc=0.4)
        if sp is not None: k.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(ton(C('yaprak'), r.uniform(-0.02, 0.18))[:3] + (int(r.uniform(110, 190)),))))
    k.c.restore()
    k.cizgi(p, ton(C('selvi_koyu'), -0.2)[:3] + (130,), w=1.0)

def gul_cali(k, x, by, w, h, seed=0, gul_n=4, gul_s=16):
    """gül çalısı: yuvarlak küme, kenarı küçük yaprak öbekleriyle hafif dalgalı; güller silüetin içinde, birbirine binmez"""
    r = np.random.default_rng(seed)
    f1, f2 = r.uniform(0, 2 * math.pi, 2)
    pts = []; n = 27
    for i in range(n):
        a = math.pi + i / (n - 1) * math.pi
        rr = 1 + 0.045 * math.sin(2 * a + f1) + 0.03 * math.sin(5 * a + f2) + (0.022 if i % 2 else -0.022) + r.normal(0, 0.006)
        pts.append((x + math.cos(a) * w / 2 * rr, by + math.sin(a) * h * rr))
    p = yumusak_yol(pts, False, 0.5); p.close()
    k.boya(p, 'yaprak', mod='aci', vurus_w=max(1.6, w * 0.04), sapma=0.12, yogunluk=2.8, uzunluk=(1.2, 2.2), koyu='selvi', acik='#5AA56A', seyrek=0.12)
    # güller: her biri yaprak dalıyla birlikte tümüyle silüetin içinde; merkezleri arasında en az 1,95 gül boyu (başlar birbirine değmez).
    # Her gül için geçerli adaylar arasından öbürlerinden en uzak olanlardan biri seçilir; geçerli yer kalmadıysa gül konmaz.
    R = gul_s * 0.80; yer = []
    ic = lambda gx, gy: gy + R <= by - 1 and all(p.contains(float(gx + (R + 1.5) * math.cos(b)), float(gy + (R + 1.5) * math.sin(b)))
                                                  for b in np.linspace(0, 2 * math.pi, 14, endpoint=False) if gy + (R + 1.5) * math.sin(b) < by)
    for _dene in range(40):                          # hedef sayıya ulaşan ilk diziliş; ulaşılamazsa en çok gül alan
        y_ = []
        for i in range(gul_n):
            aday = []
            for _ in range(300):
                gx, gy = x + r.uniform(-0.46, 0.46) * w, by - r.uniform(0.15, 0.95) * h
                if ic(gx, gy):
                    d = min((math.hypot(gx - q[0], gy - q[1]) for q in y_), default=1e9)
                    if d >= 1.95 * gul_s: aday.append((min(d, 2.5 * gul_s), gx, gy))
                if len(aday) >= 24: break
            if not aday: break
            aday.sort(key=lambda q: -q[0])
            y_.append(aday[int(r.integers(0, max(1, len(aday) // 4)))][1:])
        if len(y_) > len(yer): yer = y_
        if len(yer) == gul_n: break
    for gx, gy in yer:
        gul(k, gx, gy + gul_s * 0.45, gul_s * r.uniform(0.88, 1.08), sapli=False, seed=int(r.integers(1e6)))
    return len(yer)

def gol(k, x0, y0, x1, y1, seed=0, renk='su'):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, renk, mod='yatay', vurus_w=10, sapma=0.06, yogunluk=2.2, uzunluk=(6, 14), koyu='su_koyu', acik='#5A97AA', seyrek=0.06)
