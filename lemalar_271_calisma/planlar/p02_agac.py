# p02 yardımcı modülü: çiçek örtüsünün altındaki hasta, çarpık iç ağaç (tek geometri; gün ve loş ışığı), iskelet kemikleri
# (yalpalamada bükülme için), sarkık ölü çiçekler ve p02 sprite'ları. Yalnız p02 kullanır. Bütün koordinatlar dünya birimidir.
#
# Ağacın dili (mana: "güzel süslü çarşafın içinde gayet çirkin, sarhoş, sersem"):
#  - gövde burgulu (kabuk olukları gövdenin çevresinde sarmal döner) ve kırık: tacın içinde bir yerde kırılıp sola yığılmış,
#    kırığın yerinde kabarık bir iyileşme bileziği; tepesi sola sarkar (ayakta duramayan bir gövde);
#  - asimetrik iki büyük ur (alt gövdede sağda, sol kolun dibinde) ve sağ kolda uzun bir kanser yarası;
#  - sağ üst kol dirseğinden kırılmış, kabuğuna asılı sarkar; şerit şerit soyulup sarkan kabuklar; zeytin-gri çürük lekeleri;
#  - dallara yapışık kalmış büzüşmüş çiçek kalıntıları ve birkaç sarkık ölü çiçek;
#  - en çirkin yer tek bir küme: koparılmış kolun kıymıklı kütüğü + kabuğu aşağı doğru yırtılmış, içi çürümüş uzun yara + yarık.
#  Yüz çağrışımı olmasın diye: yuvarlak/badem biçimli açık leke, yan yana iki benek, yatay ağız gibi yarık YOK; yara dikine,
#  düzensiz, tek; urlar aynı yükseklikte eşleşmez.
import sys, os, math, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ogeler import *
from katmanlar import katman

SIL_YOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache', 'p02_siluet.npy')
TABAN = (612.0, 727.0)

