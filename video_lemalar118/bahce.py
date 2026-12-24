# bahce.py — ön plan bitkileri: öbekli çayır, tarhlar, gül tepeleri ve kıvrımlı yollar
import os, json, math, numpy as np, skia
from dunya import *
from ogeler import _egri, _sap

# ---------------------------------------------------------------- rüzgâr: çayırdan soldan sağa geçen yumuşak dalga
RUZGAR_BOY, RUZGAR_PER = 980.0, 2.1
def ruzgar(x, r, amp=2.4, per=RUZGAR_PER):
    """x'teki bitkinin eğilme açısı (derece): komşular birbirini izler, her bitkinin küçük bir sapması vardır"""
    f, g, a = -x / RUZGAR_BOY + r.uniform(-0.10, 0.10), r.random(), amp * r.uniform(0.88, 1.12)
    return lambda t: a * (0.80 * math.sin(2 * math.pi * (t / per + f)) + 0.20 * math.sin(2 * math.pi * (t / (per * 0.58) + g)))

def egilen(sp, x, y, aci, sc=1.0, flip=False):
    """dibi yerinde kalan, başa doğru artan eğilme (bütün parça dönmez, sap bükülür)"""
    H = 0.72 * max(1.0, -sp.oy + sp.pivot[1])                        # en üst başların boyu: aci, başın dibe göre yatma açısıdır
    def bk(X, Y, t):
        v = np.clip((sp.pivot[1] - Y) / H, 0, 1.4); a = math.radians(aci(t)) * (-1 if flip else 1)
        d = H * math.sin(a) * v ** 1.45
        return X + d, Y + 0.5 * abs(d) * abs(math.sin(a)) * v
    return Orgu(sp, bk, nx=3, ny=7, x=x, y=y, sc=sc, flip=flip)

# ---------------------------------------------------------------- öbek: tek türden birkaç çiçek, dipte geniş yapraklar ve ot
# baş merkezleri (s katı; arkadan öne) — hiçbir baş ötekine binmez
OBEK = [
    [(0.05, -3.05), (-0.98, -2.42), (1.06, -2.50), (-1.42, -1.28), (1.46, -1.40)],
    [(-0.34, -3.12), (0.82, -2.52), (-1.16, -1.92), (1.34, -1.30)],
    [(0.30, -2.86), (-0.80, -2.14), (1.12, -1.70)],
    [(0.00, -3.28), (-1.06, -2.70), (1.10, -2.76), (-1.66, -1.58), (1.70, -1.66), (0.12, -1.96)],
]
# sümbülün başı uzun bir başaktır (~1,45 s): aynı dizilişler onda biraz daha açık durur, başaklar birbirine kaynaşmaz
OBEK_SUMBUL = [
    [(0.05, -3.30), (-1.04, -2.58), (1.12, -2.68), (-1.70, -1.12), (1.76, -1.22)],
    [(-0.34, -3.24), (0.90, -2.68), (-1.26, -1.90), (1.60, -1.20)],
    [(0.30, -2.98), (-0.86, -2.16), (1.24, -1.62)],
    [(0.00, -3.52), (-1.10, -2.84), (1.14, -2.90), (-1.82, -1.36), (1.86, -1.44), (0.06, -1.84)],
]
GONCA = {'gul': ('#D9607F', '#B23457', '#F0A3B4', (122, 24, 46, 220)), 'beyaz_gul': ('#F3D3D6', '#DE9AA3', '#FFFFFF', (160, 80, 92, 210)), 'lale': ('kirmizi', '#A9352D', '#DB6355', (110, 24, 24, 220))}
GONCA_YER = {1: (1.62, -2.30), 2: (-1.52, -1.32)}      # öbek dizilişi → yan daldaki goncanın dibi (s katı)
def _gonca(k, x, y, s, a, tur='lale'):
    c, sn = math.cos(a), math.sin(a)
    p = yumusak_yol([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in [(0, 0.02), (-0.27, -0.24), (-0.22, -0.62), (0.02, -0.92), (0.24, -0.60), (0.27, -0.22)]], True, 0.5)
    ana, koyu, acik, kn = GONCA[tur]
    k.boya(p, ana, mod='dikey', vurus_w=max(1.0, s * 0.14), sapma=0.07, yogunluk=1.8, uzunluk=(2, 4), koyu=koyu, acik=acik, seyrek=0.12)
    k.cizgi(p, kn, w=max(0.5, s * 0.05))
    for sg in (-1, 1): yaprak(k, x, y, s * 0.62, a - math.pi / 2 + sg * 0.62, s * 0.26, bukum=0.3)

def _obek_yer(tur, s, d, seed, ciz=True):
    """başların merkezi, sap yolları ve başların eğimi (gövde ile başlar ayrı çizildiğinde de aynı yerde). ciz=False: yerleştirmenin ilk turunda bütün türler için ortak diziliş"""
    r = np.random.default_rng((seed, 77, d)); en = 0.90 if tur == 'lale' else (1.04 if tur == 'karanfil' else 1.0); out = []
    for hx, hy in (OBEK_SUMBUL if ciz and tur == 'sumbul' else OBEK)[d]:
        hx, hy = hx * en * s + r.normal(0, 0.03 * s), hy * s + r.normal(0, 0.04 * s); kx = hx * 0.16
        out.append((hx, hy, 0.8 * math.atan2(hx - kx - hx * 0.10, -(hy - hy * 0.62)), _egri((kx, 0), (kx + hx * 0.10, hy * 0.62), (hx, hy), 12)))
    return out

def _obek_bas(k, tur, s, hx, hy, eg, sd):
    if tur == 'sumbul': sumbul_basi(k, hx, hy, s, eg * 0.7, sd); return
    dip = hy + (0.45 if 'gul' in tur else 0.50 if tur == 'lale' else 0.34) * s
    CICEKLER[tur](k, hx - math.sin(eg) * (dip - hy) if tur == 'lale' else hx, dip, s, egim=eg if 'gul' not in tur else 0.0, sapli=False, seed=sd)

