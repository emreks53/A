# figur_yan.py — YANDAN (profil) görünen erkek figür kütüphanesi (Stil 209, guaj).
#
# API (figur_arka.py ile aynı biçim):
#   figur(onek, gorunum, x, y, s=1.0, yas='ihtiyar'|'genc', yon=1, par=1.0, olcek=2.4, **secenek) -> Figur
#   Figur.katmanlar(poz) -> [Katman, ...]  (çizim sırasıyla; poz: t -> dict ya da sabit dict ya da None)
#   Figur.pivot(parca) -> (x, y) dünya pivotu ; Figur.pivotlar {parca: (x, y)} ; Figur.kutu (x0, y0, x1, y1) dünya ;
#   Figur.A (tasarım geometrisi, yerel) ; Figur.POZ (hazır pozlar) ; Figur.anahtar(t, anahtarlar) ; Figur.gecis(a, b, u) ;
#   Figur.yuruyus(t, hiz) ; Figur.ad(parca) -> katman adı ; Figur.durum(poz) -> {parça: anim} ;
#   Figur.bas_poligon(poz) -> [yüz, sakal, takke] yerel hatlar ; Figur.el_yuz_mesafe(poz) -> elin baş/sakala uzaklığı (px) ;
#   Figur.bas_sinir() -> (min, max) baş eklemi.
#   poz anahtarları: eklem adı -> açı (derece), kok=(dx,dy) dünya, bob (gövde dikey, px*s), nefes 0..1,
#     sepet (dünyaya göre mutlak açı), tohum (0..1 görünürlük), goz (0 açık .. 1 kapalı; verilmezse secenek goz),
#     yürüyüşte adim/adim_boy/genlik (yuruyus() üretir).
#   AÇI İŞARETİ: figür sağa bakarken (yon=1) ekranda SAAT YÖNÜ pozitiftir (baş +: öne eğilir, -: kalkar;
#     sarkan kol +: geriye, -: öne). yon=-1'de açılar kendiliğinden aynalanır; poz sözlükleri iki yönde aynıdır.
#   EKLEM SINIRLARI (durum() içinde kırpılır): bas -30..+35 (ihtiyar: oturan/diz -30..+22, ayakta -20..+22; dolgun sakal
#     başla döndüğü için derin eğilişte omza yatmasın, kalkışta öne çıkmasın; Figur.bas_sinir()), govde -15..+35,
#     omuz: üst kolun gövdeye göre açısı 20..135° (0 = öne yatay, 90 = aşağı; dimdik kalkan ya da arkaya savrulan kol yok),
#     dirsek: büküm -158..+2° (kol_alt <= 2 - tasarım bükümü), el: bileğin ön kola göre mutlak bükümü -70..+80,
#     kol_uzak -45..+45. KORUMA: el yüze değmiyorsa (Figur.el_yuz_mesafe >= 24 px) yataydan yukarı bakamaz (yukarıyı
#     gösteren el yok); yüze yaklaştıkça serbest kalır (el_ust_sinir: 24 px'te 0°, 13 px'te 45°, 2 px'te 90°).
#   Görünümler ve kök noktası (x, y):
#     'yan_oturan'  : (x,y) oturak noktası (kayanın üst yüzü, kalçanın altı). Zemin y + kaya_boy*s.
#                     secenek kaya=True, kaya_boy=62 (oturak yüksekliği = figur_arka kaya_boy), kaya_en=200 (yandan
#                     görülen derinlik). Kaya figur_arka'daki faset tasarımla çizilir; uyluk/baldır/ayak yeri kaya_boy'a uyar.
#     'yan_yuruyen' : (x,y) zemin, kalçanın altı. YALNIZ GENÇ (ihtiyar asasız yürümez: ValueError).
#                     poz=lambda t: yuruyus(t, hiz_px_s, ...).
#     'yan_diz'     : (x,y) zemin, kalçanın altı (topuklar üstünde oturuş). secenek tohum=True.
#     'yan_ayakta'  : (x,y) zemin, kalçanın altı. Genç: sepet=True (varsayılan), sepet_dolu=False.
#                     İhtiyar: kambur, omuzlar düşük, asa=True (varsayılan; asa ile sepet birlikte olmaz). Asa YAKIN eldedir.
#                     AYAKTA İHTİYAR YANDAN yon=-1 İLE KULLANILIR (asa sol elde, figur_arka ile aynı el): yon=+1'de yakın el
#                     sağ eldir; arka görünümle art arda kesilirse asa el değiştirir.
#   Ortak secenek: golge=True, goz='acik'|'kapali', yenile=False (bu figürün katmanlarını imza tutsa da yeniden boya).
#   Parçalar (çizim sırası) ve eklem pivotları (eklem adı = parça adı):
#     yan_oturan : golge, kaya, kol_uzak(omuz), bacaklar(sabit), govde(kalça), bas(boyun), goz_acik, goz_kapali,
#                  kol_ust(omuz), el(bilek), el_dik, kol_alt(dirsek), kol_alt_dik, dirsek_kivrim
#     yan_diz    : golge, kol_uzak, bacaklar, govde, bas, goz_*, kol_ust, el, tohum(ele bağlı), kol_alt, dirsek_kivrim
#     yan_ayakta : golge, kol_uzak, bacaklar, govde, bas, goz_*, kol_ust, [genç sepetli: kol_golge], sepet(ele bağlı,
#                  dünyaya göre sarkar) | asa(ucu yerde sabit, tepesi eli izler), el, kol_alt, dirsek_kivrim
#     yan_yuruyen: golge, kol_uzak, ayak_uzak, etek_uzak, diz_uzak, ayak_yakin, etek_yakin, diz_yakin, kivrim_on,
#                  kivrim_arka, govde, bas, goz_*, kol_ust, el, kol_alt, dirsek_kivrim
#     el_dik / kol_alt_dik (oturan): el ve ön kolun YÜZ POZU geometrisinde boyanmış eşleri (ışık o yönde de sağ üstten);
#       durum() ön kolun dünya açısına göre (-10°..-40°) asıl katmanın üstüne karıştırır, tam örtünce asıl el gizlenir.
#       El yüze dönerken (avuç yüze döner) yandan kısalır ve daralır (ELDON): yatay geçişte uzun, avucu yukarı el görünmez.
#     kol_golge (genç, sepetli): kaldır pozunda ön kolun cübbeye/üst kola düşen yumuşak gölgesi (sola-aşağı 10 px);
#       gövdeye bağlı, kol o poza yaklaştıkça görünür. dirsek_kivrim: dirsek büküldükçe (-30..-80°) içte toplanan yen.
#     (el yenin altında çizilir: yen ağzı bileği örter; kol_uzak gövdenin ardında; oturuşta ve diz çökmede eli dizde
#      kalacak biçimde gövde açısını kendiliğinden dengeler. diz_*: adımda dizin eteği itmesi; kivrim_*: adım evresiyle
#      gelip giden kumaş kıvrımları.)
#   Hazır pozlar: Figur.POZ  (oturan: dizde (tasarım), egik, bas_kalk, dirsek (ara), [genç: yaklas (ara)], yuzde |
#     diz: dinlen, uzan, uzan_birak, egik | ayakta genç: tut, kaldir, bak | ayakta ihtiyar: dur, bak, egik | yuruyen: dur).
#   GEÇİŞ: hazır pozlar ters kinematikle (IK) kurulur. İki poz arasında eklem açılarını doğrusal karıştırmak kolu boşluğa
#     uzatır; bunun yerine poz_gecis(F, a, b, u) / F.gecis(a, b, u) kolun DÜNYA açılarını (üst kol, ön kol) ve elin dünya
#     açısını MONOTON kübikle (aşmasız, geri dönmez) karıştırır: uzuv boyları kesin, omuz/dirsek/bilek sınır içinde.
#     Anahtar zamanları hareketin büyüklüğüyle (el dönüşü ağırlıklı, EL_AG) dağılır; geçiş 1–1,5 sn verilmeli (1,2 sn'de
#     el kare başına en çok ~11° döner, dönüş sürenin %36–44'üne yayılır). Gevşek el ön kolun izin verdiği kadar sarkar
#     (SARK) ve yüze değmeden yataydan yukarı dönmez (el_ust_sinir). yuzde'ye giden yol ara pozlardan geçer: 'dirsek'
#     (ön kol -51° kalkık, el sarkık; bilek sarkık elin yüze en çok yaklaştığı yerde, ihtiyarda el sakalın ucuna değer),
#     gençte ayrıca 'yaklas' (bilek çenenin ~8 px önünde; YAKLAS). El ancak orada, avucunu yüze çevirerek yukarı döner
#     (ihtiyarda dönüş boyunca sakala değer). Ters yön (yuzde -> dizde / bas_kalk) aynı yolun zamanda tersidir.
#     SINIR (dürüst not): bilek en çok 80° büküldüğü için ön kol dikleşince sarkık el yataydan aşağı bakamaz; gençte
#     sarkık elin her konumu yüzden >= 18 px uzakta kalır. Bu yüzden elin yüze dönüşünde ~10–13 karelik bir aralıkta
#     parmak ucu yüz hattının dışındayken el +25°'den yukarı bakar (ihtiyarda bu karelerin hepsinde el sakala değer;
#     gençte el o sırada yandan kısalmış, bükülü görünür). --gecis testi bu kareleri ayrıca yazar.
#     anahtar(t, [(t0, poz0), ...]) hazır pozlardaki figür bağını ('_F') görünce bunu kendiliğinden kullanır (ya da
#     anahtar(..., F=F) / F.anahtar(t, ...)).
#   ASA (yan_ayakta ihtiyar): el yumruk biçimindedir (Figur.A['kol']['bicim'] == 'yumruk'): asa yumruğun ortasından
#     geçer, başparmak üstte, parmaklar asanın önüne sarılı; topuz yumruğun üstünden çıkar. Uzak kol yanda sarkar, eli
#     gövdenin ardında kalır.
#   Yardımcılar: nefes(t, per=3.8) -> 0..1 ; yuruyus(t, hiz_px_s, t0=0, t_dur=None, periyot=1.1, yon=1).
#   Katman adı: f"{onek}_{gorunum}_{yas}_{parca}". Önbellek imzası kod özeti + konum/ölçek/yön/seçenekleri tutar;
#   biri değişince katman kendiliğinden yeniden boyanır. Her figür örneğine ayrı önek ver.
# Test: python3 figur_yan.py --sheet [--yenile]  ->  cizimler/figur_yan_sheet.png ; python3 figur_yan.py --kayma ;
#       python3 figur_yan.py --gecis (oturan geçişlerinde el: hız, tekdüzelik, yayılım, koruma, uç ölçütü; eklem sınırları)
import os, sys, math, json, copy
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boya import Tuval, hexrgb, mix, smooth, vnoise, kapali_bezier, bezier, renk_rampa
from ogeler import ISIK
from motor import Katman, ease, ease_io, ease_out, lerp
import katmanlar as KM

import hashlib
SURUM = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:10]   # kod değişince önbellek tazelenir
YENILE = False          # --yenile: önbellek imzası tutsa da yeniden boya

# ============================================================================ renkler
def _c(h): return hexrgb(h)
RENK = dict(
    ten=_c('#D9A982'), ten_k=_c('#B7835F'), ten_i=_c('#E6BD97'), ten_kk=_c('#9A6A4C'), yanak=_c('#D38D72'),
    takke=_c('#F4EEDF'), takke_k=_c('#C9C2B3'), takke_i=_c('#FBF8F0'), takke_kk=_c('#ABA497'),
    cubbe=_c('#6F6150'), cubbe_i=_c('#7E6F5B'), cubbe_k=_c('#4B4136'), cubbe_kk=_c('#3C342C'), cubbe_v=_c('#8B7C66'),
    ayakkabi=_c('#2A211C'), ayakkabi_i=_c('#4C3D32'), ayakkabi_k=_c('#1B1512'), taban=_c('#76614D'), taban_i=_c('#9A846B'),
    goz=_c('#2B211C'),
    sepet_k=_c('#7E5E36'), sepet=_c('#B48A51'), sepet_i=_c('#D6B271'), sepet_v=_c('#EBD39C'), sepet_ic=_c('#4A3520'),
    # figur_arka ile aynı kaya ve asa renkleri (iki görünüm arasında aynı kaya, aynı asa)
    kaya=_c('#756F65'), kaya_i=_c('#8C8579'), kaya_ii=_c('#A19A8C'), kaya_k=_c('#5A554D'), kaya_kk=_c('#423E38'),
    asa=_c('#8C6844'), asa_k=_c('#5A3F28'), asa_i=_c('#B08B5F'),
)
SAC = dict(ihtiyar=(_c('#77736D'), _c('#8E8A84'), _c('#CFCBC3'), _c('#E9E6E0')),
           genc=(_c('#241B17'), _c('#30251F'), _c('#3B2E28'), _c('#7A6352')))
_ISIK2 = np.array(ISIK[:2], float) / np.linalg.norm(ISIK[:2])      # dünyada ışığın düzlemdeki yönü (sağ üst)

# ============================================================================ küçük geometri
def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def _R(a):
    r = math.radians(a); c, s = math.cos(r), math.sin(r)
    return np.array([[c, -s], [s, c]])

def _dondur(pts, a, c=(0, 0)):
    pts = np.asarray(pts, np.float64); c = np.asarray(c, np.float64)
    return (pts - c) @ _R(a).T + c

def _aci(v): return math.degrees(math.atan2(v[1], v[0]))

def _yon(a): return np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])

def _norm(a): return (a + 180.0) % 360.0 - 180.0

def _kapsul(p0, p1, r0, r1, n=16):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; d /= np.linalg.norm(d); nr = np.array([-d[1], d[0]])
    pts = [p0 + r0 * (math.cos(t) * d + math.sin(t) * nr) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, n)]
    pts += [p1 + r1 * (math.cos(t) * d + math.sin(t) * nr) for t in np.linspace(-math.pi / 2, math.pi / 2, n)]
    return np.array(pts)

def _ik(S, W, L1, L2):
    """İki uzuvlu ters kinematik; dirsek anatomik (bükülme: önkol üst kola göre saat yönü tersine)."""
    S, W = np.array(S, float), np.array(W, float)
    d = W - S; D0 = np.linalg.norm(d); u = d / D0
    D = min(max(D0, abs(L1 - L2) * 1.001 + 1e-3), (L1 + L2) * 0.999)
    a = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(0.0, L1 * L1 - a * a))
    nr = np.array([-u[1], u[0]]); W2 = S + u * D
    best = None
    for sg in (1, -1):
        E = S + u * a + sg * h * nr
        bend = _norm(_aci(W2 - E) - _aci(E - S))
        if bend <= 0: best = (E, W2)
    return best if best else (S + u * a, W2)

def _bukum(pts, K, boy, teta, kambur):
    """Gövdenin bükülmesi: her nokta kalça etrafında yüksekliğine göre döner (kambur sırt)."""
    out = []
    for p in np.asarray(pts, float):
        u = (K[1] - p[1]) / boy
        phi = teta * _ss(0.02, 0.42, u) + kambur * 14.0 * _ss(0.45, 1.0, u)
        out.append(_dondur(p, phi, K))
    return np.array(out)

def _bukum_aci(y, K, boy, teta, kambur):
    u = (K[1] - y) / boy
    return teta * _ss(0.02, 0.42, u) + kambur * 14.0 * _ss(0.45, 1.0, u)

