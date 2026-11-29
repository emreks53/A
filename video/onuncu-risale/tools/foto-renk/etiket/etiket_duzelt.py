import sys, numpy as np, cv2
from PIL import Image
src, out, L = sys.argv[1], sys.argv[2], sys.argv[3]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]
lum = im @ np.array([0.299, 0.587, 0.114], np.float32)
bg = cv2.medianBlur(np.clip(lum, 0, 255).astype(np.uint8), 21).astype(np.float32)
x0, y0, x1, y1 = 440, 1595, 620, 1675
dark = (bg - lum)
ink = (dark > 18)[y0:y1, x0:x1].astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
# eski etiketin bileşenleri (yukarıdaki bileşen listesinden seçildi: konumla tanımlanır, numara kaymasın)
want = [(473.8, 1646.8), (474.1, 1642.7), (489.0, 1643.8), (494.6, 1638.4), (502.0, 1638.2), (492.0, 1650.0), (474.0, 1653.5),
        (508.1, 1640.7), (504.1, 1630.6), (512.8, 1629.4), (492.1, 1632.7), (521.0, 1634.9), (537.5, 1636.4), (550.1, 1631.3),
        (549.0, 1640.0), (572.5, 1628.9), (564.5, 1618.4), (570.8, 1619.0), (578.5, 1616.2)]
labm = np.zeros(ink.shape, np.uint8)
for (cx, cy) in want:
    best = min(range(1, n), key=lambda i: (cen[i][0] + x0 - cx) ** 2 + (cen[i][1] + y0 - cy) ** 2)
    d = ((cen[best][0] + x0 - cx) ** 2 + (cen[best][1] + y0 - cy) ** 2) ** 0.5
    assert d < 0.6, (cx, cy, d)
    labm[lab == best] = 1
other = (ink > 0) & (labm == 0)
grow = cv2.dilate(labm, np.ones((3, 3), np.uint8), iterations=2) & (~cv2.dilate(other.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1).astype(bool)).astype(np.uint8)
full = np.zeros((H, W), bool); full[y0:y1, x0:x1] = grow > 0
# mürekkep rengi: eski etiketin koyu çekirdeği
core = np.zeros((H, W), bool); core[y0:y1, x0:x1] = labm > 0
near = np.zeros((H, W), bool); near[y0:y1, x0:x1] = other
near &= dark > 70
inkc = im[near].mean(0)
# kağıt: bölgesel medyan (ince yazı dışlanır) + aynı bölgenin ince tanesi
paper = np.stack([cv2.medianBlur(np.clip(im[..., c], 0, 255).astype(np.uint8), 25) for c in range(3)], -1).astype(np.float32)
rng = np.random.default_rng(7)
grain = cv2.GaussianBlur(rng.normal(0, 1.4, (H, W)).astype(np.float32), (0, 0), 0.6)[..., None]
soft = cv2.GaussianBlur(full.astype(np.float32), (0, 0), 1.0)[..., None]
soft = np.clip(soft * 1.6, 0, 1)
clean = im * (1 - soft) + (paper + grain) * soft
# yeni kelimeler: taban çizgisi y(x) = 1649 - k (x - 474)
k = 0.1228; th = np.arctan(-k); s = 0.098; SS = 4
alpha = np.zeros((H * SS, W * SS), np.float32)
def place(png, anchor_x, right):
    A = np.asarray(Image.open(png))[..., 3].astype(np.float32) / 255
    bb = Image.open(png).getbbox(); cx0, cx1 = bb[0], bb[2]
    bx = cx1 if right else cx0; by = 292.5  # taban noktası (render)
    ty = 1647.6 - k * (anchor_x - 474)
    c, sn = np.cos(th), np.sin(th)
    M = np.array([[s * c, -s * sn, 0], [s * sn, s * c, 0]], np.float32)
    M[:, 2] = np.array([anchor_x, ty]) - M[:, :2] @ np.array([bx, by])
    M *= SS
    alpha[:] = np.maximum(alpha, cv2.warpAffine(A, M, (W * SS, H * SS), flags=cv2.INTER_LINEAR, borderValue=0))
place(f'{L}/n1.png', 585.5, True)
place(f'{L}/n2.png', 555.5, True)
place(f'{L}/n3.png', 465.0, False)
a = cv2.resize(alpha, (W, H), interpolation=cv2.INTER_AREA)
a = cv2.GaussianBlur(a, (0, 0), 0.5)
a = np.clip(a * 1.22, 0, 1)
outim = clean * (1 - a[..., None]) + inkc[None, None, :] * a[..., None]
Image.fromarray(np.clip(outim + 0.5, 0, 255).astype(np.uint8)).save(out)
ys, xs = np.nonzero(a > 0.05); print('ink', inkc.round(1), 'new bbox', xs.min(), xs.max(), ys.min(), ys.max())
