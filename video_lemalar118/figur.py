# figur.py — tek erkek figür (beyaz sarık, çivit cübbe, kırmızı kuşak, kısa sakal), yandan, sağa bakar.
# Ölçü: ayakta boy 420 (ayak tabanı y=0, yukarı eksi). Parçalar ayrı sprite; pivotlar eklemlerde.
import math, numpy as np, skia
from stil import *
from motor import Sprite, parca, Dugum, Orgu, rampa, klamp, smooth, lerp, yolculuk_u

RES = 3.0
CIZ = 1.3   # kontur kalınlığı
KREM = '#DECFAF'   # iç entari (ön şerit)

def _kontur(k, p, renk, w=CIZ, a=255):
    c = C(renk) if isinstance(renk, str) else renk
    k.cizgi(p, c[:3] + (a,), w=w)

# ---------------------------------------------------------------- baş (sarık, yüz, sakal)
def bas(k, dx=0.0, dy=0.0, renkler=None):
    rk = dict(ten='ten', golge='ten_golge', sakal='sakal', sarik='beyaz')
    if renkler: rk.update(renkler)
    T = lambda pts: [(x + dx, y + dy) for x, y in pts]
    # boyun
    k.doldur(yumusak_yol(T([(-9, -352), (15, -352), (17, -327), (-11, -327)]), True, 0.2), rk['golge'])
    # yüz
    yuz = T([(-20, -372), (-16, -388), (4, -396), (26, -392), (31, -384), (33.6, -376.5), (33.2, -372), (35.6, -367.6),
             (38.9, -362.9), (39.9, -360.2), (38.4, -357.6), (35, -356.9), (35, -352), (34, -344), (30, -336), (18, -331), (4, -334),
             (-8, -342), (-16, -354)])
    p = yumusak_yol(yuz, True, 0.33)
    k.boya(p, rk['ten'], mod='yatay', vurus_w=2.2, sapma=0.035, yogunluk=1.4, uzunluk=(2, 4), isik=(-20 + dx, 40 + dx))
    _kontur(k, p, ton(C(rk['golge']), -0.25), w=1.0, a=200)
    yn = skia.Path(); yn.addOval(skia.Rect(8 + dx, -366 + dy, 24 + dx, -355 + dy))
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    k.c.drawPath(yn, skia.Paint(AntiAlias=True, Color=skia.Color(214, 128, 98, 52), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3.0))); k.c.restore()
    kn = skia.Path(); kn.moveTo(34.6 + dx, -361.6 + dy); kn.quadTo(33.4 + dx, -359.4 + dy, 34.9 + dx, -357.6 + dy)
    _kontur(k, kn, ton(C(rk['golge']), -0.25), w=0.8, a=150)
    # sakal + bıyık
    sk = T([(-7, -373), (-4, -361), (5, -354), (17, -352.5), (26, -355.5), (34, -355.5), (37.5, -352), (37.5, -345),
            (34.5, -337), (26, -330), (14, -326.5), (2, -329.5), (-8, -337), (-12, -350), (-11.5, -365)])
    p = yumusak_yol(sk, True, 0.4)
    k.boya(p, rk['sakal'], mod='dikey', vurus_w=1.6, sapma=0.10, yogunluk=1.8, uzunluk=(2, 4))
    _kontur(k, p, ton(C(rk['sakal']), -0.35), w=0.8, a=180)
    # kulak
    ku = skia.Path(); ku.addOval(skia.Rect(-6 + dx, -375 + dy, 2.5 + dx, -360 + dy))
    k.doldur(ku, rk['ten']); _kontur(k, ku, ton(C(rk['golge']), -0.2), w=0.9, a=220)
    ic = skia.Path(); ic.moveTo(-1 + dx, -371 + dy); ic.quadTo(-4 + dx, -367 + dy, -1 + dx, -363 + dy)
    _kontur(k, ic, ton(C(rk['golge']), -0.25), w=0.8, a=170)
    # göz ve kaş
    goz = yumusak_yol(T([(20.8, -370.4), (24.6, -373.2), (29.4, -371.0), (25.0, -368.4)]), True, 0.45)
    k.doldur(goz, '#2A1E16')
    kp = skia.Path(); kp.moveTo(20 + dx, -371.2 + dy); kp.quadTo(24.5 + dx, -374.6 + dy, 30 + dx, -371.6 + dy)
    k.cizgi(kp, (52, 36, 28, 200), w=0.9)
    kas = skia.Path(); kas.moveTo(18 + dx, -376.5 + dy); kas.quadTo(25 + dx, -379.5 + dy, 31.5 + dx, -377.2 + dy)
    k.cizgi(kas, ton(C(rk['sakal']), -0.1), w=2.0)
    # sarık
    sr = T([(-23, -352), (-31, -369), (-31, -391), (-21, -410), (0, -421.5), (22, -417), (36.5, -403), (38.5, -391),
            (34, -382.5), (20, -381.5), (6, -378.5), (-4, -375.5), (-14, -366)])
    p = yumusak_yol(sr, True, 0.42)
    k.beyaz_boya(p, yon='yatay', vurus_w=2.4, golge=(-31 + dx, 38 + dx))
    # kıvrımlar
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    for (a, b, c_) in [((-31, -364), (2, -376), (38, -388)), ((-32, -377), (2, -389), (38, -399)),
                       ((-31, -390), (0, -401), (33, -411)), ((-26, -402), (-2, -412), (24, -419)),
                       ((-16, -412), (-4, -418), (10, -423))]:
        q = skia.Path(); q.moveTo(a[0] + dx, a[1] + dy); q.quadTo(b[0] + dx, b[1] + dy, c_[0] + dx, c_[1] + dy)
        k.cizgi(q, ton(C('sarik_golge'), -0.06)[:3] + (235,), w=2.0)
        q2 = skia.Path(); q2.moveTo(a[0] + dx, a[1] + dy - 2.2); q2.quadTo(b[0] + dx, b[1] + dy - 2.2, c_[0] + dx, c_[1] + dy - 2.2)
        k.cizgi(q2, (255, 255, 252, 150), w=1.0)
    k.c.restore()
    alt = skia.Path(); alt.moveTo(34 + dx, -383 + dy); alt.quadTo(10 + dx, -380 + dy, -14 + dx, -367 + dy)
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    k.cizgi(alt, ton(C('sarik_golge'), -0.08)[:3] + (200,), w=1.4)
    k.c.restore()
    _kontur(k, p, ton(C('sarik_golge'), -0.30), w=1.0, a=210)

