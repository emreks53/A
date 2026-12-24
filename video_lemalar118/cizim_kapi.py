# cizim_kapi.py — hazine kapısının kanatları ve kilidi, altın anahtar ve onu tutan el, açılan kapı, ardındaki gül bahçesi
# (1., 9., 10. ve 11. sahnelerde aynı kapı: kilitli_kapi)
import cv2, inspect, math, zlib, numpy as np, skia
import motor, bahce
from dunya import *
from bahce import *
from bahce import _obek_yer
from figur import (_kivrim, _kontur, KOL_SARKIK, DIRSEK, DUR_ON, DUR_ARKA, DUR_Y, kol_dugumu, yer_golgesi, nefes_egri, kirpma, goz_kapagi)

KX, G = 1700.0, 1000.0              # kapının ekseni ve eşiği (sahneler.py ile aynı)
KLX, KLY = KX + 26.0, G - 156.0     # kilit göbeğinin merkezi: anahtarın ucu burada biter
_d = lambda x, y, r: (lambda p: (p.addCircle(x, y, r), p)[1])(skia.Path())
_kutu = lambda x0, y0, x1, y1: yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
_ses = getattr(motor, 'ses_kayit', lambda **kw: None)       # açılan güllerin anı ve yeri sese de gider
def _surum(*f):
    """ortak çizim işlevleri ya da kullandıkları renk ve ölçü sabitleri değişince onlarla boyanan resmin adı da değişir: önbellekten eski resim gelmez"""
    ad = lambda c: sorted(set(c.co_names).union(*(ad(q) for q in c.co_consts if hasattr(q, 'co_names'))))
    sabit = lambda q: repr([(n, q.__globals__[n]) for n in ad(q.__code__) if isinstance(q.__globals__.get(n), (tuple, str, int, float))])
    return '%04x' % (zlib.crc32(''.join(inspect.getsource(q) + sabit(q) if callable(q) else repr(q) for q in f).encode()) & 0xffff)
def _ic_golge(k, p, dx, dy, sig, renk):
    """oyuğun kenarından içine düşen yumuşak gölge: ışık sağ üstten gelir"""
    q = skia.Path(); q.addRect(p.computeTightBounds().makeOutset(80, 80)); o = skia.Path(p); o.offset(dx, dy); q.addPath(o); q.setFillType(skia.PathFillType.kEvenOdd)
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True); k.c.drawPath(q, skia.Paint(AntiAlias=True, Color=col(renk), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sig))); k.c.restore()

# ================================================================ kapı kanadı: kemere oturan tabla, iki kafes, aralarında kilidin düz kuşağı
KANAT_UST, KANAT_KUSAK = (G - 288, G - 192), (G - 180, G - 132)     # üst kafes; kilit kuşağı (kafessiz: altın anahtar sakin, koyu ahşabın önünde okunur)
KANAT_ALT = (G - 120, G - 20)
def kilit_aynasi():
    """iki ucu sivri demir ayna (pivot kilit göbeği)"""
    p = skia.Path(); p.moveTo(0, -46)
    p.cubicTo(-3.5, -39, -8, -36.5, -13, -34.5); p.cubicTo(-18.5, -32.3, -21, -28.5, -21, -23); p.lineTo(-21, 22)
    p.cubicTo(-21, 27.5, -18.5, 31.3, -13, 33.5); p.cubicTo(-8, 35.5, -3.5, 38, 0, 45)
    p.cubicTo(3.5, 38, 8, 35.5, 13, 33.5); p.cubicTo(18.5, 31.3, 21, 27.5, 21, 22); p.lineTo(21, -23)
    p.cubicTo(21, -28.5, 18.5, -32.3, 13, -34.5); p.cubicTo(8, -36.5, 3.5, -39, 0, -46); p.close(); m = skia.Matrix(); m.setScale(AYNA, 1.0); p.transform(m); return p
AYNA, GOBEK_R, DELIK_R = 1.14, 15.6, 6.0      # aynanın en ölçeği (boyu aynı kalır: sivri ucu üstteki altın kabaraya değmez); dönen göbeğin ve anahtar deliğinin yarıçapı
def delik_yolu(aci=0.0):
    """anahtar deliği: sapın geçtiği yuvarlak ile dişlerin geçtiği yarık; göbeğin eksenine göre, aci derece dönmüş"""
    d = skia.Op(_d(0, 0, DELIK_R), yol([(-2.3, 2), (2.3, 2), (3.2, 13.4), (-3.2, 13.4)]), skia.PathOp.kUnion_PathOp)
    if aci: m = skia.Matrix(); m.setRotate(aci); d.transform(m)
    return d

def kanat_ciz(k, sol):
    cx = KX; ac = kapi_acikligi(cx, G); r = k.rng; sg = -1 if sol else 1
    bx0, bx1 = (cx - KAPI_W / 2, cx) if sol else (cx, cx + KAPI_W / 2); yarim = _kutu(bx0 - 1, G - KAPI_H - 5, bx1 + 1, G + 1)
    for cv in (k.c, k.g): cv.save(); cv.clipPath(ac, skia.ClipOp.kIntersect, True); cv.clipPath(yarim, skia.ClipOp.kIntersect, True)
    kutu = _kutu(bx0 - 2, G - KAPI_H - 4, bx1 + 2, G + 2)
    k.guas(kutu, 'ahsap', 'dikey', w=5, sapma=0.045, koyu='ahsap_koyu', acik='#A9764B', boy=(8, 20))
    for _ in range(30):                              # ince damarlar
        xx = r.uniform(bx0, bx1); y0 = r.uniform(G - KAPI_H, G - 40); Lh = r.uniform(40, 120)
        k.cizgi(yol([(xx, y0), (xx + r.normal(0, 1.5), y0 + Lh / 2), (xx + r.normal(0, 1.5), y0 + Lh)], False), C('ahsap_koyu')[:3] + (80,), w=1.0)
    x0, x1 = bx0 + 14, bx1 - 14
    def oyuk(p, koyu=74):
        """çerçeveden içeri çökük tabla: koyu zemin, üstte ve sağda gölge, altta ve solda ışık, ince altın"""
        k.doldur(p, (60, 34, 18, koyu)); b = p.computeTightBounds()
        k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
        g = skia.Path(p); g.offset(-2.2, 2.6); k.c.drawPath(skia.Op(p, g, skia.PathOp.kDifference_PathOp), skia.Paint(AntiAlias=True, Color=skia.Color(44, 24, 12, 165)))
        g = skia.Path(p); g.offset(1.5, -1.7); k.c.drawPath(skia.Op(p, g, skia.PathOp.kDifference_PathOp), skia.Paint(AntiAlias=True, Color=skia.Color(206, 156, 106, 140)))
        k.c.restore()
    def kafes(y0, y1, nx, ny):
        pr = _kutu(x0, y0, x1, y1); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; oyuk(pr)
        k.c.save(); k.c.clipPath(pr, skia.ClipOp.kIntersect, True)
        for d_, c_, w_ in ((1.1, (50, 28, 14, 185), 2.6), (-0.3, (164, 114, 71, 235), 2.0), (-0.9, (200, 150, 104, 120), 0.8)):      # çıta: gölge (sol altta), gövde, ışık (sağ üstte)
            for i in range(-ny, nx + ny + 1):
                for s_ in (-1, 1): k.cizgi(yol([(x0 + i * dx - d_, y0 + d_), (x0 + (i + s_ * ny) * dx - d_, y1 + d_)], False), c_, w=w_)
        k.c.restore(); k.altin(pr, w=1.7)
        for i in range(nx):
            for j in range(ny):                      # kesişmelerde altın kabara
                xx, yy = x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy; k.doldur(_d(xx, yy, 2.9), (50, 28, 14, 150)); k.altin(_d(xx + 0.4, yy - 0.5, 2.5), dolgu=True)
    kafes(*KANAT_UST, 3, 3); kafes(*KANAT_ALT, 3, 3)
    ks = _kutu(x0, KANAT_KUSAK[0], x1, KANAT_KUSAK[1]); oyuk(ks, 96); k.altin(ks, w=1.7)
    ust = skia.Op(sivri_kemer(cx, G, KAPI_W - 28, KAPI_H - 20, 280 / (KAPI_H - 20)), _kutu(x0, G - KAPI_H, x1, G - 300), skia.PathOp.kIntersect_PathOp)
    oyuk(ust, 60); k.altin(ust, w=1.7)
    k.golgele(kutu, (0, G - KAPI_H), (0, G - KAPI_H + 150), [(30, 16, 8, 60), (30, 16, 8, 0)]); _ic_golge(k, ac, -8, 12, 6.5, (28, 14, 6, 132))      # kanatlar kemerin gerisinde: gölge sağ üstten düşer
    for cv in (k.c, k.g): cv.restore()
    k.cizgi(yol([(cx, G - KAPI_H + 2), (cx, G)], False), (52, 30, 16, 215), w=2.0)                      # orta derz
    hx_, hy_ = cx + sg * 26, G - 246                                                                    # halka tokmak: kilidin üstünde, ondan ayrı
    k.doldur(_d(hx_ - 1, hy_ - 12.6, 9.4), (46, 26, 14, 150)); k.altin(_d(hx_, hy_ - 14, 8.5), dolgu=True); k.cizgi(_d(hx_, hy_ - 14, 8.5), (110, 80, 24, 170), w=0.9)
    k.cizgi(_d(hx_ - 0.6, hy_ + 0.9, 13), (46, 26, 14, 165), w=5.0); k.altin(_d(hx_, hy_, 13), w=3.4)
    if sol: return
    ay = kilit_aynasi(); ay.offset(KLX, KLY)                                                            # kilit: koyu demir ayna, ince altın kenar, göbek halkası
    g = skia.Path(ay); g.offset(-1.4, 2.0); k.doldur(g, (40, 22, 12, 120))
    k.guas(ay, '#4A3324', 'dikey', w=4, sapma=0.06, koyu='#38261B', acik='#64483A', boy=(4, 10)); k.altin(ay, w=2.3)
    for sy in (-34, 33): k.altin(_d(KLX, KLY + sy, 2.6), dolgu=True)
    k.doldur(_d(KLX, KLY, GOBEK_R + 2.0), (30, 18, 11, 255)); k.altin(_d(KLX, KLY, GOBEK_R + 1.3), w=2.3)

DELIK_RENK = '#120A06'
def gobek_ciz(k):
    """kilit göbeği: delikle birlikte döner (pivot göbek merkezi)"""
    g = _d(0, 0, GOBEK_R); k.guas(g, '#5C4333', 'dikey', w=2.6, sapma=0.05, boy=(3, 6), acik='#77594A')
    d = delik_yolu(); q = skia.Path(d); q.offset(-0.7, 0.9); k.cizgi(q, (150, 112, 84, 120), w=0.9); k.doldur(d, DELIK_RENK)

