# cakma.py VIDEO — tek karelik çakma arar: kare i, hem öncekinden hem sonrakinden belirgin farklı, ama önceki ile sonraki birbirine benziyor.
import sys, subprocess as sp, numpy as np
W, H, B = 270, 480, 15
p = sp.Popen(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', f'scale={W}:{H}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
rd = lambda: np.frombuffer(p.stdout.read(W * H * 3), np.uint8)
blk = lambda d: d.reshape(H // B, B, W // B, B).mean((1, 3))
a = rd().reshape(H, W, 3).astype(np.int16); b = rd().reshape(H, W, 3).astype(np.int16); i = 1; out = []; M = [np.zeros((H // B, W // B))]
while True:
    c = rd()
    if c.size < W * H * 3: break
    c = c.reshape(H, W, 3).astype(np.int16)
    ab, bc, ac = (np.abs(x - y).max(2) for x, y in ((a, b), (b, c), (a, c)))
    m = blk(np.clip(np.minimum(ab, bc) - 1.6 * ac, 0, None).astype(float))        # iki yana da uzak, ama yanlar birbirine yakın
    M.append(m)
    a, b = b, c; i += 1
M.append(np.zeros_like(M[0])); M = np.array(M)                                       # hızlı hareket komşu karelerde de iz bırakır; çakma tek karede yalnızdır
from scipy.ndimage import maximum_filter
D = maximum_filter(M, size=(1, 5, 5))
for i in range(2, len(M) - 2):
    kom = np.max(D[[i - 2, i - 1, i + 1, i + 2]], 0); q = np.where(M[i] > 7, M[i] / (kom + 2.0), 0)
    if q.max() > 2.2: y, x = np.unravel_index(q.argmax(), q.shape); out.append((float(q.max()), float(M[i][y, x]), int((q > 1.8).sum()), i, x * B * 4 + 30, y * B * 4 + 30))
out.sort(reverse=True); print('taranan kare', len(M), '| çakma adayı', len(out))
for q, v, n, f, x, y in out[:25]: print(f'  kare {f}  t={f/30:7.3f}  yalnızlık {q:4.1f}  güç {v:5.1f}  blok {n:3d}  yer x~{x} y~{y}')
