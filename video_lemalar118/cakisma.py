# cakisma.py — geometrik çakışma taraması (0.1 sn adımlarla):
#  1) bulut kurdelesi × minare tepesi / kubbe alemi (haç-terazi silüeti, alemin önünden geçiş)
#  2) bulut kurdelesi × taç kapının korniş köşesi (teğet; kapıya takılı kanca gibi)
#  3) hurma tacı × adamın başı (başın çevresinde hale gibi açılan yapraklar)
# kullanım: python3 cakisma.py [sahne_no ...]
import sys, numpy as np
import sahneler as S
from motor import Dugum
from figur import Figur

RAVZA = {  # sahne: [(D, cx, by, s, minareli)]  — katman (yazar) koordinatında
    2: [(1000, 540, 1000, 1.0, True)],
    4: [(S.RV4['D'], S.RV4['x'], S.RV4['y'], S.RV4['s'], True)],
    5: [(S.RV5['D'], S.RV5['x'], S.RV5['y'], S.RV5['s'], True)],
    6: [(S.RV5['D'], S.RV5['x'], S.RV5['y'], S.RV5['s'], True)],
    7: [(1000, 540, 962, 0.92, True)],
    8: [(2000, 545, 800, 0.30, True)],
}

def ravza_hedefleri(D, cx, by, s, minareli):
    h = []
    if minareli:
        W = 520 * s; mx = cx - W * 0.5 - 4 * s; mh = 640 * s; mw = 46 * s
        h.append(('minare tepesi', D, mx - mw * 1.2, by - mh * 1.08, mx + mw * 1.2, by - mh * 0.74))
    ky = by - 254 * s - 250 * s
    h.append(('kubbe alemi', D, cx - 34 * s, ky - 80 * s, cx + 34 * s, ky + 30 * s))
    return h

def kutu_ekran(sh, D, x0, y0, x1, y1, t):
    a = sh.ekran(D, x0, y0, t); b = sh.ekran(D, x1, y1, t)
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

def kesisir(a, b, pay=0):
    return a[0] - pay < b[2] and b[0] - pay < a[2] and a[1] - pay < b[3] and b[1] - pay < a[3]

def bulutlar(sh, t):
    out = []
    for D, kat in sh.katmanlar:
        if D != 5000: continue
        for d in kat.cocuklar:
            sp = d.sp
            if sp is None: continue
            x = d.x(t) if callable(d.x) else d.x; y = d.y(t) if callable(d.y) else d.y
            w = sp.arr.shape[1] / sp.res; hh = sp.arr.shape[0] / sp.res
            lx0 = x + sp.ox - sp.pivot[0]; ly0 = y + sp.oy - sp.pivot[1]
            # kurdelenin dolu kısmı: dikeyde ortadaki %60
            out.append(kutu_ekran(sh, D, lx0, ly0 + hh * 0.2, lx0 + w, ly0 + hh * 0.8, t))
    return out

def figur_kokleri(sh):
    """(D, düğüm, ayakta_mi) — kökün doğrudan çocuklarından birinin sprite'ı bir Figur parçasıysa"""
    govde, diz = set(), set()
    for f in S._FIG.values():
        if hasattr(f, 'govde'): govde.add(id(f.govde))
        if hasattr(f, 'diz'): diz.add(id(f.diz))
    out = []
    def gez(D, d):
        for c in d.cocuklar:
            ids = [id(cc.sp) for cc in c.cocuklar if cc.sp is not None]
            if any(i in govde for i in ids): out.append((D, c, True))
            elif any(i in diz for i in ids): out.append((D, c, False))
            else: gez(D, c)
    for D, kat in sh.katmanlar:
        gez(D, kat)
    return out

def hurmalar(sh):
    out = []
    def gez(D, d):
        for c in d.cocuklar:
            if c.sp is not None and c.sp.arr is not None:
                # hurma sprite kutusu: x ±0.62h, y -1.48h..4  → h kutudan
                w = c.sp.arr.shape[1] / c.sp.res; hh = c.sp.arr.shape[0] / c.sp.res
                h = w / 1.24
                if abs((hh - 4) / 1.48 - h) < 2 and c.sp.ox < 0:
                    out.append((D, c, h))
            gez(D, c)
    for D, kat in sh.katmanlar:
        gez(D, kat)
    return out

def v(a, t): return a(t) if callable(a) else a

def tara(i):
    S.OLAY.clear()
    sh = S.SAHNELER[i - 1]()
    t0, t1 = sh.t0, sh.t1
    hed = []
    for r in RAVZA.get(i, []):
        hed += ravza_hedefleri(*r)
    kor = []
    if i == 9:
        for D, kat in sh.katmanlar:
            if D == 4900 and kat.cocuklar:
                d = kat.cocuklar[0]; hed += ravza_hedefleri(4900, d.x, d.y, 0.68, False)
    if i in (1, 9, 10, 11):
        for cxk in (S.KX - 226, S.KX + 226):
            kor.append(('kapı korniş köşesi', 1000, cxk - 30, S.G - 640 - 60, cxk + 30, S.G - 640 + 24))
    figs = figur_kokleri(sh); hur = hurmalar(sh)
    bulgular = {}
    for t in np.arange(t0, t1 - 1e-6, 0.1):
        bl = bulutlar(sh, t)
        for (ad, D, x0, y0, x1, y1) in hed + kor:
            kb = kutu_ekran(sh, D, x0, y0, x1, y1, t)
            if kb[2] < 0 or kb[0] > 1080 or kb[3] < 0 or kb[1] > 1920: continue
            for j, b in enumerate(bl):
                if kesisir(kb, b, pay=6):
                    bulgular.setdefault((ad, j), []).append(round(t, 1))
        for (Df, fd, ayakta) in figs:
            if t < fd.t0 or t >= fd.t1: continue
            sc = v(fd.sc, t); fx = v(fd.x, t); fy = v(fd.y, t)
            hx, hy = (8, -385) if ayakta else (8, -263)
            if fd.flip: hx = -hx
            bx, by_ = S_ekran = sh.ekran(Df, fx + sc * hx, fy + sc * hy, t)
            br = 46 * sc * sh.matris(Df, t)[0]
            if not (0 <= bx <= 1080 and 0 <= by_ <= 1920): continue
            for (Dh, hd, h) in hur:
                px, py = v(hd.x, t), v(hd.y, t)
                cx_, cy_ = sh.ekran(Dh, px, py - h * 1.0, t)
                cr = 0.55 * h * sh.matris(Dh, t)[0]
                dd = np.hypot(bx - cx_, by_ - cy_)
                if dd < cr + br * 0.6:
                    bulgular.setdefault(('hurma tacı × baş', round(px)), []).append(round(t, 1))
    print(f'sahne {i} ({t0}–{t1}): figür {len(figs)}, hurma {len(hur)}, hedef {len(hed) + len(kor)}')
    for k, ts in sorted(bulgular.items(), key=lambda kv: kv[1][0]):
        print(f'   {k[0]:22s} #{k[1]}: {ts[0]}–{ts[-1]} ({len(ts)} örnek)')
    return bulgular

if __name__ == '__main__':
    ns = [int(a) for a in sys.argv[1:]] or list(range(1, 12))
    for i in ns:
        tara(i)
