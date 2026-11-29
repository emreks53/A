# Son sahne katmanlarını JS (scenes/s27.js) için ham dosyalara çevirir; çıktılar books/ içine yazılır.
#
# Katmanlı düzen (Blender: build_nook.py, v3):
#   nook_plate.png        yakın nesneler (kitap yığını, çay takımı, açık kitap) ve perde kameradan gizli temiz arka plan
#   nook_plate_depth.png  onun derinliği
#   nook_obj_<ad>.png     yakın nesne tek başına (düz alfa), <ad> = stack | tea | book; nook_obj_<ad>_depth.png
#   nook_curtain.png      tül perde (düz alfa), nook_curtain_depth.png
#   nook_view.png|jpg     camın ardındaki manzara (sonsuz uzaklık katmanı)
#   nook_masks.png        R = pencere camı (G = Kur'an, B = sayfa)
# Eski düzen (v2): nook_nocurtain.png + nook_depth.png (+ nook_front.png: perdeyi örten çay takımı) — yedek olarak desteklenir.
#
# Derinlik PNG'leri: 16 bit, doğrusal, beyaz = yakın; aralık nook_depth_range.json; 0 = nesne yok / dış manzara.
# Çıktılar: nook_plate.rgba, nook_plate_depth.f32, nook_obj_*.rgba / *_depth.f32, nook_curtain.rgba / _depth.f32,
#           nook_view.rgba, nook_masks.rgba (A = perdenin önündeki nesneler, eski düzen için), nook_layers.json
# Kullanım: python3 prep_layers.py nook [kaynak_klasör]
import sys, json, os
import numpy as np
from PIL import Image
from scipy import ndimage

pre = sys.argv[1] if len(sys.argv) > 1 else 'nook'
src = sys.argv[2] if len(sys.argv) > 2 else '.'
S = (1440, 2560)
P = lambda name: os.path.join(src, f'{pre}_{name}')
rng = json.load(open(P('depth_range.json')))
LJ = {}

def save_rgba(path, dst):
    im = Image.open(path).convert('RGBA'); assert im.size == S, (path, im.size)
    open(dst, 'wb').write(im.tobytes()); return np.asarray(im)

def load_depth(path):
    d = np.asarray(Image.open(path)).astype(np.float32)
    if d.ndim == 3: d = d[..., 0]
    v = d / (65535.0 if d.max() > 255 else 255.0)
    z = rng['far_m'] - v * (rng['far_m'] - rng['near_m'])
    return z, v > 1e-5

def soften(z, R):
    # Kenar yırtılmasını önlemek için: yakın değerler R px dışa genişletilir (nesnenin kendi kenarı katı kalır),
    # sonra yumuşatılır; açılan arka plan nesnenin dışındaki dar bir şeritte lastik gibi esner, hayalet kenar oluşmaz.
    zs = ndimage.gaussian_filter(ndimage.minimum_filter(z, size=2 * R + 1), sigma=R / 2.0)
    return np.minimum(zs, z)

def fill(z, valid):
    # nesnenin bulunmadığı yerlere en yakın geçerli derinlik (ters eşleme kenarda kararlı olsun)
    if valid.all(): return z
    idx = ndimage.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    return z[idx[0], idx[1]]

def bbox(alpha):
    ys, xs = np.where(alpha > 3)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None

def rm(f):
    if os.path.exists(f): os.remove(f)

def fix_curtain(path, dst):
    # Tül kumaşın içe dönük kıvrım diplerinde Blender'ın verdiği zifiri koyu lekeler gerçek tülde olmaz (arkadan ışık alır):
    # bu pikseller çevredeki kumaş renginin gölgeli hâliyle yumuşakça doldurulur.
    im = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)
    rgb, al = im[..., :3], im[..., 3] / 255.0
    L = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    ok = ((L >= 100) & (al > 0.2)).astype(np.float32)
    wsum = ndimage.gaussian_filter(ok, 22) + 1e-6
    fillc = np.dstack([ndimage.gaussian_filter(rgb[..., c] * ok, 22) / wsum for c in range(3)])
    w = np.clip((100 - L) / 60.0, 0, 1); w = w * w * (3 - 2 * w); w *= (al > 0.05)
    rgb = rgb * (1 - w[..., None]) + fillc * 0.74 * w[..., None]
    out = np.dstack([np.clip(rgb, 0, 255), im[..., 3]]).astype(np.uint8)
    open(dst, 'wb').write(out.tobytes()); return out

