# Yeni katman önbelleği (firca.Tv) + bükülme (rüzgâr/su) alanları + düzleştirme
import os, numpy as np, cv2, math
from firca import Tv
from motor import Katman, ease, ease_out, lerp
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache2'); os.makedirs(CACHE, exist_ok=True)

def kat(ad, fn, kutu, olcek, seed=0, par=1.0, anim=None, warp=None, gorunur=None, yenile=False, kagit=.020, ton=None):
    x0, y0, x1, y1 = kutu; yol = os.path.join(CACHE, ad + '.png'); meta = os.path.join(CACHE, ad + '.txt')
    if os.path.exists(yol) and os.path.exists(meta) and not yenile:
        im = cv2.cvtColor(cv2.imread(yol, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); ox, oy, o = map(float, open(meta).read().split())
    else:
        tv = Tv(x0, y0, x1, y1, olcek, seed); fn(tv)
        if kagit: tv.kagit(kagit, seed + 5)
        im = tv.rgba(); A = im[..., 3]; yy = np.flatnonzero(A.max(1) > 2); xx = np.flatnonzero(A.max(0) > 2); a0, a1, b0, b1 = yy[0], yy[-1] + 1, xx[0], xx[-1] + 1
        im = im[a0:a1, b0:b1]; ox, oy, o = x0 + b0 / olcek, y0 + a0 / olcek, olcek; tmp = yol + f'.{os.getpid()}.png'; cv2.imwrite(tmp, cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 2]); os.replace(tmp, yol); open(meta, 'w').write(f'{ox} {oy} {o}')
    return Katman(ad, im, ox, oy, o, par=par, anim=anim, warp=warp, gorunur=gorunur, ton=ton)

