"""Masked, feathered colour grade of foto/son-sahne.png (books -> faded light-red leather, Quran -> ocean blue)."""
import sys, numpy as np, cv2
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as ndi
from oklab import *
from masks import build, guided, ramp
from regions import *

P = dict(
    S=[(0.00,0.00),(0.08,0.10),(0.15,0.225),(0.22,0.355),(0.28,0.475),(0.324,0.565),(0.384,0.630),(0.43,0.668),(0.50,0.712),(0.60,0.760),(0.70,0.805),(0.80,0.858),(0.90,0.922),(1.0,1.0)],
    T=[(0.00,0.00),(0.30,0.36),(0.45,0.53),(0.55,0.62),(0.65,0.70),(0.743,0.760),(0.786,0.795),(0.87,0.872),(1.0,1.0)],
    kC_spine=0.95, kC_top=0.78, dh_spine=6.2, dh_top=3.6, gold_k=1.16,
    q_h0=259.0, q_h1=254.0, q_k=2.3, q_p0=0.004, q_w=0.012, q_dL=-0.30,
)

def curve(pts):
    x, y = zip(*pts); return PchipInterpolator(x, y)

def hinge(x, w):  # C1 smooth positive part
    return np.where(x <= 0, 0, np.where(x < w, x*x/(2*w), x - w/2))

def run(src, dst, dbg=None):
    rgb8 = np.asarray(Image.open(src).convert('RGB'))
    rgb = rgb8.astype(np.float64) / 255
    lab = srgb2lab(rgb); lch = lab2lch(lab)
    L, C, h = lch[...,0], lch[...,1], lch[...,2]
    m = build(lch.astype(np.float32))
    # ---------------- books ----------------
    a = (m['soft'] * m['strength']).astype(np.float64)
    tw = m['topw'].astype(np.float64)
    Ln = curve(P['S'])(L) * (1 - tw) + curve(P['T'])(L) * tw
    kC = P['kC_spine'] * (1 - tw) + P['kC_top'] * tw
    gold = ramp(h, 54, 66)
    kC = kC * (1 - gold) + P['gold_k'] * gold
    kC = kC * (1 + 0.12 * ramp(L, 0.36, 0.26))  # deep leather shadows keep their colour when lifted
    Cn = C * kC
    hn = h + P['dh_spine'] * (1 - tw) + P['dh_top'] * tw
    lab_b = lch2lab(np.stack([Ln, Cn, hn], -1))
    out = lab + a[..., None] * (lab_b - lab)
    # ---------------- Quran cover ----------------
    qs = np.load('quran_sil.npy').astype(np.float32)
    qa = np.clip(guided(L.astype(np.float32), qs, 2, 1e-3), 0, 1).astype(np.float64)
    qa[~ndi.binary_dilation(qs > 0, iterations=4)] = 0
    u0 = np.array([np.cos(np.radians(P['q_h0'])), np.sin(np.radians(P['q_h0']))])
    u1 = np.array([np.cos(np.radians(P['q_h1'])), np.sin(np.radians(P['q_h1']))])
    p = out[..., 1] * u0[0] + out[..., 2] * u0[1]
    s = hinge(p - P['q_p0'], P['q_w'])
    Lq = out[..., 0]
    kq = P['q_k'] * (0.86 + 0.14 * ramp(Lq, 0.34, 0.41))  # a little less chroma in the shade
    dab = (-s[..., None] * u0 + (kq * s)[..., None] * u1)
    out[..., 1:] += qa[..., None] * dab
    out[..., 0] += qa * P['q_dL'] * s
    # ---------------- back to sRGB ----------------
    res = lab2srgb(out) * 255
    wsum = np.clip(a + qa, 0, 1)
    rng = np.random.default_rng(7)
    dither = (rng.random(res.shape) - rng.random(res.shape)) * wsum[..., None]  # TPDF, only where graded
    res8 = np.clip(np.round(res + dither), 0, 255).astype(np.uint8)
    res8 = np.where((wsum > 0)[..., None], res8, rgb8)  # untouched pixels stay bit-identical
    Image.fromarray(res8).save(dst, optimize=True)
    if dbg:
        np.savez_compressed(dbg, a=a.astype(np.float32), qa=qa.astype(np.float32), tw=tw.astype(np.float32))
    return res8

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
