# dunya.py — sprite üreticileri (diskte önbellekli) ve ortak canlandırma yardımcıları
import os, math, numpy as np, skia
from stil import *
from ogeler import *
from ogeler2 import *
from motor import *
from motor import SAMP
from ogeler import _sap

ONB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'onbellek')

SURUM = 'g3_'       # çizim dili değişince artırılır: eski sprite'lar kullanılmaz
def onbellek(ad, fn):
    p = os.path.join(ONB, SURUM + ad + '.npz')
    if os.path.exists(p):
        d = np.load(p)
        return Sprite(d['arr'], float(d['res']), float(d['ox']), float(d['oy']), tuple(float(v) for v in d['pivot']))
    sp = fn()
    os.makedirs(ONB, exist_ok=True)
    g = f'{p[:-4]}.{os.getpid()}.gecici.npz'                       # önce geçici ada, sonra tek adımda yerine: yan süreç yarım dosya okumaz
    np.savez(g, arr=sp.arr, res=sp.res, ox=sp.ox, oy=sp.oy, pivot=np.array(sp.pivot, float)); os.replace(g, p)
    return sp

# ---------------------------------------------------------------- temel sprite'lar
def sp_gok(ad, x0, y0, x1, y1, seed=1, res=1.0):
    return onbellek('gok_' + ad, lambda: parca(lambda k: gok(k, x0, y0, x1, y1), x0, y0, x1, y1, res, (0, 0), seed))

def sp_gok_ust(ad, x0, y0, x1, y1, seed=1, res=1.0):
    return onbellek('gokust_' + ad, lambda: parca(lambda k: gok_ust(k, x0, y0, x1, y1), x0, y0, x1, y1, res, (0, 0), seed))

def sp_bulut(L, t, seed, ayna=0):
    return onbellek(f'bulut3_{L}_{t}_{seed}_{int(bool(ayna))}', lambda: parca(lambda k: bulut(k, 0, 0, L, t=t, ayna=bool(ayna), seed=seed),
                                                                              -L / 2 - 2.6 * t, -3.2 * t, L / 2 + 2.6 * t, 3.2 * t, 1.5, (0, 0), seed))

def sp_selvi(h, w, seed, res=1.5):
    return onbellek(f'selvi2_{h}_{w}_{seed}', lambda: parca(lambda k: selvi(k, 0, 0, h, w, seed=seed),
                                                            -0.7 * w, -h - 8, 0.7 * w, 4, res, (0, 0), seed))

def sp_hurma(h, seed, res=1.5):
    return onbellek(f'hurma3_{h}_{seed}', lambda: parca(lambda k: hurma(k, 0, 0, h, seed=seed),
                                                        -0.62 * h, -1.48 * h, 0.62 * h, 4, res, (0, 0), seed))

def sp_cicek(tur, s, seed, res=2.0, sap=None):
    """saplı çiçek; boyu ~2.1 s (sap=None: çiçeğin kendi sap boyu, s katı)"""
    ek = {} if sap is None else dict(sap=sap)
    return onbellek(f'cicek_{tur}_{s}_{seed}' + (f'_{sap}' if sap else ''), lambda: parca(lambda k: CICEKLER[tur](k, 0, 0, s, seed=seed, **ek),
                    -1.35 * s, -((sap or 0.98) + 1.35) * s, 1.35 * s, 3, res, (0, 0), seed, perdah=0.012))

def sp_ot(s, seed, res=2.0, renkler=None):
    """alçak ot kümesi (çiçeklerin arasında); pivot dibi"""
    return onbellek(f'ot_{s}_{seed}' + ('_' + renkler[0].strip('#') if renkler else ''),
                    lambda: parca(lambda k: cimen_obegi(k, 0, 0, s, seed=seed, **(dict(renkler=renkler) if renkler else {})), -1.1 * s, -1.2 * s, 1.1 * s, 2, res, (0, 0), seed, perdah=0.0))