def sp_kanatlar():
    f = lambda sol: (lambda: parca(lambda k: kanat_ciz(k, sol), KX - 124 if sol else KX - 2, G - KAPI_H - 8, KX + 2 if sol else KX + 124, G + 2, 2.8, (KX - KAPI_W / 2 if sol else KX + KAPI_W / 2, G), 7 if sol else 8))
    return onbellek('kpi_kanat_sol2', f(True)), onbellek('kpi_kanat_sag4', f(False)), onbellek('kpi_gobek2', lambda: parca(gobek_ciz, -18, -18, 18, 18, 5.0, (0, 0), 5))

def _kapi_katmani(sh):
    """kapi_dunyasi'nın kapalı kanatlarını taşıyan katman ve sırası"""
    for i, (D, d) in enumerate(sh.katmanlar):
        if any(c.sp is not None and tuple(c.sp.pivot) == (KX - KAPI_W / 2, G) for c in d.cocuklar): return i, d
    raise RuntimeError('kapı kanatları bulunamadı')

def kilitli_kapi(sh, delik_aci=0.0):
    """kapi_dunyasi(sh, …)'ndan hemen sonra çağrılır: kapalı kapının kanatlarını yeni kilitli kanatlarla değiştirir. delik_aci: göbeğin açısı (derece ya da t'nin fonksiyonu)"""
    i, kat = _kapi_katmani(sh); sol, sag, gb = sp_kanatlar()
    kat.cocuklar[:] = [Dugum(sol, x=KX - KAPI_W / 2, y=G), Dugum(sag, x=KX + KAPI_W / 2, y=G), Dugum(gb, x=KLX, y=KLY, rot=delik_aci)]
    return i

# ================================================================ altın anahtar: kendi ekseninde döner (halka merkezi 0,0; ucu +x)
AN_UC = 81.0
def _boru(p, w):
    """çizgiyi w kalınlıkta dolu yola çevirir"""
    q = skia.Path(); skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap).getFillPath(p, q); return skia.Simplify(q) or q
def _yuvarlak(x0, y0, x1, y1, r):
    p = skia.Path(); p.addRoundRect(skia.Rect(x0, y0, x1, y1), r, r); return p
def anahtar_yolu(th):
    """th: dişlerin açısı (0 aşağı, π/2 bize doğru, π yukarı). Sap, bilezikler ve boncuk yuvarlaktır, dönerken değişmez; yassı halka ve dişler kısalır"""
    c, s_ = math.cos(th), math.sin(th); o = skia.Path(); o.addOval(skia.Rect(-13.5, -13.5 * abs(c) - 0.05, 13.5, 13.5 * abs(c) + 0.05)); g = _boru(o, 8.0)
    P = [_d(-20.0, 0, 4.6), _yuvarlak(13, -3.6, AN_UC, 3.6, 1.6), _d(22.6, 0, 6.8), _yuvarlak(30.4, -5.2, 34.2, 5.2, 1.4)]
    for x0, x1, b in ((60.0, 68.4, 15.6), (72.6, AN_UC, 12.6)):
        y = [q * c + e * abs(s_) for q in (2.0, b) for e in (-2.7, 2.7)]; P.append(_yuvarlak(x0, min(y), x1, max(y), 1.0))
    for q in P: g = skia.Op(g, q, skia.PathOp.kUnion_PathOp)
    return g
_LEVHA = {}
def altin_dolgu(x=0.0, y=0.0, s=1.0):
    """her karede çizilen parçalar için taneli altın dolgu; (x, y) tanenin bağlı olduğu nokta, s ölçek"""
    sp = _LEVHA.get('altin') or _LEVHA.setdefault('altin', onbellek('kpi_levha', lambda: parca(lambda k: k.altin(_kutu(-34, -34, 96, 34), dolgu=True), -32, -32, 92, 32, 3.0, (0, 0), 5, kagit=0.02, perdah=0.0)))
    m = skia.Matrix(); m.setScale(s / sp.res, s / sp.res); m.postTranslate(x + sp.ox * s, y + sp.oy * s); return sp.img.makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, SAMP, m)
def anahtar_boya(cv, th, a=1.0, golge=1.0, aci=0.0, delik=None):
    """koyu tunç kontur, taneli altın yüz; ışık hep üst kenarda, gölge alt kenarda. golge: arkasındaki yüzeye düşen yumuşak gölge; aci: anahtarın duruşu
    (derece): gölge anahtar nasıl durursa dursun sol alta düşer. delik=(x, y, açı, ölçek): anahtar deliğinin yeri (anahtarın ölçüsünde); ucu deliğin
    ortasını geçen kısım yalnız deliğin içinden görünür ve karanlığa karışır"""
    g = anahtar_yolu(th); A = lambda v: int(v * a)
    if delik is not None and AN_UC > delik[0] - DELIK_R - 6:
        ic = delik_yolu(delik[2]); m = skia.Matrix(); m.setScale(1 / delik[3], 1 / delik[3]); m.postTranslate(delik[0], delik[1]); ic.transform(m); on = _kutu(-60, -60, delik[0], 60)
        cv.save(); cv.clipPath(skia.Op(on, ic, skia.PathOp.kUnion_PathOp), skia.ClipOp.kIntersect, True); anahtar_boya(cv, th, a, golge, aci)
        r = DELIK_R / delik[3]; c = col(C(DELIK_RENK)); k = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(delik[0] - 1.05 * r, 0), skia.Point(delik[0] + 0.15 * r, 0)], [skia.ColorSetA(c, 0), c])); k.setAlphaf(a)
        cv.clipPath(ic, skia.ClipOp.kIntersect, True); cv.drawRect(skia.Rect(delik[0] - 1.05 * r, -40, delik[0] + 40, 40), k); cv.restore(); return
    if golge > 0:
        ca, sa = math.cos(math.radians(aci)), math.sin(math.radians(aci)); q = skia.Path(g); q.offset(-2.6 * ca + 4.2 * sa, 2.6 * sa + 4.2 * ca); cv.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(26, 14, 8, A(120 * golge)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.4)))
    cv.drawPath(g, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.4, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(58, 37, 12, A(255))))
    p = skia.Paint(AntiAlias=True, Shader=altin_dolgu()); p.setAlphaf(a); cv.drawPath(g, p)
    for dy, cc in ((-2.0, (120, 82, 24, 150)), (1.5, (255, 240, 186, 215))):
        q = skia.Path(g); q.offset(0, dy); cv.drawPath(skia.Op(g, q, skia.PathOp.kDifference_PathOp), skia.Paint(AntiAlias=True, Color=skia.Color(*cc[:3], A(cc[3]))))
    f = max(0.0, math.sin(th)) ** 2                                                                     # dişler bize dönerken uç yüzleri ışık alır
    if f > 0.02:
        for x0, x1 in ((60.0, 68.4), (72.6, AN_UC)):
            q = _yuvarlak(x0, -2.7, x1, 2.7, 0.8); q.offset(0, 10 * math.cos(th)); cv.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(252, 232, 168, A(200 * f)))); cv.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.1, Color=skia.Color(88, 58, 18, A(220 * f))))

# ================================================================ anahtarı tutan el (anahtarın ölçüsünde): halkanın arka kenarını başparmağıyla kavrar, anahtarı çevirirken onunla yuvarlanır
_TK = ton(C('ten_golge'), -0.30)
# her biçim iki duruşta: (kavrarken, çevirince). El, anahtarın ekseni çevresinde yuvarlanır: başparmak önden üste geçer, alttaki parmaklar öne gelir
YUMRUK = ([(-50, -8.6), (-40, -11.0), (-30, -12.6), (-21, -11.4), (-14.6, -7.0), (-12.4, -0.5), (-12.6, 6.5), (-15.4, 11.6), (-22, 15.4), (-30, 15.8), (-38, 13.0), (-50, 9.8)],
          [(-50, -8.4), (-40, -9.8), (-30, -10.6), (-21, -9.6), (-14.2, -5.8), (-11.9, 0.4), (-12.1, 7.6), (-14.9, 12.8), (-21.6, 16.2), (-30, 16.2), (-38, 13.2), (-50, 9.6)])
BASPARMAK = ([(-38, -5.4), (-29, -8.6), (-19, -8.8), (-11.6, -6.4), (-7.4, -2.6), (-8.2, 1.2), (-13.4, 2.6), (-22, 2.4), (-31, 3.2), (-38, 3.0)],
             [(-38, -8.6), (-30, -13.2), (-20.5, -15.9), (-12.6, -15.0), (-7.8, -11.6), (-8.0, -8.4), (-12.6, -6.7), (-21, -6.9), (-30, -5.8), (-38, -4.2)])
TIRNAK = ([(-12.4, -5.0), (-9.0, -3.0), (-8.9, -0.6), (-12.6, -1.6)], [(-14.0, -14.6), (-9.8, -12.7), (-8.9, -11.0), (-13.2, -12.6)])
EL_DON, EL_R, EL_Y = 52.0, 14.0, 2.0      # yuvarlanma (derece), elin yarıçapı ve ekseni
_ara = lambda q, u: [(lerp(a[0], b[0], u), lerp(a[1], b[1], u)) for a, b in zip(*q)]
def _ten_dolgu(dy):
    """taneli ten dokusu; dy: elin yüzü yuvarlandıkça doku da kayar"""
    sp = _LEVHA.get('ten') or _LEVHA.setdefault('ten', onbellek('kpi_ten1', lambda: parca(lambda k: k.boya(_kutu(-62, -34, 6, 34), 'ten', mod='yatay', vurus_w=1.5, sapma=0.035, yogunluk=1.5, uzunluk=(2, 4)), -60, -32, 4, 32, 4.0, (0, 0), 31, perdah=0.0)))
    m = skia.Matrix(); m.setScale(1 / sp.res, 1 / sp.res); m.postTranslate(sp.ox, sp.oy + dy); return sp.img.makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, SAMP, m)
