# Videonun tek dünyasının boyalı öğeleri (Stil 209)
import numpy as np, cv2, math
from boya import *

PAL = dict(
    gok_ust='#4D9DDD', gok_ufuk='#A6D4EE', bulut='#FAFAF5', bulut_g='#89A3C2', bulut_ara='#C4D2E2',
    krem='#EFE6CF', yesil='#3FA762', yesil_k='#3C775A', kum='#E9DAB5',
    cicek='#F7E3E8', cicek_p='#EDB3C4', cicek_g='#A98BB0', gövde='#6B4A36', gövde_k='#3E2A22',
    sonbahar='#B9873F', sonbahar_k='#7A5530', toprak='#8A6A45', toprak_k='#5A4330',
    gri_gok='#8C99A6', gri_gok_u='#B9C0C3', su='#5C93B8',
    cubbe='#6F6150', cubbe_k='#4B4136', takke='#F1ECE0', ten='#D9A982', ten_k='#B7835F', sakal='#E4E1DA',
    sakal_genc='#3B2E28', cubbe_genc='#6F6150')

def P(k): return hexrgb(PAL[k])

# ------------------------------------------------------------------ gök
def gok(tv, y0, y1, ust, ufuk, yon=0.0, seed=0):
    H, W = tv.H, tv.W
    yy = tv.XY()[1]
    t = np.clip((yy - y0) / (y1 - y0), 0, 1)
    model = mix(hexrgb(ust) if isinstance(ust, str) else ust, hexrgb(ufuk) if isinstance(ufuk, str) else ufuk, (t ** 1.2)[..., None])
    n = vnoise(H, W, 120 * tv.olcek, seed + 5, 2)[..., None]
    model = model * (0.97 + 0.06 * n)
    m = np.ones((H, W), np.float32)
    tv.boya(m, model, aci=yon, boylar=((30, 140, 1.0), (18, 90, 0.7)), jit=0.018, aci_jit=0.08, yay=0.08, kenar_sirt=0, seed=seed)

def bulut(tv, cx, cy, gen, yuk, seed=0, gri=0.0):
    """Fırçayla kurulmuş kümülüs: ışıklı tepe beyaz, gövde mavi-gri, düz taban."""
    rng = np.random.default_rng(seed)
    lob = []
    n = int(gen / 26) + 4
    for i in range(n):
        u = i / (n - 1)
        x = cx - gen / 2 + u * gen + rng.normal(0, 8)
        prof = math.sin(math.pi * (0.1 + 0.8 * u)) ** 0.8
        r = yuk * (0.35 + 0.45 * prof) * rng.uniform(0.75, 1.1)
        y = cy - r * 0.55 - prof * yuk * 0.25
        lob.append((x, y, r))
    for i in range(n // 2):
        x = cx + rng.uniform(-gen * 0.35, gen * 0.35); r = yuk * rng.uniform(0.35, 0.6)
        lob.append((x, cy - yuk * rng.uniform(0.5, 0.9), r))
    hgt, sh = kure_lobu_isik(tv, lob, isik=(0.35, -0.85, 0.45))
    m = (hgt > 0).astype(np.float32)
    yy = tv.XY()[1]
    taban = cy + yuk * 0.05
    m *= (yy < taban).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 0.8 * tv.olcek)
    gol = smooth(0.25, 0.75, sh) * (1 - smooth(taban - yuk * 0.55, taban, yy))
    w = hexrgb('#FAFAF5') * (1 - gri) + hexrgb('#D9DDE0') * gri
    g = hexrgb('#89A3C2') * (1 - gri) + hexrgb('#6E7A86') * gri
    a = hexrgb('#C4D2E2') * (1 - gri) + hexrgb('#A6AFB6') * gri
    model = mix(mix(g, a, smooth(0.0, 0.5, gol)[..., None]), w, smooth(0.45, 0.85, gol)[..., None])
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), 4 * tv.olcek))
    aci = np.arctan2(gy, gx) + math.pi / 2
    tv.boya(m, model, aci=aci, boylar=((15, 34, 1.0), (10, 22, 0.9)), jit=0.02, aci_jit=0.3, yay=0.35, kenar_sirt=0.04, seed=seed)

