# sahneler.py — 11 animasyonlu sahne (tek zaman kaynağı: zaman.json'a yazılır)
import math, json, os, numpy as np, skia
from dunya import *
from bahce import *
from figur import Figur, cekis

G = 1000.0
OLAY = []          # (t, tür, açıklama, ana_mi)

def olay(t, tur, ack='', ana=True):
    OLAY.append(dict(t=round(t, 3), tur=tur, ack=ack, ana=ana))

_FIG = {}
def adam():
    if 'a' not in _FIG: _FIG['a'] = Figur(seed=11)
    return _FIG['a']

# cemaatin kıyafetleri: (kaftan, kuşak, sakal, renk ailesi)
KIYAFET = [('#2F5D46', '#C8A24A', '#3E2C22', 'y'), ('#6B4A35', '#3D6DB5', '#8A8378', 't'), ('#4A5E86', '#E8E0CC', '#6B5A48', 'm'), ('#7A2E2A', '#D9C79A', '#5A4636', 'k'), ('#3E5F5A', '#C8463B', '#2E2420', 'y'),
           ('#5B4F7A', '#E8E0CC', '#5A4636', 'e'), ('#2E4A3A', '#D9C79A', '#2E2420', 'y'), ('#8C6E45', '#C8463B', '#3E2C22', 't'), ('#4F7188', '#C8A24A', '#8A8378', 'm'), ('#8A4A3A', '#3D6DB5', '#6B5A48', 'k'),
           ('#6E3550', '#C8A24A', '#2E2420', 'e'), ('#A08A5C', '#7A2E2A', '#6B5A48', 't')]
def diger(i, sola=False):
    if ('d', i, sola) not in _FIG: r_, k_, s_, _ = KIYAFET[i]; _FIG['d', i, sola] = Figur(renk=r_, kusak=k_, sakal=s_, seed=40 + i, res=2.0, ayakta=False, sola=sola)
    return _FIG['d', i, sola]

def authored(sahne, D, ex, ey, t):
    """t anındaki kamerayla ekranda (ex,ey)'ye düşmesi için D katmanındaki yazar koordinatı"""
    s, ox, oy = sahne.matris(D, t)
    return W / 2 + (ex - W / 2 - ox) / s, H / 2 + (ey - H / 2 - oy) / s

# ================================================================ ortak gök
GOK_V = 54.0       # gök dokusunun rüzgârla yavaş kayması (px/sn): bulut kurdeleleriyle hemen hemen aynı hızda
# bulut kurdeleleri: (x, y, L, kalınlık, hız[, açık]) — yerleri bulut_yerlestir.py ile seçilir (bulutlar.json)
BULUT_VARSAYILAN = {
    'kapi': (2, [(-120, 300, 300, 17, 9), (90, 170, 240, 15, 7), (1110, 470, 270, 16, 10), (1530, 210, 220, 14, 8), (60, 470, 200, 13, 11), (570, 450, 210, 13, 10), (1560, 450, 230, 14, 9)]),
    'k1': None, 'k9': None, 'k10': None, 'k11': None,
    'd2': (4, [(-90, 230, 280, 16, 10), (570, 150, 230, 15, 8), (880, 300, 260, 16, 9), (1180, 470, 200, 13, 12), (-90, 430, 210, 13, 9), (630, 550, 190, 12, 11)]),
    'd4': (6, [(-50, 280, 290, 17, 9), (520, 170, 210, 14, 8), (1000, 340, 260, 16, 10), (1500, 230, 230, 15, 9), (250, 460, 170, 12, 10), (1250, 520, 200, 12, 9)]),
    'd5': (8, [(-80, 270, 270, 16, 9), (460, 160, 240, 15, 8), (960, 250, 260, 16, 9), (1500, 210, 240, 15, 10), (2130, 250, 250, 16, 9), (2500, 200, 230, 15, 8), (150, 450, 210, 13, 10), (1170, 150, 220, 13, 9), (2310, 370, 200, 12, 11)]),
    'd6': (9, [(-80, 270, 320, 18, 9), (460, 160, 190, 13, 11), (960, 250, 240, 15, 9), (1500, 210, 210, 14, 10)]),
    'd7': (10, [(-300, 280, 230, 15, 9), (300, 150, 290, 17, 8), (820, 300, 190, 13, 10), (1350, 200, 240, 15, 8), (-700, 420, 220, 14, 10), (1500, 470, 220, 13, 9), (1100, 520, 200, 12, 11)]),
    'd8': (12, [(-200, 230, 330, 18, 8), (380, 130, 200, 13, 9), (860, 260, 240, 15, 9), (1300, 160, 220, 14, 8), (150, 420, 160, 12, 9), (1050, 470, 200, 12, 10)]),
}
for _k in ('k1', 'k9', 'k10', 'k11'): BULUT_VARSAYILAN[_k] = BULUT_VARSAYILAN['kapi']
# ek, kısa kurdeleler (örnek görselde karede ~5 bulut): yerleri yine bulut_yerlestir.py seçer
for _k, (_sd, _l) in list(BULUT_VARSAYILAN.items()):
    BULUT_VARSAYILAN[_k] = (_sd, _l + [(0, 300, 190, 13, 10), (0, 300, 170, 12, 11), (0, 300, 210, 13, 9), (0, 300, 160, 12, 12)])
_BJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bulutlar.json')
BULUTLAR = json.load(open(_BJ, encoding='utf-8')) if os.path.exists(_BJ) else {}

def bulut_listesi(ad):
    seed, varsayilan = BULUT_VARSAYILAN[ad]
    return seed, [tuple(b) for b in BULUTLAR.get(ad, varsayilan)]

GOK_PAY = dict(k1=0, d2=-330, d4=-610, d5=-120, d6=-470, d7=-250, d8=-560, k9=-60, k10=-400, k11=-400)      # her sahne göğün başka bir yerinden başlar
def gok_katmani(sh, t0, ad):
    seed, bulutlar = bulut_listesi(ad)
    gk, gu = sp_gok('ana10', -1400, -420, 2560, 1500, seed=7), sp_gok_ust('ana5', -1900, -420, 2560, 1500, seed=19); pay = GOK_PAY[ad]
    sh.katman(8000).ekle(Dugum(gk, x=lambda t: pay + GOK_V * (t - t0)), Dugum(gu, x=lambda t: pay + 1.7 * GOK_V * (t - t0)))
    kat = sh.katman(5000)
    bulut_dugumleri(kat, bulutlar, t0, seed=seed)

def zemin_sp(ad, x0, x1, y0, y1, yol_ust=None, res=1.25, seed=3, yama=(), dip=None):
    """yama: [(x0, y0, x1, y1, dy)] yazar koordinatında; kutunun içi, dy kadar aşağıdaki komşu çayır dokusuyla yumuşak kenarlı kapatılır.
    dip: çitin yere değdiği y; temas gölgesi orada çimene düşer, yol çitten ayrı bir şerit olarak iki altın çizgiyle uzanır"""
    def f(k):
        cimen_zemin(k, x0, y0, x1, y1)
        if yol_ust is not None:
            p = yol([(x0, yol_ust[0]), (x1, yol_ust[0]), (x1, yol_ust[1]), (x0, yol_ust[1])])
            k.boya(p, 'toprak', mod='yatay', vurus_w=9, sapma=0.05, yogunluk=2.0, uzunluk=(4, 9), acik='#D8CBA4', koyu='#C3B48B', seyrek=0.1)
            if dip is None: k.golgele(p, (0, yol_ust[0]), (0, yol_ust[0] + 24), [(70, 54, 30, 78), (70, 54, 30, 0)])      # duvar ve çit dibinde temas gölgesi
            else: k.altin(yol([(x0, yol_ust[0]), (x1, yol_ust[0])], False), w=1.0)
            k.altin(yol([(x0, yol_ust[1]), (x1, yol_ust[1])], False), w=1.0)
        if dip is not None: k.golgele(yol([(x0, dip), (x1, dip), (x1, dip + 17), (x0, dip + 17)]), (0, dip), (0, dip + 17), [(20, 52, 30, 150), (20, 52, 30, 62), (20, 52, 30, 0)], [0, 0.42, 1])
    def uret():
        sp = parca(f, x0, y0 - 2, x1, y1, res, (0, 0), seed, perdah=0.010)      # düşük perdah: geniş düzlüklerde dikey açık-koyu kuşak görünmez
        for (a0, b0, a1, b1, dy) in yama:
            i0, i1 = [int(round((v - sp.ox) * res)) for v in (a0, a1)]; j0, j1 = [int(round((v - sp.oy) * res)) for v in (b0, b1)]; dj = int(round(dy * res))
            yy, xx = np.mgrid[j0:j1, i0:i1]; ken = 6.0 * res
            m = np.clip(np.minimum.reduce([xx - i0, i1 - 1 - xx, (yy - j0) * 1.6, (j1 - 1 - yy) * 1.6]) / ken, 0, 1)[..., None]
            hd = sp.arr[j0:j1, i0:i1, :3].astype(np.float32); ky = sp.arr[j0 + dj:j1 + dj, i0:i1, :3].astype(np.float32)
            sp.arr[j0:j1, i0:i1, :3] = np.clip(hd * (1 - m) + ky * m + 0.5, 0, 255).astype(np.uint8)
        return sp
    return onbellek('zemin4_' + ad, uret)

def sp_tarh_zemini(ad, x0, x1, y, alt=2700):
    """alçak beyaz kenar taşı (iki altın çizgi) ve önünde uçuk adaçayı zemin"""
    def f(k):
        bahce_zemini(k, x0, y + 13, x1, alt)
        k.golgele(yol([(x0, y + 14), (x1, y + 14), (x1, y + 32), (x0, y + 32)]), (0, y + 14), (0, y + 32), [(70, 84, 50, 96), (70, 84, 50, 0)])
        k.golgele(yol([(x0, y - 9), (x1, y - 9), (x1, y), (x0, y)]), (0, y - 9), (0, y), [(24, 58, 34, 0), (24, 58, 34, 70)])
        k.beyaz_boya(yol([(x0, y), (x1, y), (x1, y + 15), (x0, y + 15)]), 'yatay', vurus_w=4)
        k.altin(yol([(x0, y + 0.8), (x1, y + 0.8)], False), w=1.2); k.altin(yol([(x0, y + 14.2), (x1, y + 14.2)], False), w=1.2)
    return onbellek('tarhzemin1_' + ad, lambda: parca(f, x0, y - 10, x1, alt, 1.4, (0, 0), 27, perdah=0.006))

# ================================================================ kapı dünyası (sahne 1, 9, 10, 11)
KX = 1700.0          # kapı merkezi
ADAM_KAPI = 0.76     # kapı dünyasında adamın ölçeği (kapı açıklığı 400 px; adam ~335 px)
DUVAR_X0, DUVAR_X1 = 1150.0, 2650.0