def obek_ciz(k, tur, s, d, seed, bas=True):
    """bas=False: yalnız sap ve yapraklar (başları ayrı açılan salavat gülü öbeği)"""
    r = np.random.default_rng(seed); yer = _obek_yer(tur, s, d, seed)
    g = skia.Path(); g.addOval(skia.Rect(-1.75 * s, -0.20 * s, 1.85 * s, 0.26 * s))      # yerdeki yumuşak gölge: öbek çayıra oturur
    k.c.drawPath(g, skia.Paint(AntiAlias=True, Color=col((28, 74, 44, 74)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s * 0.12)))
    cimen_obegi(k, -1.28 * s, 0.02 * s, s * 0.62, seed=seed); cimen_obegi(k, 1.32 * s, 0.03 * s, s * 0.56, seed=seed + 1)
    for a, L in ((-1.22, 1.62), (1.20, 1.55), (-0.70, 1.86), (0.74, 1.78)):                      # arkadaki yapraklar
        yaprak(k, 0.16 * s * np.sign(a), -0.04 * s, s * L * r.uniform(0.92, 1.06), -math.pi / 2 + a + r.normal(0, 0.05), s * 0.46, bukum=0.36)
    for hx, hy, eg, pts in yer:
        w = s * 0.105
        k.doldur(serit(pts, w, w_fn=lambda t: 1.0 - 0.22 * t), YAP_ORTA)
        k.c.drawPath(serit([(a - w * 0.22, b) for a, b in pts], w * 0.34, w_fn=lambda t: 1.0 - 0.22 * t), skia.Paint(AntiAlias=True, Color=col(C(YAP_ACIK)[:3] + (150,))))
        u = 0.46 + r.uniform(-0.06, 0.06); q = pts[int(u * 11)]; sg = 1 if hx > 0 else -1          # sapın ortasında küçük bir yaprak
        if tur != 'sumbul' and (abs(hx) > 0.5 * s or r.random() < 0.6): yaprak(k, q[0], q[1], s * 0.72, -math.pi / 2 + sg * 0.95, s * 0.24)
    if tur in ('lale', 'beyaz_gul', 'gul') and d in (1, 2):                                     # yan dalda bir gonca
        gx, gy = GONCA_YER[d][0] * s, GONCA_YER[d][1] * s; pts = _egri((gx * 0.10, 0), (gx * 0.25, gy * 0.55), (gx, gy), 10)
        k.doldur(serit(pts, s * 0.07, w_fn=lambda t: 1.0 - 0.3 * t), YAP_ORTA); _gonca(k, gx, gy, s * 0.62, 0.35 * np.sign(gx), tur)
    if bas:
        for i, (hx, hy, eg, _) in enumerate(yer): _obek_bas(k, tur, s, hx, hy, eg, seed * 7 + i)
    for a in (-0.40, 0.36): yaprak(k, 0, 0.04 * s, s * 1.42 * r.uniform(0.94, 1.06), -math.pi / 2 + a, s * 0.42, bukum=0.30)      # öndeki iki yaprak
    cimen_obegi(k, 0.10 * s, 0.10 * s, s * 0.40, seed=seed + 2)

def sumbul_basi(k, cx, cy, s, egim=0.0, seed=0):
    """sümbül: başak boyunca sık küçük çanlar; altta iri ve koyu, uçta küçük ve açık. (cx, cy): başağın ortası"""
    r = np.random.default_rng(seed); c, sn = math.cos(egim), math.sin(egim); R = lambda px, py: (cx + (px * c - py * sn) * s, cy + (px * sn + py * c) * s)
    k.doldur(serit([R(0, 0.72), R(0, 0.1), R(0, -0.72)], s * 0.10, w_fn=lambda t: 1 - 0.4 * t), YAP_ORTA)
    n = 7
    for j in range(n):                                            # alttan üste sıralar; öndekiler arkadakilerin üstüne biner
        v = j / (n - 1); y = 0.56 - 1.16 * v; g = 0.36 * (1 - 0.62 * v ** 1.5); b = 0.19 * (1 - 0.36 * v)
        for i, u in enumerate((-1, 1, -0.45, 0.45, 0.0)):
            px, py = u * g, y + (0.07 if abs(u) == 1 else 0.0) + r.normal(0, 0.012); a = u * 0.85
            tn = karis(C('#5B77C9'), C('#C3D0F4'), float(np.clip(0.30 + 0.42 * v + 0.16 * u + r.normal(0, 0.05), 0, 1)))
            q = [(-0.46, -0.30), (-0.52, 0.28), (-0.80, 0.86), (-0.30, 0.66), (0, 0.98), (0.30, 0.66), (0.80, 0.86), (0.52, 0.28), (0.46, -0.30), (0, -0.62)]
            ca, sa = math.cos(-a), math.sin(-a); P = [R(px + (x_ * ca - y_ * sa) * b, py + (x_ * sa + y_ * ca) * b) for x_, y_ in q]
            p = yumusak_yol(P, True, 0.45); k.doldur(p, tn[:3] + (255,)); k.cizgi(p, (58, 74, 140, 170), w=max(0.4, s * 0.018))

def sumbul(k, x, y, s, egim=0.0, seed=0, sapli=True, sap=1.0):
    r = np.random.default_rng(seed); tx, ty = x, y
    if sapli:
        for a, L in ((-0.62, 1.25), (0.58, 1.18), (-0.24, 1.35)): yaprak(k, x, y, s * L, -math.pi / 2 + a + r.normal(0, 0.04), s * 0.26, bukum=0.3)
        tx, ty = _sap(k, x, y, s * sap, s * 0.10, egim)
    sumbul_basi(k, tx, ty - s * 0.55, s * 0.95, egim, seed)
CICEKLER['sumbul'] = sumbul

def sp_obek(tur, s, d, seed, res=1.8, bas=True):
    return onbellek(f"obek{6 if tur == 'sumbul' else 4}_{tur}_{s}_{d}_{seed}{'' if bas else '_g'}", lambda: parca(lambda k: obek_ciz(k, tur, s, d, seed, bas), -3.2 * s, -4.7 * s, 3.2 * s, 0.45 * s, res, (0, 0), seed + 60, perdah=0.012))
def sp_gulbas(s, seed, res=2.0):
    return onbellek(f'gulbas3_{s}_{seed}', lambda: parca(lambda k: gul_basi(k, 0, 0, s, seed, 'gul'), -0.8 * s, -0.8 * s, 0.8 * s, 0.8 * s, res, (0, 0), seed + 61, perdah=0.0))

def gul_obegi(kat, t0, x, y, s, d, seed, r, flip=False, hiz=1.0, ac=None):
    """salavat gülü öbeği: gövde dipten yükselir, başlar ortadan yanlara sırayla açılır; sonra bütün öbek rüzgârla salınır. t0 < 0: baştan açık. hiz: uzaktaki küçük öbek daha çabuk açılır"""
    ac = ac or ruzgar(x, r, 2.4)
    if t0 < 0: kat.ekle(egilen(sp_obek('gul', s, d, seed), x, y, ac, flip=flip)); return
    ses_kayit(tur='gul', kat=kat, t=t0 + 0.12 / hiz, x=x, y=y - 2 * s, s=2 * s)
    boy = lambda t: 0.0 if t <= t0 else tasip_otur((t - t0) * hiz / 0.34, 1.0)
    kok = Dugum(x=x, y=y, t0=t0, flip=flip, rot=lambda t: ac(t) * smooth(((t - t0) * hiz - 0.4) / 0.8))
    kok.ekle(Dugum(sp_obek('gul', s, d, seed, bas=False), sy=boy, sx=lambda t: 0.45 + 0.55 * yavasla((t - t0) * hiz / 0.30)))
    yer = _obek_yer('gul', s, d, seed); sira = sorted(range(len(yer)), key=lambda i: abs(yer[i][0]))
    for n, i in enumerate(sira):
        hx, hy, _, _ = yer[i]; ta = t0 + (0.12 + 0.055 * n) / hiz; yon = 1 if (i + seed) % 2 else -1
        kok.ekle(Dugum(sp_gulbas(s, (seed * 7 + i) % 6), x=lambda t, hx=hx: hx * (0.45 + 0.55 * yavasla((t - t0) * hiz / 0.30)), y=lambda t, hy=hy: hy * boy(t), t0=ta,
                       sc=lambda t, ta=ta: 0.26 + 0.74 * tasip_otur((t - ta) * hiz / 0.34, 1.25) if t > ta else 0.0, rot=lambda t, ta=ta, yon=yon: -yon * 38 * (1 - yavasla((t - ta) * hiz / 0.36))))
    kat.ekle(kok)

