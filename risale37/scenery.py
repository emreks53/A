# Ortak sahne öğeleri (S-033 Taneli Gradyan). Hepsi PIL RGBA döndürür; ışık sağ üstten.
# Bütün planlar bu öğeleri kullanır ki video tek bir dünya gibi görünsün.
import math, numpy as np
from lib import *

# ---------------- GÖK ----------------
def sky_img(w, h, base='sky', top='indigo', horizon='peach', hy=0.85, top_frac=0.36, sun=None, halo=380,
            horizon_frac=0.18, seed=20, top2=None):
    """base düz renk; tepeye doğru 'top' tanesi sıklaşır (üst %top_frac), ufka doğru 'horizon' tanesi,
    güneşin çevresinde krem tane halesi. hy: ufuk çizgisi (oran)."""
    yy = np.arange(h, dtype=np.float32)[:, None] / h * np.ones((1, w), np.float32)
    A = np.ones((h, w), np.float32)
    out = np.empty((h, w, 3), np.float32); out[:] = C[base]
    # tepe: üst kenarda neredeyse dolu, ortada sakin
    d_top = smooth(0, 1, (top_frac - yy) / top_frac) ** 2.2
    m = noise(h, w, seed) < d_top; out[m] = C[top]
    if top2 is not None:
        d2 = smooth(0, 1, (top_frac * 0.5 - yy) / (top_frac * 0.5)) ** 1.4
        m = noise(h, w, seed + 1) < d2; out[m] = C[top2]
    # ufuk parıltısı: dar bant
    d_h = smooth(0, 1, 1 - np.abs(yy - hy) / horizon_frac) ** 1.8
    m = noise(h, w, seed + 2) < d_h * 0.92; out[m] = C[horizon]
    if sun is not None:
        sx, sy = sun
        xx = np.arange(w, dtype=np.float32)[None, :]
        r = np.sqrt((xx - sx) ** 2 + (yy * h - sy) ** 2)
        d_s = smooth(0, 1, 1 - r / halo) ** 1.5
        m = noise(h, w, seed + 3) < d_s * 0.85; out[m] = C['cream']
    out = cv2.GaussianBlur(out, (0, 0), 0.45)
    return rgba_img(np.dstack([out, A]))

def sun_img(r, base='mustard', sh='coral', hi='cream', seed=21):
    s = Sheet(int(2 * r + 8), int(2 * r + 8))
    c = r + 4
    s.shape(ellipse(c, c, r, r), base, sh=sh, hi=hi, seed=seed, tk=dict(r=r * 0.5), sh_rng=(0.45, 1.0), hi_amt=0.7)
    return s.img()

def moon_img(r, seed=22):
    s = Sheet(int(2 * r + 8), int(2 * r + 8)); c = r + 4
    s.shape(ellipse(c, c, r, r), 'cream', sh='lav', hi='ivory', seed=seed, tk=dict(r=r * 0.5), sh_rng=(0.4, 1.0))
    return s.img()

def cloud_img(w, h, seed=0, base='cream', sh='peach', sh2=None, lobes=5):
    """yassı tabanlı, kubbeli bulut; alt kısmında taneli gölge"""
    rng = np.random.default_rng(seed)
    s = Sheet(w, h)
    fs = []
    base_y = h * 0.78
    xs = np.linspace(w * 0.18, w * 0.82, lobes)
    for i, x in enumerate(xs):
        rr = h * (0.28 + 0.22 * math.sin(math.pi * (i + 0.5) / lobes)) * (0.85 + 0.3 * rng.random())
        fs.append(ellipse(x, base_y - rr * 0.55, rr * 1.05, rr))
    fs.append(poly([(w * 0.08, base_y), (w * 0.92, base_y), (w * 0.92, base_y - h * 0.12), (w * 0.08, base_y - h * 0.12)]))
    fs.append(ellipse(w * 0.09, base_y - h * 0.08, h * 0.1, h * 0.08)); fs.append(ellipse(w * 0.91, base_y - h * 0.08, h * 0.1, h * 0.08))
    def clipbot(d, sc):
        for f in fs: f(d, sc)
    A = mask_from(clipbot, h, w)
    A[int(base_y) + 1:] = 0
    yy = np.arange(h, dtype=np.float32)[:, None] * np.ones((1, w))
    t = np.clip(1 - (yy - h * 0.35) / (base_y - h * 0.35), 0, 1)
    lay = grain_paint(A, base, t=t, sh=sh, sh2=sh2, sh_rng=(0.45, 1.0), seed=seed + 30)
    return rgba_img(lay)

