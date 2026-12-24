# render.py — anlatım bölümünü (ve varsa kapanışı) paralel işçilerle kodlar.
# python3 render.py --olcek 0.5 --crf 24 --cikti onizleme.mp4          (hareket önizlemesi)
# python3 render.py --cikti video_sessiz.mp4                            (tam boy, CRF 17)
import sys, os, time, argparse, subprocess as sp, multiprocessing as mp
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
    man = Manalar()
    w, h = int(round(W * A.olcek)), int(round(H * A.olcek))
    ff = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}',
                   '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                   '-c:v', 'libx264', '-preset', A.preset, '-crf', str(A.crf), '-g', '60',
                   '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                   yol], stdin=sp.PIPE)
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
    ff.stdin.close(); assert ff.wait() == 0, yol
    print(f'  parça {k}: kare {n0}–{n1 - 1} {time.time() - t_bas:.0f} sn', flush=True)
    return k, yol

if __name__ == '__main__':
    son = A.son if A.son is not None else sure_toplam()
    N0, N1 = round(A.bas * FPS), round(son * FPS)
    os.makedirs('parcalar', exist_ok=True)
    isler = [(k, n, min(N1, n + A.parca), f'parcalar/p{k:02d}.mp4') for k, n in enumerate(range(N0, N1, A.parca))]
    import kapanis
    agir = lambda i: -{6: 3, 7: 2, 8: 2}.get(kapanis.sahne_no((i[1] + i[2]) / 2 / FPS), 1)      # uzun süren sahneler önce
    t0 = time.time()
    with mp.get_context('fork').Pool(min(A.isci, len(isler))) as havuz:
        yollar = [y for _, y in sorted(havuz.imap_unordered(isci, sorted(isler, key=agir)))]
    assert len(yollar) == len(isler)
    open('parcalar/liste.txt', 'w').write(''.join(f"file '{os.path.basename(y)}'\n" for y in yollar))
    sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'parcalar/liste.txt',
            '-c', 'copy', A.cikti], check=True)
    print('bitti', A.cikti, f'{time.time() - t0:.0f} sn', N1 - N0, 'kare')
