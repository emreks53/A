# ogeler.py — Delâil dünyasının öğeleri (gök, bulut, selvi, çiçekler, Ravza, kapı, duvar, su, çimen…)
import math, numpy as np, skia
from stil import *

# ---------------------------------------------------------------- gök
def firca_izi(k, cx, cy, L, w, a, c, alfa, eg=0.0, incel=0.0, yon=1):
    """küt fırça izi: hafif eğik basılmış, köşeleri yumuşak baş; kalkarken incelen kuyruk (hap biçimi okunmaz). incel: incelmenin erken başlama payı (0–1)"""
    r = k.rng; f1, f2 = r.uniform(0, 6.28, 2); e = r.uniform(-0.30, 0.30) * w / L
    t = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, 34)); b0 = min(0.25, 0.32 * w / L); k0 = 0.42 + 0.26 * (1 - incel)
    p = np.where(t < b0, np.clip(1 - np.clip((b0 - t) / b0, 0, 1) ** 3, 0, 1) ** (1 / 3), 1.0) * np.where(t > k0, np.clip(1 - (np.maximum(0, t - k0) / (1 - k0)) ** 2.4, 0, 1) ** 0.85, 1.0)
    p = p * (0.93 + 0.05 * np.sin(t * 7 + f1) + 0.03 * np.sin(t * 15 + f2)) * w / 2
    v = eg * L * (0.25 - (t - 0.5) ** 2); ca, sa = math.cos(a), math.sin(a); ken = []
    for s_ in (1, -1):
        u = (t - 0.5 + s_ * e * (1 - t)) * L * yon; X = cx + ca * u - sa * v; Y = cy + sa * u + ca * v
        ken.append([skia.Point(float(x - sa * q * s_), float(y + ca * q * s_)) for x, y, q in zip(X, Y, p)])
    P = skia.Path(); P.addPoly(ken[0] + ken[1][::-1], True); k.c.drawPath(P, skia.Paint(AntiAlias=True, Color=col(tuple(c[:3]) + (int(255 * alfa),))))

GOK_KOYU2, GOK_ACIK2 = '#4F87C9', '#A0C8EF'
def _gok_acisi(x, y):
    """rüzgârın akışı: vuruşlar göğün her yerinde aynı eğimde değil, geniş ve yumuşak bir dalgayla yön değiştirir (örnekte −0,17 ile −0,33 rad)"""
    return -0.25 + 0.075 * math.sin(x * 0.0023 + 1.1) + 0.035 * math.sin(y * 0.0046 + x * 0.0013)
def _gok_vuruslari(k, x0, y0, x1, y1, n, w, L, sapma, alfa, en_az=0.0, koyu=0.95):
    r = k.rng; b = C('gok'); K_, A_ = C(GOK_KOYU2), C(GOK_ACIK2); izler = []
    for _ in range(n):
        cx, cy = r.uniform(x0 - 60, x1 + 60), r.uniform(y0 - 20, y1 + 20)
        g = 0.10 * math.sin(cx * 0.0052 + cy * 0.0125) + 0.07 * math.sin(cx * 0.011 - cy * 0.021 + 1.3)
        s = float(np.clip(g + r.normal(0, sapma), -koyu, 0.95)); s = math.copysign(max(abs(s), en_az), s)
        izler.append((r.random() - 0.55 * max(0.0, abs(s) - 0.45), cx, cy, r.uniform(*L), r.uniform(*w), _gok_acisi(cx, cy) + float(np.clip(r.normal(0, 0.04), -0.08, 0.08)), s, r.uniform(*alfa), r.normal(0, 0.10), r.uniform(0, 1), 1 if r.random() < 0.72 else -1))
    for _, cx, cy, Lh, wh, a, s, al, eg, ic, yn in sorted(izler):
        firca_izi(k, cx, cy, Lh, wh, a, karis(b, A_ if s > 0 else K_, abs(s)), al, eg=eg, incel=ic, yon=yn)
def gok(k, x0, y0, x1, y1, renk='gok', w=(13, 25), L=(105, 245), sapma=0.46, yog=3.0, alfa=(0.48, 0.84)):
    """örnek görseldeki gök: küt başlı, kuyruğu incelen, örtüşen çapraz vuruşlar; koyusu griye değil derin maviye, açığı uçuk maviye kayar.
    En koyu ve en açık vuruşlar önce atılır, üstlerine binen orta tonlar onları böler: gökte tek başına duran leke kalmaz"""
    k.doldur(yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), renk)
    _gok_vuruslari(k, x0, y0, x1, y1, int((x1 - x0) * (y1 - y0) / ((sum(w) / 2) * (sum(L) / 2)) * yog), w, L, sapma, alfa)
