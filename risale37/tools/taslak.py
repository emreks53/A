# Taslak: anlatım bölümünü (0–91.72) yarım çözünürlükte plan plan, 4 süreçte üretir; birleştirir, ses miksini ekler.
# Kullanım: python3 tools/taslak.py [çıktı.mp4] [ölçek=0.5]   (denetim içindir; teslim edilmez)
import os, sys, subprocess, time
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, D)
from timeline import SHOTS
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'previews', 'taslak.mp4')
sc = sys.argv[2] if len(sys.argv) > 2 else '0.5'
G = [['D'], ['E', 'B'], ['C', 'A'], ['F1', 'F2', 'G']]
S = {c: (a, b) for c, a, b, _ in SHOTS}; T = os.path.join(D, 'segs'); os.makedirs(T, exist_ok=True); t0 = time.time()
def job(codes):
    cmd = ' && '.join(f'"{sys.executable}" render.py seg {S[c][0]} {S[c][1]} "{T}/t_{c}.mp4" {sc}' for c in codes)
    return subprocess.Popen(cmd, shell=True, cwd=D)
ps = [job(g) for g in G]
for p in ps:
    if p.wait(): sys.exit('plan hatası')
open(f'{T}/t_list.txt', 'w').write(''.join(f"file 't_{c}.mp4'\n" for c, *_ in SHOTS))
mix = os.path.join(D, 'audio', 'mix.wav')
cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{T}/t_list.txt']
cmd += ['-i', mix, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '160k', '-shortest'] if os.path.exists(mix) else []
subprocess.run(cmd + ['-c:v', 'copy', '-movflags', '+faststart', out], check=True)
print(out, round(time.time() - t0), 'sn')
