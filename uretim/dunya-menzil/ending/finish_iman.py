#!/usr/bin/env python3
"""Exact colours for the closing photograph (user-supplied Shutterstock AI image: two hands holding
"İman ve Küfür Muvazeneleri" and the Qur'an in a spring meadow).

python3 ending/finish_iman.py IN.png OUT.png [--debug DIR]

IN may be any resolution with the original's 865x1536 framing (e.g. a super-resolved copy); all outlines below are in
the original's pixel coordinates and are scaled.

- Risale-i Nur cover (and its edge): recoloured to exactly #D68661. The cover's lit level (60th percentile of L*) is
  mapped to the target's L*, hue/chroma become the target's (chroma follows the shading), so the embossed frame, the
  ornaments and the title keep their relief.
- Qur'an: the leather becomes exactly #144173 the same way, and the raised ornaments and the calligraphy
  (القرآن الكريم), which are lighter than the leather, become WHITE (lit by the same light, keeping their relief).
- Only pixels inside each book's outline AND of the book's own colour are touched, so the fingers resting on the
  covers, the grass and the sky are unchanged."""
import argparse
import os

import cv2
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--debug')
ap.add_argument('--t0', type=float, default=9)
ap.add_argument('--t1', type=float, default=18)
ap.add_argument('--erode', type=float, default=0)
ap.add_argument('--wmax', type=float, default=1.0)
ap.add_argument('--lw', type=float, default=88)
ap.add_argument('--lbp', type=float, default=50)
a = ap.parse_args()

rgb = np.asarray(Image.open(a.src).convert('RGB')).astype(np.float32) / 255
H, W = rgb.shape[:2]
s = W / 865.0

# book outlines in the original's coordinates (generous: the colour test does the fine work)
RISALE = [(96, 1008), (426, 1006), (432, 1484), (62, 1494)]
QURAN = [(420, 962), (768, 960), (820, 1492), (420, 1498)]


def hex2lab(h):
    c = np.array([[[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]]], np.float32)
    return cv2.cvtColor(c, cv2.COLOR_RGB2Lab)[0, 0]


def poly_mask(pts, feather):
    m = np.zeros((H * 4 // 4, W), np.uint8)
    p = (np.array(pts, np.float64) * s).round().astype(np.int32)
    cv2.fillPoly(m, [p], 255, lineType=cv2.LINE_AA)
    m = m.astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), feather) if feather > 0 else m


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2Lab)
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)          # H 0..360, S 0..1, V 0..1
Hh, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
L = lab[..., 0]

# ---------------------------------------------------------------- masks
hue_r = np.minimum(np.abs(Hh - 14), 360 - np.abs(Hh - 14))           # distance from orange-red
m_r = smooth(26, 16, hue_r) * smooth(0.36, 0.48, S) * smooth(0.12, 0.2, V)
hue_q = np.abs(Hh - 210)
m_q = smooth(34, 24, hue_q) * smooth(0.14, 0.24, S) * smooth(0.05, 0.1, V)
k = max(3, int(round(5 * s)) | 1)
ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
m_r = cv2.morphologyEx(m_r, cv2.MORPH_CLOSE, ker) * poly_mask(RISALE, 1.0 * s)
m_q = cv2.morphologyEx(m_q, cv2.MORPH_CLOSE, ker) * poly_mask(QURAN, 1.0 * s)
m_r = cv2.GaussianBlur(m_r, (0, 0), 0.7 * s)
m_q = cv2.GaussianBlur(m_q, (0, 0), 0.7 * s)

out = lab.copy()

# ---------------------------------------------------------------- Risale-i Nur: #D68661
Lt, at, bt = hex2lab('#D68661')
core = m_r > 0.9
Lref = float(np.percentile(L[core], 60))
Ln = L * (Lt / Lref)
c = np.clip(Ln / Lt, 0.2, 1.3) ** 0.8
new_r = np.stack([np.clip(Ln, 0, 100), at * c, bt * c], -1)
out = out * (1 - m_r[..., None]) + new_r * m_r[..., None]