def el_ciz(cv, u, a=1.0):
    """u: 0 kavrayış … 1 çevrilmiş; ışık hep üstten"""
    A = lambda v: int(v * a); kalem = lambda w, al: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(*[int(v) for v in _TK[:3]], A(al)))
    ro = math.radians(EL_DON * u)
    def govde(p, y0, y1, renkler, konum):
        q = skia.Paint(AntiAlias=True, Shader=_ten_dolgu(-EL_R * math.sin(ro))); q.setAlphaf(a); cv.drawPath(p, q)
        q = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [col(c) for c in renkler], konum)); q.setAlphaf(a); cv.drawPath(p, q)
    y = yumusak_yol(_ara(YUMRUK, u), True, 0.45); govde(y, -12, 16, [(255, 236, 208, 70), (255, 236, 208, 0), (150, 96, 62, 0), (150, 96, 62, 125)], [0, 0.3, 0.5, 1])
    cv.save(); cv.clipPath(y, skia.ClipOp.kIntersect, True)
    for i in range(5):                               # parmak araları: silindirin üstünde yukarı kayar, alttan yenisi gelir
        q = math.radians(19 + 23 * i) - ro; c = math.cos(q)
        if c < 0.10: continue
        yy = EL_Y + EL_R * math.sin(q); x0 = -12.5 - 0.034 * (yy - 2) ** 2; p = skia.Path(); p.moveTo(x0, yy); p.quadTo(x0 - 6.4, yy + 1.5 * c, x0 - 12.6, yy - 0.4 - 0.5 * c); cv.drawPath(p, kalem(0.95, 190 * min(1.0, c / 0.45)))
    cv.restore(); cv.drawPath(y, kalem(1.05, 230))
    b = _ara(BASPARMAK, u); p = yumusak_yol(b, True, 0.45); y0, y1 = b[2][1], b[7][1]; dip = lambda c: skia.GradientShader.MakeLinear([skia.Point(-37, 0), skia.Point(-25, 0)], [skia.Color(*c, 0), skia.Color(*c, 255)])
    cv.save(); cv.clipPath(y, skia.ClipOp.kIntersect, True); g = skia.Path(p); g.offset(0.3, 1.4); q = skia.Paint(AntiAlias=True, Shader=dip((140, 84, 54)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.9)); q.setAlphaf(0.30 * a); cv.drawPath(g, q); cv.restore()
    cv.saveLayer(skia.Rect(-42, -20, -4, 8), None); govde(p, y0, y1, [(255, 238, 212, 90), (255, 238, 212, 0), (150, 96, 62, 90)], [0, 0.45, 1]); cv.drawRect(skia.Rect(-42, -20, -4, 8), skia.Paint(Shader=dip((0, 0, 0)), BlendMode=skia.BlendMode.kDstIn)); cv.restore()      # dibi ele yumuşakça karışır
    cv.drawPath(yumusak_yol([(b[0][0] + 2, b[0][1] - 1.0)] + b[1:9], False, 0.45), kalem(1.05, 230))
    t = yumusak_yol(_ara(TIRNAK, u), True, 0.5); cv.drawPath(t, skia.Paint(AntiAlias=True, Color=skia.Color(250, 226, 200, A(210)))); cv.drawPath(t, kalem(0.6, 120))

def yen_ciz(k, renk):
    """sarkık kolun yeni (el ayrı çizilir): kol_sarkik ile aynı kumaş"""
    p = yumusak_yol(KOL_SARKIK, True, 0.42)
    k.guas(p, renk, 'dikey', w=5.0, isik=(-14, 34), sapma=0.035, boy=(5, 13), kars=0.28, alfa=(0.35, 0.7)); _kivrim(k, p, renk, [((2, -300), (4, -240), (12, -180))], w=5.0)
    k.altin(yol([(2.0, -181.0), (30.6, -183.0)], False), w=1.3); k.cizgi(yol([(2.4, -178.4), (30.6, -180.4)], False), ton(C(renk), -0.3)[:3] + (150,), w=0.8); _kontur(k, p, ton(C(renk), -0.3), a=230)

# ---- yumuşak dirsekli kolun ters çözümü: yen ağzının ortası istenen noktaya tam oturur
YEN_S, YEN_N = 139.0, 10.3
def _yen_ucu(d, yar=20.0):
    S = np.linspace(0, YEN_S, 90); w = np.clip((S - (DIRSEK - yar)) / (2 * yar), 0, 1); w = w * w * (3 - 2 * w); th = math.radians(d) * w; h = S[1]
    return (float(np.sum((-np.sin(th[1:]) - np.sin(th[:-1])) / 2 * h)) + YEN_N * math.cos(math.radians(d)), float(np.sum((np.cos(th[1:]) + np.cos(th[:-1])) / 2 * h)) + YEN_N * math.sin(math.radians(d)))
_DA = np.linspace(-150, 0, 151); _DU = np.array([_yen_ucu(d) for d in _DA]); _DR = np.hypot(_DU[:, 0], _DU[:, 1])
def yen_coz(hx, hy):
    """omuza göre hedef → (üst kol°, dirsek°)"""
    d = float(np.interp(math.hypot(hx, hy), _DR, _DA)); ex, ey = _yen_ucu(d); return math.degrees(math.atan2(hy, hx) - math.atan2(ey, ex)), d

KALK = (75.40, 76.14)        # el anahtarı kilide kaldırır
GIRIS = (76.02, 76.50)       # hizaya gelen anahtar dişleriyle deliğe girer: Besmele'nin ilk hecesinde yerindedir
CEVIR = (78.33, 78.80)       # Besmele bitince anahtar kilitte döner; delik de onunla döner ve 11. sahnede öyle kalır
def cevirme(t):
    """anahtarın dönüşü 0…1; kilit deliği de aynı eğriyle döner (delik_aci=lambda t: -180 * cevirme(t)). Orta kısmı eşit hızlıdır: halka ince görünüp yeniden açılırken göz izleyebilsin"""
    return yolculuk_u(t, *CEVIR, 0.14, 0.20)
def anahtarli(fig, x, y, sc, kirp_anlar=()):
    """10. sahnenin adamı: bakış kilide iner, el hafifçe geri hazırlanır, dirsek kırılarak kalkar; anahtar kilidin hizasına gelir, sonra yatay süzülüp
    dişleriyle deliğe girer. Besmele boyunca yalnız nefes. Sonra anahtar kendi ekseni çevresinde döner, göbek de onunla."""
    A0, A1 = KALK; u = lambda t: yolculuk_u(t, A0, A1, 0.30, 0.40); gir = lambda t: yolculuk_u(t, *GIRIS, 0.18, 0.26)
    haz = lambda t: smooth((t - A0 + 0.22) / 0.18) * (1 - smooth((t - A0 + 0.04) / 0.22))
    egim = lambda t: 6.0 * yolculuk_u(t, A0 + 0.12, A1 + 0.20, 0.34, 0.5) - 1.6 * haz(t)
    nef = lambda t: -2.6 * nefes_egri(t, 0.35)
    bas_ = lambda t: 3.0 * yolculuk_u(t, A0 - 0.18, A0 + 0.55, 0.28, 0.4)
    omuz = lambda t: (6.0 + egim(t), -318.0 + nef(t))
    KL = ((KLX - x) / sc, (KLY - y) / sc); PAY, DIP = 10.0, 23.0   # deliğin yeri; hizalanırken uç ile deliğin ortası arası, sonunda ucun deliğin ortasını geçişi
    B1 = (KL[0] - AN_UC - PAY, KL[1])                             # hizalanmış anahtarın halka merkezi
    BIL, KAV = (-41.0, 0.6), -13.0                                # yen ağzının ortası ve parmakların halkayı kavradığı yer (anahtarın ölçüsünde)
    yat = lambda t: -5.0 * cevirme(t)                                 # çevirirken bilek iner, dirsek gövdeye yaklaşır; kavrama noktası yerinde kalır
    def aci(t): return lerp(86.0 + 1.6 * math.sin(2 * math.pi * t / 3.1) * (1 - smooth((t - A0 + 0.3) / 0.3)), 0.0, smoother((u(t) - 0.10) / 0.70))
    P0 = (17.5, -143.0)                                           # sarkıkken halka merkezi
    def halka(t):
        """halka merkezinin yolu: önce öne, sonra yukarı, hizaya; ardından yatay olarak deliğe"""
        v = u(t); w = 1 - v; q = [P0, (52.0, -150.0), (B1[0] - 42, B1[1] + 4), B1]; h = haz(t)
        return tuple(w ** 3 * q[0][i] + 3 * w * w * v * q[1][i] + 3 * w * v * v * q[2][i] + v ** 3 * q[3][i] + (0.6 * nef(t) * w if i else (PAY + DIP) * gir(t)) + h * (-5.0, 1.5)[i] for i in (0, 1))
    def yen(t):
        b = math.radians(yat(t)); bx, by = KAV + (BIL[0] - KAV) * math.cos(b) - BIL[1] * math.sin(b), (BIL[0] - KAV) * math.sin(b) + BIL[1] * math.cos(b)
        a = math.radians(aci(t)); h = halka(t); return h[0] + bx * math.cos(a) - by * math.sin(a), h[1] + bx * math.sin(a) + by * math.cos(a)
    def ac_(t): o = omuz(t); q = yen(t); return yen_coz(q[0] - o[0], q[1] - o[1])
    def buk(X, Y, t):
        X2 = X + egim(t) * np.clip((-20 - Y) / 300.0, 0, 1.25) ** 1.2; Y2 = Y + nef(t) * np.clip((-190 - Y) / 110.0, 0, 1)
        a = math.radians(bas_(t)) * rampa(-326, -344, Y); bx, by = 4.0 + egim(t), -330.0 + nef(t); dx, dy = X2 - bx, Y2 - by
        return bx + dx * np.cos(a) - dy * np.sin(a), by + dx * np.sin(a) + dy * np.cos(a)
    g = Dugum(x=x, y=y, sc=sc, ad='figur'); g.ekle(Dugum(ciz=yer_golgesi(8, 50)))
    g.ekle(kol_dugumu(fig.kol_arka, lambda t: -8 + egim(t), lambda t: -318 + nef(t), lambda t: -1.0, lambda t: -6.0))
    g.ekle(Dugum(fig.ayak_arka, x=DUR_ARKA, y=DUR_Y), Dugum(fig.ayak, x=DUR_ON), Orgu(fig.govde, buk, nx=8, ny=36))
    def goz(cv, t, a):
        c = kirpma(t, kirp_anlar)
        if c > 0: cv.save(); cv.translate(4.0 + egim(t), -330.0 + nef(t)); cv.rotate(bas_(t)); cv.translate(-4.0 + 0.17 * egim(t), 330.0); goz_kapagi(cv, a, c, 0.0, fig.ten); cv.restore()
    g.ekle(Dugum(ciz=goz))
    kr = ton(C(fig.renk), 0.06); sp_k = onbellek('kpi_yen1', lambda: parca(lambda k: yen_ciz(k, kr), -20, -340, 40, -170, 3.2, (6, -318), 12))
    el = Dugum(x=lambda t: halka(t)[0], y=lambda t: halka(t)[1], rot=aci)
    yer = lambda t: (KL[0] - halka(t)[0], KL[1] - halka(t)[1], -180 * cevirme(t), sc) if u(t) > 0.985 else None
    el.ekle(Dugum(ciz=lambda cv, t, a: anahtar_boya(cv, math.pi * cevirme(t), a, aci=aci(t), delik=yer(t))), Dugum(x=KAV, rot=yat).ekle(Dugum(x=-KAV, ciz=lambda cv, t, a: el_ciz(cv, cevirme(t), a))))
    g.ekle(el, kol_dugumu(sp_k, lambda t: omuz(t)[0], lambda t: omuz(t)[1], lambda t: ac_(t)[0], lambda t: ac_(t)[1]))
    g.figur = True
    return g

