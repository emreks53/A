# cizim_oda.py — 3. sahne: Mushaf odasının çizimleri (pencere, kalem işi panolar, çini, rahle ve Mushaf, vazolar, halı)
import math, numpy as np, skia, cv2
from dunya import *
from ogeler import _egri, _tac

EKS = 540.0                                         # odanın bakışım ekseni: pencere, Mushaf ve halının göbeği aynı eksende
PB, PW, PH = 622.0, 320.0, 412.0                    # pencere açıklığı: denizlik, en, boy
BANT0, BANT1 = 660.0, 674.0                         # çininin üstündeki kırmızı kuşak
PANO_X = (206.0, 874.0)                             # iki yandaki pano ekseni; vazolar ve çini kafesi de bu eksene oturur
EGIM = 0.28                                         # yukarıdan bakış: yatay yüzlerin görünen derinliği, gerçek derinliğin bu kadarı (kapak, tabla, vazo ağzı hep aynı)
KAPAK_G, KAPAK_B, KAPAK_K = 292.0, 400.0, 34.0      # Mushaf: en, boy, kalınlık
RT = BANT1 + 28 + KAPAK_B * EGIM + KAPAK_K + 10     # tablanın ön kenarı: Mushaf ile kırmızı kuşak arasında 28 px çini kalır
TD, RA = 473 * EGIM, 1004.0                         # tablanın görünen derinliği, rahlenin ayak ucu
HY0 = RA - TD - 6                                   # duvar dibi: rahle duvardan bir adım önde, bütün ayağıyla halının üstünde

def ciftyap(k, x, y, a, L, w):
    """altın yaprak: sağa bakanın bükümü sola bakanın tam aynası, dik duranınki yok (eksendeki çiftler birbirinin eşi olur)"""
    bk = 0.10 * (round(math.cos(a), 6) > 0) - 0.10 * (round(math.cos(a), 6) < 0); c, n = math.cos(a), math.sin(a); q = [(u * L, bk * L * math.sin(math.pi * u)) for u in np.linspace(0, 1, 8)]
    k.altin(serit([(x + px * c - py * n, y + px * n + py * c) for px, py in q], w, w_fn=lambda t: np.sin(np.pi * np.clip(t ** 0.8, 0, 1)) ** 0.9 + 0.02), dolgu=True)

def aynala(pts, cx=EKS): return [(2 * cx - x, y) for x, y in pts]

# ---------------------------------------------------------------- sivri kemer: birbirini izleyen kuşaklar, kemer boyunca akan fırça
TEPE = 1.15                                         # kuşak tepede yanlardakinden bu kadar kalın: her kemer aynı biçimin büyüğü, tepede kırık çizgi olmaz
def kemer_yari(cx, by, w, h, d=0.0, omuz=0.66, n=80):
    """kemerin sol yarısı dipten tepeye [(x, y)]; d: açıklık kenarından dışa (+) ya da içe (−) uzaklık"""
    w, h = w + 2 * d, h + TEPE * d
    P0, P1, P2, P3 = [np.array(q, float) for q in ((cx - w / 2, by - h * omuz), (cx - w / 2, by - h * 0.9), (cx - w * 0.08, by - h * 0.95), (cx, by - h))]
    t = np.linspace(0, 1, n)[:, None]; c = (1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3
    return [(cx - w / 2, y) for y in np.linspace(by, by - h * omuz, 40)[:-1]] + list(map(tuple, c))

def kemer(cx, by, w, h, d=0.0, omuz=0.66):
    L = kemer_yari(cx, by, w, h, d, omuz); return yol(L + aynala(L, cx)[::-1][1:])

def kemer_firca(k, alan, cx, by, w, h, d0, d1, renk, vur=4.0, boy=(26, 70), sapma=0.04, yog=2.2, isik=(0.0, 0.0), alfa=(0.35, 0.75), koyu=None, omuz=0.66):
    """kuşağı örtücü tabanla kaplar, sonra kemer boyunca akan küt uçlu vuruşlar atar; isik=(sol, sağ): iki yanın ton farkı"""
    k.doldur(alan, renk); r = k.rng; ha = [np.array(kemer_yari(cx, by, w, h, d, omuz)) for d in np.linspace(d0, d1, 9)]
    L = float(np.linalg.norm(np.diff(ha[4], axis=0), axis=1).sum()); s_ = [np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))] / max(1e-6, np.linalg.norm(np.diff(q, axis=0), axis=1).sum()) for q in ha]
    k.c.save(); k.c.clipPath(alan, skia.ClipOp.kIntersect, True)
    for _ in range(int(2 * L * abs(d1 - d0) / (vur * sum(boy) / 2) * yog) + 4):
        j = int(r.integers(9)); b = r.uniform(*boy) / L; u0 = r.uniform(-0.3 * b, 1.0); us = np.clip(np.linspace(u0, u0 + b, 9), 0, 1)
        pts = np.stack([np.interp(us, s_[j], ha[j][:, 0]), np.interp(us, s_[j], ha[j][:, 1])], 1)
        if np.linalg.norm(pts[-1] - pts[0]) < 2 * vur: continue
        sag = r.random() < 0.5
        if sag: pts[:, 0] = 2 * cx - pts[:, 0]
        x = pts[:, 0].mean(); v = (x - (cx - w / 2)) / w; f = r.normal(0, sapma) + isik[0] * (1 - v) + isik[1] * v
        c = ton(C(renk) if isinstance(renk, str) else renk, f)
        if koyu is not None and r.random() < 0.10: c = karis(c, C(koyu), 0.5)
        sp = serit(pts, vur * r.uniform(0.7, 1.2), w_fn=KUT_UC)
        if sp is not None: k.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(c[:3] + (int(255 * r.uniform(*alfa)),))))
    k.c.restore()

def bulanik(k, path, renk, yari, kes=None):
    """yumuşak kenarlı gölge lekesi (temas gölgesi); kes: yalnız bu yolun içine"""
    k.c.save()
    if kes is not None: k.c.clipPath(kes, skia.ClipOp.kIntersect, True)
    k.c.drawPath(path, skia.Paint(AntiAlias=True, Color=col(renk), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, yari)))
    k.c.restore()

def dikd(x0, y0, x1, y1): return yol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

