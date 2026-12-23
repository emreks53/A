# Katman önbelleği ve ortak sprite'lar
import os, numpy as np, cv2, math
from boya import Tuval, hexrgb
from motor import Katman

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
os.makedirs(CACHE, exist_ok=True)

def katman(ad, fn, kutu, olcek, seed=0, doku=0.045, par=1.0, anim=None, gorunur=None, yenile=False):
    """kutu: (x0,y0,x1,y1) dünya. fn(tv) boyar."""
    x0, y0, x1, y1 = kutu
    yol = os.path.join(CACHE, f'{ad}.png')
    meta = os.path.join(CACHE, f'{ad}.txt')
    if os.path.exists(yol) and not yenile:
        im = cv2.imread(yol, cv2.IMREAD_UNCHANGED); im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
        ox, oy, o = map(float, open(meta).read().split())
    else:
        tv = Tuval(x1 - x0, y1 - y0, olcek, seed=seed, ox=x0, oy=y0)
        fn(tv)
        if doku: tv.doku(doku, seed=seed + 101)
        im = tv.rgba()
        cv2.imwrite(yol, cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))
        open(meta, 'w').write(f'{x0} {y0} {olcek}')
        ox, oy, o = x0, y0, olcek
    return Katman(ad, im, ox, oy, o, par=par, anim=anim, gorunur=gorunur)
