import numpy as np, cv2
from scipy import ndimage as ndi
from regions import *
def box(x, r): return cv2.boxFilter(x, -1, (2*r+1, 2*r+1), borderType=cv2.BORDER_REFLECT)
def guided(I, p, r, eps):
    I = I.astype(np.float32); p = p.astype(np.float32)
    mI, mp = box(I, r), box(p, r)
    a = (box(I*p, r) - mI*mp) / (box(I*I, r) - mI*mI + eps)
    b = mp - a*mI
    return box(a, r)*I + box(b, r)
def ramp(x, a, b): return np.clip((x - a) / (b - a), 0, 1)
def build(lch):
    L, C, h = lch[...,0], lch[...,1], lch[...,2]
    H, W = L.shape
    sil = np.load('stack_sil.npy')
    strips = np.zeros_like(sil)
    for s in STRIPS: strips |= poly(s)
    xx = np.repeat(np.arange(W, dtype=np.float32)[None, :], H, 0)
    yy0 = np.repeat(np.arange(H, dtype=np.float32)[:, None], W, 1)
    xmax = 91 + (yy0 - 1240) * (100 - 91) / (1488 - 1240)
    page = sil & poly(LEFTZONE) & (h > 49) & ~strips & (xx <= xmax)
    page = ndi.binary_opening(page, iterations=2)
    page = ndi.binary_closing(page, iterations=2)
    page = ndi.binary_fill_holes(page)
    lab_ = ndi.label(page)[0]; sizes = np.bincount(lab_.ravel()); keep = np.where(sizes > 400)[0]; keep = keep[keep > 0]
    page = np.isin(lab_, keep)
    leather = (sil | strips) & ~page & poly(SIL)
    rimR, rimL = poly(RIM_R), poly(RIM_L)
    hard = (leather | rimR | rimL).astype(np.float32)
    core = ndi.binary_erosion(hard > 0, iterations=1).astype(np.float32)
    soft = np.clip(cv2.GaussianBlur(core, (0, 0), 0.9), 0, 1)
    # strength: 1 on the stack; rims fade in/out at their ends
    yy = np.repeat(np.arange(H, dtype=np.float32)[:, None], W, 1)
    strength = np.ones((H, W), np.float32)
    def rimprof(pts):
        y0, y1 = pts[0][1], pts[2][1]
        return 1 - ramp(yy, y1 - 26, y1)  # top ends are real cover corners: full strength; fade only into the shaded bottom edge
    strength = np.where(rimR | ndi.binary_dilation(rimR, iterations=4), rimprof(RIM_R), strength)
    strength = np.where(rimL | ndi.binary_dilation(rimL, iterations=4), rimprof(RIM_L), strength)
    sw = np.zeros((H, W), np.float32)
    for st in STRIPS: sw[poly(st)] = 1
    strength = strength * (1 - 0.2 * cv2.GaussianBlur(sw, (0, 0), 2.0))
    top = poly(TOP_FACE).astype(np.float32)
    topw = np.clip(guided(L, cv2.GaussianBlur(top, (0, 0), 1.0), 4, 3e-3), 0, 1)
    return dict(sil=sil, page=page, leather=leather, hard=hard, soft=soft, strength=strength, topw=topw)
