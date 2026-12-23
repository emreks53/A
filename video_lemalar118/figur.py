# figur.py — tek erkek figür (beyaz sarık, çivit cübbe, kırmızı kuşak, kısa sakal), yandan, sağa bakar.
# Ölçü: ayakta boy 420 (ayak tabanı y=0, yukarı eksi). Parçalar ayrı sprite; pivotlar eklemlerde.
import math, numpy as np, skia
from stil import *
from motor import Sprite, parca, Dugum, klamp, smooth, lerp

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
    yuz = T([(-20, -372), (-16, -388), (4, -396), (26, -392), (31, -384), (34, -376), (33.5, -371), (37, -366),
             (41.5, -361), (39.5, -357.5), (35, -357), (35, -352), (34, -344), (30, -336), (18, -331), (4, -334),
             (-8, -342), (-16, -354)])
    p = yumusak_yol(yuz, True, 0.33)
    k.boya(p, rk['ten'], mod='yatay', vurus_w=2.2, sapma=0.035, yogunluk=1.4, uzunluk=(2, 4), isik=(-20 + dx, 40 + dx))
    _kontur(k, p, ton(C(rk['golge']), -0.25), w=1.0, a=200)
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
    k.cizgi(alt, ton(C('sarik_golge'), -0.08)[:3] + (200,), w=1.4)
    _kontur(k, p, ton(C('sarik_golge'), -0.30), w=1.0, a=210)

# ---------------------------------------------------------------- gövde (ayakta)
CUBBE = [(-8, -334), (-22, -330), (-32, -318), (-37, -296), (-37, -268), (-34, -246), (-37, -214), (-44, -150),
         (-52, -80), (-58, -30), (-60, -14), (-30, -10), (10, -10), (40, -11), (54, -14), (50, -50), (44, -120),
         (38, -190), (33, -236), (35, -262), (38, -288), (32, -314), (20, -328), (10, -334)]

def _entari(k, p, vurus_w):
    """iç entari: duvarın, sarığın beyazından ayrılan sıcak krem; koyuca kontur (beyaz duvarın önünde de cübbenin parçası olarak okunur)"""
    k.boya(p, KREM, mod='dikey', vurus_w=vurus_w, sapma=0.035, yogunluk=1.6, uzunluk=(3, 7))
    k.cizgi(p, ton(C(KREM), -0.45)[:3] + (225,), w=1.15)

def govde(k, renk='civit', kusak='kusak', basrenk=None):
    p = yumusak_yol(CUBBE, True, 0.45)
    koyu = ton(C(renk), -0.28)
    # beyaz entari (ön açıklıkta)
    en = yumusak_yol([(29, -234), (37, -234), (52, -16), (41, -12), (31, -120)], True, 0.3)
    k.boya(p, renk, mod='dikey', vurus_w=3.2, sapma=0.06, yogunluk=2.0, uzunluk=(4, 10), isik=(-50, 50))
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)      # şerit etek çizgisinde biter, altından diş gibi sarkmaz
    _entari(k, en, 2.2)
    k.c.restore()
    # dökümlü kıvrımlar
    for a, b, c_ in [((-22, -226), (-27, -120), (-34, -18)), ((-2, -226), (-3, -120), (-6, -14)), ((16, -226), (20, -120), (26, -14))]:
        q = skia.Path(); q.moveTo(*a); q.quadTo(*b, *c_)
        k.cizgi(q, koyu[:3] + (120,), w=1.5)
    # kuşak
    k.c.save(); k.g.save()
    k.c.clipPath(p, skia.ClipOp.kIntersect, True); k.g.clipPath(p, skia.ClipOp.kIntersect, True)
    band = yol([(-70, -253), (70, -253), (70, -231), (-70, -231)])
    k.boya(band, kusak, mod='yatay', vurus_w=2.2, sapma=0.07, yogunluk=1.6, uzunluk=(3, 6), isik=(-40, 40))
    for yy in (-252, -232):
        k.altin(yol([(-70, yy), (70, yy)], False), w=0.9)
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

def kol_sarkik(k, renk, ten='ten'):
    el = _el(k, EL_SARKIK, ten)
    q = skia.Path(); q.moveTo(25, -169); q.quadTo(23.5, -163, 21, -159)
    k.cizgi(q, ton(C('ten_golge'), -0.2)[:3] + (170,), w=0.8)
    p = yumusak_yol(KOL_SARKIK, True, 0.42)
    k.boya(p, renk, mod='dikey', vurus_w=3.0, sapma=0.06, yogunluk=2.0, uzunluk=(4, 8), isik=(-14, 32))
    # yen kenarı
    k.cizgi(yol([(3, -178.5), (30, -180)], False), ton(C(renk), -0.3)[:3] + (200,), w=1.2)
    _kontur(k, p, ton(C(renk), -0.3), w=CIZ, a=230)