def gok_ust(k, x0, y0, x1, y1, w=(13, 25), L=(105, 245), yog=0.58, alfa=(0.40, 0.66)):
    """göğün üst katı: seyrek, saydam vuruşlar; alttakinden hızlı akar, hava katman katman hareket eder"""
    _gok_vuruslari(k, x0, y0, x1, y1, int((x1 - x0) * (y1 - y0) / ((sum(w) / 2) * (sum(L) / 2)) * yog), w, L, 0.55, alfa, en_az=0.35, koyu=0.58)      # seyrek katta tek başına duran koyu vuruş çizik gibi okunurdu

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
        out = 0.34 + 0.66 * np.minimum(a, b) ** 0.7
        mid = np.sin(np.pi * np.clip((idx - ns) / n, 0, 1)) ** 1.3
        return out * (0.60 + 0.66 * mid)
    sp = serit(cl, t, w_fn=wfn)
    # (örnekteki küçük orta kıvrım bilerek yok: telefonda harf gibi okunabiliyordu)
    if sp is not None:
        k.beyaz_boya(sp, 'yatay', vurus_w=max(2, t * 0.3))
        golge = serit([(px, py + t * 0.40) for px, py in cl], t * 0.72, w_fn=lambda tt: wfn(tt))      # kurdelenin alt yüzü: serin gri-mavi, yumuşak
        k.c.save(); k.c.clipPath(sp, skia.ClipOp.kIntersect, True)
        k.c.drawPath(golge, skia.Paint(AntiAlias=True, Color=skia.Color(150, 174, 208, 120), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, t * 0.13)))
        k.c.restore()
        k.altin(sp, w=max(0.9, t * 0.075))
        ic = cl[ns + int(n * 0.14): ns + int(n * 0.86)]                                             # kurdelenin sırtında ince iç çizgi (tezhip)
        k.altin(yumusak_yol([(px, py - t * 0.26 * math.sin(math.pi * (0.14 + 0.72 * i / (len(ic) - 1))) ** 1.2) for i, (px, py) in enumerate(ic)], False), w=max(0.6, t * 0.04))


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
YAP_KOYU, YAP_ORTA, YAP_ACIK, YAP_KONTUR = '#1F5C3A', '#2E7A4A', '#6DB37C', '#173F2A'

def _egri(p0, p1, p2, n=12):
    return [((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * p1[1] + u * u * p2[1]) for u in np.linspace(0, 1, n)]

def yaprak(k, x, y, L, a, w, bukum=0.32, koyu=YAP_KOYU, orta=YAP_ORTA, acik=YAP_ACIK, kontur=True):
    """badem biçimli geniş yaprak: (x,y) dibi, a yönünde uzar, ucu yukarı kıvrılır; iki yarısı iki tonda (ışık alan yarı üstte),
    ince açık damar ve koyu kontur"""
    dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    if ny > 0: nx, ny = -nx, -ny                                  # normal hep yukarı bakar
    ort = (x + dx * L * 0.5 - nx * L * bukum * 0.55, y + dy * L * 0.5 - ny * L * bukum * 0.55)
    c = np.array(_egri((x, y), ort, (x + dx * L, y + dy * L), 15)); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    n = np.stack([-d[:, 1], d[:, 0]], 1); n[n[:, 1] > 0] *= -1
    t = np.linspace(0, 1, 15); g = w / 2 * (np.sin(np.pi * t ** 0.82) ** 0.85); g[0] = w * 0.06; g[-1] = 0.0
    ust, alt = c + n * g[:, None], c - n * g[:, None]; P = lambda q: list(map(tuple, q))
    tum = yumusak_yol(P(ust) + P(alt[::-1][1:]), True, 0.5); k.doldur(tum, orta)
    k.c.save(); k.c.clipPath(tum, skia.ClipOp.kIntersect, True)
    k.c.drawPath(yumusak_yol(P(c) + P(alt[::-1][1:]), True, 0.5), skia.Paint(AntiAlias=True, Color=col(C(koyu))))
    r = k.rng
    if w * k.res > 9:                                             # yaprak boyunca birkaç ince fırça izi (küçük çizimde görünmez)
        for _ in range(4):
            o = r.uniform(-0.75, 0.75); i0, i1 = int(r.integers(1, 6)), int(r.integers(8, 14))
            cc = ton(C(orta if o > 0 else koyu), r.uniform(-0.10, 0.16))
            k.c.drawPath(yol(P((c + n * (g * o)[:, None])[i0:i1]), False), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                         StrokeWidth=max(0.5, w * 0.10), StrokeCap=skia.Paint.kRound_Cap, Color=col(cc[:3] + (150,))))
    k.c.restore()
    k.cizgi(yol(P(c[:13]), False), C(acik)[:3] + (190,), w=max(0.45, w * 0.055))
    if kontur: k.cizgi(tum, C(YAP_KONTUR)[:3] + (150,), w=max(0.4, w * 0.045))

