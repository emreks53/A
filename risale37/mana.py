# Kelime manası altyazısı: kutusuz, çizgisiz, konturu olmayan fildişi yazı + dibinde yumuşak füme gölge; Allah lafzı/isimleri yukarıda
import json, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from lib import W, H
D = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(D, 'fonts', 'CG-600-italic.ttf')
SIZE = 80
Y_BASE = 1210          # alt satırın taban çizgisine yakın merkez (karenin ~%63'ü)
MAXW = 700
RAISE = 0.165          # em
_font = ImageFont.truetype(FONT, SIZE)
MANALAR = json.load(open(os.path.join(D, 'manalar.json'), encoding='utf-8'))
IVORY = (251, 243, 228)
# Yazının çevresi. Kullanıcı: "harflerin etrafındaki siyah ince hat çok siyah olunca, çok iyi durmuyor". Kontur yok, siyah yok:
# okunaklılığı harfin dibindeki dağınık füme gölge taşır. 26 mananın karesinde ölçüldü: kenar koyulaşması eskisinden az, yazı/kenar karşıtlığı en az 7,4.
KOYU = np.array([32, 31, 28], np.float32)
GOLGE_KAT = [(5.0, 0.75), (14.0, 0.35)]                      # (bulanıklık px, yoğunluk)

def koyu_katman(a):
    ac = np.ones_like(a)
    for sg, op in GOLGE_KAT: ac *= 1 - np.clip(cv2.GaussianBlur(a, (0, 0), sg) * op, 0, 1)
    return 1 - ac

def _lines(text):
    words = text.split()
    if _font.getlength(text) <= MAXW: return [words]
    best = None
    for k in range(1, len(words)):
        a, b = ' '.join(words[:k]), ' '.join(words[k:])
        d = abs(_font.getlength(a) - _font.getlength(b))
        if max(_font.getlength(a), _font.getlength(b)) <= MAXW * 1.05 and (best is None or d < best[0]): best = (d, k)
    k = best[1] if best else len(words) // 2
    return [words[:k], words[k:]]

_cache = {}
def text_layer(m):
    key = m['mana']
    if key in _cache: return _cache[key]
    up = m.get('yukari')
    lines = _lines(m['mana'])
    pad = 60                                                 # gölge payı
    lh = int(SIZE * 1.08)
    img = Image.new('L', (W, lh * len(lines) + 2 * pad), 0)
    d = ImageDraw.Draw(img)
    sp = _font.getlength(' ')
    for li, ws in enumerate(lines):
        total = sum(_font.getlength(w) for w in ws) + sp * (len(ws) - 1)
        x = (W - total) / 2
        y = pad + li * lh
        for w in ws:
            raised = (up == 'ALL') or (isinstance(up, list) and w in up)
            dy = -RAISE * SIZE if raised else 0
            d.text((x, y + dy), w, font=_font, fill=255)
            x += _font.getlength(w) + sp
    a = np.asarray(img, np.float32) / 255.0
    # alt satır yerinde kalır, yukarı büyür: alt satırın ortası Y_BASE
    bottom_center = pad + (len(lines) - 1) * lh + SIZE * 0.62
    top = int(round(Y_BASE - bottom_center))
    _cache[key] = (a, koyu_katman(a), top)
    return _cache[key]

def alpha_at(m, t):
    if t < m['a0'] or t > m['b1']: return 0.0
    if t < m['a1']:
        x = (t - m['a0']) / (m['a1'] - m['a0']); return 1 - (1 - x) ** 2      # yumuşak ama erken: kelimenin ilk sesinde okunur
    if t > m['b0']:
        x = (m['b1'] - t) / (m['b1'] - m['b0']); return x * x * (3 - 2 * x)
    return 1.0

def overlay(rgb, t):
    """rgb: HxWx3 uint8 numpy; t: video saniyesi. Aynı anda en çok bir mana."""
    for m in MANALAR:
        a = alpha_at(m, t)
        if a <= 0: continue
        txt, koyu, top = text_layer(m)
        h = txt.shape[0]
        y0, y1 = max(0, top), min(H, top + h)
        sl = slice(y0 - top, y1 - top)
        reg = rgb[y0:y1].astype(np.float32); sh, ta = koyu[sl][..., None], txt[sl][..., None]
        tam = (reg * (1 - sh) + KOYU * sh) * (1 - ta) + np.array(IVORY, np.float32) * ta      # bitmiş yazı tek katman olarak belirir ve çekilir
        rgb[y0:y1] = np.clip(reg * (1 - a) + tam * a, 0, 255).astype(np.uint8)
    return rgb

def active(t):
    return [m['mana'] for m in MANALAR if alpha_at(m, t) > 0]
