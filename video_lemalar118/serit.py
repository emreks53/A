# serit.py — bir hareketi kare kare denetler: python3 serit.py SAHNE t0,t1,... x,y,w,h ölçek çıktı.png [sütun]
import sys, numpy as np, skia, cv2
import sahneler as S
from yazi import Manalar
n = int(sys.argv[1]); ts = [float(v) for v in sys.argv[2].split(',')]
if len(ts) == 3 and ts[2] < 1: ts = list(np.arange(ts[0], ts[1] + 1e-6, ts[2]))
x, y, w, h = [int(v) for v in sys.argv[3].split(',')]; k = float(sys.argv[4]); cik = sys.argv[5]; sut = int(sys.argv[6]) if len(sys.argv) > 6 else 5
sh = S.SAHNELER[n - 1](); man = Manalar(); out = []
for t in ts:
    surf = skia.Surface(1080, 1920); cv = surf.getCanvas(); cv.clear(skia.Color(0, 0, 0)); sh.ciz_ince(cv, t); man.ciz(cv, t)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3][y:y + h, x:x + w]
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).copy()
    cv2.putText(a, f'{t:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 3); cv2.putText(a, f'{t:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1); out.append(a)
while len(out) % sut: out.append(np.zeros_like(out[0]))
R = np.vstack([np.hstack([np.pad(o, ((3, 3), (3, 3), (0, 0))) for o in out[i:i + sut]]) for i in range(0, len(out), sut)])
cv2.imwrite(cik, cv2.cvtColor(R, cv2.COLOR_RGB2BGR)); print(cik, R.shape)