# bükük kol (ayakta, tesbih önde)
KOL_BUKUK = [(-10, -326), (8, -332), (22, -324), (24, -300), (22, -272), (30, -259), (56, -255), (63, -251),
             (63, -229), (52, -221), (31, -225), (10, -233), (-4, -248), (-10, -272), (-13, -300)]
EL_BUKUK = [(60, -250), (73, -252.5), (80, -244), (78.5, -233), (69, -230), (60, -234.5)]
TESBIH_BUKUK = (71, -233)

def kol_bukuk(k, renk, ten='ten'):
    _el(k, EL_BUKUK, ten)
    p = yumusak_yol(KOL_BUKUK, True, 0.38)
    k.boya(p, renk, mod='yatay', vurus_w=3.0, sapma=0.06, yogunluk=2.0, uzunluk=(4, 8), isik=(-14, 60))
    k.cizgi(yol([(62, -252), (62.5, -230)], False), ton(C(renk), -0.3)[:3] + (200,), w=1.2)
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
    k.boya(p, renk, mod='dikey', vurus_w=3.2, sapma=0.06, yogunluk=2.0, uzunluk=(4, 10), isik=(-50, 100))
    # beyaz entari: kuşağın altından, cübbenin ön kenarı boyunca dize ve eteğe dek iner (ayakta pozdaki şeridin eşi; kucakta küt kesilmez).
    # dış kenarı cübbenin kenarından taşar, kırpma onu tam kenara oturtur.
    en = yumusak_yol([(29, -110), (40, -110), (46, -86), (62, -76), (86, -62), (107, -50), (118, -30), (114, -8), (106, 4),
                      (91, 3), (98.5, -14), (100, -28), (94, -37.5), (78, -48.5), (51, -62), (34.5, -79), (30, -96)], True, 0.35)
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    _entari(k, en, 2.0)
    k.c.restore()
    for a, b, c_ in [((-24, -106), (-30, -60), (-40, -6)), ((20, -84), (56, -40), (92, -8)), ((0, -100), (30, -40), (52, -4))]:
        q = skia.Path(); q.moveTo(*a); q.quadTo(*b, *c_)
        k.cizgi(q, koyu[:3] + (115,), w=1.5)
    k.c.save(); k.g.save()
    k.c.clipPath(p, skia.ClipOp.kIntersect, True); k.g.clipPath(p, skia.ClipOp.kIntersect, True)
    band = yol([(-70, -131), (70, -131), (70, -109), (-70, -109)])
    k.boya(band, kusak, mod='yatay', vurus_w=2.2, sapma=0.07, yogunluk=1.6, uzunluk=(3, 6), isik=(-40, 40))
    for yy in (-130, -110):
        k.altin(yol([(-70, yy), (70, yy)], False), w=0.9)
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
    p = yumusak_yol(KOL_DIZ, True, 0.38)
    k.boya(p, renk, mod='yatay', aci=-0.6, vurus_w=3.0, sapma=0.06, yogunluk=2.0, uzunluk=(4, 8), isik=(-14, 60))
    k.cizgi(yol([(55.5, -157.5), (59.5, -139)], False), ton(C(renk), -0.3)[:3] + (200,), w=1.2)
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

