# Sade erkek figür (profil, sağa bakar): eklem noktalarından dönen parçalar
import math, numpy as np
from lib import *
from engine import Node

def _sheet(w, h): return Sheet(w, h)

def build_parts():
    P_ = {}
    # --- baş (takke, sakal, kulak, göz noktası) --- yerel 120x130, boyun pivotu (58,118)
    s = _sheet(120, 132)
    s.shape(ellipse(60, 66, 34, 38), 'skin', sh='skin2', hi='peach', seed=3, tk=dict(r=14))
    # burun çıkıntısı
    s.shape(poly([(90, 60), (99, 74), (91, 78)]), 'skin', tone=None, sh='skin2', seed=4)
    # sakal: çeneden kulağa, önde
    s.shape(poly(path([((52, 78), (62, 80), (80, 82), (92, 80)), ((92, 80), (95, 92), (90, 106), (74, 110)),
                       ((74, 110), (60, 112), (46, 104), (40, 88)), ((40, 88), (38, 78), (44, 76), (52, 78))])),
            'hair', tone=None, sh='deep', sh_rng=(0, 1), seed=5)
    # bıyık
    s.shape(poly(path([((74, 80), (80, 78), (88, 78), (93, 81)), ((93, 81), (88, 84), (80, 84), (74, 82))])), 'hair', tone=None)
    # kulak
    s.shape(ellipse(52, 64, 6, 9), 'skin2', tone=None)
    # takke (beyaz) — başın üstü
    s.shape(poly(path([((24, 52), (24, 24), (50, 18), (64, 19)), ((64, 19), (84, 20), (98, 30), (97, 54)),
                       ((97, 54), (72, 47), (46, 47), (24, 52))])), 'cream', sh='peach', hi='ivory', seed=6, tk=dict(r=10))
    # göz
    s.shape(ellipse(82, 62, 2.6, 3.0), 'deep', tone=None)
    P_['head'] = (s.img(), (58, 116))

    # --- gövde (cübbe), ayakta: yerel 170x360, boyun noktası (85,14) omuz (82,40)
    s = _sheet(180, 372)
    robe = path([((60, 18), (84, 10), (104, 12), (116, 24)),  # ense->ön boyun
                 ((116, 24), (128, 60), (126, 110), (122, 160)),  # göğüs
                 ((122, 160), (124, 240), (136, 310), (142, 352)),  # ön etek
                 ((142, 352), (110, 362), (60, 362), (34, 352)),   # etek altı
                 ((34, 352), (40, 290), (46, 200), (44, 120)),     # sırt
                 ((44, 120), (42, 70), (46, 34), (60, 18))])
    A = s.shape(poly(robe), 'robe', sh='robe2', sh2='deep', hi='lav', seed=7, tk=dict(r=26), sh_rng=(0.3, 0.9))
    # ön dikiş/yaka çizgisi: koyu ince şerit
    s.shape(poly(path([((112, 24), (118, 60), (116, 120), (114, 170)), ((114, 170), (111, 170), (113, 120), (109, 26))])),
            'robe2', tone=None)
    # kuşak
    s.shape(poly([(44, 176), (124, 172), (124, 184), (44, 188)]), 'teal', tone=lambda A, x, y: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='petrol', seed=8, clip=A)
    P_['body'] = (s.img(), (85, 30))

    # --- oturuş gövdesi (bağdaş, profil): yerel 260x300, boyun (85,14)
    s = _sheet(270, 300)
    sit = path([((60, 18), (84, 10), (104, 12), (116, 24)),
                ((116, 24), (128, 60), (128, 110), (126, 160)),
                ((126, 160), (150, 186), (200, 200), (232, 222)),   # kucak -> diz
                ((232, 222), (250, 236), (252, 262), (236, 272)),   # diz önü
                ((236, 272), (180, 286), (90, 288), (40, 278)),     # oturak alt
                ((40, 278), (26, 262), (34, 220), (42, 180)),
                ((42, 180), (42, 120), (44, 60), (60, 18))])
    s.shape(poly(sit), 'robe', sh='robe2', sh2='deep', hi='lav', seed=9, tk=dict(r=30), sh_rng=(0.3, 0.9))
    s.shape(poly(path([((112, 24), (118, 60), (118, 120), (118, 160)), ((118, 160), (115, 160), (115, 120), (109, 26))])), 'robe2', tone=None)
    s.shape(poly([(42, 160), (128, 156), (128, 168), (42, 172)]), 'teal', tone=lambda A, x, y: tone_lin(A.shape[0], A.shape[1], (A.shape[1], 0), (0, 0)) * 0.8 + 0.2, sh='petrol', seed=10)
    # ayak tabanları arkada (diz çökmüş oturuş)
    s.shape(poly(path([((22, 284), (18, 270), (30, 262), (46, 264)), ((46, 264), (60, 268), (62, 282), (54, 288)), ((54, 288), (40, 290), (26, 290), (22, 284))])), 'skin2', tone=None)
    P_['sitbody'] = (s.img(), (85, 30))

    # --- kol: üst kol (yen) yerel 60x120 pivot (30,14); ön kol+el 60x130 pivot (30,12)
    for nm, base, sh in (('near', 'robe', 'robe2'), ('far', 'robe2', 'deep')):
        s = _sheet(64, 128)
        s.shape(poly(path([((14, 14), (14, 2), (46, 2), (46, 14)), ((46, 14), (48, 60), (46, 100), (44, 116)),
                           ((44, 116), (36, 124), (24, 124), (16, 116)), ((16, 116), (12, 90), (12, 50), (14, 14))])),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=11, tk=dict(r=12))
        P_['uarm_' + nm] = (s.img(), (30, 14))
        s = _sheet(64, 140)
        s.shape(poly(path([((14, 12), (14, 2), (46, 2), (46, 12)), ((46, 12), (47, 50), (46, 86), (44, 96)),
                           ((44, 96), (30, 100), (20, 100), (16, 96)), ((16, 96), (13, 60), (13, 30), (14, 12))])),
                base, sh=sh, hi='lav' if nm == 'near' else None, seed=12, tk=dict(r=12))
        P_['farm_' + nm] = (s.img(), (30, 10))
        # el (parmaksız sade biçim) ayrı parça: ön kol kısaltması (fs) eli basıklaştırmasın
        s = _sheet(40, 44)
        s.shape(ellipse(20, 22, 13, 17), 'skin' if nm == 'near' else 'skin2', sh='skin2' if nm == 'near' else 'wood', seed=13, tk=dict(r=6))
        P_['hand_' + nm] = (s.img(), (20, 22))
    # --- ayak (çıplak ayak, ten rengi: seccade/kilim üstünde edep) 70x30 pivot (20,14)
    s = _sheet(72, 30)
    s.shape(poly(path([((6, 22), (4, 8), (20, 4), (34, 6)), ((34, 6), (52, 8), (66, 14), (66, 22)), ((66, 22), (40, 26), (20, 26), (6, 22))])),
            'skin', sh='skin2', sh_rng=(0.4, 1), seed=14, tk=dict(r=6))
    P_['foot'] = (s.img(), (20, 14))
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
    shoulder = (84, 52)
    def arm(nm, ks, ke):
        u_img, u_anc = P_['uarm_' + nm]; f_img, f_anc = P_['farm_' + nm]
        h_img, h_anc = P_['hand_' + nm]
        fsk = 'fs' + ke[2:]
        hand = Node(h_img, anchor=h_anc, pos=(31, 112), sy=lambda t: 1.0 / max(0.2, pose_fn(t).get(fsk, 1.0)), name='hand_' + nm)
        fa = Node(f_img, anchor=f_anc, pos=(30, 112), rot=lambda t: pose_fn(t).get(ke, 0),
                  sy=lambda t: pose_fn(t).get(fsk, 1.0), children=[hand])
        ua = Node(u_img, anchor=u_anc, pos=shoulder, rot=lambda t: pose_fn(t).get(ks, 0), children=[fa])
        return ua
    far = arm('far', 'sh_f', 'el_f')
    near = arm('near', 'sh_n', 'el_n')
    himg, hanc = P_['head']
    head = Node(himg, anchor=hanc, pos=(86, 22), rot=g('head'), name='head')
    feet = []
    if not sit:
        fimg, fanc = P_['foot']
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
            return Node(fimg, anchor=fanc, pos=p, rot=r, alpha=1)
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