# ---------------------------------------------------------------- Qur'an: #144173 leather, white ornaments
Lt, at, bt = hex2lab('#144173')
core = m_q > 0.9
Lb = float(np.percentile(L[core], a.lbp))               # the leather (ornaments are lighter)
Ls = cv2.GaussianBlur(L, (0, 0), 0.5 * s)
w0 = smooth(Lb + 4, Lb + 14, Ls)                       # first guess of the raised ornaments
# local level of the leather (illumination across the cover), measured on leather pixels only
wt = (1 - w0) * m_q
R = 22 * s
Lloc = cv2.GaussianBlur(L * wt, (0, 0), R) / np.maximum(cv2.GaussianBlur(wt, (0, 0), R), 1e-4)
Lloc = np.where(m_q > 0.02, Lloc, Lb)
w = smooth(Lloc + a.t0, Lloc + a.t1, Ls)                # ornaments relative to the local leather
if a.erode > 0:                                        # thinner white lines (the leather stays dominant)
    ke = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * a.erode * s) | 1, int(2 * a.erode * s) | 1))
    w = cv2.GaussianBlur(cv2.erode(w, ke), (0, 0), 0.5 * s)
w = w * a.wmax
# second pass: the leather's own lit level, measured on leather pixels only (the white ornaments must not raise it)
Lb = float(np.percentile(L[(m_q > 0.9) & (w < 0.06)], 55))
shade = np.clip(Lloc / Lb, 0.55, 1.4)
Lbase = L * (Lt / Lb)
cb = np.clip(Lbase / Lt, 0.2, 1.4) ** 0.8
base = np.stack([np.clip(Lbase, 0, 100), at * cb, bt * cb], -1)
rel = np.clip((L - Lloc) / 18, 0, 1.4)                  # relief: the highest parts are the brightest
Lw = np.clip(a.lw * shade ** 0.6 + 7 * (rel - 0.7), 58, 97)
white = np.stack([Lw, np.full_like(Lw, 0.3), np.full_like(Lw, 1.6)], -1)   # a clean, very slightly warm white
new_q = base * (1 - w[..., None]) + white * w[..., None]
out = out * (1 - m_q[..., None]) + new_q * m_q[..., None]

res = np.clip(cv2.cvtColor(out.astype(np.float32), cv2.COLOR_Lab2RGB), 0, 1)
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(a.out)

# report the resulting lit colours
def med_hex(m, pct=60):
    sel = m > 0.95
    v = np.percentile(res[sel], pct, axis=0) if False else np.median(res[sel], axis=0)
    return '#%02X%02X%02X' % tuple(int(round(x * 255)) for x in v)

ll = cv2.cvtColor(res, cv2.COLOR_RGB2Lab)[..., 0]
sel_r = (m_r > 0.95)
sel_q = (m_q > 0.95) & (w < 0.06)
pr = np.percentile(ll[sel_r], 60); pq = np.percentile(ll[sel_q], 55)
near = lambda sel, p: np.median(res[sel & (np.abs(ll - p) < 1.0)], axis=0)
print('risale lit colour  ', '#%02X%02X%02X' % tuple(int(round(x * 255)) for x in near(sel_r, pr)), '(target #D68661)')
print('quran leather colour', '#%02X%02X%02X' % tuple(int(round(x * 255)) for x in near(sel_q, pq)), '(target #144173)')
print('quran ornament share', round(float((w * m_q).sum() / m_q.sum()), 3))
if a.debug:
    os.makedirs(a.debug, exist_ok=True)
    Image.fromarray((np.stack([m_r, m_q, w * m_q], -1) * 255).astype(np.uint8)).save(os.path.join(a.debug, 'masks.png'))
print('wrote', a.out)
