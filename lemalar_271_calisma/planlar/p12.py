# Plan 12 (ses 98,3 – 104,8) · "Belki bir iki sene gençlik zevkine bedel, ihtiyarlıkta çok seneler gam ve keder çeker."
# p01b'nin kadrajına dönüş: gri, yağmurlu akşam; karşıdaki ağaç artık çıplak. Bir an hatırasında çiçeklenir, söner; ihtiyar uzun boş kıyıda yalnız kalır.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motor import *; from dunya_a import *; from parca import *
from figur_arka import figur, nefes
from doga import _yer
T0, T1 = 98.3, 104.8
ANI = ((99.15, .35, 2.2),)
P = IKLIM['yagmur']
A0, A1 = 99.2, 100.2; B0, B1 = 100.35, 101.75      # hatıra: benek benek açılış (küme başına .85 sn) · soldan sağa aşınma
def benek(k, seed, xl, xr, m0):
    """Kümenin iki eşik haritası (çiçek hücresi başına): açılış sırası ve soldan sağa aşınma sırası. Küme boyu değişmez, hep opaktır."""
    from scipy.spatial import cKDTree
    im, o = k.seviyeler[0]; h, w = im.shape[:2]; a = 2; x = (np.arange(0, w, a) + a / 2) / o + k.ox; y = (np.arange(0, h, a) + a / 2) / o + k.oy; X, Y = np.meshgrid(x, y); g = 8.0; r = np.random.default_rng(4040); gx, gy = np.meshgrid(np.arange(-10, 170), np.arange(0, 110)); C = np.stack([gx.ravel() * g + r.uniform(-.42, .42, gx.size) * g, gy.ravel() * g + r.uniform(-.42, .42, gx.size) * g], 1); rd = r.random(len(C)); d, i = cKDTree(C).query(np.stack([X.ravel(), Y.ravel()], 1)); d = np.minimum(d.reshape(X.shape) / (g * .75), 1); q = np.random.default_rng(seed).permutation(rd)[i].reshape(X.shape)
    N1 = .56 * q + .20 * d + .24 * np.minimum(np.hypot((X - m0[0]) / m0[2], (Y - m0[1]) / m0[3]) / 1.35, 1); N2 = .74 * np.clip((X - xl) / (xr - xl), 0, 1) + .20 * q + .06 * (1 - d); k.esik = []
    for im, o_ in k.seviyeler: k.esik.append([cv2.resize(N.astype(np.float32), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR) for N in (N1, N2)])
    k.tam = k.seviyeler
def benekli(k, t, a0):
    """t anındaki maskeli küme (None: görünmez)."""
    p = (t - a0) / .85; b = (t - B0) / (B1 - B0)
    if p <= 0 or b >= 1: return None
    if p >= 1 and b <= 0: k.seviyeler = k.tam; return {}
    L = []
    for (im, o), (N1, N2) in zip(k.tam, k.esik):
        m = np.clip((p * 1.06 - N1) / .05, 0, 1) if p < 1 else np.ones_like(N1)
        if b > 0: m = m * np.clip((N2 - b * 1.03) / .03, 0, 1)
        L.append(((im * m[..., None] + .5).astype(np.uint8), o))
    k.seviyeler = L; return {}

