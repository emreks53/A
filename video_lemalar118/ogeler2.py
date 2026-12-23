# ogeler2.py — hazine kapısı, duvar, kapı kanatları, anahtar, güvercin, kürsü ve Mushaf, pencere, çini, halı,
# kasabalar, hurma, çit, gül çalısı, göl
import math, numpy as np, skia
from stil import *
from ogeler import *
from ogeler import _tac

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

def mazgal_dizisi(k, x0, x1, y, h, n=None, tas=None):
    """üstte sivri yapraklı taç dizisi (altın konturlu); y taban. tas=None: beyaz mermer (taç kapı); yoksa (orta, koyu, açık) taş tonları"""
    if n is None: n = max(3, int((x1 - x0) / (h * 0.9)))
    w = (x1 - x0) / n
    for i in range(n):
        cx = x0 + (i + 0.5) * w
        p = skia.Path(); p.moveTo(cx - w * 0.42, y); p.lineTo(cx - w * 0.42, y - h * 0.45)
        p.cubicTo(cx - w * 0.42, y - h * 0.8, cx - w * 0.05, y - h * 0.85, cx, y - h)
        p.cubicTo(cx + w * 0.05, y - h * 0.85, cx + w * 0.42, y - h * 0.8, cx + w * 0.42, y - h * 0.45)
        p.lineTo(cx + w * 0.42, y); p.close()
        if tas is None: k.beyaz_boya(p, 'dikey', vurus_w=max(1.2, w * 0.12))
        else: k.boya(p, tas[0], mod='dikey', vurus_w=max(1.2, w * 0.12), sapma=0.025, yogunluk=1.8, uzunluk=(3, 8), koyu=tas[1], acik=tas[2], seyrek=0.05)
        k.altin(p, w=max(0.6, h * 0.04))

# ---------------------------------------------------------------- tezhip: altın kıvrık dal, küçük yaprak, penç
def altin_yaprak(k, x, y, a, L, w):
    pts = [(x + math.cos(a) * L * u - math.sin(a) * 0.10 * L * math.sin(math.pi * u), y + math.sin(a) * L * u + math.cos(a) * 0.10 * L * math.sin(math.pi * u)) for u in np.linspace(0, 1, 8)]
    k.altin(serit(pts, w, w_fn=lambda t: np.sin(np.pi * np.clip(t ** 0.8, 0, 1)) ** 0.9 + 0.02), dolgu=True)

def penc(k, x, y, r_, renk='#F7F1E8', orta='#C8463B', n=5, faz=-math.pi / 2):
    """penç: n yapraklı küçük çiçek, altın konturlu"""
    p = yumusak_yol(_tac(x, y, r_, n, faz - math.pi / n, basik=1.0, girinti=0.62), True, 0.9)
    k.doldur(p, renk); k.altin(p, w=max(0.8, r_ * 0.11))
    c = skia.Path(); c.addCircle(x, y, r_ * 0.30); k.doldur(c, orta); k.altin(c, w=max(0.6, r_ * 0.08))

def altin_dal(k, noktalar, w=1.5, adim=13, yl=8.5, yw=3.4, bas=0.06, son=0.97, ters=1):
    """altın kıvrık dal: eğri boyunca almaşık küçük yapraklar, ucunda tomurcuk"""
    q = yumusak_yol(noktalar, False, 0.5); k.altin(q, w=w)
    m = skia.PathMeasure(q, False, 1); L = m.getLength(); n = max(2, int(L * (son - bas) / adim))
    for i in range(n):
        pos, tan = m.getPosTan(L * (bas + (son - bas) * (i + 0.5) / n)); a = math.atan2(tan.fY, tan.fX); sg = ters * (1 if i % 2 else -1)
        altin_yaprak(k, pos.fX, pos.fY, a + sg * 0.85, yl * (1 - 0.25 * i / n), yw)
    pos, tan = m.getPosTan(L); altin_yaprak(k, pos.fX, pos.fY, math.atan2(tan.fY, tan.fX), yl * 1.05, yw * 1.25)

