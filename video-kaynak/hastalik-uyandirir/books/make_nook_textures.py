#!/usr/bin/env python3
"""Texture artwork for the sunset reading-nook shot (system python3 + Pillow/raqm + numpy).

    python3 make_nook_textures.py <workdir>

Writes into <workdir>/tex_nook/:
  page_240.png        ink coverage of the open Lem'alar page (verso, page 240) - real, correctly typeset text
  quran_cover.png     R = white foil coverage, G = tooling depth   (cover 190 x 270 mm)
  quran_spine.png     R = white foil coverage, G = depth
  risale_cover_<n>.png / risale_spine_<n>.png   R = gold, G = depth, B = rub   for the closed volumes
No placeholder or invented text is drawn anywhere.
"""
import json, math, os, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WD = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(WD, 'tex_nook')
os.makedirs(OUT, exist_ok=True)
FONTS = os.path.join(os.path.dirname(WD), 'assets', 'fonts')
F = lambda n: os.path.join(FONTS, n)
RAQM = ImageFont.Layout.RAQM
spec = json.load(open(os.path.join(OUT, 'spec.json'), encoding='utf-8'))

# =============================================================================== page 240
PASSAGE = ("Ey tahammülsüz hasta! İnsan bu dünyaya keyif sürmek ve lezzet almak için gelmediğine, "
           "mütemadiyen gelenlerin gitmesi ve gençlerin ihtiyarlaşması ve mütemadiyen zeval ve firakta "
           "yuvarlanması şahittir. Hem insan, zîhayatın en mükemmeli en yükseği ve cihazatça en zengini belki "
           "zîhayatların sultanı hükmünde iken, geçmiş lezzetleri ve gelecek belaları düşünmek vasıtasıyla, "
           "hayvana nisbeten en edna bir derecede ancak kederli, meşakkatli bir hayat geçiriyor. Demek insan, "
           "bu dünyaya yalnız güzel yaşamak için ve rahatla ve safa ile ömür geçirmek için gelmemiştir. Belki "
           "azîm bir sermaye elinde bulunan insan, burada ticaret ile ebedî daimî bir hayatın saadetine "
           "çalışmak için gelmiştir. Onun eline verilen sermaye de ömürdür.")

VOW = set('aeıioöuüâîûAEIİOÖUÜÂÎÛ')


def syllable_breaks(word):
    """Turkish hyphenation points (indices where a '-' may be inserted)."""
    letters = [i for i, c in enumerate(word) if c.isalpha()]
    vpos = [i for i in letters if word[i] in VOW]
    pts = []
    for a, b in zip(vpos[:-1], vpos[1:]):
        cons = [i for i in range(a + 1, b) if word[i].isalpha()]
        if any(not word[i].isalpha() for i in range(a + 1, b)):
            continue  # don't break around apostrophes / hyphens
        if len(cons) == 0:
            pts.append(b)
        else:
            pts.append(cons[-1])
    # keep at least 2 letters on each side
    return [p for p in pts if p >= 2 and len(word) - p >= 2 and word[p:].strip('.,!?;:') != '' and
            len(word[p:].rstrip('.,!?;:')) >= 2]


def typeset(text, font, width, indent, space_min=0.20, space_nat=0.27):
    """Greedy justified line breaking with Turkish hyphenation. Returns list of (words, is_last)."""
    em = font.size
    L = lambda s: font.getlength(s, features=['kern', 'liga'])
    words = text.split(' ')
    lines, cur, i = [], [], 0
    first = True
    while i < len(words):
        w = words[i]
        avail = width - (indent if first else 0)
        trial = cur + [w]
        need = sum(L(x) for x in trial) + space_min * em * (len(trial) - 1)
        if need <= avail:
            cur = trial
            i += 1
            continue
        # try hyphenating w
        best = None
        for p in sorted(syllable_breaks(w), reverse=True):
            part = w[:p] + '-'
            t2 = cur + [part]
            n2 = sum(L(x) for x in t2) + space_min * em * (len(t2) - 1)
            if n2 <= avail:
                best = p
                break
        if best is not None and best >= 2:
            cur = cur + [w[:best] + '-']
            words[i] = w[best:]
        lines.append((cur, False, first))
        cur = []
        first = False
    if cur:
        lines.append((cur, True, first))
    return lines


