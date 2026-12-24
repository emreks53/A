# kapanis.py — tek zaman kaynağından sahne seçimi, kapanış fotoğrafı ve künye.
import os, json, math, numpy as np
from motor import W, H, smooth, smoother, klamp

FPS = 30
# sahne sınırları (sahneler.py ile aynı; işçide doğrulanır)
SINIRLAR = [(0.0, 8.2), (8.2, 14.85), (14.85, 18.6), (18.6, 22.9), (22.9, 39.6), (39.6, 45.2),
            (45.2, 54.27), (54.27, 65.9), (65.9, 74.4), (74.4, 78.9), (78.9, 83.7)]
ANLATIM_SON = 81.59                  # okuyuşun bittiği an
FOTO_YOL = os.environ.get('KAPANIS_FOTO', 'kapanis_foto.png')   # kırpılmış, renk denetimi yapılmış 9:16 fotoğraf (≥1215×2160)
GECIS_BAS, GECIS_SURE = 82.90, 0.70  # sahne 11'den fotoğrafa çapraz geçiş (zaman atlaması)
KUNYE = [("Risale-i Nur", 84), ("Lem'alar", 66), ("On Dördüncü Lem'a", 58), ("118. Sayfa", 58)]
KUNYE_BAS, KUNYE_ARA, KUNYE_SURE = 84.00, 0.60, 0.65
SON_TAM = 87.50                      # videonun süresi: okuyuştan sonra 5,9 sn; künyenin son satırı oturduktan sonra 1,05 sn durur
SON = SON_TAM if os.path.exists(FOTO_YOL) else SINIRLAR[-1][1]
KUNYE_Y = json.load(open('kunye.json'))['y'] if os.path.exists('kunye.json') else 420      # ilk satırın taban çizgisi: kunye_yeri.py fotoğrafın en sakin ve okunaklı yerini bulup yazar (güvenli alan 290–1250)
KUNYE_DY = [0, 100, 176, 250]        # satır tabanları arası
assert 290 + 60 <= KUNYE_Y and KUNYE_Y + KUNYE_DY[-1] <= 1250, 'künye YouTube arayüzünün kapattığı alana taşıyor'

_foto = None
def foto():
    global _foto
    if _foto is None and os.path.exists(FOTO_YOL):
        import skia
        from PIL import Image
        im = np.asarray(Image.open(FOTO_YOL).convert('RGBA'))
        _foto = skia.Image.fromarray(im.copy(), colorType=skia.kRGBA_8888_ColorType)
    return _foto

def sahne_no(t):
    n = round(t * FPS)
    for i, (a, b) in enumerate(SINIRLAR):
        if n < round(b * FPS):
            return i
    return len(SINIRLAR) - 1

_kunye = None
def kunye_resimleri():
    global _kunye
    if _kunye is None:
        from yazi import metin_resmi
        _kunye = [metin_resmi(s, boy=b)[0] for s, b in KUNYE]
    return _kunye

def ciz_foto(cv, t, alfa):
    import skia
    im = foto()
    u = klamp((t - GECIS_BAS) / (SON - GECIS_BAS), 0, 1)
    z = 1.0 + 0.04 * smooth(u)                       # %4 yavaş yakınlaşma
    s = z * W / im.width()
    cv.save()
    cv.translate(W / 2, H / 2); cv.scale(s, s); cv.translate(-im.width() / 2, -im.height() / 2)
    pt = skia.Paint(AntiAlias=True); pt.setAlphaf(alfa)
    cv.drawImage(im, 0, 0, skia.SamplingOptions(skia.CubicResampler.Mitchell()), pt)
    cv.restore()
    # ince film greni (her karede tohumlu; düşük genlik)
    n = round(t * FPS)
    rng = np.random.default_rng(1000 + n)
    g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    a = np.clip(np.abs(g) * 6, 0, 255).astype(np.uint8)
    rgba = np.zeros((H // 2, W // 2, 4), np.uint8)
    rgba[..., :3] = np.where(g[..., None] > 0, 255, 0).astype(np.uint8)
    rgba[..., 3] = (a * alfa).astype(np.uint8)
    rgba[..., :3] = (rgba[..., :3].astype(np.uint16) * rgba[..., 3:4] // 255).astype(np.uint8)
    gi = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)
    cv.drawImageRect(gi, skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear))

def ciz_kunye(cv, t):
    import skia
    for i, sp in enumerate(kunye_resimleri()):
        ta = KUNYE_BAS + i * KUNYE_ARA
        a = smoother(klamp((t - ta) / KUNYE_SURE, 0, 1))
        if a > 0:
            y = KUNYE_Y + KUNYE_DY[i] + 8 * (1 - a)
            p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
            cv.drawImage(sp.img, W / 2 - sp.pivot[0], y - sp.pivot[1], skia.SamplingOptions(skia.FilterMode.kLinear), p)

def ciz(cv, t, sahne, man):
    if foto() is None or t < GECIS_BAS:
        i = sahne_no(t)
        sh = sahne(i)
        sh.ciz_ince(cv, min(t, sh.t1 - 1e-6)); man.ciz(cv, t)
        return
    a = smooth(klamp((t - GECIS_BAS) / GECIS_SURE, 0, 1))
    if a < 1:
        sh = sahne(len(SINIRLAR) - 1)
        sh.ciz_ince(cv, min(t, sh.t1 - 1e-6))
    ciz_foto(cv, t, a)
    ciz_kunye(cv, t)
