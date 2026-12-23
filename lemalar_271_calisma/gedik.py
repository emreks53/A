# Taş yolda açılan gedik (p10): derz hizasında basamaklı kırık kenar, kalınlığı olan bloklar, eğimli ıslak toprak, moloz.
# Yama bölgesi baştan beri bu taşlarla çizilir; düşen taşlar yerinden oynadığında kopukluk görünmez.
import math, numpy as np
from firca import Tv, hx, kar, ramp, gur, ss, serit, egri
from kat import kat
from motor import ease, ease_io, ease_out, lerp
from parca import Par, Yer, _halka
XA, XB = 1352, 1696
SATIR = [   # (ad, y0, y1, derzler, düşen aralık)
    ('r1', 1000.0, 1016.7, (1352, 1404, 1462, 1524, 1580, 1640, 1696), (1, 5)),
    ('r2', 1016.7, 1037.2, (1352, 1388, 1462, 1540, 1612, 1662, 1696), (1, 5)),
    ('r3', 1037.2, 1062.0, (1352, 1420, 1518, 1628, 1696), (1, 3)),
    ('w1', 1064.0, 1090.0, (1352, 1396, 1478, 1568, 1650, 1696), (1, 4)),
    ('w2', 1090.0, 1116.0, (1352, 1432, 1524, 1610, 1696), (1, 3)),
    ('w3', 1116.0, 1142.0, (1352, 1460, 1562, 1640, 1696), (9, 9))]
KAL = 24          # döşeme taşının kalınlığı (ön yüz)
TOPRAK = [(0, '#14100D'), (.25, '#2C2119'), (.5, '#4E3A2A'), (.75, '#78593C'), (1, '#A9875E')]

def tas_yuz(tv, x0, x1, ya, yb, P, k, r):
    """Döşeme taşı: üst yüz + önde kalınlık yüzü (öndeki sıra bunu gizler)."""
    w = x1 - x0; h = yb - ya; j = lambda a: r.uniform(-a, a)
    O = np.array([(x0 + 1.5, yb - 3), (x1 - 1.5, yb - 3), (x1 - 2.5 + j(1), yb + KAL + j(2)), (x0 + w * .5, yb + KAL + 1 + j(2)), (x0 + 2.5 + j(1), yb + KAL + j(2))]); N = tv.poli(O); tv.doldur(N, ramp(np.array([k - .30]), P['tas'])[0]); n = 12
    X = r.uniform(x0, x1, n); Y = r.uniform(yb, yb + KAL, n); tv.dab('yassi', X, Y, r.uniform(16, 38, n), r.uniform(4, 8, n), r.normal(0, .08, n), renk=ramp(np.clip(k - .26 - .16 * (Y - yb) / KAL + r.normal(0, .04, n), 0, 1), P['tas']), kil=.07, maske=N)
    tv.doldur(tv.poli(np.array([(x0 - .4, ya - .4), (x1 + .4, ya - .4), (x1 + .4, yb + .6), (x0 - .4, yb + .6)])), ramp(np.array([.05]), P['tas'])[0])
    C = np.array([(x0 + 2, ya + 3), (x0 + w * .5, ya + 1.6), (x1 - 2, ya + 3), (x1 - 1, yb - 2.5), (x0 + w * .5, yb - 1.4), (x0 + 1, yb - 2.5)]); N = tv.poli(C); tv.doldur(N, ramp(np.array([k]), P['tas'])[0]); n = 14; X = r.uniform(x0, x1, n); Y = r.uniform(ya, yb, n)
    tv.dab('yassi', X, Y, r.uniform(18, 46, n), r.uniform(4, 9, n), r.normal(0, .06, n), renk=ramp(np.clip(k + .16 * (.5 - (Y - ya) / h) + r.normal(0, .05, n), 0, 1), P['tas']), kil=.07, maske=N); tv.dab('kuru', x0 + w * .5, ya + 3.4, w * .9, 3.2, 0, renk=ramp(np.array([.97]), P['tas']), al=.75, maske=N); tv.dab('yassi', x0 + w * .5, yb - 2.6, w * .95, 3, 0, renk=ramp(np.array([.12]), P['tas']), al=.6, maske=N)
