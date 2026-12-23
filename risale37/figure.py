# Sade erkek figür (profil, sağa bakar): eklem noktalarından dönen parçalar
import math, numpy as np, cv2
from lib import *
from engine import Node

def _sheet(w, h): return Sheet(w, h)

# ---- KANONİK ÖLÇÜLER (2. tur, D denetimi): bütün planlar aynı kişi — yerel kopyalar bunlara uyar.
# Üst kol 62 birim (omuz pivotu → dirsek), ön kol bileğe 50; el yarıya kadar yenin İÇİNDE (el, yenin arkasında çizilir).
# Ayakta: parmak ucu yerden boyun ~%38'i (uyluk ortası), dirsek ~%56, kuşak gövdede y 118–135.5 (boyun ~%54'ü).
# Sakal: elmacık altından başlar (yanak açık), favori kulağın önünde; renk hair→wood %30; ince bıyık ve ağız boşluğu.
# Yen: bileğe doğru hafifçe açılır, dirsekte iç kıvrım, ağızda koyu kıvrım. Gövde: çok hafif S (göğüs önde, bel içeride).
UARM_L, FARM_L = 62.0, 50.0
SHOULDER = (84, 52)          # gövde yerel koordinatında omuz pivotu
ELBOW = (30, 14 + UARM_L)    # üst kol yerelinde dirsek (ön kol pivotu)
WRIST = (31, 10 + FARM_L)    # ön kol yerelinde el çapası

SOLE_OFF = {'near': (6.0, 0.0), 'far': (-1.0, -6.5)}      # sitbody yerelinde ayakların kayması
def sole_poly(side='near'):
    """diz çökmüş oturuşta arkadaki çıplak ayak (sitbody yereli, birim): yere yatık ayak, parmaklar solda"""
    dx, dy = SOLE_OFF[side]
    p = path([((60, 268), (52, 262.5), (41, 264.5), (28, 271.5)), ((28, 271.5), (20, 274), (10, 275), (6, 280)),
              ((6, 280), (3.5, 284.5), (5, 290), (12, 291)), ((12, 291), (25, 292), (38, 290.5), (48, 281)), ((48, 281), (60, 268))])
    return [(x + dx, y + dy) for x, y in p]

def nape_poly():
    """takkenin altındaki kısa ense saçı (baş yereli, birim)"""
    return path([((24, 50), (32, 47), (42, 46), (52, 47)), ((52, 47), (50, 56), (47, 62), (46, 72)), ((46, 72), (46, 82), (44, 92), (38, 98)),
                 ((38, 98), (28, 88), (22, 70), (24, 50))])

def sit_poly():
    """diz çökmüş oturuşta cübbenin dış hattı (sitbody yereli, birim)"""
    return path([((60, 18), (84, 10), (104, 12), (116, 24)),
                ((116, 24), (127, 44), (132, 70), (129.5, 96)),
                ((129.5, 96), (127, 120), (126, 140), (128, 160)),
                ((128, 160), (150, 186), (200, 200), (232, 222)),   # kucak -> diz
                ((232, 222), (250, 236), (252, 262), (236, 272)),   # diz önü
                ((236, 272), (180, 286), (90, 288), (40, 278)),     # oturak alt
                ((40, 278), (26, 262), (34, 220), (42, 180)),
                ((42, 180), (46, 140), (44, 104), (44, 104)), ((44, 104), (40, 80), (44, 42), (60, 18))])

def _mix(a, b, k):
    a = C[a] if isinstance(a, str) else a; b = C[b] if isinstance(b, str) else b
    return a * (1 - k) + b * k

def _K(f, k):
    return lambda d, s: f(d, s * k)

