# Kullanım: python3 kare.py p01 0 3 7.2 [--rehber] [--yazi] [--serit GENISLIK] [--zum x,y,w]
# Kareler: cizimler/<plan>_<t>.png ; --serit: yan yana cizimler/<plan>_serit.jpg (her kare GENISLIK px)
import sys, os, importlib, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor import FW, FH
def main():
    a = sys.argv[1:]; sw = None
    if '--serit' in a: i = a.index('--serit'); sw = int(a[i + 1]); del a[i:i + 2]
    args = [x for x in a if not x.startswith('--')]; rehber = '--rehber' in a; yz = None
    if '--yazi' in a: import yazi; yz = yazi.yazi_bas
    ad = args[0]; ts = [float(x) for x in args[1:]]; m = importlib.import_module(f'planlar.{ad}'); t0 = time.time(); p = m.plan(); t1 = time.time(); S = []; os.makedirs('cizimler', exist_ok=True)
    for t in ts:
        f = p.ciz(t); f = yz(f, t) if yz else f; im = (np.clip(f, 0, 1) * 255).astype(np.uint8).copy()
        if rehber:
            cv2.rectangle(im, (50, 290), (FW - 190, FH - 670), (255, 255, 0), 2)
            for q in (.56, .70): cv2.line(im, (0, int(FH * q)), (FW, int(FH * q)), (255, 0, 255), 2)
        im = im[..., ::-1]
        if sw: S.append(cv2.resize(im, (sw, sw * 16 // 9), interpolation=cv2.INTER_AREA))
        else: cv2.imwrite(f'cizimler/{ad}_{t:06.2f}.png', im)
    if sw: cv2.imwrite(f'cizimler/{ad}_serit.jpg', np.hstack(S), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(ad, 'katman', round(t1 - t0, 1), 's; kare', round((time.time() - t1) / len(ts), 2), 's')
main()
