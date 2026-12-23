# Kare/segment üretici. Kullanım:
#   python3 render.py frames 3.2 5.5 ...        -> keyframes/f_XXXX.png (tam boy, mana dahil)
#   python3 render.py contact A [step] [scale]  -> keyframes/contact_A.png (plan boyunca kontak sayfası)
#   python3 render.py seg T0 T1 out.mp4 [scale] -> video segmenti (sessiz)
import sys, importlib, subprocess, numpy as np, os
from PIL import Image
from timeline import *
import mana
from lib import W, H
D = os.path.dirname(os.path.abspath(__file__))
_shots = {}
def shot_for(t):
    for code, t0, t1, mod in SHOTS:
        if t0 <= t < t1 or (code == SHOTS[-1][0] and t0 <= t < CLOSE_T0):
            if code not in _shots:
                _shots[code] = importlib.import_module(mod).build()
            return code, _shots[code]
    return None, None

_rng = np.random.default_rng(7)
FILM = (_rng.standard_normal((H, W)).astype(np.float32) * 1.0)   # yalnız bantlanmayı önleyen ince titrek (dither); stilin tanesi zaten resimde
def finish(rgb):
    f = rgb.astype(np.float32) + FILM[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)

_closing = None
def frame(t, with_text=True):
    global _closing
    if t >= CLOSE_T0:
        if _closing is None: _closing = importlib.import_module('closing')
        rgb = _closing.frame(t)
    else:
        code, sh = shot_for(t)
        im = sh.render(t)
        rgb = np.asarray(im.convert('RGB')).copy()
        rgb = finish(rgb)
    if with_text: rgb = mana.overlay(rgb, t)
    return rgb

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames':
        for a in sys.argv[2:]:
            t = float(a); rgb = frame(t)
            p = os.path.join(D, 'keyframes', f'f_{t:07.3f}.png'); Image.fromarray(rgb).save(p); print(p)
    elif cmd == 'contact':
        code = sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
        sc = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
        s = [x for x in SHOTS if x[0] == code][0]
        ts = np.arange(s[1], s[2] - 1e-6, step)
        tw, th = int(W * sc), int(H * sc); cols = 8
        rows = (len(ts) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
        for i, t in enumerate(ts):
            im = Image.fromarray(frame(float(t))).resize((tw, th), Image.LANCZOS)
            sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
        p = os.path.join(D, 'keyframes', f'contact_{code}.png'); sheet.save(p); print(p)
    elif cmd == 'seg':
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        sc = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
        ow, oh = int(W * sc) // 2 * 2, int(H * sc) // 2 * 2
        f0, f1 = frame_of(t0), frame_of(t1)
        q = ['-preset', 'slow', '-crf', '18', '-maxrate', '20M', '-bufsize', '40M'] if sc == 1 else ['-preset', 'veryfast', '-crf', '22']
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(FPS), '-i', '-',
                              '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', *q, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                              '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-video_track_timescale', '15360', out], stdin=subprocess.PIPE)
        for i in range(f0, f1):
            rgb = frame(frame_t(i))
            if sc != 1: rgb = np.asarray(Image.fromarray(rgb).resize((ow, oh), Image.BILINEAR))
            p.stdin.write(rgb.tobytes())
        p.stdin.close(); p.wait(); print(out, f1 - f0, 'kare')
