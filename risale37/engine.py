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
    @property
    def img(self): return self.__dict__.get('_img')
    @img.setter
    def img(self, v):                       # görüntü değişince eski mip ve önçarpım önbelleği geçersizdir (her karede çizilen katmanlar)
        self.__dict__['_img'] = v; self.__dict__['_mip'] = None; self.__dict__.pop('_pmc', None)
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

# ---- yumuşak mip geçişi (trilinear): sert eşik yakınlaşmada dokuyu tek karede keskinleştirip yumuşatıyordu (D denetimi).
# İki mip seviyesi kesirli log2 ölçeğe göre önçarpımlı harmanlanır; büyük çıktılar cv2 ile dönüştürülür (hızlı).
import cv2
from lib import smooth
MIP_A, MIP_B = 0.66, 0.46
_MSPAN = math.log2(MIP_A / MIP_B)
FAST_PX = 60000

def _pmul(u8):
    o = u8.copy()
    o[..., :3] = (u8[..., :3].astype(np.uint16) * u8[..., 3:4].astype(np.uint16) // 255).astype(np.uint8)
    return o

def _node_pm(node, lvl):
    c = node.__dict__.setdefault('_pmc', {})
    if lvl not in c:
        im = node.img if lvl == 0 else node.mip()[lvl]
        c[lvl] = _pmul(np.asarray(im.convert('RGBA')))
    return c[lvl]

def _xf(img, f, Mn, X0, Y0, X1, Y1):
    Mi = np.linalg.inv(mT(-X0, -Y0) @ Mn @ mS(f))
    return img.transform((X1 - X0, Y1 - Y0), Image.AFFINE, (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2]), resample=Image.BICUBIC)

def _xf_cv(src, f, Mn, X0, Y0, X1, Y1):
    M = (mT(-X0, -Y0) @ Mn @ mS(f))[:2].astype(np.float64)
    return cv2.warpAffine(src, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def _unpm(o, a=1.0):
    al = o[..., 3:4].astype(np.float32)
    rgb = o[..., :3].astype(np.float32) * (255.0 / np.maximum(al, 1.0))
    al = al * a if a < 0.999 else al
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 255)]).astype(np.uint8), 'RGBA')

def mip_levels(node, sc):
    """[(seviye, ağırlık)]: sc ≥ MIP_A tam çözünürlük; altında log2 ölçeğe göre iki seviye harmanı"""
    u = math.log2(MIP_A / sc) if sc < MIP_A else -1.0
    if u < 0: return [(0, 1.0)]
    nm = len(node.mip()); n = min(int(u), nm - 1); n1 = min(n + 1, nm - 1)
    wg = float(smooth(0.0, 1.0, (u - int(u)) / _MSPAN))
    if n1 == n or wg < 0.004: return [(n, 1.0)]
    if wg > 0.996: return [(n1, 1.0)]
    return [(n, 1 - wg), (n1, wg)]

def blit(canvas, node, Mn, a):
    sc = math.sqrt(abs(np.linalg.det(Mn[:2, :2])))
    if sc < 1e-3: return
    w, h = node.img.size
    p = Mn @ np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64).T
    X0 = max(0, int(math.floor(p[0].min())) - 1); Y0 = max(0, int(math.floor(p[1].min())) - 1)
    X1 = min(canvas.width, int(math.ceil(p[0].max())) + 1); Y1 = min(canvas.height, int(math.ceil(p[1].max())) + 1)
    if X1 <= X0 or Y1 <= Y0: return
    lv = mip_levels(node, sc)
    if (X1 - X0) * (Y1 - Y0) > FAST_PX and node.blend != 'add':
        acc = None
        for lvl, wt in lv:
            o = _xf_cv(_node_pm(node, lvl), 2 ** lvl, Mn, X0, Y0, X1, Y1)
            if len(lv) == 1: acc = o
            else: acc = o.astype(np.float32) * wt if acc is None else acc + o.astype(np.float32) * wt
        if acc.dtype != np.uint8: acc = np.clip(acc + 0.5, 0, 255).astype(np.uint8)
        canvas.alpha_composite(_unpm(acc, a), (X0, Y0))
        return
    if len(lv) == 1:
        lvl = lv[0][0]
        out = _xf(node.img if lvl == 0 else node.mip()[lvl], 2 ** lvl, Mn, X0, Y0, X1, Y1)
    else:
        (n, w0), (n1, wg) = lv; mips = node.mip()
        A_ = np.asarray(_xf(mips[n], 2 ** n, Mn, X0, Y0, X1, Y1), np.float32)
        B_ = np.asarray(_xf(mips[n1], 2 ** n1, Mn, X0, Y0, X1, Y1), np.float32)
        al = A_[..., 3:] * (1 - wg) + B_[..., 3:] * wg
        rgb = (A_[..., :3] * A_[..., 3:] * (1 - wg) + B_[..., :3] * B_[..., 3:] * wg) / np.maximum(al, 1e-3)
        out = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), 'RGBA')
    if a < 0.999:
        r_, g_, b_, al_ = out.split()
        out = Image.merge('RGBA', (r_, g_, b_, al_.point(lambda v: int(v * a + 0.5))))
    if node.blend == 'add':
        base = np.asarray(canvas.crop((X0, Y0, X1, Y1)), np.float32); o = np.asarray(out, np.float32)
        base[..., :3] = np.clip(base[..., :3] + o[..., :3] * (o[..., 3:4] / 255.0), 0, 255)
        canvas.paste(Image.fromarray(base.astype(np.uint8), 'RGBA'), (X0, Y0))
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