# ------------------------------------------------------------------ tepeler / zemin
def tepe_siluet(x0, x1, ytaban, ytepe, seed, tepe_say=3, dalga=0.5):
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, 60)
    ph = rng.uniform(0, 6.28, 3)
    h = sum(np.sin(xs / (x1 - x0) * math.pi * tepe_say * f + p) * a for f, p, a in zip((1, 2.3, 5.1), ph, (1, 0.35 * dalga, 0.12)))
    h = (h - h.min()) / (h.max() - h.min() + 1e-6)
    ys = ytaban - (ytaban - ytepe) * (0.35 + 0.65 * h)
    return np.vstack([[x0, ytaban + 400], np.stack([xs, ys], 1), [x1, ytaban + 400]])

def tepe(tv, poly, renk1, renk2, seed=0, yon=-0.1):
    m = tv.maske_poly(poly, titreme=1.2)
    yy = tv.XY()[1]
    ymin = poly[:, 1].min(); t = np.clip((yy - ymin) / 160, 0, 1)
    n = vnoise(tv.H, tv.W, 90 * tv.olcek, seed, 2)
    model = mix(hexrgb(renk1), hexrgb(renk2), (0.6 * t + 0.4 * n)[..., None])
    tv.boya(m, model, aci=yon, boylar=((16, 50, 1.0), (9, 28, 0.6)), jit=0.03, seed=seed)

# ------------------------------------------------------------------ ağaç kütlesi (leke yeşillik / çiçek)
def yaprak_kutlesi(tv, loblar, renkler, seed=0, kuru=0.8, isik=(0.55, -0.6, 0.58), en=11):
    """renkler: (koyu, orta, ışık, en açık). Dört katman: koyu, orta, ışık lekeleri, kuru fırça."""
    rng = np.random.default_rng(seed)
    hgt, sh = kure_lobu_isik(tv, loblar, isik)
    m = (hgt > 0).astype(np.float32)
    # kenarı lekeli yap: dışa taşan küçük lekeler
    edge_n = vnoise(tv.H, tv.W, 9 * tv.olcek, seed + 3, 2)
    m = cv2.GaussianBlur(m, (0, 0), 3 * tv.olcek)
    m = smooth(0.35, 0.65, m + (edge_n - 0.5) * 0.35)
    k, o, i, a = [hexrgb(c) if isinstance(c, str) else c for c in renkler]
    n = vnoise(tv.H, tv.W, 14 * tv.olcek, seed + 9, 2)
    s = np.clip(sh + (n - 0.5) * 0.35, 0, 1)
    model = renk_rampa(s, [k, k, o, i, a], [0, 0.18, 0.45, 0.78, 1.0])
    aci = rng.uniform(-0.5, 0.5) - 0.6
    tv.boya(m, model, aci=aci, boylar=((en * 1.4, en * 2.4, 1.0), (en, en * 1.6, 1.0), (en * 0.7, en * 1.1, 0.7)),
            jit=0.035, aci_jit=0.9, yay=0.4, kuru=kuru, kenar_sirt=0.05, seed=seed)
    return hgt

def lob_bulutu(cx, cy, rx, ry, n, rmin, rmax, seed, alt_duz=0.0):
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        a = rng.uniform(0, 6.283); rr = math.sqrt(rng.uniform(0, 1))
        x = cx + math.cos(a) * rx * rr; y = cy + math.sin(a) * ry * rr
        if alt_duz and y > cy + ry * (1 - alt_duz): y = cy + ry * (1 - alt_duz)
        out.append((x, y, rng.uniform(rmin, rmax)))
    return out

def govde(tv, pts_sol, pts_sag, renk, renk_k, seed=0, isik_sag=True):
    """Gövde: sol ve sağ kenar eğrileri; silindir ışığı."""
    poly = np.vstack([pts_sol, pts_sag[::-1]])
    m = tv.maske_poly(poly, titreme=1.0)
    H, W = tv.H, tv.W
    # yatay konum oranı: sol kenardan sağa
    xx, yy = tv.XY()
    sl = np.interp(yy[:, 0], pts_sol[:, 1], pts_sol[:, 0]); sr = np.interp(yy[:, 0], pts_sag[:, 1], pts_sag[:, 0])
    u = np.clip((xx - sl[:, None]) / (sr[:, None] - sl[:, None] + 1e-3), 0, 1)
    sh = np.clip(np.sin(u * math.pi) * 0.5 + (u if isik_sag else 1 - u) * 0.7, 0, 1)
    model = mix(hexrgb(renk_k), hexrgb(renk), smooth(0.25, 0.85, sh)[..., None])
    tv.boya(m, model, aci=math.pi / 2, boylar=((7, 34, 1.0), (4, 20, 0.8)), jit=0.05, aci_jit=0.12, kenar_sirt=0.12, seed=seed)