def _rim(arr, color, width=3.0, dens=0.75, seed=7, dirx=1.0, diry=-0.45):
    """sağ üstten gelen ışığın kenar parlaması (taneli, kontursuz)"""
    A = arr[..., 3]; h, w = A.shape
    M = np.float32([[1, 0, -dirx * width], [0, 1, -diry * width]])
    band = np.clip(A - cv2.warpAffine(A, M, (w, h), borderValue=0), 0, 1)
    band = cv2.GaussianBlur(band, (0, 0), 0.6)
    m = (noise_raw(h, w, seed % 4, seed) < band * dens) & (A > 0.5)
    out = arr.copy(); out[m, :3] = C[color] if isinstance(color, str) else color
    return out

def build_parts(k=1.0, rim=None):
    """Kanonik figür parçaları. k: çözünürlük çarpanı (çapalar k ile ölçeklenir; Node scale=s/k verilir).
    rim: None (kenar ışığı yok) ya da (ten_kenar_rengi, kumaş_kenar_rengi) — sahnenin ışığına göre."""
    P_ = {}
    def sheet(w, h): return Sheet(int(w * k), int(h * k))
    def done(s, which, wd, dens, seed):
        if rim is None: return s.img()
        c = rim[0] if which == 'skin' else rim[1]
        return rgba_img(_rim(s.a, c, width=wd * k, dens=dens, seed=seed))
    # --- baş: yerel 120x132, boyun pivotu (58,116)
    s = sheet(120, 132)
    s.shape(_K(ellipse(60, 66, 34, 38), k), 'skin', sh='skin2', hi='peach', seed=3, tk=dict(r=14 * k))
    s.shape(_K(poly([(90, 60), (99, 74), (91, 78)]), k), 'skin', tone=None, sh='skin2', seed=4)
    bp = path([((56, 49), (59, 48), (62, 48), (64.5, 49)), ((64.5, 49), (64, 58), (64.5, 66), (66.5, 73)),
               ((66.5, 73), (70, 80), (76, 85), (82, 87.5)), ((82, 87.5), (86, 89.5), (91, 89.5), (94.5, 91)),
               ((94.5, 91), (97.5, 97), (96.5, 105), (89.5, 111)), ((89.5, 111), (81, 116.5), (68, 116.5), (58, 111.5)),
               ((58, 111.5), (50, 105), (46, 93), (47, 82)), ((47, 82), (49, 74), (53, 62), (56, 49))])
    hh_, ww_ = s.h, s.w
    BA = mask_from(_K(poly(bp), k), hh_, ww_)
    face_in = cv2.erode((mask_from(_K(ellipse(60, 66, 34, 38), k), hh_, ww_) > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8))
    d_in = cv2.distanceTransform((BA > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    keep = np.where(face_in > 0, (noise_raw(hh_, ww_, 1, 55) < smooth(0.2, 3.4 * k, d_in)).astype(np.float32), 1.0).astype(np.float32)
    bcol = _mix('hair', 'wood', 0.3)
    lay = grain_paint(BA * keep, bcol, t=tone_auto(BA, r=9 * k), sh='hair', sh2='deep', hi=_mix('wood', 'peach', 0.3),
                      sh_rng=(0.35, 0.95), sh2_rng=(0.82, 1.0), hi_rng=(0.7, 1.0), hi_amt=0.55, seed=5)
    over(s.a, lay, 0, 0)
    NA = mask_from(_K(poly(nape_poly()), k), hh_, ww_) * mask_from(_K(ellipse(60, 66, 34.4, 38.4), k), hh_, ww_)
    yk = np.arange(hh_, dtype=np.float32)[:, None] / k; xk = np.arange(ww_, dtype=np.float32)[None, :] / k
    dn = smooth(97.0, 80.0, yk + 0.35 * (xk - 30.0)) * smooth(52.0, 45.0, xk - 0.10 * (yk - 60.0))     # aşağıya ve kulağa doğru seyrelir
    NA = NA * (noise_raw(hh_, ww_, 2, 61) < dn).astype(np.float32)
    over(s.a, grain_paint(NA, bcol, t=np.clip(tone_auto(BA * 0 + (NA > 0), r=9 * k) * 0.9, 0, 1), sh='hair', sh2='deep', sh_rng=(0.3, 0.95), sh2_rng=(0.85, 1.0), seed=9), 0, 0)
    s.shape(_K(poly(path([((79, 83.2), (84, 80.2), (90, 79.2), (94.2, 81)), ((94.2, 81), (95, 83), (92, 85), (88, 85.2)),
                          ((88, 85.2), (84, 85.6), (80.5, 85.2), (79, 83.2))])), k), bcol, tone=None, sh='hair', sh_rng=(-1, 1), seed=6)
    s.shape(_K(poly([(85.2, 87.3), (92.6, 86.9), (92.6, 88.1), (85.2, 88.6)]), k), _mix('skin2', 'wood', 0.5), tone=None)     # ağız
    s.shape(_K(ellipse(52, 64, 6, 9), k), 'skin2', tone=None)                                                                # kulak
    s.shape(_K(poly(path([((24, 52), (24, 24), (50, 18), (64, 19)), ((64, 19), (84, 20), (98, 30), (97, 54)),
                          ((97, 54), (72, 47), (46, 47), (24, 52))])), k), 'cream', sh='peach', hi='ivory', seed=6, tk=dict(r=10 * k))  # takke
    s.shape(_K(ellipse(82, 62, 2.6, 3.0), k), 'deep', tone=None)                                                             # göz
    P_['head'] = (done(s, 'skin', 2.0, 0.55, 21), (58 * k, 116 * k))
    # --- gövde (cübbe), ayakta: yerel 180x372, boyun (85,30) çapa; çok hafif S; kuşak 118–135.5
    s = sheet(180, 372)
    robe = path([((60, 18), (84, 10), (104, 12), (116, 24)), ((116, 24), (127, 44), (132, 70), (129.5, 96)),
                 ((129.5, 96), (126.5, 112), (121.5, 124), (121.5, 146)), ((121.5, 146), (123, 228), (134, 300), (142, 352)),
                 ((142, 352), (110, 362), (60, 362), (34, 352)), ((34, 352), (39, 290), (45, 222), (47, 168)),
                 ((47, 168), (48, 146), (47, 124), (44, 104)), ((44, 104), (40, 80), (44, 42), (60, 18))])
    A = s.shape(_K(poly(robe), k), 'robe', sh='robe2', sh2='deep', hi='lav', seed=7, tk=dict(r=26 * k), sh_rng=(0.3, 0.9))
    s.shape(_K(poly(path([((111, 25), (118, 48), (121, 82), (119.5, 122)), ((119.5, 122), (116.8, 122)),
                          ((116.8, 122), (118, 84), (115, 50), (108.5, 27))])), k), 'robe2', tone=None)
    for (x0_, x1_, wv) in ((92, 106, 3.2), (66, 60, 2.4)):          # etekte iki yumuşak kıvrım
        fold = path([((x0_, 138), (x0_ + 2, 200), ((x0_ + x1_) / 2 + 6, 280), (x1_ + 4, 350)), ((x1_ + 4, 350), (x1_ + 4 - wv * 2, 350)),
                     ((x1_ + 4 - wv * 2, 350), ((x0_ + x1_) / 2 + 6 - wv * 2, 280), (x0_ + 2 - wv, 200), (x0_ - wv, 138))])
        s.shape(_K(poly(fold), k), 'robe', tone=lambda A_, xa, ya: np.full_like(A_, 0.42), sh='robe2', sh2='deep', sh_rng=(0.3, 0.9),
                sh2_rng=(0.9, 1.0), seed=17, clip=A)
    s.shape(_K(poly([(38, 122), (132, 118), (132, 131.5), (38, 135.5)]), k), 'teal',
            tone=lambda A_, x, y: tone_lin(A_.shape[0], A_.shape[1], (A_.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='petrol', seed=8, clip=A)
    P_['body'] = (done(s, 'cloth', 2.6, 0.7, 22), (85 * k, 30 * k))
    # --- oturuş gövdesi (diz çökmüş, profil): yerel 270x300, boyun (85,30) çapa; kuşak ayaktakiyle aynı yükseklikte
    s = sheet(270, 300)
    # çıplak ayaklar arkada (diz çökmüş oturuş): ayak yere yatık, parmaklar geriye; topuk cübbenin altında kalır. Uzak ayak koyu tonda.
    for pts_, sk_, sk2_, sd_ in ((sole_poly('far'), 'skin2', 'wood', 31), (sole_poly('near'), 'skin', 'skin2', 40)):
        a_ = s.shape(_K(poly(pts_), k), sk_, sh=sk2_, hi='peach' if sk_ == 'skin' else None, sh_rng=(0.4, 1.0), seed=sd_, tk=dict(r=8 * k))
        dx_, dy_ = SOLE_OFF['near' if sk_ == 'skin' else 'far']
        for (x_, y0_, y1_) in ((17.5, 277.5, 284.5), (22.0, 276.0, 281.5)):       # iki parmak arası: kısa, yumuşak çizgi
            s.shape(_K(poly(path([((x_ + dx_, y0_ + dy_), (x_ + dx_ - 1.6, (y0_ + y1_) / 2 + dy_), (x_ + dx_ - 1.2, y1_ + dy_)),
                                  ((x_ + dx_ - 1.2, y1_ + dy_), (x_ + dx_ + 0.2, (y0_ + y1_) / 2 + dy_), (x_ + dx_ + 0.9, y0_ + dy_))])), k),
                    sk2_, tone=None, clip=a_)
    sit = sit_poly()
    A = s.shape(_K(poly(sit), k), 'robe', sh='robe2', sh2='deep', hi='lav', seed=9, tk=dict(r=30 * k), sh_rng=(0.3, 0.9))
    s.shape(_K(poly(path([((111, 25), (118, 48), (121, 82), (119.5, 122)), ((119.5, 122), (116.8, 122)),
                          ((116.8, 122), (118, 84), (115, 50), (108.5, 27))])), k), 'robe2', tone=None)
    s.shape(_K(poly([(40, 122), (132, 118), (132, 131.5), (40, 135.5)]), k), 'teal',
            tone=lambda A_, x, y: tone_lin(A_.shape[0], A_.shape[1], (A_.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='petrol', seed=10, clip=A)
    P_['sitbody'] = (done(s, 'cloth', 2.6, 0.7, 27), (85 * k, 30 * k))
    for nm, base, sh in (('near', 'robe', 'robe2'), ('far', 'robe2', 'deep')):
        hi = 'lav' if nm == 'near' else None
        # üst kol (yen): yerel 66x96, pivot (30,14); dirsek (30,76)
        s = sheet(66, 96)
        up = path([((16, 14), (16, 3), (44, 3), (45, 14)), ((45, 14), (47.5, 36), (49.5, 58), (48.5, 72)),
                   ((48.5, 72), (47, 86), (20, 88), (14.5, 79)), ((14.5, 79), (12, 58), (13, 34), (16, 14))])
        s.shape(_K(poly(up), k), base, sh=sh, sh2='deep', seed=11, tk=dict(r=12 * k), sh_rng=(0.32, 0.95), sh2_rng=(0.8, 1.0))
        s.shape(_K(poly(path([((46, 58), (41.5, 64), (40, 71), (42.5, 78)), ((42.5, 78), (46, 72), (47.5, 66), (47, 59))])), k), sh, tone=None,
                sh='deep', sh_rng=(0.0, 1.5), seed=14)
        P_['uarm_' + nm] = (done(s, 'cloth', 2.2, 0.55 if nm == 'near' else 0.25, 23), (30 * k, 14 * k))
        # ön kol (yen): yerel 70x92, pivot (30,10); bileğe doğru açılan kol ağzı
        s = sheet(70, 92)
        fo = path([((16, 12), (16, 2), (44, 2), (44, 12)), ((44, 12), (45.5, 32), (49.5, 52), (54.5, 68)),
                   ((54.5, 68), (46.5, 75.5), (18.5, 77.5), (8.5, 70.5)), ((8.5, 70.5), (11, 52), (14, 32), (16, 12))])
        A_ = s.shape(_K(poly(fo), k), base, sh=sh, sh2='deep', seed=12, tk=dict(r=12 * k), sh_rng=(0.32, 0.95), sh2_rng=(0.8, 1.0))
        hem = path([((8.5, 70.5), (18.5, 77.5), (46.5, 75.5), (54.5, 68)), ((54.5, 68), (53.5, 63.5)),
                    ((53.5, 63.5), (45, 70.5), (19.5, 72.5), (9.5, 65.5)), ((9.5, 65.5), (8.5, 70.5))])
        s.shape(_K(poly(hem), k), sh, tone=None, sh='deep', sh_rng=(0.0, 1.8), seed=15, clip=A_)
        s.shape(_K(poly(path([((17, 30), (20.5, 40), (22, 50), (20.5, 58)), ((20.5, 58), (24, 50), (24, 39), (19, 30))])), k), sh, tone=None)
        P_['farm_' + nm] = (done(s, 'cloth', 2.0, 0.45 if nm == 'near' else 0.2, 24), (30 * k, 10 * k))
        # el (parmaksız sade biçim): yerel 40x46, çapa (20,12) = bilek; üstü yenin içinde kalır
        s = sheet(40, 46)
        sk, sk2 = ('skin', 'skin2') if nm == 'near' else ('skin2', 'wood')
        s.shape(_K(poly(path([((9, 12), (10, 4), (30, 4), (31, 12)), ((31, 12), (33, 24), (31, 36), (24, 40)),
                              ((24, 40), (17, 42), (9, 38), (8, 28)), ((8, 28), (7, 20), (8, 16), (9, 12))])), k),
                sk, sh=sk2, hi='peach' if nm == 'near' else None, seed=13, tk=dict(r=6 * k), sh_rng=(0.35, 1.0))
        P_['hand_' + nm] = (done(s, 'skin' if nm == 'near' else 'cloth', 1.6, 0.5 if nm == 'near' else 0.2, 26), (20 * k, 12 * k))
    # --- ayak (çıplak ayak, ten rengi: seccade/kilim üstünde edep) yerel 72x30, pivot (20,14); uzak ayak koyu tonda
    for nm, sk, sk2 in (('foot', 'skin', 'skin2'), ('foot_far', 'skin2', 'wood')):
        s = sheet(72, 30)
        s.shape(_K(poly(path([((6, 22), (4, 8), (20, 4), (34, 6)), ((34, 6), (52, 8), (66, 14), (66, 22)), ((66, 22), (40, 26), (20, 26), (6, 22))])), k),
                sk, sh=sk2, sh_rng=(0.4, 1), seed=14, tk=dict(r=6 * k))
        P_[nm] = (done(s, 'skin' if nm == 'foot' else 'cloth', 1.4, 0.45 if nm == 'foot' else 0.25, 25), (20 * k, 14 * k))
    # --- göz kapağı (kırpma), başın yerelinde (82,62)
    s = Sheet(int(16 * k), int(14 * k)); c = (8 * k, 7 * k)
    s.shape(ellipse(c[0], c[1], 4.6 * k, 5.2 * k), 'skin', tone=lambda A, xa, ya: np.full_like(A, 0.62), sh='skin2', hi='peach', seed=3)
    s.shape(poly([(c[0] - 3.2 * k, c[1] + 0.2 * k), (c[0] + 3.0 * k, c[1] - 0.2 * k), (c[0] + 3.0 * k, c[1] + 0.9 * k), (c[0] - 3.2 * k, c[1] + 1.1 * k)]),
            'deep', tone=None)
    P_['lid'] = (s.img(), (8 * k, 7 * k))
    return P_

_PARTS = None
def parts():
    global _PARTS
    if _PARTS is None: _PARTS = build_parts()
    return _PARTS

def figure(pose_fn, pos, scale=1.0, depth=1.0, alpha=1, name='fig'):
    """pose_fn(t) -> dict: sit(bool), sh_n, el_n, sh_f, el_f (derece), step (yürüyüş fazı 0..1 ya da None),
    head (derece), lean (derece), bob (piksel). Figürün kökü: ayak tabanı ortası (yerel 0,0)."""
    P_ = parts()
    root = Node(None, pos=pos, scale=scale, depth=depth, alpha=alpha, name=name)
    def g(k, d=0.0): return lambda t: pose_fn(t).get(k, d)
    sit = pose_fn(0).get('sit', False)
    bimg, banc = P_['sitbody' if sit else 'body']
    # gövde: kök (0,0) = taban; gövde boyun noktası yukarıda
    body_y = -258 if sit else -332
    body = Node(bimg, anchor=banc, pos=lambda t: (pose_fn(t).get('dx', 0), body_y + pose_fn(t).get('bob', 0)),
                rot=g('lean'), name='body')
    # uzak kol (gövdenin arkasında): gövdeye göre omuz noktası
    shoulder = SHOULDER
    def arm(nm, ks, ke):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]
        h_img, h_anc = P_['hand_' + nm]
        fsk = 'fs' + ke[2:]
        hand = Node(h_img, anchor=h_anc, pos=WRIST, sy=lambda t: 1.0 / max(0.2, pose_fn(t).get(fsk, 1.0)), name='hand_' + nm)
        sleeve = Node(f_img, pos=(0, 0))
        fa = Node(None, anchor=f_anc, pos=ELBOW, rot=lambda t: pose_fn(t).get(ke, 0),
                  sy=lambda t: pose_fn(t).get(fsk, 1.0), children=[hand, sleeve])   # el yenin ARKASINDA
        ua = Node(u_img, anchor=u_anc, pos=shoulder, rot=lambda t: pose_fn(t).get(ks, 0), children=[fa])
        return ua
    far = arm('far', 'sh_f', 'el_f')
    near = arm('near', 'sh_n', 'el_n')
    himg, hanc = P_['head']
    head = Node(himg, anchor=hanc, pos=(86, 22), rot=g('head'), name='head')
    feet = []
    if not sit:
        fimg, fanc = P_['foot']; ffimg, ffanc = P_['foot_far']
        def foot(ph_off, shade):
            def p(t):
                st = pose_fn(t).get('step', None)
                if st is None: return (-12 if ph_off else 2, -10)   # duruş: ayaklar hafif ayrık
                ph = (st + ph_off) * 2 * math.pi
                return (6 + 34 * math.sin(ph), -10 - 9 * max(0, math.cos(ph)))
            def r(t):
                st = pose_fn(t).get('step', None)
                if st is None: return 0
                ph = (st + ph_off) * 2 * math.pi
                return -10 * max(0, math.cos(ph)) * (1 if math.sin(ph) < 0 else 0.4)
            return Node(ffimg if shade else fimg, anchor=ffanc if shade else fanc, pos=p, rot=r, alpha=1)
        feet = [foot(0.5, True), foot(0.0, False)]
    # sıra: uzak ayak, uzak kol, gövde, baş, yakın ayak, yakın kol
    body.children = [head]
    # kollar gövde koordinatında
    body_far = Node(None, pos=lambda t: (pose_fn(t).get('dx', 0), body_y + pose_fn(t).get('bob', 0)), rot=g('lean'), anchor=banc)
    body_far.children = [far]
    body_near = Node(None, pos=lambda t: (pose_fn(t).get('dx', 0), body_y + pose_fn(t).get('bob', 0)), rot=g('lean'), anchor=banc)
    body_near.children = [near]
    kids = []
    if feet: kids.append(feet[0])
    kids += [body_far, body]
    if feet: kids.append(feet[1])
    kids.append(body_near)
    root.children = kids
    return root
