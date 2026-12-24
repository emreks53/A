# Bahçenin kitapsız, elsiz hâli: aynı fotoğrafın ön çimeni perspektife uygun küçültülerek (kendine benzer karolar) kitapların arkasına döşenir.
# Yalnız geçişte yarım saniye görünür; kitaplar bunun üstüne yumuşakça belirir (kıyı sahnesi kitapların üstüne hiç binmez).
import cv2, numpy as np
s = cv2.imread('kapanis.png').astype(np.float32) / 255; H, W = s.shape[:2]; y, x = np.mgrid[0:H, 0:W].astype(np.float32)
o = 2048 / 1672; al = cv2.resize(np.load('alfa.npy'), (int(round(941 * o)), 2048))[:, :W]; kb = cv2.resize(cv2.imread('maske.png', 0).astype(np.float32) / 255, (int(round(941 * o)), 2048))[:, :W]
L = cv2.cvtColor(s, cv2.COLOR_BGR2LAB); kol = (np.hypot(L[..., 1], L[..., 2]) < 13) & (L[..., 0] < 62) & (y > 1760) & ((x < 130) | (x > 1010))
kol = cv2.morphologyEx(kol.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); kol = cv2.morphologyEx(kol, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
m = ((np.where(y < 1700, np.maximum(al, kb), kb) > .1) | (kol > 0)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))); M = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5); M = np.clip((M - .02) / .6, 0, 1)
cv2.imwrite('bahce_maske.png', (M * 255).astype(np.uint8)); lin = s ** 2.2; B = 1 - m.astype(np.float32)
# düşük frekans: çevreden dolgu
dolgu = np.zeros_like(lin); kalan = np.ones((H, W), np.float32)
for sg in (12, 26, 55, 110, 220):
    a = cv2.GaussianBlur(lin * B[..., None], (0, 0), sg); b = cv2.GaussianBlur(B, (0, 0), sg); c = a / np.maximum(b, 1e-6)[..., None]; w = np.clip((b - .05) / .25, 0, 1) if sg < 220 else np.ones((H, W), np.float32); dolgu += c * (kalan * w)[..., None]; kalan *= 1 - w
dolgu = cv2.GaussianBlur(dolgu, (0, 0), 14)
# ayrıntı: ön çimen şeridi, ufka göre ölçeklenmiş kopyalar
YH, y1, y2, x1, x2 = 560., 1862, 2046, 345, 890; P = lin[y1:y2, x1:x2]; r = (y2 - YH) / (y1 - YH); rng = np.random.default_rng(271); D = np.zeros_like(lin); A = np.zeros((H, W), np.float32)
# çiçeksiz ikinci nüsha: papatyaların yeri çevre çimenle dolu (kopyaların çoğu bunu kullanır → tekrar göze batmaz)
P8 = ((P.clip(0, 1) ** (1 / 2.2)) * 255).astype(np.uint8); hsv = cv2.cvtColor(P8, cv2.COLOR_BGR2HSV); cic = (((hsv[..., 1] < 85) & (hsv[..., 2] > 150)) | ((hsv[..., 0] < 31) & (hsv[..., 1] > 150) & (hsv[..., 2] > 170))).astype(np.uint8)
cic = cv2.morphologyEx(cic, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); cic = cv2.dilate(cic, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
kay = np.roll(P8, (37, 83), (0, 1)); kc = np.roll(cic, (37, 83), (0, 1)); kay2 = np.roll(P8, (-41, -127), (0, 1)); kay = np.where((kc > 0)[..., None], kay2, kay); yum = cv2.GaussianBlur(cic.astype(np.float32), (0, 0), 2.5)[..., None]; yum = np.clip(yum * 1.6, 0, 1)
Pn = ((P8 * (1 - yum) + kay * yum) / 255).astype(np.float32) ** 2.2; kf = np.float32([.114, .587, .299]); gri = lambda a: a @ kf
def hazir(p): g = cv2.GaussianBlur(p, (0, 0), 30); return p / np.maximum(gri(g), 1e-3)[..., None]          # yalnız parlaklık düzeltilir, renk korunur
Pc, Pn = hazir(P), hazir(Pn); ph, pw0 = P.shape[:2]; pw = int(pw0 * .62)
wy = np.minimum(np.arange(ph) + 1, ph - np.arange(ph)) / (ph * .24); wx = np.minimum(np.arange(pw) + 1, pw - np.arange(pw)) / (pw * .22); Pw = (np.clip(wy, 0, 1)[:, None] * np.clip(wx, 0, 1)[None]).astype(np.float32)
adim = r ** .66                                                                    # düşeyde bindirme
for n in range(-1, 18):
    k = adim ** (-n); X = -rng.uniform(0, pw * k * .9)
    while X < W:
        ay = -1 if rng.random() < .5 else 1; kx = k * rng.uniform(.94, 1.08); xo = int(rng.integers(0, pw0 - pw)); kaynak = (Pc if rng.random() < .22 else Pn)[:, xo:xo + pw]; dy = rng.uniform(-9, 9) * k
        T = np.float32([[ay * kx, 0, X + (pw * kx if ay < 0 else 0)], [0, k, YH + (y1 - YH) * k + dy]]); src = kaynak if k > .75 else cv2.GaussianBlur(kaynak, (0, 0), .42 / k)
        dd = cv2.warpAffine(src, T, (W, H), flags=cv2.INTER_LINEAR); ww = cv2.warpAffine(Pw, T, (W, H), flags=cv2.INTER_LINEAR) ** 1.6; D += dd * ww[..., None]; A += ww; X += pw * kx * .78
D = D / np.maximum(A, 1e-3)[..., None]; ort = cv2.GaussianBlur(D, (0, 0), 60); hedef = dolgu / np.maximum(gri(dolgu), 1e-3)[..., None]; D = D * (.45 + .55 * hedef / np.maximum(ort / np.maximum(gri(ort), 1e-3)[..., None], 1e-3)) 
syn = (gri(dolgu)[..., None] * D).clip(0, 1); ys = np.clip((1700 - y) / 700, 0, 1); b2 = cv2.GaussianBlur(syn, (0, 0), 1.9); b1 = cv2.GaussianBlur(syn, (0, 0), .9); syn = b1 * (1 - ys)[..., None] + b2 * ys[..., None]
out = ((lin * (1 - M[..., None]) + syn * M[..., None]).clip(0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8); cv2.imwrite('bahce.png', out); cv2.imwrite('bahce_k.jpg', cv2.resize(np.hstack([out, cv2.cvtColor((M * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)]), None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), [1, 92])
# kitaplar belirirken altlarındaki çimen netliğini yitirir (desen kapağın içinden seçilmez): tam siluet içinde yumuşak zemin
sil = np.where(y < 1700, np.clip((al - .12) / .4, 0, 1), np.clip(kb * 1.1, 0, 1)); sil = np.maximum(sil, cv2.GaussianBlur(kol.astype(np.float32), (0, 0), 1.2)); sil = np.maximum(sil, cv2.morphologyEx((sil > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)) * (y > 1500)); sil = cv2.GaussianBlur(sil.astype(np.float32), (0, 0), .8)[..., None]
of = out.astype(np.float32) / 255; yumusak = cv2.GaussianBlur(of ** 2.2, (0, 0), 26) ** (1 / 2.2); cv2.imwrite('bahce_y.png', ((of * (1 - sil) + yumusak * sil) * 255).round().astype(np.uint8))