# ================================================================ kapı duvarı ve önündeki zemin, yakın çekim dokusuyla (aynı tohum, aynı resim; yalnız ince taneli ve görünen kısmı)
KENAR = 1150.0       # kapının önündeki çimeni tarhtan ayıran alçak beyaz taş (öbür sahnelerdekinin yakın kadraja göre yeri)
def _tarh_zemini(k, x0, y0, x1, y1, o=0.62):
    """tarhın uçuk adaçayı zemini: yatay, küt, tona ton vuruşlar; o: vuruşun boyu (yakın çekimde vuruşlar komşu sahnelerdeki irilikte görünsün)"""
    r, b = k.rng, C(BAHCE_ZEMIN[0]); k.doldur(_kutu(x0, y0, x1, y1), BAHCE_ZEMIN[0]); k.c.save(); k.c.clipRect(skia.Rect(x0, y0, x1, y1))
    for _ in range(int((x1 - x0) * (y1 - y0) / (17 * 190 * o * o) * 2.6)):
        q = float(np.clip(r.normal(0, 0.42), -0.9, 0.9)); c = karis(b, C(BAHCE_ZEMIN[1 if q > 0 else 2]), abs(q)); L, w, e = r.uniform(110, 280) * o, r.uniform(11, 23) * o, r.normal(0, 0.05)
        cx, cy, a = r.uniform(x0 - 60, x1 + 60), r.uniform(y0 - 6, y1 + 6), r.normal(0, 0.03); ince = r.uniform(0, 0.6)
        pts = [(cx + (u - 0.5) * L * math.cos(a), cy + (u - 0.5) * L * math.sin(a) + e * L * (0.25 - (u - 0.5) ** 2)) for u in np.linspace(0, 1, 9)]
        k.c.drawPath(serit(pts, w, w_fn=lambda t: np.sqrt(np.clip(1 - (np.maximum(0, 0.10 - t) / 0.10) ** 2, 0, 1) * np.clip(1 - (np.maximum(0, t - 0.90) / 0.10) ** 2, 0, 1)) * (1 - ince * t ** 2) + 0.02), skia.Paint(AntiAlias=True, Color=col(tuple(c[:3]) + (int(255 * r.uniform(0.40, 0.75)),))))
    k.c.restore()
def _on_zemin_ciz(k):
    x0, x1, a, b = -900, 3400, G - 9, G + 44; cimen_zemin(k, x0, G - 8, x1, 2700); p = _kutu(x0, a, x1, b)
    k.boya(p, 'toprak', mod='yatay', vurus_w=9, sapma=0.05, yogunluk=2.0, uzunluk=(4, 9), acik='#D8CBA4', koyu='#B9A87C', seyrek=0.1)
    k.golgele(p, (0, a), (0, a + 24), [(70, 54, 30, 78), (70, 54, 30, 0)]); k.altin(yol([(x0, b), (x1, b)], False), w=1.0)
def _tarh_ciz(k):
    x0, x1, K = 1150, 2210, KENAR; _tarh_zemini(k, x0, K + 13, x1, 1640)
    k.golgele(_kutu(x0, K + 14, x1, K + 32), (0, K + 14), (0, K + 32), [(70, 84, 50, 96), (70, 84, 50, 0)]); k.golgele(_kutu(x0, K - 9, x1, K), (0, K - 9), (0, K), [(24, 58, 34, 0), (24, 58, 34, 70)])
    ks = _kutu(x0, K, x1, K + 15); k.beyaz_boya(ks, 'yatay', vurus_w=3); k.golgele(ks, (0, K + 5), (0, K + 15), [(120, 128, 140, 0), (110, 118, 132, 84)])      # üst yüzü aydınlık, ön yüzü serin gri
    for y in (K + 0.8, K + 14.2): k.altin(yol([(x0, y), (x1, y)], False), w=1.2)
def ince_dunya(sh, solda_nis=True, bulutsuz=True):
    """kapi_dunyasi'nın duvar ve zemin resimlerini yakın kadraja yetecek incelikte çizilmişleriyle değiştirir (10. ve 11. sahne). solda_nis=False: tesbihli
    adamın ardındaki niş çizilmez; kemer çizgisi yüzünden çıkıp tesbihin yanından inmesin"""
    import sahneler as S
    def f(k):
        duvar(k, S.DUVAR_X0, S.DUVAR_X1, G, 330, seed=4, nisler=[x for x in S.NISLER if solda_nis or x != KX - 316], mazgal=S.MAZGAL); S._kule(k, S.DUVAR_X0, G); S._kule(k, S.DUVAR_X1, G); tac_kapi(k, KX, G, seed=6)
    yeni = {(S.DUVAR_X0 - 70, 300): onbellek('kpi_duvar4_' + _surum(tac_kapi, duvar, cicekli_nis, mazgal_dizisi, kirmizi_bant, S._kule, S.NISLER) + ('' if solda_nis else '_adam'), lambda: parca(f, 1200, 300, 2160, G + 6, 2.8, (0, 0), 6, perdah=0.007)), (-900, G - 10): onbellek('kpi_onzemin3_' + _surum(cimen_zemin), lambda: (parca(_on_zemin_ciz, 1200, G - 10, 2160, 1600, 2.6, (0, 0), 3, perdah=0.010)))}
    n = 0
    for D, d in sh.katmanlar:
        for c in d.cocuklar:
            if c.sp is not None and (c.sp.ox, c.sp.oy) in yeni: c.sp = yeni[c.sp.ox, c.sp.oy]; n += 1
    assert n == 2, 'duvar ya da zemin bulunamadı'
    for D, d in sh.katmanlar:                                     # bulutsuz: 10. sahnenin yakın kadrajında göğün yalnız dar şeritleri görünür, bulut yarım kalırdı
        if bulutsuz and D == 5000: d.cocuklar.clear()
    ot = sh.katmanlar[-1][1]; ot.cocuklar[:] = [c for c in ot.cocuklar if c.y < KENAR - 14]                      # çimendeki ot kümeleri kenar taşında biter
    sh.katman(1000).ekle(Dugum(onbellek('kpi_tarh2', lambda: parca(_tarh_ciz, 1200, KENAR - 10, 2160, 1600, 2.6, (0, 0), 27, perdah=0.006))))

# ================================================================ açılan kapı: kanatlar menteşesinden bahçeye doğru, gerçek perspektifle döner
def kapi_aci(t, t0, gec=0.0):
    """derece: önce mandal payı (5°), sonra tek savrulma (aralık hemen görünür, uzun yavaşlar), sonunda 1,2° oturuş. gec: kanadın öbürüne göre gecikmesi"""
    q = t - gec - t0
    return 5.0 * smooth(q / 0.13) + 89.0 * yolculuk_u(q, 0.03, 1.20, 0.22, 0.72) + (0.0 if q < 1.12 else 1.2 * math.exp(-(q - 1.12) / 0.17) * math.sin(2 * math.pi * (q - 1.12) / 0.56))
def _iz(sh, t):
    """ana düzlemdeki (x, y) noktasının, dd kadar derindeki eşinin ekrandaki yeri"""
    cx, cy, z = sh.kamera(t); return lambda x, y, dd=0.0: skia.Point(W / 2 + (x - cx) / (1 / z + dd / 1000.0), H / 2 + (y - cy) / (1 / z + dd / 1000.0))
DER, ESIK_Y = 22.0, G - 9            # duvarın kalınlığı; kapı ağzında zeminin görünen düzeyi
def derin(t, t0):
    """menteşenin derinliği: kapalıyken kanatlar öbür sahnelerdeki gibi duvarın yüzündedir, açılırken taş pervazın arkasına çekilir"""
    return DER * smooth((t - t0 - 0.02) / 0.78)
