# stil.py — S-222 Delâil Ravza Tasviri üslubunda çizim ilkelleri (skia)
# Bütün öğeler bir kez, stil dokusuyla saydam katman olarak çizilir; sonra katmanlar hareket ettirilir.
import math, numpy as np, skia
from scipy import ndimage

# ---------------------------------------------------------------- palet
def hx(s, a=255):
    s = s.lstrip('#'); return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)

P = dict(
    gok='#71A7DB', gok_koyu='#4F86C6', lapis='#3D6DB5', gok_acik='#A6CBEE',
    yesil='#279655', yesil_koyu='#1F6B3E', yesil_cam='#2F6B45', yesil_acik='#3FAE6A',
    altin='#CEAE4E', beyaz='#F7F5EE', kirmizi='#C8463B', pembe='#E7A0A5', yer='#E3E7C7',
    pencere='#163A28', selvi='#2B6343', selvi_koyu='#1E4D33', sap='#2F7D47', yaprak='#3B8F55',
    cimen='#4F8A56', cimen_koyu='#3E774A', su='#3F7F94', su_koyu='#2F6A80',
    gul='#E58C9B', gul_koyu='#C8465A', gul_acik='#F4C3CB',
    ten='#E8C39E', ten_golge='#D2A27C', sakal='#3E2C22', sarik='#F5F1E6', sarik_golge='#DCD4C2',
    civit='#2F4E86', civit_koyu='#22396A', entari='#EEE4CF', kusak='#C8463B', ayakkabi='#7A3B2A',
    ahsap='#8A5A36', ahsap_koyu='#6A4126', toprak='#C9B98E', tas='#E9E2D0',
    kursun='#8FA2B5', kursun_koyu='#6F849A', dag='#9DB3D6', dag2='#86A3CC', dag3='#7095BE',
)
def C(name_or_hex, a=255):
    v = P.get(name_or_hex, name_or_hex)
    return hx(v, a) if isinstance(v, str) else v

def col(c):
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(c[3]) if len(c) > 3 else 255)

def ton(c, f):
    """rengi f oranında aç (f>0) ya da koyulaştır (f<0)"""
    r, g, b = c[:3]
    if f >= 0:
        r, g, b = r + (255 - r) * f, g + (255 - g) * f, b + (255 - b) * f
    else:
        r, g, b = r * (1 + f), g * (1 + f), b * (1 + f)
    return (int(np.clip(r, 0, 255)), int(np.clip(g, 0, 255)), int(np.clip(b, 0, 255)), c[3] if len(c) > 3 else 255)

def karis(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)

# ---------------------------------------------------------------- yol yardımcıları
def yol(pts, kapali=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if kapali: p.close()
    return p

def yumusak_yol(pts, kapali=True, gerilim=0.5):
    """Catmull-Rom → kübik Bezier; noktalardan geçen yumuşak yol"""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0])
    rng_ = range(n) if kapali else range(n - 1)
    for i in rng_:
        p0 = pts[(i - 1) % n] if (kapali or i > 0) else pts[i]
        p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (kapali or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * gerilim / 3, p1[1] + (p2[1] - p0[1]) * gerilim / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * gerilim / 3, p2[1] - (p3[1] - p1[1]) * gerilim / 3)
        p.cubicTo(*c1, *c2, *p2)
    if kapali: p.close()
    return p

def ornekle(path, n):
    """yol boyunca n eşit aralıklı nokta + teğet"""
    m = skia.PathMeasure(path, False, 1)
    L = m.getLength(); out = []
    for i in range(n):
        d = L * i / max(1, n - 1)
        pos, tan = m.getPosTan(d)
        out.append((pos.fX, pos.fY, tan.fX, tan.fY))
    return out

def serit(pts, w0, uc=0.15, w_fn=None):
    """noktalar boyunca uçları incelen şerit (fırça vuruşu) yolu"""
    pts = np.asarray(pts, float); n = len(pts)
    if n < 2: return None
    d = np.gradient(pts, axis=0); nrm = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    d /= nrm; nn = np.stack([-d[:, 1], d[:, 0]], 1)
    t = np.linspace(0, 1, n)
    if w_fn is None:
        w = w0 * np.clip(np.minimum(t, 1 - t) / uc, 0.15, 1.0) ** 0.6
    else:
        w = w0 * w_fn(t)
    L = pts + nn * (w[:, None] / 2); R = pts - nn * (w[:, None] / 2)
    poly = list(map(tuple, L)) + list(map(tuple, R[::-1]))
    return yumusak_yol(poly, True, 0.4)