# ---------------------------------------------------------------- figür kurucu
class Figur:
    """Bir kez çizilen parçalar; renk varyasyonu (kalabalık için) ayrı nesneyle."""
    def __init__(self, renk='civit', kusak='kusak', ten='ten', sakal='sakal', seed=1, res=RES, diz=True, ayakta=True):
        br = dict(ten=ten, sakal=sakal)
        kol_renk = ton(C(renk), 0.06)
        arka_renk = ton(C(renk), -0.22)
        self.res = res; self.renk = renk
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

    # --- yürüyüş: konum fonksiyonu x(t) (yerel px), hız ile adım
    def yuruyen(self, xfn, y=0.0, sc=1.0, flip=False, adim=230.0, vmax=220.0, t0=-1e9, t1=1e9, kol_ac=None):
        """xfn(t): figürün yatay konumu (ebeveyn koordinatı); adım uzunluğu adim (tam döngü);
        kol_ac(t): öndeki kolu kaldırma açısı (derece, eksi = öne-yukarı)"""
        dt = 1 / 60
        def hiz(t): return abs(xfn(t + dt) - xfn(t - dt)) / (2 * dt) / sc
        def faz(t): return (abs(xfn(t) - xfn(-1e3 if t0 < -1e8 else t0)) / sc) / adim
        def oran(t): return klamp(hiz(t) / vmax)
        def ayak_ofs(t, kayma):
            p = (faz(t) + kayma) % 1.0
            S = adim
            if p < 0.6:
                x = 0.3 * S - (p / 0.6) * 0.6 * S; yk = 0.0
            else:
                u = (p - 0.6) / 0.4
                x = -0.3 * S + smooth(u) * 0.6 * S; yk = -11 * math.sin(math.pi * u)
            b = smooth(oran(t) * 1.6)  # durunca ayaklar birleşir
            dur_x = DUR_ON if kayma == 0 else DUR_ARKA
            return lerp(dur_x, x, b), yk * b
        def govde_y(t):
            return -2.4 * oran(t) * (0.5 + 0.5 * math.cos(4 * math.pi * faz(t)))
        def kol_rot(t, isaret):
            # kol, karşı bacakla birlikte uca varır: öndeki ayak en ileride iken (faz 0) öndeki kol en geride
            return -isaret * 13 * oran(t) * math.cos(2 * math.pi * faz(t))
        g = Dugum(x=xfn, y=y, sc=sc, flip=flip, t0=t0, t1=t1, ad='figur')
        def bacak(kayma, renk):
            def f(cv, t, a):
                fx, fy = ayak_ofs(t, kayma)
                p = skia.Path(); p.moveTo(-2 + fx * 0.25, -150 + govde_y(t)); p.lineTo(fx - 2, fy - 9)
                cv.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=15,
                                          StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(*renk, int(255 * a))))
            return f
        g.ekle(Dugum(ciz=bacak(0.5, ton(C(self.renk), -0.42)[:3])))
        g.ekle(Dugum(ciz=bacak(0.0, ton(C(self.renk), -0.32)[:3])))
        g.ekle(Dugum(self.kol_arka, x=-8, y=lambda t: -318 + govde_y(t), rot=lambda t: kol_rot(t, 1)))
        g.ekle(Dugum(self.ayak_arka, x=lambda t: ayak_ofs(t, 0.5)[0], y=lambda t: ayak_ofs(t, 0.5)[1]))
        g.ekle(Dugum(self.ayak, x=lambda t: ayak_ofs(t, 0.0)[0], y=lambda t: ayak_ofs(t, 0.0)[1]))      # iki ayakkabı da eteğin altında: kalkan ayak cübbenin üstüne binmez
        g.ekle(Dugum(self.govde, x=0, y=govde_y))
        if kol_ac is None:
            g.ekle(Dugum(self.kol, x=6, y=lambda t: -318 + govde_y(t), rot=lambda t: kol_rot(t, -1)))
        else:
            g.ekle(Dugum(self.kol, x=6, y=lambda t: -318 + govde_y(t), rot=lambda t: kol_rot(t, -1) + kol_ac(t)))
        g.hiz = hiz
        g.figur = True                 # bulut yerleştirme: başın üstünde geniş boşluk
        return g

    def ayakta_tesbihli(self, x, y=0.0, sc=1.0, flip=False, cek=None, t0=-1e9, t1=1e9, nefes_faz=0.0):
        g = Dugum(x=x, y=y, sc=sc, flip=flip, t0=t0, t1=t1)
        nef = lambda t: 1 + 0.006 * math.sin(2 * math.pi * (t / 3.6 + nefes_faz))
        g.ekle(Dugum(self.kol_arka, x=-8, y=-318, rot=4))
        g.ekle(Dugum(self.ayak_arka, x=DUR_ARKA, y=0))
        g.ekle(Dugum(self.ayak, x=DUR_ON, y=0))
        g.ekle(Dugum(self.govde, sy=nef))
        kol = Dugum(self.kol_bukuk, x=6, y=lambda t: -318 * nef(t))
        ax, ay = TESBIH_BUKUK
        kol.ekle(Dugum(x=ax - 6, y=ay + 318, ciz=lambda cv, t, a: tesbih_ciz(cv, t, a, 0, 0, boy=50, cek=cek,
                                                                                  salin=2.0 * math.sin(t * 1.9 + nefes_faz * 6))))
        g.ekle(kol)
        g.figur = True                 # bulut yerleştirme: başın üstünde geniş boşluk
        return g

    def diz_cokmus(self, x, y=0.0, sc=1.0, flip=False, cek=None, t0=-1e9, t1=1e9, nefes_faz=0.0):
        g = Dugum(x=x, y=y, sc=sc, flip=flip, t0=t0, t1=t1)
        nef = lambda t: 1 + 0.007 * math.sin(2 * math.pi * (t / 3.8 + nefes_faz))
        g.ekle(Dugum(self.diz, sy=nef))
        kol = Dugum(self.kol_diz, x=8, y=lambda t: -196 * nef(t))
        ax, ay = TESBIH_DIZ
        kol.ekle(Dugum(x=ax - 8, y=ay + 196, ciz=lambda cv, t, a: tesbih_ciz(cv, t, a, 0, 0, boy=46, cek=cek,
                                                                                  salin=1.5 * math.sin(t * 1.7 + nefes_faz * 6))))
        g.ekle(kol)
        g.figur = True                 # bulut yerleştirme: başın üstünde geniş boşluk
        return g

def cekis(anlar, sure=0.35, surekli=0.0):
    """tesbih çekişleri: anlar listesindeki her an bir tane çekilir (+ isteğe bağlı sürekli akış)"""
    def f(t):
        v = surekli * t
        for a in anlar:
            v += smooth((t - a) / sure)
        return v
    return f