def sp_gul_bas(s, seed, res=2.5):
    return onbellek(f'gulbas_{s}_{seed}', lambda: parca(lambda k: gul(k, 0, 0, s, sapli=False, seed=seed),
                                                        -0.75 * s, -1.2 * s, 0.75 * s, 0.3 * s, res, (0, -0.45 * s), seed, perdah=0.012))

def sp_gul_kisa(s, seed, res=3.0):
    """uzak sıralardaki gül: kısa saplı, iki yapraklı; pivot sap dibi (baş 1.5 s yukarıda)"""
    return onbellek(f'gulkisa_{s}_{seed}', lambda: parca(lambda k: gul(k, 0, 0, s, seed=seed, sap=1.05),
                                                         -1.35 * s, -2.3 * s, 1.35 * s, 2, res, (0, 0), seed, perdah=0.012))

def sp_cit(L, h, seed, res=1.5):
    return onbellek(f'cit4_{L}_{h}_{seed}', lambda: parca(lambda k: cit(k, 0, L, 0, h, seed=seed), -14, -h * 1.12 - 6, L + 14, 2, res, (0, 0), seed))

def sp_gul_cali(w, h, seed, n=4, s=16, res=1.5, gullu=True):
    return onbellek(f'gulcali4_{w}_{h}_{seed}_{n}_{s}' + ('' if gullu else '_yaprak'), lambda: parca(lambda k: gul_cali(k, 0, 0, w, h, seed=seed, gul_n=n, gul_s=s, gullu=gullu),
                                                                     -w * 0.62 - 12, -h * 1.15 - 20, w * 0.62 + 12, 2, res, (0, 0), seed))

def acilan_cali(kat, x, y, w, h, seed, t0, n=4, s=16, rot=None, ara=0.045):
    """gül çalısı: gülleri t0'a dek küçük goncadır, sonra ortadan yanlara hafif farkla açılır (çalıyla birlikte salınır). Açılınca sp_gul_cali ile aynı resim"""
    kok = Dugum(sp_gul_cali(w, h, seed, n, s, gullu=False), x=x, y=y, rot=rot); ses_kayit(tur='gul', kat=kat, t=t0, x=x, y=y - h / 2, s=2 * s)
    for i, (gx, gy, b, sd) in enumerate(sorted(gul_cali(None, 0, 0, w, h, seed=seed, gul_n=n, gul_s=s), key=lambda q: abs(q[0]))):
        sp = onbellek(f'caligulu1_{s}_{sd % 5}', lambda sd=sd: parca(lambda k: gul(k, 0, s * 0.45, s, sapli=False, seed=sd % 5), -s, -s, s, s, 3.0, (0, 0), 5)); ta = t0 + ara * i; yon = 1 if i % 2 else -1
        kok.ekle(Dugum(sp, x=gx, y=gy, sc=lambda t, ta=ta, b=b: b / s * (0.36 + 0.64 * tasip_otur((t - ta) / 0.36, 1.25) if t > ta else 0.36), rot=lambda t, ta=ta, yon=yon: -yon * 40 * (1 - yavasla((t - ta) / 0.38)) if t > ta else -yon * 40))
    kat.ekle(kok)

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

def cicek_tarlasi(sahne, satirlar, x0, x1, seed=0, turler=('lale', 'karanfil', 'beyaz_gul'), gul_orani=0.0, ot=True):
    """satirlar: [(y, D, s, aralik)] — her satır kendi derinliğinde, yarım adım kaydırmalı; çiçeklerin arasında alçak ot kümeleri"""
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
            if ot:                          # ot kümesi iki çiçeğin arasında, biraz önde ya da arkada
                os_ = int(round(s * 0.42)); od = int(r.integers(0, 4))
                if ('ot', os_, od) not in havuz: havuz[('ot', os_, od)] = sp_ot(os_, od)
                kat.ekle(Dugum(havuz[('ot', os_, od)], x=x + ara * (0.5 + r.uniform(-0.07, 0.07)), y=y + r.uniform(-0.25, 0.2) * s, sc=r.uniform(0.85, 1.1),
                               rot=salin(r.uniform(2.4, 3.0), r.uniform(1.5, 2.1), r.random())))
            kat.ekle(Dugum(havuz[key], x=x, y=y + r.normal(0, 0.09 * s), sc=r.uniform(0.92, 1.08),
                           rot=salin(r.uniform(2.4, 3.0), r.uniform(1.5, 2.1), r.random())))
    return havuz

