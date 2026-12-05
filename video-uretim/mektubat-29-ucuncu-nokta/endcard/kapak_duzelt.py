# process.py SRC OUT_FULL OUT_PREVIEW_DIR
# Fix the AI cover lettering and colours of the client's closing photograph:
#  - Qur'an: remove the AI pseudo-calligraphy inside the cartouche (inpaint), recolour the cover to #144173,
#    turn the embossed ornaments white, set verified white text: القرآن الكريم + italic "Kur'ân-ı Kerîm".
#  - Risale (Mektubat): shift the leather colour to #D68661 in Lab, keeping the embossing and shading.
#  - Upscale for the 1080x1920 frame with a little headroom for the camera push-in.
import sys, json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT, PREV = sys.argv[1], sys.argv[2], sys.argv[3]
FONT_AR = sys.argv[4]
FONT_IT = sys.argv[5]
im = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]
rng = np.random.default_rng(7)

def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def from_lab(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    Mi = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
    c = xyz @ Mi.T
    c = np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)
    return np.clip(c * 255, 0, 255)

def hexrgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

yy, xx = np.mgrid[0:H, 0:W]
L = im @ np.array([0.299, 0.587, 0.114], np.float32)

# ------------------------------------------------------------------ the Qur'an
QX0, QX1, QY0, QY1 = 425, 813, 968, 1493
inQ = (xx >= QX0) & (xx <= QX1) & (yy >= QY0) & (yy <= QY1)
blue = (im[..., 2] > im[..., 0] + 14) & (im[..., 2] >= im[..., 1] - 6)
qmask = inQ & blue
# soft edge (avoid hard seams against the thumb / grass)
qsoft = cv2.GaussianBlur(qmask.astype(np.float32), (0, 0), 1.2)

# cartouche interior (fitted ogee, slightly inset from the raised rim)
CX, YT, YB, CW, EX, EXT = 620, 1133, 1275, 63, 0.62, 0.44
def ogee_mask(inset=0.0):
    u = np.clip((yy - YT) / (YB - YT), 0, 1)
    w = CW * np.sin(np.pi * u) ** np.where(u < 0.5, EXT, EX) - inset
    return (yy > YT + inset) & (yy < YB - inset) & (np.abs(xx - CX) < w)
inner = ogee_mask(2.5)
# 1) remove the AI lettering: strokes (embossed highlight + shadow) differ from the plain field
field = np.median(im[inner & (L < np.percentile(L[inner], 45))], axis=0)
Lf = float(field @ np.array([0.299, 0.587, 0.114]))
stroke = inner & (np.abs(L - Lf) > 9)
stroke = cv2.dilate(stroke.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool) & ogee_mask(1.0)
img8 = np.clip(im, 0, 255).astype(np.uint8)
inp = cv2.inpaint(img8, stroke.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA).astype(np.float32)
# even out the inpainted field: a smooth field with matched fine grain (leather), keeping the rim untouched
fieldmask = ogee_mask(3.5)
core = ogee_mask(9.0)
A_ = np.stack([xx[core], yy[core], np.ones(core.sum())], 1).astype(np.float64)
sm = np.zeros_like(inp)
for c in range(3):
    coef, *_ = np.linalg.lstsq(A_, inp[..., c][core].astype(np.float64), rcond=None)
    sm[..., c] = (coef[0] * xx + coef[1] * yy + coef[2]).astype(np.float32)
grain = rng.normal(0, 1.6, (H, W, 1)).astype(np.float32)
grain = cv2.GaussianBlur(grain[..., 0], (0, 0), 0.6)[..., None] * 1.6
k = cv2.GaussianBlur(fieldmask.astype(np.float32), (0, 0), 1.5)[..., None]
im = np.where(stroke[..., None] | fieldmask[..., None], inp, im)
im = im * (1 - k) + (sm + grain) * k

