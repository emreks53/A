# yazi.py — kelime manaları ve künye: kutusuz, çizgisiz, fildişi Cormorant Garamond italik, iki katmanlı yumuşak gölge.
# mana_katmani() -> fn(F, t): F (H, W, 3) float 0..1 tonemap sonrası kare.
import json, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT_IT = 'fonts/CG-Italic-500.ttf'
FONT_UP = 'fonts/CG-600.ttf'
SIZE = 80
MAXW = 700
CY = 1210                      # tek satırın görsel merkezi
IVORY = np.array([0.965, 0.937, 0.874], np.float32)
SHADOW = np.array([0.015, 0.012, 0.02], np.float32)
PAD = 70

def _typo(s):
    return s.replace("'", '’')

def _ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def _ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3

def _render_lines(lines, font, size, raised, line_h, align_bottom_y, cx=W / 2):
    """lines: [[(word, raised?)...], ...]; döner: (alpha float32 full-res kırpım, x0, y0)"""
    sp = font.getlength(' ')
    widths = [sum(font.getlength(w) for w, _ in ln) + sp * (len(ln) - 1) for ln in lines]
    asc, desc = font.getmetrics()
    n = len(lines)
    # alt satırın taban çizgisi sabit; satırlar yukarı büyür
    base_bottom = align_bottom_y
    top = int(base_bottom - (n - 1) * line_h - asc - PAD)
    bot = int(base_bottom + desc + PAD)
    left = int(cx - max(widths) / 2 - PAD); right = int(cx + max(widths) / 2 + PAD)
    img = Image.new('L', (right - left, bot - top), 0)
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        by = base_bottom - (n - 1 - i) * line_h
        x = cx - widths[i] / 2
        for w, up in ln:
            dy = -raised * size if up else 0.0
            d.text((x - left, by - top + dy), w, font=font, fill=255, anchor='ls', features=['lnum', 'kern', 'liga'])
            x += font.getlength(w) + sp
    return np.asarray(img, np.float32) / 255.0, left, top

def _split(words, font, maxw):
    sp = font.getlength(' ')
    L = lambda ws: sum(font.getlength(w) for w, _ in ws) + sp * (len(ws) - 1)
    if L(words) <= maxw or len(words) == 1:
        return [words]
    best = None
    for k in range(1, len(words)):
        a, b = words[:k], words[k:]
        score = (max(L(a), L(b)), L(a) > L(b))      # en dar; eşitlikte üst satır kısa
        if best is None or score < best[0]:
            best = (score, [a, b])
    return best[1]

class _Metin:
    def __init__(self, A, x0, y0, golge=1.0):
        self.A = A; self.x0 = x0; self.y0 = y0
        self.S1 = cv2.GaussianBlur(np.pad(A, 0), (0, 0), 2.2)
        self.S1 = np.roll(self.S1, 2, axis=0) * 0.8
        self.S2 = cv2.GaussianBlur(A, (0, 0), 16.0) * 0.68
        self.S2 = np.clip(self.S2 * 1.6 * golge, 0, 0.68 * golge)

    def draw(self, F, alpha, dy=0.0):
        if alpha <= 0.002: return F
        h, w = self.A.shape
        y0, x0 = self.y0, self.x0
        A = self.A
        if abs(dy) > 0.01:
            M = np.float32([[1, 0, 0], [0, 1, dy]])
            A = cv2.warpAffine(A, M, (w, h), flags=cv2.INTER_LINEAR)
            S1 = cv2.warpAffine(self.S1, M, (w, h), flags=cv2.INTER_LINEAR)
        else:
            S1 = self.S1
        ys0, ys1 = max(0, y0), min(H, y0 + h); xs0, xs1 = max(0, x0), min(W, x0 + w)
        sub = F[ys0:ys1, xs0:xs1]
        cA = A[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0, None] * alpha
        c1 = S1[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0, None] * alpha
        c2 = self.S2[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0, None] * alpha
        sub = sub * (1 - c2) + SHADOW * c2
        sub = sub * (1 - c1) + SHADOW * c1
        sub = sub * (1 - cA) + IVORY * cA
        F[ys0:ys1, xs0:xs1] = sub
        return F

