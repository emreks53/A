# kunye_yeri.py — kapanış fotoğrafında künyenin duracağı en sakin ve okunaklı yeri bulur; gerekirse üst bölümü fotoğrafçının dereceli filtresi gibi yumuşakça koyultur.
# ölçüm : python3 kunye_yeri.py                     → en iyi yer ve satır satır karşıtlık
# yaz   : python3 kunye_yeri.py --yaz               → kunye.json (kapanis.py KUNYE_Y'yi buradan okur)
# koyult: python3 kunye_yeri.py --yaz --koyult oto  → karşıtlık yetmiyorsa kapanis_foto.png'yi gereken kadar koyultur (ilk hali kapanis_foto_ilk.png)
# Karşıtlık, yazının gölgesi de bindirilmiş zemine göre WCAG oranıdır; künye iri yazıdır (58–84 px), 3 yeterlidir. Koyultma fotoğrafı bozmayacak kadar hafiftir (ışığın yarısından
# aşağı inmez) ve tek bir uzun geçişle söner: gökte bant gibi durmaz, kitaplara değmez. Bu da yetmezse görselin göğü fazla parlaktır; künye başka yere alınır.
import os, sys, json, argparse, shutil, numpy as np, cv2, skia
import kapanis as K
from motor import W, H
from yazi import FILDISI, metin_resmi

HEDEF, EN_AZ_ISIK = 3.0, 0.50
dogr = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)
isik = lambda a: a @ np.array([0.2126, 0.7152, 0.0722])                          # doğrusal RGB → parlaklık

def satirlar():
    """künye satırları: (yazı maskesi, gölge örtücülüğü, sol, tabana göre üst)"""
    L = []
    for (s, b) in K.KUNYE:
        sp = metin_resmi(s, boy=b)[0]; a = sp.arr.astype(np.float32) / 255; yazi = (a[..., 3] > 0.9) & (a[..., :3].min(2) > 0.7); golge = np.where(a[..., :3].max(2) < 0.35, a[..., 3], 0)
        L.append((yazi, a[..., 3] * (a[..., :3].max(2) < 0.5), int(round(W / 2 - sp.pivot[0])), -int(round(sp.pivot[1]))))
    return L
def olc(im, y, L):
    """künye y tabanından başlarsa: satırların en zayıf karşıtlığı ve zeminin hareketliliği"""
    LF = float(isik(dogr(np.array(FILDISI[:3], np.float32) / 255))); R = []; doku = 0.0
    for (M, G, x0, dy), d in zip(L, K.KUNYE_DY):
        h, w = M.shape; ya, xa = y + d + dy, x0; y0, y1, a0, a1 = max(0, ya), min(H, ya + h), max(0, xa), min(W, xa + w)
        m = M[y0 - ya:y1 - ya, a0 - xa:a1 - xa]; g = G[y0 - ya:y1 - ya, a0 - xa:a1 - xa]; z = im[y0:y1, a0:a1]
        cev = (cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & ~(cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)      # harflerin hemen çevresi
        zl = isik(dogr(np.clip(z * (1 - g[..., None]), 0, 1)))[cev]; R.append((LF + 0.05) / (float(np.percentile(zl, 90)) + 0.05))
        gri = z.mean(2); kut = gri[max(0, 0):, :]; doku = max(doku, float(np.std(cv2.GaussianBlur(kut, (0, 0), 3)[cev])))
    return R, doku
def kare_(foto, z):
    """fotoğrafın z yakınlaşmasındaki 1080×1920 kadrajı (0–1)"""
    h, w = foto.shape[:2]; s = z * W / w; M = np.float32([[s, 0, W / 2 - s * w / 2], [0, s, H / 2 - s * h / 2]]); return cv2.warpAffine(foto, M, (W, H), flags=cv2.INTER_AREA)
def en_iyi(foto, L):
    A = [kare_(foto, z) for z in (1.0, 1.04)]; en = None; T = []
    for y in range(350, 1250 - K.KUNYE_DY[-1] + 1, 10):
        R = [olc(a, y, L) for a in A]; kar = min(min(r) for r, _ in R); doku = max(d for _, d in R); T.append((y, kar, doku))
        p = min(kar, 9) / 9 - 6.0 * doku - 0.00025 * abs(y - 420)                    # karşıtlık yüksek, zemin sakin, yer üstte
        if en is None or p > en[0]: en = (p, y, kar, doku, [min(q) for q in zip(*(r for r, _ in R))])
    return en, T
def koyult(foto, y, k):
    """yazının üstünde k kat ışık; yazının tepesinden 1100 px aşağıya uzanan tek bir yumuşak geçişle 1'e döner (doğrusal ışıkta)"""
    h = foto.shape[0]; Y = (np.arange(h) + 0.5) / h * H; a = y - 60; b = a + 1100; u = np.clip((Y - a) / (b - a), 0, 1); u = u * u * u * (u * (u * 6 - 15) + 10); g = k + (1 - k) * u
    return srgb(dogr(foto) * g[:, None, None]).astype(np.float32)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--foto', default=K.FOTO_YOL); p.add_argument('--yaz', action='store_true'); p.add_argument('--koyult', default=None); p.add_argument('--y', type=int, default=None); A = p.parse_args()
    foto = cv2.imread(A.foto)[..., ::-1].astype(np.float32) / 255; L = satirlar(); en, T = en_iyi(foto, L); y = A.y or en[1]
    if A.y: R = [olc(kare_(foto, z), y, L) for z in (1.0, 1.04)]; en = (0, y, min(min(r) for r, _ in R), max(d for _, d in R), [min(q) for q in zip(*(r for r, _ in R))])
    print(f'künye y={y} | en zayıf karşıtlık {en[2]:.1f} (satırlar: {", ".join(f"{q:.1f}" for q in en[4])}) | zemin oynaklığı {en[3]:.3f}')
    if A.koyult:
        k = 1.0 if A.koyult == 'oto' else float(A.koyult)
        if A.koyult == 'oto':
            while k > EN_AZ_ISIK + 1e-6 and min(min(olc(kare_(koyult(foto, y, k), z), y, L)[0]) for z in (1.0, 1.04)) < HEDEF: k = round(k - 0.02, 2)
        if k < 1:
            if not os.path.exists('kapanis_foto_ilk.png'): shutil.copy(A.foto, 'kapanis_foto_ilk.png')
            yeni = koyult(foto, y, k); titrek = np.random.default_rng(7).uniform(-0.5, 0.5, yeni.shape)      # 8 bitte bantlanmasın
            cv2.imwrite(A.foto, np.clip(np.round(yeni * 255 + titrek), 0, 255).astype(np.uint8)[..., ::-1]); print(f'üst bölüm {k:.2f} kat ışığa indirildi → {A.foto} | karşıtlık {min(min(olc(kare_(yeni, z), y, L)[0]) for z in (1.0, 1.04)):.1f}')
        else: print('koyultma gerekmiyor')
    elif en[2] < HEDEF: print(f'UYARI: karşıtlık {HEDEF} altında; --koyult oto ile üst bölüm dereceli koyultulabilir')
    if A.yaz: json.dump(dict(y=int(y)), open('kunye.json', 'w')); print('kunye.json yazıldı')
