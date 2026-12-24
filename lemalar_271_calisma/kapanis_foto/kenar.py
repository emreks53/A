# Piksel hassasiyetinde maske: eski kaba maskenin çevresindeki dar şeritte kapalı-biçim matting + ön plan rengi.
import numpy as np, cv2, time
from pymatting import estimate_alpha_cf, estimate_foreground_ml
s = cv2.imread('renkli.png'); H, W = s.shape[:2]
m = cv2.imread('maske.png', 0) > 127
L = cv2.cvtColor(s.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); a, b, l = L[..., 1], L[..., 2], L[..., 0]
y, x = np.mgrid[0:H, 0:W]
K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
ic = cv2.erode(m.astype(np.uint8), K(5)) > 0
dis = cv2.dilate(m.astype(np.uint8), K(8)) == 0
tri = np.full((H, W), .5); tri[ic] = 1; tri[dis] = 0
# iki kitabın arasındaki dar, koyu aralık: arka plan sayılmaz (keskin kalır); yalnız üstteki çimen parçası arka plan
Y0 = 800
t = time.time()
I = s[Y0:, :, ::-1].astype(np.float64) / 255
A = estimate_alpha_cf(I, tri[Y0:].astype(np.float64)); print('matting', round(time.time() - t, 1), 's')
F = estimate_foreground_ml(I, A)
np.save('alfa.npy', np.vstack([np.zeros((Y0, W)), A]).astype(np.float32))
np.save('on_renk.npy', np.vstack([s[:Y0, :, ::-1] / 255., F]).astype(np.float32))
cv2.imwrite('alfa.png', (np.load('alfa.npy') * 255).round().astype(np.uint8))
cv2.imwrite('tri.png', (tri * 255).astype(np.uint8))
