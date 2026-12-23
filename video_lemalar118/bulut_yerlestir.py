# bulut_yerlestir.py — bulut kurdelelerinin yerini render tabanlı tarayarak seçer, bulutlar.json'a yazar.
# Her dünya (aynı bulut listesini kullanan sahneler) için 0.1 sn arayla gök ve bulut katmanları dışındaki her şey
# (ağaç, kubbe, minare, kapı, figür, zemin) 1/4 ölçekte çizilir; maske ~28 px (tam boy) genişletilir.
# Bulutlar büyükten küçüğe tek tek yerleştirilir: hiçbir karede engele ya da önceki bir buluta değmeyen adaylar
# arasından, karede az bulut olan anlarda görünen ve öbür bulutlardan uzak duranı seçilir. Her bulut iki biçimde (aslı ve yatay
# aynası) denenir: en yakın komşusuyla aynı biçimde olan ve bir başkasının tam üstünde/altında asılı duran aday puan kaybeder.
# Üç kurdele aynı çapraz çizgide eşit aralıkla basamak gibi dizilmez (merdiven() cezası): örnek görselde dağınık dururlar.
# Kapının (ağacın, kubbenin) ardında TÜMÜYLE gizlenen kurdele engelsiz sayılır; yarım gizlenen yalnız kameranın hızlı anında (HIZLI) olabilir.
# kullanım: python3 bulut_yerlestir.py [dünya ...] [--kus N] [--deneme]   (dünyalar: k1 k9 k10 k11 d2 d4 d5 d6 d7 d8)
# Dünyalar ayrı süreçlerde aynı anda yerleştirilir; --deneme sonucu yalnız yazdırır (bulutlar.json değişmez).
import sys, json, os, math, numpy as np, skia, cv2
from multiprocessing import get_context
cv2.setNumThreads(1)          # her dünya kendi sürecinde: çekirdek başına bir iş
import sahneler as S
import motor
import dunya
from motor import W, H

SC = 0.25            # maske ölçeği
GEN = 7              # engel genişletme (maske pikseli; tam boyda ~28 px)
BGEN = 4             # buluttan buluta pay
KUS_PAY = 0          # bir kuşun kurdelenin önünden geçebileceği kare sayısı (0.1 sn adım): beyaz üstüne beyaz okunmaz, hiç değmesin
KUS_GEN = 5          # kuşun çevresindeki pay (maske pikseli; tam boyda ~20 px)
UST = 36             # insan figürünün üstünde ek boşluk (maske pikseli; tam boyda ~145 px; GEN ile ~170 px)
KAPI_GEN = {1: 16, 9: 20, 10: 20, 11: 20}      # kapı sahnelerinde mazgal ve kornişe pay (tam boyda ~65–80 px): kurdelenin ucu kapıya kanca gibi takılmasın
NESNE_UST = 15       # d dünyalarında alemin, minarenin ve ağaç tepesinin üstünde ek boşluk (tam boyda ~60 px; GEN ile ~90 px)
ADIM = 0.1
MERDIVEN = 2.4       # üç kurdelenin bir çizgiye dizilmesinin cezası (bir bulutun getirisi en çok 1)
HIZLI = {1: (2.2, 4.7), 9: (71.4, 72.1), 11: (81.1, 83.7)}      # kamera yolculuğunun hızlı bölümü: kapı kurdelenin önünden süpürerek geçer; değme yalnız bu aralıkta serbest
def agirlik(n, tavan):
    """karede zaten n bulut varken bir tane daha görünmesinin değeri (tavan: gök alanına göre en çok bulut)"""
    return [1.0, 1.0, 0.85, 0.7, 0.55][n] if n < tavan else -0.8 * (n - tavan + 1)
DUNYALAR = {'k1': [1], 'k9': [9], 'k10': [10], 'k11': [11], 'd2': [2], 'd4': [4], 'd5': [5], 'd6': [6], 'd7': [7], 'd8': [8]}
# sahnenin ilk karesindeki düzen: {bulut sırası: (merkez x, y — tam boy px, biçim: 0 aslı, 1 ayna)}. Art arda gelen sahneler aynı üçlüyle açılmasın diye
# bir çekimdir; boşluk ve engel kuralları yine önde gelir
ACILIS = {'d2': {0: (790, 200, 0), 2: (215, 105, 1)},
          'd6': {0: (760, 235, 1), 2: (235, 120, 0)},
          'd7': {3: (225, 105, 1), 1: (560, 290, 0), 0: (890, 160, 1)},
          'd8': {0: (800, 215, 0), 1: (440, 95, 1), 2: (215, 340, 0)}}