# ---------------------------------------------------------------- gövde (ayakta)
CUBBE = [(-8, -334), (-22, -330), (-32, -318), (-37, -296), (-37, -268), (-34, -246), (-37, -214), (-44, -150),
         (-52, -80), (-58, -30), (-60, -14), (-30, -10), (10, -10), (40, -11), (54, -14), (50, -50), (44, -120),
         (38, -190), (33, -236), (35, -262), (38, -288), (32, -314), (20, -328), (10, -334)]

def _entari(k, p, vurus_w):
    """iç entari: duvarın, sarığın beyazından ayrılan sıcak krem; koyuca kontur (beyaz duvarın önünde de cübbenin parçası olarak okunur)"""
    k.boya(p, KREM, mod='dikey', vurus_w=vurus_w, sapma=0.035, yogunluk=1.6, uzunluk=(3, 7))
    k.cizgi(p, ton(C(KREM), -0.45)[:3] + (225,), w=1.15)

def _kivrim(k, govde_yolu, renk, liste, w=7.0):
    """dökümlü kıvrımlar: her biri aşağı doğru genişleyen yumuşak gölge, yanında ince ışık; liste: [(üst, orta, alt)]"""
    koyu, acik = ton(C(renk), -0.40), ton(C(renk), 0.30)
    k.c.save(); k.c.clipPath(govde_yolu, skia.ClipOp.kIntersect, True)
    for a, b, c_ in liste:
        pts = [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * b[0] + u * u * c_[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * b[1] + u * u * c_[1]) for u in np.linspace(0, 1, 14)]
        g = serit(pts, w, w_fn=lambda t: 0.10 + 0.90 * t ** 1.1)
        k.c.drawPath(g, skia.Paint(AntiAlias=True, Color=skia.Color(*koyu[:3], 92)))
        k.cizgi(yol([(x + ISIK_YON[0] * w * 0.32 * (i / 13), y) for i, (x, y) in enumerate(pts)], False), acik[:3] + (80,), w=1.0)
        k.cizgi(yol(pts, False), koyu[:3] + (120,), w=1.0)
    k.c.restore()

def _zih(k, noktalar, w=1.15, gerilim=0.45):
    """ince altın zıh: cübbenin ön kenarı, etek ve yen ağzı"""
    k.altin(yumusak_yol(noktalar, False, gerilim), w=w)

def govde(k, renk='civit', kusak='kusak', basrenk=None):
    p = yumusak_yol(CUBBE, True, 0.45)
    koyu = ton(C(renk), -0.28)
    # beyaz entari (ön açıklıkta)
    en = yumusak_yol([(29, -234), (37, -234), (52, -16), (41, -12), (31, -120)], True, 0.3)
    k.guas(p, renk, 'dikey', w=5.5, isik=(-52, 52), sapma=0.035, boy=(6, 15), kars=0.30, alfa=(0.35, 0.7))
    _kivrim(k, p, renk, [((-20, -228), (-26, -120), (-36, -6)), ((-3, -228), (-4, -120), (-9, -6)), ((14, -228), (17, -120), (20, -6))])
    k.c.save(); k.g.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True); k.g.clipPath(p, skia.ClipOp.kIntersect, True)      # şerit etek çizgisinde biter, altından diş gibi sarkmaz
    _entari(k, en, 2.2)
    _zih(k, [(27.6, -230), (29.4, -120), (39.4, -10)])
    k.altin(yumusak_yol([(-63, -21), (-30, -17.5), (10, -17.5), (39, -18.5)], False, 0.45), w=1.15)      # etek zıhı
    k.c.restore(); k.g.restore()
    # kuşak
    k.c.save(); k.g.save()
    k.c.clipPath(p, skia.ClipOp.kIntersect, True); k.g.clipPath(p, skia.ClipOp.kIntersect, True)
    band = yol([(-70, -253), (70, -253), (70, -231), (-70, -231)])
    k.boya(band, kusak, mod='yatay', vurus_w=2.2, sapma=0.07, yogunluk=1.6, uzunluk=(3, 6), isik=(-40, 40))
    for yy in (-247.5, -242.5, -237.0):                                   # sarılı kumaşın katları
        k.cizgi(yumusak_yol([(-70, yy + 1.2), (-10, yy - 1.0), (70, yy + 1.6)], False), ton(C(kusak), -0.30)[:3] + (120,), w=0.9)
    for yy in (-252, -232):
        k.altin(yol([(-70, yy), (70, yy)], False), w=1.0)
    k.c.restore(); k.g.restore()
    _kontur(k, p, koyu, w=CIZ, a=230)
    # yaka (beyaz)
    y_ = serit([(-11, -333), (0, -336.5), (12, -334.5), (21, -328)], 5.5, uc=0.2)
    k.beyaz_boya(y_, vurus_w=1.5); k.cizgi(y_, ton(C('entari'), -0.3)[:3] + (170,), w=0.7)
    bas(k, renkler=basrenk)

# ---------------------------------------------------------------- kollar (pivot omuz)
KOL_SARKIK = [(-10, -326), (8, -332), (22, -324), (24, -300), (24, -250), (27, -200), (31, -176), (16, -172.5),
              (2, -175), (-2, -210), (-8, -260), (-13, -300)]
EL_SARKIK = [(5, -177), (27.5, -178), (29.5, -162), (25, -150.5), (16, -146.5), (9, -151.5), (6, -164)]

def _el(k, pts, ten='ten'):
    p = yumusak_yol(pts, True, 0.45)
    k.boya(p, ten, mod='yatay', vurus_w=1.6, sapma=0.04, yogunluk=1.2, uzunluk=(2, 3))
    _kontur(k, p, ton(C('ten_golge'), -0.25), w=0.9, a=210)
    return p

def _parmak(k, cizgiler, ten='ten'):
    """kapalı elde parmakların arasını gösteren kısa, yumuşak çizgiler"""
    for a, b, c_ in cizgiler:
        q = skia.Path(); q.moveTo(*a); q.quadTo(*b, *c_); k.cizgi(q, ton(C('ten_golge'), -0.25)[:3] + (165,), w=0.8)