def _sap(k, x, y, h, w, egim=0.0):
    """hafif kıvrık, bir yanı ışıklı sap; döner: ucu"""
    f = lambda u: (x + math.sin(egim) * h * u + 0.02 * h * math.sin(u * 3.1), y - math.cos(egim) * h * u)
    us = np.linspace(0, 1, 9); inc = lambda t: 1.0 - 0.18 * t
    k.doldur(serit([f(u) for u in us], w, w_fn=inc), YAP_ORTA)
    k.c.drawPath(serit([(f(u)[0] - w * 0.22, f(u)[1]) for u in us], w * 0.34, w_fn=inc), skia.Paint(AntiAlias=True, Color=col(C(YAP_ACIK)[:3] + (150,))))
    return f(1.0)

def cift_yaprak(k, x, y, s, r, boy=1.06, en=0.42, yuk=0.12):
    """dipten iki yana açılan geniş yaprak çifti"""
    for sg in (-1, 1):
        yaprak(k, x, y - s * yuk * (1.0 if sg < 0 else 1.25), s * boy * (1 + r.normal(0, 0.04)), -math.pi / 2 + sg * (0.98 + r.normal(0, 0.05)), s * en)

def lale(k, x, y, s, egim=0.0, seed=0, sapli=True, sap=0.98):
    """(x,y) sap dibi; s: çiçek başının boyu. Üç yapraklı lale: soldan sağa hacim, damarlar, ince koyu kontur"""
    r = np.random.default_rng(seed)
    if sapli:
        cift_yaprak(k, x, y, s, r); tx, ty = _sap(k, x, y, s * sap, s * 0.105, egim)
    else: tx, ty = x, y
    c, sn = math.cos(egim), math.sin(egim)
    R = lambda px, py: (tx + (px * c - py * sn) * s, ty + (px * sn + py * c) * s)
    g = skia.Path(); g.moveTo(*R(0, 0.06))
    for sg in (-1,):
        g.cubicTo(*R(-0.30, 0.05), *R(-0.45, -0.20), *R(-0.43, -0.52)); g.cubicTo(*R(-0.42, -0.72), *R(-0.41, -0.86), *R(-0.38, -1.02))
        g.cubicTo(*R(-0.27, -0.95), *R(-0.20, -0.86), *R(-0.155, -0.76)); g.cubicTo(*R(-0.11, -0.90), *R(-0.05, -1.02), *R(0.0, -1.12))
        g.cubicTo(*R(0.05, -1.02), *R(0.11, -0.90), *R(0.155, -0.76)); g.cubicTo(*R(0.20, -0.86), *R(0.27, -0.95), *R(0.38, -1.02))
        g.cubicTo(*R(0.41, -0.86), *R(0.42, -0.72), *R(0.43, -0.52)); g.cubicTo(*R(0.45, -0.20), *R(0.30, 0.05), *R(0, 0.06))
    g.close()
    k.boya(g, 'kirmizi', mod='dikey', vurus_w=max(1.0, s * 0.075), sapma=0.055, yogunluk=2.0, uzunluk=(3, 6), koyu='#A9352D', acik='#DB6355', seyrek=0.10)
    k.golgele(g, R(-0.45, 0), R(0.45, 0), [(110, 20, 22, 105), (110, 20, 22, 0), (255, 190, 170, 60)], [0, 0.45, 1])
    for sg in (-1, 1):
        q = skia.Path(); q.moveTo(*R(sg * 0.155, -0.76)); q.cubicTo(*R(sg * 0.25, -0.50), *R(sg * 0.24, -0.18), *R(sg * 0.05, 0.03))
        k.cizgi(q, (122, 28, 26, 215), w=max(0.55, s * 0.032))
        if s * k.res > 34:
            q = skia.Path(); q.moveTo(*R(sg * 0.335, -0.84)); q.cubicTo(*R(sg * 0.36, -0.55), *R(sg * 0.33, -0.25), *R(sg * 0.20, -0.06))
            k.cizgi(q, (122, 28, 26, 120), w=max(0.4, s * 0.02))
    k.cizgi(yol([R(0, -0.94), R(0, -0.18)], False), (240, 160, 140, 150), w=max(0.4, s * 0.024))
    k.cizgi(g, (110, 24, 24, 235), w=max(0.6, s * 0.034))