def kes(k, C, ad=''):
    """Opak katmandan çokgen parçayı (dünya koordinatı) ayrı katman olarak keser."""
    im, o = k.seviyeler[0]; C = np.asarray(C, float); a = max(0, int((C[:, 0].min() - k.ox) * o) - 1); b = max(0, int((C[:, 1].min() - k.oy) * o) - 1); c = int((C[:, 0].max() - k.ox) * o) + 3; d = int((C[:, 1].max() - k.oy) * o) + 3
    p = im[b:d, a:c]; M = np.zeros(p.shape[:2], np.uint8); cv2.fillPoly(M, [np.round((C - (k.ox + a / o, k.oy + b / o)) * o * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); al = p[..., 3].astype(np.float32); rgb = np.where(al[..., None] > 0, p[..., :3] * 255.0 / np.maximum(al, 1)[..., None], 0).clip(0, 255); q = Katman(ad or k.ad + '_kes', np.dstack([rgb, al * (M / 255.0)]).astype(np.uint8), k.ox + a / o, k.oy + b / o, o, par=k.par, kirp=False); return q

def duzle(L, kutu, olcek=1.0, zemin=(.6, .75, .85)):
    """Katmanları paralaks yok sayarak tek RGB resme indirger. Dönen: (resim float 0..1, örnekleyici fn(x,y))."""
    x0, y0, x1, y1 = kutu; W, H = int((x1 - x0) * olcek), int((y1 - y0) * olcek); F = np.zeros((H, W, 3), np.float32); F[:] = zemin
    for k in L:
        if isinstance(k, tuple): continue
        im, o = k.seviyeler[0]
        for q in k.seviyeler:
            if olcek / q[1] >= .6: im, o = q; break
        M = np.float64([[olcek / o, 0, (k.ox - x0) * olcek], [0, olcek / o, (k.oy - y0) * olcek]]); s = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255; F = F * (1 - s[..., 3:]) + s[..., :3]
    B = cv2.GaussianBlur(F, (0, 0), 2.2 * olcek)
    def ornek(x, y):
        u = np.clip((np.asarray(x) - x0) * olcek, 0, W - 1).astype(int); v = np.clip((np.asarray(y) - y0) * olcek, 0, H - 1).astype(int); return B[v, u]
    return F, ornek

# --------------------------------------------------------------- hareket alanları
def esinti(t, ani=()):
    """Rüzgâr şiddeti 0..1+: sürekli dalgalanma + ani esintiler [(t0, güç[, süre])]."""
    r = .30 + .12 * math.sin(t * .83) + .08 * math.sin(t * 1.9 + 1.2)
    for a in ani:
        t0, g = a[0], a[1]; s = a[2] if len(a) > 2 else 2.2; u = (t - t0) / s
        if 0 < u < 1: r += g * ease(min(1, u / .28)) * (1 - ease(max(0, (u - .35) / .65)))
    return r

KZ = dict(agac=1.9, his=2.1, ot=2.3, su=2.0, govde=1.55)      # 2. vites canlılık kazançları (kz=1 → ham)
def agac_warp(kok, boy, gen=5.0, hisirti=1.0, faz=0.0, ani=(), hiz=1.0, kz=None):
    gen = gen * (kz or KZ['agac']); hisirti = hisirti * (kz or KZ['his'])
    """Ağaç/taç: kökte sabit, tepeye doğru artan salınım + yaprak hışırtısı."""
    def w(t):
        r = esinti(t, ani); a = gen * (.55 + .9 * r); s1 = math.sin(t * 1.35 * hiz + faz); s2 = math.sin(t * 2.3 * hiz + faz * 1.7 + 1)
        def f(X, Y):
            h = np.clip((kok[1] - Y) / boy, 0, 1.3) ** 1.6; dx = h * a * (.55 * s1 + .25 * s2 + .9 * (r - .3)) + h * a * .35 * np.sin(X * .021 - t * 2.1 * hiz + faz); dy = h * a * .22 * np.sin(X * .024 + t * 1.8 * hiz + faz + 2)
            q = hisirti * (.55 + .8 * r) * np.minimum(1, h * 4); dx = dx + q * np.sin(X * .13 + Y * .07 + t * 5.3) * np.sin(Y * .11 - X * .05 + t * 3.1); dy = dy + q * .7 * np.sin(X * .10 - Y * .12 - t * 4.4) * np.sin(X * .06 + t * 2.7)
            return dx, dy
        return f
    return w

def cayir_warp(y_ufuk, k=.012, ani=(), hiz=1.0, kz=None, tavan=5.2):
    k = k * (kz or KZ['ot'])
    """Ot dalgası: perspektifle büyüyen, soldan sağa yürüyen eğilme."""
    def w(t):
        r = esinti(t, ani)
        def f(X, Y):
            p = np.minimum(np.clip((Y - y_ufuk), 0, 900) * k, tavan); o = np.maximum(.35, (Y - y_ufuk) / 420); return p * (.35 + 1.1 * r) * (np.sin(X / (46 * o) - t * 2.4 * hiz + Y / (30 * o)) * (.55 + .45 * np.sin(X / (210 * o) - t * 1.1 * hiz)) + .6 * (r - .3)), p * .12 * np.sin(X / (38 * o) - t * 2.4)
        return f
    return w

def su_warp(ust_y, k=.020, hiz=1.0, dik=.25, kz=None):
    k = k * (kz or KZ['su'])
    """Su yüzü: satır satır yatay kıpırtı, yaklaştıkça büyür."""
    def w(t):
        def f(X, Y):
            p = np.clip(Y - ust_y, 0, 900); a = np.minimum(.9 + p * k, 12.0); o = 3.2 + p * .055; return a * (np.sin(Y / o + t * 2.0 * hiz + X / 190) * .6 + np.sin(Y / (o * 2.3) - t * 1.3 * hiz + X / 120) * .5), dik * a * np.sin(X / (30 + p * .3) + t * 1.7 * hiz)
        return f
    return w

def govde_warp(kok, boy, gen, faz=0.0, hiz=1.0, ani=(), kz=None):
    gen = gen * (kz or KZ['govde'])
    def w(t):
        r = esinti(t, ani); s = math.sin(t * 1.2 * hiz + faz)
        def f(X, Y): h = np.clip((kok[1] - Y) / boy, 0, 1.4) ** 1.7; return h * gen * (.45 * s + .9 * (r - .3) + .42 * np.sin(X * .017 - t * 2.3 * hiz + faz) + .16 * np.sin(X * .07 + t * 3.7 * hiz)), 0 * X
        return f
    return w