def _suzgec(cv, kutu, nx, ny, ciz):
    """ciz'i ekranın nx × ny katı incelikte çizip alan ortalamasıyla küçültür: yandan bakılan kanadın ince çıtaları basamaklanmaz, karelerde kıpırdamaz"""
    M = cv.getTotalMatrix(); q = M.mapRect(kutu); b = cv.getDeviceClipBounds(); x0, y0, x1, y1 = max(b.left(), math.floor(q.left()) - 1), max(b.top(), math.floor(q.top()) - 1), min(b.right(), math.ceil(q.right()) + 1), min(b.bottom(), math.ceil(q.bottom()) + 1)
    if x1 <= x0 or y1 <= y0: return
    w, h = x1 - x0, y1 - y0; s = skia.Surface(w * nx, h * ny); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT); c.scale(nx, ny); c.translate(-x0, -y0); c.concat(M); ciz(c)
    a = np.empty((h * ny, w * nx, 4), np.uint8); s.makeImageSnapshot().readPixels(skia.ImageInfo.Make(w * nx, h * ny, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a, w * nx * 4, 0, 0)
    im = skia.Image.fromarray(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType); cv.save(); cv.resetMatrix(); cv.drawImage(im, x0, y0); cv.restore()
def _kenar_dokusu(sol):
    """serbest kenardaki dikmenin (bini) boyalı yüzü"""
    return onbellek('kpi_bini1' + ('' if sol else 's'), lambda: parca(lambda k: k.guas(_kutu(-2, -4, 26, 404), '#56361F' if sol else '#432818', 'dikey', w=3.0, sapma=0.055, boy=(10, 30), kars=0.5, alfa=(0.4, 0.75)), 0, 0, 24, 400, 3.0, (0, 0), 17 if sol else 18, perdah=0.01))
def kanat3b(sh, sp, sol, aci, der, ek=None):
    """aci, der: t'nin fonksiyonu (derece; menteşenin duvar yüzünden derinliği)"""
    hx, yon = (KX - KAPI_W / 2, 1) if sol else (KX + KAPI_W / 2, -1); L = KAPI_W / 2; y0, y1 = sp.oy, sp.oy + sp.h; ton_ = 0.16 if sol else 0.32; dk = _kenar_dokusu(sol)
    def f(cv, t, a):
        th = math.radians(aci(t)); c, s = math.cos(th), math.sin(th); d0 = der(t); iz = _iz(sh, t); Q = lambda u, y, n=0.0: iz(hx + yon * (u * c + n * s), y, d0 + u * s - n * c)
        if s > 0.02 and not sol:                                                             # sağ kanadın sahanlığa düşen yumuşak gölgesi
            p = skia.Path(); p.addPoly([Q(0, G), Q(L, G), iz(hx + yon * (L * c + 26 * s), G, d0 + L * s), iz(hx - 15 * s, G, d0)], True)
            cv.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(70, 54, 30, int(96 * s)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
        xa, xb = sp.ox, sp.ox + sp.w; ua, ub = (xa - hx) * yon, (xb - hx) * yon; m = skia.Matrix(); kose = [Q(ua, y0), Q(ub, y0), Q(ub, y1), Q(ua, y1)]
        m.setPolyToPoly([skia.Point(xa, y0), skia.Point(xb, y0), skia.Point(xb, y1), skia.Point(xa, y1)], kose); k = 1 - ton_ * s ** 1.2
        def ciz(cv):
            cv.concat(m); cv.save(); cv.translate(sp.ox, sp.oy); cv.scale(1 / sp.res, 1 / sp.res)
            cv.drawImage(sp.img, 0, 0, SAMP, skia.Paint(AntiAlias=True, ColorFilter=skia.ColorFilters.Blend(skia.Color4f(k, k * 0.985, k * 0.96, 1).toColor(), skia.BlendMode.kModulate)))
            cv.restore()
            if ek is not None: ek.ciz(cv, t, a)
            if s > 0.01:                                                                      # serbest kenara doğru koyulaşma
                g = skia.GradientShader.MakeLinear([skia.Point(hx, 0), skia.Point(hx + yon * L, 0)], [skia.Color(28, 15, 8, 0), skia.Color(28, 15, 8, int((46 if sol else 84) * s))])
                cv.drawRect(skia.Rect(xa, y0, xb, y1), skia.Paint(Shader=g, BlendMode=skia.BlendMode.kSrcATop))
        X = [q.x() for q in kose]; Y = [q.y() for q in kose]; en = max(8.0, abs(X[1] - X[0])); _suzgec(cv, skia.Rect(min(X), min(Y), max(X), max(Y)), int(np.clip(math.ceil(sp.w * sp.res / en), 2, 8)), 2, ciz)
        if s > 0.03:                                                                          # kanadın kalınlığı: serbest kenarda koyu dikme, önünde altın çizgi
            e = 8.0; yt = G - KAPI_H + 0.4; p = skia.Path(); q = [Q(L, yt), Q(L, yt + 2.2, e), Q(L, G, e), Q(L, G)]; p.addPoly(q, True); r = dk.res; m2 = skia.Matrix()
            m2.setPolyToPoly([skia.Point(2 * r, 0), skia.Point((2 + e) * r, 0), skia.Point((2 + e) * r, 400 * r), skia.Point(2 * r, 400 * r)], q)
            cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=dk.img.makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, SAMP, m2)))
            w = 1.5 / (1 / sh.kamera(t)[2] + (d0 + L * s) / 1000)
            al = skia.Paint(AntiAlias=True, StrokeWidth=w * 1.1, Style=skia.Paint.kStroke_Style, Shader=altin_dolgu(q[2].x(), q[2].y(), sh.kamera(t)[2])); al.setAlphaf(smooth((s - 0.20) / 0.22)); cv.drawLine(q[1], q[2], al)
            cv.drawLine(q[0], q[3], skia.Paint(AntiAlias=True, StrokeWidth=w * 0.7, Style=skia.Paint.kStroke_Style, Color=skia.Color(40, 24, 12, int(150 * smooth(s / 0.25)))))
    return Dugum(ciz=f)

# ================================================================ kapının ardındaki gül bahçesi
# Bahçe tek yer düzlemidir: eşikten (D=1000) Ravza'ya (D=RV_D) uzanır. Her şey son kadrajda (tr anı) ekrandaki yerine göre kurulur;
# her sıra kendi derinliğinde durduğu için kamera yaklaştıkça katmanlar birbirinden ayrılarak açılır.
RV_D = 3000.0
class Yer:
    def __init__(s, sh, tr, y1):
        s.sh, s.tr = sh, tr; cx, cy, z = sh.kamera(tr); s.Z = 1000 * (1 - 1 / z); s.y0 = sh.ekran(1000, KX, G, tr)[1]; a, b = 1000 - s.Z, RV_D - s.Z
        s.yh = (b * y1 - a * s.y0) / (b - a); s.c = (s.y0 - s.yh) * a
    def D(s, ey): return s.Z + s.c / (ey - s.yh)
    def koy(s, ex, ey):
        """ekrandaki yer (tr anı) → (D, x, y, ölçek)"""
        D = s.D(ey); x, y = authored_(s.sh, D, ex, ey, s.tr); return D, x, y, s.sh.matris(D, s.tr)[0]

_ACIK = {}
def _aciklik(pay=0.0):
    """kapı açıklığı, pay birim dışarı (−: içeri) alınmış. Bahçe katmanları biraz içeriden, kanatlar biraz dışarıdan kırpılır: açılışın ilk karesinde
    kemerin kenarında bahçenin rengi ince çizgi gibi sızmaz"""
    pay = round(pay, 1)
    if pay not in _ACIK:
        ac = kapi_acikligi(KX, G); _ACIK[pay] = ac if pay == 0 else skia.Op(ac, _boru(ac, 2 * abs(pay)), skia.PathOp.kUnion_PathOp if pay > 0 else skia.PathOp.kDifference_PathOp)
    return _ACIK[pay]
def _kapi_klibi(sh, D):
    """kapı açıklığı (ana düzlemde) → D katmanının ölçüsünde yol"""
    ac = _aciklik(-1.2)
    def f(t):
        s1, ax, ay = sh.matris(1000, t); s2, bx, by = sh.matris(D, t); r = s1 / s2; m = skia.Matrix()
        m.setAll(r, 0, W / 2 * (1 - r) + (ax - bx) / s2, 0, r, H / 2 * (1 - r) + (ay - by) / s2, 0, 0, 1); p = skia.Path(ac); p.transform(m); return p
    return f

_CV = _surum(_obek_yer, obek_ciz, bahce._obek_bas, bahce._gonca, yaprak, lale, karanfil, beyaz_gul, gul_halka, gul_ozu, gul_basi, cimen_obegi, bahce.OBEK, bahce.GONCA, GUL_RENK)      # çiçeklerin ortak çizimi
def sp_obek_k(tur, s, d, seed, bas=True):
    g = 2.8 if tur == 'karanfil' and d == 3 else 2.6      # altı başlı karanfilin yan başları daha geniş bir yer ister
    return onbellek(f"kpi_obek3_{_CV}_{tur}_{s}_{d}_{seed}{'' if bas else '_g'}", lambda: parca(lambda k: obek_ciz(k, tur, s, d, seed, bas), -g * s, -4.6 * s, g * s, 0.4 * s, 3.0, (0, 0), seed + 60, perdah=0.012))
def sp_gulbas_k(s, seed):
    return onbellek(f'kpi_gulbas3_{_CV}_{s}_{seed}', lambda: parca(lambda k: gul_basi(k, 0, 0, s, seed, 'gul'), -0.8 * s, -0.8 * s, 0.8 * s, 0.8 * s, 3.4, (0, 0), seed + 61, perdah=0.0))
def gul_ac(kat, t0, x, y, s, d, seed, r, flip=False, hiz=1.0):
    """salavat gülü öbeği (gul_obegi'nin yakın çekim dokusu): gövde dipten yükselir, başlar ortadan yanlara sırayla açılır, sonra rüzgârla salınır"""
    ac = ruzgar(x, r, 2.2); boy = lambda t: 0.0 if t <= t0 else tasip_otur((t - t0) * hiz / 0.42, 1.0); en = lambda t: 0.45 + 0.55 * yavasla((t - t0) * hiz / 0.38)
    _ses(tur='gul', kat=kat, t=t0 + 0.12, x=x, y=y - 2 * s, s=2 * s)
    kok = Dugum(x=x, y=y, t0=t0, flip=flip, rot=lambda t: ac(t) * smooth((t - t0 - 0.45) / 0.8)); kok.ekle(Dugum(sp_obek_k('gul', s, d, seed, False), sy=boy, sx=en))
    yer = _obek_yer('gul', s, d, seed); sira = sorted(range(len(yer)), key=lambda i: abs(yer[i][0]))
    for n, i in enumerate(sira):
        hx, hy = yer[i][:2]; ta = t0 + (0.14 + 0.06 * n) / hiz; yon = 1 if (i + seed) % 2 else -1
        kok.ekle(Dugum(sp_gulbas_k(s, (seed * 7 + i) % 6), x=lambda t, hx=hx: hx * en(t), y=lambda t, hy=hy: hy * boy(t), t0=ta, sc=lambda t, ta=ta: 0.24 + 0.76 * tasip_otur((t - ta) * hiz / 0.40, 1.2),
                       rot=lambda t, ta=ta, yon=yon: -yon * 34 * (1 - yavasla((t - ta) * hiz / 0.42))))
    kat.ekle(kok)