# ---------------------------------------------------------------- hazine kapısı (taç kapı) ve duvar
KAPI_W, KAPI_H = 236, 400   # kapı açıklığı

def kapi_acikligi(cx, G):
    return sivri_kemer(cx, G, KAPI_W, KAPI_H, 0.7)

def tac_kapi(k, cx, G, seed=0):
    PW, PH = 440, 640
    x0, x1, y0 = cx - PW / 2, cx + PW / 2, G - PH
    govde = yol([(x0, y0), (x1, y0), (x1, G), (x0, G)])
    k.beyaz_boya(govde, 'dikey', vurus_w=6, golge=(x0, x1))
    for xx in (x0, x1):                              # beyaz gövde gökten, duvardan ve ardındaki beyaz kaideden ince altınla ayrılır
        k.altin(yol([(xx, y0), (xx, G)], False), w=1.4)
    alt_golge(k, x0, x1, y0 + 15, 26, (112, 112, 128, 112))                                                          # kornişin altı
    # taç
    mazgal_dizisi(k, x0 + 6, x1 - 6, y0, 44, n=9)
    kirmizi_bant(k, x0 - 6, x1 + 6, y0, 16)
    # çerçeve bantları
    dikey_bant(k, x0 + 14, y0 + 30, G, 16)
    dikey_bant(k, x1 - 30, y0 + 30, G, 16)
    kirmizi_bant(k, x0 + 14, x1 - 14, y0 + 30, 16)
    # iç yeşil pano + sivri kemerli niş; köşeliklerde pençin çevresinde kıvrılan altın dallar
    ix0, ix1, iy0 = x0 + 44, x1 - 44, y0 + 60
    pano = yol([(ix0, iy0), (ix1, iy0), (ix1, G), (ix0, G)])
    k.guas(pano, 'yesil', 'dikey', w=8, isik=(ix0, ix1), koyu='yesil_koyu', acik='#46C07A')
    ic_golge(k, pano, -7, 10, 6.5, (4, 44, 26, 118))                                                                 # pano çerçeveden bir kademe içeride
    k.altin(pano, w=1.4); k.altin(yol([(ix0 + 7, G), (ix0 + 7, iy0 + 7), (ix1 - 7, iy0 + 7), (ix1 - 7, G)], False), w=0.9)
    for sg in (-1, 1):
        X = lambda v: cx + sg * v
        altin_dal(k, [(X(153), iy0 + 146), (X(157), iy0 + 124), (X(148), iy0 + 96), (X(150), iy0 + 62), (X(136), iy0 + 32),
                      (X(104), iy0 + 28), (X(86), iy0 + 50), (X(94), iy0 + 78), (X(112), iy0 + 84)], w=1.5, adim=14, yl=10, yw=4.0, bas=0.07, ters=sg)
        altin_yaprak(k, X(153.5), iy0 + 154, math.pi / 2 - sg * 0.12, 17, 5.2); penc(k, X(153), iy0 + 148, 6.6, n=5)      # dal, kemerle cetvel arasının en geniş yerindeki küçük pençten çıkar
        altin_dal(k, [(X(100), iy0 + 29), (X(76), iy0 + 22), (X(50), iy0 + 30), (X(30), iy0 + 24), (X(12), iy0 + 30)], w=1.3, adim=13, yl=8, yw=3.4, ters=-sg)
        penc(k, X(118), iy0 + 58, 13, n=6)
    nis = sivri_kemer(cx, G, 300, 520, 0.66)
    k.guas(nis, '#3F72BD', 'dikey', w=8, isik=(cx - 150, cx + 150), koyu='#33609F', acik='#6FA3DC')
    ic_golge(k, nis, -11, 15, 9.0, (10, 24, 62, 138))                                                                 # derin niş: gölge sağ üst kenardan içeri düşer
    k.altin(nis, w=2.0); k.altin(sivri_kemer(cx, G, 316, 536, 0.66), w=1.0); k.altin(sivri_kemer(cx, G, 287, 505, 0.66), w=1.3)      # içteki cetvel nişin kenarına yakın: kapıda duran adamın sarığının tepesine inmez
    for sg in (-1, 1):                               # mavi kemerde iki yandan tepedeki pençe yükselen dallar
        X = lambda v: cx + sg * v
        altin_dal(k, [(X(133), G - 344), (X(121), G - 362), (X(112), G - 384), (X(94), G - 396), (X(80), G - 418), (X(60), G - 428), (X(44), G - 446), (X(26), G - 440), (X(22), G - 428)],
                  w=1.5, adim=12.5, yl=9.5, yw=3.8, ters=sg)
        penc(k, X(134), G - 344, 6.6, n=5); penc(k, X(88), G - 408, 5.4, n=5)
    penc(k, cx, G - 458, 14, n=6)
    # kapı çerçevesi (açıklık etrafı)
    ac = kapi_acikligi(cx, G)
    k.altin(sivri_kemer(cx, G, KAPI_W + 3.6, KAPI_H + 3, 0.7), w=2.0)
    k.doldur(ac, '#1E2A1E')   # açıklık (kanatlar örter)
    # basamak / eşik
    k.doldur(yol([(cx - 170, G - 10), (cx + 170, G - 10), (cx + 176, G), (cx - 176, G)]), 'tas')
    k.altin(yol([(cx - 170, G - 10), (cx + 170, G - 10)], False), w=1.0)

