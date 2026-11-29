import sys, numpy as np
from PIL import Image
from oklab import *
from regions import *
def stats(path):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)/255
    lch = lab2lch(srgb2lab(im)); L,C,h = lch[...,0],lch[...,1],lch[...,2]
    out = {}
    def rep(name, m):
        px = im[m]; med = np.median(px, 0)
        hh,s,v = hsv(med); l = lab2lch(srgb2lab(med))
        p25 = np.percentile(px.mean(1),[10,90])
        out[name] = med
        print(f'{name:18s} n={m.sum():6d} median {rgb2hex(med)}  HSV {hh*360:5.1f} {s*100:4.1f}% {v*100:4.1f}%  OKLCh L={l[0]:.3f} C={l[1]:.3f} h={l[2]:.1f}')
    leather = (h > 15) & (h < 60) & (C > 0.04)
    allsp = np.zeros_like(L, bool)
    for k, p in SPINES.items():
        m = poly(p, 6) & leather; allsp |= m; rep('spine '+k, m)
    rep('spines all', allsp)
    # spine midtones: 25-75 percentile of L
    lo, hi = np.percentile(L[allsp], [25, 75]); rep('spines mid(25-75)', allsp & (L >= lo) & (L <= hi))
    rep('spines dark(<25)', allsp & (L < lo)); rep('spines bright(>75)', allsp & (L > hi))
    t = poly(TOP, 6) & leather
    rep('top cover all', t)
    hi = np.percentile(L[t], 50); rep('top cover lit(>50)', t & (L > hi))
    q = poly(QURAN, 8) & (h > 220) & (h < 300) & (L < 0.6) & (C > 0.015)
    rep('quran cover', q)
    lo, hi = np.percentile(L[q], [25, 75]); rep('quran mid(25-75)', q & (L >= lo) & (L <= hi))
    rep('quran shade(<25)', q & (L < lo)); rep('quran lit(>75)', q & (L > hi))
    # ornaments/title: bright pixels inside cover
    o = poly(QURAN, 8) & (L > 0.72)
    rep('quran ornaments', o)
    return out
if __name__ == '__main__':
    stats(sys.argv[1])