def parmak_ucu(cv, a, x, y, L=9.5, h=5.0, aci=8.0, ten='ten'):
    """tesbihi tutan alt parmak: ipin üst ucunu örter (tesbih elin altından değil, parmağın üstünden sarkar)"""
    cv.save(); cv.translate(x, y); cv.rotate(aci); r = skia.RRect.MakeRectXY(skia.Rect(-L * 0.62, -h / 2, L * 0.38, h / 2), h / 2, h / 2)
    cv.drawRRect(r, skia.Paint(AntiAlias=True, Color=skia.Color(*[int(v) for v in C(ten)[:3]], int(255 * a))))
    q = skia.Path(); q.moveTo(-L * 0.52, h / 2 - 0.2); q.lineTo(L * 0.38 - h / 2, h / 2); q.quadTo(L * 0.42, h / 2, L * 0.38, 0); q.quadTo(L * 0.42, -h / 2, L * 0.38 - h / 2, -h / 2); q.lineTo(-L * 0.30, -h / 2 + 0.2)
    cv.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=0.8, StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(*[int(v) for v in ton(C('ten_golge'), -0.25)[:3]], int(190 * a)))); cv.restore()

def kol_sarkik(k, renk, ten='ten'):
    el = _el(k, EL_SARKIK, ten)
    _parmak(k, [((12.6, -148.4), (13.4, -153), (12.8, -157.5)), ((17.6, -147.0), (18.2, -152), (17.6, -157.5)), ((22.4, -148.6), (22.8, -152.6), (22.0, -157))], ten)
    q = skia.Path(); q.moveTo(25, -169); q.quadTo(23.5, -163, 21, -159)
    k.cizgi(q, ton(C('ten_golge'), -0.2)[:3] + (170,), w=0.8)
    p = yumusak_yol(KOL_SARKIK, True, 0.42)
    k.guas(p, renk, 'dikey', w=5.0, isik=(-14, 34), sapma=0.035, boy=(5, 13), kars=0.28, alfa=(0.35, 0.7))
    _kivrim(k, p, renk, [((2, -300), (4, -240), (12, -180))], w=5.0)
    # yen kenarı: ince altın zıh
    k.altin(yol([(2.0, -181.0), (30.6, -183.0)], False), w=1.3)
    k.cizgi(yol([(2.4, -178.4), (30.6, -180.4)], False), ton(C(renk), -0.3)[:3] + (150,), w=0.8)
    _kontur(k, p, ton(C(renk), -0.3), w=CIZ, a=230)

# bükük kol (ayakta, tesbih önde)
KOL_BUKUK = [(-10, -326), (8, -332), (22, -324), (24, -300), (22, -272), (30, -259), (56, -255), (63, -251),
             (63, -229), (52, -221), (31, -225), (10, -233), (-4, -248), (-10, -272), (-13, -300)]
EL_BUKUK = [(60, -250), (73, -252.5), (80, -244), (78.5, -233), (69, -230), (60, -234.5)]
TESBIH_BUKUK = (71, -233)

def kol_bukuk(k, renk, ten='ten'):
    _el(k, EL_BUKUK, ten)
    _parmak(k, [((80.0, -246.2), (75.6, -247.4), (72.2, -246.2)), ((80.2, -241.2), (75.6, -242.2), (72.0, -240.8))], ten)
    p = yumusak_yol(KOL_BUKUK, True, 0.38)
    k.guas(p, renk, 'dikey', w=5.0, isik=(-14, 62), sapma=0.035, boy=(4, 11), kars=0.26, alfa=(0.35, 0.7), aci=1.25)
    k.altin(yol([(59.4, -252.6), (59.8, -228.4)], False), w=1.3)
    _kontur(k, p, ton(C(renk), -0.3), w=CIZ, a=230)

# ---------------------------------------------------------------- ayakkabı (pivot taban ortası)
DUR_ON, DUR_ARKA = 29.0, -13.0      # duruşta iki ayak: öndekinin kalkık burnu eteğin önünde görünür, arkadaki yarım ayak geride (tek çubuk gibi okunmaz)
def ayakkabi(k, renk='ayakkabi'):
    p = yumusak_yol([(-17, -1), (-18, -10), (-12, -14.5), (8, -14), (22, -9), (30, -9.5), (33, -11.5), (29, -3), (20, 0)], True, 0.35)
    k.boya(p, renk, mod='yatay', vurus_w=1.8, sapma=0.07, yogunluk=1.5, uzunluk=(3, 5), isik=(-18, 30))
    _kontur(k, p, ton(C(renk), -0.35), w=1.0, a=220)

# ---------------------------------------------------------------- diz çökmüş (topuklar üstünde oturuş)
DIZ_CUBBE = [(-8, -212), (-22, -208), (-32, -196), (-37, -174), (-37, -146), (-36, -124), (-42, -102), (-50, -74),
             (-54, -42), (-56, -14), (-50, -2), (0, -1), (60, -1), (96, -2), (106, -13), (108, -29), (101, -43),
             (82, -55), (54, -69), (37, -86), (33, -118), (35, -146), (38, -168), (32, -192), (20, -206), (10, -212)]
DY_DIZ = 122  # baş/yaka kayması