def karanfil(k, x, y, s, egim=0.0, seed=0, sapli=True, sap=0.86):
    """yelpaze taçlı, tırtıklı kenarlı karanfil; altında kadeh ve iki çanak yaprağı"""
    r = np.random.default_rng(seed)
    if sapli:
        cift_yaprak(k, x, y, s, r); tx, ty = _sap(k, x, y, s * sap, s * 0.10, egim)
    else: tx, ty = x, y
    c, sn = math.cos(egim), math.sin(egim)
    R = lambda px, py: (tx + (px * c - py * sn) * s, ty + (px * sn + py * c) * s)
    for sg in (-1, 1): yaprak(k, *R(0, -0.02), s * 0.50, egim - math.pi / 2 + sg * 0.95, s * 0.24, bukum=0.45)
    N = 10; ky = -0.40; a0, a1 = math.pi + 0.10, 2 * math.pi - 0.10
    p = skia.Path(); p.moveTo(*R(-0.13, -0.36))
    for i in range(2 * N + 1):
        a = a0 + (a1 - a0) * i / (2 * N); rr = 0.66 if i % 2 else 0.575
        p.lineTo(*R(math.cos(a) * rr, ky + math.sin(a) * rr * 0.80))
    p.lineTo(*R(0.13, -0.36)); p.close()
    k.boya(p, 'pembe', mod='dikey', vurus_w=max(1.0, s * 0.07), sapma=0.05, yogunluk=1.8, uzunluk=(2, 4), koyu='#D88A93', acik='#F3C6CB', seyrek=0.12)
    k.c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(*R(0, -0.36)), s * 0.55, [col((190, 60, 80, 150)), col((190, 60, 80, 0))])))
    for i in range(1, N):                                         # yelpaze katları
        a = a0 + (a1 - a0) * i / N
        k.cizgi(yol([R(math.cos(a) * 0.06, ky + math.sin(a) * 0.05), R(math.cos(a) * 0.56, ky + math.sin(a) * 0.45)], False),
                (255, 236, 236, 170) if i % 2 else (184, 84, 98, 170), w=max(0.4, s * 0.022))
    k.cizgi(p, (160, 70, 84, 225), w=max(0.5, s * 0.028))
    kal = yumusak_yol([R(-0.085, 0.02), R(-0.17, -0.24), R(-0.18, -0.42), R(0, -0.385), R(0.18, -0.42), R(0.17, -0.24), R(0.085, 0.02)], True, 0.35)
    k.doldur(kal, YAP_ORTA); k.cizgi(kal, C(YAP_KONTUR)[:3] + (170,), w=max(0.4, s * 0.022))
    k.cizgi(yol([R(-0.05, -0.03), R(-0.08, -0.33)], False), C(YAP_ACIK)[:3] + (170,), w=max(0.4, s * 0.025))

def _tac(cx, cy, R0, n, faz, basik=0.94, girinti=0.80, dal=8):
    """n yuvarlak yapraklı taç çevresi: yaprak sırtları ve aralarındaki girintiler"""
    pts = []
    for i in range(n * dal):
        a = 2 * math.pi * i / (n * dal) + faz; rr = R0 * (girinti + (1 - girinti) * math.sin(math.pi * (i % dal) / dal) ** 0.55)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * basik))
    return pts

