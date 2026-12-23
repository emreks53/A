# Tam render. Plan plan, 4 süreçte; her planın parçası segs/f_<KOD>.mp4 olarak saklanır, kaynağı değişmediyse yeniden üretilmez.
#   python3 final.py --anlatim        yalnız anlatım (0–91.72), kapanış görseli beklenirken
#   python3 final.py [çıktı.mp4]      eksik parçalar + kapanış + ses -> tek mp4
import os, sys, subprocess, time, glob
from timeline import TOTAL, SHOTS, CLOSE_T0
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(D, 'segs'); os.makedirs(G, exist_ok=True)
if os.environ.get('KAPANIS_FILE'): sys.exit('KAPANIS_FILE deneme değişkeni açık: tam render yalnız kapanis/kapanis.* ile yapılır')
anlatim = '--anlatim' in sys.argv; args = [a for a in sys.argv[1:] if not a.startswith('--')]
out = args[0] if args else os.path.join(D, 'out', 'Sozler_386_9x16.mp4'); os.makedirs(os.path.dirname(out), exist_ok=True)
ortak = [os.path.join(D, f) for f in ('lib.py', 'engine.py', 'figure.py', 'scenery.py', 'mana.py', 'manalar.json', 'render.py', 'timeline.py')]
P = {c: (a, b, os.path.join(D, mod.replace('.', '/') + '.py')) for c, a, b, mod in SHOTS}
kap = sorted(glob.glob(os.path.join(D, 'kapanis', 'kapanis.*')))
if not anlatim:
    if not kap: sys.exit('kapanis/kapanis.* yok: kapanışsız video üretilmez')
    P['KAP'] = (CLOSE_T0, TOTAL, os.path.join(D, 'closing.py'))
def seg(c): return os.path.join(G, f'f_{c}.mp4')
def taze(c):
    if not os.path.exists(seg(c)) or not os.path.exists(seg(c) + '.ok'): return False
    m = os.path.getmtime(seg(c)); src = ortak + [P[c][2]] + (kap + [P['G'][2]] if c == 'KAP' else [])
    return all(os.path.getmtime(f) < m for f in src)
kuyruk = [['D', 'KAP'], ['E', 'B'], ['C', 'A'], ['F2', 'G', 'F1']]
is_ = [[c for c in k if c in P and not taze(c)] for k in kuyruk]
print('üretilecek:', is_); t0 = time.time(); ps = []
for k in is_:
    if not k: continue
    for c in k:
        if os.path.exists(seg(c) + '.ok'): os.remove(seg(c) + '.ok')
    cmd = ' && '.join(f'"{sys.executable}" render.py seg {P[c][0]} {P[c][1]} "{seg(c)}" && touch "{seg(c)}.ok"' for c in k)
    ps.append(subprocess.Popen(cmd, shell=True, cwd=D))
for p in ps:
    if p.wait(): sys.exit('parça hatası')
print('render', round(time.time() - t0), 'sn')
if anlatim: sys.exit(0)
with open(os.path.join(G, 'f_list.txt'), 'w') as f:
    for c in [s[0] for s in SHOTS] + ['KAP']: f.write(f"file 'f_{c}.mp4'\n")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(G, 'f_list.txt'), '-i', os.path.join(D, 'audio', 'mix.wav'),
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{TOTAL:.3f}', '-movflags', '+faststart', out], check=True)
print(out, round(os.path.getsize(out) / 1e6), 'MB')
