# figur.py — fenerli yolcu (sade, erkek, yandan, sağa yürür) ve kuş, kafes gibi ortak parçalar
import math, numpy as np, skia
from motor import Layer, P, circle, oval, rect, union, op, xform, stroke_path, hexc

MAN_T = '#17131B'        # koyu kâğıt (birkaç kat üst üste)
SLEEVE_T = '#141018'
LANTERN_FRAME = '#1E1A1C'

def _L(name, x0, y0, x1, y1, s, res, depth, z, leak=0.55, leak_col='#FFD9A0', edge=0.35):
    return Layer(name, (x0 * s, y0 * s, x1 * s, y1 * s), res=res, depth=depth, edge=edge, leak=leak, leak_r=9,
                 leak_col=leak_col, tex_amp=0.05, fib_amp=0.03, z=z)

def _sc(pts, s, ox=0, oy=0): return [(x * s + ox, y * s + oy) for x, y in pts]

class Yolcu:
    """Yerel koordinat: ayaklar arası orta (0,0), yukarı negatif y. Boy ~430*s.
    Düğümler: kok (konum), arka_kol, arka_bacak, on_bacak, govde, on_kol, fener.
    Tasarım koordinatına kok.anim ile yerleştirilir."""
    def __init__(self, name, s=1.0, res=1.4, depth=1.0, z=50, leak=0.55, leak_col='#FFD9A0', fener=True,
                 yuk=False):
        self.s = s; self.name = name
        self.parts = []
        # kök: görünmez taşıyıcı (boş katman)
        root = Layer(name + '_kok', (0, 0, 2, 2), res=1.0, depth=depth, z=z)
        root.finalize(levels=1); root.alpha_fn = lambda t: 0.0
        self.root = root
        L = lambda n, box, zz: _L(name + n, *box, s=s, res=res, depth=depth, z=z + zz, leak=leak, leak_col=leak_col)
        # arka bacak (gövdenin arkasında)
        def leg(n, zz, tone):
            l = L(n, (-30, -230, 60, 8), zz)
            shin = P(_sc([(-9, -225), (9, -225), (10, -60), (9, -14), (-8, -14), (-10, -60)], s), smooth=False)
            foot = P(_sc([(-11, -20), (6, -22), (26, -14), (34, -6), (33, 1), (-11, 1), (-13, -8)], s))
            l.paper(union(shin, foot), tone)
            l.pivot = (0, -215 * s)
            return l
        self.arka_bacak = leg('_abacak', 1, '#211C26')
        self.on_bacak = leg('_obacak', 2, MAN_T)
        # arka kol
        ak = L('_akol', (-40, -372, 40, -190), 0)
        ak.paper(P(_sc([(-12, -362), (14, -362), (16, -300), (18, -236), (12, -214), (-6, -212), (-14, -236), (-16, -300)], s)), '#1F1A24')
        ak.paper(circle(4 * s, -207 * s, 10 * s), '#1F1A24')
        ak.pivot = (0, -352 * s)
        self.arka_kol = ak
        # gövde: baş, takke, sakal, cübbe
        g = L('_govde', (-70, -440, 80, -80), 3)
        head = circle(6 * s, -396 * s, 26 * s)
        nose = P(_sc([(26, -404), (35, -392), (27, -386)], s))
        beard = P(_sc([(-4, -384), (12, -376), (30, -384), (31, -370), (22, -354), (6, -352), (-6, -364)], s))
        cap = P(_sc([(-20, -404), (-18, -418), (-6, -426), (10, -427), (24, -420), (30, -408), (28, -402), (-20, -400)], s))
        neck = rect(-6 * s, -376 * s, 16 * s, -352 * s)
        robe = P(_sc([(-30, -362), (0, -368), (30, -364), (42, -336), (44, -290), (48, -230), (56, -160), (64, -100),
                      (40, -94), (6, -92), (-30, -94), (-52, -98), (-44, -160), (-38, -230), (-36, -300), (-36, -340)], s))
        g.paper(union(head, nose, beard, neck, robe), MAN_T)
        g.paper(cap, '#3A2E2A', mode='mul')
        # cübbe kıvrım yarıkları (ışık sızan ince kesikler)
        for pts in ([(8, -320), (12, -250), (18, -170), (26, -112)], [(-14, -300), (-18, -220), (-24, -130)]):
            g.hole(stroke_path(P(_sc(pts, s), closed=False), 2.2 * s), strength=0.55, color='#FFC98A')
        # kuşak
        g.paper(P(_sc([(-36, -262), (44, -262), (45, -248), (-37, -248)], s), smooth=False), '#4A3A30', mode='mul')
        g.pivot = (0, -100 * s)
        self.govde = g
        # ön kol (fener tutan): omuzdan dirseğe, öne bükük
        ok = L('_okol', (-30, -380, 120, -200), 6)
        arm = P(_sc([(-6, -364), (18, -364), (30, -330), (34, -296), (46, -262), (70, -246), (76, -236), (70, -226),
                     (40, -232), (20, -256), (6, -300), (-8, -336)], s))
        hand = circle(74 * s, -236 * s, 10 * s)
        ok.paper(union(arm, hand), SLEEVE_T)
        ok.pivot = (6 * s, -352 * s)
        self.on_kol = ok
        self.el = (74 * s, -236 * s)
        self.fener = None
        if fener:
            f = Layer(name + '_fener', (40 * s, -232 * s, 112 * s, -110 * s), res=res * 1.3, depth=depth, z=z + 7,
                      edge=0.4, leak=0.9, leak_r=10, leak_col='#FFC47A', tex_amp=0.04, fib_amp=0.02)
            cx = 74 * s
            # halka ve kulp
            f.paper(stroke_path(P([(cx - 7 * s, -214 * s), (cx, -230 * s), (cx + 7 * s, -214 * s)], closed=False, smooth=True), 2.4 * s), LANTERN_FRAME)
            # kubbe kapak
            f.paper(P([(cx - 22 * s, -196 * s), (cx - 16 * s, -206 * s), (cx, -214 * s), (cx + 16 * s, -206 * s), (cx + 22 * s, -196 * s)]), LANTERN_FRAME)
            f.paper(rect(cx - 25 * s, -198 * s, cx + 25 * s, -191 * s, 2 * s), LANTERN_FRAME)
            # gövde çerçevesi
            body = rect(cx - 21 * s, -191 * s, cx + 21 * s, -134 * s, 3 * s)
            f.paper(body, LANTERN_FRAME)
            # camlar (ışık geçiren)
            for i, (a, b) in enumerate(((-18, -8), (-5, 5), (8, 18))):
                pane = rect(cx + a * s, -186 * s, cx + b * s, -140 * s, 1.2 * s)
                f.hole(pane, strength=1.55 if i == 1 else 1.3, color='#FFD58A')
            # taban
            f.paper(P([(cx - 25 * s, -134 * s), (cx + 25 * s, -134 * s), (cx + 18 * s, -124 * s), (cx - 18 * s, -124 * s)], smooth=False), LANTERN_FRAME)
            f.pivot = (cx, -214 * s)
            self.fener = f
        self.yuk = None
        if yuk:   # sırtta yük (çarşı kalabalığı için)
            y = L('_yuk', (-90, -430, 10, -280), 4)
            y.paper(oval(-42 * s, -352 * s, 40 * s, 52 * s, -12), '#3A3038')
            y.paper(stroke_path(P(_sc([(-70, -330), (-40, -300), (-10, -330)], s), closed=False), 3 * s), '#2A2228', mode='over')
            self.yuk = y
        for n in (self.arka_kol, self.arka_bacak, self.on_bacak, self.govde, self.yuk, self.on_kol, self.fener):
            if n is not None:
                n.parent = root; self.parts.append(n)
        self.raise_fn = lambda t: 0.0
        self.walk = None       # (P adım periyodu, L adım uzunluğu) ya da None (durur)
        self.phase0 = 0.0
        self.speed_fn = lambda t: 0.0

    def finalize(self):
        for p in self.parts: p.finalize(levels=2)
        return self

    def layers(self): return [self.root] + self.parts

    def setup(self, pos_fn, period=0.62, step=None, raise_fn=None, phase0=0.0, walking_fn=None):
        """pos_fn(t)->(x,y) ayak orta noktası tasarım koordinatı. step: adım uzunluğu (yoksa hızdan)."""
        s = self.s; self.phase0 = phase0
        R = 215 * s
        walking_fn = walking_fn or (lambda t: 1.0)
        raise_fn = raise_fn or (lambda t: 0.0)
        def phase(t): return (t / period + phase0) % 1.0
        def foot(ph, amp):   # ayak göreli x ve kalkış (stance: 0..0.5 geri, swing: 0.5..1 ileri)
            if ph < 0.5:
                u = ph / 0.5; x = amp / 2 - amp * u; lift = 0.0
            else:
                u = (ph - 0.5) / 0.5; e = u * u * (3 - 2 * u); x = -amp / 2 + amp * e; lift = math.sin(math.pi * u)
            return x, lift
        def amp_at(t):
            if step is not None: return step * s * walking_fn(t)
            return 0.0
        self.root.anim = lambda t: {'tx': pos_fn(t)[0], 'ty': pos_fn(t)[1] + 0.0}
        def leg_anim(off):
            def f(t):
                a = amp_at(t); ph = (phase(t) + off) % 1.0
                x, lift = foot(ph, a)
                ang = math.degrees(math.asin(max(-0.9, min(0.9, x / R))))
                return {'rot': -ang * 1.0, 'ty': -lift * 7 * s * walking_fn(t), 'pivot': (0, -215 * s)}
            return f
        self.on_bacak.anim = leg_anim(0.0)
        self.arka_bacak.anim = leg_anim(0.5)
        def bob(t):
            ph = phase(t)
            return -abs(math.sin(2 * math.pi * ph)) * 4.5 * s * walking_fn(t)
        self.govde.anim = lambda t: {'ty': bob(t), 'rot': 0.8 * math.sin(2 * math.pi * phase(t)) * walking_fn(t), 'pivot': (0, -100 * s)}
        self.arka_kol.anim = lambda t: {'ty': bob(t), 'rot': 9 * math.sin(2 * math.pi * phase(t)) * walking_fn(t), 'pivot': (0, -352 * s)}
        if self.yuk is not None:
            self.yuk.anim = lambda t: {'ty': bob(t) * 1.2, 'rot': 1.2 * math.sin(2 * math.pi * phase(t) + 0.6) * walking_fn(t), 'pivot': (-40 * s, -400 * s)}
        def arm(t):
            r = raise_fn(t)
            return {'ty': bob(t), 'rot': -38 * r + 2.0 * math.sin(2 * math.pi * phase(t) + 1.2) * walking_fn(t), 'pivot': (6 * s, -352 * s)}
        self.on_kol.anim = arm
        if self.fener is not None:
            def lan(t):
                a = arm(t)
                # el noktasının kol dönüşüyle yeri: fener kolun çocuğu değil, el noktasına bağlanır (dik asılı kalır)
                rot = math.radians(a['rot']); px, py = 6 * s, -352 * s
                hx, hy = self.el[0], self.el[1] + 8 * s
                dx, dy = hx - px, hy - py
                nx = px + dx * math.cos(rot) - dy * math.sin(rot); ny = py + dx * math.sin(rot) + dy * math.cos(rot) + a['ty']
                sw = 5.0 * math.sin(2 * math.pi * phase(t) - 0.7) * walking_fn(t) + 3.0 * math.sin(t * 2.1)
                return {'tx': nx - hx, 'ty': ny - hy, 'rot': sw, 'pivot': (74 * s, -214 * s)}
            self.fener.anim = lan
        return self

    def lantern_world(self, t):
        """Fener camının tasarım koordinatı (BL ışığı için)."""
        from motor import M_world
        M = M_world(self.fener, t)
        v = M @ np.array([74 * self.s, -163 * self.s, 1.0])
        return v[0], v[1]