# ---------------------------------------------------------------- uzun çiçekli dal (örnek görselin ön planı): S kıvrımlı sap, almaşık yapraklar, ucunda çiçek
def _dal_yolu(H, yon):
    """u → (x, y): dipten yukarı; önce yon tarafına açılır, uçta geri kıvrılır"""
    q = np.array([(a, b) for a, b, *_ in ornekle(yumusak_yol([(0, 0), (yon * 0.060 * H, -0.24 * H), (yon * 0.118 * H, -0.52 * H), (yon * 0.108 * H, -0.76 * H), (yon * 0.050 * H, -0.955 * H)], False, 0.9), 120)])
    t = np.linspace(0, 1, len(q)); return lambda u: (float(np.interp(u, t, q[:, 0])), float(np.interp(u, t, q[:, 1])))
def uzun_dal(k, H, yon, uc='lale', orta='karanfil', s=None, seed=0):
    """sap dibi (0, 0). uc: tepedeki çiçek; orta: gövdenin ortasında kısa sapta ikinci çiçek; uca yakın bir gonca"""
    r = np.random.default_rng(seed); s = s or 0.105 * H; f = _dal_yolu(H, yon); w = 0.0125 * H; L0 = 0.098 * H
    tg = lambda u: math.atan2(f(min(1, u + .02))[1] - f(max(0, u - .02))[1], f(min(1, u + .02))[0] - f(max(0, u - .02))[0])
    def cicek(u, sg, boy, tur, bs, eg0):                                    # yan sap ve çiçeği
        x, y = f(u); a = tg(u) + sg * 0.92; ux, uy = x + math.cos(a) * boy, y + math.sin(a) * boy - 0.10 * boy
        pts = _egri((x, y), (x + math.cos(a) * boy * 0.62, y + math.sin(a) * boy * 0.40), (ux, uy), 10); k.doldur(serit(pts, w * 0.62, w_fn=lambda t: 1.0 - 0.25 * t), YAP_ORTA)
        if tur == 'gonca': _gonca(k, ux, uy, bs, eg0, 'lale')
        elif 'gul' in tur:
            for q in (-1, 1): canak_yapragi(k, ux, uy + 0.10 * bs, bs, q)
            gul_basi(k, ux, uy - 0.24 * bs, bs, seed, tur.replace('_gul', '') if tur != 'gul' else 'gul')
        elif tur == 'sumbul': sumbul_basi(k, ux, uy - 0.5 * bs, bs, eg0, seed)
        else: CICEKLER[tur](k, ux, uy, bs, egim=eg0, sapli=False, seed=seed)
    n = 11; yer = np.linspace(0.075, 0.90, n)
    us = np.linspace(0, 1, 60); k.doldur(serit([f(u) for u in us], w, w_fn=lambda t: 1.0 - 0.45 * t), YAP_ORTA)
    k.c.drawPath(serit([(f(u)[0] - w * 0.20, f(u)[1]) for u in us], w * 0.34, w_fn=lambda t: 1.0 - 0.45 * t), skia.Paint(AntiAlias=True, Color=col(C(YAP_ACIK)[:3] + (150,))))
    k.cizgi(serit([f(u) for u in us], w, w_fn=lambda t: 1.0 - 0.45 * t), C(YAP_KONTUR)[:3] + (110,), w=max(0.5, w * 0.10))
    for i, u in enumerate(yer):
        if i == 5: cicek(u, -yon, 0.105 * H, orta, s * 0.94, -yon * 0.30); continue
        if i == 9: cicek(u, -yon, 0.085 * H, 'gonca', s * 0.52, -yon * 0.42); continue
        sg = -yon if i % 2 else yon; x, y = f(u); a = tg(u) + sg * (0.86 + r.normal(0, 0.05)); L = L0 * (1.08 - 0.36 * u) * r.uniform(0.94, 1.06)
        yaprak(k, x, y, L, a, L * 0.42, bukum=0.30)
    x, y = f(1.0); CICEKLER[uc](k, x, y + 0.03 * s, s, egim=tg(1.0) + math.pi / 2, sapli=False, seed=seed) if uc != 'sumbul' else sumbul_basi(k, x, y - 0.5 * s, s, tg(1.0) + math.pi / 2, seed)
def sp_uzun_dal(H, yon, uc, orta, seed, res=1.8):
    return onbellek(f'uzundal2_{H}_{yon}_{uc}_{orta}_{seed}', lambda: parca(lambda k: uzun_dal(k, H, yon, uc, orta, seed=seed), -0.30 * H, -1.12 * H, 0.30 * H, 6, res, (0, 0), seed + 80, perdah=0.010))
def dal(H, yon, uc, orta, seed, x, y, aci=1.5, per=3.1, faz=0.0, **kw):
    """rüzgârda salınan uzun dal: sap dipten uca bükülür (uç dibi geriden izler), yapraklar kendi fazlarında ±3° oynar"""
    sp = sp_uzun_dal(H, yon, uc, orta, seed); f = _dal_yolu(H, yon); V = np.linspace(0, 1, 40); GX = np.array([f(v)[0] for v in V]); GY = np.array([-f(v)[1] for v in V]) / H; A = H * math.tan(math.radians(aci))
    def bk(X, Y, t):
        v = np.clip(-Y / H, 0, 1.12); p = 2 * math.pi * (t / per + faz); d = A * (0.84 * np.sin(p - 1.0 * v) + 0.16 * np.sin(1.83 * p + 0.7 - 1.6 * v)) * v ** 1.6
        yan = X - np.interp(v, GY, GX)
        return X + d, Y + 0.5 * np.abs(d) * np.abs(d) / H + yan * 0.052 * np.sin(2 * math.pi * (t / (per * 0.63) + faz) - 7.0 * v + 0.9 * np.sign(yan))
    return Orgu(sp, bk, nx=8, ny=22, x=x, y=y, **kw)

def gorunur(sh, D, y=1500.0, pay=160.0):
    """D katmanında sahne boyunca kadraja giren x aralığı (yazar koordinatı)"""
    X = [authored_(sh, D, ex, 0, t)[0] for t in np.linspace(sh.t0, sh.t1, 25) for ex in (0, W)]
    return min(X) - pay, max(X) + pay
def authored_(sh, D, ex, ey, t):
    s, ox, oy = sh.matris(D, t); return W / 2 + (ex - W / 2 - ox) / s, H / 2 + (ey - H / 2 - oy) / s

def serpistir(satirlar, x0, x1, r, oynak=0.16):
    """satirlar: [(y, ara)] arkadan öne; bir öbek, önceki sıradaki hiçbir öbeğin eksenine 0,30·aralıktan yakın durmaz. döner: [(j, x, y)]"""
    out, once = [], []
    for j, (y, a) in enumerate(satirlar):
        kom = satirlar[j + 1][0] if j + 1 < len(satirlar) else satirlar[j - 1][0]; h = abs(kom - y); x = x0 + r.uniform(0, 0.7) * a; sira = []
        while x < x1:
            for kay in (0, .10, -.10, .20, -.20, .30, -.30, .38):
                if all(abs(x + kay * a - q) >= 0.30 * a for q in once): break
            sira.append(x + kay * a); out.append((j, x + kay * a, y + r.uniform(-oynak, oynak) * h)); x += a * r.uniform(0.90, 1.12)
        once = sira
    return out
