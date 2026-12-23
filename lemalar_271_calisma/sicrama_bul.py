# sicrama_bul.py VIDEO [fps] — kesmeler dışındaki ani değişimleri bulur: kareyi 9x16 bloğa böler, blok farkının yerel ortancaya göre sıçramasını arar
import sys, subprocess as sp, numpy as np, json
v = sys.argv[1]; W, H = 270, 480; fps = float(sys.argv[2]) if len(sys.argv) > 2 else 15
r = sp.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout; F = np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.int16)
D = np.abs(np.diff(F, axis=0)); B = D.reshape(len(D), 16, 30, 9, 30).mean((2, 4)); Z = json.load(open('zaman_cizelgesi.json')); kes = [z['t0'] for z in Z][1:]
out = []
for i in range(len(B)):
    t = (i + 1) / fps - .5
    if min(abs(t - k) for k in kes) < 1.6 / fps: continue
    a = B[max(0, i - 6):i]; b = B[i + 1:i + 7]; m = np.median(np.concatenate([a, b]), 0) + 1.2; q = B[i] / m; k = np.unravel_index(q.argmax(), q.shape)
    if q.max() > 3.2 and B[i][k] > 7: out.append((q.max(), t, k, B[i][k], m[k]))
out.sort(reverse=True)
for q, t, k, d, m in out[:24]: print(f't={t:6.2f} oran {q:4.1f} blok (x~{(k[1] + .5) * 120:.0f}, y~{(k[0] + .5) * 120:.0f}) fark {d:.1f} (yerel {m:.1f})')
print(len(out), 'aday')