# ---------------------------------------------------------------- pencere: tezhip kuşağı, beyaz taş kasa, kırmızı kuşak, denizlik
TEZ0, TEZ1, BEYAZ1, KIRMIZI1 = 27.0, 57.0, 26.0, 12.0      # açıklık kenarından uzaklıklar
def tezhip_kusagi(k):
    """kemeri izleyen altın dal: düzgün dalga, her kıvrımın içinde yaprak, düzenli aralıkla mavi ve mercan pençler; iki yarı tam ayna"""
    q = np.array(kemer_yari(EKS, PB, PW, PH, (TEZ0 + TEZ1) / 2)); ad = np.linalg.norm(np.diff(q, axis=0), axis=1); s = np.r_[0, np.cumsum(ad)]; L = s[-1]
    P = lambda u: np.array([np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])])
    def yan(u, o):                                         # kuşak ekseninde u (px) ilerde, o kadar yanda
        a, b = P(max(0, u - 2)), P(min(L, u + 2)); t = (b - a) / (np.linalg.norm(b - a) + 1e-9); p = P(u); return (p[0] + t[1] * o, p[1] - t[0] * o)
    n = 9; bas, son = 16.0, L - 15.0; lam = (son - bas) / n; A = 6.6
    dal = [yan(u, A * math.sin(2 * math.pi * (u - bas) / lam)) for u in np.linspace(bas, son, n * 14 + 1)]
    for ayna in (False, True):
        f = (lambda p: (2 * EKS - p[0], p[1])) if ayna else (lambda p: p)
        k.altin(yumusak_yol([f(p) for p in dal], False, 0.5), w=1.35)
        for i in range(2 * n):                             # her yarım dalgada: tepede dışa bakan yaprak, inişte küçük yaprak
            u = bas + (i + 0.5) * lam / 2; o = A * (1 if i % 2 == 0 else -1)
            a, b = np.array(yan(u - 2, o)), np.array(yan(u + 2, o)); th = math.atan2(*(b - a)[::-1]); yon = 1 if i % 2 == 0 else -1
            if i % 4 != 1:
                p = f(yan(u - 3, o * 0.96)); al = th + yon * 0.75; al = math.pi - al if ayna else al; altin_yaprak(k, *p, al, 9.0, 3.6)
            p = f(yan(u + lam * 0.17, o * 0.52)); al = th - yon * 0.95; al = math.pi - al if ayna else al; altin_yaprak(k, *p, al, 7.0, 2.8)
        for i in range(1, 2 * n, 4): penc(k, *f(yan(bas + (i + 0.5) * lam / 2, -A * 0.35)), 6.2, renk='#8FB2DE' if (i // 4) % 2 else '#E3857C', orta='#F7F1E8', n=5)
        penc(k, *f(yan(bas - 5, 0)), 4.6, renk='#8FB2DE', orta='#F7F1E8', n=5)
    tp = P(L); penc(k, tp[0], tp[1] + 1.5, 9.0, renk='#8FB2DE', orta='#F7F1E8', n=5)

def pencere_kasasi(k):
    K = lambda d: kemer(EKS, PB, PW, PH, d); fark = lambda a, b: skia.Op(K(a), K(b), skia.PathOp.kDifference_PathOp)
    kasa = fark(BEYAZ1, KIRMIZI1); arg = (EKS, PB, PW, PH)
    kus = fark(TEZ1, TEZ0 - 1); kemer_firca(k, kus, *arg, TEZ0, TEZ1, '#F8F4E9', vur=6, sapma=0.012, isik=(-0.025, 0.012), alfa=(0.3, 0.6)); k.altin(K(TEZ1), w=1.3)
    tezhip_kusagi(k)
    bulanik(k, K(BEYAZ1 + 1.5), (92, 84, 74, 62), 3.2, kes=kus)                       # taş kasa duvardan biraz öndedir
    kemer_firca(k, kasa, *arg, KIRMIZI1, BEYAZ1, '#F5F2EA', vur=3.6, sapma=0.012, alfa=(0.3, 0.6)); k.golgele(kasa, (EKS - PW / 2 - 26, 0), (EKS + PW / 2 + 26, 0), [(120, 122, 138, 74), (120, 122, 138, 22), (255, 255, 255, 0)], [0, 0.3, 0.8]); k.altin(K(BEYAZ1), w=1.3)
    kemer_firca(k, fark(KIRMIZI1, 0), *arg, 0, KIRMIZI1, 'kirmizi', vur=4.2, sapma=0.05, isik=(-0.13, 0.05), koyu='#A9352D'); k.altin(K(KIRMIZI1), w=1.5)
    # denizlik: iki yana taşan beyaz mermer, altında ince gölge
    x0, x1 = EKS - PW / 2 - 40, EKS + PW / 2 + 40; dn = yol([(x0, PB), (x1, PB), (x1 - 3, PB + 13), (x0 + 3, PB + 13)])
    bulanik(k, dikd(x0 + 5, PB + 8, x1 - 5, PB + 17.5), (96, 82, 66, 120), 2.4)
    k.beyaz_boya(dn, 'yatay', vurus_w=2.2); k.golgele(dn, (0, PB), (0, PB + 13), [(255, 255, 255, 120), (150, 146, 144, 0), (120, 116, 118, 78)], [0, 0.35, 1])
    k.altin(dn, w=1.1); k.altin(yol([(x0, PB), (x1, PB)], False), w=1.7)

def pencere_ici(k):
    """duvarın kalınlığı: açıklığın iç yüzü. Işık sağ üstten: ona bakan sol yanak aydınlık, sağ yanak ve üst gölgede; ayrı derinlikte durduğu için kamera yaklaşınca biraz daha görünür"""
    ic = kemer(EKS, PB - 8, PW - 20, PH - 21); dis = dikd(EKS - PW / 2 - 16, PB - PH - 20, EKS + PW / 2 + 16, PB + 20)
    hal = skia.Op(dis, ic, skia.PathOp.kDifference_PathOp)
    kemer_firca(k, hal, EKS, PB, PW - 20, PH - 21, -1, 16, '#F1EEE6', vur=4.5, sapma=0.014, alfa=(0.3, 0.6))
    x0, x1 = EKS - PW / 2, EKS + PW / 2; k.golgele(hal, (x1, 0), (x0, 0), [(92, 98, 122, 128), (92, 98, 122, 84), (92, 98, 122, 22), (255, 252, 244, 60)], [0, 0.18, 0.70, 1]); k.golgele(hal, (0, PB - PH), (0, PB - PH + 150), [(92, 98, 122, 54), (92, 98, 122, 0)])
    dz = dikd(x0 - 16, PB - 8, x1 + 16, PB + 20); k.beyaz_boya(dz, 'yatay', vurus_w=2.0)
    k.golgele(dz, (x1, 0), (x0, 0), [(96, 84, 74, 110), (96, 84, 74, 16), (96, 84, 74, 0)], [0, 0.22, 1])
    k.altin(ic, w=1.1)

# ---------------------------------------------------------------- duvar: sıva, kalem işi panolar, İznik çinisi
CINI_A = dict(zemin='#E8EEF0', sap='#BBCDE1', mavi='#C0D0E8', koyu='#A6BBDC', turkuaz='#BFDAD9', mercan='#EFD8D1')      # soluk: çini Mushaf'ın ve canlı çiçeklerin ardında susar
def _dn(pts, x, y, s, a, ayna=1):
    c, n = math.cos(a), math.sin(a); return [(x + ayna * (px * c - py * n) * s, y + (px * n + py * c) * s) for px, py in pts]
def cini_yaprak(k, x, y, a, L, w, renk, damar=None, ayna=1, bukum=0.14):
    """ince, hafif kıvrık çini yaprağı; a: yön (ayna uygulanmadan önce)"""
    q = [(u * L, -bukum * L * math.sin(math.pi * u)) for u in np.linspace(0, 1, 9)]; c, n = math.cos(a), math.sin(a)
    q = [(x + ayna * (px * c - py * n), y + px * n + py * c) for px, py in q]
    k.doldur(serit(q, w, w_fn=lambda t: np.sin(np.pi * np.clip(t ** 0.8, 0, 1)) ** 0.9 + 0.03), renk)
    if damar: k.cizgi(yol(q[1:7], False), damar, w=max(0.5, w * 0.12))
def cini_lale(k, x, y, s, a, R, ayna=1):
    yan = [(0, 0), (-0.34, -0.10), (-0.42, -0.50), (-0.36, -0.98), (-0.16, -0.70), (0, -0.50)]
    for sg in (-1, 1):
        p = yumusak_yol(_dn([(sg * u, v) for u, v in yan], x, y, s, a, ayna), True, 0.5); k.doldur(p, R['mavi']); k.cizgi(p, R['koyu'], w=max(0.6, s * 0.035))
    p = yumusak_yol(_dn([(0, 0.02), (-0.22, -0.26), (-0.17, -0.70), (0, -1.10), (0.17, -0.70), (0.22, -0.26)], x, y, s, a, ayna), True, 0.5); k.doldur(p, R['mercan']); k.cizgi(p, R['koyu'], w=max(0.6, s * 0.035))
def cini_demeti(k, x, y, R):
    """çini gözünün nakışı, ortası (x, y): bir lale, dibinden iki yana açılan ikişer uzun yaprak"""
    k.cizgi(yol([(x, y + 41), (x, y - 2)], False), R['sap'], w=2.0)
    for sg in (-1, 1):
        cini_yaprak(k, x, y + 40, -math.pi / 2 + 0.66, 50, 10.5, R['turkuaz'], R['zemin'], sg, -0.20); cini_yaprak(k, x, y + 42, -math.pi / 2 + 1.18, 26, 8.0, R['turkuaz'], None, sg, -0.16)
    cini_lale(k, x, y, 36, 0, R)

def cini_zemini(k, x0, x1, y0, y1, R=CINI_A):
    """İznik çinisi: iri sivri kafes, bir göz çini kuşağının bütün boyu kadar. Kafes eşyaya göre kuruldu: her demet ya rahle ile vazo arasındaki boşluğun ortasına düşer
    ya da bütünüyle Mushaf'ın ardında kalır (çizilmez); vazonun gözü boştur. Mushaf'ın çevresinde hiçbir nakış yarım görünmez"""
    p = dikd(x0, y0, x1, y1); k.boya(p, R['zemin'], mod='yatay', vurus_w=6, sapma=0.012, yogunluk=1.6, uzunluk=(4, 9), alfa=(0.35, 0.7))
    CW, per = (EKS - PANO_X[0]) / 3, y1 - y0; N = int((x1 - EKS) / (CW / 2)) + 2
    for i in range(N):
        for sg in (-1, 1):
            f = lambda y: i * CW / 2 + CW / 4 + (1 if i % 2 else -1) * (CW / 4 - 2.0) * math.cos(2 * math.pi * (y - y0) / per)
            k.cizgi(yumusak_yol([(EKS + sg * f(y), y) for y in np.linspace(y0, y1, 61)], False, 0.5), R['sap'], w=2.2)
    for i in (4, 8):
        for sg in (-1, 1): cini_demeti(k, EKS + sg * i * CW / 2, (y0 + y1) / 2, R)

# ---------------------------------------------------------------- kalem işi pano: sivri kemerin içinde ince uzun vazoda bakışımlı demet
PANO_W, PANO_H = 172.0, 432.0
SIVA = '#F2ECDD'
def dal_noktalari(p0, p1, p2, p3, n=24):
    """kübik eğri üstünde n nokta"""
    P = [np.array(q, float) for q in (p0, p1, p2, p3)]; t = np.linspace(0, 1, n)[:, None]
    return list(map(tuple, (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]))
def sap_ciz(k, pts, w, renk=YAP_ORTA, acik=YAP_ACIK, inc=0.35):
    k.doldur(serit(pts, w, w_fn=lambda t: 1.0 - inc * t), renk)
    k.c.drawPath(serit([(a - w * 0.22, b) for a, b in pts], w * 0.34, w_fn=lambda t: 1.0 - inc * t), skia.Paint(AntiAlias=True, Color=col(C(acik)[:3] + (150,))))
def yon(pts, u):
    """(x, y, açı): dalın u (0..1) yerindeki nokta ve teğet yönü"""
    i = min(int(u * (len(pts) - 1)), len(pts) - 2); (a, b), (c, d) = pts[i], pts[i + 1]; return a, b, math.atan2(d - b, c - a)

def pano_demeti(k):
    """demet, panonun taban ortası (0, 0) kabul edilerek; tam renkte çizilir, sonra sıva rengine karıştırılır"""
    A = -122.0                                       # vazonun ağzı
    dallar = [   # (baş x, baş y, tür, boy, eğim): sağ yarı; solda aynası
        (0, -352, 'lale', 34, 0.0), (0, -262, 'gul', 36, 0.0), (40, -312, 'karanfil', 33, 0.26), (48, -238, 'beyaz_gul', 38, 0.0), (50, -178, 'lale', 27, 0.46)]
    yapr = []
    for hx, hy, tur, s, eg in dallar:
        for sg in ((-1, 1) if hx else (1,)):
            p = dal_noktalari((sg * hx * 0.06, A), (sg * hx * 0.12, A - (A - hy) * 0.45), (sg * (hx - 34 * math.sin(eg) - hx * 0.10), hy + (A - hy) * 0.30), (sg * hx, hy))
            yapr.append((p, hx, hy, tur, s, eg, sg))
    for p, hx, hy, tur, s, eg, sg in yapr:
        if hx or tur == 'lale': sap_ciz(k, p, 3.0)
        us = {'karanfil': (0.84, 21, -0.85, 8.5), 'beyaz_gul': (0.76, 21, -0.85, 8.5), 'lale': None if hx else (0.86, 24, 0.85, 9.5), 'gul': None}[tur]      # sap boyunca yeri, boyu, açısı (− içe bakar), eni
        if us:                                       # sapta tek yaprak: hiçbiri komşu yaprağa, güle ya da laleye değmez
            x, y, th = yon(p, us[0])
            for s2 in ((-1, 1) if not hx else (sg,)): yaprak(k, x, y, us[1], th + s2 * us[2], us[3])
    for sg in (-1, 1):                               # ağızdan iki yana dökülen geniş yapraklar
        yaprak(k, sg * 4, A + 4, 66, -math.pi / 2 + sg * 1.18, 17, bukum=0.42); yaprak(k, sg * 3, A + 3, 39, -math.pi / 2 + sg * 0.64, 12, bukum=0.30)
    for p, hx, hy, tur, s, eg, sg in yapr:
        if 'gul' in tur: CICEKLER[tur](k, sg * hx, hy + s * 0.45, s, sapli=False, seed=int(abs(hy)) % 7)
        else: CICEKLER[tur](k, sg * hx, hy, s, egim=sg * eg, sapli=False, seed=3)
    pr = [(-15, -20), (-13, -27), (-7, -33), (-16, -44), (-24, -62), (-20, -80), (-9, -98), (-7.5, -110), (-12, A)]
    v = yumusak_yol(pr + [(-x, y) for x, y in pr[::-1]], True, 0.5)
    k.boya(v, '#5F87C2', mod='dikey', vurus_w=3, sapma=0.05, yogunluk=1.8, uzunluk=(3, 7)); k.golgele(v, (-24, 0), (24, 0), [(24, 44, 92, 120), (24, 44, 92, 0), (255, 255, 255, 80)], [0, 0.45, 1])
    k.altin(v, w=1.3); k.altin(yol([(-15, -20), (15, -20)], False), w=1.6)
    for y, w in ((-50, 19.5), (-76, 21.0), (-100, 8.6)): k.altin(yol([(-w, y), (w, y)], False), w=1.0)
    penc(k, 0, -63, 7.5, renk='#F7F1E8', orta='#C8463B', n=5)

def soluk(sp, renk, oran):
    """çizimi sıvanın rengine karıştırır: nakış duvarın içinde kalır"""
    sp.arr = sp.arr.copy(); sp.arr[..., :3] = (sp.arr[..., :3] * (1 - oran) + np.array(C(renk)[:3], np.float32) * oran + 0.5).astype(np.uint8); return sp

def pano_zemini(k, cx):
    p = kemer(cx, PB, PANO_W, PANO_H); k.boya(p, SIVA, mod='dikey', vurus_w=6, sapma=0.014, yogunluk=1.8, uzunluk=(6, 14), alfa=(0.35, 0.7))
    k.golgele(p, (cx - PANO_W / 2, 0), (cx + PANO_W / 2, 0), [(140, 118, 84, 30), (140, 118, 84, 0), (255, 255, 255, 40)], [0, 0.4, 1])
    k.altin(p, w=1.4); k.altin(kemer(cx, PB - 7, PANO_W, PANO_H - 1, -7), w=0.8)

# ---------------------------------------------------------------- şemse biçimi: Mushaf'ın kapağında ve halının göbeğinde aynı aile
def semse_noktalari(rx, ry, uc=0.17, n=7, us=1.0, tomb=0.17, x0=0.20, m=14):
    """iki ucu sivri, kenarı dilimli dikey şemse, merkezi (0, 0). Her yanda n dışbükey dilim (beldeki en büyük, uçlara doğru küçülür); tepe ve dip içbükey tığla sivrilir (uc: tığın boyu, ry katı)"""
    rb = ry * (1 - uc); a0 = math.asin(x0 ** (1 / us)); B = lambda a: np.array([rx * max(0.0, math.sin(a)) ** us, -rb * math.cos(a)])
    ag = 0.62 + 0.75 * np.sin(np.pi * (np.arange(n) + 0.5) / n); kn = a0 + np.r_[0, np.cumsum(ag)] / ag.sum() * (math.pi - 2 * a0)
    q0 = B(a0); sag = [(q0[0] * u ** 1.75, -ry + (ry + q0[1]) * u ** 0.72) for u in np.linspace(0, 1, m, endpoint=False)]
    for i in range(n):
        a, b = B(kn[i]), B(kn[i + 1]); L = np.linalg.norm(b - a); n_ = np.array([(b - a)[1], -(b - a)[0]]) / L
        for u in np.linspace(0, 1, m, endpoint=False): sag.append(tuple(a + (b - a) * u + n_ * L * (tomb + 0.10) * math.sin(math.pi * u) ** 0.82))
    sag += [(x, -y) for x, y in sag[:m][::-1]]; return sag + [(-x, y) for x, y in sag[::-1]][1:-1]

def tasi(pts, f): return [f(x, y) for x, y in pts]

# ---------------------------------------------------------------- rahle ve Mushaf (gerçek boyda çizilir, ölçeklenmez)
def ahsap(k, p, yon, renk='ahsap', damar=1.0, w=4.4, kk='ahsap_koyu', ka='#A9764B'):
    """ceviz: damar yönünde guaş vuruşları, üstüne ince damar çizgileri"""
    k.guas(p, renk, yon, w=w, sapma=0.038, koyu=kk, acik=ka, boy=(8, 20)); b = p.computeTightBounds(); r = k.rng; d = yon == 'dikey'
    k.c.save(); k.c.clipPath(p, skia.ClipOp.kIntersect, True)
    for _ in range(int(b.width() * b.height() / 420 * damar) + 2):
        x, y, L = r.uniform(b.left(), b.right()), r.uniform(b.top(), b.bottom()), r.uniform(24, 80); e = r.normal(0, 1.0, 3)
        q = [(x + e[i], y + (i - 1) * L / 2) if d else (x + (i - 1) * L / 2, y + e[i] * 0.6) for i in range(3)]
        k.cizgi(yumusak_yol(q, False, 0.5), C(kk)[:3] + (int(r.uniform(40, 80)),), w=0.8)
    k.c.restore()

def sedef(k, x, y, a, L=4.8, G=3.0, r0='#E9E5DC', r1='#FBF9F3'):
    """kakma baklava: açık sedef (ya da kemik), üst yarısı parlak, ince koyu yuva çizgisi"""
    c, s = math.cos(a), math.sin(a); f = lambda u, v: (x + u * c - v * s, y + u * s + v * c); q = yol([f(-L, 0), f(0, -G), f(L, 0), f(0, G)])
    k.doldur(q, r0); k.doldur(yol([f(-L * 0.7, 0), f(0, -G * 0.75), f(L * 0.7, 0)]), r1); k.cizgi(q, (74, 46, 26, 150), w=0.6)

KEMIK = ('#CDB48A', '#E6D3AE')                      # kemik kakma: sedeften bir ton geride
KEM_X, KEM_W, KEM_D = (-96.0, 0.0, 96.0), 70.0, 9.0      # rahlenin önündeki üç kemer: eksenleri, açıklığı, çevresindeki kakma kuşağı (tek sayı: iki göz bir ağız gibi yüz okunmaz)
def rahle(k):
    """alçak ceviz rahle: ışık alan açık renkli tabla, koyu gövdede üç küçük kafesli kemer, altta dilimli ayak kesimi. Kafes ve kakma bir ton geride durur: en zengin yer Mushaf'tır"""
    cx, y1 = EKS, RT + 18                                   # y1: tablanın alt kenarı
    k.golgele(dikd(cx - 150, RA - 34, cx + 150, RA), (0, RA - 14), (0, RA - 1), [(44, 16, 14, 240), (44, 16, 14, 0)])      # ayak kesiminden görünen karanlık boşluk
    alt = [(cx - 182, RA)] + [(cx + x, RA + y) for p in (((-146, 0), (-146, -13), (-129, -14.5), 8), ((-129, -14.5), (-124, -21.5), (-104, -21.5), 8), ((-104, -21.5), (-26, -21.5), (0, -27.5), 12)) for x, y in _egri(*p)]      # dilimli etek: iki yumuşak kavis, ortada küçük sivri tepe
    gv = yol([(cx - 177, y1)] + alt + aynala(alt)[::-1][1:] + [(cx + 177, y1)])
    k.c.save(); k.g.save(); k.c.clipPath(gv, skia.ClipOp.kIntersect, True)
    ahsap(k, dikd(cx - 184, y1, cx + 184, RA), 'yatay')
    for a, b in ((-184, -146), (146, 184)):                 # iki yan dikme ayrı tahta
        ahsap(k, dikd(cx + a, y1, cx + b, RA), 'dikey')
        x = cx + (b if a < 0 else a); k.cizgi(yol([(x, y1), (x, RA)], False), (62, 36, 20, 130), w=0.9)
    k.golgele(gv, (cx - 182, 0), (cx + 182, 0), [(40, 20, 10, 92), (40, 20, 10, 10), (255, 226, 180, 26)], [0, 0.5, 1])
    k.golgele(gv, (0, y1), (0, y1 + 16), [(34, 16, 8, 130), (34, 16, 8, 0)])          # tablanın altına düşen gölge
    k.c.restore(); k.g.restore(); k.altin(gv, w=1.5)
    kb = RA - 34; kh = kb - y1 - 12 - TEPE * KEM_D; ad = KEM_W / 4
    for ox in KEM_X:
        c0 = cx + ox; ak = kemer(c0, kb, KEM_W, kh, omuz=0.55); dis = kemer(c0, kb, KEM_W, kh, KEM_D, omuz=0.55)
        k.doldur(ak, (72, 43, 25, 255)); k.golgele(ak, (0, kb - kh), (0, kb), [(24, 12, 6, 120), (24, 12, 6, 0)], [0, 0.6])
        k.c.save(); k.c.clipPath(ak, skia.ClipOp.kIntersect, True)
        for d_, c_, w_ in ((1.1, (36, 20, 11, 190), 2.6), (-0.1, (148, 101, 64, 255), 2.4), (-0.8, (190, 143, 98, 130), 0.7)):      # kafes çıtası: gölge, gövde, ışık
            for sg in (-1, 1):
                for j in range(-7, 8): k.cizgi(yol([(c0 + j * ad + d_, kb + d_), (c0 + j * ad + sg * 90 + d_, kb - 90 + d_)], False), c_, w=w_)
        k.golgele(ak, (c0 - KEM_W / 2, 0), (c0 + KEM_W / 2, 0), [(24, 12, 6, 120), (24, 12, 6, 0)], [0, 0.36]); k.c.restore()
        k.doldur(skia.Op(dis, ak, skia.PathOp.kDifference_PathOp), (92, 56, 33, 255)); k.altin(ak, w=1.4); k.altin(dis, w=1.0)
        q = np.array(kemer_yari(c0, kb, KEM_W, kh, KEM_D / 2, 0.55)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = 9      # iki altın çizgi arasında kemik kakma baklavalar; biri tam tepede
        for i in range(n):
            u = s[-1] * (i + 0.45) / (n - 0.55); x, y = np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1]); x2, y2 = np.interp(u - 3, s, q[:, 0]), np.interp(u - 3, s, q[:, 1])
            if i == n - 1: sedef(k, c0, y + 0.8, 0, 3.4, 2.1, *KEMIK)
            else: a = math.atan2(y - y2, x - x2); sedef(k, x, y, a, 3.4, 2.1, *KEMIK); sedef(k, 2 * c0 - x, y, math.pi - a, 3.4, 2.1, *KEMIK)
    # tabla: yukarıdan görünen, ışık alan üst yüz; alnında sedef dizi
    ust = yol([(cx - 197, RT), (cx + 197, RT), (cx + 171, RT - TD), (cx - 171, RT - TD)]); ahsap(k, ust, 'yatay', '#C79B6E', w=4, kk='#A67A50', ka='#DFBE95')
    k.golgele(ust, (cx - 197, 0), (cx + 197, 0), [(70, 38, 18, 78), (70, 38, 18, 0), (255, 238, 206, 46)], [0, 0.45, 1]); k.altin(ust, w=1.2)
    k.altin(yol([(cx - 187, RT - 7), (cx + 187, RT - 7), (cx + 163.5, RT - TD + 6), (cx - 163.5, RT - TD + 6)]), w=0.9)
    aln = dikd(cx - 197, RT, cx + 197, y1); ahsap(k, aln, 'yatay', '#74482B', w=3.4); k.golgele(aln, (cx - 197, 0), (cx + 197, 0), [(30, 14, 6, 80), (30, 14, 6, 0)], [0, 0.45])
    k.altin(aln, w=1.3)
    for i in range(27): sedef(k, cx + (i - 13) * 14.4, RT + 9, 0, 4.6, 3.4)

def mushaf(k):
    """kapalı Mushaf: zümrüt yeşili deri cilt, yaldızlı sayfa kenarı, solda sertab, sağda sırt ve şiraze; kapakta çift cetvel, köşebent, şemse, salbek"""
    cx, yb = EKS, RT - 10; g, d, KW, KH = KAPAK_G / 2, KAPAK_B * EGIM, KAPAK_G, KAPAK_B; yk = yb - KAPAK_K            # yk: üst kapağın ön üst kenarı
    x0, x1 = cx - g, cx + g; r = k.rng
    bulanik(k, yol([(x0 - 7, yb + 1.5), (x1 + 5, yb + 1.5), (x1 - 10, yb - d * 0.9), (x0 + 6, yb - d * 0.9)]), (58, 28, 12, 175), 4.6)       # tablaya düşen temas gölgesi
    alt = dikd(x0, yb - 5.5, x1, yb); k.guas(alt, '#17442D', 'yatay', w=2.2, sapma=0.04); k.cizgi(yol([(x0, yb - 5.2), (x1, yb - 5.2)], False), (70, 128, 92, 150), w=0.8)
    # sayfa bloğu: açık fildişi, ince yaprak çizgileri; üstünde kapağın gölgesi
    s0, s1, sa, su = x0 + 5, x1 - 10, yb - 5.5, yk + 5.5; sf = dikd(s0, su, s1, sa); k.doldur(sf, '#F7EED6')
    for yy in np.linspace(su + 2.2, sa - 1.8, 9):          # 2,4 px aralık: kamera yaklaşırken çizgiler titremez
        k.cizgi(yumusak_yol([(s0, yy), (s0 + 90, yy + r.normal(0, 0.22)), (s1 - 80, yy + r.normal(0, 0.22)), (s1, yy)], False, 0.5), (170, 128, 62, int(r.uniform(58, 104))), w=0.8)
    k.golgele(sf, (0, su), (0, su + 8), [(84, 58, 24, 140), (84, 58, 24, 0)]); k.golgele(sf, (s0, 0), (s1, 0), [(96, 70, 34, 86), (96, 70, 34, 0), (255, 252, 240, 90)], [0, 0.35, 1])
    ser = dikd(x0 + 1.5, su - 1, x0 + 9, sa + 1); k.guas(ser, '#1B4F33', 'dikey', w=2, sapma=0.05); k.cizgi(yol([(x0 + 9, su), (x0 + 9, sa)], False), (24, 40, 26, 200), w=1.0)
    # şiraze: sırt dibinde, sayfa kenarına işlenmiş ince ipek örgü
    sz = dikd(s1 - 7.5, su, s1, sa); k.doldur(sz, '#EADBB4'); k.c.save(); k.c.clipPath(sz, skia.ClipOp.kIntersect, True)
    for i, yy in enumerate(np.arange(su - 6, sa + 6, 1.9)): k.cizgi(yol([(s1 - 8, yy + 3.2), (s1 - 3.75, yy), (s1 + 0.5, yy + 3.2)], False), ((178, 62, 52, 235), (246, 236, 206, 235), (44, 104, 70, 235))[i % 3], w=1.15)
    k.golgele(sz, (0, su), (0, su + 8), [(60, 34, 16, 130), (60, 34, 16, 0)]); k.c.restore(); k.cizgi(yol([(s1 - 7.5, su), (s1 - 7.5, sa)], False), (120, 88, 44, 150), w=0.6)
    sr = skia.Path(); sr.moveTo(x1 - 10.5, su); sr.lineTo(x1 - 4, su); sr.cubicTo(x1 + 5.4, su + 1.5, x1 + 5.4, sa - 1.5, x1 - 4, sa); sr.lineTo(x1 - 10.5, sa); sr.close(); k.guas(sr, '#1F5A3B', 'dikey', w=2, sapma=0.05)
    k.golgele(sr, (x1 - 10.5, 0), (x1 + 3.4, 0), [(6, 28, 18, 120), (6, 28, 18, 0), (170, 220, 180, 70), (6, 28, 18, 50)], [0, 0.45, 0.78, 1]); k.altin(sr, w=0.9)
    on = dikd(x0, yk, x1, yk + 5.5); k.guas(on, '#1A4C32', 'yatay', w=2.2, sapma=0.04)
    def kazi(F_, dallar, yl, basik):                       # yaldız üstüne koyu altınla ince dal; yl: yaprak boyu
        for q in dallar:
            k.cizgi(yumusak_yol(tasi(q, F_), False, 0.5), (112, 80, 24, 215), w=0.95)
            for i in range(3, len(q) - 2, 4) if yl else ():
                (ax, ay), (bx, by_) = q[i], q[i + 1]; al = math.atan2((by_ - ay) / basik, bx - ax) + (0.85 if i % 8 == 3 else -0.85); yp = [(ax + math.cos(al) * yl * u, ay + math.sin(al) * yl * basik * u) for u in (0, 0.5, 1)]; nx, ny = -math.sin(al) * yl * 0.24, math.cos(al) * yl * 0.24 * basik
                k.doldur(yumusak_yol(tasi([yp[0], (yp[1][0] + nx, yp[1][1] + ny), yp[2], (yp[1][0] - nx, yp[1][1] - ny)], F_), True, 0.6), (112, 80, 24, 200))
    # kapak: gerçek ölçüde (292 × 400) düşünülür, perspektifle taşınır; kitabın boyu derine doğrudur, şemse de o yönde uzar
    H = cv2.getPerspectiveTransform(np.float32([[0, 0], [KW, 0], [KW, KH], [0, KH]]), np.float32([[x0, yk], [x1, yk], [x1 - 17, yk - d], [x0 + 17, yk - d]]))
    def f(u, v): q = H @ np.array([u, v, 1.0]); return (q[0] / q[2], q[1] / q[2])
    ust = yol([f(0, 0), f(KW, 0), f(KW, KH), f(0, KH)]); k.guas(ust, '#23744E', 'yatay', w=4.6, sapma=0.035, boy=(6, 16))
    k.golgele(ust, (x0, 0), (x1, 0), [(8, 34, 22, 104), (8, 34, 22, 8), (150, 206, 160, 52)], [0, 0.45, 1])
    k.cizgi(yol([(x0 + 1, yk + 0.6), (x1 - 1, yk + 0.6)], False), (96, 158, 116, 200), w=1.2); k.altin(ust, w=1.4)
    CX, CY, CT = 16.0, 33.0, KH - 32.0                     # iç cetvel: yanı, önü, arkası; bütün tezhip bunun içinde kalır
    k.altin(yol([f(9, 18), f(KW - 9, 18), f(KW - 9, KH - 17.5), f(9, KH - 17.5)]), w=1.5); k.altin(yol([f(CX, CY), f(KW - CX, CY), f(KW - CX, CT), f(CX, CT)]), w=0.8)
    # köşebentler: şemsenin çeyreği, dilimli kenar
    for su_ in (1, -1):
        for sv in (1, -1):
            U = lambda a: CX + a if su_ > 0 else KW - CX - a
            V = lambda b: CY + b if sv > 0 else CT - b
            ke = [(66, 0), (54, 16), (52, 34), (38, 36), (34, 60), (20, 62), (17, 90), (0, 112)]; q = [(0, 0)]
            for i in range(len(ke) - 1):
                a, b = np.array(ke[i], float), np.array(ke[i + 1], float); n_ = np.array([(b - a)[1], -(b - a)[0]]); n_ = -n_ / np.linalg.norm(n_)
                q += [tuple(a + (b - a) * u + n_ * (4.5 if i % 2 == 0 else 1.5) * math.sin(math.pi * u) * (-1 if n_[0] < 0 else 1)) for u in np.linspace(0, 1, 6, endpoint=False)]
            kb = yol([f(U(a), V(b)) for a, b in q + [ke[-1]]]); k.altin(kb, dolgu=True); k.cizgi(kb, (104, 76, 24, 170), w=0.7)
            kazi(lambda x, y, U=U, V=V: f(U(x), V(y)), [_egri((5, 98), (8, 54), (14, 32), 10) + _egri((14, 32), (24, 8), (32, 23), 10)[1:] + _egri((32, 23), (31, 36), (22, 33), 7)[1:], _egri((16, 26), (30, 9), (55, 12), 10)], 9, 1.7)
    # şemse ve salbekler: dolu altın, üstünde eksene göre ayna ince kazıma kıvrımlar; salbek ile şemse ve cetvel arasında açık yeşil kalır
    mx, my = KW / 2, (CY + CT) / 2; F = lambda x, y: f(mx + x, my - y); sm = lambda s: yol(tasi([(mx + x * s, my + y * s) for x, y in semse_noktalari(66, 100, tomb=0.12)], f))
    k.altin(sm(1), dolgu=True); k.cizgi(sm(1), (104, 76, 24, 200), w=0.9); k.cizgi(sm(0.89), (112, 82, 28, 170), w=0.7)
    kazi(F, [[(0, 86), (0, -44)]], 0, 1.7)                 # alttan yükselen tek sap, ucunda lale; dallar saptan teğet ayrılıp içeri kıvrılır (enine çizgi ve ortada benek yok: haç ya da göz okunmaz)
    for sg in (-1, 1):
        G_ = lambda x, y, sg=sg: F(sg * x, y)
        kazi(G_, [_yogun(P_, 4) for P_ in ([(0, 78), (7, 58), (24, 46), (45, 34), (54, 10), (45, -10), (28, -8), (24, 10), (36, 16)], [(0, 16), (5, -6), (17, -24), (33, -33), (39, -46), (28, -58), (17, -50), (22, -40)])], 8, 1.9)
        k.doldur(yumusak_yol(tasi([(0, -42), (6, -50), (9, -78), (3, -62)], G_), True, 0.5), (112, 80, 24, 200))
    k.doldur(yumusak_yol(tasi([(0, -42), (3.2, -62), (0, -84), (-3.2, -62)], F), True, 0.5), (112, 80, 24, 215))
    for sg in (-1, 1): sb = yol(tasi([(mx + x, my + sg * 133 + y) for x, y in semse_noktalari(15, 25, n=3, tomb=0.12, uc=0.32, x0=0.26)], f)); k.altin(sb, dolgu=True); k.cizgi(sb, (104, 76, 24, 170), w=0.6)

# ---------------------------------------------------------------- iki yandaki çini vazolar ve çiçekleri
VZ_H = 150.0                                        # vazonun boyu; ayağı (0, 0)
VZ_A, VZ_I = 22.5, 19.0                             # ağzın dış ve iç yarıçapı
VAZO_X, VAZO_Y = PANO_X, 990.0                      # iki vazonun ekseni ve halıdaki ayak çizgisi: ağızları çininin üstünde açık durur, rahle bir adım önde kalır
VZ_PR = [(23, 0), (24, 3), (22, 8), (17, 13), (15.5, 17), (22, 26), (34, 38), (42.5, 52), (44.5, 64), (41, 78), (32, 92), (22, 105), (16, 118), (14, 130), (15.5, 140), (21, 148), (22.5, 150)]      # yarı profil: (yarıçap, yerden yükseklik)
def _yc(Y): return np.interp(Y, *[np.array(q, float) for q in zip(*[(b, a) for a, b in vz_yogun])])
def _yogun(P, n=8):
    """Catmull-Rom: profil noktalarının arasını yumuşak doldurur"""
    P = np.array([P[0]] + list(P) + [P[-1]], float); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o + [tuple(P[-2])]
vz_yogun = _yogun(VZ_PR)
def vazo(k):
    """lapis zeminli çini vazo: vuruşlar gövdenin biçimini izler; süsü gövdeye sarılır (kenara doğru daralır)"""
    S = lambda fi, Y: (math.sin(fi) * float(_yc(Y)), -Y + 0.70 * EGIM * math.cos(fi) * float(_yc(Y)))              # gövdede açı ve yükseklik → nokta; öndeki noktalar aşağıda (yukarıdan bakış)
    yan_ = [(a, -b) for a, b in vz_yogun]; dp = [S(f, 0) for f in np.linspace(math.pi / 2, -math.pi / 2, 9)][1:-1]; us = [(-VZ_A * math.cos(t), -VZ_H - VZ_A * EGIM * math.sin(t)) for t in np.linspace(0, math.pi, 13)][1:-1]
    g = yol([(-a, b) for a, b in yan_] + us + yan_[::-1] + dp); r = k.rng; k.doldur(g, '#3B69B2')
    k.c.save(); k.g.save(); k.c.clipPath(g, skia.ClipOp.kIntersect, True); k.g.clipPath(g, skia.ClipOp.kIntersect, True)
    for _ in range(420):
        fi = r.uniform(-1.5, 1.5); Y0 = r.uniform(-12, VZ_H); L = r.uniform(16, 44); u = math.sin(fi); f = r.normal(0, 0.045) + (-0.36 * (0.15 - u) if u < 0.15 else 0.30 * math.sin(math.pi * min(1, (u - 0.15) / 0.80)))
        sp = serit([S(fi, Y) for Y in np.linspace(max(0, Y0), min(VZ_H, Y0 + L), 8)], r.uniform(2.2, 4.6), w_fn=KUT_UC)
        if sp is not None: k.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(ton(C('#3B69B2'), f)[:3] + (int(r.uniform(90, 190)),))))
    kuş = lambda Y, w: k.altin(yumusak_yol([S(f, Y) for f in np.linspace(-1.55, 1.55, 15)], False, 0.5), w=w)
    # karın: gövdeye sarılan altın dal, iki yanında beyaz ve mercan pençler; omuzda beyaz yaprak dizisi
    dal = [S(f, 56 + 8.5 * math.cos(f * 3.35)) for f in np.linspace(-1.5, 1.5, 61)]; k.altin(yumusak_yol(dal, False, 0.5), w=1.5)
    for i in range(3, 58, 4):
        (x0, y0), (x1, y1) = dal[i], dal[i + 1]; al = math.atan2(y1 - y0, x1 - x0); sx = max(0.3, math.cos(-1.5 + 3.0 * i / 60)); altin_yaprak(k, x0, y0, al + (0.95 if (i // 4) % 2 else -0.95) * (1 if x0 >= 0 else -1), 8.5 * (0.45 + 0.55 * sx), 3.6)
    for f, Y, r_, rn in ((0, 51, 8.6, '#F7F1E8'), (-0.92, 62, 7.0, '#F7F1E8'), (0.92, 62, 7.0, '#F7F1E8'), (-0.46, 71, 5.0, '#E3857C'), (0.46, 71, 5.0, '#E3857C'), (-0.50, 42, 4.6, '#E3857C'), (0.50, 42, 4.6, '#E3857C')):
        x, y = S(f, Y); k.c.save(); k.g.save()
        for c in (k.c, k.g): c.translate(x, y); c.scale(max(0.55, math.cos(f)), 1)
        penc(k, 0, 0, r_, renk=rn, orta='#C8463B' if rn == '#F7F1E8' else '#F7F1E8', n=5); k.c.restore(); k.g.restore()
    for f in np.linspace(-1.44, 1.44, 15): x, y = S(f, 83.5); cini_yaprak(k, x, y, -math.pi / 2 + 0.40 * math.sin(f), 11.5, 6.6 * max(0.25, math.cos(f)), '#C9D6EC', None, 1, 0.0)
    for Y, w in ((15, 1.5), (31, 1.2), (83, 1.3), (118, 1.2), (138, 1.3)): kuş(Y, w)
    k.golgele(g, (-45, 0), (45, 0), [(12, 24, 58, 128), (12, 24, 58, 30), (255, 255, 255, 0), (255, 255, 255, 48), (24, 42, 84, 40)], [0, 0.30, 0.55, 0.80, 1])
    k.c.restore(); k.g.restore()
    for a, b, c in ((VZ_A, VZ_A * EGIM, None), (VZ_I, VZ_I * EGIM * 0.92, (20, 32, 62, 255))):              # ağız: kalın dudak ve koyu iç
        o = skia.Path(); o.addOval(skia.Rect(-a, -VZ_H - b, a, -VZ_H + b))
        if c: k.doldur(o, c); k.altin(o, w=0.9)
        else: k.doldur(o, '#6B93CF'); k.altin(o, w=1.3)
    k.altin(g, w=1.4)

def vazo_cicegi(k, tur, s, dx, boy, eg, yapraklar):
    """vazodan çıkan tek çiçek: (0, 0) ağızdaki dibi, (dx, −boy) başın sap ucu; eg: başın eğimi (radyan)"""
    p = dal_noktalari((0, 0), (dx * 0.05, -boy * 0.46), (dx - math.sin(eg) * boy * 0.36, -boy + math.cos(eg) * boy * 0.36), (dx, -boy), 30); sap_ciz(k, p, 4.2)
    for u, yn, L, w in yapraklar:
        x, y, th = yon(p, u); yaprak(k, x, y, L, th + yn, w, bukum=0.34 * (1 if abs(yn) > 0.5 else 0.6))
    CICEKLER[tur](k, dx, -boy, s, egim=eg, sapli=False, seed=5)

# ---------------------------------------------------------------- halı: Uşak; zemin sade sıcak kırmızı, altta tek lacivert şemse göbek
HMY, HRX, HRY = 1794.0, 250.0, 350.0                # göbek merkezi, göbeğin yarı eni ve yarı boyu (tığ içinde)
HALI, LACI = '#8A2E2A', '#22396A'
def hali_yer(x, y): return (EKS + (x - EKS) * (1 + 0.00036 * (y - HMY)), y)      # yere yatan halı: uzaktaki uç hafifçe daralır
def ic_yol(p, d):
    """yolun d kadar içeri çekilmişi (kontura paralel)"""
    s = skia.Path(); skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2 * d, StrokeJoin=skia.Paint.kRound_Join).getFillPath(p, s); return skia.Op(p, s, skia.PathOp.kDifference_PathOp)

def ton_dal(k, P, renk, sg=1, w=4.2, yl=27, yw=10.5, adim=31, cicek=(), uc=0, ters=1, bas=0.02, son=0.97, bos=()):
    """zemine ton-üstü-ton dokunmuş bahar dalı (göbekteki dalın tek renk eşi): almaşık yapraklar, kısa saplı pençler, uçta lale; cicek=[(u, yan, r)].
    Tek renkte üst üste binen iki biçim leke olur: pençe ya da bos=[(x, y, r)] yerlerine değecek yaprak konmaz"""
    q = tasi([(EKS + sg * x, y) for x, y in _yogun(P, 12)], hali_yer); L = float(np.linalg.norm(np.diff(np.array(q), axis=0), axis=1).sum()); k.doldur(serit(q, w, w_fn=lambda t: 1.0 - 0.30 * t), renk)
    dolu = [(*hali_yer(EKS + sg * x, y), r_) for x, y, r_ in bos]
    for u, yn, r_ in cicek:
        x, y, th = yon(q, u); t2 = th + sg * yn * 1.15; d = r_ * 1.2 + 6; x2, y2 = x + math.cos(t2) * d, y + math.sin(t2) * d; dolu.append((x2, y2, r_))
        k.doldur(serit(_egri((x, y), (x + math.cos(th) * d * 0.5, y + math.sin(th) * d * 0.5), (x2, y2), 6), w * 0.7), renk); k.doldur(yumusak_yol(_tac(x2, y2, r_, 5, t2 - math.pi / 5, basik=1.0, girinti=0.62), True, 0.9), renk)
        c = skia.Path(); c.addCircle(x2, y2, r_ * 0.30); k.doldur(c, HALI)
    n = max(2, int(L * (son - bas) / adim))
    for i in range(n):
        x, y, th = yon(q, bas + (son - bas) * (i + 0.5) / n); yn = ters * sg * (1 if i % 2 else -1); f = 1 - 0.25 * i / n; a = th + yn * 0.80
        if all(math.hypot(x + math.cos(a) * yl * f * v - bx, y + math.sin(a) * yl * f * v - by) > br + yw * 0.4 + 5 for bx, by, br in dolu for v in (0.35, 0.7, 1.0)): cini_yaprak(k, x, y, a, yl * f, yw * f, renk, None, 1, -0.16 * yn)
    if uc: x, y, th = yon(q, 0.999); k.doldur(yumusak_yol(_dn([(0, 0.04), (-0.36, -0.10), (-0.42, -0.52), (-0.38, -1.0), (-0.17, -0.70), (0, -1.10), (0.17, -0.70), (0.38, -1.0), (0.42, -0.52), (0.36, -0.10)], x, y, uc, th + math.pi / 2), True, 0.35), renk)

def hali_zemini(k):
    x0, x1, y1 = -30, 1110, 1950; p = dikd(x0, HY0 - 4, x1, y1); r = k.rng
    k.boya(p, HALI, mod='yatay', vurus_w=6.5, sapma=0.020, yogunluk=2.0, uzunluk=(6, 15), alfa=(0.30, 0.60))
    ys = np.linspace(HY0, y1, 24); k.golgele(p, (0, HY0), (0, y1), [((255, 190, 150) if i % 2 else (40, 6, 6)) + (int(r.uniform(3, 11)),) for i in range(24)], [(y - HY0) / (y1 - HY0) for y in ys])     # abraş: dokumada yatay ton geçişleri
    b0, b1 = HY0 + 3, HY0 + 29; b = dikd(x0, b0, x1, b1)                       # duvar dibi bordürü
    k.boya(b, LACI, mod='yatay', vurus_w=4, sapma=0.05, yogunluk=1.8, uzunluk=(5, 12), alfa=(0.35, 0.7)); n = 19; ad = 30.0
    for i in range(-n, n + 1):
        x, y = EKS + i * ad, (b0 + b1) / 2; k.altin(yol([(x - 7.2, y), (x, y - 5.0), (x + 7.2, y), (x, y + 5.0)]), dolgu=True)
        c = skia.Path(); c.addCircle(x + ad / 2, y, 1.7); k.altin(c, dolgu=True)
    for y, w in ((b0, 1.4), (b1, 1.8), (b1 + 5, 0.9)): k.altin(yol([(x0, y), (x1, y)], False), w=w)
    k.golgele(dikd(x0, HY0 - 4, x1, HY0 + 90), (0, HY0), (0, HY0 + 90), [(26, 6, 8, 110), (26, 6, 8, 34), (26, 6, 8, 0)], [0, 0.4, 1])          # duvar dibinde yumuşayan gölge

def bahar_dali(k, P, D, w=2.3, yl=14, adim=17, cicek=(), uc=None, sg=1, ters=1, bas=0.03, son=0.97):
    """bahar açmış altın dal: yaprakları almaşık; cicek=[(u, yan, r, renk)]: dalın u yerinden kısa sapla ayrılan penç; uc=(tür, boy, ek eğim): dalın ucundaki çiçek"""
    q = tasi([(sg * x, y) for x, y in _yogun(P, 10)], D); altin_dal(k, q, w=w, adim=adim, yl=yl, yw=yl * 0.42, ters=ters * sg, bas=bas, son=son)
    for u, yn, r_, rn in cicek:
        x, y, th = yon(q, u); t2 = th + sg * yn * 1.15; L = r_ * 1.25 + 3; x2, y2 = x + math.cos(t2) * L, y + math.sin(t2) * L
        if yn: k.altin(yol(_egri((x, y), (x + math.cos(th) * L * 0.5, y + math.sin(th) * L * 0.5), (x2, y2), 6), False), w=1.4)
        penc(k, x2, y2, r_, renk=rn, orta='#C8463B' if rn != MRC else '#F7F1E8', n=5, faz=t2)
    if uc: x, y, th = yon(q, 0.999); CICEKLER[uc[0]](k, x, y, uc[1], egim=th + math.pi / 2 + sg * uc[2], sapli=False, seed=3)
BYZ, MRC, GOK_ = '#F7F1E8', '#E3857C', '#8FB2DE'

def hali_gobegi(k):
    """lacivert şemse ve salbeği, merkezi (0, 0). İçinde eksene göre ayna, içeri kıvrılan bahar açmış altın dallar; eksende lale ve karanfil. İri yuvarlak çiçek çifti yok (göz ya da yüz okunmaz), altı üstünden farklı (çark olmaz)"""
    D = lambda x, y: tuple(np.subtract(hali_yer(x + EKS, y + HMY), (EKS, HMY)))
    ds = yol(tasi(semse_noktalari(HRX, HRY, uc=0.13, us=1.28, x0=0.16, tomb=0.15), D)); o1 = ic_yol(ds, 11)
    k.guas(ds, '#3C5E9E', 'yatay', w=6, sapma=0.04, boy=(4, 10)); k.guas(o1, LACI, 'yatay', w=8, sapma=0.030, koyu='#1A2C54', boy=(5, 12))
    k.altin(ds, w=3.0); k.altin(o1, w=1.6); k.altin(ic_yol(ds, 18), w=0.8)
    k.altin(yol(tasi([(0, 320), (0, -200)], D), False), w=2.8)
    for y in (-178, -156, -134, -58, -36, -14, 62, 84, 106, 200, 222):
        for sg in (-1, 1): ciftyap(k, *D(0, y), -math.pi / 2 + sg * 0.82, 17, 7.0)
    for sg in (1, -1):
        K = dict(D=D, sg=sg)
        # dış dal: kenarı izler, tepede içeri kıvrılır, ucu sarımın içinde yukarı bakar
        bahar_dali(k, [(0, 296), (70, 272), (140, 208), (182, 122), (194, 28), (182, -54), (150, -122), (104, -166), (62, -164), (38, -130), (52, -92), (82, -92), (92, -118)], w=2.7, yl=15, **K,
                   cicek=[(0.09, 1, 11, MRC), (0.155, -1, 13, BYZ), (0.235, 1, 12, GOK_), (0.31, -1, 11, MRC), (0.385, 1, 13, BYZ), (0.455, -1, 12, MRC), (0.52, 1, 11, GOK_), (0.592, 1, 11.5, BYZ), (0.672, 1, 10.5, MRC), (0.835, 1, 9, GOK_)], uc=('lale', 28, 0.0))      # eksenin iki yanında yan yana beyaz çift bırakılmaz (yüz okunmaz)
        # iç dal: eksendeki saptan ayrılır, ters yönde kıvrılır
        bahar_dali(k, [(0, 196), (38, 178), (92, 136), (128, 70), (130, 6), (106, -36), (68, -40), (42, -10), (54, 20), (77, 20), (85, 1)], w=2.4, yl=13, ters=-1, **K,
                   cicek=[(0.12, 1, 11, BYZ), (0.22, -1, 12, MRC), (0.33, 1, 12, BYZ), (0.445, 1, 10.5, GOK_), (0.56, 1, 11, BYZ), (0.655, 1, 10, MRC)], uc=('karanfil', 24, 0.0))
        bahar_dali(k, [(0, 146), (24, 130), (54, 106), (66, 78)], w=1.8, yl=10, **K, cicek=[(0.55, 1, 9, MRC)], uc=('lale', 22, 0.0), bas=0.14)
    CICEKLER['lale'](k, *D(0, -196), 52, egim=0, sapli=False, seed=4); CICEKLER['karanfil'](k, *D(0, -76), 47, egim=0, sapli=False, seed=4); CICEKLER['lale'](k, *D(0, 44), 46, egim=0, sapli=False, seed=6)
    # salbek: aynı biçimin küçüğü, içinde tek lale; ince altın sapla göbeğe bağlı (iç içe halka, ortada benek yok: boncuk okunmaz)
    sb = yol(tasi([(x, y - HRY - 50) for x, y in semse_noktalari(25, 34, n=3, tomb=0.11, uc=0.28, us=1.6, x0=0.22)], D)); k.guas(sb, LACI, 'yatay', w=5, sapma=0.03); k.altin(sb, w=2.3)
    CICEKLER['lale'](k, *D(0, -HRY - 38), 25, egim=0, sapli=False, seed=4); k.altin(yol([D(0, -HRY + 2), D(0, -HRY - 17)], False), w=1.7)
    for pp, yn_, kl in ((ds, -1, 3.0), (sb, -1, 2.3), (sb, 1, 2.3)):      # uçlar küt kesilmez: çizgi kalınlığından ince sapa iner
        bb = pp.computeTightBounds(); y_ = bb.top() if yn_ < 0 else bb.bottom(); x_ = min((abs(pp.getPoint(i).y() - y_), pp.getPoint(i).x()) for i in range(pp.countPoints()))[1]
        k.altin(serit([(x_, y_ - yn_ * 3), (x_, y_ + yn_ * 2.5), (x_, y_ + yn_ * 8)], kl, w_fn=lambda t: (1 - t) ** 0.7 + 0.03), dolgu=True)
    for p in (ds, sb): k.golgele(p, (0, -HRY), (0, 200), [(24, 14, 34, 50), (24, 14, 34, 70)])          # yerdeki halı Mushaf'tan bir ton geride durur

TON = '#983C33'
def hali_kenarlari(k):
    """göbeğin iki yanında, mana kuşağının altında: zeminden bir ton açık, içeri sarılan bahar dalları (ipek parlaması gibi, fısıltı düzeyinde)"""
    for sg in (-1, 1):
        ton_dal(k, [(352, 2010), (330, 1920), (322, 1810), (314, 1700), (322, 1590), (366, 1500), (446, 1470), (516, 1512), (520, 1590), (462, 1632), (404, 1598), (412, 1546), (448, 1560)], TON, sg, w=5.0, uc=38,
                cicek=[(0.10, 1, 17), (0.258, 1, 18), (0.33, 1, 18), (0.45, -1, 16), (0.555, 1, 18), (0.66, -1, 16), (0.77, 1, 16)])
        ton_dal(k, [(323, 1830), (356, 1776), (424, 1744), (498, 1764), (520, 1826), (474, 1868), (420, 1846), (436, 1812)], TON, sg, ters=-1, uc=32, cicek=[(0.22, -1, 15), (0.40, 1, 17), (0.58, -1, 15), (0.76, 1, 13)])
        ton_dal(k, [(326, 1580), (302, 1512), (244, 1454), (172, 1436), (122, 1462)], TON, sg, ters=-1, w=3.8, yl=24, yw=9.5, uc=28, cicek=[(0.30, 1, 15), (0.52, -1, 14), (0.74, 1, 13)])

def oda_halisi(k):
    """bütün halı: zemin ve duvar dibi bordürü, ton-üstü-ton dallar, tek lacivert göbek"""
    hali_zemini(k); hali_kenarlari(k)
    for c in (k.c, k.g): c.save(); c.translate(EKS, HMY)
    hali_gobegi(k); k.c.restore(); k.g.restore()

# ---------------------------------------------------------------- pencereden görünen yer ve gölgeler
MZ = PB - 36.0                                      # pencereden görünen Ravza'nın bastığı çizgi: itiş boyunca denizliğin hep üstünde kalır
def cayir_zemini(k):
    """pencereden görünen yer, 2. sahnedeki bahçenin küçüğü: ufukta soluk çayır, önünde Ravza'nın ve selvilerin bastığı koyu çayır"""
    ust = lambda y, a, f: [(x, y + a * math.sin(x / 88 + f) + a * 0.5 * math.sin(x / 33 + f)) for x in np.linspace(290, 810, 27)]
    p = yumusak_yol([(290, MZ + 120)] + ust(MZ - 33, 1.8, 1.3) + [(810, MZ + 120)], True, 0.2)
    k.boya(p, '#7EAB86', mod='yatay', vurus_w=3.6, sapma=0.05, yogunluk=2.0, uzunluk=(5, 11), koyu='#6C9B78', acik='#98BE9C', seyrek=0.06)
    p = yumusak_yol([(290, MZ + 120)] + ust(MZ - 9, 1.0, 0.2) + [(810, MZ + 120)], True, 0.2)
    k.boya(p, 'cimen', mod='yatay', vurus_w=3.8, sapma=0.05, yogunluk=2.2, uzunluk=(6, 14), koyu='#437F4F', acik='#6BA873', seyrek=0.07, alfa=(0.35, 0.75))
    for x0, x1, y, h, a in ((432, 654, MZ + 1, 5.0, 120), (404, 432, MZ - 4, 2.6, 110), (655, 681, MZ - 4, 2.6, 110)):      # Ravza'nın ve iki selvinin dibinde temas gölgesi
        o = skia.Path(); o.addOval(skia.Rect(x0, y - h, x1, y + h)); bulanik(k, o, (24, 62, 40, a), h * 0.45)

def uzaklik_tulu(cv, t, a):
    """pencereden görünen yerin üstündeki çok ince hava payı: dışarısı bir adım geride durur, odanın en doygun yeşili Mushaf'ın kapağı olur"""
    cv.drawRect(skia.Rect(300, 100, 780, 760), skia.Paint(Color=skia.Color(228, 236, 242, int(23 * a))))

def ravza_ve_cicekler(k):
    """uzakta Ravza bütünüyle; önünde iki sıra lale, karanfil ve ak gül. Çiçekler filmin öbür çiçekleriyle aynı elden, büyük çizilip küçültülür: konturları incelir"""
    r = k.rng; ravza(k, 552, MZ, 0.36, True, seed=3); tur = ('beyaz_gul', 'lale', 'karanfil')
    for y, s, x0, x1, n0 in ((MZ + 13, 5.6, 414.5, 666, 0), (MZ + 23, 8.4, 352, 730, 2)):      # şaşırtmalı iki sıra: yan yana gelen hiçbir iki çiçek aynı tür değil, açıklığın kenarında yarım kalan baş yok
        for i, x in enumerate(np.arange(x0, x1, 25.0)):
            x = x + r.normal(0, 0.7); yy = y + r.normal(0, 0.6); f = s * r.uniform(0.94, 1.06) / 26
            k.c.save(); k.c.translate(x, yy); k.c.scale(f, f); CICEKLER[tur[(i + n0) % 3]](k, 0, 0, 26, egim=r.normal(0, 0.05), seed=int(r.integers(99))); k.c.restore()

def oda_duvari(k):                                  # ortak modüldeki duvar() ile karışmasın
    k.beyaz_boya(dikd(-30, -30, 1110, BANT0 + 4), 'yatay', vurus_w=11, guc=0.55); k.golgele(dikd(-30, -30, 1110, BANT0), (0, BANT0), (0, BANT0 - 190), [(150, 132, 104, 40), (150, 132, 104, 0)])
    k.golgele(dikd(-30, -30, 1110, BANT0), (0, 0), (620, 0), [(130, 112, 90, 13), (130, 112, 90, 0)])
    for x in PANO_X: pano_zemini(k, x)
    pencere_kasasi(k)
    cini_zemini(k, -30, 1110, BANT1, HY0 - 11); k.golgele(dikd(-30, BANT1, 1110, BANT1 + 15), (0, BANT1), (0, BANT1 + 15), [(70, 84, 104, 72), (70, 84, 104, 0)])
    kirmizi_bant(k, -30, 1110, BANT0, BANT1 - BANT0); kirmizi_bant(k, -30, 1110, HY0 - 12, 12, baklava=False); k.sil(kemer(EKS, PB, PW, PH))

def temas_golgeleri(k):
    """rahlenin ve vazoların halıya düşen kısa, yumuşak gölgesi (ışık sağdan: gölge hafif sola); arkalarındaki çiniye de belli belirsiz bir koyuluk düşer"""
    cn = dikd(0, BANT1 + 2, 1080, HY0); bulanik(k, yol([(EKS - 208, RT - 8), (EKS + 192, RT - 8), (EKS + 170, HY0 + 2), (EKS - 200, HY0 + 2)]), (52, 64, 92, 44), 10, cn); bulanik(k, yol([(EKS - 208, RT - 6), (EKS - 180, RT - TD + 8), (EKS + 168, RT - TD + 8), (EKS + 192, RT - 6)]), (52, 64, 92, 38), 8, cn)
    for x in VAZO_X: bulanik(k, yol([(x + (a + 5) * sg - 7, VAZO_Y - b) for sg, P in ((-1, vz_yogun), (1, vz_yogun[::-1])) for a, b in P]), (52, 64, 92, 46), 5, cn)
    bulanik(k, yol([(EKS - 190, RA - 16), (EKS + 180, RA - 16), (EKS + 186, RA + 3), (EKS - 200, RA + 6)]), (30, 5, 8, 150), 9); bulanik(k, yol([(EKS - 184, RA - 4), (EKS + 184, RA - 4), (EKS + 182, RA + 2), (EKS - 188, RA + 2)]), (22, 3, 5, 150), 2.6)
    for x in VAZO_X:
        for rx, ry, dx, a, b in ((44, 12, -7, 130, 7), (26, 7, -2, 150, 2.4)):
            o = skia.Path(); o.addOval(skia.Rect(x + dx - rx, VAZO_Y - ry + 1, x + dx + rx, VAZO_Y + ry + 1)); bulanik(k, o, (30, 5, 8, a), b)

def vazo_onu(k):
    """vazonun, sapların önünde kalan bölümü: ağzın ön dudağından aşağısı"""
    vazo(k); k.sil(yol([(-60, -190), (60, -190), (60, -VZ_H), (VZ_I, -VZ_H)] + [(VZ_I * math.cos(t), -VZ_H + VZ_I * EGIM * 0.92 * math.sin(t)) for t in np.linspace(0, math.pi, 17)] + [(-60, -VZ_H)]))
