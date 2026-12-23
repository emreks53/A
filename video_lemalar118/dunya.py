# dunya.py — sprite üreticileri (diskte önbellekli) ve ortak canlandırma yardımcıları
import os, math, numpy as np, skia
from stil import *
from ogeler import *
from ogeler2 import *
from motor import *

ONB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'onbellek')

def onbellek(ad, fn):
    p = os.path.join(ONB, ad + '.npz')
    if os.path.exists(p):
        d = np.load(p)
        return Sprite(d['arr'], float(d['res']), float(d['ox']), float(d['oy']), tuple(float(v) for v in d['pivot']))
    sp = fn()
    os.makedirs(ONB, exist_ok=True)
    np.savez(p, arr=sp.arr, res=sp.res, ox=sp.ox, oy=sp.oy, pivot=np.array(sp.pivot, float))
    return sp

# ---------------------------------------------------------------- temel sprite'lar
def sp_gok(ad, x0, y0, x1, y1, seed=1, res=1.0):
    return onbellek('gok_' + ad, lambda: parca(lambda k: gok(k, x0, y0, x1, y1), x0, y0, x1, y1, res, (0, 0), seed))

def sp_bulut(L, t, seed, ayna=0):
    return onbellek(f'bulut3_{L}_{t}_{seed}_{int(bool(ayna))}', lambda: parca(lambda k: bulut(k, 0, 0, L, t=t, ayna=bool(ayna), seed=seed),
                                                                              -L / 2 - 2.6 * t, -3.2 * t, L / 2 + 2.6 * t, 3.2 * t, 1.5, (0, 0), seed))

def sp_selvi(h, w, seed, res=1.5):
    return onbellek(f'selvi2_{h}_{w}_{seed}', lambda: parca(lambda k: selvi(k, 0, 0, h, w, seed=seed),
                                                            -0.7 * w, -h - 8, 0.7 * w, 4, res, (0, 0), seed))

def sp_hurma(h, seed, res=1.5):
    return onbellek(f'hurma3_{h}_{seed}', lambda: parca(lambda k: hurma(k, 0, 0, h, seed=seed),
                                                        -0.62 * h, -1.48 * h, 0.62 * h, 4, res, (0, 0), seed))

def sp_cicek(tur, s, seed, res=2.0):
    return onbellek(f'cicek2_{tur}_{s}_{seed}', lambda: parca(lambda k: CICEKLER[tur](k, 0, 0, s, seed=seed),
                                                              -1.7 * s, -3.85 * s, 1.7 * s, 3, res, (0, 0), seed))      # lale ucu 3.6 s'ye çıkar

def sp_gul_bas(s, seed, res=2.5):
    return onbellek(f'gulbas_{s}_{seed}', lambda: parca(lambda k: gul(k, 0, 0, s, sapli=False, seed=seed),
                                                        -0.85 * s, -1.25 * s, 0.85 * s, 0.4 * s, res, (0, -0.45 * s), seed))

def sp_gul_kisa(s, seed, res=3.0):
    """uzak sıralardaki gül: kısa saplı, iki yapraklı; pivot sap dibi (baş 1.5 s yukarıda)"""
    return onbellek(f'gulkisa_{s}_{seed}', lambda: parca(lambda k: gul(k, 0, 0, s, seed=seed, sap=1.05),
                                                         -1.2 * s, -2.4 * s, 1.2 * s, 2, res, (0, 0), seed))

def sp_cit(L, h, seed, res=1.5):
    return onbellek(f'cit4_{L}_{h}_{seed}', lambda: parca(lambda k: cit(k, 0, L, 0, h, seed=seed), -14, -h * 1.12 - 6, L + 14, 2, res, (0, 0), seed))

def sp_gul_cali(w, h, seed, n=4, s=16, res=1.5):
    return onbellek(f'gulcali4_{w}_{h}_{seed}_{n}_{s}', lambda: parca(lambda k: gul_cali(k, 0, 0, w, h, seed=seed, gul_n=n, gul_s=s),
                                                                     -w * 0.62 - 12, -h * 1.15 - 20, w * 0.62 + 12, 2, res, (0, 0), seed))

def sp_guvercin():
    g = onbellek('guv_govde', lambda: parca(guvercin_govde, -52, -24, 50, 16, 2.0, (0, 0), 3))
    k1 = onbellek('guv_kanat', lambda: parca(lambda k: guvercin_kanat(k, False), -40, -56, 14, 2, 2.0, (-2, -4), 4))
    k2 = onbellek('guv_kanat_koyu', lambda: parca(lambda k: guvercin_kanat(k, True), -40, -56, 14, 2, 2.0, (-2, -4), 5))
    return g, k1, k2

def sp_anahtar():
    return onbellek('anahtar', lambda: parca(anahtar, -18, -18, 66, 16, 3.0, (0, 0), 9))

# ---------------------------------------------------------------- canlandırma yardımcıları
def salin(amp, per, faz=0.0, merkez=0.0):
    return lambda t: merkez + amp * math.sin(2 * math.pi * (t / per + faz))