# ---------------- ARAZİ ----------------
def ridge(w, y0, amps, seed=0):
    rng = np.random.default_rng(seed)
    ph = rng.random(len(amps)) * 6.28
    xs = np.arange(0, w + 1, 6, dtype=np.float32)
    ys = np.full_like(xs, y0)
    for i, (a, wl) in enumerate(amps):
        ys += a * np.sin(xs / wl * 2 * np.pi + ph[i])
    return list(zip(xs, ys))

def hill_img(w, h, top_pts, base, sh, sh2=None, hi=None, seed=0, light_from='right', sh_rng=(0.2, 0.95), shade_depth=None, hi_amt=0.35):
    """top_pts: üst kenar noktaları (x,y). Ton: üst kenar aydınlık, aşağı ve sola koyulaşır."""
    pts = list(top_pts) + [(w, h), (0, h)]
    s = Sheet(w, h)
    sd = shade_depth or h * 0.8
    def tone(A, x0, y0):
        hh, ww = A.shape
        ys = np.arange(hh, dtype=np.float32)[:, None] + y0
        xs = np.arange(ww, dtype=np.float32)[None, :] + x0
        top = np.interp(xs[0], [p[0] for p in top_pts], [p[1] for p in top_pts])[None, :]
        depth = np.clip((ys - top) / sd, 0, 1)
        lr = (xs / w) if light_from == 'right' else (1 - xs / w)
        return np.clip(1 - depth * 0.85 - (1 - lr) * 0.25 + 0.1, 0, 1)
    s.shape(poly(pts), base, tone=tone, sh=sh, sh2=sh2, hi=hi, seed=seed, sh_rng=sh_rng, hi_rng=(0.93, 1.0), hi_amt=hi_amt)
    return s.img()

def field_img(w, h, top_pts, base, sh, stripes=None, seed=0):
    """ekili tarla: düz biçim + yatay taneli sıra şeritleri"""
    pts = list(top_pts) + [(w, h), (0, h)]
    s = Sheet(w, h)
    def tone(A, x0, y0):
        hh, ww = A.shape
        ys = np.arange(hh, dtype=np.float32)[:, None] + y0
        st = 0.5 + 0.5 * np.sin(ys / (stripes or 14) * 2 * np.pi)
        return np.clip(0.55 + 0.45 * st, 0, 1) * np.ones((1, ww))
    s.shape(poly(pts), base, tone=tone, sh=sh, seed=seed, sh_rng=(0.3, 0.6), soft=0.6)
    return s.img()

