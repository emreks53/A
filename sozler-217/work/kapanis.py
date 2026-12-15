# kapanis.py — fotoğraf gerçekliğinde kapanış: çok yavaş yakınlaşma (%4) + ince film greni. Sahte ışık/parıltı yok.
import os, numpy as np, cv2
import zaman as Z

FOTO = os.environ.get('KAPANIS_FOTO', '../kapanis/kapanis_9x16.png')
# künyenin yeri (fotoğrafa göre ayarlanır): y_top = ilk satırın üstü
KUNYE_YER = dict(y_top=610)                  # vadi/dağ bandı (gökyüzü ve bulutlar çok açık)
ZOOM = 0.04
W, H = 1080, 1920

def _srgb_to_lin(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)

class Kapanis:
    def __init__(self, path=FOTO, yer_tutucu=False):
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if im is None and yer_tutucu:          # yalnız önizleme: düz sıcak zemin (teslimde asla)
            im = np.zeros((1920, 1080, 3), np.uint8); im[:] = (70, 100, 130)
        if im is None: raise FileNotFoundError(path)
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        h, w = im.shape[:2]
        # 9:16 ortadan kırp (fotoğraf önceden 9:16 hazırlanır; değilse güvenli kırpım)
        if abs(w / h - 9 / 16) > 0.005:
            if w / h > 9 / 16:
                nw = int(h * 9 / 16); x0 = (w - nw) // 2; im = im[:, x0:x0 + nw]
            else:
                nh = int(w * 16 / 9); y0 = (h - nh) // 2; im = im[y0:y0 + nh]
        self.im = im
        self.h, self.w = im.shape[:2]
        rng = np.random.default_rng(77)
        self.grain = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) for _ in range(8)]

    def frame(self, t):
        u = np.clip((t - Z.GECIS0) / (Z.BITIS - 1.1 - Z.GECIS0), 0, 1)   # son 1,1 sn sabit
        u = u * u * (3 - 2 * u)                              # yumuşak başlar, yumuşak durur
        s = 1.0 + ZOOM * u
        # kaynak koordinatında görünen pencere (merkez sabit, hafif üst-orta odak)
        cw, ch = self.w / s, self.h / s
        cx, cy = self.w / 2, self.h * 0.5
        sx, sy = W / cw, H / ch
        M = np.float32([[sx, 0, -(cx - cw / 2) * sx], [0, sy, -(cy - ch / 2) * sy]])
        F = cv2.warpAffine(self.im, M, (W, H), flags=cv2.INTER_AREA if sx < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        g = self.grain[min(int(round(t * Z.FPS)), int(round((Z.BITIS - 1.1) * Z.FPS))) % len(self.grain)]
        lum = F.mean(axis=2, keepdims=True)
        amp = 0.012 * (0.5 + 0.5 * np.sqrt(np.clip(lum, 0, 1)))  # gölgede daha az
        return np.clip(F + g[..., None] * amp, 0, 1)
