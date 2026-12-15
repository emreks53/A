# motor.py — S-134 Işıklı Kâğıt Kutu çizim ve animasyon motoru
# Her kâğıt katmanı: geçirgenlik rengi (T) + kaplama (A). Ekranda renk = arka ışık (BL) × T.
# Katmanlar önden arkaya değil, arkadan öne "over" ile birleşir (önündeki başka gruptaki kâğıt arkadakini örter);
# aynı gruptaki kâğıtlar katman içinde çarpılarak tonlanır. Delikler ışığı doğrudan geçirir (T>1) ve ekran-uzayı
# parıltısıyla taşar. Kenarda sağ-üst ışık çizgisi, karşıda kalınlık gölgesi, siluet çevresinde ışık sızması.
import math, numpy as np, cv2, skia

W, H, FPS = 1080, 1920, 30
TMAX = 1.6                       # depolamada T ölçeği (delikler 1'in üstüne çıkar)
RNG = np.random.default_rng(217)

# ------------------------------------------------------------------ yardımcılar
def ease(x):                     # yumuşak ivme (smootherstep)
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)

_EIO = {}
def ease_io(x, a=0.38):
    """Kamera yolculuğu: hızlanma payı a (0..1), sonra uzun yumuşak yavaşlama. Hız eğrisi C1-sürekli."""
    x = min(1.0, max(0.0, x))
    tab = _EIO.get(a)
    if tab is None:
        u = np.linspace(0, 1, 4001)
        sm = lambda q: q * q * (3 - 2 * q)
        v = np.where(u < a, sm(np.clip(u / a, 0, 1)), 1 - sm(np.clip((u - a) / (1 - a), 0, 1)))
        c = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]); c /= c[-1]
        tab = (u, c); _EIO[a] = tab
    return float(np.interp(x, tab[0], tab[1]))

def lerp(a, b, x): return a + (b - a) * x

def seg(t, t0, t1, f=ease):      # t0..t1 arasında 0→1
    if t1 <= t0: return 1.0 if t >= t1 else 0.0
    return f((t - t0) / (t1 - t0))

def pop(t, t0, dur=0.15, over=0.12):   # küçük öğe: 0'dan ölçeklenip hafif taşarak oturur
    if t <= t0: return 0.0
    x = (t - t0) / dur
    if x >= 1.0 + 1.2: return 1.0
    if x < 1.0:
        return ease(x) * (1 + over)
    y = (x - 1.0) / 1.2
    return 1 + over * (1 - ease(y))

def hexc(h, a=None):
    h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)
    return c

def mix(c1, c2, x): return (np.asarray(c1, np.float32) * (1 - x) + np.asarray(c2, np.float32) * x).astype(np.float32)

# ------------------------------------------------------------------ yollar
def P(pts, closed=True, smooth=True, tension=1.0):
    """Nokta listesinden yumuşak (Catmull-Rom) ya da düz yol."""
    p = skia.Path()
    pts = [tuple(map(float, q)) for q in pts]
    n = len(pts)
    if n < 2: return p
    if not smooth:
        p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        if closed: p.close()
        return p
    p.moveTo(*pts[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[i]
        p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else p2
        k = tension / 6.0
        c1 = (p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k)
        c2 = (p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k)
        p.cubicTo(*c1, *c2, *p2)
    if closed: p.close()
    return p

def circle(cx, cy, r):
    p = skia.Path(); p.addCircle(cx, cy, r); return p

def oval(cx, cy, rx, ry, rot=0.0):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    if rot: p.transform(skia.Matrix.RotateDeg(rot, (cx, cy)))
    return p

def rect(x0, y0, x1, y1, r=0.0):
    p = skia.Path()
    if r > 0: p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r))
    else: p.addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    return p

