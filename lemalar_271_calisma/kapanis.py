# Kapanış: fotoğraf gerçekliğinde okuma köşesi (kullanıcının Shutterstock görseli) + künye.
import os, numpy as np, cv2, json
W = os.path.dirname(os.path.abspath(__file__))
from motor import FW, FH, ease

GORSEL = os.path.join(W, 'kapanis.jpg')     # kullanıcıdan gelecek görsel (9:16'ya kırpılmış, ≥1080x1920)

# Ortam (müzik yok): akşam gölünün çok kısık suyu ve pencere önü havası; sonda yumuşakça söner.
SES_OLAYLARI = []
SES_ORTAM = [(104.8, 110.4, 'su_ortam', -14.0, 0.30, {'cik': 2.0}), (104.8, 110.4, 'ruzgar_esinti', -18.5, 0.15, {'gir': 1.2, 'cik': 2.0})]

class Kapanis:
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        if not os.path.exists(GORSEL):
            raise FileNotFoundError('kapanis.jpg yok — kullanıcının Shutterstock görseli bekleniyor')
        im = cv2.cvtColor(cv2.imread(GORSEL), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        h, w = im.shape[:2]
        s = max(FW * 1.06 / w, FH * 1.06 / h)          # %5 yakınlaşma payı
        self.im = cv2.resize(im, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_AREA)
        rng = np.random.default_rng(7)
        self.gren = [rng.normal(0, 1, (FH // 2, FW // 2)).astype(np.float32) for _ in range(6)]
        try:
            import yazi; self.kunye = yazi.kunye_bas
        except Exception:
            self.kunye = None
        k = json.load(open(os.path.join(W, 'yazi', 'kunye.json'))) if os.path.exists(os.path.join(W, 'yazi', 'kunye.json')) else None
        self.k = k

    def ciz(self, t):
        u = (t - self.t0) / (self.t1 - self.t0)
        z = 1.0 + 0.045 * ease(u)                       # çok yavaş yakınlaşma
        H, Wd = self.im.shape[:2]
        sw, sh = FW * (Wd / (FW * 1.06)) / z, FH * (H / (FH * 1.06)) / z
        cx, cy = Wd / 2, H / 2
        M = np.array([[FW / sw, 0, -(cx - sw / 2) * FW / sw], [0, FH / sh, -(cy - sh / 2) * FH / sh]], np.float32)
        f = cv2.warpAffine(self.im, M, (FW, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        g = cv2.resize(self.gren[int(t * 24) % 6], (FW, FH), interpolation=cv2.INTER_LINEAR)
        f = np.clip(f + g[..., None] * 0.012, 0, 1)
        # plan sonundan yumuşak geçiş: ilk 0,8 sn siyahtan değil, fotoğraf doğrudan (kesme) — giriş render'da çapraz geçişle yapılır
        if self.kunye is not None:
            f = self.kunye(f, self.t0 + 0.9, t, None)
        return f
