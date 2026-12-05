# -*- coding: utf-8 -*-
"""S13: Kaynak — kullanıcının verdiği fotoğraf gerçekliğindeki görsel (eller Sözler'i ve Kur'an-ı Kerim'i tutuyor,
arkada Akdeniz koyu). Tek kareden gerçek çekim hissi: derinlik haritasıyla yavaş ileri itiş ve paralaks, kitapları
tutan ellerde hafif doğal oynama, denizde ince dalgalanma, bitkilerde hafif rüzgâr, kare kare değişen gren.
Künye açık gökyüzünde: Risale-i Nur · Sözler · Yirminci Söz · 285. Sayfa."""
import math, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, features
from wc import srgb2lin, ease, ramp, sstep

PHOTO = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(HERE, '..', 'kapanis2')
FONTS = os.path.join(HERE, '..', 'fonts')
T0 = 36.1
W, H = 1080, 1920
FPS = 30
INK = (24, 38, 68)          # derin lacivert
TEXT_CX = 600               # künye ortası (ekran x): çam dallarıyla sağdaki tepe arasındaki açık gök


def _font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size,
                              layout_engine=ImageFont.Layout.RAQM if features.check('raqm') else None)


def _text_sprite(text, font, size, spacing=0.0):
    f = _font(font, size)
    asc, desc = f.getmetrics()
    if spacing:
        widths = [f.getlength(c) for c in text]
        total = sum(widths) + spacing * size * (len(text) - 1)
        w, h = int(total + 80), int(asc + desc + 80)
        im = Image.new('L', (w, h), 0)
        d = ImageDraw.Draw(im)
        x = 40
        for c, cw in zip(text, widths):
            d.text((x, 40), c, font=f, fill=255)
            x += cw + spacing * size
    else:
        l, t, r, b = f.getbbox(text)
        w, h = r - l + 80, b - t + 80
        im = Image.new('L', (w, h), 0)
        ImageDraw.Draw(im).text((40 - l, 40 - t), text, font=f, fill=255)
    m = np.asarray(im).astype(np.float32) / 255.0
    ys, xs = np.nonzero(m > 0.05)
    cy = (ys.min() + ys.max()) / 2 if len(ys) else h / 2
    return m, cy


LINES = [  # (metin, yazı tipi, boy, harf aralığı, merkez y, belirme)
    ('RİSALE-İ NUR', 'EBGaramond-SemiBold.ttf', 44, 0.2, 168, 36.78),
    ('Sözler', 'EBGaramond-SemiBold.ttf', 110, 0.0, 272, 37.08),
    ('Yirminci Söz', 'EBGaramond-MediumItalic.ttf', 64, 0.0, 376, 37.38),
    ('285. Sayfa', 'EBGaramond-SemiBold.ttf', 48, 0.1, 450, 37.68),
]
RULE_Y = 208


def load():
    A = {}
    src = os.path.join(SRC_DIR, 'src_x2.png')
    img = cv2.imread(src)[..., ::-1].astype(np.float32) / 255.0
    A['img'] = img
    h, w = img.shape[:2]
    d = np.load(os.path.join(SRC_DIR, 'depth.npy')).astype(np.float32)
    d = cv2.bilateralFilter(d, 9, 0.06, 5)
    A['disp'] = d
    hsv = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, sat, val = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    near = sstep(0.62, 0.8, d)
    # deniz: ufkun altındaki uzak mavi-turkuaz
    water = sstep(150, 175, hue) * sstep(245, 225, hue) * sstep(0.25, 0.4, sat) * sstep(930, 980, yy) * (1 - near)
    water *= sstep(0.55, 0.4, d)
    # bitki: yeşil, orta derinlik (çam ve zeytin dalları, otlar)
    veg = sstep(55, 75, hue) * sstep(160, 140, hue) * sstep(0.18, 0.3, sat) * (1 - near)
    veg = np.maximum(veg, (sstep(0.3, 0.45, d) * (1 - near) * sstep(1650, 1750, yy)) * 0.8)   # ön plandaki otlar ve çiçekler
    A['near'] = cv2.GaussianBlur(near, (0, 0), 2.0)
    A['water'] = cv2.GaussianBlur(water, (0, 0), 3.0)
    A['veg'] = cv2.GaussianBlur(veg, (0, 0), 2.5)
    A['lines'] = []
    for text, font, size, sp, y, t0 in LINES:
        m, cy = _text_sprite(text, font, size, sp)
        halo = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 10) * 1.3, 0, 1)
        A['lines'].append(dict(m=m, halo=halo, cy=cy, y=y, t0=t0))
    return A


def _noise1(t, seed, freqs=(0.31, 0.53, 0.87, 1.37)):
    """Pürüzsüz düşük frekanslı titreşim (−1..1 civarı)."""
    r = np.random.default_rng(seed)
    v = 0.0
    for k, f in enumerate(freqs):
        v += math.sin(2 * math.pi * f * t + r.uniform(0, 6.28)) / (1.6 ** k)
    return v / 1.9