def _kule(k, x, G_, h=430, w=96):
    p = skia.Path(); p.addRect(skia.Rect(x - w / 2, G_ - h, x + w / 2, G_))
    k.boya(p, DUVAR_TAS[0], mod='dikey', vurus_w=4.4, sapma=0.03, yogunluk=2.2, uzunluk=(5, 12), koyu=DUVAR_TAS[1], acik=DUVAR_TAS[2], seyrek=0.05)      # duvarla aynı krem taş
    k.golgele(p, (x - w / 2, 0), (x + w / 2, 0), [(120, 104, 92, 78), (120, 104, 92, 18), (255, 252, 244, 40), (120, 104, 92, 30)], [0, 0.35, 0.74, 1])      # ışık sağ üstten
    for sg in (-1, 1):
        k.altin(yol([(x + sg * w / 2, G_ - h), (x + sg * w / 2, G_)], False), w=1.3)
    alt_golge(k, x - w / 2, x + w / 2, G_ - h + 13, 24, (112, 112, 128, 108))
    kirmizi_bant(k, x - w / 2 - 6, x + w / 2 + 6, G_ - h, 14)
    mazgal_dizisi(k, x - w / 2, x + w / 2, G_ - h, 34, n=3, tas=MAZGAL_TAS)
    kemer_pencere(k, x, G_ - h + 120, 18, 48, cerceve='kirmizi')
    dikey_bant(k, x - w / 2 + 8, G_ - h + 30, G_ - 20, 10)
    dikey_bant(k, x + w / 2 - 18, G_ - h + 30, G_ - 20, 10)

# sığ nişler kapıya göre bakışımlı; 11. sahnede tesbih, kapıya en yakın niş ile kapı arasındaki düz şeridin önünde sarkar
MAZGAL = [(DUVAR_X0 + 48, KX - 220), (KX + 220, DUVAR_X1 - 48)]      # kuleden kapıya, kapıdan kuleye
NISLER = [KX + sg * d for sg in (-1, 1) for d in (316, 428, 540, 652, 764) if sg > 0 or d < 500]
SOL_SELVI = 1078    # yalnız 1. sahnede: bitişte kapının solundaki dar aralıkta, sağdaki selvinin eşi (geniş taçlı hurma orada yarım kalıyordu)
def kapi_dunyasi(sh, t0, ic_ravza=False, bulut='kapi', ic_ravza_yer=(712, 1155), agacsiz=(), kenar=None):
    """kapalı kapı; kilitli kanatları hemen ardından kilitli_kapi ya da gul_bahcesi (cizim_kapi.py) yerleştirir"""
    gok_katmani(sh, t0, bulut)   # her sahnenin bulutları ayrı yerleşir (bulut_yerlestir.py)
    if ic_ravza:
        def ic_bahce(k):
            cimen_zemin(k, -420, -6, 420, 300)      # yanında selvi yok: uçları kapının mazgalları arasından ve kadraj kenarından sızıyordu
            ravza(k, 0, 0, 0.68, False, seed=21)
        rv = onbellek('kd_ravza_ic9', lambda: parca(ic_bahce, -420, -560, 420, 300, 1.6, (0, 0), 21))
        # sahne 9: vinç sonunda kapının sağ ardında görünür; başta duvarın ardında gizli
        ic_rv = authored(sh, 4900, ic_ravza_yer[0], ic_ravza_yer[1], sh.t1 - 0.01)
        sh.katman(4900).ekle(Dugum(rv, x=ic_rv[0], y=ic_rv[1]))
    # uzak çayır ve uzak selviler (duvarın solundaki açık bahçenin ufku): uçları yürüyen adamın omuz hizasını geçmez, hiçbiri onun elinin ardına düşmez
    uzk = sh.katman(3000)
    uzk.ekle(Dugum(uzak_bant('1', -500, 1800, 872, 1012, seed=8)))
    for i, (x, h) in enumerate([(-60, 84), (28, 104), (196, 92), (738, 78), (782, 100), (930, 84), (985, 106), (1190, 90)]):
        uzk.ekle(Dugum(sp_selvi(h, 20, i % 4 + 30), x=x, y=892 + (i % 3) * 5, rot=salin(1.6, 3.2, i * 0.19)))
    # iç bahçe ağaç uçları (duvarın ardında). Yerler ekranda hesaplandı: kapının iki yanında birer ikişer ağaç; hiçbiri öbürünün
    # yaprağına binmez, kenarda yaprak ucu kalmaz. 9. sahnede Yeşil Kubbe'nin önü açıktır.
    ic = sh.katman(1300)
    agaclar = [('selvi', 2060, 470, 3)] if ic_ravza else \
              [('selvi', SOL_SELVI, 440, 1), ('selvi', 1745, 474, 0), ('selvi', 1862, 428, 2)]
    for tur, x, h, sd in agaclar:
        if x in agacsiz: continue           # o sahnenin kadraj kenarında dilim gibi kalan ağaç
        sp = sp_selvi(h, 64, sd)
        # dibi duvarın ardında: geniş salınım mazgalların üstünde yana kayma gibi okunur; az salınır ve ağaçlar aynı rüzgârla birlikte eğilir
        ic.ekle(Dugum(sp, x=x, y=1000, rot=salin(0.85, 3.6, x * 0.0005)))
    # dış bahçe (duvarın solu): iki selvi adamın arkasında kalır; yolunun üstünde, sarığının ardından yükselen ağaç yok
    db = sh.katman(1150)
    for i, (x, h) in enumerate([(24, 550), (272, 595)]):
        db.ekle(Dugum(sp_selvi(h, 70, i + 1), x=x, y=1000, rot=salin(1.7, 3.3, i * 0.37)))
    on_bahce = sh.katman(1000)
    CX = np.arange(-640, 1100, 235)
    for i, x in enumerate(CX):          # önce bütün çit blokları, sonra gül çalıları: hiçbir çalı sonraki bloğun altında kesilmez
        on_bahce.ekle(Dugum(sp_cit([196, 180, 188][i % 3], 62, i % 3), x=x, y=1000))
    for i, x in enumerate(CX):
        on_bahce.ekle(Dugum(sp_gul_cali(120, 80, i % 4), x=x + 208, y=1000, rot=salin(2.2, 3.4, i * 0.3)))
    # duvar + taç kapı
    def duvar_ciz(k):
        duvar(k, DUVAR_X0, DUVAR_X1, G, 330, seed=4, nisler=NISLER, mazgal=MAZGAL)
        _kule(k, DUVAR_X0, G); _kule(k, DUVAR_X1, G)
        tac_kapi(k, KX, G, seed=6)
    # perdah düşük: beyaz duvarda ışık lekesi gibi okunan yumuşak parlak bölge kalmaz
    dv = onbellek('kd_duvar11', lambda: parca(duvar_ciz, DUVAR_X0 - 70, 300, DUVAR_X1 + 70, G + 6, 2.0, (0, 0), 6, perdah=0.007))
    sh.katman(1000).ekle(Dugum(dv))
    # kapı kanatları
    ks = onbellek('kd_kanat_sol5', lambda: parca(lambda k: kapi_kanadi(k, KX, G, True), KX - 124, G - KAPI_H - 8, KX + 2, G + 2, 2.0, (KX - KAPI_W / 2, G), 7))
    kg = onbellek('kd_kanat_sag5', lambda: parca(lambda k: kapi_kanadi(k, KX, G, False), KX - 2, G - KAPI_H - 8, KX + 124, G + 2, 2.0, (KX + KAPI_W / 2, G), 8))
    dl = onbellek('kd_delik', lambda: parca(kilit_deligi, -6, -6, 6, 14, 4.0, (0, 0), 5))
    kat = sh.katman(1000); kx, ky = KILIT(KX, G)
    kat.ekle(Dugum(ks, x=KX - KAPI_W / 2, y=G), Dugum(kg, x=KX + KAPI_W / 2, y=G), Dugum(dl, x=kx, y=ky))
    # zemin (yol + çimen)
    zm = zemin_sp('kapi2', -900, 3400, G - 8, 2700, yol_ust=(G - 9, G + 44), res=1.25)   # yol çimenin üst kenarından başlar: duvar dibinde yeşil çizgi kalmaz
    sh.katman(1000).ekle(Dugum(zm))
    if kenar: sh.katman(1000).ekle(Dugum(sp_tarh_zemini(f'kapi_{kenar}', -500, 3200, kenar)))
    ot_serpme(sh, 1000, -700, 3300, G + 66, kenar - 16 if kenar else 1376, seed=5)
    return sh

SATIR = [(1424, 935, 30, 74), (1508, 885, 34, 84), (1602, 835, 38, 94), (1706, 785, 42, 104), (1820, 735, 46, 114), (1944, 685, 51, 126)]

# kapı önündeki yabani çayır: (y, D, baş boyu, öbek arası) — başlar mana bandının altında kalır
CAYIR_DERIN = [(1426, 930, 16, 138), (1480, 880, 20, 164), (1546, 815, 27, 204), (1672, 740, 36, 260), (1836, 655, 48, 336), (2050, 565, 64, 440)]      # yakın sıralar daha önde: kamera kayınca derinlik açılır
CAYIR_KAPI = [(1384, 958, 16, 140), (1468, 912, 20, 166), (1572, 855, 26, 200), (1700, 785, 32, 246), (1852, 712, 39, 306), (2036, 645, 47, 370)]
def kapi_cicekleri(sh, seed=28, tref=None, satirlar=None, ekran=None, tas=None):
    cayir(sh, tref if tref is not None else (sh.t0 + sh.t1) / 2, satirlar or CAYIR_KAPI, seed, ekran=satirlar is not None if ekran is None else ekran, tas=tas, kok=1.15)

# ================================================================ SAHNE 1 (0 – 8.2)
# güvercin yolları: (t0, t1, yol(u, i), ölçek, tohum, ters yön, gecikme) — bulut_yerlestir kuşların yolunu engel sayar
GUV1 = dict(t0=-2.0, t1=2.35, yol=lambda u, i: (lerp(-105, 1525, u) - (0, 40, 74)[i], 536 - (0, 52, -10)[i] - 174 * u), sc=0.85, seed=3, ara=(0.0, 0.12, 0.34))   # ilk karede havadadırlar; adamın önünden sağa süzülüp üçü de kadrajın dışına çıkınca biter
GUV9 = dict(t0=72.5, t1=76.1, yol=lambda u, i: (lerp(2060, 900, u) + i * 100, 268 - i * 24 - 40 * u), sc=0.85, seed=9, flip=True)   # sağdaki boş gökten, Kubbe'nin aleminin üstünden sola