# ================================================================================ ince maske
def ince_maske(tv, pts, titreme=0.0, frek=0.05, seed=None):
    """tv.maske_poly gibi, ama kontur 0,4 birim aralıkla örneklenir: küçük biçimler (yaprak, sap, dal ucu) köşelenmez."""
    P = tv.P(pts)
    P = yeniden_ornekle(np.vstack([P, P[:1]]), 0.4 * tv.olcek)
    if titreme > 0:
        P = el_titremesi(P, titreme * tv.olcek, frek / tv.olcek, np.random.default_rng(seed if seed is not None else 0))
    m = np.zeros((tv.H, tv.W), np.uint8)
    cv2.fillPoly(m, [np.round(P * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
    return m.astype(np.float32) / 255.0

def ince_sekil(tv, kontrol, model, aci=math.pi / 2, en=1.0, seed=0, titreme=0.1, kenar=0.2, jit=0.02):
    """ogeler.boya_sekil'in küçük biçimler için sürümü (ince_maske ile)."""
    m = ince_maske(tv, kapali_bezier(np.asarray(kontrol, np.float32), 120), titreme=titreme, frek=0.15, seed=seed)
    tv.boya(m, model, aci=aci, boylar=((en, en * 3.2, 1.0), (en * 0.6, en * 2, 0.7)), jit=jit, aci_jit=0.15, kenar_sirt=kenar, seed=seed)
    return m

def serit(tv, pts, w0, w1, renk, alfa=1.0, adim=0.8):
    """Temiz kenarlı, iki ucu sivrilen ince şerit (yarık, lif)."""
    c = yeniden_ornekle(bezier(np.asarray(pts, np.float32), 40), adim)
    if len(c) < 3: return
    d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1)
    s = np.linspace(0, 1, len(c)); w = (w0 + (w1 - w0) * s) * np.sin(np.pi * np.clip(s * 0.92 + 0.04, 0, 1)) ** 0.6 / 2
    m = ince_maske(tv, np.vstack([c + n * w[:, None], (c - n * w[:, None])[::-1]]))
    tv.duz(m * alfa, renk)

def _serit_poly(c, w):
    d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; n = np.stack([-d[:, 1], d[:, 0]], 1)
    return np.vstack([c + n * (w[:, None] / 2), (c - n * (w[:, None] / 2))[::-1]])

# ================================================================================ geometri
def _egri(pts, adim=0.8):
    return yeniden_ornekle(bezier(np.array(pts, np.float32), 260), adim)

def kamci(wb, us=1.4, uc=0.32):
    """Kökten uca kesintisiz incelen kamçı profili: w(s) = wb·(1-0,93s)^us; uçta ~0,3 birim."""
    return lambda s: np.maximum(uc, wb * (1 - 0.93 * s) ** us)

class Dal:
    """Kökten uca sivrilen tüp. w: [(s, tam en)] ya da w(s). uc: 'kamci' (sivri), 'kirik' (kıymıklı kırık uç).
    sis: [(s, yarıçap, ek en)] şişkinlik. kemik: [(s0, kemik no)] (s0'dan sonra o kemik)."""
    def __init__(self, pts, w, derece, uc='kamci', ad='', sis=(), kemik=((0.0, 0),), adim=0.8):
        self.c = _egri(pts, adim)
        seg = np.linalg.norm(np.diff(self.c, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
        self.L = float(L[-1]); self.s = L / max(L[-1], 1e-6)
        if callable(w): self.w = np.asarray(w(self.s), np.float32)
        else:
            sp, wp = zip(*w); self.w = np.interp(self.s, sp, wp).astype(np.float32)
        for (s0, r, e) in sis:
            self.w += e * np.exp(-((self.s - s0) * self.L / r) ** 2)
        d = np.gradient(self.c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        self.d = d; self.n = np.stack([-d[:, 1], d[:, 0]], 1)
        self.derece, self.uc, self.ad, self.kemik = derece, uc, ad, tuple(kemik)

    def nokta(self, s):
        return int(np.clip(round(s * (len(self.c) - 1)), 0, len(self.c) - 1))

    def purus(self, rng, n, genlik=0.22, s_ar=(0.08, 0.85)):
        """Boğumlu, şişkin-çökük kalınlık: düzgün tüp değil (hasta, budaklı dal)."""
        f = np.ones_like(self.w)
        for _ in range(n):
            s0 = rng.uniform(*s_ar); r = rng.uniform(3.5, 9.0)
            e = genlik * (rng.uniform(0.5, 1.0) if rng.random() < 0.7 else -rng.uniform(0.3, 0.6))
            f += e * np.exp(-((self.s - s0) * self.L / r) ** 2)
        self.w = (self.w * f).astype(np.float32)
        return self

    def kemik_at(self, s):
        b = self.kemik[0][1]
        for (s0, k) in self.kemik:
            if s >= s0: b = k
        return b

    def poly(self, rng=None):
        w = self.w / 2.0; c, n, d = self.c, self.n, self.d
        sol, sag = c + n * w[:, None], c - n * w[:, None]
        if self.uc != 'kirik':
            uc = c[-1] + d[-1] * max(0.25, float(w[-1]) * 2.0)          # sivri uç (yuvarlak kapak yok)
            return np.vstack([sol, [uc], sag[::-1]])
        # kırık uç: farklı boylarda, eğik kıymıklar; V çentik değil (en uzun kıymık bir yanda, ortası alçak değil düzensiz)
        rng = rng or np.random.default_rng(7)
        we = float(w[-1])
        k = 7; u = np.linspace(0, 1, k)
        boy = rng.uniform(0.15, 0.7, k) * we
        j = int(rng.choice([1, 2, k - 3, k - 2])); boy[j] = we * rng.uniform(1.6, 2.3)     # tek uzun lif, kenara yakın
        if j > 0: boy[j - 1] = boy[j] * 0.55
        boy[0] = rng.uniform(0.0, 0.25) * we; boy[-1] = rng.uniform(0.0, 0.3) * we
        jag = []
        for q in range(k):
            p = sol[-1] * (1 - u[q]) + sag[-1] * u[q]
            jag.append(p + d[-1] * boy[q] + n[-1] * rng.normal(0, 0.12 * we))
            if 0 < q < k - 1:   # kıymıklar arasında kısa geri çekilme (sivri lifler)
                p2 = sol[-1] * (1 - (u[q] + u[q + 1]) / 2) + sag[-1] * ((u[q] + u[q + 1]) / 2)
                jag.append(p2 + d[-1] * min(boy[q], boy[q + 1]) * rng.uniform(0.2, 0.6))
        return np.vstack([sol, np.array(jag), sag[::-1]])

def siluet():
    """Çiçek örtüsünün birleşik silüeti (x 0..1000, y 0..700), içe 4 birim aşındırılmış."""
    return np.load(SIL_YOL)

def _icerde(S, pts):
    p = np.round(np.asarray(pts)).astype(int)
    ok = (p[:, 0] >= 0) & (p[:, 0] < S.shape[1]) & (p[:, 1] >= 0) & (p[:, 1] < S.shape[0])
    if not ok.all(): return False
    return bool(S[p[:, 1], p[:, 0]].all())

_OCC = {}
def _isle(d, pay=2.0):
    """Kabul edilen dalı çakışma ızgarasına kendi numarasıyla işler (1 px = 1 birim)."""
    occ = _OCC['o']; _OCC['n'] = _OCC.get('n', 0) + 1; d.no = _OCC['n']
    for i in range(0, len(d.c) - 1, 2):
        cv2.circle(occ, (int(round(d.c[i][0])), int(round(d.c[i][1]))), int(round(d.w[i] / 2 + pay)), d.no, -1)

def _carpisir(ch, P, i):
    """Çocuk dal, ebeveyni dışında bir dalı keser ya da ona çok yaklaşırsa True."""
    occ = _OCC['o']; b = P.c[i]; r0 = float(P.w[i]) / 2 + 4
    for k in range(0, len(ch.c), 2):
        q = ch.c[k]
        x, y = int(round(q[0])), int(round(q[1]))
        if not (0 <= x < occ.shape[1] and 0 <= y < occ.shape[0]): continue
        v = occ[y, x]
        if v == 0 or v == getattr(P, 'no', -1): continue
        if np.hypot(*(q - b)) < r0: continue
        return True
    return False

def _zikzak(pts, rng, amp):
    """İç kontrol noktalarını yanlara iterek eğriyi kırık-kırık (budaklı) yapar."""
    p = np.array(pts, np.float32)
    for i in range(1, len(p) - 1):
        t = p[i + 1] - p[i - 1]; t /= np.linalg.norm(t) + 1e-6
        p[i] += np.array([-t[1], t[0]]) * rng.normal(0, amp)
    return p

def _supurge(P, s0, rng, S, out, n=14, boy=(6, 15)):
    """Cadı süpürgesi: dalda şişkin bir düğümden her yöne çıkan, kıvrık, çok ince sık sürgünler (hastalık belirtisi)."""
    i = P.nokta(s0); b = P.c[i]; a0 = math.atan2(P.d[i, 1], P.d[i, 0])
    ust = 1 if math.sin(a0 + 0.5) < math.sin(a0 - 0.5) else -1        # dalın üst yanı (yelpaze yukarı açılır)
    for k in range(n):
        for deneme in range(10):
            a = a0 + ust * rng.uniform(0.25, 1.35) + rng.normal(0, 0.08)
            L = rng.uniform(*boy); pts = [b + np.array([math.cos(a), math.sin(a)]) * float(P.w[i]) * 0.3]; aa = a
            for q in range(4):
                aa += rng.normal(0, 0.26) + 0.08 * _fark(aa, -math.pi / 2)
                pts.append(pts[-1] + np.array([math.cos(aa), math.sin(aa)]) * L / 4)
            pts = np.array(pts)
            if _icerde(S, pts):
                out.append(Dal(pts, kamci(rng.uniform(1.3, 2.0), us=1.1, uc=0.28), P.derece + 2, kemik=((0, P.kemik_at(s0)),)))
                break

def _fark(a, b):
    return math.atan2(math.sin(b - a), math.cos(b - a))

def _filizle(P, rng, S, out, derin, n_ar, s_ar, boy_ar, en_ar=(0.5, 0.66), turler=None, asagi=False):
    """Hasta ağacın dal dili: çocuk dallar akış yönüne 24–60° açıyla, seyrek ve düzensiz; uç yapısı çeşitli:
    sivri kamçı, aşağı sarkan uç, kırık güdük. Uca yakın çıkan çocuk kısa kalır (eşit boylu çatal/U dip yok); her dal
    kökten uca kesintisiz incelir. Taç silüetinin dışına taşan ya da başka dalı kesen dal denenmez."""
    turler = turler or (('kamci', 0.5), ('sarkik', 0.3), ('kirik', 0.2))
    k = int(rng.integers(*n_ar))
    if k <= 0: return
    ss = []
    for _ in range(60):
        if len(ss) >= k: break
        s0 = rng.uniform(*s_ar)
        if all(abs(s0 - q) > 0.1 for q in ss): ss.append(s0)
    taraf = 1 if rng.random() < 0.5 else -1
    for s0 in sorted(ss):
        taraf = -taraf if rng.random() < 0.75 else taraf
        i = P.nokta(s0); a0 = math.atan2(P.d[i, 1], P.d[i, 0])
        tur = rng.choice([t for t, _ in turler], p=np.array([p for _, p in turler]) / sum(p for _, p in turler))
        ch = None
        for deneme in range(40):
            a = a0 + taraf * math.radians(rng.uniform(24, 60))
            if not asagi:
                a += 0.18 * _fark(a, -math.pi / 2)                           # zayıf yukarı meyil
                if math.sin(a) > 0.35:
                    taraf = -taraf; continue
            kalan = P.L * (1 - s0)
            L = kalan * rng.uniform(*boy_ar) * (1.0 if deneme < 14 else (0.72 if deneme < 28 else 0.5))
            if s0 > 0.68: L = min(L, kalan * 0.62)                            # uca yakın çocuk kısa: asimetrik çatal
            if tur == 'kirik': L *= rng.uniform(0.25, 0.45)
            if L < 6: break
            n = 6; pts = [P.c[i]]; aa = a
            for q in range(n):
                if tur == 'sarkik' and q >= 3: aa += 0.32 * _fark(aa, math.pi / 2) + rng.normal(0, 0.05)     # uç aşağı sarkar
                else: aa += rng.normal(0, 0.17) + (0.0 if asagi else 0.05 * _fark(aa, -math.pi / 2))
                if q in (2, 4) and rng.random() < 0.3: aa += rng.choice([-1, 1]) * 0.42          # budaklı kırılma
                pts.append(pts[-1] + np.array([math.cos(aa), math.sin(aa)]) * L / n)
            pts = np.array(pts)
            if not _icerde(S, _egri(pts[1:], 2.0)): continue
            wb = float(P.w[i]) * rng.uniform(*en_ar)
            if tur == 'kirik':
                ch = Dal(pts, [(0, wb), (1, wb * 0.62)], P.derece + 1, uc='kirik', kemik=((0, P.kemik_at(s0)),))
            else:
                ch = Dal(pts, kamci(wb, us=rng.uniform(1.25, 1.6)), P.derece + 1, kemik=((0, P.kemik_at(s0)),))
            if _carpisir(ch, P, i): ch = None; continue
            break
        if ch is None: continue
        out.append(ch); _isle(ch)
        if derin > 1 and ch.L > 24 and ch.uc != 'kirik':
            _filizle(ch, rng, S, out, derin - 1, (1, 3), (0.3, 0.8), (0.35, 0.7), turler=turler, asagi=asagi)

# ---- kemikler: yalpalamada bükülme (eklem pivotlu, hiyerarşik). (ad, ebeveyn, pivot)
KEMIK = [('kok', -1, TABAN), ('ust', 0, (618.0, 512.0)), ('tepe', 1, (598.0, 384.0)), ('A', 0, (606.0, 598.0)),
         ('A2', 3, (522.0, 514.0)), ('B', 0, (613.0, 578.0)), ('B2', 5, (712.0, 507.0)), ('E', 1, (594.0, 400.0)),
         ('Es', 7, (659.0, 365.0))]
KN = {k[0]: i for i, k in enumerate(KEMIK)}

# en çirkin yer (kameranın son hedefi): koparılmış kolun kütüğü + aşağı yırtılmış çürük yara + yarık
DUGUM = (585.0, 452.0)

_GEO = {}
def geometri():
    if 'g' in _GEO: return _GEO['g']
    S0 = siluet()
    S = cv2.erode(S0, np.ones((11, 11), np.uint8))       # salınımda taçtan taşmasın diye ek pay
    rz = np.random.default_rng(23)
    D = []
    # gövde: kökten hafif sağa yükselir, tacın içinde (y~510) kırılıp sola yığılır; yukarıda toparlanmaya çalışır ve tepesi
    # sola, aşağı sarkar (ayakta duramayan bir gövde)
    gpts = [(612, 727), (610, 700), (607, 670), (605, 640), (606, 612), (609, 588), (613, 566), (617, 546), (620, 528), (620, 513),
            (615, 502), (606, 490), (597, 476), (590, 460), (587, 444), (587, 427), (590, 411), (595, 396), (599, 381), (600, 366),
            (598, 351), (594, 339), (588, 330), (579, 323), (571, 314), (563, 305), (553, 300), (545, 302), (540, 309), (536, 318),
            (533, 329), (530, 341)]
    tmp = Dal(gpts, [(0, 1), (1, 1)], 0)
    n75 = int(len(tmp.c) * 0.78)
    def sy(y):
        return float(tmp.s[int(np.argmin(np.abs(tmp.c[:n75, 1] - y)))])
    def sp(x, y):
        return float(tmp.s[int(np.argmin(np.hypot(tmp.c[:, 0] - x, tmp.c[:, 1] - y)))])
    sK1, sK2 = sy(512), sy(384)
    _GEO['s'] = dict(K1=sK1, K2=sK2, ya=sy(447), yb=sy(497), yz=sy(527))
    govde = Dal(gpts, [(0, 66), (sy(712), 52), (sy(670), 46), (sy(600), 42), (sy(540), 39), (sy(512), 37), (sy(470), 34.5),
                       (sy(446), 32.5), (sy(400), 27.5), (sy(366), 22.5), (sp(588, 330), 16), (sp(563, 305), 11.5), (sp(545, 302), 8),
                       (sp(536, 318), 4.2), (1.0, 0.45)], 0, ad='govde',
                sis=((sK1, 7, 7.0), (sy(522), 4, 3.0), (sp(566, 307), 4, 2.4), (sy(420), 5, 1.8)), kemik=((0, 0), (sK1, 1), (sK2, 2)))
    D.append(govde)
    # alçak sol kol: tacın altından yükselip sola uzar, ucu yorgun sarkar
    A = Dal(_zikzak([(606, 598), (590, 584), (572, 569), (555, 552), (540, 535), (526, 520), (511, 508), (495, 499), (478, 493),
                     (462, 491), (448, 494), (437, 500), (429, 508)], rz, 1.6), kamci(25, us=1.35), 1, ad='A', sis=((0.3, 7, 4.0),),
            kemik=((0, KN['A']), (0.42, KN['A2']))).purus(rz, 5)
    # alçak sağ kol: dirsekli, uzar ve ucu aşağı düşer
    B = Dal(_zikzak([(613, 578), (628, 567), (645, 557), (662, 548), (677, 537), (691, 523), (704, 512), (719, 504), (737, 500),
                     (755, 498), (772, 500), (788, 505), (801, 513), (809, 521)], rz, 1.6), kamci(21, us=1.3), 1, ad='B',
            kemik=((0, KN['B']), (0.42, KN['B2']))).purus(rz, 5, 0.14)
    # sağ üst kol: dirseğinden kırılmış; dış yarısı kabuğuna asılı, aşağı sarkar
    E = Dal([(594, 400), (608, 392), (622, 386), (634, 377), (645, 371), (653, 367), (659, 364)], [(0, 16), (0.35, 12.5), (0.7, 11.5), (1, 10.8)],
            1, uc='kirik', ad='E', sis=((0.55, 5, 2.0),), kemik=((0, KN['E']),))
    Es = Dal(_zikzak([(658, 369), (661, 380), (661, 393), (658, 406), (656, 419), (653, 432), (649, 444), (646, 455)], rz, 1.0),
             kamci(10, us=1.25), 2, ad='Es', kemik=((0, KN['Es']),)).purus(rz, 3)
    # tepeden sağa çıkan kısa, eğri kol (ucu sarkar)
    G = Dal(_zikzak([(598, 352), (609, 338), (621, 327), (634, 319), (647, 316), (658, 318), (666, 324)], rz, 1.2), kamci(9.5, us=1.3),
            1, ad='G', kemik=((0, KN['tepe']),)).purus(rz, 3)
    # koparılmış kolun kütüğü: gövdenin sol yanından yukarı-sola, kıymıklı kırık uç
    KUT = Dal([(589, 446), (579, 438), (569, 432), (560, 428)], [(0, 20), (0.5, 18), (1, 16.5)], 1, uc='kirik', ad='kutuk',
              kemik=((0, KN['ust']),))
    # sol kolun dibinden yükselen yan kol (sol yan ağır: ağaç sola yığılmış görünsün)
    Au = Dal(_zikzak([(537, 532), (531, 514), (524, 497), (518, 480), (512, 463), (508, 446), (503, 430), (499, 414), (498, 400),
                      (500, 388)], rz, 1.4), kamci(10.5, us=1.3), 2, ad='Au', kemik=((0, KN['A']),)).purus(rz, 4)
    # sağ kolda kısa, kırık yan kol
    Bu = Dal([(746, 499), (752, 490), (757, 482)], [(0, 6.0), (1, 4.6)], 2, uc='kirik', ad='Bu', kemik=((0, KN['B2']),))
    D += [A, B, E, Es, G, KUT, Au, Bu]
    _OCC['o'] = np.zeros((700, 1000), np.int32); _OCC['n'] = 0
    for d in D: _isle(d)
    rng = np.random.default_rng(57)
    ek = []
    _filizle(A, rng, S, ek, 2, (5, 7), (0.28, 0.9), (0.3, 0.7))
    _filizle(B, rng, S, ek, 2, (5, 7), (0.3, 0.92), (0.3, 0.7))
    _filizle(G, rng, S, ek, 2, (2, 4), (0.25, 0.8), (0.45, 0.85))
    _filizle(Au, rng, S, ek, 2, (4, 6), (0.25, 0.9), (0.4, 0.8))
    _filizle(Es, rng, S, ek, 2, (3, 5), (0.15, 0.85), (0.4, 0.8), turler=(('sarkik', 0.55), ('kamci', 0.2), ('kirik', 0.25)), asagi=True)
    _filizle(govde, rng, S, ek, 2, (4, 6), (0.62, 0.95), (0.4, 0.8))
    _filizle(E, rng, S, ek, 1, (1, 3), (0.25, 0.7), (0.4, 0.7), turler=(('kirik', 0.6), ('kamci', 0.4)))
    for d in ek:
        if d.L > 30 and rng.random() < 0.5: d.purus(rng, 2, 0.18)
    D += ek
    # cadı süpürgeleri: iki yerde hastalıklı, sık, karışık sürgün kümesi
    sup = []
    _supurge(B, 0.8, rng, S, sup, n=10, boy=(8, 18))
    _supurge(Au, 0.86, rng, S, sup, n=9, boy=(7, 15))
    D += sup
    # kol güdükleri: ana kollarda birkaç kısa kırık güdük (dalın dibinde kalmış)
    for (ad, s0, yon, L, w0) in [('A', 0.62, -1, 8, 5.0), ('B', 0.33, -1, 7, 5.5), ('govde', 0.72, 1, 6, 4.5), ('Au', 0.4, 1, 5, 3.4)]:
        d = next(x for x in D if x.ad == ad); i = d.nokta(s0); a = math.atan2(d.d[i, 1], d.d[i, 0]) + yon * 1.0
        p0 = d.c[i]; p1 = p0 + np.array([math.cos(a), math.sin(a)]) * (d.w[i] / 2 + L)
        D.append(Dal([p0, (p0 + p1) / 2, p1], [(0, w0), (0.7, w0 * 0.85), (1, w0 * 0.75)], 3, uc='kirik', ad='guduk',
                     kemik=((0, d.kemik_at(s0)),)))
    _GEO['g'] = D
    return D

def dal(ad):
    for d in geometri():
        if d.ad == ad: return d

# ================================================================================ süsler: urlar, kabuk şeritleri, çürük, kalıntılar
from scipy.spatial import cKDTree

def urlar():
    """Asimetrik iki büyük ur (ikisi de ışık yanında; aynı yükseklikte eşleşmez): alt gövdede sağda ve sol kolun dibinde üstte."""
    A = dal('A'); i = A.nokta(0.3); p = A.c[i] + A.n[i] * (A.w[i] / 2 * 0.7)
    return [(629.0, 626.0, 9.5, 22.0, 0.1), (float(p[0]), float(p[1]), 10.5, 7.5, math.atan2(A.d[i, 1], A.d[i, 0]))]

def _ur_poly(x, y, rx, ry, a, seed):
    an = np.linspace(0, 2 * math.pi, 12, endpoint=False); rr = np.random.default_rng(seed).uniform(0.82, 1.12, 12)
    e = np.stack([np.cos(an) * rx * rr, np.sin(an) * ry * rr], 1)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return kapali_bezier(e @ R.T + (x, y), 60)

def kabuk_seritleri():
    """Şerit şerit soyulup sarkan kabuklar: (dal, s, yan, boy, en, kıvrım). Üst ucu silüet kenarına bağlı, kenardan dışarı, aşağı
    sarkar ve kıvrılır (gökyüzüne karşı okunur)."""
    gv = dal('govde'); n = int(len(gv.c) * 0.75)
    sy = lambda y: float(gv.s[int(np.argmin(np.abs(gv.c[:n, 1] - y)))])
    # gövdede yalnız altındaki gövdenin kenardan uzaklaştığı yerlerde (şerit gövdenin önüne düşmesin, göğe karşı sarksın)
    return [('govde', sy(405), 1, 24, 4.2, 2.5), ('govde', sy(418), 1, 14, 3.0, 1.5), ('govde', sy(478), -1, 22, 4.0, -2.5),
            ('A', 0.52, 1, 17, 3.0, -1.5), ('B', 0.42, 1, 20, 3.2, 2.0), ('B', 0.6, 1, 13, 2.6, 1.0), ('Au', 0.32, -1, 12, 2.4, -1.5)]

def serit_geo(ad, s0, yan, boy, en, kiv):
    d = dal(ad); i = d.nokta(s0)
    if ad == 'govde':        # gövde: yan kenardan dışarı
        a = d.c[i] + d.n[i] * yan * (d.w[i] / 2 * 0.9)
        out = np.array([np.sign(d.n[i, 0] * yan), 0.0])
        pts = [a, a + out * 2.2 + (0, boy * 0.2), a + out * 4.4 + (kiv * 0.2, boy * 0.44), a + out * 3.4 + (kiv * 0.7, boy * 0.68),
               a + out * 5.2 + (kiv * 1.3, boy * 0.88), a + out * 6.8 + (kiv * 1.1, boy)]
    else:                    # kol: alt yüzden aşağı sarkar
        alt = d.n[i] if d.n[i, 1] > 0 else -d.n[i]
        a = d.c[i] + alt * (d.w[i] / 2 * 0.85)
        pts = [a, a + (kiv * 0.5, boy * 0.3), a + (-kiv * 0.4, boy * 0.55), a + (kiv * 0.6, boy * 0.8), a + (kiv * 1.2, boy)]
    return np.array(pts, np.float32), d.kemik_at(s0)

def kalintilar():
    """Dallara yapışık kalmış büzüşmüş çiçek kalıntıları: ince dallarda (en < 5), dalın alt yanında, birbirinden uzak."""
    if 'k' in _GEO: return _GEO['k']
    rng = np.random.default_rng(808); out = []
    for d in geometri():
        if d.ad in ('govde', 'kutuk', 'E', 'guduk') or d.uc == 'kirik' or d.L < 14: continue
        n = int(d.L / 15) + (1 if rng.random() < 0.6 else 0)
        for s0 in np.sort(rng.uniform(0.25, 0.93, n)):
            i = d.nokta(s0)
            if d.w[i] > 7.5 or d.w[i] < 0.6: continue
            alt = 1 if d.n[i, 1] > 0 else -1               # normalin aşağı bakan yanı
            r = rng.uniform(2.4, 4.4) * (1.15 if d.w[i] > 3 else 1.0)
            p = d.c[i] + d.n[i] * alt * (d.w[i] / 2 + r * 0.35)
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 7 for q in out): continue
            out.append((float(p[0]), float(p[1]), r, float(math.atan2(d.d[i, 1], d.d[i, 0])), alt, int(rng.integers(1 << 20)), d.kemik_at(s0)))
    _GEO['k'] = out
    return out

# ================================================================================ kemik ağırlıkları (yalpalamada eğilme)
def kemik_agirliklari(kutu, sigma=5.0):
    """Ağacın her noktası hangi kemikte: dal tüpleri (ebeveyn çocuğun üstüne) + boş alan en yakın etikete; one-hot σ ile
    yumuşatılır. Dönen dizi (K, H, W), 1 px = 1 dünya birimi, kutu (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = kutu; W, H = int(x1 - x0), int(y1 - y0)
    lab = np.zeros((H, W), np.int32)
    D = sorted(geometri(), key=lambda d: -d.derece)
    def daire(p, r, b):
        cv2.circle(lab, (int(round(p[0] - x0)), int(round(p[1] - y0))), max(1, int(round(r))), int(b + 1), -1)
    for (x, y, r, a, alt, sd, b) in kalintilar(): daire((x, y), r, b)
    for spec in kabuk_seritleri():
        P, b = serit_geo(*spec)
        for q in yeniden_ornekle(bezier(P, 30), 1.0): daire(q, spec[4] * 0.6 + 0.8, b)
    for d in D:
        for j in range(0, len(d.c), 2): daire(d.c[j], d.w[j] / 2 + 1.0, d.kemik_at(d.s[j]))
    for (x, y, rx, ry, a) in urlar():
        b = 0 if y > 600 else KN['A']
        cv2.ellipse(lab, (int(x - x0), int(y - y0)), (int(rx), int(ry)), math.degrees(a), 0, 360, b + 1, -1)
    # boş alan: en yakın etiket (bükülme alanı ağacın dışına da kesintisiz uzansın)
    z = (lab == 0).astype(np.uint8)
    _, li = cv2.distanceTransformWithLabels(z, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    sifir = lab[z == 0]            # etiketli piksellerin değerleri, tarama sırasıyla (DIST_LABEL_PIXEL numaralandırması)
    lab = np.concatenate([[0], sifir])[li]
    K = len(KEMIK); Wt = np.zeros((K, H, W), np.float32)
    for b in range(K):
        Wt[b] = cv2.GaussianBlur((lab == b + 1).astype(np.float32), (0, 0), sigma)
    Wt /= Wt.sum(0, keepdims=True) + 1e-6
    return Wt

# ================================================================================ boyama
PALET = dict(
    gun_alt=['#3F2C26', '#5E4234', '#7A5440', '#986C50'],       # p01 gövdesi (tacın altında görünen kısım)
    gun_ust=['#211B1C', '#342A2A', '#4B3F3C', '#695852'],       # kararmış iç: isli sepya-kömür
    los=['#141017', '#221B26', '#372D3D', '#5A4E64'])           # loşlukta: kömür-mor, soğuk sönük kenar ışığı
RENK = dict(
    gun=dict(curuk=('#23241D', '#34362B', '#4A4C3C', '#5E604B'), odun='#4E433C', odun_a='#6A5C51', yara='#171210', lif='#2E241F',
             mantar='#4E513D', kalinti=('#3E322C', '#5A4A42', '#6F5D52', '#857062'), kalinti_k='#2A221F'),
    los=dict(curuk=('#1B1C1C', '#262823', '#31342D', '#3D4137'), odun='#322B36', odun_a='#433A47', yara='#120E14', lif='#2B2430',
             mantar='#383C32', kalinti=('#2A2229', '#3B3238', '#4A3F45', '#574B50'), kalinti_k='#17121A'))

def _rampa(s, p):
    k_, o_, a_, e_ = [hexrgb(c_) for c_ in p]
    return np.where(s < 0.32, mix(k_, o_, s / 0.32), np.where(s < 0.66, mix(o_, a_, (s - 0.32) / 0.34), mix(a_, e_, np.clip((s - 0.66) / 0.34, 0, 1))))

def gun_karisim(yy):
    """Gün ışığında aşağıdan yukarı uzun geçiş: tacın altında görünen gövde p01 kahvesi, taç içinde giderek isli koyu."""
    return smooth(392, 585, yy)

def agac_maske(tv):
    D = geometri()
    m = np.zeros((tv.H, tv.W), np.float32)
    for j, d in enumerate(D):
        tit = 0.7 if d.derece == 0 else (0.4 if d.derece == 1 else (0.18 if d.derece == 2 else 0.08))
        m = np.maximum(m, ince_maske(tv, d.poly(np.random.default_rng(40 + j)), titreme=tit, frek=0.05, seed=300 + j))
    KOK = np.array([(560, 731), (576, 716), (588, 698), (636, 698), (648, 716), (664, 731), (612, 736)], np.float32)
    m = np.maximum(m, ince_maske(tv, kapali_bezier(KOK, 60), titreme=0.6, seed=299))
    for j, u in enumerate(urlar()):
        m = np.maximum(m, ince_maske(tv, _ur_poly(*u, seed=320 + j), titreme=0.4, seed=330 + j))
    k = int(3 * tv.olcek) | 1      # çatallarda yumuşak dolgu (dal yakası)
    mk = cv2.morphologyEx((m * 255).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    m = np.maximum(m, mk.astype(np.float32) / 255)
    mb = (m > 0.5).astype(np.uint8)
    cnts, hier = cv2.findContours(mb, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    dol = np.zeros_like(mb)
    if hier is not None:
        for i, c in enumerate(cnts):
            if hier[0][i][3] >= 0 and cv2.contourArea(c) < 600 * tv.olcek ** 2:
                cv2.drawContours(dol, [c], -1, 1, -1)
    m = np.clip(np.maximum(m, dol.astype(np.float32)), 0, 1)
    ic = cv2.erode(((m > 0.5) | (dol > 0)).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(1, int(0.6 * tv.olcek)))
    return np.where(ic > 0, 1.0, m).astype(np.float32)

def govde_koord(tv, m):
    """Gövde pikselleri için (s, lat, R, açı): s gövde boyunca 0..1, lat enine -1..1 (+ sağ), R yarıçap, açı gövde ekseni yönü.
    Polilinin parçalarına tam izdüşümle (en yakın tepe noktasıyla değil): enine koordinat basamaksız ve pürüzsüz."""
    gv = dal('govde'); xx, yy = tv.XY()
    ys, xs = np.nonzero(m > 0.02)
    P = np.stack([xx[ys, xs], yy[ys, xs]], 1).astype(np.float64)
    _, idx = cKDTree(gv.c).query(P)
    N = len(gv.c); best = None
    for (ia, ib) in [(np.maximum(idx - 1, 0), idx), (idx, np.minimum(idx + 1, N - 1))]:
        A_, B_ = gv.c[ia].astype(np.float64), gv.c[ib].astype(np.float64)
        v = B_ - A_; L2 = (v * v).sum(1) + 1e-9
        t = np.clip(((P - A_) * v).sum(1) / L2, 0, 1)
        Q = A_ + v * t[:, None]; d = np.hypot(*(P - Q).T)
        cand = (d, ia, ib, t, Q)
        if best is None: best = cand
        else:
            k = d < best[0]
            best = tuple(np.where(k if np.ndim(x) == 1 else k[:, None], y_, x) for x, y_ in zip(best, cand))
    d, ia, ib, t, Q = best; ia = ia.astype(int); ib = ib.astype(int)
    sf = gv.s[ia] * (1 - t) + gv.s[ib] * t; R = (gv.w[ia] * (1 - t) + gv.w[ib] * t) / 2
    nv = gv.n[ia] * (1 - t)[:, None] + gv.n[ib] * t[:, None]; nv /= np.linalg.norm(nv, axis=1, keepdims=True) + 1e-9
    dv = gv.d[ia] * (1 - t)[:, None] + gv.d[ib] * t[:, None]
    lat = ((P - Q) * nv).sum(1) / np.maximum(R, 0.5)
    on = d <= R + 0.6
    out = dict(on=np.zeros(m.shape, bool), s=np.zeros(m.shape, np.float32), lat=np.zeros(m.shape, np.float32),
               R=np.ones(m.shape, np.float32), aci=np.zeros(m.shape, np.float32), L=gv.L)
    out['on'][ys, xs] = on; out['s'][ys, xs] = sf; out['lat'][ys, xs] = np.clip(lat, -1, 1); out['R'][ys, xs] = R
    out['aci'][ys, xs] = np.arctan2(dv[:, 1], dv[:, 0])
    return out

def burgu(s, L):
    """Gövdenin kümülatif burulma açısı (radyan): alt gövdede ılımlı, kırığın üstünde güçlü burgu (sarmal kabuk olukları)."""
    ss = np.linspace(0, 1, 400)
    ad = 2 * math.pi / np.interp(ss, [0, 0.3, 0.36, 1.0], [300, 240, 125, 105])
    cum = np.concatenate([[0], np.cumsum(ad[1:] * np.diff(ss) * L)])
    return np.interp(s, ss, cum)

def p02_agac(tv, l=False):
    rng = np.random.default_rng(5)
    RK = RENK['los' if l else 'gun']
    xx, yy = tv.XY()
    D = geometri()
    m = agac_maske(tv)
    mb = (m > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(mb, cv2.DIST_L2, 5) / tv.olcek
    G = govde_koord(tv, m)
    on = G['on']
    # --- sarmal kabuk olukları (burgu): gövdenin görünen yüzünde, sağa yatık çizgiler; kenara doğru eksene yaslanır
    th = np.arcsin(np.clip(G['lat'], -0.999, 0.999))
    nl = vnoise(tv.H, tv.W, 11 * tv.olcek, 63, 2)
    thn = th + 0.32 * (nl - 0.5)                                               # el çizimi dalgalanma
    tau = burgu(G['s'], G['L'])
    Kf = 11; rk = np.random.default_rng(64); ph = rk.uniform(-0.3, 0.3, Kf); wid = rk.uniform(0.45, 1.25, Kf); fq = rk.uniform(0.6, 1.6, Kf)
    u = (thn - tau) * Kf / (2 * math.pi)
    kk = np.mod(np.round(u).astype(np.int32), Kf)
    u = u - ph[kk]; kk = np.mod(np.round(u).astype(np.int32), Kf)
    sl = G['s'] * G['L']
    genis = wid[kk] * (0.55 + 0.45 * np.sin(sl / 13.0 * fq[kk] + kk * 2.3) + 0.25 * np.sin(sl / 5.1 * fq[kk] + kk))
    fr = np.abs(u - np.round(u)) * (2 * math.pi / Kf) * G['R'] * np.cos(th)      # oluğa ekran uzaklığı (dünya birimi)
    oluk = on * smooth(0.55 + 0.75 * np.clip(genis, 0, 1.4), 0.1, fr) * smooth(0.05, 0.35, genis) * smooth(0.0, 0.25, np.cos(th)) \
           * smooth(0.02, 0.06, G['s'])
    oluk = oluk * (0.55 + 0.45 * smooth(0.36, 0.44, G['s']))                  # alt gövdede daha hafif
    # --- yükseklik ve ışık (ışık sağ üstten). Urlar kubbe; oluklar çukur
    h = np.sqrt(np.clip(dist, 0, 26)) * 3.0
    for (x, y, rx, ry, a) in urlar():
        e = ((xx - x) * math.cos(a) + (yy - y) * math.sin(a)) ** 2 / rx ** 2 + (-(xx - x) * math.sin(a) + (yy - y) * math.cos(a)) ** 2 / ry ** 2
        h += 4.8 * np.sqrt(np.clip(1 - e, 0, 1)) * mb
    h -= 1.3 * oluk
    s = normal_isik(tv, h, ISIK, 1.0)
    ao = cv2.GaussianBlur(h, (0, 0), 7 * tv.olcek); ao = np.clip(1 - (ao - h) / 9.0, 0.5, 1)
    n = vnoise(tv.H, tv.W, 9 * tv.olcek, 41, 2)
    s = np.clip(s * ao + (n - 0.5) * 0.18, 0, 1)
    if l: model = _rampa(s[..., None], PALET['los'])
    else: model = mix(_rampa(s[..., None], PALET['gun_ust']), _rampa(s[..., None], PALET['gun_alt']), gun_karisim(yy)[..., None])
    # --- fırça yönü: dallarda dal boyunca; gövdede sarmal oluk yönünde
    gy, gx = np.gradient(cv2.GaussianBlur(dist, (0, 0), 2 * tv.olcek))
    aci = np.arctan2(gy, gx) + math.pi / 2
    egim = np.arctan(G['R'] * np.cos(th) * 2 * math.pi / 125 * smooth(0.25, 0.4, G['s']) + G['R'] * np.cos(th) * 2 * math.pi / 280 * (1 - smooth(0.25, 0.4, G['s'])))
    aci = np.where(on, G['aci'] - egim, aci).astype(np.float32)
    tv.boya(m, model, aci=aci, boylar=((5.5, 18, 1.0), (3.4, 12, 0.9), (1.8, 7, 0.5)), jit=0.045, aci_jit=0.1, yay=0.14,
            kenar_sirt=0.16, kuru=0.0, seed=21)
    # oluklar: koyu çizgi + sağında (ışığa bakan) ince açık sırt
    koyu_ = hexrgb('#0E0A0C') if l else mix(hexrgb('#140F10'), hexrgb('#2A1C17'), gun_karisim(yy)[..., None])
    tv._yapistir(np.broadcast_to(np.clip(koyu_, 0, 255), (tv.H, tv.W, 3)).astype(np.uint8), np.clip(oluk * 0.72, 0, 1))
    u2 = u - 0.16
    fr2 = np.abs(u2 - np.round(u2)) * (2 * math.pi / Kf) * G['R'] * np.cos(th)
    sirt = on * smooth(0.7, 0.15, fr2) * smooth(0.15, 0.5, genis) * smooth(0.25, 0.7, s) * smooth(0.1, 0.4, np.cos(th)) * smooth(0.02, 0.06, G['s'])
    acik_ = hexrgb('#6A5C78') if l else mix(hexrgb('#7A665C'), hexrgb('#B08360'), gun_karisim(yy)[..., None])
    tv._yapistir(np.broadcast_to(np.clip(acik_, 0, 255), (tv.H, tv.W, 3)).astype(np.uint8), np.clip(sirt * 0.45, 0, 1))
    # --- kırık yeri: kabarık iyileşme bileziği üzerinde gövdeyi saran iki yırtık çatlak (yukarıdan hafif bakış: aşağı kavisli)
    gv = dal('govde'); geometri(); sK = _GEO['s']['K1']
    for (ds, w0, al) in [(-0.004, 1.3, 0.85), (0.011, 0.9, 0.6)]:
        pts = []
        for lt in np.linspace(-0.97, 0.55, 14):
            ss = sK + ds - 0.006 * math.sqrt(max(0.0, 1 - lt * lt)) + rng.normal(0, 0.0012)
            i = gv.nokta(ss); pts.append(gv.c[i] + gv.n[i] * lt * gv.w[i] / 2)
        serit(tv, pts, w0, w0 * 0.5, hexrgb('#0D0A0D' if l else '#140F0E'), alfa=al)
    # --- dallarda boyuna kabuk yarıkları (gölge yanında, seyrek)
    for j, d in enumerate(D):
        if d.derece != 1 or d.ad in ('kutuk', 'E') or d.L < 30: continue
        for q in range(int(2 + d.w.mean() / 4.0)):
            i0 = int(rng.uniform(0.03, 0.7) * len(d.c)); i1 = min(len(d.c) - 1, i0 + int(rng.uniform(10, 24)))
            if i1 - i0 < 6: continue
            f = rng.uniform(-0.55, -0.1) * (1 if d.n[i0, 1] > 0 else -1)       # alt (gölge) yanı
            pts = d.c[i0:i1:3] + d.n[i0:i1:3] * (d.w[i0:i1:3, None] / 2 * f)
            serit(tv, pts, rng.uniform(0.8, 1.3), 0.35, hexrgb('#0E0A0C' if l else '#1A1312'), alfa=0.55)
    # --- zeytin-gri hastalık lekeleri (koyu; mantarlı, pul pul)
    curuk_lekeleri(tv, l, m, RK, rng)
    # --- sağ koldaki kanser yarası (uzun, kenarları kabarık, içi çürük; kol boyunca, iki parça)
    kanser(tv, l, RK, rng)
    # --- en çirkin küme: kütüğün kıymıklı ucu + aşağı yırtılmış çürük yara + yarık
    yara_kumesi(tv, l, m, G, RK, rng)
    # --- soyulup sarkan kabuk şeritleri
    for j, spec in enumerate(kabuk_seritleri()):
        kabuk_serit(tv, l, spec, RK, np.random.default_rng(700 + j))
    # --- büzüşmüş çiçek kalıntıları
    for (x, y, r, a, alt, sd, b) in kalintilar():
        kalinti(tv, x, y, r, a, alt, RK, np.random.default_rng(sd))

def curuk_lekeleri(tv, l, m, RK, rng):
    xx, yy = tv.XY()
    A = dal('A'); Au = dal('Au'); Es = dal('Es'); gv = dal('govde')
    yerler = [(580, 468, 13, 27, 0.35, 1.0), (604, 394, 7, 13, -0.5, 0.8), (gv.c[gv.nokta(0.86)][0], gv.c[gv.nokta(0.86)][1], 7, 6, 0.6, 0.85),
              (*A.c[A.nokta(0.62)], 13, 5, math.atan2(A.d[A.nokta(0.62), 1], A.d[A.nokta(0.62), 0]), 0.9),
              (*Au.c[Au.nokta(0.55)], 4, 11, 0.3, 0.8), (*Es.c[Es.nokta(0.45)], 4.5, 12, 0.1, 0.85),
              (622, 532, 7, 9, 0.0, 0.6)]
    k_, o_, a_, e_ = [hexrgb(c) for c in RK['curuk']]
    mi = cv2.erode((m > 0.5).astype(np.uint8), np.ones((int(1.5 * tv.olcek) | 1,) * 2, np.uint8)).astype(np.float32)
    n1 = vnoise(tv.H, tv.W, 3.2 * tv.olcek, 511, 3); n2 = vnoise(tv.H, tv.W, 1.4 * tv.olcek, 512, 1)
    n3 = vnoise(tv.H, tv.W, 9 * tv.olcek, 513, 1)
    for j, (x, y, rx, ry, a, g) in enumerate(yerler):
        X = (xx - x) * math.cos(a) + (yy - y) * math.sin(a); Y = -(xx - x) * math.sin(a) + (yy - y) * math.cos(a)
        e = np.sqrt((X / rx) ** 2 + (Y / ry) ** 2)
        lek = smooth(0.38, 0.52, np.clip(1.1 - e, 0, 1) * 0.5 + n1 * 0.32 + n3 * 0.2) * (e < 1.5) * mi
        if lek.max() < 0.01: continue
        model = mix(mix(k_, o_, smooth(0.3, 0.75, n1)[..., None]), a_, (0.45 * smooth(0.62, 0.85, n2))[..., None])
        tv._yapistir(np.clip(model, 0, 255).astype(np.uint8), lek * 0.68 * g)
        tv.duz(smooth(0.8, 0.88, 1 - n2) * lek * 0.35 * g, k_ * 0.7)

def kanser(tv, l, RK, rng):
    """Sağ kolda kol boyunca uzanan kabuklu kanser yarası: düzensiz, çökük zeytin-koyu bir alan; içinde kısa boyuna çatlaklar,
    kenarında birkaç kalkmış kabuk pulu (üst kenarda sönük ışık). Kapalı karanlık yarık/ağız biçimi yok."""
    B = dal('B'); xx, yy = tv.XY()
    i0, i1 = B.nokta(0.46), B.nokta(0.62); idx = np.arange(i0, i1, 2)
    P = B.c[idx]; tr = cKDTree(P)
    pts = np.stack([xx.ravel(), yy.ravel()], 1)
    dd, j = tr.query(pts, distance_upper_bound=12)
    ok = np.isfinite(dd)
    j = np.where(ok, j, 0); jj = idx[j]
    lat = ((pts - B.c[jj]) * B.n[jj]).sum(1) / (B.w[jj] / 2)
    t = (jj - i0) / max(1, i1 - i0)
    n1 = vnoise(tv.H, tv.W, 2.4 * tv.olcek, 931, 2).ravel()
    gen = 0.55 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6 + 0.18 * (n1 - 0.5)
    alan = (ok * smooth(0.0, 0.08, gen - np.abs(lat + 0.15))).reshape(tv.H, tv.W).astype(np.float32)
    k_, o_, a_, e_ = [hexrgb(c) for c in RK['curuk']]
    model = mix(k_, o_, smooth(0.35, 0.75, n1.reshape(tv.H, tv.W))[..., None])
    tv._yapistir(np.clip(model, 0, 255).astype(np.uint8), alan * 0.92)
    for q in range(7):                                    # kısa boyuna çatlaklar
        k = int(rng.integers(i0 + 3, i1 - 6)); lt = rng.uniform(-0.45, 0.2); L_ = int(rng.integers(4, 9))
        c = B.c[k:k + L_:2] + B.n[k:k + L_:2] * (lt * B.w[k:k + L_:2, None] / 2)
        if len(c) >= 3: serit(tv, c, 0.7, 0.3, hexrgb(RK['yara']), alfa=0.8)
    for q in range(4):                                    # kalkmış kabuk pulları (üst kenarda)
        k = int(rng.integers(i0 + 2, i1 - 4)); lt = rng.uniform(-0.75, -0.5) * (1 if B.n[k, 1] > 0 else -1)
        c0 = B.c[k] + B.n[k] * (lt * B.w[k] / 2)
        pl = [c0, c0 + B.d[k] * rng.uniform(2.5, 4.0) + B.n[k] * rng.normal(0, 0.4)]
        serit(tv, pl, 1.6, 0.8, hexrgb('#4A4054' if l else '#5E4D42'), alfa=0.85)

def yara_kumesi(tv, l, m, G, RK, rng):
    """Kolun koparken gövdenin kabuğunu aşağı doğru yırttığı yer: kütüğün altından aşağı, gövdenin ön-sol yanında uzun,
    düzensiz, dikine yara. İçi çürümüş odun (boyuna lifler, zeytin-gri mantar, ortasında derin yarık); kenarları yırtık kabuk
    (sağ kenar ışık alır). Altta incelip gövdede yarık olarak sürer."""
    xx, yy = tv.XY(); gv = dal('govde')
    s_ = G['s']; lat = G['lat']; on = G['on']
    geometri(); sa, sb = _GEO['s']['ya'], _GEO['s']['yb']        # yara: y ~447 (üst, büyük s) .. ~497 (alt)
    u = np.clip((sa - s_) / (sa - sb), 0, 1)                      # 0: kütüğün altı, 1: yaranın alt ucu
    n1 = vnoise(tv.H, tv.W, 3.0 * tv.olcek, 901, 2); n2 = vnoise(tv.H, tv.W, 1.2 * tv.olcek, 902, 1)
    merkez = -0.42 + 0.3 * u + 0.05 * np.sin(u * 7.0)
    yari = (0.46 * (1 - u) ** 0.75 + 0.04) * (1 + 0.35 * (n1 - 0.5))
    ust_kenar = sa + 0.004 + 0.012 * (n1 - 0.5) + 0.01 * np.abs(lat - merkez)
    ic = on * (s_ > sb) * smooth(0.0, 0.05, yari - np.abs(lat - merkez)) * smooth(ust_kenar + 0.004, ust_kenar - 0.004, s_)
    # yırtık kabuk kenarı: yaranın çevresinde hafif kabarık, koyu sırt; sağ kenarda ışık
    kenar = on * (s_ > sb - 0.004) * smooth(ust_kenar + 0.012, ust_kenar + 0.004, s_) * smooth(0.0, 0.05, yari + 0.09 - np.abs(lat - merkez)) * (1 - ic)
    tv.duz(kenar * 0.85, hexrgb(RK['curuk'][0]))
    sagk = kenar * smooth(-0.02, 0.06, lat - merkez) * smooth(0.0, 0.12, yari + 0.09 - np.abs(lat - merkez))
    tv.duz(sagk * 0.55, hexrgb('#4E4458' if l else '#6A5848'))
    # çürük iç: koyu zemin + boyuna lifler + zeytin-gri mantar lekeleri
    lif = 0.5 + 0.5 * np.sin(lat * 46 + n1 * 5)
    model = mix(hexrgb(RK['yara']), hexrgb(RK['lif']), (0.85 * smooth(0.35, 0.9, lif) * (0.55 + 0.45 * (1 - u)) * smooth(0.0, 0.25, np.abs(lat - merkez) / np.maximum(yari, 1e-3)))[..., None])
    model = mix(model, hexrgb(RK['mantar']), (0.7 * smooth(0.58, 0.72, n1) * smooth(0.5, 0.75, n2))[..., None])
    tv._yapistir(np.clip(model, 0, 255).astype(np.uint8), ic)
    diri = ic * smooth(0.25, 0.75, (lat - merkez) / np.maximum(yari, 1e-3)) * (1 - smooth(0.6, 1.0, u)) * smooth(0.35, 0.65, lif)
    tv.duz(diri * 0.7, hexrgb(RK['odun']))
    # derin yarık: yaranın ortasında, altta gövdede incelerek sürer ve çatallanır
    pts = []
    for ss in np.linspace(sa - 0.004, _GEO['s']['yz'], 22):
        i = gv.nokta(ss); uu = min(1.0, (sa - ss) / (sa - sb)); lt = -0.42 + 0.3 * uu + 0.05 * math.sin(uu * 7.0) + rng.normal(0, 0.02)
        if ss < sb: lt = -0.13 + (sb - ss) * 2.2 + rng.normal(0, 0.03)
        pts.append(gv.c[i] + gv.n[i] * lt * gv.w[i] / 2)
    pts = np.array(pts)
    serit(tv, pts[:16], 2.6, 1.4, hexrgb('#070508' if l else '#0B0807'), alfa=0.95)
    serit(tv, pts[13:], 1.2, 0.3, hexrgb('#0A0709' if l else '#120D0B'), alfa=0.85)
    serit(tv, [pts[17], pts[17] + (-3.5, 3.5), pts[17] + (-5.5, 8.0)], 0.7, 0.2, hexrgb('#0A0709' if l else '#120D0B'), alfa=0.7)
    # kütüğün kıymıklı ucu: boyuna lifli, gri-kahve, koyu; yalnız üst (ışığa bakan) kıymık kenarlarında sönük ışık
    kut = dal('kutuk'); uc = kut.c[-1]; nn = kut.n[-1]; dd = kut.d[-1]; w = float(kut.w[-1]) / 2
    j = [x.ad for x in geometri()].index('kutuk')
    pm = ince_maske(tv, kut.poly(np.random.default_rng(40 + j)), titreme=0.4, frek=0.05, seed=300 + j)
    sx = (xx - uc[0]) * dd[0] + (yy - uc[1]) * dd[1]; tx = (xx - uc[0]) * nn[0] + (yy - uc[1]) * nn[1]
    bol = pm * smooth(-9.0, -5.5, sx + 1.5 * np.sin(tx * 0.9))
    lif = 0.5 + 0.5 * np.sin(tx * 3.1 + 0.8 * np.sin(sx * 0.6))
    ust = np.clip(-tx * (1 if nn[1] > 0 else -1) / max(w, 1), -1, 1)                 # +: üst (ışık) yanı
    model = mix(hexrgb(RK['lif']), hexrgb(RK['odun']), np.clip(0.2 + 0.45 * lif + 0.25 * ust, 0, 1)[..., None])
    tv._yapistir(np.clip(model, 0, 255).astype(np.uint8), bol)
    for q in range(6):
        a = rng.uniform(-0.8, 0.8); p0 = uc + nn * w * a - dd * rng.uniform(2.0, 5.0)
        serit(tv, [p0, p0 + dd * rng.uniform(3.0, 6.5) + nn * rng.normal(0, 0.4)], 0.8, 0.25, hexrgb(RK['yara']), alfa=0.75)
    sinir = [uc + nn * w * v - dd * (7.0 + 1.4 * math.sin(v * 4 + 1)) for v in np.linspace(-1.05, 1.05, 8)]
    serit(tv, sinir, 1.2, 0.7, hexrgb(RK['yara']), alfa=0.65)

def kabuk_serit(tv, l, spec, RK, rng):
    """Soyulup sarkan kabuk şeridi: üst ucu kenara bağlı, aşağı sarkar ve dışa kıvrılır; dış yüzü kabuk renginde (sağ kenarı
    ışık alır), kıvrılıp dönen alt kısmında iç yüzü (odun renginde, daha açık) görünür. Koptuğu yerde kenarda ince açık iz."""
    ad, s0, yan, boy, en, kiv = spec
    P, b = serit_geo(*spec)
    c = yeniden_ornekle(bezier(P, 40), 0.35)
    t = np.linspace(0, 1, len(c))
    w0 = en * (0.8 + 0.2 * np.sin(np.pi * np.clip(t * 1.3, 0, 1))) * (1 - 0.5 * t ** 1.6)
    burul = np.cos(t * math.pi * rng.uniform(1.2, 1.7) + rng.uniform(-0.3, 0.3))     # şerit kendi ekseninde döner
    w = w0 * (0.28 + 0.72 * np.abs(burul)); w[:3] *= np.array([0.55, 0.75, 0.9])
    w[-4:] *= np.array([0.9, 0.75, 0.55, 0.3])                                     # yırtık, sivri alt uç
    kab = hexrgb(PALET['los'][1] if l else '#2E2422'); kab_a = hexrgb(PALET['los'][3] if l else '#6E5A4E')
    tv.duz(ince_maske(tv, _serit_poly(c, w), titreme=0.15, frek=0.5), kab)
    sagn = np.stack([np.gradient(c[:, 1]), -np.gradient(c[:, 0])], 1); sagn /= np.linalg.norm(sagn, axis=1, keepdims=True) + 1e-6
    if sagn[:, 0].mean() < 0: sagn = -sagn
    tv.duz(ince_maske(tv, _serit_poly(c + sagn * (w[:, None] * 0.32), w * 0.26)) * 0.6, kab_a)
    ic_ = (burul < 0) * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.3                    # iç yüzün göründüğü kısım
    if ic_.max() > 0:
        tv.duz(ince_maske(tv, _serit_poly(c, w * 0.8 * ic_), titreme=0.1, frek=0.4) * 0.95, hexrgb(RK['odun_a']))
    # koptuğu yer: bağlantının hemen üstünde kenar boyunca ince, açık-gri odun izi
    d = dal(ad); i = d.nokta(s0); i1 = d.nokta(min(1.0, s0 + boy * 0.45 / d.L))
    if ad == 'govde':
        iz = d.c[i:i1 + 1:2] + d.n[i:i1 + 1:2] * yan * (d.w[i:i1 + 1:2, None] / 2 * 0.86)
        if len(iz) >= 3: tv.duz(ince_maske(tv, _serit_poly(iz, np.full(len(iz), 1.3) * np.linspace(1, 0.3, len(iz)))) * 0.75, hexrgb(RK['odun']))

def kalinti(tv, x, y, r, a, alt, RK, rng):
    """Dala yapışık kalmış büzüşmüş ölü çiçek: dalın altındaki küçük düğümden aşağı sarkan 2-4 ince, buruşuk, kıvrık, kurumuş
    taç yaprağı kırıntısı (kahverengi-gri, dalın tonundan biraz açık). Ortada koyu benek yok."""
    k_, o_, a_, e_ = [hexrgb(c) for c in RK['kalinti']]
    n = int(rng.integers(2, 5))
    for q in range(n):
        an = math.pi / 2 + rng.normal(0, 0.55)                       # aşağı sarkar
        L = r * rng.uniform(1.1, 1.8); W_ = r * rng.uniform(0.28, 0.42)
        bk = rng.normal(0, 0.35)                                     # kıvrılma
        pts = []
        for tt in np.linspace(0, 1, 7):
            aa = an + bk * tt * tt
            pts.append((x + math.cos(an) * tt * L * 0.6 + math.cos(aa) * tt * L * 0.4, y + math.sin(an) * tt * L * 0.6 + math.sin(aa) * tt * L * 0.4))
        c = np.array(pts, np.float32) + rng.normal(0, 0.06 * r, (7, 2)).astype(np.float32); c[0] = (x, y)
        w = W_ * np.array([0.5, 0.95, 1.0, 0.8, 0.85, 0.55, 0.2]) * rng.uniform(0.85, 1.1, 7)
        isik = 0.5 + 0.5 * math.cos(an + 0.8)
        col = mix(o_, a_, isik * rng.uniform(0.5, 1.0)) * rng.uniform(0.92, 1.05)
        cc = yeniden_ornekle(bezier(c, 20), 0.2)
        ww = np.interp(np.linspace(0, 1, len(cc)), np.linspace(0, 1, 7), w)
        tv.duz(ince_maske(tv, _serit_poly(cc, ww), titreme=0.05, frek=0.5, seed=int(rng.integers(1 << 20))), col)
        tv.duz(ince_maske(tv, _serit_poly(cc + np.array([-0.25, 0.1]) * W_, ww * 0.35)) * 0.6, k_)    # buruşuk gölge kıvrımı
    an_ = np.linspace(0, 2 * math.pi, 6, endpoint=False); rr = rng.uniform(0.8, 1.15, 6)
    ck = np.stack([x + np.cos(an_) * rr * r * 0.22, y + np.sin(an_) * rr * r * 0.18], 1)
    tv.duz(ince_maske(tv, kapali_bezier(ck, 24)), k_)

# ================================================================================ sarkık ölü çiçekler (ayrı katmanlar: hafifçe sallanır)
def olu_cicekler():
    """Dalların alt yanından kısa saplarla sarkan, büzüşmüş ölü çiçekler: gruplar 1-3 çiçek, boyları farklı, tek tek olanlar da
    var. dict(ax, ay, kemik, cicek=[(dx, sap, r, egim)], seed). Hepsi taç silüetinin içinde (örtü kalkınca görünür)."""
    if 'o' in _GEO: return _GEO['o']
    S = cv2.erode(siluet(), np.ones((9, 9), np.uint8))
    rng = np.random.default_rng(4040); out = []
    adaylar = [d for d in geometri() if d.ad not in ('govde', 'kutuk', 'E', 'guduk') and d.uc != 'kirik' and d.L > 20]
    for q in rng.permutation(len(adaylar)):
        if len(out) >= 9: break
        d = adaylar[q]
        for s0 in rng.permutation([0.35, 0.5, 0.62, 0.75]):
            i = d.nokta(s0)
            if not (1.6 < d.w[i] < 7.5) or abs(d.d[i, 1]) > 0.8: continue
            alt = d.n[i] if d.n[i, 1] > 0 else -d.n[i]
            ax, ay = map(float, d.c[i] + alt * (d.w[i] / 2 * 0.6))
            if any(math.hypot(ax - o_['ax'], ay - o_['ay']) < 34 for o_ in out): continue
            n = int(rng.choice([1, 1, 2, 2, 3]))
            cicek = []
            for k in range(n):
                r = rng.uniform(4.2, 7.0) * (0.8 if k else 1.0)
                cicek.append((rng.uniform(-3, 3) + (k - (n - 1) / 2) * 6.5, rng.uniform(5, 13), r, rng.uniform(-0.3, 0.3)))
            if not all(S[int(min(699, ay + sp + r * 1.6)), int(ax + dx)] for (dx, sp, r, e) in cicek): continue
            out.append(dict(ax=ax, ay=ay, kemik=d.kemik_at(s0), cicek=cicek, seed=4100 + int(q)))
            break
    _GEO['o'] = out
    return out

def olu_cicek_kutu(g):
    xs = [g['ax'] + c[0] for c in g['cicek']]; ys = [g['ay'] + c[1] + c[2] * 1.7 for c in g['cicek']]
    return (min(xs) - 14, g['ay'] - 3, max(xs) + 14, max(ys) + 6)

def olu_cicek_ciz(tv, g, l=False):
    """Büzüşmüş, buruşuk ölü çiçek: kıvrık ince sap; çanaktan aşağı sarkan 3-5 kurumuş, kıvrılmış, kenarı kararmış taç yaprağı
    (bazıları dökülmüş). Koyu kahve-gri (gökten biraz koyu), ışık sağ üstten."""
    RK = RENK['los' if l else 'gun']; k_, o_, a_, e_ = [hexrgb(c) for c in RK['kalinti']]
    rng = np.random.default_rng(g['seed'])
    for (dx, sap, r, egim) in sorted(g['cicek'], key=lambda c: -c[1]):
        x1, y1 = g['ax'] + dx, g['ay'] + sap
        ara = (g['ax'] + dx * 0.4 + rng.normal(0, 0.6), g['ay'] + sap * 0.45)
        serit(tv, [(g['ax'], g['ay']), ara, (x1, y1)], 1.1, 0.75, hexrgb(RK['kalinti_k']), alfa=1.0)
        n = int(rng.integers(3, 6))
        for q in range(n):
            an = math.pi / 2 + egim + (q - (n - 1) / 2) * rng.uniform(0.28, 0.42) + rng.normal(0, 0.12)
            L = r * rng.uniform(1.05, 1.6); W_ = r * rng.uniform(0.32, 0.5)
            bk = rng.normal(0, 0.45)
            pts = []
            for tt in np.linspace(0, 1, 8):
                aa = an + bk * tt * tt
                pts.append((x1 + math.cos(an) * tt * L * 0.55 + math.cos(aa) * tt * L * 0.45, y1 + math.sin(an) * tt * L * 0.55 + math.sin(aa) * tt * L * 0.45))
            c = np.array(pts, np.float32) + rng.normal(0, 0.05 * r, (8, 2)).astype(np.float32); c[0] = (x1, y1)
            w = W_ * np.array([0.35, 0.8, 1.0, 0.85, 0.95, 0.7, 0.45, 0.15]) * rng.uniform(0.85, 1.1, 8)
            cc = yeniden_ornekle(bezier(c, 24), 0.2); ww = np.interp(np.linspace(0, 1, len(cc)), np.linspace(0, 1, 8), w)
            isik = np.clip(0.5 + 0.5 * math.cos(an + 1.0), 0, 1)
            col = mix(o_, a_, isik * rng.uniform(0.55, 1.0)) * rng.uniform(0.93, 1.05)
            tv.duz(ince_maske(tv, _serit_poly(cc, ww), titreme=0.06, frek=0.5, seed=int(rng.integers(1 << 20))), col)
            t_ = np.linspace(0, 1, len(cc))
            tv.duz(ince_maske(tv, _serit_poly(cc + np.array([-0.22, 0.0]) * W_, ww * 0.32)) * 0.6, k_)          # buruşuk kıvrım gölgesi
            tv.duz(ince_maske(tv, _serit_poly(cc[int(len(cc) * 0.65):], ww[int(len(cc) * 0.65):] * 0.9)) * 0.55, k_ * 0.85)   # kararmış uç
        an_ = np.linspace(0, 2 * math.pi, 7, endpoint=False); rr = rng.uniform(0.8, 1.15, 7)
        ck = np.stack([x1 + np.cos(an_) * rr * r * 0.24, y1 + np.sin(an_) * rr * r * 0.2], 1)
        tv.duz(ince_maske(tv, kapali_bezier(ck, 28)), hexrgb(RK['kalinti_k']))

# ================================================================================ sprite'lar
def _petal(tv, a, b, seed):
    """Küçük kiraz çiçeği yaprağı (~5,5 birim): dar dip, yuvarlak geniş uç, uçta küçük çentik; guaj darbesi."""
    k = np.array([(0, -2.9), (0.9, -2.1), (1.75, -0.4), (1.95, 1.1), (1.3, 2.45), (0.45, 2.7), (0, 2.2), (-0.45, 2.7), (-1.3, 2.45),
                  (-1.95, 1.1), (-1.75, -0.4), (-0.9, -2.1)]) + (4, 4)
    m = ince_maske(tv, kapali_bezier(k, 120), titreme=0.04, frek=0.3, seed=seed)
    xx, yy = tv.XY()
    model = mix(hexrgb(b), hexrgb(a), np.clip(((xx - 4) * 0.5 - (yy - 4) * 0.4) / 2.6 + 0.55, 0, 1)[..., None])
    tv.boya(m, model, aci=math.pi / 2 + 0.2, boylar=((0.75, 2.4, 1.0), (0.5, 1.6, 0.8)), jit=0.02, aci_jit=0.25, yay=0.3, kenar_sirt=0.12, seed=seed)

PETAL_RENK = [('#FBE7EC', '#E3AFC0'), ('#F6D3DD', '#D49AAF'), ('#FFF6F4', '#EFC6D1'), ('#F3C4D2', '#C88CA3'), ('#E6C0D3', '#B58DAE'), ('#FFFFFF', '#F2D5DE')]
def petal_spritelari():
    return [katman(f'p02_yp{i}', lambda tv, a=a, b=b, i=i: _petal(tv, a, b, 50 + i), (0, 0, 8, 8), 8.0, seed=50 + i, doku=0)
            for i, (a, b) in enumerate(PETAL_RENK)]

def _kuru(tv, a, b, i):
    """Kurumuş, büzüşmüş taç yaprağı kırıntısı: uzunca, bir kenarı kıvrık, ortası kırışık; koyu kahve-gri."""
    rng = np.random.default_rng(90 + i)
    an = np.linspace(0, 2 * math.pi, 11, endpoint=False)
    rr = rng.uniform(0.75, 1.15, 11); rr[int(rng.integers(11))] *= 0.6
    k = np.stack([np.cos(an) * rr * 1.6, np.sin(an) * rr * 3.2], 1) @ np.array([[0.94, 0.34], [-0.34, 0.94]]) + (4.5, 4.5)
    m = ince_maske(tv, kapali_bezier(k, 120), titreme=0.08, frek=0.3, seed=i)
    xx, yy = tv.XY()
    tv.boya(m, mix(hexrgb(b), hexrgb(a), np.clip((xx - 3.2) / 3.0, 0, 1)[..., None]), aci=math.pi / 2, boylar=((0.7, 2.2, 1.0),), jit=0.03,
            kenar_sirt=0.25, seed=70 + i)
    serit(tv, np.array([(2.8, 3.2), (2.6, 5.0), (3.5, 6.8), (5.0, 7.3)]), 0.9, 0.4, hexrgb(b) * 0.78, alfa=0.9)
    serit(tv, [(4.6, 2.0), (4.4, 4.4), (4.8, 6.4)], 0.35, 0.15, hexrgb(b) * 0.85, alfa=0.6)

KURU_RENK = [('#6E5E57', '#463A35'), ('#66585C', '#40363B'), ('#716253', '#483D33')]
def kuru_spritelari():
    return [katman(f'p02_krb{i}', lambda tv, a=a, b=b, i=i: _kuru(tv, a, b, i), (0, 0, 9, 9), 8.0, seed=70 + i, doku=0)
            for i, (a, b) in enumerate(KURU_RENK)]

def _cicekcik_spr(tv, renk, golge_renk, orta_renk, seed):
    """Taçtaki beş yapraklı çiçekçik (r ~4,4): sağ-üst yapraklar açık, sol-alt gölgeli; guaj darbeli."""
    rng = np.random.default_rng(seed); a0 = rng.uniform(0, 6.28)
    xx, yy = tv.XY(); c0 = (5.5, 5.5); R = 4.4
    for k in range(5):
        a = a0 + k * 2 * math.pi / 5
        px_, py_ = c0[0] + math.cos(a) * R * 0.55, c0[1] + math.sin(a) * R * 0.55
        an = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        e = np.stack([np.cos(an) * R * 0.5, np.sin(an) * R * 0.37], 1) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        isik = 0.5 + 0.5 * (math.cos(a) * 0.7 - math.sin(a) * 0.7)
        c = mix(hexrgb(golge_renk), hexrgb(renk), isik)
        tv.boya(ince_maske(tv, kapali_bezier(e + (px_, py_), 60), titreme=0.03, frek=0.3, seed=seed + k), c, aci=a, boylar=((0.7, 2.0, 1.0),), jit=0.015, kenar_sirt=0.1, seed=seed + k)
    tv.duz(tv.maske_daireler([(c0[0], c0[1], R * 0.2)]), hexrgb(orta_renk))

def cicekcik_spritelari():
    """Süslü örtünün 'aydınlanan' çiçekçikleri: normal ve parlak sürüm (çifti aynı biçim)."""
    out = []
    for i in range(3):
        n = katman(f'p02_cc{i}', lambda tv, i=i: _cicekcik_spr(tv, '#FFF4F7', '#E9A9BF', '#D9839F', 600 + i), (0, 0, 11, 11), 9.0, seed=600 + i, doku=0)
        p = katman(f'p02_ccp{i}', lambda tv, i=i: _cicekcik_spr(tv, '#FFFFFF', '#F6BDD0', '#F0A868', 600 + i), (0, 0, 11, 11), 9.0, seed=600 + i, doku=0)
        out.append((n, p))
    return out
