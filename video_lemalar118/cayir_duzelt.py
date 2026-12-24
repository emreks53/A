# cayir_duzelt.py — yerleşmiş çayırı bitkilerin gerçek maskeleriyle, ekrandaki yerlerinde ölçer; gerekirse yalnız o bitkiyi biraz kaydırır ya da başka dizilişe geçirir.
# ölçüm : python3 cayir_duzelt.py [sahneler] [--adim 0.2]
# düzelt: python3 cayir_duzelt.py [sahneler] --yaz [--ot-bastan]   → cayir_duzen.json (sahneler bunu okur; imza tutmazsa hata verir)
#         --ot-bastan: ot kümelerinin yeri eski düzelmeler atılıp ilk yerlerinden yeniden aranır (çiçekler yer değiştirdiyse gerekir)
# aranan kusurlar
#   teget  iki bitkinin çiçekleri birbirine değer            ortu   öndeki bitki arkadakinin başını keser
#   sap    tek çiçeğin sapını ve dibini öndeki bitkinin çiçeği örter: çiçek ondan çıkıyormuş gibi durur
#   dip    tek çiçeğin dibi öndekinin çiçeğinin tepesine değer ayak   öbeğin ayağı öndekinin çiçeğinin ucuna oturur
#   canak  öndekinin başı, ardındaki çiçeğin çanağına ya da goncasına değer (sümbülün ucunda karanfil bitmiş gibi)
#   yaprak tek çiçeğin yaprağı ya da sapı başka bitkinin çiçeğine değer; iki tek çiçek birbirine yapışır
#   ikili  iki tek çiçeğin yaprakları kesişir: tek bitki gibi okunur
#   yigin  öndeki öbeğin çiçekleri arkadakinin dibini tam ortadan örter: iki öbek üst üste tek buket gibi durur
#   esit   aynı türden iki tek çiçek yan yana ya da çapraz komşu
#   ikiz   aynı diziliş yan yana; 0. ve 3. diziliş neredeyse bakışımlıdır, aynalısı da ikiz sayılır
#   sik    tek çiçek bir öbeğin yapraklarının önüne sıkışmış
# ot kümeleri: çiçeğin yalnız başına değil, sapına, yaprağına ve yeşil ucuna da bakılır; bitkinin sapları arasından görünen, yaprağına değen ya da tam ayağının altına düşen
# küme temiz çimene kayar (dx, dy); kümeler birbirine değmez, sokulmaz ve sıraya dizilmez; temiz yer yoksa küme dikilmez (düzende 'sahne/ot').
import sys, json, math, argparse, numpy as np, cv2
from multiprocessing import get_context
import bahce, dunya, sahneler as S
from motor import W, H
from bahce import _obek_yer, GONCA, GONCA_YER

def sprite(b, d):
    if b.get('k'): import cizim_kapi as K; return K.sp_obek_k(b['tur'], b['s'], d, b['sd']) if b['tip'] == 'o' else K.sp_tek_k(b['tur'], b['s'], b['sd'])
    return bahce.sp_obek(b['tur'], b['s'], d, b['sd']) if b['tip'] == 'o' else dunya.sp_cicek(b['tur'], b['s'], b['sd'])
_TEMEL = {}
def temel(b, d):
    """sprite → (alfa, çiçek, baş etiketi) — sprite çözünürlüğünde"""
    k = (b['tur'], b['s'], b['sd'], d, b['tip'], bool(b.get('k')))
    if k not in _TEMEL:
        sp = sprite(b, d); a = sp.arr.astype(np.int16); A = a[..., 3] > 120; r, g, bl = a[..., 0], a[..., 1], a[..., 2]; F = A & ((r > g + 10) | (bl > g + 12))
        F = cv2.morphologyEx(F.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        X = (np.arange(A.shape[1]) + 0.5) / sp.res + sp.ox - sp.pivot[0]; Y = (np.arange(A.shape[0]) + 0.5) / sp.res + sp.oy - sp.pivot[1]; s = b['s']
        if b['tip'] == 'o':
            M = [(hx, hy) for hx, hy, _, _ in _obek_yer(b['tur'], s, d, b['sd'])]
            if b['tur'] in GONCA and d in GONCA_YER: M.append((GONCA_YER[d][0] * s * 1.08, (GONCA_YER[d][1] - 0.28) * s))
        else: ys = np.where(F.any(1))[0]; M = [(0.0, float(Y[ys[0]] + Y[ys[-1]]) / 2)]
        M = np.array(M); E = np.argmin((X[None, :, None] - M[None, None, :, 0]) ** 2 + (Y[:, None, None] - M[None, None, :, 1]) ** 2, axis=2) + 1
        A[Y > 0.12 * s] = False                                              # yerdeki gölge ve ot sayılmaz
        _TEMEL[k] = (A.astype(np.uint8) * 255, (F * E).astype(np.uint8), sp.res, sp.ox - sp.pivot[0], sp.oy - sp.pivot[1])
    return _TEMEL[k]
_RES = {}
def resim(b, d, flip, m):
    """bitkinin m ölçeğinde (ekran px / yazar birimi) maskeleri: (alfa, etiketli çiçek, çiçeğe uzaklık, sol, üst, kenar payı, taç başına piksel, başa uzaklık, bitkinin bütününe uzaklık, dış zarf) — dibi (0, 0); uzaklıklar 0,1 px adımlı"""
    m = math.exp(round(math.log(m * b['sc']) / 0.012) * 0.012); k = (b['tur'], b['s'], b['sd'], d, flip, m, b['tip'], bool(b.get('k')))
    if k not in _RES:
        A, E, res, ox, oy = temel(b, d); q = m / res; h, w = max(2, int(round(A.shape[0] * q))), max(2, int(round(A.shape[1] * q)))
        A2 = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA) > 110; E2 = cv2.resize(E, (w, h), interpolation=cv2.INTER_NEAREST) * A2; x0 = ox * m
        if flip: A2, E2 = A2[:, ::-1], E2[:, ::-1]; x0 = -(ox * m + w)
        A2, E2 = np.ascontiguousarray(A2), np.ascontiguousarray(E2); P = 16; U = cv2.distanceTransform(np.pad(E2 == 0, P, constant_values=True).astype(np.uint8), cv2.DIST_L2, 3); kis = lambda q: np.minimum(255, np.round(q * 10)).astype(np.uint8)
        uz = lambda M_: kis(cv2.distanceTransform(np.pad(~M_, P, constant_values=True).astype(np.uint8), cv2.DIST_L2, 3))
        H2 = A2 & (U[P:-P, P:-P] <= 0.32 * b['s'] * m); K_ = np.zeros(A2.shape, np.uint8); nk = cv2.findNonZero(A2.astype(np.uint8))      # baş: taç, çanak, sümbülün yeşil ucu
        if nk is not None: cv2.fillConvexPoly(K_, cv2.convexHull(nk), 1)
        _RES[k] = (A2, E2, kis(U), int(round(x0)), int(round(oy * m)), P, np.bincount(E2.ravel(), minlength=9).astype(float), uz(H2), uz(A2), K_ > 0)
    return _RES[k]