OT_SOLUK = ('#427F4D', '#4B8A56', '#67A46D')       # çayırın renginden yalnız biraz koyu ve açık: mana bandında yazıyla yarışmaz
def ot_serpme(sahne, D, x0, x1, y0, y1, s=17, adim=(104, 56), seed=0, bos=None):
    """boş çayıra seyrek, düşük karşıtlıklı ot kümeleri; hafif salınır. bos(x, y): True olan yere konmaz"""
    r = np.random.default_rng(seed); kat = sahne.katman(D); ny = max(1, int(round((y1 - y0) / adim[1])))
    for j in range(ny):
        for i in range(int((x1 - x0) / adim[0]) + 1):
            x, y = x0 + (i + 0.5 * (j % 2) + r.uniform(-0.30, 0.30)) * adim[0], y0 + (j + 0.5 + r.uniform(-0.32, 0.32)) * adim[1]
            if r.random() < 0.22 or (bos is not None and bos(x, y)): continue
            kat.ekle(Dugum(sp_ot(s, int(r.integers(0, 6)), renkler=OT_SOLUK), x=x, y=y, sc=r.uniform(0.8, 1.2) * (0.86 + 0.28 * (j + 1) / ny), flip=bool(r.random() < 0.5),
                           rot=salin(r.uniform(2.2, 3.0), r.uniform(1.6, 2.4), r.random())))

BULUT_HIZ = 5.33          # kurdeleler gökle aynı esintide: yakın gök katmanıyla uzak katmanın hızının arasında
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

def _kanat_buk(fi, L=48.0):
    """güvercin kanadı kökten uca bükülür: fi(v, t) derece, v kökten uca 0..1 (eksi: gövdenin altı)"""
    def f(X, Y, t):
        s = np.clip(-(Y + 4), -4, 56); S_ = np.linspace(-4, 56, 40); a = np.radians([fi(v, t) for v in np.clip(S_ / L, 0, 1.15)]); d = S_[1] - S_[0]
        yy = np.r_[0, np.cumsum((np.sin(a[1:]) + np.sin(a[:-1])) / 2 * d)]; gg = np.r_[0, np.cumsum((np.cos(a[1:]) + np.cos(a[:-1])) / 2 * d)]
        yy -= np.interp(0, S_, yy); gg -= np.interp(0, S_, gg); so = np.interp(s, S_, np.sin(a)); k = np.where(so >= 0, 1.0, 1.0 - 0.55 * np.clip(-so, 0, 1))
        return -2 + (X + 2) * k + 0.10 * np.interp(s, S_, gg), -4 - np.interp(s, S_, yy) + np.where(Y > -4, Y + 4, 0)
    return f

