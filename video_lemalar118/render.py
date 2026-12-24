# render.py — anlatım bölümünü (ve varsa kapanışı) paralel işçilerle kodlar.
# python3 render.py --olcek 0.5 --crf 24 --cikti onizleme.mp4          (hareket önizlemesi)
# python3 render.py --cikti video_sessiz.mp4                            (tam boy, CRF 17)
# python3 render.py --son 82.9 --yalniz 7-13 --cikti anlatim_1080.mp4   (yalnız 7–13. parçalar, yani 21–42. saniyeler yeniden çizilir; ötekiler parcalar/ içindeki son halleriyle birleşir)
import sys, os, time, argparse, subprocess as sp, multiprocessing as mp
from multiprocessing.connection import wait
import numpy as np

FPS = 30
p = argparse.ArgumentParser()
p.add_argument('--olcek', type=float, default=1.0)
p.add_argument('--crf', type=int, default=17)
p.add_argument('--preset', default='slow')
p.add_argument('--bas', type=float, default=0.0)
p.add_argument('--son', type=float, default=None)
p.add_argument('--isci', type=int, default=4)
p.add_argument('--parca', type=int, default=90)      # kare: işçiler küçük parçaları sırayla alır (sahnelerin çizim süresi çok farklı)
p.add_argument('--yalniz', default=None)              # yeniden çizilecek parçalar: "0-2,7"
p.add_argument('--cikti', default='video_sessiz.mp4')
A = p.parse_args()

def sure_toplam():
    import kapanis
    return kapanis.SON

def isci(arg):
    k, n0, n1, yol = arg
    import skia
    import sahneler as S, kapanis
    from yazi import Manalar
    from motor import W, H
    man = Manalar(); gecici = f'{yol[:-4]}.yarim{os.getpid()}.mp4'      # parça ancak bitince asıl adını alır
    w, h = int(round(W * A.olcek)), int(round(H * A.olcek))
    ff = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}',
                   '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                   '-c:v', 'libx264', '-preset', A.preset, '-crf', str(A.crf), '-g', '60',
                   '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                   gecici], stdin=sp.PIPE)
    surf = skia.Surface(w, h); cv = surf.getCanvas()
    aktif = {}
    def sahne(i):
        if i not in aktif:
            aktif.clear(); aktif[i] = S.SAHNELER[i]()
            assert (aktif[i].t0, aktif[i].t1) == kapanis.SINIRLAR[i], (i, aktif[i].t0, aktif[i].t1)
        return aktif[i]
    t_bas = time.time()
    for n in range(n0, n1):
        t = n / FPS
        cv.clear(skia.Color(0, 0, 0)); cv.save(); cv.scale(A.olcek, A.olcek)
        kapanis.ciz(cv, t, sahne, man)
        cv.restore()
        arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close(); assert ff.wait() == 0, yol; os.replace(gecici, yol)
    print(f'  parça {k}: kare {n0}–{n1 - 1} {time.time() - t_bas:.0f} sn', flush=True)

def bos_bellek():
    """kalan bellek (GB); denetim grubunun sınırı varsa ona göre"""
    b = next(int(l.split()[1]) for l in open('/proc/meminfo') if l.startswith('MemAvailable')) / 1e6
    try:
        g = '/sys/fs/cgroup' + open('/proc/self/cgroup').read().strip().split(':')[-1]; m = open(g + '/memory.max').read().strip()
        if m != 'max': st = dict(l.split() for l in open(g + '/memory.stat')); b = min(b, (int(m) - int(open(g + '/memory.current').read()) + int(st['inactive_file']) + int(st['active_file'])) / 1e9)
    except OSError: pass
    return b

def kos(isler, n):
    """her parça kendi sürecinde çizilir: belleği hemen geri döner; bellek yetmeyip ölen parça yeniden çizilir (havuz böyle bir parçayı sonsuza dek beklerdi)"""
    ctx = mp.get_context('fork'); bekleyen, calisan, ayri = list(isler), {}, {}
    while bekleyen or calisan:
        while bekleyen and len(calisan) < n and (not calisan or bos_bellek() > 3.6):
            i = bekleyen.pop(0); q = ctx.Process(target=isci, args=(i,)); q.start(); calisan[q.sentinel] = (q, i); time.sleep(4)
        for s in wait(list(calisan), timeout=15):
            q, i = calisan.pop(s); q.join()
            if q.exitcode:
                ayri[i[0]] = ayri.get(i[0], 0) + 1; print(f'  parça {i[0]} yarıda kaldı (çıkış {q.exitcode}), yeniden çizilecek', flush=True); assert ayri[i[0]] < 4, i; bekleyen.append(i)

if __name__ == '__main__':
    son = A.son if A.son is not None else sure_toplam()
    N0, N1 = round(A.bas * FPS), round(son * FPS)
    KL = 'parcalar' if (A.bas, A.olcek, A.crf, A.parca) == (0.0, 1.0, 17, 90) else f'parcalar/b{A.bas:g}_o{A.olcek:g}_c{A.crf}_p{A.parca}'      # önizleme ve kapanış, anlatımın parçalarının üstüne yazmaz
    os.makedirs(KL, exist_ok=True)
    isler = [(k, n, min(N1, n + A.parca), f'{KL}/p{k:02d}.mp4') for k, n in enumerate(range(N0, N1, A.parca))]
    import kapanis
    agir = lambda i: -{6: 3, 7: 2, 8: 2}.get(kapanis.sahne_no((i[1] + i[2]) / 2 / FPS), 1)      # uzun süren sahneler önce
    sec = {k for q in A.yalniz.split(',') for k in range(int(q.split('-')[0]), int(q.split('-')[-1]) + 1)} if A.yalniz else {i[0] for i in isler}
    yeni = [i for i in isler if i[0] in sec]; assert yeni and all(os.path.exists(i[3]) for i in isler if i[0] not in sec), 'eski parçalar eksik: tam render gerekir'
    t0 = time.time()
    kos(sorted(yeni, key=agir), A.isci); yollar = [i[3] for i in isler]
    open(f'{KL}/liste.txt', 'w').write(''.join(f"file '{os.path.basename(y)}'\n" for y in yollar))
    sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{KL}/liste.txt',
            '-c', 'copy', A.cikti], check=True)
    kare = int(sp.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', A.cikti], capture_output=True, text=True).stdout.strip().strip(','))
    assert kare == N1 - N0, ('kare eksik', kare, N1 - N0)
    print('bitti', A.cikti, f'{time.time() - t0:.0f} sn', N1 - N0, 'kare')