# ---------------- AĞAÇ ----------------
def tree_img(w, h, seed=0, canopy='emerald', sh='petrol', hi='mustard', trunk='wood', trunk_sh='wood2',
             lobes=7, crown=0.62, trunk_w=0.09, fruit=None, n_fruit=0):
    """yuvarlak taçlı meyve ağacı. Dönüş: (img, meta) meta['root']=(x,y) gövde dibi, meta['fruits']=[(x,y),...]
    taç yalnız gövdenin üst kısmını örter. Meyveler ayrı katman olarak eklenmek üzere konum listesi döner."""
    rng = np.random.default_rng(seed)
    s = Sheet(w, h)
    cx = w / 2; root_y = h - 6
    cy = h * (1 - crown) * 0.95 + h * 0.02
    R = min(w * 0.46, h * crown * 0.5)
    tw = w * trunk_w
    # gövde + iki dal
    tr = path([((cx - tw, root_y), (cx - tw * 0.6, root_y - h * 0.2), (cx - tw * 0.55, cy + R * 0.4), (cx - tw * 0.4, cy + R * 0.1)),
               ((cx - tw * 0.4, cy + R * 0.1), (cx, cy), (cx + tw * 0.2, cy), (cx + tw * 0.45, cy + R * 0.1)),
               ((cx + tw * 0.45, cy + R * 0.1), (cx + tw * 0.6, cy + R * 0.4), (cx + tw * 0.7, root_y - h * 0.2), (cx + tw * 1.1, root_y))])
    s.shape(poly(tr), trunk, tone=lambda A, x0, y0: np.clip(tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 1.1 - 0.05, 0, 1), sh=trunk_sh, seed=seed + 1, sh_rng=(0.35, 0.9))
    s.shape(poly([(cx - tw * 0.2, cy + R * 0.45), (cx - R * 0.55, cy + R * 0.05), (cx - R * 0.5, cy - R * 0.02), (cx - tw * 0.1, cy + R * 0.32)]), trunk, tone=None, sh=trunk_sh, seed=seed + 2)
    s.shape(poly([(cx + tw * 0.2, cy + R * 0.4), (cx + R * 0.5, cy), (cx + R * 0.45, cy - R * 0.06), (cx + tw * 0.1, cy + R * 0.28)]), trunk, tone=None, sh=trunk_sh, seed=seed + 3)
    # taç: üst üste binen loblar; arkadakiler koyu, öndekiler açık
    blobs = []
    for i in range(lobes):
        a = rng.random() * 2 * math.pi; rr = R * (0.35 + 0.35 * rng.random())
        bx = cx + math.cos(a) * R * 0.45 * rng.random(); by = cy + math.sin(a) * R * 0.32 * rng.random() - R * 0.05
        blobs.append((bx, by, rr))
    blobs.sort(key=lambda b: b[1])
    whole = mask_from(many(*[ellipse(bx, by, rr, rr * 0.92) for bx, by, rr in blobs], ellipse(cx, cy, R * 0.8, R * 0.62)), h, w)
    t_whole = tone_auto(whole, r=R * 0.45, vert=0.25)
    for j, (bx, by, rr) in enumerate([(cx, cy, R * 0.8)] + blobs):
        f = ellipse(bx, by, rr, rr * (0.78 if j == 0 else 0.92))
        loc = tone_auto(mask_from(f, h, w), r=rr * 0.4)
        s.shape(f, canopy, tone=(lambda A, x0, y0, loc=loc: np.clip(0.55 * t_whole + 0.45 * loc, 0, 1)), sh=sh, hi=hi,
                sh_rng=(0.3, 0.85), seed=seed + 10 + j, hi_amt=0.5)
    fruits = []
    if n_fruit:
        tries = 0
        while len(fruits) < n_fruit and tries < 4000:
            tries += 1
            fx = cx + (rng.random() * 2 - 1) * R * 0.9; fy = cy + (rng.random() * 2 - 1) * R * 0.62
            xi, yi = int(fx), int(fy)
            if 0 <= xi < w and 0 <= yi < h and whole[yi, xi] > 0.9 and all((fx - a) ** 2 + (fy - b) ** 2 > (R * 0.17) ** 2 for a, b in fruits):
                fruits.append((float(fx), float(fy)))
    return s.img(), dict(root=(cx, root_y), fruits=fruits, crown=(cx, cy, R))

