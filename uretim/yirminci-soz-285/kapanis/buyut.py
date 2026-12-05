import sys, numpy as np, torch, time
from PIL import Image
from transformers import Swin2SRForImageSuperResolution, Swin2SRImageProcessor
torch.set_num_threads(4)
name = 'caidas/swin2SR-classical-sr-x2-64'
model = Swin2SRForImageSuperResolution.from_pretrained(name).eval()
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32) / 255.0
H, W, _ = img.shape
T, O, S = 192, 16, 2
out = np.zeros((H * S, W * S, 3), np.float32); wsum = np.zeros((H * S, W * S, 1), np.float32)
ramp = lambda n: np.minimum(np.minimum(np.arange(n) + 1, n - np.arange(n)), O * S).astype(np.float32) / (O * S)
t0 = time.time()
ys = list(range(0, max(1, H - O), T - 2 * O)); xs = list(range(0, max(1, W - O), T - 2 * O))
for y in ys:
    for x in xs:
        y0, x0 = min(y, H - T), min(x, W - T)
        tile = img[y0:y0 + T, x0:x0 + T]
        th, tw = tile.shape[:2]
        ph, pw = (8 - th % 8) % 8, (8 - tw % 8) % 8
        tp = np.pad(tile, ((0, ph), (0, pw), (0, 0)), mode='reflect')
        with torch.no_grad():
            r = model(torch.from_numpy(tp).permute(2, 0, 1)[None]).reconstruction[0].permute(1, 2, 0).numpy()
        r = np.clip(r[:th * S, :tw * S], 0, 1)
        wy, wx = ramp(th * S), ramp(tw * S)
        wgt = (wy[:, None] * wx[None, :])[..., None]
        out[y0 * S:y0 * S + th * S, x0 * S:x0 * S + tw * S] += r * wgt
        wsum[y0 * S:y0 * S + th * S, x0 * S:x0 * S + tw * S] += wgt
print('tiles', len(ys) * len(xs), 'time', round(time.time() - t0, 1))
res = out / np.maximum(wsum, 1e-6)
Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(sys.argv[2])
