# iz.py SAHNE D x1,x2,.. y [t...] — yazar noktalarının ekrandaki yolu
import sys, numpy as np, sahneler as S
i, D, xs, y = int(sys.argv[1]), float(sys.argv[2]), [float(v) for v in sys.argv[3].split(',')], float(sys.argv[4])
sh = S.SAHNELER[i - 1](); ts = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else np.linspace(sh.t0, sh.t1 - 0.03, 9)
print('      t  olcek ' + ' '.join(f'{x:>12.0f}' for x in xs))
for t in ts: print(f'{t:7.2f}  {sh.matris(D, t)[0]:.3f} ' + ' '.join('%5.0f,%5.0f' % sh.ekran(D, x, y, t) + ' ' for x in xs))
