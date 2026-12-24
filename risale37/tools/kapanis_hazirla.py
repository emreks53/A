# Kapanış fotoğrafı hazırlığı: yalnız Sözler cildinin tonu #D68661'e yaklaşır; gökte dereceli ND süzgeci gibi yumuşak koyulaşma (künye okunsun).
# Önce Kur'an madalyonundaki bozuk hat düzeltilir (tools/madalyon.py).
import numpy as np, cv2, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from madalyon import isle
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src, cv2.IMREAD_COLOR).astype(np.float32) / 255.0
im, _b = isle(im); im = im.astype(np.float32)
h, w = im.shape[:2]
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); L, a, b = [lab[..., i] for i in range(3)]
# cilt maskesi: kitabın dörtgeni x turuncu-kırmızı renk (el ve kum dışarıda), yumuşak kenar
poly = np.array([[108, 927], [452, 926], [463, 936], [469, 1434], [458, 1442], [74, 1448], [66, 1432], [98, 940]], np.int32)
P = np.zeros((h, w), np.float32); cv2.fillPoly(P, [poly], 1.0, cv2.LINE_AA); P = cv2.GaussianBlur(P, (0, 0), 1.2)
chroma = np.hypot(a, b); hue = np.degrees(np.arctan2(b, a))
C = np.clip((chroma - 30) / 14, 0, 1) * np.clip((a - 17) / 10, 0, 1) * np.clip((64 - hue) / 8, 0, 1)
C = np.maximum(C, cv2.morphologyEx(C, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) * 0.96)       # kabartma gölgeleri de cilde ait
M = np.clip(P * C, 0, 1); M = cv2.GaussianBlur(M, (0, 0), 0.8)
mid = (M > 0.9); Lm, am, bm = np.median(L[mid]), np.median(a[mid]), np.median(b[mid])
t = cv2.cvtColor(np.float32([[[0x61, 0x86, 0xD6]]]) / 255, cv2.COLOR_BGR2LAB)[0, 0]               # hedef #D68661
k = 0.95                                                                                          # gün ışığının payı kalsın: hedefe %86
L2 = Lm + (t[0] - Lm) * k + (L - Lm) * 0.98
a2 = a * (1 + (t[1] / am - 1) * k); b2 = b * (1 + (t[2] / bm - 1) * k)
o = np.dstack([L * (1 - M) + L2 * M, a * (1 - M) + a2 * M, b * (1 - M) + b2 * M])
rgb = np.clip(cv2.cvtColor(o.astype(np.float32), cv2.COLOR_LAB2BGR), 0, 1)
# gök: üstten ufka dereceli ND (doğrusal ışıkta), rengi hafif doygun kalır
lin = rgb ** 2.2; y = np.arange(h, dtype=np.float32)[:, None]
u = np.clip((612 - y) / 300, 0, 1); u = u * u * (3 - 2 * u); nd = 1 - 0.50 * u
ys, xs = np.mgrid[0:h, 0:w]; sky = np.clip((608 - ys) / 26.0, 0, 1)[..., None]                     # yalnız ufkun üstü
lin = lin * (1 + (nd[..., None] - 1) * sky); rgb = np.clip(lin, 0, 1) ** (1 / 2.2)
lb = cv2.cvtColor(rgb.astype(np.float32), cv2.COLOR_BGR2LAB); s_ = (sky[..., 0] * u)                # berrak gök: koyulaşan mavinin doygunluğu korunur
lb[..., 1] *= 1 + 0.10 * s_; lb[..., 2] *= 1 + 0.34 * s_
rgb = np.clip(cv2.cvtColor(lb, cv2.COLOR_LAB2BGR), 0, 1)
u8 = (rgb * 255 + np.random.default_rng(3).uniform(0, 1, rgb.shape)).clip(0, 255).astype(np.uint8)   # titrek (dither): gökte bantlanma olmasın
cv2.imwrite(out, u8)
m2 = cv2.cvtColor(rgb.astype(np.float32), cv2.COLOR_BGR2RGB); md = np.median(m2[mid], 0) * 255
print('önce Lab', Lm, am, bm, 'hedef', t, 'sonra #%02X%02X%02X' % tuple(int(v) for v in md), 'maske payı %.3f' % M.mean())
cv2.imwrite(out.replace('.png', '_maske.png').replace('/home/user/A/risale37/kapanis/', '/tmp/claude-0/s/278644516734/scratchpad/'), (M * 255).astype(np.uint8))