GUL_RENK = {      # (yarıçap, yaprak sayısı, renk, çizgi) halkaları; gölge, orta, sarmal
    'beyaz': ([(0.60, 6, '#FBF9F4', (178, 120, 128, 210)), (0.42, 5, '#FDFBF8', (186, 118, 128, 200)), (0.265, 5, '#F7DCDD', (190, 96, 108, 210))], (208, 120, 132), (226, 150, 158), '#C0394A'),
    'gul': ([(0.60, 6, '#EE9FAC', (146, 38, 62, 225)), (0.43, 5, '#E67F92', (146, 36, 60, 220)), (0.27, 5, '#CF4F68', (122, 24, 46, 225))], (170, 44, 70), (190, 50, 78), '#7E1A32'),
}
def gul_halka(k, cx, cy, s, j, faz, renk='gul'):
    """katmerli başın j. halkası (0 dış … 2 iç): kenarı ince çizgili, dibe doğru koyulaşan yapraklar"""
    halka, gol, dip, sar = GUL_RENK[renk]; koyuluk = 1.0 if renk == 'gul' else 0.68; rad, n, rn, kn = halka[j]
    ince = s * k.res < 30                                         # küçük çizimde yaprak ayrımları lekeye dönüşür: yalnız halkalar kalır
    fz = faz + j * math.pi / n * 1.07; p = yumusak_yol(_tac(cx, cy, s * rad, n, fz), True, 0.9)
    k.boya(p, rn, mod='yatay', vurus_w=max(1, s * 0.07), sapma=0.035 if renk == 'gul' else 0.012, yogunluk=1.4, uzunluk=(2, 4))
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    k.c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(cx, cy + s * 0.03), s * rad,
                 [col(gol + (int(165 * koyuluk),)), col(gol + (int(88 * koyuluk),)), col(gol + (0,))], [0.35, 0.68, 0.97])))
    if not ince or j == 0:
        for i in range(n):                                        # yaprak ayrımları: girintiden içe kıvrılan ince çizgi
            a = fz + 2 * math.pi * i / n; Q = lambda da, f: (cx + math.cos(a + da) * s * rad * f, cy + math.sin(a + da) * s * rad * f * 0.94)
            q = skia.Path(); q.moveTo(*Q(0, 0.82)); q.quadTo(*Q(0.10, 0.66), *Q(0.42, 0.52))
            k.c.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(0.45, s * 0.022), StrokeCap=skia.Paint.kRound_Cap, Color=col(kn)))
    k.c.restore()
    k.cizgi(p, kn, w=max(0.5, s * 0.024))

def gul_ozu(k, cx, cy, s, faz, renk='gul'):
    """başın ortası: koyu göz ve içe dönen sarmal"""
    _, _, dip, sar = GUL_RENK[renk]
    k.doldur(yumusak_yol([(cx + math.cos(a) * s * 0.135, cy + math.sin(a) * s * 0.125) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], True), dip + (255,))
    sp = skia.Path()
    for i in range(34):
        a = i / 33 * 2.7 * math.pi + faz; rr = s * 0.115 * (1 - i / 38); q = (cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.9)
        sp.moveTo(*q) if i == 0 else sp.lineTo(*q)
    k.cizgi(sp, sar, w=max(0.55, s * 0.034))

def gul_basi(k, cx, cy, s, seed=0, renk='gul'):
    """katmerli gül başı (cx,cy merkez): dış 6, orta 5, iç 5 yaprak; ortada sarmal"""
    faz = np.random.default_rng(seed).uniform(0, 1.0)
    for j in range(3): gul_halka(k, cx, cy, s, j, faz, renk)
    gul_ozu(k, cx, cy, s, faz, renk)

def canak_yapragi(k, x, y, s, sg):
    """başın altından görünen çanak yaprağı; (x, y) dibi, sg yönüne aşağı kıvrılır"""
    yaprak(k, x, y, s * 0.52, math.pi / 2 - sg * 1.02, s * 0.22, bukum=-0.2)

def gul_dali(k, x, y, s, seed=0, sap=0.95, egim=0.0):
    """gülün sapı, yaprak çifti ve başın altından görünen iki çanak yaprağı; döner: baş merkezi"""
    r = np.random.default_rng(seed); cift_yaprak(k, x, y, s, r, 1.02)
    tx, ty = _sap(k, x, y, s * sap, s * 0.10, egim); cx, cy = tx, ty - s * 0.45
    for sg in (-1, 1): canak_yapragi(k, cx, cy + s * 0.34, s, sg)
    return cx, cy

def beyaz_gul(k, x, y, s, egim=0.0, seed=0, sapli=True, sap=0.95):
    cx, cy = gul_dali(k, x, y, s, seed, sap, egim) if sapli else (x, y - s * 0.45)
    gul_basi(k, cx, cy, s, seed, 'beyaz')

