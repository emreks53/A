# kagit.py — ortak kâğıt kesim dağarcığı (bütün sahnelerde aynı el)
import math, numpy as np, skia
from motor import P, circle, oval, rect, union, op, xform, stroke_path, ridge, hexc

def wob(pts, amp=0.8, seed=0):
    rng = np.random.default_rng(seed)
    return [(x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)) for x, y in pts]

def blob(cx, cy, rx, ry, n=9, irr=0.12, seed=0, rot=0.0):
    rng = np.random.default_rng(seed); pts = []
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        k = 1 + rng.uniform(-irr, irr)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return P(pts, tension=1.05)

def leaf(cx, cy, L, w, ang):
    """Badem biçimli yaprak (merkez cx,cy, uzunluk L, en w, açı derece)."""
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    pts = [(-L / 2, 0), (-L * 0.15, -w / 2), (L * 0.25, -w * 0.42), (L / 2, 0), (L * 0.25, w * 0.42), (-L * 0.15, w / 2)]
    return P([(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts], tension=1.1)

def agac(lay, cx, by, h, w, c1, c2, seed=0, trunk='#4E4A40', slits=0.55, slit_col='#FFE6B8', lobes=7, leafcuts=True):
    """Yuvarlak taçlı ağaç: gövde + dallar, üst üste binen taç öbekleri (aynı grup çarpılır), yaprak oymaları."""
    rng = np.random.default_rng(seed)
    th = h * 0.42; tw = w * 0.075
    ccx, ccy = cx, by - h + w * 0.48
    trunk_p = P([(cx - tw, by), (cx - tw * 0.55, by - th * 0.6), (cx - tw * 0.4, by - th), (cx + tw * 0.4, by - th),
                 (cx + tw * 0.6, by - th * 0.6), (cx + tw * 1.05, by)], smooth=True, tension=0.6)
    br = union(stroke_path(P([(cx, by - th * 0.7), (cx - w * 0.16, by - th * 1.15)], closed=False), tw * 0.7),
               stroke_path(P([(cx, by - th * 0.85), (cx + w * 0.14, by - th * 1.25)], closed=False), tw * 0.6))
    lay.paper(union(trunk_p, br), trunk)
    lob = []
    for i in range(lobes):
        a = -math.pi / 2 + (i - (lobes - 1) / 2) * (math.pi * 1.25 / max(1, lobes - 1))
        rr = w * rng.uniform(0.22, 0.3)
        x = ccx + math.cos(a) * w * 0.27; y = ccy + math.sin(a) * w * 0.22 + w * 0.06
        lob.append(blob(x, y, rr * 1.05, rr * 0.92, n=8, irr=0.08, seed=seed * 31 + i))
    lob.append(blob(ccx, ccy + w * 0.08, w * 0.42, w * 0.36, n=10, irr=0.06, seed=seed + 99))
    crown = union(*lob)
    lay.paper(crown, c1)
    # iç öbekler (ikinci kat kâğıt: daha tok)
    for i in range(3):
        x = ccx + rng.uniform(-w * 0.2, w * 0.2); y = ccy + w * rng.uniform(0.0, 0.18)
        lay.paper(op(blob(x, y, w * 0.2, w * 0.16, n=8, irr=0.1, seed=seed * 7 + i), crown, 'inter'), c2, mode='mul')
    # yaprak oymaları: taç kenarına yakın yaylar boyunca küçük yapraklar (ışık sızar)
    if slits > 0:
        for i in range(int(18 * (w / 160) + 8)):
            a = rng.uniform(0, 2 * math.pi); rd = rng.uniform(0.35, 0.8)
            x = ccx + math.cos(a) * w * 0.38 * rd; y = ccy + w * 0.06 + math.sin(a) * w * 0.3 * rd
            lay.hole(leaf(x, y, w * 0.07, w * 0.026, math.degrees(a) + rng.uniform(-30, 30)), strength=slits, color=slit_col)
    if leafcuts:
        for i in range(int(10 * (w / 160) + 4)):
            a = rng.uniform(math.pi * 0.95, math.pi * 2.05)
            x = ccx + math.cos(a) * w * 0.47; y = ccy + w * 0.06 + math.sin(a) * w * 0.4
            lay.cut(leaf(x, y, w * 0.06, w * 0.022, math.degrees(a) + 90 + rng.uniform(-20, 20)))
    return crown

def servi(lay, cx, by, h, w, c1, c2=None, seed=0, slits=0.5, slit_col='#FFE6B8'):
    """Servi: uzun alev biçimi, üst üste iki kat, dikey ince yarıklar."""
    rng = np.random.default_rng(seed)
    pts = [(cx, by - h), (cx + w * 0.22, by - h * 0.82), (cx + w * 0.42, by - h * 0.55), (cx + w * 0.5, by - h * 0.28),
           (cx + w * 0.36, by - h * 0.04), (cx + w * 0.06, by), (cx - w * 0.06, by), (cx - w * 0.38, by - h * 0.05),
           (cx - w * 0.5, by - h * 0.3), (cx - w * 0.4, by - h * 0.58), (cx - w * 0.2, by - h * 0.84)]
    body = P(wob(pts, w * 0.02, seed), tension=1.0)
    lay.paper(body, c1)
    if c2:
        inner = P([(cx + w * 0.06, by - h * 0.78), (cx + w * 0.3, by - h * 0.5), (cx + w * 0.34, by - h * 0.2),
                   (cx + w * 0.1, by - h * 0.06), (cx - w * 0.04, by - h * 0.3)], tension=1.0)
        lay.paper(inner, c2, mode='mul')
    if slits > 0:
        for i in range(5):
            x = cx + (i - 2) * w * 0.14 + rng.uniform(-3, 3)
            y0 = by - h * rng.uniform(0.55, 0.78); y1 = by - h * rng.uniform(0.12, 0.3)
            lay.hole(stroke_path(P([(x, y0), (x + rng.uniform(-4, 4), (y0 + y1) / 2), (x, y1)], closed=False), 1.3),
                     strength=slits, color=slit_col)
    return body

def ot(lay, x, by, h, n, col, seed=0, spread=None, mode='over'):
    rng = np.random.default_rng(seed); spread = spread or h * 0.35
    out = skia.Path()
    for i in range(n):
        bx = x + rng.uniform(-spread, spread); hh = h * rng.uniform(0.55, 1.0); lean = rng.uniform(-0.45, 0.45) * hh
        bw = max(2.0, hh * 0.045)
        bl = P([(bx - bw, by + 2), (bx - bw * 0.3 + lean * 0.35, by - hh * 0.55), (bx + lean, by - hh),
                (bx + bw * 0.5 + lean * 0.3, by - hh * 0.5), (bx + bw, by + 2)], tension=0.9)
        out = op(out, bl, 'union')
    lay.paper(out, col, mode=mode)
    return out

def cicek(lay, cx, cy, r, petal='#FBF6EE', center='#E9A9A0', core='#E8B64A', n=5, rot=0.0, glow=0.0):
    pet = skia.Path()
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        pet = op(pet, oval(cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55, r * 0.5, r * 0.36, math.degrees(a)), 'union')
    lay.paper(pet, petal)
    lay.paper(circle(cx, cy, r * 0.36), center, mode='mul')
    lay.paper(circle(cx, cy, r * 0.18), core)
    if glow > 0:
        for i in range(n):
            a = rot + 2 * math.pi * i / n
            lay.hole(stroke_path(P([(cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42),
                                    (cx + math.cos(a) * r * 0.85, cy + math.sin(a) * r * 0.85)], closed=False), max(1.0, r * 0.05)),
                     strength=glow, color='#FFF6E4')
    return pet

def bulut(lay, cx, cy, w, h, col, mode='over', seed=0):
    """Altı düz, üstü kabarık kâğıt bulut (S-134 örneğindeki gibi)."""
    rng = np.random.default_rng(seed)
    p = rect(cx - w / 2, cy - h * 0.25, cx + w / 2, cy + h * 0.25, h * 0.25)
    n = max(3, int(w / (h * 0.9)))
    for i in range(n):
        x = cx - w / 2 + h * 0.4 + (w - h * 0.8) * i / max(1, n - 1)
        rr = h * rng.uniform(0.38, 0.62) * (1.0 if 0 < i < n - 1 else 0.75)
        p = op(p, circle(x, cy - h * 0.05, rr), 'union')
    p = op(p, rect(cx - w, cy + h * 0.25, cx + w, cy + h * 2), 'diff')
    lay.paper(p, col, mode=mode)
    return p

def bulut_bandi(lay, x0, x1, y, amp, col, mode='mul', scallop=60, bottom=None, top=-3000, seed=0):
    """Tümsek tümsek alt kenarlı gök bandı: üstü kapalı, alt kenarı yuvarlak tümsekler."""
    rng = np.random.default_rng(seed)
    p = rect(x0, top, x1, y)
    x = x0
    while x < x1 + scallop:
        r = scallop * rng.uniform(0.45, 0.7)
        p = op(p, circle(x, y + rng.uniform(-amp, amp) * 0.4, r), 'union')
        x += scallop * rng.uniform(0.7, 1.0)
    lay.paper(p, col, mode=mode)
    return p

def tas_derz(lay, x0, x1, y0, y1, bw, bh, strength=0.35, col='#FFD9A6', skip=None, wth=1.0):
    row = 0; y = y0 + bh
    while y < y1:
        lay.hole(rect(x0, y - wth, x1, y + wth), strength=strength, color=col) if skip is None else None
        off = 0 if row % 2 == 0 else bw / 2
        x = x0 + off
        while x < x1:
            if skip is None or not skip(x, y):
                lay.hole(rect(x - wth, y - bh + 2, x + wth, y - 2), strength=strength, color=col)
            x += bw
        y += bh; row += 1