def sahne1():
    T0, T1 = 0.0, 8.2
    X0 = 459.1           # duruşu 10. sahnedekiyle aynı yer (x=1570.6): profili, kemerin altın dalına değil düz ahşaba düşer
    def x_adam(t):
        if t <= 5.4: return X0 + 190 * t
        s = min(t - 5.4, 0.9)
        return X0 + 190 * 5.4 + 190 * (s - s * s / (2 * 0.9))
    def kam(t):
        # önce adamla birlikte yürür, 1,2'den sonra yavaşça ondan öne geçip kapıya açılır. Duvarın süs dizileri karede en çok üçte bir
        # adım kayar (daha hızlısı titreşir); yumuşayarak durur, durduğu yerde kilide doğru itiş başlar
        u = yolculuk_u(t, 1.2, 6.0, 1.0, 1.8)
        cx = 552 + 150 * yumusak_dur(t, 4.2, 1.8) + 383 * u + 6 * yumusak_kalk(t - 5.4, 0.8)
        z = lerp(1.36 + 0.03 * t, 1.0 + 0.022 * t, u)
        p = yolculuk_u(t, 6.3, 8.2, 0.7, 1.2)
        cx = lerp(cx, 1716, p); cy = lerp(lerp(968, 950, u), 870, p); z = lerp(z, 1.46, p)
        return cx, cy, z
    sh = Sahne(T0, T1, kam, 'kapiya_yuruyus')
    kapi_dunyasi(sh, T0, bulut='k1', kenar=1304); kilitli_kapi(sh)
    fg = adam()
    sh.katman(1000).ekle(fg.yuruyen(x_adam, y=G + 18, sc=ADAM_KAPI, adim=280, t_dur=5.95, kirp_anlar=(1.35, 4.6, 7.2)))
    # güvercinler: soldan sağa, bulutların altından
    kat = Dugum(); sh.katmanlar.insert(2, (1250, kat))      # gök ve bulutların hemen önü, kapının ardı
    guvercin_suru(kat, GUV1['t0'], GUV1['t1'], GUV1['yol'], n=3, sc=GUV1['sc'], seed=GUV1['seed'], flip=GUV1.get('flip', False), ara=GUV1.get('ara', 0.18), kal=0.0)      # kadraj dışına çıkınca biter: kamera hızlanınca yeniden görünmezler
    kapi_cicekleri(sh, satirlar=[(1342, 950, 14, 124), (1392, 912, 18, 148), (1470, 858, 23, 182), (1576, 795, 30, 228), (1712, 722, 40, 292), (1884, 640, 53, 376), (2090, 560, 68, 480)], ekran=False, tas=1304)
    olay(0.0, 'acilis', 'bahçe yolu, adam yürür', ana=False)
    olay(1.2, 'yolculuk', 'kamera kapıya yolculuk')
    olay(6.3, 'itis', 'adam durur, kamera kilide iter')
    return sh

# ================================================================ SAHNE 2 (8.2 – 14.85) Ravza ve havuz
def akan_su(ad, x0, y0, x1, y1, t0, sure, kenar, hiz=(5.0, 14.0)):
    """rüzgârla çok yavaş akan su: altta örtücü boya, üstte seyrek vuruşlar; ikisi ayrı hızda kayar. kenar: suyun kıyısı (yol)"""
    kat = []
    for i, (v, a) in enumerate(zip(hiz, (dict(), dict(dolgu=False, yog=0.8, alfa=(0.30, 0.58))))):
        xa = x0 - v * sure - 4; kat.append((v, onbellek(f'su1_{ad}_{i}', lambda xa=xa, a=a, i=i: parca(lambda k: su_boya(k, yol([(xa, y0), (x1, y0), (x1, y1), (xa, y1)]), **a), xa, y0, x1, y1, 1.25, (0, 0), 9 + i, perdah=0.007))))
    def ciz(cv, t, a):
        p = skia.Paint(AntiAlias=True, Alphaf=a); cv.save(); cv.clipPath(kenar, skia.ClipOp.kIntersect, True)
        for v, sp in kat: cv.save(); cv.translate(sp.ox + v * (t - t0), sp.oy); cv.scale(1 / sp.res, 1 / sp.res); cv.drawImage(sp.img, 0, 0, SAMP, p); cv.restore()
        cv.restore()
    return Dugum(ciz=ciz)

def sahne2():
    T0, T1 = 8.2, 14.85
    def kam(t):
        cx = lerp(546, 528, (t - T0) / 3.3); cy = 960; z = 1.16 - 0.15 * (t - T0) / 3.3      # önce yalın bir geri çekiliş, sonra tek yönde (sola) süzülüş: kamera hiç yön değiştirmez
        u = yolculuk_u(t, 11.5, 14.6, 1.2, 1.9)
        return lerp(cx, 360, u), lerp(cy, 980, u), lerp(z, 1.10, u) + 0.018 * yumusak_kalk(t - 13.9, 0.8)      # bitişte Ravza'nın kaidesi sağda, dış selvi solda tümüyle kadrajda; minarenin alemi güvenli alanda (y≥290)
    sh = Sahne(T0, T1, kam, 'ravza_havuz')
    gok_katmani(sh, T0, 'd2')  # minare/alemle hiç kesişmez (cakisma.py)
    sh.katman(3000).ekle(Dugum(uzak_bant('2', -700, 1900, 884, 1012, seed=12)))      # uzak çayır; uzak selvi yok: kamera kayarken öndeki selvilerin ardında kalıp onlara yapışık bir çıkıntı gibi okunurlardı
    # güvercinler (ilki 9,4'te görünür, üçüncüsü mana penceresinden önce; katman Ravza'dan ve çitten önce eklenir, yani onların ardında çizilir): güllü çitin ardından,
    # Ravza ile sağdaki selvinin arasındaki boşluktan havalanır, selviye değmeden ucunun ~90 px üstünden sağa süzülür.
    # Kubbenin ardından ya da minarenin önünden geçmezler; kuyruklar birbirine değmeyecek aralıkla gelirler.
    # Yol hafif kavislidir, gövde tırmanırken 50°'ye dek dikleşir; aralar eşit değildir (tek sıra asansör gibi durmaz).
    ucus = ucus_yolu([(866, 1090), (862, 940), (840, 805), (829, 670), (836, 530), (868, 400), (940, 312), (1070, 268), (1290, 262)])
    guvercin_suru(sh.katman(1000), 8.95, 11.75, lambda u, i: (ucus(u)[0] + (0, 10, -4)[i] * (1 - 0.6 * u), ucus(u)[1] - (0, 12, 26)[i] * u),
                  n=3, sc=0.9, seed=8, ara=(0.0, 0.35, 0.70), dik=50, uyum=0.86, havalan=True, suzul=(1.9, 2.6))
    rv = onbellek('r2_ravza4', lambda: parca(lambda k: ravza(k, 540, G, 1.0, True, seed=5), 180, 330, 900, G + 4, 1.6, (0, 0), 5))
    ana = sh.katman(1000)
    for x, h, sd in [(118, 610, 1), (925, 600, 2), (-60, 520, 3)]:      # üçüncüsü yolculukla kadraja girer; hiçbiri kenarda yarım kalmaz
        ana.ekle(Dugum(sp_selvi(h, 72, sd), x=x, y=G + 2, rot=salin(1.7, 3.5, sd * 0.3)))
    ana.ekle(Dugum(rv))
    # Ravza'nın iki yanında güllü alçak çit (1. sahnedeki bahçenin çiti): güvercinler onun ardından havalanır
    cb = [(-700, -502), (-520, -312), (-330, -122), (-140, 78), (60, 200), (812, 1018), (1000, 1228), (1210, 1418), (1400, 1620)]
    for i, (a, b) in enumerate(cb): ana.ekle(Dugum(sp_cit(b - a, 58, i % 3), x=a, y=G))
    for i, x in enumerate((-512, -134, 146, 1006, 1216)): ana.ekle(Dugum(sp_gul_cali(120, 80, i % 4), x=x, y=G, rot=salin(2.0, 3.4, i * 0.3)))
    def hv(k):
        p = yol([(-700, G - 2), (1800, G - 2), (1800, G + 40), (-700, G + 40)])
        k.beyaz_boya(p, 'yatay', vurus_w=5)
        k.altin(yol([(-700, G - 1.6), (1800, G - 1.6)], False), w=1.5)      # beyaz minare ile beyaz kenar taşını ayırır
        kirmizi_bant(k, -700, 1800, G + 26, 12, baklava=True)
        havuz(k, -700, G + 48, 1800, 1362)
        p = yol([(-700, 1356), (1800, 1356), (1800, 1392), (-700, 1392)]); k.beyaz_boya(p, 'yatay', vurus_w=5)      # havuzun beri kenar taşı
        k.altin(yol([(-700, 1357), (1800, 1357)], False), w=1.4); kirmizi_bant(k, -700, 1800, 1378, 11, baklava=True)
        bahce_zemini(k, -700, 1391, 1800, 2500)
        k.golgele(yol([(-700, 1391), (1800, 1391), (1800, 1412), (-700, 1412)]), (0, 1391), (0, 1412), [(70, 84, 50, 90), (70, 84, 50, 0)])
    hz = onbellek('r2_havuz7', lambda: parca(hv, -700, G - 4, 1800, 2500, 1.25, (0, 0), 9, perdah=0.006))
    sh.katman(1000).ekle(Dugum(hz), akan_su('havuz', -460, G + 48, 1360, 1356, T0, T1 - T0, yol([(-460, G + 48.4), (1360, G + 48.4), (1360, 1355.6), (-460, 1355.6)])))
    # havuzda dalga çizgileri (düşük karşıtlık, yavaş)
    r = np.random.default_rng(11)
    dalgalar = [(r.uniform(-500, 1600), r.uniform(1070, 1345), r.uniform(40, 110), r.uniform(4, 9), r.random()) for _ in range(46)]
    def dalga_ciz(cv, t, a):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2, StrokeCap=skia.Paint.kRound_Cap)
        for (x, y, L, v, f) in dalgalar:
            ph = (t / 3.2 + f) % 1.0
            al = math.sin(math.pi * ph) ** 2
            p.setColor(skia.Color(190, 222, 230, int(70 * al * a)))
            xx = x + v * t
            q = skia.Path(); q.moveTo(xx - L / 2, y); q.quadTo(xx, y - 3, xx + L / 2, y)
            cv.drawPath(q, p)
    sh.katman(1000).ekle(Dugum(ciz=dalga_ciz))
    # havuzun önündeki tarhlar: türler sırayla, aralarında alçak budanmış çit; ön planda örnek görseldeki uzun çiçekli dallar
    for (ey, D, tur, s, ara, sira, sd, ch) in ((1470, 960, 'beyaz_gul', 24, 47, 2, 1, 22), (1606, 880, 'lale', 34, 66, 2, 2, 30), (1792, 790, 'karanfil', 46, 82, 2, 3, 40), (2012, 700, 'beyaz_gul', 58, 112, 1, 4, 0)):
        tarh(sh, 12.0, ey, D, tur, s, ara, sira, sd, cit_h=ch)
    on = sh.katman(760)
    on.ekle(dal(860, -1, 'karanfil', 'beyaz_gul', 2, -20, 2000, faz=0.55))      # yolculukla soldan kadraja giren tek dal
    olay(8.2, 'kesme', 'Ravza ve havuz')
    olay(9.4, 'guvercin', 'güvercinler bahçeden havalanır')
    olay(11.5, 'yolculuk', 'kamera minareye (dellâl)')
    return sh

