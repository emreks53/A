# Kapanış: fotoğraf gerçekliğinde okuma köşesi (Shutterstock) + künye. Yalnız çok yavaş yakınlaşma ve ince film greni.
import os, glob, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from lib import W, H
from timeline import CLOSE_T0, TOTAL
D = os.path.dirname(os.path.abspath(__file__))
KUNYE = ['Risale-i Nur', 'Sözler', 'Yirmi Dördüncü Söz', '386. Sayfa']
KUNYE_T = [CLOSE_T0 + 0.9, CLOSE_T0 + 1.35, CLOSE_T0 + 1.8, CLOSE_T0 + 2.25]
KUNYE_CY = float(os.environ.get('KUNYE_CY', 478))    # fotoğrafın sakin bölgesi: gökyüzü (ilk satır güvenli alanın hemen altında)
XFADE = 0.7
ZOOM = (1.0, 1.045)

def _photo():
    # KAPANIS_FILE yalnız yerleşim denemesi içindir (final.py bunu reddeder); asıl görsel kapanis/kapanis.* dosyasıdır
    ov = os.environ.get('KAPANIS_FILE')
    fs = [ov] if ov else sorted(glob.glob(os.path.join(D, 'kapanis', 'kapanis.*')))
    if not fs: raise FileNotFoundError('kapanis/kapanis.(jpg|png|webp) yok — Shutterstock görseli bekleniyor')
    im = Image.open(fs[0]).convert('RGB')
    w, h = im.size
    # 9:16 kırp (kapla)
    tr = 9 / 16
    if w / h > tr:
        nw = int(h * tr); x0 = (w - nw) // 2; im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / tr); y0 = int((h - nh) * float(os.environ.get('KAPANIS_Y', 0.5))); im = im.crop((0, y0, w, y0 + nh))
    S = 1.12
    im = im.resize((int(W * S), int(H * S)), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)

_P = None
_fonts = {}
def font(sz):
    if sz not in _fonts: _fonts[sz] = ImageFont.truetype(os.path.join(D, 'fonts', 'CG-600-italic.ttf'), sz)
    return _fonts[sz]
SIZES = [84, 64, 64, 58]
_K = None
def _kunye_layers():
    global _K
    if _K is not None: return _K
    L = []
    gap = [0, 92, 76, 76]
    y = KUNYE_CY - 140
    for i, (txt, sz) in enumerate(zip(KUNYE, SIZES)):
        y += gap[i]
        f = font(sz)
        img = Image.new('L', (W, sz * 2 + 60), 0); d = ImageDraw.Draw(img)
        tw = f.getlength(txt); d.text(((W - tw) / 2, 30), txt, font=f, fill=255)
        a = np.asarray(img, np.float32) / 255
        L.append((a, cv2.GaussianBlur(a, (0, 0), 2.4) * 0.8, cv2.GaussianBlur(a, (0, 0), 17) * 0.7, int(y - sz * 0.62 - 30)))
    _K = L; return L

_rng = np.random.default_rng(11)
GRS = [_rng.standard_normal((H, W)).astype(np.float32) * 1.9 for _ in range(6)]     # kamera çekimi gibi ince, akan film greni (yalnız fotoğrafta)

def frame(t):
    global _P
    if _P is None: _P = _photo()
    x = min(1.0, max(0.0, (t - CLOSE_T0) / (TOTAL - CLOSE_T0)))
    z = ZOOM[0] + (ZOOM[1] - ZOOM[0]) * (x * x * (3 - 2 * x))
    ph, pw = _P.shape[:2]
    s = (W * 1.12 / pw) * 0 + 1 / 1.12 * z  # foto 1.12 kat büyük; z ile yakınlaş
    M = np.float32([[s, 0, W / 2 - s * pw / 2], [0, s, H / 2 - s * ph / 2]])
    rgb = cv2.warpAffine(_P, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    i = int(round(t * 30)); g_ = np.roll(GRS[i % 6], (int(i * 37) % H, int(i * 61) % W), (0, 1))
    rgb = rgb + g_[..., None]
    if t < CLOSE_T0 + XFADE:
        import render
        code, sh = render.shot_for(CLOSE_T0 - 1e-3)
        g = np.asarray(sh.render(t).convert('RGB')).astype(np.float32)
        g = render.finish(g.astype(np.uint8)).astype(np.float32)
        a = (t - CLOSE_T0) / XFADE; a = a * a * (3 - 2 * a)
        rgb = g * (1 - a) + rgb * a
    for (txt, tight, wide, top), t0 in zip(_kunye_layers(), KUNYE_T):
        a = min(1.0, max(0.0, (t - t0) / 0.6)); a = a * a * (3 - 2 * a)
        if a <= 0: continue
        h = txt.shape[0]; y0, y1 = max(0, top), min(H, top + h); sl = slice(y0 - top, y1 - top)
        reg = rgb[y0:y1]
        sh_ = np.clip(1 - (1 - wide[sl] * a) * (1 - tight[sl] * a), 0, 1)[..., None]
        reg = reg * (1 - sh_) + np.array([10, 8, 6], np.float32) * sh_
        ta = (txt[sl] * a)[..., None]
        rgb[y0:y1] = reg * (1 - ta) + np.array([251, 243, 228], np.float32) * ta
    return np.clip(rgb, 0, 255).astype(np.uint8)