DUVAR_TAS = ('#E7DAC0', '#D8C8A8', '#F3EBD9')      # krem taş: beyaz kapı, kule ve önünden geçen beyaz sarık ondan ayrılır
MAZGAL_TAS = ('#EBE0C6', '#DBCDAC', '#F6EFDD')
def duvar(k, x0, x1, G, h=330, seed=0, nisler=(), mazgal=None):
    """krem taştan bahçe duvarı; nisler: sığ sivri nişlerin merkez x'leri (içlerinde soluk tonlarla vazoda çiçek; uzaktan sakin bir dizi).
    mazgal: taç dizisinin aralıkları [(x0, x1)]: kule ve kapı kenarında yarım yaprak kalmaz"""
    p = yol([(x0, G - h), (x1, G - h), (x1, G), (x0, G)])
    k.boya(p, DUVAR_TAS[0], mod='yatay', vurus_w=6.6, sapma=0.03, yogunluk=2.2, uzunluk=(5, 12), koyu=DUVAR_TAS[1], acik=DUVAR_TAS[2], seyrek=0.05)
    for cx in nisler: cicekli_nis(k, cx, G)
    alt_golge(k, x0, x1, G - h + 15, 24, (104, 88, 72, 112))
    kirmizi_bant(k, x0, x1, G - h, 16)
    for a, b in mazgal or [(x0, x1)]: mazgal_dizisi(k, a, b, G - h, 36, n=int(round((b - a) / 32.4)), tas=MAZGAL_TAS)      # kuledekilerle aynı ende: kamera kayarken seçilir, titreşmez; duvarın taşından: ardındaki beyaz Ravza'dan ayrılır
    kirmizi_bant(k, x0, x1, G - 14, 10, baklava=False)