def govde_diz(k, renk='civit', kusak='kusak', basrenk=None):
    # arkada ayak tabanı
    t = yumusak_yol([(-66, -1), (-67, -10), (-58, -14), (-44, -12), (-42, -1)], True, 0.35)
    k.boya(t, 'ayakkabi', mod='yatay', vurus_w=1.8, sapma=0.07, yogunluk=1.5, uzunluk=(3, 5))
    _kontur(k, t, ton(C('ayakkabi'), -0.35), w=1.0, a=220)
    p = yumusak_yol(DIZ_CUBBE, True, 0.42)
    koyu = ton(C(renk), -0.28)
    k.guas(p, renk, 'dikey', w=5.5, sapma=0.035, boy=(5, 13), alfa=(0.35, 0.7))
    # ışık sağ üstten: sırt gölgede; aydınlık, uyluğun üst kenarından aşağıya doğru kumaşta yumuşakça erir (dik kenarlı leke olmaz)
    kg = ton(C(renk), -0.42)[:3]; ka = tuple(min(255, int(v * 1.34 + 12)) for v in C(renk)[:3])      # açık ton: aynı renk, daha aydınlık (kireçlenmez)
    kes = lambda ya, yb: skia.Op(p, yol([(-80, ya), (130, ya), (130, yb), (-80, yb)]), skia.PathOp.kIntersect_PathOp); kucak, gogus = kes(-110, 10), kes(-220, -130)      # kuşağın altı ve üstü
    if ISIK_YON[0] > 0:
        k.golgele(p, (-56, 0), (34, 0), [kg + (96,), kg + (46,), kg + (0,)], [0, 0.45, 1])
        k.golgele(kucak, (74, -66), (34, 4), [ka + (128,), ka + (84,), ka + (28,), ka + (0,)], [0, 0.34, 0.72, 1]); k.golgele(gogus, (38, 0), (2, 0), [ka + (110,), ka + (0,)])
    else:                                            # sırtı ışığa dönük: sırt ve omuz aydınlık, göğüs ile dizin önü gölgede; uyluğun üstü hafifçe ışık alır
        k.golgele(kucak, (112, 0), (22, 0), [kg + (104,), kg + (58,), kg + (0,)], [0, 0.5, 1]); k.golgele(gogus, (38, 0), (-12, 0), [kg + (88,), kg + (0,)])
        k.golgele(p, (-56, 0), (2, 0), [ka + (96,), ka + (112,), ka + (0,)], [0, 0.35, 1]); k.golgele(kucak, (60, -72), (44, -30), [ka + (70,), ka + (0,)])
    _kivrim(k, p, renk, [((-24, -106), (-30, -60), (-42, 0)), ((-2, -104), (12, -46), (22, 0)), ((18, -92), (46, -48), (72, 0))])
    # beyaz entari: kuşağın altından, cübbenin ön kenarı boyunca dize ve eteğe dek iner (ayakta pozdaki şeridin eşi; kucakta küt kesilmez).
    # dış kenarı cübbenin kenarından taşar, kırpma onu tam kenara oturtur.
    en = yumusak_yol([(29, -110), (40, -110), (46, -86), (62, -76), (86, -62), (107, -50), (118, -30), (114, -8), (106, 4),
                      (91, 3), (98.5, -14), (100, -28), (94, -37.5), (78, -48.5), (51, -62), (34.5, -79), (30, -96)], True, 0.35)
    k.c.save(); k.g.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True); k.g.clipPath(p, skia.ClipOp.kIntersect, True)
    _entari(k, en, 2.0)
    _zih(k, [(28.6, -110), (33.0, -78.4), (50, -60.6), (77.2, -47), (92.8, -36.6), (98.6, -28), (97.0, -14.4), (90, 2)])
    k.altin(yumusak_yol([(-60, -9.5), (0, -8), (60, -8), (91, -8.6)], False, 0.45), w=1.15)      # etek zıhı
    k.c.restore(); k.g.restore()
    k.c.save(); k.g.save()
    k.c.clipPath(p, skia.ClipOp.kIntersect, True); k.g.clipPath(p, skia.ClipOp.kIntersect, True)
    band = yol([(-70, -131), (70, -131), (70, -109), (-70, -109)])
    k.boya(band, kusak, mod='yatay', vurus_w=2.2, sapma=0.07, yogunluk=1.6, uzunluk=(3, 6), isik=(-40, 40))
    for yy in (-125.5, -120.5, -115.0):
        k.cizgi(yumusak_yol([(-70, yy + 1.2), (-10, yy - 1.0), (70, yy + 1.6)], False), ton(C(kusak), -0.30)[:3] + (120,), w=0.9)
    for yy in (-130, -110):
        k.altin(yol([(-70, yy), (70, yy)], False), w=1.0)
    k.c.restore(); k.g.restore()
    _kontur(k, p, koyu, w=CIZ, a=230)
    y_ = serit([(-11, -333 + DY_DIZ), (0, -336.5 + DY_DIZ), (12, -334.5 + DY_DIZ), (21, -328 + DY_DIZ)], 5.5, uc=0.2)
    k.beyaz_boya(y_, vurus_w=1.5); k.cizgi(y_, ton(C('entari'), -0.3)[:3] + (170,), w=0.7)
    bas(k, 0, DY_DIZ, renkler=basrenk)

# diz çökmüşken tesbihli kol: omuz (8,-196) → dirsek (16,-130) → el göğüs önünde
KOL_DIZ = [(-9, -204), (9, -210), (23, -202), (25, -180), (24, -150), (30, -138), (48, -152), (56, -157),
           (60, -138), (50, -128), (34, -116), (16, -110), (2, -124), (-4, -150), (-10, -180)]
EL_DIZ = [(52, -158), (64, -162), (71, -155), (70, -144), (61, -140), (53, -144)]
TESBIH_DIZ = (63, -141)

def kol_diz(k, renk, ten='ten'):
    _el(k, EL_DIZ, ten)
    _parmak(k, [((71.0, -156.4), (66.8, -157.6), (63.4, -156.4)), ((71.6, -151.4), (67.0, -152.6), (63.2, -151.2))], ten)
    p = yumusak_yol(KOL_DIZ, True, 0.38)
    k.guas(p, renk, 'dikey', w=5.0, isik=(-14, 60), sapma=0.035, boy=(4, 11), kars=0.26, alfa=(0.35, 0.7), aci=1.2)
    k.altin(yol([(52.8, -157.4), (57.0, -136.4)], False), w=1.3)
    _kontur(k, p, ton(C(renk), -0.3), w=CIZ, a=230)

# ---------------------------------------------------------------- tesbih (her karede çizilir)
TESBIH_RENK = (128, 52, 40)

def tesbih_ciz(cv, t, a, ax, ay, boy=54, cek=None, salin=0.0):
    """ax,ay: elde tutulan nokta (yerel); boy: sarkma; cek(t): çekilen tane sayısı (kesirli)"""
    n = 33
    faz = cek(t) if cek else 0.0
    ang = math.radians(salin)
    pts = []
    # U halkası: sol kol aşağı, dip yay, sağ kol yukarı
    m = 120
    for i in range(m):
        u = i / (m - 1)
        if u < 0.4:
            v = u / 0.4; x = -3.0 - 3.5 * math.sin(v * math.pi / 2); y = v * (boy - 7)
        elif u < 0.6:
            v = (u - 0.4) / 0.2; th = math.pi * v
            x = -6.5 * math.cos(th); y = boy - 7 + 7 * math.sin(th)
        else:
            v = (u - 0.6) / 0.4; x = 3.0 + 3.5 * math.sin((1 - v) * math.pi / 2); y = (1 - v) * (boy - 7)
        pts.append((x, y))
    pts = np.array(pts)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    L = seg[-1]
    cv.save(); cv.translate(ax, ay); cv.rotate(salin)
    ip = skia.Paint(AntiAlias=True, Color=skia.Color(70, 30, 22, int(150 * a)), Style=skia.Paint.kStroke_Style, StrokeWidth=0.6)
    pa = skia.Path(); pa.moveTo(*pts[0])
    for q in pts[1:]: pa.lineTo(*q)
    cv.drawPath(pa, ip)
    bp = skia.Paint(AntiAlias=True, Color=skia.Color(*TESBIH_RENK, int(255 * a)))
    hp = skia.Paint(AntiAlias=True, Color=skia.Color(214, 150, 120, int(150 * a)))
    for i in range(n):
        s = ((i + faz) % n) / n * (L * 0.96) + L * 0.02
        j = np.searchsorted(seg, s); j = min(max(j, 1), m - 1)
        f = (s - seg[j - 1]) / max(1e-6, seg[j] - seg[j - 1])
        x, y = pts[j - 1] + (pts[j] - pts[j - 1]) * f
        cv.drawCircle(x, y, 1.75, bp)
        cv.drawCircle(x + 0.5, y - 0.6, 0.55, hp)
    # imame + püskül
    cv.drawOval(skia.Rect(-1.8, boy - 1, 1.8, boy + 7), bp)
    gp = skia.Paint(AntiAlias=True, Color=skia.Color(206, 174, 78, int(255 * a)))
    pk = skia.Path(); pk.moveTo(-1.2, boy + 6.5); pk.lineTo(1.2, boy + 6.5); pk.lineTo(3.0, boy + 15); pk.lineTo(-3.0, boy + 15); pk.close()
    cv.drawPath(pk, gp)
    cv.restore()