def dal(tv, pts, en, renk, seed=0):
    tv.cizgi(bezier(pts, 30), en, hexrgb(renk) if isinstance(renk, str) else renk, seed=seed)

# ------------------------------------------------------------------ su
def nehir(tv, poly, ust, alt, seed=0):
    m = tv.maske_poly(poly, titreme=1.0)
    yy = tv.XY()[1]
    ymin, ymax = poly[:, 1].min(), poly[:, 1].max()
    t = np.clip((yy - ymin) / (ymax - ymin), 0, 1)
    n = vnoise(tv.H, tv.W, 40 * tv.olcek, seed, 2)
    model = mix(hexrgb(ust), hexrgb(alt), (0.7 * t + 0.3 * n)[..., None])
    tv.boya(m, model, aci=0.0, boylar=((10, 70, 1.0), (6, 40, 0.7)), jit=0.03, aci_jit=0.04, yay=0.05, seed=seed)

# ------------------------------------------------------------------ çimen
def cimen_kumesi(tv, x, y, gen, boy, renkler, n=30, seed=0, egim=0.0):
    rng = np.random.default_rng(seed)
    for i in range(n):
        bx = x + rng.uniform(-gen / 2, gen / 2); h = boy * rng.uniform(0.5, 1.0)
        bend = rng.normal(egim, 0.25) * h
        pts = [(bx, y), (bx + bend * 0.3, y - h * 0.5), (bx + bend, y - h)]
        c = hexrgb(renkler[rng.integers(len(renkler))]) * rng.uniform(0.9, 1.1)
        tv.cizgi(bezier(pts, 12), rng.uniform(2.2, 3.6), c, seed=seed * 100 + i)

# ------------------------------------------------------------------ yaşlı adam, arkadan oturan
def adam_arkadan_oturan(tv, x, y, s=1.0, genc=False, seed=0):
    """x,y: oturduğu yerin (kalça) ortası. s: ölçek (yaklaşık 300 px boy). Parçalar ayrı katman için
    ayrı tuvallere de çizilebilir; burada tek gövde."""
    cubbe, cubbe_k = P('cubbe'), P('cubbe_k')
    # gövde (cübbe): omuzlardan kalçaya, oturuş genişliği
    g = np.array([(-62, 0), (-70, -40), (-66, -120), (-56, -185), (-40, -205), (-18, -212), (18, -212), (40, -205), (56, -185),
                  (66, -120), (70, -40), (62, 0), (40, 8), (-40, 8)], np.float32)
    poly = kapali_bezier(g * s + (x, y), 120)
    m = tv.maske_poly(poly, titreme=0.8)
    H, W = tv.H, tv.W
    xx, yy = tv.XY()
    u = np.clip((xx - (x - 70 * s)) / (140 * s), 0, 1)
    sh = np.clip(0.25 + 0.75 * u ** 0.9, 0, 1)  # ışık sağdan
    model = mix(cubbe_k, cubbe * 1.08, smooth(0.3, 0.8, sh)[..., None])
    # sırt ortasında hafif kumaş kıvrımı
    fold = np.exp(-((xx - (x - 10 * s)) / (6 * s)) ** 2) * smooth(y - 190 * s, y - 60 * s, yy)
    model = model * (1 - 0.12 * fold[..., None])
    tv.boya(m, model, aci=math.pi / 2, boylar=((8, 30, 1.0), (5, 18, 0.7)), jit=0.035, aci_jit=0.12, seed=seed)
    # boyun + ense
    hx, hy = x + 2 * s, y - 250 * s
    tv.boya(tv.maske_poly(kapali_bezier(np.array([(-15, 30), (-14, 0), (14, 0), (15, 30)]) * s + (hx, hy + 10 * s), 30), titreme=0.4),
            P('ten_k'), boylar=((4, 10, 1.0),), jit=0.03, seed=seed + 1)
    # baş (arkadan): saç/sakal kenarı + takke
    bas = kapali_bezier(np.array([(-34, 0), (-30, -30), (0, -44), (30, -30), (34, 0), (28, 26), (0, 36), (-28, 26)]) * s + (hx, hy - 8 * s), 60)
    sac = P('sakal_genc') if genc else P('sakal')
    yy2 = yy
    model = mix(sac * 0.78, sac, smooth(hx - 30 * s, hx + 30 * s, xx)[..., None])
    tv.boya(tv.maske_poly(bas, titreme=0.5), model, aci=math.pi / 2 + 0.2, boylar=((4, 12, 1.0), (2.5, 8, 0.6)), jit=0.04, seed=seed + 2)
    # sakal kenarı yanaklardan taşar (ihtiyar)
    for sx in (-1, 1):
        sk = kapali_bezier(np.array([(30 * sx, -4), (38 * sx, 18), (30 * sx, 40), (18 * sx, 30)]) * s + (hx, hy), 24)
        tv.boya(tv.maske_poly(sk, titreme=0.4), sac * (0.86 if sx < 0 else 1.0), aci=math.pi / 2, boylar=((3, 9, 1.0),), jit=0.03, seed=seed + 3 + sx)
    # takke
    tk = kapali_bezier(np.array([(-33, -6), (-28, -32), (0, -46), (28, -32), (33, -6), (0, 2)]) * s + (hx, hy - 12 * s), 50)
    model = mix(P('takke') * 0.84, P('takke'), smooth(hx - 30 * s, hx + 20 * s, xx)[..., None])
    tv.boya(tv.maske_poly(tk, titreme=0.4), model, aci=0.0, boylar=((4, 12, 1.0),), jit=0.02, seed=seed + 6)