CEKIM, CEKIM_R = 1.6, 260.0
ELLE = {'k11'}       # yeri elle verildi: açılışta sol üstteki boş gökte durur, kamera itişinde kapı önünden geçip kapatır; ancak adı yazılırsa yeniden aranır
SAYI = {'k1': 1, 'k11': 1, 'd2': 2, 'd6': 2, 'd7': 3}      # yerleştirilecek en çok kurdele: sakin kalsın, insanın başının üstünde üst üste binmesin
TAVAN = {'k10': 1, 'd6': 2}   # kapının solunda dar bir gök parçası: ikinci kurdele birincinin altında çengel gibi asılı kalıyor
MW, MH = int(W * SC), int(H * SC)

def merdiven(cx, cy, noktalar):
    """aday merkezleri (cx: (n,), cy: (m,)) ile kareye yerleşmiş bulutlardan herhangi ikisi bir çizgi üstünde diziliyorsa
    1'e yaklaşan (m, n) ceza alanı döner; aralıklar eşit olmasa da üç basamaklı merdiven gibi okunduğu için yalnız çok yakın
    ya da çok uzak duran aday kurtulur"""
    out = np.zeros((len(cy), len(cx)))
    X, Y = cx[None, :], cy[:, None]
    for a in range(len(noktalar)):
        for b in range(a + 1, len(noktalar)):
            (ax, ay), (bx, by) = noktalar[a][:2], noktalar[b][:2]
            vx, vy = bx - ax, by - ay; L = math.hypot(vx, vy)
            if L < 60 or L > 620: continue
            u = ((X - ax) * vx + (Y - ay) * vy) / (L * L)                    # a=0, b=1 olacak biçimde çizgi üstündeki yer
            dik = np.abs((X - ax) * vy - (Y - ay) * vx) / L                  # çizgiye uzaklık (px)
            yer = np.maximum.reduce([np.clip(1 - np.abs(u - c) / 0.95, 0, 1) for c in (-1.0, 2.0)] + [np.clip(1 - np.abs(u - 0.5) / 0.45, 0, 1)])
            out = np.maximum(out, np.clip(1.6 - dik / 60, 0, 1) * np.clip(yer * 2.6, 0, 1))
    return out

def _maske(arg):
    i, ts = arg
    S.OLAY.clear()
    sh = S.SAHNELER[i - 1]()
    out = []
    for t in ts:
        ms = []
        # üç geçiş: (1) figürsüz sahne, (2) yalnız insan figürleri, (3) yalnız kuşlar
        for kus, mod in ((False, 'figursuz'), (False, 'figur'), (True, None)):
            motor.MASKE_FILTRE[:] = [mod, 0]
            surf = skia.Surface(MW, MH); cv = surf.getCanvas(); cv.clear(skia.Color(0, 0, 0, 0))
            cv.scale(SC, SC)
            for D, d in sh.katmanlar:
                if D in (8000, 5000) or getattr(d, 'kus', False) != kus: continue
                s, ox, oy = sh.matris(D, t)
                cv.save(); cv.translate(W / 2 + ox, H / 2 + oy); cv.scale(s, s); cv.translate(-W / 2, -H / 2)
                d.ciz(cv, t, 1.0); cv.restore()
            a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3]
            ms.append((a > 40).astype(np.uint8))
        motor.MASKE_FILTRE[:] = [None, 0]
        el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        m = cv2.dilate(ms[0], el(KAPI_GEN.get(i, GEN)))
        if i in (2, 4, 5, 6, 7, 8): m = cv2.dilate(m, np.ones((NESNE_UST + 1, 1), np.uint8), anchor=(0, 0))      # yukarı doğru (kapı sahnelerinde gök dar, orada yok)
        if HIZLI.get(i, (9e9, 0))[0] <= t <= HIZLI.get(i, (9e9, 0))[1]: m[:] = 0
        # insan figürü: kurdele başın üstünde asılı durmasın (gölgelik / bulut motifi gibi okunmasın)
        m |= cv2.dilate(cv2.dilate(ms[1], el(GEN)), np.ones((UST + 1, 1), np.uint8), anchor=(0, 0))
        out.append(np.stack([m, cv2.dilate(ms[2], el(KUS_GEN)), ms[0]]))   # [engel, kuş, örten (genişletilmemiş)]
    return np.array(out)

