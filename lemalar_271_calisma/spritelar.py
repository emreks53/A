# Küçük boyalı sprite'lar (parçacıklar): çiçek yaprağı, sonbahar yaprağı, kuş, su ışıltısı, yağmur
import numpy as np, cv2, math
from boya import Tuval, hexrgb, kapali_bezier, bezier, mix
from katmanlar import katman

def _yaprak(tv, renk, renk2, en=1.0, boy=1.0, seed=0):
    k = np.array([(0, -9), (5, -4), (5.5, 3), (0, 9), (-5.5, 3), (-5, -4)]) * (en, boy) + (12, 12)
    m = tv.maske_poly(kapali_bezier(k, 40), titreme=0.2)
    xx, yy = tv.XY()
    model = mix(hexrgb(renk2), hexrgb(renk), np.clip((xx - 6) / 12, 0, 1)[..., None])
    tv.boya(m, model, aci=math.pi / 2, boylar=((2.2, 6, 1.0),), jit=0.02, kenar_sirt=0.05, seed=seed)

def cicek_yapraklari():
    """Çiçek yaprağı sprite'ları (4 çeşit)."""
    out = []
    renk = [('#FBE7EC', '#E9B3C3'), ('#F6D3DD', '#D99AB0'), ('#FFF4F2', '#EFC6D1'), ('#F3C4D2', '#C98AA2')]
    for i, (a, b) in enumerate(renk):
        out.append(katman(f'spr_petal{i}', lambda tv, a=a, b=b, i=i: _yaprak(tv, a, b, 0.8, 0.7, i), (0, 0, 24, 24), 3.0, seed=i, doku=0))
    return out

def sonbahar_yapraklari():
    out = []
    renk = [('#D9963E', '#A8662C'), ('#C7782F', '#8E4F24'), ('#E3B25A', '#B07A34'), ('#B5612A', '#7E3F1E')]
    for i, (a, b) in enumerate(renk):
        out.append(katman(f'spr_leaf{i}', lambda tv, a=a, b=b, i=i: (_yaprak(tv, a, b, 1.0, 1.1, i + 10),
                   tv.cizgi(np.array([(12, 3), (12, 21)]), 0.8, hexrgb(b) * 0.8, alfa=0.7)), (0, 0, 24, 24), 3.0, seed=i + 10, doku=0))
    return out

def _kus(tv, kanat, seed=0, renk='#4A4642'):
    c = hexrgb(renk)
    govde = np.array([(-10, 0), (-4, -3.5), (5, -3), (10, -1), (6, 2.5), (-4, 3)]) + (20, 16)
    tv.boya(tv.maske_poly(kapali_bezier(govde, 40), titreme=0.15), c, aci=0, boylar=((2, 6, 1.0),), jit=0.02, kenar_sirt=0, seed=seed)
    bas = np.array([(6, -4.5), (10, -5), (12, -2), (9, 0), (6, -1)]) + (20, 16)
    tv.boya(tv.maske_poly(kapali_bezier(bas, 30), titreme=0.1), c * 0.95, aci=0, boylar=((1.5, 4, 1.0),), jit=0.02, kenar_sirt=0, seed=seed + 1)
    tv.cizgi(np.array([(32.5, 13.5), (35, 14)]), 1.2, hexrgb('#C9A15A'))   # gaga
    kuyruk = np.array([(-9, -1), (-16, -3), (-17, 1), (-9, 2)]) + (20, 16)
    tv.boya(tv.maske_poly(kuyruk, titreme=0.1), c * 0.85, aci=0, boylar=((1.5, 4, 1.0),), jit=0.02, kenar_sirt=0, seed=seed + 2)
    if kanat == 'yukari':
        k = np.array([(-3, -2), (2, -14), (6, -12), (4, -2)]) + (20, 16)
    elif kanat == 'asagi':
        k = np.array([(-3, 1), (1, 12), (5, 11), (4, 1)]) + (20, 16)
    else:   # konmuş: kanat gövdeye kapalı
        k = np.array([(-6, -2), (4, -3), (3, 1), (-7, 1)]) + (20, 16)
    tv.boya(tv.maske_poly(kapali_bezier(k, 30), titreme=0.1), c * 0.78, aci=1.2, boylar=((1.6, 5, 1.0),), jit=0.02, kenar_sirt=0, seed=seed + 3)

def kuslar():
    return {k: katman(f'spr_kus_{k}', lambda tv, k=k: _kus(tv, k), (0, 0, 40, 32), 3.0, doku=0) for k in ('yukari', 'asagi', 'kon')}

def isilti():
    """Su üstünde ince yatay ışık darbesi."""
    def f(tv):
        tv.cizgi(np.array([(3, 4), (12, 3.6), (25, 4)]), 1.6, hexrgb('#EAF6FB'), alfa=0.9)
    return katman('spr_isilti', f, (0, 0, 28, 8), 3.0, doku=0)

def yagmur():
    def f(tv):
        tv.cizgi(np.array([(3, 2), (5, 40)]), 1.3, hexrgb('#DDE6EC'), alfa=0.55)
    return katman('spr_yagmur', f, (0, 0, 8, 44), 2.0, doku=0)

# deterministik parçacık yardımcıları
def rng_list(n, seed):
    r = np.random.default_rng(seed)
    return r

class Parcacik:
    """Basit, deterministik parçacık: t -> konum/dönüş."""
    def __init__(self, sprite, t0, t1, yol, rot=None, alpha=None, olcek=1.0):
        self.sprite, self.t0, self.t1, self.yol, self.rot, self.alpha, self.olcek = sprite, t0, t1, yol, rot, alpha, olcek