# ================================================================ SAHNE 3 (14.85 – 18.6) Mushaf
import cizim_oda as oda                            # oda çizimleri kendi adıyla anılır: ortak adları örtmez
def sahne3():
    T0, T1 = 14.85, 18.6
    def kam(t):
        z0 = 1.0 + 0.04 * (t - T0)
        u = yolculuk_u(t, 16.2, 18.4, 0.9, 1.3)
        return 540, lerp(965, 899, u), lerp(z0, 1.20, u) + 0.022 * yumusak_kalk(t - 17.8, 0.7)      # bitişte pencerenin tezhip kuşağı üst kenardan ~50 px aşağıda durur
    sh = Sahne(T0, T1, kam, 'mushaf')
    # pencereden görünen yer: gök ve kurdele birlikte kayar; bütün Ravza yeşil çayırda, iki yanında rüzgârla salınan selviler
    gk3 = onbellek('oda_gok1', lambda: parca(lambda k: gok(k, -100, 100, 900, 760), -100, 100, 900, 760, 1.6, (0, 0), 37))      # tohum: pencerede asılı kumaş gibi okunan yatay koyu vuruş yok
    bl3 = onbellek('oda_bulut2', lambda: parca(lambda k: bulut(k, 0, 0, 94, t=8.8, seed=2), -86, -36, 86, 36, 2.6, (0, 0), 2))      # küçük Ravza ile aynı uzaklıkta: açıklığın iki kenarına ve alemlere hiç yaklaşmaz
    V3 = 38.0      # pencere dar: kurdele sahne boyunca kemerin içinde bütün kalır
    sh.katman(3400).ekle(Dugum(gk3, x=lambda t: V3 * (t - T0)), Dugum(bl3, x=lambda t: 485 + V3 * (t - T0), y=294))
    mk = sh.katman(1500)      # denizliğe yakın derinlik: itiş boyunca ön sıranın çiçekleri hiç kesilmez, Ravza hep yeşilin üstündedir
    mk.ekle(Dugum(onbellek('oda_cayir2', lambda: parca(oda.cayir_zemini, 300, oda.MZ - 50, 800, oda.MZ + 110, 2.4, (0, 0), 2))))
    for j, (x, h, w_) in enumerate([(419, 180, 25), (668, 168, 20)]): mk.ekle(Dugum(onbellek(f'oda_selvi3_{j}', lambda h=h, w_=w_, j=j: parca(lambda k: selvi(k, 0, 0, h, w_, seed=21 + j), -0.7 * w_, -h - 8, 0.7 * w_, 4, 2.4, (0, 0), 21 + j)), x=x, y=oda.MZ - 3, rot=salin(1.4, 3.2 + 0.5 * j, 0.4 * j)))
    mk.ekle(Dugum(onbellek('oda_ravza4', lambda: parca(oda.ravza_ve_cicekler, 330, oda.MZ - 270, 770, oda.MZ + 30, 2.4, (0, 0), 2))))
    mk.ekle(Dugum(ciz=oda.uzaklik_tulu))
    sh.katman(1120).ekle(Dugum(onbellek('oda_kasa_ici4', lambda: parca(oda.pencere_ici, oda.EKS - oda.PW / 2 - 18, oda.PB - oda.PH - 22, oda.EKS + oda.PW / 2 + 18, oda.PB + 22, 2.0, (0, 0), 6))))      # duvarın kalınlığı
    ana = sh.katman(1000)
    ana.ekle(Dugum(onbellek('oda_duvar6', lambda: parca(oda.oda_duvari, -24, -24, 1104, oda.HY0 + 2, 1.8, (0, 0), 4, perdah=0.007))))
    pn = onbellek('oda_pano5', lambda: oda.soluk(parca(oda.pano_demeti, -90, -400, 90, 4, 2.2, (0, 0), 5), oda.SIVA, 0.47))
    for x in oda.PANO_X: ana.ekle(Dugum(pn, x=x, y=oda.PB))
    ana.ekle(Dugum(onbellek('oda_hali11', lambda: parca(oda.oda_halisi, -24, oda.HY0 - 2, 1104, 1940, 1.7, (0, 0), 7, perdah=0.010))))
    ana.ekle(Dugum(onbellek('oda_golge5', lambda: parca(oda.temas_golgeleri, 60, 670, 1020, 1060, 1.0, (0, 0), 1, kagit=0, perdah=0))))
    ana.ekle(Dugum(onbellek('oda_mushaf3', lambda: parca(lambda k: (oda.rahle(k), oda.mushaf(k)), 330, 690, 750, oda.RA + 6, 2.4, (0, 0), 8))))
    # iki yanda çini vazo: lale, karanfil, lale; saplar ağızdan çıkar, dipleri yerinde kalır
    vz, vo = [onbellek(f'oda_vazo{a}2', lambda f=f: parca(f, -52, -162, 52, 12, 2.6, (0, 0), 9)) for a, f in (('', oda.vazo), ('_on', oda.vazo_onu))]
    for i, vx in enumerate(oda.VAZO_X):
        ana.ekle(Dugum(vz, x=vx, y=oda.VAZO_Y))
        for j, (dx, ox, tur, s, boy, eg, yp) in enumerate([(-9, -46, 'lale', 36, 88, -0.54, ((0.14, -1.0, 58, 17.5), (0.60, -0.62, 30, 10))), (9, 44, 'lale', 36, 70, 0.64, ((0.14, 1.0, 58, 17.5), (0.52, 0.58, 28, 9.5))), (0, 4, 'karanfil', 42, 114, 0.06, ((0.40, 0.80, 28, 10), (0.55, -0.80, 27, 9.5), (0.70, 0.80, 23, 8.5)))]):
            if i: dx, ox, eg, yp = -dx, -ox, -eg, tuple((u, -a, L, w) for u, a, L, w in yp)                 # sağdaki demet soldakinin aynası
            cc = onbellek(f'oda_vazocicek3_{j}{"s" if i else ""}', lambda a=(tur, s, ox, boy, eg, yp): parca(lambda k: oda.vazo_cicegi(k, a[0], a[1], a[2], a[3], a[4], a[5]), -100, -215, 100, 6, 2.4, (0, 0), 3))
            ana.ekle(egilen(cc, vx + dx, oda.VAZO_Y - oda.VZ_H + 1, salin(2.2, 3.1 + j * 0.35 + i * 0.2, i * 0.3 + j * 0.27)))
        ana.ekle(Dugum(vo, x=vx, y=oda.VAZO_Y))
    olay(14.85, 'kesme', 'Mushaf, kürsü, pencere')
    olay(16.2, 'itis', 'kamera Mushaf\'a iter')
    return sh

# ================================================================ SAHNE 4 (18.6 – 22.9) güllü yolda yürüyüş
RV4 = dict(D=3000.0, x=768.0, y=820.0, s=0.60)   # uzakta, ufuktaki çayır bandının üstünde; kesmeden itibaren görünür
X4 = lambda t: 982 - 155 * (22.9 - t)            # yürüyen adam; sonda eli ile uzaktaki sol selvi arasında gök görünür
YOL_GUL4 = [20.5, 20.85, 21.2]                   # 21,32'deki mana penceresinden önce üç adım
def kam4(t):
    """kamera adamla birlikte yürür: adam ekranda 262 → 174'e sezilmeden, tek yönde kayar"""
    z = 1.04 + 0.022 * (t - 18.6)
    return X4(t) - (lerp(262, 174, (t - 18.6) / 4.3) - 540) / z, 950, z

def sahne4():
    T0, T1 = 18.6, 22.9
    sh = Sahne(T0, T1, kam4, 'gullu_yol')
    gok_katmani(sh, T0, 'd4')
    uz = sh.katman(RV4['D'])
    uz.ekle(Dugum(uzak_bant('4', -700, 2000, RV4['y'] - 14, 1070, seed=6)))
    X, Y = RV4['x'], RV4['y']      # yol Ravza'nın kapısından kıvrılarak iner, çalıların arasındaki açıklıktan adamın yoluna kavuşur
    gx = authored(sh, 1000, 560, 1000, 22.7)[0]                  # çalı sırasındaki açıklık (ana düzlem x)
    P4 = [(X + 58 * math.sin(math.pi * v) * v ** 0.25, Y + 1 + 199 * v) for v in np.linspace(0, 1, 13)]      # tek, yumuşak kıvrım: hiçbir yerinde köşe yok
    uz.ekle(Orgu(onbellek('yol4n', lambda: parca(lambda k: kivrimli_yol(k, P4, 26, 92), X - 60, Y - 2, X + 140, Y + 202, 2.0, (0, 0), 3)),
                 yol_makasi(sh, RV4['D'], lambda y: yol_ortasi(P4, 26, 92)(y)[0], Y + 1, gx, G - 10), nx=2, ny=40))
    for dx, h, sd in ((-214, 214, 1), (206, 236, 2)): uz.ekle(Dugum(sp_selvi(h, 34, sd + 40), x=X + dx, y=Y + 6, rot=salin(1.4, 3.4, sd * 0.2)))
    uz.ekle(Dugum(sp_ravza_uzak(), x=X, y=Y))
    sv = sh.katman(1300)
    r = np.random.default_rng(4)
    # selvi yerleri ekranda hesaplandı: hiçbir anda Ravza'ya ya da adamın sarığına değmez, yavaş anlarda kenarda yarım kalmaz
    # dipleri yolun kenarında değil, onun biraz gerisindeki çayırdadır: daha derinde durdukları için kenar boyunca kayar gibi görünmezler
    for i, (x, h) in enumerate([(148, 452), (authored(sh, 1300, 826, 0, 22.8)[0], 446), (authored(sh, 1300, 1006, 0, 22.8)[0], 402)]):
        sv.ekle(Dugum(sp_selvi(h, 62, i), x=x, y=982, rot=salin(1.7, 3.3, r.random())))
    ana = sh.katman(1000)
    # gül çalıları: boyları, gül sayıları ve gül dizilişleri değişir; dokuz çalılık dizide hiçbiri yanındakine benzemez, kimisi komşusuna yaslanır
    # aralarındaki açıklık: yol buradan Ravza'ya sapar (sağdaki kıvrımı da açıkta kalır)
    CALI4 = [(152, 104, 4, 22, 30), (126, 86, 2, 24, 31), (184, 120, 5, 25, 34), (144, 98, 3, 24, 30), (166, 112, 5, 22, 33), (126, 86, 2, 24, 35), (184, 120, 5, 25, 30), (152, 104, 4, 22, 32), (144, 98, 3, 24, 35)]; L4 = []
    for yon, x, i in ((-1, gx - 46, 4), (1, gx + 124, 0)):
        while -480 < x < 2780:
            w, h, n_, s_, sd = CALI4[i % 9]; L4.append((x + yon * w / 2, w, h, n_, s_, sd)); x += yon * (w + (6, -10, 5, -7, 8)[i % 5]); i += yon
    for xx, w, h, n_, s_, sd in sorted(L4):
        fz = r.random(); on_ = xx - X4(YOL_GUL4[0])              # adamın önündeki çalılar goncadır; "sünnetidir" denince ondan Ravza'nın yoluna doğru açılır
        if on_ < 60: ana.ekle(Dugum(sp_gul_cali(w, h, sd, n=n_, s=s_), x=xx, y=G + 2, rot=salin(2.0, 3.3, fz)))
        else: acilan_cali(ana, xx, G + 2, w, h, sd, YOL_GUL4[min(2, int((on_ - 60) / 150))], n=n_, s=s_, rot=salin(2.0, 3.3, fz))
    zm = zemin_sp('yol4b', -700, 3000, G - 8, 2600, yol_ust=(G - 9, G + 44), res=1.25)
    ana.ekle(Dugum(zm), Dugum(sp_yol_agzi('4', 80, 150, 36), x=gx, y=G - 10, sx=agiz_olcegi(sh, RV4['D'], lambda y: yol_ortasi(P4, 26, 92)(y)[1], gx, G - 10, 80)))
    ana.ekle(Dugum(sp_tarh_zemini('4_1344', -700, 2400, 1344, alt=2500)))      # mana bandının altında komşu sahnelerdeki aynı kenar taşı ve adaçayı zemin
    ot_serpme(sh, 1000, -700, 2400, G + 66, 1344 - 16, seed=6)
    sh.katman(1000).ekle(adam().yuruyen(X4, y=G + 18, adim=250, t0=T0, kirp_anlar=(19.6, 22.0)))
    cayir(sh, 20.8, [(1446, 930, 17, 142), (1500, 880, 21, 168), (1574, 815, 28, 208), (1694, 740, 37, 264), (1852, 655, 49, 338), (2060, 565, 65, 442)], 6, turler=('lale', 'beyaz_gul', 'sumbul', 'karanfil'), tas=1344, kok=1.15)
    olay(18.6, 'kesme', 'güllü yolda yürüyüş: kamera adamla kayar, uzakta Ravza')
    olay(20.5, 'gul', '"sünnetidir": adamın önündeki yol 3 adımda güllenir')
    return sh