RV_Y, YOL_ALT = 984.0, 1220.0        # son kadrajda (ekran): Ravza'nın kaidesi; sahanlığın arka kenarı (kanatların süpürdüğü yer çiçeksizdir)
YOL_EN = lambda ey, yh: 0.262 * (ey - yh)      # yolun yarı genişliği: gerçekte sabit enli yol, perspektifle daralır
def zemin_ciz(k, Y):
    """bahçenin zemini, son kadrajdaki ekran ölçüsünde: uzak soluk çayır, çimen, Ravza'dan sahanlığa genişleyen toprak yol"""
    x0, x1, yb, r = 150, 930, 1345, k.rng
    sirt = [(x, 957 - 7 * math.sin((x - 150) / 780 * math.pi) + 2.6 * math.sin(x / 61.0)) for x in np.linspace(x0, x1, 26)]
    uz = yumusak_yol([(x0, 1030)] + sirt + [(x1, 1030)], True, 0.35); k.boya(uz, '#7EAB86', mod='yatay', vurus_w=6, sapma=0.05, yogunluk=2.2, uzunluk=(5, 11), koyu='#6C9B78', acik='#98BE9C', seyrek=0.06)
    k.altin(yumusak_yol(sirt, False, 0.5), w=0.9)
    cm = yumusak_yol([(x0, yb), (x0, 990)] + [(x, 988 - 4 * math.sin((x - 150) / 780 * math.pi)) for x in np.linspace(x0 + 30, x1 - 30, 12)] + [(x1, 990), (x1, yb)], True, 0.2)
    k.boya(cm, 'cimen', mod='yatay', vurus_w=8, sapma=0.05, yogunluk=2.5, uzunluk=(6, 15), koyu='#437F4F', acik='#5C9861', seyrek=0.06, alfa=(0.35, 0.75))
    k.golgele(cm, (0, 980), (0, 1150), [(150, 190, 140, 92), (150, 190, 140, 0)])                 # uzaklaştıkça havanın rengine açılır
    e = lambda ey: YOL_EN(ey, Y.yh); ys = np.linspace(RV_Y - 3, YOL_ALT - 26, 14); sol = [(540 - e(y), y) for y in ys]; sag = [(540 + e(y), y) for y in ys]; b = e(YOL_ALT)
    kv = lambda sg: [(540 + sg * (b + 3), YOL_ALT - 12), (540 + sg * (b + 22), YOL_ALT - 1), (540 + sg * (b + 60), YOL_ALT + 4)] + [(540 + sg * q, YOL_ALT + 5) for q in (200, 260, 320, 360, 400)]
    p = yumusak_yol(sol[::1] + kv(-1) + [(140, yb), (940, yb)] + kv(1)[::-1] + sag[::-1], True, 0.4)
    k.boya(p, 'toprak', mod='yatay', vurus_w=6, sapma=0.05, yogunluk=2.2, uzunluk=(3, 8), acik='#D8CBA4', koyu='#B9A87C', seyrek=0.08)
    k.golgele(p, (0, RV_Y), (0, RV_Y + 60), [(236, 226, 196, 120), (236, 226, 196, 0)])
    for sg, q in ((-1, sol + kv(-1)), (1, sag + kv(1))):
        ic = yumusak_yol([(x - sg * (1.0 + 0.007 * (y - RV_Y)), y + (1.2 if y > YOL_ALT - 20 else 0)) for x, y in q], False, 0.4)      # çimenin yola düşen yumuşak kenar gölgesi
        k.c.drawPath(ic, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.4, Color=skia.Color(112, 90, 52, 88), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.5)))
        k.altin(yumusak_yol(q, False, 0.4), w=1.7)
    for _ in range(9):                                                                            # yolda birkaç yassı taş izi
        y = r.uniform(1010, 1225); w = e(y) * r.uniform(0.18, 0.42); x = 540 + r.uniform(-0.55, 0.55) * e(y); o = skia.Path(); o.addOval(skia.Rect(x - w, y - w * 0.13, x + w, y + w * 0.13)); k.doldur(o, (170, 150, 108, 70))
    for sg in (-1, 1):                                                                            # açık kanatların dibinde yumuşak gölge
        q = yol([(540 + sg * 300, 1345), (540 + sg * 288, 1311), (540 + sg * 206, 1232), (540 + sg * 262, 1216), (540 + sg * 400, 1240), (540 + sg * 400, 1345)])
        k.c.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(60, 46, 26, 92), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))

def bahce_yeri(sh, Y):
    """zemin resmini derinliğine göre kaydıran örgü (sabit katmanda, ekran koordinatında çizilir)"""
    sp = onbellek('kpi_zemin6', lambda: parca(lambda k: zemin_ciz(k, Y), 150, 930, 930, 1345, 1.5, (0, 0), 14, perdah=0.01))
    ys = np.concatenate([np.linspace(930, 1000, 8), np.linspace(1010, 1345, 24)]); xs = np.linspace(150, 930, 4); sat = []
    for y in ys: D, _, ay, _ = Y.koy(540, y); sat.append((D, [Y.koy(x, y)[1] for x in xs], ay))
    tex = [skia.Point(float((x - sp.ox) * sp.res), float((y - sp.oy) * sp.res)) for y in ys for x in xs]; nx = len(xs) - 1
    idx = [k for j in range(len(ys) - 1) for i in range(nx) for k in (lambda p, q: (p, p + 1, q, p + 1, q + 1, q))(j * (nx + 1) + i, (j + 1) * (nx + 1) + i)]
    def f(cv, t, a):
        pos = [skia.Point(*sh.ekran(D, ax, ay, t)) for D, X, ay in sat for ax in X]
        cv.drawVertices(skia.Vertices(skia.Vertices.kTriangles_VertexMode, pos, tex, None, idx), skia.Paint(AntiAlias=True, Shader=doku(sp, sp.res / max(1e-6, olcek(cv) * sh.matris(1000, t)[0]), skia.TileMode.kClamp)))
    return Dugum(ciz=f)

# sıralar (arkadan öne): (ekran y, baş boyu, yolun ekseninden uzaklıklar, açılış adımı) — şaşırtmalı: her öbeğin başları önündeki iki öbeğin arasından görünür; ikide biri salavat gülü
BAHCE_SIRA = [(1008, 10, (42, 82, 122, 162, 202), 0), (1038, 13.5, (62, 114, 166, 218), 0), (1076, 17.5, (82, 150, 218), 1), (1128, 23, (106, 196), 1), (1208, 29, (152,), 2)]
BAHCE_TUR = {(0, 1): 'lale', (0, 3): 'beyaz_gul', (1, 0): 'beyaz_gul', (1, 2): 'karanfil', (2, 1): 'lale', (3, 0): 'beyaz_gul'}
# (sıra, sıradaki yer, yan) → öbeğin biçimi, tohumu, aynası ve ekran px'i olarak küçük kayması: hiçbir çiçek başı öbürünü örtmeyecek biçimde bir kez arandı
BAHCE_YER = {(0, 0, -1): (2, 2, 1, -1.9, -1.6), (0, 1, -1): (2, 0, 1, 2.1, 2.2), (0, 2, -1): (2, 0, 1, 1.4, 1.3), (0, 3, -1): (2, 2, 1, -1.1, 0.8), (0, 4, -1): (2, 2, 0, 0.6, 0.2), (1, 0, -1): (1, 2, 0, -1.6, 0.8), (1, 1, -1): (2, 0, 1, 1.1, 2.8), (1, 2, -1): (1, 2, 1, -2.5, -2.5), (1, 3, -1): (1, 1, 0, -0.1, -2.1), (2, 0, -1): (1, 1, 0, 4.1, -3.6), (2, 1, -1): (0, 0, 1, -2.3, 3.1), (2, 2, -1): (2, 1, 1, -5.2, -2.9), (3, 0, -1): (2, 0, 1, -7.1, 0.2), (3, 1, -1): (2, 1, 1, -6.8, 0.9), (4, 0, -1): (0, 0, 0, -5.2, 5.2),
             (0, 0, 1): (1, 1, 0, -2.7, -2.0), (0, 1, 1): (1, 1, 0, -1.6, -2.3), (0, 2, 1): (1, 1, 0, -2.6, 0.9), (0, 3, 1): (1, 2, 0, 0.8, -1.2), (0, 4, 1): (2, 2, 1, 1.0, 0.4), (1, 0, 1): (1, 2, 1, 4.0, 1.1), (1, 1, 1): (2, 2, 0, -1.5, -2.0), (1, 2, 1): (0, 0, 0, -2.9, 2.8), (1, 3, 1): (0, 2, 0, -0.4, -0.2), (2, 0, 1): (2, 2, 1, 3.1, 3.1), (2, 1, 1): (2, 1, 0, 1.3, 2.4), (2, 2, 1): (1, 0, 0, 5.7, -3.8), (3, 0, 1): (2, 1, 0, 1.0, 4.9), (3, 1, 1): (2, 2, 0, -0.9, -5.6), (4, 0, 1): (2, 0, 0, -7.4, -2.2)}
def gul_bahcesi(sh, acilis, tr, guller):
    """kapalı kanatların yerine açılan kapıyı, ardına da bahçeyi koyar. acilis: kapının açılmaya başladığı an; guller: salavat güllerinin üç adımı"""
    i, _ = _kapi_katmani(sh); del sh.katmanlar[i]; Y = Yer(sh, tr, RV_Y); yeni = []
    def kat(D):
        d = Dugum(klip=_kapi_klibi(sh, D), t0=acilis); yeni.append((D, d)); return d
    kat(8000.0).ekle(*sh.katmanlar[0][1].cocuklar)                                                # aynı gök, kapının içinden de görünür
    ekran_klip = lambda t: _ekran_yolu(sh, t, _aciklik(-1.2))
    yeni.append((None, Dugum(klip=ekran_klip, t0=acilis).ekle(bahce_yeri(sh, Y))))
    for sg, h, w, sd in ((-1, 318, 46, 2), (1, 300, 44, 3)):          # Ravza'nın ardında: saçağın ucu gövdelerinin önüne biner
        D, x, y, m = Y.koy(540 + sg * 180, RV_Y - 1); sp = onbellek(f'kpi_selvi4_{_surum(selvi)}_{sd}', lambda: parca(lambda k: selvi(k, 0, 0, h / m, w / m, seed=sd), -0.7 * w / m, -h / m - 6, 0.7 * w / m, 4, 2.4, (0, 0), sd))
        kat(D).ekle(egilen(sp, x, y, salin(1.1, 3.4, 0.2 * sg)))
    D, x, y, m = Y.koy(540, RV_Y + 1); ol = round(330 / 520 / m, 3)
    rv = onbellek('kpi_ravza4_' + _surum(ravza, kaide, kasnak, kubbe), lambda: parca(lambda k: ravza(k, 0, 0, ol, False, seed=41), -300 * ol, -600 * ol, 300 * ol, 6, 2.6, (0, 0), 41)); kat(D).ekle(Dugum(rv, x=x, y=y))
    r = np.random.default_rng(23)
    for j, (ey, s, X, adim) in enumerate(BAHCE_SIRA):
        D, _, y, m = Y.koy(540, ey); d = kat(D); s_ = max(6, int(round(s / m)))
        for n, dx in enumerate(X):
            for sg in (-1, 1):
                dd, sd, ayna, kx, ky = BAHCE_YER[j, n, sg]; x = Y.koy(540 + sg * (dx + kx), ey)[1]; yy = y + ky / m
                if (n + j) % 2 == 0: gul_ac(d, guller[adim] + 0.05 * n + (0.05 if sg > 0 else 0.0), x, yy, s_, dd, sd, r, flip=bool(ayna), hiz=1.22 if adim == 2 else 1.0)      # en öndeki güller geçiş başlamadan açılmış olsun
                else: d.ekle(egilen(sp_obek_k(BAHCE_TUR[j, n], s_, dd, sd), x, yy, ruzgar(x, r, 2.2), flip=bool(ayna)))
    sol, sag, gb = sp_kanatlar(); der = lambda t: derin(t, acilis)
    kn = Dugum(klip=lambda t: _ekran_yolu(sh, t, _arka(sh, t, der(t))) if t > acilis else None); yeni.append((None, kn))
    kn.ekle(kanat3b(sh, sol, True, lambda t: kapi_aci(t, acilis, 0.067), der), kanat3b(sh, sag, False, lambda t: kapi_aci(t, acilis), der, ek=Dugum(gb, x=KLX, y=KLY, rot=-180)))
    yeni.append((1000.0, Dugum(ciz=pervaz(sh, acilis))))                                          # taş pervaz ve eşik, kanatların önünde
    sh.katmanlar[i:i] = yeni; return Y