class YolcuArka:
    """Arkadan görünen fenerli yolcu (uzaklaşarak yürür). Yerel: ayak ortası (0,0), boy ~430*s.
    pos_fn(t) -> (x, y, olcek)."""
    def __init__(self, name, s=1.0, res=1.4, depth=1.0, z=50, leak=0.6, leak_col='#FFD9A0'):
        self.s = s; self.name = name; self.parts = []
        root = Layer(name + '_kok', (0, 0, 2, 2), res=1.0, depth=depth, z=z)
        root.finalize(levels=1); root.alpha_fn = lambda t: 0.0
        self.root = root
        L = lambda n, box, zz, lk=leak: _L(name + n, *box, s=s, res=res, depth=depth, z=z + zz, leak=lk, leak_col=leak_col)
        def leg(n, x, zz, tone):
            l = L(n, (x - 22, -200, x + 22, 6), zz)
            shin = P(_sc([(x - 9, -190), (x + 9, -190), (x + 10, -40), (x + 9, -12), (x - 9, -12), (x - 10, -40)], s), smooth=False)
            heel = P(_sc([(x - 11, -16), (x + 11, -16), (x + 12, -4), (x + 8, 2), (x - 8, 2), (x - 12, -4)], s))
            l.paper(union(shin, heel), tone); l.pivot = (x * s, -190 * s)
            return l
        self.sol_bacak = leg('_sbacak', -16, 1, '#221D27')
        self.sag_bacak = leg('_rbacak', 16, 1, '#221D27')
        g = L('_govde', (-70, -440, 70, -80), 3)
        head = oval(0, -398 * s, 24 * s, 27 * s)
        neck = rect(-9 * s, -378 * s, 9 * s, -350 * s)
        robe = P(_sc([(-40, -366), (0, -372), (40, -366), (50, -350), (49, -320), (44, -280), (42, -240), (48, -170),
                      (56, -96), (30, -91), (0, -90), (-30, -91), (-56, -96), (-48, -170), (-42, -240), (-44, -280),
                      (-49, -320), (-50, -350)], s))
        g.paper(union(head, neck, robe), MAN_T)
        cap = P(_sc([(-24, -404), (-22, -418), (-10, -427), (10, -427), (22, -418), (24, -404), (0, -400)], s))
        g.paper(cap, '#3A2E2A', mode='mul')
        g.paper(P(_sc([(-43, -262), (43, -262), (44, -247), (-44, -247)], s), smooth=False), '#4A3A30', mode='mul')
        for pts in ([(0, -340), (2, -270), (0, -180), (-2, -110)], [(-24, -230), (-30, -160), (-36, -104)], [(24, -230), (30, -160), (36, -104)]):
            g.hole(stroke_path(P(_sc(pts, s), closed=False), 2.0 * s), strength=0.5, color='#FFC98A')
        g.pivot = (0, -95 * s)
        self.govde = g
        sk = L('_skol', (-70, -370, -20, -196), 4)
        sk.paper(P(_sc([(-48, -360), (-36, -356), (-36, -300), (-38, -240), (-40, -214), (-52, -212), (-56, -240), (-56, -300)], s)), SLEEVE_T)
        sk.paper(oval(-46 * s, -206 * s, 9 * s, 11 * s), SLEEVE_T)
        sk.pivot = (-44 * s, -352 * s)
        self.sol_kol = sk
        rk = L('_rkol', (20, -372, 90, -200), 5)
        rk.paper(P(_sc([(36, -358), (48, -360), (58, -320), (66, -270), (74, -240), (66, -226), (56, -236), (46, -280), (36, -320)], s)), SLEEVE_T)
        rk.paper(circle(70 * s, -228 * s, 9.5 * s), SLEEVE_T)
        rk.pivot = (44 * s, -352 * s)
        self.sag_kol = rk
        self.el = (70 * s, -228 * s)
        f = Layer(name + '_fener', (36 * s, -226 * s, 104 * s, -110 * s), res=res * 1.3, depth=depth, z=z + 6,
                  edge=0.4, leak=0.9, leak_r=10, leak_col='#FFC47A', tex_amp=0.04, fib_amp=0.02)
        cx = 70 * s; top = -208
        f.paper(stroke_path(P([(cx - 7 * s, (top + 6) * s), (cx, (top - 10) * s), (cx + 7 * s, (top + 6) * s)], closed=False), 2.4 * s), LANTERN_FRAME)
        f.paper(P([(cx - 22 * s, (top + 18) * s), (cx - 16 * s, (top + 8) * s), (cx, top * s), (cx + 16 * s, (top + 8) * s), (cx + 22 * s, (top + 18) * s)]), LANTERN_FRAME)
        f.paper(rect(cx - 25 * s, (top + 16) * s, cx + 25 * s, (top + 23) * s, 2 * s), LANTERN_FRAME)
        f.paper(rect(cx - 21 * s, (top + 23) * s, cx + 21 * s, (top + 80) * s, 3 * s), LANTERN_FRAME)
        for i, (a, b) in enumerate(((-18, -8), (-5, 5), (8, 18))):
            f.hole(rect(cx + a * s, (top + 28) * s, cx + b * s, (top + 74) * s, 1.2 * s), strength=1.55 if i == 1 else 1.3, color='#FFD58A')
        f.paper(P([(cx - 25 * s, (top + 80) * s), (cx + 25 * s, (top + 80) * s), (cx + 18 * s, (top + 90) * s), (cx - 18 * s, (top + 90) * s)], smooth=False), LANTERN_FRAME)
        f.pivot = (cx, top * s)
        self.fener = f; self.fener_top = top
        for n in (self.sol_bacak, self.sag_bacak, self.sol_kol, self.govde, self.sag_kol, self.fener):
            n.parent = root; self.parts.append(n)

    def finalize(self):
        for p in self.parts: p.finalize(levels=3)
        return self

    def layers(self): return [self.root] + self.parts

    def setup(self, pos_fn, period=0.64, raise_fn=None, walking_fn=None):
        s = self.s
        walking_fn = walking_fn or (lambda t: 1.0); raise_fn = raise_fn or (lambda t: 0.0)
        ph = lambda t: (t / period) % 1.0
        def root(t):
            x, y, sc = pos_fn(t)
            return {'tx': x, 'ty': y, 's': sc, 'pivot': (0.0, 0.0)}
        self.root.anim = root
        def legf(off, x):
            def f(t):
                p = (ph(t) + off) % 1.0; w = walking_fn(t)
                lift = math.sin(math.pi * (p - 0.5) / 0.5) if p >= 0.5 else 0.0
                return {'ty': -lift * 9 * s * w, 'sy': 1.0 - 0.06 * lift * w, 'pivot': (x * s, -190 * s)}
            return f
        self.sol_bacak.anim = legf(0.0, -16); self.sag_bacak.anim = legf(0.5, 16)
        sway = lambda t: math.sin(2 * math.pi * ph(t)) * walking_fn(t)
        bob = lambda t: -abs(math.sin(2 * math.pi * ph(t))) * 3.5 * s * walking_fn(t)
        self.govde.anim = lambda t: {'tx': 2.5 * s * sway(t), 'ty': bob(t), 'rot': 1.1 * sway(t), 'pivot': (0, -95 * s)}
        self.sol_kol.anim = lambda t: {'tx': 2.5 * s * sway(t), 'ty': bob(t), 'rot': 1.5 * sway(t) + 1.0, 'pivot': (-44 * s, -352 * s)}
        def rk(t):
            r = raise_fn(t)
            return {'tx': 2.5 * s * sway(t), 'ty': bob(t), 'rot': -52 * r + 1.0 * sway(t), 'pivot': (44 * s, -352 * s)}
        self.sag_kol.anim = rk
        def lan(t):
            a = rk(t); rot = math.radians(a['rot']); px, py = 44 * s, -352 * s
            hx, hy = 70 * s, self.fener_top * s
            dx, dy = hx - px, hy - py
            nx = px + dx * math.cos(rot) - dy * math.sin(rot) + a['tx']
            ny = py + dx * math.sin(rot) + dy * math.cos(rot) + a['ty']
            sw = 4.0 * math.sin(2 * math.pi * ph(t) - 0.8) * walking_fn(t) + 2.0 * math.sin(t * 1.9)
            return {'tx': nx - hx, 'ty': ny - hy, 'rot': sw, 'pivot': (hx, hy)}
        self.fener.anim = lan
        return self

    def lantern_world(self, t):
        from motor import M_world
        M = M_world(self.fener, t)
        v = M @ np.array([70 * self.s, (self.fener_top + 50) * self.s, 1.0])
        return v[0], v[1]