def tur_sec(yerler, turler, r, dy=2.2):
    """[(x, y)] → aynı tür komşu düşmeyecek seçim: her yere, o türden en yakın öbeğe en uzak olan tür"""
    out = []
    for i, (x, y) in enumerate(yerler):
        uz = {q: min((math.hypot(x - a, (y - b) * dy) for (a, b), v in zip(yerler[:i], out) if v == q), default=1e9) for q in turler}
        en = max(uz.values()); out.append(str(r.choice([q for q in turler if uz[q] >= 0.86 * en])))
    return out

AYNI_TUR = 0.95      # aynı türden iki öbek yan yana da kaynaşmaz: dipleri yarı genişliklerinin toplamından uzaktır
class BasIzi:
    """çiçek başlarının sahne boyunca ekrandaki izi: aynı renkten iki baş (farklı bitkiler) üst üste düşüp tek, tuhaf bir çiçek gibi okunmaz"""
    AILE = {'gul': 'pembe', 'beyaz_gul': 'pembe', 'karanfil': 'pembe', 'lale': 'kirmizi', 'sumbul': 'mavi'}
    YARI = {'gul': 0.74, 'beyaz_gul': 0.70, 'karanfil': 0.62, 'lale': 0.55, 'sumbul': 0.55}
    def __init__(self, sh): self.sh, self.T, self.m, self.k, self.kok, self.o = sh, np.linspace(sh.t0, sh.t1, 13), {}, {}, 0.0, []
    def basi(self, tur, s, d, sd, sc=1.0, flip=False):            # öbek: başların dibe göre yeri
        B = [((-hx if flip else hx) * sc, hy * sc, self.YARI[tur] * s * sc) for hx, hy, _, _ in _obek_yer(tur, s, d, sd, ciz=False)]
        if tur in GONCA and d in GONCA_YER:                       # yan daldaki gonca da bir baştır: komşu çiçeğin üstüne düşmez
            gx, gy = GONCA_YER[d]; gx += 0.10 * np.sign(gx); B.append(((-gx if flip else gx) * s * sc, (gy - 0.26) * s * sc, 0.30 * s * sc))
        return B
    def teki(self, tur, sp, s, sc=1.0):                           # tek çiçek: baş, çizimin tepesinde
        ys = np.where((sp.arr[..., 3] > 90).any(1))[0]; r = self.YARI[tur] * s; return [(0.0, (sp.oy - sp.pivot[1] + ys[0] / sp.res + r) * sc, r * sc)]
    def iz(self, D, x, y, B):
        if D not in self.m: self.m[D] = np.array([self.sh.matris(D, t) for t in self.T], float).T
        s, ox, oy = self.m[D]; B = np.asarray(B, float)
        return W / 2 + (x + B[:, :1] - W / 2) * s + ox, H / 2 + (y + B[:, 1:2] - H / 2) * s + oy, B[:, 2:] * s
    def bedel(self, D, tur, x, y, B):
        once = self.k.get(self.AILE[tur])
        if once is None: return 0.0
        a, b = self.iz(D, x, y, B), once; g = (b[0] > -30) & (b[0] < W + 30) & (b[1] > 0) & (b[1] < H + 30)
        dd = np.hypot(a[0][:, None] - b[0][None], a[1][:, None] - b[1][None]) / (a[2][:, None] + b[2][None])
        return float((np.clip(0.56 - dd, 0, None) * np.minimum(a[2][:, None], b[2][None]) * g[None]).sum())
    def govde(self, D, x, y, B):                                  # öbeğin dibi, yarı genişliği ve boyu (ekranda, zaman boyunca)
        B = np.asarray(B, float); self.iz(D, x, y, B); s, ox, oy = self.m[D]
        return W / 2 + (x - W / 2) * s + ox, H / 2 + (y - H / 2) * s + oy, (np.abs(B[:, 0]) + B[:, 2]).max() * s, (B[:, 2] - B[:, 1]).max() * s
    def kok_bedeli(self, D, tur, x, y, G):
        """kok > 0: iki bitki aynı kökten çıkmış tek bir karışık çalı gibi durmaz, biri öbürünün tepesinde bitmez; aynı türden olanlar birbirinden daha uzaktır"""
        if not self.kok or not self.o: return 0.0
        X, Y, g, h = self.govde(D, x, y, G); q = 0.0; gor = (X > -g) & (X < W + g) & (Y - h < H)      # dibi karenin altında kalsa da başı görünen bitki sayılır
        for tur2, (X2, Y2, g2, h2) in self.o:
            u = np.hypot(np.abs(X - X2) / ((g + g2) / 2), 1.25 * np.abs(Y - Y2) / np.where(Y > Y2, h, h2)); q += float((np.clip(self.kok + (AYNI_TUR if tur == tur2 else 0) - u, 0, None) * np.minimum(g, g2) * gor).sum())
        return q
    def ortu_bedeli(self, D, x, y, B, G):
        """kok > 0: yeni (öndeki) bitkinin başları ve dip yaprakları arkadaki hiçbir bitkinin başını örtmez; başlar birbirine değmez"""
        if not self.kok or not self.k: return 0.0
        X, Y, g, h = self.govde(D, x, y, G); a = self.iz(D, x, y, B); q = 0.0
        for b in self.k.values():
            gor = (b[0] > -b[2]) & (b[0] < W + b[2]) & (b[1] > 0) & (b[1] < H + b[2]) & (np.abs(b[0] - X) < 1.3 * g + b[2]) & (b[1] > Y - h - b[2])      # yalnız kadrajdaki ve yakındaki başlar
            sec = gor.any(1)
            if not sec.any(): continue
            bx, by, br, gr = b[0][sec], b[1][sec], b[2][sec], gor[sec]
            dd = np.hypot(a[0][:, None] - bx[None], a[1][:, None] - by[None]) / (a[2][:, None] + br[None]); q += float((np.clip(0.96 - dd, 0, None).max(0) * br * gr).sum())
            e = np.hypot((bx - X) / (0.86 * g + 0.45 * br), (by - (Y - 0.19 * h)) / (0.23 * h + 0.45 * br)); q += float((np.clip(1 - e, 0, 0.6) * br * gr).sum())
        return q
    def ekle(self, D, tur, x, y, B):
        a = self.iz(D, x, y, B); q = self.k.get(self.AILE[tur]); self.k[self.AILE[tur]] = a if q is None else tuple(np.vstack(e) for e in zip(q, a))
    def yer(self, D, tur, x, y, B, adim, uygun=lambda x: True, G=None):
        """x'e en yakın temiz yer (adim: denenecek kaymalar; G: bitkinin başları ve dip yaprakları); döner: (x, kalan örtüşme)"""
        en = min(((round(self.bedel(D, tur, x + k, y, B) + self.kok_bedeli(D, tur, x + k, y, G or B) + self.ortu_bedeli(D, x + k, y, B, G or B), 1), abs(k), x + k) for k in adim if k == 0 or uygun(x + k)), key=lambda q: q[:2]); return en[2], en[0]
    def dik(self, D, tur, x, y, B, G=None):
        self.ekle(D, tur, x, y, B); self.o.append((tur, self.govde(D, x, y, G or B)))
    def obek_yeri(self, D, turler, x, y, s, d, sd, sc=1.0, flip=False, adim=(0, .3, -.3, .6, -.6, .9, -.9, 1.2, -1.2, 1.5, -1.5, 1.8, -1.8), uygun=lambda x: True, birak=None):
        """öbek önce kendi türü ve dizilişiyle denenir; temiz yer yoksa öteki dizilişler ve aynaları, sonra öteki türler. döner: (x, d, flip, tür), dikilmiş.
        birak: en iyi yerde bile kalan örtüşme birak·s'yi aşıyorsa öbek dikilmez, None döner"""
        en = None
        for tur in turler:
            for d_, f_ in [(d, flip)] + [(q, f) for f in (flip, not flip) for q in range(len(OBEK)) if (q, f) != (d, flip)]:
                x_, kalan = self.yer(D, tur, x, y, self.basi(tur, s, d_, sd, sc, f_), [k * s for k in adim], uygun)
                if en is None or kalan < en[0] - 0.05 * s: en = (kalan, x_, d_, f_, tur)
                if en[0] <= 0.10 * s: break
            if en[0] <= 0.10 * s: break
        if birak is not None and en[0] > birak * s: return None
        _, x, d, flip, tur = en; self.dik(D, tur, x, y, self.basi(tur, s, d, sd, sc, flip)); return x, d, flip, tur
