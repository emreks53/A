# Kur'an kapağının madalyonu: üretici görseldeki hat bozuktu (الكريم'in م'i yoktu, aralarda anlamsız işaretler vardı).
# İç alan temizlenir (çerçeve ve kapak aynen kalır), "القرآن / الكريم" Chromium'da harfleri birleşik çizilmiş maskelerden,
# kapağın perspektifine ve ışığına (üstten) göre beyaz kabartma olarak yerleştirilir. Koordinatlar kaynak.png (941x1672) içindir.
import os, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__))
X0, Y0, X1, Y1 = 575, 1035, 750, 1245                       # çalışma penceresi
S = 8                                                       # üst örnekleme
# iç alanın sınırı (pencere içinde, 8x)
P8 = np.float32([(690,118),(760,165),(835,215),(850,232),(900,237),(950,275),(965,300),(1040,322),(1100,375),(1130,425),(1140,440),(1200,480),(1235,540),(1230,610),(1225,635),(1265,680),(1290,760),(1290,850),(1270,930),(1235,985),(1240,1010),(1240,1070),(1205,1130),(1165,1160),(1160,1200),(1110,1260),(1050,1290),(990,1300),(975,1340),(940,1375),(880,1395),(870,1420),(750,1525),(680,1465),(610,1410),(595,1390),(540,1385),(500,1350),(480,1310),(470,1300),(400,1290),(340,1245),(310,1180),(305,1165),(240,1120),(205,1060),(200,1000),(205,985),(160,930),(135,850),(135,770),(160,700),(200,660),(195,600),(215,530),(260,480),(280,440),(320,380),(380,345),(430,330),(440,300),(480,260),(540,245),(550,215),(620,160)])
Q = np.float32([[492.5, 892.5], [816.5, 891.0], [866.5, 1431.0], [497.5, 1431.0]])     # kapağın dış çerçeve çizgisi (dört köşe)
C = np.float64([665.0, 1137.0])                             # madalyon merkezi
EM, SH, GAP, CX, CY = 47.0, 0.12, -0.22, 1.0, -1.5          # yazı boyu (kaynak px); kelimelerin karşılıklı kayması ve satır boşluğu (em); optik orta (px)