def cicekli_nis(k, cx, G):
    ns = sivri_kemer(cx, G - 36, 72, 232, 0.70)
    k.doldur(ns, '#EEE9DC'); k.golgele(ns, (cx - 36, 0), (cx + 36, 0), [(255, 255, 255, 80), (150, 128, 100, 14), (150, 128, 100, 66)], [0, 0.58, 1]); ic_golge(k, ns, -5, 8, 4.5, (120, 100, 78, 96))
    k.cizgi(ns, (170, 142, 92, 200), w=1.3)                                  # ton üstüne ton: önünde duran insanla ve tesbihle yarışmaz
    k.cizgi(sivri_kemer(cx - 1.5, G - 34.5, 75, 235, 0.70), (255, 255, 252, 190), w=1.2)
    b = G - 60
    for dx, h, tur in [(-13, 66, 'k'), (13, 66, 'k'), (0, 92, 'g')]:
        q = skia.Path(); q.moveTo(cx, b - 36); q.quadTo(cx + dx * 0.35, b - 36 - h * 0.6, cx + dx, b - 36 - h); k.cizgi(q, (122, 160, 128, 230), w=1.6)
        for u in (0.35, 0.62):
            for sg in (-1, 1):
                px, py = cx + dx * u * u, b - 36 - h * u
                k.doldur(serit([(px + sg * 11 * t, py - 7 * t + 3 * t * t) for t in np.linspace(0, 1, 6)], 4.2, w_fn=lambda t: np.sin(np.pi * np.clip(t, 0, 1)) + 0.03), (138, 172, 140, 230))
        if tur == 'g': penc(k, cx + dx, b - 36 - h - 5, 10, renk='#EBC3C4', orta='#C98790', n=6)
        else: penc(k, cx + dx, b - 36 - h - 4, 7.5, renk='#F7E9E2', orta='#D39A9A', n=5)
    vz = yumusak_yol([(cx - 7, b), (cx - 13, b - 12), (cx - 8, b - 26), (cx - 5, b - 32), (cx - 7, b - 38), (cx + 7, b - 38), (cx + 5, b - 32), (cx + 8, b - 26), (cx + 13, b - 12), (cx + 7, b)], True, 0.4)
    k.doldur(vz, (176, 196, 216, 255)); k.altin(vz, w=1.1)

