# Kapanış: fotoğraf gerçekliğinde kitaplar sahnesi (kullanıcının kendi görseli: çiçekli meyve bahçesi) + künye.
import os, numpy as np, cv2, json
W = os.path.dirname(os.path.abspath(__file__))
from motor import FW, FH, ease

GORSEL = os.path.join(W, 'kapanis.jpg')     # kullanıcıdan gelecek görsel (9:16'ya kırpılmış, ≥1080x1920)

# Ortam (müzik yok): bahar bahçesinin hafif esintisi ve çok kısık yaprak hışırtısı; sonda yumuşakça söner.
SES_OLAYLARI = []
SES_ORTAM = [(104.8, 110.4, 'ruzgar_esinti', -16.0, 0.22, {'gir': 1.0, 'cik': 2.0}), (104.8, 110.4, 'yaprak_hisirti', -17.5, 0.22, {'gir': 1.0, 'cik': 2.0})]
KITAP_BAS, KITAP_SURE, KUNYE_BAS = 0.52, 0.55, 1.12        # sn, kapanış başından: kitapların belirmesi; künyenin ilk satırı
KUNYE_Y = [634, 748, 834, 920]        # çayırın sakin bölümü, kitapların üstü (hiçbir satır kitaplara değmez)

class Kapanis:
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        if not os.path.exists(GORSEL):
            raise FileNotFoundError('kapanis.jpg yok — kullanıcının Shutterstock görseli bekleniyor')
        im = cv2.cvtColor(cv2.imread(GORSEL), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        h, w = im.shape[:2]
        s = max(FW * 1.06 / w, FH * 1.06 / h)          # %5 yakınlaşma payı
        self.im = cv2.resize(im, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_AREA)
        # aynı bahçenin kitapsız hâli (kap/bahce.py): kıyı sahnesi önce buna dönüşür, kitaplar ancak o tamamen kaybolunca belirir
        oku = lambda ad: cv2.resize(cv2.cvtColor(cv2.imread(os.path.join(W, ad)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0, (self.im.shape[1], self.im.shape[0]), interpolation=cv2.INTER_AREA)
        self.bahce, self.bahce_y = oku('bahce.jpg'), oku('bahce_y.jpg')      # _y: kitapların silueti içinde çimen yumuşamış (desen kapaktan görünmez)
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
        v = float(np.clip((t - self.t0 - KITAP_BAS) / KITAP_SURE, 0, 1)); yum = lambda q: q * q * (3 - 2 * q); a, b = yum(v), yum(min(1.0, v / 0.45))
        al = lambda im: cv2.warpAffine(im, M, (FW, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if v >= 1: f = al(self.im)
        elif v <= 0: f = al(self.bahce)
        else: f = (al(self.bahce) * (1 - b) + al(self.bahce_y) * b) * (1 - a) + al(self.im) * a
        g = cv2.resize(self.gren[int(t * 24) % 6], (FW, FH), interpolation=cv2.INTER_LINEAR)
        f = np.clip(f + g[..., None] * 0.012, 0, 1)
        # giriş: render.GECIS süresince kıyı sahnesi kitapsız bahçeye dönüşür; kitaplar ve eller ancak bundan sonra yumuşakça belirir
        if self.kunye is not None:
            f = self.kunye(f, self.t0 + KUNYE_BAS, t, KUNYE_Y)
        return f
