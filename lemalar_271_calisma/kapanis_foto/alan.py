# Kitaplar + eller için maske, arkaya doğal alan derinliği ve orta plana yumuşak bulut gölgesi (yazı okunaklılığı).
import cv2, numpy as np
s = cv2.imread('renkli.png'); H, W = s.shape[:2]; L = cv2.cvtColor(s.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
g = np.full((H, W), cv2.GC_BGD, np.uint8); g[1050:, :210] = cv2.GC_PR_BGD; g[1050:, 700:] = cv2.GC_PR_BGD; g[1400:1560, 60:330] = cv2.GC_PR_BGD; g[1430:1560, 640:900] = cv2.GC_PR_BGD
P = np.zeros((H, W), np.uint8); [cv2.fillPoly(P, [np.int32(p)], 255) for p in ([(107, 921), (452, 921), (463, 1428), (74, 1436)], [(461, 871), (833, 868), (886, 1440), (466, 1443)])]; ic = cv2.erode(P, np.ones((7, 7), np.uint8))
ten = (L[..., 1] > 7) & (L[..., 2] > 6) & (L[..., 2] < 34) & (L[..., 0] > 42); kol = (np.hypot(L[..., 1], L[..., 2]) < 9) & (L[..., 0] < 46); y, x = np.mgrid[0:H, 0:W]; yan = ((x < 205) & (y > 1130)) | ((x > 835) & (y > 1110)) | ((y > 1425) & (y < 1560) & ((x < 330) | (x > 640))); el = (ten | (kol & (y > 1440) & ((x < 100) | (x > 845)))) & yan
el = cv2.morphologyEx(el.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); g[el > 0] = cv2.GC_PR_FGD; g[cv2.erode(el, np.ones((13, 13), np.uint8)) > 0] = cv2.GC_FGD; g[P > 0] = cv2.GC_PR_FGD; g[ic > 0] = cv2.GC_FGD
cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); m = ((g == 1) | (g == 3)).astype(np.uint8) * 255; n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.where(np.isin(lab, [i for i in range(1, n) if st[i, 4] > 4000]), 255, 0).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); M = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.1)
# piksel hassasiyetinde maske (kenar.py): kenardaki parlak çizgi de kitabın parçası, tam opak
import os
if os.path.exists('alfa.npy'):
    al = np.load('alfa.npy'); M = np.clip((al - .12) / .40, 0, 1).astype(np.float32); m = np.where(al > .04, 255, 0).astype(np.uint8)
# arka plan: maskeli bulanıklık (kitap rengi arkaya sızmaz), uzaklıkla artan yarıçap
B = 1 - cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255; lin = (s.astype(np.float32) / 255) ** 2.2
def disk(r): k = int(np.ceil(r)) * 2 + 1; yy, xx = np.mgrid[:k, :k] - k // 2; d = np.clip(r + .5 - np.hypot(xx, yy), 0, 1).astype(np.float32); return d / d.sum()
# kitapların arkasını çevredeki çimenle doldur (çok ölçekli normalize yumuşatma) → bulanıklıkta delik kalmaz
dolgu = np.zeros_like(lin); kalan = np.ones((H, W), np.float32)
for sg in (2.5, 6, 14, 34, 80):
    a_ = cv2.GaussianBlur(lin * B[..., None], (0, 0), sg); b_ = cv2.GaussianBlur(B, (0, 0), sg); c_ = a_ / np.maximum(b_, 1e-6)[..., None]; w_ = np.clip((b_ - .04) / .16, 0, 1) if sg < 80 else np.ones((H, W), np.float32)
    dolgu += c_ * (kalan * w_)[..., None]; kalan = kalan * (1 - w_)
Bs = cv2.GaussianBlur(B, (0, 0), .8); arka0 = lin * Bs[..., None] + dolgu * (1 - Bs)[..., None]; arka0 = np.where((B > .5)[..., None], lin, dolgu)
def mercek(r): return cv2.filter2D(arka0, -1, disk(r), borderType=cv2.BORDER_REFLECT)
R = [0.0, 1.6, 3.0, 4.6, 6.2]; S = [arka0] + [mercek(r) for r in R[1:]]; rr = 6.0 * ss(-y.astype(np.float32), -1010, -560) + 1.7 * ss(-y.astype(np.float32), -1672, -1010) * (y > 560) * (1 - ss(-y.astype(np.float32), -1010, -560)); rr = np.clip(rr, 0, 6.0); ark = np.zeros_like(lin)
for i in range(len(R) - 1): w = np.clip((rr - R[i]) / (R[i + 1] - R[i]), 0, 1); q = ((rr >= R[i]) & (rr < R[i + 1] + (i == len(R) - 2)))[..., None]; ark = np.where(q, S[i] * (1 - w[..., None]) + S[i + 1] * w[..., None], ark)
yy = y / H; golge = .46 * np.exp(-((yy - .468) / .085) ** 4) * (1 - .25 * ((x / W - .5) / .5) ** 2); ark = ark * (1 - golge)[..., None] * np.float32([1.03, 1.0, .985])
alt = ss(y.astype(np.float32), 1330, 1415)                  # kitapların altı: özgün fotoğraf aynen (bilek ve çimen)
Mk = M * (1 - alt) + cv2.GaussianBlur(cv2.imread('maske.png', 0).astype(np.float32) / 255, (0, 0), 1.2) * alt      # keskinleştirme maskesi
M = np.maximum(M, alt)
out = ((ark * (1 - M[..., None]) + lin * M[..., None]).clip(0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8); cv2.imwrite('alan.png', out); cv2.imwrite('maske_son.png', (M * 255).astype(np.uint8))
o = 2048 / H; b = cv2.resize(out, (int(round(W * o)), 2048), interpolation=cv2.INTER_LANCZOS4); u = cv2.GaussianBlur(b, (0, 0), 1.3); kes = cv2.addWeighted(b, 1.45, u, -.45, 0); Mb = cv2.resize(Mk, (b.shape[1], 2048))[..., None]; b = (b * (1 - Mb) + kes * Mb).round().astype(np.uint8); w = 1152; x0 = (b.shape[1] - w) // 2; b = b[:, max(0, x0):max(0, x0) + w]; print(b.shape); cv2.imwrite('kapanis.png', b)
