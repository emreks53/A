"""build_nook.py - photoreal sunset reading-nook 'source' shot (Risale-i Nur + Qur'an), Blender 4.5 Cycles.

Scene: a deep stone-window niche at sunset over a lake (Poly Haven HDRI as the real view), an oak desk with an
open Lem'alar (page 240, real typeset text), three closed volumes in a tidy stack, a tulip glass of tea, and the
Qur'an lying alone on the window sill (#144173 leather, white calligraphy and ornaments). A sheer linen curtain
on the right catches the low sun.

Exact final commands used (all scene parameters are the script defaults):
  blender -b -t 4 -P build_nook.py -- --pct 100 --samples 288 --noise 0.012 --threads 4 --out nook_final_16.png --passes beauty
  blender -b -t 4 -P build_nook.py -- --pct 100 --samples 56 --noise 0.015 --threads 4 --out nook_final_16.png --passes masks,depth
  blender -b -t 4 -P build_nook.py -- --pct 100 --samples 56 --noise 0.015 --threads 4 --out nook_final_16.png --passes nocurtain,curtain,view
  python3 post_nook.py final .        (8-bit nook_final.png / nook_nocurtain.png + nook_preview.jpg)
  quick test:   blender -b -t 2 -P build_nook.py -- --pct 25 --samples 32 --passes beauty --out nook_test.png
  detail crop:  add --border xmin,xmax,ymin,ymax   (fractions, y measured from the bottom)
Artwork (page text, cover ornaments, calligraphy) comes from make_nook_textures.py (system python3 + Pillow/raqm),
called automatically when the spec changes. Poly Haven assets (CC0) are expected in ./ph (see CREDITS.txt).
"""
import bpy, bmesh, math, os, sys, json, random, subprocess, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, 'ph')
TEXN = os.path.join(HERE, 'tex_nook')
FONTS = os.path.join(os.path.dirname(HERE), 'assets', 'fonts')
os.makedirs(TEXN, exist_ok=True)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default=None, typ=str):
    if name in argv:
        i = argv.index(name)
        if typ is bool:
            return True
        return typ(argv[i + 1])
    return default

PCT = arg('--pct', 25, int)
SAMPLES = arg('--samples', 32, int)
OUT = arg('--out', 'nook_test.png')
PASSES = arg('--passes', 'beauty', str).split(',')
NOISE_T = arg('--noise', 0.012, float)
THREADS = arg('--threads', 0, int)
RETEX = arg('--retex', False, bool)
MM = 0.001
rng = random.Random(2511)

H_BOOK = 240 * MM
D_BOOK = 170 * MM
BOARD = 3.0 * MM
OVERHANG = 3.0 * MM
LEATHER_T = 2.0 * MM
BANDS = [(43.0, 6.0), (82.0, 6.0), (121.0, 6.0), (160.0, 6.0), (199.0, 6.0)]
BAND_H = 1.55 * MM
PANELS = []
_z = 0.0
for zc, bw in BANDS:
    PANELS.append([_z, zc - bw / 2 - 1.6])
    _z = zc + bw / 2 + 1.6
PANELS.append([_z, 240.0])
PANELS[0][0] = 0.0

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
col = scene.collection


def link(obj):
    col.objects.link(obj)
    return obj


def mesh_obj(name, verts, faces, uvs=None, smooth=True, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    if uvs is not None:
        uvl = me.uv_layers.new(name='UVMap')
        # uvs: per-vertex array -> per-loop
        lv = np.zeros(len(me.loops), dtype=np.int64)
        me.loops.foreach_get('vertex_index', lv)
        uv_loop = np.asarray(uvs, dtype=np.float32)[lv]
        uvl.data.foreach_set('uv', uv_loop.ravel())
    me.validate()
    me.update()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        ob.data.materials.append(mat)
    return link(ob)


def box_obj(name, x0, x1, y0, y1, z0, z1, mat=None, bevel=0.0, segs=2, uv_scale=1.8, uv_off=(0.0, 0.0)):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    uvl = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        nx, ny, nz = (abs(c) for c in poly.normal)
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if nz >= nx and nz >= ny:
                uv = (co.x, co.y)
            elif ny >= nx:
                uv = (co.x, co.z)
            else:
                uv = (co.y, co.z)
            uvl.data[li].uv = (uv[0] / uv_scale + uv_off[0], uv[1] / uv_scale + uv_off[1])
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    if bevel > 0:
        m = ob.modifiers.new('bevel', 'BEVEL')
        m.width = bevel
        m.segments = segs
        m.limit_method = 'ANGLE'
        m.harden_normals = True
        ob.data.shade_smooth()
    return ob


# ----------------------------------------------------------------------------- book geometry
def chaikin(pts, it=2):
    P = np.asarray(pts, float)
    for _ in range(it):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            Q.append(0.75 * a + 0.25 * b)
            Q.append(0.25 * a + 0.75 * b)
        Q.append(P[-1])
        P = np.array(Q)
    return P


def spine_profile(T, rb):
    """Outer spine profile (x, y) from the left joint to the right joint.
    Spine apex at y=-rb, shoulders at y=0, boards start at y=g. Returns pts, arc slice."""
    hw = T / 2
    R = (hw * hw + rb * rb) / (2 * rb)
    th0 = math.asin(min(hw / R, 1.0))
    n_arc = 44
    ph = np.linspace(-th0, th0, n_arc)
    arc = np.stack([R * np.sin(ph), -(R * np.cos(ph) - (R - rb))], 1)
    g = 3.6 * MM
    dg = 1.25 * MM
    groove_r = np.array([[hw, 0.0], [hw - 0.25 * dg, 0.30 * g], [hw - dg, 0.58 * g],
                         [hw - 0.55 * dg, 0.86 * g], [hw - 0.05 * MM, g + 1.6 * MM]])
    groove_r = chaikin(groove_r, 3)[1:]
    groove_l = groove_r[::-1].copy()
    groove_l[:, 0] *= -1
    pts = np.vstack([groove_l, arc, groove_r])
    i0 = len(groove_l)
    i1 = i0 + n_arc - 1
    return pts, i0, i1, g


def profile_normals(P):
    d = np.zeros_like(P)
    d[1:-1] = P[2:] - P[:-2]
    d[0] = P[1] - P[0]
    d[-1] = P[-1] - P[-2]
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return n


def band_profile(zmm):
    h = np.zeros_like(zmm)
    for zc, bw in BANDS:
        t = np.abs(zmm - zc) / (bw / 2)
        h = np.maximum(h, np.where(t < 1, np.sqrt(np.clip(1 - t ** 3.0, 0, 1)), 0))
    return h


def build_spine(name, T, rb, mat):
    P, i0, i1, g = spine_profile(T, rb)
    N = profile_normals(P)
    nu = len(P)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    L_arc = s[i1] - s[i0]
    u_img = (s - s[i0]) / L_arc
    # weight of band displacement across the profile (full on arc, fading in the groove)
    w = np.ones(nu)
    for i in range(nu):
        if i < i0:
            w[i] = max(0.0, 1 - (s[i0] - s[i]) / (1.8 * MM))
        elif i > i1:
            w[i] = max(0.0, 1 - (s[i] - s[i1]) / (1.8 * MM))
    w = w ** 1.5
    Hmm = H_BOOK / MM
    zs = set(np.round(np.arange(0, Hmm + 1e-6, 1.0), 3))
    for zc, bw in BANDS:
        zs |= set(np.round(np.arange(zc - bw / 2 - 1.5, zc + bw / 2 + 1.5, 0.22), 3))
    zs |= set(np.round(np.arange(0, 3.0, 0.15), 3)) | set(np.round(np.arange(Hmm - 5.0, Hmm, 0.15), 3))
    zs.add(round(Hmm, 3))
    zmm = np.array(sorted(z for z in zs if 0 <= z <= Hmm))
    nv = len(zmm)
    bp = band_profile(zmm)
    r_end = 1.3
    dz_end = np.minimum(zmm, Hmm - zmm)
    inset = np.where(dz_end < r_end, r_end - np.sqrt(np.clip(r_end ** 2 - (r_end - dz_end) ** 2, 0, None)), 0) * MM
    headcap = 0.45 * MM * np.exp(-((Hmm - zmm - 3.0) / 1.6) ** 2) + 0.25 * MM * np.exp(-((zmm - 2.5) / 1.4) ** 2)
    # outer surface
    disp = (BAND_H * bp[:, None] + headcap[:, None]) * w[None, :] - inset[:, None]
    ox = P[None, :, 0] + N[None, :, 0] * disp
    oy = P[None, :, 1] + N[None, :, 1] * disp
    oz = np.repeat(zmm[:, None] * MM, nu, 1)
    # inner surface (leather + lining thickness)
    ix = np.repeat((P[:, 0] - N[:, 0] * LEATHER_T)[None, :], nv, 0)
    iy = np.repeat((P[:, 1] - N[:, 1] * LEATHER_T)[None, :], nv, 0)
    outer = np.stack([ox, oy, oz], -1).reshape(-1, 3)
    inner = np.stack([ix, iy, oz], -1).reshape(-1, 3)
    verts = np.vstack([outer, inner])
    off = nv * nu
    idx = lambda iv, iu: iv * nu + iu
    faces = []
    for iv in range(nv - 1):
        for iu in range(nu - 1):
            a, b, c, d = idx(iv, iu), idx(iv, iu + 1), idx(iv + 1, iu + 1), idx(iv + 1, iu)
            faces.append((a, b, c, d))
            faces.append((off + a, off + d, off + c, off + b))
    top, bot = nv - 1, 0
    for iu in range(nu - 1):
        faces.append((idx(top, iu), idx(top, iu + 1), off + idx(top, iu + 1), off + idx(top, iu)))
        faces.append((idx(bot, iu), off + idx(bot, iu), off + idx(bot, iu + 1), idx(bot, iu + 1)))
    for iv in range(nv - 1):
        faces.append((idx(iv, 0), idx(iv + 1, 0), off + idx(iv + 1, 0), off + idx(iv, 0)))
        faces.append((idx(iv, nu - 1), off + idx(iv, nu - 1), off + idx(iv + 1, nu - 1), idx(iv + 1, nu - 1)))
    uv_outer = np.stack([np.repeat(u_img[None, :], nv, 0), np.repeat((zmm / Hmm)[:, None], nu, 1)], -1).reshape(-1, 2)
    uv_inner = np.full((off, 2), -1.0)
    uvs = np.vstack([uv_outer, uv_inner])
    ob = mesh_obj(name, verts, faces, uvs=uvs, smooth=True, mat=mat)
    return ob, L_arc, g


def build_pageblock(name, T, rb, g, mat):
    hw = T / 2
    hx = hw - BOARD
    R = (hw * hw + rb * rb) / (2 * rb)
    y_end = D_BOOK - rb
    xs = np.linspace(-hx, hx, 24)
    back = -(np.sqrt(R * R - xs * xs) - (R - rb)) + LEATHER_T + 0.15 * MM
    conc = min(rb * 0.9, 3.5 * MM)
    xf = xs[::-1]
    front = y_end - OVERHANG - conc * (1 - (xf / hx) ** 2)
    poly = [(x, y) for x, y in zip(xs, back)] + [(x, y) for x, y in zip(xf, front)]
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, OVERHANG)) for x, y in poly]
    fb = bm.faces.new(vb)
    ext = bmesh.ops.extrude_face_region(bm, geom=[fb])
    vt = [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=vt, vec=(0, 0, H_BOOK - 2 * OVERHANG))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    ob.data.materials.append(mat)
    m = ob.modifiers.new('bevel', 'BEVEL'); m.width = 0.35 * MM; m.segments = 2; m.limit_method = 'ANGLE'
    return ob


def build_headband(name, T, rb, mat):
    hw = T / 2
    hx = hw - BOARD - 0.3 * MM
    R = (hw * hw + rb * rb) / (2 * rb)
    xs = np.linspace(-hx, hx, 30)
    ys = -(np.sqrt(R * R - xs * xs) - (R - rb)) + LEATHER_T + 1.0 * MM
    r = 0.95 * MM
    zc = H_BOOK - OVERHANG + 0.6 * MM
    nring = 10
    verts, faces = [], []
    for i, (x, y) in enumerate(zip(xs, ys)):
        for k in range(nring):
            a = 2 * math.pi * k / nring
            verts.append((x, y + r * math.cos(a), zc + r * math.sin(a)))
    for i in range(len(xs) - 1):
        for k in range(nring):
            a, b = i * nring + k, i * nring + (k + 1) % nring
            faces.append((a, b, b + nring, a + nring))
    return mesh_obj(name, verts, faces, smooth=True, mat=mat)