# 2) recolour the cover to #144173 (base = dark leather between the ornaments)
Lq = im @ np.array([0.299, 0.587, 0.114], np.float32)
lo, hi = np.percentile(Lq[qmask], 30), np.percentile(Lq[qmask], 55)
base_sel = qmask & (Lq >= lo) & (Lq <= hi)
base = np.median(im[base_sel], axis=0)
target = hexrgb('#144173')
gain = np.clip(target / np.maximum(base, 1), 0.75, 1.45)
rec = np.clip(im * gain, 0, 255)
# 3) white ornaments: raised parts (lighter than the base) go to a white foil, keeping their shading
Lb = float(base @ np.array([0.299, 0.587, 0.114]))
m = np.clip((Lq - Lb - 16) / 62.0, 0, 1); m = m * m * (3 - 2 * m)
m = m * (~fieldmask)                       # the cartouche field stays leather blue
shade = 0.70 + 0.30 * np.clip((Lq - Lb) / 120.0, 0, 1)
white = np.array([236, 239, 242], np.float32)[None, None, :] * shade[..., None]
qcol = rec * (1 - 0.92 * m[..., None]) + white * (0.92 * m[..., None])
im = im * (1 - qsoft[..., None]) + qcol * qsoft[..., None]

# 4) verified lettering, white foil stamped into the cartouche
S = 4  # supersample
cw, chh = (CW * 2 + 20) * S, (YB - YT + 20) * S
lay = Image.new('L', (cw, chh), 0)
d = ImageDraw.Draw(lay)
fa = ImageFont.truetype(FONT_AR, 36 * S, layout_engine=ImageFont.Layout.RAQM)
ft = ImageFont.truetype(FONT_IT, 12.5 * S)
ox, oy = CX - CW - 10, YT - 10           # layer origin in image px
def put(text, font, cx, y_base, **kw):
    b = d.textbbox((0, 0), text, font=font, anchor='ls', **kw)
    w = b[2] - b[0]
    d.text(((cx - ox) * S - w / 2 - b[0], (y_base - oy) * S), text, font=font, fill=255, anchor='ls', **kw)
put('القرآن', fa, CX + 1, 1181, direction='rtl', language='ar')
put('الكريم', fa, CX + 1, 1219, direction='rtl', language='ar')
put("Kur'ân-ı Kerîm", ft, CX, 1243)
alpha = np.asarray(lay.resize((cw // S, chh // S), Image.LANCZOS)).astype(np.float32) / 255.0
alpha = cv2.GaussianBlur(alpha, (0, 0), 0.35)
A = np.zeros((H, W), np.float32); A[oy:oy + alpha.shape[0], ox:ox + alpha.shape[1]] = alpha
# stamped look: a soft dark impression just below/right, then the white foil with a slight top-light shading
sh = np.roll(np.roll(A, 1, 0), 1, 1)
sh = cv2.GaussianBlur(sh, (0, 0), 0.8) * (1 - A)
im = im * (1 - 0.32 * sh[..., None])
foil = np.array([240, 242, 244], np.float32)[None, None, :] * (0.93 + 0.07 * np.clip((1205 - yy) / 80.0, -1, 1))[..., None]
im = im * (1 - A[..., None]) + foil * A[..., None]
im = im + rng.normal(0, 1.2, im.shape).astype(np.float32) * A[..., None]

# ------------------------------------------------------------------ the Risale (Mektubat) → #D68661
MX0, MX1, MY0, MY1 = 70, 428, 1012, 1490
inM = (xx >= MX0) & (xx <= MX1) & (yy >= MY0) & (yy <= MY1)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
orange = (R > 90) & ((R - B) / np.maximum(R, 1) > 0.45) & (G < 0.68 * R)
mmask = inM & orange
msoft = cv2.GaussianBlur(mmask.astype(np.float32), (0, 0), 1.2)
lab = to_lab(im)
bl = np.median(lab[mmask & (L < np.percentile(L[mmask], 60))], axis=0)
tl = to_lab(hexrgb('#D68661')[None, None, :])[0, 0]
delta = tl - bl
lab2 = lab + delta[None, None, :]
mcol = from_lab(lab2)
im = im * (1 - msoft[..., None]) + mcol * msoft[..., None]

out = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
out.save(PREV + '/fixed_native.png')
# upscale for the frame (cover 1080x1920 with 8 % headroom for the push-in), gentle sharpening
big = out.resize((1166, 2073), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2))
big.save(OUT, quality=95, subsampling=0)
out.crop((420, 960, 820, 1500)).save(PREV + '/fixed_quran.png')
out.crop((60, 1005, 435, 1495)).save(PREV + '/fixed_mektubat.png')
out.crop((530, 1110, 720, 1300)).resize((570, 570), Image.LANCZOS).save(PREV + '/fixed_medallion.png')
print(json.dumps({'field': field.round(1).tolist(), 'q_base': base.round(1).tolist(), 'gain': gain.round(3).tolist(),
                  'm_base_lab': bl.round(1).tolist(), 'm_target_lab': tl.round(1).tolist()}))