KUT_UC = lambda t: np.clip(np.minimum(t, 1 - t) / 0.11, 0.0, 1.0) ** 0.6 + 0.02      # küt, yuvarlak uçlu vuruş kalınlığı

ISIK_YON = [1]      # 1: ışık sağ üstten. -1: aynalanarak kullanılacak çizimlerde sol üstten (aynalanınca o da sağ üstten gelir)
def isik_tonu(u, kars=0.46):
    """silindir/kubbe ışığı, u=-1..1 (sol..sağ): solda koyu, sağ omuzda en açık, kenarda yine hafif koyu"""
    u *= ISIK_YON[0]
    return -0.60 * kars + kars * float(np.interp(u, [-1, -0.55, 0.0, 0.42, 0.78, 1], [0.0, 0.30, 0.62, 1.0, 0.80, 0.52]))

# ---------------------------------------------------------------- katman (tuval)
class Katman:
    """Bir öğe çizim tuvali. res: authored piksel başına görüntü pikseli.
    Altın ayrı bir maskeye de çizilir; bitir() altına tane ve ışık verir, kâğıt dokusunu işler."""
    def __init__(self, w, h, res=2.0, seed=1):
        self.w, self.h, self.res = int(w), int(h), res
        self.W, self.H = int(math.ceil(w * res)), int(math.ceil(h * res))
        self.s = skia.Surface(self.W, self.H); self.c = self.s.getCanvas()
        self.c.clear(skia.ColorTRANSPARENT); self.c.scale(res, res)
        self.gs = skia.Surface(self.W, self.H); self.g = self.gs.getCanvas()
        self.g.clear(skia.ColorTRANSPARENT); self.g.scale(res, res)
        self.rng = np.random.default_rng(seed); self.seed = seed

    # --- düz dolgu
    def doldur(self, path, renk, aa=True):
        c = C(renk) if isinstance(renk, str) else renk
        p = skia.Paint(AntiAlias=aa, Color=col(c))
        self.c.drawPath(path, p)
        self._altin_sil(path, c[3] if len(c) > 3 else 255)

    def _altin_sil(self, path, a=255, stroke=None):
        # altın maskesini, üstüne boya gelen yerde siler (alttaki altın, yeni boyanın içinden görünmesin)
        q = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(a)), BlendMode=skia.BlendMode.kDstOut)
        if stroke is not None:
            q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(stroke)
            q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join)
        self.g.drawPath(path, q)

    def sil(self, path):
        # tamamen saydam yap (pencere açıklığı gibi)
        q = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)
        self.c.drawPath(path, q); self.g.drawPath(path, q)

    # --- örtücü taban + vuruşlar
    def boya(self, path, renk, mod='yatay', vurus_w=10, aci=0.0, sapma=0.11, yogunluk=2.2,
             uzunluk=(3, 7), koyu=None, acik=None, seyrek=0.07, isik=None, alfa=(0.55, 0.9)):
        """path'i renk ile örter, sonra aynı rengin ±sapma tonlarıyla şerit vuruşlar atar.
        mod: 'yatay' (aci yönünde), 'dikey', 'meridyen' (kubbe), 'alev' (selvi)
        isik: (x0, x1) aralığında soldan sağa koyudan açığa ton kayması (kubbe ve silindirler)"""
        base = C(renk) if isinstance(renk, str) else renk
        self.doldur(path, base)
        b = path.computeTightBounds(); x0, y0, x1, y1 = b.left(), b.top(), b.right(), b.bottom()
        A = max(1.0, (x1 - x0) * (y1 - y0))
        r = self.rng
        n = int(A / (vurus_w * vurus_w * (uzunluk[0] + uzunluk[1]) / 2) * yogunluk) + 3
        self.c.save(); self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        for k in range(n):
            cx, cy = r.uniform(x0 - vurus_w, x1 + vurus_w), r.uniform(y0 - vurus_w, y1 + vurus_w)
            Lh = r.uniform(*uzunluk) * vurus_w
            if mod == 'yatay':
                a = aci + r.normal(0, 0.06) + 0.08 * math.sin(cx * 0.004 + cy * 0.006 + self.seed)
            elif mod == 'dikey':
                a = math.pi / 2 + r.normal(0, 0.05)
            elif mod == 'alev':
                a = math.pi / 2 + r.normal(0, 0.25)
            elif mod == 'meridyen':
                mx = (x0 + x1) / 2; u = (cx - mx) / max(1, (x1 - x0) / 2)
                a = math.pi / 2 - u * 0.9 * (cy - y0) / max(1, y1 - y0) + r.normal(0, 0.04)
            else:
                a = r.uniform(0, math.pi)
            f = r.normal(0, sapma)
            if isik is not None:
                u = np.clip((cx - isik[0]) / max(1, isik[1] - isik[0]), 0, 1)
                if ISIK_YON[0] < 0: u = 1 - u
                f += -0.20 + 0.36 * u ** 0.8
            c2 = ton(base, f)
            if koyu is not None and r.random() < seyrek: c2 = ton(C(koyu), r.normal(0, 0.05))
            elif acik is not None and r.random() < seyrek: c2 = ton(C(acik), r.normal(0, 0.05))
            m = 6; pts = []
            bend = r.normal(0, 0.12)
            for i in range(m):
                t = i / (m - 1) - 0.5
                aa = a + bend * t
                pts.append((cx + math.cos(aa) * Lh * t, cy + math.sin(aa) * Lh * t))
            sp = serit(pts, vurus_w * r.uniform(0.7, 1.15), uc=0.25)
            if sp is None: continue
            p = skia.Paint(AntiAlias=True, Color=col(c2[:3] + (int(255 * r.uniform(*alfa)),)))
            self.c.drawPath(sp, p)
        self.c.restore()

    # --- beyazlar: uzun, yarı saydam, yakın tonlu krem ve gri vuruşlar (çizik çizik durmaz); golge: soldan sağa hacim
    def beyaz_boya(self, path, yon='yatay', vurus_w=7, golge=None, guc=1.0):
        self.doldur(path, '#F6F4ED')
        b = path.computeTightBounds(); x0, y0, x1, y1 = b.left(), b.top(), b.right(), b.bottom(); r = self.rng
        w = max(0.9, vurus_w * 1.35); boyut = (x1 - x0) if yon == 'yatay' else (y1 - y0)
        L = min(14 * w, 1.1 * boyut)
        n = int((x1 - x0) * (y1 - y0) / max(1e-6, w * L) * 1.5) + 3
        a0 = 0 if yon == 'yatay' else math.pi / 2
        self.c.save(); self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        for _ in range(n):
            cx, cy = r.uniform(x0 - 0.2 * w, x1 + 0.2 * w), r.uniform(y0, y1); Lh = L * r.uniform(0.5, 1.2); a = a0 + r.normal(0, 0.018)
            c = [(235, 231, 220), (228, 230, 230), (250, 249, 245), (240, 235, 226)][int(r.integers(4))]
            pts = [(cx + math.cos(a) * Lh * q, cy + math.sin(a) * Lh * q) for q in np.linspace(-0.5, 0.5, 6)]
            sp = serit(pts, w * r.uniform(0.7, 1.3), w_fn=KUT_UC)
            if sp is not None: self.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(c + (int(255 * guc * r.uniform(0.25, 0.55)),))))
        if golge is not None:
            golge = golge[::ISIK_YON[0]]
            sh = skia.GradientShader.MakeLinear([skia.Point(golge[0], 0), skia.Point(golge[1], 0)],
                [col((120, 124, 140, 62)), col((120, 124, 140, 14)), col((255, 255, 255, 0)), col((120, 124, 140, 26))], [0, 0.35, 0.72, 1])
            self.c.drawPath(path, skia.Paint(AntiAlias=True, Shader=sh))
        self.c.restore()

    # --- guaş: geniş, küt uçlu, yakın tonlu vuruşlar (örnek görseldeki kubbe ve kasnak)
    def guas(self, path, renk, yon='dikey', w=8, isik=None, sapma=0.05, koyu=None, acik=None, yog=1.0, boy=(5, 12), alfa=(0.40, 0.80), aci=None, kars=0.46):
        """isik=(x0, x1): silindir ışığı; solda koyu, sağ omuzda açık, sağ kenarda yine hafif koyu"""
        base = C(renk) if isinstance(renk, str) else renk
        self.doldur(path, base)
        b = path.computeTightBounds(); x0, y0, x1, y1 = b.left(), b.top(), b.right(), b.bottom(); r = self.rng
        n = int((x1 - x0) * (y1 - y0) / (w * w * sum(boy) / 2) * 3.2 * yog) + 4
        a0 = aci if aci is not None else (math.pi / 2 if yon == 'dikey' else 0)
        self.c.save(); self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        for _ in range(n):
            cx, cy = r.uniform(x0 - w * 0.3, x1 + w * 0.3), r.uniform(y0 - w, y1 + w); Lh = w * r.uniform(*boy); a = a0 + r.normal(0, 0.03)
            f = r.normal(0, sapma) + (isik_tonu(2 * (cx - isik[0]) / max(1, isik[1] - isik[0]) - 1, kars) if isik is not None else 0)
            c = ton(base, f)
            if koyu is not None and r.random() < 0.07: c = karis(c, C(koyu), 0.6)
            if acik is not None and r.random() < 0.07: c = karis(c, C(acik), 0.5)
            pts = [(cx + math.cos(a) * Lh * q, cy + math.sin(a) * Lh * q) for q in np.linspace(-0.5, 0.5, 6)]
            sp = serit(pts, w * r.uniform(0.6, 1.2), w_fn=KUT_UC)
            if sp is not None: self.c.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(c[:3] + (int(255 * r.uniform(*alfa)),))))
        self.c.restore()

    # --- yumuşak gölge: yolun içine, verilen noktalar arasında doğrusal ton (renkler RGBA)
    def golgele(self, path, p0, p1, renkler, konum=None):
        sh = skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [col(c) for c in renkler], konum)
        self.c.drawPath(path, skia.Paint(AntiAlias=True, Shader=sh))

    # --- altın çizgi: hem ana tuvale hem altın maskeye
    def altin(self, path, w=1.6, dolgu=False, degisken=True):
        r = self.rng
        if dolgu:
            for cv, cc in ((self.c, C('altin')), (self.g, (255, 255, 255, 255))):
                cv.drawPath(path, skia.Paint(AntiAlias=True, Color=col(cc)))
            return
        # kalınlığı hafifçe değişen çizgi: yolu örnekleyip parça parça şerit çiz
        m = skia.PathMeasure(path, False, 1)
        while True:
            L = m.getLength()
            if L <= 0:
                if not m.nextContour(): break
                continue
            n = max(4, int(L / 3))
            ph = r.uniform(0, 6.28)
            pts = []; ws = []
            for i in range(n + 1):
                pos, tan = m.getPosTan(L * i / n); pts.append((pos.fX, pos.fY))
                ws.append(w * (0.82 + 0.18 * math.sin(i * 0.37 + ph) + 0.08 * r.normal()) if degisken else w)
            pts = np.array(pts); ws = np.clip(np.array(ws), w * 0.55, w * 1.3)
            d = np.gradient(pts, axis=0); d /= (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
            nn = np.stack([-d[:, 1], d[:, 0]], 1)
            Lp = pts + nn * ws[:, None] / 2; Rp = pts - nn * ws[:, None] / 2
            poly = list(map(tuple, Lp)) + list(map(tuple, Rp[::-1]))
            sp = yol(poly, True)
            for cv, cc in ((self.c, C('altin')), (self.g, (255, 255, 255, 255))):
                cv.drawPath(sp, skia.Paint(AntiAlias=True, Color=col(cc)))
                if not m.isClosed():
                    for e in (0, len(pts) - 1):
                        cv.drawCircle(pts[e][0], pts[e][1], ws[e] / 2, skia.Paint(AntiAlias=True, Color=col(cc)))
            if not m.nextContour(): break

    def cizgi(self, path, renk, w=1.5, alfa=255):
        p = skia.Paint(AntiAlias=True, Color=col(C(renk, alfa) if isinstance(renk, str) else renk),
                       Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                       StrokeJoin=skia.Paint.kRound_Join)
        self.c.drawPath(path, p)
        cc = C(renk, alfa) if isinstance(renk, str) else renk
        self._altin_sil(path, cc[3] if len(cc) > 3 else 255, stroke=w)

    # --- bitir: altına tane + kâğıt dokusu
    def bitir(self, kagit=0.035, perdah=0.025):
        img = self.s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,
                                                 alphaType=skia.kUnpremul_AlphaType).astype(np.float32)
        g = self.gs.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,
                                                alphaType=skia.kUnpremul_AlphaType)[..., 3].astype(np.float32) / 255
        H, W = g.shape; r = np.random.default_rng(self.seed + 991)
        if g.max() > 0:
            # taneli parıltı: ince gürültü + kenarda koyulaşma + seyrek ışık
            n1 = r.normal(0, 1, (H, W)).astype(np.float32)
            n2 = ndimage.gaussian_filter(r.normal(0, 1, (H, W)).astype(np.float32), 3 * self.res)
            n2 /= (n2.std() + 1e-6)
            gb = ndimage.gaussian_filter(g, 0.8 * self.res)
            kenar = np.clip((g - gb) * 3, 0, 1)
            base = np.array(C('altin')[:3], np.float32)
            f = 1 + 0.10 * n1 + 0.10 * n2 - 0.22 * kenar
            spark = (r.random((H, W)) < 0.025).astype(np.float32) * 0.28
            goldc = np.clip(base[None, None, :] * f[..., None] + 255 * spark[..., None] * 0.6, 0, 255)
            goldc = goldc * np.array([1.0, 0.985, 0.95])  # hafif sıcak
            m = g[..., None]
            img[..., :3] = img[..., :3] * (1 - m) + goldc * m
        # kâğıt lif dokusu (yalnız boyalı piksellerde) + çok yumuşak perdah dalgası
        a = img[..., 3:4] / 255
        lif = ndimage.gaussian_filter(r.normal(0, 1, (H, W)).astype(np.float32), (0.6 * self.res, 2.2 * self.res))
        lif = np.clip((lif - lif.mean()) / max(float(lif.std()), 0.05), -4, 4)
        dal = ndimage.gaussian_filter(r.normal(0, 1, (H // 8 + 1, W // 8 + 1)).astype(np.float32), 6)
        dal = dal - dal.mean()                       # küçük sprite'ta alan neredeyse sabit: ortalama çıkarılmazsa
        dal = dal / max(float(dal.std()), 0.05)      # bölme onu ±yüzlerce kat büyütür (siyah/beyaz gül hatası)
        dal = np.clip(dal, -3, 3)
        dal = ndimage.zoom(dal, (H / dal.shape[0], W / dal.shape[1]), order=1)[:H, :W]
        mod = 1 + kagit * 0.5 * lif + perdah * dal
        img[..., :3] = np.clip(img[..., :3] * mod[..., None], 0, 255)
        self.arr = img.astype(np.uint8)
        return self.arr

def resim(arr):
    """RGBA uint8 (unpremul) → skia.Image (mipmap'li). Renkler önceden alfayla çarpılır: süzme ve küçültme sırasında
    saydam piksellerin siyahı kenara karışmaz (yoksa çayır ve tepe kenarlarında kesik kesik koyu bir kıl çizgisi kalıyordu)"""
    a = arr[..., 3:4].astype(np.uint16)
    pm = arr.copy()
    pm[..., :3] = ((arr[..., :3].astype(np.uint16) * a + 127) // 255).astype(np.uint8)
    im = skia.Image.fromarray(np.ascontiguousarray(pm), colorType=skia.kRGBA_8888_ColorType,
                              alphaType=skia.kPremul_AlphaType)
    return im.withDefaultMipmaps()