def kareler(sahneler):
    """[(sahne, t, kamera matrisi D=5000)], maskeler"""
    isler = []
    for i in sahneler:
        sh = S.SAHNELER[i - 1]()
        ts = list(np.arange(sh.t0, sh.t1 - 1e-6, ADIM))
        for k in range(0, len(ts), 12):
            isler.append((i, ts[k:k + 12]))
    MK = np.concatenate([_maske(a) for a in isler])
    bilgi = []
    for (i, ts) in isler:
        sh = S.SAHNELER[i - 1]()
        for t in ts:
            bilgi.append((i, t, sh.t0, sh.matris(5000, t)))
    return bilgi, MK[:, 0], MK[:, 1], MK[:, 2]

def sablon(sp, s):
    a = sp.arr[..., 3].astype(np.float32) / 255
    w = max(1, int(round(a.shape[1] / sp.res * s * SC))); h = max(1, int(round(a.shape[0] / sp.res * s * SC)))
    return (cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA) > 0.25).astype(np.float32)

def yerlestir(ad):
    seed, liste = S.bulut_listesi(ad)
    liste = [tuple(b[:5]) for b in S.BULUT_VARSAYILAN[ad][1]]
    oz = dunya.bulut_ozellik(liste, seed)
    bilgi, M, K, ORT = kareler(DUNYALAR[ad])
    nF = len(bilgi)
    tavan = TAVAN.get(ad) or int(np.clip(round((1 - M.mean()) / 0.065), 1, 5))   # örnek görselde karede ~5 bulut kurdelesi var
    gunluk = [f'{ad}: {nF} kare, engel oranı %{M.mean() * 100:.1f}, karede en çok {tavan} bulut']
    dolu = np.zeros_like(M)                          # yerleşmiş bulutlar (genişletilmiş)
    say = np.zeros(nF)                               # karede görünen bulut sayısı
    merkezler = [[] for _ in range(nF)]
    xs = np.arange(-1700, 2900, 10.0); ys = np.arange(120, 660, 10.0)
    sira = sorted(range(len(liste)), key=lambda j: -liste[j][2] * liste[j][3])
    sonuc = [None] * len(liste)
    for j in sira:
        x0, y0, L, tt, v = liste[j]
        if sum(r is not None and r[5] == 1 for r in sonuc) >= SAYI.get(ad, 99): sonuc[j] = [x0, y0, L, tt, v, 0]; continue
        eniyi = None
        for ayna in (0, 1):
            sp = dunya.sp_bulut(L, tt, oz[j][0], ayna)
            bw = sp.arr.shape[1] / sp.res
            lx = sp.ox - sp.pivot[0]; ly = sp.oy - sp.pivot[1]
            cak = np.zeros((len(ys), len(xs))); kus = np.zeros((len(ys), len(xs))); gor = np.zeros((len(ys), len(xs))); puan = np.zeros((len(ys), len(xs)))
            sab = {}
            for f, (i, t, t0, (s, ox, oy)) in enumerate(bilgi):
                ks = round(s, 2)
                if ks not in sab: sab[ks] = sablon(sp, ks)
                tp = sab[ks]; th, tw = tp.shape
                P = max(th, tw) + 2
                eng = np.pad(np.maximum(M[f], dolu[f]).astype(np.float32), P)
                kor = cv2.matchTemplate(eng, tp, cv2.TM_CCORR)
                X = xs + dunya.BULUT_HIZ * v * (t - t0) + lx
                sx = (W / 2 + s * (X - W / 2) + ox) * SC
                sy = (H / 2 + s * (ys + ly - H / 2) + oy) * SC
                ix = np.round(sx).astype(int) + P; iy = np.round(sy).astype(int) + P
                okx = (ix >= 0) & (ix < kor.shape[1]); oky = (iy >= 0) & (iy < kor.shape[0])
                ixc = np.clip(ix, 0, kor.shape[1] - 1); iyc = np.clip(iy, 0, kor.shape[0] - 1)
                k = kor[iyc[:, None], ixc[None, :]] * (oky[:, None] & okx[None, :])
                gizli = cv2.matchTemplate(np.pad(ORT[f].astype(np.float32), P), tp, cv2.TM_CCORR)[iyc[:, None], ixc[None, :]] * (oky[:, None] & okx[None, :]) > 0.985 * tp.sum()
                cak += np.where(gizli, 0, k)
                if K[f].any():                   # kuş kurdelenin önünden en çok KUS_PAY kare geçebilir
                    kk = cv2.matchTemplate(np.pad(K[f].astype(np.float32), P), tp, cv2.TM_CCORR)
                    kus += (kk[iyc[:, None], ixc[None, :]] * (oky[:, None] & okx[None, :])) > 0.5
                # görünürlük: kurdelenin en az %60'ı karede
                kism = (np.minimum(sx + tw, MW) - np.maximum(sx, 0)) / tw
                vx = kism > 0.6
                vy = (sy >= 0) & (sy + th <= MH)
                g = vy[:, None] & vx[None, :] & ~gizli
                gor += g
                # öbür bulutlara uzaklık (tam boy px)
                cxs = (sx + tw / 2) / SC; cys = (sy + th / 2) / SC
                if merkezler[f]:
                    d = np.full((len(ys), len(xs)), 1e9); sira_ = np.zeros((len(ys), len(xs)), bool)
                    ust_ = np.zeros((len(ys), len(xs)), bool); bicim = np.zeros((len(ys), len(xs)), bool)
                    for (mx, my, mw, ma) in merkezler[f]:
                        dx = np.abs(cxs[None, :] - mx); dy = np.abs(cys[:, None] - my)
                        dd = np.hypot(dx, dy * 1.2)
                        bicim = np.where(dd < d, ma == ayna, bicim); d = np.minimum(d, dd)
                        sira_ |= ((dy < 70) & (dx < 640)) | ((dy < 40) & (dx < 1100))      # aynı hizada yan yana dizilmesin
                        # tam üst üste asılı durmasın: merkezler en az yarım kurdele boyu kaymış olsun
                        ust_ |= (dy < 360) & (dx < 0.5 * max(bw * s, mw))
                    yay = np.where(sira_, -1.0, np.clip(d / 420, 0, 1)) * np.where(bicim, 0.75, 1.0)
                    if len(merkezler[f]) >= 2: puan -= MERDIVEN * g * merdiven(cxs, cys, merkezler[f])
                else:
                    yay = 1.0; ust_ = np.zeros((len(ys), len(xs)), bool)
                ag = agirlik(int(say[f]), tavan)
                puan += g * np.where(ust_, -0.8, (ag * (0.3 + 0.7 * yay) if ag > 0 else ag))
                # kenarda yarım kalan kurdele (yalnız kıvrımı görünen) hafif cezalı
                puan -= 0.45 * (vy[:, None] & ((kism > 0.02) & (kism <= 0.6))[None, :] & ~gizli)
                if f == 0: puan -= 0.45 * nF * (((sy + th > 0) & (sy + th * 0.5 < 0))[:, None] | ((sy < 0) & (sy + th > 0))[:, None] | ((kism > 0.02) & (kism < 0.98))[None, :])      # sahnenin ilk karesinde kesik kurdele olmasın
            if j in ACILIS.get(ad, {}):
                tx, ty, ta = ACILIS[ad][j]; i, t, t0, (s, ox, oy) = bilgi[0]; th, tw = sab[round(s, 2)].shape
                mx = (W / 2 + s * (xs + lx - W / 2) + ox) + tw / 2 / SC; my = (H / 2 + s * (ys + ly - H / 2) + oy) + th / 2 / SC
                puan += CEKIM * nF * np.clip(1 - np.hypot(mx[None, :] - tx, my[:, None] - ty) / CEKIM_R, 0, 1) * (1.0 if ayna == ta else 0.4)
            gecerli = (cak < 0.5) & (kus <= KUS_PAY) & (gor > 0) & (puan > 0.05 * nF)
            if not gecerli.any(): continue
            p = np.where(gecerli, puan * (1 - 0.15 * (ys < 215))[:, None], -1)
            iy, ix = np.unravel_index(np.argmax(p), p.shape)
            if eniyi is None or p[iy, ix] > eniyi[0] + 1e-6:
                eniyi = (float(p[iy, ix]), float(xs[ix]), float(ys[iy]), ayna, sab, lx, ly, gor[iy, ix], bw)
        if eniyi is None:
            gunluk.append(f'  bulut {j} (L={L}) yer bulunamadı → kapalı')
            sonuc[j] = [x0, y0, L, tt, v, 0]; continue
        _, x, y, ayna, sab, lx, ly, g_, bw = eniyi
        sonuc[j] = [x, y, L, tt, v, 1, ayna]
        # yerleşen bulutu kareye işle
        for f, (i, t, t0, (s, ox, oy)) in enumerate(bilgi):
            tp = sab[round(s, 2)]; th, tw = tp.shape
            X = x + dunya.BULUT_HIZ * v * (t - t0) + lx
            px = int(round((W / 2 + s * (X - W / 2) + ox) * SC)); py = int(round((H / 2 + s * (y + ly - H / 2) + oy) * SC))
            if px + tw <= 0 or px >= MW or py + th <= 0 or py >= MH: continue
            m = np.zeros((MH, MW), np.uint8)
            x0_, y0_ = max(px, 0), max(py, 0); x1_, y1_ = min(px + tw, MW), min(py + th, MH)
            m[y0_:y1_, x0_:x1_] = tp[y0_ - py:y1_ - py, x0_ - px:x1_ - px] > 0
            m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * BGEN + 1, 2 * BGEN + 1)))
            dolu[f] |= m
            kism = (min(px + tw, MW) - max(px, 0)) / tw
            if kism > 0.6 and py >= 0 and py + th <= MH: say[f] += 1
            if kism > 0.15: merkezler[f].append(((px + tw / 2) / SC, (py + th / 2) / SC, bw * s, ayna))      # yarım görünen de hizaya katılır
        gunluk.append(f'  bulut {j} (L={L}, v={v}): ({x0},{y0}) → ({x:.0f},{y:.0f}){" ayna" if ayna else ""}  görünür %{g_ / nF * 100:.0f}')
    gunluk.append(f'  karede bulut: ort {say.mean():.2f}, en az {int(say.min())}, hiç bulutsuz kare %{(say == 0).mean() * 100:.0f}')
    print('\n'.join(gunluk), flush=True)
    return sonuc