def basizi(sh):
    if not hasattr(sh, 'basizi'): sh.basizi = BasIzi(sh)
    return sh.basizi

# son düzeltme: cayir_duzelt.py yerleşmiş çayırı gerçek maskelerle ölçer; birbirine değen başları, ikiz öbekleri, sapı başka bitkinin ardında kalan çiçekleri
# yalnız o bitkiyi biraz kaydırarak ya da başka dizilişe geçirerek giderir. Sonuç cayir_duzen.json'dadır: {sahne: {sıra: {imza, dx, dy, d, flip}}}
_DZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cayir_duzen.json'); DUZEN = json.load(open(_DZ, encoding='utf-8')) if os.path.exists(_DZ) else {}
def bitki_yaz(sh, **b):
    """yerleşen bitkiyi sahnenin listesine yazar, varsa son düzeltmesini uygular (temiz yeri kalmayan küçük tek çiçek 'yok': dikilmez); döner: bitkinin son hali"""
    L = sh.__dict__.setdefault('bitki', []); q = DUZEN.get(sh.ad, {}).get(str(len(L))); b['imza'] = f"{b['tur']}_{b['s']}_{b['x']:.0f}_{b['y']:.0f}"; b['ilk'] = (b['x'], b['y'], b['d'], b['flip']); b['yok'] = bool(q and q.get('yok'))
    if q: assert q['imza'] == b['imza'], f"çayır düzeni eski: {sh.ad} {len(L)} {q['imza']} / {b['imza']}"; b.update(x=b['x'] + q['dx'], y=b['y'] + q['dy'], d=q['d'], flip=q['flip'])
    L.append(b); return b

def ot_yaz(sh, **o):
    """yerleşen ot kümesini sahnenin listesine yazar; bir çiçeğin başının ya da sapının ardına düşüyorsa düzendeki kaymasını uygular (temiz yeri yoksa 'yok': dikilmez)"""
    q = DUZEN.get(sh.ad + '/ot', {}).get(f"{o['s']}_{o['x']:.1f}_{o['y']:.1f}"); o['ilk'], o['ilk_y'] = o['x'], o['y']; o['yok'] = bool(q and q.get('yok'))
    if q and not o['yok']: o['x'] += q['dx']; o['y'] += q.get('dy', 0.0)
    sh.__dict__.setdefault('otlar', []).append(o); return o

