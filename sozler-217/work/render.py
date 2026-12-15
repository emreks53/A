# render.py [--onizleme] [--sahne A,B] — zaman.py'ye göre bütün kareleri işler, parça parça H.264'e yazar, birleştirir.
# Tam render: python3 render.py   -> cikti/video_sessiz.mp4
# Önizleme : python3 render.py --onizleme  -> 15 fps, 540x960 cikti/onizleme_sessiz.mp4
import sys, os, subprocess as sp, importlib, numpy as np, cv2, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor, zaman as Z

ONIZ = '--onizleme' in sys.argv
SEC = None
if '--sahne' in sys.argv:
    SEC = set(sys.argv[sys.argv.index('--sahne') + 1].split(','))
OUT = 'cikti'
os.makedirs(OUT + '/parca', exist_ok=True)
STEP = 2 if ONIZ else 1
TAG = ('o' if ONIZ else 't') + ('_' + ''.join(sorted(SEC)) if SEC else '')
OW, OH = (540, 960) if ONIZ else (1080, 1920)
FPS_OUT = Z.FPS // STEP

def sahne_of(t):
    if t >= Z.GECIS1: return 'K'
    for ad, t0, t1 in Z.SAHNELER:
        if t0 <= t < t1: return ad
    return 'F'

_cache = {}
def scene(ad):
    if ad not in _cache:
        if ad == 'K':
            import kapanis; _cache[ad] = kapanis.Kapanis(yer_tutucu=ONIZ)
        else:
            _cache[ad] = importlib.import_module('sahne_' + ad.lower()).build()
    return _cache[ad]

_txt = {}
def txt():
    if not _txt:
        import yazi
        _txt['mana'] = yazi.mana_katmani()
        _txt['kunye'] = yazi.kunye_katmani(Z.KUNYE_T0, **__import__('kapanis').KUNYE_YER)
    return _txt

def float_frame(ad, t):
    if ad == 'K':
        return scene('K').frame(t)
    sc = scene(ad)
    Tc, cam = motor.composite(sc, t)
    BL = sc.backlight(t, cam)
    BL = cv2.resize(BL, (motor.W, motor.H), interpolation=cv2.INTER_CUBIC)
    F = Tc * BL
    if sc.post is not None: F = sc.post(F, t, cam)
    F = motor.bloom(F, *sc.bloom)
    return motor.tonemap(F) * motor.vignette()

RNG = np.random.default_rng(12345)
def frame(t):
    ad = sahne_of(t)
    if Z.GECIS0 <= t < Z.GECIS1:
        u = (t - Z.GECIS0) / (Z.GECIS1 - Z.GECIS0); u = u * u * (3 - 2 * u)
        F = float_frame('F', t) * (1 - u) + float_frame('K', t) * u
    else:
        F = float_frame(ad, t)
    T = txt()
    F = T['mana'](F, t)
    if t >= Z.KUNYE_T0 - 0.01: F = T['kunye'](F, t)
    F = np.clip(F * 255 + RNG.uniform(-0.5, 0.5, (F.shape[0], F.shape[1], 1)).astype(np.float32), 0, 255).astype(np.uint8)
    if ONIZ: F = cv2.resize(F, (OW, OH), interpolation=cv2.INTER_AREA)
    return F

def enc_cmd(path):
    return ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS_OUT),
            '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast' if ONIZ else 'slow', '-crf', '20' if ONIZ else '17',
            '-pix_fmt', 'yuv420p', '-g', str(FPS_OUT * 2), '-bf', '2', '-x264-params', 'scenecut=0:open-gop=0',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', path]

def job(args):
    idx, frames = args
    cv2.setNumThreads(1)
    path = f'{OUT}/parca/{TAG}_{idx:04d}.mp4'
    p = sp.Popen(enc_cmd(path), stdin=sp.PIPE)
    t0 = time.time()
    for i in frames:
        p.stdin.write(frame(i / Z.FPS).tobytes())
    p.stdin.close(); p.wait()
    return idx, path, len(frames), round(time.time() - t0, 1)

def main():
    frames = list(range(0, Z.N_KARE, STEP))
    if SEC:
        frames = [i for i in frames if sahne_of(i / Z.FPS) in SEC]
    # parçalar: aynı sahneden en çok 48 ardışık kare
    jobs, cur, cur_ad = [], [], None
    for i in frames:
        ad = sahne_of(i / Z.FPS) + ('x' if Z.GECIS0 <= i / Z.FPS < Z.GECIS1 else '')
        if cur and (ad != cur_ad or len(cur) >= 48):
            jobs.append(cur); cur = []
        cur.append(i); cur_ad = ad
    if cur: jobs.append(cur)
    print(len(frames), 'kare,', len(jobs), 'parça')
    t0 = time.time()
    ctx = mp.get_context('fork')
    with ctx.Pool(4, maxtasksperchild=None) as pool:
        res = []
        for r in pool.imap_unordered(job, list(enumerate(jobs))):
            res.append(r); print(r, f'{len(res)}/{len(jobs)}', round(time.time() - t0), 's', flush=True)
    res.sort()
    lst = f'{OUT}/parca/liste_{TAG}.txt'
    with open(lst, 'w') as f:
        for _, p, _, _ in res: f.write(f"file '{os.path.abspath(p)}'\n")
    out = f'{OUT}/{"onizleme" if ONIZ else "video"}{"_" + "".join(sorted(SEC)) if SEC else ""}_sessiz.mp4'
    sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    print('yazıldı', out, round(time.time() - t0), 's')

if __name__ == '__main__':
    main()