def _camera_maps(A, t):
    img, disp = A['img'], A['disp']
    h, w = disp.shape
    tt = t - T0
    u = ease(min(1.0, max(0.0, tt / 7.0)), 'io')
    base = W / w
    z = 1.0 + 0.06 * u
    s = base * z
    cx = w / 2 + 6 * u
    cy = h / 2 + 22 * u          # kitaplara doğru çok hafif iniş
    # elde tutulan kamera: çok küçük, yavaş sarsıntı (kaynak pikseli)
    cam_x = 2.2 * _noise1(tt, 1)
    cam_y = 1.8 * _noise1(tt, 2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = (xx - W / 2) / s + cx + cam_x
    sy = (yy - H / 2) / s + cy + cam_y
    dd = cv2.remap(disp, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    k = dd - 0.35
    # dolly: yakın düzlem uzak düzleme göre daha çok büyür; hafif yanal yay
    dol = 0.045 * u
    lat = 7.0 * math.sin(math.pi * (u - 0.5))
    sx2 = sx - (sx - cx) * dol * k + lat * k
    sy2 = sy - (sy - cy) * dol * k
    # kitapları tutan eller: kamera ile aynı kişi ama eller ayrıca hafifçe oynar
    nw = cv2.remap(A['near'], sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    hx = 3.2 * _noise1(tt, 3, (0.21, 0.43, 0.71, 1.1))
    hy = 2.6 * _noise1(tt, 4, (0.19, 0.37, 0.66, 1.2)) - 1.2 * math.sin(2 * math.pi * 0.23 * tt)   # nefes
    rot = 0.0016 * _noise1(tt, 5, (0.17, 0.33, 0.6, 1.0))
    bx, by = w * 0.5, h * 0.8
    sx2 = sx2 - nw * (hx + rot * (sy - by))
    sy2 = sy2 - nw * (hy - rot * (sx - bx))
    # deniz: ince dalgalanma (uzakta küçük, yakında büyük)
    wm = cv2.remap(A['water'], sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if wm.max() > 0.01:
        amp = 0.35 + 1.1 * np.clip((sy - 930) / 1000, 0, 1)
        ph = 2 * math.pi * tt
        wx = (np.sin(sy * 0.11 + sx * 0.013 + ph * 0.9) * 0.6 + np.sin(sy * 0.047 - sx * 0.021 - ph * 0.55) * 0.4)
        wy = (np.sin(sx * 0.031 + sy * 0.07 - ph * 0.7) * 0.5 + np.sin(sx * 0.009 + ph * 0.4) * 0.3)
        sx2 = sx2 + wm * amp * wx
        sy2 = sy2 + wm * amp * wy * 0.6
    # bitki: hafif rüzgâr (geniş ölçekte yavaş dolaşan esinti)
    vm = cv2.remap(A['veg'], sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if vm.max() > 0.01:
        gust = 0.6 + 0.4 * math.sin(2 * math.pi * 0.13 * tt + 1.0)
        vx = np.sin(sx * 0.0045 + sy * 0.0021 - 2 * math.pi * 0.35 * tt) * 1.7 * gust
        vx += np.sin(sx * 0.019 + sy * 0.013 + 2 * math.pi * 0.9 * tt) * 0.45
        vy = np.sin(sx * 0.006 - sy * 0.003 - 2 * math.pi * 0.28 * tt) * 0.6 * gust
        sx2 = sx2 + vm * vx
        sy2 = sy2 + vm * vy
    return sx2.astype(np.float32), sy2.astype(np.float32)


def _photo(t, A):
    sx, sy = _camera_maps(A, t)
    out = cv2.remap(A['img'], sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    out = np.clip(out, 0, 1)
    # kare kare değişen ince film greni (gölgelerde biraz daha belirgin)
    rng = np.random.default_rng(int(round(t * FPS)) + 11)
    g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    lum = out.mean(axis=2, keepdims=True)
    out = out + g[..., None] * (0.006 + 0.01 * (1 - lum))
    return np.clip(out, 0, 1)


def draw_photo(t, A):
    img = _photo(t, A)
    ink = np.array(INK, np.float32) / 255.0
    halo_col = np.array([1.0, 1.0, 1.0], np.float32)
    for L in A['lines']:
        a = ease(ramp(t, L['t0'], L['t0'] + 0.55, 'lin'), 'o')
        if a <= 0:
            continue
        m, halo = L['m'], L['halo']
        sharp = ease(ramp(t, L['t0'], L['t0'] + 0.45, 'lin'), 'o')
        mm = cv2.GaussianBlur(m, (0, 0), 2.6) * (1 - sharp) + m * sharp
        h, w = m.shape
        x0 = int(TEXT_CX - w / 2)
        y0 = int(L['y'] - L['cy'] + (1 - a) * 16)
        ys0, ys1 = max(0, y0), min(H, y0 + h)
        xs0, xs1 = max(0, x0), min(W, x0 + w)
        sm = mm[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0][..., None] * a
        sh = halo[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0][..., None] * a * 0.55
        R = img[ys0:ys1, xs0:xs1]
        R[:] = R * (1 - sh) + halo_col[None, None, :] * sh
        R[:] = R * (1 - sm) + ink[None, None, :] * sm
    # ince lacivert çizgi (RİSALE-İ NUR altında), ortadan dışa çizilir
    g = ease(ramp(t, 36.98, 37.5, 'lin'), 'io')
    if g > 0:
        half = int(70 * g)
        y = RULE_Y
        R = img[y - 1:y + 1, TEXT_CX - half:TEXT_CX + half]
        R[:] = R * 0.3 + ink * 0.7
    return srgb2lin(np.clip(img, 0, 1))
