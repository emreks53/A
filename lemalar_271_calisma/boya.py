# Guaj (opak afiş boyası) fırça motoru — Stil 209 "Elle Boyanmış Animasyon Fonu"
# Katmanlar bir kez boyanır (RGBA, uint8), sonra hareket ettirilir.
import numpy as np, cv2, math

def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)

def mix(a, b, t):
    return a * (1 - t) + b * t

def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1); return t * t * (3 - 2 * t)

def vnoise(h, w, cell, seed, octaves=1):
    """Yumuşak değer gürültüsü, [0,1]."""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        c = max(2, cell / (2 ** o))
        gh, gw = int(h / c) + 3, int(w / c) + 3
        g = r.random((gh, gw)).astype(np.float32)
        big = cv2.resize(g, (int(gw * c), int(gh * c)), interpolation=cv2.INTER_CUBIC)
        out += amp * big[:h, :w]; tot += amp; amp *= 0.5
    out /= tot
    return np.clip((out - out.min()) / (out.max() - out.min() + 1e-6), 0, 1)

class Tuval:
    """Saydam boyama yüzeyi. ölçek: dünya pikseli başına katman pikseli."""
    def __init__(self, w, h, olcek=1.0, seed=0, ox=0.0, oy=0.0):
        self.olcek = olcek; self.ox, self.oy = ox, oy
        self.W, self.H = int(math.ceil(w * olcek)), int(math.ceil(h * olcek))
        self.rgb = np.zeros((self.H, self.W, 3), np.uint8)
        self.a = np.zeros((self.H, self.W), np.float32)
        self.rng = np.random.default_rng(seed)
        self.seed = seed

    # dünya koordinatından katman pikseline
    def P(self, pts):
        return (np.asarray(pts, np.float32) - np.array([self.ox, self.oy], np.float32)) * self.olcek

    def XY(self):
        if not hasattr(self, '_xy'):
            yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
            self._xy = (xx / self.olcek + self.ox, yy / self.olcek + self.oy)
        return self._xy

    def maske_poly(self, pts, titreme=1.6, frek=0.035, seed=None):
        """Elle çekilmiş, hafif dalgalı kenarlı çokgen maskesi (yumuşak kenar)."""
        pts = self.P(pts)
        pts = yeniden_ornekle(pts, 3.0 * self.olcek)
        if titreme > 0:
            pts = el_titremesi(pts, titreme * self.olcek, frek / self.olcek, self.rng if seed is None else np.random.default_rng(seed))
        m = np.zeros((self.H, self.W), np.uint8)
        cv2.fillPoly(m, [np.round(pts * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
        return m.astype(np.float32) / 255.0

    def maske_daireler(self, daireler):
        m = np.zeros((self.H, self.W), np.uint8)
        for (x, y, r) in daireler:
            cv2.circle(m, (int((x - self.ox) * self.olcek * 16), int((y - self.oy) * self.olcek * 16)), int(r * self.olcek * 16), 255, -1, cv2.LINE_AA, shift=4)
        return m.astype(np.float32) / 255.0

    def boya(self, maske, model, aci=0.0, boylar=((14, 46, 1.0), (8, 26, 0.8)), jit=0.05, aci_jit=0.25,
             kenar_sirt=0.10, kil=True, yay=0.15, ust_ust=True, seed=None, kuru=0.0, kapat=1.0):
        """maske (H,W) [0,1]; model: (H,W,3) float RGB 0-255 ya da tek renk; aci: radyan ya da (H,W) alan.
        boylar: (fırça eni, darbe boyu, yoğunluk) dünya pikseliyle. Darbeler opak guaj gibi üst üste biner."""
        rng = np.random.default_rng(self.seed * 7919 + (seed or 0) + 13)
        H, W = self.H, self.W
        if np.ndim(model) == 1:
            model = np.broadcast_to(np.asarray(model, np.float32), (H, W, 3))
        aci_alan = aci if np.ndim(aci) == 2 else None
        lay = np.zeros((H, W, 3), np.uint8)
        # taban: modelin düz dolgusu (darbe arası boşluk kalmasın)
        base = np.clip(model, 0, 255).astype(np.uint8)
        lay[:] = base
        ys, xs = np.nonzero(maske > 0.02)
        if len(ys) == 0:
            return
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        for (en, boy, yog) in boylar:
            en_p, boy_p = en * self.olcek, boy * self.olcek
            ad = max(2.0, en_p * 0.75 / math.sqrt(max(yog, 0.05)))
            gx = np.arange(x0 - boy_p * 0.3, x1 + boy_p * 0.3, ad)
            gy = np.arange(y0 - boy_p * 0.3, y1 + boy_p * 0.3, ad * 0.9)
            GX, GY = np.meshgrid(gx, gy)
            GX = GX + rng.uniform(-ad * 0.5, ad * 0.5, GX.shape)
            GY = GY + rng.uniform(-ad * 0.5, ad * 0.5, GY.shape)
            ix = np.clip(GX.astype(int), 0, W - 1); iy = np.clip(GY.astype(int), 0, H - 1)
            ok = maske[iy, ix] > 0.05
            px, py = GX[ok], GY[ok]
            order = rng.permutation(len(px))
            for k in order:
                x, y = px[k], py[k]
                ixx, iyy = int(np.clip(x, 0, W - 1)), int(np.clip(y, 0, H - 1))
                c = model[iyy, ixx].astype(np.float32)
                c = c * (1 + rng.normal(0, jit)) + rng.normal(0, jit * 6, 3)
                a0 = (aci_alan[iyy, ixx] if aci_alan is not None else aci) + rng.normal(0, aci_jit)
                L = boy_p * rng.uniform(0.6, 1.15); w = max(1, en_p * rng.uniform(0.7, 1.1))
                bend = rng.normal(0, yay)
                n = 5; tt = np.linspace(-0.5, 0.5, n)
                dx, dy = math.cos(a0), math.sin(a0)
                pts = np.stack([x + dx * tt * L - dy * bend * L * (tt ** 2 - 0.25),
                                y + dy * tt * L + dx * bend * L * (tt ** 2 - 0.25)], 1)
                cc = tuple(int(v) for v in np.clip(c, 0, 255))
                cv2.polylines(lay, [np.round(pts * 8).astype(np.int32)], False, cc, int(round(w)), cv2.LINE_AA, shift=3)
                if kil and w >= 3:
                    for j in range(2):
                        off = rng.uniform(-0.38, 0.38) * w
                        f = rng.uniform(0.9, 1.1)
                        c2 = tuple(int(v) for v in np.clip(c * f + rng.normal(0, 3), 0, 255))
                        p2 = pts + np.array([-dy * off, dx * off])
                        p2 = p2[1:-1] if rng.random() < 0.6 else p2
                        cv2.polylines(lay, [np.round(p2 * 8).astype(np.int32)], False, c2, 1, cv2.LINE_AA, shift=3)
        if kuru > 0:
            self._kuru_firca(lay, maske, model, kuru, rng, aci if aci_alan is None else 0.0)
        a_new = np.clip(maske * kapat, 0, 1)
        if kenar_sirt > 0:
            # kenarda boyanın biriktiği ince koyu sırt
            k = max(1, int(1.2 * self.olcek))
            er = cv2.erode((maske > 0.5).astype(np.uint8), np.ones((2 * k + 1, 2 * k + 1), np.uint8))
            sirt = np.clip((maske > 0.5).astype(np.float32) - er, 0, 1)
            sirt = cv2.GaussianBlur(sirt, (0, 0), 0.8 * self.olcek)
            lay = (lay.astype(np.float32) * (1 - kenar_sirt * sirt[..., None])).astype(np.uint8)
        self._yapistir(lay, a_new)

    def _kuru_firca(self, lay, maske, model, miktar, rng, aci):
        """Işıklı yüzlerde kuru fırça: kesik kesik, kıl izli açık darbeler."""
        H, W = self.H, self.W
        lum = model.mean(2)
        ys, xs = np.nonzero((maske > 0.5) & (lum > np.percentile(lum[maske > 0.5], 70)))
        if len(ys) == 0: return
        n = int(len(ys) / (60 * self.olcek ** 2) * miktar)
        idx = rng.choice(len(ys), size=min(n, len(ys)), replace=False)
        for k in idx:
            x, y = xs[k], ys[k]
            c = np.clip(model[y, x] * 1.12 + 10, 0, 255)
            a0 = aci + rng.normal(0, 0.3); L = rng.uniform(8, 20) * self.olcek
            dx, dy = math.cos(a0), math.sin(a0)
            for j in range(rng.integers(3, 6)):
                off = rng.uniform(-3, 3) * self.olcek; s0 = rng.uniform(-0.5, 0.1); s1 = rng.uniform(0.0, 0.5)
                p = np.array([[x + dx * s0 * L - dy * off, y + dy * s0 * L + dx * off],
                              [x + dx * s1 * L - dy * off, y + dy * s1 * L + dx * off]])
                cv2.polylines(lay, [np.round(p * 8).astype(np.int32)], False, tuple(int(v) for v in c), 1, cv2.LINE_AA, shift=3)

    def _yapistir(self, lay, a_new):
        """Opak guaj: yeni katman eskinin üstüne biner."""
        an = a_new[..., None]
        out = self.rgb.astype(np.float32) * self.a[..., None] * (1 - an) + lay.astype(np.float32) * an
        a = self.a + a_new * (1 - self.a)
        self.rgb = np.clip(out / np.maximum(a[..., None], 1e-4), 0, 255).astype(np.uint8)
        self.a = a

    def duz(self, maske, renk):
        lay = np.empty((self.H, self.W, 3), np.uint8); lay[:] = np.clip(renk, 0, 255).astype(np.uint8)
        self._yapistir(lay, maske)

    def cizgi(self, pts, en, renk, alfa=1.0, incel=True, seed=None):
        """Uçlara doğru incelen tek fırça çizgisi (dal, sap, kontur)."""
        rng = np.random.default_rng(seed if seed is not None else self.rng.integers(1 << 30))
        pts = yeniden_ornekle(self.P(pts), 2.0 * self.olcek)
        n = len(pts)
        m = np.zeros((self.H, self.W), np.float32)
        lay = np.empty((self.H, self.W, 3), np.uint8); lay[:] = np.clip(renk, 0, 255).astype(np.uint8)
        for i in range(n - 1):
            t = i / max(1, n - 2)
            w = en * self.olcek * (math.sin(math.pi * min(1, t * 1.0 + 0.08)) ** 0.5 if incel else 1.0)
            w *= rng.uniform(0.9, 1.08)
            cv2.line(m, tuple(np.round(pts[i] * 8).astype(int)), tuple(np.round(pts[i + 1] * 8).astype(int)), 1.0,
                     max(1, int(round(w))), cv2.LINE_AA, shift=3)
        self._yapistir(lay, np.clip(m, 0, 1) * alfa)

    def doku(self, guc=0.05, seed=1):
        """İnce karton dokusu: kalıcı (her karede yeniden üretilmez)."""
        n = vnoise(self.H, self.W, 2.2 * self.olcek, seed, 2) - 0.5
        n2 = vnoise(self.H, self.W, 30 * self.olcek, seed + 1, 1) - 0.5
        f = 1 + guc * n * 1.2 + guc * 0.6 * n2
        self.rgb = np.clip(self.rgb.astype(np.float32) * f[..., None], 0, 255).astype(np.uint8)

    def rgba(self):
        return np.dstack([self.rgb, np.clip(self.a * 255, 0, 255).astype(np.uint8)])


def yeniden_ornekle(pts, adim):
    pts = np.asarray(pts, np.float32)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < 1e-6: return pts
    n = max(2, int(L[-1] / adim))
    s = np.linspace(0, L[-1], n)
    return np.stack([np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])], 1)

def el_titremesi(pts, amp, frek, rng):
    n = len(pts)
    d = np.gradient(pts, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-6
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    ph = rng.uniform(0, 6.28, 3)
    off = amp * (0.6 * np.sin(s * frek * 6.28 + ph[0]) + 0.3 * np.sin(s * frek * 2.1 * 6.28 + ph[1]) + 0.25 * np.sin(s * frek * 0.43 * 6.28 + ph[2]))
    return pts + nrm * off[:, None]

def bezier(p, n=40):
    """Catmull-Rom ile kontrol noktalarından düzgün eğri."""
    p = np.asarray(p, np.float32)
    if len(p) < 3: return p
    P = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(2, n // (len(p) - 1)), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-1])
    return np.array(out, np.float32)

def kapali_bezier(p, n=80):
    p = np.asarray(p, np.float32)
    P = np.vstack([p[-1], p, p[0], p[1]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(2, n // len(p)), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out, np.float32)

# ---- gölgeleme modelleri ----
def kure_lobu_isik(tv, loblar, isik=(0.55, -0.6, 0.58)):
    """loblar: (x,y,r) dünya; yükseklik alanı = kürelerin en büyüğü; normal·ışık."""
    H, W = tv.H, tv.W
    hgt = np.zeros((H, W), np.float32); idm = np.full((H, W), -1, np.int32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for i, (x, y, r) in enumerate(loblar):
        x, y, r = (x - tv.ox) * tv.olcek, (y - tv.oy) * tv.olcek, r * tv.olcek
        x0, x1 = int(max(0, x - r)), int(min(W, x + r + 1)); y0, y1 = int(max(0, y - r)), int(min(H, y + r + 1))
        if x1 <= x0 or y1 <= y0: continue
        d2 = (xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2
        h = np.sqrt(np.clip(r * r - d2, 0, None))
        sub = hgt[y0:y1, x0:x1]; m = h > sub
        sub[m] = h[m]
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), 1.5 * tv.olcek))
    nz = np.ones_like(gx); n = np.stack([-gx, -gy, nz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array(isik, np.float32); L /= np.linalg.norm(L)
    sh = np.clip((n * L).sum(-1), 0, 1)
    # kıvrım gölgesi
    ao = cv2.GaussianBlur(hgt, (0, 0), 10 * tv.olcek); ao = np.clip(1 - (ao - hgt) / (12 * tv.olcek + 1e-6), 0.4, 1)
    return hgt, sh * ao

def renk_rampa(t, renkler, duraklar=None):
    renkler = [hexrgb(c) if isinstance(c, str) else np.asarray(c, np.float32) for c in renkler]
    if duraklar is None: duraklar = np.linspace(0, 1, len(renkler))
    t = np.clip(t, 0, 1); out = np.zeros(t.shape + (3,), np.float32)
    for i in range(len(renkler) - 1):
        a, b = duraklar[i], duraklar[i + 1]
        m = (t >= a) & (t <= b)
        u = ((t[m] - a) / (b - a + 1e-9))[:, None]
        out[m] = renkler[i] * (1 - u) + renkler[i + 1] * u
    out[t < duraklar[0]] = renkler[0]; out[t > duraklar[-1]] = renkler[-1]
    return out

def yukseklik(tv, daireler):
    H, W = tv.H, tv.W
    hgt = np.zeros((H, W), np.float32)
    for (x, y, r) in daireler:
        x, y, r = (x - tv.ox) * tv.olcek, (y - tv.oy) * tv.olcek, r * tv.olcek
        x0, x1 = int(max(0, x - r)), int(min(W, x + r + 1)); y0, y1 = int(max(0, y - r)), int(min(H, y + r + 1))
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        h = np.sqrt(np.clip(r * r - (xx - x) ** 2 - (yy - y) ** 2, 0, None))
        sub = hgt[y0:y1, x0:x1]; np.maximum(sub, h, out=sub)
    return hgt

def normal_isik(tv, hgt, isik, blur=1.5):
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), blur * tv.olcek))
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array(isik, np.float32); L /= np.linalg.norm(L)
    return np.clip((n * L).sum(-1), 0, 1)