def gul(k, x, y, s, egim=0.0, seed=0, sapli=True, sap=0.95):
    """salavat gülü (pembe). sapsızsa baş merkezi (x, y - 0.45 s)"""
    cx, cy = gul_dali(k, x, y, s, seed, sap, egim) if sapli else (x, y - s * 0.45)
    gul_basi(k, cx, cy, s, seed, 'gul')

def cimen_obegi(k, x, y, s, seed=0, renkler=('#2C6E45', '#3C8455', '#6FAF74')):
    """alçak ot kümesi: dipten yelpaze açılan 5–7 kıvrık ince yaprak (örnekteki gibi)"""
    r = np.random.default_rng(seed); n = int(r.integers(5, 8))
    for i in range(n):
        u = -1 + 2 * i / (n - 1); L = s * (1.0 - 0.38 * abs(u)) * r.uniform(0.88, 1.08)
        p = serit(_egri((x + u * s * 0.16, y), (x + u * s * 0.20, y - L * 0.72), (x + u * s * 0.62, y - L), 8), s * 0.095, w_fn=lambda t: (1 - t) ** 0.75 + 0.02)
        k.doldur(p, ton(C(renkler[int(r.integers(0, len(renkler)))]), r.normal(0, 0.05)))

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
    kn = (112, 82, 28, 150); kw = max(0.5, s * 0.012)
    def koy(p):
        k.altin(p, dolgu=True); k.cizgi(p, kn, w=kw)
    koy(yol([(x - s * 0.026, y), (x + s * 0.026, y), (x + s * 0.02, y - s * 0.64), (x - s * 0.02, y - s * 0.64)]))
    for yy, rr in [(y - s * 0.17, 0.098), (y - s * 0.355, 0.078), (y - s * 0.50, 0.056)]:
        q = skia.Path(); q.addOval(skia.Rect(x - s * rr, yy - s * rr, x + s * rr, yy + s * rr)); koy(q)
    o = skia.Path(); o.addCircle(x, y - s * 0.78, s * 0.17)
    i_ = skia.Path(); i_.addCircle(x, y - s * 0.86, s * 0.14)
    hil = skia.Op(o, i_, skia.PathOp.kDifference_PathOp)
    if hil is not None: koy(hil)
    q = skia.Path(); q.addOval(skia.Rect(x - s * 0.17, y - s * 0.055, x + s * 0.17, y + s * 0.05)); koy(q)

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
def ic_golge(k, p, dx, dy, sig, renk):
    """oyuğun kenarından içine düşen yumuşak gölge: ışık sağ üstten gelir, (dx, dy) sola ve aşağıya kayar"""
    b = p.computeTightBounds(); q = skia.Path(); q.addRect(b.makeOutset(80, 80)); o_ = skia.Path(p); o_.offset(dx, dy); q.addPath(o_); q.setFillType(skia.PathFillType.kEvenOdd)
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    k.c.drawPath(q, skia.Paint(AntiAlias=True, Color=col(renk), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sig))); k.c.restore()
def alt_golge(k, x0, x1, y, h, renk):
    """çıkıntının (korniş, bant, konsol) altına düşen, aşağı doğru sönen dar gölge"""
    k.golgele(yol([(x0, y), (x1, y), (x1, y + h), (x0, y + h)]), (0, y), (0, y + h), [tuple(renk[:3]) + (renk[3],), tuple(renk[:3]) + (int(renk[3] * 0.36),), tuple(renk[:3]) + (0,)], [0, 0.42, 1])

