import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from regions import *
lch = np.load('lch.npy'); L, C, h = lch[...,0], lch[...,1], lch[...,2]
sat = C / np.maximum(L, 0.05)
im = np.asarray(Image.open('orig.png').convert('RGB'))
y0,y1,x0,x1 = 1080,1560,0,600
def grab(feat8, seeds_fg, seeds_bg, prob_fg):
    mask = np.full(L.shape, cv2.GC_BGD, np.uint8)
    mask[prob_fg] = cv2.GC_PR_FGD
    mask[seeds_bg] = cv2.GC_BGD
    mask[seeds_fg] = cv2.GC_FGD
    sub = mask[y0:y1,x0:x1].copy()
    bgd = np.zeros((1,65)); fgd = np.zeros((1,65))
    cv2.grabCut(np.ascontiguousarray(feat8[y0:y1,x0:x1]), sub, None, bgd, fgd, 10, cv2.GC_INIT_WITH_MASK)
    fg = np.zeros(L.shape, bool); fg[y0:y1,x0:x1] = (sub == cv2.GC_FGD) | (sub == cv2.GC_PR_FGD)
    return fg
fgseed = np.zeros(L.shape, bool)
for p in list(SPINES.values()) + [TOP]: fgseed |= poly(p, 5)
for p in PAGEBLOCKS: fgseed |= poly(p, 2)
bgseed = poly(OPENPAGE_BG)
sil = grab(im, fgseed, bgseed, poly(SIL))
sil = ndi.binary_fill_holes(sil)
np.save('stack_sil.npy', sil)
ov = im.astype(np.float32).copy(); ov[~sil] = ov[~sil]*0.35 + np.array([0,60,90])*0.65
Image.fromarray(ov[y0:y1,x0:x1].astype(np.uint8)).save('../foto/dbg_stacksil.png')