def arch(x0, x1, ybase, ytop, kind='pointed', spring=None):
    """Kemer açıklığı: x0..x1 genişlik, ybase alt, ytop tepe. kind: 'pointed' (sivri), 'round'."""
    w = x1 - x0; cx = (x0 + x1) / 2
    p = skia.Path()
    if kind == 'round':
        r = w / 2; ys = ytop + r
        p.moveTo(x0, ybase); p.lineTo(x0, ys)
        p.arcTo(skia.Rect.MakeLTRB(x0, ytop, x1, ytop + 2 * r), 180, 180, False)
        p.lineTo(x1, ybase); p.close(); return p
    ys = spring if spring is not None else ytop + w * 0.62
    p.moveTo(x0, ybase); p.lineTo(x0, ys)
    p.cubicTo(x0, ys - (ys - ytop) * 0.55, cx - w * 0.16, ytop + (ys - ytop) * 0.12, cx, ytop)
    p.cubicTo(cx + w * 0.16, ytop + (ys - ytop) * 0.12, x1, ys - (ys - ytop) * 0.55, x1, ys)
    p.lineTo(x1, ybase); p.close(); return p

def op(a, b, kind='diff'):
    k = {'diff': skia.PathOp.kDifference_PathOp, 'union': skia.PathOp.kUnion_PathOp,
         'inter': skia.PathOp.kIntersect_PathOp, 'xor': skia.PathOp.kXOR_PathOp}[kind]
    try:
        r = skia.Op(a, b, k)
    except RuntimeError:
        try:
            r = skia.Op(skia.AsWinding(a) or a, skia.AsWinding(b) or b, k)
        except RuntimeError:
            r = None
    return r if r is not None else a

def union(*ps):
    out = skia.Path()
    for q in ps: out = op(out, q, 'union')
    return out

def xform(p, m):
    q = skia.Path(p); q.transform(m); return q

def stroke_path(p, width, cap='round'):
    paint = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width,
                       StrokeCap=skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap,
                       StrokeJoin=skia.Paint.kRound_Join)
    out = skia.Path(); paint.getFillPath(p, out); return out

def ridge(x0, x1, base, amps, freqs, phases, bottom, step=6, extra=None):
    """Tepe sırtı: sinüslerin toplamı; altı 'bottom' a kadar kapalı."""
    xs = np.arange(x0, x1 + step, step, dtype=np.float64)
    ys = np.full_like(xs, base)
    for a, f, ph in zip(amps, freqs, phases):
        ys += a * np.sin(xs * f + ph)
    if extra is not None: ys += extra(xs)
    pts = list(zip(xs, ys)) + [(x1, bottom), (x0, bottom)]
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

# ------------------------------------------------------------------ dokular (bir kez)
def _fbm(n, octaves, base, seed, persistence=0.55):
    rng = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = max(2, int(base * (2 ** o)))
        g = rng.standard_normal((s, s)).astype(np.float32)
        g = np.pad(g, 3, mode='wrap')
        up = cv2.resize(g, (int(n * (s + 6) / s), int(n * (s + 6) / s)), interpolation=cv2.INTER_CUBIC)
        o0 = int(3 * n / s); up = up[o0:o0 + n, o0:o0 + n]
        out += up * amp; tot += amp; amp *= persistence
    out /= tot; out = (out - out.mean()) / (out.std() + 1e-6)
    return out

TEXN = 2048
def make_textures():
    clouds = _fbm(TEXN, 6, 6, 1, 0.6)                   # bulutlu yoğunluk (büyük ölçek)
    fine = _fbm(TEXN, 4, 64, 2, 0.5)                     # ince benek
    # lifler: kıvrık ince çizgiler
    s = skia.Surface(TEXN, TEXN); c = s.getCanvas(); c.clear(skia.ColorBLACK)
    rng = np.random.default_rng(3)
    paint = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    for i in range(9000):
        x, y = rng.uniform(-40, TEXN + 40, 2); L = rng.uniform(25, 120); ang = rng.uniform(0, math.pi)
        bend = rng.uniform(-0.6, 0.6)
        pth = skia.Path(); pth.moveTo(x, y)
        mx, my = x + math.cos(ang) * L / 2 + math.cos(ang + 1.57) * L * bend * 0.3, y + math.sin(ang) * L / 2 + math.sin(ang + 1.57) * L * bend * 0.3
        pth.quadTo(mx, my, x + math.cos(ang) * L, y + math.sin(ang) * L)
        paint.setStrokeWidth(float(rng.uniform(0.6, 1.8)))
        paint.setColor(skia.Color4f(1, 1, 1, float(rng.uniform(0.15, 0.55))))
        c.drawPath(pth, paint)
    fib = s.toarray()[..., 0].astype(np.float32) / 255.0
    fib = cv2.GaussianBlur(fib, (0, 0), 0.7)
    return clouds, fine, fib