def _ekran_yolu(sh, t, p):
    """ana düzlemdeki yol → ekran"""
    s, ox, oy = sh.matris(1000, t); m = skia.Matrix(); m.setAll(s, 0, W / 2 * (1 - s) + ox, 0, s, H / 2 * (1 - s) + oy, 0, 0, 1); q = skia.Path(p); q.transform(m); return q
def _golgeleyici(sp):
    """sprite'ı yazar koordinatında döşeyen gölgeleyici: koşu anında çizilen biçimler de boyalı dokuyu taşır"""
    m = skia.Matrix(); m.setScale(1 / sp.res, 1 / sp.res); m.postTranslate(sp.ox, sp.oy); return sp.img.makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, SAMP, m)
def pervaz_ciz(k):
    """pervazın iç yüzü: kapı ağzını izleyen beyaz taş vuruşları. Işık sağ üstten: ona bakan sol yanak aydınlık, kemerin altı ve sağ yanak serin gri"""
    r = k.rng; R0, R1 = C('#949EAD'), C('#F3F0E7'); m = skia.PathMeasure(kapi_acikligi(KX, G), False, 4); Q = [m.getPosTan(v) for v in np.arange(0, m.getLength(), 0.25)]
    N = np.array([(q.x(), q.y(), -g.y(), g.x()) for q, g in Q]); it = int(np.argmin(N[:, 1])); N = N[:it - 1]; n = len(N)      # sol yarı, eşikten tepeye: (yer, içeri bakan yön); sağ yarı onun aynası
    for sg in (1, -1):
        k.c.save(); k.c.clipRect(skia.Rect(KX - 134, 0, KX, G + 6) if sg > 0 else skia.Rect(KX, 0, KX + 134, G + 6)); k.doldur(_kutu(KX - 134, 0, KX + 134, G + 6), '#D3D5D6' if sg > 0 else '#A2AAB7')      # iki yüz tepede temiz bir sırtta buluşur
        for _ in range(760):
            v, L, o = r.uniform(0, n), 4 * r.uniform(16, 46), r.uniform(-3, 21); a, b = max(0.0, v - L / 2), min(n - 1.0, v + L / 2)
            if b - a < 24: continue
            P = N[np.linspace(a, b, 7).astype(int)]; nx, ny = sg * P[3][2], P[3][3]; f = 0.46 + 0.50 * (0.80 * nx - 0.60 * ny) + r.normal(0, 0.05); c = karis(R0, R1, float(np.clip(f, 0, 1)))
            sp = serit([(KX + sg * (q[0] + q[2] * o - KX), q[1] + q[3] * o) for q in P], r.uniform(2.2, 4.4), w_fn=KUT_UC); k.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(c[:3] + (int(255 * r.uniform(0.40, 0.80)),))))
        k.c.restore()
def esik_ciz(k):
    """eşik taşının üst yüzü: aydınlık beyaz mermer, içeri kenarına doğru hafif serin"""
    p = _kutu(KX - 126, ESIK_Y - 14, KX + 126, ESIK_Y + 4); k.beyaz_boya(p, 'yatay', vurus_w=2.2); k.golgele(p, (KX - 118, 0), (KX + 118, 0), [(120, 128, 140, 0), (120, 128, 140, 0), (96, 104, 120, 70)], [0, 0.6, 1])
def _arka(sh, t, d):
    """kapı ağzının d kadar derindeki kenarı, ana düzlemin ölçüsünde"""
    cx, cy, z = sh.kamera(t); r = (1 / z) / (1 / z + d / 1000); m = skia.Matrix(); m.setAll(r, 0, cx * (1 - r), 0, r, cy * (1 - r), 0, 0, 1)
    p = skia.Op(kapi_acikligi(KX, G), _kutu(KX - 200, ESIK_Y, KX + 200, G + 50), skia.PathOp.kDifference_PathOp); p.transform(m); return p
def pervaz(sh, t0):
    """duvarın kalınlığı: kapı ağzını çepeçevre saran taş pervaz ve eşik; içeri kenarı ince altın. Kanatların önünde durur"""
    on_ = kapi_acikligi(KX, G); dol = {}
    def f(cv, t, a):
        d = derin(t, t0)
        if d < 0.05: return
        if not dol: dol.update(tas=_golgeleyici(onbellek('kpi_pervaz3', lambda: parca(pervaz_ciz, KX - 126, G - KAPI_H - 8, KX + 126, G + 2, 3.4, (0, 0), 27, perdah=0.0))), esik=_golgeleyici(onbellek('kpi_esik2', lambda: parca(esik_ciz, KX - 122, ESIK_Y - 12, KX + 122, ESIK_Y + 2, 3.4, (0, 0), 9))))
        ic = _arka(sh, t, d); cx, cy, z = sh.kamera(t); r = (1 / z) / (1 / z + d / 1000); X = lambda sg: cx + (KX + sg * KAPI_W / 2 - cx) * r; ya = cy + (ESIK_Y - cy) * r; L = KAPI_W / 2
        zem = yol([(KX - L, ESIK_Y), (X(-1), ya), (X(1), ya), (KX + L, ESIK_Y), (KX + L, G), (KX - L, G)])
        cv.drawPath(skia.Op(skia.Op(on_, ic, skia.PathOp.kDifference_PathOp), zem, skia.PathOp.kDifference_PathOp), skia.Paint(AntiAlias=True, Shader=dol['tas'])); cv.drawPath(zem, skia.Paint(AntiAlias=True, Shader=dol['esik']))
        q = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.25, StrokeJoin=skia.Paint.kMiter_Join, Shader=altin_dolgu(KX, G)); q.setAlphaf(smooth(d / 6)); cv.drawPath(ic, q)
    return f

# ================================================================ kenar taşının önündeki çiçek tarhı
BAS_YAR = dict(lale=0.50, beyaz_gul=0.58, karanfil=0.62)                                          # çiçek başının yarıçapı (baş boyunun katı)
def sp_tek_k(tur, s, seed):
    return onbellek(f'kpi_tek3_{_CV}_{tur}_{s}_{seed}', lambda: parca(lambda k: CICEKLER[tur](k, 0, 0, s, seed=seed), -1.35 * s, -2.33 * s, 1.35 * s, 3, 3.0, (0, 0), seed, perdah=0.012))
def sp_ot_k(s, seed):
    return onbellek(f'kpi_ot3_{_CV}_{s}_{seed}', lambda: parca(lambda k: cimen_obegi(k, 0, 0, s, seed=seed), -1.1 * s, -1.2 * s, 1.1 * s, 2, 3.0, (0, 0), seed, perdah=0.0))
