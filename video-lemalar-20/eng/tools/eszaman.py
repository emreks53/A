# eszaman.py VIDEO : 40 mananın hepsi için, girişten 0,15 sn önceki / girişteki / 0,12 sn sonraki karede yazı kutusunu ölçer
# Yazı = fildişi ve çevresinden belirgin parlak pikseller. Kelimenin ilk sesinde yazı çıkmış, öncesinde yok olmalı.
import sys, json, subprocess as sp, numpy as np
V = sys.argv[1]; M = json.load(open('/home/user/W/manalar.json', encoding='utf-8')); W, H = 1080, 1920
def kare(n):
    b = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0,(n-0.5)/30):.4f}', '-i', V, '-frames:v', '1', '-vf', f'crop=760:240:160:1050', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(240, 760, 3).astype(float)
import cv2
def iz(a):  # ince, parlak çizgiler (yazı): yerel açma ile çıkarılmış üst-şapka
    g = a.min(2).astype(np.uint8); return cv2.morphologyEx(g, cv2.MORPH_TOPHAT, np.ones((19, 19), np.uint8)).astype(float)
kotu = 0
from concurrent.futures import ThreadPoolExecutor
F = [int(np.ceil(m['giris'] * 30 - 1e-6)) for m in M]; N = sorted({n for f in F for n in (f - 5, f, f + 5)})
with ThreadPoolExecutor(4) as ex: IZ = dict(zip(N, ex.map(lambda n: iz(kare(n)), N)))   # kareler koşut okunur
for i, m in enumerate(M):
    f = F[i]; tam = IZ[f + 5]; mask = tam > 70
    if mask.sum() < 300: print('BAK (yazı bulunamadı)', m['giris'], m['mana']); kotu += 1; continue
    r = lambda n: float(IZ[n][mask].mean() / tam[mask].mean())
    once, an = r(f - 5), r(f); onceki = i > 0 and M[i - 1]['giris'] > m['giris'] - 1.6
    ok = an > 0.6 and (once < 0.35 or onceki); kotu += (not ok)
    print(f"{'  ' if ok else 'BAK'} {m['giris']:7.2f}  önce %{once*100:3.0f}  girişte %{an*100:3.0f}  {m['mana']}" + ('  (önceki mana yakın)' if onceki else ''))
print('eşzaman:', 'hepsi tamam' if not kotu else f'{kotu} manaya bakılmalı')