TEX = None
def tex():
    global TEX
    if TEX is None: TEX = make_textures()
    return TEX

def tex_crop(h, w, seed, scale=1.0):
    """Doku haritalarından (h,w) kesit; büyük katmanlarda döşer."""
    clouds, fine, fib = tex()
    rng = np.random.default_rng(seed)
    def crop(m, sc):
        if sc != 1.0:
            mm = cv2.resize(m, (int(TEXN * sc), int(TEXN * sc)), interpolation=cv2.INTER_CUBIC)
        else: mm = m
        n = mm.shape[0]
        oy, ox = rng.integers(0, n, 2)
        reps_y = (h + oy) // n + 2; reps_x = (w + ox) // n + 2
        big = np.tile(mm, (reps_y, reps_x))
        return big[oy:oy + h, ox:ox + w]
    return crop(clouds, scale), crop(fine, 1.0), crop(fib, 1.0)

# ------------------------------------------------------------------ katman
class Layer:
    """Bir kâğıt katmanı (ya da kâğıt parçası). Tasarım koordinatında rect, tekstür çözünürlüğü res."""
    def __init__(self, name, rect_, res=1.0, depth=1.0, zpar=None, edge=0.5, leak=0.0, leak_r=14,
                 leak_col='#FFE2B0', tex_amp=0.11, fib_amp=0.07, seed=None, z=0):
        self.name = name
        x0, y0, x1, y1 = rect_
        self.x0, self.y0 = float(x0), float(y0)
        self.res = float(res)
        self.w = int(math.ceil((x1 - x0) * res)); self.h = int(math.ceil((y1 - y0) * res))
        self.Pm = np.zeros((self.h, self.w, 3), np.float32)
        self.A = np.zeros((self.h, self.w), np.float32)
        self.Ho = np.zeros((self.h, self.w), np.float32)
        self.Hc = np.zeros((self.h, self.w, 3), np.float32)
        self.depth = depth; self.zpar = depth if zpar is None else zpar
        self.edge = edge; self.leak = leak; self.leak_r = leak_r; self.leak_col = hexc(leak_col)
        self.tex_amp = tex_amp; self.fib_amp = fib_amp
        self.seed = seed if seed is not None else (__import__('zlib').crc32(name.encode()) % 100000)
        self.z = z
        self.mx = skia.Matrix(); self.mx.setScaleTranslate(self.res, self.res, -self.x0 * self.res, -self.y0 * self.res)
        self.levels = None
        self.anim = None; self.pivot = (0.0, 0.0); self.parent = None; self.alpha_fn = None
        self.visible = None

    def cov(self, path, blur=0.0):
        """Yolun kaplama maskesi (bbox kesiti)."""
        q = xform(path, self.mx)
        b = q.computeTightBounds()
        bx0 = max(0, int(math.floor(b.left())) - 2); by0 = max(0, int(math.floor(b.top())) - 2)
        bx1 = min(self.w, int(math.ceil(b.right())) + 2); by1 = min(self.h, int(math.ceil(b.bottom())) + 2)
        if bx1 <= bx0 or by1 <= by0: return None
        s = skia.Surface(bx1 - bx0, by1 - by0); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
        c.translate(-bx0, -by0)
        c.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
        m = s.toarray()[..., 3].astype(np.float32) / 255.0
        if blur > 0:
            pad = int(blur * 3) + 2
            m = np.pad(m, pad); bx0 -= pad; by0 -= pad; bx1 += pad; by1 += pad
            m = cv2.GaussianBlur(m, (0, 0), blur)
            # kırp
            cx0, cy0 = max(0, -bx0), max(0, -by0)
            m = m[cy0:, cx0:]; bx0 += cx0; by0 += cy0
            m = m[:self.h - by0, :self.w - bx0]; bx1 = bx0 + m.shape[1]; by1 = by0 + m.shape[0]
        return m, (by0, by1, bx0, bx1)

    def paper(self, path, color, mode='over', alpha=1.0, grad=None, blur=0.0):
        """Kâğıt parçası. color: hex ya da rgb; grad: (fn(yy,xx)->rgb) yerel renk."""
        r = self.cov(path, blur)
        if r is None: return self
        m, (y0, y1, x0, x1) = r
        a = (m * alpha)[..., None]
        if grad is not None:
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            col = grad(yy / self.res + self.y0, xx / self.res + self.x0).astype(np.float32)
        else:
            col = (hexc(color) if isinstance(color, str) else np.asarray(color, np.float32))[None, None, :]
        Pm = self.Pm[y0:y1, x0:x1]; A = self.A[y0:y1, x0:x1][..., None]
        if mode == 'over':
            Pm[:] = Pm * (1 - a) + col * a
        elif mode == 'mul':
            Pm[:] = col * a * Pm + col * a * (1 - A) + Pm * (1 - a)
        elif mode == 'tint':     # yalnız var olan kâğıdın üstüne (kaplamayı artırmadan) çarp
            Pm[:] = Pm * (1 - a + a * col)
            return self
        self.A[y0:y1, x0:x1] = (A + a * (1 - A))[..., 0]
        return self

    def cut(self, path, blur=0.0):
        """Kâğıttan oyma (ışık geçmez, arkası görünür)."""
        r = self.cov(path, blur)
        if r is None: return self
        m, (y0, y1, x0, x1) = r
        k = (1 - m)
        self.Pm[y0:y1, x0:x1] *= k[..., None]; self.A[y0:y1, x0:x1] *= k
        return self

    def hole(self, path, strength=1.45, color='#FFF3DC', blur=0.0):
        """Bütün katları delen ışık kesiği."""
        r = self.cov(path, blur)
        if r is None: return self
        m, (y0, y1, x0, x1) = r
        c = (hexc(color) if isinstance(color, str) else np.asarray(color, np.float32)) * strength
        Ho = self.Ho[y0:y1, x0:x1]
        self.Hc[y0:y1, x0:x1] = self.Hc[y0:y1, x0:x1] * (1 - m[..., None]) + c[None, None, :] * m[..., None]
        self.Ho[y0:y1, x0:x1] = Ho + m * (1 - Ho)
        return self

    def finalize(self, levels=2):
        A = self.A
        T = np.where(A[..., None] > 1e-4, self.Pm / np.maximum(A, 1e-4)[..., None], 0).astype(np.float32)
        # kâğıt dokusu (arkadan ışıkta lif ve bulut belirgin)
        cl, fi, fb = tex_crop(self.h, self.w, self.seed, scale=max(0.5, min(2.0, self.res)))
        mod = 1.0 - self.tex_amp * cl * 0.55 - 0.03 * fi - self.fib_amp * (fb - 0.12)
        T *= np.clip(mod, 0.6, 1.25)[..., None]
        # kenarlar: sağ-üst ışık çizgisi, sol-alt kalınlık gölgesi
        if self.edge > 0:
            k = max(1.0, 1.6 * self.res)
            Mur = np.float32([[1, 0, -k], [0, 1, k]])
            A_ur = cv2.warpAffine(A, Mur, (self.w, self.h), flags=cv2.INTER_LINEAR, borderValue=0)
            Mdl = np.float32([[1, 0, k], [0, 1, -k]])
            A_dl = cv2.warpAffine(A, Mdl, (self.w, self.h), flags=cv2.INTER_LINEAR, borderValue=0)
            E = np.clip(A - A_ur, 0, 1); S = np.clip(A - A_dl, 0, 1)
            E = cv2.GaussianBlur(E, (0, 0), 0.6 * self.res)
            T = T + (E * self.edge * 0.55)[..., None] * (1.05 - T)
            T = T * (1 - S * self.edge * 0.35)[..., None]
        Pm = T * A[..., None]
        # ışık sızması (siluet çevresinde, arkadakilerin üstüne eklenecek ışık)
        if self.leak > 0:
            r = self.leak_r * self.res
            Lb = cv2.GaussianBlur(A, (0, 0), r)
            L = np.clip(Lb * 1.6 - A * 1.6, 0, 1) * (1 - A)
            Pm = Pm + (L * self.leak)[..., None] * self.leak_col[None, None, :]
        # delikler
        if self.Ho.max() > 0:
            Ho = self.Ho[..., None]
            Pm = Pm * (1 - Ho) + self.Hc
            A = A + self.Ho * (1 - A)
        rgba = np.concatenate([Pm / TMAX, A[..., None]], axis=2)
        rgba = np.clip(rgba * 255 + RNG.uniform(-0.5, 0.5, rgba.shape).astype(np.float32), 0, 255).astype(np.uint8)
        self.levels = [rgba]
        for _ in range(levels - 1):
            prev = self.levels[-1]
            if min(prev.shape[:2]) < 64: break
            self.levels.append(cv2.resize(prev, (prev.shape[1] // 2, prev.shape[0] // 2), interpolation=cv2.INTER_AREA))
        # belleği bırak
        self.Pm = self.A = self.Ho = self.Hc = None
        return self

# ------------------------------------------------------------------ dönüşümler
def M_local(lay, t):
    """Katmanın kendi animasyonu: pivot etrafında öteleme/dönme/ölçek. 3x3."""
    if lay.anim is None: return np.eye(3, dtype=np.float64)
    a = lay.anim(t)
    tx, ty = a.get('tx', 0.0), a.get('ty', 0.0); rot = math.radians(a.get('rot', 0.0))
    sx = a.get('sx', a.get('s', 1.0)); sy = a.get('sy', a.get('s', 1.0))
    px, py = a.get('pivot', lay.pivot)
    c, s = math.cos(rot), math.sin(rot)
    T1 = np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1]], np.float64)
    S = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], np.float64)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float64)
    T2 = np.array([[1, 0, px + tx], [0, 1, py + ty], [0, 0, 1]], np.float64)
    return T2 @ R @ S @ T1