def tas_duvar(tv, x0, x1, ya, yb, P, v, r):
    """Rıhtım duvarı taşı: yuvarlak köşeli, ışığı sağ üstten alan blok."""
    w = x1 - x0; tv.doldur(tv.poli(np.array([(x0 - .5, ya - .5), (x1 + .5, ya - .5), (x1 + .5, yb + .5), (x0 - .5, yb + .5)])), ramp(np.array([.05]), P['tas'])[0]); c = 5.0
    C = np.array([(x0 + c, ya + 1.5), (x1 - c, ya + 1.5 + r.uniform(-.6, .8)), (x1 - 1.5, ya + c), (x1 - 1.5 + r.uniform(-1, .5), yb - c), (x1 - c - 1, yb - 1.4), (x0 + c, yb - 1.4 + r.uniform(-.8, .4)), (x0 + 1.4, yb - c), (x0 + 1.4 + r.uniform(-.5, 1), ya + c)]); N = tv.poli(C); tv.doldur(N, ramp(np.array([v]), P['tas'])[0]); n = 16; X = r.uniform(x0, x1, n); Y = r.uniform(ya, yb, n); q = (Y - ya) / (yb - ya)
    tv.dab('yassi', X, Y, r.uniform(18, 44, n), r.uniform(5, 9, n), r.normal(0, .10, n), renk=ramp(np.clip(v + .24 * (.45 - q) + .07 * (X - x0) / w + r.normal(0, .045, n), 0, 1), P['tas']), kil=.08, maske=N); tv.dab('kuru', x0 + w * .55, ya + 4.2, w * .78, 4.2, 0, renk=ramp(np.array([min(1, v + .34)]), P['tas']), al=.6, maske=N)
def _tek(ad, x0, x1, ya, yb, P, i):
    r = np.random.default_rng(400 + i); T = lambda tv: tas_yuz(tv, x0, x1, ya, yb, P, .50 + .10 * int(ad[1]) - .10 + r.uniform(-.09, .09), r) if ad[0] == 'r' else tas_duvar(tv, x0, x1, ya, yb, P, (.36, .29, .22)[int(ad[1]) - 1] + r.uniform(-.07, .07), r); return T
