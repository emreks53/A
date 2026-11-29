#!/usr/bin/env python3
"""Post-processing for the nook shot (system python3, Pillow + numpy + ImageMagick).
  python3 post_nook.py depth <workdir>  -> nook_depth.png (16-bit grey, near = white)
  python3 post_nook.py final <workdir>  -> nook_final.png / nook_nocurtain.png (8-bit sRGB) from the *_16.png
                                          renders, plus nook_preview.jpg (540x960)
"""
import sys, os, subprocess
import numpy as np
from PIL import Image
mode = sys.argv[1]
wd = sys.argv[2] if len(sys.argv) > 2 else '.'
J = lambda n: os.path.join(wd, n)
if mode == 'depth':
    d = np.clip(np.load(J('tex_nook/depth_norm.npy')), 0, 1)
    Image.fromarray(np.round(d * 65535).astype(np.uint16), mode='I;16').save(J('nook_depth.png'))
    print('depth written', d.shape)
elif mode == 'final':
    for src, dst in (('nook_final_16.png', 'nook_final.png'), ('nook_nocurtain_16.png', 'nook_nocurtain.png')):
        if os.path.exists(J(src)):
            subprocess.run(['convert', J(src), '-depth', '8', '-define', 'png:color-type=2', J(dst)], check=True)
            print('8-bit', dst)
    if os.path.exists(J('nook_final.png')):
        Image.open(J('nook_final.png')).convert('RGB').resize((540, 960), Image.LANCZOS).save(J('nook_preview.jpg'), quality=92)
elif mode == 'depthnpy':
    npy, out = sys.argv[2], sys.argv[3]
    d = np.clip(np.load(npy), 0, 1)
    Image.fromarray(np.round(d * 65535).astype(np.uint16), mode='I;16').save(out)
    print('depth written', out)
