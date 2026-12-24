# motor.py — 2.5B çok katmanlı kamera, sahne ağacı, kolaylaştırma eğrileri
import math, numpy as np, skia, cv2
from stil import Katman, resim

W, H, FPS = 1080, 1920, 30
F = 1000.0  # odak; ana düzlem derinliği

SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
SAMP1 = skia.SamplingOptions(skia.FilterMode.kLinear)
ORNEK = 2       # tam boyda sahne bu kadar kat büyük çizilir, alan ortalamasıyla küçültülür (ciz_ince)
TUVAL = [1.0]   # çizilen tuvalin kök ölçeği (kameranınki hariç): atlasını kendi seçen öğeler okur

# ses_veri.py için: sahne kurulurken açılan her gül ve uçan her kuş buraya yazılır (ses, çizilen harekete bu kayıttan bağlanır)
SES_KAYIT = []
def ses_kayit(**kw): SES_KAYIT.append(kw)

# ---------------------------------------------------------------- sprite
class Sprite:
    """arr: RGBA unpremul; res: authored px başına piksel; (ox,oy): dizinin sol üstünün authored koordinatı;
    pivot: authored koordinatta dönme/yerleşim noktası"""
    def __init__(self, arr, res, ox, oy, pivot=(0, 0)):
        self.arr, self.res, self.ox, self.oy, self.pivot = arr, res, ox, oy, pivot
        self._img = None
    @property
    def img(self):
        if self._img is None:
            self._img = resim(self.arr)
        return self._img
    @property
    def w(self): return self.arr.shape[1] / self.res
    @property
    def h(self): return self.arr.shape[0] / self.res