def plan():
    X, Y, s = AGAC; G = IKLIM['gunes']; A = (X, Y); U = uzak('yagmur', ANI); K = karsi('yagmur', ANI, agac='ciplak'); PN = irmak('yagmur', U + karsi('yagmur', ANI)); N = irmak('yagmur', U + K, 'nehir_ciplak'); B = beri('yagmur', ANI); C = cerceve('yagmur', ANI, yaprak=0, ot=2125, dx=-64)
    al = lambda t: ease((t - 99.3) / .7) * (1 - ease((t - 100.45) / 1.25)); PN[0].anim = lambda t: dict(alpha=.85 * al(t)); N = [N[0], PN[0], N[1]]; H = []; r = np.random.default_rng(12)
    KM = [(k, 0) for k in _yer(KUME_ARKA, X, Y, s * 1.27)] + [(k, 1) for k in _yer(KUME_ORTA + KUME_ON, X, Y, s * 1.27)]
    im, o = K[2].seviyeler[0]; yy, xx = np.nonzero(im[..., 3] > 90); xx = xx / o + K[2].ox - X; yy = yy / o + K[2].oy - (Y - 205); aci, uz = np.arctan2(yy, xx), np.hypot(xx, yy)      # iskeletin uçları: küçük uç kümeleri
    for j, q in enumerate(np.radians(np.linspace(-188, 8, 15))): m = np.abs(aci - q) < .10 if q > -math.pi else np.abs(aci - q - 2 * math.pi) < .10; u = float(np.quantile(uz[m], .985)) - 17 if m.any() else 0; KM.append(((X + u * math.cos(q), Y - 205 + u * math.sin(q), 26 + 5 * (j % 3), 20 + 3 * (j % 2), 0), j % 2))
    for i, ((cx, cy, rx, ry, z), on) in enumerate(KM):      # hatıra: çiçek kümeleri dallardan tek tek açar, sonra tek tek dökülür
        R = G['cicek'] if on else [(p, ramp(np.array([p * .74]), G['cicek'])[0]) for p, _ in G['cicek']]; w_ = max(rx, 26); a0 = A0 + .15 * r.random()
        k = kat(f'p12_cicek{i}', lambda tv, cx=cx, cy=cy, rx=rx, ry=ry, R=R, i=i, on=on: tac(tv, [(cx, cy, w_, max(ry, 20), 0)], R, 25 * s, 'cicekkume', 1.0, 500 + i, isik=.70, tek='cicek' if on else None, tek_n=16, golge=.46, genel=.0, alt=.26, jit=.02), (cx - w_ * 1.5 - 14, cy - ry * 1.7 - 20, cx + w_ * 1.5 + 14, cy + ry * 1.7 + 20), 2.2, 500 + i, par=.60, warp=agac_warp(A, 430, 3.4, .8, .4, ANI), ton=lambda t: (.95, .93, .98))
        benek(k, 500 + i, X - 330, X + 330, (cx, cy, w_, max(ry, 20))); k.anim = lambda t, k=k, a0=a0: benekli(k, t, a0); H.append(k)
    def kopan(t):      # aşınan kenardan kopan yapraklar: 6 dilim, her dilim kendi sırası gelince
        L = []
        for j in range(6):
            q = (j + .5) / 6; x = X - 330 + 660 * q; e = math.sqrt(max(.1, 1 - ((q - .5) / .56) ** 2)); L += dokulen('petal', PETAL_G, t, (x - 48, Y - 250 - 250 * e, x + 58, Y - 190 + 10 * e), lambda x: 846 + 110 * (math.sin(x * 1.7) * .5 + .5), 0, demet=((B0 + (B1 - B0) * (.74 * q + .05), 20, .28),), seed=30 + j, par=.6, boy=11, ruz=24, dus=58, suruk=18, son=4)
        return L
    K = K[:3] + H + [('parcacik', kopan)] + K[3:]
    B[0].warp = cayir_warp(760, .0095, ANI)
    F = figur('y12', 'arka_oturan', 400, 1000, 1.22, 'ihtiyar', olcek=2.2, kaya=False, golge=False)
    poz = lambda t: dict(nefes=nefes(t, 3.4), bas=lerp(-3, 39, ease_io((t - 103.0) / 1.15, 1.9)), bas_yan=2, govde=lerp(-1, 15, ease_io((t - 103.0) / 1.3)), kok=(0, 7 * ease_io((t - 103.0) / 1.3)))
    def koltuk(tv):      # öndeki ağacın iki büyük dalı gövdeden kabararak çıksın: dip yakası + koltuk gölgesi
        r = np.random.default_rng(5)
        for Q, a, b, (gx, gy), sd in (([(1080, 400), (1062, 306), (1020, 212), (984, 150)], 44, 31, (1022, 292), 3), ([(1078, 200), (1056, 108), (1008, 30), (952, -38)], 36, 24, (1024, 104), 4)):
            n = 26; q = r.uniform(0, 1, n); tv.dab('yassi', gx + 14 * q + r.normal(0, 4, n), gy + 78 * q, r.uniform(26, 52, n), r.uniform(4, 9, n) * (1.1 - .6 * q), 1.52 + r.normal(0, .07, n), renk=ramp(r.uniform(.02, .16, n), P['kabuk']), al=.60 * (1 - .6 * q)); dal(tv, Q, a, b, P['kabuk'], sd, purtuk=.07, erit=.55)
    C.insert(1, kat('p12_koltuk', koltuk, (900, -80, 1140, 440), 1.5, 51, par=1.10, warp=C[0].warp))
    su = lambda x, y: y > KIYI_KARSI(x) + 8
    L = U + K + N + [('parcacik', lambda t: halkalar(t, (-160, 832, 1400, 1010), 100, 3, .6, (8, 28), .55, 1.0, bolge=su)), ('parcacik', lambda t: isilti(t, (-100, 832, 1400, 1010), 22, 5, .6, renk='#B9C6CC', al=.5))] + B + [('parcacik', lambda t: halkalar(t, (-300, 1400, 1500, 1950), 190, 8, 1.0, (26, 80), .6, 1.0, bolge=birikinti))] + F.katmanlar(poz) + C + [('cizim', yagmur(.95, '#BECBD4', seed=9)), ('cizim', yagmur(.55, '#C6D2DA', egim=.16, seed=19))]
    def kam(t):
        u = yolculuk((t - 101.35) / 3.5); return (640 - 150 * (t - T0) / 6.5, lerp(996, 1010, u), 1.27 * math.exp(-.020 * (t - T0)) * lerp(1, .80, u))
    return Plan('p12', T0, T1, L, Kamera(kam), son_islem=iklim(lambda t: (.86, .90, 1.0, .90, .40)))
OLAYLAR = [(98.3, 'kesme: yağmurda yalnız ihtiyar'), (99.2, 'karşı ağaç hatırada bir an çiçeklenir, söner'), (101.35, 'yavaş geri çekilme: uzun boş kıyı'), (103.0, 'ihtiyar başını eğer')]
SES_OLAYLARI = [(99.2, 'ruzgar_esinti', -9.9, 1.8), (101.35, 'gecis', -13.3, 3.0), (103.0, 'kumas', -14.8, 1.0)]
SES_ORTAM = [(98.3, 105.2, 'yagmur_ortam', -11, 0.65, {'cik': 1.1}), (98.3, 104.8, 'su_ortam', -12.5, 0.5)]
