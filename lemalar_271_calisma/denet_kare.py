# python3 denet_kare.py CIKTI.jpg GENISLIK t1 t2 ...  — tam render'dan (ses saniyesi) kareleri yan yana verir; isteğe bağlı kırpma: --kirp x,y,w,h
import sys; sys.path.insert(0, '/tmp/claude-0/s/070624501087/scratchpad/w2')
import os; os.chdir('/tmp/claude-0/s/070624501087/scratchpad/w2')
import cv2, numpy as np; from denet_sayfa import kare, yaz, FPS
a = sys.argv[1:]; k = None
if '--kirp' in a: i = a.index('--kirp'); k = list(map(int, a[i + 1].split(','))); del a[i:i + 2]
F = []
for t in map(float, a[2:]):
    f = kare(int(round((t + .5) * FPS))); f = f[k[1]:k[1] + k[3], k[0]:k[0] + k[2]] if k else f; w = int(a[1]); F.append(yaz(cv2.resize(f, (w, int(f.shape[0] * w / f.shape[1])), interpolation=cv2.INTER_AREA if w < f.shape[1] else cv2.INTER_CUBIC), f'{t:.2f}'))
cv2.imwrite(a[0], np.hstack(F), [cv2.IMWRITE_JPEG_QUALITY, 90])
