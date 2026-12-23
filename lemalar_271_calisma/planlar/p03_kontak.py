# p03 hareket denetimi: plan boyunca 0,25 sn aralıkla küçük kareler (270x480) → kontak sayfası
import sys, os, numpy as np, cv2
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W); os.chdir(W)
import importlib
m = importlib.import_module('planlar.p03')
p = m.plan()
ts = np.arange(m.T0, m.T1 + 1e-6, 0.25)
kol = 8
w, h = 270, 480
sat = int(np.ceil(len(ts) / kol))
sayfa = np.full((sat * (h + 24), kol * w, 3), 30, np.uint8)
for i, t in enumerate(ts):
    f = p.ciz(float(t))
    im = cv2.resize(np.clip(f * 255, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_AREA)
    r, c = divmod(i, kol)
    sayfa[r * (h + 24) + 24:r * (h + 24) + 24 + h, c * w:(c + 1) * w] = im
    cv2.putText(sayfa, f'{t:.2f}', (c * w + 6, r * (h + 24) + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (230, 230, 230), 1, cv2.LINE_AA)
cv2.imwrite('cizimler/p03_kontak.png', cv2.cvtColor(sayfa, cv2.COLOR_RGB2BGR))
print('cizimler/p03_kontak.png', len(ts), 'kare')