ISIK = (0.6, -0.55, 0.58)   # güneş sağ üstten (bütün videoda aynı)

def tac(tv, kumeler, renkler, seed=0, en=9, kuru=1.0, delik=0.0, isik=ISIK, alt_golge=0.35):
    """Büyük kümelerden kurulmuş ağaç tacı: küme düzeyinde okunur ışık, kenarda leke lobları.
    kumeler: (cx,cy,R). renkler: (koyu, orta, ışık, en açık)."""
    rng = np.random.default_rng(seed)
    kucuk = []
    for (cx, cy, R) in kumeler:
        n = int(14 + R / 6)
        for i in range(n):
            a = rng.uniform(0, 6.283); rr = R * (0.55 + 0.45 * math.sqrt(rng.uniform(0, 1)))
            kucuk.append((cx + math.cos(a) * rr * 0.92, cy + math.sin(a) * rr * 0.85, R * rng.uniform(0.18, 0.34)))
        kucuk.append((cx, cy, R * 0.8))
    hb = yukseklik(tv, [(x, y, R) for (x, y, R) in kumeler])
    hs = yukseklik(tv, kucuk)
    m = (hs > 0).astype(np.float32)
    if delik > 0:
        dn = vnoise(tv.H, tv.W, 22 * tv.olcek, seed + 31, 1)
        inner = cv2.erode(m, np.ones((int(30 * tv.olcek),) * 2, np.uint8))
        m = m * (1 - (dn > 1 - delik) * inner)
    m = cv2.GaussianBlur(m, (0, 0), 0.7 * tv.olcek)
    sb = normal_isik(tv, hb, isik, 6); ss = normal_isik(tv, hs, isik, 1.2)
    s = 0.62 * sb + 0.38 * ss
    yy = tv.XY()[1]
    ymin = min(c[1] - c[2] for c in kumeler); ymax = max(c[1] + c[2] for c in kumeler)
    s = s * (1 - alt_golge * smooth(ymin + (ymax - ymin) * 0.45, ymax, yy))
    n = vnoise(tv.H, tv.W, 12 * tv.olcek, seed + 9, 2)
    s = np.clip(s + (n - 0.5) * 0.16, 0, 1)
    k, o, i, a = [hexrgb(c) if isinstance(c, str) else c for c in renkler]
    model = renk_rampa(s, [k, k, o, i, a], [0, 0.22, 0.5, 0.8, 1.0])
    gy, gx = np.gradient(cv2.GaussianBlur(hs, (0, 0), 3 * tv.olcek))
    aci = np.arctan2(gy, gx) + math.pi / 2
    tv.boya(m, model, aci=aci, boylar=((en * 1.3, en * 2.6, 1.0), (en * 0.9, en * 1.7, 1.0), (en * 0.6, en * 1.1, 0.6)),
            jit=0.02, aci_jit=0.5, yay=0.45, kuru=kuru, kenar_sirt=0.06, seed=seed)
    return m