def make_page():
    P = spec['page']
    ppm = P['px_per_mm']
    Wmm, Hmm = P['w_mm'], P['h_mm']
    W, H = int(Wmm * ppm), int(Hmm * ppm)
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    mm = lambda v: v * ppm
    pt = lambda v: v * 0.3528 * ppm  # points -> px
    outer, inner, top = P['outer_mm'], P['inner_mm'], P['top_mm']
    # verso page: outer margin on the LEFT, gutter on the right
    x0 = mm(outer)
    x1 = mm(Wmm - inner)
    tw = x1 - x0
    body = ImageFont.truetype(F('EBGaramond-400.ttf'), int(round(pt(P['body_pt']))), layout_engine=RAQM)
    bold = ImageFont.truetype(F('EBGaramond-700.ttf'), int(round(pt(P['head_pt']))), layout_engine=RAQM)
    run = ImageFont.truetype(F('EBGaramond-500.ttf'), int(round(pt(P['run_pt']))), layout_engine=RAQM)
    ink = 235
    # running head: page number at the outer corner, book name centred, hairline rule
    yb = mm(P['head_base_mm'])
    d.text((x0, yb), '240', font=run, fill=ink, anchor='ls')
    name = 'LEM’ALAR'
    sp = 0.16 * run.size
    wname = sum(run.getlength(c) for c in name) + sp * (len(name) - 1)
    x = (x0 + x1) / 2 - wname / 2
    for c in name:
        d.text((x, yb), c, font=run, fill=ink, anchor='ls')
        x += run.getlength(c) + sp
    ry = mm(P['rule_mm'])
    d.rectangle([x0, ry, x1, ry + mm(0.22)], fill=ink)
    # heading
    lead = mm(P['leading_mm'])
    y = mm(top) + lead * 0.95
    d.text(((x0 + x1) / 2, y), 'Üçüncü Deva', font=bold, fill=ink, anchor='ms', features=['kern', 'liga'])
    y += lead * 1.55
    # body text, justified
    indent = mm(P['indent_mm'])
    lines = typeset(PASSAGE, body, tw, indent)
    nat = 0.27 * body.size
    for words, last, first in lines:
        xs = x0 + (indent if first else 0)
        widths = [body.getlength(w, features=['kern', 'liga']) for w in words]
        if last or len(words) == 1:
            gap = nat
        else:
            gap = (x1 - xs - sum(widths)) / (len(words) - 1)
        for w, wl in zip(words, widths):
            d.text((xs, y), w, font=body, fill=ink, anchor='ls', features=['kern', 'liga'])
            xs += wl + gap
        y += lead
    print('page lines', len(lines), 'last baseline mm %.1f' % (y / ppm - P['leading_mm']))
    spec['page']['_last_baseline_mm'] = y / ppm - P['leading_mm']
    spec['page']['_lines'] = [' '.join(w) for w, _, _ in lines]
    img = img.filter(ImageFilter.GaussianBlur(0.35))
    img.save(os.path.join(OUT, 'page_240.png'))