def guvercin_suru(kat, t0, t1, yol_fn, n=3, sc=1.0, seed=0, flip=False, ara=0.18, dik=50, uyum=0.8, havalan=False, suzul=None, kal=0.5):
    """yol_fn(u, i) -> (x, y): u=0..1 uçuş ilerlemesi; her kuş farklı fazda kanat çırpar, gövdesi uçuş yönüne döner. Kanat kökten uca bükülür
    (uç kökü geriden izler) ve gövdenin altına iner. ara: kuşların arka arkaya gelme gecikmesi (sn; tek sayı ya da kuş başına liste);
    dik: gövdenin yukarı en çok eğimi (derece); uyum: gövdenin yola uyma oranı. havalan: kalkışta sık çırpar, 0,85 sn'de hızlanır.
    suzul=(a, b): uçuşun a–b saniyeleri arasında kanat açık süzülür (kuş başına 0,25 sn kayar)"""
    g, k1, k2 = sp_guvercin()
    kat.kus = True                      # bulut_yerlestir: kuş katmanı (yukarı ek pay uygulanmaz)
    r = np.random.default_rng(seed)
    for i in range(n):
        gec = ara[i] if isinstance(ara, (tuple, list)) else i * ara; T = t1 - t0; f0 = float(r.random()); per = 0.33 + 0.03 * float(r.random())
        ts = np.linspace(0, T, 400); d = ts[1]
        suz = (lambda q: 0.0) if suzul is None else (lambda q, a=suzul[0] + 0.25 * i, b=suzul[1] + 0.25 * i: smooth((q - a) / 0.28) * (1 - smooth((q - b) / 0.22)))
        hz = np.array([(lerp(0.42, 1, smooth(q / 0.85)) if havalan else 1.0) * (1 - 0.1 * suz(q)) for q in ts])
        pr = np.array([lerp(0.25, per, smooth(q / 1.1)) if havalan else per for q in ts])
        U = np.r_[0, np.cumsum((hz[1:] + hz[:-1]) / 2 * d)]; U /= U[-1]; F = f0 + np.r_[0, np.cumsum((1 / pr[1:] + 1 / pr[:-1]) / 2 * d)]
        q_ = lambda t, gec=gec: klamp(t - t0 - gec, 0.0, T)
        uf = lambda t, U=U, q_=q_, ts=ts: float(np.interp(q_(t), ts, U))
        fz = lambda t, F=F, q_=q_, ts=ts: float(np.interp(q_(t), ts, F))
        gn = lambda t, suz=suz, q_=q_: 1 - suz(q_(t))
        def yon(t, i=i, uf=uf):
            u = uf(t); a = yol_fn(max(0.0, u - 0.02), i); b = yol_fn(min(1.0, u + 0.02), i)
            dx, dy = b[0] - a[0], b[1] - a[1]
            if abs(dx) + abs(dy) < 1e-6: return 0.0
            return klamp(uyum * math.degrees(math.atan2(dy, abs(dx))), -dik, 30) * (-1 if flip else 1)
        fi = lambda v, t, gc=0.0, fz=fz, gn=gn: lerp(17 - 9 * v + 2 * math.sin(2 * math.pi * t / 1.3), 10 + 60 * math.cos(2 * math.pi * (fz(t) + gc) - 1.05 * v), gn(t))
        ses_kayit(tur='kus', kat=kat, t0=t0 + gec, t1=t1 + gec, faz=fz, kanat=gn, yer=lambda t, i=i, uf=uf: yol_fn(uf(t), i))
        k = Dugum(x=lambda t, i=i, uf=uf: yol_fn(uf(t), i)[0], y=lambda t, i=i, uf=uf, fz=fz, gn=gn: yol_fn(uf(t), i)[1] + 3.2 * gn(t) * math.sin(2 * math.pi * fz(t) - 0.6),
                  rot=yon, sc=sc * r.uniform(0.9, 1.08), flip=flip, t0=t0 + gec - 0.01, t1=t1 + gec + kal)
        k.ekle(Orgu(k2, _kanat_buk(lambda v, t, fi=fi: fi(v, t, -0.04) * 0.92), nx=6, ny=14, x=1.5, y=-5.5), Dugum(g), Orgu(k1, _kanat_buk(fi), nx=6, ny=14, x=-2, y=-4))
        kat.ekle(k)