def oyuk(tv, P):
    """Kırığın içi: arkada aydınlık toprak kesiti, öne doğru kepçe gibi inen ıslak yamaç, dipte moloz; üstte sarkan ot ve kökler."""
    r = np.random.default_rng(77); x, y = tv.XY(); tv.doldur(tv.poli(np.array([(XA + 10, 999), (XB - 10, 999), (XB - 10, 1150), (XA + 10, 1150)])), hx('#2A1F18')); xa, xb = 1388, 1662; vf = lambda X, Y: np.clip(.70 - .50 * ss((Y - 1000) / 112, .02, .80) - .22 * ss((X - xa) / (xb - xa), .62, 1.0) + .07 * (1 - ss((X - xa) / (xb - xa), 0, .4)) + .15 * gur(X, Y, 17, 5, 3), 0, 1)
    for n, l, w in ((900, (20, 44), (8, 15)), (1500, (12, 28), (4, 8))):
        X = r.uniform(XA + 8, XB - 8, n); Y = r.uniform(998, 1150, n); s = (X - (xa + xb) / 2) / 137; tv.dab('yassi', X, Y, r.uniform(*l, n), r.uniform(*w, n), np.pi / 2 + .75 * s + r.normal(0, .30, n), renk=ramp(np.clip(vf(X, Y) + r.normal(0, .05, n), 0, 1), TOPRAK), kil=.10, al=.95, maske=(y > 998.5).astype(np.float32) * np.ones_like(x, dtype=np.float32))
    for i in range(7):      # kökler
        x0 = r.uniform(1412, 1634); L = r.uniform(16, 44); Q = egri([(x0, 1000), (x0 + r.uniform(-5, 5), 1000 + L * .5), (x0 + r.uniform(-13, 13), 1000 + L)], 14); tv.doldur(tv.poli(serit(Q, np.linspace(2.6, .7, len(Q)))[0]), hx('#3A2618'), .9)
    m = 26; X = np.concatenate([r.normal(1424, 20, m // 3), r.normal(1622, 20, m // 3), r.uniform(1420, 1630, m - 2 * (m // 3))]); Y = np.clip(1108 - np.abs(r.normal(0, 24, m)), 1040, 1112); s = np.argsort(Y); X, Y = X[s], Y[s]; B = r.uniform(13, 40, m) * (.6 + .5 * (Y - 1040) / 70); v = r.uniform(.28, .56, m)
    tv.dab('leke', X - 3, Y + B * .32, B * 1.35, B * .6, 0, renk=hx('#120D0A'), al=.6); tv.dab('tas', X, Y, B, B * .74, r.uniform(-.4, .4, m), c0=ramp(v - .24, P['tas']), c1=ramp(v + .30, P['tas']))
    n = 40; X = r.uniform(1396, 1652, n); B = r.uniform(13, 26, n); q = r.uniform(.25, .6, n); tv.dab('leke', X, np.full(n, 1003.0), r.uniform(18, 34, n), 8, 0, renk=ramp(np.full(n, .12), P['cayir']), al=.8); tv.dab('ot', X, 1004 + r.uniform(-2, 3, n), B, B * .85, r.normal(0, .25, n), c0=ramp(q - .2, P['cayir']), c1=ramp(q + .18, P['cayir']), piv=(.5, .97))
def yuzey(X): return X
class Gedik:
    def __init__(s, PG, PF, kara, t0=86.55):
        s.kara = kara; s.t0 = t0; s.KENAR, s.TASLAR, s.VUR = [], [], []; bir = lambda t: 1.0; r = np.random.default_rng(12)
        s.OYUK = [kat('p10_oyuk_g', lambda tv: oyuk(tv, PG), (XA, 984, XB, 1152), 1.7, 5), kat('p10_oyuk_f', lambda tv: oyuk(tv, PF), (XA, 984, XB, 1152), 1.7, 5)]
        s.OYUK[0].gorunur = s.OYUK[1].gorunur = (t0 - .1, 999); s.OYUK[1].anim = lambda t: dict(alpha=kara(t)); no = 0; ORTA = 1522
        for ad, ya, yb, D, (d0, d1) in SATIR:
            ka = []
            for i in range(len(D) - 1):
                no += 1; x0, x1 = D[i], D[i + 1]; dusen = d0 <= i < d1; kutu = (x0 - 3, ya - 3, x1 + 3, yb + KAL + 5)
                if not dusen: ka.append((x0, x1, no)); continue
                cx, cy = (x0 + x1) / 2, (ya + yb) / 2; sira = dict(w2=0, w1=.10, r3=.24, r2=.38, r1=.50)[ad]; tb = t0 + .10 + sira + .26 * abs(cx - ORTA) / 120 + r.uniform(0, .05); sg = 1 if cx > ORTA + 14 else -1; vr = r.uniform(26, 58) * -sg; vx = -sg * r.uniform(8, 34); g = 1250.0; ys = 1108 - (yb if ad[0] == 'w' else yb + 6); tv_ = math.sqrt(2 * max(8, ys) / g); s.VUR.append((tb + tv_, cx + vx * tv_, x1 - x0))
                def an(t, tb=tb, vr=vr, vx=vx, cx=cx, cy=cy, sg=sg):
                    h = ease((t - tb + .22) / .22); u = max(0.0, t - tb); return None if .5 * g * u * u > 210 else dict(dx=vx * u, dy=3.0 * h + .5 * g * u * u, rot=-sg * 2.2 * h + vr * (u * 2.1) ** 1.25, px=cx, py=cy)
                for ik, P, al in (('g', PG, bir), ('f', PF, kara)):
                    q = kat(f'p10_tas_{ik}_{ad}{i}', _tek(ad, x0, x1, ya, yb, P, no), kutu, 1.8, no); q.anim = (lambda an, al: lambda t: (lambda d: None if d is None else dict(d, alpha=al(t)))(an(t)))(an, al); s.TASLAR.append((ad, q))
            for ik, P, al in (('g', PG, bir), ('f', PF, kara)):
                def ciz(tv, ka=ka, ad=ad, ya=ya, yb=yb, P=P):
                    for x0, x1, n_ in ka:
                        _tek(ad, x0, x1, ya, yb, P, n_)(tv); rr = np.random.default_rng(n_)
                        if x1 < ORTA and ad != 'w3':      # sol kenar: ışık alan kırık yüz
                            tv.doldur(tv.poli(np.array([(x1 - 1, ya + 2), (x1 + 4 + rr.uniform(-1, 2), ya + 5), (x1 + 3 + rr.uniform(-1, 3), yb + 2), (x1 - 1, yb)])), ramp(np.array([.60]), P['tas'])[0])
                        if x0 > ORTA and ad != 'w3':      # sağ kenar: gölgede kalan kalınlık yüzü
                            tv.doldur(tv.poli(np.array([(x0 + 1, ya + 1), (x0 - 7 + rr.uniform(-2, 2), ya + 6), (x0 - 6 + rr.uniform(-3, 2), yb + 3), (x0 + 1, yb)])), ramp(np.array([.13]), P['tas'])[0])
                q = kat(f'p10_kenar_{ik}_{ad}', ciz, (XA - 1, ya - 3, XB + 1, yb + KAL + 5), 1.7, 60 + int(ad[1]))
                if ik == 'f': q.anim = lambda t: dict(alpha=kara(t))
                s.KENAR.append((ad, q))
        s.VUR.sort()
    def katmanlar(s):
        """Arka sıradan öne: her sırada kalan taşlar + düşenler."""
        L = []
        for ad in ('r1', 'r2', 'r3', 'w3', 'w2', 'w1'): L += [q for a, q in s.KENAR if a == ad] + [q for a, q in s.TASLAR if a == ad]
        return L
    def sicrama(s, yuz):
        """Suya düşen taşların halkası, yırtık kenarlı su perdesi ve hız yönüne uzayan damlaları."""
        K = [Par('leke', i, '#A6CBDB', '#E6F3F6') for i in range(5)]; KY = [Par('kuru', i, '#B4D2DE', '#E2F0F3') for i in range(6)]; ton = lambda t: (lambda k: (lerp(1, .74, k), lerp(1, .69, k), lerp(1, .61, k)))(s.kara(t))
        def ek(out, t, *a): o = Yer(*a); o.ton = ton; out.append((o, t))
        def f(t):
            out = []
            for i, (b, x, w) in enumerate(s.VUR):
                u = t - b
                if not 0 < u < 1.1: continue
                y0 = float(yuz(np.array([x]), t)[0]) + 5; k = u / 1.1; r = np.random.default_rng(300 + i)
                ek(out, t, _halka(), x, y0 + 3, (.6 * w + 120 * ease_out(k, 2)), 0, 1, .16, .36 * (1 - k))
                for j in range(3): ek(out, t, KY[(i + j) % 6], x + r.uniform(-.55, .55) * w * (1 + k), y0 + r.uniform(0, 7), r.uniform(26, 52) * (1 + .5 * k), r.uniform(-5, 5), 1, .10, .50 * (1 - k) ** 1.5)
                for j in range(3):      # taç: kısa ömürlü, yelpaze gibi açılan ince su perdesi
                    e = (j - 1) * .5 + r.uniform(-.14, .14); h = r.uniform(30, 54) * (1 - .25 * abs(j - 1)); d = r.uniform(.40, .52); q = u / d
                    if q < 1: yk = h * math.sin(math.pi * min(1, q * .92 + .08)) ** .8; ek(out, t, KY[(i * 3 + j) % 6], x + e * w * (.55 + .5 * q), y0 + 2 - yk * .42, max(5, yk), -90 + 34 * e + 14 * e * q, 1, .52 + .25 * q, .52 * (1 - q) ** .8)
                for j in range(20):
                    v = r.uniform(90, 350) * (.75 + .25 * (j % 3 == 0)); q = r.normal(0, 62) * (.5 + v / 500); x_ = x + q * u + r.uniform(-.32, .32) * w; y = y0 - v * u + 520 * u * u; B = 2.0 + 5.8 * r.random() ** 2.6; om = r.uniform(.56, .70); a0 = r.uniform(.45, .85)
                    if y < y0 + 1 and u < om: vy = -v + 1040 * u; hz = math.hypot(q, vy); ek(out, t, K[j % 5], x_, y, B * (1 + 1.1 * min(1, hz / 300)), math.degrees(math.atan2(vy, q)), 1, lerp(.74, .38, min(1, hz / 260)), max(.12, a0 * (1 - .55 * u / om)) * min(1, (om - u) / .10))
            return out
        return f

def oyuk_uzak(tv, g0, g1, P, y0=1000, y1=1072):
    """Geniş planda (p11) gediğin içi."""
    r = np.random.default_rng(78); tv.doldur(tv.poli(np.array([(g0 - 8, y0 - .5), (g1 + 8, y0 - .5), (g1 + 8, y1), (g0 - 8, y1)])), hx('#2A1F18')); n = 900; X = r.uniform(g0 - 8, g1 + 8, n); Y = r.uniform(y0, y1, n); u = (X - g0) / (g1 - g0)
    v = np.clip(.68 - .50 * ss((Y - y0) / 60, .02, .8) - .20 * ss(u, .62, 1) + .14 * gur(X, Y, 9, 5, 3), 0, 1); tv.dab('yassi', X, Y, r.uniform(7, 16, n), r.uniform(3, 6, n), np.pi / 2 + .7 * (u - .5) * 2 + r.normal(0, .3, n), renk=ramp(v, TOPRAK), kil=.10)
    m = 14; X = r.uniform(g0 + 4, g1 - 4, m); Y = np.sort(r.uniform(1030, 1062, m)); B = r.uniform(6, 15, m); v = r.uniform(.25, .5, m); tv.dab('tas', X, Y, B, B * .7, r.uniform(-.4, .4, m), c0=ramp(v - .22, P['tas']), c1=ramp(v + .28, P['tas']))
    n = 22; X = r.uniform(g0, g1, n); B = r.uniform(7, 13, n); q = r.uniform(.2, .5, n); tv.dab('ot', X, np.full(n, y0 + 2.0), B, B * .8, r.normal(0, .25, n), c0=ramp(q - .18, P['cayir']), c1=ramp(q + .16, P['cayir']), piv=(.5, .97))
def kenar_uzak(tv, g0, g1, P):
    """Geniş planda gediğin basamaklı kırık kenarları (suyun önünde durur)."""
    r = np.random.default_rng(79); S = [(1000, 1010.8, 6, -5, 'r1'), (1010.8, 1024, -5, 7, 'r2'), (1024, 1040, 10, -9, 'r3'), (1041, 1054, -1, 4, 'w1'), (1054, 1067, 13, -12, 'w2'), (1067, 1080, 2, -2, 'w3')]
    for ya, yb, a, b, ad in S:
        for x0, x1, sol in ((g0 + a - r.uniform(26, 38), g0 + a, 1), (g1 + b, g1 + b + r.uniform(26, 38), 0)):
            i = int(ad[1]); t = tv.pencere(x0 - 6, ya - 3, x1 + 6, yb + 9)
            if t is None: continue
            t.doldur(t.poli(np.array([(x0 - .3, ya - .3), (x1 + .3, ya - .3), (x1 + .3, yb + .5), (x0 - .3, yb + .5)])), ramp(np.array([.05]), P['tas'])[0]); k = (.50 + .10 * i - .10 if ad[0] == 'r' else (.34, .27, .20)[i - 1]) + r.uniform(-.07, .07); C = np.array([(x0 + 1.4, ya + 1.2), (x1 - 1.4, ya + 1.0), (x1 - .8, yb - 1.4), (x0 + .8, yb - 1.4)]); N = t.poli(C); t.doldur(N, ramp(np.array([k]), P['tas'])[0]); n = 9; X = r.uniform(x0, x1, n); Y = r.uniform(ya, yb, n)
            t.dab('yassi', X, Y, r.uniform(9, 22, n), r.uniform(2, 4.4, n), r.normal(0, .07, n), renk=ramp(np.clip(k + .18 * (.5 - (Y - ya) / (yb - ya)) + r.normal(0, .045, n), 0, 1), P['tas']), kil=.07, maske=N); t.dab('kuru', (x0 + x1) / 2, ya + 2.2, (x1 - x0) * .85, 2, 0, renk=ramp(np.array([min(1, k + .36)]), P['tas']), al=.65, maske=N)
            if sol: t.doldur(t.poli(np.array([(x1 - .6, ya + 1), (x1 + 2.2, ya + 2.4), (x1 + 1.6, yb + .8), (x1 - .6, yb)])), ramp(np.array([.58]), P['tas'])[0])
            else: t.doldur(t.poli(np.array([(x0 + .6, ya + .6), (x0 - 3.6, ya + 3), (x0 - 3, yb + 1.4), (x0 + .6, yb)])), ramp(np.array([.13]), P['tas'])[0])