def kubbe(k, cx, by, r, h, seed=0):
    p = skia.Path(); p.moveTo(cx - r, by)
    p.cubicTo(cx - r * 1.02, by - h * 0.62, cx - r * 0.5, by - h * 0.98, cx, by - h)
    p.cubicTo(cx + r * 0.5, by - h * 0.98, cx + r * 1.02, by - h * 0.62, cx + r, by)
    p.close()
    prof = lambda v: math.sqrt(max(0.0, 1 - min(1.0, max(0.0, v)) ** 2.2))      # yükseklik v'de yarıçap
    q_ = k.rng; k.doldur(p, 'yesil'); k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    for _ in range(620):                                          # meridyen boyunca geniş, küt uçlu vuruşlar; ışık sağ omuzda
        u = q_.uniform(-1, 1); th = math.asin(u); v0 = q_.uniform(-0.10, 0.95); dv = q_.uniform(0.16, 0.42)
        pts = [(cx + r * math.sin(th) * prof(v), by - h * v) for v in np.linspace(v0, v0 + dv, 8)]
        sp = serit(pts, r * 0.085 * q_.uniform(0.6, 1.15) * (0.35 + 0.65 * math.cos(th)), w_fn=KUT_UC)
        c = ton(C('yesil'), isik_tonu(u, 0.50) + 0.05 + q_.normal(0, 0.055))
        if q_.random() < 0.10: c = karis(c, C('#46C07A'), 0.45)
        if sp is not None: k.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(c[:3] + (int(255 * q_.uniform(0.45, 0.85)),))))
    k.c.restore()
    k.golgele(p, (0, by), (0, by - h * 0.17), [(6, 58, 32, 118), (6, 58, 32, 40), (6, 58, 32, 0)], [0, 0.40, 1])      # kubbe eteği içeri döner: kasnağa oturduğu yer koyulaşır
    N = 13                                                        # kaburgalar
    for i in range(1, N):
        th = math.asin(-1 + 2 * i / N); q = skia.Path()
        for j in range(40):
            v = j / 39; xy = (cx + r * math.sin(th) * prof(v), by - h * v)
            q.moveTo(*xy) if j == 0 else q.lineTo(*xy)
        k.altin(q, w=max(0.5, r * 0.009))
    k.altin(p, w=max(0.8, r * 0.015))
    alem(k, cx, by - h + r * 0.02, r * 0.55)

def kasnak(k, cx, by, w, h, pencere_n=13, seed=0):
    p = yol([(cx - w / 2, by), (cx + w / 2, by), (cx + w / 2, by - h), (cx - w / 2, by - h)])
    k.guas(p, 'yesil', 'dikey', w=max(2, h * 0.13), isik=(cx - w * 0.5, cx + w * 0.5), koyu='yesil_koyu', acik='#46C07A', boy=(3, 7), kars=0.50)
    k.golgele(p, (0, by), (0, by - h * 0.24), [(6, 52, 30, 112), (6, 52, 30, 0)])                                        # alttaki basamağa oturduğu yer
    alt_golge(k, cx - w / 2, cx + w / 2, by - h + h * 0.085, h * 0.17, (6, 52, 30, 74))                              # kornişin altı
    for i in range(pencere_n):                                    # silindirin çevresinde eşit aralı pencereler: kenara doğru daralır ve sıklaşır
        th = math.radians(76) * (-1 + 2 * (i + 0.5) / pencere_n) * pencere_n / (pencere_n - 1) * 0.98
        x = cx + 0.482 * w * math.sin(th); en = w / pencere_n * 0.56 * max(0.36, math.cos(th) ** 0.85)
        kemer_pencere(k, x, by - h * 0.16, en, h * 0.60, cerceve=None)
    k.altin(p, w=max(0.6, h * 0.02))
    for i in range(int(w / (h * 0.12))):                          # kornişte küçük altın noktalar
        x = cx - w / 2 + (i + 0.5) * h * 0.12
        k.altin(yumusak_yol([(x + math.cos(a) * h * 0.018, by - h + h * 0.05 + math.sin(a) * h * 0.018) for a in np.linspace(0, 6.28, 6, endpoint=False)]), dolgu=True)