# ================================================================ SAHNE 5/6 dünyası: diz çökmüş adam, güller, uzakta Ravza ve ona varan yol
# Ravza uzak bir çayır bandının üstünde (D=1800), iki yanında birer selvi; önünden inen yol çitteki açıklığa varır. 5. sahnenin
# yolculuğu bu açıklığın karşısında, Ravza ortada ve bakışımlı olarak biter: salavat yolu Ravza'ya ulaşır.
RV5 = dict(D=1800.0, x=700.0, y=878.0, s=0.68)
BANT5_UST = 866.0
KAPI5 = (786.0, 872.0)          # çitteki açıklık (ana düzlem x): varışta yolun ve Ravza'nın tam altında
YOL5 = sum(KAPI5) / 2
MX5 = 290.0          # diz çökmüş adamın sırtı (yazar x)
GUL5 = [  # (t, x, s, sap) — güller çitin önünde; başları Ravza'nın tabanının altında kalır, hiçbiri yolun açıklığını örtmez
    (26.6, 556, 50, 0.84),
    (29.1, 640, 47, 0.70), (30.6, 724, 50, 0.92),              # "Evet" ve "rahmettir"
    (34.47, 922, 48, 0.90), (35.2, 1006, 50, 0.72),            # yolculukta, kadrajın içinde açılır (ikincisi "salavat"ta)
    (22.9, 1098, 48, 0.88),      # adamla ilk gül arası boştur: 6. sahnenin salavat gülü orada açılacak
]
GUL6 = [(26.6, 568, 42, 1.17), (29.1, 635, 45, 0.86), (22.9, 701, 39, 1.24)]      # yakın planda iri güller, adamdan Ravza'ya doğru dizilir
GUL6_YENI = (41.9, 492, 50, 0.82)                                      # "salavatı kendine": en irisi, tam önünde açılır

def kam5(t):
    d = t - 22.9
    z = 1.09 * math.exp(0.0074 * d); cx = 390 + 21.7 * d         # hiç durmayan yana süzülme: Ravza, adam ve ön çiçekler ayrı hızda kayar (derinlik)
    # yolculuk (33.7 → 37.3): kamera Ravza'nın karşısına varır; yavaşlarken çok yavaş itiş yumuşakça devreye girer, hiç durup yeniden kalkmaz
    u = yolculuk_u(t, 33.7, 37.3, 1.2, 2.2)
    w = klamp((t - 35.1) / 2.2); e = 2.2 * (w ** 3 - w ** 4 / 2) + max(0.0, t - 37.3)      # hız rampasının integrali
    cx = lerp(cx, 822, u) + 3 * e; z = lerp(z, 1.62, u) + 0.05 * e
    return cx, 1000 - 92 / z, z

def kam6(t):
    a = (t - 39.6) / 5.6                                         # filmin tek yakın planı ("öyle ise sen"): tek, sakin itiş; sırtı kenardan ≥50 px içeride
    z = 1.70 * (1.92 / 1.70) ** a
    return lerp(414, 472, a), 1000 - 92 / z, z

def sp_ravza_yakin():
    return onbellek('ravza_uzak054c', lambda: parca(lambda k: ravza(k, 0, 0, 0.54, True, seed=12), -182, -400, 164, 4, 2.4, (0, 0), 12))

def sp_ravza_uzak():
    return onbellek('ravza_uzak061c', lambda: parca(lambda k: ravza(k, 0, 0, 0.60, True, seed=12), -200, -440, 180, 4, 1.6, (0, 0), 12))

def uzak_bant(ad, x0, x1, ust, alt, seed=5):
    def f(k):
        r = np.random.default_rng(seed)
        xs = np.linspace(x0, x1, 28)
        pts = [(x, ust + 5 * math.sin(x / 260 + 1.3) + 3 * math.sin(x / 97) + r.normal(0, 1.2)) for x in xs]
        p = yumusak_yol([(x0, alt)] + pts + [(x1, alt)], True, 0.35)
        k.boya(p, '#7EAB86', mod='yatay', vurus_w=10, sapma=0.05, yogunluk=2.0, uzunluk=(4, 9),
               koyu='#6C9B78', acik='#98BE9C', seyrek=0.06)
    return onbellek('bant2_' + ad, lambda: parca(f, x0, ust - 26, x1, alt, 1.25, (0, 0), seed))

def sp_yol5():
    """Ravza'nın kaidesinden çitteki açıklığa genişleyerek inen yol; pivot kaide altı"""
    def f(k):
        def kenar(sg):
            q = skia.Path(); q.moveTo(sg * 24, -2); q.cubicTo(sg * 27, 40, sg * 34, 70, sg * 52, 110); q.lineTo(sg * 60, 150); return q
        L = skia.Path(kenar(1)); L.lineTo(-60, 150); L.lineTo(-52, 110); L.cubicTo(-34, 70, -27, 40, -24, -2); L.close()
        k.boya(L, 'toprak', mod='yatay', vurus_w=5, sapma=0.05, yogunluk=2.0, uzunluk=(3, 7), acik='#D8CBA4', koyu='#B9A87C', seyrek=0.08)
        k.altin(kenar(1), w=1.0); k.altin(kenar(-1), w=1.0)
    return onbellek('yol5', lambda: parca(f, -64, -4, 64, 152, 2.2, (0, 0), 3))

TESBIH5 = [float(a + d) for a, d in zip(np.arange(23.5, 45.2, 1.05), np.random.default_rng(3).uniform(-0.09, 0.09, 40))]      # tane çekişleri (iki sahnede ortak)
KIRP5 = (24.3, 28.6, 32.1, 40.6, 43.9)
def dunya5(sh, t0, guller, gok, rv, selviler, bloklar, agiz=YOL5, kenar=1284, mx=MX5):
    """rv: (x, sprite); selviler: [(Ravza'ya uzaklık, boy, tohum)]; bloklar: çit blokları [(x0, x1)]"""
    gok_katmani(sh, t0, gok); X, sp = rv
    uz = sh.katman(RV5['D'])
    uz.ekle(Dugum(uzak_bant('5', -900, 2700, BANT5_UST, 1130)))
    uz.ekle(Orgu(sp_yol5(), yol_makasi(sh, RV5['D'], lambda y: X, 880, agiz, G - 8, X, 880), nx=2, ny=24, x=X, y=880, sc=1.0))
    uz.ekle(Dugum(sp, x=X, y=RV5['y']))
    for dx, h, sd in selviler: uz.ekle(Dugum(sp_selvi(h, 52, sd), x=X + dx, y=884, rot=salin(1.5, 3.6, 0.4 + dx * 0.0004)))
    ana = sh.katman(1000)
    for i, (a, b) in enumerate(bloklar): ana.ekle(Dugum(sp_cit(int(b - a), 64, i % 5 + 4), x=a, y=G + 4))
    zm = zemin_sp('cimen5y', -800, 3300, G - 6, 2700, (G + 14, G + 46), res=1.4, dip=G - 6)      # çitin önünden 1. ve 4. sahnedeki gibi bir yürüyüş yolu geçer: Ravza'nın yolu ona kavuşur
    ana.ekle(Dugum(zm))
    ana.ekle(Dugum(sp_yol_agzi('5', 84, 128, 46, True, us=3.4, pay=16), x=YOL5, y=G - 8, sx=agiz_olcegi(sh, RV5['D'], lambda y: 2 * float(np.interp(y - 880, [-2, 40, 70, 110, 150], [24, 28.5, 36.5, 52, 60])), YOL5, G - 8, 84, 86.0)))
    ana.ekle(Dugum(sp_tarh_zemini(f'5_{kenar}', -800, 2700, kenar)))      # mana bandının altında alçak kenar taşı ve uçuk adaçayı bahçe zemini
    ot_serpme(sh, 1000, -300, 1700, G + 60, kenar - 16, seed=7)
    gk = sh.katman(990)                  # güller (çitin önünde, bandın üstünde)
    for j, (t, x, s, *sap) in enumerate(guller):                       # sapların boyu değişir: güller tek hizada dizilmez
        gul_acilisi(gk, t if t > t0 else -1.0, x, G - 6, s=s, seed=j + 3, sap=sap[0] if sap else (1.08, 0.86, 1.22, 0.96, 1.16, 0.90)[j % 6])
    r = np.random.default_rng(31)          # çitin ve güllerin dibinde ot kümeleri: ikisi de çimenden çıkar, düz bir çizgiye oturmaz
    for x in sorted([x_ + q for _, x_, *_ in guller for q in (-7, 9)] + [x_ for x_ in np.arange(-500, 1600, 46) + r.uniform(-15, 15, 46) if all(abs(x_ - g[1]) > 24 for g in guller)]):
        if not (agiz - 72 < x < agiz + 72): gk.ekle(Dugum(sp_ot(int(r.integers(9, 13)), int(r.integers(0, 6))), x=x, y=G + r.uniform(-3, 2), rot=salin(r.uniform(2.2, 3.0), r.uniform(1.6, 2.4), r.random())))
    sh.katman(1000).ekle(adam().diz_cokmus(mx, y=G + 6, sc=1.3, cek=cekis(TESBIH5, 0.30), anlar=TESBIH5, kirp_anlar=KIRP5))

