# ARKADAN görünen erkek figür kütüphanesi (Stil 209, guaj).
# Ortak oranlar (s=1'de dünya pikseli): baş (takke dahil) H=66, eni 56 (kulaklarla ~63); ayakta boy 7 baş = 462;
# üst kol 1,35 baş (88), ön kol ~0,95 baş; oturan (oturak -> takke tepesi) ~3,6 baş = 238 (ihtiyar kamburla 232).
#
# API (figur_yan.py ile aynı):
#   figur(onek, gorunum, x, y, s=1.0, yas='ihtiyar'|'genc', yon=1, par=1.0, olcek=2.4, **secenek) -> Figur
#   Figur.katmanlar(poz) -> [Katman, ...] çizim sırasıyla (plan listesine olduğu gibi eklenir)
#   poz: t -> dict (ya da sabit dict / None). Anahtarlar: eklem açıları (derece), kok=(dx,dy) dünya, bob (dikey, px*s), nefes 0..1.
#
#   'arka_oturan': (x,y) = oturak ortası (kayanın üst yüzü; zemin y + kaya_boy*s, varsayılan 62 = figur_yan 'yan_oturan').
#        Parçalar: golge, kaya, govde, [kol_sag], sakal, ense, kulak, sac, takke_bp40 … takke … takke_bm20 (5° adım), yaka
#   'arka_ayakta': (x,y) = iki ayak arası zemin.
#        Parçalar: golge, [asa], ayak, etek_uc, etek_orta, etek, el, kol_ust, kol_alt, govde, kol_sol, omuz_sol, omuz,
#                  sakal, ense, kulak, sac, takke_bp40 … takke … takke_bm20, yaka
#        (sağ kol gövdenin ARDINDA çizilir: arkadan bakışta sırt kolun iç kenarını örter, öne uzanan kolun kökü omzun
#         ardında kalır — kol her açıda omuzdan kesintisiz çıkar, "çift omuz" yok.)
#
#   BAŞ (iki görünümde aynı): bas (+ öne eğilir), bas_yan (+ figürün sağına yatar).
#        Arkadan bakışta öne eğilme: ense uzar ve açılır (saçın alt çizgisi yükselir); takke ÖLÇEKLENMEZ — kubbe silüeti
#        aynı kalır, yalnız alt kenar (rim) ortada sin(bas)·10 px, yanlarda ~%30'u kadar yukarı kavislenir, altında saç
#        görünür (TAKKE_BAS anahtarlarında ön-boyanmış takke biçimleri arasında kesintisiz geçiş; 'takke' = bas 0).
#        Baş kütlesi yalnız ~2–3 px iner; sakal ve çene köşesi içe ve yukarı çekilir. Geri kalkma (bas<0) tersini yapar.
#        Katmanlar: sakal (ensenin ardında), ense (gövdeyle kalır), kulak, sac, takke — her biri kendi pivotuyla.
#        İhtiyar: kulak altında 3–4 px çene köşesi (ten), altında ak sakalın çene hattından dışa taşan kısa, yuvarlak
#        kenarı (saçtan bir ton açık; yakaya inmez). Genç: kısa sakal arkadan görünmez, çizilmez ('sakal' katmanı boş).
#   GÖVDE: govde (+ öne çöker; ayakta bel pivotlu, etek ve ayaklar etkilenmez), govde_yan.
#   OTURAN KOL: kol_sag (yalnız secenek kol_sag=True; ±5° ile sınırlı) — hafif kıpırtı için.
#   AYAKTA SAĞ KOL: kol_ust, kol_alt, el (+ dışa/yukarı) ve kısalmaları kol_ust_k, kol_alt_k, el_k.
#        Omuz başı (deltoit) kol_ust'ün yuvarlak başıdır; 'omuz' katmanı (trapez) kol açısının OMUZ_ORAN kadarıyla boyun
#        dibinden hafifçe kalkar. Dar kollu cübbe (figur_yan ile aynı kol): ön kol hafif açılan bir manşetle biter, el
#        (eldiven silüeti: ayrık başparmak kütlesi, yassı parmak ucu) manşetin içinden çıkar; sarkan yen yok.
#        UZANMA (karşı kıyıya, ileri): poz = lambda t: dict(nefes=nefes(t), **F.uzanma(ease_io((t - t0) / 1.2),
#        hedef_xy=(x, y), ufuk_y=...)). Dirsek önce bükük kalkar sonra açılır; el omuz hizasında, avuç aşağı biter.
#        Anahtar eğrisi monoton (PCHIP): kol_ust, omuz->parmak ucu doğrultusu ve elin toplam açısı u boyunca hep artar.
#        Edep/okunuş sınırları HER POZDA (_fk içinde; doğrudan poz sözlüğü ve uzanma(u, hedef=...) dahil): omuz->parmak
#        ucu doğrultusu yataydan en çok 14° yukarı, parmak ucu ense saç çizgisinin (Ht-58) altında — aşılırsa bütün kol
#        omuzdan aşağı döndürülür. Yukarıyı gösteren el yok. ufuk_y verilirse (F.uzanma) parmak ucu ufkun altında.
#        Hedef figürün öbür yanındaysa F.uzanma ValueError verir (figürü yon=-1 ile kurun).
#        Modül düzeyinde uzanma(u) varsayılan ileri uzanma (el omuz hizası, hafif aşağı).
#        Ayna (yon=-1): kalkan kol gölge tarafındadır; iç kenarındaki orta ton bandı kol kalkınca üst yüz olur, ışık alır.
#        ASA ELİ (sol): manşetten kısa bir bilek iner, yumruk asayı topuzun altından kavrar; topuz yumruğun üstünde ~5 px
#        görünür (asa yumruğun içinden geçer), boğum yayı ve parmak çentikleri z1–3'te seçilir.
#   ETEK (ayakta): etek, etek_orta, etek_uc (derece, üstten alta zincir) ve etek_sx, etek_orta_sx, etek_uc_sx.
#        Dalga: poz'a **etek_dalga(t, guc=1.0) ekle (faz gecikmeli; guc 1 ≈ uçta ±2,5°). Eski tek 'etek' anahtarı da çalışır.
#   secenek: asa (ayakta; ihtiyarda varsayılan True; baston boyu, topuzlu tepe yumruğun üstünde — figur_yan ile aynı asa),
#            kaya=True, kaya_en=250, kaya_boy=62 (figür px; figur_yan ile aynı faset kaya), kol_sag=False, golge=True,
#            yenile=False
#   Işık dünyada hep sağ üstten: yon=-1 figürü aynalar, gölgeleme/kaya/yer gölgesi aynalanmaz.
#   Katman adı: f"{onek}_{gorunum}_{yas}_{parca}" — her figür örneğine ayrı onek ver. Önbellek kod ya da parametre
#   değişince kendiliğinden tazelenir (cache/<ad>.sig).
#   Yardımcılar: nefes(t, per=3.8, faz=0) -> 0..1 ; uzanma(u, hedef=None) ; Figur.uzanma(u, hedef_xy, ufuk_y) ;
#                etek_dalga(t) ; Figur.pivot(parca) ; Figur.kutu ; Figur.A ; kaya_ciz_ortak(tv, G, en, boy) (ortak kaya)
# Test: python3 figur_arka.py --sheet  ->  cizimler/figur_arka_sheet.png (+ figur_arka_bas/uzanma/asa_ayak/etek/p01_ornek.png,
#       figur_arka_ornek_sonbahar.png, figur_arka_ornek_bahar.png)
import sys, os, math, hashlib, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boya import hexrgb, mix, smooth, vnoise, kapali_bezier, bezier, renk_rampa
from ogeler import ISIK
from katmanlar import katman, CACHE

H_BAS = 66.0
BEL_V = 250.0                       # ayakta: bel (gövde çökme/nefes pivotu)
ETEK_SINIR = (240.0, 172.0, 104.0)  # ayakta: govde|etek, etek|etek_orta, etek_orta|etek_uc sınırları (pivotlar)
DUS = 1.8                           # baş düşüşü katsayısı (öne eğilme)
OMUZ_ORAN = 0.05                    # omuz (trapez) kol açısının bu oranıyla kalkar
YEN_GERI, YEN_KAYMA = 0.62, 0.22    # KULLANILMIYOR (sarkan yen kaldırıldı); eski içe aktarmalar kırılmasın diye duruyor

RENK = dict(
    cubbe='#6F6150', cubbe_i='#857661', cubbe_k='#4B4136', cubbe_kk='#3A3129', cubbe_a='#9C8C73', cubbe_o='#605345',
    yaka='#5A4E41', yaka_k='#3F362D', yaka_i='#695B4A',
    takke='#F4EEDF', takke_k='#C9C2B3', takke_kk='#ABA497', takke_i='#FBF8F0',
    ten='#D9A982', ten_k='#B7835F', ten_kk='#9A6A4C', ten_i='#E6BD97',
    ayakkabi='#3A2C24', ayakkabi_i='#5A4536', ayakkabi_k='#241B16',
    asa='#8C6844', asa_k='#5A3F28', asa_i='#B08B5F',
    golge='#2A2017',
    # kaya: figur_yan ile aynı renkler (aynı kıyıdaki aynı kaya)
    kaya='#756F65', kaya_i='#8C8579', kaya_ii='#A19A8C', kaya_k='#5A554D', kaya_kk='#423E38')
# saç tonları: koyu -> açık (ihtiyarda en açık ton takkeden belirgin biçimde koyu: ikisi ayrı okunur)
SAC = dict(ihtiyar=('#77736D', '#8E8A84', '#ABA79F', '#CFCBC3', '#E9E6E0'),     # figur_yan: #77736D #8E8A84 #CFCBC3 #E9E6E0
           genc=('#241B17', '#30251F', '#3B2E28', '#4D3D34', '#7A6352'))        # figur_yan: #241B17 #30251F #3B2E28 #7A6352

def C(k):
    return hexrgb(RENK[k])

_KOD_IMZA = None
def _kod_imza():
    global _KOD_IMZA
    if _KOD_IMZA is None:
        _KOD_IMZA = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:12]
    return _KOD_IMZA

# ============================================================================ yardımcılar
def nefes(t, per=3.8, faz=0.0):
    """Nefes evresi 0..1 (poz'a 'nefes' olarak verilir: gövde %0,6 dikey ölçeklenir; baş ve kollar eşlik eder)."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * (t / per + faz))

def etek_dalga(t, guc=1.0, per=1.7, faz=0.0):
    """Rüzgârda cübbe eteği: üç şerit faz gecikmeli döner ve hafif genişleyip daralır (kumaş dalgası)."""
    out = {}
    for i, (ad, A) in enumerate((('etek', 0.55), ('etek_orta', 0.75), ('etek_uc', 1.15))):
        f = 2 * math.pi * (t / per + faz - 0.14 * i)
        out[ad] = guc * A * (math.sin(f) + 0.3 * math.sin(2.3 * f + 0.7))
        out[ad + '_sx'] = 1.0 + guc * (0.006 + 0.004 * i) * math.sin(f - 1.1)
    return out

def _ayna(sag):
    """Sağ yarım kontur (üst ortadan alt ortaya) -> kapalı tam kontur."""
    sag = np.asarray(sag, np.float32)
    sol = sag[::-1].copy(); sol[:, 0] *= -1
    if abs(sag[-1, 0]) < 1e-6: sol = sol[1:]
    if abs(sag[0, 0]) < 1e-6: sol = sol[:-1]
    return np.vstack([sag, sol])

def _aynala(pts):
    p = np.asarray(pts, np.float32).copy(); p[:, 0] *= -1; return p

class _G:
    """Figür koordinatı (u: figürün sağı, v: yukarı; s=1 dünya pikseli) -> dünya."""
    def __init__(self, x, y, s, yon):
        self.x, self.y, self.s, self.yon = x, y, s, yon
    def W(self, pts):
        p = np.asarray(pts, np.float32).reshape(-1, 2)
        return np.stack([self.x + self.yon * self.s * p[:, 0], self.y - self.s * p[:, 1]], 1)
    def w(self, u, v):
        return (self.x + self.yon * self.s * u, self.y - self.s * v)
    def uv(self, tv):
        xx, yy = tv.XY()
        return (xx - self.x) / self.s * self.yon, (self.y - yy) / self.s

def _maske(tv, G, kontrol, titreme=0.4, n=220, seed=0):
    P = G.W(kontrol)
    return tv.maske_poly(kapali_bezier(P, n), titreme=titreme * G.s, frek=0.03 / G.s, seed=seed)

def _maske_kose(tv, G, poly, titreme=0.3, seed=0):
    """Köşeleri yumuşatılmamış çokgen (çember örneklerinden kurulmuş biçimler için)."""
    return tv.maske_poly(G.W(poly), titreme=titreme * G.s, frek=0.04 / G.s, seed=seed)

def _kapsul(p0, r0, p1, r1, n=40):
    """İki çemberin dışbükey zarfı (figür koordinatı)."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    pts = np.vstack([np.stack([p0[0] + r0 * np.cos(a), p0[1] + r0 * np.sin(a)], 1),
                     np.stack([p1[0] + r1 * np.cos(a), p1[1] + r1 * np.sin(a)], 1)]).astype(np.float32)
    h = cv2.convexHull(pts * 64).reshape(-1, 2) / 64.0
    return h.astype(np.float32)