_ILMEK = yumusak_yol([(-2.5, 0), (-6.5, 26), (-6, 41), (0, 46), (6, 41), (6.5, 26), (2.5, 0)], False, 0.5)
def tesbih_ilmek(cv, a, boy, salin):
    cv.save(); cv.rotate(salin); cv.scale(1, boy / 46)
    cv.drawPath(_ILMEK, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.6, StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(*TESBIH_RENK, int(255 * a))))
    cv.drawLine(0, 47, 0, 58, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.6, Color=skia.Color(206, 174, 78, int(255 * a)))); cv.restore()

def yer_golgesi(cx, rx, ry=5.2, koyuluk=66):
    """figürün bastığı yerde yumuşak, alçak temas gölgesi"""
    p = skia.Paint(AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.6))
    def f(cv, t, a):
        p.setColor(skia.Color(34, 38, 26, int(koyuluk * a))); cv.drawOval(skia.Rect(cx - rx, -ry * 0.8, cx + rx, ry), p)
    return f

# ---------------------------------------------------------------- hareket: kumaş, dirsek, nefes, göz
def don(a):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, -s_], [s_, c]])

DIRSEK = 78.0                                   # omuzdan dirseğe; sarkık kolda el noktası omuzdan (5, 158)
def kol_dugumu(sp, x, y, ust, dirsek, bilek=None, yar=20.0):
    """tek parça kol sprite'ı: omuzdan ust(t)°, dirsekte (±20 px'lik yumuşak bölgede) dirsek(t)° daha döner; eksi = öne.
    bilek(t) 0..1: el kendi ekseninde yuvarlanırken %22 daralır (ortada en dar)"""
    px, py = sp.pivot
    def buk(X, Y, t):
        s_, n = Y - py, X - px; S_ = np.linspace(-30, 190, 80)
        w = np.clip((S_ - (DIRSEK - yar)) / (2 * yar), 0, 1); w = w * w * (3 - 2 * w)
        th = math.radians(ust(t)) + math.radians(dirsek(t)) * w; ds = S_[1] - S_[0]
        dx, dy = -np.sin(th), np.cos(th)
        cx = np.r_[0, np.cumsum((dx[1:] + dx[:-1]) / 2 * ds)]; cy = np.r_[0, np.cumsum((dy[1:] + dy[:-1]) / 2 * ds)]
        cx -= np.interp(0, S_, cx); cy -= np.interp(0, S_, cy)
        if bilek is not None: n = n * (1 - 0.22 * math.sin(math.pi * bilek(t)) * rampa(138, 150, s_))
        TH = np.interp(s_, S_, th)
        return px + np.interp(s_, S_, cx) + n * np.cos(TH), py + np.interp(s_, S_, cy) + n * np.sin(TH)
    return Orgu(sp, buk, nx=6, ny=40, x=x, y=y)

def kol_ik(hx, hy):
    """omuza göre el noktası → (üst kol°, dirsek°). Dirsek hep aşağıda ve geride kalır (ters bükülmez)."""
    l2 = math.hypot(5.0, 158.0 - DIRSEK); d = min(math.hypot(hx, hy), DIRSEK + l2 - 0.05)
    a = math.degrees(math.acos(klamp((DIRSEK ** 2 + d * d - l2 * l2) / (2 * DIRSEK * d), -1, 1)))
    f = 180 - math.degrees(math.acos(klamp((DIRSEK ** 2 + l2 * l2 - d * d) / (2 * DIRSEK * l2), -1, 1)))
    return -(math.degrees(math.atan2(hx, hy)) - a), -f + math.degrees(math.atan2(5.0, 158.0 - DIRSEK))

def nefes_egri(t, faz=0.0, per=4.0):
    """nefes: 1,5 sn alış, kısa duruş, 1,9 sn veriş, dinlenme; 0..1"""
    p = ((t / per + faz) % 1.0) * 4.0
    return smooth(p / 1.5) if p < 1.5 else 1.0 if p < 1.7 else 1 - smooth((p - 1.7) / 1.9) if p < 3.6 else 0.0

def cekis_egrisi(t, anlar):
    """tane çekişinde elin inip dönmesi: 0,14 sn iniş, 0,48 sn dönüş; 0..1"""
    return sum(smooth((t - a) / 0.14) if t - a < 0.14 else 1 - smooth((t - a - 0.14) / 0.48) for a in anlar if 0 < t - a < 0.62)

def sarkac(t, anlar, A=6.5, f=1.15, k=2.3):
    """her çekişin tesbihte bıraktığı sönümlü salınım (derece)"""
    return sum(A * math.exp(-k * q) * math.sin(2 * math.pi * f * q) for q in (t - a - 0.06 for a in anlar) if 0 < q < 2.4)

def kirpma(t, anlar):
    """göz kapağı 0..1: 2 kare iner, 1 kare kapalı, 3 kare açılır"""
    return max([0.0] + [smooth(q / 0.067) if q < 0.067 else 1.0 if q < 0.1 else 1 - smooth((q - 0.1) / 0.1) for q in (t - k for k in anlar) if 0 < q < 0.2])