def cayir(sh, tref, satirlar, seed, turler=('lale', 'beyaz_gul', 'karanfil'), agirlik=None, oynak=0.24, tek=True, yasak=None, ekran=True, xlim=None, tas=None, acilan=None, kok=0.0):
    """öbekli çayır. satirlar: [(ekran_y, D, baş boyu, öbek arası)] (tref anındaki kadrajda; ekran=False: D düzleminin kendi ölçüsünde).
    Şaşırtmalı: bir öbek, önceki sıranın öbek eksenine 0,30·aralıktan yakın durmaz; aynı tür yan yana ya da arka arkaya gelmez.
    Öbekler sıranın altına üstüne kayar (oynak), derinlikleri de onunla değişir: sıra gibi okunmaz. Aralarında tek çiçekler ve ot kümeleri.
    tas: kenar taşının y'si (D=1000); hiçbir çiçek sahnenin hiçbir anında taşa basmaz, dibi en az 16 px önünde kalır.
    acilan(ekran_x) → an: 'gul' öbekleri o anda dipten yükselip açılır (yoksa baştan açıktır).
    kok: iki bitkinin dipleri arasındaki en küçük uzaklık (yarı genişlik ve boy cinsinden; aynı türde AYNI_TUR fazlası): öbekler ve tek çiçekler ne yan yana
    ne arka arkaya kaynaşır; temiz yer çıkmayan öbek tür değiştirir, o da olmazsa yerine ot dikilir. 0: bakılmaz."""
    r = np.random.default_rng(seed); once = []; ag = np.array(agirlik or [1] * len(turler), float); hepsi = []
    for j, (ey, D, s, a) in enumerate(satirlar):
        m = sh.matris(D, tref)[0]
        if ekran: y = authored_(sh, D, 0, ey, tref)[1]; s_, a_ = max(8, int(round(s / m))), a / m
        else: y, s_, a_ = ey, s, a
        kom = satirlar[j + 1] if j + 1 < len(satirlar) else satirlar[j - 1] if j else (ey + 60, D - 26); dD = (kom[1] - D) / (kom[0] - ey)      # ekranda 1 px aşağı → derinlik farkı
        x0, x1 = xlim or gorunur(sh, D, pay=2.7 * s_); x = x0 + r.uniform(0, 0.6) * a_; sira = []; son = -1
        ara_px = abs(kom[0] - ey)
        while x < x1 + 0.3 * a_:
            ex = sh.ekran(D, x, y, tref)[0]; ae = a_ * m
            for kay in (0, .12, -.12, .22, -.22, .32, -.32):
                if all(abs(ex + kay * ae - q) >= 0.30 * ae for q, _ in once): break
            xx, ex = x + kay * a_, ex + kay * ae
            yk = {son} | {v for q, v in once if abs(q - ex) < 0.62 * ae}; sec = [q for q in range(len(turler)) if q not in yk] or [q for q in range(len(turler)) if q != son] or [0]
            q = int(r.choice(sec, p=ag[sec] / ag[sec].sum())); son = q; sira.append((ex, q))
            kay_y = r.uniform(-oynak, oynak) * ara_px; hepsi.append((ey + kay_y, D + dD * kay_y, xx, y + kay_y / m, s_, turler[q], 'o'))
            for f in ((0.36, 0.66) if tek else (0.5,)):                                       # öbekler arasında: tek çiçek ya da ot
                ky = r.uniform(-0.42, 0.42) * ara_px; tx = xx + a_ * (f + r.uniform(-0.05, 0.05))
                hepsi.append((ey + ky, D + dD * ky, tx, y + ky / m, s_, turler[int(r.integers(len(turler)))], 't' if tek and r.random() < 0.42 else 'c'))
            x += a_ * r.uniform(0.84, 1.18)
        once = sira
    sh.cayir_tas = tas
    if tas is not None:
        zs = np.linspace(sh.t0, sh.t1, 9); alt = [sh.ekran(1000, 540, tas + 15, t)[1] for t in zs]
        for i, (ey, D, x, y, *son_) in enumerate(hepsi):
            fark = [sh.ekran(D, x, y, t)[1] - c for t, c in zip(zs, alt) if -90 < sh.ekran(D, x, y, t)[0] < W + 90]
            if fark and min(fark) < 16: k_ = 16 - min(fark) + r.uniform(0, 9); hepsi[i] = (ey + k_, D, x, y + k_ / sh.matris(D, tref)[0], *son_)
    sh.obekler = getattr(sh, 'obekler', []); iz = basizi(sh); iz.kok = kok
    dikilen = []; zs_ = np.linspace(sh.t0, sh.t1, 7)
    def dik(x, y, fn): dikilen.append((float(np.mean([sh.ekran(Dq, x, y, t)[1] for t in zs_])), len(dikilen), Dq, fn))
    def ot(x, y, s, sd, sc, rg):
        o = ot_yaz(sh, D=Dq, s=s, sd=sd, sc=sc, x=x, y=y)
        if not o['yok']: n_ = Dugum(sp_ot(s, sd), x=o['x'], y=o['y'], sc=sc, rot=rg); dik(o['x'], o['y'], lambda kat, n_=n_: kat.ekle(n_))
    for ey, D, x, y, s, tur, tip in sorted(hepsi, key=lambda q: q[0]):
        if yasak is not None and yasak(D, x, y, s): continue
        Dq = round(D / 6) * 6.0; uygun = lambda x_: yasak is None or not yasak(D, x_, y, s)
        sd = int(r.integers(0, 3))
        if tip == 'o':
            d = int(r.integers(0, len(OBEK))); ac = tur == 'gul' and acilan is not None; rg = None if ac else ruzgar(x, r, 3.0); sc = 1.0 if ac else r.uniform(0.88, 1.08); cv = bool(r.random() < 0.5)
            en = iz.obek_yeri(Dq, [tur] + [q for q in turler if q != tur and not ac and (q != 'gul' or acilan is None)], x, y, s, d, sd, sc, cv, uygun=uygun, birak=1.2 if kok else None)
            if en is None: ot(x, y, max(6, int(round(s * 0.62))), sd, 1.0, ruzgar(x, r, 2.8)); continue      # komşularına karışmadan sığmıyor: yerine ot
            x, d, cv, tur = en; ta = acilan(sh.ekran(D, x, y, tref)[0]) if ac else None; rg = rg or ruzgar(x, r, 2.4)
            b = bitki_yaz(sh, tip='o', D=Dq, tur=tur, s=s, sd=sd, sc=sc, ta=ta, x=x, y=y, d=d, flip=cv); x, y, d, cv = b['x'], b['y'], b['d'], b['flip']; sh.obekler.append((Dq, x, y, s))
            if ac: dik(x, y, lambda kat, a=(ta, x, y, s, d, sd, None, cv, 1.0, rg): gul_obegi(kat, *a)); sh.guller = getattr(sh, 'guller', []) + [(Dq, x, y, s, ta)]
            else: n_ = egilen(sp_obek(tur, s, d, sd), x, y, rg, sc=sc, flip=cv); dik(x, y, lambda kat, n_=n_: kat.ekle(n_))
        elif tip == 't':
            s1 = max(8, int(round(s * 0.86))); sc = r.uniform(0.9, 1.08); rg = ruzgar(x, r, 2.7); en = None
            for q in [tur] + [q for q in turler if q != tur and (q != 'gul' or acilan is None)]:
                sp = sp_cicek(q, s1, sd); B = iz.teki(q, sp, s1, sc); G = B + [(0.0, -0.10 * s1 * sc, 0.80 * s1 * sc)]
                x_, kalan = iz.yer(Dq, q, x, y, B, [k * s for k in (0, .3, -.3, .6, -.6, .9, -.9, 1.2, -1.2, 1.6, -1.6, 2.0, -2.0)], uygun, G)
                if en is None or kalan < en[0] - 0.05 * s: en = (kalan, x_, q, sp, B, G)
                if en[0] <= 0.05 * s: break
            kalan, x_, tur, sp, B, G = en
            if kalan > 0.35 * s: ot(x, y, max(6, int(round(s * 0.62))), sd, sc, rg); continue      # hiçbir komşu yer temiz değil: yerine ot
            x = x_; iz.dik(Dq, tur, x, y, B, G); b = bitki_yaz(sh, tip='t', D=Dq, tur=tur, s=s1, sd=sd, sc=sc, ta=None, x=x, y=y, d=0, flip=False); x, y = b['x'], b['y']
            if not b['yok']: n_ = Dugum(sp, x=x, y=y, sc=sc, rot=rg, flip=b['flip']); dik(x, y, lambda kat, n_=n_: kat.ekle(n_))
        else: ot(x, y, max(6, int(round(s * 0.62))), int(r.integers(0, 6)), r.uniform(0.85, 1.2), ruzgar(x, r, 2.8))
    kat, kD = None, None
    for _, _, D, fn in sorted(dikilen, key=lambda q: q[:2]):
        if kat is None or D != kD: kat, kD = sh.katman(D), D
        fn(kat)

# ---------------------------------------------------------------- tarh: tek türden sık çiçek kuşağı, önünde alçak budanmış çit
def sp_sap_alti(s, h):
    """çiçeğin sapını kökünden h·s kadar aşağı uzatan parça; pivot çiçeğin sap dibi"""
    return onbellek(f'sapalti_{s}_{h:.2f}', lambda: parca(lambda k: _sap(k, 0, h * s, h * s + 1.5, s * 0.103 / 0.82), -0.3 * s, -2, 0.3 * s, h * s + 2, 2.0, (0, 0), 3))