def M_world(lay, t):
    m = M_local(lay, t)
    p = lay.parent
    while p is not None:
        m = M_local(p, t) @ m; p = p.parent
    return m

class Camera:
    """cx,cy: tasarım koordinatında bakış merkezi; Z: tekdüze ölçek; k: itme (derinliğe göre ek ölçek).
    Derinlik d: d=1 ana düzlem; d<1 uzak (az kayar), d>1 yakın (çok kayar)."""
    def __init__(self, fn): self.fn = fn
    def state(self, t):
        s = self.fn(t)
        return s.get('cx', W / 2), s.get('cy', H / 2), s.get('Z', 1.0), s.get('k', 0.0)

def M_view(cam_state, depth, zpar):
    cx, cy, Z, k = cam_state
    S = Z * (1.0 + k * zpar)
    ecx = W / 2 + (cx - W / 2) * depth; ecy = H / 2 + (cy - H / 2) * depth
    return np.array([[S, 0, W / 2 - S * ecx], [0, S, H / 2 - S * ecy], [0, 0, 1]], np.float64)

def screen_pt(cam_state, depth, zpar, x, y):
    M = M_view(cam_state, depth, zpar); v = M @ np.array([x, y, 1.0]); return v[0], v[1]

# ------------------------------------------------------------------ sahne ve render
class Scene:
    def __init__(self, name, t0, t1, camera, backlight, layers):
        self.name, self.t0, self.t1 = name, t0, t1
        self.camera = camera; self.backlight = backlight
        self.layers = sorted(layers, key=lambda l: l.z)
        self.post = None             # (F, t, cam) -> F   ek ekran-uzayı işlemi
        self.bloom = (0.72, 0.55)    # eşik, güç

