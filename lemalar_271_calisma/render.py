# Tam render: planlar zaman çizelgesi → kareler (4 süreç, parçalı) → ara dosyalar → birleştirme.
# Kullanım: python3 render.py [--onizleme] [--bas T --son T] [--sadece p05]
#   --onizleme: 540x960, 15 fps hızlı hareket önizlemesi (Düstur durağı için)
import sys, os, importlib, json, math, subprocess, time, numpy as np, cv2
from multiprocessing import Process
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
from motor import FW, FH

OFFSET = 0.5                     # video t = ses t + 0.5
ZAMAN = json.load(open(os.path.join(W, 'zaman_cizelgesi.json')))   # [{plan, t0, t1}] SES saniyesi; son öğe 'kapanis'

GECIS = 0.6   # son plandan (kitapsız) bahçeye çapraz geçiş; kitaplar bunun bitiminde belirir (kapanis.KITAP_BAS)
_YUK = {}
def yukle(i):
    """Planı istendiğinde yükler; bellekte en çok iki plan tutar."""
    if i not in _YUK:
        for j in [j for j in _YUK if abs(j - i) > 1]: del _YUK[j]
        z = ZAMAN[i]
        if z['plan'] == 'kapanis':
            import kapanis; _YUK[i] = kapanis.Kapanis(z['t0'], z['t1'])
        else: _YUK[i] = importlib.import_module(f"planlar.{z['plan']}").plan()
    return _YUK[i]

def kare_uret(t, yazi_bas):
    n = len(ZAMAN); i = next((k for k, z in enumerate(ZAMAN) if z['t0'] <= t < z['t1']), 0 if t < ZAMAN[0]['t0'] else n - 1); z = ZAMAN[i]
    if z['plan'] == 'kapanis' and t < z['t0'] + GECIS:
        u = (t - z['t0']) / GECIS; u = u * u * (3 - 2 * u); f = yukle(i - 1).ciz(t) * (1 - u) + yukle(i).ciz(t) * u
    else: f = yukle(i).ciz(t)
    return yazi_bas(f, t) if yazi_bas else f

def isci(k, n0, n1, fps, olcek, cikti):
    import yazi; yb = yazi.yazi_bas; w, h = int(FW * olcek), int(FH * olcek); import numba; numba.set_num_threads(1); cv2.setNumThreads(1)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium' if olcek == 1 else 'veryfast', '-crf', '8' if olcek == 1 else '18', '-pix_fmt', 'yuv444p' if olcek == 1 else 'yuv420p', cikti]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE); t0 = time.time()
    for n in range(n0, n1):
        f = kare_uret(n / fps - OFFSET, yb); im = np.clip(f * 255 + 0.5, 0, 255).astype(np.uint8)
        if olcek != 1: im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        pr.stdin.write(im.tobytes())
        if (n - n0) % 100 == 0: print(f'[{k}] {n}/{n1} {time.time() - t0:.0f}s', flush=True)
    pr.stdin.close(); pr.wait(); print(f'[{k}] TAMAM {time.time() - t0:.0f}s', flush=True)

def main():
    on = '--onizleme' in sys.argv
    fps = 15 if on else 30; olcek = 0.5 if on else 1.0
    a = sys.argv
    sure = ZAMAN[-1]['t1'] + OFFSET
    bas = float(a[a.index('--bas') + 1]) + OFFSET if '--bas' in a else 0.0
    son = float(a[a.index('--son') + 1]) + OFFSET if '--son' in a else sure
    N0, N1 = int(round(bas * fps)), int(round(son * fps)); os.makedirs(os.path.join(W, 'parca'), exist_ok=True)
    K = 4; sinir = np.linspace(N0, N1, K + 1).astype(int); ps, dosyalar = [], []
    for k in range(K):
        d = os.path.join(W, 'parca', f"{'on' if on else 'tam'}_{k}.mp4"); dosyalar.append(d); p = Process(target=isci, args=(k, sinir[k], sinir[k + 1], fps, olcek, d)); p.start(); ps.append(p)
    for p in ps: p.join()
    if any(p.exitcode for p in ps): sys.exit('HATA: işçi çöktü ' + str([p.exitcode for p in ps]))
    lst = os.path.join(W, 'parca', 'liste.txt')
    open(lst, 'w').write(''.join(f"file '{d}'\n" for d in dosyalar))
    out = os.path.join(W, 'onizleme.mp4' if on else 'video_sessiz.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    print('bitti:', out)

if __name__ == '__main__':
    main()