def fruit_img(r, base='coral', sh='plum', hi='cream', seed=40, leaf=True, stem=True):
    w = int(r * 2.6 + 8); h = int(r * 2.8 + 8)
    s = Sheet(w, h); cx, cy = w / 2, h - r - 4
    s.shape(ellipse(cx, cy, r, r * 0.95), base, sh=sh, hi=hi, seed=seed, tk=dict(r=r * 0.55), sh_rng=(0.35, 1.0), hi_amt=0.8)
    if stem:
        s.shape(poly([(cx - 1.2, cy - r * 0.8), (cx + 1.2, cy - r * 0.8), (cx + 2, cy - r * 1.35), (cx - 0.2, cy - r * 1.35)]), 'wood2', tone=None)
    if leaf:
        s.shape(poly(path([((cx + 1, cy - r * 1.2), (cx + r * 0.5, cy - r * 1.7), (cx + r * 1.1, cy - r * 1.5), (cx + r * 1.2, cy - r * 1.3)),
                           ((cx + r * 1.2, cy - r * 1.3), (cx + r * 0.8, cy - r * 1.0), (cx + r * 0.3, cy - r * 1.05), (cx + 1, cy - r * 1.2))])),
                'emerald', sh='petrol', seed=seed + 1, tk=dict(r=3))
    return s.img()

# ---------------- OT / ÇİÇEK ----------------
def grass_img(w, h, n=7, seed=0, base='emerald', sh='petrol', hi='mustard'):
    """dipten çıkan ot öbeği; anchor (w/2, h) — dipten salınır"""
    rng = np.random.default_rng(seed)
    s = Sheet(w, h)
    for i in range(n):
        bx = w / 2 + (rng.random() - 0.5) * w * 0.35
        lean = (rng.random() - 0.5) * w * 0.9
        bh = h * (0.55 + 0.45 * rng.random()); bw = w * (0.05 + 0.04 * rng.random())
        tip = (bx + lean, h - bh)
        pts = path([((bx - bw, h), (bx - bw * 0.6, h - bh * 0.5), (tip[0] - lean * 0.2, tip[1] + bh * 0.2), tip),
                    (tip, (tip[0] - lean * 0.1, tip[1] + bh * 0.3), (bx + bw * 0.6, h - bh * 0.45), (bx + bw, h))])
        s.shape(poly(pts), base if i % 3 else 'teal', tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (0, 0), (0, A.shape[0])),
                sh=sh, hi=hi, seed=seed + i, sh_rng=(0.35, 0.95), hi_rng=(0.9, 1.0), hi_amt=0.4)
    return s.img()

def flower_img(r, petals=5, base='cream', sh='peach', center='mustard', csh='coral', seed=0, stem_h=0, leaf=True):
    """taç yapraklı çiçek; stem_h>0 ise sapı ile (anchor alt orta)"""
    w = int(r * 2.6 + 8); h = int(r * 2.6 + 8 + stem_h)
    s = Sheet(w, h); cx, cy = w / 2, r * 1.3 + 4
    if stem_h:
        s.shape(poly([(cx - 2, cy), (cx + 2, cy), (cx + 3, h), (cx - 3, h)]), 'emerald', tone=None, sh='petrol', seed=seed + 5)
        if leaf:
            s.shape(poly(path([((cx, h - stem_h * 0.45), (cx + r * 0.6, h - stem_h * 0.7), (cx + r * 1.2, h - stem_h * 0.65), (cx + r * 1.3, h - stem_h * 0.6)),
                               ((cx + r * 1.3, h - stem_h * 0.6), (cx + r * 0.9, h - stem_h * 0.4), (cx + r * 0.4, h - stem_h * 0.38), (cx, h - stem_h * 0.45))])),
                    'emerald', sh='petrol', seed=seed + 6, tk=dict(r=4))
    for i in range(petals):
        a = i / petals * 2 * math.pi - math.pi / 2
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        s.shape(ellipse(px, py, r * 0.52, r * 0.52), base, sh=sh, seed=seed + i, tk=dict(r=r * 0.3), sh_rng=(0.4, 1.0))
    s.shape(ellipse(cx, cy, r * 0.3, r * 0.3), center, sh=csh, seed=seed + 9, tk=dict(r=r * 0.2), sh_rng=(0.2, 0.8))
    return s.img()

