# Tam render, plan parçaları hâlinde: 4 süreç iş kuyruğundan parça alır; her parça parca/tam_<plan>_<j>.mp4 (yuv444p, CRF 10, BT.709).
# Kullanım: python3 render_tam.py [--plan p10,p03,...]   (verilmezse kapanis dışındaki bütün planlar; kapanis ayrıca istenir)
#           python3 render_tam.py --birlestir              (bütün parçalar → video_sessiz.mp4, H.264 yuv420p CRF 17 +faststart)
import sys, os, json, math, subprocess, time, numpy as np, cv2, glob
from multiprocessing import Process, Queue
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W); FPS = 30
from render import ZAMAN, OFFSET, kare_uret; from motor import FW, FH
RENK = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
def sinirlar():
    """Her planın kare aralığı [n0, n1)."""
    n = lambda t: int(math.ceil((t + OFFSET) * FPS - 1e-6)); B = [0] + [n(z['t0']) for z in ZAMAN[1:]] + [int(round((ZAMAN[-1]['t1'] + OFFSET) * FPS))]; return {z['plan']: (B[i], B[i + 1]) for i, z in enumerate(ZAMAN)}
def parcalar(ad, a, b, en_cok=140):
    k = max(1, math.ceil((b - a) / en_cok)); s = np.linspace(a, b, k + 1).astype(int); return [(ad, j, int(s[j]), int(s[j + 1])) for j in range(k)]
def isci(q, no):
    import yazi, numba; numba.set_num_threads(1); cv2.setNumThreads(1); yb = yazi.yazi_bas
    while True:
        i = q.get()
        if i is None: return
        ad, j, a, b = i; yol = os.path.join(W, 'parca', f'tam_{ad}_{j}.mp4'); t0 = time.time()
        pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv444p', *RENK, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-threads', '1', yol + '.tmp.mp4'], stdin=subprocess.PIPE)
        for n in range(a, b): pr.stdin.write(np.clip(kare_uret(n / FPS - OFFSET, yb) * 255 + .5, 0, 255).astype(np.uint8).tobytes())
        pr.stdin.close(); assert pr.wait() == 0; os.replace(yol + '.tmp.mp4', yol); print(f'[{no}] {ad}_{j} {b - a} kare {time.time() - t0:.0f}s', flush=True)
def main():
    S = sinirlar(); os.makedirs(os.path.join(W, 'parca'), exist_ok=True)
    if '--birlestir' in sys.argv:
        L = [os.path.join(W, 'parca', f'tam_{z["plan"]}_{p[1]}.mp4') for z in ZAMAN for p in parcalar(z['plan'], *S[z['plan']])]; ek = [d for d in L if not os.path.exists(d)]
        if ek: sys.exit('EKSİK PARÇA: ' + ', '.join(map(os.path.basename, ek)))
        open(os.path.join(W, 'parca', 'liste_tam.txt'), 'w').write(''.join(f"file '{d}'\n" for d in L)); crf = sys.argv[sys.argv.index('--crf') + 1] if '--crf' in sys.argv else '17'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(W, 'parca', 'liste_tam.txt'), '-vf', 'format=yuv420p', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-profile:v', 'high', '-level:v', '4.1', '-refs', '4', *RENK, '-movflags', '+faststart', os.path.join(W, 'video_sessiz.mp4')], check=True); print('bitti'); return
    ad = sys.argv[sys.argv.index('--plan') + 1].split(',') if '--plan' in sys.argv else [z['plan'] for z in ZAMAN if z['plan'] != 'kapanis']; q = Queue()
    for a in ad:
        for f in glob.glob(os.path.join(W, 'parca', f'tam_{a}_[0-9]*.mp4')): os.remove(f)
        for p in parcalar(a, *S[a]): q.put(p)
    P = [Process(target=isci, args=(q, k)) for k in range(4)]; [q.put(None) for _ in P]; [p.start() for p in P]; [p.join() for p in P]
    if any(p.exitcode for p in P): sys.exit('HATA: ' + str([p.exitcode for p in P]))
    print('TAMAM', flush=True)
if __name__ == '__main__': main()
