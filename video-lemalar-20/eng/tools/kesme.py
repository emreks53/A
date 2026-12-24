# kesme.py VIDEO — videodaki sert kesmeler yalnız sahne sınırlarında olmalı (beklenmeyen kesme/geri dönüş = hata)
import sys, re, subprocess as sp, numpy as np
sc = [float(x) for x in re.findall(r"id: 'S\d+', t0: ([\d.]+)", open('/home/user/W/eng/timeline.js', encoding='utf-8').read())]
raw = sp.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', 'scale=90:160:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90, 3).astype(np.int16); d = np.abs(f[1:] - f[:-1]).max(3).mean((1, 2))
cut = [i + 1 for i in range(len(d)) if d[i] > 14 and d[i] > 3.5 * np.median(d[max(0, i - 8):i + 9])]
bek = [int(np.ceil(t * 30 - 1e-6)) for t in sc[1:-1]]          # son sınır (kapanış) çapraz geçiştir, kesme değildir
fazla = [c for c in cut if min(abs(c - b) for b in bek) > 1]; eksik = [b for b in bek if min(abs(c - b) for c in cut) > 1]
print(f'kesme {len(cut)}, beklenen {len(bek)}', '| BEKLENMEYEN:' if fazla else '| beklenmeyen yok', [round(c / 30, 2) for c in fazla], '| algılanmayan sınır:', [round(b / 30, 2) for b in eksik])