def boya_sekil(tv, kontrol, model, aci=math.pi/2, en=6, seed=0, titreme=0.6, kenar=0.1, kapali=True, jit=0.02):
    poly = kapali_bezier(np.asarray(kontrol, np.float32), 160) if kapali else np.asarray(kontrol, np.float32)
    m = tv.maske_poly(poly, titreme=titreme)
    tv.boya(m, model, aci=aci, boylar=((en, en * 3.2, 1.0), (en * 0.6, en * 2, 0.7)), jit=jit, aci_jit=0.15, kenar_sirt=kenar, seed=seed)
    return m

def yatay_isik(tv, x0, x1, renk_k, renk, us=0.9, sol_isik=False):
    xx = tv.XY()[0]
    u = np.clip((xx - x0) / (x1 - x0), 0, 1)
    if sol_isik: u = 1 - u
    sh = smooth(0.15, 0.85, u) ** us
    return mix(hexrgb(renk_k) if isinstance(renk_k, str) else renk_k, hexrgb(renk) if isinstance(renk, str) else renk, sh[..., None])

def kaya(tv, x, y, w, h, seed=0, renk='#8E8F86', renk_k='#5E6260'):
    k = np.array([(-0.5, 0), (-0.48, -0.5), (-0.3, -0.9), (0.05, -1.0), (0.35, -0.85), (0.5, -0.45), (0.52, 0)]) * (w, h) + (x, y)
    model = yatay_isik(tv, x - w / 2, x + w / 2, renk_k, renk)
    yy = tv.XY()[1]
    model = model * (1 - 0.25 * smooth(y - h * 0.5, y, yy))[..., None]
    return boya_sekil(tv, k, model, aci=0.3, en=7, seed=seed)

def ihtiyar_arkadan(tv, x, y, s=1.0, seed=0, genc=False):
    ihtiyar_govde(tv, x, y, s, seed)
    ihtiyar_bas(tv, x + 2 * s, y - 168 * s, s, seed + 10, genc)

def ihtiyar_govde(tv, x, y, s=1.0, seed=0):
    """Arkadan oturan gövde; (x,y) oturak ortası. Boy ~175*s (boyun dibine kadar)."""
    C, Ck = P('cubbe'), P('cubbe_k')
    g = [(-98, 8), (-100, -30), (-92, -80), (-86, -118), (-80, -146), (-62, -166), (-30, -176), (0, -178), (30, -176), (62, -166),
         (80, -146), (86, -118), (92, -80), (100, -30), (98, 8), (0, 16)]
    k = np.array(g) * s + (x, y)
    model = yatay_isik(tv, x - 100 * s, x + 100 * s, Ck, C * 1.12)
    xx, yy = tv.XY()
    model = model * (1 + 0.10 * smooth(y - 140 * s, y - 175 * s, yy))[..., None] * (1 - 0.16 * smooth(y - 60 * s, y + 8 * s, yy))[..., None]
    boya_sekil(tv, k, model, aci=math.pi / 2, en=7 * s, seed=seed)
    for sx in (-1, 1):   # kol hatları
        kol = np.array([(70 * sx, -158), (86 * sx, -118), (88 * sx, -70), (80 * sx, -30)]) * s + (x, y)
        tv.cizgi(bezier(kol, 20), 3.4 * s, Ck * (0.75 if sx < 0 else 0.84), alfa=0.7, seed=seed + 5 + sx)
    for i, dx in enumerate((-22, 18, -4)):   # sırt kıvrımları
        kv = np.array([(dx, -165), (dx * 1.25, -120), (dx * 1.1, -60), (dx * 1.35, -4)]) * s + (x, y)
        tv.cizgi(bezier(kv, 20), 2.4 * s, Ck * 0.93, alfa=0.45, seed=seed + 8 + i)
    yk = np.array([(-34, -172), (-18, -162), (0, -159), (18, -162), (34, -172), (16, -180), (-16, -180)]) * s + (x, y)
    boya_sekil(tv, yk, Ck * 0.82, aci=0, en=4 * s, seed=seed + 3, titreme=0.3)