# =============================================================================== ornament helpers
def pointed_oval(cx, cy, a, b, n=400):
    R = (a * a + b * b) / (2 * a)
    ys = np.linspace(-b, b, n // 2)
    xs = np.sqrt(np.maximum(R * R - ys * ys, 0)) - (R - a)
    right = np.stack([cx + xs, cy + ys], 1)
    left = np.stack([cx - xs[::-1], cy + ys[::-1]], 1)
    return np.concatenate([right, left], 0)


def ellipse(cx, cy, a, b, n=600):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return np.stack([cx + a * np.cos(t), cy + b * np.sin(t)], 1)


def resample(poly, n):
    P = np.vstack([poly, poly[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1)


def normals(poly):
    d = np.roll(poly, -1, 0) - np.roll(poly, 1, 0)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    if np.mean(np.sum((poly - poly.mean(0)) * n, 1)) < 0:
        n = -n
    return n


def scallop(poly, lobes, amp, sharp=0.55):
    P = resample(poly, 2000)
    N = normals(P)
    t = np.arange(len(P)) / len(P)
    return P + N * (amp * np.abs(np.sin(math.pi * lobes * t)) ** sharp)[:, None]


def offset(poly, dd):
    P = resample(poly, 2000)
    return P + normals(P) * dd


def fill(dr, poly, v=255):
    dr.polygon([tuple(p) for p in poly], fill=v)


def outline(dr, poly, w, v=255):
    pts = [tuple(p) for p in poly] + [tuple(poly[0])]
    dr.line(pts, fill=v, width=max(1, int(round(w))), joint='curve')


def rosette(dr, cx, cy, r, petals, v=255, inner=0.3):
    for k in range(petals):
        a = 2 * math.pi * k / petals
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        pts = []
        for t in np.linspace(0, 2 * math.pi, 40):
            ex, ey = math.cos(t) * r * 0.45, math.sin(t) * r * 0.2
            pts.append((px + ex * math.cos(a) - ey * math.sin(a), py + ex * math.sin(a) + ey * math.cos(a)))
        dr.polygon(pts, fill=v)
    rr = r * inner
    dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=v)
    rr2 = rr * 0.45
    dr.ellipse([cx - rr2, cy - rr2, cx + rr2, cy + rr2], fill=0)


def spiral_pts(cx, cy, r0, r1, turns, a0, sign=1, n=70):
    t = np.linspace(0, 1, n)
    r = r0 * (r1 / r0) ** t
    a = a0 + sign * 2 * math.pi * turns * t
    return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)


def rumi_band(dr, poly, ppm, w, v=255, step_mm=6.0):
    """A run of small mirrored curls along a closed outline (ornamental band)."""
    P = resample(poly, 4000)
    N = normals(P)
    seg = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    n = max(8, int(L / (step_mm * ppm)))
    for k in range(n):
        idx = int(np.searchsorted(s, k * L / n)) % len(P)
        c, nn = P[idx], N[idx]
        tang = np.array([-nn[1], nn[0]])
        ang = math.atan2(tang[1], tang[0])
        sign = 1 if k % 2 else -1
        sp = spiral_pts(0, 0, 0.25 * ppm, 1.5 * ppm, 1.1, 0, sign)
        R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
        pts = sp @ R.T + c
        dr.line([tuple(p) for p in pts], fill=v, width=max(1, int(w)), joint='curve')


def save_rgb(chs, path, size=None):
    ims = []
    for ch in chs:
        im = ch if isinstance(ch, Image.Image) else Image.fromarray((np.clip(ch, 0, 1) * 255).astype(np.uint8))
        if size:
            im = im.resize(size, Image.LANCZOS)
        ims.append(im)
    Image.merge('RGB', ims).save(path)


# =============================================================================== Qur'an cover (white)
def vine(dr, x0, y0, x1, y1, ppm, amp_mm=1.3, period_mm=8.0, w_mm=0.32, v=255):
    """Sinuous stem with alternating small curls - a classic border scroll."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    n = max(2, int(L / (0.25 * ppm)))
    t = np.linspace(0, L, n)
    ph = 2 * math.pi * t / (period_mm * ppm)
    off = amp_mm * ppm * np.sin(ph)
    pts = np.stack([x0 + ux * t + nx * off, y0 + uy * t + ny * off], 1)
    dr.line([tuple(p) for p in pts], fill=v, width=max(1, int(w_mm * ppm)), joint='curve')
    k = 0
    for tt in np.arange(period_mm * ppm * 0.25, L, period_mm * ppm * 0.5):
        side = 1 if k % 2 == 0 else -1
        k += 1
        o = amp_mm * ppm * math.sin(2 * math.pi * tt / (period_mm * ppm))
        cx_, cy_ = x0 + ux * tt + nx * o, y0 + uy * tt + ny * o
        cx2, cy2 = cx_ + nx * side * 1.6 * ppm, cy_ + ny * side * 1.6 * ppm
        a0 = math.atan2(cy_ - cy2, cx_ - cx2)
        sp = spiral_pts(cx2, cy2, 0.35 * ppm, 1.5 * ppm, 0.9, a0, side)
        dr.line([tuple(p) for p in sp[::-1]], fill=v, width=max(1, int(w_mm * 0.9 * ppm)), joint='curve')
        r = 0.35 * ppm
        dr.ellipse([cx2 - r, cy2 - r, cx2 + r, cy2 + r], fill=v)


def make_quran():
    Q = spec['quran']
    SS = 2
    ppm = Q['px_per_mm'] * SS
    Wmm, Hmm = Q['w_mm'], Q['h_mm']
    W, H = int(Wmm * ppm), int(Hmm * ppm)
    P = lambda v: v * ppm
    white = Image.new('L', (W, H), 0)
    dw = ImageDraw.Draw(white)
    cx, cy = W / 2, H / 2
    def rect(inset, w):
        dw.rectangle([P(inset), P(inset), W - P(inset), H - P(inset)], outline=255, width=max(1, int(P(w))))
    rect(6.0, 0.6)
    rect(7.4, 0.25)
    rect(15.6, 0.25)
    rect(17.0, 0.6)
    b = 11.5
    vine(dw, P(b + 3), P(b), W - P(b + 3), P(b), ppm)
    vine(dw, P(b + 3), H - P(b), W - P(b + 3), H - P(b), ppm)
    vine(dw, P(b), P(b + 3), P(b), H - P(b + 3), ppm)
    vine(dw, W - P(b), P(b + 3), W - P(b), H - P(b + 3), ppm)
    for (x, y) in ((b, b), (Wmm - b, b), (b, Hmm - b), (Wmm - b, Hmm - b)):
        rosette(dw, P(x), P(y), P(2.6), 8, 255, 0.32)
    # corner pieces (köşebent): ogee-lobed quarter medallions, double outline, tulip + curls inside
    rC = P(Q['corner_r_mm'])
    for (ox, oy, sx, sy) in ((P(17), P(17), 1, 1), (W - P(17), P(17), -1, 1),
                             (P(17), H - P(17), 1, -1), (W - P(17), H - P(17), -1, -1)):
        th = np.linspace(0, math.pi / 2, 600)
        lob = (np.abs(np.sin(th * 2 * 5)) ** 0.45) * rC * 0.09
        for rr, w in ((rC + 0.0, 0.7), (rC - P(1.6), 0.3)):
            arc = np.stack([ox + sx * (rr + lob * (rr / rC)) * np.cos(th), oy + sy * (rr + lob * (rr / rC)) * np.sin(th)], 1)
            dw.line([tuple(p) for p in arc], fill=255, width=max(1, int(P(w))), joint='curve')
        rosette(dw, ox + sx * rC * 0.27, oy + sy * rC * 0.27, P(4.6), 8, 255, 0.3)
        for k, aa in enumerate(np.linspace(0.22, math.pi / 2 - 0.22, 3)):
            rr = rC * 0.66
            c = (ox + sx * rr * math.cos(aa), oy + sy * rr * math.sin(aa))
            sp = spiral_pts(c[0], c[1], P(0.5), P(3.6), 1.1, aa + (0 if k % 2 else math.pi), 1 if k % 2 else -1)
            dw.line([tuple(p) for p in sp], fill=255, width=int(P(0.45)), joint='curve')
    # central şemse: vertical ogee-lobed pointed oval with pendants; calligraphy in two lines inside
    a, bb_ = P(Q['semse_w_mm'] / 2), P(Q['semse_h_mm'] / 2)
    base = pointed_oval(cx, cy, a, bb_)
    outline(dw, scallop(base, 24, P(2.4), 0.45), P(0.8))
    outline(dw, offset(base, -P(1.4)), P(0.3))
    rumi_band(dw, offset(base, -P(3.4)), ppm, P(0.32), step_mm=5.2)
    outline(dw, offset(base, -P(5.4)), P(0.3))
    for s in (-1, 1):
        tip = cy + s * (bb_ + P(2.4))
        py = tip + s * P(10.0)
        pb = pointed_oval(cx, py, P(7.0), P(6.5))
        outline(dw, scallop(pb, 8, P(1.0), 0.5), P(0.65))
        rosette(dw, cx, py, P(3.8), 8, 255, 0.3)
        dw.line([(cx, tip), (cx, py - s * P(7.2))], fill=255, width=int(P(0.55)))
        tt = py + s * P(9.6)
        r = P(1.4)
        dw.ellipse([cx - r, tt - r, cx + r, tt + r], fill=255)
        rosette(dw, cx, cy + s * (bb_ - P(16)), P(3.2), 8, 255, 0.3)
    # calligraphy
    # Mushaf kapağı gibi: harekeli nesih (Amiri Bold, Bulak matbaası nesih geleneği), iki satır, alt satır üsttekinin
    # altına hafifçe yerleşir; genişlik ve yükseklik şemsenin iç alanına sığacak biçimde
    l1, l2 = 'القُرْآنُ', 'الكَرِيمُ'
    f0 = ImageFont.truetype(F('Amiri-Bold.ttf'), 400, layout_engine=RAQM)
    wmax = P(Q['callig_w_mm']); hmax = P(Q.get('callig_h_mm', 1e9))
    w1 = f0.getbbox(l1, direction='rtl', language='ar'); w2 = f0.getbbox(l2, direction='rtl', language='ar')
    hh = (w1[3] - w1[1]) + (w2[3] - w2[1]) + P(Q['callig_gap_mm']) * 400 / 300
    size = int(400 * min(wmax / max(w1[2] - w1[0], w2[2] - w2[0]), hmax / hh))
    font = ImageFont.truetype(F('Amiri-Bold.ttf'), size, layout_engine=RAQM)
    b1 = font.getbbox(l1, direction='rtl', language='ar')
    b2 = font.getbbox(l2, direction='rtl', language='ar')
    gap = P(Q['callig_gap_mm'])
    h1, h2 = b1[3] - b1[1], b2[3] - b2[1]
    top = cy - (h1 + gap + h2) / 2
    dw.text((cx - (b1[0] + b1[2]) / 2, top - b1[1]), l1, font=font, fill=255, direction='rtl', language='ar')
    dw.text((cx - (b2[0] + b2[2]) / 2, top + h1 + gap - b2[1]), l2, font=font, fill=255, direction='rtl', language='ar')
    depth = white.filter(ImageFilter.MaxFilter(3))
    size_out = (W // SS, H // SS)
    save_rgb([white, depth, Image.new('L', (W, H), 0)], os.path.join(OUT, 'quran_cover.png'), size_out)
    # spine: fine white rules and small rosettes
    Sw, Sh = int(Q['t_mm'] * ppm * 1.25), H
    sp = Image.new('L', (Sw, Sh), 0)
    ds = ImageDraw.Draw(sp)
    for zz in (P(10), P(12), Sh - P(10), Sh - P(12)):
        ds.rectangle([P(2), zz - P(0.3), Sw - P(2), zz + P(0.3)], fill=255)
    for k in range(5):
        y = Sh * (0.2 + 0.15 * k)
        rosette(ds, Sw / 2, y, min(P(5), Sw * 0.22), 8, 255, 0.3)
    save_rgb([sp, sp.filter(ImageFilter.MaxFilter(3)), Image.new('L', (Sw, Sh), 0)],
             os.path.join(OUT, 'quran_spine.png'), (Sw // SS, Sh // SS))


# =============================================================================== Risale covers / spines (gold)
def make_risale(vol):
    SS = 2
    ppm = vol['px_per_mm'] * SS
    P = lambda v: v * ppm
    # ---- front cover 170 x 240 (u across the width from spine side, v along height)
    Wmm, Hmm = vol['w_mm'], vol['h_mm']
    W, H = int(Wmm * ppm), int(Hmm * ppm)
    g = Image.new('L', (W, H), 0)
    dg = ImageDraw.Draw(g)
    for inset, w in ((8.0, 0.6), (9.6, 0.25), (17.0, 0.25)):
        dg.rectangle([P(inset), P(inset), W - P(inset), H - P(inset)], outline=255, width=max(1, int(P(w))))
    for (x, y) in ((13.3, 13.3), (Wmm - 13.3, 13.3), (13.3, Hmm - 13.3), (Wmm - 13.3, Hmm - 13.3)):
        rosette(dg, P(x), P(y), P(3.0), 8, 255, 0.3)
    cx, cy = W / 2, H * 0.47
    base = pointed_oval(cx, cy, P(30), P(46))
    outline(dg, scallop(base, 18, P(1.6), 0.5), P(0.6))
    outline(dg, offset(base, -P(2.0)), P(0.3))
    cap = ImageFont.truetype(F('Cinzel-600.ttf'), int(P(6.2)), layout_engine=RAQM)
    small = ImageFont.truetype(F('Cinzel-500.ttf'), int(P(2.7)), layout_engine=RAQM)
    title = vol['cover_title']
    tw = cap.getlength(title)
    if tw > P(50):
        cap = ImageFont.truetype(F('Cinzel-600.ttf'), int(P(6.2) * P(50) / tw), layout_engine=RAQM)
    dg.text((cx, cy), title, font=cap, fill=255, anchor='mm')
    rosette(dg, cx, cy - P(22), P(4), 8, 255, 0.3)
    rosette(dg, cx, cy + P(22), P(4), 8, 255, 0.3)
    dg.text((cx, P(28)), 'RİSALE-İ NUR KÜLLİYATINDAN', font=small, fill=255, anchor='mm')
    dg.text((cx, H - P(28)), 'BEDİÜZZAMAN SAİD NURSÎ', font=small, fill=255, anchor='mm')
    g = g.filter(ImageFilter.MaxFilter(3))
    zz = np.zeros((H, W), np.float32)
    save_rgb([g, g.filter(ImageFilter.MaxFilter(3)), zz], os.path.join(OUT, 'risale_cover_%s.png' % vol['key']),
             (W // SS, H // SS))
    # ---- back cover: frame and a small central ornament only
    gb = Image.new('L', (W, H), 0)
    dgb = ImageDraw.Draw(gb)
    for inset, w in ((8.0, 0.6), (9.6, 0.25)):
        dgb.rectangle([P(inset), P(inset), W - P(inset), H - P(inset)], outline=255, width=max(1, int(P(w))))
    for (x, y) in ((13.3, 13.3), (Wmm - 13.3, 13.3), (13.3, Hmm - 13.3), (Wmm - 13.3, Hmm - 13.3)):
        rosette(dgb, P(x), P(y), P(2.6), 8, 255, 0.3)
    rosette(dgb, W / 2, H / 2, P(6.0), 8, 255, 0.3)
    gb = gb.filter(ImageFilter.MaxFilter(3))
    save_rgb([gb, gb.filter(ImageFilter.MaxFilter(3)), np.zeros((H, W), np.float32)],
             os.path.join(OUT, 'risale_back_%s.png' % vol['key']), (W // SS, H // SS))
    # ---- spine (width = arc length across, height 240), raised bands at given z (from the foot)
    Smm = vol['spine_mm']
    Sw = int(Smm * ppm)
    s = Image.new('L', (Sw, H), 0)
    ds = ImageDraw.Draw(s)
    Z = lambda zmm: (Hmm - zmm) * ppm
    for zc, bw in vol['bands']:
        for zz_ in (zc + bw / 2 + 0.9, zc - bw / 2 - 0.9):
            ds.rectangle([P(0.6), Z(zz_) - P(0.19), Sw - P(0.6), Z(zz_) + P(0.19)], fill=255)
    for z0 in (6.0, Hmm - 6.0):
        ds.rectangle([P(0.6), Z(z0) - P(0.19), Sw - P(0.6), Z(z0) + P(0.19)], fill=255)
    panels = vol['panels']
    head_title = vol.get('title_in_head', False)
    title_idx = len(panels) - 1 if head_title else len(panels) - 2
    orn_idx = (0, len(panels) - 2) if head_title else (0, len(panels) - 1)
    for idx in orn_idx:
        z0, z1 = panels[idx]
        zc = (z0 + z1) / 2 + (2 if idx == 0 else -2)
        a = min(Smm * 0.25, 6.0)
        b = min((z1 - z0) * 0.30, 11)
        base = pointed_oval(Sw / 2, Z(zc), P(a), P(b))
        fill(ds, scallop(base, 12, P(a * 0.14), 0.55))
        fill(ds, offset(base, -P(0.5)), 0)
        rosette(ds, Sw / 2, Z(zc), P(min(a * 0.8, b * 0.45)), 8, 255, 0.3)
    for idx in range(1, len(panels) - 1):
        if idx == title_idx or idx in orn_idx:
            continue
        z0, z1 = panels[idx]
        rosette(ds, Sw / 2, Z((z0 + z1) / 2), P(min(Smm * 0.13, 2.8)), 4, 255, 0.3)
    z0, z1 = panels[title_idx]
    if head_title:
        z1 = Hmm - 6.0 - 1.5          # stay clear of the head rule
    font = ImageFont.truetype(F('EBGaramond-600.ttf'), 100, layout_engine=RAQM)
    lines = vol['spine_lines']
    em = 7.4
    for ln in lines:
        em = min(em, (Smm * vol.get('title_frac', 0.72) - 1.0) / (font.getlength(ln, features=['kern']) / 100))
    em = min(em, (z1 - z0) * 0.42)
    font = ImageFont.truetype(F('EBGaramond-600.ttf'), int(P(em)), layout_engine=RAQM)
    pitch = em * 1.12
    n = len(lines)
    zc = (z0 + z1) / 2
    for i, ln in enumerate(lines):
        bz = zc + (n - 1) * pitch / 2 - i * pitch - em * 0.33
        ds.text((Sw / 2, Z(bz)), ln, font=font, fill=255, anchor='ms', features=['kern', 'liga'])
    s = s.filter(ImageFilter.MaxFilter(3))
    zzv = (Hmm - (np.arange(H) + 0.5) / ppm)[:, None]
    uu = ((np.arange(Sw) + 0.5) / Sw)[None, :]
    rub = np.zeros((H, Sw), np.float32)
    for zc_, bw in vol['bands']:
        rub = np.maximum(rub, np.exp(-((zzv - zc_) / (bw * 0.28)) ** 2))
    rub = np.maximum(rub, np.exp(-(np.minimum(uu, 1 - uu) / 0.04) ** 2) * vol.get('edge_rub', 0.9))
    save_rgb([s, s.filter(ImageFilter.MaxFilter(3)), rub], os.path.join(OUT, 'risale_spine_%s.png' % vol['key']),
             (Sw // SS, H // SS))


if __name__ == '__main__':
    make_page()
    make_quran()
    for v in spec['volumes']:
        make_risale(v)
    json.dump({'page_lines': spec['page'].get('_lines'), 'last_baseline_mm': spec['page'].get('_last_baseline_mm')},
              open(os.path.join(OUT, 'layout_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done')