class Tarh:
    """kenar taşının önündeki çiçekler. anlar: denetlenen kadrajlar; her öbek, birkaç adaydan başları bu kadrajların hepsinde en çok görüneni olarak seçilir. Hiçbir dip taşa basmaz."""
    def __init__(s, sh, seed, anlar, turler=('lale', 'beyaz_gul', 'karanfil')):
        s.sh, s.r, s.anlar, s.turler, s.oge = sh, np.random.default_rng(seed), anlar, turler, []; s.B = [np.zeros((0, 4)) for _ in anlar]; s.yer = []; s.zs = np.linspace(sh.t0, sh.t1, 9)
    def olc(s, D, t): return s.sh.matris(D, t)[0]
    def dip(s, D, x, y):
        """dibi her an kenar taşının önünde tutar"""
        return y - min(0.0, min(s.sh.ekran(D, x, y, t)[1] - s.sh.ekran(1000, x, KENAR + 15, t)[1] - 8 * s.olc(1000, t) for t in s.zs)) / s.olc(D, s.sh.t0)
    def baslar(s, D, x, y, b, tur, d, sd, ayna, sc):
        """başların ekrandaki (x, y, yarıçap, dip y)'si, her an için"""
        q = [((-hx if ayna else hx) * sc, hy * sc) for hx, hy, *_ in _obek_yer(tur, b, d, sd)]; out = []
        for t in s.anlar: e = s.sh.ekran(D, x, y, t)[1]; out.append(np.array([(*s.sh.ekran(D, x + u, y + v, t), BAS_YAR[tur] * b * sc * s.olc(D, t), e) for u, v in q]))
        return out
    def ortme(s, H):
        """önde duranın arkadakinin başlarını örttüğü pay (hangisi öndeyse)"""
        c = 0.0
        for h, b in zip(H, s.B):
            if not len(b): continue
            u = np.hypot(h[:, None, 0] - b[None, :, 0], h[:, None, 1] - b[None, :, 1]); ark = np.where(b[None, :, 3] < h[:, None, 3], b[None, :, 2], h[:, None, 2]); c += float(np.clip((h[:, None, 2] + b[None, :, 2] + 1.0 - u) / (2 * ark), 0, 1).sum())
        return c
    def dizilme(s, D, x, y, b):
        """bir öbek öbürünün tam önünde durursa ikisi tek bitki gibi okunur"""
        c = 0.0
        for t in s.anlar:
            ex, ey = s.sh.ekran(D, x, y, t); g = b * s.olc(D, t)
            for Do, xo, yo, bo, _ in s.yer:
                ox, oy = s.sh.ekran(Do, xo, yo, t); go = bo * s.olc(Do, t); on = g if ey > oy else go
                if abs(ey - oy) < 4.0 * on: c += 1.1 * max(0.0, 1 - abs(ex - ox) / (1.55 * (g + go)))
        return c
    def koy(s, D, x, y, b, tur, d, sd, ayna, sc=1.0, H=None):
        s.B = [np.vstack([q, h]) for q, h in zip(s.B, H or s.baslar(D, x, y, b, tur, d, sd, ayna, sc))]; s.yer.append((D, x, y, b * sc, tur)); s.oge.append((D, 'o', x, y, b, tur, d, sd, ayna, sc))
    def elle(s, t, liste):
        """tek tek yerleştirilen öbekler: (ekran x, dip y, D, baş boyu, tür, biçim, tohum, ayna[, (çizilen biçim, ayna, kayma)]) — t anının kadrajında.
        çizilen biçim: öbek öbür çiçeklerin yerini ilk biçimiyle belirler, ama bu (daha dar) biçimle çizilir: başları komşularının başlarına değmez"""
        for ex, ey, D, b, tur, d, sd, ayna, *dc in liste:
            x, y = authored_(s.sh, D, ex, ey, t); s.koy(float(D), x, s.dip(D, x, y), int(round(b / s.olc(D, t))), tur, d, sd, bool(ayna))
            if dc: q = s.oge[-1]; s.oge[-1] = (*q[:2], q[2] + dc[0][2] / s.olc(D, t), *q[3:6], dc[0][0], q[7], bool(dc[0][1]), *q[9:])
    def serp(s, t, satirlar, aday=50, kat=(1.0, 0.9, 0.8, 0.72)):
        """satirlar (arkadan öne): [(ekran y, D, baş boyu, öbek arası)] t anının kadrajında; aradaki derinlikler bunlardan ölçülür. Öbekler sıra gibi değil, birbirinden eşit uzakta serpilir:
        rastgele yerler denenir, aralık yavaş yavaş daraltılır. Tür, o türden en yakın öbeğe en uzak olandır"""
        r, sh = s.r, s.sh; ys, Ds, bs, ar = (np.array([q[i] for q in satirlar], float) for i in range(4)); J = np.arange(len(ys)); yer = lambda: [(*sh.ekran(Do, xo, yo, t), v) for Do, xo, yo, _, v in s.yer]
        for f in kat:
            for _ in range(240):
                ey = float(np.interp(r.uniform(0, len(ys) - 1), J, ys)); D, ara = float(np.interp(ey, ys, Ds)), float(np.interp(ey, ys, ar)); m = s.olc(D, t); b = max(8, int(round(float(np.interp(ey, ys, bs)) / m)))
                x = r.uniform(*gorunur(sh, D, pay=1.2 * b)); y = s.dip(D, x, authored_(sh, D, 0, ey, t)[1]); ex, ey = sh.ekran(D, x, y, t); uz = [(math.hypot(ex - ox, 2.5 * (ey - oy)), v) for ox, oy, v in yer()]
                if min((u for u, _ in uz), default=1e9) < f * ara: continue
                en_ = {q: min((u for u, v in uz if v == q), default=1e9) for q in s.turler}; tur = str(r.choice([q for q in s.turler if en_[q] >= 0.85 * max(en_.values())])); en = None
                for _ in range(aday):
                    q = (int(r.choice(4, p=(0.34, 0.22, 0.14, 0.30))), int(r.integers(0, 3)), bool(r.random() < 0.5), r.uniform(0.93, 1.07)); xx = x + r.uniform(-0.10, 0.10) * ara / m; H = s.baslar(D, xx, y, b, tur, *q); c = s.ortme(H) + s.dizilme(D, xx, y, b)
                    if en is None or c < en[0]: en = (c, xx, q, H)
                if en[0] < 0.55 + 1.5 * (1 - f): s.koy(D, en[1], y, b, tur, *en[2], H=en[3])
    def aralar(s, t, satirlar, tek=0.24, ot=0.9, son=None):
        """öbeklerin arasındaki boşluklara tek çiçekler, sonra ot kümeleri; son: o anın kadrajında tek çiçek durmaz (elle kurulan resim sakin kalsın)"""
        r, sh = s.r, s.sh; ys = [q[0] for q in satirlar]; dolu = [(D, x, y, 1.4 * b) for D, x, y, b, _ in s.yer]; n = len(s.yer); tekler = []
        for tip, kal in (('t', int(tek * n)), ('c', int(ot * n))):
            for _ in range(900):
                if not kal: break
                ey = r.uniform(ys[0] + 4, ys[-1]); D = float(np.interp(ey, ys, [q[1] for q in satirlar])); m = s.olc(D, t); b = max(8, int(round((0.80 if tip == 't' else 0.60) * float(np.interp(ey, ys, [q[2] for q in satirlar])) / m)))
                x = r.uniform(*gorunur(sh, D, pay=0)); y = s.dip(D, x, authored_(sh, D, 0, ey, t)[1]); g = (0.95 if tip == 't' else 0.75) * b; ust, boy, en = (2.6, 2.3, 1.3) if tip == 't' else (1.8, 0.9, 1.0)      # ne bir öbeğin ardında kalır ne önünü kapatır
                if any(abs(p[0] - q[0]) < g * m1 + en * go * m2 and -boy * b * m1 < q[1] - p[1] < ust * go * m2 for Do, xo, yo, go in dolu for z in s.anlar for m1, m2 in ((s.olc(D, z), s.olc(Do, z)),) for p, q in ((sh.ekran(D, x, y, z), sh.ekran(Do, xo, yo, z)),)): continue
                tur = str(r.choice(s.turler))
                if tip == 't' and son and all(-60 < q < v for q, v in zip(sh.ekran(D, x, y, son), (W + 60, H + 160))): continue
                if tip == 'c' and any(0 < (H - sh.ekran(D, x, y, z)[1]) / (1.2 * b * s.olc(D, z)) + 1 < 0.7 for z in (t, 80.4, son or t, (son or t) + 0.3)): continue      # duran kadrajların alt kenarında ot kırıntısı kalmaz
                if tip == 't':
                    e, ara = sh.ekran(D, x, y, t), float(np.interp(ey, ys, [q[3] for q in satirlar]))
                    if any(math.hypot(e[0] - u, 2.0 * (e[1] - v)) < 1.5 * ara for u, v in tekler): continue      # tek çiçekler yan yana dizilmez
                    hs = [np.array([(*sh.ekran(D, x, y - 1.5 * b, z), 0.62 * b * s.olc(D, z), sh.ekran(D, x, y, z)[1])]) for z in s.anlar]
                    if s.ortme(hs) > 0: continue
                    s.B = [np.vstack([q, h]) for q, h in zip(s.B, hs)]; tekler.append(e)
                s.oge.append((D, tip, x, y, b, tur, 0, int(r.integers(0, 3 if tip == 't' else 6)), bool(r.random() < 0.5), r.uniform(0.9, 1.1))); dolu.append((D, x, y, g)); kal -= 1
    def dik(s, sh):
        """hepsini derinlik sırasıyla sahneye koyar (o sahnede hiç görünmeyenler atlanır); rüzgârda sapları bükülür"""
        r = s.r; sh.obekler = getattr(sh, 'obekler', []); kD = None; zs = np.linspace(sh.t0, sh.t1, 13)
        for D, tip, x, y, b, tur, d, sd, ayna, sc in sorted(s.oge, key=lambda q: -q[0]):
            Dq = float(round(D)); ruz = ruzgar(x, r, 2.4 if tip == 'o' else 2.6)
            if not any(-4 * b * m < ex < W + 4 * b * m and ey - 4.5 * b * m < H for m, (ex, ey) in ((sh.matris(Dq, z)[0], sh.ekran(Dq, x, y, z)) for z in zs)): continue
            if Dq != kD: kat, kD = sh.katman(Dq), Dq
            if tip == 'o': sh.obekler.append((Dq, x, y, b))
            if tip != 'c': q = bitki_yaz(sh, tip=tip, D=Dq, tur=tur, s=b, sd=sd, sc=sc, ta=None, x=x, y=y, d=d, flip=ayna, k=True); x, y, d, ayna = q['x'], q['y'], q['d'], q['flip']
            else:
                q = ot_yaz(sh, D=Dq, s=b, sd=sd, sc=sc, x=x, y=y, flip=ayna, k=True); x, y = q['x'], q['y']
                if q['yok']: continue
            kat.ekle(egilen({'o': lambda: sp_obek_k(tur, b, d, sd), 't': lambda: sp_tek_k(tur, b, sd), 'c': lambda: sp_ot_k(b, sd)}[tip](), x, y, ruz, sc=sc, flip=ayna))
# son kadrajın alt kenarı: kapının iki yanında karşılıklı öbekler, ortası sakin (ekran x, dip y, D, baş boyu, tür, biçim, tohum, ayna)
SON_TARH = [(58, 1792, 986, 37, 'lale', 0, 0, 0), (300, 1786, 986, 37, 'beyaz_gul', 3, 1, 0), (540, 1794, 986, 35, 'karanfil', 2, 0, 0), (782, 1787, 986, 37, 'beyaz_gul', 3, 2, 1), (1024, 1792, 986, 37, 'lale', 0, 1, 1),
            (178, 1898, 971, 46, 'karanfil', 0, 1, 0, (2, 1, 15)), (420, 1902, 971, 45, 'lale', 1, 0, 1), (662, 1902, 971, 45, 'lale', 1, 2, 0), (904, 1898, 971, 46, 'karanfil', 0, 2, 1, (2, 0, -15)),
            (8, 2030, 956, 57, 'beyaz_gul', 0, 0, 0), (1074, 2030, 956, 57, 'beyaz_gul', 0, 2, 1)]
# başlangıç kadrajında arkadan öne: (ekran y, D, baş boyu, öbek arası)
TARH_SATIR = [(1432, 986, 21, 140), (1478, 972, 26, 170), (1545, 955, 32, 205), (1640, 935, 40, 250), (1775, 912, 50, 310), (1955, 886, 62, 385)]
def son_kam(t):
    """11. sahnenin kamerası: kapı açılırken tek uzun, yumuşak yaklaşma; geçiş başladığında hâlâ oturuyor"""
    u = yolculuk_u(t, 80.50, 83.60, 1.05, 1.9)       # yana kayış daha erken biter: adam kadrajdan bekletmeden çıkar, kapı geçişten önce ortaya oturur
    return lerp(1590.6, 1700, yolculuk_u(t, 80.50, 83.00, 0.9, 1.5)), lerp(848, 844, u), 1.41 * (2.433 / 1.41) ** u * (1 + 0.006 * (t - 78.9))      # sonda taç kapının dış çizgisi kadrajın dışında, köşe gülçeleri bütün
def kapi_tarhi(sh, seed=48):
    """kapının önündeki tarh: 10. ve 11. sahne aynı yeri gördüğünden çiçekler ikisinde de aynıdır; yerleri 11. sahnenin kadrajlarından ölçülür"""
    T = Tarh(Sahne(78.9, 83.5, son_kam), seed, (79.0, 81.6, 83.2)); T.elle(83.3, SON_TARH); T.serp(79.0, TARH_SATIR); T.aralar(79.0, TARH_SATIR, son=83.3); T.dik(sh); return T