def ihtiyar_bas(tv, hx, hy, s=1.0, seed=0, genc=False):
    """(hx,hy): ense dibi. Baş ~70*s yüksek."""
    sac = P('sakal_genc') if genc else hexrgb('#CFCBC3')
    for sx in (-1, 1):
        ku = np.array([(30 * sx, -42), (37 * sx, -37), (36 * sx, -25), (30 * sx, -21)]) * s + (hx, hy)
        boya_sekil(tv, ku, P('ten') * (0.82 if sx < 0 else 1.0), en=3 * s, seed=seed + 1 + sx, titreme=0.2)
    b = np.array([(-30, -6), (-33, -36), (-27, -58), (0, -66), (27, -58), (33, -36), (30, -6), (16, 4), (-16, 4)]) * s + (hx, hy)
    model = yatay_isik(tv, hx - 33 * s, hx + 33 * s, sac * 0.66, sac)
    boya_sekil(tv, b, model, aci=math.pi / 2 + 0.2, en=3 * s, seed=seed + 3, titreme=0.3)
    for i, dx in enumerate((-14, -4, 7, 17)):
        tv.cizgi(bezier(np.array([(dx, -40), (dx * 1.05, -20), (dx * 1.1, 0)]) * s + (hx, hy), 10), 1.4 * s, sac * 0.8, alfa=0.5, seed=seed + 20 + i)
    for sx in (-1, 1):  # sakal yanlardan hafifçe görünür
        sk = np.array([(27 * sx, -16), (33 * sx, -6), (31 * sx, 8), (22 * sx, 10)]) * s + (hx, hy)
        boya_sekil(tv, sk, sac * (0.74 if sx < 0 else 0.98), en=2.4 * s, seed=seed + 5 + sx, titreme=0.2)
    tk = np.array([(-31, -46), (-28, -62), (-14, -72), (14, -72), (28, -62), (31, -46), (0, -43)]) * s + (hx, hy)
    model = yatay_isik(tv, hx - 31 * s, hx + 28 * s, hexrgb('#F4EEDF') * 0.78, hexrgb('#F4EEDF'))
    boya_sekil(tv, tk, model, aci=0.0, en=3.4 * s, seed=seed + 7, titreme=0.25)
    tv.cizgi(bezier(np.array([(-30, -48), (0, -44), (30, -48)]) * s + (hx, hy), 24), 1.8 * s, hexrgb('#F4EEDF') * 0.7, alfa=0.8, seed=seed + 9)

def cicek_beneği(tv, maske, renkler, yog=1.0, seed=0, boy=4.0, isik_maske=None):
    """Taç üstüne küçük çiçek lekeleri (iki üç darbe)."""
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(maske > 0.6)
    if len(ys) == 0: return
    n = int(len(ys) / (90 * tv.olcek ** 2) * yog)
    idx = rng.choice(len(ys), size=min(n, len(ys)), replace=False)
    lay = tv.rgb.copy(); mm = np.zeros((tv.H, tv.W), np.float32)
    for k in idx:
        x, y = xs[k], ys[k]
        w = 1.0 if isik_maske is None else isik_maske[y, x]
        if rng.random() > 0.25 + 0.75 * w: continue
        c = hexrgb(renkler[int(rng.integers(len(renkler)))]) * rng.uniform(0.95, 1.04)
        for j in range(int(rng.integers(2, 4))):
            a = rng.uniform(0, 6.28); L = boy * tv.olcek * rng.uniform(0.6, 1.0)
            p = np.array([[x, y], [x + math.cos(a) * L, y + math.sin(a) * L]])
            cv2.polylines(lay, [np.round(p * 8).astype(np.int32)], False, tuple(int(v) for v in np.clip(c, 0, 255)), max(1, int(boy * 0.7 * tv.olcek)), cv2.LINE_AA, shift=3)
    tv.rgb = lay
