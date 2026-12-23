# Bahçe API'sinin örnek kullanımı ve denetimi: taşkın öncesi bahçe, iki havada (p07–p10 için).
# Kullanım: python3 planlar/p11_bahce_ornek.py  → cizimler/p11_bahce_acik.png, cizimler/p11_bahce_firtina.png
import sys, os, numpy as np, cv2
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, W); os.chdir(W)
from motor import Plan, Kamera
from planlar.p11 import sahne_katmanlari

for hava in sys.argv[1:] or ['acik', 'firtina']:
    L = sahne_katmanlari('p11_', hava, tasma=False, zum=1.3)
    p = Plan('p11_bahce', 0, 10, L, Kamera(lambda t: (520.0, 960.0, 1.2)), arka=(0.5, 0.6, 0.7))
    f = p.ciz(5.0)
    cv2.imwrite(f'cizimler/p11_bahce_{hava}.png', cv2.cvtColor(np.clip(f * 255, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    print(f'cizimler/p11_bahce_{hava}.png')