def mana_metni(text, yukari=(), size=SIZE, maxw=MAXW, cy=CY):
    font = ImageFont.truetype(FONT_IT, size, layout_engine=ImageFont.Layout.RAQM)
    up = set(_typo(u) for u in yukari)
    words = [(w, w in up) for w in _typo(text).split()]
    lines = _split(words, font, maxw)
    line_h = size * 1.1
    asc, desc = font.getmetrics()
    base = cy + size * 0.22                     # x-yüksekliği merkezi ≈ cy
    A, x0, y0 = _render_lines(lines, font, size, 0.165, line_h, base)
    return _Metin(A, x0, y0), lines

def mana_katmani(path='manalar.json'):
    M = json.load(open(path, encoding='utf-8'))
    items = []
    for m in M:
        mt, _ = mana_metni(m['t'], m.get('yukari', []))
        items.append((m, mt))

    def fn(F, t):
        for m, mt in items:
            if t < m['in0'] or t > m['out1']: continue
            if t < m['in1']:
                u = (t - m['in0']) / max(1e-3, m['in1'] - m['in0'])
                a = _ease_out(u); dy = 7.0 * (1 - _ease_out(u))   # girişte (u≈0,45) ~%84 opak: kelime duyulduğunda okunur
            elif t > m['out0']:
                a = 1 - _ease((t - m['out0']) / max(1e-3, m['out1'] - m['out0'])); dy = 0.0
            else:
                a, dy = 1.0, 0.0
            F = mt.draw(F, a, dy)
        return F
    return fn

# ------------------------------------------------------------------ künye
KUNYE = ['Risale-i Nur', 'Sözler', 'On Yedinci Söz', '217. Sayfa']

def kunye_katmani(t0, y_top=1000, gap=0.5, dur=0.7, sizes=(88, 64, 64, 64)):
    """Satırlar t0, t0+gap, ... sırayla, yumuşakça belirir. İlk satır en büyük (dik), diğerleri italik."""
    items = []
    y = y_top
    for i, (s, sz) in enumerate(zip(KUNYE, sizes)):
        font = ImageFont.truetype(FONT_UP if i == 0 else FONT_IT, sz, layout_engine=ImageFont.Layout.RAQM)
        y += sz * (1.0 if i == 0 else 1.18)
        A, x0, y0 = _render_lines([[(_typo(s), False)]], font, sz, 0, sz, y)
        items.append((t0 + i * gap, _Metin(A, x0, y0, golge=1.18)))
        if i == 0: y += 14

    def fn(F, t):
        for ts, mt in items:
            if t < ts: continue
            u = (t - ts) / dur
            F = mt.draw(F, _ease(u), 6.0 * (1 - _ease_out(u)))
        return F
    return fn

if __name__ == '__main__':
    # sınama: her manayı koyu-orta zemine bas
    M = json.load(open('manalar.json', encoding='utf-8'))
    tiles = []
    for m in M:
        F = np.full((H, W, 3), (0.16, 0.17, 0.2), np.float32)
        mt, lines = mana_metni(m['t'], m.get('yukari', []))
        F = mt.draw(F, 1.0)
        tiles.append((F[1000:1330] * 255).astype(np.uint8))
        print(m['t'], '->', [' '.join(w for w, _ in ln) for ln in lines])
    sheet = np.vstack(tiles)
    cv2.imwrite('kareler/manalar_sinama.png', cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))
    F = np.full((H, W, 3), (0.16, 0.17, 0.2), np.float32)
    F = kunye_katmani(0)(F, 5)
    cv2.imwrite('kareler/kunye_sinama.png', cv2.cvtColor((F * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