def kapi_kanadi(k, cx, G, sol=True, seed=0):
    """sol/sağ kanat: ince damarlı ahşap; iki oyma pano, içinde çapraz baklava kafes, kesişmelerinde altın kabara; sağ kanatta kilit"""
    ac = kapi_acikligi(cx, G)
    yarim = yol([(cx - KAPI_W, G - KAPI_H - 5), (cx, G - KAPI_H - 5), (cx, G), (cx - KAPI_W, G)]) if sol else \
        yol([(cx, G - KAPI_H - 5), (cx + KAPI_W, G - KAPI_H - 5), (cx + KAPI_W, G), (cx, G)])
    for cv in (k.c, k.g):
        cv.save(); cv.clipPath(ac, skia.ClipOp.kIntersect, True); cv.clipPath(yarim, skia.ClipOp.kIntersect, True)
    bx0, bx1 = (cx - KAPI_W / 2, cx) if sol else (cx, cx + KAPI_W / 2)
    kutu = yol([(bx0 - 2, G - KAPI_H - 4), (bx1 + 2, G - KAPI_H - 4), (bx1 + 2, G), (bx0 - 2, G)])
    k.guas(kutu, 'ahsap', 'dikey', w=5, sapma=0.05, koyu='ahsap_koyu', acik='#A9764B', boy=(8, 20))
    r = k.rng
    for _ in range(26):                              # ince damarlar
        xx = r.uniform(bx0, bx1); y0 = r.uniform(G - KAPI_H, G - 40); Lh = r.uniform(40, 120)
        k.cizgi(yol([(xx, y0), (xx + r.normal(0, 1.5), y0 + Lh / 2), (xx + r.normal(0, 1.5), y0 + Lh)], False), C('ahsap_koyu')[:3] + (80,), w=1.0)
    def pano(py0, py1, nx, ny):
        x0, x1 = bx0 + 14, bx1 - 14; pr = yol([(x0, py0), (x1, py0), (x1, py1), (x0, py1)])
        k.doldur(pr, (60, 34, 18, 74))
        dx, dy = (x1 - x0) / nx, (py1 - py0) / ny
        k.c.save(); k.c.clipPath(pr, skia.ClipOp.kIntersect, True)
        for d_, c_, w_ in ((1.1, (50, 28, 14, 200), 2.6), (-0.3, (178, 126, 80, 235), 2.0), (-0.9, (212, 164, 116, 130), 0.8)):   # kafes çıtası: gölge (sol altta), gövde, ışık (sağ üstte)
            for i in range(-ny, nx + ny + 1):
                for sg in (-1, 1):
                    k.cizgi(yol([(x0 + i * dx - d_, py0 + d_), (x0 + (i + sg * ny) * dx - d_, py1 + d_)], False), c_, w=w_)
        k.c.restore()
        k.cizgi(yol([(x1 - 1.8, py1 - 2), (x1 - 1.8, py0 + 1.8), (x0 + 2, py0 + 1.8)], False), (46, 26, 14, 170), w=2.4)      # oyuğun gölgesi: ışık sağ üstten
        k.cizgi(yol([(x1 - 2, py1 - 1.6), (x0 + 1.6, py1 - 1.6), (x0 + 1.6, py0 + 2)], False), (206, 156, 106, 150), w=1.5)     # ışık alan kenar
        k.altin(pr, w=1.7)
        for i in range(nx):
            for j in range(ny):
                xx, yy = x0 + (i + 0.5) * dx, py0 + (j + 0.5) * dy
                c = skia.Path(); c.addCircle(xx, yy, 2.9); k.doldur(c, (50, 28, 14, 150))
                c = skia.Path(); c.addCircle(xx - 0.5, yy - 0.5, 2.5); k.altin(c, dolgu=True)
    pano(G - 268, G - 140, 3, 4); pano(G - 125, G - 20, 3, 3)
    ust = sivri_kemer(cx, G - 284, KAPI_W - 28, KAPI_H - 284 - 16, 0.30)      # üstte, kemere oturan düz pano
    for cv in (k.c, k.g): cv.save(); cv.clipRect(skia.Rect(min(cx + 14, bx0 + 14) if sol else cx + 14, G - KAPI_H - 5, cx - 14 if sol else bx1 - 14, G - 284), skia.ClipOp.kIntersect, True)
    k.doldur(ust, (60, 34, 18, 60)); k.altin(ust, w=1.7)
    for cv in (k.c, k.g): cv.restore()
    xk = cx - 14 if sol else cx + 14
    k.altin(yol([(xk, G - 284), (xk, G - KAPI_H + 34)], False), w=1.5); k.altin(yol([(bx0 + 14, G - 284), (bx1 - 14, G - 284)], False), w=1.5)
    ic_golge(k, ac, -8, 12, 6.5, (28, 14, 6, 132))                               # kanatlar kemerin gerisinde: gölge sağ üstten düşer
    for cv in (k.c, k.g): cv.restore()
    # kanat kenar çizgisi (orta derz)
    k.cizgi(yol([(cx, G - KAPI_H + 2), (cx, G)], False), (60, 36, 20, 200), w=2.0)
    hx_, hy_ = (cx - 26 if sol else cx + 26), G - 200                        # halka tokmak ve aynası
    pl = skia.Path(); pl.addCircle(hx_, hy_ - 14, 8.5); k.altin(pl, dolgu=True); k.cizgi(pl, (110, 80, 24, 160), w=0.9)
    h = skia.Path(); h.addCircle(hx_, hy_, 13); k.cizgi(h, (46, 26, 14, 150), w=5.0); k.altin(h, w=3.4)
    if not sol:
        lx, ly = cx + 22, G - 150                                            # kilit aynası
        ayn = yumusak_yol([(lx - 13, ly - 18), (lx, ly - 30), (lx + 13, ly - 18), (lx + 13, ly + 14), (lx, ly + 24), (lx - 13, ly + 14)], True, 0.3)
        k.altin(ayn, dolgu=True); k.cizgi(ayn, (110, 80, 24, 190), w=1.1)

KILIT = lambda cx, G: (cx + 22, G - 156)
def kilit_deligi(k):
    """kilit deliği ayrı parçadır (pivot yuvarlağın merkezi): 10. sahnede anahtarla birlikte döner"""
    d = skia.Path(); d.addCircle(0, 0, 3.8); d.addRect(skia.Rect(-1.9, 1, 1.9, 11)); k.doldur(d, '#2A1A10')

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