def _is(arg):
    global KUS_PAY
    ad, KUS_PAY = arg
    return ad, yerlestir(ad)

if __name__ == '__main__':
    arg = sys.argv[1:]
    deneme = '--deneme' in arg
    if deneme: arg.remove('--deneme')
    kus = KUS_PAY
    if '--kus' in arg:
        i = arg.index('--kus'); kus = int(arg[i + 1]); del arg[i:i + 2]
    adlar = arg or [ad for ad in DUNYALAR if ad not in ELLE]
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bulutlar.json')
    mevcut = json.load(open(yol, encoding='utf-8')) if os.path.exists(yol) else {}
    # uzun dünyalar önce başlar (iş dağılımı dengeli kalsın)
    uzunluk = lambda ad: -sum(S.SAHNELER[i - 1]().t1 - S.SAHNELER[i - 1]().t0 for i in DUNYALAR[ad])
    with get_context('fork').Pool(min(4, len(adlar))) as p:
        for ad, sonuc in p.imap_unordered(_is, [(ad, kus) for ad in sorted(adlar, key=uzunluk)], chunksize=1):
            mevcut[ad] = sonuc
    if not deneme:
        json.dump({ad: mevcut[ad] for ad in DUNYALAR if ad in mevcut}, open(yol, 'w', encoding='utf-8'), indent=1)