def goz_kapagi(cv, a, c, dy=0.0, ten='ten'):
    """kapak, gözün üstünden iner (başın kendi koordinatında); c: 0 açık, 1 kapalı"""
    if c < 0.05: return
    y0 = -371.0 + dy; kp = skia.Path(); kp.moveTo(19.6, y0 - 0.4); kp.quadTo(24.6, y0 - 4.2, 30.4, y0 - 0.9); kp.quadTo(25.2, y0 - 4.2 + 7.4 * c, 19.6, y0 - 0.4); kp.close()
    cv.drawPath(kp, skia.Paint(AntiAlias=True, Color=skia.Color(*[int(v) for v in ton(C(ten), -0.03)[:3]], int(255 * a))))
    ki = skia.Path(); ki.moveTo(19.8, y0 - 0.3); ki.quadTo(25.0, y0 - 3.4 + 6.0 * c, 30.2, y0 - 0.8)
    cv.drawPath(ki, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.0, StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(52, 36, 28, int(220 * a))))

# ---------------------------------------------------------------- figür kurucu
class Figur:
    """Bir kez çizilen parçalar; renk varyasyonu (kalabalık için) ayrı nesneyle."""
    def __init__(self, renk='civit', kusak='kusak', ten='ten', sakal='sakal', seed=1, res=RES, diz=True, ayakta=True, sola=False):
        """sola: hep aynalanarak (sola bakarken) kullanılacak figür; ışığı ters çizilir ki aynalanınca o da sağ üstten gelsin"""
        ISIK_YON[0] = -1 if sola else 1
        br = dict(ten=ten, sakal=sakal)
        kol_renk = ton(C(renk), 0.06)
        arka_renk = ton(C(renk), -0.22)
        self.res = res; self.renk = renk; self.ten = ten
        if ayakta:
            self.govde = parca(lambda k: govde(k, renk, kusak, br), -72, -428, 64, -4, res, (0, 0), seed)
            self.kol = parca(lambda k: kol_sarkik(k, kol_renk, ten), -20, -340, 40, -140, res, (6, -318), seed + 1)
            self.kol_arka = parca(lambda k: kol_sarkik(k, arka_renk, 'ten_golge'), -20, -340, 40, -140, res, (6, -318), seed + 2)
            self.kol_bukuk = parca(lambda k: kol_bukuk(k, kol_renk, ten), -20, -340, 88, -215, res, (6, -318), seed + 3)
            self.ayak = parca(lambda k: ayakkabi(k), -22, -18, 36, 2, res, (0, 0), seed + 4)
            self.ayak_arka = parca(lambda k: ayakkabi(k, ton(C('ayakkabi'), -0.2)), -22, -18, 36, 2, res, (0, 0), seed + 5)
        if diz:
            self.diz = parca(lambda k: govde_diz(k, renk, kusak, br), -72, -306, 114, 2, res, (0, 0), seed + 6)
            self.kol_diz = parca(lambda k: kol_diz(k, kol_renk, ten), -16, -218, 76, -104, res, (8, -196), seed + 7)
        ISIK_YON[0] = 1

    # --- yürüyüş: konum fonksiyonu x(t) (yerel px), hız ile adım
    def yuruyen(self, xfn, y=0.0, sc=1.0, flip=False, adim=262.0, vmax=150.0, t0=0.0, t_dur=None, kirp_anlar=()):
        """xfn(t): figürün yatay konumu; adim: tam döngü (iki adım) uzunluğu. Topukla basar, taban düzleşir, topuk kalkar; gövde basışta alçalır,
        bacak geçerken yükselir; etek bacakla açılıp kapanır, kumaş geriden gelir; kollar dirsekten kırılır. t_dur: durunca eteğin öne savrulmaya
        başladığı an. Durduktan sonra nefes sürer."""
        BEL, ETEK = -240.0, -14.0; dt = 1 / 60
        def faz(t): return (abs(xfn(t) - xfn(t0)) / sc) / adim
        def oran(t): return smooth(klamp(abs(xfn(t + dt) - xfn(t - dt)) / (2 * dt) / sc / vmax))
        def ayak(t, kayma):
            q = (faz(t) + kayma) % 1.0
            if q < 0.6:                                              # yerde: ayak yolla birlikte, kayma yok
                x, yk = 0.3 * adim - (q / 0.6) * 0.6 * adim, 0.0
                if q < 0.09: r, pv = -14 * (1 - smooth(q / 0.09)), (-14, -1)       # topukla basar, taban düzleşir
                elif q > 0.40: r, pv = 32 * smooth((q - 0.40) / 0.20), (20, -1)    # topuk kalkar, burun yerde
                else: r, pv = 0.0, (0, 0)
            else:                                                    # havada
                u = (q - 0.6) / 0.4; x = -0.3 * adim + smooth(u) * 0.6 * adim; yk = -13 * math.sin(math.pi * u) ** 0.9 * (1 - 0.25 * u)
                r, pv = lerp(32, -14, smooth(min(1, u * 1.15))), (lerp(20, -14, smooth(u)), -1)
            b = oran(t); r *= b; c, s_ = math.cos(math.radians(r)), math.sin(math.radians(r))
            return lerp(DUR_ON if kayma == 0 else DUR_ARKA, x, b) + pv[0] - (c * pv[0] - s_ * pv[1]), yk * b + pv[1] - (s_ * pv[0] + c * pv[1]), r
        def boy(t):                                                  # basışta en alçak, bacak geçerken en yüksek; durunca nefes
            b = oran(t)
            return -7.0 * b * (0.5 - 0.5 * math.cos(4 * math.pi * (faz(t) - 0.045))) - 2.6 * nefes_egri(t, 0.1) * (1 - b)
        def buk(X, Y, t):
            b = oran(t); f = faz(t); h = np.clip((Y - BEL) / (ETEK - BEL), 0, 1); w = h ** 1.55
            u = np.clip((X + 3) / 57.0 / (0.55 + 0.45 * h), -1.05, 1.05)               # -1 arka kenar, +1 ön kenar
            a = 0.5 + 0.5 * math.cos(4 * math.pi * (f - 0.03))                         # basışta açık, geçişte kapalı
            yay = np.where(u > 0, (26 * a - 5 * (1 - a)) * u ** 2, (-25 * a + 5 * (1 - a)) * u ** 2)
            sal = 4.0 * math.sin(4 * math.pi * (f - 0.12))                             # kumaş 0,12 çevrim geriden gelir
            sv = 0.0
            if t_dur is not None and t > t_dur: sv = 9 * math.exp(-(t - t_dur) / 0.32) * math.sin(2 * math.pi * (t - t_dur) / 0.85)
            v = np.clip((BEL - Y) / 160.0, 0, 1.1)                                     # belden yukarısı 2° öne
            dx = w * (b * (yay + sal) + sv) + b * v * (6.0 + 1.2 * math.sin(4 * math.pi * (f - 0.05)))
            return X + dx, Y + boy(t) * (1 - w) - b * 3.0 * a * w * np.abs(u) ** 2
        ust = lambda t, i: -i * 12 * oran(t) * math.cos(2 * math.pi * faz(t)) - 1.5     # kol, karşı bacakla birlikte uca varır
        dir_ = lambda t, i: -(7 + 15 * oran(t) * (0.5 + 0.5 * math.cos(2 * math.pi * (faz(t) - 0.07) + (0 if i > 0 else math.pi))))
        g = Dugum(x=xfn, y=y, sc=sc, flip=flip, ad='figur')
        def golge(cv, t, a):                                         # temas gölgesi iki ayağın altını izler
            x1, x2 = ayak(t, 0.5)[0], ayak(t, 0.0)[0]; yer_golgesi((x1 + x2) / 2 + 2, 44 + 0.32 * abs(x1 - x2))(cv, t, a)
        g.ekle(Dugum(ciz=golge))
        def bacak(kayma, renk):
            def f(cv, t, a):
                fx, fy, _ = ayak(t, kayma); p = skia.Path(); p.moveTo(-2 + fx * 0.25, -150 + boy(t)); p.lineTo(fx - 3, fy - 9)
                cv.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=14, StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(*renk, int(255 * a))))
            return f
        ox = lambda t: 4.5 * oran(t)
        g.ekle(Dugum(ciz=bacak(0.5, ton(C(self.renk), -0.42)[:3])), Dugum(ciz=bacak(0.0, ton(C(self.renk), -0.32)[:3])))
        g.ekle(kol_dugumu(self.kol_arka, lambda t: -8 + ox(t), lambda t: -318 + boy(t), lambda t: ust(t, 1), lambda t: dir_(t, 1)))
        for sp, k_ in ((self.ayak_arka, 0.5), (self.ayak, 0.0)):
            g.ekle(Dugum(sp, x=lambda t, k_=k_: ayak(t, k_)[0], y=lambda t, k_=k_: ayak(t, k_)[1], rot=lambda t, k_=k_: ayak(t, k_)[2]))
        g.ekle(Orgu(self.govde, buk, nx=12, ny=36))
        def goz(cv, t, a):
            c = kirpma(t, kirp_anlar)
            if c > 0: b = oran(t); cv.save(); cv.translate(b * 1.1 * (6.0 + 1.2 * math.sin(4 * math.pi * (faz(t) - 0.05))), boy(t)); goz_kapagi(cv, a, c, 0.0, self.ten); cv.restore()
        g.ekle(Dugum(ciz=goz))
        g.ekle(kol_dugumu(self.kol, lambda t: 6 + ox(t), lambda t: -318 + boy(t), lambda t: ust(t, -1), lambda t: dir_(t, -1)))
        g.figur = True                 # bulut yerleştirme: başın üstünde geniş boşluk
        return g

    # --- 10. sahne: elindeki anahtarı kilide kaldırır; Besmele bitince anahtar kilitte döner
    def anahtarli(self, an, x, y, sc, kalk=(75.40, 76.22), cevir=(78.33, 78.80), kirp_anlar=()):
        """Bakış önce kilide iner, el hafifçe geri hazırlanır, dirsek kırılarak kalkar ve kilide doğru açılır; omuz kola biraz geç katılır.
        Anahtar kendi ekseni çevresinde döner (dişler alttan üste)."""
        A0, A1 = kalk; u = lambda t: yolculuk_u(t, A0, A1, 0.30, 0.46)
        haz = lambda t: smooth((t - A0 + 0.22) / 0.18) * (1 - smooth((t - A0 + 0.04) / 0.22))
        egim = lambda t: 6.0 * yolculuk_u(t, A0 + 0.12, A1 + 0.20, 0.34, 0.5) - 1.6 * haz(t)
        nef = lambda t: -2.6 * nefes_egri(t, 0.35)
        bas_ = lambda t: 3.0 * yolculuk_u(t, A0 - 0.18, A0 + 0.55, 0.28, 0.4)
        donus = lambda t: yolculuk_u(t, cevir[0], cevir[1], 0.20, 0.24)
        def el(t):
            v = u(t); r = 152.0 * (1 - 0.105 * math.sin(math.pi * v)) - 3.0 * haz(t)          # yolun ortasında el gövdeye yakın: dirsek kırılır
            return don(lerp(-4.0 + 4.0 * haz(t), -62.7, v)) @ np.array([5.0, r]) + np.array([6.0, -318.0]) + np.array([egim(t), nef(t)]) * (1 - v)
        omuz = lambda t: np.array([6.0 + egim(t), -318.0 + nef(t)])
        ac_ = lambda t: kol_ik(*(el(t) - omuz(t)))
        def buk(X, Y, t):
            X2 = X + egim(t) * np.clip((-20 - Y) / 300.0, 0, 1.25) ** 1.2; Y2 = Y + nef(t) * np.clip((-190 - Y) / 110.0, 0, 1)
            a = math.radians(bas_(t)) * rampa(-326, -344, Y); bx, by = 4.0 + egim(t), -330.0 + nef(t); dx, dy = X2 - bx, Y2 - by
            return bx + dx * np.cos(a) - dy * np.sin(a), by + dx * np.sin(a) + dy * np.cos(a)
        g = Dugum(x=x, y=y, sc=sc, ad='figur'); g.ekle(Dugum(ciz=yer_golgesi(8, 50)))
        g.ekle(kol_dugumu(self.kol_arka, lambda t: -8 + egim(t), lambda t: -318 + nef(t), lambda t: -1.0, lambda t: -6.0))
        g.ekle(Dugum(self.ayak_arka, x=DUR_ARKA), Dugum(self.ayak, x=DUR_ON), Orgu(self.govde, buk, nx=8, ny=36))
        def goz(cv, t, a):
            c = kirpma(t, kirp_anlar)
            if c > 0: cv.save(); cv.translate(4.0 + egim(t), -330.0 + nef(t)); cv.rotate(bas_(t)); cv.translate(-4.0 + 0.17 * egim(t), 330.0); goz_kapagi(cv, a, c, 0.0, self.ten); cv.restore()
        g.ekle(Dugum(ciz=goz))
        rot = lambda t: lerp(sum(ac_(t)) + 84, 20.0, smooth((u(t) - 0.25) / 0.7))
        g.ekle(Dugum(an, x=lambda t: el(t)[0], y=lambda t: el(t)[1], rot=rot, sy=lambda t: math.cos(math.pi * donus(t))))
        g.ekle(kol_dugumu(self.kol, lambda t: omuz(t)[0], lambda t: omuz(t)[1], lambda t: ac_(t)[0], lambda t: ac_(t)[1], bilek=donus))
        g.figur = True
        return g

    # --- tesbihli duruşların ortak devinimi: göğüste nefes, başta hafif eğilme, her tanede ön kolun inişi, tesbihte sönümlü sarkaç
    def _tesbihli(self, g, govde_sp, kol_sp, boyun, gogus, dirsek, el_n, boy, cek, nefes_faz, anlar, kirp_anlar, kol_xy, on_ac, goz_dy, izgara, dirsek_bolge, uzak):
        b = lambda t: nefes_egri(t, nefes_faz)
        egik = lambda t: 1.3 * math.sin(2 * math.pi * (t / 6.4 + nefes_faz)) + 0.5 * cekis_egrisi(t - 0.05, anlar)
        gec = lambda t: 3.0 * (b(t) - nefes_egri(t - 0.12, nefes_faz))                 # baş göğsü 0,12 sn geriden izler
        def buk(X, Y, t):
            n = b(t); X2 = X + n * np.exp(-((Y - gogus) / 26.0) ** 2) * np.where(X > 0, 2.0, -0.8) * np.clip(np.abs(X - 4) / 30, 0, 1)
            Y2 = Y - 3.0 * n * rampa(gogus + 47, gogus - 31, Y); wb = rampa(boyun + 2, boyun - 14, Y); a = math.radians(egik(t)) * wb; dx, dy = X2 - 2.0, Y2 - boyun
            return 2.0 + dx * np.cos(a) - dy * np.sin(a), boyun + dx * np.sin(a) + dy * np.cos(a) + gec(t) * wb
        g.ekle(Orgu(govde_sp, buk, nx=izgara[0], ny=izgara[1]))
        def goz(cv, t, a):
            c = kirpma(t, kirp_anlar)
            if c > 0: cv.save(); cv.translate(2.0, boyun + gec(t)); cv.rotate(egik(t)); cv.translate(-2.0, -boyun - 3.0 * b(t)); goz_kapagi(cv, a, c, goz_dy, self.ten); cv.restore()
        if len(kirp_anlar): g.ekle(Dugum(ciz=goz))
        D = np.array(dirsek); on = lambda t: math.radians(on_ac * cekis_egrisi(t, anlar) - 1.6 * b(t))
        def kolbuk(X, Y, t):
            a = on(t) * dirsek_bolge(X, Y); dx, dy = X - D[0], Y - D[1]
            return D[0] + dx * np.cos(a) - dy * np.sin(a), D[1] + dx * np.sin(a) + dy * np.cos(a)
        kol = Orgu(kol_sp, kolbuk, nx=izgara[2], ny=izgara[3], x=kol_xy[0], y=lambda t: kol_xy[1] - 3.0 * b(t))
        def el(t):
            a = on(t); dx, dy = el_n[0] - D[0], el_n[1] - D[1]
            return D[0] + dx * math.cos(a) - dy * math.sin(a) - kol_xy[0], D[1] + dx * math.sin(a) + dy * math.cos(a) - kol_xy[1]
        def tut(cv, t, a):
            tesbih_ciz(cv, t, a, 0, -3.0, boy=boy, cek=cek, salin=1.2 * math.sin(t * 1.7 + nefes_faz * 6) + sarkac(t, anlar)); parmak_ucu(cv, a, 3.0, -3.4, ten=self.ten)
        kol.ekle(Dugum(x=lambda t: el(t)[0], y=lambda t: el(t)[1], ciz=tut))
        g.ekle(kol); g.figur = True                 # bulut yerleştirme: başın üstünde geniş boşluk
        return g

    def ayakta_tesbihli(self, x, y=0.0, sc=1.0, flip=False, cek=None, t0=-1e9, t1=1e9, nefes_faz=0.0, anlar=(), kirp_anlar=()):
        g = Dugum(x=x, y=y, sc=sc, flip=flip, t0=t0, t1=t1); g.ekle(Dugum(ciz=yer_golgesi(8, 50)))
        g.ekle(Dugum(self.kol_arka, x=-8, y=-318, rot=4), Dugum(self.ayak_arka, x=DUR_ARKA, y=0), Dugum(self.ayak, x=DUR_ON, y=0))
        bolge = lambda X, Y: rampa(24, 42, X) * rampa(-214, -232, Y) * np.where(Y > -290, 1.0, rampa(-308, -290, Y))
        return self._tesbihli(g, self.govde, self.kol_bukuk, -330.0, -287.0, (20.0, -226.0), TESBIH_BUKUK, 50, cek, nefes_faz, anlar, kirp_anlar,
                              (6, -318), 6.0, 0.0, (12, 44, 16, 18), bolge, False)

    def diz_cokmus(self, x, y=0.0, sc=1.0, flip=False, cek=None, t0=-1e9, t1=1e9, nefes_faz=0.0, uzak=False, anlar=(), kirp_anlar=(), izgara=(14, 40, 16, 18)):
        """uzak: küçük ölçekte tesbih tek ince ilmek olarak çizilir, gövde bükülmez (ayrıntı zaten seçilmez)"""
        g = Dugum(x=x, y=y, sc=sc, flip=flip, t0=t0, t1=t1); g.ekle(Dugum(ciz=yer_golgesi(20, 82, 8.5, 96)))
        if not uzak:
            def bolge(X, Y):
                w = rampa(20, 38, X) * rampa(-104, -118, Y); return np.where(Y > -172, w, w * rampa(-190, -172, Y))
            return self._tesbihli(g, self.diz, self.kol_diz, -208.0, -165.0, (18.0, -128.0), TESBIH_DIZ, 46, cek, nefes_faz, anlar, kirp_anlar,
                                  (8, -196), 7.0, DY_DIZ, izgara, bolge, uzak)
        nef = lambda t: 1 + 0.007 * math.sin(2 * math.pi * (t / 3.8 + nefes_faz))
        g.ekle(Dugum(self.diz, sy=nef)); kol = Dugum(self.kol_diz, x=8, y=lambda t: -196 * nef(t)); ax, ay = TESBIH_DIZ
        kol.ekle(Dugum(x=ax - 8, y=ay + 196, ciz=lambda cv, t, a: tesbih_ilmek(cv, a, 46, 1.5 * math.sin(t * 1.7 + nefes_faz * 6))))
        g.ekle(kol); g.figur = True
        return g

def cekis(anlar, sure=0.35, surekli=0.0):
    """tesbih çekişleri: anlar listesindeki her an bir tane çekilir (+ isteğe bağlı sürekli akış)"""
    def f(t):
        v = surekli * t
        for a in anlar:
            v += smooth((t - a) / sure)
        return v
    return f