def ot_resim(o, m):
    """ot kümesinin m ölçeğindeki maskesi: (alfa, sol, üst)"""
    m = math.exp(round(math.log(m * o['sc']) / 0.02) * 0.02); k = ('ot', o['s'], o['sd'], m, bool(o.get('flip')), bool(o.get('k')))
    if k not in _RES:
        if o.get('k'): import cizim_kapi as K; sp = K.sp_ot_k(o['s'], o['sd'])
        else: sp = dunya.sp_ot(o['s'], o['sd'])
        A = (sp.arr[..., 3] > 90).astype(np.uint8) * 255; q = m / sp.res; h, w = max(2, int(round(A.shape[0] * q))), max(2, int(round(A.shape[1] * q))); A = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA) > 100; x0 = (sp.ox - sp.pivot[0]) * m
        if o.get('flip'): A = np.ascontiguousarray(A[:, ::-1]); x0 = -(x0 + w)
        _RES[k] = (A, int(round(x0)), int(round((sp.oy - sp.pivot[1]) * m)))
    return _RES[k]
def pencere(a, ay, ax, b, by, bx):
    """iki dizinin ortak dikdörtgeni"""
    y0, y1, x0, x1 = max(ay, by), min(ay + a.shape[0], by + b.shape[0]), max(ax, bx), min(ax + a.shape[1], bx + b.shape[1])
    if y0 >= y1 or x0 >= x1: return None
    return (slice(y0 - ay, y1 - ay), slice(x0 - ax, x1 - ax)), (slice(y0 - by, y1 - by), slice(x0 - bx, x1 - bx)), y0, x0