# ---------------------------------------------------------------- gül: tomurcuktan açılış
def _gul_parca(s, seed, sap, res):
    """açık haldeki `gul` çiziminin ayrı ayrı oynayan parçaları (aynı ölçü, aynı çizim)"""
    faz = np.random.default_rng(seed).uniform(0, 1.0); r = np.random.default_rng(seed)
    P = lambda ad, f, x0, y0, x1, y1: onbellek(f'gulp_{s}_{seed}_{sap}_{ad}', lambda: parca(f, x0 * s, y0 * s, x1 * s, y1 * s, res, (0, 0), seed + len(ad) + 7, perdah=0.012))
    boy = [1.02 * (1 + r.normal(0, 0.04)) for _ in range(2)]; ac = [0.98 + r.normal(0, 0.05) for _ in range(2)]
    d = dict(sap=P('sap', lambda k: _sap(k, 0, 0, s * sap, s * 0.10), -0.2, -(sap + 0.06), 0.2, 0.04))
    d['yap'] = [P(f'yap{i}', lambda k, i=i, sg=sg: yaprak(k, 0, 0, s * boy[i], -math.pi / 2 + sg * ac[i], s * 0.42), -1.3, -1.1, 1.3, 0.4) for i, sg in enumerate((-1, 1))]
    d['canak'] = [P(f'can{i}', lambda k, sg=sg: canak_yapragi(k, 0, 0, s, sg), -0.7, -0.4, 0.7, 0.6) for i, sg in enumerate((-1, 1))]
    def ic(k): gul_halka(k, 0, 0, s, 2, faz); gul_ozu(k, 0, 0, s, faz)
    d['bas'] = [P('h0', lambda k: gul_halka(k, 0, 0, s, 0, faz), -0.72, -0.72, 0.72, 0.72), P('h1', lambda k: gul_halka(k, 0, 0, s, 1, faz), -0.72, -0.72, 0.72, 0.72), P('h2', ic, -0.5, -0.5, 0.5, 0.5)]
    return d

def tasip_otur(u, k=1.55):
    """0→1; sonda k'ye göre hafifçe taşıp oturur (k 1,1 → %3; 1,35 → %6)"""
    u = klamp(u); v = u - 1; return 1 + (k + 1) * v ** 3 + k * v ** 2
def yavasla(u): u = klamp(u); return 1 - (1 - u) ** 3

def sp_gul_sap(s, sap, seed):
    """sapının boyu verilen açık gül (yan yana güller aynı boyda dizilmesin)"""
    return onbellek(f'gul_sap_{s}_{sap:.2f}_{seed}', lambda: parca(lambda k: gul(k, 0, 0, s, seed=seed, sap=sap), -1.7 * s, -(sap + 1.35) * s, 1.7 * s, 0.2 * s, 2.2, (0, 0), seed + 70, perdah=0.012))