# ---------------------------------------------------------------- iç mekân: duvar, çini, pencere, halı

# ---------------------------------------------------------------- kasabalar
def ev(k, x, by, w, h, cati='#B5553C', r=None):
    """köy evi: badana tonu evden eve değişir, saçak altı ve sol yan gölgeli, çatının ışık alan yanı açık, kapı ahşap"""
    r = r or k.rng; duvar_r = ('#FBF8F0', '#F4EAD6', '#F8F2E5', '#EFE6D6')[int(r.integers(4))]
    p = yol([(x, by), (x + w, by), (x + w, by - h), (x, by - h)])
    k.boya(p, duvar_r, mod='dikey', vurus_w=max(1.2, w * 0.09), sapma=0.022, yogunluk=1.4, uzunluk=(3, 6), alfa=(0.35, 0.7))
    k.golgele(p, (x, 0), (x + w, 0), [(150, 132, 104, 96), (150, 132, 104, 0), (150, 132, 104, 0), (150, 132, 104, 34)], [0, 0.34, 0.8, 1])
    k.golgele(p, (0, by - h), (0, by - h * 0.62), [(92, 74, 56, 128), (92, 74, 56, 0)])
    k.cizgi(p, (150, 128, 92, 170), w=max(0.5, w * 0.014))
    n = max(1, int(round(w / 24))) if h > 0 else 1; kap = int(r.integers(0, n)); pw = max(2.4, w * 0.105)
    for i in range(n):
        wx = x + (i + 0.5) * w / n
        if i == kap and w * k.res > 26:
            kp = yol([(wx - pw * 0.72, by), (wx + pw * 0.72, by), (wx + pw * 0.72, by - h * 0.48), (wx, by - h * 0.60), (wx - pw * 0.72, by - h * 0.48)])
            k.doldur(kp, '#7A4C2B'); k.cizgi(kp, (74, 44, 24, 230), w=max(0.5, w * 0.018)); k.cizgi(yol([(wx, by), (wx, by - h * 0.54)], False), (74, 44, 24, 200), w=max(0.4, w * 0.012))
        else: kemer_pencere(k, wx, by - h * 0.30, pw, h * 0.32, cerceve=None)
    tx, ty = x + w / 2, by - h - w * 0.38; sl, sg = x - w * 0.09, x + w * 1.09
    ct = yol([(sl, by - h), (sg, by - h), (tx + w * 0.10, ty), (tx - w * 0.10, ty)])
    k.boya(ct, cati, mod='yatay', vurus_w=max(1, w * 0.06), sapma=0.07, yogunluk=1.6, uzunluk=(2, 5))
    k.golgele(ct, (sl, 0), (sg, 0), [(70, 20, 12, 92), (70, 20, 12, 0), (255, 214, 180, 58)], [0, 0.5, 1])
    m = max(2, int(h * 0 + w * 0.38 / 4.2))
    for i in range(1, m):                                         # kiremit sıraları
        v = i / m; yy = by - h - w * 0.38 * v; k.cizgi(yol([(sl + (tx - w * 0.10 - sl) * v, yy), (sg + (tx + w * 0.10 - sg) * v, yy)], False), (110, 40, 26, 120), w=max(0.4, w * 0.012))
    k.cizgi(ct, (112, 42, 28, 210), w=max(0.5, w * 0.018))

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