def tarh(sh, tref, ey, D, tur, s, ara, sira, seed, cit_h=0, dik=0.62):
    r = np.random.default_rng(seed); kat = sh.katman(D); m = sh.matris(D, tref)[0]; y = authored_(sh, D, 0, ey, tref)[1]; ss, a = int(round(s / m)), ara / m
    x0, x1 = gorunur(sh, D, pay=2 * ss)
    if cit_h: ch = int(round(cit_h / m))
    for q in range(sira):
        yy = y - (sira - 1 - q) * ss * dik
        for i in range(int((x1 - x0) / a) + 1):
            x = x0 + (i + 0.5 * (q % 2)) * a + r.normal(0, a * 0.045)
            sd, y_, rz, sc = int(r.integers(0, 3)), yy + r.normal(0, 0.05 * ss), ruzgar(x, r, 2.7), r.uniform(0.93, 1.07)
            if q < sira - 1: kat.ekle(Dugum(sp_sap_alti(ss, dik * (sira - 1 - q)), x=x, y=y_, sc=sc))      # arka sıranın sapı çitin ardına dek iner: dibi havada kalmaz
            kat.ekle(egilen(sp_cicek(tur, ss, sd), x, y_, rz, sc=sc))
    if cit_h:
        x, i = x0 - r.uniform(0, 120), 0
        while x < x1:
            L = [190, 226, 172, 208][i % 4]; kat.ekle(Dugum(sp_cit(L, ch, i % 4 + 20), x=x, y=y + ch * 0.62)); x += L - 0.30 * ch; i += 1      # öbekler omuz omuza: aralarında zemin yarığı kalmaz

# ---------------------------------------------------------------- kıvrımlı toprak yol (zemine yatık; uzaktan yakına genişler)
def kivrimli_yol(k, P, w0, w1, us=1.3, kenar=0.9):
    q = np.array([(a, b) for a, b, *_ in ornekle(yumusak_yol(P, False, 0.9), 90)]); u = np.linspace(0, 1, len(q)); w = w0 + (w1 - w0) * u ** us
    L = list(map(tuple, np.stack([q[:, 0] - w / 2, q[:, 1]], 1))); R = list(map(tuple, np.stack([q[:, 0] + w / 2, q[:, 1]], 1)))
    k.boya(yol(L + R[::-1]), 'toprak', mod='yatay', vurus_w=4, sapma=0.05, yogunluk=2.0, uzunluk=(3, 7), acik='#D8CBA4', koyu='#B9A87C', seyrek=0.08)
    k.altin(yol(L, False), w=kenar); k.altin(yol(R, False), w=kenar)
def yol_ortasi(P, w0, w1, us=1.3):
    """y → (yolun ortası x, genişliği): çiçekler yolun üstüne düşmesin"""
    q = np.array([(a, b) for a, b, *_ in ornekle(yumusak_yol(P, False, 0.9), 90)]); w = w0 + (w1 - w0) * np.linspace(0, 1, len(q)) ** us
    return lambda y: (float(np.interp(y, q[:, 1], q[:, 0])), float(np.interp(y, q[:, 1], w)))

def yol_makasi(sh, D, orta, y0, ax, y_on, ox=0.0, oy=0.0):
    """Uzaktaki kapıdan (D düzlemi) ana düzlemdeki açıklığa (ax, y_on) inen yolun bükmesi (Orgu): üst ucu kapının, alt ucu açıklığın
    derinliğindedir; kamera kayınca aradaki her nokta kendi derinliğince kayar, yol iki ucundan da kopmaz. orta(y): yolun D düzlemindeki orta çizgisi;
    ox, oy: sprite'ın çizim koordinatından yazar koordinatına kayma"""
    def bk(X, Y, t):
        hx, hy = authored_(sh, D, *sh.ekran(1000, ax, y_on, t), t)
        return X + (hx - orta(hy)) * np.clip((Y + oy - y0) / (hy - y0), 0, 1.4), Y
    return bk

def agiz_olcegi(sh, D, gen, ax, y_on, ust, cok=1e9):
    """yol ağzının yatay ölçeği: üst kenarı, uzaktaki yolun o andaki genişliğiyle (en çok `cok`) birebir eşleşir; ek yerinde basamak kalmaz"""
    return lambda t: min(cok, gen(authored_(sh, D, *sh.ekran(1000, ax, y_on, t), t)[1]) * sh.matris(D, t)[0] / sh.matris(1000, t)[0]) / ust

def sp_yol_agzi(ad, ust, alt, boy, kavusur=False, us=2.2, seed=5, res=2.4, pay=0):
    """yolun ana düzlemdeki ucu; pivot üst kenarın ortası. Üstte genişliği `ust`, aşağı doğru açılarak `alt` olur; alt kenarı ve iki ucu yumuşakça erir: yatay yola karışır.
    kavusur: altın kenar çizgileri açılan ağzı sonuna dek izler, yatay yolun üst çizgisine kavuşur; değilse ağzın içine girmeden incelip söner.
    pay: üst kenarın bu kadar üstünden başlayıp uzaktaki yolun üstünde belirir; iki boya arasında düz bir ek çizgisi görünmez"""
    def f(k):
        u = np.linspace(0, 1, 17); yan = [(ust / 2 + (alt - ust) / 2 * v ** us, 0.5 * boy * v) for v in u]
        sag = ([(ust / 2 - 2.0, -pay), (ust / 2 - 2.0, 0)] if pay else []) + yan + [(alt / 2, boy)]; k.boya(yol(sag + [(-x, y) for x, y in sag[::-1]]), 'toprak', mod='yatay', vurus_w=5, sapma=0.05, yogunluk=2.0, uzunluk=(3, 7), acik='#D8CBA4', koyu='#C6B78E', seyrek=0.08)
        L = yan if kavusur else yan[:12]; n = len(L) - 1
        for sg in (1, -1):
            for i in range(n): k.altin(yol([(sg * x, y) for x, y in L[i:i + 2]], False), w=1.0 if kavusur else 1.0 * (1 - i / n) ** 0.7)
    def uret():
        sp = parca(f, -alt / 2 - 4, -1 - pay, alt / 2 + 4, boy + 4, res, (0, 0), seed)
        y = np.arange(sp.arr.shape[0]) / res - 1 - pay; x = np.abs(np.arange(sp.arr.shape[1]) / res - alt / 2 - 4)
        uc = 1 - rampa(alt / 2 - 0.42 * (alt - ust) / 2, alt / 2, x)[None, :] * rampa(0.40 * boy, 0.54 * boy, y)[:, None]      # açılan iki uç yolun içinde yana doğru erir
        m = (1 - rampa(0.55 * boy, boy, y)[:, None]) * uc * (rampa(-pay, 0, y)[:, None] if pay else 1.0); sp.arr[..., 3] = (sp.arr[..., 3] * m + 0.5).astype(np.uint8)
        return sp
    return onbellek('yolagzi5_' + ad + (f'_{pay}' if pay else ''), uret)

# ---------------------------------------------------------------- arazi: kavisli tepeler, köyler ve gül tarlaları
def egri(P, n=900):
    """[(x, y)…] → tepenin üst kenarı y(x)"""
    q = np.array([(a, b) for a, b, *_ in ornekle(yumusak_yol(P, False, 0.9), n)]); return lambda x: np.interp(x, q[:, 0], q[:, 1])
def arazi(k, fn, x0, x1, alt, renk, koyu, acik, vur=11, kenar=0.9):
    xs = np.linspace(x0, x1, 200); ust = [(float(x), float(fn(x))) for x in xs]; p = yol([(x0, alt)] + ust + [(x1, alt)])
    k.boya(p, renk, mod='yatay', vurus_w=vur, sapma=0.045, yogunluk=2.3, uzunluk=(6, 14), koyu=koyu, acik=acik, seyrek=0.06, alfa=(0.40, 0.78))
    y0 = min(b for _, b in ust); k.golgele(p, (0, y0), (0, y0 + 150), [C(acik)[:3] + (70,), C(acik)[:3] + (0,)])      # sırt ışık alır, etek koyulaşır
    if kenar: k.altin(yol(ust, False), w=kenar)