AY_X, AY_Y = 0.52, 0.42                                                                # öbeğin ayağı: yarı eni ve boyu (baş boyu cinsinden)
ADIM = 0.5                                                                             # yoklama aralığı (sn): paralaks iki bitkiyi yarım saniyede birbirine değdirebilir
class Cayir:
    def __init__(s, no):
        s.no, s.sh = no, S.SAHNELER[no - 1](); s.B = s.sh.bitki; T = min(s.sh.t1, 82.8); s.T = np.linspace(s.sh.t0 + 0.02, T - 0.04, max(4, int(round((T - s.sh.t0) / ADIM)))); s.m = {}; s.tas = getattr(s.sh, 'cayir_tas', None)
        s.V = [(b['x'], b['y'], -1 if b.get('yok') else b['d'], b['flip']) for b in s.B]        # diziliş −1: dikilmez
    def yer(s, D, x, y, i):
        if (D, i) not in s.m: s.m[(D, i)] = s.sh.matris(D, s.T[i])
        m, ox, oy = s.m[(D, i)]; return W / 2 + m * (x - W / 2) + ox, H / 2 + m * (y - H / 2) + oy, m
    def cift(s, p, q, V=None, ayrinti=False):
        """p ve q bitkileri arasındaki kusurların bedeli (2,5 sn süren tam bir değme = 1; büyük bitkide daha ağır)"""
        bp, bq = s.B[p], s.B[q]; vp, vq = (V or {}).get(p, s.V[p]), (V or {}).get(q, s.V[q]); top = dict(teget=0.0, ortu=0.0, sap=0.0, dip=0.0, ayak=0.0, yaprak=0.0, ikili=0.0, yigin=0.0, esit=0.0, ikiz=0.0, sik=0.0, canak=0.0); an = {}
        if -1 in (vp[2], vq[2]): return (top, an) if ayrinti else 0.0
        for i, t in enumerate(s.T):
            if any(b['ta'] is not None and t < b['ta'] + 0.4 for b in (bp, bq)): continue
            X, Y, m = s.yer(bp['D'], vp[0], vp[1], i); X2, Y2, m2 = s.yer(bq['D'], vq[0], vq[1], i); g = 3.4 * (bp['s'] * bp['sc'] * m + bq['s'] * bq['sc'] * m2) / 2
            if abs(X - X2) > 2.6 * g or abs(Y - Y2) > 1.9 * g: continue
            ark, on = ((bp, vp, X, Y, m), (bq, vq, X2, Y2, m2)) if Y <= Y2 else ((bq, vq, X2, Y2, m2), (bp, vp, X, Y, m)); (ba, va, xa, ya, ma), (bo, vo, xo, yo, mo) = ark, on
            boy = min(ba['s'] * ba['sc'] * ma, bo['s'] * bo['sc'] * mo) / 30
            if bp['tip'] == bq['tip'] == 'o' and (bp['tur'], vp[2]) == (bq['tur'], vq[2]):                     # ikiz
                u = math.hypot(abs(xa - xo) / g, 1.5 * (yo - ya) / g); gor = min(1.0, max(0.0, min(xa, xo) + 0.5 * g) / (0.5 * g), max(0.0, W + 0.5 * g - max(xa, xo)) / (0.5 * g)) * (max(ya, yo) - 3 * boy * 30 < H)
                if u < 2.5 and gor > 0: c = 0.75 * (2.5 - u) * gor * min(1.3, 0.4 + boy) * (1.0 if vp[3] == vq[3] else 0.8 if vp[2] in (0, 3) else 0.25); top['ikiz'] += c; an.setdefault('ikiz', []).append((c, t, int(xo), int(yo)))
            Aa, Ea, Ua, xa0, ya0, _, na, UHa, UAa, _ = resim(ba, va[2], va[3], ma); Ao, Eo, Uo, xo0, yo0, P, no_, UHo, UAo, _ = resim(bo, vo[2], vo[3], mo)
            xa0, ya0, xo0, yo0 = xa0 + int(round(xa)), ya0 + int(round(ya)), xo0 + int(round(xo)), yo0 + int(round(yo))
            if bo['tip'] == ba['tip'] == 't' and ba['tur'] == bo['tur'] and 0 < xo < W and 0 < xa < W and yo < H + 10:      # aynı türden iki tek çiçek aynı hizada yan yana: kopya gibi durur
                r_ = (ba['s'] * ba['sc'] * ma + bo['s'] * bo['sc'] * mo) / 2; u, v_ = abs(xa - xo) / (2.9 * r_), abs(ya - yo) / (1.25 * r_)
                if u < 1 and v_ < 1: c = 0.45 * min(1.0, 2.2 * (1 - u)) * min(1.0, 2.0 * (1 - v_)) * min(1.3, 0.55 + boy); top['esit'] += c; an.setdefault('esit', []).append((c, t, int(xo), int(yo)))
            if bo['tip'] == ba['tip'] == 'o' and 0 < xa < W and yo0 < H and ya < H:            # iki öbek üst üste: öndekinin çiçekleri arkadakinin dibini ortadan örter
                r_ = ba['s'] * ba['sc'] * ma; hiza = 1 - abs(xa - xo) / (1.15 * r_)
                if hiza > 0:
                    y0, y1, x0, x1 = (int(round(v)) for v in (ya - 0.95 * r_, ya + 0.05 * r_, xa - 0.6 * r_, xa + 0.6 * r_)); w = pencere(Aa, ya0, xa0, Eo, yo0, xo0)
                    if w is not None:
                        k_ = np.zeros_like(Aa, bool); k_[max(0, y0 - ya0):max(0, y1 - ya0), max(0, x0 - xa0):max(0, x1 - xa0)] = True; k_ &= Aa > 0; f = float((k_[w[0]] & (Eo[w[1]] > 0)).sum()) / max(1, int(k_.sum()))
                        if f > 0.15: c = 0.7 * min(1.0, 1.8 * hiza) * min(1.0, (f - 0.15) / 0.35) * min(1.2, 0.5 + boy); top['yigin'] += c; an.setdefault('yigin', []).append((c, t, int(xa), int(ya), round(f, 2)))
            if bo['tip'] == ba['tip'] == 't' and -20 < xo < W + 20 and yo0 < H:                # iki tek çiçek: yapraklar kesişince tek bitki gibi okunur
                w = pencere(Aa, ya0, xa0, Ao, yo0, xo0); f = float((Aa[w[0]] & Ao[w[1]]).sum()) / max(1, min(int(Ao.sum()), int(Aa.sum()))) if w is not None else 0.0
                if f > 0.012: c = min(1.0, 0.35 + f / 0.10) * min(1.3, 0.4 + boy); top['ikili'] += c; an.setdefault('ikili', []).append((c, t, int(xo), int(yo)))
            if (bo['tip'], ba['tip']) == ('t', 'o') and 0 < xo < W and yo0 < H:                # tek çiçek öndeki: öbeğin yapraklarını ne kadar kapatıyor
                w = pencere(Aa, ya0, xa0, Ao, yo0, xo0); f = float((Aa[w[0]] & Ao[w[1]]).sum()) / max(1, int(Ao.sum())) if w is not None else 0.0
                if f > 0.12: c = 0.8 * min(1.0, (f - 0.12) / 0.35) * min(1.3, 0.4 + boy); top['sik'] += c; an.setdefault('sik', []).append((c, t, int(xo), int(yo)))
            if ba['tip'] == 't' and 0 < xa < W and ya < H:                                     # tek çiçeğin dibi öndekinin çiçeğine değiyor: onun tepesinde bitmiş gibi durur
                r_ = ba['s'] * ba['sc'] * ma; y0, y1, x0, x1 = (int(round(v)) for v in (ya - 0.45 * r_ - yo0 + P, ya + 0.12 * r_ - yo0 + P, xa - 0.30 * r_ - xo0 + P, xa + 0.30 * r_ - xo0 + P)); U_ = Uo[max(0, y0):max(0, y1) + 1, max(0, x0):max(0, x1) + 1] / 10.0
                mn, sin = float(U_.min()) if U_.size else 99.0, 5.0 + 7.0 * boy
                if mn < sin: c = min(1.0, (sin - mn) / (sin - 2.0)) * min(1.3, 0.35 + boy); top['dip'] += c; an.setdefault('dip', []).append((c, t, int(xa), int(ya), round(mn, 1)))
            if ba['tip'] == 'o' and 0 < xa < W and ya < H + 0.4 * ba['s'] * ba['sc'] * ma:      # öbeğin ayağı öndekinin çiçeğinin ucuna basıyor: ondan bitmiş gibi durur
                r_ = ba['s'] * ba['sc'] * ma; y0, y1, x0, x1 = (int(round(v)) for v in (ya - AY_Y * r_ - yo0 + P, ya + 0.10 * r_ - yo0 + P, xa - AY_X * r_ - xo0 + P, xa + AY_X * r_ - xo0 + P)); U_ = UHo[max(0, y0):max(0, min(y1, H - yo0 + P)) + 1, max(0, x0):max(0, x1) + 1] / 10.0
                if U_.size:
                    sin = 3.5 + 4.0 * boy; ag = 1 - 0.72 * np.abs(np.arange(max(0, x0), max(0, x0) + U_.shape[1]) - (xa - xo0 + P)) / (AY_X * r_); f = float((np.clip((sin - U_) / (sin - 1.5), 0, 1) * ag[None]).max())
                    if f > 0.02: c = 0.8 * f * min(1.3, 0.35 + boy); top['ayak'] += c; an.setdefault('ayak', []).append((c, t, int(xa), int(ya), round(f, 2)))
            if 't' in (ba['tip'], bo['tip']):
                L_ = []
                if ba['tip'] == 't': L_.append((Aa, xa0, ya0, UAo if bo['tip'] == 't' else UHo, xo0, yo0))
                if bo['tip'] == 't': L_.append((Ao, xo0, yo0, UAa if ba['tip'] == 't' else UHa, xa0, ya0))
                mn = 99.0
                for M_, mx, my, Uz, ux, uy in L_:
                    w = pencere(M_, my, mx, Uz, uy - P, ux - P)
                    if w is None: continue
                    g_ = M_[w[0]].copy(); g_[:max(0, -w[2])] = False; g_[max(0, H - w[2]):] = False; g_[:, :max(0, -w[3])] = False; g_[:, max(0, W - w[3]):] = False
                    if g_.any(): mn = min(mn, float(Uz[w[1]][g_].min()) / 10)
                if mn < 3.5: c = 0.35 * min(1.0, (3.5 - mn) / 2.0) * min(1.3, 0.35 + boy); top['yaprak'] += c; an.setdefault('yaprak', []).append((c, t, int(xo), int(yo), round(mn, 1)))
            HA = UHa[P:-P, P:-P] == 0; w = pencere(HA, ya0, xa0, UHo, yo0 - P, xo0 - P)         # çanaklar da başın parçasıdır: sümbülün ucu arkadaki karanfilin çanağına değerse çiçek onun tepesinde bitmiş gibi durur
            if w is not None:
                g_ = HA[w[0]] & ~np.pad(Ao, P)[w[1]]; g_[:max(0, -w[2])] = False; g_[max(0, H - w[2]):] = False; g_[:, :max(0, -w[3])] = False; g_[:, max(0, W - w[3]):] = False
                if g_.any():
                    u = np.where(g_, UHo[w[1]] / 10.0, 99.0); mn = float(u.min())
                    if mn < 3.5: c = 0.5 * min(1.0, (3.5 - mn) / 2.0) * min(1.3, 0.35 + boy); top['canak'] += c; j = np.unravel_index(int(u.argmin()), u.shape); an.setdefault('canak', []).append((c, t, int(j[1] + w[3]), int(j[0] + w[2]), round(mn, 1)))
            w = pencere(Ea, ya0, xa0, Uo, yo0 - P, xo0 - P)
            if w is None: continue
            sa, su, y0, x0 = w; e = Ea[sa].copy(); h, w_ = e.shape; yy0, xx0 = max(0, -y0), max(0, -x0); yy1, xx1 = min(h, H - y0), min(w_, W - x0)
            if yy1 <= yy0 or xx1 <= xx0: continue
            kad = np.zeros_like(e, bool); kad[yy0:yy1, xx0:xx1] = True; A_ = np.pad(Ao, P)[su]; gizli = (e > 0) & A_ & kad; acik = (e > 0) & ~A_ & kad
            for l in np.unique(e[gizli]):                                                      # başın örtülen payı
                f = float((gizli & (e == l)).sum()) / max(1.0, na[l]);
                if na[l] < 60: continue
                if 0.05 < f: c = (0.5 if f < 0.92 else 1.0) * min(1.0, f / 0.25) * boy; top['ortu'] += c; ys, xs = np.where(gizli & (e == l)); an.setdefault('ortu', []).append((c, t, int(xs.mean() + x0), int(ys.mean() + y0)))
            if acik.any():
                u = np.where(acik, Uo[su] / 10.0, 99.0); mn = float(u.min())
                sin = 4.0 + 3.0 * boy                                                          # rüzgârda başlar birkaç piksel oynar: arada en az bu kadar zemin kalmalı
                if mn < sin: c = min(1.0, (sin - mn) / (sin - 2.0)) ** 1.3 * min(1.3, 0.35 + boy); top['teget'] += c; j = np.unravel_index(int(u.argmin()), u.shape); an.setdefault('teget', []).append((c, t, int(j[1] + x0), int(j[0] + y0), round(mn, 1)))
            if ba['tip'] == 't':                                                               # tek çiçeğin sapı ve yaprakları öndekinin ardında, başı görünür
                sp_ = (Aa > 0) & (Ea == 0); w = pencere(sp_, ya0, xa0, Ao, yo0, xo0)
                if w is not None:
                    q = sp_[w[0]] & Ao[w[1]]; cc = Eo[w[1]] > 0; f = float((q & cc).sum() + 0.4 * (q & ~cc).sum()) / max(1, sp_.sum()); fb = float(gizli.sum()) / max(1, (Ea > 0).sum())
                    if f > 0.10 and fb < 0.6 and 0 < xa < W and ya0 < H: c = min(1.0, (f - 0.10) / 0.25) * min(1.3, 0.2 + boy); top['sap'] += c; an.setdefault('sap', []).append((c, t, int(xa), int(ya)))
        n = 2.5 / (s.T[1] - s.T[0]); top = {k: v / n for k, v in top.items()}; return (top, an) if ayrinti else sum(top.values())
    def komsu(s, p, x=None):
        """p'ye bir an olsun yakın duran bitkiler"""
        L = []
        for q in range(len(s.B)):
            if q == p or s.V[q][2] == -1: continue
            for i in range(len(s.T)):
                X, Y, m = s.yer(s.B[p]['D'], s.V[p][0], s.V[p][1], i); X2, Y2, m2 = s.yer(s.B[q]['D'], s.V[q][0], s.V[q][1], i); g = 3.4 * (s.B[p]['s'] * m + s.B[q]['s'] * m2) / 2
                if abs(X - X2) < 3.3 * g and abs(Y - Y2) < 2.4 * g and -g < X < W + g: L.append(q); break
        return L
    def zeminde(s, p, x, y):
        """aşağı ya da yukarı kayan bitkinin dibi çayırda kalır: kenar taşının en az 16 px önünde (taş yoksa yukarı kaymaz)"""
        if s.tas is None: return y >= s.B[p]['ilk'][1]
        return all(s.yer(s.B[p]['D'], x, y, i)[1] - s.yer(1000, 540, s.tas + 15, i)[1] >= 16 for i in range(0, len(s.T), 3))
    def ot_zeminde(s, o, x, y):
        if s.tas is None: return y >= o['ilk_y']
        return all(s.yer(o['D'], x, y, i)[1] - s.yer(1000, 540, s.tas + 15, i)[1] >= 14 for i in range(0, len(s.T), 3))
    def aralik(s, p, v, K):
        """iki bitki aynı kökten çıkmış gibi durmaz: dipleri arasındaki en küçük uzaklık (yerleştirmedeki kural)"""
        c = 0.0; b = s.B[p]; g = (1.7 if b['tip'] == 'o' else 0.95) * b['s'] * b['sc']; h = (3.9 if b['tip'] == 'o' else 2.3) * b['s'] * b['sc']
        for q in K:
            o = s.B[q]; go = (1.7 if o['tip'] == 'o' else 0.95) * o['s'] * o['sc']; ho = (3.9 if o['tip'] == 'o' else 2.3) * o['s'] * o['sc']; es = 1.95 if o['tur'] == b['tur'] else 1.12
            for i in (0, len(s.T) // 2, len(s.T) - 1):
                X, Y, m = s.yer(b['D'], v[0], v[1], i); X2, Y2, m2 = s.yer(o['D'], s.V[q][0], s.V[q][1], i); u = math.hypot(abs(X - X2) / ((g * m + go * m2) / 2), 1.25 * abs(Y - Y2) / (h * m if Y > Y2 else ho * m2))
                if u < es: c += (es - u) / es
        return c / 3
    def rapor(s, esik=0.10):
        L = []
        for p in range(len(s.B)):
            for q in s.komsu(p):
                if q < p: continue
                top, an = s.cift(p, q, ayrinti=True)
                if sum(top.values()) >= esik: k = max(top, key=top.get); L.append((sum(top.values()), p, q, top, max(an[k])[1:]))
        return sorted(L, reverse=True)
    def duzelt(s, tur=3, esik=0.10):
        """en çok kusuru olan çiftten başlayarak: iki bitkiden hangisinin hangi küçük değişikliği toplam bedeli en çok azaltıyorsa o uygulanır"""
        for a in range(tur):
            L = s.rapor(esik); n = 0
            for c0, p, q, top, yer in L:
                if s.cift(p, q) < esik: continue                                        # önceki bir düzeltmeyle çözülmüş
                en = None
                for z in (p, q):
                    b = s.B[z]; v = s.V[z]; K = s.komsu(z); eski = sum(s.cift(z, o) for o in K) + 0.8 * s.aralik(z, v, K); ix, iy, id_, ifl = b['ilk']
                    if b.get('k'): continue
                    yer_ = [(kx, 0.0) for kx in (0, .12, -.12, .25, -.25, .4, -.4, .6, -.6, .85, -.85, 1.1, -1.1, 1.4, -1.4) + ((1.8, -1.8, 2.3, -2.3, 2.8, -2.8, 3.4, -3.4, 4.2, -4.2, 5.0, -5.0) if b['tip'] == 't' else ())]
                    if b['tip'] == 't': yer_ += [(kx, ky) for ky in (.4, -.4, .8, -.8, 1.2, -1.2, 1.6, -1.6) for kx in (0, .4, -.4, .8, -.8, 1.3, -1.3, 1.9, -1.9, 2.6, -2.6)]
                    elif s.tas is not None: yer_ += [(kx, ky) for ky in (.18, -.18, .36, -.36, .54, -.54, .72, -.72, .9) for kx in (0, .25, -.25, .5, -.5, .85, -.85)]
                    for kx, ky in sorted(yer_, key=lambda q: math.hypot(*q)):
                        x, y = ix + kx * b['s'] * b['sc'], iy + ky * b['s'] * b['sc']
                        if ky and not s.zeminde(z, x, y): continue
                        for d, fl in ([(id_, ifl)] + [(e, f) for f in (ifl, not ifl) for e in range(4) if (e, f) != (id_, ifl)] if b['tip'] == 'o' else [(0, False), (0, True)]):
                            y_ = (x, y, d, fl)
                            if y_ == v: continue
                            c = 0.8 * s.aralik(z, y_, K) + 0.10 * math.hypot(kx, ky) + (0.02 if (d, fl) != (id_, ifl) else 0.0)
                            if en is not None and c - eski >= en[0]: continue
                            for o in K:
                                c += s.cift(z, o, {z: y_})
                                if en is not None and c - eski >= en[0]: break
                            else:
                                if en is None or c - eski < en[0]: en = (c - eski, z, y_)
                if en is not None and en[0] < -0.04: s.V[en[1]] = en[2]; n += 1
            print(f'  S{s.no} tur {a + 1}: {len(L)} çift, {n} değişiklik', flush=True)
            if not n: break
        for c0, p, q, top, yer in s.rapor(0.15):                                                # temiz yeri kalmayan küçük tek çiçek dikilmez
            if s.cift(p, q) < 0.15: continue
            Z = [(sum(s.cift(z, o) for o in s.komsu(z)), z) for z in (p, q) if s.B[z]['tip'] == 't' and s.B[z]['s'] <= 20 and not s.B[z].get('k')]
            if Z: z = max(Z)[1]; print(f"  S{s.no} dikilmez: {s.B[z]['imza']} @ {yer}", flush=True); s.V[z] = (*s.B[z]['ilk'][:2], -1, False)
    def ot_bedel(s, o, x, y=None, ayr=False, sinir=1e9):
        """buraya dikilen ot kümesinin bir çiçeğin başına, sapına ya da yaprağına değdiği, öbeğin saplarının arasından göründüğü ya da bitkinin dibinde kök gibi durduğu süre (sn, ağırlıklı)"""
        top = 0.0; en = (0,); y = o['y'] if y is None else y; n = len(s.T); dt = s.T[1] - s.T[0]
        for i in [j for a in range(5) for j in range(a, n, 5)]:                                 # seyrekten sıka: kötü yer çabuk elenir
            t = s.T[i]; X, Y, m = s.yer(o['D'], x, y, i); A, x0, y0 = ot_resim(o, m); h, w_ = A.shape; x0, y0 = x0 + int(round(X)), y0 + int(round(Y))
            if X < -20 or X > W + 20 or y0 > H: continue
            c = 0.0
            for p in s.yakin(o, i, X, Y, m):
                b, v = s.B[p], s.V[p]
                if b['ta'] is not None and t < b['ta'] + 0.4: continue
                X2, Y2, m2 = s.yer(b['D'], v[0], v[1], i); Ap, Ep, _, xp, yp, P, _, Up, UAp, Kp = resim(b, v[2], v[3], m2); xp, yp = xp + int(round(X2)), yp + int(round(Y2)); w = pencere(A, y0, x0, Up, yp - P, xp - P); boy = min(1.0, 0.45 + b['s'] * b['sc'] * m2 / 60)
                if w is not None and A[w[0]].any():
                    mn = float(Up[w[1]][A[w[0]]].min()) / 10; my = float(UAp[w[1]][A[w[0]]].min()) / 10
                    if mn < 4.5: c = max(c, min(1.0, (4.5 - mn) / 3.0) * boy)                    # baş, çanak, sümbülün yeşil ucu
                    if my < 3.0: c = max(c, 0.6 * min(1.0, (3.0 - my) / 2.0) * boy)              # sap ve yaprak
                w = pencere(A, y0, x0, Kp, yp, xp)
                if w is not None:                                                                 # sapların arasında
                    f = float((A[w[0]] & Kp[w[1]]).sum()) / max(1, int(A.sum()))
                    if f > 0.10: c = max(c, 0.6 * min(1.0, (f - 0.10) / 0.25) * boy)
                r_ = b['s'] * b['sc'] * m2
                if abs(X - X2) < 0.5 * r_ + 0.3 * w_ and -0.6 * h < y0 - Y2 < 0.20 * r_ + 2: c = max(c, 0.5)      # dibin hemen altında: kök gibi durur
            top += c * dt
            if c > en[0]: en = (c, round(float(t), 2), int(X), int(Y))
            if top > sinir: break
        return (top, en) if ayr else top
    def ot_yolu(s, o, x, y):
        """ot kümesinin sahne boyunca ekrandaki yeri ve ölçeği: (an, [X, Y, ölçek])"""
        return np.array([s.yer(o['D'], x, y, i) for i in range(len(s.T))])
    def ot_sokulur(s, o, x, y, K, ax, ay):
        """ikisi de görünürken başka bir kümeye ax × ay küme boyundan yakın düşüyor mu (derinlikleri farklıdır: kamera yürürken birbirlerine kayarlar)"""
        A = s.ot_yolu(o, x, y); b = o['s'] * o['sc']; g = lambda B, r: (B[:, 0] > -r * B[:, 2]) & (B[:, 0] < W + r * B[:, 2]) & (B[:, 1] < H + r * B[:, 2]); ga = g(A, 1.6 * b)
        for p in K:
            c = p['s'] * p['sc']; B = s.ot_yolu(p, p['x'], p['y']); gb = ga & g(B, 1.6 * c); r = (b * A[:, 2] + c * B[:, 2]) / 2
            if (gb & (np.hypot((A[:, 0] - B[:, 0]) / (ax * r), (A[:, 1] - B[:, 1]) / (ay * r)) < 1)).any(): return True
        return False
    def yakin(s, o, i, X, Y, m):
        L = []
        for p, b in enumerate(s.B):
            if s.V[p][2] == -1: continue
            X2, Y2, m2 = s.yer(b['D'], s.V[p][0], s.V[p][1], i); g = 2.6 * b['s'] * b['sc'] * m2 + 1.4 * o['s'] * m + 6
            if abs(X - X2) < g and -1.2 * o['s'] * m - 6 < Y - Y2 + 4.6 * b['s'] * b['sc'] * m2 and Y - Y2 < 1.6 * o['s'] * m + 6: L.append(p)
        return L
    def yaz(s):
        return {str(i): dict(imza=b['imza'], dx=round(v[0] - b['ilk'][0], 2), dy=round(v[1] - b['ilk'][1], 2), d=max(0, int(v[2])), flip=bool(v[3]), **(dict(yok=True) if v[2] == -1 else {})) for i, (b, v) in enumerate(zip(s.B, s.V)) if v != b['ilk']}
OT_BASTAN = False
OT_YER = sorted(((u, v) for v in (0, .8, -.8, 1.6, -1.6, 2.4, -2.4, 3.2, -3.2) for u in (0, .7, -.7, 1.1, -1.1, 1.5, -1.5, 2.0, -2.0, 2.6, -2.6, 3.3, -3.3, 4.0, -4.0, 5.0, -5.0, 6.2, -6.2, 7.5, -7.5)), key=lambda q: math.hypot(q[0], 1.3 * q[1]))
def ot_duzelt(C_, yaz, esik=0.12):
    """aynı ot kümesi birkaç sahnede olabilir (10. ve 11. sahnenin tarhı): hepsinde temiz olan en yakın yer seçilir; yerinde temiz duran kıpırdatılmaz"""
    G = {}; out = []; D = {c.sh.ad: {} for c in C_}
    for c in C_:
        for o in getattr(c.sh, 'otlar', []): G.setdefault(f"{o['s']}_{o['ilk']:.1f}_{o['ilk_y']:.1f}", []).append((c, o))
    say = [0, 0, 0]
    def bed(L, dx, dy, sinir=1e9):
        q = 0.0
        for c, o in L:
            q += c.ot_bedel(o, o['ilk'] + dx, o['ilk_y'] + dy, sinir=sinir)
            if q > sinir: break
        return q
    simdi = {}
    for k, L in G.items():
        o0 = L[0][1]
        if OT_BASTAN and yaz: [o.update(x=o['ilk'], y=o['ilk_y'], yok=False) for _, o in L]
        simdi[k] = 0.0 if o0['yok'] else bed(L, o0['x'] - o0['ilk'], o0['y'] - o0['ilk_y'])
        if simdi[k] >= esik: say[0] += 1; out.append((simdi[k], k, [c.ot_bedel(o, o['x'], ayr=True)[1] for c, o in L]))
        if yaz and simdi[k] >= 0.05: [o.update(yok=True) for _, o in L]                         # yeri değişecekler önce kaldırılır, kalanlara göre yerleşir
    for k, L in sorted(G.items(), key=lambda q: q[1][0][1]['s']):                                # birbirine değen iki kümeden küçüğü yer değiştirir
        if not L[0][1]['yok'] and any(c.ot_sokulur(o, o['x'], o['y'], [p for p in c.sh.otlar if p is not o and not p['yok']], 2.1, 1.15) for c, o in L):
            say[0] += 1; out.append((9.9, k, [(0, 'kümeye değer')]))
            if yaz: [o.update(yok=True) for _, o in L]
    for k, L in sorted(G.items(), key=lambda q: -q[1][0][1]['s']):
        o0 = L[0][1]; kx, ky = o0['x'] - o0['ilk'], o0['y'] - o0['ilk_y']; b_ = o0['s'] * o0['sc']
        q = dict(yok=True) if o0['yok'] else dict(dx=round(kx, 2), **({'dy': round(ky, 2)} if ky else {})) if kx or ky else None
        if yaz and o0['yok']:
            q = dict(yok=True); komsu = [[p for p in c.sh.otlar if p is not o and not p['yok']] for c, o in L]
            for ax, ay in ((6.0, 2.6), (3.6, 1.8)):                                             # iki küme birbirine yakın durmaz, sıraya dizilmez
                for u, v in OT_YER:
                    dx, dy = u * b_, v * b_; x_, y_ = o0['ilk'] + dx, o0['ilk_y'] + dy
                    if any(c.ot_sokulur(o, x_, y_, K, ax, ay) for (c, o), K in zip(L, komsu)): continue
                    if v and not all(c.ot_zeminde(o, x_, y_) for c, o in L): continue
                    if bed(L, dx, dy, 0.05) < 0.05:
                        q = dict(dx=round(dx, 2), **({'dy': round(dy, 2)} if v else {})) if u or v else None
                        for _, o in L: o.update(x=o['ilk'] + dx, y=o['ilk_y'] + dy, yok=False)
                        break
                if not (q and q.get('yok')): break
            say[2 if q and q.get('yok') else 1] += 1
        if q:
            for c, _ in L: D[c.sh.ad][k] = q
    return D, out, say
def is_(a):
    no, yaz = a; c = Cayir(no); out = [f'S{no}: {len(c.B)} bitki']
    if yaz: c.duzelt()
    L = c.rapor(); out[0] += f' | {len(L)} çift, bedel {sum(q[0] for q in L):.2f}'
    for q in L[:14]: p_, q_ = c.B[q[1]], c.B[q[2]]; out.append(f"   {q[0]:.2f} {p_['tur']}{p_['s']}#{q[1]} – {q_['tur']}{q_['s']}#{q[2]} " + ' '.join(f'{k}={v:.2f}' for k, v in q[3].items() if v > 0.02) + f'  @ {q[4]}')
    if no in (10, 11): return {c.sh.ad: c.yaz()}, '\n'.join(out)
    O, l, say = ot_duzelt([c], yaz); ot_yazi(no, c.sh.otlar, l, say, out); return {c.sh.ad: c.yaz(), c.sh.ad + '/ot': O[c.sh.ad]}, '\n'.join(out)
def ot_yazi(no, O, l, say, out):
    out.append(f'   ot S{no}: {len(O)} küme, {say[0]} sorunlu, {say[1]} kaydı, {say[2]} kaldırıldı' + ' | '.join([''] + [f'{q[0]:.1f} sn {q[1]} @ {max(q[2])[1:]}' for q in sorted(l, key=lambda q: -q[0])[:6]]))
def tarh_(yaz):
    """10. ve 11. sahnenin ortak tarhındaki otlar"""
    C_ = [Cayir(10), Cayir(11)]; D, l, say = ot_duzelt(C_, yaz); out = []; ot_yazi('10+11', C_[1].sh.otlar, l, say, out); return {k + '/ot': v for k, v in D.items()}, out[0]
def kos(a): return tarh_(a[1]) if a[0] == 'tarh' else is_(a)
if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('sahneler', nargs='?', default='1,4,5,6,8,9,10,11'); A.add_argument('--yaz', action='store_true'); A.add_argument('--adim', type=float, default=ADIM); A.add_argument('--ot-bastan', action='store_true'); A = A.parse_args(); ADIM = A.adim; OT_BASTAN = A.ot_bastan; N = [int(q) for q in A.sahneler.split(',')]
    D = json.load(open('cayir_duzen.json', encoding='utf-8')) if A.yaz and __import__('os').path.exists('cayir_duzen.json') else {}
    with get_context('fork').Pool(3) as h:
        for y, r in h.imap(kos, [(n, A.yaz) for n in N] + ([('tarh', A.yaz)] if {10, 11} & set(N) else []), chunksize=1):
            print(r, flush=True)
            if A.yaz: D.update(y)
    if A.yaz: json.dump({k: v for k, v in D.items() if v}, open('cayir_duzen.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('yazıldı', {k: len(v) for k, v in D.items()})