def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def zemin(im, seed=5):
    """İç alandaki bütün yazı ve işaretleri siler: temiz piksellerden ikinci derece yüzey + kenara uydurulmuş geçiş + aynı dokuda deri taneciği."""
    w = cv2.cvtColor(im[Y0:Y1, X0:X1], cv2.COLOR_BGR2LAB); h_, w_ = w.shape[:2]
    big = np.zeros((h_ * S, w_ * S), np.uint8); cv2.fillPoly(big, [P8.astype(np.int32)], 255, cv2.LINE_AA)
    alan = cv2.resize(big, (w_, h_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    d = cv2.distanceTransform((alan > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    L = w[..., 0]; ys, xs = np.mgrid[0:h_, 0:w_].astype(np.float32); u, v = (xs - w_ / 2) / 80, (ys - h_ / 2) / 90
    B = np.stack([np.ones_like(u), u, v, u * u, v * v, u * v], -1)
    # temiz pikseller: çerçeveden uzak, yazı ve gölgesinden uzak
    med = np.median(L[d > 4]); isaret = (np.abs(L - med) > 5) & (d > 3)
    isaret = cv2.dilate(isaret.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    temiz = (d > 4) & ~isaret
    for _ in range(3):
        co, *_r = np.linalg.lstsq(B[temiz], w[temiz], rcond=None); f = B @ co
        temiz &= np.abs(L - f[..., 0]) < 3.0
    # kenar uyumu: halkadaki farkın içeri doğru harmonik uzantısı
    halka = (d > 2.6) & (d < 4.2) & ~isaret; fark = np.where(halka[..., None], w - f, 0).astype(np.float32); ag = halka.astype(np.float32)
    top, agt = np.zeros_like(fark), np.zeros_like(ag)
    for s in (2.0, 4.0, 8.0):
        k = 1.0 / s; top += k * cv2.GaussianBlur(fark, (0, 0), s); agt += k * cv2.GaussianBlur(ag, (0, 0), s)
    uz = np.exp(-np.clip(d - 3.4, 0, None) / 5.0)[..., None]; f = f + top / (agt[..., None] + 1e-4) * uz
    # doku: temiz alandaki derinin ince taneciği (parlaklıkta; renk oynamaz)
    art = (w - (B @ co))[temiz]; rng = np.random.default_rng(seed); sd = art.std(0)
    gn = lambda sg: (lambda q: q / q.std())(cv2.GaussianBlur(rng.standard_normal((h_, w_)).astype(np.float32), (0, 0), sg))
    n = 0.62 * gn(0.75) + 0.42 * gn(2.2) + 0.55 * gn(9.0); f[..., 0] += n * 0.85; f[..., 2] -= n * 0.12
    m = _ss(2.4, 4.4, d)[..., None]; o = w * (1 - m) + f * m
    return o.astype(np.float32), dict(alan=m, sd=sd, temiz=int(temiz.sum()))

def yazi_maskesi():
    """Pencerenin S katı çözünürlükte yazı örtüsü (0..1), kapağın yerel eksenlerinde."""
    W0 = 346.; H0 = W0 * 1.60; H = cv2.getPerspectiveTransform(np.float32([[0, 0], [W0, 0], [W0, H0], [0, H0]]), Q)
    c = np.linalg.inv(H) @ np.r_[C, 1.]; c /= c[2]
    pj = lambda u, v: (lambda p: p[:2] / p[2])(H @ np.array([u, v, 1.]))
    ex, ey = pj(c[0] + 1, c[1]) - pj(c[0], c[1]), pj(c[0], c[1] + 1) - pj(c[0], c[1]); A = np.c_[ex / np.hypot(*ex), ey / np.hypot(*ey)]
    a, b = [cv2.imread(os.path.join(D, 'hat', n + '.png'), cv2.IMREAD_GRAYSCALE) for n in ('kuran', 'kerim')]
    k = EM / 600.; ha, hb = (a.shape[0] - 40) * k, (b.shape[0] - 40) * k; T = ha + hb + GAP * EM; out = np.zeros(((Y1 - Y0) * S, (X1 - X0) * S), np.float32)
    for m, sx, cy in ((a, -SH, CY - T / 2 + ha / 2), (b, SH, CY + T / 2 - hb / 2)):
        M = np.zeros((2, 3)); M[:, :2] = A * k * S
        M[:, 2] = (C - [X0, Y0]) * S + A @ np.array([sx * EM + CX, cy]) * S - M[:, :2] @ np.array([m.shape[1] / 2, m.shape[0] / 2])
        g = cv2.GaussianBlur(m, (0, 0), 0.6); out = np.maximum(out, cv2.warpAffine(g, M.astype(np.float32), (out.shape[1], out.shape[0]), flags=cv2.INTER_LINEAR).astype(np.float32) / 255)
    return out

def isle(im):
    """im: float32 BGR 0..1 kaynak boyunda; madalyonu düzeltilmiş kopya döner."""
    zem, bilgi = zemin(im); K = yazi_maskesi(); h_, w_ = zem.shape[:2]
    ku = lambda x: cv2.resize(x, (w_, h_), interpolation=cv2.INTER_AREA)
    # kabartma: kapağın öbür işlemeleri gibi yuvarlak sırtlı; ışık üstten (hafif sağdan) - yön, özgün vuruşların kenar parlaklığından ölçüldü
    ic = cv2.distanceTransform((K > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / S                 # kenardan içeri (kaynak px)
    q = np.clip(ic / 2.1, 0, 1); hgt = cv2.GaussianBlur(np.sqrt(q * (2 - q)).astype(np.float32), (0, 0), 0.30 * S) * 2.1
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3, scale=1 / 8) * S; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3, scale=1 / 8) * S
    e = np.tanh((0.12 * -gx + 0.99 * gy) * 0.95)                                                # + : üste bakan yüz, - : alta bakan yüz
    Ly = 82.0 + np.where(e > 0, e * 14.0, e * 31.0); bY = -5.0 + np.where(e > 0, e * 3.0, e * 7.0)  # beyaz; gölgeli yüz kapağın mavisini alır
    # zemine düşen gölge: hemen altta sıkı, çevrede yumuşak temas gölgesi
    kay = lambda dy, sg: cv2.GaussianBlur(cv2.warpAffine(K, np.float32([[1, 0, -0.12 * dy * S], [0, 1, dy * S]]), (K.shape[1], K.shape[0])), (0, 0), sg * S)
    o = zem.copy(); g = np.clip(1 - (1 - 0.62 * ku(kay(1.7, 0.75))) * (1 - 0.30 * ku(kay(1.6, 2.6))), 0, 0.75)
    o[..., 0] *= 1 - g; o[..., 1:] *= (1 - 0.42 * g)[..., None]
    kk = ku(K); yL = ku((Ly * K).astype(np.float32)) / np.maximum(kk, 1e-3); yb = ku((bY * K).astype(np.float32)) / np.maximum(kk, 1e-3); rng = np.random.default_rng(9)
    yL = yL + cv2.GaussianBlur(rng.standard_normal((h_, w_)).astype(np.float32), (0, 0), 0.8) / 0.352 * 0.8
    yz = np.dstack([np.clip(yL, 0, 98), np.full_like(yL, -1.0), yb]).astype(np.float32)
    o = o * (1 - kk[..., None]) + yz * kk[..., None]
    # fotoğrafın keskinliğine uydur (yalnız yazının çevresi)
    y_ = cv2.GaussianBlur(o, (0, 0), 0.42); mk = _ss(0.0, 0.25, cv2.GaussianBlur(kk, (0, 0), 1.6))[..., None]; o = o * (1 - mk) + y_ * mk
    r = im.copy(); a_ = np.maximum(bilgi['alan'], kk[..., None])
    r[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1] * (1 - (a_ > 0)) + np.clip(cv2.cvtColor(o.astype(np.float32), cv2.COLOR_LAB2BGR), 0, 1) * (a_ > 0)      # iç alanın dışına hiç dokunulmaz
    return r, bilgi

if __name__ == '__main__':
    import sys
    im = cv2.imread(sys.argv[1], cv2.IMREAD_COLOR).astype(np.float32) / 255.0
    r, b = isle(im); print('taneçik sd (Lab)', b['sd'].round(2), 'temiz piksel', b['temiz']); cv2.imwrite(sys.argv[2], (r * 255 + 0.5).clip(0, 255).astype(np.uint8))