def koy(k, fn, x0, x1, s, seed, cami=True, selviler=True):
    """sırta oturan küçük yerleşim: ortada mescit, iki yanda evler, arkada selviler"""
    r = np.random.default_rng(seed); cx = (x0 + x1) / 2; f = lambda x: float(fn(x))
    if selviler:
        yer = []
        for _ in range(max(2, int((x1 - x0) / (46 * s)))):
            for _ in range(12):
                x = r.uniform(x0 - 14 * s, x1 + 14 * s)
                if not (cami and -30 * s < x - cx < 62 * s) and all(abs(x - q) > 24 * s for q in yer): yer.append(x); break
        for x in yer: selvi(k, x, f(x) + 2 * s, r.uniform(84, 128) * s, r.uniform(16, 20) * s, seed=int(r.integers(1e6)))
    x = x0
    while x < x1 - 30 * s:
        w = r.uniform(34, 54) * s
        if cami and x + w > cx - 46 * s and x < cx + 54 * s: x = cx + 54 * s; continue
        ev(k, x, f(x + w / 2) + 3 * s, w, r.uniform(26, 44) * s, cati=['#B5553C', '#A94B35', '#C06A45'][int(r.integers(3))], r=r); x += w * r.uniform(1.04, 1.5)
    if cami: kucuk_cami(k, cx, f(cx) + 3 * s, s, seed=seed)

def _gul_atlasi(renk_kat, oran, goz=96):
    """küçük salavat gülleri: 6 çeşit, kısa saplı ve yapraklı (96 px göz, ayak y=92, baş çapı 56); uzak tepelerde havanın rengine karışır.
    goz: atlas ekrandaki boyuna yakın bir göze alan ortalamasıyla küçültülür (drawAtlas mipmap kullanmaz; küçültülmeden çizilen güller kareden kareye kaynar)"""
    G = 96; k = Katman(G * 6, G, res=1.0, seed=9)
    for i in range(6):
        for c in (k.c, k.g): c.save(); c.translate(G * i, 0)
        cift_yaprak(k, G / 2, G - 4, 44, np.random.default_rng(i), 0.86, 0.46); gul_basi(k, G / 2, G - 50, 56, i, 'gul')
        for c in (k.c, k.g): c.restore()
    a = k.bitir(kagit=0.0, perdah=0.0).astype(np.float32); R, G_, B = a[..., 0], a[..., 1], a[..., 2]
    gulde = (R > G_ + 18)[..., None] * 0.30                       # küçülünce koyu çizgiler taca karışıp kızartır: taç açık pembeye çekilir
    a[..., :3] = a[..., :3] * (1 - gulde) + np.array((250, 196, 206), np.float32) * gulde
    a[..., :3] = a[..., :3] * (1 - oran) + np.array(C(renk_kat)[:3], np.float32) * oran
    if goz != G:
        n = G // goz; assert n * goz == G, goz
        al = a[..., 3:4] / 255.0; on = np.concatenate([a[..., :3] * al, a[..., 3:4]], 2)                   # ön çarpımlı alan ortalaması: kenarda renk sızmaz
        on = on.reshape(goz, n, goz * 6, n, 4).mean((1, 3)); a = np.concatenate([on[..., :3] / np.maximum(on[..., 3:4] / 255.0, 1e-4), on[..., 3:4]], 2)
    return np.clip(a + 0.5, 0, 255).astype(np.uint8)

class GulTarlasi(Dugum):
    """binlerce küçük gül tek çağrıda (drawAtlas): her biri kendi anında dibinden büyüyerek açılır, sonra tarlanın üstünden geçen rüzgârla eğilir.
    noktalar: [(x, y, s, açılış anı)] — y gülün dibi, s baş çapı; goz: tam boyda en büyük gülün gözü (px); atlas, tuvalin ölçeğine göre buna yakın bir gözle hazırlanır"""
    def __init__(self, noktalar, kat_renk='#6FAA7C', oran=0.0, seed=3, goz=96, **kw):
        super().__init__(None, **kw); P = np.array(sorted(noktalar, key=lambda q: q[1]), float); self.P = P; r = np.random.default_rng(seed); self.goz = goz
        self.atlas = {}; self.renk = (kat_renk, oran); self.v = r.integers(0, 6, len(P)); self.f = r.uniform(-0.05, 0.05, len(P)); self.b = r.uniform(0.9, 1.1, len(P))
        self.ciz_fn = self._ciz
    def _ciz(self, cv, t, a):
        P = self.P; g = np.nonzero(P[:, 3] < t)[0]
        if not len(g): return
        n = next((q for q in (12, 24, 32, 48) if q >= 0.8 * self.goz * TUVAL[0]), 96); o = n / 96.0
        if n not in self.atlas: self.atlas[n] = (resim(_gul_atlasi(*self.renk, n)), [skia.Rect.MakeXYWH(n * float(i), 0, n, n) for i in self.v])
        img, tex = self.atlas[n]
        q = t - P[g, 3]; u = np.clip(q / 0.30, 0, 1); sc = P[g, 2] / (56.0 * o) * self.b[g] * (1 + 2.6 * (u - 1) ** 3 + 1.6 * (u - 1) ** 2)      # hafif taşıp oturur
        th = np.radians(3.0) * np.sin(2 * np.pi * (t / 2.3 - P[g, 0] / 420 + self.f[g])); cs, sn = np.cos(th) * sc, np.sin(th) * sc
        tx = P[g, 0] - (cs * 48 - sn * 92) * o; ty = P[g, 1] - (sn * 48 + cs * 92) * o
        xf = [skia.RSXform(float(c_), float(s_), float(x_), float(y_)) for c_, s_, x_, y_ in zip(cs, sn, tx, ty)]
        cv.drawAtlas(img, xf, [tex[i] for i in g], [], skia.BlendMode.kDst, SAMP)

def tarla(fn, xc, dy, w, h, s, ta, r, dik=0.70, sik=1.10):
    """tepenin eğimini izleyen mekik biçimli gül tarlası; başlar neredeyse birbirine değer. ta: açılış anı (ortadan uçlara 0,25 sn'de yayılır)"""
    out = []; n = max(2, int(round(h / (s * dik))) + 1); a = s * sik; f1, f2 = r.uniform(0, 6.28, 2)
    for j in range(n):
        v = -1 + 2 * j / (n - 1); g = w / 2 * (max(0.0, 1 - abs(v) ** 2.6) ** 0.5 * 0.62 + 0.38) * (1 + 0.07 * math.sin(3 * v + f1))
        for i in range(int(2 * g / a) + 1):
            x = xc - g + (i + 0.5 * (j % 2)) * a + r.normal(0, a * 0.07)
            if x > xc + g: continue
            out.append((x, float(fn(x)) + dy + v * h / 2 + 2.0 * math.sin(x / 34 + f2) + r.normal(0, s * 0.06) + s * 0.5, s * r.uniform(0.92, 1.08), ta + 0.25 * abs(x - xc) / (w / 2) + r.uniform(0, 0.06) if ta > 0 else -1.0))
    return out
