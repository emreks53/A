# Katman/kamera motoru: önceden boyanmış katmanlar afin dönüşümle hareket eder
import math, numpy as np
from PIL import Image
from lib import W, H

def mT(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)
def mS(sx, sy=None):
    if sy is None: sy = sx
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], np.float64)
def mR(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float64)
def mShx(k): return np.array([[1, k, 0], [0, 1, 0], [0, 0, 1]], np.float64)

def const(v): return lambda t: v

class Node:
    """img: PIL RGBA ya da None (yalnız grup). anchor: görüntüde dönme/ölçek merkezi.
    pos/rot/scale/alpha/shear: t -> değer fonksiyonları (ya da sabit)."""
    def __init__(self, img=None, anchor=(0, 0), pos=(0, 0), rot=0, scale=1, alpha=1, shear=0, sx=1, sy=1,
                 depth=1.0, children=None, name='', hook=None, visible=None, blend=None):
        self.img = img; self.anchor = anchor
        self.pos = pos if callable(pos) else const(pos)
        self.rot = rot if callable(rot) else const(rot)
        self.scale = scale if callable(scale) else const(scale)
        self.alpha = alpha if callable(alpha) else const(alpha)
        self.shear = shear if callable(shear) else const(shear)
        self.sx = sx if callable(sx) else const(sx)
        self.sy = sy if callable(sy) else const(sy)
        self.depth = depth; self.children = children or []; self.name = name
        self.hook = hook; self.visible = visible; self.blend = blend
        self._mip = None
    def add(self, *ns):
        self.children += list(ns); return self
    def local(self, t):
        x, y = self.pos(t); s = self.scale(t)
        return mT(x, y) @ mR(self.rot(t)) @ mShx(self.shear(t)) @ mS(s * self.sx(t), s * self.sy(t)) @ mT(-self.anchor[0], -self.anchor[1])
    def mip(self):
        if self._mip is None and self.img is not None:
            self._mip = [self.img]
            im = self.img
            while min(im.size) > 64:
                im = im.reduce(2); self._mip.append(im)
        return self._mip

class Camera:
    def __init__(self, fn, ref=None):
        self.fn = fn  # t -> (cx, cy, zoom, rot)
        self.ref = ref
    def mat(self, t, depth):
        cx, cy, z, *r = self.fn(t)
        rr = r[0] if r else 0.0
        ref = self.ref if self.ref is not None else self.fn(0)[:2]
        ex = ref[0] + (cx - ref[0]) * depth; ey = ref[1] + (cy - ref[1]) * depth
        ez = math.exp(math.log(max(z, 1e-6)) * depth)
        return mT(W / 2, H / 2) @ mR(rr * depth) @ mS(ez) @ mT(-ex, -ey)

def draw_node(canvas, node, M, t, alpha_mul=1.0):
    if node.visible is not None and not node.visible(t): return
    a = node.alpha(t) * alpha_mul
    if a <= 0.002: return
    Mn = M @ node.local(t)
    if abs(np.linalg.det(Mn[:2, :2])) < 1e-8: return
    if node.hook is not None:
        node.hook(canvas, Mn, t, a)
    if node.img is not None:
        blit(canvas, node, Mn, a)
    for c in node.children:
        draw_node(canvas, c, Mn, t, a)

def blit(canvas, node, Mn, a):
    sc = math.sqrt(abs(np.linalg.det(Mn[:2, :2])))
    if sc < 1e-3: return
    mips = node.mip(); lvl = 0
    while lvl + 1 < len(mips) and sc * (2 ** (lvl + 1)) <= 1.0 / 0.9 and sc * 2 ** lvl < 0.62:
        lvl += 1
    img = mips[lvl]; f = 2 ** lvl
    M2 = Mn @ mS(f)  # mip pikselinden ekrana
    w, h = img.size
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64).T
    sc_ = M2 @ corners
    x0 = int(math.floor(sc_[0].min())) - 1; x1 = int(math.ceil(sc_[0].max())) + 1
    y0 = int(math.floor(sc_[1].min())) - 1; y1 = int(math.ceil(sc_[1].max())) + 1
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0: return
    Mi = np.linalg.inv(mT(-X0, -Y0) @ M2)
    coeffs = (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2])
    out = img.transform((X1 - X0, Y1 - Y0), Image.AFFINE, coeffs, resample=Image.BICUBIC)
    if a < 0.999:
        r, g, b, al = out.split()
        al = al.point(lambda v: int(v * a + 0.5))
        out = Image.merge('RGBA', (r, g, b, al))
    if node.blend == 'add':
        base = canvas.crop((X0, Y0, X1, Y1))
        arr = np.asarray(base, np.float32); o = np.asarray(out, np.float32)
        arr[..., :3] = np.clip(arr[..., :3] + o[..., :3] * (o[..., 3:4] / 255.0), 0, 255)
        canvas.paste(Image.fromarray(arr.astype(np.uint8), 'RGBA'), (X0, Y0))
    else:
        canvas.alpha_composite(out, (X0, Y0))

class Shot:
    def __init__(self, t0, t1, cam, layers, bg=(20, 28, 54)):
        self.t0, self.t1, self.cam, self.layers, self.bg = t0, t1, cam, layers, bg
    def render(self, t):
        canvas = Image.new('RGBA', (W, H), self.bg + (255,))
        for L in self.layers:
            M = self.cam.mat(t, L.depth)
            draw_node(canvas, L, M, t)
        return canvas