# ----------------------------------------------------------------------------- materials
def img(path, colorspace='sRGB'):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


class NT:
    """Tiny helper for building node trees."""
    def __init__(self, mat):
        mat.use_nodes = True
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.x = 0
    def n(self, typ, **kw):
        nd = self.t.nodes.new(typ)
        for k, v in kw.items():
            if k in nd.inputs:
                nd.inputs[k].default_value = v
            else:
                setattr(nd, k, v)
        return nd
    def l(self, a, b):
        self.t.links.new(a, b)
    def math(self, op, a, b=None, clamp=False):
        m = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                self.l(v, m.inputs[i])
        return m.outputs[0]
    def mix(self, fac, a, b, blend='MIX'):
        m = self.n('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, (int, float)):
                sock.default_value = v
            elif isinstance(v, tuple):
                sock.default_value = v
            else:
                self.l(v, sock)
        return m.outputs[2]
    def fmix(self, fac, a, b):
        m = self.n('ShaderNodeMix', data_type='FLOAT')
        for sock, v in ((m.inputs[0], fac), (m.inputs[2], a), (m.inputs[3], b)):
            if isinstance(v, (int, float)):
                sock.default_value = v
            else:
                self.l(v, sock)
        return m.outputs[0]


def srgb2lin(c):
    c = np.asarray(c, float) / 255.0
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


LEATHER_DISP = img(os.path.join(PH, 'leather_white_disp_2k.png'), 'Non-Color')
LEATHER_ROUGH = img(os.path.join(PH, 'leather_white_rough_2k.jpg'), 'Non-Color')
LEATHER_DIFF = img(os.path.join(PH, 'leather_white_diff_2k.jpg'), 'Non-Color')
GOLD_F0 = (1.0, 0.68, 0.32, 1.0)


def leather_material(name, base_srgb, mask_img=None, gold=True, grain_scale=0.30, seed=0.0,
                     rough_base=0.46, coat=0.22, relief_raised=False, sheen=0.12, cover_frame=None,
                     foil=None, spec=0.5):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    mp = t.n('ShaderNodeMapping')
    t.l(tc.outputs['Object'], mp.inputs['Vector'])
    s = 1.0 / grain_scale
    mp.inputs['Scale'].default_value = (s, s, s)
    mp.inputs['Location'].default_value = (seed * 0.37, seed * 0.61, seed * 0.23)
    def boxtex(im, blend=0.25):
        tx = t.n('ShaderNodeTexImage', image=im, projection='BOX', projection_blend=blend, interpolation='Cubic')
        t.l(mp.outputs['Vector'], tx.inputs['Vector'])
        return tx
    disp = boxtex(LEATHER_DISP).outputs['Color']
    rough = boxtex(LEATHER_ROUGH).outputs['Color']
    diff = boxtex(LEATHER_DIFF).outputs['Color']
    # albedo: tint * subtle grain luminance * large mottling
    lum = t.n('ShaderNodeRGBToBW'); t.l(diff, lum.inputs[0])
    lumv = t.math('MULTIPLY_ADD', lum.outputs[0], 0.55)  # x*0.55 + b
    lumv.node.inputs[2].default_value = 0.55
    noise = t.n('ShaderNodeTexNoise', noise_dimensions='4D')
    noise.inputs['Scale'].default_value = 9.0
    noise.inputs['Detail'].default_value = 4.0
    noise.inputs['Roughness'].default_value = 0.55
    t.l(tc.outputs['Object'], noise.inputs['Vector'])
    noise.inputs['W'].default_value = seed
    mott = t.math('MULTIPLY_ADD', noise.outputs['Fac'], 0.10)
    mott.node.inputs[2].default_value = 0.95
    base = t.n('ShaderNodeRGB'); base.outputs[0].default_value = srgb2lin(base_srgb)
    c1 = t.mix(1.0, base.outputs[0], lumv, blend='MULTIPLY')
    c2 = t.mix(1.0, c1, mott, blend='MULTIPLY')
    # roughness from grain map
    rr = t.n('ShaderNodeMapRange')
    t.l(rough, rr.inputs['Value'])
    rr.inputs['From Min'].default_value = 0.0; rr.inputs['From Max'].default_value = 1.0
    rr.inputs['To Min'].default_value = rough_base - 0.10; rr.inputs['To Max'].default_value = rough_base + 0.12
    rough_v = rr.outputs['Result']
    # grain bump
    bump_g = t.n('ShaderNodeBump', invert=False)
    bump_g.inputs['Strength'].default_value = 0.85
    bump_g.inputs['Distance'].default_value = 0.00035
    t.l(disp, bump_g.inputs['Height'])
    leather_normal = bump_g.outputs['Normal']
    gold_fac = None
    col_out = c2
    if cover_frame is not None:
        # blind-tooled double frame on the cover boards (object space, mm-accurate)
        y0f, y1f, h = cover_frame
        sxyz = t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'], sxyz.inputs[0])
        dy = t.math('MINIMUM', t.math('SUBTRACT', sxyz.outputs[1], y0f), t.math('SUBTRACT', y1f, sxyz.outputs[1]))
        dz = t.math('MINIMUM', sxyz.outputs[2], t.math('SUBTRACT', h, sxyz.outputs[2]))
        d = t.math('MINIMUM', dy, dz)
        def ring(r0, w):
            tri = t.math('SUBTRACT', 1.0, t.math('MULTIPLY', t.math('ABSOLUTE', t.math('SUBTRACT', d, r0)), 1.0 / w), clamp=True)
            return t.math('POWER', tri, 0.6)
        lines = t.math('MAXIMUM', ring(0.0095, 0.00035), ring(0.0115, 0.00025))
        bump_f = t.n('ShaderNodeBump', invert=True)
        bump_f.inputs['Strength'].default_value = 0.8
        bump_f.inputs['Distance'].default_value = 0.0002
        t.l(lines, bump_f.inputs['Height']); t.l(leather_normal, bump_f.inputs['Normal'])
        leather_normal = bump_f.outputs['Normal']
        col_out = t.mix(t.math('MULTIPLY', lines, 0.35), c2, (0.66, 0.55, 0.45, 1.0), blend='MULTIPLY')
    if mask_img is not None:
        uv = t.n('ShaderNodeTexCoord')
        mk = t.n('ShaderNodeTexImage', image=mask_img, extension='CLIP', interpolation='Cubic')
        t.l(uv.outputs['UV'], mk.inputs['Vector'])
        sep = t.n('ShaderNodeSeparateColor'); t.l(mk.outputs['Color'], sep.inputs[0])
        gmask, depth, rub = sep.outputs[0], sep.outputs[1], sep.outputs[2]
        # tooling bump (debossed, or raised for relief on the Qur'an cover)
        bump_t = t.n('ShaderNodeBump', invert=not relief_raised)
        bump_t.inputs['Strength'].default_value = 1.0
        bump_t.inputs['Distance'].default_value = 0.00013 if not relief_raised else 0.0006
        t.l(depth, bump_t.inputs['Height'])
        t.l(leather_normal, bump_t.inputs['Normal'])
        leather_normal = bump_t.outputs['Normal']
        # rubbed / burnished areas: a touch darker and glossier
        rubf = t.math('MULTIPLY', rub, 0.55)
        col_out = t.mix(rubf, c2, (0.86, 0.78, 0.70, 1.0), blend='MULTIPLY')
        rough_v = t.fmix(rubf, rough_v, rough_base - 0.18)
        # leather right next to stamped foil is pressed and darker
        halo = t.math('SUBTRACT', depth, gmask, clamp=True)
        col_out = t.mix(t.math('MULTIPLY', halo, 0.25), col_out, (0.74, 0.63, 0.52, 1.0), blend='MULTIPLY')
        if gold:
            # worn foil: fine noise removes gold where rubbed
            wn = t.n('ShaderNodeTexNoise', noise_dimensions='3D')
            wn.inputs['Scale'].default_value = 2400.0
            wn.inputs['Detail'].default_value = 3.0
            wn.inputs['Roughness'].default_value = 0.6
            t.l(tc.outputs['Object'], wn.inputs['Vector'])
            thr = t.math('MULTIPLY_ADD', rub, 0.10)
            thr.node.inputs[2].default_value = 0.30
            worn = t.math('GREATER_THAN', wn.outputs['Fac'], thr)
            wear_keep = t.math('MAXIMUM', worn, t.math('SUBTRACT', 1.0, t.math('MULTIPLY', rub, 1.0)))
            gold_fac = t.math('MULTIPLY', gmask, t.fmix(0.88, 1.0, wear_keep))
    bsdf = t.n('ShaderNodeBsdfPrincipled')
    t.l(col_out, bsdf.inputs['Base Color'])
    t.l(rough_v, bsdf.inputs['Roughness'])
    t.l(leather_normal, bsdf.inputs['Normal'])
    bsdf.inputs['Coat Weight'].default_value = coat
    bsdf.inputs['Coat Roughness'].default_value = 0.32
    bsdf.inputs['Sheen Weight'].default_value = sheen
    bsdf.inputs['Sheen Roughness'].default_value = 0.45
    bsdf.inputs['Specular IOR Level'].default_value = spec
    shader = bsdf.outputs[0]
    if gold_fac is not None:
        gb = t.n('ShaderNodeBsdfPrincipled')
        fcol, fmet, frough = foil if foil is not None else (GOLD_F0, 1.0, None)
        gb.inputs['Base Color'].default_value = fcol
        gb.inputs['Metallic'].default_value = fmet
        gn = t.n('ShaderNodeTexNoise', noise_dimensions='3D')
        gn.inputs['Scale'].default_value = 600.0
        t.l(tc.outputs['Object'], gn.inputs['Vector'])
        gr = t.math('MULTIPLY_ADD', gn.outputs['Fac'], 0.14)
        gr.node.inputs[2].default_value = 0.16 if frough is None else frough
        t.l(gr, gb.inputs['Roughness'])
        if fmet < 0.5:
            gb.inputs['Coat Weight'].default_value = 0.35
            gb.inputs['Coat Roughness'].default_value = 0.25
        # gold follows grain only weakly
        bg2 = t.n('ShaderNodeBump'); bg2.inputs['Strength'].default_value = 0.18
        bg2.inputs['Distance'].default_value = 0.00035
        t.l(disp, bg2.inputs['Height'])
        bt2 = t.n('ShaderNodeBump', invert=not relief_raised)
        bt2.inputs['Strength'].default_value = 1.0
        bt2.inputs['Distance'].default_value = 0.00005 if not relief_raised else 0.00025
        t.l(depth, bt2.inputs['Height']); t.l(bg2.outputs['Normal'], bt2.inputs['Normal'])
        t.l(bt2.outputs['Normal'], gb.inputs['Normal'])
        mx = t.n('ShaderNodeMixShader')
        t.l(gold_fac, mx.inputs[0]); t.l(shader, mx.inputs[1]); t.l(gb.outputs[0], mx.inputs[2])
        shader = mx.outputs[0]
    t.l(shader, out.inputs['Surface'])
    return mat


def paper_material(name, base=(226, 214, 190)):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    mp = t.n('ShaderNodeMapping'); t.l(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (2600.0, 18.0, 18.0)   # page lines across the thickness (x)
    n1 = t.n('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.0; n1.inputs['Detail'].default_value = 2.0
    t.l(mp.outputs['Vector'], n1.inputs['Vector'])
    mp2 = t.n('ShaderNodeMapping'); t.l(tc.outputs['Object'], mp2.inputs['Vector'])
    mp2.inputs['Scale'].default_value = (420.0, 6.0, 6.0)
    n2 = t.n('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.0; n2.inputs['Detail'].default_value = 1.0
    t.l(mp2.outputs['Vector'], n2.inputs['Vector'])
    v = t.math('MULTIPLY_ADD', n1.outputs['Fac'], 0.16)
    v.node.inputs[2].default_value = 0.92
    v2 = t.math('MULTIPLY_ADD', n2.outputs['Fac'], 0.10)
    v2.node.inputs[2].default_value = 0.95
    vv = t.math('MULTIPLY', v, v2)
    basec = t.n('ShaderNodeRGB'); basec.outputs[0].default_value = srgb2lin(base)
    c = t.mix(1.0, basec.outputs[0], vv, blend='MULTIPLY')
    bsdf = t.n('ShaderNodeBsdfPrincipled')
    t.l(c, bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.78
    bsdf.inputs['Subsurface Weight'].default_value = 0.0
    bump = t.n('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.0001
    t.l(n1.outputs['Fac'], bump.inputs['Height']); t.l(bump.outputs['Normal'], bsdf.inputs['Normal'])
    t.l(bsdf.outputs[0], out.inputs['Surface'])
    return mat


def headband_material():
    mat = bpy.data.materials.new('headband')
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    sx = t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'], sx.inputs[0])
    s = t.math('SINE', t.math('MULTIPLY', sx.outputs[0], 2 * math.pi / 0.0013))
    st = t.math('GREATER_THAN', s, 0.0)
    c = t.mix(st, srgb2lin((120, 32, 34)), srgb2lin((222, 204, 160)))
    bsdf = t.n('ShaderNodeBsdfPrincipled'); t.l(c, bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.5
    bsdf.inputs['Sheen Weight'].default_value = 0.4
    t.l(bsdf.outputs[0], out.inputs['Surface'])
    return mat


def wood_material(name, value=0.55, scale_m=1.8, rough_lo=0.28, rough_hi=0.48, coat=0.35, hue_shift=0.5,
                  sat=1.0, rotate=0.0, dust=0.0):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    mp = t.n('ShaderNodeMapping'); t.l(tc.outputs['UV'], mp.inputs['Vector'])
    mp.inputs['Rotation'].default_value = (0, 0, rotate)
    dif = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, 'walnut_veneer_diff_4k.jpg'), 'sRGB'))
    rough = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, 'walnut_veneer_rough_2k.jpg'), 'Non-Color'))
    nor = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, 'walnut_veneer_nor_gl_2k.png'), 'Non-Color'))
    for tx in (dif, rough, nor):
        t.l(mp.outputs['Vector'], tx.inputs['Vector'])
    hsv = t.n('ShaderNodeHueSaturation')
    hsv.inputs['Hue'].default_value = hue_shift
    hsv.inputs['Saturation'].default_value = sat
    hsv.inputs['Value'].default_value = value
    t.l(dif.outputs['Color'], hsv.inputs['Color'])
    rr = t.n('ShaderNodeMapRange'); t.l(rough.outputs['Color'], rr.inputs['Value'])
    rr.inputs['To Min'].default_value = rough_lo; rr.inputs['To Max'].default_value = rough_hi
    nm = t.n('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6
    t.l(nor.outputs['Color'], nm.inputs['Color'])
    bsdf = t.n('ShaderNodeBsdfPrincipled')
    col = hsv.outputs[0]
    rough_o = rr.outputs['Result']
    if dust > 0:
        dn = t.n('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 2600.0; dn.inputs['Detail'].default_value = 1.0
        t.l(tc.outputs['Object'], dn.inputs['Vector'])
        dd = t.n('ShaderNodeTexNoise'); dd.inputs['Scale'].default_value = 6.0
        t.l(tc.outputs['Object'], dd.inputs['Vector'])
        thr = t.math('MULTIPLY_ADD', dd.outputs['Fac'], -0.08)
        thr.node.inputs[2].default_value = 0.80
        speck = t.math('MULTIPLY', t.math('GREATER_THAN', dn.outputs['Fac'], thr), dust)
        haze = t.math('MULTIPLY', dd.outputs['Fac'], dust * 0.12)
        dm = t.math('MAXIMUM', speck, haze)
        col = t.mix(dm, col, (0.55, 0.50, 0.45, 1.0))
        rough_o = t.fmix(dm, rough_o, 0.9)
    t.l(col, bsdf.inputs['Base Color'])
    t.l(rough_o, bsdf.inputs['Roughness'])
    t.l(nm.outputs[0], bsdf.inputs['Normal'])
    bsdf.inputs['Coat Weight'].default_value = coat
    bsdf.inputs['Coat Roughness'].default_value = 0.22
    t.l(bsdf.outputs[0], out.inputs['Surface'])
    return mat


def velvet_material(name, color_srgb):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    mp = t.n('ShaderNodeMapping'); t.l(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (1 / 0.28, 1 / 0.28, 1 / 0.28)
    nor = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, 'velour_velvet_nor_gl_2k.png'), 'Non-Color'),
              projection='BOX', projection_blend=0.3)
    dif = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, 'velour_velvet_diff_2k.jpg'), 'Non-Color'),
              projection='BOX', projection_blend=0.3)
    t.l(mp.outputs['Vector'], nor.inputs['Vector']); t.l(mp.outputs['Vector'], dif.inputs['Vector'])
    lum = t.n('ShaderNodeRGBToBW'); t.l(dif.outputs['Color'], lum.inputs[0])
    lv = t.math('MULTIPLY_ADD', lum.outputs[0], 0.8); lv.node.inputs[2].default_value = 0.6
    base = t.n('ShaderNodeRGB'); base.outputs[0].default_value = srgb2lin(color_srgb)
    c = t.mix(1.0, base.outputs[0], lv, blend='MULTIPLY')
    bsdf = t.n('ShaderNodeBsdfPrincipled')
    t.l(c, bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.85
    bsdf.inputs['Sheen Weight'].default_value = 1.0
    bsdf.inputs['Sheen Roughness'].default_value = 0.35
    bsdf.inputs['Sheen Tint'].default_value = srgb2lin(tuple(min(255, c * 1.6 + 40) for c in color_srgb))
    bsdf.inputs['Specular IOR Level'].default_value = 0.25
    bump = t.n('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.3
    t.l(lum.outputs[0], bump.inputs['Height']); t.l(bump.outputs['Normal'], bsdf.inputs['Normal'])
    t.l(bsdf.outputs[0], out.inputs['Surface'])
    return mat


def plaster_material(name, color_srgb, rough=0.85):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    n = t.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.0; n.inputs['Detail'].default_value = 6.0
    t.l(tc.outputs['Object'], n.inputs['Vector'])
    v = t.math('MULTIPLY_ADD', n.outputs['Fac'], 0.25); v.node.inputs[2].default_value = 0.87
    base = t.n('ShaderNodeRGB'); base.outputs[0].default_value = srgb2lin(color_srgb)
    c = t.mix(1.0, base.outputs[0], v, blend='MULTIPLY')
    bsdf = t.n('ShaderNodeBsdfPrincipled'); t.l(c, bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    t.l(bsdf.outputs[0], out.inputs['Surface'])
    return mat



# =============================================================================== NOOK SCENE
RISALE_ALB = tuple(int(v) for v in arg('--risale', '236,110,44', str).split(','))   # tuned so lit leather reads ~#D68661
QURAN_ALB = tuple(int(v) for v in arg('--quran', '0,58,172', str).split(','))      # tuned so lit cover reads ~#144173
DESK_Z = 0.75
WALL_Y = arg('--wally', 0.56, float)
WALL_T = 0.42
GLASS_Y = WALL_Y + 0.36
WIN_W = 1.10
WIN_X0, WIN_X1 = -WIN_W / 2, WIN_W / 2
SILL_Z = DESK_Z + arg('--sillh', 0.035, float)
WIN_TOP = 2.05
ROOM_X, ROOM_BACK, CEIL = 1.9, -3.0, 2.75


# ----------------------------------------------------------------------------- extra helpers
def set_uv_box_face(ob, pred, uvfun):
    """Assign UVs on faces whose (local) normal satisfies pred; others get (-1,-1)."""
    me = ob.data
    uvl = me.uv_layers['UVMap']
    for poly in me.polygons:
        ok = pred(poly.normal)
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = uvfun(co) if ok else (-1.0, -1.0)


def mesh_multi(name, verts, faces, mats, face_mat, uvs=None, smooth=True):
    ob = mesh_obj(name, verts, faces, uvs=uvs, smooth=smooth)
    for m in mats:
        ob.data.materials.append(m)
    if len(ob.data.polygons) == len(face_mat):
        ob.data.polygons.foreach_set('material_index', np.asarray(face_mat, dtype=np.int32))
    else:
        print('WARNING material index mismatch', name, len(ob.data.polygons), len(face_mat))
    ob.data.update()
    return ob


def lathe(name, prof, n=128, mat=None, cap_start=True, cap_end=True):
    """Revolve an open (r, z) polyline about Z; caps both ends to the axis."""
    prof = np.asarray(prof, float)
    m = len(prof)
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    verts = []
    for r, z in prof:
        for t in th:
            verts.append((r * math.cos(t), r * math.sin(t), z))
    faces = []
    for i in range(m - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    if cap_start:
        c = len(verts); verts.append((0, 0, prof[0][1]))
        for k in range(n):
            faces.append((c, (k + 1) % n, k))
    if cap_end:
        c = len(verts); verts.append((0, 0, prof[-1][1]))
        base = (m - 1) * n
        for k in range(n):
            faces.append((c, base + k, base + (k + 1) % n))
    return mesh_obj(name, verts, faces, smooth=True, mat=mat)


def wood2(name, diff, rough, nor, value=1.0, hue=0.5, sat=1.0, rough_lo=0.3, rough_hi=0.5, coat=0.3,
          rotate=0.0, scale=1.0, coat_rough=0.18):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    mp = t.n('ShaderNodeMapping'); t.l(tc.outputs['UV'], mp.inputs['Vector'])
    mp.inputs['Rotation'].default_value = (0, 0, rotate)
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    d = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, diff), 'sRGB'))
    r = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, rough), 'Non-Color'))
    nn = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, nor), 'Non-Color'))
    for tx in (d, r, nn):
        t.l(mp.outputs['Vector'], tx.inputs['Vector'])
    hsv = t.n('ShaderNodeHueSaturation')
    hsv.inputs['Hue'].default_value = hue; hsv.inputs['Saturation'].default_value = sat
    hsv.inputs['Value'].default_value = value
    t.l(d.outputs['Color'], hsv.inputs['Color'])
    rr = t.n('ShaderNodeMapRange'); t.l(r.outputs['Color'], rr.inputs['Value'])
    rr.inputs['To Min'].default_value = rough_lo; rr.inputs['To Max'].default_value = rough_hi
    nm = t.n('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.5
    t.l(nn.outputs['Color'], nm.inputs['Color'])
    b = t.n('ShaderNodeBsdfPrincipled')
    t.l(hsv.outputs[0], b.inputs['Base Color']); t.l(rr.outputs['Result'], b.inputs['Roughness'])
    t.l(nm.outputs[0], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = coat_rough
    t.l(b.outputs[0], out.inputs['Surface'])
    return mat


def paint_material(name, srgb, rough=0.38, coat=0.15):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    n = t.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 180.0; n.inputs['Detail'].default_value = 4.0
    t.l(tc.outputs['Object'], n.inputs['Vector'])
    bmp = t.n('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.05
    t.l(n.outputs['Fac'], bmp.inputs['Height'])
    b = t.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = srgb2lin(srgb)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    t.l(bmp.outputs['Normal'], b.inputs['Normal'])
    t.l(b.outputs[0], out.inputs['Surface'])
    return mat


def plaster2(name, srgb, rough=0.9):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    n1 = t.n('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.5; n1.inputs['Detail'].default_value = 5.0
    n2 = t.n('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 90.0; n2.inputs['Detail'].default_value = 8.0
    for nn in (n1, n2):
        t.l(tc.outputs['Object'], nn.inputs['Vector'])
    v = t.math('MULTIPLY_ADD', n1.outputs['Fac'], 0.10); v.node.inputs[2].default_value = 0.95
    base = t.n('ShaderNodeRGB'); base.outputs[0].default_value = srgb2lin(srgb)
    c = t.mix(1.0, base.outputs[0], v, blend='MULTIPLY')
    b = t.n('ShaderNodeBsdfPrincipled'); t.l(c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    bmp = t.n('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.12; bmp.inputs['Distance'].default_value = 0.0005
    t.l(n2.outputs['Fac'], bmp.inputs['Height']); t.l(bmp.outputs['Normal'], b.inputs['Normal'])
    t.l(b.outputs[0], out.inputs['Surface'])
    return mat


def thin_glass():
    mat = bpy.data.materials.new('window_glass')
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tr = t.n('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.96, 0.975, 0.97, 1)
    gl = t.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.01
    fr = t.n('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.52
    mx = t.n('ShaderNodeMixShader')
    t.l(fr.outputs[0], mx.inputs[0]); t.l(tr.outputs[0], mx.inputs[1]); t.l(gl.outputs[0], mx.inputs[2])
    t.l(mx.outputs[0], out.inputs['Surface'])
    return mat


def page_material(name, ink_img, base=(238, 229, 209)):
    """Paper with printed ink (ink coverage from texture R). Object-space fibre noise."""
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    nf = t.n('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value = 900.0; nf.inputs['Detail'].default_value = 6.0
    t.l(tc.outputs['Object'], nf.inputs['Vector'])
    nl = t.n('ShaderNodeTexNoise'); nl.inputs['Scale'].default_value = 14.0; nl.inputs['Detail'].default_value = 3.0
    t.l(tc.outputs['Object'], nl.inputs['Vector'])
    pv = t.math('MULTIPLY_ADD', nf.outputs['Fac'], 0.06); pv.node.inputs[2].default_value = 0.97
    pl_ = t.math('MULTIPLY_ADD', nl.outputs['Fac'], 0.05); pl_.node.inputs[2].default_value = 0.975
    pvv = t.math('MULTIPLY', pv, pl_)
    basec = t.n('ShaderNodeRGB'); basec.outputs[0].default_value = srgb2lin(base)
    paper = t.mix(1.0, basec.outputs[0], pvv, blend='MULTIPLY')
    col_ = paper
    if ink_img is not None:
        uv = t.n('ShaderNodeTexCoord')
        it = t.n('ShaderNodeTexImage', image=ink_img, extension='CLIP', interpolation='Cubic')
        t.l(uv.outputs['UV'], it.inputs['Vector'])
        ni = t.n('ShaderNodeTexNoise'); ni.inputs['Scale'].default_value = 2500.0
        t.l(tc.outputs['Object'], ni.inputs['Vector'])
        sep = t.n('ShaderNodeSeparateColor'); t.l(it.outputs['Color'], sep.inputs[0])
        var = t.math('MULTIPLY_ADD', ni.outputs['Fac'], 0.12); var.node.inputs[2].default_value = 0.88
        k = t.math('MULTIPLY', sep.outputs[0], var)
        col_ = t.mix(t.math('MULTIPLY', k, 0.95), paper, (0.032, 0.030, 0.028, 1.0))
    b = t.n('ShaderNodeBsdfPrincipled')
    t.l(col_, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.72
    b.inputs['Sheen Weight'].default_value = 0.15
    b.inputs['Subsurface Weight'].default_value = 0.05
    b.inputs['Subsurface Radius'].default_value = (0.8, 0.7, 0.5)
    b.inputs['Subsurface Scale'].default_value = 0.002
    bmp = t.n('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.08; bmp.inputs['Distance'].default_value = 0.0002
    t.l(nf.outputs['Fac'], bmp.inputs['Height']); t.l(bmp.outputs['Normal'], b.inputs['Normal'])
    t.l(b.outputs[0], out.inputs['Surface'])
    return mat


def page_edge_material(name, axis='z', base=(232, 222, 200)):
    mat = bpy.data.materials.new(name)
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    mp = t.n('ShaderNodeMapping'); t.l(tc.outputs['Object'], mp.inputs['Vector'])
    sc = {'x': (2600.0, 18.0, 18.0), 'z': (18.0, 18.0, 2600.0)}[axis]
    mp.inputs['Scale'].default_value = sc
    n1 = t.n('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.0; n1.inputs['Detail'].default_value = 2.0
    t.l(mp.outputs['Vector'], n1.inputs['Vector'])
    v = t.math('MULTIPLY_ADD', n1.outputs['Fac'], 0.18); v.node.inputs[2].default_value = 0.88
    basec = t.n('ShaderNodeRGB'); basec.outputs[0].default_value = srgb2lin(base)
    c = t.mix(1.0, basec.outputs[0], v, blend='MULTIPLY')
    b = t.n('ShaderNodeBsdfPrincipled'); t.l(c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    bmp = t.n('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.3; bmp.inputs['Distance'].default_value = 0.0001
    t.l(n1.outputs['Fac'], bmp.inputs['Height']); t.l(bmp.outputs['Normal'], b.inputs['Normal'])
    t.l(b.outputs[0], out.inputs['Surface'])
    return mat


def sheer_material():
    """Sheer linen: openness varies with weave, slubs, fold angle (denser at grazing) and doubled hems.
    UV: u = metres along the fabric from the leading edge, v = metres up from the hem."""
    mat = bpy.data.materials.new('sheer_linen')
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    sep = t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['UV'], sep.inputs[0])
    mp = t.n('ShaderNodeMapping'); t.l(tc.outputs['UV'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (1 / 0.11, 1 / 0.11, 1)
    mk = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, 'rough_linen_mask_2k.jpg'), 'Non-Color'))
    df = t.n('ShaderNodeTexImage', image=img(os.path.join(PH, 'rough_linen_diff_2k.jpg'), 'Non-Color'))
    for tx in (mk, df):
        t.l(mp.outputs['Vector'], tx.inputs['Vector'])
    mk_bw = t.n('ShaderNodeRGBToBW'); t.l(mk.outputs['Color'], mk_bw.inputs[0])
    lum = t.n('ShaderNodeRGBToBW'); t.l(df.outputs['Color'], lum.inputs[0])
    # slubs: thread irregularities stretched along the warp (vertical)
    ms = t.n('ShaderNodeMapping'); t.l(tc.outputs['UV'], ms.inputs['Vector'])
    ms.inputs['Scale'].default_value = (260.0, 6.0, 1.0)
    sl = t.n('ShaderNodeTexNoise'); sl.inputs['Scale'].default_value = 1.0; sl.inputs['Detail'].default_value = 3.0
    t.l(ms.outputs['Vector'], sl.inputs['Vector'])
    base_open = arg('--sheer', 0.66, float)
    op = t.math('MULTIPLY_ADD', mk_bw.outputs[0], -0.22); op.node.inputs[2].default_value = base_open
    op = t.math('MULTIPLY', op, t.math('MULTIPLY_ADD', sl.outputs['Fac'], 0.36))
    op.node.inputs[1].links[0].from_node.inputs[2].default_value = 0.82
    # fold angle: fabric seen at a grazing angle is denser
    lw = t.n('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    fac = t.math('POWER', lw.outputs['Facing'], 1.6)
    op = t.math('MULTIPLY', op, t.math('SUBTRACT', 1.0, t.math('MULTIPLY', fac, 0.75)))
    # doubled hems: leading edge (4 cm) and bottom (5 cm), with a denser stitch line
    hem_l = t.math('LESS_THAN', sep.outputs[0], 0.030)
    hem_b = t.math('LESS_THAN', sep.outputs[1], 0.050)
    hem = t.math('MAXIMUM', hem_l, hem_b)
    st_l = t.math('LESS_THAN', t.math('ABSOLUTE', t.math('SUBTRACT', sep.outputs[0], 0.030)), 0.0012)
    st_b = t.math('LESS_THAN', t.math('ABSOLUTE', t.math('SUBTRACT', sep.outputs[1], 0.050)), 0.0012)
    stitch = t.math('MAXIMUM', st_l, st_b)
    op = t.math('MULTIPLY', op, t.fmix(hem, 1.0, 0.52))
    op = t.math('MULTIPLY', op, t.fmix(stitch, 1.0, 0.45))
    tint = t.n('ShaderNodeRGB'); tint.outputs[0].default_value = srgb2lin((242, 236, 224))
    c = t.mix(1.0, tint.outputs[0], t.math('MULTIPLY_ADD', lum.outputs[0], 0.3), blend='MULTIPLY')
    trl = t.n('ShaderNodeBsdfTranslucent'); t.l(c, trl.inputs['Color'])
    dif = t.n('ShaderNodeBsdfPrincipled'); t.l(c, dif.inputs['Base Color'])
    dif.inputs['Roughness'].default_value = 0.9
    dif.inputs['Sheen Weight'].default_value = 0.6
    bmp = t.n('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.15
    t.l(mk_bw.outputs[0], bmp.inputs['Height']); t.l(bmp.outputs['Normal'], dif.inputs['Normal'])
    fab = t.n('ShaderNodeMixShader'); fab.inputs[0].default_value = 0.5
    t.l(dif.outputs[0], fab.inputs[1]); t.l(trl.outputs[0], fab.inputs[2])
    tr = t.n('ShaderNodeBsdfTransparent')
    mx = t.n('ShaderNodeMixShader')
    t.l(op, mx.inputs[0]); t.l(fab.outputs[0], mx.inputs[1]); t.l(tr.outputs[0], mx.inputs[2])
    t.l(mx.outputs[0], out.inputs['Surface'])
    return mat


def tea_glass_material():
    mat = bpy.data.materials.new('tea_glass')
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    b = t.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (1, 1, 1, 1)
    b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.0
    b.inputs['IOR'].default_value = 1.5
    t.l(b.outputs[0], out.inputs['Surface'])
    return mat


def tea_liquid_material():
    mat = bpy.data.materials.new('tea_liquid')
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    g = t.n('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = 1.335; g.inputs['Roughness'].default_value = 0.12
    va = t.n('ShaderNodeVolumeAbsorption')
    va.inputs['Color'].default_value = (0.95, 0.42, 0.08, 1)
    va.inputs['Density'].default_value = arg('--teadens', 70.0, float)
    t.l(g.outputs[0], out.inputs['Surface']); t.l(va.outputs[0], out.inputs['Volume'])
    return mat


def porcelain_material():
    mat = bpy.data.materials.new('porcelain')
    t = NT(mat)
    out = t.n('ShaderNodeOutputMaterial')
    tc = t.n('ShaderNodeTexCoord')
    sx = t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'], sx.inputs[0])
    r = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', sx.outputs[0], sx.outputs[0]), t.math('MULTIPLY', sx.outputs[1], sx.outputs[1])))
    band = t.math('MULTIPLY', t.math('GREATER_THAN', r, 0.0475), t.math('LESS_THAN', r, 0.0495))
    w = t.n('ShaderNodeBsdfPrincipled')
    w.inputs['Base Color'].default_value = srgb2lin((240, 238, 232))
    w.inputs['Roughness'].default_value = 0.08
    w.inputs['Subsurface Weight'].default_value = 0.15
    w.inputs['Subsurface Radius'].default_value = (1.0, 0.9, 0.8)
    w.inputs['Subsurface Scale'].default_value = 0.002
    gd = t.n('ShaderNodeBsdfPrincipled')
    gd.inputs['Base Color'].default_value = GOLD_F0; gd.inputs['Metallic'].default_value = 1.0
    gd.inputs['Roughness'].default_value = 0.2
    mx = t.n('ShaderNodeMixShader'); t.l(band, mx.inputs[0]); t.l(w.outputs[0], mx.inputs[1]); t.l(gd.outputs[0], mx.inputs[2])
    t.l(mx.outputs[0], out.inputs['Surface'])
    return mat


# ----------------------------------------------------------------------------- textures (spec -> artwork)
PAGE = dict(w_mm=165, h_mm=235, px_per_mm=24, outer_mm=17, inner_mm=20, top_mm=19, head_base_mm=12.5, rule_mm=14.6,
            body_pt=15.5, head_pt=17, run_pt=10.5, leading_mm=7.8, indent_mm=7)
QW, QH, QT = 190 * MM, 270 * MM, 36 * MM
STACK = [('sozler', 'SÖZLER', 0.1869, ['Sözler']), ('sualar', 'ŞUÂLAR', 0.1582, ['Şuâlar']),
         ('mektubat', 'MEKTUBAT', 0.131, ['Mektubat'])]
vols = []
for key, title, ratio, lines in STACK:
    T = ratio * H_BOOK
    rb = min(0.10 * T + 1.4 * MM, 6.0 * MM)
    P_, i0, i1, g_ = spine_profile(T, rb)
    L_arc = float(np.sum(np.linalg.norm(np.diff(P_, axis=0), axis=1)[i0:i1]))
    vols.append(dict(key=key, cover_title=title, spine_lines=lines, spine_mm=round(L_arc / MM, 3), w_mm=170, h_mm=240,
                     px_per_mm=14, bands=BANDS, panels=PANELS, title_frac=0.72, edge_rub=0.12, title_in_head=True, _T=T, _rb=rb))
spec = dict(page=PAGE, quran=dict(w_mm=QW / MM, h_mm=QH / MM, t_mm=QT / MM, px_per_mm=14, corner_r_mm=32,
                                  semse_w_mm=116, semse_h_mm=168, callig_w_mm=76, callig_h_mm=104, callig_gap_mm=-1.5),
            volumes=[{k: v for k, v in d.items() if not k.startswith('_')} for d in vols])
sp_path = os.path.join(TEXN, 'spec.json')
try:
    old = json.load(open(sp_path, encoding='utf-8'))
except Exception:
    old = None
if RETEX or old != json.loads(json.dumps(spec, ensure_ascii=False)) or not os.path.exists(os.path.join(TEXN, 'page_240.png')):
    json.dump(spec, open(sp_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    subprocess.run(['python3', os.path.join(HERE, 'make_nook_textures.py'), HERE], check=True)

# ----------------------------------------------------------------------------- materials
oak_desk = wood2('oak_desk', 'oak_veneer_01_diff_4k.jpg', 'oak_veneer_01_rough_2k.jpg', 'oak_veneer_01_nor_gl_2k.jpg',
                 value=arg('--deskv', 0.80, float), hue=0.495, sat=arg('--desksat', 0.72, float), rough_lo=0.28, rough_hi=0.45, coat=0.35,
                 rotate=math.pi / 2, scale=0.984)
oak_sill = wood2('oak_sill', 'oak_veneer_01_diff_4k.jpg', 'oak_veneer_01_rough_2k.jpg', 'oak_veneer_01_nor_gl_2k.jpg',
                 value=0.85, hue=0.495, sat=0.85, rough_lo=0.3, rough_hi=0.5, coat=0.3, rotate=math.pi / 2, scale=0.984)
plaster = plaster2('plaster', (232, 224, 210))
frame_paint = paint_material('frame_paint', (238, 234, 224))
glass_mat = thin_glass()
floor_mat = wood2('floor', 'oak_veneer_01_diff_4k.jpg', 'oak_veneer_01_rough_2k.jpg', 'oak_veneer_01_nor_gl_2k.jpg',
                  value=0.45, rough_lo=0.35, rough_hi=0.6, coat=0.2, scale=0.984)
sheer = sheer_material()
edge_z = page_edge_material('page_edges_z', 'z')
pages_x = page_edge_material('page_block_x', 'x')
hb_mat = headband_material()

# ----------------------------------------------------------------------------- room
def boxw(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0, segs=2):
    return box_obj(name, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1), mat=mat,
                   bevel=bevel, segs=segs)

boxw('floor', -ROOM_X, ROOM_X, ROOM_BACK, WALL_Y + WALL_T, -0.02, 0.0, floor_mat)
boxw('ceiling', -ROOM_X, ROOM_X, ROOM_BACK, WALL_Y + WALL_T, CEIL, CEIL + 0.02, plaster)
boxw('wall_left', -ROOM_X - 0.02, -ROOM_X, ROOM_BACK, WALL_Y, 0, CEIL, plaster)
boxw('wall_right', ROOM_X, ROOM_X + 0.02, ROOM_BACK, WALL_Y, 0, CEIL, plaster)
boxw('wall_back', -ROOM_X, ROOM_X, ROOM_BACK - 0.02, ROOM_BACK, 0, CEIL, plaster)
# window wall (thick) with a niche
Y0, Y1 = WALL_Y, WALL_Y + WALL_T
boxw('wall_win_L', -ROOM_X, WIN_X0, Y0, Y1, 0, CEIL, plaster)
boxw('wall_win_R', WIN_X1, ROOM_X, Y0, Y1, 0, CEIL, plaster)
boxw('wall_win_B', WIN_X0, WIN_X1, Y0, Y1, 0, SILL_Z - 0.032, plaster)
boxw('wall_win_T', WIN_X0, WIN_X1, Y0, Y1, WIN_TOP, CEIL, plaster)
# oak sill (projects 2.5 cm into the room, small horns past the reveals)
sill = boxw('sill', WIN_X0 - 0.035, WIN_X1 + 0.035, Y0 - 0.028, GLASS_Y - 0.03, SILL_Z - 0.032, SILL_Z, oak_sill,
            bevel=3 * MM, segs=4)
# window frame + glass
FW, FD = 0.065, 0.07
boxw('frame_L', WIN_X0, WIN_X0 + FW, GLASS_Y - 0.03, GLASS_Y + 0.04, SILL_Z, WIN_TOP, frame_paint, bevel=2 * MM)
boxw('frame_R', WIN_X1 - FW, WIN_X1, GLASS_Y - 0.03, GLASS_Y + 0.04, SILL_Z, WIN_TOP, frame_paint, bevel=2 * MM)
boxw('frame_B', WIN_X0, WIN_X1, GLASS_Y - 0.03, GLASS_Y + 0.04, SILL_Z, SILL_Z + arg('--railh', 0.075, float), frame_paint, bevel=2 * MM)
boxw('frame_T', WIN_X0, WIN_X1, GLASS_Y - 0.03, GLASS_Y + 0.04, WIN_TOP - FW, WIN_TOP, frame_paint, bevel=2 * MM)
glass = boxw('window_glass', WIN_X0 + FW - 0.01, WIN_X1 - FW + 0.01, GLASS_Y - 0.002, GLASS_Y + 0.002,
             SILL_Z + arg('--railh', 0.075, float) - 0.01, WIN_TOP - FW + 0.01, glass_mat)
# desk (oak) with legs
boxw('desk_top', -0.78, 0.78, 0.0, WALL_Y - 0.002, DESK_Z - 0.035, DESK_Z, oak_desk, bevel=2.5 * MM, segs=3)
for lx in (-0.74, 0.70):
    for ly in (0.04, WALL_Y - 0.06):
        boxw('desk_leg', lx, lx + 0.045, ly, ly + 0.045, 0.0, DESK_Z - 0.035, oak_desk)


# ----------------------------------------------------------------------------- the open book (Lem'alar, page 240)
PW, PHt = 0.165, 0.235          # page
T_HALF = 0.0118                  # page stack per side
OB_ROT = math.radians(arg('--bookrot', -3.0, float))
OB_GUT = Vector((arg('--gutx', 0.17, float), arg('--guty', 0.265, float), DESK_Z))


def page_z(s, yy):
    bulge = 0.0032 * (1 + 0.25 * math.sin(math.pi * yy / PHt * 1.3 + 0.4))
    sb = 0.034
    z = 0.0032 + T_HALF * (0.30 + 0.70 * (1 - math.exp(-s / 0.0095))) + bulge * (s / sb) * math.exp(1 - s / sb)
    z += 0.0004 * math.sin(s * 70 + yy * 30) * min(1, s / 0.02)   # slight cockling
    return z


def build_open_book():
    parent = bpy.data.objects.new('open_book', None)
    link(parent)
    m_page_l = page_material('page_240', img(os.path.join(TEXN, 'page_240.png'), 'Non-Color'))
    m_page_r = page_material('page_241', None)
    m_leather = leather_material('open_cover', RISALE_ALB, seed=7.0, rough_base=0.52, coat=0.06, sheen=0.05, spec=0.38)
    # boards
    for side in (-1, 1):
        b = boxw('ob_board_%d' % side, side * 0.0035, side * (0.0035 + 0.170), -0.120, 0.120, 0.0, 0.0031, m_leather,
                 bevel=0.9 * MM, segs=3)
        b.parent = parent
    # spine under the gutter
    sp = boxw('ob_spine', -0.010, 0.010, -0.120, 0.120, 0.0, 0.0028, m_leather, bevel=1.5 * MM, segs=3)
    sp.parent = parent
    # page blocks
    s_vals = np.concatenate([np.linspace(0, 0.03, 45), np.linspace(0.03, PW - 0.004, 70)[1:]])
    ys = np.linspace(-PHt / 2, PHt / 2, 90)
    for side, mtop in ((-1, m_page_l), (1, m_page_r)):
        ns, ny = len(s_vals), len(ys)
        top = np.zeros((ny, ns, 3)); bot = np.zeros((ny, ns, 3))
        for j, yy in enumerate(ys):
            for i, s in enumerate(s_vals):
                x = side * (0.0018 + s)
                top[j, i] = (x, yy, page_z(s, yy))
                bot[j, i] = (x, yy, 0.0034)
        # arc length along the profile (mid row) for UVs
        mid = top[ny // 2]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid[:, [0, 2]], axis=0), axis=1))])
        if side < 0:
            u = (PW - 0.004 - L) / PW
        else:
            u = (0.004 + L) / PW
        verts = np.vstack([top.reshape(-1, 3), bot.reshape(-1, 3)])
        off = ny * ns
        idx = lambda j, i: j * ns + i
        faces, fm = [], []
        for j in range(ny - 1):
            for i in range(ns - 1):
                a, b, c, d = idx(j, i), idx(j, i + 1), idx(j + 1, i + 1), idx(j + 1, i)
                if side < 0:
                    faces.append((a, d, c, b))
                    faces.append((off + a, off + b, off + c, off + d))
                else:
                    faces.append((a, b, c, d))
                    faces.append((off + a, off + d, off + c, off + b))
                fm += [0, 1]
        for i in range(ns - 1):   # head / tail walls
            for j, flip in ((0, side > 0), (ny - 1, side < 0)):
                q = (idx(j, i), idx(j, i + 1), off + idx(j, i + 1), off + idx(j, i))
                faces.append(q if flip else q[::-1]); fm.append(1)
        for j in range(ny - 1):   # fore-edge and gutter walls
            for i, flip in ((ns - 1, side > 0), (0, side < 0)):
                q = (idx(j, i), off + idx(j, i), off + idx(j + 1, i), idx(j + 1, i))
                faces.append(q if flip else q[::-1]); fm.append(1)
        uv_top = np.stack([np.repeat(u[None, :], ny, 0), np.repeat(((ys + PHt / 2) / PHt)[:, None], ns, 1)], -1)
        uvs = np.vstack([uv_top.reshape(-1, 2), np.full((off, 2), -1.0)])
        ob = mesh_multi('ob_pages_%s' % ('L' if side < 0 else 'R'), verts, faces, [mtop, edge_z], fm, uvs=uvs)
        ob.parent = parent
    # headband at the gutter head
    hb = lathe('ob_headband', [(0.0012, -0.007), (0.0012, 0.007)], n=12, mat=hb_mat)
    hb.rotation_euler = (0, math.pi / 2, 0)
    hb.location = (0, PHt / 2 + 0.0008, 0.0058)
    hb.parent = parent
    parent.location = OB_GUT
    parent.rotation_euler = (0, 0, OB_ROT)
    return parent, m_leather


open_book, m_open_leather = build_open_book()


def page240_world(u_tex, from_top_mm):
    """World position of a point on page 240 given texture u (0 = outer edge, 1 = gutter) and mm from the top."""
    L = PW - 0.004 - u_tex * PW
    s = max(L, 0.0)
    yy = PHt / 2 - from_top_mm * MM
    loc = Vector((-(0.0018 + s), yy, page_z(s, yy)))
    return open_book.matrix_world @ loc


# ----------------------------------------------------------------------------- closed volumes (tidy stack)
def build_closed_book(name, T, rb, m_spine, m_cover, m_cover_front):
    # m_cover: back board (x-), m_cover_front: front board (x+); both may carry artwork via UVs
    parent = bpy.data.objects.new(name, None)
    link(parent)
    sp, L_arc, g = build_spine(name + '_spine', T, rb, m_spine)
    hw = T / 2
    y_end = D_BOOK - rb
    bl = box_obj(name + '_boardL', -hw, -hw + BOARD, g, y_end, 0.0, H_BOOK, mat=m_cover, bevel=0.9 * MM, segs=3)
    set_uv_box_face(bl, lambda n: n.x < -0.5, lambda co: (1 - (co.y - g) / (y_end - g), co.z / H_BOOK))
    br = box_obj(name + '_boardR', hw - BOARD, hw, g, y_end, 0.0, H_BOOK, mat=m_cover_front, bevel=0.9 * MM, segs=3)
    set_uv_box_face(br, lambda n: n.x > 0.5, lambda co: ((co.y - g) / (y_end - g), co.z / H_BOOK))
    pb = build_pageblock(name + '_pages', T, rb, g, pages_x)
    hb = build_headband(name + '_hb', T, rb, hb_mat)
    for ob in (sp, bl, br, pb, hb):
        ob.parent = parent
        ob.location = (0, rb, 0)
    return parent


STACK_POS = Vector((arg('--stackx', -0.30, float), arg('--stacky', 0.335, float), DESK_Z))
STACK_YAW = math.radians(arg('--stackyaw', -1.0, float))
z_acc = 0.0
stack_objs = []
for k, v in enumerate(vols):
    tint = tuple(int(c + rng.uniform(-3, 3)) for c in RISALE_ALB)
    LK = dict(rough_base=0.52, coat=0.06, sheen=0.05, spec=0.38)
    m_sp = leather_material('risale_spine_' + v['key'], tint, mask_img=img(os.path.join(TEXN, 'risale_spine_%s.png' % v['key']), 'Non-Color'), seed=k * 1.3, **LK)
    m_cv = leather_material('risale_back_' + v['key'], tint, mask_img=img(os.path.join(TEXN, 'risale_back_%s.png' % v['key']), 'Non-Color'), seed=k * 1.3 + 0.4, **LK)
    m_cf = leather_material('risale_front_' + v['key'], tint, mask_img=img(os.path.join(TEXN, 'risale_cover_%s.png' % v['key']), 'Non-Color'), seed=k * 1.3 + 0.7, **LK)
    bk = build_closed_book('vol_' + v['key'], v['_T'], v['_rb'], m_sp, m_cv, m_cf)
    T = v['_T']
    Rtip = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_4x4()      # lie flat: head -> +x, back cover up, spine faces camera
    jit = Matrix.Rotation(STACK_YAW + math.radians(rng.uniform(-1.2, 1.2)), 4, 'Z')
    dx, dy = rng.uniform(-0.004, 0.004), rng.uniform(-0.003, 0.003)
    bk.matrix_world = Matrix.Translation(STACK_POS + Vector((dx, dy, z_acc + T / 2))) @ jit @ Rtip
    z_acc += T + 0.0004
    stack_objs.append(bk)

# ----------------------------------------------------------------------------- tea glass + saucer
TEA_POS = Vector((arg('--teax', 0.133, float), arg('--teay', 0.452, float), DESK_Z))
outer = [(0.0200, 0.0), (0.0213, 0.0012), (0.0216, 0.004), (0.0232, 0.010), (0.0241, 0.0165), (0.0234, 0.026),
         (0.0207, 0.036), (0.0187, 0.045), (0.0186, 0.052), (0.0199, 0.062), (0.0224, 0.075), (0.0248, 0.088),
         (0.0261, 0.0965), (0.0265, 0.0985)]
rim = [(0.0262, 0.0993), (0.0256, 0.0992)]
inner = [(r - 0.0012, z) for (r, z) in outer[::-1] if z > 0.008]
inner = [(0.0253, 0.0984)] + inner[1:] + [(0.0185, 0.0075), (0.008, 0.0068)]
glass_prof = [(0.0005, 0.0)] + outer + rim + inner + [(0.0005, 0.0066)]
tea_g = lathe('tea_glass', glass_prof, n=128, mat=tea_glass_material(), cap_start=True, cap_end=True)
fill_z = 0.080
liq = [(0.0005, 0.0071), (0.008, 0.0072), (0.0183, 0.0078)]
for (r, z) in outer:
    if 0.010 < z < fill_z:
        liq.append((r - 0.00135, z))
rr_top = np.interp(fill_z, [z for r, z in outer], [r for r, z in outer]) - 0.00135
liq += [(rr_top, fill_z), (0.0005, fill_z)]
tea_l = lathe('tea_liquid', liq, n=128, mat=tea_liquid_material(), cap_start=True, cap_end=True)
sauc_prof = [(0.0005, 0.0018), (0.034, 0.0018), (0.0355, 0.0), (0.0395, 0.0), (0.041, 0.0022), (0.050, 0.0068),
             (0.0555, 0.0098), (0.0558, 0.0108), (0.0550, 0.0110), (0.049, 0.0082), (0.040, 0.0052), (0.028, 0.0045),
             (0.0005, 0.0045)]
saucer = lathe('saucer', sauc_prof, n=160, mat=porcelain_material(), cap_start=True, cap_end=True)
saucer.location = TEA_POS
tea_g.location = TEA_POS + Vector((0.004, 0.0, 0.0046))
tea_l.location = tea_g.location

# ----------------------------------------------------------------------------- the Qur'an (alone on the sill)
q_mask = img(os.path.join(TEXN, 'quran_cover.png'), 'Non-Color')
q_spine_mask = img(os.path.join(TEXN, 'quran_spine.png'), 'Non-Color')
WHITE_FOIL = ((0.92, 0.92, 0.90, 1.0), 0.0, 0.30)
q_cover = leather_material('quran_cover', QURAN_ALB, mask_img=q_mask, seed=3.3, rough_base=0.72, coat=0.0, sheen=0.0, spec=0.06,
                           foil=WHITE_FOIL)
q_plain = leather_material('quran_leather', QURAN_ALB, seed=4.1, rough_base=0.72, coat=0.0, sheen=0.0, spec=0.06)
q_spinem = leather_material('quran_spine', QURAN_ALB, mask_img=q_spine_mask, seed=4.6, rough_base=0.58, coat=0.0,
                            sheen=0.0, foil=WHITE_FOIL)
q_pages = page_edge_material('quran_page_edges', 'z', base=(236, 228, 210))


def build_quran():
    parent = bpy.data.objects.new('quran', None)
    link(parent)
    bt = 3.4 * MM
    rbq = 3.0 * MM
    back = box_obj('q_back', -QW / 2, QW / 2, 0, QH, 0, bt, mat=q_plain, bevel=1.0 * MM, segs=3)
    front = box_obj('q_front', -QW / 2, QW / 2, 0, QH, QT - bt, QT, mat=q_cover, bevel=1.0 * MM, segs=3)
    set_uv_box_face(front, lambda n: n.z > 0.5, lambda co: ((co.x + QW / 2) / QW, co.y / QH))
    pages = box_obj('q_pages', -QW / 2 + 3 * MM, QW / 2 - 0.5 * MM, 3 * MM, QH - 3 * MM, bt, QT - bt, mat=q_pages,
                    bevel=0.5 * MM, segs=2)
    n = 28
    verts, faces, uvs = [], [], []
    hw = QT / 2
    R = (hw * hw + rbq * rbq) / (2 * rbq)
    th0 = math.asin(hw / R)
    x_base = QW / 2 - 1.0 * MM
    for yv in (0.0, QH):
        for k in range(n + 1):
            a_ = -th0 + 2 * th0 * k / n
            verts.append((x_base + (R * math.cos(a_) - (R - rbq)), yv, hw + R * math.sin(a_)))
            uvs.append((k / n, yv / QH))
        for k in range(n + 1):
            a_ = -th0 + 2 * th0 * k / n
            verts.append((x_base - 2.0 * MM + (R * math.cos(a_) - (R - rbq)), yv, hw + (R * math.sin(a_)) * 0.92))
            uvs.append((-1, -1))
    m = n + 1
    for k in range(n):
        o0, o1 = k, 2 * m + k
        faces.append((o0, o0 + 1, o1 + 1, o1))
        i0, i1 = m + k, 3 * m + k
        faces.append((i0, i1, i1 + 1, i0 + 1))
        faces.append((o0, i0, i0 + 1, o0 + 1))
        faces.append((o1, o1 + 1, i1 + 1, i1))
    spn = mesh_obj('q_spine', verts, faces, uvs=uvs, smooth=True, mat=q_spinem)
    for ob in (back, front, pages, spn):
        ob.parent = parent
    return parent


quran = build_quran()
Q_POS = Vector((arg('--qx', 0.045, float), WALL_Y + arg('--qdy', 0.035, float), SILL_Z))
quran.location = Q_POS
quran.rotation_euler = (0, 0, math.radians(arg('--qyaw', 0.0, float)))

# ----------------------------------------------------------------------------- sheer curtain (right)
def build_curtain():
    """Gathered sheer panel: irregular deep pleats, slightly wandering leading edge, uneven hem."""
    x_lead, x1 = arg('--curtx0', 0.132, float), 0.80
    z0, z1 = DESK_Z + 0.024, 2.28
    yc = WALL_Y - 0.036                      # mean plane; pleats stay in front of the wall and behind the tea glass
    r2 = random.Random(11)
    # pleat widths/depths (irregular)
    widths, amps = [], []
    acc = 0.0
    while acc < (x1 - x_lead) + 0.3:
        near = acc < 0.22                         # tighter gathering near the leading edge
        w = r2.uniform(0.040, 0.070) if near else r2.uniform(0.065, 0.13)
        widths.append(w); amps.append(r2.uniform(0.018, 0.026) if near else r2.uniform(0.022, 0.032)); acc += w
    edges = np.concatenate([[0], np.cumsum(widths)])
    nx, nz = 340, 150
    us = np.linspace(0, x1 - x_lead, nx)
    zs = np.linspace(z0, z1, nz)
    ph_z = [r2.uniform(0, 6.28) for _ in range(len(widths))]
    verts, uvs = [], []
    for j, z in enumerate(zs):
        tz = (z - z0) / (z1 - z0)
        # leading edge wanders a little (only to the right, never toward the Qur'an)
        xl = x_lead + 0.007 + 0.005 * math.sin(z * 7.3 + 0.4) + 0.003 * math.sin(z * 19 + 1.7) + 0.0015 * math.sin(z * 53)
        prev = None
        arc = 0.0
        for i, u in enumerate(us):
            k = min(int(np.searchsorted(edges, u, side='right')) - 1, len(widths) - 1)
            t = (u - edges[k]) / widths[k]
            a0, a1_ = amps[k], amps[min(k + 1, len(amps) - 1)]
            sm = t * t * (3 - 2 * t)
            amp = (a0 * (1 - sm) + a1_ * sm) * (0.80 + 0.30 * (1 - tz)) * (0.6 + 0.4 * min(1, u / 0.06))
            phase = 2 * math.pi * (k + t) + 0.35 * math.sin(z * 1.9 + ph_z[k])
            y = yc - amp * math.cos(phase) - 0.004 * math.sin(z * 3.1 + u * 11)
            x = xl + u + 0.006 * math.sin(phase) * (1 - tz)
            if u < 0.03:      # the doubled leading edge turns slightly toward the room
                y -= 0.010 * (1 - u / 0.03) * (0.5 + 0.5 * (1 - tz))
            zz = z + (0.007 * math.sin(phase + 0.9) + 0.004 * math.sin(u * 37 + 1.3)) * (1 - tz) ** 10
            if prev is not None:
                arc += math.hypot(x - prev[0], y - prev[1])
            prev = (x, y)
            verts.append((x, y, zz))
            uvs.append((arc, z - z0))
    faces = []
    for j in range(nz - 1):
        for i in range(nx - 1):
            a_ = j * nx + i
            faces.append((a_, a_ + 1, a_ + nx + 1, a_ + nx))
    ob = mesh_obj('curtain', verts, faces, uvs=uvs, smooth=True, mat=sheer)
    rod = lathe('curtain_rod', [(0.011, -1.0), (0.011, 1.0)], n=24, mat=paint_material('rod', (60, 48, 40), 0.3))
    rod.rotation_euler = (0, math.pi / 2, 0)
    rod.location = (0.0, yc - 0.01, 2.30)
    return ob


curtain = build_curtain()

# ----------------------------------------------------------------------------- world (HDRI), sun, portal
HDRI_SRC = os.path.join(PH, 'lakeside_sunrise_8k.hdr')
HDRI = os.path.join(TEXN, 'lakeside_sunrise_8k_retouched.hdr')
VIEW_U = arg('--viewu', 0.565, float)
THETA = math.pi / 2 - 2 * math.pi * VIEW_U          # mapping rotation so that +Y looks at u=VIEW_U
CLAMP = arg('--clamp', 60.0, float)


def retouch(pix, u0=0.5755, u1=0.5935, el0=-32.0, el1=10.0, sky_el=4.5, shift=0.022, feather=14):
    """Remove the thin dead tree standing in the water left of the sun (texture-preserving fill)."""
    H_, W_ = pix.shape[:2]
    a0, a1 = int(u0 * W_), int(u1 * W_)
    sh = int(shift * W_)
    r0 = int((0.5 + el0 / 180) * H_); r1 = int((0.5 + el1 / 180) * H_)
    rs = int((0.5 + sky_el / 180) * H_)
    n = a1 - a0
    t = np.linspace(0, 1, n)[None, :, None]
    Lb = pix[r0:r1, a0 - 6:a0 - 1].mean(1, keepdims=True)
    Rb = pix[r0:r1, a1 + 1:a1 + 6].mean(1, keepdims=True)
    src = pix[r0:r1, a0 - sh:a1 - sh]
    sL = pix[r0:r1, a0 - sh - 6:a0 - sh - 1].mean(1, keepdims=True)
    sR = pix[r0:r1, a1 - sh + 1:a1 - sh + 6].mean(1, keepdims=True)
    target = Lb * (1 - t) + Rb * t
    base = sL * (1 - t) + sR * t
    tex = src * (target / np.maximum(base, 1e-4))
    rows = np.arange(r0, r1)[:, None, None]
    fill = np.where(rows >= rs, target, tex)          # smooth gradient in the open sky, texture below
    w = np.ones(n); w[:feather] = np.linspace(0, 1, feather); w[-feather:] = np.linspace(1, 0, feather)
    w = w[None, :, None]
    pix[r0:r1, a0:a1] = pix[r0:r1, a0:a1] * (1 - w) + fill * w
    return pix


if not os.path.exists(HDRI):
    _src = img(HDRI_SRC, 'Linear Rec.709')
    _w, _h = _src.size
    _p = np.empty(_w * _h * 4, np.float32); _src.pixels.foreach_get(_p)
    _p = _p.reshape(_h, _w, 4)
    _p[:, :, :3] = retouch(_p[:, :, :3])
    _src.pixels.foreach_set(_p.ravel())
    _src.filepath_raw = HDRI
    _src.file_format = 'HDR'
    _src.save()
    bpy.data.images.remove(_src)
    del _p
    print('retouched HDRI written', flush=True)
hd = img(HDRI, 'Linear Rec.709')
w_, h_ = hd.size
pix = np.empty(w_ * h_ * 4, np.float32)
hd.pixels.foreach_get(pix)
pix = pix.reshape(h_, w_, 4)[:, :, :3]
lum = pix @ np.array([0.2126, 0.7152, 0.0722], np.float32)
iy, ix = np.unravel_index(np.argmax(lum), lum.shape)
su, sv = (ix + 0.5) / w_, (iy + 0.5) / h_
el_rows = ((np.arange(h_) + 0.5) / h_ - 0.5) * math.pi
sa_rows = (2 * math.pi / w_) * (math.pi / h_) * np.cos(el_rows)
msk = lum > CLAMP
E_sun = ((pix - np.minimum(pix, CLAMP)) * (msk * sa_rows[:, None])[:, :, None]).reshape(-1, 3).sum(0)
del lum
az = 2 * math.pi * (0.5 - su)
el = (sv - 0.5) * math.pi
v_look = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
SUN_DIR = (Matrix.Rotation(-THETA, 3, 'Z') @ v_look).normalized()      # direction towards the sun (world)
del pix
print('sun dir', tuple(round(c, 3) for c in SUN_DIR), 'elev %.2f' % math.degrees(math.asin(SUN_DIR.z)),
      'E_sun', E_sun.round(3), flush=True)

world = bpy.data.worlds.new('world'); scene.world = world
world.use_nodes = True
wt = world.node_tree; wt.nodes.clear()
wtc = wt.nodes.new('ShaderNodeTexCoord')
wmp = wt.nodes.new('ShaderNodeMapping'); wmp.inputs['Rotation'].default_value = (0, 0, THETA)
wt.links.new(wtc.outputs['Generated'], wmp.inputs['Vector'])
env = wt.nodes.new('ShaderNodeTexEnvironment'); env.image = hd; env.interpolation = 'Cubic'
wt.links.new(wmp.outputs['Vector'], env.inputs['Vector'])
clampn = wt.nodes.new('ShaderNodeMix'); clampn.data_type = 'RGBA'; clampn.blend_type = 'DARKEN'
clampn.inputs[0].default_value = 1.0
wt.links.new(env.outputs['Color'], clampn.inputs[6])
clampn.inputs[7].default_value = (CLAMP, CLAMP, CLAMP, 1)
bgn = wt.nodes.new('ShaderNodeBackground'); bgn.inputs['Strength'].default_value = arg('--hdri', 1.0, float)
wt.links.new(clampn.outputs[2], bgn.inputs['Color'])
wo = wt.nodes.new('ShaderNodeOutputWorld'); wt.links.new(bgn.outputs[0], wo.inputs['Surface'])

sun = bpy.data.lights.new('sun', 'SUN')
esum = max(E_sun.max(), 1e-6)
sun.color = tuple(float(c / esum) for c in E_sun)
sun.energy = float(esum) * arg('--sunk', 1.0, float)
sun.angle = math.radians(0.53)
sun_ob = bpy.data.objects.new('sun', sun); link(sun_ob)
sun_ob.rotation_euler = (-SUN_DIR).to_track_quat('-Z', 'Y').to_euler()
# portal in the window opening (guides world sampling into the room)
pl = bpy.data.lights.new('portal', 'AREA')
pl.shape = 'RECTANGLE'; pl.size = WIN_W - 2 * FW; pl.size_y = WIN_TOP - SILL_Z - 0.1
pl.cycles.is_portal = True
pl_ob = bpy.data.objects.new('portal', pl); link(pl_ob)
pl_ob.location = (0, GLASS_Y + 0.05, (SILL_Z + WIN_TOP) / 2)
pl_ob.rotation_euler = Vector((0, -1, 0)).to_track_quat('-Z', 'Y').to_euler()

cool = bpy.data.lights.new('sky_fill', 'AREA')
cool.shape = 'RECTANGLE'; cool.size = WIN_W - 2 * FW; cool.size_y = WIN_TOP - SILL_Z - 0.1
cool.energy = arg('--coolfill', 2.4, float)
cool.color = (0.86, 0.92, 1.0)
cool_ob = bpy.data.objects.new('sky_fill', cool); link(cool_ob)
cool_ob.location = (0, GLASS_Y - 0.06, (SILL_Z + WIN_TOP) / 2 + 0.1)
cool_ob.rotation_euler = Vector((0, -1, -0.35)).normalized().to_track_quat('-Z', 'Y').to_euler()
cool_ob.visible_glossy = False

# ----------------------------------------------------------------------------- camera (reader's eye)
cam_d = bpy.data.cameras.new('cam')
cam_d.lens = arg('--lens', 30.0, float)
cam_d.sensor_fit = 'VERTICAL'
cam_d.sensor_height = 36.0
cam_d.sensor_width = 36.0 * 9 / 16
cam_d.clip_start = 0.02
cam_d.clip_end = 100
cam = bpy.data.objects.new('camera', cam_d); link(cam)
scene.camera = cam
r = scene.render
r.resolution_x, r.resolution_y = 1440, 2560
CAM_H = arg('--camh', 0.37, float)
cam.location = (0.0, arg('--camy', 0.01, float), DESK_Z + CAM_H)
PITCH = math.radians(arg('--pitch', 34.0, float))
YAW = math.radians(arg('--yaw', 0.0, float))
cam.rotation_euler = (math.pi / 2 - PITCH, 0, YAW)
CUT_MM = arg('--cut', 134.0, float)        # page line (mm from top) that should sit at the frame bottom
GUT_U = arg('--gutu', 0.982, float)        # where the gutter should sit horizontally in frame
if arg('--autofit', 1, int):
    for it in range(30):
        bpy.context.view_layer.update()
        pc = world_to_camera_view(scene, cam, page240_world(0.45, CUT_MM))
        pg = world_to_camera_view(scene, cam, page240_world(1.0, 75.0))
        dp = (pc.y - 0.005)
        PITCH -= dp * 0.9
        cam.rotation_euler = (math.pi / 2 - PITCH, 0, YAW)
        cam.location.x += (pg.x - GUT_U) * 0.30
    print('autofit pitch %.2f deg  cam x %.3f  cut v %.3f  gutter u %.3f' % (math.degrees(PITCH), cam.location.x, pc.y, pg.x), flush=True)
cam_d.dof.use_dof = True
cam_d.dof.focus_object = None
cam_d.dof.focus_distance = arg('--focusdist', 0.52, float)
cam_d.dof.aperture_fstop = arg('--fstop', 11.0, float)
cam_d.dof.aperture_blades = 7
cam_d.dof.aperture_rotation = math.radians(12)

# ----------------------------------------------------------------------------- render settings
r.engine = 'CYCLES'
r.resolution_percentage = PCT
if THREADS:
    r.threads_mode = 'FIXED'; r.threads = THREADS
c = scene.cycles
c.device = 'CPU'
c.samples = SAMPLES
c.use_adaptive_sampling = True
c.adaptive_threshold = NOISE_T
c.adaptive_min_samples = max(16, SAMPLES // 8)
c.use_denoising = True
c.denoiser = 'OPENIMAGEDENOISE'
c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.denoising_prefilter = 'ACCURATE'
try:
    c.denoising_quality = 'HIGH'
except Exception:
    pass
c.max_bounces = 12
c.diffuse_bounces = 5
c.glossy_bounces = 6
c.transmission_bounces = 12
c.transparent_max_bounces = 24
c.volume_bounces = 1
c.caustics_reflective = False
c.caustics_refractive = False
c.blur_glossy = 0.5
c.sample_clamp_indirect = 10.0
c.use_light_tree = True
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = arg('--look', 'AgX - Base Contrast', str)
scene.view_settings.exposure = arg('--exposure', 0.75, float)
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.image_settings.color_depth = '16'
r.use_compositing = False
BORDER = arg('--border', None, str)
if BORDER:
    bx = [float(v) for v in BORDER.split(',')]
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = bx

print('scene built in %.1fs' % (time.time() - T0), flush=True)


def _proj_pts(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        M = oe.matrix_world
        for v in me.vertices:
            c = world_to_camera_view(scene, cam, M @ v.co)
            pts.append((c.x * 1440, (1 - c.y) * 2560, c.z))
        oe.to_mesh_clear()
    return np.array(pts)


def _hull(P):
    P = sorted(set(map(tuple, np.round(P, 2))))
    if len(P) < 3:
        return np.array(P)
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])


def _poly_dist(A, B):
    def inside(pt, H):
        s = None
        for i in range(len(H)):
            a, b = H[i], H[(i + 1) % len(H)]
            c = (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0])
            if s is None: s = c > 0
            elif (c > 0) != s: return False
        return True
    if any(inside(p, B) for p in A) or any(inside(p, A) for p in B):
        return -1.0
    def seg_d(p, a, b):
        ab = b - a; t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-9), 0, 1)
        return np.linalg.norm(p - (a + t * ab))
    d = 1e9
    for X, Y in ((A, B), (B, A)):
        for p in X:
            for i in range(len(Y)):
                d = min(d, seg_d(p, Y[i], Y[(i + 1) % len(Y)]))
    return d


if arg('--report', False, bool):
    bpy.context.view_layer.update()
    stack_meshes = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith('vol_')]
    q_meshes = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith('q_')]
    Ps = _proj_pts(stack_meshes); Pq = _proj_pts(q_meshes)
    Hs, Hq = _hull(Ps[:, :2]), _hull(Pq[:, :2])
    print('REPORT stack/Quran pixel gap: %.1f px (negative = overlap)' % _poly_dist(Hs, Hq), flush=True)
    print('REPORT stack bbox px x %.0f..%.0f y %.0f..%.0f ; in-frame fraction of stack hull x>0: %.2f' % (
        Ps[:, 0].min(), Ps[:, 0].max(), Ps[:, 1].min(), Ps[:, 1].max(), float(np.mean(Ps[:, 0] > 0))), flush=True)
    Pc = _proj_pts([curtain])
    qy0, qy1, qx1 = Pq[:, 1].min(), Pq[:, 1].max(), Pq[:, 0].max()
    band = (Pc[:, 1] >= qy0 - 20) & (Pc[:, 1] <= qy1 + 20)
    print('REPORT curtain-Quran image gap: %.1f px (curtain leftmost x %.0f vs Quran right edge x %.0f)' % (
        Pc[band, 0].min() - qx1, Pc[band, 0].min(), qx1), flush=True)
    cv = np.array([curtain.matrix_world @ v.co for v in curtain.data.vertices])
    gc = tea_g.matrix_world.translation
    sel = (cv[:, 2] < DESK_Z + 0.11)
    dxy = np.hypot(cv[sel, 0] - gc.x, cv[sel, 1] - gc.y) - 0.0268
    print('REPORT curtain-to-tea-glass min clearance (below glass rim height): %.1f mm' % (dxy.min() * 1000), flush=True)
    vis = (Pc[:, 0] >= 0) & (Pc[:, 0] <= 1440) & (Pc[:, 1] >= 0) & (Pc[:, 1] <= 2560)
    print('REPORT curtain camera depth (m, along view axis) visible part: min %.3f median %.3f max %.3f' % (
        Pc[vis, 2].min(), np.median(Pc[vis, 2]), Pc[vis, 2].max()), flush=True)
    rim_c = tea_g.matrix_world @ Vector((0, 0, 0.0993))
    rim = [world_to_camera_view(scene, cam, rim_c + Vector((0.0265 * math.cos(t), 0.0265 * math.sin(t), 0)))
           for t in np.linspace(0, 2 * math.pi, 72)]
    xs = [c.x * 1440 for c in rim]; ys = [(1 - c.y) * 2560 for c in rim]
    print('REPORT tea glass rim bbox px: x %.0f..%.0f  y %.0f..%.0f (frame 1440x2560, origin top-left)' % (
        min(xs), max(xs), min(ys), max(ys)), flush=True)
    Pt = _proj_pts([tea_g, saucer])
    print('REPORT tea glass+saucer bbox px: x %.0f..%.0f  y %.0f..%.0f' % (Pt[:, 0].min(), Pt[:, 0].max(), Pt[:, 1].min(), Pt[:, 1].max()), flush=True)
if arg('--save-blend', False, bool):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'nook_scene.blend'))

render_objs = [o for o in scene.objects if o.type == 'MESH']
G_STACK = [o for o in render_objs if o.name.startswith('vol_')]
G_TEA = [tea_g, tea_l, saucer]
G_BOOK = [o for o in render_objs if o.name.startswith('ob_')]
G_CURT = [curtain]
NEAR = G_STACK + G_TEA + G_BOOK
PLATE = [o for o in render_objs if o not in NEAR and o not in G_CURT]
vl = scene.view_layers[0]
CM0 = (scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure)


def do_render(path, label):
    t1 = time.time()
    r.filepath = os.path.join(HERE, path)
    bpy.ops.render.render(write_still=True)
    print('%s render %.1fs -> %s' % (label, time.time() - t1, r.filepath), flush=True)


def cam_only(visible):
    vs = None if visible is None else set(visible)
    for o in render_objs:
        o.visible_camera = vs is None or o in vs


def colour_pass(path, label, visible, samples, transparent=False, glass=False):
    cam_only(visible)
    r.film_transparent = transparent
    c.film_transparent_glass = glass
    c.film_transparent_roughness = 0.1
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    r.image_settings.color_depth = '16'
    c.samples = samples; c.use_adaptive_sampling = True; c.use_denoising = True
    do_render(path, label)
    cam_only(None)
    r.film_transparent = False; c.film_transparent_glass = False
    r.image_settings.color_mode = 'RGB'


DEPTH_RANGE = {}
DEPTH_JSON = os.path.join(HERE, 'nook_depth_range.json')


def depth_pass(tag, visible, out_png, alpha_thr=0.5):
    """Linear camera depth, white = near; normalised with the full-scene range (computed by tag 'full')."""
    cam_only(visible)
    dof0 = cam_d.dof.use_dof; cam_d.dof.use_dof = False
    s0, a0, d0 = c.samples, c.use_adaptive_sampling, c.use_denoising
    c.samples = 16; c.use_adaptive_sampling = False; c.use_denoising = False
    vl.use_pass_z = True
    vl.pass_alpha_threshold = alpha_thr
    scene.use_nodes = True
    nt = scene.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); comp = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs['Depth'], comp.inputs['Image'])
    r.use_compositing = True
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.image_settings.color_mode = 'RGB'
    exr = os.path.join(TEXN, 'depth_%s.exr' % tag)
    r.filepath = exr
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(exr, check_existing=False)
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, 0][::-1]
    bpy.data.images.remove(im)
    valid = np.isfinite(px) & (px < 50)
    if tag == 'full' or not DEPTH_RANGE:
        room = px[valid]
        DEPTH_RANGE['near'], DEPTH_RANGE['far'] = float(np.percentile(room, 0.02)), float(room.max())
        json.dump({'mapping': 'linear camera depth, white = near; outside view (beyond the glass) = 0; '
                              'all nook_*depth.png files share this range',
                   'near_m': DEPTH_RANGE['near'], 'far_m': DEPTH_RANGE['far']}, open(DEPTH_JSON, 'w'), indent=1)
    near, far = DEPTH_RANGE['near'], DEPTH_RANGE['far']
    d = np.clip((far - px) / (far - near), 0, 1)
    d[~valid] = 0.0
    npy = os.path.join(TEXN, 'depth_%s.npy' % tag)
    np.save(npy, d.astype(np.float32))
    subprocess.run(['python3', os.path.join(HERE, 'post_nook.py'), 'depthnpy', npy, os.path.join(HERE, out_png)], check=True)
    print('DEPTH %s (%s) %.1fs near %.3f far %.3f' % (tag, out_png, time.time() - t1, near, far), flush=True)
    r.use_compositing = False
    r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'
    cam_d.dof.use_dof = dof0
    c.samples, c.use_adaptive_sampling, c.use_denoising = s0, a0, d0
    vl.pass_alpha_threshold = 0.5
    cam_only(None)


def emis(name, col_, strength=1.0):
    m = bpy.data.materials.new(name); t = NT(m)
    o = t.n('ShaderNodeOutputMaterial'); e = t.n('ShaderNodeEmission')
    e.inputs['Color'].default_value = col_; e.inputs['Strength'].default_value = strength
    t.l(e.outputs[0], o.inputs['Surface']); return m


def flat_pass(path, label, assign, visible, patch=None):
    """Emission-only matte pass (no lighting, world black). assign: {obj: material}."""
    saved = {o.name: [sl.material for sl in o.material_slots] for o in render_objs}
    for o, m in assign.items():
        for sl in o.material_slots:
            sl.material = m
    if patch:
        patch()
    cam_only(visible)
    ws = bgn.inputs['Strength'].default_value; bgn.inputs['Strength'].default_value = 0.0
    s0 = c.samples; c.samples = 32; c.use_denoising = False; c.use_adaptive_sampling = False
    scene.view_settings.view_transform = 'Standard'; scene.view_settings.look = 'None'; scene.view_settings.exposure = 0
    r.image_settings.color_depth = '8'
    do_render(path, label)
    for o in render_objs:
        for sl, m in zip(o.material_slots, saved[o.name]):
            sl.material = m
    bgn.inputs['Strength'].default_value = ws
    c.samples = s0; c.use_denoising = True; c.use_adaptive_sampling = True
    scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure = CM0
    r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGB'
    cam_only(None)


SAMP_OBJ = arg('--obj_samples', 96, int)
SAMP_CURT = arg('--curtain_samples', 96, int)
if 'beauty' in PASSES:
    colour_pass(OUT, 'BEAUTY', None, SAMPLES)
if 'plate' in PASSES:
    colour_pass('nook_plate_16.png', 'PLATE', PLATE, SAMPLES)
if 'obj_stack' in PASSES:
    # weak cool bounce from the room behind the reader (skylight off the back wall), linked to the stack only
    SF = arg('--stackfill', 0.0, float)
    if SF > 0:
        sfl = bpy.data.lights.new('stack_bounce', 'AREA'); sfl.shape = 'RECTANGLE'; sfl.size = 0.9; sfl.size_y = 0.6
        sfl.energy = SF; sfl.color = (0.82, 0.90, 1.0)
        sfo = bpy.data.objects.new('stack_bounce', sfl); link(sfo)
        sfo.location = (-0.25, -0.55, DESK_Z + 0.45)
        sfo.rotation_euler = (Vector((-0.15, 0.42, DESK_Z + 0.06)) - sfo.location).to_track_quat('-Z', 'Y').to_euler()
        sfo.visible_glossy = False
        rc = bpy.data.collections.new('stack_bounce_recv')
        for o in G_STACK:
            rc.objects.link(o)
        sfo.light_linking.receiver_collection = rc
    colour_pass('nook_obj_stack.png', 'OBJ_STACK', G_STACK, SAMP_OBJ, transparent=True)
if 'obj_tea' in PASSES:
    # transmission rays must reach the empty film background for Transparent Glass to give partial alpha,
    # so the (camera-hidden) room is also hidden from transmission rays for this pass only
    _others = [o for o in render_objs if o not in G_TEA]
    for o in _others:
        o.visible_transmission = False
    colour_pass('nook_obj_tea.png', 'OBJ_TEA', G_TEA, max(SAMP_OBJ, 128), transparent=True, glass=True)
    for o in _others:
        o.visible_transmission = True
if 'obj_book' in PASSES:
    colour_pass('nook_obj_book.png', 'OBJ_BOOK', G_BOOK, SAMP_OBJ, transparent=True)
if 'curtain' in PASSES:
    colour_pass('nook_curtain.png', 'CURTAIN', G_CURT, SAMP_CURT, transparent=True)
if 'nocurtain' in PASSES:
    colour_pass('nook_nocurtain_16.png', 'NOCURTAIN', [o for o in render_objs if o not in G_CURT], SAMPLES)
if 'view' in PASSES:
    colour_pass('nook_view.png', 'VIEW', [], 32)
if 'depth' in PASSES:
    depth_pass('full', [o for o in render_objs if o is not glass and o not in G_CURT], 'nook_depth.png')
    depth_pass('plate', [o for o in PLATE if o is not glass], 'nook_plate_depth.png')
    depth_pass('stack', G_STACK, 'nook_obj_stack_depth.png')
    depth_pass('tea', G_TEA, 'nook_obj_tea_depth.png')
    depth_pass('book', G_BOOK, 'nook_obj_book_depth.png')
    depth_pass('curtain', G_CURT, 'nook_curtain_depth.png', alpha_thr=0.02)
if 'masks' in PASSES:
    blk, red, grn, blu = emis('m_k', (0, 0, 0, 1)), emis('m_r', (1, 0, 0, 1)), emis('m_g', (0, 1, 0, 1)), emis('m_b', (0, 0, 1, 1))
    asg = {}
    for o in render_objs:
        asg[o] = red if o is glass else (grn if o.name.startswith('q_') else blk)
    def _pages_blue():
        for o in G_BOOK:
            if o.name.startswith('ob_pages_'):
                o.material_slots[0].material = blu
    flat_pass('nook_masks.png', 'MASKS', asg, [o for o in render_objs if o not in G_CURT], patch=_pages_blue)
if 'front' in PASSES:
    mf = bpy.data.materials.new('m_front_glass'); t = NT(mf)
    o_ = t.n('ShaderNodeOutputMaterial'); e = t.n('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.0
    tr = t.n('ShaderNodeBsdfTransparent'); mx = t.n('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.2
    t.l(tr.outputs[0], mx.inputs[1]); t.l(e.outputs[0], mx.inputs[2]); t.l(mx.outputs[0], o_.inputs['Surface'])
    wht = emis('m_front_w', (1, 1, 1, 1))
    r.image_settings.color_mode = 'BW'
    flat_pass('nook_front.png', 'FRONT', {tea_g: mf, tea_l: wht, saucer: wht}, G_TEA)
print('TOTAL %.1fs' % (time.time() - T0), flush=True)