def gul_acilisi(kat, t0, x, y, s=14, seed=0, kisa=False, hiz=None, sap=None):
    """gül: sap tomurcukla uzar, yapraklar iki yana açılır, taç içten dışa katman katman açılır, baş hafifçe sallanıp oturur; sonra rüzgârla salınır.
    t0 < 0: baştan açık. kisa: uzak sıraların biraz daha uzun saplı küçük gülü. hiz: büyük güller 0,85; küçükler 1,3"""
    faz = np.random.default_rng(seed).random()
    if t0 < 0:
        sp = sp_gul_kisa(s, seed % 4) if kisa else sp_gul_sap(s, sap, seed % 4) if sap else sp_cicek('gul', s, seed % 3 + 30)
        kat.ekle(Dugum(sp, x=x, y=y, rot=lambda t: 2.0 * math.sin(2 * math.pi * (t / 2.8 + faz)))); return
    ses_kayit(tur='gul', kat=kat, t=t0, x=x, y=y - s, s=s)
    sap = sap or (1.05 if kisa else 0.95); hiz = hiz or (0.85 if s >= 20 else 1.3); P = _gul_parca(s, seed % 4, sap, 3.0 if s < 20 else 2.0); yon = 1 if seed % 2 else -1
    q = lambda t: (t - t0) * hiz
    boy = lambda t: 0.0 if q(t) <= 0 else tasip_otur(q(t) / 0.26, 1.1)
    acik = lambda t: tasip_otur((q(t) - 0.16) / 0.36, 1.2)
    def sal(t):
        v = q(t)
        if v <= 0: return 0.0
        w = max(0.0, v - 0.10); return yon * 5.0 * math.exp(-w / 0.24) * math.sin(2 * math.pi * w / 0.62) + smooth((v - 0.4) / 0.8) * 2.0 * math.sin(2 * math.pi * (t / 2.8 + faz))
    kok = Dugum(x=x, y=y, t0=t0, rot=sal)
    for i, sg in enumerate((-1, 1)):                              # yapraklar: sapa yaslı doğar, iki yana açılır
        d = 0.10 + 0.04 * i
        kok.ekle(Dugum(P['yap'][i], y=lambda t, i=i: -s * (0.12, 0.15)[i] * boy(t), rot=lambda t, sg=sg, d=d: -sg * 46 * (1 - tasip_otur((q(t) - d) / 0.30, 1.4)),
                       sc=lambda t, d=d: yavasla((q(t) - d + 0.04) / 0.20)))
    kok.ekle(Dugum(P['sap'], sy=boy, sx=lambda t: 0.55 + 0.45 * yavasla(q(t) / 0.3)))
    for i, sg in enumerate((-1, 1)):                              # çanak yaprakları tomurcuğu sarar, taç açılırken aşağı kıvrılır
        kok.ekle(Dugum(P['canak'][i], y=lambda t: -s * (sap + 0.11 * acik(t)) * boy(t), rot=lambda t, sg=sg: -sg * 104 * (1 - tasip_otur((q(t) - 0.14) / 0.34, 1.2)),
                       sc=lambda t: yavasla(q(t) / 0.12) * (0.80 + 0.20 * acik(t))))
    bas = Dugum(y=lambda t: -s * (sap + 0.24 + 0.21 * acik(t)) * boy(t), rot=lambda t: 0.6 * sal(t - 0.05) if q(t) > 0.05 else 0.0)
    for sp, d, sure, ilk, dn, k_ in zip(P['bas'], (0.18, 0.14, 0.10), (0.36, 0.32, 0.26), (0.34, 0.46, 0.76), (34, 22, 10), (1.35, 1.2, 1.0)):
        ol = lambda t, d=d, sure=sure, ilk=ilk, k_=k_: yavasla(q(t) / 0.09) * (ilk + (1 - ilk) * tasip_otur((q(t) - d) / sure, k_))
        e = lambda t, d=d, sure=sure: yavasla((q(t) - d) / sure)
        bas.ekle(Dugum(sp, sx=lambda t, ol=ol, e=e: ol(t) * (0.78 + 0.22 * e(t)), sy=lambda t, ol=ol, e=e: ol(t) * (1.16 - 0.16 * e(t)), rot=lambda t, e=e, dn=dn: -yon * dn * (1 - e(t))))
    kat.ekle(kok.ekle(bas) or kok)

# ---------------------------------------------------------------- kapı kanadı
def kanat_aci(t, t0, gec=0.0):
    """derece: önce mandal payı (6°, 0,12 sn), sonra ağır savrulma (80°, ~1 sn), sonunda 1,6° taşıp oturur; gec: kanadın öbürüne göre gecikmesi"""
    q = t - gec - t0
    a = 6.0 * smooth(q / 0.12) + 74.0 * yolculuk_u(q, 0.08, 1.04, 0.32, 0.50)
    return a + (0.0 if q < 0.98 else 1.6 * math.exp(-(q - 0.98) / 0.16) * math.sin(2 * math.pi * (q - 0.98) / 0.55))
def kanat_dugumu(sp, x, y, aci):
    """menteşesinden içeri dönen kanat: genişliği cos(açı) ile daralır, döndükçe gölgeye girer"""
    def f(cv, t, a):
        th = math.radians(aci(t)); k = 1 - 0.34 * math.sin(th) ** 1.2
        p = skia.Paint(AntiAlias=True, ColorFilter=skia.ColorFilters.Blend(skia.Color4f(k, k * 0.985, k * 0.96, 1).toColor(), skia.BlendMode.kModulate))
        cv.save(); cv.scale(math.cos(th) / sp.res, 1 / sp.res); cv.drawImage(sp.img, (sp.ox - sp.pivot[0]) * sp.res, (sp.oy - sp.pivot[1]) * sp.res, SAMP, p); cv.restore()
    return Dugum(x=x, y=y, ciz=f)