def _egri_nokta(pts, u):
    """Noktalardan geçen düzgün eğride yay uzunluğuna göre u (0..1) noktası."""
    pts = np.asarray(pts, float)
    if len(pts) == 2: return pts[0] + (pts[1] - pts[0]) * u
    c = bezier(pts, 80).astype(float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    s = min(1.0, max(0.0, u)) * L[-1]
    return np.array([np.interp(s, L, c[:, 0]), np.interp(s, L, c[:, 1])])

# ============================================================================ temiz çizgi (yüz ayrıntıları)
def _temiz_maske(tv, pts_w, en, uc=(0.3, 0.3), uc_min=0.35):
    """Titremesiz, eni sürekli (tamsayı piksele yuvarlanmayan) fırça çizgisi maskesi: mesafe alanıyla.
    pts_w: dünya koordinatında yoğun noktalar; en: dünya px; uc: baş/son incelme payı (0..0.5)."""
    P = tv.P(np.asarray(pts_w, np.float32)).astype(np.float64)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
    m = np.zeros((tv.H, tv.W), np.float32)
    if L[-1] < 1e-6: return m
    n = max(3, int(L[-1] / 0.45))
    s = np.linspace(0, L[-1], n); X = np.interp(s, L, P[:, 0]); Y = np.interp(s, L, P[:, 1])
    t = s / L[-1]
    a = np.clip(t / max(1e-6, uc[0]), 0, 1); b = np.clip((1 - t) / max(1e-6, uc[1]), 0, 1)
    tp = np.minimum(a * a * (3 - 2 * a), b * b * (3 - 2 * b))
    w = 0.5 * en * tv.olcek * (uc_min + (1 - uc_min) * tp)
    pad = w.max() + 2.5
    x0, x1 = int(max(0, math.floor(X.min() - pad))), int(min(tv.W, math.ceil(X.max() + pad)))
    y0, y1 = int(max(0, math.floor(Y.min() - pad))), int(min(tv.H, math.ceil(Y.max() + pad)))
    if x1 <= x0 or y1 <= y0: return m
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    d = np.full(xx.shape, 1e9)
    for i in range(0, n, 64):
        sl = slice(i, min(n, i + 64))
        dd = np.sqrt((xx[..., None] - X[sl]) ** 2 + (yy[..., None] - Y[sl]) ** 2) - w[sl]
        d = np.minimum(d, dd.min(-1))
    m[y0:y1, x0:x1] = np.clip(0.5 - d / 0.9, 0, 1)
    return m

def _temiz_cizgi(tv, pts_w, en, renk, alfa=1.0, uc=(0.3, 0.3), uc_min=0.35):
    tv.duz(_temiz_maske(tv, pts_w, en, uc, uc_min) * alfa, renk)

def _temiz_nokta(tv, c_w, r, renk, alfa=1.0):
    xx, yy = tv.XY()
    d = np.sqrt((xx - c_w[0]) ** 2 + (yy - c_w[1]) ** 2) * tv.olcek - r * tv.olcek
    tv.duz((np.clip(0.5 - d / 0.9, 0, 1) * alfa).astype(np.float32), renk)

# ============================================================================ baş (baş çerçevesi: köken = boyun pivotu, sağa bakar)
YUZ = np.array([(-27.5, -30), (-29, -20), (-27, -8.5), (-21.5, -0.5), (-13, 4.5), (-4, 7), (6, 9.5), (13, 10), (17.6, 7.6),
                (20.1, 3.6), (20.6, 1.2), (21.6, -1.6), (21.0, -3.6), (21.9, -5.6), (25.2, -7.8), (27.0, -10.4), (24.8, -14.4),
                (21.7, -19.4), (21.9, -22.6), (21.0, -27), (19, -32), (14, -40), (0, -46), (-16, -42), (-25, -36)])
TAKKE = np.array([(19.4, -34.2), (19.6, -40.6), (16.2, -49.4), (9.2, -55.8), (-1, -59.6), (-12, -58.8), (-21, -53.8),
                  (-26.8, -45.6), (-29.0, -37.4), (-29.0, -31.4), (-10, -33.0), (8, -34.4)])
TAKKE_ALT = np.array([(-28.8, -31.6), (-10, -33.0), (8, -34.4), (19.4, -34.4)])
# kulak: yuvarlak tepeli C; ön-üst köşesi sivri değil, saç ve favori tarafından çevrelenir
KULAK = np.array([(-4.4, -20.2), (-5.6, -22.8), (-8.0, -24.2), (-10.8, -23.4), (-12.8, -20.4), (-13.6, -15.0), (-12.6, -9.8),
                  (-10.4, -6.8), (-7.0, -5.8), (-4.8, -8.0), (-5.0, -12.4), (-4.0, -16.6)])
# arka saç: ense çizgisine kadar iner (başın alt-arka hattı (-21.5,-0.5)->(-13,4.5) ile çakışır; baş eğilince ense saçla örtülü kalır)
# ön kenar kulağın yuvarlak tepesini sarar ((-13.2,-21.6)->(-9,-26)->(-4,-24.4)), kulağın önünde favoriye iner ve
# favorinin arka kenarı boyunca takkeye çıkar: şakakta kulakla birleşip onu sivri gösteren ten üçgeni kalmaz
# (kulak ve favori saçın üstüne boyanır)
SAC_ARKA_I = np.array([(-29.6, -32.8), (-29.8, -19.5), (-28.0, -8.6), (-23.0, 0.2), (-16.4, 5.2), (-10.4, 4.2), (-10.6, -4),
                       (-13.4, -12), (-13.2, -21.6), (-11.8, -24.6), (-9.0, -26.0), (-6.0, -25.8), (-4.0, -24.4),
                       (-3.0, -22.0), (-1.4, -22.4), (-0.8, -27.0), (0.2, -33.4), (-14, -33.4)])
SAC_ARKA_G = np.array([(-29.6, -32.8), (-29.6, -20), (-28.2, -9.8), (-24.0, -2.0), (-18.0, 2.6), (-12.6, 3.8), (-10.6, -1.2),
                       (-12.6, -9.6), (-13.6, -15), (-13.2, -21.6), (-11.8, -24.6), (-9.0, -26.0), (-6.0, -25.8), (-4.0, -24.4),
                       (-3.0, -22.0), (-1.4, -22.4), (-0.8, -27.0), (0.2, -33.4), (-14, -33.4)])
# ihtiyar sakalı: yandan dolgun, yuvarlak, üst göğse iner (ön kenar y 15–30'da x≈28.5; alt uç ~32 px geniş, y≈47.6'da biter)
SAKAL_I = np.array([(-0.6, -32.6), (3.6, -32.4), (4.8, -24.5), (7.2, -16.5), (11.6, -11.6), (17, -9.6), (22.5, -7.6),
                    (25.6, -4.6), (27.4, 1.5), (28.4, 8.5), (28.8, 16), (28.6, 23.5), (27.6, 30.5), (25.2, 36.8), (21.2, 42.2),
                    (15.4, 45.9), (8.6, 47.6), (1.6, 47.4), (-4.2, 45.0), (-8.2, 40.0), (-10.0, 32.5), (-10.2, 22), (-9.2, 12),
                    (-7.8, 3), (-5.6, -4), (-3.2, -10), (-3.2, -18), (-2.4, -26)])
SAKAL_I_TEL = [[(4, -20), (8, -4), (10.5, 16), (9.5, 36)], [(10, -10), (16, 4), (19, 22), (16.5, 40)],
               [(18, -4), (23.2, 9), (25.4, 24), (22, 38)], [(-1, -10), (0.5, 8), (1.2, 28), (0.4, 44)],
               [(-6, 2), (-6.6, 18), (-5.4, 35)], [(24, 3), (27, 13), (27, 25)], [(5, 15), (6.4, 31), (5.6, 45)],
               [(13, 12), (13.6, 30), (11.6, 44)]]
BIYIK_I = np.array([(14.6, -8.6), (19, -9.8), (22.8, -8.6), (25.8, -6.0), (27.2, -2.8), (25.4, -0.6), (21, -1.6), (17.2, -3.8)])
SAKAL_G = np.array([(-0.4, -32.4), (3.0, -32.2), (4.0, -24), (6.4, -17), (10.4, -12.6), (15.6, -10.4), (19.8, -9.6),
                    (23.0, -8.2), (24.0, -6.2), (22.6, -4.6), (21.6, -3.2), (22.6, -0.6), (23.0, 3), (21.8, 7.4), (18.4, 10.6),
                    (12, 12.0), (5, 11.2), (-1.6, 8.8), (-6.4, 4.6), (-6.0, -2), (-3.4, -9), (-2.8, -18), (-2.0, -26)])
# boyun (baş çerçevesinde, boyun açısıyla döner): arka kenar başın alt-arka hattının içinde kalır, üst-arka köşe yuvarlak;
# baş öne eğilince ense saçın altından yumuşak bir iç bükey hatla yakaya iner (sivri ten kaması yok).
BOYUN = np.array([(-11.6, -7.5), (-4, -9.6), (9.5, -8), (12.8, 4), (14.5, 18), (0, 21), (-15.6, 20), (-14.6, 11.5),
                  (-13.6, 3.5), (-12.8, -2.5)])

# ============================================================================ tasarım pozları (yerel, s=1, sağa bakan)
L_UST, L_ALT, L_EL = 87.0, 74.0, 39.0
EL_UC = 36.0                        # bilekten parmak ucuna (EL * 1.08)
OMUZ = (20.0, 135.0)                # üst kolun gövdeye göre açı aralığı (derece; 0 = öne yatay, 90 = aşağı)
R_DIRSEK = 12.8                     # üst kolun dirsek ucu = ön kolun dirsek yarıçapı (boğum olmasın)
# ayakkabı (bilek köken, taban y=12): kısa, yüksek yuvarlak burunlu
AYAKKABI = np.array([(-14, 11.6), (-17, 6), (-15.6, -1), (-10, -6), (0, -7.2), (11, -5.4), (20, -1.8), (28, 0.6), (35, 1.8),
                     (40.5, 3.4), (44.2, 6.2), (45.8, 9.4), (44.4, 12.2), (38, 12.9), (10, 13.0), (-8, 12.7)])
# el: parmaksız eldiven; köken bilek, x parmak ucuna; başparmak y- tarafında (sarkan sağ-bakan elde önde)
EL = np.array([(-5, 8.2), (6, 9.4), (16, 9.8), (25, 8.8), (31.5, 6.0), (34.8, 1.8), (34.6, -2.2), (32, -5.6), (26, -7.8),
               (18.5, -8.6), (13.6, -9.0), (12.2, -12.6), (8.8, -14.6), (4.6, -13.4), (1.6, -9.6), (-5, -8.0)])
EL_AYRIM = np.array([(15.6, -8.4), (12.4, -6.8), (8.4, -6.6)])
EL_PARMAK = [np.array(p) for p in ([(33.4, 4.0), (26.0, 5.0), (18.6, 5.0)], [(34.4, -0.2), (26.4, 0.4), (17.8, 0.6)], [(32.8, -4.2), (26.4, -3.7), (19.4, -3.2)])]    # birleşik dört parmağın ince ayrımları
# yumruk (asa tutan el): köken bilek, x ön kol doğrultusunda; asa x≈15'te yumruğun ortasından dik geçer. Başparmak üstte
# işaret parmağının üzerine kapanır, dört parmak asanın önünde üst üste sarılır (yandan: ön yarıda yatay boğum çizgileri).
YUMRUK = np.array([(-5, 9.6), (3, 11.0), (10, 12.4), (17, 13.0), (22.6, 11.8), (26.4, 8.6), (28.2, 4.2), (28.4, -0.8),
                   (27.4, -5.6), (24.8, -9.6), (20.2, -12.2), (13.4, -13.2), (6.4, -12.6), (0.4, -10.8), (-5, -9.0)])
YUMRUK_BASPARMAK = np.array([(3.0, -8.6), (9.0, -7.4), (15.0, -7.6), (20.4, -9.2)])
YUMRUK_BOGUM = [np.array([(17.6, -3.4), (22.6, -3.0), (27.0, -2.4)]), np.array([(17.0, 2.0), (22.4, 2.4), (26.8, 2.8)]),
                np.array([(16.0, 7.2), (20.8, 7.6), (24.6, 7.4)])]

def el_ust_sinir(d):
    """Koruma: el yüze d px uzaktayken yataydan en çok kaç derece yukarı bakabilir (d >= 24: 0, d <= 2: 90)."""
    return 90.0 * (1.0 - _ss(2.0, 24.0, d))

def _kol_acidan(S, a1, a2):
    E = np.array(S, float) + L_UST * _yon(a1); W = E + L_ALT * _yon(a2); return E, W

# ayakta cübbe: sırtta hafif S kavsi (kürek yuvarlağı, belde içe giriş, kalçada kumaş dökümü), göğüste hafif çıkıntı
ROBE_AYAKTA = np.array([
    (11, -390), (23, -382.5), (33, -369), (39.6, -350), (42.6, -331), (41.8, -310), (39.4, -288), (37.8, -264), (38.4, -240),
    (40.0, -206), (41.4, -170), (42.8, -120), (44.2, -62), (45.6, -26), (42, -15.5), (0, -12.5), (-44, -15.5), (-52.5, -23),
    (-50.6, -64), (-48.0, -120), (-46.6, -172), (-46.2, -204), (-43.2, -236), (-38.6, -262), (-36.4, -287), (-37.4, -314),
    (-39.4, -338), (-37.6, -358), (-31.0, -374), (-21.5, -385), (-12, -391)], float)

# oturuş: bacak (uyluk + baldır) oturak yüksekliğine uyar. Tasarım (zemin y=88) noktaları -> yükseklik h.
_H0 = np.array([8.0, -20.0]); _KN0 = np.array([112.0, -24.0]); _BALDIR0 = np.array([-2.0, 100.0])

def _bacak_acilari(h):
    alfa = 0.4 * (88.0 - h)                               # uyluk kalkışı (derece; yerel açıda -alfa)
    Kn1 = _H0 + _dondur(_KN0 - _H0, -alfa)
    r = float(np.linalg.norm(_BALDIR0)); psi = math.degrees(math.atan2(_BALDIR0[0], _BALDIR0[1]))
    hedef = (h - 12.0) - Kn1[1]
    ac = math.degrees(math.acos(min(1.0, max(-1.0, hedef / r))))
    th = psi - ac if h < 88.0 else psi + ac               # toplam baldır dönüşü (öne: negatif)
    return alfa, th + alfa, Kn1

def _bacak_T(pts, h):
    """Oturuş tasarım noktalarını oturak yüksekliğine uyarlar: uyluk kalçadan kalkar, baldır dizden öne döner."""
    pts = np.asarray(pts, float).reshape(-1, 2)
    if abs(h - 88.0) < 1e-6: return pts.copy()
    alfa, de, Kn1 = _bacak_acilari(h)
    out = []
    for p in pts:
        x, y = p
        wt = _ss(5, 50, x) * (0.55 if (y > -10 and x < 100) else 1.0)
        ws = _ss(-20, 12, y) * _ss(45, 85, x)
        q = _H0 + _dondur(p - _H0, -alfa * wt)
        if ws > 0: q = Kn1 + _dondur(q - Kn1, de * ws)
        out.append(q)
    return np.array(out)

def _tasarim(gorunum, yas, sec):
    g = dict(gorunum=gorunum)
    ihtiyar = yas == 'ihtiyar'
    if gorunum in ('yan_ayakta', 'yan_yuruyen'):
        K = np.array([0., -231.]); S = np.array([-3., -368.]); N = np.array([0., -402.])
        teta, kambur = (2.5, 0.7) if ihtiyar else (0.0, 0.0)
        robe = ROBE_AYAKTA.copy()
        yaka = np.array([(-14.5, -395), (-4, -396.5), (8, -393), (14.5, -387), (24, -374), (31.5, -356), (26, -355),
                         (18, -370), (8, -381.5), (-2, -385), (-13.5, -384)])
        kivrim = [[(10, -196), (13, -120), (17, -50), (20, -18)], [(-19, -170), (-24, -100), (-30, -24)],
                  [(30, -120), (33, -70), (36, -22)]]
        kiv_ust = [[(-24, -352), (-26, -318), (-27, -290)], [(20, -300), (24, -262), (22, -232)]]
        bas_aci, boyun_aci = (0.0 if gorunum == 'yan_yuruyen' else 2.0), 4.0
        if kambur:   # ihtiyar: kambur sırt, düşük omuz, baş öne uzanır ama bakış ileride
            S = S + (0, 4.0)
            phiN = _bukum_aci(N[1], K, 171, teta, kambur)
            robe = _bukum(robe, K, 171, teta, kambur); yaka = _bukum(yaka, K, 171, teta, kambur)
            kiv_ust = [list(map(tuple, _bukum(k, K, 171, teta, kambur))) for k in kiv_ust]
            S = _bukum([S], K, 171, teta, kambur)[0]; N = _bukum([N], K, 171, teta, kambur)[0]
            bas_aci, boyun_aci = phiN * 0.42 + 2.0, phiN * 0.85
        g.update(K=K, S=S, N=N, bas_aci=bas_aci, boyun_aci=boyun_aci, zemin=0.0, ust=-462.0, robe=robe,
                 kesik=(np.array([-90., -212.]), np.array([90., -212.])), disk=(K, 43.0), kambur=kambur, teta=teta)
        if gorunum == 'yan_ayakta' and sec.get('asa'):
            # asa: üst kol omuzdan hafif geriye sarkar (dirsek gövde derinliğinin ortasında), ön kol öne-aşağı, bilek
            # hafif yukarı bükülü; yumruk kalça hizasında asanın tepesini kavrar
            E, W = _kol_acidan(S, 98.0, 30.0); g['kol'] = dict(S=S, E=E, W=W, el=6.0, bicim='yumruk')
        elif gorunum == 'yan_ayakta' and sec.get('sepet', True):
            E, W = _kol_acidan(S, 83.0, 78.0); g['kol'] = dict(S=S, E=E, W=W, el=88.0)
        else:
            E, W = _kol_acidan(S, 84.0, 76.0); g['kol'] = dict(S=S, E=E, W=W, el=80.0)
        S2 = S + (-3, -2)
        if kambur:   # uzak kol yanda sarkar, eli gövdenin ardında kalır (önde sarkan ikinci el görünmez)
            E2, W2 = _kol_acidan(S2, 97.0, 99.0); g['kol_uzak'] = dict(S=S2, E=E2, W=W2, el=96.0)
        else:
            E2, W2 = _kol_acidan(S2, 88.0, 83.0); g['kol_uzak'] = dict(S=S2, E=E2, W=W2, el=86.0)
        g['ayaklar'] = [dict(A=np.array([16., -12.]), aci=0.0, uzak=True), dict(A=np.array([8., -12.]), aci=0.0, uzak=False)]
        g['kivrim'] = kivrim + kiv_ust
        g['yaka'] = yaka
        g['golge'] = (0.0, 1.0, 112.0, 11.0)      # dünyada sola uzanan yumuşak gölge + ayak dibi teması (_ciz_golge)
    elif gorunum == 'yan_oturan':
        K = np.array([0., -16.])
        h = float(sec.get('kaya_boy', 62.0)); en = float(sec.get('kaya_en', 200.0))
        teta, kambur = (16.0, 1.0) if ihtiyar else (8.0, 0.25)
        ust_on = [(11, -175), (24, -166), (33, -147), (37, -120), (36, -86), (35, -54), (39, -32)]
        bacak = [(62, -39), (90, -43), (112, -45.5), (126, -39), (132.5, -23), (133.5, -4), (134, 22), (136, 52), (139, 77),
                 (134, 84), (100, 84.5), (92, 79), (87, 58), (73, 30), (55, 10), (42, 2), (10, 2), (-24, 2), (-40, -1)]
        ust_arka = [(-45, -16), (-42.5, -42), (-37.5, -80), (-34.5, -115), (-30, -150), (-21, -168), (-12, -176)]
        robe = np.vstack([_bukum(ust_on, K, 171, teta, kambur), _bacak_T(bacak, h), _bukum(ust_arka, K, 171, teta, kambur)])
        S = _bukum([(-3, -155)], K, 171, teta, kambur)[0]; N = _bukum([(0, -187)], K, 171, teta, kambur)[0]
        phiN = _bukum_aci(-187, K, 171, teta, kambur)
        diz = _bacak_T([(112., -24.)], h)[0]
        g.update(K=K, S=S, N=N, bas_aci=phiN * 0.8 + (8.0 if ihtiyar else 5.0), boyun_aci=phiN * 0.9 + 3, zemin=h,
                 ust=-250.0, robe=robe, kesik=(np.array([46., -32.]), np.array([-48., -2.])), disk=(K + (-3, -5), 44.0),
                 kambur=kambur, teta=teta, diz=diz, oturak=h)
        W = _bacak_T([(116., -33.)], h)[0]; E, W = _ik(S, W, L_UST, L_ALT)
        g['kol'] = dict(S=S, E=E, W=W, el=52.0)
        S2 = S + (-3, -2); E2, W2 = _ik(S2, _bacak_T([(106., -38.)], h)[0], L_UST, L_ALT)
        g['kol_uzak'] = dict(S=S2, E=E2, W=W2, el=50.0)
        ay = _bacak_T([(106., 75.), (114., 76.)], h)
        g['ayaklar'] = [dict(A=np.array([ay[0, 0], h - 13.0]), aci=0.0, uzak=True),
                        dict(A=np.array([ay[1, 0], h - 12.0]), aci=0.0, uzak=False)]
        kv = [[(52, -34), (80, -37), (106, -40)], [(62, -30), (88, -31), (110, -30)],
              [(118, -8), (120, 30), (124, 77)], [(104, 6), (109, 44), (114, 79)], [(64, 14), (78, 42), (94, 74)]]
        g['kivrim'] = [list(map(tuple, _bacak_T(k, h))) for k in kv]
        g['kivrim'] += [list(map(tuple, _bukum(k, K, 171, teta, kambur))) for k in
                        ([(-24, -150), (-27, -110), (-28, -60)], [(20, -140), (22, -100), (20, -60)])]
        g['yaka'] = _bukum(np.array([(-14.5, -180), (-4, -181.5), (8, -178), (14.5, -172), (24, -159), (31.5, -141), (26, -140),
                                     (18, -155), (8, -166.5), (-2, -170), (-13.5, -169)]), K, 171, teta, kambur)
        # kaya: figur_arka'daki faset tasarım; ön üst kenarı uyluğun altında (yerel x≈+50), kalan derinliği arkada
        a = en / 250.0
        g['kaya'] = dict(en=en, boy=h, a=a, b=h / 62.0, xc=50.0 - 124.0 * a)
        sol_x = g['kaya']['xc'] - 125.0 * a; on_x = g['ayaklar'][1]['A'][0] + 46.0
        g['golge'] = ((sol_x + on_x) / 2.0 + 6.0, h, (on_x - sol_x) / 2.0 * 0.96, 10.0)
    elif gorunum == 'yan_diz':
        K = np.array([0., -46.])
        teta, kambur = 2.0, 0.0
        ust_on = [(11, -205), (24, -196), (33, -177), (37, -150), (36, -116), (35, -88), (40, -68)]
        bacak = [(64, -64), (92, -58), (116, -50), (128.5, -38.5), (133, -21), (129.5, -5), (118, 1), (90, 2), (40, 2),
                 (-10, 2), (-38, 1), (-49.5, -7), (-54, -26)]
        ust_arka = [(-51, -52), (-43, -80), (-36.5, -112), (-34.5, -145), (-30, -180), (-21, -198), (-12, -206)]
        robe = np.vstack([_bukum(ust_on, K, 171, teta, kambur), bacak, _bukum(ust_arka, K, 171, teta, kambur)])
        S = _bukum([(-3, -185)], K, 171, teta, kambur)[0]; N = _bukum([(0, -217)], K, 171, teta, kambur)[0]
        g.update(K=K, S=S, N=N, bas_aci=6.0, boyun_aci=4.0, zemin=0.0, ust=-280.0, robe=robe,
                 kesik=(np.array([48., -66.]), np.array([-56., -58.])), disk=(K + (-4, -6), 48.0), kambur=0.0, teta=teta,
                 diz=np.array([112., -18.]))
        # el dizde: avuç uyluk/diz üstüne oturur, ön kolun alt kenarı uyluğa değer
        E, W = _ik(S, (80., -66.), L_UST, L_ALT); g['kol'] = dict(S=S, E=E, W=W, el=28.0)
        S2 = S + (-3, -2); E2, W2 = _ik(S2, (73., -71.), L_UST, L_ALT); g['kol_uzak'] = dict(S=S2, E=E2, W=W2, el=26.0)
        g['ayaklar'] = []
        g['tabanlar'] = [dict(uzak=True, d=np.array([-7.0, -4.0])), dict(uzak=False, d=np.array([0., 0.]))]
        g['kivrim'] = [[(54, -64), (82, -60), (110, -52)], [(64, -52), (92, -46), (116, -36)], [(-40, -10), (-20, -4), (20, -3)],
                       [(-24, -180), (-26, -140), (-27, -100)], [(20, -170), (22, -130), (20, -95)]]
        g['yaka'] = np.array([(-14.5, -210), (-4, -211.5), (8, -208), (14.5, -202), (24, -189), (31.5, -171), (26, -170),
                              (18, -185), (8, -196.5), (-2, -200), (-13.5, -199)])
        g['golge'] = (8.0, 0.0, 124.0, 9.0)
    else:
        raise ValueError('bilinmeyen görünüm: ' + str(gorunum))
    return g

# ============================================================================ ışık ve boya yardımcıları
def _isik(tv, maske, R, yumusak=0.38, isik=ISIK):
    """Maskenin kendi hacminden (yastık yüksekliği) dünya ışığıyla gölgeleme: 0..1. Yöne bağımsız (aynalamaya dayanıklı)."""
    m8 = (maske > 0.5).astype(np.uint8)
    if m8.sum() == 0: return np.zeros(maske.shape, np.float32)
    d = cv2.distanceTransform(m8, cv2.DIST_L2, 5).astype(np.float32) / tv.olcek
    u = np.clip(d / R, 0, 1)
    h = R * np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1))
    h = cv2.GaussianBlur(h, (0, 0), max(0.6, R * yumusak * tv.olcek))
    gy, gx = np.gradient(h)
    gx *= tv.olcek; gy *= tv.olcek
    L = np.array(isik, np.float32); L /= np.linalg.norm(L)
    return np.clip((-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(gx * gx + gy * gy + 1), 0, 1)

def _sirt_bant(tv, maske):
    k = max(1, int(round(1.1 * tv.olcek)))
    m = (maske > 0.5).astype(np.uint8)
    er = cv2.erode(m, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
    return cv2.GaussianBlur((m - er).astype(np.float32), (0, 0), 0.7 * tv.olcek)

def _sirt(tv, maske, guc=0.12, band=None):
    """Yalnız gerçek dış kenarda guaj birikme sırtı (iç kesik kenarlarda değil)."""
    band = _sirt_bant(tv, maske) if band is None else band
    tv.rgb = np.clip(tv.rgb.astype(np.float32) * (1 - guc * band[..., None]), 0, 255).astype(np.uint8)

def _maskeli(tv, maske, fn):
    """fn'in tuvale yaptığı boyamayı maskeyle sınırla."""
    rgb0, a0 = tv.rgb.astype(np.float32), tv.a.copy()
    fn()
    m = np.clip(maske, 0, 1)
    tv.rgb = np.clip(rgb0 * (1 - m[..., None]) + tv.rgb.astype(np.float32) * m[..., None], 0, 255).astype(np.uint8)
    tv.a = a0 * (1 - m) + tv.a * m

def _koyult(tv, maske, f):
    tv.rgb = np.clip(tv.rgb.astype(np.float32) * (1 - (1 - f) * np.clip(maske, 0, 1)[..., None]), 0, 255).astype(np.uint8)

def _kenar_alani(tv, maske, gen):
    """Maskenin içinde kenara uzaklık (dünya px) ve dışa bakan kenar normali (dünya)."""
    d = cv2.distanceTransform((maske > 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32) / tv.olcek
    db = cv2.GaussianBlur(d, (0, 0), max(0.8, 0.9 * tv.olcek))
    gy, gx = np.gradient(db)
    n = np.sqrt(gx * gx + gy * gy) + 1e-6
    return d, -gx / n, -gy / n

def _ton(sh, renkler, esikler, d=0.03):
    """Guaj ton düzlemleri (figur_arka ile aynı): dar geçişli basamaklar."""
    st = [0.0]; rk = [renkler[0]]
    for i, e in enumerate(esikler):
        st += [e - d, e + d]; rk += [renkler[i], renkler[i + 1]]
    st.append(1.0); rk.append(renkler[-1])
    return renk_rampa(np.clip(sh, 0, 1), rk, st)

# ============================================================================ parça
KUCAK = np.array([(18., -24.), (24., -50.), (30., -76.), (41., -75.), (47., -66.), (55., -58.), (66., -51.), (80., -46.), (94., -43.), (92., -30.), (60., -24.)])      # yerel: karın–uyluk arası kumaş

class Parca:
    def __init__(self, ad, ebeveyn, pivot, ciz, poligonlar, tip='dondur', eklem=None, doku=0.045, marj=7.0):
        self.ad, self.ebeveyn, self.pivot, self.ciz, self.poligonlar = ad, ebeveyn, np.array(pivot, float), ciz, poligonlar
        self.tip, self.eklem, self.doku, self.marj = tip, (eklem or ad), doku, marj

# ============================================================================ figür
class Figur:
    def __init__(self, onek, gorunum, x, y, s=1.0, yas='ihtiyar', yon=1, par=1.0, olcek=2.4, **secenek):
        self.onek, self.gorunum, self.x, self.y, self.s = onek, gorunum, float(x), float(y), float(s)
        self.yas = 'genc' if yas in ('genc', 'genç') else 'ihtiyar'
        self.yon = 1 if yon >= 0 else -1
        self.par, self.olcek, self.sec = par, olcek, dict(secenek)
        self._yenile = bool(self.sec.pop('yenile', False))
        if gorunum == 'yan_yuruyen' and self.yas == 'ihtiyar':
            raise ValueError("yan_yuruyen yalnız genç içindir: ihtiyar asasız yürümez (figur_arka ihtiyarı asalı). "
                             "İhtiyarı ayakta göstermek için 'yan_ayakta' (kambur, asalı) kullan.")
        self.sec.setdefault('golge', True)
        self.sec.setdefault('goz', 'acik')
        if gorunum == 'yan_oturan':
            self.sec.setdefault('kaya', True); self.sec.setdefault('kaya_boy', 62.0); self.sec.setdefault('kaya_en', 200.0)
        if gorunum == 'yan_ayakta':
            self.sec.setdefault('asa', self.yas == 'ihtiyar')
            self.sec.setdefault('sepet', not self.sec['asa']); self.sec.setdefault('sepet_dolu', False)
            if self.sec['asa'] and self.sec['sepet']:
                raise ValueError('yan_ayakta: asa ve sepet aynı elde olamaz (birini False ver).')
        if gorunum == 'yan_diz': self.sec.setdefault('tohum', True)
        self.g = _tasarim(gorunum, self.yas, self.sec)
        self._grid = None; self._yuklu = {}
        self.parcalar = self._parcalar()
        self._kutular()
        self.POZ = _presetler(self)

    # ---------------------------------------------------------------- koordinat ve API
    def W(self, p):
        p = np.asarray(p, np.float64); o = np.empty_like(p)
        o[..., 0] = self.x + self.yon * self.s * p[..., 0]; o[..., 1] = self.y + self.s * p[..., 1]
        return o

    def L(self, xw, yw):
        return (xw - self.x) * self.yon / self.s, (yw - self.y) / self.s

    def aci_w(self, a):
        """yerel fırça açısı (radyan) -> dünya."""
        return a if self.yon == 1 else math.pi - a

    def bas_T(self, p, aci=None):
        """baş çerçevesi -> yerel."""
        aci = self.g['bas_aci'] if aci is None else aci
        return _dondur(p, aci) + self.g['N']

    @property
    def A(self):
        """Tasarım geometrisi (yerel, s=1, sağa bakan): K kalça, S omuz, N boyun, kol, diz, kaya ..."""
        return self.g

    @property
    def pivotlar(self):
        return {p.ad: tuple(float(v) for v in self.W(p.pivot)) for p in self.parcalar}

    def pivot(self, parca):
        """Parçanın dünya pivotu (figur_arka.Figur.pivot ile aynı)."""
        for p in self.parcalar:
            if p.ad == parca: return tuple(float(v) for v in self.W(p.pivot))
        raise KeyError(parca)

    def ad(self, parca):
        return f'{self.onek}_{self.gorunum}_{self.yas}_{parca}'

    # ---------------------------------------------------------------- parçalar
    def _parcalar(self):
        g, v = self.g, self.gorunum
        P = []
        K, S, N = g['K'], g['S'], g['N']
        kol, ku = g['kol'], g['kol_uzak']
        if self.sec.get('golge'):
            gx, gy, gw, gh = g['golge']
            P.append(Parca('golge', 'kok', (gx, gy), self._ciz_golge, [np.array([(gx - gw * 1.6, gy - gh * 3), (gx + gw * 1.6, gy + gh * 3)])],
                           tip='golge', doku=0.0))
        if v == 'yan_oturan' and self.sec.get('kaya'):
            P.append(Parca('kaya', 'kok', K, self._ciz_kaya, [self._kaya_kutu()], tip='sabit', doku=0.05))
        kolu = [ku['S'], ku['E'], ku['W'], ku['W'] + L_EL * _yon(ku['el'])]
        P.append(Parca('kol_uzak', 'govde', ku['S'], self._ciz_kol_uzak, [np.array(kolu)], marj=24))
        govde_poly = self._robe_parca_noktalari(ust=True)
        bacak_poly = self._robe_parca_noktalari(ust=False)
        if v == 'yan_yuruyen':
            ay = g['ayaklar'][1]['A']
            dz = self._diz_pivot()
            for ad in ('uzak', 'yakin'):
                P.append(Parca(f'ayak_{ad}', 'kok', ay, (lambda tv, ad=ad: self._ciz_ayakkabi_parca(tv, ad)),
                               [self._ayakkabi_poly(ay, 0.0)], tip='ayak'))
                P.append(Parca(f'etek_{ad}', 'beden', K, (lambda tv, ad=ad: self._ciz_etek(tv, ad)), [bacak_poly], marj=10))
                P.append(Parca(f'diz_{ad}', f'etek_{ad}', dz, (lambda tv, ad=ad: self._ciz_diz(tv, ad)),
                               [np.array([dz + (-16, -62), dz + (12, 62)])], tip='diz', marj=6))
            for ad in ('on', 'arka'):
                P.append(Parca(f'kivrim_{ad}', 'etek_yakin', K, (lambda tv, ad=ad: self._ciz_etek_kivrim(tv, ad)), [bacak_poly],
                               tip='kivrim', doku=0.0, marj=4))
        else:
            if v == 'yan_oturan':          # karınla uyluk arasında gerilen cübbe kumaşı: orada arkadaki zemin görünmez (bacağın ve gövdenin altında kalır)
                P.append(Parca('kucak', 'kok', K, self._ciz_kucak, [KUCAK], tip='sabit', marj=6))
            P.append(Parca('bacaklar', 'kok', K, self._ciz_bacaklar, [bacak_poly] + self._ayak_poligonlari(), tip='sabit', marj=10))
        P.append(Parca('govde', 'beden', K, self._ciz_govde, [govde_poly, self._boyun_poly()], marj=10))
        P.append(Parca('bas', 'govde', N, self._ciz_bas, [self.bas_T(TAKKE), self.bas_T(SAKAL_I), self.bas_T(YUZ)], marj=10))
        gk = self.bas_T(np.array([(4.0, -30.0), (24.0, -13.0)]))
        for ad in ('acik', 'kapali'):
            P.append(Parca(f'goz_{ad}', 'bas', N, (lambda tv, ad=ad: self._ciz_goz(tv, ad == 'kapali')), [gk], tip='goz', doku=0.0, marj=3))
        P.append(Parca('kol_ust', 'govde', S, self._ciz_kol_ust, [_kapsul(S, kol['E'], 18, 15)], marj=8))
        if v == 'yan_ayakta' and self.sec.get('sepet'):
            Ek, Wk, ek = self._kaldir_geo()
            P.append(Parca('kol_golge', 'govde', S, self._ciz_kol_golge,
                           [self._onkol_poly(Ek, Wk) + (-9 * 1.0, 9), self._el_poly(Wk, ek) + (-9, 9), np.array([S, Ek])],
                           tip='kgolge', doku=0.0, marj=14))
        if v == 'yan_ayakta' and self.sec.get('sepet'):
            P.append(Parca('sepet', 'el', self._tutus(), self._ciz_sepet, [self._sepet_poly()], tip='sepet', marj=10))
        if v == 'yan_ayakta' and self.sec.get('asa'):
            T, Gp, top = self._asa_geo()
            P.append(Parca('asa', 'el', T, self._ciz_asa, [np.array([T - (10, 6), top + (10, -10)]), np.array([T + (10, 6), top - (10, 10)])],
                           tip='asa', marj=6))
        P.append(Parca('el', 'kol_alt', kol['W'], self._ciz_el, [self._el_poly(kol['W'], kol['el'])], marj=6))
        if v == 'yan_oturan':
            # yüz pozunun kol geometrisinde boyanmış ikinci el ve ön kol: ışık o yönde de sağ üstten gelir (dizde boyanan
            # katman yüze dönünce ışıklı kenarı güneşin tersine düşerdi); durum() ön kolun açısına göre karıştırır
            _, _, Sy, Ey, Wy, ey = _yuzde_geo(g, self.yas == 'ihtiyar')
            P.append(Parca('el_dik', 'el', Wy, self._ciz_el_dik, [self._el_poly(Wy, ey)], tip='dik', marj=6))
        if v == 'yan_diz' and self.sec.get('tohum'):
            tp = kol['W'] + 33 * _yon(kol['el']) + 1.5 * _yon(kol['el'] + 90)
            P.append(Parca('tohum', 'el', tp, self._ciz_tohum, [np.array([tp - 6, tp + 6])], tip='tohum', doku=0.0, marj=4))
        P.append(Parca('kol_alt', 'kol_ust', kol['E'], self._ciz_kol_alt, [self._onkol_poly(kol['E'], kol['W'])], marj=8))
        if v == 'yan_oturan':
            P.append(Parca('kol_alt_dik', 'kol_alt', Ey, self._ciz_kol_alt_dik, [self._onkol_poly(Ey, Wy)], tip='dik', marj=8))
        P.append(Parca('dirsek_kivrim', 'kol_alt', kol['E'], self._ciz_dirsek_kivrim,
                       [np.array([kol['E'] - 22, kol['E'] + 22])], tip='dkivrim', doku=0.0, marj=4))
        return P

    def _robe_parca_noktalari(self, ust):
        g = self.g
        pts = kapali_bezier(g['robe'], 300)
        sd = self._kesik_sd(pts[:, 0], pts[:, 1])
        sec = pts[sd > -16] if ust else pts[sd < 16]
        if not ust:
            c, r = g['disk']; sec = np.vstack([sec, [c - r, c + r]])
        return sec

    def _kesik_sd(self, xl, yl):
        """yerel noktanın kesik çizgisine işaretli uzaklığı: gövde tarafı pozitif."""
        P1, P2 = self.g['kesik']
        d = P2 - P1; d = d / np.linalg.norm(d)
        sd = (xl - P1[0]) * (-d[1]) + (yl - P1[1]) * d[0]
        N = self.g['N']
        sg = 1.0 if ((N[0] - P1[0]) * (-d[1]) + (N[1] - P1[1]) * d[0]) > 0 else -1.0
        return sd * sg

    def _boyun_poly(self):
        g = self.g
        return _dondur(BOYUN, g['boyun_aci']) + g['N']

    def _ayakkabi_poly(self, A, aci):
        return _dondur(AYAKKABI, aci) + A

    def _ayak_poligonlari(self):
        out = [self._ayakkabi_poly(a['A'], a['aci']) for a in self.g.get('ayaklar', [])]
        for t in self.g.get('tabanlar', []):
            out.append(self._taban_poly(t['d']))
        return out

    # diz çökmede ayaklar: ayakkabı ters yatar; ayak sırtı yerde, taban yukarı-geriye bakar, ökçe kalçanın altında
    # yukarıda, burun geride yerde. Taban şeridi açık deri, ökçe ayrı blok, yüz (saya) koyu.
    TABAN = np.array([(-28, -28), (-36, -33.6), (-46, -34.8), (-55, -32.6), (-65, -27.6), (-78, -22.4), (-90, -18.2), (-98.5, -14.2),
                      (-104, -9.2), (-105.2, -4.4), (-102, -0.4), (-94, 1.0), (-72, 1.0), (-46, 0.6), (-32, -4), (-28, -16)])

    def _taban_poly(self, d):
        return self.TABAN + d

    def _yumruk(self):
        return self.g['kol'].get('bicim') == 'yumruk'

    def _el_poly(self, W, aci, uzak=False):
        if self._yumruk() and not uzak: return _dondur(YUMRUK, aci) + W
        return _dondur(EL * 1.08, aci) + W

    def _onkol_poly(self, E, W, rE=R_DIRSEK, rC=15.8):
        """Ön kol (yen) dış hattı: dirsekte yarım daire, bileğe doğru hafif genişleyen yen, ağzı yuvarlatılmış köşeli
        uç. Noktalar eşit aralıklı yoğun örneklenir: kapali_bezier eşit olmayan aralıkta taşıp köşelerde diken
        (çentik) yapıyordu."""
        d = (W - E) / np.linalg.norm(W - E); nr = np.array([-d[1], d[0]])
        Wc = W + 3.0 * d
        cap = [E + rE * (math.cos(t) * d + math.sin(t) * nr) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 15)]
        # yen ağzı: süperelips uç (köşeler ~3 px yuvarlak), ortası köşelerden 3,4 px taşar
        uc = []
        for y in np.linspace(-1.0, 1.0, 17):
            x = 3.4 * (1.0 - abs(y) ** 4) ** 0.25 - 1.0
            uc.append(Wc + x * d + y * rC * nr)
        P = np.array(cap + uc)
        # kapalı hattı eşit aralıkla yeniden örnekle
        Q = np.vstack([P, P[:1]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        s_ = np.arange(0, L[-1], 2.2)
        return np.stack([np.interp(s_, L, Q[:, 0]), np.interp(s_, L, Q[:, 1])], 1)

    def _kaldir_geo(self):
        """Genç ayakta 'kaldir' pozunda kolun yerel geometrisi: dirsek gövde derinliğinin ortasında, ön kol öne yatay,
        el sepeti öne sunar (yatay; yukarı bakmaz)."""
        S = self.g['S']
        Ex, Wx = _ik(S, np.array([70.0, -280.0]), L_UST, L_ALT)
        return Ex, Wx, 2.0

    def _tutus(self):
        k = self.g['kol']; return k['W'] + (15.0 if self._yumruk() else 17.0) * _yon(k['el'])

    def _sepet_poly(self):
        G = self._tutus()
        return np.array([(-40, 0), (40, 0), (40, 84), (-40, 84)]) + G + (0, -6)

    def _asa_geo(self):
        """Asa: ucu yerde (yumruğun 8 px önünde), yumruğun ortasından geçer, topuzu yumruğun üstünden çıkar."""
        Gp = self._tutus()
        T = np.array([Gp[0] + 8.0, self.g['zemin'] + 1.0])
        d = (Gp - T) / np.linalg.norm(Gp - T)
        return T, Gp, Gp + d * 15.5

    def _kaya_kutu(self):
        k = self.g['kaya']
        return np.array([(k['xc'] - 132 * k['a'], -14.0), (k['xc'] + 132 * k['a'], 70.0 * k['b'])])

    def _diz_pivot(self):
        """yürüyüşte dizin eteği ittiği nokta: cübbenin ön kenarı, diz yüksekliği."""
        y = -128.0
        return np.array([float(np.interp(y, *self._on_kenar())), y])

    def _on_kenar(self):
        """cübbe ön kenarı (yerel): (y artan, x) dizileri, kalça ile etek ucu arası."""
        if not hasattr(self, '_onk'):
            p = kapali_bezier(self.g['robe'], 600)
            p = p[(p[:, 0] > 10) & (p[:, 1] > -236) & (p[:, 1] < -18)]
            o = np.argsort(p[:, 1]); self._onk = (p[o, 1].astype(float), p[o, 0].astype(float))
        return self._onk

    # ---------------------------------------------------------------- kutular / ortak ızgara
    def _kutular(self):
        o = self.olcek
        bb = {}
        for p in self.parcalar:
            pts = np.vstack([self.W(q) for q in p.poligonlar])
            m = p.marj * self.s
            bb[p.ad] = [pts[:, 0].min() - m, pts[:, 1].min() - m, pts[:, 0].max() + m, pts[:, 1].max() + m]
        allb = np.array(list(bb.values()))
        M = 30 * self.s
        self.gx0, self.gy0 = math.floor(allb[:, 0].min() - M), math.floor(allb[:, 1].min() - M)
        gx1, gy1 = allb[:, 2].max() + M, allb[:, 3].max() + M
        self.gW, self.gH = int(math.ceil((gx1 - self.gx0) * o)), int(math.ceil((gy1 - self.gy0) * o))
        self._pkutu = {}
        for ad, (x0, y0, x1, y1) in bb.items():
            i0 = math.floor((x0 - self.gx0) * o); j0 = math.floor((y0 - self.gy0) * o)
            nw = int(math.ceil((x1 - self.gx0) * o)) - i0; nh = int(math.ceil((y1 - self.gy0) * o)) - j0
            X0, Y0 = self.gx0 + i0 / o, self.gy0 + j0 / o
            self._pkutu[ad] = (X0, Y0, X0 + (nw - 0.5) / o, Y0 + (nh - 0.5) / o)
        k = np.array(list(self._pkutu.values()))
        self.kutu = (float(k[:, 0].min()), float(k[:, 1].min()), float(k[:, 2].max()), float(k[:, 3].max()))

    def _G(self):
        if self._grid is not None: return self._grid
        o = self.olcek
        tv = Tuval(self.gW / o - 0.5 / o, self.gH / o - 0.5 / o, o, seed=5, ox=self.gx0, oy=self.gy0)
        g = self.g
        G = dict(tv=tv)
        robe = tv.maske_poly(self.W(kapali_bezier(g['robe'], 320)), titreme=0.45, frek=0.03, seed=901)
        G['robe'] = robe
        xw, yw = tv.XY(); xl, yl = self.L(xw, yw)
        sd = self._kesik_sd(xl, yl)
        G['wt'] = smooth(-7, 7, sd)
        c, r = g['disk']
        disk = smooth(r + 0.6, r - 0.6, np.sqrt((xl - c[0]) ** 2 + (yl - c[1]) ** 2))
        G['wl'] = np.maximum(smooth(9, 7, sd), disk)
        # çübbe renk modeli: hacim ışığı + yukarıdan aşağı hafif kararma + dünya ışığı yönü
        s = _isik(tv, robe, 22 * self.s, 0.42, isik=(0.66, -0.14, 0.74))
        v = np.clip((yl - g['ust']) / (g['zemin'] - g['ust']), 0, 1)
        s = s + 0.08 * (0.45 - v) + 0.06 * np.clip((xw - self.x) / (70 * self.s), -1, 1)
        n = vnoise(tv.H, tv.W, 20 * o * self.s, 77, 2)
        s = np.clip(s + (n - 0.5) * 0.07, 0, 1)
        s = 0.1 + 0.9 * s          # gölge kenarı en koyu tona inmez: kavislerde (diz önü) koyu tırtıklı şerit kalmaz
        # gölge tarafındaki dış kenar: fırça modeli orada düz tutulur (koyu darbe uçları ton sınırında leke/köpük yapmaz),
        # koyuluk boyamadan sonra kenara paralel TEK yumuşak bant olarak biner (G['golge_kenar'], _golge_kenar)
        d = cv2.distanceTransform((robe > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / o
        gy_, gx_ = np.gradient(cv2.GaussianBlur(d, (0, 0), 2 * o))
        gn_ = np.sqrt(gx_ ** 2 + gy_ ** 2) + 1e-6
        bak = (-gx_ / gn_) * _ISIK2[0] + (-gy_ / gn_) * _ISIK2[1]          # +: dış kenar ışığa bakar
        uzak = cv2.GaussianBlur(smooth(0.15, -0.5, bak), (0, 0), 3 * o)
        w_k = smooth(30 * self.s, 8 * self.s, d) * uzak
        s = s + (np.maximum(s, 0.4) - s) * w_k
        G['golge_kenar'] = cv2.GaussianBlur(smooth(22 * self.s, 0.0, d) ** 1.8 * uzak, (0, 0), 1.2 * o).astype(np.float32)
        R = RENK
        model = renk_rampa(s, [R['cubbe_kk'], R['cubbe_k'], R['cubbe'], R['cubbe'], R['cubbe_i'], R['cubbe_v']],
                           [0.0, 0.2, 0.4, 0.62, 0.78, 0.95])
        # yaka (biraz koyu) ve ön kenar bandı
        yk = tv.maske_poly(self.W(kapali_bezier(g['yaka'], 80)), titreme=0.3, seed=902)
        on = (-gx_ * self.yon) / (np.sqrt(gx_ ** 2 + gy_ ** 2) + 1e-6)
        band = smooth(7.0 * self.s, 4.5 * self.s, d) * smooth(0.35, 0.7, on) * smooth(g['N'][1] + 8, g['N'][1] + 30, yl)
        band *= smooth(g['zemin'] + 2, g['zemin'] - 20, yl)
        model = model * (1 - 0.13 * yk[..., None]) * (1 - 0.08 * band[..., None])
        G['model'] = model
        G['d'] = d; G['on'] = on
        # fırça yönü alanı (yerel): gövde boyunca; uyluk üstünde uyluk yönünde
        phi = np.zeros_like(xl)
        if g['teta'] or g['kambur']:
            u = (g['K'][1] - yl) / 171.0
            phi = g['teta'] * np.clip((u - 0.02) / 0.4, 0, 1) + g['kambur'] * 14 * np.clip((u - 0.45) / 0.55, 0, 1)
        a = math.pi / 2 + np.radians(phi)
        if 'diz' in g:
            dz = g['diz']; Kp = g['K']
            ua = math.atan2(dz[1] - Kp[1], dz[0] - Kp[0])
            w_uyluk = smooth(30, 50, xl) * smooth(dz[1] + 18, dz[1] + 4, yl) * G['wl']
            a = a * (1 - w_uyluk) + ua * w_uyluk
        # dış kenara yakın fırça kenarı izler (dizin önü gibi kavislerde darbe uçları koyu kenarda tırtık bırakmasın)
        gn = np.sqrt(gx_ ** 2 + gy_ ** 2) + 1e-6
        at = np.arctan2(gx_ / gn, -gy_ / gn) * (1 if self.yon == 1 else -1)     # kenar teğeti (yerel açıya)
        w_k = smooth(9.0 * self.s, 3.5 * self.s, d) * smooth(0.002, 0.02, gn)
        c2 = np.cos(2 * a) * (1 - w_k) + np.cos(2 * at) * w_k; s2 = np.sin(2 * a) * (1 - w_k) + np.sin(2 * at) * w_k
        a = 0.5 * np.arctan2(s2, c2)
        # aşağı bakan kenarlarda (etek ucu) fırça kenar boyunca yatay
        asagi = (-gy_) / (np.sqrt(gx_ ** 2 + gy_ ** 2) + 1e-6)
        w_alt = smooth(7.0 * self.s, 3.0 * self.s, d) * smooth(0.5, 0.85, asagi)
        G['alt_kenar'] = smooth(0.55, 0.85, asagi) * smooth(9.0 * self.s, 6.0 * self.s, d) * smooth(2.0 * self.s, 4.0 * self.s, d)
        a = a * (1 - w_alt) + 0.02 * w_alt
        G['aci'] = a if self.yon == 1 else math.pi - a
        self._grid = G
        return G

    def _kes(self, tv, arr):
        o = self.olcek
        j0 = int(round((tv.ox - self.gx0) * o)); i0 = int(round((tv.oy - self.gy0) * o))
        sub = arr[max(0, i0):i0 + tv.H, max(0, j0):j0 + tv.W]
        if sub.shape[0] != tv.H or sub.shape[1] != tv.W:
            pad = [(max(0, -i0), tv.H - sub.shape[0] - max(0, -i0)), (max(0, -j0), tv.W - sub.shape[1] - max(0, -j0))]
            pad += [(0, 0)] * (arr.ndim - 2)
            sub = np.pad(sub, pad, mode='edge')
        return sub

    # ---------------------------------------------------------------- boya yardımcıları
    def _boya(self, tv, m, model, aci, en, seed, sirt=0.08, kuru=0.0, jit=0.022, aci_jit=0.16, yay=0.12, uzun=3.0):
        e = en * self.s
        tv.boya(m, model, aci=aci, boylar=((e, e * uzun, 1.0), (e * 0.62, e * uzun * 0.64, 0.75)), jit=jit, aci_jit=aci_jit,
                kenar_sirt=sirt, seed=seed, kuru=kuru, yay=yay)

    def _cizgi(self, tv, pts_yerel, en, renk, alfa=1.0, seed=0, incel=True, n=24):
        p = np.asarray(pts_yerel, float)
        if len(p) >= 3: p = bezier(p, n)
        tv.cizgi(self.W(p), en * self.s, renk, alfa=alfa, incel=incel, seed=seed)

    def _tcizgi(self, tv, pts_yerel, en, renk, alfa=1.0, uc=(0.3, 0.3), uc_min=0.35, n=40):
        """temiz çizgi (yüz ayrıntıları): titremesiz, eni sürekli."""
        p = np.asarray(pts_yerel, float)
        if len(p) >= 3: p = bezier(p, n)
        _temiz_cizgi(tv, self.W(p), en * self.s, renk, alfa=alfa, uc=uc, uc_min=uc_min)

    def _kivrimlar(self, tv, maske, liste, koyu=None, acik=None, guc=1.0):
        R = RENK
        koyu = R['cubbe_kk'] * 0.92 if koyu is None else koyu
        acik = R['cubbe_v'] * 1.02 if acik is None else acik
        def f():
            for i, k in enumerate(liste):
                k = np.asarray(k, float)
                self._cizgi(tv, k, 3.4, koyu, alfa=0.2 * guc, seed=300 + i)
                self._cizgi(tv, k, 1.6, koyu, alfa=0.26 * guc, seed=350 + i)
                kw = k.copy(); kw[:, 0] += 2.8 * self.yon   # ışık sağdan: açık sırt dünyada sağda
                self._cizgi(tv, kw, 2.4, acik, alfa=0.17 * guc, seed=400 + i)
        _maskeli(tv, maske, f)

    # ---------------------------------------------------------------- çizimler: çübbe
    def _boyun_ciz(self, tv):
        m = tv.maske_poly(self.W(kapali_bezier(self._boyun_poly(), 60)), titreme=0.15, seed=903)
        s = _isik(tv, m, 9 * self.s)
        R = RENK
        model = renk_rampa(s * 0.85, [R['ten_kk'], R['ten_k'], R['ten'], R['ten_i']], [0.0, 0.3, 0.6, 0.95])
        # ense (arka kenar) gölgede: saç ve baş gölgesi
        xl, yl = self.L(*tv.XY())
        q = _dondur(np.stack([xl - self.g['N'][0], yl - self.g['N'][1]], -1), -self.g['boyun_aci'])
        model = model * (1 - 0.16 * smooth(-4, -13, q[..., 0]) * smooth(18, 4, q[..., 1]))[..., None]
        self._boya(tv, m, model, self.aci_w(math.pi / 2), 2.4, seed=21, sirt=0.05)

    def _golge_kenar(self, tv, m, guc=0.4):
        """Cübbenin ışığa sırtı dönük dış kenarında kenara paralel tek yumuşak gölge bandı (boyamadan sonra)."""
        _koyult(tv, self._kes(tv, self._G()['golge_kenar']) * m, 1.0 - guc)

    def _ciz_govde(self, tv):
        G = self._G()
        self._boyun_ciz(tv)
        robe = self._kes(tv, G['robe']); m = robe * self._kes(tv, G['wt'])
        self._boya(tv, m, self._kes(tv, G['model']), self._kes(tv, G['aci']), 6.0, seed=31, sirt=0.0)
        self._golge_kenar(tv, m)
        xl, yl = self.L(*tv.XY())
        self._kivrimlar(tv, m * smooth(self.g['N'][1] + 20, self.g['N'][1] + 40, yl), self.g['kivrim'])
        _sirt(tv, robe * smooth(0.02, 0.2, m), 0.13)

    def _ciz_bacaklar(self, tv):
        G = self._G()
        for a in sorted(self.g.get('ayaklar', []), key=lambda a: not a['uzak']):
            self._ayakkabi(tv, a['A'], a['aci'], uzak=a['uzak'], seed=50 + int(a['uzak']))
        for t in sorted(self.g.get('tabanlar', []), key=lambda a: not a['uzak']):
            self._taban(tv, t['d'], uzak=t['uzak'])
        robe = self._kes(tv, G['robe']); m = robe * self._kes(tv, G['wl'])
        self._boya(tv, m, self._kes(tv, G['model']), self._kes(tv, G['aci']), 6.0, seed=41, sirt=0.0)
        self._golge_kenar(tv, m)
        self._kivrimlar(tv, m, self.g['kivrim'])
        self._etek_ucu(tv, m)
        _sirt(tv, robe * smooth(0.02, 0.2, m), 0.13)

    def _ciz_kucak(self, tv):
        """Oturan figürde karından uyluğa inen kumaş dolgusu (gölgede; ön kenarı hafifçe sarkık)."""
        m = tv.maske_poly(self.W(KUCAK), titreme=0.25, seed=905); xl, yl = self.L(*tv.XY()); R = RENK
        t = np.clip(0.36 + 0.26 * smooth(36, 84, xl) + 0.10 * smooth(-46, -72, yl), 0, 1)
        self._boya(tv, m, renk_rampa(t, [R['cubbe_kk'], R['cubbe_k'], R['cubbe']], [0.0, 0.3, 0.72]), self.aci_w(math.radians(34)), 4.4, seed=44, sirt=0.0)
        self._kivrimlar(tv, m, [[(46, -58), (58, -50), (82, -43)]], guc=.8)

    def _ciz_etek(self, tv, ad):
        G = self._G()
        robe = self._kes(tv, G['robe']); m = robe * self._kes(tv, G['wl'])
        model = self._kes(tv, G['model'])
        if ad == 'uzak': model = model * 0.93
        self._boya(tv, m, model, self._kes(tv, G['aci']), 6.0, seed=42 if ad == 'uzak' else 43, sirt=0.0)
        self._golge_kenar(tv, m)
        k = [kk for kk in self.g['kivrim'] if kk[0][1] > -230]
        self._kivrimlar(tv, m, k)
        self._etek_ucu(tv, m)
        d = self._kes(tv, G['d']); on = self._kes(tv, G['on'])
        xl, yl = self.L(*tv.XY())
        # panelin arka (yakın) / ön (uzak) kenarı: öbür panele bindiği yer. Sert kesik yerine kumaşın kıvrılıp döndüğü
        # yumuşak bir oluk gölgesi; o kenarda birikme sırtı zayıf.
        kenar = smooth(0.2, 0.65, -on) if ad == 'yakin' else smooth(0.2, 0.65, on)
        oluk = smooth(9.0 * self.s, 1.5 * self.s, d) * kenar * smooth(-205, -170, yl) * smooth(-8, -22, yl)
        _koyult(tv, oluk * robe, 0.88)
        bant = _sirt_bant(tv, robe * smooth(0.02, 0.2, m))
        _sirt(tv, None, 0.15, band=bant * (1 - 0.75 * kenar * smooth(-200, -170, yl)))

    def _etek_ucu(self, tv, m):
        """Etek ucunda içe kıvrılmış kenar: ışığı alan ince açık bant, altında koyu dikiş gölgesi."""
        G = self._G()
        b = self._kes(tv, G['alt_kenar']) * m
        b = cv2.GaussianBlur(b, (0, 0), 0.6 * tv.olcek)
        tv.rgb = np.clip(tv.rgb.astype(np.float32) * (1 + 0.16 * b[..., None]), 0, 255).astype(np.uint8)

    def _ciz_diz(self, tv, ad):
        """Adımda dizin eteği ittiği şişkinlik: panelin ön kenarında, içe doğru yumuşakça panele karışan mercek.
        durum() bunu adımın evresine göre ön kenardan dışa doğru açar (sx) ya da kapatır."""
        G = self._G()
        xw, yw = tv.XY(); xl, yl = self.L(xw, yw)
        ky, kx = self._on_kenar()
        ex = np.interp(yl, ky, kx)
        y0, y1, B, yk = -194.0, -62.0, 9.0, -128.0
        tt = np.clip((yl - y0) / (y1 - y0), 0, 1)
        prof = B * np.clip(np.sin(np.pi * tt), 0, 1) ** 1.2 * (1 + 0.18 * np.sin(np.pi * (tt - 0.5)))
        dis = ex + prof
        aa = 0.6 / self.s
        m = smooth(dis + aa, dis - aa, xl) * smooth(y0, y0 + 14, yl) * smooth(y1, y1 - 14, yl)
        ic = smooth(ex - 13.0, ex - 4.0, xl)
        # renk: panelin ön kenar rengi (modeli 9 px içeriden örnekle), dizin üstü ışık alır, altında kumaş gölgesi
        n = int(round(9 * self.s * tv.olcek))
        model = np.roll(self._kes(tv, G['model']), n * self.yon, axis=1).astype(np.float32)
        if ad == 'uzak': model = model * 0.93
        isik = np.exp(-((yl - (yk - 14)) / 20.0) ** 2) * smooth(ex - 4, dis, xl)
        golge = np.exp(-((yl - (yk + 30)) / 16.0) ** 2) * smooth(ex - 8, ex + 2, xl)
        model = model * (1 + 0.07 * isik - 0.1 * golge)[..., None]
        self._boya(tv, m, model, self.aci_w(math.pi / 2), 5.0, seed=47 if ad == 'uzak' else 48, sirt=0.0)
        bant = smooth(dis - 1.6, dis - 0.4, xl) * m * smooth(ex, ex + 1.0, xl)
        _koyult(tv, bant, 0.86)
        tv.a = tv.a * ic

    def _ciz_etek_kivrim(self, tv, durum):
        """Adım evresiyle gelip giden yumuşak kumaş kıvrımları (yakın panelde). Çizgi değil, guaj gölge şeridi: geniş,
        yumuşak kenarlı koyu oluk ve ışık tarafında dar açık sırt. Diz önde: dizden etek arkasına çekme;
        bacak geride: baldırın arkasından öne-aşağı dökülme."""
        G = self._G(); R = RENK
        robe = self._kes(tv, G['robe']) * self._kes(tv, G['wl'])
        ic = cv2.erode((robe > 0.5).astype(np.uint8), np.ones((int(6 * tv.olcek) | 1,) * 2, np.uint8)).astype(np.float32)
        ic = cv2.GaussianBlur(ic, (0, 0), 2.5 * tv.olcek) * robe
        if durum == 'on':
            liste = [([(38, -136), (26, -104), (8, -66), (-10, -30)], 1.0), ([(37, -98), (30, -70), (22, -38)], 0.7)]
        else:
            liste = [([(-32, -156), (-24, -114), (-12, -72), (2, -32)], 1.0), ([(-4, -122), (6, -86), (16, -50)], 0.65)]
        tv.a[:] = 0
        bl = lambda m, r: cv2.GaussianBlur(m, (0, 0), r * self.s * tv.olcek)
        for pts, g in liste:
            p = bezier(np.array(pts, float), 40)
            oluk = bl(_temiz_maske(tv, self.W(p), 7.5 * self.s, uc=(0.4, 0.45), uc_min=0.1), 2.2)
            tv.duz(oluk * ic * 0.55 * g, R["cubbe_kk"] * 0.85)
            pi = p + np.array([3.6 * self.yon, -1.2])      # ışık dünyada sağ üstten: açık sırt oluğun ışık tarafında
            sirt = bl(_temiz_maske(tv, self.W(pi), 3.0 * self.s, uc=(0.45, 0.45), uc_min=0.1), 1.2)
            tv.duz(sirt * ic * 0.4 * g, R["cubbe_v"] * 1.05)

    # ---------------------------------------------------------------- ayakkabı
    def _ayakkabi(self, tv, A, aci, uzak=False, seed=0):
        R = RENK
        m = tv.maske_poly(self.W(kapali_bezier(self._ayakkabi_poly(A, aci), 70)), titreme=0.25, seed=910 + seed)
        s = _isik(tv, m, 6.5 * self.s)
        f = 0.82 if uzak else 1.0
        model = renk_rampa(s, [R['ayakkabi_k'], R['ayakkabi_k'], R['ayakkabi'], R['ayakkabi'] * 1.12, R['ayakkabi_i'] * 0.95],
                           [0.0, 0.25, 0.5, 0.86, 1.0]) * f
        self._boya(tv, m, model, self.aci_w(math.radians(aci)), 2.6, seed=60 + seed, sirt=0.1)
        sole = _dondur(np.array([(-14, 11.6), (10, 12.0), (34, 12.0), (44.6, 11.4)]), aci) + A
        isik = _dondur(np.array([(6, -5.2), (14, -3.0), (24, 0.8), (33, 2.8), (40, 4.8), (43.6, 7.4)]), aci) + A
        fu = 0.85 if uzak else 1.0
        def f():
            self._cizgi(tv, sole, 2.2, R['ayakkabi_k'] * 0.75, alfa=0.9, seed=70 + seed, incel=False)
            self._cizgi(tv, isik, 1.7, _c('#8D7864') * fu, alfa=0.72, seed=72 + seed)
        _maskeli(tv, m, f)

    def _ciz_ayakkabi_parca(self, tv, ad):
        self._ayakkabi(tv, self.g['ayaklar'][1]['A'], 0.0, uzak=(ad == 'uzak'), seed=80 + (ad == 'uzak'))

    def _taban(self, tv, d, uzak=False):
        """Diz çökmede çoraplı ayak (seccadede ayakkabı yok): topuk kalçanın altında, taban yukarı-geriye bakar, parmak ucu yuvarlak."""
        f = 0.87 if uzak else 1.0
        m = tv.maske_poly(self.W(kapali_bezier(self._taban_poly(d), 90)), titreme=0.08, seed=920 + uzak)
        s = _isik(tv, m, 11 * self.s)
        CK, CO = hexrgb('#B5AA98'), hexrgb('#D9D0C0')
        model = renk_rampa(s, [CK * 0.84, CK, CO, CO * 1.07], [0.0, 0.34, 0.62, 1.0]) * f
        self._boya(tv, m, model, self.aci_w(math.radians(157)), 2.4, seed=90 + uzak, sirt=0.05)
        def f_():       # yalnız iki yumuşak kumaş kıvrımı: bilekte ve ayak kemerinde
            self._cizgi(tv, np.array([(-41, -33), (-44.5, -21), (-42, -8)]) + d, 1.5, CK * 0.80 * f, alfa=0.42, seed=92 + uzak)
            self._cizgi(tv, np.array([(-60, -14), (-74, -9.5), (-88, -7)]) + d, 1.6, CK * 0.90 * f, alfa=0.34, seed=93 + uzak)
        _maskeli(tv, m, f_)

    # ---------------------------------------------------------------- kollar
    def _kol_parca(self, tv, S, E, W, el_aci, uzak=False, parca='hepsi', seed=0):
        R = RENK
        f = 0.86 if uzak else 1.0
        rampa = [R['cubbe_kk'], R['cubbe_k'], R['cubbe'], R['cubbe'], R['cubbe_i'], R['cubbe_v']]
        dur = [0.0, 0.2, 0.42, 0.6, 0.78, 0.95]
        xw, yw = tv.XY()
        Sw, Ew = self.W(np.array([S]))[0], self.W(np.array([E]))[0]
        rE = R_DIRSEK
        if parca in ('hepsi', 'el'):
            yumruk = self._yumruk() and not uzak
            m = tv.maske_poly(self.W(kapali_bezier(self._el_poly(W, el_aci, uzak), 80)), titreme=0.25, seed=930 + seed)
            s = _isik(tv, m, 7.0 * self.s)
            model = renk_rampa(s, [R['ten_kk'], R['ten_k'], R['ten'], R['ten'], R['ten_i']], [0.0, 0.25, 0.45, 0.62, 0.92]) * f
            self._boya(tv, m, model, self.aci_w(math.radians(el_aci)), 2.2, seed=100 + seed, sirt=0.1)
            if yumruk:
                T_ = lambda p: _dondur(p, el_aci) + W
                def f_y():
                    # başparmak: işaret parmağının üstüne kapanan dolgun bir kütle; altında yumuşak gölge çizgisi
                    self._tcizgi(tv, T_(YUMRUK_BASPARMAK + (0, 1.6)), 2.2, R['ten_k'] * f, alfa=0.45, uc=(0.35, 0.3))
                    self._tcizgi(tv, T_(YUMRUK_BASPARMAK), 1.0, R['ten_kk'] * f, alfa=0.6, uc=(0.3, 0.4))
                    self._tcizgi(tv, T_(YUMRUK_BASPARMAK + (0, -2.6)), 1.6, R['ten_i'] * 1.05 * f, alfa=0.45, uc=(0.3, 0.3))
                    # sarılı parmakların arası (asanın önünde, yatay)
                    for i, b in enumerate(YUMRUK_BOGUM):
                        self._tcizgi(tv, T_(b), 0.95, R['ten_kk'] * f, alfa=0.5 - 0.08 * i, uc=(0.35, 0.45))
                    # boğum sırtında ışık
                    self._tcizgi(tv, T_(np.array([(14.0, -11.2), (20.0, -10.0), (25.0, -7.4)])), 1.4, R['ten_i'] * 1.08 * f,
                                 alfa=0.4, uc=(0.4, 0.4))
                _maskeli(tv, m, f_y)
            else:
                def f_p():
                    self._tcizgi(tv, _dondur(EL_AYRIM * 1.08, el_aci) + W, 0.9, R['ten_kk'] * f, alfa=0.42, uc=(0.3, 0.5))
                    for q in EL_PARMAK: self._tcizgi(tv, _dondur(q * 1.08, el_aci) + W, 0.95, R['ten_kk'] * f, alfa=0.50, uc=(0.1, 0.55))
                _maskeli(tv, m, f_p)
        m_ust = tv.maske_poly(self.W(_kapsul(S, E, 17.5, rE)), titreme=0.3, seed=940 + seed)
        m_alt = tv.maske_poly(self.W(kapali_bezier(self._onkol_poly(E, W), 90)), titreme=0.3, seed=950 + seed)
        dE = np.sqrt((xw - Ew[0]) ** 2 + (yw - Ew[1]) ** 2) / self.s
        if parca in ('hepsi', 'ust'):
            m = m_ust
            # omuz kapağı gövdeyle, dirsek ucu ön kolla tek hacim gibi gölgelenir: dikiş halkası / boğum görünmez
            yakin = smooth(30.0 * self.s, 18.0 * self.s, np.sqrt((xw - Sw[0]) ** 2 + (yw - Sw[1]) ** 2))
            govde_m = self._kes(tv, self._G()['robe']) * yakin
            dirsek = smooth(34.0, 20.0, dE)
            s = _isik(tv, np.maximum.reduce([m, govde_m, m_alt * dirsek]), 13 * self.s)
            model = renk_rampa(s, rampa, dur) * f
            self._boya(tv, m, model, self.aci_w(math.atan2(E[1] - S[1], E[0] - S[0])), 4.2, seed=110 + seed, sirt=0.0)
            self._kol_kenar(tv, m, uzak, haric=np.maximum(yakin, smooth(rE + 6, rE - 2, dE)))
            if not uzak:
                # gövdenin önüne binen ön kenar: ışığa baksa da ince koyu kontur (üst kol gövdeye karışmaz, okunur)
                dd, nx_, _ = _kenar_alani(tv, m, 4.0)
                robe_m = self._kes(tv, self._G()['robe'])
                kont = (smooth(2.4 * self.s, 0.5 * self.s, dd) * smooth(0.1, 0.55, nx_ * self.yon) * robe_m * (1 - yakin)
                        * smooth(rE - 2, rE + 8, dE) * m)
                _koyult(tv, kont, 1 - 0.35)
            _sirt(tv, None, 0.11, band=_sirt_bant(tv, np.maximum(m, govde_m)) * yakin * m)
            d = (E - S) / np.linalg.norm(E - S); nr = np.array([-d[1], d[0]])
            k1 = [E - 30 * d - 10 * nr, E - 16 * d - 3 * nr, E - 6 * d + 6 * nr]
            k2 = [E - 18 * d - 12 * nr, E - 8 * d - 5 * nr, E + 1 * d + 3 * nr]
            self._kivrimlar(tv, m, [k1, k2])
        if parca in ('hepsi', 'alt'):
            m = m_alt
            ust_yakin = m_ust * smooth(30.0, 18.0, dE)
            s = _isik(tv, np.maximum(m, ust_yakin), 12 * self.s)
            model = renk_rampa(s, rampa, dur) * f
            d = (W - E) / np.linalg.norm(W - E); nr = np.array([-d[1], d[0]])
            self._boya(tv, m, model, self.aci_w(math.atan2(d[1], d[0])), 4.2, seed=120 + seed, sirt=0.0)
            # dirsek kapağının üst kola bindiği yay: kenar sırtı/kontur yok, kenar 1 px yumuşak (gölgeleme kesintisiz)
            ic_yay = m_ust * smooth(rE + 4, rE - 3, dE)
            self._kol_kenar(tv, m, uzak, haric=ic_yay)
            # yen ağzı: kıvrılmış kenar (açık bant) ve ağız çizgisi
            Wc = W + 3.0 * d
            kenar = [Wc - 15.2 * nr - 1.0 * d, Wc - 8 * nr + 1.4 * d, Wc + 2.2 * d, Wc + 8 * nr + 1.4 * d, Wc + 15.2 * nr - 1.0 * d]
            bant = [p - 3.4 * d for p in kenar]
            def f_():
                self._cizgi(tv, bant, 3.0, R['cubbe_i'] * 1.04 * f, alfa=0.5, seed=125 + seed, incel=False)
                self._cizgi(tv, [p - 5.6 * d for p in kenar], 1.2, R['cubbe_kk'] * f, alfa=0.45, seed=126 + seed)
                self._cizgi(tv, kenar, 1.4, R['cubbe_kk'] * 0.85 * f, alfa=0.62, seed=127 + seed, incel=False)
            _maskeli(tv, m, f_)
            self._kivrimlar(tv, m, [[E + 14 * d - 8 * nr, E + 34 * d - 10 * nr, Wc - 9 * d - 12 * nr],
                                    [E + 22 * d + 5 * nr, E + 42 * d + 7 * nr, Wc - 10 * d + 9 * nr]])
            yum = cv2.GaussianBlur(m, (0, 0), 1.0 * tv.olcek)
            tv.a = tv.a * (1 - ic_yay) + np.minimum(tv.a, yum) * ic_yay

    def _kol_kenar(self, tv, m, uzak, haric):
        """Kolu cübbe içinde ayırır: ışığa sırtı dönük kenarda koyu gölge bandı + ince koyu kontur, ışık kenarında
        dar açık sırt. haric: kenar işlenmeyecek bölge (omuz bağlantısı, dirsek bindirmesi)."""
        R = RENK
        d, nx, ny = _kenar_alani(tv, m, 4.0)
        bak = nx * _ISIK2[0] + ny * _ISIK2[1]           # +: kenar ışığa bakar
        h = np.clip(1 - haric, 0, 1) * m
        g = 0.62 if uzak else 1.0
        golge = smooth(5.0 * self.s, 1.0 * self.s, d) * smooth(0.05, -0.55, bak) * h
        _koyult(tv, golge, 1 - 0.26 * g)
        kontur = smooth(1.5 * self.s, 0.3 * self.s, d) * h
        _koyult(tv, kontur, 1 - 0.3 * g)
        isik = smooth(3.2 * self.s, 1.6 * self.s, d) * smooth(1.0 * self.s, 1.8 * self.s, d) * smooth(0.25, 0.75, bak) * h
        tv.rgb = np.clip(tv.rgb.astype(np.float32) * (1 + 0.09 * g * isik[..., None]), 0, 255).astype(np.uint8)

    def _ciz_kol_golge(self, tv):
        """Kaldır pozunda ön kolun (ve elin) cübbeye ve üst kola düşen yumuşak gölgesi: ışık sağ üstten, gölge sola-aşağı
        8 px kayık. Gövdeye bağlı durağan katman; durum() kol kaldır pozuna yaklaştıkça görünür kılar (kol yüzmez)."""
        G = self._G(); R = RENK
        Ek, Wk, ek = self._kaldir_geo()
        def golge(o_, bl):
            off = np.array([-o_ * self.s, o_ * self.s])                # dünya: sola-aşağı
            m_ = tv.maske_poly(self.W(kapali_bezier(self._onkol_poly(Ek, Wk), 90)) + off, titreme=0.0, seed=1501)
            m_ = np.maximum(m_, tv.maske_poly(self.W(kapali_bezier(self._el_poly(Wk, ek), 60)) + off, titreme=0.0, seed=1502))
            return cv2.GaussianBlur(m_, (0, 0), bl * self.s * tv.olcek)
        m = np.clip(0.8 * golge(10.0, 3.5) + 0.5 * golge(3.5, 1.6), 0, 1)     # yumuşak düşen gölge + kola yakın temas
        zemin = np.maximum(self._kes(tv, G['robe']), tv.maske_poly(self.W(_kapsul(self.g['S'], Ek, 17.5, R_DIRSEK)), titreme=0.0))
        # bilekten uca doğru incelir (dirsekte koyu, el tarafında hafif: cübbe kenarının ötesine taşmaz)
        xw, yw = tv.XY(); Ew = self.W(np.array([Ek]))[0]; Ww = self.W(np.array([Wk]))[0]
        u = np.clip(((xw - Ew[0]) * (Ww[0] - Ew[0]) + (yw - Ew[1]) * (Ww[1] - Ew[1])) / max(1e-6, np.sum((Ww - Ew) ** 2)), 0, 1.4)
        tv.duz((m * zemin * 0.5 * (1 - 0.3 * u)).astype(np.float32), R['cubbe_kk'] * 0.6)

    def _ciz_dirsek_kivrim(self, tv):
        """Dirsek bükülünce yen içte (dirseğin iç tarafında, ön kolun üst kola dönük kenarında) toplanır: kısa iki
        kumaş kıvrımı. durum() bükümle görünür kılar."""
        k = self.g['kol']; E, W = k['E'], k['W']
        d = (W - E) / np.linalg.norm(W - E); nr = np.array([-d[1], d[0]])
        m = tv.maske_poly(self.W(kapali_bezier(self._onkol_poly(E, W), 90)), titreme=0.0, seed=1511)
        m = cv2.erode(m, np.ones((3, 3), np.uint8))
        # iç kenarı saran hilal kıvrım (kumaşın dirsekte toplandığı yer) ve ardında daha küçük ikincisi
        liste = [[E - 1.0 * d - 12.6 * nr, E + 4.0 * d - 9.8 * nr, E + 10.0 * d - 9.6 * nr, E + 14.5 * d - 12.4 * nr],
                 [E + 13.0 * d - 13.6 * nr, E + 17.0 * d - 11.4 * nr, E + 21.0 * d - 12.8 * nr]]
        self._kivrimlar(tv, m, liste, guc=1.15)

    def _ciz_kol_ust(self, tv):
        k = self.g['kol']; self._kol_parca(tv, k['S'], k['E'], k['W'], k['el'], parca='ust', seed=1)

    def _ciz_kol_alt(self, tv):
        k = self.g['kol']; self._kol_parca(tv, k['S'], k['E'], k['W'], k['el'], parca='alt', seed=2)

    def _ciz_el(self, tv):
        k = self.g['kol']; self._kol_parca(tv, k['S'], k['E'], k['W'], k['el'], parca='el', seed=3)

    def _ciz_kol_alt_dik(self, tv):
        _, _, Sy, Ey, Wy, ey = _yuzde_geo(self.g, self.yas == 'ihtiyar')
        self._kol_parca(tv, Sy, Ey, Wy, ey, parca='alt', seed=2)

    def _ciz_el_dik(self, tv):
        _, _, Sy, Ey, Wy, ey = _yuzde_geo(self.g, self.yas == 'ihtiyar')
        self._kol_parca(tv, Sy, Ey, Wy, ey, parca='el', seed=3)

    def _ciz_kol_uzak(self, tv):
        k = self.g['kol_uzak']
        for p in ('ust', 'el', 'alt'):
            self._kol_parca(tv, k['S'], k['E'], k['W'], k['el'], uzak=True, parca=p, seed=7)

    # ---------------------------------------------------------------- baş
    def _ciz_bas(self, tv):
        R = RENK; ih = self.yas == 'ihtiyar'
        sk, sl, so, si = SAC[self.yas]
        T = lambda p: self.W(self.bas_T(np.asarray(p, float)))
        ba = math.radians(self.g['bas_aci'])
        m_yuz = tv.maske_poly(T(kapali_bezier(YUZ, 160)), titreme=0.22, frek=0.05, seed=971)
        m_tak = tv.maske_poly(T(kapali_bezier(TAKKE, 120)), titreme=0.22, frek=0.05, seed=972)
        kafa = np.maximum(m_yuz, m_tak)
        s = _isik(tv, kafa, 16 * self.s, 0.34)
        xw, yw = tv.XY()
        cxw = self.W(self.g['N'])[0]
        s = np.clip(s + 0.05 * np.clip((xw - cxw) / (30 * self.s), -1, 1), 0, 1)
        # ten
        model = renk_rampa(s, [R['ten_kk'], R['ten_k'], R['ten'], R['ten'], R['ten_i']], [0.0, 0.27, 0.46, 0.64, 0.92])
        yanak = np.exp(-(((xw - T([(12.5, -11)])[0, 0]) ** 2 + (yw - T([(12.5, -11)])[0, 1]) ** 2) / (2 * (5.5 * self.s) ** 2)))
        model = mix(model, R['yanak'], (0.18 * yanak)[..., None])
        self._boya(tv, m_yuz, model, self.aci_w(ba + math.pi / 2), 2.4, seed=131, sirt=0.07, jit=0.016)
        # saç (arkada, takke altında; enseye kadar)
        m_sac = tv.maske_poly(T(kapali_bezier(SAC_ARKA_I if ih else SAC_ARKA_G, 90)), titreme=0.3, seed=973) * m_yuz
        model_s = renk_rampa(s, [sk, sl, so, so, si], [0.0, 0.25, 0.48, 0.64, 0.94])
        self._boya(tv, m_sac, model_s, self.aci_w(ba + math.pi / 2 + 0.25), 1.9, seed=132, sirt=0.05, uzun=3.6)
        # kulak
        m_k = tv.maske_poly(T(kapali_bezier(KULAK, 60)), titreme=0.15, seed=974)
        sk_ = _isik(tv, m_k, 4 * self.s)
        model_k = renk_rampa(sk_, [R['ten_kk'], R['ten_k'], R['ten'], R['ten_i']], [0.05, 0.35, 0.62, 0.95])
        self._boya(tv, m_k, model_k, self.aci_w(ba + math.pi / 2), 1.6, seed=133, sirt=0.1)
        _maskeli(tv, m_k, lambda: self._tcizgi(tv, self.bas_T(np.array([(-6, -20.6), (-10.2, -19), (-10.4, -12.6), (-7.6, -9.4)])),
                                                1.2, R['ten_kk'] * 0.9, alfa=0.7))
        # sakal (hacmi kendi + başın kubbe ışığı)
        m_sk = tv.maske_poly(T(kapali_bezier(SAKAL_I if ih else SAKAL_G, 180)), titreme=0.3, frek=0.07, seed=975)
        s2 = _isik(tv, m_sk, (12 if ih else 7) * self.s, 0.42)
        s2 = np.clip(0.6 * s2 + 0.4 * s, 0, 1)
        model_b = renk_rampa(s2, [sk, sl, so, so, si], [0.0, 0.24, 0.46, 0.62, 0.92])
        self._boya(tv, m_sk, model_b, self.aci_w(ba + math.pi / 2 - 0.12), 1.9 if ih else 1.4, seed=135, sirt=0.06, uzun=3.6)
        if ih:   # sakal akışı: yumuşak, seyrek teller (koyu oluk + açık sırt), yeni hacmi izler
            def f():
                for i, t in enumerate(SAKAL_I_TEL):
                    t = np.array(t, float)
                    self._cizgi(tv, self.bas_T(t), 1.1, sl * 0.95, alfa=0.3, seed=140 + i)
                    tt = t.copy(); tt[:, 0] += 1.7
                    self._cizgi(tv, self.bas_T(tt), 0.95, si * 1.03, alfa=0.32, seed=150 + i)
            _maskeli(tv, m_sk, f)
            # sakalın alt yuvarlağında hafif kendi gölgesi (hacim), çene altında
            q = self.bas_T(np.array([(9.0, 44.0)]))[0]; qw = self.W(np.array([q]))[0]
            alt = np.exp(-(((xw - qw[0]) ** 2 + (yw - qw[1]) ** 2) / (2 * (9.0 * self.s) ** 2)))
            _koyult(tv, alt * m_sk * 0.8, 0.9)
        # bıyık (ağzı örter)
        if ih:
            m_b = tv.maske_poly(T(kapali_bezier(BIYIK_I, 60)), titreme=0.2, seed=976)
            s3 = np.clip(0.5 * _isik(tv, m_b, 3.5 * self.s) + 0.5 * s2, 0, 1)
            self._boya(tv, m_b, renk_rampa(s3, [sl, so, si, si * 1.04], [0.05, 0.4, 0.75, 1.0]), self.aci_w(ba + 0.25), 1.4,
                       seed=137, sirt=0.08, uzun=3.0)
        else:   # kısa sakal: ışık tarafında kısa açık teller, ağız çizgisi
            tel = [[(6, -15), (8.5, -9), (9.5, -3)], [(11, -10.5), (14, -5.5), (15, 0)], [(16.5, 0), (18.5, 5), (17.5, 9)],
                   [(20.5, -1), (21.5, 3.5), (20.5, 7)], [(2, -6), (4.5, 1), (5, 7)], [(10.5, 3), (12, 8), (11.5, 11)]]
            def f():
                for i, t in enumerate(tel):
                    self._cizgi(tv, self.bas_T(np.array(t, float)), 0.95, si * 1.05, alfa=0.38, seed=140 + i)
                self._tcizgi(tv, self.bas_T(np.array([(16.6, -4.4), (20, -3.8), (22.4, -4.2)])), 1.0, sk, alfa=0.6)
            _maskeli(tv, m_sk, f)
            tel2 = [[(-26, -26), (-27, -16), (-25, -8)], [(-20, -28), (-21, -18), (-19, -8)], [(-14.5, -30), (-15.5, -24)]]
            _maskeli(tv, m_sac, lambda: [self._cizgi(tv, self.bas_T(np.array(t, float)), 0.95, si * 1.05, alfa=0.3, seed=180 + i)
                                         for i, t in enumerate(tel2)])
        # takke kenarının alına/saça düşen ince gölgesi
        _maskeli(tv, np.maximum(m_yuz, m_sk), lambda: self._cizgi(tv, self.bas_T(TAKKE_ALT + (0, 1.6)), 2.6, R['ten_kk'] * 0.7,
                                                                 alfa=0.3, seed=160, incel=False))
        # kaş (temiz çizgi) ve burun kanadı; göz ayrı katmanda (goz_acik / goz_kapali)
        if ih:
            kas = np.array([(9.2, -23.6), (12.6, -25.7), (16.6, -26.0), (20.4, -24.6)])
            self._tcizgi(tv, self.bas_T(kas + (0.2, 1.3)), 1.5, R['ten_kk'] * 0.85, alfa=0.35, uc=(0.4, 0.4))
            self._tcizgi(tv, self.bas_T(kas + (0, 0.5)), 2.5, sl * 0.92, alfa=0.85, uc=(0.25, 0.45), uc_min=0.45)
            self._tcizgi(tv, self.bas_T(kas + (0.3, -0.2)), 1.5, si * 1.0, alfa=0.85, uc=(0.3, 0.5))
        else:
            self._tcizgi(tv, self.bas_T(np.array([(10.2, -24.0), (12.8, -25.3), (16.0, -25.7), (19.6, -24.9)])), 1.85, so * 0.92,
                         alfa=0.95, uc=(0.2, 0.5), uc_min=0.4)
        self._tcizgi(tv, self.bas_T(np.array([(21.2, -10.8), (22.9, -9.4), (24.4, -9.9)])), 0.95, R['ten_kk'] * 0.85, alfa=0.5)
        # takke: başın kubbe ışığıyla; alt kenarda ince dikiş
        model_t = renk_rampa(s, [R['takke_kk'], R['takke_k'], R['takke'], R['takke'], R['takke_i']], [0.0, 0.28, 0.5, 0.7, 0.95])
        self._boya(tv, m_tak, model_t, self.aci_w(ba + 0.05), 2.4, seed=136, sirt=0.07, jit=0.012)
        _maskeli(tv, m_tak, lambda: self._cizgi(tv, self.bas_T(TAKKE_ALT + (0, -2.4)), 0.8, R['takke_k'] * 0.95, alfa=0.7,
                                                seed=170, incel=False))

    def _ciz_goz(self, tv, kapali):
        """Göz: açık = ağır üst kapak çizgisi + altında küçük koyu bebek; kapalı = aşağı kavisli kapak çizgisi.
        Temiz (titremesiz, eni sürekli) çizgilerle."""
        R = RENK; ih = self.yas == 'ihtiyar'
        B = lambda p: self.bas_T(np.array(p, float))
        if ih:
            if kapali:
                self._tcizgi(tv, B([(10.8, -20.6), (13.4, -19.2), (16.8, -19.7)]), 1.45, R['goz'], alfa=0.88, uc=(0.3, 0.4))
                self._tcizgi(tv, B([(11.6, -18.0), (14.0, -17.2), (16.0, -17.5)]), 0.8, R['ten_kk'], alfa=0.3)
            else:
                self._tcizgi(tv, B([(10.6, -20.4), (13.0, -21.9), (15.8, -21.9), (17.6, -20.9)]), 1.65, R['goz'], alfa=0.92,
                             uc=(0.3, 0.3), uc_min=0.4)
                _temiz_nokta(tv, self.W(B([(15.1, -20.15)]))[0], 1.2 * self.s, R['goz'], alfa=0.95)
                self._tcizgi(tv, B([(12.4, -18.1), (14.6, -17.7), (16.4, -18.1)]), 0.75, R['ten_kk'], alfa=0.32)
            self._tcizgi(tv, B([(9.6, -20.0), (8.0, -20.9)]), 0.7, R['ten_kk'], alfa=0.4, uc=(0.1, 0.5))   # kaz ayağı
        else:
            if kapali:
                self._tcizgi(tv, B([(12.0, -20.4), (14.6, -19.3), (17.2, -19.9)]), 1.25, R['goz'], alfa=0.88, uc=(0.3, 0.4))
            else:
                self._tcizgi(tv, B([(12.4, -21.1), (14.8, -22.1), (17.2, -21.5)]), 1.15, R['goz'], alfa=0.85, uc=(0.25, 0.3))
                _temiz_nokta(tv, self.W(B([(15.2, -20.35)]))[0], 1.45 * self.s, R['goz'], alfa=0.97)

    # ---------------------------------------------------------------- sepet, asa, tohum, gölge, kaya
    def _ciz_sepet(self, tv):
        R = RENK
        G = self._tutus()
        Lp = lambda p: self.W(np.asarray(p, float) + G)
        dolu = self.sec.get('sepet_dolu')
        cx, cy, rx, ry = 0.0, 34.4, 37.6, 3.9
        th = np.linspace(0, 2 * np.pi, 140, endpoint=False)
        elips = np.stack([cx + rx * np.cos(th), cy + ry * np.sin(th)], 1)
        rng = np.random.default_rng(31)
        # 1) iç: arka ağız elipsi ve koyu iç yüz (boşken görünür)
        m_ic = tv.maske_poly(Lp(elips), titreme=0.1, seed=981)
        xw, yw = tv.XY(); c = Lp([(0, 0)])[0]
        u = np.clip((xw - c[0]) / (rx * self.s), -1, 1)
        model_ic = mix(R['sepet_ic'] * 0.8, R['sepet_k'] * 0.82, smooth(-0.9, 1.0, u)[..., None])
        tv.boya(m_ic, model_ic, aci=0.0, boylar=((1.6 * self.s, 6 * self.s, 1.0),), jit=0.02, kenar_sirt=0.0, seed=187)
        ust = elips[(np.sin(th) < 0.15)]
        ust = ust[np.argsort(ust[:, 0])]
        tv.cizgi(self.W(ust + G), 4.6 * self.s, R['sepet_k'] * 0.9, incel=False, seed=188)
        tv.cizgi(self.W(ust + G + (0, -0.7)), 2.4 * self.s, R['sepet'] * 0.95, alfa=0.9, incel=False, seed=189)
        # 2) sap (iki tonlu kalın şerit; uçları ağız kenarının yanlarından içeri girer)
        sap = np.array([(-30, 35), (-28.6, 18), (-17.5, 4), (0, -1.5), (17.5, 4), (28.6, 18), (30, 35)])
        tv.cizgi(self.W(bezier(sap + G, 60)), 6.4 * self.s, R['sepet_k'], incel=False, seed=181)
        tv.cizgi(self.W(bezier(sap + G + (0.6, -0.8), 60)), 3.6 * self.s, R['sepet'], incel=False, seed=182)
        tv.cizgi(self.W(bezier(sap + G + (1.0, -1.4), 60)), 1.4 * self.s, R['sepet_i'], alfa=0.8, incel=False, seed=183)
        for i, y in enumerate((6, 16, 26)):   # sapın sarım izleri
            for sx in (-1, 1):
                xx_ = sx * (17.5 + (28.6 - 17.5) * (y - 4) / 14.0) if y < 18 else sx * 28.8
                tv.cizgi(self.W(np.array([(xx_ - 2.2, y - 1.8), (xx_ + 2.2, y + 1.8)]) + G), 1.0 * self.s, R['sepet_k'] * 0.8,
                         alfa=0.55, seed=190 + i * 2 + (sx > 0))
        if dolu:
            self._meyveler(tv, G)
        # 3) gövde (ön duvar): üst kenar ağız elipsinin ön yayı
        prof_y = np.array([34.4, 52, 70, 79, 81.2]); prof_w = np.array([37.6, 34.6, 28.0, 17.0, 0.0])
        on_yay = [(rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(math.pi, 0, 40)]
        govde = np.array(on_yay + [(34.6, 52), (28, 70), (17, 79), (0, 81.2), (-17, 79), (-28, 70), (-34.6, 52)])
        m = tv.maske_poly(Lp(govde), titreme=0.25, seed=980)
        s = _isik(tv, m, 18 * self.s, 0.45)
        yl = (yw - self.y) / self.s
        s = np.clip(s + 0.12 * u - 0.25 * smooth(G[1] + 52, G[1] + 82, yl), 0, 1)
        model = renk_rampa(s, [R['sepet_k'] * 0.85, R['sepet_k'], R['sepet'], R['sepet_i'], R['sepet_v']], [0.0, 0.25, 0.5, 0.75, 0.97])
        self._boya(tv, m, model, self.aci_w(0.0), 2.6, seed=184, sirt=0.1)
        # örgü: sıralar gövde eğrisini izler (ön yaylar; alttaki halkalar daha açık), dikmeler eğri boyunca daralır;
        # çentiklerin boyu, açısı ve tonu değişir; ışık tarafında daha açık
        def orgu():
            for k_, tk in enumerate(np.linspace(-1.32, 1.32, 11)):
                ys = np.linspace(cy + 1.0, 79.0, 16)
                ws = np.interp(ys, prof_y, prof_w) - 1.0
                p = np.stack([ws * math.sin(tk), ys + (ry + 0.06 * (ys - cy)) * math.cos(tk)], 1)
                tv.cizgi(self.W(bezier(p + G, 20)), 1.1 * self.s, R['sepet_k'] * 0.75, alfa=0.3 + 0.1 * rng.random(), seed=1500 + k_)
            for i, y0 in enumerate(np.arange(40.5, 78.5, 5.1)):
                w = float(np.interp(y0, prof_y, prof_w)) - 1.2
                ryi = ry + 0.06 * (y0 - cy)
                tt = np.linspace(-np.pi / 2, np.pi / 2, 60)
                ara = np.stack([w * np.sin(tt), y0 + 2.6 + ryi * np.cos(tt)], 1)
                tv.cizgi(self.W(ara + G), 0.95 * self.s, R['sepet_k'] * 0.62, alfa=0.5, incel=True, seed=1900 + i)
                nk = 10
                for j in range(nk):
                    t0 = -np.pi / 2 + (j + 0.5 * (i % 2) + 0.25 + 0.2 * rng.random()) * np.pi / nk
                    if abs(t0) > np.pi / 2 - 0.12: continue
                    x = w * math.sin(t0); y = y0 + ryi * math.cos(t0)
                    kis = math.cos(t0) ** 0.7
                    boy = (4.6 + 1.6 * rng.random()) * kis
                    a = math.radians((32 + 10 * rng.random()) * (1 if i % 2 else -1))
                    ton = mix(R['sepet_v'], R['sepet_i'], rng.random() * 0.7) * (0.86 + 0.14 * (0.5 + 0.5 * math.sin(t0)))
                    p = np.array([(x - boy / 2 * math.cos(a) * kis, y - boy / 2 * math.sin(a)), (x + boy / 2 * math.cos(a) * kis, y + boy / 2 * math.sin(a))])
                    tv.cizgi(self.W(p + G), (1.7 + 0.5 * rng.random()) * self.s, ton, alfa=0.55 + 0.25 * rng.random(), incel=True,
                             seed=int(1000 + i * 37 + j))
        _maskeli(tv, m, orgu)
        # 4) ön ağız kenarı (sarılmış kalın çember) ve sarım çentikleri
        on = np.array(on_yay)
        tv.cizgi(self.W(on + G), 5.6 * self.s, R['sepet_k'], incel=False, seed=185)
        tv.cizgi(self.W(on + G + (0, -0.9)), 3.2 * self.s, R['sepet_i'], incel=False, seed=186)
        for k_, t in enumerate(np.linspace(math.pi - 0.15, 0.15, 15)):
            x = rx * math.cos(t); y = cy + ry * math.sin(t)
            kis = max(0.35, math.sin(t))
            p = np.array([(x - 1.5 * kis, y + 2.4), (x + 1.5 * kis, y - 2.4)]) + G
            tv.cizgi(self.W(p), 1.1 * self.s, R['sepet_k'] * 0.9, alfa=0.55 + 0.2 * rng.random(), seed=1700 + k_)

    def _meyveler(self, tv, G):
        renk = ['#C9432B', '#DB5A2E', '#E8752F', '#F09440', '#D24A2C']
        mey = [(-27, 30, 9.5), (-12, 25, 12), (8, 23.5, 12.5), (25, 28, 10.5), (-1, 31, 10), (31, 33, 7.5)]
        for i, (x, y, a) in enumerate([(-2, 13, -0.6), (16, 14, 0.5), (-20, 18, -1.0)]):
            lp = np.array([(0, 0), (7, -3.2), (14, 0), (7, 3.2)])
            lp = _dondur(lp, math.degrees(a)) + (x, y) + G
            mm = tv.maske_poly(self.W(kapali_bezier(lp, 30)), titreme=0.1, seed=990 + i)
            tv.boya(mm, yatay_isik_w(tv, self.W(lp)[:, 0].min(), self.W(lp)[:, 0].max(), '#3F7540', '#6FA25A'), aci=0.3,
                    boylar=((1.8 * self.s, 5 * self.s, 1.0),), jit=0.02, kenar_sirt=0.08, seed=200 + i)
        for i, (x, y, r) in enumerate(mey):
            c = self.W(np.array([(x, y)]) + G)[0]
            mm = tv.maske_daireler([(c[0], c[1], r * self.s)])
            s = _isik(tv, mm, r * self.s * 0.9, 0.3)
            col = hexrgb(renk[i % len(renk)])
            model = renk_rampa(s, [col * 0.55, col * 0.78, col, col * 1.08 + 12, np.minimum(col * 1.15 + 40, 255)], [0.0, 0.25, 0.5, 0.78, 1.0])
            tv.boya(mm, model, aci=self.aci_w(0.6), boylar=((2.2 * self.s, 5 * self.s, 1.0), (1.4 * self.s, 3.4 * self.s, 0.7)),
                    jit=0.015, kenar_sirt=0.1, seed=210 + i)
            hl = self.W(np.array([(x + 0.28 * r, y - 0.42 * r)]) + G)[0]
            tv.duz(cv2.GaussianBlur(tv.maske_daireler([(hl[0], hl[1], 0.17 * r * self.s)]), (0, 0), 0.6 * tv.olcek) * 0.7, np.array([255, 236, 210.]))
            tv.cizgi(self.W(np.array([(x - 0.1 * r, y - 0.9 * r), (x - 0.25 * r, y - 1.25 * r)]) + G), 1.1 * self.s, hexrgb('#5A3E26'),
                     incel=False, seed=220 + i)

    def _ciz_asa(self, tv):
        """Asa (figur_arka ile aynı tasarım): hafif eğri, uca doğru incelen, budaklı; tepesi yuvarlak topuz."""
        R = RENK
        T, Gp, top = self._asa_geo()
        v = top - T; L = np.linalg.norm(v); d = v / L; nr = np.array([-d[1], d[0]])
        n = 40; sol, sag = [], []
        for i in range(n + 1):
            t = i / n
            c = T + v * t + nr * 1.0 * math.sin(t * 6.5 + 0.6)
            r = 3.3 + 0.6 * t + 0.3 * math.sin(t * 21)
            sol.append(c - nr * r); sag.append(c + nr * r)
        tepe = [top + d * 3.0 - nr * 4.4, top + d * 6.4 - nr * 2.2, top + d * 7.4 + nr * 0.8, top + d * 5.4 + nr * 4.2, top + d * 1.0 + nr * 4.6]
        k = np.array(sol + tepe + sag[::-1])
        m = tv.maske_poly(self.W(k), titreme=0.12, seed=1201)
        s = _isik(tv, m, 2.8 * self.s, 0.3)
        model = _ton(s, [R['asa_k'] * 0.82, R['asa_k'], R['asa'], R['asa_i']], [0.28, 0.5, 0.78], d=0.04)
        xl, yl = self.L(*tv.XY())
        model = model * (1 - 0.18 * smooth(self.g['zemin'] - 10, self.g['zemin'], yl))[..., None]   # uçta toprak
        a = math.atan2(d[1], d[0])
        tv.boya(m, model, aci=self.aci_w(a), boylar=((1.8 * self.s, 11 * self.s, 1.0),), jit=0.02, aci_jit=0.04, kenar_sirt=0.14, seed=1203)
        def budak():
            for t, sg in ((0.3, 1), (0.56, -1), (0.8, 1)):
                c = T + v * t + nr * 1.0 * math.sin(t * 6.5 + 0.6)
                p = [c - d * 2.8 - nr * 1.8 * sg, c + nr * 1.5 * sg, c + d * 2.8 - nr * 1.1 * sg]
                self._cizgi(tv, np.array(p), 1.1, R['asa_k'] * 0.78, alfa=0.55, seed=1210 + int(10 * t))
        _maskeli(tv, m, budak)

    def _ciz_tohum(self, tv):
        p = self.parcalar_d['tohum'].pivot
        a = self.g['kol']['el']
        sh = _dondur(np.array([(-4.6, 0), (-1.6, -3.0), (3.0, -2.4), (4.8, 0), (3.0, 2.4), (-1.6, 2.8)]), a + 30) + p
        m = tv.maske_poly(self.W(kapali_bezier(sh, 30)), titreme=0.05, seed=995)
        s = _isik(tv, m, 2.6 * self.s)
        tv.boya(m, renk_rampa(s, ['#5A3B22', '#8A6136', '#B88B52', '#D8B27A'], [0.1, 0.45, 0.78, 1.0]), aci=0.0,
                boylar=((1.2 * self.s, 2.8 * self.s, 1.0),), jit=0.01, kenar_sirt=0.12, seed=230)

    def _ciz_golge(self, tv):
        gx, gy, gw, gh = self.g['golge']
        if self.gorunum in ('yan_ayakta', 'yan_yuruyen'):       # güneş sağ üstte: gölge yön ne olursa olsun dünyada sola uzar
            xw, yw = tv.XY(); u = (xw - self.x) / self.s; v = (yw - self.y) / self.s
            q = np.clip((26.0 - u) / 172.0, 0, 1)               # 0 ayak ucu .. 1 gölgenin ucu
            uz = smooth(34.0, 4.0, u) * (1 - smooth(0.55, 1.0, q)) * np.exp(-np.abs((v - 2.0) / (8.5 + 1.5 * q)) ** 2.6)
            tm = np.exp(-(((u - 12.0 * self.yon) / 50.0) ** 4 + ((v - 1.0) / 4.6) ** 2))
            tv.duz((np.clip(np.maximum(0.42 * uz, 0.50 * tm), 0, 1)).astype(np.float32), hexrgb('#1E231A')); return
        c = self.W(np.array([(gx, gy)]))[0]
        xw, yw = tv.XY()
        cx = c[0] - 10 * self.s     # ışık sağdan: gölge dünyada sola kayık
        u = (xw - cx) / (gw * self.s); v = (yw - c[1]) / (gh * self.s)
        u = np.where(u < 0, u * 0.82, u * 1.15)
        m = np.exp(-(u ** 2 + v ** 2) * 1.6)
        m = np.clip((m - 0.05) / 0.95, 0, 1) * 0.5
        tv.duz(m.astype(np.float32), hexrgb('#2A2219'))

    def _ciz_kaya(self, tv):
        """figur_arka.kaya_ciz ile aynı faset tasarım: düz üstlü, iri kaya; üst yüz dar bir şerit olarak görünür.
        Işık dünyada hep sağ üstten: kayanın biçimi ve yüz tonları aynalanmaz, yalnız figüre göre yeri aynalanır."""
        R = RENK
        k = self.g['kaya']; a, b = k['a'], k['b']
        cw = self.W(np.array([(k['xc'], 0.0)]))[0]
        s = self.s
        def K(p):
            p = np.asarray(p, float).copy()
            p[:, 1] = np.where(p[:, 1] < 0, p[:, 1] * b, p[:, 1])
            return np.stack([cw[0] + s * a * p[:, 0], cw[1] - s * p[:, 1]], 1)
        sil = [(-114, -64.5), (-123, -56), (-125, -44), (-120, -32), (-110, -19), (-96, -6), (-74, 2.5), (-40, 7), (0, 8.6), (40, 8.4),
               (74, 6.4), (98, 1.6), (112, -6), (120, -17), (124, -32), (123, -48), (116, -60), (98, -65), (40, -66), (-30, -65.6), (-90, -65.2)]
        ust = [(-96, -6), (-74, 2.5), (-40, 7), (0, 8.6), (40, 8.4), (74, 6.4), (98, 1.6), (112, -6), (104, -10.6), (70, -9.4), (20, -8.6),
               (-30, -9.4), (-70, -11), (-92, -13)]
        sag = [(112, -6), (120, -17), (124, -32), (123, -48), (116, -60), (104, -65), (98, -46), (100, -26), (104, -10.6)]
        sol = [(-96, -6), (-92, -13), (-100, -24), (-108, -38), (-112, -52), (-114, -64.5), (-123, -56), (-125, -44), (-120, -32), (-110, -19)]
        onsol = [(-92, -13), (-70, -11), (-30, -9.4), (-16, -9.2), (-12, -34), (-4, -66), (-114, -64.5), (-112, -52), (-108, -38), (-100, -24)]
        # figur_arka'daki küçük kırık yüz (yonga) yan görünümde çizilmez: yandan kaya geniş görünür, ön yüzün ortasında tek
        # başına kalan açık bir yama etiket gibi okunuyordu. Ön yüzü faset bölümleri ve çatlaklar taşır.
        m = tv.maske_poly(kapali_bezier(K(sil), 320), titreme=0.5 * s, frek=0.03 / s, seed=1301)
        xw, yw = tv.XY()
        uu = (xw - cw[0]) / (s * a); vv = (cw[1] - yw) / s
        # figürün kayaya düşen gölgesi: oturak altında temas gölgesi + cübbenin sola düşen gölgesi
        G = self._G(); robe = self._kes(tv, G['robe'])
        sh = np.roll(np.roll(robe, int(round(-16 * s * tv.olcek)), axis=1), int(round(5 * s * tv.olcek)), axis=0)
        sh = cv2.GaussianBlur(sh, (0, 0), 3 * tv.olcek) * smooth(-34 * b, -6, vv)
        xs = self.x + self.yon * s * 0.0
        hem = np.exp(-((vv + 11.0) / 4.0) ** 2) * smooth(70 * s, 40 * s, np.abs(xw - (self.x + self.yon * s * 2)))
        golge = 0.3 * sh + 0.28 * hem
        alt = smooth(-36 * b, -64 * b, vv)
        TON = [R['kaya_kk'], R['kaya_k'], R['kaya'], R['kaya_i'], R['kaya_ii']]
        ES = [0.2, 0.39, 0.6, 0.8]
        yuzler = [(None, 0.53, 0.3, 1), (onsol, 0.44, 0.45, 2), (sag, 0.68, 1.35, 4), (sol, 0.3, 0.9, 5), (ust, 0.86, 0.02, 6)]
        n = vnoise(tv.H, tv.W, 22 * tv.olcek, 1320, 2) - 0.5
        for poly, deger, aci, kk in yuzler:
            mf = m if poly is None else tv.maske_poly(K(poly), titreme=0.35 * s, frek=0.04 / s, seed=1310 + kk) * m
            shd = deger - (0.16 if poly is not ust else 0.0) * alt - golge + 0.03 * np.roll(n, kk * 7, axis=1)
            tv.boya(mf, _ton(shd, TON, ES, d=0.03), aci=aci, boylar=((6.0 * s, 20 * s, 1.0), (6.0 * 0.62 * s, 12 * s, 0.75)),
                    jit=0.022, aci_jit=0.12, yay=0.08, kenar_sirt=0.05, seed=1330 + kk)
        # üst yüzün ışıklı ağzı ve çatlaklar
        tv.cizgi(bezier(K([(-92, -12.6), (-70, -11.2), (-30, -9.8), (20, -9.2), (70, -9.8), (104, -11)]), 30), 1.1 * s, R['kaya_ii'] * 1.04, alfa=0.45, seed=1341)
        tv.cizgi(bezier(K([(-62, -12), (-54, -27), (-58, -42)]), 30), 1.3 * s, R['kaya_kk'], alfa=0.45, seed=1342)
        tv.cizgi(K([(-54, -27), (-41, -32)]), 1.0 * s, R['kaya_kk'], alfa=0.32, seed=1343)
        tv.cizgi(bezier(K([(84, -12), (90, -30), (86, -46)]), 30), 1.0 * s, R['kaya_kk'], alfa=0.3, seed=1344)

    # ---------------------------------------------------------------- katmanlar
    @property
    def parcalar_d(self): return {p.ad: p for p in self.parcalar}

    def _imza(self, p):
        return json.dumps(dict(s=SURUM, g=self.gorunum, y=self.yas, x=self.x, yy=self.y, sc=self.s, yon=self.yon, o=self.olcek,
                               sec=sorted((k, str(v)) for k, v in self.sec.items()), p=p.ad, k=[round(v, 3) for v in self._pkutu[p.ad]]))

    def _katman(self, p):
        if p.ad in self._yuklu: return self._yuklu[p.ad]
        ad = self.ad(p.ad)
        imz = self._imza(p); yol = os.path.join(KM.CACHE, ad + '.fig')
        eski = open(yol).read() if os.path.exists(yol) else None
        yenile = YENILE or self._yenile or eski != imz or not os.path.exists(os.path.join(KM.CACHE, ad + '.png'))
        seed = sum(map(ord, p.ad)) * 7 + 11
        k = KM.katman(ad, p.ciz, self._pkutu[p.ad], self.olcek, seed=seed, doku=p.doku, par=self.par, yenile=yenile)
        if yenile: open(yol, 'w').write(imz)
        self._yuklu[p.ad] = k
        return k

    def katmanlar(self, poz=None):
        if poz is None: pf = lambda t: {}
        elif callable(poz): pf = poz
        else: pf = (lambda t, d=dict(poz): d)
        memo = {}
        def durum(t):
            if memo.get('t') != t:
                memo['t'] = t; memo['d'] = self.durum(pf(t))
            return memo['d']
        out = []
        for p in self.parcalar:
            k = copy.copy(self._katman(p))
            k.par = self.par
            k.anim = (lambda t, ad=p.ad: durum(t)[ad])
            if p.ad == 'golge' and self.gorunum in ('yan_ayakta', 'yan_yuruyen'):       # güneş kaçınca (figürün tonu düşünce) gölge de solar
                def golge_anim(t, k=k):
                    c = k.ton(t) if getattr(k, 'ton', None) else (1.0, 1.0, 1.0); return dict(durum(t)['golge'], alpha=max(0.0, min(1.0, 1 - 4.2 * (1 - sum(c) / 3))))
                k.anim = golge_anim
            out.append(k)
        return out

    def yuruyus(self, t, hiz_px_s, **k):
        """Bu figürün yönüyle yürüyüş pozu (bkz. modül yuruyus)."""
        return yuruyus(t, hiz_px_s, yon=self.yon, **k)

    def gecis(self, a, b, u, ara=None):
        """IK'lı poz geçişi (bkz. poz_gecis)."""
        return poz_gecis(self, a, b, u, ara)

    def anahtar(self, t, anahtarlar, egri=None):
        return anahtar(t, anahtarlar, egri, F=self)

    # ---------------------------------------------------------------- eklem sınırları
    def bas_sinir(self):
        """baş eklemi aralığı (derece). İhtiyarın dolgun sakalı başla birlikte döner: derin eğilişte omzun üstüne atkı gibi
        yatmasın, kalkışta kürek gibi öne çıkmasın diye ihtiyarda dar."""
        if self.yas == 'ihtiyar':
            return (-20.0, 22.0) if self.gorunum == 'yan_ayakta' else (-30.0, 22.0)
        return (-30.0, 35.0)

    def bas_poligon(self, pz=None):
        """Pozdaki baş + sakal + takke dış hatları (yerel, sağa bakan): [yüz, sakal, takke]."""
        pz = pz or {}
        g = self.g; gv = float(pz.get('govde', 0.0)); bs = float(pz.get('bas', 0.0))
        out = []
        for P_ in (YUZ, SAKAL_I if self.yas == 'ihtiyar' else SAKAL_G, TAKKE):
            q = _dondur(self.bas_T(P_), bs, g['N']); out.append(_dondur(q, gv, g['K']))
        return out

    def el_yuz_mesafe(self, pz, Wx=None, el=None):
        """Elin (topuk, orta, parmak ucu) baş/sakal hattına en yakın uzaklığı (yerel px; <=0: el yüzün üstünde)."""
        if Wx is None: _, _, Wx, el = _kol_ileri(self.g, pz)
        d_ = _yon(el); pts = [Wx - 3.0 * d_, Wx + 12.0 * d_, Wx + 24.0 * d_, Wx + EL_UC * d_]
        best = 1e9
        for P_ in self.bas_poligon(pz):
            c = np.asarray(P_, np.float32).reshape(-1, 1, 2)
            for q in pts:
                best = min(best, -cv2.pointPolygonTest(c, (float(q[0]), float(q[1])), True))
        return best

    def _sinirla(self, pz, koru=True):
        pz = dict(pz or {})
        g = self.g; k = g['kol']
        b0, b1 = self.bas_sinir()
        if 'bas' in pz: pz['bas'] = min(b1, max(b0, float(pz['bas'])))
        if 'govde' in pz: pz['govde'] = min(35.0, max(-15.0, float(pz['govde'])))
        if 'kol_uzak' in pz: pz['kol_uzak'] = min(45.0, max(-45.0, float(pz['kol_uzak'])))
        # omuz: üst kolun gövdeye göre açısı 20..135 (dimdik yukarı kalkan ya da yatay arkaya savrulan kol yok)
        a1_0 = _aci(k['E'] - k['S'])
        if 'kol_ust' in pz: pz['kol_ust'] = min(OMUZ[1] - a1_0, max(OMUZ[0] - a1_0, float(pz['kol_ust'])))
        bend0 = _norm(_aci(k['W'] - k['E']) - _aci(k['E'] - k['S']))
        if 'kol_alt' in pz: pz['kol_alt'] = min(2.0 - bend0, max(-158.0 - bend0, float(pz['kol_alt'])))
        if 'el' in pz:
            rel0 = _norm(k['el'] - _aci(k['W'] - k['E']))
            pz['el'] = min(80.0 - rel0, max(-70.0 - rel0, float(pz['el'])))
        if koru and not self._yumruk():
            # el yüze değmiyorsa yataydan yukarı bakamaz (yukarıyı gösteren el yok); yüze yaklaştıkça (<16 px) serbest
            _, _, Wx, el = _kol_ileri(g, pz)
            el = _norm(el)
            if el < 0.0:
                lim = el_ust_sinir(self.el_yuz_mesafe(pz, Wx, el))
                yeni = max(el, -lim) if el > -90.0 else min(el, -180.0 + lim)
                if yeni != el: pz['el'] = float(pz.get('el', 0.0)) + (yeni - el)
        return pz

    # ---------------------------------------------------------------- ileri kinematik
    def _dik_ref(self):
        """'dik' katmanların başvuru dönüşümleri: yüz pozunda ebeveyn parçanın (el, kol_alt) dünya dönüşümü."""
        if not hasattr(self, '_dikref'):
            d = self.durum(self.POZ['yuzde'], _dik=False)
            self._dikref = {ad: (d[ad]['rot'], np.array([d[ad]['px'], d[ad]['py']]), np.array([d[ad]['dx'], d[ad]['dy']]))
                            for ad in ('el', 'kol_alt')}
        return self._dikref

    def durum(self, pz, _dik=True):
        """poz sözlüğünden her parçanın motor anim sözlüğü (rot, px, py, dx, dy, sx, sy, alpha)."""
        pz = self._sinirla(pz)
        y, s = self.yon, self.s
        kok = np.array(pz.get('kok', (0.0, 0.0)), float)
        bob = float(pz.get('bob', 0.0)) * s
        I = np.eye(2)
        M = {'kok': (I, kok), 'beden': (I, kok + (0, bob))}
        A_ = {'kok': 0.0, 'beden': 0.0}
        out = {}
        ayak = self._ayak_durum(pz) if self.gorunum == 'yan_yuruyen' else {}
        oto_uzak = -0.85 * pz.get('govde', 0.0) if self.gorunum in ('yan_oturan', 'yan_diz') else 0.0
        kap = float(pz.get('goz', 1.0 if self.sec.get('goz') == 'kapali' else 0.0))
        kap = min(1.0, max(0.0, kap))
        _Sx, _E, _Wx, _el = _kol_ileri(self.g, pz)
        a1_n, a2_n = _aci(_E - _Sx), _aci(_Wx - _E)
        bukum = _norm(a2_n - a1_n)
        w_dik = _ss(-10.0, -40.0, a2_n)        # yüz pozunda boyanmış eş katmanların ağırlığı (ön kolun dünya açısıyla)
        sira = self._topo()
        for p in sira:
            Ap, bp = M[p.ebeveyn]
            P = self.W(p.pivot)
            Pn = Ap @ P + bp
            sx = sy = 1.0; alpha = 1.0
            if p.tip == 'dondur':
                yerel = pz.get(p.eklem, oto_uzak if p.ad == 'kol_uzak' else 0.0)
                if p.ad.startswith('etek_') and p.ad in ayak: yerel = ayak[p.ad]
                a = A_[p.ebeveyn] + y * yerel
                if p.ad == 'govde': sy = 1.0 + 0.006 * float(pz.get('nefes', 0.0))
            elif p.tip == 'ayak':
                dx, dy, aa = ayak.get(p.ad, (0.0, 0.0, 0.0))
                Pn = M['kok'][0] @ P + M['kok'][1] + np.array([y * dx * s, dy * s])
                a = y * aa
            elif p.tip == 'sepet':
                a = y * float(pz.get('sepet', 0.0))
            elif p.tip == 'asa':
                # ucu yerde sabit (kökle kayar); gövde/kol oynayınca tepesi eli izler
                Pn = M['kok'][0] @ P + M['kok'][1]
                Gw = self.W(self._tutus()); Ae, be = M['el']; Gn = Ae @ Gw + be
                a = math.degrees(math.atan2(Gn[1] - Pn[1], Gn[0] - Pn[0]) - math.atan2(Gw[1] - P[1], Gw[0] - P[0]))
            elif p.tip == 'tohum':
                a = A_[p.ebeveyn]; alpha = float(pz.get('tohum', 0.0))
            elif p.tip == 'goz':
                # kırpma çapraz geçişle değil, sert geçişle: ara karede iki göz üst üste (hayalet) görünmez
                a = A_[p.ebeveyn]; kp = kap >= 0.5
                alpha = float(kp) if p.ad == 'goz_kapali' else float(not kp)
                if self.gorunum == 'yan_oturan' and w_dik >= 1.0 and _norm(_el) < -71.0 and self.el_yuz_mesafe(pz, _Wx, _el) < 3.0: alpha = 0.0      # avuç gözü örtüyor: kirpik ucu elin kenarından taşmaz
            elif p.tip == 'diz':
                a = A_[p.ebeveyn]; sx = float(ayak.get(p.ad, 0.0)); alpha = _ss(0.0, 0.3, sx)
                sx = max(sx, 1e-3)
            elif p.tip == 'kivrim':
                a = A_[p.ebeveyn]; alpha = float(ayak.get(p.ad, 0.0))
            elif p.tip == 'kgolge':     # kaldır pozunun düşen gölgesi: kol o poza yaklaştıkça
                Ek, Wk, _ = self._kaldir_geo()
                a = A_[p.ebeveyn]
                alpha = _ss(26.0, 5.0, abs(_norm(a2_n - _aci(Wk - Ek)))) * _ss(18.0, 5.0, abs(_norm(a1_n - _aci(Ek - self.g['S']))))
            elif p.tip == 'dkivrim':    # dirsek kıvrımı: büküldükçe
                a = A_[p.ebeveyn]; alpha = _ss(-30.0, -80.0, bukum)
            elif p.tip == 'dik':        # yüz pozunda boyanmış eş katman: ebeveynin o pozdaki dönüşümüne göre
                if not _dik:
                    out[p.ad] = dict(rot=0.0, px=float(P[0]), py=float(P[1]), dx=0.0, dy=0.0, sx=1.0, sy=1.0, alpha=0.0)
                    M[p.ad] = (np.eye(2), np.zeros(2)); A_[p.ad] = 0.0
                    continue
                ra, rP, rd = self._dik_ref()[p.ebeveyn]
                Ap_, bp_ = M[p.ebeveyn]
                xd = _R(-ra) @ (P - rP - rd) + rP          # boyalı noktanın tasarım (ebeveyn katmanı) karşılığı
                Pn = Ap_ @ xd + bp_
                a = A_[p.ebeveyn] - ra
                alpha = w_dik
                if p.ad == 'el_dik':
                    # el yüze dönerken avucunu yüze çevirir (ön kol ekseni çevresinde döner): yandan el o an boyca kısalır;
                    # yatay geçişte uzun, avucu yukarı bir el görünmez
                    en = _norm(_el)
                    k_ = _ss(34.0, 12.0, en) * _ss(-52.0, -24.0, en)
                    sy = 1.0 - ELDON * k_; sx = 1.0 - 0.6 * ELDON * k_
            else:   # sabit, gölge
                a = 0.0
            if p.ad == 'el' and self.gorunum == 'yan_oturan' and not self._yumruk():
                it = EL_IT * s * w_dik * _ss(12.0, 55.0, abs(_norm(_el - a2_n)))
                Pn = Pn + it * np.array([y * math.cos(math.radians(a2_n)), math.sin(math.radians(a2_n))])
            A = _R(a) @ np.diag([sx, sy])
            M[p.ad] = (A, Pn - A @ P); A_[p.ad] = a
            if p.ad == 'el' and self.gorunum == 'yan_oturan' and w_dik >= 1.0:
                alpha = 0.0     # eş katman tam örtüyor: alttaki gizlenir (eş el kısaldığında arkadan uzun el görünmesin)
            out[p.ad] = dict(rot=a, px=float(P[0]), py=float(P[1]), dx=float(Pn[0] - P[0]), dy=float(Pn[1] - P[1]), sx=sx, sy=sy, alpha=alpha)
        return out

    def _topo(self):
        if hasattr(self, '_sira'): return self._sira
        hazir = {'kok', 'beden'}; kalan = list(self.parcalar); sira = []
        while kalan:
            for p in list(kalan):
                if p.ebeveyn in hazir:
                    sira.append(p); hazir.add(p.ad); kalan.remove(p)
        self._sira = sira
        return sira

    # ---------------------------------------------------------------- yürüyüş: ayaklar, etekler, diz ve kıvrımlar
    def _ayak_durum(self, pz):
        if 'adim' not in pz: return {}
        phi = float(pz['adim']); boy = float(pz['adim_boy']) / self.s; k = float(pz.get('genlik', 1.0))
        A0 = self.g['ayaklar'][1]['A']; K = self.g['K']
        H = np.array([-16.0, 12.0]); T = np.array([44.0, 12.0])   # topuk ve burun temas noktaları (bilek göreli)
        bob = float(pz.get('bob', 0.0))
        out = {}
        for ad, off in (('yakin', 0.0), ('uzak', 0.5)):
            ps = (phi + off) % 1.0
            B = (phi - 0.3) * boy                          # gövdenin yoldaki yeri
            kk = math.floor(phi + off)
            if ps < 0.6:
                X = (kk - off) * boy                         # basılı ayak (yolda sabit)
                xr = X - B
                if ps < 0.1:
                    th = -12.0 * k * (1 - ease_io(ps / 0.1))
                    pv = np.array([xr, 0.0]) + H
                    ank = pv - _dondur(H, th)
                elif ps < 0.42:
                    th = 0.0; ank = np.array([xr, 0.0])
                else:
                    th = 26.0 * k * ease_io((ps - 0.42) / 0.18)
                    pv = np.array([xr, 0.0]) + T
                    ank = pv - _dondur(T, th)
            else:
                u = (ps - 0.6) / 0.4
                X0 = (kk - off) * boy; X1 = X0 + boy
                a0 = np.array([X0 - B, 0.0]) + T - _dondur(T, 26.0 * k)
                a1 = np.array([X1 - B, 0.0]) + H - _dondur(H, -12.0 * k)
                e = ease_io(u, 1.8)
                ank = a0 * (1 - e) + a1 * e
                ank[0] = (X0 + (X1 - X0) * e) - B + (a0[0] - (X0 - B)) * (1 - e) + (a1[0] - (X1 - B)) * e
                ank[1] = ank[1] - 15.0 * k * math.sin(math.pi * u) ** 1.2
                th = 26.0 * k + (-12.0 * k - 26.0 * k) * ease_io(u, 1.6)
            dx = ank[0]; dy = ank[1]
            out[f'ayak_{ad}'] = (dx, dy, th)
            # etek: kalçadan bileğe doğrultu (gövde dikey kayması dahil), kumaş biraz geriden gelir
            hip = K + (0, bob)
            v = (A0 + ank) - hip; v0 = A0 - K
            al = math.degrees(math.atan2(v[0], v[1])) - math.degrees(math.atan2(v0[0], v0[1]))
            out[f'etek_{ad}'] = -0.92 * al
            # diz eteği iter (bacak öndeyken; salınımda diz önde olduğu için salınım evresinde de)
            sal = math.sin(math.pi * (ps - 0.6) / 0.4) if ps >= 0.6 else 0.0
            out[f'diz_{ad}'] = max(_ss(1.5, 13.0, al), 0.75 * sal)
            if ad == 'yakin':
                out['kivrim_on'] = 0.95 * max(_ss(1.0, 12.0, al), 0.6 * sal)
                out['kivrim_arka'] = 0.85 * _ss(1.0, 12.0, -al) * (1 - sal)
        return out


# ============================================================================ yardımcılar (API)
def figur(onek, gorunum, x, y, s=1.0, yas='ihtiyar', yon=1, par=1.0, olcek=2.4, **secenek):
    return Figur(onek, gorunum, x, y, s=s, yas=yas, yon=yon, par=par, olcek=olcek, **secenek)

def nefes(t, per=3.8, faz=0.0):
    """0..1 nefes değeri (poz['nefes']); gövde oturağa göre %0,6 dikey ölçeklenir, baş ve kollar eşlik eder."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * (t / per + faz))

def anahtar(t, anahtarlar, egri=None, F=None):
    """Anahtar pozlar arasında yumuşak geçiş: anahtarlar=[(t0, poz0), (t1, poz1), ...]. Pozlardan biri hazır (IK'lı)
    pozsa ya da F verilirse kol bilek yolu + IK ile (poz_gecis), değilse açılar doğrusal karışır."""
    egri = egri or (lambda u: ease_io(u, 2.0))
    if F is None:
        for _, p in anahtarlar:
            if isinstance(p, dict) and p.get('_F') is not None: F = p['_F']; break
    if t <= anahtarlar[0][0]: return dict(anahtarlar[0][1])
    for (t0, p0), (t1, p1) in zip(anahtarlar[:-1], anahtarlar[1:]):
        if t < t1:
            u = egri((t - t0) / max(1e-6, t1 - t0))
            return poz_gecis(F, p0, p1, u) if F is not None else poz_karis(p0, p1, u)
    return dict(anahtarlar[-1][1])

def poz_karis(p0, p1, u):
    """Açıları doğrusal karıştırır ('_' ile başlayan iç anahtarlar karışmaz). Kol içeren IK'lı pozlar için poz_gecis kullan."""
    out = {}
    for k in set(p0) | set(p1):
        if k.startswith('_'):
            out[k] = p1.get(k, p0.get(k)) if k == '_F' else None   # '_ara' karışık pozda taşınmaz
            continue
        a, b = p0.get(k, 0.0), p1.get(k, 0.0)
        if isinstance(a, (tuple, list)) or isinstance(b, (tuple, list)):
            a = a if isinstance(a, (tuple, list)) else (0.0, 0.0); b = b if isinstance(b, (tuple, list)) else (0.0, 0.0)
            out[k] = tuple(x + (y - x) * u for x, y in zip(a, b))
        else:
            out[k] = a + (b - a) * u
    return {k: v for k, v in out.items() if v is not None}

def _kol_ileri(g, pz):
    """poz -> (omuz, dirsek, bilek, el açısı) yerel (sağa bakan) koordinatta; gövde dönüşü kalça etrafında."""
    k = g['kol']; K = g['K']
    gv = float(pz.get('govde', 0.0))
    a1_0 = _aci(k['E'] - k['S']); a2_0 = _aci(k['W'] - k['E'])
    Sx = _dondur(k['S'], gv, K)
    a1 = a1_0 + gv + float(pz.get('kol_ust', 0.0))
    E = Sx + L_UST * _yon(a1)
    a2 = a2_0 + (a1 - a1_0) + float(pz.get('kol_alt', 0.0))
    Wx = E + L_ALT * _yon(a2)
    return Sx, E, Wx, k['el'] + (a2 - a2_0) + float(pz.get('el', 0.0))

def _pchip_egim(x, y):
    """Fritsch-Carlson monoton kübik eğimleri; uçlarda 0 (anahtar pozda yumuşak kalkış ve oturuş)."""
    n = len(x); h = np.diff(x); dl = np.diff(y) / np.maximum(h, 1e-9)
    m = np.zeros(n)
    for i in range(1, n - 1):
        if dl[i - 1] * dl[i] > 0:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
    return m

def _pchip(x, y, t):
    """Monoton (aşmasız) parçalı kübik: iki anahtar arasında değer o iki anahtarın dışına çıkmaz."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    t = min(x[-1], max(x[0], t)); m = _pchip_egim(x, y)
    i = int(np.clip(np.searchsorted(x, t, side='right') - 1, 0, len(x) - 2))
    h = x[i + 1] - x[i]; s = (t - x[i]) / max(h, 1e-9)
    return ((2 * s ** 3 - 3 * s ** 2 + 1) * y[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i] + (-2 * s ** 3 + 3 * s ** 2) * y[i + 1]
            + (s ** 3 - s ** 2) * h * m[i + 1])

SARK = 78.0     # gevşek elin bilekten en çok sarkışı (ön kola göre derece; eklem sınırı 80)
EL_AG = 3.0     # anahtar zamanlarında elin dönüşünün ağırlığı (el dönüşü sürenin geniş bir kısmına yayılır)

YAKLAS = (8.0, 1.15)
EL_IT = 11.0            # bükülen elin bilek pivotu, ön kol boyunca en çok bu kadar (px*s) dışarı itilir
ELDON = 0.17            # elin yüze dönerken (avuç yüze döner) yandan en çok kısalması; eni 0,6 katı daralır (0: kısalmaz)   # genç 'yaklas' durağı: elin yüze uzaklığı (px) ve dirsek->yaklas kesitinin süre çarpanı

def poz_gecis(F, a, b, u, ara=None):
    """Poz geçişi (hazır IK pozları arasında). Eklem açıları doğrusal karışmaz: her anahtar pozda kolun DÜNYA açıları
    (üst kol, ön kol) ve elin dünya açısı çıkarılır; anahtar zamanları hareketin büyüklüğüyle (el dönüşü ağırlıklı)
    dağılır ve kanallar MONOTON kübikle (aşmasız: iki anahtar arasında değer onların dışına çıkmaz, geri dönmez) karışır.
    Uzuv boyları kesin; omuz 20..135°, dirsek -158..+2°, bilek -70..+80° içinde. El: gevşek el ön kolun izin verdiği
    kadar sarkar (aşağı bakar) ve yüze değmeden yataydan yukarı dönmez (el_ust_sinir; koruma ile aynı ölçü), böylece
    ileri uzanan, avuç yukarı ya da yukarıyı gösteren el çıkmaz. yuzde'ye giden yol 'dirsek' (genç: + 'yaklas') ara
    pozlarından geçer; ters yön (yuzde -> dizde / bas_kalk) aynı yolun zamanda tersidir."""
    if F is None: return poz_karis(a, b, u)
    if ara is None and not b.get('_ara') and a.get('_ara'):
        # tasarlanmış yolun tersi (ör. yuzde -> dizde): ileri geçişin zamanda tersi
        out = poz_gecis(F, b, a, 1.0 - u)
        out.pop('_ara', None)
        return out
    a = F._sinirla(a, koru=False); b = F._sinirla(b, koru=False)
    if ara is None:
        if b.get('_ara'): ara = list(b['_ara'])
        elif a.get('_ara'): ara = list(a['_ara'])[::-1]
        else: ara = []
    ara = [F._sinirla(p, koru=False) for p in ara]
    seq = [a] + ara + [b]
    kol = ('kol_ust', 'kol_alt', 'el')
    g = F.g; K = g['K']
    anah = sorted({k for p in seq for k, v in p.items() if not k.startswith('_') and k not in kol and not isinstance(v, (tuple, list))})
    kolvar = F.gorunum != 'yan_yuruyen' and any(k in p for p in seq for k in kol)
    V = []
    for p in seq:
        row = [float(p.get(k, 0.0)) for k in anah]
        if kolvar:
            Sx, E, Wx, el = _kol_ileri(g, p)
            row = [_aci(E - Sx), _aci(Wx - E), el] + row
        V.append(row)
    V = np.array(V, float)
    o = 3 if kolvar else 0
    if kolvar:
        for i in range(1, len(V)):          # açıları sarmadan çöz (en kısa dönüş)
            for j in (0, 1, 2): V[i, j] = V[i - 1, j] + _norm(V[i, j] - V[i - 1, j])
    dV = np.abs(np.diff(V, axis=0))
    if kolvar: d = dV[:, 0] + dV[:, 1] + EL_AG * dV[:, 2] + 0.5 * dV[:, 3:].sum(1) + 1e-6
    else: d = dV.sum(1) + 1e-6
    # anahtarın '_ag' çarpanı: o anahtara varan kesitin süre payı (ör. genç 'yaklas': el yatay geçişi kısa sürer)
    for i in range(1, len(seq)): d[i - 1] *= float(seq[i].get('_ag', 1.0))
    tau = np.concatenate([[0.0], np.cumsum(d) / d.sum()])
    u = min(1.0, max(0.0, u))
    out = poz_karis(a, b, u)
    for j, k in enumerate(anah): out[k] = float(_pchip(tau, V[:, o + j], u))
    if not kolvar: return out
    gv = float(out.get('govde', 0.0))
    a1 = _pchip(tau, V[:, 0], u); a2 = _pchip(tau, V[:, 1], u)
    a1 = min(gv + OMUZ[1], max(gv + OMUZ[0], a1))
    a2 = a1 + min(2.0, max(-158.0, a2 - a1))
    Sx = _dondur(g['kol']['S'], gv, K)
    E = Sx + L_UST * _yon(a1); Wx = E + L_ALT * _yon(a2)
    el = min(a2 + SARK, max(a2 - 70.0, _pchip(tau, V[:, 2], u)))
    if _norm(el) < 0 and not F._yumruk():
        lim = el_ust_sinir(F.el_yuz_mesafe(out, Wx, el))
        e = _norm(el)
        e2 = max(e, -lim) if e > -90.0 else min(e, -180.0 + lim)
        el = min(a2 + SARK, max(a2 - 70.0, el + (e2 - e)))
    out.update(_kol_eklem(g, Sx, E, Wx, el, gv))
    return out

def _mesafe(t, v, t0, t_dur, T, T_hiz=0.5):
    """Yürüyüşte katedilen yol ve hız oranı (0..1). Durma, adım evresi ayakların yan yana geldiği ana düşecek
    biçimde ayarlanır (yol, yarım adımın katı)."""
    if t <= t0: return 0.0, 0.0
    def rampa(tau, Tr):   # 0'dan v'ye smoothstep hızlanma: yol
        u = min(1.0, tau / Tr); return v * Tr * (u ** 3 - 0.5 * u ** 4) + v * max(0.0, tau - Tr), _ss(0, 1, u)
    if t_dur is None:
        return rampa(t - t0, T_hiz)
    Q = (t_dur - t0) - T_hiz / 2
    n = math.floor((Q - 0.3) / (T / 2))
    Td = max(0.35, 2 * (Q - n * T / 2))
    td0 = t_dur - Td
    if t <= td0:
        return rampa(t - t0, T_hiz)
    s0, _ = rampa(td0 - t0, T_hiz)
    u = min(1.0, (t - td0) / Td)
    return s0 + v * Td * (u - u ** 3 + 0.5 * u ** 4), 1.0 - _ss(0, 1, u)

def yuruyus(t, hiz_px_s, t0=0.0, t_dur=None, periyot=1.1, yon=1):
    """Yan yürüyüş pozu. hiz_px_s: dünya px/sn (s=1 için doğal: 100–130). t0: yürümeye başlama, t_dur: durma anı
    (ayaklar yan yana durur). Adım evresi zamana değil yola bağlıdır: basılı ayak yerde kaymaz."""
    v = abs(hiz_px_s); boy = max(1e-3, v * periyot)
    sb, k = _mesafe(t, v, t0, t_dur, periyot)
    phi = 0.3 + sb / boy
    psn = phi % 1.0
    bob = 2.0 * k * math.cos(4 * math.pi * (phi - 0.05))
    kol = 9.0 * k * math.cos(2 * math.pi * (psn - 0.04))
    return dict(kok=(yon * sb, 0.0), bob=bob, adim=phi, adim_boy=boy, genlik=k,
                kol_ust=kol, kol_alt=-3.0 * k - 6.0 * k * max(0.0, -math.cos(2 * math.pi * (psn - 0.04))),
                el=-2.0 * k * max(0.0, -math.cos(2 * math.pi * psn)),
                kol_uzak=-17.0 * k * math.cos(2 * math.pi * (psn - 0.04)), govde=1.2 * k, bas=-0.6 * k * math.cos(4 * math.pi * (phi - 0.05)))

def yatay_isik_w(tv, x0, x1, koyu, acik):
    xx = tv.XY()[0]
    u = np.clip((xx - x0) / max(1e-3, x1 - x0), 0, 1)
    return mix(hexrgb(koyu), hexrgb(acik), smooth(0.1, 0.9, u)[..., None])

# ============================================================================ hazır pozlar (IK ile)
def _yuzde_geo(g, ihtiyar):
    """Oturuşta 'yuzde' (el yüzde) kol geometrisi (yerel): gövde ve baş öne eğik; bilek ağzın önünde, avuç yüzde,
    parmak ucu alında takke kenarının altında. -> (govde, bas, omuz, dirsek, bilek, elin dünya açısı)"""
    K, S, N = g['K'], g['S'], g['N']
    gv, bs = (7.0, 6.0) if ihtiyar else (12.0, 10.0)
    Sx = _dondur(S, gv, K); Nx = _dondur(N, gv, K)
    ht = g['bas_aci'] + gv + bs
    uc = Nx + _dondur(np.array([12.8, -31.5]), ht)
    bl = Nx + _dondur(np.array([29.6, -6.0]), ht)
    Ex, Wx = _ik(Sx, bl, L_UST, L_ALT)
    return gv, bs, Sx, Ex, Wx, _aci(uc - bl)

def _kol_eklem(g, Sx, Ex, Wx, el_aci, govde):
    k = g['kol']
    a1_0 = _aci(k['E'] - k['S']); a2_0 = _aci(k['W'] - k['E']); a3_0 = k['el']
    a1 = _aci(Ex - Sx); a2 = _aci(Wx - Ex)
    return dict(kol_ust=_norm(a1 - a1_0 - govde), kol_alt=_norm((a2 - a2_0) - (a1 - a1_0)), el=_norm((el_aci - a3_0) - (a2 - a2_0)))

def _presetler(F):
    g = F.g; v = F.gorunum; P = {}
    K, S, N = g['K'], g['S'], g['N']
    if v == 'yan_oturan':
        P['dizde'] = {}
        P['egik'] = dict(bas=10.0, govde=3.0)
        P['bas_kalk'] = dict(bas=-25.0, govde=-5.0)
        gv, bs, Sx, Ex, Wx, el_aci = _yuzde_geo(g, F.yas == 'ihtiyar')
        # ara durak 'dirsek': gövde ve baş yolun ~%80'inde, ön kol -51° kalkık, gevşek el sarkık (el +26°, aşağı bakar).
        # Bilek, sarkık elin yüze/sakala en çok yaklaştığı yerde, göğsün önünde (ihtiyarda el sakalın ucuna değer).
        gv2, bs2, a2d = 0.8 * gv, 0.7 * bs, -51.0
        Sx2 = _dondur(S, gv2, K); pz2 = dict(govde=gv2, bas=bs2); best = None
        for a1 in np.arange(gv2 + 85.0, min(gv2 + 108.0, a2d + 158.0) + 1e-6, 0.5):     # dirsek bükümü >= -158
            E2 = Sx2 + L_UST * _yon(a1); W2 = E2 + L_ALT * _yon(a2d)
            if W2[0] < Sx2[0] + 12.0: continue                 # bilek göğsün önünde (boynun ardına katlanmaz)
            dd = F.el_yuz_mesafe(pz2, W2, a2d + SARK - 1.0)
            if best is None or dd < best[0]: best = (dd, a1, E2, W2)
        dd, a1d, E2, W2 = best
        P['dirsek'] = dict(govde=gv2, bas=bs2, **_kol_eklem(g, Sx2, E2, W2, a2d + SARK - 1.0, gv2))
        ara = [P['dirsek']]
        if dd > 6.0:
            # sarkık el yüze değemiyorsa (genç: kısa sakal): ikinci durak 'yaklas', kol açıları yolunda bilek çenenin
            # ~18 px önünde, el yatay; el ancak yüze yaklaşırken yukarı döner (yaklaşma kesiti uzar, dönüş yavaşlar)
            gv3, bs3 = 0.92 * gv, 0.92 * bs
            Sx3 = _dondur(S, gv3, K); a1f, a2f = _aci(Ex - Sx), _aci(Wx - Ex); best = None
            for f in np.linspace(0, 1, 201):
                a13 = a1d + _norm(a1f - a1d) * f; a23 = a2d + _norm(a2f - a2d) * f
                E3 = Sx3 + L_UST * _yon(a13); W3 = E3 + L_ALT * _yon(a23); e3 = min(4.0, a23 + SARK)
                d3 = F.el_yuz_mesafe(dict(govde=gv3, bas=bs3), W3, e3)
                if best is None or abs(d3 - YAKLAS[0]) < best[0]: best = (abs(d3 - YAKLAS[0]), E3, W3, e3)
            _, E3, W3, e3 = best
            P['yaklas'] = dict(govde=gv3, bas=bs3, _ag=YAKLAS[1], **_kol_eklem(g, Sx3, E3, W3, e3, gv3))
            ara.append(P['yaklas'])
        P['yuzde'] = dict(govde=gv, bas=bs, _ara=ara, **_kol_eklem(g, Sx, Ex, Wx, el_aci, gv))
    elif v == 'yan_diz':
        P['dinlen'] = {}
        gv, bs = 30.0, 14.0
        Sx = _dondur(S, gv, K)
        bl = np.array([150.0, -36.0]); el_aci = 70.0
        Ex, Wx = _ik(Sx, bl, L_UST, L_ALT)
        P['uzan'] = dict(govde=gv, bas=bs, tohum=1.0, **_kol_eklem(g, Sx, Ex, Wx, el_aci, gv))
        P['uzan_birak'] = dict(P['uzan'], tohum=0.0)
        P['egik'] = dict(bas=10.0, govde=2.0)
    elif v == 'yan_ayakta' and F.sec.get('asa'):
        P['dur'] = {}
        P['bak'] = dict(bas=-12.0)
        P['egik'] = dict(bas=14.0)
    elif v == 'yan_ayakta':
        P['tut'] = {}
        Ex, Wx, el_aci = F._kaldir_geo()                         # dirsek gövde derinliğinin ortasında, el öne yatay
        P['kaldir'] = dict(**_kol_eklem(g, S, Ex, Wx, el_aci, 0.0), sepet=0.0)
        P['bak'] = dict(bas=12.0)
    elif v == 'yan_yuruyen':
        P['dur'] = {}
    for p in P.values(): p['_F'] = F
    return P


# ============================================================================ test sayfası
def _zemin(tv, tur):
    xx, yy = tv.XY()
    if tur == 'bahar':
        t = np.clip((yy - 560) / 920, 0, 1); model = renk_rampa(t, ['#9ACD70', '#7FBF62', '#6BAE55'])
    else:
        t = np.clip((yy - 560) / 920, 0, 1); model = renk_rampa(t, ['#C49C62', '#B8915A', '#9C7444'])
    n = vnoise(tv.H, tv.W, 120 * tv.olcek, 3, 2)
    model = model * (0.96 + 0.08 * n)[..., None]
    tv.boya(np.ones((tv.H, tv.W), np.float32), model, aci=-0.03, boylar=((14, 80, 1.0), (8, 44, 0.8)), jit=0.016, aci_jit=0.05,
            yay=0.06, kenar_sirt=0, seed=5)

def sheet():
    from motor import Plan, Kamera, FW, FH
    from PIL import Image, ImageDraw, ImageFont
    X, ZY = 540.0, 1300.0
    BG = {t: KM.katman(f'fys_bg_{t}', (lambda tv, t=t: _zemin(tv, t)), (80, 560, 1000, 1480), 2.3, seed=3 + (t == 'bahar'))
          for t in ('bahar', 'sonbahar')}
    CW, CH = 380, 560

    def hucre(F, poz, bg, odak, z):
        lay = F.katmanlar(poz)
        p = Plan('fys', 0, 1, [BG[bg]] + lay, Kamera(lambda t: (odak[0], odak[1], z)))
        f = p.ciz(0.0)
        im = np.clip(f * 255, 0, 255).astype(np.uint8)
        return im[FH // 2 - CH // 2: FH // 2 + CH // 2, FW // 2 - CW // 2: FW // 2 + CW // 2]

    satirlar = []
    def W(F, p): return F.W(np.array([p]))[0]
    def basW(F, poz, q=(6.0, -14.0)):
        """pozdaki başın dünya yeri (zum hücresi odağı)."""
        d = F.durum(poz)['bas']; P = np.array([d['px'], d['py']])
        w = F.W(F.bas_T(np.array([q])))[0]
        return _R(d['rot']) @ (w - P) + P + (d['dx'], d['dy'])
    # 1-2) oturan ihtiyar / genç: pozlar, IK'lı geçiş ara kareleri, 2,5 zum baş ve el
    for yas in ('ihtiyar', 'genc'):
        hs = []
        Fp = figur(f'fys_o{yas[0]}p', 'yan_oturan', X - 30, ZY - 62, yas=yas, yon=1)
        Fk = figur(f'fys_o{yas[0]}k', 'yan_oturan', X - 30, ZY - 62, yas=yas, yon=1, goz='kapali')
        Fn = figur(f'fys_o{yas[0]}n', 'yan_oturan', X + 30, ZY - 62, yas=yas, yon=-1)
        odak = W(Fp, (20, -60))
        adlar = ['dizde', 'egik', 'bas_kalk', 'yuzde'] if yas == 'ihtiyar' else ['dizde', 'bas_kalk', 'yuzde']
        for ad in adlar:
            hs.append((f'{ad} · yon +1', hucre(Fk if ad == 'yuzde' else Fp, Fp.POZ[ad], 'bahar', odak, 1.0)))
        for k in (13, 16, 19, 22, 25):     # 1,2 sn'lik anahtarın 30 fps kareleri
            hs.append((f'dizde→yuzde 1,2 sn · kare {k}', hucre(Fp, Fp.anahtar(k / 30, [(0.0, Fp.POZ['dizde']), (1.2, Fp.POZ['yuzde'])]),
                                                             'bahar', odak, 1.0)))
        for ad in ('dizde', 'yuzde'):
            hs.append((f'{ad} · yon -1', hucre(Fn, Fn.POZ[ad], 'sonbahar', W(Fn, (20, -60)), 1.0)))
        hs.append(('dizde · baş · zum 2.5', hucre(Fp, Fp.POZ['dizde'], 'bahar', basW(Fp, {}), 2.5)))
        hs.append(('bas_kalk · baş · zum 2.5', hucre(Fp, Fp.POZ['bas_kalk'], 'bahar', basW(Fp, Fp.POZ['bas_kalk']), 2.5)))
        hs.append(('el dizde · zum 2.5', hucre(Fp, {}, 'bahar', W(Fp, tuple(Fp.g['kol']['W'] + (8, -6))), 2.5)))
        satirlar.append((f'yan_oturan · {yas} (kaya {Fp.sec["kaya_en"]:.0f}×{Fp.sec["kaya_boy"]:.0f}; yuzde: goz=kapali)', hs))
    # 3) ense: baş öne eğik 0..+20 ve kalkık, 2,5 zum
    hs = []
    Fi = figur('fys_oip', 'yan_oturan', X - 30, ZY - 62, yas='ihtiyar', yon=1)
    Fg = figur('fys_ogp', 'yan_oturan', X - 30, ZY - 62, yas='genc', yon=1)
    Fa = figur('fys_ense_a', 'yan_ayakta', X, ZY, yas='genc', yon=1, sepet=False)
    Fai = figur('fys_ense_ai', 'yan_ayakta', X, ZY, yas='ihtiyar', yon=-1)
    for F, ad, b in ((Fi, 'ihtiyar oturan', 0.0), (Fi, 'ihtiyar oturan', 10.0), (Fi, 'ihtiyar oturan', 20.0), (Fg, 'genç oturan', 20.0),
                     (Fa, 'genç ayakta', 0.0), (Fa, 'genç ayakta', 20.0), (Fa, 'genç ayakta', -25.0), (Fai, 'ihtiyar ayakta -1', 20.0)):
        pz = dict(bas=b)
        hs.append((f'{ad} bas {b:+.0f} · zum 2.5', hucre(F, pz, 'bahar' if F.yon > 0 else 'sonbahar', basW(F, pz, (-6.0, -6.0)), 2.5)))
    satirlar.append(('ense / baş (zum 2.5)', hs))
    # 4) yürüyen genç: 6 kare (bir adım döngüsü), iki yön + zum
    hs = []; hiz = 115.0; per = 1.1
    for yon, bg in ((1, 'bahar'), (-1, 'sonbahar')):
        F = figur(f'fys_y{"p" if yon > 0 else "n"}', 'yan_yuruyen', X, ZY, yas='genc', yon=yon)
        kareler = [2.0 + per * i / 6 for i in range(6)] if yon == 1 else [2.0, 2.0 + per / 3]
        ox = X + yuruyus(kareler[0] + per / 2, hiz, t0=0.0, yon=yon)['kok'][0]
        for tt in kareler:
            pz = yuruyus(tt, hiz, t0=0.0, yon=yon)
            hs.append((f't={tt:.2f} · yon {yon:+d}', hucre(F, pz, bg, (ox, ZY - 231), 1.0)))
        if yon == 1:
            for tt in (2.0 + per * 0.1, 2.0 + per * 0.6):
                pz = yuruyus(tt, hiz, t0=0.0, yon=yon)
                hs.append((f'etek · zum 2.2 · t={tt:.2f}', hucre(F, pz, bg, (W(F, (0, -100))[0] + pz['kok'][0], ZY - 100), 2.2)))
            pz = yuruyus(2.0 + per * 0.1, hiz, t0=0.0, yon=yon)
            hs.append(('kol/dirsek · zum 2.5', hucre(F, pz, bg, (W(F, (10, -290))[0] + pz['kok'][0], ZY - 290), 2.5)))
    satirlar.append(('yan_yuruyen · genç (115 px/sn, döngü 1,1 sn)', hs))
    # 5) diz genç
    hs = []
    for yon, bg in ((1, 'bahar'), (-1, 'sonbahar')):
        F = figur(f'fys_d{"p" if yon > 0 else "n"}', 'yan_diz', X - 40 * yon, ZY, yas='genc', yon=yon)
        odak = W(F, (40, -130))
        sec_ = (('dinlen', F.POZ['dinlen']), ('uzan ½ (geçiş)', F.gecis(F.POZ['dinlen'], F.POZ['uzan'], 0.5)), ('uzan', F.POZ['uzan']),
                ('egik', F.POZ['egik'])) if yon == 1 else (('dinlen', F.POZ['dinlen']), ('uzan', F.POZ['uzan']))
        for ad, pz in sec_:
            hs.append((f'{ad} · yon {yon:+d}', hucre(F, pz, bg, odak, 1.0)))
        hs.append((f'el-diz · zum 2.5 · yon {yon:+d}', hucre(F, {}, bg, W(F, (96, -64)), 2.5)))
        hs.append((f'taban · zum 2.5 · yon {yon:+d}', hucre(F, {}, bg, W(F, (-62, -30)), 2.5)))
    satirlar.append(('yan_diz · genç', hs))
    # 6) ayakta genç, sepet
    hs = []
    for yon, bg, dolu in ((1, 'bahar', True), (-1, 'sonbahar', False)):
        F = figur(f'fys_a{"p" if yon > 0 else "n"}', 'yan_ayakta', X, ZY, yas='genc', yon=yon, sepet_dolu=dolu)
        odak = (X + 14 * yon, ZY - 236)
        for ad, pz in (('tut', F.POZ['tut']), ('kaldir ½ (geçiş)', F.gecis(F.POZ['tut'], F.POZ['kaldir'], 0.5)), ('kaldir', F.POZ['kaldir'])):
            hs.append((f'{ad} · yon {yon:+d}' + (' · dolu' if dolu else ' · boş'), hucre(F, pz, bg, odak, 1.0)))
        if yon == 1: hs.append(('bak · yon +1', hucre(F, F.POZ['bak'], bg, odak, 1.0)))
        hs.append((f'sepet · zum 2.2 · ' + ('dolu' if dolu else 'boş'), hucre(F, F.POZ['kaldir'], bg, W(F, (88, -268)), 2.2)))
        if yon == 1:
            Ek_, Wk_, _ = F._kaldir_geo()
            hs.append(('kaldir · üst kol, düşen gölge · zum 2.5', hucre(F, F.POZ['kaldir'], bg, W(F, tuple((Ek_ + Wk_) / 2 + (-14, 0))), 2.5)))
    satirlar.append(('yan_ayakta · genç (sepet)', hs))
    # 7) ayakta ihtiyar, asa: asıl kullanım yon=-1 (asa sol elde, figur_arka ile aynı el)
    hs = []
    for yon, bg in ((-1, 'sonbahar'), (1, 'bahar')):
        F = figur(f'fys_ai{"p" if yon > 0 else "n"}', 'yan_ayakta', X - 10 * yon, ZY, yas='ihtiyar', yon=yon)
        odak = (X + 4 * yon, ZY - 236)
        for ad in (('dur', 'bak', 'egik') if yon == -1 else ('dur',)):
            hs.append((f'{ad} · yon {yon:+d}' + (' (asa sol el)' if yon == -1 else ' (asa sağ el)'), hucre(F, F.POZ[ad], bg, odak, 1.0)))
        if yon == -1:
            hs.append(('baş · zum 2.5', hucre(F, {}, bg, basW(F, {}), 2.5)))
            hs.append(('el-asa · zum 2.5', hucre(F, {}, bg, W(F, tuple(F.g['kol']['W'] + (10, -4))), 2.5)))
            hs.append(('kambur sırt · zum 2.2', hucre(F, {}, bg, W(F, (-10, -330)), 2.2)))
            hs.append(('sakal sınırı: bas +35→+22 · zum 1.6', hucre(F, dict(bas=35), bg, basW(F, dict(bas=35), (0.0, 0.0)), 1.6)))
    satirlar.append(('yan_ayakta · ihtiyar (kambur, asa; asıl yön yon=-1)', hs))

    # birleştir
    ncol = max(len(h) for _, h in satirlar)
    TB, LB, PAD = 46, 26, 10
    Wt = ncol * (CW + PAD) + PAD
    Ht = sum(TB + CH + LB + PAD for _ in satirlar) + PAD
    sheet_im = Image.new('RGB', (Wt, Ht), (34, 32, 30))
    dr = ImageDraw.Draw(sheet_im)
    fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26)
    fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
    y = PAD
    os.makedirs('cizimler', exist_ok=True)
    for si, (baslik, hs) in enumerate(satirlar):
        dr.text((PAD + 4, y + 10), baslik, font=fb, fill=(236, 228, 210))
        y += TB
        satir = Image.new('RGB', (len(hs) * (CW + PAD), CH + LB), (34, 32, 30)); sd = ImageDraw.Draw(satir)
        for i, (et, im) in enumerate(hs):
            x = PAD + i * (CW + PAD)
            sheet_im.paste(Image.fromarray(im), (x, y))
            dr.text((x + 4, y + CH + 3), et, font=fs, fill=(200, 192, 176))
            satir.paste(Image.fromarray(im), (i * (CW + PAD), 0)); sd.text((i * (CW + PAD) + 4, CH + 3), et, font=fs, fill=(200, 192, 176))
        satir.save(f'cizimler/fy_satir{si + 1}.png')
        y += CH + LB + PAD
    sheet_im.save('cizimler/figur_yan_sheet.png')
    print('cizimler/figur_yan_sheet.png', sheet_im.size)


def _gecis_testi(T=1.2, fps=30):
    """Oturan geçişleri (dizde->yuzde, yuzde->dizde, yuzde->bas_kalk), F.anahtar ile 1,2 sn / 30 fps; her figür için:
    [hız]   kare başı el (dünya) dönüşü <= 12°
    [tekdüze] el açısı tek yönde değişir (geri dönüş <= 0,5°), anahtarların dışına taşmaz (aşma yok)
    [yayılım] dönüşün %10..%90'ı sürenin >= %35'inde
    [koruma] el yüze >= 24 px uzakken yataydan yukarı bakmaz; durum()'un koruması geçiş karesini hiç düzeltmez
    [uç]    denetçi ölçütü: (görünen) parmak ucu baş/sakal hattının dışındayken el >= +25° (aşağı); ihlal kareleri, o
            karelerde elin yüze uzaklığı (<= 1 px: el yüze/sakala değiyor) ve elin yataydan en çok yukarı açısı yazılır.
    Ayrıca omuz/bilek sınırı ve koruma: kol_ust=-150 ve +110, el=200 kırpılıyor mu."""
    from motor import ease_io
    sonuc = True
    for yas in ('ihtiyar', 'genc'):
        F = figur('fyt_g' + yas[0], 'yan_oturan', 500, 1200, yas=yas)
        P = F.POZ
        for ad, a, b in (('dizde->yuzde', P['dizde'], P['yuzde']), ('yuzde->dizde', P['yuzde'], P['dizde']),
                         ('yuzde->bas_kalk', P['yuzde'], P['bas_kalk'])):
            n = int(round(T * fps)); els, ihlal, kor, ust_uzak = [], [], 0, 0.0
            for i in range(n + 1):
                pz = F.anahtar(i / fps, [(0.0, a), (T, b)])
                pz2 = F._sinirla(pz)
                if abs(pz2.get('el', 0.0) - pz.get('el', 0.0)) > 0.05: kor += 1
                Sx, E, Wx, el = _kol_ileri(F.g, pz2); el = _norm(el); els.append(el)
                dd_ = F.durum(pz); k_ = dd_['el_dik']['sy'] if dd_['el_dik']['alpha'] >= 1.0 else 1.0
                uc = Wx + EL_UC * k_ * _yon(el)          # görünen parmak ucu (el dönerken yandan kısalır)
                ic = any(cv2.pointPolygonTest(np.asarray(Q, np.float32).reshape(-1, 1, 2), (float(uc[0]), float(uc[1])), False) >= 0
                         for Q in F.bas_poligon(pz2))
                dyz = F.el_yuz_mesafe(pz2, Wx, el)
                if el < 0 and dyz >= 24.0: ust_uzak = max(ust_uzak, -el)
                if not ic and el < 25.0: ihlal.append((i, round(el, 1), round(dyz, 1)))
            e = np.array(els); de = np.diff(e); sg = np.sign(e[-1] - e[0])
            hiz = float(np.abs(de).max()); geri = float(np.max(np.maximum(0.0, -sg * de)))
            asma = float(max(0.0, sg * (e.max() if sg > 0 else -e.min()) - sg * e[-1] if sg > 0 else -e.min() + e[-1]))
            asma = max(0.0, (e.max() - max(e[0], e[-1])), (min(e[0], e[-1]) - e.min()))
            kum = np.cumsum(np.abs(de)); i10 = int(np.searchsorted(kum, 0.1 * kum[-1])); i90 = int(np.searchsorted(kum, 0.9 * kum[-1]))
            yay = (i90 - i10) / n
            ok = hiz <= 12.0 and geri <= 0.5 and asma <= 0.5 and yay >= 0.35 and ust_uzak == 0.0 and kor == 0
            sonuc &= ok
            print(f'{yas:8s} {ad:16s} hız {hiz:5.1f}°/kare  geri {geri:.2f}°  aşma {asma:.2f}°  yayılım %{100 * yay:.0f}  '
                  f'uzakta yukarı {ust_uzak:.1f}°  koruma düzeltmesi {kor}  -> {"GEÇTİ" if ok else "KALDI"}')
            if ihlal:
                dmax = max(x[2] for x in ihlal); yuk = max(0.0, -min(x[1] for x in ihlal))
                print(f'{"":26s}uç ölçütü: {len(ihlal)} karede uç dışarıda ve el < +25° (kareler {ihlal[0][0]}..{ihlal[-1][0]}); '
                      f'o karelerde el yüze en çok {dmax:.1f} px uzak ({"el yüze/sakala değiyor" if dmax <= 1.0 else "değmiyor"}), '
                      f'yataydan en çok {yuk:.0f}° yukarı')
            else:
                print(f'{"":26s}uç ölçütü: ihlal yok')
    Fa = figur('fyt_sinir', 'yan_ayakta', 500, 1300, yas='genc', sepet=False)
    for pz in (dict(kol_ust=-150.0, kol_alt=0.0), dict(kol_ust=110.0), dict(kol_alt=40.0, el=200.0)):
        q = Fa._sinirla(pz); Sx, E, Wx, el = _kol_ileri(Fa.g, q)
        a1 = _aci(E - Sx); rel = _norm(el - _aci(Wx - E))
        ok = OMUZ[0] - 0.01 <= a1 <= OMUZ[1] + 0.01 and -70.01 <= rel <= 80.01 and (_norm(el) >= -0.01 or Fa.el_yuz_mesafe(q) < 24)
        sonuc &= ok
        print(f'sınır {pz} -> üst kol {a1:.1f}°, bilek {rel:.1f}°, el {_norm(el):.1f}° -> {"GEÇTİ" if ok else "KALDI"}')
    print('GEÇİŞ TESTİ:', 'GEÇTİ' if sonuc else 'KALDI')
    return sonuc


def _kayma_testi():
    """Basılı ayağın temas noktası (topuk/burun) dünyada kaymıyor mu; başlama ve durmada da."""
    F = figur('fyt', 'yan_yuruyen', 300, 1000, yas='genc')
    A0 = F.g['ayaklar'][1]['A']; H = np.array([-16., 12.]); T = np.array([44., 12.])
    def temas(d, ad, nokta):
        a = d[ad]; P = np.array([a['px'], a['py']])
        w = F.W(np.array([A0 + nokta]))[0]
        return _R(a['rot']) @ (w - P) + P + (a['dx'], a['dy'])
    for (t0, tdur) in ((0.0, None), (0.5, 4.0)):
        maks, onceki = 0.0, {}
        for i in range(720):
            pz = yuruyus(i / 120.0, 115.0, t0=t0, t_dur=tdur); d = F.durum(pz)
            for ad, off in (('ayak_yakin', 0.0), ('ayak_uzak', 0.5)):
                ps = (pz['adim'] + off) % 1; k = math.floor(pz['adim'] + off)
                if ps >= 0.6: onceki.pop(ad, None); continue
                anah = ('H' if ps < 0.1 else 'T', k); p = temas(d, ad, H if ps < 0.1 else T)
                if ad in onceki and onceki[ad][0] == anah: maks = max(maks, float(np.abs(p - onceki[ad][1]).max()))
                onceki[ad] = (anah, p)
        print(f'yürüyüş t0={t0} t_dur={tdur}: basılı ayak temas noktası en büyük kayma {maks:.4f} px')


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if '--yenile' in sys.argv: YENILE = True
    if '--kayma' in sys.argv: _kayma_testi()
    if '--gecis' in sys.argv: _gecis_testi()
    if '--sheet' in sys.argv: sheet()
