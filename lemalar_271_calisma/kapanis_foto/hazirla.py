# Kullanıcının kapanış fotoğrafı: yalnız kapak tonlarını hedefe yaklaştır, 1145x2035+ boyuna büyüt.
import cv2, numpy as np
im = cv2.imread('kaynak.png'); H, W = im.shape[:2]; L = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lab = lambda h: cv2.cvtColor(np.float32([[[int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16)]]]) / 255, cv2.COLOR_BGR2LAB)[0, 0]
def cokgen(P, yum): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(P)], 255, cv2.LINE_AA); return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), yum)
# 1) Lem'alar kapağı: kaba çokgen × renk (deri kırmızısı; ten rengi a* düşük olduğu için dışarıda kalır)
P1 = [(66, 1450), (98, 915), (470, 915), (472, 1436), (300, 1442)]; m1 = cokgen(P1, 1.0) * ss(cv2.GaussianBlur(L[..., 1], (0, 0), .7), 21, 31)
P2 = [(455, 862), (842, 862), (893, 1448), (458, 1452)]; m2 = cokgen(P2, 1.0) * ss(-cv2.GaussianBlur(L[..., 2], (0, 0), .8), 4, 12)
def orta(m, alan): x0, y0, x1, y1 = alan; return np.median(L[y0:y1, x0:x1].reshape(-1, 3), 0)
o1 = orta(m1, (200, 1165, 370, 1185)); h1 = lab('#D68661'); o2 = orta(m2, (600, 1090, 620, 1150)); h2 = lab('#144173'); print('Lemalar', o1.round(1), '->', h1.round(1), '| Kuran', o2.round(1), '->', h2.round(1))
Y = L.copy(); k1, k2 = .90, .85
def kaydir(Y, m, o, h, k, sat=1.0): d = (h - o) * k; Z = Y + d; return Y * (1 - m[..., None]) + Z * m[..., None]
Y = kaydir(Y, m1, o1, h1, k1)
acik = ss(L[..., 0], 34, 56)[..., None]; koyu = Y + (h2 - o2) * k2; isleme = np.dstack([Y[..., 0] + 5.5 * ss(L[..., 0], 40, 62), Y[..., 1] * .55 + .4, Y[..., 2] * .58]); Z = koyu * (1 - acik) + isleme * acik; Y = Y * (1 - m2[..., None]) + Z * m2[..., None]      # koyu deri hedef maviye, açık işlemeler beyaza
Y[..., 0] = np.where(Y[..., 0] > 92, 92 + (Y[..., 0] - 92) * .4, Y[..., 0]); s = (cv2.cvtColor(Y, cv2.COLOR_LAB2BGR).clip(0, 1) * 255)
s = np.where((m1 + m2)[..., None] > .003, s, im.astype(np.float32)).clip(0, 255).astype(np.uint8); cv2.imwrite('renkli.png', s)
hx = lambda p: '#%02X%02X%02X' % tuple(int(round(v)) for v in np.median(p.reshape(-1, 3), 0)[::-1]); print('sonuç', hx(s[1165:1185, 200:370]), hx(s[1090:1150, 600:620]), 'bütün kapak', hx(s[940:1410, 110:450]), hx(s[890:1420, 480:870]))
o = 2048 / H; b = cv2.resize(s, (int(round(W * o)), 2048), interpolation=cv2.INTER_LANCZOS4); g = cv2.GaussianBlur(b, (0, 0), 1.3); b = cv2.addWeighted(b, 1.45, g, -.45, 0); w = int(round(2048 * 9 / 16)); x0 = (b.shape[1] - w) // 2; b = b[:, max(0, x0):max(0, x0) + w]; print(b.shape); cv2.imwrite('kapanis.png', b); cv2.imwrite('kapanis.jpg', b, [cv2.IMWRITE_JPEG_QUALITY, 98])
cv2.imwrite('once_sonra.jpg', np.hstack([im[840:1500], s[840:1500]]), [cv2.IMWRITE_JPEG_QUALITY, 93])