def kaide(k, x0, x1, by, h, pencere=3, seed=0):
    p = yol([(x0, by), (x1, by), (x1, by - h), (x0, by - h)])
    k.beyaz_boya(p, 'yatay', vurus_w=max(2, h * 0.06), golge=(x0, x1))
    for xx in (x0, x1):                              # yan kenarlarda ince altın: beyaz kaide, arkasındaki beyaz minareden ayrılır
        k.altin(yol([(xx, by), (xx, by - h)], False), w=max(0.7, h * 0.013))
    alt_golge(k, x0, x1, by - h, h * 0.20, (112, 112, 128, 104))                                                      # kırmızı kornişin altı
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
    for yy, ww in ((y1, w), (y2, w2)): alt_golge(k, x - ww / 2, x + ww / 2, yy + w * 0.29, w * 0.62, (104, 108, 126, 128))      # şerefelerin gövdeye düşen gölgesi
    alt_golge(k, x - w3 / 2, x + w3 / 2, ky, w * 0.26, (104, 108, 126, 96))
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
def duz_boya(k, p, renk, koyu, acik, w=(10, 20), L=(110, 280), guc=1.1, dalga=0.05, yog=2.8, alfa=(0.38, 0.72)):
    """geniş düzlük (çimen, su): uzun, yakın tonlu, küt başlı yatay vuruşlar. En koyu ve en açıklar önce atılır, üstlerine binen orta tonlar
    onları böler: mana bandında çizik ya da leke gibi tek başına duran vuruş kalmaz"""
    r = k.rng; b, K_, A_ = C(renk), C(koyu), C(acik); s_ = p.computeTightBounds(); x0, y0, x1, y1 = s_.left(), s_.top(), s_.right(), s_.bottom(); k.doldur(p, renk); izler = []
    for _ in range(int((x1 - x0) * (y1 - y0) / ((sum(w) / 2) * (sum(L) / 2)) * yog)):
        cx, cy = r.uniform(x0 - 70, x1 + 70), r.uniform(y0 - 6, y1 + 6); g = 0.14 * math.sin(cy * 0.021 + 1.4 * math.sin(cx * 0.0031)) + 0.08 * math.sin(cx * 0.0057 - cy * 0.013)
        s = float(np.clip(g + r.normal(0, 0.36), -0.85, 0.85)) * guc
        izler.append((r.random() - 0.7 * max(0.0, abs(s) - 0.35), cx, cy, r.uniform(*L), r.uniform(*w), dalga * math.sin(cx * 0.004 + cy * 0.006) + r.normal(0, 0.028),
                      s, r.uniform(*alfa), r.normal(0, 0.05), r.uniform(0, 1), 1 if r.random() < 0.6 else -1))
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    for _, cx, cy, Lh, wh, a, s, al, eg, ic, yn in sorted(izler): firca_izi(k, cx, cy, Lh, wh, a, karis(b, A_ if s > 0 else K_, abs(s)), al, eg=eg, incel=ic, yon=yn)
    k.c.restore()
def cimen_zemin(k, x0, y0, x1, y1, renk='cimen', seed=0): duz_boya(k, yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), renk, '#437F4F', '#5E9C64')
def su_boya(k, p): duz_boya(k, p, 'su', '#37748A', '#5897AB', w=(9, 17), L=(90, 230), guc=1.15, dalga=0.035)

def acik_zemin(k, x0, y0, x1, y1, renk='yer'):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    k.boya(p, renk, mod='yatay', vurus_w=14, sapma=0.04, yogunluk=2.0, uzunluk=(4, 9), acik='#EEF0DA', koyu='#D3D9B3', seyrek=0.1)
BAHCE_ZEMIN = ('#D3DAB2', '#E7ECCD', '#BCC79A')      # tarh zemini: orta, açık, koyu (bütün sahnelerde aynı)
def bahce_zemini(k, x0, y0, x1, y1, renk=BAHCE_ZEMIN[0]):
    """tarhların arasındaki uçuk adaçayı zemin: örnekteki gibi yatay, küt, tona ton vuruşlar (tek başına duran açık leke yok)"""
    r = k.rng; b = C(renk); k.doldur(yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), renk)
    k.c.save(); k.c.clipRect(skia.Rect(x0, y0, x1, y1))
    for _ in range(int((x1 - x0) * (y1 - y0) / (17 * 190) * 2.6)):
        s = float(np.clip(r.normal(0, 0.42), -0.9, 0.9)); c = karis(b, C(BAHCE_ZEMIN[1 if s > 0 else 2]), abs(s))
        firca_izi(k, r.uniform(x0 - 60, x1 + 60), r.uniform(y0 - 6, y1 + 6), r.uniform(110, 280), r.uniform(11, 23), r.normal(0, 0.030), c, r.uniform(0.40, 0.75), eg=r.normal(0, 0.05), incel=r.uniform(0, 0.6))
    k.c.restore()


def havuz(k, x0, y0, x1, y1, seed=0):
    p = yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    su_boya(k, p)
    k.doldur(yol([(x0 - 6, y0 - 8), (x1 + 6, y0 - 8), (x1 + 6, y0), (x0 - 6, y0)]), 'tas')
    k.altin(yol([(x0 - 6, y0 - 8), (x1 + 6, y0 - 8)], False), w=1.0)
    k.altin(yol([(x0 - 6, y0), (x1 + 6, y0)], False), w=0.8)