def fix_tea(path, dst):
    # Çay: koyu, berrak "tavşan kanı" kırmızı-kehribar (açık pembe/somon tonlar koyulaştırılır); tabak ve cam etkilenmez.
    im = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    ratio = r / (g + 1.0)
    w = np.clip((ratio - 1.25) / 0.3, 0, 1); w = w * w * (3 - 2 * w)
    im[..., 0] = r * (1 - 0.16 * w); im[..., 1] = g * (1 - 0.3 * w); im[..., 2] = b * (1 - 0.48 * w)
    out = np.clip(im, 0, 255).astype(np.uint8)
    open(dst, 'wb').write(out.tobytes()); return out

layered = os.path.exists(P('plate.png'))
LJ['layered'] = layered
if layered:
    save_rgba(P('plate.png'), f'{pre}_plate.rgba')
    z, valid = load_depth(P('plate_depth.png'))
    soften(z, 4).astype('<f4').tofile(f'{pre}_plate_depth.f32')
    print('plate', float(z.min()), float(z.max()))
    for n in ('stack', 'tea', 'book'):
        if not os.path.exists(P(f'obj_{n}.png')): continue
        a = fix_tea(P(f'obj_{n}.png'), f'{pre}_obj_{n}.rgba') if n == 'tea' else save_rgba(P(f'obj_{n}.png'), f'{pre}_obj_{n}.rgba')
        zo, vo = load_depth(P(f'obj_{n}_depth.png'))
        ndimage.gaussian_filter(fill(zo, vo), 4.0).astype('<f4').tofile(f'{pre}_obj_{n}_depth.f32')   # yumuşak: kenarda tırtıl/titreme olmasın
        LJ[n] = bbox(a[..., 3]); print('obj', n, LJ[n])
else:
    base = P('nocurtain.png') if os.path.exists(P('nocurtain.png')) else P('final.png')
    save_rgba(base, f'{pre}_plate.rgba')
    z, valid = load_depth(P('depth.png'))
    soften(z, 14).astype('<f4').tofile(f'{pre}_plate_depth.f32')
    print('plate (eski düzen):', base)
    for n in ('stack', 'tea', 'book'):
        rm(f'{pre}_obj_{n}.rgba'); rm(f'{pre}_obj_{n}_depth.f32')
for f in ('base.rgba', 'depth.f32'):  # eski adlandırma kalmasın
    rm(f'{pre}_{f}')

if os.path.exists(P('curtain.png')):
    a = fix_curtain(P('curtain.png'), f'{pre}_curtain.rgba'); LJ['curtain'] = bbox(a[..., 3])
    if os.path.exists(P('curtain_depth.png')):
        zc, vc = load_depth(P('curtain_depth.png'))
        fill(zc, vc).astype('<f4').tofile(f'{pre}_curtain_depth.f32')
    else:
        rm(f'{pre}_curtain_depth.f32')
    print('curtain', LJ['curtain'])
for ext in ('png', 'jpg'):
    if os.path.exists(P('view.' + ext)):
        save_rgba(P('view.' + ext), f'{pre}_view.rgba'); print('view', ext); break

m = np.asarray(Image.open(P('masks.png')).convert('RGB')).copy()
fr = np.asarray(Image.open(P('front.png')).convert('L')) if os.path.exists(P('front.png')) else np.zeros(m.shape[:2], np.uint8)
open(f'{pre}_masks.rgba', 'wb').write(np.dstack([m, fr]).astype(np.uint8).tobytes())
json.dump(LJ, open(f'{pre}_layers.json', 'w'))
print('ok', LJ)
