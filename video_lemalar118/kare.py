# kare.py — seçili anların tam boy karelerini üretir: python3 kare.py 1:0,3.0,6.5 2:9.5 ...
import sys, time, numpy as np, skia
from PIL import Image
import sahneler as S
from yazi import Manalar
from motor import W, H
man = Manalar()
for arg in sys.argv[1:]:
    i, ts = arg.split(':'); i = int(i)
    t0 = time.time(); sh = S.SAHNELER[i - 1](); print('sahne', i, 'kuruldu', round(time.time() - t0, 1), 'sn')
    for t in map(float, ts.split(',')):
        surf = skia.Surface(W, H); cv = surf.getCanvas(); cv.clear(skia.Color(0, 0, 0))
        t1 = time.time(); sh.ciz_ince(cv, t); man.ciz(cv, t)
        arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        Image.fromarray(arr[..., :3]).save(f'test/k{i:02d}_{t:05.2f}.png')
        print('  ', t, round(time.time() - t1, 3), 'sn/kare')