def _yastik(tv, m, R, yumusak=0.38, isik=ISIK):
    """Maskenin kendi hacminden (yastık yüksekliği) dünya ışığıyla gölgeleme 0..1 (figur_yan ile aynı yöntem)."""
    m8 = (m > 0.5).astype(np.uint8)
    if m8.sum() == 0: return np.zeros(m.shape, np.float32)
    d = cv2.distanceTransform(m8, cv2.DIST_L2, 5).astype(np.float32) / tv.olcek
    u = np.clip(d / R, 0, 1)
    h = R * np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1))
    h = cv2.GaussianBlur(h, (0, 0), max(0.6, R * yumusak * tv.olcek))
    gy, gx = np.gradient(h); gx *= tv.olcek; gy *= tv.olcek
    L = np.array(isik, np.float32); L /= np.linalg.norm(L)
    return np.clip((-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(gx * gx + gy * gy + 1), 0, 1).astype(np.float32)

def _ton(sh, renkler, esikler, d=0.03):
    """Guaj ton düzlemleri: dar geçişli basamaklar."""
    st = [0.0]; rk = [renkler[0]]
    for i, e in enumerate(esikler):
        st += [e - d, e + d]; rk += [renkler[i], renkler[i + 1]]
    st.append(1.0); rk.append(renkler[-1])
    return renk_rampa(np.clip(sh, 0, 1), rk, st)

def _boya(tv, G, m, model, aci, en, boy, seed, jit=0.026, aci_jit=0.13, yay=0.14, kenar=0.07, kuru=0.0, iki=True):
    s = G.s
    b = ((en * s, boy * s, 1.0), (en * 0.62 * s, boy * 0.6 * s, 0.75)) if iki else ((en * s, boy * s, 1.0),)
    tv.boya(m, model, aci=aci, boylar=b, jit=jit, aci_jit=aci_jit, yay=yay, kenar_sirt=kenar, kuru=kuru, seed=seed)

def _cizgi(tv, G, pts, en, renk, alfa=1.0, seed=0, incel=True, n=30):
    P = bezier(G.W(pts), n) if len(pts) > 2 else G.W(pts)
    tv.cizgi(P, en * G.s, renk, alfa=alfa, incel=incel, seed=seed)

def _serit(tv, G, pts, gen, uc=(0.15, 0.25), titreme=0.15, seed=0, n=40):
    """Yol boyunca uçlara doğru incelen şerit maskesi. gen: en geniş yer (figür px). uc: (baş, son) incelme payı."""
    P = bezier(G.W(pts), n)
    d = np.gradient(P, axis=0); nr = np.stack([-d[:, 1], d[:, 0]], 1)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-6
    t = np.linspace(0, 1, len(P))
    a, b = uc
    w = np.minimum(np.clip(t / max(a, 1e-3), 0, 1), np.clip((1 - t) / max(b, 1e-3), 0, 1)) ** 0.7 * gen * G.s / 2
    poly = np.vstack([P + nr * w[:, None], (P - nr * w[:, None])[::-1]])
    return tv.maske_poly(poly, titreme=titreme * G.s, frek=0.05 / G.s, seed=seed)

def _yumusat(tv, m, r):
    return cv2.GaussianBlur(m, (0, 0), max(0.5, r * tv.olcek))

def _maskeli(tv, maske, fn):
    """fn'in tuvale yaptığı boyamayı maskeyle sınırla."""
    rgb0, a0 = tv.rgb.astype(np.float32), tv.a.copy()
    fn()
    m = np.clip(maske, 0, 1)
    tv.rgb = np.clip(rgb0 * (1 - m[..., None]) + tv.rgb.astype(np.float32) * m[..., None], 0, 255).astype(np.uint8)
    tv.a = a0 * (1 - m) + tv.a * m

def _yumusat1(x, sig):
    if sig < 0.5: return x
    r = int(3 * sig); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    return np.convolve(np.pad(x, r, mode='edge'), k, mode='valid')

def _satir_konum(tv, m, sig=6.0):
    """Her satırda silüet içindeki dünya-yatay göreli konum: -1 (dünyada sol kenar) .. +1 (sağ kenar). Yumuşatılmış."""
    b = m > 0.5
    H, W = b.shape
    var = b.any(1)
    if var.sum() < 2: return np.zeros((H, W), np.float32)
    idx = np.arange(H, dtype=np.float32)
    sol = np.argmax(b, 1).astype(np.float32)
    sag = (W - 1 - np.argmax(b[:, ::-1], 1)).astype(np.float32)
    sol = np.interp(idx, idx[var], sol[var]); sag = np.interp(idx, idx[var], sag[var])
    sol = _yumusat1(sol, sig * tv.olcek); sag = _yumusat1(sag, sig * tv.olcek)
    c = 0.5 * (sol + sag); hw = np.maximum(0.5 * (sag - sol), 1.0)
    X = np.arange(W, dtype=np.float32)[None, :]
    return ((X - c[:, None]) / hw[:, None]).astype(np.float32)

def _ust_mesafe(tv, m, sig=3.0):
    """Her sütunda silüetin üst kenarından aşağı uzaklık (dünya px)."""
    b = m > 0.5
    H, W = b.shape
    var = b.any(0)
    if var.sum() < 2: return np.full((H, W), 1e3, np.float32)
    idx = np.arange(W, dtype=np.float32)
    top = np.argmax(b, 0).astype(np.float32)
    top = np.interp(idx, idx[var], top[var])
    top = _yumusat1(top, sig * tv.olcek)
    Y = np.arange(H, dtype=np.float32)[:, None]
    return ((Y - top[None, :]) / tv.olcek).astype(np.float32)

def _isik_kenari(tv, m, gen=1.3, esik=0.3, alfa=0.75, sinir=None, renk=None):
    """Işık (sağ üst) tarafındaki silüet kenarında ince, açık ışık çizgisi."""
    b = (m > 0.5).astype(np.uint8)
    if b.sum() == 0: return
    d = cv2.distanceTransform(b, cv2.DIST_L2, 5).astype(np.float32) / tv.olcek
    mb = cv2.GaussianBlur(m, (0, 0), 3 * tv.olcek)
    gy, gx = np.gradient(mb)
    nr = np.hypot(gx, gy) + 1e-9
    L2 = np.array([ISIK[0], ISIK[1]], np.float32); L2 /= np.linalg.norm(L2)
    bak = (-gx * L2[0] - gy * L2[1]) / nr
    band = smooth(gen, gen * 0.35, d) * smooth(esik, esik + 0.35, bak) * b
    if sinir is not None: band = band * sinir
    tv.duz(np.clip(band * alfa, 0, 1).astype(np.float32), C('cubbe_a') if renk is None else renk)

def _akis_aci(tv, sh, taban, r=2.0, esik=0.012):
    """Darbe yönü: değer alanının eş-değer çizgilerine teğet (ton sınırları temiz kalır); düz yerde taban yön."""
    b = cv2.GaussianBlur(sh.astype(np.float32), (0, 0), r * tv.olcek)
    gy, gx = np.gradient(b)
    mag = np.hypot(gx, gy) * tv.olcek
    iso = np.arctan2(gy, gx) + math.pi / 2
    tb = taban if np.ndim(taban) == 2 else np.full(sh.shape, float(taban), np.float32)
    d = np.mod(iso - tb + math.pi / 2, math.pi) - math.pi / 2
    w = smooth(esik * 0.5, esik * 2.5, mag)
    return tb + d * w

# kumaş: üç düzlem (gölge / orta / ışık) + kıvrım oluğu için gölgeyle orta arasında yumuşak bir ara ton (kıvrımlar gölge
# düzlemi kadar koyu düşmez; temiz, sakin okunur)
KUMAS3 = lambda: [C('cubbe_k'), C('cubbe_o'), C('cubbe'), C('cubbe_i')]
KUMAS_ESIK = [0.22, 0.4, 0.67]
GOLGE, ORTA, ISIKLI = 0.12, 0.5, 0.88       # tasarlanmış kumaş değer alanının üç düzlemi

def _kumas_boya(tv, G, m, deger, ang, seed, kenar=0.05, en=4.6, boy=17):
    """Cübbe: 3 ton (gölge/orta/ışık), uzun dikey guaj darbeleri; ton sınırları eş-değer çizgilerine teğet."""
    deger = cv2.GaussianBlur(deger.astype(np.float32), (0, 0), 0.9 * tv.olcek)
    ang = _akis_aci(tv, deger, ang, r=1.5, esik=0.02)
    model = _ton(deger, KUMAS3(), KUMAS_ESIK, d=0.035)
    _boya(tv, G, m, model, ang, en, boy, seed, jit=0.011, aci_jit=0.05, yay=0.06, kenar=kenar)

def _kivrim_deger(tv, G, deger, kivrimlar, seed=0):
    """Tasarlanmış kumaş kıvrımları: yol boyunca bir ton koyu, ince oluk + dünyada sağında bir ton açık ince sırt."""
    for j, (yol, gen, der) in enumerate(kivrimlar):
        yol = np.asarray(yol, np.float32)
        mk = _yumusat(tv, _serit(tv, G, yol, gen, uc=(0.85, 0.06), seed=seed + 2 * j), 0.45)
        once = deger
        deger = deger - der * mk
        sag = np.array([gen * 0.85 * G.yon, 0.0], np.float32)        # dünyada sağa (ışık tarafı)
        mi = _yumusat(tv, _serit(tv, G, yol + sag * np.array([1, 0]), gen * 0.55, uc=(0.85, 0.12), seed=seed + 2 * j + 1), 0.45)
        deger = deger + der * 0.85 * mi * smooth(0.22, 0.42, once)    # gölge düzleminde ışık sırtı yok (kıvrım gölgede kaybolur)
    return deger


# ============================================================================ BAŞ (arkadan) — ense, kulak, saç, takke
TAKKE_A, TAKKE_B, TAKKE_RIM = 28.3, 26.0, 26.0     # kubbe yarı eni, yüksekliği; kenarın tepeden uzaklığı
TAKKE_KALK = 13.0                                 # bas eğilince rim ortasının yükselişi: sin(bas)·TAKKE_KALK px
TAKKE_BAS = tuple(float(b) for b in range(40, -25, -5))   # takke ön-boyama anahtarları (bas, 5° adım; çizim sırası azalan)

def bas_geo(Ht, yas, bas=0.0):
    g = {}
    # saç: iki yaşta aynı biçim (aynı kişi). Ense çizgisi Ht-58 civarında, ortada çok hafif sivrilir; ensede deri görünür.
    if yas == 'genc':
        g['sac'] = _ayna([(0, Ht - 16), (14, Ht - 16), (24, Ht - 19), (27.3, Ht - 25), (27.1, Ht - 33), (25.6, Ht - 40),
                          (22.8, Ht - 46), (19.2, Ht - 51.2), (15.8, Ht - 54.6), (12.0, Ht - 56.2), (8.6, Ht - 57.9), (5.6, Ht - 57.3), (2.2, Ht - 58.6), (0, Ht - 59.0)])
        # kısa, koyu sakal arkadan görünmez (çene hattının önünde kalır): arka görünümde çizilmez
        g['sakal'] = None; g['cene'] = None
    else:
        g['sac'] = _ayna([(0, Ht - 16), (14, Ht - 16), (24, Ht - 19), (27.6, Ht - 25), (27.5, Ht - 33), (26.2, Ht - 40),
                          (23.6, Ht - 46.2), (19.9, Ht - 51.6), (16.4, Ht - 55.0), (12.2, Ht - 56.7), (8.8, Ht - 58.3), (5.8, Ht - 57.7), (2.2, Ht - 58.9), (0, Ht - 59.3)])
        # çene köşesi (ten): kulak memesinin altında saçla sakal arasında 3–4 px'lik ten şeridi (sakal saça bitişmez,
        # "uzun yan saç" gibi okunmaz). İç yanı ensenin ardında kalır.
        g['cene'] = np.array([(17.0, Ht - 42.6), (22.6, Ht - 43.0), (25.8, Ht - 44.4), (26.9, Ht - 46.8), (26.8, Ht - 49.4),
                              (25.6, Ht - 51.8), (22.6, Ht - 53.8), (18.0, Ht - 54.8), (15.6, Ht - 50.0)], np.float32)
        # ak sakalın arkadan görünen kenarı: çene hattından dışa ve öne hafifçe taşan kısa, yuvarlak bir hilal — baş
        # silüetini çene köşesinden aşağı-içe enseye doğru sürdürür (≈Ht-49…Ht-66); yakaya inmez, iç yanı ensenin ardında
        g['sakal'] = np.array([(21.6, Ht - 47.4), (24.2, Ht - 47.6), (25.3, Ht - 49.6), (25.2, Ht - 52.4), (24.0, Ht - 55.6),
                               (21.8, Ht - 58.8), (18.8, Ht - 61.6), (15.4, Ht - 63.6), (13.4, Ht - 63.4), (14.0, Ht - 58.0),
                               (17.0, Ht - 52.4)], np.float32)
    # takke: yarım elips kubbe (figur_yan'daki kubbeyle aynı nesne); alt kenar yayı arkadan hafif aşağı kavislidir.
    # Baş öne eğilince (bas>0) kubbe silüeti DEĞİŞMEZ; yalnız alt kenar (rim) ortada sin(bas)·10, yanlarda ~%30'u kadar
    # yükselir (kenarın arka yarısı yukarı kavislenir); altında saç görünür. bas<0'da tersi (rim iner).
    a, b, rv = TAKKE_A, TAKKE_B, Ht - TAKKE_RIM
    km = TAKKE_KALK * math.sin(math.radians(bas))
    t = np.linspace(0, math.pi, 41)
    ex = 2.0 / 2.25
    kub = np.stack([a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** ex, rv + 1.2 + (b - 1.2) * np.abs(np.sin(t)) ** ex], 1)
    rim = np.array([(-a, rv + 1.4), (-a * 0.66, rv - 0.3), (-a * 0.33, rv - 1.2), (0, rv - 1.5), (a * 0.33, rv - 1.2),
                    (a * 0.66, rv - 0.3), (a, rv + 1.4)], np.float32)
    q = (rim[:, 0] / a) ** 2
    rim[:, 1] += km * (0.3 + 0.7 * (1 - q))
    kub[:, 1] = np.maximum(kub[:, 1], rim[0, 1] - 0.2)
    g['takke'] = np.vstack([kub, bezier(rim, 30)[1:-1]]).astype(np.float32)
    g['rim'] = rim
    g['kulak'] = np.array([(24.8, Ht - 26.4), (28.6, Ht - 27.2), (31.0, Ht - 30.2), (31.6, Ht - 35.6), (30.6, Ht - 41.2), (27.9, Ht - 45),
                           (24.6, Ht - 45.8), (25.6, Ht - 36)], np.float32)
    # ense/boyun derisi: üstte kafatası dibine doğru genişler (baş eğilince saçın altından açılan yer deri olur), altta
    # yakanın içine iner. Sakal ensenin ARDINDA: ense onun iç kenarını örter.
    g['ense'] = _ayna([(0, Ht - 38), (15, Ht - 38), (20.8, Ht - 42), (21.4, Ht - 47), (19.2, Ht - 53), (15.8, Ht - 58.6), (14.4, Ht - 64),
                       (14.6, Ht - 74), (15.4, Ht - 88), (0, Ht - 88)])
    return g

def _sac_renk(yas):
    return [hexrgb(c) for c in SAC[yas]]

def _kafa_isik(tv, G, g):
    """Başın (takke + saç) kubbe ışığı; baş katmanları aynı alanı kullanır (katman kutuları aynı)."""
    kafa = np.maximum(_maske(tv, G, g['takke'], titreme=0.0, n=160, seed=1), _maske(tv, G, g['sac'], titreme=0.0, n=140, seed=2))
    s = _yastik(tv, kafa, 16 * G.s, 0.34)
    xx, yy = tv.XY()
    return np.clip(s + 0.05 * np.clip((xx - G.x) / (30 * G.s), -1, 1), 0, 1)

def ense_ciz(tv, G, Ht, yas, seed=0):
    g = bas_geo(Ht, yas)
    uu, vv = G.uv(tv)
    TEN = [C('ten_kk'), C('ten_k'), C('ten'), C('ten'), C('ten_i')]
    m = _maske(tv, G, g['ense'], titreme=0.2, n=90, seed=seed + 1)
    s = _yastik(tv, m, 9 * G.s, 0.4) * 0.92
    s = s * (1 - 0.16 * smooth(Ht - 52, Ht - 42, vv))          # kafatası dibi saçın/kulağın gölgesinde
    model = renk_rampa(s, TEN, [0.0, 0.3, 0.52, 0.68, 0.95])
    _boya(tv, G, m, model, math.pi / 2, 2.1, 6.5, seed + 2, jit=0.014, aci_jit=0.08, kenar=0.05)
    # ense çukuru: orta hatta çok hafif dikey gölge
    _cizgi(tv, G, [(0.3, Ht - 57), (0.1, Ht - 64), (0, Ht - 74)], 1.4, C('ten_k'), alfa=0.32, seed=seed + 3)

SAKAL_RENK = ('#85817B', '#A19D96', '#BCB8B0', '#D2CEC6')    # ak sakal: saçtan bir ton açık (figur_yan sakal beyazı)

def sakal_ciz(tv, G, Ht, yas, seed=0):
    """İhtiyar: kulak altında çene köşesi (ten) ve ak sakalın çene hattından dışa taşan kısa, yuvarlak kenarı (ensenin
    ardında). Işık sağ üstten: dünyada sağdaki yan ışıklı. Genç: kısa sakal arkadan görünmez, çizilmez."""
    g = bas_geo(Ht, yas)
    if g['sakal'] is None: return
    uu, vv = G.uv(tv)
    TEN = [C('ten_kk'), C('ten_k'), C('ten'), C('ten_i')]
    SK = [hexrgb(c) for c in SAKAL_RENK]
    for sx in (-1, 1):
        isikta = G.yon * sx > 0
        # çene köşesi: başın gölgesinde, dış kenarı ışık tarafında hafif aydınlık
        k = g['cene'].copy(); k[:, 0] *= sx
        mc = _maske(tv, G, k, titreme=0.15, n=70, seed=seed + 6 + sx)
        sh = _yastik(tv, mc, 3.2 * G.s, 0.4) * (0.78 if isikta else 0.5)
        _boya(tv, G, mc, _ton(sh, TEN, [0.3, 0.52, 0.8], d=0.04), math.pi / 2, 1.3, 4.0, seed + 8 + sx, kenar=0.1, iki=False, jit=0.014)
        # sakal kenarı
        k = g['sakal'].copy(); k[:, 0] *= sx
        m = _maske(tv, G, k, titreme=0.28, n=110, seed=seed + 2 + sx)
        # düz, sakin değer (top gibi küresel gölgeleme yok): başın gölgesinde orta-açık; ışık tarafında dış kenar açık
        sh = 0.3 * _yastik(tv, m, 4.0 * G.s, 0.45) + (0.5 if isikta else 0.22)
        uw = uu * G.yon * sx                                         # + dışa
        sh = sh + (0.22 if isikta else 0.08) * smooth(22.0, 27.0, uw) * smooth(Ht - 64, Ht - 56, vv)
        sh = sh - 0.08 * smooth(Ht - 58, Ht - 66, vv)                                  # alt uç enseye doğru hafif koyulaşır
        model = _ton(np.clip(sh, 0, 1), SK, [0.3, 0.52, 0.74], d=0.05)
        _boya(tv, G, m, model, math.pi / 2 + 0.3 * sx * G.yon, 1.5, 4.8, seed + 4 + sx, jit=0.014, aci_jit=0.08, kenar=0.05, iki=False)
        def tel(sx=sx, isikta=isikta):     # iki kısa, yumuşak akış teli (koyu oluk + yanında açık sırt): sakal dokusu
            for j, (u0, v0, L) in enumerate(((24.0, Ht - 51.0, 8.0), (21.0, Ht - 53.0, 8.0))):
                p = np.array([(u0, v0), (u0 - 0.6, v0 - L * 0.5), (u0 - 3.4, v0 - L)], np.float32); p[:, 0] *= sx
                _cizgi(tv, G, p, 0.9, SK[0], alfa=0.3, seed=seed + 20 + j)
                _cizgi(tv, G, p + np.array([1.3 * sx * (1 if isikta else -1), 0], np.float32), 0.8, SK[3], alfa=0.34 if isikta else 0.16,
                       seed=seed + 30 + j)
        _maskeli(tv, m, tel)
        # sakalın çeneye düşen ince gölgesi (ten ile sakal ayrı okunur)
        _maskeli(tv, mc * (1 - m), lambda sx=sx: _cizgi(tv, G, np.array([(sx * 27.6, Ht - 50.2), (sx * 24.0, Ht - 49.0), (sx * 19.0, Ht - 49.4)]),
                                                         1.6, C('ten_kk'), alfa=0.35, seed=seed + 40))

def kulak_ciz(tv, G, Ht, yas, seed=0):
    g = bas_geo(Ht, yas)
    uu, vv = G.uv(tv)
    TEN = [C('ten_kk'), C('ten_k'), C('ten'), C('ten_i')]
    for sx in (-1, 1):
        k = g['kulak'].copy(); k[:, 0] *= sx
        m = _maske(tv, G, k, titreme=0.12, n=60, seed=seed + 20 + sx)
        taraf = 1.0 if (G.yon * sx) > 0 else 0.0
        sh = _yastik(tv, m, 3.4 * G.s, 0.4) * (0.74 + 0.26 * taraf)
        _boya(tv, G, m, _ton(sh, TEN, [0.3, 0.52, 0.8]), math.pi / 2, 1.3, 4, seed + 22 + sx, kenar=0.12, iki=False)
        q = np.array([(26.6, Ht - 28.8), (29.0, Ht - 31.4), (29.4, Ht - 36.2), (28.4, Ht - 41), (26.4, Ht - 43.4)], np.float32); q[:, 0] *= sx
        _cizgi(tv, G, q, 0.8, C('ten_kk') * (1.0 if taraf else 0.9), alfa=0.5, seed=seed + 24 + sx)

def sac_ciz(tv, G, Ht, yas, seed=0):
    g = bas_geo(Ht, yas)
    uu, vv = G.uv(tv)
    sk, sl, so, si, sa = _sac_renk(yas)
    s = _kafa_isik(tv, G, g)
    m = _maske(tv, G, g['sac'], titreme=0.22, n=160, seed=seed + 30)
    # tasarlanmış değer: kubbe ışığı + ense çizgisine doğru koyulaşma (saç takkeden ve enseden ayrı okunur)
    d = s * (1 - 0.2 * smooth(Ht - 46, Ht - 58, vv))
    if yas == 'genc':
        model = _ton(d, [sk, sl, so, si], [0.3, 0.5, 0.74], d=0.05)
    else:
        model = _ton(d, [sk, sl, so, si], [0.26, 0.46, 0.7], d=0.05)
    ang = math.pi / 2 + 0.36 * np.clip(uu / 27, -1.2, 1.2) * G.yon          # darbeler ense ortasına doğru akar
    _boya(tv, G, m, model, ang, 1.7, 6.8, seed + 32, jit=0.012, aci_jit=0.06, yay=0.1, kenar=0.04)
    # üç uzun akış tutamı (koyu oluk + ışık tarafında açık sırt): saç dokusu, örgü/bere gibi düzenli değil
    def tutam():
        for j, (u0, L, eg) in enumerate(((-15.5, 22, -0.12), (16.0, 20, 0.14))):
            v0 = Ht - 27.5
            p = np.array([(u0, v0), (u0 * 0.9 + eg * 6, v0 - L * 0.55), (u0 * 0.72 + eg * 10, v0 - L)], np.float32)
            _cizgi(tv, G, p, 1.0, sk, alfa=0.22, seed=seed + 60 + j)
            lit = G.yon * u0 > -2
            _cizgi(tv, G, p + np.array([1.6 * G.yon, 0.4], np.float32), 0.9, si if lit else so, alfa=0.24 if lit else 0.14, seed=seed + 70 + j)
    _maskeli(tv, m, tutam)
    # saçın enseye düşen ince gölgesi (saçla birlikte hareket eder)
    sinir = smooth(15.5, 13.0, np.abs(uu)).astype(np.float32)
    alt = np.array([(-15, Ht - 55.4), (-7, Ht - 58.0), (0, Ht - 59.6), (7, Ht - 58.0), (15, Ht - 55.4)], np.float32)
    _maskeli(tv, sinir, lambda: _cizgi(tv, G, alt + (0, -2.0), 2.8, C('ten_kk') * 0.85, alfa=0.28, seed=seed + 95, incel=False))

def takke_ciz(tv, G, Ht, yas, seed=0, bas=0.0):
    """Takke (bas: eğilme anahtarı; kubbe aynı, yalnız alt kenar yükselir — bkz. bas_geo)."""
    g = bas_geo(Ht, yas, bas)
    uu, vv = G.uv(tv)
    m = _maske(tv, G, g['takke'], titreme=0.2, n=160, seed=seed + 40)
    mt = _maske(tv, G, g['takke'], titreme=0.0, n=160, seed=1)
    s = _yastik(tv, mt, 22 * G.s, 0.5)
    xx, yy = tv.XY()
    s = np.clip(0.75 * s + 0.25 * smooth(Ht - TAKKE_RIM, Ht - 4, vv) + 0.08 * np.clip((xx - G.x) / (28 * G.s), -1, 1), 0, 1)
    TK = [C('takke_kk'), C('takke_k'), C('takke'), C('takke'), C('takke_i')]
    model = renk_rampa(s, TK, [0.0, 0.3, 0.52, 0.72, 0.96])                # figur_yan ile aynı renkler
    # darbeler kubbenin enlem yayları boyunca (alt kenara yakın yatay, yanlarda yukarı kıvrılır); ince, uzun, düzgün
    ang = 0.03 - 0.2 * np.clip(uu / TAKKE_A, -1, 1) * G.yon * smooth(Ht - TAKKE_RIM + 2, Ht - 6, vv)
    _boya(tv, G, m, model, ang, 2.0, 9.0, seed + 42, jit=0.006, aci_jit=0.04, yay=0.06, kenar=0.04)
    rim = g['rim']
    # alt kenar bandı (kıvrık kenar) ve dikiş: yakın planda seçilir kalınlıkta
    bant = _serit(tv, G, rim + (0, 1.8), 3.6, uc=(0.04, 0.04), seed=seed + 43)
    _maskeli(tv, m, lambda: tv.duz(np.clip(bant * 0.3, 0, 1).astype(np.float32), C('takke_k')))
    _maskeli(tv, m, lambda: _cizgi(tv, G, rim + (0, 3.9), 0.9, C('takke_k') * 0.93, alfa=0.7, seed=seed + 44, incel=False))
    # takkenin saça düşen ince gölgesi (takkeyle birlikte hareket eder)
    sinir = smooth(27.5, 24.5, np.abs(uu)).astype(np.float32)
    _maskeli(tv, sinir, lambda: _cizgi(tv, G, rim + (0, -1.5), 2.8, hexrgb(SAC[yas][0]) * 0.8, alfa=0.3, seed=seed + 45, incel=False))


# ============================================================================ KAYA (figur_yan ile aynı dil)
# figur_yan._ciz_kaya ile AYNI faset tasarım (aynı kıyıdaki aynı kaya): düz üstlü, iri kaya; üst yüz dar bir şerit.
# Koordinat: (0,0) oturak (üst yüzün ortası), taban v=-boy; tasarım boyu 62, eni 250 (a = en/250, b = boy/62).
KAYA_SIL = [(-114, -64.5), (-123, -56), (-125, -44), (-120, -32), (-110, -19), (-96, -6), (-74, 2.5), (-40, 7), (0, 8.6), (40, 8.4),
            (74, 6.4), (98, 1.6), (112, -6), (120, -17), (124, -32), (123, -48), (116, -60), (98, -65), (40, -66), (-30, -65.6), (-90, -65.2)]
KAYA_YUZ = dict(
    ust=[(-96, -6), (-74, 2.5), (-40, 7), (0, 8.6), (40, 8.4), (74, 6.4), (98, 1.6), (112, -6), (104, -10.6), (70, -9.4), (20, -8.6),
         (-30, -9.4), (-70, -11), (-92, -13)],
    sag=[(112, -6), (120, -17), (124, -32), (123, -48), (116, -60), (104, -65), (98, -46), (100, -26), (104, -10.6)],
    sol=[(-96, -6), (-92, -13), (-100, -24), (-108, -38), (-112, -52), (-114, -64.5), (-123, -56), (-125, -44), (-120, -32), (-110, -19)],
    onsol=[(-92, -13), (-70, -11), (-30, -9.4), (-16, -9.2), (-12, -34), (-4, -66), (-114, -64.5), (-112, -52), (-108, -38), (-100, -24)],
    cip=[(38, -30), (64, -24), (74, -43), (50, -50)])

def _kaya_P(p, en, boy):
    p = np.array(p, np.float32).copy()
    p[:, 0] *= en / 250.0
    p[:, 1] = np.where(p[:, 1] < 0, p[:, 1] * boy / 62.0, p[:, 1])
    return p

def kaya_kontur(en=250.0, boy=62.0):
    """Kayanın dış konturu (figür koordinatı; (0,0) oturak)."""
    return _kaya_P(KAYA_SIL, en, boy)

def kaya_ciz_ortak(tv, G, en=250.0, boy=62.0, seed=0, figur_gen=80.0, catlak=True):
    """Ortak kaya (figur_yan._ciz_kaya ile aynı faset tasarım, renk rampası ve darbe dili). Işık dünyada sağ üstten:
    kayanın biçimi ve yüz tonları aynalanmaz. Figürün eteği kayanın yakın kenarından sarkar; temas ve yan gölge düşer."""
    G = _G(G.x, G.y, G.s, 1)
    s = G.s
    b = boy / 62.0
    uu, vv = G.uv(tv)
    m = _maske(tv, G, _kaya_P(KAYA_SIL, en, boy), titreme=0.5, n=320, seed=1301)
    # figürün kayaya düşen gölgesi: etek ucunun temas gölgesi + cübbenin sola düşen gölgesi
    hem = np.exp(-((vv + 17.0 - 0.8 * np.cos(uu / 9)) / 4.2) ** 2) * smooth(figur_gen + 4, figur_gen - 6, np.abs(uu))
    yan = np.exp(-(((uu + figur_gen + 6) / 24) ** 2 + ((vv + 10) / 14) ** 2)) * smooth(-30 * b, -6, vv)
    golge = 0.28 * hem + 0.3 * yan
    alt = smooth(-36 * b, -64 * b, vv)
    R = RENK
    TON = [hexrgb(R['kaya_kk']), hexrgb(R['kaya_k']), hexrgb(R['kaya']), hexrgb(R['kaya_i']), hexrgb(R['kaya_ii'])]
    ES = [0.2, 0.39, 0.6, 0.8]
    n = vnoise(tv.H, tv.W, 22 * tv.olcek, seed + 1320, 2) - 0.5
    # (figur_yan'daki küçük 'cip' yüzü arkadan yapışık etiket gibi okunduğu için burada yok)
    yuzler = [(None, 0.53, 0.3, 1), ('onsol', 0.44, 0.45, 2), ('sag', 0.68, 1.35, 4), ('sol', 0.3, 0.9, 5), ('ust', 0.86, 0.02, 6)]
    for ad, deger, aci, kk in yuzler:
        mf = m if ad is None else _maske_kose(tv, G, _kaya_P(KAYA_YUZ[ad], en, boy), titreme=0.35, seed=seed + 1310 + kk) * m
        shd = deger - (0.16 if ad != 'ust' else 0.0) * alt - golge + 0.03 * np.roll(n, kk * 7, axis=1)
        tv.boya(mf, _ton(shd, TON, ES, d=0.03), aci=aci, boylar=((6.0 * s, 20 * s, 1.0), (6.0 * 0.62 * s, 12 * s, 0.75)),
                jit=0.022, aci_jit=0.12, yay=0.08, kenar_sirt=0.05, seed=seed + 1330 + kk)
    K = lambda p: _kaya_P(p, en, boy)
    # üst yüzün ışıklı ağzı, çipin gölge kenarı ve çatlaklar
    _maskeli(tv, m, lambda: _cizgi(tv, G, K([(-92, -12.6), (-70, -11.2), (-30, -9.8), (20, -9.2), (70, -9.8), (104, -11)]), 1.1,
                                   hexrgb(R['kaya_ii']) * 1.04, alfa=0.45, seed=seed + 1341))
    if catlak:
        _maskeli(tv, m, lambda: _cizgi(tv, G, K([(-62, -12), (-54, -27), (-58, -42)]), 1.3, hexrgb(R['kaya_kk']), alfa=0.45, seed=seed + 1342))
        _maskeli(tv, m, lambda: _cizgi(tv, G, K([(-54, -27), (-41, -32)]), 1.0, hexrgb(R['kaya_kk']), alfa=0.32, seed=seed + 1343))
        _maskeli(tv, m, lambda: _cizgi(tv, G, K([(84, -12), (90, -30), (86, -46)]), 1.0, hexrgb(R['kaya_kk']), alfa=0.3, seed=seed + 1344))

def kaya_ciz(tv, G, en=250.0, boy=62.0, seed=0, figur_gen=80.0):
    kaya_ciz_ortak(tv, G, en, boy, seed, figur_gen)

def golge_ciz(tv, G, u0, u1, v, yk, alfa=0.38, seed=0):
    """Zemine düşen yumuşak gölge (ışık sağ üstten -> dünyada hep sola uzar; figürle aynalanmaz)."""
    G = _G(G.x, G.y, G.s, 1)
    xx, yy = tv.XY()
    cx, cy = G.w((u0 + u1) / 2, v)
    rx = abs(u1 - u0) / 2 * G.s; ry = yk * G.s
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    n = vnoise(tv.H, tv.W, 14 * tv.olcek, seed, 2) - 0.5
    a = smooth(1.0, 0.35, d + 0.1 * n) * alfa
    tv.duz(a.astype(np.float32), C('golge'))


# ============================================================================ YAKA
def _yaka_ciz(tv, G, yv, seed):
    # yaka: boyun dibini saran, uçlara doğru incelip omuz çizgisine karışan bant (uçta kanca/çıkıntı yok)
    yk = np.array([(-29.0, yv - 8.4), (-22, yv - 3.6), (-12, yv - 0.9), (0, yv + 0.4), (12, yv - 0.9), (22, yv - 3.6), (29.0, yv - 8.4),
                   (27.6, yv - 10.0), (21, yv - 8.8), (12, yv - 7.0), (0, yv - 6.3), (-12, yv - 7.0), (-21, yv - 8.8), (-27.6, yv - 10.0)], np.float32)
    my = _maske(tv, G, yk, titreme=0.18, n=140, seed=seed)
    uu, vv = G.uv(tv)
    # yaka: üst yüz ışıkta (sağda), alt kenarı ve sol ucu gölgede — iki ton + ince ışık sırtı
    d = 0.5 + 0.38 * smooth(yv - 6, yv - 2, vv) * smooth(-24, -6, uu * G.yon) - 0.3 * smooth(-12, -26, uu * G.yon)
    model = _ton(d, [C('yaka_k'), C('yaka'), C('yaka_i')], [0.36, 0.7], d=0.04)
    _boya(tv, G, my, model, 0.0, 1.7, 8, seed + 1, kenar=0.12, iki=False, jit=0.012)
    _maskeli(tv, my, lambda: _cizgi(tv, G, [(-26, yv - 7.4), (-15, yv - 2.6), (0, yv - 1.1), (15, yv - 2.6), (26, yv - 7.4)], 0.7, C('yaka_i') * 1.08, alfa=0.35, seed=seed + 2))

def yaka_maske(tv, G, yv, gen=31.0, alt=44.0):
    """Başın altını örten yaka/omuz üstü bölgesi: gövdeyle aynı boya, başın üstünde (dar: omuz kalkışıyla çakışmaz)."""
    uu, vv = G.uv(tv)
    return (smooth(yv - alt - 5, yv - alt + 4, vv) * smooth(gen + 6, gen - 6, np.abs(uu))).astype(np.float32)


# ============================================================================ OTURAN (arkadan)
def oturan_geo(yas):
    """Oturan (arkadan): eğimli omuzlar, gövdenin iki yanında sarkan kollar (dirsek belde; ön kol öne, kucağa gider),
    dirseğin altında kalçaya içeri basamak, sonra kayaya yayılan etek. Kol iç kenarı (kol_ic) sırtla kolu ayırır."""
    A = {}
    alt = [(79.0, 58.6), (76.8, 54.2), (73.4, 51.0), (71.9, 46.6), (72.1, 38), (73.6, 27), (75.8, 16), (78.6, 6), (81.2, -2.6),
           (82.6, -8.8), (82.2, -14.2), (78.8, -17.2), (70, -16.2), (60, -18.0), (48, -16.6), (36, -18.2), (24, -16.6), (12, -17.8),
           (0, -16.8)]
    dirsek_ic = [(68.8, 50.2), (60.6, 51.4), (54.2, 56.4)]
    if yas == 'genc':
        A['Ht'] = 238.0; A['yaka_v'] = 171.0; A['kambur'] = 0.0
        ust = [(0, 171), (9, 171.2), (17, 169.6), (27, 166), (38, 161.6), (48, 157.2), (56, 153.0), (62.6, 148.6), (68.2, 143.0),
               (72.0, 135.6), (74.2, 126.4), (75.4, 113), (76.4, 99), (77.6, 85), (78.8, 73), (79.6, 65.6)]
        ic = [(51.8, 70), (50.8, 84), (50.0, 100), (48.8, 116), (46.8, 130), (44.2, 142), (41.0, 152.2)]
        A['omuz'] = (64.0, 140.0); A['koltuk'] = 124.0
    else:
        A['Ht'] = 232.0; A['yaka_v'] = 168.6; A['kambur'] = 1.0
        ust = [(0, 168.6), (9, 168.3), (17, 166), (26, 162.0), (36, 156.8), (46, 151.6), (54, 146.8), (60.6, 142.2), (66.4, 136.4),
               (70.6, 129.0), (73.2, 120.0), (74.6, 108), (75.8, 95), (77.2, 82), (78.6, 71), (79.4, 64.4)]
        ic = [(51.6, 69), (50.8, 82), (50.0, 97), (48.8, 111), (46.8, 124), (43.8, 136), (40.0, 145.6)]
        A['omuz'] = (62.0, 131.0); A['koltuk'] = 116.0
    sil = _egri_omuz(_ayna(ust + alt)); et = sil[:, 1] < -9.0        # etek ucu taş kenarından düzensiz sarkar
    uk = sil[:, 0]; sil[:, 1] += np.where(et, 2.6 * np.sin(uk * 0.083 + 0.9) + 1.9 * np.sin(uk * 0.19 + 2.2) - 1.2, 0.0) * np.clip((82.0 - np.abs(uk)) / 14.0, 0, 1)
    A['sil'] = sil.astype(np.float32)
    dis = [p for p in ust if p[0] >= ic[-1][0] - 0.5]
    A['kol'] = np.array(dis + alt[:3] + dirsek_ic + ic, np.float32)
    A['kol_ic'] = np.array(dirsek_ic[-1:] + ic, np.float32)[::-1]          # koltuk altından dirseğe
    A['dirsek'] = (77.0, 56.0)
    return A

def _egri_omuz(p):
    """Oturan gövde: figürün sol omzu ~3,4 px düşük (kusursuz simetri kırılır); yaka ve etek yerinde."""
    p = np.asarray(p, np.float32).copy()
    p[:, 1] -= 3.4 * smooth(10, 50, -p[:, 0]) * smooth(70, 135, p[:, 1])
    return p

def _oturan_alan(tv, G, A, seed):
    """Oturan gövdenin TASARLANMIŞ değer alanı ve darbe yönü: iki kol ayrı silindir gibi okunur (ışık tarafındaki kolun
    dış yarısı ışıkta, gölge tarafındaki kol gölgede), sırt orta tonda, gölge tarafındaki kola yakın şeritte koyulaşır;
    omuz üstleri yukarı bakan ışık düzlemi. Gövde ve ayrı kol katmanı aynı alanı kullanır."""
    s = G.s
    uu, vv = G.uv(tv)
    uw = uu * G.yon                               # dünyada sağa doğru
    Ht, yv, kb = A['Ht'], A['yaka_v'], A['kambur']
    m = _maske(tv, G, A['sil'], titreme=0.35, n=360, seed=seed + 1)
    xr = _satir_konum(tv, m, 6.0)
    deger = np.full(m.shape, ORTA, np.float32)
    # sırt: gölge tarafındaki kola doğru bir ton koyu şerit (sırt ışıktan döner); sınır sırtta hafif S çizer
    T = -0.5 + 0.03 * np.sin((vv - 60) / 34) - 0.04 * smooth(60, 10, vv)
    deger -= 0.13 * smooth(T + 0.12, T - 0.04, xr)                   # orta ton içinde kalır (3 ton kuralı)
    # kollar: ayrı silindirler
    for sx in (-1, 1):
        k = A['kol'].copy(); k[:, 0] *= sx; k = _egri_omuz(k)
        mk = _maske(tv, G, k, titreme=0.0, n=200, seed=11 + sx)
        isikta = G.yon * sx > 0
        xa = _satir_konum(tv, mk, 3.0)             # kolun kendi satırında -1 (dünyada sol) .. +1 (sağ)
        if isikta:
            dk = ORTA + 0.04 + (ISIKLI - ORTA - 0.04) * smooth(-0.3, -0.18, xa)
        else:
            dk = GOLGE + 0.0 * xa
        w = smooth(0.35, 0.65, mk)
        deger = deger * (1 - w) + dk * w
        # dirseğin altında kalçaya düşen kısa gölge (kol/dirsek gölgesi), basamağın hemen altı
        E = np.array(A['dirsek']) * (sx, 1)
        eg = np.exp(-(((uu - E[0] + sx * 4) / 7.0) ** 2 + ((vv - (E[1] - 12)) / 6.0) ** 2))
        deger -= 0.22 * smooth(0.3, 0.6, eg) * (1 - w)
    # omuz üstü: yukarı bakan net ışık düzlemi (gölge tarafında orta tona çıkar)
    dt = _ust_mesafe(tv, m)
    ust = smooth(12.5, 9.5, dt) * smooth(yv - 60, yv - 40, vv)
    deger = deger + 0.36 * ust
    # başın sırta düşen yumuşak, alçak gölgesi
    gb = np.exp(-(((uw + 6) / 20) ** 2 + ((vv - (yv - 9)) / 5.0) ** 2))
    deger = deger - 0.2 * smooth(0.35, 0.7, gb)
    # etek: kaya kenarından sarkan kısım (v<-4) bir ton koyu, kenarda (kat yeri) ince ışık sırtı
    sark = smooth(-3.0, -6.0, vv)
    deger = deger - 0.13 * sark * (deger > 0.6) - 0.09 * sark * (deger <= 0.6)
    kat = np.exp(-((vv + 3.2) / 1.5) ** 2) * smooth(-0.25, 0.0, xr) * smooth(0.95, 0.8, xr)
    deger = deger + 0.0 * kat        # kat yeri ışığı kaldırıldı: üç tonlu boyada etek ucunda kopuk, yazı gibi çizikler bırakıyordu
    # belden aşağı yalnız iki yan dökümü (yumuşak, uzun) + kaya kenarında kısa etek kıvrımları
    kv = []
    for sx in (-1, 1):
        kv.append(([(sx * 50, 44), (sx * 56, 20), (sx * 62, -2)], 3.6, 0.26))
        kv.append(([(sx * 44, -2), (sx * 44.8, -9), (sx * 46.0, -16.6)], 3.4, 0.2))
    # oturma kıvrımları: belden kalçaya, simetrik olmayan üç yumuşak döküm; ağırlığın kumaşı gerdiği yerde toplanır
    kv += [([(-17, 48), (-24, 30), (-37, 11)], 4.0, 0.22), ([(9, 42), (17, 26), (30, 11)], 3.8, 0.22), ([(-7, 30), (-3, 20), (-4, 9)], 3.0, 0.17)]
    deger = _kivrim_deger(tv, G, deger, kv, seed + 70)
    # darbe yönü: dikey, A çizgisine göre hafif yelpaze; omuz üstünde omuz eğimi boyunca
    ang = math.pi / 2 - 0.16 * np.clip(xr, -1, 1)
    w_om = smooth(yv - 34, yv - 14, vv)
    ang = ang * (1 - w_om) + (0.36 * np.tanh(uw / 22)) * w_om
    return m, np.clip(deger, 0, 1), ang

def _oturan_kol_kes(tv, G, A):
    """Ayrı sağ kol katmanı varken gövdeden çıkarılan bölge (yumuşak): kolun iç kenarının 10 px dışından ötesi, koltuk
    altından omuz başının 4 px altına kadar. Kol poligonuyla kesiştirilmez: silüetin dış kenarında ince şerit kalmaz
    (kol ±5° dönünce havada 'hayalet kontur' olmaz)."""
    uu, vv = G.uv(tv)
    ic = A['kol_ic'][np.argsort(A['kol_ic'][:, 1])]
    ic_u = np.interp(vv, ic[:, 1], ic[:, 0])
    # alt sınır: dirseğin dış-alt yarısı da kolda (dönünce gövdede durağan bir dirsek kopyası kalmaz); iç-alt köşede
    # gövde dolgusu biraz daha yukarı kadar kalır (kol dışa dönünce kalçanın üstü açılmaz)
    v0 = ic[:, 1].min() - 2
    alt = v0 - (v0 - 53.0) * smooth(64.0, 70.0, uu) - 3.5 * smooth(70.0, 73.0, uu)
    kes = (uu > ic_u + 10.0) & (vv > alt) & (vv < A['omuz'][1] - 4)
    return _yumusat(tv, kes.astype(np.float32), 0.4)

def oturan_govde_ciz(tv, G, A, seed=0, kol_ayri=False):
    m0, deger, ang = _oturan_alan(tv, G, A, seed)
    m = m0
    ks = None
    if kol_ayri:   # sağ kol ayrı katmanda: gövde silüetini sağ kolun iç kenarının 10 px dışına çek (±5° dönüşte boşluk açılmaz)
        ks = _oturan_kol_kes(tv, G, A)
        m = m0 * (1 - ks)
    _kumas_boya(tv, G, m, deger, ang, seed + 4, kenar=0.06)
    yv = A['yaka_v']
    uu, vv = G.uv(tv)
    _yaka_ciz(tv, G, yv, seed + 40)
    # ışık kenarı yalnız gerçek dış silüette (kesim sınırında değil)
    sinir = smooth(-4, 4, vv).astype(np.float32) * smooth(yv - 2, yv - 12, vv).astype(np.float32)
    if ks is not None: sinir = sinir * (1 - ks)
    _isik_kenari(tv, m0, sinir=sinir)
    for sx in (-1, 1):
        if sx == 1 and kol_ayri: continue
        _kol_cizgi(tv, G, A, sx, seed + 50 + sx)

def oturan_kol_ciz(tv, G, A, seed=0):
    """Ayrı sağ kol katmanı (isteğe bağlı): gövdeyle aynı değer alanı, üstte omuza yumuşakça kaynaşır. Işık kenarı
    silüetin kendisinden hesaplanır (üstteki yumuşak geçişte çizgi oluşmaz)."""
    m, deger, ang = _oturan_alan(tv, G, A, seed)
    ma = _maske(tv, G, A['kol'], titreme=0.0, n=200, seed=seed + 6)
    ma = np.maximum(ma, _oturan_kol_kes(tv, G, A))             # gövdeden çıkarılan bölgenin tamamı bu katmanda
    uu, vv = G.uv(tv)
    ou = A['omuz']
    a = ma * m * smooth(ou[1] + 14, ou[1] + 2, vv)
    _kumas_boya(tv, G, a, deger, ang, seed + 4, kenar=0.0)
    _isik_kenari(tv, m, sinir=(ma * smooth(ou[1] + 14, ou[1] + 2, vv)).astype(np.float32))
    _kol_cizgi(tv, G, A, 1, seed + 51)

def _kol_cizgi(tv, G, A, sx, seed):
    """Kolla sırt arası ayrım çizgisi: gölge tarafında koyu; ışık tarafında yarı kalın ve daha açık."""
    ic = A['kol_ic'].copy(); ic[:, 0] *= sx; ic = _egri_omuz(ic)
    ic = ic + np.array([sx * 0.5, 0], np.float32)
    isikta = G.yon * sx > 0
    P = bezier(G.W(ic), 40)
    n = len(P)
    for i in range(n - 1):
        t = i / (n - 1)
        w = (0.25 + 1.15 * smooth(0.0, 0.5, t) * (1 - 0.45 * smooth(0.85, 1.0, t))) * G.s * (0.5 if isikta else 1.1)
        tv.cizgi(P[i:i + 2], w, C('cubbe_k') if isikta else C('cubbe_kk') * 0.9, alfa=0.55 if isikta else 0.7, incel=False, seed=seed + i)


# ============================================================================ AYAKTA (arkadan)
def ayakta_geo(yas):
    A = {}
    if yas == 'genc':
        A['Ht'] = 462.0; A['yaka_v'] = 394.6; dv = 0.0; A['kambur'] = 0.0
        ust = [(0, 394.6), (9, 395), (17, 393.6), (27, 389.6), (38, 385), (48, 380.6), (56, 376.6), (61, 374.4)]
    else:
        A['Ht'] = 450.0; A['yaka_v'] = 386.0; dv = -9.0; A['kambur'] = 1.0
        ust = [(0, 386), (9, 386.2), (17, 384.4), (27, 379.6), (38, 374), (48, 368.8), (56, 365.4), (61, 363.6)]
    A['dv'] = dv
    J = (66.0, 356.0 + dv); E = (71.0, 268.0 + 0.6 * dv); W = (75.0, 207.0 + 0.3 * dv)
    A['omuz_j'], A['dirsek'], A['bilek'] = J, E, W
    A['r_omuz'], A['r_ust'], A['r_dirsek'], A['r_bilek'] = 16.0, 16.0, 13.0, 11.0
    # omuz başı (deltoit) GÖVDEDE DEĞİL, kol_ust'ün yuvarlak başıdır (J merkezli, r 16). Gövdenin trapez çizgisi omuz
    # başına teğet biçimde J hizasında biter, sonra omuz başının içinden koltuk altına iner. Kollar gövdenin ARDINDA
    # çizilir (arkadan bakışta sırt, kolun iç kenarını hafifçe örter; öne uzanan kolun kökü omzun ardında kalır).
    ball = [(64.4, ust[-1][1] - 1.8), (63.0, J[1] + 10.0), (60.4, J[1] + 3.0), (58.2, J[1] - 6.0)]
    koltuk = [(57.4, J[1] - 23.6)]
    yan = [(56.8, J[1] - 30), (57.2, 312), (57.6, 290), (58.2, 268), (59.2, BEL_V), (60.6, 230), (63, 205), (66.4, 175), (70.6, 140),
           (75, 100), (79.4, 62), (82.8, 38), (85, 26.5), (86.2, 21.8)]
    hem = [(80, 19.6), (66, 22), (50, 19.8), (34, 22), (18, 19.8), (6, 21.4), (0, 20.4)]
    A['sil'] = _ayna(ust + ball + koltuk + yan + hem)
    # sol kol (asa tutan): dirsek bükük, ön kol ileri-dışa (arkadan kısalmış). Manşetten kısa bir bilek iner; yumruk asayı
    # topuzun hemen altından kavrar: topuz yumruğun üstünde ~5 px görünür (asa yumruğun içinden geçer), asa yumruğun
    # altından yere iner. Asa figur_yan'daki gibi baston boyu.
    # Ön kol yumruğa iç-üst yandan girer (ileri-dışa uzanan, kısalmış ön kol): manşet yumruğun iç üst köşesinde, topuz
    # yumruğun üstünde manşetin dış köşesinin altında açıkta kalır.
    F = (-104.5, 231.0 + dv)
    a0 = (-104.0, 4.0)
    d = np.array([F[0] - a0[0], F[1] - a0[1]]); d /= np.linalg.norm(d)
    A['asa'] = (a0, (F[0] + d[0] * 11.5, F[1] + d[1] * 11.5))       # topuz: tepe noktası + 3.5 merkezli, +7.4'e kadar
    A['yumruk'] = F
    A['sol_j'] = (-J[0], J[1]); A['sol_e'] = (-72.0, 266.0 + dv); A['sol_w'] = (-93.0, 241.0 + dv)
    return A

def _ayakta_alan(tv, G, A, seed):
    """Ayakta gövde + etek: tasarlanmış 3 düzlemli değer alanı, uzun etek kıvrımları."""
    uu, vv = G.uv(tv)
    uw = uu * G.yon
    Ht, yv, kb = A['Ht'], A['yaka_v'], A['kambur']
    J = A['omuz_j']
    m = _maske(tv, G, A['sil'], titreme=0.35, n=460, seed=seed + 30)
    xr = _satir_konum(tv, m, 7.0)
    deger = np.full(m.shape, ORTA, np.float32)
    T = -0.34 + 0.05 * smooth(yv - 80, yv - 30, vv) - 0.05 * smooth(220, 120, vv) + 0.025 * np.sin((vv - 200) / 45)
    deger -= (ORTA - GOLGE) * smooth(T + 0.02, T - 0.02, xr)
    L = 0.52 - 0.04 * smooth(200, 80, vv)
    deger += (ISIKLI - ORTA) * smooth(L - 0.02, L + 0.02, xr)
    dt = _ust_mesafe(tv, m)
    deger += 0.38 * smooth(12.5, 9.5, dt) * smooth(yv - 50, yv - 30, vv)
    gb = np.exp(-(((uw + 6) / 20) ** 2 + ((vv - (yv - 9)) / 5.5) ** 2))
    deger -= 0.2 * smooth(0.35, 0.7, gb)
    # etek kıvrımları: belden etek ucuna yelpaze; gölge tarafında görünmez kalır (3 ton kuralı)
    kv = []
    for sx in (-1, 1):
        kv.append(([(sx * 19, 236), (sx * 22, 150), (sx * 26, 64), (sx * 28, 24)], 6.0, 0.24))
        kv.append(([(sx * 50, 214), (sx * 57, 140), (sx * 65, 64), (sx * 70, 25)], 5.4, 0.22))
    deger = _kivrim_deger(tv, G, deger, kv, seed + 70)
    # etek ucu: alt kenar boyunca ince koyu bant
    deger -= 0.3 * smooth(26, 23, vv) * smooth(0.0, 0.2, m)
    ang = math.pi / 2 - 0.2 * np.clip(xr, -1, 1) * smooth(250, 150, vv)
    w_om = smooth(yv - 34, yv - 14, vv)
    ang = ang * (1 - w_om) + (0.36 * np.tanh(uw / 22)) * w_om
    return m, np.clip(deger, 0, 1), ang

def ayakta_govde_ciz(tv, G, A, seed=0):
    yv = A['yaka_v']
    m, deger, ang = _ayakta_alan(tv, G, A, seed)
    _kumas_boya(tv, G, m, deger, ang, seed + 32, kenar=0.07)
    uu, vv = G.uv(tv)
    _yaka_ciz(tv, G, yv, seed + 60)
    _isik_kenari(tv, m, sinir=smooth(22, 30, vv).astype(np.float32) * smooth(yv - 2, yv - 12, vv).astype(np.float32))

# ---------------------------------------------------------------------------- kollar (ayakta)
def _kol_deger(tv, G, m, sx, ust_bant=None, hareketli=False):
    """Kol kumaşının değer alanı: ışık tarafındaki kolun dış yarısı ışıkta, iç yarısı orta; gölge tarafındaki kol gölgede.
    hareketli (kalkan sağ kol) gölge tarafındaysa (ayna, yon=-1): dinlenmede gövdeye bakan iç kenarında dar bir orta ton
    bandı — kol kalkınca bu kenar üste gelir ve sağ üstten gelen ışığı alır (yatay kolun üst yüzü düz gölge kalmaz)."""
    xr = _satir_konum(tv, m, 4.0)
    isikta = G.yon * sx > 0
    if isikta:
        if hareketli: d = np.full(m.shape, 0.5 * (ORTA + ISIKLI), np.float32)      # tek düzlem; hacim _kol_boya'da yumuşak geçişle
        else:
            d = ORTA + (ISIKLI - ORTA) * smooth(-0.12, -0.08, xr)
            d -= (ORTA - GOLGE) * smooth(-0.78, -0.84, xr)            # iç kenarda (gövdeye bakan) dar gölge şeridi
    else:
        d = np.full(m.shape, GOLGE, np.float32)
        if hareketli:
            ic = xr * (-sx * G.yon)                               # +1: gövdeye bakan (iç) kenar
            d = d + (ORTA - GOLGE) * smooth(0.36, 0.5, ic)
    if ust_bant is not None:
        d = d + 0.38 * ust_bant
    return np.clip(d, 0, 1).astype(np.float32), xr

R_MANSET = 14.2          # ön kolun manşet (kol ağzı) ucundaki yarıçapı: dirsekten (12.6) hafifçe genişler

def _kol_poligonlari(A, sx=1, E=None, W=None):
    """Üst kol (omuz->dirsek) ve ön kol (dirsek->manşet ucu) kapsülleri. Manşet ucu bileğin 2 px ötesindedir: el
    manşetin içinden çıkar (bilek teni görünmez)."""
    J, E0, W0 = A['omuz_j'], A['dirsek'], A['bilek']
    J = (sx * J[0], J[1])
    E = (sx * E0[0], E0[1]) if E is None else E
    W = (sx * W0[0], W0[1]) if W is None else W
    ax = np.array(W, float) - np.array(E, float); ax /= np.linalg.norm(ax)
    Cm = (W[0] + 2.0 * ax[0], W[1] + 2.0 * ax[1])
    ust = _kapsul(J, A['r_ust'], E, A['r_dirsek'])
    alt = _onkol_kontur(E, Cm, A['r_dirsek'] - 0.4, R_MANSET)
    return ust, alt, J, E, W, Cm

def _onkol_kontur(E, Cm, r0, r1):
    """Ön kol + manşet: dirsekte yuvarlak (üst kolla boğumsuz birleşir), uçta hafif yuvarlatılmış düz kol ağzı."""
    E = np.asarray(E, float); Cm = np.asarray(Cm, float)
    ax = (Cm - E) / np.linalg.norm(Cm - E); nr = np.array([-ax[1], ax[0]])
    pts = [E + r0 * (math.cos(a) * nr - math.sin(a) * ax) for a in np.linspace(0, math.pi, 15)]
    L = np.linalg.norm(Cm - E)
    for t in np.linspace(0.1, 0.92, 6):
        pts.append(E + ax * L * t - nr * (r0 + (r1 - r0) * t ** 1.5))
    for t in np.linspace(-1, 1, 9):                    # kol ağzı: köşeleri yuvarlak, ortası hafif dışbükey
        c = abs(t) ** 3
        pts.append(Cm + nr * r1 * t * (1 - 0.06 * c) - ax * (1.8 * c - 0.8 * (1 - t * t)))
    for t in np.linspace(0.92, 0.1, 6):
        pts.append(E + ax * L * t + nr * (r0 + (r1 - r0) * t ** 1.5))
    return np.array(pts, np.float32)

def _kol_boya(tv, G, A, m, J, E, Cm, sx, seed, ust_bant=True, hareketli=False):
    """Kol kumaşı: değer alanı + dirsek kıvrımı + manşet bandı; ışık tarafında ışık kenarı."""
    uu, vv = G.uv(tv)
    dt = _ust_mesafe(tv, m)
    d, xr = _kol_deger(tv, G, m, sx, ust_bant=(smooth(11, 8, dt) * smooth(J[1] - 10, J[1] + 2, vv)) if ust_bant else None,
                       hareketli=hareketli)
    E = np.asarray(E, float); Cm = np.asarray(Cm, float)
    ax = (Cm - E) / np.linalg.norm(Cm - E); nr = np.array([-ax[1], ax[0]])
    # dirsek: iç yanda kısa kıvrım (bir ton koyu) — kol dönerken de yerinde kalır
    kv = [([E - nr * sx * 9 - ax * 6, E - nr * sx * 4 - ax * 1, E + nr * sx * 1 + ax * 2], 2.6, 0.3)]
    # manşet: kol ağzının 5 px gerisinde ince katlanma çizgisi (bir ton koyu) ve önünde ışıklı kat
    kv.append(([Cm - ax * 6 - nr * 12, Cm - ax * 6.6, Cm - ax * 6 + nr * 12], 1.8, 0.22))
    d = _kivrim_deger(tv, G, d, kv, seed + 20)
    ang = np.full(m.shape, math.pi / 2, np.float32) - 0.08 * sx * G.yon
    _kumas_boya(tv, G, m, d, ang, seed + 5, kenar=0.06, en=3.6, boy=13)
    if hareketli:       # uzanan kol: hacim kenara kadar kesintisiz, testere dişi bırakmayan yumuşak geçişle
        xk = cv2.GaussianBlur(xr.astype(np.float32), (0, 0), 1.5 * tv.olcek) * (1 if G.yon * sx > 0 else 0.6)
        tv.rgb = (tv.rgb * (1 + 0.12 * smooth(0.05, 0.85, xk) - 0.30 * smooth(-0.05, -0.95, xk))[..., None]).astype(tv.rgb.dtype)
    elif G.yon * sx > 0:
        _isik_kenari(tv, m, gen=1.2)
    # kol ağzının iç astarı: uçta ince koyu dudak (arkadan yalnız kenar seçilir)
    _maskeli(tv, m, lambda: _cizgi(tv, G, [Cm + nr * (R_MANSET - 1.5) - ax * 0.6, Cm + ax * 0.3, Cm - nr * (R_MANSET - 1.5) - ax * 0.6],
                                   1.6, C('cubbe_kk'), alfa=0.55, seed=seed + 9, incel=False))

def kol_tuval_ciz(tv, G, A, sx=1, seed=0, hareketli=False):
    """Hareketli kol (üst kol + ön kol/manşet) tek tuvalde, dinlenme pozunda: dirsekte iki parça aynı boyayla üst üste
    biner (koyu hilal yok). kol_ust / kol_alt katmanları bu tuvalden maskeyle ayrılır."""
    ust, alt, J, E, W, Cm = _kol_poligonlari(A, sx)
    tt = 0.06 if hareketli else 0.3
    m = np.maximum(_maske_kose(tv, G, ust, titreme=tt, seed=seed + 1), _maske(tv, G, alt, titreme=tt, n=120, seed=seed + 2))
    _kol_boya(tv, G, A, m, J, E, Cm, sx, seed, hareketli=hareketli)
    if hareketli: tv.a = np.minimum(tv.a, m)
    return m

EL_Q = np.array([(8.0, 3.0), (8.7, -3.0), (9.9, -9.0), (10.5, -15.0), (10.2, -20.5), (9.9, -26.0), (9.0, -30.0), (7.4, -31.4), (6.1, -30.8),   # serçe
                 (5.7, -30.4), (5.2, -33.8), (3.9, -36.0), (2.2, -36.0), (1.2, -34.8), (0.8, -34.0),                       # yüzük
                 (0.2, -36.9), (-1.3, -38.6), (-3.0, -38.0), (-3.8, -35.8), (-4.1, -34.2), (-4.9, -35.4), (-6.3, -35.6),      # orta, işaret
                 (-7.6, -33.8), (-8.1, -29.6), (-8.2, -25.0), (-8.5, -20.6), (-9.3, -19.0),
                 (-10.6, -21.0), (-12.2, -24.0), (-13.8, -25.4), (-15.3, -24.2), (-15.2, -20.6), (-13.8, -15.4), (-11.9, -9.6),        # başparmak
                 (-10.2, -4.0), (-8.8, 0.4), (-8.0, 3.0)], np.float32)
EL_BASPARMAK = np.array([(-9.0, -19.2), (-8.6, -15.4), (-7.4, -11.4)], np.float32)   # başparmak ayrım çizgisi
EL_PARMAK = [np.array(p, np.float32) for p in ([(5.7, -30.2), (5.7, -24.6), (5.2, -19.0)], [(0.8, -33.8), (1.0, -26.6), (0.9, -19.4)],
                                               [(-4.1, -34.0), (-3.7, -27.0), (-3.4, -20.4)])]      # birleşik dört parmağın ayrımları

def el_kontur(W, sx=1, boy=31.0, en=23.0):
    """Sarkan el (eldiven silüeti, elin sırtı görünür): bilek manşetin içinde (üst uç bileğin 3 px üstünde); iç yanda
    (gövdeye bakan) ayrık, dolgun başparmak kütlesi ve parmaklarla arasında küçük bir çentik; parmak ucu yassı.
    Uzanmada kol dönünce başparmak alta gelir (avuç aşağı)."""
    u0, v0 = W
    p = EL_Q.copy()
    p[:, 0] *= en / 23.0; p[:, 1] *= boy / 31.0
    p[:, 0] *= sx                      # başparmak tarafı (iç yan) gövdeye bakar
    return p + np.array([u0, v0], np.float32)

def el_ciz(tv, G, kontrol, sx=1, seed=0, en=23.0, boy=31.0, isikli=None):
    m = _maske(tv, G, kontrol, titreme=0.15, n=110, seed=seed)
    sh = _yastik(tv, m, 5.0 * G.s, 0.36) * (1.0 if (G.yon * sx > 0 if isikli is None else isikli) else 0.84)
    TEN = [C('ten_kk'), C('ten_k'), C('ten'), C('ten_i')]
    _boya(tv, G, m, _ton(sh, TEN, [0.28, 0.5, 0.8], d=0.04), math.pi / 2, 1.5, 4.4, seed + 2, kenar=0.12, iki=False, jit=0.016)
    # başparmak kütlesini elin sırtından ayıran yumuşak çizgi (çentikten bileğe) + bilekte manşetin düşürdüğü ince gölge
    o = kontrol[0] - EL_Q[0] * np.array([sx * en / 23.0, boy / 31.0], np.float32)
    bp = EL_BASPARMAK * np.array([sx * en / 23.0, boy / 31.0], np.float32) + o
    def ayrim():
        _cizgi(tv, G, bp, 1.2, C('ten_kk'), alfa=0.55, seed=seed + 5)
        for i, q in enumerate(EL_PARMAK): _cizgi(tv, G, q * np.array([sx * en / 23.0, boy / 31.0], np.float32) + o, 1.0, C('ten_kk'), alfa=(0.55, 0.6, 0.5)[i], seed=seed + 6 + i)
    _maskeli(tv, m, ayrim)
    tepe = kontrol[[0, -1]].mean(0)
    _maskeli(tv, m, lambda: tv.duz(np.clip(smooth(tepe[1] - 9, tepe[1] - 3, G.uv(tv)[1]) * 0.35, 0, 1).astype(np.float32), C('ten_kk')))
    return m

YUMRUK_Q = np.array([(6.5, 11.4), (10.0, 8.4), (10.9, 3.0), (10.2, -4.0), (8.2, -9.4), (4.6, -12.2), (0.0, -12.8), (-4.6, -12.0),
                     (-8.2, -9.6), (-10.5, -5.0), (-11.3, 1.0), (-10.9, 6.6), (-8.5, 10.6), (-3.8, 12.4), (1.4, 12.6)], np.float32)
# yumruk (arkadan): üstte işaret parmağı/başparmak boğumu geniş, altta serçe parmak tarafı dar; dış yanda boğum sırtı

def yumruk_kontur(A):
    """Asa yumruğu + manşetten inen kısa bilek (sol el; figür koordinatı)."""
    F = np.asarray(A['yumruk'], np.float32)
    Wl = np.asarray(A['sol_w'], np.float32)
    return YUMRUK_Q + F, np.array([Wl + (-3.0, 6.0), Wl + (6.0, 2.0), F + (10.4, 3.0), F + (4.4, 11.0)], np.float32)

def yumruk_ciz(tv, G, A, seed=0):
    """Asayı kavrayan sol yumruk (arkadan: elin sırtı ve boğumlar dışta) ve manşetten inen kısa bilek. Asa yumruğun
    ortasından geçer; topuzu yumruğun üstünde, bileğin dış yanında görünür."""
    F = np.asarray(A['yumruk'], float)
    q, bl = yumruk_kontur(A)
    mf = np.maximum(_maske(tv, G, q, titreme=0.12, n=100, seed=seed), _maske_kose(tv, G, bl, titreme=0.1, seed=seed + 7))
    mf = np.clip(_yumusat(tv, mf, 0.35) * 1.15, 0, 1) * (mf > 0.02)
    sh = _yastik(tv, mf, 5.5 * G.s, 0.38) * (1.0 if G.yon < 0 else 0.88)
    uu, vv = G.uv(tv)
    sh = sh - 0.16 * smooth(F[1] + 7, F[1] + 13, vv) * smooth(F[0] - 2, F[0] + 6, uu)   # bilek manşetin gölgesinde
    TEN = [C('ten_kk'), C('ten_k'), C('ten'), C('ten_i')]
    _boya(tv, G, mf, _ton(np.clip(sh, 0, 1), TEN, [0.28, 0.5, 0.8], d=0.04), math.pi / 2, 1.5, 4.5, seed + 1, kenar=0.12, iki=False, jit=0.016)
    def bogum():
        # boğum sırtı: dış yanda dikey yay (z1–3'te seçilir); parmak araları: üç kısa çentik; bilekle elin sırtı arası kıvrım
        _cizgi(tv, G, [(F[0] - 3.4, F[1] + 10.4), (F[0] - 5.6, F[1] + 1.0), (F[0] - 4.6, F[1] - 9.8)], 1.4, C('ten_kk'), alfa=0.7, seed=seed + 2)
        for j, dv_ in enumerate((5.2, 0.2, -4.8)):      # kıvrık parmakların yatay ayrımları (figur_yan yumruğu ile aynı dil)
            _cizgi(tv, G, [(F[0] - 12.0, F[1] + dv_ + 0.8), (F[0] - 6.6, F[1] + dv_ + 0.1), (F[0] + 0.4, F[1] + dv_ - 0.8)], 1.5,
                   C('ten_kk') * 0.9, alfa=0.8, seed=seed + 3 + j)
        _cizgi(tv, G, [(F[0] - 3.0, F[1] + 11.4), (F[0] + 2.4, F[1] + 9.6), (F[0] + 7.6, F[1] + 9.8)], 1.0, C('ten_kk'), alfa=0.4, seed=seed + 9)
    _maskeli(tv, mf, bogum)
    return mf

def ayakta_kol_sol_ciz(tv, G, A, asa=False, seed=0):
    """Sol kol (statik). Çizim sırası: el/yumruk -> üst kol + ön kol/manşet (el manşetten çıkar)."""
    if not asa:
        el_ciz(tv, G, el_kontur(np.array(A['bilek']) * (-1, 1) + (0, 2), sx=1), sx=1, seed=seed + 30, isikli=False)
        kol_tuval_ciz(tv, G, A, sx=-1, seed=seed)
        return
    J, E, Wl = A['sol_j'], A['sol_e'], A['sol_w']
    yumruk_ciz(tv, G, A, seed=seed + 20)
    ust, alt, J, E, Wl, Cm = _kol_poligonlari(A, -1, E=E, W=Wl)
    m = np.maximum(_maske_kose(tv, G, ust, titreme=0.3, seed=seed + 1), _maske(tv, G, alt, titreme=0.25, n=120, seed=seed + 2))
    _kol_boya(tv, G, A, m, J, E, Cm, -1, seed)

def kol_sol_konturlari(A, asa):
    """Sol kolun bütün çizim konturları (katman kutusu bunlardan hesaplanır: el/yumruk kutuda kesilmez)."""
    if asa:
        ust, alt = _kol_poligonlari(A, -1, E=A['sol_e'], W=A['sol_w'])[:2]
        q, bl = yumruk_kontur(A)
        return [ust, alt, q, bl]
    ust, alt = _kol_poligonlari(A, -1)[:2]
    return [ust, alt, el_kontur(np.array(A['bilek']) * (-1, 1) + (0, 2), sx=1)]

def asa_ciz(tv, G, A, seed=0):
    """Asa (figur_yan ile aynı tasarım): hafif eğri, uca doğru incelen, budaklı; tepesi yuvarlak topuz, yumruğun üstünde."""
    T = np.array(A['asa'][0], float); top = np.array(A['asa'][1], float)
    v = top - T; L = np.linalg.norm(v); d = v / L; nr = np.array([-d[1], d[0]])
    n = 40; sol, sag = [], []
    for i in range(n + 1):
        t = i / n
        c = T + v * t + nr * 1.0 * math.sin(t * 6.5 + 0.6)
        r = 3.3 + 0.6 * t + 0.3 * math.sin(t * 21)
        sol.append(c + nr * r); sag.append(c - nr * r)
    tepe = [top + d * 3.0 + nr * 4.4, top + d * 6.4 + nr * 2.2, top + d * 7.4 - nr * 0.8, top + d * 5.4 - nr * 4.2, top + d * 1.0 - nr * 4.6]
    k = np.array(sol + tepe + sag[::-1], np.float32)
    m = _maske(tv, G, k, titreme=0.12, n=260, seed=seed + 1)
    sh = _yastik(tv, m, 2.8 * G.s, 0.3)
    model = _ton(sh, [C('asa_k') * 0.82, C('asa_k'), C('asa'), C('asa_i')], [0.28, 0.5, 0.78], d=0.04)
    uu, vv = G.uv(tv)
    model = model * (1 - 0.18 * smooth(10, 0, vv))[..., None]          # uçta toprak
    _boya(tv, G, m, model, math.pi / 2, 1.8, 11, seed + 3, kenar=0.14, iki=False, aci_jit=0.04)
    def budak():
        for t, sg in ((0.3, 1), (0.56, -1), (0.8, 1)):
            c = T + v * t + nr * 1.0 * math.sin(t * 6.5 + 0.6)
            _cizgi(tv, G, [c - d * 2.8 + nr * 1.8 * sg, c - nr * 1.5 * sg, c + d * 2.8 + nr * 1.1 * sg], 1.1, C('asa_k') * 0.78, alfa=0.55,
                   seed=seed + 5 + int(10 * t))
    _maskeli(tv, m, budak)
    # yere temas gölgesi
    xx, yy = tv.XY()
    cx, cy = G.w(T[0], 0)
    tv.duz(np.clip(0.55 * np.exp(-(((xx - cx + 2 * G.s) / (7 * G.s)) ** 2 + ((yy - cy - 0.5 * G.s) / (1.8 * G.s)) ** 2)), 0, 1).astype(np.float32), C('golge'))

def ayakkabi_ciz(tv, G, seed=0):
    """Eteğin altından görünen iki ayakkabının arkası: düz taban, topuk bloğu, ışık sağda; altında dar temas gölgesi."""
    uu, vv = G.uv(tv)
    xx, yy = tv.XY()
    G1 = _G(G.x, G.y, G.s, 1)
    for sx in (-1, 1):   # temas gölgesi (dünyada hafif sola)
        cx, cy = G.w(sx * 19.5, 0)
        d = ((xx - cx + 2.5 * G.s) / (15.5 * G.s)) ** 2 + ((yy - cy - 0.8 * G.s) / (2.6 * G.s)) ** 2
        tv.duz(np.clip(0.62 * smooth(1.0, 0.25, d), 0, 1).astype(np.float32), C('golge'))
    for sx in (-1, 1):
        c = sx * 19.5
        k = np.array([(c - 9.6, 30), (c + 9.6, 30), (c + 10.4, 14), (c + 11.0, 5), (c + 11.2, 1.6), (c + 10.4, 0.3), (c - 10.4, 0.3),
                      (c - 11.2, 1.6), (c - 11.0, 5), (c - 10.4, 14)], np.float32)
        m = _maske_kose(tv, G, k, titreme=0.1, seed=seed + 1 + sx)
        m = _yumusat(tv, m, 0.25)
        sh = _yastik(tv, m, 5 * G.s, 0.4) - 0.22 * smooth(12, 24, vv)
        _boya(tv, G, m, _ton(sh, [C('ayakkabi_k'), C('ayakkabi'), C('ayakkabi_i')], [0.38, 0.68], d=0.04), math.pi / 2, 2.0, 6,
              seed + 3 + sx, kenar=0.1, iki=False, jit=0.014)
        # taban ve topuk: altta koyu şerit, üstünde ince açık kenar
        tb = (smooth(4.2, 3.0, vv) * m).astype(np.float32)
        tv.duz(tb * 0.9, C('ayakkabi_k') * 0.85)
        _maskeli(tv, m, lambda c=c: _cizgi(tv, G, [(c - 10.4, 4.6), (c, 4.4), (c + 10.4, 4.6)], 0.7, C('ayakkabi_i') * 1.1, alfa=0.45,
                                            seed=seed + 9, incel=False))


# ============================================================================ kol uzanma (ekran açıları)
# Arkadan bakışta ileri (karşı kıyıya) uzanan kol: üst kol dışa-öne kalkar (ekranda yataya yakın, hafif kısalır),
# dirsek hafif bükük kalır, ön kol biraz daha kısalır, bilek hafif aşağı kırılır (avuç aşağı; parmak ucu yukarı bakmaz).
# Yen yerçekimiyle ön kolun altına sarkar (öne uzanmanın asıl ipucu). El omuz hizasında biter; baş hizasına çıkmaz.
# Ara anahtar (e=0.5): dirsek daha bükük kalkar, sonra açılır (doğal uzanma yolu). Anahtarlar, omuz->parmak ucu doğrultusu
# ve elin toplam açısı (kol_ust+kol_alt+el) u boyunca monoton artacak biçimde seçildi (kol_ust 56–96 aralığında sınandı).
UZANMA_ANAHTAR = dict(              # e: 0 -> 0.5 -> 1
    kol_ust=(0.0, 40.0, 78.0), kol_alt=(0.0, 22.0, 12.0), el=(0.0, -10.0, -16.0),
    kol_ust_k=(1.0, 0.86, 0.7), kol_alt_k=(1.0, 0.85, 0.72), el_k=(1.0, 0.98, 0.95))
UZANMA_GECIKME = dict(kol_ust=0.0, kol_ust_k=0.0, kol_alt=0.07, kol_alt_k=0.07, el=0.14, el_k=0.14)
UZANMA_EN_YUKARI = 14.0                              # omuz->parmak ucu doğrultusu yataydan en çok bu kadar yukarı (derece)

def _anahtar3(vals, e):
    """0, 0.5, 1 anahtarlarından geçen monoton parçalı kübik Hermite (PCHIP): uçlarda eğim 0 (yumuşak kalkış/oturuş),
    ortada eğim iki komşu farkın harmonik ortalaması (işaret değişiyorsa 0: tepe/çukur anahtarda oturur). Her yarıda
    monoton, türev her yerde sürekli (geri tepme ya da takılma yok)."""
    a, b, c = vals
    d1, d2 = b - a, c - b
    m = 2.0 * d1 * d2 / (d1 + d2) if d1 * d2 > 0 else 0.0          # yarım aralık biriminde orta eğim
    if e <= 0.5:
        x = e / 0.5
        return a + d1 * x * x * (3 - 2 * x) + m * (x ** 3 - x * x)
    x = (e - 0.5) / 0.5
    return b + d2 * x * x * (3 - 2 * x) + m * (x ** 3 - 2 * x * x + x)

def uzanma(u, hedef=None, savrulma=0.0):
    """Sağ kolun karşı kıyıya (ileri) uzanması. u: 0 (yanda sarkık) .. 1 (uzanmış). hedef: isteğe bağlı son değerler
    sözlüğü (anahtarlar kol_ust, kol_alt, el, kol_ust_k, kol_alt_k, el_k). savrulma: eski API ile uyum için (yok sayılır).
    Döndürür: kol_ust, kol_alt, el (derece; + dışa/yukarı) ve kısalmaları kol_ust_k, kol_alt_k, el_k."""
    u = min(1.0, max(0.0, float(u)))
    out = {}
    for k, (a, b, c) in UZANMA_ANAHTAR.items():
        if hedef and k in hedef:                        # son değer değişince ara anahtar orantılı kayar
            c2 = float(hedef[k]); b = b + (c2 - c) * 0.5; c = c2
        g = UZANMA_GECIKME[k]
        e = min(1.0, max(0.0, (u - g) / (1 - g)))
        out[k] = float(_anahtar3((a, b, c), e))
    return out

def _son_poz(hedef=None):
    return {k: (float(hedef[k]) if hedef and k in hedef else v[2]) for k, v in UZANMA_ANAHTAR.items()}


# ============================================================================ Figür
class _Parca:
    def __init__(self, ad, kutu, fn, pivot=None, rol='sabit', olcek=1.0):
        self.ad, self.kutu, self.fn, self.pivot, self.rol, self.olc = ad, kutu, fn, pivot, rol, olcek

_BOYA_BELLEK = {}

class Figur:
    def __init__(self, onek, gorunum, x, y, s=1.0, yas='ihtiyar', yon=1, par=1.0, olcek=2.4, **secenek):
        assert gorunum in ('arka_oturan', 'arka_ayakta'), gorunum
        assert yas in ('ihtiyar', 'genc'), yas
        self.onek, self.gorunum, self.x, self.y, self.s, self.yas, self.yon, self.par, self.olcek = onek, gorunum, x, y, s, yas, yon, par, olcek
        self.secenek = dict(secenek)
        self.G = _G(x, y, s, yon)
        self.seed0 = 7000 + (13 if yas == 'genc' else 0) + (100 if gorunum == 'arka_ayakta' else 0)
        self.parcalar = []
        if gorunum == 'arka_oturan':
            self._kur_oturan()
        else:
            self._kur_ayakta()
        xs = [p.kutu[0] for p in self.parcalar] + [p.kutu[2] for p in self.parcalar]
        ys = [p.kutu[1] for p in self.parcalar] + [p.kutu[3] for p in self.parcalar]
        self.kutu = (min(xs), min(ys), max(xs), max(ys))

    def _kutu(self, u0, v0, u1, v1):
        a = self.G.w(u0, v0); b = self.G.w(u1, v1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    def _kutu_dunya(self, u0, v0, u1, v1):
        G = _G(self.x, self.y, self.s, 1)
        a = G.w(u0, v0); b = G.w(u1, v1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    def ad(self, parca):
        return f'{self.onek}_{self.gorunum}_{self.yas}_{parca}'

    def pivot(self, ad):
        for p in self.parcalar:
            if p.ad == ad: return p.pivot
        raise KeyError(ad)

    def _bas_parcalari(self, Ht, yv):
        G, sd = self.G, self.seed0
        kt = self._kutu(-42, Ht - 92, 42, Ht + 6)
        P = self.parcalar
        P.append(_Parca('sakal', kt, lambda tv: sakal_ciz(tv, G, Ht, self.yas, sd + 70), pivot=G.w(0, yv - 3), rol='sakal'))
        P.append(_Parca('ense', kt, lambda tv: ense_ciz(tv, G, Ht, self.yas, sd + 80), pivot=G.w(0, yv - 3), rol='ense'))
        P.append(_Parca('kulak', kt, lambda tv: kulak_ciz(tv, G, Ht, self.yas, sd + 90), pivot=G.w(0, yv - 3), rol='kulak'))
        P.append(_Parca('sac', kt, lambda tv: sac_ciz(tv, G, Ht, self.yas, sd + 100), pivot=G.w(0, Ht - 16), rol='sac'))
        # takke: TAKKE_BAS anahtarlarında ön-boyanmış biçimler (kubbe aynı, rim yükselişi farklı); poz bas'ına göre komşu
        # iki biçim üst üste: yüksek rim'li (alt küme) tam, alçak rim'li üstte (1-w) saydamlıkla -> rim kesintisiz kayar
        for b in TAKKE_BAS:
            ad = 'takke' if b == 0 else f'takke_b{int(b):+d}'.replace('+', 'p').replace('-', 'm')
            P.append(_Parca(ad, kt, lambda tv, b=b: takke_ciz(tv, G, Ht, self.yas, sd + 110, bas=b), pivot=G.w(0, Ht), rol=f'takke@{b:g}'))

    def _kur_oturan(self):
        G, s = self.G, self.s
        A = oturan_geo(self.yas); self.A = A
        sd = self.seed0
        kaya = self.secenek.get('kaya', True)
        ken, kby = self.secenek.get('kaya_en', 250.0), self.secenek.get('kaya_boy', 62.0)
        self.kaya_en, self.kaya_boy = ken, kby
        if self.secenek.get('golge', True):
            if kaya:
                self.parcalar.append(_Parca('golge', self._kutu_dunya(-ken * 0.86 - 30, -kby - 26, ken * 0.24, -kby + 22),
                                            lambda tv: golge_ciz(tv, G, -ken * 0.82, ken * 0.2, -kby + 1, 11, 0.42, sd + 1), rol='kok', olcek=0.5))
            else:
                self.parcalar.append(_Parca('golge', self._kutu_dunya(-170, -30, 60, 26), lambda tv: golge_ciz(tv, G, -150, 50, -6, 13, 0.4, sd + 1),
                                            rol='kok', olcek=0.5))
        if kaya:
            self.parcalar.append(_Parca('kaya', self._kutu_dunya(-ken / 2 * 1.04 - 10, -kby - 8, ken / 2 * 1.04 + 10, 16),
                                        lambda tv: kaya_ciz(tv, G, ken, kby, sd + 2), rol='sabit'))
        kutu_g = self._kutu(-110, -30, 110, A['yaka_v'] + 8)
        self.kol_ayri = bool(self.secenek.get('kol_sag', False))
        self.parcalar.append(_Parca('govde', kutu_g, lambda tv: self._govde_bellek(tv, 'govde'), pivot=G.w(0, 0), rol='govde'))
        if self.kol_ayri:
            ou = A['omuz']
            self.parcalar.append(_Parca('kol_sag', kutu_g, lambda tv: oturan_kol_ciz(tv, G, A, seed=sd + 20), pivot=G.w(*ou), rol='kol_sag'))
        self._bas_parcalari(A['Ht'], A['yaka_v'])
        self.parcalar.append(_Parca('yaka', kutu_g, lambda tv: self._govde_bellek(tv, 'yaka'), pivot=G.w(0, 0), rol='yaka'))

    def _kur_ayakta(self):
        G, s = self.G, self.s
        A = ayakta_geo(self.yas); self.A = A
        sd = self.seed0
        asa = self.secenek.get('asa', self.yas == 'ihtiyar'); self.asa = asa
        P = self.parcalar
        if self.secenek.get('golge', True):
            P.append(_Parca('golge', self._kutu_dunya(-200, -26, 70, 26), lambda tv: golge_ciz(tv, G, -175, 52, -3, 12, 0.42, sd + 1),
                            rol='kok', olcek=0.5))
        if asa:
            P.append(_Parca('asa', self._kutu(-116, -8, -82, A['asa'][1][1] + 14), lambda tv: asa_ciz(tv, G, A, sd + 3), rol='kok'))
        P.append(_Parca('ayak', self._kutu(-40, -6, 40, 34), lambda tv: ayakkabi_ciz(tv, G, sd + 2), rol='kok'))
        kutu_g = self._kutu(-100, -6, 100, A['yaka_v'] + 8)
        e0, e1, e2 = ETEK_SINIR
        P.append(_Parca('etek_uc', kutu_g, lambda tv: self._govde_bellek(tv, 'etek_uc'), pivot=G.w(0, e2), rol='etek_uc'))
        P.append(_Parca('etek_orta', kutu_g, lambda tv: self._govde_bellek(tv, 'etek_orta'), pivot=G.w(0, e1), rol='etek_orta'))
        P.append(_Parca('etek', kutu_g, lambda tv: self._govde_bellek(tv, 'etek'), pivot=G.w(0, e0), rol='etek'))
        J, E, W = A['omuz_j'], A['dirsek'], A['bilek']
        kt_kol = self._kutu(J[0] - 26, W[1] - 16, J[0] + 30, J[1] + 22)
        # sağ kol (gövdenin ARDINDA, eteğin önünde). Sıra: el (manşetin içinden çıkar) -> üst kol (yuvarlak başı = omuz
        # başı) -> ön kol/manşet. Dar kollu cübbe: kol ağzı manşetle biter (sarkan yen yok; figur_yan ile aynı kol).
        ek = el_kontur((W[0], W[1] + 2), sx=-1)
        P.append(_Parca('el', self._kutu(ek[:, 0].min() - 6, ek[:, 1].min() - 6, ek[:, 0].max() + 6, ek[:, 1].max() + 6),
                        lambda tv: el_ciz(tv, G, ek, sx=-1, seed=sd + 60, isikli=True), pivot=G.w(*W), rol='el'))
        P.append(_Parca('kol_ust', kt_kol, lambda tv: self._kol_bellek(tv, 'kol_ust'), pivot=G.w(*J), rol='kol_ust'))
        P.append(_Parca('kol_alt', kt_kol, lambda tv: self._kol_bellek(tv, 'kol_alt'), pivot=G.w(*E), rol='kol_alt'))
        P.append(_Parca('govde', kutu_g, lambda tv: self._govde_bellek(tv, 'govde'), pivot=G.w(0, BEL_V), rol='govde'))
        ks = np.vstack(kol_sol_konturlari(A, asa))                 # kutu konturlardan: her yanda 6 px pay
        P.append(_Parca('kol_sol', self._kutu(ks[:, 0].min() - 6, ks[:, 1].min() - 6, ks[:, 0].max() + 6, ks[:, 1].max() + 6),
                        lambda tv: ayakta_kol_sol_ciz(tv, G, A, asa=asa, seed=sd + 150), pivot=G.w(0, BEL_V), rol='govde'))
        P.append(_Parca('omuz_sol', kutu_g, lambda tv: self._govde_bellek(tv, 'omuz_sol'), pivot=G.w(0, BEL_V), rol='govde'))
        # omuz (trapez): gövdenin üstünde, kol kalkınca boyun dibinden hafifçe kalkar
        P.append(_Parca('omuz', kutu_g, lambda tv: self._govde_bellek(tv, 'omuz'), pivot=G.w(16, A['yaka_v'] - 6), rol='omuz'))
        self._bas_parcalari(A['Ht'], A['yaka_v'])
        P.append(_Parca('yaka', kutu_g, lambda tv: self._govde_bellek(tv, 'yaka'), pivot=G.w(0, BEL_V), rol='yaka'))

    def _kol_bellek(self, tv, ne):
        key = (self.ad('kol'), _kod_imza(), tv.W, tv.H, tv.ox, tv.oy)
        if key in _BOYA_BELLEK:
            rgb, a = _BOYA_BELLEK[key]; tv.rgb = rgb.copy(); tv.a = a.copy()
        else:
            kol_tuval_ciz(tv, self.G, self.A, sx=1, seed=self.seed0 + 40, hareketli=True)
            _BOYA_BELLEK[key] = (tv.rgb.copy(), tv.a.copy())
        ust, alt, J, E, W, Cm = _kol_poligonlari(self.A, 1)
        if ne == 'kol_ust':
            mu = _maske_kose(tv, self.G, _kapsul(J, self.A['r_ust'] + 3, E, self.A['r_dirsek'] - 0.3), titreme=0.0, seed=1)
            tv.a = tv.a * mu
        else:
            ma = _maske_kose(tv, self.G, _kapsul(E, self.A['r_dirsek'] - 0.3, Cm, R_MANSET + 4), titreme=0.0, seed=2)
            uu, vv = self.G.uv(tv)
            ax = np.array(W) - np.array(E); ax /= np.linalg.norm(ax)
            t = (uu - E[0]) * ax[0] + (vv - E[1]) * ax[1]           # dirsekten bileğe eksen boyunca uzaklık
            tv.a = tv.a * ma * smooth(-14.0, -10.0, t)

    def _govde_bellek(self, tv, ne):
        key = (self.ad('govde'), _kod_imza(), tv.W, tv.H, tv.ox, tv.oy)
        if key in _BOYA_BELLEK:
            rgb, a = _BOYA_BELLEK[key]
            tv.rgb = rgb.copy(); tv.a = a.copy()
        else:
            if self.gorunum == 'arka_oturan':
                oturan_govde_ciz(tv, self.G, self.A, seed=self.seed0 + 20, kol_ayri=self.kol_ayri)
            else:
                ayakta_govde_ciz(tv, self.G, self.A, seed=self.seed0 + 20)
            _BOYA_BELLEK[key] = (tv.rgb.copy(), tv.a.copy())
        G, A = self.G, self.A
        uu, vv = G.uv(tv)
        if ne == 'yaka':
            tv.a = tv.a * yaka_maske(tv, G, A['yaka_v'])
            return
        if self.gorunum != 'arka_ayakta':
            return
        J = A['omuz_j']; yv = A['yaka_v']
        e0, e1, e2 = ETEK_SINIR
        # sağ omuz başı bölgesi (gövdeden çıkarılır, 'omuz' katmanına geçer)
        kes = np.zeros_like(uu, dtype=np.float32)            # omuz başı artık gövdede değil (kol_ust'te)
        # omuz katmanı: trapez + omuz başı; boyuna ve aşağıya doğru yumuşak geçiş (gövdenin üstüne biner)
        # Kol kalkınca katman ~4° döner (yan kenar ~3,7 px dışa kayar): omuz başının altında yan silüete 8 px'den fazla
        # yaklaşmaz -> dönünce gövde silüetinin dışına taşmaz (koltuk altında yarı saydam leke / çift ışık çizgisi olmaz)
        ic = cv2.distanceTransform((tv.a > 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32) / tv.olcek
        om = smooth(16, 30, uu) * smooth(J[1] - 14, J[1] - 4, vv)
        om = om * (1 - smooth(J[1] + 4, J[1] - 4, vv) * smooth(8.0, 4.0, ic))
        om = om * (1 - kes)
        if ne == 'omuz':
            tv.a = tv.a * om * smooth(yv - 60, yv - 40, vv); return
        if ne == 'omuz_sol':
            oms = smooth(-16, -30, uu) * np.maximum(smooth(J[1] - 30, J[1] - 12, vv) * smooth(-J[0] - 2, -J[0] + 8, uu),
                                                     smooth(J[1] - 12, J[1] - 2, vv)) * smooth(yv - 60, yv - 40, vv)
            tv.a = tv.a * oms; return
        if ne == 'govde':
            tv.a = tv.a * smooth(e0 - 14, e0 + 2, vv) * (1 - kes); return
        if ne == 'etek':
            tv.a = tv.a * smooth(e1 - 14, e1 + 2, vv) * smooth(e0 + 22, e0 + 10, vv); return
        if ne == 'etek_orta':
            tv.a = tv.a * smooth(e2 - 14, e2 + 2, vv) * smooth(e1 + 22, e1 + 10, vv); return
        if ne == 'etek_uc':
            tv.a = tv.a * smooth(e2 + 22, e2 + 10, vv); return

    def _imza(self, parca):
        d = dict(k=_kod_imza(), g=self.gorunum, y=self.yas, x=round(self.x, 3), yy=round(self.y, 3), s=round(self.s, 4), yon=self.yon,
                 o=self.olcek, p=parca, sec={k: v for k, v in sorted(self.secenek.items()) if k != 'yenile'})
        return hashlib.md5(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()

    # ---- uzanma (dünya hedefine)
    def uzanma(self, u, hedef_xy=None, ufuk_y=None, savrulma=0.0):
        """Sağ kolu dünya noktasına (ör. karşı kıyıdaki ağaç) yönelt: bütün kol zinciri, omuzdan parmak ucuna doğrultu
        hedefe bakacak biçimde döner. Sınırlar (edep ve okunuş): doğrultu yataydan en çok UZANMA_EN_YUKARI (14°) yukarı;
        parmak ucu ense saç çizgisinin (Ht-58) altında kalır (baş hizasına çıkmaz, göğe el kaldırma yok); ufuk_y (dünya y)
        verilirse parmak ucu ufuk çizgisinin altında kalır. Döndürür: uzanma(u) ile aynı sözlük."""
        son = _son_poz()
        if self.gorunum != 'arka_ayakta':
            return uzanma(u)
        A = self.A
        J = np.array(self.G.w(*A['omuz_j']))
        sk = (son['kol_alt'], son['el'], son['kol_ust_k'], son['kol_alt_k'], son['el_k'])
        def yon_acisi(ku):
            Jp, Tp = self._kol_uc(ku, sk[0], sk[1], *sk[2:])
            v = Tp - Jp; return math.degrees(math.atan2(v[1], v[0]))
        ku = son['kol_ust']
        if hedef_xy is not None:
            if (hedef_xy[0] - self.x) * self.yon < 0:
                raise ValueError('uzanma hedefi figürün öbür yanında: sağ kol oraya uzanamaz (kol ters yöne giderdi). '
                                 'Figürü yon=%d ile kurun (ayna: uzanan kol hedef tarafına geçer).' % (-self.yon))
            sag = (hedef_xy[0] - J[0]) * self.yon; yuk = J[1] - hedef_xy[1]
            psi = math.degrees(math.atan2(yuk, max(sag, 1e-3)))
            psi = min(UZANMA_EN_YUKARI, max(-12.0, psi))
            for _ in range(4):                                         # doğrultu ~ kol_ust + sabit: birkaç adımda oturur
                ku = ku + (psi - yon_acisi(ku))
        ku = min(96.0, max(56.0, ku))
        ku = self._kol_sinir(ku, *sk)[0]                               # 14° ve Ht-58 sınırı
        if ufuk_y is not None:                                         # parmak ucu ufkun en az 6 px altında
            def ufuk_asim(k):
                Jp, Tp = self._kol_uc(k, sk[0], sk[1], *sk[2:])
                return (self.y - Tp[1] * self.s) - (ufuk_y + 6 * self.s)   # <0 ise uç ufkun üstünde
            if ufuk_asim(ku) < 0:
                lo, hi = 56.0, ku
                for _ in range(40):
                    mid = 0.5 * (lo + hi)
                    if ufuk_asim(mid) < 0: hi = mid
                    else: lo = mid
                ku = max(lo, 56.0)
        return uzanma(u, hedef=dict(kol_ust=ku))

    # ---- ileri kinematik
    def _fk(self, p):
        G, s, yon = self.G, self.s, self.yon
        R = lambda a: np.array([[math.cos(math.radians(a)), -math.sin(math.radians(a))], [math.sin(math.radians(a)), math.cos(math.radians(a))]])
        def don(P0, P1, rot, sx=1.0, sy=1.0):
            P0 = np.asarray(P0, float); P1 = np.asarray(P1, float)
            return dict(rot=rot, px=P0[0], py=P0[1], sx=sx, sy=sy, dx=P1[0] - P0[0], dy=P1[1] - P0[1])
        def M(P0, P1, rot, sx=1.0, sy=1.0):
            Ra = R(rot); P0 = np.asarray(P0, float); P1 = np.asarray(P1, float)
            return lambda w: Ra @ (np.array([sx, sy]) * (np.asarray(w, float) - P0)) + P1
        kok = p.get('kok', (0.0, 0.0))
        kok = np.array((float(kok[0]), float(kok[1]) + float(p.get('bob', 0.0)) * s))
        nf = float(p.get('nefes', 0.0))
        cok = math.radians(p.get('govde', 0.0))
        g_rot = yon * p.get('govde_yan', 0.0)
        g_sy = (1 + 0.006 * nf) * (1 - 0.06 * math.sin(max(-0.5, min(1.2, cok))))
        ayakta = self.gorunum == 'arka_ayakta'
        Pg = np.array(G.w(0, BEL_V if ayakta else 0.0))
        Tg = M(Pg, Pg + kok, g_rot, 1.0, g_sy)
        out = {'govde': don(Pg, Pg + kok, g_rot, 1.0, g_sy), 'kok': dict(dx=kok[0], dy=kok[1])}
        A = self.A
        # ---- baş: ense gövdeyle kalır; kulak/saç/takke ortak (düşüş + yana yatış) dönüşüm + kendi ölçekleri
        yv, Ht = A['yaka_v'], A['Ht']
        B0 = np.array(G.w(0, yv - 3))
        th = math.radians(p.get('bas', 0.0)); phi = yon * p.get('bas_yan', 0.0)
        sn = math.sin(th)
        sp = max(0.0, sn); eg = sp / math.sin(math.radians(39.0))
        dus = (DUS if th > 0 else 0.32) * H_BAS * s * (1 - math.cos(th))    # baş öne ve aşağı gider: 39°'de ~%36 baş boyu iner
        ks = 1 - 0.23 * min(1.15, eg)                                       # öne eğilen baş arkadan dikey kısalır
        Bc = Tg(B0) + R(g_rot) @ np.array([0.0, dus])
        Qu = np.array(G.w(0, Ht)); Hu = M(B0, Bc, g_rot + phi, 1.0, g_sy)(Qu); Hm = M(Qu, Hu, g_rot + phi, 1.0, g_sy * ks)     # tepe 'dus' kadar iner, altı tepeye doğru kısalır
        sy_s = 1 - 0.36 * sn if sn > 0 else 1 - 0.20 * sn                    # öne: ense çizgisi yükselir (ense açılır)
        Qt = np.array(G.w(0, Ht)); Qs = np.array(G.w(0, Ht - 16))
        out['kulak'] = don(B0, Hm(B0), g_rot + phi, 1.0, g_sy * ks)
        # sakal + çene köşesi kulak altından asılı: öne eğilince çene göğse gider -> içe ve yukarı çekilir (kısalır, daralır)
        Qk = np.array(G.w(0, Ht - 44))
        out['sakal'] = don(Qk, Hm(Qk) + R(g_rot + phi) @ np.array([0.0, -2.0 * sp * s]), g_rot + phi, 1 - 0.16 * sp, g_sy * ks * (1 - 0.45 * sp))
        # takke ölçeklenmez (kubbe silüeti sabit); rim yükselişi ön-boyanmış biçimler arasında geçişle (TAKKE_BAS)
        tk = don(Qt, Hm(Qt), g_rot + phi, 1.0, g_sy * ks)
        b = float(p.get('bas', 0.0))
        bs = sorted(TAKKE_BAS)
        b = min(bs[-1], max(bs[0], b))
        i = max(0, min(len(bs) - 2, int(np.searchsorted(bs, b, side='right')) - 1))
        w = (b - bs[i]) / (bs[i + 1] - bs[i])
        for bb in bs:
            if bb == bs[i + 1]: al = 1.0                     # yüksek rim'li biçim (altta, tam)
            elif bb == bs[i]: al = 1.0 - w                    # alçak rim'li biçim (üstte, saydamlaşarak çekilir)
            else: al = 0.0
            out[f'takke@{bb:g}'] = dict(tk, alpha=al)
        out['takke'] = out['takke@0']
        out['sac'] = don(Qs, Hm(Qs), g_rot + phi, 1.0, g_sy * ks * sy_s)
        out['yaka'] = don(Pg, Pg + kok + np.array([0.0, -6.0 * s * min(1.1, eg)]), g_rot, 1.0, g_sy)      # eğilen sırtın kamburu: yaka hafif yükselir
        out['ense'] = don(B0, Tg(B0), g_rot + 0.5 * phi, 1.0, g_sy)
        if not ayakta:
            if self.kol_ayri:
                a = max(-5.0, min(5.0, p.get('kol_sag', 0.0)))
                Pk = np.array(G.w(*A['omuz']))
                out['kol_sag'] = don(Pk, Tg(Pk), g_rot - yon * a, 1.0, g_sy)
            return out
        # ---- etek şeritleri: belden zincir; gövde çökmesi/nefes eteği ölçeklemez
        e0, e1, e2 = ETEK_SINIR
        tek = p.get('etek', None)
        a1 = p.get('etek', 0.0) if 'etek_orta' in p or 'etek_uc' in p else (0.5 * tek if tek is not None else 0.0)
        a2 = p.get('etek_orta', 0.3 * tek if (tek is not None and 'etek_orta' not in p) else 0.0)
        a3 = p.get('etek_uc', 0.2 * tek if (tek is not None and 'etek_uc' not in p) else 0.0)
        P0 = np.array(G.w(0, e0)); P1 = Tg(P0) - np.array([0.0, (g_sy - 1) * 0.0])
        r1 = g_rot + yon * a1
        out['etek'] = don(P0, P1, r1, p.get('etek_sx', 1.0), 1.0); M1 = M(P0, P1, r1, p.get('etek_sx', 1.0), 1.0)
        Q0 = np.array(G.w(0, e1)); r2 = r1 + yon * a2
        out['etek_orta'] = don(Q0, M1(Q0), r2, p.get('etek_orta_sx', 1.0), 1.0); M2 = M(Q0, M1(Q0), r2, p.get('etek_orta_sx', 1.0), 1.0)
        S0 = np.array(G.w(0, e2)); r3 = r2 + yon * a3
        out['etek_uc'] = don(S0, M2(S0), r3, p.get('etek_uc_sx', 1.0), 1.0)
        # ---- sağ kol: omuz (boyun dibinden kalkar) -> üst kol (omuz başı merkezli bilye) -> ön kol -> el
        a_u, a_a, a_e = self._kol_sinir(p.get('kol_ust', 0.0), p.get('kol_alt', 0.0), p.get('el', 0.0),
                                         float(p.get('kol_ust_k', 1.0)), float(p.get('kol_alt_k', 1.0)), float(p.get('el_k', 1.0)))
        Po = np.array(G.w(16, yv - 6))
        rot_o = g_rot - yon * OMUZ_ORAN * max(0.0, a_u)
        Mo = M(Po, Tg(Po), rot_o, 1.0, g_sy)
        out['omuz'] = don(Po, Tg(Po), rot_o, 1.0, g_sy)
        J = np.array(G.w(*A['omuz_j'])); E = np.array(G.w(*A['dirsek'])); Wr = np.array(G.w(*A['bilek']))
        t_u = g_rot - yon * a_u; k_u = float(p.get('kol_ust_k', 1.0))
        Mu = M(J, Mo(J), t_u, 1.0, k_u); out['kol_ust'] = don(J, Mo(J), t_u, 1.0, k_u)
        t_a = t_u - yon * a_a; k_a = float(p.get('kol_alt_k', 1.0))
        Ma = M(E, Mu(E), t_a, 1.0, k_a); out['kol_alt'] = don(E, Mu(E), t_a, 1.0, k_a)
        t_e = t_a - yon * a_e; k_e = float(p.get('el_k', 1.0))
        out['el'] = don(Wr, Ma(Wr), t_e, 1.0, k_e)
        return out

    def _kol_uc(self, a_u, a_a, a_e, k_u=1.0, k_a=1.0, k_e=1.0):
        """Sağ kol zinciri figür koordinatında (u dışa, v yukarı; _fk ile aynı dönüşümler, gövde dönüşü/nefes hariç):
        döndürür (omuz eklemi J', parmak ucu)."""
        A = self.A
        def Rf(a):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, -s_], [s_, c]])
        J = np.array(A['omuz_j'], float); E = np.array(A['dirsek'], float); W = np.array(A['bilek'], float)
        T = W + np.array([0.0, 2.0 + float(EL_Q[:, 1].min())])       # el konturunun ucu
        Po = np.array([16.0, A['yaka_v'] - 6.0])
        Jp = Rf(OMUZ_ORAN * max(0.0, a_u)) @ (J - Po) + Po
        Ep = Jp + Rf(a_u) @ (np.array([1.0, k_u]) * (E - J))
        Wp = Ep + Rf(a_u + a_a) @ (np.array([1.0, k_a]) * (W - E))
        Tp = Wp + Rf(a_u + a_a + a_e) @ (np.array([1.0, k_e]) * (T - W))
        return Jp, Tp

    def _kol_asim(self, a_u, a_a, a_e, k_u, k_a, k_e):
        """Sınır aşımı (>0 ise aşılmış): doğrultu - 14° ve parmak ucu - (Ht-58), derece/px."""
        Jp, Tp = self._kol_uc(a_u, a_a, a_e, k_u, k_a, k_e)
        v = Tp - Jp
        psi = math.degrees(math.atan2(v[1], v[0]))
        if psi <= -90.0: return -1.0                                   # uç aşağıda/içeride: sarkık kol bölgesi
        return max(psi - UZANMA_EN_YUKARI, Tp[1] - (self.A['Ht'] - 58.0))

    def _kol_sinir(self, a_u, a_a, a_e, k_u=1.0, k_a=1.0, k_e=1.0):
        """Edep ve okunuş sınırı (her pozda): omuzdan parmak ucuna doğrultu yataydan en çok UZANMA_EN_YUKARI (14°)
        yukarı ve parmak ucu ense saç çizgisinin (Ht-58) altında. Aşılırsa bütün kol zinciri omuzdan aşağı döndürülür
        (kol_ust kısılır; kol_alt ve el göreli açıları korunur). Gerçek zincirle ikiye bölmeyle tam ve sürekli çözülür."""
        if self._kol_asim(a_u, a_a, a_e, k_u, k_a, k_e) <= 0.0:
            return a_u, a_a, a_e
        lo, hi = a_u - 180.0, a_u
        for _ in range(48):                                            # sınırın tam üstündeki kol_ust
            mid = 0.5 * (lo + hi)
            if self._kol_asim(mid, a_a, a_e, k_u, k_a, k_e) > 0.0: hi = mid
            else: lo = mid
        return lo, a_a, a_e

    def katmanlar(self, poz=None):
        if poz is None: poz = {}
        bellek = {}
        def durum(t):
            if t in bellek: return bellek[t]
            p = poz(t) if callable(poz) else poz
            st = self._fk(p or {})
            bellek.clear(); bellek[t] = st
            return st
        L = []
        yenile = self.secenek.get('yenile', False)
        adlar = [q.ad for q in self.parcalar]
        govde_kaynak = ('yaka', 'etek', 'etek_orta', 'etek_uc', 'omuz', 'omuz_sol')
        for i, pr in enumerate(self.parcalar):
            ad = self.ad(pr.ad)
            imza = self._imza(pr.ad)
            yol = os.path.join(CACHE, ad + '.sig')
            eski = open(yol).read() if os.path.exists(yol) else ''
            yen = yenile or (eski != imza) or not os.path.exists(os.path.join(CACHE, ad + '.png'))
            if pr.rol in ('sabit',):
                an = None
            else:
                an = (lambda t, k=pr.rol: durum(t)[k])
            if pr.ad in govde_kaynak: seed = self.seed0 + 3 * adlar.index('govde')
            elif pr.ad == 'kol_alt': seed = self.seed0 + 3 * adlar.index('kol_ust')
            elif pr.ad.startswith('takke'): seed = self.seed0 + 3 * adlar.index('takke')   # biçimler aynı doku/darbe
            else: seed = self.seed0 + 3 * i
            olc = self.olcek * pr.olc
            k = katman(ad, pr.fn, pr.kutu, olc, seed=seed, doku=0 if pr.ad == 'golge' else 0.035, par=self.par, anim=an, yenile=yen)
            if yen: open(yol, 'w').write(imza)
            L.append(k)
        return L


def figur(onek, gorunum, x, y, s=1.0, yas='ihtiyar', yon=1, par=1.0, olcek=2.4, **secenek):
    return Figur(onek, gorunum, x, y, s=s, yas=yas, yon=yon, par=par, olcek=olcek, **secenek)


# ============================================================================ test sayfaları
def _sheet():
    import time
    from motor import Plan, Kamera, FW, FH, ease_io
    t0 = time.time()
    W = os.path.dirname(os.path.abspath(__file__))
    CZ = os.path.join(W, 'cizimler')
    os.makedirs(CZ, exist_ok=True)

    def zemin(tv):
        n = vnoise(tv.H, tv.W, 120 * tv.olcek, 3, 2)
        model = hexrgb('#9C7444') * (0.94 + 0.1 * n)[..., None]
        tv.boya(np.ones((tv.H, tv.W), np.float32), model, aci=-0.03, boylar=((16, 90, 1.0), (9, 50, 0.8)), jit=0.016, aci_jit=0.05, yay=0.06, kenar_sirt=0, seed=4)
    Z = katman('fa_test_zemin', zemin, (-300, -200, 1400, 1400), 1.0, seed=4, par=1.0)

    def kirp(img, w, h, cx=None, cy=None):
        cx = FW // 2 if cx is None else int(cx); cy = FH // 2 if cy is None else int(cy)
        return img[cy - h // 2: cy - h // 2 + h, cx - w // 2: cx - w // 2 + w]
    def render(L, cam, t=0.0):
        p = Plan('sheet', 0, 1, [Z] + L, Kamera(lambda tt: cam), arka=(0.5, 0.4, 0.3))
        return np.clip(p.ciz(t) * 255, 0, 255).astype(np.uint8)
    def yaz(c, tx):
        c = c.copy(); cv2.putText(c, tx, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA); return c
    def kaydet(ad, img):
        cv2.imwrite(os.path.join(CZ, ad), cv2.cvtColor(img, cv2.COLOR_RGB2BGR)); print(ad, img.shape, round(time.time() - t0, 1), 's')

    FX, FY = 540.0, 900.0
    hw, hh = 340, 560
    figs = {}
    for yas in ('ihtiyar', 'genc'):
        figs[(yas, 'o')] = figur(f"fa_{yas[0]}o", "arka_oturan", FX, FY, 1.0, yas=yas, kol_sag=(yas == "ihtiyar"))
        figs[(yas, 'a')] = figur(f'fa_{yas[0]}a', 'arka_ayakta', FX, FY + 230, 1.0, yas=yas)
    # ---- 1) ana sheet
    satirlar = []
    for key, baslik, pozlar, tip in [
            (('ihtiyar', 'o'), 'ihtiyar oturan', [('bas dik', dict(nefes=0.5)), ('bas egik 30', dict(nefes=0.5, bas=30)), ('yana 9 kol 5', dict(nefes=1.0, bas=8, bas_yan=9, kol_sag=5))], 'oturan'),
            (('genc', 'o'), 'genc oturan', [('bas dik', dict(nefes=0.5)), ('bas egik 30', dict(nefes=0.5, bas=30)), ('yana 9', dict(nefes=1.0, bas=8, bas_yan=9))], 'oturan'),
            (('ihtiyar', 'a'), 'ihtiyar ayakta', [('kol 0', dict(nefes=0.5)), ('kol yarim', dict(nefes=0.5, bas=-4, **uzanma(0.5))), ('kol tam', dict(nefes=0.5, bas=-6, **uzanma(1.0)))], 'ayakta'),
            (('genc', 'a'), 'genc ayakta', [('kol 0', dict(nefes=0.5)), ('kol yarim', dict(nefes=0.5, bas=-4, **uzanma(0.5))), ('kol tam', dict(nefes=0.5, bas=-6, **uzanma(1.0)))], 'ayakta')]:
        fig = figs[key]
        satir = []
        for (pad, pz) in pozlar:
            L = fig.katmanlar(pz)
            cx, cy = fig.G.w(-6 if tip == 'oturan' else 22, 105 if tip == 'oturan' else 235)
            c1 = kirp(render(L, (cx, cy, 1.0)), hw, hh)
            zc = fig.G.w(14 if tip == 'oturan' else 62, fig.A['Ht'] - (80 if tip == 'oturan' else 76))
            c2 = kirp(render(L, (zc[0], zc[1], 2.2)), hw, hh)
            satir += [yaz(c1, f'{baslik} | {pad} | z1'), yaz(c2, f'{baslik} | {pad} | z2.2')]
        satirlar.append(np.hstack(satir))
        print(baslik, round(time.time() - t0, 1), 's')
    ust = np.vstack(satirlar)

    # ---- 2) baş eğme dizisi (z3.2): genç ve ihtiyar
    bas_sat = []
    for yas in ('genc', 'ihtiyar'):
        fo = figs[(yas, 'o')]
        hucre = []
        for b, by in ((-15, 0), (0, 0), (15, 0), (30, 0), (40, 0), (0, -12)):
            L = fo.katmanlar(dict(nefes=0.5, bas=b, bas_yan=by))
            c = fo.G.w(0, fo.A['Ht'] - 44)
            hucre.append(yaz(kirp(render(L, (c[0], c[1], 3.2)), 420, 520), f'{yas} bas{b} yan{by}'))
        bas_sat.append(np.hstack(hucre))
    kaydet('figur_arka_bas.png', np.vstack(bas_sat))

    # ---- 3) uzanma dizisi: tam boy + omuz üstü (z2.2)
    fa = figs[('ihtiyar', 'a')]
    hedef = fa.G.w(300, 520)                       # karşı kıyıdaki ağaç (sağ önde, uzakta)
    tam, yak = [], []
    for u in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        pz = dict(nefes=0.5, bas=-4 * u, **fa.uzanma(u, hedef_xy=hedef, ufuk_y=fa.G.w(0, 430)[1]))
        L = fa.katmanlar(pz)
        c = fa.G.w(30, 250)
        tam.append(yaz(kirp(render(L, (c[0], c[1], 1.0)), 420, 620), f'uzanma {u:.1f}'))
        c = fa.G.w(52, 370)
        yak.append(yaz(kirp(render(L, (c[0], c[1], 2.2)), 420, 520), f'uzanma {u:.1f} z2.2'))
    kaydet('figur_arka_uzanma.png', np.vstack([np.hstack(tam), np.hstack(yak)]))

    # ---- 4) asa eli ve ayaklar (yakın)
    L = fa.katmanlar(dict(nefes=0.5))
    c = fa.G.w(-90, 240)
    a1 = yaz(kirp(render(L, (c[0], c[1], 2.4)), 500, 600), 'asa eli z2.4')
    c = fa.G.w(0, 30)
    a2 = yaz(kirp(render(L, (c[0], c[1], 2.4)), 600, 400), 'ayak z2.4')
    fg = figs[('genc', 'a')]
    Lg = fg.katmanlar(dict(nefes=0.5))
    c = fg.G.w(70, 220)
    a3 = yaz(kirp(render(Lg, (c[0], c[1], 2.4)), 500, 600), 'genc el z2.4')
    h = max(a1.shape[0], a2.shape[0], a3.shape[0])
    pad = lambda im: np.vstack([im, np.full((h - im.shape[0], im.shape[1], 3), 30, np.uint8)])
    kaydet('figur_arka_asa_ayak.png', np.hstack([pad(a1), pad(a2), pad(a3)]))

    # ---- 5) etek dalgası (z1.6, beş an)
    et = []
    for t in (0.0, 0.35, 0.7, 1.05, 1.4):
        L = fa.katmanlar(dict(nefes=0.5, **etek_dalga(t, 1.0)))
        c = fa.G.w(0, 130)
        et.append(yaz(kirp(render(L, (c[0], c[1], 1.6)), 360, 460), f'etek t={t:.2f}'))
    kaydet('figur_arka_etek.png', np.hstack(et))

    # ---- 6) uygulama örnekleri (plan dosyaları değişmez; p01b dünyası bellekte düzenlenir)
    import importlib
    from boya import bezier as _bz, renk_rampa as _rr
    from ogeler import cimen_kumesi, cicek_beneği
    p01b = importlib.import_module('planlar.p01b')
    ESKI = ('d_kaya1', 'd_ihtiyar_govde_a', 'd_ihtiyar_bas_a')
    def dunya(cikar=(), parcaciksiz=False):
        p = p01b.plan()
        p.katmanlar = [k for k in p.katmanlar
                       if not (isinstance(k, tuple) and parcaciksiz) and getattr(k, 'ad', None) not in ESKI + tuple(cikar)
                       and not any(str(getattr(k, 'ad', '')).startswith(c) for c in cikar)]
        return p
    def ekle_once(p, once_ad, L):
        i = [j for j, k in enumerate(p.katmanlar) if getattr(k, 'ad', None) == once_ad]
        i = i[0] if i else len(p.katmanlar)
        p.katmanlar = p.katmanlar[:i] + L + p.katmanlar[i:]
    def kare(p, t, cam):
        p.kamera = Kamera(lambda tt: cam)
        return np.clip(p.ciz(t) * 255, 0, 255).astype(np.uint8)
    # (a) p01b'nin son karesi: oturan ihtiyar (eski figür ve kaya yerine bu kütüphane)
    p = dunya()
    fx, fs = 400.0, 1.12
    fy = 1036.0 - 62.0 * fs
    ornek = figur('fa_p01', 'arka_oturan', fx, fy, fs, yas='ihtiyar', kaya_en=280.0 / fs)
    poz_ornek = lambda t: dict(nefes=nefes(t), bas=26 * (1 - ease_io((t - 8.9) / 0.75)))
    ekle_once(p, 'd_sonbahar_agac', ornek.katmanlar(poz_ornek))
    tamk = np.clip(p.ciz(9.8) * 255, 0, 255).astype(np.uint8)
    kaydet('figur_arka_p01_ornek.png', tamk)
    f2 = kare(p, 9.8, (fx + 6, fy - 112 * fs, 2.2))
    f3 = kare(p, 8.6, (fx + 6, fy - 112 * fs, 2.2))
    # (b) SONBAHAR zemini: beri kıyıda ayakta, asalı ihtiyar sağ kolunu karşı kıyıdaki gençlik ağacına uzatır (p05 kurgusu)
    p = dunya(cikar=('d_kuru_ot',))
    ia = figur('fa_o5', 'arka_ayakta', 330.0, 1046.0, 1.06, yas='ihtiyar')
    agac = (585.0, 470.0)
    poz_a = lambda t: dict(nefes=nefes(t), bas=-5, **etek_dalga(t, 0.6), **ia.uzanma(1.0, hedef_xy=agac, ufuk_y=668.0))
    ekle_once(p, 'd_sonbahar_agac', ia.katmanlar(poz_a))
    kaydet('figur_arka_ornek_sonbahar.png', kare(p, 9.8, (500.0, 650.0, 1.6)))
    # (c) BAHAR çayırı: genç, çiçekli çayırda (beri kıyı bahar çayırı olarak boyandı) aynı kayada oturur, başı hafif eğik
    def cayir(tv):
        xx, yy = tv.XY()
        ust = _bz(np.array([(-300, 896), (60, 884), (380, 874), (700, 880), (1000, 872), (1400, 884)]), 60)
        poly = np.vstack([ust, [(1400, 2300), (-300, 2300)]])
        t = np.clip((yy - 875) / 1100, 0, 1)
        model = _rr(t, ['#9CCB6E', '#7DB75C', '#62A052', '#4F8C4B', '#3C775A'], [0, 0.12, 0.32, 0.62, 1.0])
        n = vnoise(tv.H, tv.W, 160 * tv.olcek, 5, 2)
        model = model * (0.95 + 0.1 * n)[..., None]
        lip = np.exp(-((yy - (np.interp(xx, ust[:, 0], ust[:, 1]) + 6)) / 7) ** 2)
        model = model * (1 - 0.35 * lip)[..., None]
        m = tv.maske_poly(poly, titreme=0.8)
        tv.boya(m, model, aci=-0.03, boylar=((16, 110, 1.0), (9, 60, 0.85)), jit=0.016, aci_jit=0.05, yay=0.06, seed=12)
        bant = (yy > 1060) & (yy < 1360)                       # mana bandı sakin: çiçek yok
        cicek_beneği(tv, m * (yy > 900) * (~bant) * (yy < 1900), ['#FFF6EE', '#F7D3DD', '#F6E7A6'], yog=0.18, seed=72, boy=3.2)
        rng = np.random.default_rng(14)
        for i in range(10):
            x = rng.uniform(-200, 1250); y = rng.uniform(1420, 1800)
            cimen_kumesi(tv, x, y, rng.uniform(50, 110), rng.uniform(40, 80), ['#5E9A4E', '#4C8744', '#78AF5E', '#3F7442'],
                         n=int(rng.integers(14, 26)), seed=800 + i, egim=rng.normal(0, 0.2))
    p = dunya(cikar=('d_beri_kiyi', 'd_zemin_ayrinti', 'd_kuru_ot', 'd_sonbahar_agac'), parcaciksiz=True)
    p.katmanlar.append(katman('fa_ornek_cayir', cayir, (-300, 860, 1400, 2300), 1.25, seed=12, par=1.0))
    go = figur('fa_b1', 'arka_oturan', fx, fy, fs, yas='genc', kaya_en=280.0 / fs)
    p.katmanlar.extend(go.katmanlar(lambda t: dict(nefes=nefes(t), bas=10)))
    kaydet('figur_arka_ornek_bahar.png', kare(p, 9.8, (540.0, 960.0, 1.22)))
    alt_h = 2 * hh
    kucuk = lambda im: cv2.resize(im, (int(alt_h * FW / FH), alt_h), interpolation=cv2.INTER_AREA)
    ka, kb, kc = kucuk(tamk), kucuk(f2), kucuk(f3)
    for c, tx in ((ka, 'p01b t=9.80 uygulama'), (kb, 'p01b t=9.80 z2.2 (bas kalkmis)'), (kc, 'p01b t=8.60 z2.2 (bas egik)')):
        cv2.putText(c, tx, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    alt = np.hstack([ka, kb, kc])
    if alt.shape[1] < ust.shape[1]:
        alt = np.hstack([alt, np.full((alt.shape[0], ust.shape[1] - alt.shape[1], 3), 36, np.uint8)])
    sheet = np.vstack([ust, alt[:, :ust.shape[1]]])
    kaydet('figur_arka_sheet.png', sheet)

if __name__ == '__main__':
    if '--sheet' in sys.argv:
        _sheet()
