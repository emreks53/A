# Tam render: 4 paralel segment -> birleştir -> ses ile birleştir. Kullanım: python3 final.py [çıktı.mp4]
import os, sys, subprocess, time
from timeline import TOTAL, FPS
D = os.path.dirname(os.path.abspath(__file__))
if os.environ.get('KAPANIS_FILE'): sys.exit('KAPANIS_FILE deneme değişkeni açık: tam render yalnız kapanis/kapanis.* ile yapılır')
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'out', 'Sozler_386_9x16.mp4')
os.makedirs(os.path.join(D, 'out'), exist_ok=True); os.makedirs(os.path.join(D, 'segs'), exist_ok=True)
N = int(round(TOTAL * FPS)); P = 4
# kapanışı ve ağır planları dengeli bölmek için eşit kare
cuts = [round(N * i / P) for i in range(P + 1)]
procs = []
t0 = time.time()
for i in range(P):
    a, b = cuts[i] / FPS, cuts[i + 1] / FPS
    seg = os.path.join(D, 'segs', f'seg{i}.mp4')
    procs.append(subprocess.Popen([sys.executable, os.path.join(D, 'render.py'), 'seg', f'{a:.6f}', f'{b:.6f}', seg], cwd=D))
for p in procs:
    p.wait()
    if p.returncode: sys.exit('segment hatası')
print('render', round(time.time() - t0), 'sn')
with open(os.path.join(D, 'segs', 'list.txt'), 'w') as f:
    for i in range(P): f.write(f"file 'seg{i}.mp4'\n")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(D, 'segs', 'list.txt'),
                '-i', os.path.join(D, 'audio', 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{TOTAL:.3f}', '-movflags', '+faststart', out], check=True)
print(out)