def doku(sp, kucultme, doseme=skia.TileMode.kDecal):
    """örgülerin dokusu: Skia'nın CPU çiziminde drawVertices küçültme seviyesi seçmez, hep en büyük resimden okur (küçük çizilen eteğin kıvrımları
    kesik kesik çıkar, kareden kareye kıpırdaşır). Burada resmin yarı yarıya küçülen kopyaları tutulur; kucultme (res / ekran ölçeği) hangi ikisinin
    arasına düşüyorsa ikisi karıştırılır. drawImage'ın yaptığının aynısıdır."""
    P = sp.__dict__.setdefault('_doku', {}).get(doseme)
    if P is None:
        a = sp.arr.astype(np.float32); a[..., :3] *= a[..., 3:4] / 255; h0, w0 = a.shape[:2]; P = sp._doku[doseme] = [sp.img.makeShader(doseme, doseme, SAMP1)]
        while len(P) < 5 and min(a.shape[:2]) > 6:
            a = cv2.resize(a, ((a.shape[1] + 1) // 2, (a.shape[0] + 1) // 2), interpolation=cv2.INTER_AREA); q = np.clip(np.rint(a), 0, 255).astype(np.uint8); q[..., :3] = np.minimum(q[..., :3], q[..., 3:4])
            im = skia.Image.fromarray(np.ascontiguousarray(q), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
            m = skia.Matrix(); m.setScale(w0 / a.shape[1], h0 / a.shape[0]); P.append(im.makeShader(doseme, doseme, SAMP1, m))
    L = min(max(0.0, math.log2(max(kucultme, 1e-6))), len(P) - 1.0)
    if TUVAL[0] < 0.9: return P[int(L + 0.5)]      # küçük önizleme: karışım yerine en yakın seviye (hız)
    k = int(L); u = L - k
    return P[k] if u < 0.01 else P[k + 1] if u > 0.99 else skia.Shaders.Lerp(u, P[k], P[k + 1])
def olcek(cv):
    """tuvalin o andaki ölçeği"""
    m = cv.getTotalMatrix(); return math.sqrt(abs(m.getScaleX() * m.getScaleY() - m.getSkewX() * m.getSkewY()))

def parca(fn, x0, y0, x1, y1, res=2.0, pivot=(0, 0), seed=1, kagit=0.035, perdah=0.025):
    """authored kutuda (x0,y0)-(x1,y1) fn(k) ile çizer, Sprite döner"""
    k = Katman(x1 - x0, y1 - y0, res=res, seed=seed)
    k.c.translate(-x0, -y0); k.g.translate(-x0, -y0)
    fn(k)
    arr = k.bitir(kagit=kagit, perdah=perdah)
    return Sprite(arr, res, x0, y0, pivot)

# ---------------------------------------------------------------- zaman eğrileri
def klamp(x, a=0.0, b=1.0): return a if x < a else (b if x > b else x)

def smooth(u):
    u = klamp(u); return u * u * (3 - 2 * u)

def smoother(u):
    u = klamp(u); return u * u * u * (u * (u * 6 - 15) + 10)

def yolculuk_u(t, t0, t1, ta=None, td=None):
    """t0→t1 arası 0→1; hızlanma ta, yavaşlama td (sin² rampalar), arada sabit hız"""
    T = t1 - t0
    if T <= 0: return 1.0 if t >= t1 else 0.0
    if ta is None: ta = min(1.2, T * 0.38)
    if td is None: td = min(2.0, T - ta)
    tc = max(0.0, T - ta - td)
    # hız profili alanı: rampa alanı = süre/2
    A = ta / 2 + tc + td / 2
    s = klamp(t - t0, 0, T)
    if s <= ta:
        d = (s / 2 - ta / (2 * math.pi) * math.sin(math.pi * s / ta)) if ta > 0 else 0
    elif s <= ta + tc:
        d = ta / 2 + (s - ta)
    else:
        q = s - ta - tc
        d = ta / 2 + tc + (q / 2 + td / (2 * math.pi) * math.sin(math.pi * q / td)) if td > 0 else ta / 2 + tc
    return d / A

def yumusak_dur(s, T, td):
    """birim hızla ilerleyip T'den sonra td sn'de yumuşakça duran hareketin aldığı yol (toplam T + td/2).
    min(s, T) yerine kullanılır: hız bir karede kesilmez"""
    if s <= T: return s
    q = klamp((s - T) / td)
    return T + td * (q / 2 + math.sin(math.pi * q) / (2 * math.pi))

def yumusak_kalk(s, td):
    """s=0'da duran, td sn'de yumuşakça birim hıza çıkan hareketin aldığı yol (sonrası s - td/2). max(0, s) yerine kullanılır"""
    if s <= 0: return 0.0
    q = klamp(s / td)
    return td * (q / 2 - math.sin(math.pi * q) / (2 * math.pi)) + max(0.0, s - td)

def lerp(a, b, u): return a + (b - a) * u

def dalga(t, per, faz=0.0, gen=1.0):
    return gen * math.sin(2 * math.pi * (t / per + faz))

# ---------------------------------------------------------------- sahne ağacı
def _v(x, t):
    return x(t) if callable(x) else x

# yalnız bulut yerleştirme maskesi için: [mod, iç sayaç]; mod None (hepsi), 'figursuz' ya da 'figur' (yalnız insan figürleri)
MASKE_FILTRE = [None, 0]

class Dugum:
    """Sahne ağacı düğümü. x,y: ebeveyn koordinatında pivot yeri; rot derece; sc ölçek (ya da sx,sy);
    alfa; flip: yatay ayna; sp: Sprite (pivotu yerel 0,0'a oturur); cocuklar: alt düğümler (çizim sırası);
    ciz: özel çizim fn(canvas, t); klip: yerel koordinatta skia.Path; t0,t1 görünürlük."""
    def __init__(self, sp=None, x=0.0, y=0.0, rot=0.0, sc=1.0, sx=None, sy=None, alfa=1.0, flip=False,
                 cocuklar=None, ciz=None, klip=None, t0=-1e9, t1=1e9, ad=''):
        self.sp, self.x, self.y, self.rot, self.sc = sp, x, y, rot, sc
        self.sx, self.sy, self.alfa, self.flip = sx, sy, alfa, flip
        self.cocuklar = list(cocuklar) if cocuklar else []
        self.ciz_fn, self.klip, self.t0, self.t1, self.ad = ciz, klip, t0, t1, ad
    def ekle(self, *d):
        self.cocuklar.extend(d); return self

    def ciz(self, cv, t, a_ust=1.0):
        if t < self.t0 or t >= self.t1: return
        fig = getattr(self, 'figur', False)
        if fig and MASKE_FILTRE[0] == 'figursuz': return
        a = a_ust * _v(self.alfa, t)
        if a <= 0.002: return
        sc = _v(self.sc, t)
        sx = _v(self.sx, t) if self.sx is not None else 1.0
        sy = _v(self.sy, t) if self.sy is not None else 1.0
        sx *= sc; sy *= sc
        if abs(sx) < 1e-4 or abs(sy) < 1e-4: return
        cv.save()
        cv.translate(_v(self.x, t), _v(self.y, t))
        r = _v(self.rot, t)
        if r: cv.rotate(r)
        if self.flip: sx = -sx
        if sx != 1 or sy != 1: cv.scale(sx, sy)
        if self.klip is not None:
            kp = _v(self.klip, t)
            if kp is not None: cv.clipPath(kp, skia.ClipOp.kIntersect, True)
        if fig: MASKE_FILTRE[1] += 1
        kendi = MASKE_FILTRE[0] != 'figur' or MASKE_FILTRE[1] > 0
        if self.sp is not None and kendi:
            sp = self.sp
            cv.save()
            cv.translate(sp.ox - sp.pivot[0], sp.oy - sp.pivot[1])
            cv.scale(1 / sp.res, 1 / sp.res)
            paint = skia.Paint(AntiAlias=True)
            if a < 0.999: paint.setAlphaf(a)
            cv.drawImage(sp.img, 0, 0, SAMP, paint)
            cv.restore()
        if self.ciz_fn is not None and kendi:
            self.ciz_fn(cv, t, a)
        for c in self.cocuklar:
            c.ciz(cv, t, a)
        if fig: MASKE_FILTRE[1] -= 1
        cv.restore()

class Orgu(Dugum):
    """sprite'ı üçgen ızgarayla büken düğüm (kumaş, dirsek, nefes, kanat). bukme(X, Y, t) -> (X', Y'): sprite'ın çizim koordinatında
    (pivot çıkarılmadan) numpy dizileri. Doku kareden kareye aynı kalır, yalnız köşeler yer değiştirir."""
    def __init__(self, sp, bukme, nx=8, ny=26, **kw):
        super().__init__(None, **kw); self.osp = sp; self.bukme = bukme
        self.X, self.Y = np.meshgrid(np.linspace(sp.ox, sp.ox + sp.w, nx + 1), np.linspace(sp.oy, sp.oy + sp.h, ny + 1))
        self.tex = [skia.Point(float((x - sp.ox) * sp.res), float((y - sp.oy) * sp.res)) for x, y in zip(self.X.ravel(), self.Y.ravel())]
        self.idx = [k for j in range(ny) for i in range(nx) for k in (lambda p, q: (p, p + 1, q, p + 1, q + 1, q))(j * (nx + 1) + i, (j + 1) * (nx + 1) + i)]
        self.ciz_fn = self._ciz
    def _ciz(self, cv, t, a):
        X2, Y2 = self.bukme(self.X, self.Y, t); px, py = self.osp.pivot
        pos = [skia.Point(float(u - px), float(v - py)) for u, v in zip(np.ravel(X2), np.ravel(Y2))]
        p = skia.Paint(AntiAlias=True, Shader=doku(self.osp, self.osp.res / max(1e-6, olcek(cv))))
        if a < 0.999: p.setAlphaf(a)
        cv.drawVertices(skia.Vertices(skia.Vertices.kTriangles_VertexMode, pos, self.tex, None, self.idx), p)

def rampa(a, b, y):
    """a→b arası 0→1 yumuşak geçiş (numpy dizileri için)"""
    u = np.clip((y - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)

# ---------------------------------------------------------------- sahne ve kamera
_yuzey = {}
class Sahne:
    """katmanlar: [(D, Dugum)] arkadan öne. D=None: sabit (kameradan bağımsız).
    kamera(t) -> (cx, cy, z): ana düzlemde (D=1000) ekran merkezine gelen nokta ve ana düzlem yakınlaşması."""
    def __init__(self, t0, t1, kamera, ad=''):
        self.t0, self.t1, self.kamera, self.ad = t0, t1, kamera, ad
        self.katmanlar = []
    def katman(self, D, dugum=None):
        d = dugum or Dugum()
        self.katmanlar.append((D, d)); return d

    def matris(self, D, t):
        cx, cy, z = self.kamera(t)
        if D is None: return 1.0, 0.0, 0.0
        Z = F * (1 - 1 / z)
        s = D / (D - Z)
        X, Y = cx - W / 2, cy - H / 2
        return s, -F * X / (D - Z), -F * Y / (D - Z)

    def ekran(self, D, x, y, t):
        s, ox, oy = self.matris(D, t)
        return W / 2 + s * (x - W / 2) + ox, H / 2 + s * (y - H / 2) + oy

    def ciz_ince(self, cv, t):
        """sahneyi iki kat büyük çizip küçültür: kamera ilerlerken ince çizgiler kırpışmaz, doku net kalır. Yazılar bunun üstüne doğrudan tam boyda çizilir."""
        if ORNEK == 1 or olcek(cv) < 0.999: return self.ciz(cv, t)
        if not _yuzey: b = np.zeros((H * ORNEK, W * ORNEK, 4), np.uint8); _yuzey.update(b=b, s=skia.Surface(b, colorType=skia.kRGBA_8888_ColorType))
        c = _yuzey['s'].getCanvas(); c.clear(skia.Color(0, 0, 0)); c.save(); c.scale(ORNEK, ORNEK); self.ciz(c, t); c.restore()
        cv.drawImage(skia.Image.fromarray(cv2.resize(_yuzey['b'], (W, H), interpolation=cv2.INTER_AREA), colorType=skia.kRGBA_8888_ColorType), 0, 0)

    def ciz(self, cv, t):
        TUVAL[0] = olcek(cv)
        for D, d in self.katmanlar:
            s, ox, oy = self.matris(D, t)
            cv.save()
            cv.translate(W / 2 + ox, H / 2 + oy); cv.scale(s, s); cv.translate(-W / 2, -H / 2)
            d.ciz(cv, t, 1.0)
            cv.restore()