def composite(scene, t, out_w=W, out_h=H):
    cam = scene.camera.state(t)
    Tc = np.zeros((out_h, out_w, 3), np.float32)
    for lay in scene.layers:
        if lay.visible is not None and not lay.visible(t): continue
        alpha = lay.alpha_fn(t) if lay.alpha_fn is not None else 1.0
        if alpha <= 0.002: continue
        Mv = M_view(cam, lay.depth, lay.zpar)
        Mw = M_world(lay, t)
        # tekstür px → tasarım
        Tt = np.array([[1 / lay.res, 0, lay.x0], [0, 1 / lay.res, lay.y0], [0, 0, 1]], np.float64)
        M = Mv @ Mw @ Tt
        sc = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        li = 0
        while li + 1 < len(lay.levels) and sc < 0.62:
            li += 1; sc *= 2
        src = lay.levels[li]
        if li:
            f = 2 ** li; M = M @ np.array([[f, 0, 0], [0, f, 0], [0, 0, 1]], np.float64)
        h, w = src.shape[:2]
        corners = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], np.float64)
        bx0 = max(0, int(math.floor(corners[0].min())) - 1); bx1 = min(out_w, int(math.ceil(corners[0].max())) + 1)
        by0 = max(0, int(math.floor(corners[1].min())) - 1); by1 = min(out_h, int(math.ceil(corners[1].max())) + 1)
        if bx1 <= bx0 or by1 <= by0: continue
        Mr = M.copy(); Mr[0, 2] -= bx0; Mr[1, 2] -= by0
        wv = cv2.warpAffine(src, Mr[:2], (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        f = wv.astype(np.float32) * (1.0 / 255.0)
        a = f[..., 3:4] * alpha
        pm = f[..., :3] * (TMAX * alpha)
        roi = Tc[by0:by1, bx0:bx1]
        roi *= (1 - a); roi += pm
    return Tc, cam

def bloom(F, thr, strength):
    lum = F.max(axis=2, keepdims=True)
    hi = F * np.clip((lum - thr) / (1.0 - thr + 1e-3), 0, 4)
    small = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = (cv2.GaussianBlur(small, (0, 0), 2.0) * 0.45 + cv2.GaussianBlur(small, (0, 0), 6.0) * 0.35 +
         cv2.GaussianBlur(small, (0, 0), 16.0) * 0.25)
    return F + cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC) * strength

def tonemap(F):
    k = 0.82
    out = np.where(F < k, F, k + (1 - k) * (1 - np.exp(-(F - k) / (1 - k))))
    return out

_VIG = None
def vignette():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
        _VIG = (1 - 0.16 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return _VIG

def render(scene, t, text_layers=()):
    Tc, cam = composite(scene, t)
    BL = scene.backlight(t, cam)                  # (H/4, W/4, 3)
    BL = cv2.resize(BL, (W, H), interpolation=cv2.INTER_CUBIC)
    F = Tc * BL
    if scene.post is not None: F = scene.post(F, t, cam)
    F = bloom(F, *scene.bloom)
    F = tonemap(F) * vignette()
    for tl in text_layers: F = tl(F, t)
    F = np.clip(F * 255 + RNG.uniform(-0.5, 0.5, (H, W, 1)).astype(np.float32), 0, 255).astype(np.uint8)
    return F

# ------------------------------------------------------------------ arka ışık yardımcıları
BW, BH = W // 4, H // 4
_BYY, _BXX = np.mgrid[0:BH, 0:BW].astype(np.float32) * 4.0

def bl_grad(top, bottom, mid=None, midy=0.5):
    top = np.asarray(top, np.float32); bottom = np.asarray(bottom, np.float32)
    y = (_BYY / H)[..., None]
    if mid is None: return top * (1 - y) + bottom * y
    mid = np.asarray(mid, np.float32)
    a = np.clip(y / midy, 0, 1); b = np.clip((y - midy) / (1 - midy), 0, 1)
    return np.where(y < midy, top * (1 - a) + mid * a, mid * (1 - b) + bottom * b)

def bl_radial(BL, x, y, r, col, k=1.0, power=2.0):
    d = np.sqrt((_BXX - x) ** 2 + (_BYY - y) ** 2) / max(r, 1)
    f = np.clip(1 - d, 0, 1) ** power
    return BL + f[..., None] * (np.asarray(col, np.float32) * k)[None, None, :]

def bl_ellipse(BL, x, y, rx, ry, col, k=1.0, power=2.0):
    d = np.sqrt(((_BXX - x) / max(rx, 1)) ** 2 + ((_BYY - y) / max(ry, 1)) ** 2)
    f = np.clip(1 - d, 0, 1) ** power
    return BL + f[..., None] * (np.asarray(col, np.float32) * k)[None, None, :]
