import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from regions import *
im = np.asarray(Image.open('orig.png').convert('RGB'))
H,W = im.shape[:2]
mask = np.full((H,W), cv2.GC_BGD, np.uint8)
mask[poly(QURAN_SIL)] = cv2.GC_PR_FGD
mask[poly(QURAN, 6)] = cv2.GC_FGD
y0,y1,x0,x1 = 840,1110,380,820
sub = mask[y0:y1,x0:x1].copy()
cv2.grabCut(np.ascontiguousarray(im[y0:y1,x0:x1]), sub, None, np.zeros((1,65)), np.zeros((1,65)), 10, cv2.GC_INIT_WITH_MASK)
fg = np.zeros((H,W), bool); fg[y0:y1,x0:x1] = (sub==1)|(sub==3)
fg = ndi.binary_fill_holes(fg)
np.save('quran_sil.npy', fg)
ov = im.astype(np.float32).copy(); ov[~fg] = ov[~fg]*0.35 + np.array([255,0,120])*0.65
Image.fromarray(ov[y0:y1,x0:x1].astype(np.uint8)).resize(((x1-x0)*2,(y1-y0)*2), Image.NEAREST).save('../foto/dbg_quransil.png')
