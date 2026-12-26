# Kapanış: kullanıcının attığı görsel, hiç değiştirilmeden (renk, ton, rötuş, gren yok) + üstünde ayrı katman olarak künye.
# Yalnız kareye sığdırma ölçeği ve çok yavaş yakınlaşma uygulanır.
import os, glob, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from lib import W, H
from timeline import CLOSE_T0, TOTAL
D = os.path.dirname(os.path.abspath(__file__))
KUNYE = ['Risale-i Nur', 'Sözler', 'Yirmi Dördüncü Söz', '386. Sayfa']
KUNYE_T = [CLOSE_T0 + 0.9, CLOSE_T0 + 1.35, CLOSE_T0 + 1.8, CLOSE_T0 + 2.25]
KUNYE_Y0 = 366                                       # ilk satırın taban çizgisi; künye fotoğrafın sakin bölgesinde, gökyüzünde (güvenli alanın hemen altında)
XFADE = 0.7
ZOOM = (1.0, 1.04)

K2 = 2                                               # 2 kat örneklenmiş ana kopya: yavaş yakınlaşmada ince doku kıpırdamaz
def _photo():
    # KAPANIS_FILE yalnız yerleşim denemesi içindir (final.py bunu reddeder); asıl görsel kapanis/kapanis.* dosyasıdır
    ov = os.environ.get('KAPANIS_FILE')
    fs = [ov] if ov else sorted(glob.glob(os.path.join(D, 'kapanis', 'kapanis.*')))
    if not fs: raise FileNotFoundError('kapanis/kapanis.(jpg|png|webp) yok — kapanış görseli bekleniyor')
    im = Image.open(fs[0]).convert('RGB'); w, h = im.size
    s = max(W / w, H / h); a = np.asarray(im).astype(np.float32)           # kareyi kaplayan en küçük ölçek (taşan kenar < 1 px)
    nw, nh = round(w * s * K2), round(h * s * K2)
    return np.dstack([np.asarray(Image.fromarray(a[..., k], 'F').resize((nw, nh), Image.LANCZOS)) for k in range(3)])

_P = None
_fonts = {}
def font(sz):
    if sz not in _fonts: _fonts[sz] = ImageFont.truetype(os.path.join(D, 'fonts', 'CG-600-italic.ttf'), sz)
    return _fonts[sz]
SIZES, GAPS = [88, 68, 68, 64], [0, 94, 78, 77]
OZ = ['lnum']                                         # rakamlar satır boyunda (386 bir bakışta okunsun)
RENK, GOLGE = np.array([255, 252, 244], np.float32), np.array([22, 40, 68], np.float32)
# Gök açık renkli; okunaklılık yalnız yazının kendi yumuşak gölgesiyle sağlanır, fotoğrafa dokunulmaz: (genişletme px, bulanıklık, yoğunluk)
GOLGE_KAT = [(0, 3.2, 0.80), (2, 7.0, 0.42), (5, 20.0, 0.48)]          # kenarı dağınık: harfin çevresinde ince koyu hat görünmez
_K = None
def _kunye_layers():
    global _K
    if _K is not None: return _K
    L = []; y = KUNYE_Y0; PAY = 90
    for txt, sz, g in zip(KUNYE, SIZES, GAPS):
        y += g; f = font(sz); img = Image.new('L', (W, sz + 2 * PAY), 0)
        ImageDraw.Draw(img).text(((W - f.getlength(txt, features=OZ)) / 2, PAY + sz * 0.72), txt, font=f, fill=255, anchor='ls', features=OZ)
        a = np.asarray(img, np.float32) / 255; ac = np.ones_like(a)
        for dil, sg, op in GOLGE_KAT:
            m = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * dil + 1, 2 * dil + 1))) if dil else a
            ac *= 1 - np.clip(cv2.GaussianBlur(m, (0, 0), sg) * op, 0, 1)
        L.append((a, 1 - ac, int(round(y - PAY - sz * 0.72))))
    _K = L; return L

def frame(t):
    global _P
    if _P is None: _P = _photo()
    x = min(1.0, max(0.0, (t - CLOSE_T0) / (TOTAL - CLOSE_T0)))
    z = ZOOM[0] + (ZOOM[1] - ZOOM[0]) * (x * x * (3 - 2 * x))
    ph, pw = _P.shape[:2]
    s = z / K2
    M = np.float32([[s, 0, W / 2 - s * pw / 2 + (s - 1) / 2], [0, s, H / 2 - s * ph / 2 + (s - 1) / 2]])     # piksel merkezleri çakışır
    rgb = cv2.warpAffine(_P, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if t < CLOSE_T0 + XFADE:
        import render
        code, sh = render.shot_for(CLOSE_T0 - 1e-3)
        g = np.asarray(sh.render(t).convert('RGB')).astype(np.float32)
        g = render.finish(g.astype(np.uint8)).astype(np.float32)
        a = (t - CLOSE_T0) / XFADE; a = a * a * (3 - 2 * a)
        rgb = g * (1 - a) + rgb * a
    for (txt, gol, top), t0 in zip(_kunye_layers(), KUNYE_T):
        a = min(1.0, max(0.0, (t - t0) / 0.6)); a = a * a * (3 - 2 * a)
        if a <= 0: continue
        y0, y1 = max(0, top), min(H, top + txt.shape[0]); sl = slice(y0 - top, y1 - top)
        g_, ta = gol[sl][..., None], txt[sl][..., None]
        tam = (rgb[y0:y1] * (1 - g_) + GOLGE * g_) * (1 - ta) + RENK * ta                    # satır bitmiş hâliyle tek katman: belirirken harfler grileşmez
        rgb[y0:y1] = rgb[y0:y1] * (1 - a) + tam * a
    return np.clip(rgb + 0.5, 0, 255).astype(np.uint8)
