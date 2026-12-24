# Kapanış: kullanıcının kendi fotoğrafı (çiçekli meyve bahçesi, elde Lem'alar ve Kur'an-ı Kerim) + künye.
# KULLANICI KURALI (2026-12-24): fotoğraf hiç değiştirilmeden kullanılır — renk, ton, bulanıklık, gren, rötuş yok; yalnız kareye ölçeklenir ve çok yavaş yakınlaşılır.
import os, numpy as np, cv2, json
W = os.path.dirname(os.path.abspath(__file__))
from motor import FW, FH, ease

GORSEL = os.path.join(W, 'kapanis_ozgun.png')     # kullanıcının dosyası, birebir (941x1672)

# Ortam (müzik yok): bahar bahçesinin hafif esintisi ve çok kısık yaprak hışırtısı; sonda yumuşakça söner.
SES_OLAYLARI = []
SES_ORTAM = [(104.8, 110.4, 'ruzgar_esinti', -16.0, 0.22, {'gir': 1.0, 'cik': 2.0}), (104.8, 110.4, 'yaprak_hisirti', -17.5, 0.22, {'gir': 1.0, 'cik': 2.0})]
KUNYE_BAS = 1.12                      # sn, kapanış başından: künyenin ilk satırı (fotoğraf tam yerleştikten sonra)
KUNYE_Y = [708, 802, 872, 940]        # çayırın sakin bölümü, kitapların üstü (hiçbir satır kitaplara değmez)
SIS = np.array([0.565, 0.620, 0.615], np.float32)      # geçişteki düz sis tonu (yağmur havasının rengi)

class Kapanis:
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        im = cv2.cvtColor(cv2.imread(GORSEL), cv2.COLOR_BGR2RGB); h, w = im.shape[:2]
        o = 2.0 * max(FW / w, FH / h)                  # kareyi doldurur (taşan pay birkaç piksel); 2 kat büyük tutulur ki yavaş yakınlaşma titremesin
        self.im = np.clip(cv2.resize(im, (int(round(w * o)), int(round(h * o))), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255.0, 0, 1)
        import yazi; self.kunye = yazi.kunye_bas

    def foto(self, t):
        u = (t - self.t0) / (self.t1 - self.t0); z = (1.0 + 0.045 * ease(u)) / 2.0; H, Wd = self.im.shape[:2]
        M = np.array([[z, 0, FW / 2 - z * Wd / 2], [0, z, FH / 2 - z * H / 2]], np.float32)
        return cv2.warpAffine(self.im, M, (FW, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def ciz(self, t):
        f = self.foto(t)
        return self.kunye(f, self.t0 + KUNYE_BAS, t, KUNYE_Y) if self.kunye else f

_SISLI = None
def _sis(once):
    """Yağmurlu sahnenin yalnız ışığını taşıyan yumuşak sis (biçim seçilmez, kare boş da görünmez)."""
    global _SISLI
    if _SISLI is None:
        g = cv2.GaussianBlur(cv2.resize(once(), (27, 48), interpolation=cv2.INTER_AREA), (0, 0), 3.0); g = cv2.resize(g, (FW, FH), interpolation=cv2.INTER_CUBIC); r = np.random.default_rng(3)
        n = sum(cv2.resize(r.normal(0, 1, (int(FH / b), int(FW / (b * 2.4)))).astype(np.float32), (FW, FH), interpolation=cv2.INTER_CUBIC) * k for b, k in ((190, .016), (90, .010)))      # yatay, çok hafif sis kümeleri
        _SISLI = (SIS * .62 + g * .38 + n[..., None] + r.uniform(-.002, .002, (FH, FW, 1)).astype(np.float32)).astype(np.float32)
    return _SISLI

def gecis(once, sonra, t):
    """Plan sonu sise gömülür, fotoğraf sisin içinden belirir. İki görüntü hiçbir karede üst üste görünmez (kıyının çamuru kitapların üstüne binmez). once/sonra: fonksiyon; t: kapanış başından sn."""
    yum = lambda q: (lambda q: q * q * (3 - 2 * q))(float(np.clip(q, 0, 1))); a = yum(t / .42); b = yum((t - .37) / .57); f = _sis(once)
    if a < 1: f = once() * (1 - a) + f * a
    return f * (1 - b) + sonra() * b if b > 0 else f