# ---------------- KUŞ ----------------
def bird_img(span=60, base='deep', up=True):
    """sade kuş silueti (yandan, kanat yukarı/aşağı). anchor orta."""
    w, h = int(span * 1.2), int(span * 0.9)
    s = Sheet(w, h); cx, cy = w / 2, h / 2
    s.shape(ellipse(cx, cy + 2, span * 0.18, span * 0.08), base, tone=None)
    s.shape(ellipse(cx + span * 0.17, cy - 1, span * 0.07, span * 0.06), base, tone=None)
    s.shape(poly([(cx + span * 0.23, cy - 2), (cx + span * 0.31, cy + 1), (cx + span * 0.23, cy + 3)]), 'mustard', tone=None)
    s.shape(poly([(cx - span * 0.16, cy + 2), (cx - span * 0.32, cy - 4), (cx - span * 0.3, cy + 8)]), base, tone=None)
    if up:
        wing = path([((cx - span * 0.05, cy), (cx - span * 0.2, cy - span * 0.2), (cx - span * 0.3, cy - span * 0.36), (cx - span * 0.38, cy - span * 0.4)),
                     ((cx - span * 0.38, cy - span * 0.4), (cx - span * 0.1, cy - span * 0.3), (cx + span * 0.05, cy - span * 0.1), (cx + span * 0.08, cy))])
    else:
        wing = path([((cx - span * 0.05, cy), (cx - span * 0.2, cy + span * 0.12), (cx - span * 0.3, cy + span * 0.3), (cx - span * 0.36, cy + span * 0.36)),
                     ((cx - span * 0.36, cy + span * 0.36), (cx - span * 0.08, cy + span * 0.24), (cx + span * 0.05, cy + span * 0.08), (cx + span * 0.08, cy))])
    s.shape(poly(wing), base, tone=None)
    return s.img()

# ---------------- SECCADE / SOFRA / NESNELER ----------------
def seccade_img(w=300, h=70, base='coral', border='cream', seed=50):
    """yerde yatan seccade, yandan-üstten (paralelkenar). Desen: sade kenar şeridi ve basit kemer, yazı yok."""
    s = Sheet(w + 20, h + 10)
    sk = w * 0.12
    quad = [(10 + sk, 4), (10 + w, 4), (10 + w - sk, h), (10, h)]
    s.shape(poly(quad), base, tone=lambda A, x0, y0: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, A.shape[0])), sh='plum', seed=seed, sh_rng=(0.55, 1.0))
    def inset(k):
        return [(10 + sk + k * 1.1, 4 + k * 0.6), (10 + w - k * 1.1, 4 + k * 0.6), (10 + w - sk - k * 1.1, h - k * 0.6), (10 + k * 1.1, h - k * 0.6)]
    A1 = mask_from(poly(inset(6)), h + 10, w + 20) - mask_from(poly(inset(10)), h + 10, w + 20)
    over(s.a, grain_paint(np.clip(A1, 0, 1), border, t=np.ones_like(A1), seed=seed + 1), 0, 0)
    # kemer (mihrab) basit biçim — sağ uçta (ön yön sağa)
    s.shape(poly([(10 + w * 0.82, h * 0.82), (10 + w * 0.9, h * 0.25), (10 + w * 0.95, h * 0.25), (10 + w * 0.9, h * 0.82)]), 'mustard', tone=None)
    return s.img()

def shadow_img(rx, ry, color='deep', dens=0.55, seed=60):
    """temas gölgesi: taneli elips"""
    w, h = int(rx * 2 + 8), int(ry * 2 + 8)
    t = tone_rad(h, w, (w / 2, h / 2), 0, rx)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = np.clip(1 - (((xx - w / 2) / rx) ** 2 + ((yy - h / 2) / ry) ** 2), 0, 1) ** 0.6
    m = noise(h, w, seed) < A * dens
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = C[color]; out[..., 3] = m.astype(np.float32)
    out[..., 3] = cv2.GaussianBlur(out[..., 3], (0, 0), 0.45)
    return rgba_img(out)