def cicek_tarlasi(sahne, satirlar, x0, x1, seed=0, turler=('lale', 'karanfil', 'beyaz_gul'), gul_orani=0.0):
    """satirlar: [(y, D, s, aralik)] — her satır kendi derinliğinde, yarım adım kaydırmalı"""
    r = np.random.default_rng(seed)
    havuz = {}
    for j, (y, D, s, ara) in enumerate(satirlar):
        kat = sahne.katman(D)
        n = int((x1 - x0) / ara) + 2
        for i in range(n):
            x = x0 + i * ara + (j % 2) * ara / 2 + r.normal(0, ara * 0.05)
            if gul_orani > 0 and r.random() < gul_orani:
                tur = 'gul'
            else:
                tur = turler[(i + j) % len(turler)]
            sd = int(r.integers(0, 3))
            key = (tur, s, sd)
            if key not in havuz:
                havuz[key] = sp_cicek(tur, s, sd + j * 10)
            kat.ekle(Dugum(havuz[key], x=x, y=y + r.normal(0, 3), sc=r.uniform(0.92, 1.08),
                           rot=salin(r.uniform(2.4, 3.0), r.uniform(1.5, 2.1), r.random())))
    return havuz

BULUT_HIZ = 4.2
def bulut_ozellik(liste, seed=0):
    """her bulut için (sprite tohumu, salınım periyodu, faz): rastgele dizi kapalı bulutlarda da tüketilir"""
    r = np.random.default_rng(seed)
    return [(int(r.integers(0, 6)), r.uniform(5, 8), r.random()) for _ in liste]

def bulut_dugumleri(kat, liste, t0, seed=0):
    """liste: [(x, y, L, t, hiz[, acik[, ayna]])] — acik=0 olan bulut çizilmez; ayna=1: kurdelenin yatay aynası"""
    for b, (sd, per, faz) in zip(liste, bulut_ozellik(liste, seed)):
        x, y, L, tt, v = b[:5]
        if len(b) > 5 and not b[5]: continue
        sp = sp_bulut(L, tt, sd, b[6] if len(b) > 6 else 0)
        kat.ekle(Dugum(sp, x=(lambda x, v: (lambda t: x + BULUT_HIZ * v * (t - t0)))(x, v),
                       y=salin(2.5, per, faz, y)))

def ucus_yolu(noktalar, n=240):
    """noktalardan geçen yumuşak uçuş yolu; u=0..1 yay uzunluğuna göre (hız sabit). Döner: f(u) -> (x, y)"""
    P = np.array([(*q[:2],) for q in ornekle(yumusak_yol(noktalar, False, 0.5), n)], float)
    def f(u):
        s = klamp(u) * (n - 1); i = min(int(s), n - 2); w = s - i
        return tuple(P[i] * (1 - w) + P[i + 1] * w)
    return f

def guvercin_suru(kat, t0, t1, yol_fn, n=3, sc=1.0, seed=0, flip=False, ara=0.18, dik=52, uyum=0.8):
    """yol_fn(u, i) -> (x, y): u=0..1 uçuş ilerlemesi; her kuş farklı fazda kanat çırpar, gövdesi uçuş yönüne döner.
    ara: kuşların arka arkaya gelme gecikmesi (sn; tek sayı ya da kuş başına liste); dik: gövdenin yukarı en çok eğimi (derece); uyum: gövdenin yola uyma oranı"""
    g, k1, k2 = sp_guvercin()
    kat.kus = True                      # bulut_yerlestir: kuş katmanı (yukarı ek pay uygulanmaz)
    r = np.random.default_rng(seed)
    for i in range(n):
        faz = r.random(); per = r.uniform(0.30, 0.36); gec = ara[i] if isinstance(ara, (tuple, list)) else i * ara
        def uf(t, gec=gec): return klamp((t - t0 - gec) / (t1 - t0))
        def xf(t, i=i, uf=uf): return yol_fn(uf(t), i)[0]
        def yf(t, i=i, uf=uf, faz=faz): return yol_fn(uf(t), i)[1] + 3 * math.sin(2 * math.pi * (t / 0.7 + faz))
        def yon(t, i=i, uf=uf):
            u = uf(t); a = yol_fn(max(0.0, u - 0.02), i); b = yol_fn(min(1.0, u + 0.02), i)
            dx, dy = b[0] - a[0], b[1] - a[1]
            if abs(dx) + abs(dy) < 1e-6: return 0.0
            return klamp(uyum * math.degrees(math.atan2(dy, abs(dx))), -dik, 30) * (-1 if flip else 1)
        def kan(t, per=per, faz=faz): return -62 * (0.5 + 0.5 * math.sin(2 * math.pi * (t / per + faz)))
        def kan2(t, per=per, faz=faz): return -50 * (0.5 + 0.5 * math.sin(2 * math.pi * (t / per + faz - 0.08))) - 8
        d = Dugum(x=xf, y=yf, rot=yon, sc=sc * r.uniform(0.9, 1.08), flip=flip, t0=t0 + gec - 0.01, t1=t1 + gec + 0.5)
        d.ekle(Dugum(k2, x=-2, y=-4, rot=kan2), Dugum(g), Dugum(k1, x=-2, y=-4, rot=kan))
        kat.ekle(d)

def gul_acilisi(kat, t0, x, y, s=14, seed=0, kok=False, sapli=False, dur=0.15, kisa=False):
    """gül belirişi: küçük öğe, 0.15 sn'de ölçeklenip hafifçe taşar ve oturur; sonra hafif salınır"""
    sp = sp_gul_kisa(s, seed % 4) if kisa else sp_cicek('gul', s, seed % 3 + 30) if sapli else sp_gul_bas(s, seed % 4)
    r = np.random.default_rng(seed)
    faz = r.random()
    kat.ekle(Dugum(sp, x=x, y=y, t0=t0, sc=lambda t: pop(t, t0, dur, 0.13),
                   rot=lambda t: 2.0 * math.sin(2 * math.pi * (t / 2.8 + faz))))