def yaprakla(k, p, boy, tonlar=('#1E5535', '#2C6E45', '#3F8C58', '#67AE72'), yog=1.0, r=None):
    """yeşil kümenin içini küçük badem yapraklarla örter: altta koyu, üste ve sağa doğru açılan üç kat (fırça lekesi değil yaprak okunur)"""
    r = r or k.rng; b = p.computeTightBounds(); x0, y0, x1, y1 = b.left(), b.top(), b.right(), b.bottom()
    k.doldur(p, tonlar[0]); k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    for kat, (rn, n) in enumerate(zip(tonlar[1:], (1.5, 1.25, 0.55))):
        for _ in range(int((x1 - x0) * (y1 - y0) / (boy * boy) * n * yog) + 3):
            v = r.uniform(0, 1) ** (1.0 + 0.55 * kat); xx, yy = r.uniform(x0, x1), y0 + v * (y1 - y0)
            if kat == 2 and r.random() > 0.35 + 0.65 * (xx - x0) / (x1 - x0): continue      # en açık yapraklar ışık alan üst ve sağ yanda
            a = -math.pi / 2 + r.normal(0, 0.95); Ly = boy * r.uniform(0.8, 1.25)
            pts = [(xx + math.cos(a) * Ly * (q - 0.5), yy + math.sin(a) * Ly * (q - 0.5)) for q in np.linspace(0, 1, 6)]
            sp = serit(pts, boy * r.uniform(0.38, 0.50), w_fn=lambda t: np.sin(np.pi * np.clip(t ** 0.85, 0, 1)) ** 0.8 + 0.03)
            k.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(ton(C(rn), r.normal(0, 0.05))[:3] + (int(255 * r.uniform(0.75, 1.0)),))))
    k.golgele(p, (0, y0), (0, y1), [(12, 44, 28, 0), (12, 44, 28, 0), (12, 44, 28, 120)], [0, 0.55, 1])      # dibe doğru koyulaşır
    k.c.restore()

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
    yaprakla(k, p, h * 0.15, r=r)
    k.cizgi(p, C('#173F2A')[:3] + (170,), w=1.1)

def gul_cali(k, x, by, w, h, seed=0, gul_n=4, gul_s=16, gullu=True):
    """gül çalısı: yuvarlak küme, kenarı küçük yaprak öbekleriyle hafif dalgalı; güller silüetin içinde, birbirine binmez.
    k=None: çizmez; döner: güllerin yeri [(x, y, boy, tohum)]. gullu=False: yalnız yaprak (gülleri sahne ayrıca açtırır)"""
    r = np.random.default_rng(seed)
    f1, f2 = r.uniform(0, 2 * math.pi, 2)
    pts = []; n = 27
    for i in range(n):
        a = math.pi + i / (n - 1) * math.pi
        rr = 1 + 0.045 * math.sin(2 * a + f1) + 0.03 * math.sin(5 * a + f2) + (0.022 if i % 2 else -0.022) + r.normal(0, 0.006)
        pts.append((x + math.cos(a) * w / 2 * rr, by + math.sin(a) * h * rr))
    p = yumusak_yol(pts, False, 0.5); p.close()
    if k is not None:
        yaprakla(k, p, max(5.0, w * 0.075), ('#22603C', '#337D4C', '#479761', '#74B97C'), r=np.random.default_rng(seed + 300))
        k.cizgi(p, C('#173F2A')[:3] + (170,), w=1.0)
    # güller: her biri yaprak dalıyla birlikte tümüyle silüetin içinde, dipteki yolun ya da taşın örttüğü 12 birimin üstünde; merkezleri arasında en az 1,95 gül boyu (başlar birbirine değmez).
    # Her gül için geçerli adaylar arasından öbürlerinden en uzak olanlardan biri seçilir; geçerli yer kalmadıysa gül konmaz.
    R = gul_s * 0.80; yer = []
    ic = lambda gx, gy: gy + R <= by - 12 and all(p.contains(float(gx + (R + 1.5) * math.cos(b)), float(gy + (R + 1.5) * math.sin(b)))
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
    yer = [(float(gx), float(gy), gul_s * r.uniform(0.88, 1.08), int(r.integers(1e6))) for gx, gy in yer]
    if k is not None and gullu:
        for gx, gy, b, sd in yer: gul(k, gx, gy + gul_s * 0.45, b, sapli=False, seed=sd)
    return yer

def gol(k, x0, y0, x1, y1, seed=0, renk='su'):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, renk, mod='yatay', vurus_w=11, sapma=0.045, yogunluk=2.4, uzunluk=(10, 22), koyu='#37748A', acik='#5492A6', seyrek=0.07, alfa=(0.4, 0.75))