def sahne5():
    T0, T1 = 22.9, 39.6
    sh = Sahne(T0, T1, kam5, 'diz_salavat')
    rv = onbellek('ravza_uzak068c', lambda: parca(lambda k: ravza(k, 0, 0, 0.68, True, seed=12), -226, -500, 204, 4, 2.0, (0, 0), 12))
    dunya5(sh, T0, GUL5, 'd5', (RV5['x'], rv), [(-241, 330, 1), (246, 350, 2)],
           [(-520, -312), (-330, -102), (-120, 102), (84, 276), (258, 432), (414, KAPI5[0]), (KAPI5[1], 1228), (1210, 1418), (1400, 1620)], mx=MX5 - 30)      # kapı 829'da (yolun ucu); çit adamın ve güllerin arkasında iki sahnede de kesintisiz: öbekler omuz omuza. Adam, eli ile sol selvi arasında gök kalacak kadar geride
    cayir(sh, 28.3, [(1426, 925, 17, 130), (1470, 890, 21, 152), (1530, 845, 26, 182), (1602, 790, 33, 224), (1716, 725, 42, 280), (1862, 650, 54, 356), (2046, 570, 68, 450)], 21, turler=('lale', 'karanfil', 'sumbul'), tas=1284, kok=1.15)
    olay(22.9, 'kesme', 'diz çökmüş adam, tesbih; uzakta Ravza')
    olay(26.0, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(26.6, 'gul', 'ilk gül')
    olay(29.1, 'gul', '"Evet": ikinci gül')
    olay(30.0, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(30.6, 'gul', '"rahmettir": üçüncü gül')
    olay(33.7, 'yolculuk', 'kamera güllerin önünden Ravza\'nın yoluna varır')
    olay(34.47, 'gul', 'yolculuğun içinde iki gül açar (ikincisi "salavat"ta)', ana=False)
    return sh

def sahne6():
    T0, T1 = 39.6, 45.2
    sh = Sahne(T0, T1, kam6, 'diz_yakin')
    dunya5(sh, T0, GUL6 + [GUL6_YENI], 'd6', (612.0, sp_ravza_yakin()), [(196, 300, 2)],
           [(-520, -312), (-330, -102), (-120, 102), (84, 276), (258, 432), (414, 906), (888, 1110), (1092, 1310)], kenar=1190)      # yol 5. sahnedeki açıklığa iner: ağzı kadrajın hemen sağında kalır
    cayir(sh, 42.0, [(1470, 930, 25, 190), (1566, 855, 33, 240), (1700, 765, 44, 312), (1900, 680, 58, 404)], 6, turler=('lale', 'sumbul', 'karanfil'), tas=1190, kok=1.15)
    olay(39.6, 'kesme', 'adama yakın plan; önünde Ravza')
    olay(41.3, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(41.9, 'gul', 'önünde iri bir gül açar')
    return sh

# ================================================================ SAHNE 7 (45.2 – 54.27) ümmet
def sahne7():
    T0, T1 = 45.2, 54.27      # kesme "hadsiz"den (54,31) hemen önce: tamamlanan gül yolu bir an görülür
    def kam(t):
        # kesmeden sona tek bir geri çekiliş: önce ağır (saniyede ~%2), 46,4'ten sonra hızlanır; kenardaki kimse kadrajdan çıkıp yeniden girmez
        u = yolculuk_u(t, 46.4, 54.9, 1.6, 3.6)
        z = lerp(0.88, 0.70, u) * (1 + 0.050 - 0.050 * yumusak_dur(t - T0, 1.2, 2.6) / 2.5)
        return 629 + 8 * (t - 53.9), 900, z
    sh = Sahne(T0, T1, kam, 'ummet')
    gok_katmani(sh, T0, 'd7')
    r = np.random.default_rng(15)
    sh.katman(1900).ekle(Dugum(uzak_bant('7b', -1900, 3100, 918, 1100, seed=9)))      # ufukta soluk bir tepe çizgisi (4–6. sahnelerdeki gibi)
    pl = sh.katman(1300)
    for i, x in enumerate([-900, -620, -360, 1590, 1800, 2040]):      # sağdaki ilk hurma sahne bitene kadar kadraj dışında (kenarda yalnız yaprak ucu kalıyordu)
        pl.ekle(Dugum(sp_hurma(int(r.uniform(330, 390)), i % 3), x=x, y=962, rot=salin(2.2, 3.7, r.random())))
    sv = sh.katman(1080)
    SELVI7 = (-760, -480, 162, 932, 1560, 1840)
    for i, x in enumerate(SELVI7):
        sv.ekle(Dugum(sp_selvi(int(r.uniform(500, 580)), 70, i % 4), x=x, y=962, rot=salin(1.7, 3.4, r.random())))
    ana = sh.katman(1000)
    rv = onbellek('r7_ravza4', lambda: parca(lambda k: ravza(k, 0, 0, 0.92, True, seed=17), -310, -640, 300, 4, 1.4, (0, 0), 17))
    ana.ekle(Dugum(rv, x=540, y=962))
    zm = zemin_sp('cimen7b', -1700, 2800, 958, 3300, None, res=1.0)
    ana.ekle(Dugum(zm))
    ot_serpme(sh, 1000, -900, 2000, 1052, 1560, s=19, seed=9)
    # Ravza'nın dibinde iki tarh (önünde budanmış alçak çit, arkada sümbül, önde lale); ortası gül yoluna açık
    th = sh.katman(1000); q = np.random.default_rng(23)
    for x0, x1 in ((288, 494), (582, 788)):
        for tur, y, s, ara, kay in (('sumbul', 976, 12, 17.5, 0.0), ('lale', 984, 12, 17.5, 0.5)):
            for i in range(int((x1 - x0 - 14) / ara + 1 - kay)):
                x = x0 + 9 + (i + kay) * ara + q.normal(0, 0.7); th.ekle(egilen(sp_cicek(tur, s, int(q.integers(0, 3))), x, y + q.normal(0, 0.6), ruzgar(x, q, 2.7), sc=q.uniform(0.92, 1.06)))
        th.ekle(Dugum(sp_cit(x1 - x0, 15, 41 + x0 % 3, res=2.0), x=x0, y=993))
    # ümmet: Ravza'nın etrafında at nalı biçiminde büyük bir halka; hepsinin yüzü Ravza'ya dönük (x<540 sağa, x>540 sola bakar).
    # Arkadaki sıralar Ravza'nın iki yanından başlar, mana bandının iki yanından iner (bandın ortası boş kalır), önde bütün genişliğe yayılır.
    # Ölçüler sahnenin son kadrajında verilir: (ekranda dip y, D, ekrandaki boy, adım, kayma, sol iç sınır, sağ iç sınır)
    TR = 53.9; BOY = 306.0; n = 0; sh.saf = []             # saf: denetim için (D, x, y, ölçek, yön)
    KANAT7 = [(1016, 1000, 46, 47, 0.0, 226, 800), (1036, 985, 52, 50, 0.5, 227, 744), (1068, 965, 62, 62, 0.0, 186, 812), (1114, 945, 76, 76, 0.5, 156, 918),
              (1178, 925, 92, 92, 0.0, 126, 950), (1264, 905, 112, 112, 0.5, 100, 976), (1370, 880, 134, 134, 0.0, 78, 1000)]
    rs = np.random.default_rng(61)                            # zikrederken hafif salınış: dizler yerinde, herkes kendi ritminde
    giyen = []                                               # yerleşenler: (x, y, kıyafet). Aynı kaftan üç buçuk adam boyu içinde yinelenmez, yakın tonlar yan yana gelmez
    def kiyafet(ex, ey, boy):
        c = r.uniform(0, 0.3, len(KIYAFET))
        for X, Y, v in giyen:
            q = 3.5 - math.hypot(ex - X, ey - Y) / boy
            if q > 0: c[v] += 3 * q; c[[i for i, k in enumerate(KIYAFET) if k[3] == KIYAFET[v][3]]] += 0.9 * max(0.0, q - 1.6)
        return int(np.argmin(c))
    def kisi(kat, D, ex, ey, boy, sol, uzak, ana_adam=False):
        nonlocal n
        s_ = sh.matris(D, TR)[0]; ex += r.normal(0, boy * 0.03) * (0.3 if boy >= 150 else 1.0); x, y = authored(sh, D, ex, ey + r.normal(0, 1.6), TR); sc = boy / BOY / s_ * r.uniform(0.97, 1.03)
        n += 1; f = adam()
        if not ana_adam: v = kiyafet(ex, ey, boy); giyen.append((ex, ey, v)); f = diger(v, not sol)
        sal = salin(0.7 if uzak else 0.85, rs.uniform(3.4, 4.8), rs.random())
        if uzak: g = f.diz_cokmus(x, y=y, sc=sc, flip=not sol, nefes_faz=r.random(), uzak=True); g.rot = sal; kat.ekle(g); return
        an = [float(T0 + r.uniform(-1.0, 0.1) + 1.12 * q + r.uniform(-0.1, 0.1)) for q in range(9)]                         # herkes kendi ritminde çeker
        g = f.diz_cokmus(x, y=y, sc=sc, flip=not sol, cek=cekis(an, 0.30), anlar=an, nefes_faz=r.random(), izgara=(8, 24, 10, 10)); g.rot = sal; kat.ekle(g); sh.saf.append((D, x, y, sc, 1 if not sol else -1))
    def selvi_dibi(D, ex, ey, boy):                           # selvinin dibinde kimse oturmaz (gövde bir sarığın tepesinden yükseliyormuş gibi okunur)
        x = authored(sh, D, ex, ey, TR)[0]
        return ey < 1090 and any(abs(sh.ekran(D, x, 0, t)[0] - sh.ekran(1080, q, 0, t)[0]) < 0.46 * boy / BOY * 164 * sh.matris(D, t)[0] / sh.matris(D, TR)[0] + 9 for q in SELVI7 for t in (T0, 48.0, 51.0, TR))
    for ey, D, boy, adim, kay, ics, icd in KANAT7:
        kat = sh.katman(D)
        for sol in (True, False):
            ex = (ics if sol else icd) + (-1 if sol else 1) * kay * adim; sira = 0
            while -150 < ex < 1270:
                if not selvi_dibi(D, ex, ey, boy): kisi(kat, D, ex - (15 if (D, sol, sira) == (965, True, 2) else 0), ey, boy, sol, boy < 100)      # 15: sahnenin ağır başlangıcında kenarda yalnız etek ucu görünmesin
                ex += (-1 if sol else 1) * adim; sira += 1
    # ön sıralar: şaşırtmalı örgü, ortada güllerin yolu açık. Sonraki her sırada baş, önündeki iki adamın arasındaki boşluğun tam ortasına düşer
    KOL_ON, KOL_ARKA, BAS_X = 108.0, 56.0, 3.0               # diz çökmüş figür: dizin öne, eteğin arkaya uzanışı; başın ekseni (birim ölçekte)
    ONS7 = [(1500, 850, 152), (1630, 815, 172), (1782, 775, 196), (2018, 730, 228)]; ilk = [172 + 166 * i for i in range(5)]; ex_ = {}
    for j, (ey, D, boy) in enumerate(ONS7):
        kat = sh.katman(D); k_ = boy / BOY; orta = sh.ekran(D, 532, 0, TR)[0]          # Ravza'nın ve gül yolunun ekseni
        for yon in (-1, 1):
            if j == 0: ex = [yon * q for q in ilk]
            else:
                px, pk_ = ex_[yon]; dis = [(px[i] + px[i + 1]) / 2 - yon * ((KOL_ON - KOL_ARKA) / 2 * pk_ - (BAS_X + 8.0) * k_) for i in range(len(px) - 1)]      # 8: burun ile öndekinin ayakkabısı arasında pay
                ad = abs(px[1] - px[0]); ex = ([dis[0] - yon * ad] if j % 2 == 0 else []) + dis + [dis[-1] + yon * ad]
            ex_[yon] = (ex, k_)
            for i, e in enumerate(ex):
                if -190 < orta + e < 1270: kisi(kat, D, orta + e, ey, boy, yon < 0, False, ana_adam=(j == 0 and yon < 0 and i == 1))
    # salavat gülleri (52.4, 4 adım): ortadaki yolda önden arkaya kesintisiz bir dalga; yazı çekilince (53,50) yol yazının hizasını geçip Ravza'nın kapısına varır
    # öbekler ikişer ve birer şaşırtmalı; her öbek başka dizilişte, uzaklaştıkça küçülüp sıklaşır. Ölçüler ekranda verilir (son kadraj): dibi y, baş boyu b
    adimlar = [52.4, 52.77, 53.14, 53.50]; ADIM_Y = [2002, 1640, 1400, 1255, 1016]; q = np.random.default_rng(71); sh.guller, sh.obek7 = [], []; ey, k = 1996.0, 0
    while ey > 1020:
        u = (ey - 1010) / 975; b = lerp(4.8, 17.0, u); D = float(np.interp(ey, [1010, 1036, 1068, 1114, 1178, 1264, 1370, 1500, 1630, 1782, 2002], [1000, 985, 965, 945, 925, 905, 880, 850, 815, 775, 730])) - 1.0
        m = sh.matris(D, TR)[0]; s = max(5, int(round(b / m))); kat = sh.katman(D); adm = next(i for i in range(4) if ey > ADIM_Y[i + 1]); ta0 = adimlar[adm] + (0.30, 0.30, 0.30, 0.19)[adm] * (ADIM_Y[adm] - ey) / (ADIM_Y[adm] - ADIM_Y[adm + 1])
        for j, dx in enumerate((-2.55, 2.55) if k % 2 == 0 else (0.0,)):
            ex = sh.ekran(D, 532, 0, TR)[0] + (dx + q.uniform(-0.28, 0.28)) * b; x, y = authored(sh, D, ex, ey + q.uniform(-0.3, 0.3) * b, TR); ta = ta0 + 0.03 * j; sd = int(q.integers(0, 3))
            x, d, cv, _ = basizi(sh).obek_yeri(D, ['gul'], x, y, s, int(q.integers(0, 4)), sd, 1.0, bool(q.random() < 0.5), adim=(0, .2, -.2, .4, -.4))
            gul_obegi(kat, ta, x, y, s, d, sd, q, flip=cv, hiz=(1.0, 1.1, 1.3, 1.95)[adm]); sh.guller.append((D, x, y, s, ta)); sh.obek7.append((D, x, y, s, d, sd, cv, ta))
        ey -= 2.25 * b; k += 1
    olay(45.2, 'kesme', 'Ravza bahçesi')
    olay(46.4, 'yolculuk', 'uzun geri çekiliş: etrafta oturan ümmet')
    sh.katmanlar.sort(key=lambda q: -q[0] if q[0] < 1000 else -1e6)      # 1000'den yakın katmanlar arkadan öne
    olay(52.4, 'gul', 'ortadaki yolda güller 4 adımda Ravza\'ya varır')
    return sh

# ================================================================ SAHNE 8 (54.27 – 65.9) diyar diyar
# Kavisli tepeler uzaklaştıkça açılır ve mavileşir; Ravza ortadaki tepede, önünden inen yol vadiye kavuşur. Her tepede köyler ve
# tepenin eğimini izleyen gül tarlaları. Tarlalar Ravza'dan dışa doğru halka halka açılır: "hadsiz bir kesretle".
X8 = 560.0
F8 = dict(
    dag=[(-900, 600), (-420, 545), (-60, 524), (140, 546), (330, 624), (505, 660), (690, 626), (900, 540), (1120, 498), (1420, 556), (1700, 588), (2000, 540)],      # Ravza'nın ardında bel verir: kubbe ve alemler sırta teğet geçmez, göğe karşı durur
    uzak=[(-900, 640), (-560, 690), (-180, 630), (220, 690), (560, 668), (900, 696), (1240, 632), (1620, 700), (2000, 650)],
    ravza=[(-900, 880), (-420, 838), (0, 806), (330, 776), (560, 768), (800, 778), (1130, 812), (1520, 846), (2000, 890)],
    on=[(-900, 900), (-420, 884), (-60, 890), (240, 948), (560, 992), (880, 962), (1180, 902), (1500, 880), (2000, 900)],
    kiyi=[(-1100, 1100), (-500, 1080), (-120, 1108), (260, 1082), (560, 1096), (900, 1076), (1260, 1106), (1700, 1080), (2200, 1100)],
    yakin=[(-1100, 1425), (-420, 1460), (60, 1507), (520, 1557), (980, 1521), (1420, 1468), (2150, 1420)])
YOL8 = [(X8, 776), (X8 + 10, 806), (X8 + 66, 846), (X8 + 88, 888), (X8 + 26, 938), (X8 - 34, 990), (X8 - 20, 1060)]
ADIM8 = [55.8, 56.3, 56.8, 57.3, 57.8, 58.3]; ADIM8B = [61.5, 61.9, 62.3, 62.7, 63.1]; ADIM8C = [63.9, 64.3, 64.7]
def sahne8():
    T0, T1 = 54.27, 65.9
    def kam(t):
        z0 = 1.115 - 0.011 * yumusak_dur(t - T0, 3.39, 1.0); u = yolculuk_u(t, 57.2, 66.7, 2.0, 3.6)      # baştan sona tek geri çekiliş: önce ağır, 57,2'den sonra belirgin
        return 420 + 30 * (t - T0), 965, lerp(z0, 0.72, u)
    sh = Sahne(T0, T1, kam, 'diyarlar'); gok_katmani(sh, T0, 'd8'); X0, X1 = -900, 2000; F = {q: egri(p) for q, p in F8.items()}
    sh.katman(4600).ekle(Dugum(onbellek('s8_dag2', lambda: parca(lambda k: arazi(k, F['dag'], X0, X1, 830, '#A9BBD6', '#98ACCB', '#BCCBE1', kenar=0.8), X0, 440, X1, 830, 1.4, (0, 0), 3))))
    # --- tepeler ve köyler
    KOY = {'uzak': (0.30, 11, [(-640, -560), (-250, -120), (30, 100), (296, 386), (850, 920), (1170, 1310), (1560, 1650)]),
           'ravza': (0.48, 31, [(-560, -430), (-330, -180), (-70, 60), (150, 290), (850, 990), (1080, 1240), (1330, 1480)]),
           'on': (0.72, 51, [(-620, -440), (-260, -20), (120, 260), (850, 1010), (1130, 1360), (1480, 1660)]),
           'yakin': (1.0, 71, [(-760, -480), (-270, 70), (840, 1030), (1150, 1500), (1660, 1880)])}
    def koyler(k, ad):
        s, sd, L = KOY[ad]
        for i, (a, b) in enumerate(L): koy(k, F[ad], a, b, s, sd + i, cami=i % 2 == 1)
    def c_uzak(k): arazi(k, F['uzak'], X0, X1, 910, '#97BFB0', '#88B2A3', '#ACCFC1'); koyler(k, 'uzak')
    def c_ravza(k):
        arazi(k, F['ravza'], X0, X1, 1170, '#6FAA7C', '#639E72', '#86BB8E'); koyler(k, 'ravza')
        kivrimli_yol(k, YOL8, 13, 62)
        ravza(k, X8, 777, 0.36, True, seed=31, hilal=1.6)
    def c_on(k): arazi(k, F['on'], X0, X1, 1340, '#579463', '#4C8857', '#6FA877'); koyler(k, 'on')
    def kiyi():
        ust = [(float(x), float(F['kiyi'](x))) for x in np.linspace(-1100, 2200, 240)]; return ust, yol([(-1100, 1840)] + ust + [(2200, 1840)])
    def c_gol(k):                                                                                               # suyun üstündeki ışık ve kıyı çizgisi; suyun kendisi altında akar (akan_su)
        ust, p = kiyi()
        k.golgele(p, (0, 1076), (0, 1220), [(150, 196, 206, 92), (150, 196, 206, 0)])                       # uzak kıyıda su daha açık
        k.cizgi(yol([(x, y + 3) for x, y in ust], False), (222, 236, 234, 130), w=2.6)
    def c_yakin(k): arazi(k, F['yakin'], -1100, 2150, 2820, '#4F8A56', 'cimen_koyu', '#6A9F63', 13); koyler(k, 'yakin')
    kat = {}
    for ad, D, f, y0, alt, a, b, res in (('uzak', 3200, c_uzak, 560, 910, X0, X1, 1.8), ('ravza', 2000, c_ravza, 470, 1170, X0, X1, 2.0), ('on', 1400, c_on, 740, 1340, X0, X1, 2.0),
                                         ('gol', 1000, c_gol, 1060, 1840, -1100, 2200, 1.2), ('yakin', 800, c_yakin, 1250, 2820, -1100, 2150, 1.4)):
        if ad == 'gol': sh.katman(D).ekle(akan_su('gol', -320, 1060, 1800, 1840, T0, T1 - T0, kiyi()[1], (6.0, 17.0)))
        sh.katman(D).ekle(Dugum(onbellek({'gol': 's8c_gol3', 'yakin': 's8c_yakin2', 'uzak': 's8c_uzak2'}.get(ad, 's8c_' + ad), lambda f=f: parca(f, a, y0, b, alt, res, (0, 0), 4, perdah=0.008)))); kat[ad] = sh.katman(D)
    # --- suyun parıltıları (yavaş, düşük kontrastlı)
    r = np.random.default_rng(17); dalgalar = [(r.uniform(-900, 2000), r.uniform(1126, 1666), r.uniform(46, 130), r.uniform(5, 11), r.random()) for _ in range(104)]
    def dalga_ciz(cv, t, a):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, StrokeCap=skia.Paint.kRound_Cap)
        for x, y, L, v, f in dalgalar:
            p.setColor(skia.Color(178, 214, 224, int(88 * math.sin(math.pi * ((t / 3.4 + f) % 1.0)) ** 2 * a))); xx = x + v * t
            q = skia.Path(); q.moveTo(xx - L / 2, y); q.quadTo(xx, y - 4, xx + L / 2, y); cv.drawPath(q, p)
    kat['gol'].ekle(Dugum(ciz=dalga_ciz))
    # --- gül tarlaları: her tepede, eğimi izleyen mekik biçimli tarlalar; Ravza'ya uzaklığa göre 10 halka: ilki kesmede açık, altısı ilk dalgada, en dıştaki üçü son dalgada
    q = np.random.default_rng(5); N = {}; yol_x = yol_ortasi(YOL8, 13, 62)
    def tarlalar(ad, siralar, s, halka, uygun=None, son=None, yer=None):
        P = []
        for j, (dy, h, w0, w1, ara) in enumerate(siralar):
            x = X0 + q.uniform(0, 120)
            while x < X1:
                w = q.uniform(w0, w1); xc = x + w / 2; x += w + ara * q.uniform(0.8, 1.25); n = min(9, int(abs(xc - X8) / halka)); ta = -1.0 if n == 0 else (ADIM8 + ADIM8C)[n - 1]
                if son is not None and j == son: ta = ADIM8B[min(1, int(abs(xc - X8) / 420))]
                fn, dy_, h_ = (F[ad], dy, h) if yer is None else yer(j, xc, dy, w, h, s * (1 + 0.12 * j))
                if fn is None: continue
                g_ = [g for g in tarla(fn, xc, dy_, w, h_, s * (1 + 0.12 * j), ta, q) if uygun is None or uygun(*g[:3])]
                P += [g for g in g_ if sum(abs(g[0] - o[0]) < 1.5 * g[2] and abs(g[1] - o[1]) < 1.5 * g[2] for o in g_) >= 4]      # yolun kestiği tarladan tek başına kalan gül olmasın
                if ta > 0: ses_kayit(tur='gul', kat=kat[ad], t=ta + 0.1, x=xc, y=float(fn(xc)) + dy_, s=2 * s)
        N[ad] = P; return P
    # öndeki tepenin tarlaları göl kıyısına oturur: su hiçbir anda güllerin üstünden geçmez, en alt sıra ile su arasında bir karış çimen kalır
    gx = np.linspace(X0, X1, 300); su = np.full(300, 1e9)
    for t in np.arange(T0, T1 + 0.4, 0.4):
        e = np.array([authored(sh, 1400, *sh.ekran(1000, float(x), float(F['kiyi'](x)), t)[:2], t)[:2] for x in np.linspace(-1100, 2200, 260)]); su = np.minimum(su, np.interp(gx, e[:, 0], e[:, 1], left=1e9, right=1e9))
    def on_yer(j, xc, dy, w, h, s):
        xs = np.linspace(xc - w / 2, xc + w / 2, 7); sirt = np.array([float(F['on'](x)) for x in xs]); ust = sirt + 8 + 0.55 * s; alt = np.interp(xs, gx, su) - 13 - 1.6 * s      # en üst ve en alt sıranın merkezi bu aralıkta kalır
        if j == 1: ust = np.minimum(sirt + 70, alt - 40) + 13 + 1.7 * s                                      # ilk sıranın altında yer kalmışsa
        h2 = min(h, float((alt - ust).min()))
        if h2 < (14 if j == 0 else 26): return None, 0, 0
        orta = np.minimum(np.maximum(sirt + dy, ust + h2 / 2), alt - h2 / 2); return (lambda x: float(np.interp(x, xs, orta))), 0.0, h2
    def ravza_uygun(x, y, s):                                     # Ravza'nın dibinde ve yolun üstünde gül yok; tarlalar yolun iki yanına yaslanır
        px, pw = yol_x(y - s * 0.4); return abs(x - px) > pw / 2 + 0.85 * s and not (X8 - 104 < x < X8 + 100 and y < 777 + 1.6 * s)
    kat['uzak'].ekle(GulTarlasi(tarlalar('uzak', [(26, 17, 70, 130, 20), (56, 20, 90, 160, 24), (92, 24, 110, 190, 28)], 5.2, 74), '#97BFB0', 0.30, goz=12))
    kat['ravza'].ekle(GulTarlasi(tarlalar('ravza', [(36, 25, 110, 190, 22), (77, 32, 130, 230, 26), (127, 39, 150, 260, 30), (186, 44, 170, 280, 34)], 8.4, 68, ravza_uygun), '#6FAA7C', 0.10, goz=24))
    kat['on'].ekle(GulTarlasi(tarlalar('on', [(50, 40, 160, 270, 30), (112, 44, 190, 310, 36)], 13.0, 72, son=1, yer=on_yer), '#579463', 0.0, goz=32))
    # --- yakın kıyı: baştan beri açık lale, karanfil ve sümbül öbekleri; ikinci dalgada aralarında gül öbekleri yükselir
    SAT = [(112, 21, 172), (196, 26, 200), (298, 32, 236), (424, 38, 278), (572, 45, 326)]
    yer = [(j, x, float(F['yakin'](x)) + dy) for j, x, dy in serpistir([(dy, a) for dy, _, a in SAT], -980, 2060, q)]; yer.sort(key=lambda g: g[2])
    gulmu = [t_ == 'g' for t_ in tur_sec([(x, y) for _, x, y in yer], ('g', 'c'), q, 1.6)]
    tr = iter(tur_sec([(x, y) for (_, x, y), g in zip(yer, gulmu) if not g], ('lale', 'sumbul', 'karanfil'), q)); sh.guller = []; basizi(sh).kok = 1.15; dikilen = []
    for (j, x, y), g in zip(yer, gulmu):
        s = SAT[j][1]; d, sd, cv = int(q.integers(0, 4)), int(q.integers(0, 3)), bool(q.random() < 0.5); tur = 'gul' if g else next(tr); en = basizi(sh).obek_yeri(800, [tur] + [v for v in ('lale', 'sumbul', 'karanfil') if not g and v != tur], x, y, s, d, sd, 1.0, cv, birak=1.2)
        if en is None: continue
        x, d, cv, tur = en; n = min(4, int(abs(x - X8) / 235)); ta = ADIM8B[n] + q.uniform(0, 0.10) if g else None
        b = bitki_yaz(sh, tip='o', D=800.0, tur=tur, s=s, sd=sd, sc=1.0, ta=ta, x=x, y=y, d=d, flip=cv); rg = ruzgar(x, q, 2.4); x, y, d, cv = b['x'], b['y'], b['d'], b['flip']
        if not g: dikilen.append((y, lambda a=(sp_obek(tur, s, d, sd), x, y, rg, 1.0, cv): kat['yakin'].ekle(egilen(*a)))); continue
        dikilen.append((y, lambda a=(ta, x, y, s, d, sd, None, cv, 1.0, rg): gul_obegi(kat['yakin'], *a))); sh.guller.append((800, x, y, s, ADIM8B[n]))
    for _, fn in sorted(dikilen, key=lambda q: q[0]): fn()
    for ad, D in (('uzak', 3200), ('ravza', 2000), ('on', 1400)): sh.guller += [(D, x, y, s, t) for x, y, s, t in N[ad]]
    cayir(sh, 65.0, [(1850, 660, 46, 330), (1996, 555, 62, 440)], 41, turler=('lale', 'gul', 'sumbul', 'karanfil'), agirlik=(1, 2, 1, 1), acilan=lambda ex: ADIM8C[min(2, int(abs(ex - 540) / 230))], kok=1.15)      # geri çekilişle kadraja giren en yakın sıralar; gülleri son dalgada açılır
    olay(54.27, 'kesme', 'diyar diyar tepeler, köyler ve göl')
    olay(55.8, 'gul', 'gül tarlaları Ravza\'dan dışa doğru açılır, 6 adım')
    olay(57.2, 'yolculuk', 'geri çekiliş: diyarlar genişler', ana=False)
    olay(61.5, 'gul', 'güller göl kıyısına ve yakın kıyıya yayılır, 5 adım')
    olay(63.9, 'gul', '"parlak bir surette ispat eder": en dıştaki halka da güllenir, 3 adım')
    return sh

# ================================================================ SAHNE 9 (65.9 – 74.4) hazine kapısı, vinç
def sahne9():
    T0, T1 = 65.9, 74.4
    # Başta Yeşil Kubbe taç kapının ardında gizlidir (kapı ortanın sağında; kanatlar ve kilit arayüz şeridinin dışında. Daha sola alınırsa Kubbe erken görünür);
    # vinç sağa ve yukarı süzülürken kule sola çekilir, Ravza kulenin sağında duvarın üstünde belirir.
    # Bitiş kadrajı: kapı x 58–532, tepesi ~y 480, duvar üstü ~820; Yeşil Kubbe ~500–820, sağ ucu arayüz şeridinin dışında (~890).
    # Beyaz kaidesi duvarın ardındadır: krem mazgalların arkasında yalnız kubbenin yeşili durur, iki açık ton birbirine karışmaz.
    # Yükseliş yana süzülmeden 0,35 sn geç başlar: Kubbe'nin alemi kapının yanından korniş bandının altında (~24 px) belirir, banda değmez.
    def kam(t):
        a = yumusak_dur(t - T0, 4.6, 1.0)          # yavaş itme vincin altında sürerken söner; görüntü hiç donmaz
        z = 1.0 + 0.034 * a; b = yumusak_kalk(t - 73.1, 0.8)
        u = yolculuk_u(t, 70.7, 73.5, 1.2, 1.6)
        v = yolculuk_u(t, 71.05, 73.675, 1.2, 1.6)
        return lerp(1480 + 17 * (t - T0), 1925, u) + 10 * b, lerp(960, 770, v), lerp(z, 1.04, u) + 0.025 * b
    sh = Sahne(T0, T1, kam, 'hazine_vinc')
    kapi_dunyasi(sh, T0, ic_ravza=True, bulut='k9', ic_ravza_yer=(720, 928), kenar=1346); kilitli_kapi(sh)
    guvercin_suru(sh.katman(1600), GUV9['t0'], GUV9['t1'], GUV9['yol'], n=3, sc=GUV9['sc'], seed=GUV9['seed'], flip=GUV9.get('flip', False), ara=GUV9.get('ara', 0.18))
    kapi_cicekleri(sh, seed=30, satirlar=CAYIR_DERIN, tref=68.0, tas=1346)
    olay(65.9, 'kesme', 'hazine kapısı')
    olay(70.7, 'yolculuk', 'kamera duvarın üstüne yükselir, içeride Yeşil Kubbe')
    olay(GUV9['t0'], 'guvercin', 'güvercinler')
    return sh

# ================================================================ SAHNE 10 (74.4 – 78.9) anahtar
from cizim_kapi import KALK, CEVIR, kilitli_kapi, anahtarli, cevirme, ince_dunya, gul_bahcesi, kapi_tarhi, son_kam
def sahne10():
    T0, T1 = 74.4, 78.9
    def kam(t):
        u = yolculuk_u(t, 75.0, 77.1, 0.8, 1.1)       # anahtar kalkarken tek itiş; Besmele'de kadraj kilidin üstünde dinlenir
        return lerp(1647, 1669, u), lerp(813, 890, u), 1.70 * (2.14 / 1.70) ** u * (1 + 0.008 * (t - T0))
    sh = Sahne(T0, T1, kam, 'anahtar')
    kapi_dunyasi(sh, T0, bulut='k10', agacsiz=(1745, SOL_SELVI)); ince_dunya(sh); kilitli_kapi(sh, delik_aci=lambda t: -180 * cevirme(t))
    sh.katman(1000).ekle(anahtarli(adam(), 1570.6, G + 18, ADAM_KAPI, kirp_anlar=(75.12,)))      # Besmele okunurken göz bile kırpılmaz, yalnız nefes
    kapi_tarhi(sh)
    olay(74.4, 'kesme', 'kapıda adam')
    olay(KALK[0], 'kol', 'elindeki altın anahtarı kilide kaldırır')
    olay(CEVIR[0], 'donus', 'Besmele bitince anahtar kilitte döner', ana=False)
    return sh

# ================================================================ SAHNE 11 (78.9 – 83.6) kapı açılır
TESBIH11 = [79.27, 80.36, 81.38, 82.47]
def sahne11():
    T0, T1 = 78.9, 83.7
    sh = Sahne(T0, T1, son_kam, 'kapi_acilir')
    kapi_dunyasi(sh, T0, bulut='k11', agacsiz=(1745, SOL_SELVI)); ince_dunya(sh, solda_nis=False, bulutsuz=False); gul_bahcesi(sh, 80.9, 83.3, (81.4, 81.8, 82.2))
    kapi_tarhi(sh)
    # tesbih düz krem duvarın önünde sarkar (daha sağda kapının kırmızı şeridinin üstüne düşer, görünmez)
    sh.katman(1000).ekle(adam().ayakta_tesbihli(1377, y=G + 32, sc=ADAM_KAPI, cek=cekis(TESBIH11, 0.30), anlar=TESBIH11, kirp_anlar=(79.75, 82.45)))
    olay(78.9, 'kesme', 'geniş plan, tesbihli adam')
    olay(79.9, 'ikincil', 'tesbih tanesi çekilir (döngü)', ana=False)
    olay(80.9, 'kapi', 'kapı açılır: güllü bahçe ve Yeşil Kubbe')
    olay(81.4, 'gul', 'bahçede salavat gülleri arkadan öne üç adımda açılır (kapının bağlı parçası)', ana=False)
    return sh

SAHNELER = [sahne1, sahne2, sahne3, sahne4, sahne5, sahne6, sahne7, sahne8, sahne9, sahne10, sahne11]
